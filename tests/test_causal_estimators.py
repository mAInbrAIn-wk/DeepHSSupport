"""
Produktions-Vertragstests für Kausalschätzer, Feature-Modi & Policy-Targeting (AP 1 / AP 2 / AP 5).
==================================================================================================
Testet die ECHTEN Produktionsmodule in `src/deepsupport/` auf einer synchronisierten
Mini-Parallelwelten-Simulation (DGP V5.0) statt isolierter Spielzeug-Arrays:
  1. End-to-End Kausal-Benchmark (`compute_principal_stratification`, `run_causal_estimators_on_panel`,
     `run_policy_targeting_showcase` mit `t0=0` UND verzweigtem `t0=2 -> t=3..16`).
  2. NNT/NNH-Randwert-Garantie (`effective_nnt is None` bei Null-/Schadenseffekt statt `1e8`).
  3. Echte PyTorch-Kausalklassen (`PyTorchMSM` Robins-2000 + Konvergenzcheck, `PyTorchDMLSurvival`,
     `PyTorchGComputation` stochastischer Rollout).
  4. Feature-Builder-Verträge (`einschreibungen.csv`-Join ohne `-99.0`-Lücken, `gradeblind_oracle`
     ohne `hidden_erwartete_note`, verzögerte Kumulativ-Features in `temporal='cum'`).
"""

import importlib.util
from copy import deepcopy
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np

from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
import deepsupport.data_engine.feature_builder as fb
from deepsupport.evaluation.causal_ground_truth_benchmark import (
    _evaluate_policy_strategies_on_test,
    compute_principal_stratification,
    compute_simulator_ground_truth,
    load_universe_outcomes,
    run_causal_estimators_on_panel,
    run_policy_targeting_showcase,
)
from deepsupport.simulation.sensitivity_grid import UNIVERSES, _simulate_single_universe_worker


