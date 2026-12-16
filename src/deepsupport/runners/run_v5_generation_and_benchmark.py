"""
DGP V5.1 Full Multi-Universe Generator & Master Model Benchmark Runner
======================================================================
1. Generiert alle 8 kontrafaktischen Parallelwelten (Universum A bis H) plus
   Kontrollwelten (`I` und `B_t2`) unter dem aktiven DGP (Standard: V5.1,
   `N = 50.000`, `population_seed = 99999`) in ein isoliertes Szenario-Verzeichnis.
2. Führt die DuckDB-Voraggregation (`agg_abschluesse.csv`, `agg_pruefungen.csv`)
   für die generierten Universen aus.
3. Trainiert und evaluiert anschließend alle 6 Modellfamilien (>25 Modelle in
   Keras 3 & PyTorch 2.x inkl. Kausal-Suite und Policy-Targeting-Showcase) auf
   den erzeugten Daten in dem per `--output_dir` angegebenen Ausgabeverzeichnis.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import sys
import time

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.causal_ground_truth_benchmark import (
    main as run_causal_ground_truth_benchmark,
    write_markdown_report,
)
from deepsupport.runners.run_post_refactor_benchmark_s01 import run_benchmark
from deepsupport.simulation.sensitivity_grid import (
    CONTROL_UNIVERSES_V5,
    GRID_SCENARIOS,
    UNIVERSES,
    _init_worker_single_thread,
    _simulate_single_universe_worker,
    materialize_branched_landmark_from_exports,
    run_full_sensitivity_grid,
)


def generate_v5_baseline_universes(
    out_grid_dir: Path,
    scenario_id: str = "S01_baseline",
    n_studierende: int = 50000,
    population_seed: int = 99999,
    max_workers: int = 4,
    force_regen: bool = False,
    include_control_worlds: bool = True,
) -> Path:
    """
    Generiert die 8 Parallelwelten (A–H) + Kontrollwelten (I & B_t2) unter dem aktiven DGP (V5.1) in `out_grid_dir / scenario_id`.
    Überspringt bereits vollständig generierte Universen, sofern `force_regen=False`.
    """
    out_grid_dir = Path(out_grid_dir).resolve()
    scenario_dir = out_grid_dir / scenario_id
    scenario_dir.mkdir(parents=True, exist_ok=True)

    cfg_v5 = deepcopy(CONFIG)
    cfg_v5["n_studierende"] = n_studierende
    cfg_v5["log_every_n_studis"] = 10000

    t0 = time.time()
    summary_results = {}

    # 1. Welt A zuerst erzeugen (oder laden), um exakte Volumen-Kalibrierung für Welt I zu haben
    u_a_dir = scenario_dir / "universe_A"
    if force_regen or not ((u_a_dir / "abschluesse.csv").exists() and (u_a_dir / "pruefungen.csv").exists()):
        res_a = _simulate_single_universe_worker((scenario_id, "A", UNIVERSES["A"], cfg_v5, population_seed, True, str(out_grid_dir)))
        summary_results["A"] = res_a
        print(f"  [OK] Universe A ({res_a['label']}) fertig in {res_a['calc_duration_sec']:.1f}s | Dropout: {res_a['dropout_rate']*100:.2f}% | Grad: {res_a['grad_rate']*100:.2f}%")
    else:
        print(f"[SKIP-GEN] Universe A existiert bereits in {u_a_dir}")

    cal_rates = summary_results.get("A", {}).get("empirical_marginal_attempt_rates") or CONFIG["rct_rates"]

    all_uni_specs = {k: v for k, v in UNIVERSES.items() if k != "A"}
    if include_control_worlds:
        for ck, cv in CONTROL_UNIVERSES_V5.items():
            c_copy = deepcopy(cv)
            if c_copy.get("rct_volume_matched"):
                c_copy["calibrated_rct_rates"] = cal_rates
            all_uni_specs[ck] = c_copy

    tasks = []
    for u_key, u_cfg in all_uni_specs.items():
        u_dir = scenario_dir / f"universe_{u_key}"
        if not force_regen and (u_dir / "abschluesse.csv").exists() and (u_dir / "pruefungen.csv").exists():
            print(f"[SKIP-GEN] Universe {u_key} existiert bereits in {u_dir}")
            continue
        tasks.append(
            (
                scenario_id,
                u_key,
                u_cfg,
                cfg_v5,
                population_seed,
                True,
                str(out_grid_dir),
            )
        )

    if tasks:
        print("=" * 84)
        print(
            f"  [DGP V5.1 GENERATOR] Starte Generierung von {len(tasks)} Gegen-/Kontrollwelten (N={n_studierende:,}, Seed={population_seed})"
        )
        print(f"  Zielverzeichnis: {scenario_dir}")
        print("=" * 84)
        with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as executor:
            futures = {
                executor.submit(_simulate_single_universe_worker, t): t[1]
                for t in tasks
            }
            for future in as_completed(futures):
                u_key = futures[future]
                res = future.result()
                summary_results[u_key] = res
                print(
                    f"  [OK] Universe {u_key} ({res['label']}) fertig in {res['calc_duration_sec']:.1f}s "
                    f"| Dropout: {res['dropout_rate']*100:.2f}% | Grad: {res['grad_rate']*100:.2f}%"
                )

    if include_control_worlds:
        materialize_branched_landmark_from_exports(scenario_dir, t0=2)

    if summary_results:
        elapsed = time.time() - t0
        summary_path = scenario_dir / "v5_generation_summary.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "dgp_version": cfg_v5.get("dgp_version", "5.0"),
                    "n_studierende": n_studierende,
                    "population_seed": population_seed,
                    "elapsed_seconds": round(elapsed, 2),
                    "universes": summary_results,
                },
                f,
                indent=2,
                ensure_ascii=False,
            )
        print(f"[INFO] V5.0 Generierung abgeschlossen in {elapsed/60:.2f} Min. Summary: {summary_path}")

    # DuckDB Voraggregation für Universe A und Universe B sicherstellen
    for u_key in ["A", "B"]:
        u_dir = scenario_dir / f"universe_{u_key}"
        if force_regen or not (u_dir / "agg_abschluesse.csv").exists():
            print(f"[AGG] Erzeuge DuckDB-Voraggregation für Universe {u_key} ({u_dir}) ...")
            aggregiere_daten(u_dir, backend="duckdb")

    return scenario_dir


def run_causal_benchmark_across_grid(
    out_grid_dir: Path,
    summary_out_dir: Path,
    n_boot: int = 300,
) -> dict:
    """
    Führt auf `universe_A` jedes vorhandenen Szenarios S01..S16 den tabellarischen
    Kausalschätzer- und Policy-Targeting-Benchmark aus und vergleicht ihn gegen die
    jeweilige Szenario-Ground-Truth aus den Parallelwelten B–I + B_t2.
    """
    out_grid_dir = Path(out_grid_dir).resolve()
    summary_out_dir = Path(summary_out_dir).resolve()
    summary_out_dir.mkdir(parents=True, exist_ok=True)

    scenario_ids = ["S01_baseline"] + [s["id"] for s in GRID_SCENARIOS]
    sweep_summary = {}
    s01_existing_json = summary_out_dir / "metrics" / "causal_ground_truth_benchmark.json"

    for sc_id in scenario_ids:
        sc_dir = out_grid_dir / sc_id
        u_a = sc_dir / "universe_A"
        if not (u_a / "abschluesse.csv").exists():
            continue
        if not (u_a / "agg_abschluesse.csv").exists():
            aggregiere_daten(u_a, backend="duckdb")
        out_j = summary_out_dir / "grid_causal_benchmarks" / f"{sc_id}_causal_benchmark.json"
        out_j.parent.mkdir(parents=True, exist_ok=True)

        if sc_id == "S01_baseline" and s01_existing_json.exists():
            print(f"\n[GRID-CAUSAL] Übernehme bereits berechneten S01_baseline-Benchmark ({s01_existing_json}) ...")
            shutil.copy2(s01_existing_json, out_j)
            with open(s01_existing_json, "r", encoding="utf-8") as f:
                res = json.load(f)
            md_s01 = summary_out_dir / "causal_ground_truth_benchmark.md"
            if not md_s01.exists():
                write_markdown_report(
                    md_s01,
                    s01_existing_json,
                    res["simulator_ground_truth"],
                    res["estimators_standard"],
                    res["estimators_oracle"],
                    res["policy_targeting_showcase"],
                    project_root=PROJECT_ROOT,
                )
        elif out_j.exists():
            print(f"\n[GRID-CAUSAL] Lade bereits berechnetes Szenario {sc_id} ({out_j}) ...")
            with open(out_j, "r", encoding="utf-8") as f:
                res = json.load(f)
        else:
            print(f"\n[GRID-CAUSAL] Evaluiere Kausalschätzer auf {sc_id}/universe_A gegen Parallelwelten B–I + B_t2 ...")
            res = run_causal_ground_truth_benchmark(
                scenario_dir=sc_dir,
                out_json=out_j,
                n_boot=n_boot,
                run_branched_t2=(sc_dir / "branched_landmark_t2.csv").exists(),
            )

        est_std = res.get("estimators_standard", {})
        est_ora = res.get("estimators_oracle", {})
        pol_t2 = (
            res.get("policy_targeting_showcase", {})
            .get("t2_branched_landmark", {})
            .get("policies_by_budget", {})
            .get("budget_10pct", {})
        )
        sweep_summary[sc_id] = {
            "simulator_ground_truth": res.get("simulator_ground_truth"),
            "estimators_standard_summary": {
                "naive_unadjusted": est_std.get("naive_unadjusted"),
                "extended_cox_tvc": est_std.get("extended_cox_tvc"),
                "msm_iptw_cloglog_hr": est_std.get("msm_iptw_cloglog_hr"),
                "dml_multivariate_robinson_rr_step_binary": est_std.get("dml_multivariate_robinson_rr_step_binary"),
                "gcomp_step_standardized_rr": est_std.get("gcomp_step_standardized_rr"),
            },
            "estimators_oracle_summary": {
                "extended_cox_tvc": est_ora.get("extended_cox_tvc"),
                "msm_iptw_cloglog_hr": est_ora.get("msm_iptw_cloglog_hr"),
                "dml_multivariate_robinson_rr_step_binary": est_ora.get("dml_multivariate_robinson_rr_step_binary"),
                "gcomp_step_standardized_rr": est_ora.get("gcomp_step_standardized_rr"),
            },
            "policy_t2_10pct_arr_pp": {
                k: v.get("cohort_arr_pp") for k, v in pol_t2.items() if isinstance(v, dict)
            },
        }
    master_p = summary_out_dir / "metrics" / "v5_grid_causal_sweep_summary.json"
    master_p.parent.mkdir(parents=True, exist_ok=True)
    with open(master_p, "w", encoding="utf-8") as f:
        json.dump(sweep_summary, f, indent=2, ensure_ascii=False)
    print(f"[OK] Grid-Kausal-Sweep gespeichert unter: {master_p}")
    return sweep_summary


def main():
    parser = argparse.ArgumentParser(
        description="DGP V5.1 Multi-Universe Generator & Full Model Benchmark Runner"
    )
    parser.add_argument(
        "--data_grid_dir",
        type=str,
        default="data_v51_grid",
        help="Basisverzeichnis für die DGP-V5.1-Rohdaten (Standard: data_v51_grid)",
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="outputs/S01_baseline_v51",
        help="Ausgabeverzeichnis für alle DGP-V5.1-Modellmetriken & Plots",
    )
    parser.add_argument("--n_studierende", type=int, default=50000)
    parser.add_argument("--population_seed", type=int, default=99999)
    parser.add_argument("--max_workers", type=int, default=4)
    parser.add_argument("--skip_gen", action="store_true")
    parser.add_argument("--force_regen", action="store_true")
    parser.add_argument("--skip_models", action="store_true")
    parser.add_argument("--run_full_grid", action="store_true", help="Erzeugt alle 16 Szenarien x 10 Welten in data_v5_grid")
    parser.add_argument("--run_causal_grid_sweep", action="store_true")
    parser.add_argument(
        "--phase",
        type=str,
        default="all",
        choices=[
            "all",
            "family1_landmark",
            "family2_panel",
            "family3_sequence",
            "family4_autoregressive",
            "family6_causal",
        ],
    )
    args = parser.parse_args()

    out_grid_dir = PROJECT_ROOT / args.data_grid_dir
    scenario_dir = out_grid_dir / "S01_baseline"

    if not args.skip_gen:
        generate_v5_baseline_universes(
            out_grid_dir=out_grid_dir,
            scenario_id="S01_baseline",
            n_studierende=args.n_studierende,
            population_seed=args.population_seed,
            max_workers=args.max_workers,
            force_regen=args.force_regen,
        )

    if not args.skip_models:
        run_benchmark(
            data_dir=scenario_dir / "universe_A",
            output_dir=PROJECT_ROOT / args.output_dir,
            phase=args.phase,
            temporal="prev",
            seed=42,
        )

    if args.run_full_grid:
        run_full_sensitivity_grid(
            n_studierende=args.n_studierende,
            population_seed=args.population_seed,
            max_workers=args.max_workers,
            out_dir=out_grid_dir,
            include_s01=True,
            include_control_worlds=True,
        )
        grid_json = out_grid_dir / "metrics" / "full_sensitivity_grid_results.json"
        if grid_json.exists():
            dst_grid_json = PROJECT_ROOT / args.output_dir / "metrics" / "full_sensitivity_grid_v5_results.json"
            dst_grid_json.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(grid_json, dst_grid_json)
            print(f"[OK] Sensitivitäts-Grid-Metriken gespiegelt nach: {dst_grid_json}")

    if args.run_causal_grid_sweep:
        run_causal_benchmark_across_grid(
            out_grid_dir=out_grid_dir,
            summary_out_dir=PROJECT_ROOT / args.output_dir,
        )


if __name__ == "__main__":
    main()
