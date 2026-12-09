# ==============================================================================
# DeepSupport V5.5 (DGP V5.1) — Zerstörungsfreie lokale Windows-Über-Nacht-Kette
# ==============================================================================
# Nutzt verpflichtend C:\GitHub_public\.venv\Scripts\python.exe (AGENTS.md)
# und schreibt ausschließlich in neue *_v51-Ordner, ohne *_v5 zu überschreiben.
# ==============================================================================

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

$PyExe = "C:\GitHub_public\.venv\Scripts\python.exe"
$env:PYTHONPATH = "src"
$env:PYTHONUNBUFFERED = "1"
$env:TF_CPP_MIN_LOG_LEVEL = "2"
$env:TF_ENABLE_ONEDNN_OPTS = "0"

Write-Host "=============================================================================="
Write-Host "  DEEPSUPPORT V5.5 (DGP V5.1) — LOKALE WINDOWS OVERNIGHT SUITE"
Write-Host "  Startzeit: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Host "=============================================================================="

# 1. DGP V5.1 S01_baseline (N = 50.000, 10 Welten) + Kausal-/Policy-Benchmark
& $PyExe -c "from pathlib import Path; from deepsupport.simulation.sensitivity_grid import simulate_scenario_universes; from deepsupport.evaluation.causal_ground_truth_benchmark import main as run_cb; g=Path('data_v51_grid'); simulate_scenario_universes('S01_baseline', out_base=g, universe_keys=('A','B','C','D','E','F','G','H','I','B_t2'), n_students=50000, population_seed=99999, aggregate=True, save_csv=True, max_workers=4); run_cb(scenario_dir=g/'S01_baseline', out_json=Path('outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json'), population_seed=99999)"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 2. Stage 1..3 Overnight Extensions (Ablation + R=20 Multi-Seed DL/Policy + R=20 Falsifikation/Stresstest)
& $PyExe -u -m deepsupport.runners.run_overnight_extensions_v5 `
  --out_root outputs/overnight_v51_extensions `
  --tmp_root data_v51_overnight_tmp `
  --ablation_data_dir data_v51_grid/S01_baseline/universe_A `
  --n_seeds_stage2 20 `
  --n_seeds_stage3 20 `
  --n_students 20000 `
  --stage3_workers 4
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "=============================================================================="
Write-Host "  LOKALE WINDOWS OVERNIGHT SUITE ERFOLGREICH BEENDET ($(Get-Date -Format 'yyyy-MM-dd HH:mm:ss'))"
Write-Host "=============================================================================="
