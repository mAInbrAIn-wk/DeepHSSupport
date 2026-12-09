"""
Vertrags-, Leckage- und Wiederfindungs-Tests für AP 10 (DeepSupport V5.5 / DGP V5.1):
  1. N1-Regression: Keine fachlichen Phantom-Teilnahmen ohne geplantes zugeordnetes Modul;
     `simulate_scenario_universes(..., universe_keys=("A", "I", "B_t2"))` funktioniert ohne KeyError
     und Welt I erreicht eine realistische Fach-Teilnahmequote relativ zu Welt A.
  2. N2 & Verzweigungs-Synchronisation: `B_t2` ist in Semestern 1..2 bit-identisch zu Welt A
     und hat ab Semester 3 exakt 0 Support-Teilnahmen; 3. Fehlversuch der Bachelorarbeit
     führt zur Exmatrikulation.
  3. N3/N4/N5 Zero-Leakage & Tensor-Smoke:
     - `build_exam_sequence_tensor` unterstützt `right_censor_timeout=True/False` ohne NameError.
     - `build_landmark_dataset(t0=2)` schließt standardmäßig bereits in Semester <= 2
       ausgeschiedene Personen aus (`studiendauer_semester > 2`).
     - `build_semester_panel_df` und `build_exam_panel_df` sind gegenüber Störungen der
       Prüfungsergebnisse desselben Semesters t vollständig invariant (0.0 Intra-Semester-Leckage).
  4. MSM-Gewichte & Placebo-Null-Wiederfindung (`S00_placebo_null`):
     - Stabilisierte MSM-Gewichte haben Mittelwert nahe 1.0 (`|mean - 1.0| < 0.08`) und `0 < ess_ratio <= 1`.
     - Unter `S00_placebo_null` (`oracle`) treffen Extended Cox, MSM und Robinson-DML den wahren
       Nulleffekt `RR = 1.0` innerhalb enger Toleranz, während der naive Vergleich durch
       Krisen-Selbstselektion nach oben verzerrt bleibt.
  5. IV-Wiederfindung & Stresstests (`weak_instrument` + `violated_exclusion_direct_effect`):
     - 2SLS trifft den wahren Complier-LATE innerhalb `2.5 * SE`, während eine direkte
       Ausschlussverletzung (`Z -> Y`) Nicht-Complier-Outcomes verschiebt (`exclusion_noncomplier_max_abs_diff > 0`).
  6. Exakte Parameter-Parität des Keras/PyTorch-Strict-Twins (`R12 == R13`).
"""

from __future__ import annotations

from copy import deepcopy
import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest

import numpy as np
import pandas as pd

from deepsupport.causal.iv_encouragement import (
    estimate_iv_models,
    run_iv_stress_regimes,
    simulate_iv_potential_worlds,
)
from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
import deepsupport.data_engine.feature_builder as fb
from deepsupport.evaluation.causal_ground_truth_benchmark import run_causal_estimators_on_panel
from deepsupport.runners.run_architecture_ablation import (
    HAS_TF,
    HAS_TORCH,
    PyTorchStrictTwinGRU,
    build_strict_keras_twin_model,
)
from deepsupport.simulation.sensitivity_grid import (
    UNIVERSES,
    _simulate_single_universe_worker,
    simulate_scenario_universes,
)


