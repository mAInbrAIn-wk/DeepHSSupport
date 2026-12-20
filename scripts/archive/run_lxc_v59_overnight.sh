#!/usr/bin/env bash
# ==============================================================================
# DeepSupport V5.9 (AP 15.1 & AP 15.6) — PythonLXC Overnight Runner
# ==============================================================================
# Start auf dem PythonLXC (nach sauberem git pull, ohne uncommittete Code-Diffs):
#   nohup bash scripts/run_lxc_v59_overnight.sh > outputs/lxc_v59_overnight.log 2>&1 &
#
# Ablauf (beide Phasen mit --require_clean_code, zerstörungsfrei):
#   [0/2] AP-15- & AP-14-Vertragstests (inkl. Config-Key-Contract & SyntaxWarning-Gate)
#   [1/2] Korrigierter Nachlauf der 3 Stresstest-Regime R1 (Noise x2), R2 (Noise x0.5),
#         R4 (RCT-Uptake) à R = 20 Seeds mit --merge_existing (behält R0/R3/R5/R6 bei!)
#   [2/2] Fairer Multi-Seed-Benchmark (R = 20, Seeds 20000..20019): 36-Config Val-getuntes
#         Exam-Panel XGBoost gepaart gegen AP-13 kalibriertes PyTorch Exam-GRU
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
echo "  DEEPSUPPORT V5.9 (AP 15) — PYTHONLXC OVERNIGHT SUITE"
echo "  Python     : ${PY_BIN}"
echo "  Commit     : $(git rev-parse --short HEAD)"
echo "  Startzeit  : $(date '+%Y-%m-%d %H:%M:%S')"
echo "=============================================================================="

echo ">>> [0/2] Prüfe AP-15- & AP-14-Vertragstests ..."
"${PY_BIN}" -m pytest tests/test_ap15_review8_contracts.py tests/test_ap14_review7_contracts.py tests/test_golden_reproducibility.py -v

echo ">>> [1/2] Nachlauf der 3 korrigierten Stresstest-Regime (R1, R2, R4 x R=20) mit --merge_existing ..."
"${PY_BIN}" scripts/run_v58_lxc_rule_stresstest_and_clean_verify.py \
    --skip_phase1 \
    --regimes R1_noise_double_s08,R2_noise_half_s07,R4_rct_uptake_s11 \
    --merge_existing \
    --require_clean_code \
    --n_seeds_rule 20 \
    --max_workers 5

echo ">>> [2/2] Fairer Multi-Seed-Benchmark (R=20): 36-Config Val-getuntes Exam-Panel XGBoost vs. Exam-GRU ..."
"${PY_BIN}" scripts/run_v59_fair_xgb_vs_gru_benchmark.py \
    --mode multiseed_r20 \
    --n_seeds 20 \
    --n_students 20000 \
    --base_seed 20000 \
    --n_jobs "${OMP_NUM_THREADS}" \
    --require_clean_code

echo "=============================================================================="
echo "  [OK] DEEPSUPPORT V5.9 PYTHONLXC OVERNIGHT SUITE ABGESCHLOSSEN"
echo "  Endzeit    : $(date '+%Y-%m-%d %H:%M:%S')"
echo "=============================================================================="
