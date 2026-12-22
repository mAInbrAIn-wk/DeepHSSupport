"""
Vertragstests für AP 16 (KI-gestütztes Code-/Methoden-Review #9, Release v5.10.0):
  - AP 16.1: Stundenbudget-Allokation (`allocation.py`):
      * Zwei-Personen-Gegenbeispiel (Budget 10 h; Bedarf 20 h und 8 h -> nur Person 2)
      * Invarianz der eingefrorenen Auswahlmaske gegenüber Änderungen realisierter Test-Stunden
      * Randomisierte Property-Prüfung: `expected_hours_total <= budget_h` für jede Eingabe
  - AP 16.2: Kanonische Endpunktnamen (`noncompletion_rates_h16` vs. `observed_dropout_rates`)
             an einer Fixture mit exakt einer am Horizont aktiven Person
  - AP 16.3: Laufzeit-Metadaten (keine fest kodierten `DEEPSUPPORT V5.x`-Print-Banner in `src/`;
             dynamische `n_boot`-Angaben in `build_policy_design_card`)
  - AP 16.4: Richtungs-Gate (`DIRECTION_MISMATCH`) im `provenance_auditor`
  - AP 16.7: Echter GFM-Tabellen-Render-Test (`markdown-it-py`) über alle 7 CI-Dokumente
  - AP 16.9: Seed-Offset-+100-Kollisions-Guard für die 16-Zellen-Entscheidungskarte (`60000..75009`)
"""

from __future__ import annotations

from html.parser import HTMLParser
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
import pytest

from deepsupport.evaluation.allocation import (
    allocate_under_hour_budget,
    compute_prospective_hour_budget,
    evaluate_hour_allocation,
)
from deepsupport.evaluation.causal_ground_truth_benchmark import (
    build_policy_design_card,
    compute_simulator_ground_truth,
)
from deepsupport.evaluation.provenance_auditor import audit_markdown_file
from deepsupport.evaluation.table_renderer import resolve_repo_root


REPO_ROOT = resolve_repo_root(__file__)

CI_DOCS = (
    "README.md",
    "README_EN.md",
    "LIMITATIONEN_FUTURE_WORK.md",
    "docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md",
    "docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md",
    "docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md",
    "docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md",
    "docs/04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md",
    "docs/VERIFICATION_WALKTHROUGH.md",
    "docs/EXECUTIVE_SUMMARY_EN.md",
)


# ---------------------------------------------------------------------------
# AP 16.1: Stundenbudget-Verträge (Verhaltenstests)
# ---------------------------------------------------------------------------

def test_ap16_1_two_person_hour_budget_counterexample():
    """Review-#9-Gegenbeispiel: Budget 10 h; Person 0 braucht 20 h, Person 1 braucht 8 h -> nur Person 1."""
    scores = np.array([1.0, 0.5], dtype=float)
    exp_h = np.array([20.0, 8.0], dtype=float)
    res = allocate_under_hour_budget(scores, exp_h, budget_h=10.0)
    assert res.selected_mask.tolist() == [False, True]
    assert res.n_offered == 1
    assert res.expected_hours_total == pytest.approx(8.0)
    assert res.expected_hours_total <= res.budget_hours
    assert res.n_skipped_over_budget == 1

    # Wenn niemand ins Budget passt, wird niemand ausgewählt (kein First-Person-Bypass!)
    res_none = allocate_under_hour_budget(scores, np.array([20.0, 15.0]), budget_h=10.0)
    assert res_none.selected_mask.tolist() == [False, False]
    assert res_none.n_offered == 0
    assert res_none.expected_hours_total == 0.0


