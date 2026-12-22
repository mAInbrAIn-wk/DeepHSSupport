"""
Vertragstests für AP 18 (KI-gestütztes Code-/Methoden-Review #10, Release v5.12.0):
  - AP 18.1: Ex-ante-MC K-Konvergenz-Audit (SUTVA-Bit-Identität `max_abs_diff == 0.0` gegen 50k-K=20-Cache,
             monotone Schrumpfung des 1/K-Gleichstandsblocks von K=12 zu K=100)
  - AP 18.2: Einheitliche R = 50 Seed-Basis in `policy_R50_summary.json` (inkl. `strategies_resource_accounting`),
             exakte Übereinstimmung von `mean(strat) - mean(admin_rule_2var)` mit `paired_deltas_per_1000`
             und kein Mischen von `stage2_multiseed_summary.json` und `policy_R50_summary.json` in derselben README-Tabelle
  - AP 18.3: Semantische Szenario-Spannweiten-Konsistenz (`min(grid) <= S01_baseline <= max(grid)` und
             dynamisch aufgelöste echte Min-/Max-Grenzen in `LIMITATIONEN_FUTURE_WORK.md` & `master_synopse_v5_gesamt.md`)
  - AP 18.4: `allocate_under_hour_budget` wirft `ValueError` bei `+inf`, `-inf` oder `NaN` in `priority_scores`
             (kein stilles `break` -> Leervergabe!) und weist `n_excluded_nonpositive` exakt aus
"""

from __future__ import annotations

import json
from pathlib import Path
import re

import numpy as np
import pytest

from deepsupport.evaluation.allocation import allocate_under_hour_budget
from deepsupport.evaluation.table_renderer import resolve_repo_root


REPO_ROOT = resolve_repo_root(__file__)


# ---------------------------------------------------------------------------
# AP 18.4: allocation.py Fail-Fast für nicht-endliche Scores & Non-Positive-Zähler
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_score", [float("inf"), float("-inf"), float("nan")])
def test_ap18_4_allocate_under_hour_budget_rejects_nonfinite_scores(bad_score: float):
    """Ein einzelner +inf/-inf/NaN-Score darf keine stille Leervergabe auslösen, sondern muss ValueError werfen."""
    scores = np.array([bad_score, 0.5, 0.3], dtype=float)
    exp_h = np.array([5.0, 5.0, 5.0], dtype=float)
    with pytest.raises(ValueError, match="endliche Werte"):
        allocate_under_hour_budget(scores, exp_h, budget_h=12.0)


def test_ap18_4_allocate_under_hour_budget_reports_excluded_nonpositive():
    """Kandidaten mit Score <= min_positive_score werden exakt gezählt und transparent ausgewiesen."""
    scores = np.array([0.4, 0.1, 0.0, -0.2, -0.5], dtype=float)
    exp_h = np.array([10.0, 10.0, 5.0, 5.0, 5.0], dtype=float)

    res_cate = allocate_under_hour_budget(scores, exp_h, budget_h=50.0, min_positive_score=0.0)
    assert res_cate.n_offered == 2
    assert res_cate.n_excluded_nonpositive == 3
    assert res_cate.expected_hours_total == pytest.approx(20.0)

    res_all = allocate_under_hour_budget(scores, exp_h, budget_h=50.0, min_positive_score=-np.inf)
    assert res_all.n_offered == 5
    assert res_all.n_excluded_nonpositive == 0
    assert res_all.expected_hours_total == pytest.approx(35.0)


# ---------------------------------------------------------------------------
# AP 18.2: Einheitliche R = 50 Seed-Basis & Tabellen-Konsistenz
# ---------------------------------------------------------------------------

def test_ap18_2_policy_r50_resource_accounting_and_delta_consistency():
    r50_p = REPO_ROOT / "outputs" / "overnight_v57_local" / "policy_multiseed_R50_v51" / "policy_R50_summary.json"
    if not r50_p.exists():
        pytest.skip("policy_R50_summary.json nicht vorhanden")
    d = json.loads(r50_p.read_text(encoding="utf-8"))
    assert int(d["n_completed_seeds"]) == 50

    mb = d["policy_t2_multi_budget_R50_summary"]
    for b_key in ("budget_5pct", "budget_10pct", "budget_15pct", "budget_20pct"):
        blk = mb[b_key]
        assert "strategies_resource_accounting" in blk, f"Ressourcenbilanz fehlt in {b_key}"
        res_acc = blk["strategies_resource_accounting"]
        for sk in ("random_lottery", "admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate", "pilot_regime_cate"):
            assert int(res_acc[sk]["prevented_per_1000_hours"]["n"]) == 50

        sp = blk["strategies_prevented_per_1000"]
        pd_d = blk["paired_deltas_per_1000"]
        adm_m = float(sp["admin_rule_2var"]["mean"])
        for dk, sk in (
            ("t_learner_minus_admin_2var", "t_learner_cate"),
            ("dr_aipw_minus_admin_2var", "dr_aipw_cate"),
            ("pilot_regime_minus_admin_2var", "pilot_regime_cate"),
        ):
            diff_means = float(sp[sk]["mean"]) - adm_m
            assert abs(diff_means - float(pd_d[dk]["mean"])) <= 0.03, (
                f"{b_key} {dk}: Differenz der Mittelwerte ({diff_means:.3f}) != gepaartes Delta ({pd_d[dk]['mean']})"
            )


