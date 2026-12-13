r"""
Double / Debiased Machine Learning (DML) Survival & R-Learner Module
====================================================================
Implementiert Chernozhukovs Cross-Fitted DML-Residualisierung (Chernozhukov et al., 2018)
sowie einen Neyman-orthogonalen neuronalen R-Learner-Loss (Nie & Wager, 2021) zur
Reduktion *beobachtbaren* zeitvariierenden Confoundings in diskreten Survival-Panels.

Methodische Abgrenzung (`AP 12.2`):
- Stufe 1: Nichtlineares 5-Fold `GroupKFold`-Cross-Fitting (`HistGradientBoostingRegressor`
  auf Studierenden-Clustern) für $E[Y_t \mid W_t]$ und $E[A_{t,k} \mid W_t]$ erzeugt
  Out-of-Fold-Residuen $\tilde{Y}_t$ und $\tilde{A}_{t,k}$.
- Stufe 2a (Primär, Neyman-orthogonal):
  1. Multivariater Robinson-Partialling-Out-Schätzer mit Liang-Zeger-Cluster-Sandwich-SE.
  2. Neuronaler R-Learner $\tau_\theta(W_t)$ mit orthogonalem Residual-Quadratverlust
     $\frac{1}{n}\sum (\tilde{Y}_t - \tau_\theta(W_t)^\top \tilde{A}_t)^2$.
- Stufe 2b (Sekundär / Diagnostisch, NICHT Neyman-orthogonal):
  Nachgelagertes Plug-in-Hazard-Netzwerk auf $[W_t, \tilde{A}_t] \to Y_t$ (BCE) zur
  faktischen Kalibrierungs- und Plug-in-Kontrastdiagnose.
- Identifikationsgrenze: Die Bereinigung greift nur für im jeweiligen Modus (`standard`,
  `gradeblind`, `oracle`) beobachtbare Kovariaten $W_t$. Unbeobachtete exogene Zustandsdrift
  (z. B. latente soziale Integration im Basismodus `standard` für `psychosozial`) hinterlässt
  strukturgemäß Rest-Confounding.
"""

import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import sys
import argparse
from pathlib import Path
import pandas as pd
import numpy as np

from sklearn.model_selection import GroupKFold
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.metrics import roc_auc_score, brier_score_loss, average_precision_score

import tensorflow as tf
from tensorflow.keras.models import Sequential, Model
from tensorflow.keras.layers import Input, Dense, Dropout, BatchNormalization, LayerNormalization

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from deepsupport.evaluation.metrics_logger import save_metrics, save_keras_model, plot_learning_curve, plot_roc_curve, plot_pr_curve, CausalEvaluator
import deepsupport.data_engine.feature_builder as fb


