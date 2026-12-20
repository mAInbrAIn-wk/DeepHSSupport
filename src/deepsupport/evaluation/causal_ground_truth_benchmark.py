"""
Unified Counterfactual Ground-Truth Benchmark & Policy Targeting Suite (DeepSupport V5).
=======================================================================================
Verknüpft die kontrafaktischen Parallelwelten (Universen A–H) konsistent mit den
Produktions-Kausalschätzern und evaluiert zwei zeitlich wohldefinierte Allokations-Horizonte:

1. Exakte Simulator-Ground-Truth & Principal Stratification (Frangakis & Rubin, 2002):
   - Population Macro-RR / ARR (Knockout A vs. C/D/E, Stand-Alone F/G/H vs. B)
   - Subgruppen-ATT auf tatsächlichen Nutzern
   - 4-Strata-Übergangsmatrix (`Always-Graduates`, `Rescued Compliers`, `Always-Dropouts`,
     `Overload-Defiers`) inkl. gepaarter Verweildauerdifferenz ΔT_i = T_i(A) - T_i(B).
2. Harmonisierter Schätzer-Benchmark mit explizitem Estimand-Steckbrief pro Zeile:
   - Naive Unadjustierte Assoziation (Confounding by Indication)
   - Extended Cox (`PHReg(..., strata=t_stop)`, gedämpftes Newton-Raphson wie `extended_cox.py`)
   - Longitudinales Robins-2000 MSM / IPTW (`cumsum(log w_t)` inkl. `_cum_A_prev` & Co-Treatments)
   - Cross-Fitted Multivariates Robinson DML (`ATE_step_pp` & kontrafaktisches `RR_step_cf` für
     binäres Treatment und Dosis, niemals als Cox-HR umetikettiert!)
   - Out-of-Sample Step-Standardized G-Computation (`RR_step` & `ATE_step_pp`)
3. Beide zeitkonsistenten Policy-Targeting-Experimente (mit gepaarten Bootstrap-95%-KIs):
   - Experiment 3A (`t0_enrollment`): Präventive Vergabe vor Semester 1 (X_{i,0} -> Y_i(A) vs. Y_i(B)).
   - Experiment 3B (`t2_branched_landmark`): Reaktive Vergabe Ende Semester 2 auf aktiven Studierenden
     (`T_i > 2`) gegen die echte Verzweigungs-Simulation `Y_i(A_{>2})` vs. `Y_i(B_{>2})`.
   - Strategien: `random_lottery`, `admin_rule_2var` (Praxis-Baseline), `ml_risk_score`,
     `t_learner_cate`, `dr_aipw_cate` (5-Fold Cross-Fitted Doubly-Robust AIPW),
     `oracle_risk_score` (demonstriert die Lost-Causes-Schranke) vs. `oracle_true_cate`.
"""

from __future__ import annotations

import copy
import json
import os
import sys
import time
import warnings
from datetime import date

warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*", category=UserWarning)
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from statsmodels.duration.hazard_regression import PHReg, PHRegResults
from statsmodels.genmod import families as sm_families
from statsmodels.genmod.generalized_linear_model import GLM as sm_GLM
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, StratifiedKFold
from sklearn.preprocessing import StandardScaler

SRC_DIR = Path(__file__).resolve().parents[2]
if __package__ in (None, "") and str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.config import CONFIG
import deepsupport.data_engine.feature_builder as fb
from deepsupport.evaluation.allocation import (
    allocate_under_hour_budget,
    compute_prospective_hour_budget,
    evaluate_hour_allocation,
)
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    prov_val,
    read_package_version,
    write_run_manifest,
)
from deepsupport.simulation.export import (
    ENDPOINT_OBSERVED_DROPOUT,
    ENDPOINT_PRIMARY,
    derive_three_state_endpoints,
)
from deepsupport.evaluation.alignment import (
    assert_aligned_student_ids as _assert_aligned_student_ids,
    assert_unique_student_ids as _assert_unique_student_ids,
)
from deepsupport.simulation.sensitivity_grid import (
    compute_exante_conditional_oracle_t2,
    get_or_create_validated_branched_landmark,
    simulate_branched_landmark_universes,
)


TREATMENT_COLS = ["fach_supp_count", "uebf_supp_count", "psych_supp_count"]
DIMS = ["fachlich", "ueberfachlich", "psychosozial"]


# =============================================================================
# 1. Parallelwelten-Lader, Principal Stratification & Simulator-Ground-Truth
#    (ID-Verträge `_assert_unique_student_ids` / `_assert_aligned_student_ids`
#     werden zentral aus `deepsupport.evaluation.alignment` re-exportiert.)
# =============================================================================


def load_universe_outcomes(scenario_dir: Path) -> Dict[str, pd.DataFrame]:
    """Lädt die Abschluss- und Abbruch-Outcomes aller vorhandenen Parallelwelten eines Szenarios mit strikter ID-Prüfung."""
    universes: Dict[str, pd.DataFrame] = {}
    anchor_key: Optional[str] = None
    for u in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "B_t2"]:
        u_dir = scenario_dir / f"universe_{u}"
        if not u_dir.exists():
            continue
        ab_path = u_dir / "abschluesse.csv"
        if not ab_path.exists():
            ab_path = u_dir / "agg_abschluesse.csv"
        if not ab_path.exists():
            continue
        df_ab = _assert_unique_student_ids(pd.read_csv(ab_path), f"universe_{u}/{ab_path.name}")
        if anchor_key is None:
            anchor_key = u
        else:
            _assert_aligned_student_ids(
                universes[anchor_key], df_ab, f"universe_{anchor_key}", f"universe_{u}"
            )
        ep_df = derive_three_state_endpoints(df_ab["status"])
        for col in ep_df.columns:
            df_ab[col] = ep_df[col].values
        df_ab["dropout"] = df_ab["y_noncompletion_h16"].astype(int)
        universes[u] = df_ab
    return universes


def compute_principal_stratification(
    df_a: pd.DataFrame,
    df_b: pd.DataFrame,
    outcome_col: str = "dropout",
) -> Dict[str, Any]:
    """
    Zerlegt die Kohorte exakt in die vier kontrafaktischen Principal Strata (Frangakis & Rubin, 2002)
    zwischen Welt A (Support verfügbar) und Welt B (kein Support) und berechnet die gepaarte
    individuelle Verweildauerdifferenz ΔT_i = T_i(A) - T_i(B).
    """
    eff_col_a = outcome_col if outcome_col in df_a.columns else "dropout"
    eff_col_b = outcome_col if outcome_col in df_b.columns else "dropout"
    ep_tag = ENDPOINT_OBSERVED_DROPOUT if outcome_col == ENDPOINT_OBSERVED_DROPOUT else ENDPOINT_PRIMARY
    _assert_aligned_student_ids(df_a, df_b, "Welt A (Principal Stratification)", "Welt B (Principal Stratification)")
    m = pd.merge(
        df_a[["studierenden_id", eff_col_a, "studiendauer_semester"]].rename(columns={eff_col_a: "y_eval"}),
        df_b[["studierenden_id", eff_col_b, "studiendauer_semester"]].rename(columns={eff_col_b: "y_eval"}),
        on="studierenden_id",
        how="inner",
        validate="one_to_one",
        suffixes=("_A", "_B"),
    )
    n_total = len(m)
    ya = m["y_eval_A"].values.astype(int)
    yb = m["y_eval_B"].values.astype(int)
    ta = m["studiendauer_semester_A"].values.astype(float)
    tb = m["studiendauer_semester_B"].values.astype(float)

    strata_masks = {
        "always_graduates": (yb == 0) & (ya == 0),
        "rescued_compliers": (yb == 1) & (ya == 0),
        "always_dropouts": (yb == 1) & (ya == 1),
        "harmed_defiers": (yb == 0) & (ya == 1),
    }

    strata_stats: Dict[str, Any] = {}
    for s_name, mask in strata_masks.items():
        cnt = int(np.sum(mask))
        if cnt > 0:
            diff_t = ta[mask] - tb[mask]
            se_diff = float(np.std(diff_t, ddof=1) / np.sqrt(cnt)) if cnt > 1 else None
            mean_d = float(np.mean(diff_t))
            strata_stats[s_name] = {
                "n": cnt,
                "share_pct": round(100.0 * cnt / float(n_total), 3) if n_total > 0 else None,
                "mean_duration_A": round(float(np.mean(ta[mask])), 4),
                "mean_duration_B": round(float(np.mean(tb[mask])), 4),
                "mean_delta_A_minus_B": round(mean_d, 4),
                "ci95_delta_low": round(mean_d - 1.96 * se_diff, 4) if se_diff is not None else None,
                "ci95_delta_high": round(mean_d + 1.96 * se_diff, 4) if se_diff is not None else None,
            }
        else:
            strata_stats[s_name] = {
                "n": 0,
                "share_pct": 0.0 if n_total > 0 else None,
                "mean_duration_A": None,
                "mean_duration_B": None,
                "mean_delta_A_minus_B": None,
                "ci95_delta_low": None,
                "ci95_delta_high": None,
            }

    naive_drop_a = float(np.mean(ta[ya == 1])) if np.any(ya == 1) else None
    naive_drop_b = float(np.mean(tb[yb == 1])) if np.any(yb == 1) else None

    outcome_response_types = {
        "immune": strata_stats["always_graduates"],
        "helped": strata_stats["rescued_compliers"],
        "doomed": strata_stats["always_dropouts"],
        "hurt": strata_stats["harmed_defiers"],
    }

    return {
        "endpoint": ep_tag,
        "terminology_note": (
            "Outcome-Response-Typen nach Greenland & Robins (1986): immune (Y(A)=0,Y(B)=0), "
            "helped (Y(A)=0,Y(B)=1), doomed (Y(A)=1,Y(B)=1), hurt (Y(A)=1,Y(B)=0). "
            "Nicht zu verwechseln mit instrumentellen Compliance-Strata (Complier/Defier)."
        ),
        "n_total": int(n_total),
        "sum_strata_check": int(sum(v["n"] for v in strata_stats.values())),
        "naive_unstratified_dropout_duration_A": round(naive_drop_a, 4) if naive_drop_a is not None else None,
        "naive_unstratified_dropout_duration_B": round(naive_drop_b, 4) if naive_drop_b is not None else None,
        "naive_unstratified_diff_A_minus_B": (
            round(naive_drop_a - naive_drop_b, 4)
            if (naive_drop_a is not None and naive_drop_b is not None)
            else None
        ),
        "outcome_response_types": outcome_response_types,
        "strata": strata_stats,
        "_deprecated_compat_strata_names": {
            "always_graduates": "immune",
            "rescued_compliers": "helped",
            "always_dropouts": "doomed",
            "harmed_defiers": "hurt",
        },
    }


