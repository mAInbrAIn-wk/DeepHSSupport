---
created: 2026-12-09
last_updated: 2026-12-09
status: abgeschlossen
tags: [protokoll, v5.4, v5.5, dgp-v5.1, crn-synchronisation, leakage-hardening, strict-twin, peer-review]
---

# Protokoll: Externe Reviews #3 & #4, Internes Fresh-Eyes-Audit, Simulator `DGP V5.1`, Zero-Leakage-Härtung & Strict Twin (`AP 9 – AP 10`)

## Entwicklungs-Historie & User-Leitentscheidungen

**Datum:** 07. Dezember – 09. Dezember 2026  
**Kontext:** Umsetzung der Härtungspakete `AP 9` (`DeepSupport V5.4`, drittes externes Review) und `AP 10` (`DeepSupport V5.5` / `DGP V5.1`, viertes externes Review kombiniert mit einem vollständigen internen 3-Subagenten-Code-Audit über Simulator, Kausal-/Policy-Schätzer, Feature-Builder, Tests und Paketierung).

### Zentrale User-Entscheidungen:
- **Simulator-Upgrade auf `DGP V5.1` statt Einfrieren unbereinigter Mechaniken:** Der im internen Audit entdeckte unbedingte First-Gen-Bonus auf `fachlich` (`N1`), die weltabhängige Ziehungsanzahl des gemeinsamen Zufallsgenerators (`N2`) sowie das fehlende Exmatrikulations-Flag nach drittem Fehlversuch der Bachelorarbeit wurden in `DGP V5.1` behoben; bestehende `*_v5`-Artefakte bleiben bis zum Abschluss der neuen `*_v51`-Über-Nacht-Läufe zerstörungsfrei erhalten.
- **Konsequente Leckage-Bereinigung:** Alle drei im Fresh-Eyes-Audit identifizierten Zeitfenster- und Risk-Set-Lecks (`N3` `strict_after_t0`, `N4` aktuelle Semester-Versuchszähler/`sem_cp_attempted`, `N5` Intra-Semester-Prüfungs-Shift) wurden auf strikt prä-semesterliche Historien (`< fachsemester`) umgestellt und durch Invarianz-Unit-Tests abgesichert.
- **Professionalisierter Keras-vs.-PyTorch-Zwillingsvergleich auf `PythonLXC`:** Einführung des schicht- und parameteridentischen Zwillingspaars `R12`/`R13` (`36.930` Parameter) mit symmetrisch fixierter CPU-Thread-Anzahl, abgetrennter Warm-up-Epoche und Hardware-/Versions-Telemetrie im Manifest, gezielt ausgelegt auf die konstanten Ressourcen des `PythonLXC`-Containers (`8 vCPUs`, `16 GB RAM`).
- **Abhängigkeiten stabil halten:** `lifelines` (als exakte Survival-Referenz) und `scikit-survival` bleiben erhalten; ein Umstieg auf `pandas 3` wird bewusst zurückgestellt, während `pip install -e ".[dev]"` + `pytest` ohne `[dl]`-Extra voll lauffähig gemacht wurde.

---

## 1. Wichtigste technische & methodische Änderungen (`AP 9` & `AP 10`)

1. **Kryptografische Branch-Cache- & Kohorten-Validierung (`export.py`, `sensitivity_grid.py`):**
   - `generation_metadata.json` (Schema `1.1`) und `branched_landmark_t{t0}.meta.json` koppeln `cohort_sha256`, `config_sha256` (inkl. Stammdatentabellen), `population_seed` und explizite Welt-Identität (`universe_B_t2` mit `block_support_after_fachsem == 2`).
2. **SplitMix64 Keyed Common Random Numbers & `N1`-Volumenkorrektur (`engine.py`):**
   - Jede stochastische Entscheidung (Support-Annahme, Zeitausnahme, Modulabwurf, sozialer Drift, Semester-Dropout) nutzt deterministische 64-Bit-SplitMix64-Ziehungen pro `(student, fachsemester, slot_key)`.
   - `p_erst_bonus` greift bei `fachlich` nur noch bei geplantem Zielmodul (`is_fach_elig`), wodurch `Welt I` ohne künstliche Verzerrung das realisierte Fach-Volumen von `Welt A` trifft.
3. **Zero-Leakage Feature-Builder & Kausal-/IV-Härtung (`feature_builder.py`, `torch_dml.py`, `torch_msm.py`, `iv_encouragement.py`):**
   - Deterministische `pruefung_id`-Sortierung in allen drei Aggregations-Backends (`duckdb`, `pandas`, `numpy`); strikt prä-semesterliche Lags in Semester- und Prüfungs-Panels; getrennter innerer Early-Stopping-Split im neuronalen DML; semesterweise `[1%, 99%]`-Gewichtstrunkierung mit ESS-Diagnostik im MSM; zwei neue IV-Stresstests (`weak_instrument`, `violated_exclusion_direct_effect`) und Clopper-Pearson-Konfidenzintervalle.
4. **Zweistufige CI & Zerstörungsfreie `*_v51`-Über-Nacht-Skripte (`.github/workflows/ci.yml`, `scripts/`):**
   - Getrennte GitHub-Actions-Jobs für `core-contracts` (`pip install -e ".[dev]"`, ohne PyTorch/TensorFlow) und `dl-contracts` (`pip install -e ".[dl,dev]"`).
   - Turnkey-Skripte `scripts/run_lxc_v51_overnight.sh` (für `PythonLXC`) und `scripts/run_local_v51_overnight.ps1` (für Windows).

---

## Verwandte Dokumente

| Dokument | Themenbereich | Bezug zu diesem Protokoll |
| :--- | :--- | :--- |
| [Projektübersicht (`README.md`)](../../README.md) | Einstieg & Reproduktion | Gestraffte Darstellung, Budget-Crossover-SVG & korrigierte 4-Stufen-Befehle |
| [Master-Synopse V5](../../docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Referenz-Benchmark | Vollständige 10-Welten-, ADEMP-, Policy- und Ablations-Tabellen |
| [Limitationen & Future Work](../../LIMITATIONEN_FUTURE_WORK.md) | Methodische Grenzen | Rolle der Ground Truth, `Welt I_vol`, Sem.-16-Zensierung & `Realism-Mode` |
| [Übersicht Selektionsbias-Kontrolle](../04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) | Kausale Diagnose | 7-Stufen-Konditionierungsleiter auf `S00` und `S01` |
| [Vorangehendes Protokoll (`AP 0 – AP 8`)](2026_12_07_V52_Master_Audit_Multiseed_Grid_and_Review_Hardening.md) | Entwicklungsverlauf | Aufbau der V5.0/V5.2-Pipeline und erste Review-Runden |
