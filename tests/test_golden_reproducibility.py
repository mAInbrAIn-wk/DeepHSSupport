"""
Deterministischer Golden-Number-Reproduzierbarkeitstest & Review-#6-Vertragstests (`AP 12.2`–`AP 12.5`).
Läuft vollständig ohne `[dl]`-Extras (`torch`/`tensorflow`/`keras`) im schnellen `core-contracts`-CI-Job.
"""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from deepsupport.causal.iv_encouragement import estimate_iv_models, simulate_iv_potential_worlds
from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.causal_ground_truth_benchmark import (
    _assert_aligned_student_ids,
    _assert_unique_student_ids,
    compute_principal_stratification,
    compute_simulator_ground_truth,
    load_universe_outcomes,
)
from deepsupport.simulation.engine import get_exam_noise
from deepsupport.simulation.export import compute_cohort_sha256, compute_effective_sim_config_sha256
from deepsupport.simulation.sensitivity_grid import (
    materialize_branched_landmark_from_exports,
    simulate_scenario_universes,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Fest eingefrorene DGP-V5.1-Referenzwerte (N = 400, population_seed = 202612)
FROZEN_CONFIG_SHA256 = "0d9b31dc26c8a312d0da4e4d7415b06c5906e6b0b946987e7c70d90cec168b26"
FROZEN_COHORT_SHA256_N400_S202612 = "4bc87bfe1b11f2a15a54d72d0ae0cbb341970daf83c0ea5c69cdf31bf238491d"


class TestGoldenReproducibilityAndContracts(unittest.TestCase):

    def test_dgp_v51_golden_numbers_and_iv_reproducibility(self):
        """
        AP 12.3: Prüft den Simulator (`Welt A`, `Welt B`, `Welt B_t2` und `Encouragement-IV`)
        gegen fest eingefrorene DGP-V5.1-Referenzzahlen inkl. SHA-256-Fingerabdrücken.
        """
        cfg_sha = compute_effective_sim_config_sha256(CONFIG)
        self.assertEqual(
            cfg_sha,
            FROZEN_CONFIG_SHA256,
            "DGP V5.1 config_sha256 hat sich verändert — Abwärtskompatibilität zu *_v51-Caches verletzt!",
        )

        with tempfile.TemporaryDirectory() as tmp_str:
            tmp_dir = Path(tmp_str)
            simulate_scenario_universes(
                scenario_id="S01_baseline",
                out_base=tmp_dir,
                universe_keys=("A", "B", "B_t2"),
                n_students=400,
                population_seed=202612,
                aggregate=False,
                save_csv=True,
                max_workers=1,
            )
            scen_dir = tmp_dir / "S01_baseline"
            cohort_sha = compute_cohort_sha256(scen_dir / "universe_A")
            self.assertEqual(cohort_sha, FROZEN_COHORT_SHA256_N400_S202612)

            universes = load_universe_outcomes(scen_dir)
            gt = compute_simulator_ground_truth(scen_dir, universes)

        ts_a = gt["three_state_breakdown"]["A"]
        ts_b = gt["three_state_breakdown"]["B"]
        ts_bt2 = gt["three_state_breakdown"]["B_t2"]
        self.assertEqual(
            (ts_a["abschluss"]["n"], ts_a["beobachteter_abbruch"]["n"], ts_a["aktiv_am_horizont"]["n"]),
            (293, 107, 0),
        )
        self.assertEqual(
            (ts_b["abschluss"]["n"], ts_b["beobachteter_abbruch"]["n"], ts_b["aktiv_am_horizont"]["n"]),
            (256, 144, 0),
        )
        self.assertEqual(
            (ts_bt2["abschluss"]["n"], ts_bt2["beobachteter_abbruch"]["n"], ts_bt2["aktiv_am_horizont"]["n"]),
            (280, 120, 0),
        )

        self.assertAlmostEqual(gt["knockout_arr_pp"]["total_A_vs_B"], 9.25, places=6)
        self.assertAlmostEqual(
            gt["knockout_irr_person_sem"]["total_A_vs_B"],
            0.7147512943786983,
            places=8,
        )
        self.assertAlmostEqual(
            gt["knockout_hr_macro"]["total_A_vs_B"],
            gt["knockout_irr_person_sem"]["total_A_vs_B"],
            places=12,
        )

        strata = gt["principal_stratification_A_vs_B"]["strata"]
        self.assertEqual(strata["always_graduates"]["n"], 256)
        self.assertEqual(strata["rescued_compliers"]["n"], 37)
        self.assertEqual(strata["always_dropouts"]["n"], 107)
        self.assertEqual(strata["harmed_defiers"]["n"], 0)

        df_obs_iv, gt_iv = simulate_iv_potential_worlds(
            n_students=400,
            population_seed=202612,
            uptake_boost_pp=0.25,
            p_assign=0.50,
        )
        est_iv = estimate_iv_models(df_obs_iv, n_boot_2sri=0)
        self.assertAlmostEqual(gt_iv["true_treatment_late_pp"], -5.8252, places=4)
        self.assertAlmostEqual(gt_iv["strata_shares_pct"]["compliers"], 25.75, places=4)
        self.assertAlmostEqual(est_iv["wald_iv"]["effect_pp"], -8.9866, places=4)
        self.assertAlmostEqual(est_iv["twosls_adjusted"]["effect_pp"], -14.4031, places=4)

    def test_strict_student_id_uniqueness_and_alignment_assertions(self):
        """
        AP 12.4: Doppelte oder nicht deckungsgleiche `studierenden_id`-Mengen dürfen nicht still
        dedupliziert oder per Inner-Join verschluckt werden, sondern müssen `ValueError` auslösen.
        """
        df_dup = pd.DataFrame({
            "studierenden_id": ["STU001", "STU001", "STU002"],
            "dropout": [0, 1, 0],
            "studiendauer_semester": [6, 4, 7],
        })
        df_ok = pd.DataFrame({
            "studierenden_id": ["STU001", "STU002", "STU003"],
            "dropout": [0, 1, 0],
            "studiendauer_semester": [6, 5, 7],
        })
        df_mismatch = pd.DataFrame({
            "studierenden_id": ["STU001", "STU002", "STU999"],
            "dropout": [0, 1, 1],
            "studiendauer_semester": [6, 5, 3],
        })

        with self.assertRaises(ValueError):
            _assert_unique_student_ids(df_dup, "unit_test_dup")

        with self.assertRaises(ValueError):
            _assert_aligned_student_ids(df_ok, df_mismatch, "Welt A", "Welt B")

        with self.assertRaises(ValueError):
            compute_principal_stratification(df_ok, df_mismatch)

        with self.assertRaises(ValueError):
            compute_principal_stratification(df_dup, df_ok)

        # Prüfe ebenso load_universe_outcomes und materialize_branched_landmark_from_exports auf CSV-Ebene
        with tempfile.TemporaryDirectory() as tmp_str:
            tmp_dir = Path(tmp_str)
            simulate_scenario_universes(
                scenario_id="S01_baseline",
                out_base=tmp_dir,
                universe_keys=("A", "B_t2"),
                n_students=40,
                population_seed=1234,
                aggregate=False,
                save_csv=True,
                max_workers=1,
            )
            scen_dir = tmp_dir / "S01_baseline"
            ab_bt2_p = scen_dir / "universe_B_t2" / "abschluesse.csv"
            df_bt2 = pd.read_csv(ab_bt2_p)
            # Injiziere Duplikat bei konstanter Zeilenanzahl (überschreibe Zeile 1 mit ID von Zeile 0)
            df_bt2_corrupt = df_bt2.copy()
            df_bt2_corrupt.loc[1, "studierenden_id"] = df_bt2_corrupt.loc[0, "studierenden_id"]
            df_bt2_corrupt.to_csv(ab_bt2_p, index=False)

            with self.assertRaises(ValueError):
                load_universe_outcomes(scen_dir)
            with self.assertRaises(ValueError):
                materialize_branched_landmark_from_exports(scen_dir, t0=2)

    def test_dml_modules_use_nonlinear_nuisance_and_sober_docstrings(self):
        """
        AP 12.2: Prüft per Quellcode-Vertrag (ohne `[dl]`-Importzwang), dass `dml_orthogonal.py` und
        `dml_transformer.py` nichtlineare `HistGradientBoostingRegressor`-Nuisance-Modelle nutzen
        und keine überzogenen Versprechen wie 'vollständige Elimination' oder 'vollständige Beseitigung' enthalten.
        """
        dml_files = [
            PROJECT_ROOT / "src" / "deepsupport" / "models" / "dml_orthogonal.py",
            PROJECT_ROOT / "src" / "deepsupport" / "models" / "dml_transformer.py",
            PROJECT_ROOT / "src" / "deepsupport" / "causal" / "torch_dml.py",
            PROJECT_ROOT / "src" / "deepsupport" / "causal" / "torch_msm.py",
        ]
        banned_phrases = ("vollständige Elimination", "vollständige Beseitigung", "eliminiert Confounding vollständig")
        for fp in dml_files:
            src = fp.read_text(encoding="utf-8")
            for phrase in banned_phrases:
                self.assertNotIn(phrase, src, f"Überzogene Kausal-Formulierung {phrase!r} in {fp.name} gefunden!")

        src_orth = (PROJECT_ROOT / "src" / "deepsupport" / "models" / "dml_orthogonal.py").read_text(encoding="utf-8")
        self.assertIn("HistGradientBoostingRegressor", src_orth)
        self.assertIn("neyman_orthogonal_r_learner", src_orth)
        self.assertIn("stage2b_plug_in_hazard_is_neyman_orthogonal", src_orth)

    def test_splitmix64_exam_noise_backward_compatibility_and_distribution(self):
        """
        AP 12.5:
        1. Default `exam_noise_mode='crc32_v51'` bleibt bit-identisch zu DGP V5.1 und verändert
           `compute_effective_sim_config_sha256(CONFIG)` nicht.
        2. `exam_noise_mode='splitmix64'` liefert deterministisches N(0, sigma^2)-Rauschen ohne
           32-Bit-Seed-Trunkierung (unterscheidet Seeds, die sich nur in den oberen 32 Bits unterscheiden).
        """
        cfg_default = dict(CONFIG)
        cfg_explicit_crc = {**CONFIG, "exam_noise_mode": "crc32_v51"}
        cfg_sm64 = {**CONFIG, "exam_noise_mode": "splitmix64"}

        self.assertEqual(
            compute_effective_sim_config_sha256(cfg_default),
            FROZEN_CONFIG_SHA256,
        )
        self.assertEqual(
            compute_effective_sim_config_sha256(cfg_explicit_crc),
            FROZEN_CONFIG_SHA256,
        )
        self.assertNotEqual(
            compute_effective_sim_config_sha256(cfg_sm64),
            FROZEN_CONFIG_SHA256,
        )

        # Bit-Identität zwischen implizitem Default und explizitem crc32_v51
        for sid in (1, 42, 999999):
            n_def = get_exam_noise(sid, "MOD0007", 2, cfg=cfg_default)
            n_crc = get_exam_noise(sid, "MOD0007", 2, cfg=cfg_explicit_crc)
            self.assertEqual(n_def, n_crc)

        # 64-Bit-Sensitivität: Seeds, die sich nur im oberen 32-Bit-Wort unterscheiden, dürfen im
        # splitmix64-Modus NICHT kollidieren (anders als unter `& 0xFFFFFFFF`).
        low_seed = 123456789
        high_seed = low_seed | (0x13579BDF << 32)
        val_low = get_exam_noise(low_seed, "MOD0012", 1, cfg=cfg_sm64)
        val_high = get_exam_noise(high_seed, "MOD0012", 1, cfg=cfg_sm64)
        self.assertNotEqual(val_low, val_high)
        # Determinismus bei wiederholtem Aufruf (Welt-Synchronisation)
        self.assertEqual(val_high, get_exam_noise(high_seed, "MOD0012", 1, cfg=cfg_sm64))

        # Empirische Verteilungsprüfung N(0, sigma^2) über 20.000 Ziehungen
        sigma = float(cfg_sm64["gewicht_rauschen"])
        draws = np.array(
            [get_exam_noise(10000 + i, f"MOD{(i % 40) + 1:04d}", (i % 3) + 1, cfg=cfg_sm64) for i in range(20000)],
            dtype=np.float64,
        )
        self.assertAlmostEqual(float(np.mean(draws)), 0.0, delta=0.006)
        self.assertAlmostEqual(float(np.std(draws, ddof=1)), sigma, delta=0.006)
        self.assertEqual(len(np.unique(draws)), len(draws))


if __name__ == "__main__":
    unittest.main()
