window.__DEEPSUPPORT_REGISTRY__ = {
  "schema_version": "1.0",
  "package_version": "5.16.0",
  "dgp_version": "5.1",
  "single_source_of_truth_note": "Jeder Zahlenwert in `entries` wurde maschinell über `resolve_json_keypath` aus dem angegebenen `artifact_path` erzeugt. Alle neuen Grafiken (`AP 21.5`) und der geführte Ergebnisexplorer (`AP 21.7`) lesen ausschließlich aus dieser Datei.",
  "explicit_legacy_strata_mapping": {
    "immune": {
      "source_prefix": "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_graduates",
      "reason": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_graduates -> kanonisch outcome_response_types.immune"
    },
    "helped": {
      "source_prefix": "simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers",
      "reason": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.rescued_compliers -> kanonisch outcome_response_types.helped"
    },
    "doomed": {
      "source_prefix": "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts",
      "reason": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_dropouts -> kanonisch outcome_response_types.doomed"
    },
    "hurt": {
      "source_prefix": "simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers",
      "reason": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.harmed_defiers -> kanonisch outcome_response_types.hurt"
    }
  },
  "n_entries": 140,
  "entries": [
    {
      "id": "sim_world_A_noncomp_pct",
      "question": "Q0_simulator_design",
      "label": "Welt A (freiwilliges Angebot ab Sem. 1): Nicht-Abschluss bis Sem. 16",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt A (freiwilliges Angebot ab Sem. 1)",
      "comparison": "Parallelwelt auf identischen Studierenden",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.noncompletion_rates_h16.A",
      "scale": 100.0,
      "value": 27.83,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kein empirischer Hochschulwert, sondern eine Quote der simulierten DGP-V5.1-Welt; schließt am Horizont noch Aktive ein.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_world_B_noncomp_pct",
      "question": "Q0_simulator_design",
      "label": "Welt B (kein Angebot ab Sem. 1): Nicht-Abschluss bis Sem. 16",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt B (kein Angebot ab Sem. 1)",
      "comparison": "Parallelwelt auf identischen Studierenden",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.noncompletion_rates_h16.B",
      "scale": 100.0,
      "value": 35.62,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kein empirischer Hochschulwert, sondern eine Quote der simulierten DGP-V5.1-Welt; schließt am Horizont noch Aktive ein.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_world_B_t2_noncomp_pct",
      "question": "Q0_simulator_design",
      "label": "Welt B_t2 (ab Sem. 3 ausgeschaltet): Nicht-Abschluss bis Sem. 16",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 2 (Verzweigung Ende Sem. 2)",
      "intervention": "Welt B_t2 (ab Sem. 3 ausgeschaltet)",
      "comparison": "Parallelwelt auf identischen Studierenden",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.noncompletion_rates_h16.B_t2",
      "scale": 100.0,
      "value": 31.71,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kein empirischer Hochschulwert, sondern eine Quote der simulierten DGP-V5.1-Welt; schließt am Horizont noch Aktive ein.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_world_I_noncomp_pct",
      "question": "Q0_simulator_design",
      "label": "Welt I (Zufallsvergabe gleicher Angebotsraten): Nicht-Abschluss bis Sem. 16",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt I (Zufallsvergabe gleicher Angebotsraten)",
      "comparison": "Parallelwelt auf identischen Studierenden",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.noncompletion_rates_h16.I",
      "scale": 100.0,
      "value": 30.12,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kein empirischer Hochschulwert, sondern eine Quote der simulierten DGP-V5.1-Welt; schließt am Horizont noch Aktive ein.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_world_A_grad_n",
      "question": "Q0_simulator_design",
      "label": "Welt A: Abschlüsse bis Sem. 16 (n)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt A",
      "comparison": "3-Zustands-Endpunktzählung",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.three_state_breakdown.A.abschluss.n",
      "scale": 1.0,
      "value": 36083,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Zählung gilt für den synthetischen Horizont von 16 Semestern.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_world_B_grad_n",
      "question": "Q0_simulator_design",
      "label": "Welt B: Abschlüsse bis Sem. 16 (n)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt B",
      "comparison": "3-Zustands-Endpunktzählung",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.three_state_breakdown.B.abschluss.n",
      "scale": 1.0,
      "value": 32191,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Zählung gilt für den synthetischen Horizont von 16 Semestern.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_world_B_t2_grad_n",
      "question": "Q0_simulator_design",
      "label": "Welt B_t2: Abschlüsse bis Sem. 16 (n)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt B_t2",
      "comparison": "3-Zustands-Endpunktzählung",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.three_state_breakdown.B_t2.abschluss.n",
      "scale": 1.0,
      "value": 34144,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Zählung gilt für den synthetischen Horizont von 16 Semestern.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_total_arr_noncomp_pp",
      "question": "Q2_causal_effect",
      "label": "Gesamt-Nettoeffekt Welt A vs. Welt B (Nicht-Abschluss H16)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang ab Sem. 1 (Welt A)",
      "comparison": "Kein Angebot ab Sem. 1 (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "pp",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.knockout_arr_pp.total_A_vs_B",
      "scale": 1.0,
      "value": 7.784,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Beschreibt das freiwillige 16-Semester-Angebotsregime im Simulator — kein realer Programmnachweis und nicht gleich dem Effekt einer einzelnen Teilnahme.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_total_arr_obs_dropout_pp",
      "question": "Q2_causal_effect",
      "label": "Sensitivität: Effekt Welt A vs. Welt B auf beobachteten Abbruch",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang ab Sem. 1 (Welt A)",
      "comparison": "Kein Angebot ab Sem. 1 (Welt B)",
      "endpoint": "y_observed_dropout",
      "unit": "pp",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.observed_dropout_sensitivity.knockout_arr_pp.total_A_vs_B",
      "scale": 1.0,
      "value": 7.666,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Zählt am Horizont Semester 16 noch eingeschriebene Studierende nicht als Abbruch; daher leicht kleiner als Nicht-Abschluss H16.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_total_rr_A_vs_B",
      "question": "Q2_causal_effect",
      "label": "Gesamt-Risikoverhältnis Welt A / Welt B (16 Sem.)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "RR",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.knockout_rr.total_A_vs_B",
      "scale": 1.0,
      "value": 0.7815,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "16-Semester-Regime-RR; darf nicht direkt auf derselben Skala mit 1-Semester-DML- oder Cox-Schätzern verglichen werden.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_t2_eligible_n",
      "question": "Q3_allocation",
      "label": "Nach Semester 2 aktive Testkohorte (t0 = 2)",
      "population": "Nach Semester 2 aktiv eingeschriebene Studierende (Test-Split)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Fortführung ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "policy_targeting_showcase.t2_branched_landmark.n_test_students",
      "scale": 1.0,
      "value": 6929,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Frühabbrecher der Semester 1–2 sind für eine Entscheidung nach Semester 2 nicht mehr erreichbar.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_t2_full_access_arr_pp",
      "question": "Q3_allocation",
      "label": "Nettoeffekt Fortführung ab Sem. 3 (100 %-Zugang Welt A vs. B_t2)",
      "population": "Nach Semester 2 aktive Testkohorte (T_i > 2, N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Fortführung freiwilligen Zugangs ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 bei identischer Vorgeschichte (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "pp",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "policy_targeting_showcase.t2_branched_landmark.full_access_vs_no_access_arr_pp",
      "scale": 1.0,
      "value": 4.26,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kleiner als der Effekt ab Studienbeginn (+7,78 pp), weil Semester 1–2 in beiden Welten identisch waren.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_ort_immune_n",
      "question": "Q2_causal_effect",
      "label": "Immer Abschluss (Immune: B=0, A=0)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_graduates.n",
      "scale": 1.0,
      "value": 32143,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Die vier Innenzellen sind nur dank synchronisierter Parallelwelten sichtbar — aus realen Randquoten lassen sie sich nicht eindeutig rekonstruieren.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_graduates -> kanonisch outcome_response_types.immune"
    },
    {
      "id": "sim_ort_helped_n",
      "question": "Q2_causal_effect",
      "label": "Durch Angebot gerettet (Helped: B=1, A=0)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n",
      "scale": 1.0,
      "value": 3940,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Die vier Innenzellen sind nur dank synchronisierter Parallelwelten sichtbar — aus realen Randquoten lassen sie sich nicht eindeutig rekonstruieren.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.rescued_compliers -> kanonisch outcome_response_types.helped"
    },
    {
      "id": "sim_ort_doomed_n",
      "question": "Q2_causal_effect",
      "label": "In beiden Welten kein Abschluss (Doomed: B=1, A=1)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n",
      "scale": 1.0,
      "value": 13869,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Die vier Innenzellen sind nur dank synchronisierter Parallelwelten sichtbar — aus realen Randquoten lassen sie sich nicht eindeutig rekonstruieren.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_dropouts -> kanonisch outcome_response_types.doomed"
    },
    {
      "id": "sim_ort_hurt_n",
      "question": "Q2_causal_effect",
      "label": "Durch Zeitbelastung geschädigt (Hurt: B=0, A=1)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n",
      "scale": 1.0,
      "value": 48,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Die vier Innenzellen sind nur dank synchronisierter Parallelwelten sichtbar — aus realen Randquoten lassen sie sich nicht eindeutig rekonstruieren.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.harmed_defiers -> kanonisch outcome_response_types.hurt"
    },
    {
      "id": "sim_paradox_unstrat_diff_sem",
      "question": "Q2_causal_effect",
      "label": "Unstratifizierte Verweildauer-Differenz aller Nicht-Abschließenden (A − B)",
      "population": "Alle Nicht-Abschließenden in Welt A vs. Welt B (unterschiedliche Personen!)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt A",
      "comparison": "Welt B",
      "endpoint": "y_noncompletion_h16",
      "unit": "Semester",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B",
      "scale": 1.0,
      "value": -0.39,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Bedeutet NICHT, dass Förderung Abbrüche verkürzt: Der Nenner ändert sich, weil 3.940 spät gefährdete Personen in den Abschluss wechseln.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_paradox_doomed_delta_sem",
      "question": "Q2_causal_effect",
      "label": "Individuelle Verweildauer-Differenz bei identischen Doomed-Personen (A − B)",
      "population": "Identische 13.869 Personen ohne Abschluss in beiden Welten (Doomed)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt A",
      "comparison": "Welt B",
      "endpoint": "y_noncompletion_h16",
      "unit": "Semester",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B",
      "scale": 1.0,
      "value": 0.234,
      "ci_low": 0.217,
      "ci_high": 0.251,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Für nicht gerettete Personen verlängert Förderung im Simulator die Verweildauer — das Gegenteil der unstratifizierten Durchschnitts-Differenz.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_dropouts -> kanonisch outcome_response_types.doomed"
    },
    {
      "id": "uci_nc_2var_roc_auc",
      "question": "Q1_risk",
      "label": "UCI Realdaten: 2-Variablen-Regel (ROC-AUC, Nicht-Abschluss)",
      "population": "UCI-Hochschulstudierende (Realinho et al., 2022, N = 4.424)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention (reine Beobachtungsprognose)",
      "comparison": "5-Fold Stratified CV am Semester-2-Landmark",
      "endpoint": "uci_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_sd",
      "n_seeds": 5,
      "artifact_path": "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json",
      "json_keypath": "binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.roc_auc",
      "scale": 1.0,
      "value": 0.8943,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Hohe Diskrimination sagt weder Kalibrierung noch Fördernutzen voraus; der UCI-Datensatz enthält keine Fördermaßnahmen.",
      "legacy_alias_translation": null
    },
    {
      "id": "uci_nc_2var_bss",
      "question": "Q1_risk",
      "label": "UCI Realdaten: 2-Variablen-Regel (BSS, Nicht-Abschluss)",
      "population": "UCI-Hochschulstudierende (N = 4.424)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "Gegen Basisrate π₀ = 50,1 %",
      "endpoint": "uci_y_noncompletion",
      "unit": "BSS",
      "uncertainty_type": "cv_5fold_sd",
      "n_seeds": 5,
      "artifact_path": "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json",
      "json_keypath": "binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.brier_skill_score",
      "scale": 1.0,
      "value": 0.4969,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gute Sortiergüte einer Regel bedeutet noch nicht bestmögliche Wahrscheinlichkeitskalibrierung.",
      "legacy_alias_translation": null
    },
    {
      "id": "uci_nc_xgb_roc_auc",
      "question": "Q1_risk",
      "label": "UCI Realdaten: XGBoost voll (ROC-AUC, Nicht-Abschluss)",
      "population": "UCI-Hochschulstudierende (N = 4.424)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "5-Fold Stratified CV (36 Merkmale)",
      "endpoint": "uci_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_sd",
      "n_seeds": 5,
      "artifact_path": "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json",
      "json_keypath": "binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.roc_auc",
      "scale": 1.0,
      "value": 0.9296,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Validiert die Prognose- und Kalibrierungsstufe auf Realdaten, nicht die kausalen oder Allokationsbefunde des Simulators.",
      "legacy_alias_translation": null
    },
    {
      "id": "uci_nc_xgb_bss",
      "question": "Q1_risk",
      "label": "UCI Realdaten: XGBoost voll (BSS, Nicht-Abschluss)",
      "population": "UCI-Hochschulstudierende (N = 4.424)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "5-Fold Stratified CV gegen Basisrate π₀ = 50,1 %",
      "endpoint": "uci_y_noncompletion",
      "unit": "BSS",
      "uncertainty_type": "cv_5fold_sd",
      "n_seeds": 5,
      "artifact_path": "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json",
      "json_keypath": "binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.brier_skill_score",
      "scale": 1.0,
      "value": 0.5878,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gute Kalibrierung des Risikos beantwortet noch nicht, wem ein Förderangebot am meisten hilft.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_cif_obs_pi0_pct",
      "question": "Q1_risk",
      "label": "Simulator t0=2: Beobachtete Abbruch-Basisrate (τ = 16)",
      "population": "Nach Sem. 2 aktive Testkohorte in Welt A (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Beobachtungswelt A",
      "comparison": "Horizont τ = 16 Semester",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json",
      "json_keypath": "dropout_prevalence_pi0",
      "scale": 100.0,
      "value": 21.88,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gilt nur für Personen, die nach Semester 2 noch eingeschrieben sind.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_cif_naive_mean_pred_pct",
      "question": "Q1_risk",
      "label": "DeepSurv naiv (Abschluss zensiert): Ø vorhergesagtes Risiko",
      "population": "Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "Gegen beobachtete Basisrate 21,88 %",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json",
      "json_keypath": "naive_net_risk_calibration.mean_predicted_risk",
      "scale": 100.0,
      "value": 29.02,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Überschätzt das Risiko um +7,14 pp trotz fast unveränderter ROC-AUC (0,875), weil Absolventen als zensiert behandelt werden.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_cif_corrected_mean_pred_pct",
      "question": "Q1_risk",
      "label": "DeepSurv Competing-Risk (Aalen-Johansen CIF): Ø vorhergesagtes Risiko",
      "population": "Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "Gegen beobachtete Basisrate 21,88 %",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json",
      "json_keypath": "cif_calibration.mean_predicted_risk",
      "scale": 100.0,
      "value": 20.15,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Korrigiert die Kalibrierung (BSS 0,357 -> 0,404), macht aus einem Risikomodell aber kein Uplift-Modell.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_xgb_std_roc_auc",
      "question": "Q1_risk",
      "label": "Simulator Landmark XGBoost (mit Einzelnoten, ROC-AUC)",
      "population": "Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "standard vs. gradeblind",
      "endpoint": "y_noncompletion_h16",
      "unit": "ROC-AUC",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/landmark_xgboost_standard_flat_metrics.json",
      "json_keypath": "roc_auc",
      "scale": 1.0,
      "value": 0.8787,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Hohe Risiko-AUC verhindert bei engem Platzbudget nicht die Lost-Causes-Falle.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_xgb_gradeblind_roc_auc",
      "question": "Q1_risk",
      "label": "Simulator Landmark XGBoost (ohne Einzelnoten, ROC-AUC)",
      "population": "Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "gradeblind vs. standard",
      "endpoint": "y_noncompletion_h16",
      "unit": "ROC-AUC",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/landmark_xgboost_gradeblind_flat_metrics.json",
      "json_keypath": "roc_auc",
      "scale": 1.0,
      "value": 0.8772,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Bei der binären Abbruchprognose bleibt CP-/Fehlversuchssignal stark; bei der Noten-Regression (R²) gewinnen Sequenzmodelle ohne Noten deutlicher.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_gradeblind_gpa_xgb_r2",
      "question": "Q1_risk",
      "label": "Ohne Einzelnoten (gradeblind): Abschlussnoten-R² XGBoost (R = 20)",
      "population": "R = 20 unabhängige DGP-V5.1-Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "XGBoost vs. PyTorch Exam Transformer",
      "endpoint": "final_gpa_r2",
      "unit": "R²",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 20,
      "artifact_path": "outputs/overnight_v51_extensions/stage2_multiseed_dl_and_policy/stage2_multiseed_summary.json",
      "json_keypath": "predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.xgboost_r2.mean",
      "scale": 1.0,
      "value": 0.717,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gilt speziell für fehlende Einzelnoten (gradeblind); mit Noten liegen Bäume und Sequenzmodelle nah beieinander.",
      "legacy_alias_translation": null
    },
    {
      "id": "sim_gradeblind_gpa_transformer_r2",
      "question": "Q1_risk",
      "label": "Ohne Einzelnoten (gradeblind): Abschlussnoten-R² Exam Transformer (R = 20)",
      "population": "R = 20 unabhängige DGP-V5.1-Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "PyTorch Exam Transformer vs. XGBoost",
      "endpoint": "final_gpa_r2",
      "unit": "R²",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 20,
      "artifact_path": "outputs/overnight_v51_extensions/stage2_multiseed_dl_and_policy/stage2_multiseed_summary.json",
      "json_keypath": "predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.exam_transformer_r2.mean",
      "scale": 1.0,
      "value": 0.7503,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Sequenzvorteil zeigt sich beim Herausrechnen verrauschter Versuchsmuster ohne Einzelnoten, nicht als generelle DL-Überlegenheit.",
      "legacy_alias_translation": null
    },
    {
      "id": "iv_2sls_effect_pp",
      "question": "Q2_causal_effect",
      "label": "Encouragement-IV (2SLS auf SUP10, N = 50.000)",
      "population": "Einladungs-Compliers (24,4 % der Kohorte)",
      "decision_time": "t0 = 0 (Zufallseinladung Sem. 1)",
      "intervention": "Zufällige Beratungseinladung Z -> Nutzung A (SUP10)",
      "comparison": "Ohne Einladung (Z = 0) gegen wahren Complier-LATE (-14,20 pp)",
      "endpoint": "y_noncompletion_h16",
      "unit": "pp",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 1,
      "artifact_path": "outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json",
      "json_keypath": "reference_run.estimates.twosls_adjusted.effect_pp",
      "scale": 1.0,
      "value": -16.38,
      "ci_low": -19.1,
      "ci_high": -13.66,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Identifiziert nur den lokalen Effekt auf Compliers und erfordert, dass die Einladung selbst keinen direkten Effekt auf Abbruch hat.",
      "legacy_alias_translation": null
    },
    {
      "id": "iv_true_late_pp",
      "question": "Q2_causal_effect",
      "label": "Wahrer lokaler Teilnahmeeffekt (Complier-LATE, SUP10)",
      "population": "Einladungs-Compliers (N = 50.000)",
      "decision_time": "t0 = 0",
      "intervention": "Teilnahme an psychosozialer Beratung SUP10",
      "comparison": "Kontrafaktisch ohne Teilnahme bei identischer Einladung",
      "endpoint": "y_noncompletion_h16",
      "unit": "pp",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json",
      "json_keypath": "reference_run.ground_truth.true_treatment_late_pp",
      "scale": 1.0,
      "value": -14.2,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gilt für Compliers im Simulator, nicht für Never-Takers oder andere Förderkanäle.",
      "legacy_alias_translation": null
    },
    {
      "id": "iv_2sls_coverage_r100_pct",
      "question": "Q2_causal_effect",
      "label": "95 %-KI-Überdeckung 2SLS über R = 100 Seeds",
      "population": "R = 100 unabhängige Kohorten à N = 20.000",
      "decision_time": "t0 = 0",
      "intervention": "Zufällige Einladung Z -> A",
      "comparison": "Überdeckung des wahren Complier-LATE",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 100,
      "artifact_path": "outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json",
      "json_keypath": "multiseed.estimators.twosls_adjusted.coverage_95_pct",
      "scale": 1.0,
      "value": 98.0,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gilt nur unter gültiger Ausschlussrestriktion; im Verletzungs-Stresstest bricht 2SLS systematisch weg.",
      "legacy_alias_translation": null
    },
    {
      "id": "ev_psych_dml_evalue_pt",
      "question": "Q2_causal_effect",
      "label": "E-Value Psychosozial DML(standard) auf S01",
      "population": "Personen-Semester Welt A (R = 50 Multi-Seed)",
      "decision_time": "Semester t (laufend)",
      "intervention": "Psychosoziale Beratung in Semester t",
      "comparison": "Ohne psychosoziale Beratung in Semester t",
      "endpoint": "semester_hazard",
      "unit": "E-Value",
      "uncertainty_type": "empirical_se",
      "n_seeds": 50,
      "artifact_path": "outputs/evalues_psychosozial_v51/metrics/evalues_psychosozial_summary.json",
      "json_keypath": "psychosozial_diagnostic_verdict.dml_standard_s01_evalue_point",
      "scale": 1.0,
      "value": 1.58,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ein E-Value misst Empfindlichkeit gegen unbeobachtetes Confounding, beweist aber keine kausale Unverzerrtheit.",
      "legacy_alias_translation": null
    },
    {
      "id": "ev_psych_true_bounding_factor",
      "question": "Q2_causal_effect",
      "label": "Wahrer Confounder-Bounding-Faktor B (soziale_integration < 0,35 | X_std)",
      "population": "342.523 Personen-Semester in Welt A (N = 50.000)",
      "decision_time": "Semester t (laufend)",
      "intervention": "Latente Krisenschwelle soziale_integration < 0,35",
      "comparison": "Konditional auf allen 18 beobachtbaren standard-Kovariaten",
      "endpoint": "semester_hazard",
      "unit": "Bounding-Faktor B",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/evalues_psychosozial_v51/metrics/evalues_psychosozial_summary.json",
      "json_keypath": "psychosozial_diagnostic_verdict.true_crisis_confounder_bounding_factor",
      "scale": 1.0,
      "value": 1.1424,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Nur im Simulator messbar, da die latente soziale Integration real unbeobachtet bleibt.",
      "legacy_alias_translation": null
    },
    {
      "id": "gformula_std_rr",
      "question": "Q2_causal_effect",
      "label": "Parametrische 16-Sem.-g-Formula (standard, RR Welt A vs. B)",
      "population": "Vollkohorte Welt A (N = 50.000, Cluster-Bootstrap B = 12)",
      "decision_time": "t0 = 0 (16-Semester-Rollout)",
      "intervention": "Geschätztes freiwilliges 16-Semester-Regime",
      "comparison": "do(A_t = 0) für alle t = 1..16 (exakt gleicher Estimand wie Welt A/B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "RR",
      "uncertainty_type": "bootstrap_ci95",
      "n_seeds": 12,
      "artifact_path": "outputs/parametric_gformula_v51/metrics/parametric_gformula_summary.json",
      "json_keypath": "modes.standard.total_regime_A_vs_B.estimated_rr",
      "scale": 1.0,
      "value": 0.9058,
      "ci_low": 0.9044,
      "ci_high": 0.9256,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Unterschätzt trotz identischen Estimands das wahre RR (0,7815) wegen fehlender latenter Zustände und kumulativer Übergangs-Fehlspezifikation.",
      "legacy_alias_translation": null
    },
    {
      "id": "gformula_ora_rr",
      "question": "Q2_causal_effect",
      "label": "Parametrische 16-Sem.-g-Formula (oracle, RR Welt A vs. B)",
      "population": "Vollkohorte Welt A (N = 50.000, Cluster-Bootstrap B = 12)",
      "decision_time": "t0 = 0 (16-Semester-Rollout)",
      "intervention": "Geschätztes freiwilliges 16-Semester-Regime (mit latenten Zuständen)",
      "comparison": "do(A_t = 0) für alle t = 1..16",
      "endpoint": "y_noncompletion_h16",
      "unit": "RR",
      "uncertainty_type": "bootstrap_ci95",
      "n_seeds": 12,
      "artifact_path": "outputs/parametric_gformula_v51/metrics/parametric_gformula_summary.json",
      "json_keypath": "modes.oracle.total_regime_A_vs_B.estimated_rr",
      "scale": 1.0,
      "value": 0.8735,
      "ci_low": 0.8534,
      "ci_high": 0.8835,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Auch mit Orakel-Zuständen zeigt die Natural-Course-Drift (+7,15 pp), dass kumulative 16-Semester-Übergangsmodelle fehlspezifiziert sind.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_random_lottery",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Zufallslotterie",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.random_lottery.mean",
      "scale": 1.0,
      "value": 2.08,
      "ci_low": 2.02,
      "ci_high": 2.14,
      "q025": 1.73,
      "q975": 2.49,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.admin_rule_2var.mean",
      "scale": 1.0,
      "value": 3.08,
      "ci_low": 2.77,
      "ci_high": 3.38,
      "q025": 1.09,
      "q975": 4.96,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.ml_risk_score.mean",
      "scale": 1.0,
      "value": 2.18,
      "ci_low": 1.96,
      "ci_high": 2.41,
      "q025": 1.07,
      "q975": 3.91,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Beobachtungs-Uplift (T-Learner)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.t_learner_cate.mean",
      "scale": 1.0,
      "value": 7.76,
      "ci_low": 7.27,
      "ci_high": 8.26,
      "q025": 5.02,
      "q975": 11.18,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Beobachtungs-Uplift (DR-AIPW)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.dr_aipw_cate.mean",
      "scale": 1.0,
      "value": 7.3,
      "ci_low": 6.74,
      "ci_high": 7.86,
      "q025": 3.31,
      "q975": 10.73,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: 50/50-Zufallspilot-Score",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.pilot_regime_cate.mean",
      "scale": 1.0,
      "value": 9.23,
      "ci_low": 8.7,
      "ci_high": 9.75,
      "q025": 5.92,
      "q975": 13.01,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_oracle_features_paired_learner",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Orakel-Feature-Lerner (latente Zustände)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.oracle_features_paired_learner.mean",
      "scale": 1.0,
      "value": 11.01,
      "ci_low": 10.54,
      "ci_high": 11.47,
      "q025": 8.62,
      "q975": 14.52,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_exante_conditional_oracle_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Ex-ante-MC-Referenz (nicht real beobachtbar)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean",
      "scale": 1.0,
      "value": 12.17,
      "ci_low": 11.6,
      "ci_high": 12.74,
      "q025": 8.62,
      "q975": 15.75,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_omniscient_outcome_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Ex-post-Voraussicht (theoretisch)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean",
      "scale": 1.0,
      "value": 42.56,
      "ci_low": 41.5,
      "ci_high": 43.62,
      "q025": 35.76,
      "q975": 49.7,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.22,
      "ci_low": 3.6,
      "ci_high": 4.84,
      "q025": 0.08,
      "q975": 7.93,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_delta_t_learner_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: T-Learner minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.69,
      "ci_low": 4.11,
      "ci_high": 5.26,
      "q025": 0.81,
      "q975": 7.84,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 6.15,
      "ci_low": 5.59,
      "ci_high": 6.71,
      "q025": 3.04,
      "q975": 10.59,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b5_delta_ml_risk_minus_admin",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: ML-Risiko minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.mean",
      "scale": -1.0,
      "value": -0.89,
      "ci_low": -1.18,
      "ci_high": -0.61,
      "q025": -2.52,
      "q975": 0.72,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b5_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): Stundenbudget: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 2.79,
      "ci_low": 2.15,
      "ci_high": 3.43,
      "q025": 0.7,
      "q975": 5.42,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b5_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): Stundenbudget: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 3.06,
      "ci_low": 2.56,
      "ci_high": 3.57,
      "q025": 1.62,
      "q975": 5.24,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b5_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.admin_rule_2var.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 1.08,
      "ci_low": 0.81,
      "ci_high": 1.36,
      "q025": 0.0,
      "q975": 1.99,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b5_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.ml_risk_score.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 0.68,
      "ci_low": 0.46,
      "ci_high": 0.91,
      "q025": 0.0,
      "q975": 1.63,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b5_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): T-Learner",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.t_learner_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 4.23,
      "ci_low": 3.7,
      "ci_high": 4.77,
      "q025": 2.33,
      "q975": 6.49,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b5_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): DR-AIPW",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.dr_aipw_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 3.87,
      "ci_low": 3.31,
      "ci_high": 4.44,
      "q025": 1.78,
      "q975": 5.59,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b5_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): 50/50-Pilot",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.pilot_regime_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 4.14,
      "ci_low": 3.68,
      "ci_high": 4.61,
      "q025": 2.52,
      "q975": 5.95,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_random_lottery",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Zufallslotterie",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.random_lottery.mean",
      "scale": 1.0,
      "value": 4.16,
      "ci_low": 4.04,
      "ci_high": 4.28,
      "q025": 3.46,
      "q975": 5.0,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean",
      "scale": 1.0,
      "value": 10.72,
      "ci_low": 10.24,
      "ci_high": 11.21,
      "q025": 7.91,
      "q975": 14.01,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.ml_risk_score.mean",
      "scale": 1.0,
      "value": 10.08,
      "ci_low": 9.6,
      "ci_high": 10.57,
      "q025": 7.17,
      "q975": 13.62,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Beobachtungs-Uplift (T-Learner)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.t_learner_cate.mean",
      "scale": 1.0,
      "value": 13.46,
      "ci_low": 12.77,
      "ci_high": 14.16,
      "q025": 9.38,
      "q975": 18.37,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Beobachtungs-Uplift (DR-AIPW)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean",
      "scale": 1.0,
      "value": 13.56,
      "ci_low": 12.68,
      "ci_high": 14.44,
      "q025": 7.91,
      "q975": 18.37,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: 50/50-Zufallspilot-Score",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.pilot_regime_cate.mean",
      "scale": 1.0,
      "value": 17.51,
      "ci_low": 16.75,
      "ci_high": 18.28,
      "q025": 12.68,
      "q975": 22.9,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_oracle_features_paired_learner",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Orakel-Feature-Lerner (latente Zustände)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.oracle_features_paired_learner.mean",
      "scale": 1.0,
      "value": 19.83,
      "ci_low": 19.1,
      "ci_high": 20.55,
      "q025": 15.87,
      "q975": 25.69,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_exante_conditional_oracle_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Ex-ante-MC-Referenz (nicht real beobachtbar)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean",
      "scale": 1.0,
      "value": 20.6,
      "ci_low": 19.86,
      "ci_high": 21.33,
      "q025": 15.62,
      "q975": 25.18,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_omniscient_outcome_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Ex-post-Voraussicht (theoretisch)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean",
      "scale": 1.0,
      "value": 42.66,
      "ci_low": 41.53,
      "ci_high": 43.78,
      "q025": 35.76,
      "q975": 50.55,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 2.84,
      "ci_low": 1.91,
      "ci_high": 3.76,
      "q025": -3.59,
      "q975": 7.92,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_delta_t_learner_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: T-Learner minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 2.74,
      "ci_low": 1.95,
      "ci_high": 3.53,
      "q025": -2.43,
      "q975": 7.62,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 6.79,
      "ci_low": 6.0,
      "ci_high": 7.59,
      "q025": 1.95,
      "q975": 12.27,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b10_delta_ml_risk_minus_admin",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: ML-Risiko minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.mean",
      "scale": -1.0,
      "value": -0.64,
      "ci_low": -1.04,
      "ci_high": -0.24,
      "q025": -3.16,
      "q975": 2.36,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b10_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): Stundenbudget: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.51,
      "ci_low": 3.48,
      "ci_high": 5.53,
      "q025": 1.61,
      "q975": 8.65,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b10_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): Stundenbudget: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.94,
      "ci_low": 4.21,
      "ci_high": 5.66,
      "q025": 2.68,
      "q975": 7.78,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b10_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.admin_rule_2var.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 3.39,
      "ci_low": 2.96,
      "ci_high": 3.81,
      "q025": 1.97,
      "q975": 4.87,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b10_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.ml_risk_score.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 2.56,
      "ci_low": 2.04,
      "ci_high": 3.07,
      "q025": 1.08,
      "q975": 4.34,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b10_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): T-Learner",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.t_learner_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 8.07,
      "ci_low": 7.33,
      "ci_high": 8.82,
      "q025": 5.41,
      "q975": 10.64,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b10_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): DR-AIPW",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.dr_aipw_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 7.89,
      "ci_low": 6.96,
      "ci_high": 8.82,
      "q025": 4.85,
      "q975": 11.53,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b10_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): 50/50-Pilot",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.pilot_regime_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 8.33,
      "ci_low": 7.66,
      "ci_high": 8.99,
      "q025": 6.1,
      "q975": 11.01,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_random_lottery",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Zufallslotterie",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.random_lottery.mean",
      "scale": 1.0,
      "value": 6.23,
      "ci_low": 6.05,
      "ci_high": 6.41,
      "q025": 5.18,
      "q975": 7.49,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.admin_rule_2var.mean",
      "scale": 1.0,
      "value": 19.97,
      "ci_low": 19.21,
      "ci_high": 20.74,
      "q025": 15.06,
      "q975": 25.02,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.ml_risk_score.mean",
      "scale": 1.0,
      "value": 19.68,
      "ci_low": 18.94,
      "ci_high": 20.43,
      "q025": 14.56,
      "q975": 24.49,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Beobachtungs-Uplift (T-Learner)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.t_learner_cate.mean",
      "scale": 1.0,
      "value": 17.92,
      "ci_low": 17.13,
      "ci_high": 18.7,
      "q025": 13.3,
      "q975": 23.47,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Beobachtungs-Uplift (DR-AIPW)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.dr_aipw_cate.mean",
      "scale": 1.0,
      "value": 18.79,
      "ci_low": 17.67,
      "ci_high": 19.91,
      "q025": 10.35,
      "q975": 24.47,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: 50/50-Zufallspilot-Score",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.pilot_regime_cate.mean",
      "scale": 1.0,
      "value": 23.89,
      "ci_low": 23.0,
      "ci_high": 24.78,
      "q025": 19.25,
      "q975": 29.71,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_oracle_features_paired_learner",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Orakel-Feature-Lerner (latente Zustände)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.oracle_features_paired_learner.mean",
      "scale": 1.0,
      "value": 26.95,
      "ci_low": 26.14,
      "ci_high": 27.77,
      "q025": 22.36,
      "q975": 31.57,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_exante_conditional_oracle_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Ex-ante-MC-Referenz (nicht real beobachtbar)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean",
      "scale": 1.0,
      "value": 26.9,
      "ci_low": 25.96,
      "ci_high": 27.84,
      "q025": 20.36,
      "q975": 32.42,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_omniscient_outcome_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Ex-post-Voraussicht (theoretisch)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean",
      "scale": 1.0,
      "value": 42.66,
      "ci_low": 41.53,
      "ci_high": 43.78,
      "q025": 35.76,
      "q975": 50.55,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": -1.18,
      "ci_low": -2.16,
      "ci_high": -0.2,
      "q025": -9.67,
      "q975": 3.87,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_delta_t_learner_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: T-Learner minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean",
      "scale": 1.0,
      "value": -2.05,
      "ci_low": -2.77,
      "ci_high": -1.34,
      "q025": -7.12,
      "q975": 3.63,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 3.92,
      "ci_low": 3.24,
      "ci_high": 4.61,
      "q025": -0.93,
      "q975": 7.26,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b15_delta_ml_risk_minus_admin",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: ML-Risiko minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.mean",
      "scale": -1.0,
      "value": -0.29,
      "ci_low": -0.73,
      "ci_high": 0.15,
      "q025": -3.76,
      "q975": 2.53,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b15_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): Stundenbudget: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.42,
      "ci_low": 3.38,
      "ci_high": 5.45,
      "q025": 0.53,
      "q975": 8.14,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b15_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): Stundenbudget: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 5.23,
      "ci_low": 4.24,
      "ci_high": 6.21,
      "q025": 2.69,
      "q975": 9.74,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b15_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.admin_rule_2var.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 6.76,
      "ci_low": 6.13,
      "ci_high": 7.39,
      "q025": 4.3,
      "q975": 9.04,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b15_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.ml_risk_score.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 5.51,
      "ci_low": 4.79,
      "ci_high": 6.24,
      "q025": 3.41,
      "q975": 8.16,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b15_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): T-Learner",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.t_learner_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 11.95,
      "ci_low": 10.97,
      "ci_high": 12.93,
      "q025": 8.8,
      "q975": 16.04,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b15_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): DR-AIPW",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.dr_aipw_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 11.17,
      "ci_low": 10.03,
      "ci_high": 12.31,
      "q025": 6.6,
      "q975": 15.11,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b15_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): 50/50-Pilot",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.pilot_regime_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 11.98,
      "ci_low": 10.98,
      "ci_high": 12.99,
      "q025": 8.29,
      "q975": 15.57,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_random_lottery",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Zufallslotterie",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.random_lottery.mean",
      "scale": 1.0,
      "value": 8.31,
      "ci_low": 8.07,
      "ci_high": 8.55,
      "q025": 6.92,
      "q975": 9.98,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean",
      "scale": 1.0,
      "value": 27.45,
      "ci_low": 26.58,
      "ci_high": 28.31,
      "q025": 22.17,
      "q975": 33.61,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean",
      "scale": 1.0,
      "value": 26.65,
      "ci_low": 25.77,
      "ci_high": 27.52,
      "q025": 20.97,
      "q975": 33.37,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Beobachtungs-Uplift (T-Learner)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.t_learner_cate.mean",
      "scale": 1.0,
      "value": 21.06,
      "ci_low": 20.2,
      "ci_high": 21.92,
      "q025": 16.14,
      "q975": 26.44,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Beobachtungs-Uplift (DR-AIPW)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean",
      "scale": 1.0,
      "value": 22.86,
      "ci_low": 21.61,
      "ci_high": 24.11,
      "q025": 12.17,
      "q975": 29.47,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: 50/50-Zufallspilot-Score",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.pilot_regime_cate.mean",
      "scale": 1.0,
      "value": 28.75,
      "ci_low": 27.72,
      "ci_high": 29.79,
      "q025": 22.05,
      "q975": 35.1,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_oracle_features_paired_learner",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Orakel-Feature-Lerner (latente Zustände)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.oracle_features_paired_learner.mean",
      "scale": 1.0,
      "value": 32.21,
      "ci_low": 31.19,
      "ci_high": 33.23,
      "q025": 25.97,
      "q975": 38.55,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_exante_conditional_oracle_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Ex-ante-MC-Referenz (nicht real beobachtbar)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean",
      "scale": 1.0,
      "value": 31.09,
      "ci_low": 30.02,
      "ci_high": 32.15,
      "q025": 24.49,
      "q975": 37.93,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_omniscient_outcome_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Ex-post-Voraussicht (theoretisch)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean",
      "scale": 1.0,
      "value": 42.66,
      "ci_low": 41.53,
      "ci_high": 43.78,
      "q025": 35.76,
      "q975": 50.55,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": -4.59,
      "ci_low": -5.7,
      "ci_high": -3.48,
      "q025": -15.96,
      "q975": 0.36,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_delta_t_learner_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: T-Learner minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean",
      "scale": 1.0,
      "value": -6.39,
      "ci_low": -7.08,
      "ci_high": -5.69,
      "q025": -11.07,
      "q975": -2.61,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 1.3,
      "ci_low": 0.76,
      "ci_high": 1.85,
      "q025": -1.8,
      "q975": 5.24,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_r50_b20_delta_ml_risk_minus_admin",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: ML-Risiko minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.mean",
      "scale": -1.0,
      "value": -0.8,
      "ci_low": -1.23,
      "ci_high": -0.37,
      "q025": -4.46,
      "q975": 1.72,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b20_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): Stundenbudget: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 5.01,
      "ci_low": 3.91,
      "ci_high": 6.1,
      "q025": 0.87,
      "q975": 8.49,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b20_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): Stundenbudget: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 6.07,
      "ci_low": 5.02,
      "ci_high": 7.12,
      "q025": 2.31,
      "q975": 10.11,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b20_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.admin_rule_2var.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 9.91,
      "ci_low": 9.06,
      "ci_high": 10.76,
      "q025": 6.29,
      "q975": 12.26,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b20_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.ml_risk_score.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 9.59,
      "ci_low": 8.79,
      "ci_high": 10.38,
      "q025": 6.27,
      "q975": 12.61,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b20_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): T-Learner",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.t_learner_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 15.48,
      "ci_low": 14.23,
      "ci_high": 16.73,
      "q025": 11.66,
      "q975": 21.11,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b20_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): DR-AIPW",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.dr_aipw_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 14.92,
      "ci_low": 13.77,
      "ci_high": 16.07,
      "q025": 10.96,
      "q975": 18.9,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "pol_h20_b20_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): 50/50-Pilot",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.pilot_regime_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 15.98,
      "ci_low": 14.81,
      "ci_high": 17.15,
      "q025": 11.67,
      "q975": 20.21,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    {
      "id": "knap_n_proven_optimal",
      "question": "Q3_allocation",
      "label": "0/1-Knapsack: Direkt bewiesen optimale Lösungen (HiGHS)",
      "population": "20 Seeds × 14 Knapsack-Probleme = 280 Lösungen",
      "decision_time": "t0 = 2 (Stundenbudget-Allokation)",
      "intervention": "Exakter 0/1-Knapsack unter prospektivem Stundenbudget",
      "comparison": "Strict-Vertrag (allow_suboptimal = False)",
      "endpoint": "solver_contract",
      "unit": "Lösungen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/knapsack_and_cost_stress_v51/metrics/knapsack_cost_stress_summary.json",
      "json_keypath": "knapsack_solver_contract.n_proven_optimal",
      "scale": 1.0,
      "value": 280,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Optimalität gilt für die geschätzten Scores und geschätzten Stunden, nicht für unbekannte wahre Einzelschicksale.",
      "legacy_alias_translation": null
    },
    {
      "id": "knap_total_solves",
      "question": "Q3_allocation",
      "label": "0/1-Knapsack: Gesamtzahl gelöster Instanzen",
      "population": "20 Seeds × 14 Knapsack-Probleme",
      "decision_time": "t0 = 2",
      "intervention": "HiGHS MILP",
      "comparison": "Gesamtzahl",
      "endpoint": "solver_contract",
      "unit": "Lösungen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/knapsack_and_cost_stress_v51/metrics/knapsack_cost_stress_summary.json",
      "json_keypath": "knapsack_solver_contract.total_knapsack_solves",
      "scale": 1.0,
      "value": 280,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüfgröße der numerischen Optimierung, keine Qualitätsaussage über das zugrundeliegende Uplift-Modell.",
      "legacy_alias_translation": null
    },
    {
      "id": "knap_n_repaired_solves",
      "question": "Q3_allocation",
      "label": "0/1-Knapsack: Notwendige Gleitkomma-Reparaturen",
      "population": "20 Seeds × 14 Knapsack-Probleme",
      "decision_time": "t0 = 2",
      "intervention": "Strict-Modus mit verschärfter Neulösung statt stiller Reparatur",
      "comparison": "Anzahl Reparaturen",
      "endpoint": "solver_contract",
      "unit": "Lösungen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/knapsack_and_cost_stress_v51/metrics/knapsack_cost_stress_summary.json",
      "json_keypath": "knapsack_solver_contract.n_repaired_solves",
      "scale": 1.0,
      "value": 0,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Null Reparaturen garantieren Einhaltung der geschätzten Stundengrenze, nicht der später realisierten Beratungsstunden.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_full_eff100",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 1,00): Vollzugang verhinderte Nicht-Abschlüsse",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang ab Sem. 3 ohne Kapazitäts-Dämpfung (f = 1,00)",
      "comparison": "Welt B_t2 (ab Sem. 3 abgeschaltet)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_100pct.full_access_prevented_per_1000.mean",
      "scale": 1.0,
      "value": 42.14,
      "ci_low": 40.26,
      "ci_high": 44.02,
      "q025": 34.79,
      "q975": 47.6,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_full_eff050",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,50): Vollzugang bei halbierter Wirksamkeit",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang ab Sem. 3 mit halbierter Wirksamkeit (f = 0,50)",
      "comparison": "Welt B_t2",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_050pct.full_access_prevented_per_1000.mean",
      "scale": 1.0,
      "value": 23.02,
      "ci_low": 21.46,
      "ci_high": 24.57,
      "q025": 18.05,
      "q975": 28.67,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_full_eff020",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,20): Vollzugang bei starker Überfüllung",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang ab Sem. 3 bei 20 % Restwirksamkeit (f = 0,20)",
      "comparison": "Welt B_t2",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_020pct.full_access_prevented_per_1000.mean",
      "scale": 1.0,
      "value": 7.16,
      "ci_low": 6.19,
      "ci_high": 8.13,
      "q025": 3.23,
      "q975": 10.82,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_hurt_eff100",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 1,00): Durch Zeitüberlastung Geschädigte (Hurt)",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang ohne Dämpfung (f = 1,00)",
      "comparison": "Welt B_t2 (Anteil mit g_i = −1)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Geschädigte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.mean",
      "scale": 1.0,
      "value": 1.1,
      "ci_low": 0.85,
      "ci_high": 1.35,
      "q025": 0.36,
      "q975": 2.0,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_hurt_eff020",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,20): Geschädigte bei starker Überfüllung (Hurt)",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang bei 20 % Restwirksamkeit (f = 0,20, fixe Zeitkosten)",
      "comparison": "Welt B_t2 (Anteil mit g_i = −1)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Geschädigte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.mean",
      "scale": 1.0,
      "value": 3.82,
      "ci_low": 3.24,
      "ci_high": 4.41,
      "q025": 1.42,
      "q975": 5.96,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_b10_eff050_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,50, 10 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget bei halbierter Förderwirkung (f = 0,50)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_050pct.budget_10pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 2.71,
      "ci_low": 1.59,
      "ci_high": 3.82,
      "q025": -1.48,
      "q975": 6.17,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_b10_eff020_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,20, 10 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget bei 20 % Restwirksamkeit (f = 0,20)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 0.99,
      "ci_low": 0.27,
      "ci_high": 1.71,
      "q025": -1.63,
      "q975": 3.45,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_g10_b5_pilot",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 1,0, 5 % Budget): 50/50-Pilot (Maximum)",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
      "comparison": "Welt B_t2",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.mean",
      "scale": 1.0,
      "value": 9.17,
      "ci_low": 8.02,
      "ci_high": 10.33,
      "q025": 5.55,
      "q975": 12.29,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_g10_b20_pilot",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 1,0, 20 % Budget): 50/50-Pilot (Abfall durch Überfüllung)",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
      "comparison": "Welt B_t2",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.mean",
      "scale": 1.0,
      "value": 7.09,
      "ci_low": 6.24,
      "ci_high": 7.94,
      "q025": 3.9,
      "q975": 10.27,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_g05_b15_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 0,5, 15 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget unter moderater endogener Überfüllung (γ = 0,5)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 2.11,
      "ci_low": 1.33,
      "ci_high": 2.88,
      "q025": -0.23,
      "q975": 5.53,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_g10_b15_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 1,0, 15 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 1.88,
      "ci_low": 1.23,
      "ci_high": 2.53,
      "q025": 0.23,
      "q975": 4.67,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    {
      "id": "crowd_g10_b20_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 1,0, 20 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 0.5,
      "ci_low": -0.01,
      "ci_high": 1.02,
      "q025": -1.72,
      "q975": 2.15,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    {
      "id": "ope_b10_dr_true",
      "question": "Q3_allocation",
      "label": "OPE (10 %): Wahrer kontrafaktischer Wert DR-AIPW (R = 20)",
      "population": "Evaluationskohorten (40 %-Split, R = 20 Seeds à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 %-Kopfzahlvergabe nach DR-AIPW",
      "comparison": "Welt A vs. Welt B_t2 (unbeobachtete Referenz)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.mean",
      "scale": 1.0,
      "value": 12.98,
      "ci_low": 11.75,
      "ci_high": 14.21,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    {
      "id": "ope_b10_dr_obs_est",
      "question": "Q3_allocation",
      "label": "OPE (10 %): Beobachtungs-DR-OPE auf Welt A (ohne Pilot)",
      "population": "Beobachtungswelt A ohne Parallelwelten (R = 20)",
      "decision_time": "t0 = 2",
      "intervention": "10 %-Kopfzahlvergabe nach DR-AIPW (geschätzt aus A_s3)",
      "comparison": "Gegen wahren kontrafaktischen Wert",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "empirical_se",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.mean_est",
      "scale": 1.0,
      "value": 5.65,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    {
      "id": "ope_b10_dr_pilot_est",
      "question": "Q3_allocation",
      "label": "OPE (10 %): 50/50-Pilot DR-OPE (1 beobachteter Ausgang je Person)",
      "population": "Randomisierter 50/50-Evaluationspilot ohne Parallelwelten (R = 20)",
      "decision_time": "t0 = 2",
      "intervention": "10 %-Kopfzahlvergabe nach DR-AIPW",
      "comparison": "Gegen wahren kontrafaktischen Wert",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "empirical_se",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.mean_est",
      "scale": 1.0,
      "value": 12.57,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    {
      "id": "ope_b10_dr_pilot_cov_pct",
      "question": "Q3_allocation",
      "label": "OPE (10 %): 95 %-KI-Überdeckung von 50/50-Pilot DR-OPE",
      "population": "R = 20 Evaluationspiloten",
      "decision_time": "t0 = 2",
      "intervention": "50/50-Pilot DR-OPE",
      "comparison": "Anteil 95 %-KIs, die die wahre Wirkung einschließen",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.coverage_95_pct",
      "scale": 1.0,
      "value": 100.0,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    {
      "id": "ope_b10_dr_pilot_varred_pct",
      "question": "Q3_allocation",
      "label": "OPE (10 %): Varianzreduktion Pilot DR-OPE vs. Pilot IPW",
      "population": "R = 20 Evaluationspiloten",
      "decision_time": "t0 = 2",
      "intervention": "Cross-Fitted Outcome-Modell in DR-OPE vs. reines IPW",
      "comparison": "Relative Reduktion der Schätzvarianz",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct",
      "scale": 1.0,
      "value": 66.3,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    {
      "id": "oulad_full_xgb_roc_auc",
      "question": "Q1_risk",
      "label": "OULAD Realdaten (Tag 60, mit Noten): XGBoost ROC-AUC",
      "population": "Open University Kursbelegungen aktiv nach Tag 60 (5-Fold GroupKFold nach Studierendem)",
      "decision_time": "Tag 60 (erste ~9 Kurswochen)",
      "intervention": "Keine Intervention (reine Beobachtungsprognose)",
      "comparison": "XGBoost vs. PyTorch Weekly GRU",
      "endpoint": "oulad_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_grouped",
      "n_seeds": 5,
      "artifact_path": "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json",
      "json_keypath": "scopes.full_with_scores.xgboost.roc_auc",
      "scale": 1.0,
      "value": 0.8424,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ankert ausschließlich die Prognose-, Sequenz- und Kalibrierungsfrage (Q1) auf realen Längsschnittdaten (Open University, CC BY 4.0); enthält keine Fördermaßnahmen oder Potential Outcomes.",
      "legacy_alias_translation": null
    },
    {
      "id": "oulad_full_gru_roc_auc",
      "question": "Q1_risk",
      "label": "OULAD Realdaten (Tag 60, mit Noten): PyTorch Weekly GRU ROC-AUC",
      "population": "Open University Kursbelegungen aktiv nach Tag 60",
      "decision_time": "Tag 60 (10-Wochen-Sequenz)",
      "intervention": "Keine Intervention",
      "comparison": "PyTorch Weekly GRU vs. XGBoost",
      "endpoint": "oulad_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_grouped",
      "n_seeds": 5,
      "artifact_path": "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json",
      "json_keypath": "scopes.full_with_scores.pytorch_weekly_gru.roc_auc",
      "scale": 1.0,
      "value": 0.8393,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ankert ausschließlich die Prognose-, Sequenz- und Kalibrierungsfrage (Q1) auf realen Längsschnittdaten (Open University, CC BY 4.0); enthält keine Fördermaßnahmen oder Potential Outcomes.",
      "legacy_alias_translation": null
    },
    {
      "id": "oulad_blind_xgb_roc_auc",
      "question": "Q1_risk",
      "label": "OULAD Realdaten (ohne Noten / gradeblind): XGBoost ROC-AUC",
      "population": "Open University Kursbelegungen aktiv nach Tag 60 (nur Klick-/Abgabemuster)",
      "decision_time": "Tag 60",
      "intervention": "Keine Intervention",
      "comparison": "XGBoost vs. PyTorch Weekly GRU ohne Punktzahlen",
      "endpoint": "oulad_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_grouped",
      "n_seeds": 5,
      "artifact_path": "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json",
      "json_keypath": "scopes.gradeblind_activity_only.xgboost.roc_auc",
      "scale": 1.0,
      "value": 0.8117,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ankert ausschließlich die Prognose-, Sequenz- und Kalibrierungsfrage (Q1) auf realen Längsschnittdaten (Open University, CC BY 4.0); enthält keine Fördermaßnahmen oder Potential Outcomes.",
      "legacy_alias_translation": null
    },
    {
      "id": "oulad_blind_gru_roc_auc",
      "question": "Q1_risk",
      "label": "OULAD Realdaten (ohne Noten / gradeblind): PyTorch Weekly GRU ROC-AUC",
      "population": "Open University Kursbelegungen aktiv nach Tag 60 (10-Wochen-Klicksequenz)",
      "decision_time": "Tag 60",
      "intervention": "Keine Intervention",
      "comparison": "PyTorch Weekly GRU vs. XGBoost ohne Punktzahlen",
      "endpoint": "oulad_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_grouped",
      "n_seeds": 5,
      "artifact_path": "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json",
      "json_keypath": "scopes.gradeblind_activity_only.pytorch_weekly_gru.roc_auc",
      "scale": 1.0,
      "value": 0.8047,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ankert ausschließlich die Prognose-, Sequenz- und Kalibrierungsfrage (Q1) auf realen Längsschnittdaten (Open University, CC BY 4.0); enthält keine Fördermaßnahmen oder Potential Outcomes.",
      "legacy_alias_translation": null
    }
  ],
  "by_id": {
    "sim_world_A_noncomp_pct": {
      "id": "sim_world_A_noncomp_pct",
      "question": "Q0_simulator_design",
      "label": "Welt A (freiwilliges Angebot ab Sem. 1): Nicht-Abschluss bis Sem. 16",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt A (freiwilliges Angebot ab Sem. 1)",
      "comparison": "Parallelwelt auf identischen Studierenden",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.noncompletion_rates_h16.A",
      "scale": 100.0,
      "value": 27.83,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kein empirischer Hochschulwert, sondern eine Quote der simulierten DGP-V5.1-Welt; schließt am Horizont noch Aktive ein.",
      "legacy_alias_translation": null
    },
    "sim_world_B_noncomp_pct": {
      "id": "sim_world_B_noncomp_pct",
      "question": "Q0_simulator_design",
      "label": "Welt B (kein Angebot ab Sem. 1): Nicht-Abschluss bis Sem. 16",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt B (kein Angebot ab Sem. 1)",
      "comparison": "Parallelwelt auf identischen Studierenden",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.noncompletion_rates_h16.B",
      "scale": 100.0,
      "value": 35.62,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kein empirischer Hochschulwert, sondern eine Quote der simulierten DGP-V5.1-Welt; schließt am Horizont noch Aktive ein.",
      "legacy_alias_translation": null
    },
    "sim_world_B_t2_noncomp_pct": {
      "id": "sim_world_B_t2_noncomp_pct",
      "question": "Q0_simulator_design",
      "label": "Welt B_t2 (ab Sem. 3 ausgeschaltet): Nicht-Abschluss bis Sem. 16",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 2 (Verzweigung Ende Sem. 2)",
      "intervention": "Welt B_t2 (ab Sem. 3 ausgeschaltet)",
      "comparison": "Parallelwelt auf identischen Studierenden",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.noncompletion_rates_h16.B_t2",
      "scale": 100.0,
      "value": 31.71,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kein empirischer Hochschulwert, sondern eine Quote der simulierten DGP-V5.1-Welt; schließt am Horizont noch Aktive ein.",
      "legacy_alias_translation": null
    },
    "sim_world_I_noncomp_pct": {
      "id": "sim_world_I_noncomp_pct",
      "question": "Q0_simulator_design",
      "label": "Welt I (Zufallsvergabe gleicher Angebotsraten): Nicht-Abschluss bis Sem. 16",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt I (Zufallsvergabe gleicher Angebotsraten)",
      "comparison": "Parallelwelt auf identischen Studierenden",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.noncompletion_rates_h16.I",
      "scale": 100.0,
      "value": 30.12,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kein empirischer Hochschulwert, sondern eine Quote der simulierten DGP-V5.1-Welt; schließt am Horizont noch Aktive ein.",
      "legacy_alias_translation": null
    },
    "sim_world_A_grad_n": {
      "id": "sim_world_A_grad_n",
      "question": "Q0_simulator_design",
      "label": "Welt A: Abschlüsse bis Sem. 16 (n)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt A",
      "comparison": "3-Zustands-Endpunktzählung",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.three_state_breakdown.A.abschluss.n",
      "scale": 1.0,
      "value": 36083,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Zählung gilt für den synthetischen Horizont von 16 Semestern.",
      "legacy_alias_translation": null
    },
    "sim_world_B_grad_n": {
      "id": "sim_world_B_grad_n",
      "question": "Q0_simulator_design",
      "label": "Welt B: Abschlüsse bis Sem. 16 (n)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt B",
      "comparison": "3-Zustands-Endpunktzählung",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.three_state_breakdown.B.abschluss.n",
      "scale": 1.0,
      "value": 32191,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Zählung gilt für den synthetischen Horizont von 16 Semestern.",
      "legacy_alias_translation": null
    },
    "sim_world_B_t2_grad_n": {
      "id": "sim_world_B_t2_grad_n",
      "question": "Q0_simulator_design",
      "label": "Welt B_t2: Abschlüsse bis Sem. 16 (n)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt B_t2",
      "comparison": "3-Zustands-Endpunktzählung",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.three_state_breakdown.B_t2.abschluss.n",
      "scale": 1.0,
      "value": 34144,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Zählung gilt für den synthetischen Horizont von 16 Semestern.",
      "legacy_alias_translation": null
    },
    "sim_total_arr_noncomp_pp": {
      "id": "sim_total_arr_noncomp_pp",
      "question": "Q2_causal_effect",
      "label": "Gesamt-Nettoeffekt Welt A vs. Welt B (Nicht-Abschluss H16)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang ab Sem. 1 (Welt A)",
      "comparison": "Kein Angebot ab Sem. 1 (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "pp",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.knockout_arr_pp.total_A_vs_B",
      "scale": 1.0,
      "value": 7.784,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Beschreibt das freiwillige 16-Semester-Angebotsregime im Simulator — kein realer Programmnachweis und nicht gleich dem Effekt einer einzelnen Teilnahme.",
      "legacy_alias_translation": null
    },
    "sim_total_arr_obs_dropout_pp": {
      "id": "sim_total_arr_obs_dropout_pp",
      "question": "Q2_causal_effect",
      "label": "Sensitivität: Effekt Welt A vs. Welt B auf beobachteten Abbruch",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang ab Sem. 1 (Welt A)",
      "comparison": "Kein Angebot ab Sem. 1 (Welt B)",
      "endpoint": "y_observed_dropout",
      "unit": "pp",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.observed_dropout_sensitivity.knockout_arr_pp.total_A_vs_B",
      "scale": 1.0,
      "value": 7.666,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Zählt am Horizont Semester 16 noch eingeschriebene Studierende nicht als Abbruch; daher leicht kleiner als Nicht-Abschluss H16.",
      "legacy_alias_translation": null
    },
    "sim_total_rr_A_vs_B": {
      "id": "sim_total_rr_A_vs_B",
      "question": "Q2_causal_effect",
      "label": "Gesamt-Risikoverhältnis Welt A / Welt B (16 Sem.)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "RR",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.knockout_rr.total_A_vs_B",
      "scale": 1.0,
      "value": 0.7815,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "16-Semester-Regime-RR; darf nicht direkt auf derselben Skala mit 1-Semester-DML- oder Cox-Schätzern verglichen werden.",
      "legacy_alias_translation": null
    },
    "sim_t2_eligible_n": {
      "id": "sim_t2_eligible_n",
      "question": "Q3_allocation",
      "label": "Nach Semester 2 aktive Testkohorte (t0 = 2)",
      "population": "Nach Semester 2 aktiv eingeschriebene Studierende (Test-Split)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Fortführung ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "policy_targeting_showcase.t2_branched_landmark.n_test_students",
      "scale": 1.0,
      "value": 6929,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Frühabbrecher der Semester 1–2 sind für eine Entscheidung nach Semester 2 nicht mehr erreichbar.",
      "legacy_alias_translation": null
    },
    "sim_t2_full_access_arr_pp": {
      "id": "sim_t2_full_access_arr_pp",
      "question": "Q3_allocation",
      "label": "Nettoeffekt Fortführung ab Sem. 3 (100 %-Zugang Welt A vs. B_t2)",
      "population": "Nach Semester 2 aktive Testkohorte (T_i > 2, N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Fortführung freiwilligen Zugangs ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 bei identischer Vorgeschichte (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "pp",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "policy_targeting_showcase.t2_branched_landmark.full_access_vs_no_access_arr_pp",
      "scale": 1.0,
      "value": 4.26,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Kleiner als der Effekt ab Studienbeginn (+7,78 pp), weil Semester 1–2 in beiden Welten identisch waren.",
      "legacy_alias_translation": null
    },
    "sim_ort_immune_n": {
      "id": "sim_ort_immune_n",
      "question": "Q2_causal_effect",
      "label": "Immer Abschluss (Immune: B=0, A=0)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_graduates.n",
      "scale": 1.0,
      "value": 32143,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Die vier Innenzellen sind nur dank synchronisierter Parallelwelten sichtbar — aus realen Randquoten lassen sie sich nicht eindeutig rekonstruieren.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_graduates -> kanonisch outcome_response_types.immune"
    },
    "sim_ort_helped_n": {
      "id": "sim_ort_helped_n",
      "question": "Q2_causal_effect",
      "label": "Durch Angebot gerettet (Helped: B=1, A=0)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n",
      "scale": 1.0,
      "value": 3940,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Die vier Innenzellen sind nur dank synchronisierter Parallelwelten sichtbar — aus realen Randquoten lassen sie sich nicht eindeutig rekonstruieren.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.rescued_compliers -> kanonisch outcome_response_types.helped"
    },
    "sim_ort_doomed_n": {
      "id": "sim_ort_doomed_n",
      "question": "Q2_causal_effect",
      "label": "In beiden Welten kein Abschluss (Doomed: B=1, A=1)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n",
      "scale": 1.0,
      "value": 13869,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Die vier Innenzellen sind nur dank synchronisierter Parallelwelten sichtbar — aus realen Randquoten lassen sie sich nicht eindeutig rekonstruieren.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_dropouts -> kanonisch outcome_response_types.doomed"
    },
    "sim_ort_hurt_n": {
      "id": "sim_ort_hurt_n",
      "question": "Q2_causal_effect",
      "label": "Durch Zeitbelastung geschädigt (Hurt: B=0, A=1)",
      "population": "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Freiwilliger Angebotszugang (Welt A)",
      "comparison": "Kein Angebot (Welt B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Personen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n",
      "scale": 1.0,
      "value": 48,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Die vier Innenzellen sind nur dank synchronisierter Parallelwelten sichtbar — aus realen Randquoten lassen sie sich nicht eindeutig rekonstruieren.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.harmed_defiers -> kanonisch outcome_response_types.hurt"
    },
    "sim_paradox_unstrat_diff_sem": {
      "id": "sim_paradox_unstrat_diff_sem",
      "question": "Q2_causal_effect",
      "label": "Unstratifizierte Verweildauer-Differenz aller Nicht-Abschließenden (A − B)",
      "population": "Alle Nicht-Abschließenden in Welt A vs. Welt B (unterschiedliche Personen!)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt A",
      "comparison": "Welt B",
      "endpoint": "y_noncompletion_h16",
      "unit": "Semester",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B",
      "scale": 1.0,
      "value": -0.39,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Bedeutet NICHT, dass Förderung Abbrüche verkürzt: Der Nenner ändert sich, weil 3.940 spät gefährdete Personen in den Abschluss wechseln.",
      "legacy_alias_translation": null
    },
    "sim_paradox_doomed_delta_sem": {
      "id": "sim_paradox_doomed_delta_sem",
      "question": "Q2_causal_effect",
      "label": "Individuelle Verweildauer-Differenz bei identischen Doomed-Personen (A − B)",
      "population": "Identische 13.869 Personen ohne Abschluss in beiden Welten (Doomed)",
      "decision_time": "t0 = 0 (Studienbeginn)",
      "intervention": "Welt A",
      "comparison": "Welt B",
      "endpoint": "y_noncompletion_h16",
      "unit": "Semester",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json",
      "json_keypath": "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B",
      "scale": 1.0,
      "value": 0.234,
      "ci_low": 0.217,
      "ci_high": 0.251,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Für nicht gerettete Personen verlängert Förderung im Simulator die Verweildauer — das Gegenteil der unstratifizierten Durchschnitts-Differenz.",
      "legacy_alias_translation": "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_dropouts -> kanonisch outcome_response_types.doomed"
    },
    "uci_nc_2var_roc_auc": {
      "id": "uci_nc_2var_roc_auc",
      "question": "Q1_risk",
      "label": "UCI Realdaten: 2-Variablen-Regel (ROC-AUC, Nicht-Abschluss)",
      "population": "UCI-Hochschulstudierende (Realinho et al., 2022, N = 4.424)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention (reine Beobachtungsprognose)",
      "comparison": "5-Fold Stratified CV am Semester-2-Landmark",
      "endpoint": "uci_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_sd",
      "n_seeds": 5,
      "artifact_path": "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json",
      "json_keypath": "binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.roc_auc",
      "scale": 1.0,
      "value": 0.8943,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Hohe Diskrimination sagt weder Kalibrierung noch Fördernutzen voraus; der UCI-Datensatz enthält keine Fördermaßnahmen.",
      "legacy_alias_translation": null
    },
    "uci_nc_2var_bss": {
      "id": "uci_nc_2var_bss",
      "question": "Q1_risk",
      "label": "UCI Realdaten: 2-Variablen-Regel (BSS, Nicht-Abschluss)",
      "population": "UCI-Hochschulstudierende (N = 4.424)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "Gegen Basisrate π₀ = 50,1 %",
      "endpoint": "uci_y_noncompletion",
      "unit": "BSS",
      "uncertainty_type": "cv_5fold_sd",
      "n_seeds": 5,
      "artifact_path": "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json",
      "json_keypath": "binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.brier_skill_score",
      "scale": 1.0,
      "value": 0.4969,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gute Sortiergüte einer Regel bedeutet noch nicht bestmögliche Wahrscheinlichkeitskalibrierung.",
      "legacy_alias_translation": null
    },
    "uci_nc_xgb_roc_auc": {
      "id": "uci_nc_xgb_roc_auc",
      "question": "Q1_risk",
      "label": "UCI Realdaten: XGBoost voll (ROC-AUC, Nicht-Abschluss)",
      "population": "UCI-Hochschulstudierende (N = 4.424)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "5-Fold Stratified CV (36 Merkmale)",
      "endpoint": "uci_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_sd",
      "n_seeds": 5,
      "artifact_path": "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json",
      "json_keypath": "binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.roc_auc",
      "scale": 1.0,
      "value": 0.9296,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Validiert die Prognose- und Kalibrierungsstufe auf Realdaten, nicht die kausalen oder Allokationsbefunde des Simulators.",
      "legacy_alias_translation": null
    },
    "uci_nc_xgb_bss": {
      "id": "uci_nc_xgb_bss",
      "question": "Q1_risk",
      "label": "UCI Realdaten: XGBoost voll (BSS, Nicht-Abschluss)",
      "population": "UCI-Hochschulstudierende (N = 4.424)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "5-Fold Stratified CV gegen Basisrate π₀ = 50,1 %",
      "endpoint": "uci_y_noncompletion",
      "unit": "BSS",
      "uncertainty_type": "cv_5fold_sd",
      "n_seeds": 5,
      "artifact_path": "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json",
      "json_keypath": "binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.brier_skill_score",
      "scale": 1.0,
      "value": 0.5878,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gute Kalibrierung des Risikos beantwortet noch nicht, wem ein Förderangebot am meisten hilft.",
      "legacy_alias_translation": null
    },
    "sim_cif_obs_pi0_pct": {
      "id": "sim_cif_obs_pi0_pct",
      "question": "Q1_risk",
      "label": "Simulator t0=2: Beobachtete Abbruch-Basisrate (τ = 16)",
      "population": "Nach Sem. 2 aktive Testkohorte in Welt A (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Beobachtungswelt A",
      "comparison": "Horizont τ = 16 Semester",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json",
      "json_keypath": "dropout_prevalence_pi0",
      "scale": 100.0,
      "value": 21.88,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gilt nur für Personen, die nach Semester 2 noch eingeschrieben sind.",
      "legacy_alias_translation": null
    },
    "sim_cif_naive_mean_pred_pct": {
      "id": "sim_cif_naive_mean_pred_pct",
      "question": "Q1_risk",
      "label": "DeepSurv naiv (Abschluss zensiert): Ø vorhergesagtes Risiko",
      "population": "Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "Gegen beobachtete Basisrate 21,88 %",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json",
      "json_keypath": "naive_net_risk_calibration.mean_predicted_risk",
      "scale": 100.0,
      "value": 29.02,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Überschätzt das Risiko um +7,14 pp trotz fast unveränderter ROC-AUC (0,875), weil Absolventen als zensiert behandelt werden.",
      "legacy_alias_translation": null
    },
    "sim_cif_corrected_mean_pred_pct": {
      "id": "sim_cif_corrected_mean_pred_pct",
      "question": "Q1_risk",
      "label": "DeepSurv Competing-Risk (Aalen-Johansen CIF): Ø vorhergesagtes Risiko",
      "population": "Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "Gegen beobachtete Basisrate 21,88 %",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json",
      "json_keypath": "cif_calibration.mean_predicted_risk",
      "scale": 100.0,
      "value": 20.15,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Korrigiert die Kalibrierung (BSS 0,357 -> 0,404), macht aus einem Risikomodell aber kein Uplift-Modell.",
      "legacy_alias_translation": null
    },
    "sim_xgb_std_roc_auc": {
      "id": "sim_xgb_std_roc_auc",
      "question": "Q1_risk",
      "label": "Simulator Landmark XGBoost (mit Einzelnoten, ROC-AUC)",
      "population": "Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "standard vs. gradeblind",
      "endpoint": "y_noncompletion_h16",
      "unit": "ROC-AUC",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/landmark_xgboost_standard_flat_metrics.json",
      "json_keypath": "roc_auc",
      "scale": 1.0,
      "value": 0.8787,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Hohe Risiko-AUC verhindert bei engem Platzbudget nicht die Lost-Causes-Falle.",
      "legacy_alias_translation": null
    },
    "sim_xgb_gradeblind_roc_auc": {
      "id": "sim_xgb_gradeblind_roc_auc",
      "question": "Q1_risk",
      "label": "Simulator Landmark XGBoost (ohne Einzelnoten, ROC-AUC)",
      "population": "Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "gradeblind vs. standard",
      "endpoint": "y_noncompletion_h16",
      "unit": "ROC-AUC",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/S01_baseline_v51/metrics/landmark_xgboost_gradeblind_flat_metrics.json",
      "json_keypath": "roc_auc",
      "scale": 1.0,
      "value": 0.8772,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Bei der binären Abbruchprognose bleibt CP-/Fehlversuchssignal stark; bei der Noten-Regression (R²) gewinnen Sequenzmodelle ohne Noten deutlicher.",
      "legacy_alias_translation": null
    },
    "sim_gradeblind_gpa_xgb_r2": {
      "id": "sim_gradeblind_gpa_xgb_r2",
      "question": "Q1_risk",
      "label": "Ohne Einzelnoten (gradeblind): Abschlussnoten-R² XGBoost (R = 20)",
      "population": "R = 20 unabhängige DGP-V5.1-Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "XGBoost vs. PyTorch Exam Transformer",
      "endpoint": "final_gpa_r2",
      "unit": "R²",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 20,
      "artifact_path": "outputs/overnight_v51_extensions/stage2_multiseed_dl_and_policy/stage2_multiseed_summary.json",
      "json_keypath": "predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.xgboost_r2.mean",
      "scale": 1.0,
      "value": 0.717,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gilt speziell für fehlende Einzelnoten (gradeblind); mit Noten liegen Bäume und Sequenzmodelle nah beieinander.",
      "legacy_alias_translation": null
    },
    "sim_gradeblind_gpa_transformer_r2": {
      "id": "sim_gradeblind_gpa_transformer_r2",
      "question": "Q1_risk",
      "label": "Ohne Einzelnoten (gradeblind): Abschlussnoten-R² Exam Transformer (R = 20)",
      "population": "R = 20 unabhängige DGP-V5.1-Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Keine Intervention",
      "comparison": "PyTorch Exam Transformer vs. XGBoost",
      "endpoint": "final_gpa_r2",
      "unit": "R²",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 20,
      "artifact_path": "outputs/overnight_v51_extensions/stage2_multiseed_dl_and_policy/stage2_multiseed_summary.json",
      "json_keypath": "predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.exam_transformer_r2.mean",
      "scale": 1.0,
      "value": 0.7503,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Sequenzvorteil zeigt sich beim Herausrechnen verrauschter Versuchsmuster ohne Einzelnoten, nicht als generelle DL-Überlegenheit.",
      "legacy_alias_translation": null
    },
    "iv_2sls_effect_pp": {
      "id": "iv_2sls_effect_pp",
      "question": "Q2_causal_effect",
      "label": "Encouragement-IV (2SLS auf SUP10, N = 50.000)",
      "population": "Einladungs-Compliers (24,4 % der Kohorte)",
      "decision_time": "t0 = 0 (Zufallseinladung Sem. 1)",
      "intervention": "Zufällige Beratungseinladung Z -> Nutzung A (SUP10)",
      "comparison": "Ohne Einladung (Z = 0) gegen wahren Complier-LATE (-14,20 pp)",
      "endpoint": "y_noncompletion_h16",
      "unit": "pp",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 1,
      "artifact_path": "outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json",
      "json_keypath": "reference_run.estimates.twosls_adjusted.effect_pp",
      "scale": 1.0,
      "value": -16.38,
      "ci_low": -19.1,
      "ci_high": -13.66,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Identifiziert nur den lokalen Effekt auf Compliers und erfordert, dass die Einladung selbst keinen direkten Effekt auf Abbruch hat.",
      "legacy_alias_translation": null
    },
    "iv_true_late_pp": {
      "id": "iv_true_late_pp",
      "question": "Q2_causal_effect",
      "label": "Wahrer lokaler Teilnahmeeffekt (Complier-LATE, SUP10)",
      "population": "Einladungs-Compliers (N = 50.000)",
      "decision_time": "t0 = 0",
      "intervention": "Teilnahme an psychosozialer Beratung SUP10",
      "comparison": "Kontrafaktisch ohne Teilnahme bei identischer Einladung",
      "endpoint": "y_noncompletion_h16",
      "unit": "pp",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json",
      "json_keypath": "reference_run.ground_truth.true_treatment_late_pp",
      "scale": 1.0,
      "value": -14.2,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gilt für Compliers im Simulator, nicht für Never-Takers oder andere Förderkanäle.",
      "legacy_alias_translation": null
    },
    "iv_2sls_coverage_r100_pct": {
      "id": "iv_2sls_coverage_r100_pct",
      "question": "Q2_causal_effect",
      "label": "95 %-KI-Überdeckung 2SLS über R = 100 Seeds",
      "population": "R = 100 unabhängige Kohorten à N = 20.000",
      "decision_time": "t0 = 0",
      "intervention": "Zufällige Einladung Z -> A",
      "comparison": "Überdeckung des wahren Complier-LATE",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 100,
      "artifact_path": "outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json",
      "json_keypath": "multiseed.estimators.twosls_adjusted.coverage_95_pct",
      "scale": 1.0,
      "value": 98.0,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Gilt nur unter gültiger Ausschlussrestriktion; im Verletzungs-Stresstest bricht 2SLS systematisch weg.",
      "legacy_alias_translation": null
    },
    "ev_psych_dml_evalue_pt": {
      "id": "ev_psych_dml_evalue_pt",
      "question": "Q2_causal_effect",
      "label": "E-Value Psychosozial DML(standard) auf S01",
      "population": "Personen-Semester Welt A (R = 50 Multi-Seed)",
      "decision_time": "Semester t (laufend)",
      "intervention": "Psychosoziale Beratung in Semester t",
      "comparison": "Ohne psychosoziale Beratung in Semester t",
      "endpoint": "semester_hazard",
      "unit": "E-Value",
      "uncertainty_type": "empirical_se",
      "n_seeds": 50,
      "artifact_path": "outputs/evalues_psychosozial_v51/metrics/evalues_psychosozial_summary.json",
      "json_keypath": "psychosozial_diagnostic_verdict.dml_standard_s01_evalue_point",
      "scale": 1.0,
      "value": 1.58,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ein E-Value misst Empfindlichkeit gegen unbeobachtetes Confounding, beweist aber keine kausale Unverzerrtheit.",
      "legacy_alias_translation": null
    },
    "ev_psych_true_bounding_factor": {
      "id": "ev_psych_true_bounding_factor",
      "question": "Q2_causal_effect",
      "label": "Wahrer Confounder-Bounding-Faktor B (soziale_integration < 0,35 | X_std)",
      "population": "342.523 Personen-Semester in Welt A (N = 50.000)",
      "decision_time": "Semester t (laufend)",
      "intervention": "Latente Krisenschwelle soziale_integration < 0,35",
      "comparison": "Konditional auf allen 18 beobachtbaren standard-Kovariaten",
      "endpoint": "semester_hazard",
      "unit": "Bounding-Faktor B",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 1,
      "artifact_path": "outputs/evalues_psychosozial_v51/metrics/evalues_psychosozial_summary.json",
      "json_keypath": "psychosozial_diagnostic_verdict.true_crisis_confounder_bounding_factor",
      "scale": 1.0,
      "value": 1.1424,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Nur im Simulator messbar, da die latente soziale Integration real unbeobachtet bleibt.",
      "legacy_alias_translation": null
    },
    "gformula_std_rr": {
      "id": "gformula_std_rr",
      "question": "Q2_causal_effect",
      "label": "Parametrische 16-Sem.-g-Formula (standard, RR Welt A vs. B)",
      "population": "Vollkohorte Welt A (N = 50.000, Cluster-Bootstrap B = 12)",
      "decision_time": "t0 = 0 (16-Semester-Rollout)",
      "intervention": "Geschätztes freiwilliges 16-Semester-Regime",
      "comparison": "do(A_t = 0) für alle t = 1..16 (exakt gleicher Estimand wie Welt A/B)",
      "endpoint": "y_noncompletion_h16",
      "unit": "RR",
      "uncertainty_type": "bootstrap_ci95",
      "n_seeds": 12,
      "artifact_path": "outputs/parametric_gformula_v51/metrics/parametric_gformula_summary.json",
      "json_keypath": "modes.standard.total_regime_A_vs_B.estimated_rr",
      "scale": 1.0,
      "value": 0.9058,
      "ci_low": 0.9044,
      "ci_high": 0.9256,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Unterschätzt trotz identischen Estimands das wahre RR (0,7815) wegen fehlender latenter Zustände und kumulativer Übergangs-Fehlspezifikation.",
      "legacy_alias_translation": null
    },
    "gformula_ora_rr": {
      "id": "gformula_ora_rr",
      "question": "Q2_causal_effect",
      "label": "Parametrische 16-Sem.-g-Formula (oracle, RR Welt A vs. B)",
      "population": "Vollkohorte Welt A (N = 50.000, Cluster-Bootstrap B = 12)",
      "decision_time": "t0 = 0 (16-Semester-Rollout)",
      "intervention": "Geschätztes freiwilliges 16-Semester-Regime (mit latenten Zuständen)",
      "comparison": "do(A_t = 0) für alle t = 1..16",
      "endpoint": "y_noncompletion_h16",
      "unit": "RR",
      "uncertainty_type": "bootstrap_ci95",
      "n_seeds": 12,
      "artifact_path": "outputs/parametric_gformula_v51/metrics/parametric_gformula_summary.json",
      "json_keypath": "modes.oracle.total_regime_A_vs_B.estimated_rr",
      "scale": 1.0,
      "value": 0.8735,
      "ci_low": 0.8534,
      "ci_high": 0.8835,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Auch mit Orakel-Zuständen zeigt die Natural-Course-Drift (+7,15 pp), dass kumulative 16-Semester-Übergangsmodelle fehlspezifiziert sind.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_random_lottery": {
      "id": "pol_r50_b5_random_lottery",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Zufallslotterie",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.random_lottery.mean",
      "scale": 1.0,
      "value": 2.08,
      "ci_low": 2.02,
      "ci_high": 2.14,
      "q025": 1.73,
      "q975": 2.49,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_admin_rule_2var": {
      "id": "pol_r50_b5_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.admin_rule_2var.mean",
      "scale": 1.0,
      "value": 3.08,
      "ci_low": 2.77,
      "ci_high": 3.38,
      "q025": 1.09,
      "q975": 4.96,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_ml_risk_score": {
      "id": "pol_r50_b5_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.ml_risk_score.mean",
      "scale": 1.0,
      "value": 2.18,
      "ci_low": 1.96,
      "ci_high": 2.41,
      "q025": 1.07,
      "q975": 3.91,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_t_learner_cate": {
      "id": "pol_r50_b5_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Beobachtungs-Uplift (T-Learner)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.t_learner_cate.mean",
      "scale": 1.0,
      "value": 7.76,
      "ci_low": 7.27,
      "ci_high": 8.26,
      "q025": 5.02,
      "q975": 11.18,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_dr_aipw_cate": {
      "id": "pol_r50_b5_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Beobachtungs-Uplift (DR-AIPW)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.dr_aipw_cate.mean",
      "scale": 1.0,
      "value": 7.3,
      "ci_low": 6.74,
      "ci_high": 7.86,
      "q025": 3.31,
      "q975": 10.73,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_pilot_regime_cate": {
      "id": "pol_r50_b5_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: 50/50-Zufallspilot-Score",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.pilot_regime_cate.mean",
      "scale": 1.0,
      "value": 9.23,
      "ci_low": 8.7,
      "ci_high": 9.75,
      "q025": 5.92,
      "q975": 13.01,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_oracle_features_paired_learner": {
      "id": "pol_r50_b5_oracle_features_paired_learner",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Orakel-Feature-Lerner (latente Zustände)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.oracle_features_paired_learner.mean",
      "scale": 1.0,
      "value": 11.01,
      "ci_low": 10.54,
      "ci_high": 11.47,
      "q025": 8.62,
      "q975": 14.52,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_exante_conditional_oracle_bound": {
      "id": "pol_r50_b5_exante_conditional_oracle_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Ex-ante-MC-Referenz (nicht real beobachtbar)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean",
      "scale": 1.0,
      "value": 12.17,
      "ci_low": 11.6,
      "ci_high": 12.74,
      "q025": 8.62,
      "q975": 15.75,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_omniscient_outcome_bound": {
      "id": "pol_r50_b5_omniscient_outcome_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: Ex-post-Voraussicht (theoretisch)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 5 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean",
      "scale": 1.0,
      "value": 42.56,
      "ci_low": 41.5,
      "ci_high": 43.62,
      "q025": 35.76,
      "q975": 49.7,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_delta_dr_aipw_minus_admin_2var": {
      "id": "pol_r50_b5_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.22,
      "ci_low": 3.6,
      "ci_high": 4.84,
      "q025": 0.08,
      "q975": 7.93,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_delta_t_learner_minus_admin_2var": {
      "id": "pol_r50_b5_delta_t_learner_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: T-Learner minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.69,
      "ci_low": 4.11,
      "ci_high": 5.26,
      "q025": 0.81,
      "q975": 7.84,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_delta_pilot_regime_minus_admin_2var": {
      "id": "pol_r50_b5_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 6.15,
      "ci_low": 5.59,
      "ci_high": 6.71,
      "q025": 3.04,
      "q975": 10.59,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b5_delta_ml_risk_minus_admin": {
      "id": "pol_r50_b5_delta_ml_risk_minus_admin",
      "question": "Q3_allocation",
      "label": "Kopfzahl 5 %: ML-Risiko minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_5pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.mean",
      "scale": -1.0,
      "value": -0.89,
      "ci_low": -1.18,
      "ci_high": -0.61,
      "q025": -2.52,
      "q975": 0.72,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_h20_b5_delta_dr_aipw_minus_admin_2var": {
      "id": "pol_h20_b5_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): Stundenbudget: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 2.79,
      "ci_low": 2.15,
      "ci_high": 3.43,
      "q025": 0.7,
      "q975": 5.42,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    "pol_h20_b5_delta_pilot_regime_minus_admin_2var": {
      "id": "pol_h20_b5_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): Stundenbudget: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 3.06,
      "ci_low": 2.56,
      "ci_high": 3.57,
      "q025": 1.62,
      "q975": 5.24,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    "pol_h20_b5_admin_rule_2var": {
      "id": "pol_h20_b5_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.admin_rule_2var.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 1.08,
      "ci_low": 0.81,
      "ci_high": 1.36,
      "q025": 0.0,
      "q975": 1.99,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b5_ml_risk_score": {
      "id": "pol_h20_b5_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.ml_risk_score.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 0.68,
      "ci_low": 0.46,
      "ci_high": 0.91,
      "q025": 0.0,
      "q975": 1.63,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b5_t_learner_cate": {
      "id": "pol_h20_b5_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): T-Learner",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.t_learner_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 4.23,
      "ci_low": 3.7,
      "ci_high": 4.77,
      "q025": 2.33,
      "q975": 6.49,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b5_dr_aipw_cate": {
      "id": "pol_h20_b5_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): DR-AIPW",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.dr_aipw_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 3.87,
      "ci_low": 3.31,
      "ci_high": 4.44,
      "q025": 1.78,
      "q975": 5.59,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b5_pilot_regime_cate": {
      "id": "pol_h20_b5_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 5 % (R = 20): 50/50-Pilot",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 5 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_5pct_equiv_hours.strategies.pilot_regime_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 4.14,
      "ci_low": 3.68,
      "ci_high": 4.61,
      "q025": 2.52,
      "q975": 5.95,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_random_lottery": {
      "id": "pol_r50_b10_random_lottery",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Zufallslotterie",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.random_lottery.mean",
      "scale": 1.0,
      "value": 4.16,
      "ci_low": 4.04,
      "ci_high": 4.28,
      "q025": 3.46,
      "q975": 5.0,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_admin_rule_2var": {
      "id": "pol_r50_b10_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean",
      "scale": 1.0,
      "value": 10.72,
      "ci_low": 10.24,
      "ci_high": 11.21,
      "q025": 7.91,
      "q975": 14.01,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_ml_risk_score": {
      "id": "pol_r50_b10_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.ml_risk_score.mean",
      "scale": 1.0,
      "value": 10.08,
      "ci_low": 9.6,
      "ci_high": 10.57,
      "q025": 7.17,
      "q975": 13.62,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_t_learner_cate": {
      "id": "pol_r50_b10_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Beobachtungs-Uplift (T-Learner)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.t_learner_cate.mean",
      "scale": 1.0,
      "value": 13.46,
      "ci_low": 12.77,
      "ci_high": 14.16,
      "q025": 9.38,
      "q975": 18.37,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_dr_aipw_cate": {
      "id": "pol_r50_b10_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Beobachtungs-Uplift (DR-AIPW)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean",
      "scale": 1.0,
      "value": 13.56,
      "ci_low": 12.68,
      "ci_high": 14.44,
      "q025": 7.91,
      "q975": 18.37,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_pilot_regime_cate": {
      "id": "pol_r50_b10_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: 50/50-Zufallspilot-Score",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.pilot_regime_cate.mean",
      "scale": 1.0,
      "value": 17.51,
      "ci_low": 16.75,
      "ci_high": 18.28,
      "q025": 12.68,
      "q975": 22.9,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_oracle_features_paired_learner": {
      "id": "pol_r50_b10_oracle_features_paired_learner",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Orakel-Feature-Lerner (latente Zustände)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.oracle_features_paired_learner.mean",
      "scale": 1.0,
      "value": 19.83,
      "ci_low": 19.1,
      "ci_high": 20.55,
      "q025": 15.87,
      "q975": 25.69,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_exante_conditional_oracle_bound": {
      "id": "pol_r50_b10_exante_conditional_oracle_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Ex-ante-MC-Referenz (nicht real beobachtbar)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean",
      "scale": 1.0,
      "value": 20.6,
      "ci_low": 19.86,
      "ci_high": 21.33,
      "q025": 15.62,
      "q975": 25.18,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_omniscient_outcome_bound": {
      "id": "pol_r50_b10_omniscient_outcome_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: Ex-post-Voraussicht (theoretisch)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 10 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean",
      "scale": 1.0,
      "value": 42.66,
      "ci_low": 41.53,
      "ci_high": 43.78,
      "q025": 35.76,
      "q975": 50.55,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_delta_dr_aipw_minus_admin_2var": {
      "id": "pol_r50_b10_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 2.84,
      "ci_low": 1.91,
      "ci_high": 3.76,
      "q025": -3.59,
      "q975": 7.92,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_delta_t_learner_minus_admin_2var": {
      "id": "pol_r50_b10_delta_t_learner_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: T-Learner minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 2.74,
      "ci_low": 1.95,
      "ci_high": 3.53,
      "q025": -2.43,
      "q975": 7.62,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_delta_pilot_regime_minus_admin_2var": {
      "id": "pol_r50_b10_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 6.79,
      "ci_low": 6.0,
      "ci_high": 7.59,
      "q025": 1.95,
      "q975": 12.27,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b10_delta_ml_risk_minus_admin": {
      "id": "pol_r50_b10_delta_ml_risk_minus_admin",
      "question": "Q3_allocation",
      "label": "Kopfzahl 10 %: ML-Risiko minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.mean",
      "scale": -1.0,
      "value": -0.64,
      "ci_low": -1.04,
      "ci_high": -0.24,
      "q025": -3.16,
      "q975": 2.36,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_h20_b10_delta_dr_aipw_minus_admin_2var": {
      "id": "pol_h20_b10_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): Stundenbudget: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.51,
      "ci_low": 3.48,
      "ci_high": 5.53,
      "q025": 1.61,
      "q975": 8.65,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    "pol_h20_b10_delta_pilot_regime_minus_admin_2var": {
      "id": "pol_h20_b10_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): Stundenbudget: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.94,
      "ci_low": 4.21,
      "ci_high": 5.66,
      "q025": 2.68,
      "q975": 7.78,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    "pol_h20_b10_admin_rule_2var": {
      "id": "pol_h20_b10_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.admin_rule_2var.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 3.39,
      "ci_low": 2.96,
      "ci_high": 3.81,
      "q025": 1.97,
      "q975": 4.87,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b10_ml_risk_score": {
      "id": "pol_h20_b10_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.ml_risk_score.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 2.56,
      "ci_low": 2.04,
      "ci_high": 3.07,
      "q025": 1.08,
      "q975": 4.34,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b10_t_learner_cate": {
      "id": "pol_h20_b10_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): T-Learner",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.t_learner_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 8.07,
      "ci_low": 7.33,
      "ci_high": 8.82,
      "q025": 5.41,
      "q975": 10.64,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b10_dr_aipw_cate": {
      "id": "pol_h20_b10_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): DR-AIPW",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.dr_aipw_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 7.89,
      "ci_low": 6.96,
      "ci_high": 8.82,
      "q025": 4.85,
      "q975": 11.53,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b10_pilot_regime_cate": {
      "id": "pol_h20_b10_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 10 % (R = 20): 50/50-Pilot",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 10 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_10pct_equiv_hours.strategies.pilot_regime_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 8.33,
      "ci_low": 7.66,
      "ci_high": 8.99,
      "q025": 6.1,
      "q975": 11.01,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_random_lottery": {
      "id": "pol_r50_b15_random_lottery",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Zufallslotterie",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.random_lottery.mean",
      "scale": 1.0,
      "value": 6.23,
      "ci_low": 6.05,
      "ci_high": 6.41,
      "q025": 5.18,
      "q975": 7.49,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_admin_rule_2var": {
      "id": "pol_r50_b15_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.admin_rule_2var.mean",
      "scale": 1.0,
      "value": 19.97,
      "ci_low": 19.21,
      "ci_high": 20.74,
      "q025": 15.06,
      "q975": 25.02,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_ml_risk_score": {
      "id": "pol_r50_b15_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.ml_risk_score.mean",
      "scale": 1.0,
      "value": 19.68,
      "ci_low": 18.94,
      "ci_high": 20.43,
      "q025": 14.56,
      "q975": 24.49,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_t_learner_cate": {
      "id": "pol_r50_b15_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Beobachtungs-Uplift (T-Learner)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.t_learner_cate.mean",
      "scale": 1.0,
      "value": 17.92,
      "ci_low": 17.13,
      "ci_high": 18.7,
      "q025": 13.3,
      "q975": 23.47,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_dr_aipw_cate": {
      "id": "pol_r50_b15_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Beobachtungs-Uplift (DR-AIPW)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.dr_aipw_cate.mean",
      "scale": 1.0,
      "value": 18.79,
      "ci_low": 17.67,
      "ci_high": 19.91,
      "q025": 10.35,
      "q975": 24.47,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_pilot_regime_cate": {
      "id": "pol_r50_b15_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: 50/50-Zufallspilot-Score",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.pilot_regime_cate.mean",
      "scale": 1.0,
      "value": 23.89,
      "ci_low": 23.0,
      "ci_high": 24.78,
      "q025": 19.25,
      "q975": 29.71,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_oracle_features_paired_learner": {
      "id": "pol_r50_b15_oracle_features_paired_learner",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Orakel-Feature-Lerner (latente Zustände)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.oracle_features_paired_learner.mean",
      "scale": 1.0,
      "value": 26.95,
      "ci_low": 26.14,
      "ci_high": 27.77,
      "q025": 22.36,
      "q975": 31.57,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_exante_conditional_oracle_bound": {
      "id": "pol_r50_b15_exante_conditional_oracle_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Ex-ante-MC-Referenz (nicht real beobachtbar)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean",
      "scale": 1.0,
      "value": 26.9,
      "ci_low": 25.96,
      "ci_high": 27.84,
      "q025": 20.36,
      "q975": 32.42,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_omniscient_outcome_bound": {
      "id": "pol_r50_b15_omniscient_outcome_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: Ex-post-Voraussicht (theoretisch)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 15 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean",
      "scale": 1.0,
      "value": 42.66,
      "ci_low": 41.53,
      "ci_high": 43.78,
      "q025": 35.76,
      "q975": 50.55,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_delta_dr_aipw_minus_admin_2var": {
      "id": "pol_r50_b15_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": -1.18,
      "ci_low": -2.16,
      "ci_high": -0.2,
      "q025": -9.67,
      "q975": 3.87,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_delta_t_learner_minus_admin_2var": {
      "id": "pol_r50_b15_delta_t_learner_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: T-Learner minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean",
      "scale": 1.0,
      "value": -2.05,
      "ci_low": -2.77,
      "ci_high": -1.34,
      "q025": -7.12,
      "q975": 3.63,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_delta_pilot_regime_minus_admin_2var": {
      "id": "pol_r50_b15_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 3.92,
      "ci_low": 3.24,
      "ci_high": 4.61,
      "q025": -0.93,
      "q975": 7.26,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b15_delta_ml_risk_minus_admin": {
      "id": "pol_r50_b15_delta_ml_risk_minus_admin",
      "question": "Q3_allocation",
      "label": "Kopfzahl 15 %: ML-Risiko minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_15pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.mean",
      "scale": -1.0,
      "value": -0.29,
      "ci_low": -0.73,
      "ci_high": 0.15,
      "q025": -3.76,
      "q975": 2.53,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_h20_b15_delta_dr_aipw_minus_admin_2var": {
      "id": "pol_h20_b15_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): Stundenbudget: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 4.42,
      "ci_low": 3.38,
      "ci_high": 5.45,
      "q025": 0.53,
      "q975": 8.14,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    "pol_h20_b15_delta_pilot_regime_minus_admin_2var": {
      "id": "pol_h20_b15_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): Stundenbudget: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 5.23,
      "ci_low": 4.24,
      "ci_high": 6.21,
      "q025": 2.69,
      "q975": 9.74,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    "pol_h20_b15_admin_rule_2var": {
      "id": "pol_h20_b15_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.admin_rule_2var.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 6.76,
      "ci_low": 6.13,
      "ci_high": 7.39,
      "q025": 4.3,
      "q975": 9.04,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b15_ml_risk_score": {
      "id": "pol_h20_b15_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.ml_risk_score.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 5.51,
      "ci_low": 4.79,
      "ci_high": 6.24,
      "q025": 3.41,
      "q975": 8.16,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b15_t_learner_cate": {
      "id": "pol_h20_b15_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): T-Learner",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.t_learner_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 11.95,
      "ci_low": 10.97,
      "ci_high": 12.93,
      "q025": 8.8,
      "q975": 16.04,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b15_dr_aipw_cate": {
      "id": "pol_h20_b15_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): DR-AIPW",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.dr_aipw_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 11.17,
      "ci_low": 10.03,
      "ci_high": 12.31,
      "q025": 6.6,
      "q975": 15.11,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b15_pilot_regime_cate": {
      "id": "pol_h20_b15_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 15 % (R = 20): 50/50-Pilot",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 15 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_15pct_equiv_hours.strategies.pilot_regime_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 11.98,
      "ci_low": 10.98,
      "ci_high": 12.99,
      "q025": 8.29,
      "q975": 15.57,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_random_lottery": {
      "id": "pol_r50_b20_random_lottery",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Zufallslotterie",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.random_lottery.mean",
      "scale": 1.0,
      "value": 8.31,
      "ci_low": 8.07,
      "ci_high": 8.55,
      "q025": 6.92,
      "q975": 9.98,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_admin_rule_2var": {
      "id": "pol_r50_b20_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean",
      "scale": 1.0,
      "value": 27.45,
      "ci_low": 26.58,
      "ci_high": 28.31,
      "q025": 22.17,
      "q975": 33.61,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_ml_risk_score": {
      "id": "pol_r50_b20_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean",
      "scale": 1.0,
      "value": 26.65,
      "ci_low": 25.77,
      "ci_high": 27.52,
      "q025": 20.97,
      "q975": 33.37,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_t_learner_cate": {
      "id": "pol_r50_b20_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Beobachtungs-Uplift (T-Learner)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.t_learner_cate.mean",
      "scale": 1.0,
      "value": 21.06,
      "ci_low": 20.2,
      "ci_high": 21.92,
      "q025": 16.14,
      "q975": 26.44,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_dr_aipw_cate": {
      "id": "pol_r50_b20_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Beobachtungs-Uplift (DR-AIPW)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean",
      "scale": 1.0,
      "value": 22.86,
      "ci_low": 21.61,
      "ci_high": 24.11,
      "q025": 12.17,
      "q975": 29.47,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_pilot_regime_cate": {
      "id": "pol_r50_b20_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: 50/50-Zufallspilot-Score",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.pilot_regime_cate.mean",
      "scale": 1.0,
      "value": 28.75,
      "ci_low": 27.72,
      "ci_high": 29.79,
      "q025": 22.05,
      "q975": 35.1,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_oracle_features_paired_learner": {
      "id": "pol_r50_b20_oracle_features_paired_learner",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Orakel-Feature-Lerner (latente Zustände)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.oracle_features_paired_learner.mean",
      "scale": 1.0,
      "value": 32.21,
      "ci_low": 31.19,
      "ci_high": 33.23,
      "q025": 25.97,
      "q975": 38.55,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_exante_conditional_oracle_bound": {
      "id": "pol_r50_b20_exante_conditional_oracle_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Ex-ante-MC-Referenz (nicht real beobachtbar)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean",
      "scale": 1.0,
      "value": 31.09,
      "ci_low": 30.02,
      "ci_high": 32.15,
      "q025": 24.49,
      "q975": 37.93,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_omniscient_outcome_bound": {
      "id": "pol_r50_b20_omniscient_outcome_bound",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: Ex-post-Voraussicht (theoretisch)",
      "population": "Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Vergabe von 20 % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean",
      "scale": 1.0,
      "value": 42.66,
      "ci_low": 41.53,
      "ci_high": 43.78,
      "q025": 35.76,
      "q975": 50.55,
      "what_not_to_conclude": "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_delta_dr_aipw_minus_admin_2var": {
      "id": "pol_r50_b20_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": -4.59,
      "ci_low": -5.7,
      "ci_high": -3.48,
      "q025": -15.96,
      "q975": 0.36,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_delta_t_learner_minus_admin_2var": {
      "id": "pol_r50_b20_delta_t_learner_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: T-Learner minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean",
      "scale": 1.0,
      "value": -6.39,
      "ci_low": -7.08,
      "ci_high": -5.69,
      "q025": -11.07,
      "q975": -2.61,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_delta_pilot_regime_minus_admin_2var": {
      "id": "pol_r50_b20_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 1.3,
      "ci_low": 0.76,
      "ci_high": 1.85,
      "q025": -1.8,
      "q975": 5.24,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_r50_b20_delta_ml_risk_minus_admin": {
      "id": "pol_r50_b20_delta_ml_risk_minus_admin",
      "question": "Q3_allocation",
      "label": "Kopfzahl 20 %: ML-Risiko minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget ab Sem. 3",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 50,
      "artifact_path": "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json",
      "json_keypath": "policy_t2_multi_budget_R50_summary.budget_20pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.mean",
      "scale": -1.0,
      "value": -0.8,
      "ci_low": -1.23,
      "ci_high": -0.37,
      "q025": -4.46,
      "q975": 1.72,
      "what_not_to_conclude": "Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
      "legacy_alias_translation": null
    },
    "pol_h20_b20_delta_dr_aipw_minus_admin_2var": {
      "id": "pol_h20_b20_delta_dr_aipw_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): Stundenbudget: DR-AIPW minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 5.01,
      "ci_low": 3.91,
      "ci_high": 6.1,
      "q025": 0.87,
      "q975": 8.49,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    "pol_h20_b20_delta_pilot_regime_minus_admin_2var": {
      "id": "pol_h20_b20_delta_pilot_regime_minus_admin_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): Stundenbudget: 50/50-Pilot minus 2-Var.-Regel",
      "population": "Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent (nur Trainingsdaten)",
      "comparison": "Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean",
      "scale": 1.0,
      "value": 6.07,
      "ci_low": 5.02,
      "ci_high": 7.12,
      "q025": 2.31,
      "q975": 10.11,
      "what_not_to_conclude": "Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
      "legacy_alias_translation": null
    },
    "pol_h20_b20_admin_rule_2var": {
      "id": "pol_h20_b20_admin_rule_2var",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): 2-Variablen-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.admin_rule_2var.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 9.91,
      "ci_low": 9.06,
      "ci_high": 10.76,
      "q025": 6.29,
      "q975": 12.26,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b20_ml_risk_score": {
      "id": "pol_h20_b20_ml_risk_score",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): ML-Risikoscore",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.ml_risk_score.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 9.59,
      "ci_low": 8.79,
      "ci_high": 10.38,
      "q025": 6.27,
      "q975": 12.61,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b20_t_learner_cate": {
      "id": "pol_h20_b20_t_learner_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): T-Learner",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.t_learner_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 15.48,
      "ci_low": 14.23,
      "ci_high": 16.73,
      "q025": 11.66,
      "q975": 21.11,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b20_dr_aipw_cate": {
      "id": "pol_h20_b20_dr_aipw_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): DR-AIPW",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.dr_aipw_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 14.92,
      "ci_low": 13.77,
      "ci_high": 16.07,
      "q025": 10.96,
      "q975": 18.9,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "pol_h20_b20_pilot_regime_cate": {
      "id": "pol_h20_b20_pilot_regime_cate",
      "question": "Q3_allocation",
      "label": "Stundenäquivalent 20 % (R = 20): 50/50-Pilot",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "Prospektives 20 %-Stundenäquivalent",
      "comparison": "Abschalten ab Sem. 3 (Welt B_t2)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json",
      "json_keypath": "budgets.budget_20pct_equiv_hours.strategies.pilot_regime_cate.prevented_per_1000_eligible.mean",
      "scale": 1.0,
      "value": 15.98,
      "ci_low": 14.81,
      "ci_high": 17.15,
      "q025": 11.67,
      "q975": 20.21,
      "what_not_to_conclude": "Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
      "legacy_alias_translation": null
    },
    "knap_n_proven_optimal": {
      "id": "knap_n_proven_optimal",
      "question": "Q3_allocation",
      "label": "0/1-Knapsack: Direkt bewiesen optimale Lösungen (HiGHS)",
      "population": "20 Seeds × 14 Knapsack-Probleme = 280 Lösungen",
      "decision_time": "t0 = 2 (Stundenbudget-Allokation)",
      "intervention": "Exakter 0/1-Knapsack unter prospektivem Stundenbudget",
      "comparison": "Strict-Vertrag (allow_suboptimal = False)",
      "endpoint": "solver_contract",
      "unit": "Lösungen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/knapsack_and_cost_stress_v51/metrics/knapsack_cost_stress_summary.json",
      "json_keypath": "knapsack_solver_contract.n_proven_optimal",
      "scale": 1.0,
      "value": 280,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Optimalität gilt für die geschätzten Scores und geschätzten Stunden, nicht für unbekannte wahre Einzelschicksale.",
      "legacy_alias_translation": null
    },
    "knap_total_solves": {
      "id": "knap_total_solves",
      "question": "Q3_allocation",
      "label": "0/1-Knapsack: Gesamtzahl gelöster Instanzen",
      "population": "20 Seeds × 14 Knapsack-Probleme",
      "decision_time": "t0 = 2",
      "intervention": "HiGHS MILP",
      "comparison": "Gesamtzahl",
      "endpoint": "solver_contract",
      "unit": "Lösungen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/knapsack_and_cost_stress_v51/metrics/knapsack_cost_stress_summary.json",
      "json_keypath": "knapsack_solver_contract.total_knapsack_solves",
      "scale": 1.0,
      "value": 280,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüfgröße der numerischen Optimierung, keine Qualitätsaussage über das zugrundeliegende Uplift-Modell.",
      "legacy_alias_translation": null
    },
    "knap_n_repaired_solves": {
      "id": "knap_n_repaired_solves",
      "question": "Q3_allocation",
      "label": "0/1-Knapsack: Notwendige Gleitkomma-Reparaturen",
      "population": "20 Seeds × 14 Knapsack-Probleme",
      "decision_time": "t0 = 2",
      "intervention": "Strict-Modus mit verschärfter Neulösung statt stiller Reparatur",
      "comparison": "Anzahl Reparaturen",
      "endpoint": "solver_contract",
      "unit": "Lösungen",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/knapsack_and_cost_stress_v51/metrics/knapsack_cost_stress_summary.json",
      "json_keypath": "knapsack_solver_contract.n_repaired_solves",
      "scale": 1.0,
      "value": 0,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Null Reparaturen garantieren Einhaltung der geschätzten Stundengrenze, nicht der später realisierten Beratungsstunden.",
      "legacy_alias_translation": null
    },
    "crowd_full_eff100": {
      "id": "crowd_full_eff100",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 1,00): Vollzugang verhinderte Nicht-Abschlüsse",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang ab Sem. 3 ohne Kapazitäts-Dämpfung (f = 1,00)",
      "comparison": "Welt B_t2 (ab Sem. 3 abgeschaltet)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_100pct.full_access_prevented_per_1000.mean",
      "scale": 1.0,
      "value": 42.14,
      "ci_low": 40.26,
      "ci_high": 44.02,
      "q025": 34.79,
      "q975": 47.6,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    "crowd_full_eff050": {
      "id": "crowd_full_eff050",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,50): Vollzugang bei halbierter Wirksamkeit",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang ab Sem. 3 mit halbierter Wirksamkeit (f = 0,50)",
      "comparison": "Welt B_t2",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_050pct.full_access_prevented_per_1000.mean",
      "scale": 1.0,
      "value": 23.02,
      "ci_low": 21.46,
      "ci_high": 24.57,
      "q025": 18.05,
      "q975": 28.67,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    "crowd_full_eff020": {
      "id": "crowd_full_eff020",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,20): Vollzugang bei starker Überfüllung",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang ab Sem. 3 bei 20 % Restwirksamkeit (f = 0,20)",
      "comparison": "Welt B_t2",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_020pct.full_access_prevented_per_1000.mean",
      "scale": 1.0,
      "value": 7.16,
      "ci_low": 6.19,
      "ci_high": 8.13,
      "q025": 3.23,
      "q975": 10.82,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    "crowd_hurt_eff100": {
      "id": "crowd_hurt_eff100",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 1,00): Durch Zeitüberlastung Geschädigte (Hurt)",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang ohne Dämpfung (f = 1,00)",
      "comparison": "Welt B_t2 (Anteil mit g_i = −1)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Geschädigte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.mean",
      "scale": 1.0,
      "value": 1.1,
      "ci_low": 0.85,
      "ci_high": 1.35,
      "q025": 0.36,
      "q975": 2.0,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    "crowd_hurt_eff020": {
      "id": "crowd_hurt_eff020",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,20): Geschädigte bei starker Überfüllung (Hurt)",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "100 %-Angebotszugang bei 20 % Restwirksamkeit (f = 0,20, fixe Zeitkosten)",
      "comparison": "Welt B_t2 (Anteil mit g_i = −1)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Geschädigte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.mean",
      "scale": 1.0,
      "value": 3.82,
      "ci_low": 3.24,
      "ci_high": 4.41,
      "q025": 1.42,
      "q975": 5.96,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    "crowd_b10_eff050_dr_minus_admin": {
      "id": "crowd_b10_eff050_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,50, 10 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget bei halbierter Förderwirkung (f = 0,50)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_050pct.budget_10pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 2.71,
      "ci_low": 1.59,
      "ci_high": 3.82,
      "q025": -1.48,
      "q975": 6.17,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    "crowd_b10_eff020_dr_minus_admin": {
      "id": "crowd_b10_eff020_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil A (f = 0,20, 10 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 % Kopfzahlbudget bei 20 % Restwirksamkeit (f = 0,20)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 0.99,
      "ci_low": 0.27,
      "ci_high": 1.71,
      "q025": -1.63,
      "q975": 3.45,
      "what_not_to_conclude": "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis.",
      "legacy_alias_translation": null
    },
    "crowd_g10_b5_pilot": {
      "id": "crowd_g10_b5_pilot",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 1,0, 5 % Budget): 50/50-Pilot (Maximum)",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "5 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
      "comparison": "Welt B_t2",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.mean",
      "scale": 1.0,
      "value": 9.17,
      "ci_low": 8.02,
      "ci_high": 10.33,
      "q025": 5.55,
      "q975": 12.29,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    "crowd_g10_b20_pilot": {
      "id": "crowd_g10_b20_pilot",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 1,0, 20 % Budget): 50/50-Pilot (Abfall durch Überfüllung)",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
      "comparison": "Welt B_t2",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.mean",
      "scale": 1.0,
      "value": 7.09,
      "ci_low": 6.24,
      "ci_high": 7.94,
      "q025": 3.9,
      "q975": 10.27,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    "crowd_g05_b15_dr_minus_admin": {
      "id": "crowd_g05_b15_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 0,5, 15 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget unter moderater endogener Überfüllung (γ = 0,5)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 2.11,
      "ci_low": 1.33,
      "ci_high": 2.88,
      "q025": -0.23,
      "q975": 5.53,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    "crowd_g10_b15_dr_minus_admin": {
      "id": "crowd_g10_b15_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 1,0, 15 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "15 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 1.88,
      "ci_low": 1.23,
      "ci_high": 2.53,
      "q025": 0.23,
      "q975": 4.67,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    "crowd_g10_b20_dr_minus_admin": {
      "id": "crowd_g10_b20_dr_minus_admin",
      "question": "Q3_allocation",
      "label": "Crowding Teil B (γ = 1,0, 20 % Budget): DR-AIPW minus 2-Var.-Regel",
      "population": "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "20 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
      "comparison": "Gepaarte Differenz gegen 2-Variablen-Regel",
      "endpoint": "y_noncompletion_h16",
      "unit": "Δ pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95_and_cohort_quantiles",
      "n_seeds": 20,
      "artifact_path": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "json_keypath": "endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.mean",
      "scale": 1.0,
      "value": 0.5,
      "ci_low": -0.01,
      "ci_high": 1.02,
      "q025": -1.72,
      "q975": 2.15,
      "what_not_to_conclude": "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt.",
      "legacy_alias_translation": null
    },
    "ope_b10_dr_true": {
      "id": "ope_b10_dr_true",
      "question": "Q3_allocation",
      "label": "OPE (10 %): Wahrer kontrafaktischer Wert DR-AIPW (R = 20)",
      "population": "Evaluationskohorten (40 %-Split, R = 20 Seeds à N = 20.000)",
      "decision_time": "t0 = 2 (Ende Semester 2)",
      "intervention": "10 %-Kopfzahlvergabe nach DR-AIPW",
      "comparison": "Welt A vs. Welt B_t2 (unbeobachtete Referenz)",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "mean_ci95",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.mean",
      "scale": 1.0,
      "value": 12.98,
      "ci_low": 11.75,
      "ci_high": 14.21,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    "ope_b10_dr_obs_est": {
      "id": "ope_b10_dr_obs_est",
      "question": "Q3_allocation",
      "label": "OPE (10 %): Beobachtungs-DR-OPE auf Welt A (ohne Pilot)",
      "population": "Beobachtungswelt A ohne Parallelwelten (R = 20)",
      "decision_time": "t0 = 2",
      "intervention": "10 %-Kopfzahlvergabe nach DR-AIPW (geschätzt aus A_s3)",
      "comparison": "Gegen wahren kontrafaktischen Wert",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "empirical_se",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.mean_est",
      "scale": 1.0,
      "value": 5.65,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    "ope_b10_dr_pilot_est": {
      "id": "ope_b10_dr_pilot_est",
      "question": "Q3_allocation",
      "label": "OPE (10 %): 50/50-Pilot DR-OPE (1 beobachteter Ausgang je Person)",
      "population": "Randomisierter 50/50-Evaluationspilot ohne Parallelwelten (R = 20)",
      "decision_time": "t0 = 2",
      "intervention": "10 %-Kopfzahlvergabe nach DR-AIPW",
      "comparison": "Gegen wahren kontrafaktischen Wert",
      "endpoint": "y_noncompletion_h16",
      "unit": "Verhinderte pro 1.000 Berechtigte",
      "uncertainty_type": "empirical_se",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.mean_est",
      "scale": 1.0,
      "value": 12.57,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    "ope_b10_dr_pilot_cov_pct": {
      "id": "ope_b10_dr_pilot_cov_pct",
      "question": "Q3_allocation",
      "label": "OPE (10 %): 95 %-KI-Überdeckung von 50/50-Pilot DR-OPE",
      "population": "R = 20 Evaluationspiloten",
      "decision_time": "t0 = 2",
      "intervention": "50/50-Pilot DR-OPE",
      "comparison": "Anteil 95 %-KIs, die die wahre Wirkung einschließen",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.coverage_95_pct",
      "scale": 1.0,
      "value": 100.0,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    "ope_b10_dr_pilot_varred_pct": {
      "id": "ope_b10_dr_pilot_varred_pct",
      "question": "Q3_allocation",
      "label": "OPE (10 %): Varianzreduktion Pilot DR-OPE vs. Pilot IPW",
      "population": "R = 20 Evaluationspiloten",
      "decision_time": "t0 = 2",
      "intervention": "Cross-Fitted Outcome-Modell in DR-OPE vs. reines IPW",
      "comparison": "Relative Reduktion der Schätzvarianz",
      "endpoint": "y_noncompletion_h16",
      "unit": "%",
      "uncertainty_type": "none_deterministic_cohort",
      "n_seeds": 20,
      "artifact_path": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "json_keypath": "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct",
      "scale": 1.0,
      "value": 66.3,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt.",
      "legacy_alias_translation": null
    },
    "oulad_full_xgb_roc_auc": {
      "id": "oulad_full_xgb_roc_auc",
      "question": "Q1_risk",
      "label": "OULAD Realdaten (Tag 60, mit Noten): XGBoost ROC-AUC",
      "population": "Open University Kursbelegungen aktiv nach Tag 60 (5-Fold GroupKFold nach Studierendem)",
      "decision_time": "Tag 60 (erste ~9 Kurswochen)",
      "intervention": "Keine Intervention (reine Beobachtungsprognose)",
      "comparison": "XGBoost vs. PyTorch Weekly GRU",
      "endpoint": "oulad_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_grouped",
      "n_seeds": 5,
      "artifact_path": "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json",
      "json_keypath": "scopes.full_with_scores.xgboost.roc_auc",
      "scale": 1.0,
      "value": 0.8424,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ankert ausschließlich die Prognose-, Sequenz- und Kalibrierungsfrage (Q1) auf realen Längsschnittdaten (Open University, CC BY 4.0); enthält keine Fördermaßnahmen oder Potential Outcomes.",
      "legacy_alias_translation": null
    },
    "oulad_full_gru_roc_auc": {
      "id": "oulad_full_gru_roc_auc",
      "question": "Q1_risk",
      "label": "OULAD Realdaten (Tag 60, mit Noten): PyTorch Weekly GRU ROC-AUC",
      "population": "Open University Kursbelegungen aktiv nach Tag 60",
      "decision_time": "Tag 60 (10-Wochen-Sequenz)",
      "intervention": "Keine Intervention",
      "comparison": "PyTorch Weekly GRU vs. XGBoost",
      "endpoint": "oulad_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_grouped",
      "n_seeds": 5,
      "artifact_path": "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json",
      "json_keypath": "scopes.full_with_scores.pytorch_weekly_gru.roc_auc",
      "scale": 1.0,
      "value": 0.8393,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ankert ausschließlich die Prognose-, Sequenz- und Kalibrierungsfrage (Q1) auf realen Längsschnittdaten (Open University, CC BY 4.0); enthält keine Fördermaßnahmen oder Potential Outcomes.",
      "legacy_alias_translation": null
    },
    "oulad_blind_xgb_roc_auc": {
      "id": "oulad_blind_xgb_roc_auc",
      "question": "Q1_risk",
      "label": "OULAD Realdaten (ohne Noten / gradeblind): XGBoost ROC-AUC",
      "population": "Open University Kursbelegungen aktiv nach Tag 60 (nur Klick-/Abgabemuster)",
      "decision_time": "Tag 60",
      "intervention": "Keine Intervention",
      "comparison": "XGBoost vs. PyTorch Weekly GRU ohne Punktzahlen",
      "endpoint": "oulad_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_grouped",
      "n_seeds": 5,
      "artifact_path": "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json",
      "json_keypath": "scopes.gradeblind_activity_only.xgboost.roc_auc",
      "scale": 1.0,
      "value": 0.8117,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ankert ausschließlich die Prognose-, Sequenz- und Kalibrierungsfrage (Q1) auf realen Längsschnittdaten (Open University, CC BY 4.0); enthält keine Fördermaßnahmen oder Potential Outcomes.",
      "legacy_alias_translation": null
    },
    "oulad_blind_gru_roc_auc": {
      "id": "oulad_blind_gru_roc_auc",
      "question": "Q1_risk",
      "label": "OULAD Realdaten (ohne Noten / gradeblind): PyTorch Weekly GRU ROC-AUC",
      "population": "Open University Kursbelegungen aktiv nach Tag 60 (10-Wochen-Klicksequenz)",
      "decision_time": "Tag 60",
      "intervention": "Keine Intervention",
      "comparison": "PyTorch Weekly GRU vs. XGBoost ohne Punktzahlen",
      "endpoint": "oulad_y_noncompletion",
      "unit": "ROC-AUC",
      "uncertainty_type": "cv_5fold_grouped",
      "n_seeds": 5,
      "artifact_path": "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json",
      "json_keypath": "scopes.gradeblind_activity_only.pytorch_weekly_gru.roc_auc",
      "scale": 1.0,
      "value": 0.8047,
      "ci_low": null,
      "ci_high": null,
      "q025": null,
      "q975": null,
      "what_not_to_conclude": "Ankert ausschließlich die Prognose-, Sequenz- und Kalibrierungsfrage (Q1) auf realen Längsschnittdaten (Open University, CC BY 4.0); enthält keine Fördermaßnahmen oder Potential Outcomes.",
      "legacy_alias_translation": null
    }
  },
  "structured_views": {
    "uci_calibration": {
      "source_artifact": "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json",
      "n_students": 4424,
      "three_state": {
        "n_total": 4424,
        "graduate": {
          "n": 2209,
          "pct": 49.93
        },
        "dropout": {
          "n": 1421,
          "pct": 32.12
        },
        "enrolled": {
          "n": 794,
          "pct": 17.95
        },
        "y_noncompletion_pct": 50.07,
        "y_observed_dropout_pct": 32.12,
        "sum_check_ok": true
      },
      "y_noncompletion": {
        "definition": "Target != 'Graduate' (Dropout + Enrolled vs. Graduate; direktes Analogon zu y_noncompletion_h16)",
        "academic_only_s12": {
          "admin_rule_2var_academic": {
            "label": "2-Variablen-Regel (offene + fehlende Sem.-1/2-Module)",
            "scope": "academic_only_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 2,
            "roc_auc": 0.8943,
            "roc_auc_cv_sd": 0.0087,
            "pr_auc_event": 0.9144,
            "pr_auc_event_cv_sd": 0.0085,
            "pr_auc_negative_class": 0.8527,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.1258,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.4969,
            "brier_skill_score_cv_sd": 0.0288,
            "ece_10bin": 0.04,
            "mean_predicted_risk": 0.5006,
            "balanced_accuracy": 0.829,
            "f1_score": 0.8182,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 441,
                "precision_pct": 99.77,
                "recall_capture_pct": 19.91,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 99.68,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 883,
                "precision_pct": 99.77,
                "recall_capture_pct": 39.86,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 199.59,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 463,
                "mean_pred": 0.0557,
                "obs_rate": 0.1123
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 809,
                "mean_pred": 0.162,
                "obs_rate": 0.1347
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 705,
                "mean_pred": 0.2514,
                "obs_rate": 0.1986
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 147,
                "mean_pred": 0.3319,
                "obs_rate": 0.3605
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 352,
                "mean_pred": 0.4272,
                "obs_rate": 0.4489
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 230,
                "mean_pred": 0.5745,
                "obs_rate": 0.6304
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 90,
                "mean_pred": 0.6247,
                "obs_rate": 0.6889
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 212,
                "mean_pred": 0.739,
                "obs_rate": 0.816
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 371,
                "mean_pred": 0.8413,
                "obs_rate": 0.7628
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1045,
                "mean_pred": 0.9803,
                "obs_rate": 0.9952
              }
            ],
            "fit_time_s": 0.04
          },
          "logistic_regression": {
            "label": "Logistische Regression (L2)",
            "scope": "academic_only_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 14,
            "roc_auc": 0.9097,
            "roc_auc_cv_sd": 0.0063,
            "pr_auc_event": 0.9249,
            "pr_auc_event_cv_sd": 0.0089,
            "pr_auc_negative_class": 0.8862,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.1168,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.5326,
            "brier_skill_score_cv_sd": 0.0262,
            "ece_10bin": 0.0161,
            "mean_predicted_risk": 0.5003,
            "balanced_accuracy": 0.8335,
            "f1_score": 0.8274,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 440,
                "precision_pct": 99.55,
                "recall_capture_pct": 19.86,
                "lift_vs_random": 1.988,
                "events_per_1000_cohort": 99.46,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 881,
                "precision_pct": 99.55,
                "recall_capture_pct": 39.77,
                "lift_vs_random": 1.988,
                "events_per_1000_cohort": 199.14,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 564,
                "mean_pred": 0.0639,
                "obs_rate": 0.0798
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 965,
                "mean_pred": 0.141,
                "obs_rate": 0.1223
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 418,
                "mean_pred": 0.2465,
                "obs_rate": 0.2656
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 222,
                "mean_pred": 0.3478,
                "obs_rate": 0.3559
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 199,
                "mean_pred": 0.4489,
                "obs_rate": 0.4774
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 194,
                "mean_pred": 0.5541,
                "obs_rate": 0.5155
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 299,
                "mean_pred": 0.6438,
                "obs_rate": 0.6589
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 166,
                "mean_pred": 0.7443,
                "obs_rate": 0.747
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 199,
                "mean_pred": 0.8551,
                "obs_rate": 0.809
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1198,
                "mean_pred": 0.9832,
                "obs_rate": 0.9891
              }
            ],
            "fit_time_s": 0.09
          },
          "hist_gbdt": {
            "label": "HistGradientBoosting (GBDT)",
            "scope": "academic_only_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 14,
            "roc_auc": 0.9128,
            "roc_auc_cv_sd": 0.0074,
            "pr_auc_event": 0.9284,
            "pr_auc_event_cv_sd": 0.0071,
            "pr_auc_negative_class": 0.887,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.1159,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.5364,
            "brier_skill_score_cv_sd": 0.0284,
            "ece_10bin": 0.0225,
            "mean_predicted_risk": 0.4982,
            "balanced_accuracy": 0.8335,
            "f1_score": 0.8263,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 441,
                "precision_pct": 99.77,
                "recall_capture_pct": 19.91,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 99.68,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 881,
                "precision_pct": 99.55,
                "recall_capture_pct": 39.77,
                "lift_vs_random": 1.988,
                "events_per_1000_cohort": 199.14,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 966,
                "mean_pred": 0.0563,
                "obs_rate": 0.0807
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 649,
                "mean_pred": 0.1404,
                "obs_rate": 0.1541
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 317,
                "mean_pred": 0.2476,
                "obs_rate": 0.2524
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 257,
                "mean_pred": 0.3492,
                "obs_rate": 0.4086
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 207,
                "mean_pred": 0.4498,
                "obs_rate": 0.4783
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 173,
                "mean_pred": 0.5488,
                "obs_rate": 0.5202
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 174,
                "mean_pred": 0.6504,
                "obs_rate": 0.6092
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 172,
                "mean_pred": 0.75,
                "obs_rate": 0.6802
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 178,
                "mean_pred": 0.8521,
                "obs_rate": 0.809
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1331,
                "mean_pred": 0.9831,
                "obs_rate": 0.9737
              }
            ],
            "fit_time_s": 3.76
          },
          "xgboost": {
            "label": "XGBoost (Tabular)",
            "scope": "academic_only_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 14,
            "roc_auc": 0.9157,
            "roc_auc_cv_sd": 0.0072,
            "pr_auc_event": 0.931,
            "pr_auc_event_cv_sd": 0.0074,
            "pr_auc_negative_class": 0.8901,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.1136,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.5456,
            "brier_skill_score_cv_sd": 0.0308,
            "ece_10bin": 0.0144,
            "mean_predicted_risk": 0.4994,
            "balanced_accuracy": 0.8407,
            "f1_score": 0.8343,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 442,
                "precision_pct": 100.0,
                "recall_capture_pct": 19.95,
                "lift_vs_random": 1.997,
                "events_per_1000_cohort": 99.91,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 883,
                "precision_pct": 99.77,
                "recall_capture_pct": 39.86,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 199.59,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 913,
                "mean_pred": 0.062,
                "obs_rate": 0.0756
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 672,
                "mean_pred": 0.1409,
                "obs_rate": 0.1369
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 316,
                "mean_pred": 0.2454,
                "obs_rate": 0.2975
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 271,
                "mean_pred": 0.348,
                "obs_rate": 0.3321
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 212,
                "mean_pred": 0.451,
                "obs_rate": 0.4481
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 191,
                "mean_pred": 0.5504,
                "obs_rate": 0.5707
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 187,
                "mean_pred": 0.6496,
                "obs_rate": 0.6257
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 187,
                "mean_pred": 0.7537,
                "obs_rate": 0.7326
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 198,
                "mean_pred": 0.8535,
                "obs_rate": 0.7879
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1277,
                "mean_pred": 0.9821,
                "obs_rate": 0.9836
              }
            ],
            "fit_time_s": 2.38
          },
          "mlp_tabular": {
            "label": "Tabular-MLP (64-32, Early Stopping)",
            "scope": "academic_only_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 14,
            "roc_auc": 0.9091,
            "roc_auc_cv_sd": 0.0075,
            "pr_auc_event": 0.9252,
            "pr_auc_event_cv_sd": 0.0066,
            "pr_auc_negative_class": 0.884,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.1184,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.5262,
            "brier_skill_score_cv_sd": 0.0262,
            "ece_10bin": 0.0128,
            "mean_predicted_risk": 0.4978,
            "balanced_accuracy": 0.8332,
            "f1_score": 0.8274,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 442,
                "precision_pct": 100.0,
                "recall_capture_pct": 19.95,
                "lift_vs_random": 1.997,
                "events_per_1000_cohort": 99.91,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 883,
                "precision_pct": 99.77,
                "recall_capture_pct": 39.86,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 199.59,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 676,
                "mean_pred": 0.072,
                "obs_rate": 0.074
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 849,
                "mean_pred": 0.1413,
                "obs_rate": 0.1307
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 381,
                "mean_pred": 0.2431,
                "obs_rate": 0.2782
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 215,
                "mean_pred": 0.3485,
                "obs_rate": 0.3488
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 242,
                "mean_pred": 0.4471,
                "obs_rate": 0.4298
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 227,
                "mean_pred": 0.5482,
                "obs_rate": 0.5419
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 223,
                "mean_pred": 0.6512,
                "obs_rate": 0.6682
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 228,
                "mean_pred": 0.75,
                "obs_rate": 0.7412
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 277,
                "mean_pred": 0.8498,
                "obs_rate": 0.8303
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1106,
                "mean_pred": 0.9781,
                "obs_rate": 0.9928
              }
            ],
            "fit_time_s": 1.63
          }
        },
        "full_tabular_s12": {
          "admin_rule_2var_academic": {
            "label": "2-Variablen-Regel (offene + fehlende Sem.-1/2-Module)",
            "scope": "full_tabular_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 2,
            "roc_auc": 0.8943,
            "roc_auc_cv_sd": 0.0087,
            "pr_auc_event": 0.9144,
            "pr_auc_event_cv_sd": 0.0085,
            "pr_auc_negative_class": 0.8527,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.1258,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.4969,
            "brier_skill_score_cv_sd": 0.0288,
            "ece_10bin": 0.04,
            "mean_predicted_risk": 0.5006,
            "balanced_accuracy": 0.829,
            "f1_score": 0.8182,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 441,
                "precision_pct": 99.77,
                "recall_capture_pct": 19.91,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 99.68,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 883,
                "precision_pct": 99.77,
                "recall_capture_pct": 39.86,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 199.59,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 463,
                "mean_pred": 0.0557,
                "obs_rate": 0.1123
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 809,
                "mean_pred": 0.162,
                "obs_rate": 0.1347
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 705,
                "mean_pred": 0.2514,
                "obs_rate": 0.1986
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 147,
                "mean_pred": 0.3319,
                "obs_rate": 0.3605
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 352,
                "mean_pred": 0.4272,
                "obs_rate": 0.4489
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 230,
                "mean_pred": 0.5745,
                "obs_rate": 0.6304
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 90,
                "mean_pred": 0.6247,
                "obs_rate": 0.6889
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 212,
                "mean_pred": 0.739,
                "obs_rate": 0.816
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 371,
                "mean_pred": 0.8413,
                "obs_rate": 0.7628
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1045,
                "mean_pred": 0.9803,
                "obs_rate": 0.9952
              }
            ],
            "fit_time_s": 0.04
          },
          "logistic_regression": {
            "label": "Logistische Regression (L2)",
            "scope": "full_tabular_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 36,
            "roc_auc": 0.9244,
            "roc_auc_cv_sd": 0.008,
            "pr_auc_event": 0.9377,
            "pr_auc_event_cv_sd": 0.0077,
            "pr_auc_negative_class": 0.9055,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.106,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.576,
            "brier_skill_score_cv_sd": 0.0275,
            "ece_10bin": 0.0124,
            "mean_predicted_risk": 0.5008,
            "balanced_accuracy": 0.8538,
            "f1_score": 0.8489,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 441,
                "precision_pct": 99.77,
                "recall_capture_pct": 19.91,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 99.68,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 882,
                "precision_pct": 99.66,
                "recall_capture_pct": 39.82,
                "lift_vs_random": 1.991,
                "events_per_1000_cohort": 199.37,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1056,
                "mean_pred": 0.0528,
                "obs_rate": 0.071
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 551,
                "mean_pred": 0.1448,
                "obs_rate": 0.1452
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 321,
                "mean_pred": 0.2483,
                "obs_rate": 0.2461
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 230,
                "mean_pred": 0.3456,
                "obs_rate": 0.3652
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 200,
                "mean_pred": 0.4501,
                "obs_rate": 0.4
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 192,
                "mean_pred": 0.5484,
                "obs_rate": 0.5573
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 170,
                "mean_pred": 0.6507,
                "obs_rate": 0.6588
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 160,
                "mean_pred": 0.7506,
                "obs_rate": 0.7063
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 193,
                "mean_pred": 0.8499,
                "obs_rate": 0.829
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1351,
                "mean_pred": 0.9851,
                "obs_rate": 0.9808
              }
            ],
            "fit_time_s": 0.41
          },
          "hist_gbdt": {
            "label": "HistGradientBoosting (GBDT)",
            "scope": "full_tabular_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 36,
            "roc_auc": 0.9284,
            "roc_auc_cv_sd": 0.0082,
            "pr_auc_event": 0.9412,
            "pr_auc_event_cv_sd": 0.0063,
            "pr_auc_negative_class": 0.9096,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.104,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.584,
            "brier_skill_score_cv_sd": 0.0279,
            "ece_10bin": 0.0188,
            "mean_predicted_risk": 0.4992,
            "balanced_accuracy": 0.854,
            "f1_score": 0.8484,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 442,
                "precision_pct": 100.0,
                "recall_capture_pct": 19.95,
                "lift_vs_random": 1.997,
                "events_per_1000_cohort": 99.91,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 883,
                "precision_pct": 99.77,
                "recall_capture_pct": 39.86,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 199.59,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1143,
                "mean_pred": 0.0488,
                "obs_rate": 0.0709
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 529,
                "mean_pred": 0.1441,
                "obs_rate": 0.1512
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 313,
                "mean_pred": 0.2464,
                "obs_rate": 0.2748
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 222,
                "mean_pred": 0.3465,
                "obs_rate": 0.3559
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 172,
                "mean_pred": 0.4479,
                "obs_rate": 0.4767
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 134,
                "mean_pred": 0.5514,
                "obs_rate": 0.5075
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 132,
                "mean_pred": 0.6515,
                "obs_rate": 0.6136
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 165,
                "mean_pred": 0.7512,
                "obs_rate": 0.697
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 189,
                "mean_pred": 0.8534,
                "obs_rate": 0.7937
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1425,
                "mean_pred": 0.9825,
                "obs_rate": 0.9775
              }
            ],
            "fit_time_s": 12.28
          },
          "xgboost": {
            "label": "XGBoost (Tabular)",
            "scope": "full_tabular_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 36,
            "roc_auc": 0.9296,
            "roc_auc_cv_sd": 0.008,
            "pr_auc_event": 0.9421,
            "pr_auc_event_cv_sd": 0.0065,
            "pr_auc_negative_class": 0.9132,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.103,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.5878,
            "brier_skill_score_cv_sd": 0.027,
            "ece_10bin": 0.0119,
            "mean_predicted_risk": 0.5004,
            "balanced_accuracy": 0.8545,
            "f1_score": 0.8494,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 442,
                "precision_pct": 100.0,
                "recall_capture_pct": 19.95,
                "lift_vs_random": 1.997,
                "events_per_1000_cohort": 99.91,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 882,
                "precision_pct": 99.66,
                "recall_capture_pct": 39.82,
                "lift_vs_random": 1.991,
                "events_per_1000_cohort": 199.37,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1062,
                "mean_pred": 0.0561,
                "obs_rate": 0.064
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 566,
                "mean_pred": 0.1436,
                "obs_rate": 0.1413
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 339,
                "mean_pred": 0.2446,
                "obs_rate": 0.2655
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 228,
                "mean_pred": 0.3472,
                "obs_rate": 0.3553
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 168,
                "mean_pred": 0.4518,
                "obs_rate": 0.4762
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 149,
                "mean_pred": 0.5477,
                "obs_rate": 0.5436
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 162,
                "mean_pred": 0.6511,
                "obs_rate": 0.5864
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 186,
                "mean_pred": 0.7533,
                "obs_rate": 0.7204
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 206,
                "mean_pred": 0.8551,
                "obs_rate": 0.8204
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1358,
                "mean_pred": 0.9805,
                "obs_rate": 0.9845
              }
            ],
            "fit_time_s": 3.06
          },
          "mlp_tabular": {
            "label": "Tabular-MLP (64-32, Early Stopping)",
            "scope": "full_tabular_s12",
            "endpoint": "y_noncompletion",
            "n_features_raw": 36,
            "roc_auc": 0.9215,
            "roc_auc_cv_sd": 0.0083,
            "pr_auc_event": 0.9349,
            "pr_auc_event_cv_sd": 0.0079,
            "pr_auc_negative_class": 0.9034,
            "prevalence_pi0": 0.5007,
            "brier_score": 0.109,
            "brier_null_baseline": 0.25,
            "brier_skill_score": 0.5639,
            "brier_skill_score_cv_sd": 0.0258,
            "ece_10bin": 0.0244,
            "mean_predicted_risk": 0.4886,
            "balanced_accuracy": 0.8443,
            "f1_score": 0.8374,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 441,
                "precision_pct": 99.77,
                "recall_capture_pct": 19.91,
                "lift_vs_random": 1.993,
                "events_per_1000_cohort": 99.68,
                "random_expected_events_per_1000_cohort": 50.02
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 879,
                "precision_pct": 99.32,
                "recall_capture_pct": 39.68,
                "lift_vs_random": 1.984,
                "events_per_1000_cohort": 198.69,
                "random_expected_events_per_1000_cohort": 100.16
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1154,
                "mean_pred": 0.0538,
                "obs_rate": 0.078
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 537,
                "mean_pred": 0.1424,
                "obs_rate": 0.1639
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 312,
                "mean_pred": 0.247,
                "obs_rate": 0.2949
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 228,
                "mean_pred": 0.3479,
                "obs_rate": 0.3728
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 171,
                "mean_pred": 0.4518,
                "obs_rate": 0.5029
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 165,
                "mean_pred": 0.5463,
                "obs_rate": 0.4545
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 162,
                "mean_pred": 0.6509,
                "obs_rate": 0.679
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 162,
                "mean_pred": 0.7538,
                "obs_rate": 0.679
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 253,
                "mean_pred": 0.8531,
                "obs_rate": 0.8775
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 1280,
                "mean_pred": 0.9811,
                "obs_rate": 0.982
              }
            ],
            "fit_time_s": 3.29
          }
        }
      },
      "y_observed_dropout": {
        "definition": "Target == 'Dropout' (beobachteter Abbruch vs. Graduate + Enrolled; Analogon zu y_observed_dropout)",
        "academic_only_s12": {
          "admin_rule_2var_academic": {
            "label": "2-Variablen-Regel (offene + fehlende Sem.-1/2-Module)",
            "scope": "academic_only_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 2,
            "roc_auc": 0.8815,
            "roc_auc_cv_sd": 0.0111,
            "pr_auc_event": 0.8121,
            "pr_auc_event_cv_sd": 0.0051,
            "pr_auc_negative_class": 0.9157,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.1155,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.4702,
            "brier_skill_score_cv_sd": 0.0187,
            "ece_10bin": 0.0132,
            "mean_predicted_risk": 0.3212,
            "balanced_accuracy": 0.7858,
            "f1_score": 0.7193,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 413,
                "precision_pct": 93.44,
                "recall_capture_pct": 29.06,
                "lift_vs_random": 2.909,
                "events_per_1000_cohort": 93.35,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 788,
                "precision_pct": 89.04,
                "recall_capture_pct": 55.45,
                "lift_vs_random": 2.772,
                "events_per_1000_cohort": 178.12,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1458,
                "mean_pred": 0.0634,
                "obs_rate": 0.0597
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 1017,
                "mean_pred": 0.1346,
                "obs_rate": 0.117
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 315,
                "mean_pred": 0.242,
                "obs_rate": 0.2508
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 221,
                "mean_pred": 0.3389,
                "obs_rate": 0.3665
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 362,
                "mean_pred": 0.4405,
                "obs_rate": 0.4586
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 129,
                "mean_pred": 0.5623,
                "obs_rate": 0.5814
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 105,
                "mean_pred": 0.6684,
                "obs_rate": 0.7429
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 98,
                "mean_pred": 0.7597,
                "obs_rate": 0.7959
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 178,
                "mean_pred": 0.8595,
                "obs_rate": 0.8596
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 541,
                "mean_pred": 0.9442,
                "obs_rate": 0.9335
              }
            ],
            "fit_time_s": 0.03
          },
          "logistic_regression": {
            "label": "Logistische Regression (L2)",
            "scope": "academic_only_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 14,
            "roc_auc": 0.895,
            "roc_auc_cv_sd": 0.0096,
            "pr_auc_event": 0.8338,
            "pr_auc_event_cv_sd": 0.0086,
            "pr_auc_negative_class": 0.9309,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.1101,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.4951,
            "brier_skill_score_cv_sd": 0.0164,
            "ece_10bin": 0.0172,
            "mean_predicted_risk": 0.3212,
            "balanced_accuracy": 0.7947,
            "f1_score": 0.7317,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 417,
                "precision_pct": 94.34,
                "recall_capture_pct": 29.35,
                "lift_vs_random": 2.937,
                "events_per_1000_cohort": 94.26,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 795,
                "precision_pct": 89.83,
                "recall_capture_pct": 55.95,
                "lift_vs_random": 2.797,
                "events_per_1000_cohort": 179.7,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1796,
                "mean_pred": 0.0603,
                "obs_rate": 0.054
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 708,
                "mean_pred": 0.1389,
                "obs_rate": 0.1314
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 336,
                "mean_pred": 0.2486,
                "obs_rate": 0.2798
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 177,
                "mean_pred": 0.3508,
                "obs_rate": 0.4633
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 316,
                "mean_pred": 0.4514,
                "obs_rate": 0.4304
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 113,
                "mean_pred": 0.5435,
                "obs_rate": 0.5575
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 103,
                "mean_pred": 0.6485,
                "obs_rate": 0.6699
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 98,
                "mean_pred": 0.755,
                "obs_rate": 0.7041
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 125,
                "mean_pred": 0.8562,
                "obs_rate": 0.888
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 652,
                "mean_pred": 0.9461,
                "obs_rate": 0.931
              }
            ],
            "fit_time_s": 0.1
          },
          "hist_gbdt": {
            "label": "HistGradientBoosting (GBDT)",
            "scope": "academic_only_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 14,
            "roc_auc": 0.8918,
            "roc_auc_cv_sd": 0.0111,
            "pr_auc_event": 0.8393,
            "pr_auc_event_cv_sd": 0.0074,
            "pr_auc_negative_class": 0.9296,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.1114,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.489,
            "brier_skill_score_cv_sd": 0.0231,
            "ece_10bin": 0.0204,
            "mean_predicted_risk": 0.318,
            "balanced_accuracy": 0.8101,
            "f1_score": 0.7494,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 423,
                "precision_pct": 95.7,
                "recall_capture_pct": 29.77,
                "lift_vs_random": 2.979,
                "events_per_1000_cohort": 95.61,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 793,
                "precision_pct": 89.6,
                "recall_capture_pct": 55.81,
                "lift_vs_random": 2.79,
                "events_per_1000_cohort": 179.25,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1934,
                "mean_pred": 0.0424,
                "obs_rate": 0.0657
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 603,
                "mean_pred": 0.1437,
                "obs_rate": 0.1393
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 290,
                "mean_pred": 0.2461,
                "obs_rate": 0.2552
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 198,
                "mean_pred": 0.3481,
                "obs_rate": 0.3636
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 170,
                "mean_pred": 0.4509,
                "obs_rate": 0.4176
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 176,
                "mean_pred": 0.546,
                "obs_rate": 0.5398
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 132,
                "mean_pred": 0.6537,
                "obs_rate": 0.6364
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 129,
                "mean_pred": 0.7488,
                "obs_rate": 0.6589
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 194,
                "mean_pred": 0.8583,
                "obs_rate": 0.866
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 598,
                "mean_pred": 0.9629,
                "obs_rate": 0.9381
              }
            ],
            "fit_time_s": 2.19
          },
          "xgboost": {
            "label": "XGBoost (Tabular)",
            "scope": "academic_only_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 14,
            "roc_auc": 0.8965,
            "roc_auc_cv_sd": 0.009,
            "pr_auc_event": 0.8436,
            "pr_auc_event_cv_sd": 0.0071,
            "pr_auc_negative_class": 0.9334,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.1094,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.4981,
            "brier_skill_score_cv_sd": 0.0164,
            "ece_10bin": 0.018,
            "mean_predicted_risk": 0.3194,
            "balanced_accuracy": 0.8101,
            "f1_score": 0.7507,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 425,
                "precision_pct": 96.15,
                "recall_capture_pct": 29.91,
                "lift_vs_random": 2.994,
                "events_per_1000_cohort": 96.07,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 800,
                "precision_pct": 90.4,
                "recall_capture_pct": 56.3,
                "lift_vs_random": 2.814,
                "events_per_1000_cohort": 180.83,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1867,
                "mean_pred": 0.0474,
                "obs_rate": 0.0568
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 629,
                "mean_pred": 0.1396,
                "obs_rate": 0.151
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 325,
                "mean_pred": 0.2455,
                "obs_rate": 0.2615
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 223,
                "mean_pred": 0.349,
                "obs_rate": 0.3857
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 182,
                "mean_pred": 0.4507,
                "obs_rate": 0.3626
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 155,
                "mean_pred": 0.5479,
                "obs_rate": 0.5226
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 133,
                "mean_pred": 0.6495,
                "obs_rate": 0.609
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 135,
                "mean_pred": 0.7529,
                "obs_rate": 0.7852
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 188,
                "mean_pred": 0.8599,
                "obs_rate": 0.867
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 587,
                "mean_pred": 0.958,
                "obs_rate": 0.9404
              }
            ],
            "fit_time_s": 2.34
          },
          "mlp_tabular": {
            "label": "Tabular-MLP (64-32, Early Stopping)",
            "scope": "academic_only_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 14,
            "roc_auc": 0.8938,
            "roc_auc_cv_sd": 0.0103,
            "pr_auc_event": 0.8392,
            "pr_auc_event_cv_sd": 0.0092,
            "pr_auc_negative_class": 0.933,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.112,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.4861,
            "brier_skill_score_cv_sd": 0.016,
            "ece_10bin": 0.0122,
            "mean_predicted_risk": 0.3184,
            "balanced_accuracy": 0.7924,
            "f1_score": 0.7276,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 417,
                "precision_pct": 94.34,
                "recall_capture_pct": 29.35,
                "lift_vs_random": 2.937,
                "events_per_1000_cohort": 94.26,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 790,
                "precision_pct": 89.27,
                "recall_capture_pct": 55.59,
                "lift_vs_random": 2.779,
                "events_per_1000_cohort": 178.57,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1736,
                "mean_pred": 0.0555,
                "obs_rate": 0.053
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 678,
                "mean_pred": 0.1424,
                "obs_rate": 0.1401
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 384,
                "mean_pred": 0.2476,
                "obs_rate": 0.2422
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 287,
                "mean_pred": 0.3462,
                "obs_rate": 0.3937
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 234,
                "mean_pred": 0.447,
                "obs_rate": 0.4658
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 158,
                "mean_pred": 0.549,
                "obs_rate": 0.5633
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 132,
                "mean_pred": 0.6459,
                "obs_rate": 0.6894
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 97,
                "mean_pred": 0.7455,
                "obs_rate": 0.7113
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 135,
                "mean_pred": 0.8583,
                "obs_rate": 0.9111
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 583,
                "mean_pred": 0.9546,
                "obs_rate": 0.9383
              }
            ],
            "fit_time_s": 1.66
          }
        },
        "full_tabular_s12": {
          "admin_rule_2var_academic": {
            "label": "2-Variablen-Regel (offene + fehlende Sem.-1/2-Module)",
            "scope": "full_tabular_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 2,
            "roc_auc": 0.8815,
            "roc_auc_cv_sd": 0.0111,
            "pr_auc_event": 0.8121,
            "pr_auc_event_cv_sd": 0.0051,
            "pr_auc_negative_class": 0.9157,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.1155,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.4702,
            "brier_skill_score_cv_sd": 0.0187,
            "ece_10bin": 0.0132,
            "mean_predicted_risk": 0.3212,
            "balanced_accuracy": 0.7858,
            "f1_score": 0.7193,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 413,
                "precision_pct": 93.44,
                "recall_capture_pct": 29.06,
                "lift_vs_random": 2.909,
                "events_per_1000_cohort": 93.35,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 788,
                "precision_pct": 89.04,
                "recall_capture_pct": 55.45,
                "lift_vs_random": 2.772,
                "events_per_1000_cohort": 178.12,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 1458,
                "mean_pred": 0.0634,
                "obs_rate": 0.0597
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 1017,
                "mean_pred": 0.1346,
                "obs_rate": 0.117
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 315,
                "mean_pred": 0.242,
                "obs_rate": 0.2508
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 221,
                "mean_pred": 0.3389,
                "obs_rate": 0.3665
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 362,
                "mean_pred": 0.4405,
                "obs_rate": 0.4586
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 129,
                "mean_pred": 0.5623,
                "obs_rate": 0.5814
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 105,
                "mean_pred": 0.6684,
                "obs_rate": 0.7429
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 98,
                "mean_pred": 0.7597,
                "obs_rate": 0.7959
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 178,
                "mean_pred": 0.8595,
                "obs_rate": 0.8596
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 541,
                "mean_pred": 0.9442,
                "obs_rate": 0.9335
              }
            ],
            "fit_time_s": 0.03
          },
          "logistic_regression": {
            "label": "Logistische Regression (L2)",
            "scope": "full_tabular_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 36,
            "roc_auc": 0.9214,
            "roc_auc_cv_sd": 0.0072,
            "pr_auc_event": 0.884,
            "pr_auc_event_cv_sd": 0.0091,
            "pr_auc_negative_class": 0.9492,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.0921,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.5776,
            "brier_skill_score_cv_sd": 0.017,
            "ece_10bin": 0.0106,
            "mean_predicted_risk": 0.3224,
            "balanced_accuracy": 0.8442,
            "f1_score": 0.7986,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 434,
                "precision_pct": 98.19,
                "recall_capture_pct": 30.54,
                "lift_vs_random": 3.057,
                "events_per_1000_cohort": 98.1,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 831,
                "precision_pct": 93.9,
                "recall_capture_pct": 58.48,
                "lift_vs_random": 2.923,
                "events_per_1000_cohort": 187.84,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 2041,
                "mean_pred": 0.0399,
                "obs_rate": 0.0451
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 533,
                "mean_pred": 0.1414,
                "obs_rate": 0.1463
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 280,
                "mean_pred": 0.2467,
                "obs_rate": 0.2536
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 194,
                "mean_pred": 0.35,
                "obs_rate": 0.2887
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 140,
                "mean_pred": 0.445,
                "obs_rate": 0.45
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 110,
                "mean_pred": 0.5475,
                "obs_rate": 0.5818
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 110,
                "mean_pred": 0.6547,
                "obs_rate": 0.6091
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 125,
                "mean_pred": 0.7498,
                "obs_rate": 0.76
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 179,
                "mean_pred": 0.8563,
                "obs_rate": 0.8547
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 712,
                "mean_pred": 0.9704,
                "obs_rate": 0.9579
              }
            ],
            "fit_time_s": 0.39
          },
          "hist_gbdt": {
            "label": "HistGradientBoosting (GBDT)",
            "scope": "full_tabular_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 36,
            "roc_auc": 0.9218,
            "roc_auc_cv_sd": 0.0079,
            "pr_auc_event": 0.886,
            "pr_auc_event_cv_sd": 0.0104,
            "pr_auc_negative_class": 0.9527,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.092,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.5782,
            "brier_skill_score_cv_sd": 0.02,
            "ece_10bin": 0.0163,
            "mean_predicted_risk": 0.319,
            "balanced_accuracy": 0.8408,
            "f1_score": 0.7944,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 436,
                "precision_pct": 98.64,
                "recall_capture_pct": 30.68,
                "lift_vs_random": 3.071,
                "events_per_1000_cohort": 98.55,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 834,
                "precision_pct": 94.24,
                "recall_capture_pct": 58.69,
                "lift_vs_random": 2.934,
                "events_per_1000_cohort": 188.52,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 2136,
                "mean_pred": 0.0393,
                "obs_rate": 0.0548
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 527,
                "mean_pred": 0.1415,
                "obs_rate": 0.1461
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 225,
                "mean_pred": 0.2501,
                "obs_rate": 0.2356
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 160,
                "mean_pred": 0.3465,
                "obs_rate": 0.3563
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 151,
                "mean_pred": 0.4481,
                "obs_rate": 0.4371
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 105,
                "mean_pred": 0.5509,
                "obs_rate": 0.4762
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 82,
                "mean_pred": 0.6483,
                "obs_rate": 0.5488
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 106,
                "mean_pred": 0.7559,
                "obs_rate": 0.7925
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 189,
                "mean_pred": 0.8585,
                "obs_rate": 0.836
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 743,
                "mean_pred": 0.9688,
                "obs_rate": 0.961
              }
            ],
            "fit_time_s": 10.82
          },
          "xgboost": {
            "label": "XGBoost (Tabular)",
            "scope": "full_tabular_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 36,
            "roc_auc": 0.923,
            "roc_auc_cv_sd": 0.0069,
            "pr_auc_event": 0.8859,
            "pr_auc_event_cv_sd": 0.0083,
            "pr_auc_negative_class": 0.9531,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.0921,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.5776,
            "brier_skill_score_cv_sd": 0.0172,
            "ece_10bin": 0.0105,
            "mean_predicted_risk": 0.3202,
            "balanced_accuracy": 0.8423,
            "f1_score": 0.7961,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 436,
                "precision_pct": 98.64,
                "recall_capture_pct": 30.68,
                "lift_vs_random": 3.071,
                "events_per_1000_cohort": 98.55,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 833,
                "precision_pct": 94.12,
                "recall_capture_pct": 58.62,
                "lift_vs_random": 2.93,
                "events_per_1000_cohort": 188.29,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 2047,
                "mean_pred": 0.044,
                "obs_rate": 0.0484
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 584,
                "mean_pred": 0.1414,
                "obs_rate": 0.1575
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 252,
                "mean_pred": 0.2464,
                "obs_rate": 0.2143
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 198,
                "mean_pred": 0.3468,
                "obs_rate": 0.3737
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 111,
                "mean_pred": 0.4474,
                "obs_rate": 0.4144
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 112,
                "mean_pred": 0.5471,
                "obs_rate": 0.5
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 106,
                "mean_pred": 0.6505,
                "obs_rate": 0.6132
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 95,
                "mean_pred": 0.7544,
                "obs_rate": 0.7684
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 218,
                "mean_pred": 0.8571,
                "obs_rate": 0.8578
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 701,
                "mean_pred": 0.9626,
                "obs_rate": 0.9629
              }
            ],
            "fit_time_s": 2.71
          },
          "mlp_tabular": {
            "label": "Tabular-MLP (64-32, Early Stopping)",
            "scope": "full_tabular_s12",
            "endpoint": "y_observed_dropout",
            "n_features_raw": 36,
            "roc_auc": 0.9172,
            "roc_auc_cv_sd": 0.0083,
            "pr_auc_event": 0.8783,
            "pr_auc_event_cv_sd": 0.0087,
            "pr_auc_negative_class": 0.9432,
            "prevalence_pi0": 0.3212,
            "brier_score": 0.0946,
            "brier_null_baseline": 0.218,
            "brier_skill_score": 0.5661,
            "brier_skill_score_cv_sd": 0.0295,
            "ece_10bin": 0.0183,
            "mean_predicted_risk": 0.3192,
            "balanced_accuracy": 0.8405,
            "f1_score": 0.7937,
            "top_k_risk_selection": {
              "budget_10pct": {
                "k_selected": 442,
                "events_captured": 433,
                "precision_pct": 97.96,
                "recall_capture_pct": 30.47,
                "lift_vs_random": 3.05,
                "events_per_1000_cohort": 97.88,
                "random_expected_events_per_1000_cohort": 32.09
              },
              "budget_20pct": {
                "k_selected": 885,
                "events_captured": 823,
                "precision_pct": 92.99,
                "recall_capture_pct": 57.92,
                "lift_vs_random": 2.895,
                "events_per_1000_cohort": 186.03,
                "random_expected_events_per_1000_cohort": 64.26
              }
            },
            "reliability_bins_10": [
              {
                "bin_lo": 0.0,
                "bin_hi": 0.1,
                "n": 2153,
                "mean_pred": 0.0388,
                "obs_rate": 0.0534
              },
              {
                "bin_lo": 0.1,
                "bin_hi": 0.2,
                "n": 466,
                "mean_pred": 0.1441,
                "obs_rate": 0.1288
              },
              {
                "bin_lo": 0.2,
                "bin_hi": 0.3,
                "n": 262,
                "mean_pred": 0.2497,
                "obs_rate": 0.2901
              },
              {
                "bin_lo": 0.3,
                "bin_hi": 0.4,
                "n": 176,
                "mean_pred": 0.347,
                "obs_rate": 0.3409
              },
              {
                "bin_lo": 0.4,
                "bin_hi": 0.5,
                "n": 137,
                "mean_pred": 0.447,
                "obs_rate": 0.4234
              },
              {
                "bin_lo": 0.5,
                "bin_hi": 0.6,
                "n": 112,
                "mean_pred": 0.5458,
                "obs_rate": 0.5536
              },
              {
                "bin_lo": 0.6,
                "bin_hi": 0.7,
                "n": 100,
                "mean_pred": 0.6494,
                "obs_rate": 0.67
              },
              {
                "bin_lo": 0.7,
                "bin_hi": 0.8,
                "n": 92,
                "mean_pred": 0.7575,
                "obs_rate": 0.7174
              },
              {
                "bin_lo": 0.8,
                "bin_hi": 0.9,
                "n": 184,
                "mean_pred": 0.854,
                "obs_rate": 0.8261
              },
              {
                "bin_lo": 0.9,
                "bin_hi": 1.0,
                "n": 742,
                "mean_pred": 0.9712,
                "obs_rate": 0.9501
              }
            ],
            "fit_time_s": 3.75
          }
        }
      },
      "multiclass_3state": {
        "logistic_regression": {
          "roc_auc_ovr_macro": 0.8892,
          "f1_macro": 0.7017,
          "f1_weighted": 0.7644,
          "balanced_accuracy": 0.6921,
          "per_class_pr_auc": {
            "Graduate": 0.9041,
            "Enrolled": 0.5011,
            "Dropout": 0.8856
          },
          "per_class_prevalence": {
            "Graduate": 0.4993,
            "Enrolled": 0.1795,
            "Dropout": 0.3212
          }
        },
        "xgboost": {
          "roc_auc_ovr_macro": 0.8979,
          "f1_macro": 0.7148,
          "f1_weighted": 0.7724,
          "balanced_accuracy": 0.7035,
          "per_class_pr_auc": {
            "Graduate": 0.914,
            "Enrolled": 0.5208,
            "Dropout": 0.8864
          },
          "per_class_prevalence": {
            "Graduate": 0.4993,
            "Enrolled": 0.1795,
            "Dropout": 0.3212
          }
        }
      }
    },
    "deepsurv_cif": {
      "source_artifact": "outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json",
      "n_test_students": 6929,
      "horizon_tau_semesters": 16,
      "observed_pi0_pct": 21.88,
      "naive": {
        "method": "1_minus_exp_neg_H0_drop_exp_eta",
        "roc_auc": 0.874974,
        "brier_score": 0.109922,
        "brier_skill_score": 0.356887,
        "mean_predicted_risk": 0.29017
      },
      "cif": {
        "method": "aalen_johansen_competing_risk_cif",
        "roc_auc": 0.876744,
        "pr_auc_dropout": 0.739717,
        "pr_auc_nondropout": 0.951855,
        "brier_score": 0.101903,
        "brier_skill_score": 0.403801,
        "mean_predicted_risk": 0.201524
      },
      "mlp_ref": {
        "roc_auc": 0.87858,
        "pr_auc_dropout": 0.741522,
        "brier_score": 0.101376,
        "brier_skill_score": 0.406883,
        "c_index": 0.819143
      }
    },
    "selection_ladder_scale_separated": {
      "source_artifact": "outputs/S01_baseline_v51/metrics/selection_bias_control_overview.json",
      "S00_placebo_sharp_null": {
        "world_key": "S00_placebo_sharp_null",
        "rungs": [
          {
            "rung_key": "rung_0_naive_unadjusted",
            "label": "Stufe 0: Naiv",
            "rr_scale": {
              "naive_rr": {
                "fachlich": 2.173,
                "ueberfachlich": 1.5866,
                "psychosozial": 1.1321
              },
              "robinson_dml_rr": null
            },
            "hr_scale": {
              "extended_cox_hr": null,
              "msm_cloglog_hr": null
            }
          },
          {
            "rung_key": "rung_1_static_blind_hzb_erwerb",
            "label": "Stufe 1: Nur statisch (HZB + Erwerb)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 1.214,
                "ueberfachlich": 1.1662,
                "psychosozial": 1.0834
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 1.2111,
                "ueberfachlich": 1.1143,
                "psychosozial": 1.0626
              },
              "msm_cloglog_hr": {
                "fachlich": 1.1964,
                "ueberfachlich": 1.1122,
                "psychosozial": 1.0753
              }
            }
          },
          {
            "rung_key": "rung_2_contemporaneous_mediator_trap",
            "label": "Stufe 2: Gleichzeitig t (Mediator-Falle)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 0.938,
                "ueberfachlich": 0.9998,
                "psychosozial": 0.9983
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 0.9973,
                "ueberfachlich": 1.0166,
                "psychosozial": 0.9991
              },
              "msm_cloglog_hr": {
                "fachlich": 1.0158,
                "ueberfachlich": 0.9636,
                "psychosozial": 1.011
              }
            }
          },
          {
            "rung_key": "rung_3_dynamic_gradeblind_prev",
            "label": "Stufe 3: Dynamisch t−1 (ohne Noten)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 0.9618,
                "ueberfachlich": 1.076,
                "psychosozial": 1.0316
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 0.9934,
                "ueberfachlich": 1.0924,
                "psychosozial": 1.0292
              },
              "msm_cloglog_hr": {
                "fachlich": 1.0451,
                "ueberfachlich": 1.0566,
                "psychosozial": 1.0567
              }
            }
          },
          {
            "rung_key": "rung_4_dynamic_standard_prev",
            "label": "Stufe 4: Dynamisch t−1 (standard)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 0.9608,
                "ueberfachlich": 1.0677,
                "psychosozial": 1.0242
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 0.9867,
                "ueberfachlich": 1.0714,
                "psychosozial": 1.0233
              },
              "msm_cloglog_hr": {
                "fachlich": 1.0313,
                "ueberfachlich": 1.0275,
                "psychosozial": 1.0442
              }
            }
          },
          {
            "rung_key": "rung_5_dynamic_standard_cum",
            "label": "Stufe 5: Dynamisch kumulativ",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 0.9327,
                "ueberfachlich": 1.0644,
                "psychosozial": 1.02
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 0.9511,
                "ueberfachlich": 1.0716,
                "psychosozial": 1.027
              },
              "msm_cloglog_hr": {
                "fachlich": 0.9961,
                "ueberfachlich": 1.0196,
                "psychosozial": 1.043
              }
            }
          },
          {
            "rung_key": "rung_6_dynamic_oracle_latent",
            "label": "Stufe 6: Dynamisches Orakel (latente Zustände)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 0.9384,
                "ueberfachlich": 0.9961,
                "psychosozial": 0.9588
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 0.9686,
                "ueberfachlich": 1.0141,
                "psychosozial": 0.9698
              },
              "msm_cloglog_hr": {
                "fachlich": 1.0061,
                "ueberfachlich": 0.9204,
                "psychosozial": 0.9812
              }
            }
          }
        ]
      },
      "S01_baseline_active_effects": {
        "world_key": "S01_baseline_active_effects",
        "rungs": [
          {
            "rung_key": "rung_0_naive_unadjusted",
            "label": "Stufe 0: Naiv",
            "rr_scale": {
              "naive_rr": {
                "fachlich": 1.9494,
                "ueberfachlich": 1.5307,
                "psychosozial": 0.9303
              },
              "robinson_dml_rr": null
            },
            "hr_scale": {
              "extended_cox_hr": null,
              "msm_cloglog_hr": null
            }
          },
          {
            "rung_key": "rung_1_static_blind_hzb_erwerb",
            "label": "Stufe 1: Nur statisch (HZB + Erwerb)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 1.1856,
                "ueberfachlich": 1.011,
                "psychosozial": 0.914
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 1.21,
                "ueberfachlich": 1.0217,
                "psychosozial": 0.9334
              },
              "msm_cloglog_hr": {
                "fachlich": 1.212,
                "ueberfachlich": 1.0276,
                "psychosozial": 0.9046
              }
            }
          },
          {
            "rung_key": "rung_2_contemporaneous_mediator_trap",
            "label": "Stufe 2: Gleichzeitig t (Mediator-Falle)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 1.037,
                "ueberfachlich": 0.9182,
                "psychosozial": 0.9486
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 1.0961,
                "ueberfachlich": 0.9661,
                "psychosozial": 0.9726
              },
              "msm_cloglog_hr": {
                "fachlich": 1.0508,
                "ueberfachlich": 0.9314,
                "psychosozial": 0.9441
              }
            }
          },
          {
            "rung_key": "rung_3_dynamic_gradeblind_prev",
            "label": "Stufe 3: Dynamisch t−1 (ohne Noten)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 0.8623,
                "ueberfachlich": 0.8329,
                "psychosozial": 0.8649
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 0.9581,
                "ueberfachlich": 0.9228,
                "psychosozial": 0.9024
              },
              "msm_cloglog_hr": {
                "fachlich": 0.9807,
                "ueberfachlich": 0.9174,
                "psychosozial": 0.8883
              }
            }
          },
          {
            "rung_key": "rung_4_dynamic_standard_prev",
            "label": "Stufe 4: Dynamisch t−1 (standard)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 0.8559,
                "ueberfachlich": 0.8159,
                "psychosozial": 0.8604
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 0.9493,
                "ueberfachlich": 0.9058,
                "psychosozial": 0.8959
              },
              "msm_cloglog_hr": {
                "fachlich": 0.9678,
                "ueberfachlich": 0.8862,
                "psychosozial": 0.8796
              }
            }
          },
          {
            "rung_key": "rung_5_dynamic_standard_cum",
            "label": "Stufe 5: Dynamisch kumulativ",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 0.8378,
                "ueberfachlich": 0.8131,
                "psychosozial": 0.8622
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 0.9151,
                "ueberfachlich": 0.9033,
                "psychosozial": 0.9
              },
              "msm_cloglog_hr": {
                "fachlich": 0.9278,
                "ueberfachlich": 0.8677,
                "psychosozial": 0.8824
              }
            }
          },
          {
            "rung_key": "rung_6_dynamic_oracle_latent",
            "label": "Stufe 6: Dynamisches Orakel (latente Zustände)",
            "rr_scale": {
              "naive_rr": null,
              "robinson_dml_rr": {
                "fachlich": 0.8435,
                "ueberfachlich": 0.7422,
                "psychosozial": 0.821
              }
            },
            "hr_scale": {
              "extended_cox_hr": {
                "fachlich": 0.9242,
                "ueberfachlich": 0.8577,
                "psychosozial": 0.8464
              },
              "msm_cloglog_hr": {
                "fachlich": 0.9477,
                "ueberfachlich": 0.8069,
                "psychosozial": 0.8389
              }
            }
          }
        ]
      }
    },
    "evalues_and_gformula": {
      "evalues_source": "outputs/evalues_psychosozial_v51/metrics/evalues_psychosozial_summary.json",
      "gformula_source": "outputs/parametric_gformula_v51/metrics/parametric_gformula_summary.json",
      "iv_source": "outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json",
      "evalues_verdict": {
        "dml_standard_s01_rr": 0.8641,
        "dml_standard_s01_rr_star_point": 1.1573,
        "dml_standard_s01_rr_star_ci_bound": 1.0272,
        "dml_standard_s01_evalue_point": 1.5839,
        "dml_standard_s01_evalue_ci_bound": 1.1946,
        "dml_standard_s00_placebo_rr": 1.0674,
        "dml_standard_s00_placebo_evalue_point": 1.3356,
        "true_step2_offer_itt_rr": 0.9832,
        "true_crisis_confounder_rr_ua": 2.3518,
        "true_crisis_confounder_rr_uy": 1.2768,
        "true_crisis_confounder_bounding_factor": 1.1424,
        "bounding_factor_exceeds_s01_ci_bias_threshold": true,
        "bounding_factor_exceeds_s00_placebo_rr": true,
        "bounding_factor_exceeds_s01_point_bias_threshold": false,
        "interpretation": "Skalengetreuer Vergleich über den Ding-&-VanderWeele-Bounding-Faktor B (der direkt mit RR* = 1/RR bzw. RR vergleichbar ist, während der E-Value die symmetrische Mindeststärke RR_UA = RR_UY für B >= RR* angibt): Der beobachtete S01-DML(standard)-Wert RR = 0.8641 hat einen bescheidenen E-Value von 1.58 (95%-KI-Grenze: 1.19, entsprechend einem Bias-Faktor von nur 1.0272). Im Simulator erzeugt bereits die einzelne unbeobachtete Krisenschwelle soziale_integration < 0,35 (gegeben X_std) RR_UA = 2.35 und RR_UY = 1.28, also B = 1.1424. Dieser reale Confounding-Faktor übersteigt sowohl die 95%-KI-Schwelle (1.0272) als auch den realen S00-Placebo-Bias (1.0674) und erklärt zugleich, warum DML(standard) in S01 noch unter 1,0 bleibt (B = 1.1424 knapp unter RR* = 1.1573), aber im Nulltest scheitert und ein Instrument (IV 2SLS) erfordert."
      },
      "evalues_contrast": {
        "ueberfachlich_motivation_lt_0_35": {
          "prevalence_u_pct": 7.45,
          "rr_u_to_exposure_given_X": 1.3999,
          "rr_u_to_dropout_given_XA": 1.8759,
          "ding_vanderweele_bounding_factor": 1.1539
        },
        "fachlich_erwartete_note_gt_3_5": {
          "prevalence_u_pct": 0.44,
          "rr_u_to_exposure_given_X": 0.9771,
          "rr_u_to_dropout_given_XA": 1.0151,
          "ding_vanderweele_bounding_factor": 1.0003
        }
      },
      "gformula_gt": {
        "world_A_noncomp_pct": 27.83,
        "world_B_noncomp_pct": 35.62,
        "total_arr_pp": 7.78,
        "total_rr": 0.7815,
        "knockout_rr": {
          "fachlich": 0.9113,
          "ueberfachlich": 0.9199,
          "psychosozial": 0.9379
        }
      },
      "gformula_modes": {
        "standard": {
          "exact_estimand_match_to_gt": true,
          "natural_course_validation": {
            "estimated_world_A_noncomp_pct": 32.1,
            "observed_world_A_noncomp_pct": 27.83,
            "natural_course_error_pp": 4.27
          },
          "counterfactual_no_support_B": {
            "estimated_world_B_noncomp_pct": 35.44,
            "true_world_B_noncomp_pct": 35.62,
            "error_pp": -0.18
          },
          "total_regime_A_vs_B": {
            "estimated_arr_pp": 3.34,
            "ci95_arr_pp": [
              2.58,
              3.35
            ],
            "true_arr_pp": 7.78,
            "bias_arr_pp": -4.45,
            "estimated_rr": 0.9058,
            "ci95_rr": [
              0.9044,
              0.9256
            ],
            "true_rr": 0.7815,
            "bias_rr": 0.1244,
            "ci95_covers_true_rr": false
          },
          "channel_knockouts_16sem": {
            "fachlich": {
              "estimated_rr": 0.93,
              "ci95_rr": [
                0.928,
                0.9501
              ],
              "true_rr": 0.9113,
              "bias_rr": 0.0186,
              "estimated_arr_pp": 2.42
            },
            "ueberfachlich": {
              "estimated_rr": 0.9853,
              "ci95_rr": [
                0.984,
                0.9936
              ],
              "true_rr": 0.9199,
              "bias_rr": 0.0654,
              "estimated_arr_pp": 0.48
            },
            "psychosozial": {
              "estimated_rr": 0.9878,
              "ci95_rr": [
                0.9858,
                0.9938
              ],
              "true_rr": 0.9379,
              "bias_rr": 0.0499,
              "estimated_arr_pp": 0.4
            }
          },
          "n_bootstrap_replicates": 12,
          "fit_and_bootstrap_s": 287.53
        },
        "oracle": {
          "exact_estimand_match_to_gt": true,
          "natural_course_validation": {
            "estimated_world_A_noncomp_pct": 34.98,
            "observed_world_A_noncomp_pct": 27.83,
            "natural_course_error_pp": 7.15
          },
          "counterfactual_no_support_B": {
            "estimated_world_B_noncomp_pct": 40.05,
            "true_world_B_noncomp_pct": 35.62,
            "error_pp": 4.43
          },
          "total_regime_A_vs_B": {
            "estimated_arr_pp": 5.07,
            "ci95_arr_pp": [
              4.72,
              5.7
            ],
            "true_arr_pp": 7.78,
            "bias_arr_pp": -2.72,
            "estimated_rr": 0.8735,
            "ci95_rr": [
              0.8534,
              0.8835
            ],
            "true_rr": 0.7815,
            "bias_rr": 0.092,
            "ci95_covers_true_rr": false
          },
          "channel_knockouts_16sem": {
            "fachlich": {
              "estimated_rr": 0.9581,
              "ci95_rr": [
                0.9486,
                0.9693
              ],
              "true_rr": 0.9113,
              "bias_rr": 0.0468,
              "estimated_arr_pp": 1.53
            },
            "ueberfachlich": {
              "estimated_rr": 0.9479,
              "ci95_rr": [
                0.9369,
                0.9494
              ],
              "true_rr": 0.9199,
              "bias_rr": 0.028,
              "estimated_arr_pp": 1.92
            },
            "psychosozial": {
              "estimated_rr": 0.9635,
              "ci95_rr": [
                0.952,
                0.9685
              ],
              "true_rr": 0.9379,
              "bias_rr": 0.0256,
              "estimated_arr_pp": 1.33
            }
          },
          "n_bootstrap_replicates": 12,
          "fit_and_bootstrap_s": 461.63
        }
      },
      "iv_reference": {
        "endpoint": "y_noncompletion_h16",
        "n_students": 50000,
        "population_seed": 99999,
        "ground_truth": {
          "endpoint": "y_noncompletion_h16",
          "n_students": 50000,
          "population_seed": 99999,
          "target_angebot_id": "SUP10",
          "exclusion_restriction_holds": true,
          "uptake_boost_pp_config": 25.0,
          "direct_dropout_delta_pp_config": 0.0,
          "uptake_rate_z0_pct": 2.788,
          "uptake_rate_z1_pct": 27.21,
          "true_first_stage_pp": 24.422,
          "strata_shares_pct": {
            "compliers": 24.422,
            "always_takers": 2.788,
            "never_takers": 72.79,
            "defiers": 0.0
          },
          "exclusion_noncomplier_max_abs_diff": 0.0,
          "exclusion_noncomplier_mean_diff_pp": 0.0,
          "dropout_rate_z0_pct": 25.052,
          "dropout_rate_z1_pct": 21.584,
          "true_itt_pp": -3.468,
          "complier_assignment_effect_pp": -14.2003,
          "direct_effect_compliers_pp": 0.0,
          "true_treatment_late_pp": -14.2003,
          "true_late_pp": -14.2003,
          "wald_identity_ratio_pp": -14.2003,
          "complier_baseline_dropout_y0_pct": 25.526,
          "complier_direct_only_dropout_pct": null,
          "complier_treated_dropout_y1_pct": 11.326,
          "always_taker_dropout_pct": 12.769,
          "never_taker_dropout_pct": 25.363,
          "observed_dropout_only": {
            "endpoint": "y_observed_dropout",
            "dropout_rate_z0_pct": 24.984,
            "dropout_rate_z1_pct": 21.528,
            "true_itt_pp": -3.456,
            "complier_assignment_effect_pp": -14.1512,
            "true_treatment_late_pp": -14.1512
          },
          "endpoint_3state_counts": {
            "world_z0": {
              "overall": {
                "n_total": 50000,
                "abschluss": {
                  "n": 37474,
                  "pct": 74.948
                },
                "beobachteter_abbruch": {
                  "n": 12492,
                  "pct": 24.984
                },
                "aktiv_am_horizont": {
                  "n": 34,
                  "pct": 0.068
                },
                "sum_check_ok": true
              },
              "by_treatment": {
                "a0_untreated": {
                  "n_total": 48606,
                  "abschluss": {
                    "n": 36258,
                    "pct": 74.596
                  },
                  "beobachteter_abbruch": {
                    "n": 12314,
                    "pct": 25.334
                  },
                  "aktiv_am_horizont": {
                    "n": 34,
                    "pct": 0.07
                  },
                  "sum_check_ok": true
                },
                "a1_treated": {
                  "n_total": 1394,
                  "abschluss": {
                    "n": 1216,
                    "pct": 87.231
                  },
                  "beobachteter_abbruch": {
                    "n": 178,
                    "pct": 12.769
                  },
                  "aktiv_am_horizont": {
                    "n": 0,
                    "pct": 0.0
                  },
                  "sum_check_ok": true
                }
              }
            },
            "world_z1": {
              "overall": {
                "n_total": 50000,
                "abschluss": {
                  "n": 39208,
                  "pct": 78.416
                },
                "beobachteter_abbruch": {
                  "n": 10764,
                  "pct": 21.528
                },
                "aktiv_am_horizont": {
                  "n": 28,
                  "pct": 0.056
                },
                "sum_check_ok": true
              },
              "by_treatment": {
                "a0_untreated": {
                  "n_total": 36395,
                  "abschluss": {
                    "n": 27164,
                    "pct": 74.637
                  },
                  "beobachteter_abbruch": {
                    "n": 9206,
                    "pct": 25.295
                  },
                  "aktiv_am_horizont": {
                    "n": 25,
                    "pct": 0.069
                  },
                  "sum_check_ok": true
                },
                "a1_treated": {
                  "n_total": 13605,
                  "abschluss": {
                    "n": 12044,
                    "pct": 88.526
                  },
                  "beobachteter_abbruch": {
                    "n": 1558,
                    "pct": 11.452
                  },
                  "aktiv_am_horizont": {
                    "n": 3,
                    "pct": 0.022
                  },
                  "sum_check_ok": true
                }
              }
            },
            "world_obs": {
              "overall": {
                "n_total": 50000,
                "abschluss": {
                  "n": 38324,
                  "pct": 76.648
                },
                "beobachteter_abbruch": {
                  "n": 11644,
                  "pct": 23.288
                },
                "aktiv_am_horizont": {
                  "n": 32,
                  "pct": 0.064
                },
                "sum_check_ok": true
              },
              "by_treatment": {
                "a0_untreated": {
                  "n_total": 42583,
                  "abschluss": {
                    "n": 31765,
                    "pct": 74.595
                  },
                  "beobachteter_abbruch": {
                    "n": 10787,
                    "pct": 25.332
                  },
                  "aktiv_am_horizont": {
                    "n": 31,
                    "pct": 0.073
                  },
                  "sum_check_ok": true
                },
                "a1_treated": {
                  "n_total": 7417,
                  "abschluss": {
                    "n": 6559,
                    "pct": 88.432
                  },
                  "beobachteter_abbruch": {
                    "n": 857,
                    "pct": 11.555
                  },
                  "aktiv_am_horizont": {
                    "n": 1,
                    "pct": 0.013
                  },
                  "sum_check_ok": true
                }
              },
              "by_instrument": {
                "z0_uninvited": {
                  "n_total": 25161,
                  "abschluss": {
                    "n": 18790,
                    "pct": 74.679
                  },
                  "beobachteter_abbruch": {
                    "n": 6350,
                    "pct": 25.237
                  },
                  "aktiv_am_horizont": {
                    "n": 21,
                    "pct": 0.083
                  },
                  "sum_check_ok": true
                },
                "z1_invited": {
                  "n_total": 24839,
                  "abschluss": {
                    "n": 19534,
                    "pct": 78.642
                  },
                  "beobachteter_abbruch": {
                    "n": 5294,
                    "pct": 21.313
                  },
                  "aktiv_am_horizont": {
                    "n": 11,
                    "pct": 0.044
                  },
                  "sum_check_ok": true
                }
              }
            }
          }
        },
        "estimates": {
          "endpoint": "y_noncompletion_h16",
          "identification_status": "ok",
          "identification_diagnostic": "strong_first_stage",
          "weak_iv_warning": false,
          "first_stage_coeff_pp": 24.371,
          "first_stage_se_pp": 0.299,
          "first_stage_f_stat": 6631.92,
          "naive_unadjusted_diff": {
            "identification_status": "ok",
            "identification_diagnostic": "ok",
            "weak_iv_warning": false,
            "projected_condition_number": null,
            "effect_pp": -13.8365,
            "se_pp": 0.4271,
            "ci95_pp": [
              -14.6736,
              -12.9993
            ],
            "exact_estimand_match_to_complier_late": false,
            "estimand": "Unbereinigte Risikodifferenz E[Y|A=1]-E[Y|A=0] (konfundiert durch Krisen-Selbstselektion)"
          },
          "observational_ols_standard": {
            "identification_status": "ok",
            "identification_diagnostic": "ok",
            "weak_iv_warning": false,
            "projected_condition_number": null,
            "effect_pp": -13.7864,
            "se_pp": 0.426,
            "ci95_pp": [
              -14.6215,
              -12.9514
            ],
            "exact_estimand_match_to_complier_late": false,
            "estimand": "Bedingte Risikodifferenz auf beobachtbaren Merkmalen X_std (Rest-Confounding durch unbeobachtete soziale Integration)"
          },
          "wald_iv": {
            "identification_status": "ok",
            "identification_diagnostic": "strong_first_stage",
            "weak_iv_warning": false,
            "projected_condition_number": 8.38,
            "effect_pp": -16.2513,
            "se_pp": 1.5408,
            "ci95_pp": [
              -19.2713,
              -13.2314
            ],
            "exact_estimand_match_to_complier_late": true,
            "estimand": "Local Average Treatment Effect (LATE) auf den Einladungs-Compliers E[Y(1)-Y(0) | A(1)>A(0)]"
          },
          "twosls_adjusted": {
            "identification_status": "ok",
            "identification_diagnostic": "strong_first_stage",
            "weak_iv_warning": false,
            "projected_condition_number": 9.55,
            "effect_pp": -16.3842,
            "se_pp": 1.3879,
            "ci95_pp": [
              -19.1046,
              -13.6639
            ],
            "exact_estimand_match_to_complier_late": true,
            "estimand": "Kovariaten-präzisierter LATE (2SLS) auf den Einladungs-Compliers"
          },
          "twosri_control_function": {
            "identification_status": "ok",
            "identification_diagnostic": "strong_first_stage",
            "weak_iv_warning": false,
            "projected_condition_number": null,
            "effect_pp": -15.0143,
            "se_pp": 0.9593,
            "ci95_pp": [
              -16.8945,
              -13.134
            ],
            "exact_estimand_match_to_complier_late": false,
            "estimand": "Nichtlinearer Control-Function Average Marginal Effect (2SRI, Terza et al. 2008)"
          }
        },
        "estimates_observed_dropout_only": {
          "endpoint": "y_observed_dropout",
          "identification_status": "ok",
          "identification_diagnostic": "strong_first_stage",
          "weak_iv_warning": false,
          "first_stage_coeff_pp": 24.371,
          "first_stage_se_pp": 0.299,
          "first_stage_f_stat": 6631.92,
          "naive_unadjusted_diff": {
            "identification_status": "ok",
            "identification_diagnostic": "ok",
            "weak_iv_warning": false,
            "projected_condition_number": null,
            "effect_pp": -13.7772,
            "se_pp": 0.4269,
            "ci95_pp": [
              -14.6138,
              -12.9405
            ],
            "exact_estimand_match_to_complier_late": false,
            "estimand": "Unbereinigte Risikodifferenz E[Y|A=1]-E[Y|A=0] (konfundiert durch Krisen-Selbstselektion)"
          },
          "observational_ols_standard": {
            "identification_status": "ok",
            "identification_diagnostic": "ok",
            "weak_iv_warning": false,
            "projected_condition_number": null,
            "effect_pp": -13.7258,
            "se_pp": 0.4258,
            "ci95_pp": [
              -14.5603,
              -12.8914
            ],
            "exact_estimand_match_to_complier_late": false,
            "estimand": "Bedingte Risikodifferenz auf beobachtbaren Merkmalen X_std (Rest-Confounding durch unbeobachtete soziale Integration)"
          },
          "wald_iv": {
            "identification_status": "ok",
            "identification_diagnostic": "strong_first_stage",
            "weak_iv_warning": false,
            "projected_condition_number": 8.38,
            "effect_pp": -16.0907,
            "se_pp": 1.5394,
            "ci95_pp": [
              -19.1078,
              -13.0736
            ],
            "exact_estimand_match_to_complier_late": true,
            "estimand": "Local Average Treatment Effect (LATE) auf den Einladungs-Compliers E[Y(1)-Y(0) | A(1)>A(0)]"
          },
          "twosls_adjusted": {
            "identification_status": "ok",
            "identification_diagnostic": "strong_first_stage",
            "weak_iv_warning": false,
            "projected_condition_number": 9.55,
            "effect_pp": -16.2241,
            "se_pp": 1.3884,
            "ci95_pp": [
              -18.9453,
              -13.5029
            ],
            "exact_estimand_match_to_complier_late": true,
            "estimand": "Kovariaten-präzisierter LATE (2SLS) auf den Einladungs-Compliers"
          },
          "twosri_control_function": {
            "identification_status": "ok",
            "identification_diagnostic": "strong_first_stage",
            "weak_iv_warning": false,
            "projected_condition_number": null,
            "effect_pp": -14.8939,
            "se_pp": 0.9466,
            "ci95_pp": [
              -16.7491,
              -13.0386
            ],
            "exact_estimand_match_to_complier_late": false,
            "estimand": "Nichtlinearer Control-Function Average Marginal Effect (2SRI, Terza et al. 2008)"
          }
        }
      },
      "iv_multiseed": {
        "endpoint": "y_noncompletion_h16",
        "n_seeds": 100,
        "n_students_per_seed": 20000,
        "mean_first_stage_f_stat": 2676.19,
        "mean_complier_share_pct": 24.556,
        "max_defier_share_pct": 0.0,
        "estimators": {
          "naive_unadjusted_diff": {
            "endpoint": "y_noncompletion_h16",
            "exact_estimand_match": false,
            "estimand": "Unbereinigte Risikodifferenz E[Y|A=1]-E[Y|A=0] (konfundiert durch Krisen-Selbstselektion)",
            "n_identified_seeds": 100,
            "mean_est_pp": -13.6703,
            "mean_true_complier_late_pp": -13.835,
            "emp_se_pp": 0.6579,
            "share_protective_lt_0_pct": 100.0,
            "bias": null,
            "rmse": null,
            "coverage_95_pct": null,
            "k_covered": null,
            "n_valid_seeds": null,
            "coverage_95_ci_clopper_pearson_pct": null,
            "reference_gap": 0.1648
          },
          "observational_ols_standard": {
            "endpoint": "y_noncompletion_h16",
            "exact_estimand_match": false,
            "estimand": "Bedingte Risikodifferenz auf beobachtbaren Merkmalen X_std (Rest-Confounding durch unbeobachtete soziale Integration)",
            "n_identified_seeds": 100,
            "mean_est_pp": -13.4284,
            "mean_true_complier_late_pp": -13.835,
            "emp_se_pp": 0.6629,
            "share_protective_lt_0_pct": 100.0,
            "bias": null,
            "rmse": null,
            "coverage_95_pct": null,
            "k_covered": null,
            "n_valid_seeds": null,
            "coverage_95_ci_clopper_pearson_pct": null,
            "reference_gap": 0.4066
          },
          "wald_iv": {
            "endpoint": "y_noncompletion_h16",
            "exact_estimand_match": true,
            "estimand": "Local Average Treatment Effect (LATE) auf den Einladungs-Compliers E[Y(1)-Y(0) | A(1)>A(0)]",
            "n_identified_seeds": 100,
            "mean_est_pp": -13.8512,
            "mean_true_complier_late_pp": -13.835,
            "emp_se_pp": 2.4717,
            "share_protective_lt_0_pct": 100.0,
            "bias": -0.0162,
            "rmse": 2.4389,
            "coverage_95_pct": 96.0,
            "k_covered": 96,
            "n_valid_seeds": 100,
            "coverage_95_ci_clopper_pearson_pct": [
              90.07,
              98.9
            ]
          },
          "twosls_adjusted": {
            "endpoint": "y_noncompletion_h16",
            "exact_estimand_match": true,
            "estimand": "Kovariaten-präzisierter LATE (2SLS) auf den Einladungs-Compliers",
            "n_identified_seeds": 100,
            "mean_est_pp": -13.966,
            "mean_true_complier_late_pp": -13.835,
            "emp_se_pp": 2.1299,
            "share_protective_lt_0_pct": 100.0,
            "bias": -0.1309,
            "rmse": 2.0869,
            "coverage_95_pct": 98.0,
            "k_covered": 98,
            "n_valid_seeds": 100,
            "coverage_95_ci_clopper_pearson_pct": [
              92.96,
              99.76
            ]
          },
          "twosri_control_function": {
            "endpoint": "y_noncompletion_h16",
            "exact_estimand_match": false,
            "estimand": "Nichtlinearer Control-Function Average Marginal Effect (2SRI, Terza et al. 2008)",
            "n_identified_seeds": 100,
            "mean_est_pp": -13.5554,
            "mean_true_complier_late_pp": -13.835,
            "emp_se_pp": 1.4665,
            "share_protective_lt_0_pct": 100.0,
            "bias": null,
            "rmse": null,
            "coverage_95_pct": null,
            "k_covered": null,
            "n_valid_seeds": null,
            "coverage_95_ci_clopper_pearson_pct": null,
            "reference_gap": 0.2796
          }
        }
      }
    },
    "fairness_r20": {
      "source_artifact": "outputs/fairness_allocation_v51/metrics/fairness_allocation_summary.json",
      "n_seeds": 20,
      "group_encoding": {
        "erstakademiker": {
          "group_0": "Akademiker-Elternhaus",
          "group_1": "Erstakademiker"
        },
        "migrationshintergrund": {
          "group_0": "ohne Migrationshintergrund",
          "group_1": "mit Migrationshintergrund"
        }
      },
      "baseline_by_group": {
        "erstakademiker": {
          "group_0": {
            "share_of_eligible_pct": {
              "n": 20,
              "mean": 51.84,
              "sd": 0.96,
              "ci95_mean": [
                51.39,
                52.29
              ]
            },
            "baseline_noncomp_B_t2_pct": {
              "n": 20,
              "mean": 26.5,
              "sd": 1.14,
              "ci95_mean": [
                25.97,
                27.03
              ]
            },
            "full_access_noncomp_A_pct": {
              "n": 20,
              "mean": 22.78,
              "sd": 1.23,
              "ci95_mean": [
                22.2,
                23.35
              ]
            },
            "true_full_access_gain_per_1000": {
              "n": 20,
              "mean": 37.25,
              "sd": 4.4,
              "ci95_mean": [
                35.19,
                39.31
              ]
            }
          },
          "group_1": {
            "share_of_eligible_pct": {
              "n": 20,
              "mean": 48.16,
              "sd": 0.96,
              "ci95_mean": [
                47.71,
                48.61
              ]
            },
            "baseline_noncomp_B_t2_pct": {
              "n": 20,
              "mean": 25.51,
              "sd": 1.27,
              "ci95_mean": [
                24.91,
                26.1
              ]
            },
            "full_access_noncomp_A_pct": {
              "n": 20,
              "mean": 20.84,
              "sd": 1.08,
              "ci95_mean": [
                20.33,
                21.35
              ]
            },
            "true_full_access_gain_per_1000": {
              "n": 20,
              "mean": 46.67,
              "sd": 5.38,
              "ci95_mean": [
                44.15,
                49.19
              ]
            }
          }
        },
        "migrationshintergrund": {
          "group_0": {
            "share_of_eligible_pct": {
              "n": 20,
              "mean": 72.14,
              "sd": 0.6,
              "ci95_mean": [
                71.86,
                72.42
              ]
            },
            "baseline_noncomp_B_t2_pct": {
              "n": 20,
              "mean": 25.96,
              "sd": 1.2,
              "ci95_mean": [
                25.39,
                26.52
              ]
            },
            "full_access_noncomp_A_pct": {
              "n": 20,
              "mean": 21.75,
              "sd": 1.1,
              "ci95_mean": [
                21.24,
                22.27
              ]
            },
            "true_full_access_gain_per_1000": {
              "n": 20,
              "mean": 42.03,
              "sd": 4.66,
              "ci95_mean": [
                39.85,
                44.22
              ]
            }
          },
          "group_1": {
            "share_of_eligible_pct": {
              "n": 20,
              "mean": 27.86,
              "sd": 0.6,
              "ci95_mean": [
                27.58,
                28.14
              ]
            },
            "baseline_noncomp_B_t2_pct": {
              "n": 20,
              "mean": 26.19,
              "sd": 1.68,
              "ci95_mean": [
                25.41,
                26.98
              ]
            },
            "full_access_noncomp_A_pct": {
              "n": 20,
              "mean": 22.08,
              "sd": 1.44,
              "ci95_mean": [
                21.41,
                22.75
              ]
            },
            "true_full_access_gain_per_1000": {
              "n": 20,
              "mean": 41.15,
              "sd": 7.69,
              "ci95_mean": [
                37.55,
                44.75
              ]
            }
          }
        }
      },
      "regimes": {
        "headcount_10pct": {
          "admin_rule_2var": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.37,
                  "sd": 0.5,
                  "ci95_mean": [
                    10.13,
                    10.6
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 9.47,
                  "sd": 2.46,
                  "ci95_mean": [
                    8.32,
                    10.62
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 9.13,
                  "sd": 2.29,
                  "ci95_mean": [
                    8.06,
                    10.2
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.61,
                  "sd": 0.53,
                  "ci95_mean": [
                    9.36,
                    9.86
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 12.88,
                  "sd": 3.19,
                  "ci95_mean": [
                    11.39,
                    14.38
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.35,
                  "sd": 3.03,
                  "ci95_mean": [
                    11.94,
                    14.77
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.76,
                "sd": 1.04,
                "ci95_mean": [
                  -1.24,
                  -0.27
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.931,
                "sd": 0.098,
                "ci95_mean": [
                  0.886,
                  0.977
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 3.41,
                "sd": 4.15,
                "ci95_mean": [
                  1.47,
                  5.35
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 11.11,
                "sd": 1.92,
                "ci95_mean": [
                  10.21,
                  12.01
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.97,
                  "sd": 0.45,
                  "ci95_mean": [
                    9.76,
                    10.19
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 11.63,
                  "sd": 2.51,
                  "ci95_mean": [
                    10.46,
                    12.8
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.65,
                  "sd": 2.4,
                  "ci95_mean": [
                    10.53,
                    12.78
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.07,
                  "sd": 1.16,
                  "ci95_mean": [
                    9.53,
                    10.62
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 9.79,
                  "sd": 3.71,
                  "ci95_mean": [
                    8.06,
                    11.53
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 9.62,
                  "sd": 3.08,
                  "ci95_mean": [
                    8.18,
                    11.07
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.1,
                "sd": 1.62,
                "ci95_mean": [
                  -0.66,
                  0.86
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.017,
                "sd": 0.17,
                "ci95_mean": [
                  0.938,
                  1.097
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -1.84,
                "sd": 4.79,
                "ci95_mean": [
                  -4.08,
                  0.4
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 11.11,
                "sd": 1.92,
                "ci95_mean": [
                  10.21,
                  12.01
                ]
              }
            }
          },
          "ml_risk_score": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.77,
                  "sd": 0.67,
                  "ci95_mean": [
                    10.46,
                    11.09
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 8.88,
                  "sd": 2.71,
                  "ci95_mean": [
                    7.61,
                    10.15
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 8.24,
                  "sd": 2.41,
                  "ci95_mean": [
                    7.11,
                    9.36
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.17,
                  "sd": 0.71,
                  "ci95_mean": [
                    8.84,
                    9.5
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 10.45,
                  "sd": 2.83,
                  "ci95_mean": [
                    9.12,
                    11.78
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.29,
                  "sd": 2.76,
                  "ci95_mean": [
                    10.0,
                    12.58
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -1.6,
                "sd": 1.38,
                "ci95_mean": [
                  -2.25,
                  -0.96
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.858,
                "sd": 0.115,
                "ci95_mean": [
                  0.804,
                  0.912
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 1.57,
                "sd": 4.0,
                "ci95_mean": [
                  -0.3,
                  3.44
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 9.63,
                "sd": 1.91,
                "ci95_mean": [
                  8.73,
                  10.52
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.96,
                  "sd": 0.42,
                  "ci95_mean": [
                    9.76,
                    10.16
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 10.08,
                  "sd": 2.23,
                  "ci95_mean": [
                    9.04,
                    11.13
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 10.12,
                  "sd": 2.22,
                  "ci95_mean": [
                    9.08,
                    11.16
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.11,
                  "sd": 1.09,
                  "ci95_mean": [
                    9.6,
                    10.62
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 8.49,
                  "sd": 3.33,
                  "ci95_mean": [
                    6.93,
                    10.05
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 8.31,
                  "sd": 2.9,
                  "ci95_mean": [
                    6.96,
                    9.67
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.15,
                "sd": 1.52,
                "ci95_mean": [
                  -0.56,
                  0.86
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.022,
                "sd": 0.157,
                "ci95_mean": [
                  0.948,
                  1.095
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -1.59,
                "sd": 3.85,
                "ci95_mean": [
                  -3.39,
                  0.21
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 9.63,
                "sd": 1.91,
                "ci95_mean": [
                  8.73,
                  10.52
                ]
              }
            }
          },
          "ml_risk_score_blind": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.36,
                  "sd": 0.47,
                  "ci95_mean": [
                    10.15,
                    10.58
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 8.17,
                  "sd": 2.49,
                  "ci95_mean": [
                    7.01,
                    9.34
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 7.89,
                  "sd": 2.38,
                  "ci95_mean": [
                    6.77,
                    9.0
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.61,
                  "sd": 0.49,
                  "ci95_mean": [
                    9.38,
                    9.84
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 11.73,
                  "sd": 2.12,
                  "ci95_mean": [
                    10.74,
                    12.72
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.18,
                  "sd": 2.08,
                  "ci95_mean": [
                    11.21,
                    13.15
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.75,
                "sd": 0.96,
                "ci95_mean": [
                  -1.2,
                  -0.3
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.931,
                "sd": 0.09,
                "ci95_mean": [
                  0.889,
                  0.974
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 3.55,
                "sd": 3.34,
                "ci95_mean": [
                  1.99,
                  5.12
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 9.88,
                "sd": 1.6,
                "ci95_mean": [
                  9.13,
                  10.63
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.98,
                  "sd": 0.38,
                  "ci95_mean": [
                    9.81,
                    10.16
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 10.45,
                  "sd": 1.83,
                  "ci95_mean": [
                    9.6,
                    11.31
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 10.48,
                  "sd": 1.87,
                  "ci95_mean": [
                    9.61,
                    11.35
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.05,
                  "sd": 0.97,
                  "ci95_mean": [
                    9.59,
                    10.5
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 8.42,
                  "sd": 3.1,
                  "ci95_mean": [
                    6.97,
                    9.87
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 8.34,
                  "sd": 2.79,
                  "ci95_mean": [
                    7.04,
                    9.65
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.06,
                "sd": 1.35,
                "ci95_mean": [
                  -0.57,
                  0.69
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.011,
                "sd": 0.139,
                "ci95_mean": [
                  0.946,
                  1.076
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -2.03,
                "sd": 3.53,
                "ci95_mean": [
                  -3.68,
                  -0.38
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 9.88,
                "sd": 1.6,
                "ci95_mean": [
                  9.13,
                  10.63
                ]
              }
            }
          },
          "t_learner_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.35,
                  "sd": 1.54,
                  "ci95_mean": [
                    8.63,
                    10.07
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 11.3,
                  "sd": 4.14,
                  "ci95_mean": [
                    9.36,
                    13.24
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.83,
                  "sd": 3.34,
                  "ci95_mean": [
                    10.27,
                    13.39
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.68,
                  "sd": 1.63,
                  "ci95_mean": [
                    9.91,
                    11.44
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 15.54,
                  "sd": 3.72,
                  "ci95_mean": [
                    13.8,
                    17.29
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 14.63,
                  "sd": 3.0,
                  "ci95_mean": [
                    13.23,
                    16.04
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 1.33,
                "sd": 3.17,
                "ci95_mean": [
                  -0.16,
                  2.82
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.204,
                "sd": 0.399,
                "ci95_mean": [
                  1.017,
                  1.39
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 4.25,
                "sd": 5.9,
                "ci95_mean": [
                  1.48,
                  7.01
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 13.36,
                "sd": 2.6,
                "ci95_mean": [
                  12.15,
                  14.58
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.97,
                  "sd": 0.52,
                  "ci95_mean": [
                    9.73,
                    10.22
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 13.41,
                  "sd": 2.98,
                  "ci95_mean": [
                    12.01,
                    14.8
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.5,
                  "sd": 3.2,
                  "ci95_mean": [
                    12.0,
                    14.99
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.08,
                  "sd": 1.34,
                  "ci95_mean": [
                    9.46,
                    10.71
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 13.31,
                  "sd": 4.0,
                  "ci95_mean": [
                    11.44,
                    15.18
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.3,
                  "sd": 3.81,
                  "ci95_mean": [
                    11.51,
                    15.08
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.11,
                "sd": 1.86,
                "ci95_mean": [
                  -0.76,
                  0.98
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.02,
                "sd": 0.186,
                "ci95_mean": [
                  0.933,
                  1.107
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -0.1,
                "sd": 4.51,
                "ci95_mean": [
                  -2.21,
                  2.01
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 13.36,
                "sd": 2.6,
                "ci95_mean": [
                  12.15,
                  14.58
                ]
              }
            }
          },
          "dr_aipw_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.0,
                  "sd": 1.18,
                  "ci95_mean": [
                    9.45,
                    10.55
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 11.45,
                  "sd": 3.95,
                  "ci95_mean": [
                    9.6,
                    13.3
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.32,
                  "sd": 3.42,
                  "ci95_mean": [
                    9.72,
                    12.92
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.0,
                  "sd": 1.25,
                  "ci95_mean": [
                    9.41,
                    10.59
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 14.82,
                  "sd": 5.48,
                  "ci95_mean": [
                    12.25,
                    17.38
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 14.81,
                  "sd": 5.09,
                  "ci95_mean": [
                    12.43,
                    17.2
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.0,
                "sd": 2.43,
                "ci95_mean": [
                  -1.14,
                  1.14
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.028,
                "sd": 0.255,
                "ci95_mean": [
                  0.909,
                  1.148
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 3.37,
                "sd": 6.26,
                "ci95_mean": [
                  0.44,
                  6.29
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 13.08,
                "sd": 3.56,
                "ci95_mean": [
                  11.41,
                  14.74
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.99,
                  "sd": 0.72,
                  "ci95_mean": [
                    9.65,
                    10.33
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 13.39,
                  "sd": 4.32,
                  "ci95_mean": [
                    11.37,
                    15.41
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.34,
                  "sd": 4.09,
                  "ci95_mean": [
                    11.43,
                    15.25
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.04,
                  "sd": 1.89,
                  "ci95_mean": [
                    9.15,
                    10.92
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 12.31,
                  "sd": 4.25,
                  "ci95_mean": [
                    10.32,
                    14.3
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.25,
                  "sd": 3.29,
                  "ci95_mean": [
                    10.71,
                    13.79
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.05,
                "sd": 2.61,
                "ci95_mean": [
                  -1.17,
                  1.27
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.025,
                "sd": 0.288,
                "ci95_mean": [
                  0.89,
                  1.159
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -1.08,
                "sd": 5.34,
                "ci95_mean": [
                  -3.57,
                  1.42
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 13.08,
                "sd": 3.56,
                "ci95_mean": [
                  11.41,
                  14.74
                ]
              }
            }
          },
          "dr_aipw_cate_blind": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.94,
                  "sd": 0.83,
                  "ci95_mean": [
                    9.55,
                    10.33
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 11.14,
                  "sd": 3.25,
                  "ci95_mean": [
                    9.62,
                    12.66
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.19,
                  "sd": 3.33,
                  "ci95_mean": [
                    9.63,
                    12.75
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.07,
                  "sd": 0.87,
                  "ci95_mean": [
                    9.66,
                    10.47
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 14.55,
                  "sd": 4.94,
                  "ci95_mean": [
                    12.24,
                    16.87
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 14.38,
                  "sd": 4.29,
                  "ci95_mean": [
                    12.37,
                    16.39
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.12,
                "sd": 1.7,
                "ci95_mean": [
                  -0.67,
                  0.92
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.027,
                "sd": 0.188,
                "ci95_mean": [
                  0.939,
                  1.115
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 3.41,
                "sd": 4.79,
                "ci95_mean": [
                  1.17,
                  5.66
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 12.79,
                "sd": 3.38,
                "ci95_mean": [
                  11.21,
                  14.37
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.95,
                  "sd": 0.3,
                  "ci95_mean": [
                    9.81,
                    10.09
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 12.94,
                  "sd": 4.06,
                  "ci95_mean": [
                    11.04,
                    14.83
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.99,
                  "sd": 4.01,
                  "ci95_mean": [
                    11.12,
                    14.87
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.14,
                  "sd": 0.77,
                  "ci95_mean": [
                    9.78,
                    10.5
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 12.44,
                  "sd": 3.64,
                  "ci95_mean": [
                    10.73,
                    14.15
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.24,
                  "sd": 3.35,
                  "ci95_mean": [
                    10.67,
                    13.81
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.19,
                "sd": 1.07,
                "ci95_mean": [
                  -0.31,
                  0.69
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.022,
                "sd": 0.108,
                "ci95_mean": [
                  0.971,
                  1.073
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -0.49,
                "sd": 4.48,
                "ci95_mean": [
                  -2.59,
                  1.6
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 12.79,
                "sd": 3.38,
                "ci95_mean": [
                  11.21,
                  14.37
                ]
              }
            }
          },
          "pilot_regime_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 8.83,
                  "sd": 1.82,
                  "ci95_mean": [
                    7.98,
                    9.68
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 13.84,
                  "sd": 4.46,
                  "ci95_mean": [
                    11.75,
                    15.93
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 15.46,
                  "sd": 3.2,
                  "ci95_mean": [
                    13.97,
                    16.96
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 11.23,
                  "sd": 1.94,
                  "ci95_mean": [
                    10.33,
                    12.14
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 20.85,
                  "sd": 5.27,
                  "ci95_mean": [
                    18.38,
                    23.31
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 18.59,
                  "sd": 3.69,
                  "ci95_mean": [
                    16.86,
                    20.31
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 2.4,
                "sd": 3.76,
                "ci95_mean": [
                  0.64,
                  4.17
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.417,
                "sd": 0.785,
                "ci95_mean": [
                  1.05,
                  1.785
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 7.01,
                "sd": 8.27,
                "ci95_mean": [
                  3.14,
                  10.88
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 17.24,
                "sd": 2.55,
                "ci95_mean": [
                  16.05,
                  18.44
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.05,
                  "sd": 0.52,
                  "ci95_mean": [
                    9.81,
                    10.3
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 17.73,
                  "sd": 2.68,
                  "ci95_mean": [
                    16.48,
                    18.98
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 17.73,
                  "sd": 3.08,
                  "ci95_mean": [
                    16.29,
                    19.17
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.87,
                  "sd": 1.37,
                  "ci95_mean": [
                    9.23,
                    10.51
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 16.02,
                  "sd": 5.62,
                  "ci95_mean": [
                    13.39,
                    18.65
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 16.19,
                  "sd": 5.17,
                  "ci95_mean": [
                    13.77,
                    18.61
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.19,
                "sd": 1.88,
                "ci95_mean": [
                  -1.07,
                  0.69
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.99,
                "sd": 0.188,
                "ci95_mean": [
                  0.903,
                  1.078
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -1.71,
                "sd": 6.07,
                "ci95_mean": [
                  -4.55,
                  1.13
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 17.24,
                "sd": 2.55,
                "ci95_mean": [
                  16.05,
                  18.44
                ]
              }
            }
          },
          "oracle_features_paired_learner": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 8.31,
                  "sd": 1.2,
                  "ci95_mean": [
                    7.74,
                    8.87
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 15.06,
                  "sd": 3.98,
                  "ci95_mean": [
                    13.2,
                    16.92
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 18.03,
                  "sd": 3.68,
                  "ci95_mean": [
                    16.31,
                    19.76
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 11.8,
                  "sd": 1.29,
                  "ci95_mean": [
                    11.2,
                    12.41
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 25.05,
                  "sd": 3.81,
                  "ci95_mean": [
                    23.27,
                    26.83
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 21.34,
                  "sd": 3.16,
                  "ci95_mean": [
                    19.86,
                    22.82
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 3.5,
                "sd": 2.5,
                "ci95_mean": [
                  2.33,
                  4.67
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.471,
                "sd": 0.371,
                "ci95_mean": [
                  1.298,
                  1.644
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 9.99,
                "sd": 5.82,
                "ci95_mean": [
                  7.26,
                  12.72
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 19.89,
                "sd": 2.56,
                "ci95_mean": [
                  18.69,
                  21.09
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 10.03,
                  "sd": 0.4,
                  "ci95_mean": [
                    9.85,
                    10.22
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 20.71,
                  "sd": 2.89,
                  "ci95_mean": [
                    19.35,
                    22.06
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 20.63,
                  "sd": 2.69,
                  "ci95_mean": [
                    19.37,
                    21.89
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 9.92,
                  "sd": 1.04,
                  "ci95_mean": [
                    9.43,
                    10.41
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 17.8,
                  "sd": 4.97,
                  "ci95_mean": [
                    15.47,
                    20.12
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 17.92,
                  "sd": 4.68,
                  "ci95_mean": [
                    15.73,
                    20.12
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.11,
                "sd": 1.43,
                "ci95_mean": [
                  -0.79,
                  0.56
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.994,
                "sd": 0.144,
                "ci95_mean": [
                  0.926,
                  1.062
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -2.91,
                "sd": 5.6,
                "ci95_mean": [
                  -5.53,
                  -0.29
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 19.89,
                "sd": 2.56,
                "ci95_mean": [
                  18.69,
                  21.09
                ]
              }
            }
          }
        },
        "headcount_20pct": {
          "admin_rule_2var": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.49,
                  "sd": 0.58,
                  "ci95_mean": [
                    20.22,
                    20.76
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 24.28,
                  "sd": 3.21,
                  "ci95_mean": [
                    22.77,
                    25.78
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.85,
                  "sd": 1.57,
                  "ci95_mean": [
                    11.12,
                    12.59
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.48,
                  "sd": 0.63,
                  "ci95_mean": [
                    19.19,
                    19.77
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 31.82,
                  "sd": 4.6,
                  "ci95_mean": [
                    29.67,
                    33.97
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 16.31,
                  "sd": 2.16,
                  "ci95_mean": [
                    15.3,
                    17.32
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -1.01,
                "sd": 1.21,
                "ci95_mean": [
                  -1.57,
                  -0.44
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.952,
                "sd": 0.058,
                "ci95_mean": [
                  0.925,
                  0.979
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 7.54,
                "sd": 5.89,
                "ci95_mean": [
                  4.79,
                  10.3
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 27.9,
                "sd": 2.61,
                "ci95_mean": [
                  26.68,
                  29.12
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.95,
                  "sd": 0.51,
                  "ci95_mean": [
                    19.71,
                    20.18
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 28.61,
                  "sd": 3.58,
                  "ci95_mean": [
                    26.94,
                    30.29
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 14.34,
                  "sd": 1.72,
                  "ci95_mean": [
                    13.53,
                    15.14
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.15,
                  "sd": 1.32,
                  "ci95_mean": [
                    19.53,
                    20.76
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 26.13,
                  "sd": 6.21,
                  "ci95_mean": [
                    23.22,
                    29.03
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.9,
                  "sd": 2.59,
                  "ci95_mean": [
                    11.68,
                    14.11
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.2,
                "sd": 1.82,
                "ci95_mean": [
                  -0.66,
                  1.05
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.012,
                "sd": 0.092,
                "ci95_mean": [
                  0.969,
                  1.055
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -2.48,
                "sd": 8.08,
                "ci95_mean": [
                  -6.27,
                  1.3
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 27.9,
                "sd": 2.61,
                "ci95_mean": [
                  26.68,
                  29.12
                ]
              }
            }
          },
          "ml_risk_score": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 21.08,
                  "sd": 0.73,
                  "ci95_mean": [
                    20.74,
                    21.42
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 25.1,
                  "sd": 3.47,
                  "ci95_mean": [
                    23.48,
                    26.73
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.91,
                  "sd": 1.58,
                  "ci95_mean": [
                    11.17,
                    12.65
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 18.84,
                  "sd": 0.79,
                  "ci95_mean": [
                    18.47,
                    19.21
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 28.52,
                  "sd": 3.55,
                  "ci95_mean": [
                    26.86,
                    30.18
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 15.15,
                  "sd": 1.92,
                  "ci95_mean": [
                    14.25,
                    16.05
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -2.24,
                "sd": 1.51,
                "ci95_mean": [
                  -2.95,
                  -1.53
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.896,
                "sd": 0.07,
                "ci95_mean": [
                  0.863,
                  0.929
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 3.42,
                "sd": 4.81,
                "ci95_mean": [
                  1.17,
                  5.67
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 26.74,
                "sd": 2.56,
                "ci95_mean": [
                  25.55,
                  27.94
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.03,
                  "sd": 0.44,
                  "ci95_mean": [
                    19.82,
                    20.24
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 27.41,
                  "sd": 3.41,
                  "ci95_mean": [
                    25.82,
                    29.01
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.68,
                  "sd": 1.62,
                  "ci95_mean": [
                    12.92,
                    14.43
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.92,
                  "sd": 1.15,
                  "ci95_mean": [
                    19.39,
                    20.46
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 25.1,
                  "sd": 5.48,
                  "ci95_mean": [
                    22.53,
                    27.67
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.56,
                  "sd": 2.47,
                  "ci95_mean": [
                    11.41,
                    13.72
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.11,
                "sd": 1.59,
                "ci95_mean": [
                  -0.85,
                  0.63
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.996,
                "sd": 0.08,
                "ci95_mean": [
                  0.959,
                  1.033
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -2.31,
                "sd": 7.11,
                "ci95_mean": [
                  -5.64,
                  1.01
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 26.74,
                "sd": 2.56,
                "ci95_mean": [
                  25.55,
                  27.94
                ]
              }
            }
          },
          "ml_risk_score_blind": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.63,
                  "sd": 0.68,
                  "ci95_mean": [
                    20.31,
                    20.95
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 24.44,
                  "sd": 3.41,
                  "ci95_mean": [
                    22.85,
                    26.04
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.85,
                  "sd": 1.61,
                  "ci95_mean": [
                    11.1,
                    12.6
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.32,
                  "sd": 0.73,
                  "ci95_mean": [
                    18.98,
                    19.67
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 29.26,
                  "sd": 3.56,
                  "ci95_mean": [
                    27.59,
                    30.93
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 15.15,
                  "sd": 1.82,
                  "ci95_mean": [
                    14.3,
                    16.0
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -1.31,
                "sd": 1.41,
                "ci95_mean": [
                  -1.97,
                  -0.65
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.939,
                "sd": 0.069,
                "ci95_mean": [
                  0.907,
                  0.971
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 4.82,
                "sd": 4.93,
                "ci95_mean": [
                  2.51,
                  7.13
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 26.76,
                "sd": 2.46,
                "ci95_mean": [
                  25.61,
                  27.92
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.03,
                  "sd": 0.44,
                  "ci95_mean": [
                    19.83,
                    20.24
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 27.41,
                  "sd": 3.43,
                  "ci95_mean": [
                    25.81,
                    29.01
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.68,
                  "sd": 1.65,
                  "ci95_mean": [
                    12.91,
                    14.45
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.92,
                  "sd": 1.13,
                  "ci95_mean": [
                    19.39,
                    20.46
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 25.16,
                  "sd": 5.62,
                  "ci95_mean": [
                    22.53,
                    27.8
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.57,
                  "sd": 2.46,
                  "ci95_mean": [
                    11.42,
                    13.72
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.11,
                "sd": 1.57,
                "ci95_mean": [
                  -0.84,
                  0.63
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.996,
                "sd": 0.079,
                "ci95_mean": [
                  0.959,
                  1.033
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -2.25,
                "sd": 7.44,
                "ci95_mean": [
                  -5.73,
                  1.24
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 26.76,
                "sd": 2.46,
                "ci95_mean": [
                  25.61,
                  27.92
                ]
              }
            }
          },
          "t_learner_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.32,
                  "sd": 2.21,
                  "ci95_mean": [
                    18.28,
                    20.35
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 18.3,
                  "sd": 4.51,
                  "ci95_mean": [
                    16.19,
                    20.41
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 9.4,
                  "sd": 1.79,
                  "ci95_mean": [
                    8.56,
                    10.24
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.71,
                  "sd": 2.37,
                  "ci95_mean": [
                    19.6,
                    21.81
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 24.24,
                  "sd": 5.06,
                  "ci95_mean": [
                    21.87,
                    26.6
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.74,
                  "sd": 2.24,
                  "ci95_mean": [
                    10.69,
                    12.79
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 1.39,
                "sd": 4.58,
                "ci95_mean": [
                  -0.75,
                  3.53
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.097,
                "sd": 0.236,
                "ci95_mean": [
                  0.987,
                  1.208
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 5.93,
                "sd": 7.01,
                "ci95_mean": [
                  2.65,
                  9.21
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 21.17,
                "sd": 3.24,
                "ci95_mean": [
                  19.66,
                  22.69
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.95,
                  "sd": 0.84,
                  "ci95_mean": [
                    19.56,
                    20.34
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 21.46,
                  "sd": 3.72,
                  "ci95_mean": [
                    19.72,
                    23.2
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 10.77,
                  "sd": 1.91,
                  "ci95_mean": [
                    9.88,
                    11.67
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.12,
                  "sd": 2.17,
                  "ci95_mean": [
                    19.11,
                    21.14
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 20.49,
                  "sd": 5.33,
                  "ci95_mean": [
                    17.99,
                    22.98
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 10.22,
                  "sd": 2.59,
                  "ci95_mean": [
                    9.0,
                    11.43
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.17,
                "sd": 3.01,
                "ci95_mean": [
                  -1.23,
                  1.58
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.015,
                "sd": 0.151,
                "ci95_mean": [
                  0.944,
                  1.085
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -0.97,
                "sd": 6.05,
                "ci95_mean": [
                  -3.8,
                  1.86
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 21.17,
                "sd": 3.24,
                "ci95_mean": [
                  19.66,
                  22.69
                ]
              }
            }
          },
          "dr_aipw_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.1,
                  "sd": 2.18,
                  "ci95_mean": [
                    19.08,
                    21.12
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 21.4,
                  "sd": 4.68,
                  "ci95_mean": [
                    19.21,
                    23.59
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 10.62,
                  "sd": 1.97,
                  "ci95_mean": [
                    9.7,
                    11.54
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.86,
                  "sd": 2.33,
                  "ci95_mean": [
                    18.77,
                    20.96
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 26.67,
                  "sd": 6.13,
                  "ci95_mean": [
                    23.79,
                    29.54
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.43,
                  "sd": 2.84,
                  "ci95_mean": [
                    12.1,
                    14.76
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.24,
                "sd": 4.51,
                "ci95_mean": [
                  -2.35,
                  1.87
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.011,
                "sd": 0.222,
                "ci95_mean": [
                  0.907,
                  1.114
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 5.27,
                "sd": 7.86,
                "ci95_mean": [
                  1.59,
                  8.95
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 23.95,
                "sd": 3.73,
                "ci95_mean": [
                  22.2,
                  25.7
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.93,
                  "sd": 0.96,
                  "ci95_mean": [
                    19.49,
                    20.38
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 24.28,
                  "sd": 4.56,
                  "ci95_mean": [
                    22.15,
                    26.42
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.17,
                  "sd": 2.21,
                  "ci95_mean": [
                    11.14,
                    13.21
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.17,
                  "sd": 2.49,
                  "ci95_mean": [
                    19.0,
                    21.33
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 23.14,
                  "sd": 4.69,
                  "ci95_mean": [
                    20.94,
                    25.33
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.64,
                  "sd": 2.76,
                  "ci95_mean": [
                    10.35,
                    12.93
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.23,
                "sd": 3.45,
                "ci95_mean": [
                  -1.38,
                  1.85
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.02,
                "sd": 0.186,
                "ci95_mean": [
                  0.933,
                  1.107
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -1.15,
                "sd": 5.97,
                "ci95_mean": [
                  -3.94,
                  1.65
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 23.95,
                "sd": 3.73,
                "ci95_mean": [
                  22.2,
                  25.7
                ]
              }
            }
          },
          "dr_aipw_cate_blind": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.24,
                  "sd": 0.8,
                  "ci95_mean": [
                    19.86,
                    20.61
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 20.82,
                  "sd": 3.6,
                  "ci95_mean": [
                    19.13,
                    22.5
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 10.27,
                  "sd": 1.66,
                  "ci95_mean": [
                    9.5,
                    11.05
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.75,
                  "sd": 0.86,
                  "ci95_mean": [
                    19.35,
                    20.15
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 27.15,
                  "sd": 5.73,
                  "ci95_mean": [
                    24.46,
                    29.83
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.77,
                  "sd": 2.89,
                  "ci95_mean": [
                    12.42,
                    15.13
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.49,
                "sd": 1.66,
                "ci95_mean": [
                  -1.27,
                  0.29
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.979,
                "sd": 0.082,
                "ci95_mean": [
                  0.94,
                  1.017
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 6.33,
                "sd": 5.79,
                "ci95_mean": [
                  3.62,
                  9.04
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 23.86,
                "sd": 3.76,
                "ci95_mean": [
                  22.1,
                  25.62
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.02,
                  "sd": 0.38,
                  "ci95_mean": [
                    19.85,
                    20.2
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 24.49,
                  "sd": 4.46,
                  "ci95_mean": [
                    22.4,
                    26.58
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.23,
                  "sd": 2.22,
                  "ci95_mean": [
                    11.19,
                    13.27
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.94,
                  "sd": 0.99,
                  "ci95_mean": [
                    19.48,
                    20.4
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 22.29,
                  "sd": 4.66,
                  "ci95_mean": [
                    20.1,
                    24.47
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.18,
                  "sd": 2.29,
                  "ci95_mean": [
                    10.11,
                    12.25
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.09,
                "sd": 1.36,
                "ci95_mean": [
                  -0.72,
                  0.55
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.997,
                "sd": 0.068,
                "ci95_mean": [
                  0.965,
                  1.029
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -2.2,
                "sd": 5.52,
                "ci95_mean": [
                  -4.79,
                  0.38
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 23.86,
                "sd": 3.76,
                "ci95_mean": [
                  22.1,
                  25.62
                ]
              }
            }
          },
          "pilot_regime_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 18.95,
                  "sd": 1.64,
                  "ci95_mean": [
                    18.19,
                    19.72
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 25.01,
                  "sd": 5.72,
                  "ci95_mean": [
                    22.33,
                    27.69
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.13,
                  "sd": 2.44,
                  "ci95_mean": [
                    11.99,
                    14.27
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 21.1,
                  "sd": 1.76,
                  "ci95_mean": [
                    20.28,
                    21.93
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 33.64,
                  "sd": 5.78,
                  "ci95_mean": [
                    30.93,
                    36.34
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 15.99,
                  "sd": 2.7,
                  "ci95_mean": [
                    14.72,
                    17.25
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 2.15,
                "sd": 3.4,
                "ci95_mean": [
                  0.55,
                  3.74
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.131,
                "sd": 0.215,
                "ci95_mean": [
                  1.03,
                  1.231
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 8.63,
                "sd": 7.89,
                "ci95_mean": [
                  4.94,
                  12.32
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 29.18,
                "sd": 4.19,
                "ci95_mean": [
                  27.22,
                  31.14
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.95,
                  "sd": 0.52,
                  "ci95_mean": [
                    19.71,
                    20.2
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 29.88,
                  "sd": 4.69,
                  "ci95_mean": [
                    27.69,
                    32.08
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 15.0,
                  "sd": 2.45,
                  "ci95_mean": [
                    13.85,
                    16.14
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.13,
                  "sd": 1.35,
                  "ci95_mean": [
                    19.49,
                    20.76
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 27.41,
                  "sd": 6.79,
                  "ci95_mean": [
                    24.23,
                    30.58
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.54,
                  "sd": 2.98,
                  "ci95_mean": [
                    12.15,
                    14.94
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.18,
                "sd": 1.87,
                "ci95_mean": [
                  -0.7,
                  1.05
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.011,
                "sd": 0.094,
                "ci95_mean": [
                  0.967,
                  1.055
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -2.47,
                "sd": 7.44,
                "ci95_mean": [
                  -5.96,
                  1.01
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 29.18,
                "sd": 4.19,
                "ci95_mean": [
                  27.22,
                  31.14
                ]
              }
            }
          },
          "oracle_features_paired_learner": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.09,
                  "sd": 0.91,
                  "ci95_mean": [
                    18.66,
                    19.52
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 28.16,
                  "sd": 3.85,
                  "ci95_mean": [
                    26.36,
                    29.96
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 14.78,
                  "sd": 2.09,
                  "ci95_mean": [
                    13.8,
                    15.76
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.97,
                  "sd": 0.99,
                  "ci95_mean": [
                    20.51,
                    21.43
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 37.39,
                  "sd": 4.37,
                  "ci95_mean": [
                    35.34,
                    39.44
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 17.85,
                  "sd": 2.1,
                  "ci95_mean": [
                    16.87,
                    18.83
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 1.88,
                "sd": 1.9,
                "ci95_mean": [
                  0.99,
                  2.77
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.103,
                "sd": 0.107,
                "ci95_mean": [
                  1.053,
                  1.154
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 9.23,
                "sd": 5.15,
                "ci95_mean": [
                  6.82,
                  11.64
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 32.61,
                "sd": 3.19,
                "ci95_mean": [
                  31.11,
                  34.1
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 19.87,
                  "sd": 0.45,
                  "ci95_mean": [
                    19.66,
                    20.08
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 33.36,
                  "sd": 3.8,
                  "ci95_mean": [
                    31.58,
                    35.14
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 16.78,
                  "sd": 1.73,
                  "ci95_mean": [
                    15.97,
                    17.59
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 20.36,
                  "sd": 1.19,
                  "ci95_mean": [
                    19.8,
                    20.91
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 30.7,
                  "sd": 6.74,
                  "ci95_mean": [
                    27.55,
                    33.85
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 15.06,
                  "sd": 3.09,
                  "ci95_mean": [
                    13.61,
                    16.5
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.49,
                "sd": 1.64,
                "ci95_mean": [
                  -0.28,
                  1.25
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.026,
                "sd": 0.082,
                "ci95_mean": [
                  0.988,
                  1.065
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -2.66,
                "sd": 7.96,
                "ci95_mean": [
                  -6.39,
                  1.07
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 32.61,
                "sd": 3.19,
                "ci95_mean": [
                  31.11,
                  34.1
                ]
              }
            }
          }
        },
        "hour_budget_10pct_greedy": {
          "admin_rule_2var": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.39,
                  "sd": 0.48,
                  "ci95_mean": [
                    5.16,
                    5.61
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 2.96,
                  "sd": 1.11,
                  "ci95_mean": [
                    2.44,
                    3.48
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 5.53,
                  "sd": 2.09,
                  "ci95_mean": [
                    4.55,
                    6.51
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 4.92,
                  "sd": 0.56,
                  "ci95_mean": [
                    4.66,
                    5.19
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 3.89,
                  "sd": 1.69,
                  "ci95_mean": [
                    3.1,
                    4.68
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 8.01,
                  "sd": 3.64,
                  "ci95_mean": [
                    6.31,
                    9.71
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.46,
                "sd": 0.96,
                "ci95_mean": [
                  -0.91,
                  -0.02
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.927,
                "sd": 0.172,
                "ci95_mean": [
                  0.847,
                  1.008
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 0.93,
                "sd": 1.98,
                "ci95_mean": [
                  -0.0,
                  1.85
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 3.41,
                "sd": 1.02,
                "ci95_mean": [
                  2.93,
                  3.88
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.08,
                  "sd": 0.39,
                  "ci95_mean": [
                    4.9,
                    5.26
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 3.4,
                  "sd": 1.16,
                  "ci95_mean": [
                    2.86,
                    3.95
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 6.77,
                  "sd": 2.54,
                  "ci95_mean": [
                    5.58,
                    7.96
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.38,
                  "sd": 0.94,
                  "ci95_mean": [
                    4.94,
                    5.82
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 3.43,
                  "sd": 1.66,
                  "ci95_mean": [
                    2.65,
                    4.21
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 6.46,
                  "sd": 3.31,
                  "ci95_mean": [
                    4.92,
                    8.01
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.3,
                "sd": 1.25,
                "ci95_mean": [
                  -0.28,
                  0.89
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.076,
                "sd": 0.254,
                "ci95_mean": [
                  0.957,
                  1.195
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 0.03,
                "sd": 1.88,
                "ci95_mean": [
                  -0.85,
                  0.91
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 3.41,
                "sd": 1.02,
                "ci95_mean": [
                  2.93,
                  3.88
                ]
              }
            }
          },
          "ml_risk_score": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 6.0,
                  "sd": 0.58,
                  "ci95_mean": [
                    5.73,
                    6.28
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 2.72,
                  "sd": 1.25,
                  "ci95_mean": [
                    2.13,
                    3.3
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 4.48,
                  "sd": 1.93,
                  "ci95_mean": [
                    3.57,
                    5.38
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 4.94,
                  "sd": 0.68,
                  "ci95_mean": [
                    4.62,
                    5.26
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 2.89,
                  "sd": 1.36,
                  "ci95_mean": [
                    2.25,
                    3.52
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 5.7,
                  "sd": 2.28,
                  "ci95_mean": [
                    4.63,
                    6.77
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -1.07,
                "sd": 1.22,
                "ci95_mean": [
                  -1.63,
                  -0.5
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.839,
                "sd": 0.186,
                "ci95_mean": [
                  0.752,
                  0.926
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 0.17,
                "sd": 2.16,
                "ci95_mean": [
                  -0.84,
                  1.18
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 2.8,
                "sd": 0.73,
                "ci95_mean": [
                  2.45,
                  3.14
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.4,
                  "sd": 0.38,
                  "ci95_mean": [
                    5.23,
                    5.58
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 3.0,
                  "sd": 1.09,
                  "ci95_mean": [
                    2.49,
                    3.51
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 5.59,
                  "sd": 2.12,
                  "ci95_mean": [
                    4.59,
                    6.58
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.71,
                  "sd": 0.77,
                  "ci95_mean": [
                    5.35,
                    6.07
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 2.27,
                  "sd": 1.33,
                  "ci95_mean": [
                    1.65,
                    2.89
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 3.96,
                  "sd": 2.14,
                  "ci95_mean": [
                    2.96,
                    4.96
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.31,
                "sd": 1.08,
                "ci95_mean": [
                  -0.2,
                  0.81
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.068,
                "sd": 0.201,
                "ci95_mean": [
                  0.974,
                  1.162
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -0.73,
                "sd": 2.02,
                "ci95_mean": [
                  -1.68,
                  0.21
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 2.8,
                "sd": 0.73,
                "ci95_mean": [
                  2.45,
                  3.14
                ]
              }
            }
          },
          "dr_aipw_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.86,
                  "sd": 1.3,
                  "ci95_mean": [
                    5.25,
                    6.46
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 6.81,
                  "sd": 3.05,
                  "ci95_mean": [
                    5.38,
                    8.24
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.53,
                  "sd": 3.97,
                  "ci95_mean": [
                    9.67,
                    13.39
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.75,
                  "sd": 1.08,
                  "ci95_mean": [
                    5.24,
                    6.25
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 8.39,
                  "sd": 3.59,
                  "ci95_mean": [
                    6.71,
                    10.07
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 14.45,
                  "sd": 5.55,
                  "ci95_mean": [
                    11.85,
                    17.05
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.11,
                "sd": 2.19,
                "ci95_mean": [
                  -1.13,
                  0.92
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.064,
                "sd": 0.433,
                "ci95_mean": [
                  0.861,
                  1.266
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 1.58,
                "sd": 5.45,
                "ci95_mean": [
                  -0.97,
                  4.13
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 7.58,
                "sd": 1.91,
                "ci95_mean": [
                  6.68,
                  8.47
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.68,
                  "sd": 0.69,
                  "ci95_mean": [
                    5.36,
                    6.0
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 7.6,
                  "sd": 2.23,
                  "ci95_mean": [
                    6.56,
                    8.65
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.4,
                  "sd": 3.71,
                  "ci95_mean": [
                    11.67,
                    15.14
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 6.14,
                  "sd": 1.13,
                  "ci95_mean": [
                    5.61,
                    6.67
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 7.52,
                  "sd": 3.4,
                  "ci95_mean": [
                    5.93,
                    9.12
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 12.28,
                  "sd": 4.79,
                  "ci95_mean": [
                    10.04,
                    14.52
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.46,
                "sd": 1.53,
                "ci95_mean": [
                  -0.25,
                  1.18
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.11,
                "sd": 0.334,
                "ci95_mean": [
                  0.953,
                  1.266
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -0.08,
                "sd": 3.96,
                "ci95_mean": [
                  -1.93,
                  1.77
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 7.58,
                "sd": 1.91,
                "ci95_mean": [
                  6.68,
                  8.47
                ]
              }
            }
          },
          "dr_aipw_cate_blind": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.69,
                  "sd": 0.68,
                  "ci95_mean": [
                    5.37,
                    6.01
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 6.53,
                  "sd": 2.43,
                  "ci95_mean": [
                    5.39,
                    7.66
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.55,
                  "sd": 4.06,
                  "ci95_mean": [
                    9.65,
                    13.45
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.75,
                  "sd": 0.92,
                  "ci95_mean": [
                    5.32,
                    6.18
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 7.81,
                  "sd": 3.56,
                  "ci95_mean": [
                    6.15,
                    9.48
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.5,
                  "sd": 5.68,
                  "ci95_mean": [
                    10.84,
                    16.16
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.06,
                "sd": 1.33,
                "ci95_mean": [
                  -0.56,
                  0.68
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.034,
                "sd": 0.263,
                "ci95_mean": [
                  0.911,
                  1.157
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 1.29,
                "sd": 3.55,
                "ci95_mean": [
                  -0.37,
                  2.95
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 7.14,
                "sd": 2.45,
                "ci95_mean": [
                  6.0,
                  8.29
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.7,
                  "sd": 0.48,
                  "ci95_mean": [
                    5.47,
                    5.92
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 7.43,
                  "sd": 2.96,
                  "ci95_mean": [
                    6.04,
                    8.82
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 13.09,
                  "sd": 5.13,
                  "ci95_mean": [
                    10.69,
                    15.49
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.78,
                  "sd": 0.93,
                  "ci95_mean": [
                    5.35,
                    6.21
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 6.43,
                  "sd": 3.58,
                  "ci95_mean": [
                    4.76,
                    8.11
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 11.0,
                  "sd": 5.41,
                  "ci95_mean": [
                    8.47,
                    13.53
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.08,
                "sd": 0.98,
                "ci95_mean": [
                  -0.37,
                  0.54
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.02,
                "sd": 0.173,
                "ci95_mean": [
                  0.938,
                  1.101
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -1.0,
                "sd": 4.4,
                "ci95_mean": [
                  -3.06,
                  1.06
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 7.14,
                "sd": 2.45,
                "ci95_mean": [
                  6.0,
                  8.29
                ]
              }
            }
          },
          "pilot_regime_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 3.79,
                  "sd": 1.27,
                  "ci95_mean": [
                    3.19,
                    4.38
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 5.98,
                  "sd": 3.22,
                  "ci95_mean": [
                    4.47,
                    7.49
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 14.86,
                  "sd": 5.82,
                  "ci95_mean": [
                    12.13,
                    17.58
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 5.71,
                  "sd": 1.27,
                  "ci95_mean": [
                    5.11,
                    6.3
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 11.39,
                  "sd": 3.97,
                  "ci95_mean": [
                    9.54,
                    13.25
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 20.17,
                  "sd": 6.37,
                  "ci95_mean": [
                    17.18,
                    23.15
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 1.92,
                "sd": 2.46,
                "ci95_mean": [
                  0.77,
                  3.07
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 2.108,
                "sd": 2.294,
                "ci95_mean": [
                  1.034,
                  3.181
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 5.41,
                "sd": 5.57,
                "ci95_mean": [
                  2.8,
                  8.02
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 8.6,
                "sd": 2.27,
                "ci95_mean": [
                  7.54,
                  9.66
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 4.72,
                  "sd": 0.49,
                  "ci95_mean": [
                    4.49,
                    4.95
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 8.6,
                  "sd": 2.28,
                  "ci95_mean": [
                    7.53,
                    9.67
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 18.39,
                  "sd": 5.13,
                  "ci95_mean": [
                    15.99,
                    20.79
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 4.73,
                  "sd": 1.06,
                  "ci95_mean": [
                    4.23,
                    5.22
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 8.64,
                  "sd": 4.71,
                  "ci95_mean": [
                    6.43,
                    10.84
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 18.34,
                  "sd": 9.82,
                  "ci95_mean": [
                    13.74,
                    22.94
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.01,
                "sd": 1.38,
                "ci95_mean": [
                  -0.64,
                  0.65
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.023,
                "sd": 0.294,
                "ci95_mean": [
                  0.885,
                  1.161
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 0.03,
                "sd": 4.87,
                "ci95_mean": [
                  -2.24,
                  2.31
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 8.6,
                "sd": 2.27,
                "ci95_mean": [
                  7.54,
                  9.66
                ]
              }
            }
          }
        },
        "hour_budget_10pct_knapsack": {
          "dr_aipw_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 25.09,
                  "sd": 8.28,
                  "ci95_mean": [
                    21.21,
                    28.96
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 6.13,
                  "sd": 2.73,
                  "ci95_mean": [
                    4.85,
                    7.4
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 2.87,
                  "sd": 1.92,
                  "ci95_mean": [
                    1.97,
                    3.77
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 4.87,
                  "sd": 1.31,
                  "ci95_mean": [
                    4.26,
                    5.48
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 3.53,
                  "sd": 2.74,
                  "ci95_mean": [
                    2.24,
                    4.81
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 7.77,
                  "sd": 5.91,
                  "ci95_mean": [
                    5.01,
                    10.54
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -20.22,
                "sd": 9.09,
                "ci95_mean": [
                  -24.47,
                  -15.96
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.237,
                "sd": 0.161,
                "ci95_mean": [
                  0.162,
                  0.312
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -2.6,
                "sd": 3.53,
                "ci95_mean": [
                  -4.25,
                  -0.95
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 4.87,
                "sd": 2.08,
                "ci95_mean": [
                  3.89,
                  5.85
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 15.2,
                  "sd": 4.17,
                  "ci95_mean": [
                    13.25,
                    17.15
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 4.78,
                  "sd": 2.27,
                  "ci95_mean": [
                    3.72,
                    5.84
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 3.45,
                  "sd": 2.11,
                  "ci95_mean": [
                    2.46,
                    4.44
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 15.85,
                  "sd": 6.49,
                  "ci95_mean": [
                    12.81,
                    18.88
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 5.14,
                  "sd": 2.93,
                  "ci95_mean": [
                    3.77,
                    6.52
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 3.94,
                  "sd": 3.13,
                  "ci95_mean": [
                    2.47,
                    5.41
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": 0.65,
                "sd": 6.33,
                "ci95_mean": [
                  -2.31,
                  3.61
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 1.085,
                "sd": 0.557,
                "ci95_mean": [
                  0.824,
                  1.346
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 0.37,
                "sd": 2.95,
                "ci95_mean": [
                  -1.01,
                  1.75
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 4.87,
                "sd": 2.08,
                "ci95_mean": [
                  3.89,
                  5.85
                ]
              }
            }
          },
          "pilot_regime_cate": {
            "erstakademiker": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 12.0,
                  "sd": 4.62,
                  "ci95_mean": [
                    9.84,
                    14.17
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 8.79,
                  "sd": 3.77,
                  "ci95_mean": [
                    7.02,
                    10.55
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 8.02,
                  "sd": 4.15,
                  "ci95_mean": [
                    6.07,
                    9.96
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 4.75,
                  "sd": 1.43,
                  "ci95_mean": [
                    4.08,
                    5.42
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 6.82,
                  "sd": 2.83,
                  "ci95_mean": [
                    5.5,
                    8.15
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 14.89,
                  "sd": 6.05,
                  "ci95_mean": [
                    12.06,
                    17.72
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -7.25,
                "sd": 5.33,
                "ci95_mean": [
                  -9.75,
                  -4.75
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.471,
                "sd": 0.306,
                "ci95_mean": [
                  0.328,
                  0.614
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": -1.97,
                "sd": 5.59,
                "ci95_mean": [
                  -4.58,
                  0.65
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 7.84,
                "sd": 1.86,
                "ci95_mean": [
                  6.97,
                  8.72
                ]
              }
            },
            "migrationshintergrund": {
              "group_0": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 8.6,
                  "sd": 2.46,
                  "ci95_mean": [
                    7.45,
                    9.75
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 7.68,
                  "sd": 2.13,
                  "ci95_mean": [
                    6.68,
                    8.67
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 9.61,
                  "sd": 3.8,
                  "ci95_mean": [
                    7.83,
                    11.39
                  ]
                }
              },
              "group_1": {
                "offer_rate_pct": {
                  "n": 20,
                  "mean": 8.34,
                  "sd": 2.31,
                  "ci95_mean": [
                    7.26,
                    9.42
                  ]
                },
                "prevented_per_1000_in_group": {
                  "n": 20,
                  "mean": 8.33,
                  "sd": 3.94,
                  "ci95_mean": [
                    6.49,
                    10.17
                  ]
                },
                "rescues_per_100_offers": {
                  "n": 20,
                  "mean": 10.42,
                  "sd": 5.16,
                  "ci95_mean": [
                    8.01,
                    12.84
                  ]
                }
              },
              "parity_offer_diff_g1_minus_g0_pp": {
                "n": 20,
                "mean": -0.26,
                "sd": 1.9,
                "ci95_mean": [
                  -1.15,
                  0.63
                ]
              },
              "parity_offer_ratio_g1_over_g0": {
                "n": 20,
                "mean": 0.994,
                "sd": 0.254,
                "ci95_mean": [
                  0.875,
                  1.112
                ]
              },
              "prevented_diff_g1_minus_g0_per_1000": {
                "n": 20,
                "mean": 0.65,
                "sd": 4.51,
                "ci95_mean": [
                  -1.46,
                  2.76
                ]
              },
              "overall_prevented_per_1000": {
                "n": 20,
                "mean": 7.84,
                "sd": 1.86,
                "ci95_mean": [
                  6.97,
                  8.72
                ]
              }
            }
          }
        }
      }
    },
    "knapsack_contract": {
      "source_artifact": "outputs/knapsack_and_cost_stress_v51/metrics/knapsack_cost_stress_summary.json",
      "solver_contract": {
        "mip_rel_gap_requested": 0.0,
        "mip_rel_gap_target": 0.0,
        "time_limit_s": 120.0,
        "allow_suboptimal": false,
        "total_knapsack_solves": 280,
        "n_proven_optimal": 280,
        "n_repaired_solves": 0,
        "all_proven_optimal": true,
        "max_mip_gap": 0.0,
        "max_mip_gap_achieved": 0.0,
        "solver_statuses_seen": [
          0
        ],
        "optimality_statuses_counts": {
          "optimal": 280
        }
      }
    },
    "cases": {
      "source_artifact": "outputs/S01_baseline_v51/metrics/exante_vs_expost_case_example.json",
      "case_A": {
        "studierenden_id": "STUD002180",
        "hzb_note": 3.3,
        "erwerbstaetigkeit_std": 0.0,
        "gpa_s1s2": 4.74,
        "fails_s1s2": 4,
        "cp_s1s2": 9.0,
        "hidden_motivation_t2": 0.712,
        "hidden_soz_int_t2": 0.68,
        "exante_cate_pp": 60.0,
        "expected_rescues_out_of_K": 12.0,
        "within_var_post_t2": 0.2526,
        "realized_y_A_branch": 1,
        "realized_y_B_branch": 1,
        "realized_gain_g_i": 0,
        "realized_dur_A_sem": 3,
        "realized_dur_B_sem": 3,
        "exante_oracle_rank": 2,
        "exante_oracle_percentile_top_pct": 0.03,
        "selected_by_exante_10pct": true,
        "selected_by_expost_omniscient_10pct": false,
        "admin_rule_2var_rank": 332,
        "selected_by_admin_rule_10pct": true
      },
      "case_B": {
        "studierenden_id": "STUD049921",
        "hzb_note": 2.3,
        "erwerbstaetigkeit_std": 15.0,
        "gpa_s1s2": 2.9,
        "fails_s1s2": 1,
        "cp_s1s2": 24.0,
        "hidden_motivation_t2": 0.35,
        "hidden_soz_int_t2": 0.314,
        "exante_cate_pp": 5.0,
        "expected_rescues_out_of_K": 1.0,
        "within_var_post_t2": 0.05,
        "realized_y_A_branch": 0,
        "realized_y_B_branch": 1,
        "realized_gain_g_i": 1,
        "realized_dur_A_sem": 8,
        "realized_dur_B_sem": 5,
        "exante_oracle_rank": 1966,
        "exante_oracle_percentile_top_pct": 28.37,
        "selected_by_exante_10pct": false,
        "selected_by_expost_omniscient_10pct": true,
        "admin_rule_2var_rank": 2354,
        "selected_by_admin_rule_10pct": false
      }
    },
    "capacity_crowding_r20": {
      "source_artifact": "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json",
      "n_seeds": 20,
      "n_students_per_seed": 20000,
      "efficacy_grid": [
        1.0,
        0.8,
        0.65,
        0.5,
        0.35,
        0.2
      ],
      "budget_fracs": [
        0.05,
        0.1,
        0.15,
        0.2
      ],
      "gamma_levels": [
        0.0,
        0.5,
        1.0,
        2.0
      ],
      "reference_capacity_definition": "10 %-Kopfzahl-Stundenäquivalent der Trainingskohorte (prospektiv)",
      "direct_efficacy_decay": {
        "eff_100pct": {
          "efficacy_factor": 1.0,
          "full_access_prevented_per_1000": {
            "n": 20,
            "mean": 42.14,
            "sd": 4.03,
            "ci95_mean": [
              40.26,
              44.02
            ],
            "p2_5": 34.79,
            "p97_5": 47.6
          },
          "full_access_harmed_per_1000": {
            "n": 20,
            "mean": 1.1,
            "sd": 0.53,
            "ci95_mean": [
              0.85,
              1.35
            ],
            "p2_5": 0.36,
            "p97_5": 2.0
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.29,
                  "sd": 1.69,
                  "ci95_mean": [
                    10.5,
                    12.08
                  ],
                  "p2_5": 8.45,
                  "p97_5": 14.27
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.04,
                  "sd": 0.11,
                  "ci95_mean": [
                    -0.02,
                    0.09
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 10.12,
                  "sd": 1.34,
                  "ci95_mean": [
                    9.49,
                    10.75
                  ],
                  "p2_5": 7.93,
                  "p97_5": 12.27
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.02,
                  "sd": 0.08,
                  "ci95_mean": [
                    -0.02,
                    0.06
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.19
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 14.67,
                  "sd": 2.37,
                  "ci95_mean": [
                    13.56,
                    15.78
                  ],
                  "p2_5": 11.36,
                  "p97_5": 18.05
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.31,
                  "sd": 0.24,
                  "ci95_mean": [
                    0.19,
                    0.42
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 14.58,
                  "sd": 2.37,
                  "ci95_mean": [
                    13.47,
                    15.69
                  ],
                  "p2_5": 10.64,
                  "p97_5": 18.61
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.14,
                  "sd": 0.18,
                  "ci95_mean": [
                    0.06,
                    0.23
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 17.5,
                  "sd": 2.49,
                  "ci95_mean": [
                    16.33,
                    18.67
                  ],
                  "p2_5": 13.32,
                  "p97_5": 21.49
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.18,
                  "sd": 0.3,
                  "ci95_mean": [
                    0.04,
                    0.32
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 20.53,
                  "sd": 2.26,
                  "ci95_mean": [
                    19.47,
                    21.58
                  ],
                  "p2_5": 16.25,
                  "p97_5": 23.84
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.14,
                  "sd": 0.18,
                  "ci95_mean": [
                    0.06,
                    0.23
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.21,
                  "sd": 0.4,
                  "ci95_mean": [
                    4.03,
                    4.4
                  ],
                  "p2_5": 3.48,
                  "p97_5": 4.76
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.11,
                  "sd": 0.05,
                  "ci95_mean": [
                    0.09,
                    0.13
                  ],
                  "p2_5": 0.04,
                  "p97_5": 0.2
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.28,
                "sd": 2.98,
                "ci95_mean": [
                  1.89,
                  4.68
                ],
                "p2_5": -2.39,
                "p97_5": 8.56
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.46,
                "sd": 2.64,
                "ci95_mean": [
                  3.22,
                  5.69
                ],
                "p2_5": 0.15,
                "p97_5": 9.08
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 6.21,
                "sd": 2.94,
                "ci95_mean": [
                  4.83,
                  7.58
                ],
                "p2_5": -0.04,
                "p97_5": 10.66
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 27.98,
                  "sd": 1.91,
                  "ci95_mean": [
                    27.08,
                    28.87
                  ],
                  "p2_5": 25.28,
                  "p97_5": 31.56
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.32,
                  "sd": 0.26,
                  "ci95_mean": [
                    0.2,
                    0.45
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 27.47,
                  "sd": 2.27,
                  "ci95_mean": [
                    26.41,
                    28.54
                  ],
                  "p2_5": 23.59,
                  "p97_5": 31.2
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.31,
                  "sd": 0.27,
                  "ci95_mean": [
                    0.18,
                    0.43
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 23.07,
                  "sd": 2.49,
                  "ci95_mean": [
                    21.91,
                    24.24
                  ],
                  "p2_5": 18.92,
                  "p97_5": 27.23
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.52,
                  "sd": 0.32,
                  "ci95_mean": [
                    0.37,
                    0.67
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.08
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 25.58,
                  "sd": 2.99,
                  "ci95_mean": [
                    24.18,
                    26.98
                  ],
                  "p2_5": 20.42,
                  "p97_5": 30.53
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.43,
                  "sd": 0.28,
                  "ci95_mean": [
                    0.3,
                    0.56
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 29.15,
                  "sd": 2.29,
                  "ci95_mean": [
                    28.08,
                    30.23
                  ],
                  "p2_5": 26.15,
                  "p97_5": 33.61
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.36,
                  "sd": 0.39,
                  "ci95_mean": [
                    0.18,
                    0.54
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.27
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 32.85,
                  "sd": 2.78,
                  "ci95_mean": [
                    31.55,
                    34.15
                  ],
                  "p2_5": 28.88,
                  "p97_5": 38.48
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.36,
                  "sd": 0.29,
                  "ci95_mean": [
                    0.23,
                    0.49
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.43,
                  "sd": 0.81,
                  "ci95_mean": [
                    8.05,
                    8.8
                  ],
                  "p2_5": 6.96,
                  "p97_5": 9.52
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.22,
                  "sd": 0.11,
                  "ci95_mean": [
                    0.17,
                    0.27
                  ],
                  "p2_5": 0.07,
                  "p97_5": 0.4
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": -2.4,
                "sd": 3.08,
                "ci95_mean": [
                  -3.84,
                  -0.96
                ],
                "p2_5": -7.79,
                "p97_5": 2.36
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": -1.89,
                "sd": 2.9,
                "ci95_mean": [
                  -3.25,
                  -0.53
                ],
                "p2_5": -7.07,
                "p97_5": 2.39
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 1.17,
                "sd": 1.91,
                "ci95_mean": [
                  0.28,
                  2.07
                ],
                "p2_5": -2.57,
                "p97_5": 3.82
              }
            }
          }
        },
        "eff_080pct": {
          "efficacy_factor": 0.8,
          "full_access_prevented_per_1000": {
            "n": 20,
            "mean": 35.7,
            "sd": 3.38,
            "ci95_mean": [
              34.12,
              37.28
            ],
            "p2_5": 30.12,
            "p97_5": 40.21
          },
          "full_access_harmed_per_1000": {
            "n": 20,
            "mean": 1.32,
            "sd": 0.63,
            "ci95_mean": [
              1.02,
              1.61
            ],
            "p2_5": 0.53,
            "p97_5": 2.17
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.88,
                  "sd": 1.95,
                  "ci95_mean": [
                    7.96,
                    9.79
                  ],
                  "p2_5": 5.58,
                  "p97_5": 11.93
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.04,
                  "sd": 0.11,
                  "ci95_mean": [
                    -0.02,
                    0.09
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.69,
                  "sd": 1.67,
                  "ci95_mean": [
                    6.9,
                    8.47
                  ],
                  "p2_5": 4.5,
                  "p97_5": 9.76
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.02,
                  "sd": 0.08,
                  "ci95_mean": [
                    -0.02,
                    0.06
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.19
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 12.43,
                  "sd": 1.94,
                  "ci95_mean": [
                    11.52,
                    13.34
                  ],
                  "p2_5": 9.56,
                  "p97_5": 15.34
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.34,
                  "sd": 0.25,
                  "ci95_mean": [
                    0.23,
                    0.46
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 12.16,
                  "sd": 2.41,
                  "ci95_mean": [
                    11.03,
                    13.29
                  ],
                  "p2_5": 8.1,
                  "p97_5": 16.1
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.2,
                  "sd": 0.25,
                  "ci95_mean": [
                    0.08,
                    0.31
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 14.86,
                  "sd": 2.3,
                  "ci95_mean": [
                    13.79,
                    15.94
                  ],
                  "p2_5": 11.32,
                  "p97_5": 18.62
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.22,
                  "sd": 0.3,
                  "ci95_mean": [
                    0.08,
                    0.35
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 17.48,
                  "sd": 1.9,
                  "ci95_mean": [
                    16.59,
                    18.37
                  ],
                  "p2_5": 14.41,
                  "p97_5": 20.58
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.23,
                  "sd": 0.21,
                  "ci95_mean": [
                    0.14,
                    0.33
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.55
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.57,
                  "sd": 0.34,
                  "ci95_mean": [
                    3.41,
                    3.73
                  ],
                  "p2_5": 3.01,
                  "p97_5": 4.02
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.13,
                  "sd": 0.06,
                  "ci95_mean": [
                    0.1,
                    0.16
                  ],
                  "p2_5": 0.05,
                  "p97_5": 0.22
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.28,
                "sd": 2.8,
                "ci95_mean": [
                  1.97,
                  4.59
                ],
                "p2_5": -1.65,
                "p97_5": 8.53
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.47,
                "sd": 2.33,
                "ci95_mean": [
                  3.38,
                  5.56
                ],
                "p2_5": 0.34,
                "p97_5": 7.96
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 5.99,
                "sd": 3.18,
                "ci95_mean": [
                  4.5,
                  7.48
                ],
                "p2_5": 0.17,
                "p97_5": 11.05
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 23.42,
                  "sd": 1.77,
                  "ci95_mean": [
                    22.59,
                    24.24
                  ],
                  "p2_5": 20.76,
                  "p97_5": 27.26
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.38,
                  "sd": 0.27,
                  "ci95_mean": [
                    0.25,
                    0.51
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 22.8,
                  "sd": 2.2,
                  "ci95_mean": [
                    21.77,
                    23.83
                  ],
                  "p2_5": 19.14,
                  "p97_5": 26.56
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.36,
                  "sd": 0.29,
                  "ci95_mean": [
                    0.23,
                    0.5
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 19.34,
                  "sd": 2.04,
                  "ci95_mean": [
                    18.38,
                    20.29
                  ],
                  "p2_5": 15.87,
                  "p97_5": 23.11
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.61,
                  "sd": 0.44,
                  "ci95_mean": [
                    0.41,
                    0.82
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.44
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 21.61,
                  "sd": 3.01,
                  "ci95_mean": [
                    20.2,
                    23.02
                  ],
                  "p2_5": 16.37,
                  "p97_5": 26.35
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.51,
                  "sd": 0.32,
                  "ci95_mean": [
                    0.36,
                    0.65
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.08
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 24.61,
                  "sd": 1.9,
                  "ci95_mean": [
                    23.72,
                    25.49
                  ],
                  "p2_5": 21.98,
                  "p97_5": 28.55
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.47,
                  "sd": 0.44,
                  "ci95_mean": [
                    0.26,
                    0.67
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.46
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 27.82,
                  "sd": 2.05,
                  "ci95_mean": [
                    26.86,
                    28.78
                  ],
                  "p2_5": 25.11,
                  "p97_5": 31.43
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.47,
                  "sd": 0.33,
                  "ci95_mean": [
                    0.31,
                    0.62
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.08
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.14,
                  "sd": 0.68,
                  "ci95_mean": [
                    6.82,
                    7.46
                  ],
                  "p2_5": 6.02,
                  "p97_5": 8.04
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.26,
                  "sd": 0.13,
                  "ci95_mean": [
                    0.2,
                    0.32
                  ],
                  "p2_5": 0.11,
                  "p97_5": 0.43
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": -1.8,
                "sd": 2.49,
                "ci95_mean": [
                  -2.97,
                  -0.64
                ],
                "p2_5": -6.34,
                "p97_5": 2.0
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": -1.19,
                "sd": 2.49,
                "ci95_mean": [
                  -2.36,
                  -0.03
                ],
                "p2_5": -5.63,
                "p97_5": 2.56
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 1.19,
                "sd": 2.1,
                "ci95_mean": [
                  0.21,
                  2.17
                ],
                "p2_5": -3.47,
                "p97_5": 4.36
              }
            }
          }
        },
        "eff_065pct": {
          "efficacy_factor": 0.65,
          "full_access_prevented_per_1000": {
            "n": 20,
            "mean": 29.51,
            "sd": 3.41,
            "ci95_mean": [
              27.92,
              31.11
            ],
            "p2_5": 23.97,
            "p97_5": 34.8
          },
          "full_access_harmed_per_1000": {
            "n": 20,
            "mean": 1.6,
            "sd": 0.59,
            "ci95_mean": [
              1.33,
              1.88
            ],
            "p2_5": 0.72,
            "p97_5": 2.53
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.91,
                  "sd": 2.06,
                  "ci95_mean": [
                    5.95,
                    7.87
                  ],
                  "p2_5": 3.61,
                  "p97_5": 10.33
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.07,
                  "sd": 0.15,
                  "ci95_mean": [
                    0.0,
                    0.14
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.95,
                  "sd": 1.51,
                  "ci95_mean": [
                    5.24,
                    6.66
                  ],
                  "p2_5": 3.06,
                  "p97_5": 8.5
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.05,
                  "sd": 0.13,
                  "ci95_mean": [
                    -0.01,
                    0.12
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 10.53,
                  "sd": 1.73,
                  "ci95_mean": [
                    9.72,
                    11.35
                  ],
                  "p2_5": 7.58,
                  "p97_5": 12.99
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.38,
                  "sd": 0.25,
                  "ci95_mean": [
                    0.26,
                    0.49
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 10.05,
                  "sd": 2.32,
                  "ci95_mean": [
                    8.96,
                    11.13
                  ],
                  "p2_5": 5.74,
                  "p97_5": 13.97
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.23,
                  "sd": 0.27,
                  "ci95_mean": [
                    0.11,
                    0.36
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 12.45,
                  "sd": 2.21,
                  "ci95_mean": [
                    11.41,
                    13.48
                  ],
                  "p2_5": 8.64,
                  "p97_5": 16.26
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.29,
                  "sd": 0.32,
                  "ci95_mean": [
                    0.14,
                    0.44
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 14.68,
                  "sd": 2.08,
                  "ci95_mean": [
                    13.71,
                    15.66
                  ],
                  "p2_5": 11.18,
                  "p97_5": 18.22
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.32,
                  "sd": 0.28,
                  "ci95_mean": [
                    0.19,
                    0.46
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.95,
                  "sd": 0.34,
                  "ci95_mean": [
                    2.79,
                    3.11
                  ],
                  "p2_5": 2.4,
                  "p97_5": 3.48
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.16,
                  "sd": 0.06,
                  "ci95_mean": [
                    0.13,
                    0.19
                  ],
                  "p2_5": 0.07,
                  "p97_5": 0.25
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.14,
                "sd": 2.85,
                "ci95_mean": [
                  1.8,
                  4.47
                ],
                "p2_5": -1.27,
                "p97_5": 7.96
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.09,
                "sd": 2.53,
                "ci95_mean": [
                  2.91,
                  5.28
                ],
                "p2_5": -0.23,
                "p97_5": 7.8
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 5.54,
                "sd": 2.94,
                "ci95_mean": [
                  4.16,
                  6.91
                ],
                "p2_5": 0.33,
                "p97_5": 9.57
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 19.23,
                  "sd": 1.79,
                  "ci95_mean": [
                    18.39,
                    20.07
                  ],
                  "p2_5": 16.43,
                  "p97_5": 22.35
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.52,
                  "sd": 0.3,
                  "ci95_mean": [
                    0.38,
                    0.66
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 18.56,
                  "sd": 2.3,
                  "ci95_mean": [
                    17.49,
                    19.64
                  ],
                  "p2_5": 15.51,
                  "p97_5": 22.74
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.52,
                  "sd": 0.34,
                  "ci95_mean": [
                    0.36,
                    0.68
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.08
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 16.16,
                  "sd": 2.02,
                  "ci95_mean": [
                    15.22,
                    17.11
                  ],
                  "p2_5": 12.62,
                  "p97_5": 19.87
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.7,
                  "sd": 0.4,
                  "ci95_mean": [
                    0.52,
                    0.89
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.27
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 17.88,
                  "sd": 2.88,
                  "ci95_mean": [
                    16.53,
                    19.22
                  ],
                  "p2_5": 13.28,
                  "p97_5": 22.93
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.65,
                  "sd": 0.32,
                  "ci95_mean": [
                    0.5,
                    0.8
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.08
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 20.39,
                  "sd": 2.14,
                  "ci95_mean": [
                    19.39,
                    21.38
                  ],
                  "p2_5": 17.34,
                  "p97_5": 24.77
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.6,
                  "sd": 0.41,
                  "ci95_mean": [
                    0.4,
                    0.79
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.46
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 22.82,
                  "sd": 1.87,
                  "ci95_mean": [
                    21.94,
                    23.7
                  ],
                  "p2_5": 20.22,
                  "p97_5": 26.4
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.67,
                  "sd": 0.39,
                  "ci95_mean": [
                    0.48,
                    0.85
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.27
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.9,
                  "sd": 0.68,
                  "ci95_mean": [
                    5.58,
                    6.22
                  ],
                  "p2_5": 4.79,
                  "p97_5": 6.96
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.32,
                  "sd": 0.12,
                  "ci95_mean": [
                    0.27,
                    0.38
                  ],
                  "p2_5": 0.14,
                  "p97_5": 0.5
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": -1.35,
                "sd": 1.91,
                "ci95_mean": [
                  -2.25,
                  -0.46
                ],
                "p2_5": -4.52,
                "p97_5": 1.81
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": -0.69,
                "sd": 2.08,
                "ci95_mean": [
                  -1.66,
                  0.29
                ],
                "p2_5": -4.9,
                "p97_5": 2.39
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 1.16,
                "sd": 1.76,
                "ci95_mean": [
                  0.33,
                  1.98
                ],
                "p2_5": -2.35,
                "p97_5": 3.63
              }
            }
          }
        },
        "eff_050pct": {
          "efficacy_factor": 0.5,
          "full_access_prevented_per_1000": {
            "n": 20,
            "mean": 23.02,
            "sd": 3.33,
            "ci95_mean": [
              21.46,
              24.57
            ],
            "p2_5": 18.05,
            "p97_5": 28.67
          },
          "full_access_harmed_per_1000": {
            "n": 20,
            "mean": 2.13,
            "sd": 0.83,
            "ci95_mean": [
              1.74,
              2.52
            ],
            "p2_5": 0.72,
            "p97_5": 3.44
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.14,
                  "sd": 1.99,
                  "ci95_mean": [
                    4.21,
                    6.07
                  ],
                  "p2_5": 2.15,
                  "p97_5": 8.9
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.18,
                  "sd": 0.22,
                  "ci95_mean": [
                    0.08,
                    0.28
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.55
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.22,
                  "sd": 1.4,
                  "ci95_mean": [
                    3.57,
                    4.88
                  ],
                  "p2_5": 2.16,
                  "p97_5": 6.86
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.14,
                  "sd": 0.18,
                  "ci95_mean": [
                    0.06,
                    0.23
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.32,
                  "sd": 1.63,
                  "ci95_mean": [
                    7.55,
                    9.08
                  ],
                  "p2_5": 5.76,
                  "p97_5": 10.45
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.6,
                  "sd": 0.38,
                  "ci95_mean": [
                    0.42,
                    0.77
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.27
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.85,
                  "sd": 1.92,
                  "ci95_mean": [
                    6.95,
                    8.74
                  ],
                  "p2_5": 4.09,
                  "p97_5": 11.04
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.36,
                  "sd": 0.33,
                  "ci95_mean": [
                    0.21,
                    0.52
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 9.33,
                  "sd": 2.15,
                  "ci95_mean": [
                    8.32,
                    10.33
                  ],
                  "p2_5": 5.75,
                  "p97_5": 13.18
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.49,
                  "sd": 0.44,
                  "ci95_mean": [
                    0.28,
                    0.69
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.44
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.45,
                  "sd": 1.8,
                  "ci95_mean": [
                    10.61,
                    12.3
                  ],
                  "p2_5": 7.94,
                  "p97_5": 13.72
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.49,
                  "sd": 0.36,
                  "ci95_mean": [
                    0.32,
                    0.65
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.08
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.3,
                  "sd": 0.33,
                  "ci95_mean": [
                    2.15,
                    2.46
                  ],
                  "p2_5": 1.8,
                  "p97_5": 2.87
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.21,
                  "sd": 0.08,
                  "ci95_mean": [
                    0.17,
                    0.25
                  ],
                  "p2_5": 0.07,
                  "p97_5": 0.34
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 2.71,
                "sd": 2.38,
                "ci95_mean": [
                  1.59,
                  3.82
                ],
                "p2_5": -1.48,
                "p97_5": 6.17
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 3.63,
                "sd": 2.05,
                "ci95_mean": [
                  2.66,
                  4.59
                ],
                "p2_5": -0.04,
                "p97_5": 6.75
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 4.18,
                "sd": 2.52,
                "ci95_mean": [
                  3.0,
                  5.37
                ],
                "p2_5": 0.15,
                "p97_5": 8.13
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 14.9,
                  "sd": 2.32,
                  "ci95_mean": [
                    13.81,
                    15.98
                  ],
                  "p2_5": 10.82,
                  "p97_5": 18.72
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.79,
                  "sd": 0.46,
                  "ci95_mean": [
                    0.58,
                    1.01
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.63
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 14.16,
                  "sd": 2.71,
                  "ci95_mean": [
                    12.89,
                    15.43
                  ],
                  "p2_5": 10.09,
                  "p97_5": 18.99
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.81,
                  "sd": 0.55,
                  "ci95_mean": [
                    0.56,
                    1.07
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.8
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 12.72,
                  "sd": 2.09,
                  "ci95_mean": [
                    11.74,
                    13.69
                  ],
                  "p2_5": 9.19,
                  "p97_5": 16.82
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.99,
                  "sd": 0.5,
                  "ci95_mean": [
                    0.76,
                    1.22
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.63
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 13.93,
                  "sd": 2.74,
                  "ci95_mean": [
                    12.64,
                    15.21
                  ],
                  "p2_5": 8.78,
                  "p97_5": 18.1
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.9,
                  "sd": 0.53,
                  "ci95_mean": [
                    0.65,
                    1.15
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.63
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 15.44,
                  "sd": 2.2,
                  "ci95_mean": [
                    14.41,
                    16.47
                  ],
                  "p2_5": 12.65,
                  "p97_5": 20.21
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.9,
                  "sd": 0.55,
                  "ci95_mean": [
                    0.64,
                    1.16
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.8
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 17.53,
                  "sd": 2.14,
                  "ci95_mean": [
                    16.53,
                    18.54
                  ],
                  "p2_5": 14.26,
                  "p97_5": 20.94
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.97,
                  "sd": 0.57,
                  "ci95_mean": [
                    0.71,
                    1.24
                  ],
                  "p2_5": 0.0,
                  "p97_5": 2.16
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.6,
                  "sd": 0.67,
                  "ci95_mean": [
                    4.29,
                    4.91
                  ],
                  "p2_5": 3.61,
                  "p97_5": 5.73
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.43,
                  "sd": 0.17,
                  "ci95_mean": [
                    0.35,
                    0.5
                  ],
                  "p2_5": 0.14,
                  "p97_5": 0.69
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": -0.97,
                "sd": 1.51,
                "ci95_mean": [
                  -1.68,
                  -0.27
                ],
                "p2_5": -3.62,
                "p97_5": 1.63
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": -0.23,
                "sd": 2.03,
                "ci95_mean": [
                  -1.18,
                  0.72
                ],
                "p2_5": -3.63,
                "p97_5": 2.91
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 0.54,
                "sd": 1.28,
                "ci95_mean": [
                  -0.06,
                  1.14
                ],
                "p2_5": -1.99,
                "p97_5": 2.17
              }
            }
          }
        },
        "eff_035pct": {
          "efficacy_factor": 0.35,
          "full_access_prevented_per_1000": {
            "n": 20,
            "mean": 15.8,
            "sd": 2.85,
            "ci95_mean": [
              14.47,
              17.13
            ],
            "p2_5": 11.87,
            "p97_5": 21.32
          },
          "full_access_harmed_per_1000": {
            "n": 20,
            "mean": 2.85,
            "sd": 1.02,
            "ci95_mean": [
              2.37,
              3.33
            ],
            "p2_5": 0.89,
            "p97_5": 4.53
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.32,
                  "sd": 1.54,
                  "ci95_mean": [
                    2.6,
                    4.04
                  ],
                  "p2_5": 0.7,
                  "p97_5": 5.98
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.25,
                  "sd": 0.29,
                  "ci95_mean": [
                    0.12,
                    0.39
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.65,
                  "sd": 1.17,
                  "ci95_mean": [
                    2.11,
                    3.2
                  ],
                  "p2_5": 0.89,
                  "p97_5": 4.33
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.25,
                  "sd": 0.31,
                  "ci95_mean": [
                    0.11,
                    0.4
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.88,
                  "sd": 1.69,
                  "ci95_mean": [
                    5.09,
                    6.67
                  ],
                  "p2_5": 3.42,
                  "p97_5": 8.88
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.81,
                  "sd": 0.48,
                  "ci95_mean": [
                    0.59,
                    1.04
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.63
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.43,
                  "sd": 1.62,
                  "ci95_mean": [
                    4.67,
                    6.19
                  ],
                  "p2_5": 2.48,
                  "p97_5": 8.31
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.61,
                  "sd": 0.41,
                  "ci95_mean": [
                    0.42,
                    0.8
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.46
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.42,
                  "sd": 1.94,
                  "ci95_mean": [
                    5.51,
                    7.33
                  ],
                  "p2_5": 3.04,
                  "p97_5": 10.11
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.7,
                  "sd": 0.58,
                  "ci95_mean": [
                    0.43,
                    0.97
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.63
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.88,
                  "sd": 1.66,
                  "ci95_mean": [
                    7.1,
                    8.66
                  ],
                  "p2_5": 5.05,
                  "p97_5": 10.47
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.78,
                  "sd": 0.44,
                  "ci95_mean": [
                    0.57,
                    0.98
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.63
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 1.58,
                  "sd": 0.28,
                  "ci95_mean": [
                    1.45,
                    1.71
                  ],
                  "p2_5": 1.19,
                  "p97_5": 2.13
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.29,
                  "sd": 0.1,
                  "ci95_mean": [
                    0.24,
                    0.33
                  ],
                  "p2_5": 0.09,
                  "p97_5": 0.45
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 2.11,
                "sd": 1.88,
                "ci95_mean": [
                  1.23,
                  2.99
                ],
                "p2_5": -1.27,
                "p97_5": 4.52
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 2.78,
                "sd": 1.59,
                "ci95_mean": [
                  2.03,
                  3.52
                ],
                "p2_5": -0.59,
                "p97_5": 5.05
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 3.1,
                "sd": 2.27,
                "ci95_mean": [
                  2.04,
                  4.16
                ],
                "p2_5": -0.72,
                "p97_5": 7.04
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 10.1,
                  "sd": 2.13,
                  "ci95_mean": [
                    9.1,
                    11.1
                  ],
                  "p2_5": 7.39,
                  "p97_5": 13.7
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.19,
                  "sd": 0.53,
                  "ci95_mean": [
                    0.94,
                    1.44
                  ],
                  "p2_5": 0.36,
                  "p97_5": 2.36
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 9.71,
                  "sd": 2.45,
                  "ci95_mean": [
                    8.56,
                    10.85
                  ],
                  "p2_5": 6.66,
                  "p97_5": 14.09
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.12,
                  "sd": 0.66,
                  "ci95_mean": [
                    0.81,
                    1.43
                  ],
                  "p2_5": 0.17,
                  "p97_5": 2.35
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.87,
                  "sd": 1.8,
                  "ci95_mean": [
                    8.03,
                    9.72
                  ],
                  "p2_5": 6.29,
                  "p97_5": 12.67
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.34,
                  "sd": 0.58,
                  "ci95_mean": [
                    1.07,
                    1.6
                  ],
                  "p2_5": 0.36,
                  "p97_5": 2.17
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 9.43,
                  "sd": 2.08,
                  "ci95_mean": [
                    8.46,
                    10.41
                  ],
                  "p2_5": 5.95,
                  "p97_5": 12.99
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.32,
                  "sd": 0.61,
                  "ci95_mean": [
                    1.03,
                    1.6
                  ],
                  "p2_5": 0.53,
                  "p97_5": 2.52
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 10.54,
                  "sd": 2.07,
                  "ci95_mean": [
                    9.57,
                    11.5
                  ],
                  "p2_5": 7.35,
                  "p97_5": 15.0
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.23,
                  "sd": 0.68,
                  "ci95_mean": [
                    0.91,
                    1.54
                  ],
                  "p2_5": 0.17,
                  "p97_5": 2.17
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 12.07,
                  "sd": 1.8,
                  "ci95_mean": [
                    11.23,
                    12.91
                  ],
                  "p2_5": 9.18,
                  "p97_5": 15.03
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.5,
                  "sd": 0.6,
                  "ci95_mean": [
                    1.22,
                    1.78
                  ],
                  "p2_5": 0.53,
                  "p97_5": 2.55
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.16,
                  "sd": 0.57,
                  "ci95_mean": [
                    2.89,
                    3.43
                  ],
                  "p2_5": 2.38,
                  "p97_5": 4.27
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.57,
                  "sd": 0.2,
                  "ci95_mean": [
                    0.47,
                    0.67
                  ],
                  "p2_5": 0.18,
                  "p97_5": 0.91
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": -0.67,
                "sd": 1.28,
                "ci95_mean": [
                  -1.27,
                  -0.07
                ],
                "p2_5": -3.24,
                "p97_5": 1.1
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": -0.27,
                "sd": 1.51,
                "ci95_mean": [
                  -0.98,
                  0.44
                ],
                "p2_5": -3.1,
                "p97_5": 1.99
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 0.43,
                "sd": 1.27,
                "ci95_mean": [
                  -0.16,
                  1.03
                ],
                "p2_5": -1.63,
                "p97_5": 2.36
              }
            }
          }
        },
        "eff_020pct": {
          "efficacy_factor": 0.2,
          "full_access_prevented_per_1000": {
            "n": 20,
            "mean": 7.16,
            "sd": 2.07,
            "ci95_mean": [
              6.19,
              8.13
            ],
            "p2_5": 3.23,
            "p97_5": 10.82
          },
          "full_access_harmed_per_1000": {
            "n": 20,
            "mean": 3.82,
            "sd": 1.25,
            "ci95_mean": [
              3.24,
              4.41
            ],
            "p2_5": 1.42,
            "p97_5": 5.96
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 1.77,
                  "sd": 1.2,
                  "ci95_mean": [
                    1.2,
                    2.33
                  ],
                  "p2_5": -0.19,
                  "p97_5": 3.81
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.34,
                  "sd": 0.3,
                  "ci95_mean": [
                    0.2,
                    0.48
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 1.21,
                  "sd": 0.9,
                  "ci95_mean": [
                    0.79,
                    1.63
                  ],
                  "p2_5": -0.02,
                  "p97_5": 2.9
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.4,
                  "sd": 0.28,
                  "ci95_mean": [
                    0.26,
                    0.53
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.98,
                  "sd": 1.51,
                  "ci95_mean": [
                    2.27,
                    3.68
                  ],
                  "p2_5": 0.34,
                  "p97_5": 5.77
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.05,
                  "sd": 0.54,
                  "ci95_mean": [
                    0.8,
                    1.3
                  ],
                  "p2_5": 0.36,
                  "p97_5": 1.99
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.76,
                  "sd": 1.21,
                  "ci95_mean": [
                    2.19,
                    3.33
                  ],
                  "p2_5": 0.32,
                  "p97_5": 4.54
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.9,
                  "sd": 0.43,
                  "ci95_mean": [
                    0.7,
                    1.1
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.63
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.16,
                  "sd": 1.59,
                  "ci95_mean": [
                    2.41,
                    3.9
                  ],
                  "p2_5": 0.7,
                  "p97_5": 5.81
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.01,
                  "sd": 0.61,
                  "ci95_mean": [
                    0.72,
                    1.3
                  ],
                  "p2_5": 0.17,
                  "p97_5": 2.0
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.97,
                  "sd": 1.43,
                  "ci95_mean": [
                    3.3,
                    4.64
                  ],
                  "p2_5": 1.77,
                  "p97_5": 6.86
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.06,
                  "sd": 0.49,
                  "ci95_mean": [
                    0.84,
                    1.29
                  ],
                  "p2_5": 0.36,
                  "p97_5": 1.81
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 0.72,
                  "sd": 0.21,
                  "ci95_mean": [
                    0.62,
                    0.81
                  ],
                  "p2_5": 0.32,
                  "p97_5": 1.08
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.38,
                  "sd": 0.13,
                  "ci95_mean": [
                    0.32,
                    0.44
                  ],
                  "p2_5": 0.14,
                  "p97_5": 0.6
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 0.99,
                "sd": 1.54,
                "ci95_mean": [
                  0.27,
                  1.71
                ],
                "p2_5": -1.63,
                "p97_5": 3.45
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 1.55,
                "sd": 1.34,
                "ci95_mean": [
                  0.93,
                  2.18
                ],
                "p2_5": -0.57,
                "p97_5": 3.8
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 1.39,
                "sd": 1.79,
                "ci95_mean": [
                  0.55,
                  2.23
                ],
                "p2_5": -0.72,
                "p97_5": 5.24
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.98,
                  "sd": 1.87,
                  "ci95_mean": [
                    4.11,
                    5.85
                  ],
                  "p2_5": 2.16,
                  "p97_5": 8.3
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.61,
                  "sd": 0.55,
                  "ci95_mean": [
                    1.35,
                    1.87
                  ],
                  "p2_5": 0.72,
                  "p97_5": 2.36
                }
              },
              "ml_risk_score": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.83,
                  "sd": 1.73,
                  "ci95_mean": [
                    4.02,
                    5.64
                  ],
                  "p2_5": 2.49,
                  "p97_5": 7.96
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.52,
                  "sd": 0.53,
                  "ci95_mean": [
                    1.27,
                    1.76
                  ],
                  "p2_5": 0.53,
                  "p97_5": 2.35
                }
              },
              "t_learner_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.46,
                  "sd": 1.54,
                  "ci95_mean": [
                    3.73,
                    5.18
                  ],
                  "p2_5": 1.95,
                  "p97_5": 6.69
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.71,
                  "sd": 0.58,
                  "ci95_mean": [
                    1.44,
                    1.99
                  ],
                  "p2_5": 0.7,
                  "p97_5": 2.53
                }
              },
              "dr_aipw_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.74,
                  "sd": 1.53,
                  "ci95_mean": [
                    4.03,
                    5.46
                  ],
                  "p2_5": 2.14,
                  "p97_5": 7.27
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.71,
                  "sd": 0.68,
                  "ci95_mean": [
                    1.4,
                    2.03
                  ],
                  "p2_5": 0.7,
                  "p97_5": 3.07
                }
              },
              "pilot_regime_cate": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.12,
                  "sd": 1.85,
                  "ci95_mean": [
                    4.26,
                    5.99
                  ],
                  "p2_5": 1.95,
                  "p97_5": 8.68
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.77,
                  "sd": 0.73,
                  "ci95_mean": [
                    1.43,
                    2.11
                  ],
                  "p2_5": 0.53,
                  "p97_5": 2.88
                }
              },
              "oracle_features_paired_learner": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.94,
                  "sd": 1.56,
                  "ci95_mean": [
                    5.21,
                    6.67
                  ],
                  "p2_5": 3.22,
                  "p97_5": 8.68
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.93,
                  "sd": 0.63,
                  "ci95_mean": [
                    1.63,
                    2.23
                  ],
                  "p2_5": 0.89,
                  "p97_5": 2.89
                }
              },
              "random_lottery": {
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 1.43,
                  "sd": 0.41,
                  "ci95_mean": [
                    1.24,
                    1.63
                  ],
                  "p2_5": 0.64,
                  "p97_5": 2.16
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.76,
                  "sd": 0.25,
                  "ci95_mean": [
                    0.65,
                    0.88
                  ],
                  "p2_5": 0.28,
                  "p97_5": 1.19
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": -0.23,
                "sd": 1.04,
                "ci95_mean": [
                  -0.72,
                  0.25
                ],
                "p2_5": -2.18,
                "p97_5": 1.27
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": -0.09,
                "sd": 1.1,
                "ci95_mean": [
                  -0.6,
                  0.42
                ],
                "p2_5": -1.99,
                "p97_5": 1.65
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 0.14,
                "sd": 1.27,
                "ci95_mean": [
                  -0.45,
                  0.74
                ],
                "p2_5": -2.18,
                "p97_5": 2.18
              }
            }
          }
        }
      },
      "endogenous_load_crowding": {
        "gamma_0_0": {
          "gamma": 0.0,
          "budget_5pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.94,
                  "sd": 0.081,
                  "ci95_mean": [
                    0.902,
                    0.978
                  ],
                  "p2_5": 0.801,
                  "p97_5": 1.068
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.27,
                  "sd": 0.89,
                  "ci95_mean": [
                    2.85,
                    3.68
                  ],
                  "p2_5": 2.16,
                  "p97_5": 5.25
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    0.0,
                    0.0
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.0
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.855,
                  "sd": 0.076,
                  "ci95_mean": [
                    0.82,
                    0.891
                  ],
                  "p2_5": 0.765,
                  "p97_5": 1.024
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.38,
                  "sd": 0.76,
                  "ci95_mean": [
                    2.02,
                    2.74
                  ],
                  "p2_5": 1.25,
                  "p97_5": 3.61
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    0.0,
                    0.0
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.0
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.009,
                  "sd": 0.08,
                  "ci95_mean": [
                    0.971,
                    1.046
                  ],
                  "p2_5": 0.869,
                  "p97_5": 1.138
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.24,
                  "sd": 1.93,
                  "ci95_mean": [
                    7.34,
                    9.15
                  ],
                  "p2_5": 5.03,
                  "p97_5": 11.21
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.2,
                  "sd": 0.25,
                  "ci95_mean": [
                    0.08,
                    0.31
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.929,
                  "sd": 0.102,
                  "ci95_mean": [
                    0.881,
                    0.977
                  ],
                  "p2_5": 0.721,
                  "p97_5": 1.072
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.6,
                  "sd": 1.63,
                  "ci95_mean": [
                    5.84,
                    7.37
                  ],
                  "p2_5": 3.97,
                  "p97_5": 9.74
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.07,
                  "sd": 0.15,
                  "ci95_mean": [
                    0.0,
                    0.14
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.085,
                  "sd": 0.126,
                  "ci95_mean": [
                    1.026,
                    1.144
                  ],
                  "p2_5": 0.87,
                  "p97_5": 1.307
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 9.78,
                  "sd": 2.74,
                  "ci95_mean": [
                    8.49,
                    11.06
                  ],
                  "p2_5": 5.78,
                  "p97_5": 13.17
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.09,
                  "sd": 0.26,
                  "ci95_mean": [
                    -0.03,
                    0.21
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.74
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.236,
                  "sd": 0.11,
                  "ci95_mean": [
                    1.185,
                    1.288
                  ],
                  "p2_5": 1.074,
                  "p97_5": 1.453
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.65,
                  "sd": 1.78,
                  "ci95_mean": [
                    10.82,
                    12.49
                  ],
                  "p2_5": 8.83,
                  "p97_5": 14.67
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.11,
                  "sd": 0.17,
                  "ci95_mean": [
                    0.03,
                    0.19
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.34,
                "sd": 1.97,
                "ci95_mean": [
                  2.42,
                  4.26
                ],
                "p2_5": 0.36,
                "p97_5": 7.04
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.22,
                "sd": 1.74,
                "ci95_mean": [
                  3.41,
                  5.04
                ],
                "p2_5": 1.6,
                "p97_5": 7.45
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 6.51,
                "sd": 2.79,
                "ci95_mean": [
                  5.2,
                  7.82
                ],
                "p2_5": 2.7,
                "p97_5": 10.47
              }
            }
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.036,
                  "sd": 0.089,
                  "ci95_mean": [
                    1.994,
                    2.077
                  ],
                  "p2_5": 1.906,
                  "p97_5": 2.217
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.29,
                  "sd": 1.69,
                  "ci95_mean": [
                    10.5,
                    12.08
                  ],
                  "p2_5": 8.45,
                  "p97_5": 14.27
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.04,
                  "sd": 0.11,
                  "ci95_mean": [
                    -0.02,
                    0.09
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.991,
                  "sd": 0.103,
                  "ci95_mean": [
                    1.943,
                    2.039
                  ],
                  "p2_5": 1.829,
                  "p97_5": 2.196
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 10.12,
                  "sd": 1.34,
                  "ci95_mean": [
                    9.49,
                    10.75
                  ],
                  "p2_5": 7.93,
                  "p97_5": 12.27
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.02,
                  "sd": 0.08,
                  "ci95_mean": [
                    -0.02,
                    0.06
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.19
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.91,
                  "sd": 0.117,
                  "ci95_mean": [
                    1.855,
                    1.964
                  ],
                  "p2_5": 1.71,
                  "p97_5": 2.091
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 14.67,
                  "sd": 2.37,
                  "ci95_mean": [
                    13.56,
                    15.78
                  ],
                  "p2_5": 11.36,
                  "p97_5": 18.05
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.31,
                  "sd": 0.24,
                  "ci95_mean": [
                    0.19,
                    0.42
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.874,
                  "sd": 0.181,
                  "ci95_mean": [
                    1.789,
                    1.959
                  ],
                  "p2_5": 1.51,
                  "p97_5": 2.083
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 14.58,
                  "sd": 2.37,
                  "ci95_mean": [
                    13.47,
                    15.69
                  ],
                  "p2_5": 10.64,
                  "p97_5": 18.61
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.14,
                  "sd": 0.18,
                  "ci95_mean": [
                    0.06,
                    0.23
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.109,
                  "sd": 0.187,
                  "ci95_mean": [
                    2.021,
                    2.196
                  ],
                  "p2_5": 1.752,
                  "p97_5": 2.437
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 17.5,
                  "sd": 2.49,
                  "ci95_mean": [
                    16.33,
                    18.67
                  ],
                  "p2_5": 13.32,
                  "p97_5": 21.49
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.18,
                  "sd": 0.3,
                  "ci95_mean": [
                    0.04,
                    0.32
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.292,
                  "sd": 0.123,
                  "ci95_mean": [
                    2.234,
                    2.349
                  ],
                  "p2_5": 2.11,
                  "p97_5": 2.491
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 20.53,
                  "sd": 2.26,
                  "ci95_mean": [
                    19.47,
                    21.58
                  ],
                  "p2_5": 16.25,
                  "p97_5": 23.84
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.14,
                  "sd": 0.18,
                  "ci95_mean": [
                    0.06,
                    0.23
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.28,
                "sd": 2.98,
                "ci95_mean": [
                  1.89,
                  4.68
                ],
                "p2_5": -2.39,
                "p97_5": 8.56
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.46,
                "sd": 2.64,
                "ci95_mean": [
                  3.22,
                  5.69
                ],
                "p2_5": 0.15,
                "p97_5": 9.08
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 6.21,
                "sd": 2.94,
                "ci95_mean": [
                  4.83,
                  7.58
                ],
                "p2_5": -0.04,
                "p97_5": 10.66
              }
            }
          },
          "budget_15pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.08,
                  "sd": 0.112,
                  "ci95_mean": [
                    3.028,
                    3.132
                  ],
                  "p2_5": 2.927,
                  "p97_5": 3.267
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 20.64,
                  "sd": 1.98,
                  "ci95_mean": [
                    19.71,
                    21.57
                  ],
                  "p2_5": 16.77,
                  "p97_5": 23.26
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.22,
                  "sd": 0.27,
                  "ci95_mean": [
                    0.09,
                    0.34
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.098,
                  "sd": 0.128,
                  "ci95_mean": [
                    3.037,
                    3.158
                  ],
                  "p2_5": 2.882,
                  "p97_5": 3.328
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 19.93,
                  "sd": 1.76,
                  "ci95_mean": [
                    19.11,
                    20.76
                  ],
                  "p2_5": 16.81,
                  "p97_5": 23.09
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.16,
                  "sd": 0.22,
                  "ci95_mean": [
                    0.06,
                    0.26
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.55
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.679,
                  "sd": 0.128,
                  "ci95_mean": [
                    2.619,
                    2.739
                  ],
                  "p2_5": 2.524,
                  "p97_5": 2.946
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 19.99,
                  "sd": 2.55,
                  "ci95_mean": [
                    18.8,
                    21.18
                  ],
                  "p2_5": 16.05,
                  "p97_5": 23.81
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.38,
                  "sd": 0.25,
                  "ci95_mean": [
                    0.26,
                    0.49
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.782,
                  "sd": 0.242,
                  "ci95_mean": [
                    2.668,
                    2.895
                  ],
                  "p2_5": 2.284,
                  "p97_5": 3.103
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 21.12,
                  "sd": 2.87,
                  "ci95_mean": [
                    19.78,
                    22.47
                  ],
                  "p2_5": 16.25,
                  "p97_5": 24.78
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.25,
                  "sd": 0.24,
                  "ci95_mean": [
                    0.14,
                    0.36
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.075,
                  "sd": 0.204,
                  "ci95_mean": [
                    2.979,
                    3.17
                  ],
                  "p2_5": 2.756,
                  "p97_5": 3.463
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 24.14,
                  "sd": 2.6,
                  "ci95_mean": [
                    22.92,
                    25.35
                  ],
                  "p2_5": 20.39,
                  "p97_5": 29.26
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.32,
                  "sd": 0.4,
                  "ci95_mean": [
                    0.14,
                    0.51
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.27
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.252,
                  "sd": 0.146,
                  "ci95_mean": [
                    3.183,
                    3.32
                  ],
                  "p2_5": 3.012,
                  "p97_5": 3.476
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 27.4,
                  "sd": 2.04,
                  "ci95_mean": [
                    26.45,
                    28.36
                  ],
                  "p2_5": 24.18,
                  "p97_5": 30.7
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.27,
                  "sd": 0.28,
                  "ci95_mean": [
                    0.14,
                    0.4
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 0.49,
                "sd": 3.46,
                "ci95_mean": [
                  -1.13,
                  2.11
                ],
                "p2_5": -5.07,
                "p97_5": 5.97
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 1.19,
                "sd": 3.44,
                "ci95_mean": [
                  -0.42,
                  2.8
                ],
                "p2_5": -4.7,
                "p97_5": 7.1
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 3.5,
                "sd": 2.34,
                "ci95_mean": [
                  2.41,
                  4.6
                ],
                "p2_5": -0.74,
                "p97_5": 7.06
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.01,
                  "sd": 0.148,
                  "ci95_mean": [
                    3.94,
                    4.079
                  ],
                  "p2_5": 3.752,
                  "p97_5": 4.271
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 27.98,
                  "sd": 1.91,
                  "ci95_mean": [
                    27.08,
                    28.87
                  ],
                  "p2_5": 25.28,
                  "p97_5": 31.56
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.32,
                  "sd": 0.26,
                  "ci95_mean": [
                    0.2,
                    0.45
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.056,
                  "sd": 0.17,
                  "ci95_mean": [
                    3.976,
                    4.136
                  ],
                  "p2_5": 3.75,
                  "p97_5": 4.359
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 27.47,
                  "sd": 2.27,
                  "ci95_mean": [
                    26.41,
                    28.54
                  ],
                  "p2_5": 23.59,
                  "p97_5": 31.2
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.31,
                  "sd": 0.27,
                  "ci95_mean": [
                    0.18,
                    0.43
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.37,
                  "sd": 0.145,
                  "ci95_mean": [
                    3.302,
                    3.438
                  ],
                  "p2_5": 3.186,
                  "p97_5": 3.611
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 23.07,
                  "sd": 2.49,
                  "ci95_mean": [
                    21.91,
                    24.24
                  ],
                  "p2_5": 18.92,
                  "p97_5": 27.23
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.52,
                  "sd": 0.32,
                  "ci95_mean": [
                    0.37,
                    0.67
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.08
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.599,
                  "sd": 0.293,
                  "ci95_mean": [
                    3.462,
                    3.736
                  ],
                  "p2_5": 3.025,
                  "p97_5": 4.074
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 25.58,
                  "sd": 2.99,
                  "ci95_mean": [
                    24.18,
                    26.98
                  ],
                  "p2_5": 20.42,
                  "p97_5": 30.53
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.43,
                  "sd": 0.28,
                  "ci95_mean": [
                    0.3,
                    0.56
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.931,
                  "sd": 0.204,
                  "ci95_mean": [
                    3.836,
                    4.026
                  ],
                  "p2_5": 3.62,
                  "p97_5": 4.367
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 29.15,
                  "sd": 2.29,
                  "ci95_mean": [
                    28.08,
                    30.23
                  ],
                  "p2_5": 26.15,
                  "p97_5": 33.61
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.36,
                  "sd": 0.39,
                  "ci95_mean": [
                    0.18,
                    0.54
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.27
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.106,
                  "sd": 0.146,
                  "ci95_mean": [
                    4.038,
                    4.174
                  ],
                  "p2_5": 3.809,
                  "p97_5": 4.343
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 1.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    1.0,
                    1.0
                  ],
                  "p2_5": 1.0,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 32.85,
                  "sd": 2.78,
                  "ci95_mean": [
                    31.55,
                    34.15
                  ],
                  "p2_5": 28.88,
                  "p97_5": 38.48
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.36,
                  "sd": 0.29,
                  "ci95_mean": [
                    0.23,
                    0.49
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": -2.4,
                "sd": 3.08,
                "ci95_mean": [
                  -3.84,
                  -0.96
                ],
                "p2_5": -7.79,
                "p97_5": 2.36
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": -1.89,
                "sd": 2.9,
                "ci95_mean": [
                  -3.25,
                  -0.53
                ],
                "p2_5": -7.07,
                "p97_5": 2.39
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 1.17,
                "sd": 1.91,
                "ci95_mean": [
                  0.28,
                  2.07
                ],
                "p2_5": -2.57,
                "p97_5": 3.82
              }
            }
          }
        },
        "gamma_0_5": {
          "gamma": 0.5,
          "budget_5pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.94,
                  "sd": 0.081,
                  "ci95_mean": [
                    0.902,
                    0.978
                  ],
                  "p2_5": 0.801,
                  "p97_5": 1.068
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.995,
                  "sd": 0.011,
                  "ci95_mean": [
                    0.99,
                    1.0
                  ],
                  "p2_5": 0.967,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.24,
                  "sd": 0.89,
                  "ci95_mean": [
                    2.82,
                    3.65
                  ],
                  "p2_5": 2.16,
                  "p97_5": 5.24
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    0.0,
                    0.0
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.0
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.855,
                  "sd": 0.076,
                  "ci95_mean": [
                    0.82,
                    0.891
                  ],
                  "p2_5": 0.765,
                  "p97_5": 1.024
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.998,
                  "sd": 0.009,
                  "ci95_mean": [
                    0.994,
                    1.002
                  ],
                  "p2_5": 0.978,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.37,
                  "sd": 0.77,
                  "ci95_mean": [
                    2.01,
                    2.73
                  ],
                  "p2_5": 1.25,
                  "p97_5": 3.61
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    0.0,
                    0.0
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.0
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.009,
                  "sd": 0.08,
                  "ci95_mean": [
                    0.971,
                    1.046
                  ],
                  "p2_5": 0.869,
                  "p97_5": 1.138
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.984,
                  "sd": 0.024,
                  "ci95_mean": [
                    0.973,
                    0.995
                  ],
                  "p2_5": 0.935,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.12,
                  "sd": 1.89,
                  "ci95_mean": [
                    7.24,
                    9.01
                  ],
                  "p2_5": 5.03,
                  "p97_5": 11.15
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.2,
                  "sd": 0.25,
                  "ci95_mean": [
                    0.09,
                    0.32
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.929,
                  "sd": 0.102,
                  "ci95_mean": [
                    0.881,
                    0.977
                  ],
                  "p2_5": 0.721,
                  "p97_5": 1.072
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.995,
                  "sd": 0.012,
                  "ci95_mean": [
                    0.99,
                    1.0
                  ],
                  "p2_5": 0.966,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.56,
                  "sd": 1.62,
                  "ci95_mean": [
                    5.81,
                    7.32
                  ],
                  "p2_5": 3.97,
                  "p97_5": 9.72
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.07,
                  "sd": 0.15,
                  "ci95_mean": [
                    0.0,
                    0.14
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.085,
                  "sd": 0.126,
                  "ci95_mean": [
                    1.026,
                    1.144
                  ],
                  "p2_5": 0.87,
                  "p97_5": 1.307
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.953,
                  "sd": 0.044,
                  "ci95_mean": [
                    0.932,
                    0.973
                  ],
                  "p2_5": 0.867,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 9.45,
                  "sd": 2.58,
                  "ci95_mean": [
                    8.25,
                    10.66
                  ],
                  "p2_5": 5.73,
                  "p97_5": 12.47
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.09,
                  "sd": 0.26,
                  "ci95_mean": [
                    -0.03,
                    0.21
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.74
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.236,
                  "sd": 0.11,
                  "ci95_mean": [
                    1.185,
                    1.288
                  ],
                  "p2_5": 1.074,
                  "p97_5": 1.453
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.896,
                  "sd": 0.043,
                  "ci95_mean": [
                    0.876,
                    0.917
                  ],
                  "p2_5": 0.816,
                  "p97_5": 0.964
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 10.67,
                  "sd": 1.55,
                  "ci95_mean": [
                    9.95,
                    11.4
                  ],
                  "p2_5": 8.17,
                  "p97_5": 13.31
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.14,
                  "sd": 0.17,
                  "ci95_mean": [
                    0.06,
                    0.22
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.33,
                "sd": 1.96,
                "ci95_mean": [
                  2.41,
                  4.24
                ],
                "p2_5": 0.4,
                "p97_5": 7.08
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.19,
                "sd": 1.73,
                "ci95_mean": [
                  3.39,
                  5.0
                ],
                "p2_5": 1.6,
                "p97_5": 7.43
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 6.22,
                "sd": 2.64,
                "ci95_mean": [
                  4.98,
                  7.45
                ],
                "p2_5": 2.33,
                "p97_5": 9.93
              }
            }
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.036,
                  "sd": 0.089,
                  "ci95_mean": [
                    1.994,
                    2.077
                  ],
                  "p2_5": 1.906,
                  "p97_5": 2.217
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.659,
                  "sd": 0.019,
                  "ci95_mean": [
                    0.65,
                    0.668
                  ],
                  "p2_5": 0.622,
                  "p97_5": 0.688
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.03,
                  "sd": 2.0,
                  "ci95_mean": [
                    6.09,
                    7.96
                  ],
                  "p2_5": 3.86,
                  "p97_5": 10.41
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.07,
                  "sd": 0.14,
                  "ci95_mean": [
                    0.0,
                    0.13
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.991,
                  "sd": 0.103,
                  "ci95_mean": [
                    1.943,
                    2.039
                  ],
                  "p2_5": 1.829,
                  "p97_5": 2.196
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.669,
                  "sd": 0.023,
                  "ci95_mean": [
                    0.659,
                    0.68
                  ],
                  "p2_5": 0.626,
                  "p97_5": 0.707
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.2,
                  "sd": 1.49,
                  "ci95_mean": [
                    5.5,
                    6.9
                  ],
                  "p2_5": 3.45,
                  "p97_5": 8.61
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.05,
                  "sd": 0.13,
                  "ci95_mean": [
                    -0.01,
                    0.11
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.91,
                  "sd": 0.117,
                  "ci95_mean": [
                    1.855,
                    1.964
                  ],
                  "p2_5": 1.71,
                  "p97_5": 2.091
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.688,
                  "sd": 0.028,
                  "ci95_mean": [
                    0.675,
                    0.701
                  ],
                  "p2_5": 0.647,
                  "p97_5": 0.738
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.02,
                  "sd": 1.6,
                  "ci95_mean": [
                    10.27,
                    11.77
                  ],
                  "p2_5": 8.22,
                  "p97_5": 13.38
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.36,
                  "sd": 0.24,
                  "ci95_mean": [
                    0.25,
                    0.47
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.874,
                  "sd": 0.181,
                  "ci95_mean": [
                    1.789,
                    1.959
                  ],
                  "p2_5": 1.51,
                  "p97_5": 2.083
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.699,
                  "sd": 0.047,
                  "ci95_mean": [
                    0.677,
                    0.721
                  ],
                  "p2_5": 0.649,
                  "p97_5": 0.797
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 10.68,
                  "sd": 2.07,
                  "ci95_mean": [
                    9.71,
                    11.65
                  ],
                  "p2_5": 7.13,
                  "p97_5": 14.43
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.2,
                  "sd": 0.25,
                  "ci95_mean": [
                    0.09,
                    0.32
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.109,
                  "sd": 0.187,
                  "ci95_mean": [
                    2.021,
                    2.196
                  ],
                  "p2_5": 1.752,
                  "p97_5": 2.437
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.646,
                  "sd": 0.04,
                  "ci95_mean": [
                    0.627,
                    0.664
                  ],
                  "p2_5": 0.582,
                  "p97_5": 0.727
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 12.23,
                  "sd": 1.95,
                  "ci95_mean": [
                    11.31,
                    13.14
                  ],
                  "p2_5": 9.22,
                  "p97_5": 15.59
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.31,
                  "sd": 0.33,
                  "ci95_mean": [
                    0.16,
                    0.46
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.93
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.292,
                  "sd": 0.123,
                  "ci95_mean": [
                    2.234,
                    2.349
                  ],
                  "p2_5": 2.11,
                  "p97_5": 2.491
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.608,
                  "sd": 0.023,
                  "ci95_mean": [
                    0.598,
                    0.619
                  ],
                  "p2_5": 0.573,
                  "p97_5": 0.643
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 13.78,
                  "sd": 1.71,
                  "ci95_mean": [
                    12.98,
                    14.58
                  ],
                  "p2_5": 10.75,
                  "p97_5": 16.3
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.37,
                  "sd": 0.3,
                  "ci95_mean": [
                    0.23,
                    0.5
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.88
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.66,
                "sd": 2.58,
                "ci95_mean": [
                  2.45,
                  4.86
                ],
                "p2_5": -0.02,
                "p97_5": 8.18
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.48,
                "sd": 2.25,
                "ci95_mean": [
                  3.43,
                  5.53
                ],
                "p2_5": 1.26,
                "p97_5": 8.03
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 5.2,
                "sd": 2.75,
                "ci95_mean": [
                  3.91,
                  6.49
                ],
                "p2_5": 0.76,
                "p97_5": 8.96
              }
            }
          },
          "budget_15pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.08,
                  "sd": 0.112,
                  "ci95_mean": [
                    3.028,
                    3.132
                  ],
                  "p2_5": 2.927,
                  "p97_5": 3.267
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.491,
                  "sd": 0.013,
                  "ci95_mean": [
                    0.484,
                    0.497
                  ],
                  "p2_5": 0.469,
                  "p97_5": 0.509
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 10.06,
                  "sd": 1.68,
                  "ci95_mean": [
                    9.27,
                    10.84
                  ],
                  "p2_5": 7.62,
                  "p97_5": 12.94
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.55,
                  "sd": 0.43,
                  "ci95_mean": [
                    0.35,
                    0.75
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.4
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.098,
                  "sd": 0.128,
                  "ci95_mean": [
                    3.037,
                    3.158
                  ],
                  "p2_5": 2.882,
                  "p97_5": 3.328
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.489,
                  "sd": 0.015,
                  "ci95_mean": [
                    0.481,
                    0.496
                  ],
                  "p2_5": 0.462,
                  "p97_5": 0.515
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 9.58,
                  "sd": 1.91,
                  "ci95_mean": [
                    8.69,
                    10.47
                  ],
                  "p2_5": 6.25,
                  "p97_5": 12.13
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.49,
                  "sd": 0.37,
                  "ci95_mean": [
                    0.32,
                    0.66
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.02
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.679,
                  "sd": 0.128,
                  "ci95_mean": [
                    2.619,
                    2.739
                  ],
                  "p2_5": 2.524,
                  "p97_5": 2.946
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.544,
                  "sd": 0.018,
                  "ci95_mean": [
                    0.536,
                    0.553
                  ],
                  "p2_5": 0.507,
                  "p97_5": 0.568
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.99,
                  "sd": 1.84,
                  "ci95_mean": [
                    11.13,
                    12.85
                  ],
                  "p2_5": 9.03,
                  "p97_5": 15.26
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.7,
                  "sd": 0.37,
                  "ci95_mean": [
                    0.53,
                    0.88
                  ],
                  "p2_5": 0.13,
                  "p97_5": 1.42
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.782,
                  "sd": 0.242,
                  "ci95_mean": [
                    2.668,
                    2.895
                  ],
                  "p2_5": 2.284,
                  "p97_5": 3.103
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.531,
                  "sd": 0.036,
                  "ci95_mean": [
                    0.514,
                    0.548
                  ],
                  "p2_5": 0.488,
                  "p97_5": 0.609
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 12.16,
                  "sd": 2.1,
                  "ci95_mean": [
                    11.18,
                    13.15
                  ],
                  "p2_5": 8.92,
                  "p97_5": 15.84
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.6,
                  "sd": 0.4,
                  "ci95_mean": [
                    0.41,
                    0.79
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.28
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.075,
                  "sd": 0.204,
                  "ci95_mean": [
                    2.979,
                    3.17
                  ],
                  "p2_5": 2.756,
                  "p97_5": 3.463
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.492,
                  "sd": 0.024,
                  "ci95_mean": [
                    0.481,
                    0.503
                  ],
                  "p2_5": 0.448,
                  "p97_5": 0.532
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 12.44,
                  "sd": 2.2,
                  "ci95_mean": [
                    11.41,
                    13.47
                  ],
                  "p2_5": 9.2,
                  "p97_5": 16.63
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.81,
                  "sd": 0.55,
                  "ci95_mean": [
                    0.56,
                    1.07
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.8
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.252,
                  "sd": 0.146,
                  "ci95_mean": [
                    3.183,
                    3.32
                  ],
                  "p2_5": 3.012,
                  "p97_5": 3.476
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.471,
                  "sd": 0.016,
                  "ci95_mean": [
                    0.463,
                    0.478
                  ],
                  "p2_5": 0.447,
                  "p97_5": 0.498
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 13.93,
                  "sd": 1.94,
                  "ci95_mean": [
                    13.02,
                    14.84
                  ],
                  "p2_5": 10.41,
                  "p97_5": 16.62
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.87,
                  "sd": 0.48,
                  "ci95_mean": [
                    0.65,
                    1.09
                  ],
                  "p2_5": 0.03,
                  "p97_5": 1.71
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 2.11,
                "sd": 1.66,
                "ci95_mean": [
                  1.33,
                  2.88
                ],
                "p2_5": -0.23,
                "p97_5": 5.53
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 2.58,
                "sd": 1.68,
                "ci95_mean": [
                  1.8,
                  3.37
                ],
                "p2_5": 0.25,
                "p97_5": 6.13
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 2.38,
                "sd": 2.05,
                "ci95_mean": [
                  1.42,
                  3.34
                ],
                "p2_5": -1.06,
                "p97_5": 5.79
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.01,
                  "sd": 0.148,
                  "ci95_mean": [
                    3.94,
                    4.079
                  ],
                  "p2_5": 3.752,
                  "p97_5": 4.271
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.4,
                  "sd": 0.012,
                  "ci95_mean": [
                    0.394,
                    0.405
                  ],
                  "p2_5": 0.379,
                  "p97_5": 0.421
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.7,
                  "sd": 2.01,
                  "ci95_mean": [
                    10.76,
                    12.64
                  ],
                  "p2_5": 9.01,
                  "p97_5": 14.97
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.06,
                  "sd": 0.48,
                  "ci95_mean": [
                    0.84,
                    1.28
                  ],
                  "p2_5": 0.23,
                  "p97_5": 2.02
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.056,
                  "sd": 0.17,
                  "ci95_mean": [
                    3.976,
                    4.136
                  ],
                  "p2_5": 3.75,
                  "p97_5": 4.359
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.396,
                  "sd": 0.013,
                  "ci95_mean": [
                    0.39,
                    0.402
                  ],
                  "p2_5": 0.373,
                  "p97_5": 0.421
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.06,
                  "sd": 2.37,
                  "ci95_mean": [
                    9.95,
                    12.17
                  ],
                  "p2_5": 7.85,
                  "p97_5": 15.35
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.02,
                  "sd": 0.6,
                  "ci95_mean": [
                    0.73,
                    1.3
                  ],
                  "p2_5": 0.09,
                  "p97_5": 2.09
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.37,
                  "sd": 0.145,
                  "ci95_mean": [
                    3.302,
                    3.438
                  ],
                  "p2_5": 3.186,
                  "p97_5": 3.611
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.458,
                  "sd": 0.015,
                  "ci95_mean": [
                    0.451,
                    0.465
                  ],
                  "p2_5": 0.434,
                  "p97_5": 0.478
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.63,
                  "sd": 1.85,
                  "ci95_mean": [
                    10.76,
                    12.49
                  ],
                  "p2_5": 8.54,
                  "p97_5": 15.26
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.08,
                  "sd": 0.47,
                  "ci95_mean": [
                    0.86,
                    1.31
                  ],
                  "p2_5": 0.26,
                  "p97_5": 1.76
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.599,
                  "sd": 0.293,
                  "ci95_mean": [
                    3.462,
                    3.736
                  ],
                  "p2_5": 3.025,
                  "p97_5": 4.074
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.437,
                  "sd": 0.029,
                  "ci95_mean": [
                    0.423,
                    0.45
                  ],
                  "p2_5": 0.394,
                  "p97_5": 0.497
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 11.95,
                  "sd": 2.26,
                  "ci95_mean": [
                    10.9,
                    13.01
                  ],
                  "p2_5": 7.99,
                  "p97_5": 15.36
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.1,
                  "sd": 0.53,
                  "ci95_mean": [
                    0.85,
                    1.35
                  ],
                  "p2_5": 0.32,
                  "p97_5": 2.01
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.931,
                  "sd": 0.204,
                  "ci95_mean": [
                    3.836,
                    4.026
                  ],
                  "p2_5": 3.62,
                  "p97_5": 4.367
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.406,
                  "sd": 0.016,
                  "ci95_mean": [
                    0.399,
                    0.414
                  ],
                  "p2_5": 0.373,
                  "p97_5": 0.433
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 12.35,
                  "sd": 1.96,
                  "ci95_mean": [
                    11.43,
                    13.27
                  ],
                  "p2_5": 9.63,
                  "p97_5": 16.24
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.1,
                  "sd": 0.61,
                  "ci95_mean": [
                    0.81,
                    1.38
                  ],
                  "p2_5": 0.15,
                  "p97_5": 2.04
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.106,
                  "sd": 0.146,
                  "ci95_mean": [
                    4.038,
                    4.174
                  ],
                  "p2_5": 3.809,
                  "p97_5": 4.343
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.392,
                  "sd": 0.011,
                  "ci95_mean": [
                    0.387,
                    0.397
                  ],
                  "p2_5": 0.374,
                  "p97_5": 0.416
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 13.59,
                  "sd": 1.78,
                  "ci95_mean": [
                    12.75,
                    14.42
                  ],
                  "p2_5": 10.77,
                  "p97_5": 16.54
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.35,
                  "sd": 0.58,
                  "ci95_mean": [
                    1.08,
                    1.63
                  ],
                  "p2_5": 0.4,
                  "p97_5": 2.43
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 0.26,
                "sd": 1.34,
                "ci95_mean": [
                  -0.37,
                  0.88
                ],
                "p2_5": -2.18,
                "p97_5": 2.27
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 0.89,
                "sd": 1.68,
                "ci95_mean": [
                  0.1,
                  1.68
                ],
                "p2_5": -2.27,
                "p97_5": 3.52
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 0.66,
                "sd": 1.33,
                "ci95_mean": [
                  0.04,
                  1.28
                ],
                "p2_5": -1.54,
                "p97_5": 2.9
              }
            }
          }
        },
        "gamma_1_0": {
          "gamma": 1.0,
          "budget_5pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.94,
                  "sd": 0.081,
                  "ci95_mean": [
                    0.902,
                    0.978
                  ],
                  "p2_5": 0.801,
                  "p97_5": 1.068
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.99,
                  "sd": 0.021,
                  "ci95_mean": [
                    0.98,
                    1.0
                  ],
                  "p2_5": 0.937,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.21,
                  "sd": 0.89,
                  "ci95_mean": [
                    2.79,
                    3.63
                  ],
                  "p2_5": 2.16,
                  "p97_5": 5.22
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    0.0,
                    0.0
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.0
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.855,
                  "sd": 0.076,
                  "ci95_mean": [
                    0.82,
                    0.891
                  ],
                  "p2_5": 0.765,
                  "p97_5": 1.024
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.996,
                  "sd": 0.018,
                  "ci95_mean": [
                    0.988,
                    1.004
                  ],
                  "p2_5": 0.958,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.36,
                  "sd": 0.77,
                  "ci95_mean": [
                    2.0,
                    2.72
                  ],
                  "p2_5": 1.25,
                  "p97_5": 3.61
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    0.0,
                    0.0
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.0
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.009,
                  "sd": 0.08,
                  "ci95_mean": [
                    0.971,
                    1.046
                  ],
                  "p2_5": 0.869,
                  "p97_5": 1.138
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.969,
                  "sd": 0.045,
                  "ci95_mean": [
                    0.948,
                    0.99
                  ],
                  "p2_5": 0.878,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.01,
                  "sd": 1.86,
                  "ci95_mean": [
                    7.14,
                    8.89
                  ],
                  "p2_5": 5.03,
                  "p97_5": 11.1
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.2,
                  "sd": 0.24,
                  "ci95_mean": [
                    0.09,
                    0.32
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.929,
                  "sd": 0.102,
                  "ci95_mean": [
                    0.881,
                    0.977
                  ],
                  "p2_5": 0.721,
                  "p97_5": 1.072
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.99,
                  "sd": 0.022,
                  "ci95_mean": [
                    0.98,
                    1.001
                  ],
                  "p2_5": 0.934,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.53,
                  "sd": 1.6,
                  "ci95_mean": [
                    5.78,
                    7.28
                  ],
                  "p2_5": 3.97,
                  "p97_5": 9.71
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.07,
                  "sd": 0.15,
                  "ci95_mean": [
                    0.0,
                    0.14
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.085,
                  "sd": 0.126,
                  "ci95_mean": [
                    1.026,
                    1.144
                  ],
                  "p2_5": 0.87,
                  "p97_5": 1.307
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.913,
                  "sd": 0.079,
                  "ci95_mean": [
                    0.876,
                    0.949
                  ],
                  "p2_5": 0.766,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 9.17,
                  "sd": 2.46,
                  "ci95_mean": [
                    8.02,
                    10.33
                  ],
                  "p2_5": 5.55,
                  "p97_5": 12.29
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.09,
                  "sd": 0.26,
                  "ci95_mean": [
                    -0.03,
                    0.21
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.74
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.236,
                  "sd": 0.11,
                  "ci95_mean": [
                    1.185,
                    1.288
                  ],
                  "p2_5": 1.074,
                  "p97_5": 1.453
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.815,
                  "sd": 0.071,
                  "ci95_mean": [
                    0.782,
                    0.848
                  ],
                  "p2_5": 0.689,
                  "p97_5": 0.931
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 9.9,
                  "sd": 1.55,
                  "ci95_mean": [
                    9.17,
                    10.62
                  ],
                  "p2_5": 7.36,
                  "p97_5": 12.41
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.17,
                  "sd": 0.18,
                  "ci95_mean": [
                    0.08,
                    0.25
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.32,
                "sd": 1.95,
                "ci95_mean": [
                  2.41,
                  4.23
                ],
                "p2_5": 0.44,
                "p97_5": 7.12
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.17,
                "sd": 1.72,
                "ci95_mean": [
                  3.37,
                  4.97
                ],
                "p2_5": 1.6,
                "p97_5": 7.42
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 5.96,
                "sd": 2.53,
                "ci95_mean": [
                  4.78,
                  7.15
                ],
                "p2_5": 2.0,
                "p97_5": 9.59
              }
            }
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.036,
                  "sd": 0.089,
                  "ci95_mean": [
                    1.994,
                    2.077
                  ],
                  "p2_5": 1.906,
                  "p97_5": 2.217
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.492,
                  "sd": 0.021,
                  "ci95_mean": [
                    0.482,
                    0.502
                  ],
                  "p2_5": 0.451,
                  "p97_5": 0.525
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.04,
                  "sd": 1.95,
                  "ci95_mean": [
                    4.12,
                    5.95
                  ],
                  "p2_5": 2.1,
                  "p97_5": 8.81
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.17,
                  "sd": 0.2,
                  "ci95_mean": [
                    0.08,
                    0.27
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.52
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.991,
                  "sd": 0.103,
                  "ci95_mean": [
                    1.943,
                    2.039
                  ],
                  "p2_5": 1.829,
                  "p97_5": 2.196
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.504,
                  "sd": 0.025,
                  "ci95_mean": [
                    0.492,
                    0.515
                  ],
                  "p2_5": 0.456,
                  "p97_5": 0.547
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.26,
                  "sd": 1.37,
                  "ci95_mean": [
                    3.62,
                    4.9
                  ],
                  "p2_5": 2.16,
                  "p97_5": 6.85
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.14,
                  "sd": 0.18,
                  "ci95_mean": [
                    0.06,
                    0.22
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.42
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.91,
                  "sd": 0.117,
                  "ci95_mean": [
                    1.855,
                    1.964
                  ],
                  "p2_5": 1.71,
                  "p97_5": 2.091
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.526,
                  "sd": 0.033,
                  "ci95_mean": [
                    0.51,
                    0.541
                  ],
                  "p2_5": 0.478,
                  "p97_5": 0.585
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.6,
                  "sd": 1.6,
                  "ci95_mean": [
                    7.85,
                    9.34
                  ],
                  "p2_5": 6.11,
                  "p97_5": 10.89
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.57,
                  "sd": 0.34,
                  "ci95_mean": [
                    0.42,
                    0.73
                  ],
                  "p2_5": 0.03,
                  "p97_5": 1.23
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.874,
                  "sd": 0.181,
                  "ci95_mean": [
                    1.789,
                    1.959
                  ],
                  "p2_5": 1.51,
                  "p97_5": 2.083
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.539,
                  "sd": 0.058,
                  "ci95_mean": [
                    0.512,
                    0.566
                  ],
                  "p2_5": 0.48,
                  "p97_5": 0.662
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.27,
                  "sd": 1.86,
                  "ci95_mean": [
                    7.4,
                    9.14
                  ],
                  "p2_5": 5.28,
                  "p97_5": 11.92
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.33,
                  "sd": 0.28,
                  "ci95_mean": [
                    0.2,
                    0.46
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.109,
                  "sd": 0.187,
                  "ci95_mean": [
                    2.021,
                    2.196
                  ],
                  "p2_5": 1.752,
                  "p97_5": 2.437
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.478,
                  "sd": 0.044,
                  "ci95_mean": [
                    0.457,
                    0.498
                  ],
                  "p2_5": 0.411,
                  "p97_5": 0.571
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.81,
                  "sd": 1.93,
                  "ci95_mean": [
                    7.91,
                    9.71
                  ],
                  "p2_5": 5.84,
                  "p97_5": 11.93
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.53,
                  "sd": 0.48,
                  "ci95_mean": [
                    0.31,
                    0.76
                  ],
                  "p2_5": 0.0,
                  "p97_5": 1.46
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.292,
                  "sd": 0.123,
                  "ci95_mean": [
                    2.234,
                    2.349
                  ],
                  "p2_5": 2.11,
                  "p97_5": 2.491
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.438,
                  "sd": 0.024,
                  "ci95_mean": [
                    0.427,
                    0.449
                  ],
                  "p2_5": 0.401,
                  "p97_5": 0.474
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 9.93,
                  "sd": 1.5,
                  "ci95_mean": [
                    9.23,
                    10.63
                  ],
                  "p2_5": 7.52,
                  "p97_5": 11.78
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.6,
                  "sd": 0.38,
                  "ci95_mean": [
                    0.42,
                    0.78
                  ],
                  "p2_5": 0.03,
                  "p97_5": 1.29
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.23,
                "sd": 2.32,
                "ci95_mean": [
                  2.15,
                  4.32
                ],
                "p2_5": -0.67,
                "p97_5": 7.2
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.01,
                "sd": 2.02,
                "ci95_mean": [
                  3.06,
                  4.96
                ],
                "p2_5": 1.35,
                "p97_5": 7.72
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 3.77,
                "sd": 2.38,
                "ci95_mean": [
                  2.66,
                  4.89
                ],
                "p2_5": -0.06,
                "p97_5": 7.44
              }
            }
          },
          "budget_15pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.08,
                  "sd": 0.112,
                  "ci95_mean": [
                    3.028,
                    3.132
                  ],
                  "p2_5": 2.927,
                  "p97_5": 3.267
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.325,
                  "sd": 0.012,
                  "ci95_mean": [
                    0.32,
                    0.331
                  ],
                  "p2_5": 0.306,
                  "p97_5": 0.342
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.43,
                  "sd": 1.48,
                  "ci95_mean": [
                    5.73,
                    7.12
                  ],
                  "p2_5": 3.73,
                  "p97_5": 8.77
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.81,
                  "sd": 0.47,
                  "ci95_mean": [
                    0.59,
                    1.03
                  ],
                  "p2_5": 0.07,
                  "p97_5": 1.63
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.098,
                  "sd": 0.128,
                  "ci95_mean": [
                    3.037,
                    3.158
                  ],
                  "p2_5": 2.882,
                  "p97_5": 3.328
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.323,
                  "sd": 0.013,
                  "ci95_mean": [
                    0.317,
                    0.33
                  ],
                  "p2_5": 0.301,
                  "p97_5": 0.347
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.11,
                  "sd": 1.54,
                  "ci95_mean": [
                    5.4,
                    6.83
                  ],
                  "p2_5": 4.08,
                  "p97_5": 8.59
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.76,
                  "sd": 0.42,
                  "ci95_mean": [
                    0.56,
                    0.95
                  ],
                  "p2_5": 0.02,
                  "p97_5": 1.44
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.679,
                  "sd": 0.128,
                  "ci95_mean": [
                    2.619,
                    2.739
                  ],
                  "p2_5": 2.524,
                  "p97_5": 2.946
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.374,
                  "sd": 0.017,
                  "ci95_mean": [
                    0.366,
                    0.382
                  ],
                  "p2_5": 0.34,
                  "p97_5": 0.396
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.35,
                  "sd": 1.73,
                  "ci95_mean": [
                    7.54,
                    9.16
                  ],
                  "p2_5": 6.05,
                  "p97_5": 11.4
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.03,
                  "sd": 0.53,
                  "ci95_mean": [
                    0.78,
                    1.29
                  ],
                  "p2_5": 0.36,
                  "p97_5": 1.98
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.782,
                  "sd": 0.242,
                  "ci95_mean": [
                    2.668,
                    2.895
                  ],
                  "p2_5": 2.284,
                  "p97_5": 3.103
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.362,
                  "sd": 0.034,
                  "ci95_mean": [
                    0.346,
                    0.378
                  ],
                  "p2_5": 0.322,
                  "p97_5": 0.438
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.31,
                  "sd": 1.8,
                  "ci95_mean": [
                    7.47,
                    9.15
                  ],
                  "p2_5": 5.81,
                  "p97_5": 10.97
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.96,
                  "sd": 0.56,
                  "ci95_mean": [
                    0.69,
                    1.22
                  ],
                  "p2_5": 0.31,
                  "p97_5": 2.08
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.075,
                  "sd": 0.204,
                  "ci95_mean": [
                    2.979,
                    3.17
                  ],
                  "p2_5": 2.756,
                  "p97_5": 3.463
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.327,
                  "sd": 0.021,
                  "ci95_mean": [
                    0.317,
                    0.337
                  ],
                  "p2_5": 0.289,
                  "p97_5": 0.363
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.95,
                  "sd": 2.04,
                  "ci95_mean": [
                    7.0,
                    8.91
                  ],
                  "p2_5": 4.35,
                  "p97_5": 11.11
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.18,
                  "sd": 0.69,
                  "ci95_mean": [
                    0.85,
                    1.5
                  ],
                  "p2_5": 0.22,
                  "p97_5": 2.25
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.252,
                  "sd": 0.146,
                  "ci95_mean": [
                    3.183,
                    3.32
                  ],
                  "p2_5": 3.012,
                  "p97_5": 3.476
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.308,
                  "sd": 0.014,
                  "ci95_mean": [
                    0.302,
                    0.315
                  ],
                  "p2_5": 0.288,
                  "p97_5": 0.332
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.66,
                  "sd": 1.69,
                  "ci95_mean": [
                    7.88,
                    9.45
                  ],
                  "p2_5": 5.28,
                  "p97_5": 10.83
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.36,
                  "sd": 0.58,
                  "ci95_mean": [
                    1.09,
                    1.63
                  ],
                  "p2_5": 0.42,
                  "p97_5": 2.31
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 1.88,
                "sd": 1.39,
                "ci95_mean": [
                  1.23,
                  2.53
                ],
                "p2_5": 0.23,
                "p97_5": 4.67
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 2.19,
                "sd": 1.37,
                "ci95_mean": [
                  1.55,
                  2.84
                ],
                "p2_5": 0.46,
                "p97_5": 4.99
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 1.52,
                "sd": 1.94,
                "ci95_mean": [
                  0.62,
                  2.43
                ],
                "p2_5": -1.52,
                "p97_5": 4.73
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.01,
                  "sd": 0.148,
                  "ci95_mean": [
                    3.94,
                    4.079
                  ],
                  "p2_5": 3.752,
                  "p97_5": 4.271
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.25,
                  "sd": 0.009,
                  "ci95_mean": [
                    0.245,
                    0.254
                  ],
                  "p2_5": 0.234,
                  "p97_5": 0.267
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.66,
                  "sd": 1.75,
                  "ci95_mean": [
                    5.84,
                    7.48
                  ],
                  "p2_5": 3.96,
                  "p97_5": 9.54
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.47,
                  "sd": 0.52,
                  "ci95_mean": [
                    1.23,
                    1.71
                  ],
                  "p2_5": 0.63,
                  "p97_5": 2.33
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.056,
                  "sd": 0.17,
                  "ci95_mean": [
                    3.976,
                    4.136
                  ],
                  "p2_5": 3.75,
                  "p97_5": 4.359
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.247,
                  "sd": 0.01,
                  "ci95_mean": [
                    0.242,
                    0.252
                  ],
                  "p2_5": 0.23,
                  "p97_5": 0.267
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.33,
                  "sd": 1.81,
                  "ci95_mean": [
                    5.48,
                    7.18
                  ],
                  "p2_5": 3.75,
                  "p97_5": 9.63
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.4,
                  "sd": 0.53,
                  "ci95_mean": [
                    1.15,
                    1.65
                  ],
                  "p2_5": 0.46,
                  "p97_5": 2.35
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.37,
                  "sd": 0.145,
                  "ci95_mean": [
                    3.302,
                    3.438
                  ],
                  "p2_5": 3.186,
                  "p97_5": 3.611
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.297,
                  "sd": 0.013,
                  "ci95_mean": [
                    0.291,
                    0.303
                  ],
                  "p2_5": 0.277,
                  "p97_5": 0.314
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.27,
                  "sd": 1.5,
                  "ci95_mean": [
                    6.57,
                    7.97
                  ],
                  "p2_5": 4.92,
                  "p97_5": 9.66
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.48,
                  "sd": 0.53,
                  "ci95_mean": [
                    1.24,
                    1.73
                  ],
                  "p2_5": 0.45,
                  "p97_5": 2.2
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.599,
                  "sd": 0.293,
                  "ci95_mean": [
                    3.462,
                    3.736
                  ],
                  "p2_5": 3.025,
                  "p97_5": 4.074
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.28,
                  "sd": 0.024,
                  "ci95_mean": [
                    0.268,
                    0.291
                  ],
                  "p2_5": 0.246,
                  "p97_5": 0.331
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.17,
                  "sd": 1.65,
                  "ci95_mean": [
                    6.4,
                    7.94
                  ],
                  "p2_5": 4.42,
                  "p97_5": 9.77
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.52,
                  "sd": 0.63,
                  "ci95_mean": [
                    1.22,
                    1.81
                  ],
                  "p2_5": 0.54,
                  "p97_5": 2.79
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.931,
                  "sd": 0.204,
                  "ci95_mean": [
                    3.836,
                    4.026
                  ],
                  "p2_5": 3.62,
                  "p97_5": 4.367
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.255,
                  "sd": 0.013,
                  "ci95_mean": [
                    0.249,
                    0.261
                  ],
                  "p2_5": 0.229,
                  "p97_5": 0.276
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.09,
                  "sd": 1.81,
                  "ci95_mean": [
                    6.24,
                    7.94
                  ],
                  "p2_5": 3.9,
                  "p97_5": 10.27
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.59,
                  "sd": 0.67,
                  "ci95_mean": [
                    1.28,
                    1.91
                  ],
                  "p2_5": 0.46,
                  "p97_5": 2.63
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.106,
                  "sd": 0.146,
                  "ci95_mean": [
                    4.038,
                    4.174
                  ],
                  "p2_5": 3.809,
                  "p97_5": 4.343
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.244,
                  "sd": 0.009,
                  "ci95_mean": [
                    0.24,
                    0.248
                  ],
                  "p2_5": 0.23,
                  "p97_5": 0.263
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.72,
                  "sd": 1.58,
                  "ci95_mean": [
                    6.98,
                    8.46
                  ],
                  "p2_5": 4.78,
                  "p97_5": 10.21
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.81,
                  "sd": 0.61,
                  "ci95_mean": [
                    1.52,
                    2.1
                  ],
                  "p2_5": 0.76,
                  "p97_5": 2.8
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 0.5,
                "sd": 1.1,
                "ci95_mean": [
                  -0.01,
                  1.02
                ],
                "p2_5": -1.72,
                "p97_5": 2.15
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 0.84,
                "sd": 1.14,
                "ci95_mean": [
                  0.3,
                  1.37
                ],
                "p2_5": -1.0,
                "p97_5": 2.64
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 0.42,
                "sd": 1.33,
                "ci95_mean": [
                  -0.2,
                  1.05
                ],
                "p2_5": -1.88,
                "p97_5": 2.97
              }
            }
          }
        },
        "gamma_2_0": {
          "gamma": 2.0,
          "budget_5pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.94,
                  "sd": 0.081,
                  "ci95_mean": [
                    0.902,
                    0.978
                  ],
                  "p2_5": 0.801,
                  "p97_5": 1.068
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.98,
                  "sd": 0.04,
                  "ci95_mean": [
                    0.962,
                    0.999
                  ],
                  "p2_5": 0.882,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.16,
                  "sd": 0.9,
                  "ci95_mean": [
                    2.74,
                    3.58
                  ],
                  "p2_5": 2.15,
                  "p97_5": 5.19
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    0.0,
                    0.0
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.0
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.855,
                  "sd": 0.076,
                  "ci95_mean": [
                    0.82,
                    0.891
                  ],
                  "p2_5": 0.765,
                  "p97_5": 1.024
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.993,
                  "sd": 0.033,
                  "ci95_mean": [
                    0.977,
                    1.008
                  ],
                  "p2_5": 0.922,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.34,
                  "sd": 0.79,
                  "ci95_mean": [
                    1.97,
                    2.71
                  ],
                  "p2_5": 1.21,
                  "p97_5": 3.61
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.0,
                  "sd": 0.0,
                  "ci95_mean": [
                    0.0,
                    0.0
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.0
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.009,
                  "sd": 0.08,
                  "ci95_mean": [
                    0.971,
                    1.046
                  ],
                  "p2_5": 0.869,
                  "p97_5": 1.138
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.943,
                  "sd": 0.081,
                  "ci95_mean": [
                    0.905,
                    0.981
                  ],
                  "p2_5": 0.783,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 7.82,
                  "sd": 1.86,
                  "ci95_mean": [
                    6.95,
                    8.69
                  ],
                  "p2_5": 4.91,
                  "p97_5": 11.01
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.21,
                  "sd": 0.24,
                  "ci95_mean": [
                    0.09,
                    0.32
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.72
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 0.929,
                  "sd": 0.102,
                  "ci95_mean": [
                    0.881,
                    0.977
                  ],
                  "p2_5": 0.721,
                  "p97_5": 1.072
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.981,
                  "sd": 0.042,
                  "ci95_mean": [
                    0.962,
                    1.001
                  ],
                  "p2_5": 0.876,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.46,
                  "sd": 1.6,
                  "ci95_mean": [
                    5.72,
                    7.21
                  ],
                  "p2_5": 3.96,
                  "p97_5": 9.68
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.07,
                  "sd": 0.15,
                  "ci95_mean": [
                    0.0,
                    0.14
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.36
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.085,
                  "sd": 0.126,
                  "ci95_mean": [
                    1.026,
                    1.144
                  ],
                  "p2_5": 0.87,
                  "p97_5": 1.307
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.848,
                  "sd": 0.131,
                  "ci95_mean": [
                    0.787,
                    0.909
                  ],
                  "p2_5": 0.621,
                  "p97_5": 1.0
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.64,
                  "sd": 2.32,
                  "ci95_mean": [
                    7.55,
                    9.72
                  ],
                  "p2_5": 4.93,
                  "p97_5": 12.02
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.09,
                  "sd": 0.26,
                  "ci95_mean": [
                    -0.03,
                    0.21
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.74
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.236,
                  "sd": 0.11,
                  "ci95_mean": [
                    1.185,
                    1.288
                  ],
                  "p2_5": 1.074,
                  "p97_5": 1.453
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.693,
                  "sd": 0.101,
                  "ci95_mean": [
                    0.646,
                    0.74
                  ],
                  "p2_5": 0.527,
                  "p97_5": 0.87
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 8.67,
                  "sd": 1.53,
                  "ci95_mean": [
                    7.95,
                    9.38
                  ],
                  "p2_5": 6.14,
                  "p97_5": 11.15
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.2,
                  "sd": 0.19,
                  "ci95_mean": [
                    0.11,
                    0.28
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.42
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 3.3,
                "sd": 1.96,
                "ci95_mean": [
                  2.39,
                  4.22
                ],
                "p2_5": 0.52,
                "p97_5": 7.18
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 4.12,
                "sd": 1.71,
                "ci95_mean": [
                  3.32,
                  4.92
                ],
                "p2_5": 1.6,
                "p97_5": 7.39
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 5.48,
                "sd": 2.41,
                "ci95_mean": [
                  4.35,
                  6.6
                ],
                "p2_5": 1.46,
                "p97_5": 9.02
              }
            }
          },
          "budget_10pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.036,
                  "sd": 0.089,
                  "ci95_mean": [
                    1.994,
                    2.077
                  ],
                  "p2_5": 1.906,
                  "p97_5": 2.217
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.327,
                  "sd": 0.018,
                  "ci95_mean": [
                    0.318,
                    0.335
                  ],
                  "p2_5": 0.291,
                  "p97_5": 0.356
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.08,
                  "sd": 1.47,
                  "ci95_mean": [
                    2.39,
                    3.76
                  ],
                  "p2_5": 0.56,
                  "p97_5": 5.49
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.27,
                  "sd": 0.28,
                  "ci95_mean": [
                    0.14,
                    0.4
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.991,
                  "sd": 0.103,
                  "ci95_mean": [
                    1.943,
                    2.039
                  ],
                  "p2_5": 1.829,
                  "p97_5": 2.196
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.337,
                  "sd": 0.023,
                  "ci95_mean": [
                    0.326,
                    0.347
                  ],
                  "p2_5": 0.295,
                  "p97_5": 0.376
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 2.54,
                  "sd": 1.11,
                  "ci95_mean": [
                    2.02,
                    3.06
                  ],
                  "p2_5": 0.74,
                  "p97_5": 4.2
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.27,
                  "sd": 0.3,
                  "ci95_mean": [
                    0.13,
                    0.41
                  ],
                  "p2_5": 0.0,
                  "p97_5": 0.91
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.91,
                  "sd": 0.117,
                  "ci95_mean": [
                    1.855,
                    1.964
                  ],
                  "p2_5": 1.71,
                  "p97_5": 2.091
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.357,
                  "sd": 0.03,
                  "ci95_mean": [
                    0.343,
                    0.371
                  ],
                  "p2_5": 0.314,
                  "p97_5": 0.413
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.93,
                  "sd": 1.63,
                  "ci95_mean": [
                    5.17,
                    6.69
                  ],
                  "p2_5": 3.27,
                  "p97_5": 8.75
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.82,
                  "sd": 0.46,
                  "ci95_mean": [
                    0.6,
                    1.03
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.65
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 1.874,
                  "sd": 0.181,
                  "ci95_mean": [
                    1.789,
                    1.959
                  ],
                  "p2_5": 1.51,
                  "p97_5": 2.083
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.371,
                  "sd": 0.057,
                  "ci95_mean": [
                    0.344,
                    0.398
                  ],
                  "p2_5": 0.316,
                  "p97_5": 0.495
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.68,
                  "sd": 1.69,
                  "ci95_mean": [
                    4.89,
                    6.47
                  ],
                  "p2_5": 3.04,
                  "p97_5": 8.93
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.63,
                  "sd": 0.38,
                  "ci95_mean": [
                    0.45,
                    0.8
                  ],
                  "p2_5": 0.13,
                  "p97_5": 1.39
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.109,
                  "sd": 0.187,
                  "ci95_mean": [
                    2.021,
                    2.196
                  ],
                  "p2_5": 1.752,
                  "p97_5": 2.437
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.315,
                  "sd": 0.039,
                  "ci95_mean": [
                    0.297,
                    0.333
                  ],
                  "p2_5": 0.258,
                  "p97_5": 0.4
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.59,
                  "sd": 1.75,
                  "ci95_mean": [
                    4.77,
                    6.41
                  ],
                  "p2_5": 2.37,
                  "p97_5": 8.35
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.79,
                  "sd": 0.59,
                  "ci95_mean": [
                    0.52,
                    1.07
                  ],
                  "p2_5": 0.02,
                  "p97_5": 1.76
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.292,
                  "sd": 0.123,
                  "ci95_mean": [
                    2.234,
                    2.349
                  ],
                  "p2_5": 2.11,
                  "p97_5": 2.491
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.28,
                  "sd": 0.019,
                  "ci95_mean": [
                    0.271,
                    0.289
                  ],
                  "p2_5": 0.251,
                  "p97_5": 0.311
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 6.02,
                  "sd": 1.37,
                  "ci95_mean": [
                    5.38,
                    6.67
                  ],
                  "p2_5": 3.63,
                  "p97_5": 8.6
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.92,
                  "sd": 0.45,
                  "ci95_mean": [
                    0.71,
                    1.13
                  ],
                  "p2_5": 0.36,
                  "p97_5": 1.75
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 2.6,
                "sd": 1.97,
                "ci95_mean": [
                  1.67,
                  3.52
                ],
                "p2_5": -0.3,
                "p97_5": 6.5
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 3.14,
                "sd": 1.74,
                "ci95_mean": [
                  2.32,
                  3.95
                ],
                "p2_5": 0.19,
                "p97_5": 6.82
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 2.51,
                "sd": 2.04,
                "ci95_mean": [
                  1.55,
                  3.46
                ],
                "p2_5": -0.54,
                "p97_5": 5.74
              }
            }
          },
          "budget_15pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.08,
                  "sd": 0.112,
                  "ci95_mean": [
                    3.028,
                    3.132
                  ],
                  "p2_5": 2.927,
                  "p97_5": 3.267
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.194,
                  "sd": 0.008,
                  "ci95_mean": [
                    0.19,
                    0.198
                  ],
                  "p2_5": 0.181,
                  "p97_5": 0.206
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.52,
                  "sd": 1.64,
                  "ci95_mean": [
                    2.76,
                    4.29
                  ],
                  "p2_5": 0.87,
                  "p97_5": 6.14
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.03,
                  "sd": 0.53,
                  "ci95_mean": [
                    0.78,
                    1.28
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.8
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.098,
                  "sd": 0.128,
                  "ci95_mean": [
                    3.037,
                    3.158
                  ],
                  "p2_5": 2.882,
                  "p97_5": 3.328
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.193,
                  "sd": 0.009,
                  "ci95_mean": [
                    0.188,
                    0.197
                  ],
                  "p2_5": 0.177,
                  "p97_5": 0.21
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 3.38,
                  "sd": 1.44,
                  "ci95_mean": [
                    2.71,
                    4.05
                  ],
                  "p2_5": 1.26,
                  "p97_5": 5.97
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 0.96,
                  "sd": 0.46,
                  "ci95_mean": [
                    0.74,
                    1.17
                  ],
                  "p2_5": 0.17,
                  "p97_5": 1.63
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.679,
                  "sd": 0.128,
                  "ci95_mean": [
                    2.619,
                    2.739
                  ],
                  "p2_5": 2.524,
                  "p97_5": 2.946
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.23,
                  "sd": 0.013,
                  "ci95_mean": [
                    0.224,
                    0.236
                  ],
                  "p2_5": 0.204,
                  "p97_5": 0.247
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.66,
                  "sd": 1.5,
                  "ci95_mean": [
                    3.96,
                    5.36
                  ],
                  "p2_5": 1.99,
                  "p97_5": 6.82
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.34,
                  "sd": 0.53,
                  "ci95_mean": [
                    1.09,
                    1.58
                  ],
                  "p2_5": 0.51,
                  "p97_5": 2.13
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 2.782,
                  "sd": 0.242,
                  "ci95_mean": [
                    2.668,
                    2.895
                  ],
                  "p2_5": 2.284,
                  "p97_5": 3.103
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.222,
                  "sd": 0.026,
                  "ci95_mean": [
                    0.209,
                    0.234
                  ],
                  "p2_5": 0.192,
                  "p97_5": 0.281
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.65,
                  "sd": 1.38,
                  "ci95_mean": [
                    4.0,
                    5.3
                  ],
                  "p2_5": 2.32,
                  "p97_5": 6.55
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.29,
                  "sd": 0.61,
                  "ci95_mean": [
                    1.01,
                    1.58
                  ],
                  "p2_5": 0.42,
                  "p97_5": 2.46
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.075,
                  "sd": 0.204,
                  "ci95_mean": [
                    2.979,
                    3.17
                  ],
                  "p2_5": 2.756,
                  "p97_5": 3.463
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.195,
                  "sd": 0.015,
                  "ci95_mean": [
                    0.188,
                    0.202
                  ],
                  "p2_5": 0.169,
                  "p97_5": 0.222
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.24,
                  "sd": 1.93,
                  "ci95_mean": [
                    3.34,
                    5.14
                  ],
                  "p2_5": 0.69,
                  "p97_5": 7.6
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.51,
                  "sd": 0.75,
                  "ci95_mean": [
                    1.16,
                    1.86
                  ],
                  "p2_5": 0.36,
                  "p97_5": 2.71
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.252,
                  "sd": 0.146,
                  "ci95_mean": [
                    3.183,
                    3.32
                  ],
                  "p2_5": 3.012,
                  "p97_5": 3.476
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.182,
                  "sd": 0.01,
                  "ci95_mean": [
                    0.178,
                    0.187
                  ],
                  "p2_5": 0.168,
                  "p97_5": 0.199
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.91,
                  "sd": 1.57,
                  "ci95_mean": [
                    4.17,
                    5.64
                  ],
                  "p2_5": 1.78,
                  "p97_5": 7.41
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.66,
                  "sd": 0.61,
                  "ci95_mean": [
                    1.37,
                    1.95
                  ],
                  "p2_5": 0.72,
                  "p97_5": 2.53
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": 1.13,
                "sd": 1.41,
                "ci95_mean": [
                  0.47,
                  1.79
                ],
                "p2_5": -0.5,
                "p97_5": 4.24
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": 1.27,
                "sd": 1.39,
                "ci95_mean": [
                  0.62,
                  1.92
                ],
                "p2_5": -0.47,
                "p97_5": 4.05
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 0.72,
                "sd": 1.78,
                "ci95_mean": [
                  -0.11,
                  1.55
                ],
                "p2_5": -1.8,
                "p97_5": 3.88
              }
            }
          },
          "budget_20pct": {
            "strategies": {
              "admin_rule_2var": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.01,
                  "sd": 0.148,
                  "ci95_mean": [
                    3.94,
                    4.079
                  ],
                  "p2_5": 3.752,
                  "p97_5": 4.271
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.143,
                  "sd": 0.006,
                  "ci95_mean": [
                    0.14,
                    0.146
                  ],
                  "p2_5": 0.133,
                  "p97_5": 0.154
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.98,
                  "sd": 1.87,
                  "ci95_mean": [
                    4.11,
                    5.85
                  ],
                  "p2_5": 2.16,
                  "p97_5": 8.3
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.61,
                  "sd": 0.55,
                  "ci95_mean": [
                    1.35,
                    1.87
                  ],
                  "p2_5": 0.72,
                  "p97_5": 2.36
                }
              },
              "ml_risk_score": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.056,
                  "sd": 0.17,
                  "ci95_mean": [
                    3.976,
                    4.136
                  ],
                  "p2_5": 3.75,
                  "p97_5": 4.359
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.141,
                  "sd": 0.007,
                  "ci95_mean": [
                    0.138,
                    0.144
                  ],
                  "p2_5": 0.13,
                  "p97_5": 0.154
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.83,
                  "sd": 1.73,
                  "ci95_mean": [
                    4.02,
                    5.64
                  ],
                  "p2_5": 2.49,
                  "p97_5": 7.96
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.52,
                  "sd": 0.53,
                  "ci95_mean": [
                    1.27,
                    1.76
                  ],
                  "p2_5": 0.53,
                  "p97_5": 2.35
                }
              },
              "t_learner_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.37,
                  "sd": 0.145,
                  "ci95_mean": [
                    3.302,
                    3.438
                  ],
                  "p2_5": 3.186,
                  "p97_5": 3.611
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.175,
                  "sd": 0.009,
                  "ci95_mean": [
                    0.171,
                    0.179
                  ],
                  "p2_5": 0.161,
                  "p97_5": 0.186
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.46,
                  "sd": 1.54,
                  "ci95_mean": [
                    3.73,
                    5.18
                  ],
                  "p2_5": 1.95,
                  "p97_5": 6.69
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.71,
                  "sd": 0.58,
                  "ci95_mean": [
                    1.44,
                    1.99
                  ],
                  "p2_5": 0.7,
                  "p97_5": 2.53
                }
              },
              "dr_aipw_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.599,
                  "sd": 0.293,
                  "ci95_mean": [
                    3.462,
                    3.736
                  ],
                  "p2_5": 3.025,
                  "p97_5": 4.074
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.163,
                  "sd": 0.016,
                  "ci95_mean": [
                    0.155,
                    0.171
                  ],
                  "p2_5": 0.14,
                  "p97_5": 0.198
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 4.75,
                  "sd": 1.53,
                  "ci95_mean": [
                    4.03,
                    5.47
                  ],
                  "p2_5": 2.14,
                  "p97_5": 7.27
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.71,
                  "sd": 0.68,
                  "ci95_mean": [
                    1.39,
                    2.03
                  ],
                  "p2_5": 0.7,
                  "p97_5": 3.07
                }
              },
              "pilot_regime_cate": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 3.931,
                  "sd": 0.204,
                  "ci95_mean": [
                    3.836,
                    4.026
                  ],
                  "p2_5": 3.62,
                  "p97_5": 4.367
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.146,
                  "sd": 0.008,
                  "ci95_mean": [
                    0.142,
                    0.15
                  ],
                  "p2_5": 0.129,
                  "p97_5": 0.16
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.12,
                  "sd": 1.85,
                  "ci95_mean": [
                    4.26,
                    5.99
                  ],
                  "p2_5": 1.95,
                  "p97_5": 8.68
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.77,
                  "sd": 0.73,
                  "ci95_mean": [
                    1.43,
                    2.11
                  ],
                  "p2_5": 0.53,
                  "p97_5": 2.88
                }
              },
              "oracle_features_paired_learner": {
                "utilization_ratio_u": {
                  "n": 20,
                  "mean": 4.106,
                  "sd": 0.146,
                  "ci95_mean": [
                    4.038,
                    4.174
                  ],
                  "p2_5": 3.809,
                  "p97_5": 4.343
                },
                "effective_efficacy_f": {
                  "n": 20,
                  "mean": 0.139,
                  "sd": 0.006,
                  "ci95_mean": [
                    0.136,
                    0.142
                  ],
                  "p2_5": 0.13,
                  "p97_5": 0.151
                },
                "prevented_per_1000": {
                  "n": 20,
                  "mean": 5.94,
                  "sd": 1.56,
                  "ci95_mean": [
                    5.21,
                    6.67
                  ],
                  "p2_5": 3.22,
                  "p97_5": 8.68
                },
                "harmed_per_1000": {
                  "n": 20,
                  "mean": 1.93,
                  "sd": 0.63,
                  "ci95_mean": [
                    1.63,
                    2.23
                  ],
                  "p2_5": 0.89,
                  "p97_5": 2.89
                }
              }
            },
            "paired_deltas": {
              "dr_minus_admin": {
                "n": 20,
                "mean": -0.23,
                "sd": 1.04,
                "ci95_mean": [
                  -0.71,
                  0.26
                ],
                "p2_5": -2.18,
                "p97_5": 1.27
              },
              "dr_minus_ml_risk": {
                "n": 20,
                "mean": -0.08,
                "sd": 1.1,
                "ci95_mean": [
                  -0.6,
                  0.43
                ],
                "p2_5": -1.99,
                "p97_5": 1.65
              },
              "pilot_minus_admin": {
                "n": 20,
                "mean": 0.14,
                "sd": 1.27,
                "ci95_mean": [
                  -0.45,
                  0.74
                ],
                "p2_5": -2.18,
                "p97_5": 2.19
              }
            }
          }
        }
      }
    },
    "survival_risk_groups": {
      "source_artifact": "outputs/S01_baseline_v51/metrics/survival_risk_group_curves.json",
      "schema_version": "1.0",
      "dgp_version": "5.1",
      "package_version": "5.16.0",
      "landmark_fachsem": 2,
      "semesters": [
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        11,
        12,
        13,
        14,
        15,
        16
      ],
      "n_train": 39250,
      "n_test": 6926,
      "groups": {
        "low_risk": {
          "label": "Niedriges Risiko (unteres Terzil)",
          "n_students": 2309,
          "observed_cum_dropout_pct": [
            0.69,
            1.91,
            2.56,
            3.77,
            4.07,
            4.07,
            4.07,
            4.07,
            4.07,
            4.07,
            4.07,
            4.07,
            4.07,
            4.07
          ],
          "observed_cum_graduation_pct": [
            0.0,
            0.0,
            0.0,
            0.43,
            72.89,
            94.41,
            95.63,
            95.93,
            95.93,
            95.93,
            95.93,
            95.93,
            95.93,
            95.93
          ],
          "naive_breslow_pct": [
            0.95,
            2.04,
            3.31,
            4.45,
            5.39,
            6.37,
            7.24,
            7.88,
            8.39,
            8.79,
            9.09,
            9.27,
            9.56,
            9.69
          ],
          "competing_risk_cif_pct": [
            0.95,
            2.04,
            3.31,
            4.45,
            5.09,
            5.36,
            5.44,
            5.46,
            5.46,
            5.46,
            5.46,
            5.46,
            5.46,
            5.46
          ],
          "overshoot_h16_naive_minus_obs_pp": 5.62,
          "error_h16_cif_minus_obs_pp": 1.39
        },
        "mid_risk": {
          "label": "Mittleres Risiko (mittleres Terzil)",
          "n_students": 2308,
          "observed_cum_dropout_pct": [
            1.47,
            4.03,
            5.5,
            7.11,
            8.32,
            8.8,
            8.93,
            9.01,
            9.06,
            9.06,
            9.06,
            9.06,
            9.06,
            9.06
          ],
          "observed_cum_graduation_pct": [
            0.0,
            0.0,
            0.0,
            0.26,
            53.12,
            75.48,
            84.49,
            89.43,
            90.25,
            90.77,
            90.86,
            90.94,
            90.94,
            90.94
          ],
          "naive_breslow_pct": [
            1.78,
            3.82,
            6.16,
            8.23,
            9.92,
            11.68,
            13.21,
            14.34,
            15.23,
            15.92,
            16.44,
            16.75,
            17.26,
            17.47
          ],
          "competing_risk_cif_pct": [
            1.78,
            3.82,
            6.16,
            8.23,
            9.61,
            10.53,
            10.97,
            11.13,
            11.18,
            11.19,
            11.2,
            11.2,
            11.2,
            11.2
          ],
          "overshoot_h16_naive_minus_obs_pp": 8.41,
          "error_h16_cif_minus_obs_pp": 2.14
        },
        "high_risk": {
          "label": "Hohes Risiko (oberes Terzil)",
          "n_students": 2309,
          "observed_cum_dropout_pct": [
            10.78,
            19.36,
            30.53,
            36.94,
            42.18,
            46.25,
            47.86,
            49.16,
            49.72,
            49.89,
            50.06,
            50.11,
            50.15,
            50.15
          ],
          "observed_cum_graduation_pct": [
            0.0,
            0.0,
            0.0,
            0.04,
            11.48,
            21.65,
            31.83,
            39.11,
            42.7,
            46.17,
            47.68,
            48.9,
            49.24,
            49.68
          ],
          "naive_breslow_pct": [
            8.7,
            17.3,
            25.71,
            32.11,
            36.75,
            41.14,
            44.64,
            47.04,
            48.84,
            50.18,
            51.17,
            51.74,
            52.67,
            53.05
          ],
          "competing_risk_cif_pct": [
            8.7,
            17.3,
            25.71,
            32.11,
            36.49,
            40.08,
            42.43,
            43.67,
            44.37,
            44.73,
            44.92,
            45.0,
            45.08,
            45.1
          ],
          "overshoot_h16_naive_minus_obs_pp": 2.9,
          "error_h16_cif_minus_obs_pp": -5.05
        },
        "all_test": {
          "label": "Gesamte Testkohorte (alle Aktiven T > 2)",
          "n_students": 6926,
          "observed_cum_dropout_pct": [
            4.32,
            8.43,
            12.86,
            15.94,
            18.19,
            19.71,
            20.29,
            20.75,
            20.95,
            21.01,
            21.07,
            21.08,
            21.09,
            21.09
          ],
          "observed_cum_graduation_pct": [
            0.0,
            0.0,
            0.0,
            0.25,
            45.83,
            63.85,
            70.65,
            74.82,
            76.29,
            77.62,
            78.15,
            78.59,
            78.7,
            78.85
          ],
          "naive_breslow_pct": [
            3.81,
            7.72,
            11.73,
            14.93,
            17.35,
            19.73,
            21.7,
            23.09,
            24.16,
            24.96,
            25.57,
            25.92,
            26.5,
            26.74
          ],
          "competing_risk_cif_pct": [
            3.81,
            7.72,
            11.73,
            14.93,
            17.06,
            18.66,
            19.62,
            20.09,
            20.34,
            20.46,
            20.53,
            20.55,
            20.58,
            20.59
          ],
          "overshoot_h16_naive_minus_obs_pp": 5.65,
          "error_h16_cif_minus_obs_pp": -0.5
        }
      }
    },
    "parallel_world_trajectories": {
      "source_artifact": "outputs/S01_baseline_v51/metrics/parallel_world_case_trajectories.json",
      "schema_version": "1.0",
      "dgp_version": "5.1",
      "package_version": "5.16.0",
      "source_world_pair": "S01_baseline_v51 (Welt A vs. Welt B, population_seed=99999, N=50.000)",
      "selection_note": "Deterministisch aus der realen DGP-V5.1-Referenzkohorte ausgewählte Einzelpersonen (identisches Prüfungsrauschen & Startprofil in Welt A und Welt B) zur Veranschaulichung der drei zentralen kontrafaktischen Wirktypen.",
      "cases": {
        "helped": {
          "archetype": "helped",
          "title": "Gerettet (Helped): Ohne Angebot Abbruch — mit Angebot Abschluss",
          "takeaway": "Identisches Startprofil und identisches Prüfungsrauschen: In Welt A stabilisiert rechtzeitige Unterstützung Noten und Fortschritt bis zum Abschluss; in Welt B kippt derselbe Verlauf in den Abbruch.",
          "studierenden_id": "STUD001474",
          "baseline_profile": {
            "studiengang": "BWL",
            "hzb_note": 2.0,
            "erwerbstaetigkeit_std": 17.0,
            "erstakademiker": false,
            "alter_immatrikulation": 19
          },
          "delta_duration_A_minus_B": 2,
          "world_B_no_support": {
            "outcome": "beobachteter_abbruch",
            "y_noncompletion_h16": 1,
            "duration_semesters": 5,
            "total_cp": 63,
            "total_support_uses": 0,
            "total_support_hours": 0.0,
            "total_modules_dropped": 4,
            "semesters": [
              {
                "fachsemester": 1,
                "cp_earned_sem": 12,
                "cp_cum": 12,
                "exams_n": 3,
                "fails_sem": 1,
                "gpa_sem": 3.67,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.338,
                "mean_overload_h": 70.0
              },
              {
                "fachsemester": 2,
                "cp_earned_sem": 6,
                "cp_cum": 18,
                "exams_n": 3,
                "fails_sem": 2,
                "gpa_sem": 4.43,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.288,
                "mean_overload_h": 70.0
              },
              {
                "fachsemester": 3,
                "cp_earned_sem": 9,
                "cp_cum": 27,
                "exams_n": 4,
                "fails_sem": 3,
                "gpa_sem": 4.58,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.188,
                "mean_overload_h": 250.0
              },
              {
                "fachsemester": 4,
                "cp_earned_sem": 18,
                "cp_cum": 45,
                "exams_n": 4,
                "fails_sem": 1,
                "gpa_sem": 3.25,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.05,
                "mean_overload_h": 160.0
              },
              {
                "fachsemester": 5,
                "cp_earned_sem": 18,
                "cp_cum": 63,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 2.37,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.05,
                "mean_overload_h": 0.0
              }
            ]
          },
          "world_A_voluntary_support": {
            "outcome": "abschluss",
            "y_noncompletion_h16": 0,
            "duration_semesters": 7,
            "total_cp": 120,
            "total_support_uses": 2,
            "total_support_hours": 0.0,
            "total_modules_dropped": 0,
            "semesters": [
              {
                "fachsemester": 1,
                "cp_earned_sem": 21,
                "cp_cum": 21,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 3.1,
                "support_types": [
                  "ueberfachlich"
                ],
                "support_hours": 0.0,
                "mean_motivation": 0.438,
                "mean_overload_h": 80.0
              },
              {
                "fachsemester": 2,
                "cp_earned_sem": 15,
                "cp_cum": 36,
                "exams_n": 3,
                "fails_sem": 1,
                "gpa_sem": 3.9,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.458,
                "mean_overload_h": 70.0
              },
              {
                "fachsemester": 3,
                "cp_earned_sem": 18,
                "cp_cum": 54,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 3.1,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.408,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 4,
                "cp_earned_sem": 24,
                "cp_cum": 78,
                "exams_n": 4,
                "fails_sem": 0,
                "gpa_sem": 2.33,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.428,
                "mean_overload_h": 160.0
              },
              {
                "fachsemester": 5,
                "cp_earned_sem": 18,
                "cp_cum": 96,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 1.9,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.448,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 6,
                "cp_earned_sem": 12,
                "cp_cum": 108,
                "exams_n": 1,
                "fails_sem": 0,
                "gpa_sem": 3.7,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.468,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 7,
                "cp_earned_sem": 12,
                "cp_cum": 120,
                "exams_n": 1,
                "fails_sem": 0,
                "gpa_sem": 1.0,
                "support_types": [
                  "fachlich"
                ],
                "support_hours": 0.0,
                "mean_motivation": 0.488,
                "mean_overload_h": 0.0
              }
            ]
          }
        },
        "hurt": {
          "archetype": "hurt",
          "title": "Geschädigt (Hurt): Nebenwirkung durch knappe Studierendenzeit",
          "takeaway": "Die 48 Geschädigten in S01 entstehen nicht durch schlechten Inhalt, sondern durch feste Wochenstunden: Zusätzlicher Support-Zeitaufwand löst bei knappem Zeitpuffer Modulabwürfe aus.",
          "studierenden_id": "STUD036243",
          "baseline_profile": {
            "studiengang": "BWL",
            "hzb_note": 1.4,
            "erwerbstaetigkeit_std": 19.0,
            "erstakademiker": true,
            "alter_immatrikulation": 19
          },
          "delta_duration_A_minus_B": 1,
          "world_B_no_support": {
            "outcome": "abschluss",
            "y_noncompletion_h16": 0,
            "duration_semesters": 7,
            "total_cp": 120,
            "total_support_uses": 0,
            "total_support_hours": 0.0,
            "total_modules_dropped": 1,
            "semesters": [
              {
                "fachsemester": 1,
                "cp_earned_sem": 21,
                "cp_cum": 21,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 1.57,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.569,
                "mean_overload_h": 110.0
              },
              {
                "fachsemester": 2,
                "cp_earned_sem": 12,
                "cp_cum": 33,
                "exams_n": 2,
                "fails_sem": 0,
                "gpa_sem": 1.35,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.589,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 3,
                "cp_earned_sem": 18,
                "cp_cum": 51,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 1.2,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.609,
                "mean_overload_h": 20.0
              },
              {
                "fachsemester": 4,
                "cp_earned_sem": 27,
                "cp_cum": 78,
                "exams_n": 4,
                "fails_sem": 0,
                "gpa_sem": 2.17,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.629,
                "mean_overload_h": 290.0
              },
              {
                "fachsemester": 5,
                "cp_earned_sem": 18,
                "cp_cum": 96,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 1.0,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.649,
                "mean_overload_h": 20.0
              },
              {
                "fachsemester": 6,
                "cp_earned_sem": 12,
                "cp_cum": 108,
                "exams_n": 1,
                "fails_sem": 0,
                "gpa_sem": 1.0,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.669,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 7,
                "cp_earned_sem": 12,
                "cp_cum": 120,
                "exams_n": 1,
                "fails_sem": 0,
                "gpa_sem": 1.0,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.689,
                "mean_overload_h": 0.0
              }
            ]
          },
          "world_A_voluntary_support": {
            "outcome": "beobachteter_abbruch",
            "y_noncompletion_h16": 1,
            "duration_semesters": 8,
            "total_cp": 108,
            "total_support_uses": 3,
            "total_support_hours": 0.0,
            "total_modules_dropped": 5,
            "semesters": [
              {
                "fachsemester": 1,
                "cp_earned_sem": 21,
                "cp_cum": 21,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 1.57,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.569,
                "mean_overload_h": 110.0
              },
              {
                "fachsemester": 2,
                "cp_earned_sem": 12,
                "cp_cum": 33,
                "exams_n": 2,
                "fails_sem": 0,
                "gpa_sem": 1.35,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.589,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 3,
                "cp_earned_sem": 18,
                "cp_cum": 51,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 1.2,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.609,
                "mean_overload_h": 20.0
              },
              {
                "fachsemester": 4,
                "cp_earned_sem": 12,
                "cp_cum": 63,
                "exams_n": 2,
                "fails_sem": 0,
                "gpa_sem": 1.5,
                "support_types": [
                  "psychosozial",
                  "ueberfachlich"
                ],
                "support_hours": 0.0,
                "mean_motivation": 0.804,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 5,
                "cp_earned_sem": 18,
                "cp_cum": 81,
                "exams_n": 3,
                "fails_sem": 0,
                "gpa_sem": 1.0,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.824,
                "mean_overload_h": 20.0
              },
              {
                "fachsemester": 6,
                "cp_earned_sem": 12,
                "cp_cum": 93,
                "exams_n": 1,
                "fails_sem": 0,
                "gpa_sem": 1.0,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.844,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 7,
                "cp_earned_sem": 0,
                "cp_cum": 93,
                "exams_n": 0,
                "fails_sem": 0,
                "gpa_sem": null,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": null,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 8,
                "cp_earned_sem": 15,
                "cp_cum": 108,
                "exams_n": 2,
                "fails_sem": 0,
                "gpa_sem": 1.0,
                "support_types": [
                  "psychosozial"
                ],
                "support_hours": 0.0,
                "mean_motivation": 0.939,
                "mean_overload_h": 0.0
              }
            ]
          }
        },
        "doomed": {
          "archetype": "doomed",
          "title": "Verlängertes Scheitern (Doomed): Konkretes Verweildauer-Paradoxon",
          "takeaway": "In beiden Welten kein Abschluss — aber das Angebot hält diese Person in Welt A zwei Semester länger im Studium. Auf Gruppenebene wirkt die mittlere Abbruchdauer dennoch kürzer, weil späte Rettungen den Nenner verlassen.",
          "studierenden_id": "STUD006064",
          "baseline_profile": {
            "studiengang": "Psychologie",
            "hzb_note": 3.1,
            "erwerbstaetigkeit_std": 19.0,
            "erstakademiker": false,
            "alter_immatrikulation": 19
          },
          "delta_duration_A_minus_B": 2,
          "world_B_no_support": {
            "outcome": "beobachteter_abbruch",
            "y_noncompletion_h16": 1,
            "duration_semesters": 4,
            "total_cp": 27,
            "total_support_uses": 0,
            "total_support_hours": 0.0,
            "total_modules_dropped": 5,
            "semesters": [
              {
                "fachsemester": 1,
                "cp_earned_sem": 6,
                "cp_cum": 6,
                "exams_n": 2,
                "fails_sem": 1,
                "gpa_sem": 4.15,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.364,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 2,
                "cp_earned_sem": 9,
                "cp_cum": 15,
                "exams_n": 2,
                "fails_sem": 1,
                "gpa_sem": 4.5,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.314,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 3,
                "cp_earned_sem": 12,
                "cp_cum": 27,
                "exams_n": 3,
                "fails_sem": 1,
                "gpa_sem": 3.67,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.264,
                "mean_overload_h": 20.0
              },
              {
                "fachsemester": 4,
                "cp_earned_sem": 0,
                "cp_cum": 27,
                "exams_n": 4,
                "fails_sem": 4,
                "gpa_sem": 5.0,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.22,
                "mean_overload_h": 290.0
              }
            ]
          },
          "world_A_voluntary_support": {
            "outcome": "beobachteter_abbruch",
            "y_noncompletion_h16": 1,
            "duration_semesters": 6,
            "total_cp": 33,
            "total_support_uses": 3,
            "total_support_hours": 0.0,
            "total_modules_dropped": 6,
            "semesters": [
              {
                "fachsemester": 1,
                "cp_earned_sem": 6,
                "cp_cum": 6,
                "exams_n": 2,
                "fails_sem": 1,
                "gpa_sem": 4.15,
                "support_types": [
                  "ueberfachlich"
                ],
                "support_hours": 0.0,
                "mean_motivation": 0.464,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 2,
                "cp_earned_sem": 9,
                "cp_cum": 15,
                "exams_n": 2,
                "fails_sem": 1,
                "gpa_sem": 4.35,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.414,
                "mean_overload_h": 0.0
              },
              {
                "fachsemester": 3,
                "cp_earned_sem": 12,
                "cp_cum": 27,
                "exams_n": 3,
                "fails_sem": 1,
                "gpa_sem": 3.43,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.364,
                "mean_overload_h": 20.0
              },
              {
                "fachsemester": 4,
                "cp_earned_sem": 6,
                "cp_cum": 33,
                "exams_n": 4,
                "fails_sem": 3,
                "gpa_sem": 4.5,
                "support_types": [
                  "fachlich"
                ],
                "support_hours": 0.0,
                "mean_motivation": 0.323,
                "mean_overload_h": 320.0
              },
              {
                "fachsemester": 5,
                "cp_earned_sem": 0,
                "cp_cum": 33,
                "exams_n": 5,
                "fails_sem": 5,
                "gpa_sem": 5.0,
                "support_types": [
                  "ueberfachlich"
                ],
                "support_hours": 0.0,
                "mean_motivation": 0.273,
                "mean_overload_h": 570.0
              },
              {
                "fachsemester": 6,
                "cp_earned_sem": 0,
                "cp_cum": 33,
                "exams_n": 6,
                "fails_sem": 6,
                "gpa_sem": 5.0,
                "support_types": [],
                "support_hours": 0.0,
                "mean_motivation": 0.05,
                "mean_overload_h": 740.0
              }
            ]
          }
        }
      }
    },
    "off_policy_evaluation_r20": {
      "source_artifact": "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json",
      "schema_version": "1.0",
      "dgp_version": "5.1",
      "package_version": "5.16.0",
      "endpoint": "y_noncompletion_h16",
      "n_seeds": 20,
      "n_students_per_seed": 20000,
      "base_seed": 94000,
      "eval_split_share": 0.4,
      "mean_n_eval_eligible": 7390.7,
      "regimes_description": {
        "observational_world_A_ope": "Beobachtungs-OPE aus konfundierter Welt A (1-Sem.-Teilnahme A_s3, geschätzte Propensity e_hat)",
        "pilot_50_50_ope": "Randomisierter 50/50-Mehrsemester-Evaluationspilot (Z ~ Bernoulli(0.5), bekannte Propensity 0.5, 1 beobachteter Ausgang pro Person)"
      },
      "budgets": {
        "budget_10pct": {
          "policies": {
            "admin_rule_2var": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 11.28,
                "sd": 1.05,
                "ci95_mean": [
                  10.79,
                  11.77
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 5.26,
                  "bias": -6.02,
                  "bias_ci95": [
                    -7.4,
                    -4.64
                  ],
                  "rmse": 6.67,
                  "mean_se": 7.44,
                  "emp_sd": 3.2,
                  "coverage_95_pct": 100.0
                },
                "snips": {
                  "mean_est": 5.74,
                  "bias": -5.54,
                  "bias_ci95": [
                    -6.36,
                    -4.71
                  ],
                  "rmse": 5.8,
                  "mean_se": 2.9,
                  "emp_sd": 2.0,
                  "coverage_95_pct": 60.0
                },
                "dm": {
                  "mean_est": 6.06,
                  "bias": -5.22,
                  "bias_ci95": [
                    -6.07,
                    -4.36
                  ],
                  "rmse": 5.51,
                  "mean_se": 0.58,
                  "emp_sd": 1.74,
                  "coverage_95_pct": 0.0
                },
                "dr_ope": {
                  "mean_est": 5.74,
                  "bias": -5.53,
                  "bias_ci95": [
                    -6.56,
                    -4.51
                  ],
                  "rmse": 5.93,
                  "mean_se": 2.86,
                  "emp_sd": 2.32,
                  "coverage_95_pct": 65.0
                },
                "dr_variance_reduction_vs_ipw_pct": 85.2
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 10.28,
                  "bias": -1.0,
                  "bias_ci95": [
                    -3.53,
                    1.53
                  ],
                  "rmse": 5.37,
                  "mean_se": 6.93,
                  "emp_sd": 5.65,
                  "coverage_95_pct": 100.0
                },
                "snips": {
                  "mean_est": 11.74,
                  "bias": 0.46,
                  "bias_ci95": [
                    -0.43,
                    1.35
                  ],
                  "rmse": 1.91,
                  "mean_se": 2.28,
                  "emp_sd": 2.38,
                  "coverage_95_pct": 95.0
                },
                "dm": {
                  "mean_est": 11.51,
                  "bias": 0.23,
                  "bias_ci95": [
                    -0.46,
                    0.93
                  ],
                  "rmse": 1.47,
                  "mean_se": 0.66,
                  "emp_sd": 1.62,
                  "coverage_95_pct": 75.0
                },
                "dr_ope": {
                  "mean_est": 11.75,
                  "bias": 0.47,
                  "bias_ci95": [
                    -0.26,
                    1.2
                  ],
                  "rmse": 1.59,
                  "mean_se": 2.22,
                  "emp_sd": 1.89,
                  "coverage_95_pct": 100.0
                },
                "dr_variance_reduction_vs_ipw_pct": 89.7
              }
            },
            "ml_risk_score": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 10.21,
                "sd": 1.01,
                "ci95_mean": [
                  9.73,
                  10.68
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 5.06,
                  "bias": -5.15,
                  "bias_ci95": [
                    -6.87,
                    -3.42
                  ],
                  "rmse": 6.28,
                  "mean_se": 7.61,
                  "emp_sd": 3.85,
                  "coverage_95_pct": 100.0
                },
                "snips": {
                  "mean_est": 5.4,
                  "bias": -4.81,
                  "bias_ci95": [
                    -5.97,
                    -3.64
                  ],
                  "rmse": 5.38,
                  "mean_se": 2.8,
                  "emp_sd": 2.61,
                  "coverage_95_pct": 60.0
                },
                "dm": {
                  "mean_est": 5.58,
                  "bias": -4.63,
                  "bias_ci95": [
                    -5.51,
                    -3.75
                  ],
                  "rmse": 4.98,
                  "mean_se": 0.57,
                  "emp_sd": 1.89,
                  "coverage_95_pct": 0.0
                },
                "dr_ope": {
                  "mean_est": 5.27,
                  "bias": -4.94,
                  "bias_ci95": [
                    -6.17,
                    -3.71
                  ],
                  "rmse": 5.57,
                  "mean_se": 2.85,
                  "emp_sd": 2.61,
                  "coverage_95_pct": 65.0
                },
                "dr_variance_reduction_vs_ipw_pct": 86.0
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 8.36,
                  "bias": -1.85,
                  "bias_ci95": [
                    -4.86,
                    1.16
                  ],
                  "rmse": 6.54,
                  "mean_se": 7.01,
                  "emp_sd": 6.77,
                  "coverage_95_pct": 95.0
                },
                "snips": {
                  "mean_est": 10.17,
                  "bias": -0.04,
                  "bias_ci95": [
                    -0.91,
                    0.83
                  ],
                  "rmse": 1.81,
                  "mean_se": 2.08,
                  "emp_sd": 2.31,
                  "coverage_95_pct": 100.0
                },
                "dm": {
                  "mean_est": 10.34,
                  "bias": 0.13,
                  "bias_ci95": [
                    -0.38,
                    0.65
                  ],
                  "rmse": 1.08,
                  "mean_se": 0.59,
                  "emp_sd": 1.4,
                  "coverage_95_pct": 75.0
                },
                "dr_ope": {
                  "mean_est": 10.12,
                  "bias": -0.09,
                  "bias_ci95": [
                    -0.99,
                    0.81
                  ],
                  "rmse": 1.87,
                  "mean_se": 2.08,
                  "emp_sd": 2.39,
                  "coverage_95_pct": 100.0
                },
                "dr_variance_reduction_vs_ipw_pct": 91.2
              }
            },
            "t_learner_cate": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 13.32,
                "sd": 1.85,
                "ci95_mean": [
                  12.46,
                  14.18
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 3.53,
                  "bias": -9.79,
                  "bias_ci95": [
                    -12.47,
                    -7.12
                  ],
                  "rmse": 11.26,
                  "mean_se": 5.87,
                  "emp_sd": 5.26,
                  "coverage_95_pct": 65.0
                },
                "snips": {
                  "mean_est": 5.1,
                  "bias": -8.22,
                  "bias_ci95": [
                    -9.95,
                    -6.48
                  ],
                  "rmse": 8.98,
                  "mean_se": 4.28,
                  "emp_sd": 3.44,
                  "coverage_95_pct": 45.0
                },
                "dm": {
                  "mean_est": 6.56,
                  "bias": -6.76,
                  "bias_ci95": [
                    -8.24,
                    -5.29
                  ],
                  "rmse": 7.43,
                  "mean_se": 0.71,
                  "emp_sd": 2.34,
                  "coverage_95_pct": 0.0
                },
                "dr_ope": {
                  "mean_est": 4.98,
                  "bias": -8.34,
                  "bias_ci95": [
                    -10.29,
                    -6.4
                  ],
                  "rmse": 9.27,
                  "mean_se": 4.13,
                  "emp_sd": 4.09,
                  "coverage_95_pct": 50.0
                },
                "dr_variance_reduction_vs_ipw_pct": 50.5
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 12.49,
                  "bias": -0.83,
                  "bias_ci95": [
                    -3.19,
                    1.53
                  ],
                  "rmse": 4.99,
                  "mean_se": 5.36,
                  "emp_sd": 4.64,
                  "coverage_95_pct": 95.0
                },
                "snips": {
                  "mean_est": 13.0,
                  "bias": -0.32,
                  "bias_ci95": [
                    -1.77,
                    1.13
                  ],
                  "rmse": 3.04,
                  "mean_se": 3.62,
                  "emp_sd": 3.55,
                  "coverage_95_pct": 100.0
                },
                "dm": {
                  "mean_est": 13.34,
                  "bias": 0.02,
                  "bias_ci95": [
                    -0.87,
                    0.91
                  ],
                  "rmse": 1.85,
                  "mean_se": 0.82,
                  "emp_sd": 2.52,
                  "coverage_95_pct": 50.0
                },
                "dr_ope": {
                  "mean_est": 12.72,
                  "bias": -0.6,
                  "bias_ci95": [
                    -2.12,
                    0.92
                  ],
                  "rmse": 3.22,
                  "mean_se": 3.25,
                  "emp_sd": 3.83,
                  "coverage_95_pct": 95.0
                },
                "dr_variance_reduction_vs_ipw_pct": 63.2
              }
            },
            "dr_aipw_cate": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 12.98,
                "sd": 2.62,
                "ci95_mean": [
                  11.75,
                  14.21
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 4.66,
                  "bias": -8.32,
                  "bias_ci95": [
                    -11.29,
                    -5.36
                  ],
                  "rmse": 10.36,
                  "mean_se": 5.94,
                  "emp_sd": 6.0,
                  "coverage_95_pct": 70.0
                },
                "snips": {
                  "mean_est": 6.65,
                  "bias": -6.34,
                  "bias_ci95": [
                    -8.46,
                    -4.21
                  ],
                  "rmse": 7.73,
                  "mean_se": 4.29,
                  "emp_sd": 3.85,
                  "coverage_95_pct": 75.0
                },
                "dm": {
                  "mean_est": 6.68,
                  "bias": -6.3,
                  "bias_ci95": [
                    -7.88,
                    -4.72
                  ],
                  "rmse": 7.11,
                  "mean_se": 0.68,
                  "emp_sd": 2.34,
                  "coverage_95_pct": 5.0
                },
                "dr_ope": {
                  "mean_est": 5.65,
                  "bias": -7.33,
                  "bias_ci95": [
                    -9.46,
                    -5.2
                  ],
                  "rmse": 8.56,
                  "mean_se": 4.01,
                  "emp_sd": 4.17,
                  "coverage_95_pct": 35.0
                },
                "dr_variance_reduction_vs_ipw_pct": 54.4
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 10.76,
                  "bias": -2.23,
                  "bias_ci95": [
                    -4.59,
                    0.14
                  ],
                  "rmse": 5.41,
                  "mean_se": 5.36,
                  "emp_sd": 4.1,
                  "coverage_95_pct": 95.0
                },
                "snips": {
                  "mean_est": 12.57,
                  "bias": -0.42,
                  "bias_ci95": [
                    -1.76,
                    0.93
                  ],
                  "rmse": 2.84,
                  "mean_se": 3.59,
                  "emp_sd": 3.03,
                  "coverage_95_pct": 100.0
                },
                "dm": {
                  "mean_est": 12.62,
                  "bias": -0.36,
                  "bias_ci95": [
                    -1.34,
                    0.61
                  ],
                  "rmse": 2.06,
                  "mean_se": 0.79,
                  "emp_sd": 2.83,
                  "coverage_95_pct": 40.0
                },
                "dr_ope": {
                  "mean_est": 12.57,
                  "bias": -0.41,
                  "bias_ci95": [
                    -1.59,
                    0.77
                  ],
                  "rmse": 2.49,
                  "mean_se": 3.11,
                  "emp_sd": 2.49,
                  "coverage_95_pct": 100.0
                },
                "dr_variance_reduction_vs_ipw_pct": 66.3
              }
            },
            "pilot_regime_cate": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 17.41,
                "sd": 1.78,
                "ci95_mean": [
                  16.58,
                  18.25
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 4.76,
                  "bias": -12.65,
                  "bias_ci95": [
                    -15.3,
                    -10.0
                  ],
                  "rmse": 13.8,
                  "mean_se": 5.99,
                  "emp_sd": 5.09,
                  "coverage_95_pct": 50.0
                },
                "snips": {
                  "mean_est": 6.89,
                  "bias": -10.52,
                  "bias_ci95": [
                    -12.3,
                    -8.74
                  ],
                  "rmse": 11.15,
                  "mean_se": 4.02,
                  "emp_sd": 3.53,
                  "coverage_95_pct": 25.0
                },
                "dm": {
                  "mean_est": 8.12,
                  "bias": -9.29,
                  "bias_ci95": [
                    -10.83,
                    -7.76
                  ],
                  "rmse": 9.83,
                  "mean_se": 0.73,
                  "emp_sd": 2.55,
                  "coverage_95_pct": 0.0
                },
                "dr_ope": {
                  "mean_est": 7.26,
                  "bias": -10.15,
                  "bias_ci95": [
                    -11.91,
                    -8.39
                  ],
                  "rmse": 10.79,
                  "mean_se": 3.96,
                  "emp_sd": 3.35,
                  "coverage_95_pct": 20.0
                },
                "dr_variance_reduction_vs_ipw_pct": 56.3
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 16.72,
                  "bias": -0.69,
                  "bias_ci95": [
                    -2.28,
                    0.9
                  ],
                  "rmse": 3.38,
                  "mean_se": 5.71,
                  "emp_sd": 3.41,
                  "coverage_95_pct": 100.0
                },
                "snips": {
                  "mean_est": 16.5,
                  "bias": -0.91,
                  "bias_ci95": [
                    -2.08,
                    0.26
                  ],
                  "rmse": 2.6,
                  "mean_se": 3.53,
                  "emp_sd": 2.58,
                  "coverage_95_pct": 100.0
                },
                "dm": {
                  "mean_est": 16.6,
                  "bias": -0.81,
                  "bias_ci95": [
                    -1.85,
                    0.23
                  ],
                  "rmse": 2.31,
                  "mean_se": 0.87,
                  "emp_sd": 1.91,
                  "coverage_95_pct": 55.0
                },
                "dr_ope": {
                  "mean_est": 16.8,
                  "bias": -0.61,
                  "bias_ci95": [
                    -1.89,
                    0.68
                  ],
                  "rmse": 2.74,
                  "mean_se": 3.31,
                  "emp_sd": 2.79,
                  "coverage_95_pct": 100.0
                },
                "dr_variance_reduction_vs_ipw_pct": 66.4
              }
            }
          },
          "paired_dr_minus_admin": {
            "true_delta": {
              "n": 20,
              "mean": 1.7,
              "sd": 2.69,
              "ci95_mean": [
                0.45,
                2.96
              ]
            },
            "observational_world_A_ope": {
              "ipw": {
                "mean_est_delta": -0.6,
                "bias": -2.3,
                "rmse": 7.16,
                "coverage_95_pct": 100.0,
                "sign_agreement_pct": 50.0
              },
              "snips": {
                "mean_est_delta": 0.91,
                "bias": -0.8,
                "rmse": 4.88,
                "coverage_95_pct": 95.0,
                "sign_agreement_pct": 50.0
              },
              "dm": {
                "mean_est_delta": 0.62,
                "bias": -1.08,
                "rmse": 3.38,
                "coverage_95_pct": 35.0,
                "sign_agreement_pct": 50.0
              },
              "dr_ope": {
                "mean_est_delta": -0.09,
                "bias": -1.79,
                "rmse": 5.33,
                "coverage_95_pct": 95.0,
                "sign_agreement_pct": 55.0
              }
            },
            "pilot_50_50_ope": {
              "ipw": {
                "mean_est_delta": 0.48,
                "bias": -1.23,
                "rmse": 6.82,
                "coverage_95_pct": 95.0,
                "sign_agreement_pct": 55.0
              },
              "snips": {
                "mean_est_delta": 0.83,
                "bias": -0.88,
                "rmse": 3.96,
                "coverage_95_pct": 90.0,
                "sign_agreement_pct": 80.0
              },
              "dm": {
                "mean_est_delta": 1.11,
                "bias": -0.6,
                "rmse": 2.21,
                "coverage_95_pct": 60.0,
                "sign_agreement_pct": 65.0
              },
              "dr_ope": {
                "mean_est_delta": 0.82,
                "bias": -0.88,
                "rmse": 3.2,
                "coverage_95_pct": 95.0,
                "sign_agreement_pct": 65.0
              }
            }
          },
          "ranking": {
            "observational_world_A_ope": {
              "ipw": {
                "mean_spearman_rho": 0.055,
                "top1_winner_accuracy_pct": 25.0
              },
              "snips": {
                "mean_spearman_rho": 0.19,
                "top1_winner_accuracy_pct": 25.0
              },
              "dm": {
                "mean_spearman_rho": 0.36,
                "top1_winner_accuracy_pct": 45.0
              },
              "dr_ope": {
                "mean_spearman_rho": 0.23,
                "top1_winner_accuracy_pct": 45.0
              }
            },
            "pilot_50_50_ope": {
              "ipw": {
                "mean_spearman_rho": 0.555,
                "top1_winner_accuracy_pct": 55.0
              },
              "snips": {
                "mean_spearman_rho": 0.61,
                "top1_winner_accuracy_pct": 65.0
              },
              "dm": {
                "mean_spearman_rho": 0.87,
                "top1_winner_accuracy_pct": 100.0
              },
              "dr_ope": {
                "mean_spearman_rho": 0.655,
                "top1_winner_accuracy_pct": 85.0
              }
            }
          }
        },
        "budget_20pct": {
          "policies": {
            "admin_rule_2var": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 28.57,
                "sd": 1.79,
                "ci95_mean": [
                  27.74,
                  29.41
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 12.73,
                  "bias": -15.85,
                  "bias_ci95": [
                    -18.18,
                    -13.52
                  ],
                  "rmse": 16.58,
                  "mean_se": 9.29,
                  "emp_sd": 4.74,
                  "coverage_95_pct": 70.0
                },
                "snips": {
                  "mean_est": 15.32,
                  "bias": -13.26,
                  "bias_ci95": [
                    -14.87,
                    -11.64
                  ],
                  "rmse": 13.67,
                  "mean_se": 5.34,
                  "emp_sd": 2.85,
                  "coverage_95_pct": 20.0
                },
                "dm": {
                  "mean_est": 15.1,
                  "bias": -13.47,
                  "bias_ci95": [
                    -15.36,
                    -11.58
                  ],
                  "rmse": 14.04,
                  "mean_se": 0.93,
                  "emp_sd": 3.38,
                  "coverage_95_pct": 0.0
                },
                "dr_ope": {
                  "mean_est": 14.46,
                  "bias": -14.11,
                  "bias_ci95": [
                    -15.92,
                    -12.31
                  ],
                  "rmse": 14.6,
                  "mean_se": 4.84,
                  "emp_sd": 3.02,
                  "coverage_95_pct": 20.0
                },
                "dr_variance_reduction_vs_ipw_pct": 72.9
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 24.46,
                  "bias": -4.12,
                  "bias_ci95": [
                    -7.39,
                    -0.84
                  ],
                  "rmse": 7.96,
                  "mean_se": 8.85,
                  "emp_sd": 7.25,
                  "coverage_95_pct": 100.0
                },
                "snips": {
                  "mean_est": 27.39,
                  "bias": -1.19,
                  "bias_ci95": [
                    -2.79,
                    0.41
                  ],
                  "rmse": 3.54,
                  "mean_se": 4.58,
                  "emp_sd": 3.72,
                  "coverage_95_pct": 100.0
                },
                "dm": {
                  "mean_est": 27.7,
                  "bias": -0.87,
                  "bias_ci95": [
                    -2.33,
                    0.59
                  ],
                  "rmse": 3.17,
                  "mean_se": 1.06,
                  "emp_sd": 3.14,
                  "coverage_95_pct": 50.0
                },
                "dr_ope": {
                  "mean_est": 27.49,
                  "bias": -1.08,
                  "bias_ci95": [
                    -2.59,
                    0.42
                  ],
                  "rmse": 3.31,
                  "mean_se": 4.07,
                  "emp_sd": 3.31,
                  "coverage_95_pct": 100.0
                },
                "dr_variance_reduction_vs_ipw_pct": 78.9
              }
            },
            "ml_risk_score": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 27.07,
                "sd": 2.02,
                "ci95_mean": [
                  26.12,
                  28.01
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 8.91,
                  "bias": -18.16,
                  "bias_ci95": [
                    -20.99,
                    -15.33
                  ],
                  "rmse": 19.09,
                  "mean_se": 9.85,
                  "emp_sd": 5.92,
                  "coverage_95_pct": 60.0
                },
                "snips": {
                  "mean_est": 11.74,
                  "bias": -15.33,
                  "bias_ci95": [
                    -17.67,
                    -12.98
                  ],
                  "rmse": 16.08,
                  "mean_se": 5.41,
                  "emp_sd": 4.8,
                  "coverage_95_pct": 15.0
                },
                "dm": {
                  "mean_est": 12.77,
                  "bias": -14.3,
                  "bias_ci95": [
                    -16.27,
                    -12.33
                  ],
                  "rmse": 14.88,
                  "mean_se": 0.95,
                  "emp_sd": 3.66,
                  "coverage_95_pct": 0.0
                },
                "dr_ope": {
                  "mean_est": 11.49,
                  "bias": -15.58,
                  "bias_ci95": [
                    -17.88,
                    -13.27
                  ],
                  "rmse": 16.3,
                  "mean_se": 5.3,
                  "emp_sd": 4.49,
                  "coverage_95_pct": 10.0
                },
                "dr_variance_reduction_vs_ipw_pct": 71.0
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 23.95,
                  "bias": -3.12,
                  "bias_ci95": [
                    -7.28,
                    1.05
                  ],
                  "rmse": 9.22,
                  "mean_se": 9.03,
                  "emp_sd": 9.28,
                  "coverage_95_pct": 95.0
                },
                "snips": {
                  "mean_est": 25.98,
                  "bias": -1.08,
                  "bias_ci95": [
                    -2.78,
                    0.62
                  ],
                  "rmse": 3.7,
                  "mean_se": 4.42,
                  "emp_sd": 3.95,
                  "coverage_95_pct": 95.0
                },
                "dm": {
                  "mean_est": 26.36,
                  "bias": -0.71,
                  "bias_ci95": [
                    -1.97,
                    0.55
                  ],
                  "rmse": 2.72,
                  "mean_se": 1.07,
                  "emp_sd": 2.94,
                  "coverage_95_pct": 50.0
                },
                "dr_ope": {
                  "mean_est": 26.53,
                  "bias": -0.54,
                  "bias_ci95": [
                    -2.22,
                    1.14
                  ],
                  "rmse": 3.54,
                  "mean_se": 4.1,
                  "emp_sd": 3.82,
                  "coverage_95_pct": 95.0
                },
                "dr_variance_reduction_vs_ipw_pct": 79.4
              }
            },
            "t_learner_cate": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 20.97,
                "sd": 2.04,
                "ci95_mean": [
                  20.02,
                  21.93
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 6.25,
                  "bias": -14.73,
                  "bias_ci95": [
                    -17.77,
                    -11.69
                  ],
                  "rmse": 16.03,
                  "mean_se": 7.77,
                  "emp_sd": 6.04,
                  "coverage_95_pct": 50.0
                },
                "snips": {
                  "mean_est": 8.84,
                  "bias": -12.13,
                  "bias_ci95": [
                    -15.03,
                    -9.24
                  ],
                  "rmse": 13.55,
                  "mean_se": 6.06,
                  "emp_sd": 5.74,
                  "coverage_95_pct": 60.0
                },
                "dm": {
                  "mean_est": 10.57,
                  "bias": -10.41,
                  "bias_ci95": [
                    -12.47,
                    -8.35
                  ],
                  "rmse": 11.26,
                  "mean_se": 0.89,
                  "emp_sd": 3.86,
                  "coverage_95_pct": 0.0
                },
                "dr_ope": {
                  "mean_est": 8.73,
                  "bias": -12.24,
                  "bias_ci95": [
                    -15.01,
                    -9.47
                  ],
                  "rmse": 13.53,
                  "mean_se": 5.6,
                  "emp_sd": 5.5,
                  "coverage_95_pct": 35.0
                },
                "dr_variance_reduction_vs_ipw_pct": 48.1
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 18.68,
                  "bias": -2.29,
                  "bias_ci95": [
                    -4.89,
                    0.31
                  ],
                  "rmse": 5.87,
                  "mean_se": 6.98,
                  "emp_sd": 4.96,
                  "coverage_95_pct": 100.0
                },
                "snips": {
                  "mean_est": 20.07,
                  "bias": -0.9,
                  "bias_ci95": [
                    -2.57,
                    0.77
                  ],
                  "rmse": 3.6,
                  "mean_se": 5.14,
                  "emp_sd": 3.85,
                  "coverage_95_pct": 100.0
                },
                "dm": {
                  "mean_est": 20.81,
                  "bias": -0.16,
                  "bias_ci95": [
                    -1.47,
                    1.14
                  ],
                  "rmse": 2.73,
                  "mean_se": 1.01,
                  "emp_sd": 3.12,
                  "coverage_95_pct": 60.0
                },
                "dr_ope": {
                  "mean_est": 20.34,
                  "bias": -0.63,
                  "bias_ci95": [
                    -2.41,
                    1.14
                  ],
                  "rmse": 3.75,
                  "mean_se": 4.35,
                  "emp_sd": 4.04,
                  "coverage_95_pct": 100.0
                },
                "dr_variance_reduction_vs_ipw_pct": 61.2
              }
            },
            "dr_aipw_cate": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 22.5,
                "sd": 3.39,
                "ci95_mean": [
                  20.92,
                  24.09
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 8.1,
                  "bias": -14.41,
                  "bias_ci95": [
                    -17.67,
                    -11.15
                  ],
                  "rmse": 15.93,
                  "mean_se": 8.21,
                  "emp_sd": 6.91,
                  "coverage_95_pct": 50.0
                },
                "snips": {
                  "mean_est": 12.59,
                  "bias": -9.91,
                  "bias_ci95": [
                    -12.15,
                    -7.67
                  ],
                  "rmse": 10.96,
                  "mean_se": 6.06,
                  "emp_sd": 4.96,
                  "coverage_95_pct": 70.0
                },
                "dm": {
                  "mean_est": 11.59,
                  "bias": -10.91,
                  "bias_ci95": [
                    -12.97,
                    -8.86
                  ],
                  "rmse": 11.72,
                  "mean_se": 0.89,
                  "emp_sd": 4.18,
                  "coverage_95_pct": 0.0
                },
                "dr_ope": {
                  "mean_est": 9.71,
                  "bias": -12.8,
                  "bias_ci95": [
                    -15.0,
                    -10.59
                  ],
                  "rmse": 13.59,
                  "mean_se": 5.42,
                  "emp_sd": 5.32,
                  "coverage_95_pct": 35.0
                },
                "dr_variance_reduction_vs_ipw_pct": 56.4
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 19.0,
                  "bias": -3.5,
                  "bias_ci95": [
                    -7.18,
                    0.18
                  ],
                  "rmse": 8.42,
                  "mean_se": 7.45,
                  "emp_sd": 8.01,
                  "coverage_95_pct": 90.0
                },
                "snips": {
                  "mean_est": 21.68,
                  "bias": -0.82,
                  "bias_ci95": [
                    -2.77,
                    1.13
                  ],
                  "rmse": 4.14,
                  "mean_se": 5.13,
                  "emp_sd": 5.04,
                  "coverage_95_pct": 100.0
                },
                "dm": {
                  "mean_est": 22.31,
                  "bias": -0.2,
                  "bias_ci95": [
                    -1.58,
                    1.18
                  ],
                  "rmse": 2.88,
                  "mean_se": 1.01,
                  "emp_sd": 4.09,
                  "coverage_95_pct": 45.0
                },
                "dr_ope": {
                  "mean_est": 22.08,
                  "bias": -0.42,
                  "bias_ci95": [
                    -1.84,
                    0.99
                  ],
                  "rmse": 2.98,
                  "mean_se": 4.25,
                  "emp_sd": 3.98,
                  "coverage_95_pct": 100.0
                },
                "dr_variance_reduction_vs_ipw_pct": 67.5
              }
            },
            "pilot_regime_cate": {
              "true_prevented_per_1000": {
                "n": 20,
                "mean": 29.15,
                "sd": 1.96,
                "ci95_mean": [
                  28.24,
                  30.07
                ]
              },
              "observational_world_A_ope": {
                "ipw": {
                  "mean_est": 8.78,
                  "bias": -20.38,
                  "bias_ci95": [
                    -23.99,
                    -16.77
                  ],
                  "rmse": 21.72,
                  "mean_se": 8.51,
                  "emp_sd": 7.04,
                  "coverage_95_pct": 40.0
                },
                "snips": {
                  "mean_est": 13.2,
                  "bias": -15.95,
                  "bias_ci95": [
                    -18.41,
                    -13.5
                  ],
                  "rmse": 16.75,
                  "mean_se": 5.79,
                  "emp_sd": 4.16,
                  "coverage_95_pct": 20.0
                },
                "dm": {
                  "mean_est": 14.28,
                  "bias": -14.88,
                  "bias_ci95": [
                    -16.92,
                    -12.83
                  ],
                  "rmse": 15.47,
                  "mean_se": 0.95,
                  "emp_sd": 3.83,
                  "coverage_95_pct": 0.0
                },
                "dr_ope": {
                  "mean_est": 13.02,
                  "bias": -16.13,
                  "bias_ci95": [
                    -18.67,
                    -13.59
                  ],
                  "rmse": 16.98,
                  "mean_se": 5.42,
                  "emp_sd": 4.45,
                  "coverage_95_pct": 15.0
                },
                "dr_variance_reduction_vs_ipw_pct": 59.4
              },
              "pilot_50_50_ope": {
                "ipw": {
                  "mean_est": 26.27,
                  "bias": -2.88,
                  "bias_ci95": [
                    -5.86,
                    0.11
                  ],
                  "rmse": 6.85,
                  "mean_se": 7.95,
                  "emp_sd": 5.86,
                  "coverage_95_pct": 100.0
                },
                "snips": {
                  "mean_est": 28.34,
                  "bias": -0.81,
                  "bias_ci95": [
                    -2.7,
                    1.08
                  ],
                  "rmse": 4.02,
                  "mean_se": 5.06,
                  "emp_sd": 3.88,
                  "coverage_95_pct": 100.0
                },
                "dm": {
                  "mean_est": 28.19,
                  "bias": -0.96,
                  "bias_ci95": [
                    -2.45,
                    0.52
                  ],
                  "rmse": 3.24,
                  "mean_se": 1.1,
                  "emp_sd": 2.41,
                  "coverage_95_pct": 45.0
                },
                "dr_ope": {
                  "mean_est": 28.65,
                  "bias": -0.5,
                  "bias_ci95": [
                    -2.41,
                    1.4
                  ],
                  "rmse": 4.0,
                  "mean_se": 4.45,
                  "emp_sd": 3.58,
                  "coverage_95_pct": 100.0
                },
                "dr_variance_reduction_vs_ipw_pct": 68.7
              }
            }
          },
          "paired_dr_minus_admin": {
            "true_delta": {
              "n": 20,
              "mean": -6.07,
              "sd": 3.19,
              "ci95_mean": [
                -7.56,
                -4.58
              ]
            },
            "observational_world_A_ope": {
              "ipw": {
                "mean_est_delta": -4.63,
                "bias": 1.44,
                "rmse": 6.88,
                "coverage_95_pct": 100.0,
                "sign_agreement_pct": 65.0
              },
              "snips": {
                "mean_est_delta": -2.73,
                "bias": 3.34,
                "rmse": 5.86,
                "coverage_95_pct": 100.0,
                "sign_agreement_pct": 75.0
              },
              "dm": {
                "mean_est_delta": -3.51,
                "bias": 2.56,
                "rmse": 3.34,
                "coverage_95_pct": 25.0,
                "sign_agreement_pct": 95.0
              },
              "dr_ope": {
                "mean_est_delta": -4.75,
                "bias": 1.32,
                "rmse": 4.71,
                "coverage_95_pct": 95.0,
                "sign_agreement_pct": 90.0
              }
            },
            "pilot_50_50_ope": {
              "ipw": {
                "mean_est_delta": -5.45,
                "bias": 0.62,
                "rmse": 6.38,
                "coverage_95_pct": 95.0,
                "sign_agreement_pct": 80.0
              },
              "snips": {
                "mean_est_delta": -5.7,
                "bias": 0.37,
                "rmse": 5.32,
                "coverage_95_pct": 90.0,
                "sign_agreement_pct": 80.0
              },
              "dm": {
                "mean_est_delta": -5.4,
                "bias": 0.67,
                "rmse": 2.47,
                "coverage_95_pct": 55.0,
                "sign_agreement_pct": 95.0
              },
              "dr_ope": {
                "mean_est_delta": -5.41,
                "bias": 0.66,
                "rmse": 3.17,
                "coverage_95_pct": 100.0,
                "sign_agreement_pct": 95.0
              }
            }
          },
          "ranking": {
            "observational_world_A_ope": {
              "ipw": {
                "mean_spearman_rho": 0.32,
                "top1_winner_accuracy_pct": 45.0
              },
              "snips": {
                "mean_spearman_rho": 0.29,
                "top1_winner_accuracy_pct": 15.0
              },
              "dm": {
                "mean_spearman_rho": 0.655,
                "top1_winner_accuracy_pct": 40.0
              },
              "dr_ope": {
                "mean_spearman_rho": 0.435,
                "top1_winner_accuracy_pct": 15.0
              }
            },
            "pilot_50_50_ope": {
              "ipw": {
                "mean_spearman_rho": 0.595,
                "top1_winner_accuracy_pct": 55.0
              },
              "snips": {
                "mean_spearman_rho": 0.68,
                "top1_winner_accuracy_pct": 45.0
              },
              "dm": {
                "mean_spearman_rho": 0.89,
                "top1_winner_accuracy_pct": 75.0
              },
              "dr_ope": {
                "mean_spearman_rho": 0.825,
                "top1_winner_accuracy_pct": 75.0
              }
            }
          }
        }
      },
      "elapsed_seconds": 435.15
    },
    "oulad_sequence_anchor": {
      "source_artifact": "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json",
      "schema_version": "1.0",
      "package_version": "5.16.0",
      "dataset": {
        "name": "Open University Learning Analytics Dataset (OULAD)",
        "citation": "Kuzilek, Hlosta & Zdrahal (2017), Scientific Data 4:170171",
        "license": "CC BY 4.0",
        "cv_scheme": "5-Fold StratifiedGroupKFold (gruppiert nach id_student, Landmark Tag <= 60)",
        "epistemic_scope": "Ankert ausschließlich Prognose-, Sequenz- und Kalibrierungsfragen (Q1) auf realen Längsschnittdaten; enthält keine Förderangebote oder Potential Outcomes.",
        "total_raw_enrollments": 32593,
        "landmark_active_enrollments": 26361,
        "unique_students_landmark": 23985,
        "landmark_day": 60,
        "raw_four_state_distribution": {
          "Pass": 12361,
          "Withdrawn": 10156,
          "Fail": 7052,
          "Distinction": 3024
        },
        "landmark_four_state_distribution": {
          "Pass": 12361,
          "Fail": 7044,
          "Withdrawn": 3932,
          "Distinction": 3024
        },
        "noncompletion_rate_pct": 41.64,
        "withdrawn_rate_pct": 14.92,
        "studentInfo_sha256": "815fbc3e2de29f79900bc63f0345a35db62c9146afaa1d86e7107b8b3beffc60"
      },
      "scopes": {
        "full_with_scores": {
          "admin_rule_2var": {
            "roc_auc": 0.7821,
            "pr_auc_noncompletion": 0.7475,
            "pr_auc_completion": 0.8073,
            "prevalence_pi0": 0.4164,
            "brier_score": 0.1864,
            "brier_skill_score": 0.2328,
            "ece_10bin": 0.054,
            "top10pct_precision_pct": 92.22,
            "elapsed_s": 0.08
          },
          "logistic_regression": {
            "roc_auc": 0.8284,
            "pr_auc_noncompletion": 0.8046,
            "pr_auc_completion": 0.8505,
            "prevalence_pi0": 0.4164,
            "brier_score": 0.1618,
            "brier_skill_score": 0.3342,
            "ece_10bin": 0.006,
            "top10pct_precision_pct": 96.81,
            "elapsed_s": 0.71
          },
          "hist_gbdt": {
            "roc_auc": 0.8402,
            "pr_auc_noncompletion": 0.8187,
            "pr_auc_completion": 0.8588,
            "prevalence_pi0": 0.4164,
            "brier_score": 0.1557,
            "brier_skill_score": 0.3592,
            "ece_10bin": 0.0062,
            "top10pct_precision_pct": 97.34,
            "elapsed_s": 5.4
          },
          "xgboost": {
            "roc_auc": 0.8424,
            "pr_auc_noncompletion": 0.8214,
            "pr_auc_completion": 0.8625,
            "prevalence_pi0": 0.4164,
            "brier_score": 0.1547,
            "brier_skill_score": 0.3634,
            "ece_10bin": 0.0072,
            "top10pct_precision_pct": 97.84,
            "elapsed_s": 4.43
          },
          "pytorch_weekly_gru": {
            "roc_auc": 0.8393,
            "pr_auc_noncompletion": 0.8181,
            "pr_auc_completion": 0.859,
            "prevalence_pi0": 0.4164,
            "brier_score": 0.1563,
            "brier_skill_score": 0.3569,
            "ece_10bin": 0.0073,
            "top10pct_precision_pct": 97.57,
            "elapsed_s": 118.36
          },
          "delta_gru_minus_xgb_roc_auc": -0.0031,
          "delta_gru_minus_xgb_bss": -0.0065
        },
        "gradeblind_activity_only": {
          "logistic_regression": {
            "roc_auc": 0.7993,
            "pr_auc_noncompletion": 0.7766,
            "pr_auc_completion": 0.8238,
            "prevalence_pi0": 0.4164,
            "brier_score": 0.1739,
            "brier_skill_score": 0.2844,
            "ece_10bin": 0.0052,
            "top10pct_precision_pct": 96.21,
            "elapsed_s": 0.59
          },
          "hist_gbdt": {
            "roc_auc": 0.81,
            "pr_auc_noncompletion": 0.788,
            "pr_auc_completion": 0.8317,
            "prevalence_pi0": 0.4164,
            "brier_score": 0.1694,
            "brier_skill_score": 0.303,
            "ece_10bin": 0.0058,
            "top10pct_precision_pct": 96.89,
            "elapsed_s": 2.89
          },
          "xgboost": {
            "roc_auc": 0.8117,
            "pr_auc_noncompletion": 0.7892,
            "pr_auc_completion": 0.8342,
            "prevalence_pi0": 0.4164,
            "brier_score": 0.1688,
            "brier_skill_score": 0.3055,
            "ece_10bin": 0.0048,
            "top10pct_precision_pct": 96.85,
            "elapsed_s": 3.54
          },
          "pytorch_weekly_gru": {
            "roc_auc": 0.8047,
            "pr_auc_noncompletion": 0.7822,
            "pr_auc_completion": 0.8282,
            "prevalence_pi0": 0.4164,
            "brier_score": 0.1717,
            "brier_skill_score": 0.2936,
            "ece_10bin": 0.0066,
            "top10pct_precision_pct": 96.81,
            "elapsed_s": 89.32
          },
          "delta_gru_minus_xgb_roc_auc": -0.007,
          "delta_gru_minus_xgb_bss": -0.0119
        }
      },
      "elapsed_seconds": 248.36
    }
  }
};
