"""DeepSupport V5.6 (DGP V5.1) — Synthetic Multi-Universe Causal, Policy & Survival Benchmark."""

from __future__ import annotations

import os
from pathlib import Path
import sys

__version__ = "5.6.0"

# Auf GPU-losen Linux-Umgebungen (z. B. Proxmox LXC ohne /dev/nvidiactl oder bei CUDA_VISIBLE_DEVICES="")
# verhindert das Deaktivieren des rein GPU-spezifischen Pakets `triton`, dass `torch.optim` über
# `torch._dynamo -> has_triton_package()` `libtriton.so` lädt (verhindert LLVM-/C++-Segfaults im LXC).
if "triton" not in sys.modules and (
    os.environ.get("DEEPSUPPORT_DISABLE_TRITON") == "1"
    or os.environ.get("CUDA_VISIBLE_DEVICES") == ""
    or (sys.platform.startswith("linux") and not Path("/dev/nvidiactl").exists())
):
    sys.modules["triton"] = None  # type: ignore[assignment]
