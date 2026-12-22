"""
Multi-Seed Monte-Carlo Kausal-Validierung nach ADEMP-Standard (Morris et al., 2019).
===================================================================================
Autarker, absturzsicherer Multi-Core-Runner (optimiert für Headless-Linux/LXC & Windows):
  - Standard: R = 50 unabhängige Populations-Seeds mit je N = 20.000 Studierenden unter DGP V5.1
  - Parallele Simulation der Welten A–E + Welt I (RCT-Volumen-Kontrolle) + 1-Schritt-GT pro Seed
  - Sofortige Bereinigung temporärer Roh-CSVs nach jedem Seed -> ~0 GB dauerhafter Plattenbedarf
  - Inkrementelles atomares Checkpointing (`checkpoints/multiseed_checkpoint.json`) + Auto-Resume
  - Ungepuffertes Dual-Logging (`TeeLogger` -> Konsole + `logs/multiseed_lxc.log`) + Live-Heartbeat
    (`logs/multiseed_heartbeat.json` mit Fortschritt, RAM, Sek./Seed, ETA und laufenden Schätzwerten)
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
import os
from pathlib import Path
import shutil
import sys
import time
from typing import Any, Dict, List, Optional

os.environ.setdefault("PYTHONUNBUFFERED", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import numpy as np
import psutil

SRC_DIR = Path(__file__).resolve().parents[2]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
import deepsupport.data_engine.feature_builder as fb
from deepsupport.evaluation.causal_ground_truth_benchmark import (
    DIMS,
    compute_simulator_ground_truth,
    load_universe_outcomes,
    run_causal_estimators_on_panel,
)
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    write_run_manifest,
)
from deepsupport.simulation.sensitivity_grid import (
    CONTROL_UNIVERSES_V5,
    UNIVERSES,
    _simulate_single_universe_worker,
)


def _init_sim_worker_single_thread() -> None:
    """Verhindert OpenBLAS/MKL/OMP/PyTorch-Thread-Überbuchung innerhalb von Multiprocessing-Workern."""
    for env_var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[env_var] = "1"
    try:
        import torch

        torch.set_num_threads(1)
    except Exception:
        pass


class TeeFileLogger:
    """Schreibt jede Konsolenausgabe sofort ungepuffert in eine Logdatei UND auf stdout."""

    def __init__(self, log_path: Path):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._orig_stdout = sys.stdout
        self._orig_stderr = sys.stderr
        self._fh = open(self.log_path, "a", encoding="utf-8", buffering=1)

    def write(self, data: str) -> int:
        if self._orig_stdout is not None:
            self._orig_stdout.write(data)
            self._orig_stdout.flush()
        self._fh.write(data)
        self._fh.flush()
        return len(data)

    def flush(self) -> None:
        if self._orig_stdout is not None:
            self._orig_stdout.flush()
        self._fh.flush()

    def close(self) -> None:
        try:
            self._fh.flush()
            self._fh.close()
        except Exception:
            pass


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, path)


def _run_single_step_world_worker(args: tuple) -> tuple:
    """Worker für die 2-Semester-Kurzsimulation der exakt passenden 1-Schritt-Ground-Truth."""
    allow_typ, n_students, pop_seed, target_fachsem = args
    from deepsupport.simulation.engine import generiere_stammdaten, generiere_studierende, simuliere_verlaeufe, spawn_simulation_rng

    cfg_w = copy.deepcopy(CONFIG)
    cfg_w["n_studierende"] = int(n_students)
    cfg_w["max_simulations_semester"] = int(target_fachsem)
    cfg_w["log_every_n_studis"] = max(100000, int(n_students) + 1)
    cfg_w["step_intervention"] = {"fachsem": int(target_fachsem), "allow_only_typ": allow_typ}

    stamm = generiere_stammdaten(cfg_w)
    init_s = generiere_studierende(stamm, np.random.default_rng(pop_seed), cfg=cfg_w)
    res_s = simuliere_verlaeufe(
        init_s, stamm, spawn_simulation_rng(pop_seed), cfg=cfg_w, population_seed=pop_seed
    )
    alive = [s for s in res_s if len(s.einschreibungen) >= target_fachsem]
    drops_at_t = [
        int((s.abgebrochen or s.exmatrikuliert) and not s.abschluss_erreicht and len(s.einschreibungen) == target_fachsem)
        for s in alive
    ]
    return allow_typ, (float(np.mean(drops_at_t)) if drops_at_t else None)


def _compute_step_ground_truth_for_seed(
    n_students: int,
    pop_seed: int,
    target_fachsem: int = 2,
    executor: Optional[ProcessPoolExecutor] = None,
) -> Dict[str, Dict[str, float]]:
    """Berechnet die exakt passende 1-Semester-Interventions-Ground-Truth (Risikoset R_t)."""
    step_keys = ["none"] + list(DIMS)
    tasks = [(k, int(n_students), int(pop_seed), int(target_fachsem)) for k in step_keys]
    rates: Dict[str, float] = {}
    if executor is not None:
        futs = [executor.submit(_run_single_step_world_worker, t) for t in tasks]
        for fut in as_completed(futs):
            k, val = fut.result()
            rates[k] = val
    else:
        for t in tasks:
            k, val = _run_single_step_world_worker(t)
            rates[k] = val

    r0_raw = rates.get("none")
    out_gt: Dict[str, Any] = {"ate_step_pp": {}, "rr_step": {}, "r0_step": r0_raw}
    for dim in DIMS:
        rk = rates.get(dim)
        if rk is None or r0_raw is None:
            out_gt["ate_step_pp"][dim] = None
            out_gt["rr_step"][dim] = None
        else:
            out_gt["ate_step_pp"][dim] = float((rk - r0_raw) * 100.0)
            out_gt["rr_step"][dim] = float(rk / r0_raw) if r0_raw > 1e-9 else None
    return out_gt


def _eval_single_ademp_seed_worker(args: tuple) -> Dict[str, Any]:
    """Führt einen vollständigen ADEMP-Seed (Welten A–E, I, 1-Schritt-GT, DuckDB, Standard- & Oracle-Schätzer) autark aus."""
    r_idx, pop_seed, n_students, work_dir_str, keep_raw_csvs = args
    seed_dir = Path(work_dir_str) / f"seed_{pop_seed}"
    if seed_dir.exists():
        shutil.rmtree(seed_dir, ignore_errors=True)
    scen_id = "S01_baseline"
    scen_dir = seed_dir / scen_id
    t0_s = time.time()

    cfg_s = copy.deepcopy(CONFIG)
    cfg_s["n_studierende"] = int(n_students)
    cfg_s["log_every_n_studis"] = max(100000, int(n_students) + 1)

    res_a = _simulate_single_universe_worker((scen_id, "A", UNIVERSES["A"], cfg_s, pop_seed, True, str(seed_dir)))
    cal_rates = res_a.get("empirical_marginal_attempt_rates") or CONFIG["rct_rates"]

    c_uni_i = copy.deepcopy(CONTROL_UNIVERSES_V5["I"])
    c_uni_i["calibrated_rct_rates"] = cal_rates
    for u_k in ("B", "C", "D", "E"):
        _simulate_single_universe_worker((scen_id, u_k, UNIVERSES[u_k], cfg_s, pop_seed, True, str(seed_dir)))
    _simulate_single_universe_worker((scen_id, "I", c_uni_i, cfg_s, pop_seed, True, str(seed_dir)))

    gt_step = _compute_step_ground_truth_for_seed(
        n_students=n_students, pop_seed=pop_seed, target_fachsem=2, executor=None
    )

    aggregiere_daten(scen_dir / "universe_A")
    universes = load_universe_outcomes(scen_dir)
    gt_macro = compute_simulator_ground_truth(scen_dir, universes)

    panel_std, feat_std, *_ = fb.build_semester_panel_df(scen_dir / "universe_A", mode="standard", temporal="prev")
    est_std = run_causal_estimators_on_panel(panel_std, feat_std, mode="standard", seed=42)

    panel_ora, feat_ora, *_ = fb.build_semester_panel_df(scen_dir / "universe_A", mode="oracle", temporal="prev")
    est_ora = run_causal_estimators_on_panel(panel_ora, feat_ora, mode="oracle", seed=42)

    ps = gt_macro.get("principal_stratification_A_vs_B") or {}
    always_drop_s = (ps.get("strata") or {}).get("always_dropouts") or {}

    elapsed_s = round(time.time() - t0_s, 2)
    rec = {
        "seed": int(pop_seed),
        "seed_index": int(r_idx + 1),
        "elapsed_s": elapsed_s,
        "gt_knockout_rr": gt_macro["knockout_rr"],
        "gt_att_hr": gt_macro["att_knockout_hr"],
        "gt_step_rr": gt_step["rr_step"],
        "principal_strata_summary": {
            "always_dropouts_delta_sem": always_drop_s.get("mean_delta_A_minus_B"),
            "naive_unstratified_delta_sem": ps.get("naive_unstratified_diff_A_minus_B"),
            "rescued_compliers_share_pct": ((ps.get("strata") or {}).get("rescued_compliers") or {}).get("share_pct"),
            "harmed_defiers_share_pct": ((ps.get("strata") or {}).get("harmed_defiers") or {}).get("share_pct"),
        },
        "rct_volume_decomposition": gt_macro.get("rct_volume_control_I_decomposition"),
        "est_standard": est_std,
        "est_oracle": est_ora,
    }
    if not keep_raw_csvs and seed_dir.exists():
        shutil.rmtree(seed_dir, ignore_errors=True)
    return rec


ESTIMAND_CARDS: Dict[str, Dict[str, Any]] = {
    "naive_unadjusted_std": {
        "population": "Beobachtete Personen-Semester R_t",
        "intervention": "Beobachtete Teilnahme A_{it,k} > 0",
        "comparison": "Beobachtete Nicht-Teilnahme A_{it,k} = 0 (unbereinigt)",
        "horizon": "1 Semester (t-1 -> t]",
        "effect_measure": "Rohes Schritt-Risikoverhältnis",
        "weighting": "Ungewichtet (konfundiert durch Krisen-Selbstselektion)",
        "exact_match_to_gt": False,
    },
    "extended_cox_std": {
        "population": "Personen-Semester R_t (bedingte Risikomenge)",
        "intervention": "+1 Angebot A_{it,k} im aktuellen Semester t (Zähldosis)",
        "comparison": "A_{it,k} ohne Zusatzangebot bedingt auf beobachtbare Historie W_std",
        "horizon": "1 Semester (t-1 -> t] (stratifiziert nach t_stop über t = 1..16)",
        "effect_measure": "Bedingtes Cause-Specific Hazard Ratio exp(beta_k) je Angebotszählung",
        "weighting": "Partielle Likelihood (nicht-kollabierbar, Dosis- statt Binärkontrast)",
        "exact_match_to_gt": False,
    },
    "extended_cox_ora": {
        "population": "Personen-Semester R_t (bedingte Risikomenge)",
        "intervention": "+1 Angebot A_{it,k} im aktuellen Semester t (Zähldosis)",
        "comparison": "A_{it,k} ohne Zusatzangebot bedingt auf volle latente Historie W_oracle",
        "horizon": "1 Semester (t-1 -> t] (stratifiziert nach t_stop über t = 1..16)",
        "effect_measure": "Bedingtes Cause-Specific Hazard Ratio exp(beta_k) je Angebotszählung",
        "weighting": "Partielle Likelihood (nicht-kollabierbar, kein marginales Kohorten-ATT)",
        "exact_match_to_gt": False,
    },
    "msm_cloglog_std": {
        "population": "Gepooltes Personen-Semester-Risikoset R_t",
        "intervention": "do(A_{it,k} = 1) im aktuellen Semester",
        "comparison": "do(A_{it,k} = 0) unter beobachtbarer Historie W_std",
        "horizon": "1 Semester (t-1 -> t]",
        "effect_measure": "Marginales diskretes Hazard Ratio (cloglog-Link)",
        "weighting": "Stabilisierte IPTW-Gewichte (Robins et al., 2000)",
        "exact_match_to_gt": False,
    },
    "msm_cloglog_ora": {
        "population": "Gepooltes Personen-Semester-Risikoset R_t",
        "intervention": "do(A_{it,k} = 1) im aktuellen Semester",
        "comparison": "do(A_{it,k} = 0) unter voller latenter Historie W_oracle",
        "horizon": "1 Semester (t-1 -> t]",
        "effect_measure": "Marginales diskretes Hazard Ratio (cloglog-Link)",
        "weighting": "Stabilisierte IPTW-Gewichte (Robins et al., 2000)",
        "exact_match_to_gt": False,
    },
    "dml_robinson_bin_std": {
        "population": "Personen-Semester-Risikoset R_t (5-Fold GroupKFold)",
        "intervention": "Binäre Teilnahme I(A_{it,k} > 0) = 1 (multivariat bereinigt für A_{-k})",
        "comparison": "I(A_{it,k} > 0) = 0 unter W_std",
        "horizon": "1 Semester (t-1 -> t]",
        "effect_measure": "Kontrafaktisches Schritt-Risikoverhältnis 1 + theta_k / mu_0",
        "weighting": "Propensity-Overlap-Gewichtung E[Var(A|W)] (ungleich Angebots-ITT in Sem. 2)",
        "exact_match_to_gt": False,
    },
    "dml_robinson_bin_ora": {
        "population": "Personen-Semester-Risikoset R_t (5-Fold GroupKFold)",
        "intervention": "Binäre Teilnahme I(A_{it,k} > 0) = 1 (multivariat bereinigt für A_{-k})",
        "comparison": "I(A_{it,k} > 0) = 0 unter W_oracle",
        "horizon": "1 Semester (t-1 -> t]",
        "effect_measure": "Kontrafaktisches Schritt-Risikoverhältnis 1 + theta_k / mu_0",
        "weighting": "Propensity-Overlap-Gewichtung E[Var(A|W)] (ungleich Angebots-ITT in Sem. 2)",
        "exact_match_to_gt": False,
    },
    "gcomp_step_std": {
        "population": "Gesamtes Test-Risikoset R_t über t = 1..16",
        "intervention": "Universelle Teilnahme do(A_{it,k} = 1, A_{it,-k} = 0) für 100 % von R_t",
        "comparison": "do(A_{it} = 0) für 100 % von R_t (modelliert mit W_std)",
        "horizon": "1 Semester (t-1 -> t]",
        "effect_measure": "Standardisiertes 1-Semester-Risikoverhältnis E[h(1,W)] / E[h(0,W)]",
        "weighting": "Gleichgewichtung über alle aktiven Personen-Semester (ungleich freiwilligem Sem.-2 Offer-ITT)",
        "exact_match_to_gt": False,
    },
    "gcomp_step_ora": {
        "population": "Gesamtes Test-Risikoset R_t über t = 1..16",
        "intervention": "Universelle Teilnahme do(A_{it,k} = 1, A_{it,-k} = 0) für 100 % von R_t",
        "comparison": "do(A_{it} = 0) für 100 % von R_t (modelliert mit W_oracle)",
        "horizon": "1 Semester (t-1 -> t]",
        "effect_measure": "Standardisiertes 1-Semester-Risikoverhältnis E[h(1,W)] / E[h(0,W)]",
        "weighting": "Gleichgewichtung über alle aktiven Personen-Semester (ungleich freiwilligem Sem.-2 Offer-ITT)",
        "exact_match_to_gt": False,
    },
}


def _aggregate_ademp_records(seed_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Aggregiert alle abgeschlossenen Seed-Records nach ADEMP-Standard unter striktem
    Estimand-Vertrag (AP 8.1): `bias`, `rmse` und `coverage_95_pct` werden ausschließlich
    bei `exact_estimand_match=True` vergeben; bei abweichender Simulator-Referenz wird
    stattdessen `reference_gap` (`Abstand zur Vergleichsreferenz`) ausgewiesen.
    """
    ademp_summary: Dict[str, Any] = {}
    estimator_specs = [
        ("naive_unadjusted_std", "est_standard", "naive_unadjusted", None, "gt_att_hr"),
        ("extended_cox_std", "est_standard", "extended_cox_tvc", "ci95", "gt_att_hr"),
        ("extended_cox_ora", "est_oracle", "extended_cox_tvc", "ci95", "gt_att_hr"),
        ("msm_cloglog_std", "est_standard", "msm_iptw_cloglog_hr", "ci95", "gt_att_hr"),
        ("msm_cloglog_ora", "est_oracle", "msm_iptw_cloglog_hr", "ci95", "gt_att_hr"),
        ("dml_robinson_bin_std", "est_standard", "dml_multivariate_robinson_rr_step_binary", "ci95", "gt_step_rr"),
        ("dml_robinson_bin_ora", "est_oracle", "dml_multivariate_robinson_rr_step_binary", "ci95", "gt_step_rr"),
        ("gcomp_step_std", "est_standard", "gcomp_step_standardized_rr", None, "gt_step_rr"),
        ("gcomp_step_ora", "est_oracle", "gcomp_step_standardized_rr", None, "gt_step_rr"),
    ]

    for est_label, mode_bucket, est_key, ci_subkey, gt_field in estimator_specs:
        card = dict(ESTIMAND_CARDS[est_label])
        exact_match = bool(card.pop("exact_match_to_gt", False))
        ademp_summary[est_label] = {
            "comparison_reference": gt_field,
            "exact_estimand_match": exact_match,
            "estimand_card": card,
        }
        for dim in DIMS:
            vals = np.array([rec[mode_bucket][est_key][dim] for rec in seed_records], dtype=float)
            trues = np.array([rec[gt_field][dim] for rec in seed_records], dtype=float)
            errs = vals - trues

            cov_pct: Optional[float] = None
            mod_se_mean: Optional[float] = None
            if ci_subkey is not None:
                covered = []
                mod_ses = []
                for rec, tr_v in zip(seed_records, trues):
                    ci_pair = (rec[mode_bucket][est_key].get(ci_subkey) or {}).get(dim)
                    if ci_pair is not None and len(ci_pair) == 2:
                        covered.append(float(ci_pair[0] <= tr_v <= ci_pair[1]))
                        mod_ses.append(float((ci_pair[1] - ci_pair[0]) / 3.92))
                if mod_ses:
                    mod_se_mean = round(float(np.mean(mod_ses)), 5)
                if covered and exact_match:
                    cov_pct = round(100.0 * float(np.mean(covered)), 2)

            mean_gap = round(float(np.mean(errs)), 4)
            rms_gap = round(float(np.sqrt(np.mean(errs ** 2))), 4)
            ademp_summary[est_label][dim] = {
                "exact_estimand_match": exact_match,
                "mean_est": round(float(np.mean(vals)), 4),
                "mean_ref": round(float(np.mean(trues)), 4),
                "bias": mean_gap if exact_match else None,
                "reference_gap": mean_gap,
                "emp_se": round(float(np.std(vals, ddof=1)), 4) if len(vals) > 1 else None,
                "mod_se": mod_se_mean,
                "rmse": rms_gap if exact_match else None,
                "rms_reference_gap": rms_gap,
                "coverage_95_pct": cov_pct if exact_match else None,
                "share_protective_lt_1_pct": round(100.0 * float(np.mean(vals < 1.0)), 1),
            }

    # Zusätzlich Monte-Carlo-Zusammenfassung für Principal Stratification ("Verlängertes Leiden") & Welt I
    always_drop_deltas = [
        rec["principal_strata_summary"]["always_dropouts_delta_sem"]
        for rec in seed_records
        if rec.get("principal_strata_summary") and rec["principal_strata_summary"].get("always_dropouts_delta_sem") is not None
    ]
    naive_drop_deltas = [
        rec["principal_strata_summary"]["naive_unstratified_delta_sem"]
        for rec in seed_records
        if rec.get("principal_strata_summary") and rec["principal_strata_summary"].get("naive_unstratified_delta_sem") is not None
    ]
    vol_arrs = [
        rec["rct_volume_decomposition"]["pure_volume_arr_I_vs_B_pp"]
        for rec in seed_records
        if rec.get("rct_volume_decomposition") and rec["rct_volume_decomposition"].get("pure_volume_arr_I_vs_B_pp") is not None
    ]
    sel_arrs = [
        rec["rct_volume_decomposition"]["self_selection_allocation_gain_A_vs_I_pp"]
        for rec in seed_records
        if rec.get("rct_volume_decomposition") and rec["rct_volume_decomposition"].get("self_selection_allocation_gain_A_vs_I_pp") is not None
    ]

    ademp_summary["structural_paradox_summary"] = {
        "always_dropouts_delta_duration_A_minus_B_sem": {
            "mean": round(float(np.mean(always_drop_deltas)), 4) if always_drop_deltas else None,
            "sd_across_seeds": round(float(np.std(always_drop_deltas, ddof=1)), 4) if len(always_drop_deltas) > 1 else 0.0,
            "share_positive_prolonged_pct": round(100.0 * float(np.mean(np.array(always_drop_deltas) > 0)), 1) if always_drop_deltas else None,
        },
        "naive_unstratified_dropout_duration_A_minus_B_sem": {
            "mean": round(float(np.mean(naive_drop_deltas)), 4) if naive_drop_deltas else None,
            "sd_across_seeds": round(float(np.std(naive_drop_deltas, ddof=1)), 4) if len(naive_drop_deltas) > 1 else 0.0,
        },
        "rct_volume_control_world_I_pp": {
            "mean_pure_volume_arr_I_vs_B_pp": round(float(np.mean(vol_arrs)), 3) if vol_arrs else None,
            "mean_self_selection_gain_A_vs_I_pp": round(float(np.mean(sel_arrs)), 3) if sel_arrs else None,
        },
    }
    return ademp_summary


