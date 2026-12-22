---
created: 2026-09-04
last_updated: 2026-12-22
status: abgeschlossen
tags: [projektentwicklung, legacy, evolution, v4.2, dgp-v5.1, v5.16, provenance]
---

# DeepSupport: Projektentwicklung & Methodische Evolution

**Erstellt:** September 2026 | **Aktualisiert:** Dezember 2026 (Stand **DGP V5.1 / Release `v5.16.0`**)
**Basis:** Gesamtprojekt inkl. Legacy-Submodule (`DE`, `DA`, `DL`) & `DGP V5.1`-Benchmark-Suite

> Dieses Dokument zeichnet die intellektuelle und technische Reise des Projekts von seinen Ursprüngen im Data-Engineering-Kurs bis zum konsolidierten Stand **DGP V5.1 (`v5.16.0`)** nach. Die Legacy-Phasen DE, DA und DL sind als Git-Submodule unter `legacy_projects/` vollständig erhalten und lesbar.

---

## Phase 1: Data Engineering (DE) — Das Fundament

### Zeitraum & Kontext
Die erste Phase entstand als Portfolio-/Modularbeit in einem Data-Engineering-Kurs, unter hohem Zeitdruck. Das zentrale Thema war von Beginn an die Frage, die das gesamte Projekt begleiten würde: *„Lassen sich die Wirkungen von Hochschul-Supportangeboten quantitativ nachweisen?"*

### Technologien & Architektur
Das Projekt realisierte einen vollständigen Data-Warehouse-Stack:
- **Operatives System (OLTP):** Relationales Datenmodell in 3. Normalform (3NF) mit T-SQL auf Microsoft SQL Server. Modellierte Entitäten: Studierende, Studiengänge, Module, Prüfungsleistungen, Veranstaltungen und fakultative Supportangebote.
- **Data Warehouse (ROLAP):** Star-Schema mit `dwh_Faktentabelle` (Grain: Modulabschluss pro Studierendem), drei Dimensionstabellen (`dwh_Student`, `dwh_Modul`, `dwh_Zeit`) und analytisch verdichteten Spalten wie `AnzSupp_01`, `AnzSupp_02`, `HasSupportParticipation`.
- **ETL-Pipeline:** Vier Stored Procedures (Full Load & Delta Load) mit Change-Tracking-Spalten.
- **DuckDB-Port:** Als nachträgliche Ergänzung entstand `run_duckdb_pipeline.py` — ein serverloser Python-Runner, der die gesamte Pipeline in-memory ausführt und die Architektur-Diskussion vorwegnimmt, die in V4 zentral wird.

### Erste analytische Ergebnisse
Aus den OLAP-Queries ergab sich ein erster Befund: Studierende mit Support-Teilnahme erzielten im Schnitt **ca. 0,45 Notenstufen** bessere Ergebnisse und hatten signifikant weniger Fehlversuche. Diese Zahl klang plausibel — aber schon die README des Submoduls enthält einen selbstkritischen Disclaimer: Der Entwurf hatte *„einen Foreign-Key-Fehler, uneinheitliche Zeitstempel und naive Joins"*.

### Charakteristik dieser Phase
Die DE-Phase ist ein Beweis solider handwerklicher Grundlagen (Datenbankdesign, ETL, OLAP), aber noch naiv bezüglich kausaler Interpretierbarkeit. Es fehlt jede Reflexion über den **Selektionsbias**: Ob Studierende mit besseren Ausgangsvoraussetzungen häufiger oder seltener Support nutzen, war noch keine Frage, die das System stellen konnte. Das Star-Schema mit `HasSupportParticipation` als aggregiertem Binär-Flag spiegelt eine konfundierte, nicht-zeitvariable Sicht auf das Problem wider.

---

## Phase 2: Data Analysis (DA) — Die Entdeckung des Paradoxons

### Zeitraum & Kontext
Die zweite Phase, entstanden im Rahmen eines Data-Analytics-Kurses, ist methodisch der erste wirkliche intellektuelle Sprung. Das Projekt greift das Datenbankmodell aus DE auf, fügt aber einen entscheidenden neuen Baustein hinzu: einen **dynamisch-stochastischen Studierendensimulator** (`GeneriereHSDS.py`).

### Der synthetische Weg — eine strategische Entscheidung
Das README des DA-Projekts enthält in der Datei `Warum_synthethisch.md` die Begründung, die die gesamte weitere Entwicklung prägt: Echte Hochschuldaten sind aus Datenschutzgründen (Stichwort DSGVO, Silos zwischen Prüfungsamt und LMS) schwer zugänglich. Die Entscheidung für synthetische Simulation war daher pragmatisch notwendig und methodisch vertretbar — aber sie erzeugt eine epistemische Grenze, die das Projekt bis heute begleitet.