def test_ap16_1_selection_invariance_to_realized_test_hours():
    """Änderungen realisierter Test-Stunden dürfen die Auswahlmaske nicht verändern, wohl aber die Bewertung."""
    rng = np.random.default_rng(161)
    train_hours = rng.uniform(5.0, 60.0, size=200)
    prosp = compute_prospective_hour_budget(train_hours, n_eligible_target=40, budget_frac=0.10)
    bud = prosp["target_hour_budget_h"]

    scores = rng.uniform(0.01, 0.30, size=40)
    exp_h = rng.uniform(8.0, 50.0, size=40)
    y_no = rng.integers(0, 2, size=40).astype(float)
    y_full = np.where((y_no == 1.0) & (rng.random(40) < 0.35), 0.0, y_no)

    # Einfrieren der Auswahl ausschließlich aus (scores, exp_h, bud)
    alloc_1 = allocate_under_hour_budget(scores, exp_h, bud)
    alloc_2 = allocate_under_hour_budget(scores, exp_h, bud)
    assert np.array_equal(alloc_1.selected_mask, alloc_2.selected_mask)

    real_h_orig = rng.uniform(10.0, 70.0, size=40)
    real_h_doubled = real_h_orig * 2.0

    ev_orig = evaluate_hour_allocation(
        alloc_1.selected_mask,
        y_full=y_full,
        y_no=y_no,
        realized_hours=real_h_orig,
        expected_hours=exp_h,
        target_budget_h=bud,
    )
    ev_doubled = evaluate_hour_allocation(
        alloc_2.selected_mask,
        y_full=y_full,
        y_no=y_no,
        realized_hours=real_h_doubled,
        expected_hours=exp_h,
        target_budget_h=bud,
    )

    assert ev_orig["n_offered_access"] == ev_doubled["n_offered_access"]
    assert ev_orig["expected_support_hours_exante"] == ev_doubled["expected_support_hours_exante"]
    assert ev_orig["cohort_arr_pp"] == ev_doubled["cohort_arr_pp"]
    assert ev_doubled["realized_support_hours"] == pytest.approx(2.0 * ev_orig["realized_support_hours"], abs=0.05)
    if ev_orig["prevented_per_1000_hours"] is not None and ev_orig["prevented_per_1000_hours"] != 0.0:
        assert ev_doubled["prevented_per_1000_hours"] == pytest.approx(0.5 * ev_orig["prevented_per_1000_hours"], abs=0.05)


def test_ap16_1_randomized_hour_budget_bound_invariant():
    """Für 100 zufällige Eingaben gilt stets expected_hours_total <= budget_h."""
    rng = np.random.default_rng(202616)
    for _ in range(100):
        n = int(rng.integers(1, 50))
        scores = rng.normal(0.05, 0.15, size=n)
        exp_h = rng.uniform(0.5, 80.0, size=n)
        bud = float(rng.uniform(0.0, 300.0))
        res = allocate_under_hour_budget(scores, exp_h, bud)
        assert res.expected_hours_total <= bud + 1e-9
        assert float(np.sum(exp_h[res.selected_mask])) == pytest.approx(res.expected_hours_total, abs=1e-9)
        if np.any(res.selected_mask):
            assert bool(np.all(scores[res.selected_mask] > 0.0))


# ---------------------------------------------------------------------------
# AP 16.2: Endpunktnamen & Ein-Personen-Horizont-Gegenbeispiel
# ---------------------------------------------------------------------------

def test_ap16_2_single_horizon_active_student_separates_endpoints(tmp_path: Path):
    """Genau 1 am Horizont aktive Person -> noncompletion_rates_h16 != observed_dropout_rates."""
    df_a = pd.DataFrame({
        "studierenden_id": ["S1", "S2", "S3", "S4"],
        "status": ["abgeschlossen", "abgeschlossen", "abgebrochen", "zeitueberschreitung"],
        "dropout": [0, 0, 1, 1],
        "y_noncompletion_h16": [0, 0, 1, 1],
        "y_observed_dropout": [0, 0, 1, 0],
        "endpoint_state": ["abschluss", "abschluss", "beobachteter_abbruch", "aktiv_am_horizont"],
        "studiendauer_semester": [7, 8, 3, 16],
    })
    df_b = pd.DataFrame({
        "studierenden_id": ["S1", "S2", "S3", "S4"],
        "status": ["abgeschlossen", "abgebrochen", "abgebrochen", "zeitueberschreitung"],
        "dropout": [0, 1, 1, 1],
        "y_noncompletion_h16": [0, 1, 1, 1],
        "y_observed_dropout": [0, 1, 1, 0],
        "endpoint_state": ["abschluss", "beobachteter_abbruch", "beobachteter_abbruch", "aktiv_am_horizont"],
        "studiendauer_semester": [7, 4, 3, 16],
    })
    gt = compute_simulator_ground_truth(tmp_path, {"A": df_a, "B": df_b})
    assert gt["endpoint"] == "y_noncompletion_h16"
    assert gt["noncompletion_rates_h16"]["A"] == pytest.approx(0.50)
    assert gt["noncompletion_rates_h16"]["B"] == pytest.approx(0.75)
    assert "dropout_rates" not in gt
    assert gt["_deprecated_compat_aliases"]["maps_to"] == "noncompletion_rates_h16"
    assert gt["_deprecated_compat_aliases"]["dropout_rates"] == gt["noncompletion_rates_h16"]

    obs = gt["observed_dropout_sensitivity"]
    assert obs["endpoint"] == "y_observed_dropout"
    assert obs["observed_dropout_rates"]["A"] == pytest.approx(0.25)
    assert obs["observed_dropout_rates"]["B"] == pytest.approx(0.50)
    assert "dropout_rates" not in obs
    assert gt["noncompletion_rates_h16"]["A"] != obs["observed_dropout_rates"]["A"]


