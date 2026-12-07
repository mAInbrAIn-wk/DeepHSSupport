---
created: 2026-12-07
last_updated: 2026-12-07
status: abgeschlossen
tags: [protokoll, v5.0, v5.2, provenance-audit, multiseed, ademp, welt-I, welt-Bt2, policy-targeting, iv-encouragement, peer-review]
---

# Protokoll: Konsolidierung DGP V5.0 / V5.2, 10-Welten-Sensitivitätsgitter, Multi-Seed-ADEMP, LXC-Auslagerung & Peer-Review-Härtung (`AP 0 – AP 8`)

## Entwicklungs-Historie & User-Annotationen

**Datum:** 05. Dezember – 07. Dezember 2026  
**Kontext:** Systematische Umsetzung des konsolidierten V5.2-Implementierungsplans (`AP 0` bis `AP 7`) sowie direkte Einarbeitung eines unabhängigen externen Code- und Methoden-Reviews (`AP 8`) im Zwei-Maschinen-Verbund (lokale Windows-Workstation + Debian-LXC-Container `PythonLXC` auf Lenovo ThinkCentre M70q, 8 vCPUs, 16 GB RAM).

### Zentrale User-Leitentscheidungen & Annotationen:
> *„Beim letzten Mal als der Code des Generators ‚beschleunigt‘ wurde, wurde dabei gleich die zugegeben langsame Synchronisation der Zufallsgeneratoren mitentfernt. Die ist aber absolut essentiell für Fragestellungen wie ‚Verlängertes Leiden‘. Kannst Du bitte prüfen, ob die Synchronisation weiterhin passt? Ansonsten tendiere ich dazu, tatsächlich den autarken Lauf auf dem LXC-Container des ThinkCentres parallel über Nacht zu starten.“*
>
> *„Also, wenn sich etwas auslagern lässt, wäre ich sehr dafür, es auszulagern. [...] Und ja, auf den 5 Kontrastszenarien wären die Vorhersagemodelle ebenfalls interessant, vor allem auf S07, S08 und S11.“*
>
> *„Also, bin nicht sicher, ob er nicht wieder hängt (er nutzt jedenfalls nur einen vCPU): `last_completed_step: S07_noise_half::S4c_pytorch_sequence_survival` ...“*
>
> *„Das klingt sehr vernünftig, tatsächlich würde ich `1 -> 2 -> 3` anvisieren, sofern dadurch nichts altes zerstört wird. Ich hänge Dir aber auch nochmal ein Review an, zu dem mich Deine Meinung ebenfalls interessiert. Vielleicht entstehen daraus auch nochmal weitere Arbeitspakete.“*
>
> *„Wie steht es denn mit den optionalen Arbeitspaketen aus AP 7? [...] Außerdem haben wir vermutlich länger kein Update der Dokumentation gemacht (also insbesondere des Conversation Log), das muss auch noch erledigt werden. Und ich habe ein paar Ideen zur Überarbeitung der Readme: Insbesondere die logische Rolle der unterschiedlichen Supportarten ist da nicht gleich erklärt, also insbesondere die Art der Rückkopplung ist ja jeweils anders (bzw. bei psychosozial gibt es keine bisher, nur random walk): Fachlich koppelt über Note direkt und damit nur indirekt auf dropout; überfachlich koppelt direkt an Motivation (hidden) und damit relativ direkt an dropout.“*

---

## 1. Übersicht der Meilensteine (`AP 0` bis `AP 8`)

### A. Epistemische Qualitäts-Gates & Maschinenprüfbare Zahlen-Provenienz (`AP 0`)
- Aufbau zweier deterministischer Auditoren in [`provenance_auditor.py`](../../src/deepsupport/evaluation/provenance_auditor.py) und [`prose_auditor.py`](../../src/deepsupport/evaluation/prose_auditor.py) sowie des zentralen Revisionsprotokolls [audit_berichtsheft_zahlen_und_prosa.md](../03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md).
- Automatischer JSON-Tabellen- und Berichts-Renderer [`table_renderer.py`](../../src/deepsupport/evaluation/table_renderer.py) und [`render_v5_reports.py`](../../src/deepsupport/evaluation/render_v5_reports.py): Jede empirische Kennzahl in aktiven V5-Dokumenten trägt einen maschinenprüfbaren `<!-- @prov: ... -->`- bzw. `<!-- @prov-calc: ... -->`-Herkunftsausweis (`0 Findings` im `--strict`-Modus).
- Behebung aller 29 gebrochenen relativen Markdown-Links über sämtliche Dokumentationsordner sowie klare Archiv-Kennzeichnung (`status: archiv`) historischer V3.6-/V4.1-/V4.2-Dokumente.

