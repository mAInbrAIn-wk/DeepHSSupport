"""
DeepSupport V5.0 — Zerstörungsfreie Lokale Über-Nacht-Pipeline (Kette 1 -> 2 -> 3)
==================================================================================
Führt drei komplementäre Validierungs-Blöcke strikt separiert in
`outputs/overnight_v5_extensions/` aus, ohne bestehende V5.0-Artefakte zu überschreiben:

  Block 1 (`stage1_ablation_v5`):
    - Saubere Neuauswertung der Architektur-Teil-Ablation (`R0..R8`) auf DGP V5.0
      (`data_v5_grid/S01_baseline/universe_A`, N = 50.000, deterministischer Seed-Reset)
    - Ergänzt um die drei fehlenden Ceteris-Paribus-Post-LN-Zwillinge (`R9`, `R10`, `R11`),
      sodass alle vier `(LayerNorm x Optimizer)`-Zellen auf `gather + logits` exakt zwischen
      Keras 3 und PyTorch 2.x gepaart sind (`R4 vs R5`, `R3 vs R8`, `R9 vs R7`, `R10 vs R11`).

  Block 2 (`stage2_multiseed_dl_and_policy`, R = 20 Seeds, N = 20.000, Base-Seed = 20000):
    - Multi-Seed-Stabilität der verzweigten Policy-Platzvergabe (`t0 = 2`, `universe_B_t2`)
      über 6 Budgets (`5%, 10%, 15%, 20%, 25%, 30%`) inkl. verhinderter Abbrüche pro 1.000
      Berechtigter und gepaarter Differenzen (`Uplift - 2-Variablen-Regel`, `Uplift - Risiko`).
    - Multi-Seed-Direktvergleich GBDT vs. Sequenzmodelle (`XGBoost` vs. `Transformer`/`GRU`)
      für Landmark-`gradeblind`-Notenregression, Exam-Panel-Survival und Next-Exam Dual-Head.
    - Multi-Seed-Validierung der neuronalen PyTorch-Kausalschätzer (`DML`, `MSM`, `G-Comp`
      in `standard` & `oracle`) inkl. Gegenüberstellung von `Offer-ITT` vs. `Treated-ATT` im
      1-Semester-Schritt-Gegenfaktum.

  Block 3 (`stage3_falsification_and_policy_stress`, R = 20 Seeds, N = 20.000, Base-Seed = 30000):
    - `S00_placebo_null` (AP 7.1a): Exakte kausale Nullwirkung (`RR_true == 1.0000`) trotz
      voller endogener Krisen-Selbstselektion (`support_effect_multiplier=0`, `support_kosten_faktor=0`)
      zur Messung der realen Typ-I-Fehlerrate und 95-%-KI-Überdeckung der Eins.
    - `S17_harmful_overload` (AP 7.1b): Echter Netto-Schaden (`RR_true > 1.0`, `NNH` endlich,
      `effective_nnt = None`) durch Null-Nutzen + hohe Zeitüberlastung.
    - Prä-spezifizierter Policy-Targeting-Stresstest über 4 Regime (`P1_baseline`,
      `P2_high_exam_noise`, `P3_small_train_N1200`, `P4_weak_homogeneous_rct`):
      Bestimmt empirisch die Grenze, ab der das Uplift-Modell seinen Vorsprung gegenüber
      der einfachen 2-Variablen-Regel verliert.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Sequence
import warnings

os.environ.setdefault("PYTHONUNBUFFERED", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*", category=UserWarning)

import numpy as np
import pandas as pd
import psutil

REPO_ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
import deepsupport.data_engine.feature_builder as fb
from deepsupport.evaluation.causal_ground_truth_benchmark import (
    DIMS,
    _evaluate_policy_strategies_on_test,
    _extract_semester_uptake_ids,
    _fit_crossfit_dr_aipw_and_tlearner,
    compute_simulator_ground_truth,
    load_universe_outcomes,
    run_causal_estimators_on_panel,
    simulate_branched_landmark_universes,
)
from deepsupport.simulation.engine import (
    generiere_stammdaten,
    generiere_studierende,
    simuliere_verlaeufe,
    spawn_simulation_rng,
)
from deepsupport.simulation.sensitivity_grid import (
    UNIVERSES,
    _simulate_single_universe_worker,
)


ABLATION_RUN_IDS = [f"R{i}" for i in range(12)]  # R0..R11
POLICY_BUDGETS = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30)


class TeeLogger:
    """Spiegelt stdout zeilenweise ungepuffert in eine Logdatei."""

    def __init__(self, log_path: Path):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._orig = sys.stdout
        self._fh = open(self.log_path, "a", encoding="utf-8", buffering=1)

    def write(self, data: str) -> int:
        if self._orig is not None:
            self._orig.write(data)
            self._orig.flush()
        self._fh.write(data)
        self._fh.flush()
        return len(data)

    def flush(self) -> None:
        if self._orig is not None:
            self._orig.flush()
        self._fh.flush()

    def close(self) -> None:
        try:
            self._fh.flush()
            self._fh.close()
        except Exception:
            pass


def _rel_posix(p: Path) -> str:
    try:
        return Path(p).resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    except Exception:
        return Path(p).as_posix()


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


# =============================================================================
# Hilfsroutinen für Stage 2 & Stage 3 (laufen im isolierten Seed-Subprozess!)
# =============================================================================

def _compute_step2_itt_and_treated_att(n_students: int, pop_seed: int, cfg_base: Dict[str, Any]) -> Dict[str, Any]:
    """
    Trennt im 1-Semester-Gegenfaktum (Fachsemester 2) sauber zwischen:
      - `offer_itt_rr`: Kohortenweites Risikoverhältnis bei Angebotsöffnung (~8-45 % freiwillige Nutzung)
      - `treated_att_rr`: Risikoverhältnis exakt unter den tatsächlichen Kanal-Nutzern (0 % Nichtnutzer-Verdünnung!)
    Erklärt empirisch, warum G-Computation `do(A=1)` auf `ueberfachlich`/`psychosozial` deutlich stärker ausfällt als `offer_itt_rr`.
    """
    target_sem = 2
    stamm = generiere_stammdaten()
    angebots_typ_map = {a["angebot_id"]: a["typ"] for a in stamm["support_angebote_df"].to_dict("records")}

    store: Dict[str, Dict[str, tuple]] = {}
    for key in ["none"] + list(DIMS):
        cfg_w = copy.deepcopy(cfg_base)
        cfg_w["n_studierende"] = int(n_students)
        cfg_w["max_simulations_semester"] = target_sem
        cfg_w["log_every_n_studis"] = max(100000, int(n_students) + 1)
        cfg_w["step_intervention"] = {"fachsem": target_sem, "allow_only_typ": key}
        init_s = generiere_studierende(stamm, np.random.default_rng(pop_seed), cfg=cfg_w)
        res_s = simuliere_verlaeufe(
            init_s, stamm, spawn_simulation_rng(pop_seed), cfg=cfg_w, population_seed=pop_seed
        )
        sim_trajectories_key = {}
        for s in res_s:
            if len(s.einschreibungen) >= target_sem:
                sem2_id = s.einschreibungen[target_sem - 1]["semester_id"]
                drop_t2 = int((s.abgebrochen or s.exmatrikuliert) and not s.abschluss_erreicht and len(s.einschreibungen) == target_sem)
                used_k = any(
                    t["semester_id"] == sem2_id and angebots_typ_map.get(t["angebot_id"]) == key
                    for t in s.support_teilnahmen
                ) if key != "none" else False
                sim_trajectories_key[s.studierenden_id] = (drop_t2, used_k)
        store[key] = sim_trajectories_key

    common_ids = sorted(store["none"].keys())
    r0_all = max(float(np.mean([store["none"][sid][0] for sid in common_ids])), 1e-6)

    out: Dict[str, Any] = {
        "offer_itt_rr": {},
        "treated_att_rr": {},
        "sem2_uptake_share_pct": {},
        "r0_all_sem2": round(r0_all, 5),
    }
    for dim in DIMS:
        rk_all = float(np.mean([store[dim][sid][0] for sid in common_ids if sid in store[dim]]))
        out["offer_itt_rr"][dim] = round(rk_all / r0_all, 4)

        treated_ids = [sid for sid in common_ids if sid in store[dim] and store[dim][sid][1]]
        out["sem2_uptake_share_pct"][dim] = round(100.0 * len(treated_ids) / max(1, len(common_ids)), 2)
        if len(treated_ids) >= 20:
            r1_tr = float(np.mean([store[dim][sid][0] for sid in treated_ids]))
            r0_tr = max(float(np.mean([store["none"][sid][0] for sid in treated_ids])), 1e-6)
            out["treated_att_rr"][dim] = round(r1_tr / r0_tr, 4)
        else:
            out["treated_att_rr"][dim] = None
    return out


def _evaluate_branched_t2_custom(
    scenario_dir: Path,
    budgets: Sequence[float] = POLICY_BUDGETS,
    max_train_students: Optional[int] = None,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Wertet das verzweigte t0=2-Policy-Targeting über mehrere Budgets aus (optional mit
    begrenzter Trainingsstichprobe `max_train_students` für den Finite-Sample-Stresstest).
    """
    u_a_dir = scenario_dir / "universe_A"
    from deepsupport.simulation.sensitivity_grid import get_or_create_validated_branched_landmark
    df_branch = get_or_create_validated_branched_landmark(scenario_dir, t0=2)
    df_branch_alive = df_branch[df_branch["alive_after_t0"] == 1].copy()

    _, feat_t2_std, _, _ = fb.build_landmark_dataset(u_a_dir, t0=2, mode="standard", target="dropout", strict_after_t0=True)
    df_t2_ora, feat_t2_ora, _, _ = fb.build_landmark_dataset(u_a_dir, t0=2, mode="oracle", target="dropout", strict_after_t0=True)

    df_t2 = (
        df_t2_ora.merge(
            df_branch_alive[["studierenden_id", "y_drop_A_branch", "y_drop_B_branch"]],
            on="studierenden_id",
            how="inner",
        )
        .sort_values("studierenden_id")
        .reset_index(drop=True)
    )
    sem3_users = _extract_semester_uptake_ids(u_a_dir, target_fachsem=3)
    df_t2["treat_s3"] = df_t2["studierenden_id"].isin(sem3_users).astype(int)

    tr_ids, _, te_ids = fb.get_canonical_student_splits(u_a_dir, seed=42)
    df_tr = df_t2[df_t2["studierenden_id"].isin(tr_ids)].reset_index(drop=True)
    df_te = df_t2[df_t2["studierenden_id"].isin(te_ids)].reset_index(drop=True)

    if max_train_students is not None and len(df_tr) > max_train_students:
        rng_sub = np.random.default_rng(seed + 77)
        sub_idx = rng_sub.choice(len(df_tr), size=int(max_train_students), replace=False)
        df_tr = df_tr.iloc[np.sort(sub_idx)].reset_index(drop=True)

    from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

    X_tr_std = df_tr[feat_t2_std].fillna(0.0).values
    X_te_std = df_te[feat_t2_std].fillna(0.0).values
    X_tr_ora = df_tr[feat_t2_ora].fillna(0.0).values
    X_te_ora = df_te[feat_t2_ora].fillna(0.0).values

    y_tr_obs = df_tr["y_drop_A_branch"].values.astype(int)
    a_tr_obs = df_tr["treat_s3"].values.astype(int)

    clf_risk = HistGradientBoostingClassifier(max_iter=140, max_depth=4, random_state=seed).fit(X_tr_std, y_tr_obs)
    score_risk = clf_risk.predict_proba(X_te_std)[:, 1]

    t_learner_te, dr_aipw_te = _fit_crossfit_dr_aipw_and_tlearner(X_tr_std, a_tr_obs, y_tr_obs, X_te_std, seed=seed)
    _, ora_dr_aipw_te = _fit_crossfit_dr_aipw_and_tlearner(X_tr_ora, a_tr_obs, y_tr_obs, X_te_ora, seed=seed)

    rng_pil = np.random.default_rng(seed + 909)
    z_pil = rng_pil.integers(0, 2, size=len(df_tr))
    y_pil = np.where(z_pil == 1, df_tr["y_drop_A_branch"].values, df_tr["y_drop_B_branch"].values).astype(int)
    _, pilot_regime_te = _fit_crossfit_dr_aipw_and_tlearner(
        X_tr_std, z_pil, y_pil, X_te_std, seed=seed + 17, fixed_propensity=0.5
    )

    reg_ora_cate = HistGradientBoostingRegressor(max_iter=140, max_depth=4, random_state=seed).fit(
        X_tr_ora, (df_tr["y_drop_B_branch"].values - df_tr["y_drop_A_branch"].values).astype(float)
    )
    score_ora_cate = reg_ora_cate.predict(X_te_ora)

    from deepsupport.evaluation.causal_ground_truth_benchmark import (
        _extract_post_t0_resource_vectors,
        compute_admin_rule_2var_t2,
    )
    score_admin_2var = compute_admin_rule_2var_t2(df_te)
    res_vec_te = _extract_post_t0_resource_vectors(u_a_dir, df_te["studierenden_id"].values, after_fachsem=2)

    eval_res = _evaluate_policy_strategies_on_test(
        y_full_te=df_te["y_drop_A_branch"].values.astype(float),
        y_no_te=df_te["y_drop_B_branch"].values.astype(float),
        strategy_scores={
            "admin_rule_2var": score_admin_2var,
            "ml_risk_score": score_risk,
            "t_learner_cate": t_learner_te,
            "dr_aipw_cate": dr_aipw_te,
            "oracle_dr_aipw_uptake_cate": ora_dr_aipw_te,
            "pilot_regime_cate": pilot_regime_te,
            "oracle_features_paired_learner": score_ora_cate,
        },
        budgets=budgets,
        n_boot=0,  # Wir aggregieren exakte empirische Verteilungen über echte unabhängige Seeds!
        seed=seed,
        resource_vectors=res_vec_te,
        emit_legacy_oracle_aliases=False,
    )
    # Ergänze verhinderte Abbrüche pro 1.000 Berechtigter + gepaarte Differenzen pro Budget
    for b_key, b_dict in eval_res["policies_by_budget"].items():
        for p_name, p_stats in b_dict.items():
            p_stats["prevented_per_1000_eligible"] = round(p_stats["cohort_arr_pp"] * 10.0, 2)
        adm_p1k = b_dict["admin_rule_2var"]["prevented_per_1000_eligible"]
        rsk_p1k = b_dict["ml_risk_score"]["prevented_per_1000_eligible"]
        tl_p1k = b_dict["t_learner_cate"]["prevented_per_1000_eligible"]
        dr_p1k = b_dict["dr_aipw_cate"]["prevented_per_1000_eligible"]
        pil_p1k = b_dict["pilot_regime_cate"]["prevented_per_1000_eligible"]
        b_dict["_paired_deltas_per_1000"] = {
            "t_learner_minus_admin_2var": round(tl_p1k - adm_p1k, 2),
            "t_learner_minus_ml_risk": round(tl_p1k - rsk_p1k, 2),
            "dr_aipw_minus_admin_2var": round(dr_p1k - adm_p1k, 2),
            "dr_aipw_minus_ml_risk": round(dr_p1k - rsk_p1k, 2),
            "admin_2var_minus_ml_risk": round(adm_p1k - rsk_p1k, 2),
            "pilot_regime_minus_dr_aipw": round(pil_p1k - dr_p1k, 2),
            "pilot_regime_minus_admin_2var": round(pil_p1k - adm_p1k, 2),
        }
    return eval_res


