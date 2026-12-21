---
created: 2026-12-15
last_updated: 2026-12-21
status: abgeschlossen
tags: [survival-analysis, deepsurv, competing-risks, aalen-johansen, cif, kalibrierung, pycox, dgp-v5.1, provenance]
---

# Warum `DeepSurv` lange schlecht kalibriert war: Baseline-Hazard, Competing Risks (`Aalen-Johansen CIF`) und die Einordnung von `PyCox`

> [!IMPORTANT]
> **Leitfrage dieses Erklärdokuments:** Über mehrere Entwicklungsstufen von DeepSupport fiel auf, dass `Landmark DeepSurv` Studierende zwar ordentlich nach ihrem Abbruchrisiko **sortierte** (guter `C-Index` und gute `ROC-AUC`), bei den vorhergesagten **Wahrscheinlichkeiten** (`Brier Score` und `Brier Skill Score`) aber deutlich schlechter abschnitt als ein gewöhnliches binäres MLP oder `XGBoost`. Dieses Dokument erklärt Schritt für Schritt die mathematische Ursache im Simulator (**DGP V5.1**, Release `v5.15.0`), wie die diskrete **Aalen-Johansen Cumulative Incidence Function (`CIF`)** das Problem in [`deep_survival.py`](../../src/deepsupport/models/deep_survival.py) behebt und wie sich das verbreitete Python-Paket **`pycox`** (Kvamme et al.) in genau diese Problematik einordnet.

---

## 1. Das Grundprinzip von Cox und `DeepSurv`: Sortieren ohne Wahrscheinlichkeit

Ein klassisches Cox-Proportional-Hazards-Modell – und ebenso seine neuronale Verallgemeinerung **`DeepSurv`** (Katzman et al., 2018) – modelliert die momentane Abbruch-Hazardrate im Semester $t$ als Produkt zweier Terme:

$$h_{\text{drop}}(t \mid x_i) = h_{0,\text{drop}}(t) \cdot \exp\bigl(\eta_\theta(x_i)\bigr)$$

Dabei liefert das neuronale Netz ausschließlich den skalaren **Log-Risikoscore $\eta_\theta(x_i) \in \mathbb{R}$** (ohne Bias-Term in der letzten Schicht). Beim Training über die **Breslow Partial Log-Likelihood** (`cox_counting_process_breslow_loss` in [`deep_survival.py`](../../src/deepsupport/models/deep_survival.py)) kürzt sich die unbekannte Basis-Hazardrate $h_{0,\text{drop}}(t)$ vollständig heraus:

$$\mathcal{L}_{\text{Cox}}(\theta) = -\frac{1}{N_{\text{events}}} \sum_{i : \delta_i = 1} \left( \eta_\theta(x_i) - \ln \sum_{j \in \mathcal{R}(t_i)} \exp\bigl(\eta_\theta(x_j)\bigr) \right)$$

**Was folgt daraus für die Metriken?**
1. **Rang-Metriken (`C-Index`, `ROC-AUC`) funktionieren sofort:** Für die Frage *„Hat Person A ein höheres Risiko als Person B?“* genügt $\eta_\theta(x_A) > \eta_\theta(x_B)$. Man braucht überhaupt keine Wahrscheinlichkeit in $[0, 1]$.*(Historische Anmerkung: In der frühen Vorgängerphase `DL` scheiterte `DeepSurv` zusätzlich schon beim Training mit `ROC-AUC` um `0,50`, weil Mini-Batches zu klein oder unsortiert waren und `tf.cumsum` bei vielen zeitgleichen Semester-Abbrüchen – sogenannten Ties – reihenfolgeabhängige Artefakte erzeugte. Das wurde in V4/V5 durch paarweise Risikoset-Maskierung mit `reduce_logsumexp` und große Batches behoben.)*
2. **Kalibrierungs-Metriken (`Brier Score`, `BSS`) verlangen eine Wahrscheinlichkeit $\hat{p}_i(\tau) \in [0, 1]$:** Um aus dem einheitenlosen Score $\eta_\theta(x_i)$ die Wahrscheinlichkeit zu berechnen, dass eine nach Semester 2 aktive Person bis zum Horizont $\tau = 16$<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: horizon_tau_semesters --> abbricht, muss man nachträglich die Basis-Hazardrate auf den Trainingsdaten schätzen. Und genau an dieser Stelle lag der methodische Fehler.

