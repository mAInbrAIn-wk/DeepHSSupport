---
created: 2026-12-10
last_updated: 2026-12-11
status: abgeschlossen
tags: [conversation-log, v5.7, dgp-v5.1, ap12, review6, competing-risks, cif, dml, golden-ci, splitmix64]
---

# Entwicklungs- & Revisionsprotokoll V5.7 (`AP 12` — Review #6 Methodische Feinschärfung & Repo-Kuratierung)

Dieses Protokoll dokumentiert die Prüfung des sechsten externen Code- und Methoden-Reviews sowie die vollständige, zu allen `DGP V5.1`-Großläufen (`*_v51`) bit-kompatible Umsetzung von **`AP 12` (`DeepSupport V5.7.0`)** am 10. Dezember 2026.

---

## 1. Geprüfte Befunde aus Review #6 und umgesetzte Maßnahmen (`AP 12.1` – `AP 12.5`)

### A. Competing-Risk Cumulative Incidence (`Aalen-Johansen CIF`) für `Landmark DeepSurv` (`AP 12.1` — [`deep_survival.py`](../../src/deepsupport/models/deep_survival.py))
- **Befund:** `Landmark DeepSurv` wandelte den geschätzten Log-Risikoscore $\eta_i$ über das hypothetische Netto-Risiko $1 - \exp(-H_{0,\text{drop}}(16)\,e^{\eta_i})$ in eine Horizont-Abbruchwahrscheinlichkeit um. Da die Mehrheit der Studierenden in den Semestern 6–9 regulär abschließt, schrumpft das Risikoset vor Semester 10–16 stark, wodurch die naive Formel die tatsächliche kumulative Abbruchinzidenz überschätzt und im `Brier Score` / `BSS` gegenüber binären Klassifikatoren benachteiligt wird.
- **Umsetzung:** Implementierung von `estimate_competing_risk_cif_tau` (diskrete Aalen-Johansen Competing-Risk `CIF` mit Cause-2-Abschluss-Hazard-Modell und exakter Wahrscheinlichkeitserhaltung $\text{CIF}_{\text{drop}}(16) + \text{CIF}_{\text{grad}}(16) + S_{\text{all}}(16) = 1$). Auf `S01_baseline` (`DGP V5.1`, $N_{\text{test}} = 6929$, Basisrate $\pi_0 = 21{,}88\,\%$) sinkt die mittlere Vorhersage von `29,02 %` (naives Netto-Risiko, `Brier = 0,1099`, `BSS = 0,3569`) auf `20,15 %` (`CIF`, **`Brier = 0,1019`**, **`BSS = 0,4038`**, $\Delta\text{BSS} = +0{,}0469$) und liegt damit praktisch gleichauf mit dem `Landmark Binary MLP` (`Brier = 0,1014`, `BSS = 0,4069`). Abgesichert durch einen analytischen Competing-Risk-Test in [`tests/test_survival_losses.py`](../../tests/test_survival_losses.py).

### B. Bereinigung historischer DML-Module & ehrliche Orthogonalitäts-Trennung (`AP 12.2` — [`dml_orthogonal.py`](../../src/deepsupport/models/dml_orthogonal.py), [`dml_transformer.py`](../../src/deepsupport/models/dml_transformer.py))
- **Befund:** Während der aktive V5-Benchmark in [`causal_ground_truth_benchmark.py`](../../src/deepsupport/evaluation/causal_ground_truth_benchmark.py) nichtlineares 5-Fold-Cross-Fitted `HistGradientBoosting`-Robinson-DML berechnet, enthielt das ältere Modul `dml_orthogonal.py` noch lineare `Ridge`-Nuisance-Modelle, ein nicht-orthogonales BCE-Netz auf `[W, A_tilde] -> Y` sowie überzogene Formulierungen im Modul-Docstring.
- **Umsetzung:** Umstellung der Nuisance-Stufe in `dml_orthogonal.py` und `dml_transformer.py` auf 5-Fold-`GroupKFold`-`HistGradientBoostingRegressor`; Ergänzung eines Neyman-orthogonalen neuronalen **R-Learner-Residual-Losses** auf `(\tilde{Y}_t, \tilde{A}_t)` (`r_learner_orthogonal`); explizite Deklaration des nachgelagerten `[W, A_tilde] -> Y`-BCE-Netzes als nicht-orthogonale Plug-in-Diagnose (`stage2b_plug_in_hazard_is_neyman_orthogonal = False`); Präzisierung aller Docstrings in `dml_orthogonal.py`, `dml_transformer.py`, [`torch_dml.py`](../../src/deepsupport/causal/torch_dml.py) und [`torch_msm.py`](../../src/deepsupport/causal/torch_msm.py) auf die Reduktion *beobachtbaren* Confoundings.

