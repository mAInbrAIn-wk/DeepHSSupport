"""
Vertrags- & Regressionstests für AP 11 (Fünftes externes Code- & Methoden-Review, V5.6):
  (a) Externes `--out_dir` außerhalb von `REPO_ROOT` in `run_iv_encouragement_benchmark`
      läuft ohne `relative_to`-Absturz durch und erzeugt parameterneutrale Schlüssel
      (`reference_run`, `multiseed`).
  (b) Konstantes Instrument (`Var(Z) == 0`) bzw. konstante Behandlung (`Var(A) == 0`) in
      `estimate_iv_models` liefert `identification_status == "not_identified"` und `None` (`null`)
      für `effect_pp`, `se_pp` und `ci95_pp` statt stiller Pseudoinversen-Zahlen.
  (c) Unter direktem Einladungseffekt (`direct_dropout_delta_pp != 0`) trennt `world_direct_only`
      exakt `complier_assignment_effect_pp == direct_effect_compliers_pp + true_treatment_late_pp`;
      bei `uptake_boost_pp == 0.0` ist die Complier-Menge leer (`None`), obwohl `true_itt_pp != 0`.
  (d) Ein interner `ImportError` während des GRU-Trainings in `run_quickstart_demo.run_demo`
      wird NICHT als fehlendes optionales `[dl]`-Extra maskiert, sondern schreibt
      `gru_status == "failed"` in `quickstart_summary.json` und wirft die Exception weiter.
  (e) Drei-Zustands-Summenvertrag (`abschluss + beobachteter_abbruch + aktiv_am_horizont == N`
      über `A, B, I, B_t2`), Ex-ante- vs. Ex-post-Obergrenze ohne `oracle_true_cate`-Altlasten,
      Ressourcenbilanz je Strategie sowie Hash-Invarianz des Default-0.0-Feedback-Schalters (`AP 11.8`).
"""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from deepsupport.causal.iv_encouragement import (
    estimate_iv_models,
    run_iv_encouragement_benchmark,
    simulate_iv_potential_worlds,
)
from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.causal_ground_truth_benchmark import (
    compute_simulator_ground_truth,
    load_universe_outcomes,
    run_policy_targeting_showcase,
)
from deepsupport.runners.run_quickstart_demo import run_demo
from deepsupport.simulation.export import compute_effective_sim_config_sha256
from deepsupport.simulation.sensitivity_grid import simulate_scenario_universes