def compute_simulator_ground_truth(
    scenario_dir: Path, universes: Dict[str, pd.DataFrame]
) -> Dict[str, Any]:
    """Berechnet alle kontrafaktischen Ground-Truth-Kontraste + Principal Stratification."""
    rate = {u: float(df["dropout"].mean()) for u, df in universes.items()}
    mean_dur = {u: float(df["studiendauer_semester"].mean()) for u, df in universes.items()}
    # Personen-Semester-Inzidenzrate (Ereignisquote / mittlere Verweildauer; kein Cox-Hazard-Ratio!)
    person_sem_incidence = {u: rate[u] / max(mean_dur[u], 1e-9) for u in universes}

    def _ratio(u_num: str, u_den: str, src: Dict[str, float]) -> Optional[float]:
        if u_num in src and u_den in src and src[u_den] > 0:
            return float(src[u_num] / src[u_den])
        return None

    def _diff_pp(u_ref: str, u_int: str) -> Optional[float]:
        if u_ref in rate and u_int in rate:
            return float((rate[u_ref] - rate[u_int]) * 100.0)
        return None

    knockout_rr = {
        "fachlich": _ratio("A", "C", rate),
        "ueberfachlich": _ratio("A", "D", rate),
        "psychosozial": _ratio("A", "E", rate),
        "total_A_vs_B": _ratio("A", "B", rate),
    }
    knockout_arr_pp = {
        "fachlich": _diff_pp("C", "A"),
        "ueberfachlich": _diff_pp("D", "A"),
        "psychosozial": _diff_pp("E", "A"),
        "total_A_vs_B": _diff_pp("B", "A"),
    }
    standalone_rr = {
        "fachlich": _ratio("F", "B", rate),
        "ueberfachlich": _ratio("G", "B", rate),
        "psychosozial": _ratio("H", "B", rate),
    }
    standalone_arr_pp = {
        "fachlich": _diff_pp("B", "F"),
        "ueberfachlich": _diff_pp("B", "G"),
        "psychosozial": _diff_pp("B", "H"),
    }
    # Personen-Semester-Inzidenzratenverhältnis (IRR = [Quote_1 / Dauer_1] / [Quote_0 / Dauer_0]);
    # historische Schlüssel `knockout_hr_macro` / `standalone_hr_macro` bleiben als abwärtskompatible Aliase erhalten.
    knockout_irr_person_sem = {
        "fachlich": _ratio("A", "C", person_sem_incidence),
        "ueberfachlich": _ratio("A", "D", person_sem_incidence),
        "psychosozial": _ratio("A", "E", person_sem_incidence),
        "total_A_vs_B": _ratio("A", "B", person_sem_incidence),
    }
    standalone_irr_person_sem = {
        "fachlich": _ratio("F", "B", person_sem_incidence),
        "ueberfachlich": _ratio("G", "B", person_sem_incidence),
        "psychosozial": _ratio("H", "B", person_sem_incidence),
    }
    knockout_hr_macro = dict(knockout_irr_person_sem)
    standalone_hr_macro = dict(standalone_irr_person_sem)

    att_knockout_rr: Dict[str, Optional[float]] = {d: None for d in DIMS}
    att_knockout_hr: Dict[str, Optional[float]] = {d: None for d in DIMS}
    att_standalone_rr: Dict[str, Optional[float]] = {d: None for d in DIMS}
    att_users_count: Dict[str, int] = {d: 0 for d in DIMS}

    st_a_path = scenario_dir / "universe_A" / "support_teilnahmen.csv"
    sa_a_path = scenario_dir / "universe_A" / "support_angebote.csv"
    if "A" in universes and st_a_path.exists() and sa_a_path.exists():
        df_st_a = pd.read_csv(st_a_path)
        df_sa = pd.read_csv(sa_a_path)
        if not df_st_a.empty:
            df_st_a = df_st_a.merge(df_sa[["angebot_id", "typ"]], on="angebot_id", how="left")
            knockout_map = {"fachlich": "C", "ueberfachlich": "D", "psychosozial": "E"}
            standalone_map = {"fachlich": "F", "ueberfachlich": "G", "psychosozial": "H"}

            u_by_id = {
                uk: _assert_unique_student_ids(udf, f"universe_{uk}").set_index("studierenden_id")
                for uk, udf in universes.items()
            }
            a_idx_df = u_by_id["A"]
            for dim in DIMS:
                raw_uids = df_st_a.loc[df_st_a["typ"] == dim, "studierenden_id"].unique()
                valid_uids = a_idx_df.index.intersection(raw_uids)
                att_users_count[dim] = int(len(valid_uids))
                if att_users_count[dim] == 0:
                    continue

                r_a_tr = float(a_idx_df.loc[valid_uids, "dropout"].mean())
                t_a_tr = float(a_idx_df.loc[valid_uids, "studiendauer_semester"].mean())

                u_ko = knockout_map[dim]
                if u_ko in u_by_id:
                    ko_uids = u_by_id[u_ko].index.intersection(valid_uids)
                    if len(ko_uids) > 0:
                        r_ko = float(u_by_id[u_ko].loc[ko_uids, "dropout"].mean())
                        t_ko = float(u_by_id[u_ko].loc[ko_uids, "studiendauer_semester"].mean())
                        r_a_ko = float(a_idx_df.loc[ko_uids, "dropout"].mean())
                        t_a_ko = float(a_idx_df.loc[ko_uids, "studiendauer_semester"].mean())
                        att_knockout_rr[dim] = (r_a_ko / r_ko) if r_ko > 1e-12 else None
                        irr_ko = (r_ko / t_ko) if t_ko > 1e-12 else 0.0
                        irr_a = (r_a_ko / t_a_ko) if t_a_ko > 1e-12 else 0.0
                        att_knockout_hr[dim] = (irr_a / irr_ko) if irr_ko > 1e-12 else None

                u_sa = standalone_map[dim]
                if u_sa in u_by_id and "B" in u_by_id:
                    sa_uids = u_by_id[u_sa].index.intersection(u_by_id["B"].index).intersection(valid_uids)
                    if len(sa_uids) > 0:
                        r_sa = float(u_by_id[u_sa].loc[sa_uids, "dropout"].mean())
                        r_b = float(u_by_id["B"].loc[sa_uids, "dropout"].mean())
                        att_standalone_rr[dim] = (r_sa / r_b) if r_b > 1e-12 else None

    principal_strata = (
        compute_principal_stratification(universes["A"], universes["B"])
        if ("A" in universes and "B" in universes)
        else None
    )

    rct_volume_decomposition = None
    if "I" in universes and "A" in universes and "B" in universes:
        rct_volume_decomposition = {
            "dropout_rate_A_self_selected": rate["A"],
            "dropout_rate_I_rct_volume_matched": rate["I"],
            "dropout_rate_B_no_support": rate["B"],
            "total_arr_A_vs_B_pp": _diff_pp("B", "A"),
            "pure_volume_arr_I_vs_B_pp": _diff_pp("B", "I"),
            "self_selection_allocation_gain_A_vs_I_pp": _diff_pp("I", "A"),
            "pure_volume_rr_I_vs_B": _ratio("I", "B", rate),
        }

    status_breakdown: Dict[str, Dict[str, Any]] = {}
    three_state_breakdown: Dict[str, Dict[str, Any]] = {}
    for u_s, u_df in universes.items():
        if "status" in u_df.columns:
            s_clean = u_df["status"].astype(str).str.strip().str.lower()
            n_u = int(len(s_clean))
            denom = float(n_u) if n_u > 0 else None
            status_breakdown[u_s] = {
                st_k: {
                    "n": int((s_clean == st_k).sum()),
                    "pct": round(100.0 * float((s_clean == st_k).sum()) / denom, 3) if denom is not None else None,
                }
                for st_k in ("abgeschlossen", "abgebrochen", "exmatrikuliert", "zeitueberschreitung")
            }
            ep_u = derive_three_state_endpoints(u_df["status"]) if "is_abschluss" not in u_df.columns else u_df
            n_grad = int(ep_u["is_abschluss"].sum())
            n_obs = int(ep_u["y_observed_dropout"].sum())
            n_act = int(ep_u["is_active_at_horizon"].sum())
            if n_grad + n_obs + n_act != n_u:
                raise AssertionError(
                    f"3-Zustands-Summenverletzung in Welt {u_s}: {n_grad} + {n_obs} + {n_act} != {n_u}"
                )
            three_state_breakdown[u_s] = {
                "n_total": n_u,
                "sum_check": int(n_grad + n_obs + n_act),
                "abschluss": {"n": n_grad, "pct": round(100.0 * n_grad / denom, 3) if denom is not None else None},
                "beobachteter_abbruch": {"n": n_obs, "pct": round(100.0 * n_obs / denom, 3) if denom is not None else None},
                "aktiv_am_horizont": {"n": n_act, "pct": round(100.0 * n_act / denom, 3) if denom is not None else None},
            }

    obs_rate = {
        u: float(df["y_observed_dropout"].mean())
        for u, df in universes.items()
        if "y_observed_dropout" in df.columns
    }

    def _obs_diff_pp(u_ref: str, u_int: str) -> Optional[float]:
        if u_ref in obs_rate and u_int in obs_rate:
            return float((obs_rate[u_ref] - obs_rate[u_int]) * 100.0)
        return None

    # AP 19.3: Explizite Zählidentitäten zwischen Drei-Zustands-Zählung und beiden Endpunktraten verifizieren
    endpoint_counting_identities: Dict[str, Any] = {
        "primary_noncompletion_h16": {
            "field": "noncompletion_rates_h16",
            "formula": "(beobachteter_abbruch.n + aktiv_am_horizont.n) / n_total",
            "all_universes_verified": True,
            "max_abs_diff": 0.0,
        },
        "secondary_observed_dropout": {
            "field": "observed_dropout_sensitivity.observed_dropout_rates",
            "formula": "beobachteter_abbruch.n / n_total",
            "all_universes_verified": True,
            "max_abs_diff": 0.0,
        },
    }
    max_diff_nc = 0.0
    max_diff_obs = 0.0
    for u, ts in three_state_breakdown.items():
        n_tot = int(ts["n_total"])
        if n_tot <= 0:
            continue
        exp_nc = float(ts["beobachteter_abbruch"]["n"] + ts["aktiv_am_horizont"]["n"]) / float(n_tot)
        exp_obs = float(ts["beobachteter_abbruch"]["n"]) / float(n_tot)
        diff_nc = abs(float(rate[u]) - exp_nc)
        if diff_nc > 1e-12:
            raise AssertionError(
                f"Zählidentität verletzt für noncompletion_rates_h16[{u!r}]: {rate[u]} != {exp_nc}"
            )
        max_diff_nc = max(max_diff_nc, diff_nc)
        if u in obs_rate:
            diff_obs = abs(float(obs_rate[u]) - exp_obs)
            if diff_obs > 1e-12:
                raise AssertionError(
                    f"Zählidentität verletzt für observed_dropout_rates[{u!r}]: {obs_rate[u]} != {exp_obs}"
                )
            max_diff_obs = max(max_diff_obs, diff_obs)
    endpoint_counting_identities["primary_noncompletion_h16"]["max_abs_diff"] = round(max_diff_nc, 15)
    endpoint_counting_identities["secondary_observed_dropout"]["max_abs_diff"] = round(max_diff_obs, 15)

    estimand_contract = {
        "population": "Alle immatrikulierten Studierenden der synchronisierten Parallelwelten-Kohorte (t0 = 0)",
        "intervention": "Institutioneller Zugang zu freiwilliger Studienunterstützung (Welt A / Teilwelten C–I) vs. kein Support (Welt B)",
        "comparison": "Kontrafaktischer Parallelwelten-Kontrast auf identischen latenten Individuen (Common Random Numbers)",
        "horizon": "16 Fachsemester (fest; drei disjunkte Endzustände: abschluss, beobachteter_abbruch, aktiv_am_horizont)",
        "unit_and_sign": {
            "noncompletion_rates_h16": "Anteil in [0, 1] (Nicht-Abschluss inkl. am Horizont Aktiver)",
            "knockout_arr_pp": "Prozentpunkte (B - A bzw. Knockout - A); positiv = Schutzwirkung",
            "knockout_rr": "Risikoverhältnis (A / B bzw. A / Knockout); < 1,0 = Schutzwirkung",
        },
    }

    observed_dropout_sensitivity = {
        "endpoint": ENDPOINT_OBSERVED_DROPOUT,
        "observed_dropout_rates": obs_rate,
        "_deprecated_compat_aliases": {
            "dropout_rates": obs_rate,
            "maps_to": "observed_dropout_rates",
            "note": "Entfernter Top-Level-Alias (AP 19.3): Bitte ausschließlich `observed_dropout_rates` verwenden.",
        },
        "knockout_rr": {
            "fachlich": _ratio("A", "C", obs_rate),
            "ueberfachlich": _ratio("A", "D", obs_rate),
            "psychosozial": _ratio("A", "E", obs_rate),
            "total_A_vs_B": _ratio("A", "B", obs_rate),
        },
        "knockout_arr_pp": {
            "fachlich": _obs_diff_pp("C", "A"),
            "ueberfachlich": _obs_diff_pp("D", "A"),
            "psychosozial": _obs_diff_pp("E", "A"),
            "total_A_vs_B": _obs_diff_pp("B", "A"),
        },
        "rct_volume_control_I_decomposition": (
            {
                "dropout_rate_A_self_selected": obs_rate["A"],
                "dropout_rate_I_rct_volume_matched": obs_rate["I"],
                "dropout_rate_B_no_support": obs_rate["B"],
                "total_arr_A_vs_B_pp": _obs_diff_pp("B", "A"),
                "pure_volume_arr_I_vs_B_pp": _obs_diff_pp("B", "I"),
                "self_selection_allocation_gain_A_vs_I_pp": _obs_diff_pp("I", "A"),
            }
            if ("I" in obs_rate and "A" in obs_rate and "B" in obs_rate)
            else None
        ),
        "principal_stratification_A_vs_B": (
            compute_principal_stratification(universes["A"], universes["B"], outcome_col=ENDPOINT_OBSERVED_DROPOUT)
            if ("A" in universes and "B" in universes and "y_observed_dropout" in universes["A"].columns)
            else None
        ),
    }

    return {
        "endpoint": ENDPOINT_PRIMARY,
        "estimand_contract": estimand_contract,
        "noncompletion_rates_h16": rate,
        "endpoint_counting_identities": endpoint_counting_identities,
        "_deprecated_compat_aliases": {
            "dropout_rates": rate,
            "maps_to": "noncompletion_rates_h16",
            "note": (
                "Entfernter Top-Level-Alias (AP 19.3): `noncompletion_rates_h16` zählt Nicht-Abschluss bis Sem. 16 "
                "(beobachteter_abbruch + aktiv_am_horizont); für rein beobachteten Abbruch bitte "
                "`observed_dropout_sensitivity.observed_dropout_rates` verwenden."
            ),
        },
        "status_breakdown": status_breakdown,
        "three_state_breakdown": three_state_breakdown,
        "observed_dropout_sensitivity": observed_dropout_sensitivity,
        "mean_durations": mean_dur,
        "knockout_rr": knockout_rr,
        "knockout_arr_pp": knockout_arr_pp,
        "knockout_irr_person_sem": knockout_irr_person_sem,
        "knockout_hr_macro": knockout_hr_macro,
        "standalone_rr": standalone_rr,
        "standalone_arr_pp": standalone_arr_pp,
        "standalone_irr_person_sem": standalone_irr_person_sem,
        "standalone_hr_macro": standalone_hr_macro,
        "att_users_count": att_users_count,
        "att_knockout_rr": att_knockout_rr,
        "att_knockout_hr": att_knockout_hr,
        "att_knockout_irr_person_sem": dict(att_knockout_hr),
        "att_standalone_rr": att_standalone_rr,
        "principal_stratification_A_vs_B": principal_strata,
        "rct_volume_control_I_decomposition": rct_volume_decomposition,
    }


# =============================================================================
# 2. Harmonisierte Kausalschätzer mit Estimand-Steckbriefen
# =============================================================================

def _fit_phreg_damped_newton(train_df: pd.DataFrame, valid_cols: List[str], target_col: str = "event"):
    """Exakt derselbe gedämpfte Newton-Raphson-PHReg-Löser (`strata=t_stop`) wie in `extended_cox.py`."""
    pure_time = {"is_first_semester", "first_sem_indicator", "fachsemester", "t_start", "t_stop"}
    cols = [c for c in valid_cols if c in train_df.columns and c not in pure_time and train_df[c].nunique(dropna=True) > 1]
    formel = f"t_stop ~ {' + '.join(cols)}"
    cox_mod = PHReg.from_formula(
        formula=formel,
        data=train_df,
        status=train_df[target_col].values,
        strata=train_df["t_stop"].values,
        ties="breslow",
    )
    p = np.zeros(len(cox_mod.exog_names), dtype=float)
    for _ in range(30):
        ll0 = cox_mod.breslow_loglike(p)
        g = cox_mod.breslow_gradient(p)
        h = cox_mod.breslow_hessian(p)
        if np.max(np.abs(g)) < 1e-4:
            break
        step = -np.linalg.solve(h - 1e-4 * np.eye(len(p)), g)
        alpha = 1.0
        while alpha > 1e-6:
            ll_new = cox_mod.breslow_loglike(p + alpha * step)
            if np.isfinite(ll_new) and ll_new > ll0:
                break
            alpha *= 0.5
        p = p + alpha * step
    h_final = cox_mod.breslow_hessian(p)
    cov_params = np.linalg.inv(-h_final + 1e-6 * np.eye(len(p)))
    return PHRegResults(cox_mod, p, cov_params)


