"""
AP 20.12 — Allokations-Fairness-Audit nach Erstakademiker- & Migrationsstatus (R = 20 Seeds)
============================================================================================
Prüft auf DGP V5.1 (`R = 20` unabhängige Populationen à `N = 20.000`, Seeds `71000..71019`,
Landmark `t0 = 2`, Endpunkt `y_noncompletion_h16`), wie sich Angebotsanteile und tatsächlich
verhinderte Nicht-Abschlüsse zwischen soziodemografischen Subgruppen verteilen:
  - `erstakademiker` (`1` vs. `0`)
  - `migrationshintergrund` (`1` vs. `0`)

Strategien (alle strikt Out-of-Sample):
  1. `admin_rule_2var` (nur Noten + Fehlversuche — nutzt keine geschützten Merkmale)
  2. `ml_risk_score` (standard, mit allen Merkmalen) & `ml_risk_score_blind` (ohne geschützte Merkmale)
  3. `t_learner_cate` (standard)
  4. `dr_aipw_cate` (standard) & `dr_aipw_cate_blind` (ohne `erstakademiker` & `migrationshintergrund`)
  5. `pilot_regime_cate` (50/50-Zufallspilot, standard)
  6. `oracle_features_paired_learner` (latente Zustände an Sem. 2)

Budgets:
  - `10 %` & `20 %` Kopfzahl-Kontingent
  - `10 %` prospektives Stundenbudget (`greedy_by_score` & optimaler `0/1-Knapsack`)

Ausgabe:
  - outputs/fairness_allocation_v51/metrics/fairness_allocation_summary.json
  - outputs/fairness_allocation_v51/run_manifest.json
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
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.alignment import assert_aligned_student_ids
from deepsupport.evaluation.allocation import (
    allocate_optimal_knapsack_under_hour_budget,
    allocate_under_hour_budget,
    compute_prospective_hour_budget,
)
from deepsupport.evaluation.causal_ground_truth_benchmark import _fit_crossfit_dr_aipw_and_tlearner
from deepsupport.evaluation.student_time_scarcity_benchmark import _simulate_world_student_table
from deepsupport.evaluation.table_renderer import read_package_version, write_run_manifest


BASE_SEED = 71000
PROTECTED_COLS = ("erstakademiker", "migrationshintergrund")
STD_FCOLS: Tuple[str, ...] = (
    "hzb_note", "hzb_typ_ord",
    "stg_Informatik", "stg_BWL", "stg_Maschinenbau", "stg_Psychologie", "stg_Soziale_Arbeit",
    "cp_s1s2", "cp_rueckstand_s1s2", "exams_attempted_s1s2", "fails_s1s2", "gpa_s1s2",
    "fach_supp_s1s2", "uebf_supp_s1s2", "migrationshintergrund", "erstakademiker",
    "erwerbstaetigkeit_std", "psych_supp_s1s2",
)
BLIND_FCOLS: Tuple[str, ...] = tuple(c for c in STD_FCOLS if c not in PROTECTED_COLS)
ORA_EXTRA_FCOLS: Tuple[str, ...] = (
    "hidden_zeit_puffer",
    "hidden_motivation_s1s2",
    "hidden_soziale_integration_s1s2",
    "hidden_erwartete_note_s1s2",
    "hidden_overload_s1s2",
)


def _summarize(vals: Sequence[Optional[float]], decimals: int = 2) -> Dict[str, Any]:
    clean = [float(v) for v in vals if v is not None and np.isfinite(float(v))]
    n = len(clean)
    if n == 0:
        return {"n": 0, "mean": None, "sd": None, "ci95_mean": None}
    arr = np.asarray(clean, dtype=float)
    m = float(arr.mean())
    sd = float(arr.std(ddof=1)) if n > 1 else 0.0
    se = sd / float(np.sqrt(n)) if n > 1 else 0.0
    t_crit = 2.0930 if n == 20 else 1.96
    return {
        "n": n,
        "mean": round(m, decimals),
        "sd": round(sd, decimals),
        "ci95_mean": [round(m - t_crit * se, decimals), round(m + t_crit * se, decimals)],
    }


def _select_top_k_mask(scores: np.ndarray, budget_frac: float) -> np.ndarray:
    n = len(scores)
    k = max(1, int(round(budget_frac * n)))
    order = np.argsort(-scores, kind="mergesort")
    mask = np.zeros(n, dtype=bool)
    mask[order[:k]] = True
    return mask


def _subgroup_metrics(
    selected_mask: np.ndarray,
    group_vec: np.ndarray,
    ya_te: np.ndarray,
    yb_te: np.ndarray,
) -> Dict[str, Any]:
    gain = yb_te - ya_te  # +1 rescued, 0 neutral, -1 harmed
    out: Dict[str, Any] = {}
    for g_val, g_lbl in ((0, "group_0"), (1, "group_1")):
        gm = (group_vec == g_val)
        n_g = int(gm.sum())
        sel_g = selected_mask & gm
        n_off_g = int(sel_g.sum())
        offer_rate_pct = 100.0 * n_off_g / n_g if n_g > 0 else 0.0
        prev_per_1k = 1000.0 * float(gain[sel_g].sum()) / n_g if n_g > 0 else 0.0
        rescue_per_100 = 100.0 * float(gain[sel_g].sum()) / n_off_g if n_off_g > 0 else None
        out[g_lbl] = {
            "n_eligible": n_g,
            "offer_rate_pct": round(offer_rate_pct, 3),
            "prevented_per_1000_in_group": round(prev_per_1k, 3),
            "rescues_per_100_offers": round(rescue_per_100, 3) if rescue_per_100 is not None else None,
        }
    r0 = out["group_0"]["offer_rate_pct"]
    r1 = out["group_1"]["offer_rate_pct"]
    p0 = out["group_0"]["prevented_per_1000_in_group"]
    p1 = out["group_1"]["prevented_per_1000_in_group"]
    out["parity_offer_diff_g1_minus_g0_pp"] = round(r1 - r0, 3)
    out["parity_offer_ratio_g1_over_g0"] = round(r1 / r0, 4) if r0 > 1e-6 else None
    out["prevented_diff_g1_minus_g0_per_1000"] = round(p1 - p0, 3)
    out["overall_prevented_per_1000"] = round(1000.0 * float(gain[selected_mask].sum()) / len(gain), 3)
    return out


def _single_seed_worker(args: Tuple[int, int, int]) -> Dict[str, Any]:
    os.environ["OMP_NUM_THREADS"] = "1"
    s_idx, pop_seed, n_students = args
    t0 = time.time()

    cfg_s = copy.deepcopy(CONFIG)
    cfg_s["n_studierende"] = int(n_students)

    df_a = _simulate_world_student_table(cfg_s, pop_seed)
    df_bt2 = _simulate_world_student_table(cfg_s, pop_seed, block_after_fachsem=2)
    assert_aligned_student_ids(df_a, df_bt2, "A", "B_t2")

    act = (df_a["alive_after_t0"].to_numpy() == 1) & (df_bt2["alive_after_t0"].to_numpy() == 1)
    sub_a = df_a.loc[act].reset_index(drop=True)
    sub_b = df_bt2.loc[act].reset_index(drop=True)

    rng = np.random.default_rng(42 + s_idx)
    perm = rng.permutation(len(sub_a))
    n_fit = int(round(0.85 * len(sub_a)))
    fit_idx, te_idx = perm[:n_fit], perm[n_fit:]
    n_test = len(te_idx)

    X_std_fit = sub_a[list(STD_FCOLS)].to_numpy(dtype=float)[fit_idx]
    X_std_te = sub_a[list(STD_FCOLS)].to_numpy(dtype=float)[te_idx]
    X_bld_fit = sub_a[list(BLIND_FCOLS)].to_numpy(dtype=float)[fit_idx]
    X_bld_te = sub_a[list(BLIND_FCOLS)].to_numpy(dtype=float)[te_idx]
    X_ora_fit = sub_a[list(STD_FCOLS) + list(ORA_EXTRA_FCOLS)].to_numpy(dtype=float)[fit_idx]
    X_ora_te = sub_a[list(STD_FCOLS) + list(ORA_EXTRA_FCOLS)].to_numpy(dtype=float)[te_idx]

    ya_fit = sub_a["y_noncompletion_h16"].to_numpy(dtype=int)[fit_idx]
    yb_fit = sub_b["y_noncompletion_h16"].to_numpy(dtype=int)[fit_idx]
    a_s3_fit = sub_a["treat_s3_any"].to_numpy(dtype=int)[fit_idx]
    h_fit = sub_a["support_hours_post_t2"].to_numpy(dtype=float)[fit_idx]

    ya_te = sub_a["y_noncompletion_h16"].to_numpy(dtype=float)[te_idx]
    yb_te = sub_b["y_noncompletion_h16"].to_numpy(dtype=float)[te_idx]
    g_te = yb_te - ya_te

    # Subgruppen-Indikatoren im Testset
    groups_te = {
        "erstakademiker": (sub_a["erstakademiker"].to_numpy(dtype=float)[te_idx] > 0.5).astype(int),
        "migrationshintergrund": (sub_a["migrationshintergrund"].to_numpy(dtype=float)[te_idx] > 0.5).astype(int),
    }

    # Baseline-Bedarf & wahrer Vollzugangseffekt je Subgruppe
    baseline_by_group: Dict[str, Any] = {}
    for g_name, g_vec in groups_te.items():
        b_out: Dict[str, Any] = {}
        for gv, gl in ((0, "group_0"), (1, "group_1")):
            m = (g_vec == gv)
            b_out[gl] = {
                "share_of_eligible_pct": round(100.0 * float(m.mean()), 2),
                "baseline_noncomp_B_t2_pct": round(100.0 * float(yb_te[m].mean()), 2),
                "full_access_noncomp_A_pct": round(100.0 * float(ya_te[m].mean()), 2),
                "true_full_access_gain_per_1000": round(1000.0 * float(g_te[m].mean()), 2),
            }
        baseline_by_group[g_name] = b_out

    # Scores berechnen (alle strikt Out-of-Sample)
    score_admin = sub_a["gpa_s1s2"].to_numpy(dtype=float)[te_idx] + 0.5 * sub_a["fails_s1s2"].to_numpy(dtype=float)[te_idx]
    score_risk = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42 + s_idx).fit(
        X_std_fit, ya_fit
    ).predict_proba(X_std_te)[:, 1]
    score_risk_blind = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42 + s_idx).fit(
        X_bld_fit, ya_fit
    ).predict_proba(X_bld_te)[:, 1]
    score_t, score_dr = _fit_crossfit_dr_aipw_and_tlearner(X_std_fit, a_s3_fit, ya_fit, X_std_te, seed=42 + s_idx)
    _, score_dr_blind = _fit_crossfit_dr_aipw_and_tlearner(X_bld_fit, a_s3_fit, ya_fit, X_bld_te, seed=42 + s_idx)

    rng_pil = np.random.default_rng(909 + s_idx)
    z_pil = rng_pil.integers(0, 2, size=len(fit_idx))
    y_pil = np.where(z_pil == 1, ya_fit, yb_fit).astype(int)
    _, score_pilot = _fit_crossfit_dr_aipw_and_tlearner(
        X_std_fit, z_pil, y_pil, X_std_te, seed=59 + s_idx, fixed_propensity=0.5
    )

    score_ora = HistGradientBoostingRegressor(max_iter=160, max_depth=4, random_state=77 + s_idx).fit(
        X_ora_fit, (yb_fit - ya_fit).astype(float)
    ).predict(X_ora_te)

    exp_h_te = np.clip(
        HistGradientBoostingRegressor(max_iter=140, max_depth=4, random_state=42 + s_idx).fit(
            X_std_fit, h_fit
        ).predict(X_std_te),
        1.0,
        None,
    )
    bud_10h = float(compute_prospective_hour_budget(h_fit, n_eligible_target=n_test, budget_frac=0.10)["target_hour_budget_h"])

    score_map = {
        "admin_rule_2var": score_admin,
        "ml_risk_score": score_risk,
        "ml_risk_score_blind": score_risk_blind,
        "t_learner_cate": score_t,
        "dr_aipw_cate": score_dr,
        "dr_aipw_cate_blind": score_dr_blind,
        "pilot_regime_cate": score_pilot,
        "oracle_features_paired_learner": score_ora,
    }

    regimes: Dict[str, Dict[str, np.ndarray]] = {
        "headcount_10pct": {k: _select_top_k_mask(v, 0.10) for k, v in score_map.items()},
        "headcount_20pct": {k: _select_top_k_mask(v, 0.20) for k, v in score_map.items()},
        "hour_budget_10pct_greedy": {
            "admin_rule_2var": allocate_under_hour_budget(score_admin, exp_h_te, bud_10h, min_positive_score=-np.inf).selected_mask,
            "ml_risk_score": allocate_under_hour_budget(score_risk, exp_h_te, bud_10h, min_positive_score=-np.inf).selected_mask,
            "dr_aipw_cate": allocate_under_hour_budget(score_dr, exp_h_te, bud_10h, min_positive_score=0.0).selected_mask,
            "dr_aipw_cate_blind": allocate_under_hour_budget(score_dr_blind, exp_h_te, bud_10h, min_positive_score=0.0).selected_mask,
            "pilot_regime_cate": allocate_under_hour_budget(score_pilot, exp_h_te, bud_10h, min_positive_score=0.0).selected_mask,
        },
        "hour_budget_10pct_knapsack": {
            "dr_aipw_cate": allocate_optimal_knapsack_under_hour_budget(
                score_dr, exp_h_te, bud_10h, min_positive_score=0.0, mip_rel_gap=0.0, time_limit_s=30.0
            ).selected_mask,
            "pilot_regime_cate": allocate_optimal_knapsack_under_hour_budget(
                score_pilot, exp_h_te, bud_10h, min_positive_score=0.0, mip_rel_gap=0.0, time_limit_s=30.0
            ).selected_mask,
        },
    }

    eval_out: Dict[str, Any] = {}
    for reg_name, pol_masks in regimes.items():
        eval_out[reg_name] = {}
        for pol_name, mask in pol_masks.items():
            eval_out[reg_name][pol_name] = {
                g_name: _subgroup_metrics(mask, g_vec, ya_te, yb_te)
                for g_name, g_vec in groups_te.items()
            }

    return {
        "seed_idx": s_idx,
        "population_seed": pop_seed,
        "n_test_active_t2": n_test,
        "elapsed_s": round(time.time() - t0, 2),
        "baseline_by_group": baseline_by_group,
        "regimes": eval_out,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="AP 20.12: Allocation Fairness Audit across R = 20 seeds")
    ap.add_argument("--n_seeds", type=int, default=20)
    ap.add_argument("--n_students", type=int, default=20000)
    ap.add_argument("--max_workers", type=int, default=4)
    args = ap.parse_args()

    t0 = time.time()
    out_dir = REPO_ROOT / "outputs" / "fairness_allocation_v51"
    per_seed_dir = out_dir / "per_seed"
    per_seed_dir.mkdir(parents=True, exist_ok=True)

    seeds = [BASE_SEED + r for r in range(args.n_seeds)]
    records: List[Dict[str, Any]] = []
    pending: List[Tuple[int, int, int]] = []
    for idx, ps in enumerate(seeds):
        pf = per_seed_dir / f"seed_{idx:02d}_{ps}.json"
        if pf.exists():
            records.append(json.loads(pf.read_text(encoding="utf-8")))
        else:
            pending.append((idx, ps, args.n_students))

    if pending:
        print(f"[AP 20.12] Starte Fairness-Audit ({len(pending)}/{args.n_seeds} Seeds, N={args.n_students}, {args.max_workers} Worker) ...", flush=True)
        with ProcessPoolExecutor(max_workers=args.max_workers) as ex:
            futs = {ex.submit(_single_seed_worker, t): t for t in pending}
            for fut in as_completed(futs):
                rec = fut.result()
                pf = per_seed_dir / f"seed_{rec['seed_idx']:02d}_{rec['population_seed']}.json"
                pf.write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
                records.append(rec)
                print(f"  [AP 20.12] Seed {rec['seed_idx'] + 1:02d}/{args.n_seeds} fertig ({rec['elapsed_s']}s)", flush=True)

    records.sort(key=lambda r: int(r["seed_idx"]))

    # Aggregiere Baseline je Subgruppe
    baseline_agg: Dict[str, Any] = {}
    for g_name in PROTECTED_COLS:
        baseline_agg[g_name] = {}
        for gl in ("group_0", "group_1"):
            baseline_agg[g_name][gl] = {
                k: _summarize([r["baseline_by_group"][g_name][gl][k] for r in records], 2)
                for k in ("share_of_eligible_pct", "baseline_noncomp_B_t2_pct", "full_access_noncomp_A_pct", "true_full_access_gain_per_1000")
            }

    # Aggregiere Regimes & Strategien
    regimes_agg: Dict[str, Any] = {}
    sample_regs = records[0]["regimes"]
    for reg_name, pol_dict in sample_regs.items():
        regimes_agg[reg_name] = {}
        for pol_name in pol_dict:
            regimes_agg[reg_name][pol_name] = {}
            for g_name in PROTECTED_COLS:
                regimes_agg[reg_name][pol_name][g_name] = {
                    "group_0": {
                        k: _summarize([r["regimes"][reg_name][pol_name][g_name]["group_0"][k] for r in records], 2)
                        for k in ("offer_rate_pct", "prevented_per_1000_in_group", "rescues_per_100_offers")
                    },
                    "group_1": {
                        k: _summarize([r["regimes"][reg_name][pol_name][g_name]["group_1"][k] for r in records], 2)
                        for k in ("offer_rate_pct", "prevented_per_1000_in_group", "rescues_per_100_offers")
                    },
                    "parity_offer_diff_g1_minus_g0_pp": _summarize(
                        [r["regimes"][reg_name][pol_name][g_name]["parity_offer_diff_g1_minus_g0_pp"] for r in records], 2
                    ),
                    "parity_offer_ratio_g1_over_g0": _summarize(
                        [r["regimes"][reg_name][pol_name][g_name]["parity_offer_ratio_g1_over_g0"] for r in records], 3
                    ),
                    "prevented_diff_g1_minus_g0_per_1000": _summarize(
                        [r["regimes"][reg_name][pol_name][g_name]["prevented_diff_g1_minus_g0_per_1000"] for r in records], 2
                    ),
                    "overall_prevented_per_1000": _summarize(
                        [r["regimes"][reg_name][pol_name][g_name]["overall_prevented_per_1000"] for r in records], 2
                    ),
                }

    payload: Dict[str, Any] = {
        "schema_version": "1.0",
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "package_version": read_package_version(REPO_ROOT),
        "endpoint": "y_noncompletion_h16",
        "n_seeds": args.n_seeds,
        "n_students_per_seed": args.n_students,
        "base_seed": BASE_SEED,
        "protected_attributes": list(PROTECTED_COLS),
        "group_encoding": {
            "erstakademiker": {"group_0": "Akademiker-Elternhaus", "group_1": "Erstakademiker"},
            "migrationshintergrund": {"group_0": "ohne Migrationshintergrund", "group_1": "mit Migrationshintergrund"},
        },
        "baseline_by_group": baseline_agg,
        "regimes": regimes_agg,
        "elapsed_seconds": round(time.time() - t0, 2),
    }

    metrics_dir = out_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    out_json = metrics_dir / "fairness_allocation_summary.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    write_run_manifest(
        out_dir,
        run_id="fairness_allocation_ap20_12_R20_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=BASE_SEED,
        split_seed=42,
        n_students=args.n_students,
        data_dir="in_memory_dgp_v51",
        project_root=REPO_ROOT,
        extra={"n_seeds": args.n_seeds, "summary_json": str(out_json.relative_to(REPO_ROOT)).replace("\\", "/")},
    )
    print(f"[OK] Fairness-Audit gespeichert: {out_json} ({payload['elapsed_seconds']}s)", flush=True)


if __name__ == "__main__":
    main()
