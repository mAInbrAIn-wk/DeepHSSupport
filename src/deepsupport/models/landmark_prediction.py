"""
Leckagefreies, gepaartes Landmark Representation Learning (Ende Semester 2, t0=2).
==================================================================================
Behebt die historische 69,8-%-Split-Überlappung (`autoregressive_deep_transformer.keras`):
1. Nutzt `fb.get_canonical_student_splits(data_dir, seed=42)` VOR der Filterung `T_i > 2`
   (garantiert 0,0 % Überlappung zwischen Encoder-Training und Landmark-Testset!).
2. Trainiert den S1–S2-Sequenz-Transformer-Encoder (64-D, mit expliziter Padding-Maske)
   ausschließlich auf Prüfungen `fachsemester <= 2` der Trainings-Studierenden; für das
   Downstream-Training der GBDTs werden 5-Fold Out-of-Fold-Embeddings erzeugt.
3. Führt den exakt gepaarten 3-Wege-Vergleich auf identischen Test-Studierenden durch:
   - Variante A (`tabular_only`): 16 tabellarische Landmark-Merkmale
   - Variante B (`embedding_only`): 64-D S1–S2-Transformer-Embedding
   - Variante C (`hybrid_concat`): `[16 Tabular || 64-D Embedding]` (80-D)
"""

import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import json
import sys
from pathlib import Path
from typing import Dict, Any, Tuple

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report, r2_score
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
import tensorflow as tf
from tensorflow.keras.layers import Dense
from tensorflow.keras.models import Model

SRC_DIR = Path(__file__).resolve().parents[2]
if __package__ in (None, "") and str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

try:
    from xgboost import XGBClassifier as _GBDTClassifier, XGBRegressor as _GBDTRegressor
    GBDT_BACKEND = "XGBoost"
except Exception:
    from sklearn.ensemble import (
        HistGradientBoostingClassifier as _GBDTClassifier,
        HistGradientBoostingRegressor as _GBDTRegressor,
    )
    GBDT_BACKEND = "HistGradientBoosting"

import deepsupport.data_engine.feature_builder as fb
from deepsupport.models.deep_transformer_regression import build_modern_transformer_backbone, PADDING_VALUE
from deepsupport.evaluation.metrics_logger import MulticlassEvaluator, RegressionEvaluator, save_metrics


STATUS_MAP = {"abgeschlossen": 0, "abgebrochen": 1, "exmatrikuliert": 2, "zeitueberschreitung": 3}
CLASS_NAMES = ["Absolviert", "Abbruch (Freiw)", "Exma (Zwang)", "Zeitueberschr."]


def _make_gbdt_classifier(seed: int = 42):
    if GBDT_BACKEND == "XGBoost":
        return _GBDTClassifier(
            n_estimators=150, max_depth=4, learning_rate=0.08,
            subsample=0.85, colsample_bytree=0.85, random_state=seed, eval_metric="mlogloss", n_jobs=-1
        )
    return _GBDTClassifier(max_iter=150, max_depth=4, learning_rate=0.08, random_state=seed)


def _make_gbdt_regressor(seed: int = 42):
    if GBDT_BACKEND == "XGBoost":
        return _GBDTRegressor(
            n_estimators=150, max_depth=4, learning_rate=0.08,
            subsample=0.85, colsample_bytree=0.85, random_state=seed, n_jobs=-1
        )
    return _GBDTRegressor(max_iter=150, max_depth=4, learning_rate=0.08, random_state=seed)


