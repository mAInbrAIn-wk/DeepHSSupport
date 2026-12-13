"""
AP 15.6 — Fairer Hyperparameter-Benchmark: Val-getuntes Exam-Panel XGBoost vs. kalibriertes PyTorch Exam-GRU
=============================================================================================================
Prüft systematisch die Fairness-Frage aus KI-Review #8:
  "Stammt der Vorsprung des kalibrierten Exam-GRU (AP 13) gegenüber Exam-Panel XGBoost
   aus echtem Sequenzlernen (Rekurrenz über Prüfungsfolgen) oder lediglich aus stärkerem
   Rezept-/Hyperparameter-Tuning des GRU gegenüber Default-XGBoost?"

Design (streng leckagefrei & symmetrisch zu `PyTorchExamGRU`):
  - Identischer kanonischer Studierenden-Split (`70 % Train / 15 % Val / 15 % Test`, `seed=42`).
  - Identisches `Exam-Panel`-Feature-Set (`fb.build_exam_panel_df(..., mode="standard", temporal="prev")`) + `t_stop`.
  - 36-Konfigurations-Grid für `XGBClassifier` (`max_depth ∈ {4, 6, 8}`, `learning_rate ∈ {0.03, 0.06}`,
    `min_child_weight ∈ {1, 20, 60}`, `reg_lambda ∈ {1.0, 10.0}`, `subsample=0.85`, `colsample_bytree=0.85`,
    `n_estimators=800`, `early_stopping_rounds=40`, `eval_metric="logloss"`, `tree_method="hist"`).
  - Modellselektion strikt nach `Val-Logloss` auf `va_ids` (Test-Split `te_ids` wird genau EINMAL für den
    Val-Sieger und einmal für den historischen Default-XGBoost ausgewertet).
  - Lokale Persistenz des getunten `.ubj`-Sieger-Modells (via `SurvivalEvaluator`, gitignored).

Modi:
  1. `--mode s01_50k`      : Einzellauf auf `data_v51_grid/S01_baseline/universe_A` (`N = 50.000`, `Seed = 99999`),
                             gepaart gegen `torch_exam_gru_optimized_50k_standard_prev_metrics.json`.
  2. `--mode multiseed_r20`: Multi-Seed-Lauf über exakt dieselben 20 Seeds (`20000..20019`, `N = 20.000`)
                             wie `stage2_exam_gru_v57_summary.json` mit atomarem Per-Seed-Checkpointing
                             und gepaarten 95-%-KIs (`GRU_kal − XGB_tuned` und `XGB_tuned − XGB_default`).
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.metrics import log_loss

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from xgboost import XGBClassifier

import deepsupport.data_engine.feature_builder as fb
from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.metrics_logger import SurvivalEvaluator
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    write_run_manifest,
)
from deepsupport.models.longitudinal_gbdt_baselines import _student_cumulative_hazard_auc
from deepsupport.simulation.sensitivity_grid import UNIVERSES, _simulate_single_universe_worker


FAIR_XGB_GRID: List[Dict[str, Any]] = [
    {
        "config_id": f"md{md}_lr{str(lr).replace('.', '')}_mcw{mcw}_l2{int(rl)}",
        "max_depth": md,
        "learning_rate": lr,
        "min_child_weight": mcw,
        "reg_lambda": rl,
        "subsample": 0.85,
        "colsample_bytree": 0.85,
        "n_estimators": 800,
        "early_stopping_rounds": 40,
    }
    for md in (4, 6, 8)
    for lr in (0.03, 0.06)
    for mcw in (1, 20, 60)
    for rl in (1.0, 10.0)
]

DEFAULT_XGB_PARAMS: Dict[str, Any] = {
    "config_id": "default_n200_md6_lr006_mcw1_l21",
    "max_depth": 6,
    "learning_rate": 0.06,
    "min_child_weight": 1,
    "reg_lambda": 1.0,
    "subsample": 0.85,
    "colsample_bytree": 0.85,
    "n_estimators": 200,
    "early_stopping_rounds": None,
}


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _summ(vals: List[float], digits: int = 4) -> Dict[str, Any]:
    arr = np.asarray(vals, dtype=float)
    if len(arr) == 0:
        return {"mean": None, "sd": None, "p2_5": None, "p97_5": None, "ci95_mean": None, "share_gt_0_pct": None, "n": 0}
    mean_v = float(np.mean(arr))
    sd_v = float(np.std(arr, ddof=1)) if len(arr) > 1 else None
    se_v = (sd_v / float(np.sqrt(len(arr)))) if sd_v is not None else None
    return {
        "mean": round(mean_v, digits),
        "sd": round(sd_v, digits) if sd_v is not None else None,
        "p2_5": round(float(np.percentile(arr, 2.5)), digits),
        "p97_5": round(float(np.percentile(arr, 97.5)), digits),
        "ci95_mean": [round(mean_v - 1.96 * se_v, digits), round(mean_v + 1.96 * se_v, digits)] if se_v is not None else None,
        "share_gt_0_pct": round(100.0 * float(np.mean(arr > 0.0)), 1),
        "n": int(len(arr)),
    }


def _tune_and_eval_exam_xgb(
    u_a_dir: Path,
    *,
    artifact_dir: Path,
    split_seed: int = 42,
    n_jobs: int = -1,
    save_model_artifact: bool = True,
    verbose: bool = True,
) -> Dict[str, Any]:
    """Führt die leckagefreie 36-Config-Val-Suche + Default-Baseline auf einem Exam-Panel durch."""
    panel_df, feature_cols, target_col, _ = fb.build_exam_panel_df(u_a_dir, mode="standard", temporal="prev")
    time_col = "t_stop"
    feat_with_time = list(feature_cols) + ([time_col] if time_col not in feature_cols else [])

    tr_ids, va_ids, te_ids = fb.get_canonical_student_splits(u_a_dir, seed=split_seed)
    tr_mask = panel_df["studierenden_id"].isin(tr_ids).values
    va_mask = panel_df["studierenden_id"].isin(va_ids).values
    te_mask = panel_df["studierenden_id"].isin(te_ids).values

    imp = SimpleImputer(strategy="median")
    X_tr = imp.fit_transform(panel_df.loc[tr_mask, feat_with_time].values).astype(np.float32)
    X_va = imp.transform(panel_df.loc[va_mask, feat_with_time].values).astype(np.float32)
    X_te = imp.transform(panel_df.loc[te_mask, feat_with_time].values).astype(np.float32)

    y_tr = panel_df.loc[tr_mask, target_col].values.astype(int)
    y_va = panel_df.loc[va_mask, target_col].values.astype(int)
    y_te = panel_df.loc[te_mask, target_col].values.astype(int)
    t_te = panel_df.loc[te_mask, time_col].values
    panel_te = panel_df.loc[te_mask]

    # 1. Default-Baseline (identisch zu run_panel_gbdt_baselines)
    t0_def = time.time()
    clf_def = XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.06,
        min_child_weight=1,
        reg_lambda=1.0,
        subsample=0.85,
        colsample_bytree=0.85,
        random_state=split_seed,
        eval_metric="logloss",
        tree_method="hist",
        n_jobs=n_jobs,
    )
    clf_def.fit(X_tr, y_tr)
    def_fit_s = time.time() - t0_def
    p_va_def = np.clip(clf_def.predict_proba(X_va)[:, 1], 1e-7, 1.0 - 1e-7)
    val_ll_def = float(log_loss(y_va, p_va_def))
    p_te_def = clf_def.predict_proba(X_te)[:, 1]
    stud_auc_def = _student_cumulative_hazard_auc(panel_te, p_te_def)

    ev_def = SurvivalEvaluator(base_dir=artifact_dir, model_name="exam_panel_xgboost_default_ref", mode="standard", temporal="prev")
    m_def = ev_def.evaluate_and_log(
        y_true=y_te,
        y_prob=p_te_def,
        t_stop=t_te,
        model=None,
        mode="standard",
        temporal_type="prev",
        fit_time_s=def_fit_s,
        extra_metrics={"roc_auc_student": stud_auc_def, "val_logloss": val_ll_def, "panel_type": "exam"},
    )

    # 2. 36-Konfigurations-Grid strikt nach Validation-Logloss (Early Stopping auf X_va)
    t0_grid = time.time()
    grid_results: List[Dict[str, Any]] = []
    best_clf: Optional[XGBClassifier] = None
    best_cfg: Optional[Dict[str, Any]] = None
    best_val_ll: float = float("inf")
    best_iter: int = 0
    best_fit_s: float = 0.0

    for idx, cfg in enumerate(FAIR_XGB_GRID, start=1):
        t0_c = time.time()
        clf = XGBClassifier(
            n_estimators=cfg["n_estimators"],
            max_depth=cfg["max_depth"],
            learning_rate=cfg["learning_rate"],
            min_child_weight=cfg["min_child_weight"],
            reg_lambda=cfg["reg_lambda"],
            subsample=cfg["subsample"],
            colsample_bytree=cfg["colsample_bytree"],
            early_stopping_rounds=cfg["early_stopping_rounds"],
            random_state=split_seed,
            eval_metric="logloss",
            tree_method="hist",
            n_jobs=n_jobs,
        )
        clf.fit(X_tr, y_tr, eval_set=[(X_va, y_va)], verbose=False)
        fit_s = time.time() - t0_c
        p_va = np.clip(clf.predict_proba(X_va)[:, 1], 1e-7, 1.0 - 1e-7)
        v_ll = float(log_loss(y_va, p_va))
        b_it = int(getattr(clf, "best_iteration", cfg["n_estimators"] - 1)) + 1

        rec_c = {
            "config_id": cfg["config_id"],
            "max_depth": cfg["max_depth"],
            "learning_rate": cfg["learning_rate"],
            "min_child_weight": cfg["min_child_weight"],
            "reg_lambda": cfg["reg_lambda"],
            "best_n_trees": b_it,
            "val_logloss": round(v_ll, 6),
            "fit_time_s": round(fit_s, 2),
        }
        grid_results.append(rec_c)
        if v_ll < best_val_ll:
            best_val_ll = v_ll
            best_clf = clf
            best_cfg = dict(cfg)
            best_iter = b_it
            best_fit_s = fit_s
        if verbose and (idx % 6 == 0 or idx == len(FAIR_XGB_GRID)):
            print(
                f"  [Grid {idx:02d}/{len(FAIR_XGB_GRID)}] {cfg['config_id']} -> val_ll={v_ll:.6f} "
                f"(trees={b_it}, {fit_s:.1f}s) | best={best_cfg['config_id']} ({best_val_ll:.6f})",
                flush=True,
            )

    tuning_elapsed_s = time.time() - t0_grid
    assert best_clf is not None and best_cfg is not None

    # 3. Einmalige Test-Auswertung ausschließlich für den Validation-Sieger
    p_te_best = best_clf.predict_proba(X_te)[:, 1]
    stud_auc_best = _student_cumulative_hazard_auc(panel_te, p_te_best)
    ev_best = SurvivalEvaluator(base_dir=artifact_dir, model_name="exam_panel_xgboost_fair_tuned", mode="standard", temporal="prev")
    m_best = ev_best.evaluate_and_log(
        y_true=y_te,
        y_prob=p_te_best,
        t_stop=t_te,
        model=best_clf if save_model_artifact else None,
        mode="standard",
        temporal_type="prev",
        fit_time_s=best_fit_s,
        extra_metrics={
            "roc_auc_student": stud_auc_best,
            "val_logloss": best_val_ll,
            "best_config_id": best_cfg["config_id"],
            "best_n_trees": best_iter,
            "tuning_grid_size": len(FAIR_XGB_GRID),
            "tuning_elapsed_s": round(tuning_elapsed_s, 2),
            "panel_type": "exam",
        },
    )

    grid_sorted = sorted(grid_results, key=lambda r: r["val_logloss"])
    return {
        "n_train_rows": int(X_tr.shape[0]),
        "n_val_rows": int(X_va.shape[0]),
        "n_test_rows": int(X_te.shape[0]),
        "n_features": int(X_tr.shape[1]),
        "tuning_grid_size": len(FAIR_XGB_GRID),
        "tuning_elapsed_s": round(tuning_elapsed_s, 2),
        "best_config": {**best_cfg, "best_n_trees": best_iter, "val_logloss": round(best_val_ll, 6)},
        "default_xgb": {
            "val_logloss": round(val_ll_def, 6),
            "step_roc_auc": round(float(m_def["roc_auc"]), 6),
            "step_pr_auc": round(float(m_def["pr_auc_dropout"]), 6),
            "step_brier_score": round(float(m_def["brier_score"]), 6),
            "step_bss": round(float(m_def["brier_skill_score"]), 6),
            "student_roc_auc": round(float(stud_auc_def), 6),
            "fit_time_s": round(def_fit_s, 2),
        },
        "tuned_xgb": {
            "val_logloss": round(best_val_ll, 6),
            "step_roc_auc": round(float(m_best["roc_auc"]), 6),
            "step_pr_auc": round(float(m_best["pr_auc_dropout"]), 6),
            "step_brier_score": round(float(m_best["brier_score"]), 6),
            "step_bss": round(float(m_best["brier_skill_score"]), 6),
            "student_roc_auc": round(float(stud_auc_best), 6),
            "best_n_trees": best_iter,
            "best_fit_time_s": round(best_fit_s, 2),
        },
        "top5_val_configs": grid_sorted[:5],
        "worst_val_config": grid_sorted[-1],
    }


def run_s01_50k(args: argparse.Namespace, out_dir: Path) -> None:
    u_a_dir = (PROJECT_ROOT / args.data_dir).resolve() if not Path(args.data_dir).is_absolute() else Path(args.data_dir)
    if not (u_a_dir / "agg_pruefungen.csv").exists():
        raise FileNotFoundError(f"S01_baseline Exam-Panel-Daten fehlen unter: {u_a_dir}")

    print(f"\n>>> [AP 15.6 / s01_50k] Starte {len(FAIR_XGB_GRID)}-Config Fair-XGBoost-Tuning auf {u_a_dir} ...", flush=True)
    res = _tune_and_eval_exam_xgb(
        u_a_dir,
        artifact_dir=out_dir,
        split_seed=42,
        n_jobs=args.n_jobs,
        save_model_artifact=True,
        verbose=True,
    )

    # Referenz-Vergleich gegen kalibrierten AP-13 Exam-GRU (50k) & Default-XGBoost (50k)
    gru_p = PROJECT_ROOT / "outputs" / "learning_curves_v51" / "metrics" / "torch_exam_gru_optimized_50k_standard_prev_metrics.json"
    gru_ref = json.loads(gru_p.read_text(encoding="utf-8")) if gru_p.exists() else None
    comparison: Dict[str, Any] = {
        "delta_tuned_minus_default_xgb": {
            "step_roc_auc": round(res["tuned_xgb"]["step_roc_auc"] - res["default_xgb"]["step_roc_auc"], 6),
            "step_pr_auc": round(res["tuned_xgb"]["step_pr_auc"] - res["default_xgb"]["step_pr_auc"], 6),
            "step_bss": round(res["tuned_xgb"]["step_bss"] - res["default_xgb"]["step_bss"], 6),
            "student_roc_auc": round(res["tuned_xgb"]["student_roc_auc"] - res["default_xgb"]["student_roc_auc"], 6),
            "val_logloss": round(res["tuned_xgb"]["val_logloss"] - res["default_xgb"]["val_logloss"], 6),
        }
    }
    if gru_ref is not None:
        gru_block = {
            "source_json": "outputs/learning_curves_v51/metrics/torch_exam_gru_optimized_50k_standard_prev_metrics.json",
            "step_roc_auc": round(float(gru_ref["roc_auc"]), 6),
            "step_pr_auc": round(float(gru_ref["pr_auc_dropout"]), 6),
            "step_brier_score": round(float(gru_ref["brier_score"]), 6),
            "step_bss": round(float(gru_ref["brier_skill_score"]), 6),
            "student_roc_auc": round(float(gru_ref["roc_auc_student"]), 6),
            "training_time_s": round(float(gru_ref.get("training_time_s", 0.0)), 2),
        }
        comparison["calibrated_exam_gru_50k"] = gru_block
        comparison["delta_gru_minus_tuned_xgb"] = {
            "step_roc_auc": round(gru_block["step_roc_auc"] - res["tuned_xgb"]["step_roc_auc"], 6),
            "step_pr_auc": round(gru_block["step_pr_auc"] - res["tuned_xgb"]["step_pr_auc"], 6),
            "step_bss": round(gru_block["step_bss"] - res["tuned_xgb"]["step_bss"], 6),
            "student_roc_auc": round(gru_block["student_roc_auc"] - res["tuned_xgb"]["student_roc_auc"], 6),
        }
        comparison["delta_gru_minus_default_xgb"] = {
            "step_roc_auc": round(gru_block["step_roc_auc"] - res["default_xgb"]["step_roc_auc"], 6),
            "step_pr_auc": round(gru_block["step_pr_auc"] - res["default_xgb"]["step_pr_auc"], 6),
            "step_bss": round(gru_block["step_bss"] - res["default_xgb"]["step_bss"], 6),
            "student_roc_auc": round(gru_block["student_roc_auc"] - res["default_xgb"]["student_roc_auc"], 6),
        }

    payload = {
        "dgp_version": "5.1",
        "experiment": "AP_15_6_fair_xgboost_tuning_vs_calibrated_exam_gru_s01_50k",
        "data_dir": str(args.data_dir).replace("\\", "/"),
        "n_students": 50000,
        "population_seed": 99999,
        "split_seed": 42,
        "selection_protocol": f"{len(FAIR_XGB_GRID)}-Config-Grid auf Train(70%), Early Stopping & Selektion strikt auf Val(15%, Logloss), einmalige Test-Evaluation(15%)",
        **res,
        "comparison": comparison,
    }
    summary_p = out_dir / "metrics" / "fair_xgb_tuning_50k_summary.json"
    _atomic_write_json(summary_p, payload)
    write_run_manifest(
        out_dir,
        run_id="fair_xgb_tuning_50k_v59",
        dgp_version="5.1",
        population_seed=99999,
        split_seed=42,
        n_students=50000,
        data_dir=str(args.data_dir),
        extra={"mode": "s01_50k", "grid_size": len(FAIR_XGB_GRID)},
        require_clean_code=bool(args.require_clean_code),
    )
    print(f"\n[OK] 50k Fair-XGBoost abgeschlossen -> {summary_p}")
    print(
        f"  Default-XGB : ROC={res['default_xgb']['step_roc_auc']:.4f} | PR={res['default_xgb']['step_pr_auc']:.4f} | BSS={res['default_xgb']['step_bss']:.4f} | StudROC={res['default_xgb']['student_roc_auc']:.4f}"
    )
    print(
        f"  Tuned-XGB   : ROC={res['tuned_xgb']['step_roc_auc']:.4f} | PR={res['tuned_xgb']['step_pr_auc']:.4f} | BSS={res['tuned_xgb']['step_bss']:.4f} | StudROC={res['tuned_xgb']['student_roc_auc']:.4f} (best={res['best_config']['config_id']}, trees={res['best_config']['best_n_trees']})"
    )
    if gru_ref is not None:
        g = comparison["calibrated_exam_gru_50k"]
        d = comparison["delta_gru_minus_tuned_xgb"]
        print(
            f"  Cal-GRU 50k : ROC={g['step_roc_auc']:.4f} | PR={g['step_pr_auc']:.4f} | BSS={g['step_bss']:.4f} | StudROC={g['student_roc_auc']:.4f}"
        )
        print(
            f"  Delta GRU−TunedXGB: dROC={d['step_roc_auc']:+.4f} | dPR={d['step_pr_auc']:+.4f} | dBSS={d['step_bss']:+.4f} | dStudROC={d['student_roc_auc']:+.4f}"
        )


def run_multiseed_r20(args: argparse.Namespace, out_dir: Path) -> None:
    tmp_root = (PROJECT_ROOT / args.tmp_dir).resolve() if not Path(args.tmp_dir).is_absolute() else Path(args.tmp_dir)
    per_seed_dir = out_dir / "per_seed_r20"
    per_seed_dir.mkdir(parents=True, exist_ok=True)
    tmp_root.mkdir(parents=True, exist_ok=True)

    # Lade die exakten AP-14.9 Exam-GRU Multi-Seed-Ergebnisse (Seeds 20000..20019) für gepaarte Deltas
    gru_r20_p = PROJECT_ROOT / "outputs" / "overnight_v51_extensions" / "stage2_multiseed_dl_v57" / "stage2_exam_gru_v57_summary.json"
    gru_by_seed: Dict[int, Dict[str, Any]] = {}
    if gru_r20_p.exists():
        gru_data = json.loads(gru_r20_p.read_text(encoding="utf-8"))
        for rec in gru_data.get("seed_records", []):
            gru_by_seed[int(rec["population_seed"])] = rec

    t0_all = time.time()
    records: List[Dict[str, Any]] = []

    for s_idx in range(int(args.n_seeds)):
        pop_seed = int(args.base_seed) + s_idx
        rec_file = per_seed_dir / f"seed_{s_idx:02d}_{pop_seed}.json"
        if rec_file.exists():
            rec = json.loads(rec_file.read_text(encoding="utf-8"))
            records.append(rec)
            print(f"[SKIP] Seed {s_idx + 1:02d}/{args.n_seeds} (pop_seed={pop_seed}) bereits vorhanden.", flush=True)
            continue

        t0_s = time.time()
        scen_name = f"seed_{s_idx:02d}_{pop_seed}"
        scen_dir = tmp_root / scen_name
        u_a_dir = scen_dir / "universe_A"
        cfg_s = copy.deepcopy(CONFIG)
        cfg_s["n_studierende"] = int(args.n_students)
        cfg_s["log_every_n_studis"] = max(100000, int(args.n_students) + 1)

        print(f"\n>>> [{time.strftime('%H:%M:%S')}] R20 Seed {s_idx + 1:02d}/{args.n_seeds} (pop_seed={pop_seed}, N={args.n_students:,}) ...", flush=True)
        _simulate_single_universe_worker((scen_name, "A", UNIVERSES["A"], cfg_s, pop_seed, True, str(tmp_root)))
        aggregiere_daten(u_a_dir, backend="duckdb")

        seed_art = out_dir / "per_seed_artifacts" / scen_name
        res_s = _tune_and_eval_exam_xgb(
            u_a_dir,
            artifact_dir=seed_art,
            split_seed=42,
            n_jobs=args.n_jobs,
            save_model_artifact=(s_idx == 0),
            verbose=False,
        )
        shutil.rmtree(scen_dir, ignore_errors=True)

        rec = {
            "seed_idx": s_idx,
            "population_seed": pop_seed,
            "n_students": int(args.n_students),
            "elapsed_s": round(time.time() - t0_s, 2),
            "best_config_id": res_s["best_config"]["config_id"],
            "best_n_trees": res_s["best_config"]["best_n_trees"],
            "default_xgb_roc_auc": res_s["default_xgb"]["step_roc_auc"],
            "default_xgb_pr_auc": res_s["default_xgb"]["step_pr_auc"],
            "default_xgb_bss": res_s["default_xgb"]["step_bss"],
            "default_xgb_student_roc_auc": res_s["default_xgb"]["student_roc_auc"],
            "tuned_xgb_roc_auc": res_s["tuned_xgb"]["step_roc_auc"],
            "tuned_xgb_pr_auc": res_s["tuned_xgb"]["step_pr_auc"],
            "tuned_xgb_bss": res_s["tuned_xgb"]["step_bss"],
            "tuned_xgb_student_roc_auc": res_s["tuned_xgb"]["student_roc_auc"],
            "delta_tuned_minus_default_roc_auc": round(res_s["tuned_xgb"]["step_roc_auc"] - res_s["default_xgb"]["step_roc_auc"], 6),
            "delta_tuned_minus_default_pr_auc": round(res_s["tuned_xgb"]["step_pr_auc"] - res_s["default_xgb"]["step_pr_auc"], 6),
            "delta_tuned_minus_default_bss": round(res_s["tuned_xgb"]["step_bss"] - res_s["default_xgb"]["step_bss"], 6),
        }
        if pop_seed in gru_by_seed:
            g = gru_by_seed[pop_seed]
            rec["paired_gru_roc_auc"] = float(g["exam_gru_roc_auc"])
            rec["paired_gru_pr_auc"] = float(g["exam_gru_pr_auc"])
            rec["paired_gru_bss"] = float(g["exam_gru_bss"])
            rec["paired_gru_student_roc_auc"] = float(g["exam_gru_student_roc_auc"])
            rec["delta_gru_minus_tuned_xgb_roc_auc"] = round(rec["paired_gru_roc_auc"] - rec["tuned_xgb_roc_auc"], 6)
            rec["delta_gru_minus_tuned_xgb_pr_auc"] = round(rec["paired_gru_pr_auc"] - rec["tuned_xgb_pr_auc"], 6)
            rec["delta_gru_minus_tuned_xgb_bss"] = round(rec["paired_gru_bss"] - rec["tuned_xgb_bss"], 6)
            rec["delta_gru_minus_tuned_xgb_student_roc_auc"] = round(rec["paired_gru_student_roc_auc"] - rec["tuned_xgb_student_roc_auc"], 6)

        _atomic_write_json(rec_file, rec)
        records.append(rec)
        print(
            f"  [OK] {rec['best_config_id']} (trees={rec['best_n_trees']}) | "
            f"Tuned-XGB ROC={rec['tuned_xgb_roc_auc']:.4f}, PR={rec['tuned_xgb_pr_auc']:.4f}, BSS={rec['tuned_xgb_bss']:.4f} "
            f"| dPR(GRU-TunedXGB)={rec.get('delta_gru_minus_tuned_xgb_pr_auc', float('nan')):+.4f} ({rec['elapsed_s']:.1f}s)",
            flush=True,
        )

    # Aggregation & gepaarte 95-%-KIs
    paired_recs = [r for r in records if "paired_gru_roc_auc" in r]
    config_counts: Dict[str, int] = {}
    for r in records:
        cid = str(r["best_config_id"])
        config_counts[cid] = config_counts.get(cid, 0) + 1

    summary = {
        "dgp_version": "5.1",
        "experiment": "AP_15_6_fair_xgboost_tuning_vs_calibrated_exam_gru_R20",
        "paired_gru_source": "outputs/overnight_v51_extensions/stage2_multiseed_dl_v57/stage2_exam_gru_v57_summary.json",
        "n_completed_seeds": len(records),
        "n_paired_seeds_with_gru": len(paired_recs),
        "n_students_per_seed": int(args.n_students),
        "base_seed": int(args.base_seed),
        "tuning_grid_size": len(FAIR_XGB_GRID),
        "total_elapsed_s": round(time.time() - t0_all, 2),
        "selected_config_frequency": dict(sorted(config_counts.items(), key=lambda kv: -kv[1])),
        "metrics": {
            "default_xgb_roc_auc": _summ([r["default_xgb_roc_auc"] for r in records]),
            "tuned_xgb_roc_auc": _summ([r["tuned_xgb_roc_auc"] for r in records]),
            "calibrated_gru_roc_auc": _summ([r["paired_gru_roc_auc"] for r in paired_recs]),
            "delta_tuned_minus_default_xgb_roc_auc": _summ([r["delta_tuned_minus_default_roc_auc"] for r in records]),
            "delta_gru_minus_tuned_xgb_roc_auc": _summ([r["delta_gru_minus_tuned_xgb_roc_auc"] for r in paired_recs]),
            "default_xgb_pr_auc": _summ([r["default_xgb_pr_auc"] for r in records]),
            "tuned_xgb_pr_auc": _summ([r["tuned_xgb_pr_auc"] for r in records]),
            "calibrated_gru_pr_auc": _summ([r["paired_gru_pr_auc"] for r in paired_recs]),
            "delta_tuned_minus_default_xgb_pr_auc": _summ([r["delta_tuned_minus_default_pr_auc"] for r in records]),
            "delta_gru_minus_tuned_xgb_pr_auc": _summ([r["delta_gru_minus_tuned_xgb_pr_auc"] for r in paired_recs]),
            "default_xgb_bss": _summ([r["default_xgb_bss"] for r in records]),
            "tuned_xgb_bss": _summ([r["tuned_xgb_bss"] for r in records]),
            "calibrated_gru_bss": _summ([r["paired_gru_bss"] for r in paired_recs]),
            "delta_tuned_minus_default_xgb_bss": _summ([r["delta_tuned_minus_default_bss"] for r in records]),
            "delta_gru_minus_tuned_xgb_bss": _summ([r["delta_gru_minus_tuned_xgb_bss"] for r in paired_recs]),
            "default_xgb_student_roc_auc": _summ([r["default_xgb_student_roc_auc"] for r in records]),
            "tuned_xgb_student_roc_auc": _summ([r["tuned_xgb_student_roc_auc"] for r in records]),
            "calibrated_gru_student_roc_auc": _summ([r["paired_gru_student_roc_auc"] for r in paired_recs]),
            "delta_gru_minus_tuned_xgb_student_roc_auc": _summ([r["delta_gru_minus_tuned_xgb_student_roc_auc"] for r in paired_recs]),
        },
        "seed_records": records,
    }
    summary_p = out_dir / "metrics" / "fair_xgb_tuning_R20_summary.json"
    _atomic_write_json(summary_p, summary)
    write_run_manifest(
        out_dir,
        run_id="fair_xgb_tuning_R20_v59",
        dgp_version="5.1",
        population_seed=int(args.base_seed),
        split_seed=42,
        n_students=int(args.n_students),
        data_dir=f"simulated_R{len(records)}_seeds_{args.base_seed}_{args.base_seed + len(records) - 1}",
        extra={"mode": "multiseed_r20", "grid_size": len(FAIR_XGB_GRID), "n_seeds": len(records)},
        require_clean_code=bool(args.require_clean_code),
    )
    print(f"\n[OK] Fair-XGBoost Multi-Seed (R={len(records)}) abgeschlossen -> {summary_p}")


def main() -> None:
    ap = argparse.ArgumentParser(description="AP 15.6 Fairer Val-getunter Exam-Panel-XGBoost vs. Exam-GRU Benchmark")
    ap.add_argument("--mode", choices=["s01_50k", "multiseed_r20"], default="s01_50k")
    ap.add_argument("--data_dir", type=str, default="data_v51_grid/S01_baseline/universe_A")
    ap.add_argument("--out_dir", type=str, default="outputs/fair_xgb_vs_gru_v51")
    ap.add_argument("--tmp_dir", type=str, default="data_v51_overnight_tmp/fair_xgb_r20")
    ap.add_argument("--n_seeds", type=int, default=20)
    ap.add_argument("--n_students", type=int, default=20000)
    ap.add_argument("--base_seed", type=int, default=20000)
    ap.add_argument("--n_jobs", type=int, default=-1)
    ap.add_argument("--require_clean_code", action="store_true")
    args = ap.parse_args()

    assert_clean_code_if_required(PROJECT_ROOT, require_clean_code=bool(args.require_clean_code))
    out_dir = (PROJECT_ROOT / args.out_dir).resolve() if not Path(args.out_dir).is_absolute() else Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.mode == "s01_50k":
        run_s01_50k(args, out_dir)
    else:
        run_multiseed_r20(args, out_dir)


if __name__ == "__main__":
    main()
