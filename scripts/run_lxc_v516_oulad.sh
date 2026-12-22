#!/usr/bin/env bash
set -euo pipefail

# AP 22.7 — OULAD Real Longitudinal Sequence Anchor (PythonLXC Runner)
# Lädt bei Bedarf das offizielle OULAD-Archiv (CC BY 4.0) nach data/oulad/
# und führt den leckagefreien 5-Fold StratifiedGroupKFold-Vergleich (Tabellen vs. Weekly-GRU) aus.

mkdir -p data/oulad
if [ ! -f data/oulad/studentInfo.csv ]; then
  echo "[OULAD] Lade offizielles CC-BY-4.0-Archiv herunter ..."
  curl -fsSL -L "https://analyse.kmi.open.ac.uk/open-dataset/download" -o data/oulad/anonymisedData.zip \
    || curl -fsSL -L "https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip" -o data/oulad/anonymisedData.zip
  unzip -o data/oulad/anonymisedData.zip -d data/oulad
fi

export PYTHONPATH=src
export OMP_NUM_THREADS=4
python3 -u scripts/bench_oulad_real_sequence_anchor.py --data_dir data/oulad --n_folds 5 --epochs 12
