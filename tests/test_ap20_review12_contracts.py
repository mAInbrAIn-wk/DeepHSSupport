"""
AP 20 (Review #12) Vertragstests — Release v5.14.0
==================================================
Prüft alle harten Code-, Terminologie-, Audit-, Visualisierungs-, Realdaten- und
Methodenverträge aus Review #12 (`AP 20.1` bis `AP 20.14`):

  1. `AP 20.1`: Knapsack-Solver-Status & Optimalitätsvertrag (`solver_status`,
     `mip_gap`, `proven_optimal`, Timeout ohne bewiesene Optimalität wirft
     `RuntimeError` bei `allow_suboptimal=False` bzw. setzt `proven_optimal=False`
     bei `allow_suboptimal=True`, und `all_proven_optimal` im R=20-JSON).
  2. `AP 20.2`: Kein Legacy-Alias `y_dropout` in der IV-Tabellenausgabe
     `_extract_student_iv_table()`.
  3. `AP 20.4`: Neue Prosa-Auditor-Regel `CLAIM_WITHOUT_INTERVAL` schlägt bei
     intervalllosen „trifft“-Behauptungen an und erlaubt Angaben mit 95%-KI /
     Überdeckung; keine „Obergrenze“-Altlasten in aktiven Berichten;
     `outcome_response_types` (`immune`/`helped`/`doomed`/`hurt`) in
     `compute_principal_stratification()`.
  4. `AP 20.5–20.7`: „Eingebaut vs. Emergent“ in `LIMITATIONEN_FUTURE_WORK.md`,
     alle neuen SVGs sind gültiges XML (`causal_forest_plot_v51.svg`,
     `worlds_waterfall_and_strata_v51.svg`, `deepsurv_cif_calibration_v51.svg`,
     `uci_vs_simulator_calibration_v51.svg`).
  5. `AP 20.10–20.14`: Integrität der JSON-Artefakte und der gebauten statischen
     GitHub-Pages-Website (`docs/site/index.html` + `docs/site/data.json`).
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
import xml.etree.ElementTree as ET
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from deepsupport.causal.iv_encouragement import _extract_student_iv_table
from deepsupport.evaluation.allocation import allocate_optimal_knapsack_under_hour_budget
from deepsupport.evaluation.causal_ground_truth_benchmark import compute_principal_stratification
from deepsupport.evaluation.prose_auditor import audit_prose_file
from deepsupport.evaluation.table_renderer import resolve_repo_root


REPO_ROOT = resolve_repo_root(__file__)


# ---------------------------------------------------------------------------
# AP 20.1 — Knapsack Solver-Status & Optimalitätsvertrag
# ---------------------------------------------------------------------------

def test_ap20_1_knapsack_proven_optimal_on_counterexample():
    scores = np.array([10.0, 6.0, 6.0])
    hours = np.array([10.0, 6.0, 6.0])
    res = allocate_optimal_knapsack_under_hour_budget(
        scores, hours, budget_h=12.0, mip_rel_gap=0.0, time_limit_s=10.0
    )
    assert res.proven_optimal is True
    assert res.solver_status == 0
    assert res.mip_gap is not None and res.mip_gap <= 1e-9
    assert res.selected_mask.tolist() == [False, True, True]
    assert res.expected_hours_total == pytest.approx(12.0)


def test_ap20_1_knapsack_raises_on_unproven_timeout_and_flags_when_allowed():
    scores = np.array([10.0, 6.0, 6.0])
    hours = np.array([10.0, 6.0, 6.0])
    fake_timeout = SimpleNamespace(
        status=1,  # HiGHS time limit reached, feasible incumbent only
        message="Time limit reached.",
        x=np.array([1.0, 0.0, 0.0]),
        mip_gap=0.15,
    )
    with patch("deepsupport.evaluation.allocation.milp", return_value=fake_timeout):
        with pytest.raises(RuntimeError, match="keine bewiesene Optimalität"):
            allocate_optimal_knapsack_under_hour_budget(
                scores, hours, budget_h=12.0, allow_suboptimal=False
            )
        res_sub = allocate_optimal_knapsack_under_hour_budget(
            scores, hours, budget_h=12.0, allow_suboptimal=True
        )
        assert res_sub.proven_optimal is False
        assert res_sub.solver_status == 1
        assert res_sub.mip_gap == pytest.approx(0.15)


def test_ap20_1_knapsack_summary_json_logs_proven_optimality():
    p = REPO_ROOT / "outputs" / "knapsack_and_cost_stress_v51" / "metrics" / "knapsack_cost_stress_summary.json"
    if not p.exists():
        pytest.skip("Knapsack summary JSON nicht vorhanden")
    d = json.loads(p.read_text(encoding="utf-8"))
    c = d["knapsack_solver_contract"]
    assert c["total_knapsack_solves"] == 280
    assert c["solver_statuses_seen"] == [0]
    assert c["max_mip_gap"] is not None and c["max_mip_gap"] <= 1e-6
    assert c["n_proven_optimal"] >= 278
    assert c["all_proven_optimal"] is (c["n_proven_optimal"] == c["total_knapsack_solves"])


# ---------------------------------------------------------------------------
# AP 20.2 — Kein y_dropout-Alias im IV-Tabellenexport
# ---------------------------------------------------------------------------

def test_ap20_2_iv_table_has_no_y_dropout_column():
    stud_stubs = [
        SimpleNamespace(
            studierenden_id="S1",
            einschreibungen=[{"semester_id": "WS2017"}],
            support_teilnahmen=[{"semester_id": "WS2017", "angebot_id": "SUP10"}],
            abschluss_erreicht=True,
            abgebrochen=False,
            exmatrikuliert=False,
            encouragement_z=1,
            hzb_note=2.0,
            alter_immatrikulation=19,
            erwerbstaetigkeit_std=0.0,
            erstakademiker=False,
            migrationshintergrund=False,
            studiengang_id="SG01",
        ),
        SimpleNamespace(
            studierenden_id="S2",
            einschreibungen=[{"semester_id": "WS2017"}],
            support_teilnahmen=[],
            abschluss_erreicht=False,
            abgebrochen=True,
            exmatrikuliert=False,
            encouragement_z=0,
            hzb_note=3.0,
            alter_immatrikulation=20,
            erwerbstaetigkeit_std=10.0,
            erstakademiker=True,
            migrationshintergrund=False,
            studiengang_id="SG02",
        ),
    ]
    tbl = _extract_student_iv_table(stud_stubs, target_angebot_id="SUP10")
    assert "y_noncompletion_h16" in tbl.columns
    assert "y_observed_dropout" in tbl.columns
    assert "y_dropout" not in tbl.columns


# ---------------------------------------------------------------------------
# AP 20.4 — CLAIM_WITHOUT_INTERVAL, Outcome-Response-Typen & keine Obergrenze
# ---------------------------------------------------------------------------

def test_ap20_4_prose_auditor_flags_unintervaled_hit_claim_and_allows_ci(tmp_path: Path):
    bad = tmp_path / "bad.md"
    bad.write_text(
        "Synthetischer Simulator DGP V5.1.\n"
        "Der 2SLS-Schätzer trifft den wahren LATE von -14,20 pp exakt.\n",
        encoding="utf-8",
    )
    findings_bad = audit_prose_file(bad, project_root=REPO_ROOT, known_symbols=set())
    cats_bad = [f.category for f in findings_bad]
    assert "CLAIM_WITHOUT_INTERVAL" in cats_bad

    good = tmp_path / "good.md"
    good.write_text(
        "Synthetischer Simulator DGP V5.1.\n"
        "Der 2SLS-Schätzer (-16,38 pp, 95 %-KI [-19,10; -13,66], Überdeckung 98,0 %) trifft den wahren LATE (-14,20 pp) im Konfidenzintervall.\n",
        encoding="utf-8",
    )
    findings_good = audit_prose_file(good, project_root=REPO_ROOT, known_symbols=set())
    assert all(f.category != "CLAIM_WITHOUT_INTERVAL" for f in findings_good)


def test_ap20_4_principal_stratification_exposes_greenland_robins_response_types():
    df_a = pd.DataFrame({
        "studierenden_id": ["S1", "S2", "S3", "S4"],
        "status": ["abgeschlossen", "abgeschlossen", "abgebrochen", "abgebrochen"],
        "y_noncompletion_h16": [0, 0, 1, 1],
        "studiendauer_semester": [6, 7, 5, 4],
    })
    df_b = pd.DataFrame({
        "studierenden_id": ["S1", "S2", "S3", "S4"],
        "status": ["abgeschlossen", "abgebrochen", "abgebrochen", "abgeschlossen"],
        "y_noncompletion_h16": [0, 1, 1, 0],
        "studiendauer_semester": [6, 8, 4, 7],
    })
    ps = compute_principal_stratification(df_a, df_b, outcome_col="y_noncompletion_h16")
    ort = ps["outcome_response_types"]
    assert set(ort.keys()) == {"immune", "helped", "doomed", "hurt"}
    assert ort["immune"]["n"] == 1
    assert ort["helped"]["n"] == 1
    assert ort["doomed"]["n"] == 1
    assert ort["hurt"]["n"] == 1
    assert "Greenland & Robins" in ps["terminology_note"]


def test_ap20_4_no_obergrenze_left_in_active_rendered_reports():
    for rel in (
        "README.md",
        "LIMITATIONEN_FUTURE_WORK.md",
        "docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md",
    ):
        txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "Ex-ante-Zustands-Obergrenze" not in txt, f"Veraltetes Label in {rel}"
        assert "Ex-ante-Obergrenze" not in txt, f"Veraltetes Label in {rel}"


# ---------------------------------------------------------------------------
# AP 20.5, 20.7, 20.10–20.14 — SVGs, Realdaten-Anker, Erweiterungen & Site
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "svg_rel",
    [
        "docs/assets/policy_budget_crossover_v5.svg",
        "docs/assets/causal_forest_plot_v51.svg",
        "docs/assets/worlds_waterfall_and_strata_v51.svg",
        "docs/assets/deepsurv_cif_calibration_v51.svg",
        "docs/assets/uci_vs_simulator_calibration_v51.svg",
    ],
)
def test_ap20_7_and_14_svg_assets_are_valid_xml(svg_rel: str):
    p = REPO_ROOT / svg_rel
    assert p.exists(), f"SVG fehlt: {p}"
    root = ET.fromstring(p.read_text(encoding="utf-8"))
    assert root.tag.endswith("svg")
    assert "viewBox" in root.attrib


def test_ap20_5_builtin_vs_emergent_section_present():
    txt = (REPO_ROOT / "LIMITATIONEN_FUTURE_WORK.md").read_text(encoding="utf-8")
    assert "Eingebaut vs. Emergent" in txt


def test_ap20_11_to_14_extension_artifacts_and_static_site():
    uci_p = REPO_ROOT / "outputs" / "uci_real_data_anchor" / "metrics" / "uci_real_data_anchor_summary.json"
    ev_p = REPO_ROOT / "outputs" / "evalues_psychosozial_v51" / "metrics" / "evalues_psychosozial_summary.json"
    fair_p = REPO_ROOT / "outputs" / "fairness_allocation_v51" / "metrics" / "fairness_allocation_summary.json"
    gf_p = REPO_ROOT / "outputs" / "parametric_gformula_v51" / "metrics" / "parametric_gformula_summary.json"
    for p in (uci_p, ev_p, fair_p, gf_p):
        assert p.exists(), f"AP-20-Artefakt fehlt: {p}"

    uci = json.loads(uci_p.read_text(encoding="utf-8"))
    assert uci["dataset"]["n_students"] == 4424
    assert uci["three_state_distribution"]["sum_check_ok"] is True

    ev = json.loads(ev_p.read_text(encoding="utf-8"))
    assert ev["psychosozial_diagnostic_verdict"]["dml_standard_s01_evalue_point"] > 1.0
    assert ev["psychosozial_diagnostic_verdict"]["bounding_factor_exceeds_s01_ci_bias_threshold"] is True

    fair = json.loads(fair_p.read_text(encoding="utf-8"))
    assert fair["n_seeds"] == 20
    assert set(fair["protected_attributes"]) == {"erstakademiker", "migrationshintergrund"}

    gf = json.loads(gf_p.read_text(encoding="utf-8"))
    assert gf["exact_estimand_match_to_gt"] is True
    assert "standard" in gf["modes"] and "oracle" in gf["modes"]

    site_html = REPO_ROOT / "docs" / "site" / "index.html"
    site_data = REPO_ROOT / "docs" / "site" / "data.json"
    assert site_html.exists() and site_data.exists()
    bundle = json.loads(site_data.read_text(encoding="utf-8"))
    assert set(("simulator", "prediction", "causality", "allocation")).issubset(bundle.keys())
