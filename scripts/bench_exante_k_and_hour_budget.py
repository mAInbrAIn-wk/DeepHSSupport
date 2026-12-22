"""
AP 18 (Release v5.12.0) — Empirische Audits & Ressourcen-Vereinheitlichung (Review #10)
=======================================================================================
Bündelt drei reproduzierbare, zerstörungsfreie Verifikationsläufe auf DGP V5.1:

  1. AP 18.2 (`refresh_policy_r50_resource_accounting`, < 1 s):
     Re-aggregiert `strategies_resource_accounting` deterministisch aus den bereits
     gespeicherten 50 Einzel-Seed-Dateien (`outputs/overnight_v57_local/policy_multiseed_R50_v51/per_seed/`)
     in `policy_R50_summary.json`, sodass Haupttabellen und Grafiken einheitlich aus R = 50
     Seeds gespeist werden (kein Mischen von R = 20 und R = 50!).

  2. AP 18.1 (`run_exante_k_convergence_audit`, ~6–7 Min.):
     Prüft auf `S01_baseline` (`N = 50.000`, `N_test = 6.927` Aktive an t0 = 2) die Konvergenz
     des endlichen Monte-Carlo-Ex-ante-Orakels über `K in {12, 20, 50, 100}` unabhängige
     Post-Sem.-2-Zukunftsreplikate (`post_t0_replicate_salt = 1..100`) — bit-identisch gegen
     das gespeicherte Vollkohorten-K=20-Cache (`max_abs_diff == 0.0`) geprüft — und vergleicht
     gegen `oracle_features_paired_learner` sowie den geglätteten `smoothed_exante_oracle_gbdt`.

  3. AP 18.8 (`run_multiseed_prospective_hour_budget_benchmark`, ~4 Min.):
     Multi-Seed-Stundenbudget-Vergleich (`R = 20` unabhängige Populationen à `N = 20.000`,
     Seeds `79000..79019`, kollisionsfrei zu `+100`) unter rein prospektiv aus Trainingsdaten
     abgeleiteten Stundenbudgets (`allocation.py`) für `admin_rule_2var`, `ml_risk_score`,
     `t_learner_cate`, `dr_aipw_cate` (`score` & `benefit_per_hour`) und `pilot_regime_cate`.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
import os
from pathlib import Path
import sys
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.config import CONFIG
from deepsupport.data_engine import feature_builder as fb
from deepsupport.evaluation.alignment import assert_aligned_student_ids
from deepsupport.evaluation.allocation import (
    allocate_under_hour_budget,
    compute_prospective_hour_budget,
    evaluate_hour_allocation,
)
from deepsupport.evaluation.causal_ground_truth_benchmark import (
    _extract_post_t0_resource_vectors,
    _extract_semester_uptake_ids,
    _fit_crossfit_dr_aipw_and_tlearner,
    compute_admin_rule_2var_t2,
)
from deepsupport.evaluation.student_time_scarcity_benchmark import _simulate_world_student_table
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    read_package_version,
    write_run_manifest,
)
from deepsupport.simulation.engine import (
    generiere_stammdaten,
    generiere_studierende,
    simuliere_verlaeufe,
    spawn_simulation_rng,
)
from deepsupport.simulation.sensitivity_grid import get_or_create_validated_branched_landmark


AP18_HOUR_BUDGET_BASE_SEED = 79000
AP18_BUDGETS: Tuple[float, ...] = (0.05, 0.10, 0.15, 0.20)
K_GRID: Tuple[int, ...] = (12, 20, 50, 100)


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _summarize_with_mean_ci(vals: Sequence[Optional[float]], decimals: int = 2) -> Dict[str, Any]:
    clean = [float(v) for v in vals if v is not None and np.isfinite(float(v))]
    n = len(clean)
    if n == 0:
        return {"n": 0, "mean": None, "sd": None, "se_mean": None, "ci95_mean": None, "p2_5": None, "p97_5": None}
    arr = np.asarray(clean, dtype=float)
    mean_v = float(np.mean(arr))
    sd_v = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    se_v = sd_v / float(np.sqrt(n)) if n > 1 else 0.0
    t_crit = 2.0096 if n == 50 else (2.0930 if n == 20 else 1.96)
    return {
        "n": int(n),
        "mean": round(mean_v, decimals),
        "sd": round(sd_v, decimals),
        "se_mean": round(se_v, decimals),
        "ci95_mean": [round(mean_v - t_crit * se_v, decimals), round(mean_v + t_crit * se_v, decimals)],
        "p2_5": round(float(np.percentile(arr, 2.5)), decimals),
        "p97_5": round(float(np.percentile(arr, 97.5)), decimals),
    }


# =============================================================================
# 1. AP 18.2: Deterministische R = 50 Ressourcen-Re-Aggregation (0 Neu-Simulation)
# =============================================================================

def refresh_policy_r50_resource_accounting() -> Dict[str, Any]:
    r50_dir = REPO_ROOT / "outputs" / "overnight_v57_local" / "policy_multiseed_R50_v51"
    per_seed_dir = r50_dir / "per_seed"
    summary_p = r50_dir / "policy_R50_summary.json"
    summary = json.loads(summary_p.read_text(encoding="utf-8"))
    n_seeds = int(summary["n_completed_seeds"])

    seed_records = [
        json.loads((per_seed_dir / f"seed_{i:02d}_{20000 + i}.json").read_text(encoding="utf-8"))
        for i in range(n_seeds)
    ]
    res_fields = (
        ("realized_participations_per_1000_eligible", 2),
        ("realized_hours_per_1000_eligible", 2),
        ("prevented_per_1000_hours", 2),
        ("active_users_among_offered_pct", 2),
    )

    b_summary = summary["policy_t2_multi_budget_R50_summary"]
    for b_key, b_blk in b_summary.items():
        strat_keys = list(b_blk["strategies_prevented_per_1000"].keys())
        res_acc: Dict[str, Any] = {}
        for sk in strat_keys:
            res_acc[sk] = {}
            for rf, dec in res_fields:
                vals = [
                    r["policy_t2_multi_budget"]["policies_by_budget"][b_key][sk].get(rf)
                    for r in seed_records
                    if sk in r["policy_t2_multi_budget"]["policies_by_budget"][b_key]
                ]
                res_acc[sk][rf] = _summarize_with_mean_ci(vals, decimals=dec)
        b_blk["strategies_resource_accounting"] = res_acc

    summary["package_version_refreshed"] = read_package_version(REPO_ROOT)
    _atomic_write_json(summary_p, summary)
    print(f"[AP 18.2 OK] strategies_resource_accounting über R={n_seeds} Seeds in {summary_p} ergänzt.", flush=True)
    return summary


# =============================================================================
# 2. AP 18.1: Ex-ante K-Konvergenz-Audit (K = 12, 20, 50, 100) + geglättetes Orakel
# =============================================================================

def _test_only_exante_replicate_worker(args: Tuple[int, int, Dict[str, Any], int, List[str]]) -> Tuple[int, np.ndarray]:
    """
    Simuliert exakt die `N_test` Test-Studierenden für ein einzelnes Post-t0-Replikat `rep_k`.
    Dank strikter personenspezifischer SplitMix64-Synchronisation (SUTVA) ist das Ergebnis
    bit-identisch zur Simulation der gesamten 50.000-Kohorte (wird gegen K=20-Cache geprüft!).
    """
    rep_k, t0, cfg_base, pop_seed, test_ids_sorted = args
    test_id_set = set(test_ids_sorted)

    cfg_a = copy.deepcopy(cfg_base)
    cfg_a["log_every_n_studis"] = max(200000, int(cfg_a.get("n_studierende", 50000)) + 1)
    cfg_a["post_t0_replicate_salt"] = int(rep_k)
    cfg_a["post_t0_replicate_after_fachsem"] = int(t0)

    stamm_a = generiere_stammdaten(cfg_a)
    init_full_a = generiere_studierende(stamm_a, np.random.default_rng(pop_seed), cfg=cfg_a)
    init_te_a = [s for s in init_full_a if s.studierenden_id in test_id_set]
    studis_a = simuliere_verlaeufe(
        init_te_a, stamm_a, spawn_simulation_rng(pop_seed), cfg=cfg_a, population_seed=pop_seed
    )

    cfg_b = copy.deepcopy(cfg_a)
    cfg_b["block_support_after_fachsem"] = int(t0)
    stamm_b = generiere_stammdaten(cfg_b)
    init_full_b = generiere_studierende(stamm_b, np.random.default_rng(pop_seed), cfg=cfg_b)
    init_te_b = [s for s in init_full_b if s.studierenden_id in test_id_set]
    studis_b = simuliere_verlaeufe(
        init_te_b, stamm_b, spawn_simulation_rng(pop_seed), cfg=cfg_b, population_seed=pop_seed
    )

    map_a = {s.studierenden_id: s for s in studis_a}
    map_b = {s.studierenden_id: s for s in studis_b}
    gains = np.empty(len(test_ids_sorted), dtype=np.int8)
    for idx, sid in enumerate(test_ids_sorted):
        sa, sb = map_a[sid], map_b[sid]
        ya = 0 if (sa.abschluss_erreicht and not sa.exmatrikuliert) else 1
        yb = 0 if (sb.abschluss_erreicht and not sb.exmatrikuliert) else 1
        gains[idx] = yb - ya
    return int(rep_k), gains


def run_exante_k_convergence_audit(max_workers: int = 4, k_max: int = 100) -> Dict[str, Any]:
    t0_all = time.time()
    scen_dir = REPO_ROOT / "data_v51_grid" / "S01_baseline"
    u_a_dir = scen_dir / "universe_A"
    out_json = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "exante_k_convergence_audit.json"

    df_branch = get_or_create_validated_branched_landmark(scen_dir, t0=2, population_seed=99999)
    df_branch_alive = df_branch[df_branch["alive_after_t0"] == 1].copy()
    df_t2_ora, feat_t2_ora, _, _ = fb.build_landmark_dataset(u_a_dir, t0=2, mode="oracle", target="dropout", strict_after_t0=True)
    df_ex_k20 = pd.read_csv(scen_dir / "exante_oracle_t2_K20.csv")

    df_t2 = (
        df_t2_ora.merge(
            df_branch_alive[["studierenden_id", "y_drop_A_branch", "y_drop_B_branch"]],
            on="studierenden_id",
            how="inner",
        )
        .merge(
            df_ex_k20[["studierenden_id", "exante_cate_noncomp_h16"]],
            on="studierenden_id",
            how="inner",
        )
        .sort_values("studierenden_id")
        .reset_index(drop=True)
    )
    tr_ids, _, te_ids = fb.get_canonical_student_splits(u_a_dir, seed=42)
    df_tr = df_t2[df_t2["studierenden_id"].isin(tr_ids)].reset_index(drop=True)
    df_te = df_t2[df_t2["studierenden_id"].isin(te_ids)].reset_index(drop=True)

    test_ids_sorted = df_te["studierenden_id"].tolist()
    n_test = len(test_ids_sorted)
    ya_te = df_te["y_drop_A_branch"].to_numpy(dtype=float)
    yb_te = df_te["y_drop_B_branch"].to_numpy(dtype=float)
    g_te_salt0 = yb_te - ya_te
    ref_k20_te = df_te["exante_cate_noncomp_h16"].to_numpy(dtype=float)

    # 1. Trainiere (a) `oracle_features_paired_learner` (Salt-0-Label) und (b) `smoothed_exante_oracle_gbdt` (K=20-Label)
    X_tr_ora = df_tr[feat_t2_ora].fillna(0.0).to_numpy(dtype=float)
    X_te_ora = df_te[feat_t2_ora].fillna(0.0).to_numpy(dtype=float)
    y_tr_salt0 = (df_tr["y_drop_B_branch"].to_numpy(dtype=float) - df_tr["y_drop_A_branch"].to_numpy(dtype=float))
    y_tr_k20 = df_tr["exante_cate_noncomp_h16"].to_numpy(dtype=float)

    score_paired_ora = HistGradientBoostingRegressor(max_iter=140, max_depth=4, random_state=42).fit(
        X_tr_ora, y_tr_salt0
    ).predict(X_te_ora)
    score_smoothed_exante = HistGradientBoostingRegressor(max_iter=180, max_depth=4, random_state=42).fit(
        X_tr_ora, y_tr_k20
    ).predict(X_te_ora)

    # 2. Simuliere K = 1..k_max exakt auf den 6.927 Test-Studierenden
    cfg_ref = copy.deepcopy(CONFIG)
    cfg_ref["n_studierende"] = 50000
    print(f"[AP 18.1] Simuliere K={k_max} exakte Post-Sem.-2-Replikate für N_test={n_test} (4 Worker) ...", flush=True)
    jobs = [(k, 2, cfg_ref, 99999, test_ids_sorted) for k in range(1, int(k_max) + 1)]
    gain_mat = np.zeros((n_test, int(k_max)), dtype=np.int8)
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(_test_only_exante_replicate_worker, j) for j in jobs]
        done = 0
        for fut in as_completed(futs):
            rk, g_vec = fut.result()
            gain_mat[:, rk - 1] = g_vec
            done += 1
            if done % 20 == 0 or done == int(k_max):
                print(f"  [AP 18.1] Replikate fertig: {done}/{k_max} ({time.time() - t0_all:.1f}s)", flush=True)

    # 3. Harter SUTVA-Bit-Identitätsbeweis gegen den Vollkohorten-K=20-Cache!
    mean_k20_live = np.mean(gain_mat[:, :20], axis=1)
    max_abs_diff_k20 = float(np.max(np.abs(mean_k20_live - ref_k20_te)))
    if max_abs_diff_k20 > 1e-6:
        raise RuntimeError(
            f"SUTVA-Bit-Identitätsbruch bei Test-only K=20 gegen Vollkohorte: max_abs_diff={max_abs_diff_k20:.6g}!"
        )
    print(f"[AP 18.1 OK] Bit-Identität Test-only vs. 50k-Vollkohorte bei K=20 bestätigt (max_abs_diff={max_abs_diff_k20:.1e}).", flush=True)

    def _eval_rank_scores(sc: np.ndarray, *, zero_filter: bool = False) -> Dict[str, Any]:
        out_b: Dict[str, Any] = {}
        for b_frac in AP18_BUDGETS:
            k_bud = max(1, int(round(b_frac * n_test)))
            rng_tie = np.random.default_rng(42 + 313 + int(round(b_frac * 1000)))
            tie_j = rng_tie.random(n_test)
            top_idx = np.lexsort((tie_j, -sc))[:k_bud]
            if zero_filter:
                top_idx = np.array([ix for ix in top_idx if sc[ix] > 0.0], dtype=int)
            prev_1k = round(1000.0 * float(np.sum(g_te_salt0[top_idx])) / float(n_test), 2) if len(top_idx) > 0 else 0.0
            out_b[f"budget_{int(round(b_frac * 100))}pct"] = {
                "n_allocated_slots": int(len(top_idx)),
                "prevented_per_1000_eligible": prev_1k,
            }
        return out_b

    k_levels = [k for k in K_GRID if k <= int(k_max)]
    by_k: Dict[str, Any] = {}
    for kv in k_levels:
        sc_k = np.mean(gain_mat[:, :kv], axis=1)
        share_pos = round(100.0 * float(np.mean(sc_k > 0.0)), 2)
        share_1_of_k = round(100.0 * float(np.mean(np.abs(sc_k - (1.0 / kv)) < 1e-9)), 2)
        share_ge_2_of_k = round(100.0 * float(np.mean(sc_k >= (2.0 / kv) - 1e-9)), 2)
        by_k[f"K_{kv}"] = {
            "K": int(kv),
            "share_positive_exante_pct": share_pos,
            "share_ge_2_of_K_pct": share_ge_2_of_k,
            "tie_block_1_of_K_share_pct": share_1_of_k,
            "raw_mc_zero_filtered": _eval_rank_scores(sc_k, zero_filter=True),
            "raw_mc_unfiltered": _eval_rank_scores(sc_k, zero_filter=False),
        }

    eval_paired = _eval_rank_scores(score_paired_ora, zero_filter=False)
    eval_smoothed = _eval_rank_scores(score_smoothed_exante, zero_filter=False)
    pos_omni = np.flatnonzero(g_te_salt0 > 0.0)
    omni_by_b = {
        f"budget_{int(round(b * 100))}pct": {
            "n_allocated_slots": int(min(len(pos_omni), max(1, int(round(b * n_test))))),
            "prevented_per_1000_eligible": round(1000.0 * float(min(len(pos_omni), max(1, int(round(b * n_test))))) / float(n_test), 2),
        }
        for b in AP18_BUDGETS
    }

    payload: Dict[str, Any] = {
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "package_version": read_package_version(REPO_ROOT),
        "endpoint": "y_noncompletion_h16",
        "scenario": "S01_baseline",
        "population_seed": 99999,
        "n_test_active_t2": int(n_test),
        "sutva_bit_identity_max_abs_diff_vs_50k_K20": round(max_abs_diff_k20, 12),
        "reference_learners": {
            "oracle_features_paired_learner": eval_paired,
            "smoothed_exante_oracle_gbdt": eval_smoothed,
            "omniscient_outcome_bound": omni_by_b,
        },
        "exante_mc_convergence_by_K": by_k,
        "elapsed_seconds": round(time.time() - t0_all, 2),
    }
    _atomic_write_json(out_json, payload)
    print(f"[AP 18.1 DONE] Konvergenz-Audit gespeichert in {out_json} ({payload['elapsed_seconds']}s)", flush=True)
    return payload


# =============================================================================
# 3. AP 18.8: Multi-Seed Prospektiver Stundenbudget-Vergleich (R = 20 Seeds)
# =============================================================================

def _hour_budget_single_seed_worker(args: Tuple[int, int, int]) -> Dict[str, Any]:
    os.environ["OMP_NUM_THREADS"] = "1"
    s_idx, pop_seed, n_students = args
    t0 = time.time()

    cfg_s = copy.deepcopy(CONFIG)
    cfg_s["n_studierende"] = int(n_students)

    df_a = _simulate_world_student_table(cfg_s, pop_seed)
    df_bt2 = _simulate_world_student_table(cfg_s, pop_seed, block_after_fachsem=2)
    assert_aligned_student_ids(df_a, df_bt2, "A", "B_t2")

    act_mask = (df_a["alive_after_t0"].to_numpy() == 1) & (df_bt2["alive_after_t0"].to_numpy() == 1)
    sub_a = df_a.loc[act_mask].reset_index(drop=True)
    sub_b = df_bt2.loc[act_mask].reset_index(drop=True)

    # Kanonischer Split 70/15/15 (Fit auf Train+Val = 85 %, Test = 15 % wie im AP-17/Standard-Setup)
    sids = sub_a["studierenden_id"].to_numpy()
    rng_sp = np.random.default_rng(42 + s_idx)
    perm = rng_sp.permutation(len(sids))
    n_fit = int(round(0.85 * len(sids)))
    fit_idx, te_idx = perm[:n_fit], perm[n_fit:]
    n_test = len(te_idx)

    fcols = [
        "hzb_note", "hzb_typ_ord",
        "stg_Informatik", "stg_BWL", "stg_Maschinenbau", "stg_Psychologie", "stg_Soziale_Arbeit",
        "cp_s1s2", "cp_rueckstand_s1s2", "exams_attempted_s1s2", "fails_s1s2", "gpa_s1s2",
        "fach_supp_s1s2", "uebf_supp_s1s2", "migrationshintergrund", "erstakademiker",
        "erwerbstaetigkeit_std", "psych_supp_s1s2",
    ]
    X_fit = sub_a[fcols].to_numpy(dtype=float)[fit_idx]
    X_te = sub_a[fcols].to_numpy(dtype=float)[te_idx]

    ya_fit = sub_a["y_noncompletion_h16"].to_numpy(dtype=int)[fit_idx]
    yb_fit = sub_b["y_noncompletion_h16"].to_numpy(dtype=int)[fit_idx]
    a_s3_fit = sub_a["treat_s3_any"].to_numpy(dtype=int)[fit_idx]
    h_fit = sub_a["support_hours_post_t2"].to_numpy(dtype=float)[fit_idx]

    ya_te = sub_a["y_noncompletion_h16"].to_numpy(dtype=float)[te_idx]
    yb_te = sub_b["y_noncompletion_h16"].to_numpy(dtype=float)[te_idx]
    h_te = sub_a["support_hours_post_t2"].to_numpy(dtype=float)[te_idx]

    # 1. Ex-ante geschätzte individuelle Förderstunden (ausschließlich aus Training!)
    exp_h_reg = HistGradientBoostingRegressor(max_iter=140, max_depth=4, random_state=42 + s_idx)
    exp_h_reg.fit(X_fit, h_fit)
    exp_h_te = np.clip(exp_h_reg.predict(X_te), 1.0, None)

    # 2. Alle Strategie-Scores ausschließlich aus Training!
    score_admin = sub_a["gpa_s1s2"].to_numpy(dtype=float)[te_idx] + 0.5 * sub_a["fails_s1s2"].to_numpy(dtype=float)[te_idx]
    score_risk = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42 + s_idx).fit(X_fit, ya_fit).predict_proba(X_te)[:, 1]
    score_tl, score_dr = _fit_crossfit_dr_aipw_and_tlearner(X_fit, a_s3_fit, ya_fit, X_te, seed=42 + s_idx)

    rng_pil = np.random.default_rng(909 + s_idx)
    z_pil = rng_pil.integers(0, 2, size=len(fit_idx))
    y_pil = np.where(z_pil == 1, ya_fit, yb_fit).astype(int)
    _, score_pilot = _fit_crossfit_dr_aipw_and_tlearner(X_fit, z_pil, y_pil, X_te, seed=59 + s_idx, fixed_propensity=0.5)

    strategies: List[Tuple[str, np.ndarray, float]] = [
        ("admin_rule_2var", score_admin, -np.inf),
        ("ml_risk_score", score_risk, -np.inf),
        ("t_learner_cate", score_tl, 0.0),
        ("dr_aipw_cate", score_dr, 0.0),
        ("dr_aipw_benefit_per_hour", score_dr / np.maximum(exp_h_te, 5.0), 0.0),
        ("pilot_regime_cate", score_pilot, 0.0),
    ]

    budgets_out: Dict[str, Any] = {}
    for b_frac in AP18_BUDGETS:
        b_key = f"budget_{int(round(b_frac * 100))}pct_equiv_hours"
        prosp = compute_prospective_hour_budget(h_fit, n_eligible_target=n_test, budget_frac=b_frac)
        bud_h = float(prosp["target_hour_budget_h"])
        strat_res: Dict[str, Any] = {}
        for s_name, sc_vec, min_sc in strategies:
            alloc = allocate_under_hour_budget(sc_vec, exp_h_te, bud_h, min_positive_score=min_sc)
            ev = evaluate_hour_allocation(
                alloc.selected_mask,
                y_full=ya_te,
                y_no=yb_te,
                realized_hours=h_te,
                expected_hours=exp_h_te,
                target_budget_h=bud_h,
            )
            ev["n_skipped_over_budget"] = alloc.n_skipped_over_budget
            ev["n_excluded_nonpositive"] = alloc.n_excluded_nonpositive
            strat_res[s_name] = ev

        adm_p = float(strat_res["admin_rule_2var"]["prevented_per_1000_eligible"])
        rsk_p = float(strat_res["ml_risk_score"]["prevented_per_1000_eligible"])
        dr_p = float(strat_res["dr_aipw_cate"]["prevented_per_1000_eligible"])
        dr_bph_p = float(strat_res["dr_aipw_benefit_per_hour"]["prevented_per_1000_eligible"])
        pil_p = float(strat_res["pilot_regime_cate"]["prevented_per_1000_eligible"])
        budgets_out[b_key] = {
            "prospective_budget": prosp,
            "strategies": strat_res,
            "paired_deltas_per_1000": {
                "dr_aipw_minus_admin_2var": round(dr_p - adm_p, 3),
                "dr_aipw_minus_ml_risk": round(dr_p - rsk_p, 3),
                "dr_bph_minus_dr_score": round(dr_bph_p - dr_p, 3),
                "pilot_regime_minus_admin_2var": round(pil_p - adm_p, 3),
            },
        }

    return {
        "seed_idx": int(s_idx),
        "population_seed": int(pop_seed),
        "n_students": int(n_students),
        "n_test_active_t2": int(n_test),
        "elapsed_s": round(time.time() - t0, 2),
        "budgets": budgets_out,
    }


def run_multiseed_prospective_hour_budget_benchmark(
    n_seeds: int = 20,
    n_students: int = 20000,
    max_workers: int = 4,
    require_clean_code: bool = False,
) -> Dict[str, Any]:
    assert_clean_code_if_required(REPO_ROOT, require_clean_code)
    t0_all = time.time()
    out_dir = REPO_ROOT / "outputs" / "hour_budget_multiseed_v51"
    per_seed_dir = out_dir / "per_seed"
    per_seed_dir.mkdir(parents=True, exist_ok=True)

    seeds = [AP18_HOUR_BUDGET_BASE_SEED + r for r in range(int(n_seeds))]
    if any((s + 100) in set(seeds) for s in seeds):
        raise ValueError("Seed-Offset-+100-Kollision in AP 18.8 erkannt!")

    records: List[Dict[str, Any]] = []
    pending: List[Tuple[int, int, int]] = []
    for idx, ps in enumerate(seeds):
        p_f = per_seed_dir / f"seed_{idx:02d}_{ps}.json"
        if p_f.exists():
            records.append(json.loads(p_f.read_text(encoding="utf-8")))
        else:
            pending.append((idx, ps, int(n_students)))

    print(f"[AP 18.8] Prospektiver Stundenbudget-Benchmark (R={n_seeds}, N={n_students}, offen={len(pending)}) ...", flush=True)
    if pending:
        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            for rec in ex.map(_hour_budget_single_seed_worker, pending):
                _atomic_write_json(per_seed_dir / f"seed_{rec['seed_idx']:02d}_{rec['population_seed']}.json", rec)
                records.append(rec)
                print(f"  [AP 18.8] Seed {rec['seed_idx']:02d} fertig ({rec['elapsed_s']}s)", flush=True)

    records.sort(key=lambda r: int(r["seed_idx"]))
    b_keys = list(records[0]["budgets"].keys())
    strat_keys = list(records[0]["budgets"][b_keys[0]]["strategies"].keys())
    delta_keys = list(records[0]["budgets"][b_keys[0]]["paired_deltas_per_1000"].keys())

    agg_budgets: Dict[str, Any] = {}
    for bk in b_keys:
        agg_s: Dict[str, Any] = {}
        for sk in strat_keys:
            agg_s[sk] = {
                "prevented_per_1000_eligible": _summarize_with_mean_ci(
                    [r["budgets"][bk]["strategies"][sk]["prevented_per_1000_eligible"] for r in records], decimals=2
                ),
                "prevented_per_1000_hours": _summarize_with_mean_ci(
                    [r["budgets"][bk]["strategies"][sk]["prevented_per_1000_hours"] for r in records], decimals=2
                ),
                "realized_hours_per_1000_eligible": _summarize_with_mean_ci(
                    [1000.0 * r["budgets"][bk]["strategies"][sk]["realized_support_hours"] / r["n_test_active_t2"] for r in records], decimals=1
                ),
                "offered_share_pct": _summarize_with_mean_ci(
                    [100.0 * r["budgets"][bk]["strategies"][sk]["n_offered_access"] / r["n_test_active_t2"] for r in records], decimals=2
                ),
                "n_excluded_nonpositive": _summarize_with_mean_ci(
                    [r["budgets"][bk]["strategies"][sk]["n_excluded_nonpositive"] for r in records], decimals=1
                ),
            }
        agg_d = {
            dk: _summarize_with_mean_ci([r["budgets"][bk]["paired_deltas_per_1000"][dk] for r in records], decimals=2)
            for dk in delta_keys
        }
        agg_budgets[bk] = {
            "target_hour_budget_per_1000_eligible": _summarize_with_mean_ci(
                [1000.0 * r["budgets"][bk]["prospective_budget"]["target_hour_budget_h"] / r["n_test_active_t2"] for r in records], decimals=1
            ),
            "strategies": agg_s,
            "paired_deltas_per_1000": agg_d,
        }

    summary = {
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "package_version": read_package_version(REPO_ROOT),
        "endpoint": "y_noncompletion_h16",
        "budget_mode": "prospective_training_based",
        "n_seeds": len(records),
        "n_students_per_seed": int(n_students),
        "base_seed": AP18_HOUR_BUDGET_BASE_SEED,
        "budgets": agg_budgets,
        "elapsed_seconds": round(time.time() - t0_all, 2),
    }
    out_json = out_dir / "metrics" / "hour_budget_multiseed_summary.json"
    _atomic_write_json(out_json, summary)
    write_run_manifest(
        out_dir,
        run_id="ap18_prospective_hour_budget_multiseed_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=AP18_HOUR_BUDGET_BASE_SEED,
        split_seed=42,
        n_students=int(n_students),
        project_root=REPO_ROOT,
        require_clean_code=require_clean_code,
        extra={"n_seeds": len(records)},
    )
    print(f"[AP 18.8 DONE] Stundenbudget-Multi-Seed gespeichert in {out_json} ({summary['elapsed_seconds']}s)", flush=True)
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="AP 18 (v5.12.0): R=50 Ressourcen, Ex-ante K-Konvergenz & Stundenbudget-Multi-Seed.")
    ap.add_argument("--only_r50_resources", action="store_true")
    ap.add_argument("--skip_k_audit", action="store_true")
    ap.add_argument("--skip_hour_budget", action="store_true")
    ap.add_argument("--k_max", type=int, default=100)
    ap.add_argument("--n_seeds_hours", type=int, default=20)
    ap.add_argument("--max_workers", type=int, default=4)
    ap.add_argument("--require_clean_code", action="store_true")
    args = ap.parse_args()

    refresh_policy_r50_resource_accounting()
    if args.only_r50_resources:
        return
    if not args.skip_k_audit:
        run_exante_k_convergence_audit(max_workers=args.max_workers, k_max=args.k_max)
    if not args.skip_hour_budget:
        run_multiseed_prospective_hour_budget_benchmark(
            n_seeds=args.n_seeds_hours,
            max_workers=args.max_workers,
            require_clean_code=bool(args.require_clean_code),
        )


if __name__ == "__main__":
    main()
