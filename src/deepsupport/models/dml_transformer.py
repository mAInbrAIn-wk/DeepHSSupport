"""
Deep Causal Transformer-DML Pipeline
====================================
Kombiniert Out-of-Fold Pre-Training eines Confounder-Only Causal Transformers mit
nichtlinearer Cross-Fitted DML-Residualisierung (`HistGradientBoostingRegressor`)
auf den vereinigten Tabular- und Längsschnitt-Embeddings `[W_tabular, Z_emb]`.

Methodische Abgrenzung (`AP 12.2`):
- Primärer kausaler Schätzer ist der Neyman-orthogonale multivariate Robinson-Schätzer
  auf den 5-Fold-Cross-Fitted-Residuen `(Y_tilde, A_tilde)` mit Cluster-Sandwich-SE.
- Das nachgelagerte Hazard-Netz auf `[W, Z_emb, A_tilde] -> Y` (BCE) dient ausschließlich
  als nicht-orthogonale Plug-in-Diagnose (`partial`).
- Bereinigt wird nur *beobachtbares* Confounding im gewählten Modus (`standard`, `oracle`);
  unbeobachtete exogene Drift (z. B. `psychosozial` im Basismodus `standard`) bleibt als
  strukturelles Rest-Confounding bestehen.
"""

import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import sys
import json
import argparse
from pathlib import Path
from typing import Tuple
import pandas as pd
import numpy as np

from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import roc_auc_score, brier_score_loss, average_precision_score

import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import (
    Input, Dense, Dropout, LayerNormalization, MultiHeadAttention,
    TimeDistributed, Masking, Add
)
import tensorflow.keras.backend as K

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from deepsupport.models.semester_gru import masked_binary_crossentropy, PADDING_VALUE
from deepsupport.models.semester_transformer import PositionalEncoding
from deepsupport.evaluation.metrics_logger import save_metrics, save_keras_model, plot_learning_curve, plot_roc_curve, plot_pr_curve, CausalEvaluator
import deepsupport.data_engine.feature_builder as fb


def build_deep_causal_transformer_model(sequence_length: int, feature_dim: int, d_model: int = 64, num_heads: int = 4, num_blocks: int = 2) -> Tuple[Model, Model]:
    """Größerer Deep Causal Transformer mit gestapelten Attention-Blöcken sowie explizitem Embedding-Extraktor."""
    inputs = Input(shape=(sequence_length, feature_dim))
    masked_inputs = Masking(mask_value=PADDING_VALUE)(inputs)

    x = TimeDistributed(Dense(d_model, activation='relu'))(masked_inputs)
    x = PositionalEncoding(sequence_length, d_model)(x)

    for block_idx in range(num_blocks):
        attn_out = MultiHeadAttention(
            num_heads=num_heads,
            key_dim=d_model // num_heads,
            dropout=0.1
        )(query=x, value=x, key=x, use_causal_mask=True)

        x = Add()([x, attn_out])
        x = LayerNormalization()(x)

        ff_out = TimeDistributed(Dense(128, activation='relu'))(x)
        ff_out = TimeDistributed(Dropout(0.1))(ff_out)
        ff_out = TimeDistributed(Dense(d_model, activation='relu'))(ff_out)

        x = Add()([x, ff_out])
        x = LayerNormalization(name=f"transformer_emb_ln_{block_idx}")(x)

    outputs = TimeDistributed(Dense(1, activation='sigmoid'), name='hazard_out')(x)
    model = Model(inputs=inputs, outputs=outputs, name='deep_causal_transformer')
    embedding_model = Model(inputs=inputs, outputs=x, name='deep_causal_transformer_embeddings')
    return model, embedding_model