### C. Deterministischer Golden-Number-Reproduzierbarkeitstest in der Core-CI (`AP 12.3` — [`test_golden_reproducibility.py`](../../tests/test_golden_reproducibility.py))
- **Befund:** Die CI prüfte Verträge und `@prov`-Konsistenz gegen eingecheckte JSONs, führte aber keinen Live-Abgleich des Simulators gegen eingefrorene numerische Referenzkonstanten aus.
- **Umsetzung:** Neues Testmodul `tests/test_golden_reproducibility.py` (ohne `[dl]`-Imports direkt im schnellen `core-contracts`-Job aktiv), das `N = 400` Studierende (`population_seed = 202612`) in `Welt A`, `Welt B`, `Welt B_t2` sowie im `Encouragement-IV`-Design simuliert und `config_sha256`, `cohort_sha256`, die exakten Drei-Zustands-Zähler (`293/107/0`, `256/144/0`, `280/120/0`), `knockout_arr_pp = +9,25 pp`, `IRR` und `wald_iv`/`twosls_adjusted` prüft.

### D. Strikte ID-Assertions, `IRR`-Terminologie, Zahlenparser & Horizont-Profil (`AP 12.4`)
- **Strikte ID- & Join-Verträge:** Ersatz stiller `.drop_duplicates("studierenden_id")`-Aufrufe und stiller `inner`-Joins in [`causal_ground_truth_benchmark.py`](../../src/deepsupport/evaluation/causal_ground_truth_benchmark.py) und [`sensitivity_grid.py`](../../src/deepsupport/simulation/sensitivity_grid.py) durch explizite `ValueError`-Assertions (`_assert_unique_student_ids`, `_assert_aligned_student_ids`, `validate="one_to_one"`).
- **`IRR`-Benennung & Code-Hygiene:** Einführung von `knockout_irr_person_sem` und `standalone_irr_person_sem` neben den abwärtskompatiblen Aliasen `knockout_hr_macro` / `att_knockout_hr`; durchgängige Benennung von `Quote / mittlere Dauer` als **Personen-Semester-Inzidenzratenverhältnis (`IRR`)**; Vereinfachung von `noncomp_h16 = int(not grad)` in [`iv_encouragement.py`](../../src/deepsupport/causal/iv_encouragement.py); Kapselung aller `sys.path.insert`-Aufrufe hinter `if __package__ in (None, ""):`.
- **Vierstellige deutsche Tausenderzahlen & Horizont-Aktive:** Kontextsensitiver Locale-Modus in `parse_localized_number` ([`provenance_auditor.py`](../../src/deepsupport/evaluation/provenance_auditor.py)) unterscheidet deutsche Tausenderzahlen (`6.918` bei `decimal_comma=True`) von englischen Dezimalzahlen (`_EN.md`); ergänzende `@prov`-belegte Einordnung in [`LIMITATIONEN_FUTURE_WORK.md`](../../LIMITATIONEN_FUTURE_WORK.md), dass alle $n = 44$ Horizont-Aktiven in `Welt A` bei `studiendauer_semester = 16` stehen (`38` verfügbare vs. `36` maximal benötigte Kalendersemester, also kein Kalenderpuffer-Artefakt) und im Mittel `25,6 h/Woche` neben dem Studium arbeiten.