def run_causal_estimators_on_panel(
    panel: pd.DataFrame,
    feature_cols: List[str],
    mode: str,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Führt alle harmonisierten Kausalschätzer auf demselben Personen-Semester-Panel aus
    und gibt Punktschätzer, 95-%-Konfidenzintervalle sowie den expliziten Estimand-Steckbrief zurück.
    """
    results: Dict[str, Any] = {}
    treat_present = [c for c in TREATMENT_COLS if c in panel.columns]
    confounders = [c for c in feature_cols if c not in TREATMENT_COLS and c in panel.columns]

    panel = panel.sort_values(["studierenden_id", "t_stop"]).reset_index(drop=True)
    tr_ids, _, te_ids = fb.split_student_ids(panel["studierenden_id"].unique(), seed=seed)
    df_tr = panel[panel["studierenden_id"].isin(tr_ids)].copy().reset_index(drop=True)
    df_te = panel[panel["studierenden_id"].isin(te_ids)].copy().reset_index(drop=True)

    # 1. Naive Unadjustierte Assoziation (Confounding by Indication)
    naive_rr = {}
    naive_diff_pp = {}
    for col, dim in zip(TREATMENT_COLS, DIMS):
        if col not in panel.columns:
            naive_rr[dim], naive_diff_pp[dim] = None, None
            continue
        has_tr = bool(np.any(panel[col] > 0))
        has_ct = bool(np.any(panel[col] == 0))
        if not has_tr or not has_ct:
            naive_rr[dim], naive_diff_pp[dim] = None, None
            continue
        r1 = float(panel.loc[panel[col] > 0, "event"].mean())
        r0 = float(panel.loc[panel[col] == 0, "event"].mean())
        naive_rr[dim] = (r1 / r0) if r0 > 1e-12 else None
        naive_diff_pp[dim] = (r1 - r0) * 100.0
    results["naive_unadjusted"] = {
        **naive_rr,
        "diff_pp": naive_diff_pp,
        "steckbrief": {
            "population": "Beobachtete Personen-Semester",
            "intervention": "A_{it,k} > 0 vs. A_{it,k} = 0 (unbereinigt)",
            "horizon": "1 Semester (t-1 -> t]",
            "scale": "Rohes Schritt-Risikoverhältnis (verzerrt durch Krisen-Selbstselektion)",
        },
    }

    # 2. Extended Cox PHReg (strata=t_stop, unpenalisiertes gedämpftes Newton wie extended_cox.py)
    work_cox = df_tr.copy()
    for c in confounders + treat_present:
        work_cox[c] = work_cox[c].fillna(0.0)
    cox_res = _fit_phreg_damped_newton(work_cox, confounders + treat_present, target_col="event")
    params_s = pd.Series(cox_res.params, index=cox_res.model.exog_names)
    bse_s = pd.Series(cox_res.bse, index=cox_res.model.exog_names)
    cox_hr = {}
    cox_ci = {}
    for col, dim in zip(TREATMENT_COLS, DIMS):
        if col in params_s.index:
            b_val = float(params_s[col])
            se_val = float(bse_s[col])
            cox_hr[dim] = float(np.exp(b_val))
            cox_ci[dim] = [float(np.exp(b_val - 1.96 * se_val)), float(np.exp(b_val + 1.96 * se_val))]
        else:
            cox_hr[dim], cox_ci[dim] = None, None
    results["extended_cox_tvc"] = {
        **cox_hr,
        "ci95": cox_ci,
        "steckbrief": {
            "population": "Semester-Risikoset R_t (Train-Split)",
            "intervention": "+1 Angebot im aktuellen Semester t (bedingt auf L_t, V)",
            "horizon": "1 Semester (t-1 -> t]",
            "scale": "Bedingte diskrete Proportional-Hazard-Ratio (strata=t_stop)",
        },
    }

    # 3. Longitudinales Robins-2000 MSM / IPTW (kumulative Gewichte prod_{s<=t} w_{is} + _cum_A_prev & Co-Treatments)
    candidate_baseline = {
        "hzb_note", "hzb_typ_ord", "migrationshintergrund", "erstakademiker",
        "erwerbstaetigkeit_std", "hidden_zeit_puffer_static",
    }
    base_cols = [c for c in confounders if c in candidate_baseline or c.startswith("stg_")]
    tv_cols = [c for c in confounders if c not in base_cols and c not in ("fachsemester", "is_first_semester", "t_start", "t_stop")]

    sem_dummies = pd.get_dummies(panel["t_stop"].astype(int), prefix="sem", drop_first=True, dtype=float)
    V_mat = StandardScaler().fit_transform(panel[base_cols].fillna(0.0).values) if base_cols else np.zeros((len(panel), 0))
    L_mat = StandardScaler().fit_transform(panel[tv_cols].fillna(0.0).values) if tv_cols else np.zeros((len(panel), 0))

    msm_cll_hr: Dict[str, Optional[float]] = {}
    msm_cll_ci: Dict[str, Optional[List[float]]] = {}
    msm_log_or: Dict[str, Optional[float]] = {}
    msm_weight_diag: Dict[str, Optional[Dict[str, Any]]] = {}
    _, studi_inv = np.unique(panel["studierenden_id"].values, return_inverse=True)
    t_stop_vals = panel["t_stop"].astype(int).values
    unique_t_stops = np.unique(t_stop_vals)

    for col, dim in zip(TREATMENT_COLS, DIMS):
        if col not in panel.columns or panel[col].nunique() < 2:
            msm_cll_hr[dim], msm_cll_ci[dim], msm_log_or[dim], msm_weight_diag[dim] = None, None, None, None
            continue
        a_bin = (panel[col].values > 0).astype(int)
        cum_a_prev = (panel.groupby("studierenden_id")[col].transform(lambda s: (s > 0).astype(float).cumsum()) - a_bin).values
        co_cols = [c_other for c_other in treat_present if c_other != col]
        co_mat = np.column_stack([(panel[c_o].values > 0).astype(float) for c_o in co_cols]) if co_cols else np.zeros((len(panel), 0))

        X_num = np.hstack([V_mat, cum_a_prev[:, None], co_mat, sem_dummies.values])
        X_den = np.hstack([V_mat, L_mat, cum_a_prev[:, None], co_mat, sem_dummies.values])

        clf_num = LogisticRegression(max_iter=400, C=1.0).fit(X_num, a_bin)
        clf_den = LogisticRegression(max_iter=400, C=1.0).fit(X_den, a_bin)
        p_num = np.clip(clf_num.predict_proba(X_num)[:, 1], 0.02, 0.98)
        p_den = np.clip(clf_den.predict_proba(X_den)[:, 1], 0.02, 0.98)
        w_step = np.where(a_bin == 1, p_num / p_den, (1.0 - p_num) / (1.0 - p_den))

        # Echtes longitudinales Produkt über Semester s = 1..t pro Student mit semesterweisem [1%, 99%]-Trimming
        log_w = pd.Series(np.log(np.clip(w_step, 1e-3, 1e3)), index=panel.index)
        sw_long = np.exp(log_w.groupby(panel["studierenden_id"]).cumsum().values)
        sw_trunc = np.empty_like(sw_long, dtype=np.float64)
        n_trunc_rows = 0
        for t_u in unique_t_stops:
            m_t = t_stop_vals == t_u
            sub_w = sw_long[m_t]
            lo_t, hi_t = np.percentile(sub_w, [1.0, 99.0])
            n_trunc_rows += int(np.sum((sub_w < lo_t) | (sub_w > hi_t)))
            sw_trunc[m_t] = np.clip(sub_w, lo_t, hi_t)

        sw_mean = float(np.mean(sw_trunc))
        n_panel_rows = max(1, len(sw_trunc))
        ess_ratio = float((np.sum(sw_trunc) ** 2) / max(n_panel_rows * float(np.sum(sw_trunc ** 2)), 1e-12))
        msm_weight_diag[dim] = {
            "mean": round(sw_mean, 5),
            "std": round(float(np.std(sw_trunc)), 5),
            "min": round(float(np.min(sw_trunc)), 5),
            "max": round(float(np.max(sw_trunc)), 5),
            "truncation_mode": "per_semester",
            "truncation_share_pct": round(100.0 * float(n_trunc_rows) / float(n_panel_rows), 3),
            "ess_ratio": round(ess_ratio, 4),
            "weight_mean_warning": bool(abs(sw_mean - 1.0) > 0.10),
        }

        # Robins-2000 Design-Matrix: [const, A_k, cum_A_prev, A_{-k}, V, sem_dummies]
        X_msm = np.column_stack([np.ones(len(panel)), a_bin.astype(float), cum_a_prev, co_mat, V_mat, sem_dummies.values])
        Y_msm = panel["event"].values.astype(float)

        glm_cll = sm_GLM(
            Y_msm, X_msm,
            family=sm_families.Binomial(link=sm_families.links.CLogLog()),
            freq_weights=sw_trunc,
        ).fit()
        glm_log = sm_GLM(
            Y_msm, X_msm,
            family=sm_families.Binomial(link=sm_families.links.Logit()),
            freq_weights=sw_trunc,
        ).fit()

        b_cll = float(glm_cll.params[1])
        # Exakter Liang-Zeger Cluster-Sandwich-Standardfehler unter IPW-Gewichten sw_trunc
        eta_cll = np.clip(X_msm @ glm_cll.params, -14.0, 4.0)
        mu_cll = np.exp(eta_cll)
        pr_cll = np.clip(1.0 - np.exp(-mu_cll), 1e-8, 1.0 - 1e-8)
        ratio_cll = mu_cll / pr_cll
        v_diag = sw_trunc * (1.0 - pr_cll) * ratio_cll * mu_cll
        inv_xvx = np.linalg.pinv(X_msm.T @ (X_msm * v_diag[:, None]) + 1e-6 * np.eye(X_msm.shape[1]))
        score_rows = (sw_trunc * (Y_msm - pr_cll) * ratio_cll)[:, None] * X_msm
        n_cl_msm = int(studi_inv.max()) + 1
        cl_sum = np.zeros((n_cl_msm, X_msm.shape[1]), dtype=np.float64)
        np.add.at(cl_sum, studi_inv, score_rows)
        v_rob = inv_xvx @ (cl_sum.T @ cl_sum) @ inv_xvx
        se_cll = float(np.sqrt(max(v_rob[1, 1], 1e-12)))
        msm_cll_hr[dim] = float(np.exp(b_cll))
        msm_cll_ci[dim] = [float(np.exp(b_cll - 1.96 * se_cll)), float(np.exp(b_cll + 1.96 * se_cll))]
        msm_log_or[dim] = float(np.exp(float(glm_log.params[1])))

    results["msm_iptw_cloglog_hr"] = {
        **msm_cll_hr,
        "ci95": msm_cll_ci,
        "weight_diagnostics": msm_weight_diag,
        "steckbrief": {
            "population": "Pseudopopulation unter longitudinalem IPTW (alle Studierenden)",
            "intervention": "Binäres Angebot A_{it,k} = 1 vs. 0 (kontrolliert für A_hist & A_{-k})",
            "horizon": "1 Semester (t-1 -> t]",
            "scale": "Marginale diskrete Proportional-Hazard-Ratio (cloglog-Link, Cluster-SE)",
        },
    }
    results["msm_iptw_logit_or"] = {
        **msm_log_or,
        "steckbrief": {
            "population": "Pseudopopulation unter longitudinalem IPTW",
            "intervention": "Binäres Angebot A_{it,k} = 1 vs. 0",
            "horizon": "1 Semester (t-1 -> t]",
            "scale": "Marginale diskrete Odds Ratio (logit-Link)",
        },
    }

    # 4. Cross-Fitted Multivariate Robinson DML (Binär & Dosis, mit kontrafaktischem mu_0!)
    W_all = np.column_stack([panel[confounders].fillna(0.0).values, panel["t_stop"].values]).astype(np.float32)
    A_dose = panel[TREATMENT_COLS].values.astype(np.float64)
    A_bin_all = (A_dose > 0).astype(np.float64)
    Y_all = panel["event"].values.astype(np.float64)
    groups = panel["studierenden_id"].values
    n_folds = min(5, max(2, len(np.unique(groups)) // 10))
    gkf = GroupKFold(n_splits=n_folds)

    A_dose_tilde = np.zeros_like(A_dose)
    A_bin_tilde = np.zeros_like(A_bin_all)
    Y_tilde = np.zeros_like(Y_all)

    for tr_f, val_f in gkf.split(W_all, Y_all, groups=groups):
        m_y = HistGradientBoostingRegressor(max_iter=100, max_depth=5, random_state=seed)
        m_y.fit(W_all[tr_f], Y_all[tr_f])
        Y_tilde[val_f] = Y_all[val_f] - m_y.predict(W_all[val_f])

        for k in range(3):
            m_ad = HistGradientBoostingRegressor(max_iter=100, max_depth=5, random_state=seed + k)
            m_ad.fit(W_all[tr_f], A_dose[tr_f, k])
            A_dose_tilde[val_f, k] = A_dose[val_f, k] - m_ad.predict(W_all[val_f])

            m_ab = HistGradientBoostingRegressor(max_iter=100, max_depth=5, random_state=seed + 10 + k)
            m_ab.fit(W_all[tr_f], A_bin_all[tr_f, k])
            A_bin_tilde[val_f, k] = A_bin_all[val_f, k] - m_ab.predict(W_all[val_f])

    def _solve_robinson_with_cluster_se(A_raw_m: np.ndarray, A_til_m: np.ndarray):
        bread = np.linalg.pinv(A_til_m.T @ A_til_m + 1e-8 * np.eye(3))
        theta = bread @ (A_til_m.T @ Y_tilde)
        eps = Y_tilde - A_til_m @ theta
        n_cl = int(studi_inv.max()) + 1
        cl_scores = np.zeros((n_cl, 3), dtype=np.float64)
        np.add.at(cl_scores, studi_inv, A_til_m * eps[:, None])
        meat = (n_cl / max(n_cl - 1, 1)) * (cl_scores.T @ cl_scores)
        se_th = np.sqrt(np.maximum(np.diag(bread @ meat @ bread), 1e-12))
        mu0_cf = max(float(np.mean(Y_all - A_raw_m @ theta)), 1e-4)
        return theta, se_th, mu0_cf

    theta_bin, se_bin, mu0_bin = _solve_robinson_with_cluster_se(A_bin_all, A_bin_tilde)
    theta_dose, se_dose, mu0_dose = _solve_robinson_with_cluster_se(A_dose, A_dose_tilde)

    results["dml_multivariate_robinson_ate_step_pp"] = {
        dim: float(theta_bin[k] * 100.0) for k, dim in enumerate(DIMS)
    }
    results["dml_multivariate_robinson_ate_step_ci95_pp"] = {
        dim: [float((theta_bin[k] - 1.96 * se_bin[k]) * 100.0), float((theta_bin[k] + 1.96 * se_bin[k]) * 100.0)]
        for k, dim in enumerate(DIMS)
    }
    results["dml_multivariate_robinson_rr_step_binary"] = {
        **{dim: float(max(0.05, 1.0 + theta_bin[k] / mu0_bin)) for k, dim in enumerate(DIMS)},
        "ci95": {
            dim: [
                float(max(0.05, 1.0 + (theta_bin[k] - 1.96 * se_bin[k]) / mu0_bin)),
                float(max(0.05, 1.0 + (theta_bin[k] + 1.96 * se_bin[k]) / mu0_bin)),
            ]
            for k, dim in enumerate(DIMS)
        },
        "mu0_counterfactual": mu0_bin,
        "steckbrief": {
            "population": "Semester-Risikoset R_t (alle Studierenden, 5-Fold GroupKFold Cross-Fitting)",
            "intervention": "Binäres Angebot I(A_{it,k} > 0) = 1 vs. 0 (multivariat bereinigt für A_{-k})",
            "horizon": "1 Semester (t-1 -> t]",
            "scale": "Kontrafaktisches Schritt-Risikoverhältnis 1 + theta_k / mu_0 (kein Cox-HR!)",
        },
    }
    results["dml_multivariate_robinson_rr_step_dose"] = {
        **{dim: float(max(0.05, 1.0 + theta_dose[k] / mu0_dose)) for k, dim in enumerate(DIMS)},
        "ate_dose_pp": {dim: float(theta_dose[k] * 100.0) for k, dim in enumerate(DIMS)},
        "mu0_counterfactual": mu0_dose,
        "steckbrief": {
            "population": "Semester-Risikoset R_t (5-Fold GroupKFold Cross-Fitting)",
            "intervention": "+1 Angebot Dosis A_{it,k}",
            "horizon": "1 Semester (t-1 -> t]",
            "scale": "Kontrafaktisches Dosis-Schritt-Risikoverhältnis 1 + theta_dose / mu_0",
        },
    }

    # 5. Out-of-Sample Step-Standardized G-Computation
    X_g_tr = np.column_stack([
        df_tr[confounders].fillna(0.0).values,
        (df_tr[TREATMENT_COLS].values > 0).astype(float),
        df_tr["t_stop"].values,
    ])
    Y_g_tr = df_tr["event"].values.astype(int)
    q_model = HistGradientBoostingClassifier(max_iter=150, max_depth=6, random_state=seed)
    q_model.fit(X_g_tr, Y_g_tr)

    W_g_te = df_te[confounders].fillna(0.0).values
    t_g_te = df_te["t_stop"].values
    n_te_rows = len(df_te)
    X_0 = np.column_stack([W_g_te, np.zeros((n_te_rows, 3)), t_g_te])
    r0_mean = float(np.mean(q_model.predict_proba(X_0)[:, 1]))

    gcomp_rr = {}
    gcomp_ate_pp = {}
    for k, dim in enumerate(DIMS):
        A_cf = np.zeros((n_te_rows, 3))
        A_cf[:, k] = 1.0
        rk_mean = float(np.mean(q_model.predict_proba(np.column_stack([W_g_te, A_cf, t_g_te]))[:, 1]))
        gcomp_rr[dim] = rk_mean / max(r0_mean, 1e-9)
        gcomp_ate_pp[dim] = (rk_mean - r0_mean) * 100.0
    results["gcomp_step_standardized_rr"] = {
        **gcomp_rr,
        "ate_step_pp": gcomp_ate_pp,
        "steckbrief": {
            "population": "Semester-Risikoset R_t (Out-of-Sample Test-Split)",
            "intervention": "do(A_{it,k}=1, A_{it,-k}=0) vs. do(A_{it}=0)",
            "horizon": "1 Semester (t-1 -> t]",
            "scale": "Standardisiertes Schritt-Risikoverhältnis E[h(1,W)] / E[h(0,W)]",
        },
    }

    return results


# =============================================================================
# 3. Beide zeitkonsistenten Policy-Targeting-Horizonte (t0=0 & Branching t0=2)
# =============================================================================

def _fit_crossfit_dr_aipw_and_tlearner(
    X_tr: np.ndarray,
    A_tr: np.ndarray,
    Y_tr: np.ndarray,
    X_te: np.ndarray,
    seed: int = 42,
    fixed_propensity: Optional[float] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Schätzt den bedingten Abbruch-Reduktions-Uplift tau(X) = E[Y(0) - Y(1) | X] über:
      1. T-Learner: mu_hat_0(X) - mu_hat_1(X)
      2. Echten 5-Fold Cross-Fitted Doubly-Robust AIPW Pseudo-Outcome-Learner:
         Gamma_i = (mu_0(X_i) - mu_1(X_i))
                   + (1 - A_i)*(Y_i - mu_0(X_i)) / (1 - e(X_i))
                   - A_i*(Y_i - mu_1(X_i)) / e(X_i).
    Falls `fixed_propensity` angegeben ist (z. B. 0.5 im randomisierten Pilot-Regime),
    wird die bekannte exakte Zuweisungswahrscheinlichkeit statt einer Rauschschätzung genutzt.
    """
    # Falls eine Behandlungs-Gruppe extrem klein ist, sanfter Fallback auf Null-Uplift
    if np.sum(A_tr == 1) < 15 or np.sum(A_tr == 0) < 15:
        zeros = np.zeros(len(X_te), dtype=float)
        return zeros, zeros

    m0_full = HistGradientBoostingClassifier(max_iter=120, max_depth=4, random_state=seed)
    m1_full = HistGradientBoostingClassifier(max_iter=120, max_depth=4, random_state=seed + 1)
    m0_full.fit(X_tr[A_tr == 0], Y_tr[A_tr == 0])
    m1_full.fit(X_tr[A_tr == 1], Y_tr[A_tr == 1])
    t_learner_te = m0_full.predict_proba(X_te)[:, 1] - m1_full.predict_proba(X_te)[:, 1]

    n_splits = min(5, int(np.sum(A_tr == 1)), int(np.sum(A_tr == 0)))
    skf = StratifiedKFold(n_splits=max(2, n_splits), shuffle=True, random_state=seed)
    gamma_oof = np.zeros(len(X_tr), dtype=np.float64)

    for f_i, (idx_in, idx_out) in enumerate(skf.split(X_tr, A_tr)):
        X_in, A_in, Y_in = X_tr[idx_in], A_tr[idx_in], Y_tr[idx_in]
        X_ho, A_ho, Y_ho = X_tr[idx_out], A_tr[idx_out], Y_tr[idx_out]

        if fixed_propensity is not None:
            e_hat = np.full(len(X_ho), np.clip(float(fixed_propensity), 0.03, 0.97), dtype=np.float64)
        else:
            e_mod = HistGradientBoostingClassifier(max_iter=100, max_depth=4, random_state=seed + 10 + f_i)
            e_mod.fit(X_in, A_in)
            e_hat = np.clip(e_mod.predict_proba(X_ho)[:, 1], 0.03, 0.97)

        m0 = HistGradientBoostingClassifier(max_iter=100, max_depth=4, random_state=seed + 20 + f_i)
        m1 = HistGradientBoostingClassifier(max_iter=100, max_depth=4, random_state=seed + 30 + f_i)
        m0.fit(X_in[A_in == 0], Y_in[A_in == 0])
        m1.fit(X_in[A_in == 1], Y_in[A_in == 1])

        mu0_hat = m0.predict_proba(X_ho)[:, 1]
        mu1_hat = m1.predict_proba(X_ho)[:, 1]

        gamma_oof[idx_out] = (
            (mu0_hat - mu1_hat)
            + ((1.0 - A_ho) * (Y_ho - mu0_hat)) / (1.0 - e_hat)
            - (A_ho * (Y_ho - mu1_hat)) / e_hat
        )

    cate_reg = HistGradientBoostingRegressor(max_iter=120, max_depth=4, l2_regularization=2.0, random_state=seed + 99)
    cate_reg.fit(X_tr, gamma_oof)
    dr_aipw_te = cate_reg.predict(X_te)
    return t_learner_te, dr_aipw_te


def compute_admin_rule_2var_t2(df_t2: pd.DataFrame) -> np.ndarray:
    """
    Kanonische 2-Variablen-Verwaltungsregel am Landmark Ende Semester 2 (t0 = 2):
    Notenschnitt Sem. 1-2 (`gpa_s1s2`) + 0,5 * Fehlversuche Sem. 1-2 (`fails_s1s2`).
    Wirft ValueError bei fehlenden Pflichtspalten (kein stiller Fallback!).
    """
    missing = [c for c in ("gpa_s1s2", "fails_s1s2") if c not in df_t2.columns]
    if missing:
        raise ValueError(f"Pflichtspalten für kanonische 2-Variablen-Regel (t0=2) fehlen: {missing}")
    return (
        df_t2["gpa_s1s2"].fillna(3.0).values.astype(float) * 1.0
        + df_t2["fails_s1s2"].fillna(0.0).values.astype(float) * 0.5
    )


def _extract_post_t0_resource_vectors(
    u_a_dir: Path,
    student_ids: Sequence[str],
    after_fachsem: int,
) -> Optional[Dict[str, np.ndarray]]:
    """
    Extrahiert je Person in `student_ids` die in `Welt A` ab `fachsemester > after_fachsem`
    tatsächlich realisierten Support-Teilnahmen und verbrauchten Beratungs-/Tutoriumsstunden
    (`kosten_h * support_kosten_faktor`, `AP 11.5`).
    """
    st_p = u_a_dir / "support_teilnahmen.csv"
    ein_p = u_a_dir / "einschreibungen.csv"
    sa_p = u_a_dir / "support_angebote.csv"
    if not (st_p.exists() and ein_p.exists() and sa_p.exists()):
        return None

    kosten_faktor = 1.0
    meta_p = u_a_dir / "generation_metadata.json"
    if meta_p.exists():
        try:
            meta_j = json.loads(meta_p.read_text(encoding="utf-8"))
            kosten_faktor = float((meta_j.get("config") or {}).get("support_kosten_faktor", 1.0))
        except Exception:
            kosten_faktor = 1.0

    st_df = pd.read_csv(st_p)
    if st_df.empty:
        n_s = len(student_ids)
        return {
            "participations": np.zeros(n_s, dtype=np.int64),
            "hours": np.zeros(n_s, dtype=np.float64),
            "any_user": np.zeros(n_s, dtype=np.int64),
        }

    ein_df = pd.read_csv(ein_p, usecols=["studierenden_id", "semester_id", "fachsemester"])
    sa_df = pd.read_csv(sa_p, usecols=["angebot_id", "kosten_h"])
    m = (
        st_df.merge(ein_df, on=["studierenden_id", "semester_id"], how="inner")
        .merge(sa_df, on="angebot_id", how="left")
    )
    m_post = m[m["fachsemester"] > int(after_fachsem)].copy()
    m_post["eff_hours"] = m_post["kosten_h"].fillna(30.0).astype(float) * float(kosten_faktor)

    agg = m_post.groupby("studierenden_id").agg(
        part_cnt=("angebot_id", "count"),
        hrs_sum=("eff_hours", "sum"),
    )
    idx_s = pd.Index(student_ids)
    part_vec = agg["part_cnt"].reindex(idx_s, fill_value=0).to_numpy(dtype=np.int64)
    hrs_vec = agg["hrs_sum"].reindex(idx_s, fill_value=0.0).to_numpy(dtype=np.float64)
    return {
        "participations": part_vec,
        "hours": hrs_vec,
        "any_user": (part_vec > 0).astype(np.int64),
    }


def _evaluate_policy_strategies_on_test(
    y_full_te: np.ndarray,
    y_no_te: np.ndarray,
    strategy_scores: Dict[str, np.ndarray],
    budgets: Sequence[float] = (0.10, 0.20, 0.30),
    n_boot: int = 500,
    seed: int = 42,
    resource_vectors: Optional[Dict[str, np.ndarray]] = None,
    endpoint: str = ENDPOINT_PRIMARY,
    emit_legacy_oracle_aliases: bool = False,
) -> Dict[str, Any]:
    """
    Bewertet alle Allokations-Strategien exakt auf `(y_full_te, y_no_te)` mit:
    - korrektem `effective_nnt = None` (`null`) für `ATT <= 0` sowie `effective_nnh` für `ATT < 0`
    - gepaarten Bootstrap-95%-Konfidenzintervallen für ΔARR vs. Lotterie, vs. `admin_rule_2var`
      und vs. `ml_risk_score`
    - expliziter Ressourcenbilanz (Angebote `k`, realisierte Teilnahmen, verbrauchte Stunden,
      verhinderte Abbrüche je 100 Angebote und je 1.000 Förderstunden, `AP 11.5`).
    """
    n_test = len(y_full_te)
    base_no_rate = float(np.mean(y_no_te))
    base_full_rate = float(np.mean(y_full_te))
    full_access_arr_pp = (base_no_rate - base_full_rate) * 100.0
    individual_gain = y_no_te - y_full_te  # +1 falls gerettet, 0 falls indifferent, -1 falls geschädigt
    theoretical_max_pos_arr_pp = float(np.mean(np.maximum(0.0, individual_gain)) * 100.0)
    s2_g = float(np.var(individual_gain, ddof=1)) if n_test > 1 else 0.0

    part_vec = resource_vectors["participations"] if resource_vectors is not None else None
    hrs_vec = resource_vectors["hours"] if resource_vectors is not None else None
    any_vec = resource_vectors["any_user"] if resource_vectors is not None else None

    rng_boot = np.random.default_rng(seed + 500)
    boot_indices = rng_boot.integers(0, n_test, size=(n_boot, n_test)) if n_boot > 0 else np.empty((0, n_test), dtype=int)

    by_budget: Dict[str, Any] = {}
    for b_frac in budgets:
        k_budget = max(1, int(round(b_frac * n_test)))
        actual_budget_frac = float(k_budget) / float(max(n_test, 1))
        b_key = f"budget_{int(round(b_frac * 100))}pct"
        by_budget[b_key] = {}

        # 1. Zufalls-Lotterie: Exakter hypergeometrischer Erwartungswert bei Ziehung von k_budget aus n_test ohne Zurücklegen
        rand_rate = base_no_rate - actual_budget_frac * (base_no_rate - base_full_rate)
        rand_arr_pp = actual_budget_frac * full_access_arr_pp
        rand_att_pp = float(np.mean(individual_gain) * 100.0) if n_test > 0 else None
        lot_sd_arr_pp = (
            100.0 * float(np.sqrt(max(0.0, (k_budget * (n_test - k_budget)) / (float(n_test) ** 3) * s2_g)))
            if n_test > 1
            else None
        )
        rand_share_full = round(100.0 * rand_arr_pp / full_access_arr_pp, 1) if abs(full_access_arr_pp) > 1e-6 else None

        rand_res_fields: Dict[str, Any] = {}
        if part_vec is not None and hrs_vec is not None and any_vec is not None:
            exp_part = float(actual_budget_frac * float(np.sum(part_vec)))
            exp_hrs = float(actual_budget_frac * float(np.sum(hrs_vec)))
            exp_prev = float((rand_arr_pp / 100.0) * float(n_test))
            rand_res_fields = {
                "n_offered_access": int(k_budget),
                "offered_per_1000_eligible": round(1000.0 * actual_budget_frac, 2),
                "realized_participations": round(exp_part, 2),
                "realized_participations_per_1000_eligible": round(1000.0 * exp_part / float(max(n_test, 1)), 2),
                "active_users_among_offered_pct": round(100.0 * float(np.mean(any_vec)), 2) if n_test > 0 else None,
                "realized_support_hours": round(exp_hrs, 2),
                "realized_hours_per_1000_eligible": round(1000.0 * exp_hrs / float(max(n_test, 1)), 2),
                "prevented_per_100_offers": round(100.0 * exp_prev / float(max(k_budget, 1)), 2),
                "prevented_per_1000_hours": round(1000.0 * exp_prev / exp_hrs, 2) if exp_hrs > 1e-6 else None,
            }

        by_budget[b_key]["random_lottery"] = {
            "endpoint": endpoint,
            "actual_budget_frac": round(actual_budget_frac, 6),
            "n_allocated_slots": int(k_budget),
            "cohort_dropout_rate_pct": round(rand_rate * 100.0, 2),
            "cohort_arr_pp": round(rand_arr_pp, 2),
            "prevented_per_1000_eligible": round(rand_arr_pp * 10.0, 2),
            "lottery_realization_sd_arr_pp": round(lot_sd_arr_pp, 3) if lot_sd_arr_pp is not None else None,
            "share_of_full_access_effect_pct": rand_share_full,
            "share_of_full_support_effect_pct": rand_share_full,
            "targeted_group_att_pp": round(rand_att_pp, 2) if rand_att_pp is not None else None,
            "effective_nnt": round(100.0 / rand_att_pp, 1) if (rand_att_pp is not None and rand_att_pp > 1e-6) else None,
            "effective_nnh": round(100.0 / abs(rand_att_pp), 1) if (rand_att_pp is not None and rand_att_pp < -1e-6) else None,
            "prevented_per_10k_cohort": round(rand_arr_pp * 100.0, 1),
            "lift_vs_random": 1.00,
            "delta_arr_vs_random_ci95_pp": [0.0, 0.0],
            **rand_res_fields,
        }

        # Vorberechnung der Auswahlmasken aller deterministischen Strategien für gepaarten Bootstrap
        all_scores = dict(strategy_scores)
        if emit_legacy_oracle_aliases:
            ora_alias_keys = ("oracle_features_paired_learner", "oracle_feature_cate", "oracle_true_cate")
            present_ora = next((all_scores[k] for k in ora_alias_keys if k in all_scores), None)
            if present_ora is not None:
                for ok in ora_alias_keys:
                    if ok not in all_scores:
                        all_scores[ok] = present_ora
        else:
            all_scores.pop("oracle_true_cate", None)
            all_scores.pop("oracle_feature_cate", None)

        masks_by_pol: Dict[str, np.ndarray] = {}
        rng_tie = np.random.default_rng(seed + 313 + int(round(b_frac * 1000)))
        tie_jitter = rng_tie.random(n_test) if n_test > 0 else np.empty(0, dtype=float)
        for pol_name, scores in all_scores.items():
            sc_arr = np.asarray(scores, dtype=float)
            top_idx = np.lexsort((tie_jitter, -sc_arr))[:k_budget]
            if pol_name == "exante_conditional_oracle_bound":
                # Ex-ante-Obergrenze kennt E[g_i | H_{i,<=t0}] und vergibt keinen Platz bei negativem Erwartungseffekt
                top_idx = np.array([ix for ix in top_idx if sc_arr[ix] > 0.0], dtype=int)
            m = np.zeros(n_test, dtype=bool)
            if len(top_idx) > 0:
                m[top_idx] = True
            masks_by_pol[pol_name] = m

        # Ex-post-Obergrenze: kennt realisierte Einzelverläufe g_i = Y_i(0) - Y_i(1) in {+1, 0, -1}
        # und vergibt bis zu k_budget Plätze ausschließlich an positiv Rettungsfähige (g_i > 0), nie an Geschädigte (g_i < 0)!
        if "omniscient_outcome_bound" not in masks_by_pol:
            pos_idx = np.flatnonzero(individual_gain > 0.0)
            chosen_omni = pos_idx[:k_budget]
            m_omni = np.zeros(n_test, dtype=bool)
            m_omni[chosen_omni] = True
            masks_by_pol["omniscient_outcome_bound"] = m_omni

        # Punkt- & gepaarte bedingte Test-Bootstrap-Auswertung (konsistent mit actual_budget_frac = k_budget / n_test)
        for pol_name, m_pol in masks_by_pol.items():
            y_pol = np.where(m_pol, y_full_te, y_no_te)
            c_rate = float(np.mean(y_pol))
            c_arr_pp = (base_no_rate - c_rate) * 100.0
            t_att_pp = float(np.mean(individual_gain[m_pol]) * 100.0) if np.any(m_pol) else None
            lift = (c_arr_pp / rand_arr_pp) if abs(rand_arr_pp) > 1e-9 else None

            eff_nnt = round(100.0 / t_att_pp, 1) if (t_att_pp is not None and t_att_pp > 1e-6) else None
            eff_nnh = round(100.0 / abs(t_att_pp), 1) if (t_att_pp is not None and t_att_pp < -1e-6) else None

            pol_res_fields: Dict[str, Any] = {}
            if part_vec is not None and hrs_vec is not None and any_vec is not None:
                k_off = int(np.sum(m_pol))
                part_sum = int(np.sum(part_vec[m_pol]))
                hrs_sum = float(np.sum(hrs_vec[m_pol]))
                act_cnt = int(np.sum(any_vec[m_pol]))
                prev_tot = float(np.sum(individual_gain[m_pol]))
                pol_res_fields = {
                    "n_offered_access": k_off,
                    "offered_per_1000_eligible": round(1000.0 * float(k_off) / float(max(n_test, 1)), 2),
                    "realized_participations": part_sum,
                    "realized_participations_per_1000_eligible": round(1000.0 * float(part_sum) / float(max(n_test, 1)), 2),
                    "active_users_among_offered_pct": round(100.0 * float(act_cnt) / float(k_off), 2) if k_off > 0 else None,
                    "realized_support_hours": round(hrs_sum, 2),
                    "realized_hours_per_1000_eligible": round(1000.0 * hrs_sum / float(max(n_test, 1)), 2),
                    "prevented_per_100_offers": round(100.0 * prev_tot / float(k_off), 2) if k_off > 0 else None,
                    "prevented_per_1000_hours": round(1000.0 * prev_tot / hrs_sum, 2) if hrs_sum > 1e-6 else None,
                }

            # Gepaarter bedingter Test-Bootstrap auf individuellen Allokationsgewinnen g_i * I(i in S_pol)
            pol_contrib = individual_gain * m_pol.astype(float) * 100.0
            rand_contrib = individual_gain * actual_budget_frac * 100.0
            admin_contrib = (
                individual_gain * masks_by_pol["admin_rule_2var"].astype(float) * 100.0
                if "admin_rule_2var" in masks_by_pol else rand_contrib
            )
            risk_contrib = (
                individual_gain * masks_by_pol["ml_risk_score"].astype(float) * 100.0
                if "ml_risk_score" in masks_by_pol else rand_contrib
            )

            if n_boot > 0:
                diff_rand_b = np.mean(pol_contrib[boot_indices] - rand_contrib[boot_indices], axis=1)
                diff_admin_b = np.mean(pol_contrib[boot_indices] - admin_contrib[boot_indices], axis=1)
                diff_risk_b = np.mean(pol_contrib[boot_indices] - risk_contrib[boot_indices], axis=1)
                ci_vs_rand = [round(float(np.percentile(diff_rand_b, 2.5)), 2), round(float(np.percentile(diff_rand_b, 97.5)), 2)]
                ci_vs_admin = [round(float(np.percentile(diff_admin_b, 2.5)), 2), round(float(np.percentile(diff_admin_b, 97.5)), 2)]
                ci_vs_risk = [round(float(np.percentile(diff_risk_b, 2.5)), 2), round(float(np.percentile(diff_risk_b, 97.5)), 2)]
            else:
                ci_vs_rand, ci_vs_admin, ci_vs_risk = None, None, None

            share_full = round(100.0 * c_arr_pp / full_access_arr_pp, 1) if abs(full_access_arr_pp) > 1e-6 else None
            by_budget[b_key][pol_name] = {
                "endpoint": endpoint,
                "actual_budget_frac": round(actual_budget_frac, 6),
                "n_allocated_slots": int(np.sum(m_pol)),
                "cohort_dropout_rate_pct": round(c_rate * 100.0, 2),
                "cohort_arr_pp": round(c_arr_pp, 2),
                "prevented_per_1000_eligible": round(c_arr_pp * 10.0, 2),
                "share_of_full_access_effect_pct": share_full,
                "share_of_full_support_effect_pct": share_full,
                "targeted_group_att_pp": round(t_att_pp, 2) if t_att_pp is not None else None,
                "effective_nnt": eff_nnt,
                "effective_nnh": eff_nnh,
                "prevented_per_10k_cohort": round(c_arr_pp * 100.0, 1),
                "lift_vs_random": round(lift, 2) if lift is not None else None,
                "delta_arr_vs_random_ci95_pp": ci_vs_rand,
                "delta_arr_vs_admin_2var_ci95_pp": ci_vs_admin,
                "delta_arr_vs_ml_risk_ci95_pp": ci_vs_risk,
                **pol_res_fields,
            }

    return {
        "endpoint": endpoint,
        "n_test_students": int(n_test),
        "baseline_no_support_dropout_pct": round(base_no_rate * 100.0, 2),
        "full_support_100pct_dropout_pct": round(base_full_rate * 100.0, 2),
        "full_access_vs_no_access_arr_pp": round(full_access_arr_pp, 2),
        "theoretical_max_positive_arr_pp": round(theoretical_max_pos_arr_pp, 2),
        "max_possible_cohort_arr_pp": round(full_access_arr_pp, 2),
        "ci95_uncertainty_scope": "conditional_test_bootstrap_fixed_models",
        "policies_by_budget": by_budget,
    }


def build_policy_design_card(
    *,
    horizon: str,
    n_boot_primary: int,
    n_boot_observed_dropout: Optional[int] = None,
) -> Dict[str, Any]:
    """Erzeugt den laufzeitkonsistenten Policy-Design-Steckbrief (`AP 16.2` & `AP 16.3`)."""
    n_b = int(n_boot_primary)
    n_b_obs = int(n_boot_observed_dropout) if n_boot_observed_dropout is not None else None
    if horizon == "t0":
        return {
            "population": "Alle Studienanfänger zu Beginn von Semester 1",
            "decision_time": "t0 = 0 (vor Semester 1)",
            "training_treatment_obs_learners": "Beobachtete freiwillige Teilnahme in Semester 1 (treat_s1 in Welt A, konfundiert)",
            "training_treatment_pilot_learner": "50/50-randomisierter Mehrsemester-Angebotszugang (Welt A vs. Welt B, 1 beobachtetes Outcome je Trainingsperson, nur Standard-Features)",
            "evaluated_intervention": "Offener Förderzugang in Semester 1..16 (Welt A) vs. kein Förderzugang (Welt B)",
            "primary_endpoint": ENDPOINT_PRIMARY,
            "primary_estimand": "Intention-to-Offer Kohorten-Risikoreduktion (ARR in Prozentpunkten bzw. verhinderte Nicht-Abschlüsse H16 pro 1.000 Berechtigte)",
            "n_boot_primary": n_b,
            "ci95_uncertainty_scope": (
                f"Bedingter Test-Set-Bootstrap (n_boot={n_b}) bei fixierten trainierten Modellen und festen Auswahlmasken"
            ),
        }
    obs_suffix = (
        f"; Sensitivität y_observed_dropout mit n_boot={n_b_obs}"
        if n_b_obs is not None
        else ""
    )
    return {
        "population": "Aktive Studierende nach Ende Semester 2 (T_i > 2)",
        "decision_time": "t0 = 2 (vor Beginn von Semester 3)",
        "training_treatment_obs_learners": "Beobachtete freiwillige Teilnahme in Semester 3 (treat_s3 in Welt A, konfundiert; spätere Nutzung in Sem. 4..16 bleibt in Welt A offen)",
        "training_treatment_pilot_learner": "50/50-randomisierter Mehrsemester-Angebotszugang (Welt A_>2 vs. Welt B_>2, je 1 beobachtetes Trainings-Outcome, nur Standard-Features X_<=2)",
        "evaluated_intervention": "Offener Förderzugang in Semester 3..16 (Welt A_>2) vs. kein Förderzugang ab Semester 3 (Welt B_>2)",
        "primary_endpoint": ENDPOINT_PRIMARY,
        "primary_estimand": "Intention-to-Offer Kohorten-Risikoreduktion (ARR in Prozentpunkten bzw. verhinderte Nicht-Abschlüsse H16 pro 1.000 Berechtigte)",
        "n_boot_primary": n_b,
        "n_boot_observed_dropout_sensitivity": n_b_obs,
        "ci95_uncertainty_scope": (
            f"Bedingter Test-Set-Bootstrap (n_boot={n_b}{obs_suffix}) bei fixierten trainierten Modellen und festen Auswahlmasken"
        ),
    }


def _extract_semester_uptake_ids(u_a_dir: Path, target_fachsem: int) -> set:
    """Liefert die Menge aller Studierenden-IDs mit aktiver Support-Teilnahme exakt in `target_fachsem` (ohne Immortal-Time-Bias!)."""
    st_p = u_a_dir / "support_teilnahmen.csv"
    ein_p = u_a_dir / "einschreibungen.csv"
    if st_p.exists() and ein_p.exists():
        st_df = pd.read_csv(st_p)
        ein_df = pd.read_csv(ein_p, usecols=["studierenden_id", "semester_id", "fachsemester"])
        if not st_df.empty:
            m = st_df.merge(ein_df, on=["studierenden_id", "semester_id"], how="inner")
            return set(m.loc[m["fachsemester"] == target_fachsem, "studierenden_id"].unique())
        return set()
    # Fallback auf agg_pruefungen falls Roh-Teilnahmen in Minimal-Fixtures fehlen
    _, df_pr = fb._load_raw_data(u_a_dir)
    sub = df_pr[df_pr["fachsemester"] == target_fachsem]
    supp_sum = (
        sub.get("support_glz_fachlich", 0)
        + sub.get("support_glz_ueberfachlich", 0)
        + sub.get("support_glz_psychosozial", 0)
    )
    return set(sub.loc[supp_sum > 0, "studierenden_id"].unique())


def run_policy_targeting_showcase(
    scenario_dir: Path,
    universes: Dict[str, pd.DataFrame],
    population_seed: int = 99999,
    n_boot: int = 500,
    run_branched_t2: bool = True,
    n_exante_replicates: int = 20,
    exante_max_workers: int = 4,
) -> Dict[str, Any]:
    """
    Führt BEIDE zeitkonsistenten Policy-Targeting-Experimente aus:
      - `t0_enrollment`: Vor Semester 1 (t0=0) -> Zugang zu Welt A vs. Welt B über t=1..16.
      - `t2_branched_landmark`: Ende Semester 2 (T_i > 2) -> echte Verzweigungs-Simulation
        Welt A_{>2} vs. Welt B_{>2} über t=3..16.
    """
    u_a_dir = scenario_dir / "universe_A"
    tr_ids, _, te_ids = fb.get_canonical_student_splits(u_a_dir, seed=42)

    # -------------------------------------------------------------------------
    # Experiment 3A: Präventive Vergabe zu Studienbeginn (t0 = 0, t = 1..16)
    # -------------------------------------------------------------------------
    _, feat_t0_std, _, _ = fb.build_landmark_dataset(u_a_dir, t0=0, mode="standard", target="dropout")
    df_t0_ora, feat_t0_ora, _, _ = fb.build_landmark_dataset(u_a_dir, t0=0, mode="oracle", target="dropout")

    ab_a = universes["A"][["studierenden_id", "dropout"]].rename(columns={"dropout": "y_full"})
    ab_b = universes["B"][["studierenden_id", "dropout"]].rename(columns={"dropout": "y_no"})
    df_t0 = (
        df_t0_ora.merge(ab_a, on="studierenden_id", how="inner")
        .merge(ab_b, on="studierenden_id", how="inner")
        .sort_values("studierenden_id")
        .reset_index(drop=True)
    )
    sem1_users = _extract_semester_uptake_ids(u_a_dir, target_fachsem=1)
    df_t0["treat_s1"] = df_t0["studierenden_id"].isin(sem1_users).astype(int)

    tr_m0 = df_t0["studierenden_id"].isin(tr_ids).values
    te_m0 = df_t0["studierenden_id"].isin(te_ids).values
    df_t0_tr, df_t0_te = df_t0.loc[tr_m0].reset_index(drop=True), df_t0.loc[te_m0].reset_index(drop=True)

    X0_tr_std = df_t0_tr[feat_t0_std].fillna(0.0).values
    X0_te_std = df_t0_te[feat_t0_std].fillna(0.0).values
    X0_tr_ora = df_t0_tr[feat_t0_ora].fillna(0.0).values
    X0_te_ora = df_t0_te[feat_t0_ora].fillna(0.0).values

    clf_r0 = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42).fit(X0_tr_std, df_t0_tr["y_full"].values)
    score_risk_t0 = clf_r0.predict_proba(X0_te_std)[:, 1]

    t_learn_t0, dr_aipw_t0 = _fit_crossfit_dr_aipw_and_tlearner(
        X0_tr_std, df_t0_tr["treat_s1"].values, df_t0_tr["y_full"].values, X0_te_std, seed=42
    )
    _, ora_dr_aipw_t0 = _fit_crossfit_dr_aipw_and_tlearner(
        X0_tr_ora, df_t0_tr["treat_s1"].values, df_t0_tr["y_full"].values, X0_te_ora, seed=42
    )
    rng_pil0 = np.random.default_rng(909)
    z_pil0 = rng_pil0.integers(0, 2, size=len(df_t0_tr))
    y_pil0 = np.where(z_pil0 == 1, df_t0_tr["y_full"].values, df_t0_tr["y_no"].values).astype(int)
    _, pilot_regime_t0 = _fit_crossfit_dr_aipw_and_tlearner(
        X0_tr_std, z_pil0, y_pil0, X0_te_std, seed=59, fixed_propensity=0.5
    )

    clf_ora_r0 = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42).fit(X0_tr_ora, df_t0_tr["y_full"].values)
    score_ora_risk_t0 = clf_ora_r0.predict_proba(X0_te_ora)[:, 1]

    reg_ora_cate0 = HistGradientBoostingRegressor(max_iter=140, max_depth=4, random_state=42).fit(
        X0_tr_ora, (df_t0_tr["y_no"].values - df_t0_tr["y_full"].values).astype(float)
    )
    score_ora_cate_t0 = reg_ora_cate0.predict(X0_te_ora)

    score_admin_t0 = (
        df_t0_te["hzb_note"].fillna(2.5).values * 1.0
        + df_t0_te["erwerbstaetigkeit_std"].fillna(0.0).values * 0.05
    )

    res_vec_t0 = _extract_post_t0_resource_vectors(
        u_a_dir, df_t0_te["studierenden_id"].values, after_fachsem=0
    )
    res_t0 = _evaluate_policy_strategies_on_test(
        y_full_te=df_t0_te["y_full"].values.astype(float),
        y_no_te=df_t0_te["y_no"].values.astype(float),
        strategy_scores={
            "admin_rule_2var": score_admin_t0,
            "admin_rule_2var_t0_hzb_erwerb": score_admin_t0,
            "ml_risk_score": score_risk_t0,
            "t_learner_cate": t_learn_t0,
            "dr_aipw_cate": dr_aipw_t0,
            "oracle_dr_aipw_uptake_cate": ora_dr_aipw_t0,
            "pilot_regime_cate": pilot_regime_t0,
            "oracle_risk_score": score_ora_risk_t0,
            "oracle_features_paired_learner": score_ora_cate_t0,
        },
        n_boot=n_boot,
        seed=42,
        resource_vectors=res_vec_t0,
        endpoint=ENDPOINT_PRIMARY,
    )
    res_t0["decision_point"] = "t0 = 0 (Immatrikulation, vor Semester 1)"
    res_t0["counterfactual_worlds"] = "Universe A (Support Sem. 1..16) vs. Universe B (Kein Support Sem. 1..16)"
    res_t0["design_card"] = build_policy_design_card(horizon="t0", n_boot_primary=int(n_boot))

    # -------------------------------------------------------------------------
    # Experiment 3B: Reaktive Verzweigungs-Vergabe am Landmark Ende Semester 2 (T_i > 2)
    # -------------------------------------------------------------------------
    res_t2: Optional[Dict[str, Any]] = None
    if run_branched_t2:
        df_branch = get_or_create_validated_branched_landmark(
            scenario_dir, t0=2, population_seed=population_seed
        )

        df_branch_alive = df_branch[df_branch["alive_after_t0"] == 1].copy()
        _, feat_t2_std, _, _ = fb.build_landmark_dataset(u_a_dir, t0=2, mode="standard", target="dropout", strict_after_t0=True)
        df_t2_ora, feat_t2_ora, _, _ = fb.build_landmark_dataset(u_a_dir, t0=2, mode="oracle", target="dropout", strict_after_t0=True)

        branch_cols = ["studierenden_id", "y_drop_A_branch", "y_drop_B_branch"]
        for extra_bc in ("y_obs_drop_A_branch", "y_obs_drop_B_branch"):
            if extra_bc in df_branch_alive.columns:
                branch_cols.append(extra_bc)
        df_t2 = (
            df_t2_ora.merge(
                df_branch_alive[branch_cols],
                on="studierenden_id",
                how="inner",
            )
            .sort_values("studierenden_id")
            .reset_index(drop=True)
        )

        # Beobachtetes Treatment am Entscheidungspunkt Beginn Semester 3 (frei von Immortal-Time-Bias!)
        sem3_users = _extract_semester_uptake_ids(u_a_dir, target_fachsem=3)
        df_t2["treat_s3"] = df_t2["studierenden_id"].isin(sem3_users).astype(int)

        # S1/S2-Support-Historie darf hier als echte Prä-Entscheidungs-Kovariate im Feature-Vektor bleiben!
        tr_m2 = df_t2["studierenden_id"].isin(tr_ids).values
        te_m2 = df_t2["studierenden_id"].isin(te_ids).values
        df_t2_tr, df_t2_te = df_t2.loc[tr_m2].reset_index(drop=True), df_t2.loc[te_m2].reset_index(drop=True)

        X2_tr_std = df_t2_tr[feat_t2_std].fillna(0.0).values
        X2_te_std = df_t2_te[feat_t2_std].fillna(0.0).values
        X2_tr_ora = df_t2_tr[feat_t2_ora].fillna(0.0).values
        X2_te_ora = df_t2_te[feat_t2_ora].fillna(0.0).values

        clf_r2 = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42).fit(
            X2_tr_std, df_t2_tr["y_drop_A_branch"].values
        )
        score_risk_t2 = clf_r2.predict_proba(X2_te_std)[:, 1]

        t_learn_t2, dr_aipw_t2 = _fit_crossfit_dr_aipw_and_tlearner(
            X2_tr_std, df_t2_tr["treat_s3"].values, df_t2_tr["y_drop_A_branch"].values, X2_te_std, seed=42
        )
        _, ora_dr_aipw_t2 = _fit_crossfit_dr_aipw_and_tlearner(
            X2_tr_ora, df_t2_tr["treat_s3"].values, df_t2_tr["y_drop_A_branch"].values, X2_te_ora, seed=42
        )

        # AP 9.2b: Beobachtbarer Pilot-Regime-Lerner (50/50-Zufallszuweisung des wahren Mehrsemester-Regimes im Training, exakte Propensity 0.5, nur Standard-Features X_<=2)
        rng_pil2 = np.random.default_rng(909)
        z_pil2 = rng_pil2.integers(0, 2, size=len(df_t2_tr))
        y_pil2 = np.where(z_pil2 == 1, df_t2_tr["y_drop_A_branch"].values, df_t2_tr["y_drop_B_branch"].values).astype(int)
        _, pilot_regime_t2 = _fit_crossfit_dr_aipw_and_tlearner(
            X2_tr_std, z_pil2, y_pil2, X2_te_std, seed=59, fixed_propensity=0.5
        )

        clf_ora_r2 = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=42).fit(
            X2_tr_ora, df_t2_tr["y_drop_A_branch"].values
        )
        score_ora_risk_t2 = clf_ora_r2.predict_proba(X2_te_ora)[:, 1]

        reg_ora_cate2 = HistGradientBoostingRegressor(max_iter=140, max_depth=4, random_state=42).fit(
            X2_tr_ora, (df_t2_tr["y_drop_B_branch"].values - df_t2_tr["y_drop_A_branch"].values).astype(float)
        )
        score_ora_cate_t2 = reg_ora_cate2.predict(X2_te_ora)

        # Kanonische 2-Variablen-Praxis-Regel nach Semester 2: Notenschnitt S1/S2 + 0,5 * Fehlversuche S1/S2
        score_admin_t2 = compute_admin_rule_2var_t2(df_t2_te)

        # AP 11.4: Wahre Ex-ante-Obergrenze E[Y(B_>2) - Y(A_>2) | vollständiger Zustand an t0 = 2] über K Zukunftsreplikate
        exante_scores_te: Optional[np.ndarray] = None
        exante_obs_scores_te: Optional[np.ndarray] = None
        exante_var_decomp: Optional[Dict[str, Any]] = None
        if int(n_exante_replicates) >= 2 and (u_a_dir / "generation_metadata.json").exists():
            df_exante = compute_exante_conditional_oracle_t2(
                scenario_dir,
                t0=2,
                population_seed=population_seed,
                n_replicates=int(n_exante_replicates),
                max_workers=int(exante_max_workers),
            )
            ex_te = df_t2_te[["studierenden_id"]].merge(df_exante, on="studierenden_id", how="left")
            exante_scores_te = ex_te["exante_cate_noncomp_h16"].fillna(0.0).to_numpy(dtype=float)
            exante_obs_scores_te = ex_te["exante_cate_observed_dropout"].fillna(0.0).to_numpy(dtype=float)
            within_vars = ex_te["within_var_noncomp_h16"].fillna(0.0).to_numpy(dtype=float)

            k_rep_eff = float(int(n_exante_replicates))
            mean_within_var = float(np.mean(within_vars)) if len(within_vars) > 0 else 0.0
            raw_between_var = float(np.var(exante_scores_te, ddof=1)) if len(exante_scores_te) > 1 else 0.0
            unbiased_signal_var = max(0.0, raw_between_var - (mean_within_var / k_rep_eff))
            total_var_anova = unbiased_signal_var + mean_within_var
            noise_share = (mean_within_var / total_var_anova) if total_var_anova > 1e-12 else 0.0
            exante_var_decomp = {
                "endpoint": ENDPOINT_PRIMARY,
                "n_future_replicates_K": int(n_exante_replicates),
                "total_individual_gain_variance": round(total_var_anova, 6),
                "exante_signal_variance_given_full_t2_state": round(unbiased_signal_var, 6),
                "irreducible_post_t0_noise_variance": round(mean_within_var, 6),
                "exante_explainable_variance_share_pct": round(100.0 * (1.0 - noise_share), 2),
                "irreducible_post_t0_noise_variance_share_pct": round(100.0 * noise_share, 2),
            }

        t2_scores_map: Dict[str, np.ndarray] = {
            "admin_rule_2var": score_admin_t2,
            "admin_rule_2var_t2_gpa_fails": score_admin_t2,
            "ml_risk_score": score_risk_t2,
            "t_learner_cate": t_learn_t2,
            "dr_aipw_cate": dr_aipw_t2,
            "oracle_dr_aipw_uptake_cate": ora_dr_aipw_t2,
            "pilot_regime_cate": pilot_regime_t2,
            "oracle_risk_score": score_ora_risk_t2,
            "oracle_features_paired_learner": score_ora_cate_t2,
        }
        if exante_scores_te is not None:
            t2_scores_map["exante_conditional_oracle_bound"] = exante_scores_te

        res_vec_t2 = _extract_post_t0_resource_vectors(
            u_a_dir, df_t2_te["studierenden_id"].values, after_fachsem=2
        )
        res_t2 = _evaluate_policy_strategies_on_test(
            y_full_te=df_t2_te["y_drop_A_branch"].values.astype(float),
            y_no_te=df_t2_te["y_drop_B_branch"].values.astype(float),
            strategy_scores=t2_scores_map,
            n_boot=n_boot,
            seed=42,
            resource_vectors=res_vec_t2,
            endpoint=ENDPOINT_PRIMARY,
        )
        if exante_var_decomp is not None:
            res_t2["exante_vs_expost_variance_decomposition"] = exante_var_decomp

        # AP 16.1: Getrennte Stunden-Budget-Experimente über `deepsupport.evaluation.allocation`
        #   (1) `prospective_training_based`: Stundenbudget rein aus Trainingskohorte * k_10pct abgeleitet (0 Testdaten)
        #   (2) `retrospective_matched_to_realized_dr_hours`: nachträglicher Ressourcenabgleich auf realisierte 10%-DR-Stunden
        # Beide Modi nutzen die strikte Funktion `allocate_under_hour_budget` (kein Budget-Bypass für die 1. Person!).
        res_vec_tr2 = _extract_post_t0_resource_vectors(
            u_a_dir, df_t2_tr["studierenden_id"].values, after_fachsem=2
        )
        if res_vec_t2 is not None and res_vec_tr2 is not None and len(df_t2_tr) >= 30 and len(df_t2_te) >= 10:
            h_tr = res_vec_tr2["hours"].astype(float)
            pos_tr = h_tr > 0.0
            if int(np.sum(pos_tr)) >= 10 and int(np.sum(~pos_tr)) >= 5:
                clf_use = HistGradientBoostingClassifier(max_iter=100, max_depth=4, random_state=42).fit(
                    X2_tr_std, pos_tr.astype(int)
                )
                p_use_tr = clf_use.predict_proba(X2_tr_std)[:, 1]
                p_use_te = clf_use.predict_proba(X2_te_std)[:, 1]
                reg_cond_h = HistGradientBoostingRegressor(max_iter=100, max_depth=4, random_state=42).fit(
                    X2_tr_std[pos_tr], h_tr[pos_tr]
                )
                cond_h_tr = np.maximum(5.0, reg_cond_h.predict(X2_tr_std))
                cond_h_te = np.maximum(5.0, reg_cond_h.predict(X2_te_std))
                raw_exp_h_tr = p_use_tr * cond_h_tr
                cal_scale = float(np.mean(h_tr)) / max(float(np.mean(raw_exp_h_tr)), 1e-6)
                exp_h_te = np.maximum(1.0, (p_use_te * cond_h_te) * cal_scale)
            else:
                p_use_te = np.ones(len(df_t2_te), dtype=float)
                reg_hrs = HistGradientBoostingRegressor(max_iter=100, max_depth=4, random_state=42).fit(
                    X2_tr_std, h_tr
                )
                exp_h_te = np.maximum(5.0, reg_hrs.predict(X2_te_std))

            y_a_te = df_t2_te["y_drop_A_branch"].values.astype(float)
            y_b_te = df_t2_te["y_drop_B_branch"].values.astype(float)
            real_h_te = res_vec_t2["hours"].astype(float)
            exp_ito_gain_te = p_use_te * np.maximum(0.0, dr_aipw_t2)
            eff_per_hr = exp_ito_gain_te / np.maximum(10.0, exp_h_te)

            # Experiment A: Rein prospektives Stundenbudget (nur aus Trainingskohorte + n_test)
            prosp_spec = compute_prospective_hour_budget(h_tr, len(df_t2_te), budget_frac=0.10)
            prosp_bud = float(prosp_spec["target_hour_budget_h"])
            alloc_prosp_score = allocate_under_hour_budget(dr_aipw_t2, exp_h_te, prosp_bud)
            alloc_prosp_ratio = allocate_under_hour_budget(eff_per_hr, exp_h_te, prosp_bud)
            prosp_block = {
                "budget_derivation": prosp_spec,
                "rank_by_dr_score": evaluate_hour_allocation(
                    alloc_prosp_score.selected_mask,
                    y_full=y_a_te,
                    y_no=y_b_te,
                    realized_hours=real_h_te,
                    expected_hours=exp_h_te,
                    target_budget_h=prosp_bud,
                ),
                "rank_by_benefit_per_hour": evaluate_hour_allocation(
                    alloc_prosp_ratio.selected_mask,
                    y_full=y_a_te,
                    y_no=y_b_te,
                    realized_hours=real_h_te,
                    expected_hours=exp_h_te,
                    target_budget_h=prosp_bud,
                ),
            }

            # Experiment B: Retrospektiver Ressourcenabgleich auf die nachträglich beobachteten 10%-DR-Stunden
            dr_b10 = res_t2["policies_by_budget"]["budget_10pct"]["dr_aipw_cate"]
            retro_bud = float(dr_b10.get("realized_support_hours") or 0.0)
            retro_block: Optional[Dict[str, Any]] = None
            if retro_bud > 0.0:
                alloc_retro_score = allocate_under_hour_budget(dr_aipw_t2, exp_h_te, retro_bud)
                alloc_retro_ratio = allocate_under_hour_budget(eff_per_hr, exp_h_te, retro_bud)
                k10_hc = max(1, int(round(0.10 * len(df_t2_te))))
                m_hc_10 = np.zeros(len(df_t2_te), dtype=bool)
                m_hc_10[np.argsort(-dr_aipw_t2, kind="mergesort")[:k10_hc]] = True
                hc_eval = evaluate_hour_allocation(
                    m_hc_10,
                    y_full=y_a_te,
                    y_no=y_b_te,
                    realized_hours=real_h_te,
                    expected_hours=exp_h_te,
                    target_budget_h=retro_bud,
                )
                retro_score_eval = evaluate_hour_allocation(
                    alloc_retro_score.selected_mask,
                    y_full=y_a_te,
                    y_no=y_b_te,
                    realized_hours=real_h_te,
                    expected_hours=exp_h_te,
                    target_budget_h=retro_bud,
                )
                retro_ratio_eval = evaluate_hour_allocation(
                    alloc_retro_ratio.selected_mask,
                    y_full=y_a_te,
                    y_no=y_b_te,
                    realized_hours=real_h_te,
                    expected_hours=exp_h_te,
                    target_budget_h=retro_bud,
                )
                retro_block = {
                    "budget_derivation": {
                        "budget_mode": "retrospective_matched_to_realized_dr_hours",
                        "source": "Nachträglich beobachtete realisierte Stunden der 10-%-Kopfzahl-DR-Vergabe im Testset (kein Ex-ante-Budget!)",
                        "target_hour_budget_h": round(retro_bud, 2),
                    },
                    "headcount_10pct_dr_aipw": hc_eval,
                    "rank_by_dr_score": retro_score_eval,
                    "rank_by_benefit_per_hour": retro_ratio_eval,
                }
                # Abwärtskompatible Sicht (korrekt als retrospektiv beschriftet!)
                res_t2["hour_budget_greedy_comparison_at_10pct_hours"] = {
                    "matched_hour_budget_h": round(retro_bud, 2),
                    "budget_mode": "retrospective_matched_to_realized_dr_hours",
                    "headcount_10pct_dr_aipw": hc_eval,
                    "rank_by_dr_score_dr_aipw": retro_score_eval,
                    "benefit_per_hour_greedy_dr_aipw": retro_ratio_eval,
                }

            res_t2["hour_budget_allocation_experiments"] = {
                "endpoint": ENDPOINT_PRIMARY,
                "prospective_training_based": prosp_block,
                "retrospective_matched_to_realized_dr_hours": retro_block,
            }

        # AP 11.1: Parallele Policy-Auswertung für den strikt beobachteten Studienabbruch (`y_observed_dropout`, ohne Horizont-Aktive)
        n_boot_obs: Optional[int] = None
        if {"y_obs_drop_A_branch", "y_obs_drop_B_branch"}.issubset(df_t2_te.columns):
            n_boot_obs = min(int(n_boot), 200)
            obs_scores_map = dict(t2_scores_map)
            if exante_obs_scores_te is not None:
                obs_scores_map["exante_conditional_oracle_bound"] = exante_obs_scores_te
            res_t2["observed_dropout_only_policy"] = _evaluate_policy_strategies_on_test(
                y_full_te=df_t2_te["y_obs_drop_A_branch"].values.astype(float),
                y_no_te=df_t2_te["y_obs_drop_B_branch"].values.astype(float),
                strategy_scores=obs_scores_map,
                budgets=(0.10, 0.20),
                n_boot=n_boot_obs,
                seed=42,
                resource_vectors=res_vec_t2,
                endpoint=ENDPOINT_OBSERVED_DROPOUT,
            )
        res_t2["decision_point"] = "t0 = 2 (Ende Semester 2, nur aktive Studierende T_i > 2)"
        res_t2["counterfactual_worlds"] = "Branched Universe A_{>2} (Support ab Sem. 3) vs. Branched Universe B_{>2} (Kein Support ab Sem. 3)"
        res_t2["design_card"] = build_policy_design_card(
            horizon="t2",
            n_boot_primary=int(n_boot),
            n_boot_observed_dropout=n_boot_obs,
        )

    # Abwärtskompatible Top-Level-Felder verweisen auf das verzweigte Landmark-Experiment (bzw. t0 falls deaktiviert)
    primary = res_t2 if res_t2 is not None else res_t0
    return {
        "endpoint": primary.get("endpoint", ENDPOINT_PRIMARY),
        "primary_horizon": "t2_branched_landmark" if res_t2 is not None else "t0_enrollment",
        "n_test_students": primary["n_test_students"],
        "baseline_no_support_dropout_pct": primary["baseline_no_support_dropout_pct"],
        "full_support_100pct_dropout_pct": primary["full_support_100pct_dropout_pct"],
        "full_access_vs_no_access_arr_pp": primary["full_access_vs_no_access_arr_pp"],
        "theoretical_max_positive_arr_pp": primary["theoretical_max_positive_arr_pp"],
        "max_possible_cohort_arr_pp": primary["max_possible_cohort_arr_pp"],
        "ci95_uncertainty_scope": primary["ci95_uncertainty_scope"],
        "design_card": primary.get("design_card"),
        "policies_by_budget": primary["policies_by_budget"],
        "t0_enrollment": res_t0,
        "t2_branched_landmark": res_t2,
    }


