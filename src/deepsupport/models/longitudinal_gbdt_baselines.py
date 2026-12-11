"""
Nichtlineare Tabellarische Längsschnitt-Baselines (GBDT: HistGradientBoosting & XGBoost)
========================================================================================
Schließt die zentrale systematische Vergleichslücke in den Längsschnitt-Familien 2, 3 und 4:
Erlaubt auf exakt identischem kanonischem Studierenden-Split und identischem Feature-Stand
die saubere 3-Stufen-Trennung:
    Linear (Cox / Ridge)  vs.  Nichtlinear-Tabellarisch (GBDT)  vs.  Echte Sequenz (GRU / Transformer)

Abgedeckte Familien:
  - Familie 2 (Semester-Panel Discrete-Time Hazard): `semester_panel_hist_gbdt`, `semester_panel_xgboost`
  - Familie 3 (Exam-Panel Discrete-Time Hazard):     `exam_panel_hist_gbdt`, `exam_panel_xgboost`
  - Familie 4 (Next-Exam Dual-Task: Note + Pass):    `next_exam_hist_gbdt`, `next_exam_xgboost`
    (mit Summary-Features der bisherigen Historie + Kontext k+1 sowie 1/K_i-Gewichtung!)
"""

from __future__ import annotations

import argparse
import gc
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*", category=UserWarning)
from typing import Any, Dict, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import roc_auc_score

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import deepsupport.data_engine.feature_builder as fb
from deepsupport.evaluation.metrics_logger import DualHeadEvaluator, SurvivalEvaluator, save_metrics

try:
    from xgboost import XGBClassifier, XGBRegressor
    HAS_XGBOOST = True
except Exception:
    HAS_XGBOOST = False


def _student_cumulative_hazard_auc(
    panel_test: pd.DataFrame,
    step_hazards: np.ndarray,
) -> float:
    """Berechnet den verweildauerbereinigten mittleren Schritt-Hazard pro Student und dessen ROC-AUC."""
    df_tmp = pd.DataFrame({
        "sid": panel_test["studierenden_id"].values,
        "is_drop": panel_test["is_dropout"].values.astype(int),
        "h": np.clip(step_hazards, 1e-6, 1.0 - 1e-6),
    })
    agg = df_tmp.groupby("sid", sort=False).agg(is_drop=("is_drop", "first"), mean_h=("h", "mean"))
    if len(np.unique(agg["is_drop"].values)) < 2:
        return 0.5
    return float(roc_auc_score(agg["is_drop"].values, agg["mean_h"].values))


def run_panel_gbdt_baselines(
    data_dir: Path,
    output_dir: Optional[Path] = None,
    panel_type: str = "semester",  # "semester" (F2) oder "exam" (F3)
    mode: str = "standard",
    temporal: str = "prev",
    seed: int = 42,
) -> Dict[str, Any]:
    """Trainiert HistGradientBoosting (und XGBoost) als Discrete-Time Hazard Modelle auf F2 / F3."""
    base_dir = Path(output_dir) if output_dir is not None else Path(data_dir)
    if panel_type == "semester":
        panel_df, feature_cols, target_col, _ = fb.build_semester_panel_df(data_dir, mode=mode, temporal=temporal)
        time_col = "t_stop"
    else:
        panel_df, feature_cols, target_col, _ = fb.build_exam_panel_df(data_dir, mode=mode, temporal=temporal)
        time_col = "t_stop"

    # Zeitindex explizit als Feature aufnehmen (analog zum Baseline-Hazard h_0(t) in Logistic Hazard!)
    feat_with_time = list(feature_cols) + ([time_col] if time_col not in feature_cols else [])

    tr_ids, _, te_ids = fb.get_canonical_student_splits(data_dir, seed=seed)
    tr_mask = panel_df["studierenden_id"].isin(tr_ids).values
    te_mask = panel_df["studierenden_id"].isin(te_ids).values

    imp = SimpleImputer(strategy="median")
    X_tr = imp.fit_transform(panel_df.loc[tr_mask, feat_with_time].values)
    X_te = imp.transform(panel_df.loc[te_mask, feat_with_time].values)
    y_tr = panel_df.loc[tr_mask, target_col].values.astype(int)
    y_te = panel_df.loc[te_mask, target_col].values.astype(int)
    t_te = panel_df.loc[te_mask, time_col].values
    panel_te = panel_df.loc[te_mask]

    estimators: Dict[str, Any] = {
        f"{panel_type}_panel_hist_gbdt": HistGradientBoostingClassifier(
            max_iter=200, max_depth=6, learning_rate=0.06, random_state=seed
        ),
    }
    if HAS_XGBOOST:
        estimators[f"{panel_type}_panel_xgboost"] = XGBClassifier(
            n_estimators=200, max_depth=6, learning_rate=0.06,
            subsample=0.85, colsample_bytree=0.85, random_state=seed,
            eval_metric="logloss", tree_method="hist", n_jobs=-1,
        )

    out: Dict[str, Any] = {}
    for slug, clf in estimators.items():
        t0 = time.time()
        clf.fit(X_tr, y_tr)
        fit_s = time.time() - t0
        p_te = clf.predict_proba(X_te)[:, 1]
        stud_auc = _student_cumulative_hazard_auc(panel_te, p_te)

        ev = SurvivalEvaluator(base_dir=base_dir, model_name=slug, mode=mode, temporal=temporal)
        m = ev.evaluate_and_log(
            y_true=y_te,
            y_prob=p_te,
            t_stop=t_te,
            model=clf,
            mode=mode,
            temporal_type=temporal,
            fit_time_s=fit_s,
            extra_metrics={"roc_auc_student": stud_auc, "panel_type": panel_type},
        )
        out[slug] = m
    return out