---

## 2. Der Kalibrierungsfehler: Warum Studienabschluss keine neutrale Rechtszensierung ist

### 2.1 Was die Standard-Breslow-Formel stillschweigend annimmt

In fast allen Lehrbüchern und Standardpaketen (darunter `lifelines`, `scikit-survival` und `pycox.models.CoxPH`) folgt nach dem Training von `DeepSurv` derselbe Zweischritt:

1. Man schätzt zu jedem Semester $t$ den Breslow-Basissprung für Studienabbruch (`event_drop == 1`) aus allen Personen, die zu Semesterbeginn $t$ noch im Studium sind ($\mathcal{R}(t) = \{j : T_j \ge t\}$):
   $$\Delta \hat{H}_{0,\text{drop}}(t) = \frac{d_{\text{drop}}(t)}{\sum_{j \in \mathcal{R}(t)} \exp\bigl(\eta_\theta(x_j)\bigr)}, \qquad \hat{H}_{0,\text{drop}}(\tau) = \sum_{t \le \tau} \Delta \hat{H}_{0,\text{drop}}(t)$$
2. Man rechnet den kumulierten Hazard über die Exponentialformel in eine Ausfallwahrscheinlichkeit bis $\tau = 16$<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: horizon_tau_semesters --> um:
   $$\hat{p}_{\text{naiv}}(\tau \mid x_i) = 1 - \exp\Bigl(-\hat{H}_{0,\text{drop}}(\tau)\cdot \exp\bigl(\eta_\theta(x_i)\bigr)\Bigr)$$

Für **Schritt 1** ist es völlig legitim, reguläre Studienabsolventen im Semester ihres Abschlusses aus dem Risikoset $\mathcal{R}(t+1)$ herauszunehmen (*cause-specific hazard*): Wer nach Semester 7 seinen Bachelor hat, kann in Semester 8 nicht mehr abbrechen.

**Schritt 2** ist jedoch bei einem konkurrierenden Ereignis mathematisch falsch! Die Formel $1 - \exp(-H_{0,\text{drop}}(16)\,e^{\eta_i})$ beantwortet nämlich eine **fiktive Gegenwelt-Frage** (*hypothetisches Netto-Risiko*):
> *„Mit welcher Wahrscheinlichkeit würde Person $i$ bis Semester 16 abbrechen, wenn es **unmöglich wäre, jemals einen Studienabschluss zu machen**, sodass alle Studierenden gezwungen wären, 16 Semester lang weiter dem Abbruchrisiko ausgesetzt zu bleiben?“*

### 2.2 Was in den Semestern 7 bis 16 im Hochschulsimulator konkret passiert

```mermaid
flowchart LR
    S2["Aktive Kohorte nach Sem. 2<br/>(N_test = 6.929)"] --> S6["Sem. 3–6:<br/>Hohes Risikoset, Abbrüche laufen auf"]
    S6 --> GRAD["Sem. 6–9: Konkurrierendes Ereignis!<br/>~78 % schließen regulär ab<br/>und verlassen das Risikoset dauerhaft"]
    S6 --> LATE["Sem. 10–16: Kleines Rest-Risikoset<br/>(Langzeitstudierende mit weiteren Abbrüchen)"]
    LATE --> NAIV["Naive Formel 1 - exp(-H0(16)*e^eta):<br/>Wendet die späten Hazards der Sem. 10–16 so an,<br/>als wären auch alle Absolventen noch gefährdet!<br/>-> Ø Vorhersage 29,02 % statt 21,88 %"]
    GRAD --> CIF["Aalen-Johansen CIF:<br/>Reduziert S_all(t) durch Abbruch UND Abschluss<br/>-> Ø Vorhersage 20,15 %, BSS +0,0469 besser"]
    LATE --> CIF
```

