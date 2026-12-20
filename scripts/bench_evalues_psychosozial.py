"""
AP 20.11 — E-Value-Sensitivitätsanalyse (VanderWeele & Ding, 2017) für `psychosozial`
=====================================================================================
Berechnet:
  1. Beobachtungs-E-Values (Punktschätzer & nullnächste 95%-KI-Grenze) für alle drei
     Förderkanäle (`psychosozial`, `fachlich`, `ueberfachlich`) aus den veröffentlichten
     `S01_baseline_v51`- und `multiseed_v51`-Schätzungen (`DML`, `MSM`, `Cox`) sowie aus
     der scharfen Nullwelt `S00_placebo_null`.
  2. Direktvergleich mit der **wahren eingebauten Confounding-Stärke** im Simulator
     (`data_v51_grid/S01_baseline/universe_A`, `N = 50.000` Personen-Semester):
     Schätzt konditional auf allen beobachtbaren `standard`-Kovariaten X_std die
     tatsächlichen Risikoverhältnisse der unbeobachteten Zustandsvariablen
       - U_psych = 1[hidden_soziale_integration_prev < tau] -> RR_{U->A|X}, RR_{U->Y|X,A}
       - U_uebf  = 1[hidden_motivation_prev < tau]          -> RR_{U->A|X}, RR_{U->Y|X,A}
       - U_fach  = 1[hidden_erwartete_note_prev > tau]      -> RR_{U->A|X}, RR_{U->Y|X,A}
     sowie den Ding-&-VanderWeele-Bounding-Factor
       B = (RR_{U->A} * RR_{U->Y}) / (RR_{U->A} + RR_{U->Y} - 1).

Ausgabe:
  - outputs/evalues_psychosozial_v51/metrics/evalues_psychosozial_summary.json
  - outputs/evalues_psychosozial_v51/run_manifest.json
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import PoissonRegressor
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

from deepsupport.data_engine.config import CONFIG
from deepsupport.data_engine.feature_builder import build_semester_panel_df
from deepsupport.evaluation.table_renderer import read_package_version, write_run_manifest


OUT_DIR = PROJECT_ROOT / "outputs" / "evalues_psychosozial_v51"
S01_DATA_A = PROJECT_ROOT / "data_v51_grid" / "S01_baseline" / "universe_A"
MS_JSON = PROJECT_ROOT / "outputs" / "multiseed_v51" / "metrics" / "multiseed_ademp_summary.json"
S3_JSON = (
    PROJECT_ROOT
    / "outputs"
    / "overnight_v51_extensions"
    / "stage3_falsification_and_policy_stress"
    / "stage3_falsification_stress_summary.json"
)
S2_JSON = (
    PROJECT_ROOT
    / "outputs"
    / "overnight_v51_extensions"
    / "stage2_multiseed_dl_and_policy"
    / "stage2_multiseed_summary.json"
)


def compute_evalue(rr: float) -> float:
    """
    Exakter VanderWeele & Ding (2017) E-Value für ein Risikoverhältnis RR > 0.
    Für protektives RR < 1 wird RR* = 1 / RR verwendet; für RR >= 1 direkt RR* = RR.
    """
    if rr <= 0 or not math.isfinite(rr):
        raise ValueError(f"Ungültiges RR für E-Value: {rr}")
    rr_star = (1.0 / rr) if rr < 1.0 else float(rr)
    return float(rr_star + math.sqrt(rr_star * max(0.0, rr_star - 1.0)))


def compute_evalue_with_ci(rr: float, ci_low: float, ci_high: float) -> Dict[str, Any]:
    """Berechnet E-Value für Punktschätzer und nullnächste 95%-KI-Grenze."""
    ev_pt = compute_evalue(rr)
    crosses_null = (ci_low <= 1.0 <= ci_high)
    if crosses_null:
        ev_ci = 1.0
        ci_bound_used = 1.0
    elif rr < 1.0:
        ci_bound_used = float(ci_high)
        ev_ci = compute_evalue(ci_bound_used)
    else:
        ci_bound_used = float(ci_low)
        ev_ci = compute_evalue(ci_bound_used)
    return {
        "rr": round(float(rr), 4),
        "ci95": [round(float(ci_low), 4), round(float(ci_high), 4)],
        "crosses_null": bool(crosses_null),
        "evalue_point": round(ev_pt, 4),
        "evalue_ci_bound": round(ev_ci, 4),
        "ci_bound_closest_to_null": round(ci_bound_used, 4),
    }


def ding_vanderweele_bounding_factor(rr_ua: float, rr_uy: float) -> float:
    """
    Ding & VanderWeele (2016) Bounding Factor B:
      B = (RR_UA * RR_UY) / (RR_UA + RR_UY - 1), mit RR_UA >= 1, RR_UY >= 1.
    Gibt die maximale Verzerrung an, die ein unbeobachteter Confounder mit den
    bedingten Assoziationsstärken (RR_UA, RR_UY) erzeugen kann.
    """
    r1 = max(1.0, float(rr_ua) if rr_ua >= 1.0 else 1.0 / max(1e-9, float(rr_ua)))
    r2 = max(1.0, float(rr_uy) if rr_uy >= 1.0 else 1.0 / max(1e-9, float(rr_uy)))
    return float((r1 * r2) / (r1 + r2 - 1.0))


def _fit_conditional_log_rr(
    X_obs: np.ndarray,
    u_bin: np.ndarray,
    outcome: np.ndarray,
    extra_col: Optional[np.ndarray] = None,
) -> float:
    """Schätzt bedingtes RR = exp(beta_U) per Log-Link-Poisson-Regression (stabil für binäre Y/A)."""
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X_obs)
    if extra_col is not None:
        design = np.column_stack([u_bin.astype(np.float64), extra_col.astype(np.float64), Xs])
    else:
        design = np.column_stack([u_bin.astype(np.float64), Xs])
    y = np.asarray(outcome, dtype=np.float64)
    reg = PoissonRegressor(alpha=1e-4, max_iter=500)
    reg.fit(design, y)
    return float(math.exp(float(reg.coef_[0])))


def _measure_true_simulator_confounding(panel_df: pd.DataFrame, std_cols: List[str]) -> Dict[str, Any]:
    """Misst die wahre bedingte Confounding-Stärke der latenten Zustandsvariablen in Welt A."""
    obs_cols = [
        c for c in std_cols
        if c in panel_df.columns
        and not c.startswith("hidden_")
        and not c.endswith("_supp_active")
        and not c.endswith("_supp_count")
        and not c.startswith("support_glz_")
    ]
    X_obs = panel_df[obs_cols].fillna(0.0).to_numpy(dtype=np.float64)
    y_drop = panel_df["event"].to_numpy(dtype=np.float64)

    # 1. Primär: Psychosozial — latente soziale Integration (exogener Random Walk)
    si = panel_df["hidden_soziale_integration_prev"].to_numpy(dtype=np.float64)
    a_psych = (panel_df["psych_supp_active"].to_numpy(dtype=np.float64) > 0).astype(np.float64)

    psych_thresholds: Dict[str, Any] = {}
    for thr in (0.30, 0.35, 0.40):
        u_crisis = (si < thr).astype(np.float64)
        rr_ua = _fit_conditional_log_rr(X_obs, u_crisis, a_psych)
        rr_uy = _fit_conditional_log_rr(X_obs, u_crisis, y_drop, extra_col=a_psych)
        bf = ding_vanderweele_bounding_factor(rr_ua, rr_uy)
        psych_thresholds[f"si_lt_{str(thr).replace('.', '_')}"] = {
            "threshold_soziale_integration": thr,
            "prevalence_u_pct": round(float(u_crisis.mean()) * 100.0, 2),
            "rr_u_to_exposure_given_X": round(rr_ua, 4),
            "rr_u_to_dropout_given_XA": round(rr_uy, 4),
            "ding_vanderweele_bounding_factor": round(bf, 4),
        }

    # Kontinuierliche 1-SD-Skala (niedrigere Integration = -z_si)
    z_si_neg = -(si - float(si.mean())) / max(1e-8, float(si.std()))
    rr_ua_1sd = _fit_conditional_log_rr(X_obs, z_si_neg, a_psych)
    rr_uy_1sd = _fit_conditional_log_rr(X_obs, z_si_neg, y_drop, extra_col=a_psych)
    bf_1sd = ding_vanderweele_bounding_factor(rr_ua_1sd, rr_uy_1sd)

    # 2. Kontrastkanäle: Überfachlich (Motivation < 0.35) & Fachlich (erwartete Note > 3.5)
    mot = panel_df["hidden_motivation_prev"].to_numpy(dtype=np.float64)
    a_uebf = (panel_df["uebf_supp_active"].to_numpy(dtype=np.float64) > 0).astype(np.float64)
    u_mot = (mot < 0.35).astype(np.float64)
    rr_ua_mot = _fit_conditional_log_rr(X_obs, u_mot, a_uebf)
    rr_uy_mot = _fit_conditional_log_rr(X_obs, u_mot, y_drop, extra_col=a_uebf)

    enote = panel_df["hidden_erwartete_note_prev"].to_numpy(dtype=np.float64)
    a_fach = (panel_df["fach_supp_active"].to_numpy(dtype=np.float64) > 0).astype(np.float64)
    u_note = (enote > 3.5).astype(np.float64)
    rr_ua_note = _fit_conditional_log_rr(X_obs, u_note, a_fach)
    rr_uy_note = _fit_conditional_log_rr(X_obs, u_note, y_drop, extra_col=a_fach)

    return {
        "n_person_semesters": int(len(panel_df)),
        "n_students": int(panel_df["studierenden_id"].nunique()),
        "n_observable_standard_covariates": int(len(obs_cols)),
        "psychosozial_soziale_integration": {
            "primary_crisis_threshold": "si_lt_0_35",
            "by_threshold": psych_thresholds,
            "per_1sd_lower_integration": {
                "rr_u_to_exposure_given_X": round(rr_ua_1sd, 4),
                "rr_u_to_dropout_given_XA": round(rr_uy_1sd, 4),
                "ding_vanderweele_bounding_factor": round(bf_1sd, 4),
            },
        },
        "contrast_channels_given_X_std": {
            "ueberfachlich_motivation_lt_0_35": {
                "prevalence_u_pct": round(float(u_mot.mean()) * 100.0, 2),
                "rr_u_to_exposure_given_X": round(rr_ua_mot, 4),
                "rr_u_to_dropout_given_XA": round(rr_uy_mot, 4),
                "ding_vanderweele_bounding_factor": round(
                    ding_vanderweele_bounding_factor(rr_ua_mot, rr_uy_mot), 4
                ),
            },
            "fachlich_erwartete_note_gt_3_5": {
                "prevalence_u_pct": round(float(u_note.mean()) * 100.0, 2),
                "rr_u_to_exposure_given_X": round(rr_ua_note, 4),
                "rr_u_to_dropout_given_XA": round(rr_uy_note, 4),
                "ding_vanderweele_bounding_factor": round(
                    ding_vanderweele_bounding_factor(rr_ua_note, rr_uy_note), 4
                ),
            },
        },
    }


def main() -> None:
    t0 = time.perf_counter()
    ms = json.loads(MS_JSON.read_text(encoding="utf-8"))["ademp_summary"]
    s3 = json.loads(S3_JSON.read_text(encoding="utf-8"))["falsification_summary"]["S00_placebo_null"]["estimators"]
    s2 = json.loads(S2_JSON.read_text(encoding="utf-8"))["gcomp_estimand_resolution_summary"]

    # 1. Beobachtungs-E-Values über alle 3 Kanäle (S01 Multi-Seed R=50 & S00 Placebo R=20)
    obs_evalues: Dict[str, Any] = {"S01_multiseed_R50": {}, "S00_placebo_null_R20": {}}
    for est_key in ("dml_robinson_bin_std", "dml_robinson_bin_ora", "msm_iptw_std", "cox_extended_std"):
        if est_key not in ms:
            continue
        obs_evalues["S01_multiseed_R50"][est_key] = {}
        for ch in ("fachlich", "ueberfachlich", "psychosozial"):
            rec = ms[est_key][ch]
            m = float(rec["mean_est"])
            se = float(rec["emp_se"])
            # 95%-KI des geschätzten Effekts (Einzellauf-Unsicherheit via EmpSE, analog Forest-Plot)
            lo = max(1e-4, m - 1.96 * se)
            hi = m + 1.96 * se
            obs_evalues["S01_multiseed_R50"][est_key][ch] = compute_evalue_with_ci(m, lo, hi)

    for est_key in ("dml_robinson_bin_std", "dml_robinson_bin_ora"):
        if est_key not in s3:
            continue
        obs_evalues["S00_placebo_null_R20"][est_key] = {}
        for ch in ("fachlich", "ueberfachlich", "psychosozial"):
            rec = s3[est_key][ch]
            m = float(rec["mean_est"])
            sd = float(rec["sd_est"])
            se_mean = sd / math.sqrt(float(rec.get("n_seeds", 20)))
            obs_evalues["S00_placebo_null_R20"][est_key][ch] = compute_evalue_with_ci(
                m, max(1e-4, m - 1.96 * se_mean), m + 1.96 * se_mean
            )

    # 2. Wahre eingebaute Confounding-Stärke direkt auf S01_baseline/universe_A messen
    print("[AP 20.11] Lade Semester-Panel aus data_v51_grid/S01_baseline/universe_A ...")
    panel_std, std_cols, _, _ = build_semester_panel_df(S01_DATA_A, mode="standard", temporal="prev")
    panel_ora, _, _, _ = build_semester_panel_df(S01_DATA_A, mode="oracle", temporal="prev")
    # Übernehme versteckte Spalten in panel_std
    for hc in ("hidden_soziale_integration_prev", "hidden_motivation_prev", "hidden_erwartete_note_prev"):
        panel_std[hc] = panel_ora[hc].to_numpy()
    del panel_ora

    true_conf = _measure_true_simulator_confounding(panel_std, std_cols)

    # 3. Synthese: Vergleich beobachteter E-Value vs. wahres Bounding-Factor-Confounding
    ev_psych_dml_std = obs_evalues["S01_multiseed_R50"]["dml_robinson_bin_std"]["psychosozial"]
    ev_psych_s00_std = obs_evalues["S00_placebo_null_R20"]["dml_robinson_bin_std"]["psychosozial"]
    bf_psych_crisis = true_conf["psychosozial_soziale_integration"]["by_threshold"]["si_lt_0_35"][
        "ding_vanderweele_bounding_factor"
    ]
    itt_psych = float(s2["psychosozial"]["true_step2_offer_itt_rr"]["mean"])

    rr_star_s01_pt = 1.0 / float(ev_psych_dml_std["rr"]) if float(ev_psych_dml_std["rr"]) < 1.0 else float(ev_psych_dml_std["rr"])
    rr_star_s01_ci = (
        1.0 / float(ev_psych_dml_std["ci_bound_closest_to_null"])
        if float(ev_psych_dml_std["ci_bound_closest_to_null"]) < 1.0
        else float(ev_psych_dml_std["ci_bound_closest_to_null"])
    )

    summary: Dict[str, Any] = {
        "schema_version": "1.0",
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "package_version": read_package_version(PROJECT_ROOT),
        "method": "VanderWeele & Ding (2017) E-Values + direkter Ding-&-VanderWeele-Bounding-Factor der latenten Simulator-Confounder",
        "observed_evalues": obs_evalues,
        "true_simulator_confounding": true_conf,
        "psychosozial_diagnostic_verdict": {
            "dml_standard_s01_rr": ev_psych_dml_std["rr"],
            "dml_standard_s01_rr_star_point": round(rr_star_s01_pt, 4),
            "dml_standard_s01_rr_star_ci_bound": round(rr_star_s01_ci, 4),
            "dml_standard_s01_evalue_point": ev_psych_dml_std["evalue_point"],
            "dml_standard_s01_evalue_ci_bound": ev_psych_dml_std["evalue_ci_bound"],
            "dml_standard_s00_placebo_rr": ev_psych_s00_std["rr"],
            "dml_standard_s00_placebo_evalue_point": ev_psych_s00_std["evalue_point"],
            "true_step2_offer_itt_rr": round(itt_psych, 4),
            "true_crisis_confounder_rr_ua": true_conf["psychosozial_soziale_integration"]["by_threshold"]["si_lt_0_35"]["rr_u_to_exposure_given_X"],
            "true_crisis_confounder_rr_uy": true_conf["psychosozial_soziale_integration"]["by_threshold"]["si_lt_0_35"]["rr_u_to_dropout_given_XA"],
            "true_crisis_confounder_bounding_factor": bf_psych_crisis,
            "bounding_factor_exceeds_s01_ci_bias_threshold": bool(bf_psych_crisis > rr_star_s01_ci),
            "bounding_factor_exceeds_s00_placebo_rr": bool(bf_psych_crisis > float(ev_psych_s00_std["rr"])),
            "bounding_factor_exceeds_s01_point_bias_threshold": bool(bf_psych_crisis > rr_star_s01_pt),
            "interpretation": (
                "Skalengetreuer Vergleich über den Ding-&-VanderWeele-Bounding-Faktor B (der direkt mit RR* = 1/RR bzw. "
                "RR vergleichbar ist, während der E-Value die symmetrische Mindeststärke RR_UA = RR_UY für B >= RR* angibt): "
                f"Der beobachtete S01-DML(standard)-Wert RR = {ev_psych_dml_std['rr']:.4f} hat einen bescheidenen E-Value "
                f"von {ev_psych_dml_std['evalue_point']:.2f} (95%-KI-Grenze: {ev_psych_dml_std['evalue_ci_bound']:.2f}, "
                f"entsprechend einem Bias-Faktor von nur {rr_star_s01_ci:.4f}). Im Simulator erzeugt bereits die einzelne "
                f"unbeobachtete Krisenschwelle soziale_integration < 0,35 (gegeben X_std) RR_UA = "
                f"{true_conf['psychosozial_soziale_integration']['by_threshold']['si_lt_0_35']['rr_u_to_exposure_given_X']:.2f} "
                f"und RR_UY = {true_conf['psychosozial_soziale_integration']['by_threshold']['si_lt_0_35']['rr_u_to_dropout_given_XA']:.2f}, "
                f"also B = {bf_psych_crisis:.4f}. Dieser reale Confounding-Faktor übersteigt sowohl die 95%-KI-Schwelle "
                f"({rr_star_s01_ci:.4f}) als auch den realen S00-Placebo-Bias ({ev_psych_s00_std['rr']:.4f}) und erklärt "
                f"zugleich, warum DML(standard) in S01 noch unter 1,0 bleibt (B = {bf_psych_crisis:.4f} knapp unter RR* = "
                f"{rr_star_s01_pt:.4f}), aber im Nulltest scheitert und ein Instrument (IV 2SLS) erfordert."
            ),
        },
        "runtime_seconds": round(time.perf_counter() - t0, 2),
    }

    metrics_dir = OUT_DIR / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    out_json = metrics_dir / "evalues_psychosozial_summary.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    write_run_manifest(
        OUT_DIR,
        run_id="evalues_psychosozial_ap20_11_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=99999,
        split_seed=42,
        n_students=50000,
        data_dir=S01_DATA_A,
        project_root=PROJECT_ROOT,
        extra={"summary_json": str(out_json.relative_to(PROJECT_ROOT)).replace("\\", "/")},
    )

    print(f"[OK] E-Values gespeichert: {out_json}")
    v = summary["psychosozial_diagnostic_verdict"]
    print(
        f"  psychosozial DML(std) S01: RR={v['dml_standard_s01_rr']} -> "
        f"E-Value={v['dml_standard_s01_evalue_point']} (CI-Bound={v['dml_standard_s01_evalue_ci_bound']})"
    )
    print(
        f"  psychosozial S00 Placebo : RR={v['dml_standard_s00_placebo_rr']} -> "
        f"E-Value={v['dml_standard_s00_placebo_evalue_point']}"
    )
    print(
        f"  Wahres Confounding (SI<0.35|X): RR_UA={v['true_crisis_confounder_rr_ua']} | "
        f"RR_UY={v['true_crisis_confounder_rr_uy']} | Bounding-Factor B={v['true_crisis_confounder_bounding_factor']}"
    )


if __name__ == "__main__":
    main()
