"""
Zentrale Pytest-Konfiguration für DeepSupport V5.5 (DGP V5.1).
Stellt sicher, dass sowohl eine schlanke Core-Installation (`pip install -e ".[dev]"`)
ohne PyTorch/TensorFlow als auch die vollständige DL-Suite (`pip install -e ".[dl,dev]"`)
ohne ImportErrors gesammelt und ausgeführt werden können.
"""

from __future__ import annotations
import os

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
