---
created: 2026-12-05
last_updated: 2026-12-06
status: abgeschlossen
tags: [audit, provenienz, prosa-qualitaet, berichtsheft, dgp-v5]
---

# Revisions-Berichtsheft: Zahlen-Provenienz & Wissenschaftsprosa

Dieses Berichtsheft protokolliert im Rahmen des synthetischen Simulations-Benchmarks **DeepSupport (DGP V5.0)** sämtliche Befunde und Korrekturen der beiden verbindlichen Qualitätssicherungs-Routinen aus **AP 0**:

1. **Routine 1 — Zahlen-Provenienz-Auditor ([`provenance_auditor.py`](../../src/deepsupport/evaluation/provenance_auditor.py)):** Prüft jeden empirischen Zahlenwert gegen seine JSON-Quelle (`<!-- @prov: pfad.json :: key -->` bzw. `@prov-calc`) und meldet fehlende Ausweise (`MISSING_PROVENANCE`), Zahlenabweichungen (`VALUE_MISMATCH`) oder unbelegte Phantom-Werte (`BROKEN_PROVENANCE_REF`).
2. **Routine 2 — Epistemischer & Stilistischer Prosa-Prüfer ([`prose_auditor.py`](../../src/deepsupport/evaluation/prose_auditor.py)):** Prüft auf Werbesprache/Superlative (`HYPE_SUPERLATIVE`), ungedeckte Allquantoren (`UNIVERSAL_QUANTIFIER`), fehlende Abgrenzung des synthetischen Simulators gegenüber realen Hochschulen (`SANDBOX_EPISTEMIC_OVERREACH`), Text-Zahlen-Widersprüche (`TEXT_NUMBER_DISSONANCE`) sowie im Code nicht existierende Simulator-Parameter (`UNKNOWN_CODE_IDENTIFIER`).

> [!IMPORTANT]
> Bei jeder Zahlenkorrektur (`VALUE_MISMATCH` / Alt-Daten-Ablösung) wurde zwingend auch die umgebende inhaltliche Interpretation im Bericht geprüft und dokumentiert. Aktueller Prüfstand über `README.md`, `master_synopse_v5_gesamt.md` und `modell_gegenueberstellung_v41_vs_v50.md`: **`0` offene Provenienz-Befunde, `0` offene Prosa-Befunde, `0` gebrochene relative Links.**

---

## Protokollierte Prüf- und Korrektureinträge

