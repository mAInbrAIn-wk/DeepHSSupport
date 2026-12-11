"""
Semantische Vergleichsverträge (Comparison & Estimand Contracts) — AP 8.3
=========================================================================
Sichert zwei methodische Kerninhalte über reine Zahlen-Provenienz hinaus ab:
  1. Ceteris-Paribus-Framework-Vertrag: Ein kontrollierter Keras-vs.-PyTorch-Vergleich
     darf nur dann als reiner Framework-Kontrast deklariert werden, wenn sämtliche
     protokollierten Nicht-Framework-Faktoren (`state_agg`, `norm_type`, `loss_type`,
     `optimizer_type`) exakt übereinstimmen.
  2. Zielgrößen-/Estimand-Vertrag: In Multi-Seed-Auswertungen dürfen `bias`, `rmse`
     und `coverage_95_pct` nur dann ausgewiesen werden, wenn Schätzer und
     Simulator-Referenz dieselbe Zielgröße (`exact_estimand_match=True`) teilen;
     andernfalls muss der Abstand als `reference_gap` ausgewiesen und `coverage_95_pct`
     auf `None` gesetzt werden.
"""

from __future__ import annotations

from typing import Any, Dict, Tuple

import pytest

from deepsupport.runners.run_architecture_ablation import AblationConfig, EXPERIMENT_RUNS


NON_FRAMEWORK_FACTORS = ("state_agg", "norm_type", "loss_type", "optimizer_type")

# Alle vier offiziellen Ceteris-Paribus-Zwillingspaare auf (gather + logits):
CONTROLLED_FRAMEWORK_PAIRS: Tuple[Tuple[str, str], ...] = (
    ("R4", "R5"),    # pre_ln  + adamw_cosine (4-Faktor-Paar)
    ("R3", "R8"),    # pre_ln  + adam_fix     (4-Faktor-Paar)
    ("R9", "R7"),    # post_ln + adamw_cosine (4-Faktor-Paar)
    ("R10", "R11"),  # post_ln + adam_fix     (4-Faktor-Paar)
    ("R12", "R13"),  # post_ln + adam_fix     (parameter- und schichtidentischer Strict Twin)
)


def verify_ceteris_paribus_framework_pair(cfg_a: AblationConfig, cfg_b: AblationConfig) -> None:
    """Prüft streng, dass sich zwei Ablationsläufe ausschließlich im `framework` unterscheiden."""
    if cfg_a.framework == cfg_b.framework:
        raise ValueError(
            f"Vergleichspaar ({cfg_a.run_id}, {cfg_b.run_id}) nutzt dasselbe Framework '{cfg_a.framework}'."
        )
    mismatches = [
        f"{attr}: {getattr(cfg_a, attr)!r} != {getattr(cfg_b, attr)!r}"
        for attr in NON_FRAMEWORK_FACTORS
        if getattr(cfg_a, attr) != getattr(cfg_b, attr)
    ]
    if mismatches:
        raise ValueError(
            f"Verletzung des Ceteris-Paribus-Vertrags zwischen {cfg_a.run_id} und {cfg_b.run_id}: "
            + "; ".join(mismatches)
        )


def validate_estimand_evaluation_record(record: Dict[str, Any]) -> None:
    """
    Prüft, dass `bias` und `coverage_95_pct` nur bei exakter Zielgrößen-Übereinstimmung
    (`exact_estimand_match=True`) vergeben werden.
    """
    if "exact_estimand_match" not in record:
        raise ValueError("Pflichtfeld `exact_estimand_match` fehlt im Estimand-Auswertungsdatensatz.")
    exact = bool(record["exact_estimand_match"])
    if not exact:
        if record.get("bias") is not None:
            raise ValueError("Bei `exact_estimand_match=False` darf `bias` nicht gesetzt sein (nutze `reference_gap`).")
        if record.get("coverage_95_pct") is not None:
            raise ValueError("Bei `exact_estimand_match=False` muss `coverage_95_pct` None sein.")
        if "reference_gap" not in record:
            raise ValueError("Bei `exact_estimand_match=False` muss `reference_gap` ausgewiesen werden.")


