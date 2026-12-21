---
created: 2026-12-21
last_updated: 2026-12-21
status: abgeschlossen
tags: [protokoll, v5.15, ap21, review13, knapsack, results-registry, explorer, crowding, dgp-v5.1]
---

# Protokoll: Review #13, Eine Ergebniswahrheit (`results_registry.json`), Geführter 3-Ansichten-Explorer & Kapazitäts-Crowding (`AP 21` / `v5.15.0`)

## Entwicklungs-Historie & User-Entscheidungen

**Datum:** 20.–21. Dezember 2026  
**Kontext:** Systematische Prüfung des 13. externen KI-Reviews und Umsetzung aller neun Teilpakete von `AP 21` (Release `v5.15.0` auf unverändertem `DGP V5.1` mit `FROZEN_CONFIG_SHA256 = 0d9b31dc...`).

### Zentrale User-Leitentscheidungen:
> *„Das klingt alles sehr vernünftig, zu allen Fragen gerne ein Ja. Einen LXC-Lauf kann ich ebenfalls starten, gib mir Bescheid, wenn es soweit ist! Vielen Dank“*

Die vier freigegebenen Richtungsentscheidungen:
1. **`AP 21.1` Knapsack-Strict-Modus:** Einmalige Neulösung mit minimal verschärfter Kapazität (`limit · (1 − 1e-9)`) statt stiller Gleitkomma-Reparatur bei `allow_suboptimal=False` (und harter `RuntimeError`, falls auch die Neulösung fehlschlägt) plus differenziertes Statusfeld `optimality_status`.
2. **`AP 21.9` Kapazitätsabhängige Förderwirkung (Crowding):** Opt-in-Laufzeitschalter (`crowding_efficacy_factor`, `crowding_after_fachsem` in `ALLOWED_SIM_RUNTIME_KEYS`, Standard `1.0` -> `100 %` bit-identisch zu `DGP V5.1`) samt fertigem `PythonLXC`-Runner (`R = 20` Seeds).
3. **`AP 21.6` README-Neuaufbau:** Zusammenführung des offenen `AP 20.8`-Entwurfs mit Review #13 zu einem neuen Freigabe-Entwurf (`DE` + `EN`), bevor die Live-`README.md` ersetzt wird.
4. **`AP 21.8` Urheberschafts-Fallstudie:** Erstellung eines lückenlos belegten Faktenblatts zu `Welt B_t2`, sodass der eigentliche Essay in eigener Stimme verfasst werden kann.

---

## 1. Kern-Umsetzungen in `AP 21` (`v5.15.0`)

### Phase A — Korrektheit & Datenverträge (`AP 21.1` – `AP 21.3`)
- **Knapsack-Strict-Modus & Statusdifferenzierung (`AP 21.1` in `src/deepsupport/evaluation/allocation.py` & `scripts/bench_knapsack_cost_stress.py`):**
  - Verifizierte Ursache im `v5.14.0`-Lauf: Genau `1/280` Lösungen (`per_seed/seed_14_89014.json`) löste wegen HiGHS-Gleitkommatoleranz (`~1e-7`) eine nachträgliche Reparatur aus (`proven_optimal=False`) und wurde trotzdem unter `allow_suboptimal=False` zurückgegeben.
  - Neuer Vertrag: Einmalige Neulösung mit `limit * (1 - 1e-9)`; bei weiterem Scheitern unter `allow_suboptimal=False` folgt `RuntimeError`; neues Feld `optimality_status ∈ {"optimal", "optimal_within_requested_gap", "feasible_repaired", "time_limit_feasible", "trivial"}` nebst `mip_rel_gap_requested` und `mip_gap_achieved` (`proven_optimal=True` ausschließlich für `optimal`/`trivial`).
  - Lokaler Neulauf `R = 20` mit `time_limit_s = 120.0` erreicht **280/280 direkt bewiesen optimal (`0` Reparaturfälle)**.
- **Kanonische Schlüsselnamen (`AP 21.2`):** `run_quickstart_demo.py`, `build_static_site.py`, `docs/site/index.html` und beide neuen SVGs nutzen ausschließlich kanonische Bezeichner (`outcome_response_types.*`, `noncompletion_rates_h16`); Alt-Aliasse (`always_dropouts`, `rescued_compliers`, `harmed_defiers`, `dropout_rates`) sind per Vertragstest ausgeschlossen.
- **Einheitliches `[dev]`-Onboarding (`AP 21.3`):** Beide Betriebssystemblöcke (Linux/macOS & Windows PowerShell) installieren zuerst `pip install -e ".[dev]"`, stellen den ~3-Minuten-Demolauf vor die Tests und weisen `[dl,dev]` als optionale zweite Stufe aus.

### Phase B — Eine Ergebniswahrheit, zwei neue Grafiken & Geführter Explorer (`AP 21.4` – `AP 21.7`)
- **Zentrales Ergebnisregister (`AP 21.4` in `scripts/build_results_registry.py` -> `docs/site/results_registry.json`):** Löst jede berichtete Kennzahl maschinell über `resolve_json_keypath` mit vollständigen Metadaten (`question`, `population`, `decision_time`, `intervention`, `comparison`, `endpoint`, `unit`, `uncertainty_type`, `n_seeds`, `what_not_to_conclude`) auf und übersetzt eingefrorene `S01_baseline_v51`-Alt-Strata-Schlüssel über eine explizite Mapping-Tabelle. Das veraltete Zweit-Bundle `docs/site/data.json` wurde entfernt.
- **Zwei neue Kern-SVGs (`AP 21.5` in `src/deepsupport/evaluation/svg_charts.py`):**
  1. `docs/assets/worlds_branching_timeline_v51.svg`: Reduzierte Startgrafik auf die drei Kernwelten `B`, `A`, `B_t2` und die zwei zentralen Vergleiche.
  2. `docs/assets/individual_effect_2x2_v51.svg`: 2×2-Wirkungsmatrix (`3.940` *Helped*, `48` *Hurt*, Netto `+3.892` = `+7,78 pp`, beobachteter Abbruch `+7,67 pp`, Verweildauer-Paradoxon `+0,23` vs. `−0,39 Sem.`) neben der ausgegrauten Beobachter-Sicht.
