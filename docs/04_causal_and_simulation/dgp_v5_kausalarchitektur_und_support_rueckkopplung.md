---
created: 2026-12-07
last_updated: 2026-12-07
status: abgeschlossen
tags: [dgp-v5, kausalarchitektur, dag, support-kanaele, rueckkopplung, parallelwelten, iv-encouragement]
---

# Kausalarchitektur & Rückkopplungslogik der drei Förderkanäle in DGP V5.0

> [!IMPORTANT]
> **Methodischer Leitfaden zum Simulator (`src/deepsupport/simulation/engine.py`):**  
> Dieses Dokument erklärt die **strukturelle Mechanik** des Datengenerierenden Prozesses (DGP V5.0) — insbesondere warum sich die drei Förderkanäle (`fachlich`, `ueberfachlich`, `psychosozial`) nicht bloß in ihren Parameterwerten, sondern in ihrer **kausalen Topologie, Rückkopplungsstruktur und Beobachtbarkeit** grundlegend unterscheiden. Genau diese strukturelle Asymmetrie erklärt, warum identische Kausalschätzer die drei Kanäle im Beobachtungsmodus (`standard`) systematisch unterschiedlich gut identifizieren.

---

## 1. Warum die drei Förderkanäle kausal völlig unterschiedlich funktionieren

In realen Hochschulverwaltungsdaten (`standard`-Modus: Prüfungsnoten, Fehlversuche, ECTS-Punkte, Demografie, Teilnahmelisten) sind **Prüfungsleistungen beobachtbar**, innere Zustände wie **Motivation $\mu_{it}$** und **soziale Integration $\sigma_{it}$** hingegen **unbeobachtet** (nur im diagnostischen `oracle`-Modus sichtbar). DGP V5.0 bildet drei archetypische Wirkungs- und Selektionspfade ab:

| Dimension | 1. Fachlicher Support (`SUP01–SUP06`, z. B. Mathe-/Programmier-Tutorien) | 2. Überfachlicher Support (`SUP07–SUP09`, z. B. Lerncoaching, Zeitmanagement) | 3. Psychosozialer Support (`SUP10–SUP12`, z. B. Psychologische / Studienberatung) |
| :--- | :--- | :--- | :--- |
| **Auslöser der Selbstselektion ($A_{it,k}$)** | **Beobachtbare Leistungsdefizite:** erwartete Note $\varepsilon_{it} > 2{,}0$ sowie vorangegangene Fehlversuche (`versuche > 0`, $+20\text{ pp}$ je Fehlversuch) im belegten Pflichtmodul. | **Latente Motivationskrise:** sinkende Motivation $\mu_{it} < 0{,}5$ (mit Apathie-Dämpfung unterhalb $\mu_{it} < 0{,}20$). | **Latente Integrationskrise:** niedrige soziale Integration $\sigma_{it} < 0{,}5$ (mit Apathie-Dämpfung unterhalb $\sigma_{it} < 0{,}20$). |
| **Primärer Wirkungsort im DGP** | **Ausschließlich Prüfungsnote** (`fachlicher_boost` in `simuliere_pruefung`, inkl. `carryover_faktor = 0,5` auf Folgeversuche). **Kein** direkter Pfeil auf die Abbruchgleichung! | **Direkter Boost auf latente Motivation $\mu_{it}$** (und sekundär $\sigma_{it}$) vor den Semesterprüfungen. | **Direkter Boost auf latente soziale Integration $\sigma_{it}$** (und sekundär $\mu_{it}$). |
| **Wirkungspfad auf Studienabbruch ($Y_{it}$)** | **Rein indirekt (vollständig mediiert):** bessere Note $\to$ weniger Fehlversuche / geringerer CP-Rückstand / keine Drittversuchs-Exmatrikulation $\to$ geringeres Abbruchrisiko. | **Doppelt (direkt + geschlossene Rückkopplung):** $\mu_{it}$ senkt `berechne_dropout` direkt **und** verbessert Prüfungsnoten, deren Bestehen wiederum $\mu_{i,t+1}$ stützt. | **Überwiegend direkt über $\sigma_{it}$** in `berechne_dropout` (geringere direkte Notenkopplung als `fachlich`). |
| **Zeitliche Eigendynamik & Rückkopplung der Zustandsvariable** | Endogene Leistungsfortschreibung: gute Semester-GPAs senken $\varepsilon_{i,t+1}$ dauerhaft (`0,85 * alt + 0,15 * sem_gpa`). | **Starke endogene Rückkopplungsschleife:** Fehlversuche senken $\mu_{i,t+1}$ (`-0,12` je Fail), bestandene Semester heben $\mu_{i,t+1}$ (`+0,04`). | **Keine Leistungs-Rückkopplung (reiner Random Walk):** Prüfungsnoten verändern $\sigma_{i,t+1}$ **nicht**; ohne Support driftet $\sigma_{it}$ exogen gemäß $\mathcal{N}(0, 0{,}04^2)$. |
| **Folge für Beobachtungs-Kausalschätzer (`standard` vs. `oracle`)** | **Geringe `standard`–`oracle`-Lücke, aber Mediationsfalle:** Da die Selektion auf beobachtbaren Fehlversuchen/Noten beruht, reicht `standard` zur Confounding-Kontrolle weitgehend aus. Wer jedoch auf *gleichzeitige* Noten konditioniert, blockiert den gesamten indirekten Wirkungspfad (*Overadjustment*). | **Mittlere `standard`–`oracle`-Lücke & starkes Time-Varying Confounding:** Frühere Prüfungsverläufe dienen in `standard` als partieller Proxy für $\mu_{it}$, können aber wegen `A_{t-1} -> mu_{t-1} -> Note_{t-1} -> A_t` nur über G-Methoden (MSM, Cross-Fitted DML, G-Computation) sauber entflochten werden. | **Größte `standard`–`oracle`-Lücke (unbeobachtetes Confounding):** Da der exogene Random Walk von $\sigma_{it}$ kaum Spuren in vorherigen Noten hinterlässt, bleibt in reinen Verwaltungsdaten (`standard`) ein Rest-Confounding bestehen — exakt hier wird eine exogene **Instrumentvariable ($Z_i \to A_i \to Y_i$)** benötigt! |
| **Zeitkosten-Gegenkraft (`Workload`)** | Hoch (`30 h` $\times$ `kosten_faktor`) $\to$ spürbares Modulabwurf- und Overload-Risiko bei Erwerbstätigen. | Moderat (`10 h` $\times$ `kosten_faktor`). | Niedrig bis moderat (`5–15 h` $\times$ `kosten_faktor`). |