def _summarize_3d_exam_history(
    X_hist: np.ndarray,
    padding_value: float = fb.PADDING_VALUE,
    chunk_size: int = 50000,
) -> np.ndarray:
    """
    Komprimiert die gepaddete 3D-Prüfungshistorie (N, L, F) in Chunks mit voller
    float64-Summen- und Varianzakkumulation in tabellarische Suffizienz-Statistiken
    für Familie 4: [n_prev_exams, mean_all, std_all, min_all, max_all, last_exam].
    Vermeidet unnötige Multi-GB-Gesamtkopien bei identischer numerischer Präzision.
    """
    n_total, seq_len, n_feat = X_hist.shape
    out_dim = 1 + 5 * n_feat
    out = np.empty((n_total, out_dim), dtype=np.float32)
    pos_inf_f64 = np.float64(np.inf)
    neg_inf_f64 = np.float64(-np.inf)

    for start in range(0, n_total, chunk_size):
        end = min(start + chunk_size, n_total)
        xh = np.asarray(X_hist[start:end], dtype=np.float64)
        valid = xh[:, :, 0] != padding_value
        lengths = np.maximum(valid.sum(axis=1, keepdims=True), 1).astype(np.float64)
        mask3 = valid[:, :, None]

        safe = np.where(mask3, xh, 0.0)
        mean_v = safe.sum(axis=1, dtype=np.float64) / lengths
        diff = xh - mean_v[:, None, :]
        diff_sq = np.where(mask3, diff * diff, 0.0)
        std_v = np.sqrt(diff_sq.sum(axis=1, dtype=np.float64) / lengths)

        inf_pos = np.where(mask3, xh, pos_inf_f64).min(axis=1)
        inf_neg = np.where(mask3, xh, neg_inf_f64).max(axis=1)
        min_v = np.where(np.isinf(inf_pos), 0.0, inf_pos)
        max_v = np.where(np.isinf(inf_neg), 0.0, inf_neg)

        last_idx = np.clip(valid.sum(axis=1) - 1, 0, seq_len - 1)
        last_v = safe[np.arange(end - start), last_idx, :]

        out[start:end] = np.hstack([lengths, mean_v, std_v, min_v, max_v, last_v]).astype(np.float32)

    return out


