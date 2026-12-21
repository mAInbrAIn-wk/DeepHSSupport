"""
Zeitkonsistente Allokations- und Bewertungsfunktionen (`AP 16.1`, `AP 18.4`, `AP 19.1`).
=========================================================================================
Trennt die drei Stufen der Ressourcenvergabe technisch durch getrennte Schnittstellen:
  1. Prospektive Budget-Bestimmung (`compute_prospective_hour_budget`): nutzt ausschließlich
     die Trainingskohorte und die vorab bekannte Zahl Berechtigter (`n_eligible_target`).
  2. Allokationsentscheidung (`allocate_under_hour_budget` & `allocate_optimal_knapsack_under_hour_budget`):
     erhält ausschließlich zulässige Ex-ante-Prioritätsscores, geschätzte erwartete Stunden
     und ein externes Budget `budget_h`. Sie sieht weder spätere Outcomes noch realisierte
     Test-Stunden und garantiert strikt `expected_hours_total <= budget_h` (bei `budget_tol=0.0`).
  3. Nachträgliche Bewertung (`evaluate_hour_allocation`): prüft Auswahlmaske, binäre Outcomes
     und nicht-negative Stunden strikt und misst die eingefrorene Auswahl an realisierten Größen.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


@dataclass(frozen=True)
class HourAllocationResult:
    selected_mask: np.ndarray
    n_offered: int
    expected_hours_total: float
    budget_hours: float
    n_skipped_over_budget: int
    n_excluded_nonpositive: int = 0
    solver_status: Optional[int] = None
    solver_message: Optional[str] = None
    mip_gap: Optional[float] = None
    proven_optimal: Optional[bool] = None
    optimality_status: Optional[str] = None
    mip_rel_gap_requested: Optional[float] = None
    mip_gap_achieved: Optional[float] = None


def _validate_binary_mask(selected_mask: Any) -> np.ndarray:
    """
    Prüft `selected_mask` streng ohne stilles Wahrheitswert-Casting (`AP 19.1`).
    Zulässig sind ausschließlich 1D-Bool-Arrays oder endliche `{0, 1}`-Werte.
    Strings (z. B. `["False"]`), `None`, `NaN`/`±inf` oder Werte außerhalb `{0, 1}`
    lösen `TypeError` bzw. `ValueError` aus.
    """
    raw = np.asarray(selected_mask)
    if raw.ndim != 1:
        raise ValueError(f"selected_mask muss ein 1D-Array sein, erhalten: ndim={raw.ndim}.")
    if len(raw) == 0:
        return np.zeros(0, dtype=bool)
    if raw.dtype == np.bool_:
        return raw.copy()
    if raw.dtype.kind in ("U", "S"):
        raise TypeError("selected_mask darf keine Strings enthalten (z. B. 'False' würde sonst still zu True).")
    if raw.dtype == object:
        out = np.empty(len(raw), dtype=bool)
        for i, val in enumerate(raw):
            if isinstance(val, (bool, np.bool_)):
                out[i] = bool(val)
            elif isinstance(val, (int, np.integer)):
                if int(val) not in (0, 1):
                    raise ValueError(f"selected_mask[{i}]={val!r} liegt außerhalb {{0, 1}}.")
                out[i] = bool(int(val))
            elif isinstance(val, (float, np.floating)):
                fv = float(val)
                if not np.isfinite(fv) or fv not in (0.0, 1.0):
                    raise ValueError(f"selected_mask[{i}]={val!r} ist kein endlicher binärer Wert in {{0, 1}}.")
                out[i] = bool(int(fv))
            else:
                raise TypeError(
                    f"selected_mask[{i}] hat unzulässigen Typ {type(val).__name__} ({val!r}); erwartet bool oder 0/1."
                )
        return out
    if np.issubdtype(raw.dtype, np.integer):
        if not np.all((raw == 0) | (raw == 1)):
            raise ValueError("Numerische selected_mask darf nur Werte in {0, 1} enthalten.")
        return raw.astype(bool)
    if np.issubdtype(raw.dtype, np.floating):
        if not np.all(np.isfinite(raw)) or not np.all((raw == 0.0) | (raw == 1.0)):
            raise ValueError("Gleitkomma-selected_mask darf nur endliche Werte in {0.0, 1.0} enthalten (kein NaN/±inf).")
        return (raw == 1.0).astype(bool)
    raise TypeError(f"Unzulässiger dtype für selected_mask: {raw.dtype}.")


def _validate_binary_outcome(values: Any, name: str) -> np.ndarray:
    """Prüft Outcome-Vektoren streng auf 1D, endlich und binär in `{0, 1}`."""
    raw = np.asarray(values)
    if raw.ndim != 1:
        raise ValueError(f"{name} muss ein 1D-Array sein, erhalten: ndim={raw.ndim}.")
    if raw.dtype.kind in ("U", "S"):
        raise TypeError(f"{name} darf keine Strings enthalten.")
    if raw.dtype == object:
        for i, val in enumerate(raw):
            if val is None or isinstance(val, str):
                raise TypeError(f"{name}[{i}]={val!r} ist kein numerisches binäres Outcome.")
    arr = np.asarray(raw, dtype=float)
    if len(arr) > 0 and (not np.all(np.isfinite(arr)) or not np.all((arr == 0.0) | (arr == 1.0))):
        raise ValueError(f"{name} muss ausschließlich endliche binäre Werte in {{0, 1}} enthalten.")
    return arr


def _validate_nonneg_finite_1d(values: Any, name: str) -> np.ndarray:
    """Prüft Stunden-Vektoren streng auf 1D, endlich und `>= 0.0`."""
    raw = np.asarray(values)
    if raw.ndim != 1:
        raise ValueError(f"{name} muss ein 1D-Array sein, erhalten: ndim={raw.ndim}.")
    if raw.dtype.kind in ("U", "S"):
        raise TypeError(f"{name} darf keine Strings enthalten.")
    if raw.dtype == object:
        for i, val in enumerate(raw):
            if val is None or isinstance(val, str):
                raise TypeError(f"{name}[{i}]={val!r} ist kein endlicher Stundenwert.")
    arr = np.asarray(raw, dtype=float)
    if len(arr) > 0 and (not np.all(np.isfinite(arr)) or np.any(arr < 0.0)):
        raise ValueError(f"{name} muss ausschließlich endliche, nicht-negative Werte enthalten.")
    return arr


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
    h_tr = _validate_nonneg_finite_1d(train_hours, "train_hours")
    if len(h_tr) == 0:
        raise ValueError("train_hours muss ein nicht-leeres 1D-Array sein.")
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
    budget_tol: float = 0.0,
    allow_zero_cost_at_zero_budget: bool = True,
) -> HourAllocationResult:
    """
    Wählt Kandidaten absteigend nach `priority_scores` aus, solange ihre geschätzten
    erwarteten Stunden in das Restbudget passen (`cum_exp_h + eh_i <= budget_h + budget_tol`).

    Vertragsgarantien (`AP 16.1`, `AP 18.4`, `AP 19.1`):
      - Keine Sonderregel für die erste Person: Ist der höchstbewertete Kandidat teurer als
        `budget_h`, wird er übersprungen und nachfolgende passende Kandidaten bleiben wählbar.
      - Bei `budget_tol=0.0` (Standard) gilt strikt `expected_hours_total <= budget_h`.
      - Stetige Nullbudget-Semantik (`allow_zero_cost_at_zero_budget=True`, Standard):
        Bei `budget_h == 0.0` passen kostenfreie Kandidaten (`expected_hours == 0.0`,
        `score > min_positive_score`) konsistent zu `budget_h -> 0+`, während alle
        kostenpflichtigen Kandidaten (`expected_hours > 0.0`) übersprungen werden.
      - Deterministische Tie-Auflösung via `mergesort`.
    """
    scores = np.asarray(priority_scores, dtype=float)
    exp_h = _validate_nonneg_finite_1d(expected_hours, "expected_hours")
    bud = float(budget_h)
    tol = float(budget_tol)

    if scores.ndim != 1 or len(scores) != len(exp_h):
        raise ValueError("priority_scores und expected_hours müssen gleich lange 1D-Arrays sein.")
    if len(scores) > 0 and not np.all(np.isfinite(scores)):
        raise ValueError("priority_scores muss ausschließlich endliche Werte enthalten (kein NaN/±inf).")
    if not np.isfinite(bud) or bud < 0.0:
        raise ValueError(f"budget_h muss endlich und >= 0 sein, erhalten: {budget_h}")
    if not np.isfinite(tol) or tol < 0.0:
        raise ValueError(f"budget_tol muss endlich und >= 0 sein, erhalten: {budget_tol}")

    n = len(scores)
    mask = np.zeros(n, dtype=bool)
    min_sc = float(min_positive_score)
    if n == 0:
        return HourAllocationResult(mask, 0, 0.0, bud, 0, 0)
    if bud == 0.0 and not allow_zero_cost_at_zero_budget:
        n_excl = int(np.sum(scores <= min_sc))
        n_skip = int(n - n_excl)
        return HourAllocationResult(mask, 0, 0.0, bud, n_skip, n_excl)

    order = np.argsort(-scores, kind="mergesort")
    cum_exp_h = 0.0
    n_skipped = 0
    n_excluded_nonpos = 0
    limit = bud + tol
    for pos, ix in enumerate(order):
        sc = float(scores[ix])
        if sc <= min_sc:
            n_excluded_nonpos = int(n - pos)
            break
        eh_i = float(exp_h[ix])
        if cum_exp_h + eh_i <= limit:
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


def allocate_optimal_knapsack_under_hour_budget(
    priority_scores: np.ndarray,
    expected_hours: np.ndarray,
    budget_h: float,
    *,
    min_positive_score: float = 0.0,
    budget_tol: float = 0.0,
    allow_zero_cost_at_zero_budget: bool = True,
    mip_rel_gap: float = 0.0,
    time_limit_s: float = 30.0,
    allow_suboptimal: bool = False,
) -> HourAllocationResult:
    """
    Löst das diskrete `0/1-Knapsack`-Budgetoptimierungsproblem (`AP 19.1`, `AP 20.1`):
        max_{x in {0,1}^n} sum_i priority_scores[i] * x_i
        u. d. N. sum_i expected_hours[i] * x_i <= budget_h + budget_tol
                 x_i = 0  für alle i mit priority_scores[i] <= min_positive_score.

    Nutzt den HiGHS-MILP-Löser (`scipy.optimize.milp`) mit striktem Optimalitätsvertrag:
      - Standard `mip_rel_gap = 0.0` und `allow_suboptimal = False`: Erreicht HiGHS am
        Zeitlimit keine bewiesene Optimalität (`res.status != 0`), wird ein `RuntimeError`
        ausgelöst statt still eine suboptimale Lösung als „optimal“ zurückzugeben.
      - Bei `allow_suboptimal = True` wird eine zulässige Lösung mit `proven_optimal = False`
        und explizitem `solver_status` / `mip_gap` zurückgegeben.
    """
    scores = np.asarray(priority_scores, dtype=float)
    exp_h = _validate_nonneg_finite_1d(expected_hours, "expected_hours")
    bud = float(budget_h)
    tol = float(budget_tol)
    gap_req = float(mip_rel_gap)
    t_lim = float(time_limit_s)

    if scores.ndim != 1 or len(scores) != len(exp_h):
        raise ValueError("priority_scores und expected_hours müssen gleich lange 1D-Arrays sein.")
    if len(scores) > 0 and not np.all(np.isfinite(scores)):
        raise ValueError("priority_scores muss ausschließlich endliche Werte enthalten (kein NaN/±inf).")
    if not np.isfinite(bud) or bud < 0.0:
        raise ValueError(f"budget_h muss endlich und >= 0 sein, erhalten: {budget_h}")
    if not np.isfinite(tol) or tol < 0.0:
        raise ValueError(f"budget_tol muss endlich und >= 0 sein, erhalten: {budget_tol}")
    if not np.isfinite(gap_req) or gap_req < 0.0:
        raise ValueError(f"mip_rel_gap muss endlich und >= 0 sein, erhalten: {mip_rel_gap}")
    if not np.isfinite(t_lim) or t_lim <= 0.0:
        raise ValueError(f"time_limit_s muss endlich und > 0 sein, erhalten: {time_limit_s}")

    n = len(scores)
    mask = np.zeros(n, dtype=bool)
    min_sc = float(min_positive_score)
    if n == 0:
        return HourAllocationResult(
            mask, 0, 0.0, bud, 0, 0,
            solver_status=0, solver_message="trivial_empty", mip_gap=0.0, proven_optimal=True,
            optimality_status="trivial", mip_rel_gap_requested=gap_req, mip_gap_achieved=0.0,
        )

    elig = np.flatnonzero(scores > min_sc)
    n_excluded_nonpos = int(n - len(elig))
    if len(elig) == 0:
        return HourAllocationResult(
            mask, 0, 0.0, bud, 0, n_excluded_nonpos,
            solver_status=0, solver_message="trivial_no_eligible", mip_gap=0.0, proven_optimal=True,
            optimality_status="trivial", mip_rel_gap_requested=gap_req, mip_gap_achieved=0.0,
        )
    if bud == 0.0 and not allow_zero_cost_at_zero_budget:
        return HourAllocationResult(
            mask, 0, 0.0, bud, int(len(elig)), n_excluded_nonpos,
            solver_status=0, solver_message="trivial_zero_budget", mip_gap=0.0, proven_optimal=True,
            optimality_status="trivial", mip_rel_gap_requested=gap_req, mip_gap_achieved=0.0,
        )

    limit = bud + tol
    zero_cost_idx = elig[exp_h[elig] == 0.0]
    if len(zero_cost_idx) > 0:
        mask[zero_cost_idx] = True

    solver_status = 0
    solver_message = "trivial_no_positive_cost_items"
    actual_gap = 0.0
    proven_opt = True
    opt_status = "trivial"

    rem_idx = elig[(exp_h[elig] > 0.0) & (exp_h[elig] <= limit)]
    if len(rem_idx) > 0 and limit > 0.0:
        c = -scores[rem_idx]
        a_mat = exp_h[rem_idx].reshape(1, -1)
        integrality = np.ones(len(rem_idx), dtype=int)
        bounds = Bounds(lb=0.0, ub=1.0)
        machine_opt_tol = 1e-6 + 1e-12
        req_opt_tol = max(gap_req, 1e-6) + 1e-12

        def _run_milp(cap_ub: float):
            constraints = LinearConstraint(a_mat, lb=-np.inf, ub=cap_ub)
            res_loc = milp(
                c=c,
                integrality=integrality,
                bounds=bounds,
                constraints=constraints,
                options={"mip_rel_gap": gap_req, "time_limit": t_lim},
            )
            st_loc = int(res_loc.status)
            msg_loc = str(res_loc.message)
            rg = getattr(res_loc, "mip_gap", None)
            if rg is not None and np.isfinite(float(rg)):
                g_loc = float(rg)
            elif hasattr(res_loc, "mip_dual_bound") and res_loc.fun is not None:
                db = float(res_loc.mip_dual_bound)
                pv = float(res_loc.fun)
                g_loc = (abs(pv - db) / max(abs(pv), 1e-12)) if (np.isfinite(db) and np.isfinite(pv)) else float("inf")
            else:
                g_loc = 0.0 if st_loc == 0 else float("inf")
            return res_loc, st_loc, msg_loc, g_loc

        res, solver_status, solver_message, actual_gap = _run_milp(limit)
        if res.x is None:
            raise RuntimeError(f"HiGHS MILP lieferte keine zulässige Lösung (status={solver_status}: {solver_message}).")

        is_within_req_gap = (solver_status == 0) and (actual_gap <= req_opt_tol)
        if not is_within_req_gap and not allow_suboptimal:
            raise RuntimeError(
                f"HiGHS MILP erreichte keine bewiesene Optimalität "
                f"(status={solver_status}, mip_gap={actual_gap:.6g}, time_limit_s={t_lim}): {solver_message}. "
                f"Setze allow_suboptimal=True für eine explizit als suboptimal markierte Lösung."
            )

        chosen_idx = rem_idx[np.flatnonzero(res.x >= 0.5)]
        repaired = False

        # AP 21.1: Strikter Budget- & Optimalitätsvertrag!
        # Falls interne Solver-Toleranz (primal/mip_feasibility_tolerance ~1e-6)
        # nach Rundung auf {0, 1} `limit` minimal überschreitet, löse mit minimal
        # verschärfter Kapazität neu (ohne Vergleich gegen den unzulässigen Dual-Bound
        # der verletzten Schranke), sodass die Lösung strikt `<= limit` UND bei
        # `status == 0` bewiesen optimal auf der nachgeschärften Schranke bleibt.
        if len(chosen_idx) > 0 and float(np.sum(exp_h[chosen_idx])) > limit:
            overshoot = float(np.sum(exp_h[chosen_idx])) - limit
            candidate_margins = (
                max(2.0 * overshoot, 1e-5),
                max(5.0 * overshoot, 1e-4),
                max(10.0 * overshoot, limit * 1e-6),
            )
            resolved_tight = False
            last_st2, last_gap2 = solver_status, actual_gap
            for margin in candidate_margins:
                tightened_cap = max(0.0, limit - margin)
                res2, st2, msg2, gap2 = _run_milp(tightened_cap)
                last_st2, last_gap2 = st2, gap2
                if res2.x is None or st2 != 0 or gap2 > req_opt_tol:
                    continue
                cand_idx = rem_idx[np.flatnonzero(res2.x >= 0.5)]
                if len(cand_idx) > 0 and float(np.sum(exp_h[cand_idx])) > limit:
                    continue
                res = res2
                solver_status = st2
                solver_message = f"{msg2} [tightened_cap_margin={margin:.3g}]"
                actual_gap = gap2
                chosen_idx = cand_idx
                resolved_tight = True
                break
            if not resolved_tight:
                if not allow_suboptimal:
                    raise RuntimeError(
                        f"HiGHS MILP überschritt trotz Kapazitäts-Nachschärfung das strikte Budget "
                        f"limit={limit:.6g} (overshoot={overshoot:.6g}; Gleitkomma-Reparatur bei "
                        f"allow_suboptimal=False unzulässig; status={last_st2}, mip_gap={last_gap2:.6g})."
                    )
                ratios = scores[chosen_idx] / np.maximum(exp_h[chosen_idx], 1e-12)
                drop_order = np.argsort(ratios, kind="mergesort")
                keep = np.ones(len(chosen_idx), dtype=bool)
                running_sum = float(np.sum(exp_h[chosen_idx]))
                for di in drop_order:
                    if running_sum <= limit:
                        break
                    keep[di] = False
                    running_sum -= float(exp_h[chosen_idx[di]])
                chosen_idx = chosen_idx[keep]
                repaired = True

        # Differenzierte Status-Semantik (`AP 21.1`):
        # `proven_optimal=True` gilt ausschließlich für bewiesene Optimalität (gap <= 1e-6) ohne Reparatur.
        if repaired:
            opt_status = "feasible_repaired"
            proven_opt = False
        elif solver_status != 0 or actual_gap > req_opt_tol:
            opt_status = "time_limit_feasible"
            proven_opt = False
        elif actual_gap <= machine_opt_tol:
            opt_status = "optimal"
            proven_opt = True
        else:
            opt_status = "optimal_within_requested_gap"
            proven_opt = False
        mask[chosen_idx] = True

    cum_exp_h = float(np.sum(exp_h[mask])) if np.any(mask) else 0.0
    n_off = int(np.sum(mask))
    n_skipped = int(len(elig) - n_off)
    achieved_gap_r = round(actual_gap, 10) if np.isfinite(actual_gap) else None
    return HourAllocationResult(
        selected_mask=mask,
        n_offered=n_off,
        expected_hours_total=cum_exp_h,
        budget_hours=bud,
        n_skipped_over_budget=n_skipped,
        n_excluded_nonpositive=n_excluded_nonpos,
        solver_status=solver_status,
        solver_message=solver_message,
        mip_gap=achieved_gap_r,
        proven_optimal=proven_opt,
        optimality_status=opt_status,
        mip_rel_gap_requested=round(gap_req, 10),
        mip_gap_achieved=achieved_gap_r,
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
    Prüft Maske, Outcomes, Stunden und optionales Budget streng vor der Auswertung (`AP 19.1`).
    """
    m = _validate_binary_mask(selected_mask)
    yf = _validate_binary_outcome(y_full, "y_full")
    yn = _validate_binary_outcome(y_no, "y_no")
    rh = _validate_nonneg_finite_1d(realized_hours, "realized_hours")
    if not (len(m) == len(yf) == len(yn) == len(rh)):
        raise ValueError("Alle Bewertungsvektoren müssen gleich lange 1D-Arrays sein.")

    eh_arr: Optional[np.ndarray] = None
    if expected_hours is not None:
        eh_arr = _validate_nonneg_finite_1d(expected_hours, "expected_hours")
        if len(eh_arr) != len(m):
            raise ValueError(
                f"expected_hours muss dieselbe Länge wie selected_mask haben ({len(eh_arr)} != {len(m)})."
            )

    budget_val: Optional[float] = None
    if target_budget_h is not None:
        budget_val = float(target_budget_h)
        if not np.isfinite(budget_val) or budget_val < 0.0:
            raise ValueError(f"target_budget_h muss endlich und >= 0 sein, erhalten: {target_budget_h}")

    n_total = len(m)
    n_off = int(np.sum(m))
    g_i = yn - yf
    prev_tot = float(np.sum(g_i[m])) if n_off > 0 else 0.0
    arr_pp = (100.0 * prev_tot / float(n_total)) if n_total > 0 else None
    real_h = float(np.sum(rh[m])) if n_off > 0 else 0.0
    exp_h = (
        float(np.sum(eh_arr[m]))
        if (eh_arr is not None and n_off > 0)
        else (0.0 if eh_arr is not None else None)
    )
    act_cnt = int(np.sum(rh[m] > 0.0)) if n_off > 0 else 0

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
