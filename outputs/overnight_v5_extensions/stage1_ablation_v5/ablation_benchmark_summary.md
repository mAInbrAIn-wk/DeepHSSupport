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
| **R0** | `keras` | `diffusion` | `post_ln` | `sigmoid` | `adam_fix` | **0.6575** | 0.7971 | 0.9409 | 0.7740 | 0.0666 | 474.6 |
| **R1** | `keras` | `gather` | `post_ln` | `sigmoid` | `adam_fix` | **0.6568** | 0.7980 | 0.9414 | 0.7758 | 0.0664 | 492.9 |
| **R2** | `keras` | `gather` | `pre_ln` | `sigmoid` | `adam_fix` | **0.6573** | 0.7974 | 0.9402 | 0.7687 | 0.0700 | 498.5 |
| **R3** | `keras` | `gather` | `pre_ln` | `logits` | `adam_fix` | **0.6540** | 0.8012 | 0.9402 | 0.7691 | 0.0692 | 478.3 |
| **R4** | `keras` | `gather` | `pre_ln` | `logits` | `adamw_cosine` | **0.6603** | 0.7939 | 0.9401 | 0.7696 | 0.0682 | 509.9 |
| **R5** | `pytorch` | `gather` | `pre_ln` | `logits` | `adamw_cosine` | **0.6224** | 0.8370 | 0.9415 | 0.7729 | 0.0666 | 604.9 |
| **R6** | `pytorch` | `diffusion` | `pre_ln` | `logits` | `adamw_cosine` | **0.6142** | 0.8461 | 0.9412 | 0.7717 | 0.0667 | 604.4 |
| **R7** | `pytorch` | `gather` | `post_ln` | `logits` | `adamw_cosine` | **0.6953** | 0.7519 | 0.9424 | 0.7776 | 0.0659 | 643.5 |
| **R8** | `pytorch` | `gather` | `pre_ln` | `logits` | `adam_fix` | **0.6165** | 0.8436 | 0.9412 | 0.7722 | 0.0683 | 607.4 |
| **R9** | `keras` | `gather` | `post_ln` | `logits` | `adamw_cosine` | **0.6767** | 0.7745 | 0.9407 | 0.7730 | 0.0668 | 461.8 |
| **R10** | `keras` | `gather` | `post_ln` | `logits` | `adam_fix` | **0.6681** | 0.7847 | 0.9416 | 0.7757 | 0.0664 | 460.7 |
| **R11** | `pytorch` | `gather` | `post_ln` | `logits` | `adam_fix` | **0.6639** | 0.7897 | 0.9419 | 0.7761 | 0.0677 | 642.1 |

---

## 2. Quantitative Hypothesen-Prüfung

### Hypothese 1 (State Gathering vs. Padding Diffusion):
- **Keras Gewinn (R1 - R0):** $\Delta R^2 = -0.0008$
- **PyTorch Verlust durch Downgrade (R5 - R6):** $\Delta R^2 = +0.0082$
- **Befund:** Falsifiziert (Schwellenwert $\Delta R^2 \ge 0.05$).

### Hypothese 2 (Pre-LayerNorm vs. Post-LayerNorm):
- **Keras Pre-LN Effekt (R2 - R1):** $\Delta R^2 = +0.0005$
- **PyTorch Pre-LN Effekt (R5 - R7):** $\Delta R^2 = -0.0729$
- **Befund:** Bestätigt.

### Hypothese 3 (Logits Loss Numerik):
- **Brier Score Reduktion (R2 -> R3):** +1.19 %
- **Befund:** Falsifiziert.

### Hypothese 4 (AdamW + Cosine Decay vs. Standard Adam):
- **Keras Optimierer-Effekt (R4 - R3):** $\Delta R^2 = +0.0063$
- **PyTorch Optimierer-Effekt (R5 - R8):** $\Delta R^2 = +0.0060$

---

## 3. Verwandte Dokumente

| Dokument | Pfad / Referenz | Kerninhalt |
| :--- | :--- | :--- |
| **Ablations-Masterplan** | [`../01_master_plans/ablationsplan_keras_vs_pytorch_architekturhypothesen.md`](../01_master_plans/ablationsplan_keras_vs_pytorch_architekturhypothesen.md) | Theoretische Herleitung & Hypothesen |
| **LXC Benchmark Evaluation V4.2** | [`../03_evaluations_and_benchmarks/pytorch_lxc_benchmark_evaluation_v42.md`](../03_evaluations_and_benchmarks/pytorch_lxc_benchmark_evaluation_v42.md) | Ausgangsbefund des Keras-vs-PyTorch-Vergleichs |
