"""
Exam-Level Causal Transformer Survival Model (DTL Hazard auf Prüfungsebene)
=============================================================================
Transformer-Modell mit Kausalem Attention-Masking auf Ebene der einzelnen Prüfungen.
Verfolgt die Trajektorie von Prüfung zu Prüfung und berechnet die bedingte Hazard Rate h(k).

Unterstützt über feature_builder.py:
- Alle Modi (standard, gradeblind, blind, oracle, realistic)
- Temporale Modi (temporal='prev' oder 'cum')
"""

import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import sys
import argparse
from pathlib import Path
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, brier_score_loss, average_precision_score

import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense, Dropout, LayerNormalization, MultiHeadAttention, TimeDistributed, Masking
import tensorflow.keras.backend as K

# Import metrics_logger and feature_builder
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from deepsupport.models.semester_gru import masked_binary_crossentropy, PADDING_VALUE
from deepsupport.models.semester_transformer import PositionalEncoding
from deepsupport.evaluation.metrics_logger import save_metrics, save_keras_model, plot_learning_curve, plot_roc_curve, plot_pr_curve, SurvivalEvaluator
import deepsupport.data_engine.feature_builder as fb


def build_exam_causal_transformer(max_exams: int = 40, num_features: int = 10, d_model: int = 64, num_heads: int = 4, **kwargs) -> Model:
    if 'seq_len' in kwargs:
        max_exams = kwargs['seq_len']
    if 'n_features' in kwargs:
        num_features = kwargs['n_features']
    inputs = Input(shape=(max_exams, num_features))
    masked_inputs = Masking(mask_value=PADDING_VALUE)(inputs)

    x = TimeDistributed(Dense(d_model, activation='relu'))(masked_inputs)
    x = PositionalEncoding(max_exams, d_model)(x)
    x = LayerNormalization()(x)

    # Block 1 (kombiniert automatisch Padding-Maske aus Masking mit use_causal_mask=True)
    attn_out1 = MultiHeadAttention(num_heads=num_heads, key_dim=d_model // num_heads)(
        query=x, value=x, key=x, use_causal_mask=True
    )
    x1 = LayerNormalization()(x + Dropout(0.1)(attn_out1))
    ff_out1 = TimeDistributed(Dense(d_model, activation='relu'))(x1)
    x1 = LayerNormalization()(x1 + Dropout(0.1)(ff_out1))

    # Block 2
    attn_out2 = MultiHeadAttention(num_heads=num_heads, key_dim=d_model // num_heads)(
        query=x1, value=x1, key=x1, use_causal_mask=True
    )
    x2 = LayerNormalization()(x1 + Dropout(0.1)(attn_out2))
    ff_out2 = TimeDistributed(Dense(d_model, activation='relu'))(x2)
    x2 = LayerNormalization()(x2 + Dropout(0.1)(ff_out2))

    time_dense = TimeDistributed(Dense(32, activation='relu'))(x2)
    time_dense = TimeDistributed(LayerNormalization())(time_dense)
    outputs = TimeDistributed(Dense(1, activation='sigmoid'))(time_dense)

    model = Model(inputs=inputs, outputs=outputs, name="exam_causal_transformer")
    model.compile(optimizer=tf.keras.optimizers.Adam(0.003), loss=masked_binary_crossentropy)
    return model


build_exam_transformer = build_exam_causal_transformer


