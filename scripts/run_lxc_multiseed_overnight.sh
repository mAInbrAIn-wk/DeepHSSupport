#!/usr/bin/env bash
# ==============================================================================
# DeepSupport V5.0 — Autarker Overnight Multi-Seed Runner für ThinkCentre LXC
# ==============================================================================
# Nutzung nach `git pull` auf dem ThinkCentre-Server:
#   bash scripts/run_lxc_multiseed_overnight.sh
#
# Optionale Umgebungsvariablen:
#   PY_BIN=/home/mluser/.pyenv/versions/3.12.3/bin/python bash scripts/run_lxc_multiseed_overnight.sh
#   N_SEEDS=50 N_STUDENTS=20000 MAX_WORKERS=6 bash scripts/run_lxc_multiseed_overnight.sh
#   bash scripts/run_lxc_multiseed_overnight.sh --foreground
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

N_SEEDS="${N_SEEDS:-50}"
N_STUDENTS="${N_STUDENTS:-20000}"
BASE_SEED="${BASE_SEED:-10000}"
MAX_WORKERS="${MAX_WORKERS:-6}"

export PYTHONPATH="${REPO_ROOT}/src:${PYTHONPATH:-}"
export PYTHONUNBUFFERED=1
export TF_CPP_MIN_LOG_LEVEL=2
export TF_ENABLE_ONEDNN_OPTS=0

# Python-Interpreter intelligent wählen: prüft Kandidaten (inkl. pyenv 3.12.x) darauf,
# ob der wissenschaftliche Stack (statsmodels, lifelines, duckdb, sklearn) installiert ist.
if [[ -z "${PY_BIN:-}" ]]; then
    CANDIDATES=(
        "${REPO_ROOT}/.venv/bin/python"
        "${REPO_ROOT}/venv/bin/python"
        "$(command -v python 2>/dev/null || true)"
        "$(command -v python3 2>/dev/null || true)"
        "${HOME}/.pyenv/shims/python"
        "${HOME}/.pyenv/versions/3.12.3/bin/python"
    )
    for py_cand in "${HOME}"/.pyenv/versions/3.12*/bin/python "${REPO_ROOT}/../.venv/bin/python"; do
        if [[ -x "${py_cand}" ]]; then
            CANDIDATES+=("${py_cand}")
        fi
    done

    for cand in "${CANDIDATES[@]}"; do
        if [[ -n "${cand}" && -x "${cand}" ]]; then
            if "${cand}" -c "import numpy, pandas, scipy, sklearn, statsmodels, lifelines, duckdb, psutil" >/dev/null 2>&1; then
                PY_BIN="${cand}"
                break
            fi
        fi
    done
fi

if [[ -z "${PY_BIN:-}" ]]; then
    echo "[FEHLER] Kein Python-Interpreter mit vollständigem Statistik-Stack (statsmodels, lifelines, duckdb) gefunden." >&2
    echo "         Tipp: Setze PY_BIN=/pfad/zu/python bash scripts/run_lxc_multiseed_overnight.sh" >&2
    exit 1
fi

OUT_DIR="${REPO_ROOT}/outputs/multiseed_v5"
LOG_DIR="${OUT_DIR}/logs"
mkdir -p "${LOG_DIR}" "${OUT_DIR}/metrics"

NOHUP_OUT="${LOG_DIR}/nohup_console.out"
TEE_LOG="${LOG_DIR}/multiseed_lxc.log"
HEARTBEAT="${LOG_DIR}/multiseed_heartbeat.json"
PID_FILE="${LOG_DIR}/multiseed_lxc.pid"

echo "=============================================================================="
echo " DeepSupport V5.0 — ThinkCentre LXC Multi-Seed Launcher"
echo " Repo-Pfad   : ${REPO_ROOT}"
echo " Python      : ${PY_BIN} ($(${PY_BIN} --version 2>&1))"
echo " Parameter   : R=${N_SEEDS} Seeds | N=${N_STUDENTS} Studierende | Workers=${MAX_WORKERS}"
echo "=============================================================================="

# Schnell-Prüfung der Kernabhängigkeiten vor Hintergrundstart
"${PY_BIN}" -c "import numpy, pandas, scipy, sklearn, statsmodels, lifelines, duckdb, psutil; import deepsupport; print('[PREFLIGHT OK] Alle Pakete importierbar.')"

CMD=(
    "${PY_BIN}" -u -m deepsupport.runners.run_multiseed_causal_validation
    --n_seeds "${N_SEEDS}"
    --n_students "${N_STUDENTS}"
    --base_seed "${BASE_SEED}"
    --max_workers "${MAX_WORKERS}"
    --out_json "${OUT_DIR}/metrics/multiseed_ademp_summary.json"
)

if [[ "${1:-}" == "--foreground" ]]; then
    echo "[START] Starte im Vordergrund (Auto-Resume aktiv) ..."
    exec "${CMD[@]}"
else
    nohup "${CMD[@]}" > "${NOHUP_OUT}" 2>&1 &
    BG_PID=$!
    echo "${BG_PID}" > "${PID_FILE}"
    echo "[START] Hintergrund-Prozess gestartet mit PID: ${BG_PID} (gespeichert in ${PID_FILE})"
    echo ""
    echo "Live-Überwachung jederzeit mit:"
    echo "  tail -f ${TEE_LOG}"
    echo "  cat ${HEARTBEAT}"
    echo ""
    echo "Ergebnis-Artefakt nach Abschluss (für git add/commit oder scp):"
    echo "  ${OUT_DIR}/metrics/multiseed_ademp_summary.json"
    echo "  ${OUT_DIR}/run_manifest.json"
    echo "=============================================================================="
fi
