#!/usr/bin/env bash
# ==============================================================================
# DeepSupport V5.5 (DGP V5.1) — Zerstörungsfreie Über-Nacht-Suite für PythonLXC
# ==============================================================================
# Zielumgebung: PythonLXC (8 vCPUs, 16 GB RAM + 4 GB Swap, konstante Serverlast)
# Schreibt AUSSCHLIESSLICH in neue *_v51-Verzeichnisse (bestehende *_v5-Artefakte
# bleiben 100 % unangetastet!).
#
# Startbefehl auf PythonLXC (im Projekt-Root):
#   nohup bash scripts/run_lxc_v51_overnight.sh > outputs/lxc_v51_overnight.log 2>&1 &
#   tail -f outputs/lxc_v51_overnight.log
# ==============================================================================

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

if [[ -x "$REPO_ROOT/.venv/bin/python" ]]; then
  PY_BIN="$REPO_ROOT/.venv/bin/python"
elif [[ -x "$HOME/.venv/bin/python" ]]; then
  PY_BIN="$HOME/.venv/bin/python"
else
  PY_BIN="$(command -v python3)"
fi

export PYTHONPATH="$REPO_ROOT/src"
export PYTHONUNBUFFERED="1"
export TF_CPP_MIN_LOG_LEVEL="2"
export TF_ENABLE_ONEDNN_OPTS="0"
# Verhindert auf GPU-losen LXC-Containern das Laden von libtriton.so (LLVM-Symbolkonflikt mit libtensorflow_framework.so)
export CUDA_VISIBLE_DEVICES=""
export DEEPSUPPORT_DISABLE_TRITON="1"

N_CORES="$(nproc 2>/dev/null || echo 8)"
PINNED_THREADS=$(( N_CORES > 1 ? N_CORES - 1 : 1 ))
WORKERS=$(( N_CORES > 5 ? 5 : (N_CORES > 1 ? N_CORES - 1 : 1) ))

mkdir -p outputs/ablation_twin_v51 outputs/multiseed_v51 outputs/iv_encouragement_v51 outputs/contrast_scenarios_v51
STATUS_JSON="outputs/ablation_twin_v51/lxc_v51_suite_status.json"

write_status() {
  local phase="$1"
  local state="$2"
  "$PY_BIN" -c "import json, time; json.dump({'phase': '$phase', 'status': '$state', 'updated_at': time.strftime('%Y-%m-%d %H:%M:%S'), 'pinned_threads': $PINNED_THREADS, 'workers': $WORKERS}, open('$STATUS_JSON', 'w'), indent=2)"
}

echo "=============================================================================="
echo "  DEEPSUPPORT V5.5 (DGP V5.1) — PYTHONLXC OVERNIGHT BENCHMARK SUITE"
echo "  Python-Interpreter : $PY_BIN"
echo "  Logische vCPUs     : $N_CORES | Fixierte DL-Threads: $PINNED_THREADS | MP-Worker: $WORKERS"
echo "  Startzeit          : $(date '+%Y-%m-%d %H:%M:%S')"
echo "=============================================================================="

# ------------------------------------------------------------------------------
# PHASE 0: Schneller Vorab-Vertragstest (pytest, Prozess-getrennt nach PyTorch vs. TF)
# ------------------------------------------------------------------------------
write_status "0_pytest_contracts" "RUNNING"
echo ""
echo ">>> [PHASE 0/4] Prüfe Unit- & Leckage-Verträge (pytest, Prozess-isoliert ohne TF/Triton-Kollision) ..."
"$PY_BIN" -c "
import importlib.abc, sys, pytest
sys.modules['triton'] = None
BLOCKED = {'tensorflow', 'keras'}
class BlockTFFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname.split('.')[0] in BLOCKED:
            raise ModuleNotFoundError(fullname)
        return None
sys.meta_path.insert(0, BlockTFFinder())
sys.exit(pytest.main(['tests', '-q']))
"
"$PY_BIN" -c "
import importlib.abc, sys, pytest
sys.modules['triton'] = None
BLOCKED = {'torch'}
class BlockTorchFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname.split('.')[0] in BLOCKED:
            raise ModuleNotFoundError(fullname)
        return None
sys.meta_path.insert(0, BlockTorchFinder())
sys.exit(pytest.main(['tests/test_data_splits_and_scaling.py', 'tests/test_survival_losses.py', '-q']))
"

