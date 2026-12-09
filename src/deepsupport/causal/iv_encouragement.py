"""
Encouragement-Design / Instrumentvariablen-Brücke (`Z -> A -> Y`) — AP 7.2
=========================================================================
Methodische Brücke zwischen rein freiwilliger Krisen-Selbstselektion (`S01`)
und erzwungener Randomisierung (`S11`):

  - Ein zufällig ausgeloster Beratungs-Impuls $Z_i \\in \\{0, 1\\}$ (`p_assign = 0.50`)
    erhöht in Fachsemester 1 die freiwillige Inanspruchnahmewahrscheinlichkeit des
    Angebots `SUP10` (*Psychologische Beratung*, `psychosozial`) um `+25 pp`.
  - Warum gerade `psychosozial`? In DGP V5.0 folgt `soziale_integration` einem
    reinen exogenen Random Walk ohne Rückkopplung auf Prüfungsnoten. Beobachtbare
    Verwaltungsdaten (`standard`-Modus) besitzen daher kaum Proxy-Information für
    diesen unbeobachteten Confounder — rein beobachtungsbasierte Schätzer behalten
    eine Restverzerrung.
  - Das exogene Instrument $Z_i$ erfüllt hingegen per Konstruktion:
      1. Unabhängigkeit: $Z_i \\perp (Y_i(0), Y_i(1), A_i(0), A_i(1), U_i)$
      2. Ausschlussrestriktion (Exclusion Restriction): $Z_i$ wirkt ausschließlich
         über $A_i \\in \\{0, 1\\}$ (`SUP10` in Sem. 1) auf den weiteren Studienverlauf
      3. Monotonie ($A_i(1) \\ge A_i(0)$): identische Uniform-Zufallszahlen `rng_support`
      4. Relevanz (First Stage $F \\gg 10$): starker Anstieg der Teilnahmequote.

Implementierte Schätzer (ausschließlich aus Beobachtungsdaten $(Z_i, A_i, X_i^{\\text{std}}, Y_i)$):
  1. Naiver Risikovergleich $\\bar{Y}_{A=1} - \\bar{Y}_{A=0}$ (verzerrt durch Krisen-Selektion)
  2. Kovariaten-adjustierte OLS-Regression auf `standard`-Merkmalen $X_i$ (ohne Instrument)
  3. Klassischer **Wald-IV-Schätzer** $\\widehat{\\text{LATE}}_{\\text{Wald}} = \\frac{\\bar{Y}_{Z=1} - \\bar{Y}_{Z=0}}{\\bar{A}_{Z=1} - \\bar{A}_{Z=0}}$
  4. Kovariaten-adjustierter **2SLS-Schätzer** mit heteroskedastie-robusten HC1-Standardfehlern
  5. **Two-Stage Residual Inclusion (`2SRI` / Control Function, Terza et al., 2008)** für
     binäre Endpunkte (Logit-Stufe 1 + nichtlineare Logit-Stufe 2 mit Residuen-Einschluss).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.stats import beta as scipy_beta
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.table_renderer import write_run_manifest
from deepsupport.simulation.engine import (
    generiere_stammdaten,
    generiere_studierende,
    simuliere_verlaeufe,
)

REPO_ROOT = Path(__file__).resolve().parents[3]


def clopper_pearson_ci95_pct(k: int, n: int, alpha: float = 0.05) -> Optional[List[float]]:
    """Exaktes Clopper-Pearson-95-%-Binomial-Konfidenzintervall in Prozent für k Treffer aus n Seeds."""
    if n <= 0 or k < 0 or k > n:
        return None
    lo = 0.0 if k == 0 else float(scipy_beta.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(scipy_beta.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return [round(100.0 * lo, 2), round(100.0 * hi, 2)]


def _extract_student_iv_table(
    studierende: List[Any],
    target_angebot_id: str = "SUP10",
    target_fachsem: int = 1,
    max_sem: int = 16,
) -> pd.DataFrame:
    """Extrahiert $(Z_i, A_i, Y_i, X_i^{\\text{std}})$ auf Studierendenebene (Prä-Treatment $t_0 = 0$)."""
    rows = []
    for s in studierende:
        sem1_id = s.einschreibungen[target_fachsem - 1]["semester_id"] if len(s.einschreibungen) >= target_fachsem else None
        a_i = int(
            sem1_id is not None
            and any(
                t["semester_id"] == sem1_id and t["angebot_id"] == target_angebot_id
                for t in s.support_teilnahmen
            )
        )
        grad = bool(s.abschluss_erreicht and not s.exmatrikuliert)
        drop = int(not grad and (s.abgebrochen or s.exmatrikuliert or len(s.einschreibungen) >= max_sem))
        rows.append({
            "studierenden_id": s.studierenden_id,
            "z_assigned": int(getattr(s, "encouragement_z", 0)),
            "a_treated": a_i,
            "y_dropout": drop,
            "duration_sem": len(s.einschreibungen),
            "hzb_note": float(s.hzb_note),
            "alter": float(s.alter_immatrikulation),
            "erwerb_std": float(s.erwerbstaetigkeit_std),
            "erstakademiker": int(s.erstakademiker),
            "migration": int(s.migrationshintergrund),
            "studiengang_id": str(s.studiengang_id),
        })
    return pd.DataFrame(rows).sort_values("studierenden_id").reset_index(drop=True)


def _simulate_single_iv_world_worker(args: tuple) -> pd.DataFrame:
    (
        n_students,
        population_seed,
        uptake_boost_pp,
        p_assign,
        target_angebot_id,
        boost_override,
        direct_dropout_delta_pp,
        force_z,
    ) = args
    cfg_w = copy.deepcopy(CONFIG)
    cfg_w["n_studierende"] = int(n_students)
    cfg_w["log_every_n_studis"] = max(100000, int(n_students) + 1)
    if boost_override:
        cfg_w.update(boost_override)
    cfg_w["encouragement_nudge"] = {
        "enabled": True,
        "force_z": force_z,
        "p_assign": float(p_assign),
        "uptake_boost_pp": float(uptake_boost_pp),
        "direct_dropout_delta_pp": float(direct_dropout_delta_pp),
        "target_fachsem": 1,
        "target_typ": "psychosozial",
        "target_angebot_id": target_angebot_id,
    }
    stamm = generiere_stammdaten(cfg_w)
    init_s = generiere_studierende(stamm, np.random.default_rng(population_seed), cfg=cfg_w)
    res_s = simuliere_verlaeufe(
        init_s, stamm, np.random.default_rng(population_seed + 100), cfg=cfg_w, population_seed=population_seed
    )
    max_sem = int(cfg_w.get("max_simulations_semester", 16))
    return _extract_student_iv_table(res_s, target_angebot_id=target_angebot_id, target_fachsem=1, max_sem=max_sem)


def simulate_iv_potential_worlds(
    n_students: int = 20000,
    population_seed: int = 99999,
    uptake_boost_pp: float = 0.25,
    p_assign: float = 0.50,
    target_angebot_id: str = "SUP10",
    effect_Channel_boost_override: Optional[Dict[str, Any]] = None,
    direct_dropout_delta_pp: float = 0.0,
    parallel_worlds: bool = False,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Simuliert drei synchronisierte Welten auf derselben Population:
      - `world_z0`: $Z_i \\equiv 0$ für alle $i$ (keine Einladung)
      - `world_z1`: $Z_i \\equiv 1$ für alle $i$ (alle eingeladen)
      - `world_obs`: Beobachtete Stichprobe mit $Z_i \\sim \\text{Bernoulli}(p_{\\text{assign}})$

    Liefert den beobachteten Datensatz `df_obs` sowie die exakte kontrafaktische
    Principal-Strata-Zerlegung (`Never-Takers`, `Always-Takers`, `Compliers`, `Defiers`)
    und den wahren **Simulator-LATE** auf den Compliers.
    """
    w_tasks = [
        (
            n_students,
            population_seed,
            uptake_boost_pp,
            p_assign,
            target_angebot_id,
            effect_Channel_boost_override,
            direct_dropout_delta_pp,
            fz,
        )
        for fz in (0, 1, None)
    ]
    if parallel_worlds:
        with ProcessPoolExecutor(max_workers=3) as ex:
            df_z0, df_z1, df_obs = list(ex.map(_simulate_single_iv_world_worker, w_tasks))
    else:
        df_z0, df_z1, df_obs = [_simulate_single_iv_world_worker(t) for t in w_tasks]

    a0 = df_z0["a_treated"].values
    a1 = df_z1["a_treated"].values
    y0 = df_z0["y_dropout"].values.astype(float)
    y1 = df_z1["y_dropout"].values.astype(float)

    compliers = (a0 == 0) & (a1 == 1)
    always_takers = (a0 == 1) & (a1 == 1)
    never_takers = (a0 == 0) & (a1 == 0)
    defiers = (a0 == 1) & (a1 == 0)

    itt_y = float(np.mean(y1 - y0))
    first_stage_true = float(np.mean(a1 - a0))
    has_compliers = bool(np.any(compliers))
    has_noncompliers = bool(np.any(~compliers))
    true_complier_late: Optional[float] = float(np.mean(y1[compliers] - y0[compliers])) if has_compliers else None
    noncomplier_max_abs = float(np.max(np.abs(y1[~compliers] - y0[~compliers]))) if has_noncompliers else None
    noncomplier_mean_diff = float(np.mean(y1[~compliers] - y0[~compliers])) if has_noncompliers else None

    ground_truth = {
        "n_students": int(n_students),
        "population_seed": int(population_seed),
        "target_angebot_id": target_angebot_id,
        "uptake_boost_pp_config": round(100.0 * float(uptake_boost_pp), 3),
        "direct_dropout_delta_pp_config": round(100.0 * float(direct_dropout_delta_pp), 3),
        "uptake_rate_z0_pct": round(100.0 * float(np.mean(a0)), 3),
        "uptake_rate_z1_pct": round(100.0 * float(np.mean(a1)), 3),
        "true_first_stage_pp": round(100.0 * first_stage_true, 3),
        "strata_shares_pct": {
            "compliers": round(100.0 * float(np.mean(compliers)), 3),
            "always_takers": round(100.0 * float(np.mean(always_takers)), 3),
            "never_takers": round(100.0 * float(np.mean(never_takers)), 3),
            "defiers": round(100.0 * float(np.mean(defiers)), 5),
        },
        "exclusion_noncomplier_max_abs_diff": round(noncomplier_max_abs, 8) if noncomplier_max_abs is not None else None,
        "exclusion_noncomplier_mean_diff_pp": round(100.0 * noncomplier_mean_diff, 4) if noncomplier_mean_diff is not None else None,
        "dropout_rate_z0_pct": round(100.0 * float(np.mean(y0)), 3),
        "dropout_rate_z1_pct": round(100.0 * float(np.mean(y1)), 3),
        "true_itt_pp": round(100.0 * itt_y, 4),
        "true_late_pp": round(100.0 * true_complier_late, 4) if true_complier_late is not None else None,
        "wald_identity_ratio_pp": round(100.0 * (itt_y / first_stage_true), 4) if abs(first_stage_true) > 1e-9 else None,
        "complier_baseline_dropout_y0_pct": round(100.0 * float(np.mean(y0[compliers])), 3) if has_compliers else None,
        "complier_treated_dropout_y1_pct": round(100.0 * float(np.mean(y1[compliers])), 3) if has_compliers else None,
        "always_taker_dropout_pct": round(100.0 * float(np.mean(y0[always_takers])), 3) if np.any(always_takers) else None,
        "never_taker_dropout_pct": round(100.0 * float(np.mean(y0[never_takers])), 3) if np.any(never_takers) else None,
    }
    return df_obs, ground_truth


