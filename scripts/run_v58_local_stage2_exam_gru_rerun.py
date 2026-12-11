"""
AP 14.9 — Lokaler Multi-Seed-Nachlauf (R = 20): Exam-Panel XGBoost vs. PyTorch Exam-GRU (AP-13-Rezept)
======================================================================================================
Reproduziert exakt die 20 Stage-2-Populations-Seeds (`20000..20019`, `N = 20.000`, `DGP V5.1`)
mit atomarem Per-Seed-Checkpointing und vergleicht `Exam-Panel XGBoost` gepaart mit dem
kalibrierten `AP 13`-`PyTorchExamGRU`-Standardrezept (`init_prior_logit=True`,
`use_input_layernorm=False`, `include_exam_step_index=True`, `min_grad_steps=700`, `CosineAnnealingLR`).

Zerstörungsfrei: Schreibt in `outputs/overnight_v51_extensions/stage2_multiseed_dl_v57/`
und belässt `stage2_multiseed_dl_and_policy/` unberührt.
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
from typing import Any, Dict, List

import numpy as np
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.table_renderer import write_run_manifest
from deepsupport.models.longitudinal_gbdt_baselines import run_panel_gbdt_baselines
from deepsupport.models.torch.sequence import train_torch_sequence_survival_model
from deepsupport.simulation.sensitivity_grid import UNIVERSES, _simulate_single_universe_worker


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _summ(vals: List[float]) -> Dict[str, Any]:
    arr = np.asarray(vals, dtype=float)
    if len(arr) == 0:
        return {"mean": None, "sd": None, "p2_5": None, "p97_5": None, "n": 0}
    return {
        "mean": round(float(np.mean(arr)), 4),
        "sd": round(float(np.std(arr, ddof=1)), 4) if len(arr) > 1 else None,
        "p2_5": round(float(np.percentile(arr, 2.5)), 4),
        "p97_5": round(float(np.percentile(arr, 97.5)), 4),
        "share_gt_0_pct": round(100.0 * float(np.mean(arr > 0.0)), 1),
        "n": int(len(arr)),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="AP 14.9 Stage-2 Exam-GRU (AP-13-Rezept) vs. Exam-Panel XGBoost (R=20)")
    ap.add_argument("--n_seeds", type=int, default=20)
    ap.add_argument("--n_students", type=int, default=20000)
    ap.add_argument("--base_seed", type=int, default=20000)
    ap.add_argument("--n_threads", type=int, default=6)
    ap.add_argument("--out_dir", type=str, default="outputs/overnight_v51_extensions/stage2_multiseed_dl_v57")
    ap.add_argument("--tmp_dir", type=str, default="data_v51_overnight_tmp/stage2_exam_gru_v57")
    ap.add_argument("--require_clean_code", action="store_true")
    args = ap.parse_args()

    torch.set_num_threads(max(1, int(args.n_threads)))
    out_dir = (PROJECT_ROOT / args.out_dir).resolve() if not Path(args.out_dir).is_absolute() else Path(args.out_dir)
    tmp_root = (PROJECT_ROOT / args.tmp_dir).resolve() if not Path(args.tmp_dir).is_absolute() else Path(args.tmp_dir)
    per_seed_dir = out_dir / "per_seed"
    per_seed_dir.mkdir(parents=True, exist_ok=True)
    tmp_root.mkdir(parents=True, exist_ok=True)

    # Fail-fast Manifest-Prüfung falls --require_clean_code gesetzt
    from deepsupport.evaluation.table_renderer import assert_clean_code_if_required
    assert_clean_code_if_required(PROJECT_ROOT, require_clean_code=bool(args.require_clean_code))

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

        print(f"\n>>> [{time.strftime('%H:%M:%S')}] Seed {s_idx + 1:02d}/{args.n_seeds} (pop_seed={pop_seed}, N={args.n_students:,}) ...", flush=True)
        _simulate_single_universe_worker((scen_name, "A", UNIVERSES["A"], cfg_s, pop_seed, True, str(tmp_root)))
        aggregiere_daten(u_a_dir, backend="duckdb")

        seed_artifact_dir = out_dir / "per_seed_artifacts" / scen_name
        ex_gbdt = run_panel_gbdt_baselines(
            data_dir=u_a_dir, output_dir=seed_artifact_dir, panel_type="exam", mode="standard", temporal="prev", seed=42
        )
        ex_gru = train_torch_sequence_survival_model(
            model_type="exam_gru",
            data_dir=u_a_dir,
            output_dir=seed_artifact_dir,
            mode="standard",
            temporal="prev",
            epochs=18,
            batch_size=512,
            lr=3.0e-3,
            patience=7,
            seed=42,
            init_prior_logit=True,
            min_grad_steps=700,
            use_input_layernorm=False,
            include_exam_step_index=True,
            scheduler_type="cosine",
        )

        xgb_m = ex_gbdt["exam_panel_xgboost"]
        gru_m = ex_gru["metrics"]
        lc = gru_m.get("learning_curve") or {}

        xgb_auc = float(xgb_m["roc_auc"])
        gru_auc = float(gru_m["Step_ROC_AUC"])
        xgb_pr = float(xgb_m["pr_auc_dropout"])
        gru_pr = float(gru_m["Step_PR_AUC"])
        xgb_bss = float(xgb_m["brier_skill_score"])
        gru_pi0 = float(xgb_m["dropout_prevalence_pi0"])
        gru_bss = float(1.0 - float(gru_m["Step_Brier_Score"]) / max(gru_pi0 * (1.0 - gru_pi0), 1e-9))

        rec = {
            "seed_idx": s_idx,
            "population_seed": pop_seed,
            "n_students": int(args.n_students),
            "elapsed_s": round(time.time() - t0_s, 2),
            "exam_xgboost_roc_auc": round(xgb_auc, 6),
            "exam_gru_roc_auc": round(gru_auc, 6),
            "delta_gru_minus_xgb_auc": round(gru_auc - xgb_auc, 6),
            "exam_xgboost_pr_auc": round(xgb_pr, 6),
            "exam_gru_pr_auc": round(gru_pr, 6),
            "delta_gru_minus_xgb_pr_auc": round(gru_pr - xgb_pr, 6),
            "exam_xgboost_bss": round(xgb_bss, 6),
            "exam_gru_bss": round(gru_bss, 6),
            "delta_gru_minus_xgb_bss": round(gru_bss - xgb_bss, 6),
            "exam_xgboost_student_roc_auc": round(float(xgb_m["roc_auc_student"]), 6),
            "exam_gru_student_roc_auc": round(float(gru_m["Student_ROC_AUC"]), 6),
            "gru_convergence_status": lc.get("convergence_status"),
            "gru_undertrained_warning": lc.get("undertrained_warning"),
            "gru_best_epoch": lc.get("best_epoch"),
            "gru_total_grad_steps": lc.get("total_grad_steps"),
        }
        _atomic_write_json(rec_file, rec)
        records.append(rec)

        # Roh-CSVs für diesen Seed wieder aufräumen (Metriken, Plots, lokale Models/Histories bleiben erhalten)
        shutil.rmtree(scen_dir, ignore_errors=True)
        print(
            f"  [OK] Seed {pop_seed}: Step-AUC GRU={gru_auc:.4f} vs XGB={xgb_auc:.4f} (Δ={gru_auc - xgb_auc:+.4f}) "
            f"| PR-AUC GRU={gru_pr:.4f} vs XGB={xgb_pr:.4f} | Status={lc.get('convergence_status')} ({rec['elapsed_s']:.1f}s)",
            flush=True,
        )

    summary = {
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "recipe": {
            "init_prior_logit": True,
            "use_input_layernorm": False,
            "include_exam_step_index": True,
            "min_grad_steps": 700,
            "scheduler_type": "cosine",
            "batch_size": 512,
            "lr": 3.0e-3,
        },
        "n_completed_seeds": len(records),
        "n_students_per_seed": int(args.n_students),
        "base_seed": int(args.base_seed),
        "exam_panel_survival_v57": {
            "exam_xgboost_roc_auc": _summ([r["exam_xgboost_roc_auc"] for r in records]),
            "exam_gru_roc_auc": _summ([r["exam_gru_roc_auc"] for r in records]),
            "delta_gru_minus_xgb_auc": _summ([r["delta_gru_minus_xgb_auc"] for r in records]),
            "exam_xgboost_pr_auc": _summ([r["exam_xgboost_pr_auc"] for r in records]),
            "exam_gru_pr_auc": _summ([r["exam_gru_pr_auc"] for r in records]),
            "delta_gru_minus_xgb_pr_auc": _summ([r["delta_gru_minus_xgb_pr_auc"] for r in records]),
            "exam_xgboost_bss": _summ([r["exam_xgboost_bss"] for r in records]),
            "exam_gru_bss": _summ([r["exam_gru_bss"] for r in records]),
            "delta_gru_minus_xgb_bss": _summ([r["delta_gru_minus_xgb_bss"] for r in records]),
            "exam_xgboost_student_roc_auc": _summ([r["exam_xgboost_student_roc_auc"] for r in records]),
            "exam_gru_student_roc_auc": _summ([r["exam_gru_student_roc_auc"] for r in records]),
            "n_undertrained_warnings": int(sum(1 for r in records if r.get("gru_undertrained_warning"))),
        },
        "total_elapsed_s": round(time.time() - t0_all, 2),
        "seed_records": records,
    }
    _atomic_write_json(out_dir / "stage2_exam_gru_v57_summary.json", summary)
    write_run_manifest(
        out_dir,
        run_id="stage2_exam_gru_v57_ap14_9",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=int(args.base_seed),
        split_seed=42,
        n_students=int(args.n_students),
        project_root=PROJECT_ROOT,
        require_clean_code=bool(args.require_clean_code),
        extra={"n_seeds": len(records), "recipe": summary["recipe"]},
    )
    print("\n" + "=" * 84)
    print("  [OK] AP 14.9 STAGE-2 EXAM-GRU (AP-13-REZEPT) R=20 ABGESCHLOSSEN")
    s_ex = summary["exam_panel_survival_v57"]
    print(f"  Step ROC-AUC : GRU={s_ex['exam_gru_roc_auc']['mean']:.4f} vs XGB={s_ex['exam_xgboost_roc_auc']['mean']:.4f} (Δ={s_ex['delta_gru_minus_xgb_auc']['mean']:+.4f})")
    print(f"  Step PR-AUC  : GRU={s_ex['exam_gru_pr_auc']['mean']:.4f} vs XGB={s_ex['exam_xgboost_pr_auc']['mean']:.4f} (Δ={s_ex['delta_gru_minus_xgb_pr_auc']['mean']:+.4f})")
    print(f"  Step BSS     : GRU={s_ex['exam_gru_bss']['mean']:.4f} vs XGB={s_ex['exam_xgboost_bss']['mean']:.4f} (Δ={s_ex['delta_gru_minus_xgb_bss']['mean']:+.4f})")
    print("=" * 84, flush=True)


if __name__ == "__main__":
    main()
