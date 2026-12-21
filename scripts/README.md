# Ausführungs- und Verifikationsskripte (`scripts/`)

Dieses Verzeichnis bündelt die aktiven reproduzierbaren Benchmark-, Analyse- und Build-Skripte auf **`DGP V5.1` (`DeepSupport v5.15.0`)**, benannt nach ihrem fachlichen Zweck:

| Skript | Zweck & Ziel-Artefakte |
| :--- | :--- |
| `bench_knapsack_cost_stress.py` | Modell-vs.-Algorithmus-Zerlegung & Kosten-Fehlschätzungs-Stresstest (`AP 19.4` / `AP 20.1` / `AP 21.1`): Vergleicht `greedy_by_score`, `greedy_by_benefit_per_hour` und bewiesen optimalen `0/1-Knapsack` (`scipy.optimize.milp` / HiGHS, `mip_rel_gap=0.0`, `optimality_status`- & Strict-Vertrag ohne stille Reparatur) über `R = 20` Seeds (`outputs/knapsack_and_cost_stress_v51/`). |
| `build_results_registry.py` | **Zentrales Ergebnisregister (`AP 21.4`):** Erzeugt `docs/site/results_registry.json` als einzige maschinell geprüfte Datenquelle (`resolve_json_keypath`) für die neuen SVGs (`AP 21.5`) und den geführten Ergebnisexplorer (`AP 21.7`). |
| `build_static_site.py` | **Geführter 3-Ansichten-Ergebnisexplorer (`AP 21.7`):** Kompiliert `docs/site/index.html` ausschließlich aus `docs/site/results_registry.json` (Risiko & Kalibrierung · Wirkung & 2×2-Matrix/skalengetrennte Leiter · Vergabe mit Mittelwert-KI vs. Kohorten-Quantilen). |
| `bench_capacity_crowding_lxc.py` | **Kapazitäts-Crowding-Stresstest (`AP 21.9`):** Prüft über `R = 20` Seeds per Opt-in-Schalter `crowding_efficacy_factor`, ob die Rangfolge der Vergabestrategien bei gruppengrößenabhängiger Wirkungsabschwächung stabil bleibt (`outputs/capacity_crowding_v51/`, Starter: `scripts/run_lxc_v515_capacity_crowding.sh`). |
| `bench_uci_real_data_anchor.py` | **Realdaten-Anker (`AP 20.14`):** Prognose-, Kalibrierungs- (`BSS`) und 2-Variablen-Regel-Benchmark auf dem öffentlichen UCI-Hochschuldatensatz (*Realinho et al., 2022*, CC BY 4.0, `N = 4.424`) am Sem.-2-Landmark (`outputs/uci_real_data_anchor/`, `docs/assets/uci_vs_simulator_calibration_v51.svg`). |
| `bench_evalues_psychosozial.py` | **Sensitivitätsanalyse (`AP 20.11`):** Berechnet E-Values (VanderWeele & Ding, 2017) für `psychosozial` (`S01` & `S00`) und vergleicht sie direkt mit der wahren eingebauten Confounding-Stärke von `soziale_integration` (`outputs/evalues_psychosozial_v51/`). |
| `bench_fairness_allocation.py` | **Allokations-Fairness-Audit (`AP 20.12`):** Subgruppen-Auswertung (`erstakademiker`, `migrationshintergrund`) aller Vergabestrategien über `R = 20` Seeds (`outputs/fairness_allocation_v51/`). |
| `bench_parametric_gformula.py` | **Parametrische 16-Semester-g-Formula (`AP 20.13`):** Diskrete Pooled-Hazard- & Zustands-g-Formula für das freiwillige 16-Semester-Regime, direkt am exakt gleichen Estimand gegen `Welt A` vs. `Welt B` validiert (`outputs/parametric_gformula_v51/`). |
| `bench_exante_k_and_hour_budget.py` | `K`-Konvergenzstudie (`K ∈ {12, 20, 50, 100}` + geglätteter Ex-ante-GBDT, `outputs/S01_baseline_v51/metrics/exante_k_convergence_audit.json`), `R = 50` Ressourcen-Nachaggregation und `R = 20` prospektive Stundenbudget-Studie (`outputs/hour_budget_multiseed_v51/`). |
| `python -m deepsupport.evaluation.student_time_scarcity_benchmark` | Studierendenzeit als knappe Ressource (`AP 17`): Kontrafaktische Modulabwurf-Anatomie (`5` Welten), 3-Stufen-Vorhersagbarkeit (`realistic`/`standard`/`oracle`) und `R = 20` proaktive Empfehlungs-Policies (`outputs/student_time_scarcity_v51/`). |
| `bench_decision_map_2d.py` | 2D-Entscheidungskarte (`16` Zellen: `4` Prüfungsrausch- × `4` Kanal-Mix-Stufen, je `R = 10` Seeds, `outputs/decision_map_2var_vs_uplift_v51/`). |
| `bench_fair_xgb_vs_gru.py` | Fairer, leckagefreier 36-Config-Val-Tuning-Benchmark für `Exam-Panel XGBoost` vs. `PyTorch Exam-GRU` (`50k` & `R = 20`, `outputs/fair_xgb_vs_gru_v51/`). |
| `analyze_exante_vs_expost_cases.py` | Einzelpersonen-Fallbeispiele (`STUD002180` & `STUD049921`) zur Erklärung der Ex-ante-vs.-Ex-post-Lücke (`outputs/S01_baseline_v51/metrics/exante_vs_expost_case_example.json`). |
| `bench_rule_stresstest_and_clean_verify.py` | Clean-Code-Verifikation (`--require_clean_code`) und vorregistrierter 7-Regime-Stresstest der 2-Variablen-Regel (`outputs/stress_test_2var_rule_v51/`). |
| `bench_stage2_exam_gru_r20.py` | Lokaler `R = 20`-Multi-Seed-Nachlauf für `Exam-Panel XGBoost` vs. `PyTorch Exam-GRU` (`outputs/overnight_v51_extensions/stage2_multiseed_dl_v57/`). |
| `audit_learning_curves.py` | Learning-Curve- & Rezept-Audit (`outputs/learning_curves_v51/`, `docs/assets/learning_curves_gallery_v51.svg`). |
| `suite_local_overnight_v51.py` | Lokale Über-Nacht-Suite: 43 Einzelmodelle auf `DGP V5.1`, `SplitMix64`-Audit, `S00` Neural-DML-Test und `R = 50` Policy-Budgetkurve. |
| `suite_local_mc_grid_v51.py` | Lokale Monte-Carlo- und Sensitivitätsgitter-Suite (`S01–S16 × 10 Welten`, `R = 50` ADEMP, IV, Stage 2/3). |

## Archivierte Zwischen- und Plattform-Runner (`scripts/archive/`)

Historische Konsolidierungs- und Versions-Starter (`run_lxc_v5*_overnight.sh`, `run_local_v51_overnight.ps1`, `run_v55_ap10_verify.py`, `run_v56_ap11_benchmarks_and_verify.py`, `run_final_v52_completion.py`, `run_v53_review2_fixes.py`, `run_v54_ap9_review3.py` u. a.) liegen zur lückenlosen Nachvollziehbarkeit unter `scripts/archive/`.
