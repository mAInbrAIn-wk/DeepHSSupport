---
created: 2026-09-02
last_updated: 2026-12-22
status: abgeschlossen
tags: [dokumentation, index, navigation, dgp-v5.1, v5.16]
---

# DeepSupport: Dokumentations-Index & Wissensbasis

Dieses Verzeichnis bündelt alle aktuellen Referenzberichte (**DGP V5.1 / Release `v5.16.0`**), Kausal- und Simulator-Spezifikationen, Qualitäts-Audits, das geprüfte Ergebnisregister (`docs/site/results_registry.json`), den geführten 4-Ansichten-Ergebnisexplorer (`docs/site/index.html`) sowie das historische Entwicklungsarchiv des Projekts.

[**Zurück zur Projektübersicht (`README.md`)**](../README.md) · [**English README (`README_EN.md`)**](../README_EN.md) · [**Interaktiver 4-Ansichten-Explorer (`site/index.html`)**](site/index.html) · [**2-Minuten-Vertrauensspur (`VERIFICATION_WALKTHROUGH.md`)**](VERIFICATION_WALKTHROUGH.md) · [**English Executive Summary (`EXECUTIVE_SUMMARY_EN.md`)**](EXECUTIVE_SUMMARY_EN.md) · [**Limitationen & Future Work (`LIMITATIONEN_FUTURE_WORK.md`)**](../LIMITATIONEN_FUTURE_WORK.md)

---

## Inhaltsverzeichnis

### 1. [01_master_plans/](01_master_plans/) — Strategie & Roadmaps
- [`02_Methodische_Evolution_und_Synthese.md`](01_master_plans/02_Methodische_Evolution_und_Synthese.md): Historischer und methodischer Reifegrad (Selection Bias → Causal Panels → Competing Risks → Attention).
- [`deepsupport_master_topology_and_roadmap.md`](01_master_plans/deepsupport_master_topology_and_roadmap.md): Master-Topologie des Frameworks.
- [`refactoring_plan_evaluation_pipeline1.md`](01_master_plans/refactoring_plan_evaluation_pipeline1.md): Masterplan zur Vereinheitlichung der 5 Evaluator-Klassen.
- [`pytorch_pycox_port_plan.md`](01_master_plans/pytorch_pycox_port_plan.md): Portierungs- und Migrationsstrategie für PyTorch & PyCox.

---

### 2. [02_architectures_and_models/](02_architectures_and_models/) — Modellierung & Data Backbone
- [`feature_builder_map.md`](02_architectures_and_models/feature_builder_map.md): Architektur des zentralen Feature Builders (5 Modi: `standard`, `gradeblind`, `blind`, `oracle`, `realistic`).
- [`duckdb_architecture_analysis.md`](02_architectures_and_models/duckdb_architecture_analysis.md): Hochperformante Voraggregation via DuckDB.
- [`model_architectures.md`](02_architectures_and_models/model_architectures.md): Übersicht aller Keras- und Survival-Architekturen.
- [`script_registry.md`](02_architectures_and_models/script_registry.md): Vollständiges Inventar aller Modell- und Trainingsskripte.

---

### 3. [03_evaluations_and_benchmarks/](03_evaluations_and_benchmarks/) — Aktive V5.1-Referenzberichte & Historisches Archiv
- **Aktuelle Referenzdokumente (DGP V5.1 / `v5.16.0`, 100 % `@prov`-geprüft):**
  - [`VERIFICATION_WALKTHROUGH.md`](VERIFICATION_WALKTHROUGH.md): **2-Minuten-Vertrauensspur** — eine Forschungsfrage, eine Funktion, ein sauberes Laufmanifest (`git_dirty: false`), zwei unabhängige JSON-Gegenrechnungen, eine Abbildung und klare Grenzen.
  - [`master_synopse_v5_gesamt.md`](03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md): **Zentrale Gesamtsynopse DGP V5.1** (10 Parallelwelten inkl. `Welt I`/`Welt I_vol` & `Welt B_t2`, Multi-Seed-ADEMP `R = 50`, Falsifikations- & Policy-Stresstests, `16 × 10`-Entscheidungskarte, Studierendenzeit als knappe Ressource `AP 17`, Encouragement-IV `R = 100` inkl. Anderson-Rubin-KI, Fair-XGBoost vs. Sequenz-DL, Strict-Twin-Ablation `R0–R13` & 16-Szenarien-Grid).
  - [`audit_berichtsheft_zahlen_und_prosa.md`](03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md): **Verbindliches Revisions-Berichtsheft (`AP 0` & `AP 8`)** zur maschinenprüfbaren Zahlen-Provenienz, Estimand-Trennung und nüchternen Wissenschaftsprosa.
  - [`modell_gegenueberstellung_v41_vs_v50.md`](03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md): **Bereinigte Gegenüberstellung DGP V4.1 vs. DGP V5.0** über alle Universen und 6 Modellfamilien inkl. Brier Skill Score (`BSS`).
