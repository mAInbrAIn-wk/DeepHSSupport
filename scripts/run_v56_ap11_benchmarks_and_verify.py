"""
DeepSupport V5.6 (AP 11 — Review #5 Hardening & Scientific Extensions) Master-Runner
====================================================================================
Berechnet nach Abschluss von `task-2718` sämtliche V5.6-Artefakte auf **DGP V5.1**
parallelisiert und zerstörungsfrei in den `*_v51`-Verzeichnissen:

  1. `S01_baseline_v51/metrics/causal_ground_truth_benchmark.json`:
     - Drei-Zustands-Endpunktvertrag (`abschluss`, `beobachteter_abbruch`, `aktiv_am_horizont`)
       und Dual-Endpunkt-Vergleich (`y_noncompletion_h16` vs. `y_observed_dropout`, `AP 11.1`)
     - Ex-ante-Obergrenze (`exante_conditional_oracle_bound`, `K = 20` Zukunftsreplikate) vs.
       Ex-post-Obergrenze (`omniscient_outcome_bound`) inkl. unverzerrter ANOVA-Varianzzerlegung
       und ohne veraltete `oracle_true_cate`-Aliase (`AP 11.4`)
     - Vollständige Ressourcenbilanz je Strategie (Angebote, realisierte Teilnahmen, Stunden,
       verhinderte Abbrüche pro 100 Angebote & pro 1.000 Stunden + Stunden-Greedy, `AP 11.5`).
  2. `S01_baseline_v51/metrics/world_I_realized_volume_audit.json`,
     `S01_baseline_v51/metrics/selection_bias_control_overview.json` &
     `S01_baseline_v51/metrics/v51_grid_causal_sweep_summary.json` auf `data_v51_grid/`.
  3. Aktualisierung des Policy-Blocks über alle `R = 20` Seeds in
     `outputs/overnight_v51_extensions/stage2_multiseed_dl_and_policy/` inkl. Ex-ante-Grenze
     (`K = 12`), Ressourcenbilanz je Seed und Entfernung von `oracle_true_cate`/`oracle_feature_cate`.
  4. `outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json`:
     - `N_ref = 50.000` + **`R = 100` Multi-Seed-Replikationen** (`N = 20.000`)
     - Exakte `world_direct_only`-Zerlegung (`complier_assignment_effect = direct + true_treatment_late`),
       Identifikationsstatus, 3-Zustands-Endpunkttabelle & parameterneutrale Schlüssel (`AP 11.2`).
  5. `S01_baseline_v51/metrics/psychosocial_feedback_mechanism_experiment.json`:
     - Kontrolliertes Mechanismus-Experiment (`AP 11.8`, `R = 20` Seeds × `N = 20.000` unter
       `S00_placebo_null` + aktiver `N = 50.000`-Kontrast `S19_psych_grade_feedback`):
       Prüft vorab registriert, wie Noten-Rückkopplung und reduzierte exogene Drift die
       `standard`–`oracle`-Lücke auf `psychosozial` schließen, während `fachlich` bei `1,00` bleibt.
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
import tempfile
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
for _p in (str(REPO_ROOT), str(SRC_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

os.environ.setdefault("PYTHONUNBUFFERED", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")


def _init_worker_single_thread() -> None:
    for ev in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[ev] = "1"


def _atomic_write_json(path: Path, payload: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


# =============================================================================
# Schritt 1: S01_baseline_v51 Kausal-, Ex-ante- & Ressourcen-Benchmark (N=50k)
# =============================================================================

def step1_run_s01_v51_causal_and_exante_benchmark(max_workers: int = 5) -> Dict[str, Any]:
    t0 = time.time()
    print("\n" + "=" * 88)
    print("  [1/5] S01_baseline_v51: 3-Zustands-Endpunkte, Ex-ante-Orakel (K=20) & Ressourcenbilanz")
    print("=" * 88)
    from deepsupport.data_engine.config import CONFIG
    import deepsupport.data_engine.feature_builder as fb
    from deepsupport.evaluation.causal_ground_truth_benchmark import (
        compute_simulator_ground_truth,
        load_universe_outcomes,
        run_causal_estimators_on_panel,
        run_policy_targeting_showcase,
    )
    from deepsupport.evaluation.table_renderer import write_run_manifest

    scen_dir = REPO_ROOT / "data_v51_grid" / "S01_baseline"
    u_a_dir = scen_dir / "universe_A"
    out_dir = REPO_ROOT / "outputs" / "S01_baseline_v51"
    out_json = out_dir / "metrics" / "causal_ground_truth_benchmark.json"

    universes = load_universe_outcomes(scen_dir)
    gt = compute_simulator_ground_truth(scen_dir, universes)

    panel_std, feat_std, *_ = fb.build_semester_panel_df(u_a_dir, mode="standard", temporal="prev")
    est_std = run_causal_estimators_on_panel(panel_std, feat_std, mode="standard")

    panel_ora, feat_ora, *_ = fb.build_semester_panel_df(u_a_dir, mode="oracle", temporal="prev")
    est_ora = run_causal_estimators_on_panel(panel_ora, feat_ora, mode="oracle")

    panel_std_rc, feat_std_rc, *_ = fb.build_semester_panel_df(
        u_a_dir, mode="standard", temporal="prev", right_censor_timeout=True
    )
    est_std_rc = run_causal_estimators_on_panel(panel_std_rc, feat_std_rc, mode="standard")

    policy = run_policy_targeting_showcase(
        scen_dir,
        universes,
        population_seed=99999,
        n_boot=500,
        run_branched_t2=True,
        n_exante_replicates=20,
        exante_max_workers=max_workers,
    )

    manifest_p = write_run_manifest(
        out_dir,
        run_id="causal_benchmark_S01_baseline_v51_ap11",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=99999,
        split_seed=42,
        n_students=int(len(universes["A"])),
        data_dir="data_v51_grid/S01_baseline",
        project_root=REPO_ROOT,
        extra={"exante_replicates_K": 20, "endpoint": "y_noncompletion_h16"},
    )
    payload = {
        "scenario": "S01_baseline",
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "endpoint": "y_noncompletion_h16",
        "scenario_dir": "data_v51_grid/S01_baseline",
        "manifest_path": manifest_p.resolve().relative_to(REPO_ROOT.resolve()).as_posix(),
        "elapsed_seconds": round(time.time() - t0, 2),
        "simulator_ground_truth": gt,
        "estimators_standard": est_std,
        "estimators_standard_right_censored_sem16": est_std_rc,
        "estimators_oracle": est_ora,
        "policy_targeting_showcase": policy,
    }
    _atomic_write_json(out_json, payload)

    b10 = policy["t2_branched_landmark"]["policies_by_budget"]["budget_10pct"]
    vd = policy["t2_branched_landmark"]["exante_vs_expost_variance_decomposition"]
    print(
        f"  [OK] S01_baseline_v51 fertig in {time.time()-t0:.1f}s:\n"
        f"       10% Budget -> 2-Var={b10['admin_rule_2var']['cohort_arr_pp']:+.2f} pp | "
        f"ML-Risk={b10['ml_risk_score']['cohort_arr_pp']:+.2f} pp | "
        f"DR-AIPW={b10['dr_aipw_cate']['cohort_arr_pp']:+.2f} pp "
        f"({b10['dr_aipw_cate']['realized_support_hours']:.0f} h) | "
        f"Pilot={b10['pilot_regime_cate']['cohort_arr_pp']:+.2f} pp | "
        f"Oracle-Paired={b10['oracle_features_paired_learner']['cohort_arr_pp']:+.2f} pp | "
        f"Ex-ante-Bound={b10['exante_conditional_oracle_bound']['cohort_arr_pp']:+.2f} pp | "
        f"Ex-post-Omniscient={b10['omniscient_outcome_bound']['cohort_arr_pp']:+.2f} pp\n"
        f"       Post-t0 irreduzibler Rauschanteil an Var(g_i): {vd['irreducible_post_t0_noise_variance_share_pct']:.1f}%"
    )
    return payload


# =============================================================================
# Schritt 2: Welt-I/I_vol-Volumenaudit, 7-Stufen-Selektionsleiter & 16-Szenarien-Sweep auf V5.1
# =============================================================================

def _simulate_step2_do_worker_v51(args: tuple) -> Tuple[str, Dict[str, int]]:
    key, n_students, pop_seed = args
    from deepsupport.data_engine.config import CONFIG
    from deepsupport.simulation.engine import generiere_stammdaten, generiere_studierende, simuliere_verlaeufe

    stamm = generiere_stammdaten()
    cfg_w = copy.deepcopy(CONFIG)
    cfg_w["n_studierende"] = int(n_students)
    cfg_w["max_simulations_semester"] = 2
    cfg_w["log_every_n_studis"] = max(200000, int(n_students) + 1)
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


def _sweep_single_scenario_worker(sc_id: str) -> Tuple[str, Dict[str, Any]]:
    import deepsupport.data_engine.feature_builder as fb
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.evaluation.causal_ground_truth_benchmark import (
        compute_simulator_ground_truth,
        load_universe_outcomes,
        run_causal_estimators_on_panel,
        run_policy_targeting_showcase,
    )

    sc_dir = REPO_ROOT / "data_v51_grid" / sc_id
    u_a = sc_dir / "universe_A"
    if not (u_a / "agg_abschluesse.csv").exists():
        aggregiere_daten(u_a, backend="duckdb")

    u_out = load_universe_outcomes(sc_dir)
    gt = compute_simulator_ground_truth(sc_dir, u_out)

    p_std, f_std, *_ = fb.build_semester_panel_df(u_a, mode="standard", temporal="prev")
    e_std = run_causal_estimators_on_panel(p_std, f_std, mode="standard", seed=42)
    p_ora, f_ora, *_ = fb.build_semester_panel_df(u_a, mode="oracle", temporal="prev")
    e_ora = run_causal_estimators_on_panel(p_ora, f_ora, mode="oracle", seed=42)

    pol = run_policy_targeting_showcase(
        sc_dir, u_out, population_seed=99999, n_boot=0, run_branched_t2=True, n_exante_replicates=0
    )
    b10 = pol["t2_branched_landmark"]["policies_by_budget"]["budget_10pct"]
    return sc_id, {
        "simulator_ground_truth": {
            "dropout_rates": gt["dropout_rates"],
            "knockout_rr": gt["knockout_rr"],
            "knockout_arr_pp": gt["knockout_arr_pp"],
        },
        "estimators_standard_summary": {
            k: {d: e_std[k][d] for d in ("fachlich", "ueberfachlich", "psychosozial")}
            for k in (
                "naive_unadjusted",
                "extended_cox_tvc",
                "msm_iptw_cloglog_hr",
                "dml_multivariate_robinson_rr_step_binary",
                "gcomp_step_standardized_rr",
            )
        },
        "estimators_oracle_summary": {
            k: {d: e_ora[k][d] for d in ("fachlich", "ueberfachlich", "psychosozial")}
            for k in (
                "extended_cox_tvc",
                "msm_iptw_cloglog_hr",
                "dml_multivariate_robinson_rr_step_binary",
                "gcomp_step_standardized_rr",
            )
        },
        "policy_t2_10pct_arr_pp": {
            k: b10[k]["cohort_arr_pp"]
            for k in ("random_lottery", "admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate", "pilot_regime_cate", "omniscient_outcome_bound")
            if k in b10
        },
    }


def step2_run_v51_volume_audit_selection_ladder_and_grid_sweep(max_workers: int = 5) -> None:
    t0 = time.time()
    print("\n" + "=" * 88)
    print("  [2/5] Welt-I/I_vol-Volumenaudit, 7-Stufen-Selektionsbias-Leiter & S01-S16 Kausal-Sweep")
    print("=" * 88)
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.data_engine.config import CONFIG
    import deepsupport.data_engine.feature_builder as fb
    from deepsupport.evaluation.causal_ground_truth_benchmark import run_causal_estimators_on_panel
    from deepsupport.simulation.engine import generiere_stammdaten, generiere_studierende, simuliere_verlaeufe
    from deepsupport.simulation.sensitivity_grid import GRID_SCENARIOS, UNIVERSES, _simulate_single_universe_worker

    s01_dir = REPO_ROOT / "data_v51_grid" / "S01_baseline"
    s01_m = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics"
    gt_data = json.loads((s01_m / "causal_ground_truth_benchmark.json").read_text(encoding="utf-8"))

    stamm = generiere_stammdaten()
    ang_records = stamm["support_angebote_df"].to_dict("records")
    ang_typ = {r["angebot_id"]: str(r["typ"]) for r in ang_records}
    ang_cost = {r["angebot_id"]: int(r["kosten_h"]) for r in ang_records}

    def _counts_and_hours(csv_p: Path) -> Tuple[Dict[str, int], Dict[str, int]]:
        df_st = pd.read_csv(csv_p)
        cnt_ch = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}
        hrs_ch = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}
        if not df_st.empty:
            for aid, cnt in df_st["angebot_id"].value_counts().to_dict().items():
                ch = ang_typ[aid]
                cnt_ch[ch] += int(cnt)
                hrs_ch[ch] += int(cnt) * ang_cost[aid]
        return cnt_ch, hrs_ch

    cnt_a, hrs_a = _counts_and_hours(s01_dir / "universe_A" / "support_teilnahmen.csv")
    cnt_i, hrs_i = _counts_and_hours(s01_dir / "universe_I" / "support_teilnahmen.csv")
    tot_a, tot_i = sum(cnt_a.values()), sum(cnt_i.values())

    # Kalibriere Welt I_vol auf exakte realisierte Kanal-Teilnahmen von Welt A (auf DGP V5.1 bereits sehr nahe an Welt I!)
    meta_i = json.loads((s01_dir / "universe_I" / "generation_metadata.json").read_text(encoding="utf-8"))
    rates = dict(meta_i["config"].get("rct_rates", CONFIG["rct_rates"]))
    for ch in ("fachlich", "ueberfachlich", "psychosozial"):
        if cnt_i[ch] > 0:
            rates[ch] = round(float(np.clip(rates[ch] * (cnt_a[ch] / float(cnt_i[ch])), 0.002, 0.85)), 6)

    for _ in range(2):
        cfg_cal = copy.deepcopy(CONFIG)
        cfg_cal["n_studierende"] = 10000
        cfg_cal["log_every_n_studis"] = 200000
        cfg_cal["rct_support_uptake"] = True
        cfg_cal["rct_rates"] = dict(rates)
        s_init = generiere_studierende(stamm, np.random.default_rng(99999), cfg=cfg_cal)
        s_res = simuliere_verlaeufe(s_init, stamm, np.random.default_rng(99999 + 100), cfg=cfg_cal, population_seed=99999)
        c10 = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}
        for s in s_res:
            for t in s.support_teilnahmen:
                c10[ang_typ[t["angebot_id"]]] += 1
        for ch in ("fachlich", "ueberfachlich", "psychosozial"):
            sc50 = c10[ch] * 5.0
            if sc50 > 0:
                rates[ch] = round(float(np.clip(rates[ch] * (cnt_a[ch] / sc50), 0.002, 0.85)), 6)

    cfg_ivol = copy.deepcopy(CONFIG)
    cfg_ivol["n_studierende"] = 50000
    cfg_ivol["log_every_n_studis"] = 200000
    cfg_ivol["rct_support_uptake"] = True
    cfg_ivol["rct_rates"] = dict(rates)
    s_init50 = generiere_studierende(stamm, np.random.default_rng(99999), cfg=cfg_ivol)
    s_ivol = simuliere_verlaeufe(s_init50, stamm, np.random.default_rng(99999 + 100), cfg=cfg_ivol, population_seed=99999)

    cnt_ivol = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}
    hrs_ivol = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}
    drop_ivol = 0
    obs_drop_ivol = 0
    for s in s_ivol:
        grad = bool(s.abschluss_erreicht and not s.exmatrikuliert)
        if not grad:
            drop_ivol += 1
            if s.abgebrochen or s.exmatrikuliert:
                obs_drop_ivol += 1
        for t in s.support_teilnahmen:
            aid = t["angebot_id"]
            ch = ang_typ[aid]
            cnt_ivol[ch] += 1
            hrs_ivol[ch] += ang_cost[aid]

    tot_ivol = sum(cnt_ivol.values())
    tot_h_a, tot_h_i, tot_h_ivol = sum(hrs_a.values()), sum(hrs_i.values()), sum(hrs_ivol.values())
    drop_rate_ivol = round(drop_ivol / 50000.0, 5)
    drop_a = float(gt_data["simulator_ground_truth"]["dropout_rates"]["A"])
    drop_b = float(gt_data["simulator_ground_truth"]["dropout_rates"]["B"])
    drop_i = float(gt_data["simulator_ground_truth"]["dropout_rates"]["I"])

    # Exakter Sem.-2 do(A_2=1)-Abgleich gegen Oracle G-Computation Sem. 2
    s01_u_a = s01_dir / "universe_A"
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
    q_mod = HistGradientBoostingClassifier(max_iter=150, max_depth=6, random_state=42).fit(
        X_g_tr, df_tr["event"].values.astype(int)
    )
    W_s2 = df_te_s2[conf_ora].fillna(0.0).values
    t_s2 = df_te_s2["t_stop"].values
    r0_gcomp_s2 = float(np.mean(q_mod.predict_proba(np.column_stack([W_s2, np.zeros((len(df_te_s2), 3)), t_s2]))[:, 1]))

    with ProcessPoolExecutor(max_workers=min(4, max_workers), initializer=_init_worker_single_thread) as ex:
        do_maps = dict(
            ex.map(
                _simulate_step2_do_worker_v51,
                [(k, 50000, 99999) for k in ("none", "fachlich", "ueberfachlich", "psychosozial")],
            )
        )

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

    vol_payload = {
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "endpoint": "y_noncompletion_h16",
        "n_students": 50000,
        "population_seed": 99999,
        "total_participations": {
            "world_A": int(tot_a),
            "world_I": int(tot_i),
            "ratio_I_to_A": round(tot_i / max(tot_a, 1), 4),
        },
        "by_channel": {
            ch: {
                "world_A": int(cnt_a[ch]),
                "world_I": int(cnt_i[ch]),
                "ratio_I_to_A": round(cnt_i[ch] / max(cnt_a[ch], 1), 4),
            }
            for ch in ("fachlich", "ueberfachlich", "psychosozial")
        },
        "total_realized_hours": {
            "world_A": int(tot_h_a),
            "world_I": int(tot_h_i),
            "world_I_vol": int(tot_h_ivol),
            "ratio_I_to_A": round(tot_h_i / max(tot_h_a, 1), 4),
            "ratio_I_vol_to_A": round(tot_h_ivol / max(tot_h_a, 1), 4),
            "by_channel": {
                ch: {
                    "world_A": int(hrs_a[ch]),
                    "world_I": int(hrs_i[ch]),
                    "world_I_vol": int(hrs_ivol[ch]),
                    "ratio_I_to_A": round(hrs_i[ch] / max(hrs_a[ch], 1), 4),
                    "ratio_I_vol_to_A": round(hrs_ivol[ch] / max(hrs_a[ch], 1), 4),
                }
                for ch in ("fachlich", "ueberfachlich", "psychosozial")
            },
        },
        "world_I_vol_matched": {
            "description": "Auf realisierte Gesamt- und Kanalteilnahmen von Welt A nachkalibrierte Zufallswelt (DGP V5.1)",
            "calibrated_rct_rates": rates,
            "dropout_rate_I_vol": drop_rate_ivol,
            "dropout_rate_I_vol_pct": round(drop_rate_ivol * 100.0, 2),
            "observed_dropout_rate_I_vol_pct": round(100.0 * obs_drop_ivol / 50000.0, 2),
            "total_participations_I_vol": int(tot_ivol),
            "ratio_I_vol_to_A": round(tot_ivol / max(tot_a, 1), 4),
            "by_channel": {
                ch: {
                    "world_A": int(cnt_a[ch]),
                    "world_I_vol": int(cnt_ivol[ch]),
                    "ratio_I_vol_to_A": round(cnt_ivol[ch] / max(cnt_a[ch], 1), 4),
                }
                for ch in ("fachlich", "ueberfachlich", "psychosozial")
            },
            "arr_equal_offer_rate_I_vs_B_pp": round((drop_b - drop_i) * 100.0, 2),
            "arr_volume_adjustment_I_vol_vs_I_pp": round((drop_i - drop_rate_ivol) * 100.0, 2),
            "arr_equal_realized_volume_I_vol_vs_B_pp": round((drop_b - drop_rate_ivol) * 100.0, 2),
            "arr_pure_sorting_at_equal_volume_A_vs_I_vol_pp": round((drop_rate_ivol - drop_a) * 100.0, 2),
        },
        "step2_do_all_exact_match": exact_s2_comp,
    }
    _atomic_write_json(s01_m / "world_I_realized_volume_audit.json", vol_payload)

    # 7-Stufen-Selektionsbias-Leiter auf S01_baseline_v51 & S00_placebo_null (DGP V5.1)
    def _eval_7_rungs(u_a_dir: Path) -> Dict[str, Any]:
        p_blind, f_blind, *_ = fb.build_semester_panel_df(u_a_dir, mode="blind", temporal="prev")
        r_blind = run_causal_estimators_on_panel(p_blind, f_blind, mode="blind", seed=42)
        p_gb, f_gb, *_ = fb.build_semester_panel_df(u_a_dir, mode="gradeblind", temporal="prev")
        r_gb = run_causal_estimators_on_panel(p_gb, f_gb, mode="gradeblind", seed=42)
        p_prev, f_prev, *_ = fb.build_semester_panel_df(u_a_dir, mode="standard", temporal="prev")
        r_prev = run_causal_estimators_on_panel(p_prev, f_prev, mode="standard", seed=42)
        p_cum, f_cum, *_ = fb.build_semester_panel_df(u_a_dir, mode="standard", temporal="cum")
        r_cum = run_causal_estimators_on_panel(p_cum, f_cum, mode="standard", seed=42)
        f_med = list(f_prev) + [c for c in ("note_clean", "is_fail", "cp_earned") if c in p_prev.columns and c not in f_prev]
        r_med = run_causal_estimators_on_panel(p_prev, f_med, mode="standard_mediator_overadjusted", seed=42)
        p_ora, f_ora, *_ = fb.build_semester_panel_df(u_a_dir, mode="oracle", temporal="prev")
        r_ora = run_causal_estimators_on_panel(p_ora, f_ora, mode="oracle", seed=42)

        def _ext(est_d: Dict[str, Any], k: str) -> Dict[str, float]:
            return {d: round(float(est_d[k][d]), 4) for d in ("fachlich", "ueberfachlich", "psychosozial")}

        return {
            "rung_0_naive_unadjusted": {"naive_rr": _ext(r_prev, "naive_unadjusted")},
            "rung_1_static_blind_hzb_erwerb": {
                "extended_cox_hr": _ext(r_blind, "extended_cox_tvc"),
                "msm_cloglog_hr": _ext(r_blind, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _ext(r_blind, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_2_contemporaneous_mediator_trap": {
                "extended_cox_hr": _ext(r_med, "extended_cox_tvc"),
                "msm_cloglog_hr": _ext(r_med, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _ext(r_med, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_3_dynamic_gradeblind_prev": {
                "extended_cox_hr": _ext(r_gb, "extended_cox_tvc"),
                "msm_cloglog_hr": _ext(r_gb, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _ext(r_gb, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_4_dynamic_standard_prev": {
                "extended_cox_hr": _ext(r_prev, "extended_cox_tvc"),
                "msm_cloglog_hr": _ext(r_prev, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _ext(r_prev, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_5_dynamic_standard_cum": {
                "extended_cox_hr": _ext(r_cum, "extended_cox_tvc"),
                "msm_cloglog_hr": _ext(r_cum, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _ext(r_cum, "dml_multivariate_robinson_rr_step_binary"),
            },
            "rung_6_dynamic_oracle_latent": {
                "extended_cox_hr": _ext(r_ora, "extended_cox_tvc"),
                "msm_cloglog_hr": _ext(r_ora, "msm_iptw_cloglog_hr"),
                "robinson_dml_rr": _ext(r_ora, "dml_multivariate_robinson_rr_step_binary"),
            },
        }

    res_s01_ladder = _eval_7_rungs(s01_u_a)
    with tempfile.TemporaryDirectory(prefix="s00_v51_ladder_") as tmp:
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
        res_s00_ladder = _eval_7_rungs(u_a_s00)

    _atomic_write_json(
        s01_m / "selection_bias_control_overview.json",
        {
            "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
            "n_students": 50000,
            "population_seed": 99999,
            "S00_placebo_sharp_null": res_s00_ladder,
            "S01_baseline_active_effects": res_s01_ladder,
        },
    )

    # 16-Szenarien Kausal- & Policy-Sweep über data_v51_grid/S01..S16
    all_sc_ids = ["S01_baseline"] + [s["id"] for s in GRID_SCENARIOS]
    sweep_map: Dict[str, Any] = {}
    with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as ex:
        for sc_id, sc_res in ex.map(_sweep_single_scenario_worker, all_sc_ids):
            sweep_map[sc_id] = sc_res
    _atomic_write_json(s01_m / "v51_grid_causal_sweep_summary.json", sweep_map)
    print(
        f"  [OK] Volumenaudit (Ratio I/A={vol_payload['total_participations']['ratio_I_to_A']:.4f}, "
        f"I_vol/A={vol_payload['world_I_vol_matched']['ratio_I_vol_to_A']:.4f}), "
        f"7-Stufen-Leiter & 16-Szenarien-Sweep fertig in {time.time()-t0:.1f}s."
    )


# =============================================================================
# Schritt 3: Stage 2 (20 Seeds) Policy-Upgrade inkl. Ex-ante-Bound & Ressourcen
# =============================================================================

def _stage2_v56_policy_seed_worker(args: tuple) -> Tuple[int, Dict[str, Any]]:
    seed_idx, pop_seed, n_students, n_exante_k = args
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.data_engine.config import CONFIG
    import deepsupport.data_engine.feature_builder as fb
    from deepsupport.evaluation.causal_ground_truth_benchmark import (
        _evaluate_policy_strategies_on_test,
        _extract_post_t0_resource_vectors,
        _extract_semester_uptake_ids,
        _fit_crossfit_dr_aipw_and_tlearner,
        compute_admin_rule_2var_t2,
    )
    from deepsupport.runners.run_overnight_extensions_v5 import POLICY_BUDGETS
    from deepsupport.simulation.sensitivity_grid import (
        CONTROL_UNIVERSES_V5,
        UNIVERSES,
        _simulate_single_universe_worker,
        compute_exante_conditional_oracle_t2,
        get_or_create_validated_branched_landmark,
    )

    with tempfile.TemporaryDirectory(prefix=f"s2_v56_{seed_idx:02d}_") as tmp:
        tmp_p = Path(tmp)
        scen_id = f"s2_{seed_idx:02d}"
        scen_dir = tmp_p / scen_id
        cfg_s = copy.deepcopy(CONFIG)
        cfg_s["n_studierende"] = int(n_students)
        cfg_s["log_every_n_studis"] = 200000
        _simulate_single_universe_worker((scen_id, "A", UNIVERSES["A"], cfg_s, pop_seed, True, str(tmp_p)))
        _simulate_single_universe_worker((scen_id, "B_t2", CONTROL_UNIVERSES_V5["B_t2"], cfg_s, pop_seed, True, str(tmp_p)))
        u_a_dir = scen_dir / "universe_A"
        aggregiere_daten(u_a_dir, backend="duckdb")

        df_branch = get_or_create_validated_branched_landmark(scen_dir, t0=2, population_seed=pop_seed)
        df_branch_alive = df_branch[df_branch["alive_after_t0"] == 1].copy()
        df_exante = compute_exante_conditional_oracle_t2(
            scen_dir, t0=2, population_seed=pop_seed, n_replicates=int(n_exante_k), max_workers=1
        )

        _, feat_t2_std, _, _ = fb.build_landmark_dataset(u_a_dir, t0=2, mode="standard", target="dropout", strict_after_t0=True)
        df_t2_ora, feat_t2_ora, _, _ = fb.build_landmark_dataset(u_a_dir, t0=2, mode="oracle", target="dropout", strict_after_t0=True)

        df_t2 = (
            df_t2_ora.merge(
                df_branch_alive[["studierenden_id", "y_drop_A_branch", "y_drop_B_branch", "y_obs_drop_A_branch", "y_obs_drop_B_branch"]],
                on="studierenden_id",
                how="inner",
            )
            .merge(
                df_exante[["studierenden_id", "exante_cate_noncomp_h16", "within_var_noncomp_h16"]],
                on="studierenden_id",
                how="left",
            )
            .sort_values("studierenden_id")
            .reset_index(drop=True)
        )
        sem3_users = _extract_semester_uptake_ids(u_a_dir, target_fachsem=3)
        df_t2["treat_s3"] = df_t2["studierenden_id"].isin(sem3_users).astype(int)

        tr_ids, _, te_ids = fb.get_canonical_student_splits(u_a_dir, seed=42)
        df_tr = df_t2[df_t2["studierenden_id"].isin(tr_ids)].reset_index(drop=True)
        df_te = df_t2[df_t2["studierenden_id"].isin(te_ids)].reset_index(drop=True)

        seed = 42 + seed_idx
        X_tr_std = df_tr[feat_t2_std].fillna(0.0).values
        X_te_std = df_te[feat_t2_std].fillna(0.0).values
        X_tr_ora = df_tr[feat_t2_ora].fillna(0.0).values
        X_te_ora = df_te[feat_t2_ora].fillna(0.0).values

        y_tr_obs = df_tr["y_drop_A_branch"].values.astype(int)
        a_tr_obs = df_tr["treat_s3"].values.astype(int)

        score_risk = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=seed).fit(X_tr_std, y_tr_obs).predict_proba(X_te_std)[:, 1]
        t_learner_te, dr_aipw_te = _fit_crossfit_dr_aipw_and_tlearner(X_tr_std, a_tr_obs, y_tr_obs, X_te_std, seed=seed)
        _, ora_dr_aipw_te = _fit_crossfit_dr_aipw_and_tlearner(X_tr_ora, a_tr_obs, y_tr_obs, X_te_ora, seed=seed)

        rng_pil = np.random.default_rng(seed + 909)
        z_pil = rng_pil.integers(0, 2, size=len(df_tr))
        y_pil = np.where(z_pil == 1, df_tr["y_drop_A_branch"].values, df_tr["y_drop_B_branch"].values).astype(int)
        _, pilot_regime_te = _fit_crossfit_dr_aipw_and_tlearner(X_tr_std, z_pil, y_pil, X_te_std, seed=seed + 17, fixed_propensity=0.5)

        score_ora_cate = HistGradientBoostingRegressor(max_iter=140, max_depth=4, random_state=seed).fit(
            X_tr_ora, (df_tr["y_drop_B_branch"].values - df_tr["y_drop_A_branch"].values).astype(float)
        ).predict(X_te_ora)
        score_admin_2var = compute_admin_rule_2var_t2(df_te)
        exante_te = df_te["exante_cate_noncomp_h16"].fillna(0.0).to_numpy(dtype=float)

        res_vec_te = _extract_post_t0_resource_vectors(u_a_dir, df_te["studierenden_id"].values, after_fachsem=2)
        eval_res = _evaluate_policy_strategies_on_test(
            y_full_te=df_te["y_drop_A_branch"].values.astype(float),
            y_no_te=df_te["y_drop_B_branch"].values.astype(float),
            strategy_scores={
                "admin_rule_2var": score_admin_2var,
                "ml_risk_score": score_risk,
                "t_learner_cate": t_learner_te,
                "dr_aipw_cate": dr_aipw_te,
                "oracle_dr_aipw_uptake_cate": ora_dr_aipw_te,
                "pilot_regime_cate": pilot_regime_te,
                "oracle_features_paired_learner": score_ora_cate,
                "exante_conditional_oracle_bound": exante_te,
            },
            budgets=POLICY_BUDGETS,
            n_boot=0,
            seed=seed,
            resource_vectors=res_vec_te,
            emit_legacy_oracle_aliases=False,
        )
        for b_key, b_dict in eval_res["policies_by_budget"].items():
            adm_p1k = b_dict["admin_rule_2var"]["prevented_per_1000_eligible"]
            rsk_p1k = b_dict["ml_risk_score"]["prevented_per_1000_eligible"]
            tl_p1k = b_dict["t_learner_cate"]["prevented_per_1000_eligible"]
            dr_p1k = b_dict["dr_aipw_cate"]["prevented_per_1000_eligible"]
            pil_p1k = b_dict["pilot_regime_cate"]["prevented_per_1000_eligible"]
            b_dict["_paired_deltas_per_1000"] = {
                "t_learner_minus_admin_2var": round(tl_p1k - adm_p1k, 2),
                "t_learner_minus_ml_risk": round(tl_p1k - rsk_p1k, 2),
                "dr_aipw_minus_admin_2var": round(dr_p1k - adm_p1k, 2),
                "dr_aipw_minus_ml_risk": round(dr_p1k - rsk_p1k, 2),
                "admin_2var_minus_ml_risk": round(adm_p1k - rsk_p1k, 2),
                "pilot_regime_minus_dr_aipw": round(pil_p1k - dr_p1k, 2),
                "pilot_regime_minus_admin_2var": round(pil_p1k - adm_p1k, 2),
            }
    return seed_idx, eval_res


def step3_refresh_stage2_v51_policy_with_exante_and_resources(max_workers: int = 5) -> None:
    t0 = time.time()
    print("\n" + "=" * 88)
    print("  [3/5] Stage 2 V5.1 (R=20 Seeds): Policy-Upgrade mit Ex-ante-Bound (K=12) & Ressourcenbilanz")
    print("=" * 88)
    from deepsupport.runners.run_overnight_extensions_v5 import _aggregate_stage2, _summarize_vec

    s2_root = REPO_ROOT / "outputs" / "overnight_v51_extensions" / "stage2_multiseed_dl_and_policy"
    tasks = [(i, 20000 + i, 20000, 12) for i in range(20)]
    pol_by_idx: Dict[int, Dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as ex:
        futs = [ex.submit(_stage2_v56_policy_seed_worker, t) for t in tasks]
        for fut in as_completed(futs):
            idx, pol = fut.result()
            pol_by_idx[idx] = pol

    records: List[Dict[str, Any]] = []
    for i in range(20):
        rf = s2_root / "per_seed" / f"seed_{i:02d}_{20000 + i}" / "seed_record.json"
        rec = json.loads(rf.read_text(encoding="utf-8"))
        rec["policy_t2_multi_budget"] = pol_by_idx[i]
        _atomic_write_json(rf, rec)
        records.append(rec)

    agg = _aggregate_stage2(records)
    # Ergänze Multi-Seed-Ressourcenbilanz (Angebote, Teilnahmen, Stunden, Verhindert/100 Angebote & /1.000 h) je Budget
    for b_key, b_agg in agg["policy_t2_multi_budget_summary"].items():
        res_summary: Dict[str, Any] = {}
        for strat in b_agg["strategies_prevented_per_1000"].keys():
            res_summary[strat] = {
                "offered_per_1000_eligible": _summarize_vec([
                    r["policy_t2_multi_budget"]["policies_by_budget"][b_key][strat].get("offered_per_1000_eligible")
                    for r in records
                ]),
                "realized_participations_per_1000_eligible": _summarize_vec([
                    r["policy_t2_multi_budget"]["policies_by_budget"][b_key][strat].get("realized_participations_per_1000_eligible")
                    for r in records
                ]),
                "realized_hours_per_1000_eligible": _summarize_vec([
                    r["policy_t2_multi_budget"]["policies_by_budget"][b_key][strat].get("realized_hours_per_1000_eligible")
                    for r in records
                ]),
                "active_users_among_offered_pct": _summarize_vec([
                    r["policy_t2_multi_budget"]["policies_by_budget"][b_key][strat].get("active_users_among_offered_pct")
                    for r in records
                ]),
                "prevented_per_100_offers": _summarize_vec([
                    r["policy_t2_multi_budget"]["policies_by_budget"][b_key][strat].get("prevented_per_100_offers")
                    for r in records
                ]),
                "prevented_per_1000_hours": _summarize_vec([
                    r["policy_t2_multi_budget"]["policies_by_budget"][b_key][strat].get("prevented_per_1000_hours")
                    for r in records
                ]),
            }
        b_agg["strategies_resource_accounting"] = res_summary

    _atomic_write_json(s2_root / "stage2_multiseed_summary.json", agg)

    # Entferne ebenfalls Alt-Aliase oracle_true_cate / oracle_feature_cate aus Stage-3-Seed-Records
    s3_root = REPO_ROOT / "outputs" / "overnight_v51_extensions" / "stage3_falsification_and_policy_stress"
    if (s3_root / "stage3_falsification_stress_summary.json").exists():
        for rf3 in sorted((s3_root / "per_seed").glob("seed_*/seed_record.json")):
            r3 = json.loads(rf3.read_text(encoding="utf-8"))
            changed = False
            for p_blk in (r3.get("policy_stress") or {}).values():
                for b_dict in (p_blk.get("policies_by_budget") or {}).values():
                    for old_k in ("oracle_true_cate", "oracle_feature_cate"):
                        if old_k in b_dict:
                            b_dict.pop(old_k, None)
                            changed = True
            if changed:
                _atomic_write_json(rf3, r3)

    b10 = agg["policy_t2_multi_budget_summary"]["budget_10pct"]["strategies_prevented_per_1000"]
    print(
        f"  [OK] Stage 2 (20 Seeds) aktualisiert in {time.time()-t0:.1f}s:\n"
        f"       10% Verhindert/1.000: Lottery={b10['random_lottery']['mean']:.2f} | "
        f"2-Var={b10['admin_rule_2var']['mean']:.2f} | "
        f"ML-Risk={b10['ml_risk_score']['mean']:.2f} | "
        f"DR-AIPW={b10['dr_aipw_cate']['mean']:.2f} | "
        f"Pilot={b10['pilot_regime_cate']['mean']:.2f} | "
        f"Oracle-Paired={b10['oracle_features_paired_learner']['mean']:.2f} | "
        f"Ex-ante={b10['exante_conditional_oracle_bound']['mean']:.2f} | "
        f"Ex-post={b10['omniscient_outcome_bound']['mean']:.2f}"
    )


# =============================================================================
# Schritt 4: Encouragement-IV mit R = 100 Multi-Seed-Replikationen (AP 11.2)
# =============================================================================

def step4_run_iv_encouragement_r100(max_workers: int = 5) -> Dict[str, Any]:
    t0 = time.time()
    print("\n" + "=" * 88)
    print("  [4/5] Encouragement-IV Benchmark (N_ref=50.000, R=100 Seeds x N=20.000, world_direct_only)")
    print("=" * 88)
    from deepsupport.causal.iv_encouragement import run_iv_encouragement_benchmark

    res = run_iv_encouragement_benchmark(
        n_students_ref=50000,
        n_seeds_mc=100,
        n_students_mc=20000,
        uptake_boost_pp=0.25,
        max_workers=max_workers,
        out_dir=REPO_ROOT / "outputs" / "iv_encouragement_v51",
    )
    mc_w = res["multiseed"]["estimators"]["wald_iv"]
    mc_2 = res["multiseed"]["estimators"]["twosls_adjusted"]
    excl_gt = res["stress_regimes"]["violated_exclusion_direct_effect"]["ground_truth"]
    print(
        f"  [OK] IV R=100 fertig in {time.time()-t0:.1f}s:\n"
        f"       Wald-IV Coverage={mc_w['coverage_95_pct']:.1f}% ({mc_w['k_covered']}/{mc_w['n_valid_seeds']}, "
        f"CP-95%-KI {mc_w['coverage_95_ci_clopper_pearson_pct']}) | "
        f"2SLS Coverage={mc_2['coverage_95_pct']:.1f}% ({mc_2['k_covered']}/{mc_2['n_valid_seeds']}, "
        f"CP-95%-KI {mc_2['coverage_95_ci_clopper_pearson_pct']})\n"
        f"       Violated-Exclusion Zerlegung: Assignment={excl_gt['complier_assignment_effect_pp']:+.3f} pp = "
        f"Direct({excl_gt['direct_effect_compliers_pp']:+.3f} pp) + TrueTreatmentLATE({excl_gt['true_treatment_late_pp']:+.3f} pp)"
    )
    return res


# =============================================================================
# Schritt 5: AP 11.8 Mechanismus-Variation `psychosozial` (R = 20 Seeds, N = 20.000)
# =============================================================================

def _mechanism_seed_worker(args: tuple) -> Dict[str, Any]:
    seed_idx, pop_seed, n_students = args
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.data_engine.config import CONFIG
    import deepsupport.data_engine.feature_builder as fb
    from deepsupport.evaluation.causal_ground_truth_benchmark import run_causal_estimators_on_panel
    from deepsupport.simulation.sensitivity_grid import UNIVERSES, _simulate_single_universe_worker

    regimes = {
        "M0_baseline_exogenous_walk": {
            "soz_int_grade_feedback_fail": 0.0,
            "soz_int_grade_feedback_pass": 0.0,
            "soziale_integration_drift_std": 0.05,
            "gewicht_integration": 0.20,
        },
        "M1_grade_feedback_only": {
            "soz_int_grade_feedback_fail": 0.05,
            "soz_int_grade_feedback_pass": 0.02,
            "soziale_integration_drift_std": 0.05,
            "gewicht_integration": 0.20,
        },
        "M2_coupled_transcript_trace": {
            "soz_int_grade_feedback_fail": 0.06,
            "soz_int_grade_feedback_pass": 0.025,
            "soziale_integration_drift_std": 0.015,
            "gewicht_integration": 0.40,
        },
    }

    out_seed: Dict[str, Any] = {"seed_index": int(seed_idx), "population_seed": int(pop_seed), "regimes": {}}
    with tempfile.TemporaryDirectory(prefix=f"ap11_mech_{seed_idx:02d}_") as tmp:
        tmp_p = Path(tmp)
        for reg_key, reg_ov in regimes.items():
            cfg_m = copy.deepcopy(CONFIG)
            cfg_m["n_studierende"] = int(n_students)
            cfg_m["log_every_n_studis"] = 200000
            # Scharfe Nullwirkung (S00_placebo_null): wahres RR == 1.0000 auf allen 3 Kanälen!
            cfg_m["support_effect_multiplier"] = 0.0
            cfg_m["support_kosten_faktor"] = 0.0
            cfg_m["overload_penalty_factor"] = 0.0
            cfg_m["overload_penalty_cap"] = 0.0
            cfg_m.update(reg_ov)

            sc_name = f"{reg_key}_{seed_idx:02d}"
            _simulate_single_universe_worker((sc_name, "A", UNIVERSES["A"], cfg_m, pop_seed, True, str(tmp_p)))
            u_a = tmp_p / sc_name / "universe_A"
            aggregiere_daten(u_a, backend="duckdb")

            p_std, f_std, *_ = fb.build_semester_panel_df(u_a, mode="standard", temporal="prev")
            p_ora, f_ora, *_ = fb.build_semester_panel_df(u_a, mode="oracle", temporal="prev")
            e_std = run_causal_estimators_on_panel(p_std, f_std, mode="standard", seed=42 + seed_idx)
            e_ora = run_causal_estimators_on_panel(p_ora, f_ora, mode="oracle", seed=42 + seed_idx)

            out_seed["regimes"][reg_key] = {
                "naive_std": {d: e_std["naive_unadjusted"][d] for d in ("fachlich", "ueberfachlich", "psychosozial")},
                "dml_std": {d: e_std["dml_multivariate_robinson_rr_step_binary"][d] for d in ("fachlich", "ueberfachlich", "psychosozial")},
                "dml_std_ci95": {d: e_std["dml_multivariate_robinson_rr_step_binary"]["ci95"][d] for d in ("fachlich", "ueberfachlich", "psychosozial")},
                "dml_ora": {d: e_ora["dml_multivariate_robinson_rr_step_binary"][d] for d in ("fachlich", "ueberfachlich", "psychosozial")},
                "dml_ora_ci95": {d: e_ora["dml_multivariate_robinson_rr_step_binary"]["ci95"][d] for d in ("fachlich", "ueberfachlich", "psychosozial")},
                "cox_std": {d: e_std["extended_cox_tvc"][d] for d in ("fachlich", "ueberfachlich", "psychosozial")},
                "cox_std_ci95": {d: e_std["extended_cox_tvc"]["ci95"][d] for d in ("fachlich", "ueberfachlich", "psychosozial")},
                "cox_ora": {d: e_ora["extended_cox_tvc"][d] for d in ("fachlich", "ueberfachlich", "psychosozial")},
            }
    return out_seed


def step5_run_psychosocial_feedback_mechanism_experiment(n_seeds: int = 20, max_workers: int = 5) -> Dict[str, Any]:
    t0 = time.time()
    print("\n" + "=" * 88)
    print(f"  [5/5] AP 11.8 Mechanismus-Variation `psychosozial` (R={n_seeds} Seeds x N=20.000 auf S00)")
    print("=" * 88)
    from deepsupport.causal.iv_encouragement import clopper_pearson_ci95_pct
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.data_engine.config import CONFIG
    import deepsupport.data_engine.feature_builder as fb
    from deepsupport.evaluation.causal_ground_truth_benchmark import (
        compute_simulator_ground_truth,
        load_universe_outcomes,
        run_causal_estimators_on_panel,
    )
    from deepsupport.simulation.sensitivity_grid import simulate_scenario_universes

    tasks = [(i, 30000 + i, 20000) for i in range(n_seeds)]
    seed_recs: List[Dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as ex:
        futs = [ex.submit(_mechanism_seed_worker, t) for t in tasks]
        for fut in as_completed(futs):
            seed_recs.append(fut.result())
    seed_recs.sort(key=lambda r: r["seed_index"])

    reg_summaries: Dict[str, Any] = {}
    for reg_k in ("M0_baseline_exogenous_walk", "M1_grade_feedback_only", "M2_coupled_transcript_trace"):
        ch_sum: Dict[str, Any] = {}
        for d in ("fachlich", "ueberfachlich", "psychosozial"):
            naive_v = np.array([r["regimes"][reg_k]["naive_std"][d] for r in seed_recs], dtype=float)
            dml_s = np.array([r["regimes"][reg_k]["dml_std"][d] for r in seed_recs], dtype=float)
            dml_o = np.array([r["regimes"][reg_k]["dml_ora"][d] for r in seed_recs], dtype=float)
            cox_s = np.array([r["regimes"][reg_k]["cox_std"][d] for r in seed_recs], dtype=float)
            cox_o = np.array([r["regimes"][reg_k]["cox_ora"][d] for r in seed_recs], dtype=float)
            gap_dml = dml_s - dml_o

            k_cov_s = sum(
                1 for r in seed_recs
                if r["regimes"][reg_k]["dml_std_ci95"][d][0] <= 1.0 <= r["regimes"][reg_k]["dml_std_ci95"][d][1]
            )
            k_cov_o = sum(
                1 for r in seed_recs
                if r["regimes"][reg_k]["dml_ora_ci95"][d][0] <= 1.0 <= r["regimes"][reg_k]["dml_ora_ci95"][d][1]
            )
            ch_sum[d] = {
                "true_rr": 1.0,
                "mean_naive_rr": round(float(np.mean(naive_v)), 4),
                "mean_dml_std_rr": round(float(np.mean(dml_s)), 4),
                "mean_dml_ora_rr": round(float(np.mean(dml_o)), 4),
                "mean_dml_std_minus_ora_gap": round(float(np.mean(gap_dml)), 4),
                "mean_dml_std_bias_vs_1": round(float(np.mean(dml_s - 1.0)), 4),
                "dml_std_emp_se": round(float(np.std(dml_s, ddof=1)), 4),
                "dml_std_covers_1_pct": round(100.0 * k_cov_s / len(seed_recs), 1),
                "dml_std_covers_1_ci95_cp_pct": clopper_pearson_ci95_pct(k_cov_s, len(seed_recs)),
                "dml_ora_covers_1_pct": round(100.0 * k_cov_o / len(seed_recs), 1),
                "mean_cox_std_hr": round(float(np.mean(cox_s)), 4),
                "mean_cox_ora_hr": round(float(np.mean(cox_o)), 4),
                "mean_cox_std_minus_ora_gap": round(float(np.mean(cox_s - cox_o)), 4),
            }
        reg_summaries[reg_k] = ch_sum

    # Aktiver Referenz-Kontrast S19_psych_grade_feedback (N = 50.000, Seed = 99999, Welten A & B)
    with tempfile.TemporaryDirectory(prefix="ap11_s19_active_") as tmp_act:
        act_root = Path(tmp_act)
        simulate_scenario_universes(
            scenario_id="S19_psych_grade_feedback",
            out_base=act_root,
            universe_keys=("A", "B"),
            n_students=50000,
            population_seed=99999,
            cfg_override={
                "soz_int_grade_feedback_fail": 0.06,
                "soz_int_grade_feedback_pass": 0.025,
                "soziale_integration_drift_std": 0.015,
                "gewicht_integration": 0.40,
            },
            aggregate=True,
            save_csv=True,
            max_workers=2,
        )
        sc19 = act_root / "S19_psych_grade_feedback"
        u19 = load_universe_outcomes(sc19)
        gt19 = compute_simulator_ground_truth(sc19, u19)
        p19_s, f19_s, *_ = fb.build_semester_panel_df(sc19 / "universe_A", mode="standard", temporal="prev")
        p19_o, f19_o, *_ = fb.build_semester_panel_df(sc19 / "universe_A", mode="oracle", temporal="prev")
        e19_s = run_causal_estimators_on_panel(p19_s, f19_s, mode="standard", seed=42)
        e19_o = run_causal_estimators_on_panel(p19_o, f19_o, mode="oracle", seed=42)
        active_s19 = {
            "n_students": 50000,
            "population_seed": 99999,
            "dropout_A_pct": round(100.0 * gt19["dropout_rates"]["A"], 2),
            "dropout_B_pct": round(100.0 * gt19["dropout_rates"]["B"], 2),
            "arr_A_vs_B_pp": round(gt19["knockout_arr_pp"]["total_A_vs_B"], 2),
            "dml_std_rr": {d: round(e19_s["dml_multivariate_robinson_rr_step_binary"][d], 4) for d in ("fachlich", "ueberfachlich", "psychosozial")},
            "dml_ora_rr": {d: round(e19_o["dml_multivariate_robinson_rr_step_binary"][d], 4) for d in ("fachlich", "ueberfachlich", "psychosozial")},
        }

    g0 = reg_summaries["M0_baseline_exogenous_walk"]["psychosozial"]["mean_dml_std_minus_ora_gap"]
    g1 = reg_summaries["M1_grade_feedback_only"]["psychosozial"]["mean_dml_std_minus_ora_gap"]
    g2 = reg_summaries["M2_coupled_transcript_trace"]["psychosozial"]["mean_dml_std_minus_ora_gap"]
    red_m1_pct = round(100.0 * (1.0 - (g1 / g0)), 1) if abs(g0) > 1e-9 else None
    red_m2_pct = round(100.0 * (1.0 - (g2 / g0)), 1) if abs(g0) > 1e-9 else None

    mech_payload = {
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "n_seeds": int(n_seeds),
        "n_students_per_seed": 20000,
        "preregistered_hypothesis": (
            "Unter scharfer Nullwirkung (S00_placebo_null, RR_true = 1.0000) stammt das beobachtbare "
            "Rest-Confounding auf `psychosozial` aus der fehlenden Rückkopplung in Prüfungsnoten und der "
            "exogenen Random-Walk-Varianz von `soziale_integration`. Aktiviert man die Noten-Rückkopplung "
            "(M1) und koppelt `soziale_integration` stärker an den beobachtbaren Leistungsverlauf bei "
            "reduzierter exogener Drift (M2), schrumpft die `standard`–`oracle`-Lücke auf `psychosozial` "
            "deutlich, während `fachlich` nahe 1,0000 invariant bleibt."
        ),
        "placebo_null_multiseed_regimes": reg_summaries,
        "psychosozial_gap_reduction_summary": {
            "m0_baseline_std_minus_ora_gap": g0,
            "m1_grade_feedback_std_minus_ora_gap": g1,
            "m2_coupled_trace_std_minus_ora_gap": g2,
            "gap_reduction_m1_vs_m0_pct": red_m1_pct,
            "gap_reduction_m2_vs_m0_pct": red_m2_pct,
        },
        "active_effect_scenario_S19_N50k": active_s19,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    out_p = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "psychosocial_feedback_mechanism_experiment.json"
    _atomic_write_json(out_p, mech_payload)
    print(
        f"  [OK] AP 11.8 Mechanismus-Experiment fertig in {time.time()-t0:.1f}s:\n"
        f"       psychosozial DML (standard - oracle) Gap auf S00: "
        f"M0={g0:+.4f} -> M1={g1:+.4f} ({red_m1_pct}% Reduktion) -> M2={g2:+.4f} ({red_m2_pct}% Reduktion)\n"
        f"       fachlich DML standard auf S00: "
        f"M0={reg_summaries['M0_baseline_exogenous_walk']['fachlich']['mean_dml_std_rr']:.4f} | "
        f"M1={reg_summaries['M1_grade_feedback_only']['fachlich']['mean_dml_std_rr']:.4f} | "
        f"M2={reg_summaries['M2_coupled_transcript_trace']['fachlich']['mean_dml_std_rr']:.4f}"
    )
    return mech_payload


def step6_run_multiseed_v51_ademp_r50(max_workers: int = 5) -> None:
    t0 = time.time()
    print("\n" + "=" * 88)
    print("  [6/6] Multi-Seed ADEMP Validierung auf DGP V5.1 (R=50 Seeds x N=20.000)")
    print("=" * 88)
    from deepsupport.runners.run_multiseed_causal_validation import run_multiseed_study

    out_json = REPO_ROOT / "outputs" / "multiseed_v51" / "metrics" / "multiseed_ademp_summary.json"
    run_multiseed_study(
        n_students=20000,
        n_seeds=50,
        base_seed=10000,
        work_dir=REPO_ROOT / "data_v51_multiseed_tmp",
        out_json=out_json,
        keep_raw_csvs=False,
        max_workers=max_workers,
        resume=True,
    )
    print(f"  [OK] R=50 Multi-Seed ADEMP auf DGP V5.1 fertig in {time.time()-t0:.1f}s.")


def _wait_for_local_mc_completion(poll_sec: int = 20) -> None:
    hb_p = REPO_ROOT / "outputs" / "overnight_v51_extensions" / "logs" / "local_v51_mc_heartbeat.json"
    if not hb_p.exists():
        return
    while True:
        try:
            hb = json.loads(hb_p.read_text(encoding="utf-8"))
        except Exception:
            hb = {}
        st = str(hb.get("status", ""))
        if st == "COMPLETED":
            print(f"[WAIT-OK] Lokale Monte-Carlo-Suite ist COMPLETED ({hb.get('detail')}). Starte V5.6-Suite ...")
            return
        print(
            f"[WAIT] Warte auf Ende von task-2718 ({hb.get('phase')}: {hb.get('detail')}, "
            f"updated={hb.get('updated_at')}) ..."
        )
        time.sleep(max(5, int(poll_sec)))


def main() -> None:
    parser = argparse.ArgumentParser(description="DeepSupport V5.6 AP 11 Master-Benchmarks")
    parser.add_argument("--max_workers", type=int, default=5)
    parser.add_argument("--only_step", type=int, default=0)
    parser.add_argument("--wait_for_local_mc", action="store_true")
    args = parser.parse_args()

    if args.wait_for_local_mc:
        _wait_for_local_mc_completion(poll_sec=20)

    w = max(1, int(args.max_workers))
    hb_v56 = REPO_ROOT / "outputs" / "S01_baseline_v51" / "logs" / "v56_ap11_heartbeat.json"

    def _hb(step_label: str, status: str = "RUNNING") -> None:
        _atomic_write_json(
            hb_v56,
            {
                "status": status,
                "step": step_label,
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            },
        )

    if args.only_step in (0, 1):
        _hb("1_s01_v51_exante_and_resources")
        step1_run_s01_v51_causal_and_exante_benchmark(max_workers=w)
    if args.only_step in (0, 2):
        _hb("2_v51_volume_audit_ladder_and_sweep")
        step2_run_v51_volume_audit_selection_ladder_and_grid_sweep(max_workers=w)
    if args.only_step in (0, 3):
        _hb("3_stage2_v51_exante_and_resources")
        step3_refresh_stage2_v51_policy_with_exante_and_resources(max_workers=w)
    if args.only_step in (0, 4):
        _hb("4_iv_encouragement_r100")
        step4_run_iv_encouragement_r100(max_workers=w)
    if args.only_step in (0, 5):
        _hb("5_psychosocial_feedback_mechanism")
        step5_run_psychosocial_feedback_mechanism_experiment(n_seeds=20, max_workers=w)
    if args.only_step in (0, 6):
        _hb("6_multiseed_v51_ademp_r50")
        step6_run_multiseed_v51_ademp_r50(max_workers=w)
    _hb("ALL_COMPLETED", status="COMPLETED")
    print("\n=== ALLE 6 V5.6 / AP 11 BENCHMARK-BLÖCKE ERFOLGREICH ABGESCHLOSSEN ===")


if __name__ == "__main__":
    main()