def run_multiseed_study(
    n_students: int = 20000,
    n_seeds: int = 50,
    base_seed: int = 10000,
    work_dir: Path = Path("data_v5_multiseed"),
    out_json: Path = Path("outputs/multiseed_v5/metrics/multiseed_ademp_summary.json"),
    keep_raw_csvs: bool = False,
    max_workers: Optional[int] = None,
    resume: bool = True,
    require_clean_code: bool = False,
) -> Dict[str, Any]:
    """Führt die vollständige R-Seed-Monte-Carlo-Studie mit Auto-Resume & Live-Heartbeat durch."""
    assert_clean_code_if_required(SRC_DIR.parent, require_clean_code=require_clean_code)
    t0_all = time.time()
    work_dir = Path(work_dir)
    out_json = Path(out_json)
    out_root = out_json.parent.parent
    out_json.parent.mkdir(parents=True, exist_ok=True)

    log_dir = out_root / "logs"
    ckpt_path = out_root / "checkpoints" / "multiseed_checkpoint.json"
    heartbeat_path = log_dir / "multiseed_heartbeat.json"

    cpu_cores = os.cpu_count() or 4
    if max_workers is None:
        max_workers = max(1, min(6, cpu_cores - 1))

    tee = TeeFileLogger(log_dir / "multiseed_lxc.log")
    old_stdout = sys.stdout
    sys.stdout = tee  # type: ignore[assignment]
    proc = psutil.Process(os.getpid())

    try:
        from deepsupport.evaluation.table_renderer import read_package_version
        pkg_v = read_package_version()
        print("=" * 88)
        print(f"  DEEPSUPPORT v{pkg_v} (DGP V{CONFIG.get('dgp_version', '5.1')}) — MULTI-SEED ADEMP KAUSAL-VALIDIERUNG")
        print(f"  Startzeit    : {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Konfiguration: R = {n_seeds} Seeds | N = {n_students:,} Studierende/Seed | Workers = {max_workers}/{cpu_cores}")
        print(f"  Ziel-JSON    : {out_json}")
        print(f"  Live-Log     : {log_dir / 'multiseed_lxc.log'}")
        print(f"  Heartbeat    : {heartbeat_path}")
        print("=" * 88)

        seed_records: List[Dict[str, Any]] = []
        done_seeds: set = set()
        if resume and ckpt_path.exists():
            try:
                with open(ckpt_path, "r", encoding="utf-8") as f:
                    ckpt_data = json.load(f)
                if (
                    ckpt_data.get("n_students_per_seed") == int(n_students)
                    and ckpt_data.get("base_seed") == int(base_seed)
                ):
                    seed_records = ckpt_data.get("seed_records", [])
                    done_seeds = {int(r["seed"]) for r in seed_records}
                    print(f"[RESUME] {len(done_seeds)}/{n_seeds} bereits abgeschlossene Seeds aus Checkpoint geladen.")
            except Exception as exc:
                print(f"[WARN] Checkpoint konnte nicht geladen werden ({exc}) — starte frisch.")

        pending_tasks = []
        for r_idx in range(n_seeds):
            pop_seed = int(base_seed + r_idx * 137)
            if pop_seed in done_seeds:
                print(f"[SKIP] Seed {r_idx + 1}/{n_seeds} (Pop-Seed={pop_seed}) bereits im Checkpoint.")
                continue
            pending_tasks.append((r_idx, pop_seed, int(n_students), str(work_dir), bool(keep_raw_csvs)))

        if pending_tasks:
            t0_batch = time.time()
            done_in_batch = 0
            with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_sim_worker_single_thread) as executor:
                fut_map = {executor.submit(_eval_single_ademp_seed_worker, t): t for t in pending_tasks}
                for fut in as_completed(fut_map):
                    rec = fut.result()
                    pop_seed = int(rec["seed"])
                    elapsed_s = float(rec["elapsed_s"])
                    seed_records.append(rec)
                    seed_records.sort(key=lambda r: int(r["seed_index"]))
                    done_seeds.add(pop_seed)
                    done_in_batch += 1

                    # Inkrementelles Checkpoint + Live-ADEMP-Zwischenstand + Heartbeat sofort flushen
                    live_ademp = _aggregate_ademp_records(seed_records)
                    _atomic_write_json(
                        ckpt_path,
                        {
                            "n_seeds_target": int(n_seeds),
                            "n_seeds_completed": len(seed_records),
                            "n_students_per_seed": int(n_students),
                            "base_seed": int(base_seed),
                            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "seed_records": seed_records,
                        },
                    )

                    wall_per_seed = (time.time() - t0_batch) / max(1, done_in_batch)
                    rem_seeds = max(0, n_seeds - len(seed_records))
                    eta_min = round((rem_seeds * wall_per_seed) / 60.0, 1)
                    ram_mb = round(proc.memory_info().rss / (1024 * 1024), 1)

                    _atomic_write_json(
                        heartbeat_path,
                        {
                            "status": "RUNNING" if len(seed_records) < n_seeds else "COMPLETED",
                            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "completed_seeds": len(seed_records),
                            "target_seeds": int(n_seeds),
                            "progress_pct": round(100.0 * len(seed_records) / max(1, n_seeds), 1),
                            "last_seed": pop_seed,
                            "last_seed_elapsed_s": elapsed_s,
                            "avg_seed_elapsed_s": round(wall_per_seed, 2),
                            "eta_minutes": eta_min,
                            "ram_rss_mb": ram_mb,
                            "live_preview_fachlich": {
                                "msm_std": live_ademp["msm_cloglog_std"]["fachlich"],
                                "dml_std": live_ademp["dml_robinson_bin_std"]["fachlich"],
                            },
                        },
                    )
                    print(
                        f"    [OK] Seed {len(seed_records):02d}/{n_seeds:02d} (Pop-Seed={pop_seed}) fertig "
                        f"| Durchsatz Ø {wall_per_seed:.1f}s/Seed | ETA: {eta_min:.1f} Min. | RAM: {ram_mb:.0f} MB"
                    )

        if not keep_raw_csvs and work_dir.exists():
            try:
                if not any(work_dir.iterdir()):
                    work_dir.rmdir()
            except Exception:
                pass

        ademp_summary = _aggregate_ademp_records(seed_records)

        manifest = write_run_manifest(
            out_root,
            run_id=f"multiseed_ademp_R{n_seeds}_N{n_students}",
            dgp_version=str(CONFIG.get("dgp_version", "5.0")),
            config=CONFIG,
            population_seed=base_seed,
            split_seed=42,
            n_students=n_students,
            project_root=SRC_DIR.parent,
            require_clean_code=require_clean_code,
            extra={"n_seeds": n_seeds, "keep_raw_csvs": keep_raw_csvs, "max_workers": max_workers},
        )

        try:
            manifest_rel = manifest.resolve().relative_to(SRC_DIR.parent.resolve()).as_posix()
        except ValueError:
            manifest_rel = manifest.resolve().as_posix()

        payload = {
            "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
            "endpoint": "y_noncompletion_h16",
            "n_seeds": int(n_seeds),
            "n_students_per_seed": int(n_students),
            "base_seed": int(base_seed),
            "total_elapsed_seconds": round(time.time() - t0_all, 2),
            "manifest_path": manifest_rel,
            "ademp_summary": ademp_summary,
            "seed_records": seed_records,
        }
        _atomic_write_json(out_json, payload)
        print("\n" + "=" * 88)
        print(f"  [OK] MULTI-SEED ADEMP VALIDIERUNG ABGESCHLOSSEN ({len(seed_records)}/{n_seeds} Seeds)")
        print(f"  Ergebnis-JSON: {out_json}")
        print(f"  Manifest     : {manifest}")
        print("=" * 88)
        return payload
    finally:
        sys.stdout = old_stdout
        tee.close()


def main():
    parser = argparse.ArgumentParser(description="Multi-Seed Monte-Carlo Causal Validation (ADEMP)")
    parser.add_argument("--n_students", type=int, default=20000)
    parser.add_argument("--n_seeds", type=int, default=50)
    parser.add_argument("--base_seed", type=int, default=10000)
    parser.add_argument("--max_workers", type=int, default=None)
    parser.add_argument("--work_dir", type=str, default="data_v5_multiseed")
    parser.add_argument("--out_json", type=str, default="outputs/multiseed_v5/metrics/multiseed_ademp_summary.json")
    parser.add_argument("--keep_raw_csvs", action="store_true")
    parser.add_argument("--no_resume", action="store_true")
    parser.add_argument("--require_clean_code", action="store_true")
    args = parser.parse_args()

    run_multiseed_study(
        n_students=args.n_students,
        n_seeds=args.n_seeds,
        base_seed=args.base_seed,
        work_dir=Path(args.work_dir),
        out_json=Path(args.out_json),
        keep_raw_csvs=args.keep_raw_csvs,
        max_workers=args.max_workers,
        resume=not args.no_resume,
        require_clean_code=bool(args.require_clean_code),
    )


if __name__ == "__main__":
    main()