### Methoden & Werkzeuge
- **Datengenerierung:** Kohortenweise Simulation (2015–2024), semesterbezogen, mit statischen Initialeigenschaften pro Studierendem (HZB-Note, Erstakademiker-Status, initiale Motivation, soziale Integration).
- **Analyse:** Deskriptive KPIs, **Kaplan-Meier-Überlebensschätzer**, **Log-Rank-Tests** und **Cox-Proportional-Hazards-Regression** zur Untersuchung der Studiendauer und des Abbruchrisikos.
- **Visualisierung:** Interaktive Dash-Dashboards.

### Die zentrale methodische Entdeckung
Das DA-Projekt dokumentiert in seiner eigenen README die bedeutsamste Entdeckung dieser Phase: **Das Fehlen des Time-Varying Confounding by Indication**. Zitat aus `README.md`:

> *„Was in dieser Version fehlt, ist das ursprünglich angedachte Time-Varying Confounding by Indication (ein reaktiver Mechanismus). In der Realität – und in späteren Überarbeitungen des Modells – führt beispielsweise ein nicht bestandenes Modul (Fehlversuch) im Semester zu einem Einbruch der Motivation und gleichzeitig zu einer stark erhöhten Wahrscheinlichkeit (+20 %), Supportangebote wahrzunehmen."*

Da dieser reaktive Mechanismus fehlt, ließ sich die positive Wirkung des Supports hier noch „künstlich leicht" nachweisen — ein Problem, das erst in der nächsten Phase vollständig sichtbar wird.

### Weitere methodische Grenzen
- Die **Proportional-Hazards-Annahme** der Cox-Regression wurde nicht geprüft (und ist vermutlich verletzt).
- Das Modell operiert noch mit einem **statischen Feature-Raum** (keine zeitvariablen Confounder).
- Die Analyse liefert demonstrative Ergebnisse, aber keinen empirischen Wirkungsnachweis für die Realität.

### Charakteristik dieser Phase
Die DA-Phase ist ehrlich, selbstkritisch und methodisch reflektiert — was die ausführliche Eigendiagnose in der README zeigt. Das Projekt hat gelernt, die richtigen Fragen zu stellen (Selektionsbias, Immortal-Time-Bias), kann sie aber mit dem damaligen Werkzeugkasten noch nicht vollständig beantworten. Die Basis für die nächste Entwicklungsstufe ist jedoch gelegt.

---

## Phase 3: Deep Learning (DL-Vorgänger) — Durchbruch und neue Fallen

### Zeitraum & Kontext
Die dritte Phase, das direkte Vorläuferprojekt im Kurs Deep Learning (Dozent: Dr. Bernd Ebenhoch), ist der radikale Methodensprung. Aus dem analytischen Projekt wird ein vollständig implementiertes Deep-Learning-Framework mit 13 Modellarchitekturen in vier methodischen Stufen.

### Die vier Modellstufen

**Stufe 0 — Statische Baselines:**  
Klassische ML-Modelle (Naive Bayes, Random Forest, SVM, Ridge Regression, Dense-MLPs). Diese zeigen erstmals das volle Ausmaß des **Dropout-Paradoxons**: Statische Modelle, die Support-Nutzung als Feature enthalten, schätzen fälschlicherweise eine Risikoerhöhung — Hazard Ratio > 1. Ein Studierender mit Support-Teilnahme *scheint* ein höheres Abbruchrisiko zu haben, weil er überwiegend dann Support sucht, wenn er ohnehin in Schwierigkeiten ist.

**Stufe 1 — Landmark Survival:**  
DeepSurv (Keras Cox-Partial-Likelihood) und Discrete-Time Logistic (DTL) Hazard — statische Survival-Modelle. Bestätigen das Paradoxon bei naiver Anwendung.

**Stufe 2 — Extended Panel Survival (Zeitveränderlich):**  
Der entscheidende methodische Durchbruch: Die Daten werden in **Person-Semester-Panels** (Counting-Process-Format) umgebaut. Jedes Semester wird separat als Beobachtungseinheit behandelt. Ergebnis: Das Dropout-Paradoxon ist aufgelöst. Das Extended Cox-Modell weist eine **Hazard Ratio von ≈ 0.37** aus — ein dramatischer Richtungswechsel.

**Stufe 3 — Sequenz-Survival (GRU, LSTM, Causal Masked Transformer):**  
Rekurrente Modelle, die die gesamte bisherige Geschichte eines Studierenden verarbeiten. Causal Masking mit Padding-Wert `-99.0` verhindert den Blick in die Zukunft. ROC-AUC erreicht bis zu **0.90**.

**Stufe 4 — Competing Risks (Dynamic DeepHit):**  
Multi-Task-Architektur mit Shared-GRU-Backbone und zwei Heads: Studienabbruch vs. erfolgreicher Abschluss als konkurrierende Risiken.

### Der kontrafaktische Ansatz als Vorstufe
Eine kontrafaktische Simulation trainiert jedes Modell zweimal: einmal mit und einmal ohne Support-Intervention. Ergebnis: eine mediane **Hazard Ratio von ≈ 0.88** (individuelle Risikosenkung ~12 %) — deutlich moderater als die 0.37 des parametrischen Extended Cox. Dies entlarvt das 0.37-Ergebnis als Artefakt, nicht als kausale Wahrheit.

