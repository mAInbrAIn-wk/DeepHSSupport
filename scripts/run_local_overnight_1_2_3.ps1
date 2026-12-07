# ==============================================================================
# DeepSupport V5.0 — Zerstörungsfreie Lokale Über-Nacht-Kette (1 -> 2 -> 3)
# Schreibt ausschließlich nach outputs/overnight_v5_extensions/
# ==============================================================================
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot
$env:PYTHONPATH = "src"

Write-Host "Starte lokale Über-Nacht-Kette (Stage 1 -> Stage 2 -> Stage 3) ..." -ForegroundColor Cyan
Write-Host "Live-Log : outputs/overnight_v5_extensions/logs/overnight_chain.log"
Write-Host "Heartbeat: outputs/overnight_v5_extensions/logs/overnight_heartbeat.json"

& "C:\GitHub_public\.venv\Scripts\python.exe" -u "src\deepsupport\runners\run_overnight_extensions_v5.py" `
    --out_root "outputs/overnight_v5_extensions" `
    --tmp_root "data_v5_overnight_tmp" `
    --ablation_data_dir "data_v5_grid/S01_baseline/universe_A" `
    --n_seeds_stage2 20 `
    --n_seeds_stage3 20 `
    --n_students 20000