### B. 10-Welten-Design (`Welt I` & `Welt B_t2`), RNG-Synchronisations-Beweis & Bugfixes (`AP 1 & AP 2`)
- **Verifikation der RNG-Synchronisation:** Bestätigung und Unit-Test-Absicherung der exakten Pad-Draws auf `rng_support` (inkl. `* kosten_faktor` bei blockierten Angeboten in [`engine.py`](../../src/deepsupport/simulation/engine.py)) sowie des deterministischen Prüfungsrauschens pro `(Student, Modul, Versuch)`.
- **Zwei neue Kontrollwelten pro Szenario (`16 Szenarien × 10 Welten = 8.000.000` Trajektorien):**
  - **`Welt I` (Volumenkalibrierte Zufallsvergabe):** Überträgt die in `Welt A` realisierten marginalen Angebotsraten ohne Selbstselektion (`S01_baseline`: `30,15 %` Dropout; interne Konsistenzprobe auf `S11_rct_calibrated`: `Welt A − Welt I = +0,00 pp`).
  - **`Welt B_t2` (Reaktive Verzweigungswelt nach Semester 2):** Läuft bis Semester 2 bit-identisch zu `Welt A` und sperrt Support ab Semester 3 für zeitechte Policy-Allokation ohne *Immortal-Time-Bias*.
- **5 kritische Modell- & Feature-Korrekturen:** Exakter Horizont $H_0(\tau=16)$ im Landmark-`DeepSurv` (`ROC-AUC: 0,5839 -> 0,8849`), Ridge-Procrustes-Basis-Alignment für 5-Fold-OOF-Transformer-Embeddings (`F5.1` & `F6.2`), Links-Trunkierungs-Konditionierung in `PyTorchDeepHit`, `(test_student_events == 1)`-Event-Codierung in `semester_gru.py`/`semester_transformer.py` sowie Left-Join prüfungsloser Semester in [`feature_builder.py`](../../src/deepsupport/data_engine/feature_builder.py).

### C. Aufdeckung & Behebung zweier technischer Laufzeit-Fallen (LXC-Subprozess & ~345x Speedup)
1. **OpenMP/Fork-Deadlock im LXC-Mischbetrieb:** Das Mischen von `ProcessPoolExecutor` (`os.fork`), TensorFlow (`Eigen`), XGBoost (`libgomp`) und PyTorch (`libiomp5`) in einem Prozess führte unter Linux zu einem `futex_wait`-Stillstand bei `0 %` CPU. Behoben durch strikte Subprozess-Isolation pro Teilschritt in [`run_contrast_scenarios_v5.py`](../../src/deepsupport/runners/run_contrast_scenarios_v5.py).
2. **Single-Core-Engpass in der Next-Exam-Pipeline (~345x Beschleunigung):** `np.isin(student_ids, tr_students)` auf `802.305` `dtype=object`-Strings verursachte in Python einen `O(N * M)`-Pointer-Vergleich (~50 Minuten auf 1 vCPU). Durch Umstellung auf `pd.Index(student_ids).isin(...)`, festes Unicode-Array (`dtype=str`), Vektorisierung von `prepare_next_exam_dataset` und `FastSequenceBatchLoader` sank die DataLoader-Vorbereitung von **~58 Minuten auf 10,14 s** (100 % bit-identisch verifiziert).

