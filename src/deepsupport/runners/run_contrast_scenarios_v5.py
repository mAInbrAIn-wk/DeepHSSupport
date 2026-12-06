"""
DeepSupport V5.0 — Autarker Cross-Szenario Prognose- & Kausal-Runner (Kontrastszenarien)
========================================================================================
Konzipiert für die ausgelagerte Headless-Ausführung auf dem ThinkCentre-LXC (8 Kerne):
Rechnet die Vorhersage- und Kausal-Kernmodelle über die 5 zentralen Kontrastszenarien
(mit Prioritätsreihenfolge S07, S08, S11 -> S02, S03):
  1. `S07_noise_half`     : Prüfungsrauschen halbiert (0.09 statt 0.18) -> Signal-Obergrenze
  2. `S08_noise_double`   : Prüfungsrauschen verdoppelt (0.36 statt 0.18) -> Rausch-Stresstest
  3. `S11_rct_calibrated` : Kalibriertes RCT (zufällige Support-Vergabe) -> Null-Confounding
  4. `S02_supp_half`      : Support-Wirkung halbiert (Multiplikator 2.5 statt 5.0)
  5. `S03_supp_double`    : Support-Wirkung verdoppelt (Multiplikator 10.0 statt 5.0)

Eigenschaften:
  - Deterministische Vor-Ort-Erzeugung von `universe_A` & `universe_B` (N = 50.000, Seed = 99999)
  - Sofortige Bereinigung temporärer Roh-CSVs nach Abschluss jedes Szenarios (~0 GB Plattenballast)
  - Ungepuffertes Dual-Logging (`TeeFileLogger` -> `outputs/contrast_scenarios_v5/logs/contrast_lxc.log`)
  - Atomares Step-Level-Checkpointing (`checkpoints/contrast_checkpoint.json`) + Auto-Resume
  - Live-Heartbeat (`logs/contrast_heartbeat.json`) mit Fortschritt, RAM, Laufzeit und ETA
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
import os
from pathlib import Path
import shutil
import sys
import time
from typing import Any, Callable, Dict, List, Optional

os.environ.setdefault("PYTHONUNBUFFERED", "1")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import psutil
import torch

SRC_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.table_renderer import write_run_manifest
from deepsupport.models.baseline_classifiers import run_baseline_training
from deepsupport.models.baseline_regressors import run_regression_training
from deepsupport.models.longitudinal_gbdt_baselines import (
    run_next_exam_gbdt_baselines,
    run_panel_gbdt_baselines,
)
from deepsupport.runners.run_multiseed_causal_validation import TeeFileLogger, _atomic_write_json
from deepsupport.runners.run_torch_causal_lxc import run_causal_scenario
from deepsupport.runners.run_torch_lxc import run_scenario_universe
from deepsupport.simulation.sensitivity_grid import (
    GRID_SCENARIOS,
    UNIVERSES,
    _init_worker_single_thread,
    _simulate_single_universe_worker,
)

try:
    from deepsupport.models import deep_transformer_regression
    from deepsupport.models.deep_survival import train_deep_survival
    from deepsupport.models.exam_gru import train_recurrent_exam_survival_model
    from deepsupport.models.exam_transformer import train_transformer_exam_survival
    from deepsupport.models.semester_gru import train_recurrent_survival_model
    from deepsupport.models.semester_transformer import train_transformer_survival
    HAS_TENSORFLOW = True
except Exception:
    HAS_TENSORFLOW = False

DEFAULT_CONTRAST_ORDER = [
    "S07_noise_half",
    "S08_noise_double",
    "S11_rct_calibrated",
    "S02_supp_half",
    "S03_supp_double",
]


def _sync_flat_metrics(dst_root: Path, src_nested: Path) -> None:
    src_m = src_nested / "metrics"
    dst_m = dst_root / "metrics"
    dst_m.mkdir(parents=True, exist_ok=True)
    if src_m.exists():
        for jf in src_m.glob("*.json"):
            shutil.copy2(jf, dst_m / jf.name)


def _purge_heavy_model_weights(scen_out: Path) -> None:
    """Entfernt große .pt/.keras-Gewichtsdateien sofort nach Metrik-Extraktion, um LXC-Speicher schlank zu halten."""
    for ext in ("*.pt", "*.keras", "*.h5"):
        for wf in scen_out.rglob(ext):
            try:
                wf.unlink()
            except Exception:
                pass


def _collect_scenario_headline_metrics(scen_out: Path) -> Dict[str, Any]:
    """Liest zentrale Prognose- und Kausal-Kennzahlen des Szenarios für die kompakte Gesamtsynopse aus."""
    m_dir = scen_out / "metrics"
    summary: Dict[str, Any] = {}

    def _read_json(fname: str) -> Dict[str, Any]:
        p = m_dir / fname
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _get_r2(d: Dict[str, Any]) -> Optional[float]:
        return d.get("r2") if d.get("r2") is not None else d.get("r2_score")

    # 1. Landmark Binary & GPA Regression (LogReg / RF / HistGBDT / XGBoost / DeepSurv)
    for slug in ("landmark_logreg", "landmark_random_forest", "landmark_xgboost", "landmark_hist_gbdt", "deep_survival", "mlp_baseline"):
        d = _read_json(f"{slug}_standard_flat_metrics.json")
        if d:
            summary[f"{slug}_standard"] = {
                "roc_auc": d.get("roc_auc"),
                "pr_auc_dropout": d.get("pr_auc_dropout"),
                "brier_skill_score": d.get("brier_skill_score"),
            }
    for slug in ("landmark_ridge_regression", "landmark_rf_regressor", "landmark_xgboost_regressor", "landmark_hist_gbdt_regressor", "mlp_regression"):
        for m in ("standard", "gradeblind"):
            d = _read_json(f"{slug}_{m}_flat_metrics.json")
            if d:
                summary[f"{slug}_{m}"] = {"r2": _get_r2(d), "rmse": d.get("rmse"), "mae": d.get("mae")}

    # 2. Longitudinal Panel & Sequence Survival
    for slug in (
        "semester_panel_hist_gbdt",
        "semester_panel_xgboost",
        "exam_panel_hist_gbdt",
        "exam_panel_xgboost",
        "recurrent_survival_gru",
        "transformer_survival",
        "recurrent_exam_survival",
        "transformer_exam_survival",
        "torch_logistic_hazard",
        "torch_coxtime",
        "torch_semester_gru_prev_standard",
        "torch_semester_transformer_prev_standard",
        "torch_exam_gru_prev_standard",
    ):
        d = _read_json(f"{slug}_standard_prev_metrics.json")
        if d:
            summary[slug] = {
                "roc_auc": d.get("roc_auc"),
                "pr_auc_dropout": d.get("pr_auc_dropout"),
                "brier_skill_score": d.get("brier_skill_score"),
                "c_index_within_semester": d.get("c_index_within_semester"),
                "roc_auc_student": d.get("roc_auc_student"),
            }

    # 3. Gradeblind Sequence GPA Regressors
    for fname, key in [
        ("deep_exam_transformer_regressor_gradeblind_prev_metrics.json", "keras_exam_transformer_reg_gradeblind"),
        ("torch_exam_transformer_regressor_gradeblind_prev_metrics.json", "torch_exam_transformer_reg_gradeblind"),
    ]:
        d = _read_json(fname)
        if d:
            summary[key] = {"r2": _get_r2(d), "rmse": d.get("rmse"), "mae": d.get("mae")}

    # 4. Family 4 Next-Exam Dual-Head (GBDT vs. PyTorch GRU & Transformer)
    for prefix in (
        "next_exam_hist_gbdt",
        "next_exam_xgboost",
        "torch_autoregressive_next_exam_gru",
        "torch_autoregressive_next_exam_transformer",
    ):
        dg = _read_json(f"{prefix}_grade_standard_prev_metrics.json") or _read_json(f"{prefix}_grade_standard_flat_metrics.json")
        dp = _read_json(f"{prefix}_pass_standard_prev_metrics.json") or _read_json(f"{prefix}_pass_standard_flat_metrics.json")
        if dg or dp:
            summary[prefix] = {
                "grade_r2": _get_r2(dg),
                "grade_rmse": dg.get("rmse"),
                "pass_roc_auc": dp.get("roc_auc"),
                "fail_pr_auc_class_0": dp.get("pr_auc_class_0"),
                "pass_brier_skill_score": dp.get("brier_skill_score"),
            }

    # 5. PyTorch Causal Suite (DML, MSM, G-Comp)
    for mode in ("standard", "oracle"):
        sub_dir = scen_out / "torch_causal" / scen_out.name / "universe_A"
        if mode != "standard":
            sub_dir = sub_dir / mode
        for c_slug in (
            f"torch_dml_orthogonal_survival_{mode}_prev_metrics.json",
            f"torch_marginal_structural_model_{mode}_prev_metrics.json",
            f"torch_gcomputation_simulation_{mode}_prev_metrics.json",
        ):
            cp = sub_dir / "metrics" / c_slug
            if cp.exists():
                try:
                    with open(cp, "r", encoding="utf-8") as f:
                        summary[c_slug.replace("_metrics.json", "")] = json.load(f)
                except Exception:
                    pass

    return summary


def run_contrast_scenarios(
    scenarios: List[str],
    n_students: int = 50000,
    population_seed: int = 99999,
    work_dir: Path = Path("data_v5_lxc_contrast"),
    out_dir: Path = Path("outputs/contrast_scenarios_v5"),
    keep_raw_csvs: bool = False,
    include_keras_seq: bool = False,
    resume: bool = True,
) -> Dict[str, Any]:
    t0_all = time.time()
    work_dir = Path(work_dir).resolve()
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    log_dir = out_dir / "logs"
    ckpt_path = out_dir / "checkpoints" / "contrast_checkpoint.json"
    heartbeat_path = log_dir / "contrast_heartbeat.json"

    cpu_cores = os.cpu_count() or 4
    torch_threads = max(1, cpu_cores - 1)
    torch.set_num_threads(torch_threads)
    sim_workers = min(2, max(1, cpu_cores // 2))

    sc_lookup = {s["id"]: s for s in GRID_SCENARIOS}

    tee = TeeFileLogger(log_dir / "contrast_lxc.log")
    old_stdout = sys.stdout
    sys.stdout = tee  # type: ignore[assignment]
    proc = psutil.Process(os.getpid())

    try:
        print("=" * 90)
        print("  DEEPSUPPORT V5.0 — CROSS-SZENARIO PROGNOSE- & KAUSAL-SUITE (LXC RUNNER)")
        print(f"  Startzeit    : {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Szenarien    : {scenarios}")
        print(f"  Population   : N = {n_students:,} | Pop-Seed = {population_seed} | Torch-Threads = {torch_threads}/{cpu_cores}")
        print(f"  TensorFlow   : {'verfügbar' if HAS_TENSORFLOW else 'nicht installiert (nutze PyTorch + GBDT/Sklearn)'} | Keras-Seq = {include_keras_seq}")
        print(f"  Output-Ordner: {out_dir}")
        print("=" * 90)

        ckpt: Dict[str, Any] = {"completed_steps": {}, "scenario_summaries": {}}
        if resume and ckpt_path.exists():
            try:
                with open(ckpt_path, "r", encoding="utf-8") as f:
                    ckpt = json.load(f)
                print(f"[RESUME] Checkpoint geladen ({len(ckpt.get('completed_steps', {}))} Szenarien mit Fortschritt).")
            except Exception as exc:
                print(f"[WARN] Checkpoint nicht lesbar ({exc}) — starte frisch.")

        use_keras_seq = bool(include_keras_seq and HAS_TENSORFLOW)
        steps_per_scenario = 5 if use_keras_seq else 4
        total_steps = len(scenarios) * steps_per_scenario
        step_durations: List[float] = []

        def _count_done() -> int:
            return sum(len(v) for k, v in ckpt.get("completed_steps", {}).items() if k in scenarios)

        for sc_idx, sc_id in enumerate(scenarios, start=1):
            if sc_id not in sc_lookup:
                print(f"[WARN] Unbekanntes Szenario '{sc_id}' — überspringe.")
                continue

            sc_meta = sc_lookup[sc_id]
            done_for_sc = set(ckpt["completed_steps"].setdefault(sc_id, []))
            scen_out = out_dir / sc_id
            scen_out.mkdir(parents=True, exist_ok=True)

            if len(done_for_sc) >= steps_per_scenario:
                print(f"\n[SKIP] {sc_id} bereits komplett ({steps_per_scenario}/{steps_per_scenario} Schritte) abgeschlossen.")
                ckpt["scenario_summaries"][sc_id] = _collect_scenario_headline_metrics(scen_out)
                continue

            print("\n" + "#" * 90)
            print(f"  SZENARIO [{sc_idx}/{len(scenarios)}]: {sc_id} — {sc_meta['name']}")
            print("#" * 90)

            # 1. Deterministische Vor-Ort-Simulation von Universe A & B (falls noch nicht vorhanden)
            sc_data_dir = work_dir / sc_id
            u_a_dir = sc_data_dir / "universe_A"
            u_b_dir = sc_data_dir / "universe_B"

            cfg_sc = copy.deepcopy(CONFIG)
            cfg_sc["n_studierende"] = int(n_students)
            cfg_sc["log_every_n_studis"] = 25000
            cfg_sc.update(sc_meta["override"])

            sim_tasks = []
            for u_k in ("A", "B"):
                if not ((sc_data_dir / f"universe_{u_k}" / "abschluesse.csv").exists()):
                    sim_tasks.append((sc_id, u_k, UNIVERSES[u_k], cfg_sc, population_seed, True, str(work_dir)))

            if sim_tasks:
                t_sim0 = time.time()
                print(f"[SIM] Erzeuge {[t[1] for t in sim_tasks]} für {sc_id} (N={n_students:,}) ...")
                with ProcessPoolExecutor(max_workers=sim_workers, initializer=_init_worker_single_thread) as ex:
                    futs = [ex.submit(_simulate_single_universe_worker, t) for t in sim_tasks]
                    for fut in as_completed(futs):
                        r_u = fut.result()
                        print(
                            f"  [SIM OK] {sc_id} Uni {r_u['universe_key']} in {r_u['calc_duration_sec']:.1f}s "
                            f"(Drop={r_u['dropout_rate']*100:.2f}%, Grad={r_u['grad_rate']*100:.2f}%)"
                        )
                print(f"[SIM] Rohdaten fertig in {time.time() - t_sim0:.1f}s.")

            if not (u_a_dir / "agg_abschluesse.csv").exists():
                aggregiere_daten(u_a_dir, backend="duckdb")

            # Definierte Modellsäulen pro Kontrastszenario
            def _run_s1(ua=u_a_dir, so=scen_out):
                run_baseline_training(data_dir=ua, output_dir=so, binary_target=True, mode="standard", include_svm=False)
                run_baseline_training(data_dir=ua, output_dir=so, binary_target=False, mode="standard", include_svm=False)
                run_baseline_training(data_dir=ua, output_dir=so, binary_target=True, mode="gradeblind", include_svm=False)
                run_regression_training(data_dir=ua, output_dir=so, mode="standard", include_svr=False)
                run_regression_training(data_dir=ua, output_dir=so, mode="gradeblind", include_svr=False)
                if HAS_TENSORFLOW:
                    train_deep_survival(data_dir=ua, output_dir=so, mode="standard")

            step_plan: List[tuple[str, Callable[[], Any]]] = [
                ("S1_landmark_baselines_and_deepsurv", _run_s1),
                (
                    "S2_longitudinal_panel_and_next_exam_gbdt",
                    lambda ua=u_a_dir, so=scen_out: (
                        run_panel_gbdt_baselines(data_dir=ua, output_dir=so, panel_type="semester", mode="standard", temporal="prev", seed=42),
                        run_panel_gbdt_baselines(data_dir=ua, output_dir=so, panel_type="semester", mode="gradeblind", temporal="prev", seed=42),
                        run_panel_gbdt_baselines(data_dir=ua, output_dir=so, panel_type="exam", mode="standard", temporal="prev", seed=42),
                        run_panel_gbdt_baselines(data_dir=ua, output_dir=so, panel_type="exam", mode="gradeblind", temporal="prev", seed=42),
                        run_next_exam_gbdt_baselines(data_dir=ua, output_dir=so, mode="standard", temporal="prev", max_history_len=30, seed=42),
                    ),
                ),
            ]
            if use_keras_seq:
                step_plan.append(
                    (
                        "S3_keras_sequence_and_transformer_suite",
                        lambda ua=u_a_dir, so=scen_out: (
                            train_recurrent_survival_model(data_dir=ua, output_dir=so, max_semesters=16, temporal="prev", mode="standard", epochs=20, batch_size=512),
                            train_transformer_survival(data_dir=ua, output_dir=so, max_semesters=16, temporal="prev", mode="standard", epochs=15, batch_size=512),
                            train_recurrent_exam_survival_model(data_dir=ua, output_dir=so, max_exams=40, temporal="prev", mode="standard", epochs=12, batch_size=512),
                            train_transformer_exam_survival(data_dir=ua, output_dir=so, max_exams=40, temporal="prev", mode="standard", epochs=10, batch_size=512),
                            deep_transformer_regression.train_deep_transformer_models(data_dir=ua, output_dir=so, temporal="prev", mode="gradeblind", epochs=12, batch_size=512),
                        ),
                    )
                )
            step_plan.extend([
                (
                    "S4_pytorch_panel_seq_and_autoregressive_suite",
                    lambda ua=u_a_dir, so=scen_out, sid=sc_id: (
                        run_scenario_universe(
                            data_dir=ua,
                            output_dir=so / "torch_lxc",
                            scenario_name=sid,
                            universe_name="universe_A",
                            mode_surv="standard",
                            mode_reg="gradeblind",
                            temporal="prev",
                            batch_size=2048,
                            seq_batch_size=512,
                            ar_batch_size=1024,
                            epochs_lh=12,
                            epochs_dh=12,
                            epochs_cox=8,
                            epochs_ct=8,
                            epochs_dh_cr=12,
                            epochs_trans=10,
                            epochs_ar=6,
                            epochs_seq=10,
                            skip_surv=False,
                            skip_trans=False,
                            include_ar=True,
                            include_seq=True,
                            seed=42,
                        ),
                        _sync_flat_metrics(so, so / "torch_lxc" / sid / "universe_A"),
                    ),
                ),
                (
                    "S5_pytorch_causal_dml_msm_gcomp_suite",
                    lambda ua=u_a_dir, so=scen_out, sid=sc_id: (
                        run_causal_scenario(
                            data_dir=ua,
                            output_dir=so / "torch_causal",
                            data_grid_dir=work_dir,
                            scenario_name=sid,
                            universe_name="universe_A",
                            mode="standard",
                            temporal="prev",
                            n_folds=5,
                            epochs_nuisance=10,
                            epochs_dml=15,
                            epochs_gcomp=12,
                            seed=42,
                        ),
                        run_causal_scenario(
                            data_dir=ua,
                            output_dir=so / "torch_causal",
                            data_grid_dir=work_dir,
                            scenario_name=sid,
                            universe_name="universe_A",
                            mode="oracle",
                            temporal="prev",
                            n_folds=5,
                            epochs_nuisance=10,
                            epochs_dml=15,
                            epochs_gcomp=12,
                            seed=42,
                        ),
                    ),
                ),
            ])

            all_sc_passed = True
            for step_key, step_fn in step_plan:
                if step_key in done_for_sc:
                    print(f"  [SKIP] {sc_id} :: {step_key} bereits im Checkpoint.")
                    continue

                print(f"\n>>> [{time.strftime('%H:%M:%S')}] Starte {sc_id} :: {step_key} ...")
                t_step = time.time()
                try:
                    step_fn()
                    dur_s = round(time.time() - t_step, 2)
                    step_durations.append(dur_s)
                    _purge_heavy_model_weights(scen_out)

                    ckpt["completed_steps"][sc_id].append(step_key)
                    done_for_sc.add(step_key)
                    _atomic_write_json(ckpt_path, ckpt)

                    done_now = _count_done()
                    rem_steps = max(0, total_steps - done_now)
                    avg_step_s = float(sum(step_durations) / len(step_durations))
                    eta_min = round((rem_steps * avg_step_s) / 60.0, 1)
                    ram_mb = round(proc.memory_info().rss / (1024 * 1024), 1)

                    _atomic_write_json(
                        heartbeat_path,
                        {
                            "status": "RUNNING" if done_now < total_steps else "COMPLETED",
                            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "current_scenario": sc_id,
                            "last_completed_step": f"{sc_id}::{step_key}",
                            "completed_steps": done_now,
                            "total_steps": total_steps,
                            "progress_pct": round(100.0 * done_now / max(1, total_steps), 1),
                            "last_step_duration_s": dur_s,
                            "eta_minutes": eta_min,
                            "ram_rss_mb": ram_mb,
                        },
                    )
                    print(f"<<< [OK] {sc_id} :: {step_key} fertig in {dur_s:.1f}s | Fortschritt {done_now}/{total_steps} | ETA ~{eta_min:.1f} Min.")
                except Exception as exc:
                    all_sc_passed = False
                    print(f"<<< [FEHLER] {sc_id} :: {step_key} fehlgeschlagen: {exc}")
                    import traceback
                    traceback.print_exc()

            ckpt["scenario_summaries"][sc_id] = _collect_scenario_headline_metrics(scen_out)
            _atomic_write_json(ckpt_path, ckpt)

            if all_sc_passed and not keep_raw_csvs and sc_data_dir.exists():
                shutil.rmtree(sc_data_dir, ignore_errors=True)
                print(f"[CLEANUP] Temporäre Roh-CSVs für {sc_id} gelöscht ({sc_data_dir}).")

        if not keep_raw_csvs and work_dir.exists():
            try:
                if not any(work_dir.iterdir()):
                    work_dir.rmdir()
            except Exception:
                pass

        manifest = write_run_manifest(
            out_dir,
            run_id="contrast_scenarios_v5_predictive_and_causal",
            dgp_version=str(CONFIG.get("dgp_version", "5.0")),
            config=CONFIG,
            population_seed=population_seed,
            split_seed=42,
            n_students=n_students,
            project_root=PROJECT_ROOT,
            extra={"scenarios": scenarios},
        )

        master_summary = {
            "dgp_version": str(CONFIG.get("dgp_version", "5.0")),
            "n_students": int(n_students),
            "population_seed": int(population_seed),
            "scenarios_executed": scenarios,
            "total_elapsed_seconds": round(time.time() - t0_all, 2),
            "manifest_path": str(manifest).replace("\\", "/"),
            "scenarios": ckpt["scenario_summaries"],
        }
        summary_path = out_dir / "metrics" / "contrast_scenarios_v5_summary.json"
        _atomic_write_json(summary_path, master_summary)

        print("\n" + "=" * 90)
        print("  [OK] ALLE KONTRASTSZENARIEN ABGESCHLOSSEN!")
        print(f"  Gesamtsynopse: {summary_path}")
        print(f"  Manifest     : {manifest}")
        print("=" * 90)
        return master_summary
    finally:
        sys.stdout = old_stdout
        tee.close()


def main():
    parser = argparse.ArgumentParser(description="DeepSupport V5.0 LXC Contrast Scenarios Runner")
    parser.add_argument(
        "--scenarios",
        nargs="+",
        default=DEFAULT_CONTRAST_ORDER,
        help="Liste der Kontrastszenarien (Standard: S07 S08 S11 S02 S03)",
    )
    parser.add_argument("--n_students", type=int, default=50000)
    parser.add_argument("--population_seed", type=int, default=99999)
    parser.add_argument("--work_dir", type=str, default="data_v5_lxc_contrast")
    parser.add_argument("--out_dir", type=str, default="outputs/contrast_scenarios_v5")
    parser.add_argument("--keep_raw_csvs", action="store_true")
    parser.add_argument("--include_keras_seq", action="store_true", help="Optional zusätzlich Keras-Sequenzmodelle rechnen")
    parser.add_argument("--no_resume", action="store_true")
    args = parser.parse_args()

    run_contrast_scenarios(
        scenarios=args.scenarios,
        n_students=args.n_students,
        population_seed=args.population_seed,
        work_dir=Path(args.work_dir),
        out_dir=Path(args.out_dir),
        keep_raw_csvs=args.keep_raw_csvs,
        include_keras_seq=args.include_keras_seq,
        resume=not args.no_resume,
    )


if __name__ == "__main__":
    main()
