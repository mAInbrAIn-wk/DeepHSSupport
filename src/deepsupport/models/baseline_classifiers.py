"""
Landmark Classification Baselines (Semester 1–2, t0=2) — Kanonischer Split & Einzel-JSON-Logging
================================================================================================
Trainiert und loggt jedes Familie-1-Klassifikationsmodell einzeln über die standardisierten
OOP-Evaluatoren (`SurvivalEvaluator` für binären Dropout, `MulticlassEvaluator` für 4-Klassen-Status)
ohne Twin-JSON-Duplikate:
  1. Logistic Regression
  2. Naive Bayes (GaussianNB)
  3. Random Forest Classifier
  4. Support Vector Machine (RBF)
  5. HistGradientBoostingClassifier
  6. XGBoost Classifier (falls installiert)
  7. Keras Multi-Layer Perceptron (MLP)
"""

import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import argparse
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*", category=UserWarning)
from typing import Dict, Any, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, brier_score_loss, f1_score, roc_auc_score
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.svm import SVC

try:
    import tensorflow as tf
    from tensorflow.keras.callbacks import EarlyStopping
    from tensorflow.keras.layers import Dense, Dropout, LayerNormalization
    from tensorflow.keras.models import Sequential
    HAS_TENSORFLOW = True
except Exception:
    HAS_TENSORFLOW = False

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import deepsupport.data_engine.feature_builder as fb
from deepsupport.evaluation.metrics_logger import MulticlassEvaluator, SurvivalEvaluator, save_metrics

try:
    from xgboost import XGBClassifier
    HAS_XGBOOST = True
except Exception:
    HAS_XGBOOST = False


def build_and_train_mlp(input_dim: int, num_classes: int, X_train, y_train, X_val, y_val, epochs: int = 100, batch_size: int = 64):
    tf.random.set_seed(42)
    model = Sequential([
        Dense(128, activation="relu", input_shape=(input_dim,)),
        LayerNormalization(),
        Dropout(0.3),
        Dense(64, activation="relu"),
        LayerNormalization(),
        Dropout(0.2),
        Dense(32, activation="relu"),
        LayerNormalization(),
        Dense(1 if num_classes == 2 else num_classes, activation="sigmoid" if num_classes == 2 else "softmax"),
    ])

    loss = "binary_crossentropy" if num_classes == 2 else "sparse_categorical_crossentropy"
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.001), loss=loss, metrics=["accuracy"])

    es = EarlyStopping(monitor="val_loss", patience=15, restore_best_weights=True)
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs, batch_size=batch_size,
        callbacks=[es], verbose=0,
    )
    return model, history