# =============================================================================
# 4. Datengetriebener, nüchterner Markdown-Report mit @prov-Ausweisen
# =============================================================================

def _describe_direction(val: Optional[float], ci: Optional[List[float]] = None) -> str:
    """Erzeugt eine streng datengetriebene Richtungsbeschreibung ohne hartcodierte Wertung."""
    if val is None:
        return "nicht verfügbar (`null`)"
    if ci is not None and len(ci) == 2 and ci[0] <= 1.0 <= ci[1]:
        return f"Punktschätzer `{val:.4f}`, 95-%-KI schließt `1,00` ein"
    if val < 0.98:
        return f"risikosenkend geschätzt (`{val:.4f} < 1,00`)"
    if val > 1.02:
        return f"risikoerhöhend / selektionsverzerrt (`{val:.4f} > 1,00`)"
    return f"nahe Eins (`{val:.4f}`)"


def write_markdown_report(
    report_path: Path,
    json_path: Path,
    gt: Dict[str, Any],
    est_std: Dict[str, Any],
    est_ora: Dict[str, Any],
    policy: Dict[str, Any],
    project_root: Path,
) -> None:
    """Schreibt den datengetriebenen V5-Kausalbericht mit `@prov:`-Zahlenausweisen."""
    today = date.today().isoformat()
    ps = gt.get("principal_stratification_A_vs_B") or {}
    strata = ps.get("strata") or {}

    def _p(keypath: str, dec: int = 4, suffix: str = "", bold: bool = False, signed: bool = False) -> str:
        return prov_val(
            json_path, keypath, decimals=dec, decimal_comma=True,
            suffix=suffix, bold=bold, signed=signed, project_root=project_root,
        )

    pol_t0_20 = policy["t0_enrollment"]["policies_by_budget"]["budget_20pct"]
    has_t2 = policy.get("t2_branched_landmark") is not None

    lines = [
        "---",
        f"created: {today}",
        f"last_updated: {today}",
        "status: abgeschlossen",
        "tags: [kausalanalyse, ground-truth, principal-stratification, policy-targeting, dgp-v5]",
        "---",
        "",
        "# Kontrafaktischer Kausal-Benchmark, Principal Stratification & Policy-Targeting (DGP V5)",
        "",
        "> [!IMPORTANT]",
        f"> **Geltungsbereich:** Alle nachfolgenden Kennzahlen entstammen dem synthetischen Mehrwelten-Simulator (**DGP V{CONFIG.get('dgp_version', '5.1')}**). Sie prüfen, inwieweit statistische und neuronale Kausalschätzer unter beobachteter Krisen-Selbstselektion (*Confounding by Indication*) die im Simulator hinterlegten Wirkmechanismen rekonstruieren; sie stellen keinen empirischen Nachweis über reale Hochschulen dar.",
        "",
        "---",
        "",
        "## 1. Kontrafaktische Parallelwelten-Ground-Truth & Principal Stratification",
        "",
        "| Kontrast / Kennzahl | Fachlich | Überfachlich | Psychosozial | Gesamtpaket (Welt A vs. B) |",
        "| :--- | ---: | ---: | ---: | ---: |",
        f"| **Knockout Macro-RR (16 Sem.)** | {_p('simulator_ground_truth.knockout_rr.fachlich', bold=True)} | {_p('simulator_ground_truth.knockout_rr.ueberfachlich', bold=True)} | {_p('simulator_ground_truth.knockout_rr.psychosozial', bold=True)} | {_p('simulator_ground_truth.knockout_rr.total_A_vs_B', bold=True)} |",
        f"| **Knockout Macro-ARR (pp)** | {_p('simulator_ground_truth.knockout_arr_pp.fachlich', 2, ' pp', signed=True)} | {_p('simulator_ground_truth.knockout_arr_pp.ueberfachlich', 2, ' pp', signed=True)} | {_p('simulator_ground_truth.knockout_arr_pp.psychosozial', 2, ' pp', signed=True)} | {_p('simulator_ground_truth.knockout_arr_pp.total_A_vs_B', 2, ' pp', bold=True, signed=True)} |",
        f"| **ATT Knockout-RR (auf Nutzern)** | {_p('simulator_ground_truth.att_knockout_rr.fachlich')} | {_p('simulator_ground_truth.att_knockout_rr.ueberfachlich')} | {_p('simulator_ground_truth.att_knockout_rr.psychosozial')} | — |",
        "",
    ]

    if strata:
        lines.extend([
            "### 1.1 Principal Stratification der Verweildauer (Welt A vs. Welt B)",
            "",
            f"- **Naiver Gruppenvergleich aller Abbrechenden:** Welt A = {_p('simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_A', 2, ' Sem.')} vs. Welt B = {_p('simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_B', 2, ' Sem.')} (Differenz {_p('simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B', 2, ' Sem.', signed=True)}).",
            f"- **Identische `Always-Dropouts` ($Y_i(B)=1 \\land Y_i(A)=1$):** $n =$ {_p('simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', 0)} Personen; mittlere Studiendauer Welt A = {_p('simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_duration_A', 2, ' Sem.', bold=True)} vs. Welt B = {_p('simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_duration_B', 2, ' Sem.', bold=True)} ($\\Delta T =$ {_p('simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', 2, ' Sem.', bold=True, signed=True)}). Die Förderung verlängert bei dauerhaft Abbrechenden den Verbleib leicht; der niedrigere naive Gruppenschnitt in Welt A resultiert aus der veränderten Zusammensetzung der Abbrechenden ({_p('simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', 0)} nur ohne Förderung Abgebrochene mit Ø {_p('simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.mean_duration_B', 2, ' Sem.')} in Welt B gegenüber {_p('simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', 0)} nur mit Förderung Abgebrochenen).",
            "",
        ])

    lines.extend([
        "---",
        "",
        "## 2. Schätzer-Benchmark auf Beobachtungsdaten (Welt A) mit Estimand-Steckbrief",
        "",
        "| Verfahren & Modus | Zielgröße & Horizont | Fachlich | Überfachlich | Psychosozial | Datengetriebener Befund (`ueberfachlich`) |",
        "| :--- | :--- | ---: | ---: | ---: | :--- |",
        f"| **1. Naiv Unadjustiert (`standard`)** | Rohes Schritt-RR (1 Sem.) | {_p('estimators_standard.naive_unadjusted.fachlich')} | {_p('estimators_standard.naive_unadjusted.ueberfachlich')} | {_p('estimators_standard.naive_unadjusted.psychosozial')} | {_describe_direction(est_std['naive_unadjusted'].get('ueberfachlich'))} |",
        f"| **2a. Extended Cox PHReg (`standard`)** | Bedingte Schritt-HR (1 Sem.) | {_p('estimators_standard.extended_cox_tvc.fachlich')} | {_p('estimators_standard.extended_cox_tvc.ueberfachlich')} | {_p('estimators_standard.extended_cox_tvc.psychosozial')} | {_describe_direction(est_std['extended_cox_tvc'].get('ueberfachlich'), (est_std['extended_cox_tvc'].get('ci95') or {}).get('ueberfachlich'))} |",
        f"| **2b. Extended Cox PHReg (`oracle`)** | Bedingte Schritt-HR (1 Sem.) | {_p('estimators_oracle.extended_cox_tvc.fachlich')} | {_p('estimators_oracle.extended_cox_tvc.ueberfachlich')} | {_p('estimators_oracle.extended_cox_tvc.psychosozial')} | {_describe_direction(est_ora['extended_cox_tvc'].get('ueberfachlich'), (est_ora['extended_cox_tvc'].get('ci95') or {}).get('ueberfachlich'))} |",
        f"| **3a. Robins-2000 MSM (`cloglog`, `standard`)** | Marginale Schritt-HR (1 Sem.) | {_p('estimators_standard.msm_iptw_cloglog_hr.fachlich')} | {_p('estimators_standard.msm_iptw_cloglog_hr.ueberfachlich')} | {_p('estimators_standard.msm_iptw_cloglog_hr.psychosozial')} | {_describe_direction(est_std['msm_iptw_cloglog_hr'].get('ueberfachlich'), (est_std['msm_iptw_cloglog_hr'].get('ci95') or {}).get('ueberfachlich'))} |",
        f"| **3b. Robins-2000 MSM (`cloglog`, `oracle`)** | Marginale Schritt-HR (1 Sem.) | {_p('estimators_oracle.msm_iptw_cloglog_hr.fachlich')} | {_p('estimators_oracle.msm_iptw_cloglog_hr.ueberfachlich')} | {_p('estimators_oracle.msm_iptw_cloglog_hr.psychosozial')} | {_describe_direction(est_ora['msm_iptw_cloglog_hr'].get('ueberfachlich'), (est_ora['msm_iptw_cloglog_hr'].get('ci95') or {}).get('ueberfachlich'))} |",
        f"| **4a. Cross-Fitted Robinson DML (`standard`)** | Kontrafakt. `RR_step` (binär, 1 Sem.) | {_p('estimators_standard.dml_multivariate_robinson_rr_step_binary.fachlich')} | {_p('estimators_standard.dml_multivariate_robinson_rr_step_binary.ueberfachlich')} | {_p('estimators_standard.dml_multivariate_robinson_rr_step_binary.psychosozial')} | {_describe_direction(est_std['dml_multivariate_robinson_rr_step_binary'].get('ueberfachlich'), (est_std['dml_multivariate_robinson_rr_step_binary'].get('ci95') or {}).get('ueberfachlich'))} |",
        f"| **4b. Cross-Fitted Robinson DML (`oracle`)** | Kontrafakt. `RR_step` (binär, 1 Sem.) | {_p('estimators_oracle.dml_multivariate_robinson_rr_step_binary.fachlich')} | {_p('estimators_oracle.dml_multivariate_robinson_rr_step_binary.ueberfachlich')} | {_p('estimators_oracle.dml_multivariate_robinson_rr_step_binary.psychosozial')} | {_describe_direction(est_ora['dml_multivariate_robinson_rr_step_binary'].get('ueberfachlich'), (est_ora['dml_multivariate_robinson_rr_step_binary'].get('ci95') or {}).get('ueberfachlich'))} |",
        f"| **5a. Step G-Computation OOS (`standard`)** | Standardisiertes `RR_step` (1 Sem.) | {_p('estimators_standard.gcomp_step_standardized_rr.fachlich')} | {_p('estimators_standard.gcomp_step_standardized_rr.ueberfachlich')} | {_p('estimators_standard.gcomp_step_standardized_rr.psychosozial')} | {_describe_direction(est_std['gcomp_step_standardized_rr'].get('ueberfachlich'))} |",
        f"| **5b. Step G-Computation OOS (`oracle`)** | Standardisiertes `RR_step` (1 Sem.) | {_p('estimators_oracle.gcomp_step_standardized_rr.fachlich')} | {_p('estimators_oracle.gcomp_step_standardized_rr.ueberfachlich')} | {_p('estimators_oracle.gcomp_step_standardized_rr.psychosozial')} | {_describe_direction(est_ora['gcomp_step_standardized_rr'].get('ueberfachlich'))} |",
        "",
        "---",
        "",
        "## 3. Allokations-Evaluation unter Budgetrestriktion (Intention-to-Offer)",
        "",
        "### 3.1 Präventive Vergabe zu Studienbeginn (`t0 = 0`, 20 % Budget)",
        "",
        "| Strategie | Kohorten-Dropout | Kohorten-ARR | ATT auf Geförderten | Effektive NNT | Lift vs. Lotterie |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
    ])

    for pol_key, label in [
        ("random_lottery", "1. Zufalls-Lotterie"),
        ("admin_rule_2var", "2. 2-Variablen-Verwaltungsregel (`HZB + Erwerb`)"),
        ("ml_risk_score", "3. ML-Risikomodell (`standard`)"),
        ("t_learner_cate", "4a. T-Learner Uplift (`standard`)"),
        ("dr_aipw_cate", "4b. Cross-Fitted DR-AIPW Uplift (`standard`)"),
        ("oracle_risk_score", "5a. Orakel-Risiko (`oracle`, Lost-Causes-Test)"),
        ("oracle_features_paired_learner", "5b. Privilegierter Feature-Lerner (`oracle_features_paired_learner`)"),
    ]:
        base_kp = f"policy_targeting_showcase.t0_enrollment.policies_by_budget.budget_20pct.{pol_key}"
        nnt_cell = _p(f"{base_kp}.effective_nnt", 1) if pol_t0_20[pol_key]["effective_nnt"] is not None else "null"
        lines.append(
            f"| **{label}** | {_p(f'{base_kp}.cohort_dropout_rate_pct', 2, ' %')} | "
            f"{_p(f'{base_kp}.cohort_arr_pp', 2, ' pp', signed=True)} | "
            f"{_p(f'{base_kp}.targeted_group_att_pp', 2, ' pp', signed=True)} | "
            f"{nnt_cell} | {_p(f'{base_kp}.lift_vs_random', 2, '×')} |"
        )

    if has_t2:
        pol_t2_20 = policy["t2_branched_landmark"]["policies_by_budget"]["budget_20pct"]
        lines.extend([
            "",
            "### 3.2 Reaktive Verzweigungs-Vergabe nach Semester 2 (`t0 = 2 -> t = 3..16`, 20 % Budget)",
            "",
            "| Strategie (aktive Studierende `T_i > 2`) | Kohorten-Dropout | Kohorten-ARR | ATT auf Geförderten | Effektive NNT | Lift vs. Lotterie |",
            "| :--- | ---: | ---: | ---: | ---: | ---: |",
        ])
        for pol_key, label in [
            ("random_lottery", "1. Zufalls-Lotterie"),
            ("admin_rule_2var", "2. 2-Variablen-Regel (`GPA S1/S2 + Fails S1/S2`)"),
            ("ml_risk_score", "3. ML-Frühwarnung (`standard`, Landmark S1/S2)"),
            ("t_learner_cate", "4a. T-Learner Uplift (`standard`, S1/S2)"),
            ("dr_aipw_cate", "4b. Cross-Fitted DR-AIPW Uplift (`standard`, S1/S2)"),
            ("oracle_risk_score", "5a. Orakel-Risiko (`oracle`, Lost-Causes-Test)"),
            ("oracle_features_paired_learner", "5b. Privilegierter Feature-Lerner (`oracle_features_paired_learner`)"),
        ]:
            base_kp = f"policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_20pct.{pol_key}"
            nnt_cell = _p(f"{base_kp}.effective_nnt", 1) if pol_t2_20[pol_key]["effective_nnt"] is not None else "null"
            lines.append(
                f"| **{label}** | {_p(f'{base_kp}.cohort_dropout_rate_pct', 2, ' %')} | "
                f"{_p(f'{base_kp}.cohort_arr_pp', 2, ' pp', signed=True)} | "
                f"{_p(f'{base_kp}.targeted_group_att_pp', 2, ' pp', signed=True)} | "
                f"{nnt_cell} | {_p(f'{base_kp}.lift_vs_random', 2, '×')} |"
            )

    lines.extend([
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        "| Dokument | Themenbereich | Bezug |",
        "| :--- | :--- | :--- |",
        "| [Revisions-Berichtsheft Zahlen & Prosa](audit_berichtsheft_zahlen_und_prosa.md) | Qualitätssicherung (AP 0) | Prüfprotokoll aller `@prov`-Ausweise und Prosa-Regeln |",
        "| [Grundlagen Survival-Analyse und Zensierung](../04_causal_and_simulation/grundlagen_survival_analyse_und_zensierung.md) | Methodik | Counting-Process-Risikosets, Links-Trunkierung & BSS |",
        "",
    ])

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[INFO] Markdown-Benchmark-Report gespeichert: {report_path}")