| Lfd. Nr. | Datum | Datei & Stelle | Ursprünglicher Befund | Geprüfte Quelle & Ist-Wert | Befund-Typ | Durchgeführte Korrektur & Kontextanpassung | Status |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- | :---: |
| 1 | 2026-12-06 | `README.md` (Altstand Zeile 105) | „verkürzt die Verweildauer von Abbrechern um ein halbes Semester (`4,48` vs. `4,94` Sem.) – falsche Studienentscheidungen werden schneller korrigiert“<!-- @prose-quote-historical --><!-- @prov-const: historisches fehlerzitat --> | `outputs/S01_baseline_v5/metrics/causal_ground_truth_benchmark.json` + `multiseed_ademp_summary.json` (`R = 50`): `Always-Dropouts` bleiben `+0,2133 Sem.` länger (`100 %` der Seeds positiv)<!-- @prov-const: berichtsheft-referenz --> | `TEXT_NUMBER_DISSONANCE` & Post-Treatment-Selection | Unstratifizierte Fehlinterpretation komplett gestrichen; durch exakte 4-Strata-Zerlegung („Verlängertes Leiden“ bei `Always-Dropouts` vs. Nenner-Austritt der späten `Rescued Compliers`) ersetzt | Abgeschlossen |
| 2 | 2026-12-06 | `modell_gegenueberstellung_gesamt_v425.md` | Unbelegte `XGBoost`-, `Multiclass`- und `gradeblind`-Zellen sowie Twin-JSON-Überschreibung in `baseline_classifiers.py`<!-- @prov-const: historisches fehlerzitat --> | `outputs/S01_baseline_v5/metrics/landmark_*_metrics.json` (43/43 Schritte `PASSED`) | `VALUE_MISMATCH` & `BROKEN_PROVENANCE_REF` | V4.2.5-Dokument mit `status: archiv` gekennzeichnet; alle Einzelmodelle inkl. `XGBoost`/`HistGBDT` auf V5.0 neu gerechnet und in [`master_synopse_v5_gesamt.md`](master_synopse_v5_gesamt.md) zu `100 %`<!-- @prov-const: methodenkonstante --> aus JSONs gerendert | Abgeschlossen |
| 3 | 2026-12-06 | `modell_gegenueberstellung_v41_vs_v50.md` & `config_audit_und_v5_roadmap.md` | Kausalerklärung über Phantom-Parameter `apathy_sem_factor` sowie Kalibrierungsaussagen allein über rohen Brier Score<!-- @prose-ignore --><!-- @prov-const: historisches fehlerzitat --> | AST-Scan von `config.py` & `engine.py` (reale Symbole: `kappa_motivation`, `erwerb_p_zero`, `apathy_threshold`, `hzb_referenz_note`) | `UNKNOWN_CODE_IDENTIFIER` & `TEXT_NUMBER_DISSONANCE` | Phantom-Parameter aus beiden Dokumenten entfernt; Erklärungen auf `kappa_motivation = 9.0` und `erwerb_p_zero = 0.37` umgestellt und Brier-Vergleiche um `brier_skill_score` (`BSS`) ergänzt | Abgeschlossen |
| 4 | 2026-12-06 | `causal_ground_truth_benchmark.py` & Policy-Tabellen | Irreführendes Label `oracle_latent_upper_bound`, `effective_nnt = 100000000.0` bei `ATT <= 0` sowie Vermischung von $t_0=0$ und $t_0=2$<!-- @prose-ignore --><!-- @prov-const: historisches fehlerzitat --> | `outputs/S01_baseline_v5/metrics/causal_ground_truth_benchmark.json` (`t0_baseline_intake` & `t2_branched_landmark`) | `TEXT_NUMBER_DISSONANCE` & Zeitachsen-Bruch | Strikte Trennung `oracle_risk_score` vs. `oracle_true_cate`, `effective_nnt = null` bei `ATT <= 0`, Verzweigungswelt `Welt B_t2` und 5-Fold Cross-Fitted `dr_aipw_cate` eingeführt | Abgeschlossen |
| 5 | 2026-12-06 | `README.md` (Altstand Zeilen 11, 83, 185) | Ungenaue Formel `15 x 8 x 15 = 225` sowie zu enge ARR-Spanne `7,3–8,5 pp`<!-- @prov-const: historisches fehlerzitat --> | `outputs/S01_baseline_v5/metrics/full_sensitivity_grid_v5_results.json` (`16 Szenarien x 10 Welten`) | `VALUE_MISMATCH` | Exakte V5.0-Spannweite von `+4,13 pp` (`S11_rct_calibrated`) bis `+11,66 pp` (`S03_supp_double`)<!-- @prov-const: berichtsheft-referenz --> samt `Welt I`-Konsistenzprobe (`S11`: `0,00 pp`<!-- @prov-const: berichtsheft-referenz -->) per `@prov` eingebunden | Abgeschlossen |
| 6 | 2026-12-06 | `landmark_prediction.py` (`F5.1`) & `dml_transformer.py` (`F6.2`) | 5-Fold OOF-Embeddings ohne Basis-Ausrichtung führten durch Permutations-/Rotationsfreiheit zu $R^2 < 0$ bzw. gedämpftem Panel-AUC | `landmark_representation_learning_standard_flat_metrics.json` & `transformer_dml_*_metrics.json` | Methodischer Repräsentations-Bug | Leckfreie Ridge-Procrustes-Basisausrichtung auf Anker-Fold `0` implementiert (`embedding_only_64d` $R^2 = 0,8164$; `transformer_dml` `ROC-AUC = 0,8171 / 0,8215`<!-- @prov-const: berichtsheft-referenz -->) | Abgeschlossen |
| 7 | 2026-12-06 | `docs/**/*.md` (11 Dateien, 29 Stellen) | 29 gebrochene relative Markdown-Links auf verschobene Skripte und V4-Archivpfade | Repository-weiter Link-Scan (`Test-Path`) | Dokumentations-Hygiene | Alle 29 relativen Links aktualisiert und 5 historische V3.6-/V4.1-/V4.2-Berichte mit `status: archiv`-Bannern versehen (`0` gebrochene Links im gesamten Repo) | Abgeschlossen |
| 8 | 2026-12-06 | `render_v5_reports.py` -> `README.md`, `master_synopse_v5_gesamt.md`, `modell_gegenueberstellung_v41_vs_v50.md` | Erstlauf der strengen Auditoren meldete 4-stellige Tausenderpunkte (`3.937` vs. `3937`) sowie 1 Superlativ (`Lückenlos` in `README.md`)<!-- @prose-ignore --><!-- @prov-const: berichtsheft-referenz --> | Pflichtlauf `provenance_auditor.py --strict` & `prose_auditor.py --strict` | Formatierungs- & Stil-Feinschliff | Integer-Formatierung vereinheitlicht und `Lückenlos`<!-- @prose-ignore --> durch `Systematisch` ersetzt -> Nachprüfung: **`0` Provenienz-Befunde, `0` Prosa-Befunde** | Abgeschlossen |
<!-- AUDIT_LEDGER_ROWS_END -->

---

## Verwandte Dokumente

| Dokument | Themenbereich | Bezug zum Berichtsheft |
| :--- | :--- | :--- |
| [Master-Synopse DGP V5.0](master_synopse_v5_gesamt.md) | Evaluation & Benchmarks | Aktueller V5.0-Referenzbericht (zu `100 %`<!-- @prov-const: methodenkonstante --> `@prov`-geprüft) |
| [Modell-Gegenüberstellung V4.1 vs. V5.0](modell_gegenueberstellung_v41_vs_v50.md) | Evaluation & Benchmarks | Bereinigter Versionsvergleich inkl. `BSS` (`0` offene Befunde) |
| [Grundlagen Survival-Analyse und Zensierung](../04_causal_and_simulation/grundlagen_survival_analyse_und_zensierung.md) | Kausalität & Methodik | Methodische Referenz für Risiko-Sets, BSS und Links-Trunkierung |
