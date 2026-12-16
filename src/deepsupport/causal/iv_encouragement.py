"""
Encouragement-Design / Instrumentvariablen-Brücke (`Z -> A -> Y`) — AP 7.2
=========================================================================
Methodische Brücke zwischen rein freiwilliger Krisen-Selbstselektion (`S01`)
und erzwungener Randomisierung (`S11`):

  - Ein zufällig ausgeloster Beratungs-Impuls $Z_i \\in \\{0, 1\\}$ (`p_assign = 0.50`)
    erhöht in Fachsemester 1 die freiwillige Inanspruchnahmewahrscheinlichkeit des
    Angebots `SUP10` (*Psychologische Beratung*, `psychosozial`) um `+25 pp`.
  - Warum gerade `psychosozial`? In DGP V5.1 folgt `soziale_integration` einem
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
from scipy.stats import chi2 as scipy_chi2
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.alignment import (
    assert_aligned_covariates,
    assert_aligned_student_ids,
)
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    resolve_repo_root,
    write_run_manifest,
)
from deepsupport.simulation.engine import (
    generiere_stammdaten,
    generiere_studierende,
    simuliere_verlaeufe,
)

REPO_ROOT = resolve_repo_root(__file__)
ALLOWED_IV_ENDPOINTS: Tuple[str, ...] = ("y_noncompletion_h16", "y_observed_dropout")
REQUIRED_HORIZON_SEM: int = 16
IV_PRE_TREATMENT_COVARIATES: Tuple[str, ...] = (
    "hzb_note",
    "alter",
    "erwerb_std",
    "erstakademiker",
    "migration",
    "studiengang_id",
)


def _rel_posix_or_abs(path: Path, root: Path = REPO_ROOT) -> str:
    """Gibt einen POSIX-Pfad relativ zu `root` zurück oder fällt sauber auf den absoluten Pfad zurück."""
    p = Path(path).resolve()
    try:
        return p.relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def clopper_pearson_ci95_pct(k: int, n: int, alpha: float = 0.05) -> Optional[List[float]]:
    """Exaktes Clopper-Pearson-95-%-Binomial-Konfidenzintervall in Prozent für k Treffer aus n Seeds."""
    if n <= 0 or k < 0 or k > n:
        return None
    lo = 0.0 if k == 0 else float(scipy_beta.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(scipy_beta.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return [round(100.0 * lo, 2), round(100.0 * hi, 2)]


def _summarize_iv_3state(df: pd.DataFrame, include_by_z: bool = False) -> Dict[str, Any]:
    """Drei disjunkte Endpunktzustände (`abschluss`, `beobachteter_abbruch`, `aktiv_am_horizont`)."""
    n_tot = int(len(df))

    def _counts(sub: pd.DataFrame) -> Dict[str, Any]:
        n_s = int(len(sub))
        n_grad = int((sub["endpoint_state"] == "abschluss").sum())
        n_obs = int((sub["endpoint_state"] == "beobachteter_abbruch").sum())
        n_act = int((sub["endpoint_state"] == "aktiv_am_horizont").sum())
        if n_grad + n_obs + n_act != n_s:
            raise AssertionError(
                f"3-Zustands-Summenverletzung: {n_grad} + {n_obs} + {n_act} != {n_s}"
            )
        if n_s == 0:
            return {
                "n_total": 0,
                "abschluss": {"n": 0, "pct": None},
                "beobachteter_abbruch": {"n": 0, "pct": None},
                "aktiv_am_horizont": {"n": 0, "pct": None},
                "sum_check_ok": True,
            }
        denom = float(n_s)
        return {
            "n_total": n_s,
            "abschluss": {"n": n_grad, "pct": round(100.0 * n_grad / denom, 3)},
            "beobachteter_abbruch": {"n": n_obs, "pct": round(100.0 * n_obs / denom, 3)},
            "aktiv_am_horizont": {"n": n_act, "pct": round(100.0 * n_act / denom, 3)},
            "sum_check_ok": True,
        }

    out: Dict[str, Any] = {
        "overall": _counts(df),
        "by_treatment": {
            "a0_untreated": _counts(df[df["a_treated"] == 0]),
            "a1_treated": _counts(df[df["a_treated"] == 1]),
        },
    }
    if include_by_z and "z_assigned" in df.columns:
        out["by_instrument"] = {
            "z0_uninvited": _counts(df[df["z_assigned"] == 0]),
            "z1_invited": _counts(df[df["z_assigned"] == 1]),
        }
    assert out["overall"]["n_total"] == n_tot
    return out


def _extract_student_iv_table(
    studierende: List[Any],
    target_angebot_id: str = "SUP10",
    target_fachsem: int = 1,
    max_sem: int = REQUIRED_HORIZON_SEM,
) -> pd.DataFrame:
    """
    Extrahiert $(Z_i, A_i, Y_i, X_i^{\\text{std}})$ inkl. disjunkter Drei-Zustands-Endpunkte ($t_0 = 0$).
    Erzwingt den festen 16-Semester-Horizontvertrag (`REQUIRED_HORIZON_SEM == 16`), damit das
    Ergebnisetikett `y_noncompletion_h16` niemals still einem abweichenden Horizont zugeordnet wird (`AP 14.3`).
    """
    max_sem_int = int(max_sem)
    if max_sem_int != REQUIRED_HORIZON_SEM:
        raise ValueError(
            f"IV-Endpunktvertrag erfordert max_sem={REQUIRED_HORIZON_SEM} für 'y_noncompletion_h16', "
            f"erhalten: max_sem={max_sem_int}."
        )
    rows = []
    for s in studierende:
        n_sem_obs = len(s.einschreibungen)
        if n_sem_obs > max_sem_int:
            raise ValueError(
                f"Horizontverletzung bei studierenden_id={s.studierenden_id}: "
                f"{n_sem_obs} Einschreibungen überschreiten max_sem={max_sem_int}."
            )
        sem1_id = s.einschreibungen[target_fachsem - 1]["semester_id"] if n_sem_obs >= target_fachsem else None
        a_i = int(
            sem1_id is not None
            and any(
                t["semester_id"] == sem1_id and t["angebot_id"] == target_angebot_id
                for t in s.support_teilnahmen
            )
        )
        grad = bool(s.abschluss_erreicht and not s.exmatrikuliert)
        obs_drop = bool((not grad) and (s.abgebrochen or s.exmatrikuliert))
        active_horizon = bool((not grad) and (not obs_drop))
        noncomp_h16 = int(not grad)
        state = (
            "abschluss"
            if grad
            else ("beobachteter_abbruch" if obs_drop else "aktiv_am_horizont")
        )
        rows.append({
            "studierenden_id": s.studierenden_id,
            "z_assigned": int(getattr(s, "encouragement_z", 0)),
            "a_treated": a_i,
            "endpoint_state": state,
            "y_noncompletion_h16": noncomp_h16,
            "y_observed_dropout": int(obs_drop),
            "is_active_at_horizon": int(active_horizon),
            "y_dropout": noncomp_h16,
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
    max_sem = int(cfg_w.get("max_simulations_semester", REQUIRED_HORIZON_SEM))
    if max_sem != REQUIRED_HORIZON_SEM:
        raise ValueError(
            f"IV-Benchmark erfordert max_simulations_semester={REQUIRED_HORIZON_SEM} für 'y_noncompletion_h16', "
            f"erhalten: {max_sem}."
        )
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
    Simuliert synchronisierte Parallelwelten auf derselben Population:
      - `world_z0`: $Z_i \\equiv 0$ für alle $i$ (keine Einladung)
      - `world_z1`: $Z_i \\equiv 1$ für alle $i$ (alle eingeladen)
      - `world_obs`: Beobachtete Stichprobe mit $Z_i \\sim \\text{Bernoulli}(p_{\\text{assign}})$
      - `world_direct_only` (nur falls `direct_dropout_delta_pp != 0`): $Z_i \\equiv 1$ mit direktem
        Einladungseffekt auf $Y_i$, aber `uptake_boost_pp = 0.0` (Teilnahme exakt wie $A_i(0)$).

    Trennt dadurch unter verletzter Ausschlussrestriktion exakt:
      `complier_assignment_effect_pp = direct_effect_compliers_pp + true_treatment_late_pp`.
    """
    exclusion_holds = bool(abs(float(direct_dropout_delta_pp)) <= 1e-12)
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
    if not exclusion_holds:
        w_tasks.append(
            (
                n_students,
                population_seed,
                0.0,  # Kein Teilnahme-Impuls -> Teilnahme bleibt exakt A_i(0), nur direkter Z->Y-Pfad aktiv!
                p_assign,
                target_angebot_id,
                effect_Channel_boost_override,
                direct_dropout_delta_pp,
                1,
            )
        )

    if parallel_worlds:
        with ProcessPoolExecutor(max_workers=len(w_tasks)) as ex:
            sim_dfs = list(ex.map(_simulate_single_iv_world_worker, w_tasks))
    else:
        sim_dfs = [_simulate_single_iv_world_worker(t) for t in w_tasks]

    df_z0, df_z1, df_obs = sim_dfs[0], sim_dfs[1], sim_dfs[2]
    df_direct = sim_dfs[3] if not exclusion_holds else None

    # Harte ID- und Kohorten-Ausrichtung vor jedem kontrafaktischen Array-Vergleich (AP 14.4)
    df_z0, df_z1 = assert_aligned_student_ids(df_z0, df_z1, "world_z0", "world_z1")
    df_z0, df_obs = assert_aligned_student_ids(df_z0, df_obs, "world_z0", "world_obs")
    assert_aligned_covariates(df_z0, df_z1, IV_PRE_TREATMENT_COVARIATES, "world_z0", "world_z1")
    assert_aligned_covariates(df_z0, df_obs, IV_PRE_TREATMENT_COVARIATES, "world_z0", "world_obs")
    if df_direct is not None:
        df_z0, df_direct = assert_aligned_student_ids(df_z0, df_direct, "world_z0", "world_direct_only")
        assert_aligned_covariates(df_z0, df_direct, IV_PRE_TREATMENT_COVARIATES, "world_z0", "world_direct_only")

    a0 = df_z0["a_treated"].values
    a1 = df_z1["a_treated"].values
    if df_direct is not None and not np.array_equal(df_direct["a_treated"].values, a0):
        raise AssertionError(
            "Synchronisationsfehler in world_direct_only: Semester-1-Teilnahme weicht von world_z0 ab!"
        )

    y0 = df_z0["y_noncompletion_h16"].values.astype(float)
    y1 = df_z1["y_noncompletion_h16"].values.astype(float)
    y_dir = df_direct["y_noncompletion_h16"].values.astype(float) if df_direct is not None else y0

    y0_obs_only = df_z0["y_observed_dropout"].values.astype(float)
    y1_obs_only = df_z1["y_observed_dropout"].values.astype(float)
    y_dir_obs_only = df_direct["y_observed_dropout"].values.astype(float) if df_direct is not None else y0_obs_only

    compliers = (a0 == 0) & (a1 == 1)
    always_takers = (a0 == 1) & (a1 == 1)
    never_takers = (a0 == 0) & (a1 == 0)
    defiers = (a0 == 1) & (a1 == 0)

    itt_y = float(np.mean(y1 - y0))
    itt_y_obs_only = float(np.mean(y1_obs_only - y0_obs_only))
    first_stage_true = float(np.mean(a1 - a0))
    has_compliers = bool(np.any(compliers))
    has_noncompliers = bool(np.any(~compliers))

    complier_assign_eff: Optional[float] = float(np.mean(y1[compliers] - y0[compliers])) if has_compliers else None
    direct_eff_compliers: Optional[float] = (
        0.0
        if (exclusion_holds and has_compliers)
        else (float(np.mean(y_dir[compliers] - y0[compliers])) if has_compliers else None)
    )
    true_treat_late: Optional[float] = (
        complier_assign_eff
        if exclusion_holds
        else (float(np.mean(y1[compliers] - y_dir[compliers])) if has_compliers else None)
    )

    complier_assign_obs_only: Optional[float] = (
        float(np.mean(y1_obs_only[compliers] - y0_obs_only[compliers])) if has_compliers else None
    )
    true_treat_late_obs_only: Optional[float] = (
        complier_assign_obs_only
        if exclusion_holds
        else (float(np.mean(y1_obs_only[compliers] - y_dir_obs_only[compliers])) if has_compliers else None)
    )

    noncomplier_max_abs = float(np.max(np.abs(y1[~compliers] - y0[~compliers]))) if has_noncompliers else None
    noncomplier_mean_diff = float(np.mean(y1[~compliers] - y0[~compliers])) if has_noncompliers else None

    ground_truth = {
        "endpoint": "y_noncompletion_h16",
        "horizon_sem": REQUIRED_HORIZON_SEM,
        "n_students": int(n_students),
        "population_seed": int(population_seed),
        "target_angebot_id": target_angebot_id,
        "exclusion_restriction_holds": exclusion_holds,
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
        "complier_assignment_effect_pp": round(100.0 * complier_assign_eff, 4) if complier_assign_eff is not None else None,
        "direct_effect_compliers_pp": round(100.0 * direct_eff_compliers, 4) if direct_eff_compliers is not None else None,
        "true_treatment_late_pp": round(100.0 * true_treat_late, 4) if true_treat_late is not None else None,
        # Abwärtskompatibles Feld verweist strikt auf den kausalen Teilnahmeeffekt (nie auf den direkten Einladungseffekt!)
        "true_late_pp": round(100.0 * true_treat_late, 4) if true_treat_late is not None else None,
        "wald_identity_ratio_pp": round(100.0 * (itt_y / first_stage_true), 4) if abs(first_stage_true) > 1e-9 else None,
        "complier_baseline_dropout_y0_pct": round(100.0 * float(np.mean(y0[compliers])), 3) if has_compliers else None,
        "complier_direct_only_dropout_pct": round(100.0 * float(np.mean(y_dir[compliers])), 3) if (has_compliers and df_direct is not None) else None,
        "complier_treated_dropout_y1_pct": round(100.0 * float(np.mean(y1[compliers])), 3) if has_compliers else None,
        "always_taker_dropout_pct": round(100.0 * float(np.mean(y0[always_takers])), 3) if np.any(always_takers) else None,
        "never_taker_dropout_pct": round(100.0 * float(np.mean(y0[never_takers])), 3) if np.any(never_takers) else None,
        "observed_dropout_only": {
            "endpoint": "y_observed_dropout",
            "dropout_rate_z0_pct": round(100.0 * float(np.mean(y0_obs_only)), 3),
            "dropout_rate_z1_pct": round(100.0 * float(np.mean(y1_obs_only)), 3),
            "true_itt_pp": round(100.0 * itt_y_obs_only, 4),
            "complier_assignment_effect_pp": round(100.0 * complier_assign_obs_only, 4) if complier_assign_obs_only is not None else None,
            "true_treatment_late_pp": round(100.0 * true_treat_late_obs_only, 4) if true_treat_late_obs_only is not None else None,
        },
        "endpoint_3state_counts": {
            "world_z0": _summarize_iv_3state(df_z0, include_by_z=False),
            "world_z1": _summarize_iv_3state(df_z1, include_by_z=False),
            "world_obs": _summarize_iv_3state(df_obs, include_by_z=True),
        },
    }
    return df_obs, ground_truth