# ---------------------------------------------------------------------------
# AP 16.3: Dynamische Laufzeit-Metadaten (Versionen & n_boot)
# ---------------------------------------------------------------------------

def test_ap16_3_no_hardcoded_v5_runtime_print_banners_and_dynamic_n_boot():
    banner_re = re.compile(r'print\([^)]*DEEPSUPPORT\s+V5\.\d')
    offenders = []
    for pf in sorted((REPO_ROOT / "src" / "deepsupport").rglob("*.py")):
        txt = pf.read_text(encoding="utf-8")
        for i, line in enumerate(txt.splitlines(), start=1):
            if banner_re.search(line):
                offenders.append(f"{pf.relative_to(REPO_ROOT)}:{i}: {line.strip()}")
    assert offenders == [], f"Fest kodierte Versionsbanner in src/ gefunden: {offenders}"

    card = build_policy_design_card(horizon="t2", n_boot_primary=123, n_boot_observed_dropout=77)
    assert card["n_boot_primary"] == 123
    assert card["n_boot_observed_dropout_sensitivity"] == 77
    assert "n_boot=123" in card["ci95_uncertainty_scope"]
    assert "n_boot=77" in card["ci95_uncertainty_scope"]
    assert "500" not in card["ci95_uncertainty_scope"]
    assert "Nicht-Abschlüsse" in card["primary_estimand"]
    assert "Abbrüche" not in card["primary_estimand"]


# ---------------------------------------------------------------------------
# AP 16.4: Richtungs-Gate (`DIRECTION_MISMATCH`)
# ---------------------------------------------------------------------------

def test_ap16_4_direction_mismatch_gate(tmp_path: Path):
    jp = tmp_path / "outputs" / "S01_baseline_v51" / "metrics" / "dir.json"
    jp.parent.mkdir(parents=True, exist_ok=True)
    jp.write_text(json.dumps({"hi": 2.92, "lo": 2.42}), encoding="utf-8")

    # 1. Falsche Richtung ("steigt von 2,92 auf 2,42") -> DIRECTION_MISMATCH
    md_bad = tmp_path / "bad_dir.md"
    md_bad.write_text(
        "Die Effizienz steigt von 2,92<!-- @prov: outputs/S01_baseline_v51/metrics/dir.json :: hi --> "
        "auf 2,42<!-- @prov: outputs/S01_baseline_v51/metrics/dir.json :: lo --> pro `1.000 h`.\n",
        encoding="utf-8",
    )
    f_bad = audit_markdown_file(md_bad, project_root=tmp_path)
    assert any(f.finding_type == "DIRECTION_MISMATCH" for f in f_bad)

    # 2. Korrekte Richtung DE ("sinkt von 2,92 auf 2,42") -> 0 Befunde
    md_good_de = tmp_path / "good_dir_de.md"
    md_good_de.write_text(
        "Die Effizienz sinkt von 2,92<!-- @prov: outputs/S01_baseline_v51/metrics/dir.json :: hi --> "
        "auf 2,42<!-- @prov: outputs/S01_baseline_v51/metrics/dir.json :: lo --> pro `1.000 h`.\n",
        encoding="utf-8",
    )
    assert audit_markdown_file(md_good_de, project_root=tmp_path) == []

    # 3. Falsche Richtung EN ("drops from 2.42 to 2.92") -> DIRECTION_MISMATCH
    md_bad_en = tmp_path / "bad_dir_en.md"
    md_bad_en.write_text(
        "Efficiency drops from 2.42<!-- @prov: outputs/S01_baseline_v51/metrics/dir.json :: lo --> "
        "to 2.92<!-- @prov: outputs/S01_baseline_v51/metrics/dir.json :: hi --> per `1,000 h`.\n",
        encoding="utf-8",
    )
    f_bad_en = audit_markdown_file(md_bad_en, project_root=tmp_path)
    assert any(f.finding_type == "DIRECTION_MISMATCH" for f in f_bad_en)