- **Archivierte Entwicklungsstände (V3.6 / V4.1 / V4.2.5):**
  - [`modell_gegenueberstellung_gesamt_v425.md`](03_evaluations_and_benchmarks/modell_gegenueberstellung_gesamt_v425.md) *(Archiv)*: Side-by-Side-Gegenüberstellung aus dem V4.2.5 Post-Refactor Benchmark.
  - [`master_synopse_v4_gesamt.md`](03_evaluations_and_benchmarks/master_synopse_v4_gesamt.md) *(Archiv)*: Historische V4.1-Synthese über 15 Szenarien.
  - [`causal_ground_truth_benchmark.md`](03_evaluations_and_benchmarks/causal_ground_truth_benchmark.md): Kausaler Ground-Truth- & Policy-Targeting-Einzelbericht.
  - [`synopse_heavy_suite_s01_s07_s08.md`](03_evaluations_and_benchmarks/synopse_heavy_suite_s01_s07_s08.md) *(Archiv)*: Historische Heavy-Suite-Auswertung auf DGP V4.1.
- **Isolierte Sensitivitäts-Synopsen:**
  - [`synopse_supportwirkung_s01_s02_s03.md`](03_evaluations_and_benchmarks/synopse_supportwirkung_s01_s02_s03.md): Variation der Supportwirkung (0.5× bis 2.0×).
  - [`synopse_notenboost_s01_s04_s05_s06.md`](03_evaluations_and_benchmarks/synopse_notenboost_s01_s04_s05_s06.md): Isolierte Analyse des Notenboosts auf den fachlichen Support.
  - [`synopse_rauschen_s01_s07_s08.md`](03_evaluations_and_benchmarks/synopse_rauschen_s01_s07_s08.md): Rausch-Resilienz und Brier-Score-Analyse.
  - [`synopse_zeitkosten_s01_s09_s10.md`](03_evaluations_and_benchmarks/synopse_zeitkosten_s01_s09_s10.md): Zeitkosten-Dimension und Modulabwurf-Effekte.
  - [`synopse_rct_selektion_s01_s11.md`](03_evaluations_and_benchmarks/synopse_rct_selektion_s01_s11.md): Das RCT-Selektionsparadoxon (Zufall vs. Bedarfsallokation).
  - [`synopse_overload_s01_s12_s13_s14.md`](03_evaluations_and_benchmarks/synopse_overload_s01_s12_s13_s14.md): Überlastungs-Penalty und Kalibrierungs-Robustheit.
  - [`synopse_kombination_s01_s15.md`](03_evaluations_and_benchmarks/synopse_kombination_s01_s15.md): Resilienz im Extrem-Szenario (Kombination von Hoch-Effekt und Doppel-Kosten).

---