def _hc1_2sls_checked(
    Z_mat: np.ndarray,
    X_endog: np.ndarray,
    y: np.ndarray,
    cond_max: float = 1e10,
) -> Tuple[Optional[np.ndarray], Optional[np.ndarray], bool, str, float]:
    """
    Linearer 2SLS-Schätzer mit HC1-Standardfehlern und expliziter Rang-/Konditionsprüfung.
    Gibt bei Nicht-Identifikation `(None, None, False, reason, cond_num)` zurück statt einer
    stillen Pseudoinversen-Zahl (Zero-Imputation-Policy).
    """
    n, k = X_endog.shape
    m = Z_mat.shape[1]
    if n <= k or m < k:
        return None, None, False, "insufficient_observations_or_instruments", float("inf")
    if not (np.all(np.isfinite(Z_mat)) and np.all(np.isfinite(X_endog)) and np.all(np.isfinite(y))):
        return None, None, False, "non_finite_design_matrix", float("inf")

    if int(np.linalg.matrix_rank(Z_mat)) < m:
        return None, None, False, "instrument_matrix_rank_deficient", float("inf")
    ZtZ = Z_mat.T @ Z_mat
    cond_z = float(np.linalg.cond(ZtZ))
    if not np.isfinite(cond_z) or cond_z > cond_max:
        return None, None, False, "instrument_matrix_ill_conditioned", cond_z

    try:
        P_Z_X = Z_mat @ np.linalg.solve(ZtZ, Z_mat.T @ X_endog)
    except np.linalg.LinAlgError:
        return None, None, False, "instrument_projection_singular", float("inf")

    if int(np.linalg.matrix_rank(P_Z_X)) < k:
        return None, None, False, "projected_design_rank_deficient", float("inf")
    cond_pzx = float(np.linalg.cond(P_Z_X))
    if not np.isfinite(cond_pzx) or cond_pzx > cond_max:
        return None, None, False, "projected_design_ill_conditioned", cond_pzx

    PtX = P_Z_X.T @ X_endog
    if int(np.linalg.matrix_rank(PtX)) < k:
        return None, None, False, "second_stage_crossproduct_rank_deficient", cond_pzx
    try:
        bread = np.linalg.inv(PtX)
    except np.linalg.LinAlgError:
        return None, None, False, "second_stage_crossproduct_singular", cond_pzx

    beta = bread @ (P_Z_X.T @ y)
    u = y - X_endog @ beta
    meat = (n / max(n - k, 1)) * ((P_Z_X * (u[:, None] ** 2)).T @ P_Z_X)
    vcov = bread @ meat @ bread.T
    diag_v = np.diag(vcov)
    v_scale = max(float(np.max(np.abs(vcov))), 1.0)
    if not np.all(np.isfinite(diag_v)) or np.any(diag_v < -1e-12 * v_scale):
        return None, None, False, "negative_or_nonfinite_hc1_variance", cond_pzx
    se = np.sqrt(np.maximum(diag_v, 0.0))
    return beta, se, True, "ok", cond_pzx


