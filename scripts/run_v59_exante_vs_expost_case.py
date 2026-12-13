"""
AP 14.8 — Didaktisches Einzelpersonen-Fallbeispiel: Ex-ante-Obergrenze vs. Ex-post-Voraussicht (t0 = 2)
========================================================================================================
Extrahiert aus dem kanonischen Test-Split der DGP-V5.1-Basislinie (`data_v51_grid/S01_baseline`,
`N = 50.000`, `Seed = 99999`, `K = 20` unabhängige Zukunftsreplikate nach Semester 2) zwei
komplementäre, reale Beispiel-Studierende sowie die zugehörigen Kohortenanteile:

  1. Fall A ("Hohes Ex-ante-Potenzial, realisiertes Pech im Referenzlauf"):
     Steht bei der Ex-ante-Obergrenze im obersten Förder-Dezil (`exante_cate >= 0.35`,
     d. h. in vielen unabhängigen Zukünften rettbar), bricht im einzelnen Referenzlauf (`rep = 0`)
     jedoch in beiden Zweigen gleich ab (`g_i = 0`). Eine Ex-ante-Entscheidung wählt diese Person
     rational aus; die allwissende Ex-post-Grenze überspringt sie per Rückschau.

  2. Fall B ("Geringes Ex-ante-Potenzial, realisierter Zufallstreffer im Referenzlauf"):
     Besitzt ex-ante an `t0 = 2` nur eine sehr kleine erwartete Rettungschance (`exante_cate <= 0.10`),
     wird aber im einzelnen Referenzlauf (`rep = 0`) zufällig gerettet (`g_i = +1`, `y_B = 1, y_A = 0`).
     Kein Algorithmus ohne Kristallkugel kann diese Person bei 10-%-Budget priorisieren;
     genau solche Zufallstreffer erklären die Lücke zwischen Ex-ante (+2,28 pp) und Ex-post (+4,38 pp).

Schreibt das maschinenprüfbare Artefakt:
    outputs/S01_baseline_v51/metrics/exante_vs_expost_case_example.json
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import deepsupport.data_engine.feature_builder as fb
from deepsupport.evaluation.causal_ground_truth_benchmark import compute_admin_rule_2var_t2


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _student_record(row: pd.Series, *, k_reps: int, n_test: int, k_budget_10: int) -> Dict[str, Any]:
    exante_p = float(row["exante_cate_noncomp_h16"])
    y_a = int(row["y_drop_A_branch"])
    y_b = int(row["y_drop_B_branch"])
    g_real = y_b - y_a
    ex_rank = int(row["exante_rank"])
    rule_rank = int(row["admin_rule_rank"])
    return {
        "studierenden_id": str(row["studierenden_id"]),
        "hzb_note": round(float(row["hzb_note"]), 2),
        "erwerbstaetigkeit_std": round(float(row["erwerbstaetigkeit_std"]), 1),
        "gpa_s1s2": round(float(row["gpa_s1s2"]), 2),
        "fails_s1s2": int(round(float(row["fails_s1s2"]))),
        "cp_s1s2": round(float(row["cp_s1s2"]), 1),
        "hidden_motivation_t2": round(float(row["hidden_motivation"]), 3),
        "hidden_soz_int_t2": round(float(row["hidden_soz_int"]), 3),
        "exante_cate_pp": round(exante_p * 100.0, 1),
        "expected_rescues_out_of_K": round(exante_p * k_reps, 1),
        "within_var_post_t2": round(float(row["within_var_noncomp_h16"]), 4),
        "realized_y_A_branch": y_a,
        "realized_y_B_branch": y_b,
        "realized_gain_g_i": int(g_real),
        "realized_dur_A_sem": int(row["dur_A_branch"]),
        "realized_dur_B_sem": int(row["dur_B_branch"]),
        "exante_oracle_rank": ex_rank,
        "exante_oracle_percentile_top_pct": round(100.0 * ex_rank / float(n_test), 2),
        "selected_by_exante_10pct": bool(ex_rank <= k_budget_10),
        "selected_by_expost_omniscient_10pct": bool(g_real == 1),
        "admin_rule_2var_rank": rule_rank,
        "selected_by_admin_rule_10pct": bool(rule_rank <= k_budget_10),
    }


def main() -> None:
    scenario_dir = PROJECT_ROOT / "data_v51_grid" / "S01_baseline"
    u_a_dir = scenario_dir / "universe_A"
    br_p = scenario_dir / "branched_landmark_t2.csv"
    ex_p = scenario_dir / "exante_oracle_t2_K20.csv"
    if not (br_p.exists() and ex_p.exists()):
        raise FileNotFoundError(f"Benötigte S01_baseline-Caches fehlen: {br_p}, {ex_p}")

    tr_ids, _, te_ids = fb.get_canonical_student_splits(u_a_dir, seed=42)
    df_t2_ora, _, _, _ = fb.build_landmark_dataset(u_a_dir, t0=2, mode="oracle", target="dropout", strict_after_t0=True)
    df_br = pd.read_csv(br_p)
    df_ex = pd.read_csv(ex_p)

    # Zusätzliche beobachtbare S1/S2-Merkmale (Notenschnitt, Fehlversuche, CP) + latente Zustände an t2
    df_all = (
        df_t2_ora
        .merge(df_br[df_br["alive_after_t0"] == 1], on="studierenden_id", how="inner")
        .merge(df_ex[["studierenden_id", "exante_cate_noncomp_h16", "within_var_noncomp_h16"]], on="studierenden_id", how="inner")
    )
    df_te = df_all[df_all["studierenden_id"].isin(te_ids)].sort_values("studierenden_id").reset_index(drop=True)

    # Identifiziere exakte Spaltennamen aus build_landmark_dataset
    gpa_col = next(c for c in ("bisheriger_notenschnitt", "notenschnitt_t0", "gpa_s1s2") if c in df_te.columns)
    fail_col = next(c for c in ("anzahl_fehlversuche", "fehlversuche_t0", "fails_s1s2") if c in df_te.columns)
    cp_col = next(c for c in ("kumulierte_cp", "cp_t0", "cp_s1s2") if c in df_te.columns)
    mot_col = next(c for c in ("hidden_motivation_s1s2", "hidden_motivation", "motivation_initial") if c in df_te.columns)
    soz_col = next(c for c in ("hidden_soziale_integration_s1s2", "hidden_soziale_integration", "hidden_soz_int", "soziale_integration_initial") if c in df_te.columns)

    df_te["gpa_s1s2"] = df_te[gpa_col].astype(float)
    df_te["fails_s1s2"] = df_te[fail_col].astype(float)
    df_te["cp_s1s2"] = df_te[cp_col].astype(float)
    df_te["hidden_motivation"] = df_te[mot_col].astype(float)
    df_te["hidden_soz_int"] = df_te[soz_col].astype(float)
    df_te["g_real"] = (df_te["y_drop_B_branch"].astype(int) - df_te["y_drop_A_branch"].astype(int))
    df_te["admin_score"] = compute_admin_rule_2var_t2(df_te)

    n_test = len(df_te)
    k_budget_10 = max(1, int(round(0.10 * n_test)))
    k_reps = 20

    # Stabile Ränge (1 = höchste Priorität)
    df_te["exante_rank"] = (-df_te["exante_cate_noncomp_h16"]).rank(method="first").astype(int)
    df_te["admin_rule_rank"] = (-df_te["admin_score"]).rank(method="first").astype(int)

    # Kohorten-Struktur des irreduziblen Zufalls
    rescued_mask = df_te["g_real"] == 1
    n_rescued_total = int(rescued_mask.sum())
    n_harmed_total = int((df_te["g_real"] == -1).sum())
    in_exante_top10 = df_te["exante_rank"] <= k_budget_10
    n_rescued_inside_exante_top10 = int((rescued_mask & in_exante_top10).sum())
    n_rescued_outside_exante_top10 = int((rescued_mask & (~in_exante_top10)).sum())
    n_rescued_with_low_exante = int((rescued_mask & (df_te["exante_cate_noncomp_h16"] <= 0.15)).sum())
    n_high_exante_not_rescued = int((in_exante_top10 & (df_te["g_real"] <= 0)).sum())

    # Fall A: Top-10% Ex-ante-Kandidat (hohes erwartetes Potenzial >= 0.40), im Einzelverlauf dennoch g_i = 0 (beide Abbruch)
    cand_a = df_te[(df_te["exante_rank"] <= 50) & (df_te["y_drop_A_branch"] == 1) & (df_te["y_drop_B_branch"] == 1)]
    if cand_a.empty:
        cand_a = df_te[(df_te["exante_rank"] <= k_budget_10) & (df_te["g_real"] == 0)]
    row_a = cand_a.sort_values(["exante_cate_noncomp_h16", "studierenden_id"], ascending=[False, True]).iloc[0]

    # Fall B: Geringes Ex-ante-Potenzial (exante_cate == 0.05, d.h. genau 1 von 20 Zukünften gerettet),
    # liegt weit außerhalb des Ex-ante-Top-10%-Budgets, wird im Referenzlauf aber zufällig gerettet (g_i = +1)
    cand_b = df_te[
        (df_te["g_real"] == 1)
        & (df_te["exante_cate_noncomp_h16"] >= 0.04)
        & (df_te["exante_cate_noncomp_h16"] <= 0.06)
        & (df_te["exante_rank"] > k_budget_10)
    ]
    if cand_b.empty:
        cand_b = df_te[(df_te["g_real"] == 1) & (df_te["exante_rank"] > k_budget_10)].sort_values("exante_cate_noncomp_h16")
    row_b = cand_b.sort_values(["exante_rank", "studierenden_id"], ascending=[False, True]).iloc[0]

    payload = {
        "dgp_version": "5.1",
        "scenario": "S01_baseline",
        "population_seed": 99999,
        "split_seed": 42,
        "endpoint": "y_noncompletion_h16",
        "n_future_replicates_K": k_reps,
        "n_test_students_t2": int(n_test),
        "budget_10pct_slots": int(k_budget_10),
        "cohort_luck_diagnostics": {
            "n_realized_rescued_g_pos1": n_rescued_total,
            "n_realized_harmed_g_neg1": n_harmed_total,
            "n_rescued_captured_by_exante_top10": n_rescued_inside_exante_top10,
            "n_rescued_missed_by_exante_top10": n_rescued_outside_exante_top10,
            "share_rescued_missed_by_exante_top10_pct": round(100.0 * n_rescued_outside_exante_top10 / max(n_rescued_total, 1), 1),
            "n_rescued_with_exante_cate_le_15pct": n_rescued_with_low_exante,
            "share_rescued_with_exante_cate_le_15pct_pct": round(100.0 * n_rescued_with_low_exante / max(n_rescued_total, 1), 1),
            "n_exante_top10_without_realized_rescue": n_high_exante_not_rescued,
            "share_exante_top10_without_realized_rescue_pct": round(100.0 * n_high_exante_not_rescued / max(k_budget_10, 1), 1),
        },
        "case_A_high_exante_realized_miss": _student_record(row_a, k_reps=k_reps, n_test=n_test, k_budget_10=k_budget_10),
        "case_B_low_exante_realized_lucky_rescue": _student_record(row_b, k_reps=k_reps, n_test=n_test, k_budget_10=k_budget_10),
    }

    out_p = PROJECT_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "exante_vs_expost_case_example.json"
    _atomic_write_json(out_p, payload)
    print(f"[OK] Einzelpersonen-Fallbeispiel gespeichert -> {out_p}")
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
