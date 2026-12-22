"""
AP 22.6 — Off-Policy Evaluation (OPE) ohne Parallelwelten (`R = 20` Seeds, DGP V5.1)
====================================================================================
Prüft die zentrale Praxisfrage aus Review #14:
*In einer realen Hochschule stehen keine synchronisierten Parallelwelten (`Welt A` & `Welt B_t2`)
zur Verfügung — für jede Person beobachtet man nur EINEN Ausgang. Wie genau schätzen reale
Off-Policy-Evaluatoren (`IPW`, `SNIPS / Hájek`, `Direct Method`, `Doubly-Robust OPE`) den
wahren Politikwert (verhinderte Nicht-Abschlüsse pro `1.000` Berechtigte) und die Rangfolge
der Vergabestrategien (`admin_rule_2var`, `ml_risk_score`, `t_learner_cate`, `dr_aipw_cate`,
`pilot_regime_cate`)?*

Zwei realistische Datenerhebungs-Regime auf denselben `R = 20` unabhängigen Kohorten
(`N = 20.000`, Seeds `94000..94019`, 50/50-Evaluation auf der Testkohorte ohne Parallelwelten):

  1. **Beobachtungs-OPE (aus konfundierter `Welt A` ohne Zufallspilot):**
     Verwendet ausschließlich den real beobachtbaren Semester-3-Teilnahmeindikator `A_s3`
     und eine cross-gefittete Propensity `e_hat(X_<=2)` aus den 18 beobachtbaren Merkmalen.
     Prüft, ob Selbstselektion + 1-Sem.-vs.-14-Sem.-Mismatch selbst die *Evaluierung*
     (nicht nur das Training!) verzerrt.
  2. **Randomisierter `50/50`-Pilot-OPE (realistisch durchführbarer Mehrsemester-Pilot):**
     Jede berechtigte Person im Evaluations-Pilot wird per fairem Münzwurf `Z_i ~ Bernoulli(0.5)`
     entweder dem Weiterführungs-Arm (`Welt A`) oder der Kontrollgruppe (`Welt B_t2`) zugewiesen;
     beobachtet wird ausschließlich `Y_obs = Z_i * Y(A) + (1 - Z_i) * Y(B_t2)`.
     Bewertet:
       - Bias & RMSE gegenüber der exakten kontrafaktischen Wahrheit (pro `1.000` Berechtigte)
       - Empirische `95 %-KI`-Überdeckung des wahren Politikwerts (`pilot_ipw` vs. `pilot_dr`)
       - Varianzreduktion von `pilot_dr` (cross-fitted Outcome-Modell) gegenüber `pilot_ipw`
       - Trefferquote bei der Sieger-Erkennung (`DR-AIPW` vs. `2-Var.-Regel` bei `10 %` & `20 %`)

Ausführung:
    $env:PYTHONPATH = "src"
    C:\\GitHub_public\\.venv\\Scripts\\python.exe scripts/bench_off_policy_evaluation.py --n_seeds 20 --max_workers 5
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
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import KFold

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.alignment import assert_aligned_student_ids
from deepsupport.evaluation.causal_ground_truth_benchmark import _fit_crossfit_dr_aipw_and_tlearner
from deepsupport.evaluation.student_time_scarcity_benchmark import _simulate_world_student_table
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    read_package_version,
    write_run_manifest,
)


BASE_SEED = 94000
BUDGET_FRACS: Tuple[float, ...] = (0.10, 0.20)
STD_FCOLS: Tuple[str, ...] = (
    "hzb_note", "hzb_typ_ord",
    "stg_Informatik", "stg_BWL", "stg_Maschinenbau", "stg_Psychologie", "stg_Soziale_Arbeit",
    "cp_s1s2", "cp_rueckstand_s1s2", "exams_attempted_s1s2", "fails_s1s2", "gpa_s1s2",
    "fach_supp_s1s2", "uebf_supp_s1s2", "migrationshintergrund", "erstakademiker",
    "erwerbstaetigkeit_std", "psych_supp_s1s2",
)


def _select_top_k(scores: np.ndarray, frac: float) -> np.ndarray:
    n = len(scores)
    k = max(1, int(round(frac * n)))
    order = np.argsort(-scores, kind="mergesort")
    m = np.zeros(n, dtype=float)
    m[order[:k]] = 1.0
    return m


def _crossfit_nuisance(
    X: np.ndarray,
    T: np.ndarray,
    Y: np.ndarray,
    *,
    fixed_e: Optional[float],
    seed: int,
    n_splits: int = 5,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Cross-gefittete Nuisance-Vorhersagen (e_hat, mu0_hat, mu1_hat) auf der Evaluationsstichprobe."""
    n = len(Y)
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=seed)
    e_hat = np.full(n, float(fixed_e), dtype=float) if fixed_e is not None else np.zeros(n, dtype=float)
    mu0_hat = np.zeros(n, dtype=float)
    mu1_hat = np.zeros(n, dtype=float)

    for fold_i, (tr, va) in enumerate(kf.split(X)):
        if fixed_e is None:
            clf_e = HistGradientBoostingClassifier(max_iter=100, max_depth=4, random_state=seed + fold_i)
            clf_e.fit(X[tr], T[tr])
            e_hat[va] = np.clip(clf_e.predict_proba(X[va])[:, 1], 0.05, 0.95)

        m0 = T[tr] == 0
        m1 = T[tr] == 1
        clf_0 = HistGradientBoostingClassifier(max_iter=100, max_depth=4, random_state=seed + 100 + fold_i)
        clf_0.fit(X[tr][m0], Y[tr][m0])
        mu0_hat[va] = clf_0.predict_proba(X[va])[:, 1]

        clf_1 = HistGradientBoostingClassifier(max_iter=100, max_depth=4, random_state=seed + 200 + fold_i)
        clf_1.fit(X[tr][m1], Y[tr][m1])
        mu1_hat[va] = clf_1.predict_proba(X[va])[:, 1]

    return e_hat, mu0_hat, mu1_hat