def train_transformer_dml(data_dir: Path = Path('src/output_dl'),
                          temporal: str = 'prev',
                          mode: str = 'standard',
                          epochs_pretrain: int = 20,
                          epochs_dml: int = 30,
                          output_dir: Path = None):
    print("\n" + "=" * 74)
    print(f"   DEEP TRANSFORMER-DML BENCHMARK (temporal={temporal}, mode={mode})")
    print("=" * 74)

    # 1. 3D-Sequenz und 2D-Panel laden
    studis, X_3d_full, y_3d, studi_events, feature_names, _ = fb.build_semester_sequence_tensor(
        data_dir, max_semesters=16, mode=mode, temporal=temporal
    )
    panel_df, feature_cols, target_col, _ = fb.build_semester_panel_df(
        data_dir, mode=mode, temporal=temporal
    )

    # KRITISCHER FIX (P0.4): Aktuelle Treatment-Spalten STRIKT aus dem Confounder-Sequenztensor X_3d entfernen!
    # Andernfalls enthält Z_emb bereits A_{it}, sodass die Orthogonalisierung A_it - E[A_it | W, Z_emb] kollabiert.
    treatment_candidates = ['fach_supp_count', 'uebf_supp_count', 'psych_supp_count']
    conf_seq_indices = [i for i, fname in enumerate(feature_names) if fname not in treatment_candidates]
    X_3d = X_3d_full[:, :, conf_seq_indices]
    n_samples, sequence_length, feature_dim = X_3d.shape

    # 2. Kanonischer 70/15/15 Student-Split VOR Skalierung und VOR Out-of-Fold Transformer-Pretraining
    train_ids, val_ids, test_ids = fb.get_canonical_student_splits(data_dir, seed=42)

    train_id_set, val_id_set, test_id_set = set(train_ids), set(val_ids), set(test_ids)
    seq_tr_mask = np.array([s in train_id_set for s in studis], dtype=bool)
    seq_va_mask = np.array([s in val_id_set for s in studis], dtype=bool)
    seq_te_mask = np.array([s in test_id_set for s in studis], dtype=bool)

    d_model = 64
    emb_3d_all = np.zeros((n_samples, sequence_length, d_model), dtype=np.float32)

    # 3a. Out-of-Fold Transformer-Pretraining auf Train-Studierenden (verhindert In-Sample Overfitting von Z_emb!)
    tr_seq_indices = np.where(seq_tr_mask)[0]
    n_pre_folds = min(5, max(2, len(tr_seq_indices) // 20))
    rng_pf = np.random.default_rng(42)
    perm_tr = rng_pf.permutation(len(tr_seq_indices))
    fold_slices = np.array_split(perm_tr, n_pre_folds)

    def _fit_basis_align_3d(Z_src: np.ndarray, Z_ref: np.ndarray, valid_mask: np.ndarray, reg: float = 1.0):
        zs = Z_src[valid_mask].astype(np.float64)
        zr = Z_ref[valid_mask].astype(np.float64)
        ones = np.ones((len(zs), 1), dtype=np.float64)
        X_aug = np.hstack([zs, ones])
        reg_m = reg * np.eye(X_aug.shape[1], dtype=np.float64)
        reg_m[-1, -1] = 0.0
        W_aug = np.linalg.solve(X_aug.T @ X_aug + reg_m, X_aug.T @ zr)
        return W_aug[:-1].astype(np.float32), W_aug[-1].astype(np.float32)

    print(f"\n[Stufe 1] {n_pre_folds}-Fold Basis-Aligned Out-of-Fold Pretraining Deep Causal Transformer (Confounder-Only, {feature_dim} Features)...")
    anchor_idx_tr = None
    anchor_model_fold = None
    anchor_emb_fold = None
    anchor_sc = None
    emb_va_acc = np.zeros((int(np.sum(seq_va_mask)), sequence_length, d_model), dtype=np.float32)
    emb_te_acc = np.zeros((int(np.sum(seq_te_mask)), sequence_length, d_model), dtype=np.float32)

    for pf_idx in range(n_pre_folds):
        ho_local = fold_slices[pf_idx]
        tr_local = np.concatenate([fold_slices[j] for j in range(n_pre_folds) if j != pf_idx])
        idx_f_tr = tr_seq_indices[tr_local]
        idx_f_ho = tr_seq_indices[ho_local]

        sc_fold, fold_sc = fb.scale_3d_sequences(
            {
                "train": X_3d[idx_f_tr],
                "ho": X_3d[idx_f_ho],
                "val": X_3d[seq_va_mask],
                "test": X_3d[seq_te_mask],
            },
            fit_key="train",
        )
        tf.random.set_seed(42 + pf_idx)
        m_fold, emb_fold = build_deep_causal_transformer_model(
            sequence_length=sequence_length, feature_dim=feature_dim, d_model=d_model, num_heads=4, num_blocks=2
        )
        m_fold.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.001), loss=masked_binary_crossentropy)
        es_f = tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=4, restore_best_weights=True)
        m_fold.fit(
            sc_fold["train"], y_3d[idx_f_tr],
            validation_data=(sc_fold["ho"], y_3d[idx_f_ho]),
            epochs=epochs_pretrain, batch_size=128, callbacks=[es_f], verbose=0,
        )
        z_ho = emb_fold.predict(sc_fold["ho"], batch_size=256, verbose=0)
        z_va = emb_fold.predict(sc_fold["val"], batch_size=256, verbose=0)
        z_te = emb_fold.predict(sc_fold["test"], batch_size=256, verbose=0)

        if pf_idx == 0:
            anchor_idx_tr = idx_f_tr
            anchor_model_fold = m_fold
            anchor_emb_fold = emb_fold
            anchor_sc = fold_sc
            emb_3d_all[idx_f_ho] = z_ho
            emb_va_acc += z_va / float(n_pre_folds)
            emb_te_acc += z_te / float(n_pre_folds)
        else:
            shared_idx = np.intersect1d(anchor_idx_tr, idx_f_tr)
            X_sh_raw = X_3d[shared_idx]
            vm_sh = X_sh_raw[:, :, 0] != fb.PADDING_VALUE
            X_sh_anc = X_sh_raw.copy()
            X_sh_anc[vm_sh] = anchor_sc.transform(X_sh_anc[vm_sh])
            X_sh_cur = X_sh_raw.copy()
            X_sh_cur[vm_sh] = fold_sc.transform(X_sh_cur[vm_sh])

            z_ref_sh = anchor_emb_fold.predict(X_sh_anc, batch_size=256, verbose=0)
            z_src_sh = emb_fold.predict(X_sh_cur, batch_size=256, verbose=0)
            W_al, b_al = _fit_basis_align_3d(z_src_sh, z_ref_sh, vm_sh, reg=1.0)

            emb_3d_all[idx_f_ho] = np.einsum("ntd,dk->ntk", z_ho, W_al) + b_al
            emb_va_acc += (np.einsum("ntd,dk->ntk", z_va, W_al) + b_al) / float(n_pre_folds)
            emb_te_acc += (np.einsum("ntd,dk->ntk", z_te, W_al) + b_al) / float(n_pre_folds)

    emb_3d_all[seq_va_mask] = emb_va_acc
    emb_3d_all[seq_te_mask] = emb_te_acc
    studi_to_seq_idx = {str(s): idx for idx, s in enumerate(studis)}

    def _extract_panel_embeddings(df_sub: pd.DataFrame) -> np.ndarray:
        s_indices = np.array([studi_to_seq_idx.get(str(s), 0) for s in df_sub['studierenden_id'].values], dtype=np.int64)
        t_indices = np.clip(df_sub['t_stop'].values.astype(np.int64) - 1, 0, sequence_length - 1)
        return emb_3d_all[s_indices, t_indices, :]

    treatment_candidates = ['fach_supp_count', 'uebf_supp_count', 'psych_supp_count']
    treatment_cols = [c for c in treatment_candidates if c in feature_cols]
    confounder_cols = [c for c in feature_cols if c not in treatment_cols]

    train_panel = panel_df[panel_df['studierenden_id'].isin(train_ids)].copy().reset_index(drop=True)
    val_panel   = panel_df[panel_df['studierenden_id'].isin(val_ids)].copy().reset_index(drop=True)
    test_panel  = panel_df[panel_df['studierenden_id'].isin(test_ids)].copy().reset_index(drop=True)

    Z_emb_train = _extract_panel_embeddings(train_panel)
    Z_emb_val   = _extract_panel_embeddings(val_panel)
    Z_emb_test  = _extract_panel_embeddings(test_panel)

    p_scaler = StandardScaler()
    W_tab_train = p_scaler.fit_transform(train_panel[confounder_cols].fillna(0))
    W_tab_val   = p_scaler.transform(val_panel[confounder_cols].fillna(0))
    W_tab_test  = p_scaler.transform(test_panel[confounder_cols].fillna(0))

    emb_scaler = StandardScaler()
    Z_emb_train_sc = emb_scaler.fit_transform(Z_emb_train)
    Z_emb_val_sc   = emb_scaler.transform(Z_emb_val)
    Z_emb_test_sc  = emb_scaler.transform(Z_emb_test)

    # Vereinigte Confounder-Repräsentation [W_tabular, Z_transformer_embedding]
    W_train = np.hstack([W_tab_train, Z_emb_train_sc])
    W_val   = np.hstack([W_tab_val, Z_emb_val_sc])
    W_test  = np.hstack([W_tab_test, Z_emb_test_sc])

    y_train = train_panel[target_col].values.astype(float)
    y_val   = val_panel[target_col].values.astype(float)
    y_test  = test_panel[target_col].values.astype(float)

    # 5. DML Stufe 1: 5-Fold GroupKFold Cross-Fitting auf [W_tabular, Z_emb]
    print("[Stufe 2] 5-Fold GroupKFold DML Orthogonalisierung auf Transformer-Embeddings...")
    n_folds = 5
    gkf = GroupKFold(n_splits=n_folds)
    studis_tr = train_panel['studierenden_id'].values
    n_treat = len(treatment_cols)

    A_tilde_train = np.zeros((len(train_panel), n_treat), dtype=np.float64)
    A_hat_val     = np.zeros((len(val_panel), n_treat), dtype=np.float64)
    A_hat_test    = np.zeros((len(test_panel), n_treat), dtype=np.float64)
    y_tilde_train = np.zeros(len(train_panel), dtype=np.float64)

    for fold_idx, (f_tr_idx, f_va_idx) in enumerate(gkf.split(train_panel, groups=studis_tr)):
        W_f_tr, W_f_va = W_train[f_tr_idx], W_train[f_va_idx]
        y_f_tr, y_f_va = y_train[f_tr_idx], y_train[f_va_idx]

        out_reg = HistGradientBoostingRegressor(
            max_iter=100, max_depth=5, min_samples_leaf=20, random_state=42 + fold_idx
        )
        out_reg.fit(W_f_tr, y_f_tr)
        y_tilde_train[f_va_idx] = y_f_va - out_reg.predict(W_f_va)

        for k, supp_col in enumerate(treatment_cols):
            A_f_tr = train_panel.loc[f_tr_idx, supp_col].values.astype(float)
            A_f_va = train_panel.loc[f_va_idx, supp_col].values.astype(float)

            reg = HistGradientBoostingRegressor(
                max_iter=100, max_depth=5, min_samples_leaf=20, random_state=142 + fold_idx * 10 + k
            )
            reg.fit(W_f_tr, A_f_tr)

            A_tilde_train[f_va_idx, k] = A_f_va - reg.predict(W_f_va)
            A_hat_val[:, k]  += reg.predict(W_val) / n_folds
            A_hat_test[:, k] += reg.predict(W_test) / n_folds

    A_tilde_val  = val_panel[treatment_cols].values.astype(float) - A_hat_val
    A_tilde_test = test_panel[treatment_cols].values.astype(float) - A_hat_test

    # Multivariater Robinson-Schätzer mit Cluster-Sandwich-SE
    bread_inv = np.linalg.inv(A_tilde_train.T @ A_tilde_train + 1e-8 * np.eye(n_treat))
    theta_vec = bread_inv @ (A_tilde_train.T @ y_tilde_train)
    eps_vec = y_tilde_train - A_tilde_train @ theta_vec

    _, cluster_inv_tr = np.unique(studis_tr, return_inverse=True)
    n_clusters_tr = int(cluster_inv_tr.max()) + 1
    cluster_scores = np.zeros((n_clusters_tr, n_treat), dtype=np.float64)
    np.add.at(cluster_scores, cluster_inv_tr, A_tilde_train * eps_vec[:, None])
    meat = (n_clusters_tr / max(n_clusters_tr - 1, 1)) * (cluster_scores.T @ cluster_scores)
    se_theta_vec = np.sqrt(np.maximum(np.diag(bread_inv @ meat @ bread_inv), 1e-12))

    A_train_raw = train_panel[treatment_cols].values.astype(float)
    mu0_counterfactual = max(float(np.mean(y_train - A_train_raw @ theta_vec)), 1e-4)

    # DML Stufe 2: Transformer-DML Hazard Head
    print(f"[Stufe 3] DML Hazard-Modell Training ({epochs_dml} Epochen)...")
    X_tr_dml = np.hstack([W_train, A_tilde_train])
    X_va_dml = np.hstack([W_val, A_tilde_val])
    X_te_dml = np.hstack([W_test, A_tilde_test])

    dml_net = tf.keras.Sequential([
        Dense(64, activation='relu', input_shape=(X_tr_dml.shape[1],)),
        LayerNormalization(),
        Dropout(0.2),
        Dense(32, activation='relu'),
        LayerNormalization(),
        Dense(1, activation='sigmoid')
    ])
    dml_net.compile(optimizer=tf.keras.optimizers.Adam(0.003), loss='binary_crossentropy', metrics=['AUC'])
    es = tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)

    dml_net.fit(X_tr_dml, y_train, validation_data=(X_va_dml, y_val), epochs=epochs_dml, batch_size=2048, callbacks=[es], verbose=0)

    # Inferenz
    test_h = dml_net.predict(X_te_dml, verbose=0).flatten()
    auc = float(roc_auc_score(y_test, test_h))
    pr_auc = float(average_precision_score(y_test, test_h))
    brier = float(brier_score_loss(y_test, test_h))

    causal_results = {}
    hr_estimates = {}
    hr_se = {}
    name_map = {'fach': 'fachlich', 'uebf': 'ueberfachlich', 'psych': 'psychosozial'}

    for idx_treat, supp_col in enumerate(treatment_cols):
        A_tilde_cf0 = A_tilde_test.copy()
        A_tilde_cf0[:, idx_treat] = 0.0 - A_hat_test[:, idx_treat]
        h_cf0 = dml_net.predict(np.hstack([W_test, A_tilde_cf0]), verbose=0).flatten()

        A_tilde_cf1 = A_tilde_test.copy()
        A_tilde_cf1[:, idx_treat] = 1.0 - A_hat_test[:, idx_treat]
        h_cf1 = dml_net.predict(np.hstack([W_test, A_tilde_cf1]), verbose=0).flatten()

        rr_partial = float(np.mean(h_cf1) / (np.mean(h_cf0) + 1e-7))
        ate_partial = float(np.mean(h_cf1 - h_cf0))

        theta_k = float(theta_vec[idx_treat])
        se_k = float(se_theta_vec[idx_treat])
        rr_step_cf = float(max(0.05, 1.0 + theta_k / mu0_counterfactual))
        rr_step_cf_se = float(se_k / mu0_counterfactual)

        short_name = supp_col.replace('_supp_count', '').replace('support_glz_', '')
        full_name = name_map.get(short_name, short_name)
        hr_estimates[f"rr_step_{full_name}"] = rr_step_cf
        hr_se[f"rr_step_{full_name}"] = rr_step_cf_se

        causal_results[short_name] = {
            "robinson": {
                "ate_step": theta_k,
                "ate_step_pp": theta_k * 100.0,
                "ate_step_se": se_k,
                "rr_step_cf": rr_step_cf,
                "rr_step_cf_se": rr_step_cf_se,
                "mu0_counterfactual": mu0_counterfactual,
            },
            "partial": {"mean_rr": rr_partial, "median_rr": rr_partial, "ate": ate_partial}
        }
        print(f"  • {short_name.upper():<14}: RR_step = {rr_step_cf:.4f} (ATE_step={theta_k*100:+.3f} pp), Partial RR = {rr_partial:.4f}")

    print("\n" + "=" * 74)
    print("   ERGEBNISSE DEEP TRANSFORMER-DML (TEST-SET)")
    print("=" * 74)
    print(f"  • ROC-AUC     : {auc:.4f}")
    print(f"  • PR-AUC      : {pr_auc:.4f}")
    print(f"  • Brier Score : {brier:.4f}")
    print("=" * 74)

    # Logging (ohne Twin-JSON ohne mode/temporal)
    base_dir = Path(output_dir) if output_dir is not None else data_dir
    model_name = "transformer_dml"

    metrics_dict = {
        "model_type": model_name,
        "temporal": temporal,
        "mode": mode,
        "confounder_only_3d_encoder": True,
        "oof_encoder_folds": int(n_pre_folds),
        "ROC-AUC_Panel": auc,
        "PR-AUC_Panel": pr_auc,
        "Brier_Score": brier,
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
        keras_model=dml_net,
        mode=mode,
        temporal_type=temporal,
        estimand_type="RR_STEP",
        se_scale="natural",
    )
    save_keras_model(anchor_model_fold, f"{model_name}_{mode}_{temporal}_encoder", base_dir)

    print(f"[OK] Deep Transformer-DML erfolgreich gespeichert unter {base_dir}.")
    return anchor_model_fold, dml_net


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Deep Transformer DML Pipeline")
    parser.add_argument('--data_dir', type=str, default='src/output_dl')
    parser.add_argument('--temporal', type=str, default='prev', choices=['prev', 'cum'])
    parser.add_argument('--mode', type=str, default='standard')
    parser.add_argument('--epochs_pretrain', type=int, default=15)
    parser.add_argument('--epochs_dml', type=int, default=25)
    args = parser.parse_args()

    train_transformer_dml(Path(args.data_dir), temporal=args.temporal, mode=args.mode, epochs_pretrain=args.epochs_pretrain, epochs_dml=args.epochs_dml)
