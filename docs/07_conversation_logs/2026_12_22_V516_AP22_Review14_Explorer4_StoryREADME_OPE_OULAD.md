---
created: 2026-12-22
last_updated: 2026-12-22
status: abgeschlossen
tags: [conversation-log, dgp-v5.1, v5.16, ap22, review14, explorer, readme, ope, oulad, colab]
---

# Entwicklungs- und Konversationsprotokoll: Review #14 (`AP 22` / Release `v5.16.0`)

**Datum:** 22. Dezember 2026 | **Release:** `v5.16.0` (Simulator **DGP V5.1**, `FROZEN_CONFIG_SHA256` unverändert)

---

## 1. Ausgangslage & Entscheidungen des Nutzers

Aufbauend auf Review #14 wurden sämtliche Code-, CI-, Präsentations- und Methodikpunkte geprüft und mit vier klaren Leitentscheidungen freigegeben:

1. **Zugängliche Bildergeschichte sofort live (`README.md` + `README_EN.md`):** Verknüpft mit dem aktiven GitHub-Pages-Explorer (`https://mainbrain-wk.github.io/DeepHSSupport/`), Google-Colab-Quickstart, offenem Mensch-KI-Transparenzhinweis ganz oben, 3-Kanal-Mermaid-Wirkdiagramm, eingebundenen SVGs, 10-Begriffe-Glossar und `0` internen `AP`-Nummern im Fließtext.
2. **Transparenz statt Verstecken:** `AGENTS.md`, `GEMINI.md`, `.agent/` und `docs/07_conversation_logs/` bleiben ausdrücklich offen im Repository stehen; ein automatischer Secret-/Token-Scan über alle 20 Dateien bestätigte **`0` Treffer**.
3. **Thematische Umbenennung der Test-Suite:** Alle 10 früher nach Review-/AP-Nummern benannten Testdateien wurden nach Fachfunktion umbenannt und in [`tests/README.md`](../../tests/README.md) inventarisiert.
4. **Beide optionalen Methodenerweiterungen vollständig umgesetzt:** Off-Policy Evaluation ohne Parallelwelten (`AP 22.6`, `R = 20`) sowie der Längsschnitt-Realdaten-Anker auf den öffentlichen Open-University-Verlaufsdaten (`OULAD`, `AP 22.7`, CC BY 4.0).

---

## 2. Umgesetzte Arbeitspakete (`AP 22.1 – AP 22.7`)

### `AP 22.1` — Exaktes Stundenbudget, `SeedSequence`-Migration & CRC32-Schlüsseltest
- `compute_prospective_hour_budget()` in [`allocation.py`](../../src/deepsupport/evaluation/allocation.py) gibt exakte ungerundete Fließkommawerte zurück.
- Alle verbliebenen `population_seed + 100`-Ableitungen in 5 Modulen (`iv_encouragement.py`, `sensitivity_grid.py`, `run_multiseed_causal_validation.py`, `run_overnight_extensions_v5.py`, `bench_exante_k_and_hour_budget.py`) wurden durch `spawn_simulation_rng()` (`numpy.random.SeedSequence([population_seed, 1])`) in [`engine.py`](../../src/deepsupport/simulation/engine.py) ersetzt — 100 % bit-identisch zu `DGP V5.1`, weil `simuliere_verlaeufe()` sämtliche Zufallszahlen deterministisch über `SplitMix64` zieht.

### `AP 22.2` — Abhängigkeits-Hygiene, blockierendes `ruff`-CI-Gate & thematische Tests
- Redundante `requirements.txt` und ungenutztes `[dashboard]`-Extra entfernt; `Dockerfile` installiert direkt aus `pyproject.toml`.
- `ruff check src tests` (`E9, F63, F7, F82`) läuft nun blockierend im `core-contracts`-CI-Job (dabei fehlenden `List`-Import in `grid_runner.py` behoben); `README_EN.md` in beide strikten CI-Auditoren aufgenommen.
- Alle 10 `test_ap*`/`test_review*`-Dateien nach Thema umbenannt, [`tests/README.md`](../../tests/README.md) erstellt und neue Vertragstests in [`tests/test_off_policy_evaluation_and_trajectories.py`](../../tests/test_off_policy_evaluation_and_trajectories.py) ergänzt.

