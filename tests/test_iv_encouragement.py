"""
Vertrags-Unit-Tests für die Encouragement-IV-Brücke (`Z -> A -> Y`, AP 7.2).
Prüft Monotonie (0 Defiers), exakte Ausschlussrestriktion auf Nicht-Compliers,
Wald-Identität (ITT / First-Stage == Wahrer Complier-LATE) sowie Estimand-Vertrag.
"""

from __future__ import annotations

import numpy as np

from deepsupport.causal.iv_encouragement import (
    estimate_iv_models,
    simulate_iv_potential_worlds,
)
from tests.test_comparison_contracts import validate_estimand_evaluation_record


def test_iv_monotonicity_exclusion_and_wald_identity():
    df_obs, gt = simulate_iv_potential_worlds(
        n_students=1500,
        population_seed=12345,
        uptake_boost_pp=0.25,
        effect_Channel_boost_override={"support_boost_psychosozial_soz": 0.35, "support_boost_psychosozial_mot": 0.15},
    )
    # 1. Strikte Monotonie: Keine Defiers
    assert gt["strata_shares_pct"]["defiers"] == 0.0
    assert gt["strata_shares_pct"]["compliers"] > 10.0

    # 2. Exakte Ausschlussrestriktion: Always-Takers & Never-Takers haben identische Outcomes Y(Z=1) == Y(Z=0)
    assert gt["exclusion_noncomplier_max_abs_diff"] == 0.0

    # 3. Exakte Angrist-Imbens-Rubin-Identität: ITT / First-Stage === Wahrer Complier-LATE
    assert abs(gt["wald_identity_ratio_pp"] - gt["true_late_pp"]) < 1e-3

    # 4. Starkes Instrument & konsistente Schätzer-Ausgabe
    est = estimate_iv_models(df_obs, n_boot_2sri=20, seed=42)
    assert est["first_stage_f_stat"] > 25.0
    assert est["wald_iv"]["exact_estimand_match_to_complier_late"] is True
    assert est["naive_unadjusted_diff"]["exact_estimand_match_to_complier_late"] is False

    # 5. Kompatibilität mit dem semantischen Estimand-Vertrag (AP 8.3)
    validate_estimand_evaluation_record({
        "exact_estimand_match": True,
        "bias": 0.12,
        "rmse": 1.45,
        "coverage_95_pct": 95.0,
    })
    validate_estimand_evaluation_record({
        "exact_estimand_match": False,
        "bias": None,
        "coverage_95_pct": None,
        "reference_gap": float(est["naive_unadjusted_diff"]["effect_pp"] - gt["true_late_pp"]),
    })