def _evaluate_ope_estimators(
    pi: np.ndarray,
    T: np.ndarray,
    Y: np.ndarray,
    e_hat: np.ndarray,
    mu0_hat: np.ndarray,
    mu1_hat: np.ndarray,
) -> Dict[str, Dict[str, float]]:
    """
    Schätzt den Politikwert V(pi) = 1000 * E[pi_i * (Y_i(0) - Y_i(1))]
    (verhinderte Nicht-Abschlüsse pro 1.000 Berechtigte gegenüber `kein Angebot`).
    Liefert Punktschätzer + asymptotischen SE (Einflussfunktion) für IPW, SNIPS, DM und DR-OPE.
    """
    n = float(len(Y))
    t = T.astype(float)
    y = Y.astype(float)
    w1 = t / e_hat
    w0 = (1.0 - t) / (1.0 - e_hat)

    # 1. Horvitz-Thompson IPW: psi_ipw = pi * (w0 * Y - w1 * Y)
    psi_ipw = 1000.0 * pi * (w0 * y - w1 * y)
    est_ipw = float(np.mean(psi_ipw))
    se_ipw = float(np.std(psi_ipw, ddof=1) / np.sqrt(n))

    # 2. SNIPS / Hájek-IPW (normalisiert innerhalb der ausgewählten Gruppe pi == 1)
    p_bar = float(np.mean(pi))
    sel = pi > 0.5
    sum_w0 = float(np.sum(w0[sel]))
    sum_w1 = float(np.sum(w1[sel]))
    y0_h = float(np.sum(w0[sel] * y[sel])) / max(sum_w0, 1e-12)
    y1_h = float(np.sum(w1[sel] * y[sel])) / max(sum_w1, 1e-12)
    est_snips = 1000.0 * p_bar * (y0_h - y1_h)
    # Linearisierte Einflussfunktion für SNIPS
    psi_snips = 1000.0 * pi * (
        (w0 / max(sum_w0 / n, 1e-12)) * p_bar * (y - y0_h)
        - (w1 / max(sum_w1 / n, 1e-12)) * p_bar * (y - y1_h)
    )
    se_snips = float(np.std(psi_snips, ddof=1) / np.sqrt(n))

    # 3. Direct Method (Plug-in)
    psi_dm = 1000.0 * pi * (mu0_hat - mu1_hat)
    est_dm = float(np.mean(psi_dm))
    se_dm = float(np.std(psi_dm, ddof=1) / np.sqrt(n))

    # 4. Doubly-Robust OPE (AIPW)
    psi_dr = 1000.0 * pi * (
        (mu0_hat - mu1_hat)
        + w0 * (y - mu0_hat)
        - w1 * (y - mu1_hat)
    )
    est_dr = float(np.mean(psi_dr))
    se_dr = float(np.std(psi_dr, ddof=1) / np.sqrt(n))

    return {
        "ipw": {"est": est_ipw, "se": se_ipw, "psi": psi_ipw},
        "snips": {"est": est_snips, "se": se_snips, "psi": psi_snips},
        "dm": {"est": est_dm, "se": se_dm, "psi": psi_dm},
        "dr_ope": {"est": est_dr, "se": se_dr, "psi": psi_dr},
    }


