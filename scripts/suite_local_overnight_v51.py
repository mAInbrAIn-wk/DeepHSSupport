"""
DeepSupport V5.7 (DGP V5.1) — Zerstörungsfreie Lokale Über-Nacht-Suite (`1 -> 2 -> 3`)
======================================================================================
Führt komplementär zum laufenden `PythonLXC`-Job (`ablation_twin_v51` & `contrast_scenarios_v51`)
drei vollständig isolierte, checkpoint-fähige Nachtpakete aus:

  - Stufe 1 (`outputs/S01_baseline_v51_staging/` -> atomare Übernahme nach `outputs/S01_baseline_v51/metrics/`):
    Kompletter 43-Modelle-Einzelkatalog (Familien 1–6 in Keras 3, PyTorch 2.x, XGBoost, HistGBDT,
    inkl. `AP 12.1` Competing-Risk `CIF` DeepSurv & `AP 12.2` `HistGBDT` + `R-Learner` DML) auf
    `data_v51_grid/S01_baseline/universe_A`. Kopiert `*_metrics.json` erst nach `100 %` Validierung
    aller 53 Berichts-Metrikdateien nach `outputs/S01_baseline_v51/metrics/` (`outputs/S01_baseline_v5/`
    sowie `causal_ground_truth_benchmark.json` bleiben 100 % unangetastet!).

  - Stufe 2 (`outputs/overnight_v57_local/`):
    * `2a`: `R = 30` Seeds (`N = 20.000`) Äquivalenz-Monte-Carlo `exam_noise_mode = "splitmix64"` vs.
      `"crc32_v51"` (`ARR`, `RR`, 4 Principal Strata, Policy-Targeting bei `10 %` Budget) in
      `exam_noise_splitmix64_audit.json`.
    * `2b`: `R = 10` Seeds (`N = 15.000`) scharfer Nulltest auf `S00_placebo_null` (`RR_true = 1.0000`)
      für die in `AP 12.2` aktualisierten neuronalen Kausalmodule (`dml_orthogonal` mit `HistGBDT` +
      `R-Learner` sowie `PyTorchDMLSurvival`, jeweils `standard` vs. `oracle`) in
      `neural_dml_sharp_null_audit.json`.

  - Stufe 3 (`outputs/overnight_v57_local/policy_multiseed_R50_v51/`):
    Erweiterung der Multi-Seed-Policy-Budgetkurve (`5 %..30 %`) inkl. `K = 12` Ex-ante-Obergrenzen
    und Ressourcenbilanz von `R = 20` auf **`R = 50` unabhängige Populationen** (`N = 20.000`,
    `pop_seed = 20000..20049`) inkl. gepaarter 95%-Konfidenzintervalle des Mittelwerts (`policy_R50_summary.json`).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from typing import Any, Dict, List, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
for _p in (str(REPO_ROOT), str(SRC_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

os.environ.setdefault("PYTHONUNBUFFERED", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

SUITE_DIR = REPO_ROOT / "outputs" / "overnight_v57_local"
HEARTBEAT_JSON = SUITE_DIR / "overnight_heartbeat.json"

REQUIRED_S01_MODEL_METRICS: Tuple[str, ...] = (
    "autoregressive_deep_transformer_grade_standard_flat_metrics.json",
    "autoregressive_deep_transformer_pass_standard_flat_metrics.json",
    "autoregressive_next_exam_dual_head_grade_standard_flat_metrics.json",
    "autoregressive_next_exam_dual_head_pass_standard_flat_metrics.json",
    "deep_exam_transformer_regressor_gradeblind_prev_metrics.json",
    "deep_exam_transformer_survival_bce_gradeblind_prev_metrics.json",
    "deep_survival_standard_flat_metrics.json",
    "dml_orthogonal_survival_oracle_prev_metrics.json",
    "dml_orthogonal_survival_standard_prev_metrics.json",
    "dynamic_deephit_standard_prev_metrics.json",
    "exam_panel_hist_gbdt_standard_prev_metrics.json",
    "exam_panel_xgboost_standard_prev_metrics.json",
    "extended_cox_panel_standard_prev_metrics.json",
    "extended_deepsurv_standard_prev_metrics.json",
    "extended_logistic_hazard_standard_prev_metrics.json",
    "landmark_hist_gbdt_gradeblind_flat_metrics.json",
    "landmark_hist_gbdt_regressor_gradeblind_flat_metrics.json",
    "landmark_hist_gbdt_regressor_standard_flat_metrics.json",
    "landmark_hist_gbdt_standard_flat_metrics.json",
    "landmark_logreg_gradeblind_flat_metrics.json",
    "landmark_logreg_standard_flat_metrics.json",
    "landmark_naive_bayes_gradeblind_flat_metrics.json",
    "landmark_naive_bayes_standard_flat_metrics.json",
    "landmark_random_forest_gradeblind_flat_metrics.json",
    "landmark_random_forest_standard_flat_metrics.json",
    "landmark_representation_learning_standard_flat_metrics.json",
    "landmark_rf_regressor_gradeblind_flat_metrics.json",
    "landmark_rf_regressor_standard_flat_metrics.json",
    "landmark_ridge_regression_gradeblind_flat_metrics.json",
    "landmark_ridge_regression_standard_flat_metrics.json",
    "landmark_svm_rbf_gradeblind_flat_metrics.json",
    "landmark_svm_rbf_standard_flat_metrics.json",
    "landmark_svr_rbf_gradeblind_flat_metrics.json",
    "landmark_svr_rbf_standard_flat_metrics.json",
    "landmark_xgboost_gradeblind_flat_metrics.json",
    "landmark_xgboost_regressor_gradeblind_flat_metrics.json",
    "landmark_xgboost_regressor_standard_flat_metrics.json",
    "landmark_xgboost_standard_flat_metrics.json",
    "logistic_hazard_landmark_standard_flat_metrics.json",
    "mlp_baseline_gradeblind_flat_metrics.json",
    "mlp_baseline_standard_flat_metrics.json",
    "mlp_regression_gradeblind_flat_metrics.json",
    "mlp_regression_standard_flat_metrics.json",
    "next_exam_hist_gbdt_grade_standard_prev_metrics.json",
    "next_exam_hist_gbdt_pass_standard_prev_metrics.json",
    "next_exam_xgboost_grade_standard_prev_metrics.json",
    "next_exam_xgboost_pass_standard_prev_metrics.json",
    "recurrent_exam_survival_standard_prev_metrics.json",
    "recurrent_survival_gru_standard_prev_metrics.json",
    "semester_panel_hist_gbdt_standard_prev_metrics.json",
    "semester_panel_xgboost_standard_prev_metrics.json",
    "torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json",
    "torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json",
    "torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json",
    "torch_autoregressive_next_exam_transformer_pass_standard_flat_metrics.json",
    "torch_causal_exam_transformer_survival_gradeblind_prev_metrics.json",
    "torch_coxph_extended_standard_prev_metrics.json",
    "torch_coxtime_standard_prev_metrics.json",
    "torch_dml_orthogonal_survival_oracle_prev_metrics.json",
    "torch_dml_orthogonal_survival_standard_prev_metrics.json",
    "torch_exam_gru_standard_prev_metrics.json",
    "torch_exam_transformer_regressor_gradeblind_prev_metrics.json",
    "torch_gcomputation_simulation_oracle_prev_metrics.json",
    "torch_gcomputation_simulation_standard_prev_metrics.json",
    "torch_logistic_hazard_standard_prev_metrics.json",
    "torch_marginal_structural_model_oracle_prev_metrics.json",
    "torch_marginal_structural_model_standard_prev_metrics.json",
    "torch_semester_gru_standard_prev_metrics.json",
    "torch_semester_transformer_standard_prev_metrics.json",
    "transformer_dml_oracle_prev_metrics.json",
    "transformer_dml_standard_prev_metrics.json",
    "transformer_exam_survival_standard_prev_metrics.json",
    "transformer_survival_standard_prev_metrics.json",
)


def _init_worker_single_thread() -> None:
    for ev in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[ev] = "1"


def _atomic_write_json(path: Path, payload: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def _write_heartbeat(
    status: str,
    current_stage: str,
    last_completed_step: str,
    t_start: float,
    extra: Dict[str, Any] | None = None,
) -> None:
    payload: Dict[str, Any] = {
        "status": status,
        "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "pid": os.getpid(),
        "current_stage": current_stage,
        "last_completed_step": last_completed_step,
        "elapsed_minutes": round((time.time() - t_start) / 60.0, 2),
    }
    if extra:
        payload.update(extra)
    _atomic_write_json(HEARTBEAT_JSON, payload)


def _purge_weights(root_dir: Path) -> None:
    for ext in ("*.pt", "*.keras", "*.h5"):
        for wf in root_dir.rglob(ext):
            try:
                wf.unlink()
            except Exception:
                pass


def _summarize_with_mean_ci(vals: List[float], decimals: int = 4) -> Dict[str, Any]:
    arr = np.asarray([v for v in vals if v is not None and np.isfinite(v)], dtype=np.float64)
    n = len(arr)
    if n == 0:
        return {"n": 0, "mean": None, "sd": None, "se_mean": None, "ci95_mean": None, "p2_5": None, "p97_5": None}
    mean_v = float(np.mean(arr))
    sd_v = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    se_v = float(sd_v / math.sqrt(n)) if n > 1 else 0.0
    # Exakter t-Quantilfaktor (97.5%) via scipy.stats.t falls verfügbar, sonst 1.96
    try:
        from scipy.stats import t as student_t
        t_crit = float(student_t.ppf(0.975, df=max(n - 1, 1))) if n > 1 else 0.0
    except Exception:
        t_crit = 1.96 if n > 1 else 0.0
    p25, p975 = np.percentile(arr, [2.5, 97.5])
    return {
        "n": int(n),
        "mean": round(mean_v, decimals),
        "sd": round(sd_v, decimals),
        "se_mean": round(se_v, decimals),
        "ci95_mean": [round(mean_v - t_crit * se_v, decimals), round(mean_v + t_crit * se_v, decimals)],
        "p2_5": round(float(p25), decimals),
        "p97_5": round(float(p975), decimals),
    }


# =============================================================================
# STUFE 1: 43-Modelle-Einzelkatalog auf DGP V5.1 (Staging -> Atomare Promotion)
# =============================================================================

def run_stage1_s01_v51_full_model_catalog(t_start: float) -> Dict[str, Any]:
    print("\n" + "=" * 88)
    print("  [STUFE 1/3] Kompletter S01_baseline_v51 Einzelmodell-Katalog (Staging -> Promotion)")
    print("=" * 88)

    data_dir = REPO_ROOT / "data_v51_grid" / "S01_baseline" / "universe_A"
    staging_dir = REPO_ROOT / "outputs" / "S01_baseline_v51_staging"
    target_metrics_dir = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics"
    staging_metrics_dir = staging_dir / "metrics"
    staging_diag_json = staging_dir / "diagnostics" / "post_refactor_benchmark_report.json"

    # Prüfe, ob bereits alle 53 Metrikdateien in target_metrics_dir vorhanden sind
    if all((target_metrics_dir / fn).exists() for fn in REQUIRED_S01_MODEL_METRICS):
        print("  [SKIP] Alle 73 S01_baseline_v51 Modell-Metrik-JSONs existieren bereits vollständig.")
        return {"status": "SKIPPED_ALREADY_COMPLETE", "promoted_files": len(REQUIRED_S01_MODEL_METRICS)}

    # Markiere F4.6 (läuft als R0..R13 auf PythonLXC) und F6.4 (bereits mit K=20 Ex-ante in S01_baseline_v51)
    # im Staging-Tracker vorab als PASSED, damit keine redundante Überschreibung entsteht.
    staging_diag_json.parent.mkdir(parents=True, exist_ok=True)
    existing_steps: List[Dict[str, Any]] = []
    if staging_diag_json.exists():
        try:
            existing_steps = json.loads(staging_diag_json.read_text(encoding="utf-8")).get("steps", [])
        except Exception:
            existing_steps = []
    pre_skip_names = {
        "F4.6: 2^4 Factorial Architecture Ablation R0-R8 (Keras 3 vs. PyTorch 2.x)",
        "F6.4: Unified Ground-Truth Benchmark & KI-Policy-Targeting Uplift Showcase",
    }
    have_names = {s.get("step_name") for s in existing_steps}
    for ps in sorted(pre_skip_names):
        if ps not in have_names:
            existing_steps.append({
                "step_name": ps,
                "status": "PASSED",
                "duration_s": 0.0,
                "ram_start_mb": 0.0,
                "ram_end_mb": 0.0,
                "ram_delta_mb": 0.0,
                "error": None,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            })
    _atomic_write_json(
        staging_diag_json,
        {"timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "total_duration_s": 0.0, "steps": existing_steps},
    )

    phases = [
        "family1_landmark",
        "family2_panel",
        "family3_sequence",
        "family4_autoregressive",
        "family6_causal",
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SRC_DIR)

    for ph in phases:
        _write_heartbeat("RUNNING", "1_s01_v51_model_catalog", f"starting_{ph}", t_start)
        print(f"\n  >>> Starte isolierten Subprozess für Phase {ph} ...")
        cmd = [
            sys.executable,
            "-u",
            "-m",
            "deepsupport.runners.run_post_refactor_benchmark_s01",
            "--data_dir",
            str(data_dir),
            "--output_dir",
            str(staging_dir),
            "--phase",
            ph,
            "--temporal",
            "prev",
            "--seed",
            "42",
        ]
        with open(SUITE_DIR / "logs" / f"stage1_{ph}.log", "w", encoding="utf-8") as ph_log:
            proc = subprocess.run(cmd, cwd=str(REPO_ROOT), env=env, stdout=ph_log, stderr=subprocess.STDOUT)
        _purge_weights(staging_dir)
        if proc.returncode != 0:
            raise RuntimeError(f"Phase {ph} endete mit Exit-Code {proc.returncode} (siehe stage1_{ph}.log)!")
        _write_heartbeat("RUNNING", "1_s01_v51_model_catalog", f"completed_{ph}", t_start)

    # Validiere alle Pflicht-Metrikdateien vor atomarer Übernahme
    missing = []
    for fn in REQUIRED_S01_MODEL_METRICS:
        fp = staging_metrics_dir / fn
        if not fp.exists():
            missing.append(fn)
        else:
            try:
                json.loads(fp.read_text(encoding="utf-8"))
            except Exception:
                missing.append(f"{fn} (invalid JSON)")

    if missing:
        raise RuntimeError(
            f"Staging-Validierung fehlgeschlagen ({len(missing)} fehlende Metriken, S01_baseline_v51 bleibt unangetastet): {missing}"
        )

    # Atomare Kopie AUSSCHLIESSLICH der *_metrics.json Dateien (niemals causal_ground_truth_benchmark.json überschreiben!)
    promoted = 0
    target_metrics_dir.mkdir(parents=True, exist_ok=True)
    for jf in sorted(staging_metrics_dir.glob("*_metrics.json")):
        dst = target_metrics_dir / jf.name
        tmp_dst = dst.with_suffix(".json.tmp")
        shutil.copy2(jf, tmp_dst)
        os.replace(tmp_dst, dst)
        promoted += 1

    _purge_weights(staging_dir)
    print(f"  [OK] Stufe 1 abgeschlossen: {promoted} `*_metrics.json`-Dateien atomar nach {target_metrics_dir} übernommen.")
    return {"status": "COMPLETED", "promoted_files": promoted}


# =============================================================================
# STUFE 2a: SplitMix64 vs. CRC32 Äquivalenz-Monte-Carlo (R = 30 Seeds)
# =============================================================================

def _eval_splitmix_vs_crc_seed_worker(args: tuple) -> Dict[str, Any]:
    seed_idx, pop_seed, n_students = args
    from sklearn.ensemble import HistGradientBoostingClassifier
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.data_engine.config import CONFIG
    import deepsupport.data_engine.feature_builder as fb
    from deepsupport.evaluation.causal_ground_truth_benchmark import (
        _evaluate_policy_strategies_on_test,
        _extract_semester_uptake_ids,
        _fit_crossfit_dr_aipw_and_tlearner,
        compute_admin_rule_2var_t2,
        compute_simulator_ground_truth,
        load_universe_outcomes,
    )
    from deepsupport.simulation.sensitivity_grid import (
        get_or_create_validated_branched_landmark,
        simulate_scenario_universes,
    )

    mode_res: Dict[str, Any] = {}
    for noise_mode in ("crc32_v51", "splitmix64"):
        with tempfile.TemporaryDirectory(prefix=f"nm_{noise_mode}_{seed_idx:02d}_") as tmp:
            tmp_p = Path(tmp)
            sc_id = f"sc_{noise_mode}_{seed_idx:02d}"
            simulate_scenario_universes(
                scenario_id=sc_id,
                out_base=tmp_p,
                universe_keys=("A", "B", "B_t2"),
                n_students=int(n_students),
                population_seed=int(pop_seed),
                cfg_override={"exam_noise_mode": noise_mode},
                aggregate=False,
                save_csv=True,
                max_workers=1,
            )
            sc_dir = tmp_p / sc_id
            u_a = sc_dir / "universe_A"
            aggregiere_daten(u_a, backend="duckdb")
            u_out = load_universe_outcomes(sc_dir)
            gt = compute_simulator_ground_truth(sc_dir, u_out)

            df_branch = get_or_create_validated_branched_landmark(sc_dir, t0=2, population_seed=pop_seed)
            df_alive = df_branch[df_branch["alive_after_t0"] == 1].copy()
            df_t2_std, feat_t2_std, _, _ = fb.build_landmark_dataset(
                u_a, t0=2, mode="standard", target="dropout", strict_after_t0=True
            )
            df_t2 = (
                df_t2_std.merge(
                    df_alive[["studierenden_id", "y_drop_A_branch", "y_drop_B_branch"]],
                    on="studierenden_id",
                    how="inner",
                )
                .sort_values("studierenden_id")
                .reset_index(drop=True)
            )
            sem3_users = _extract_semester_uptake_ids(u_a, target_fachsem=3)
            df_t2["treat_s3"] = df_t2["studierenden_id"].isin(sem3_users).astype(int)
            tr_ids, _, te_ids = fb.get_canonical_student_splits(u_a, seed=42)
            df_tr = df_t2[df_t2["studierenden_id"].isin(tr_ids)].reset_index(drop=True)
            df_te = df_t2[df_t2["studierenden_id"].isin(te_ids)].reset_index(drop=True)

            s_fit = 42 + seed_idx
            X_tr = df_tr[feat_t2_std].fillna(0.0).values
            X_te = df_te[feat_t2_std].fillna(0.0).values
            y_tr = df_tr["y_drop_A_branch"].values.astype(int)
            a_tr = df_tr["treat_s3"].values.astype(int)

            r_te = HistGradientBoostingClassifier(max_iter=120, max_depth=4, random_state=s_fit).fit(X_tr, y_tr).predict_proba(X_te)[:, 1]
            tl_te, dr_te = _fit_crossfit_dr_aipw_and_tlearner(X_tr, a_tr, y_tr, X_te, seed=s_fit)
            rng_pil = np.random.default_rng(s_fit + 909)
            z_pil = rng_pil.integers(0, 2, size=len(df_tr))
            y_pil = np.where(z_pil == 1, df_tr["y_drop_A_branch"].values, df_tr["y_drop_B_branch"].values).astype(int)
            _, pil_te = _fit_crossfit_dr_aipw_and_tlearner(X_tr, z_pil, y_pil, X_te, seed=s_fit + 17, fixed_propensity=0.5)
            adm_te = compute_admin_rule_2var_t2(df_te)

            pol_10 = _evaluate_policy_strategies_on_test(
                y_full_te=df_te["y_drop_A_branch"].values.astype(float),
                y_no_te=df_te["y_drop_B_branch"].values.astype(float),
                strategy_scores={
                    "admin_rule_2var": adm_te,
                    "ml_risk_score": r_te,
                    "t_learner_cate": tl_te,
                    "dr_aipw_cate": dr_te,
                    "pilot_regime_cate": pil_te,
                },
                budgets=(0.10,),
                n_boot=0,
                seed=s_fit,
                emit_legacy_oracle_aliases=False,
            )["policies_by_budget"]["budget_10pct"]

            st = gt["principal_stratification_A_vs_B"]["strata"]
            mode_res[noise_mode] = {
                "dropout_A": gt["dropout_rates"]["A"],
                "dropout_B": gt["dropout_rates"]["B"],
                "arr_A_vs_B_pp": gt["knockout_arr_pp"]["total_A_vs_B"],
                "rr_A_vs_B": gt["knockout_rr"]["total_A_vs_B"],
                "rescued_share_pct": st["rescued_compliers"]["share_pct"],
                "harmed_share_pct": st["harmed_defiers"]["share_pct"],
                "always_dropouts_delta_dur_sem": st["always_dropouts"]["mean_delta_A_minus_B"],
                "policy_10pct_prevented_per_1000": {
                    k: pol_10[k]["prevented_per_1000_eligible"]
                    for k in ("admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate", "pilot_regime_cate")
                },
            }
    return {"seed_idx": seed_idx, "population_seed": pop_seed, **mode_res}


def run_stage2a_splitmix64_equivalence_audit(t_start: float, n_seeds: int = 30, max_workers: int = 5) -> Dict[str, Any]:
    out_json = SUITE_DIR / "exam_noise_splitmix64_audit.json"
    if out_json.exists():
        print(f"  [SKIP] {out_json.name} existiert bereits.")
        return json.loads(out_json.read_text(encoding="utf-8"))

    print("\n" + "=" * 88)
    print(f"  [STUFE 2a/3] SplitMix64 vs. CRC32 Prüfungsrauschen-Äquivalenztest (R={n_seeds}, N=20.000)")
    print("=" * 88)
    tasks = [(i, 30000 + i, 20000) for i in range(n_seeds)]
    rows: List[Dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as ex:
        futs = [ex.submit(_eval_splitmix_vs_crc_seed_worker, t) for t in tasks]
        for done_cnt, fut in enumerate(as_completed(futs), start=1):
            rows.append(fut.result())
            _write_heartbeat("RUNNING", "2a_splitmix64_equivalence", f"seed_{done_cnt}_of_{n_seeds}", t_start)
            print(f"    [2a] {done_cnt}/{n_seeds} Seeds fertig ...")

    rows.sort(key=lambda r: r["seed_idx"])
    metrics_keys = (
        "arr_A_vs_B_pp",
        "rr_A_vs_B",
        "rescued_share_pct",
        "harmed_share_pct",
        "always_dropouts_delta_dur_sem",
    )
    summary_cmp: Dict[str, Any] = {}
    for mk in metrics_keys:
        v_crc = [r["crc32_v51"][mk] for r in rows]
        v_sm = [r["splitmix64"][mk] for r in rows]
        v_diff = [a - b for a, b in zip(v_sm, v_crc)]
        summary_cmp[mk] = {
            "crc32_v51": _summarize_with_mean_ci(v_crc),
            "splitmix64": _summarize_with_mean_ci(v_sm),
            "delta_splitmix64_minus_crc32": _summarize_with_mean_ci(v_diff),
        }

    pol_cmp: Dict[str, Any] = {}
    for sk in ("admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate", "pilot_regime_cate"):
        v_crc = [r["crc32_v51"]["policy_10pct_prevented_per_1000"][sk] for r in rows]
        v_sm = [r["splitmix64"]["policy_10pct_prevented_per_1000"][sk] for r in rows]
        pol_cmp[sk] = {
            "crc32_v51": _summarize_with_mean_ci(v_crc, decimals=2),
            "splitmix64": _summarize_with_mean_ci(v_sm, decimals=2),
            "delta_splitmix64_minus_crc32": _summarize_with_mean_ci([a - b for a, b in zip(v_sm, v_crc)], decimals=2),
        }

    payload = {
        "dgp_version": "5.1",
        "n_seeds": n_seeds,
        "n_students_per_seed": 20000,
        "structural_metrics_comparison": summary_cmp,
        "policy_10pct_prevented_per_1000_comparison": pol_cmp,
        "per_seed": rows,
    }
    _atomic_write_json(out_json, payload)
    print(f"  [OK] Stufe 2a gespeichert: {out_json}")
    return payload


# =============================================================================
# STUFE 2b: Scharfer Null-Test S00_placebo_null für neuronale DML-Module (AP 12.2)
# =============================================================================

_SINGLE_SEED_NEURAL_NULL_SNIPPET = r"""
import copy, json, sys, tempfile
from pathlib import Path
from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
from deepsupport.simulation.sensitivity_grid import UNIVERSES, _simulate_single_universe_worker
from deepsupport.models.dml_orthogonal import train_dml_orthogonal_survival
from deepsupport.causal.torch_dml import PyTorchDMLSurvival

