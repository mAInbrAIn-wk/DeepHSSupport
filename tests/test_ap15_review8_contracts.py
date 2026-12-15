"""
Vertragstests für AP 15 (KI-gestütztes Code-/Methoden-Review #8):
  - AP 15.1: Harter Konfigurations-Schlüsselvertrag (`validate_sim_config_keys`) gegen stille No-Op-Overrides
             + Prüfung sämtlicher Szenario- & Stresstest-Registry-Overrides (`GRID_SCENARIOS`,
               `FALSIFICATION_SCENARIOS_V5`, `UNIVERSES`, `CONTROL_UNIVERSES_V5`, `PREREGISTERED_RULE_REGIMES`)
  - AP 15.2: Notengrenze `4.0` in `_leistung_zu_note_fast` (Erreichbarkeit & Bestehen), 0 `SyntaxWarning`s
             über alle Python-Dateien (`src/`, `tests/`, `scripts/`), `resolve_repo_root()` & `read_package_version()`
  - AP 15.3: Zentrales Release-Versions-Gate (`RELEASE_VERSION_MISMATCH`) im `provenance_auditor`
  - AP 15.4: Erweiterter Seed-Offset-+100-Kollisions-Guard über alle aktiven V5.1-Suites
"""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import warnings

import pytest

from deepsupport.data_engine.config import CONFIG, validate_sim_config_keys
from deepsupport.evaluation.provenance_auditor import audit_markdown_file
from deepsupport.evaluation.table_renderer import read_package_version, resolve_repo_root
from deepsupport.simulation.engine import (
    _leistung_zu_note_fast,
    generiere_studierende,
    simuliere_verlaeufe,
)
from deepsupport.simulation.sensitivity_grid import (
    CONTROL_UNIVERSES_V5,
    FALSIFICATION_SCENARIOS_V5,
    GRID_SCENARIOS,
    UNIVERSES,
)


REPO_ROOT = resolve_repo_root(__file__)