In unserem Studium schließen fast vier Fünftel der nach Semester 2 Aktiven zwischen Semester 6 und 9 erfolgreich ab. Ab Semester 10 befinden sich nur noch wenige Langzeitstudierende im Risikoset $\mathcal{R}(t)$. Wenn unter diesen verbleibenden Langzeitstudierenden in den Semestern 10–16 weitere Abbrüche auftreten, erzeugt das merkliche Hazard-Sprünge $\Delta \hat{H}_{0,\text{drop}}(10), \dots, \Delta \hat{H}_{0,\text{drop}}(16)$ (kleiner Nenner!).

Die naive Formel addiert diese späten Hazard-Sprünge einfach für **alle** Studierenden auf – so als stünde eine durchschnittliche Studentin, die längst in Semester 7 ihren Abschluss gemacht hat, in den Semestern 8 bis 16 immer noch unter Abbruchgefahr. Das treibt jede vorhergesagte Abbruchwahrscheinlichkeit systematisch nach oben (ein klassischer Befund der Biostatistik: *1 minus Kaplan-Meier überschätzt die kumulative Inzidenz unter Competing Risks*, vgl. Putter, Fiocco & Geskus, 2007).

---

## 3. Die Lösung: Competing-Risk-Kalibrierung über die diskrete Aalen-Johansen `CIF`

Sobald wir **Studienabbruch (Ursache 1)** und **Studienabschluss (Ursache 2)** als zwei sich gegenseitig ausschließende, konkurrierende Austrittsarten behandeln, gilt ein einfacher Erhaltungssatz: In Semester $t$ kann nur noch abbrechen, wer bis Ende Semester $t-1$ **weder abgebrochen noch abgeschlossen** hat!

Sei $S_{\text{all}}(t-1 \mid x_i) = P(T_i > t-1 \mid x_i)$ die gemeinsame Wahrscheinlichkeit, zu Beginn von Semester $t$ überhaupt noch aktiv eingeschrieben zu sein. Mit den beiden ursachenspezifischen Hazards $\lambda_{1}(t \mid x_i) = \Delta \hat{H}_{0,\text{drop}}(t)\,e^{\eta_1(x_i)}$ (Abbruch) und $\lambda_{2}(t \mid x_i) = \Delta \hat{H}_{0,\text{grad}}(t)\,e^{\eta_2(x_i)}$ (Abschluss) beträgt die gesamte Austrittswahrscheinlichkeit im Semester $t$:

$$p_{\text{exit}}(t \mid x_i) = 1 - \exp\bigl(-\lambda_1(t \mid x_i) - \lambda_2(t \mid x_i)\bigr)$$

Dieser Austritt teilt sich proportional zu den beiden Intensitäten auf Abbruch und Abschluss auf (`estimate_competing_risk_cif_tau` in [`deep_survival.py`](../../src/deepsupport/models/deep_survival.py)):

$$\text{CIF}_{\text{drop}}(\tau \mid x_i) = \sum_{t \le \tau} S_{\text{all}}(t-1 \mid x_i) \cdot p_{\text{exit}}(t \mid x_i) \cdot \frac{\lambda_1(t \mid x_i)}{\lambda_1(t \mid x_i) + \lambda_2(t \mid x_i)}$$

$$\text{CIF}_{\text{grad}}(\tau \mid x_i) = \sum_{t \le \tau} S_{\text{all}}(t-1 \mid x_i) \cdot p_{\text{exit}}(t \mid x_i) \cdot \frac{\lambda_2(t \mid x_i)}{\lambda_1(t \mid x_i) + \lambda_2(t \mid x_i)}$$

mit der Fortschreibung $S_{\text{all}}(t \mid x_i) = S_{\text{all}}(t-1 \mid x_i)\cdot\bigl(1 - p_{\text{exit}}(t \mid x_i)\bigr)$. Für jede einzelne Person gilt damit zu jedem Horizont exakt die Wahrscheinlichkeitsbilanz:

$$\text{CIF}_{\text{drop}}(\tau \mid x_i) + \text{CIF}_{\text{grad}}(\tau \mid x_i) + S_{\text{all}}(\tau \mid x_i) = 1$$

### Empirischer Effekt auf `S01_baseline` (`DGP V5.1`, Landmark $t_0 = 2$)

![DeepSurv Kalibrierung: Naive Zensierung vs. Competing-Risk CIF](../assets/deepsurv_cif_calibration_v51.svg)

Auf dem identischen `DeepSurv`-Netz ($N_{\text{test}} = $ 6929<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: n_test_students -->, beobachtete Abbruchquote $\pi_0 = $ 21,88 %<!-- @prov-calc: p * 100 ; p=outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json::dropout_prevalence_pi0 -->, Null-Brier 0,1709<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: brier_null_baseline -->) zeigt der direkte Vergleich in `deepsurv_competing_risk_cif_calibration.json`:

| Kalibrierungs- / Modellvariante (`S01_baseline`, $t_0 = 2$, $\tau = 16$) | Ø Vorhergesagtes Risiko (vs. $\pi_0 = $ 21,88 %<!-- @prov-calc: p * 100 ; p=outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json::dropout_prevalence_pi0 -->) | `ROC-AUC` (Sortierung) | `Brier Score` ($\downarrow$) | `Brier Skill Score` (`BSS` $\uparrow$) |
| :--- | ---: | ---: | ---: | ---: |
| **1. `DeepSurv` + naives Netto-Risiko** ($1 - \exp(-H_{0,\text{drop}}(16)e^{\eta})$) | 29,02 %<!-- @prov-calc: p * 100 ; p=outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json::naive_net_risk_calibration.mean_predicted_risk --> (+7,14 pp<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: delta_mean_pred_naive_minus_observed_pp --> zu hoch) | 0,8750<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: naive_net_risk_calibration.roc_auc --> | 0,1099<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: naive_net_risk_calibration.brier_score --> | 0,3569<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: naive_net_risk_calibration.brier_skill_score --> |
| **2. `DeepSurv` + Aalen-Johansen Competing-Risk `CIF`** (`AP 12.1`) | **20,15 %**<!-- @prov-calc: p * 100 ; p=outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json::cif_calibration.mean_predicted_risk --> (-1,73 pp<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: delta_mean_pred_cif_minus_observed_pp -->) | **0,8767**<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: cif_calibration.roc_auc --> | **0,1019**<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: cif_calibration.brier_score --> | **0,4038**<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: cif_calibration.brier_skill_score --> |
| **3. Referenz: Direktes `Landmark Binary MLP`** (Kreuzentropie auf $Y \in \{0, 1\}$) | kalibriert auf $\pi_0$ | 0,8786<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: landmark_binary_mlp_reference.roc_auc --> | 0,1014<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: landmark_binary_mlp_reference.brier_score --> | 0,4069<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: landmark_binary_mlp_reference.brier_skill_score --> |

Man erkennt genau das theoretisch erwartete Bild: Die `ROC-AUC` war mit 0,8750<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: naive_net_risk_calibration.roc_auc --> schon vorher fast identisch zum `Binary MLP` (weil $\eta_\theta(x_i)$ monoton richtig sortierte!), aber das mittlere Risiko lag wegen der ignorierten Abschlüsse um +7,14 pp<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: delta_mean_pred_naive_minus_observed_pp --> zu hoch. Allein die korrekte Competing-Risk-Umrechnung über die `Aalen-Johansen CIF` verbessert den `Brier Skill Score` um **+0,0469**<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: delta_cif_minus_naive_bss --> und bringt `DeepSurv` bis auf `0,0005` im `Brier Score` an das direkt auf den binären Horizont trainierte MLP heran – während `DeepSurv` zusätzlich die gesamte zeitliche Verlaufsform über die Semester $t = 3 \dots 16$ liefert (`C-Index` = 0,8168<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: deepsurv_c_index -->, `Within-Semester C-Index` = 0,9475<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: deepsurv_c_index_within_semester -->).

---

