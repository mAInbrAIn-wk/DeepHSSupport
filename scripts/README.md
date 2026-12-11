# Ausführungs- und Verifikationsskripte (`scripts/`)

Dieses Verzeichnis bündelt die aktiven reproduzierbaren Batch- und Overnight-Runner auf **`DGP V5.1` (`DeepSupport V5.7.0`)**:

| Skript | Zweck & Ziel-Artefakte |
| :--- | :--- |
| `run_v57_learning_curve_audit.py` | Zerstörungsfreies Learning-Curve- & Rezept-Audit (`AP 13`) auf `DGP V5.1` (`outputs/learning_curves_v51/`, `docs/assets/learning_curves_gallery_v51.svg`; `--gallery_only` rendert die 6-Panel-Galerie direkt aus dem gespeicherten JSON neu). |
| `run_v57_local_overnight_1_2_3.py` | Zerstörungsfreie lokale Über-Nacht-Suite (`1 -> 2 -> 3`): Staging-Trainingslauf aller 43 Einzelmodelle auf `DGP V5.1`, `SplitMix64`-vs.-`CRC32` Äquivalenz-MC (`R = 30`), `S00_placebo_null` Neural-DML-Test (`R = 10`) und `R = 50` Policy-Budgetkurve. |
| `run_local_v51_mc_suite.py` | Lokale Monte-Carlo- und Sensitivitätsgitter-Suite auf `DGP V5.1` (`S01–S16 × 10 Welten`, `R = 50` ADEMP, `Encouragement-IV`, Stage 2/3). |
| `run_v56_ap11_benchmarks_and_verify.py` | Konsolidierter `DGP V5.1`-Benchmark- & Verifikations-Runner (Ex-ante-Obergrenzen, Stundenbilanz, `Welt I_vol`, `R = 100` IV mit `world_direct_only`, `AP 11.8` Mechanismus-Experiment). |
| `run_lxc_v51_overnight.sh` | Reproduzierbare `PythonLXC`-Linux-Overnight-Suite für die `R0–R13`-Strict-Twin-Ablation und die 5 Kontrastszenarien (`S07, S08, S11, S02, S03`) auf `DGP V5.1`. |
| `run_local_v51_overnight.ps1` | Windows-PowerShell-Starter für lokale `DGP V5.1`-Langläufe in der dedizierten virtuellen Umgebung. |
| `run_v55_ap10_verify.py` | Verifikationsskript für die `DGP V5.1`-Synchronisations-, Leckage- und Strict-Twin-Verträge (`AP 10`). |

## Archivierte Zwischen-Runner (`scripts/archive/`)

Historische Konsolidierungsskripte der älteren `DGP V5.0`-Etappen (`V5.0`–`V5.4`, u. a. `run_final_v52_completion.py`, `run_v53_review2_fixes.py`, `run_v54_ap9_review3.py`, `run_local_overnight_1_2_3.ps1`, `run_lxc_contrast_scenarios.sh`, `run_lxc_multiseed_overnight.sh`) liegen zur Nachvollziehbarkeit der Projektgeschichte gebündelt unter `scripts/archive/`.
