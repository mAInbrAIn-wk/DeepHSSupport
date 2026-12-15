"""
Vertragstests fuer AP 17 (Release v5.11.0): Studierendenzeit als knappe Ressource
  - AP 17.1: Hash-invariante Zeitbudget- & Modulabwurf-Telemetrie (`modules_dropped_total`,
             `support_hours_total`, semesterweise Summenerhaltung)
  - AP 17.1/17.4: Deterministische Per-Student-Nudge-Synchronisation (`Z_i = 0` bit-identisch zu
                  offener Basiswelt; Prae-Sem.-2-Historie fuer `Z_i = 1` bei `target_fachsem=[3,4]`
                  bit-identisch)
  - AP 17.3: Strikte 3-Stufen-Merkmalstrennung (`realistic`/DSGVO ohne `erwerbstaetigkeit_std`
             vs. `standard` ohne `hidden_*` vs. `oracle` mit `hidden_zeit_puffer`) +
             beidseitige PR-AUC-Protokollierung ueber `SurvivalEvaluator`
  - Epistemische Hygiene: Keine Bezugnahmen auf reale Hochschulen im AP-17-Modul oder SVG
"""

from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import pytest

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.student_time_scarcity_benchmark import (
    AP17_MULTISEED_BASE,
    _simulate_world_student_table,
    get_feature_columns_by_mode,
    run_student_time_scarcity_benchmark,
)
from deepsupport.evaluation.table_renderer import resolve_repo_root
from deepsupport.simulation.engine import generiere_stammdaten, generiere_studierende, simuliere_verlaeufe
from deepsupport.simulation.export import as_dataframe, compute_effective_sim_config_sha256


REPO_ROOT = resolve_repo_root(__file__)


def test_ap17_1_telemetry_export_sum_conservation_and_hash_invariance():
    # Kanonischer DGP-V5.1-Konfigurations-SHA (identisch zu test_golden_reproducibility.FROZEN_CONFIG_SHA256)
    assert compute_effective_sim_config_sha256(CONFIG) == "0d9b31dc26c8a312d0da4e4d7415b06c5906e6b0b946987e7c70d90cec168b26"

    cfg = copy.deepcopy(CONFIG)
    cfg["n_studierende"] = 250
    cfg["log_every_n_studis"] = 999999
    stamm = generiere_stammdaten(cfg)
    studs = generiere_studierende(stamm, np.random.default_rng(17001), cfg=cfg)
    simuliere_verlaeufe(studs, stamm, np.random.default_rng(17101), cfg=cfg, population_seed=17001)
    dfs = as_dataframe(studs, stamm)

    ab_df = dfs["abschluesse_df"].sort_values("studierenden_id").reset_index(drop=True)
    ein_df = dfs["einschreibungen_df"]

    for col in ("modules_dropped_total", "overload_semesters_count", "support_hours_total", "max_semester_overload_h"):
        assert col in ab_df.columns
    for col in ("modules_dropped_sem", "support_hours_sem", "overload_h_sem"):
        assert col in ein_df.columns

    ein_grp = ein_df.groupby("studierenden_id", as_index=False).agg(
        mod_sum=("modules_dropped_sem", "sum"),
        hrs_sum=("support_hours_sem", "sum"),
        ovl_cnt=("overload_h_sem", lambda s: int(np.sum(np.asarray(s) > 0))),
    ).sort_values("studierenden_id").reset_index(drop=True)

    assert np.array_equal(ab_df["modules_dropped_total"].to_numpy(), ein_grp["mod_sum"].to_numpy())
    assert np.allclose(ab_df["support_hours_total"].to_numpy(), ein_grp["hrs_sum"].to_numpy(), atol=1e-5)
    assert np.array_equal(ab_df["overload_semesters_count"].to_numpy(), ein_grp["ovl_cnt"].to_numpy())