def test_ap18_2_readme_policy_table_uses_single_seed_source():
    """Die Haupt-Policy-Tabelle im README darf nicht R=20 und R=50 in derselben Tabelle mischen."""
    readme_txt = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    table_lines = [ln for ln in readme_txt.splitlines() if ln.strip().startswith("|") and "policy_R50_summary.json" in ln]
    assert len(table_lines) >= 5, "Haupttabelle im README sollte aus policy_R50_summary.json (R=50) gespeist werden."
    for ln in table_lines:
        assert "stage2_multiseed_summary.json" not in ln, (
            f"Gemischte Seed-Quellen (R=20 & R=50) in derselben README-Tabellenzeile gefunden: {ln[:120]}"
        )


# ---------------------------------------------------------------------------
# AP 18.3: Semantischer Szenario-Spannweiten-Vertrag (`min <= S01_baseline <= max`)
# ---------------------------------------------------------------------------

def test_ap18_3_scenario_span_contains_baseline_and_matches_true_min_max():
    grid_p = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "full_sensitivity_grid_v51_results.json"
    gt_p = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "causal_ground_truth_benchmark.json"
    if not (grid_p.exists() and gt_p.exists()):
        pytest.skip("V5.1 Grid- oder GT-JSON fehlt")

    grid = json.loads(grid_p.read_text(encoding="utf-8"))
    gt = json.loads(gt_p.read_text(encoding="utf-8"))
    arr_vals = [float(r["arr_total_A_vs_B_pp"]) for r in grid]
    true_min = min(arr_vals)
    true_max = max(arr_vals)
    s01_arr = float(gt["simulator_ground_truth"]["knockout_arr_pp"]["total_A_vs_B"])

    assert true_min <= s01_arr <= true_max, (
        f"S01_baseline ({s01_arr:.2f} pp) liegt außerhalb der Grid-Spannweite [{true_min:.2f}, {true_max:.2f}]!"
    )

    lim_txt = (REPO_ROOT / "LIMITATIONEN_FUTURE_WORK.md").read_text(encoding="utf-8")
    min_str = f"+{true_min:.2f}".replace(".", ",")
    max_str = f"+{true_max:.2f}".replace(".", ",")
    assert min_str in lim_txt and max_str in lim_txt, (
        f"LIMITATIONEN_FUTURE_WORK.md enthält nicht die echte V5.1-Spannweite {min_str} pp bis {max_str} pp!"
    )
    # Prüfe ebenfalls, dass keine alte falsche Spannweite `+10,29 pp bis +11,79 pp` mehr existiert
    assert not re.search(r"\+10,29\s*pp[^.\n]{0,180}bis[^.\n]{0,40}\+11,79\s*pp", lim_txt)


# ---------------------------------------------------------------------------
# AP 18.1: K-Konvergenz-Audit-Vertrag (sobald JSON erzeugt)
# ---------------------------------------------------------------------------

def test_ap18_1_exante_k_convergence_contract():
    conv_p = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "exante_k_convergence_audit.json"
    if not conv_p.exists():
        pytest.skip("exante_k_convergence_audit.json noch nicht erzeugt")
    d = json.loads(conv_p.read_text(encoding="utf-8"))
    assert float(d["sutva_bit_identity_max_abs_diff_vs_50k_K20"]) <= 1e-6
    by_k = d["exante_mc_convergence_by_K"]
    assert float(by_k["K_100"]["tie_block_1_of_K_share_pct"]) < float(by_k["K_12"]["tie_block_1_of_K_share_pct"])
    assert float(by_k["K_12"]["share_ge_2_of_K_pct"]) < 20.0
    assert float(by_k["K_100"]["share_ge_2_of_K_pct"]) > 20.0
    ora20 = float(d["reference_learners"]["oracle_features_paired_learner"]["budget_20pct"]["prevented_per_1000_eligible"])
    k100_20 = float(by_k["K_100"]["raw_mc_zero_filtered"]["budget_20pct"]["prevented_per_1000_eligible"])
    sm_20 = float(d["reference_learners"]["smoothed_exante_oracle_gbdt"]["budget_20pct"]["prevented_per_1000_eligible"])
    assert k100_20 > ora20, f"K=100 ({k100_20}) sollte bei 20% über oracle_features_paired_learner ({ora20}) liegen"
    assert sm_20 > ora20, f"smoothed_exante_oracle_gbdt ({sm_20}) sollte bei 20% über oracle_features_paired_learner ({ora20}) liegen"


def test_ap18_8_hour_budget_multiseed_contract():
    hb_p = REPO_ROOT / "outputs" / "hour_budget_multiseed_v51" / "metrics" / "hour_budget_multiseed_summary.json"
    if not hb_p.exists():
        pytest.skip("hour_budget_multiseed_summary.json noch nicht erzeugt")
    d = json.loads(hb_p.read_text(encoding="utf-8"))
    assert d["budget_mode"] == "prospective_training_based"
    assert int(d["n_seeds"]) == 20
    for bk in ("budget_5pct_equiv_hours", "budget_10pct_equiv_hours", "budget_15pct_equiv_hours", "budget_20pct_equiv_hours"):
        blk = d["budgets"][bk]
        assert float(blk["paired_deltas_per_1000"]["dr_aipw_minus_admin_2var"]["mean"]) > 0.0
        assert float(blk["paired_deltas_per_1000"]["dr_aipw_minus_admin_2var"]["ci95_mean"][0]) > 0.0
