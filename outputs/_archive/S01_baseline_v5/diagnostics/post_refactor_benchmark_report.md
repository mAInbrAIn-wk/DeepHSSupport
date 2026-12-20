# Post-Refactor Master Benchmark Report (V4.2.5)

**Aktualisiert am:** 2026-12-06 14:47:36  
**Kumulierte Laufzeit:** 931.12 Minuten

| Schritt | Status | Dauer (s) | RAM Start (MB) | RAM Ende (MB) | RAM Delta (MB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| F1.1a: Landmark Baseline Classifiers (Binary | standard) | PASSED | 211.52 | 289.6 | 449.0 | +159.4 |
| F1.1b: Landmark Baseline Classifiers (4-Class Multiclass | standard) | PASSED | 232.79 | 449.0 | 496.4 | +47.4 |
| F1.2a: Landmark Baseline Classifiers (Binary | gradeblind) | PASSED | 224.27 | 496.4 | 552.0 | +55.6 |
| F1.2b: Landmark Baseline Classifiers (4-Class Multiclass | gradeblind) | PASSED | 251.02 | 552.0 | 666.6 | +114.6 |
| F1.3: Landmark Baseline Regressors (Hurdle Stage 2 | standard) | PASSED | 100.92 | 666.6 | 725.9 | +59.4 |
| F1.4: Landmark Baseline Regressors (Hurdle Stage 2 | gradeblind) | PASSED | 103.17 | 725.9 | 707.2 | -18.7 |
| F1.5: Deep Survival Landmark (Binary MLP & Breslow DeepSurv tau=16 | standard) | PASSED | 191.77 | 707.2 | 855.4 | +148.3 |
| F2.0: Longitudinal Semester-Panel GBDT & XGBoost Baselines [standard] | PASSED | 14.13 | 855.4 | 870.0 | +14.6 |
| F2.1: Extended Cox Counting-Process [standard] | PASSED | 13.72 | 870.0 | 1071.1 | +201.1 |
| F2.0: Longitudinal Semester-Panel GBDT & XGBoost Baselines [oracle] | PASSED | 16.15 | 879.3 | 892.2 | +12.9 |
| F2.1: Extended Cox Counting-Process [oracle] | PASSED | 14.93 | 892.2 | 1109.8 | +217.6 |
| F2.0: Longitudinal Semester-Panel GBDT & XGBoost Baselines [gradeblind] | PASSED | 14.48 | 897.2 | 840.8 | -56.4 |
| F2.1: Extended Cox Counting-Process [gradeblind] | PASSED | 13.14 | 840.8 | 1091.4 | +250.6 |
| F2.2: Keras Extended DeepSurv & Logistic Hazard [standard] | PASSED | 724.73 | 903.1 | 877.4 | -25.7 |
| F2.2: Keras Extended DeepSurv & Logistic Hazard [oracle] | PASSED | 569.93 | 877.4 | 909.2 | +31.8 |
| F2.3: Keras Dynamic DeepHit 3-State Softmax Competing Risks [standard] | PASSED | 218.01 | 909.2 | 950.2 | +41.0 |
| F2.4: PyTorch Panel Survival Suite (LH, DeepHit, CoxPH, CoxTime, DeepHit-CR) [standard] | PASSED | 617.32 | 950.2 | 1213.6 | +263.3 |
| F2.4: PyTorch Panel Survival Suite (LH, DeepHit, CoxPH, CoxTime, DeepHit-CR) [oracle] | PASSED | 601.32 | 1213.7 | 1251.5 | +37.8 |
| F3.0: Longitudinal Exam-Panel GBDT & XGBoost Baselines [standard] | PASSED | 27.01 | 1251.5 | 1250.0 | -1.5 |
| F3.0: Longitudinal Exam-Panel GBDT & XGBoost Baselines [gradeblind] | PASSED | 27.06 | 1250.0 | 1263.8 | +13.8 |
| F3.1: Keras Semester Survival GRU [standard] | PASSED | 144.19 | 1263.8 | 1321.2 | +57.4 |
| F3.1: Keras Semester Survival GRU [oracle] | PASSED | 143.75 | 1321.2 | 1416.2 | +95.1 |
| F3.2: Keras Semester Causal Transformer Survival [standard] | PASSED | 117.77 | 1416.2 | 1475.2 | +59.0 |
| F3.3: Keras Exam Survival GRU [standard] | PASSED | 229.9 | 1475.2 | 1548.6 | +73.4 |
| F3.4: Keras Exam Causal Transformer Survival [standard] | PASSED | 559.54 | 1548.6 | 1839.9 | +291.3 |
| F3.5: Keras Modern Deep Transformer Suite (Sem-Reg, Exam-Reg, Exam-Surv | gradeblind) | PASSED | 1083.64 | 1839.9 | 2122.0 | +282.1 |
| F3.6: PyTorch Sequence Survival & Transformer Suite (Sem-GRU, Sem-Trans, Exam-GRU, Dyn-DeepHit, Exam-Reg, Exam-Surv) | PASSED | 1077.24 | 2122.0 | 2198.9 | +76.8 |
| F4.0: Next-Exam Tabular History GBDT & XGBoost Baselines (1/K_i weighted | standard) | PASSED | 3735.93 | 574.6 | 833.8 | +259.1 |
| F3.7: PyTorch Dynamic DeepHit (Causal Step-Hazard Fix | standard) | PASSED | 97.63 | 2198.9 | 2189.9 | -9.0 |
| F4.1: Keras Autoregressive Next-Exam Dual-Head GRU (1/K_i weighted | standard) | PASSED | 5048.45 | 2186.3 | 2285.3 | +99.1 |
| F4.2: Evaluation Autoregressive Next-Exam Fail PR-AUC | PASSED | 62.69 | 2285.3 | 2456.0 | +170.7 |
| F4.3: Keras Autoregressive Next-Exam Deep Transformer (Sin/Cos PE, 1/K_i weighted | standard) | PASSED | 8011.25 | 2456.0 | 2478.7 | +22.7 |
| F4.4: PyTorch Autoregressive Next-Exam Dual-Head GRU (1/K_i weighted | standard) | PASSED | 4686.05 | 2562.6 | 2755.5 | +192.9 |
| F4.5: PyTorch Autoregressive Next-Exam Dual-Head Transformer (1/K_i weighted | standard) | PASSED | 6134.94 | 2725.0 | 2839.9 | +114.9 |
| F4.6: 2^4 Factorial Architecture Ablation R0-R8 (Keras 3 vs. PyTorch 2.x) | PASSED | 13869.22 | 2831.9 | 3553.2 | +721.3 |
| F6.1: Keras Orthogonal DML Survival (5-Fold GroupKFold + Multivariate Robinson) [standard] | PASSED | 69.82 | 3553.2 | 3577.9 | +24.8 |
| F6.3: PyTorch Causal Suite (DML, MSM cloglog/logit, G-Computation) [standard] | PASSED | 1298.68 | 3429.7 | 2548.1 | -881.6 |
| F6.1: Keras Orthogonal DML Survival (5-Fold GroupKFold + Multivariate Robinson) [oracle] | PASSED | 65.76 | 2548.1 | 2554.5 | +6.4 |
| F6.3: PyTorch Causal Suite (DML, MSM cloglog/logit, G-Computation) [oracle] | PASSED | 1333.44 | 3095.4 | 3078.1 | -17.3 |
| F6.4: Unified Ground-Truth Benchmark & KI-Policy-Targeting Uplift Showcase | PASSED | 320.17 | 3078.1 | 3136.4 | +58.2 |
| F5.1: Landmark Representation Learning (5-Fold OOF S1-S2 Transformer -> 3-Way Tabular vs. Embedding vs. Hybrid) | PASSED | 1784.53 | 572.3 | 1092.3 | +520.0 |
| F6.2: Keras Deep Transformer-DML (64-D Causal Embedding + 5-Fold GroupKFold) [standard] | PASSED | 831.47 | 573.9 | 1362.5 | +788.6 |
| F6.2: Keras Deep Transformer-DML (64-D Causal Embedding + 5-Fold GroupKFold) [oracle] | PASSED | 973.77 | 1362.7 | 1712.8 | +350.1 |
