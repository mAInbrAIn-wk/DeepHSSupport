---
created: 2026-12-06
last_updated: 2026-12-06
status: abgeschlossen
tags: [ablation-study, keras-vs-pytorch, architecture-hypotheses, state-decay, pre-ln, logits-loss, adamw]
---

# Synopse: Faktorielle $2^4$-Ablationsstudie (Keras vs. PyTorch)

## 1. Übersicht & Versuchsmatrix

| Run-ID | Framework | State Agg | Normalisierung | Loss | Optimizer | Noten $R^2$ | Noten RMSE | Bestehen ROC-AUC | Nichtbest. PR-AUC ($y=0$) | Brier Score | Zeit (s) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **R0** | `keras` | `diffusion` | `post_ln` | `sigmoid` | `adam_fix` | **0.6813** | 0.7689 | 0.9404 | 0.7722 | 0.0669 | 1255.2 |
| **R1** | `keras` | `gather` | `post_ln` | `sigmoid` | `adam_fix` | **0.6911** | 0.7571 | 0.9409 | 0.7728 | 0.0667 | 1235.3 |
| **R2** | `keras` | `gather` | `pre_ln` | `sigmoid` | `adam_fix` | **0.6650** | 0.7884 | 0.9398 | 0.7696 | 0.0687 | 1202.6 |
| **R3** | `keras` | `gather` | `pre_ln` | `logits` | `adam_fix` | **0.6396** | 0.8178 | 0.9397 | 0.7688 | 0.0685 | 1269.5 |
| **R4** | `keras` | `gather` | `pre_ln` | `logits` | `adamw_cosine` | **0.6399** | 0.8174 | 0.9392 | 0.7664 | 0.0679 | 1336.0 |
| **R5** | `pytorch` | `gather` | `pre_ln` | `logits` | `adamw_cosine` | **0.6293** | 0.8294 | 0.9408 | 0.7705 | 0.0670 | 651.0 |
| **R6** | `pytorch` | `diffusion` | `pre_ln` | `logits` | `adamw_cosine` | **0.6045** | 0.8566 | 0.9406 | 0.7698 | 0.0671 | 652.9 |
| **R7** | `pytorch` | `gather` | `post_ln` | `logits` | `adamw_cosine` | **0.6995** | 0.7468 | 0.9420 | 0.7759 | 0.0662 | 761.2 |
| **R8** | `pytorch` | `gather` | `pre_ln` | `logits` | `adam_fix` | **0.5898** | 0.8724 | 0.9409 | 0.7711 | 0.0673 | 775.4 |

---

## 2. Quantitative Hypothesen-Prüfung

### Hypothese 1 (State Gathering vs. Padding Diffusion):
- **Keras Gewinn (R1 - R0):** $\Delta R^2 = +0.0098$
- **PyTorch Verlust durch Downgrade (R5 - R6):** $\Delta R^2 = +0.0248$
- **Befund:** Falsifiziert (Schwellenwert $\Delta R^2 \ge 0.05$).

### Hypothese 2 (Pre-LayerNorm vs. Post-LayerNorm):
- **Keras Pre-LN Effekt (R2 - R1):** $\Delta R^2 = -0.0261$
- **PyTorch Pre-LN Effekt (R5 - R7):** $\Delta R^2 = -0.0702$
- **Befund:** Bestätigt.

### Hypothese 3 (Logits Loss Numerik):
- **Brier Score Reduktion (R2 -> R3):** +0.25 %
- **Befund:** Falsifiziert.

### Hypothese 4 (AdamW + Cosine Decay vs. Standard Adam):
- **Keras Optimierer-Effekt (R4 - R3):** $\Delta R^2 = +0.0003$
- **PyTorch Optimierer-Effekt (R5 - R8):** $\Delta R^2 = +0.0395$

---

## 3. Verwandte Dokumente

| Dokument | Pfad / Referenz | Kerninhalt |
| :--- | :--- | :--- |
| **Ablations-Masterplan** | [`../01_master_plans/ablationsplan_keras_vs_pytorch_architekturhypothesen.md`](../01_master_plans/ablationsplan_keras_vs_pytorch_architekturhypothesen.md) | Theoretische Herleitung & Hypothesen |
| **LXC Benchmark Evaluation V4.2** | [`../03_evaluations_and_benchmarks/pytorch_lxc_benchmark_evaluation_v42.md`](../03_evaluations_and_benchmarks/pytorch_lxc_benchmark_evaluation_v42.md) | Ausgangsbefund des Keras-vs-PyTorch-Vergleichs |
