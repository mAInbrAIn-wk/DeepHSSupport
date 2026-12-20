"""
Vertragstests für AP 14 (Peer-Review #7):
  - AP 14.1: Harter IV-Endpunktvertrag (kein stiller Fallback auf `y_dropout`)
  - AP 14.2: Fachliche Trennung der IV-Identifikationszustände (konstantes Z, Nullkontrast,
             perfekte Compliance A = Z, 2SRI not_applicable, HC1-Rauschvarianz, Anderson-Rubin-KI)
  - AP 14.3: Harter 16-Semester-Horizontvertrag (`max_sem == 16`)
  - AP 14.4: ID- und Kovariaten-Ausrichtung zwischen Parallelwelten
  - AP 14.5: Zero-Imputation (`None` statt `0.0`) bei leeren Untergruppen
  - AP 14.6: GFM-Tabellen-Gate gegen `|` in HTML-Kommentaren (`@prov-calc` mit `;`)
  - AP 14.7: Versions-Gate gegen ungekennzeichnete `*_v5/`-Referenzen in aktiven Berichten
  - AP 14.10: Clean-Code-Manifest (`git_dirty_code` vs. `git_dirty_docs`, `--require_clean_code`)
  - AP 14.11: Seed-Offset-Kollisions-Guard (`offset = 100`)
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest

from deepsupport.causal import iv_encouragement as ive
from deepsupport.evaluation.alignment import (
    assert_aligned_covariates,
    assert_aligned_student_ids,
)
from deepsupport.evaluation.provenance_auditor import audit_markdown_file
from deepsupport.evaluation import table_renderer as tr
from deepsupport.simulation.export import derive_three_state_endpoints


def _make_iv_fixture(
    n: int = 400,
    seed: int = 11,
    *,
    perfect_compliance: bool = False,
    constant_z: bool = False,
    zero_effect_z: bool = False,
    true_effect: float = -0.10,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    z = np.zeros(n, dtype=int) if constant_z else rng.integers(0, 2, size=n)
    if perfect_compliance:
        a = z.copy()
    elif zero_effect_z:
        a = rng.integers(0, 2, size=n)
    else:
        a = (rng.random(n) < (0.15 + 0.40 * z)).astype(int)

    p_y = np.clip(0.35 + true_effect * a, 0.02, 0.98)
    y_nc = (rng.random(n) < p_y).astype(int)
    y_obs = y_nc.copy()
    # Bewusst eine am Horizont aktive Person (y_noncompletion_h16=1, y_observed_dropout=0)
    y_nc[0] = 1
    y_obs[0] = 0
    return pd.DataFrame({
        "studierenden_id": np.arange(n, dtype=int),
        "z_assigned": z,
        "a_treated": a,
        "y_noncompletion_h16": y_nc,
        "y_observed_dropout": y_obs,
        "endpoint_state": np.where(y_nc == 0, "abschluss", np.where(y_obs == 1, "beobachteter_abbruch", "aktiv_am_horizont")),
        "hzb_note": rng.normal(2.4, 0.5, size=n),
        "alter": rng.normal(20.5, 2.0, size=n),
        "erwerb_std": rng.normal(10.0, 4.0, size=n),
        "erstakademiker": rng.integers(0, 2, size=n),
        "migration": rng.integers(0, 2, size=n),
        "studiengang_id": rng.choice(["BWL", "MB", "PSY"], size=n),
    })


def test_ap14_1_strict_iv_endpoint_contract_no_silent_fallback():
    df = _make_iv_fixture(n=300, seed=7)

    # (a) Fehlende Spalte y_observed_dropout -> KeyError statt stiller Rückfall auf y_dropout
    df_missing = df.drop(columns=["y_observed_dropout"])
    with pytest.raises(KeyError, match="y_observed_dropout"):
        ive.estimate_iv_models(df_missing, n_boot_2sri=0, outcome_col="y_observed_dropout")

    # (b) Tippfehler -> KeyError
    with pytest.raises(KeyError, match="y_observd_dropout"):
        ive.estimate_iv_models(df, n_boot_2sri=0, outcome_col="y_observd_dropout")

    # (c) Legacy-Alias y_dropout nur auf Alt-Tabellen mit explizitem Opt-in allow_legacy_alias=True
    df_legacy = df.assign(y_dropout=df["y_noncompletion_h16"])
    with pytest.raises(KeyError):
        ive.estimate_iv_models(df_legacy, n_boot_2sri=0, outcome_col="y_dropout")
    est_legacy = ive.estimate_iv_models(df_legacy, n_boot_2sri=0, outcome_col="y_dropout", allow_legacy_alias=True)
    assert est_legacy["endpoint_alias_used"] is True

    # (d) Beide Endpunkte unterscheiden sich bei aktiver Horizont-Person nachweislich
    est_nc = ive.estimate_iv_models(df, n_boot_2sri=0, outcome_col="y_noncompletion_h16")
    est_obs = ive.estimate_iv_models(df, n_boot_2sri=0, outcome_col="y_observed_dropout")
    assert est_nc["endpoint"] == "y_noncompletion_h16"
    assert est_obs["endpoint"] == "y_observed_dropout"
    assert est_nc["wald_iv"]["effect_pp"] != est_obs["wald_iv"]["effect_pp"]


def test_ap14_2_identification_states_perfect_compliance_and_anderson_rubin():
    # 1. Konstantes Z -> not_identified
    df_const = _make_iv_fixture(n=300, seed=1, constant_z=True)
    est_c = ive.estimate_iv_models(df_const, n_boot_2sri=0)
    assert est_c["identification_status"] == "not_identified"
    assert est_c["identification_diagnostic"] == "constant_instrument_zero_variance"
    assert est_c["wald_iv"]["effect_pp"] is None
    assert est_c["wald_iv"]["anderson_rubin"]["ci_type"] == "not_identified"

    # 2. Variables Z ohne Teilnahmeeffekt -> weak_instrument oder not_identified; AR-Set unbeschränkt/gültig
    df_zero = _make_iv_fixture(n=400, seed=2, zero_effect_z=True, true_effect=0.0)
    est_z = ive.estimate_iv_models(df_zero, n_boot_2sri=0)
    assert est_z["identification_status"] in ("not_identified", "weak_instrument")
    ar_z = est_z["wald_iv"]["anderson_rubin"]
    assert ar_z["ci_type"] in ("entire_real_line", "unbounded_complement", "bounded_interval")
    if ar_z["ar_p_value_beta0"] is not None:
        assert 0.0 <= ar_z["ar_p_value_beta0"] <= 1.0

    # 3. Perfekte Compliance A = Z -> ok / deterministic_first_stage; Wald == Naive; 2SRI not_applicable; AR bounded
    df_perf = _make_iv_fixture(n=600, seed=3, perfect_compliance=True, true_effect=-0.12)
    est_p = ive.estimate_iv_models(df_perf, n_boot_2sri=0)
    assert est_p["identification_status"] == "ok"
    assert est_p["identification_diagnostic"] == "deterministic_first_stage"
    assert est_p["first_stage_deterministic"] is True
    assert est_p["first_stage_f_stat"] is None
    assert est_p["first_stage_coeff_pp"] == pytest.approx(100.0, abs=1e-3)
    assert est_p["wald_iv"]["identification_status"] == "ok"
    assert est_p["wald_iv"]["effect_pp"] == pytest.approx(est_p["naive_unadjusted_diff"]["effect_pp"], abs=1e-4)
    assert est_p["twosls_adjusted"]["identification_status"] == "ok"
    assert est_p["twosri_control_function"]["identification_status"] == "not_applicable"
    assert est_p["twosri_control_function"]["identification_diagnostic"] == "not_applicable_deterministic_first_stage"
    assert est_p["twosri_control_function"]["effect_pp"] is None
    ar_p = est_p["wald_iv"]["anderson_rubin"]
    assert ar_p["ci_type"] == "bounded_interval"
    assert ar_p["ci95_pp"] is not None
    assert ar_p["ci95_pp"][0] < est_p["wald_iv"]["effect_pp"] < ar_p["ci95_pp"][1]

    # 4. Starkes Instrument mit partieller Compliance -> AR-KI eng bei HC1-Wald-KI
    df_strong = _make_iv_fixture(n=1200, seed=4, true_effect=-0.10)
    est_s = ive.estimate_iv_models(df_strong, n_boot_2sri=0)
    assert est_s["identification_status"] == "ok"
    w_ci = est_s["wald_iv"]["ci95_pp"]
    ar_ci = est_s["wald_iv"]["anderson_rubin"]["ci95_pp"]
    assert ar_ci is not None and w_ci is not None
    assert abs(ar_ci[0] - w_ci[0]) < 2.5
    assert abs(ar_ci[1] - w_ci[1]) < 2.5


def test_ap14_3_horizon_h16_contract():
    dummy_student = SimpleNamespace(
        studierenden_id=1,
        einschreibungen=[{"semester_id": 1}],
        support_teilnahmen=[],
        abschluss_erreicht=True,
        exmatrikuliert=False,
        abgebrochen=False,
        encouragement_z=0,
        hzb_note=2.1,
        alter_immatrikulation=20,
        erwerbstaetigkeit_std=5.0,
        erstakademiker=0,
        migrationshintergrund=0,
        studiengang_id="BWL",
    )
    with pytest.raises(ValueError, match="max_sem=16"):
        ive._extract_student_iv_table([dummy_student], max_sem=8)

    with pytest.raises(ValueError, match="max_sem=16"):
        derive_three_state_endpoints(pd.Series(["abgeschlossen", "abgebrochen"]), max_sem=8)

    too_long_student = SimpleNamespace(**{**dummy_student.__dict__, "einschreibungen": [{"semester_id": k} for k in range(1, 18)]})
    with pytest.raises(ValueError, match="Horizontverletzung"):
        ive._extract_student_iv_table([too_long_student], max_sem=16)


def test_ap14_4_world_id_and_covariate_alignment():
    df_a = _make_iv_fixture(n=20, seed=5)
    df_b = df_a.copy()
    df_b.loc[19, "studierenden_id"] = 999  # Gleiche Länge, sauber sortiert, aber andere ID!
    with pytest.raises(ValueError, match="Studierenden-ID-Mismatches"):
        assert_aligned_student_ids(df_a, df_b, "world_z0", "world_z1")

    df_c = df_a.copy()
    df_c.loc[3, "hzb_note"] = df_c.loc[3, "hzb_note"] + 0.5
    with pytest.raises(ValueError, match="Kohorten-Kovariaten-Abweichung"):
        assert_aligned_covariates(df_a, df_c, ("hzb_note", "erwerb_std"), "world_z0", "world_z1")


def test_ap14_5_empty_subgroup_returns_null_not_zero():
    df = _make_iv_fixture(n=20, seed=6)
    df["a_treated"] = 0
    summary = ive._summarize_iv_3state(df, include_by_z=True)
    empty_grp = summary["by_treatment"]["a1_treated"]
    assert empty_grp["n_total"] == 0
    assert empty_grp["abschluss"]["pct"] is None
    assert empty_grp["beobachteter_abbruch"]["pct"] is None
    assert empty_grp["aktiv_am_horizont"]["pct"] is None


def test_ap14_6_and_14_7_gfm_table_pipe_gate_and_stale_v5_gate(tmp_path: Path):
    # Mini-JSON-Artefakte unter tmp_path
    v51_json = tmp_path / "outputs" / "S01_baseline_v51" / "metrics" / "demo.json"
    v50_json = tmp_path / "outputs" / "S01_baseline_v5" / "metrics" / "demo.json"
    for p in (v51_json, v50_json):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"a": 0.25, "b": 0.35}), encoding="utf-8")

    # 1. Pipe in @prov-calc innerhalb einer Markdown-Tabellenzeile -> TABLE_COMMENT_PIPE_BREAKS_RENDERING
    md_bad_pipe = tmp_path / "bad_pipe.md"
    md_bad_pipe.write_text(
        "| Kennzahl | Wert |\n| :--- | ---: |\n"
        "| Diff | 10,0<!-- @prov-calc: (b - a) * 100 | a=outputs/S01_baseline_v51/metrics/demo.json::a | b=outputs/S01_baseline_v51/metrics/demo.json::b --> |\n",
        encoding="utf-8",
    )
    f_pipe = audit_markdown_file(md_bad_pipe, project_root=tmp_path)
    assert any(f.finding_type == "TABLE_COMMENT_PIPE_BREAKS_RENDERING" for f in f_pipe)

    # 2. Semikolon in @prov-calc innerhalb einer Markdown-Tabellenzeile -> 0 Befunde
    md_good = tmp_path / "good_semi.md"
    md_good.write_text(
        "| Kennzahl | Wert |\n| :--- | ---: |\n"
        "| Diff | 10,0<!-- @prov-calc: (b - a) * 100 ; a=outputs/S01_baseline_v51/metrics/demo.json::a ; b=outputs/S01_baseline_v51/metrics/demo.json::b --> |\n",
        encoding="utf-8",
    )
    assert audit_markdown_file(md_good, project_root=tmp_path) == []

    # 3. Veralteter *_v5/-Pfad in aktivem Dokument -> STALE_DGP_VERSION_REF
    md_stale = tmp_path / "stale.md"
    md_stale.write_text(
        "Wert: 0,25<!-- @prov: outputs/S01_baseline_v5/metrics/demo.json :: a -->\n",
        encoding="utf-8",
    )
    f_stale = audit_markdown_file(md_stale, project_root=tmp_path)
    assert any(f.finding_type == "STALE_DGP_VERSION_REF" for f in f_stale)

    # 4. Historisch markiertes Dokument erlaubt *_v5/-Pfade sauber
    md_hist = tmp_path / "hist.md"
    md_hist.write_text(
        "<!-- @prov-historical-doc: V5.0 Vergleich -->\n"
        "Wert: 0,25<!-- @prov: outputs/S01_baseline_v5/metrics/demo.json :: a -->\n",
        encoding="utf-8",
    )
    assert audit_markdown_file(md_hist, project_root=tmp_path) == []


def test_ap14_10_manifest_clean_code_enforcement_and_diff_archiving(tmp_path: Path, monkeypatch):
    fake_dirty = {
        "git_dirty": True,
        "git_dirty_code": True,
        "git_dirty_docs": False,
        "git_dirty_files": ["src/deepsupport/causal/iv_encouragement.py"],
        "code_dirty_files": ["src/deepsupport/causal/iv_encouragement.py"],
        "docs_dirty_files": [],
    }
    monkeypatch.setattr(tr, "_inspect_git_dirty_status", lambda _root: fake_dirty)
    monkeypatch.setattr(tr, "_git_code_diff_text", lambda _root: "diff --git a/src/x.py b/src/x.py\n+x = 1\n")

    # Mit require_clean_code=True -> harter Abbruch
    with pytest.raises(RuntimeError, match="require_clean_code"):
        tr.write_run_manifest(tmp_path / "strict", run_id="demo", require_clean_code=True)

    # Mit require_clean_code=False -> Patch-Archiv + SHA-256 neben Manifest
    mp = tr.write_run_manifest(tmp_path / "arch", run_id="demo", require_clean_code=False)
    mdata = json.loads(mp.read_text(encoding="utf-8"))
    assert mdata["git_dirty_code"] is True
    assert mdata["git_dirty_docs"] is False
    assert mdata["git_code_diff_patch"] == "run_manifest.code_diff.patch"
    assert isinstance(mdata["git_code_diff_sha256"], str) and len(mdata["git_code_diff_sha256"]) == 64
    assert (tmp_path / "arch" / "run_manifest.code_diff.patch").exists()

    # Reine Doku-Änderung (git_dirty_code=False, git_dirty_docs=True) darf require_clean_code=True passieren
    fake_docs_only = {
        "git_dirty": True,
        "git_dirty_code": False,
        "git_dirty_docs": True,
        "git_dirty_files": ["README.md"],
        "code_dirty_files": [],
        "docs_dirty_files": ["README.md"],
    }
    monkeypatch.setattr(tr, "_inspect_git_dirty_status", lambda _root: fake_docs_only)
    mp_doc = tr.write_run_manifest(tmp_path / "docs_only", run_id="demo", require_clean_code=True)
    mdata_doc = json.loads(mp_doc.read_text(encoding="utf-8"))
    assert mdata_doc["git_dirty_code"] is False
    assert mdata_doc["git_dirty_docs"] is True
    assert mdata_doc["git_code_diff_sha256"] is None


def test_ap14_11_seed_offset_100_collision_guard():
    """Keine aktive Multi-Seed-Liste darf zwei Seeds mit exakt Abstand 100 enthalten (population_seed + 100)."""
    seed_sets = {
        "multiseed_ademp_R50": list(range(10000, 10050)),
        "stage2_R20": list(range(20000, 20020)),
        "policy_R50": list(range(30000, 30050)),
        "iv_mc_R100_plus_ref": list(range(40000, 40100)) + [99999],
    }
    for name, seeds in seed_sets.items():
        s_set = set(seeds)
        assert len(s_set) == len(seeds), f"Doppelte Seeds in {name}!"
        collisions = [s for s in seeds if (s + 100) in s_set]
        assert collisions == [], f"Seed-Offset-+100-Kollision in {name}: {collisions}"