- **Prosa-Terminologie-Gate & README-Freigabeentwurf (`AP 21.6`):** Neue Regel `ENDPOINT_TERM_MISMATCH` in `prose_auditor.py` prüft `@prov`-Endpunkte und Angebots-/Regimegrößen gegen die Satzprosa (`0` Befunde über alle 9 CI-Dokumente); zusammengeführter Freigabe-Entwurf `entwurf_readme_ap21_de_en.md` (`DE` + `EN`).
- **Geführter 3-Ansichten-Ergebnisexplorer (`AP 21.7` in `scripts/build_static_site.py` -> `docs/site/index.html`):** Liest ausschließlich `results_registry.json`; enthält 3 fachliche Ansichten (*Risiko*, *Wirkung*, *Vergabe*), interaktive 2×2-Beobachter-Umschaltung, streng skalengetrennte Adjustierungsleiter (`RR`-Panel vs. `HR`-Panel ohne gemischte Achsen), Differenz zur 2-Variablen-Regel mit diskreten Budget-Buttons (`5/10/15/20 %`), Kopfzahl (`R = 50`) vs. Stunden (`R = 20`), Unsicherheits-Umschalter (*Mittelwert-KI* vs. *Kohorten-Quantile `p2,5–p97,5`*), zugängliche Wertetabellen, aufklappbare Register-Nachweise und *„Was darf ich daraus nicht schließen?“*-Boxen.

### Phase C — Urheberschaft & Opt-in-Kapazitäts-Crowding (`AP 21.8` – `AP 21.9`)
- **Fallstudien-Faktenblatt (`AP 21.8`):** Vollständig belegtes Dossier `fallstudie_b_t2_faktenblatt.md` mit Chronologie, Code-Ankern und direktem `t0 = 0` vs. `t0 = 2`-Zahlenvergleich für die eigene Textfassung.
- **Opt-in-Kapazitäts-Crowding & abgeschlossener `PythonLXC`-Lauf (`AP 21.9` in `config.py`, `engine.py`, `scripts/bench_capacity_crowding_lxc.py`, `outputs/capacity_crowding_v51/`):**
  - Clean-Commit-Lauf auf `PythonLXC` (`git_commit = 608e137`, `git_dirty = false`, `R = 20` Seeds à `N = 20.000`, `2.216 s`) erfolgreich abgeschlossen und in `results_registry.json` (`131` Einträge), `docs/assets/capacity_crowding_v51.svg`, den Ergebnisexplorer (`docs/site/index.html`), Abschnitt `1.6` von `master_synopse_v5_gesamt.md` sowie `LIMITATIONEN_FUTURE_WORK.md` integriert.
  - Zentrale Befunde: (1) Unter gleichmäßiger Dämpfung (`f = 1,00 -> 0,20`) bleibt die `10 %`-Rangfolge stabil, während Netto-Rettungen im Vollzugang von `42,14` auf `7,16 / 1.000` sinken und Zeitüberlastungs-Schäden (`Hurt`) von `1,10` auf `3,82 / 1.000` ansteigen. (2) Unter endogener Auslastungs-Überfüllung (`γ = 1,0`) zeigt sich eine nicht-monotone Budgetkurve (`50/50-Pilot` kulminiert bei `5 %` mit `9,17` und fällt bis `20 %` auf `7,09 / 1.000`), und die geringere Beratungsstunden-Last von `DR-AIPW` dreht den `15 %`-Vergleich klar zugunsten von `DR-AIPW` (`Δ(DR − 2-Var.) = +1,88 [+1,23; +2,53]` bei `γ = 1,0`). (3) Der untere Clamping-Rand `f = 0,20` bei extremem `γ = 2,0` (`15–20 %`) ist explizit dokumentiert.

---

## Verwandte Dokumente

| Dokument | Bezug |
| :--- | :--- |
| [Revisions-Berichtsheft Zahlen & Prosa](../03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Eintrag 34 protokolliert alle `AP 21`-Korrekturen und Gates |
| [2-Minuten-Vertrauensspur (`VERIFICATION_WALKTHROUGH.md`)](../VERIFICATION_WALKTHROUGH.md) | Verifikation inkl. `results_registry.json` und `test_ap21_review13_contracts.py` |
| [Master-Synopse DGP V5.1](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Aktualisierter Knapsack-Vertrag (`280/280 optimal`, `0` Reparaturen) |
| [Projektentwicklung & Evolution](../08_project_evolution/DeepSupport_Projektentwicklung.md) | Fortschreibung der Projektchronik bis Release `v5.15.0` |
| [Konversationsprotokoll Dez. 2026 (`V5.12`–`V5.14`)](2026_12_19_V512_to_V514_Reviews10to12_UCI_Pages_and_Extensions.md) | Vorheriger Entwicklungsstand (`AP 18`–`AP 20`) |