---

## 2. Kausales Strukturdiagramm (DGP V5.0 innerhalb eines Semesters $t$)

```mermaid
flowchart LR
    subgraph Latente_Zustaende["Unbeobachtete Zustände (nur in oracle sichtbar)"]
        EN["Erwartete Note eps(t)"]
        MOT["Motivation mu(t)<br/>(mit Noten-Rückkopplung)"]
        SOZ["Soziale Integration sigma(t)<br/>(exogener Random Walk)"]
    end

    subgraph Verwaltungsdaten["Beobachtbare Historie (standard)"]
        HIST["Vorsemester-Noten, Fehlversuche,<br/>CP-Rückstand, Erwerbsstunden"]
        NUDGE["Optionales Instrument Z_i<br/>(Zufällige Einladung, AP 7.2)"]
    end

    subgraph Support["Endogene Support-Wahl A_it"]
        FACH["A_fach (Tutorien, 30h)"]
        UEBF["A_uebf (Lerncoaching, 10h)"]
        PSYCH["A_psych (Beratung, 5-15h)"]
    end

    subgraph Outcomes["Semester-Ergebnis t"]
        OVL["Zeitbudget-Overload &<br/>Modulabwurf"]
        GRADE["Prüfungsnoten &<br/>Fehlversuche (Mediatoren)"]
        DROP["Studienabbruch Y_it /<br/>Zwangsexmatrikulation"]
    end

    HIST -->|"Selektion (beobachtbar)"| FACH
    EN -->|"Selektion"| FACH
    MOT -->|"Selektion (latent)"| UEBF
    SOZ -->|"Selektion (latent)"| PSYCH
    NUDGE -.->|"Exogener Impuls (+pp)"| PSYCH

    FACH -->|"Noten-Boost (+Carry-over)"| GRADE
    UEBF -->|"Boost +mu(t)"| MOT
    PSYCH -->|"Boost +sigma(t)"| SOZ

    FACH --> OVL
    UEBF --> OVL
    PSYCH --> OVL
    OVL --> GRADE
    OVL --> DROP

    MOT --> GRADE
    SOZ --> GRADE
    GRADE -->|"Indirekter Pfad"| DROP
    GRADE -->|"Endogene Rückkopplung (+/- mu)"| MOT
    MOT -->|"Direkter Schutz"| DROP
    SOZ -->|"Direkter Schutz"| DROP
```

