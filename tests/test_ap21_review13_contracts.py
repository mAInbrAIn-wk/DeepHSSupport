"""
AP 21 (Review #13, Release v5.15.0) — Vertrags- & Regressionstests
==================================================================
Prüft alle acht Kernverträge aus AP 21 ohne schwere DL-Abhängigkeiten:
  1. AP 21.1: Knapsack-Strict-Modus (verschärfte Neulösung bei Gleitkomma-Überlauf,
     `RuntimeError` bei verbleibendem Überlauf unter `allow_suboptimal=False`,
     `optimality_status`-Differenzierung `optimal` vs. `optimal_within_requested_gap`
     vs. `feasible_repaired` + publizierte 280/280-Optimalität).
  2. AP 21.2: Kanonische Schlüsselnamen — AST-/Quelltext-Guard verbietet Alt-Aliasse
     (`always_dropouts`, `rescued_compliers`, `harmed_defiers`, `dropout_rates`) in
     `run_quickstart_demo.py`, `build_static_site.py`, `docs/site/index.html` und den
     neuen AP-21.5-SVG-Funktionen.
  3. AP 21.3: Vereinheitlichtes Quickstart-Onboarding (`[dev]` zuerst auf Bash & PowerShell).
  4. AP 21.4: Zentrales Ergebnisregister (`docs/site/results_registry.json`) — jede
     Kennzahl löst exakt über `resolve_json_keypath` auf ihre Quelle auf; kein `data.json`.
  5. AP 21.5: Beide neuen SVGs (`worlds_branching_timeline_v51.svg`,
     `individual_effect_2x2_v51.svg`) sind wohlgeformtes XML aus dem Register.
  6. AP 21.6: Neue Prosa-Regel `ENDPOINT_TERM_MISMATCH` in `prose_auditor.py`.
  7. AP 21.7: Geführter 3-Ansichten-Explorer (`docs/site/index.html`) mit Beobachter-
     Schalter, skalengetrennter Adjustierungsleiter (`RR` vs. `HR`), diskreten
     Budgetstufen und Unsicherheits-Umschalter (`Mittelwert-KI` vs. `Kohorten-Quantile`).
  8. AP 21.9: Opt-in-Kapazitäts-Crowding-Schalter (`crowding_efficacy_factor`) —
     bit-identisch bei `1.0` (`FROZEN_CONFIG_SHA256` unverändert), monotone Dämpfung
     bei `< 1.0` nach `crowding_after_fachsem`.
"""

from __future__ import annotations

import inspect
import json
import re
from pathlib import Path
from types import SimpleNamespace
import xml.etree.ElementTree as ET

import numpy as np
import pytest

from deepsupport.data_engine.config import (
    ALLOWED_SIM_RUNTIME_KEYS,
    CONFIG,
)
from deepsupport.simulation.export import compute_effective_sim_config_sha256
from deepsupport.evaluation import allocation as alloc_mod
from deepsupport.evaluation.prose_auditor import audit_prose_file
from deepsupport.evaluation.svg_charts import (
    render_capacity_crowding_svg,
    render_individual_effect_2x2_svg,
    render_worlds_branching_timeline_svg,
)
from deepsupport.evaluation.table_renderer import resolve_json_keypath
from deepsupport.simulation.engine import generiere_stammdaten, generiere_studierende, simuliere_verlaeufe

REPO_ROOT = Path(__file__).resolve().parents[1]


# =============================================================================
# 1. AP 21.1 — Knapsack-Strict-Modus & differenzierter optimality_status
# =============================================================================

