---
created: 2026-12-10
last_updated: 2026-12-10
status: abgeschlossen
tags: [conversation-log, v5.6, dgp-v5.1, ap11, review5, ex-ante-oracle, iv-identification, resource-accounting, mechanism-variation]
---

# Entwicklungs- & Revisionsprotokoll V5.6 (`AP 11` — Review #5 Härtung & Wissenschaftliche Erweiterungen)

Dieses Protokoll dokumentiert die systematische Auswertung und vollständige Umsetzung von **`AP 11` (`DeepSupport V5.6.0` auf `DGP V5.1`)** auf Basis des fünften externen Code- und Methoden-Reviews vom 10. Dezember 2026.

---

## 1. Geprüfte Befunde aus Review #5 und umgesetzte Korrekturen

### A. Drei-Zustands-Endpunktvertrag (`AP 11.1` — [`export.py`](../../src/deepsupport/simulation/export.py), [`causal_ground_truth_benchmark.py`](../../src/deepsupport/evaluation/causal_ground_truth_benchmark.py))
- **Befund:** Der primäre Endpunkt fasste dokumentierten Abbruch (`abgebrochen | exmatrikuliert`) und am Simulationshorizont Semester 16 noch eingeschriebene Personen (`zeitueberschreitung`) unter dem Label `dropout` zusammen.
- **Umsetzung:** Einführung der kanonischen Funktion `derive_three_state_endpoints` mit drei paarweise disjunkten Zuständen (`abschluss`, `beobachteter_abbruch`, `aktiv_am_horizont`) und hartem Summenvertrag (`n_abschluss + n_beobachteter_abbruch + n_aktiv_am_horizont == N`) über alle Parallelwelten (`A, B, I, B_t2, C..H`). Sämtliche Ergebnisobjekte kennzeichnen den primären Endpunkt explizit als `endpoint: "y_noncompletion_h16"` und führen parallel die Auswertung für den strikt dokumentierten Studienabbruch (`endpoint: "y_observed_dropout"`) für Kohorten-ARR, Principal Strata, Policy-Targeting und Encouragement-IV mit.

### B. Exakte IV-Estimand-Zerlegung unter Ausschlussverletzung, Rangprüfung & `R = 100` (`AP 11.2` — [`iv_encouragement.py`](../../src/deepsupport/causal/iv_encouragement.py))
- **Befund 1 (Estimand unter Verletzung):** Unter einem direkten Einladungseffekt (`direct_dropout_delta_pp != 0`) misst `y1[compliers] - y0[compliers]` den Gesamteffekt der Einladung auf Compliers (direkter Effekt + Teilnahmeeffekt), hieß im JSON aber weiterhin `true_late_pp`.
- **Umsetzung 1:** Umbenennung des Gesamtkontrasts in `complier_assignment_effect_pp`. Bei verletzter Ausschlussrestriktion simuliert `simulate_iv_potential_worlds` eine vierte synchronisierte Gegenwelt **`world_direct_only`** (`force_z = 1, uptake_boost_pp = 0.0`, Teilnahme bit-identisch zu `Z = 0`), sodass gilt:
  $$\text{complier\_assignment\_effect\_pp} = \text{direct\_effect\_compliers\_pp} + \text{true\_treatment\_late\_pp}.$$
  `wald_iv` und `twosls_adjusted` werden unter Verletzung mit `exact_estimand_match = False`, `bias = null` und `reference_gap` gegen `true_treatment_late_pp` geführt.
- **Befund 2 (Identifikation, Pfade & Replikationszahl):** `_hc1_2sls_checked` und `estimate_iv_models` prüfen Varianz von `Z` und `A`, Matrixrang und Konditionszahl der projizierten Designmatrix $P_Z X$ und geben `identification_status in {"ok", "weak_instrument", "not_identified"}` aus (bei `not_identified` strikt `null` statt Pseudoinversen-Zahlen gemäß Zero-Imputation-Policy). Externe `--out_dir`-Pfade außerhalb des Repositories nutzen `_rel_posix_or_abs`, Top-Level-Schlüssel lauten parameterneutral `reference_run` und `multiseed`, und die Monte-Carlo-Validierung wurde von `R = 20` auf **`R = 100` Seeds** erweitert.

### C. Quickstart-Fehlerzustände & fünf neue Vertragstests (`AP 11.3` — [`run_quickstart_demo.py`](../../src/deepsupport/runners/run_quickstart_demo.py), [`test_review5_contracts.py`](../../tests/test_review5_contracts.py))
- **Befund:** `try ... except ImportError:` umschloss im Quickstart sowohl den optionalen Import als auch das GRU-Training und hätte interne Importfehler während des Trainings als „optionale `[dl]`-Extras nicht installiert“ maskiert.
- **Umsetzung:** Trennung der Paketprüfung (`_has_optional_dl_dependencies()`) vom Trainingsaufruf, Protokollierung von `gru_status in {"ok", "skipped_missing_dependency", "failed"}` sowie `gru_error` in `quickstart_summary.json` und Weitergabe von Trainingsfehlern (Exit-Code $\neq 0$). Abgesichert durch fünf neue Regressionstests `(a)–(e)` in [`tests/test_review5_contracts.py`](../../tests/test_review5_contracts.py).