def train_dml_orthogonal_survival(data_dir: Path = Path('src/output_dl'),
                                  temporal: str = 'prev',
                                  mode: str = 'standard',
                                  epochs: int = 50,
                                  batch_size: int = 2048,
                                  output_dir: Path = None):
    if output_dir is None:
        out_env = os.environ.get("OUTPUT_DIR")
        output_dir = Path(out_env) if out_env else Path(data_dir)
    else:
        output_dir = Path(output_dir)

    print("\n" + "=" * 74)
    print(f"   DOUBLE MACHINE LEARNING (DML) ORTHOGONALIZED SURVIVAL (temporal={temporal}, mode={mode})")
    print("=" * 74)

    panel_df, feature_cols, target_col, _ = fb.build_semester_panel_df(
        data_dir, mode=mode, temporal=temporal
    )

    treatment_candidates = ['fach_supp_count', 'uebf_supp_count', 'psych_supp_count']
    treatment_cols = [c for c in treatment_candidates if c in feature_cols]
    confounder_cols = [c for c in feature_cols if c not in treatment_cols]

    print(f"Panel: {len(panel_df)} Zeilen | Confounder: {len(confounder_cols)} | Treatments: {treatment_cols}")

    # Kanonischer 3-Way Student Group Split
    train_ids, val_ids, test_ids = fb.get_canonical_student_splits(data_dir, seed=42)

    train_panel = panel_df[panel_df['studierenden_id'].isin(train_ids)].copy().reset_index(drop=True)
    val_panel   = panel_df[panel_df['studierenden_id'].isin(val_ids)].copy().reset_index(drop=True)
    test_panel  = panel_df[panel_df['studierenden_id'].isin(test_ids)].copy().reset_index(drop=True)

    scaler = StandardScaler()
    imputer = SimpleImputer(strategy='median')

    W_train = scaler.fit_transform(imputer.fit_transform(train_panel[confounder_cols]))
    W_val   = scaler.transform(imputer.transform(val_panel[confounder_cols]))
    W_test  = scaler.transform(imputer.transform(test_panel[confounder_cols]))

    y_train = train_panel[target_col].values.astype(float)
    y_val   = val_panel[target_col].values.astype(float)
    y_test  = test_panel[target_col].values.astype(float)

    # -------------------------------------------------------------------------
    # STUFE 1: NICHTLINEARES 5-FOLD GROUPKFOLD CROSS-FITTING (HIST-GBDT)
    # -------------------------------------------------------------------------
    print("\n[Stufe 1] Nichtlineares 5-Fold GroupKFold Cross-Fitting (HistGBDT) für E[A_t | W_t] und E[Y_t | W_t] ...")
    n_folds = 5
    gkf = GroupKFold(n_splits=n_folds)
    studis_tr = train_panel['studierenden_id'].values

    n_treat = len(treatment_cols)
    A_tilde_train = np.zeros((len(train_panel), n_treat), dtype=np.float64)
    A_hat_val     = np.zeros((len(val_panel), n_treat), dtype=np.float64)
    A_hat_test    = np.zeros((len(test_panel), n_treat), dtype=np.float64)
    y_tilde_train = np.zeros(len(train_panel), dtype=np.float64)
    y_hat_val     = np.zeros(len(val_panel), dtype=np.float64)

    A_train_raw = train_panel[treatment_cols].values.astype(float)
    A_bin_tr = (A_train_raw > 0).astype(np.float64)
    A_bin_val = (val_panel[treatment_cols].values.astype(float) > 0).astype(np.float64)
    A_bin_test = (test_panel[treatment_cols].values.astype(float) > 0).astype(np.float64)
    A_bin_tilde = np.zeros_like(A_bin_tr)
    A_bin_hat_val = np.zeros_like(A_bin_val)
    A_bin_hat_test = np.zeros_like(A_bin_test)

    for fold_idx, (f_tr_idx, f_va_idx) in enumerate(gkf.split(train_panel, groups=studis_tr)):
        W_f_tr, W_f_va = W_train[f_tr_idx], W_train[f_va_idx]
        y_f_tr, y_f_va = y_train[f_tr_idx], y_train[f_va_idx]

        out_reg = HistGradientBoostingRegressor(
            max_iter=100, max_depth=5, min_samples_leaf=20, random_state=42 + fold_idx
        )
        out_reg.fit(W_f_tr, y_f_tr)
        y_tilde_train[f_va_idx] = y_f_va - out_reg.predict(W_f_va)
        y_hat_val += out_reg.predict(W_val) / n_folds

        for k, supp_col in enumerate(treatment_cols):
            A_f_tr = train_panel.loc[f_tr_idx, supp_col].values.astype(float)
            A_f_va = train_panel.loc[f_va_idx, supp_col].values.astype(float)

            reg_model = HistGradientBoostingRegressor(
                max_iter=100, max_depth=5, min_samples_leaf=20, random_state=142 + fold_idx * 10 + k
            )
            reg_model.fit(W_f_tr, A_f_tr)

            A_tilde_train[f_va_idx, k] = A_f_va - reg_model.predict(W_f_va)
            A_hat_val[:, k]  += reg_model.predict(W_val) / n_folds
            A_hat_test[:, k] += reg_model.predict(W_test) / n_folds

            reg_b = HistGradientBoostingRegressor(
                max_iter=100, max_depth=5, min_samples_leaf=20, random_state=242 + fold_idx * 10 + k
            )
            reg_b.fit(W_f_tr, A_bin_tr[f_tr_idx, k])
            A_bin_tilde[f_va_idx, k] = A_bin_tr[f_va_idx, k] - reg_b.predict(W_f_va)
            A_bin_hat_val[:, k] += reg_b.predict(W_val) / n_folds
            A_bin_hat_test[:, k] += reg_b.predict(W_test) / n_folds

    A_val_raw  = val_panel[treatment_cols].values.astype(float)
    A_test_raw = test_panel[treatment_cols].values.astype(float)
    A_tilde_val  = A_val_raw - A_hat_val
    A_tilde_test = A_test_raw - A_hat_test
    y_tilde_val = y_val - y_hat_val
    A_bin_tilde_val = A_bin_val - A_bin_hat_val

    # Multivariater Neyman-Orthogonaler Robinson-Schätzer mit Cluster-Sandwich-SE
    bread_inv = np.linalg.inv(A_tilde_train.T @ A_tilde_train + 1e-8 * np.eye(n_treat))
    theta_vec = bread_inv @ (A_tilde_train.T @ y_tilde_train)
    eps_vec = y_tilde_train - A_tilde_train @ theta_vec

    _, cluster_inv_tr = np.unique(studis_tr, return_inverse=True)
    n_clusters_tr = int(cluster_inv_tr.max()) + 1
    cluster_scores = np.zeros((n_clusters_tr, n_treat), dtype=np.float64)
    np.add.at(cluster_scores, cluster_inv_tr, A_tilde_train * eps_vec[:, None])
    meat = (n_clusters_tr / max(n_clusters_tr - 1, 1)) * (cluster_scores.T @ cluster_scores)
    se_theta_vec = np.sqrt(np.maximum(np.diag(bread_inv @ meat @ bread_inv), 1e-12))

    # Um beobachtbare W-Effekte bereinigte kontrafaktische Basis-Schritt-Risikorate mu_0 = E[Y - A^T theta]
    mu0_counterfactual = max(float(np.mean(y_train - A_train_raw @ theta_vec)), 1e-4)

    # Binäre Robinson-DML-Variante I(A_k > 0) für direkten Skalenvergleich mit MSM/G-Comp
    bread_bin_inv = np.linalg.inv(A_bin_tilde.T @ A_bin_tilde + 1e-8 * np.eye(n_treat))
    theta_bin_vec = bread_bin_inv @ (A_bin_tilde.T @ y_tilde_train)
    eps_bin_vec = y_tilde_train - A_bin_tilde @ theta_bin_vec
    cluster_scores_bin = np.zeros((n_clusters_tr, n_treat), dtype=np.float64)
    np.add.at(cluster_scores_bin, cluster_inv_tr, A_bin_tilde * eps_bin_vec[:, None])
    meat_bin = (n_clusters_tr / max(n_clusters_tr - 1, 1)) * (cluster_scores_bin.T @ cluster_scores_bin)
    se_theta_bin_vec = np.sqrt(np.maximum(np.diag(bread_bin_inv @ meat_bin @ bread_bin_inv), 1e-12))
    mu0_bin_cf = max(float(np.mean(y_train - A_bin_tr @ theta_bin_vec)), 1e-4)

    # -------------------------------------------------------------------------
    # STUFE 2a: NEYMAN-ORTHOGONALER NEURONALER R-LEARNER AUF (Y_tilde, A_bin_tilde)
    # -------------------------------------------------------------------------
    print("\n[Stufe 2a] Trainiere Neyman-orthogonalen neuronalen R-Learner tau(W_t) auf (Y_tilde, A_tilde) ...")
    tf.random.set_seed(42)
    w_inp = Input(shape=(W_train.shape[1],), name="w_confounders")
    a_res_inp = Input(shape=(n_treat,), name="a_bin_tilde")
    h_rl = Dense(32, activation='relu')(w_inp)
    h_rl = LayerNormalization()(h_rl)
    h_rl = Dropout(0.15)(h_rl)
    h_rl = Dense(16, activation='relu')(h_rl)
    tau_out = Dense(
        n_treat,
        activation='linear',
        kernel_regularizer=tf.keras.regularizers.l2(1e-3),
        name="cate_step_tau",
    )(h_rl)
    proj_residual = tf.keras.layers.Dot(axes=1, name="r_learner_proj")([tau_out, a_res_inp])
    r_learner_train_model = Model(inputs=[w_inp, a_res_inp], outputs=proj_residual, name="neyman_orthogonal_r_learner")
    r_learner_tau_model = Model(inputs=w_inp, outputs=tau_out, name="r_learner_cate_extractor")
    r_learner_train_model.compile(optimizer=tf.keras.optimizers.Adam(0.002), loss='mse')
    es_rl = tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
    r_learner_train_model.fit(
        [W_train.astype(np.float32), A_bin_tilde.astype(np.float32)],
        y_tilde_train.astype(np.float32),
        validation_data=(
            [W_val.astype(np.float32), A_bin_tilde_val.astype(np.float32)],
            y_tilde_val.astype(np.float32),
        ),
        epochs=min(epochs, 40),
        batch_size=batch_size,
        callbacks=[es_rl],
        verbose=0,
    )
    tau_test_mat = r_learner_tau_model.predict(W_test.astype(np.float32), verbose=0)

    # -------------------------------------------------------------------------
    # STUFE 2b: DIAGNOSTISCHES PLUG-IN HAZARD NETZWERK (NICHT NEYMAN-ORTHOGONAL)
    # -------------------------------------------------------------------------
    print("\n[Stufe 2b] Trainiere diagnostisches Plug-in-Hazard-Netzwerk auf [W, A_tilde] -> Y (BCE, nicht-orthogonal) ...")
    X_train_dml = np.hstack([W_train, A_tilde_train])
    X_val_dml   = np.hstack([W_val, A_tilde_val])
    X_test_dml  = np.hstack([W_test, A_tilde_test])

    tf.random.set_seed(42)
    dml_model = Sequential([
        Dense(64, activation='relu', input_shape=(X_train_dml.shape[1],)),
        BatchNormalization(),
        Dropout(0.2),
        Dense(32, activation='relu'),
        BatchNormalization(),
        Dropout(0.1),
        Dense(16, activation='relu'),
        Dense(1, activation='sigmoid')
    ])

    dml_model.compile(optimizer=tf.keras.optimizers.Adam(0.003), loss='binary_crossentropy', metrics=['AUC'])
    es = tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True)

    history = dml_model.fit(
        X_train_dml, y_train,
        validation_data=(X_val_dml, y_val),
        epochs=epochs, batch_size=batch_size,
        callbacks=[es], verbose=0
    )

    # -------------------------------------------------------------------------
    # STUFE 3: KAUSALE INFERENZ & COUNTERFACTUAL SIMULATION
    # -------------------------------------------------------------------------
    print("\n[Stufe 3] Kausale Counterfactual-Inferenz (Robinson & Neuronale Counterfactuals) ...")
    test_h_factual = dml_model.predict(X_test_dml, verbose=0).flatten()
    auc_dml = float(roc_auc_score(y_test, test_h_factual))
    pr_auc_dml = float(average_precision_score(y_test, test_h_factual))
    brier_dml = float(brier_score_loss(y_test, test_h_factual))

    causal_results = {}
    hr_estimates = {}
    hr_se = {}
    name_map = {'fach': 'fachlich', 'uebf': 'ueberfachlich', 'psych': 'psychosozial'}

    for idx_treat, supp_col in enumerate(treatment_cols):
        # 1. Partielle Kontrafaktizität: Setze dieses Treatment A_k = 0 vs. 1
        A_tilde_cf0 = A_tilde_test.copy()
        A_tilde_cf0[:, idx_treat] = 0.0 - A_hat_test[:, idx_treat]
        X_test_cf0 = np.hstack([W_test, A_tilde_cf0])
        h_cf0 = dml_model.predict(X_test_cf0, verbose=0).flatten()

        A_tilde_cf1 = A_tilde_test.copy()
        A_tilde_cf1[:, idx_treat] = 1.0 - A_hat_test[:, idx_treat]
        X_test_cf1 = np.hstack([W_test, A_tilde_cf1])
        h_cf1 = dml_model.predict(X_test_cf1, verbose=0).flatten()

        rr_partial = float(np.mean(h_cf1) / (np.mean(h_cf0) + 1e-7))
        ate_partial = float(np.mean(h_cf1 - h_cf0))

        # 2. Isolierte Kontrafaktizität: Alle anderen Treatments A_j = 0
        A_tilde_iso0 = np.zeros_like(A_tilde_test)
        A_tilde_iso1 = np.zeros_like(A_tilde_test)
        for j in range(len(treatment_cols)):
            A_tilde_iso0[:, j] = 0.0 - A_hat_test[:, j]
            A_tilde_iso1[:, j] = (1.0 if j == idx_treat else 0.0) - A_hat_test[:, j]

        h_iso0 = dml_model.predict(np.hstack([W_test, A_tilde_iso0]), verbose=0).flatten()
        h_iso1 = dml_model.predict(np.hstack([W_test, A_tilde_iso1]), verbose=0).flatten()

        rr_isolated = float(np.mean(h_iso1) / (np.mean(h_iso0) + 1e-7))
        ate_isolated = float(np.mean(h_iso1 - h_iso0))

        theta_k = float(theta_vec[idx_treat])
        se_k = float(se_theta_vec[idx_treat])
        rr_step_count = float(max(0.05, 1.0 + theta_k / mu0_counterfactual))
        rr_step_count_se = float(se_k / mu0_counterfactual)

        theta_bin_k = float(theta_bin_vec[idx_treat])
        se_bin_k = float(se_theta_bin_vec[idx_treat])
        rr_step_binary = float(max(0.05, 1.0 + theta_bin_k / mu0_bin_cf))
        rr_step_binary_se = float(se_bin_k / mu0_bin_cf)

        tau_k_te = tau_test_mat[:, idx_treat].astype(np.float64)
        mean_tau_k = float(np.mean(tau_k_te))
        q25_tau_k, q75_tau_k = np.percentile(tau_k_te, [25.0, 75.0])
        rr_r_learner = float(max(0.05, 1.0 + mean_tau_k / mu0_bin_cf))

        short_name = supp_col.replace('_supp_count', '').replace('support_glz_', '')
        full_name = name_map.get(short_name, short_name)
        hr_estimates[f"rr_step_binary_{full_name}"] = rr_step_binary
        hr_se[f"rr_step_binary_{full_name}"] = rr_step_binary_se
        hr_estimates[f"rr_step_dose_{full_name}"] = rr_step_count
        hr_se[f"rr_step_dose_{full_name}"] = rr_step_count_se

        causal_results[short_name] = {
            "estimand_steckbrief": {
                "population": "Aktive Studierende im Semester-Risikoset R_t",
                "intervention_binary": "1 vs. 0 Angebote im aktuellen Semester t",
                "intervention_dose": "+1 zusätzliches Angebot im aktuellen Semester t",
                "horizon": "1 Semester (t-1 -> t]",
                "scale": "Additive Risikodifferenz (ATE_step) & kontrafaktisches Schritt-Risikoverhältnis (RR_step)",
            },
            "robinson_binary": {
                "is_neyman_orthogonal": True,
                "ate_step": theta_bin_k,
                "ate_step_pp": theta_bin_k * 100.0,
                "ate_step_se": se_bin_k,
                "rr_step_cf": rr_step_binary,
                "rr_step_cf_se": rr_step_binary_se,
                "mu0_counterfactual": mu0_bin_cf,
            },
            "robinson_dose": {
                "is_neyman_orthogonal": True,
                "ate_step": theta_k,
                "ate_step_pp": theta_k * 100.0,
                "ate_step_se": se_k,
                "rr_step_cf": rr_step_count,
                "rr_step_cf_se": rr_step_count_se,
                "mu0_counterfactual": mu0_counterfactual,
            },
            "r_learner_orthogonal": {
                "is_neyman_orthogonal": True,
                "mean_cate_step": mean_tau_k,
                "mean_cate_step_pp": mean_tau_k * 100.0,
                "iqr_cate_step_pp": [float(q25_tau_k * 100.0), float(q75_tau_k * 100.0)],
                "rr_step_cf": rr_r_learner,
            },
            "partial": {
                "is_neyman_orthogonal": False,
                "estimator_role": "non_orthogonal_plug_in_hazard_contrast",
                "mean_rr": rr_partial,
                "median_rr": rr_partial,
                "ate": ate_partial,
            },
            "isolated": {
                "is_neyman_orthogonal": False,
                "estimator_role": "non_orthogonal_plug_in_hazard_contrast",
                "mean_rr": rr_isolated,
                "median_rr": rr_isolated,
                "ate": ate_isolated,
            },
        }
        print(
            f"  • {short_name.upper():<14}: ATE_step(bin)={theta_bin_k*100:+.3f} pp "
            f"| RR_step(bin)={rr_step_binary:.4f} | R-Learner RR={rr_r_learner:.4f} | Plug-in Isolated RR={rr_isolated:.4f}"
        )

    print("\n" + "=" * 74)
    print("   ERGEBNISSE DOUBLE MACHINE LEARNING SURVIVAL (TEST-SET)")
    print("=" * 74)
    print(f"  • ROC-AUC (Factual Hazard): {auc_dml:.4f}")
    print(f"  • PR-AUC                  : {pr_auc_dml:.4f}")
    print(f"  • Brier Score             : {brier_dml:.4f}")
    print("=" * 74)

    # Logging
    base_dir = output_dir
    model_name = "dml_orthogonal_survival"

    metrics_dict = {
        "model_type": model_name,
        "temporal": temporal,
        "mode": mode,
        "nuisance_learner": "HistGradientBoostingRegressor_5fold_GroupKFold",
        "primary_orthogonal_estimators": ["robinson_binary", "robinson_dose", "r_learner_orthogonal"],
        "stage2b_plug_in_hazard_is_neyman_orthogonal": False,
        "ROC-AUC_Panel": auc_dml,
        "PR-AUC_Panel": pr_auc_dml,
        "Brier_Score": brier_dml,
        **causal_results
    }

    evaluator = CausalEvaluator(
        base_dir=base_dir,
        model_name=model_name,
        temporal=temporal,
        mode=mode,
        estimand_type="RR_STEP",
        se_scale="natural",
    )
    evaluator.evaluate_and_log(
        hr_estimates=hr_estimates,
        hr_se=hr_se,
        extra_metrics=metrics_dict,
        keras_model=dml_model,
        history=history.history,
        mode=mode,
        temporal_type=temporal,
        estimand_type="RR_STEP",
        se_scale="natural",
    )

    print(f"[OK] DML-Modell und Kausal-Inferenz erfolgreich gespeichert unter {base_dir}.")
    return dml_model


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Double Machine Learning Survival Model")
    parser.add_argument('--data_dir', type=str, default='src/output_dl')
    parser.add_argument('--output_dir', type=str, default=None)
    parser.add_argument('--temporal', type=str, default='prev', choices=['prev', 'cum'])
    parser.add_argument('--mode', type=str, default='standard')
    parser.add_argument('--epochs', type=int, default=40)
    args = parser.parse_args()

    train_dml_orthogonal_survival(
        Path(args.data_dir),
        temporal=args.temporal,
        mode=args.mode,
        epochs=args.epochs,
        output_dir=Path(args.output_dir) if args.output_dir else None
    )
