"""
Zerstörungsfreie lokale Über-Nacht-Monte-Carlo-Suite für DeepSupport V5.5 (DGP V5.1).
=====================================================================================
Arbeitet komplementär zu `scripts/run_lxc_v51_overnight.sh` auf `PythonLXC` und schreibt
ausschließlich in neue `*_v51`-Verzeichnisse (bestehende `*_v5`-Artefakte bleiben unberührt!):

  - Block A (~18 Min., startet im gitignored `data_v51_grid/`):
      Vollständiges `16 Szenarien x 10 Welten`-Sensitivitätsgitter (`8.000.000` Verläufe)
      inkl. `S01_baseline` Kausal- & Policy-Benchmark -> `outputs/S01_baseline_v51/`.
  - Block B (~65 Min., 4 parallele Worker):
      `Stage 3` Monte-Carlo-Falsifikation (`S00_placebo_null` & `S17_harmful_overload`)
      + 4-Regime-Policy-Stresstest (`P1..P4`) über `R = 20` Seeds (`N = 20.000`)
      -> `outputs/overnight_v51_extensions/stage3_falsification_and_policy_stress/`.
  - Block C (~4–5 Std.):
      `Stage 2` Monte-Carlo Multi-Budget-Policy (`5 %..30 %`), 1-Schritt-Estimand-Zerlegung,
      GBDT-vs.-DL-Direktvergleich & PyTorch-Kausalschätzer über `R = 20` Seeds (`N = 20.000`)
      -> `outputs/overnight_v51_extensions/stage2_multiseed_dl_and_policy/`.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

os.environ.setdefault("PYTHONUNBUFFERED", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.causal_ground_truth_benchmark import main as run_causal_benchmark
from deepsupport.evaluation.table_renderer import write_run_manifest
from deepsupport.runners.run_overnight_extensions_v5 import (
    _aggregate_stage2,
    _aggregate_stage3,
    _atomic_write_json,
)
from deepsupport.simulation.sensitivity_grid import run_full_sensitivity_grid


def main() -> None:
    t_all = time.time()
    grid_dir = REPO_ROOT / "data_v51_grid"
    tmp_mc = REPO_ROOT / "data_v51_overnight_tmp"
    s01_out = REPO_ROOT / "outputs" / "S01_baseline_v51"
    ext_out = REPO_ROOT / "outputs" / "overnight_v51_extensions"
    hb_path = grid_dir / "local_v51_mc_heartbeat.json"
    grid_dir.mkdir(parents=True, exist_ok=True)

    def _hb(phase: str, detail: str, status: str = "RUNNING") -> None:
        payload = {
            "status": status,
            "phase": phase,
            "detail": detail,
            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "elapsed_minutes": round((time.time() - t_all) / 60.0, 2),
        }
        _atomic_write_json(hb_path, payload)
        if ext_out.exists():
            _atomic_write_json(ext_out / "logs" / "local_v51_mc_heartbeat.json", payload)

    print("=" * 90)
    print("  DEEPSUPPORT V5.5 (DGP V5.1) — LOKALE MONTE-CARLO- & 16x10-GITTER-SUITE")
    print(f"  Startzeit : {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Python    : {sys.executable}")
    print("=" * 90)

    # -------------------------------------------------------------------------
    # BLOCK A: 16 Szenarien x 10 Welten (8.000.000 Verläufe) in data_v51_grid/
    # -------------------------------------------------------------------------
    _hb("BLOCK_A_GRID_16x10", "starting")
    print("\n>>> [BLOCK A] Starte 16x10 Sensitivitätsgitter auf DGP V5.1 (N = 50.000) ...")
    grid_summary = run_full_sensitivity_grid(
        n_studierende=50000,
        population_seed=99999,
        max_workers=4,
        out_dir=grid_dir,
    )

    # Aggregiere S01_baseline (A & B) und berechne Kausal- & Policy-Referenz
    for uk in ("A", "B"):
        u_p = grid_dir / "S01_baseline" / f"universe_{uk}"
        if not (u_p / "agg_abschluesse.csv").exists():
            aggregiere_daten(u_p, backend="duckdb")

    s01_metrics = s01_out / "metrics"
    s01_metrics.mkdir(parents=True, exist_ok=True)
    _atomic_write_json(s01_metrics / "full_sensitivity_grid_v51_results.json", grid_summary)  # type: ignore[arg-type]
    run_causal_benchmark(
        scenario_dir=grid_dir / "S01_baseline",
        out_json=s01_metrics / "causal_ground_truth_benchmark.json",
        population_seed=99999,
    )
    _hb("BLOCK_A_GRID_16x10", "completed")

    # -------------------------------------------------------------------------
    # BLOCK B: Stage 3 Monte-Carlo (R = 20, N = 20.000): Falsifikation & Policy-Stress
    # -------------------------------------------------------------------------
    ext_out.mkdir(parents=True, exist_ok=True)
    write_run_manifest(
        ext_out,
        run_id="local_overnight_v51_mc_stage3_and_stage2",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=30000,
        split_seed=42,
        n_students=20000,
        project_root=REPO_ROOT,
        extra={"n_seeds_stage3": 20, "n_seeds_stage2": 20},
    )

    worker_script = REPO_ROOT / "src" / "deepsupport" / "runners" / "run_overnight_extensions_v5.py"
    s3_out = ext_out / "stage3_falsification_and_policy_stress"
    s3_out.mkdir(parents=True, exist_ok=True)
    n_seeds_s3 = 20
    s3_records: List[Dict[str, Any]] = []
    pending_s3: List[int] = []

    for s_idx in range(n_seeds_s3):
        pop_seed = 30000 + s_idx
        rec_p = s3_out / "per_seed" / f"seed_{s_idx:02d}_{pop_seed}" / "seed_record.json"
        if rec_p.exists():
            s3_records.append(json.loads(rec_p.read_text(encoding="utf-8")))
        else:
            pending_s3.append(s_idx)

    print(f"\n>>> [BLOCK B] Stage 3 Monte-Carlo Falsifikation & Policy-Stress ({len(pending_s3)} offen von {n_seeds_s3}) ...")
    _hb("BLOCK_B_STAGE3_MC", f"pending={len(pending_s3)}")

    def _run_s3_one(idx: int):
        p_seed = 30000 + idx
        rec_file = s3_out / "per_seed" / f"seed_{idx:02d}_{p_seed}" / "seed_record.json"
        env_w = os.environ.copy()
        env_w["PYTHONPATH"] = str(SRC_DIR)
        t0_s = time.time()
        cmd = [
            sys.executable, "-u", str(worker_script),
            "--_worker_stage", "3",
            "--_seed_idx", str(idx),
            "--_pop_seed", str(p_seed),
            "--n_students", "20000",
            "--tmp_root", str(tmp_mc),
            "--out_root", str(s3_out),
        ]
        rc = subprocess.run(cmd, env=env_w, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).returncode
        return idx, rc, round(time.time() - t0_s, 1), rec_file

    if pending_s3:
        with ThreadPoolExecutor(max_workers=4) as pool:
            futs = {pool.submit(_run_s3_one, i): i for i in pending_s3}
            for fut in as_completed(futs):
                idx, rc, dur, rec_f = fut.result()
                if rc == 0 and rec_f.exists():
                    s3_records.append(json.loads(rec_f.read_text(encoding="utf-8")))
                    s3_records.sort(key=lambda r: r["seed_index"])
                    _atomic_write_json(s3_out / "stage3_falsification_stress_summary.json", _aggregate_stage3(s3_records))
                    _hb("BLOCK_B_STAGE3_MC", f"done={len(s3_records)}/{n_seeds_s3}")
                    print(f"  [OK] Stage 3 Seed {idx:02d} fertig in {dur:.1f}s ({len(s3_records)}/{n_seeds_s3}).")
                else:
                    print(f"  [WARN] Stage 3 Seed {idx:02d} fehlgeschlagen (rc={rc}).")

    if s3_records:
        _atomic_write_json(s3_out / "stage3_falsification_stress_summary.json", _aggregate_stage3(s3_records))

    # -------------------------------------------------------------------------
    # BLOCK C: Stage 2 Monte-Carlo (R = 20, N = 20.000): Multi-Budget-Policy & DL
    # -------------------------------------------------------------------------
    s2_out = ext_out / "stage2_multiseed_dl_and_policy"
    s2_out.mkdir(parents=True, exist_ok=True)
    n_seeds_s2 = 20
    s2_records: List[Dict[str, Any]] = []

    print(f"\n>>> [BLOCK C] Stage 2 Monte-Carlo Multi-Budget-Policy & DL (R = {n_seeds_s2}, N = 20.000) ...")
    for s_idx in range(n_seeds_s2):
        p_seed = 20000 + s_idx
        rec_f = s2_out / "per_seed" / f"seed_{s_idx:02d}_{p_seed}" / "seed_record.json"
        if rec_f.exists():
            s2_records.append(json.loads(rec_f.read_text(encoding="utf-8")))
            continue
        _hb("BLOCK_C_STAGE2_MC", f"running_seed={s_idx:02d} ({len(s2_records)}/{n_seeds_s2})")
        t0_s = time.time()
        env_w = os.environ.copy()
        env_w["PYTHONPATH"] = str(SRC_DIR)
        cmd = [
            sys.executable, "-u", str(worker_script),
            "--_worker_stage", "2",
            "--_seed_idx", str(s_idx),
            "--_pop_seed", str(p_seed),
            "--n_students", "20000",
            "--tmp_root", str(tmp_mc),
            "--out_root", str(s2_out),
        ]
        rc = subprocess.run(cmd, env=env_w).returncode
        dur = round(time.time() - t0_s, 1)
        if rc == 0 and rec_f.exists():
            s2_records.append(json.loads(rec_f.read_text(encoding="utf-8")))
            s2_records.sort(key=lambda r: r["seed_index"])
            _atomic_write_json(s2_out / "stage2_multiseed_summary.json", _aggregate_stage2(s2_records))
            print(f"  [OK] Stage 2 Seed {s_idx:02d} fertig in {dur:.1f}s ({len(s2_records)}/{n_seeds_s2}).")
        else:
            print(f"  [WARN] Stage 2 Seed {s_idx:02d} fehlgeschlagen (rc={rc}).")

    if tmp_mc.exists():
        shutil.rmtree(tmp_mc, ignore_errors=True)

    _hb("ALL_COMPLETED", f"stage3={len(s3_records)}, stage2={len(s2_records)}", "COMPLETED")
    print("\n" + "=" * 90)
    print(f"  LOKALE DGP-V5.1 MONTE-CARLO-SUITE ABGESCHLOSSEN ({(time.time() - t_all)/60.0:.1f} Min.)")
    print("=" * 90)


if __name__ == "__main__":
    main()