def _single_seed_worker(args: Tuple[int, int, int]) -> Dict[str, Any]:
    os.environ["OMP_NUM_THREADS"] = "1"
    s_idx, pop_seed, n_students = args

    cfg_base = copy.deepcopy(CONFIG)
    cfg_base["n_studierende"] = int(n_students)
    df_a = _simulate_world_student_table(cfg_base, pop_seed)
    df_b = _simulate_world_student_table(cfg_base, pop_seed, block_after_fachsem=2)
    assert_aligned_student_ids(df_a, df_b, "A", "B_t2")

    act = (df_a["alive_after_t0"].to_numpy() == 1) & (df_b["alive_after_t0"].to_numpy() == 1)
    sub_a = df_a.loc[act].reset_index(drop=True)
    sub_b = df_b.loc[act].reset_index(drop=True)

    # 60 % Training (Politiken lernen) / 40 % Evaluation (ausreichend Power für realistischen Pilot)
    rng = np.random.default_rng(4200 + s_idx)
    perm = rng.permutation(len(sub_a))
    n_fit = int(round(0.60 * len(sub_a)))
    fit_idx, ev_idx = perm[:n_fit], perm[n_fit:]

    X_fit = sub_a[list(STD_FCOLS)].to_numpy(dtype=float)[fit_idx]
    X_ev = sub_a[list(STD_FCOLS)].to_numpy(dtype=float)[ev_idx]

    ya_fit = sub_a["y_noncompletion_h16"].to_numpy(dtype=int)[fit_idx]
    yb_fit = sub_b["y_noncompletion_h16"].to_numpy(dtype=int)[fit_idx]
    a_s3_fit = sub_a["treat_s3_any"].to_numpy(dtype=int)[fit_idx]

    ya_ev = sub_a["y_noncompletion_h16"].to_numpy(dtype=int)[ev_idx]
    yb_ev = sub_b["y_noncompletion_h16"].to_numpy(dtype=int)[ev_idx]
    a_s3_ev = sub_a["treat_s3_any"].to_numpy(dtype=int)[ev_idx]

    # 1. Policies auf Training lernen (exakt wie im Benchmark)
    score_admin = sub_a["gpa_s1s2"].to_numpy(dtype=float)[ev_idx] + 0.5 * sub_a["fails_s1s2"].to_numpy(dtype=float)[ev_idx]
    score_risk = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42 + s_idx).fit(
        X_fit, ya_fit
    ).predict_proba(X_ev)[:, 1]
    score_t, score_dr = _fit_crossfit_dr_aipw_and_tlearner(X_fit, a_s3_fit, ya_fit, X_ev, seed=42 + s_idx)

    rng_tr_pil = np.random.default_rng(5100 + s_idx)
    z_tr_pil = rng_tr_pil.integers(0, 2, size=len(fit_idx))
    y_tr_pil = np.where(z_tr_pil == 1, ya_fit, yb_fit).astype(int)
    _, score_pilot = _fit_crossfit_dr_aipw_and_tlearner(
        X_fit, z_tr_pil, y_tr_pil, X_ev, seed=99 + s_idx, fixed_propensity=0.5
    )

    policies = {
        "admin_rule_2var": score_admin,
        "ml_risk_score": score_risk,
        "t_learner_cate": score_t,
        "dr_aipw_cate": score_dr,
        "pilot_regime_cate": score_pilot,
    }

    # 2. Evaluations-Regime vorbereiten (OHNE Parallelwelten für die Schätzer!)
    # (a) Beobachtungs-OPE: nur konfundierte Welt A mit 1-Semester-Teilnahme A_s3
    e_obs, mu0_obs, mu1_obs = _crossfit_nuisance(X_ev, a_s3_ev, ya_ev, fixed_e=None, seed=7000 + s_idx)

    # (b) Realistischer 50/50-Evaluations-Pilot: jede Person sieht genau EINEN Arm Z_i in {0, 1}
    rng_ev_pil = np.random.default_rng(8100 + s_idx)
    z_ev = rng_ev_pil.integers(0, 2, size=len(ev_idx))
    y_ev_pil = np.where(z_ev == 1, ya_ev, yb_ev).astype(int)
    e_pil, mu0_pil, mu1_pil = _crossfit_nuisance(X_ev, z_ev, y_ev_pil, fixed_e=0.5, seed=9000 + s_idx)

    out_seed: Dict[str, Any] = {
        "seed": int(pop_seed),
        "n_eval_eligible": int(len(ev_idx)),
        "budgets": {},
    }

    for b_frac in BUDGET_FRACS:
        bk = f"budget_{int(round(b_frac * 100))}pct"
        true_vals: Dict[str, float] = {}
        obs_res: Dict[str, Dict[str, Any]] = {}
        pil_res: Dict[str, Dict[str, Any]] = {}
        obs_psi_by_pol: Dict[str, Dict[str, np.ndarray]] = {}
        pil_psi_by_pol: Dict[str, Dict[str, np.ndarray]] = {}

        for pk, sc in policies.items():
            pi = _select_top_k(sc, b_frac)
            true_v = 1000.0 * float(np.mean(pi * (yb_ev - ya_ev)))
            true_vals[pk] = true_v

            o = _evaluate_ope_estimators(pi, a_s3_ev, ya_ev, e_obs, mu0_obs, mu1_obs)
            p = _evaluate_ope_estimators(pi, z_ev, y_ev_pil, e_pil, mu0_pil, mu1_pil)
            obs_psi_by_pol[pk] = {ek: o[ek]["psi"] for ek in o}
            pil_psi_by_pol[pk] = {ek: p[ek]["psi"] for ek in p}

            obs_res[pk] = {
                ek: {
                    "est": round(o[ek]["est"], 3),
                    "se": round(o[ek]["se"], 3),
                    "covered_95": bool(abs(o[ek]["est"] - true_v) <= 1.96 * o[ek]["se"]),
                }
                for ek in o
            }
            pil_res[pk] = {
                ek: {
                    "est": round(p[ek]["est"], 3),
                    "se": round(p[ek]["se"], 3),
                    "covered_95": bool(abs(p[ek]["est"] - true_v) <= 1.96 * p[ek]["se"]),
                }
                for ek in p
            }

        # Gepaarte Differenzen (DR-AIPW minus 2-Var.-Regel) via Einflussfunktions-Differenz
        true_delta_dr_adm = true_vals["dr_aipw_cate"] - true_vals["admin_rule_2var"]
        paired_obs: Dict[str, Any] = {}
        paired_pil: Dict[str, Any] = {}
        for ek in ("ipw", "snips", "dm", "dr_ope"):
            d_o = obs_psi_by_pol["dr_aipw_cate"][ek] - obs_psi_by_pol["admin_rule_2var"][ek]
            m_o = float(obs_res["dr_aipw_cate"][ek]["est"] - obs_res["admin_rule_2var"][ek]["est"])
            se_o = float(np.std(d_o, ddof=1) / np.sqrt(len(d_o)))
            paired_obs[ek] = {
                "est_delta": round(m_o, 3),
                "se_delta": round(se_o, 3),
                "covered_95": bool(abs(m_o - true_delta_dr_adm) <= 1.96 * se_o),
                "same_sign_as_truth": bool((m_o > 0) == (true_delta_dr_adm > 0)),
            }

            d_p = pil_psi_by_pol["dr_aipw_cate"][ek] - pil_psi_by_pol["admin_rule_2var"][ek]
            m_p = float(pil_res["dr_aipw_cate"][ek]["est"] - pil_res["admin_rule_2var"][ek]["est"])
            se_p = float(np.std(d_p, ddof=1) / np.sqrt(len(d_p)))
            paired_pil[ek] = {
                "est_delta": round(m_p, 3),
                "se_delta": round(se_p, 3),
                "covered_95": bool(abs(m_p - true_delta_dr_adm) <= 1.96 * se_p),
                "same_sign_as_truth": bool((m_p > 0) == (true_delta_dr_adm > 0)),
            }

        # Rang-Korrelation (Spearman über die 5 Policies)
        pol_order = list(policies.keys())
        t_vec = np.array([true_vals[k] for k in pol_order], dtype=float)
        true_winner = pol_order[int(np.argmax(t_vec))]

        def _rank_corr(res_dict: Dict[str, Dict[str, Any]], ek: str) -> Tuple[float, bool]:
            e_vec = np.array([res_dict[k][ek]["est"] for k in pol_order], dtype=float)
            rt = np.argsort(np.argsort(t_vec)).astype(float)
            re_ = np.argsort(np.argsort(e_vec)).astype(float)
            c = float(np.corrcoef(rt, re_)[0, 1]) if np.std(re_) > 0 else 0.0
            win_ok = pol_order[int(np.argmax(e_vec))] == true_winner
            return round(c, 4), bool(win_ok)

        ranking_obs = {}
        ranking_pil = {}
        for ek in ("ipw", "snips", "dm", "dr_ope"):
            ro, wo = _rank_corr(obs_res, ek)
            rp, wp = _rank_corr(pil_res, ek)
            ranking_obs[ek] = {"spearman_rho": ro, "top1_correct": wo}
            ranking_pil[ek] = {"spearman_rho": rp, "top1_correct": wp}

        out_seed["budgets"][bk] = {
            "true_values_per_1000": {k: round(v, 3) for k, v in true_vals.items()},
            "true_delta_dr_minus_admin": round(true_delta_dr_adm, 3),
            "observational_world_A_ope": obs_res,
            "pilot_50_50_ope": pil_res,
            "paired_dr_minus_admin_obs": paired_obs,
            "paired_dr_minus_admin_pilot": paired_pil,
            "ranking_obs": ranking_obs,
            "ranking_pilot": ranking_pil,
        }

    return out_seed