### 4. [04_causal_and_simulation/](04_causal_and_simulation/) — Kausale Inferenz & Data-Generating Process
- [`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md): **Kausalarchitektur & Rückkopplungslogik der drei Förderkanäle in DGP V5.1** (Warum `fachlich`, `ueberfachlich` und `psychosozial` kausal unterschiedlich rückkoppeln und was das für Beobachtungsschätzer vs. Instrumentvariablen bedeutet).
- [`deepsurv_kalibrierung_competing_risks_und_pycox.md`](04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md): **DeepSurv-Kalibrierung, Competing Risks (`Aalen-Johansen CIF`) & Einordnung von `PyCox`** (Warum ein Cause-Specific-Cox-Modell unter konkurrierendem Studienabschluss die kumulative Abbruchinzidenz systematisch überschätzt und wie `CIF` die Kalibrierung korrigiert).
- [`uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md): **Systematische 7-Stufen-Übersicht zur Kontrolle des dynamischen Selektionsbias** (Von statischer `HZB + Erwerb`-Kontrolle über die Overadjustment-Falle gleichzeitiger Noten und verzögerte/kumulative Features `prev`/`cum` bis zu `oracle`-Modellen, 16-Sem.-Rollout und Encouragement-IV auf `S01_baseline` und `S00_placebo_null`).
- [`datenarchitektur_und_eda_v4.md`](04_causal_and_simulation/datenarchitektur_und_eda_v4.md): **Datenarchitektur, Relationales Schema & EDA** (Vollständiges Mermaid-ERD aller 11 Tabellen, Curriculares Noten- & Support-Gefüge via Sunburst I & II, mathematische DGP-Dekonstruktion von Overload/Dropouts & biostatistische Auflösung des Immortal Time Bias).
- [`grundlagen_survival_analyse_und_zensierung.md`](04_causal_and_simulation/grundlagen_survival_analyse_und_zensierung.md): **Methodische Grundlagen der Survival-Analyse & Zensierungsmathematik** (Formales Time-to-Event-Framework, Greenwood-Formel, Auflösung des Verweildauer-Missverständnisses, Competing Risks CIF vs. Absolventen-Zensierung, Cox & Dynamic DeepHit).
- [`visuelle_datenexploration_v4.md`](04_causal_and_simulation/visuelle_datenexploration_v4.md): Visuelle Datenexploration & Kausale Evidenz (6 Publikationsgrafiken, Kohorten-Sunburst, Modul-Treemap, KDE-Varianzanalyse, Kausaler Forest Plot & Kaplan-Meier-Dynamik).
- [`04_Kausale_Vergleichsanalyse.md`](04_causal_and_simulation/04_Kausale_Vergleichsanalyse.md): Empirische Gesamtauswertung der 8 Parallelwelten (A–H) vs. Kausal-Schätzer.
- [`03_Uebersicht_Kausale_Ansaetze.md`](04_causal_and_simulation/03_Uebersicht_Kausale_Ansaetze.md): Methodischer Vergleich von Naive vs. FWL-Partialling vs. DML vs. Oracle-Mediation.
- [`systematische_verteilungsanalyse_v36_vs_v41.md`](04_causal_and_simulation/systematische_verteilungsanalyse_v36_vs_v41.md): Empirische Verteilungsanalyse aller Merkmale ($N=50.000$) und Aufdeckung des selektiven Motivations-Varianzkollapses ($\kappa=20{,}0$).
- [`config_audit_und_v5_roadmap.md`](04_causal_and_simulation/config_audit_und_v5_roadmap.md): **DGP V5.0 Spezifikation, Config-Audit & Empirische Verifikation** (Zombie-Bereinigung, Parametrisierung aller Magic Numbers, Rekalibrierung $\kappa=9{,}0$, Zero-Inflated Beta Erwerb, Destatis-Quoten & Spätsemester-Apathie-Analyse).
- [`datenprovenienz_und_generator_zuordnung_v36_v41.md`](04_causal_and_simulation/datenprovenienz_und_generator_zuordnung_v36_v41.md): Lückenlose Dokumentation der Generator-Versionen und Daten-Herkunft (V3.1 bis V4.1).

---

### 5. [06_misc/](06_misc/) — Infrastruktur & Hardware
- [`system_and_hardware_stack.md`](06_misc/system_and_hardware_stack.md): Umfassende Dokumentation der Recheninfrastruktur (HP EliteDesk G5 Workstation vs. Lenovo ThinkCentre M70q Homeserver Cluster Node unter Proxmox VE / Debian LXC).
- [`docker_proxmox_deployment_guide.md`](06_misc/docker_proxmox_deployment_guide.md): Containerisierungs- und Proxmox-Deployment-Leitfaden.

---