### Neue Probleme, die entdeckt wurden
Das DL-Projekt enthält in seiner README einen klaren Disclaimer:
> *„Data Leakage: Es gab unbewusstes Future-Leakage in einigen Features (z. B. flossen post-hoc aggregierte Werte in frühe Semester). Uneinheitliche Features: Die Feature-Räume zwischen statischen Baselines und rekurrenten Modellen waren noch nicht strikt standardisiert."*

Außerdem: Die **drei DeepSurv-Varianten scheiterten** technisch — ROC-AUC-Werte von 0.46 bis 0.56 (kaum besser als Zufall) zeigen, dass der Breslow-Cox-Loss mit Keras-Netzwerken nicht zuverlässig konvergiert. Ein problematischer Befund, der im späteren Project-Review (August 2026) klar benannt wird.

### Charakteristik dieser Phase
Das DL-Vorgängerprojekt ist ambitioniert und produziert beeindruckende Ergebnisse (ROC-AUC 0.90, 13 Architekturen, kontrafaktische Simulation). Es ist aber auch das Projekt, in dem die tiefsten methodischen Fallen aufgedeckt werden: Leakage, uneinheitliche Feature-Räume, non-konvergierende Survival-Losses. Diese ehrliche Selbstkritik ist es, die den Übergang zur V4-Generation motiviert.

---

## Phase 4: DeepSupport V4.x — Methodische Reife & systematisches Benchmarking

### Zeitraum & Kontext
Das aktuelle Projekt (V4.0 bis V4.2, August–September 2026) ist keine Iteration — es ist eine vollständige Neuarchitektur auf Basis der gesammelten Erkenntnisse. Das zentrale Dokument [`02_Methodische_Evolution_und_Synthese.md`](../01_master_plans/02_Methodische_Evolution_und_Synthese.md) nennt es treffend eine „methodische Brücke" zwischen der Fragestellung der frühen Phasen und den High-End-Lösungen des aktuellen Systems.

### Das 8-Universen Counterfactual Framework
Der radikalste konzeptionelle Schritt ist die Einführung eines **deterministischen Paralleluniversen-Simulators**. $N=50.000$ Studierende werden mit identischen Charakteristika in acht parallelen Welten (A–H) simuliert:

| Universum | Konfiguration |
|:---|:---|
| **A (Baseline)** | Alle 3 Supportangebote aktiv (fachlich, überfachlich, psychosozial) |
| **B (Null-Support)** | Kein Support aktiv — reine kontrafaktische Vergleichswelt |
| **C–E** | Partieller Wegfall je eines Angebots (Ablation) |
| **F–H** | Isolierte Einzelwirkung je eines Angebots |

Dies erlaubt erstmals die **exakte Berechnung der kausalen Ground Truth**: Der Absolute Risk Reduction (ARR) lässt sich als Differenz zweier deterministisch konstruierter Welten ablesen, ohne Schätzfehler. In S01 (Baseline): Dropout A=29.2%, B=37.1% → **ARR = +7.95 pp, RR = 0.786, NNT = 12.6**.

### Systematische Sensitivitätsanalyse (S01–S15)
Das Master Sensitivity Grid variiert 15 Simulationsparameter in 15 Szenarien und liefert ein vollständiges Bild der Modell-Robustheit:
- **225 trainierte Modelle** (15 Szenarien × 3 Architekturen × 5 Feature-Modi)
- Untersuchte Dimensionen: Rauschen, Support-Wirkungsstärke, Notenboost, Zeitkosten, Überladungsstrafe, RCT-Selektionsmodus, Kombinations-Effekte

### Das modulare `deepsupport/` Package
Das V4-Refactoring überführt über 60 Monolith-Skripte in eine konsistente Package-Struktur:

```
src/deepsupport/
├── data_engine/      # aggregate.py, config.py, feature_builder.py
├── evaluation/       # metrics_logger.py, cross_scenario_engine.py,
│                     # completeness_auditor.py, mediation_analysis.py
│                     # causal/  (14 Counterfactual-Skripte)
├── models/           # 14 Modell-Implementierungen
├── runners/          # fast_suite.py, heavy_suite.py, grid_runner.py, master_suite.py
└── simulation/       # engine.py, ground_truth.py, sensitivity_grid.py
```

Die **Zero-Imputation-Policy** (`null` statt `0.0` für fehlende Metriken), konsequente I/O-Trennung (separate `data_root` und `output_root`), und DuckDB als Hochleistungs-Aggregations-Backend sind architektonische Grundprinzipien.