def test_ap21_knapsack_strict_mode_resolves_slight_float_overflow(monkeypatch: pytest.MonkeyPatch) -> None:
    """Bei leichtem HiGHS-Gleitkommaüberlauf (> budget_h) löst strict-Modus einmal verschärft neu."""
    calls: list[float] = []

    def fake_milp(c, integrality, bounds, constraints, options):
        ub = float(constraints.ub[0])
        calls.append(ub)
        if len(calls) == 1:
            # Simuliert 1e-6-Gleitkommaüberlauf (wählt beide Elemente: Summe = 10.000001 > 10.0)
            return SimpleNamespace(
                status=0,
                success=True,
                message="Optimal (tiny tol overflow)",
                x=np.array([1.0, 1.0]),
                mip_gap=0.0,
            )
        # Zweiter Aufruf mit verschärfter Kapazität liefert exakt zulässige optimale Lösung
        return SimpleNamespace(
            status=0,
            success=True,
            message="Optimal (tightened)",
            x=np.array([1.0, 0.0]),
            mip_gap=0.0,
        )

    monkeypatch.setattr(alloc_mod, "milp", fake_milp)
    res = alloc_mod.allocate_optimal_knapsack_under_hour_budget(
        priority_scores=np.array([5.0, 2.0]),
        expected_hours=np.array([6.0, 4.000001]),
        budget_h=10.0,
        allow_suboptimal=False,
        mip_rel_gap=0.0,
    )
    assert len(calls) == 2
    assert calls[1] < calls[0]
    assert res.proven_optimal is True
    assert res.optimality_status == "optimal"
    assert res.expected_hours_total <= 10.0
    assert res.selected_mask.tolist() == [True, False]


