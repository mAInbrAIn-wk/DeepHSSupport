#!/usr/bin/env bash
# ==============================================================================
# DeepSupport v5.10.0 (AP 16.9) — PythonLXC Overnight Runner (2D Decision Map)
# ==============================================================================
# Start auf dem PythonLXC (nach sauberem git pull, ohne uncommittete Code-Diffs):
#   nohup bash scripts/run_lxc_v510_overnight.sh > outputs/lxc_v510_overnight.log 2>&1 &
# ==============================================================================
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

export PYTHONPATH="${REPO_ROOT}/src"
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export TORCH_COMPILE_DISABLE=1
export TRITON_DISABLE=1

PY_BIN="${PY_BIN:-$(command -v python3)}"

echo "=============================================================================="
echo "  DEEPSUPPORT v5.10.0 (AP 16.9) — PYTHONLXC 2D-ENTSCHEIDUNGSKARTE"
echo "  Python     : ${PY_BIN}"
echo "  Commit     : $(git rev-parse --short HEAD)"
echo "  Startzeit  : $(date '+%Y-%m-%d %H:%M:%S')"
echo "=============================================================================="

echo ">>> [0/2] Prüfe AP-16-, AP-15-, AP-14- & Golden-Vertragstests ..."
"${PY_BIN}" -m pytest \
    tests/test_ap16_review9_contracts.py \
    tests/test_ap15_review8_contracts.py \
    tests/test_ap14_review7_contracts.py \
    tests/test_golden_reproducibility.py \
    -v

echo ">>> [1/2] Starte 16-Zellen-Entscheidungskarte (4 Rauschstufen x 4 Kanal-Mix-Stufen, R=10 Seeds, N=20.000) ..."
"${PY_BIN}" scripts/run_v510_lxc_decision_map.py \
    --n_seeds 10 \
    --n_students 20000 \
    --max_workers 5 \
    --require_clean_code \
    "$@"

echo ">>> [2/2] Aktualisiere Berichte und prüfe Provenienz + Prosa (--strict) ..."
"${PY_BIN}" src/deepsupport/evaluation/render_v5_reports.py
"${PY_BIN}" -m deepsupport.evaluation.provenance_auditor \
    README.md \
    LIMITATIONEN_FUTURE_WORK.md \
    docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md \
    docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md \
    docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md \
    docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md \
    docs/EXECUTIVE_SUMMARY_EN.md \
    --strict
"${PY_BIN}" -m deepsupport.evaluation.prose_auditor \
    README.md \
    LIMITATIONEN_FUTURE_WORK.md \
    docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md \
    docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md \
    docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md \
    docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md \
    docs/EXECUTIVE_SUMMARY_EN.md \
    --strict

echo "=============================================================================="
echo "  [OK] DEEPSUPPORT v5.10.0 PYTHONLXC OVERNIGHT SUITE ABGESCHLOSSEN"
echo "  Endzeit    : $(date '+%Y-%m-%d %H:%M:%S')"
echo "=============================================================================="