### D. Zwei-Maschinen-Großläufe (`S01`, `16 × 10`-Grid, `R = 50` + `R = 20` Multi-Seed & 5 LXC-Kontrastszenarien)
- **Lokaler V5.0-Vollbenchmark (`outputs/S01_baseline_v5/`):** `43 / 43` Schritte bestanden (inkl. `XGBoost`/`HistGBDT` über Familien 1–4).
- **`PythonLXC` Multi-Seed-ADEMP (`outputs/multiseed_v5/`):** `R = 50` unabhängige Seeds à `N = 20.000` (`1.000.000` Trajektorien).
- **`PythonLXC` 5-Kontrastszenarien-Suite (`outputs/contrast_scenarios_v5/`):** Alle `45 / 45` Schritte über `S07_noise_half`, `S08_noise_double`, `S11_rct_calibrated`, `S02_supp_half`, `S03_supp_double` mit `git_dirty: false` abgeschlossen.
- **Zerstörungsfreie Über-Nacht-Erweiterungskette (`outputs/overnight_v5_extensions/`):**
  - Block 1 (`R0–R11` auf DGP V5.0 inkl. echter 4-Faktor-Ceteris-Paribus-Zwillinge `R9–R11`),
  - Block 2 (`R = 20` Seeds für PyTorch-Kausalschätzer, GBDT-vs.-Sequenzmodelle, 6 Policy-Budgets `5 %..30 %` und empirische Auflösung `Offer-ITT` vs. `do(A=1)` vs. `Treated-ATT`),
  - Block 3 (`R = 20` Seeds für `S00_placebo_null`, `S17_harmful_overload` und den 4-Regime-Policy-Stresstest).

### E. Stufe-2-Erweiterungen (`AP 7`) & Peer-Review-Härtung (`AP 8`)
- **`AP 7.1` & `AP 7.2` (Falsifikationswelten & Encouragement-IV `Z -> A -> Y`):** Exakte scharfe Nullwelt `S00_placebo_null` ($\text{RR}_{\text{true}} \equiv 1{,}0000$), Schadenswelt `S17_harmful_overload` sowie Instrumentvariablen-Brücke [`iv_encouragement.py`](../../src/deepsupport/causal/iv_encouragement.py) (`Wald-IV`, `2SLS`, `2SRI` auf `SUP10`, `0,0 %` Defiers, exakte Angrist-Imbens-Rubin-Identität).
- **`AP 7.3` & `AP 7.4`:** GitHub-Actions-Workflow [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) (`lfs: false`, `pytest` + beide Auditoren) sowie englisches Executive Summary [`EXECUTIVE_SUMMARY_EN.md`](../EXECUTIVE_SUMMARY_EN.md).
- **`AP 8.1 – AP 8.4` (Umsetzung des externen Peer-Reviews & 3-Kanal-Mechanik):**
  - Strikte Trennung von `bias`/`coverage_95_pct` (nur bei `exact_estimand_match = true`) vs. `reference_gap` im Multi-Seed-JSON, abgesichert durch [`test_comparison_contracts.py`](../../tests/test_comparison_contracts.py).
  - Explizite Ausarbeitung der **unterschiedlichen kausalen Rückkopplungsschleifen der drei Förderkanäle** (`fachlich` indirekt über Note; `ueberfachlich` über latente Motivation mit Noten-Rückkopplung; `psychosozial` über soziale Integration als exogenem Random Walk ohne Noten-Proxy) im [README.md](../../README.md) und in [dgp_v5_kausalarchitektur_und_support_rueckkopplung.md](../04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md).
  - Entkopplung von [`run_quickstart_demo.py`](../../src/deepsupport/runners/run_quickstart_demo.py) über die öffentliche API `simulate_scenario_universes`, optionale `[dl]`-Paket-Extras in [`pyproject.toml`](../../pyproject.toml), gepinnte Referenzumgebung `requirements-lock.txt` und saubere relative Repo-Pfade.

---

## Verwandte Dokumente

| Dokument | Bezug |
| :--- | :--- |
| [Master-Synopse DGP V5.0](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Zentraler Ergebnisbericht über alle 10 Welten, Multi-Seed-Läufe, Stresstests und 6 Modellfamilien |
| [Kausalarchitektur & Rückkopplungslogik DGP V5.0](../04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Mechanistische Erklärung der drei Supportkanäle (`fachlich`, `ueberfachlich`, `psychosozial`) |
| [Revisions-Berichtsheft Zahlen & Prosa](../03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Vollständiges Prüfprotokoll der Qualitäts-Gates `AP 0` und `AP 8` |
| [Executive Summary (EN)](../EXECUTIVE_SUMMARY_EN.md) | Kompakte englischsprachige Zusammenfassung des Gesamtprojekts |
| [Projektentwicklung & Evolution](../08_project_evolution/DeepSupport_Projektentwicklung.md) | Chronologische Gesamtentwicklung von Phase 1 (DE) bis Phase 5 (DGP V5.2) |
