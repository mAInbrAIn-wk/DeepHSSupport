---
created: 2026-12-10
last_updated: 2026-12-10
status: abgeschlossen
tags: [ablation-study, keras-vs-pytorch, architecture-hypotheses, state-decay, pre-ln, logits-loss, adamw]
---

# Synopse: Faktorielle $2^4$-Ablationsstudie (Keras vs. PyTorch)

## 1. Übersicht & Versuchsmatrix

| Run-ID | Framework | State Agg | Normalisierung | Loss | Optimizer | Noten $R^2$ | Noten RMSE | Bestehen ROC-AUC | Nichtbest. PR-AUC ($y=0$) | Brier Score | Zeit (s) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **R0** | `keras` | `diffusion` | `post_ln` | `sigmoid` | `adam_fix` | **0.6720** | 0.7751 | 0.9426 | 0.7819 | 0.0656 | 1215.4 |
| **R1** | `keras` | `gather` | `post_ln` | `sigmoid` | `adam_fix` | **0.6656** | 0.7827 | 0.9425 | 0.7816 | 0.0654 | 1244.3 |
| **R2** | `keras` | `gather` | `pre_ln` | `sigmoid` | `adam_fix` | **0.6543** | 0.7958 | 0.9416 | 0.7787 | 0.0667 | 1245.4 |
| **R3** | `keras` | `gather` | `pre_ln` | `logits` | `adam_fix` | **0.6692** | 0.7784 | 0.9423 | 0.7809 | 0.0664 | 1247.4 |
| **R4** | `keras` | `gather` | `pre_ln` | `logits` | `adamw_cosine` | **0.6581** | 0.7914 | 0.9415 | 0.7777 | 0.0659 | 1241.8 |
| **R5** | `pytorch` | `gather` | `pre_ln` | `logits` | `adamw_cosine` | **0.6171** | 0.8375 | 0.9430 | 0.7838 | 0.0650 | 869.6 |
| **R6** | `pytorch` | `diffusion` | `pre_ln` | `logits` | `adamw_cosine` | **0.6049** | 0.8508 | 0.9427 | 0.7829 | 0.0651 | 857.1 |
| **R7** | `pytorch` | `gather` | `post_ln` | `logits` | `adamw_cosine` | **0.6979** | 0.7439 | 0.9436 | 0.7857 | 0.0647 | 979.6 |
| **R8** | `pytorch` | `gather` | `pre_ln` | `logits` | `adam_fix` | **0.6549** | 0.7950 | 0.9426 | 0.7833 | 0.0652 | 865.3 |
| **R9** | `keras` | `gather` | `post_ln` | `logits` | `adamw_cosine` | **0.6802** | 0.7654 | 0.9425 | 0.7814 | 0.0658 | 1248.1 |
| **R10** | `keras` | `gather` | `post_ln` | `logits` | `adam_fix` | **0.6434** | 0.8083 | 0.9425 | 0.7819 | 0.0656 | 1241.2 |
| **R11** | `pytorch` | `gather` | `post_ln` | `logits` | `adam_fix` | **0.6946** | 0.7480 | 0.9432 | 0.7842 | 0.0651 | 920.1 |
| **R12** | `keras` | `gather` | `post_ln` | `logits` | `adam_fix` | **0.6268** | 0.8268 | 0.9434 | 0.7840 | 0.0651 | 1202.4 |
| **R13** | `pytorch` | `gather` | `post_ln` | `logits` | `adam_fix` | **0.6580** | 0.7915 | 0.9436 | 0.7853 | 0.0651 | 938.0 |

---

## 2. Quantitative Hypothesen-Prüfung

### Hypothese 1 (State Gathering vs. Padding Diffusion):
- **Keras Gewinn (R1 - R0):** $\Delta R^2 = -0.0065$
- **PyTorch Verlust durch Downgrade (R5 - R6):** $\Delta R^2 = +0.0122$
- **Befund:** Falsifiziert (Schwellenwert $\Delta R^2 \ge 0.05$).

### Hypothese 2 (Pre-LayerNorm vs. Post-LayerNorm):
- **Keras Pre-LN Effekt (R2 - R1):** $\Delta R^2 = -0.0113$
- **PyTorch Pre-LN Effekt (R5 - R7):** $\Delta R^2 = -0.0808$
- **Befund:** Bestätigt.

### Hypothese 3 (Logits Loss Numerik):
- **Brier Score Reduktion (R2 -> R3):** +0.44 %
- **Befund:** Falsifiziert.

### Hypothese 4 (AdamW + Cosine Decay vs. Standard Adam):
- **Keras Optimierer-Effekt (R4 - R3):** $\Delta R^2 = -0.0111$
- **PyTorch Optimierer-Effekt (R5 - R8):** $\Delta R^2 = -0.0379$

---

## 3. Verwandte Dokumente

| Dokument | Pfad / Referenz | Kerninhalt |
| :--- | :--- | :--- |
| **Ablations-Masterplan** | [`../01_master_plans/ablationsplan_keras_vs_pytorch_architekturhypothesen.md`](../01_master_plans/ablationsplan_keras_vs_pytorch_architekturhypothesen.md) | Theoretische Herleitung & Hypothesen |
| **LXC Benchmark Evaluation V4.2** | [`../03_evaluations_and_benchmarks/pytorch_lxc_benchmark_evaluation_v42.md`](../03_evaluations_and_benchmarks/pytorch_lxc_benchmark_evaluation_v42.md) | Ausgangsbefund des Keras-vs-PyTorch-Vergleichs |