def build_paired_landmark_tensors(
    data_dir: Path,
    mode: str = "standard",
    max_semester: int = 2,
    max_seq_len: int = 24,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list]:
    """
    Erzeugt exakt ausgerichtete (X_tab, X_seq_s1s2, y_status, y_grade, student_ids)
    für alle Studierenden mit `studiendauer_semester > max_semester`.
    """
    df_lm, tab_cols, _, _ = fb.build_landmark_dataset(
        data_dir, t0=max_semester, mode=mode, target="status", strict_after_t0=True
    )
    df_lm = df_lm.sort_values("studierenden_id").reset_index(drop=True)
    valid_ids = df_lm["studierenden_id"].values

    _, df_pr = fb._load_raw_data(data_dir)
    df_pr_lm = df_pr[
        (df_pr["studierenden_id"].isin(valid_ids)) & (df_pr["fachsemester"] <= max_semester)
    ].sort_values(["studierenden_id", "pruefung_id"]).copy()

    gradeblind, _, _, realistic, _ = fb._resolve_modes(mode)
    hist_feats = ["versuch"]
    if not realistic:
        hist_feats.append("schwierigkeit")
    hist_feats.extend(["cp", "bestanden_int"])
    if not gradeblind:
        hist_feats.append("note_clean")
    hist_feats.extend([
        "support_vorher_fachlich", "support_vorher_ueberfachlich",
        "support_glz_fachlich", "support_glz_ueberfachlich",
    ])
    if not realistic:
        hist_feats.extend(["support_vorher_psychosozial", "support_glz_psychosozial"])
    hist_feats.append("fachsemester")

    df_pr_lm["bestanden_int"] = df_pr_lm["bestanden"].astype(int)
    df_pr_lm["note_clean"] = np.where(
        ~df_pr_lm["bestanden"], df_pr_lm["note"].fillna(5.0), df_pr_lm["note"].fillna(3.0)
    )

    seq_by_id = {sid: grp[hist_feats].values.astype(np.float32) for sid, grp in df_pr_lm.groupby("studierenden_id", sort=False)}
    X_seq = np.full((len(valid_ids), max_seq_len, len(hist_feats)), PADDING_VALUE, dtype=np.float32)
    for i, sid in enumerate(valid_ids):
        rec = seq_by_id.get(sid)
        if rec is not None and len(rec) > 0:
            hlen = min(len(rec), max_seq_len)
            X_seq[i, :hlen, :] = rec[-hlen:]

    X_tab = df_lm[tab_cols].values.astype(np.float32)
    y_status = df_lm["status"].astype(str).str.strip().map(STATUS_MAP).fillna(1).astype(int).values
    y_grade = pd.to_numeric(df_lm["abschlussnote"], errors="coerce").values.astype(np.float32)
    return X_tab, X_seq, y_status, y_grade, valid_ids, tab_cols


def _fit_affine_basis_alignment(Z_src: np.ndarray, Z_ref: np.ndarray, reg: float = 1.0) -> Tuple[np.ndarray, np.ndarray]:
    """
    Richtet die permutierte/rotierte 64-D-Neuronenbasis eines Fold-Encoders per Ridge-Regression
    auf die Ankerbasis von Fold 0 aus (ausschließlich auf gemeinsamen In-Fold-Trainingszeilen -> 0 % OOF-Leakage).
    """
    ones = np.ones((len(Z_src), 1), dtype=np.float64)
    X_aug = np.hstack([Z_src.astype(np.float64), ones])
    reg_mat = reg * np.eye(X_aug.shape[1], dtype=np.float64)
    reg_mat[-1, -1] = 0.0
    W_aug = np.linalg.solve(X_aug.T @ X_aug + reg_mat, X_aug.T @ Z_ref.astype(np.float64))
    return W_aug[:-1].astype(np.float32), W_aug[-1].astype(np.float32)


def _build_s1s2_encoder_classifier(input_shape: Tuple[int, int], d_model: int = 64, seed: int = 42) -> Tuple[Model, Model]:
    tf.random.set_seed(seed)
    inputs, head_64 = build_modern_transformer_backbone(
        input_shape=input_shape,
        d_model=d_model,
        num_heads=4,
        num_blocks=2,
        reg_type="hybrid",
        padding_value=PADDING_VALUE,
    )
    emb_64 = Dense(d_model, activation="relu", name="landmark_emb_64d")(head_64)
    probs = Dense(4, activation="softmax", name="status_head")(emb_64)
    clf_model = Model(inputs=inputs, outputs=probs, name="Landmark_S1S2_Encoder")
    clf_model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1.5e-3),
        loss="sparse_categorical_crossentropy",
    )
    emb_extractor = Model(inputs=inputs, outputs=emb_64, name="Landmark_S1S2_Embedder")
    return clf_model, emb_extractor


