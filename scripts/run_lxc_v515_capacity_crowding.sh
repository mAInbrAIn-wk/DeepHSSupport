#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# DeepSupport v5.15.0 (DGP V5.1) — PythonLXC Runner für AP 21.9
# Kapazitätsabhängige Förderwirkung / Überfüllungs-Stresstest (R = 20, N = 20.000)
# ==============================================================================
# Start auf dem LXC (nach `git pull`):
#   nohup bash scripts/run_lxc_v515_capacity_crowding.sh > outputs/lxc_v515_crowding.log 2>&1 &
# Fortschritt prüfen:
#   cat outputs/capacity_crowding_v51/logs/crowding_heartbeat.json

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"
export PYTHONPATH="$REPO_DIR/src"
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1

PYTHON_BIN="${PYTHON_BIN:-python3}"
WORKERS="${WORKERS:-5}"

echo "=========================================================================="
echo "  DEEPSUPPORT v5.15.0 (AP 21.9) — CAPACITY CROWDING BENCHMARK (PythonLXC)"
echo "  Python  : $($PYTHON_BIN --version)"
echo "  Workers : $WORKERS | Commit: $(git rev-parse --short HEAD)"
echo "  Start   : $(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================================================="

echo ">>> [1/2] Schneller Golden- & AP-21-Vertragstest ..."
"$PYTHON_BIN" -m pytest tests/test_golden_reproducibility.py tests/test_ap21_review13_contracts.py -q

echo ">>> [2/2] Starte AP 21.9 Kapazitäts-Überfüllungs-Stresstest (R=20, N=20.000) ..."
"$PYTHON_BIN" -u scripts/bench_capacity_crowding_lxc.py \
  --n_seeds 20 \
  --n_students 20000 \
  --max_workers "$WORKERS" \
  --require_clean_code

echo "=========================================================================="
echo "  [OK] AP 21.9 FERTIG: $(date '+%Y-%m-%d %H:%M:%S')"
echo "  Ergebnis: outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json"
echo "=========================================================================="
