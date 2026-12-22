# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.
Das Format basiert auf [Keep a Changelog](https://keepachangelog.com/de/1.0.0/).

## [V5.16.0 KI-gestütztes Code-/Methoden-Review #14 (`AP 22`): 4-Ansichten-Explorer (*„Eine Person, zwei Welten“* & lokaler Doppelklick), Bildergeschichten-`README.md` + `README_EN.md`, Colab-Quickstart, Off-Policy Evaluation (`R = 20`), OULAD-Längsschnitt-Anker (`N = 26.361`), `SeedSequence`-Migration & thematische Tests] - 2026-12-22
### Added
- **Off-Policy Evaluation ohne Parallelwelten (`AP 22.6` in `scripts/bench_off_policy_evaluation.py`, `outputs/off_policy_evaluation_v51/`, `docs/assets/off_policy_evaluation_v51.svg`):**
  - Multi-Seed-Studie (`R = 20` Kohorten à `N = 20.000`, Ø `7.391` aktive Teststudierende nach Semester 2) prüft `IPW`, `SNIPS`, `Direct Method (DM)` und `Cross-Fitted DR-OPE` unter realer Beobachtbarkeit (nur ein beobachteter Ausgang je Person): Beobachtungs-`DR-OPE` (`Welt A`) unterschätzt den wahren `10 %`-Policy-Wert systematisch (`DR-AIPW`: `5,65` statt wahr `12,98 / 1.000`, `95 %-Überdeckung = 35 %`, Spearman-`ρ = 0,230`); ein realistischer `50/50`-Evaluationspilot macht `Pilot DR-OPE` praktisch unverzerrt (`12,57`, Überdeckung `100 %`, Spearman-`ρ = 0,655` bei `10 %` und `0,825` bei `20 %`) und senkt die Schätzvarianz gegenüber reinem `IPW` um **`66,3 %`** (`10 %`) bzw. **`67,5 %`** (`20 %`).
- **Längsschnitt-Realdaten-Anker auf Open University Learning Analytics (`OULAD`, CC BY 4.0, `AP 22.7` in `scripts/bench_oulad_real_sequence_anchor.py`, `outputs/oulad_real_sequence_anchor/`):**
  - Leckagefreier 5-Fold-`StratifiedGroupKFold` (gruppiert nach `id_student`, Landmark Tag `<= 60`, `N = 26.361` aktive Kursbelegungen von `23.985` eindeutigen Studierenden aus `32.593` Rohbelegungen, Nicht-Abschlussrate `41,64 %`) vergleicht `2-Var.-Regel`, `Logistische Regression`, `HistGBDT`, `XGBoost` und `PyTorch Weekly GRU` (10-Wochen-VLE-Klick- & Abgabesequenz) sowohl mit Noten (`XGBoost` `ROC-AUC = 0,8424`, `BSS = 0,3634` vs. `PyTorch Weekly GRU` `0,8393`, `BSS = 0,3569`, `2-Var.` `0,7821`) als auch notenblind (`XGBoost` `0,8117` vs. `GRU` `0,8047`).
- **Ausbau zum 4-Ansichten-Ergebnisexplorer mit lokalem Doppelklick (`AP 22.3` in `scripts/build_explorer_trajectories_and_survival.py`, `scripts/build_results_registry.py`, `scripts/build_static_site.py`, `docs/site/`):**
  - Neues zentrales Ergebnisregister (`140` maschinell geprüfte Kennzahlen in `docs/site/results_registry.json`) plus `docs/site/results_registry.js`-Spiegel, damit `docs/site/index.html` ohne lokalen Webserver direkt per Doppelklick (`file://`) lädt.
  - Neue **Ansicht 4 (*„Eine Person, zwei Welten“*)** zeigt drei reale Personenverläufe aus `S01_baseline_v51` (`STUD001474` *Helped*, `STUD036243` *Hurt* mit 5 Modulabwürfen, `STUD006064` *Doomed* `+2 Sem.`) Semester für Semester parallel in `Welt B` vs. `Welt A`; Ansicht 1 ergänzt Risikogruppen-Überlebenskurven (`naive` vs. `Aalen-Johansen CIF`) und die `OULAD`-Sequenztabelle; Ansicht 2 ergänzt die naive Cox-Selektionsfalle; Ansicht 3 integriert den `OPE`-Drill-down.
- **Bildergeschichten-`README.md` (DE) + gleichwertiges `README_EN.md` (EN) (`AP 22.4` in `readme_renderer.py`) & Google-Colab-Quickstart (`AP 22.5` in `notebooks/deepsupport_quickstart.ipynb`):**
  - Direkt live geschaltet mit auffälligen Live-Explorer- und Colab-Buttons, offenem Mensch-KI-Transparenzhinweis ganz oben, 3-Kanal-Mermaid-Wirkdiagramm, eingebundenen SVGs, 10-Begriffe-Glossar, 0 internen `AP`-Nummern im Fließtext und strengem `@prov`-/`prose`-CI-Audit auch für `README_EN.md`.
- **Thematische Test-Umbenennung (`tests/README.md`) & Vertragstests (`tests/test_off_policy_evaluation_and_trajectories.py`):**
  - Alle 10 früheren `test_ap*`/`test_review*`-Dateien nach Thema/Funktion umbenannt und in `tests/README.md` (22 Suiten) inventarisiert; neue Vertragstests sichern u. a. exaktes ungerundetes Stundenbudget, erschöpfende CRC32-Schlüsselprüfung, `SeedSequence`-Bit-Identität, Dark-Mode-SVG-Hintergründe, `results_registry.js`-Spiegelung, OPE-/OULAD-Artefakte und Colab-Notebook ab.

### Changed & Fixed
- **Exaktes prospektives Stundenbudget & bit-identische `SeedSequence`-Migration (`AP 22.1` in `allocation.py`, `engine.py`, `iv_encouragement.py`, `sensitivity_grid.py`, `run_multiseed_causal_validation.py`, `run_overnight_extensions_v5.py`, `bench_exante_k_and_hour_budget.py`):**
  - `compute_prospective_hour_budget()` entfernt die vorzeitige 2-Nachkommastellen-Rundung; sämtliche `population_seed + 100`-Ableitungen wurden durch `spawn_simulation_rng()` (`numpy.random.SeedSequence([population_seed, 1])`) abgelöst (100 % bit-identisch zu `DGP V5.1`, `FROZEN_CONFIG_SHA256` unverändert).
- **Abhängigkeits-Hygiene & blockierendes `ruff`-CI-Gate (`AP 22.2` in `pyproject.toml`, `Dockerfile`, `.github/workflows/ci.yml`, `grid_runner.py`):**
  - Redundante `requirements.txt` und ungenutztes `[dashboard]`-Extra entfernt; `Dockerfile` installiert direkt aus `pyproject.toml`; `ruff check src tests` (`E9, F63, F7, F82`) läuft nun blockierend im `core-contracts`-Job (dabei fehlenden `List`-Import in `grid_runner.py` behoben); `LIMITATIONEN_FUTURE_WORK.md` ergänzt die Zeile *„Tabellenbäume ≈ Sequenzmodelle“* in der *Eingebaut vs. Emergent*-Tabelle.

## [V5.15.0 KI-gestütztes Code-/Methoden-Review #13 (`AP 21`): Knapsack-Strict-Vertrag (`280/280 optimal`), Zentrales Ergebnisregister (`results_registry.json`), 2 neue Kern-SVGs, Geführter 3-Ansichten-Explorer, `ENDPOINT_TERM_MISMATCH`-Gate & Opt-in-Kapazitäts-Crowding] - 2026-12-21
### Added
- **Zentrales, maschinell geprüftes Ergebnisregister (`AP 21.4` in `scripts/build_results_registry.py` -> `docs/site/results_registry.json`):**
  - Einzige kanonische Datenquelle (`119` geprüfte Kennzahlen via `resolve_json_keypath`) mit vollständigen Estimand-Metadaten (`question`, `population`, `decision_time`, `intervention`, `comparison`, `endpoint`, `unit`, `uncertainty_type`, `n_seeds`, `artifact_path`, `json_keypath`, `what_not_to_conclude`) sowie explizit dokumentierter Übersetzungstabelle für die eingefrorenen Alt-Strata-Schlüssel des Clean-Commit-Referenzlaufs `S01_baseline_v51` (`6ee46a4`). Das frühere Zweit-Bundle `docs/site/data.json` wurde vollständig entfernt.
- **Zwei neue deterministische Kern-SVGs aus dem Register (`AP 21.5` in `src/deepsupport/evaluation/svg_charts.py`):**
  - `docs/assets/worlds_branching_timeline_v51.svg`: Vereinfachte Startgrafik auf die drei Kernwelten `Welt B`, `Welt A` und `Welt B_t2` mit den zwei zentralen Vergleichen (ab Studienbeginn vs. Verzweigung nach Semester 2).
  - `docs/assets/individual_effect_2x2_v51.svg`: 2×2-Wirkungsmatrix (`+3.940` *Helped*, `48` *Hurt*, Netto `+3.892` = `+7,78 pp`, beobachteter Abbruch `+7,67 pp`, Verweildauer-Paradoxon `+0,23` vs. `−0,39 Sem.`) direkt neben der ausgegrauten Beobachter-Sicht.
- **Geführter 3-Ansichten-Ergebnisexplorer (`AP 21.7` in `scripts/build_static_site.py` -> `docs/site/index.html`, `.github/workflows/pages.yml`):**
  - Liest ausschließlich aus `results_registry.json`; strukturiert nach den drei Leitfragen (*Risiko · Wirkung · Vergabe*) mit interaktiver 2×2-Beobachter-Umschaltung, streng skalengetrennter Adjustierungsleiter (`RR`-Panel vs. `HR`-Panel ohne Achsenmischung), Differenz zur 2-Variablen-Regel mit diskreten Budget-Buttons (`5/10/15/20 %`), Kopfzahl (`R = 50`) vs. Stunden (`R = 20`), Unsicherheits-Umschalter (*Mittelwert-KI* vs. *Kohorten-Quantile `p2,5–p97,5`*), zugänglichen Wertetabellen, aufklappbarem Register-Nachweis und *„Was darf ich daraus nicht schließen?“*-Boxen.
- **Terminologie-Gate `ENDPOINT_TERM_MISMATCH` (`AP 21.6` in `prose_auditor.py`) & Vertragstests (`tests/test_ap21_review13_contracts.py`):**
  - Meldet unscharfe Endpunkt- oder Interventionsbegriffe gegen inline `@prov`-Schlüssel (`Abbruchquote` auf `noncompletion_rates_h16`, `Nicht-Abschlussquote` auf `observed_dropout_rates`, `reiner Teilnahmeeffekt` auf Angebotsregimes) sowie einen Quelltext-Guard gegen Alt-Aliasse (`always_dropouts`, `rescued_compliers`, `harmed_defiers`, `dropout_rates`) in Quickstart, Website und neuen SVGs.
- **Opt-in-Kapazitäts-Crowding-Erweiterung & abgeschlossener `PythonLXC`-Lauf (`AP 21.9` in `config.py`, `engine.py`, `scripts/bench_capacity_crowding_lxc.py`, `outputs/capacity_crowding_v51/`, `docs/assets/capacity_crowding_v51.svg`):**
  - Hash-invariante Laufzeitschalter `crowding_efficacy_factor` und `crowding_after_fachsem` in `ALLOWED_SIM_RUNTIME_KEYS` (`FROZEN_CONFIG_SHA256` 100 % unverändert, bei `1.0` bit-identisch zu `DGP V5.1`).
  - Clean-Commit-Lauf auf `PythonLXC` (`git_commit = 608e137`, `git_dirty = false`, `R = 20` Seeds à `N = 20.000`): Unter gleichmäßiger Dämpfung (`Teil A`, `f = 1,00 -> 0,20`) fallen die Netto-Rettungen im Vollzugang von `42,14` auf `7,16 / 1.000`, während Zeitüberlastungs-Schäden (`Hurt`) bei fixen Wochenstunden von `1,10` auf `3,82 / 1.000` ansteigen; die Rangfolge bei `10 %` bleibt stabil (`Δ(DR − 2-Var.)`: `+3,28` bei `f = 1,00` bis `+0,99` bei `f = 0,20`). Unter endogener Auslastungs-Überfüllung (`Teil B`, `γ = 1,0`) entsteht eine **nicht-monotone Budgetkurve** (`50/50-Pilot` kulminiert bei `5 %` mit `9,17` und fällt bei `20 %` auf `7,09 / 1.000`), und die geringere Beratungsstunden-Last von `DR-AIPW` dreht den `15 %`-Vergleich klar ins Positive (`Δ(DR − 2-Var.) = +1,88 [+1,23; +2,53]` bei `γ = 1,0`, `+2,11 [+1,33; +2,88]` bei `γ = 0,5`). Vollständig in `results_registry.json`, den Ergebnisexplorer (`docs/site/index.html`) und Abschnitt `1.6` der Master-Synopse integriert.

### Fixed
- **Knapsack-Strict-Modus & differenzierter `optimality_status` (`AP 21.1` in `allocation.py`, `scripts/bench_knapsack_cost_stress.py`):**
  - Im `v5.14.0`-Lauf war genau **`1/280`** Lösungen (`per_seed/seed_14_89014.json`, HiGHS-Gleitkommaüberlauf `1,20e-6 h` bei `limit = 8091,17 h`) über die nachträgliche Gleitkomma-Reparatur (`proven_optimal=False`) gelaufen und trotzdem unter `allow_suboptimal=False` zurückgegeben worden.
  - Der gefixte Strict-Vertrag löst bei minimalem Gleitkommaüberlauf mit sauber dimensionierter Kapazitäts-Nachschärfung neu und wirft bei Scheitern unter `allow_suboptimal=False` hart `RuntimeError`; zusätzlich unterscheidet `HourAllocationResult` nun `optimality_status ∈ {"optimal", "optimal_within_requested_gap", "feasible_repaired", "time_limit_feasible", "trivial"}` nebst `mip_rel_gap_requested` und `mip_gap_achieved` (`proven_optimal=True` ausschließlich für `optimal`/`trivial`). Der neue `R = 20`-Lauf erreicht **`280/280` bewiesen optimal (`0` Reparaturfälle, `max_mip_gap_achieved = 0,0`)**.
- **Kanonische Schlüsselnamen im Quickstart (`AP 21.2` in `run_quickstart_demo.py`) & einheitliches `[dev]`-Onboarding (`AP 21.3` in `readme_renderer.py`):**
  - Quickstart liest nun kanonisch `outcome_response_types.doomed` statt `always_dropouts`; Linux/macOS und Windows PowerShell installieren beide zuerst `pip install -e ".[dev]"` mit ausdrücklich auf den Demolauf bezogenen `~3 Minuten`.

## [V5.14.0 KI-gestütztes Code-/Methoden-Review #12 (`AP 20`): Knapsack-Optimalitätsvertrag, UCI-Realdaten-Anker, E-Values, Fairness-Audit, 16-Sem.-g-Formula, 3 neue SVGs, Statische GitHub-Pages-Site & Repo-Hygiene] - 2026-12-19
### Added
- **Externer Realdaten-Anker auf UCI-Hochschuldaten (`AP 20.14` in `scripts/bench_uci_real_data_anchor.py`, `data/uci_student_dropout/`, `outputs/uci_real_data_anchor/`, `docs/assets/uci_vs_simulator_calibration_v51.svg`):**
  - Leckagefreier 5-Fold-CV-Benchmark am Semester-2-Landmark auf dem öffentlichen Datensatz *Predict Students' Dropout and Academic Success* (*Realinho et al., 2022*, CC BY 4.0, `N = 4.424`) für beide binären Endpunkte (`y_noncompletion` & `y_observed_dropout`), zwei Merkmalsumfänge (`academic_only_s12` & `full_tabular_s12`) sowie 3-Klassen-Prognose (`Graduate`/`Enrolled`/`Dropout`): 2-Variablen-Regel erreicht bereits `ROC-AUC = 0,8943` (`BSS = 0,4969`, `Top-10 %-Präzision = 99,8 %`), `XGBoost` verbessert insbesondere die Kalibrierung (`ROC-AUC = 0,9296`, `BSS = 0,5878`, `ECE = 0,0119`) und schlägt ebenso wie `Logistische Regression` (`0,9244`) das `Tabular-MLP` (`0,9215`).
- **E-Value-Sensitivitätsanalyse für `psychosozial` (`AP 20.11` in `scripts/bench_evalues_psychosozial.py`, `outputs/evalues_psychosozial_v51/`):**
  - VanderWeele & Ding (2017) E-Values (`S01` `DML(standard)` `E-Value = 1,58`, `95 %-KI`-Grenze `1,19`) direkt gegen den aus `342.523` Personen-Semestern gemessenen realen Ding-&-VanderWeele-Bounding-Faktor der latenten Krisenschwelle `soziale_integration < 0,35 | X_std` (`RR_UA = 2,35`, `RR_UY = 1,28`, `B = 1,1424` vs. `fachlich` `B = 1,0003`).
- **Allokations-Fairness-Audit (`AP 20.12` in `scripts/bench_fairness_allocation.py`, `outputs/fairness_allocation_v51/`):**
  - Subgruppen-Evaluation über `R = 20` Seeds (`N = 20.000`) nach `erstakademiker` und `migrationshintergrund` inkl. geschützte-Merkmale-blinder Kontrollen (`*_blind`): Zeigt, dass reines `ML-Risiko` Erstakademiker trotz höheren wahren Vollzugangsnutzens (`46,67` vs. `37,25 / 1.000`) unterversorgt (`-1,60 pp`), während Uplift-Verfahren Angebote stärker in diese Gruppe verschieben (`DR-AIPW` `0,00 pp`, `50/50-Pilot` `+2,40 pp`).
- **Parametrische 16-Semester-g-Formula (`AP 20.13` in `scripts/bench_parametric_gformula.py`, `outputs/parametric_gformula_v51/`):**
  - Erster beobachtungsbasierter Schätzer auf dem **exakt identischen 16-Semester-Estimand** (`Welt A` freiwillig vs. `Welt B` kein Support, `exact_estimand_match_to_gt = True`): `standard` `RR = 0,9058` (`ARR = +3,34 pp`), `oracle` `RR = 0,8735` (`ARR = +5,07 pp`) vs. wahr `0,7815` (`+7,78 pp`); die Natural-Course-Prüfung (`+4,27` / `+7,15 pp` Drift in `Welt A`) diagnostiziert kumulative Übergangs-Fehlspezifikation direkt aus Beobachtungsdaten.
- **Drei neue deterministische Vektorgrafiken (`AP 20.7` in `src/deepsupport/evaluation/svg_charts.py`):**
  - `docs/assets/causal_forest_plot_v51.svg` (skalen-ehrlicher 3-Kanal-Forest-Plot auf 1-Sem.-RR), `docs/assets/worlds_waterfall_and_strata_v51.svg` (Wasserfall `B -> I -> A` + 4 Outcome-Response-Typen) und `docs/assets/deepsurv_cif_calibration_v51.svg` (naive Zensierung vs. Competing-Risk-CIF).
- **Statische GitHub-Pages-Erklär-Website (`AP 20.10` in `scripts/build_static_site.py`, `docs/site/`, `.github/workflows/pages.yml`):**
  - Eigenständige, serverlose Plotly-Webseite mit 4 interaktiven Tabs (Parallelwelten & Einzelfälle, UCI-Realdaten & `DeepSurv`-CIF, interaktive 7-Stufen-Adjustierungsleiter samt E-Values & g-Formula, 16-Zellen-Entscheidungskarte & Fairness).
- **Nicht-blockierender `static-quality`-CI-Job (`AP 20.3` in `.github/workflows/ci.yml`, `pyproject.toml`), `CLAIM_WITHOUT_INTERVAL`-Prosa-Regel (`AP 20.4`), „Eingebaut vs. Emergent“-Tabelle (`AP 20.5`), Praxisrelevanz (`AP 20.6`) & Vertragstest-Suite (`tests/test_ap20_review12_contracts.py`).**

### Changed & Fixed
- **Strenger Knapsack-Solver-Status- & Optimalitätsvertrag (`AP 20.1` in `allocation.py` & `scripts/bench_knapsack_cost_stress.py`):**
  - `HourAllocationResult` führt `solver_status`, `solver_message`, `mip_gap` und `proven_optimal`; `allocate_optimal_knapsack_under_hour_budget()` nutzt `mip_rel_gap=0.0`, `time_limit_s=30.0` und bricht bei Timeout ohne bewiesene Optimalität hart mit `RuntimeError` ab (`allow_suboptimal=False`).
- **Entfernung des Legacy-Alias `y_dropout` aus dem IV-Tabellenexport (`AP 20.2` in `iv_encouragement.py`).**
- **Schärfung zu milder Formulierungen & bereinigte Terminologie (`AP 20.4`):**
  - Vorzeichenumkehr als Mindestkriterium herabgestuft; `fachlich` `do(A_2=1)` (`0,9454` vs. `0,8366`) explizit als Fehlschlag durch `30 h`-Positivitätsverletzung benannt; `psychosozial` `S00`-Placebo (`1,0674`) am 1-Sem.-Offer-ITT (`0,9832`) eingeordnet; `2SLS` durchgängig mit `95 %-KI` und `R = 100`-Überdeckung angegeben; alle verbliebenen `Obergrenze`-Altlasten durch `Referenz`/`Ex-post-Voraussicht` ersetzt; Greenland-&-Robins-(1986)-Typologie (`immune`/`helped`/`doomed`/`hurt`) in Code und Berichten ergänzt.
- **Repository-Hygiene (`AP 20.9`):**
  - 17 historische Ergebnisordner nach `outputs/_archive/` verschoben (`outputs/README.md` angelegt), aktive Skripte in `scripts/` nach Zweck umbenannt (`scripts/archive/` für alte Versions-Starter), `docs/interactive/` und Dash-Altskripte archiviert sowie `data_v4_grid` aus dem Git-Index gelöst.

## [V5.13.0 KI-gestütztes Code-/Methoden-Review #11 (`AP 19`): Strenge Masken-/Typ-Verträge, kanonischer Clean-Commit-Lauf (`git_dirty: false`), Endpunkt-Zählidentitäten, 2-Minuten-Vertrauensspur & `0/1-Knapsack`-Zerlegung] - 2026-12-16
### Added
- **Exakter `0/1-Knapsack`-Allokator & Modell-vs.-Algorithmus-Benchmark (`AP 19.1` & `AP 19.4` in `allocation.py`, `scripts/run_v513_knapsack_and_cost_stress.py`, `outputs/knapsack_and_cost_stress_v51/`):**
  - Neue Funktion `allocate_optimal_knapsack_under_hour_budget()` auf Basis von `scipy.optimize.milp` (HiGHS) mit strikter Budgetgarantie (`expected_hours_total <= budget_h`).
  - Multi-Seed-Benchmark (`R = 20` Seeds à `N = 20.000`, `--require_clean_code`) vergleicht `greedy_by_score`, `greedy_by_benefit_per_hour` und `optimal_knapsack_milp` auf `10 %` und `20 %` prospektivem Stundenäquivalent: Exakter Knapsack und `benefit_per_hour` liegen nahezu deckungsgleich (`Δ = -0,02` bis `+0,11`); auf fehlkalibrierten Beobachtungs-Scores verschlechtert exakte Knapsack-Optimierung das Ergebnis (`DR-AIPW`: `-2,61` / `-4,20` pro `1.000`; `Pilot-Regime`: `-1,08` / `-1,89`), dreht aber beim kalibrierten `oracle_features_paired_learner` ins Positive (`+0,81` / `+0,83` pro `1.000`, `3,44` statt `3,23` Verhinderte / `1.000 h`).
  - Kosten-Fehlschätzungs-Stresstest (`0,7×`, `1,0×`, `1,3×` und risikokorrelierte `-30 %`-Unterschätzung bei `10 %`-Stundenbudget): Systematische `-30 %`-Unterschätzung führt zu `+40,8 %` bis `+44,8 %` realer Budgetüberschreitung, während der Rangvorsprung von `DR-AIPW` gegenüber der 2-Variablen-Regel über alle vier Kostenregime stabil positiv bleibt (`+3,86` bis `+4,96` pro `1.000`).
- **Kanonischer Clean-Commit-Referenzlauf (`AP 19.5` in `outputs/S01_baseline_v51/run_manifest.json` & `metrics/clean_rerun_v513_diff.json`):**
  - Neuer `S01_baseline`-Referenzlauf (`N = 50.000`) direkt auf dem sauberen Code-Commit `6ee46a4` (`git_dirty: false`, `git_dirty_code: false`, `git_dirty_docs: false`) mit dokumentiertem Soll-Ist-Abgleich (`max_abs_diff = 0,0` über alle 10 Parallelwelten, beobachteten Abbruch und alle Policy-Strategien).
- **2-Minuten-Vertrauensspur, 5-Fragen-Estimand-Matrix & Audit-Transparenz (`AP 19.3` in `docs/VERIFICATION_WALKTHROUGH.md`, `render_v5_reports.py`, `readme_renderer.py`, `audit_berichtsheft_zahlen_und_prosa.md`):**
  - Neuer Schritt-für-Schritt-Nachprüfpfad von einer Forschungsfrage über Funktion, Clean-Manifest und doppelte JSON-Gegenrechnung bis zur Grafik samt expliziter Beschreibung der Grenzen automatischer Regex-/JSON-Audits; neuer Versions-/Referenzkopf und 5-Fragen-Estimand-Matrix in `master_synopse_v5_gesamt.md`.
- **Umfassende Regressionstests (`AP 19.6` in `tests/test_ap19_review11_contracts.py`):**
  - Deckt alle Review-#11-Randfälle ab (`selected_mask=["False"]`, `[np.nan]`, `[2]`, nicht-binäre Outcomes, negative Stunden, `1.0000000000005` bei Budget `1.0`, Nullbudget-Stetigkeit, Knapsack-Gegenbeispiel `9` vs. `12`, `np.nan` vs. `"nan"` und `1` vs. `"1"` in `alignment.py`, Endpunkt-Zählidentitäten & Clean-Manifest).

### Fixed
- **Strenge Eingabe- und Budgetverträge in `allocation.py` (`AP 19.1`):**
  - `evaluate_hour_allocation()` lehnt String-Masken (`["False"]`), `None`/`NaN`-Masken, Werte außerhalb `{0, 1}`, nicht-binäre Outcomes sowie negative/nicht-endliche Stunden oder Budgets sofort mit `TypeError`/`ValueError` ab.
  - `allocate_under_hour_budget()` entfernt den stillen `+ 1e-12`-Puffer (`budget_tol: float = 0.0` als strenger Standard) und vereinheitlicht `budget_h == 0.0` stetig zu `budget_h -> 0+` (`allow_zero_cost_at_zero_budget: bool = True`).
- **Typ- und Missingness-treue Kovariatenprüfung in `alignment.py` (`AP 19.2`):**
  - Ersetzt das `astype(str)`-Casting in `assert_aligned_covariates()` durch expliziten Missingness-Vergleich (`pd.isna`), Schema-Check und typ-treuen Elementvergleich (`np.nan != "nan"`, `None != "None"`, `1 != "1"`).
- **Endpunkt-Schema ohne Top-Level-`dropout_rates` (`AP 19.3` in `causal_ground_truth_benchmark.py`):**
  - Entfernt den mehrdeutigen Top-Level-Schlüssel `dropout_rates` zugunsten von `noncompletion_rates_h16`, `observed_dropout_sensitivity.observed_dropout_rates`, maschinenverifizierten `endpoint_counting_identities` und `estimand_contract` (Legacy-Kopie nur noch isoliert unter `_deprecated_compat_aliases`).

## [V5.12.0 KI-gestütztes Code-/Methoden-Review #10 (`AP 18`): `K`-Konvergenz-Audit, einheitliche `R = 50`-Policy-Basis, prospektive Stundenbudget-Multi-Seed-Studie (`R = 20`), dynamische Szenario-Spannweite & Schaufenster-`README.md`] - 2026-12-15
### Added
- **Exakte `K`-Konvergenzstudie der Ex-ante-Obergrenze (`AP 18.1` in `scripts/run_v512_ap18_audits.py`, `outputs/S01_baseline_v51/metrics/exante_k_convergence_audit.json`):**
  - Nachweis, dass die `20 %`-Überschreitung von `oracle_features_paired_learner` (`34,20` auf `S01_baseline`, `N_test = 6.929`) gegenüber dem rohen endlichen Monte-Carlo-Wert (`K = 12`: `31,17`, `K = 20`: `33,05`) kein Feature-Leakage ist, sondern ein diskretes `1/K`-Quantisierungsartefakt (Anteil `>= 2/K` liegt bei `K = 12` nur bei `12,92 %` und bei `K = 20` bei `18,20 %`, beide unter dem `20 %`-Cut-off).
  - Ab `K = 50` (`36,08`, `>= 2/K`: `27,23 %`) und `K = 100` (`36,08`, `>= 2/K`: `33,79 %`, SUTVA-Bit-Identität `max |Δ| = 0,0`) sowie mit dem geglätteten Ex-ante-GBDT (`smoothed_exante_oracle_gbdt`: `35,94`) übertrifft die Ex-ante-Referenz `oracle_features_paired_learner` (`34,20`) sauber.
- **Multi-Seed-Studie prospektiver Stundenbudgets (`AP 18.8` in `scripts/run_v512_ap18_audits.py`, `outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json`):**
  - Evaluation über `R = 20` unabhängige Populationen (`N = 20.000`, Seeds `79000..79019`) unter rein aus Trainingsdaten bestimmten prospektiven Stundenbudgets (`5 %`, `10 %`, `15 %`, `20 %`-Stundenäquivalent).
  - Zeigt, dass unter fixiertem Stundenbudget (statt fixierter Kopfzahl) `T-Learner`, `DR-AIPW` und `Pilot-Regime` die 2-Variablen-Regel über **alle vier** Budgets deutlich übertreffen (`DR − Regel`: `+2,79` bis `+5,01` pro `1.000`, alle `95 %-KI > 0`), während `dr_aipw_benefit_per_hour` durch Überstreuung an Niedrig-Teilnehmer konsistent hinter dem direkten Score-Ranking zurückbleibt (`-1,24` bis `-3,77`).
- **Kompaktes, `@prov`-gesichertes Schaufenster-`README.md` (`AP 18.5` in `src/deepsupport/evaluation/readme_renderer.py`):**
  - Ersetzt die überladene 8-Spalten-Startseite durch eine schnell erfassbare Einstiegsseite (~120 Zeilen) mit gleichrangiger Darstellung von Prognose, Kausalität, Allokation und Studierendenzeit, einer 6-Spalten-Haupttabelle auf durchgängiger `R = 50`-Basis und klarer Tiefenverlinkung.
- **Statische Qualitätskonfiguration & Vertragstests (`AP 18.7` in `pyproject.toml`, `tests/test_ap18_review10_contracts.py`):**
  - Ergänzt `[tool.ruff]` (`E9,F63,F7,F82`) und `[tool.mypy]` für Kernmodule sowie neue Regressionstests zu `NaN`/`inf`-Ablehnung, `R = 50`-Delta-Konsistenz, dynamischer 16-Szenarien-Spannweite und `K = 100`-Konvergenz.

### Fixed
- **Vereinheitlichung der Policy-Haupttabelle & Budget-SVG auf eine einzige `R = 50`-Seed-Basis (`AP 18.2`):**
  - Nachaggregation der `strategies_resource_accounting`-Kennzahlen (Teilnahmen, Stunden, Effizienz pro `1.000 h`) direkt aus den 50 gespeicherten `per_seed/seed_*.json`-Dateien in `policy_R50_summary.json` (ohne Neusimulation). Beseitigt die Mischbasis (`R = 20`-Mittelwerte neben `R = 50`-Deltas) in `README.md`, `EXECUTIVE_SUMMARY_EN.md`, `master_synopse_v5_gesamt.md` und `docs/assets/policy_budget_crossover_v5.svg`.
- **Dynamische 16-Szenarien-Spannweite (`AP 18.3` in `render_v5_reports.py`):**
  - Ersetzt den fest codierten V5.0-Index `10` (`S11_rct_calibrated`, `+10,29 pp`) durch dynamisches `argmin`/`argmax` (`_grid_arr_min_max_indices`), sodass `LIMITATIONEN_FUTURE_WORK.md` und `master_synopse_v5_gesamt.md` konsistent die exakte V5.1-Spanne `+4,46 pp` (`S02_supp_half`) bis `+11,79 pp` (`S03_supp_double`) um `S01_baseline` (`+7,78 pp`) ausweisen.
- **Fail-fast-Absicherung & Ausschluss-Telemetrie in `allocate_under_hour_budget` (`AP 18.4` in `allocation.py`):**
  - Nicht-finite `priority_scores` (`NaN`, `+inf`, `-inf`) werfen nun sofort `ValueError` statt über `+inf -> break` still eine Leervergabe zu erzeugen; `HourAllocationResult` weist zusätzlich `n_excluded_nonpositive` explizit aus.
- **Bereinigung verbliebener `DGP V5.0`-Docstrings/Banner (`AP 18.6`):**
  - Aktualisierung veralteter `V5.0`-Kopfzeilen in `iv_encouragement.py`, `causal_ground_truth_benchmark.py`, `prose_auditor.py`, `run_multiseed_causal_validation.py`, `sensitivity_grid.py`, `run_v5_generation_and_benchmark.py` und `DeepSupport_Projektentwicklung.md`.

## [V5.11.0 Studierendenzeit als knappe Ressource (`AP 17`: Modulabwurf-Telemetrie, DSGVO-vs.-Standard-Schadensprognose & Offene Nudge-Policies), `DeepSurv`/`CIF`/`PyCox`-Leitfaden & `PythonLXC`-Entscheidungskarte] - 2026-12-15
### Added
- **Hash-invariante Zeitbudget- & Modulabwurf-Telemetrie (`AP 17.1` in `models.py`, `engine.py`, `export.py`):**
  - Exportiert `modules_dropped_total`, `overload_semesters_count`, `support_hours_total` und `max_semester_overload_h` in `abschluesse.csv` sowie semesterweise `modules_dropped_sem`, `support_hours_sem` und `overload_h_sem` in `einschreibungen.csv` bei `0` zusätzlichen RNG-Ziehungen (`config_sha256` und alle `DGP V5.1`-Referenzzahlen bleiben 100 % bit-identisch).
  - Deterministische Per-Student-Empfehlungssteuerung (`per_student_z`, `per_student_target_typ`) unter `encouragement_nudge` mit exakter Common-Random-Numbers-Synchronisation für Nicht-Adressierte (`Z_i = 0`).
- **Studierendenzeit-Knappheits- & Nudge-Benchmark (`AP 17.2`–`AP 17.4` in `src/deepsupport/evaluation/student_time_scarcity_benchmark.py`, `tests/test_ap17_student_time_contracts.py`):**
  - Kontrafaktische Modulabwurf- und Schadens-Anatomie über Erwerbstätigkeits-Klassen (`0 h`, `1–14 h`, `15–24 h`, `>= 25 h/Woche`) für `30 h`-Fachsupport (`Welt F`) vs. `10 h`-Überfachlich-Support (`Welt G`) auf `N = 50.000`.
  - Ex-ante-Vorhersagbarkeit (`K = 20` Post-Sem.-2-Replikate) von Support-induziertem Modulabwurf, Überlastungs-Schadensanfälligkeit und Rettungschance über drei Informationsregime: **`realistic` (DSGVO / reine Prüfungsamtsdaten ohne `erwerbstaetigkeit_std`)**, **`standard`** und **`oracle`** (inkl. `hidden_zeit_puffer`), ausgewertet über `SurvivalEvaluator` (beidseitige `PR-AUC` + $\pi_0$) und `RegressionEvaluator`.
  - Multi-Seed-Vergleich (`R = 20` Seeds à `N = 20.000`) proaktiver Empfehlungs-Policies bei offenem Zugang ohne Platzsperre (`blanket_fachlich_nudge`, `risk_top20_fachlich_nudge`, `harm_aware_fachlich_realistic`, `harm_aware_fachlich_standard`, `time_aware_channel_routing`) inkl. Trade-off-Grafik `docs/assets/student_time_recommender_tradeoff_v51.svg`.
- **Eigenständiges Methodik-Erklärdokument zu `DeepSurv`, Competing Risks (`Aalen-Johansen CIF`) & `PyCox` (`docs/04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md`):**
  - Mathematische Herleitung des `+7,14 pp`-Kalibrierungsfehlers der Einzel-Ereignis-Breslow-Formel unter konkurrierendem Studienabschluss, Lösung über die diskrete `Aalen-Johansen CIF` (`BSS` `+0,0469`) und Einordnung aller vier `pycox`-Modellfamilien (`CoxPH`, `CoxTime`, `LogisticHazard`, `DeepHit`).
- **Abgeschlossene `16 × 10`-Entscheidungskarte vom `PythonLXC` (`AP 16.9`, `outputs/decision_map_2var_vs_uplift_v51/`, `git_dirty_code = false`) & Projekt-Archivierung (`AP 17.5` in `docs/07_conversation_logs/`, `docs/08_project_evolution/`).**

### Fixed
- **Konzeptionelle & sprachliche Präzisierung in `render_v5_reports.py` (`README.md`, `EXECUTIVE_SUMMARY_EN.md`):**
  - Beseitigung des falschen „oder“-Kontrasts in Leitfrage 2 sowie Verzicht auf pauschale Abgrenzungen gegenüber anderen Forschungsarbeiten; explizite Darstellung des schwachen Wirkungspfads `soziale_integration -> Note` (`0,2`) bei fehlender Rückwirkung `Note -> soziale_integration` im Basismodus.

## [V5.10.0 KI-gestütztes Code-/Methoden-Review #9 (`AP 16`): Reine Stundenbudget-Allokation (`prospective` vs. `retrospective`), Kanonische Endpunktnamen, `DIRECTION_MISMATCH`-Gate, GFM-Parser-CI & 2D-Entscheidungskarte] - 2026-12-15
### Added
- **Reines Stundenbudget-Allokationsmodul (`AP 16.1` in `src/deepsupport/evaluation/allocation.py`, `causal_ground_truth_benchmark.py`):**
  - Trennung der Stundenbudget-Experimente in zwei sauber deklarierte Modi (`hour_budget_allocation_experiments`):
    1. **`prospective_training_based`**: Vorab planbares Stundenbudget ausschließlich aus der Trainingskohorte (`k_10pct × Ø erwartete Stunden je Angebot im Training`, null Testset-Leckage).
    2. **`retrospective_matched_to_realized_dr_hours`**: Explizit retrospektiver Effizienzvergleich auf den später realisierten Gesamtstunden der `10 %`-DR-Kopfzahlvergabe.
  - Beide Modi vergleichen `rank_by_dr_score` und `rank_by_benefit_per_hour` unter strikter Budgetschranke (`cum_expected_hours + h_i <= budget`) ohne Erstpersonen-Ausnahme und belegen als Simulator-Eigenschaft, weshalb der 1-Semester-Proxy-Score `DR / erwartete Stunden` bei hoher akademischer Krisentiefe schlechter abschneidet als `rank_by_dr_score` (flachere Spreizung des 1-Sem.-Scores gegenüber dem 14-Sem.-Stundenbedarf).
- **Strikte Richtungs- & GFM-Tabellen-Gates (`AP 16.4` & `AP 16.7` in `provenance_auditor.py`, `pyproject.toml`, `tests/test_ap16_review9_contracts.py`):**
  - Neue strict-Regel `DIRECTION_MISMATCH` im Provenienz-Auditor erkennt widersprüchliche Richtungsverben (*„steigt von `2,92` auf `2,42`“*) automatisch.
  - Aufnahme von `markdown-it-py>=3.0` in `[project.optional-dependencies] dev` und realer GFM-Parser-Vertragstest über alle 7 CI-Dokumente (einheitliche Spaltenanzahl, null durchgesickerte `@prov`-Fragmente).
- **2D-Entscheidungskarte für `PythonLXC` (`AP 16.9` in `scripts/run_v510_lxc_decision_map.py`, `scripts/run_lxc_v510_overnight.sh`):**
  - `16`-Zellen-Gitter (`4` Prüfungsrausch-Stufen `×{0.5, 1.0, 1.5, 2.0}` × `4` Kanal-Mix-Stufen `R0 -> R6`) à `R = 10` Seeds (`160` Läufe, `--require_clean_code`, atomares Checkpointing, SVG-Heatmap `docs/assets/decision_map_2var_vs_uplift_v51.svg`) mit automatischer Einbindung in `render_v5_reports.py`.

### Fixed
- **Budget-Durchbruch der Erstperson & prospektive Budget-Deklaration (`AP 16.1`):** Entfernung der Sonderbedingung `n_selected == 0`, wodurch eine einzelne Person das vorgegebene Stundenbudget nicht mehr überschreiten kann (abgesichert durch Zwei-Personen-Gegenbeispiel und 100-fach randomisierte Invarianztests in `tests/test_ap16_review9_contracts.py`).
- **Kanonische Endpunktnamen bis in JSON, Design-Card & Quickstart (`AP 16.2`):** Einführung von `simulator_ground_truth.noncompletion_rates_h16` und `observed_dropout_sensitivity.observed_dropout_rates` (mit `dropout_rates` als dokumentiertem `_compat_aliases`), konsistente Kennzeichnung als *„Nicht-Abschlüsse bis Sem. 16 (`y_noncompletion_h16`)“* in `build_policy_design_card` sowie getrennte Konsolenausgabe von `y_noncompletion_h16` und `y_observed_dropout` in `run_quickstart_demo.py`.
- **Dynamische Laufzeit-Metadaten (`AP 16.3`):** Ablösung aller hartcodierten Versionsbanner (`V5.0`/`V5.6`) durch `read_package_version()`, Korrektur des Fallback-`dgp_version` auf `"5.1"` im Quickstart sowie dynamische Übergabe von `n_boot_primary` und `n_boot_observed_dropout_sensitivity` an `build_policy_design_card`.
- **Sprach- und Tabellenpräzision (`AP 16.4`–`AP 16.6` in `render_v5_reports.py`):** Behebung des Richtungsfehlers in der README-Stunden-Effizienz-Aussage über datengetriebene Verbauswahl, vorsichtigere öffentliche Bezeichnungen für beobachtungsbasierte Priorisierungsscores (`t_learner_cate`, `dr_aipw_cate`, `pilot_regime_cate`), gepaarte `R = 50`-Differenzspalte vs. 2-Variablen-Regel direkt in der README-Haupttabelle sowie Orientierungsbox zu `+7,78 pp` (ab Sem. 1) vs. `+4,26 pp` (ab Sem. 3).
- **Windows-WDAC-Kompatibilität in `statsmodels`-Importen:** Direkte Submodul-Importe (`PHReg`, `GLM`, `families`) statt eager `statsmodels.api` in `causal_ground_truth_benchmark.py` und `extended_cox.py`.

## [V5.9.0 KI-gestütztes Code-/Methoden-Review #8 (`AP 15`): Harter Config-Key-Vertrag, Versions-Gate, Fairness-Tuning `XGBoost` vs. `Exam-GRU`, `CITATION.cff` & Python-3.11/3.12-CI] - 2026-12-12
### Added
- **Harter Konfigurations-Schlüsselvertrag (`AP 15.1` in `config.py`, `engine.py`, `tests/test_ap15_review8_contracts.py`):**
  - `validate_sim_config_keys(cfg)` prüft am Eintritt von `generiere_studierende` und `simuliere_verlaeufe` jeden Schlüssel gegen `CONFIG.keys() | ALLOWED_SIM_RUNTIME_KEYS` und wirft bei unbekannten Override-Schlüsseln (z. B. Tippfehlern) sofort einen `KeyError` inkl. Vorschlagsliste statt still als Basislinie durchzulaufen.
- **Zentrale Release-Version & `RELEASE_VERSION_MISMATCH`-Gate (`AP 15.3` in `table_renderer.py`, `provenance_auditor.py`, `render_v5_reports.py`):**
  - `read_package_version()` liest die kanonische Paketversion direkt aus `pyproject.toml`; `provenance_auditor.py --strict` meldet jede Abweichung zwischen Dokument-Release-Angabe (`v5.x.y`) und `pyproject.toml` als `RELEASE_VERSION_MISMATCH`.
- **Fairness-Tuning-Benchmark `Exam-Panel XGBoost` vs. `PyTorch Exam-GRU` (`AP 15.6` in `scripts/run_v59_fair_xgb_vs_gru_benchmark.py`):**
  - Systematisches 36-Konfigurationen-Validierungs-Tuning (mit Early Stopping auf Val-Logloss) für `Exam-Panel XGBoost` auf demselben kanonischen Split (`S01_baseline 50k` lokal sowie `R = 20` Seeds auf `PythonLXC`).
- **Zitierbarkeit, CI-Matrix & Packaging (`AP 15.2` & `AP 15.4`):**
  - Neue `CITATION.cff` im Root, Python-Matrix `["3.11", "3.12"]` in `.github/workflows/ci.yml` (`core-contracts`), robuste `resolve_repo_root()`-Auflösung für Non-Editable-Installationen und konkretes Ex-ante-vs.-Ex-post-Einzelpersonen-Beispiel (`AP 14.8`).

### Fixed
- **Regime-Overrides im 2-Variablen-Regel-Stresstest (`AP 15.1` in `scripts/run_v58_lxc_rule_stresstest_and_clean_verify.py`):**
  - Korrektur von `R1_noise_double_s08` (`gewicht_rauschen = 0.36`), `R2_noise_half_s07` (`gewicht_rauschen = 0.09`) und `R4_rct_uptake_s11` (`rct_support_uptake = True`) samt `--merge_existing` für den gezielten 3-Regime-Nachlauf auf dem `PythonLXC` (bei Erhalt der validen `R0/R3/R5/R6`-Ergebnisse).
- **Code-Hygiene & Sprachklarheit (`AP 15.2` & `AP 15.4`):**
  - Beseitigung der einzigen `SyntaxWarning` (`dml_orthogonal.py` -> Raw-Docstring `r"""`, abgesichert durch repo-weiten Compiler-Test), präzise Dokumentation der einseitigen `4,0`-Notengrenze in `_leistung_zu_note_fast` (`19.379` Fälle = `2,27 %` in `S01`, `100 %` bestanden), transparente Umbenennung der historischen Review-Überschriften im `CHANGELOG.md` in *„KI-gestütztes Code-/Methoden-Review“* und Klarstellung, dass `0` aktive `DGP-V5.1`-Artefakte an Git-LFS hängen.

## [V5.8.0 KI-gestütztes Code-/Methoden-Review #7 (`AP 14`): Harte IV-Verträge & Anderson-Rubin-KI, GFM-sicheres `@prov-calc`-Format (`;`), Clean-Code-Manifest (`--require_clean_code`) & Stresstest-Suite] - 2026-12-11
### Added
- **Schwach-instrument-robustes HC1-Anderson-Rubin-95-%-Konfidenzset (`AP 14.2 / E3` in `iv_encouragement.py`):**
  - Exakte geschlossene FWL-quadratische Inversion (`_anderson_rubin_ci_1d`) für `wald_iv` und `twosls_adjusted` mit expliziter Klassifikation (`bounded_interval`, `unbounded_complement`, `entire_real_line`, `not_identified`) sowie `ar_stat_at_beta0` / `ar_p_value_beta0`.
- **Gemeinsamer Kohorten-Ausrichtungsvertrag (`AP 14.4` in `src/deepsupport/evaluation/alignment.py`):**
  - Zentralisiert `assert_unique_student_ids`, `assert_aligned_student_ids` und `assert_aligned_covariates` (erzwingt 1:1-ID- und Prä-Treatment-Kovariaten-Identität vor jedem kontrafaktischen Weltenvergleich in `iv_encouragement.py` und `causal_ground_truth_benchmark.py`).
- **GFM-Tabellen- & Versions-Gates im Provenienz-Auditor (`AP 14.6` & `AP 14.7` in `provenance_auditor.py`, `table_renderer.py`):**
  - Umstellung von `@prov-calc` auf das GFM-tabellensichere Trennzeichen `;` (reduziert zerbrochene Tabellenzellen von `148` auf `0`: `89` in `master_synopse_v5_gesamt.md`, `59` in `modell_gegenueberstellung_v41_vs_v50.md`) samt neuer strict-Regel `TABLE_COMMENT_PIPE_BREAKS_RENDERING` sowie Versions-Gate `STALE_DGP_VERSION_REF` gegen ungekennzeichnete `*_v5/`-Referenzen in aktiven `DGP-V5.1`-Dokumenten.
- **Code-saubere Manifeste & Runner-Vorbereitung (`AP 14.10`–`AP 14.12` in `table_renderer.py`, `scripts/run_v58_local_stage2_exam_gru_rerun.py`, `scripts/run_v58_lxc_rule_stresstest_and_clean_verify.py`, `scripts/run_lxc_v58_overnight.sh`):**
  - `write_run_manifest` trennt `git_dirty_code` (`src/`, `scripts/`, `pyproject.toml`) von `git_dirty_docs`, archiviert bei uncommitteten Code-Änderungen `run_manifest.code_diff.patch` + `git_code_diff_sha256` und unterstützt `--require_clean_code` (`fail-fast`-Abbruch in `iv_encouragement.py`, `causal_ground_truth_benchmark.py` und `run_multiseed_causal_validation.py`).
  - Neue Vertragstests `tests/test_ap14_review7_contracts.py` (inkl. Seed-Offset-`+100`-Kollisions-Guard).

### Fixed
- **Fünf IV-Vertragsfehler behoben (`AP 14.1`–`AP 14.5` in `iv_encouragement.py`, `export.py`, `causal_ground_truth_benchmark.py`):**
  - Fehlende oder falsch geschriebene Endpunkte werfen `KeyError` statt still auf `y_dropout` zurückzufallen (Legacy-Alias nur via `allow_legacy_alias=True`).
  - Perfekte Compliance (`A = Z`) wird sauber als `ok / deterministic_first_stage` erkannt (`first_stage_deterministic=True`, `first_stage_f_stat=None`, `2SRI` = `not_applicable_deterministic_first_stage`) statt als `not_identified / zero_first_stage_contrast`; winzig negative HC1-Rauschvarianzen (`> -1e-12 * scale`) werden numerisch sicher auf `0` geklippt.
  - Harter 16-Semester-Horizontvertrag (`max_sem == 16`) in `_extract_student_iv_table` und `derive_three_state_endpoints` sowie `pct = None` (statt `0.0`) bei leeren Untergruppen (`n_total == 0`).
- **Oberflächen-Präzisierung (`AP 14.8` & `AP 14.9` in `render_v5_reports.py`):**
  - Präzisierung der README-Einstiegsfrage (*„unter dem bestehenden freiwilligen Angebot (Status quo)“*), einheitlicher Estimand-Rahmen unter der Budgetgrafik, explizite gepaarte Differenz `2-Variablen-Regel − ml_risk_score` im README sowie transparente Kennzeichnung des Stage-2-`Exam-GRU`-Werts (`0,8260`) als Prä-`AP 13`-Kurzbudget-Ergebnis samt `@prov`-Verweis auf das `AP 13`-Audit (`0,9157` vs. `0,9083` auf `50k`).

## [V5.7.0 KI-gestütztes Code-/Methoden-Review #6 (`AP 12`): Competing-Risk `Aalen-Johansen CIF` für `DeepSurv`, Nichtlineare DML-/R-Learner-Bereinigung, Golden-Number-CI, Strikte Join-Assertions & `SplitMix64`-Prüfungsrauschen] - 2026-12-10
### Added
- **Competing-Risk Cumulative Incidence (`Aalen-Johansen CIF`) für `Landmark DeepSurv` (`AP 12.1` in `src/deepsupport/models/deep_survival.py`, `tests/test_survival_losses.py`):**
  - Neue Funktion `estimate_competing_risk_cif_tau` mit Cause-2-Abschluss-Hazard-Modell (`cif_drop + cif_grad + surv_all == 1.0`) behebt die systematische Wahrscheinlichkeits-Überschätzung der naiven Netto-Risikoformel $1 - \exp(-H_{0,\text{drop}}(16)\,e^{\eta_i})$ unter konkurrierendem Studienabschluss in Semester 6–9.
  - Auf `S01_baseline` (`DGP V5.1`, `outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json`) sinkt der `DeepSurv`-Brier-Score von `0,1099` (`BSS = 0,3569`, mittlere Vorhersage `29,02 %` vs. $\pi_0 = 21,88\,\%$) auf **`0,1019`** (`BSS = 0,4038`, $\Delta\text{BSS} = +0,0469$) und liegt damit praktisch gleichauf mit dem `Landmark Binary MLP` (`Brier = 0,1014`, `BSS = 0,4069`).
- **Deterministischer Golden-Number-Reproduzierbarkeitstest für die Core-CI (`AP 12.3` in `tests/test_golden_reproducibility.py`):**
  - Prüft ohne `[dl]`-Abhängigkeiten (`core-contracts`) in wenigen Sekunden `config_sha256`, `cohort_sha256`, die exakten Drei-Zustands-Zähler (`Welt A`, `Welt B`, `Welt B_t2`), `knockout_arr_pp`, `knockout_irr_person_sem` und `wald_iv`/`twosls_adjusted` gegen fest eingefrorene `DGP V5.1`-Referenzkonstanten (`N = 400`, `population_seed = 202612`).
- **Abwärtskompatibler 64-Bit-`SplitMix64`-Pfad für `get_exam_noise` & Skript-Kuratierung (`AP 12.5` in `engine.py`, `config.py`, `export.py`, `scripts/archive/`):**
  - Neuer Schalter `exam_noise_mode: "crc32_v51" | "splitmix64"` (Default `"crc32_v51"`, in `_OPTIONAL_NOOP_CONFIG_DEFAULTS` registriert -> `100 %` bit-identischer `config_sha256` für alle `*_v51`-Artefakte und laufende `PythonLXC`-Jobs) bietet einen allokationsfreien 64-Bit-`SplitMix64` + Box-Muller-Pfad ohne 32-Bit-CRC32-Seed-Trunkierung.
  - Archivierung überholter `V5.0`–`V5.4`-Zwischenskripte nach `scripts/archive/` mit `scripts/README.md`.
- **Systematische Learning-Curve-Telemetrie, lokale History-/Modell-Persistenz & Sequenz-Survival-Rezeptoptimierung (`AP 13` in `metrics_logger.py`, `trainer.py`, `sequence.py`, `autoregressive.py`, `run_torch_lxc.py`, `torch_dml.py`, `torch_gcomputation.py`, `baseline_classifiers.py`, `baseline_regressors.py`, `longitudinal_gbdt_baselines.py`, `tests/test_learning_curves_diagnostics.py`):**
  - Automatische lokale Persistenz sämtlicher roher Trainingsverläufe unter `<output_dir>/histories/<stem>_history.json` (`save_training_history`, via `.gitignore` ausgeschlossen) sowie aller trainierten Modellgewichte und Estimatoren unter `<output_dir>/models/<stem>.{pt,keras,ubj,joblib}` (`save_model_artifact`, modus-eindeutig ohne Überschreiben zwischen `standard`/`gradeblind`/`oracle` und via `.gitignore` ausgeschlossen), kombiniert mit kompakten `learning_curve`-Blöcken in `*_metrics.json` und modus-eindeutigen 2-Panel-Plots.
  - Neue Standard-Trainingsrezept-Schalter für `PyTorchExamGRU` (`init_prior_logit=True`, `use_input_layernorm=False`, `include_exam_step_index=True`, `min_grad_steps=700`, `scheduler_type="auto"` -> `"cosine"`): Auf `S01_baseline` (`outputs/learning_curves_v51/metrics/learning_curve_audit_summary.json`) steigt `Step ROC-AUC` bei `N = 20.000` von `0,8204` (`224` Steps, untertrainiert) auf **`0,9002`** (`+7,98 pp`) und auf dem vollen `N = 50.000`-Split von `0,9029` auf **`0,9157`** (`Step PR-AUC = 0,2487` vs. `Exam-Panel XGBoost` `0,9083` / `0,2109`, `BSS = 0,1390` vs. `0,1118`).

### Fixed
- **Bereinigung historischer DML-Module & ehrliche Orthogonalitäts-Trennung (`AP 12.2` in `dml_orthogonal.py`, `dml_transformer.py`, `torch_dml.py`, `torch_msm.py`):**
  - Austausch linearer `Ridge`-Nuisance-Modelle in `dml_orthogonal.py` und `dml_transformer.py` gegen nichtlineare 5-Fold-`GroupKFold`-`HistGradientBoostingRegressor`-Modelle, Ergänzung eines echten Neyman-orthogonalen neuronalen **R-Learner-Residual-Losses** auf `(Y_tilde, A_tilde)` und explizite Kennzeichnung des nachgelagerten `[W, A_tilde] -> Y`-BCE-Netzes als nicht-orthogonale Plug-in-Diagnose; Versachlichung sämtlicher Kausal-Docstrings.
- **Strikte Join-/Duplikat-Assertions, `IRR`-Terminologie & vierstellige deutsche Tausenderzahlen (`AP 12.4` in `causal_ground_truth_benchmark.py`, `sensitivity_grid.py`, `provenance_auditor.py`, `iv_encouragement.py`):**
  - Ersatz stiller `.drop_duplicates("studierenden_id")`-Aufrufe und stiller `inner`-Joins durch explizite `ValueError`-Prüfungen (`_assert_unique_student_ids`, `_assert_aligned_student_ids`); Einführung von `knockout_irr_person_sem` / `standalone_irr_person_sem` und konsequente Bezeichnung von `Quote / mittlere Dauer` als **Personen-Semester-Inzidenzratenverhältnis (`IRR`)**; kontextsensitives Parsen vierstelliger deutscher Tausenderzahlen (`6.918` bei `decimal_comma=True` vs. englische Dezimalzahlen); Kapselung aller `sys.path.insert`-Aufrufe hinter `if __package__ in (None, ""):` und Klarstellung des `zeitueberschreitung`-Profils (`studiendauer_semester = 16`, Ø `25,6 h/Woche` Erwerbstätigkeit) in `LIMITATIONEN_FUTURE_WORK.md`.

## [V5.6.0 KI-gestütztes Code-/Methoden-Review #5 & Wissenschaftliche Erweiterungen (`AP 11`): Drei-Zustands-Endpunktvertrag, Exakte IV-Zerlegung (`world_direct_only`, `R = 100`), Ex-ante- vs. Ex-post-Obergrenze, Ressourcenbilanz & Psychosoziale Rückkopplung] - 2026-12-10
### Added
- **Drei-Zustands-Endpunktvertrag & Dual-Endpunkt-Sensitivität (`AP 11.1` in `export.py`, `causal_ground_truth_benchmark.py`, `iv_encouragement.py`):**
  - Einheitliche disjunkte Zerlegung `derive_three_state_endpoints` in `abschluss`, `beobachteter_abbruch` (`abgebrochen | exmatrikuliert`) und `aktiv_am_horizont` (`zeitueberschreitung` an Semester 16) über alle Parallelwelten (`A, B, I, B_t2, C..H`) mit hartem Summenvertrag (`n_abschluss + n_beobachteter_abbruch + n_aktiv_am_horizont == N`).
  - Explizite Endpunkt-Felder (`endpoint: "y_noncompletion_h16"` vs. `"y_observed_dropout"`) sowie parallele Gegenüberstellung von Kohorten-ARR, Principal Strata und Policy-ARR auf beiden Endpunkten.
- **Ex-ante- vs. Ex-post-Obergrenze im Policy-Targeting (`AP 11.4` in `engine.py`, `sensitivity_grid.py`, `causal_ground_truth_benchmark.py`):**
  - Neuer Engine-Parameter `post_t0_replicate_salt` (`_salted_sem_seed`), der Zufallsziehungen ausschließlich **ab Fachsemester `t0 + 1`** variiert und die Vorgeschichte bis `t0` bit-identisch hält.
  - `compute_exante_conditional_oracle_t2` simuliert `K = 20` unabhängige Zukunftsreplikate (`rep_salt = 1..K`, ohne Leckage des Testlaufs `rep_salt = 0`) zur Schätzung des wahren bedingten Erwartungseffekts `exante_conditional_oracle_bound` bei bekanntem Gesamtzustand an `t0 = 2`, getrennt von der Ex-post-Voraussicht `omniscient_outcome_bound`, inklusive unverzerrter ANOVA-Varianzzerlegung des irreduziblen Post-`t0`-Rauschanteils.
- **Ressourcenbilanz je Allokationsstrategie (`AP 11.5` in `causal_ground_truth_benchmark.py`, `run_v56_ap11_benchmarks_and_verify.py`):**
  - Ausweis von vergebenen Zugangsangeboten (`k`), realisierten Teilnahmen ab Semester 3, verbrauchten Beratungs-/Tutoriumsstunden (`kosten_h`), verhinderten Abbrüchen je `100` Angebote und je `1.000` Förderstunden sowie Stunden-Budget-Greedy-Allokation (`hour_budget_greedy_comparison_at_10pct_hours`).
- **Kontrolliertes Mechanismus-Experiment zur psychosozialen Noten-Rückkopplung (`AP 11.8` in `config.py`, `engine.py`, `run_v56_ap11_benchmarks_and_verify.py`):**
  - Optionale Schalter `soz_int_grade_feedback_fail` und `soz_int_grade_feedback_pass` (Default `0.0`, Hash-kompatibel mit DGP V5.1) sowie Multi-Seed-Prüfung (`R = 20` Seeds auf `S00_placebo_null` + aktiver Kontrast `S19_psych_grade_feedback`), wie Noten-Rückkopplung und reduzierte exogene Random-Walk-Drift die `standard`–`oracle`-Lücke auf `psychosozial` verringern.
- **Umstellung der Referenzberichte & Startseiten-SVG auf `DGP V5.1` (`AP 11.6` & `AP 11.7` in `render_v5_reports.py`):**
  - Umstellung aller aktiven Referenzberichte auf die `*_v51`-Artefakte, Startseiten-SVG mit Multi-Seed-Unsicherheitsbändern (`p2,5–p97,5`) und gepaartem Differenz-Panel gegenüber der 2-Variablen-Regel sowie Entflechtung von Multi-Seed-Mitteln und Einzellauf-Tabellen.

### Fixed
- **Exakte IV-Estimand-Trennung unter Ausschlussverletzung, Rangprüfung & `R = 100` (`AP 11.2` in `iv_encouragement.py`):**
  - Umbenennung des Einladungskontrasts auf Compliers in `complier_assignment_effect_pp`; Simulation einer vierten synchronisierten Gegenwelt **`world_direct_only`** (`Z = 1` direkter Effekt ohne Teilnahme-Impuls, Teilnahme identisch zu `Z = 0`) zur exakten Zerlegung `complier_assignment_effect_pp = direct_effect_compliers_pp + true_treatment_late_pp`.
  - Explizite Rang-, Varianz- und Konditionsprüfung in `_hc1_2sls_checked` und `estimate_iv_models` (`identification_status in {"ok", "weak_instrument", "not_identified"}`, `null` bei Nicht-Identifikation gemäß Zero-Imputation-Policy), parameterneutrale JSON-Schlüssel `reference_run` / `multiseed`, externe Pfadauflösung `_rel_posix_or_abs` und Ausbau auf `R = 100` Multi-Seed-Replikationen.
- **Fehlerzustands-Trennung im Quickstart & Entfernung veralteter Orakel-Aliase (`AP 11.3` & `AP 11.4` in `run_quickstart_demo.py`, `causal_ground_truth_benchmark.py`, `tests/test_review5_contracts.py`):**
  - Trennung der optionalen `[dl]`-Abhängigkeitsprüfung vom GRU-Trainingsaufruf (`gru_status in {"ok", "skipped_missing_dependency", "failed"}` + `gru_error` in `quickstart_summary.json` und nicht-null Exit bei Trainingsfehlern), Entfernung von `oracle_true_cate` / `oracle_feature_cate` aus neuen Policy-Ausgaben und fünf neue Vertragstests in `tests/test_review5_contracts.py`.

## [V5.5.0 KI-gestütztes Code-/Methoden-Review #4 & Internes Fresh-Eyes-Audit (`AP 10`): Simulator `DGP V5.1` (SplitMix64-CRN, N1-Fachbonus-Fix, Curriculum-Konsistenz), Zero-Leakage Feature-Builder, Strict Twin `R12/R13` & Core-Only CI] - 2026-12-09
### Added
- **Simulator-Upgrade auf `DGP V5.1` (`config.py`, `engine.py`, `export.py`, `sensitivity_grid.py`):**
  - Welt-invariante 64-Bit-SplitMix64-*Common Random Numbers* (`_keyed_uniform`, `_keyed_std_normal`) pro `(student, fachsemester, slot_key)` für Angebotsannahme, Zeitausnahmen, Modulabwurf, sozialen Drift und Semester-Dropout -> verhindert jegliche Desynchronisation bei unterschiedlicher Prüfungslast zwischen Parallelwelten (`N2`).
  - Parameter- und schichtidentischer Keras/PyTorch-Zwilling **`R12`/`R13`** (`37.026` Parameter auf dem 5-Studiengänge-Referenzdatensatz `S01_baseline`, symmetrische CPU-Thread-Fixierung `--n_threads`, Trennung von Warm-up-Epoche 1 und Steady-State-Epochenzeit, `--twin_multiseed 5`) in `run_architecture_ablation.py` sowie automatische Hardware-/Paketversions-Telemetrie in `write_run_manifest` (`table_renderer.py`).
  - Zwei IV-Identifikations-Stresstests (`weak_instrument` und `violated_exclusion_direct_effect`) inkl. exakter Clopper-Pearson-95%-Binomial-Konfidenzintervalle in `iv_encouragement.py` sowie `oracle_dr_aipw_uptake_cate` und `fixed_propensity=0.5` im Policy-Benchmark.
  - Zweistufiger GitHub-Actions-CI-Workflow (`core-contracts` mit `pip install -e ".[dev]"` ohne DL-Abhängigkeiten + `dl-contracts` mit `pip install -e ".[dl,dev]"`) sowie zerstörungsfreie Über-Nacht-Skripte `scripts/run_lxc_v51_overnight.sh` (`PythonLXC`) und `scripts/run_local_v51_overnight.ps1`.

### Fixed
- **Beseitigung des fachlichen First-Gen-Phantom-Bonus (`N1`) & Curriculare Konsistenz (`N8`):**
  - `p_erst_bonus` wird bei `fachlich` nur noch addiert, wenn mindestens ein zugeordnetes Modul geplant ist (`is_fach_elig`), wodurch ~39.500 wirkungslose 30-Stunden-Teilnahmen entfallen und `Welt I` ohne Nachkalibrierung das Fach-Volumen von `Welt A` trifft.
  - Dritter Fehlversuch in `Bachelorarbeit` (wie `Wahlpflicht`) führt konsistent zu `exmatrikuliert = True`; Studienabschluss erfordert `cp_bestanden >= cp_gesamt`; `simulate_scenario_universes` unterstützt `"I"` und `"B_t2"` direkt.
- **Elimination von drei Zeitfenster- und Risk-Set-Lecks (`N3`, `N4`, `N5` in `aggregate.py` & `feature_builder.py`):**
  - Deterministische `pruefung_id`-Sortierung über alle drei Backends (`duckdb`, `pandas`, `numpy`); `strict_after_t0` standardmäßig `True` für `t0 > 0`; strikt prä-semesterliche (`< fachsemester`) Verzögerung aller Versuchs-, Schwierigkeits-, Prüfungs- und Latenzmerkmale in `build_semester_panel_df`, `build_semester_sequence_tensor`, `build_exam_panel_df` und `build_exam_sequence_tensor`.
- **DML-Cross-Fitting, semesterweise MSM-Trunkierung & Zero-Imputation-Bereinigung (`torch_dml.py`, `torch_msm.py`, `causal_ground_truth_benchmark.py`):**
  - Getrennter innerer `GroupShuffleSplit` für Nuisance-Early-Stopping in `torch_dml.py`, semesterweise `[1%, 99%]`-Trunkierung stabilisierter IPTW-Gewichte inkl. ESS-Diagnostik, zufälliges Tie-Breaking bei identischen Policy-Scores und konsequenter Ersatz degenerierter `0.0`-Fallbacks durch `None`.

## [V5.4.0 KI-gestütztes Code-/Methoden-Review #3 (`AP 9`): Kryptografische Branch-Cache-Validierung, Mehrsemester-Regime-Pilot, Exakte Hypergeometrische Lotterie & Budget-Crossover-SVG] - 2026-12-07
### Added
- **Kryptografische Kohorten- & Konfigurations-Validierung für `branched_landmark_t{t0}` (`export.py`, `sensitivity_grid.py`, `tests/test_review3_contracts.py`):**
  - `generation_metadata.json` (Schema `1.1`) speichert nun deterministische SHA-256-Fingerabdrücke über die simulierte Startkohorte (`cohort_sha256` über `studierenden_id`, `studiengang_id`, `hzb_note`, `erwerbstaetigkeit_std`, `motivation_initial`), die wirksamen Simulationsparameter (`config_sha256`), `population_seed` sowie sanitisierte relative Skriptpfade.
  - Jede Materialisierung oder Simulation von `branched_landmark_t{t0}.csv` erzeugt eine Sidecar-Datei `branched_landmark_t{t0}.meta.json`. `get_or_create_validated_branched_landmark` prüft `universe_A_cohort_sha256`, `config_sha256`, `population_seed` und `t0` live gegen `universe_A` und verwirft veraltete Caches deterministisch; korrupte `generation_metadata.json`-Dateien werfen `ValueError` statt still auf `CONFIG` zurückzufallen.
- **Beobachtbarer `50/50`-Mehrsemester-Regime-Pilot (`pilot_regime_cate`) & expliziter 5-Spalten-Design-Steckbrief (`causal_ground_truth_benchmark.py`, `run_overnight_extensions_v5.py`, `render_v5_reports.py`):**
  - Klare Trennung zwischen 1-Semester-Beobachtungsteilnahme (`treat_s3` in `Welt A` als beobachtbare Ranking-Heuristik) und dem evaluierten 14-semestrigen Angebotsregime (`Welt A` vs. `Welt B_t2`, Sem. 3–16), ergänzt um `pilot_regime_cate` (`standard`-Features $X_{\le 2}$ ohne `hidden_*`, trainiert auf einem randomisierten `50/50`-Mehrsemester-Zugangspiloten über `S01_baseline` und alle `R = 20` Multi-Seed-Läufe).
- **Deterministische Startseiten-Vektorgrafik, Stratum-Gegenprobe & Realisierte Förderstunden (`docs/assets/policy_budget_crossover_v5.svg`, `world_I_realized_volume_audit.json`):**
  - Automatisch aus `STAGE2_JSON` gerenderte SVG-Budgetkurve (`5 %..30 %` Kontingent, 0 Byte Git-LFS), arithmetische Stratum-Gegenprobe (`3937 − 111 = 3826` auf `N = 50000`) im `README.md`, exakte Stundenbilanz (`total_realized_hours` nach `kosten_h`) für `Welt A`, `Welt I` und `Welt I_vol` sowie `Config-SHA` in allen Manifest-Fußzeilen.

### Fixed
- **Analytischer hypergeometrischer Lotterie-Erwartungswert & präzise Obergrenzen-Semantik (`causal_ground_truth_benchmark.py`):**
  - Vereinheitlichung von Lotterie-Punktwert, `lift_vs_random` und Bootstrap-Kontrast auf den exakten hypergeometrischen Erwartungswert $(k_{\text{budget}} / N_{\text{test}}) \cdot \text{ARR}_{\text{voll}}$ inkl. geschlossener Realisierungsstreuung `lottery_realization_sd_arr_pp`.
  - Trennung von `full_access_vs_no_access_arr_pp` und `theoretical_max_positive_arr_pp` (erklärt Werte `> 100 %` von `share_of_full_access_effect_pct` bei Ausschluss Geschädigter $g_i = -1$), Einführung von `oracle_features_paired_learner` und expliziter Kennzeichnung `ci95_uncertainty_scope = "conditional_test_bootstrap_fixed_models"`.
- **Token-genauer `@prov-const`-Scope & dynamische Quickstart-Selbstbeschreibung (`provenance_auditor.py`, `run_quickstart_demo.py`):**
  - `<!-- @prov-const: ... -->` maskiert nur noch das unmittelbar davorstehende Zahl-/Code-Token statt der gesamten Zeile (`@prov-const-line` bleibt historischen Fehlerzitaten im Berichtsheft vorbehalten); `demo_note` in `run_quickstart_demo.py` übernimmt `n_students` und `pop_seed` dynamisch und schreibt `quickstart_summary.json`.

## [V5.3.0 & V5.2.0 KI-gestützte Code-/Methoden-Reviews #1 & #2, Ganzzahl-Provenienz, 10-Welten-Grid, Falsifikation & Encouragement-IV] - 2026-12-07
### Added
- **Erweiterung des Zahlen-Provenienz-Auditors auf empirische Ganzzahlen & Fallzahlen (`src/deepsupport/evaluation/provenance_auditor.py`, `tests/test_provenance_and_prose_audit.py`):**
  - Prüft neben Dezimalzahlen nun auch 3- bis 7-stellige empirische Anzahlen sowie explizite Stichprobenzuweisungen (`N = ...`, `N_test = ...`, `n = ...`) gegen JSON-Artefakte und erkennt fehlerhafte Fallzahlen (wie den hartcodierten Alt-Header `$N_{\text{test}}=7721$` statt `6918`) deterministisch als `MISSING_PROVENANCE`.
- **Echte Potential-Outcome-Obergrenze (`omniscient_outcome_bound`) & Volumenkalibrierte Kontrollwelt `Welt I_vol` (`causal_ground_truth_benchmark.py`, `scripts/archive/run_v53_review2_fixes.py`):**
  - Klare Trennung zwischen `oracle_feature_cate` (GBDT-Modell mit latenten `hidden_*`-Zuständen an $t_0 = 2$) und der theoretischen Potential-Outcome-Obergrenze `omniscient_outcome_bound` (kennt individuelle $Y_i(B_{>2}) - Y_i(A_{>2})$).
  - Zusätzliche Zufalls-Kontrollwelt `Welt I_vol` (`world_I_realized_volume_audit.json`), die auf 100 % der realisierten Teilnahmen von `Welt A` nachkalibriert ist, sowie exakter Semester-2-Gegenfaktum-Test `do(I(A_{2,k}>0)=1)` (`exact_estimand_match = True` für `Oracle 1-Schritt G-Computation`).
  - Endstatus-Zerlegung (`abgeschlossen`, `abgebrochen`, `exmatrikuliert`, `zeitueberschreitung`) und Sensitivitätslauf mit strenger administrativer Rechtszensierung an Semester 16 (`right_censor_timeout = True`).
- **Zwei neue `@prov`-verifizierte Synthesedokumente & CI-Integration (`.github/workflows/ci.yml`, `render_v5_reports.py`):**
  - Dedizierte Überarbeitung von `LIMITATIONEN_FUTURE_WORK.md` auf DGP V5.0/V5.3 (inkl. Rolle der Parallelwelten-Ground-Truth und `Realism-Mode`-Sozialnetzwerk-Roadmap).
  - Neue 7-Stufen-Synthese `docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md` (`Naiv` -> `Statisch blind` -> `Zeitgleiche Mediator-Falle` -> `Dynamisch notenblind` -> `Verzögert prev` -> `Kumulativ cum` -> `Oracle` + 16-Sem.-Rollout & Encouragement-IV auf `S00_placebo_null` und `S01_baseline`).
- **DGP V5.2 Komplett-Konsolidierung (`AP 0 – AP 8`):**
  - `16 Szenarien × 10 Welten` (`8.000.000` Verläufe inkl. `Welt I` und Verzweigungswelt `Welt B_t2`), `R = 50` Multi-Seed-ADEMP (`multiseed_v5`), `45/45` LXC-Kontrastszenarien (`S07, S08, S11, S02, S03`), `R0–R11` Ceteris-Paribus-Teil-Ablation, Falsifikationswelten (`S00_placebo_null`, `S17_harmful_overload`), Encouragement-IV-Brücke (`iv_encouragement.py`) und englische Kurzfassung (`docs/EXECUTIVE_SUMMARY_EN.md`).
  - Statistische Korrektheits-Unit-Tests für Kausalschätzer unter RCT-Zuweisung und scharfer Nullwelt in `tests/test_causal_estimators.py`.

### Fixed
- **Vereinheitlichung der 2-Variablen-Verwaltungsregel über Referenz- und Multi-Seed-Läufe (`causal_ground_truth_benchmark.py`, `run_overnight_extensions_v5.py`):**
  - Behebt einen stillen Spaltennamen-Fallback (`"cum_gpa_bisher" in df_te.columns`), durch den die 2-Variablen-Regel im Multi-Seed-Lauf auf `hzb_note + 0,6 * erwerbstaetigkeit_std` zurückfiel (`6,5` statt `~12,7` pro `1.000`). Einführung von `compute_admin_rule_2var_t2` (`gpa_s1s2 + 0,5 * fails_s1s2`) ohne Fallback und vollständige Neuauswertung aller 20 Seeds in Stage 2 und Stage 3.
- **Kleinere Code- & Pfad-Korrekturen aus externem Review #2:**
  - `exclusion_noncomplier_max_abs_diff` in `iv_encouragement.py` von `np.mean` auf `np.max` korrigiert, literalen `2.5`-Fallback in `engine.py` entfernt und alle `data_dir`-/Manifest-Pfade auf relative POSIX-Pfade normiert.

## [V5.0.0 & V4.2.5 Post-Refactor Gesamt-Benchmark, Kausales Policy-Targeting & DGP Version 5] - 2026-10-17 / 2026-10-18
### Added
- **Vollständige DGP-V5.0-Generierung ($N = 50{,}000$, 8 Universen A–H) & 34-Schritte-Modell-Benchmark (`docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md`):**
  - Generierung aller 8 kontrafaktischen Parallelwelten (`data_v5_grid/S01_baseline/`, `seed=99999`) und DuckDB-Voraggregation via `src/deepsupport/runners/run_v5_generation_and_benchmark.py`. Exakte V5.0 Ground Truth: Universum A $= 27{,}82\,\%$ Dropout vs. Universum B $= 35{,}47\,\%$ Dropout ($\text{ARR}_{A \text{ vs. } B} = +7{,}65\,\text{pp}$, $\text{RR}_{A/B} = 0{,}7843$, $\text{NNT} = 13{,}1$).
  - Kompletter 34-Schritte-Trainings- und Evaluationslauf über alle 6 Modellfamilien auf `data_v5_grid/S01_baseline/universe_A` (`outputs/S01_baseline_v5/`, `34/34 PASSED`) mit systematischem Diskriminations- und Deconfounding-Gewinn gegenüber DGP V4.1 (`Extended Cox oracle` C-Index $+3{,}08\,\text{pp}$, `Keras Exam Survival GRU` ROC-AUC $+2{,}17\,\text{pp}$ auf `0,9008`, `PyTorch Exam Survival GRU` `0,9054`, `Landmark Representation Learning` $R^2 +5{,}39\,\text{pp}$ auf `0,8404`).
- **Vollständige Modell-Gegenüberstellung V4.2.5 (`docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_gesamt_v425.md`):**
  - Kompletter Neu-Lauf aller 34 Benchmark-Schritte (>25 Modelle über alle 6 Familien in Keras 3 & PyTorch 2.x) via `src/deepsupport/runners/run_post_refactor_benchmark_s01.py`.
  - Side-by-Side-Abgleich Pre-Refactor (V4.2) vs. Post-Refactor (V4.2.5) sowie Dual-Framework-Paritätsanalyse Keras 3 vs. PyTorch 2.x.
- **Vereinheitlichter Kausaler Ground-Truth & KI-Policy-Targeting Benchmark (`src/deepsupport/evaluation/causal_ground_truth_benchmark.py`, `docs/03_evaluations_and_benchmarks/causal_ground_truth_benchmark.md`):**
  - Direkter Abgleich aller 6 Kausalschätzer gegen die exakte Parallelwelten-Ground-Truth (Universum A vs. B/F/G/H).
  - Nachweis, dass KI-gestütztes Targeting bei identischem Förderbudget ($31{,}8\,\%$ Kontingent) **$2{,}39\times$ mehr Studienabbrüche verhindert** als eine Gießkannen-Vergabe ($-4{,}24\,\text{pp}$ vs. $-1{,}78\,\text{pp}$).
- **DGP Version 5.0 Rollout (`src/deepsupport/data_engine/config.py`, `src/deepsupport/simulation/engine.py`):**
  - Entfernung aller 3 historischen V1–V3 Zombie-Parameter (`gewicht_erwerb`, `gewicht_motivation_rauschen`, `gewicht_integration_rauschen`).
  - Explizite Aufnahme aller 5 Szenario-Schalter (`overload_penalty_factor`, `overload_penalty_cap`, `support_kosten_faktor`, `rct_support_uptake`, `disable_apathy_dampening`) sowie Parametrisierung von >25 vormals hartcodierten *Magic Numbers* in `CONFIG`.
  - Empirische Rekalibrierung: $\kappa_{\text{Motivation}} = \kappa_{\text{Integration}} = 9{,}0$ ($\sigma_{\text{total}} = 0{,}1637$, behebt den V4.1-Varianzkollaps), Zero-Inflated Beta Erwerbstätigkeit nach 22. DSW-Sozialerhebung ($37{,}3\,\%$ bei $0\,\text{h}$, Median $15{,}0\,\text{h}$), $28\,\%$ Migrationsquote und fachbereichsspezifische Destatis-Frauenanteile in `STUDIENGAENGE`.
  - Bereitstellung von `get_v41_legacy_config()` für direkte V4.1-vs.-V5.0-Replikationsvergleiche.
- **Automatisierte Unit-Test-Suite (`tests/`, 23 Tests):**
  - 5 Testmodule (`test_survival_losses.py`, `test_causal_estimators.py`, `test_data_splits_and_scaling.py`, `test_metrics_logger.py`, `test_simulation_v5.py`) mit 23 Unit-Tests (`Ran 23 tests in 14.05s — OK`).

### Fixed
- **Breslow Float32 Log-Sum-Exp Underflow & Counting-Process Left-Truncation (`extended_deepsurv.py`, `deep_survival.py`, `survival.py`):**
  - Behebt den Float32-Overflow/Underflow in `tf.cumsum(tf.exp(y_pred))` bei $N \approx 35.000$ Zeilen durch numerisch exaktes Log-Sum-Exp-Centering und exakte Anderson-Gill-Risikomengen ($t_{\text{start},j} < t_i \le t_{\text{stop},j}$). Keras Extended DeepSurv springt von `ROC-AUC = 0.5621` auf **`0.7852`** (`+22.3pp`) bzw. **`0.8692` (Oracle, `+31.8pp`)** und `C-Index = 0.9039`.
- **Competing-Risks Softmax & $F_1(\tau)$ (`dynamic_deephit.py`):**
  - 3-Zustands-Softmax (`Survive`, `Dropout`, `Graduation`) garantiert $\sum_k P_k \equiv 1$ und evaluiert die spezifische Dropout-CIF $F_1(\tau)$ (`ROC-AUC: 0.5924 -> 0.8920`).
- **Multivariate Robinson-Gleichung, Liang-Zeger Cluster-SEs & Multinomialer Bootstrap (`dml_orthogonal.py`, `dml_transformer.py`, `torch_dml.py`):**
  - Gemeinsame Schätzung korrelierter Förderpfade, student-geclusterte Sandwich-Standardfehler und multinomialer Cluster-Multiplizitäts-Bootstrap (`rng.multinomial` statt deduplizierendem `.isin()`).
- **3D-Sequenzskalierung, Mask-Propagation & Hurdle-Regression (`feature_builder.py`, `deep_transformer_regression.py`, `baseline_regressors.py`):**
  - `scale_3d_sequences` für alle Keras-3D-Tensormodelle aktiviert; `SinCosPositionalEncoding` propagiert `_keras_mask`; zweistufige Hurdle-Architektur (`graduates_only=True`) eliminiert die künstliche `3.0`-Imputation bei Studienabbrechern (`MLP-Regressor R²: 0.5223 -> 0.8695`).

## [V4.2.5 Config-Audit, DGP-Leerstellen & V5-Roadmap] - 2026-09-09
### Added
- **Systematischer Config-Audit & V5-Roadmap (`docs/04_causal_and_simulation/config_audit_und_v5_roadmap.md`):**
  - Vollständiger Codeabgleich aller 32 Einträge in `CONFIG` gegen `src/deepsupport/simulation/engine.py`.
  - Aufdeckung historischer "Zombies": `gewicht_erwerb` (durch Zeitkontomodell funktionslos), `gewicht_motivation_rauschen` und `gewicht_integration_rauschen` (durch Beta-Verteilung verwaist).
  - Identifikation von 5 "heimlichen" Defaults in `engine.py` (`overload_penalty_factor`, `overload_penalty_cap`, `support_kosten_faktor`, `rct_support_uptake`, `disable_apathy_dampening`), die in `CONFIG` fehlten.
  - Vollständiger Katalog von über 25 hartcodierten Parametern (*Magic Numbers*) in Merkmalsgenerierung, Zeitkonto, Supportlogik und Dropout-Berechnung.
- **Empirischer Kalibrierungsplan für Version 5:**
  - Motivation: Rekalibrierung von $\kappa=20{,}0$ auf $\kappa=9{,}0$ ($\sigma \approx 0{,}15$), gestützt auf psychometrische Normdaten (Academic Motivation Scale AMS, SELLMO).
  - HZB-Note: KMK-/Destatis-Abiturnotennormierung ($\kappa=6{,}5$, Bundesdurchschnitt $2{,}40$).
  - Erwerbstätigkeit: Zero-inflated Modellierung nach 22. DSW-Sozialerhebung ($37\,\%$ bei $0\,\text{h}$, Erwerbstätige mit Modus $15\,\text{h}$, 20h BAföG-Knick).
  - Migrationshintergrund & Geschlecht: Anpassung auf $28\,\%$ Migrationsquote und studiengangsspezifische Geschlechtermatrizen aus Destatis Fachserie 11.
- **Backlog-Spezifikation (Nice-to-Have):**
  - Dynamische Motivations-Trajektorien als akkumulierter Entfremdungsprozess nach der Erwartungs-Wert-Theorie (Eccles & Wigfield; Heublein et al. 2017/2022).
  - Realism-Mode: Informelle Lerngruppen- und Peer-Netzwerkbildung zur Workload-Pufferung (Tinto-Modell).
- **Aktualisierung von Projekt-Roadmaps:**
  - `ToDo.md` und `LIMITATIONEN_FUTURE_WORK.md` um V5-Phasenplan und Backlog-Einträge erweitert.

## [V4.2.4 Systematische Verteilungsanalyse & Falsifikation der Apathie-Hypothese] - 2026-09-09
### Added
- **Systematische Verteilungs- & Clipping-Analyse (`docs/04_causal_and_simulation/systematische_verteilungsanalyse_v36_vs_v41.md`):**
  - Empirischer $N=50.000$-Vergleich aller Merkmale zwischen V3.6 und V4.1 (Wasserstein-Distanzen, 2-Sample Kolmogorov-Smirnov-Tests, Momente, Quantile, Randaufstauung).
  - Aufdeckung des selektiven Varianz-Kollapses: Während `hzb_note` (Std-Ratio $99{,}98\,\%$) und `alter` ($101{,}82\,\%$) exakt kalibriert wurden, halbierte sich die Standardabweichung von `motivation` ($0{,}2389 \to 0{,}1216$, Ratio $50{,}89\,\%$) und `soziale_integration` ($0{,}2381 \to 0{,}1155$, Ratio $48{,}53\,\%$) durch eine fehlerhafte Rauschannahme ($\sigma=0{,}10$ statt $0{,}25$) in der historischen `calc_kappa.py`.
- **Szenario S16 (`S16_no_apathy_dampening`) & Falsifikation der Apathie-Hypothese:**
  - Implementierung von `disable_apathy_dampening: bool` in `engine.py`, `simulation_v4.py`, `sensitivity_grid.py` und `run_v4_simulation_grid.py`.
  - Empirischer Nachweis auf $N=20.000$ (identischer Seed): Die Apathie-Dämpfung ändert den Selektionsgap in Semester 1 um exakt $0{,}0000$ und im Gesamtverlauf um nur $-0{,}0062$. Die Hypothese, sie sei Hauptursache der V3.6/V4.1-Entzerrung, ist damit eindeutig falsifiziert.
- **Integration des ThinkCentre LXC Full Runs ($N=50.000$, 40 Epochen DML):**
  - Übernahme der LXC-Ergebnisse via Git: H3 (nicht-lineare Cox-Dynamik) hochsignifikant bestätigt ($p < 10^{-15}$, Schutz in vulnerabler Gruppe $HR = 0{,}9927$ vs. Overall $HR = 1{,}0601$).

## [V4.2.3 Hypothesen-Falsifikation & Datenprovenienz-Engine] - 2026-09-08
### Added
- **Projekt-Skill `hypothesis-falsifier` (`.agent/skills/hypothesis-falsifier/SKILL.md`):**
  - Standardisiertes 5-Stufen-Protokoll: Claim Extraction → Formal $H_0/H_1$ Specification → Falsification Criteria & Bounds → Standalone Verification Execution → Decision Matrix & Documentation.
  - Verhindert narrative Spekulation und Post-hoc-Rationalisierungen bei unerwarteten Modell- und Simulationsergebnissen.
- **Automatische Datenprovenienz & Generator-Lineage (`src/export.py`):**
  - Jeder Datenexport via `exportiere_csv()` erzeugt ab sofort automatisch eine `generation_metadata.json` mit Git-Commit, Branch, Dirty-Flag, UTC-Zeitstempel, aufrufendem Skript, Interpreter-Pfad und vollständigem Konfigurations-Dump.
  - Systematisches Zuordnungsdokument in `docs/04_causal_and_simulation/datenprovenienz_und_generator_zuordnung_v36_v41.md`: Lückenlose Zuordnung von V3.1/V3.2 (`output_dl_v2`), V3.6 Clean (`src/output_dl_v36_clean`) und V4.1 Baseline S01 (`data_v4_grid/S01_baseline`).
- **Hypothesen-Untersuchungs-Suite (`src/deepsupport/runners/run_hypothesis_investigation.py` / `run_hypothesis_investigation.py`):**
  - Einheitlicher Runner zur systematischen Überprüfung der drei DGP- und Modell-Hypothesen H1 (Dosis-Skalierung auf V3.6), H2 (Dosis-Halbierung auf V4.1) und H3 (Nicht-lineare Schwellenwert-Dynamik im Extended Cox).
  - Unterstützt `--mode test` (schneller Testlauf auf kleiner Batch mit Subsampling/5 Epochen) und `--mode full` (vollständiger Nachtlauf für ThinkCentre/EliteDesk).
  - Vollständige Verzeichnis-Isolation (`output_hypothesis_test_quick/` bzw. `output_hypothesis_investigation/`), kein Überschreiben bestehender Primärdaten.
- **Empirische Ergebnisse des Testlaufs (Small Batch, Exit-Code 0):**
  - **H3 (Nicht-lineare Cox-Dynamik): CONFIRMED.** Der lineare Extended Cox schätzt aggregiert $HR = 1.0952$ ($p < 0.001$), während die vulnerable Subgruppe (Motivation $< 0.40$) auf $HR = 1.0300$ absinkt ($\Delta = -0.0652$). Belegt, dass lineares Pooling über nicht-lineare Schwellenwerte den Schutzeffekt maskiert.
  - **H2 (Dosis-Halbierung V4.1 S02): CONFIRMED.** Im Szenario S02 (Dosis $+0.05$ statt $+0.10$) schwächt sich der DML-Schutzeffekt von $HR = 0.8500$ ($-15\%$ Risiko) signifikant auf $HR = 0.9385$ ($-6.2\%$ Risiko) ab.
  - **H1 (Dosis-Skalierung V3.6): FALSIFIED für überfachlichen Support ($HR = 1.0001$).** Beweist mikro-empirisch, dass in V3.6 die massive Selektionskluft ($\Delta = -0.2715$) ohne das in V4.1 eingeführte Apathy-Dampening selbst durch eine 5-fache Dosis nicht allein kompensiert werden kann (beim fachlichen Support sank das HR hingegen auf $0.9287$).

### Fixed
- **Auflösung des historischen 1.064-Opfer-Rätsels:**
  - Aufklärung, dass die 1.064 Studierenden, die durch fachlichen Support abgebrochen haben, aus der frühen Version V3.1/V3.2 stammten. In V3.6 Clean war diese Zahl durch den stochastischen Puffer bereits auf 67 geschrumpft, in V4.1 Baseline beträgt sie 207 bei gleichzeitig 1.672 geretteten Studierenden.
- **Modulare Importe & Rückwärtskompatibilität:**
  - Wiederherstellung von `src/models.py` und `src/config.py` (Weiterleitung auf `deepsupport.data_engine.config`), Behebung von Pfad-Präzedenzen zwischen `src/` und `legacy_code/`.

## [V4.2.2 OOP Evaluator Architecture & Knowledge Graph] - 2026-09-06
### Added
- **5 OOP Evaluator-Klassen (`src/deepsupport/evaluation/metrics_logger.py`):**
  - `SurvivalEvaluator`: ROC-AUC, PR-AUC für alle Klassen (Dropout $y=1$ und Non-Dropout $y=0$) mit horizontaler Baseline $\pi_0$, Brier Skill Score ($BSS = 1 - B/B_{\text{ref}}$), Harrell's C-Index, Balanced Accuracy, F1.
  - `RegressionEvaluator`: $R^2$, adj. $R^2$, RMSE, MAE, MedianAE, Explained Variance, Max Error, Parity Plot, Residuen-Histogramm.
  - `MulticlassEvaluator`: Makro-/Weighted-F1, Balanced Accuracy, One-vs-Rest ROC-AUC, OvR PR-AUC je Einzelklasse, zeilennormalisierte Confusion Matrix.
  - `CausalEvaluator`: Dual-CI-Berechnung (sowohl asymptotische Delta-Methode als auch Bootstrap Percentile CIs), Hazard Ratios, prozentuale Risikoreduktion, visualisierter Forest Plot.
  - `DualHeadEvaluator`: Multi-Task Evaluator für autoregressive Architekturen (separater Noten- und Bestehens-Head mit gemeinsamer, prefix-separierter JSON).
  - 100%ige Abwärtskompatibilität aller bestehenden Hilfsfunktionen (`save_metrics`, `plot_roc_curve` etc.).
- **Projekt-Evolution & Kritische Gesamtevaluation (`docs/08_project_evolution/`):**
  - `DeepSupport_Projektentwicklung.md`: Ausführliche Rekonstruktion aller 4 Projektphasen (DE → DA → DL → V4.2) und Identifikation offener Fäden.
  - `DeepSupport_Kritische_Bewertung.md`: Unabhängiges Review mit 8-dimensionaler Bewertungsmatrix (Gesamtnote 8/10) und klaren wissenschaftlichen Empfehlungen.
- **Agenten-Regelsystem (`AGENTS.md`, `GEMINI.md`, `.agent/rules/python_environment.md`):**
  - Verbindliche Richtlinien für Coding-Agenten zur automatischen Nutzung des whitelisted venv `C:\GitHub_public\.venv`.

### Changed
- **Rollout auf alle 14 Modellskripte (`src/deepsupport/models/`):**
  - Sämtliche Modellskripte (Semester GRU/Transformer, Exam GRU/Transformer, Dynamic DeepHit, Extended DeepSurv/Cox, Deep Survival, Baseline Classifiers/Regressors, Autoregressive Dual-Head, DML Orthogonal/Transformer) auf typisierte Evaluatoren umgestellt.
- **Systematisches Markdown-Cross-Linking (59 Dateien, Tier 1–3):**
  - Alle 10 Kern-Dokumente (Tier 1) mit relativen GitHub-Links und `## Verwandte Dokumente`-Tabellen ausgestattet.
  - Alle 7 Sensitivitäts-Synopsen (Tier 2) wechselseitig mit der Master-Synopse und Nachbardimensionen verknüpft.
  - Alle 34 Walkthroughs und 5 Conversation Logs (Tier 3) mit standardisiertem YAML-Frontmatter und Git-Zeitstempeln archiviert.

### Fixed
- **Windows Application Control Bypass:**
  - Identifikation des Fehlers `ImportError: DLL load failed while importing _core` bei nativem SciPy-Aufruf über System-Python; vollständige Behebung durch Umstellung auf das whitelisted Virtual Environment `C:\GitHub_public\.venv`.
- **Terminal Encoding CP1252:**
  - Ersetzung von Sonderzeichen (`π₀`, `τ`, `→`) in den Summary-Printausgaben durch ASCII-Entsprechungen zur Vermeidung von `charmap`-Codec-Abbrüchen auf Windows-Konsolen.
  - Smoke-Test-Suite für alle 5 Evaluatoren erfolgreich verifiziert (**5/5 Tests PASSED**).

## [V4.2.1 Full Grid Completion & Heavy Suite Härtung] - 2026-09-04
### Completed
- **Master Feature Grid Run (S01–S15):**
  - Alle 15 Simulationsszenarien × 15 Modelle = **225 Modelle** zu 100% fehlerfrei trainiert und geloggt (Laufzeit: 23,5 Stunden, Exit-Code 0).
  - Umfassende Metriken (PR-AUC, ROC-AUC, Brier Score, Counterfactual RRs) über alle 15 Welten archiviert in `output_v4_models/`.
- **Heavy Deep Suite & Synopse (S01, S07, S08):**
  - Autonome Ausführung auf Homeserver LXC-Cluster (Lenovo ThinkCentre M70q) für S01, S07, S08 abgeschlossen.
  - Step 2 (`eval_autoregressive_fail.py`) und Step 4 (`landmark_prediction.py`) mit Bugfixes für `StandardScaler` und `HistGradientBoosting` re-evaluiert.
  - Deep Transformer mit Sin/Cos Positional Encoding übertrifft GRU konsistent um $+0.08$ bis $+0.25$ $R^2$ auf Exam-Level.
  - Landmark Representation Learning belegt, dass Transformer-Embeddings nach 2 Fachsemestern bereits $76.5\%$ der Varianz der finalen Abschlussnote erklären.
  - Synoptische Gesamtdokumentation: `docs/03_evaluations_and_benchmarks/synopse_heavy_suite_s01_s07_s08.md`.
- **Cross-Szenario-Synopsen (S01–S15):**
  - Vollständige metrische Synopsen für Zeitkosten, RCT-Selektion, Overload-Penalty, Kombi-Szenario und die Master-Synopse über alle 225 Modelle fertiggestellt.
- **Infrastruktur:**
  - `docs/06_misc/system_and_hardware_stack.md`: Vollständige Hard- und Software-Dokumentation für Workstation (HP EliteDesk) und Cluster-Node (Lenovo ThinkCentre M70q LXC Debian).

## [V4.2 Causal Synthesis & Grid Intermediate Evaluations] - 2026-09-03
### Added
- **Synoptische Zwischenberichte (S01–S08):**
  - `docs/03_evaluations_and_benchmarks/synopse_supportwirkung_s01_s02_s03.md`: Auswertung der Supportwirkung (0.5× bis 2.0×).
  - `docs/03_evaluations_and_benchmarks/synopse_notenboost_s01_s04_s05_s06.md`: Isolierte Analyse des Notenboosts auf den fachlichen Support.
  - `docs/03_evaluations_and_benchmarks/synopse_rauschen_s01_s07_s08.md`: Rausch-Resilienz und Brier-Score-Analyse across all models.
- **Kausale Gesamtsynthese:**
  - `docs/04_causal_and_simulation/04_Kausale_Vergleichsanalyse.md`: Verifizierte empirische Auswertung mit voller Datenprovenienz (JSONs & CSVs).
  - `docs/04_causal_and_simulation/03_Uebersicht_Kausale_Ansaetze.md` & `docs/07_conversation_logs/01_History_Selection_Bias_and_Confounding.md`.

### Progress
- **V4 Grid Runner:** S01 bis S09 vollständig durchgerechnet (120 Modelle, 5 Modi, fehlerfreie Persistierung). S10 in Ausführung.

## [Unreleased / V4 Master Refactoring] - 2026-09-02
### Added
- **`deepsupport/` Package:** Vollständig modulare Architektur. Alle Keras/Scikit-Modelle wurden isoliert (`src/deepsupport/models/`).
- **Annotation Tracking Pattern:** Einführung von `docs/07_conversation_logs/` zur transparenten Aufzeichnung von Design-Entscheidungen und User-Prompts.
- **Git LFS im Archiv:** Das `archive/` Subrepo ist jetzt vollständig auf Git LFS konfiguriert, um große CSV/JSONs effizient zu verwalten.

### Changed
- **Orchestrierung (`grid_runner.py`):** Massiv gehärtet. Der Runner iteriert nun fehlerfrei über die Cross-Szenarien (`S01` bis `S15`) und trennt I/O streng (`data_root` vs `output_root`), sodass Ground-Truth-Daten nie wieder überschrieben werden.
- **Metrics Logger:** Keine `0.0`-Imputation mehr! Fehlende Werte werden strikt als `null` getrackt, um fehlerhafte Aggregationen zu unterbinden.
- **Repository Struktur:** 129 irrelevante Skripte wurden in `legacy_code/` historisiert. Das Projekt-Root-Verzeichnis ist nun 100% sauber.

### Fixed
- Alle 16 Causal Inference-Skripte wurden an die neuen Modulpfade angepasst (Regex-Massenupsdate der `.keras` Imports).
- Beseitigung diverser harter Pfade (z.B. `src/output_dl` Fallbacks im `feature_builder.py`).



## [V4.1.1 Quality Fixes] — 2026-08-30

### 1. Sample Leakage Fix (5 Skripte)
- `autoregressive_next_exam.py`: Split geändert von Zeilenebene auf Studentenebene (group-consistent)
- `autoregressive_deep_transformer.py`: Selber Fix
- `eval_autoregressive_fail.py`: Selber Fix
- `run_transfer_learning.py`: Selber Fix  
- `counterfactual_deepsurv.py`: Selber Fix
- Alle verwenden `random_state=42`, 70/15/15 Split auf `studierenden_id.unique()`

### 2. Future Leakage Fix in Feature Builder
- `feature_builder.py`: `cp_rueckstand` in Exam Tensor und Exam Panel verwendet nun `cp_cum_prev` (shifted) statt `cp_cum` (inklusive aktueller Prüfung)
- `temporal='cum'` Modus nutzt inklusiven cumsum als dokumentierte Design-Entscheidung

### 3. Oracle Feature Erweiterung
- `feature_builder.py`: `hidden_overload` und `hidden_zeit_puffer` als Oracle-Features in ALLEN 5 Build-Funktionen hinzugefügt
- `build_exam_panel_df()`: Oracle-Modus fehlte komplett, jetzt implementiert
- Oracle-Modus hat nun 5 Hidden-Features statt 3:
  - hidden_motivation, hidden_soziale_integration, hidden_erwartete_note (bestehend)
  - hidden_overload (NEU: Workload in Stunden pro Prüfung)
  - hidden_zeit_puffer (NEU: statisch pro Student, individueller Zeitpuffer)

## [V4.1 Sensitivity Grid] — 2026-08-30 — Vollständiger Sensitivitäts-Gitterlauf

### Abgeschlossen
- **Vollständiges Sensitivitäts-Grid:** 15 Szenarien × 8 Universen = 120 Simulationsläufe bei N=50.000
- **Gesamtlaufzeit:** 14,6 Stunden (52.722 Sekunden) mit `ProcessPoolExecutor` und 5 Workern
- **Szenarien** umfassen 6 Parameterdimensionen: Support-Wirkung (S02/S03), Notenboost (S04/S05/S06), Rauschen (S07/S08), Zeitkosten (S09/S10), RCT-Selektion (S11), Overload-Penalty (S12/S13/S14), plus Kombi-Szenario (S15)

### Kernergebnisse
- **Baseline (S01):** Dropout A=29,2%, B=37,1%, ARR=7,9pp, NNT=12,6
- **Perfekte RNG-Synchronisierung:** B=37,1% über alle nicht-globalen Szenarien hinweg
- **Sensitivitäts-Ranking:** Overload-Penalty (8,5pp Spanne) > Support-Wirkung (7,3pp) > Rauschen (6,4pp) > Selektion (3,5pp) > Notenboost (3,0pp) > Zeitkosten (1,2pp)
- **ARR robust** gegenüber Overload-Kalibrierung (7,3–8,4pp)
- **S15 (Kombi):** Kostenverdopplung kostet nur 0,5pp bei gleichzeitiger Wirkungsverdopplung

### Erstellte Analyseskripte
- `analyze_nachtlauf_v41.py` — Synoptische Übersicht und szenarienübergreifender Vergleich
- `paradox_analysis_v41.py` — Paradoxe Statuswechsel-Analyse
- `paradox_s02s03_detail.py` — Detaillierte S02/S03-Divergenzanalyse


## [V4.1] — 2026-08-29/30 — RNG-Synchronisierung & Feature-Restaurierung

### Hintergrund
Beim V4-Refactoring (Performance-Optimierung) gingen mehrere V3-Features
verloren, die für die kausale Interpretierbarkeit der Multiuniversen-Simulation
kritisch waren. V4.1 restauriert alle verlorenen Features.

### Restauriert
- **Per-Student-Seeds (4+1 separate RNG-Streams):** `rng_support`, `rng_social`,
  `rng_dropout`, `rng_anomalie` via `zlib.crc32(studierenden_id) ^ population_seed`.
  Vorher: ein einziger globaler `rng`-Stream → 26% RNG-Artefakt-Statusdifferenzen.
  Nachher: 9,2% Statusdifferenzen (rein kausaler Support-Effekt, 90,8% identisch).
- **Deterministisches Prüfungsrauschen:** `get_exam_noise(base_seed, modul_id, versuch)`
  als reine Funktion statt sequentiellem `rng.normal()`.
- **Pad-Draws für blockierte Angebote:** Iteration über ALLE 12 Angebote in jedem
  Universum; `rng_support.random()` wird immer gezogen, blockierte Angebote nach
  dem Draw ignoriert.
- **Carry-over fachlicher Support-Boost:** 2/3 Nachwirkung aus Vorsemestern.
- **Soziale Integration Drift:** `rng_social.normal(0, 0.05)` statt `rng.beta()`.

### Geändert
- **Overload-Penalty Cap:** Nicht mehr Default, sondern konfigurierbar via
  `overload_penalty_cap` (z.B. `0.15` in Szenario S14). Default: kein Cap.
- **`population_seed` als expliziter Parameter:** `simuliere_verlaeufe()` akzeptiert
  jetzt `population_seed` als Funktionsparameter (wie V3), statt ihn aus der Config
  zu lesen. Runner aktualisiert.
- **Support-Kosten als Faktor:** `support_kosten_faktor` (Default: 1.0) multipliziert
  die individuellen Angebotskosten, statt alle auf denselben Wert zu setzen
  (`support_kosten_override` entfernt).
- **Probabilistischer Modulabwurf:** Statt deterministischem Schwellwert steigt die
  Abwurf-Wahrscheinlichkeit sigmoid mit dem Überschuss über dem individuellen
  Zeitpuffer: `p = ueberschuss / (ueberschuss + 50)`. Eigener RNG-Stream
  `rng_workload` (Stream +5) → keine Beeinflussung anderer Streams.
- **Individueller Zeitpuffer restauriert:** `hidden_zeit_puffer` wieder als
  `Beta(μ=0.33, κ=8) × 180h` pro Student generiert (mean≈60h, std≈26h).
  Ersetzt den fixen +150h-Schwellwert.
- **PruefungsErgebnis Hidden Fields restauriert:** Alle 7 Hidden Fields wieder
  gefüllt (`hidden_overload`, `hidden_zeit_puffer`, `hidden_penalty_capped`,
  `hidden_support_capped`).
- **Butterfly-Effekt Designnotiz:** Kommentar an `get_exam_noise` dokumentiert die
  bewusste Entscheidung zur RNG-Synchronisierung zwischen Universen.

### Hinzugefügt
- **Kalibrierter RCT-Modus:** `rct_support_uptake=True` verwendet jetzt per-Typ
  kalibrierte Raten (fachlich: 0.042, überfachlich: 0.025, psychosozial: 0.023)
  statt pauschal p=0.20, um das Baseline-Teilnahmevolumen beizubehalten.
- **Konfigurierbarer Overload-Penalty-Faktor:** `cfg["overload_penalty_factor"]`
  (Default: 0.1).
- **S14 Overload-Cap-Szenario:** `overload_penalty_cap: 0.15` als Grid-Variante.
- **S15 Kombi-Szenario:** Kosten UND Wirkung verdoppelt (faktor 2 + mult 10.0).

### Nicht geändert
- V4-Features (Precompute, Zeitkonto, Super-Klausur-Boost, dynamische
  erwartete Note, Modulabwurf) bleiben unverändert.
- `simuliere_pruefung`- und `berechne_dropout`-Formeln bleiben identisch.


## [3.6.0] - 2026-08-24

### Hinzugefügt / Erledigt
- **AP0 (3-Way-Backbone & Feature-Factory):** `src/aggregate.py` unterstützt 3 austauschbare Backends (`duckdb`, `numpy`, `pandas`), `cp_attempted`-Spalte und optimierten Multi-Column Student-Join. `src/feature_builder.py` mit Vektorisierung in NumPy (34x Speedup), temporalem Switch (`temporal='prev'|'cum'`), `build_exam_panel_df`, Competing-Risks Dual-Target und flexiblen Landmark-Targets implementiert.
- **AP1 (Feature-Builder-Migration & Skript-Konsolidierung):** Alle 8 Modellklassen auf `src/feature_builder.py` umgestellt. Redundante Skripte (`*_delta.py`, `*_v2.py`) durch transparente, abwärtskompatible Wrapper ersetzt. Automatisierte Smoke-Test-Suite `src/verify_feature_migration.py` erstellt (10/10 Tests PASSED).
- **AP2 & AP4 (Master-Orchestrierung & psutil-Benchmarks):** `src/run_overnight.py` als einheitlicher V3.6 Master-Runner mit `PipelineBenchmarkTracker` (RAM-Delta & CPU-Messung pro Schritt) und automatischer HTML/Markdown-Berichterstellung implementiert.
- **AP3 (Verbose-Modus & Clipping-Diagnostik):** `ClippingTracker` in `src/simulation_v3.py` integriert; protokolliert Capping von Motivation, Integration, Overload-Penalty (Deckelung bei 0.15) und Support-Boost in `output_dl/diagnostics/clipping_report.json`.
- **AP5 (Backbone Sanity Check & Benchmark):** `src/benchmark_backbone_sanity_check.py` ausgeführt. Bit-identische Äquivalenz (0.0 Diff) aller 7 Support-/CP-Merkmale über 812.143 Zeilen bewiesen; DuckDB liefert 1.92x Speedup.
- **AP7 (Autoregressive Next-Exam-Vorhersage):** `src/autoregressive_next_exam.py` mit Dual-Head Multi-Task Architektur (GRU-Encoder + Late-Fusion) implementiert. Erreicht ROC-AUC = 0.9202 für Prüfungsbestehen und $R^2 = 0.4618$ für Noten-Regression auf 114k Test-Prüfungen.
- **AP8 (Strukturelle Mediationsanalyse):** `src/structural_mediation_analysis.py` implementiert (Imai/Pearl Framework). Zerlegt Support-Effekte in direkte (ADE) und vermittelte Leistungs-Pfade (ACME).
- **AP9 (Dokumentation & Changelog):** Vollständige Aktualisierung von `CHANGELOG.md`, `walkthrough.md` und `variablen_kausalitaet_und_temporalitaet.md`.

---

## [3.5.0] - 2026-08-23

### Hinzugefügt
- `src/feature_builder.py`: Zentrale Feature-Factory mit 5 Modi (`standard`, `gradeblind`, `blind`, `oracle`, `realistic`).
- `src/run_feature_grid_experiments.py`: Grid-Runner für 4 Modellklassen über alle 5 Modi.
- Theoretische Vorhersagbarkeits-Schranke: $R^2_{\max} = 0.7816$, Bayes-Risiko $= 0.0348$, $\text{AUC}^* = 0.8974$.
- `Artifacts/projekt_evolution_und_methodenvergleich.md`: Dokumentation der Projektgeschichte über alle Phasen.
- `Artifacts/project_index.md` & `Artifacts/dokumentation_der_dokumentation.md`.

### Behoben
- Oracle-Feature-Bug: Hardcodierte `0.5`-Werte in `aggregate.py`, `feature_builder.py` und `extended_cox_delta.py` korrigiert; dynamische $t-1$ Latenzen wiederhergestellt.
- Mermaid-Diagramm-Rendering in `projekt_evolution_und_methodenvergleich.md` repariert.

---

## [3.3.0] - 2026-08-22

### Hinzugefügt
- Universen F, G, H zur Isolation von Confounder-Strukturen (`simulate_universes_fgh.py`).
- Cross-Modal Causal Transformer-DML Pipeline (`train_transformer_dml.py`).
- Erweiterte Survival-Delta-Modelle (`extended_cox_delta.py`, `extended_deep_survival_delta.py`, `recurrent_exam_survival_delta.py`).
- 27-stufige Orchestrierung in `run_retrain_all.py`.

---

## [3.0.0] - 2026-08-20

### Hinzugefügt
- Simulation V3 mit stochastischem Zeitbudget, Überlastungsmechanismus und 5 Paralleluniversen A–E (`simulation_v3.py`).
- Counterfactual Ground Truth Berechnung (`oracle_lift.py`, `compute_macro_effects.py`).

### 2026-09-02 (Submodules, Synthesis & Grid Run)
- **Portfolio Architecture**: Eingliederung der Legacy-Projekte (\DataAnalysis\, \DataEngineering\, \DeepLearning\) als Read-Only Git Submodules im Hauptprojekt.
- **LFS-Archiv**: Migration historischer Modell- und Simulationsausgaben in ein separates LFS-Archiv (\rchive/\).
- **Methodische Synthese**: Erstellung einer finalen Übersicht über die intellektuelle Projektentwicklung (Dropout-Paradoxon $\rightarrow$ Causal Panels $\rightarrow$ Masked Sequence Models).
- **Grid Run**: Automatisierter Cross-Scenario Grid Run (S02-S15) inkl. automatischer DuckDB-Aggregation angestoßen.
