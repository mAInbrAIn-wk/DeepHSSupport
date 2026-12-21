"""
AP 21.9 — Kapazitätsabhängige Förderwirkung / Überfüllungs-Stresstest (PythonLXC Suite)
========================================================================================
Prüft eine tragende Annahme des Simulators (SUTVA / kapazitätsunabhängige Wirkung):
*Bleibt die Rangfolge der Vergaberegeln (`admin_rule_2var`, `ml_risk_score`,
`t_learner_cate`, `dr_aipw_cate`, `pilot_regime_cate`, `oracle_features_paired_learner`)
stabil, wenn ein größeres oder stundenintensiveres ausgewähltes Kontingent die
Wirksamkeit der Förderung durch Überfüllung (Gruppengröße / Betreuungsengpass) dämpft,
während die Zeitkosten der Studierenden unverändert bleiben?*

Zwei Auswertungsebenen über `R = 20` unabhängige Populationen à `N = 20.000`
(Seeds `92000..92019`, strikt ohne Seed-Offset-+100-Kollision, `crowding_after_fachsem = 2`
so dass Semester 1–2 und alle trainierten Modelle zu 100 % identisch bleiben):
  - **Teil A (Exakte Wirkungsdämpfung ohne Interpolation):**
    Direkte Simulation für `crowding_efficacy_factor ∈ {1.00, 0.80, 0.65, 0.50, 0.35, 0.20}`
    bei unveränderten Zeitkosten (`30 h / 10 h / 5–15 h`). Misst verhinderte Nicht-Abschlüsse
    pro 1.000 Berechtigte, Anteil Geschädigter (`g_i = -1`) und paarweise Rangdifferenzen.
  - **Teil B (Endogene Auslastungs-Überfüllung je Strategie):**
    Bezieht die tatsächlich rekrutierten Förderstunden jeder Strategie `H_pol` auf eine
    Referenzkapazität `H_cap` (10 %-Kopfzahl-Stundenäquivalent der Trainingskohorte):
      `u_pol = H_pol / H_cap`, `f_pol = 1 / (1 + gamma * max(0, u_pol - 1))`
    für `gamma ∈ {0.0, 0.5, 1.0, 2.0}` über Budgets `{5 %, 10 %, 15 %, 20 %}` (stückweise
    linear zwischen den exakt simulierten Stützstellen ausgewertet). Strategien, die
    starke 30 h-Nutzer rekrutieren, erzeugen damit endogen stärkere Überfüllung.

Ausführung (PythonLXC empfohlen, lokal mit `--n_seeds 2 --n_students 2000` als Smoke-Test):
    PYTHONPATH=src python3 -u scripts/bench_capacity_crowding_lxc.py --n_seeds 20 --max_workers 5 --require_clean_code
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
from datetime import datetime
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
from deepsupport.evaluation.allocation import compute_prospective_hour_budget
from deepsupport.evaluation.causal_ground_truth_benchmark import _fit_crossfit_dr_aipw_and_tlearner
from deepsupport.evaluation.student_time_scarcity_benchmark import _simulate_world_student_table
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    read_package_version,
    write_run_manifest,
)


BASE_SEED = 92000
EFFICACY_GRID: Tuple[float, ...] = (1.00, 0.80, 0.65, 0.50, 0.35, 0.20)
BUDGET_FRACS: Tuple[float, ...] = (0.05, 0.10, 0.15, 0.20)
GAMMA_LEVELS: Tuple[float, ...] = (0.0, 0.5, 1.0, 2.0)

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
        return {"n": 0, "mean": None, "sd": None, "ci95_mean": None, "p2_5": None, "p97_5": None}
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
        "p2_5": round(float(np.percentile(arr, 2.5)), decimals),
        "p97_5": round(float(np.percentile(arr, 97.5)), decimals),
    }


def _select_top_k(scores: np.ndarray, frac: float) -> np.ndarray:
    n = len(scores)
    k = max(1, int(round(frac * n)))
    order = np.argsort(-scores, kind="mergesort")
    m = np.zeros(n, dtype=bool)
    m[order[:k]] = True
    return m


def _interp_metric(f_val: float, grid_vals: Dict[float, float]) -> float:
    pts = sorted(grid_vals.items())  # ascending f: (0.20, ...), ..., (1.00, ...)
    if f_val <= pts[0][0]:
        return float(pts[0][1])
    if f_val >= pts[-1][0]:
        return float(pts[-1][1])
    for i in range(len(pts) - 1):
        f0, v0 = pts[i]
        f1, v1 = pts[i + 1]
        if f0 <= f_val <= f1:
            w = (f_val - f0) / max(1e-12, f1 - f0)
            return float(v0 + w * (v1 - v0))
    return float(pts[-1][1])


def _single_seed_worker(args: Tuple[int, int, int]) -> Dict[str, Any]:
    os.environ["OMP_NUM_THREADS"] = "1"
    s_idx, pop_seed, n_students = args
    t0 = time.time()

    cfg_base = copy.deepcopy(CONFIG)
    cfg_base["n_studierende"] = int(n_students)

    df_b = _simulate_world_student_table(cfg_base, pop_seed, block_after_fachsem=2)
    world_tables: Dict[float, Any] = {}
    for f_eff in EFFICACY_GRID:
        cfg_f = copy.deepcopy(cfg_base)
        if f_eff < 1.0:
            cfg_f["crowding_efficacy_factor"] = float(f_eff)
            cfg_f["crowding_after_fachsem"] = 2
        df_f = _simulate_world_student_table(cfg_f, pop_seed)
        assert_aligned_student_ids(df_f, df_b, f"A_f{f_eff:.2f}", "B_t2")
        world_tables[f_eff] = df_f

    df_a = world_tables[1.00]
    act = (df_a["alive_after_t0"].to_numpy() == 1) & (df_b["alive_after_t0"].to_numpy() == 1)
    # Sicherstellen, dass alle Crowding-Welten bis Sem. 2 identisch aktiv sind
    for f_eff, df_f in world_tables.items():
        if not np.array_equal(df_f["alive_after_t0"].to_numpy() == 1, df_a["alive_after_t0"].to_numpy() == 1):
            raise RuntimeError(f"Sem.-2-Invarianz verletzt für crowding_efficacy_factor={f_eff}")

    sub_a = df_a.loc[act].reset_index(drop=True)
    sub_b = df_b.loc[act].reset_index(drop=True)
    sub_by_f = {f_eff: df_f.loc[act].reset_index(drop=True) for f_eff, df_f in world_tables.items()}

    rng = np.random.default_rng(42 + s_idx)
    perm = rng.permutation(len(sub_a))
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

    yb_te = sub_b["y_noncompletion_h16"].to_numpy(dtype=float)[te_idx]
    ya_te_by_f = {f_eff: df_f["y_noncompletion_h16"].to_numpy(dtype=float)[te_idx] for f_eff, df_f in sub_by_f.items()}
    h_te_by_f = {f_eff: df_f["support_hours_post_t2"].to_numpy(dtype=float)[te_idx] for f_eff, df_f in sub_by_f.items()}

    # Scores werden EINMALIG aus der Baseline-Welt A trainiert (keine Kenntnis der Überfüllung beim Training)
    score_admin = sub_a["gpa_s1s2"].to_numpy(dtype=float)[te_idx] + 0.5 * sub_a["fails_s1s2"].to_numpy(dtype=float)[te_idx]
    score_risk = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42 + s_idx).fit(
        X_std_fit, ya_fit
    ).predict_proba(X_std_te)[:, 1]
    score_t, score_dr = _fit_crossfit_dr_aipw_and_tlearner(X_std_fit, a_s3_fit, ya_fit, X_std_te, seed=42 + s_idx)

    rng_pil = np.random.default_rng(909 + s_idx)
    z_pil = rng_pil.integers(0, 2, size=len(fit_idx))
    y_pil = np.where(z_pil == 1, ya_fit, yb_fit).astype(int)
    _, score_pilot = _fit_crossfit_dr_aipw_and_tlearner(
        X_std_fit, z_pil, y_pil, X_std_te, seed=59 + s_idx, fixed_propensity=0.5
    )

    score_ora = HistGradientBoostingRegressor(max_iter=160, max_depth=4, random_state=77 + s_idx).fit(
        X_ora_fit, (yb_fit - ya_fit).astype(float)
    ).predict(X_ora_te)

    strategies: Dict[str, np.ndarray] = {
        "admin_rule_2var": score_admin,
        "ml_risk_score": score_risk,
        "t_learner_cate": score_t,
        "dr_aipw_cate": score_dr,
        "pilot_regime_cate": score_pilot,
        "oracle_features_paired_learner": score_ora,
    }

    # Referenz-Kapazität H_cap = prospektives 10 %-Stundenäquivalent aus Training
    h_cap_10 = float(compute_prospective_hour_budget(h_fit, n_eligible_target=n_test, budget_frac=0.10)["target_hour_budget_h"])

    # Teil A: Exakte Auswertung auf jeder direkten Wirkungsdämpfungs-Stufe f_eff
    direct_by_f: Dict[str, Any] = {}
    # Hilfsstruktur für Teil B: prev_per_1k[b_key][pol][f_eff]
    prev_grid: Dict[str, Dict[str, Dict[float, float]]] = {}
    harm_grid: Dict[str, Dict[str, Dict[float, float]]] = {}
    load_ratio_100: Dict[str, Dict[str, float]] = {}

    for b_frac in BUDGET_FRACS:
        b_key = f"budget_{int(round(b_frac * 100))}pct"
        prev_grid[b_key] = {}
        harm_grid[b_key] = {}
        load_ratio_100[b_key] = {}
        for pol, sc in strategies.items():
            mask = _select_top_k(sc, b_frac)
            prev_grid[b_key][pol] = {}
            harm_grid[b_key][pol] = {}
            load_ratio_100[b_key][pol] = float(np.sum(h_te_by_f[1.00][mask])) / max(1.0, h_cap_10)
            for f_eff in EFFICACY_GRID:
                g_f = yb_te - ya_te_by_f[f_eff]
                prev_grid[b_key][pol][f_eff] = 1000.0 * float(np.sum(g_f[mask])) / float(n_test)
                harm_grid[b_key][pol][f_eff] = 1000.0 * float(np.sum(g_f[mask] < 0)) / float(n_test)

    for f_eff in EFFICACY_GRID:
        f_key = f"eff_{int(round(f_eff * 100)):03d}pct"
        g_all = yb_te - ya_te_by_f[f_eff]
        b_out: Dict[str, Any] = {
            "full_access_prevented_per_1000": round(1000.0 * float(np.mean(g_all)), 2),
            "full_access_harmed_per_1000": round(1000.0 * float(np.mean(g_all < 0)), 2),
        }
        for b_frac in BUDGET_FRACS:
            b_key = f"budget_{int(round(b_frac * 100))}pct"
            strats_b = {
                pol: {
                    "prevented_per_1000": round(prev_grid[b_key][pol][f_eff], 3),
                    "harmed_per_1000": round(harm_grid[b_key][pol][f_eff], 3),
                }
                for pol in strategies
            }
            strats_b["random_lottery"] = {
                "prevented_per_1000": round(b_frac * 1000.0 * float(np.mean(g_all)), 3),
                "harmed_per_1000": round(b_frac * 1000.0 * float(np.mean(g_all < 0)), 3),
            }
            deltas_b = {
                "dr_minus_admin": round(prev_grid[b_key]["dr_aipw_cate"][f_eff] - prev_grid[b_key]["admin_rule_2var"][f_eff], 3),
                "dr_minus_ml_risk": round(prev_grid[b_key]["dr_aipw_cate"][f_eff] - prev_grid[b_key]["ml_risk_score"][f_eff], 3),
                "pilot_minus_admin": round(prev_grid[b_key]["pilot_regime_cate"][f_eff] - prev_grid[b_key]["admin_rule_2var"][f_eff], 3),
            }
            b_out[b_key] = {"strategies": strats_b, "paired_deltas": deltas_b}
        direct_by_f[f_key] = b_out

    # Teil B: Endogene Auslastungs-Überfüllung je Strategie (H_pol / H_cap_10pct)
    endogenous_by_gamma: Dict[str, Any] = {}
    for gamma in GAMMA_LEVELS:
        g_key = f"gamma_{str(gamma).replace('.', '_')}"
        gb_out: Dict[str, Any] = {}
        for b_frac in BUDGET_FRACS:
            b_key = f"budget_{int(round(b_frac * 100))}pct"
            pol_out: Dict[str, Any] = {}
            for pol in strategies:
                u_pol = load_ratio_100[b_key][pol]
                f_pol = 1.0 / (1.0 + gamma * max(0.0, u_pol - 1.0))
                p_val = _interp_metric(f_pol, prev_grid[b_key][pol])
                h_val = _interp_metric(f_pol, harm_grid[b_key][pol])
                pol_out[pol] = {
                    "utilization_ratio_u": round(u_pol, 3),
                    "effective_efficacy_f": round(f_pol, 4),
                    "prevented_per_1000": round(p_val, 3),
                    "harmed_per_1000": round(h_val, 3),
                }
            gb_out[b_key] = {
                "strategies": pol_out,
                "paired_deltas": {
                    "dr_minus_admin": round(
                        pol_out["dr_aipw_cate"]["prevented_per_1000"] - pol_out["admin_rule_2var"]["prevented_per_1000"], 3
                    ),
                    "dr_minus_ml_risk": round(
                        pol_out["dr_aipw_cate"]["prevented_per_1000"] - pol_out["ml_risk_score"]["prevented_per_1000"], 3
                    ),
                    "pilot_minus_admin": round(
                        pol_out["pilot_regime_cate"]["prevented_per_1000"] - pol_out["admin_rule_2var"]["prevented_per_1000"], 3
                    ),
                },
            }
        endogenous_by_gamma[g_key] = gb_out

    return {
        "seed_idx": s_idx,
        "population_seed": pop_seed,
        "n_students": n_students,
        "n_test_active_t2": n_test,
        "elapsed_s": round(time.time() - t0, 2),
        "direct_efficacy_decay": direct_by_f,
        "endogenous_load_crowding": endogenous_by_gamma,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="AP 21.9: Capacity-Dependent Crowding & Policy Rank Stability")
    ap.add_argument("--n_seeds", type=int, default=20)
    ap.add_argument("--n_students", type=int, default=20000)
    ap.add_argument("--max_workers", type=int, default=5)
    ap.add_argument("--out_dir", type=str, default="outputs/capacity_crowding_v51")
    ap.add_argument("--require_clean_code", action="store_true")
    args = ap.parse_args()

    assert_clean_code_if_required(REPO_ROOT, bool(args.require_clean_code))
    t0_all = time.time()
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO_ROOT / out_dir
    per_seed_dir = out_dir / "per_seed"
    hb_path = out_dir / "logs" / "crowding_heartbeat.json"
    per_seed_dir.mkdir(parents=True, exist_ok=True)

    seeds = [BASE_SEED + r for r in range(int(args.n_seeds))]
    if any((s + 100) in set(seeds) for s in seeds):
        raise ValueError("Seed-Offset-+100-Kollision erkannt!")

    records: List[Dict[str, Any]] = []
    pending: List[Tuple[int, int, int]] = []
    for idx, ps in enumerate(seeds):
        pf = per_seed_dir / f"seed_{idx:02d}_{ps}.json"
        if pf.exists():
            records.append(json.loads(pf.read_text(encoding="utf-8")))
        else:
            pending.append((idx, ps, int(args.n_students)))

    def _write_hb(status: str, done_n: int, last_s: float = 0.0) -> None:
        _atomic_write_json(
            hb_path,
            {
                "status": status,
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "completed_seeds": done_n,
                "total_seeds": int(args.n_seeds),
                "progress_pct": round(100.0 * done_n / max(1, int(args.n_seeds)), 1),
                "last_seed_duration_s": round(last_s, 2),
            },
        )

    _write_hb("RUNNING", len(records))
    if pending:
        print(
            f"[AP 21.9] Starte Kapazitäts-/Überfüllungs-Stresstest ({len(pending)}/{args.n_seeds} Seeds, "
            f"N={args.n_students}, {args.max_workers} Worker) ...",
            flush=True,
        )
        with ProcessPoolExecutor(max_workers=int(args.max_workers)) as ex:
            futs = {ex.submit(_single_seed_worker, t): t for t in pending}
            for fut in as_completed(futs):
                rec = fut.result()
                pf = per_seed_dir / f"seed_{rec['seed_idx']:02d}_{rec['population_seed']}.json"
                _atomic_write_json(pf, rec)
                records.append(rec)
                _write_hb("RUNNING", len(records), float(rec["elapsed_s"]))
                print(
                    f"  [AP 21.9] Seed {rec['seed_idx'] + 1:02d}/{args.n_seeds} "
                    f"(seed={rec['population_seed']}) fertig in {rec['elapsed_s']}s",
                    flush=True,
                )

    records.sort(key=lambda r: int(r["seed_idx"]))

    # Aggregiere Teil A
    direct_agg: Dict[str, Any] = {}
    for f_eff in EFFICACY_GRID:
        f_key = f"eff_{int(round(f_eff * 100)):03d}pct"
        f_out: Dict[str, Any] = {
            "efficacy_factor": f_eff,
            "full_access_prevented_per_1000": _summarize(
                [r["direct_efficacy_decay"][f_key]["full_access_prevented_per_1000"] for r in records], 2
            ),
            "full_access_harmed_per_1000": _summarize(
                [r["direct_efficacy_decay"][f_key]["full_access_harmed_per_1000"] for r in records], 2
            ),
        }
        for b_frac in BUDGET_FRACS:
            b_key = f"budget_{int(round(b_frac * 100))}pct"
            sample_strats = list(records[0]["direct_efficacy_decay"][f_key][b_key]["strategies"].keys())
            f_out[b_key] = {
                "strategies": {
                    pol: {
                        "prevented_per_1000": _summarize(
                            [r["direct_efficacy_decay"][f_key][b_key]["strategies"][pol]["prevented_per_1000"] for r in records], 2
                        ),
                        "harmed_per_1000": _summarize(
                            [r["direct_efficacy_decay"][f_key][b_key]["strategies"][pol]["harmed_per_1000"] for r in records], 2
                        ),
                    }
                    for pol in sample_strats
                },
                "paired_deltas": {
                    dk: _summarize(
                        [r["direct_efficacy_decay"][f_key][b_key]["paired_deltas"][dk] for r in records], 2
                    )
                    for dk in ("dr_minus_admin", "dr_minus_ml_risk", "pilot_minus_admin")
                },
            }
        direct_agg[f_key] = f_out

    # Aggregiere Teil B
    endo_agg: Dict[str, Any] = {}
    for gamma in GAMMA_LEVELS:
        g_key = f"gamma_{str(gamma).replace('.', '_')}"
        g_out: Dict[str, Any] = {"gamma": gamma}
        for b_frac in BUDGET_FRACS:
            b_key = f"budget_{int(round(b_frac * 100))}pct"
            sample_pols = list(records[0]["endogenous_load_crowding"][g_key][b_key]["strategies"].keys())
            g_out[b_key] = {
                "strategies": {
                    pol: {
                        k: _summarize(
                            [r["endogenous_load_crowding"][g_key][b_key]["strategies"][pol][k] for r in records],
                            3 if "ratio" in k or "efficacy" in k else 2,
                        )
                        for k in ("utilization_ratio_u", "effective_efficacy_f", "prevented_per_1000", "harmed_per_1000")
                    }
                    for pol in sample_pols
                },
                "paired_deltas": {
                    dk: _summarize(
                        [r["endogenous_load_crowding"][g_key][b_key]["paired_deltas"][dk] for r in records], 2
                    )
                    for dk in ("dr_minus_admin", "dr_minus_ml_risk", "pilot_minus_admin")
                },
            }
        endo_agg[g_key] = g_out

    payload: Dict[str, Any] = {
        "schema_version": "1.0",
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "package_version": read_package_version(REPO_ROOT),
        "endpoint": "y_noncompletion_h16",
        "n_seeds": int(args.n_seeds),
        "n_students_per_seed": int(args.n_students),
        "base_seed": BASE_SEED,
        "efficacy_grid": list(EFFICACY_GRID),
        "budget_fracs": list(BUDGET_FRACS),
        "gamma_levels": list(GAMMA_LEVELS),
        "crowding_after_fachsem": 2,
        "reference_capacity_definition": "10 %-Kopfzahl-Stundenäquivalent der Trainingskohorte (prospektiv)",
        "direct_efficacy_decay": direct_agg,
        "endogenous_load_crowding": endo_agg,
        "elapsed_seconds": round(time.time() - t0_all, 2),
    }

    out_json = out_dir / "metrics" / "capacity_crowding_summary.json"
    _atomic_write_json(out_json, payload)
    write_run_manifest(
        out_dir,
        run_id="ap21_9_capacity_crowding_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=BASE_SEED,
        split_seed=42,
        n_students=int(args.n_students),
        data_dir="in_memory_dgp_v51_optin_crowding",
        project_root=REPO_ROOT,
        require_clean_code=bool(args.require_clean_code),
        extra={"n_seeds": int(args.n_seeds), "efficacy_grid": list(EFFICACY_GRID), "gamma_levels": list(GAMMA_LEVELS)},
    )
    _write_hb("COMPLETED", len(records))
    print(f"[AP 21.9 DONE] Gespeichert: {out_json} ({payload['elapsed_seconds']}s)", flush=True)


if __name__ == "__main__":
    main()
