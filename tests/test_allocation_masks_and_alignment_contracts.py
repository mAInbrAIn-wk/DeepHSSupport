"""
Vertragstests für AP 19 (KI-gestütztes Code-/Methoden-Review #11, Release v5.13.0):
  - AP 19.1: Strenge Eingabevalidierung in `evaluate_hour_allocation` (`["False"]`, `[np.nan]`, `[2]`,
             nicht-binäre Outcomes, negative/NaN-Stunden), strikte Budgetschranke (`budget_tol=0.0`,
             kein `+1e-12`-Durchbruch), stetige Nullbudget-Semantik (`budget_h=0.0` mit `eh_i=0.0`)
             sowie exakter `0/1-Knapsack`-Optimierer (`allocate_optimal_knapsack_under_hour_budget`,
             inkl. Review-B-Gegenbeispiel: Budget 10 h -> Greedy 9 vs. Knapsack 12).
  - AP 19.2: Typ- und Missingness-treue Prüfung in `alignment.assert_aligned_covariates`
             (`np.nan` vs. `"nan"`, `None` vs. `"None"`, `1` vs. `"1"`, `int` vs. `str`).
  - AP 19.3: Kanonisches Endpunkt-Schema ohne Top-Level-`dropout_rates`, Zählidentitäten für
             `noncompletion_rates_h16` und `observed_dropout_rates` sowie `estimand_contract`.
  - AP 19.4 & 19.5: Verträge für sauberes `S01_baseline_v51/run_manifest.json` (`git_dirty_code=False`)
             und `knapsack_cost_stress_summary.json`.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from deepsupport.evaluation.alignment import assert_aligned_covariates
from deepsupport.evaluation.allocation import (
    allocate_optimal_knapsack_under_hour_budget,
    allocate_under_hour_budget,
    evaluate_hour_allocation,
)
from deepsupport.evaluation.causal_ground_truth_benchmark import compute_simulator_ground_truth
from deepsupport.evaluation.table_renderer import resolve_repo_root


REPO_ROOT = resolve_repo_root(__file__)


# ---------------------------------------------------------------------------
# AP 19.1: Strenge Verträge in allocation.py
# ---------------------------------------------------------------------------

def test_ap19_1_evaluate_hour_allocation_rejects_corrupt_masks():
    """Strings wie ['False'], NaN-Masken oder numerische Werte != {0, 1} müssen abgelehnt werden."""
    yf = np.array([0.0, 1.0])
    yn = np.array([1.0, 1.0])
    rh = np.array([10.0, 5.0])

    with pytest.raises(TypeError, match="Strings"):
        evaluate_hour_allocation(["False", "False"], y_full=yf, y_no=yn, realized_hours=rh)

    with pytest.raises(TypeError):
        evaluate_hour_allocation(np.array(["False", False], dtype=object), y_full=yf, y_no=yn, realized_hours=rh)

    with pytest.raises(TypeError):
        evaluate_hour_allocation(np.array([None, False], dtype=object), y_full=yf, y_no=yn, realized_hours=rh)

    with pytest.raises(ValueError, match="endliche Werte"):
        evaluate_hour_allocation(np.array([np.nan, 0.0]), y_full=yf, y_no=yn, realized_hours=rh)

    with pytest.raises(ValueError, match=r"\{0, 1\}"):
        evaluate_hour_allocation(np.array([2, 0]), y_full=yf, y_no=yn, realized_hours=rh)

    # Gültige bool- und {0, 1}-Masken funktionieren exakt identisch
    ev_bool = evaluate_hour_allocation(np.array([True, False]), y_full=yf, y_no=yn, realized_hours=rh)
    ev_int = evaluate_hour_allocation(np.array([1, 0]), y_full=yf, y_no=yn, realized_hours=rh)
    assert ev_bool == ev_int
    assert ev_bool["n_offered_access"] == 1
    assert ev_bool["cohort_arr_pp"] == pytest.approx(50.0)


def test_ap19_1_evaluate_hour_allocation_rejects_invalid_outcomes_and_hours():
    """Nicht-binäre/NaN-Outcomes und negative/NaN-Stunden müssen ValueError werfen."""
    mask = np.array([True, False], dtype=bool)
    ok_y = np.array([0.0, 1.0])
    ok_h = np.array([10.0, 5.0])

    with pytest.raises(ValueError, match="binäre Werte"):
        evaluate_hour_allocation(mask, y_full=np.array([0.5, 1.0]), y_no=ok_y, realized_hours=ok_h)

    with pytest.raises(ValueError, match="binäre Werte"):
        evaluate_hour_allocation(mask, y_full=ok_y, y_no=np.array([np.nan, 1.0]), realized_hours=ok_h)

    with pytest.raises(ValueError, match="nicht-negative"):
        evaluate_hour_allocation(mask, y_full=ok_y, y_no=ok_y, realized_hours=np.array([-1.0, 5.0]))

    with pytest.raises(ValueError, match="nicht-negative"):
        evaluate_hour_allocation(mask, y_full=ok_y, y_no=ok_y, realized_hours=np.array([np.nan, 5.0]))

    with pytest.raises(ValueError, match="nicht-negative"):
        evaluate_hour_allocation(
            mask, y_full=ok_y, y_no=ok_y, realized_hours=ok_h, expected_hours=np.array([-2.0, 1.0])
        )

    with pytest.raises(ValueError, match="dieselbe Länge"):
        evaluate_hour_allocation(
            mask, y_full=ok_y, y_no=ok_y, realized_hours=ok_h, expected_hours=np.array([1.0])
        )

    with pytest.raises(ValueError, match="target_budget_h"):
        evaluate_hour_allocation(mask, y_full=ok_y, y_no=ok_y, realized_hours=ok_h, target_budget_h=-5.0)


def test_ap19_1_strict_budget_without_1e12_leak_and_zero_budget_continuity():
    """Kein +1e-12-Budgetdurchbruch; stetige Nullbudget-Semantik bei kostenfreien Kandidaten."""
    # Review-B-Gegenbeispiel: 1.0000000000005 darf bei Budget 1.0 NICHT gewählt werden!
    res_strict = allocate_under_hour_budget(
        priority_scores=np.array([0.9]),
        expected_hours=np.array([1.0000000000005]),
        budget_h=1.0,
    )
    assert res_strict.n_offered == 0
    assert res_strict.expected_hours_total == 0.0
    assert res_strict.n_skipped_over_budget == 1

    # Stetige Nullbudget-Semantik (Standard: allow_zero_cost_at_zero_budget=True)
    scores_z = np.array([0.8, 0.5, -0.1])
    exp_h_z = np.array([5.0, 0.0, 0.0])
    res_zero_cont = allocate_under_hour_budget(scores_z, exp_h_z, budget_h=0.0)
    res_tiny_pos = allocate_under_hour_budget(scores_z, exp_h_z, budget_h=1e-9)
    assert res_zero_cont.selected_mask.tolist() == [False, True, False]
    assert res_zero_cont.selected_mask.tolist() == res_tiny_pos.selected_mask.tolist()
    assert res_zero_cont.expected_hours_total == 0.0
    assert res_zero_cont.n_skipped_over_budget == 1
    assert res_zero_cont.n_excluded_nonpositive == 1

    # Explizites Abschalten über allow_zero_cost_at_zero_budget=False bleibt möglich
    res_zero_strict = allocate_under_hour_budget(
        scores_z, exp_h_z, budget_h=0.0, allow_zero_cost_at_zero_budget=False
    )
    assert res_zero_strict.n_offered == 0
    assert res_zero_strict.n_skipped_over_budget == 2
    assert res_zero_strict.n_excluded_nonpositive == 1


def test_ap19_1_knapsack_beats_greedy_on_review_b_counterexample():
    """Review-B-Beispiel: Budget 10 h; (Nutzen 9, Kosten 10) vs. 2x (Nutzen 6, Kosten 5) -> Greedy 9 vs. Knapsack 12."""
    scores = np.array([9.0, 6.0, 6.0], dtype=float)
    exp_h = np.array([10.0, 5.0, 5.0], dtype=float)

    g_res = allocate_under_hour_budget(scores, exp_h, budget_h=10.0)
    k_res = allocate_optimal_knapsack_under_hour_budget(scores, exp_h, budget_h=10.0)

    assert g_res.selected_mask.tolist() == [True, False, False]
    assert float(np.sum(scores[g_res.selected_mask])) == pytest.approx(9.0)

    assert k_res.selected_mask.tolist() == [False, True, True]
    assert float(np.sum(scores[k_res.selected_mask])) == pytest.approx(12.0)
    assert k_res.expected_hours_total <= 10.0

    # Strikter Budget- und Nullbudget-Vertrag auch beim Knapsack-Löser
    k_strict = allocate_optimal_knapsack_under_hour_budget(
        np.array([0.9]), np.array([1.0000000000005]), budget_h=1.0
    )
    assert k_strict.n_offered == 0
    k_zero = allocate_optimal_knapsack_under_hour_budget(
        np.array([0.8, 0.5, -0.1]), np.array([5.0, 0.0, 0.0]), budget_h=0.0
    )
    assert k_zero.selected_mask.tolist() == [False, True, False]


# ---------------------------------------------------------------------------
# AP 19.2: Typ- und Missingness-treue Kovariaten-Ausrichtung in alignment.py
# ---------------------------------------------------------------------------

def test_ap19_2_alignment_rejects_nan_vs_literal_nan_and_mixed_types():
    """np.nan vs. 'nan', None vs. 'None', 1 vs. '1' und int vs. str dürfen nicht zusammenfallen."""
    # 1. np.nan vs. wörtlicher String "nan"
    df_l1 = pd.DataFrame({"studierenden_id": ["S1", "S2"], "kat": [np.nan, "A"]})
    df_r1 = pd.DataFrame({"studierenden_id": ["S1", "S2"], "kat": ["nan", "A"]})
    with pytest.raises(ValueError, match="Missingness-Mismatch"):
        assert_aligned_covariates(df_l1, df_r1, ["kat"], "L", "R")

    # 2. None vs. wörtlicher String "None"
    df_l2 = pd.DataFrame({"studierenden_id": ["S1", "S2"], "kat": [None, "B"]})
    df_r2 = pd.DataFrame({"studierenden_id": ["S1", "S2"], "kat": ["None", "B"]})
    with pytest.raises(ValueError, match="Missingness-Mismatch"):
        assert_aligned_covariates(df_l2, df_r2, ["kat"], "L", "R")

    # 3. Gemischte Object-Spalte: int 1 vs. str "1"
    df_l3 = pd.DataFrame({"studierenden_id": ["S1", "S2"], "mix": pd.Series([1, "A"], dtype=object)})
    df_r3 = pd.DataFrame({"studierenden_id": ["S1", "S2"], "mix": pd.Series(["1", "A"], dtype=object)})
    with pytest.raises(ValueError, match="Objekt-Kohorten-Abweichung"):
        assert_aligned_covariates(df_l3, df_r3, ["mix"], "L", "R")

    # 4. Numerische Spalte vs. String-Spalte
    df_l4 = pd.DataFrame({"studierenden_id": ["S1", "S2"], "code": [1, 2]})
    df_r4 = pd.DataFrame({"studierenden_id": ["S1", "S2"], "code": ["1", "2"]})
    with pytest.raises(ValueError, match="Schema-/Typ-Abweichung"):
        assert_aligned_covariates(df_l4, df_r4, ["code"], "L", "R")

    # 5. Identische Spalten mit echten fehlenden Werten & Kategorien bestehen sauber
    df_ok_l = pd.DataFrame({
        "studierenden_id": ["S2", "S1"],
        "kat": pd.Categorical(["A", None]),
        "num": [1.5, np.nan],
    })
    df_ok_r = pd.DataFrame({
        "studierenden_id": ["S1", "S2"],
        "kat": [None, "A"],
        "num": [np.nan, 1.5],
    })
    assert_aligned_covariates(df_ok_l, df_ok_r, ["kat", "num"], "L", "R")


# ---------------------------------------------------------------------------
# AP 19.3: Endpunkt-Zählidentitäten & sauberer Wegfall von Top-Level dropout_rates
# ---------------------------------------------------------------------------

def test_ap19_3_endpoint_counting_identities_and_no_top_level_dropout_rates(tmp_path: Path):
    df_a = pd.DataFrame({
        "studierenden_id": ["S1", "S2", "S3", "S4", "S5"],
        "status": ["abgeschlossen", "abgeschlossen", "abgeschlossen", "abgebrochen", "zeitueberschreitung"],
        "dropout": [0, 0, 0, 1, 1],
        "y_noncompletion_h16": [0, 0, 0, 1, 1],
        "y_observed_dropout": [0, 0, 0, 1, 0],
        "endpoint_state": ["abschluss", "abschluss", "abschluss", "beobachteter_abbruch", "aktiv_am_horizont"],
        "studiendauer_semester": [7, 8, 6, 3, 16],
    })
    df_b = pd.DataFrame({
        "studierenden_id": ["S1", "S2", "S3", "S4", "S5"],
        "status": ["abgeschlossen", "abgeschlossen", "abgebrochen", "exmatrikuliert", "zeitueberschreitung"],
        "dropout": [0, 0, 1, 1, 1],
        "y_noncompletion_h16": [0, 0, 1, 1, 1],
        "y_observed_dropout": [0, 0, 1, 1, 0],
        "endpoint_state": ["abschluss", "abschluss", "beobachteter_abbruch", "beobachteter_abbruch", "aktiv_am_horizont"],
        "studiendauer_semester": [7, 8, 4, 5, 16],
    })
    gt = compute_simulator_ground_truth(tmp_path, {"A": df_a, "B": df_b})
    assert "dropout_rates" not in gt
    assert "dropout_rates" not in gt["observed_dropout_sensitivity"]
    assert "estimand_contract" in gt
    ids = gt["endpoint_counting_identities"]
    assert ids["primary_noncompletion_h16"]["all_universes_verified"] is True
    assert ids["primary_noncompletion_h16"]["max_abs_diff"] == 0.0
    assert ids["secondary_observed_dropout"]["all_universes_verified"] is True
    assert ids["secondary_observed_dropout"]["max_abs_diff"] == 0.0
    assert gt["noncompletion_rates_h16"]["A"] == pytest.approx(2.0 / 5.0)
    assert gt["observed_dropout_sensitivity"]["observed_dropout_rates"]["A"] == pytest.approx(1.0 / 5.0)


# ---------------------------------------------------------------------------
# AP 19.4 & 19.5: Clean-Manifest- & Knapsack-Artefakt-Verträge
# ---------------------------------------------------------------------------

def test_ap19_5_canonical_s01_manifest_has_clean_code_and_matching_schema():
    man_p = REPO_ROOT / "outputs" / "S01_baseline_v51" / "run_manifest.json"
    gt_p = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "causal_ground_truth_benchmark.json"
    if not (man_p.exists() and gt_p.exists()):
        pytest.skip("S01_baseline_v51 Artefakte nicht vorhanden")
    man = json.loads(man_p.read_text(encoding="utf-8"))
    gt = json.loads(gt_p.read_text(encoding="utf-8"))["simulator_ground_truth"]
    if "endpoint_counting_identities" not in gt:
        pytest.skip("S01_baseline_v51 Clean-Rerun v5.13 noch nicht gelaufen")
    assert man["git_dirty_code"] is False, "Kanonisches S01_baseline_v51-Manifest muss git_dirty_code=False tragen!"
    assert "dropout_rates" not in gt
    assert gt["endpoint_counting_identities"]["primary_noncompletion_h16"]["max_abs_diff"] == 0.0
    assert gt["endpoint_counting_identities"]["secondary_observed_dropout"]["max_abs_diff"] == 0.0


def test_ap19_4_knapsack_and_cost_stress_summary_contract():
    ks_p = REPO_ROOT / "outputs" / "knapsack_and_cost_stress_v51" / "metrics" / "knapsack_cost_stress_summary.json"
    if not ks_p.exists():
        pytest.skip("knapsack_cost_stress_summary.json noch nicht erzeugt")
    d = json.loads(ks_p.read_text(encoding="utf-8"))
    assert int(d["n_seeds"]) == 20
    assert d["budget_mode"] == "prospective_training_based"
    for bk in ("budget_10pct_equiv_hours", "budget_20pct_equiv_hours"):
        blk = d["algorithm_comparison"][bk]
        for pol in ("dr_aipw_cate", "pilot_regime_cate", "oracle_features_paired_learner"):
            assert set(blk[pol].keys()) >= {"greedy_by_score", "greedy_by_benefit_per_hour", "optimal_knapsack_milp"}
    assert set(d["cost_misestimation_stress_10pct"].keys()) >= {
        "scale_0_7x_underest",
        "scale_1_0x_calibrated",
        "scale_1_3x_overest",
        "risk_correlated_underest",
    }