def test_official_framework_pairs_satisfy_ceteris_paribus():
    by_id = {c.run_id: c for c in EXPERIMENT_RUNS}
    for id_keras, id_torch in CONTROLLED_FRAMEWORK_PAIRS:
        assert id_keras in by_id and id_torch in by_id
        verify_ceteris_paribus_framework_pair(by_id[id_keras], by_id[id_torch])


def test_r1_vs_r7_is_correctly_rejected_as_confounded_pair():
    """Sichert den Befund des externen Reviews dauerhaft als Regressionstest ab."""
    by_id = {c.run_id: c for c in EXPERIMENT_RUNS}
    with pytest.raises(ValueError, match="Ceteris-Paribus"):
        verify_ceteris_paribus_framework_pair(by_id["R1"], by_id["R7"])


def test_estimand_contract_rejects_mismatched_bias_and_coverage():
    valid_matched = {
        "exact_estimand_match": True,
        "bias": 0.004,
        "rmse": 0.021,
        "coverage_95_pct": 94.0,
    }
    validate_estimand_evaluation_record(valid_matched)

    valid_unmatched = {
        "exact_estimand_match": False,
        "bias": None,
        "coverage_95_pct": None,
        "reference_gap": 0.1164,
    }
    validate_estimand_evaluation_record(valid_unmatched)

    invalid_unmatched_bias = {
        "exact_estimand_match": False,
        "bias": 0.1164,
        "coverage_95_pct": 0.0,
    }
    with pytest.raises(ValueError):
        validate_estimand_evaluation_record(invalid_unmatched_bias)


def test_published_multiseed_json_obeys_estimand_contract():
    """Prüft die veröffentlichten Multi-Seed-JSONs (`multiseed_v51` / `multiseed_v5`) gegen den Estimand-Vertrag."""
    import json
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[1]
    candidates = [
        repo_root / "outputs" / "multiseed_v51" / "metrics" / "multiseed_ademp_summary.json",
        repo_root / "outputs" / "multiseed_v5" / "metrics" / "multiseed_ademp_summary.json",
    ]
    existing = [p for p in candidates if p.exists()]
    if not existing:
        pytest.skip("multiseed_ademp_summary.json nicht vorhanden")
    for ms_path in existing:
        data = json.loads(ms_path.read_text(encoding="utf-8"))
        summary = data.get("ademp_summary", {})
        checked = 0
        for est_key, block in summary.items():
            if est_key == "structural_paradox_summary" or not isinstance(block, dict):
                continue
            assert "estimand_card" in block, f"`estimand_card` fehlt für {est_key} ({ms_path})"
            assert "exact_estimand_match" in block, f"`exact_estimand_match` fehlt für {est_key} ({ms_path})"
            for dim in ("fachlich", "ueberfachlich", "psychosozial"):
                if dim in block:
                    validate_estimand_evaluation_record(block[dim])
                    checked += 1
        assert checked >= 27


def test_published_strict_twin_v51_parameter_parity():
    """Prüft, dass das veröffentlichte Strict-Twin-Artefakt (`R12` vs. `R13`) exakte Parameterparität aufweist."""
    import json
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[1]
    twin_path = repo_root / "outputs" / "ablation_twin_v51" / "strict_twin_multiseed_summary.json"
    abl_path = repo_root / "outputs" / "ablation_twin_v51" / "ablation_benchmark_summary.json"
    if not twin_path.exists() or not abl_path.exists():
        pytest.skip("ablation_twin_v51-Artefakte nicht vorhanden")

    twin = json.loads(twin_path.read_text(encoding="utf-8"))
    abl = json.loads(abl_path.read_text(encoding="utf-8"))
    assert twin["param_parity_verified"] is True
    assert twin["exact_param_count"] == 37026
    assert abl["R12"]["param_count"] == twin["exact_param_count"]
    assert abl["R13"]["param_count"] == twin["exact_param_count"]
    assert twin["n_seeds"] == 5

