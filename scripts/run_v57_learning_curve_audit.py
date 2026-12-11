"""
DeepSupport V5.7 — Systematischer Learning-Curve- & Konvergenz-Audit (DGP V5.1)
===============================================================================
Erzeugt auf `data_v51_grid/S01_baseline/universe_A` (zerstörungsfrei in
`outputs/learning_curves_v51/`):
  1. Einzelne 2-Panel-Diagnose-Lernkurven (`*_learning_curve.png`) + strukturierte
     `learning_curve`-Einträge in den `*_metrics.json` über die zentralen PyTorch-Familien:
       - `PyTorchLogisticHazard` (Tabellarisches Semester-Survival-MLP, 50k)
       - `PyTorchSemesterGRU` (2-Layer Semester-Sequenz-Survival, 50k)
       - `PyTorchExamTransformerRegressor` (`gradeblind` 3D-Prüfungs-Transformer, 50k)
       - `PyTorchAutoregressiveNextExamGRU` (Dual-Head Note + Bestanden, 160k Paare)
  2. Direkter Vorher/Nachher-Konvergenzvergleich für `PyTorchExamGRU`:
       - (A) Stage-2-Kurzbudget-Altstand (`N=20k`, `8` Epochen, `bs=512`, `bias=0`,
             dämpfende Eingangs-`LayerNorm`, ohne `exam_step_k` -> `220` Updates)
       - (B) Optimiertes Rezept auf demselben `N=20k`-Split (`Prior-Logit-Bias`,
             `use_input_layernorm=False`, `include_exam_step_index=True`,
             `min_grad_steps=1100`, `lr=3e-3`, `cosine`)
       - (C) Voll-Datensatz `N=50k`: Altstand vs. Optimiertes Rezept
  3. Kompakte `2 x 3`-Übersichtsgalerie aller 6 Lernkurven als PNG & SVG:
       - `outputs/learning_curves_v51/plots/learning_curves_gallery_v51.png`
       - `docs/assets/learning_curves_gallery_v51.svg`
  4. Maschinenlesbare Gesamtzusammenfassung:
       - `outputs/learning_curves_v51/metrics/learning_curve_audit_summary.json`
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.metrics_logger import RegressionEvaluator, SurvivalEvaluator
from deepsupport.evaluation.table_renderer import write_run_manifest
from deepsupport.models.torch.autoregressive import train_autoregressive_dual_head_model
from deepsupport.models.torch.data_loaders import (
    prepare_exam_regressor_dataloaders,
    prepare_panel_dataloaders,
)
from deepsupport.models.torch.sequence import train_torch_sequence_survival_model
from deepsupport.models.torch.survival import PyTorchLogisticHazard
from deepsupport.models.torch.trainer import ModelTrainer
from deepsupport.models.torch.transformer import PyTorchExamTransformerRegressor


def _render_gallery(panels: List[Dict[str, Any]], out_png: Path, out_svg: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(16.5, 9.2))
    axes_flat = axes.flatten()

    for idx, p in enumerate(panels[:6]):
        ax = axes_flat[idx]
        lc = p["learning_curve"]
        tr = lc["train_loss"]
        va = lc["val_loss"]
        ep = list(range(1, lc["epochs_trained"] + 1))
        best_ep = lc["best_epoch"]

        ax.plot(ep, tr, "o-", color="#1d4ed8", lw=2.0, ms=3.8, label="Train Loss")
        if va is not None:
            ax.plot(ep, va, "s-", color="#dc2626", lw=2.0, ms=3.8, label="Val Loss")
            ax.axvline(
                best_ep,
                color="#15803d",
                linestyle="--",
                lw=1.5,
                label=f"Best Ep. {best_ep} ({lc['best_val_loss']:.4f})",
            )

        ax.set_title(p["title"], fontsize=10.5, fontweight="bold", pad=7)
        ax.set_xlabel("Epoche", fontsize=9.2)
        ax.set_ylabel(p.get("ylabel", "Loss"), fontsize=9.2)
        ax.grid(True, alpha=0.28)
        ax.legend(loc="upper right", fontsize=8.2, framealpha=0.92)

        badge_bg = "#fef3c7" if lc["undertrained_warning"] else "#dcfce7"
        badge_fg = "#b45309" if lc["undertrained_warning"] else "#166534"
        badge_edge = "#d97706" if lc["undertrained_warning"] else "#16a34a"
        status_txt = (
            f"WARN: undertrained | {lc['total_grad_steps']} Steps\n{p['metric_badge']}"
            if lc["undertrained_warning"]
            else f"OK: {lc['convergence_status']} | {lc['total_grad_steps']} Steps\n{p['metric_badge']}"
        )
        ax.text(
            0.97,
            0.70,
            status_txt,
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=8.2,
            color=badge_fg,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor=badge_bg, edgecolor=badge_edge, alpha=0.94),
        )

    fig.suptitle(
        "DeepSupport V5.7 (DGP V5.1) — Learning-Curve- & Konvergenz-Diagnose über die PyTorch-Modellfamilien",
        fontsize=13.2,
        fontweight="bold",
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.965])
    out_png.parent.mkdir(parents=True, exist_ok=True)
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    fig.savefig(out_svg, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Lernkurven-Galerie gespeichert:\n  PNG: {out_png}\n  SVG: {out_svg}", flush=True)


def render_gallery_from_saved(out_dir: Path) -> None:
    from deepsupport.evaluation.metrics_logger import save_training_history
    for mf in sorted((out_dir / "metrics").glob("*_metrics.json")):
        d = json.loads(mf.read_text(encoding="utf-8"))
        lc = d.get("learning_curve")
        if isinstance(lc, dict) and "train_loss" in lc:
            raw_h = {
                "loss": lc["train_loss"],
                "val_loss": lc.get("val_loss"),
                "lr": lc.get("lr"),
                "best_epoch": lc.get("best_epoch"),
                "max_epochs": lc.get("max_epochs"),
                "stopped_early": lc.get("stopped_early"),
                "total_grad_steps": lc.get("total_grad_steps"),
                **(lc.get("sub_losses") or {}),
            }
            save_training_history(
                raw_h,
                model_name=d.get("model_name", mf.stem.replace("_metrics", "")),
                base_dir=out_dir,
                mode=d.get("mode", "standard"),
                temporal_type=d.get("temporal_type", "prev"),
            )
    s = json.loads((out_dir / "metrics" / "learning_curve_audit_summary.json").read_text(encoding="utf-8"))
    m = s["models"]
    r = s["exam_gru_recipe_ablation"]
    old20 = json.loads((out_dir / "metrics" / "torch_exam_gru_legacy_fast20k_standard_prev_metrics.json").read_text(encoding="utf-8"))
    new20 = json.loads((out_dir / "metrics" / "torch_exam_gru_optimized_20k_standard_prev_metrics.json").read_text(encoding="utf-8"))
    panels = [
        {
            "title": "1. PyTorch LogisticHazard MLP (Sem.-Panel, 50k)",
            "learning_curve": m["torch_logistic_hazard"]["learning_curve"],
            "ylabel": "Discrete-Time NLL",
            "metric_badge": f"Step ROC-AUC = {m['torch_logistic_hazard']['roc_auc']:.4f} | BSS = {m['torch_logistic_hazard']['bss']:.4f}",
        },
        {
            "title": "2. PyTorch Semester-GRU (2-Layer + Prior-Bias, 50k)",
            "learning_curve": m["torch_semester_gru"]["learning_curve"],
            "ylabel": "Masked Step BCE",
            "metric_badge": f"Step AUC = {m['torch_semester_gru']['step_roc_auc']:.4f} | Stud. AUC = {m['torch_semester_gru']['student_roc_auc']:.4f}",
        },
        {
            "title": "3. Exam-Transformer Regressor (gradeblind, 50k)",
            "learning_curve": m["torch_exam_transformer_regressor_gradeblind"]["learning_curve"],
            "ylabel": "GPA MSE",
            "metric_badge": f"GPA R² = {m['torch_exam_transformer_regressor_gradeblind']['r2']:.4f} | RMSE = {m['torch_exam_transformer_regressor_gradeblind']['rmse']:.4f}",
        },
        {
            "title": "4. Next-Exam Dual-Head GRU (160k Klausurpaare)",
            "learning_curve": m["torch_autoregressive_next_exam_gru"]["learning_curve"],
            "ylabel": "Joint MSE + 0.8·BCE",
            "metric_badge": f"Grade R² = {m['torch_autoregressive_next_exam_gru']['grade_r2']:.4f} | Pass AUC = {m['torch_autoregressive_next_exam_gru']['pass_roc_auc']:.4f}",
        },
        {
            "title": "5. VORHER: Exam-GRU Stage-2-Fast (N=20k, bias=0, Pre-LN)",
            "learning_curve": old20["learning_curve"],
            "ylabel": "Masked Step BCE",
            "metric_badge": f"Step AUC = {r['n20k_stage2_legacy']['step_roc_auc']:.4f} | PR-AUC = {r['n20k_stage2_legacy']['step_pr_auc']:.4f}",
        },
        {
            "title": "6. NACHHER: Exam-GRU Optimiert (N=20k, Prior-Bias + k_idx)",
            "learning_curve": new20["learning_curve"],
            "ylabel": "Masked Step BCE",
            "metric_badge": f"Step AUC = {r['n20k_optimized_recipe']['step_roc_auc']:.4f} | PR-AUC = {r['n20k_optimized_recipe']['step_pr_auc']:.4f}",
        },
    ]
    _render_gallery(
        panels,
        out_png=out_dir / "plots" / "learning_curves_gallery_v51.png",
        out_svg=PROJECT_ROOT / "docs" / "assets" / "learning_curves_gallery_v51.svg",
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="DeepSupport V5.7 Learning-Curve- & Konvergenz-Audit")
    ap.add_argument("--gallery_only", action="store_true", help="Rendert die 2x3-Galerie direkt aus bestehenden JSONs neu")
    args = ap.parse_args()
    out_dir = PROJECT_ROOT / "outputs" / "learning_curves_v51"
    if args.gallery_only:
        render_gallery_from_saved(out_dir)
        return

    torch.set_num_threads(6)
    data_dir = PROJECT_ROOT / "data_v51_grid" / "S01_baseline" / "universe_A"
    if not data_dir.exists():
        raise FileNotFoundError(f"Referenzdatensatz fehlt: {data_dir}")
    (out_dir / "metrics").mkdir(parents=True, exist_ok=True)
    (out_dir / "plots").mkdir(parents=True, exist_ok=True)

    t_all = time.time()
    panels: List[Dict[str, Any]] = []
    summary: Dict[str, Any] = {"dgp_version": str(CONFIG.get("dgp_version", "5.1")), "models": {}}

    # 1. PyTorchLogisticHazard (Semester-Panel MLP, N=50.000)
    lh_json_p = out_dir / "metrics" / "torch_logistic_hazard_standard_prev_metrics.json"
    if lh_json_p.exists():
        print("\n=== [1/6] PyTorchLogisticHazard (aus Checkpoint geladen) ===", flush=True)
        m_lh = json.loads(lh_json_p.read_text(encoding="utf-8"))
    else:
        print("\n=== [1/6] PyTorchLogisticHazard (Semester-Panel, N=50k) ===", flush=True)
        surv_b = prepare_panel_dataloaders(data_dir=data_dir, mode="standard", temporal="prev", batch_size=2048, seed=42, panel_type="semester")
        lh_model = PyTorchLogisticHazard(in_features=surv_b["input_dim"], num_durations=16, hidden_dims=[128, 64, 32], dropout=0.2)
        opt_lh = torch.optim.AdamW(lh_model.parameters(), lr=1e-3, weight_decay=1e-4)
        sched_lh = torch.optim.lr_scheduler.CosineAnnealingLR(opt_lh, T_max=15)
        tr_lh = ModelTrainer(lh_model, opt_lh, scheduler=sched_lh)
        t0 = time.time()
        hist_lh = tr_lh.fit(surv_b["train_loader"], surv_b["val_loader"], epochs=15, patience=5, verbose=True)
        fit_lh = time.time() - t0
        step_te = torch.tensor(np.clip(surv_b["test_panel"]["fachsemester"].values.astype(np.int64) - 1, 0, 15), device=tr_lh.device)
        with torch.no_grad():
            X_te_t = torch.tensor(surv_b["X_test"], dtype=torch.float32, device=tr_lh.device)
            p_lh = lh_model.predict_step_hazard(X_te_t, step_te).cpu().numpy()
        m_lh = SurvivalEvaluator(base_dir=out_dir, model_name="torch_logistic_hazard").evaluate_and_log(
            surv_b["e_test"], p_lh, t_stop=surv_b["t_test"], history=hist_lh, model=lh_model, mode="standard", temporal_type="prev", fit_time_s=fit_lh
        )
    summary["models"]["torch_logistic_hazard"] = {"roc_auc": m_lh["roc_auc"], "bss": m_lh["brier_skill_score"], "learning_curve": m_lh["learning_curve"]}
    panels.append({
        "title": "1. PyTorch LogisticHazard MLP (Sem.-Panel, 50k)",
        "learning_curve": m_lh["learning_curve"],
        "ylabel": "Discrete-Time NLL",
        "metric_badge": f"Step ROC-AUC = {m_lh['roc_auc']:.4f} | BSS = {m_lh['brier_skill_score']:.4f}",
    })

    # 2. PyTorchSemesterGRU (2-Layer Semester-Sequenz, N=50.000, Prior-Logit-Init)
    print("\n=== [2/6] PyTorchSemesterGRU (Semester-Sequenz, N=50k) ===", flush=True)
    res_sem = train_torch_sequence_survival_model(
        model_type="semester_gru", data_dir=data_dir, output_dir=out_dir,
        mode="standard", temporal="prev", epochs=16, batch_size=256, lr=1.5e-3,
        patience=5, seed=42, init_prior_logit=True,
    )
    lc_sem = res_sem["metrics"]["learning_curve"]
    summary["models"]["torch_semester_gru"] = {
        "step_roc_auc": res_sem["metrics"]["Step_ROC_AUC"],
        "student_roc_auc": res_sem["metrics"]["Student_ROC_AUC"],
        "learning_curve": lc_sem,
    }
    panels.append({
        "title": "2. PyTorch Semester-GRU (2-Layer + Prior-Bias, 50k)",
        "learning_curve": lc_sem,
        "ylabel": "Masked Step BCE",
        "metric_badge": f"Step AUC = {res_sem['metrics']['Step_ROC_AUC']:.4f} | Stud. AUC = {res_sem['metrics']['Student_ROC_AUC']:.4f}",
    })

    # 3. PyTorchExamTransformerRegressor (gradeblind, N=50.000 Absolventen)
    print("\n=== [3/6] PyTorchExamTransformerRegressor (gradeblind, N=50k) ===", flush=True)
    reg_b = prepare_exam_regressor_dataloaders(data_dir=data_dir, mode="gradeblind", temporal="prev", batch_size=256, seed=42, max_len=40)
    reg_m = PyTorchExamTransformerRegressor(feat_dim=reg_b["feature_dim"], d_model=64, n_heads=4, d_ff=128, n_layers=2, dropout=0.1, max_seq_len=40)
    opt_r = torch.optim.AdamW(reg_m.parameters(), lr=1e-3, weight_decay=1e-4)
    sched_r = torch.optim.lr_scheduler.CosineAnnealingLR(opt_r, T_max=12)
    tr_r = ModelTrainer(reg_m, opt_r, scheduler=sched_r)
    t0 = time.time()
    hist_r = tr_r.fit(reg_b["train_loader"], reg_b["val_loader"], epochs=12, patience=5, verbose=True)
    fit_r = time.time() - t0
    reg_m.eval()
    preds_r = []
    with torch.no_grad():
        for b in reg_b["test_loader"]:
            preds_r.append(reg_m(b["sequence"].to(tr_r.device), mask=b["mask"].to(tr_r.device)).cpu().numpy())
    m_reg = RegressionEvaluator(base_dir=out_dir, model_name="torch_exam_transformer_regressor").evaluate_and_log(
        reg_b["y_test"], np.concatenate(preds_r), history=hist_r, model=reg_m, mode="gradeblind", temporal_type="prev", fit_time_s=fit_r
    )
    summary["models"]["torch_exam_transformer_regressor_gradeblind"] = {"r2": m_reg["r2"], "rmse": m_reg["rmse"], "learning_curve": m_reg["learning_curve"]}
    panels.append({
        "title": "3. Exam-Transformer Regressor (gradeblind, 50k)",
        "learning_curve": m_reg["learning_curve"],
        "ylabel": "GPA MSE",
        "metric_badge": f"GPA R² = {m_reg['r2']:.4f} | RMSE = {m_reg['rmse']:.4f}",
    })

    # 4. PyTorchAutoregressiveNextExamGRU (Dual-Head, 160k Paare)
    print("\n=== [4/6] PyTorchAutoregressiveNextExamGRU (Dual-Head, 160k Paare) ===", flush=True)
    res_ar = train_autoregressive_dual_head_model(
        model_type="gru", data_dir=data_dir, output_dir=out_dir,
        epochs=10, batch_size=512, max_samples=160000, lr=1.5e-3, patience=4, seed=42,
    )
    lc_ar = res_ar["metrics"]["learning_curve"]
    summary["models"]["torch_autoregressive_next_exam_gru"] = {
        "grade_r2": res_ar["metrics"]["Next_Exam_Grade_R2"],
        "pass_roc_auc": res_ar["metrics"]["Next_Exam_Pass_ROC_AUC"],
        "learning_curve": lc_ar,
    }
    panels.append({
        "title": "4. Next-Exam Dual-Head GRU (160k Klausurpaare)",
        "learning_curve": lc_ar,
        "ylabel": "Joint MSE + 0.8·BCE",
        "metric_badge": f"Grade R² = {res_ar['metrics']['Next_Exam_Grade_R2']:.4f} | Pass AUC = {res_ar['metrics']['Next_Exam_Pass_ROC_AUC']:.4f}",
    })

    # 5. VORHER: PyTorchExamGRU im Stage-2-Kurzbudget (N=20k, 8 Epochen, bs=512, bias=0, Pre-LN, ohne k_idx)
    print("\n=== [5/6] VORHER: PyTorchExamGRU (Stage-2-Kurzbudget N=20k, bias=0, Pre-LN) ===", flush=True)
    res_ex_old_20k = train_torch_sequence_survival_model(
        model_type="exam_gru", data_dir=data_dir, output_dir=out_dir,
        mode="standard", temporal="prev", epochs=8, batch_size=512, lr=1.5e-3,
        patience=6, seed=42, max_samples=20000,
        init_prior_logit=False, min_grad_steps=None, use_input_layernorm=True, include_exam_step_index=False,
        scheduler_type="plateau", model_name_override="torch_exam_gru_legacy_fast20k",
    )
    lc_old20 = res_ex_old_20k["metrics"]["learning_curve"]
    panels.append({
        "title": "5. VORHER: Exam-GRU Stage-2-Fast (N=20k, bias=0, Pre-LN)",
        "learning_curve": lc_old20,
        "ylabel": "Masked Step BCE",
        "metric_badge": f"Step AUC = {res_ex_old_20k['metrics']['Step_ROC_AUC']:.4f} | Stud. AUC = {res_ex_old_20k['metrics']['Student_ROC_AUC']:.4f}",
    })

    # 6. NACHHER: PyTorchExamGRU Optimiert auf identischem N=20k-Split (Prior-Bias, ohne Input-LN, +exam_step_k, min_grad_steps=700, Cosine)
    print("\n=== [6/6] NACHHER: PyTorchExamGRU Optimiert (N=20k, Prior-Bias, no Input-LN, +k_idx) ===", flush=True)
    res_ex_new_20k = train_torch_sequence_survival_model(
        model_type="exam_gru", data_dir=data_dir, output_dir=out_dir,
        mode="standard", temporal="prev", epochs=8, batch_size=512, lr=3.0e-3,
        patience=7, seed=42, max_samples=20000,
        init_prior_logit=True, min_grad_steps=700, use_input_layernorm=False,
        include_exam_step_index=True, scheduler_type="cosine",
        model_name_override="torch_exam_gru_optimized_20k",
    )
    lc_new20 = res_ex_new_20k["metrics"]["learning_curve"]
    panels.append({
        "title": "6. NACHHER: Exam-GRU Optimiert (N=20k, Prior-Bias + k_idx)",
        "learning_curve": lc_new20,
        "ylabel": "Masked Step BCE",
        "metric_badge": f"Step AUC = {res_ex_new_20k['metrics']['Step_ROC_AUC']:.4f} | Stud. AUC = {res_ex_new_20k['metrics']['Student_ROC_AUC']:.4f}",
    })

    # 7. Direktvergleich auf vollem N=50.000 Datensatz: Optimiertes Rezept vs. Referenz-Einzellauf
    print("\n=== [BONUS 50k] PyTorchExamGRU Optimiert auf vollem S01_baseline (N=50.000) ===", flush=True)
    res_ex_new_50k = train_torch_sequence_survival_model(
        model_type="exam_gru", data_dir=data_dir, output_dir=out_dir,
        mode="standard", temporal="prev", epochs=18, batch_size=256, lr=2.5e-3,
        patience=5, seed=42, max_samples=None,
        init_prior_logit=True, min_grad_steps=1500, use_input_layernorm=False,
        include_exam_step_index=True, scheduler_type="cosine",
        model_name_override="torch_exam_gru_optimized_50k",
    )

    ref_50k_path = PROJECT_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "torch_exam_gru_standard_prev_metrics.json"
    xgb_50k_path = PROJECT_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "exam_panel_xgboost_standard_prev_metrics.json"
    ref_50k = json.loads(ref_50k_path.read_text(encoding="utf-8")) if ref_50k_path.exists() else {}
    xgb_50k = json.loads(xgb_50k_path.read_text(encoding="utf-8")) if xgb_50k_path.exists() else {}

    summary["exam_gru_recipe_ablation"] = {
        "n20k_stage2_legacy": {
            "step_roc_auc": res_ex_old_20k["metrics"]["Step_ROC_AUC"],
            "step_pr_auc": res_ex_old_20k["metrics"]["Step_PR_AUC"],
            "student_roc_auc": res_ex_old_20k["metrics"]["Student_ROC_AUC"],
            "total_grad_steps": lc_old20["total_grad_steps"],
            "initial_train_loss": lc_old20["initial_train_loss"],
            "best_val_loss": lc_old20["best_val_loss"],
            "undertrained_warning": lc_old20["undertrained_warning"],
            "convergence_status": lc_old20["convergence_status"],
        },
        "n20k_optimized_recipe": {
            "step_roc_auc": res_ex_new_20k["metrics"]["Step_ROC_AUC"],
            "step_pr_auc": res_ex_new_20k["metrics"]["Step_PR_AUC"],
            "student_roc_auc": res_ex_new_20k["metrics"]["Student_ROC_AUC"],
            "total_grad_steps": lc_new20["total_grad_steps"],
            "initial_train_loss": lc_new20["initial_train_loss"],
            "best_val_loss": lc_new20["best_val_loss"],
            "undertrained_warning": lc_new20["undertrained_warning"],
            "convergence_status": lc_new20["convergence_status"],
            "delta_step_roc_auc_vs_legacy": round(
                res_ex_new_20k["metrics"]["Step_ROC_AUC"] - res_ex_old_20k["metrics"]["Step_ROC_AUC"], 4
            ),
        },
        "n50k_full_comparison": {
            "legacy_exam_gru_50k_step_roc_auc": ref_50k.get("roc_auc"),
            "legacy_exam_gru_50k_step_pr_auc": ref_50k.get("pr_auc_dropout"),
            "legacy_exam_gru_50k_student_roc_auc": ref_50k.get("roc_auc_student"),
            "optimized_exam_gru_50k_step_roc_auc": res_ex_new_50k["metrics"]["Step_ROC_AUC"],
            "optimized_exam_gru_50k_step_pr_auc": res_ex_new_50k["metrics"]["Step_PR_AUC"],
            "optimized_exam_gru_50k_student_roc_auc": res_ex_new_50k["metrics"]["Student_ROC_AUC"],
            "optimized_exam_gru_50k_learning_curve": res_ex_new_50k["metrics"]["learning_curve"],
            "exam_panel_xgboost_50k_step_roc_auc": xgb_50k.get("roc_auc"),
            "exam_panel_xgboost_50k_step_pr_auc": xgb_50k.get("pr_auc_dropout"),
            "exam_panel_xgboost_50k_student_roc_auc": xgb_50k.get("roc_auc_student"),
        },
    }
    summary["total_elapsed_s"] = round(time.time() - t_all, 2)

    out_png = out_dir / "plots" / "learning_curves_gallery_v51.png"
    out_svg = PROJECT_ROOT / "docs" / "assets" / "learning_curves_gallery_v51.svg"
    _render_gallery(panels, out_png=out_png, out_svg=out_svg)

    write_run_manifest(
        out_dir,
        run_id="learning_curves_and_convergence_audit_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=99999,
        split_seed=42,
        n_students=50000,
        data_dir=data_dir,
        project_root=PROJECT_ROOT,
    )
    sum_path = out_dir / "metrics" / "learning_curve_audit_summary.json"
    sum_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[DONE] Learning-Curve-Audit abgeschlossen ({summary['total_elapsed_s']}s): {sum_path}", flush=True)


if __name__ == "__main__":
    main()