def _agg_stats(vals: Sequence[float], decimals: int = 2) -> Dict[str, Any]:
    arr = np.asarray(vals, dtype=float)
    n = len(arr)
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


def main() -> None:
    parser = argparse.ArgumentParser(description="AP 22.6 Off-Policy Evaluation Benchmark (R = 20)")
    parser.add_argument("--n_seeds", type=int, default=20)
    parser.add_argument("--n_students", type=int, default=20000)
    parser.add_argument("--max_workers", type=int, default=4)
    parser.add_argument("--out_dir", type=str, default="outputs/off_policy_evaluation_v51")
    parser.add_argument("--require_clean_code", action="store_true")
    args = parser.parse_args()

    assert_clean_code_if_required(REPO_ROOT, require_clean_code=bool(args.require_clean_code))
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO_ROOT / out_dir
    metrics_dir = out_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    tasks = [(i, BASE_SEED + i, int(args.n_students)) for i in range(int(args.n_seeds))]
    records: List[Dict[str, Any]] = []
    if int(args.max_workers) <= 1 or len(tasks) <= 1:
        for t in tasks:
            records.append(_single_seed_worker(t))
            print(f"[OPE] Seed {t[1]} fertig ({len(records)}/{len(tasks)}, {time.time() - t0:.1f}s)", flush=True)
    else:
        with ProcessPoolExecutor(max_workers=int(args.max_workers)) as ex:
            futs = {ex.submit(_single_seed_worker, t): t for t in tasks}
            for fut in as_completed(futs):
                rec = fut.result()
                records.append(rec)
                print(f"[OPE] Seed {rec['seed']} fertig ({len(records)}/{len(tasks)}, {time.time() - t0:.1f}s)", flush=True)

    records.sort(key=lambda r: r["seed"])

    policies = ("admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate", "pilot_regime_cate")
    estimators = ("ipw", "snips", "dm", "dr_ope")

    summary: Dict[str, Any] = {
        "schema_version": "1.0",
        "dgp_version": "5.1",
        "package_version": read_package_version(REPO_ROOT),
        "endpoint": "y_noncompletion_h16",
        "n_seeds": int(args.n_seeds),
        "n_students_per_seed": int(args.n_students),
        "base_seed": int(BASE_SEED),
        "eval_split_share": 0.40,
        "mean_n_eval_eligible": round(float(np.mean([r["n_eval_eligible"] for r in records])), 1),
        "regimes_description": {
            "observational_world_A_ope": "Beobachtungs-OPE aus konfundierter Welt A (1-Sem.-Teilnahme A_s3, geschätzte Propensity e_hat)",
            "pilot_50_50_ope": "Randomisierter 50/50-Mehrsemester-Evaluationspilot (Z ~ Bernoulli(0.5), bekannte Propensity 0.5, 1 beobachteter Ausgang pro Person)",
        },
        "budgets": {},
        "elapsed_seconds": round(time.time() - t0, 2),
    }

    for b_frac in BUDGET_FRACS:
        bk = f"budget_{int(round(b_frac * 100))}pct"
        b_out: Dict[str, Any] = {"policies": {}, "paired_dr_minus_admin": {}, "ranking": {}}
        for pk in policies:
            truths = [r["budgets"][bk]["true_values_per_1000"][pk] for r in records]
            p_entry: Dict[str, Any] = {"true_prevented_per_1000": _agg_stats(truths, 2)}
            for reg_k in ("observational_world_A_ope", "pilot_50_50_ope"):
                p_entry[reg_k] = {}
                for ek in estimators:
                    ests = [r["budgets"][bk][reg_k][pk][ek]["est"] for r in records]
                    ses = [r["budgets"][bk][reg_k][pk][ek]["se"] for r in records]
                    errs = [e - t for e, t in zip(ests, truths)]
                    covs = [1.0 if r["budgets"][bk][reg_k][pk][ek]["covered_95"] else 0.0 for r in records]
                    p_entry[reg_k][ek] = {
                        "mean_est": round(float(np.mean(ests)), 2),
                        "bias": round(float(np.mean(errs)), 2),
                        "bias_ci95": _agg_stats(errs, 2)["ci95_mean"],
                        "rmse": round(float(np.sqrt(np.mean(np.square(errs)))), 2),
                        "mean_se": round(float(np.mean(ses)), 2),
                        "emp_sd": round(float(np.std(ests, ddof=1)), 2) if len(ests) > 1 else 0.0,
                        "coverage_95_pct": round(100.0 * float(np.mean(covs)), 1),
                    }
                # Varianzreduktion von DR-OPE gegenüber IPW in Prozent (SE-Quadrat-Verhältnis)
                v_ipw = p_entry[reg_k]["ipw"]["mean_se"] ** 2
                v_dr = p_entry[reg_k]["dr_ope"]["mean_se"] ** 2
                p_entry[reg_k]["dr_variance_reduction_vs_ipw_pct"] = (
                    round(100.0 * (1.0 - v_dr / v_ipw), 1) if v_ipw > 1e-12 else 0.0
                )
            b_out["policies"][pk] = p_entry

        true_deltas = [r["budgets"][bk]["true_delta_dr_minus_admin"] for r in records]
        b_out["paired_dr_minus_admin"]["true_delta"] = _agg_stats(true_deltas, 2)
        for rk_lbl, rk_src in (("observational_world_A_ope", "paired_dr_minus_admin_obs"), ("pilot_50_50_ope", "paired_dr_minus_admin_pilot")):
            b_out["paired_dr_minus_admin"][rk_lbl] = {}
            for ek in estimators:
                ds = [r["budgets"][bk][rk_src][ek]["est_delta"] for r in records]
                errs = [d - td for d, td in zip(ds, true_deltas)]
                covs = [1.0 if r["budgets"][bk][rk_src][ek]["covered_95"] else 0.0 for r in records]
                signs = [1.0 if r["budgets"][bk][rk_src][ek]["same_sign_as_truth"] else 0.0 for r in records]
                b_out["paired_dr_minus_admin"][rk_lbl][ek] = {
                    "mean_est_delta": round(float(np.mean(ds)), 2),
                    "bias": round(float(np.mean(errs)), 2),
                    "rmse": round(float(np.sqrt(np.mean(np.square(errs)))), 2),
                    "coverage_95_pct": round(100.0 * float(np.mean(covs)), 1),
                    "sign_agreement_pct": round(100.0 * float(np.mean(signs)), 1),
                }

        for rk_lbl, rk_src in (("observational_world_A_ope", "ranking_obs"), ("pilot_50_50_ope", "ranking_pilot")):
            b_out["ranking"][rk_lbl] = {}
            for ek in estimators:
                rhos = [r["budgets"][bk][rk_src][ek]["spearman_rho"] for r in records]
                top1 = [1.0 if r["budgets"][bk][rk_src][ek]["top1_correct"] else 0.0 for r in records]
                b_out["ranking"][rk_lbl][ek] = {
                    "mean_spearman_rho": round(float(np.mean(rhos)), 3),
                    "top1_winner_accuracy_pct": round(100.0 * float(np.mean(top1)), 1),
                }

        summary["budgets"][bk] = b_out

    out_json = metrics_dir / "ope_benchmark_summary.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    write_run_manifest(
        out_dir,
        run_id="ap22_6_off_policy_evaluation_v51",
        dgp_version="5.1",
        config=CONFIG,
        population_seed=BASE_SEED,
        split_seed=4200,
        n_students=int(args.n_students),
        data_dir="in_memory_dgp_v51_ope_r20",
        project_root=REPO_ROOT,
        extra={"n_seeds": int(args.n_seeds), "budgets": list(BUDGET_FRACS)},
    )
    print(f"[OK] Off-Policy Evaluation abgeschlossen in {summary['elapsed_seconds']}s -> {out_json}")
    for bk in ("budget_10pct", "budget_20pct"):
        dr_b = summary["budgets"][bk]["policies"]["dr_aipw_cate"]
        rk_o = summary["budgets"][bk]["ranking"]["observational_world_A_ope"]["dr_ope"]
        rk_p = summary["budgets"][bk]["ranking"]["pilot_50_50_ope"]["dr_ope"]
        print(
            f"  {bk} DR-AIPW wahr={dr_b['true_prevented_per_1000']['mean']} | "
            f"Obs-DR={dr_b['observational_world_A_ope']['dr_ope']['mean_est']} (Cov {dr_b['observational_world_A_ope']['dr_ope']['coverage_95_pct']} %, rho={rk_o['mean_spearman_rho']}) | "
            f"Pilot-DR={dr_b['pilot_50_50_ope']['dr_ope']['mean_est']} (Cov {dr_b['pilot_50_50_ope']['dr_ope']['coverage_95_pct']} %, VarRed {dr_b['pilot_50_50_ope']['dr_variance_reduction_vs_ipw_pct']} %, rho={rk_p['mean_spearman_rho']})"
        )


if __name__ == "__main__":
    main()