class TestReview5Contracts(unittest.TestCase):

    def test_a_external_out_dir_outside_repo_root_and_neutral_keys(self):
        """(a) Externes `out_dir` außerhalb des Repositories darf am Laufende nicht an `relative_to` scheitern."""
        with tempfile.TemporaryDirectory(prefix="deepsupport_ext_iv_") as ext_tmp:
            ext_dir = Path(ext_tmp) / "iv_out"
            res = run_iv_encouragement_benchmark(
                n_students_ref=260,
                n_seeds_mc=2,
                n_students_mc=200,
                max_workers=1,
                out_dir=ext_dir,
            )
            summary_p = ext_dir / "metrics" / "iv_encouragement_summary.json"
            self.assertTrue(summary_p.exists())
            loaded = json.loads(summary_p.read_text(encoding="utf-8"))
            self.assertIn("reference_run", loaded)
            self.assertIn("multiseed", loaded)
            self.assertEqual(loaded["endpoint"], "y_noncompletion_h16")
            self.assertEqual(loaded["reference_run"]["n_students"], 260)
            self.assertEqual(loaded["multiseed"]["n_seeds"], 2)
            self.assertTrue(Path(res["manifest_path"]).name == "run_manifest.json")

    def test_b_constant_instrument_returns_not_identified_and_null_estimates(self):
        """(b) Konstantes Instrument Z liefert `not_identified` und `null` statt Pseudoinversen-Zahlen."""
        df_obs, _ = simulate_iv_potential_worlds(
            n_students=400,
            population_seed=51234,
            uptake_boost_pp=0.25,
        )
        df_const_z = df_obs.copy()
        df_const_z["z_assigned"] = 0
        # Sicherstellen, dass Behandlung und Outcome trotzdem variieren
        self.assertGreater(df_const_z["a_treated"].nunique(), 1)
        self.assertGreater(df_const_z["y_noncompletion_h16"].nunique(), 1)

        est = estimate_iv_models(df_const_z, n_boot_2sri=10, seed=42)
        self.assertEqual(est["identification_status"], "not_identified")
        self.assertIsNone(est["first_stage_f_stat"])
        for iv_key in ("wald_iv", "twosls_adjusted", "twosri_control_function"):
            self.assertEqual(est[iv_key]["identification_status"], "not_identified")
            self.assertIsNone(est[iv_key]["effect_pp"])
            self.assertIsNone(est[iv_key]["se_pp"])
            self.assertIsNone(est[iv_key]["ci95_pp"])

        # Naiver Vergleich & OLS auf A bleiben bei variierendem A identifiziert
        self.assertEqual(est["naive_unadjusted_diff"]["identification_status"], "ok")
        self.assertIsNotNone(est["naive_unadjusted_diff"]["effect_pp"])

    def test_c_direct_invitation_effect_decomposes_assignment_vs_treatment_late(self):
        """(c) Unter Ausschlussverletzung trennt `world_direct_only` direkten Z-Effekt und Teilnahme-LATE exakt."""
        # Fall 1: Direkter Einladungseffekt ohne Teilnahme-Impuls (uptake_boost_pp = 0 -> 0 % Compliers)
        _, gt_zero_uptake = simulate_iv_potential_worlds(
            n_students=1200,
            population_seed=61111,
            uptake_boost_pp=0.0,
            direct_dropout_delta_pp=-0.03,
        )
        self.assertFalse(gt_zero_uptake["exclusion_restriction_holds"])
        self.assertEqual(gt_zero_uptake["strata_shares_pct"]["compliers"], 0.0)
        self.assertIsNone(gt_zero_uptake["complier_assignment_effect_pp"])
        self.assertIsNone(gt_zero_uptake["true_treatment_late_pp"])
        self.assertIsNone(gt_zero_uptake["true_late_pp"])
        self.assertLess(gt_zero_uptake["true_itt_pp"], 0.0)

        # Fall 2: Aktiver Teilnahme-Impuls UND direkter Einladungseffekt -> exakte Teleskopsumme auf Compliers
        _, gt_viol = simulate_iv_potential_worlds(
            n_students=2200,
            population_seed=62222,
            uptake_boost_pp=0.25,
            effect_Channel_boost_override={"support_boost_psychosozial_soz": 0.35, "support_boost_psychosozial_mot": 0.15},
            direct_dropout_delta_pp=-0.025,
        )
        self.assertFalse(gt_viol["exclusion_restriction_holds"])
        assign_eff = gt_viol["complier_assignment_effect_pp"]
        direct_eff = gt_viol["direct_effect_compliers_pp"]
        treat_late = gt_viol["true_treatment_late_pp"]
        self.assertIsNotNone(assign_eff)
        self.assertIsNotNone(direct_eff)
        self.assertIsNotNone(treat_late)
        self.assertLess(direct_eff, 0.0)
        self.assertAlmostEqual(assign_eff, direct_eff + treat_late, places=3)
        self.assertNotAlmostEqual(assign_eff, treat_late, places=2)
        self.assertEqual(gt_viol["true_late_pp"], treat_late)

    def test_d_quickstart_internal_import_error_during_training_is_marked_failed(self):
        """(d) Ein interner `ImportError` während des GRU-Trainings muss `gru_status='failed'` schreiben und werfen."""
        def _broken_gru_trainer(*args, **kwargs):
            raise ImportError("Simulated internal broken import inside GRU trainer")

        with tempfile.TemporaryDirectory(prefix="deepsupport_qs_fail_") as tmp:
            out_dir = Path(tmp) / "qs_fail"
            with self.assertRaises(ImportError):
                run_demo(
                    n_students=110,
                    pop_seed=70707,
                    out_dir=out_dir,
                    epochs_gru=1,
                    _gru_trainer_override=_broken_gru_trainer,
                )
            summary_p = out_dir / "quickstart_summary.json"
            self.assertTrue(summary_p.exists())
            fail_j = json.loads(summary_p.read_text(encoding="utf-8"))
            self.assertEqual(fail_j["status"], "failed")
            self.assertEqual(fail_j["predictive_comparison"]["gru_status"], "failed")
            self.assertIn("ImportError", fail_j["predictive_comparison"]["gru_error"])

    def test_e_three_state_sum_exante_bound_resources_and_feedback_hash(self):
        """(e) Prüft 3-Zustands-Summenvertrag, Ex-ante-Obergrenze, Ressourcenbilanz und Feedback-Hash."""
        # 1. Default-0.0-Schalter ändert den Konfigurations-SHA-256 gegenüber einem Dict ohne diese Schlüssel NICHT
        cfg_legacy = {
            k: v
            for k, v in deepcopy(CONFIG).items()
            if k not in ("soz_int_grade_feedback_fail", "soz_int_grade_feedback_pass")
        }
        self.assertEqual(
            compute_effective_sim_config_sha256(CONFIG),
            compute_effective_sim_config_sha256(cfg_legacy),
        )
        cfg_fb = deepcopy(CONFIG)
        cfg_fb["soz_int_grade_feedback_fail"] = 0.04
        self.assertNotEqual(
            compute_effective_sim_config_sha256(CONFIG),
            compute_effective_sim_config_sha256(cfg_fb),
        )

        # 2. Mini-Szenario über A, B, I, B_t2
        with tempfile.TemporaryDirectory(prefix="deepsupport_ap11_e_") as tmp:
            root = Path(tmp)
            n_coh = 260
            simulate_scenario_universes(
                scenario_id="S01_ap11_mini",
                out_base=root,
                universe_keys=("A", "B", "I", "B_t2"),
                n_students=n_coh,
                population_seed=81818,
                aggregate=True,
                save_csv=True,
                max_workers=1,
            )
            scen_dir = root / "S01_ap11_mini"
            universes = load_universe_outcomes(scen_dir)
            gt = compute_simulator_ground_truth(scen_dir, universes)

            self.assertEqual(gt["endpoint"], "y_noncompletion_h16")
            for u_k in ("A", "B", "I", "B_t2"):
                ts = gt["three_state_breakdown"][u_k]
                s_sum = (
                    ts["abschluss"]["n"]
                    + ts["beobachteter_abbruch"]["n"]
                    + ts["aktiv_am_horizont"]["n"]
                )
                self.assertEqual(s_sum, n_coh)
                self.assertEqual(ts["sum_check"], n_coh)

            self.assertEqual(gt["observed_dropout_sensitivity"]["endpoint"], "y_observed_dropout")
            self.assertIsNotNone(gt["observed_dropout_sensitivity"]["principal_stratification_A_vs_B"])

            pol = run_policy_targeting_showcase(
                scen_dir,
                universes,
                population_seed=81818,
                n_boot=25,
                run_branched_t2=True,
                n_exante_replicates=4,
                exante_max_workers=1,
            )
            t2 = pol["t2_branched_landmark"]
            self.assertEqual(t2["endpoint"], "y_noncompletion_h16")
            b10 = t2["policies_by_budget"]["budget_10pct"]
            self.assertIn("exante_conditional_oracle_bound", b10)
            self.assertIn("omniscient_outcome_bound", b10)
            self.assertIn("oracle_features_paired_learner", b10)
            self.assertNotIn("oracle_true_cate", b10)
            self.assertNotIn("oracle_feature_cate", b10)

            # Ressourcenbilanz-Felder vorhanden und konsistent
            dr10 = b10["dr_aipw_cate"]
            self.assertGreater(dr10["n_offered_access"], 0)
            self.assertIn("realized_participations", dr10)
            self.assertIn("realized_support_hours", dr10)
            self.assertIn("prevented_per_100_offers", dr10)
            self.assertIn("prevented_per_1000_hours", dr10)

            # Varianzzerlegung Ex-ante vs. Post-t0-Rauschen summiert auf 100 %
            vd = t2["exante_vs_expost_variance_decomposition"]
            self.assertAlmostEqual(
                vd["exante_explainable_variance_share_pct"] + vd["irreducible_post_t0_noise_variance_share_pct"],
                100.0,
                places=1,
            )
            self.assertEqual(t2["observed_dropout_only_policy"]["endpoint"], "y_observed_dropout")


if __name__ == "__main__":
    unittest.main()