def main(data_dir=None, output_dir=None, mode: str = "standard", epochs_encoder: int = 20, n_oof_folds: int = 5) -> Dict[str, Any]:
    if data_dir is not None:
        data_dir = Path(data_dir)
    elif os.environ.get("DATA_DIR"):
        data_dir = Path(os.environ["DATA_DIR"])
    else:
        data_dir = Path("data_v5_grid/S01_baseline/universe_A")

    output_dir = Path(output_dir) if output_dir is not None else (
        Path(os.environ["OUTPUT_DIR"]) if os.environ.get("OUTPUT_DIR") else data_dir
    )

    # 1. Globaler kanonischer Studierenden-Split VOR Filterung (0 % Leakage!)
    tr_ids_all, va_ids_all, te_ids_all = fb.get_canonical_student_splits(data_dir, seed=42)
    X_tab_raw, X_seq_raw, y_status, y_grade, valid_ids, tab_cols = build_paired_landmark_tensors(
        data_dir, mode=mode, max_semester=2, max_seq_len=24
    )

    tr_idx = np.where(np.isin(valid_ids, tr_ids_all))[0]
    va_idx = np.where(np.isin(valid_ids, va_ids_all))[0]
    te_idx = np.where(np.isin(valid_ids, te_ids_all))[0]
    overlap_count = int(len(set(valid_ids[tr_idx]).intersection(set(valid_ids[te_idx]))))

    # Tabellarische Skalierung (nur auf Train gefittet)
    imp = SimpleImputer(strategy="median")
    tab_scaler = StandardScaler()
    X_tab_tr = tab_scaler.fit_transform(imp.fit_transform(X_tab_raw[tr_idx]))
    X_tab_va = tab_scaler.transform(imp.transform(X_tab_raw[va_idx]))
    X_tab_te = tab_scaler.transform(imp.transform(X_tab_raw[te_idx]))

    # 2. Basis-ausgerichtete Out-of-Fold 64-D S1-S2 Encoder Embeddings auf Train + 5-Fold Ensemble für Test
    emb_dim = 64
    oof_emb_tr = np.zeros((len(tr_idx), emb_dim), dtype=np.float32)
    emb_te = np.zeros((len(te_idx), emb_dim), dtype=np.float32)
    eff_folds = max(2, min(int(n_oof_folds), int(np.min(np.bincount(y_status[tr_idx])))))
    skf = StratifiedKFold(n_splits=eff_folds, shuffle=True, random_state=42)

    anchor_f_tr = None
    anchor_emb_model = None
    anchor_scaler = None

    for fold_i, (f_tr, f_ho) in enumerate(skf.split(X_seq_raw[tr_idx], y_status[tr_idx])):
        scaled_fold, fold_scaler = fb.scale_3d_sequences(
            {
                "train": X_seq_raw[tr_idx][f_tr],
                "ho": X_seq_raw[tr_idx][f_ho],
                "test": X_seq_raw[te_idx],
            },
            fit_key="train",
            padding_value=PADDING_VALUE,
        )
        m_clf, m_emb = _build_s1s2_encoder_classifier(X_seq_raw.shape[1:], d_model=emb_dim, seed=42 + fold_i)
        es = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True)
        m_clf.fit(
            scaled_fold["train"], y_status[tr_idx][f_tr],
            validation_data=(scaled_fold["ho"], y_status[tr_idx][f_ho]),
            epochs=epochs_encoder, batch_size=256, callbacks=[es], verbose=0,
        )
        z_ho_raw = m_emb.predict(scaled_fold["ho"], batch_size=256, verbose=0)
        z_te_raw = m_emb.predict(scaled_fold["test"], batch_size=256, verbose=0)

        if fold_i == 0:
            anchor_f_tr = f_tr
            anchor_emb_model = m_emb
            anchor_scaler = fold_scaler
            oof_emb_tr[f_ho] = z_ho_raw
            emb_te += z_te_raw / float(eff_folds)
        else:
            # Basis-Ausrichtung auf Fold 0 ausschließlich über gemeinsame In-Fold-Trainingsstudierende (disjunkt zu f_ho & te_idx!)
            shared_tr = np.intersect1d(anchor_f_tr, f_tr)
            X_shared_raw = X_seq_raw[tr_idx][shared_tr]

            X_sh_anchor = X_shared_raw.copy()
            vm_sh = X_sh_anchor[:, :, 0] != PADDING_VALUE
            X_sh_anchor[vm_sh] = anchor_scaler.transform(X_sh_anchor[vm_sh])

            X_sh_curr = X_shared_raw.copy()
            X_sh_curr[vm_sh] = fold_scaler.transform(X_sh_curr[vm_sh])

            z_ref_sh = anchor_emb_model.predict(X_sh_anchor, batch_size=256, verbose=0)
            z_src_sh = m_emb.predict(X_sh_curr, batch_size=256, verbose=0)
            W_align, b_align = _fit_affine_basis_alignment(z_src_sh, z_ref_sh, reg=1.0)

            oof_emb_tr[f_ho] = z_ho_raw @ W_align + b_align
            emb_te += (z_te_raw @ W_align + b_align) / float(eff_folds)

    # 3. Gepaarter 3-Wege-Vergleich auf identischen Test-Studierenden
    variants = {
        "tabular_only_16d": (X_tab_tr, X_tab_te),
        "embedding_only_64d": (oof_emb_tr, emb_te),
        "hybrid_concat_80d": (np.hstack([X_tab_tr, oof_emb_tr]), np.hstack([X_tab_te, emb_te])),
    }

    tr_grad_mask = (y_status[tr_idx] == 0) & (~np.isnan(y_grade[tr_idx]))
    te_grad_mask = (y_status[te_idx] == 0) & (~np.isnan(y_grade[te_idx]))

    comparison: Dict[str, Any] = {}
    for var_name, ( F_tr, F_te ) in variants.items():
        clf = _make_gbdt_classifier(seed=42)
        clf.fit(F_tr, y_status[tr_idx])
        probs_te = clf.predict_proba(F_te)
        preds_te = np.argmax(probs_te, axis=1)

        mc_eval = MulticlassEvaluator(
            base_dir=output_dir,
            model_name=f"landmark_{var_name}_status",
            class_names=CLASS_NAMES,
            mode=mode,
        )
        mc_m = mc_eval.evaluate_and_log(
            y_true=y_status[te_idx], y_pred=preds_te, y_prob_matrix=probs_te, mode=mode, temporal_type="flat"
        )

        reg = _make_gbdt_regressor(seed=42)
        reg.fit(F_tr[tr_grad_mask], y_grade[tr_idx][tr_grad_mask])
        preds_grade = reg.predict(F_te[te_grad_mask])

        reg_eval = RegressionEvaluator(
            base_dir=output_dir,
            model_name=f"landmark_{var_name}_grade",
            mode=mode,
        )
        reg_m = reg_eval.evaluate_and_log(
            y_true=y_grade[te_idx][te_grad_mask], y_pred=preds_grade, mode=mode, temporal_type="flat"
        )

        comparison[var_name] = {
            "feature_dim": int(F_tr.shape[1]),
            "status_accuracy": float(accuracy_score(y_status[te_idx], preds_te)),
            "status_macro_f1": mc_m.get("f1_macro", mc_m.get("macro_f1")),
            "status_roc_auc_ovr_macro": mc_m.get("roc_auc_ovr_macro"),
            "grad_r2": float(r2_score(y_grade[te_idx][te_grad_mask], preds_grade)),
            "grad_rmse": reg_m.get("rmse"),
            "grad_mae": reg_m.get("mae"),
        }

    hyb = comparison["hybrid_concat_80d"]
    emb_only = comparison["embedding_only_64d"]
    tab_only = comparison["tabular_only_16d"]
    metrics_out = {
        "gbdt_backend": GBDT_BACKEND,
        "mode": mode,
        "n_train_survivors": int(len(tr_idx)),
        "n_test_survivors": int(len(te_idx)),
        "train_test_student_overlap": overlap_count,
        "oof_folds": int(eff_folds),
        "embedding_dim": emb_dim,
        "tabular_dim": int(len(tab_cols)),
        "paired_variants": comparison,
        # Kompatibilitäts-Felder (echter Hybrid vs. Embedding vs. Tabular)
        "Landmark_Status_Accuracy": hyb["status_accuracy"],
        "Landmark_Status_Macro_F1": hyb["status_macro_f1"],
        "Landmark_Status_ROC_AUC_OVR": hyb["status_roc_auc_ovr_macro"],
        "Landmark_Grad_R2": hyb["grad_r2"],
        "Landmark_Grad_RMSE": hyb["grad_rmse"],
        "Landmark_Grad_MAE": hyb["grad_mae"],
        "delta_hybrid_vs_tabular_auc_ovr": (
            float(hyb["status_roc_auc_ovr_macro"] - tab_only["status_roc_auc_ovr_macro"])
            if hyb["status_roc_auc_ovr_macro"] is not None and tab_only["status_roc_auc_ovr_macro"] is not None
            else None
        ),
        "delta_hybrid_vs_tabular_r2": float(hyb["grad_r2"] - tab_only["grad_r2"]),
        "delta_embedding_vs_tabular_r2": float(emb_only["grad_r2"] - tab_only["grad_r2"]),
    }

    save_metrics("landmark_representation_learning", metrics_out, base_dir=output_dir, mode=mode, temporal_type="flat")
    return metrics_out


if __name__ == "__main__":
    main()