def train_transformer_exam_survival(data_dir: Path = Path('src/output_dl'),
                                   output_dir: Path = None,
                                   max_exams: int = 40,
                                   temporal: str = 'prev',
                                   mode: str = 'standard',
                                   epochs: int = 25,
                                   batch_size: int = 256):
    print("\n" + "=" * 74)
    print(f"   CAUSAL EXAM TRANSFORMER SURVIVAL (temporal={temporal}, mode={mode})")
    print("=" * 74)

    studis, X_seq, y_seq, studi_events, feature_names, _ = fb.build_exam_sequence_tensor(
        data_dir, max_exams=max_exams, mode=mode, temporal=temporal
    )

    n_samples, n_timesteps, n_features = X_seq.shape
    print(f"Dataset: Shape={X_seq.shape} ({n_features} Features pro Prüfung)")

    # Kanonischer 3-Way Student Split
    tr_ids, va_ids, te_ids = fb.get_canonical_student_splits(data_dir, seed=42)
    train_idx = np.where(np.isin(studis, tr_ids))[0]
    val_idx = np.where(np.isin(studis, va_ids))[0]
    test_idx = np.where(np.isin(studis, te_ids))[0]

    y_train = y_seq[train_idx].copy()
    y_val = y_seq[val_idx].copy()
    y_test = y_seq[test_idx].copy()

    # Zentralisierte 3D-Skalierung
    scaled_splits, scaler = fb.scale_3d_sequences(
        {"train": X_seq[train_idx], "val": X_seq[val_idx], "test": X_seq[test_idx]},
        fit_key="train",
        padding_value=PADDING_VALUE,
    )
    X_train, X_val, X_test = scaled_splits["train"], scaled_splits["val"], scaled_splits["test"]
    test_mask = X_test[:, :, 0] != PADDING_VALUE

    # Modell
    tf.random.set_seed(42)
    model = build_exam_causal_transformer(n_timesteps, n_features, d_model=64, num_heads=4)
    es = tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=8, restore_best_weights=True)

    print(f"\nTrainiere Exam-Transformer ({epochs} Epochen, Batch-Size {batch_size})...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs, batch_size=batch_size,
        callbacks=[es], verbose=0
    )

    # Evaluation
    test_preds = model.predict(X_test, verbose=0)

    y_test_flat = y_test[test_mask].flatten()
    preds_flat = test_preds[test_mask].flatten()

    auc = float(roc_auc_score(y_test_flat, preds_flat))
    pr_auc = float(average_precision_score(y_test_flat, preds_flat))
    brier = float(brier_score_loss(y_test_flat, preds_flat))

    test_student_events = (studi_events[test_idx] == 1).astype(int)
    mean_step_hazard = np.zeros(len(test_idx))
    surv_probs = np.ones(len(test_idx))
    for i in range(len(test_idx)):
        s_len = int(np.sum(test_mask[i]))
        if s_len > 0:
            h_k = np.clip(test_preds[i, :s_len, 0], 1e-6, 1.0 - 1e-6)
            mean_step_hazard[i] = float(np.mean(h_k))
            surv_probs[i] = float(np.prod(1.0 - h_k))
    student_auc = float(roc_auc_score(test_student_events, mean_step_hazard))
    student_cum_realized_auc = float(roc_auc_score(test_student_events, 1.0 - surv_probs))

    print("\n" + "=" * 74)
    print("   ERGEBNISSE CAUSAL EXAM TRANSFORMER SURVIVAL (TEST-SET)")
    print("=" * 74)
    print(f"  • Prüfungs ROC-AUC     : {auc:.4f}")
    print(f"  • Prüfungs PR-AUC      : {pr_auc:.4f}")
    print(f"  • Brier Score          : {brier:.4f}")
    print(f"  • Studierenden ROC-AUC : {student_auc:.4f}")
    print("=" * 74)

    # Logging (ohne Twin-JSONs)
    base_dir = Path(output_dir) if output_dir is not None else Path(data_dir)
    model_name = "transformer_exam_survival"

    evaluator = SurvivalEvaluator(base_dir=base_dir, model_name=model_name)
    evaluator.evaluate_and_log(
        y_true=y_test_flat,
        y_prob=preds_flat,
        history=history.history,
        model=model,
        mode=mode,
        temporal_type=temporal,
        extra_metrics={
            "roc_auc_student": student_auc,
            "roc_auc_student_cum_realized": student_cum_realized_auc,
            "n_parameters": int(model.count_params()),
        },
    )
    save_keras_model(model, f"{model_name}_{temporal}_{mode}", base_dir)

    print(f"[OK] Training und Logging für {model_name} abgeschlossen.")
    return model, scaler


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Exam-Level Causal Transformer Survival")
    parser.add_argument('--data_dir', type=str, default='src/output_dl')
    parser.add_argument('--temporal', type=str, default='prev', choices=['prev', 'cum'])
    parser.add_argument('--mode', type=str, default='standard')
    parser.add_argument('--epochs', type=int, default=20)
    parser.add_argument('--batch_size', type=int, default=256)
    args = parser.parse_args()

    train_transformer_exam_survival(
        data_dir=Path(args.data_dir),
        temporal=args.temporal,
        mode=args.mode,
        epochs=args.epochs,
        batch_size=args.batch_size
    )