# ---------------------------------------------------------------------------
# AP 16.7: Echter GFM-Tabellen-Render-Test (`markdown-it-py`)
# ---------------------------------------------------------------------------

class _TableAndTextChecker(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_table = False
        self.in_row = False
        self.in_code = False
        self.current_table_rows: list[int] = []
        self.current_row_cells = 0
        self.all_tables: list[list[int]] = []
        self.visible_prov_leaks: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "table":
            self.in_table = True
            self.current_table_rows = []
        elif tag == "tr" and self.in_table:
            self.in_row = True
            self.current_row_cells = 0
        elif tag in ("th", "td") and self.in_row:
            self.current_row_cells += 1
        elif tag in ("code", "pre"):
            self.in_code = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "tr" and self.in_row:
            self.current_table_rows.append(self.current_row_cells)
            self.in_row = False
        elif tag == "table" and self.in_table:
            self.all_tables.append(self.current_table_rows)
            self.in_table = False
        elif tag in ("code", "pre"):
            self.in_code = False

    def handle_data(self, data: str) -> None:
        if (not self.in_code) and ("@prov:" in data or "@prov-calc:" in data):
            self.visible_prov_leaks.append(data.strip()[:100])


def test_ap16_7_gfm_table_rendering_no_visible_prov_or_broken_columns():
    from markdown_it import MarkdownIt

    md = MarkdownIt("commonmark", {"html": True}).enable("table")
    for rel_p in CI_DOCS:
        p = REPO_ROOT / rel_p
        assert p.exists(), f"Fehlendes CI-Dokument: {rel_p}"
        text = p.read_text(encoding="utf-8")
        # YAML-Frontmatter entfernen (wie GitHub es vor dem GFM-Rendering tut)
        if text.startswith("---\n") or text.startswith("---\r\n"):
            parts = text.split("---", 2)
            if len(parts) == 3:
                text = parts[2]
        html = md.render(text)
        checker = _TableAndTextChecker()
        checker.feed(html)
        assert checker.visible_prov_leaks == [], (
            f"Sichtbare @prov-Fragmente im gerenderten HTML von {rel_p}: {checker.visible_prov_leaks[:3]}"
        )
        for t_idx, row_counts in enumerate(checker.all_tables):
            assert len(row_counts) >= 2, f"Leere Tabelle #{t_idx} in {rel_p}"
            assert len(set(row_counts)) == 1, (
                f"Inkonsistente Spaltenzahlen in Tabelle #{t_idx} von {rel_p}: {row_counts[:10]}"
            )


# ---------------------------------------------------------------------------
# AP 16.9: Seed-Offset-+100-Kollisions-Guard für die Entscheidungskarte
# ---------------------------------------------------------------------------

def test_ap16_9_decision_map_seed_offset_100_collision_guard():
    import importlib.util

    script_p = REPO_ROOT / "scripts" / "bench_decision_map_2d.py"
    assert script_p.exists(), f"Fehlendes AP-16.9-Skript: {script_p}"
    spec = importlib.util.spec_from_file_location("bench_decision_map_2d", script_p)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    grid = mod.build_decision_map_grid()
    assert len(grid) == 16
    assert len({c["cell_id"] for c in grid}) == 16

    seeds = [mod.DEFAULT_BASE_SEED + int(c["cell_idx"]) * 1000 + r for c in grid for r in range(10)]
    s_set = set(seeds)
    assert len(s_set) == 160
    collisions = [s for s in seeds if (s + 100) in s_set]
    assert collisions == [], f"Seed-Offset-+100-Kollision in Decision-Map: {collisions}"