# ------------------------------------------------------------------------------
# PHASE 1: DGP V5.1 Referenz-Kohorte S01_baseline (N = 50.000, 10 Welten)
# ------------------------------------------------------------------------------
write_status "1_generate_s01_v51" "RUNNING"
echo ""
echo ">>> [PHASE 1/4] Simuliere DGP V5.1 S01_baseline (N = 50.000, 10 Welten A..H, I, B_t2) ..."
"$PY_BIN" -c "
from pathlib import Path
from deepsupport.simulation.sensitivity_grid import simulate_scenario_universes
from deepsupport.evaluation.causal_ground_truth_benchmark import main as run_causal_benchmark

grid_dir = Path('data_v51_grid')
simulate_scenario_universes(
    scenario_id='S01_baseline',
    out_base=grid_dir,
    universe_keys=('A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'B_t2'),
    n_students=50000,
    population_seed=99999,
    aggregate=True,
    save_csv=True,
    max_workers=$WORKERS,
)
run_causal_benchmark(
    scenario_dir=grid_dir / 'S01_baseline',
    out_json=Path('outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json'),
    population_seed=99999,
)
"

# ------------------------------------------------------------------------------
# PHASE 2: Strenger Keras-3 vs. PyTorch-2.x Zwillings- & Ablations-Benchmark
#          (Konstante LXC-Ressourcen, fixierte Threads, 5 Seeds R12 vs R13 + R0..R13)
# ------------------------------------------------------------------------------
write_status "2_strict_twin_and_ablation_v51" "RUNNING"
echo ""
echo ">>> [PHASE 2/4] Starte Keras-vs-PyTorch Strict-Twin (5 Seeds R12 vs R13) & R0..R13 Ablation ..."
export OMP_NUM_THREADS="$PINNED_THREADS"
"$PY_BIN" -u -m deepsupport.runners.run_architecture_ablation \
  --data_dir data_v51_grid/S01_baseline/universe_A \
  --output_dir outputs/ablation_twin_v51 \
  --epochs 8 \
  --batch_size 256 \
  --n_threads "$PINNED_THREADS" \
  --twin_multiseed 5 \
  --isolate_subprocesses

# ------------------------------------------------------------------------------
# PHASE 3: Encouragement-IV (inkl. Stresstests) & R = 50 Multi-Seed ADEMP (DGP V5.1)
# ------------------------------------------------------------------------------
write_status "3_iv_and_multiseed_ademp_v51" "RUNNING"
echo ""
echo ">>> [PHASE 3/4] Starte Encouragement-IV (N=50k + R=20 + Stresstests) & R=50 Multi-Seed ADEMP ..."
"$PY_BIN" -u -m deepsupport.causal.iv_encouragement \
  --n_students_ref 50000 \
  --n_seeds_mc 20 \
  --n_students_mc 20000 \
  --out_dir outputs/iv_encouragement_v51

"$PY_BIN" -u -m deepsupport.runners.run_multiseed_causal_validation \
  --n_seeds 50 \
  --n_students 20000 \
  --max_workers "$WORKERS" \
  --work_dir data_v51_multiseed \
  --out_json outputs/multiseed_v51/metrics/multiseed_ademp_summary.json

# ------------------------------------------------------------------------------
# PHASE 4: 5 Kontrastszenarien (45/45 Schritte) auf DGP V5.1
# ------------------------------------------------------------------------------
write_status "4_contrast_scenarios_v51" "RUNNING"
echo ""
echo ">>> [PHASE 4/4] Starte 5 Kontrastszenarien (S07, S08, S11, S02, S03) auf DGP V5.1 ..."
"$PY_BIN" -u -m deepsupport.runners.run_contrast_scenarios_v5 \
  --out_dir outputs/contrast_scenarios_v51 \
  --work_dir data_v51_lxc_contrast

write_status "ALL_COMPLETED" "COMPLETED"
echo ""
echo "=============================================================================="
echo "  PYTHONLXC DGP V5.1 OVERNIGHT SUITE ERFOLGREICH ABGESCHLOSSEN ($(date '+%Y-%m-%d %H:%M:%S'))"
echo "  Ergebnisse bereit zum Commit & Push in:"
echo "    - outputs/S01_baseline_v51/"
echo "    - outputs/ablation_twin_v51/ (inkl. strict_twin_multiseed_summary.json)"
echo "    - outputs/iv_encouragement_v51/"
echo "    - outputs/multiseed_v51/"
echo "    - outputs/contrast_scenarios_v51/"
echo "=============================================================================="
