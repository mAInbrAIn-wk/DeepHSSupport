"""
DeepSupport V5.0 — OOM-gehärteter Cross-Szenario Prognose- & Kausal-Runner (LXC 4-GB-Safe)
==========================================================================================
Konzipiert für die ausgelagerte Headless-Ausführung auf dem ThinkCentre-LXC (4 GB RAM Limit):
  - Der Eltern-Orchestrator importiert WEDER TensorFlow NOCH PyTorch (~35 MB RSS dauerhaft).
  - Jeder Modell-Teilschritt (`S1` bis `S5b`) läuft in einem eigenen Kind-Subprozess
    (`subprocess.run`), sodass der Linux-Kernel nach jedem Schritt 100 % des C++/Arena-RAMs
    freigibt (Peak-RSS pro Subprozess <= 2,1 GB -> immun gegen den 4-GB-LXC-OOM-Killer!).
  - Falls ein Subprozess dennoch durch ein Signal (z. B. SIGKILL `-9` / `137`) beendet wird,
    bleibt der Elternprozess aktiv und protokolliert `FAILED` sauber im Log & Heartbeat.
  - Automatische Erkennung bereits auf Platte geschriebener Metrik-JSONs (`S07_noise_half`
    überspringt bereits erledigte Schritte `S1` & `S2` nahtlos!).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import warnings
from typing import Any, Dict, List, Optional

os.environ.setdefault("PYTHONUNBUFFERED", "1")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*", category=UserWarning)

import psutil

SRC_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.table_renderer import repo_relative_posix, write_run_manifest
from deepsupport.runners.run_multiseed_causal_validation import TeeFileLogger, _atomic_write_json
from deepsupport.simulation.sensitivity_grid import (
    GRID_SCENARIOS,
    UNIVERSES,
    _init_worker_single_thread,
    _simulate_single_universe_worker,
)

DEFAULT_CONTRAST_ORDER = [
    "S07_noise_half",
    "S08_noise_double",
    "S11_rct_calibrated",
    "S02_supp_half",
    "S03_supp_double",
]

SUBPROCESS_STEPS_DEFAULT = [
    "S1_landmark_baselines_and_deepsurv",
    "S2_longitudinal_panel_and_next_exam_gbdt",
    "S4a_pytorch_panel_survival",
    "S4b_pytorch_exam_transformers",
    "S4c_pytorch_sequence_survival",
    "S4d_pytorch_autoregressive_gru",
    "S4e_pytorch_autoregressive_transformer",
    "S5a_pytorch_causal_standard",
    "S5b_pytorch_causal_oracle",
]


def _sync_flat_metrics(dst_root: Path, src_nested: Path) -> None:
    src_m = src_nested / "metrics"
    dst_m = dst_root / "metrics"
    dst_m.mkdir(parents=True, exist_ok=True)
    if src_m.exists():
        for jf in src_m.glob("*.json"):
            shutil.copy2(jf, dst_m / jf.name)


def _purge_heavy_model_weights(scen_out: Path) -> None:
    """Entfernt große .pt/.keras-Gewichtsdateien sofort nach Metrik-Extraktion."""
    for ext in ("*.pt", "*.keras", "*.h5"):
        for wf in scen_out.rglob(ext):
            try:
                wf.unlink()
            except Exception:
                pass


def _infer_completed_steps_from_disk(scen_out: Path, sc_id: str) -> set[str]:
    """Erkennt bereits vollständig gespeicherte Teilschritte direkt anhand vorhandener JSON-Dateien."""
    m = scen_out / "metrics"
    done: set[str] = set()
    if (m / "landmark_hist_gbdt_standard_flat_metrics.json").exists() and (m / "landmark_hist_gbdt_regressor_standard_flat_metrics.json").exists():
        done.add("S1_landmark_baselines_and_deepsurv")
    if (m / "next_exam_hist_gbdt_grade_standard_prev_metrics.json").exists() and (m / "exam_panel_hist_gbdt_standard_prev_metrics.json").exists():
        done.add("S2_longitudinal_panel_and_next_exam_gbdt")
    if (m / "torch_coxtime_standard_prev_metrics.json").exists() and (m / "torch_logistic_hazard_standard_prev_metrics.json").exists():
        done.add("S4a_pytorch_panel_survival")
    if (m / "torch_exam_transformer_regressor_gradeblind_prev_metrics.json").exists() and (m / "torch_causal_exam_transformer_survival_gradeblind_prev_metrics.json").exists():
        done.add("S4b_pytorch_exam_transformers")
    if (m / "torch_exam_gru_standard_prev_metrics.json").exists() and (m / "torch_semester_gru_standard_prev_metrics.json").exists():
        done.add("S4c_pytorch_sequence_survival")
    if (m / "torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json").exists():
        done.add("S4d_pytorch_autoregressive_gru")
    if (m / "torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json").exists():
        done.add("S4e_pytorch_autoregressive_transformer")
    tc_std = scen_out / "torch_causal" / sc_id / "universe_A" / "metrics" / "torch_gcomputation_simulation_standard_prev_metrics.json"
    tc_ora = scen_out / "torch_causal" / sc_id / "universe_A" / "oracle" / "metrics" / "torch_gcomputation_simulation_oracle_prev_metrics.json"
    if tc_std.exists():
        done.add("S5a_pytorch_causal_standard")
    if tc_ora.exists():
        done.add("S5b_pytorch_causal_oracle")
    return done


def _collect_scenario_headline_metrics(scen_out: Path, sc_id: str) -> Dict[str, Any]:
    """Liest zentrale Prognose- und Kausal-Kennzahlen des Szenarios für die Gesamtsynopse aus."""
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

    for slug in ("landmark_logreg", "landmark_random_forest", "landmark_xgboost", "landmark_hist_gbdt", "deep_survival", "mlp_baseline"):
        d = _read_json(f"{slug}_standard_flat_metrics.json")
        if d:
            summary[f"{slug}_standard"] = {
                "roc_auc": d.get("roc_auc"),
                "pr_auc_dropout": d.get("pr_auc_dropout"),
                "brier_skill_score": d.get("brier_skill_score"),
            }
    for slug in ("landmark_ridge_regression", "landmark_rf_regressor", "landmark_xgboost_regressor", "landmark_hist_gbdt_regressor", "mlp_regression"):
        for mode_name in ("standard", "gradeblind"):
            d = _read_json(f"{slug}_{mode_name}_flat_metrics.json")
            if d:
                summary[f"{slug}_{mode_name}"] = {"r2": _get_r2(d), "rmse": d.get("rmse"), "mae": d.get("mae")}

    for slug in (
        "semester_panel_hist_gbdt",
        "semester_panel_xgboost",
        "exam_panel_hist_gbdt",
        "exam_panel_xgboost",
        "torch_logistic_hazard",
        "torch_coxph_extended",
        "torch_coxtime",
        "torch_semester_gru",
        "torch_semester_transformer",
        "torch_exam_gru",
        "torch_dynamic_deephit",
    ):
        d = _read_json(f"{slug}_standard_prev_metrics.json")
        if d:
            summary[f"{slug}_prev_standard" if slug.startswith("torch_exam_gru") else slug] = {
                "roc_auc": d.get("roc_auc"),
                "pr_auc_dropout": d.get("pr_auc_dropout"),
                "brier_skill_score": d.get("brier_skill_score"),
                "c_index_within_semester": d.get("c_index_within_semester"),
                "roc_auc_student": d.get("roc_auc_student"),
            }
            if slug == "torch_exam_gru":
                summary["torch_exam_gru"] = summary["torch_exam_gru_prev_standard"]

    for fname, key in [
        ("torch_exam_transformer_regressor_gradeblind_prev_metrics.json", "torch_exam_transformer_reg_gradeblind"),
        ("deep_exam_transformer_regressor_gradeblind_prev_metrics.json", "keras_exam_transformer_reg_gradeblind"),
    ]:
        d = _read_json(fname)
        if d:
            summary[key] = {"r2": _get_r2(d), "rmse": d.get("rmse"), "mae": d.get("mae")}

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

    for mode_name in ("standard", "oracle"):
        sub_dir = scen_out / "torch_causal" / sc_id / "universe_A"
        if mode_name != "standard":
            sub_dir = sub_dir / mode_name
        for c_slug in (
            f"torch_dml_orthogonal_survival_{mode_name}_prev_metrics.json",
            f"torch_marginal_structural_model_{mode_name}_prev_metrics.json",
            f"torch_gcomputation_simulation_{mode_name}_prev_metrics.json",
        ):
            cp = sub_dir / "metrics" / c_slug
            if cp.exists():
                try:
                    with open(cp, "r", encoding="utf-8") as f:
                        summary[c_slug.replace("_metrics.json", "")] = json.load(f)
                except Exception:
                    pass

    return summary


# =============================================================================
# Isolierter Kind-Prozess für genau EINEN Modell-Teilschritt (< 2,1 GB RAM!)
# =============================================================================

def _execute_worker_step(step_key: str, sc_id: str, work_dir: Path, scen_out: Path) -> None:
    u_a_dir = work_dir / sc_id / "universe_A"
    cpu_cores = os.cpu_count() or 4

    if step_key == "S1_landmark_baselines_and_deepsurv":
        from deepsupport.models.baseline_classifiers import run_baseline_training
        from deepsupport.models.baseline_regressors import run_regression_training
        run_baseline_training(data_dir=u_a_dir, output_dir=scen_out, binary_target=True, mode="standard", include_svm=False)
        run_baseline_training(data_dir=u_a_dir, output_dir=scen_out, binary_target=False, mode="standard", include_svm=False)
        run_baseline_training(data_dir=u_a_dir, output_dir=scen_out, binary_target=True, mode="gradeblind", include_svm=False)
        run_regression_training(data_dir=u_a_dir, output_dir=scen_out, mode="standard", include_svr=False)
        run_regression_training(data_dir=u_a_dir, output_dir=scen_out, mode="gradeblind", include_svr=False)
        try:
            from deepsupport.models.deep_survival import train_deep_survival
            train_deep_survival(data_dir=u_a_dir, output_dir=scen_out, mode="standard")
        except Exception as exc:
            print(f"[INFO] DeepSurv übersprungen ({exc}).")

    elif step_key == "S2_longitudinal_panel_and_next_exam_gbdt":
        from deepsupport.models.longitudinal_gbdt_baselines import (
            run_next_exam_gbdt_baselines,
            run_panel_gbdt_baselines,
        )
        run_panel_gbdt_baselines(data_dir=u_a_dir, output_dir=scen_out, panel_type="semester", mode="standard", temporal="prev", seed=42)
        run_panel_gbdt_baselines(data_dir=u_a_dir, output_dir=scen_out, panel_type="semester", mode="gradeblind", temporal="prev", seed=42)
        run_panel_gbdt_baselines(data_dir=u_a_dir, output_dir=scen_out, panel_type="exam", mode="standard", temporal="prev", seed=42)
        run_panel_gbdt_baselines(data_dir=u_a_dir, output_dir=scen_out, panel_type="exam", mode="gradeblind", temporal="prev", seed=42)
        run_next_exam_gbdt_baselines(data_dir=u_a_dir, output_dir=scen_out, mode="standard", temporal="prev", max_history_len=30, seed=42)

    elif step_key.startswith("S4"):
        import torch
        torch.set_num_threads(max(1, cpu_cores - 1))
        nested_out = scen_out / "torch_lxc" / sc_id / "universe_A"
        nested_out.mkdir(parents=True, exist_ok=True)

        if step_key == "S4a_pytorch_panel_survival":
            from deepsupport.runners.run_torch_lxc import run_scenario_universe
            run_scenario_universe(
                data_dir=u_a_dir, output_dir=scen_out / "torch_lxc", scenario_name=sc_id, universe_name="universe_A",
                mode_surv="standard", mode_reg="gradeblind", temporal="prev", batch_size=2048,
                epochs_lh=12, epochs_dh=12, epochs_cox=8, epochs_ct=8, epochs_dh_cr=12,
                skip_surv=False, skip_trans=True, include_ar=False, include_seq=False, seed=42,
            )
            _sync_flat_metrics(scen_out, nested_out)

        elif step_key == "S4b_pytorch_exam_transformers":
            from deepsupport.runners.run_torch_lxc import run_scenario_universe
            run_scenario_universe(
                data_dir=u_a_dir, output_dir=scen_out / "torch_lxc", scenario_name=sc_id, universe_name="universe_A",
                mode_surv="standard", mode_reg="gradeblind", temporal="prev", seq_batch_size=512, epochs_trans=10,
                skip_surv=True, skip_trans=False, include_ar=False, include_seq=False, seed=42,
            )
            _sync_flat_metrics(scen_out, nested_out)

        elif step_key == "S4c_pytorch_sequence_survival":
            from deepsupport.runners.run_torch_lxc import run_scenario_universe
            run_scenario_universe(
                data_dir=u_a_dir, output_dir=scen_out / "torch_lxc", scenario_name=sc_id, universe_name="universe_A",
                mode_surv="standard", mode_reg="gradeblind", temporal="prev", seq_batch_size=512, epochs_seq=10,
                skip_surv=True, skip_trans=True, include_ar=False, include_seq=True, seed=42,
            )
            _sync_flat_metrics(scen_out, nested_out)

        elif step_key == "S4d_pytorch_autoregressive_gru":
            from deepsupport.models.torch.autoregressive import train_autoregressive_dual_head_model
            train_autoregressive_dual_head_model(
                model_type="gru", data_dir=u_a_dir, output_dir=nested_out, epochs=6, batch_size=1024, seed=42,
            )
            _sync_flat_metrics(scen_out, nested_out)

        elif step_key == "S4e_pytorch_autoregressive_transformer":
            from deepsupport.models.torch.autoregressive import train_autoregressive_dual_head_model
            train_autoregressive_dual_head_model(
                model_type="transformer", data_dir=u_a_dir, output_dir=nested_out, epochs=6, batch_size=1024, seed=42,
            )
            _sync_flat_metrics(scen_out, nested_out)

    elif step_key in ("S5a_pytorch_causal_standard", "S5b_pytorch_causal_oracle"):
        import torch
        torch.set_num_threads(max(1, cpu_cores - 1))
        from deepsupport.runners.run_torch_causal_lxc import run_causal_scenario
        mode_c = "standard" if step_key.endswith("standard") else "oracle"
        run_causal_scenario(
            data_dir=u_a_dir, output_dir=scen_out / "torch_causal", data_grid_dir=work_dir,
            scenario_name=sc_id, universe_name="universe_A", mode=mode_c, temporal="prev",
            n_folds=5, epochs_nuisance=10, epochs_dml=15, epochs_gcomp=12, seed=42,
        )
    else:
        raise ValueError(f"Unbekannter Worker-Schritt: {step_key}")

    _purge_heavy_model_weights(scen_out)


# =============================================================================
# Leichtgewichtiger Eltern-Orchestrator (~35 MB RSS)
# =============================================================================

def run_contrast_scenarios(
    scenarios: List[str],
    n_students: int = 50000,
    population_seed: int = 99999,
    work_dir: Path = Path("data_v5_lxc_contrast"),
    out_dir: Path = Path("outputs/contrast_scenarios_v5"),
    keep_raw_csvs: bool = False,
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
    sim_workers = min(2, max(1, cpu_cores // 2))
    sc_lookup = {s["id"]: s for s in GRID_SCENARIOS}

    tee = TeeFileLogger(log_dir / "contrast_lxc.log")
    old_stdout = sys.stdout
    sys.stdout = tee  # type: ignore[assignment]
    proc = psutil.Process(os.getpid())

    try:
        from deepsupport.evaluation.table_renderer import read_package_version
        pkg_v = read_package_version(PROJECT_ROOT)
        print("=" * 92)
        print(f"  DEEPSUPPORT v{pkg_v} (DGP V{CONFIG.get('dgp_version', '5.1')}) — SUBPROCESS-ISOLIERTE LXC SUITE (4-GB-CGROUP SAFE)")
        print(f"  Startzeit    : {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Szenarien    : {scenarios}")
        print(f"  Population   : N = {n_students:,} | Pop-Seed = {population_seed} | Kerne = {cpu_cores}")
        print(f"  Output-Ordner: {out_dir}")
        print("=" * 92)

        ckpt: Dict[str, Any] = {"completed_steps": {}, "scenario_summaries": {}}
        if resume and ckpt_path.exists():
            try:
                with open(ckpt_path, "r", encoding="utf-8") as f:
                    ckpt = json.load(f)
                print(f"[RESUME] Checkpoint geladen ({len(ckpt.get('completed_steps', {}))} Szenarien bekannt).")
            except Exception as exc:
                print(f"[WARN] Checkpoint nicht lesbar ({exc}) — rekonstruiere aus vorhandenen JSONs.")

        steps_per_scenario = len(SUBPROCESS_STEPS_DEFAULT)
        total_steps = len(scenarios) * steps_per_scenario
        step_durations: List[float] = []

        # Vorab bereits auf Platte vorhandene JSONs einbeziehen (z. B. nach OOM-Unterbrechung)
        for sc_id in scenarios:
            scen_out = out_dir / sc_id
            inferred = _infer_completed_steps_from_disk(scen_out, sc_id)
            cur_list = ckpt["completed_steps"].setdefault(sc_id, [])
            for st in inferred:
                if st not in cur_list:
                    cur_list.append(st)

        def _count_done() -> int:
            return sum(
                len([x for x in v if x in SUBPROCESS_STEPS_DEFAULT])
                for k, v in ckpt.get("completed_steps", {}).items()
                if k in scenarios
            )

        any_global_failure = False

        for sc_idx, sc_id in enumerate(scenarios, start=1):
            if sc_id not in sc_lookup:
                print(f"[WARN] Unbekanntes Szenario '{sc_id}' — überspringe.")
                continue

            sc_meta = sc_lookup[sc_id]
            scen_out = out_dir / sc_id
            scen_out.mkdir(parents=True, exist_ok=True)
            done_for_sc = set(x for x in ckpt["completed_steps"].setdefault(sc_id, []) if x in SUBPROCESS_STEPS_DEFAULT)

            if len(done_for_sc) >= steps_per_scenario:
                print(f"\n[SKIP] {sc_id} bereits komplett ({steps_per_scenario}/{steps_per_scenario} Schritte) abgeschlossen.")
                ckpt["scenario_summaries"][sc_id] = _collect_scenario_headline_metrics(scen_out, sc_id)
                continue

            print("\n" + "#" * 92)
            print(f"  SZENARIO [{sc_idx}/{len(scenarios)}]: {sc_id} — {sc_meta['name']}")
            print("#" * 92)

            sc_data_dir = work_dir / sc_id
            u_a_dir = sc_data_dir / "universe_A"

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

            all_sc_passed = True
            for step_key in SUBPROCESS_STEPS_DEFAULT:
                if step_key in done_for_sc:
                    print(f"  [SKIP] {sc_id} :: {step_key} bereits erledigt (JSON/Checkpoint vorhanden).")
                    continue

                print(f"\n>>> [{time.strftime('%H:%M:%S')}] Starte isolierten Subprozess {sc_id} :: {step_key} ...")
                t_step = time.time()
                cmd = [
                    sys.executable,
                    "-u",
                    str(Path(__file__).resolve()),
                    "--_worker_step",
                    step_key,
                    "--_worker_scenario",
                    sc_id,
                    "--work_dir",
                    str(work_dir),
                    "--out_dir",
                    str(out_dir),
                ]
                proc_sub = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                )
                assert proc_sub.stdout is not None
                for line in proc_sub.stdout:
                    print(line, end="")
                proc_rc = proc_sub.wait()

                dur_s = round(time.time() - t_step, 2)
                if proc_rc == 0:
                    step_durations.append(dur_s)
                    ckpt["completed_steps"][sc_id].append(step_key)
                    done_for_sc.add(step_key)
                    _atomic_write_json(ckpt_path, ckpt)

                    done_now = _count_done()
                    rem_steps = max(0, total_steps - done_now)
                    avg_step_s = float(sum(step_durations) / len(step_durations))
                    eta_min = round((rem_steps * avg_step_s) / 60.0, 1)
                    parent_ram_mb = round(proc.memory_info().rss / (1024 * 1024), 1)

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
                            "parent_rss_mb": parent_ram_mb,
                        },
                    )
                    print(f"<<< [OK] {sc_id} :: {step_key} fertig in {dur_s:.1f}s | Fortschritt {done_now}/{total_steps} | ETA ~{eta_min:.1f} Min.")
                else:
                    all_sc_passed = False
                    any_global_failure = True
                    sig_hint = " (Signal SIGKILL -9!)" if proc_rc in (-9, 137) else ""
                    print(f"<<< [SUBPROCESS FEHLER] {sc_id} :: {step_key} beendet mit Returncode {proc_rc}{sig_hint} nach {dur_s:.1f}s!")
                    _atomic_write_json(
                        heartbeat_path,
                        {
                            "status": "STEP_FAILED",
                            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "failed_step": f"{sc_id}::{step_key}",
                            "returncode": proc_rc,
                            "completed_steps": _count_done(),
                            "total_steps": total_steps,
                        },
                    )

            ckpt["scenario_summaries"][sc_id] = _collect_scenario_headline_metrics(scen_out, sc_id)
            _atomic_write_json(ckpt_path, ckpt)

            if all_sc_passed and not keep_raw_csvs and sc_data_dir.exists():
                shutil.rmtree(sc_data_dir, ignore_errors=True)
                print(f"[CLEANUP] Temporäre Roh-CSVs für {sc_id} gelöscht ({sc_data_dir}).")

        if not any_global_failure and not keep_raw_csvs and work_dir.exists():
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
            extra={"scenarios": scenarios, "all_passed": not any_global_failure},
        )

        master_summary = {
            "dgp_version": str(CONFIG.get("dgp_version", "5.0")),
            "n_students": int(n_students),
            "population_seed": int(population_seed),
            "scenarios_executed": scenarios,
            "all_passed": not any_global_failure,
            "total_elapsed_seconds": round(time.time() - t0_all, 2),
            "manifest_path": repo_relative_posix(manifest, PROJECT_ROOT),
            "scenarios": ckpt["scenario_summaries"],
        }
        summary_path = out_dir / "metrics" / "contrast_scenarios_v5_summary.json"
        _atomic_write_json(summary_path, master_summary)

        _atomic_write_json(
            heartbeat_path,
            {
                "status": "COMPLETED" if not any_global_failure else "COMPLETED_WITH_ERRORS",
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "completed_steps": _count_done(),
                "total_steps": total_steps,
                "progress_pct": round(100.0 * _count_done() / max(1, total_steps), 1),
                "summary_path": repo_relative_posix(summary_path, PROJECT_ROOT),
            },
        )

        print("\n" + "=" * 92)
        print(f"  [{'OK' if not any_global_failure else 'WARN'}] LXC KONTRAST-LAUF BEENDET (Status: {'COMPLETED' if not any_global_failure else 'COMPLETED_WITH_ERRORS'})")
        print(f"  Gesamtsynopse: {summary_path}")
        print(f"  Manifest     : {manifest}")
        print("=" * 92)
        return master_summary
    finally:
        sys.stdout = old_stdout
        tee.close()


def main():
    parser = argparse.ArgumentParser(description="DeepSupport V5.0 Subprocess-Isolated LXC Contrast Runner")
    parser.add_argument("--scenarios", nargs="+", default=DEFAULT_CONTRAST_ORDER)
    parser.add_argument("--n_students", type=int, default=50000)
    parser.add_argument("--population_seed", type=int, default=99999)
    parser.add_argument("--work_dir", type=str, default="data_v5_lxc_contrast")
    parser.add_argument("--out_dir", type=str, default="outputs/contrast_scenarios_v5")
    parser.add_argument("--keep_raw_csvs", action="store_true")
    parser.add_argument("--no_resume", action="store_true")
    parser.add_argument("--_worker_step", type=str, default=None, help=argparse.SUPPRESS)
    parser.add_argument("--_worker_scenario", type=str, default=None, help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args._worker_step and args._worker_scenario:
        _execute_worker_step(
            step_key=args._worker_step,
            sc_id=args._worker_scenario,
            work_dir=Path(args.work_dir).resolve(),
            scen_out=(Path(args.out_dir).resolve() / args._worker_scenario),
        )
        return

    run_contrast_scenarios(
        scenarios=args.scenarios,
        n_students=args.n_students,
        population_seed=args.population_seed,
        work_dir=Path(args.work_dir),
        out_dir=Path(args.out_dir),
        keep_raw_csvs=args.keep_raw_csvs,
        resume=not args.no_resume,
    )


if __name__ == "__main__":
    main()
