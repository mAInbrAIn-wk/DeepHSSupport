---
created: 2026-12-05
last_updated: 2026-12-05
status: in_bearbeitung
tags: [audit, provenienz, prosa-qualitaet, berichtsheft, dgp-v5]
---

# Revisions-Berichtsheft: Zahlen-Provenienz & Wissenschaftsprosa

Dieses Berichtsheft protokolliert sämtliche Befunde und Korrekturen der beiden verbindlichen Qualitätssicherungs-Routinen aus **AP 0**:

1. **Routine 1 — Zahlen-Provenienz-Auditor (`src/deepsupport/evaluation/provenance_auditor.py`):** Prüft jeden empirischen Zahlenwert gegen seine JSON-Quelle (`<!-- @prov: pfad.json :: key -->` bzw. `@prov-calc`) und meldet fehlende Ausweise (`MISSING_PROVENANCE`), Zahlenabweichungen (`VALUE_MISMATCH`) oder unbelegte Phantom-Werte (`BROKEN_PROVENANCE_REF`).
2. **Routine 2 — Epistemischer & Stilistischer Prosa-Prüfer (`src/deepsupport/evaluation/prose_auditor.py`):** Prüft auf Werbesprache/Superlative (`HYPE_SUPERLATIVE`), ungedeckte Allquantoren (`UNIVERSAL_QUANTIFIER`), fehlende Abgrenzung des synthetischen Simulators gegenüber realen Hochschulen (`SANDBOX_EPISTEMIC_OVERREACH`), Text-Zahlen-Widersprüche (`TEXT_NUMBER_DISSONANCE`) sowie im Code nicht existierende Simulator-Parameter (`UNKNOWN_CODE_IDENTIFIER`).

> [!IMPORTANT]
> Bei jeder Zahlenkorrektur (`VALUE_MISMATCH` / Alt-Daten-Ablösung) wird zwingend auch die umgebende inhaltliche Interpretation geprüft und dokumentiert. Grenzfälle in der Formulierung erhalten den Status `User-Review` zur expliziten Gegenlesung.

---

## Protokollierte Prüf- und Korrektureinträge

| Lfd. Nr. | Datum | Datei & Zeile | Ursprünglicher Text / Zahl | Geprüfte Quelle & Ist-Wert | Befund-Typ | Durchgeführte / Geplante Korrektur | Status |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 2026-12-05 | `README.md:105` | „verkürzt die Verweildauer von Abbrechern um ein halbes Semester (`4,48` vs. `4,94` Semester) – falsche Studienentscheidungen werden schneller korrigiert“<!-- @prov-const: historisches fehlerzitat --> | Principal Stratification (`S01_baseline` V5.0): `Always-Dropouts` Welt A = `4,33` Sem. vs. Welt B = `4,12` Sem. (`+0,21` Sem.)<!-- @prov-const: vorab-audit --> | `TEXT_NUMBER_DISSONANCE` & Post-Treatment-Selection | Vorzeichen-Dreher durch unstratifizierten Gruppenvergleich aufgedeckt; in AP 1/AP 4 durch exakte 4-Strata-Zerlegung (`Always-Dropouts` vs. `Rescued Compliers`) ersetzen | Geplant (AP 1 / AP 4) |
| 2 | 2026-12-05 | `docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_gesamt_v425.md:38-75` | Unbelegte `XGBoost`-, `Multiclass`- und `gradeblind`-Zellen (z. B. Ridge `0,7654` statt JSON `0,7290`)<!-- @prov-const: historisches fehlerzitat --> | `mlp_baseline_gradeblind_flat_metrics.json` + fehlende Einzelmodell-JSONs aus `baseline_classifiers.py` | `VALUE_MISMATCH` & `BROKEN_PROVENANCE_REF` | Twin-JSON-Bug beheben, alle Einzelmodelle inkl. `XGBoost` in AP 3 real ausführen & Tabellen in AP 4 zu 100 % per `table_renderer.py` aus JSONs rendern | Geplant (AP 3 / AP 4) |
| 3 | 2026-12-05 | `docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md:12,34,108` | Kausalerklärung über Parameter `` `apathy_sem_factor` ``<!-- @prose-ignore --> | AST-Scan von `src/deepsupport/data_engine/config.py` & `src/deepsupport/simulation/engine.py`: Symbol existiert nicht (real: `apathy_threshold`, `kappa_motivation`) | `UNKNOWN_CODE_IDENTIFIER` | Erfundene Parameter-Erklärung in AP 4 streichen und durch realen DGP-V5-Mechanismus (`kappa_motivation: 20 -> 9`, Zero-Inflated Erwerbstätigkeit) ersetzen | Geplant (AP 4) |
| 4 | 2026-12-05 | `src/deepsupport/evaluation/causal_ground_truth_benchmark.py:389,433,524` | `oracle_latent_upper_bound`, `effective_nnt = 100000000.0` bei `ATT <= 0`, hartcodierter Text „klar protektiv“ neben `1,0092`<!-- @prov-const: historisches fehlerzitat --> | Code-Audit `causal_ground_truth_benchmark.py` | `TEXT_NUMBER_DISSONANCE` & Randfall-Artefakt | In AP 1 Trennung `oracle_risk_score` vs. `oracle_true_cate`, `effective_nnt = null` für `ATT <= 0` (+ `effective_nnh`), datengetriebene Befundtexte | In Umsetzung (AP 1) |
| 5 | 2026-12-05 | `README.md:11,83` | `15 Szenarien × 8 Paralleluniversen × 15 Architekturen = 225 trainierte neuronale Netze` sowie Spanne `7,3–8,5 pp`<!-- @prov-const: historisches fehlerzitat --> | `15 × 15 = 225` (nur Universum A trainiert); `full_sensitivity_grid_results.json`: `S15 = 4,83 pp`, `S12 = 11,48 pp`<!-- @prov-const: vorab-audit --> | `VALUE_MISMATCH` | Exakte Formel und JSON-belegte Spannweite über DGP V5.0 in AP 4 einsetzen | Geplant (AP 4) |
<!-- AUDIT_LEDGER_ROWS_END -->

---

## Verwandte Dokumente

| Dokument | Themenbereich | Bezug zum Berichtsheft |
| :--- | :--- | :--- |
| [Master-Synopse V4 Gesamt](master_synopse_v4_gesamt.md) | Evaluation & Benchmarks | Historische Gesamtsynopse (wird in AP 4 um DGP-V5-Referenzbericht ergänzt) |
| [Modell-Gegenüberstellung V4.1 vs. V5.0](modell_gegenueberstellung_v41_vs_v50.md) | Evaluation & Benchmarks | Enthält dokumentierten Befund Nr. 3 (wird in AP 4 bereinigt) |
| [Grundlagen Survival-Analyse und Zensierung](../04_causal_and_simulation/grundlagen_survival_analyse_und_zensierung.md) | Kausalität & Methodik | Methodische Referenz für Risiko-Sets, BSS und Links-Trunkierung |
