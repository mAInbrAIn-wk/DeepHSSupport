# Externer Realdaten-Anker: UCI *Predict Students' Dropout and Academic Success*

- **Quelle:** UCI Machine Learning Repository, Dataset ID `697` — *Predict Students' Dropout and Academic Success*
- **Autorinnen/Autoren:** Valentim Realinho, Jorge Machado, Luís Baptista, Mónica V. Martins (2022)
- **Publikation:** *Predicting Student Dropout and Academic Success*, Data `7(11)`, 146, DOI: [`10.3390/data7110146`](https://doi.org/10.3390/data7110146) / UCI DOI: [`10.24432/C5MC89`](https://doi.org/10.24432/C5MC89)
- **Lizenz:** Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Umfang:** `N = 4.424` reale Studierende eines portugiesischen Hochschulverbunds (mehrere Bachelorstudiengänge), `36` Eingangs-, Sozioökonomie- sowie Semester-1/2-Leistungsmerkmale, 3-Zustands-Zielvariable (`Graduate`, `Dropout`, `Enrolled`).

## Epistemische Rolle in DeepSupport (`AP 20.14`)

Dieser reale Hochschuldatensatz dient ausschließlich als **externer Prognose-, Kalibrierungs- und Entscheidungsregel-Anker** am Ende des 2. Fachsemesters (Landmark $t_0 = 2$):
- **Was er prüft:** Ob die im Simulator beobachteten Prognose-Muster — Trennung von Rangordnung (`ROC-AUC`/`PR-AUC`) vs. Kalibrierung (`BSS`/`ECE`), starke Vorhersagekraft der Semester-1–2-Leistungsbilanz, Abstand einer einfachen 2-Variablen-Regel gegenüber ML sowie die 3-Zustands-Struktur (`Graduate` / `Dropout` / noch `Enrolled`) — auch auf realen Hochschuldaten auftreten.
- **Was er ausdrücklich nicht prüft:** Der Datensatz enthält **keine** dokumentierte Förderteilnahme und **keine** kontrafaktischen Potential Outcomes. Kausale Identifikation und Uplift-Allokation bleiben daher bewusst auf den Simulator (oder externe randomisierte Hochschulstudien) beschränkt.