def _run_stage2_single_seed_worker(seed_idx: int, pop_seed: int, n_students: int, tmp_root: Path, out_root: Path) -> Dict[str, Any]:
    """Isolierter Subprozess für genau einen Seed aus Block 2 (DL-Kausal + GBDT-vs-DL + Policy-Budgets)."""
    import torch
    cpu_cores = os.cpu_count() or 4
    torch.set_num_threads(max(1, cpu_cores - 1))

    scen_name = f"seed_{seed_idx:02d}_{pop_seed}"
    scen_dir = tmp_root / scen_name
    seed_out = out_root / "per_seed" / scen_name
    if scen_dir.exists():
        shutil.rmtree(scen_dir, ignore_errors=True)
    scen_dir.mkdir(parents=True, exist_ok=True)
    seed_out.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    try:
        cfg_s = copy.deepcopy(CONFIG)
        cfg_s["n_studierende"] = int(n_students)
        cfg_s["log_every_n_studis"] = max(100000, int(n_students) + 1)

        # 1. Simuliere A, B, C, D, E sowie B_t2 und aggregiere A & B
        for u_key in ("A", "B", "C", "D", "E"):
            _simulate_single_universe_worker((scen_name, u_key, UNIVERSES[u_key], cfg_s, pop_seed, True, str(tmp_root)))
            if u_key in ("A", "B"):
                aggregiere_daten(scen_dir / f"universe_{u_key}", backend="duckdb")

        simulate_branched_landmark_universes(
            t0=2, cfg_override=cfg_s, population_seed=pop_seed, out_dir=scen_dir, save_csv=True
        )
        u_a_dir = scen_dir / "universe_A"

        # 2. Exakte Ground Truths (Kohorte, ATT-Hazard & 1-Schritt Offer-ITT vs. Treated-ATT)
        u_outcomes = load_universe_outcomes(scen_dir)
        gt_base = compute_simulator_ground_truth(scen_dir, u_outcomes)
        step2_decomp = _compute_step2_itt_and_treated_att(n_students=n_students, pop_seed=pop_seed, cfg_base=cfg_s)

        # 3. Policy-Targeting über 6 Budgets (5%..30%)
        policy_t2 = _evaluate_branched_t2_custom(scen_dir, budgets=POLICY_BUDGETS, seed=42 + seed_idx)

        # 4. Prädiktiver Kernvergleich GBDT vs. PyTorch-Sequenzmodelle auf identischem Seed-Split
        from deepsupport.models.baseline_regressors import run_regression_training
        from deepsupport.models.longitudinal_gbdt_baselines import (
            run_next_exam_gbdt_baselines,
            run_panel_gbdt_baselines,
        )
        from deepsupport.models.torch.autoregressive import train_autoregressive_dual_head_model
        from deepsupport.models.torch.sequence import train_torch_sequence_survival_model
        from deepsupport.runners.run_torch_lxc import run_scenario_universe

        pred_tmp = seed_out / "_tmp_pred"
        reg_gb = run_regression_training(
            data_dir=u_a_dir, output_dir=pred_tmp, graduates_only=True, mode="gradeblind",
            include_svr=False, include_mlp=False,
        )
        ex_panel_gbdt = run_panel_gbdt_baselines(
            data_dir=u_a_dir, output_dir=pred_tmp, panel_type="exam", mode="standard", temporal="prev", seed=42
        )
        nx_gbdt = run_next_exam_gbdt_baselines(
            data_dir=u_a_dir, output_dir=pred_tmp, mode="standard", temporal="prev", max_history_len=30, seed=42
        )

        tr_reg_res = run_scenario_universe(
            data_dir=u_a_dir, output_dir=pred_tmp / "torch", scenario_name=scen_name, universe_name="universe_A",
            mode_surv="standard", mode_reg="gradeblind", temporal="prev", seq_batch_size=512, epochs_trans=8,
            skip_surv=True, skip_trans=False, include_ar=False, include_seq=False, seed=42,
        )
        ex_gru_res = train_torch_sequence_survival_model(
            model_type="exam_gru", data_dir=u_a_dir, output_dir=pred_tmp / "torch_seq",
            mode="standard", temporal="prev", epochs=8, batch_size=512, seed=42,
        )
        ar_gru_res = train_autoregressive_dual_head_model(
            model_type="gru", data_dir=u_a_dir, output_dir=pred_tmp / "torch_ar",
            epochs=6, batch_size=1024, seed=42,
        )

        xgb_lm_r2 = float(reg_gb["XGBoost Regressor"]["r2"])
        tr_lm_r2 = float(tr_reg_res["models"]["torch_exam_transformer_regressor"]["r2"])

        xgb_ex_auc = float(ex_panel_gbdt["exam_panel_xgboost"]["roc_auc"])
        gru_ex_auc = float(ex_gru_res["metrics"]["Step_ROC_AUC"])

        xgb_nx_r2 = float(nx_gbdt["next_exam_xgboost"]["grade_r2_score"])
        xgb_nx_auc = float(nx_gbdt["next_exam_xgboost"]["pass_roc_auc"])
        gru_nx_r2 = float(ar_gru_res["metrics"]["Next_Exam_Grade_R2"])
        gru_nx_auc = float(ar_gru_res["metrics"]["Next_Exam_Pass_ROC_AUC"])

        predictive_head_to_head = {
            "landmark_gradeblind_gpa": {
                "xgboost_r2": round(xgb_lm_r2, 4),
                "exam_transformer_r2": round(tr_lm_r2, 4),
                "delta_transformer_minus_xgb_r2": round(tr_lm_r2 - xgb_lm_r2, 4),
            },
            "exam_panel_survival": {
                "exam_xgboost_roc_auc": round(xgb_ex_auc, 4),
                "exam_gru_roc_auc": round(gru_ex_auc, 4),
                "delta_gru_minus_xgb_auc": round(gru_ex_auc - xgb_ex_auc, 4),
            },
            "next_exam_dual_head": {
                "xgboost_grade_r2": round(xgb_nx_r2, 4),
                "gru_grade_r2": round(gru_nx_r2, 4),
                "delta_gru_minus_xgb_r2": round(gru_nx_r2 - xgb_nx_r2, 4),
                "xgboost_pass_roc_auc": round(xgb_nx_auc, 4),
                "gru_pass_roc_auc": round(gru_nx_auc, 4),
                "delta_gru_minus_xgb_pass_auc": round(gru_nx_auc - xgb_nx_auc, 4),
            },
        }

        # 5. Neuronale PyTorch-Kausalschätzer (`standard` & `oracle`) + Tabellarische Referenz
        from deepsupport.runners.run_torch_causal_lxc import run_causal_scenario
        torch_causal_std = run_causal_scenario(
            data_dir=u_a_dir, output_dir=pred_tmp / "tc", data_grid_dir=tmp_root,
            scenario_name=scen_name, universe_name="universe_A", mode="standard", temporal="prev",
            n_folds=3, epochs_nuisance=8, epochs_dml=12, epochs_gcomp=10, seed=42,
        )
        torch_causal_ora = run_causal_scenario(
            data_dir=u_a_dir, output_dir=pred_tmp / "tc", data_grid_dir=tmp_root,
            scenario_name=scen_name, universe_name="universe_A", mode="oracle", temporal="prev",
            n_folds=3, epochs_nuisance=8, epochs_dml=12, epochs_gcomp=10, seed=42,
        )

        # Tabellarische G-Computation zum direkten Abgleich mit `offer_itt_rr` vs `treated_att_rr`
        panel_ora, feat_ora, _, _ = fb.build_semester_panel_df(u_a_dir, mode="oracle", temporal="prev")
        tab_ora = run_causal_estimators_on_panel(panel_ora, feat_ora, mode="oracle", seed=42)

        shutil.rmtree(pred_tmp, ignore_errors=True)

        record = {
            "seed_index": int(seed_idx),
            "population_seed": int(pop_seed),
            "n_students": int(n_students),
            "elapsed_seconds": round(time.time() - t0, 2),
            "ground_truth": {
                "cohort_arr_pp": round(float(gt_base["knockout_arr_pp"]["total_A_vs_B"]), 4),
                "cohort_rr": round(float(gt_base["knockout_rr"]["total_A_vs_B"]), 4),
                "att_hr": {
                    d: round(float(gt_base["att_knockout_hr"][d]), 4) if gt_base["att_knockout_hr"].get(d) is not None else None
                    for d in DIMS
                },
                "step2_offer_itt_rr": step2_decomp["offer_itt_rr"],
                "step2_treated_att_rr": step2_decomp["treated_att_rr"],
                "step2_uptake_share_pct": step2_decomp["sem2_uptake_share_pct"],
            },
            "tabular_gcomp_oracle_rr": {d: round(float(tab_ora["gcomp_step_standardized_rr"][d]), 4) for d in DIMS},
            "policy_t2_multi_budget": policy_t2,
            "predictive_head_to_head": predictive_head_to_head,
            "torch_causal": {
                "standard": {
                    "gcomp_arr_pp": torch_causal_std.get("gcomputation", {}).get("causal_arr_pp"),
                    "gcomp_rr": torch_causal_std.get("gcomputation", {}).get("gcomputation_rr_full_support"),
                    "gcomp_seq_voluntary_rr": torch_causal_std.get("gcomputation", {}).get("gcomputation_seq_rollout_rr_voluntary_offer"),
                    "msm_hr_all": torch_causal_std.get("msm", {}).get("hr_all_support"),
                    "msm_hr_channels": {
                        d: torch_causal_std.get("msm", {}).get(f"hr_{d}") for d in DIMS
                    },
                    "dml_hr_fach": torch_causal_std.get("dml", {}).get("rr_step_fach"),
                    "dml_hr_uebf": torch_causal_std.get("dml", {}).get("rr_step_uebf"),
                    "dml_hr_psych": torch_causal_std.get("dml", {}).get("rr_step_psych"),
                },
                "oracle": {
                    "gcomp_arr_pp": torch_causal_ora.get("gcomputation", {}).get("causal_arr_pp"),
                    "gcomp_rr": torch_causal_ora.get("gcomputation", {}).get("gcomputation_rr_full_support"),
                    "gcomp_seq_voluntary_rr": torch_causal_ora.get("gcomputation", {}).get("gcomputation_seq_rollout_rr_voluntary_offer"),
                    "msm_hr_all": torch_causal_ora.get("msm", {}).get("hr_all_support"),
                    "msm_hr_channels": {
                        d: torch_causal_ora.get("msm", {}).get(f"hr_{d}") for d in DIMS
                    },
                    "dml_hr_fach": torch_causal_ora.get("dml", {}).get("rr_step_fach"),
                    "dml_hr_uebf": torch_causal_ora.get("dml", {}).get("rr_step_uebf"),
                    "dml_hr_psych": torch_causal_ora.get("dml", {}).get("rr_step_psych"),
                },
            },
        }
        _atomic_write_json(seed_out / "seed_record.json", record)
        return record
    finally:
        shutil.rmtree(scen_dir, ignore_errors=True)


