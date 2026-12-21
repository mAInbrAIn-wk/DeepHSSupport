"""
AP 19.4 — Greedy-Rangregel vs. Exakter 0/1-Knapsack (HiGHS MILP) & Kosten-Fehlschätzungs-Stresstest
====================================================================================================
Trennt auf identischen Out-of-Sample-Schätzungen (`R = 20` unabhängige Populationen à `N = 20.000`,
Seeds `89000..89019`, rein prospektives Trainings-Stundenkontingent ohne Test-Leakage) drei Ebenen:
  1. **Schätzmodell:** `dr_aipw_cate` (beobachteter 1-Sem.-Proxy), `pilot_regime_cate`
     (50/50-Mehrsemester-Pilot) und `oracle_features_paired_learner` (latente Zustände an Sem. 2).
  2. **Auswahlalgorithmus:** `greedy_by_score` vs. `greedy_by_benefit_per_hour` vs.
     exakte diskrete Budgetoptimierung `optimal_knapsack_milp` (`allocate_optimal_knapsack_under_hour_budget`
     via `scipy.optimize.milp` / HiGHS: max sum(score_i * x_i) s. t. sum(exp_h_i * x_i) <= B).
  3. **Kostenschätzfehler (`10 %`-Stundenäquivalent):** Systematische Unter-/Überschätzung der
     erwarteten Stunden (`0.7x`, `1.0x`, `1.3x`) sowie krisenkorrelierte Unterschätzung
     (`-30 %` bei übermedianigem Abbruchrisiko) bei festem realem Trainings-Stundenbudget.

Ausführung:
    $env:PYTHONPATH = "src"
    C:\\GitHub_public\\.venv\\Scripts\\python.exe -u scripts/run_v513_knapsack_and_cost_stress.py --require_clean_code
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
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.alignment import assert_aligned_student_ids
from deepsupport.evaluation.allocation import (
    allocate_optimal_knapsack_under_hour_budget,
    allocate_under_hour_budget,
    compute_prospective_hour_budget,
    evaluate_hour_allocation,
)
from deepsupport.evaluation.causal_ground_truth_benchmark import _fit_crossfit_dr_aipw_and_tlearner
from deepsupport.evaluation.student_time_scarcity_benchmark import _simulate_world_student_table
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    read_package_version,
    write_run_manifest,
)


AP19_BASE_SEED = 89000
AP19_BUDGETS: Tuple[float, ...] = (0.10, 0.20)
STD_FCOLS: Tuple[str, ...] = (
    "hzb_note", "hzb_typ_ord",
    "stg_Informatik", "stg_BWL", "stg_Maschinenbau", "stg_Psychologie", "stg_Soziale_Arbeit",
    "cp_s1s2", "cp_rueckstand_s1s2", "exams_attempted_s1s2", "fails_s1s2", "gpa_s1s2",
    "fach_supp_s1s2", "uebf_supp_s1s2", "migrationshintergrund", "erstakademiker",
    "erwerbstaetigkeit_std", "psych_supp_s1s2",
)
ORA_EXTRA_FCOLS: Tuple[str, ...] = (
    "hidden_zeit_puffer",
    "hidden_motivation_s1s2",
    "hidden_soziale_integration_s1s2",
    "hidden_erwartete_note_s1s2",
    "hidden_overload_s1s2",
)


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _summarize(vals: Sequence[Optional[float]], decimals: int = 2) -> Dict[str, Any]:
    clean = [float(v) for v in vals if v is not None and np.isfinite(float(v))]
    n = len(clean)
    if n == 0:
        return {
            "n": 0, "mean": None, "sd": None, "se_mean": None,
            "ci95_mean": None, "p2_5": None, "p97_5": None, "share_gt_0_pct": None,
        }
    arr = np.asarray(clean, dtype=float)
    mean_v = float(np.mean(arr))
    sd_v = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    se_v = sd_v / float(np.sqrt(n)) if n > 1 else 0.0
    t_crit = 2.0930 if n == 20 else 1.96
    return {
        "n": int(n),
        "mean": round(mean_v, decimals),
        "sd": round(sd_v, decimals),
        "se_mean": round(se_v, decimals),
        "ci95_mean": [round(mean_v - t_crit * se_v, decimals), round(mean_v + t_crit * se_v, decimals)],
        "p2_5": round(float(np.percentile(arr, 2.5)), decimals),
        "p97_5": round(float(np.percentile(arr, 97.5)), decimals),
        "share_gt_0_pct": round(100.0 * float(np.mean(arr > 0.0)), 1),
    }


def _eval_three_allocators(
    score_vec: np.ndarray,
    exp_h_plan: np.ndarray,
    bud_h: float,
    *,
    ya_te: np.ndarray,
    yb_te: np.ndarray,
    h_te: np.ndarray,
    min_positive_score: float = 0.0,
) -> Dict[str, Any]:
    n_test = len(score_vec)

    a_gs = allocate_under_hour_budget(score_vec, exp_h_plan, bud_h, min_positive_score=min_positive_score)
    a_gb = allocate_under_hour_budget(
        score_vec / np.maximum(exp_h_plan, 5.0), exp_h_plan, bud_h, min_positive_score=min_positive_score
    )
    a_ks = allocate_optimal_knapsack_under_hour_budget(
        score_vec,
        exp_h_plan,
        bud_h,
        min_positive_score=min_positive_score,
        mip_rel_gap=0.0,
        time_limit_s=120.0,
        allow_suboptimal=False,
    )

    out: Dict[str, Any] = {}
    for name, alloc in (
        ("greedy_by_score", a_gs),
        ("greedy_by_benefit_per_hour", a_gb),
        ("optimal_knapsack_milp", a_ks),
    ):
        ev = evaluate_hour_allocation(
            alloc.selected_mask,
            y_full=ya_te,
            y_no=yb_te,
            realized_hours=h_te,
            expected_hours=exp_h_plan,
            target_budget_h=bud_h,
        )
        ev["offered_share_pct"] = round(100.0 * float(alloc.n_offered) / float(n_test), 2)
        ev["expected_objective_sum"] = round(float(np.sum(score_vec[alloc.selected_mask])), 4)
        ev["n_skipped_over_budget"] = int(alloc.n_skipped_over_budget)
        ev["n_excluded_nonpositive"] = int(alloc.n_excluded_nonpositive)
        ev["solver_status"] = alloc.solver_status
        ev["mip_gap"] = alloc.mip_gap
        ev["mip_rel_gap_requested"] = alloc.mip_rel_gap_requested
        ev["mip_gap_achieved"] = alloc.mip_gap_achieved
        ev["proven_optimal"] = alloc.proven_optimal
        ev["optimality_status"] = alloc.optimality_status
        out[name] = ev

    gs_p = float(out["greedy_by_score"]["prevented_per_1000_eligible"])
    gb_p = float(out["greedy_by_benefit_per_hour"]["prevented_per_1000_eligible"])
    ks_p = float(out["optimal_knapsack_milp"]["prevented_per_1000_eligible"])
    out["paired_deltas_per_1000"] = {
        "knapsack_minus_greedy_score": round(ks_p - gs_p, 3),
        "knapsack_minus_greedy_bph": round(ks_p - gb_p, 3),
        "greedy_bph_minus_greedy_score": round(gb_p - gs_p, 3),
    }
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

    act_mask = (df_a["alive_after_t0"].to_numpy() == 1) & (df_bt2["alive_after_t0"].to_numpy() == 1)
    sub_a = df_a.loc[act_mask].reset_index(drop=True)
    sub_b = df_bt2.loc[act_mask].reset_index(drop=True)

    rng_sp = np.random.default_rng(42 + s_idx)
    perm = rng_sp.permutation(len(sub_a))
    n_fit = int(round(0.85 * len(sub_a)))
    fit_idx, te_idx = perm[:n_fit], perm[n_fit:]
    n_test = len(te_idx)

    X_std_fit = sub_a[list(STD_FCOLS)].to_numpy(dtype=float)[fit_idx]
    X_std_te = sub_a[list(STD_FCOLS)].to_numpy(dtype=float)[te_idx]
    X_ora_fit = sub_a[list(STD_FCOLS) + list(ORA_EXTRA_FCOLS)].to_numpy(dtype=float)[fit_idx]
    X_ora_te = sub_a[list(STD_FCOLS) + list(ORA_EXTRA_FCOLS)].to_numpy(dtype=float)[te_idx]

    ya_fit = sub_a["y_noncompletion_h16"].to_numpy(dtype=int)[fit_idx]
    yb_fit = sub_b["y_noncompletion_h16"].to_numpy(dtype=int)[fit_idx]
    a_s3_fit = sub_a["treat_s3_any"].to_numpy(dtype=int)[fit_idx]
    h_fit = sub_a["support_hours_post_t2"].to_numpy(dtype=float)[fit_idx]

    ya_te = sub_a["y_noncompletion_h16"].to_numpy(dtype=float)[te_idx]
    yb_te = sub_b["y_noncompletion_h16"].to_numpy(dtype=float)[te_idx]
    h_te = sub_a["support_hours_post_t2"].to_numpy(dtype=float)[te_idx]

    # 1. Geschätzte Förderstunden aus Training (standard & oracle)
    exp_h_reg = HistGradientBoostingRegressor(max_iter=140, max_depth=4, random_state=42 + s_idx)
    exp_h_reg.fit(X_std_fit, h_fit)
    exp_h_te = np.clip(exp_h_reg.predict(X_std_te), 1.0, None)

    # 2. Strategie-Scores (alle strikt aus Training)
    score_admin = sub_a["gpa_s1s2"].to_numpy(dtype=float)[te_idx] + 0.5 * sub_a["fails_s1s2"].to_numpy(dtype=float)[te_idx]
    score_risk = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42 + s_idx).fit(
        X_std_fit, ya_fit
    ).predict_proba(X_std_te)[:, 1]
    _, score_dr = _fit_crossfit_dr_aipw_and_tlearner(X_std_fit, a_s3_fit, ya_fit, X_std_te, seed=42 + s_idx)

    rng_pil = np.random.default_rng(909 + s_idx)
    z_pil = rng_pil.integers(0, 2, size=len(fit_idx))
    y_pil = np.where(z_pil == 1, ya_fit, yb_fit).astype(int)
    _, score_pilot = _fit_crossfit_dr_aipw_and_tlearner(
        X_std_fit, z_pil, y_pil, X_std_te, seed=59 + s_idx, fixed_propensity=0.5
    )

    g_fit = (yb_fit - ya_fit).astype(float)
    score_ora = HistGradientBoostingRegressor(max_iter=160, max_depth=4, random_state=77 + s_idx).fit(
        X_ora_fit, g_fit
    ).predict(X_ora_te)

    # Teil A: Algorithmus-Zerlegung auf 10 % & 20 % prospektivem Stundenbudget
    algo_out: Dict[str, Any] = {}
    for b_frac in AP19_BUDGETS:
        b_key = f"budget_{int(round(b_frac * 100))}pct_equiv_hours"
        prosp = compute_prospective_hour_budget(h_fit, n_eligible_target=n_test, budget_frac=b_frac)
        bud_h = float(prosp["target_hour_budget_h"])
        algo_out[b_key] = {
            "prospective_budget": prosp,
            "dr_aipw_cate": _eval_three_allocators(score_dr, exp_h_te, bud_h, ya_te=ya_te, yb_te=yb_te, h_te=h_te),
            "pilot_regime_cate": _eval_three_allocators(score_pilot, exp_h_te, bud_h, ya_te=ya_te, yb_te=yb_te, h_te=h_te),
            "oracle_features_paired_learner": _eval_three_allocators(
                score_ora, exp_h_te, bud_h, ya_te=ya_te, yb_te=yb_te, h_te=h_te
            ),
        }

    # Teil B: Kosten-Fehlschätzungs-Stresstest bei festem 10 %-Stundenbudget
    prosp_10 = compute_prospective_hour_budget(h_fit, n_eligible_target=n_test, budget_frac=0.10)
    bud_10 = float(prosp_10["target_hour_budget_h"])
    med_risk = float(np.median(score_risk))
    risk_corr_h = np.where(score_risk >= med_risk, 0.7 * exp_h_te, exp_h_te)

    stress_regimes: Dict[str, np.ndarray] = {
        "scale_0_7x_underest": 0.7 * exp_h_te,
        "scale_1_0x_calibrated": exp_h_te,
        "scale_1_3x_overest": 1.3 * exp_h_te,
        "risk_correlated_underest": risk_corr_h,
    }
    stress_out: Dict[str, Any] = {}
    for r_name, h_plan in stress_regimes.items():
        adm_alloc = allocate_under_hour_budget(score_admin, h_plan, bud_10, min_positive_score=-np.inf)
        adm_ev = evaluate_hour_allocation(
            adm_alloc.selected_mask, y_full=ya_te, y_no=yb_te, realized_hours=h_te,
            expected_hours=h_plan, target_budget_h=bud_10,
        )
        adm_ev["offered_share_pct"] = round(100.0 * float(adm_alloc.n_offered) / float(n_test), 2)

        dr_block = _eval_three_allocators(score_dr, h_plan, bud_10, ya_te=ya_te, yb_te=yb_te, h_te=h_te)
        pil_block = _eval_three_allocators(score_pilot, h_plan, bud_10, ya_te=ya_te, yb_te=yb_te, h_te=h_te)
        stress_out[r_name] = {
            "admin_rule_2var": {"greedy_by_score": adm_ev},
            "dr_aipw_cate": {
                "greedy_by_score": dr_block["greedy_by_score"],
                "optimal_knapsack_milp": dr_block["optimal_knapsack_milp"],
            },
            "pilot_regime_cate": {
                "greedy_by_score": pil_block["greedy_by_score"],
                "optimal_knapsack_milp": pil_block["optimal_knapsack_milp"],
            },
            "paired_deltas_per_1000": {
                "dr_greedy_minus_admin": round(
                    float(dr_block["greedy_by_score"]["prevented_per_1000_eligible"])
                    - float(adm_ev["prevented_per_1000_eligible"]),
                    3,
                ),
                "dr_knapsack_minus_dr_greedy": dr_block["paired_deltas_per_1000"]["knapsack_minus_greedy_score"],
                "pilot_knapsack_minus_pilot_greedy": pil_block["paired_deltas_per_1000"]["knapsack_minus_greedy_score"],
            },
        }

    return {
        "seed_idx": int(s_idx),
        "population_seed": int(pop_seed),
        "n_students": int(n_students),
        "n_test_active_t2": int(n_test),
        "elapsed_s": round(time.time() - t0, 2),
        "algorithm_comparison": algo_out,
        "cost_misestimation_stress_10pct": stress_out,
    }


def run_knapsack_and_cost_stress(
    n_seeds: int = 20,
    n_students: int = 20000,
    max_workers: int = 4,
    require_clean_code: bool = False,
    force_rerun: bool = False,
) -> Dict[str, Any]:
    assert_clean_code_if_required(REPO_ROOT, require_clean_code)
    t0_all = time.time()
    out_dir = REPO_ROOT / "outputs" / "knapsack_and_cost_stress_v51"
    per_seed_dir = out_dir / "per_seed"
    per_seed_dir.mkdir(parents=True, exist_ok=True)

    seeds = [AP19_BASE_SEED + r for r in range(int(n_seeds))]
    if any((s + 100) in set(seeds) for s in seeds):
        raise ValueError("Seed-Offset-+100-Kollision in AP 19.4 erkannt!")

    records: List[Dict[str, Any]] = []
    pending: List[Tuple[int, int, int]] = []
    for idx, ps in enumerate(seeds):
        p_f = per_seed_dir / f"seed_{idx:02d}_{ps}.json"
        if p_f.exists() and not force_rerun:
            cached = json.loads(p_f.read_text(encoding="utf-8"))
            # AP 21.1: Alte Cache-Dateien ohne optimality_status-Feld automatisch neu rechnen
            sample_ks = cached.get("algorithm_comparison", {}).get("budget_10pct_equiv_hours", {}).get("dr_aipw_cate", {}).get("optimal_knapsack_milp", {})
            if "optimality_status" in sample_ks:
                records.append(cached)
            else:
                pending.append((idx, ps, int(n_students)))
        else:
            pending.append((idx, ps, int(n_students)))

    if pending:
        print(
            f"[AP 19.4] Starte Knapsack- & Kosten-Stresstest für {len(pending)}/{n_seeds} Seeds "
            f"(N={n_students}, {max_workers} Worker) ...",
            flush=True,
        )
        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            futs = {ex.submit(_single_seed_worker, t): t for t in pending}
            for fut in as_completed(futs):
                rec = fut.result()
                s_idx = int(rec["seed_idx"])
                ps = int(rec["population_seed"])
                _atomic_write_json(per_seed_dir / f"seed_{s_idx:02d}_{ps}.json", rec)
                records.append(rec)
                print(f"  [AP 19.4] Seed {s_idx + 1:02d}/{n_seeds} (seed={ps}) fertig in {rec['elapsed_s']}s", flush=True)

    records.sort(key=lambda r: int(r["seed_idx"]))

    # Aggregiere Teil A (Algorithmus-Zerlegung)
    algo_summary: Dict[str, Any] = {}
    for b_frac in AP19_BUDGETS:
        b_key = f"budget_{int(round(b_frac * 100))}pct_equiv_hours"
        bud_per_1k = [
            1000.0 * float(r["algorithm_comparison"][b_key]["prospective_budget"]["target_hour_budget_h"])
            / float(r["n_test_active_t2"])
            for r in records
        ]
        b_out: Dict[str, Any] = {"target_hour_budget_per_1000_eligible": _summarize(bud_per_1k, decimals=1)}
        for pol in ("dr_aipw_cate", "pilot_regime_cate", "oracle_features_paired_learner"):
            p_out: Dict[str, Any] = {}
            for alg in ("greedy_by_score", "greedy_by_benefit_per_hour", "optimal_knapsack_milp"):
                p_out[alg] = {
                    "prevented_per_1000_eligible": _summarize(
                        [r["algorithm_comparison"][b_key][pol][alg]["prevented_per_1000_eligible"] for r in records], 2
                    ),
                    "prevented_per_1000_hours": _summarize(
                        [r["algorithm_comparison"][b_key][pol][alg]["prevented_per_1000_hours"] for r in records], 2
                    ),
                    "offered_share_pct": _summarize(
                        [r["algorithm_comparison"][b_key][pol][alg]["offered_share_pct"] for r in records], 2
                    ),
                    "realized_vs_budget_pct": _summarize(
                        [r["algorithm_comparison"][b_key][pol][alg]["realized_vs_budget_pct"] for r in records], 2
                    ),
                    "expected_objective_sum": _summarize(
                        [r["algorithm_comparison"][b_key][pol][alg]["expected_objective_sum"] for r in records], 2
                    ),
                }
            p_out["paired_deltas_per_1000"] = {
                dk: _summarize([r["algorithm_comparison"][b_key][pol]["paired_deltas_per_1000"][dk] for r in records], 2)
                for dk in ("knapsack_minus_greedy_score", "knapsack_minus_greedy_bph", "greedy_bph_minus_greedy_score")
            }
            b_out[pol] = p_out
        algo_summary[b_key] = b_out

    # Aggregiere Teil B (Kosten-Fehlschätzungs-Stresstest)
    stress_summary: Dict[str, Any] = {}
    for r_name in ("scale_0_7x_underest", "scale_1_0x_calibrated", "scale_1_3x_overest", "risk_correlated_underest"):
        r_out: Dict[str, Any] = {}
        for pol, algs in (
            ("admin_rule_2var", ("greedy_by_score",)),
            ("dr_aipw_cate", ("greedy_by_score", "optimal_knapsack_milp")),
            ("pilot_regime_cate", ("greedy_by_score", "optimal_knapsack_milp")),
        ):
            r_out[pol] = {}
            for alg in algs:
                r_out[pol][alg] = {
                    "prevented_per_1000_eligible": _summarize(
                        [r["cost_misestimation_stress_10pct"][r_name][pol][alg]["prevented_per_1000_eligible"] for r in records], 2
                    ),
                    "prevented_per_1000_hours": _summarize(
                        [r["cost_misestimation_stress_10pct"][r_name][pol][alg]["prevented_per_1000_hours"] for r in records], 2
                    ),
                    "offered_share_pct": _summarize(
                        [r["cost_misestimation_stress_10pct"][r_name][pol][alg]["offered_share_pct"] for r in records], 2
                    ),
                    "realized_vs_budget_pct": _summarize(
                        [r["cost_misestimation_stress_10pct"][r_name][pol][alg]["realized_vs_budget_pct"] for r in records], 2
                    ),
                }
        r_out["paired_deltas_per_1000"] = {
            dk: _summarize([r["cost_misestimation_stress_10pct"][r_name]["paired_deltas_per_1000"][dk] for r in records], 2)
            for dk in ("dr_greedy_minus_admin", "dr_knapsack_minus_dr_greedy", "pilot_knapsack_minus_pilot_greedy")
        }
        stress_summary[r_name] = r_out

    write_run_manifest(
        out_dir,
        run_id="ap19_knapsack_and_cost_stress_R20_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=AP19_BASE_SEED,
        split_seed=42,
        n_students=int(n_students),
        data_dir="in_memory_dgp_v51",
        project_root=REPO_ROOT,
        require_clean_code=require_clean_code,
        extra={"n_seeds": int(n_seeds), "budgets": list(AP19_BUDGETS)},
    )

    # AP 20.1: Solver-Status- & Optimalitäts-Vertrag über alle Knapsack-Lösungen aggregieren
    ks_solves: List[Dict[str, Any]] = []
    for r in records:
        for b_frac in AP19_BUDGETS:
            b_key = f"budget_{int(round(b_frac * 100))}pct_equiv_hours"
            for pol in ("dr_aipw_cate", "pilot_regime_cate", "oracle_features_paired_learner"):
                ks_solves.append(r["algorithm_comparison"][b_key][pol]["optimal_knapsack_milp"])
        for r_name in ("scale_0_7x_underest", "scale_1_0x_calibrated", "scale_1_3x_overest", "risk_correlated_underest"):
            for pol in ("dr_aipw_cate", "pilot_regime_cate"):
                ks_solves.append(r["cost_misestimation_stress_10pct"][r_name][pol]["optimal_knapsack_milp"])

    n_total_ks = len(ks_solves)
    n_proven_opt = sum(1 for x in ks_solves if x.get("proven_optimal") is True)
    n_repaired = sum(1 for x in ks_solves if x.get("optimality_status") == "feasible_repaired")
    status_counts: Dict[str, int] = {}
    for x in ks_solves:
        st_lbl = str(x.get("optimality_status") or "unknown")
        status_counts[st_lbl] = status_counts.get(st_lbl, 0) + 1
    gaps = [float(x["mip_gap_achieved"]) for x in ks_solves if x.get("mip_gap_achieved") is not None]
    statuses = sorted({int(x["solver_status"]) for x in ks_solves if x.get("solver_status") is not None})
    knapsack_solver_contract = {
        "mip_rel_gap_requested": 0.0,
        "mip_rel_gap_target": 0.0,
        "time_limit_s": 120.0,
        "allow_suboptimal": False,
        "total_knapsack_solves": n_total_ks,
        "n_proven_optimal": n_proven_opt,
        "n_repaired_solves": n_repaired,
        "all_proven_optimal": (n_total_ks > 0 and n_proven_opt == n_total_ks and n_repaired == 0),
        "max_mip_gap": round(max(gaps), 8) if gaps else None,
        "max_mip_gap_achieved": round(max(gaps), 8) if gaps else None,
        "solver_statuses_seen": statuses,
        "optimality_statuses_counts": status_counts,
    }

    payload: Dict[str, Any] = {
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "package_version": read_package_version(REPO_ROOT),
        "endpoint": "y_noncompletion_h16",
        "budget_mode": "prospective_training_based",
        "n_seeds": int(n_seeds),
        "n_students_per_seed": int(n_students),
        "base_seed": int(AP19_BASE_SEED),
        "knapsack_solver_contract": knapsack_solver_contract,
        "algorithm_comparison": algo_summary,
        "cost_misestimation_stress_10pct": stress_summary,
        "elapsed_seconds": round(time.time() - t0_all, 2),
    }
    out_json = out_dir / "metrics" / "knapsack_cost_stress_summary.json"
    _atomic_write_json(out_json, payload)
    print(f"[AP 19.4 DONE] Gespeichert in {out_json} ({payload['elapsed_seconds']}s)", flush=True)
    return payload


def main() -> None:
    ap = argparse.ArgumentParser(description="AP 19.4: Greedy vs. Exact 0/1-Knapsack & Cost Misestimation Stress Test")
    ap.add_argument("--n_seeds", type=int, default=20)
    ap.add_argument("--n_students", type=int, default=20000)
    ap.add_argument("--max_workers", type=int, default=4)
    ap.add_argument("--require_clean_code", action="store_true")
    ap.add_argument("--force_rerun", action="store_true")
    args = ap.parse_args()
    run_knapsack_and_cost_stress(
        n_seeds=args.n_seeds,
        n_students=args.n_students,
        max_workers=args.max_workers,
        require_clean_code=bool(args.require_clean_code),
        force_rerun=bool(args.force_rerun),
    )


if __name__ == "__main__":
    main()