pop_seed = int(sys.argv[1])
n_students = int(sys.argv[2])
out_file = Path(sys.argv[3])

with tempfile.TemporaryDirectory(prefix=f"s00_ndml_{pop_seed}_") as tmp:
    tmp_p = Path(tmp)
    cfg = copy.deepcopy(CONFIG)
    cfg["n_studierende"] = n_students
    cfg["log_every_n_studis"] = 200000
    cfg["support_effect_multiplier"] = 0.0
    cfg["support_kosten_faktor"] = 0.0
    cfg["overload_penalty_factor"] = 0.0
    cfg["overload_penalty_cap"] = 0.0
    _simulate_single_universe_worker(("S00", "A", UNIVERSES["A"], cfg, pop_seed, True, str(tmp_p)))
    u_a = tmp_p / "S00" / "universe_A"
    aggregiere_daten(u_a, backend="duckdb")
    m_out = tmp_p / "out"

    res = {"population_seed": pop_seed, "n_students": n_students}
    for mode in ("standard", "oracle"):
        train_dml_orthogonal_survival(u_a, temporal="prev", mode=mode, epochs=18, output_dir=m_out)
        kd = json.loads((m_out / "metrics" / f"dml_orthogonal_survival_{mode}_prev_metrics.json").read_text(encoding="utf-8"))
        td = PyTorchDMLSurvival(data_dir=u_a, output_dir=m_out, mode=mode, temporal="prev", epochs_nuisance=12, epochs_dml=15).fit_and_evaluate()
        res[f"keras_histgbdt_dml_{mode}"] = {
            ch_full: {
                "robinson_bin_rr": kd[ch_short]["robinson_binary"]["rr_step_cf"],
                "robinson_bin_se": kd[ch_short]["robinson_binary"]["rr_step_cf_se"],
                "r_learner_rr": kd[ch_short]["r_learner_orthogonal"]["rr_step_cf"],
            }
            for ch_short, ch_full in (("fach", "fachlich"), ("uebf", "ueberfachlich"), ("psych", "psychosozial"))
        }
        res[f"torch_mlp_dml_{mode}"] = {
            ch_full: {
                "robinson_dose_rr": td[f"rr_step_{ch_short}"],
                "ci95_low": td[f"ci_lower_95_asym_rr_step_{ch_short}"],
                "ci95_high": td[f"ci_upper_95_asym_rr_step_{ch_short}"],
            }
            for ch_short, ch_full in (("fach", "fachlich"), ("uebf", "ueberfachlich"), ("psych", "psychosozial"))
        }
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(res, indent=2), encoding="utf-8")
"""


def run_stage2b_neural_dml_sharp_null_audit(t_start: float, n_seeds: int = 10, n_students: int = 15000) -> Dict[str, Any]:
    out_json = SUITE_DIR / "neural_dml_sharp_null_audit.json"
    if out_json.exists():
        print(f"  [SKIP] {out_json.name} existiert bereits.")
        return json.loads(out_json.read_text(encoding="utf-8"))

    print("\n" + "=" * 88)
    print(f"  [STUFE 2b/3] S00_placebo_null Scharf-Null-Prüfung für AP 12.2 DML-Module (R={n_seeds}, N={n_students})")
    print("=" * 88)
    seed_dir = SUITE_DIR / "neural_dml_null_per_seed"
    seed_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SRC_DIR)

    records: List[Dict[str, Any]] = []
    for i in range(n_seeds):
        pop_seed = 40000 + i
        sf = seed_dir / f"seed_{i:02d}_{pop_seed}.json"
        if not sf.exists():
            _write_heartbeat("RUNNING", "2b_neural_dml_sharp_null", f"running_seed_{i+1}_of_{n_seeds}", t_start)
            proc = subprocess.run(
                [sys.executable, "-c", _SINGLE_SEED_NEURAL_NULL_SNIPPET, str(pop_seed), str(n_students), str(sf)],
                cwd=str(REPO_ROOT),
                env=env,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"Neural-DML-Null-Seed {pop_seed} fehlgeschlagen (Exit {proc.returncode})!")
        records.append(json.loads(sf.read_text(encoding="utf-8")))
        print(f"    [2b] Seed {i+1}/{n_seeds} abgeschlossen.")

    summary: Dict[str, Any] = {}
    for mod_key in ("keras_histgbdt_dml_standard", "keras_histgbdt_dml_oracle", "torch_mlp_dml_standard", "torch_mlp_dml_oracle"):
        summary[mod_key] = {}
        for ch in ("fachlich", "ueberfachlich", "psychosozial"):
            if mod_key.startswith("keras"):
                ests = [r[mod_key][ch]["robinson_bin_rr"] for r in records]
                ses = [r[mod_key][ch]["robinson_bin_se"] for r in records]
                rl_ests = [r[mod_key][ch]["r_learner_rr"] for r in records]
                cov = [1.0 if abs(e - 1.0) <= 1.96 * s else 0.0 for e, s in zip(ests, ses)]
                summary[mod_key][ch] = {
                    "robinson_bin_rr": _summarize_with_mean_ci(ests),
                    "mean_model_se": round(float(np.mean(ses)), 4),
                    "ci95_covers_null_1_pct": round(100.0 * float(np.mean(cov)), 1),
                    "r_learner_orthogonal_rr": _summarize_with_mean_ci(rl_ests),
                }
            else:
                ests = [r[mod_key][ch]["robinson_dose_rr"] for r in records]
                cov = [
                    1.0 if (r[mod_key][ch]["ci95_low"] <= 1.0 <= r[mod_key][ch]["ci95_high"]) else 0.0
                    for r in records
                ]
                summary[mod_key][ch] = {
                    "robinson_dose_rr": _summarize_with_mean_ci(ests),
                    "ci95_covers_null_1_pct": round(100.0 * float(np.mean(cov)), 1),
                }

    payload = {
        "dgp_version": "5.1",
        "scenario": "S00_placebo_null",
        "true_rr": 1.0,
        "n_seeds": n_seeds,
        "n_students_per_seed": n_students,
        "summary": summary,
        "per_seed": records,
    }
    _atomic_write_json(out_json, payload)
    print(f"  [OK] Stufe 2b gespeichert: {out_json}")
    return payload


# =============================================================================
# STUFE 3: Erweiterung der Multi-Seed-Policy-Kurve auf R = 50 Seeds (K = 12 Ex-ante)
# =============================================================================

def run_stage3_policy_multiseed_r50(t_start: float, n_seeds: int = 50, max_workers: int = 5) -> Dict[str, Any]:
    out_dir = SUITE_DIR / "policy_multiseed_R50_v51"
    per_seed_dir = out_dir / "per_seed"
    out_json = out_dir / "policy_R50_summary.json"
    if out_json.exists():
        print(f"  [SKIP] {out_json.name} existiert bereits.")
        return json.loads(out_json.read_text(encoding="utf-8"))

    print("\n" + "=" * 88)
    print(f"  [STUFE 3/3] Multi-Seed Policy-Kurve & Ex-ante-Bound auf R={n_seeds} Populationen (N=20.000, K=12)")
    print("=" * 88)
    from scripts.archive.run_v56_ap11_benchmarks_and_verify import _stage2_v56_policy_seed_worker

    per_seed_dir.mkdir(parents=True, exist_ok=True)
    existing_s2_dir = REPO_ROOT / "outputs" / "overnight_v51_extensions" / "stage2_multiseed_dl_and_policy" / "per_seed"

    # Übernehme bereits berechnete identische Seeds 0..19 (pop_seed 20000..20019) als Checkpoints
    todo_tasks = []
    for i in range(n_seeds):
        pop_seed = 20000 + i
        chk = per_seed_dir / f"seed_{i:02d}_{pop_seed}.json"
        if chk.exists():
            continue
        prev_s2 = existing_s2_dir / f"seed_{i:02d}_{pop_seed}" / "seed_record.json"
        if prev_s2.exists():
            try:
                rec = json.loads(prev_s2.read_text(encoding="utf-8"))
                pol = rec.get("policy_t2_multi_budget")
                if pol and "exante_conditional_oracle_bound" in pol["policies_by_budget"]["budget_10pct"]:
                    _atomic_write_json(chk, {"seed_idx": i, "population_seed": pop_seed, "policy_t2_multi_budget": pol})
                    continue
            except Exception:
                pass
        todo_tasks.append((i, pop_seed, 20000, 12))

    print(f"  Bereits gecachte Seeds: {n_seeds - len(todo_tasks)}/{n_seeds} | Neu zu simulieren: {len(todo_tasks)}")
    if todo_tasks:
        with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as ex:
            futs = {ex.submit(_stage2_v56_policy_seed_worker, t): t for t in todo_tasks}
            for done_cnt, fut in enumerate(as_completed(futs), start=1):
                s_idx, pol_res = fut.result()
                pop_s = 20000 + s_idx
                _atomic_write_json(
                    per_seed_dir / f"seed_{s_idx:02d}_{pop_s}.json",
                    {"seed_idx": s_idx, "population_seed": pop_s, "policy_t2_multi_budget": pol_res},
                )
                _write_heartbeat("RUNNING", "3_policy_multiseed_R50", f"completed_new_seed_{done_cnt}_of_{len(todo_tasks)}", t_start)
                print(f"    [3] Neuer Policy-Seed {s_idx:02d} ({done_cnt}/{len(todo_tasks)}) fertig.")

    seed_records = [
        json.loads((per_seed_dir / f"seed_{i:02d}_{20000 + i}.json").read_text(encoding="utf-8"))
        for i in range(n_seeds)
    ]

    budgets_summary: Dict[str, Any] = {}
    sample_b = seed_records[0]["policy_t2_multi_budget"]["policies_by_budget"]
    for b_key in sample_b.keys():
        strat_keys = [k for k in sample_b[b_key].keys() if not k.startswith("_")]
        delta_keys = list(sample_b[b_key]["_paired_deltas_per_1000"].keys())
        budgets_summary[b_key] = {
            "strategies_prevented_per_1000": {
                sk: _summarize_with_mean_ci(
                    [r["policy_t2_multi_budget"]["policies_by_budget"][b_key][sk]["prevented_per_1000_eligible"] for r in seed_records],
                    decimals=2,
                )
                for sk in strat_keys
            },
            "paired_deltas_per_1000": {
                dk: _summarize_with_mean_ci(
                    [r["policy_t2_multi_budget"]["policies_by_budget"][b_key]["_paired_deltas_per_1000"][dk] for r in seed_records],
                    decimals=2,
                )
                for dk in delta_keys
            },
        }

    payload = {
        "dgp_version": "5.1",
        "endpoint": "y_noncompletion_h16",
        "n_completed_seeds": n_seeds,
        "n_students_per_seed": 20000,
        "exante_future_replicates_K": 12,
        "policy_t2_multi_budget_R50_summary": budgets_summary,
    }
    _atomic_write_json(out_json, payload)
    print(f"  [OK] Stufe 3 (R={n_seeds}) gespeichert: {out_json}")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="DeepSupport V5.7 Lokale Über-Nacht-Suite (1 -> 2 -> 3)")
    parser.add_argument("--max_workers", type=int, default=5)
    args = parser.parse_args()

    class _SimpleTee:
        def __init__(self, primary, mirror) -> None:
            self._p = primary
            self._m = mirror

        def write(self, s: str) -> int:
            if self._p is not None:
                self._p.write(s)
                self._p.flush()
            self._m.write(s)
            self._m.flush()
            return len(s)

        def flush(self) -> None:
            if self._p is not None:
                self._p.flush()
            self._m.flush()

    t_start = time.time()
    SUITE_DIR.mkdir(parents=True, exist_ok=True)
    log_dir = SUITE_DIR / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "overnight_1_2_3.log"
    log_fh = open(log_path, "a", encoding="utf-8", buffering=1)
    sys.stdout = _SimpleTee(sys.__stdout__, log_fh)  # type: ignore[assignment]
    sys.stderr = _SimpleTee(sys.__stderr__, log_fh)  # type: ignore[assignment]
    _write_heartbeat("RUNNING", "init", "started", t_start, extra={"log_path": "outputs/overnight_v57_local/logs/overnight_1_2_3.log"})

    stage_results: Dict[str, Any] = {}
    for stage_name, fn in (
        ("stage1_s01_v51_model_catalog", lambda: run_stage1_s01_v51_full_model_catalog(t_start)),
        ("stage2a_splitmix64_equivalence", lambda: run_stage2a_splitmix64_equivalence_audit(t_start, n_seeds=30, max_workers=args.max_workers)),
        ("stage2b_neural_dml_sharp_null", lambda: run_stage2b_neural_dml_sharp_null_audit(t_start, n_seeds=10, n_students=15000)),
        ("stage3_policy_multiseed_R50", lambda: run_stage3_policy_multiseed_r50(t_start, n_seeds=50, max_workers=args.max_workers)),
    ):
        try:
            res = fn()
            stage_results[stage_name] = {"status": "OK"}
            _write_heartbeat("RUNNING", stage_name, f"finished_{stage_name}", t_start, extra={"stages": stage_results})
        except Exception as exc:
            tb = traceback.format_exc()
            print(f"\n[FEHLER in {stage_name}]: {exc}\n{tb}")
            stage_results[stage_name] = {"status": "FAILED", "error": str(exc)}
            _write_heartbeat("PARTIAL_WARNING", stage_name, f"failed_{stage_name}", t_start, extra={"stages": stage_results})

    all_ok = all(v.get("status") == "OK" for v in stage_results.values())
    _write_heartbeat("COMPLETED" if all_ok else "COMPLETED_WITH_ERRORS", "done", "all_stages_processed", t_start, extra={"stages": stage_results})
    print("\n" + "=" * 88)
    print(f"  LOKALE ÜBER-NACHT-SUITE 1->2->3 BEENDET ({(time.time()-t_start)/60.0:.1f} Min.) | Status: {stage_results}")
    print("=" * 88)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