def test_ap17_4_per_student_nudge_crn_synchronization_contract():
    cfg = copy.deepcopy(CONFIG)
    cfg["n_studierende"] = 240
    df_open = _simulate_world_student_table(cfg, population_seed=17200)

    # Nur jede zweite aktive Person erhält einen Nudge ab Semester 3
    act_sids = df_open.loc[df_open["alive_after_t0"] == 1, "studierenden_id"].tolist()
    nudged_set = set(act_sids[::2])
    enc_cfg = {
        "enabled": True,
        "per_student_z": {sid: 1 for sid in nudged_set},
        "target_fachsem": [3, 4],
        "target_typ": "fachlich",
        "uptake_boost_pp": 0.35,
    }
    df_nudged = _simulate_world_student_table(cfg, population_seed=17200, encouragement_nudge=enc_cfg)

    # 1. Nicht-genudgte Studierende (Z_i = 0) müssen über alle 16 Semester 100 % bit-identisch bleiben!
    unnudged_mask = ~df_open["studierenden_id"].isin(nudged_set)
    for col in ("status", "studiendauer_semester", "modules_dropped_total", "support_hours_total"):
        assert np.array_equal(
            df_open.loc[unnudged_mask, col].to_numpy(),
            df_nudged.loc[unnudged_mask, col].to_numpy(),
        ), f"CRN-Drift bei Z_i=0 in Spalte {col}!"

    # 2. Genudgte Studierende (Z_i = 1 ab Sem. 3) müssen bis einschl. Sem. 2 100 % identische Vorgeschichte haben!
    nudged_mask = df_open["studierenden_id"].isin(nudged_set)
    for pre_col in ("cp_s1s2", "fails_s1s2", "gpa_s1s2", "modules_dropped_pre_t2"):
        assert np.allclose(
            df_open.loc[nudged_mask, pre_col].to_numpy(),
            df_nudged.loc[nudged_mask, pre_col].to_numpy(),
            atol=1e-9,
        ), f"Vorgeschichts-Leck vor Sem. 3 in Spalte {pre_col}!"


def test_ap17_3_three_tier_feature_visibility_isolation():
    f_real = get_feature_columns_by_mode("realistic")
    f_std = get_feature_columns_by_mode("standard")
    f_ora = get_feature_columns_by_mode("oracle")

    # DSGVO / Prüfungsamts-Modus (`realistic`) darf KEINE Erwerbsstunden, Soziodemografie oder latente Variablen sehen
    for forbidden in (
        "erwerbstaetigkeit_std",
        "migrationshintergrund",
        "erstakademiker",
        "psych_supp_s1s2",
        "hidden_zeit_puffer",
        "hidden_motivation_s1s2",
    ):
        assert forbidden not in f_real
    assert "cp_rueckstand_s1s2" in f_real
    assert "exams_attempted_s1s2" in f_real

    # `standard` sieht Erwerbstätigkeit, aber keine latenten Variablen
    assert "erwerbstaetigkeit_std" in f_std
    assert not any(c.startswith("hidden_") for c in f_std)

    # `oracle` sieht zusätzlich den latenten Zeitpuffer
    assert "hidden_zeit_puffer" in f_ora
    assert set(f_real) < set(f_std) < set(f_ora)


def test_ap17_end_to_end_mini_benchmark_and_epistemic_hygiene(tmp_path: Path):
    # Seed-Offset-+100-Prüfung für die 20 Produktions-Seeds
    prod_seeds = [AP17_MULTISEED_BASE + r for r in range(20)]
    assert not any((s + 100) in set(prod_seeds) for s in prod_seeds)

    svg_p = tmp_path / "tradeoff.svg"
    res = run_student_time_scarcity_benchmark(
        out_dir=tmp_path / "ap17_out",
        n_students_ref=360,
        population_seed_ref=17500,
        n_replicates_k=3,
        n_seeds_nudge=2,
        n_students_nudge=320,
        max_workers=1,
        out_svg=svg_p,
    )
    assert svg_p.exists()
    pred_modes = res["exante_predictability_t2"]["modes"]
    for m in ("realistic", "standard", "oracle"):
        bt = pred_modes[m]["binary_tasks"]["ap17_extra_module_drop_rep0"]
        assert "pr_auc_pos" in bt and "pr_auc_neg" in bt and "prevalence_pi0" in bt
        if bt["roc_auc"] is not None:
            assert bt["pr_auc_pos"] is not None
            assert bt["pr_auc_neg"] is not None

    # Epistemische Abgrenzung: Kein Bezug zu realen Hochschulen im AP-17-Code oder SVG
    src_txt = (REPO_ROOT / "src" / "deepsupport" / "evaluation" / "student_time_scarcity_benchmark.py").read_text(encoding="utf-8")
    svg_txt = svg_p.read_text(encoding="utf-8")
    for banned in ("HSKL", "HS-KL", "Kaiserslautern", "SoliD", "SLC"):
        assert banned.lower() not in src_txt.lower()
        assert banned.lower() not in svg_txt.lower()