def run_baseline_training(
    data_dir: Path = Path("src/output_dl"),
    binary_target: bool = True,
    mode: str = "standard",
    epochs: int = 80,
    batch_size: int = 64,
    output_dir: Path = None,
    include_svm: bool = True,
    include_mlp: bool = True,
    **kwargs,
) -> Dict[str, Any]:
    print("\n" + "=" * 74)
    print(f"   LANDMARK CLASSIFICATION BASELINES (binary={binary_target}, mode={mode})")
    print("=" * 74)

    base_dir = Path(output_dir) if output_dir is not None else Path(data_dir)
    target_name = "dropout" if binary_target else "status"
    target_type = "binary" if binary_target else "multiclass"

    df_lm, feature_cols, _, _ = fb.build_landmark_dataset(
        data_dir, t0=2, mode=mode, target=target_name, target_type=target_type
    )
    df_lm = df_lm.reset_index(drop=True)

    if binary_target:
        y = df_lm["is_dropout"].values.astype(int)
        class_names = ["absolviert", "abgebrochen"]
        num_classes = 2
    else:
        le = LabelEncoder()
        y = le.fit_transform(df_lm["status"].astype(str))
        class_names = [str(c) for c in le.classes_]
        num_classes = len(class_names)

    # Kanonischer Studierenden-Split (identisch über alle Modellfamilien)
    tr_ids, va_ids, te_ids = fb.get_canonical_student_splits(data_dir, seed=42)
    sids = df_lm["studierenden_id"].values
    tr_idx = np.where(np.isin(sids, tr_ids))[0]
    va_idx = np.where(np.isin(sids, va_ids))[0]
    te_idx = np.where(np.isin(sids, te_ids))[0]

    imputer = SimpleImputer(strategy="median")
    scaler = StandardScaler()
    X_train = scaler.fit_transform(imputer.fit_transform(df_lm.loc[tr_idx, feature_cols]))
    X_val = scaler.transform(imputer.transform(df_lm.loc[va_idx, feature_cols]))
    X_test = scaler.transform(imputer.transform(df_lm.loc[te_idx, feature_cols]))
    y_train, y_val, y_test = y[tr_idx], y[va_idx], y[te_idx]
    t_test = df_lm.loc[te_idx, "studiendauer_semester"].values

    models: Dict[str, Tuple[str, Any]] = {
        "Logistic Regression": ("landmark_logreg", LogisticRegression(max_iter=1000, random_state=42)),
        "Naive Bayes": ("landmark_naive_bayes", GaussianNB()),
        "Random Forest": ("landmark_random_forest", RandomForestClassifier(n_estimators=150, random_state=42, n_jobs=-1)),
        "HistGradientBoosting": ("landmark_hist_gbdt", HistGradientBoostingClassifier(max_iter=150, max_depth=5, learning_rate=0.08, random_state=42)),
    }
    if include_svm:
        models["SVM (RBF)"] = ("landmark_svm_rbf", SVC(probability=True, random_state=42))
    if HAS_XGBOOST:
        models["XGBoost"] = (
            "landmark_xgboost",
            XGBClassifier(
                n_estimators=150, max_depth=5, learning_rate=0.08,
                subsample=0.85, colsample_bytree=0.85, random_state=42,
                eval_metric="logloss" if binary_target else "mlogloss", n_jobs=-1,
            ),
        )

    results: Dict[str, Any] = {}
    task_suffix = "" if binary_target else "_multiclass"

    for display_name, (slug, clf) in models.items():
        print(f"\nTrainiere {display_name} ...")
        t0_fit = time.time()
        clf.fit(X_train, y_train)
        fit_s = time.time() - t0_fit

        probs = clf.predict_proba(X_test)
        y_pred = np.argmax(probs, axis=1)
        acc = float(accuracy_score(y_test, y_pred))
        f1_w = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))

        if binary_target:
            y_proba = probs[:, 1]
            ev = SurvivalEvaluator(base_dir=base_dir, model_name=f"{slug}{task_suffix}", mode=mode)
            logged = ev.evaluate_and_log(
                y_true=y_test, y_prob=y_proba, t_stop=t_test,
                model=clf, mode=mode, temporal_type="flat", fit_time_s=fit_s,
                extra_metrics={"accuracy": acc, "f1_weighted": f1_w},
            )
            results[display_name] = {
                "accuracy": acc,
                "f1_weighted": f1_w,
                "roc_auc": logged.get("roc_auc"),
                "pr_auc": logged.get("pr_auc_dropout"),
                "brier": logged.get("brier_score"),
                "brier_skill_score": logged.get("brier_skill_score"),
            }
        else:
            ev_mc = MulticlassEvaluator(base_dir=base_dir, model_name=f"{slug}{task_suffix}", class_names=class_names, mode=mode)
            logged = ev_mc.evaluate_and_log(
                y_true=y_test, y_pred=y_pred, y_prob_matrix=probs,
                class_names=class_names, model=clf, mode=mode, temporal_type="flat", fit_time_s=fit_s,
            )
            results[display_name] = {
                "accuracy": acc,
                "f1_weighted": f1_w,
                "macro_f1": logged.get("macro_f1"),
                "roc_auc_ovr_macro": logged.get("roc_auc_ovr_macro"),
                "roc_auc": None,
                "pr_auc": None,
                "brier": None,
            }

    # Keras MLP (falls TensorFlow verfügbar und aktiviert)
    if HAS_TENSORFLOW and include_mlp:
        print("\nTrainiere Keras MLP ...")
        t0_mlp = time.time()
        mlp_model, mlp_history = build_and_train_mlp(
            X_train.shape[1], num_classes, X_train, y_train, X_val, y_val, epochs=epochs, batch_size=batch_size
        )
        fit_mlp = time.time() - t0_mlp

        if binary_target:
            mlp_probs = mlp_model.predict(X_test, verbose=0).flatten()
            mlp_pred = (mlp_probs >= 0.5).astype(int)
            acc_mlp = float(accuracy_score(y_test, mlp_pred))
            f1_mlp = float(f1_score(y_test, mlp_pred, average="weighted", zero_division=0))
            evaluator = SurvivalEvaluator(base_dir=base_dir, model_name="mlp_baseline", mode=mode)
            logged_mlp = evaluator.evaluate_and_log(
                y_true=y_test,
                y_prob=mlp_probs,
                t_stop=t_test,
                model=mlp_model,
                history=mlp_history.history if hasattr(mlp_history, "history") else mlp_history,
                mode=mode,
                temporal_type="flat",
                fit_time_s=fit_mlp,
                extra_metrics={"classical_baselines": results, "accuracy": acc_mlp, "f1_weighted": f1_mlp},
            )
            results["Keras MLP"] = {
                "accuracy": acc_mlp,
                "f1_weighted": f1_mlp,
                "roc_auc": logged_mlp.get("roc_auc"),
                "pr_auc": logged_mlp.get("pr_auc_dropout"),
                "brier": logged_mlp.get("brier_score"),
                "brier_skill_score": logged_mlp.get("brier_skill_score"),
            }
        else:
            mlp_probs = mlp_model.predict(X_test, verbose=0)
            mlp_pred = np.argmax(mlp_probs, axis=1)
            acc_mlp = float(accuracy_score(y_test, mlp_pred))
            f1_mlp = float(f1_score(y_test, mlp_pred, average="weighted", zero_division=0))
            evaluator = MulticlassEvaluator(base_dir=base_dir, model_name="mlp_multiclass_baseline", class_names=class_names, mode=mode)
            logged_mlp = evaluator.evaluate_and_log(
                y_true=y_test,
                y_pred=mlp_pred,
                y_prob_matrix=mlp_probs,
                class_names=class_names,
                keras_model=mlp_model,
                history=mlp_history.history if hasattr(mlp_history, "history") else mlp_history,
                mode=mode,
                temporal_type="flat",
                fit_time_s=fit_mlp,
                extra_metrics={"classical_baselines": results},
            )
            results["Keras MLP"] = {
                "accuracy": acc_mlp,
                "f1_weighted": f1_mlp,
                "macro_f1": logged_mlp.get("macro_f1"),
                "roc_auc_ovr_macro": logged_mlp.get("roc_auc_ovr_macro"),
                "roc_auc": None,
                "pr_auc": None,
                "brier": None,
            }
    else:
        print("\n[INFO] Überspringe Keras MLP (TensorFlow nicht installiert oder deaktiviert).")

    summary_name = "landmark_baselines_summary" if binary_target else "landmark_multiclass_summary"
    save_metrics(summary_name, results, base_dir=base_dir, mode=mode, temporal_type="flat")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Landmark Classification Baselines")
    parser.add_argument("--data_dir", type=str, default="src/output_dl")
    parser.add_argument("--output_dir", type=str, default=None)
    parser.add_argument("--multiclass", action="store_true", help="Trainiert 4-Klassen-Status statt Binär-Dropout")
    parser.add_argument("--mode", type=str, default="standard")
    parser.add_argument("--epochs", type=int, default=50)
    args = parser.parse_args()

    run_baseline_training(
        Path(args.data_dir),
        binary_target=not args.multiclass,
        mode=args.mode,
        epochs=args.epochs,
        output_dir=Path(args.output_dir) if args.output_dir else None,
    )