### Die Heavy Deep Suite (Exam-Level Transformer)
Parallel zum Grid-Run auf der Workstation läuft die Heavy Suite auf einem ausgelagerten Homeserver-Cluster:
- **Dual-Head Autoregressive GRU:** Simultane Next-Exam-Noten- und Bestehensvorhersage
- **Deep Autoregressive Transformer mit Sin/Cos Positional Encoding:** Überlegene Notenvorhersage ($R^2 = 0.70$ in S01, $R^2 = 0.86$ in S07)
- **Landmark Representation Learning:** Gefrorene Transformer-Embeddings nach 2 Semestern erklären bereits **76.5%** der Varianz der finalen Abschlussnote

### Wichtigste Kernergebnisse (empirisch verifiziert)
- Support reduziert das Dropout-Risiko kausal um **21.3%** (A vs. B, S01)
- **Selbstselektion schlägt RCT:** Bedarfsgesteuerte Zuweisung (S01) erzielt NNT=12.6 vs. zufällige RCT-Zuweisung (S11) NNT=22.5 — ein bildungsökonomisch zentraler Befund
- **Exam-GRU übertrifft Semester-Modelle dramatisch:** ROC-AUC bis 0.91 (vs. ~0.82 der Semester-Modelle)
- **Transformer > GRU** bei Notenvorhersage konsistent über alle Rausch-Niveaus (+0.08 bis +0.25 $R^2$)

---

## Übergänge & die roten methodischen Fäden

### Faden 1: Vom Nachweis zum Paradoxon zur Auflösung
```
DE:  0.45 Notenboost (naiv, konfundiert)
↓
DA:  Cox HR < 1.0 (aber PH verletzt, statischer Confounder)
↓
DL:  HR > 1 (Paradoxon) → HR 0.37 (Leakage) → HR 0.88 (kontrafaktisch)
↓
V4:  ARR = +7.95 pp (Ground Truth aus 8 Parallelwelten, zero Schätzfehler)
```

### Faden 2: Die Architektur-Evolution
```
DE:  T-SQL Stored Procedures → DuckDB-Port (Vorschau)
↓
DA:  Pandas-Notebooks, Matplotlib, Dash
↓
DL:  60+ monolithische Skripte, manuelle Feature-Konstruktion, CSV-Chaos
↓
V4:  deepsupport/ Package, DuckDB-Backend, modulare Evaluatoren, Git-Submodule
```

### Faden 3: Feature-Integrität und Leakage-Kontrolle
Eines der tiefsten Lernfelder war die schrittweise Erkenntnis, wann eine Variable *Leakage* verursacht:
- **DA:** Kein explizites Leakage-Bewusstsein (statische Features)
- **DL:** Unbewusstes Future-Leakage entdeckt (post-hoc aggregierte Werte in frühen Semestern)
- **V4:** Striktes Causal Masking (`-99.0` Padding), `cp_cum_prev` statt `cp_rueckstand`, 5-Modi-Feature-Builder, Oracle-Modi als kontrollierter Information-Lift-Test

### Faden 4: Competing Risks & Granularität
```
DA:  Binäres Dropout (ja/nein)
↓
DL:  Competing Risks (Dropout vs. Abschluss) via Dynamic DeepHit
↓
V4:  4-Klassen Landmark-Prognose (Absolviert / Abbruch Freiwillig / Exma Zwang / Zeitüberschreitung)
     + Exam-Level-Sequenzen (40 Prüfungsschritte)
     + Next-Exam-Note als kontinuierliches Ziel (MSE-Regression)
↓
V5:  10 synchronisierte Parallel- & Verzweigungswelten (A–H + Welt I + Welt B_t2)
     + Multi-Seed ADEMP (R=50 / R=20), Falsifikationswelten (S00 Null, S17 Schaden) & Encouragement-IV
     + Maschinenprüfbare Zahlen-Provenienz (@prov) & semantische Vergleichsverträge
```

---

## Phase 5: DGP V5.0 / V5.2 — Kausale Kontrollwelten, Policy-Stresstests & Revisionsfeste Provenienz (Oktober – Dezember 2026)

### Zeitraum & Kontext
Nach Abschluss der PyTorch-Portierung und des numerischen Refactorings (Breslow Log-Sum-Exp, Counting-Process-Links-Trunkierung, Liang-Zeger-Cluster-Inferenz) folgte der Übergang von einer breit gefächerten Modell-Exploration zu einem **methodisch streng kontrollierten Kausal- und Entscheidungs-Benchmark** unter **DGP V5.0**.

