---
created: 2026-09-02
last_updated: 2026-12-10
status: abgeschlossen
tags: [todo, roadmap, tasks, v5-roadmap, dgp-v5.1, v5.7, unit-tests, provenance]
---

# Aktuelle Baustellen & Forschungs-Backlog (DeepSupport V5.7 / DGP V5.1)

## Abgeschlossene Kern- & Erweiterungspakete (Stand Dezember 2026)
- [x] **DeepSupport V5.7 (`AP 12` — Peer-Review-Härtung #6: Competing-Risk `CIF`, DML-/R-Learner-Hygiene, Golden-Number-CI & Repo-Kuratierung auf `DGP V5.1`):**
  - Aalen-Johansen Competing-Risk `CIF` in [`deep_survival.py`](../../src/deepsupport/models/deep_survival.py) (`BSS` `0,3569 -> 0,4038`), nichtlineare `HistGradientBoostingRegressor`-Nuisance + Neyman-orthogonaler R-Learner-Loss in [`dml_orthogonal.py`](../../src/deepsupport/models/dml_orthogonal.py), Golden-Number-CI-Test ([`tests/test_golden_reproducibility.py`](../../tests/test_golden_reproducibility.py)), strikte ID-/Join-Assertions, `IRR`-Benennung, abwärtskompatibles 64-Bit-`SplitMix64`-Prüfungsrauschen (`exam_noise_mode`) und `scripts/archive/`-Kuratierung ([`2026_12_10_V57_AP12_CompetingRisk_CIF_GoldenCI_and_Curation.md`](../07_conversation_logs/2026_12_10_V57_AP12_CompetingRisk_CIF_GoldenCI_and_Curation.md)).
- [x] **DeepSupport V5.6 (`AP 11` — Peer-Review-Härtung #5 & Mechanismus-Erweiterungen auf `DGP V5.1`):**
  - Drei-Zustands-Endpunktvertrag (`abschluss`, `beobachteter_abbruch`, `aktiv_am_horizont`), vierte IV-Gegenwelt `world_direct_only` + Identifikations-/Rangprüfung (`R = 100` Seeds), Ex-ante- vs. Ex-post-Policy-Obergrenze (`K = 20` Post-$t_0$-Replikate), Ressourcen-/Stundenbilanz je Strategie, psychosoziales Rückkopplungsexperiment (`AP 11.8`) und Berichts-/SVG-Freeze auf `*_v51` ([`2026_12_10_V56_AP11_Review5_Endpoints_ExAnte_Resources_and_Mechanism.md`](../07_conversation_logs/2026_12_10_V56_AP11_Review5_Endpoints_ExAnte_Resources_and_Mechanism.md)).
- [x] **DeepSupport V5.5 (`AP 10` — Simulator `DGP V5.1`, Zero-Leakage Feature-Builder & Strict Twin `R12/R13`):**
  - 64-Bit-`SplitMix64`-CRN, `N1`-First-Gen-Fachbonus-Fix, strikt prä-semesterliche Feature-Verzögerung (`N3–N5`), parameteridentischer Keras/PyTorch-Zwilling `R12/R13` (`37.026` Parameter auf `S01_baseline`) und zweistufige GitHub-Actions-CI (`core-contracts` ohne `[dl]` + `dl-contracts`).
- [x] **DGP V5.3 Peer-Review-Härtung #2, Ganzzahl-Provenienz & Selektionsbias-Synthese:**
  - Kanonische 2-Variablen-Regel (`compute_admin_rule_2var_t2`: `gpa_s1s2 + 0,5 * fails_s1s2`) über alle 20 Multi-Seed-Läufe vereinheitlicht, `oracle_feature_cate` von `omniscient_outcome_bound` getrennt und `provenance_auditor.py` auf empirische Ganzzahlen/Fallzahlen erweitert.
  - Volumenkalibrierte Zufallswelt `Welt I_vol`, exakter Sem.-2-`do(A=1)`-Abgleich, Sem.-16-Rechtszensierungs-Check, RCT-/Null-Korrektheitstests sowie deterministisches `@prov`-Rendering von [`LIMITATIONEN_FUTURE_WORK.md`](../../LIMITATIONEN_FUTURE_WORK.md) und [`uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](../04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md).
- [x] **DGP V5.2 Komplett-Konsolidierung (`AP 0 – AP 8`):**
  - Maschinenprüfbare Zahlen-Provenienz (`provenance_auditor.py --strict`), Wissenschaftsprosa-Prüfung (`prose_auditor.py --strict`) & semantische Vergleichsverträge (`tests/test_comparison_contracts.py`).
  - `16 Szenarien × 10 Welten` (`Welt A–H` + `Welt I` + `Welt B_t2`), `R = 50` & `R = 20` Multi-Seed-ADEMP, `43/43` lokaler Master-Benchmark sowie `45/45` LXC-Kontrastszenarien-Suite (`S07, S08, S11, S02, S03`).
  - Gezielte Falsifikationswelten (`S00_placebo_null`, `S17_harmful_overload`), 4-Regime-Policy-Stresstest, Encouragement-IV-Brücke (`Z -> A -> Y`, `iv_encouragement.py`), GitHub-Actions-CI ohne LFS (`.github/workflows/ci.yml`), `docs/EXECUTIVE_SUMMARY_EN.md` und Dokumentation der 3-Kanal-Rückkopplungsmechanik (`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`).
- [x] **Cluster Grid Run (V4.2 Master Sensitivity Grid):** Alle 15 Szenarien (S01–S15) × 15 Modelle = 225 DL-Modelle erfolgreich trainiert und evaluiert (N=50.000, Seed 99999).
- [x] **Cross-Szenario-Synthese (S01–S15):** Vollständige metrische Synopse über alle 15 Szenarien und 225 Modelle generiert ([`master_synopse_v4_gesamt.md`](../03_evaluations_and_benchmarks/master_synopse_v4_gesamt.md)).
- [x] **Heavy Deep Suite (S01, S07, S08):** Vollständige Ausführung (GRU, Deep Transformer, Fail PR-AUC, Landmark Representation Learning) und Synopse ([`synopse_heavy_suite_s01_s07_s08.md`](../03_evaluations_and_benchmarks/synopse_heavy_suite_s01_s07_s08.md)).
- [x] **Klassenspezifische Evaluatoren implementieren (V4.2.2 / V4.2.5):** Vollständige Ablösung des manuellen Logging-Boilerplates durch 5 modulare OOP-Evaluator-Klassen (`SurvivalEvaluator`, `RegressionEvaluator`, `MulticlassEvaluator`, `CausalEvaluator`, `DualHeadEvaluator`), PR-AUC für alle Klassen, Skalen-getreue Dual-CIs (Delta-Methode für `HR`/`RR`, lineare CIs für `ATE`/`ARR`).
- [x] **Methoden-Härtung & Post-Refactor Gesamt-Benchmark (V4.2.5):** Behebung der 5 numerischen/methodischen Kernbugs (Breslow Float32 LSE-Underflow, Counting-Process Left-Truncation, 3D-Sequenzskalierung, Student-Clustered Liang-Zeger SEs & multinomialer Bootstrap, Hurdle-Regression) und vollständiger Neu-Lauf aller >25 Modelle ([`modell_gegenueberstellung_gesamt_v425.md`](../03_evaluations_and_benchmarks/modell_gegenueberstellung_gesamt_v425.md)).
- [x] **Automatisierte Unit-Test-Suite (`tests/`, 23 Tests):** 100% grüne Testabdeckung (`Ran 23 tests in 14.05s — OK`) über Survival-Losses, Kausalschätzer, Splits/Skalierung, Evaluatoren und den DGP-V5.0-Simulator.
- [x] **Phase 4 (DGP V5.0 Datengenerierung & Komplett-Benchmark):** Generierung des vollständigen V5.0-Referenzdatensatzes ($N=50.000$, 8 Universen A–H in `data_v5_grid/S01_baseline`) und 34/34-Schritte-Training/Evaluation aller 6 Modellfamilien (`outputs/S01_baseline_v5/`, dokumentiert in [`modell_gegenueberstellung_v41_vs_v50.md`](../03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md)).

---

## 🔬 Kausalinferenz & Modell-Vergleiche

- [x] **PyTorch / PyCox Fork & LXC Benchmark:** Aufbau der parallelen PyTorch-Suite und vollständiger LXC-Lauf über 6 Szenarien ([`pytorch_lxc_benchmark_evaluation_v42.md`](../03_evaluations_and_benchmarks/pytorch_lxc_benchmark_evaluation_v42.md)).
- [x] **LXC Causal 6-Szenarien-Basislauf & Multi-Mode Nachtlauf:** Vollständige Ausführung über 6 Szenarien (S01, S02, S03, S07, S08, S11) und 4 Informationsmodi (`inside_view`, `realistic`, `gradeblind_oracle`, `blind`) ([`pytorch_lxc_causal_multimode_evaluation_v42.md`](../03_evaluations_and_benchmarks/pytorch_lxc_causal_multimode_evaluation_v42.md)).
- [x] **$2^4$-Ablationsstudie Keras vs. PyTorch:** Empirische Prüfung aller 16 Faktorkombinationen abgeschlossen ([`ablation_study_keras_vs_pytorch_evaluation.md`](../03_evaluations_and_benchmarks/ablation_study_keras_vs_pytorch_evaluation.md)).
- [x] **Vereinheitlichter Kausaler Ground-Truth Benchmark & KI-Policy-Targeting:** Direkter Abgleich aller 6 Kausalschätzer gegen die Parallelwelten A–H sowie Nachweis des $2{,}39\times$-Effizienzgewinns durch KI-gestütztes Targeting ([`causal_ground_truth_benchmark.md`](../03_evaluations_and_benchmarks/causal_ground_truth_benchmark.md)).
- [x] **Re-Run Kausale Mediation auf V4-Daten:** 4-Stufen-Prüfplan der Imai/Pearl-Mediationsanalyse ([`kausale_mediationsanalyse_v42.md`](../04_causal_and_simulation/kausale_mediationsanalyse_v42.md)).
- [x] **Submodul DeepLearning README geprüft:** GitHub-Link auf `DeepHSSurvial` korrigiert, historische Effekte ($HR \approx 0{,}37$) kontextualisiert und Emojis bereinigt.

---

## 📦 Infrastruktur, Containerisierung & Deployment

- [x] **Docker-Kapselung & Proxmox-Deployment:**
  - `Dockerfile` auf Basis von `python:3.12-slim` mit C++ Build-Tools, OpenMP und PyTorch CPU Wheels erstellt.
  - `docker-compose.yml` und schlanke `.dockerignore` (Ausschluss der 25+ GB Daten aus Build-Kontext) konfiguriert.
  - Vollständiger Deployment-Leitfaden für Proxmox VE (`features: nesting=1,keyctl=1`) in [`docs/06_misc/docker_proxmox_deployment_guide.md`](../06_misc/docker_proxmox_deployment_guide.md) dokumentiert.

---

## 🚀 Version 5 Roadmap & Nice-to-Have Backlog
- [x] **Audit & Spezifikation:** Dokumentation aller Leerstellen, Zombies und empirischen Kalibrierungsziele erstellt ([`config_audit_und_v5_roadmap.md`](../04_causal_and_simulation/config_audit_und_v5_roadmap.md)).
- [x] **Phase 1 (Config-Bereinigung):** Zombies entfernt (`gewicht_erwerb`, `gewicht_motivation_rauschen`, `gewicht_integration_rauschen`), alle 5 Szenario-Schalter (`overload_penalty_factor`, `support_kosten_faktor`, etc.) explizit in `CONFIG` aufgenommen.
- [x] **Phase 2 (Engine-Parametrisierung):** Alle 25+ vormals hartcodierten Konstanten aus `engine.py` in `CONFIG` parametrisiert, inklusive `get_v41_legacy_config()` für direkte Replikationsvergleiche.
- [x] **Phase 3 (Empirische Startverteilungen & Unit-Tests):**
  - Motivation & Soziale Integration: $\kappa = 9{,}0$ ($\sigma_{\text{total}} = 0{,}1637$, Behebung des V4.1-Varianzkollapses).
  - HZB-Note: $\kappa = 6{,}5$ als konfigurierbarer Parameter ($\mu = 2{,}40, \sigma = 0{,}55$).
  - Erwerbstätigkeit: Zero-Inflated Beta-Verteilung ($37{,}3\,\%$ bei $0\,\text{h}$, Median $15{,}0\,\text{h}$, $14{,}0\,\%$ bei $\ge 20\,\text{h}$) nach 22. DSW-Sozialerhebung.
  - Migrationshintergrund: Anpassung auf bundesweite DSW-Quote ($28\,\%$).
  - Geschlechterverteilung: Fachbereichsgenaue Matrizen pro Studiengang aus Destatis Fachserie 11 (`SG01`: $24\,\%$ w, `SG02`: $48\,\%$ w, `SG03`: $23\,\%$ w, `SG04`: $78\,\%$ w, `SG05`: $76\,\%$ w).
  - Abgesichert durch dedizierte Unit-Tests in [`tests/test_simulation_v5.py`](../../tests/test_simulation_v5.py).
- [x] **Phase 4 (V5-Generierung $N=50.000$ & Komplett-Benchmark aller Modelle):** Vollständiger Simulationslauf in separatem Verzeichnis (`data_v5_grid/S01_baseline`) und Re-Benchmarking aller >25 Kausal-, Survival-, Sequenz- und Regressionsmodelle (`outputs/S01_baseline_v5/`, [`modell_gegenueberstellung_v41_vs_v50.md`](../03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md)).
- [ ] **Nice-to-Have / Backlog (Gradeblind Oracle Exploration):** Theoretische Obergrenze der GPA-Vorhersage rein aus latenten DGP-Ressourcen ohne Noten.
- [ ] **Nice-to-Have / Backlog (Dynamische Trajektorien):** Modellierung des Studienverlaufs als Desillusions- und Entfremdungsprozess (Eccles & Wigfield; Heublein et al. 2017/2022).
- [ ] **Nice-to-Have / Backlog (Realism-Mode):** Stochastischer Peer-Graph pro Kohorte zur Abbildung von Lerngruppen-Synergien und Isolationsrisiken (Tinto-Netzwerkmodell).
- [ ] **Nice-to-Have / Backlog (MoE / Stacking Router & Parquet-Layout):** Optionales Ensembling kontrafaktischer Universen sowie Multi-Universe Parquet-Partitionierung.

