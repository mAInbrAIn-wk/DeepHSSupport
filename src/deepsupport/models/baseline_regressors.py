"""
Landmark GPA Regression Baselines (Semester 1–2, t0=2) — Kanonischer Split & Einzel-JSON-Logging
===============================================================================================
Trainiert und loggt jedes Familie-1-Regressionsmodell einzeln über `RegressionEvaluator`
ohne Twin-JSON-Duplikate (`save_metrics` ohne `mode` entfernt):
  1. Ridge Regression
  2. Random Forest Regressor
  3. Support Vector Regression (SVR RBF)
  4. HistGradientBoostingRegressor
  5. XGBoost Regressor (falls installiert)
  6. Keras Multi-Layer Perceptron (MLP Regressor)
"""

import os
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import argparse
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*", category=UserWarning)
from typing import Dict, Any

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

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
from deepsupport.evaluation.metrics_logger import RegressionEvaluator, save_metrics

try:
    from xgboost import XGBRegressor
    HAS_XGBOOST = True
except Exception:
    HAS_XGBOOST = False


def build_and_train_mlp_regressor(input_dim: int, X_train, y_train, X_val, y_val, epochs: int = 100, batch_size: int = 64):
    tf.random.set_seed(42)
    model = Sequential([
        Dense(128, activation="relu", input_shape=(input_dim,)),
        LayerNormalization(),
        Dropout(0.2),
        Dense(64, activation="relu"),
        LayerNormalization(),
        Dropout(0.2),
        Dense(32, activation="relu"),
        LayerNormalization(),
        Dense(1, activation="linear"),
    ])

    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.001), loss="mse", metrics=["mae"])
    es = EarlyStopping(monitor="val_loss", patience=15, restore_best_weights=True)
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs, batch_size=batch_size,
        callbacks=[es], verbose=0,
    )
    return model, history


def run_regression_training(
    data_dir: Path = Path("src/output_dl"),
    graduates_only: bool = True,
    mode: str = "standard",
    epochs: int = 80,
    batch_size: int = 64,
    output_dir: Path = None,
    include_svr: bool = True,
    include_mlp: bool = True,
    **kwargs,
) -> Dict[str, Any]:
    print("\n" + "=" * 74)
    print(f"   LANDMARK ABSCHLUSSNOTEN-REGRESSION (graduates_only={graduates_only}, mode={mode})")
    print("=" * 74)

    base_dir = Path(output_dir) if output_dir is not None else Path(data_dir)
    df_lm, feature_cols, _, _ = fb.build_landmark_dataset(
        data_dir, t0=2, mode=mode, target="abschlussnote", target_type="continuous", graduates_only=graduates_only
    )
    df_lm = df_lm.reset_index(drop=True)
    y = df_lm["abschlussnote"].values.astype(float)

    # Kanonischer Studierenden-Split (gefiltert auf Absolventen innerhalb jedes Splits)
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

    models: Dict[str, Any] = {
        "Ridge Regression": ("landmark_ridge_regression", Ridge(alpha=1.0)),
        "Random Forest Regressor": ("landmark_rf_regressor", RandomForestRegressor(n_estimators=150, random_state=42, n_jobs=-1)),
        "HistGradientBoosting Regressor": ("landmark_hist_gbdt_regressor", HistGradientBoostingRegressor(max_iter=150, max_depth=5, learning_rate=0.08, random_state=42)),
    }
    if include_svr:
        models["SVR (RBF)"] = ("landmark_svr_rbf", SVR(C=1.0, epsilon=0.1))
    if HAS_XGBOOST:
        models["XGBoost Regressor"] = (
            "landmark_xgboost_regressor",
            XGBRegressor(n_estimators=150, max_depth=5, learning_rate=0.08, subsample=0.85, colsample_bytree=0.85, random_state=42, n_jobs=-1),
        )

    results: Dict[str, Any] = {}
    for display_name, (slug, reg) in models.items():
        print(f"\nTrainiere {display_name} ...")
        t0_fit = time.time()
        reg.fit(X_train, y_train)
        fit_s = time.time() - t0_fit

        y_pred = reg.predict(X_test)
        ev_r = RegressionEvaluator(base_dir=base_dir, model_name=slug, mode=mode)
        logged = ev_r.evaluate_and_log(y_true=y_test, y_pred=y_pred, model=reg, mode=mode, temporal_type="flat", fit_time_s=fit_s)
        results[display_name] = {
            "mse": logged.get("mse"),
            "rmse": logged.get("rmse"),
            "mae": logged.get("mae"),
            "r2": logged.get("r2"),
        }

    if HAS_TENSORFLOW and include_mlp:
        print("\nTrainiere Keras MLP Regressor ...")
        t0_mlp = time.time()
        mlp_model, mlp_history = build_and_train_mlp_regressor(
            X_train.shape[1], X_train, y_train, X_val, y_val, epochs=epochs, batch_size=batch_size
        )
        fit_mlp = time.time() - t0_mlp
        mlp_preds = mlp_model.predict(X_test, verbose=0).flatten()

        evaluator = RegressionEvaluator(base_dir=base_dir, model_name="mlp_regression", mode=mode)
        logged_mlp = evaluator.evaluate_and_log(
            y_true=y_test,
            y_pred=mlp_preds,
            history=mlp_history.history if hasattr(mlp_history, "history") else mlp_history,
            model=mlp_model,
            mode=mode,
            temporal_type="flat",
            fit_time_s=fit_mlp,
            extra_metrics={"classical_baselines": results},
        )
        results["Keras MLP Regressor"] = {
            "mse": logged_mlp.get("mse"),
            "rmse": logged_mlp.get("rmse"),
            "mae": logged_mlp.get("mae"),
            "r2": logged_mlp.get("r2"),
        }
    else:
        print("\n[INFO] Überspringe Keras MLP Regressor (TensorFlow nicht installiert oder deaktiviert).")

    save_metrics("landmark_regression_summary", results, base_dir=base_dir, mode=mode, temporal_type="flat")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Landmark GPA Regression")
    parser.add_argument("--data_dir", type=str, default="src/output_dl")
    parser.add_argument("--output_dir", type=str, default=None)
    parser.add_argument("--graduates_only", action="store_true", default=True)
    parser.add_argument("--mode", type=str, default="standard")
    parser.add_argument("--epochs", type=int, default=50)
    args = parser.parse_args()

    run_regression_training(
        Path(args.data_dir),
        graduates_only=args.graduates_only,
        mode=args.mode,
        epochs=args.epochs,
        output_dir=Path(args.output_dir) if args.output_dir else None,
    )