### `AP 22.3` — 4-Ansichten-Ergebnisexplorer & lokaler Doppelklick (`file://`)
- [`build_explorer_trajectories_and_survival.py`](../../scripts/build_explorer_trajectories_and_survival.py) extrahierte drei reale Einzelfall-Trajektorien aus `S01_baseline_v51` (`STUD001474` *Helped*, `STUD036243` *Hurt* mit 5 Modulabwürfen, `STUD006064` *Doomed* mit `+2 Sem.`) sowie die `DeepSurv`-Risikogruppen-Überlebenskurven (`naive` vs. `Aalen-Johansen CIF`).
- [`build_results_registry.py`](../../scripts/build_results_registry.py) bündelt nun **`140` maschinell geprüfte Kennzahlen** in `docs/site/results_registry.json`; [`build_static_site.py`](../../scripts/build_static_site.py) spiegelt die Daten zusätzlich nach `docs/site/results_registry.js` (für sofortiges Öffnen per Doppelklick ohne Webserver) und ergänzt Ansicht 4 *„Eine Person, zwei Welten“*, Überlebenskurven, `OULAD`-Sequenzvergleich, naive Cox-Selektionsfalle und `OPE`-Drill-down.

### `AP 22.4` & `AP 22.5` — Bildergeschichten-`README.md` / `README_EN.md` & Colab-Quickstart
- [`readme_renderer.py`](../../src/deepsupport/evaluation/readme_renderer.py) rendert beide Einstiegsseiten (`README.md` & `README_EN.md`) deterministisch und zu 100 % `@prov`-geprüft.
- [`notebooks/deepsupport_quickstart.ipynb`](../../notebooks/deepsupport_quickstart.ipynb) bietet den lauffähigen 3-Minuten-CPU-Einstieg in Google Colab.

### `AP 22.6` — Off-Policy Evaluation ohne Parallelwelten (`R = 20`)
- [`bench_off_policy_evaluation.py`](../../scripts/bench_off_policy_evaluation.py) (Ergebnis in [`outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json`](../../outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json) und [`docs/assets/off_policy_evaluation_v51.svg`](../assets/off_policy_evaluation_v51.svg)):
  - Beobachtungs-`DR-OPE` aus `Welt A` unterschätzt den wahren `10 %`-Policy-Nutzen deutlich (`DR-AIPW`: `5,65` statt wahr `12,98 / 1.000`, `95 %-Cov. = 35 %`, Spearman-`ρ = 0,230`).
  - Ein realistischer `50/50`-Evaluationspilot (nur ein Ausgang pro Person) liefert mit `Pilot DR-OPE` unverzerrte Schätzungen (`12,57`, `95 %-Cov. = 100 %`, Spearman-`ρ = 0,655` bei `10 %` und `0,825` bei `20 %`) und senkt die Schätzvarianz gegenüber reinem `IPW` um **`66,3 %`** (`10 %`) bzw. **`67,5 %`** (`20 %`).

### `AP 22.7` — OULAD-Längsschnitt-Realdaten-Anker (`CC BY 4.0`)
- [`bench_oulad_real_sequence_anchor.py`](../../scripts/bench_oulad_real_sequence_anchor.py) (Ergebnis in [`outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json`](../../outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json), Rohdaten unter `data/oulad/` per `.gitignore` ausgeschlossen):
  - `N = 26.361` aktive Belegungen am Tag-60-Landmark (`23.985` eindeutige Studierende aus `32.593` Rohbelegungen, Nicht-Abschlussrate `41,64 %`, `5-Fold StratifiedGroupKFold`): Mit Noten liegt `XGBoost` (`ROC-AUC = 0,8424`, `BSS = 0,3634`) leicht vor `PyTorch Weekly GRU` (`0,8393`, `BSS = 0,3569`) und deutlich vor der `2-Var.-Regel` (`0,7821`, `BSS = 0,2328`); im notenblinden Aktivitätsmodus erreicht `XGBoost` `0,8117` (`BSS = 0,3055`) gegenüber `PyTorch Weekly GRU` mit `0,8047` (`BSS = 0,2936`).

---

## Verwandte Dokumente

| Dokument | Bezug zu diesem Protokoll |
| :--- | :--- |
| [Projektübersicht (`README.md`)](../../README.md) | Live geschaltete Bildergeschichte (`v5.16.0`) |
| [English README (`README_EN.md`)](../../README_EN.md) | Gleichwertige englische Einstiegsseite |
| [Master-Synopse DGP V5.1](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Neue Abschnitte `1.7` (`OPE`) & `3.5` (`OULAD`) |
| [Revisions-Berichtsheft Zahlen & Prosa](../03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Eintrag Nr. 35 (`AP 22 / v5.16.0`) |
| [Limitationen & Future Work](../../LIMITATIONEN_FUTURE_WORK.md) | Erweiterte *Eingebaut vs. Emergent*-Tabelle, `OULAD`, `OPE` & Audit-Grenzen |
| [Test-Übersicht (`tests/README.md`)](../../tests/README.md) | Thematisches Inventar aller 22 Test-Suiten |
