"""
Vertrags- & Regressionstests für AP 9 (Drittes externes Code- & Methoden-Review, V5.4):
  1. SHA-256-Cache-Validierung für `branched_landmark_t2.csv`: Gleicher Ordner, gleiche IDs,
     gleiche Größe `N`, anderer `population_seed` -> kein stiller Cache-Treffer, sondern Neuaufbau.
  2. Strikte Metadaten-Prüfung: Korrupte oder fehlende `generation_metadata.json` löst Fehler aus
     statt still auf Default-`CONFIG` zurückzufallen.
  3. Handlösbare Mini-Kohorte (`n = 5, k = 2`, inkl. einer geschädigten Person `g_i = -1`):
     Vollständige Aufzählung aller `C(5, 2) = 10` Lotterien bestätigt exakten analytischen
     Lotterie-Erwartungswert, Lotterie-SD, `full_access_vs_no_access_arr_pp < omniscient_outcome_bound`
     sowie `lift_vs_random`.
  4. Token-genauer `@prov-const`-Scope in `provenance_auditor.py`: Markiert nur das unmittelbar
     davorstehende Token und lässt unbelegte Zahlen in Nachbarzellen derselben Zeile nicht durch.
  5. Dynamische Selbstbeschreibung in `run_quickstart_demo.py` (`demo_note`, Manifest & Pfade).
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from deepsupport.evaluation.causal_ground_truth_benchmark import _evaluate_policy_strategies_on_test
from deepsupport.evaluation.provenance_auditor import audit_markdown_file
from deepsupport.evaluation.table_renderer import prov_val
from deepsupport.runners.run_quickstart_demo import run_demo
from deepsupport.simulation.export import compute_cohort_sha256
from deepsupport.simulation.sensitivity_grid import (
    get_or_create_validated_branched_landmark,
    simulate_branched_landmark_universes,
    simulate_scenario_universes,
)


class TestReview3Contracts(unittest.TestCase):

    def test_stale_branch_cache_invalidated_on_same_dir_same_ids_different_seed(self):
        """Gleicher Ordner, gleiche IDs STU00001..STU00080, gleiche Größe, anderer Seed -> Cache-Miss!"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scen_id = "S01_cache_test"
            scen_dir = root / scen_id

            # Lauf 1: Seed 101 -> erzeugt universe_A, universe_B und validierten Branch-Cache
            simulate_scenario_universes(
                scenario_id=scen_id,
                out_base=root,
                universe_keys=("A", "B"),
                n_students=80,
                population_seed=101,
                aggregate=False,
                save_csv=True,
            )
            df_b1 = get_or_create_validated_branched_landmark(scen_dir, t0=2, population_seed=101)
            meta1 = json.loads((scen_dir / "branched_landmark_t2.meta.json").read_text(encoding="utf-8"))
            sha_101 = compute_cohort_sha256(scen_dir / "universe_A")
            self.assertEqual(meta1["cohort_sha256"], sha_101)
            self.assertEqual(meta1["population_seed"], 101)

            # Lauf 2 im SELBEN Ordner mit identischen IDs (N=80), aber Seed 202 — alter Cache liegt noch auf Platte!
            simulate_scenario_universes(
                scenario_id=scen_id,
                out_base=root,
                universe_keys=("A", "B"),
                n_students=80,
                population_seed=202,
                aggregate=False,
                save_csv=True,
            )
            sha_202 = compute_cohort_sha256(scen_dir / "universe_A")
            self.assertNotEqual(sha_101, sha_202)
            # IDs sind identisch (STU00001..STU00080), ein unvalidierter Join wäre also still erfolgreich gewesen!
            df_b2 = get_or_create_validated_branched_landmark(scen_dir, t0=2, population_seed=202)
            meta2 = json.loads((scen_dir / "branched_landmark_t2.meta.json").read_text(encoding="utf-8"))
            self.assertEqual(meta2["cohort_sha256"], sha_202)
            self.assertEqual(meta2["population_seed"], 202)

            # Gegenprobe gegen frische Referenzsimulation mit Seed 202
            cfg_202 = json.loads((scen_dir / "universe_A" / "generation_metadata.json").read_text(encoding="utf-8"))["config"]
            df_ref_202 = simulate_branched_landmark_universes(t0=2, cfg_override=cfg_202, population_seed=202, save_csv=False)
            self.assertTrue(np.array_equal(df_b2["y_drop_A_branch"].values, df_ref_202["y_drop_A_branch"].values))
            self.assertTrue(np.array_equal(df_b2["y_drop_B_branch"].values, df_ref_202["y_drop_B_branch"].values))
            self.assertFalse(
                np.array_equal(df_b1["dur_A_branch"].values, df_b2["dur_A_branch"].values)
                and np.array_equal(df_b1["dur_B_branch"].values, df_b2["dur_B_branch"].values)
            )

    def test_corrupt_or_missing_generation_metadata_raises_explicitly(self):
        """Unlesbare oder fehlende generation_metadata.json darf nie still auf Default-CONFIG fallen."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scen_id = "S01_meta_err"
            scen_dir = root / scen_id
            simulate_scenario_universes(
                scenario_id=scen_id,
                out_base=root,
                universe_keys=("A",),
                n_students=40,
                population_seed=303,
                aggregate=False,
                save_csv=True,
            )
            meta_p = scen_dir / "universe_A" / "generation_metadata.json"
            meta_p.write_text("{corrupt_json_without_closing_brace", encoding="utf-8")
            with self.assertRaises(ValueError):
                get_or_create_validated_branched_landmark(scen_dir, t0=2, population_seed=303)

            meta_p.unlink()
            with self.assertRaises(FileNotFoundError):
                get_or_create_validated_branched_landmark(scen_dir, t0=2, population_seed=303)

    def test_exact_hypergeometric_lottery_and_harmed_student_mini_cohort(self):
        """
        Handlösbare Mini-Kohorte (n = 5, Budget 40 % -> k = 2):
          Person 0: y_no=1, y_full=0 -> g_0 = +1 (gerettet)
          Person 1: y_no=1, y_full=0 -> g_1 = +1 (gerettet)
          Person 2: y_no=1, y_full=1 -> g_2 =  0 (Always-Dropout)
          Person 3: y_no=0, y_full=0 -> g_3 =  0 (Always-Graduate)
          Person 4: y_no=0, y_full=1 -> g_4 = -1 (geschädigt durch Überlast!)
        """
        y_no = np.array([1.0, 1.0, 1.0, 0.0, 0.0])
        y_full = np.array([0.0, 0.0, 1.0, 0.0, 1.0])
        g = y_no - y_full  # [+1, +1, 0, 0, -1]

        # Exakte Aufzählung aller C(5, 2) = 10 möglichen Lotterien der Größe k = 2
        all_lotteries_arr_pp = []
        for chosen in itertools.combinations(range(5), 2):
            m = np.zeros(5, dtype=bool)
            m[list(chosen)] = True
            y_lot = np.where(m, y_full, y_no)
            all_lotteries_arr_pp.append((np.mean(y_no) - np.mean(y_lot)) * 100.0)

        exact_mean_arr_pp = float(np.mean(all_lotteries_arr_pp))  # 8.0 pp
        exact_pop_sd_arr_pp = float(np.std(all_lotteries_arr_pp, ddof=0))

        res = _evaluate_policy_strategies_on_test(
            y_full_te=y_full,
            y_no_te=y_no,
            strategy_scores={"perfect_ranker": np.array([5.0, 4.0, 3.0, 2.0, 1.0])},
            budgets=(0.40,),
            n_boot=200,
            seed=42,
        )
        # Vollzugang: (0.60 - 0.40) * 100 = +20.0 pp; Theoretisches Maximum (nur g_i > 0): (2 / 5) * 100 = +40.0 pp!
        self.assertAlmostEqual(res["full_access_vs_no_access_arr_pp"], 20.0, places=4)
        self.assertAlmostEqual(res["theoretical_max_positive_arr_pp"], 40.0, places=4)

        b40 = res["policies_by_budget"]["budget_40pct"]
        self.assertAlmostEqual(b40["random_lottery"]["cohort_arr_pp"], exact_mean_arr_pp, places=4)
        self.assertAlmostEqual(b40["random_lottery"]["lottery_realization_sd_arr_pp"], exact_pop_sd_arr_pp, places=3)

        # Optimale Auswahl lässt Geschädigten (g_4 = -1) weg und übertrifft den 100%-Vollzugang (+40 pp > +20 pp)!
        self.assertAlmostEqual(b40["omniscient_outcome_bound"]["cohort_arr_pp"], 40.0, places=4)
        self.assertGreater(b40["omniscient_outcome_bound"]["cohort_arr_pp"], res["full_access_vs_no_access_arr_pp"])
        self.assertAlmostEqual(b40["omniscient_outcome_bound"]["lift_vs_random"], 5.0, places=4)

    def test_prov_const_token_scope_flags_untagged_neighbor_cells(self):
        """Ein @prov-const in Spalte 1 darf niemals unbelegte Zahlen in Spalte 3 derselben Zeile maskieren."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            j_p = root / "outputs" / "m.json"
            j_p.parent.mkdir(parents=True, exist_ok=True)
            j_p.write_text(json.dumps({"dr": 12.94}), encoding="utf-8")

            tagged_dr = prov_val(j_p, "dr", decimals=2, project_root=root)
            md_p = root / "table_scope.md"
            md_p.write_text(
                "# Token-Scope-Test\n\n"
                "| Budget | Geprüft | Ungeprüft Dezimal | Ungeprüft Integer |\n"
                "| :--- | ---: | ---: | ---: |\n"
                f"| 10 %<!-- @prov-const: budget --> | {tagged_dr} | 0,7654 | 7721 |\n",
                encoding="utf-8",
            )
            findings = audit_markdown_file(md_p, project_root=root)
            flagged = {f.text_value_raw for f in findings if f.finding_type == "MISSING_PROVENANCE"}
            self.assertIn("0,7654", flagged)
            self.assertIn("7721", flagged)

    def test_quickstart_demo_note_and_manifest_reflect_custom_arguments(self):
        """Abweichende --n_students und --seed müssen konsistent in demo_note, Summary und Manifest stehen."""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "qs_out"
            payload = run_demo(n_students=120, pop_seed=77777, out_dir=out_dir, epochs_gru=1)
            self.assertEqual(payload["n_students"], 120)
            self.assertEqual(payload["population_seed"], 77777)
            self.assertIn("N=120", payload["demo_note"])
            self.assertIn("Seed=77777", payload["demo_note"])
            self.assertNotIn("C:\\", payload["scenario_dir"])
            self.assertTrue((out_dir / "quickstart_summary.json").exists())

            manifest = json.loads((out_dir / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["n_students"], 120)
            self.assertEqual(manifest["population_seed"], 77777)
            self.assertIsNotNone(manifest["config_sha256"])


if __name__ == "__main__":
    unittest.main()
