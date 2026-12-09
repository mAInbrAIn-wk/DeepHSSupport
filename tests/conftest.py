"""
Zentrale Pytest-Konfiguration für DeepSupport V5.5 (DGP V5.1).
Stellt sicher, dass sowohl eine schlanke Core-Installation (`pip install -e ".[dev]"`)
ohne PyTorch/TensorFlow als auch die vollständige DL-Suite (`pip install -e ".[dl,dev]"`)
stabil gesammelt und ausgeführt werden (inkl. Triton-Guard auf GPU-losen Linux-/LXC-Systemen).
"""

from __future__ import annotations

import os
from pathlib import Path
import sys

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

if "triton" not in sys.modules and (
    os.environ.get("DEEPSUPPORT_DISABLE_TRITON") == "1"
    or os.environ.get("CUDA_VISIBLE_DEVICES") == ""
    or (sys.platform.startswith("linux") and not Path("/dev/nvidiactl").exists())
):
    sys.modules["triton"] = None  # type: ignore[assignment]