## 4. Einordnung von `PyCox` (Kvamme et al.): Was `PyCox` abdeckt – und warum wir eigene Losses nutzen

Das Paket **`pycox`** (Håvard Kvamme, Ørnulf Borgan & Ida Scheel, 2019; aufgebaut auf `torchtuples`) ist in der Python-Community die bekannteste Referenzbibliothek für neuronale Survival-Modelle. Konzeptionell haben wir uns in DeepSupport eng an den Modellfamilien aus `pycox` orientiert, die Losses und Evaluatoren aber bewusst direkt in PyTorch und Keras 3 implementiert. Der Vergleich im Einzelnen:

| Modellfamilie in `pycox` | Entsprechung in `DeepSupport` | Wie `pycox` kalibriert & warum eine Direktübernahme bei uns nicht reichte |
| :--- | :--- | :--- |
| **`pycox.models.CoxPH`** (`DeepSurv`, Katzman et al. 2018) | `deep_survival.py` (Landmark) & `PyTorchCoxPHExtended` (`src/deepsupport/models/torch/cox.py`) | **1. Dasselbe Competing-Risk-Problem:** `CoxPH.compute_baseline_hazards()` + `predict_surv_df()` in `pycox` schätzt exakt die Einzel-Ereignis-Breslow-Formel $\exp(-H_0(t)e^{\eta})$! Hätten wir `pycox.models.CoxPH` unverändert für `DeepSurv` genutzt, hätte es denselben `+7,14 pp`-Kalibrierungsfehler erzeugt.<br>**2. Keine Links-Trunkierung `(t_start, t_stop)`:** `pycox` erwartet pro Person genau ein Paar `(duration, event)` ab $t=0$ mit statischen Kovariaten $x_i$. Für zeitveränderliche Semester-Panels (Counting-Process-Intervalle `(t_start, t_stop]` nach Andersen & Gill, in denen Studierende mit aktualisierten Noten und Support-Teilnahmen jedes Semester neu ins Risikoset eintreten) unterstützt `pycox` keine verzögerte Eintrittszeit `t_start`! *(Hinweis zur Begriffsklärung: Das ist **Links-Trunkierung / Delayed Entry** im Counting-Process-Panel, keine Linkszensierung.)*<br>**3. Tie-Handling:** `pycox` nutzt standardmäßig eine Subsampling-Näherung ohne exakte Breslow-Bindungsmaskierung, was bei stark diskreten Semesterdaten (tausende Ereignisse in $t \in \{1,\dots,16\}$) ungenauer ist als unsere exakte Risikoset-Matrix. |
| **`pycox.models.CoxTime`** (Kvamme et al. 2019, nicht-proportionale Hazards $h(t\mid x) = h_0(t)\exp(g(t, x))$) | `PyTorchCoxTime` (`src/deepsupport/models/torch/cox.py`) | Wir haben die Kernidee von `CoxTime` (Aufhebung der Proportional-Hazards-Annahme durch explizite Zeit-Kovariaten-Interaktion $g(t, x)$) direkt auf unser zeitveränderliches Counting-Process-Panel `(t_start, t_stop, event)` übertragen. |
| **`pycox.models.LogisticHazard`** (`Nnet-survival`, Gensheimer & Narasimhan 2019) | `logistic_hazard.py`, `extended_logistic_hazard.py`, `PyTorchLogisticHazard`, `PyTorchExamGRU` | Diskretisiert die Zeit in feste Intervalle (bei uns natürlich gegeben durch Fachsemester oder Prüfungsschritte!) und schätzt per binärer Kreuzentropie direkt die bedingte Schritt-Hazardwahrscheinlichkeit $h_k(x_{ik}) = P(T = k \mid T \ge k, x_{ik})$. Auf Einzel-Schritt-Ebene (`Step Brier`, `Step BSS`) ist `LogisticHazard` bereits **direkt auf Wahrscheinlichkeiten kalibriert**, weil es keinen unnormierten Log-Score $\eta$, sondern Logits pro Risikoschritt lernt. |
| **`pycox.models.DeepHit`** (`DeepHitSingle` & **`DeepHit` für Competing Risks**, Lee et al. 2018) | `dynamic_deephit.py` (`Dynamic DeepHit`, 3-Zustands-Ausgabe) | `DeepHit` ist in `pycox` das **einzige** Modell, das konkurrierende Risiken nativ unterstützt, indem es per Softmax direkt die gemeinsame diskrete Wahrscheinlichkeitsverteilung $P(T = t, \text{Ursache} = k \mid x)$ über alle Zeitpunkte und Ursachen lernt (also die `CIF` direkt ausgibt, ergänzt um einen Ranking-Loss). Unsere Erweiterung in `dynamic_deephit.py` überträgt dies nach Lee et al. (2019, *Dynamic-DeepHit*) auf rekurrente 3D-Semestersequenzen. |

