# Ausführungs- und Verifikationsskripte (`scripts/`)

Dieses Verzeichnis bündelt die aktiven reproduzierbaren Batch- und Overnight-Runner auf **`DGP V5.1` (`DeepSupport v5.12.0`)**:

| Skript | Zweck & Ziel-Artefakte |
| :--- | :--- |
| `run_v512_ap18_audits.py` | Konsolidierter `AP 18`-Audit- und Multi-Seed-Runner (`v5.12.0`): `R = 50` Ressourcen-Nachaggregation (`policy_R50_summary.json`), exakte `K`-Konvergenzstudie (`K ∈ {12, 20, 50, 100}` + geglätteter Ex-ante-GBDT, `outputs/S01_baseline_v51/metrics/exante_k_convergence_audit.json`) sowie Multi-Seed-Studie prospektiver Stundenbudgets (`R = 20` Seeds à `N = 20.000`, `outputs/hour_budget_multiseed_v51/`). |
| `python -m deepsupport.evaluation.student_time_scarcity_benchmark` | Studierendenzeit als knappe Ressource (`AP 17`): Kontrafaktische Modulabwurf- & Schadens-Anatomie (`5` Welten, `N = 50.000`), 3-Stufen-Ex-ante-Vorhersagbarkeit (`realistic`/DSGVO ohne Erwerbsstunden vs. `standard` vs. `oracle`, `K = 20` Replikate) und `R = 20` Multi-Seed-Evaluation proaktiver Empfehlungs-Policies bei offenem Zugang (`outputs/student_time_scarcity_v51/`, `docs/assets/student_time_recommender_tradeoff_v51.svg`). |
| `run_v510_lxc_decision_map.py` | 2D-Entscheidungskarte (`AP 16.9`): `16` Zellen (`4` Prüfungsrausch-Stufen `×{0,5; 1,0; 1,5; 2,0}` × `4` Kanal-Mix-Stufen `R0 -> R6`) à `R = 10` Seeds (`outputs/decision_map_2var_vs_uplift_v51/`, `docs/assets/decision_map_2var_vs_uplift_v51.svg`). |
| `run_lxc_v510_overnight.sh` | Linux-Shell-Starter für die `PythonLXC`-V5.10-Overnight-Suite (`AP 16.9`): AP-14/15/16/Golden-Tests, `16 × 10`-Entscheidungskarte (`--require_clean_code`) und abschließendes Berichts-Rendering samt strengen Audits. |
| `run_v59_fair_xgb_vs_gru_benchmark.py` | Fairer, leckagefreier 36-Config-Val-Tuning-Benchmark (`AP 15.6`) für `Exam-Panel XGBoost` vs. kalibriertes `PyTorch Exam-GRU` (`--mode s01_50k` lokal & `--mode multiseed_r20` über `Seeds 20000..20019` für `PythonLXC`, `outputs/fair_xgb_vs_gru_v51/`). |
| `run_v59_exante_vs_expost_case.py` | Extrahiert aus `S01_baseline` (`K = 20` Post-Sem.-2-Replikate) zwei reale Einzelpersonen-Fallbeispiele (`STUD002180` & `STUD049921`) sowie Kohorten-Zufallsanteile zur Erklärung der Ex-ante-vs.-Ex-post-Lücke (`AP 14.8`, `outputs/S01_baseline_v51/metrics/exante_vs_expost_case_example.json`). |
| `run_lxc_v59_overnight.sh` | Linux-Shell-Starter für die `PythonLXC`-V5.9-Overnight-Suite (`AP 15`): AP-15-Tests, `--merge_existing`-Nachlauf der 3 korrigierten Stresstest-Regime (`R1`, `R2`, `R4`) und `R = 20` Fair-XGBoost-Tuning-Benchmark (`--require_clean_code`). |
| `run_v58_local_stage2_exam_gru_rerun.py` | Zerstörungsfreier lokaler `R = 20`-Multi-Seed-Nachlauf (`AP 14.9`) für `Exam-Panel XGBoost` vs. `PyTorch Exam-GRU` mit dem kalibrierten `AP 13`-Standardrezept auf exakt den 20 Stage-2-Seeds (`20000..20019`, `outputs/overnight_v51_extensions/stage2_multiseed_dl_v57/`). |
| `run_v58_lxc_rule_stresstest_and_clean_verify.py` | Zerstörungsfreie `PythonLXC`-Suite (`AP 14.10` & `AP 14.12`): Clean-Code-Verifikation (`--require_clean_code`, `S01 N=50k` + `IV R=100` inkl. Anderson-Rubin-KI) und vorregistrierter 7-Regime-Stresstest der 2-Variablen-Regel (`outputs/stress_test_2var_rule_v51/`). |
| `run_lxc_v58_overnight.sh` | Linux-Shell-Starter für die `PythonLXC`-V5.8-Overnight-Suite (`AP 14.10` & `AP 14.12`) inkl. vorgeschalteter Vertragstests. |
| `run_v57_learning_curve_audit.py` | Zerstörungsfreies Learning-Curve- & Rezept-Audit (`AP 13`) auf `DGP V5.1` (`outputs/learning_curves_v51/`, `docs/assets/learning_curves_gallery_v51.svg`; `--gallery_only` rendert die 6-Panel-Galerie direkt aus dem gespeicherten JSON neu). |
| `run_v57_local_overnight_1_2_3.py` | Zerstörungsfreie lokale Über-Nacht-Suite (`1 -> 2 -> 3`): Staging-Trainingslauf aller 43 Einzelmodelle auf `DGP V5.1`, `SplitMix64`-vs.-`CRC32` Äquivalenz-MC (`R = 30`), `S00_placebo_null` Neural-DML-Test (`R = 10`) und `R = 50` Policy-Budgetkurve. |
| `run_local_v51_mc_suite.py` | Lokale Monte-Carlo- und Sensitivitätsgitter-Suite auf `DGP V5.1` (`S01–S16 × 10 Welten`, `R = 50` ADEMP, `Encouragement-IV`, Stage 2/3). |
| `run_v56_ap11_benchmarks_and_verify.py` | Konsolidierter `DGP V5.1`-Benchmark- & Verifikations-Runner (Ex-ante-Obergrenzen, Stundenbilanz, `Welt I_vol`, `R = 100` IV mit `world_direct_only`, `AP 11.8` Mechanismus-Experiment). |
| `run_lxc_v51_overnight.sh` | Reproduzierbare `PythonLXC`-Linux-Overnight-Suite für die `R0–R13`-Strict-Twin-Ablation und die 5 Kontrastszenarien (`S07, S08, S11, S02, S03`) auf `DGP V5.1`. |
| `run_local_v51_overnight.ps1` | Windows-PowerShell-Starter für lokale `DGP V5.1`-Langläufe in der dedizierten virtuellen Umgebung. |
| `run_v55_ap10_verify.py` | Verifikationsskript für die `DGP V5.1`-Synchronisations-, Leckage- und Strict-Twin-Verträge (`AP 10`). |

## Archivierte Zwischen-Runner (`scripts/archive/`)

Historische Konsolidierungsskripte der älteren `DGP V5.0`-Etappen (`V5.0`–`V5.4`, u. a. `run_final_v52_completion.py`, `run_v53_review2_fixes.py`, `run_v54_ap9_review3.py`, `run_local_overnight_1_2_3.ps1`, `run_lxc_contrast_scenarios.sh`, `run_lxc_multiseed_overnight.sh`) liegen zur Nachvollziehbarkeit der Projektgeschichte gebündelt unter `scripts/archive/`.