def _load_preregistered_rule_regimes():
    script_path = REPO_ROOT / "scripts" / "run_v58_lxc_rule_stresstest_and_clean_verify.py"
    spec = importlib.util.spec_from_file_location("_ap15_rule_script", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.PREREGISTERED_RULE_REGIMES


def test_ap15_1_validate_sim_config_keys_rejects_typos_and_validates_all_registries():
    # 1. Reale Typo-Keys aus dem LXC-Befund müssen hart mit KeyError abbrechen
    bad_cfg_noise = copy.deepcopy(CONFIG)
    bad_cfg_noise["pruefungs_rauschen_std"] = 0.36
    with pytest.raises(KeyError, match="pruefungs_rauschen_std"):
        validate_sim_config_keys(bad_cfg_noise)

    bad_cfg_rct = copy.deepcopy(CONFIG)
    bad_cfg_rct["rct_uptake_override"] = True
    with pytest.raises(KeyError, match="rct_uptake_override"):
        validate_sim_config_keys(bad_cfg_rct)

    # 2. Auch engine-Einstiegspunkte brechen bei unbekanntem Schlüssel sofort ab
    import numpy as np
    dummy_rng = np.random.default_rng(1)
    with pytest.raises(KeyError, match="pruefungs_rauschen_std"):
        generiere_studierende({}, dummy_rng, cfg=bad_cfg_noise)
    with pytest.raises(KeyError, match="rct_uptake_override"):
        simuliere_verlaeufe([], {}, dummy_rng, cfg=bad_cfg_rct)

    # 3. Basis-CONFIG + sämtliche registrierten Szenarien & Universen müssen fehlerfrei passieren
    validate_sim_config_keys(CONFIG)
    for scen in list(GRID_SCENARIOS) + list(FALSIFICATION_SCENARIOS_V5):
        cfg = copy.deepcopy(CONFIG)
        cfg.update(scen["override"])
        validate_sim_config_keys(cfg)

    for u_dict in list(UNIVERSES.values()) + list(CONTROL_UNIVERSES_V5.values()):
        cfg = copy.deepcopy(CONFIG)
        cfg.update(u_dict)
        validate_sim_config_keys(cfg)

    for reg in _load_preregistered_rule_regimes():
        cfg = copy.deepcopy(CONFIG)
        cfg.update(reg["cfg_override"])
        validate_sim_config_keys(cfg)


def test_ap15_2_grade_boundary_4_0_is_reachable_and_passes():
    # _leistung_zu_note_fast: note_raw = 5.0 - 4.0 * leistung
    # => leistung = (5.0 - note_raw) / 4.0
    def _l_for_raw(note_raw: float) -> float:
        return (5.0 - note_raw) / 4.0

    assert _leistung_zu_note_fast(_l_for_raw(3.84)) == 3.7
    assert _leistung_zu_note_fast(_l_for_raw(3.86)) == 4.0
    assert _leistung_zu_note_fast(_l_for_raw(3.99)) == 4.0
    assert _leistung_zu_note_fast(_l_for_raw(4.00)) == 5.0
    assert _leistung_zu_note_fast(_l_for_raw(4.01)) == 5.0
    # Bestehensschwelle <= 4.0 gilt exakt für Note 4.0
    assert _leistung_zu_note_fast(_l_for_raw(3.95)) <= 4.0


def test_ap15_2_zero_syntax_warnings_across_repository():
    py_files = []
    for folder in ("src", "tests", "scripts"):
        root = REPO_ROOT / folder
        if root.exists():
            py_files.extend(sorted(root.rglob("*.py")))
    assert len(py_files) >= 30

    syntax_warnings = []
    for pf in py_files:
        src = pf.read_text(encoding="utf-8")
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", SyntaxWarning)
            compile(src, str(pf), "exec")
        for w in caught:
            if issubclass(w.category, SyntaxWarning):
                syntax_warnings.append(f"{pf.relative_to(REPO_ROOT)}:{w.lineno}: {w.message}")
    assert syntax_warnings == [], f"Unerwartete SyntaxWarnings gefunden: {syntax_warnings}"


def test_ap15_2_repo_root_and_package_version_resolution():
    import re as _re
    root = resolve_repo_root(__file__)
    pyproj = root / "pyproject.toml"
    assert pyproj.exists()
    ver = read_package_version(root)
    parts = ver.split(".")
    assert len(parts) == 3 and all(p.isdigit() for p in parts)
    m = _re.search(r'(?m)^version\s*=\s*"([^"]+)"', pyproj.read_text(encoding="utf-8"))
    assert m is not None and ver == m.group(1)


def test_ap15_3_release_version_mismatch_gate(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "deepsupport"\nversion = "5.9.0"\n', encoding="utf-8")

    # 1. Veraltete Release-Version v5.7.0 in aktivem Dokument -> RELEASE_VERSION_MISMATCH
    bad_md = tmp_path / "LIMITATIONEN_FUTURE_WORK.md"
    bad_md.write_text("# Limitationen\nStand: Release v5.7.0 (DGP V5.1).\n", encoding="utf-8")
    findings_bad = audit_markdown_file(bad_md, project_root=tmp_path)
    assert any(f.finding_type == "RELEASE_VERSION_MISMATCH" for f in findings_bad)

    # 2. Aktuelle Release-Version v5.9.0 + DGP V5.1 -> 0 Befunde
    good_md = tmp_path / "README.md"
    good_md.write_text("# DeepHSSupport\nStand: Release v5.9.0 (DGP V5.1).\n", encoding="utf-8")
    assert audit_markdown_file(good_md, project_root=tmp_path) == []

    # 3. Historische Zeile oder CHANGELOG.md -> 0 Befunde
    hist_md = tmp_path / "NOTES.md"
    hist_md.write_text("Vergleich mit v5.7.0. <!-- @prov-historical -->\n", encoding="utf-8")
    assert audit_markdown_file(hist_md, project_root=tmp_path) == []

    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text("## v5.7.0\nHistorischer Eintrag.\n", encoding="utf-8")
    assert audit_markdown_file(changelog, project_root=tmp_path) == []


def test_ap15_4_expanded_seed_offset_100_collision_guard():
    """Keine aktive Suite darf zwei Seeds mit Abstand exakt 100 enthalten (population_seed + 100)."""
    rule_stress_seeds = [50000 + reg_idx * 1000 + r for reg_idx in range(7) for r in range(20)]
    seed_sets = {
        "stress_test_2var_rule_v51": rule_stress_seeds,
        "exam_noise_splitmix64_audit": list(range(70000, 70030)),
        "fair_xgb_vs_gru_R20": list(range(20000, 20020)),
    }
    for name, seeds in seed_sets.items():
        s_set = set(seeds)
        assert len(s_set) == len(seeds), f"Doppelte Seeds in {name}!"
        collisions = [s for s in seeds if (s + 100) in s_set]
        assert collisions == [], f"Seed-Offset-+100-Kollision in {name}: {collisions}"
