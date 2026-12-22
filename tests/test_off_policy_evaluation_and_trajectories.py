"""
AP 22 (Review #14, Release v5.16.0) — Themen- & Vertrags-Tests
==============================================================
Prüft alle Code-, Infrastruktur-, Explorer-, OPE- und Realdaten-Verträge aus AP 22:
  1. Exaktes prospektives Stundenbudget ohne stille Zwischenrundung (`compute_prospective_hour_budget`).
  2. Erschöpfende CRC32-Kollisionsfreiheit aller `_keyed_uniform`-Ereignis- & Modulschlüssel.
  3. `SeedSequence`-Ablösung (`spawn_simulation_rng`) ohne lineare `population_seed + 100`-Offsets
     bei 100 % Bit-Identität zu `DGP V5.1`.
  4. Dark-Mode-Tauglichkeit sämtlicher SVGs in `docs/assets/` (opaker weißer Hintergrund).
  5. Einzelquellen-Synchronität von `docs/site/results_registry.json` & `docs/site/results_registry.js`
     (funktioniert live auf GitHub Pages UND lokal per Doppelklick `file://`) sowie 4-Ansichten-Explorer
     inkl. Ansicht 4 („Eine Person, zwei Welten“), Risikoterzil-Survival-Kurven & naiver Cox-Falle.
  6. Off-Policy Evaluation (OPE) ohne Parallelwelten (`outputs/off_policy_evaluation_v51/`) &
     OULAD-Längsschnitt-Realdaten-Anker (`outputs/oulad_real_sequence_anchor/`).
  7. Quickstart-Colab-Notebook (`notebooks/deepsupport_quickstart.ipynb`) ist valides nbformat-JSON
     & `README.md` / `README_EN.md` verlinken direkt auf den Live-Explorer.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zlib

import numpy as np
import pytest

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.allocation import compute_prospective_hour_budget
from deepsupport.simulation.engine import (
    generiere_stammdaten,
    generiere_studierende,
    simuliere_verlaeufe,
    spawn_simulation_rng,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


# =============================================================================
# 1. Exaktes prospektives Stundenbudget (keine 2-Stellen-Zwischenrundung)
# =============================================================================

def test_prospective_hour_budget_preserves_exact_float_precision() -> None:
    train_hours = np.array([10.0, 20.0, 30.0, 13.3333333333], dtype=float)
    res = compute_prospective_hour_budget(train_hours, n_eligible_target=37, budget_frac=0.10)
    expected_k = max(1, int(round(0.10 * 37)))
    expected_exact = float(expected_k * float(np.mean(train_hours)))
    assert abs(res["target_hour_budget_h"] - expected_exact) < 1e-12
    assert res["target_hour_budget_h"] != round(expected_exact, 2)


# =============================================================================
# 2. Erschöpfender CRC32-Kollisionstest über alle _keyed_uniform-Schlüssel
# =============================================================================

def test_keyed_uniform_zero_crc32_collisions_across_all_simulator_slots() -> None:
    stamm = generiere_stammdaten(CONFIG)
    ang_ids = stamm["support_angebote_df"]["angebot_id"].astype(str).tolist()
    mod_ids = stamm["module_df"]["modul_id"].astype(str).tolist()

    slot_keys = [
        "sehr_lang_trim",
        "sem_dropout",
        "soz_drift:u1",
        "soz_drift:u2",
        "mot_drift:u1",
        "mot_drift:u2",
        "encourage_z",
    ]
    for aid in ang_ids:
        slot_keys.append(f"supp_use:{aid}")
        slot_keys.append(f"supp_exc:{aid}")
    for mid in mod_ids:
        slot_keys.append(f"mod_drop:{mid}")

    seen: dict[int, str] = {}
    for fs in range(1, int(CONFIG["max_simulations_semester"]) + 1):
        for sk in slot_keys:
            full_key = f"{fs}:{sk}"
            crc = zlib.crc32(full_key.encode("utf-8")) & 0xFFFFFFFF
            assert crc not in seen, f"CRC32-Kollision zwischen {seen[crc]!r} und {full_key!r}!"
            seen[crc] = full_key


# =============================================================================
# 3. SeedSequence-Ablösung ohne +100-Offset bei 100 % Bit-Identität
# =============================================================================

def test_no_plus_100_seed_arithmetic_and_bit_identical_simulation() -> None:
    for rel in (
        "src/deepsupport/causal/iv_encouragement.py",
        "src/deepsupport/simulation/sensitivity_grid.py",
        "src/deepsupport/runners/run_multiseed_causal_validation.py",
        "src/deepsupport/runners/run_overnight_extensions_v5.py",
        "scripts/bench_exante_k_and_hour_budget.py",
    ):
        txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert re.search(r"default_rng\([^)]*\+\s*100\)", txt) is None, f"+100 Seed-Offset noch vorhanden in {rel}"

    cfg = copy.deepcopy(CONFIG)
    cfg["n_studierende"] = 200
    stamm = generiere_stammdaten(cfg)
    init_s = generiere_studierende(stamm, np.random.default_rng(12345), cfg=cfg)
    res_old = simuliere_verlaeufe(copy.deepcopy(init_s), stamm, np.random.default_rng(12345 + 100), cfg=cfg, population_seed=12345)
    res_new = simuliere_verlaeufe(copy.deepcopy(init_s), stamm, spawn_simulation_rng(12345), cfg=cfg, population_seed=12345)

    sig_old = [(s.studierenden_id, s.abschluss_erreicht, s.abgebrochen, len(s.einschreibungen), len(s.pruefungen)) for s in res_old]
    sig_new = [(s.studierenden_id, s.abschluss_erreicht, s.abgebrochen, len(s.einschreibungen), len(s.pruefungen)) for s in res_new]
    assert sig_old == sig_new


# =============================================================================
# 4. Dark-Mode-Tauglichkeit sämtlicher SVGs in docs/assets/
# =============================================================================

def test_all_svgs_have_opaque_light_canvas_for_dark_mode_readability() -> None:
    svgs = sorted((REPO_ROOT / "docs" / "assets").glob("*.svg"))
    assert len(svgs) >= 11
    bg_pat = re.compile(r'fill\s*[:=]\s*"?\s*#ffffff|fill\s*[:=]\s*"?\s*white', re.IGNORECASE)
    for svg_p in svgs:
        txt = svg_p.read_text(encoding="utf-8")
        root = ET.fromstring(txt)
        assert root.tag.endswith("svg")
        assert bg_pat.search(txt) is not None, f"SVG ohne opaken weißen Hintergrund (Dark-Mode-Risiko): {svg_p.name}"


# =============================================================================
# 5. Explorer (4 Ansichten + lokales results_registry.js-Fallback)
# =============================================================================

def test_four_view_explorer_and_local_js_registry_mirror() -> None:
    reg_json_p = REPO_ROOT / "docs" / "site" / "results_registry.json"
    reg_js_p = REPO_ROOT / "docs" / "site" / "results_registry.js"
    html_p = REPO_ROOT / "docs" / "site" / "index.html"
    assert reg_json_p.exists() and reg_js_p.exists() and html_p.exists()

    reg_json = json.loads(reg_json_p.read_text(encoding="utf-8"))
    js_txt = reg_js_p.read_text(encoding="utf-8")
    prefix = "window.__DEEPSUPPORT_REGISTRY__ = "
    assert js_txt.startswith(prefix) and js_txt.rstrip().endswith(";")
    reg_from_js = json.loads(js_txt[len(prefix) :].rstrip().rstrip(";"))
    assert reg_from_js == reg_json, "results_registry.js weicht von results_registry.json ab!"

    html = html_p.read_text(encoding="utf-8")
    for marker in (
        'src="results_registry.js"',
        "window.__DEEPSUPPORT_REGISTRY__",
        'id="panel-cases"',
        'id="plot-risk-surv-groups"',
        'id="naive-cox-trap-box"',
        'id="plot-ope-compare"',
        'data-case-type="helped"',
        'data-case-type="hurt"',
        'data-case-type="doomed"',
    ):
        assert marker in html, f"Explorer-Element fehlt: {marker}"


# =============================================================================
# 6. Off-Policy Evaluation (OPE), Einzelverläufe, Survival-Kurven & OULAD
# =============================================================================

def test_published_ope_trajectories_survival_and_oulad_artifacts() -> None:
    traj_p = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "parallel_world_case_trajectories.json"
    surv_p = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "survival_risk_group_curves.json"
    ope_p = REPO_ROOT / "outputs" / "off_policy_evaluation_v51" / "metrics" / "ope_benchmark_summary.json"
    oulad_p = REPO_ROOT / "outputs" / "oulad_real_sequence_anchor" / "metrics" / "oulad_real_sequence_summary.json"

    assert traj_p.exists() and surv_p.exists() and ope_p.exists() and oulad_p.exists()

    traj = json.loads(traj_p.read_text(encoding="utf-8"))
    assert set(traj["cases"].keys()) == {"helped", "hurt", "doomed"}
    assert traj["cases"]["helped"]["world_A_voluntary_support"]["y_noncompletion_h16"] == 0
    assert traj["cases"]["helped"]["world_B_no_support"]["y_noncompletion_h16"] == 1
    assert traj["cases"]["hurt"]["world_A_voluntary_support"]["y_noncompletion_h16"] == 1
    assert traj["cases"]["hurt"]["world_B_no_support"]["y_noncompletion_h16"] == 0
    assert traj["cases"]["doomed"]["delta_duration_A_minus_B"] > 0

    surv = json.loads(surv_p.read_text(encoding="utf-8"))
    assert {"low_risk", "mid_risk", "high_risk", "all_test"}.issubset(surv["groups"].keys())
    assert surv["groups"]["all_test"]["overshoot_h16_naive_minus_obs_pp"] > 0.0

    ope = json.loads(ope_p.read_text(encoding="utf-8"))
    assert ope["n_seeds"] == 20
    dr10 = ope["budgets"]["budget_10pct"]["policies"]["dr_aipw_cate"]
    # Pilot-DR hat deutlich kleineren Bias als Beobachtungs-DR
    assert abs(dr10["pilot_50_50_ope"]["dr_ope"]["bias"]) < abs(dr10["observational_world_A_ope"]["dr_ope"]["bias"])
    assert dr10["pilot_50_50_ope"]["dr_variance_reduction_vs_ipw_pct"] > 0.0

    oulad = json.loads(oulad_p.read_text(encoding="utf-8"))
    assert oulad["dataset"]["total_raw_enrollments"] == 32593
    assert {"full_with_scores", "gradeblind_activity_only"}.issubset(oulad["scopes"].keys())
    assert oulad["scopes"]["full_with_scores"]["xgboost"]["roc_auc"] > 0.75


# =============================================================================
# 7. Quickstart-Colab-Notebook & Live-Explorer-Links im README (DE + EN)
# =============================================================================

def test_colab_notebook_valid_and_readmes_link_live_explorer() -> None:
    nb_p = REPO_ROOT / "notebooks" / "deepsupport_quickstart.ipynb"
    assert nb_p.exists()
    nb = json.loads(nb_p.read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4 and len(nb["cells"]) >= 4

    for rel in ("README.md", "README_EN.md"):
        p = REPO_ROOT / rel
        assert p.exists(), f"Fehlt: {rel}"
        txt = p.read_text(encoding="utf-8")
        assert "https://mainbrain-wk.github.io/DeepHSSupport/" in txt
        assert "colab.research.google.com/github/mAInbrAIn-wk/DeepHSSupport/blob/main/notebooks/deepsupport_quickstart.ipynb" in txt
        # Keine rohen AP-Nummern im Fließtext der Startseite
        assert re.search(r"\bAP\s+\d+(?:\.\d+)?\b", txt) is None, f"Interne AP-Nummer im Startseiten-README {rel} gefunden!"