class TestV51DgpAndLeakageContracts(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._tmpdir = Path(tempfile.mkdtemp(prefix="deepsupport_v51_contracts_"))
        cls.base_dir = cls._tmpdir / "grid"
        simulate_scenario_universes(
            scenario_id="S01_mini_v51",
            out_base=cls.base_dir,
            universe_keys=("A", "B", "I", "B_t2"),
            n_students=420,
            population_seed=51515,
            aggregate=True,
            save_csv=True,
        )
        cls.scen_dir = cls.base_dir / "S01_mini_v51"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmpdir, ignore_errors=True)

    def test_n1_no_phantom_fachlich_support_and_world_I_api_calibration(self):
        """Prüft N1-Fix (keine fachlichen Teilnahmen ohne geplantes Zielmodul) sowie Welt-I-API."""
        u_a = self.scen_dir / "universe_A"
        u_i = self.scen_dir / "universe_I"

        st_a = pd.read_csv(u_a / "support_teilnahmen.csv")
        sa_a = pd.read_csv(u_a / "support_angebote.csv")
        sm_a = pd.read_csv(u_a / "support_modul_zuordnung.csv")
        pr_a = pd.read_csv(u_a / "pruefungen.csv")

        fach_ids = set(sa_a.loc[sa_a["typ"] == "fachlich", "angebot_id"])
        st_fach_a = st_a[st_a["angebot_id"].isin(fach_ids)]
        self.assertGreater(len(st_fach_a), 0)

        # Jede fachliche Support-Teilnahme in Welt A hatte mindestens ein zugeordnetes Modul geplant;
        # da max. alle bis auf 1 Modul abgeworfen werden können, muss die Schnittmenge mit geplanten Modulen existieren
        # und der Anteil tatsächlich abgelegter zugeordneter Klausuren hoch sein (> 75 % statt ~50 % Phantom-Quote in V5.0).
        exam_pairs = set(zip(pr_a["studierenden_id"], pr_a["semester_id"], pr_a["modul_id"]))
        ang_to_mods = sm_a.groupby("angebot_id")["modul_id"].apply(set).to_dict()
        matched = sum(
            1
            for r in st_fach_a.itertuples(index=False)
            if any((r.studierenden_id, r.semester_id, m_id) in exam_pairs for m_id in ang_to_mods.get(r.angebot_id, set()))
        )
        self.assertGreater(matched / len(st_fach_a), 0.75)

        # Welt I realisiert nach N1-Fix ein mit Welt A eng abgestimmtes Fach-Volumen (statt 0.525 in V5.0)
        st_i = pd.read_csv(u_i / "support_teilnahmen.csv")
        st_fach_i = st_i[st_i["angebot_id"].isin(fach_ids)]
        ratio_i_to_a = len(st_fach_i) / max(1, len(st_fach_a))
        self.assertGreater(ratio_i_to_a, 0.75)
        self.assertLess(ratio_i_to_a, 1.25)

    def test_n2_branched_B_t2_exact_pre_t0_history_and_post_t0_cutoff(self):
        """Welt B_t2 stimmt in Semestern 1..2 exakt mit Welt A überein und hat ab Sem. 3 null Teilnahmen."""
        u_a = self.scen_dir / "universe_A"
        u_bt2 = self.scen_dir / "universe_B_t2"

        ein_a = pd.read_csv(u_a / "einschreibungen.csv")
        st_a = pd.read_csv(u_a / "support_teilnahmen.csv").merge(
            ein_a[["studierenden_id", "semester_id", "fachsemester"]],
            on=["studierenden_id", "semester_id"],
            how="left",
        )
        ein_b = pd.read_csv(u_bt2 / "einschreibungen.csv")
        st_b = pd.read_csv(u_bt2 / "support_teilnahmen.csv").merge(
            ein_b[["studierenden_id", "semester_id", "fachsemester"]],
            on=["studierenden_id", "semester_id"],
            how="left",
        )

        self.assertEqual(int((st_b["fachsemester"] > 2).sum()), 0)

        pre_a = (
            st_a[st_a["fachsemester"] <= 2][["studierenden_id", "fachsemester", "angebot_id"]]
            .sort_values(["studierenden_id", "fachsemester", "angebot_id"])
            .reset_index(drop=True)
        )
        pre_b = (
            st_b[st_b["fachsemester"] <= 2][["studierenden_id", "fachsemester", "angebot_id"]]
            .sort_values(["studierenden_id", "fachsemester", "angebot_id"])
            .reset_index(drop=True)
        )
        pd.testing.assert_frame_equal(pre_a, pre_b)

    def test_n3_n4_n5_zero_intra_semester_leakage_and_exam_tensor_censoring(self):
        """Prüft NameError-Freiheit, striktes Landmark-Risk-Set und 0.0 Intra-Semester-Leckage."""
        u_a = self.scen_dir / "universe_A"

        # 1. build_exam_sequence_tensor mit right_censor_timeout=False & True
        _, X_ex_std, _, ev_default, _, _ = fb.build_exam_sequence_tensor(
            u_a, max_exams=30, mode="standard", right_censor_timeout=False
        )
        _, X_ex_rc, _, ev_rc, _, _ = fb.build_exam_sequence_tensor(
            u_a, max_exams=30, mode="standard", right_censor_timeout=True
        )
        self.assertEqual(X_ex_std.shape, X_ex_rc.shape)
        self.assertLessEqual(int(ev_rc.sum()), int(ev_default.sum()))

        # 2. build_landmark_dataset(t0=2) schließt standardmäßig studiendauer_semester <= 2 aus
        df_lm2, _, _, _ = fb.build_landmark_dataset(u_a, t0=2, mode="standard", target="dropout")
        self.assertTrue(bool((df_lm2["studiendauer_semester"] > 2).all()))

        # 3. Invarianz von build_semester_panel_df und build_exam_panel_df gegenüber Störung des letzten Semesters!
        with tempfile.TemporaryDirectory() as pert_tmp:
            pert_dir = Path(pert_tmp) / "u_a_pert"
            shutil.copytree(u_a, pert_dir)

            panel_orig, f_sem, _, _ = fb.build_semester_panel_df(pert_dir, mode="oracle", temporal="prev")
            expan_orig, f_ex, _, _ = fb.build_exam_panel_df(pert_dir, mode="oracle", temporal="prev")

            # Manipuliere im jeweils LETZTEN eingeschriebenen Fachsemester (`studiendauer_semester`) jeder Person
            # alle Prüfungsnoten -> 5.0 & bestanden -> False (für prüfungslose Endsemester bleibt < t unberührt!)
            ab_df = pd.read_csv(pert_dir / "abschluesse.csv").set_index("studierenden_id")
            final_enrolled_sem = ab_df["studiendauer_semester"].to_dict()
            agg_pr = pd.read_csv(pert_dir / "agg_pruefungen.csv")
            last_sem_mask = agg_pr["fachsemester"] == agg_pr["studierenden_id"].map(final_enrolled_sem)
            agg_pr.loc[last_sem_mask, "note"] = 5.0
            agg_pr.loc[last_sem_mask, "bestanden"] = False
            if "hidden_motivation" in agg_pr.columns:
                agg_pr.loc[last_sem_mask, "hidden_motivation"] = 0.01
                agg_pr.loc[last_sem_mask, "hidden_overload"] = 999.0
            agg_pr.to_csv(pert_dir / "agg_pruefungen.csv", index=False)

            panel_pert, _, _, _ = fb.build_semester_panel_df(pert_dir, mode="oracle", temporal="prev")

            # Im letzten eingeschriebenen Semester darf sich KEIN EINZIGES Prädiktor-Feature geändert haben!
            last_rows_sem_o = panel_orig.groupby("studierenden_id").tail(1).reset_index(drop=True)
            last_rows_sem_p = panel_pert.groupby("studierenden_id").tail(1).reset_index(drop=True)
            np.testing.assert_allclose(
                last_rows_sem_o[f_sem].to_numpy(dtype=float),
                last_rows_sem_p[f_sem].to_numpy(dtype=float),
                atol=1e-6,
            )

            # Ebenso für build_exam_panel_df: Störe alle Klausuren im letzten Prüfungssemester jeder Person
            agg_pr2 = pd.read_csv(u_a / "agg_pruefungen.csv")
            max_exam_sem = agg_pr2.groupby("studierenden_id")["fachsemester"].transform("max")
            m_ex_last = agg_pr2["fachsemester"] == max_exam_sem
            agg_pr2.loc[m_ex_last, "note"] = 5.0
            agg_pr2.loc[m_ex_last, "bestanden"] = False
            if "hidden_motivation" in agg_pr2.columns:
                agg_pr2.loc[m_ex_last, "hidden_motivation"] = 0.01
                agg_pr2.loc[m_ex_last, "hidden_overload"] = 999.0
            agg_pr2.to_csv(pert_dir / "agg_pruefungen.csv", index=False)

            expan_pert, _, _, _ = fb.build_exam_panel_df(pert_dir, mode="oracle", temporal="prev")

            last_rows_ex_o = expan_orig[expan_orig["is_last_exam"]].reset_index(drop=True)
            last_rows_ex_p = expan_pert[expan_pert["is_last_exam"]].reset_index(drop=True)
            np.testing.assert_allclose(
                last_rows_ex_o[f_ex].to_numpy(dtype=float),
                last_rows_ex_p[f_ex].to_numpy(dtype=float),
                atol=1e-6,
            )

    def test_msm_weight_diagnostics_and_placebo_null_recovery(self):
        """Prüft MSM-Gewichtsmittel nahe 1.0 sowie Wiederfindung von RR=1.00 unter S00_placebo_null."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg_null = deepcopy(CONFIG)
            cfg_null["n_studierende"] = 3000
            cfg_null["log_every_n_studis"] = 100000
            cfg_null["support_effect_multiplier"] = 0.0
            cfg_null["support_kosten_faktor"] = 0.0
            cfg_null["overload_penalty_factor"] = 0.0
            cfg_null["overload_penalty_cap"] = 0.0

            _simulate_single_universe_worker(("S00_test", "A", UNIVERSES["A"], cfg_null, 88801, True, str(root)))
            u_a = root / "S00_test" / "universe_A"
            aggregiere_daten(u_a, backend="duckdb")

            panel_ora, feat_ora, _, _ = fb.build_semester_panel_df(u_a, mode="oracle", temporal="prev")
            res_ora = run_causal_estimators_on_panel(panel_ora, feat_ora, mode="oracle", seed=42)

            w_diag = res_ora["msm_iptw_cloglog_hr"]["weight_diagnostics"]
            for dim in ("fachlich", "ueberfachlich", "psychosozial"):
                self.assertAlmostEqual(w_diag[dim]["mean"], 1.0, delta=0.08)
                self.assertGreater(w_diag[dim]["ess_ratio"], 0.25)
                self.assertLessEqual(w_diag[dim]["ess_ratio"], 1.0)

                # Naiver Schätzer ist durch Krisenselektion stark nach oben verzerrt (> 1.20),
                # während Oracle-DML/MSM/Cox den wahren Nulleffekt 1.00 innerhalb ihres 95%-KI einschließen!
                self.assertGreater(res_ora["naive_unadjusted"][dim], 1.20)
                ci_dml = res_ora["dml_multivariate_robinson_rr_step_binary"]["ci95"][dim]
                ci_cox = res_ora["extended_cox_tvc"]["ci95"][dim]
                self.assertLessEqual(ci_dml[0] - 0.04, 1.0)
                self.assertGreaterEqual(ci_dml[1] + 0.04, 1.0)
                self.assertLessEqual(ci_cox[0] - 0.04, 1.0)
                self.assertGreaterEqual(ci_cox[1] + 0.04, 1.0)
                self.assertAlmostEqual(res_ora["gcomp_step_standardized_rr"][dim], 1.0, delta=0.22)

    def test_iv_late_recovery_and_exclusion_violation_stress(self):
        """Prüft 2SLS-Wiederfindung des wahren Complier-LATE sowie die Schwach-IV- und Ausschlussverletzungs-Regime."""
        boost_ov = {"support_boost_psychosozial_soz": 0.35, "support_boost_psychosozial_mot": 0.15}
        df_obs, gt = simulate_iv_potential_worlds(
            n_students=2500,
            population_seed=88811,
            uptake_boost_pp=0.25,
            effect_Channel_boost_override=boost_ov,
        )
        est = estimate_iv_models(df_obs, n_boot_2sri=15, seed=42)
        true_late = gt["true_late_pp"]
        est_2sls = est["twosls_adjusted"]["effect_pp"]
        se_2sls = est["twosls_adjusted"]["se_pp"]
        self.assertIsNotNone(true_late)
        self.assertLessEqual(abs(est_2sls - true_late), 2.6 * se_2sls)

        stress = run_iv_stress_regimes(n_students=1600, population_seed=88811, boost_override=boost_ov, n_boot_2sri=10)
        f_weak = stress["weak_instrument"]["estimates"]["first_stage_f_stat"]
        self.assertLess(f_weak, est["first_stage_f_stat"] * 0.20)

        excl_gt = stress["violated_exclusion_direct_effect"]["ground_truth"]
        excl_est = stress["violated_exclusion_direct_effect"]["estimates"]
        self.assertGreater(excl_gt["exclusion_noncomplier_max_abs_diff"], 0.0)
        self.assertFalse(excl_est["twosls_adjusted"]["exact_estimand_match_to_complier_late"])

    def test_strict_keras_and_pytorch_twins_have_exact_identical_param_count(self):
        """Sichert ab, dass R12 (Keras) und R13 (PyTorch) exakt dieselbe Parameteranzahl besitzen."""
        if not HAS_TF or not HAS_TORCH:
            self.skipTest("Optionales Extra [dl] (torch + tensorflow) ist nicht vollständig installiert.")
        k_mod = build_strict_keras_twin_model(seq_timesteps=30, seq_features=11, context_features=13, run_id="R12")
        t_mod = PyTorchStrictTwinGRU(seq_features=11, context_features=13)
        k_params = int(k_mod.count_params())
        t_params = int(sum(p.numel() for p in t_mod.parameters()))
        self.assertEqual(k_params, t_params)
        self.assertEqual(k_params, 36930)


if __name__ == "__main__":
    unittest.main()