### E. Abwärtskompatibles 64-Bit-`SplitMix64`-Prüfungsrauschen & Skript-Kuratierung (`AP 12.5`)
- **64-Bit-Prüfungsrauschen ohne Entwertung laufender `DGP V5.1`-Jobs:** Neuer optionaler Konfigurationsschalter `exam_noise_mode: "crc32_v51" | "splitmix64"` (Default `"crc32_v51"`, in `_OPTIONAL_NOOP_CONFIG_DEFAULTS` in [`export.py`](../../src/deepsupport/simulation/export.py) registriert, sodass `compute_effective_sim_config_sha256(CONFIG)` bit-identisch bleibt). Der Modus `"splitmix64"` in [`engine.py`](../../src/deepsupport/simulation/engine.py) nutzt eine 64-Bit-Bijektion über `_splitmix64_word` + 64-Bit-BLAKE2b-Modulschlüssel + Box-Muller ohne `default_rng`-Allokation pro Prüfung und ohne 32-Bit-Trunkierung.
- **Kuratierung von `scripts/` & Git-/LFS-Index-Bereinigung (11.12.2026):** Verschiebung überholter `V5.0`–`V5.4`-Zwischenskripte nach [`scripts/archive/`](../../scripts/archive/), Übersicht der fünf aktiven `DGP V5.1`-Runner in [`scripts/README.md`](../../scripts/README.md) sowie Bereinigung des Git-Index (`git rm --cached`) um alle `.log`-Dateien (insb. `outputs/lxc_v51_overnight.log`, `64,27 MB`), binären Modellgewichte (`*.keras`, `*.pt`) und historischen V4-Rohsimulations-CSVs (`data_v4_grid/**/*.csv`, `outputs/output_LXC/**/*.csv`), während sämtliche `.json`-Metriken, `.md`-Berichte und Plots versioniert erhalten bleiben.
- **Vollständige `DGP V5.1`-Berichtskonsolidierung (11.12.2026):** Nach Abschluss des lokalen 3-Stufen-Nachtlaufs (`131` Einzelmodell-Metriken in `outputs/S01_baseline_v51/metrics/`, `R = 30` `SplitMix64`-Audit, `R = 10` Neural-DML-Scharf-Null-Check, `R = 50` Policy-Multi-Seed) und des `PythonLXC`-Nachtlaufs (`outputs/ablation_twin_v51/` mit `R0–R13` + 5-Seed-Strict-Twin `R12 vs. R13` à `37.026` Parameter sowie `outputs/contrast_scenarios_v51/` mit `45/45` Schritten über `S07, S08, S11, S02, S03`) speisen sich sämtliche aktiven V5.7-Referenzberichte lückenlos aus `DGP V5.1`-Artefakten.

---

## Verwandte Dokumente

| Dokument | Themenbereich | Bezug zu AP 12 / V5.7 |
| :--- | :--- | :--- |
| [Projektübersicht (`README.md`)](../../README.md) | Einstieg & Fallstudie | Startseite auf Release `v5.7.0` (`DGP V5.1`) |
| [Master-Synopse V5.7 (DGP V5.1)](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Vollständiger Benchmark | Ergänzt um `AP 12.1` Competing-Risk-`CIF`-Kalibrierung und präzise `IRR`-Bezeichnung |
| [Limitationen & Future Work](../../LIMITATIONEN_FUTURE_WORK.md) | Methodische Grenzen | Ergänzt um das empirische Erwerbs- und Semesterprofil der Horizont-Aktiven (`zeitueberschreitung`) |
| [Revisions-Berichtsheft Zahlen & Prosa](../03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Qualitätssicherung | Prüfprotokoll der Einträge 1–26 (`0` offene Provenienz- oder Prosa-Befunde) |
| [Vorgänger-Protokoll V5.6 (`AP 11`)](2026_12_10_V56_AP11_Review5_Endpoints_ExAnte_Resources_and_Mechanism.md) | Entwicklungsgeschichte | Drei-Zustands-Endpunktvertrag, `world_direct_only` (`R = 100`), Ex-ante-Obergrenze & Ressourcenbilanz |
