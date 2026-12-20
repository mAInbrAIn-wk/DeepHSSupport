"""
AP 20.13 — Parametrische diskrete 16-Semester-g-Formula (Robins, 1986)
======================================================================
Schätzt den **exakt identischen 16-Semester-Regime-Estimand** (`Welt A` freiwilliger Zugang
vs. `Welt B` kein Support sowie kanal-spezifische Knockouts `Welt C/D/E`) ausschließlich
aus den Beobachtungsdaten einer einzigen Welt (`data_v51_grid/S01_baseline/universe_A`,
`N = 50.000`, `exact_estimand_match_to_gt = True`) in zwei Feature-Stufen:
  1. `standard`: ausschließlich beobachtbare Eingangs- & Semester-Verlaufsmerkmale
  2. `oracle`:   inklusive latenter Zustandsfortschreibung (`motivation`, `soziale_integration`,
                 `erwartete_note`, `overload`)

Methodischer Aufbau (Hernán & Robins, *What If*, Kap. 21):
  - **Natürliche-Verlaufs-Prüfung (Natural Course Validation):** Rollout über `t = 1..16`
    mit geschätzten freiwilligen Propensities `P(A_{k,t} | L_{t-1}, t)` gegen beobachtete
    `Welt A`-Nicht-Abschlussquote (`27,83 %`).
  - **Regime-Interventionen:**
    * `no_support` (`do(A_{fach,t} = A_{uebf,t} = A_{psych,t} = 0)` für alle `t = 1..16`) -> direkt gegen `Welt B` (`35,62 %`, `ARR = +7,78 pp`, `RR = 0,7815`)
    * `knockout_fachlich` (`do(A_{fach,t} = 0)`) -> direkt gegen `Welt C` (`RR = 0,9113`)
    * `knockout_ueberfachlich` (`do(A_{uebf,t} = 0)`) -> direkt gegen `Welt D` (`RR = 0,9199`)
    * `knockout_psychosozial` (`do(A_{psych,t} = 0)`) -> direkt gegen `Welt E` (`RR = 0,9379`)
  - **Unsicherheitsquantifizierung:** Studierenden-Cluster-Bootstrap (`B = 12` Replikate) für
    `95 %-KI` und expliziter Bias-Abgleich gegenüber der exakten Simulator-Ground-Truth.

Ausgabe:
  - outputs/parametric_gformula_v51/metrics/parametric_gformula_summary.json
  - outputs/parametric_gformula_v51/run_manifest.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from deepsupport.data_engine.config import CONFIG
from deepsupport.data_engine.feature_builder import build_semester_panel_df
from deepsupport.evaluation.table_renderer import read_package_version, write_run_manifest


S01_DATA_A = REPO_ROOT / "data_v51_grid" / "S01_baseline" / "universe_A"
GT_JSON = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "causal_ground_truth_benchmark.json"
OUT_DIR = REPO_ROOT / "outputs" / "parametric_gformula_v51"

STATIC_BASE_COLS = [
    "hzb_note",
    "hzb_typ_ord",
    "migrationshintergrund",
    "erstakademiker",
    "erwerbstaetigkeit_std",
    "stg_Informatik",
    "stg_BWL",
    "stg_Maschinenbau",
    "stg_Psychologie",
    "stg_Soziale_Arbeit",
]
STATIC_ORA_EXTRA = ["hidden_zeit_puffer"]

DYNAMIC_STD_COLS = [
    "fachsemester",
    "cum_cp_vorher",
    "cum_fails_vorher",
    "cp_rueckstand",
    "gpa_cum_vorher",
    "fails_prev",
    "delta_cp_prev",
    "gpa_prev",
]
DYNAMIC_ORA_COLS = [
    "hidden_motivation_prev",
    "hidden_soziale_integration_prev",
    "hidden_erwartete_note_prev",
    "hidden_overload_prev",
]
TREAT_COLS = ["a_fach", "a_uebf", "a_psych"]


def _prepare_panel() -> Tuple[pd.DataFrame, pd.DataFrame]:
    panel, _, _, _ = build_semester_panel_df(S01_DATA_A, mode="oracle", temporal="prev")
    df = panel.copy()
    df["a_fach"] = (df["fach_supp_active"].to_numpy(dtype=float) > 0).astype(np.float64)
    df["a_uebf"] = (df["uebf_supp_active"].to_numpy(dtype=float) > 0).astype(np.float64)
    df["a_psych"] = (df["psych_supp_active"].to_numpy(dtype=float) > 0).astype(np.float64)
    df["y_drop_t"] = df["event"].to_numpy(dtype=np.int64)
    df["y_grad_t"] = ((df["fachsemester"] == df["studiendauer_semester"]) & (df["is_grad"] == 1)).astype(np.int64)

    # Ziel-Zustände am Ende von Semester t (= L_t, also Eingabe für t+1)
    df["next_cp_earned"] = df["cp_earned"].fillna(0.0).astype(np.float64)
    df["next_is_fail"] = df["is_fail"].fillna(0.0).astype(np.float64)
    df["next_note"] = df["note_clean"].fillna(3.0).astype(np.float64)
    df["next_mot"] = df["hidden_motivation"].fillna(df["hidden_motivation_prev"]).astype(np.float64)
    df["next_si"] = df["hidden_soziale_integration"].fillna(df["hidden_soziale_integration_prev"]).astype(np.float64)
    df["next_enote"] = df["hidden_erwartete_note"].fillna(df["hidden_erwartete_note_prev"]).astype(np.float64)
    df["next_overload"] = df["hidden_overload"].fillna(0.0).astype(np.float64)

    # Soll-CP je Studiengang für deterministische CP-Rückstandsfortschreibung (30 CP/Sem. Standard)
    df["cp_soll_per_sem"] = np.where(
        (df["fachsemester"] > 1) & (df["cp_rueckstand"] > 0),
        (df["cp_rueckstand"] + df["cum_cp_vorher"]) / np.maximum(1.0, df["fachsemester"] - 1.0),
        30.0,
    )
    soll_by_stg = df.loc[df["fachsemester"] == 2].groupby("stg_name")["cp_soll_per_sem"].median().to_dict()
    df["cp_soll_sem"] = df["stg_name"].map(soll_by_stg).fillna(30.0).astype(np.float64)

    base_l0 = df.loc[df["fachsemester"] == 1].sort_values("studierenden_id").reset_index(drop=True)
    return df, base_l0


def _fit_and_simulate_gformula(
    df_fit: pd.DataFrame,
    base_l0: pd.DataFrame,
    *,
    mode: str,
    seed: int,
    max_sem: int = 16,
    mc_sub_n: Optional[int] = None,
) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    is_ora = (mode == "oracle")
    static_cols = STATIC_BASE_COLS + (STATIC_ORA_EXTRA if is_ora else [])
    dyn_cols = DYNAMIC_STD_COLS + (DYNAMIC_ORA_COLS if is_ora else [])
    state_cols = static_cols + dyn_cols
    outcome_cols = state_cols + TREAT_COLS

    # 1. Freiwillige Propensity-Modelle P(A_{k,t} = 1 | L_{t-1}, t)
    X_state = df_fit[state_cols].fillna(0.0).to_numpy(dtype=np.float64)
    prop_models: Dict[str, HistGradientBoostingClassifier] = {}
    for k_i, a_col in enumerate(TREAT_COLS):
        clf = HistGradientBoostingClassifier(
            max_iter=110, max_depth=5, learning_rate=0.07, min_samples_leaf=40, random_state=seed + 10 + k_i
        )
        clf.fit(X_state, df_fit[a_col].to_numpy(dtype=int))
        prop_models[a_col] = clf

    # 2. Diskrete Competing-Risk-Hazardmodelle P(drop_t | L_{t-1}, A_t) & P(grad_t | L_{t-1}, A_t, drop_t=0)
    X_out = df_fit[outcome_cols].fillna(0.0).to_numpy(dtype=np.float64)
    y_drop = df_fit["y_drop_t"].to_numpy(dtype=int)
    y_grad = df_fit["y_grad_t"].to_numpy(dtype=int)

    drop_model = HistGradientBoostingClassifier(
        max_iter=140, max_depth=5, learning_rate=0.06, min_samples_leaf=40, random_state=seed + 20
    )
    drop_model.fit(X_out, y_drop)

    grad_elig = (y_drop == 0) & (df_fit["fachsemester"].to_numpy() >= 5) & (df_fit["cum_cp_vorher"].to_numpy() >= 110.0)
    grad_model = HistGradientBoostingClassifier(
        max_iter=120, max_depth=5, learning_rate=0.06, min_samples_leaf=30, random_state=seed + 21
    )
    grad_model.fit(X_out[grad_elig], y_grad[grad_elig])

    # 3. Zustandsübergangsmodelle (L_{t-1}, A_t) -> L_t (Mittelwert + empirische Residuenstreuung)
    alive_next = (y_drop == 0) & (y_grad == 0)
    X_tr = X_out[alive_next]
    trans_targets = [
        ("next_cp_earned", 0.0, 45.0),
        ("next_is_fail", 0.0, 8.0),
        ("next_note", 1.0, 5.0),
    ]
    if is_ora:
        trans_targets += [
            ("next_mot", 0.0, 1.0),
            ("next_si", 0.0, 1.0),
            ("next_enote", 1.0, 5.0),
            ("next_overload", 0.0, 1.0),
        ]

    trans_models: Dict[str, Tuple[HistGradientBoostingRegressor, float, float, float]] = {}
    for ti, (t_col, lo_clip, hi_clip) in enumerate(trans_targets):
        y_t = df_fit.loc[alive_next, t_col].to_numpy(dtype=np.float64)
        reg = HistGradientBoostingRegressor(
            max_iter=100, max_depth=5, learning_rate=0.07, min_samples_leaf=40, random_state=seed + 30 + ti
        )
        reg.fit(X_tr, y_t)
        resid = y_t - reg.predict(X_tr)
        resid_sd = float(np.std(resid))
        trans_models[t_col] = (reg, resid_sd, lo_clip, hi_clip)

    # 4. Monte-Carlo-Rollout über t = 1..16 für 5 Regimes aus identischer Ausgangskohorte L_0
    if mc_sub_n is not None and mc_sub_n < len(base_l0):
        idx_sub = rng.choice(len(base_l0), size=mc_sub_n, replace=False)
        l0 = base_l0.iloc[idx_sub].reset_index(drop=True)
    else:
        l0 = base_l0.reset_index(drop=True)
    n_sim = len(l0)
    static_arr = l0[static_cols].fillna(0.0).to_numpy(dtype=np.float64)
    cp_soll_vec = l0["cp_soll_sem"].to_numpy(dtype=np.float64)

    # Gemeinsame Zufallszahlen (CRN) über die 5 Regimes für minimale Monte-Carlo-Varianz!
    u_treat_all = rng.random((max_sem, n_sim, 3))
    u_drop_all = rng.random((max_sem, n_sim))
    u_grad_all = rng.random((max_sem, n_sim))
    z_trans_all = rng.standard_normal((max_sem, n_sim, len(trans_targets)))

    regimes = {
        "natural_course_A": None,            # alle 3 Kanäle freiwillig
        "no_support_B": (0, 1, 2),           # alle 3 Kanäle auf 0 gesetzt
        "knockout_fachlich_C": (0,),         # nur fachlich auf 0
        "knockout_ueberfachlich_D": (1,),    # nur überfachlich auf 0
        "knockout_psychosozial_E": (2,),     # nur psychosozial auf 0
    }

    regime_rates: Dict[str, Dict[str, float]] = {}
    for r_name, blocked_channels in regimes.items():
        active = np.ones(n_sim, dtype=bool)
        graduated = np.zeros(n_sim, dtype=bool)
        dropped = np.zeros(n_sim, dtype=bool)

        cum_cp = np.zeros(n_sim, dtype=np.float64)
        cum_fails = np.zeros(n_sim, dtype=np.float64)
        gpa_sum = np.zeros(n_sim, dtype=np.float64)
        gpa_cnt = np.zeros(n_sim, dtype=np.float64)
        fails_prev = np.zeros(n_sim, dtype=np.float64)
        delta_cp_prev = np.zeros(n_sim, dtype=np.float64)
        gpa_prev = np.full(n_sim, 3.0, dtype=np.float64)

        if is_ora:
            mot_prev = l0["hidden_motivation_prev"].to_numpy(dtype=np.float64).copy()
            si_prev = l0["hidden_soziale_integration_prev"].to_numpy(dtype=np.float64).copy()
            enote_prev = l0["hidden_erwartete_note_prev"].to_numpy(dtype=np.float64).copy()
            ovl_prev = l0["hidden_overload_prev"].to_numpy(dtype=np.float64).copy()

        for t in range(1, max_sem + 1):
            idx = np.flatnonzero(active)
            if len(idx) == 0:
                break

            gpa_cum_v = np.where(gpa_cnt[idx] > 0, gpa_sum[idx] / np.maximum(1.0, gpa_cnt[idx]), 3.0)
            cp_rueck = np.maximum(0.0, (t - 1.0) * cp_soll_vec[idx] - cum_cp[idx])
            dyn_list = [
                np.full(len(idx), float(t)),
                cum_cp[idx],
                cum_fails[idx],
                cp_rueck,
                gpa_cum_v,
                fails_prev[idx],
                delta_cp_prev[idx],
                gpa_prev[idx],
            ]
            if is_ora:
                dyn_list += [mot_prev[idx], si_prev[idx], enote_prev[idx], ovl_prev[idx]]

            X_st_t = np.column_stack([static_arr[idx]] + dyn_list)

            # Treatment A_t ziehen (oder auf 0 intervenieren)
            A_t = np.zeros((len(idx), 3), dtype=np.float64)
            for k_i, a_col in enumerate(TREAT_COLS):
                if blocked_channels is not None and k_i in blocked_channels:
                    A_t[:, k_i] = 0.0
                else:
                    p_a = prop_models[a_col].predict_proba(X_st_t)[:, 1]
                    A_t[:, k_i] = (u_treat_all[t - 1, idx, k_i] < p_a).astype(np.float64)

            X_out_t = np.column_stack([X_st_t, A_t])
            p_drop = drop_model.predict_proba(X_out_t)[:, 1]
            ev_drop = u_drop_all[t - 1, idx] < p_drop

            ev_grad = np.zeros(len(idx), dtype=bool)
            if t >= 5:
                elig_g = (~ev_drop) & (cum_cp[idx] >= 110.0)
                if np.any(elig_g):
                    p_g = grad_model.predict_proba(X_out_t[elig_g])[:, 1]
                    ev_grad[elig_g] = u_grad_all[t - 1, idx[elig_g]] < p_g

            dropped[idx[ev_drop]] = True
            graduated[idx[ev_grad]] = True
            still_mask = (~ev_drop) & (~ev_grad)
            active[idx[ev_drop | ev_grad]] = False

            if t < max_sem and np.any(still_mask):
                s_idx = idx[still_mask]
                X_s = X_out_t[still_mask]
                preds: Dict[str, np.ndarray] = {}
                for ti, (t_col, _, _) in enumerate(trans_targets):
                    reg, r_sd, lo_c, hi_c = trans_models[t_col]
                    val = reg.predict(X_s) + z_trans_all[t - 1, s_idx, ti] * r_sd
                    preds[t_col] = np.clip(val, lo_c, hi_c)

                cp_new = np.round(preds["next_cp_earned"] / 3.0) * 3.0
                fail_new = np.round(preds["next_is_fail"])
                note_new = preds["next_note"]

                cum_cp[s_idx] += cp_new
                cum_fails[s_idx] += fail_new
                gpa_sum[s_idx] += note_new
                gpa_cnt[s_idx] += 1.0
                delta_cp_prev[s_idx] = cp_new
                fails_prev[s_idx] = fail_new
                gpa_prev[s_idx] = note_new

                if is_ora:
                    mot_prev[s_idx] = preds["next_mot"]
                    si_prev[s_idx] = preds["next_si"]
                    enote_prev[s_idx] = preds["next_enote"]
                    ovl_prev[s_idx] = preds["next_overload"]

        noncomp_rate = float(np.mean(~graduated))
        obs_drop_rate = float(np.mean(dropped))
        active_h16_rate = float(np.mean(active))
        regime_rates[r_name] = {
            "noncompletion_rate": noncomp_rate,
            "observed_dropout_rate": obs_drop_rate,
            "graduation_rate": float(np.mean(graduated)),
            "active_at_h16_rate": active_h16_rate,
        }

    ra = regime_rates["natural_course_A"]["noncompletion_rate"]
    rb = regime_rates["no_support_B"]["noncompletion_rate"]
    rc = regime_rates["knockout_fachlich_C"]["noncompletion_rate"]
    rd = regime_rates["knockout_ueberfachlich_D"]["noncompletion_rate"]
    re_ = regime_rates["knockout_psychosozial_E"]["noncompletion_rate"]

    return {
        "regime_rates": regime_rates,
        "total_A_vs_B_arr_pp": (rb - ra) * 100.0,
        "total_A_vs_B_rr": ra / max(1e-9, rb),
        "knockout_rr": {
            "fachlich": ra / max(1e-9, rc),
            "ueberfachlich": ra / max(1e-9, rd),
            "psychosozial": ra / max(1e-9, re_),
        },
        "knockout_arr_pp": {
            "fachlich": (rc - ra) * 100.0,
            "ueberfachlich": (rd - ra) * 100.0,
            "psychosozial": (re_ - ra) * 100.0,
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="AP 20.13: Parametric Discrete 16-Semester g-Formula")
    ap.add_argument("--n_boot", type=int, default=12)
    args = ap.parse_args()

    t0 = time.perf_counter()
    gt = json.loads(GT_JSON.read_text(encoding="utf-8"))["simulator_ground_truth"]
    nc_gt = gt.get("noncompletion_rates_h16") or gt["_deprecated_compat_aliases"]["dropout_rates"]
    gt_a_pct = float(nc_gt["A"]) * 100.0
    gt_b_pct = float(nc_gt["B"]) * 100.0
    gt_arr_pp = float(gt["knockout_arr_pp"]["total_A_vs_B"])
    gt_rr_tot = float(gt["knockout_rr"]["total_A_vs_B"])
    gt_rr_ch = {k: float(gt["knockout_rr"][k]) for k in ("fachlich", "ueberfachlich", "psychosozial")}

    print("[AP 20.13] Lade Beobachtungspanel (nur Welt A, N = 50.000) ...", flush=True)
    df, base_l0 = _prepare_panel()
    unique_ids = base_l0["studierenden_id"].to_numpy()
    id_groups = {sid: grp_idx for sid, grp_idx in df.groupby("studierenden_id").indices.items()}

    modes_out: Dict[str, Any] = {}
    for mode in ("standard", "oracle"):
        tm = time.perf_counter()
        print(f"[AP 20.13] Fitte parametrische 16-Sem.-g-Formula ({mode}) ...", flush=True)
        pt = _fit_and_simulate_gformula(df, base_l0, mode=mode, seed=2013 if mode == "standard" else 3013)

        # Studierenden-Cluster-Bootstrap für 95%-KI (schneller mit N_boot_sim = 20.000 aus resampelter Kohorte)
        boot_arr: List[float] = []
        boot_rr: List[float] = []
        boot_ch_rr: Dict[str, List[float]] = {k: [] for k in ("fachlich", "ueberfachlich", "psychosozial")}
        rng_b = np.random.default_rng(7013 if mode == "standard" else 8013)
        for bi in range(args.n_boot):
            sampled_ids = rng_b.choice(unique_ids, size=20000, replace=True)
            row_idx = np.concatenate([id_groups[sid] for sid in sampled_ids])
            df_b = df.iloc[row_idx]
            l0_pos = np.searchsorted(unique_ids, sampled_ids)
            l0_b = base_l0.iloc[l0_pos].reset_index(drop=True)
            res_b = _fit_and_simulate_gformula(df_b, l0_b, mode=mode, seed=9000 + bi * 17 + (0 if mode == "standard" else 500))
            boot_arr.append(float(res_b["total_A_vs_B_arr_pp"]))
            boot_rr.append(float(res_b["total_A_vs_B_rr"]))
            for ch in boot_ch_rr:
                boot_ch_rr[ch].append(float(res_b["knockout_rr"][ch]))

        def _ci(vals: List[float], dec: int = 4) -> List[float]:
            a = np.asarray(vals, dtype=float)
            sd = float(a.std(ddof=1)) if len(a) > 1 else 0.0
            return [round(float(a.mean()) - 1.96 * sd, dec), round(float(a.mean()) + 1.96 * sd, dec)]

        nc_a = pt["regime_rates"]["natural_course_A"]["noncompletion_rate"] * 100.0
        nc_b = pt["regime_rates"]["no_support_B"]["noncompletion_rate"] * 100.0
        est_arr = float(pt["total_A_vs_B_arr_pp"])
        est_rr = float(pt["total_A_vs_B_rr"])
        rr_ci = _ci(boot_rr, 4)
        arr_ci = _ci(boot_arr, 2)

        modes_out[mode] = {
            "exact_estimand_match_to_gt": True,
            "natural_course_validation": {
                "estimated_world_A_noncomp_pct": round(nc_a, 2),
                "observed_world_A_noncomp_pct": round(gt_a_pct, 2),
                "natural_course_error_pp": round(nc_a - gt_a_pct, 2),
            },
            "counterfactual_no_support_B": {
                "estimated_world_B_noncomp_pct": round(nc_b, 2),
                "true_world_B_noncomp_pct": round(gt_b_pct, 2),
                "error_pp": round(nc_b - gt_b_pct, 2),
            },
            "total_regime_A_vs_B": {
                "estimated_arr_pp": round(est_arr, 2),
                "ci95_arr_pp": arr_ci,
                "true_arr_pp": round(gt_arr_pp, 2),
                "bias_arr_pp": round(est_arr - gt_arr_pp, 2),
                "estimated_rr": round(est_rr, 4),
                "ci95_rr": rr_ci,
                "true_rr": round(gt_rr_tot, 4),
                "bias_rr": round(est_rr - gt_rr_tot, 4),
                "ci95_covers_true_rr": bool(rr_ci[0] <= gt_rr_tot <= rr_ci[1]),
            },
            "channel_knockouts_16sem": {
                ch: {
                    "estimated_rr": round(float(pt["knockout_rr"][ch]), 4),
                    "ci95_rr": _ci(boot_ch_rr[ch], 4),
                    "true_rr": round(gt_rr_ch[ch], 4),
                    "bias_rr": round(float(pt["knockout_rr"][ch]) - gt_rr_ch[ch], 4),
                    "estimated_arr_pp": round(float(pt["knockout_arr_pp"][ch]), 2),
                }
                for ch in ("fachlich", "ueberfachlich", "psychosozial")
            },
            "n_bootstrap_replicates": args.n_boot,
            "fit_and_bootstrap_s": round(time.perf_counter() - tm, 2),
        }
        print(
            f"  [AP 20.13 {mode}] Natural A={nc_a:.2f}% (obs {gt_a_pct:.2f}%) | "
            f"No-Support B={nc_b:.2f}% (true {gt_b_pct:.2f}%) | "
            f"RR={est_rr:.4f} CI={rr_ci} (true {gt_rr_tot:.4f}) | ARR={est_arr:+.2f}pp (true +{gt_arr_pp:.2f}pp)",
            flush=True,
        )

    payload: Dict[str, Any] = {
        "schema_version": "1.0",
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "package_version": read_package_version(REPO_ROOT),
        "endpoint": "y_noncompletion_h16",
        "estimand": "16-Semester-Regime-Kontrast: freiwilliger Zugang (Welt A) vs. kein Support (do(A_t=0), Welt B) auf identischer Vollkohorte (N = 50.000)",
        "exact_estimand_match_to_gt": True,
        "ground_truth_reference": {
            "world_A_noncomp_pct": round(gt_a_pct, 2),
            "world_B_noncomp_pct": round(gt_b_pct, 2),
            "total_arr_pp": round(gt_arr_pp, 2),
            "total_rr": round(gt_rr_tot, 4),
            "knockout_rr": {k: round(v, 4) for k, v in gt_rr_ch.items()},
        },
        "modes": modes_out,
        "runtime_seconds": round(time.perf_counter() - t0, 2),
    }

    metrics_dir = OUT_DIR / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    out_json = metrics_dir / "parametric_gformula_summary.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    write_run_manifest(
        OUT_DIR,
        run_id="parametric_gformula_ap20_13_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=99999,
        split_seed=42,
        n_students=50000,
        data_dir=S01_DATA_A,
        project_root=REPO_ROOT,
        extra={"n_boot": args.n_boot, "summary_json": str(out_json.relative_to(REPO_ROOT)).replace("\\", "/")},
    )
    print(f"[OK] Parametrische 16-Sem.-g-Formula gespeichert: {out_json} ({payload['runtime_seconds']}s)", flush=True)


if __name__ == "__main__":
    main()
