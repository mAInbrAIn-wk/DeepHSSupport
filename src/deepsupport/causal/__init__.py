"""
DeepSupport Causal Suite (Tabellarisch, IV & Optionales PyTorch-DL-Extra `[dl]`)
================================================================================
- `iv_encouragement`: Encouragement-Design / Instrumentvariablen-Brücke (`Z -> A -> Y`) ohne DL-Abhängigkeit
- `PyTorchDMLSurvival`, `PyTorchMSM`, `PyTorchGComputation`: verfügbar sobald `[dl]` (`torch`) installiert ist.
"""

from __future__ import annotations

__all__ = []

try:
    from deepsupport.causal.torch_dml import PyTorchDMLSurvival
    from deepsupport.causal.torch_msm import PyTorchMSM
    from deepsupport.causal.torch_gcomputation import PyTorchGComputation

    __all__.extend([
        "PyTorchDMLSurvival",
        "PyTorchMSM",
        "PyTorchGComputation",
    ])
except ImportError:
    PyTorchDMLSurvival = None  # type: ignore[assignment]
    PyTorchMSM = None  # type: ignore[assignment]
    PyTorchGComputation = None  # type: ignore[assignment]