def _anderson_rubin_ci_1d(
    z: np.ndarray,
    a: np.ndarray,
    y: np.ndarray,
    X_exog: np.ndarray,
    alpha: float = 0.05,
) -> Dict[str, Any]:
    """
    Exaktes, schwach-instrument-robustes HC1-Anderson-Rubin-Konfidenzset (1949) für ein
    einzelnes Instrument `z` und einen einzelnen endogenen Regressor `a` nach FWL-Ausprojektion
    der exogenen Kontrollvariablen `X_exog` (AP 14.2 / E3).

    Invertiert die quadratische Ungleichung:
        (z_tilde^T (y_tilde - beta * a_tilde))^2 <= q * c_n * sum_i z_tilde_i^2 (y_tilde_i - beta * a_tilde_i)^2
    mit `q = chi2.ppf(1 - alpha, df=1)` und HC1-Korrektur `c_n = n / (n - p_exog - 1)`.
    """
    n = len(y)
    p_exog = X_exog.shape[1]
    if n <= p_exog + 1:
        return {
            "ci_type": "not_identified",
            "ci95_pp": None,
            "unbounded_excluded_interval_pp": None,
            "ar_stat_at_beta0": None,
            "ar_p_value_beta0": None,
        }
    if not (np.all(np.isfinite(z)) and np.all(np.isfinite(a)) and np.all(np.isfinite(y)) and np.all(np.isfinite(X_exog))):
        return {
            "ci_type": "not_identified",
            "ci95_pp": None,
            "unbounded_excluded_interval_pp": None,
            "ar_stat_at_beta0": None,
            "ar_p_value_beta0": None,
        }

    # FWL-Ausprojektion von X_exog
    try:
        coef_z, _, _, _ = np.linalg.lstsq(X_exog, z, rcond=None)
        coef_a, _, _, _ = np.linalg.lstsq(X_exog, a, rcond=None)
        coef_y, _, _, _ = np.linalg.lstsq(X_exog, y, rcond=None)
    except np.linalg.LinAlgError:
        return {
            "ci_type": "not_identified",
            "ci95_pp": None,
            "unbounded_excluded_interval_pp": None,
            "ar_stat_at_beta0": None,
            "ar_p_value_beta0": None,
        }

    zt = z - X_exog @ coef_z
    at = a - X_exog @ coef_a
    yt = y - X_exog @ coef_y

    if float(np.dot(zt, zt)) <= 1e-12 or float(np.dot(at, at)) <= 1e-12:
        return {
            "ci_type": "not_identified",
            "ci95_pp": None,
            "unbounded_excluded_interval_pp": None,
            "ar_stat_at_beta0": None,
            "ar_p_value_beta0": None,
        }

    c_n = float(n) / float(n - p_exog - 1)
    q = float(scipy_chi2.ppf(1.0 - alpha, df=1))

    s_zy = float(np.dot(zt, yt))
    s_za = float(np.dot(zt, at))
    zt2 = zt ** 2
    q_yy = float(np.dot(zt2, yt ** 2))
    q_ya = float(np.dot(zt2, yt * at))
    q_aa = float(np.dot(zt2, at ** 2))

    # AR-Test auf H0: beta = 0 (gültig bei beliebiger Instrumentenstärke)
    v0 = c_n * q_yy
    if v0 > 1e-18:
        ar_stat_0 = float((s_zy ** 2) / v0)
        ar_p_0 = float(scipy_chi2.sf(ar_stat_0, df=1))
    else:
        ar_stat_0 = 0.0 if abs(s_zy) <= 1e-12 else None
        ar_p_0 = 1.0 if abs(s_zy) <= 1e-12 else 0.0

    # Quadratische Ungleichung: A_q * beta^2 + B_q * beta + C_q <= 0
    a_q = (s_za ** 2) - q * c_n * q_aa
    b_q = -2.0 * (s_zy * s_za - q * c_n * q_ya)
    c_q = (s_zy ** 2) - q * c_n * q_yy

    disc = (b_q ** 2) - 4.0 * a_q * c_q
    scale_q = max(abs(a_q), abs(b_q), abs(c_q), 1.0)

    ci_type = "entire_real_line"
    ci95_pp: Optional[List[float]] = None
    unbounded_excl_pp: Optional[List[float]] = None

    if a_q > 1e-12 * scale_q:
        if disc < -1e-12 * (scale_q ** 2):
            ci_type = "empty"
        else:
            sqrt_d = float(np.sqrt(max(disc, 0.0)))
            r1 = (-b_q - sqrt_d) / (2.0 * a_q)
            r2 = (-b_q + sqrt_d) / (2.0 * a_q)
            lo, hi = (r1, r2) if r1 <= r2 else (r2, r1)
            ci_type = "bounded_interval"
            ci95_pp = [round(lo * 100.0, 4), round(hi * 100.0, 4)]
    elif a_q < -1e-12 * scale_q:
        if disc <= 1e-12 * (scale_q ** 2):
            ci_type = "entire_real_line"
        else:
            sqrt_d = float(np.sqrt(disc))
            r1 = (-b_q - sqrt_d) / (2.0 * a_q)
            r2 = (-b_q + sqrt_d) / (2.0 * a_q)
            lo, hi = (r1, r2) if r1 <= r2 else (r2, r1)
            ci_type = "unbounded_complement"
            unbounded_excl_pp = [round(lo * 100.0, 4), round(hi * 100.0, 4)]
    else:
        if abs(b_q) <= 1e-12 * scale_q:
            ci_type = "entire_real_line" if c_q <= 0.0 else "empty"
        else:
            ci_type = "unbounded_halfline"

    return {
        "ci_type": ci_type,
        "ci95_pp": ci95_pp,
        "unbounded_excluded_interval_pp": unbounded_excl_pp,
        "ar_stat_at_beta0": round(ar_stat_0, 4) if (ar_stat_0 is not None and np.isfinite(ar_stat_0)) else None,
        "ar_p_value_beta0": round(ar_p_0, 6) if (ar_p_0 is not None and np.isfinite(ar_p_0)) else None,
    }


