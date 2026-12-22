# DeepSupport: Risiko, kausale Wirkung und Fördervergabe im Hochschulsimulator

<p align="left">
  <a href="https://mainbrain-wk.github.io/DeepHSSupport/"><img src="https://img.shields.io/badge/Interaktiv-4--Ansichten--Explorer_öffnen-0f766e?style=for-the-badge" alt="Interaktiver 4-Ansichten-Explorer"></a>
  <a href="https://colab.research.google.com/github/mAInbrAIn-wk/DeepHSSupport/blob/main/notebooks/deepsupport_quickstart.ipynb"><img src="https://img.shields.io/badge/Google_Colab-3--Min--Quickstart-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white" alt="Open In Colab"></a>
  <a href="README_EN.md"><img src="https://img.shields.io/badge/Language-English_README-2563eb?style=for-the-badge" alt="English README"></a>
</p>
<p align="left">
  <a href="https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml"><img src="https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml/badge.svg" height="20" alt="CI: Tests & Zahlen-Provenienz"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.11_%7C_3.12-3776AB?style=flat-square&logo=python&logoColor=white" height="20" alt="Python"></a>
  <a href="docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md"><img src="https://img.shields.io/badge/Simulator-DGP_V5.1_·_v5.16.0-10B981?style=flat-square" height="20" alt="DGP V5.1"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-slate?style=flat-square" height="20" alt="MIT License"></a>
</p>