def _run_stage3_single_seed_worker(seed_idx: int, pop_seed: int, n_students: int, tmp_root: Path, out_root: Path) -> Dict[str, Any]:
    """
    Isolierter Subprozess für genau einen Seed aus Block 3:
      - `S00_placebo_null` (wahre Nullwirkung RR=1.0000 trotz voller Krisen-Selbstselektion)
      - `S17_harmful_overload` (echter Netto-Schaden RR>1.0, NNH endlich)
      - Policy-Targeting-Stresstest über 4 Regime (`P1`..`P4`)
    """
    for env_k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[env_k] = "1"
    seed_tag = f"seed_{seed_idx:02d}_{pop_seed}"
    seed_out = out_root / "per_seed" / seed_tag
    seed_out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    falsification_regimes = {
        "S00_placebo_null": {
            "support_effect_multiplier": 0.0,
            "support_kosten_faktor": 0.0,
            "overload_penalty_factor": 0.0,
            "overload_penalty_cap": 0.0,
        },
        "S17_harmful_overload": {
            "support_effect_multiplier": 0.0,
            "support_kosten_faktor": 2.0,
            "overload_penalty_factor": 0.20,
            "overload_penalty_cap": 0.45,
        },
    }

    fals_results: Dict[str, Any] = {}
    for reg_id, ov in falsification_regimes.items():
        sc_dir = tmp_root / f"{reg_id}_{seed_tag}"
        if sc_dir.exists():
            shutil.rmtree(sc_dir, ignore_errors=True)
        try:
            cfg_r = copy.deepcopy(CONFIG)
            cfg_r["n_studierende"] = int(n_students)
            cfg_r["log_every_n_studis"] = max(100000, int(n_students) + 1)
            cfg_r.update(ov)

            for u_k in ("A", "B"):
                _simulate_single_universe_worker((f"{reg_id}_{seed_tag}", u_k, UNIVERSES[u_k], cfg_r, pop_seed, True, str(tmp_root)))
                aggregiere_daten(sc_dir / f"universe_{u_k}", backend="duckdb")

            u_out = load_universe_outcomes(sc_dir)
            gt_r = compute_simulator_ground_truth(sc_dir, u_out)
            u_a = sc_dir / "universe_A"

            panel_std, feat_std, _, _ = fb.build_semester_panel_df(u_a, mode="standard", temporal="prev")
            panel_ora, feat_ora, _, _ = fb.build_semester_panel_df(u_a, mode="oracle", temporal="prev")
            est_std = run_causal_estimators_on_panel(panel_std, feat_std, mode="standard", seed=42 + seed_idx)
            est_ora = run_causal_estimators_on_panel(panel_ora, feat_ora, mode="oracle", seed=42 + seed_idx)

            arr_true = float(gt_r["knockout_arr_pp"]["total_A_vs_B"])
            nc_r = gt_r["noncompletion_rates_h16"]
            fals_results[reg_id] = {
                "ground_truth": {
                    "cohort_dropout_A_pct": round(float(nc_r["A"]) * 100.0, 4),
                    "cohort_dropout_B_pct": round(float(nc_r["B"]) * 100.0, 4),
                    "cohort_arr_pp": round(arr_true, 4),
                    "cohort_rr": round(float(gt_r["knockout_rr"]["total_A_vs_B"]), 4),
                    "effective_nnt": round(100.0 / arr_true, 2) if arr_true > 1e-6 else None,
                    "effective_nnh": round(100.0 / abs(arr_true), 2) if arr_true < -1e-6 else None,
                    "att_hr": {
                        d: round(float(gt_r["att_knockout_hr"][d]), 4) if gt_r["att_knockout_hr"].get(d) is not None else None
                        for d in DIMS
                    },
                },
                "est_standard": est_std,
                "est_oracle": est_ora,
            }
        finally:
            shutil.rmtree(sc_dir, ignore_errors=True)

    # Policy-Stresstest über 4 kontrollierte Regime (Wann verliert Uplift seinen Vorsprung ggü. der 2-Variablen-Regel?)
    policy_stress_specs = [
        ("P1_baseline", {}, None),
        ("P2_high_exam_noise", {"gewicht_rauschen": 0.36}, None),
        ("P3_small_train_N1200", {}, 1200),
        ("P4_weak_homogeneous_rct", {"support_effect_multiplier": 0.5, "rct_support_uptake": True}, None),
    ]
    policy_stress_results: Dict[str, Any] = {}
    base_cached_dir: Optional[Path] = None

    try:
        for p_id, p_ov, max_tr in policy_stress_specs:
            # P3 nutzt exakt dieselbe Population wie P1, aber nur N_train = 1.200 für das Modelltraining!
            if p_id == "P3_small_train_N1200" and base_cached_dir is not None and base_cached_dir.exists():
                pol_res = _evaluate_branched_t2_custom(
                    base_cached_dir, budgets=(0.10, 0.20), max_train_students=max_tr, seed=42 + seed_idx
                )
                policy_stress_results[p_id] = pol_res
                continue

            p_dir = tmp_root / f"{p_id}_{seed_tag}"
            if p_dir.exists():
                shutil.rmtree(p_dir, ignore_errors=True)
            cfg_p = copy.deepcopy(CONFIG)
            cfg_p["n_studierende"] = int(n_students)
            cfg_p["log_every_n_studis"] = max(100000, int(n_students) + 1)
            cfg_p.update(p_ov)

            _simulate_single_universe_worker((f"{p_id}_{seed_tag}", "A", UNIVERSES["A"], cfg_p, pop_seed, True, str(tmp_root)))
            aggregiere_daten(p_dir / "universe_A", backend="duckdb")
            simulate_branched_landmark_universes(
                t0=2, cfg_override=cfg_p, population_seed=pop_seed, out_dir=p_dir, save_csv=True
            )
            pol_res = _evaluate_branched_t2_custom(
                p_dir, budgets=(0.10, 0.20), max_train_students=max_tr, seed=42 + seed_idx
            )
            policy_stress_results[p_id] = pol_res

            if p_id == "P1_baseline":
                base_cached_dir = p_dir
            else:
                shutil.rmtree(p_dir, ignore_errors=True)
    finally:
        if base_cached_dir is not None and base_cached_dir.exists():
            shutil.rmtree(base_cached_dir, ignore_errors=True)

    record = {
        "seed_index": int(seed_idx),
        "population_seed": int(pop_seed),
        "n_students": int(n_students),
        "elapsed_seconds": round(time.time() - t0, 2),
        "falsification": fals_results,
        "policy_stress": policy_stress_results,
    }
    _atomic_write_json(seed_out / "seed_record.json", record)
    return record