class TestCausalEstimatorsProduction(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Erzeugt einmalig ein synchronisiertes Mini-Szenario (N=220, Universen A & B) unter DGP V5.0."""
        cls._tmpdir = Path(tempfile.mkdtemp(prefix="deepsupport_causal_test_"))
        cls.scen_dir = cls._tmpdir / "S01_mini"
        cfg = deepcopy(CONFIG)
        cfg["n_studierende"] = 220
        cls.pop_seed = 42424

        for u_key in ("A", "B"):
            _simulate_single_universe_worker(
                ("S01_mini", u_key, UNIVERSES[u_key], cfg, cls.pop_seed, True, str(cls._tmpdir))
            )
        aggregiere_daten(cls.scen_dir / "universe_A")
        aggregiere_daten(cls.scen_dir / "universe_B")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls._tmpdir, ignore_errors=True)

    def test_principal_stratification_and_simulator_ground_truth(self):
        """Prüft Summeninvarianz (grad + drop == N) und 4-Strata-Zerlegung auf echten Simulationsdaten."""
        universes = load_universe_outcomes(self.scen_dir)
        self.assertIn("A", universes)
        self.assertIn("B", universes)

        ps = compute_principal_stratification(universes["A"], universes["B"])
        self.assertEqual(ps["n_total"], 220)
        self.assertEqual(ps["sum_strata_check"], 220)
        for s_key in ("always_graduates", "rescued_compliers", "always_dropouts", "harmed_defiers"):
            self.assertIn(s_key, ps["strata"])

        gt = compute_simulator_ground_truth(self.scen_dir, universes)
        self.assertIsNotNone(gt["knockout_rr"]["total_A_vs_B"])
        self.assertIsNone(gt["knockout_rr"]["fachlich"])  # Welt C absichtlich nicht generiert -> None statt 0.0!

    def test_production_panel_causal_estimators_and_steckbriefe(self):
        """Prüft alle 5 Panel-Kausalschätzer (`standard` & `oracle`) inkl. Estimand-Steckbrief."""
        u_a = self.scen_dir / "universe_A"
        for mode in ("standard", "oracle"):
            panel, feat_cols, _, _ = fb.build_semester_panel_df(u_a, mode=mode, temporal="prev")
            res = run_causal_estimators_on_panel(panel, feat_cols, mode=mode, seed=42)
            for key in (
                "naive_unadjusted",
                "extended_cox_tvc",
                "msm_iptw_cloglog_hr",
                "dml_multivariate_robinson_rr_step_binary",
                "gcomp_step_standardized_rr",
            ):
                self.assertIn(key, res)
                self.assertIn("steckbrief", res[key])
                for dim in ("fachlich", "ueberfachlich", "psychosozial"):
                    val = res[key][dim]
                    self.assertIsNotNone(val)
                    self.assertTrue(np.isfinite(val))
            # Sicherstellen, dass keine alte Fehlbenennung dml_multivariate_robinson_hr mehr existiert
            self.assertNotIn("dml_multivariate_robinson_hr", res)

    def test_both_policy_targeting_horizons_and_nnt_null_contract(self):
        """Prüft beide Policy-Horizonte (t0=0 & verzweigtes t0=2) sowie NNT=None bei ATT<=0."""
        universes = load_universe_outcomes(self.scen_dir)
        pol = run_policy_targeting_showcase(
            self.scen_dir, universes, population_seed=self.pop_seed, n_boot=30, run_branched_t2=True
        )
        self.assertIn("t0_enrollment", pol)
        self.assertIsNotNone(pol["t2_branched_landmark"])

        for horizon_key in ("t0_enrollment", "t2_branched_landmark"):
            b20 = pol[horizon_key]["policies_by_budget"]["budget_20pct"]
            for strat in (
                "random_lottery", "admin_rule_2var", "ml_risk_score",
                "t_learner_cate", "dr_aipw_cate", "oracle_risk_score",
                "oracle_features_paired_learner", "omniscient_outcome_bound",
            ):
                self.assertIn(strat, b20)
                self.assertIn("delta_arr_vs_random_ci95_pp", b20[strat])
            self.assertNotIn("oracle_true_cate", b20)
            self.assertNotIn("oracle_feature_cate", b20)
        self.assertIn("exante_conditional_oracle_bound", pol["t2_branched_landmark"]["policies_by_budget"]["budget_20pct"])

        # Expliziter Randwert-Test: Null-Effekt & Schadens-Effekt -> effective_nnt MUSS None sein!
        y_base = np.array([0, 1, 0, 1, 0, 1, 0, 1, 0, 1], dtype=float)
        zero_res = _evaluate_policy_strategies_on_test(
            y_full_te=y_base, y_no_te=y_base, strategy_scores={"ml_risk_score": np.arange(10, dtype=float)}, n_boot=10
        )
        self.assertIsNone(zero_res["policies_by_budget"]["budget_20pct"]["ml_risk_score"]["effective_nnt"])

        y_harm_full = np.ones(10, dtype=float)
        y_harm_no = np.zeros(10, dtype=float)
        harm_res = _evaluate_policy_strategies_on_test(
            y_full_te=y_harm_full, y_no_te=y_harm_no, strategy_scores={"ml_risk_score": np.arange(10, dtype=float)}, n_boot=10
        )
        m_harm = harm_res["policies_by_budget"]["budget_20pct"]["ml_risk_score"]
        self.assertIsNone(m_harm["effective_nnt"])
        self.assertAlmostEqual(m_harm["effective_nnh"], 1.0, places=3)

    def test_pytorch_causal_classes_end_to_end(self):
        """Führt die echten Klassen `PyTorchMSM`, `PyTorchDMLSurvival` und `PyTorchGComputation` aus."""
        try:
            import torch  # noqa: F401
        except ImportError:
            self.skipTest("Optionales Extra [dl] (torch) ist in dieser Umgebung nicht installiert.")
        from deepsupport.causal.torch_dml import PyTorchDMLSurvival
        from deepsupport.causal.torch_gcomputation import PyTorchGComputation
        from deepsupport.causal.torch_msm import PyTorchMSM

        u_a = self.scen_dir / "universe_A"
        with tempfile.TemporaryDirectory() as out_tmp:
            out_p = Path(out_tmp)

            msm = PyTorchMSM(data_dir=u_a, output_dir=out_p, mode="standard", temporal="prev", device="cpu", seed=42)
            m_msm = msm.fit_and_evaluate()
            self.assertIn("hr_fachlich", m_msm)
            self.assertIn("converged_cloglog_fachlich", m_msm)

            dml = PyTorchDMLSurvival(
                data_dir=u_a, output_dir=out_p, mode="standard", temporal="prev",
                n_folds=3, epochs_nuisance=2, epochs_dml=2, device="cpu", seed=42,
            )
            m_dml = dml.fit_and_evaluate()
            self.assertIn("rr_step_fach", m_dml)
            self.assertIn("counterfactual_mu0_step", m_dml)

            gcomp = PyTorchGComputation(
                data_dir=u_a, output_dir=out_p, mode="standard", temporal="prev",
                epochs=2, device="cpu", seed=42,
            )
            m_gc = gcomp.fit_and_evaluate()
            self.assertIn("gcomputation_seq_rollout_rr_voluntary_offer", m_gc)
            self.assertEqual(m_gc["sequential_g_formula"]["stochastic_residual_draws_mc"], 20)

    def test_feature_builder_contracts_enrollment_join_and_modes(self):
        """Prüft prüfungslose Semester-Joins, `gradeblind_oracle` und verzögertes `temporal='cum'`."""
        u_a = self.scen_dir / "universe_A"

        # 1. Keine Noten-Leakage in gradeblind_oracle
        _, cols_gbo_p, _, _ = fb.build_semester_panel_df(u_a, mode="gradeblind_oracle", temporal="prev")
        self.assertNotIn("gpa_prev", cols_gbo_p)
        self.assertNotIn("hidden_erwartete_note_prev", cols_gbo_p)
        self.assertIn("hidden_motivation_prev", cols_gbo_p)

        _, cols_gbo_lm, _, _ = fb.build_landmark_dataset(u_a, t0=2, mode="gradeblind_oracle")
        self.assertNotIn("gpa_s1s2", cols_gbo_lm)
        self.assertNotIn("hidden_erwartete_note_s1s2", cols_gbo_lm)
        self.assertIn("hidden_motivation_s1s2", cols_gbo_lm)

        # 2. temporal='cum' im Panel nutzt strikt verzögerte _vorher-Spalten
        _, cols_cum, _, _ = fb.build_semester_panel_df(u_a, mode="standard", temporal="cum")
        self.assertIn("cum_fails_vorher", cols_cum)
        self.assertIn("cum_cp_vorher", cols_cum)
        self.assertNotIn("cum_fails", cols_cum)
        self.assertNotIn("cum_cp", cols_cum)

        # 3. 3D-Semester-Tensor enthält innerhalb der Studiendauer KEINE -99.0-Lücken mehr
        df_ab, _ = fb._load_raw_data(u_a)
        studis, X_seq, _, _, _, _ = fb.build_semester_sequence_tensor(u_a, max_semesters=16, mode="standard")
        dur_map = df_ab.set_index("studierenden_id")["studiendauer_semester"].to_dict()
        for i, sid in enumerate(studis):
            dur = min(int(dur_map[sid]), 16)
            active_slice = X_seq[i, :dur, 0]
            self.assertFalse(
                np.any(active_slice == fb.PADDING_VALUE),
                f"Student {sid} hat unerlaubtes Padding innerhalb aktiver Semester 1..{dur}!",
            )

    def test_rct_world_naive_and_adjusted_recover_true_protective_effect(self):
        """
        Statistischer Korrektheitstest (kein reiner Smoke-Test!):
        In einer selektionsfreien RCT-Welt (`rct_support_uptake=True`) mit starkem
        Förderimpuls muss SOWOHL der naive Vergleich als auch Robinson-DML / MSM
        ohne systematischen Vorzeichenfehler den wahren Schutzeffekt (< 1.0) treffen.
        """
        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            cfg_rct = deepcopy(CONFIG)
            cfg_rct["n_studierende"] = 1800
            cfg_rct["rct_support_uptake"] = True
            cfg_rct["rct_rates"] = {"fachlich": 0.0, "ueberfachlich": 0.45, "psychosozial": 0.0}
            cfg_rct["support_boost_ueberfachlich_mot"] = 0.25
            cfg_rct["support_kosten_faktor"] = 0.0
            for u_k in ("A", "B"):
                _simulate_single_universe_worker(("S_rct_test", u_k, UNIVERSES[u_k], cfg_rct, 77701, True, str(tmp_p)))
            u_a = tmp_p / "S_rct_test" / "universe_A"
            u_b = tmp_p / "S_rct_test" / "universe_B"
            aggregiere_daten(u_a)
            aggregiere_daten(u_b)

            universes = load_universe_outcomes(tmp_p / "S_rct_test")
            gt = compute_simulator_ground_truth(tmp_p / "S_rct_test", universes)
            true_rr_cohort = gt["knockout_rr"]["total_A_vs_B"]
            self.assertLess(true_rr_cohort, 0.85)

            panel, feat_cols, _, _ = fb.build_semester_panel_df(u_a, mode="standard", temporal="prev")
            est = run_causal_estimators_on_panel(panel, feat_cols, mode="standard", seed=42)

            naive_uebf = est["naive_unadjusted"]["ueberfachlich"]
            dml_uebf = est["dml_multivariate_robinson_rr_step_binary"]["ueberfachlich"]
            msm_uebf = est["msm_iptw_cloglog_hr"]["ueberfachlich"]

            # Über ~7 Semester kumuliert sich ein 1-Schritt-RR von ~0.87 zu true_rr_cohort < 0.85 (0.87^5 ~ 0.50);
            # ohne N4-Post-Treatment-Leckage stimmen Naiv und DML in der RCT-Welt auf wenige Hundertstel überein:
            self.assertLess(naive_uebf, 0.92)
            self.assertLess(dml_uebf, 0.92)
            self.assertLess(msm_uebf, 0.92)
            self.assertLess(abs(naive_uebf - dml_uebf), 0.08)

    def test_sharp_null_placebo_world_removes_indication_bias(self):
        """
        Statistischer Korrektheitstest unter scharfer Nullwirkung (`S00_placebo_null`):
        Bei `support_effect_multiplier=0` und `support_kosten_faktor=0` ist die wahre
        Wirkung exakt `RR_true == 1.0000`, während Krisen-Selbstselektion den naiven
        Vergleich massiv über `1.35` treibt. Adjustierte Schätzer müssen zur Eins zurückkehren.
        """
        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            cfg_null = deepcopy(CONFIG)
            cfg_null["n_studierende"] = 2000
            cfg_null["support_effect_multiplier"] = 0.0
            cfg_null["support_kosten_faktor"] = 0.0
            cfg_null["overload_penalty_factor"] = 0.0
            cfg_null["overload_penalty_cap"] = 0.0
            for u_k in ("A", "B"):
                _simulate_single_universe_worker(("S00_null_test", u_k, UNIVERSES[u_k], cfg_null, 88801, True, str(tmp_p)))
            u_a = tmp_p / "S00_null_test" / "universe_A"
            u_b = tmp_p / "S00_null_test" / "universe_B"
            aggregiere_daten(u_a)
            aggregiere_daten(u_b)

            universes = load_universe_outcomes(tmp_p / "S00_null_test")
            gt = compute_simulator_ground_truth(tmp_p / "S00_null_test", universes)
            self.assertAlmostEqual(gt["knockout_rr"]["total_A_vs_B"], 1.0, places=6)

            panel_ora, feat_ora, _, _ = fb.build_semester_panel_df(u_a, mode="oracle", temporal="prev")
            est_ora = run_causal_estimators_on_panel(panel_ora, feat_ora, mode="oracle", seed=42)

            # Naiver Schätzer zeigt massiven Scheinschaden (> 1.40), während Cox & DML nahe 1.00 liegen!
            self.assertGreater(est_ora["naive_unadjusted"]["fachlich"], 1.40)
            self.assertAlmostEqual(est_ora["extended_cox_tvc"]["fachlich"], 1.0, delta=0.14)
            self.assertAlmostEqual(est_ora["dml_multivariate_robinson_rr_step_binary"]["fachlich"], 1.0, delta=0.14)


if __name__ == "__main__":
    unittest.main()
