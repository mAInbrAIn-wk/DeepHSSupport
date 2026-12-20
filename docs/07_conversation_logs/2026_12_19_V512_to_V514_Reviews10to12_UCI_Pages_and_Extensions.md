---
created: 2026-12-19
last_updated: 2026-12-19
status: abgeschlossen
tags: [conversation-log, v5.12, v5.13, v5.14, ap18, ap19, ap20, uci, knapsack, evalues, fairness, gformula, github-pages]
---

# Entwicklungs- und Konversationsprotokoll (15.–19. Dezember 2026): Releases `V5.12.0` bis `V5.14.0` (`AP 18`–`AP 20`)

Dieses Protokoll dokumentiert die drei abschließenden Konsolidierungs- und Erweiterungsrunden auf **DGP V5.1** im Anschluss an [`2026_12_15_V58_to_V511_Reviews7to9_LearningCurves_StudentTime_and_README.md`](2026_12_15_V58_to_V511_Reviews7to9_LearningCurves_StudentTime_and_README.md).

---

## 1. Review #10 & Release `V5.12.0` (`AP 18`, 15. Dezember 2026)

- **Auflösung der `20 %`-Ex-ante-Obergrenzen-Überschreitung (`AP 18.1`):** Exakte `K`-Konvergenzstudie (`K ∈ {12, 20, 50, 100}` + geglätteter Ex-ante-GBDT) bewies, dass kein Leakage vorlag, sondern diskrete `1/K`-Quantisierung bei `K = 12/20`; ab `K = 50/100` (`36,08` > `34,20`, SUTVA `max |Δ| = 0,0`) ist die Rangordnung sauber hergestellt.
- **Einheitliche `R = 50`-Policy-Basis (`AP 18.2`) & dynamische 16-Szenarien-Spannweite (`AP 18.3`):** Beseitigung der Mischbasis (`R = 20`-Mittel neben `R = 50`-Deltas) durch Nachaggregation aller Stunden-/Teilnahmekennzahlen über alle 50 gespeicherten Seeds sowie Ersatz des fest codierten Index `10` durch dynamisches `argmin`/`argmax` (`S02` bis `S03`).
- **`inf`-Guard in `allocation.py` (`AP 18.4`), Schaufenster-`README.md` (`AP 18.5`) & `R = 20`-Stundenbudget-Studie (`AP 18.8`):** Unter fixiertem prospektivem Stundenbudget schlagen `T-Learner`, `DR-AIPW` und `Pilot-Regime` die 2-Variablen-Regel über alle vier getesteten Kontingente (`5 %–20 %`-Äquivalent).

---

## 2. Review #11 & Release `V5.13.0` (`AP 19`, 16. Dezember 2026)

- **Strenge Eingabe-, Masken-, Budget- & Typ-Verträge (`AP 19.1`–`19.2`):** Harte Validierung in `allocation.py` (`budget_tol=0.0`, stetiges Nullbudget) und Missingness-/Typ-treuer Vergleich in `alignment.py`.
- **Kanonischer Clean-Commit-Lauf (`AP 19.5`) & Endpunkt-Zählidentitäten (`AP 19.3`):** `S01_baseline_v51` sauber auf Commit `6ee46a4` (`git_dirty: false`, `max_abs_diff = 0,0`) neu gerechnet, Top-Level-Alias `dropout_rates` entfernt, 2-Minuten-Vertrauensspur ([`VERIFICATION_WALKTHROUGH.md`](../VERIFICATION_WALKTHROUGH.md)) und 5-Fragen-Estimand-Matrix ergänzt.
- **`0/1-Knapsack`-Zerlegung & Kosten-Fehlschätzungs-Stresstest (`AP 19.4`):** HiGHS-MILP vs. Greedy über `R = 20` Seeds zeigte: Exakte Optimierung verschärft Fehler auf unkalibrierten Beobachtungs-Proxys, verbessert aber kalibrierte Scores (`Orakel`).

---

## 3. Review #12 & Release `V5.14.0` (`AP 20`, 19. Dezember 2026)

Auf Basis eines zwölften externen Reviews sowie klarer Nutzer-Vorgaben (historische Namen `DeepHSSupport` / `DeepHSSurvial_Archive` unverändert lassen; transparente Agentendateien im Root behalten; lokale Ausführung inkl. Realdaten-Download) wurden sämtliche Arbeitspakete `AP 20.1` bis `AP 20.15` vollständig umgesetzt:

1. **Korrektheit, Terminologie & Ehrlichkeit (`AP 20.1`–`20.6`):**
   - Strenger Knapsack-Solver-Optimalitätsvertrag in `allocation.py` (`solver_status`, `mip_gap`, `proven_optimal`, `mip_rel_gap=0.0`, Abbruch bei Timeout ohne bewiesene Optimalität) + `R = 20`-Neulauf.
   - Entfernung von `y_dropout` aus dem IV-Tabellenexport (`iv_encouragement.py`).
   - Nicht-blockierender `static-quality`-CI-Job (`ruff` + `mypy`), neue Prosa-Regel `CLAIM_WITHOUT_INTERVAL`, Greenland-&-Robins-(1986)-Typologie (`immune`/`helped`/`doomed`/`hurt`), Entfernung aller verbliebenen „Obergrenze“-Begriffe, explizite Tabelle **„Eingebaut vs. Emergent“** (`LIMITATIONEN_FUTURE_WORK.md`) und praktische Effektgrößen-Einordnung (`+0,28 pp` / ~1 Extrarettung je `~35` Plätze).
2. **Visualisierung, Hygiene & Entwürfe (`AP 20.7`–`20.9`, `20.15`):**
   - Drei neue deterministische Vektorgrafiken (`causal_forest_plot_v51.svg`, `worlds_waterfall_and_strata_v51.svg`, `deepsurv_cif_calibration_v51.svg`), 17 historische `outputs/`-Ordner nach `outputs/_archive/` verschoben (`outputs/README.md`), aktive `scripts/` nach Zweck umbenannt, `docs/interactive/` & Dash-Altskripte archiviert und `data_v4_grid` aus Git entfernt.
   - Freigabe-Entwurf einer entschlackten 3-Ebenen-Startseite (`DE` + `EN`) und Gliederungs-/Tabellenplan für ein 6–8-seitiges Kurzpaper als Artefakte bereitgestellt.
3. **Wissenschaftliche & Präsentations-Erweiterungen (`AP 20.10`–`20.14`):**
   - **Externer Realdaten-Anker (`AP 20.14`):** UCI *Predict Students' Dropout and Academic Success* (*Realinho et al., 2022*, CC BY 4.0, `N = 4.424`, 5-Fold CV am Sem.-2-Landmark) bestätigt Rangordnung vs. Kalibrierung, Stärke der 2-Variablen-Regel (`ROC-AUC 0,8943`), Kalibrierungsvorsprung von `XGBoost` (`BSS 0,5878` vs. `0,4969`) und die schwere Trennbarkeit von `Enrolled` (`PR-AUC 0,5208`).
   - **E-Values (`AP 20.11`):** Skalengetreue Gegenüberstellung beobachteter E-Values auf `psychosozial` (`1,58`, KI-Grenze `1,19`) gegen den realen eingebauten Bounding-Faktor `B = 1,1424` (`soziale_integration < 0,35 | X_std`).
   - **Fairness-Audit (`AP 20.12`, `R = 20`):** Erstakademiker werden von reinem `ML-Risiko` trotz höheren wahren Vollzugangsnutzens (`46,67` vs. `37,25 / 1.000`) unterversorgt (`-1,60 pp`), während Uplift-Verfahren Angebote stärker in diese Gruppe verschieben (`0,00` bis `+2,40 pp`).
   - **Parametrische 16-Semester-g-Formula (`AP 20.13`):** Erster Schätzer am exakt identischen `Welt A/B`-Estimand (`standard RR 0,9058`, `oracle 0,8735` vs. wahr `0,7815`) mit eingebauter Natural-Course-Fehlspezifikationsdiagnose.
   - **Statische GitHub-Pages-Erklärseite (`AP 20.10`):** `scripts/build_static_site.py` -> `docs/site/index.html` + `docs/site/data.json` + `.github/workflows/pages.yml`.

---

## Verwandte Dokumente

| Dokument | Bezug |
| :--- | :--- |
| [Master-Synopse DGP V5.1](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Vollständige Auswertung inkl. Abschnitten `1.5`, `2.6` und `3.4` (`v5.14.0`) |
| [Revisions-Berichtsheft Zahlen & Prosa](../03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Einträge `31`–`33` (`AP 18`–`AP 20`) |
| [Projektentwicklung](../08_project_evolution/DeepSupport_Projektentwicklung.md) | Gesamtchronologie bis `v5.14.0` |
| [Interaktive Erklärseite (`docs/site/index.html`)](../site/index.html) | Statische 4-Tab-Webseite aus den JSON-Artefakten |