# =============================================================================
# Aggregations-Routinen für saubere JSON-Zusammenfassungen
# =============================================================================

def _summarize_vec(arr: Sequence[float]) -> Dict[str, Optional[float]]:
    vals = np.asarray([x for x in arr if x is not None and not np.isnan(x)], dtype=float)
    if len(vals) == 0:
        return {"mean": None, "sd": None, "p2_5": None, "p97_5": None, "share_gt_0_pct": None}
    return {
        "mean": round(float(np.mean(vals)), 4),
        "sd": round(float(np.std(vals, ddof=1)), 4) if len(vals) > 1 else None,
        "p2_5": round(float(np.percentile(vals, 2.5)), 4),
        "p97_5": round(float(np.percentile(vals, 97.5)), 4),
        "share_gt_0_pct": round(100.0 * float(np.mean(vals > 0.0)), 1),
    }


def _aggregate_stage2(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not records:
        return {}
    # 1. Policy über alle 6 Budgets
    policy_agg: Dict[str, Any] = {}
    sample_budgets = list(records[0]["policy_t2_multi_budget"]["policies_by_budget"].keys())
    for b_key in sample_budgets:
        policy_agg[b_key] = {"strategies_prevented_per_1000": {}, "paired_deltas_per_1000": {}}
        for strat in (
            "random_lottery",
            "admin_rule_2var",
            "ml_risk_score",
            "t_learner_cate",
            "dr_aipw_cate",
            "oracle_dr_aipw_uptake_cate",
            "pilot_regime_cate",
            "oracle_features_paired_learner",
            "exante_conditional_oracle_bound",
            "omniscient_outcome_bound",
        ):
            if not all(strat in r["policy_t2_multi_budget"]["policies_by_budget"][b_key] for r in records):
                continue
            vals = [r["policy_t2_multi_budget"]["policies_by_budget"][b_key][strat]["prevented_per_1000_eligible"] for r in records]
            policy_agg[b_key]["strategies_prevented_per_1000"][strat] = _summarize_vec(vals)
        for d_key in (
            "t_learner_minus_admin_2var",
            "t_learner_minus_ml_risk",
            "dr_aipw_minus_admin_2var",
            "dr_aipw_minus_ml_risk",
            "admin_2var_minus_ml_risk",
            "pilot_regime_minus_dr_aipw",
            "pilot_regime_minus_admin_2var",
        ):
            if d_key not in records[0]["policy_t2_multi_budget"]["policies_by_budget"][b_key]["_paired_deltas_per_1000"]:
                continue
            d_vals = [r["policy_t2_multi_budget"]["policies_by_budget"][b_key]["_paired_deltas_per_1000"][d_key] for r in records]
            policy_agg[b_key]["paired_deltas_per_1000"][d_key] = _summarize_vec(d_vals)

    # 2. Prädiktiver Direktvergleich
    pred_agg: Dict[str, Any] = {}
    for task_key, metrics_map in records[0]["predictive_head_to_head"].items():
        pred_agg[task_key] = {}
        for m_key in metrics_map.keys():
            pred_agg[task_key][m_key] = _summarize_vec([r["predictive_head_to_head"][task_key][m_key] for r in records])

    # 3. 1-Schritt Estimand-Auflösung (Offer-ITT vs. Treated-ATT vs. Tabular Oracle G-Comp)
    step_decomp_agg: Dict[str, Any] = {}
    for d in DIMS:
        step_decomp_agg[d] = {
            "sem2_uptake_share_pct": _summarize_vec([r["ground_truth"]["step2_uptake_share_pct"][d] for r in records]),
            "true_step2_offer_itt_rr": _summarize_vec([r["ground_truth"]["step2_offer_itt_rr"][d] for r in records]),
            "true_step2_treated_att_rr": _summarize_vec([r["ground_truth"]["step2_treated_att_rr"][d] for r in records]),
            "tabular_gcomp_oracle_do_all_rr": _summarize_vec([r["tabular_gcomp_oracle_rr"][d] for r in records]),
        }

    # 4. PyTorch Kausal-Schätzer
    torch_causal_agg: Dict[str, Any] = {}
    for mode_k in ("standard", "oracle"):
        torch_causal_agg[mode_k] = {
            "true_cohort_arr_pp": _summarize_vec([r["ground_truth"]["cohort_arr_pp"] for r in records]),
            "gcomp_arr_pp": _summarize_vec([r["torch_causal"][mode_k]["gcomp_arr_pp"] for r in records]),
            "true_cohort_rr": _summarize_vec([r["ground_truth"]["cohort_rr"] for r in records]),
            "gcomp_rr": _summarize_vec([r["torch_causal"][mode_k]["gcomp_rr"] for r in records]),
            "gcomp_seq_voluntary_rr": _summarize_vec([r["torch_causal"][mode_k].get("gcomp_seq_voluntary_rr") for r in records]),
            "msm_hr_all": _summarize_vec([r["torch_causal"][mode_k]["msm_hr_all"] for r in records]),
            "msm_hr_channels": {
                d: _summarize_vec([r["torch_causal"][mode_k]["msm_hr_channels"][d] for r in records]) for d in DIMS
            },
            "dml_hr": {
                "fachlich": _summarize_vec([r["torch_causal"][mode_k]["dml_hr_fach"] for r in records]),
                "ueberfachlich": _summarize_vec([r["torch_causal"][mode_k]["dml_hr_uebf"] for r in records]),
                "psychosozial": _summarize_vec([r["torch_causal"][mode_k]["dml_hr_psych"] for r in records]),
            },
        }

    return {
        "n_completed_seeds": len(records),
        "policy_t2_multi_budget_summary": policy_agg,
        "predictive_gbdt_vs_dl_summary": pred_agg,
        "gcomp_estimand_resolution_summary": step_decomp_agg,
        "torch_causal_multiseed_summary": torch_causal_agg,
    }


def _aggregate_stage3(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not records:
        return {}
    fals_agg: Dict[str, Any] = {}
    for reg_id in ("S00_placebo_null", "S17_harmful_overload"):
        gt_arr = [r["falsification"][reg_id]["ground_truth"]["cohort_arr_pp"] for r in records]
        gt_rr = [r["falsification"][reg_id]["ground_truth"]["cohort_rr"] for r in records]
        est_summary: Dict[str, Any] = {}

        specs = [
            ("naive_unadjusted_std", "est_standard", "naive_unadjusted", None),
            ("extended_cox_std", "est_standard", "extended_cox_tvc", "ci95"),
            ("extended_cox_ora", "est_oracle", "extended_cox_tvc", "ci95"),
            ("msm_cloglog_std", "est_standard", "msm_iptw_cloglog_hr", "ci95"),
            ("msm_cloglog_ora", "est_oracle", "msm_iptw_cloglog_hr", "ci95"),
            ("dml_robinson_bin_std", "est_standard", "dml_multivariate_robinson_rr_step_binary", "ci95"),
            ("dml_robinson_bin_ora", "est_oracle", "dml_multivariate_robinson_rr_step_binary", "ci95"),
            ("gcomp_step_std", "est_standard", "gcomp_step_standardized_rr", None),
            ("gcomp_step_ora", "est_oracle", "gcomp_step_standardized_rr", None),
        ]
        for label, bucket, e_key, ci_key in specs:
            est_summary[label] = {}
            for d in DIMS:
                vals = np.array([r["falsification"][reg_id][bucket][e_key][d] for r in records], dtype=float)
                cov_1: Optional[float] = None
                rej_rate: Optional[float] = None
                cov_cp_ci: Optional[List[float]] = None
                if ci_key is not None:
                    cov_flags = []
                    for r in records:
                        ci = (r["falsification"][reg_id][bucket][e_key].get(ci_key) or {}).get(d)
                        if ci is not None and len(ci) == 2:
                            cov_flags.append(int(ci[0] <= 1.0 <= ci[1]))
                    if cov_flags:
                        from deepsupport.causal.iv_encouragement import clopper_pearson_ci95_pct
                        k_c = int(sum(cov_flags))
                        n_c = int(len(cov_flags))
                        cov_1 = round(100.0 * float(k_c) / float(n_c), 1)
                        rej_rate = round(100.0 - cov_1, 1)
                        cov_cp_ci = clopper_pearson_ci95_pct(k_c, n_c)
                is_null_regime = (reg_id == "S00_placebo_null")
                est_summary[label][d] = {
                    "mean_est": round(float(np.mean(vals)), 4),
                    "sd_est": round(float(np.std(vals, ddof=1)), 4) if len(vals) > 1 else None,
                    "share_lt_1_protective_pct": round(100.0 * float(np.mean(vals < 1.0)), 1),
                    "share_gt_1_harmful_pct": round(100.0 * float(np.mean(vals > 1.0)), 1),
                    "ci95_covers_null_1_pct": cov_1,
                    "ci95_covers_null_1_clopper_pearson_pct": cov_cp_ci,
                    "type1_reject_null_1_pct": rej_rate if is_null_regime else None,
                    "power_reject_null_1_pct": rej_rate if not is_null_regime else None,
                }
        fals_agg[reg_id] = {
            "true_cohort_arr_pp": _summarize_vec(gt_arr),
            "true_cohort_rr": _summarize_vec(gt_rr),
            "estimators": est_summary,
        }

    stress_agg: Dict[str, Any] = {}
    for p_id in ("P1_baseline", "P2_high_exam_noise", "P3_small_train_N1200", "P4_weak_homogeneous_rct"):
        stress_agg[p_id] = {}
        for b_key in ("budget_10pct", "budget_20pct"):
            b_sample = records[0]["policy_stress"][p_id]["policies_by_budget"][b_key]
            entry_b: Dict[str, Any] = {
                "admin_rule_2var_per_1000": _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["admin_rule_2var"]["prevented_per_1000_eligible"] for r in records]
                ),
                "ml_risk_score_per_1000": _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["ml_risk_score"]["prevented_per_1000_eligible"] for r in records]
                ),
                "t_learner_cate_per_1000": _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["t_learner_cate"]["prevented_per_1000_eligible"] for r in records]
                ),
                "dr_aipw_cate_per_1000": _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["dr_aipw_cate"]["prevented_per_1000_eligible"] for r in records]
                ),
                "delta_t_learner_minus_admin_2var_per_1000": _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["_paired_deltas_per_1000"]["t_learner_minus_admin_2var"] for r in records]
                ),
                "delta_dr_aipw_minus_admin_2var_per_1000": _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["_paired_deltas_per_1000"]["dr_aipw_minus_admin_2var"] for r in records]
                ),
                "delta_dr_aipw_minus_ml_risk_per_1000": _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["_paired_deltas_per_1000"]["dr_aipw_minus_ml_risk"] for r in records]
                ),
            }
            if "pilot_regime_cate" in b_sample:
                entry_b["pilot_regime_cate_per_1000"] = _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["pilot_regime_cate"]["prevented_per_1000_eligible"] for r in records]
                )
            if "oracle_feature_cate" in b_sample:
                entry_b["oracle_feature_cate_per_1000"] = _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["oracle_feature_cate"]["prevented_per_1000_eligible"] for r in records]
                )
            if "omniscient_outcome_bound" in b_sample:
                entry_b["omniscient_outcome_bound_per_1000"] = _summarize_vec(
                    [r["policy_stress"][p_id]["policies_by_budget"][b_key]["omniscient_outcome_bound"]["prevented_per_1000_eligible"] for r in records]
                )
            stress_agg[p_id][b_key] = entry_b

    return {
        "n_completed_seeds": len(records),
        "falsification_summary": fals_agg,
        "policy_stress_test_summary": stress_agg,
    }