### D. Ex-ante- vs. Ex-post-Obergrenze & Ressourcenbilanz je Strategie (`AP 11.4` & `AP 11.5` — [`engine.py`](../../src/deepsupport/simulation/engine.py), [`sensitivity_grid.py`](../../src/deepsupport/simulation/sensitivity_grid.py))
- **Ex-ante vs. Ex-post (`AP 11.4`):** `omniscient_outcome_bound` ist eine Ex-post-Obergrenze, die auch das erst nach $t_0 = 2$ realisierte Prüfungs- und Verlaufsrauschen kennt. Über `_salted_sem_seed` (`post_t0_replicate_salt = 1..K` ab `fachsem > t0`, ohne Leckage des Testlaufs `rep_salt = 0`) simuliert `compute_exante_conditional_oracle_t2` $K = 20$ unabhängige Zukunftsverläufe ab exakt demselben Gesamtzustand an $t_0 = 2$ und schätzt die wahre **Ex-ante-Obergrenze** `exante_conditional_oracle_bound` sowie den unverzerrten ANOVA-Anteil irreduziblen Post-$t_0$-Rauschens. Die veralteten Alias-Schlüssel `oracle_true_cate` und `oracle_feature_cate` wurden aus neuen Ausgaben entfernt.
- **Ressourcenbilanz (`AP 11.5`):** Jede Vergabestrategie weist neben verhinderten Abbrüchen auch vergebene Zugangsangebote (`k`), tatsächlich realisierte Teilnahmen ab Semester 3, verbrauchte Beratungs-/Tutoriumsstunden (`kosten_h`), verhinderte Abbrüche pro `100` Angebote und pro `1.000` Stunden sowie eine Greedy-Allokation unter festem Stundenbudget aus.

### E. Mechanismusvariation `psychosozial` & Berichts-Freeze auf `DGP V5.1` (`AP 11.6 – AP 11.8`)
- **Mechanismusvariation (`AP 11.8`):** Neue optionale Schalter `soz_int_grade_feedback_fail` und `soz_int_grade_feedback_pass` (Default `0.0`, SHA-256-invariant im Ruhezustand). Im kontrollierten Multi-Seed-Experiment (`R = 20` Seeds auf `S00_placebo_null`, [`run_v56_ap11_benchmarks_and_verify.py`](../../scripts/run_v56_ap11_benchmarks_and_verify.py)) wird direkt geprüft, wie eine Noten-Rückkopplung (`M1`) und eine stärkere beobachtbare Leistungsankopplung bei reduzierter exogener Drift (`M2`) die `standard`–`oracle`-Lücke auf `psychosozial` reduzieren, während `fachlich` bei `1,00` invariant bleibt.
- **Berichts- & SVG-Schärfung (`AP 11.6` & `AP 11.7`):** Umstellung von [`render_v5_reports.py`](../../src/deepsupport/evaluation/render_v5_reports.py) auf die `*_v51`-Artefakte, Erweiterung der Startseiten-SVG um `p2,5–p97,5`-Seed-Bänder und gepaarte Differenzen zur 2-Variablen-Regel sowie saubere Trennung von Multi-Seed-Mitteln (`README.md`) und Einzellauf-Tabellen (`master_synopse_v5_gesamt.md`).

---

## Verwandte Dokumente

| Dokument | Themenbereich | Bezug zu AP 11 / V5.6 |
| :--- | :--- | :--- |
| [Projektübersicht (`README.md`)](../../README.md) | Einstieg & Fallstudie | Zugespitzte Startseite mit Seed-Bändern, Ressourcenbilanz und 3-Zeilen-Entscheidungssteckbrief |
| [Master-Synopse DGP V5.1](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Vollständiger Benchmark | Alle 10 Welten, Drei-Zustands-Endpunkte, Ex-ante/Ex-post-Grenzen, `R = 100` IV und Mechanismus-Test |
| [Limitationen & Future Work](../../LIMITATIONEN_FUTURE_WORK.md) | Methodische Grenzen | Endpunkt-Semantik, Ex-ante-Rauschgrenze und Einordnung der Mechanismusvariation Richtung `Realism-Mode` |
| [Übersicht Selektionsbias-Kontrolle](../04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) | Kausale Diagnose | 7-stufige Feature-Leiter auf `DGP V5.1` ergänzt um das psychosoziale Rückkopplungsexperiment (`AP 11.8`) |
| [Revisions-Berichtsheft Zahlen & Prosa](../03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Qualitätssicherung | Prüfprotokoll der Einträge 1–24 (`0` offene Provenienz- oder Prosa-Befunde) |
| [Vorgänger-Protokoll V5.5 (`AP 10`)](2026_12_09_V55_DGP_V51_Leakage_and_Sync_Hardening.md) | Entwicklungsgeschichte | Upgrade auf `DGP V5.1` (`SplitMix64`-CRN, `N1`-Fix, Zero-Leakage Feature-Builder & Strict Twin `R12/R13`) |
