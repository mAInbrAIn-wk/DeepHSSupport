"""
Konsolidierungs- & Korrektur-Pipeline für DeepSupport V5.3 (Review #2 Fixes)
============================================================================
Behebt alle Befunde des zweiten externen Reviews und berechnet sämtliche neuen
Diagnose-Artefakte in einem einzigen deterministischen Batch-Durchlauf:
  1. Neuauswertung von `causal_ground_truth_benchmark.py` auf `S01_baseline`
     (`status_breakdown`, Sem.-16-Rechtszensierung, `oracle_feature_cate`,
     echte Potential-Outcome-Obergrenze `omniscient_outcome_bound`).
  2. Berechnung der auf ~100 % realisierte Teilnahmemengen nachkalibrierten
     Zufallswelt `Welt I_vol` (`N = 50.000`) sowie des exakten 1-Schritt-
     Gegenfaktums `do(I(A_{2,k}>0)=1)` für Semester 2 (`exact_estimand_match = True`
     mit Oracle 1-Step G-Computation) in `world_I_realized_volume_audit.json`.
  3. 7-stufige Konditionierungs- & Feature-Leiter zur Kontrolle des dynamischen
     Selektionsbias auf `S01_baseline` (`N = 50.000`) und `S00_placebo_null` (`N = 50.000`)
     in `outputs/S01_baseline_v5/metrics/selection_bias_control_overview.json`.
  4. Parallele Aktualisierung der Policy-Targeting-Blöcke in allen 20 Seeds von
     Stage 2 (`stage2_multiseed_summary.json`) und Stage 3 (`stage3_falsification_stress_summary.json`)
     mit der vereinheitlichten 2-Variablen-Regel (`gpa_s1s2 + 0,5 * fails_s1s2`),
     `oracle_feature_cate` und `omniscient_outcome_bound` (ohne Verlust bestehender DL-Metriken).
  5. Deterministisches Neu-Rendern aller 6 aktiven Berichte via `render_v5_reports.py`.
  6. Vollständige Qualitätsprüfung (`pytest`, `provenance_auditor --strict` inkl. Integer-Audit,
     `prose_auditor --strict`, Repository-weiter Link-Check).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = REPO_ROOT / "src"
for _p in (str(REPO_ROOT), str(SRC_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _init_worker_single_thread() -> None:
    for ev in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[ev] = "1"


def step1_refresh_s01_causal_benchmark() -> Dict[str, Any]:
    print("\n[1/6] Aktualisiere S01_baseline causal_ground_truth_benchmark.json ...")
    from deepsupport.evaluation.causal_ground_truth_benchmark import main as bench_main

    s01_dir = REPO_ROOT / "data_v5_grid" / "S01_baseline"
    out_json = REPO_ROOT / "outputs" / "S01_baseline_v5" / "metrics" / "causal_ground_truth_benchmark.json"
    res = bench_main(scenario_dir=s01_dir, out_json=out_json, population_seed=99999, n_boot=500, run_branched_t2=True)
    b10 = res["policy_targeting_showcase"]["t2_branched_landmark"]["policies_by_budget"]["budget_10pct"]
    print(
        f"  -> S01 t0=2 (10% Budget): 2-Var={b10['admin_rule_2var']['cohort_arr_pp']:+.2f} pp | "
        f"DR-AIPW={b10['dr_aipw_cate']['cohort_arr_pp']:+.2f} pp | "
        f"Oracle-Feature={b10['oracle_feature_cate']['cohort_arr_pp']:+.2f} pp | "
        f"Omniscient-Bound={b10['omniscient_outcome_bound']['cohort_arr_pp']:+.2f} pp"
    )
    return res


def _simulate_step2_do_worker(args: tuple) -> Tuple[str, Dict[str, int]]:
    key, n_students, pop_seed = args
    from deepsupport.data_engine.config import CONFIG
    from deepsupport.simulation.engine import generiere_stammdaten, generiere_studierende, simuliere_verlaeufe

    stamm = generiere_stammdaten()
    cfg_w = copy.deepcopy(CONFIG)
    cfg_w["n_studierende"] = int(n_students)
    cfg_w["max_simulations_semester"] = 2
    cfg_w["log_every_n_studis"] = max(100000, int(n_students) + 1)
    if key == "none":
        cfg_w["step_intervention"] = {"fachsem": 2, "allow_only_typ": "none"}
    else:
        cfg_w["step_intervention"] = {
            "fachsem": 2,
            "allow_only_typ": key,
            "force_do_all": True,
            "ignore_time_cap": True,
        }
    init_s = generiere_studierende(stamm, np.random.default_rng(pop_seed), cfg=cfg_w)
    res_s = simuliere_verlaeufe(init_s, stamm, np.random.default_rng(pop_seed + 100), cfg=cfg_w, population_seed=pop_seed)
    out = {}
    for s in res_s:
        if len(s.einschreibungen) >= 2:
            drop_t2 = int((s.abgebrochen or s.exmatrikuliert) and not s.abschluss_erreicht and len(s.einschreibungen) == 2)
            out[s.studierenden_id] = drop_t2
    return key, out


def step2_compute_world_i_vol_and_exact_step2_do() -> None:
    print("\n[2/6] Berechne volumenkalibrierte Kontrollwelt Welt I_vol & exaktes Sem.-2 do(A_2=1)-Gegenfaktum ...")
    from deepsupport.data_engine.config import CONFIG
    import deepsupport.data_engine.feature_builder as fb
    from deepsupport.simulation.engine import generiere_stammdaten, generiere_studierende, simuliere_verlaeufe

    vol_path = REPO_ROOT / "outputs" / "S01_baseline_v5" / "metrics" / "world_I_realized_volume_audit.json"
    vol_data = json.loads(vol_path.read_text(encoding="utf-8"))
    gt_path = REPO_ROOT / "outputs" / "S01_baseline_v5" / "metrics" / "causal_ground_truth_benchmark.json"
    gt_data = json.loads(gt_path.read_text(encoding="utf-8"))

    target_by_ch = {ch: vol_data["by_channel"][ch]["world_A"] for ch in ("fachlich", "ueberfachlich", "psychosozial")}
    stamm = generiere_stammdaten()
    ang_typ = {r["angebot_id"]: r["typ"] for r in stamm["support_angebote_df"].to_dict("records")}

    # Startwerte aus bekanntem I/A-Verhältnis: fachlich ~ 0.101501 / 0.525 = 0.1933, uebf ~ 0.0765, psych ~ 0.0694
    rates = {"fachlich": 0.1960, "ueberfachlich": 0.0764, "psychosozial": 0.0694}
    # 2 schnelle Kalibrierungsschritte auf N=10.000 zur Feinjustierung unter Zeitbudget-Interaktion
    for _ in range(2):
        cfg_cal = copy.deepcopy(CONFIG)
        cfg_cal["n_studierende"] = 10000
        cfg_cal["log_every_n_studis"] = 200000
        cfg_cal["rct_support_uptake"] = True
        cfg_cal["rct_rates"] = dict(rates)
        s_init = generiere_studierende(stamm, np.random.default_rng(99999), cfg=cfg_cal)
        s_res = simuliere_verlaeufe(s_init, stamm, np.random.default_rng(99999 + 100), cfg=cfg_cal, population_seed=99999)
        counts_10k = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}
        for s in s_res:
            for t in s.support_teilnahmen:
                counts_10k[ang_typ[t["angebot_id"]]] += 1
        for ch in ("fachlich", "ueberfachlich", "psychosozial"):
            scaled_50k = counts_10k[ch] * 5.0
            if scaled_50k > 0:
                rates[ch] = round(float(np.clip(rates[ch] * (target_by_ch[ch] / scaled_50k), 0.005, 0.85)), 6)

    # Voller N=50.000 Lauf auf Seed=99999 für Welt I_vol
    cfg_ivol = copy.deepcopy(CONFIG)
    cfg_ivol["n_studierende"] = 50000
    cfg_ivol["log_every_n_studis"] = 200000
    cfg_ivol["rct_support_uptake"] = True
    cfg_ivol["rct_rates"] = dict(rates)
    s_init_50k = generiere_studierende(stamm, np.random.default_rng(99999), cfg=cfg_ivol)
    s_ivol = simuliere_verlaeufe(s_init_50k, stamm, np.random.default_rng(99999 + 100), cfg=cfg_ivol, population_seed=99999)

    cnt_ivol = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}
    drop_ivol = 0
    for s in s_ivol:
        grad = bool(s.abschluss_erreicht and not s.exmatrikuliert)
        if not grad and (s.abgebrochen or s.exmatrikuliert or len(s.einschreibungen) >= 16):
            drop_ivol += 1
        for t in s.support_teilnahmen:
            cnt_ivol[ang_typ[t["angebot_id"]]] += 1

    tot_ivol = sum(cnt_ivol.values())
    tot_a = vol_data["total_participations"]["world_A"]
    drop_rate_ivol = round(drop_ivol / 50000.0, 5)
    drop_a = float(gt_data["simulator_ground_truth"]["dropout_rates"]["A"])
    drop_b = float(gt_data["simulator_ground_truth"]["dropout_rates"]["B"])
    drop_i = float(gt_data["simulator_ground_truth"]["dropout_rates"]["I"])

    vol_data["world_I_vol_matched"] = {
        "description": "Auf realisierte Gesamt- und Kanalteilnahmen von Welt A nachkalibrierte Zufallswelt (ohne Selbstselektion)",
        "calibrated_rct_rates": rates,
        "dropout_rate_I_vol": drop_rate_ivol,
        "dropout_rate_I_vol_pct": round(drop_rate_ivol * 100.0, 2),
        "total_participations_I_vol": int(tot_ivol),
        "ratio_I_vol_to_A": round(tot_ivol / max(tot_a, 1), 4),
        "by_channel": {
            ch: {
                "world_A": int(target_by_ch[ch]),
                "world_I_vol": int(cnt_ivol[ch]),
                "ratio_I_vol_to_A": round(cnt_ivol[ch] / max(target_by_ch[ch], 1), 4),
            }
            for ch in ("fachlich", "ueberfachlich", "psychosozial")
        },
        "arr_equal_offer_rate_I_vs_B_pp": round((drop_b - drop_i) * 100.0, 2),
        "arr_volume_adjustment_I_vol_vs_I_pp": round((drop_i - drop_rate_ivol) * 100.0, 2),
        "arr_equal_realized_volume_I_vol_vs_B_pp": round((drop_b - drop_rate_ivol) * 100.0, 2),
        "arr_pure_sorting_at_equal_volume_A_vs_I_vol_pp": round((drop_rate_ivol - drop_a) * 100.0, 2),
    }
    print(
        f"  -> Welt I_vol fertig: Teilnahmen={tot_ivol:,} vs. Welt A={tot_a:,} "
        f"(Ratio={tot_ivol/tot_a:.4f}), Dropout={drop_rate_ivol*100:.2f}%, "
        f"ARR(I_vol vs B)={(drop_b-drop_rate_ivol)*100:+.2f} pp, "
        f"Sortiergewinn(A vs I_vol)={(drop_rate_ivol-drop_a)*100:+.2f} pp"
    )

    # B2: Exakter 1-Schritt do(I(A_{2,k}>0)=1)-Abgleich auf Semester 2 (N=50.000) vs. Oracle G-Computation Sem. 2
    s01_u_a = REPO_ROOT / "data_v5_grid" / "S01_baseline" / "universe_A"
    panel_ora, feat_ora, *_ = fb.build_semester_panel_df(s01_u_a, mode="oracle", temporal="prev")
    treat_cols = ["fach_supp_count", "uebf_supp_count", "psych_supp_count"]
    conf_ora = [c for c in feat_ora if c not in treat_cols and c in panel_ora.columns]
    tr_ids, _, te_ids = fb.split_student_ids(panel_ora["studierenden_id"].unique(), seed=42)
    df_tr = panel_ora[panel_ora["studierenden_id"].isin(tr_ids)].reset_index(drop=True)
    df_te_s2 = panel_ora[(panel_ora["studierenden_id"].isin(te_ids)) & (panel_ora["t_stop"] == 2)].reset_index(drop=True)

    X_g_tr = np.column_stack([
        df_tr[conf_ora].fillna(0.0).values,
        (df_tr[treat_cols].values > 0).astype(float),
        df_tr["t_stop"].values,
    ])
    q_mod = HistGradientBoostingClassifier(max_iter=150, max_depth=6, random_state=42).fit(X_g_tr, df_tr["event"].values.astype(int))
    W_s2 = df_te_s2[conf_ora].fillna(0.0).values
    t_s2 = df_te_s2["t_stop"].values
    r0_gcomp_s2 = float(np.mean(q_mod.predict_proba(np.column_stack([W_s2, np.zeros((len(df_te_s2), 3)), t_s2]))[:, 1]))

    with ProcessPoolExecutor(max_workers=4, initializer=_init_worker_single_thread) as ex:
        do_maps = dict(ex.map(_simulate_step2_do_worker, [(k, 50000, 99999) for k in ("none", "fachlich", "ueberfachlich", "psychosozial")]))

    common_s2 = sorted(do_maps["none"].keys())
    r0_true_s2 = float(np.mean([do_maps["none"][sid] for sid in common_s2]))
    exact_s2_comp: Dict[str, Any] = {}
    for k_idx, dim in enumerate(("fachlich", "ueberfachlich", "psychosozial")):
        rk_true = float(np.mean([do_maps[dim][sid] for sid in common_s2 if sid in do_maps[dim]]))
        rr_true = rk_true / max(r0_true_s2, 1e-9)
        A_cf = np.zeros((len(df_te_s2), 3))
        A_cf[:, k_idx] = 1.0
        rk_gcomp = float(np.mean(q_mod.predict_proba(np.column_stack([W_s2, A_cf, t_s2]))[:, 1]))
        rr_gcomp = rk_gcomp / max(r0_gcomp_s2, 1e-9)
        exact_s2_comp[dim] = {
            "exact_estimand_match": True,
            "true_sem2_do_all_rr": round(rr_true, 4),
            "oracle_gcomp_sem2_do_all_rr": round(rr_gcomp, 4),
            "bias_oracle_gcomp_vs_true_do_all": round(rr_gcomp - rr_true, 4),
        }
    vol_data["step2_do_all_exact_match"] = exact_s2_comp
    vol_path.write_text(json.dumps(vol_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  -> Sem.-2 do(A=1) Exact-Match gespeichert: {exact_s2_comp}")


def step3_compute_selection_bias_ladder() -> None:
    print("\n[3/6] Berechne 7-stufige Übersicht zur Kontrolle des dynamischen Selektionsbias ...")
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.data_engine.config import CONFIG
    import deepsupport.data_engine.feature_builder as fb
    from deepsupport.evaluation.causal_ground_truth_benchmark import run_causal_estimators_on_panel
    from deepsupport.simulation.sensitivity_grid import UNIVERSES, _simulate_single_universe_worker

    def _eval_7_rungs(u_a_dir: Path) -> Dict[str, Any]:
        # 1. blind (nur statische Eingangsmerkmale HZB + Erwerb + Demografie + Studiengang)
        p_blind, f_blind, *_ = fb.build_semester_panel_df(u_a_dir, mode="blind", temporal="prev")
        r_blind = run_causal_estimators_on_panel(p_blind, f_blind, mode="blind", seed=42)

        # 2. gradeblind prev (dynamische Fehlversuche + CP-Rückstand, ohne Noten)
        p_gb, f_gb, *_ = fb.build_semester_panel_df(u_a_dir, mode="gradeblind", temporal="prev")
        r_gb = run_causal_estimators_on_panel(p_gb, f_gb, mode="gradeblind", seed=42)

        # 3. standard prev (lokale Vorsemester-Noten + Fehlversuche + CP-Rückstand)
        p_prev, f_prev, *_ = fb.build_semester_panel_df(u_a_dir, mode="standard", temporal="prev")
        r_prev = run_causal_estimators_on_panel(p_prev, f_prev, mode="standard", seed=42)

        # 4. standard cum (kumulative Vorhistorie)
        p_cum, f_cum, *_ = fb.build_semester_panel_df(u_a_dir, mode="standard", temporal="cum")
        r_cum = run_causal_estimators_on_panel(p_cum, f_cum, mode="standard", seed=42)

        # 5. Gleichzeitige Semesternoten, Fehlversuche & erworbene CP (Mediator-/Overadjustment-Falle!)
        f_med = list(f_prev) + [c for c in ("note_clean", "is_fail", "cp_earned") if c in p_prev.columns and c not in f_prev]
        r_med = run_causal_estimators_on_panel(p_prev, f_med, mode="standard_mediator_overadjusted", seed=42)

        # 6. oracle prev (inkl. verzögerter latenter Zustände: Motivation, Soziale Integration, Erwartete Note, Overload)
        p_ora, f_ora, *_ = fb.build_semester_panel_df(u_a_dir, mode="oracle", temporal="prev")
        r_ora = run_causal_estimators_on_panel(p_ora, f_ora, mode="oracle", seed=42)

        def _extract(est_dict: Dict[str, Any], key: str) -> Dict[str, float]:
            return {d: round(float(est_dict[key][d]), 4) for d in ("fachlich", "ueberfachlich", "psychosozial")}

        return {
            "rung_0_naive_unadjusted": {
                "naive_rr": _extract(r_prev, "naive_unadjusted"),
            },
            "rung_1_static_blind_hzb_erwerb": {
                "extended_cox_hr": _extract(r_blind, "extended_cox_tvc"),
                "msm_cloglog_hr": _extract(r_blind, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _extract(r_blind, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_2_contemporaneous_mediator_trap": {
                "extended_cox_hr": _extract(r_med, "extended_cox_tvc"),
                "msm_cloglog_hr": _extract(r_med, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _extract(r_med, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_3_dynamic_gradeblind_prev": {
                "extended_cox_hr": _extract(r_gb, "extended_cox_tvc"),
                "msm_cloglog_hr": _extract(r_gb, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _extract(r_gb, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_4_dynamic_standard_prev": {
                "extended_cox_hr": _extract(r_prev, "extended_cox_tvc"),
                "msm_cloglog_hr": _extract(r_prev, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _extract(r_prev, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_5_dynamic_standard_cum": {
                "extended_cox_hr": _extract(r_cum, "extended_cox_tvc"),
                "msm_cloglog_hr": _extract(r_cum, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _extract(r_cum, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_6_dynamic_oracle_latent": {
                "extended_cox_hr": _extract(r_ora, "extended_cox_tvc"),
                "msm_cloglog_hr": _extract(r_ora, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _extract(r_ora, "dml_multivariate_robinson_rr_step_binary"),
            },
        }

    s01_u_a = REPO_ROOT / "data_v5_grid" / "S01_baseline" / "universe_A"
    res_s01 = _eval_7_rungs(s01_u_a)

    with tempfile.TemporaryDirectory(prefix="s00_ladder_") as tmp:
        tmp_p = Path(tmp)
        cfg_s00 = copy.deepcopy(CONFIG)
        cfg_s00["n_studierende"] = 50000
        cfg_s00["log_every_n_studis"] = 200000
        cfg_s00["support_effect_multiplier"] = 0.0
        cfg_s00["support_kosten_faktor"] = 0.0
        cfg_s00["overload_penalty_factor"] = 0.0
        cfg_s00["overload_penalty_cap"] = 0.0
        _simulate_single_universe_worker(("S00_ladder", "A", UNIVERSES["A"], cfg_s00, 99999, True, str(tmp_p)))
        u_a_s00 = tmp_p / "S00_ladder" / "universe_A"
        aggregiere_daten(u_a_s00, backend="duckdb")
        res_s00 = _eval_7_rungs(u_a_s00)

    out_p = REPO_ROOT / "outputs" / "S01_baseline_v5" / "metrics" / "selection_bias_control_overview.json"
    payload = {
        "n_students": 50000,
        "population_seed": 99999,
        "S01_baseline_active_effects": res_s01,
        "S00_placebo_sharp_null": res_s00,
    }
    out_p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  -> Geschrieben: {out_p.relative_to(REPO_ROOT).as_posix()}")


def _stage2_policy_refresh_worker(args: tuple) -> Tuple[int, Dict[str, Any]]:
    seed_idx, pop_seed, n_students = args
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.data_engine.config import CONFIG
    from deepsupport.runners.run_overnight_extensions_v5 import POLICY_BUDGETS, _evaluate_branched_t2_custom
    from deepsupport.simulation.sensitivity_grid import (
        CONTROL_UNIVERSES_V5,
        UNIVERSES,
        _simulate_single_universe_worker,
        materialize_branched_landmark_from_exports,
    )

    with tempfile.TemporaryDirectory(prefix=f"s2_pol_{seed_idx:02d}_") as tmp:
        tmp_p = Path(tmp)
        scen_id = f"s2_{seed_idx:02d}"
        scen_dir = tmp_p / scen_id
        cfg_s = copy.deepcopy(CONFIG)
        cfg_s["n_studierende"] = int(n_students)
        cfg_s["log_every_n_studis"] = 200000
        _simulate_single_universe_worker((scen_id, "A", UNIVERSES["A"], cfg_s, pop_seed, True, str(tmp_p)))
        _simulate_single_universe_worker((scen_id, "B_t2", CONTROL_UNIVERSES_V5["B_t2"], cfg_s, pop_seed, True, str(tmp_p)))
        aggregiere_daten(scen_dir / "universe_A", backend="duckdb")
        materialize_branched_landmark_from_exports(scen_dir, t0=2)
        pol_t2 = _evaluate_branched_t2_custom(scen_dir, budgets=POLICY_BUDGETS, seed=42 + seed_idx)
    return seed_idx, pol_t2


def _stage3_policy_refresh_worker(args: tuple) -> Tuple[int, Dict[str, Any]]:
    seed_idx, pop_seed, n_students = args
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.data_engine.config import CONFIG
    from deepsupport.runners.run_overnight_extensions_v5 import _evaluate_branched_t2_custom
    from deepsupport.simulation.sensitivity_grid import (
        CONTROL_UNIVERSES_V5,
        UNIVERSES,
        _simulate_single_universe_worker,
        materialize_branched_landmark_from_exports,
    )

    specs = [
        ("P1_baseline", {}, None),
        ("P3_small_train_N1200", {}, 1200),
        ("P2_high_exam_noise", {"gewicht_rauschen": 0.36}, None),
        ("P4_weak_homogeneous_rct", {"support_effect_multiplier": 0.5, "rct_support_uptake": True}, None),
    ]
    out_stress: Dict[str, Any] = {}
    with tempfile.TemporaryDirectory(prefix=f"s3_pol_{seed_idx:02d}_") as tmp:
        tmp_p = Path(tmp)
        base_dir = None
        for p_id, p_ov, max_tr in specs:
            if p_id == "P3_small_train_N1200" and base_dir is not None:
                out_stress[p_id] = _evaluate_branched_t2_custom(
                    base_dir, budgets=(0.10, 0.20), max_train_students=max_tr, seed=42 + seed_idx
                )
                continue
            scen_id = f"{p_id}_{seed_idx:02d}"
            scen_dir = tmp_p / scen_id
            cfg_p = copy.deepcopy(CONFIG)
            cfg_p["n_studierende"] = int(n_students)
            cfg_p["log_every_n_studis"] = 200000
            cfg_p.update(p_ov)
            _simulate_single_universe_worker((scen_id, "A", UNIVERSES["A"], cfg_p, pop_seed, True, str(tmp_p)))
            _simulate_single_universe_worker((scen_id, "B_t2", CONTROL_UNIVERSES_V5["B_t2"], cfg_p, pop_seed, True, str(tmp_p)))
            aggregiere_daten(scen_dir / "universe_A", backend="duckdb")
            materialize_branched_landmark_from_exports(scen_dir, t0=2)
            out_stress[p_id] = _evaluate_branched_t2_custom(
                scen_dir, budgets=(0.10, 0.20), max_train_students=max_tr, seed=42 + seed_idx
            )
            if p_id == "P1_baseline":
                base_dir = scen_dir
    return seed_idx, out_stress


def step4_refresh_multiseed_policy_tables(max_workers: int = 6) -> None:
    print(f"\n[4/6] Aktualisiere 20-Seed Policy-Tabellen in Stage 2 & Stage 3 parallel ({max_workers} Worker) ...")
    from deepsupport.runners.run_overnight_extensions_v5 import _aggregate_stage2, _aggregate_stage3

    s2_root = REPO_ROOT / "outputs" / "overnight_v5_extensions" / "stage2_multiseed_dl_and_policy"
    s3_root = REPO_ROOT / "outputs" / "overnight_v5_extensions" / "stage3_falsification_and_policy_stress"

    t0 = time.time()
    s2_tasks = [(i, 20000 + i, 20000) for i in range(20)]
    s2_pol_by_idx: Dict[int, Dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as ex:
        futs = [ex.submit(_stage2_policy_refresh_worker, t) for t in s2_tasks]
        for fut in as_completed(futs):
            idx, pol = fut.result()
            s2_pol_by_idx[idx] = pol

    s2_records: List[Dict[str, Any]] = []
    for i in range(20):
        rf = s2_root / "per_seed" / f"seed_{i:02d}_{20000 + i}" / "seed_record.json"
        rec = json.loads(rf.read_text(encoding="utf-8"))
        rec["policy_t2_multi_budget"] = s2_pol_by_idx[i]
        rf.write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
        s2_records.append(rec)
    s2_agg = _aggregate_stage2(s2_records)
    (s2_root / "stage2_multiseed_summary.json").write_text(json.dumps(s2_agg, indent=2, ensure_ascii=False), encoding="utf-8")
    b10_s2 = s2_agg["policy_t2_multi_budget_summary"]["budget_10pct"]["strategies_prevented_per_1000"]
    print(
        f"  -> Stage 2 (20 Seeds) aktualisiert in {time.time()-t0:.1f}s: "
        f"10% Budget -> 2-Var={b10_s2['admin_rule_2var']['mean']:.2f} | "
        f"ML-Risk={b10_s2['ml_risk_score']['mean']:.2f} | "
        f"T-Learner={b10_s2['t_learner_cate']['mean']:.2f} | "
        f"DR-AIPW={b10_s2['dr_aipw_cate']['mean']:.2f} | "
        f"Omniscient={b10_s2['omniscient_outcome_bound']['mean']:.2f}"
    )

    t1 = time.time()
    s3_tasks = [(i, 30000 + i, 20000) for i in range(20)]
    s3_pol_by_idx: Dict[int, Dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as ex:
        futs3 = [ex.submit(_stage3_policy_refresh_worker, t) for t in s3_tasks]
        for fut in as_completed(futs3):
            idx, pol_s = fut.result()
            s3_pol_by_idx[idx] = pol_s

    s3_records: List[Dict[str, Any]] = []
    for i in range(20):
        rf3 = s3_root / "per_seed" / f"seed_{i:02d}_{30000 + i}" / "seed_record.json"
        rec3 = json.loads(rf3.read_text(encoding="utf-8"))
        rec3["policy_stress"] = s3_pol_by_idx[i]
        rf3.write_text(json.dumps(rec3, indent=2, ensure_ascii=False), encoding="utf-8")
        s3_records.append(rec3)
    s3_agg = _aggregate_stage3(s3_records)
    (s3_root / "stage3_falsification_stress_summary.json").write_text(json.dumps(s3_agg, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  -> Stage 3 Policy-Stress (20 Seeds) aktualisiert in {time.time()-t1:.1f}s.")


def step5_render_all_reports() -> None:
    print("\n[5/6] Rendere alle 6 aktiven Referenzdokumente via render_v5_reports.py ...")
    from scripts.run_final_v52_completion import step4_sanitize_paths_and_export_lockfile
    step4_sanitize_paths_and_export_lockfile()
    from deepsupport.evaluation.render_v5_reports import main as render_main
    render_main()


def step6_verify_all_gates() -> None:
    print("\n[6/6] Starte strenge Verifikation (pytest, provenance_auditor inkl. Integer, prose_auditor, Link-Check) ...")
    active_docs = [
        "README.md",
        "LIMITATIONEN_FUTURE_WORK.md",
        "docs/EXECUTIVE_SUMMARY_EN.md",
        "docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md",
        "docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md",
        "docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md",
        "docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md",
    ]
    subprocess.run([sys.executable, "-m", "pytest", "tests", "-v"], cwd=REPO_ROOT, check=True)
    subprocess.run(
        [sys.executable, "src/deepsupport/evaluation/provenance_auditor.py", "--strict", *active_docs],
        cwd=REPO_ROOT,
        check=True,
    )
    subprocess.run(
        [sys.executable, "src/deepsupport/evaluation/prose_auditor.py", "--strict", *active_docs],
        cwd=REPO_ROOT,
        check=True,
    )

    md_files = [REPO_ROOT / "README.md", REPO_ROOT / "LIMITATIONEN_FUTURE_WORK.md", *sorted((REPO_ROOT / "docs").rglob("*.md"))]
    strict_no_file_uri_docs = {
        *active_docs,
        "docs/README.md",
        "docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md",
        "docs/04_causal_and_simulation/config_audit_und_v5_roadmap.md",
        "docs/04_causal_and_simulation/grundlagen_survival_analyse_und_zensierung.md",
        "docs/04_causal_and_simulation/simulation_kausal_doku.md",
        "docs/07_conversation_logs/00_Historisches_Gesamtprotokoll.md",
        "docs/07_conversation_logs/2026_12_07_V52_Master_Audit_Multiseed_Grid_and_Review_Hardening.md",
        "docs/08_project_evolution/DeepSupport_Projektentwicklung.md",
        "docs/08_project_evolution/Done.md",
        "docs/08_project_evolution/ToDo.md",
    }
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    broken = []
    file_uris = []
    for md in md_files:
        rel_posix = md.relative_to(REPO_ROOT).as_posix()
        enforce_no_file_uri = rel_posix in strict_no_file_uri_docs
        txt = md.read_text(encoding="utf-8", errors="ignore")
        for m in link_re.finditer(txt):
            href = m.group(1).strip()
            if href.startswith("file://"):
                if enforce_no_file_uri:
                    file_uris.append((rel_posix, href))
                continue
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_part = href.split("#", 1)[0].strip()
            if not target_part:
                continue
            resolved = (md.parent / target_part).resolve()
            if not resolved.exists():
                broken.append((rel_posix, href))
    if file_uris or broken:
        raise AssertionError(f"Markdown-Link-Fehler gefunden! file_uris={file_uris}, broken={broken}")
    print(f"  -> [LINK-CHECK OK] {len(md_files)} Markdown-Dateien geprüft: 0 gebrochene Links, 0 file://-URIs in aktiven V5-Dokumenten.")
    print("\n=== ALLE V5.3 QUALITÄTS-GATES ERFOLGREICH BESTANDEN ===")


if __name__ == "__main__":
    if "--verify-only" not in sys.argv:
        step1_refresh_s01_causal_benchmark()
        step2_compute_world_i_vol_and_exact_step2_do()
        step3_compute_selection_bias_ladder()
        step4_refresh_multiseed_policy_tables(max_workers=6)
    step5_render_all_reports()
    step6_verify_all_gates()