# =============================================================================
# Haupt-Orchestrator (Subprozess-isoliert, Checkpointed, Zerstörungsfrei)
# =============================================================================

def _run_subprocess_streaming(cmd: List[str]) -> int:
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line, end="")
    return proc.wait()


def run_overnight_chain(
    out_root: Path = Path("outputs/overnight_v5_extensions"),
    tmp_root: Path = Path("data_v5_overnight_tmp"),
    ablation_data_dir: Path = Path("data_v5_grid/S01_baseline/universe_A"),
    n_seeds_stage2: int = 20,
    n_seeds_stage3: int = 20,
    n_students: int = 20000,
    stage3_workers: int = 4,
    smoke_check: bool = False,
) -> None:
    out_root = Path(out_root).resolve()
    tmp_root = Path(tmp_root).resolve()
    ablation_data_dir = Path(ablation_data_dir).resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    if smoke_check:
        n_seeds_stage2 = 1
        n_seeds_stage3 = 1
        n_students = 1200

    log_dir = out_root / "logs"
    ckpt_path = out_root / "checkpoints" / "overnight_checkpoint.json"
    hb_path = log_dir / "overnight_heartbeat.json"

    tee = TeeLogger(log_dir / "overnight_chain.log")
    old_stdout = sys.stdout
    sys.stdout = tee  # type: ignore[assignment]
    parent_proc = psutil.Process(os.getpid())
    t_start = time.time()

    try:
        ckpt: Dict[str, Any] = {"stage1_done": [], "stage2_done": [], "stage3_done": []}
        if ckpt_path.exists() and not smoke_check:
            try:
                ckpt = json.loads(ckpt_path.read_text(encoding="utf-8"))
            except Exception:
                pass

        ablation_runs = ["R9", "R7"] if smoke_check else ABLATION_RUN_IDS
        total_units = len(ablation_runs) + n_seeds_stage2 + n_seeds_stage3
        durations: List[float] = []

        def _update_hb(stage_name: str, last_unit: str, status: str = "RUNNING") -> None:
            done_u = (
                len([x for x in ckpt["stage1_done"] if x in ablation_runs])
                + len([x for x in ckpt["stage2_done"] if x < n_seeds_stage2])
                + len([x for x in ckpt["stage3_done"] if x < n_seeds_stage3])
            )
            rem_u = max(0, total_units - done_u)
            avg_s = float(np.mean(durations)) if durations else 180.0
            _atomic_write_json(
                hb_path,
                {
                    "status": status,
                    "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "current_stage": stage_name,
                    "last_completed_unit": last_unit,
                    "completed_units": done_u,
                    "total_units": total_units,
                    "progress_pct": round(100.0 * done_u / max(1, total_units), 1),
                    "eta_minutes": round((rem_u * avg_s) / 60.0, 1),
                    "parent_rss_mb": round(parent_proc.memory_info().rss / (1024 * 1024), 1),
                    "output_root": _rel_posix(out_root),
                },
            )

        from deepsupport.evaluation.table_renderer import read_package_version
        pkg_v = read_package_version(REPO_ROOT)
        print("=" * 90)
        print(f"  DEEPSUPPORT v{pkg_v} (DGP V{CONFIG.get('dgp_version', '5.1')}) — LOKALE ÜBER-NACHT-KETTE (1 -> 2 -> 3, ZERSTÖRUNGSFREI)")
        print(f"  Output-Pfad : {_rel_posix(out_root)}")
        print(f"  Umfang      : Stage1={len(ablation_runs)} Ablations-Läufe | Stage2={n_seeds_stage2} Seeds | Stage3={n_seeds_stage3} Seeds (N={n_students:,})")
        print("=" * 90)
        _update_hb("STAGE1_INIT", "none", "RUNNING")

        # ---------------------------------------------------------------------
        # BLOCK 1: Architektur-Ablation R0..R11 auf DGP V5.0
        # ---------------------------------------------------------------------
        s1_out = out_root / "stage1_ablation_v5"
        s1_out.mkdir(parents=True, exist_ok=True)
        ablation_script = REPO_ROOT / "src" / "deepsupport" / "runners" / "run_architecture_ablation.py"

        for rid in ablation_runs:
            if rid in ckpt["stage1_done"] and not smoke_check:
                print(f"[SKIP] Stage 1 :: {rid} bereits erledigt.")
                continue
            t_u = time.time()
            print(f"\n>>> [{time.strftime('%H:%M:%S')}] Stage 1 :: Starte Ablations-Run {rid} ...")
            cmd = [
                sys.executable,
                "-u",
                str(ablation_script),
                "--data_dir",
                str(ablation_data_dir),
                "--output_dir",
                str(s1_out),
                "--runs",
                rid,
            ]
            if smoke_check:
                cmd.extend(["--smoke_test", "--overwrite"])
            rc = _run_subprocess_streaming(cmd)
            dur = round(time.time() - t_u, 2)
            if rc == 0:
                durations.append(dur)
                if rid not in ckpt["stage1_done"]:
                    ckpt["stage1_done"].append(rid)
                _atomic_write_json(ckpt_path, ckpt)
                _update_hb("STAGE1_ABLATION_V5", f"ablation::{rid}")
                print(f"<<< [OK] Stage 1 :: {rid} fertig in {dur:.1f}s.")
            else:
                print(f"!!! [WARN] Stage 1 :: {rid} Exit-Code {rc} nach {dur:.1f}s.")

        # ---------------------------------------------------------------------
        # BLOCK 2: Multi-Seed (DL-Kausal + GBDT-vs-DL + Policy-Budgets)
        # ---------------------------------------------------------------------
        s2_out = out_root / "stage2_multiseed_dl_and_policy"
        s2_out.mkdir(parents=True, exist_ok=True)
        s2_records: List[Dict[str, Any]] = []

        for s_idx in range(n_seeds_stage2):
            pop_seed = 20000 + s_idx
            rec_file = s2_out / "per_seed" / f"seed_{s_idx:02d}_{pop_seed}" / "seed_record.json"
            if (s_idx in ckpt["stage2_done"] or rec_file.exists()) and not smoke_check:
                if rec_file.exists():
                    s2_records.append(json.loads(rec_file.read_text(encoding="utf-8")))
                if s_idx not in ckpt["stage2_done"]:
                    ckpt["stage2_done"].append(s_idx)
                print(f"[SKIP] Stage 2 :: Seed {s_idx} ({pop_seed}) bereits vorhanden.")
                continue

            t_u = time.time()
            print(f"\n>>> [{time.strftime('%H:%M:%S')}] Stage 2 :: Starte Seed {s_idx + 1}/{n_seeds_stage2} (pop_seed={pop_seed}, N={n_students:,}) ...")
            cmd = [
                sys.executable,
                "-u",
                str(Path(__file__).resolve()),
                "--_worker_stage",
                "2",
                "--_seed_idx",
                str(s_idx),
                "--_pop_seed",
                str(pop_seed),
                "--n_students",
                str(n_students),
                "--tmp_root",
                str(tmp_root),
                "--out_root",
                str(s2_out),
            ]
            rc = _run_subprocess_streaming(cmd)
            dur = round(time.time() - t_u, 2)
            if rc == 0 and rec_file.exists():
                durations.append(dur)
                s2_records.append(json.loads(rec_file.read_text(encoding="utf-8")))
                ckpt["stage2_done"].append(s_idx)
                _atomic_write_json(ckpt_path, ckpt)
                _atomic_write_json(s2_out / "stage2_multiseed_summary.json", _aggregate_stage2(s2_records))
                _update_hb("STAGE2_MULTISEED_DL_POLICY", f"stage2::seed_{s_idx:02d}")
                print(f"<<< [OK] Stage 2 :: Seed {s_idx + 1}/{n_seeds_stage2} fertig in {dur:.1f}s.")
            else:
                print(f"!!! [WARN] Stage 2 :: Seed {s_idx} Exit-Code {rc} nach {dur:.1f}s.")

        if s2_records:
            _atomic_write_json(s2_out / "stage2_multiseed_summary.json", _aggregate_stage2(s2_records))

        # ---------------------------------------------------------------------
        # BLOCK 3: Falsifikation (S00 Placebo, S17 Harm) & Policy-Stresstest (Parallel!)
        # ---------------------------------------------------------------------
        s3_out = out_root / "stage3_falsification_and_policy_stress"
        s3_out.mkdir(parents=True, exist_ok=True)
        s3_records: List[Dict[str, Any]] = []
        pending_s3: List[int] = []

        for s_idx in range(n_seeds_stage3):
            pop_seed = 30000 + s_idx
            rec_file = s3_out / "per_seed" / f"seed_{s_idx:02d}_{pop_seed}" / "seed_record.json"
            if (s_idx in ckpt["stage3_done"] or rec_file.exists()) and not smoke_check:
                if rec_file.exists():
                    s3_records.append(json.loads(rec_file.read_text(encoding="utf-8")))
                if s_idx not in ckpt["stage3_done"]:
                    ckpt["stage3_done"].append(s_idx)
                print(f"[SKIP] Stage 3 :: Seed {s_idx} ({pop_seed}) bereits vorhanden.")
            else:
                pending_s3.append(s_idx)

        if pending_s3:
            w_cnt = 1 if smoke_check else max(1, int(stage3_workers))
            print(f"\n>>> [{time.strftime('%H:%M:%S')}] Stage 3 :: Starte {len(pending_s3)} verbleibende Seeds parallel auf {w_cnt} Workern ...")

            def _exec_s3_seed(s_idx: int) -> tuple[int, int, float, Path]:
                pop_seed = 30000 + s_idx
                rec_file = s3_out / "per_seed" / f"seed_{s_idx:02d}_{pop_seed}" / "seed_record.json"
                t_u = time.time()
                cmd = [
                    sys.executable,
                    "-u",
                    str(Path(__file__).resolve()),
                    "--_worker_stage",
                    "3",
                    "--_seed_idx",
                    str(s_idx),
                    "--_pop_seed",
                    str(pop_seed),
                    "--n_students",
                    str(n_students),
                    "--tmp_root",
                    str(tmp_root),
                    "--out_root",
                    str(s3_out),
                ]
                proc_res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                return s_idx, proc_res.returncode, round(time.time() - t_u, 2), rec_file

            with ThreadPoolExecutor(max_workers=w_cnt) as pool:
                futs = {pool.submit(_exec_s3_seed, idx): idx for idx in pending_s3}
                for fut in as_completed(futs):
                    s_idx, rc, dur, rec_file = fut.result()
                    if rc == 0 and rec_file.exists():
                        durations.append(dur / max(1, w_cnt))
                        s3_records.append(json.loads(rec_file.read_text(encoding="utf-8")))
                        s3_records.sort(key=lambda r: r["seed_index"])
                        if s_idx not in ckpt["stage3_done"]:
                            ckpt["stage3_done"].append(s_idx)
                        _atomic_write_json(ckpt_path, ckpt)
                        _atomic_write_json(s3_out / "stage3_falsification_stress_summary.json", _aggregate_stage3(s3_records))
                        _update_hb("STAGE3_FALSIFICATION_STRESS", f"stage3::seed_{s_idx:02d}")
                        print(f"<<< [OK] Stage 3 :: Seed {s_idx + 1}/{n_seeds_stage3} fertig in {dur:.1f}s ({len(ckpt['stage3_done'])}/{n_seeds_stage3} erledigt).")
                    else:
                        print(f"!!! [WARN] Stage 3 :: Seed {s_idx} Exit-Code {rc} nach {dur:.1f}s.")

        if s3_records:
            _atomic_write_json(s3_out / "stage3_falsification_stress_summary.json", _aggregate_stage3(s3_records))

        if tmp_root.exists():
            shutil.rmtree(tmp_root, ignore_errors=True)

        total_min = round((time.time() - t_start) / 60.0, 2)
        _update_hb("ALL_DONE", "completed", "COMPLETED")
        print("\n" + "=" * 90)
        print(f"  ÜBER-NACHT-KETTE 1 -> 2 -> 3 KOMPLETT ABGESCHLOSSEN IN {total_min:.1f} MINUTEN")
        print("=" * 90)
    finally:
        sys.stdout = old_stdout
        tee.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="DeepSupport V5.0 Non-Destructive Overnight Chain (1->2->3)")
    parser.add_argument("--out_root", type=str, default="outputs/overnight_v5_extensions")
    parser.add_argument("--tmp_root", type=str, default="data_v5_overnight_tmp")
    parser.add_argument("--ablation_data_dir", type=str, default="data_v5_grid/S01_baseline/universe_A")
    parser.add_argument("--n_seeds_stage2", type=int, default=20)
    parser.add_argument("--n_seeds_stage3", type=int, default=20)
    parser.add_argument("--n_students", type=int, default=20000)
    parser.add_argument("--stage3_workers", type=int, default=4)
    parser.add_argument("--smoke_check", action="store_true")

    # Interne Subprozess-Worker-Argumente
    parser.add_argument("--_worker_stage", type=str, default=None)
    parser.add_argument("--_seed_idx", type=int, default=0)
    parser.add_argument("--_pop_seed", type=int, default=20000)
    args = parser.parse_args()

    if args._worker_stage == "2":
        _run_stage2_single_seed_worker(
            seed_idx=args._seed_idx,
            pop_seed=args._pop_seed,
            n_students=args.n_students,
            tmp_root=Path(args.tmp_root).resolve(),
            out_root=Path(args.out_root).resolve(),
        )
        return
    if args._worker_stage == "3":
        _run_stage3_single_seed_worker(
            seed_idx=args._seed_idx,
            pop_seed=args._pop_seed,
            n_students=args.n_students,
            tmp_root=Path(args.tmp_root).resolve(),
            out_root=Path(args.out_root).resolve(),
        )
        return

    run_overnight_chain(
        out_root=Path(args.out_root),
        tmp_root=Path(args.tmp_root),
        ablation_data_dir=Path(args.ablation_data_dir),
        n_seeds_stage2=args.n_seeds_stage2,
        n_seeds_stage3=args.n_seeds_stage3,
        n_students=args.n_students,
        stage3_workers=args.stage3_workers,
        smoke_check=args.smoke_check,
    )


if __name__ == "__main__":
    main()