def _hc1_2sls(Z_mat: np.ndarray, X_endog: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Exakter linearer 2SLS-Schätzer mit heteroskedastie-robusten White/HC1-Standardfehlern."""
    n, k = X_endog.shape
    ZtZ_inv = np.linalg.pinv(Z_mat.T @ Z_mat)
    P_Z_X = Z_mat @ (ZtZ_inv @ (Z_mat.T @ X_endog))
    bread = np.linalg.pinv(P_Z_X.T @ X_endog)
    beta = bread @ (P_Z_X.T @ y)
    u = y - X_endog @ beta
    meat = (n / max(n - k, 1)) * ((P_Z_X * (u[:, None] ** 2)).T @ P_Z_X)
    vcov = bread @ meat @ bread.T
    se = np.sqrt(np.maximum(np.diag(vcov), 1e-14))
    return beta, se


def estimate_iv_models(
    df_obs: pd.DataFrame,
    n_boot_2sri: int = 120,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Schätzt Naive Differenz, beobachtbares OLS (`standard`), Wald-IV, 2SLS (`standard`)
    und nichtlineares `2SRI` (Control Function) ausschließlich auf beobachtbaren Merkmalen.
    """
    z = df_obs["z_assigned"].values.astype(float)
    a = df_obs["a_treated"].values.astype(float)
    y = df_obs["y_dropout"].values.astype(float)
    n = len(df_obs)

    sg_dummies = pd.get_dummies(df_obs["studiengang_id"], drop_first=True, dtype=float)
    X_cov_raw = np.column_stack([
        df_obs[["hzb_note", "alter", "erwerb_std", "erstakademiker", "migration"]].values.astype(float),
        sg_dummies.values,
    ])
    X_cov = StandardScaler().fit_transform(X_cov_raw)
    ones = np.ones((n, 1), dtype=float)

    # 1. First-Stage F-Statistik (Cragg-Donald / Heteroskedastie-robust auf Z)
    Z_fs = np.column_stack([ones, z, X_cov])
    beta_fs, se_fs = _hc1_2sls(Z_fs, Z_fs, a)
    first_stage_f = float((beta_fs[1] / max(se_fs[1], 1e-12)) ** 2)

    # 2. Naiver unbereinigter Vergleich (E[Y|A=1] - E[Y|A=0])
    X_naive = np.column_stack([ones, a])
    b_naive, se_naive = _hc1_2sls(X_naive, X_naive, y)

    # 3. Beobachtbares OLS auf Standard-Merkmalen (ohne Instrument Z)
    X_ols = np.column_stack([ones, a, X_cov])
    b_ols, se_ols = _hc1_2sls(X_ols, X_ols, y)

    # 4. Klassischer Wald-IV-Schätzer (2SLS mit Z ohne Kovariaten)
    Z_wald = np.column_stack([ones, z])
    X_wald = np.column_stack([ones, a])
    b_wald, se_wald = _hc1_2sls(Z_wald, X_wald, y)

    # 5. Kovariaten-adjustierter 2SLS-Schätzer (Z + beobachtbare Prä-Treatment-Merkmale X_cov)
    Z_2sls = np.column_stack([ones, z, X_cov])
    X_2sls = np.column_stack([ones, a, X_cov])
    b_2sls, se_2sls = _hc1_2sls(Z_2sls, X_2sls, y)

    # 6. Two-Stage Residual Inclusion (2SRI, Terza et al., 2008) für binäres Y
    def _fit_2sri_ame(z_v: np.ndarray, a_v: np.ndarray, x_m: np.ndarray, y_v: np.ndarray) -> float:
        fs_Features = np.column_stack([z_v, x_m])
        clf_fs = LogisticRegression(C=5.0, max_iter=300, solver="lbfgs").fit(fs_Features, a_v.astype(int))
        a_hat = clf_fs.predict_proba(fs_Features)[:, 1]
        r_hat = a_v - a_hat  # Control-Function-Residuum zur Adjustierung endogener Teilnahmevariation

        ss_Features = np.column_stack([a_v, r_hat, x_m])
        clf_ss = LogisticRegression(C=5.0, max_iter=300, solver="lbfgs").fit(ss_Features, y_v.astype(int))
        X_a1 = np.column_stack([np.ones(len(y_v)), r_hat, x_m])
        X_a0 = np.column_stack([np.zeros(len(y_v)), r_hat, x_m])
        p1 = expit(X_a1 @ clf_ss.coef_[0] + clf_ss.intercept_[0])
        p0 = expit(X_a0 @ clf_ss.coef_[0] + clf_ss.intercept_[0])
        return float(np.mean(p1 - p0))

    ame_2sri = _fit_2sri_ame(z, a, X_cov, y)
    rng_b = np.random.default_rng(seed)
    boot_2sri = []
    for _ in range(max(0, int(n_boot_2sri))):
        idx = rng_b.integers(0, n, size=n)
        if len(np.unique(a[idx])) < 2 or len(np.unique(y[idx])) < 2:
            continue
        boot_2sri.append(_fit_2sri_ame(z[idx], a[idx], X_cov[idx], y[idx]))
    se_2sri = float(np.std(boot_2sri, ddof=1)) if len(boot_2sri) > 1 else None

    def _pack(est: float, se: Optional[float], exact_late_match: bool, estimand_desc: str) -> Dict[str, Any]:
        est_pp = round(est * 100.0, 4)
        se_pp = round(se * 100.0, 4) if se is not None else None
        ci_pp = (
            [round((est - 1.96 * se) * 100.0, 4), round((est + 1.96 * se) * 100.0, 4)]
            if se is not None
            else None
        )
        return {
            "effect_pp": est_pp,
            "se_pp": se_pp,
            "ci95_pp": ci_pp,
            "exact_estimand_match_to_complier_late": bool(exact_late_match),
            "estimand": estimand_desc,
        }

    return {
        "first_stage_coeff_pp": round(float(beta_fs[1]) * 100.0, 3),
        "first_stage_se_pp": round(float(se_fs[1]) * 100.0, 3),
        "first_stage_f_stat": round(first_stage_f, 2),
        "naive_unadjusted_diff": _pack(
            float(b_naive[1]), float(se_naive[1]), False,
            "Unbereinigte Risikodifferenz E[Y|A=1]-E[Y|A=0] (konfundiert durch Krisen-Selbstselektion)",
        ),
        "observational_ols_standard": _pack(
            float(b_ols[1]), float(se_ols[1]), False,
            "Bedingte Risikodifferenz auf beobachtbaren Merkmalen X_std (Rest-Confounding durch unbeobachtete soziale Integration)",
        ),
        "wald_iv": _pack(
            float(b_wald[1]), float(se_wald[1]), True,
            "Local Average Treatment Effect (LATE) auf den Einladungs-Compliers E[Y(1)-Y(0) | A(1)>A(0)]",
        ),
        "twosls_adjusted": _pack(
            float(b_2sls[1]), float(se_2sls[1]), True,
            "Kovariaten-präzisierter LATE (2SLS) auf den Einladungs-Compliers",
        ),
        "twosri_control_function": _pack(
            ame_2sri, se_2sri, False,
            "Nichtlinearer Control-Function Average Marginal Effect (2SRI, Terza et al. 2008)",
        ),
    }


def run_iv_stress_regimes(
    n_students: int = 20000,
    population_seed: int = 99999,
    boost_override: Optional[Dict[str, Any]] = None,
    n_boot_2sri: int = 40,
) -> Dict[str, Any]:
    """
    Zwei gezielte IV-Stresstests zur Prüfung der Identifikationsgrenzen:
      1. `weak_instrument`: Schwacher Teilnahme-Impuls (`+2.5 pp`), demonstriert Einbruch der
         First-Stage-F-Statistik und starke Aufweitung der 2SLS-Unsicherheit.
      2. `violated_exclusion_direct_effect`: Direkter Pfad `Z_i -> Y_i` (`-1.5 pp` direkte
         Abbruchdämpfung unabhängig von `A_i`), demonstriert Ausschlussverletzung auf
         Nicht-Compliern und systematische Verzerrung von Wald-IV / 2SLS gegenüber `true_late_pp`.
    """
    ov = boost_override or {"support_boost_psychosozial_soz": 0.35, "support_boost_psychosozial_mot": 0.15}

    df_weak, gt_weak = simulate_iv_potential_worlds(
        n_students=n_students,
        population_seed=population_seed,
        uptake_boost_pp=0.025,
        effect_Channel_boost_override=ov,
        direct_dropout_delta_pp=0.0,
    )
    est_weak = estimate_iv_models(df_weak, n_boot_2sri=n_boot_2sri, seed=42)

    df_excl, gt_excl = simulate_iv_potential_worlds(
        n_students=n_students,
        population_seed=population_seed,
        uptake_boost_pp=0.25,
        effect_Channel_boost_override=ov,
        direct_dropout_delta_pp=-0.015,
    )
    est_excl = estimate_iv_models(df_excl, n_boot_2sri=n_boot_2sri, seed=43)
    # Unter verletzter Ausschlussrestriktion identifiziert Wald/2SLS NICHT mehr den Complier-LATE!
    for iv_k in ("wald_iv", "twosls_adjusted"):
        est_excl[iv_k]["exact_estimand_match_to_complier_late"] = False
        est_excl[iv_k]["estimand"] = (
            f"{est_excl[iv_k]['estimand']} (Ausschlussrestriktion verletzt: Z wirkt direkt auf Y)"
        )

    return {
        "weak_instrument": {
            "regime_note": "Schwaches Instrument (uptake_boost_pp=+2.5 pp, Ausschlussrestriktion erfüllt)",
            "ground_truth": gt_weak,
            "estimates": est_weak,
        },
        "violated_exclusion_direct_effect": {
            "regime_note": "Verletzte Ausschlussrestriktion (direkter Effekt Z -> Y von -1.5 pp auf Semester-1-Hazard)",
            "ground_truth": gt_excl,
            "estimates": est_excl,
        },
    }


def _run_iv_mc_seed_worker(args: tuple) -> Dict[str, Any]:
    p_seed, n_students_mc, uptake_boost_pp, boost_override, s_idx = args
    df_s, gt_s = simulate_iv_potential_worlds(
        n_students=n_students_mc,
        population_seed=p_seed,
        uptake_boost_pp=uptake_boost_pp,
        effect_Channel_boost_override=boost_override,
    )
    est_s = estimate_iv_models(df_s, n_boot_2sri=60, seed=100 + s_idx)
    return {"population_seed": p_seed, "ground_truth": gt_s, "estimates": est_s}


def run_iv_encouragement_benchmark(
    n_students_ref: int = 50000,
    n_seeds_mc: int = 20,
    n_students_mc: int = 20000,
    uptake_boost_pp: float = 0.25,
    max_workers: int = 5,
    out_dir: Path = Path("outputs/iv_encouragement_v5"),
) -> Dict[str, Any]:
    """
    Führt sowohl den großen Referenzlauf (N=50.000, Seed=99999) als auch eine
    Monte-Carlo-Replikation (R=20 Seeds, N=20.000) für das Encouragement-IV-Design durch
    und beachtet dabei streng den Estimand-Vertrag (`exact_estimand_match`).
    """
    out_dir = Path(out_dir)
    metrics_dir = out_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    # 1. Referenzlauf N = 50.000 (Seed = 99999, verstärkter Einzelkanal-Impuls auf SUP10 zur klaren Signalstärke)
    boost_override = {"support_boost_psychosozial_soz": 0.35, "support_boost_psychosozial_mot": 0.15}
    df_ref, gt_ref = simulate_iv_potential_worlds(
        n_students=n_students_ref,
        population_seed=99999,
        uptake_boost_pp=uptake_boost_pp,
        effect_Channel_boost_override=boost_override,
        parallel_worlds=(max_workers > 1),
    )
    est_ref = estimate_iv_models(df_ref, n_boot_2sri=120, seed=42)

    # 2. Multi-Seed Monte-Carlo-Validierung (R = n_seeds_mc, N = n_students_mc)
    tasks = [(40000 + s_idx, n_students_mc, uptake_boost_pp, boost_override, s_idx) for s_idx in range(n_seeds_mc)]
    seed_records: List[Dict[str, Any]] = []
    if max_workers > 1 and n_seeds_mc > 1:
        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            futs = [ex.submit(_run_iv_mc_seed_worker, t) for t in tasks]
            for fut in as_completed(futs):
                seed_records.append(fut.result())
        seed_records.sort(key=lambda r: r["population_seed"])
    else:
        for t in tasks:
            seed_records.append(_run_iv_mc_seed_worker(t))

    # 3. ADEMP-Zusammenfassung unter striktem Estimand-Vertrag (`bias` nur bei `exact_estimand_match=True`)
    mc_summary: Dict[str, Any] = {}
    valid_records = [r for r in seed_records if r["ground_truth"]["true_late_pp"] is not None]
    true_lates = np.array([r["ground_truth"]["true_late_pp"] for r in valid_records], dtype=float)

    for m_key in ("naive_unadjusted_diff", "observational_ols_standard", "wald_iv", "twosls_adjusted", "twosri_control_function"):
        vals = np.array([r["estimates"][m_key]["effect_pp"] for r in valid_records], dtype=float)
        exact = bool(valid_records[0]["estimates"][m_key]["exact_estimand_match_to_complier_late"]) if valid_records else False
        diffs = vals - true_lates

        cov_pct: Optional[float] = None
        k_cov: Optional[int] = None
        n_cov: Optional[int] = None
        cov_cp_ci: Optional[List[float]] = None
        if exact:
            cov_flags = []
            for r, tr_v in zip(valid_records, true_lates):
                ci = r["estimates"][m_key]["ci95_pp"]
                if ci is not None:
                    cov_flags.append(int(ci[0] <= tr_v <= ci[1]))
            if cov_flags:
                k_cov = int(sum(cov_flags))
                n_cov = int(len(cov_flags))
                cov_pct = round(100.0 * float(k_cov) / float(n_cov), 1)
                cov_cp_ci = clopper_pearson_ci95_pct(k_cov, n_cov)

        entry: Dict[str, Any] = {
            "exact_estimand_match": exact,
            "estimand": seed_records[0]["estimates"][m_key]["estimand"],
            "mean_est_pp": round(float(np.mean(vals)), 4) if len(vals) > 0 else None,
            "mean_true_complier_late_pp": round(float(np.mean(true_lates)), 4) if len(true_lates) > 0 else None,
            "emp_se_pp": round(float(np.std(vals, ddof=1)), 4) if len(vals) > 1 else None,
            "share_protective_lt_0_pct": round(100.0 * float(np.mean(vals < 0.0)), 1) if len(vals) > 0 else None,
        }
        if exact:
            entry["bias"] = round(float(np.mean(diffs)), 4) if len(diffs) > 0 else None
            entry["rmse"] = round(float(np.sqrt(np.mean(diffs ** 2))), 4) if len(diffs) > 0 else None
            entry["coverage_95_pct"] = cov_pct
            entry["k_covered"] = k_cov
            entry["n_valid_seeds"] = n_cov
            entry["coverage_95_ci_clopper_pearson_pct"] = cov_cp_ci
        else:
            entry["bias"] = None
            entry["rmse"] = None
            entry["coverage_95_pct"] = None
            entry["k_covered"] = None
            entry["n_valid_seeds"] = None
            entry["coverage_95_ci_clopper_pearson_pct"] = None
            entry["reference_gap"] = round(float(np.mean(diffs)), 4) if len(diffs) > 0 else None
        mc_summary[m_key] = entry

    stress_regimes = run_iv_stress_regimes(
        n_students=min(int(n_students_ref), 20000),
        population_seed=99999,
        boost_override=boost_override,
    )

    cfg_manifest = copy.deepcopy(CONFIG)
    cfg_manifest.update(boost_override)
    manifest_p = write_run_manifest(
        out_dir,
        run_id="iv_encouragement_v5_benchmark",
        dgp_version=str(CONFIG.get("dgp_version", "5.0")),
        config=cfg_manifest,
        population_seed=99999,
        split_seed=42,
        n_students=n_students_ref,
        data_dir=None,
        project_root=REPO_ROOT,
        extra={"n_seeds_mc": n_seeds_mc, "n_students_mc": n_students_mc, "target_angebot_id": "SUP10"},
    )

    summary_payload = {
        "manifest_path": manifest_p.resolve().relative_to(REPO_ROOT.resolve()).as_posix(),
        "reference_run_N50k": {
            "ground_truth": gt_ref,
            "estimates": est_ref,
        },
        "multiseed_ademp_R20": {
            "n_seeds": n_seeds_mc,
            "n_students_per_seed": n_students_mc,
            "mean_first_stage_f_stat": round(float(np.mean([r["estimates"]["first_stage_f_stat"] for r in seed_records])), 2),
            "mean_complier_share_pct": round(float(np.mean([r["ground_truth"]["strata_shares_pct"]["compliers"] for r in seed_records])), 3),
            "max_defier_share_pct": round(float(np.max([r["ground_truth"]["strata_shares_pct"]["defiers"] for r in seed_records])), 5),
            "estimators": mc_summary,
        },
        "stress_regimes": stress_regimes,
    }
    out_json = metrics_dir / "iv_encouragement_summary.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary_payload, f, indent=2, ensure_ascii=False)
    return summary_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="DeepSupport V5 Encouragement-IV Benchmark (Z -> A -> Y)")
    parser.add_argument("--n_students_ref", type=int, default=50000)
    parser.add_argument("--n_seeds_mc", type=int, default=20)
    parser.add_argument("--n_students_mc", type=int, default=20000)
    parser.add_argument("--out_dir", type=str, default="outputs/iv_encouragement_v5")
    args = parser.parse_args()

    res = run_iv_encouragement_benchmark(
        n_students_ref=args.n_students_ref,
        n_seeds_mc=args.n_seeds_mc,
        n_students_mc=args.n_students_mc,
        out_dir=Path(args.out_dir),
    )
    ref_gt = res["reference_run_N50k"]["ground_truth"]
    ref_est = res["reference_run_N50k"]["estimates"]
    print("=" * 84)
    print("  ENCOURAGEMENT-IV BENCHMARK (Z -> A -> Y, SUP10 PSYCHOSOZIAL) ABGESCHLOSSEN")
    print(f"  Complier-Anteil : {ref_gt['strata_shares_pct']['compliers']:.2f}% | Defiers: {ref_gt['strata_shares_pct']['defiers']:.4f}%")
    print(f"  First-Stage F   : {ref_est['first_stage_f_stat']:.1f}")
    print(f"  Wahrer LATE     : {ref_gt['true_late_pp']:+.2f} pp")
    print(f"  Naiv (A=1 vs 0) : {ref_est['naive_unadjusted_diff']['effect_pp']:+.2f} pp")
    print(f"  OLS (standard)  : {ref_est['observational_ols_standard']['effect_pp']:+.2f} pp")
    print(f"  Wald-IV         : {ref_est['wald_iv']['effect_pp']:+.2f} pp")
    print(f"  2SLS (adjusted) : {ref_est['twosls_adjusted']['effect_pp']:+.2f} pp")
    print("=" * 84)


if __name__ == "__main__":
    main()
