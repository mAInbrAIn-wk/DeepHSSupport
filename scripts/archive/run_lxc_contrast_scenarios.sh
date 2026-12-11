#!/usr/bin/env bash
# ==============================================================================
# DeepSupport V5.0 — Autarker LXC Runner für die 5 Kontrastszenarien
# (S07_noise_half, S08_noise_double, S11_rct_calibrated, S02_supp_half, S03_supp_double)
# ==============================================================================
# Nutzung auf dem ThinkCentre-Server nach `git pull`:
#   bash scripts/run_lxc_contrast_scenarios.sh
#
# Optionale Einschränkung (z.B. nur S07, S08, S11):
#   SCENARIOS="S07_noise_half S08_noise_double S11_rct_calibrated" bash scripts/run_lxc_contrast_scenarios.sh
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

SCENARIOS_STR="${SCENARIOS:-S07_noise_half S08_noise_double S11_rct_calibrated S02_supp_half S03_supp_double}"
read -r -a SCENARIO_ARR <<< "${SCENARIOS_STR}"
N_STUDENTS="${N_STUDENTS:-50000}"
POP_SEED="${POP_SEED:-99999}"

export PYTHONPATH="${REPO_ROOT}/src:${PYTHONPATH:-}"
export PYTHONUNBUFFERED=1
export TF_CPP_MIN_LOG_LEVEL=2
export TF_ENABLE_ONEDNN_OPTS=0

# Python-Interpreter mit ML-Stack (pyenv 3.12.x bevorzugt) automatisch wählen
if [[ -z "${PY_BIN:-}" ]]; then
    CANDIDATES=(
        "${HOME}/.pyenv/versions/3.12.3/bin/python"
        "${REPO_ROOT}/.venv/bin/python"
        "${REPO_ROOT}/venv/bin/python"
        "$(command -v python 2>/dev/null || true)"
        "$(command -v python3 2>/dev/null || true)"
        "${HOME}/.pyenv/shims/python"
    )
    for py_cand in "${HOME}"/.pyenv/versions/3.12*/bin/python; do
        if [[ -x "${py_cand}" ]]; then
            CANDIDATES+=("${py_cand}")
        fi
    done

    for cand in "${CANDIDATES[@]}"; do
        if [[ -n "${cand}" && -x "${cand}" ]]; then
            if "${cand}" -c "import numpy, pandas, scipy, sklearn, statsmodels, lifelines, duckdb, psutil, torch, matplotlib" >/dev/null 2>&1; then
                PY_BIN="${cand}"
                break
            fi
        fi
    done
fi

if [[ -z "${PY_BIN:-}" ]]; then
    echo "[FEHLER] Kein Python-Interpreter mit vollständigem Stack (torch, sklearn, statsmodels, duckdb) gefunden." >&2
    echo "         Tipp: Setze PY_BIN=/home/mluser/.pyenv/versions/3.12.3/bin/python bash scripts/run_lxc_contrast_scenarios.sh" >&2
    exit 1
fi

# Optional xgboost nachinstallieren falls noch nicht in pyenv vorhanden
if ! "${PY_BIN}" -c "import xgboost" >/dev/null 2>&1; then
    echo "[HINWEIS] Paket 'xgboost' fehlt noch in ${PY_BIN} — versuche schnelle Wheel-Installation ..."
    "${PY_BIN}" -m pip install --quiet xgboost || echo "[WARN] xgboost konnte nicht installiert werden; Runner nutzt automatisch HistGradientBoosting."
fi

OUT_DIR="${REPO_ROOT}/outputs/contrast_scenarios_v5"
LOG_DIR="${OUT_DIR}/logs"
mkdir -p "${LOG_DIR}" "${OUT_DIR}/metrics"

NOHUP_OUT="${LOG_DIR}/nohup_console.out"
TEE_LOG="${LOG_DIR}/contrast_lxc.log"
HEARTBEAT="${LOG_DIR}/contrast_heartbeat.json"
PID_FILE="${LOG_DIR}/contrast_lxc.pid"

echo "=============================================================================="
echo " DeepSupport V5.0 — ThinkCentre LXC Contrast-Scenarios Launcher"
echo " Repo-Pfad   : ${REPO_ROOT}"
echo " Python      : ${PY_BIN} ($(${PY_BIN} --version 2>&1))"
echo " Szenarien   : ${SCENARIO_ARR[*]}"
echo " Population  : N=${N_STUDENTS} | Seed=${POP_SEED}"
echo "=============================================================================="

"${PY_BIN}" -c "
import numpy, pandas, scipy, sklearn, statsmodels, lifelines, duckdb, psutil, torch, matplotlib, deepsupport
has_xgb = False
has_tf = False
try:
    import xgboost; has_xgb = True
except Exception:
    pass
try:
    import tensorflow; has_tf = True
except Exception:
    pass
print(f'[PREFLIGHT OK] PyTorch={torch.__version__} | XGBoost={has_xgb} | TensorFlow={has_tf} | deepsupport OK')
"

CMD=(
    "${PY_BIN}" -u -m deepsupport.runners.run_contrast_scenarios_v5
    --scenarios "${SCENARIO_ARR[@]}"
    --n_students "${N_STUDENTS}"
    --population_seed "${POP_SEED}"
    --out_dir "${OUT_DIR}"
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
    echo "  cat ${HEARTBEAT}   # erst fertig, wenn dort '\"status\": \"COMPLETED\"' steht!"
    echo ""
    echo "Nach Abschluss (sobald '\"status\": \"COMPLETED\"' im Heartbeat steht) pushen mit:"
    echo "  git add outputs/contrast_scenarios_v5 && git commit -m 'Add V5.0 contrast scenarios results' && git push"
    echo "=============================================================================="
fi
