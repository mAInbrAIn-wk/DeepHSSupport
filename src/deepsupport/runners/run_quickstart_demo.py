"""
3-Minuten Turnkey CPU Quickstart-Demo ohne Git-LFS (`run_quickstart_demo.py`).
=============================================================================
Läuft nach einem frischen Klonen komplett ohne große LFS-Dateien (`GIT_LFS_SKIP_SMUDGE=1`)
in ca. 1–2 Minuten auf einer normalen CPU durch und demonstriert alle Kernbefunde des
DeepSupport-V5-Frameworks an N = 2.500 synthetischen Studierenden:

  1. Confounding by Indication: Warum naive Beobachtungsmodelle Support als Risiko (RR > 1) sehen.
  2. Parallelwelten-Wahrheit & Principal Stratification: Wahre Risikosenkung (Welt A vs. B)
     und Auflösung des Verweildauer-Paradoxons auf identischen `Always-Dropouts`.
  3. Kausale Entzerrung: Extended Cox (`PHReg`), Robins-2000 MSM (`cloglog`) & Cross-Fitted DML.
  4. Tabellarisch-Nichtlinear vs. Sequenzmodell: Semester-Panel GBDT vs. Recurrent GRU.
  5. Allokations-Evaluation (`t0 = 0` & verzweigtes Landmark `t0 = 2`): 2-Variablen-Regel vs.
     ML-Risiko vs. Cross-Fitted DR-AIPW Uplift vs. Orakel-Risiko (`Lost-Causes`-Effekt).
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, Optional

import numpy as np

from deepsupport.data_engine.config import CONFIG
import deepsupport.data_engine.feature_builder as fb
from deepsupport.evaluation.causal_ground_truth_benchmark import (
    compute_simulator_ground_truth,
    load_universe_outcomes,
    run_causal_estimators_on_panel,
    run_policy_targeting_showcase,
    write_markdown_report,
)
from deepsupport.evaluation.table_renderer import (
    read_package_version,
    resolve_repo_root,
    write_run_manifest,
)
from deepsupport.models.longitudinal_gbdt_baselines import run_panel_gbdt_baselines
from deepsupport.simulation.sensitivity_grid import simulate_scenario_universes

REPO_ROOT = resolve_repo_root(__file__)


def _rel_posix(p: Path) -> str:
    try:
        return Path(p).resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    except Exception:
        return Path(p).as_posix()


def _has_optional_dl_dependencies() -> bool:
    """Prüft, ob die optionalen `[dl]`-Abhängigkeiten (`tensorflow` & `keras`) installiert sind."""
    for pkg in ("tensorflow", "keras"):
        try:
            if importlib.util.find_spec(pkg) is None:
                return False
        except ModuleNotFoundError:
            return False
    return True


def run_demo(
    n_students: int = 2500,
    pop_seed: int = 202605,
    out_dir: Path = Path("outputs/quickstart_demo_v5"),
    epochs_gru: int = 8,
    _gru_trainer_override: Optional[Callable[..., Any]] = None,
) -> Dict[str, Any]:
    t0 = time.time()
    out_dir = Path(out_dir)
    sim_root = out_dir / "sim_data"
    scen_id = "S01_quickstart"
    scen_dir = sim_root / scen_id
    out_dir.mkdir(parents=True, exist_ok=True)
    dgp_ver = str(CONFIG.get("dgp_version", "5.1"))
    pkg_ver = read_package_version(REPO_ROOT)

    print("=" * 80)
    print(f"  DEEPSUPPORT v{pkg_ver} (DGP V{dgp_ver}) — CPU QUICKSTART DEMO (N = {n_students:,}, OHNE GIT-LFS)")
    print("=" * 80)

    # 1. Synchronisierte Parallelwelten A (Support verfügbar) & B (Kein Support) simulieren
    print(f"\n[1/5] Simuliere synchronisierte Parallelwelten A & B unter DGP V{dgp_ver} ...")
    cfg_demo = deepcopy(CONFIG)
    cfg_demo["n_studierende"] = int(n_students)
    simulate_scenario_universes(
        scenario_id=scen_id,
        out_base=sim_root,
        universe_keys=("A", "B"),
        n_students=n_students,
        population_seed=pop_seed,
        aggregate=True,
        save_csv=True,
    )

    # 2. Ground Truth & Principal Stratification
    print("\n[2/5] Berechne Parallelwelten-Ground-Truth & Principal Stratification ...")
    universes = load_universe_outcomes(scen_dir)
    gt = compute_simulator_ground_truth(scen_dir, universes)
    ps = gt["principal_stratification_A_vs_B"]
    nc_rates = gt.get("noncompletion_rates_h16", gt["dropout_rates"])
    obs_sens = gt.get("observed_dropout_sensitivity", {})
    obs_rates = obs_sens.get("observed_dropout_rates", obs_sens.get("dropout_rates", {}))
    print(f"  -> Nicht-Abschluss H16 (Abbruch + Exmatrikulation + am Horizont aktiv):")
    print(f"     Welt B (kein Support) : {nc_rates['B']*100:.2f}% | Welt A (voller Zugang): {nc_rates['A']*100:.2f}% (ARR = {gt['knockout_arr_pp']['total_A_vs_B']:+.2f} pp)")
    if "A" in obs_rates and "B" in obs_rates:
        obs_arr = obs_sens.get("knockout_arr_pp", {}).get("total_A_vs_B")
        obs_arr_str = f" (ARR = {obs_arr:+.2f} pp)" if obs_arr is not None else ""
        print(f"  -> Beobachteter Abbruch (y_observed_dropout, ohne Horizont-Aktive):")
        print(f"     Welt B (kein Support) : {obs_rates['B']*100:.2f}% | Welt A (voller Zugang): {obs_rates['A']*100:.2f}%{obs_arr_str}")
    print(
        f"  -> Always-Noncompleters (n={ps['strata']['always_dropouts']['n']}): "
        f"Dauer Welt A = {ps['strata']['always_dropouts']['mean_duration_A']:.2f} Sem. "
        f"vs. Welt B = {ps['strata']['always_dropouts']['mean_duration_B']:.2f} Sem. "
        f"(Delta = {ps['strata']['always_dropouts']['mean_delta_A_minus_B']:+.2f} Sem.)"
    )

    # 3. Kausalschätzer auf Beobachtungsdaten von Welt A
    print("\n[3/5] Schätze Beobachtungs-Kausalmodelle auf Welt A (`standard` vs. `oracle`) ...")
    u_a_dir = scen_dir / "universe_A"
    panel_std, feat_std, *_ = fb.build_semester_panel_df(u_a_dir, mode="standard", temporal="prev")
    est_std = run_causal_estimators_on_panel(panel_std, feat_std, mode="standard", seed=42)
    panel_ora, feat_ora, *_ = fb.build_semester_panel_df(u_a_dir, mode="oracle", temporal="prev")
    est_ora = run_causal_estimators_on_panel(panel_ora, feat_ora, mode="oracle", seed=42)

    print(
        f"  -> Ueberfachlicher Support: Naiv RR = {est_std['naive_unadjusted']['ueberfachlich']:.4f} "
        f"| DML RR_step (`standard`) = {est_std['dml_multivariate_robinson_rr_step_binary']['ueberfachlich']:.4f} "
        f"| DML RR_step (`oracle`) = {est_ora['dml_multivariate_robinson_rr_step_binary']['ueberfachlich']:.4f}"
    )

    # 4. GBDT vs. Sequenz-GRU auf identischem Studierenden-Split
    print("\n[4/5] Vergleiche Semester-Panel GBDT vs. Recurrent Semester GRU (kanonischer Split) ...")
    gbdt_res = run_panel_gbdt_baselines(u_a_dir, output_dir=out_dir, panel_type="semester", mode="standard", temporal="prev")
    gbdt_auc = gbdt_res["semester_panel_hist_gbdt"]["roc_auc"]
    gru_auc = None
    gru_status = "skipped_missing_dependency"
    gru_error: Optional[str] = None
    summary_json = out_dir / "quickstart_summary.json"

    has_dl = (_gru_trainer_override is not None) or _has_optional_dl_dependencies()
    if not has_dl:
        print(
            f"  -> Semester-Hazard ROC-AUC: HistGBDT = {gbdt_auc:.4f} "
            "(Optionale `[dl]`-Extras nicht installiert -> GRU übersprungen)"
        )
    else:
        try:
            if _gru_trainer_override is not None:
                trainer_fn = _gru_trainer_override
            else:
                from deepsupport.models.semester_gru import train_recurrent_survival_model as trainer_fn
            trainer_fn(u_a_dir, temporal="prev", mode="standard", epochs=epochs_gru, batch_size=128, output_dir=out_dir)
            gru_json = json.loads(
                (out_dir / "metrics" / "recurrent_survival_gru_standard_prev_metrics.json").read_text(encoding="utf-8")
            )
            gru_auc = gru_json["roc_auc"]
            gru_status = "ok"
            print(f"  -> Semester-Hazard ROC-AUC: HistGBDT = {gbdt_auc:.4f} | Keras GRU = {gru_auc:.4f}")
        except Exception as exc:
            gru_status = "failed"
            gru_error = f"{type(exc).__name__}: {exc}"
            fail_payload = {
                "status": "failed",
                "scenario": scen_id,
                "n_students": int(n_students),
                "population_seed": int(pop_seed),
                "predictive_comparison": {
                    "semester_hist_gbdt_roc_auc": gbdt_auc,
                    "semester_gru_roc_auc": None,
                    "gru_status": gru_status,
                    "gru_error": gru_error,
                },
            }
            with open(summary_json, "w", encoding="utf-8") as f:
                json.dump(fail_payload, f, indent=2, ensure_ascii=False)
            raise

    # 5. Beide Policy-Targeting-Horizonte (t0=0 & Verzweigungs-Landmark t0=2)
    print("\n[5/5] Evaluiere Allokations-Strategien bei 10–30 % Budget (t0=0 & verzweigtes t0=2) ...")
    policy = run_policy_targeting_showcase(
        scen_dir,
        universes,
        population_seed=pop_seed,
        n_boot=200,
        run_branched_t2=True,
        n_exante_replicates=8,
        exante_max_workers=1,
    )

    elapsed = round(time.time() - t0, 2)
    manifest_p = write_run_manifest(
        out_dir,
        run_id="quickstart_demo_v5",
        dgp_version=dgp_ver,
        config=cfg_demo,
        population_seed=pop_seed,
        split_seed=42,
        n_students=n_students,
        data_dir=_rel_posix(scen_dir),
        project_root=REPO_ROOT,
    )

    bench_json = out_dir / "metrics" / "causal_ground_truth_benchmark.json"
    bench_json.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "status": "ok",
        "scenario": scen_id,
        "dgp_version": dgp_ver,
        "endpoint": "y_noncompletion_h16",
        "n_students": int(n_students),
        "population_seed": int(pop_seed),
        "demo_note": (
            f"Kleiner CPU-Demonstrationslauf (N={int(n_students)}, Seed={int(pop_seed)}); "
            "der publizierte Hauptreferenzlauf liegt unter outputs/S01_baseline_v51/ (N=50000, Seed=99999)."
        ),
        "scenario_dir": _rel_posix(scen_dir),
        "manifest_path": _rel_posix(manifest_p),
        "elapsed_seconds": elapsed,
        "simulator_ground_truth": gt,
        "estimators_standard": est_std,
        "estimators_oracle": est_ora,
        "predictive_comparison": {
            "semester_hist_gbdt_roc_auc": gbdt_auc,
            "semester_gru_roc_auc": gru_auc,
            "gru_status": gru_status,
            "gru_error": gru_error,
        },
        "policy_targeting_showcase": policy,
    }
    with open(bench_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    with open(summary_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    report_md = out_dir / "quickstart_demo_report.md"
    write_markdown_report(report_md, bench_json, gt, est_std, est_ora, policy, project_root=REPO_ROOT)

    print("\n" + "=" * 80)
    print(f"  [OK] QUICKSTART DEMO IN {elapsed:.1f}s BEENDET!")
    print(f"  JSON-Metriken : {bench_json}")
    print(f"  Markdown-Report: {report_md}")
    print("=" * 80)
    return payload


def main():
    parser = argparse.ArgumentParser(description="DeepSupport V5 3-Minuten CPU Quickstart Demo (ohne LFS)")
    parser.add_argument("--n_students", type=int, default=2500)
    parser.add_argument("--seed", type=int, default=202605)
    parser.add_argument("--out_dir", type=str, default="outputs/quickstart_demo_v5")
    parser.add_argument("--epochs_gru", type=int, default=8)
    args = parser.parse_args()

    run_demo(
        n_students=args.n_students,
        pop_seed=args.seed,
        out_dir=Path(args.out_dir),
        epochs_gru=args.epochs_gru,
    )


if __name__ == "__main__":
    main()