def run_next_exam_gbdt_baselines(
    data_dir: Path,
    output_dir: Optional[Path] = None,
    mode: str = "standard",
    temporal: str = "prev",
    max_history_len: int = 30,
    seed: int = 42,
) -> Dict[str, Any]:
    """Trainiert GBDT-Regressoren & -Klassifikatoren auf Familie 4 (Next-Exam) inkl. 1/K_i-Gewichtung."""
    base_dir = Path(output_dir) if output_dir is not None else Path(data_dir)
    X_hist, X_ctx, y_grade, y_pass, student_ids = fb.prepare_next_exam_dataset(
        data_dir, max_history_len=max_history_len, mode=mode, temporal=temporal
    )
    hist_summary = _summarize_3d_exam_history(X_hist)
    del X_hist
    X_tab = np.hstack([hist_summary, np.asarray(X_ctx, dtype=np.float32)])
    del hist_summary, X_ctx
    gc.collect()

    # Inverse Klausuranzahl-Gewichtung 1 / K_i pro Student (verhindert Dominanz von Langzeitstudierenden)
    _, inv_idx, counts = np.unique(student_ids, return_inverse=True, return_counts=True)
    sample_weights = (1.0 / np.maximum(counts[inv_idx], 1)).astype(np.float32)
    sample_weights *= len(sample_weights) / np.sum(sample_weights)

    tr_ids, _, te_ids = fb.get_canonical_student_splits(data_dir, seed=seed)
    sid_index = pd.Index(student_ids)
    tr_mask = sid_index.isin(tr_ids)
    te_mask = sid_index.isin(te_ids)

    X_tr, X_te = X_tab[tr_mask], X_tab[te_mask]
    yg_tr, yg_te = y_grade[tr_mask], y_grade[te_mask]
    yp_tr, yp_te = y_pass[tr_mask].astype(int), y_pass[te_mask].astype(int)
    w_tr, w_te = sample_weights[tr_mask], sample_weights[te_mask]

    specs: Dict[str, Tuple[Any, Any]] = {
        "next_exam_hist_gbdt": (
            HistGradientBoostingRegressor(max_iter=200, max_depth=6, learning_rate=0.06, random_state=seed),
            HistGradientBoostingClassifier(max_iter=200, max_depth=6, learning_rate=0.06, random_state=seed),
        ),
    }
    if HAS_XGBOOST:
        specs["next_exam_xgboost"] = (
            XGBRegressor(
                n_estimators=200, max_depth=6, learning_rate=0.06,
                subsample=0.85, colsample_bytree=0.85, random_state=seed, tree_method="hist", n_jobs=-1,
            ),
            XGBClassifier(
                n_estimators=200, max_depth=6, learning_rate=0.06,
                subsample=0.85, colsample_bytree=0.85, random_state=seed, eval_metric="logloss", tree_method="hist", n_jobs=-1,
            ),
        )

    out: Dict[str, Any] = {}
    for slug, (reg, clf) in specs.items():
        t0 = time.time()
        reg.fit(X_tr, yg_tr, sample_weight=w_tr)
        clf.fit(X_tr, yp_tr, sample_weight=w_tr)
        fit_s = time.time() - t0

        pred_g = reg.predict(X_te)
        prob_p = clf.predict_proba(X_te)[:, 1]

        # Student-gewichtetes R2 zusätzlich zur ungewichteten Klausur-Metrik loggen
        ss_res_w = float(np.sum(w_te * (yg_te - pred_g) ** 2))
        yg_mean_w = float(np.average(yg_te, weights=w_te))
        ss_tot_w = float(np.sum(w_te * (yg_te - yg_mean_w) ** 2))
        r2_student_weighted = float(1.0 - ss_res_w / max(ss_tot_w, 1e-9))

        ev = DualHeadEvaluator(base_dir=base_dir, model_name=slug, mode=mode, temporal=temporal)
        m = ev.evaluate_and_log(
            y_grade_true=yg_te,
            y_grade_pred=pred_g,
            y_pass_true=yp_te,
            y_pass_prob=prob_p,
            model={"grade_regressor": reg, "pass_classifier": clf},
            mode=mode,
            temporal_type=temporal,
            fit_time_s=fit_s,
            extra_metrics={"grade_r2_student_weighted": r2_student_weighted},
        )
        out[slug] = m
    return out


def run_all_longitudinal_gbdt_baselines(
    data_dir: Path,
    output_dir: Optional[Path] = None,
    mode: str = "standard",
    temporal: str = "prev",
    seed: int = 42,
) -> Dict[str, Any]:
    """Führt alle Längsschnitt-GBDT-Baselines (F2, F3, F4) in einem Durchlauf aus."""
    base_dir = Path(output_dir) if output_dir is not None else Path(data_dir)
    summary = {
        "semester_panel": run_panel_gbdt_baselines(data_dir, base_dir, "semester", mode=mode, temporal=temporal, seed=seed),
        "exam_panel": run_panel_gbdt_baselines(data_dir, base_dir, "exam", mode=mode, temporal=temporal, seed=seed),
        "next_exam": run_next_exam_gbdt_baselines(data_dir, base_dir, mode=mode, temporal=temporal, seed=seed),
    }
    save_metrics("longitudinal_gbdt_summary", summary, base_dir=base_dir, mode=mode, temporal_type=temporal)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Longitudinal GBDT Baselines (Families 2, 3, 4)")
    parser.add_argument("--data_dir", type=str, default="data_v5_grid/S01_baseline/universe_A")
    parser.add_argument("--output_dir", type=str, default=None)
    parser.add_argument("--mode", type=str, default="standard")
    parser.add_argument("--temporal", type=str, default="prev")
    args = parser.parse_args()

    run_all_longitudinal_gbdt_baselines(
        Path(args.data_dir),
        Path(args.output_dir) if args.output_dir else None,
        mode=args.mode,
        temporal=args.temporal,
    )