### Kurzfazit für unser Projekt

1. **Warum keine harte Abhängigkeit von `pycox`?** `pycox` (zuletzt 2021/2022 aktiv gepflegt, gekoppelt an `torchtuples` und ältere `numba`/`pandas`-Konventionen) löst weder das Counting-Process-Panel mit zeitveränderlichen Kovariaten `(t_start, t_stop]` noch die Competing-Risk-Kalibrierung für `CoxPH`/`DeepSurv`. Unsere eigenen Implementierungen decken alle vier relevanten `pycox`-Architekturen (`DeepSurv/CoxPH`, `CoxTime`, `LogisticHazard`, `DeepHit`) ab, bleiben aber frei von Legacy-Wrappern und laufen unter aktuellen `PyTorch 2.x`- und `Pandas 2.x`-Versionen.
2. **Wann welches Survival-Modell wählen?**
   - Für **zeitdiskrete Hochschuldaten** (Semester- oder Prüfungsschritte) sind diskrete Hazard-Modelle (`LogisticHazard` / `Exam-GRU` / Panel-`XGBoost`) natürlicher als stetige Cox-Modelle, weil Bindungen (*Ties*) kein Störfall, sondern der Normalfall sind und Schritt-Wahrscheinlichkeiten direkt kalibriert aus dem Modell fallen.
   - Nutzt man dennoch ein stetiges Proportional-Hazards-Modell wie **`DeepSurv`** für eine Horizont-Prognose, darf man Studienabschlüsse bei der Wahrscheinlichkeitsumrechnung **nicht** als gewöhnliche Rechtszensierung in $1 - \exp(-H_0(\tau)e^{\eta})$ einsetzen, sondern muss über die **`Aalen-Johansen CIF`** sowohl Abbruch- als auch Abschluss-Abgänge aus dem Risikoset abziehen.

---

## Verwandte Dokumente

| Dokument | Themenbereich | Bezug zu diesem Leitfaden |
| :--- | :--- | :--- |
| [Grundlagen Survival-Analyse und Zensierung](grundlagen_survival_analyse_und_zensierung.md) | Mathematische Basis | Formale Definitionen von $S(t)$, $h(t)$, Rechtszensierung, Intervallzensierung und Links-Trunkierung |
| [Master-Synopse DGP V5.1](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Empirischer Benchmark | Abschnitt 3.1 mit den `DeepSurv`-Ergebnissen (`AP 12.1`) im Vergleich zu `XGBoost` und `Binary MLP` |
| [Implementierung `deep_survival.py`](../../src/deepsupport/models/deep_survival.py) | Quellcode | `cox_counting_process_breslow_loss` und `estimate_competing_risk_cif_tau` |
| [Analytische Survival-Loss-Tests](../../tests/test_survival_losses.py) | Vertragstests | Unit-Tests für Tie-Invarianz, Links-Trunkierung `(t_start, t_stop)` und Competing-Risk-Summenerhaltung $\text{CIF}_1 + \text{CIF}_2 + S_{\text{all}} = 1$ |
| [Limitationen & Future Work](../../LIMITATIONEN_FUTURE_WORK.md) | Ausblick | Drei-Zustands-Endpunktvertrag am Horizont Semester 16 und geplante Trennung von Fachwechsel vs. Hochschulabbruch |