> **English visitors:** DeepSupport is a controlled synthetic higher-education benchmark (`DGP V5.1`) that separates *dropout risk prediction*, *causal effect estimation under self-selection*, and *scarce support allocation* — anchored on the predictive tier by two real public university datasets (`UCI` & `OULAD`). Read the full [**English README (`README_EN.md`)**](README_EN.md) or launch the [**Interactive 4-View Result Explorer**](https://mainbrain-wk.github.io/DeepHSSupport/).

> **Transparenz & Arbeitsweise:** Konzeption, Forschungsfragen, Simulator-Modellierung, Methodensteuerung und inhaltliche Abnahme stammen von **Wilfried Keller**. Code-Implementierung, Test-Härtung, Großlauf-Orchestrierung und Berichtsautomatisierung entstanden in offen dokumentierter Paarprogrammierung mit KI-Agenten (Antigravity IDE, Claude, Gemini) — inklusive aller Agenten-Regeln und Gesprächsprotokolle, die bewusst transparent im Repository stehenbleiben.

> **Drei Einstiege je nach Zeitbudget:**
> - **2 Minuten:** Lies diese Bildergeschichte und klicke im [**Live-Explorer**](https://mainbrain-wk.github.io/DeepHSSupport/) durch Ansicht 4 (*„Eine Person, zwei Welten“*).
> - **20 Minuten:** Verfolge eine einzelne Hauptzahl in der [**2-Minuten-Vertrauensspur**](docs/VERIFICATION_WALKTHROUGH.md) und starte den 3-Minuten-Schnellstart in [**Google Colab**](https://colab.research.google.com/github/mAInbrAIn-wk/DeepHSSupport/blob/main/notebooks/deepsupport_quickstart.ipynb).
> - **2 Stunden:** Lies die vollständige [**Master-Synopse**](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) und die [**Limitationen & „Eingebaut vs. Emergent“-Analyse**](LIMITATIONEN_FUTURE_WORK.md).

---

## Worum es geht — und warum es drei getrennte Fragen sind

Dieses Projekt entstand aus meiner eigenen Hochschulpraxis, in der ich bis Ende 2025 im Projekt **SoliD** an der **Hochschule Kaiserslautern** ein hybrides Mathematik-Unterstützungsangebot mitentwickelt habe. In der Praxis – genau wie in der Medizin – treffen drei Fragen aufeinander, die sauber auseinandergehalten werden sollten:

1. **Risiko (Prognose):** *Wer droht, das Studium ohne Abschluss zu beenden?* (Wie eine medizinische Diagnose.)
2. **Wirkung (Kausalität):** *Hilft ein freiwilliges Förderangebot wirklich – gegeben, dass sinnvollerweise vor allem Studierende in einer Krise teilnehmen?* (Wie das Intensivstation-Paradoxon: höhere Sterblichkeit dort bedeutet nicht, dass die Intensivstation schadet.)
3. **Vergabe (knappe Plätze & knappe Studierendenzeit):** *Wem verändert ein Angebot den Ausgang am ehesten – und wem schadet der zusätzliche Zeitaufwand sogar?*

> [!IMPORTANT]
> **Klare Grenze der Aussagekraft:** Alle kausalen Effekte und Vergabegewinne entstammen einem **synthetischen Hochschulsimulator** (`DGP V5.1`, Release `v5.16.0`) mit gekoppeltem Prüfungsrauschen — **keine empirische Wirkungsstudie** realer Hochschulprogramme. Zwei öffentliche Realdatensätze (`UCI` und `OULAD`) ankern gezielt nur die Prognose- und Kalibrierungsstufe.

![Zeitliche Verzweigung der drei Kernwelten B, A und B_t2](docs/assets/worlds_branching_timeline_v51.svg)

### Wie die drei Förderkanäle im Simulator unterschiedlich wirken (und beobachtbar sind)

```mermaid
flowchart LR
  G["Noten & Fehlversuche<br/>(beobachtbar)"] -->|"löst aus"| F["Fachliches Tutorium (30 h)"]
  F -->|"bessere Note"| G
  G -->|"CP & Drittversuch"| Y["Studienabschluss vs.<br/>Nicht-Abschluss (Sem. 16)"]
  M["Motivation<br/>(latent)"] -.->|"löst aus"| U["Überfachliches Coaching (10 h)"]
  U -->|"stärkt"| M
  M -.->|"wirkt auf Note & Abbruch"| Y
  M -.->|"Rückkopplung"| G
  S["Soziale Integration<br/>(latent, Random Walk)"] -.->|"löst aus"| P["Psychosoziale Beratung (5–15 h)"]
  P -->|"stabilisiert"| S
  S -.->|"direkter Abbruchpfad"| Y
  F -->|"−30 h Zeitkonto"| T["Studierendenzeit<br/>(Erwerb & Zeitpuffer)"]
  T -->|"Überlast -> Modulabwurf"| Y
  style M stroke-dasharray: 5 5
  style S stroke-dasharray: 5 5
  style T stroke-dasharray: 5 5
```

---

## Drei visuelle Hauptergebnisse

### 1 · Risiko & Kalibrierung: Warum gute Rangordnung allein nicht reicht

![DeepSurv Kalibrierung unter konkurrierendem Studienabschluss](docs/assets/deepsurv_cif_calibration_v51.svg)

**Ein-Satz-Befund:** Eine hohe Sortiergüte (`ROC-AUC`) garantiert keine verlässlichen Abbruchwahrscheinlichkeiten — erst konkurrierende Abschlüsse explizit zu modellieren, kalibriert Überlebensmodelle sauber.

- **Konkurrierende Risiken im Simulator:** Wer reguläre Studienabschlüsse wie neutrale Zensierung behandelt, überschätzt das Abbruchrisiko bis Semester 16 im Mittel um **+7,1 pp**<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: delta_mean_pred_naive_minus_observed_pp --> (bei nahezu gleicher `ROC-AUC`). Erst die Competing-Risk-Kalibrierung (`Aalen-Johansen CIF`) stellt die Wahrscheinlichkeitskalibrierung wieder her (`BSS` von 0,36<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: naive_net_risk_calibration.brier_skill_score --> auf **0,40**<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: cif_calibration.brier_skill_score -->).
- **Statischer Realdaten-Anker (UCI, N = 4.424<!-- @prov: outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json :: dataset.n_students -->):** Am Ende von Semester 2 erreicht bereits die einfache 2-Variablen-Regel eine `ROC-AUC` von 0,89<!-- @prov: outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json :: binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.roc_auc --> (`BSS` 0,50<!-- @prov: outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json :: binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.brier_skill_score -->). `XGBoost` schärft vor allem die Kalibrierung (`ROC-AUC` 0,93<!-- @prov: outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json :: binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.roc_auc -->, `BSS` **0,59**<!-- @prov: outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json :: binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.brier_skill_score -->).
- **Längsschnitt-Realdaten-Anker (Open University / OULAD, N = 26.361<!-- @prov: outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json :: dataset.landmark_active_enrollments --> aktive Kurse nach Tag 60):** Auf wöchentlichen Lernplattform- und Abgabesequenzen liegen `XGBoost` (`ROC-AUC` 0,842<!-- @prov: outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json :: scopes.full_with_scores.xgboost.roc_auc --> mit Noten / 0,812<!-- @prov: outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json :: scopes.gradeblind_activity_only.xgboost.roc_auc --> ohne Noten) und eine `PyTorch Weekly GRU` (0,839<!-- @prov: outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json :: scopes.full_with_scores.pytorch_weekly_gru.roc_auc --> / 0,805<!-- @prov: outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json :: scopes.gradeblind_activity_only.pytorch_weekly_gru.roc_auc -->) nah beieinander — beide realen Datensätze enthalten keine Fördermaßnahmen und prüfen daher gezielt die Prognose- und Kalibrierungsstufe.

---

### 2 · Kausale Wirkung: Was Beobachtungsdaten erkennen — und woran sie scheitern

![2x2-Wirkungsmatrix der Parallelwelten im Vergleich zur realen Beobachtbarkeit](docs/assets/individual_effect_2x2_v51.svg)

**Ein-Satz-Befund:** Freiwilliger Zugang senkt den Nicht-Abschluss bis Semester 16 im Simulator um **-7,8 pp<!-- @prov-calc: -x ; x=outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json::simulator_ground_truth.knockout_arr_pp.total_A_vs_B -->** (von 35,6 %<!-- @prov-calc: a*100.0 ; a=outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json::simulator_ground_truth.noncompletion_rates_h16.B --> auf 27,8 %<!-- @prov-calc: a*100.0 ; a=outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json::simulator_ground_truth.noncompletion_rates_h16.A -->, also **+3892**<!-- @prov-calc: h - u ; h=outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json::simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n ; u=outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json::simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n --> Netto-Abschlüsse aus 3940<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n --> Geretteten minus 48<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n --> durch Zeitlast Geschädigten) — in realen Beobachtungsdaten bleiben alle vier Innenzellen verborgen.

- **Das Verweildauer-Paradoxon:** Auf allen Nicht-Abschließenden scheint Förderung Abbrüche um -0,4 Sem.<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B --> zu verkürzen. Schaut man jedoch auf dieselben 13869<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n --> Personen, die in beiden Welten scheitern, **verlängert** sie ihr Studium um **+0,2 Sem.**<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B --> — der Durchschnitt sinkt nur, weil späte Rettungen den Nenner verlassen.
- **Naiver Schein-Schaden vs. Kanal-Grenzen:** Ohne Adjustierung wirken Fachtutorien durch Krisen-Selbstselektion schädlich (Risikoverhältnis 1,95<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: estimators_standard.naive_unadjusted.fachlich -->). Zeitverzögerte Kausalschätzer bereinigen Fachtutorien und Coaching weitgehend — im bewusst konstruierten Stresstest der psychosozialen Beratung bleibt jedoch eine Nullwelt-Verzerrung von **+6,7 %<!-- @prov-calc: (r - 1.0) * 100 ; r=outputs/overnight_v51_extensions/stage3_falsification_and_policy_stress/stage3_falsification_stress_summary.json::falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est -->** (größer als der wahre 1-Semester-Angebotseffekt von -1,7 %<!-- @prov-calc: (r - 1.0) * 100 ; r=outputs/overnight_v51_extensions/stage2_multiseed_dl_and_policy/stage2_multiseed_summary.json::gcomp_estimand_resolution_summary.psychosozial.true_step2_offer_itt_rr.mean -->).
- **Ausweg per Zufallseinladung (Instrumentvariable):** Erst eine zufällige Beratungseinladung (`2SLS`) deckt den wahren lokalen Teilnahmeeffekt (-14,2 pp<!-- @prov: outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json :: reference_run.ground_truth.true_treatment_late_pp -->) im Konfidenzintervall ab (**-16,4 pp<!-- @prov: outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json :: reference_run.estimates.twosls_adjusted.effect_pp -->**, `95 %-KI` [-19,1<!-- @prov: outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json :: reference_run.estimates.twosls_adjusted.ci95_pp.0 -->; -13,7<!-- @prov: outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json :: reference_run.estimates.twosls_adjusted.ci95_pp.1 -->]; Überdeckung über 100<!-- @prov: outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json :: multiseed.n_seeds --> Kohorten: 98 %<!-- @prov: outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json :: multiseed.estimators.twosls_adjusted.coverage_95_pct -->).

---

### 3 · Vergabe knapper Plätze & knapper Studierendenzeit (nach Semester 2)

> **Wichtiger Estimand-Hinweis direkt zur Grafik:** Die Beobachtungs-Uplift-Scores (`T-Learner`, `DR-AIPW`) wurden auf der konfundierten **Ein-Semester-Teilnahme** in Semester 3 trainiert, aber am **mehrsemestrigen Angebotszugang ab Semester 3** bewertet. Sie dienen bei engem Platzbudget als beobachtbare **Ranking-Heuristik**, nicht als unverzerrte Schätzung des 14-Semester-Effekts.

![Budget-Kurve: Verhinderte Nicht-Abschlüsse nach Förderbudget im Simulator DGP V5.1](docs/assets/policy_budget_crossover_v5.svg)

**Ein-Satz-Befund:** Bei engem Kontingent (`10 %` Plätze) schlägt Beobachtungs-Uplift die einfache 2-Variablen-Regel um **+2,8<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean -->** verhinderte Nicht-Abschlüsse pro `1.000` Berechtigte (~1 Extrarettung je 35<!-- @prov-calc: 100.0 / d ; d=outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json::policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean --> Angebote) — ab `15–20 %` Plätzen oder hohem Prüfungsrauschen holt die schlichte 2-Variablen-Regel auf und überholt.

| Vergabestrategie nach Semester 2 (Mittel über 50<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: n_completed_seeds --> Kohorten) | Verhindert / `1.000` (`10 %`) | $\Delta$ vs. Regel (`95 %-KI`) | … bei `20 %` | Je `1.000 h` (`10 %`) | Einordnung im Simulator |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Zufallslotterie | 4,2<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.random_lottery.mean --> | — | 8,3<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.random_lottery.mean --> | 1,46<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_resource_accounting.random_lottery.prevented_per_1000_hours.mean --> | Ungezielte Basislinie |
| **Einfache 2-Variablen-Regel** (Note + Fehlversuche) | 10,7<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean --> | Referenz (`0,0`) | **27,4**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean --> | 1,84<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_resource_accounting.admin_rule_2var.prevented_per_1000_hours.mean --> | Ab `15–20 %` Kopfzahl & bei hohem Rauschen vorn |
| Reines ML-Risikomodell | 10,1<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.ml_risk_score.mean --> | -0,6<!-- @prov-calc: -x ; x=outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json::policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.mean --> [-1,0<!-- @prov-calc: -hi ; hi=outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json::policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.ci95_mean.1 -->; -0,2<!-- @prov-calc: -lo ; lo=outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json::policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.admin_2var_minus_ml_risk.ci95_mean.0 -->] | 26,6<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean --> | 1,75<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_resource_accounting.ml_risk_score.prevented_per_1000_hours.mean --> | Wählt bei `5–10 %` zu viele überlastete Fälle |
| Beobachtungs-Uplift (T-Learner) | **13,5**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.t_learner_cate.mean --> | **+2,7**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean --> [+1,9<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.t_learner_minus_admin_2var.ci95_mean.0 -->; +3,5<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.t_learner_minus_admin_2var.ci95_mean.1 -->] | 21,1<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.t_learner_cate.mean --> | **2,62**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_resource_accounting.t_learner_cate.prevented_per_1000_hours.mean --> | Vorn bei `5–10 %`; verliert ab `15–20 %` |
| **Beobachtungs-Uplift (DR-AIPW)** | **13,6**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean --> | **+2,8**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean --> [+1,9<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0 -->; +3,8<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1 -->] | 22,9<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean --> | **2,66**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_resource_accounting.dr_aipw_cate.prevented_per_1000_hours.mean --> | Stundenschonend; gewinnt unter Stundenbudget & Überfüllung |
| **50/50-Zufallspilot-Score** (bessere Datenlage) | **17,5**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.pilot_regime_cate.mean --> | **+6,8**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean --> [+6,0<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.ci95_mean.0 -->; +7,6<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.ci95_mean.1 -->] | **28,8**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.pilot_regime_cate.mean --> | **2,95**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_resource_accounting.pilot_regime_cate.prevented_per_1000_hours.mean --> | Größter Sprung über alle Budgets & Rauschstufen |
| *Theoretische Ex-post-Voraussicht* | 42,7<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean --> | — | 42,7<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean --> | 10,20<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_resource_accounting.omniscient_outcome_bound.prevented_per_1000_hours.mean --> | Künftige Prüfungen bekannt (unerreichbare Referenz) |

- **Kopfzahl vs. Stundenbudget:** Hält man statt gleicher Platzzahl die **erwarteten Beratungsstunden** konstant (R = 20<!-- @prov: outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json :: n_seeds --> Kohorten), bleibt `DR-AIPW` über alle Budgetstufen vor der 2-Variablen-Regel (+4,5<!-- @prov: outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json :: budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean --> [+3,5<!-- @prov: outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json :: budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0 -->; +5,5<!-- @prov: outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json :: budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1 -->] bei `10 %`-Äquiv.).
- **Überfüllung knapper Beratungskapazität (R = 20<!-- @prov: outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json :: n_seeds -->):** Dämpft Überlastung die Förderqualität bei unveränderten Wochenstunden der Studierenden, steigen Zeitüberlastungs-Schäden im Vollzugang von 1,1<!-- @prov: outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json :: direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.mean --> auf 3,8<!-- @prov: outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json :: direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.mean --> pro `1.000`. Unter starker endogener Überfüllung verläuft die Budgetkurve nicht-monoton (mehr Angebote senken die Gesamtzahl geretteter Abschlüsse), und das stundenschonendere `DR-AIPW` dreht den `15 %`-Vergleich wieder klar vor die 2-Variablen-Regel (+1,9<!-- @prov: outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json :: endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean --> [+1,2<!-- @prov: outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json :: endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0 -->; +2,5<!-- @prov: outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json :: endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1 -->]).
- **Politikbewertung ohne Parallelwelten (Off-Policy Evaluation, R = 20<!-- @prov: outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json :: n_seeds -->):** Weil es in der Praxis keine Gegenwelt gibt, prüft der Simulator auch die reale Bewertbarkeit: Aus reinen Beobachtungsdaten unterschätzt `DR-OPE` den Nutzen bei `10 %` Kontingent (5,7<!-- @prov: outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json :: budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.mean_est --> statt wahr 13,0<!-- @prov: outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json :: budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.mean --> / `1.000`, Überdeckung 35 %<!-- @prov: outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json :: budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.coverage_95_pct -->). Aus einem realistischen `50/50`-Evaluationspiloten (nur ein Ausgang pro Person) trifft `Pilot DR-OPE` den wahren Wert unverzerrt (12,6<!-- @prov: outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json :: budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.mean_est -->, Überdeckung 100 %<!-- @prov: outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json :: budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.coverage_95_pct -->) und senkt die Schätzvarianz gegenüber reinem `IPW` um **66 %**<!-- @prov: outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json :: budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct -->.
- **Knappe Studierendenzeit ohne Platzdeckelung:** Pauschale `30 h`-Empfehlungen lösen bei stark Erwerbstätigen zusätzliche Modulabwürfe aus (13,1 %<!-- @prov: outputs/student_time_scarcity_v51/metrics/student_time_scarcity_summary.json :: counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_ge_25h.share_extra_module_drop_A_pct --> bei `>= 25 h/Woche` Erwerb vs. 2,0 %<!-- @prov: outputs/student_time_scarcity_v51/metrics/student_time_scarcity_summary.json :: counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_0h.share_extra_module_drop_A_pct --> ohne Erwerb); zeitbewusstes Kanal-Routing vermeidet diese Überlastung auch ohne Kenntnis der Erwerbsstunden.

---

## Kurzglossar: Zehn zentrale Begriffe

| Begriff | Bedeutung in diesem Projekt |
| :--- | :--- |
| **Abbruch vs. Nicht-Abschluss** | *Nicht-Abschluss* umfasst beobachteten Abbruch **plus** am Horizont Semester 16 noch eingeschriebene Studierende; reiner beobachteter Abbruch wird getrennt als Sensitivität berichtet. |
| **Angebot vs. Teilnahme** | Ein Förderplatz ist ein freiwilliges Zugangsangebot (*Intention-to-Treat*), keine Zwangsteilnahme. |
| **Indikationsbias** | Wenn vor allem gefährdete Studierende Hilfe suchen, erscheinen Förderangebote im naiven Vergleich fälschlich schädlich. |
| **Konkurrierendes Risiko (CIF)** | Ein regulärer Studienabschluss verhindert einen späteren Abbruch; ihn einfach als Zensierung zu zählen verzerrt Überlebenswahrscheinlichkeiten nach oben. |
| **Parallelwelten** | Identische simulierte Studierende mit gekoppeltem Prüfungsrauschen unter verschiedenen Förderregimen (in Realdaten prinzipiell unbeobachtbar). |
| **Outcome-Response-Typen** | Die 4 individuellen Gegenwelt-Fälle nach Greenland & Robins (1986): *Immune*, *Helped*, *Doomed*, *Hurt*. |
| **Risiko- vs. Uplift-Score** | Risiko fragt *„Wer bricht ab?“*; Uplift fragt *„Bei wem verändert das Angebot den Ausgang?“*. |
| **Mittelwert-KI vs. Kohortenstreuung** | Das `95 %-KI` des Mittelwerts zeigt die Präzision des Durchschnitts über viele Läufe; Kohorten-Quantile (`p2,5–p97,5`) zeigen, wie stark einzelne Jahrgänge schwanken. |
| **Off-Policy Evaluation (OPE)** | Verfahren (`IPW`, `DR-OPE`), um den Wert einer Vergaberegel ohne Parallelwelten allein aus einem Pilot- oder Beobachtungsdatensatz zu schätzen. |
| **Synthetisches Methodenlabor** | Kontrollierte Testumgebung mit bekannter Wahrheit zur Prüfung von Verfahren — kein Nachweis realer Hochschulwirksamkeit. |

---

## Lokal ausprobieren (Demolauf ~3 Minuten, ohne GPU und ohne Git-LFS)

Schnellster Weg ohne lokale Installation: [**Direkt im Browser mit Google Colab starten**](https://colab.research.google.com/github/mAInbrAIn-wk/DeepHSSupport/blob/main/notebooks/deepsupport_quickstart.ipynb) oder den [**Live-Explorer**](https://mainbrain-wk.github.io/DeepHSSupport/) öffnen. Lokal genügt die schlanke Kerninstallation (Deep Learning ist optional):

**Linux / macOS (Bash):**
```bash
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git
cd DeepHSSupport
python -m pip install -e ".[dev]"
python -m deepsupport.runners.run_quickstart_demo   # ~3 Minuten CPU-Demolauf
python -m pytest tests/test_golden_reproducibility.py tests/test_registry_explorer_and_crowding_contracts.py -v
# Optional inkl. PyTorch & Keras: python -m pip install -e ".[dl,dev]"
```

**Windows (PowerShell):**
```powershell
$env:GIT_LFS_SKIP_SMUDGE = "1"
git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git
cd DeepHSSupport
python -m pip install -e ".[dev]"
python -m deepsupport.runners.run_quickstart_demo   # ~3 Minuten CPU-Demolauf
python -m pytest tests/test_golden_reproducibility.py tests/test_registry_explorer_and_crowding_contracts.py -v
# Optional inkl. PyTorch & Keras: python -m pip install -e ".[dl,dev]"
```

---

## Vertiefung & Dokumentation

| Ziel | Einstieg |
| :--- | :--- |
| **Interaktiver 4-Ansichten-Explorer** (inkl. *„Eine Person, zwei Welten“*) | [**GitHub Pages Live-Explorer**](https://mainbrain-wk.github.io/DeepHSSupport/) · Lokal per Doppelklick: [`docs/site/index.html`](docs/site/index.html) |
| **3-Minuten-Notebook im Browser** | [**Google Colab Quickstart**](https://colab.research.google.com/github/mAInbrAIn-wk/DeepHSSupport/blob/main/notebooks/deepsupport_quickstart.ipynb) · [`notebooks/deepsupport_quickstart.ipynb`](notebooks/deepsupport_quickstart.ipynb) |
| **Eine Zahl vom Code bis zum JSON prüfen** | [**2-Minuten-Vertrauensspur**](docs/VERIFICATION_WALKTHROUGH.md) |
| **Vollständiger Benchmark-Bericht** (alle 10 Welten, Stresstests, Fairness, OPE, UCI & OULAD) | [**Master-Synopse**](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) |
| **Was ist eingebaut vs. emergent — und wo liegen die Grenzen?** | [**Limitationen & Future Work**](LIMITATIONEN_FUTURE_WORK.md) |
| **DeepSurv-Kalibrierung (`CIF`), Selektionsbias-Leiter & 3-Kanal-Gleichungen** | [Competing Risks](docs/04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md) · [Selektionsbias](docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) · [Kausalarchitektur](docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) |
| **Transparenz: Tests, Audits, Projektchronik & Gesprächsprotokolle** | [Test-Übersicht](tests/README.md) · [Audit-Berichtsheft](docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) · [Evolution](docs/08_project_evolution/DeepSupport_Projektentwicklung.md) · [Protokolle](docs/07_conversation_logs/) |