def estimate_iv_models(
    df_obs: pd.DataFrame,
    n_boot_2sri: int = 120,
    seed: int = 42,
    outcome_col: str = "y_noncompletion_h16",
    allow_legacy_alias: bool = False,
) -> Dict[str, Any]:
    """
    Schätzt Naive Differenz, beobachtbares OLS (`standard`), Wald-IV, 2SLS (`standard`),
    schwach-instrument-robuste Anderson-Rubin-95-%-Konfidenzsets und nichtlineares `2SRI`
    mit expliziter Identifikationsprüfung (`identification_status in {"ok", "weak_instrument", "not_identified"}`).

    Endpunkt-Vertrag (`AP 14.1`):
      - Zugelassen sind ausschließlich `ALLOWED_IV_ENDPOINTS` (`y_noncompletion_h16`, `y_observed_dropout`).
      - Fehlende oder nicht zugelassene Endpunktspalten werfen einen `KeyError` statt still
        auf `y_dropout` zurückzufallen (Legacy-Alias `y_dropout` nur mit `allow_legacy_alias=True`).
    """
    endpoint_alias_used = False
    if outcome_col in df_obs.columns:
        if outcome_col not in ALLOWED_IV_ENDPOINTS:
            if allow_legacy_alias and outcome_col == "y_dropout":
                endpoint_alias_used = True
            else:
                raise KeyError(
                    f"Nicht zugelassener IV-Endpunkt {outcome_col!r}. Erlaubt sind {ALLOWED_IV_ENDPOINTS} "
                    f"(Legacy-Alias 'y_dropout' nur bei allow_legacy_alias=True)."
                )
        eff_y_col = outcome_col
    else:
        if allow_legacy_alias and outcome_col == "y_noncompletion_h16" and "y_dropout" in df_obs.columns:
            eff_y_col = "y_dropout"
            endpoint_alias_used = True
        else:
            raise KeyError(
                f"Angeforderter IV-Endpunkt {outcome_col!r} fehlt in df_obs.columns "
                f"(verfügbar: {sorted(df_obs.columns.tolist())})."
            )

    z = df_obs["z_assigned"].values.astype(float)
    a = df_obs["a_treated"].values.astype(float)
    y = df_obs[eff_y_col].values.astype(float)
    n = len(df_obs)

    sg_dummies = pd.get_dummies(df_obs["studiengang_id"], drop_first=True, dtype=float)
    base_num = df_obs[["hzb_note", "alter", "erwerb_std", "erstakademiker", "migration"]].values.astype(float)
    X_cov_raw = np.column_stack([base_num, sg_dummies.values]) if sg_dummies.shape[1] > 0 else base_num
    # Konstante Kovariatenspalten entfernen, damit kleine Teststichproben keine künstliche Kollinearität erzeugen
    non_const_mask = np.std(X_cov_raw, axis=0) > 1e-12
    X_cov = (
        StandardScaler().fit_transform(X_cov_raw[:, non_const_mask])
        if np.any(non_const_mask)
        else np.empty((n, 0), dtype=float)
    )
    ones = np.ones((n, 1), dtype=float)

    z_var = float(np.var(z)) if n > 1 else 0.0
    a_var = float(np.var(a)) if n > 1 else 0.0
    y_var = float(np.var(y)) if n > 1 else 0.0
    z_sd = float(np.sqrt(max(z_var, 0.0)))
    a_sd = float(np.sqrt(max(a_var, 0.0)))

    # 1. First-Stage-Prüfung & F-Statistik (Cragg-Donald / HC1-robust auf Z; AP 14.2)
    first_stage_coeff_pp: Optional[float] = None
    first_stage_se_pp: Optional[float] = None
    first_stage_f: Optional[float] = None
    first_stage_deterministic = False
    iv_status = "not_identified"
    iv_diag = "uninitialized"

    if z_var <= 1e-12:
        iv_status = "not_identified"
        iv_diag = "constant_instrument_zero_variance"
    elif a_var <= 1e-12:
        iv_status = "not_identified"
        iv_diag = "constant_treatment_zero_variance"
    else:
        Z_fs = np.column_stack([ones, z, X_cov])
        beta_fs, se_fs, fs_ok, fs_reason, _ = _hc1_2sls_checked(Z_fs, Z_fs, a)
        if not fs_ok or beta_fs is None or se_fs is None:
            iv_status = "not_identified"
            iv_diag = f"first_stage_{fs_reason}"
        else:
            b1_fs = float(beta_fs[1])
            se1_fs = float(se_fs[1])
            fs_resid = a - Z_fs @ beta_fs
            fs_resid_rmse = float(np.sqrt(np.mean(fs_resid ** 2)))
            first_stage_coeff_pp = round(b1_fs * 100.0, 3)
            first_stage_se_pp = round(se1_fs * 100.0, 3)
            zero_contrast_tol = 1e-10 * max(a_sd / max(z_sd, 1e-12), 1.0)
            if abs(b1_fs) <= zero_contrast_tol:
                first_stage_f = 0.0 if se1_fs > 1e-14 else None
                iv_status = "not_identified"
                iv_diag = "zero_first_stage_contrast"
            elif se1_fs <= 1e-12 * max(abs(b1_fs), 1.0) or fs_resid_rmse <= 1e-10 * max(a_sd, 1.0):
                # Perfekte / deterministische erste Stufe (z. B. A = Z): maximaler Kontrast, F theoretisch +inf -> null
                first_stage_deterministic = True
                first_stage_f = None
                iv_status = "ok"
                iv_diag = "deterministic_first_stage"
            else:
                first_stage_f = float((b1_fs / se1_fs) ** 2)
                if first_stage_f < 1e-4:
                    iv_status = "not_identified"
                    iv_diag = "degenerate_first_stage_f"
                elif first_stage_f < 10.0:
                    iv_status = "weak_instrument"
                    iv_diag = "first_stage_f_below_10"
                else:
                    iv_status = "ok"
                    iv_diag = "strong_first_stage"

    # 2. Naiver unbereinigter Vergleich (E[Y|A=1] - E[Y|A=0])
    X_naive = np.column_stack([ones, a])
    b_naive, se_naive, naive_ok, naive_reason, _ = (
        _hc1_2sls_checked(X_naive, X_naive, y)
        if a_var > 1e-12
        else (None, None, False, "constant_treatment_zero_variance", float("inf"))
    )

    # 3. Beobachtbares OLS auf Standard-Merkmalen (ohne Instrument Z)
    X_ols = np.column_stack([ones, a, X_cov])
    b_ols, se_ols, ols_ok, ols_reason, _ = (
        _hc1_2sls_checked(X_ols, X_ols, y)
        if a_var > 1e-12
        else (None, None, False, "constant_treatment_zero_variance", float("inf"))
    )

    # 4. Klassischer Wald-IV-Schätzer (2SLS mit Z ohne Kovariaten) + Anderson-Rubin-95-%-Set
    if iv_status != "not_identified":
        Z_wald = np.column_stack([ones, z])
        X_wald = np.column_stack([ones, a])
        b_wald, se_wald, wald_ok, wald_reason, wald_cond = _hc1_2sls_checked(Z_wald, X_wald, y)
    else:
        b_wald, se_wald, wald_ok, wald_reason, wald_cond = None, None, False, iv_diag, float("inf")
    ar_wald = _anderson_rubin_ci_1d(z, a, y, ones)

    # 5. Kovariaten-adjustierter 2SLS-Schätzer (Z + beobachtbare Prä-Treatment-Merkmale X_cov) + AR-Set
    if iv_status != "not_identified":
        Z_2sls = np.column_stack([ones, z, X_cov])
        X_2sls = np.column_stack([ones, a, X_cov])
        b_2sls, se_2sls, tsls_ok, tsls_reason, tsls_cond = _hc1_2sls_checked(Z_2sls, X_2sls, y)
    else:
        b_2sls, se_2sls, tsls_ok, tsls_reason, tsls_cond = None, None, False, iv_diag, float("inf")
    X_exog_2sls = np.column_stack([ones, X_cov]) if X_cov.shape[1] > 0 else ones
    ar_2sls = _anderson_rubin_ci_1d(z, a, y, X_exog_2sls)

    # 6. Two-Stage Residual Inclusion (2SRI, Terza et al., 2008) für binäres Y
    def _fit_2sri_ame(z_v: np.ndarray, a_v: np.ndarray, x_m: np.ndarray, y_v: np.ndarray) -> float:
        fs_features = np.column_stack([z_v, x_m])
        clf_fs = LogisticRegression(C=5.0, max_iter=300, solver="lbfgs").fit(fs_features, a_v.astype(int))
        a_hat = clf_fs.predict_proba(fs_features)[:, 1]
        r_hat = a_v - a_hat

        ss_features = np.column_stack([a_v, r_hat, x_m])
        clf_ss = LogisticRegression(C=5.0, max_iter=300, solver="lbfgs").fit(ss_features, y_v.astype(int))
        X_a1 = np.column_stack([np.ones(len(y_v)), r_hat, x_m])
        X_a0 = np.column_stack([np.zeros(len(y_v)), r_hat, x_m])
        p1 = expit(X_a1 @ clf_ss.coef_[0] + clf_ss.intercept_[0])
        p0 = expit(X_a0 @ clf_ss.coef_[0] + clf_ss.intercept_[0])
        return float(np.mean(p1 - p0))

    ame_2sri: Optional[float] = None
    se_2sri: Optional[float] = None
    tsri_status = iv_status
    tsri_diag = iv_diag
    if first_stage_deterministic:
        tsri_status = "not_applicable"
        tsri_diag = "not_applicable_deterministic_first_stage"
    elif iv_status != "not_identified" and y_var > 1e-12 and len(np.unique(a)) >= 2 and len(np.unique(y)) >= 2:
        ame_2sri = _fit_2sri_ame(z, a, X_cov, y)
        rng_b = np.random.default_rng(seed)
        boot_2sri = []
        for _ in range(max(0, int(n_boot_2sri))):
            idx = rng_b.integers(0, n, size=n)
            if len(np.unique(z[idx])) < 2 or len(np.unique(a[idx])) < 2 or len(np.unique(y[idx])) < 2:
                continue
            boot_2sri.append(_fit_2sri_ame(z[idx], a[idx], X_cov[idx], y[idx]))
        se_2sri = float(np.std(boot_2sri, ddof=1)) if len(boot_2sri) > 1 else None
    else:
        tsri_status = "not_identified"
        if iv_status != "not_identified":
            tsri_diag = "binary_outcome_or_treatment_lacks_two_classes"

    def _pack(
        est: Optional[float],
        se: Optional[float],
        exact_late_match: bool,
        estimand_desc: str,
        id_status: str,
        id_reason: str,
        cond_num: Optional[float] = None,
        anderson_rubin: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if id_status in ("not_identified", "not_applicable") or est is None:
            rec: Dict[str, Any] = {
                "identification_status": id_status if id_status in ("not_identified", "not_applicable") else "not_identified",
                "identification_diagnostic": id_reason,
                "weak_iv_warning": False,
                "projected_condition_number": round(float(cond_num), 2) if (cond_num is not None and np.isfinite(cond_num)) else None,
                "effect_pp": None,
                "se_pp": None,
                "ci95_pp": None,
                "exact_estimand_match_to_complier_late": bool(exact_late_match),
                "estimand": estimand_desc,
            }
            if anderson_rubin is not None:
                rec["anderson_rubin"] = anderson_rubin
            return rec
        est_pp = round(float(est) * 100.0, 4)
        se_pp = round(float(se) * 100.0, 4) if se is not None else None
        ci_pp = (
            [round((float(est) - 1.96 * float(se)) * 100.0, 4), round((float(est) + 1.96 * float(se)) * 100.0, 4)]
            if se is not None
            else None
        )
        rec = {
            "identification_status": id_status,
            "identification_diagnostic": id_reason,
            "weak_iv_warning": bool(id_status == "weak_instrument"),
            "projected_condition_number": round(float(cond_num), 2) if (cond_num is not None and np.isfinite(cond_num)) else None,
            "effect_pp": est_pp,
            "se_pp": se_pp,
            "ci95_pp": ci_pp,
            "exact_estimand_match_to_complier_late": bool(exact_late_match),
            "estimand": estimand_desc,
        }
        if anderson_rubin is not None:
            rec["anderson_rubin"] = anderson_rubin
        return rec

    wald_status = iv_status if wald_ok else "not_identified"
    wald_diag = iv_diag if wald_ok else wald_reason
    tsls_status = iv_status if tsls_ok else "not_identified"
    tsls_diag = iv_diag if tsls_ok else tsls_reason
    if wald_status == "not_identified" and tsls_status == "not_identified":
        iv_status = "not_identified"
        iv_diag = tsls_diag

    return {
        "endpoint": eff_y_col,
        "endpoint_alias_used": endpoint_alias_used,
        "identification_status": iv_status,
        "identification_diagnostic": iv_diag,
        "first_stage_deterministic": first_stage_deterministic,
        "weak_iv_warning": bool(iv_status == "weak_instrument"),
        "first_stage_coeff_pp": first_stage_coeff_pp,
        "first_stage_se_pp": first_stage_se_pp,
        "first_stage_f_stat": round(first_stage_f, 2) if first_stage_f is not None else None,
        "naive_unadjusted_diff": _pack(
            float(b_naive[1]) if (naive_ok and b_naive is not None) else None,
            float(se_naive[1]) if (naive_ok and se_naive is not None) else None,
            False,
            "Unbereinigte Risikodifferenz E[Y|A=1]-E[Y|A=0] (konfundiert durch Krisen-Selbstselektion)",
            "ok" if naive_ok else "not_identified",
            "ok" if naive_ok else naive_reason,
        ),
        "observational_ols_standard": _pack(
            float(b_ols[1]) if (ols_ok and b_ols is not None) else None,
            float(se_ols[1]) if (ols_ok and se_ols is not None) else None,
            False,
            "Bedingte Risikodifferenz auf beobachtbaren Merkmalen X_std (Rest-Confounding durch unbeobachtete soziale Integration)",
            "ok" if ols_ok else "not_identified",
            "ok" if ols_ok else ols_reason,
        ),
        "wald_iv": _pack(
            float(b_wald[1]) if (wald_ok and b_wald is not None) else None,
            float(se_wald[1]) if (wald_ok and se_wald is not None) else None,
            True,
            "Local Average Treatment Effect (LATE) auf den Einladungs-Compliers E[Y(1)-Y(0) | A(1)>A(0)]",
            wald_status,
            wald_diag,
            wald_cond,
            anderson_rubin=ar_wald,
        ),
        "twosls_adjusted": _pack(
            float(b_2sls[1]) if (tsls_ok and b_2sls is not None) else None,
            float(se_2sls[1]) if (tsls_ok and se_2sls is not None) else None,
            True,
            "Kovariaten-präzisierter LATE (2SLS) auf den Einladungs-Compliers",
            tsls_status,
            tsls_diag,
            tsls_cond,
            anderson_rubin=ar_2sls,
        ),
        "twosri_control_function": _pack(
            ame_2sri,
            se_2sri,
            False,
            "Nichtlinearer Control-Function Average Marginal Effect (2SRI, Terza et al. 2008)",
            tsri_status,
            tsri_diag,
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
    # Unter verletzter Ausschlussrestriktion identifiziert Wald/2SLS NICHT mehr den wahren Teilnahme-LATE:
    # Wir weisen explizit `bias = None` und `reference_gap` gegen `true_treatment_late_pp` aus!
    true_treat_excl = gt_excl.get("true_treatment_late_pp")
    for m_k in ("naive_unadjusted_diff", "observational_ols_standard", "wald_iv", "twosls_adjusted", "twosri_control_function"):
        est_excl[m_k]["exact_estimand_match_to_complier_late"] = False
        est_excl[m_k]["bias"] = None
        eff_v = est_excl[m_k].get("effect_pp")
        est_excl[m_k]["reference_gap"] = (
            round(float(eff_v) - float(true_treat_excl), 4)
            if (eff_v is not None and true_treat_excl is not None)
            else None
        )
    for iv_k in ("wald_iv", "twosls_adjusted"):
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
            "regime_note": (
                "Verletzte Ausschlussrestriktion (direkter Effekt Z -> Y von -1.5 pp auf Semester-1-Hazard; "
                "complier_assignment_effect_pp = direct_effect_compliers_pp + true_treatment_late_pp via world_direct_only)"
            ),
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
    n_seeds_mc: int = 100,
    n_students_mc: int = 20000,
    uptake_boost_pp: float = 0.25,
    max_workers: int = 5,
    out_dir: Path = Path("outputs/iv_encouragement_v51"),
    require_clean_code: bool = False,
) -> Dict[str, Any]:
    """
    Führt sowohl den großen Referenzlauf (Default: N=50.000, Seed=99999) als auch eine
    Monte-Carlo-Replikation (Default: R=100 Seeds, N=20.000) für das Encouragement-IV-Design durch
    und beachtet dabei streng den Estimand-Vertrag (`exact_estimand_match`).
    """
    assert_clean_code_if_required(REPO_ROOT, require_clean_code=require_clean_code)
    out_dir = Path(out_dir)
    metrics_dir = out_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    # 1. Referenzlauf (Seed = 99999, verstärkter Einzelkanal-Impuls auf SUP10 zur klaren Signalstärke)
    boost_override = {"support_boost_psychosozial_soz": 0.35, "support_boost_psychosozial_mot": 0.15}
    df_ref, gt_ref = simulate_iv_potential_worlds(
        n_students=n_students_ref,
        population_seed=99999,
        uptake_boost_pp=uptake_boost_pp,
        effect_Channel_boost_override=boost_override,
        parallel_worlds=(max_workers > 1),
    )
    est_ref = estimate_iv_models(df_ref, n_boot_2sri=120, seed=42, outcome_col="y_noncompletion_h16")
    est_ref_obs_only = estimate_iv_models(df_ref, n_boot_2sri=60, seed=42, outcome_col="y_observed_dropout")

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
    valid_records = [r for r in seed_records if r["ground_truth"]["true_treatment_late_pp"] is not None]

    for m_key in ("naive_unadjusted_diff", "observational_ols_standard", "wald_iv", "twosls_adjusted", "twosri_control_function"):
        paired = [
            (r["estimates"][m_key]["effect_pp"], r["ground_truth"]["true_treatment_late_pp"], r["estimates"][m_key]["ci95_pp"])
            for r in valid_records
            if r["estimates"][m_key]["effect_pp"] is not None
        ]
        vals = np.array([p[0] for p in paired], dtype=float)
        true_lates_m = np.array([p[1] for p in paired], dtype=float)
        exact = bool(valid_records[0]["estimates"][m_key]["exact_estimand_match_to_complier_late"]) if valid_records else False
        diffs = vals - true_lates_m

        cov_pct: Optional[float] = None
        k_cov: Optional[int] = None
        n_cov: Optional[int] = None
        cov_cp_ci: Optional[List[float]] = None
        if exact:
            cov_flags = [int(ci[0] <= tr_v <= ci[1]) for _, tr_v, ci in paired if ci is not None]
            if cov_flags:
                k_cov = int(sum(cov_flags))
                n_cov = int(len(cov_flags))
                cov_pct = round(100.0 * float(k_cov) / float(n_cov), 1)
                cov_cp_ci = clopper_pearson_ci95_pct(k_cov, n_cov)

        entry: Dict[str, Any] = {
            "endpoint": "y_noncompletion_h16",
            "exact_estimand_match": exact,
            "estimand": seed_records[0]["estimates"][m_key]["estimand"] if seed_records else "",
            "n_identified_seeds": int(len(paired)),
            "mean_est_pp": round(float(np.mean(vals)), 4) if len(vals) > 0 else None,
            "mean_true_complier_late_pp": round(float(np.mean(true_lates_m)), 4) if len(true_lates_m) > 0 else None,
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
        run_id="iv_encouragement_v58_benchmark",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=cfg_manifest,
        population_seed=99999,
        split_seed=42,
        n_students=n_students_ref,
        data_dir=None,
        project_root=REPO_ROOT,
        require_clean_code=require_clean_code,
        extra={
            "n_seeds_mc": n_seeds_mc,
            "n_students_mc": n_students_mc,
            "target_angebot_id": "SUP10",
            "horizon_sem": REQUIRED_HORIZON_SEM,
        },
    )

    f_vals = [r["estimates"]["first_stage_f_stat"] for r in seed_records if r["estimates"]["first_stage_f_stat"] is not None]
    ref_block = {
        "endpoint": "y_noncompletion_h16",
        "horizon_sem": REQUIRED_HORIZON_SEM,
        "n_students": int(n_students_ref),
        "population_seed": 99999,
        "ground_truth": gt_ref,
        "estimates": est_ref,
        "estimates_observed_dropout_only": est_ref_obs_only,
    }
    mc_block = {
        "endpoint": "y_noncompletion_h16",
        "horizon_sem": REQUIRED_HORIZON_SEM,
        "n_seeds": int(n_seeds_mc),
        "n_students_per_seed": int(n_students_mc),
        "mean_first_stage_f_stat": round(float(np.mean(f_vals)), 2) if f_vals else None,
        "mean_complier_share_pct": round(float(np.mean([r["ground_truth"]["strata_shares_pct"]["compliers"] for r in seed_records])), 3) if seed_records else None,
        "max_defier_share_pct": round(float(np.max([r["ground_truth"]["strata_shares_pct"]["defiers"] for r in seed_records])), 5) if seed_records else None,
        "estimators": mc_summary,
    }

    summary_payload = {
        "endpoint": "y_noncompletion_h16",
        "horizon_sem": REQUIRED_HORIZON_SEM,
        "manifest_path": _rel_posix_or_abs(manifest_p, REPO_ROOT),
        "reference_run": ref_block,
        "multiseed": mc_block,
        # Übergangs-Aliase für rückwärtskompatible @prov-Pfade bis zum vollständigen V5.6-Report-Switch
        "reference_run_N50k": ref_block,
        "multiseed_ademp_R20": mc_block,
        "stress_regimes": stress_regimes,
    }
    out_json = metrics_dir / "iv_encouragement_summary.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary_payload, f, indent=2, ensure_ascii=False)
    return summary_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="DeepSupport V5.8 Encouragement-IV Benchmark (Z -> A -> Y)")
    parser.add_argument("--n_students_ref", type=int, default=50000)
    parser.add_argument("--n_seeds_mc", type=int, default=100)
    parser.add_argument("--n_students_mc", type=int, default=20000)
    parser.add_argument("--max_workers", type=int, default=5)
    parser.add_argument("--out_dir", type=str, default="outputs/iv_encouragement_v51")
    parser.add_argument(
        "--require_clean_code",
        action="store_true",
        help="Bricht ab, falls im Repository uncommittete Änderungen in src/, scripts/ oder pyproject.toml vorliegen.",
    )
    args = parser.parse_args()

    res = run_iv_encouragement_benchmark(
        n_students_ref=args.n_students_ref,
        n_seeds_mc=args.n_seeds_mc,
        n_students_mc=args.n_students_mc,
        max_workers=args.max_workers,
        out_dir=Path(args.out_dir),
        require_clean_code=bool(args.require_clean_code),
    )
    ref_gt = res["reference_run"]["ground_truth"]
    ref_est = res["reference_run"]["estimates"]
    def _fmt(v: Optional[float]) -> str:
        return f"{v:+.2f} pp" if v is not None else "null (nicht identifiziert)"

    print("=" * 84)
    print("  ENCOURAGEMENT-IV BENCHMARK (Z -> A -> Y, SUP10 PSYCHOSOZIAL) ABGESCHLOSSEN")
    print(f"  Complier-Anteil : {ref_gt['strata_shares_pct']['compliers']:.2f}% | Defiers: {ref_gt['strata_shares_pct']['defiers']:.4f}%")
    print(f"  First-Stage F   : {ref_est['first_stage_f_stat'] if ref_est['first_stage_f_stat'] is not None else 'null'}")
    print(f"  Wahrer LATE     : {_fmt(ref_gt['true_treatment_late_pp'])}")
    print(f"  Naiv (A=1 vs 0) : {_fmt(ref_est['naive_unadjusted_diff']['effect_pp'])}")
    print(f"  OLS (standard)  : {_fmt(ref_est['observational_ols_standard']['effect_pp'])}")
    print(f"  Wald-IV         : {_fmt(ref_est['wald_iv']['effect_pp'])}")
    print(f"  2SLS (adjusted) : {_fmt(ref_est['twosls_adjusted']['effect_pp'])}")
    print("=" * 84)


if __name__ == "__main__":
    main()
