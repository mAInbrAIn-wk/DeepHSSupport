# Ergebnis-Artefakte (`outputs/`)

Dieses Verzeichnis enthält die aktuellen, reproduzierbaren JSON-Metriken und Lauf-Manifeste des aktiven **DGP V5.1** (ab `v5.14.0`) sowie den Realdaten-Anker. Historische Vorversionen (`DGP V4.1`, `DGP V5.0` und frühe LXC-/Zwischenläufe) liegen getrennt unter [`_archive/`](_archive/).

## Aktive Ergebnisordner (`DGP V5.1` & Realdaten-Anker)

| Ordner | Inhalt & Zweck |
| :--- | :--- |
| `S01_baseline_v51/` | Primärer 10-Welten-Referenzlauf (`N = 50.000`, `Seed = 99999`), alle 43 Einzelmodelle, `DeepSurv` Competing-Risk `CIF`, `Ex-ante`-vs.-`Ex-post`-Fallbeispiele, `K`-Konvergenz-Audit, 7-Stufen-Selektionsbias-Leiter, Mechanismus-Experiment `M0–M2` |
| `multiseed_v51/` | `R = 50` unabhängige ADEMP-Populationen à `N = 20.000` (Kausalschätzer-Streuung, `Welt I`, Verweildauer-Paradoxon) |
| `iv_encouragement_v51/` | Encouragement-Design / Instrumentvariablen-Benchmark (`Z -> A -> Y` auf `SUP10`, `N = 50.000` + `R = 100` Seeds inkl. Anderson-Rubin-KI & Verletzungs-Stresstests) |
| `overnight_v51_extensions/` | Stage-2-Multi-Seed-DL & Policy (`R = 20`), Stage-3-Falsifikationswelten (`S00_placebo_null`, `S17_harmful_overload`) & Policy-Stresstests (`P1–P4`) |
| `overnight_v57_local/` | `R = 50` Policy-Budgetkurve (`policy_multiseed_R50_v51/`), `SplitMix64`-vs.-`CRC32`-Audit & `S00` Neural-DML-Test |
| `contrast_scenarios_v51/` | 5 parametrische Kontrastszenarien (`S07`, `S08`, `S11`, `S02`, `S03`) |
| `ablation_twin_v51/` | Strict-Twin-Ablation (`R0–R13`) und Keras-vs.-PyTorch-Zwillingsvergleich |
| `learning_curves_v51/` | Learning-Curve-Audit (`PyTorch Exam-GRU` vs. `XGBoost`) |
| `fair_xgb_vs_gru_v51/` | Fairer 36-Config-Val-Tuning-Vergleich (`Exam-Panel XGBoost` vs. `Exam-GRU`, `50k` & `R = 20`) |
| `stress_test_2var_rule_v51/` | Vorregistrierter 7-Regime-Stresstest der 2-Variablen-Regel |
| `decision_map_2var_vs_uplift_v51/` | 16-Zellen-Entscheidungskarte (`4` Prüfungsrausch- × `4` Kanal-Mix-Stufen, je `R = 10` Seeds) |
| `hour_budget_multiseed_v51/` | Prospektive Stundenbudget-Allokation (`R = 20` Seeds, `10 %` & `20 %` Stundenäquivalent) |
| `knapsack_and_cost_stress_v51/` | Modell-vs.-Algorithmus-Zerlegung (`Greedy` vs. bewiesen optimaler `0/1-Knapsack`) & 4 Kostenschätz-Stresstests (`R = 20`) |
| `student_time_scarcity_v51/` | Studierendenzeit als knappe Ressource: Modulabwurf-Anatomie, 3-Stufen-Vorhersagbarkeit (`realistic`/`standard`/`oracle`) & proaktive Empfehlungen |
| `clean_verify_v58/` | Saubere Referenz-Gegenprüfung (`git_dirty: false`, `max_abs_diff = 0,0`) |
| `uci_real_data_anchor/` | **Realdaten-Anker (`AP 20.14`):** Externer Prognose-, Kalibrierungs- & Regel-Benchmark auf dem öffentlichen UCI-Hochschuldatensatz (*Realinho et al., 2022*, CC BY 4.0, `N = 4.424`) |
| `evalues_psychosozial_v51/` | **Sensitivitätsanalyse (`AP 20.11`):** E-Values (VanderWeele & Ding, 2017) für `psychosozial` vs. wahre eingebaute Confounding-Stärke im Simulator |
| `fairness_allocation_v51/` | **Fairness-Audit (`AP 20.12`):** Subgruppen-Allokation (`erstakademiker`, `migrationshintergrund`) über `R = 20` Seeds |
| `parametric_gformula_v51/` | **16-Semester-Regime-Identifikation (`AP 20.13`):** Parametrische diskrete g-Formula direkt gegen `Welt A` vs. `Welt B` (`RR = 0,7815`) validiert |
| `quickstart_demo_v5/` | Schneller End-to-End-Quickstart-Ausgabeordner (`python -m deepsupport.runners.run_quickstart_demo`) |

## Historisches Archiv (`outputs/_archive/`)

Alle abgeschlossenen Vorversionen (`S01_baseline`, `S01_baseline_post_refactor`, `S01_baseline_v5`, `multiseed_v5`, `iv_encouragement_v5`, `contrast_scenarios_v5`, `overnight_v5_extensions`, `output_v4_heavy`, `output_LXC*`, `output_thinkcentre`, `output_ablation_study`, `dgp_v51_preview`, `diagnostics`, `legacy_artifacts`) sind in `outputs/_archive/` archiviert. Die historische Gegenüberstellung [`docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md`](../docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md) verweist per `@prov` explizit auf die dort abgelegten DGP-V4.1- und DGP-V5.0-Dateien.
