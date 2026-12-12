#!/usr/bin/env bash
# ==============================================================================
# DeepSupport V5.8 (AP 14.10 & AP 14.12) — PythonLXC Overnight Runner
# ==============================================================================
# Start auf dem PythonLXC (nach sauberem git pull, ohne uncommittete Code-Diffs):
#   nohup bash scripts/run_lxc_v58_overnight.sh > outputs/lxc_v58_overnight.log 2>&1 &
# ==============================================================================
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

export PYTHONPATH="${REPO_ROOT}/src"
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-6}"
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export TORCH_COMPILE_DISABLE=1
export TRITON_DISABLE=1

PY_BIN="${PY_BIN:-$(command -v python3)}"

echo "=============================================================================="
echo "  DEEPSUPPORT V5.8 (AP 14.10 & AP 14.12) — PYTHONLXC OVERNIGHT SUITE"
echo "  Python     : ${PY_BIN}"
echo "  Commit     : $(git rev-parse --short HEAD)"
echo "  Startzeit  : $(date '+%Y-%m-%d %H:%M:%S')"
echo "=============================================================================="

echo ">>> [0/2] Prüfe AP-14- & Golden-Vertragstests ..."
"${PY_BIN}" -m pytest tests/test_ap14_review7_contracts.py tests/test_golden_reproducibility.py tests/test_iv_encouragement.py -v

echo ">>> [1/2 & 2/2] Starte Clean-Code-Verifikation (S01 N=50k + IV R=100) & 2-Variablen-Regel-Stresstest (7 Regime x R=20) ..."
"${PY_BIN}" scripts/run_v58_lxc_rule_stresstest_and_clean_verify.py \
    --require_clean_code \
    --n_seeds_rule 20 \
    --max_workers 5 \
    "$@"

echo "=============================================================================="
echo "  [OK] DEEPSUPPORT V5.8 PYTHONLXC OVERNIGHT SUITE ABGESCHLOSSEN"
echo "  Endzeit    : $(date '+%Y-%m-%d %H:%M:%S')"
echo "=============================================================================="
