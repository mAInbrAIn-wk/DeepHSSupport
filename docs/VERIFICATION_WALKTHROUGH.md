---
created: 2026-12-16
last_updated: 2026-12-22
status: abgeschlossen
tags: [verifikation, reproduzierbarkeit, walkthrough, provenienz, estimand, dgp-v5.1, v5.16]
---

# In 2 Minuten eine Zahl vollständig nachprüfen (Vertrauensspur)

> [!IMPORTANT]
> **Zweck dieses Leitfadens:** Statt alle 43 Modelle oder 16 Szenarien auf einmal zu überblicken, verfolgt dieser Leitfaden genau **eine zentrale Behauptung** von der Forschungsfrage über die Python-Funktion, das saubere Laufmanifest (`git_dirty: false`) und die exakte Zählidentität im JSON bis zur Grafik und zur klar begrenzten Aussage (**DGP V5.1**, Release `v5.16.0`, synthetischer Simulator — keine empirische Hochschulstudie). Alle neuen Grafiken und der [interaktive 4-Ansichten-Ergebnisexplorer](https://mainbrain-wk.github.io/DeepHSSupport/) beziehen ihre Werte zudem aus einer einzigen geprüften Datei ([`docs/site/results_registry.json`](site/results_registry.json)).

---

## Die 6 Schritte der Nachprüfspur

### Schritt 1 — Eine konkrete Forschungsfrage & Estimand-Rahmen
**Frage:** *Wie stark senkt der freiwillige Zugang zu Studienunterstützung im Simulator den Nicht-Abschluss bis Semester 16 — und wem nützt bei knappem Budget (`10 %` Plätze nach Semester 2) eine gezielte Vergabe am meisten?*

- **Population:** Identische simulierte Kohorte ($N =$ 50.000<!-- @prov: outputs/S01_baseline_v51/run_manifest.json :: n_students --> ab Immatrikulation; für die Vergabe ab Sem. 3 die nach Sem. 2 aktiven Studierenden $T_i > 2$).
- **Endpunkt:** Primär `y_noncompletion_h16` (kein Abschluss bis Semester 16 = beobachteter Abbruch/Exmatrikulation plus am Horizont noch Aktive); der strikt beobachtete Abbruch `y_observed_dropout` wird getrennt ausgewiesen.
- **Vergleich:** Synchronisierte Parallelwelten mit gekoppeltem Zufall (Common Random Numbers via `SplitMix64` / Prüfungsrauschen).

---

### Schritt 2 — Die konkreten Python-Funktionen
- **Parallelwelten-Simulator:** [`simuliere_verlaeufe()`](../src/deepsupport/simulation/engine.py) erzeugt die synchronisierten Welten `A` (freiwilliger Support), `B` (kein Support) und `B_t2` (identisch zu `A` bis Sem. 2, ab Sem. 3 kein Support).
- **Endpunkt- & Zählidentitäts-Vertrag:** [`compute_simulator_ground_truth()`](../src/deepsupport/evaluation/causal_ground_truth_benchmark.py) prüft vor jedem Export per Assertion, dass `noncompletion_rates_h16` exakt `(beobachteter_abbruch + aktiv_am_horizont) / n_total` und `observed_dropout_rates` exakt `beobachteter_abbruch / n_total` entspricht (ohne Top-Level-Alias `dropout_rates`).
- **Allokation & Bewertung unter Budgetrestriktion:** [`allocate_under_hour_budget()`](../src/deepsupport/evaluation/allocation.py), [`allocate_optimal_knapsack_under_hour_budget()`](../src/deepsupport/evaluation/allocation.py) und [`evaluate_hour_allocation()`](../src/deepsupport/evaluation/allocation.py) trennen Budgetbestimmung (nur Training), Auswahlentscheidung (nur Ex-ante-Scores & geschätzte Stunden) und nachträgliche Auswertung auf realisierten Outcomes technisch voneinander.

---

### Schritt 3 — Das saubere Laufmanifest (`git_dirty: false`)
Öffne [`outputs/S01_baseline_v51/run_manifest.json`](../outputs/S01_baseline_v51/run_manifest.json):
- `git_commit`: **`6ee46a4`**
- `git_dirty`: **`false`**, `git_dirty_code`: **`false`**, `git_dirty_docs`: **`false`**
- `population_seed`: `99999`<!-- @prov: outputs/S01_baseline_v51/run_manifest.json :: population_seed -->, `split_seed`: `42`<!-- @prov: outputs/S01_baseline_v51/run_manifest.json :: split_seed -->, `dgp_version`: `"5.1"`
- `config_sha256`: `e669eaee415fcebc6c8d7e6489068d208857b02a117bb5d0805bc3f046415da1`
- Der automatisierte Soll-Ist-Abgleich gegen die zuvor veröffentlichten `v5.12`-Referenzzahlen liegt in [`outputs/S01_baseline_v51/metrics/clean_rerun_v513_diff.json`](../outputs/S01_baseline_v51/metrics/clean_rerun_v513_diff.json) (`max_abs_diff` = 0,0<!-- @prov: outputs/S01_baseline_v51/metrics/clean_rerun_v513_diff.json :: max_abs_diff --> über alle 10 Parallelwelten und alle Policy-Strategien).

---

### Schritt 4 — Die JSON-Felder & zwei unabhängige Gegenrechnungen
In [`outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json`](../outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json) lassen sich die Hauptzahlen auf zwei unabhängigen Wegen nachrechnen:

1. **Über die Rand-Zählungen (`three_state_breakdown`):**
   - `Welt A`: 36.083<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.three_state_breakdown.A.abschluss.n --> Abschlüsse, 13.873<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.three_state_breakdown.A.beobachteter_abbruch.n --> beobachtete Abbrüche und 44<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.three_state_breakdown.A.aktiv_am_horizont.n --> am Horizont Aktive -> Nicht-Abschluss = **27,834 %**<!-- @prov-calc: a*100.0 ; a=outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json::simulator_ground_truth.noncompletion_rates_h16.A -->, beobachteter Abbruch = **27,746 %**<!-- @prov-calc: a*100.0 ; a=outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json::simulator_ground_truth.observed_dropout_sensitivity.observed_dropout_rates.A -->.
   - `Welt B`: 32.191<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.three_state_breakdown.B.abschluss.n --> Abschlüsse, 17.706<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.three_state_breakdown.B.beobachteter_abbruch.n --> beobachtete Abbrüche und 103<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.three_state_breakdown.B.aktiv_am_horizont.n --> am Horizont Aktive -> Nicht-Abschluss = **35,618 %**<!-- @prov-calc: a*100.0 ; a=outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json::simulator_ground_truth.noncompletion_rates_h16.B -->, beobachteter Abbruch = **35,412 %**<!-- @prov-calc: a*100.0 ; a=outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json::simulator_ground_truth.observed_dropout_sensitivity.observed_dropout_rates.B -->.
   - Differenz: `36.083 − 32.191 = 3.892` zusätzliche Abschlüsse auf `50.000` Studierende = **+7,784 pp**<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.knockout_arr_pp.total_A_vs_B --> (bzw. **+7,666 pp**<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.observed_dropout_sensitivity.knockout_arr_pp.total_A_vs_B --> für rein beobachteten Abbruch).
2. **Unabhängige Gegenprobe über die 4 gekoppelten Outcome-Response-Typen (Greenland & Robins, 1986; JSON-Schlüssel `principal_stratification_A_vs_B`):**
   - 3.940<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n --> Gerettete (`helped`, Alt-Schlüssel `rescued_compliers`) minus 48<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n --> durch Zeitüberlastung Geschädigte (`hurt`, Alt-Schlüssel `harmed_defiers`) = exakt `3.892` Netto-Zusatzabschlüsse (**+7,784 pp**<!-- @prov: outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json :: simulator_ground_truth.knockout_arr_pp.total_A_vs_B -->).

---

### Schritt 5 — Die Abbildung & die einheitliche Multi-Seed-Referenz (`R = 50`)
Die Startseiten-Grafik [`docs/assets/policy_budget_crossover_v5.svg`](assets/policy_budget_crossover_v5.svg) wird deterministisch aus [`outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json`](../outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json) gerendert (`50`<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: n_completed_seeds --> unabhängige Kohorten):
- Bei `10 %` Kopfzahlbudget verhindert `DR-AIPW` **13,56**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean --> Nicht-Abschlüsse pro `1.000` Berechtigte gegenüber **10,72**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean --> für die 2-Variablen-Regel (gepaarte Differenz **+2,84**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean --> `[`+1,91<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0 -->`; `+3,76<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1 -->`]`).
- Bei `20 %` Kopfzahlbudget dreht sich das Verhältnis um (**27,45**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean --> für die 2-Variablen-Regel vs. **22,86**<!-- @prov: outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json :: policy_t2_multi_budget_R50_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean --> für `DR-AIPW`) — hält man dagegen das prospektive Stundenbudget fest, liegen `T-Learner`, `DR-AIPW` und `Pilot-Regime` über alle vier getesteten Stundenkontingente vorn.

---

### Schritt 6 — Was diese Spur belegt — und was ausdrücklich nicht
- **Belegt:** Alle Zahlen sind deterministisch und ohne manuelles Abtippen aus einem sauberen Commit reproduzierbar; die Rand- und Stratum-Zählungen stimmen auf `0,0` Abweichung überein; die Vergaberangfolge hängt messbar von Budgethöhe, Ressourcenart (Köpfe vs. Stunden) und Prüfungsrauschen ab.
- **Ausdrücklich nicht belegt:** Dass reale Hochschulförderung exakt `+7,78 pp` bewirkt oder dass ein bestimmtes Modell in einer realen Hochschule ohne Pilotprüfung überlegen ist. Auch automatisierte Provenienz- und Prosa-Audits sichern lediglich die Übereinstimmung zwischen Bericht und JSON — nicht die Übertragbarkeit des Simulators auf reale Studierende.

**Selbst in 20 Sekunden lokal nachprüfen:**
```bash
python -m pytest tests/test_golden_reproducibility.py tests/test_allocation_masks_and_alignment_contracts.py tests/test_registry_explorer_and_crowding_contracts.py -v
python src/deepsupport/evaluation/provenance_auditor.py --strict README.md README_EN.md docs/VERIFICATION_WALKTHROUGH.md
```

---

## Verwandte Dokumente

| Dokument | Themenbereich | Bezug zu dieser Vertrauensspur |
| :--- | :--- | :--- |
| [Projektübersicht (`README.md`)](../README.md) | Einstieg | Kompakte Darstellung der drei Leitfragen, Hauptergebnisse und Grenzen |
| [Master-Synopse DGP V5.1](03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Gesamt-Benchmark | Vollständige Tabellen, 5-Fragen-Estimand-Matrix, Knapsack-/Kosten-Stresstest & `AP 17` |
| [Revisions-Berichtsheft Zahlen & Prosa](03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Qualitätssicherung | Prüfprotokoll aller Audits samt expliziter Beschreibung der Audit-Grenzen |
| [Limitationen & Future Work](../LIMITATIONEN_FUTURE_WORK.md) | Methodische Grenzen | Einordnung der synthetischen Simulationsannahmen und Ausbaupfade |
