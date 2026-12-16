"""
Zeitkonsistente Allokations- und Bewertungsfunktionen (`AP 16.1`).
==================================================================
Trennt die drei Stufen der Ressourcenvergabe technisch durch getrennte Schnittstellen:
  1. Prospektive Budget-Bestimmung (`compute_prospective_hour_budget`): nutzt ausschließlich
     die Trainingskohorte und die vorab bekannte Zahl Berechtigter (`n_eligible_target`).
  2. Allokationsentscheidung (`allocate_under_hour_budget`): erhält ausschließlich zulässige
     Ex-ante-Prioritätsscores, geschätzte erwartete Stunden und ein externes Budget `budget_h`.
     Sie sieht weder spätere Outcomes noch realisierte Test-Stunden und garantiert strikt
     `expected_hours_total <= budget_h` (ohne Sonderregel für die erste Person).
  3. Nachträgliche Bewertung (`evaluate_hour_allocation`): misst eine bereits eingefrorene
     Auswahlmaske an realisierten Outcomes (`y_full`, `y_no`) und realisierten Stunden.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

import numpy as np


@dataclass(frozen=True)
class HourAllocationResult:
    selected_mask: np.ndarray
    n_offered: int
    expected_hours_total: float
    budget_hours: float
    n_skipped_over_budget: int
    n_excluded_nonpositive: int = 0


def compute_prospective_hour_budget(
    train_hours: np.ndarray,
    n_eligible_target: int,
    *,
    budget_frac: float = 0.10,
) -> Dict[str, Any]:
    """
    Leitet ein rein prospektives Stundenkontingent ausschließlich aus dem mittleren
    Stundenverbrauch je Angebot in der Trainingskohorte und der vorab bekannten Zahl
    Berechtigter ab (kein Zugriff auf realisierte Test-Stunden).
    """
    h_tr = np.asarray(train_hours, dtype=float)
    if h_tr.ndim != 1 or len(h_tr) == 0:
        raise ValueError("train_hours muss ein nicht-leeres 1D-Array sein.")
    if not np.all(np.isfinite(h_tr)) or np.any(h_tr < 0.0):
        raise ValueError("train_hours muss endliche, nicht-negative Werte enthalten.")
    if int(n_eligible_target) <= 0:
        raise ValueError(f"n_eligible_target muss > 0 sein, erhalten: {n_eligible_target}")
    if not (0.0 < float(budget_frac) <= 1.0):
        raise ValueError(f"budget_frac muss in (0, 1] liegen, erhalten: {budget_frac}")

    k_slots = max(1, int(round(float(budget_frac) * int(n_eligible_target))))
    mean_h_per_offer_train = float(np.mean(h_tr))
    budget_h = float(k_slots * mean_h_per_offer_train)
    return {
        "budget_mode": "prospective_training_based",
        "budget_frac": float(budget_frac),
        "n_eligible_target": int(n_eligible_target),
        "reference_headcount_slots": int(k_slots),
        "mean_hours_per_offer_train": round(mean_h_per_offer_train, 4),
        "target_hour_budget_h": round(budget_h, 2),
    }


def allocate_under_hour_budget(
    priority_scores: np.ndarray,
    expected_hours: np.ndarray,
    budget_h: float,
    *,
    min_positive_score: float = 0.0,
) -> HourAllocationResult:
    """
    Wählt Kandidaten absteigend nach `priority_scores` aus, solange ihre geschätzten
    erwarteten Stunden in das Restbudget passen (`cum_exp_h + eh_i <= budget_h`).

    Vertragsgarantien (`AP 16.1`):
      - Keine Sonderregel für die erste Person: Ist der höchstbewertete Kandidat teurer als
        `budget_h`, wird er übersprungen und nachfolgende passende Kandidaten bleiben wählbar.
      - Für jede gültige Eingabe gilt `expected_hours_total <= budget_h`.
      - Deterministische Tie-Auflösung via `mergesort`.
    """
    scores = np.asarray(priority_scores, dtype=float)
    exp_h = np.asarray(expected_hours, dtype=float)
    bud = float(budget_h)

    if scores.ndim != 1 or exp_h.ndim != 1 or len(scores) != len(exp_h):
        raise ValueError("priority_scores und expected_hours müssen gleich lange 1D-Arrays sein.")
    if len(scores) > 0 and not np.all(np.isfinite(scores)):
        raise ValueError("priority_scores muss ausschließlich endliche Werte enthalten (kein NaN/±inf).")
    if not np.isfinite(bud) or bud < 0.0:
        raise ValueError(f"budget_h muss endlich und >= 0 sein, erhalten: {budget_h}")
    if len(scores) > 0 and (not np.all(np.isfinite(exp_h)) or np.any(exp_h < 0.0)):
        raise ValueError("expected_hours muss endliche, nicht-negative Werte enthalten.")

    n = len(scores)
    mask = np.zeros(n, dtype=bool)
    if n == 0 or bud <= 0.0:
        n_excl_empty = int(np.sum(scores <= float(min_positive_score))) if n > 0 else 0
        return HourAllocationResult(mask, 0, 0.0, bud, 0, n_excl_empty)

    order = np.argsort(-scores, kind="mergesort")
    cum_exp_h = 0.0
    n_skipped = 0
    n_excluded_nonpos = 0
    min_sc = float(min_positive_score)
    for pos, ix in enumerate(order):
        sc = float(scores[ix])
        if sc <= min_sc:
            n_excluded_nonpos = int(n - pos)
            break
        eh_i = float(exp_h[ix])
        if cum_exp_h + eh_i <= bud + 1e-12:
            mask[ix] = True
            cum_exp_h += eh_i
        else:
            n_skipped += 1

    return HourAllocationResult(
        selected_mask=mask,
        n_offered=int(np.sum(mask)),
        expected_hours_total=float(cum_exp_h),
        budget_hours=bud,
        n_skipped_over_budget=int(n_skipped),
        n_excluded_nonpositive=int(n_excluded_nonpos),
    )


def evaluate_hour_allocation(
    selected_mask: np.ndarray,
    *,
    y_full: np.ndarray,
    y_no: np.ndarray,
    realized_hours: np.ndarray,
    expected_hours: Optional[np.ndarray] = None,
    target_budget_h: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Bewertet eine eingefrorene Auswahlmaske nachträglich auf realisierten Outcomes
    und realisierten Förderstunden (Zero-Imputation: `None` statt `0.0` bei leerem Nenner).
    """
    m = np.asarray(selected_mask, dtype=bool)
    yf = np.asarray(y_full, dtype=float)
    yn = np.asarray(y_no, dtype=float)
    rh = np.asarray(realized_hours, dtype=float)
    if not (m.ndim == yf.ndim == yn.ndim == rh.ndim == 1 and len(m) == len(yf) == len(yn) == len(rh)):
        raise ValueError("Alle Bewertungsvektoren müssen gleich lange 1D-Arrays sein.")

    n_total = len(m)
    n_off = int(np.sum(m))
    g_i = yn - yf
    prev_tot = float(np.sum(g_i[m])) if n_off > 0 else 0.0
    arr_pp = (100.0 * prev_tot / float(n_total)) if n_total > 0 else None
    real_h = float(np.sum(rh[m])) if n_off > 0 else 0.0
    exp_h = (
        float(np.sum(np.asarray(expected_hours, dtype=float)[m]))
        if (expected_hours is not None and n_off > 0)
        else (0.0 if expected_hours is not None else None)
    )
    act_cnt = int(np.sum(rh[m] > 0.0)) if n_off > 0 else 0

    budget_val = float(target_budget_h) if target_budget_h is not None else None
    real_diff_h = round(real_h - budget_val, 2) if budget_val is not None else None
    real_vs_bud_pct = (
        round(100.0 * (real_h - budget_val) / budget_val, 2)
        if (budget_val is not None and budget_val > 1e-6)
        else None
    )

    return {
        "target_hour_budget_h": round(budget_val, 2) if budget_val is not None else None,
        "n_offered_access": n_off,
        "expected_support_hours_exante": round(exp_h, 2) if exp_h is not None else None,
        "realized_support_hours": round(real_h, 2),
        "realized_vs_budget_hours_diff_h": real_diff_h,
        "realized_vs_budget_pct": real_vs_bud_pct,
        "active_users_among_offered_pct": round(100.0 * float(act_cnt) / float(n_off), 2) if n_off > 0 else None,
        "cohort_arr_pp": round(arr_pp, 2) if arr_pp is not None else None,
        "prevented_per_1000_eligible": round(arr_pp * 10.0, 2) if arr_pp is not None else None,
        "prevented_per_1000_hours": round(1000.0 * prev_tot / real_h, 2) if real_h > 1e-6 else None,
    }