### Zentrale Weiterentwicklungen in Phase 5
1. **Empirisch rekalibrierter Simulator DGP V5.0 & explizite 3-Kanal-Kausaltopologie:**
   - Behebung des früheren Motivations-Varianzkollapses ($\kappa_{\text{Motivation}}: 20{,}0 \to 9{,}0$), Einführung einer Zero-Inflated-Beta-Erwerbstätigkeitsverteilung nach 22. DSW-Sozialerhebung sowie fachbereichsspezifischer Geschlechterquoten nach Destatis.
   - Herausarbeitung der asymmetrischen Rückkopplungsstruktur der drei Förderkanäle ([`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](../04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md)): Während `fachlich` indirekt über beobachtbare Prüfungsnoten wirkt und `ueberfachlich` in einer Rückkopplungsschleife zwischen latenter Motivation und Prüfungserfolg steht, wirkt `psychosozial` über soziale Integration, die ohne Support einem exogenen Random Walk ohne Noten-Proxy folgt.
2. **Erweiterung auf 10 Parallelwelten (`Welt I` & `Welt B_t2`), Falsifikation & Encouragement-IV:**
   - **`Welt I`** trennt im `16 × 10`-Sensitivitätsgitter (`8.000.000` Trajektorien) den Effekt zufälliger Vergabe gleichen Volumens vom Sortiergewinn bedarfsgetriebener Selbstselektion.
   - **`Welt B_t2`** ermöglicht eine zeitechte Förderplatzvergabe nach Semester 2 ohne *Immortal-Time-Bias*, ergänzt um gezielte **Stresstests** (*Wann schlägt eine einfache 2-Variablen-Regel komplexe Uplift-Modelle?*), scharfe Null- und Schadenswelten (`S00_placebo_null`, `S17_harmful_overload`) sowie eine **Instrumentvariablen-Brücke (`Z -> A -> Y`)** für unbeobachtet konfundierte Beratung.
3. **Starke tabellarische Gegenmodelle (`XGBoost` / `HistGBDT`) & Ceteris-Paribus-Ablation (`R0–R11`):**
   - Durchgängige Gegenüberstellung von linearen Modellen, GBDT/XGBoost und 3D-Sequenznetzen (Keras 3 & PyTorch 2.x) auf identischen kanonischen Studierenden-Splits (`split_ids_seed42.json`) sowie gezielte Teil-Ablation mit exakt gepaarten Framework-Zwillingen.
4. **Automatisierte Qualitäts- & Vertragsprüfung (`AP 0` & `AP 8`):**
   - Vollständige Ablösung händisch gepflegter Ergebnistabellen durch deterministisches JSON-Rendering (`render_v5_reports.py`), `provenance_auditor.py --strict`, `prose_auditor.py --strict`, semantische Vergleichsverträge (`tests/test_comparison_contracts.py` — keine `bias`/`coverage`-Ausweisung bei abweichender Zielgröße) und GitHub-Actions-CI ohne Git-LFS (`.github/workflows/ci.yml`).

---

## Phase 6: DGP V5.1 (`v5.5` – `v5.11`) — SplitMix64-Synchronisation, Competing-Risk-Kalibrierung, Fairness-Tuning & Studierendenzeit als knappe Ressource (Dezember 2026)

### Zeitraum & Kontext
Durch eine Serie unabhängiger statischer Code- und Methoden-Reviews (`Reviews #3–#9`, `AP 9` – `AP 16`) sowie gezielte eigene Methodik-Hinterfragungen (`AP 13` & `AP 17`) wurde das System von `DGP V5.0` auf den durchgängig verifizierten Stand **`DGP V5.1` (`Release v5.11.0`)** gehoben.

### Zentrale Weiterentwicklungen in Phase 6
1. **Welt-invariante SplitMix64-CRN-Synchronisation & Leckage-Elimination (`AP 10` / `DGP V5.1`):**
   - Umstellung aller Semesterentscheidungen auf 64-Bit-`SplitMix64`-*Common Random Numbers* je `(Student, Fachsemester, Slot)`, Beseitigung des fachlichen First-Gen-Phantom-Bonus (`Welt I/A` Volumenverhältnis `~1,00`), konsistente Drittversuchs-Exmatrikulation inkl. Bachelorarbeit und strikte Prä-Semester-Verzögerung (`< t`) aller Panel- und Sequenzmerkmale.
2. **Drei-Zustands-Endpunktvertrag, Ex-ante-Obergrenzen & harte IV-/Config-Verträge (`AP 11`, `AP 14`, `AP 15`, `AP 16`):**
   - Disjunkte Endpunktzerlegung am Horizont Semester 16 (`abschluss` + `beobachteter_abbruch` + `aktiv_am_horizont` = $N$, primärer Endpunkt `y_noncompletion_h16` neben `y_observed_dropout`), Trennung der erreichbaren **Ex-ante-Zustands-Obergrenze** (`K = 20` Post-$t_0$-Replikate) von der Ex-post-Voraussicht, vierte IV-Gegenwelt `world_direct_only` (`R = 100`) samt HC1-Anderson-Rubin-Konfidenzmengen, harter `KeyError`-Config-Vertrag (`validate_sim_config_keys`), Trennung prospektiver vs. retrospektiver Stundenbudgets (`allocation.py`), `DIRECTION_MISMATCH`-Gate und realer `markdown-it-py`-GFM-Tabellentest in der CI.
   - Systematische Falsifikation der Allokationsregeln über den vorregistrierten 7-Regime-Stresstest (`R = 20`) sowie die zweidimensionale **16-Zellen-Entscheidungskarte** (`Prüfungsrauschen × Kanal-Mix`, `160` Läufe auf `PythonLXC` mit `git_dirty_code = false`).
3. **Competing-Risk `Aalen-Johansen CIF`, Learning-Curve-Telemetrie & faires `XGBoost`-vs.-`Exam-GRU`-Tuning (`AP 12`, `AP 13`, `AP 15.6`):**
   - Auflösung der historischen `DeepSurv`-Fehlkalibrierung durch explizite Modellierung des Studienabschlusses als konkurrierendes Risiko ([`deepsurv_kalibrierung_competing_risks_und_pycox.md`](../04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md)).
   - Diagnose und Behebung des früheren `Exam-GRU`-Untertrainings (`224` Steps -> kalibriertes Rezept mit Prior-Logit-Bias und `exam_step_k`) sowie symmetrisches 36-Konfigurationen-Validierungs-Tuning für `Exam-Panel XGBoost` über `R = 20` gepaarte Seeds (`ROC-AUC`-Gleichstand, konsistenter `Exam-GRU`-Vorsprung in `PR-AUC` und `BSS`).
4. **Studierendenzeit als knappe Ressource & DSGVO-Sichtbarkeitsleiter (`AP 17`):**
   - Ergänzung der institutionellen Platzknappheit um den offenen Angebotszugang unter knapper Studierendenzeit: Hash-invarianter Export der individuellen Modulabwurf- und Overload-Telemetrie, 3-Stufen-Vorhersagbarkeitsprüfung von Rettung vs. Zeitüberlastungs-Schaden (**`realistic`/DSGVO ohne `erwerbstaetigkeit_std`** vs. **`standard`** vs. **`oracle`** mit `hidden_zeit_puffer`) und Multi-Seed-Evaluation zeitbewusster proaktiver Empfehlungs-Policies ohne Platzdeckelung.
5. **Review #10-Konsolidierung, `K`-Konvergenz, einheitliche `R = 50`-Startseite & prospektive Stundenbudget-Multi-Seed-Studie (`AP 18` / `v5.12.0`):**
   - Auflösung der scheinbaren Ex-ante-Obergrenzen-Überschreitung bei `20 %` Budget (`oracle_features_paired_learner` vs. endliche `K = 12`-Monte-Carlo-Quantisierung) durch exakte `K ∈ {12, 20, 50, 100}`-Konvergenzprüfung, Vereinheitlichung der Policy-Haupttabelle und Budget-SVG auf eine einzige `R = 50`-Seed-Basis (`policy_R50_summary.json` inkl. Stundenbilanz), dynamische Korrektur der 16-Szenarien-Spannweite (`S02` bis `S03`), `NaN`/`inf`-Absicherung in `allocation.py`, Aktivierung der kompakten Schaufenster-`README.md` (`readme_renderer.py`) sowie Multi-Seed-Evaluation prospektiver Stundenbudgets (`R = 20`).
6. **Review #11-Härtung, Clean-Commit-Referenzlauf (`git_dirty: false`), 2-Minuten-Vertrauensspur & `0/1-Knapsack`-Zerlegung (`AP 19` / `v5.13.0`):**
   - Strenge Masken-/Outcome-/Stunden-Validierung und strikter Budgetvertrag (`budget_tol=0.0`, stetiges Nullbudget) in `allocation.py`, Missingness-/Typ-Vertrag in `alignment.py`, Wegfall des mehrdeutigen Top-Level-Alias `dropout_rates` zugunsten verifizierter `endpoint_counting_identities`, kanonischer Clean-Commit-Referenzlauf (`6ee46a4`, `git_dirty: false`, `max_abs_diff = 0,0`), 2-Minuten-Vertrauensspur (`VERIFICATION_WALKTHROUGH.md`) sowie `R = 20`-Zerlegung von Greedy vs. exakter HiGHS-`0/1-Knapsack`-Optimierung und Kosten-Fehlschätzungs-Stresstest.
7. **Review #12-Ausbau, UCI-Realdaten-Anker, E-Values, Fairness, 16-Sem.-g-Formula & statische GitHub-Pages-Website (`AP 20` / `v5.14.0`):**
   - Strenger Knapsack-Solver-Optimalitätsvertrag (`mip_rel_gap=0.0`, `proven_optimal`), Entfernung des IV-Alias `y_dropout`, `CLAIM_WITHOUT_INTERVAL`-Prosa-Gate, Greenland-&-Robins-Terminologie (`immune`/`helped`/`doomed`/`hurt`), „Eingebaut vs. Emergent“-Tabelle, drei neue deterministische SVGs, externer UCI-Realdaten-Anker (`N = 4.424`, CC BY 4.0), E-Value- vs. Bounding-Faktor-Diagnose auf `psychosozial`, Subgruppen-Fairness-Audit (`erstakademiker`, `migrationshintergrund`, `R = 20`), parametrische 16-Semester-g-Formula auf dem exakten `Welt A/B`-Estimand, statische GitHub-Pages-Erklärseite (`docs/site/index.html`) sowie umfassende Repo-Hygiene (`outputs/_archive/`, zweckbenannte `scripts/`).
8. **Review #13-Architektur, eine Ergebniswahrheit (`results_registry.json`), geführter Ergebnisexplorer & Kapazitäts-Crowding (`AP 21` / `v5.15.0`):**
   - Reparatur des Knapsack-Strict-Modus in `allocation.py` (einmalige Neulösung mit verschärfter Kapazität statt stiller Reparatur; differenzierter `optimality_status` mit `optimal`, `optimal_within_requested_gap`, `feasible_repaired`; `280/280` bewiesen optimal ohne Reparatur), kanonische Schlüsselnamen ohne Alt-Aliasse (`AP 21.2`), einheitliches `[dev]`-Onboarding (`AP 21.3`), zentrales geprüftes Ergebnisregister `docs/site/results_registry.json` als einzige Wahrheitsquelle für zwei neue SVGs (`worlds_branching_timeline_v51.svg` & `individual_effect_2x2_v51.svg`) und den komplett umgebauten geführten 3-Ansichten-Ergebnisexplorer (`docs/site/index.html`: Beobachter-Sicht-Schalter, skalengetrennte `RR`- vs. `HR`-Adjustierungsleiter, Differenz zur 2-Variablen-Regel mit Mittelwert-KI- vs. Kohorten-Quantil-Umschalter), `ENDPOINT_TERM_MISMATCH`-Prosa-Gate, Freigabe-Entwurf für das 3-Pfade-README (`DE`/`EN`), Faktenblatt für die eigene `Welt B_t2`-Fallstudie sowie der Hash-invariante Opt-in-Schalter `crowding_efficacy_factor` samt `PythonLXC`-Runner (`AP 21.9`).
9. **Review #14-Ausbau: 4-Ansichten-Explorer, Bildergeschichten-`README` (`DE`/`EN`), Colab, Off-Policy Evaluation & OULAD-Längsschnitt-Anker (`AP 22` / `v5.16.0`):**
   - Exaktes ungerundetes prospektives Stundenbudget, durchgängige bit-identische `SeedSequence`-Migration (`spawn_simulation_rng`), Abhängigkeitsbereinigung (Wegfall von `requirements.txt` & `[dashboard]`), blockierendes `ruff`-CI-Gate (inkl. `grid_runner.py`-Fix) und thematische Umbenennung aller 10 Review-Testdateien (`tests/README.md`).
   - Ausbau des Ergebnisexplorers auf vier Ansichten (`docs/site/index.html` + `results_registry.js`-Doppelklick-Spiegel, `140` geprüfte Kennzahlen): neue Ansicht 4 *„Eine Person, zwei Welten“* (`STUD001474` *Helped*, `STUD036243` *Hurt*, `STUD006064` *Doomed*), Risikogruppen-Überlebenskurven (`naive` vs. `CIF`), naive Cox-Selektionsfalle und `OPE`-Drill-down; Live-Schaltung des zugänglichen Bildergeschichten-`README.md` + gleichwertigem `README_EN.md` (mit offenem Mensch-KI-Transparenzhinweis ganz oben) sowie 3-Minuten-Colab-Quickstart (`notebooks/deepsupport_quickstart.ipynb`).
   - Zwei neue Methoden-Benchmarks: **Off-Policy Evaluation ohne Parallelwelten (`AP 22.6`, `R = 20`)** zeigt quantitativ das Scheitern von Beobachtungs-OPE (`5,65` statt wahr `12,98 / 1.000`, Überdeckung `35 %`) gegenüber unverzerrtem `50/50`-Pilot-`DR-OPE` (`12,57`, Überdeckung `100 %`, `66,3 %` Varianzreduktion vs. `IPW`); der **OULAD-Längsschnitt-Realdaten-Anker (`AP 22.7`, `N = 26.361`, CC BY 4.0)** bestätigt auch auf realen wöchentlichen Klick- und Prüfungsverläufen, dass tabellarische Bäume (`XGBoost`: `0,8424` / notenblind `0,8117`) mit einem 2-Layer-`PyTorch Weekly GRU` (`0,8393` / `0,8047`) mindestens gleichauf liegen.

---

## Offene Fäden & Ausblick (Stand Dezember 2026)

Nachdem die früheren offenen Punkte aus V4.2 (5 OOP-Evaluatoren, PyTorch/PyCox-Portierung, 11-Tabellen-ERD, Multi-Seed-Validierung und Policy-Targeting) vollständig umgesetzt wurden, verbleiben bewusst klar abgegrenzte Forschungsrichtungen:

### 1. Empirische Validierung kausaler & Allokations-Effekte an realen Hochschuldaten (Priorität: Langfristig, zentral)
Sowohl der statische UCI-Realdaten-Anker (`AP 20.14`, `N = 4.424`) als auch der longitudinale OULAD-Sequenz-Anker (`AP 22.7`, `N = 26.361` aktive Belegungen am Tag-60-Landmark) bestätigen die Prognose-, Kalibrierungs- und Tabellen-vs.-Sequenz-Befunde auf realen Hochschuldaten, enthalten jedoch keine dokumentierten Förderangebote. Ob reale Selbstselektions- und Wirkungsprozesse den hier modellierten Parametern folgen, lässt sich ausschließlich an echten Interventions- oder Encouragement-Kohorten mit zufälligen Beratungseinladungen $Z_i$ (bzw. einem `50/50`-Evaluationspiloten für `DR-OPE`) prüfen.

### 2. Netzwerk- & Desillusionierungs-Dynamik im Simulator (Optionales Forschungs-Backlog)
Erweiterung des individuellen Random Walks der sozialen Integration um explizite Kohorten-/Lerngruppen-Graphen (Tinto-Netzwerkmodell) sowie kontinuierliche Erwartungs-Wert-Dynamiken nach Eccles & Wigfield.

### 3. Weiterentwicklung der interaktiven Erklärseite & Kurzpaper-Veröffentlichung
Mit `docs/site/index.html` (`AP 20.10`) steht die statische GitHub-Pages-Erklärseite bereit; der nächste Schritt ist die redaktionelle Eigenbearbeitung des 6–8-seitigen Kurzpapers auf Basis des `AP 20.15`-Gliederungs- und Tabellenplans.

---

## Verwandte Dokumente

| Dokument | Bezug |
|:---|:---|
| [2-Minuten-Vertrauensspur (`VERIFICATION_WALKTHROUGH.md`)](../VERIFICATION_WALKTHROUGH.md) | Nachvollziehbarer 6-Schritte-Prüfpfad von der Forschungsfrage über Code und sauberes Manifest (`git_dirty: false`) bis zur JSON-Zählidentität |
| [Master-Synopse DGP V5.1](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Aktuelle Gesamtsynopse über alle 10 Welten, Multi-Seed-Studien, GBDT vs. DL, 16-Zellen-Entscheidungskarte, Studierendenzeit-Knappheit (`AP 17`) & Knapsack-Zerlegung (`AP 19`) |
| [DeepSurv, Competing Risks (`CIF`) & `PyCox`](../04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md) | Mathematische Erklärung der `Aalen-Johansen CIF`-Kalibrierung und Einordnung von `PyCox` |
| [Kausalarchitektur & Rückkopplungslogik DGP V5.1](../04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Strukturelle Rolle und Rückkopplung der drei Förderkanäle im Simulator |
| [Revisions-Berichtsheft Zahlen & Prosa](../03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Dokumentierte Zahlen-Provenienz- und Prosa-Qualitätsprüfung (`AP 0` – `AP 19`) |
| [Executive Summary (EN)](../EXECUTIVE_SUMMARY_EN.md) | Zweiseitige englischsprachige Projektzusammenfassung |
| [Konversationsprotokoll Dez. 2026 (`V5.15` / `AP 21`)](../07_conversation_logs/2026_12_21_V515_AP21_Review13_Registry_Explorer_and_Crowding.md) | Entwicklungsprotokoll zu Review #13: Knapsack-Strict-Fix, zentrales Ergebnisregister, 3-Ansichten-Explorer, 2 neue SVGs & Kapazitäts-Crowding-Vorbereitung |
| [Konversationsprotokoll Dez. 2026 (`V5.12`–`V5.14`)](../07_conversation_logs/2026_12_19_V512_to_V514_Reviews10to12_UCI_Pages_and_Extensions.md) | Vollständiges Entwicklungsprotokoll von `AP 18` bis `AP 20` inkl. Knapsack, UCI-Realdaten-Anker, E-Values, Fairness, g-Formula & GitHub Pages |
| [Konversationsprotokoll Dez. 2026 (`V5.8`–`V5.11`)](../07_conversation_logs/2026_12_15_V58_to_V511_Reviews7to9_LearningCurves_StudentTime_and_README.md) | Vollständiges Entwicklungsprotokoll von `AP 13` bis `AP 17` inkl. Review-Härtungen und konzeptionellen Präzisierungen |
| [Konversationsprotokoll Dez. 2026 (V5.2)](../07_conversation_logs/2026_12_07_V52_Master_Audit_Multiseed_Grid_and_Review_Hardening.md) | Entwicklungsprotokoll der V5.2-Konsolidierung & frühen Review-Härtung |
| [DeepSupport_Kritische_Bewertung.md (Archiv)](DeepSupport_Kritische_Bewertung.md) | Historische Bewertung aus der V4.2-Entwicklungsphase |
| [Legacy: Data Engineering README](../../legacy_projects/DataEngineering/README.md) | Phase 1: 3NF-Schema, ETL, DuckDB |
| [Legacy: Data Analysis README](../../legacy_projects/DataAnalysis/README.md) | Phase 2: Selbstkritische DA mit Time-Varying-Confounding-Problem |
| [Legacy: Deep Learning README](../../legacy_projects/DeepLearning/README.md) | Phase 3: 4-stufige Modellhierarchie, Data-Leakage-Warnung |