### 6. [07_conversation_logs/](07_conversation_logs/) — Entwicklungs-Historie & User-Annotationen
- [`00_Historisches_Gesamtprotokoll.md`](07_conversation_logs/00_Historisches_Gesamtprotokoll.md): Chronologisches Archiv der bisherigen 305 Iterationen.
- [`01_History_Selection_Bias_and_Confounding.md`](07_conversation_logs/01_History_Selection_Bias_and_Confounding.md): Historischer Diskurs zur Genese der Parallelwelten und des Dropout-Paradoxons.
- [`2026_09_02_Master_Refactoring.md`](07_conversation_logs/2026_09_02_Master_Refactoring.md): Protokoll des großen Code- und Archiv-Refactorings (V3.6 → V4).
- [`2026_09_02_Submodules_and_Synthesis.md`](07_conversation_logs/2026_09_02_Submodules_and_Synthesis.md): Portfolio-Architektur via Git Submodules und LFS-Force-Push.
- [`2026_09_04_Full_Grid_Run_and_Heavy_Suite.md`](07_conversation_logs/2026_09_04_Full_Grid_Run_and_Heavy_Suite.md): Vollendung des 225-Modelle-Grid-Runs, ThinkCentre Cluster Execution & Heavy Suite Synopse.
- [`2026_09_06_Evaluation_Architecture_and_Doc_Linking.md`](07_conversation_logs/2026_09_06_Evaluation_Architecture_and_Doc_Linking.md): 5 OOP Evaluator-Klassen, Rollout auf alle 14 Modelle, Markdown-Cross-Linking (Tier 1–3) & Windows venv Härtung.
- [`2026_09_12_PyTorch_Suite_Causal_LXC_and_2x4_Ablation.md`](07_conversation_logs/2026_09_12_PyTorch_Suite_Causal_LXC_and_2x4_Ablation.md): PyTorch/PyCox Modeling Suite, LXC Multi-Mode Causal Benchmark, $2^4$-Architektur-Ablation & DGP-Audit.
- [`2026_10_17_Post_Refactor_Benchmark_V425_and_DGP_V5.md`](07_conversation_logs/2026_10_17_Post_Refactor_Benchmark_V425_and_DGP_V5.md): Post-Refactor Gesamt-Benchmark (V4.2.5), Kausales Policy-Targeting, DGP V5.0 Rollout & 23 Unit-Tests.
- [`2026_12_07_V52_Master_Audit_Multiseed_Grid_and_Review_Hardening.md`](07_conversation_logs/2026_12_07_V52_Master_Audit_Multiseed_Grid_and_Review_Hardening.md): Konsolidierung DGP V5.2 (`AP 0 – AP 9`), 10-Welten-Grid, Multi-Seed-ADEMP, LXC-Kontrastsuite, Falsifikations-/IV-Erweiterungen & frühe Peer-Review-Härtung.
- [`2026_12_09_V55_DGP_V51_Leakage_and_Sync_Hardening.md`](07_conversation_logs/2026_12_09_V55_DGP_V51_Leakage_and_Sync_Hardening.md): Upgrade auf `DGP V5.1` (`AP 10` / `v5.5`): Welt-invariante `SplitMix64`-CRN-Synchronisation, Beseitigung des First-Gen-Phantom-Bonus, konsistente Drittversuchs-Exmatrikulation und Leckage-Härtung.
- [`2026_12_10_V56_AP11_Review5_Endpoints_ExAnte_Resources_and_Mechanism.md`](07_conversation_logs/2026_12_10_V56_AP11_Review5_Endpoints_ExAnte_Resources_and_Mechanism.md): Drei-Zustands-Endpunktvertrag (`AP 11` / `v5.6`), Ex-ante-Obergrenzen (`K = 20`), vierte IV-Welt `world_direct_only` (`R = 100`), Stundenbilanz und `AP 11.8` Rückkopplungs-Mechanismus-Experiment.
- [`2026_12_10_V57_AP12_CompetingRisk_CIF_GoldenCI_and_Curation.md`](07_conversation_logs/2026_12_10_V57_AP12_CompetingRisk_CIF_GoldenCI_and_Curation.md): Competing-Risk `Aalen-Johansen CIF` (`AP 12` / `v5.7`), Golden-Number-CI-Vertrag, `IRR`-Präzisierung, `SplitMix64`-Prüfungsrauschen und Skript-/LFS-Kuratierung.
- [`2026_12_15_V58_to_V511_Reviews7to9_LearningCurves_StudentTime_and_README.md`](07_conversation_logs/2026_12_15_V58_to_V511_Reviews7to9_LearningCurves_StudentTime_and_README.md): Learning-Curve-Telemetrie & Modellpersistenz (`AP 13`), Härtungen aus Reviews #7–#9 (`AP 14–16`, Anderson-Rubin-KI, 7-Regime-Stresstest, Fair-XGBoost vs. GRU `R = 20`, `allocation.py`, `16 × 10`-Entscheidungskarte), konzeptionelle Präzisierungen & `DeepSurv`/`PyCox`-Leitfaden sowie Studierendenzeit als knappe Ressource (`AP 17` / `v5.11.0`).
- [`2026_12_19_V512_to_V514_Reviews10to12_UCI_Pages_and_Extensions.md`](07_conversation_logs/2026_12_19_V512_to_V514_Reviews10to12_UCI_Pages_and_Extensions.md): `K`-Konvergenz-Audit, einheitliche `R = 50`-Basis, prospektive Stundenbudgets (`AP 18`), Clean-Commit-Lauf `6ee46a4`, 2-Minuten-Vertrauensspur & `0/1-Knapsack` (`AP 19`), sowie UCI-Realdaten-Anker, E-Values, Fairness-Audit, 16-Sem.-g-Formula & Repo-Hygiene (`AP 20` / `v5.14.0`).
- [`2026_12_21_V515_AP21_Review13_Registry_Explorer_and_Crowding.md`](07_conversation_logs/2026_12_21_V515_AP21_Review13_Registry_Explorer_and_Crowding.md): Knapsack-Strict-Vertrag (`280/280 optimal`, `0` Reparaturen), kanonische Schlüssel, zentrales Ergebnisregister (`results_registry.json`), 3-Welten-Verzweigungs- & 2×2-Matrix-SVGs, `ENDPOINT_TERM_MISMATCH`-Prosa-Gate, geführter 3-Ansichten-Explorer, Fallstudien-Faktenblatt & Opt-in-Kapazitäts-Crowding-Experiment für `PythonLXC` (`AP 21` / `v5.15.0`).
- [`2026_12_22_V516_AP22_Review14_Explorer4_StoryREADME_OPE_OULAD.md`](07_conversation_logs/2026_12_22_V516_AP22_Review14_Explorer4_StoryREADME_OPE_OULAD.md): Review-#14-Umsetzung (`AP 22` / `v5.16.0`): Exaktes Stundenbudget, `SeedSequence`-Migration, blockierendes `ruff`-CI-Gate, thematische Test-Umbenennung (`tests/README.md`), 4-Ansichten-Explorer inkl. *„Eine Person, zwei Welten“* & lokalem Doppelklick (`results_registry.js`), Bildergeschichten-`README.md` + `README_EN.md`, Colab-Quickstart, Off-Policy Evaluation ohne Parallelwelten (`R = 20`) & OULAD-Längsschnitt-Realdaten-Anker (`N = 32.593`).

---

### 7. [08_project_evolution/](08_project_evolution/) — Projektentwicklung & Kritische Bewertung
- [`DeepSupport_Projektentwicklung.md`](08_project_evolution/DeepSupport_Projektentwicklung.md): Chronologische Rekonstruktion der intellektuellen und technischen Reise — von Data Engineering über Data Analysis und Deep Learning bis zu DGP V5.1 (`v5.16.0`). Inkl. Legacy-Submodule.
- [`DeepSupport_Kritische_Bewertung.md`](08_project_evolution/DeepSupport_Kritische_Bewertung.md): Externe, unparteiische Bewertung von Stärken und Schwächen des Gesamtprojekts (synthetische Datenbasis, Bias-Kontrolle, Modell-Ensemble).

---

### 8. [09_presentation/](09_presentation/) — Präsentation & Abstract
- [`DeepSupport.pdf`](09_presentation/DeepSupport.pdf) / [`DeepSupport.tex`](09_presentation/DeepSupport.tex): LaTeX-Beamer-Präsentationsfolien des Projekts.
- [`abstract.md`](09_presentation/abstract.md) & [`Praesentation_Ideen.md`](09_presentation/Praesentation_Ideen.md): Kurzfassung und konzeptionelle Folienstruktur.