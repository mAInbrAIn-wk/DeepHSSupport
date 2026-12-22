# Test-Suite-Übersicht (`tests/`)

Alle Tests sind nach **Fachbereich und Vertrag** benannt. Mit einer schlanken Kerninstallation (`pip install -e ".[dev]"`) laufen alle Simulator-, Kausal-, Allokations-, Register- und Audit-Vertragstests ohne PyTorch/TensorFlow durch; die beiden Deep-Learning-Suiten (`test_survival_losses.py` und die DL-Teile von `test_causal_estimators.py`) schalten sich mit `pip install -e ".[dl,dev]"` automatisch hinzu.

| Testdatei | Fachlicher Gegenstand |
| :--- | :--- |
| [`test_golden_reproducibility.py`](test_golden_reproducibility.py) | Kanonische Golden-Regression für `DGP V5.1` (`FROZEN_CONFIG_SHA256`, deterministische Parallelwelten) |
| [`test_simulation_v5.py`](test_simulation_v5.py) | Kernmechanik des Simulators (`engine.py`), Prüfungsrauschen, Zeitbudget & Modulabwurf |
| [`test_v51_dgp_and_leakage_contracts.py`](test_v51_dgp_and_leakage_contracts.py) | `SplitMix64`-CRN-Synchronisation, `Welt I`-Volumenkalibrierung & strikte Leckagefreiheit |
| [`test_config_keys_and_seed_contracts.py`](test_config_keys_and_seed_contracts.py) | Harter Konfigurations-Schlüsselvertrag (`validate_sim_config_keys`), Notengrenze `4,0`, Seed-Kollisionsschutz |
| [`test_branch_cache_and_lottery_contracts.py`](test_branch_cache_and_lottery_contracts.py) | Kryptografische Branch-Cache-Validierung (`Welt B_t2`) & exakte hypergeometrische Lotterie |
| [`test_data_splits_and_scaling.py`](test_data_splits_and_scaling.py) | Leckagefreie Train/Val/Test-Splits & Feature-Skalierung |
| [`test_metrics_logger.py`](test_metrics_logger.py) | Einheitliche OOP-Evaluatoren (`SurvivalEvaluator`, `RegressionEvaluator`, `MulticlassEvaluator`, `CausalEvaluator`, `DualHeadEvaluator`) |
| [`test_learning_curves_diagnostics.py`](test_learning_curves_diagnostics.py) | Trainings-/Validierungskurven-Diagnostik & Untertrainings-Erkennung |
| [`test_survival_losses.py`](test_survival_losses.py) | Cox-/DeepSurv-Verlustfunktionen & Competing-Risk-Kalibrierung (`Aalen-Johansen CIF`) |
| [`test_causal_estimators.py`](test_causal_estimators.py) | Beobachtungs-Kausalschätzer (`Extended Cox`, `MSM/IPTW`, `Robinson-DML`, `G-Computation`) |
| [`test_iv_encouragement.py`](test_iv_encouragement.py) | Encouragement-IV-Pipeline (`Wald`, `2SLS`, `2SRI`) auf `psychosozial` |
| [`test_iv_exclusion_and_exante_contracts.py`](test_iv_exclusion_and_exante_contracts.py) | 4-Welten-Ausschlussrestriktions-Zerlegung, `not_identified`-Status & Ex-ante-Replikatvertrag |
| [`test_iv_and_provenance_contracts.py`](test_iv_and_provenance_contracts.py) | Harte IV-Endpunktprüfung, Anderson-Rubin-KI, GFM-Tabellen-Audit & Clean-Code-Manifeste |
| [`test_comparison_contracts.py`](test_comparison_contracts.py) | Estimand-Steckbriefe, Ceteris-Paribus-Vergleiche & Referenzabstand vs. Bias |
| [`test_hour_budget_and_endpoint_contracts.py`](test_hour_budget_and_endpoint_contracts.py) | Prospektive Stundenbudget-Allokation, Drei-Zustands-Endpunkte & Richtungs-Gate |
| [`test_allocation_masks_and_alignment_contracts.py`](test_allocation_masks_and_alignment_contracts.py) | Strenge Masken-/Typ-Validierung, ID-/Kovariaten-Ausrichtung & Endpunkt-Zählidentitäten |
| [`test_exante_convergence_and_multiseed_contracts.py`](test_exante_convergence_and_multiseed_contracts.py) | `K`-Konvergenz der Ex-ante-Referenz, einheitliche `R = 50`-Policy-Basis & `NaN`/`inf`-Guards |
| [`test_knapsack_terminology_and_extensions_contracts.py`](test_knapsack_terminology_and_extensions_contracts.py) | `0/1-Knapsack`-Optimalitätsvertrag, Greenland-&-Robins-Terminologie, UCI/E-Values/Fairness/g-Formula |
| [`test_student_time_scarcity_contracts.py`](test_student_time_scarcity_contracts.py) | Zeitbudget-/Modulabwurf-Telemetrie, 3-Stufen-Sichtbarkeit (DSGVO) & Nudge-CRN-Vertrag |
| [`test_registry_explorer_and_crowding_contracts.py`](test_registry_explorer_and_crowding_contracts.py) | Knapsack-Strict-Modus (`280/280`), Ergebnisregister (`results_registry.json`), SVGs, Explorer & Kapazitäts-Crowding |
| [`test_off_policy_evaluation_and_trajectories.py`](test_off_policy_evaluation_and_trajectories.py) | Exaktes Stundenbudget, `_keyed_uniform`-CRC32-Kollisionsfreiheit, `SeedSequence`, Dark-Mode-SVGs, `results_registry.js`, 4-Ansichten-Explorer, Off-Policy Evaluation & OULAD-Anker |
| [`test_provenance_and_prose_audit.py`](test_provenance_and_prose_audit.py) | Zahlen-Provenienz-Auditor (`@prov`, Ganzzahlen) & Prosa-Auditor (`ENDPOINT_TERM_MISMATCH`, `CLAIM_WITHOUT_INTERVAL`) |