def main(
    scenario_dir: Optional[Path] = None,
    out_json: Optional[Path] = None,
    report_md: Optional[Path] = None,
    population_seed: int = 99999,
    n_boot: int = 500,
    run_branched_t2: bool = True,
    require_clean_code: bool = False,
) -> Dict[str, Any]:
    t0 = time.time()
    root_dir = SRC_DIR.parent
    assert_clean_code_if_required(root_dir, require_clean_code=require_clean_code)
    if scenario_dir is None:
        v5_default = root_dir / "data_v5_grid" / "S01_baseline"
        scenario_dir = v5_default if v5_default.exists() else (root_dir / "data_v4_grid" / "S01_baseline")
    else:
        scenario_dir = Path(scenario_dir).resolve()
    u_a_dir = scenario_dir / "universe_A"

    print("=" * 78)
    print("  UNIFIED CAUSAL GROUND-TRUTH BENCHMARK & POLICY TARGETING SUITE (V5)")
    print(f"  Scenario Dir: {scenario_dir}")
    print("=" * 78)

    universes = load_universe_outcomes(scenario_dir)
    gt = compute_simulator_ground_truth(scenario_dir, universes)

    panel_std, feat_std, *_ = fb.build_semester_panel_df(u_a_dir, mode="standard", temporal="prev")
    est_std = run_causal_estimators_on_panel(panel_std, feat_std, mode="standard")

    panel_ora, feat_ora, *_ = fb.build_semester_panel_df(u_a_dir, mode="oracle", temporal="prev")
    est_ora = run_causal_estimators_on_panel(panel_ora, feat_ora, mode="oracle")

    panel_std_rc, feat_std_rc, *_ = fb.build_semester_panel_df(
        u_a_dir, mode="standard", temporal="prev", right_censor_timeout=True
    )
    est_std_rc = run_causal_estimators_on_panel(panel_std_rc, feat_std_rc, mode="standard")

    policy = run_policy_targeting_showcase(
        scenario_dir, universes, population_seed=population_seed, n_boot=n_boot, run_branched_t2=run_branched_t2
    )

    elapsed = round(time.time() - t0, 2)
    if out_json is None:
        out_json = root_dir / "outputs" / f"{scenario_dir.name}_v5" / "metrics" / "causal_ground_truth_benchmark.json"
    else:
        out_json = Path(out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    def _rel(p: Path) -> str:
        try:
            return p.resolve().relative_to(root_dir.resolve()).as_posix()
        except Exception:
            return str(p).replace("\\", "/")

    manifest_path = write_run_manifest(
        out_json.parent.parent,
        run_id=f"causal_benchmark_{scenario_dir.name}",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=population_seed,
        split_seed=42,
        n_students=int(len(universes["A"])) if "A" in universes else None,
        data_dir=_rel(scenario_dir),
        project_root=root_dir,
        require_clean_code=require_clean_code,
    )

    payload = {
        "scenario": scenario_dir.name,
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "endpoint": "y_noncompletion_h16",
        "scenario_dir": _rel(scenario_dir),
        "manifest_path": _rel(manifest_path),
        "elapsed_seconds": elapsed,
        "simulator_ground_truth": gt,
        "estimators_standard": est_std,
        "estimators_standard_right_censored_sem16": est_std_rc,
        "estimators_oracle": est_ora,
        "policy_targeting_showcase": policy,
    }

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=4, ensure_ascii=False)
    print(f"[INFO] JSON-Benchmark gespeichert: {out_json}")

    if report_md is not None:
        write_markdown_report(Path(report_md), out_json, gt, est_std, est_ora, policy, project_root=root_dir)

    print(f"[DONE] Abgeschlossen in {elapsed:.2f}s.")
    return payload


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Unified Causal Ground-Truth Benchmark & Policy Targeting Suite")
    ap.add_argument("--scenario_dir", type=str, default=None)
    ap.add_argument("--out_json", type=str, default=None)
    ap.add_argument("--report_md", type=str, default=None)
    ap.add_argument("--population_seed", type=int, default=99999)
    ap.add_argument("--n_boot", type=int, default=500)
    ap.add_argument("--no_branched_t2", action="store_true")
    ap.add_argument("--require_clean_code", action="store_true")
    cli_args = ap.parse_args()
    main(
        scenario_dir=Path(cli_args.scenario_dir) if cli_args.scenario_dir else None,
        out_json=Path(cli_args.out_json) if cli_args.out_json else None,
        report_md=Path(cli_args.report_md) if cli_args.report_md else None,
        population_seed=cli_args.population_seed,
        n_boot=cli_args.n_boot,
        run_branched_t2=not cli_args.no_branched_t2,
        require_clean_code=bool(cli_args.require_clean_code),
    )
