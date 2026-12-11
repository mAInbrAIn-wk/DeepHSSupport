"""
Vertragstests für Lernkurven-Persistenz, Untertrainings-Diagnose & Prior-Logit-Init
===================================================================================
Prüft:
  1. `summarize_learning_curve` erkennt Untertraining am Epochenlimit vs. Early Stopping
     und wahrt die Zero-Imputation-Policy (`None` statt `0.0` bei fehlendem `val_loss`).
  2. `SurvivalEvaluator`, `RegressionEvaluator` und `DualHeadEvaluator` persistieren
     `learning_curve` in den `*_metrics.json` und speichern modus-eindeutige PNGs
     (`{model}_{mode}_{temporal}_learning_curve.png`), sodass `gradeblind` niemals
     `standard` überschreibt.
  3. `init_hazard_head_prior_bias` kalibriert den Start-Logit auf `log(pi0/(1-pi0))`
     und `ModelTrainer.fit` protokolliert `lr`, `best_epoch` und `total_grad_steps`.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pytest

from deepsupport.evaluation.metrics_logger import (
    DualHeadEvaluator,
    RegressionEvaluator,
    SurvivalEvaluator,
    summarize_learning_curve,
)


def test_summarize_learning_curve_detects_undertraining_and_zero_imputation():
    # 1. Steil fallender Val-Loss bis ans Epochenlimit -> undertrained_warning = True
    hist_under = {
        "loss": [0.69, 0.42, 0.25, 0.16, 0.12],
        "val_loss": [0.55, 0.36, 0.22, 0.15, 0.11],
        "lr": [1.5e-3] * 5,
        "max_epochs": 5,
        "stopped_early": False,
        "total_grad_steps": 180,
    }
    s_under = summarize_learning_curve(hist_under)
    assert s_under is not None
    assert s_under["undertrained_warning"] is True
    assert s_under["convergence_status"] == "undertrained_at_max_epoch"
    assert s_under["best_epoch"] == 5
    assert s_under["total_grad_steps"] == 180

    # 2. Konvergiertes Modell mit Early Stopping -> undertrained_warning = False
    hist_conv = {
        "loss": [0.30, 0.18, 0.14, 0.135, 0.132, 0.130],
        "val_loss": [0.25, 0.16, 0.141, 0.140, 0.142, 0.144],
        "lr": [1e-3, 1e-3, 1e-3, 1e-3, 5e-4, 5e-4],
        "max_epochs": 15,
        "stopped_early": True,
        "best_epoch": 4,
        "total_grad_steps": 1200,
    }
    s_conv = summarize_learning_curve(hist_conv)
    assert s_conv is not None
    assert s_conv["undertrained_warning"] is False
    assert s_conv["convergence_status"] == "early_stopped"
    assert s_conv["best_epoch"] == 4

    # 3. Zero-Imputation-Policy: fehlender val_loss bleibt None (niemals 0.0)
    s_no_val = summarize_learning_curve({"loss": [0.5, 0.4, 0.35]})
    assert s_no_val is not None
    assert s_no_val["val_loss"] is None
    assert s_no_val["best_val_loss"] is None
    assert s_no_val["generalization_gap_at_best"] is None
    assert s_no_val["convergence_status"] == "train_only"


def test_evaluators_persist_learning_curve_json_and_distinct_mode_plots(tmp_path: Path):
    rng = np.random.default_rng(123)
    y_bin = rng.integers(0, 2, size=80)
    p_bin = np.clip(0.2 + 0.5 * y_bin + rng.normal(0, 0.1, size=80), 0.01, 0.99)
    hist = {
        "loss": [0.62, 0.48, 0.41, 0.40, 0.399],
        "val_loss": [0.58, 0.46, 0.42, 0.419, 0.421],
        "lr": [1e-3, 1e-3, 1e-3, 5e-4, 5e-4],
        "max_epochs": 10,
        "stopped_early": True,
        "total_grad_steps": 850,
    }

    for mode in ("standard", "gradeblind"):
        ev = SurvivalEvaluator(base_dir=tmp_path, model_name="demo_seq_gru", mode=mode, temporal="prev")
        ev.evaluate_and_log(y_true=y_bin, y_prob=p_bin, history=hist, mode=mode, temporal_type="prev")

    plot_std = tmp_path / "plots" / "demo_seq_gru_standard_prev_learning_curve.png"
    plot_gb = tmp_path / "plots" / "demo_seq_gru_gradeblind_prev_learning_curve.png"
    assert plot_std.exists() and plot_std.stat().st_size > 1000
    assert plot_gb.exists() and plot_gb.stat().st_size > 1000

    # Lokale History-Persistenz (histories/*_history.json) getrennt nach Mode inkl. Rohfeldern
    hist_std_p = tmp_path / "histories" / "demo_seq_gru_standard_prev_history.json"
    hist_gb_p = tmp_path / "histories" / "demo_seq_gru_gradeblind_prev_history.json"
    assert hist_std_p.exists() and hist_gb_p.exists()
    hist_std_obj = json.loads(hist_std_p.read_text(encoding="utf-8"))
    assert hist_std_obj["history"]["loss"] == hist["loss"]
    assert hist_std_obj["summary"]["best_epoch"] == 4

    json_std = json.loads((tmp_path / "metrics" / "demo_seq_gru_standard_prev_metrics.json").read_text(encoding="utf-8"))
    assert "learning_curve" in json_std
    assert json_std["learning_curve"]["best_epoch"] == 4
    assert json_std["learning_curve"]["undertrained_warning"] is False

    # Lokale Modell-Persistenz (models/*.joblib) für klassische Estimatoren getrennt nach Mode
    from sklearn.linear_model import LogisticRegression
    clf = LogisticRegression().fit(rng.normal(size=(40, 3)), rng.integers(0, 2, size=40))
    for mode in ("standard", "gradeblind"):
        SurvivalEvaluator(base_dir=tmp_path, model_name="demo_logreg", mode=mode, temporal="flat").evaluate_and_log(
            y_true=y_bin, y_prob=p_bin, model=clf, mode=mode, temporal_type="flat"
        )
    assert (tmp_path / "models" / "demo_logreg_standard_flat.joblib").exists()
    assert (tmp_path / "models" / "demo_logreg_gradeblind_flat.joblib").exists()

    # DualHeadEvaluator mit Sub-Losses (grade_mse & pass_bce) + Modell-Bundle
    yg = rng.uniform(1.0, 5.0, size=80)
    pg = yg + rng.normal(0, 0.3, size=80)
    dh_hist = {
        **hist,
        "grade_mse": [0.9, 0.7, 0.62, 0.60, 0.59],
        "val_grade_mse": [0.88, 0.69, 0.63, 0.62, 0.63],
        "pass_bce": [0.4, 0.3, 0.25, 0.24, 0.24],
        "val_pass_bce": [0.39, 0.31, 0.26, 0.25, 0.26],
    }
    dh = DualHeadEvaluator(base_dir=tmp_path, model_name="demo_dual_gru", mode="standard", temporal="flat")
    dh_out = dh.evaluate_and_log(
        y_grade_true=yg, y_grade_pred=pg, y_pass_true=y_bin, y_pass_prob=p_bin,
        history=dh_hist, model={"pass_clf": clf},
    )
    assert "learning_curve" in dh_out
    assert "grade_mse" in dh_out["learning_curve"]["sub_losses"]
    assert (tmp_path / "plots" / "demo_dual_gru_standard_flat_learning_curve.png").exists()
    assert (tmp_path / "histories" / "demo_dual_gru_standard_flat_history.json").exists()
    assert (tmp_path / "models" / "demo_dual_gru_standard_flat.joblib").exists()


def test_prior_logit_bias_and_pytorch_trainer_history():
    torch = pytest.importorskip("torch")
    from torch.utils.data import DataLoader, TensorDataset
    from deepsupport.models.torch.sequence import PyTorchExamGRU, init_hazard_head_prior_bias
    from deepsupport.models.torch.trainer import ModelTrainer

    m = PyTorchExamGRU(feat_dim=6, hidden_dim=16, use_input_layernorm=False)
    assert isinstance(m.norm1, torch.nn.Identity)
    init_hazard_head_prior_bias(m, pi0=0.016)
    with torch.no_grad():
        # Bei Null-Aktivierungen vor dem letzten Linear-Layer entspricht sigmoid(bias) exakt pi0
        b_val = float(torch.sigmoid(m.hazard_head[-1].bias).item())
    assert b_val == pytest.approx(0.016, abs=1e-4)

    class _TinyNet(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.lin = torch.nn.Linear(4, 1)

        def compute_loss(self, batch):
            return torch.nn.functional.mse_loss(self.lin(batch["x"]).squeeze(-1), batch["y"])

    X = torch.randn(64, 4)
    y = X[:, 0] * 1.5
    loader = DataLoader(TensorDataset(X, y), batch_size=16)

    class _DictLoader:
        def __iter__(self):
            for bx, by in loader:
                yield {"x": bx, "y": by}

    tr = ModelTrainer(_TinyNet())
    h = tr.fit(_DictLoader(), _DictLoader(), epochs=4, patience=3, verbose=False)
    assert len(h["loss"]) == 4
    assert len(h["lr"]) == 4
    assert len(h["grad_norm_mean"]) == 4
    assert h["total_grad_steps"] == 16
    assert 1 <= h["best_epoch"] <= 4