def test_ap21_knapsack_strict_mode_raises_if_repaired_still_needed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Wenn selbst verschärfte Neulösung die Budgetschranke verletzt: RuntimeError im Strict-Modus."""
    def fake_milp_always_over(c, integrality, bounds, constraints, options):
        return SimpleNamespace(
            status=0,
            success=True,
            message="Always over",
            x=np.array([1.0, 1.0]),
            mip_gap=0.0,
        )

    monkeypatch.setattr(alloc_mod, "milp", fake_milp_always_over)
    with pytest.raises(RuntimeError, match="allow_suboptimal=False"):
        alloc_mod.allocate_optimal_knapsack_under_hour_budget(
            priority_scores=np.array([5.0, 2.0]),
            expected_hours=np.array([6.0, 4.000001]),
            budget_h=10.0,
            allow_suboptimal=False,
        )

    # Bei allow_suboptimal=True greift deterministische Reparatur mit ehrlichem Status
    res_relaxed = alloc_mod.allocate_optimal_knapsack_under_hour_budget(
        priority_scores=np.array([5.0, 2.0]),
        expected_hours=np.array([6.0, 4.000001]),
        budget_h=10.0,
        allow_suboptimal=True,
    )
    assert res_relaxed.proven_optimal is False
    assert res_relaxed.optimality_status == "feasible_repaired"
    assert res_relaxed.expected_hours_total <= 10.0


def test_ap21_knapsack_relaxed_gap_distinguishes_status(monkeypatch: pytest.MonkeyPatch) -> None:
    """Bei mip_rel_gap > 0 und Restlücke > 1e-6 ist optimality_status != 'optimal' und proven_optimal=False."""
    def fake_milp_gap(c, integrality, bounds, constraints, options):
        return SimpleNamespace(
            status=0,
            success=True,
            message="Within requested gap",
            x=np.array([1.0, 0.0]),
            mip_gap=0.02,
        )

    monkeypatch.setattr(alloc_mod, "milp", fake_milp_gap)
    res = alloc_mod.allocate_optimal_knapsack_under_hour_budget(
        priority_scores=np.array([5.0, 4.5]),
        expected_hours=np.array([6.0, 6.0]),
        budget_h=10.0,
        mip_rel_gap=0.05,
        allow_suboptimal=False,
    )
    assert res.optimality_status == "optimal_within_requested_gap"
    assert res.proven_optimal is False
    assert res.mip_rel_gap_requested == pytest.approx(0.05)
    assert res.mip_gap_achieved == pytest.approx(0.02)


def test_ap21_published_knapsack_summary_all_optimal_zero_repairs() -> None:
    """Publizierte Knapsack-Zusammenfassung erfüllt 280/280 optimal bei 0 Reparaturfällen."""
    kp = REPO_ROOT / "outputs" / "knapsack_and_cost_stress_v51" / "metrics" / "knapsack_cost_stress_summary.json"
    assert kp.exists()
    data = json.loads(kp.read_text(encoding="utf-8"))
    c = data["knapsack_solver_contract"]
    assert c["total_knapsack_solves"] == 280
    assert c["n_proven_optimal"] == 280
    assert c["n_repaired_solves"] == 0
    assert c["all_proven_optimal"] is True
    assert c["optimality_statuses_counts"] == {"optimal": 280}


# =============================================================================
# 2. AP 21.2 — Kanonische Schlüsselnamen (Verbot von Alt-Aliassen in neuem Code)
# =============================================================================

FORBIDDEN_LEGACY_KEYS = (
    "always_dropouts",
    "rescued_compliers",
    "harmed_defiers",
    "dropout_rates",
)


def test_ap21_no_legacy_aliases_in_quickstart_site_and_new_svgs() -> None:
    targets = {
        "run_quickstart_demo.py": (REPO_ROOT / "src" / "deepsupport" / "runners" / "run_quickstart_demo.py").read_text(encoding="utf-8"),
        "build_static_site.py": (REPO_ROOT / "scripts" / "build_static_site.py").read_text(encoding="utf-8"),
        "docs/site/index.html": (REPO_ROOT / "docs" / "site" / "index.html").read_text(encoding="utf-8"),
        "render_worlds_branching_timeline_svg": inspect.getsource(render_worlds_branching_timeline_svg),
        "render_individual_effect_2x2_svg": inspect.getsource(render_individual_effect_2x2_svg),
        "render_capacity_crowding_svg": inspect.getsource(render_capacity_crowding_svg),
    }
    for name, src in targets.items():
        for bad in FORBIDDEN_LEGACY_KEYS:
            pat = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(bad)}(?![A-Za-z0-9_])")
            assert pat.search(src) is None, f"Verbotener Alt-Alias {bad!r} in {name} gefunden!"


# =============================================================================
# 3. AP 21.3 — Vereinheitlichtes Quickstart-Onboarding auf Bash & PowerShell
# =============================================================================

def test_ap21_readme_quickstart_unified_dev_first() -> None:
    txt = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    qs_idx = txt.index("## Lokal ausprobieren")
    qs_block = txt[qs_idx : qs_idx + 2200]
    assert qs_block.count('pip install -e ".[dev]"') >= 2, "Beide OS-Blöcke müssen zuerst [dev] installieren."
    assert "~3 Minuten" in qs_block and "Demolauf" in qs_block


# =============================================================================
# 4. AP 21.4 — Zentrales Ergebnisregister als einzige Wahrheitsquelle
# =============================================================================

def test_ap21_results_registry_exact_resolution_and_single_source() -> None:
    reg_p = REPO_ROOT / "docs" / "site" / "results_registry.json"
    assert reg_p.exists()
    assert not (REPO_ROOT / "docs" / "site" / "data.json").exists(), "Veraltetes Zweit-Bundle data.json darf nicht mehr existieren."

    reg = json.loads(reg_p.read_text(encoding="utf-8"))
    entries = reg["entries"]
    assert len(entries) >= 80
    assert reg["n_entries"] == len(entries)

    cache: dict[str, object] = {}
    required_fields = (
        "id", "question", "label", "population", "decision_time",
        "intervention", "comparison", "endpoint", "unit",
        "uncertainty_type", "n_seeds", "artifact_path", "json_keypath",
        "value", "what_not_to_conclude",
    )
    for e in entries:
        for fld in required_fields:
            assert fld in e and e[fld] is not None and str(e[fld]).strip() != "", f"Feld {fld} fehlt in {e.get('id')}"
        ap = e["artifact_path"]
        if ap not in cache:
            cache[ap] = json.loads((REPO_ROOT / ap).read_text(encoding="utf-8"))
        raw = float(resolve_json_keypath(cache[ap], e["json_keypath"])) * float(e["scale"])
        assert abs(float(e["value"]) - raw) <= 0.051, (
            f"Registry-Abweichung für {e['id']}: value={e['value']} vs. raw={raw}"
        )


# =============================================================================
# 5. AP 21.5 — Zwei neue Kern-SVGs (gültiges XML & kanonische Zahlen)
# =============================================================================

def test_ap21_new_svgs_valid_xml_and_registry_numbers() -> None:
    branch_svg = REPO_ROOT / "docs" / "assets" / "worlds_branching_timeline_v51.svg"
    mat_svg = REPO_ROOT / "docs" / "assets" / "individual_effect_2x2_v51.svg"
    for p in (branch_svg, mat_svg):
        assert p.exists(), f"SVG fehlt: {p}"
        txt = p.read_text(encoding="utf-8")
        root = ET.fromstring(txt)
        assert root.tag.endswith("svg")
    b_txt = branch_svg.read_text(encoding="utf-8")
    assert "35,62 %" in b_txt and "27,83 %" in b_txt and "31,71 %" in b_txt
    m_txt = mat_svg.read_text(encoding="utf-8")
    assert "+3.940" in m_txt and "48" in m_txt and "Beobachtungswelt" in m_txt


# =============================================================================
# 6. AP 21.6 — Terminologie-Gate ENDPOINT_TERM_MISMATCH im Prosa-Auditor
# =============================================================================

def test_ap21_prose_auditor_endpoint_term_mismatch(tmp_path: Path) -> None:
    bad_md = tmp_path / "bad_endpoint.md"
    bad_md.write_text(
        "Im Simulator liegt die Abbruchquote bei 27,83 %<!-- @prov: x.json :: simulator_ground_truth.noncompletion_rates_h16.A -->.\n"
        "Die Nicht-Abschlussquote beträgt 27,75 %<!-- @prov: x.json :: simulator_ground_truth.observed_dropout_sensitivity.observed_dropout_rates.A -->.\n"
        "Der reine Teilnahmeeffekt liegt bei +4,26 pp<!-- @prov: x.json :: policy.full_access_vs_no_access_arr_pp -->.\n",
        encoding="utf-8",
    )
    findings = audit_prose_file(bad_md, project_root=REPO_ROOT, known_symbols=set())
    cats = [f.category for f in findings]
    assert cats.count("ENDPOINT_TERM_MISMATCH") == 3

    good_md = tmp_path / "good_endpoint.md"
    good_md.write_text(
        "Im Simulator liegt die Nicht-Abschlussquote bis Semester 16 bei 27,83 %<!-- @prov: x.json :: simulator_ground_truth.noncompletion_rates_h16.A -->.\n"
        "Der beobachtete Studienabbruch liegt bei 27,75 %<!-- @prov: x.json :: simulator_ground_truth.observed_dropout_sensitivity.observed_dropout_rates.A -->.\n"
        "Der Angebots-Regime-Effekt liegt bei +4,26 pp<!-- @prov: x.json :: policy.full_access_vs_no_access_arr_pp -->.\n",
        encoding="utf-8",
    )
    ok_findings = [f for f in audit_prose_file(good_md, project_root=REPO_ROOT, known_symbols=set()) if f.category == "ENDPOINT_TERM_MISMATCH"]
    assert ok_findings == []


# =============================================================================
# 7. AP 21.7 — Geführter 3-Ansichten-Result-Explorer (`docs/site/index.html`)
# =============================================================================

def test_ap21_guided_result_explorer_structure() -> None:
    html = (REPO_ROOT / "docs" / "site" / "index.html").read_text(encoding="utf-8")
    assert 'fetch("results_registry.json")' in html
    assert 'fetch("data.json")' not in html
    for marker in (
        'id="panel-risk"',
        'id="panel-effect"',
        'id="panel-alloc"',
        'id="btn-mat-obs"',
        'id="plot-ladder-rr"',
        'id="plot-ladder-hr"',
        'data-unc-mode="mean_ci"',
        'data-unc-mode="cohort_q"',
        "Was darf ich daraus nicht schließen?",
    ):
        assert marker in html, f"Explorer-Element fehlt: {marker}"
    # Keine pseudo-kontinuierlichen Slider mehr
    assert 'type="range"' not in html


# =============================================================================
# 8. AP 21.9 — Opt-in-Kapazitäts-Crowding-Schalter (Hash-Invarianz & Monotonie)
# =============================================================================

def test_ap21_crowding_switch_bit_invariant_at_default_and_attenuates_below_one() -> None:
    import copy

    assert "crowding_efficacy_factor" in ALLOWED_SIM_RUNTIME_KEYS
    assert "crowding_after_fachsem" in ALLOWED_SIM_RUNTIME_KEYS
    assert "crowding_efficacy_factor" not in CONFIG
    assert compute_effective_sim_config_sha256(CONFIG) == "0d9b31dc26c8a312d0da4e4d7415b06c5906e6b0b946987e7c70d90cec168b26"

    cfg_base = dict(CONFIG)
    cfg_base["n_studierende"] = 300
    stamm = generiere_stammdaten(cfg_base)
    stud = generiere_studierende(stamm, np.random.default_rng(202621), cfg=cfg_base)

    res_default = simuliere_verlaeufe(copy.deepcopy(stud), stamm, np.random.default_rng(202621), cfg=cfg_base, population_seed=202621)
    cfg_one = dict(cfg_base, crowding_efficacy_factor=1.0, crowding_after_fachsem=2)
    res_one = simuliere_verlaeufe(copy.deepcopy(stud), stamm, np.random.default_rng(202621), cfg=cfg_one, population_seed=202621)

    def _sig(students):
        return [
            (s.studierenden_id, s.abschluss_erreicht, s.abgebrochen, s.exmatrikuliert, len(s.einschreibungen), len(s.pruefungen))
            for s in students
        ]

    assert _sig(res_default) == _sig(res_one), "crowding_efficacy_factor=1.0 muss 100 % bit-identisch zu Default sein!"

    cfg_low = dict(cfg_base, crowding_efficacy_factor=0.25, crowding_after_fachsem=2)
    res_low = simuliere_verlaeufe(copy.deepcopy(stud), stamm, np.random.default_rng(202621), cfg=cfg_low, population_seed=202621)
    # Bis Semester 2 identisch, danach weniger Abschlüsse unter starker Überfüllung
    for s_def, s_low in zip(res_default, res_low):
        e_def_12 = [e for e in s_def.einschreibungen if e["fachsemester"] <= 2]
        e_low_12 = [e for e in s_low.einschreibungen if e["fachsemester"] <= 2]
        assert e_def_12 == e_low_12
    grad_def = sum(1 for s in res_default if s.abschluss_erreicht)
    grad_low = sum(1 for s in res_low if s.abschluss_erreicht)
    assert grad_low <= grad_def

    # Ungültiger Wertebereich wirft ValueError
    with pytest.raises(ValueError, match="crowding_efficacy_factor"):
        simuliere_verlaeufe(copy.deepcopy(stud), stamm, np.random.default_rng(1), cfg=dict(cfg_base, crowding_efficacy_factor=1.5), population_seed=1)


def test_ap21_published_capacity_crowding_lxc_results_and_svg() -> None:
    """Publizierter PythonLXC-Lauf AP 21.9 ist Clean-Commit, monoton in Teil A und valide im Register/SVG."""
    cr_p = REPO_ROOT / "outputs" / "capacity_crowding_v51" / "metrics" / "capacity_crowding_summary.json"
    mf_p = REPO_ROOT / "outputs" / "capacity_crowding_v51" / "run_manifest.json"
    svg_p = REPO_ROOT / "docs" / "assets" / "capacity_crowding_v51.svg"
    assert cr_p.exists() and mf_p.exists() and svg_p.exists()

    mf = json.loads(mf_p.read_text(encoding="utf-8"))
    assert mf["git_dirty"] is False
    assert mf["git_dirty_code"] is False
    assert mf["n_students"] == 20000

    cr = json.loads(cr_p.read_text(encoding="utf-8"))
    assert cr["n_seeds"] == 20
    pa = cr["direct_efficacy_decay"]
    assert pa["eff_100pct"]["full_access_prevented_per_1000"]["mean"] > pa["eff_050pct"]["full_access_prevented_per_1000"]["mean"] > pa["eff_020pct"]["full_access_prevented_per_1000"]["mean"]
    assert pa["eff_020pct"]["full_access_harmed_per_1000"]["mean"] > pa["eff_100pct"]["full_access_harmed_per_1000"]["mean"]

    pb_g1 = cr["endogenous_load_crowding"]["gamma_1_0"]
    assert pb_g1["budget_5pct"]["strategies"]["pilot_regime_cate"]["prevented_per_1000"]["mean"] > pb_g1["budget_20pct"]["strategies"]["pilot_regime_cate"]["prevented_per_1000"]["mean"]
    assert pb_g1["budget_15pct"]["paired_deltas"]["dr_minus_admin"]["mean"] > 0.0

    root = ET.fromstring(svg_p.read_text(encoding="utf-8"))
    assert root.tag.endswith("svg")
    html = (REPO_ROOT / "docs" / "site" / "index.html").read_text(encoding="utf-8")
    assert 'data-crowd-gamma="gamma_1_0"' in html
    assert 'id="plot-crowd-partb"' in html
