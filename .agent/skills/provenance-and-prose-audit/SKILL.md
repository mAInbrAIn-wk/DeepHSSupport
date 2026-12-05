---
name: provenance-and-prose-audit
description: >-
  Verbindliche Qualitätssicherungs-Routine für Zahlen-Provenienz (@prov-Ausweise) und nüchterne, epistemisch präzise Wissenschaftsprosa. Immer ausführen nach dem Erstellen oder Überarbeiten von Ergebnisberichten, README.md, Synopsen oder Benchmark-Tabellen.
---

# Provenance & Prose Audit Protocol (AP 0)

## 1. Zweck & Verbindlichkeit

Kein aktives Ergebnisdokument im Repository (`README.md`, `docs/03_evaluations_and_benchmarks/`, `docs/04_causal_and_simulation/`) darf unbelegte Zahlen, veraltete Altlauf-Reste, Phantom-Parameter oder überschwängliche Werbesprache enthalten.

Jeder Berichts- und Review-Durchgang durchläuft zwingend **zwei technische Prüfroutinen** mit lückenloser Protokollierung im zentralen Revisions-Berichtsheft (`docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md`).

---

## 2. Der „Ausweis für jede Zahl“ (`@prov` & `@prov-calc`)

1. **Lauf-Ebene (`run_manifest.json`):** Jeder Benchmark-Ordner besitzt ein `run_manifest.json` (erzeugt über `deepsupport.evaluation.table_renderer.write_run_manifest`).
2. **Zahlen-Ebene:** Jede empirische Kennzahl in aktiven Berichten wird entweder direkt über `table_renderer.py` gerendert oder trägt unmittelbar hinter der Zahl einen im gerenderten Markdown unsichtbaren, maschinell auflösbaren Herkunftsausweis:
   ```markdown
   **0,7843**<!-- @prov: outputs/S01_baseline_v5/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.knockout_rr.total_A_vs_B -->
   ```
   Abgeleitete Differenzen/Quotienten nutzen `@prov-calc`:
   ```markdown
   **+3,93 pp**<!-- @prov-calc: (b - a)*100 | a=outputs/S01_v5/metrics/gt.json::drop_A | b=outputs/S01_v5/metrics/gt.json::drop_B -->
   ```
   Reine Methodenkonstanten (z. B. Signifikanzniveau, Architektur-Hyperparameter) können mit `<!-- @prov-const: methodenkonstante -->` gekennzeichnet werden.

---

## 3. Pflicht-Ausführung der beiden Prüfskripte

Immer über die whitelisted Python-Umgebung aufrufen:

```powershell
$env:PYTHONPATH = "src"
C:\GitHub_public\.venv\Scripts\python.exe -m deepsupport.evaluation.provenance_auditor README.md docs/03_evaluations_and_benchmarks/<datei>.md --write-ledger --strict
C:\GitHub_public\.venv\Scripts\python.exe -m deepsupport.evaluation.prose_auditor README.md docs/03_evaluations_and_benchmarks/<datei>.md --fix-clear-superlatives --write-ledger
```

---

## 4. Entscheidungsregeln bei Befunden & Berichtsheft-Pflicht

1. **`MISSING_PROVENANCE` (Zahl stimmt mit JSON überein, Ausweis fehlte):** `@prov:`-Kommentar ergänzen und im Berichtsheft als `Ausweis ergänzt` protokollieren.
2. **`VALUE_MISMATCH` (Zahl im Text weicht vom JSON-Istwert ab):**
   - Zahl durch exakten JSON-Wert samt `@prov:` ersetzen.
   - **Zwingende Kontextprüfung:** Den gesamten umgebenden Absatz prüfen! Dreht sich ein Vorzeichen um, fällt ein Unterschied ins Konfidenzintervall oder ändert sich die Modell-Rangfolge, muss die textliche Deutung sachlich angepasst oder gestrichen werden.
   - Im Berichtsheft als `Zahl & Interpretation korrigiert` protokollieren.
3. **`BROKEN_PROVENANCE_REF` / Phantom-Zahl (kein passendes JSON auffindbar):** Niemals schätzen! Entweder aus dem echten Code neu berechnen, streichen oder mit `> [!CAUTION] **[UNBELEGTE ZAHL – USER-ENTSCHEIDUNG NÖTIG]**` markieren + Eintrag ins Berichtsheft.
4. **Prosa-Befunde (`HYPE_SUPERLATIVE`, `UNIVERSAL_QUANTIFIER`, `SANDBOX_EPISTEMIC_OVERREACH`, `TEXT_NUMBER_DISSONANCE`, `UNKNOWN_CODE_IDENTIFIER`):**
   - Eindeutige Superlative direkt versachlichen.
   - Inhaltliche Grenzfälle mit `> [!WARNING] **[PROSA-PRÜFUNG FÜR USER-REVIEW]:** ...` kennzeichnen und im Berichtsheft dokumentieren.