---

## 3. Synchronisierte Parallel- & Kontrollwelten (`A–I`, `B_t2`, `S00`, `S17`, `IV`)

Um Beobachtungsschätzer nicht gegen plausible Geschichten, sondern gegen exakt definierte kontrafaktische Zielgrößen zu prüfen, koppelt `engine.py` sämtliche Zufallsströme deterministisch an `(studierenden_id, population_seed)` und das Prüfungsrauschen an `(Student, Modul, Versuch)`. Auch wenn ein Angebot in einer Gegenwelt gesperrt ist (`blocked = True`), führt der Generator identische *Pad-Draws* auf `rng_support` aus:

1. **Regime- & Kanal-Welten (`A` bis `H`):** Vollzugang (`A`), Null-Support (`B`), Einzelkanal-Knockouts (`C, D, E`) und Einzelkanal-Isolationen (`F, G, H`).
2. **Volumenkalibrierte Zufallswelt (`Welt I`):** Vergibt exakt die in `Welt A` realisierten marginalen Angebotswahrscheinlichkeiten ohne Selbstselektion (`rct_support_uptake = True`). Trennt die Differenz `Welt A − Welt B` entlang des Pfads `(B -> I -> A)` in den Effekt unter zufälliger Vergabe gleichen Angebotsvolumens (`I vs. B`) und den Sortiergewinn bedarfsgetriebener Selbstselektion (`A vs. I`).
3. **Zeitechte Verzweigungswelt (`Welt B_t2`):** Läuft bis einschließlich Fachsemester 2 **bit-identisch** zu `Welt A` und sperrt Support erst ab Fachsemester 3 (`block_support_after_fachsem = 2`). Liefert für alle Überlebenden nach Semester 2 ($T_i > 2$) das exakte individuelle Potential-Outcome-Paar $(Y_i(A_{>2}), Y_i(B_{>2}))$ für faire Policy-Vergaberegeln ohne *Immortal-Time-Bias*.
4. **Gezielte Falsifikationswelten (`S00_placebo_null` & `S17_harmful_overload`):**
   - In `S00_placebo_null` (`support_effect_multiplier = 0`, `support_kosten_faktor = 0`) wählen Studierende in der Krise weiterhin aktiv Support, aber jede Trajektorie bleibt zu 100 % identisch zu `Welt B` ($\text{RR}_{\text{true}} \equiv 1{,}0000$). Damit lässt sich direkt messen, ob ein Schätzer im `standard`-Modus bei `psychosozial` (Random-Walk-Confounding ohne Noten-Proxy!) eine erhöhte Falsch-Positiv-Rate zeigt.
   - In `S17_harmful_overload` erzeugt Zeitüberlastung ohne pädagogischen Nutzen echten Netto-Schaden ($\text{RR}_{\text{true}} > 1{,}00$, endliches `NNH`).
5. **Encouragement-IV-Brücke (`Z -> A -> Y`, `src/deepsupport/causal/iv_encouragement.py`):** Eine zufällige Erstsemester-Einladung $Z_i \in \{0, 1\}$ identifiziert über Wald-IV und 2SLS den *Local Average Treatment Effect (LATE)* selbst auf dem unbeobachtet konfundierten Kanal `psychosozial`, ohne Zugriff auf `oracle`-Variablen zu benötigen.

---

## Verwandte Dokumente

| Dokument | Bezug |
| :--- | :--- |
| [Master-Synopse DGP V5.0](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Vollständige empirische Ergebnisse aller Parallelwelten, Kausalschätzer und Kontrastszenarien |
| [Config-Audit & V5-Roadmap](config_audit_und_v5_roadmap.md) | Herleitung aller Parameterverteilungen ($\kappa = 9{,}0$, DSW-Erwerbsmodell, Destatis-Quoten) |
| [Mediator-vs.-Confounder-Leitfaden](mediator_vs_confounder_leitfaden.md) | Zeitliche Lag-Struktur (`prev` vs. `cum`) und Vermeidung von Overadjustment |
| [RNG-Synchronisierung Diagnose](../06_misc/rng_synchronisierung_diagnose2.md) | Technische Dokumentation der Pad-Draws für exakte Individual-Kontrafaktik |
