"""
AP 22.7 — Externer Längsschnitt-Realdaten-Anker: Open University Learning Analytics Dataset (OULAD)
====================================================================================================
Kuzilek, Hlosta & Zdrahal (2017), Scientific Data 4:170171 (CC BY 4.0, N = 32.593 Kursbelegungen).

Ergänzt den statischen Semester-2-UCI-Anker (`AP 20.14`) um einen echten longitudinalen
Verlaufsdatensatz mit wöchentlichen Klick- und Prüfungsabgabe-Sequenzen:
  - **Strikt leckagefreier Landmark bei Kurstag 60 (`date <= 60`):**
    Ausschließlich nach Tag 60 noch aktiv eingeschriebene Kursbelegungen (`date_unregistration > 60`
    oder nicht abgemeldet); alle Klicks (`studentVle.csv`) und Abgaben (`studentAssessment.csv`)
    strikt auf `<= 60` Tage begrenzt.
  - **Gruppierte 5-Fold-Kreuzvalidierung nach `id_student` (`StratifiedGroupKFold`):**
    Verhindert Personen-Leckage über Mehrfachbelegungen desselben Studierenden in verschiedenen Modulen.
  - **Direkter Test der DeepSupport-Q1-Hypothese (Tabellenmodelle vs. Sequenzmodell):**
    1. `full_with_scores`: Vollmerkmale inkl. Assessment-Noten (`2-Var.-Regel`, `LogReg`, `HistGBDT`,
       `XGBoost` vs. `PyTorch Weekly GRU` auf 10-Wochen-Sequenzen).
    2. `gradeblind_activity_only`: Ohne Notenpunkte — ausschließlich wöchentliche VLE-Klick- und
       Abgabe-Sequenzen + Stammdaten (`LogReg`, `HistGBDT`, `XGBoost` vs. `PyTorch Weekly GRU`).
  - **Epistemische Grenze:** OULAD enthält keine randomisierten Förderangebote und keine
    kontrafaktischen Gegenwelten; es ankert ausschließlich die Prognose-, Sequenz- und
    Kalibrierungsstufe (Frage 1), nicht die kausalen oder Allokationsbefunde.

Ausgabe:
  - outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json
  - outputs/oulad_real_sequence_anchor/run_manifest.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.metrics_logger import SurvivalEvaluator
from deepsupport.evaluation.table_renderer import read_package_version, write_run_manifest


LANDMARK_DAY = 60
# 10 diskrete Wochen-Bins: Woche -1 (Pre-Course: Tage < 0) + Wochen 0..8 (Tage 0..60)
N_WEEKS = 10


def _ece_10bin(y_true: np.ndarray, y_prob: np.ndarray) -> float:
    y_t = np.asarray(y_true, dtype=float)
    y_p = np.clip(np.asarray(y_prob, dtype=float), 0.0, 1.0)
    edges = np.linspace(0.0, 1.0, 11)
    ece = 0.0
    n = float(len(y_t))
    for i in range(10):
        m = (y_p >= edges[i]) & (y_p <= edges[i + 1] if i == 9 else y_p < edges[i + 1])
        cnt = int(np.sum(m))
        if cnt > 0:
            ece += (cnt / n) * abs(float(np.mean(y_t[m])) - float(np.mean(y_p[m])))
    return round(float(ece), 4)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _find_csv(data_dir: Path, name: str) -> Path:
    direct = data_dir / name
    if direct.exists():
        return direct
    matches = list(data_dir.rglob(name))
    if not matches:
        raise FileNotFoundError(f"OULAD-Datei {name!r} nicht gefunden in {data_dir}")
    return matches[0]


def _load_and_build_landmark_tensors(
    data_dir: Path,
    landmark_day: int = LANDMARK_DAY,
) -> Tuple[pd.DataFrame, np.ndarray, np.ndarray, Dict[str, Any]]:
    """
    Lädt OULAD-Tabellen und konstruiert leckagefrei bis `landmark_day`:
      - `df`: Tabellarisches DataFrame mit IDs, Zielvariablen (`y_noncompletion`, `y_withdrawn`),
              statischen Merkmalen und aggregierten Leistungs-/Klick-Features bis Tag `landmark_day`
      - `seq_full`: `(N, 10, 6)`-Sequenztensor [log1p(clicks), active_days, unique_sites,
                    n_submissions, mean_score_norm, has_score]
      - `seq_blind`: `(N, 10, 4)`-Sequenztensor ohne Noten [log1p(clicks), active_days,
                     unique_sites, n_submissions]
    """
    p_info = _find_csv(data_dir, "studentInfo.csv")
    p_reg = _find_csv(data_dir, "studentRegistration.csv")
    p_ass = _find_csv(data_dir, "assessments.csv")
    p_sass = _find_csv(data_dir, "studentAssessment.csv")
    p_vle = _find_csv(data_dir, "studentVle.csv")

    info = pd.read_csv(p_info)
    reg = pd.read_csv(p_reg)
    ass = pd.read_csv(p_ass)
    sass = pd.read_csv(p_sass)

    total_raw = int(len(info))
    df = info.merge(
        reg[["code_module", "code_presentation", "id_student", "date_registration", "date_unregistration"]],
        on=["code_module", "code_presentation", "id_student"],
        how="left",
    )

    # 4-Zustands-Rohverteilung vor Landmark-Filter
    raw_four_state = {
        str(k): int(v) for k, v in df["final_result"].value_counts().to_dict().items()
    }

    # Landmark-Filter: nur nach Tag `landmark_day` noch aktive Kursbelegungen!
    unreg = pd.to_numeric(df["date_unregistration"], errors="coerce")
    active_mask = unreg.isna() | (unreg > float(landmark_day))
    df = df.loc[active_mask].copy().reset_index(drop=True)
    df["row_idx"] = np.arange(len(df), dtype=np.int32)
    df["y_noncompletion"] = df["final_result"].isin(["Withdrawn", "Fail"]).astype(int)
    df["y_withdrawn"] = (df["final_result"] == "Withdrawn").astype(int)

    key_cols = ["code_module", "code_presentation", "id_student"]
    key_map = df[key_cols + ["row_idx"]]
    n_rows = len(df)

    # --- 1. Assessments bis landmark_day (strikt date_submitted <= landmark_day) ---
    ass_m = sass.merge(
        ass[["id_assessment", "code_module", "code_presentation", "assessment_type", "date", "weight"]],
        on="id_assessment",
        how="left",
    )
    ass_m["date_submitted"] = pd.to_numeric(ass_m["date_submitted"], errors="coerce")
    ass_m["score"] = pd.to_numeric(ass_m["score"], errors="coerce")
    ass_m["due_date"] = pd.to_numeric(ass_m["date"], errors="coerce")
    ass_cut = ass_m.loc[ass_m["date_submitted"].notna() & (ass_m["date_submitted"] <= float(landmark_day))].copy()
    ass_cut = ass_cut.merge(key_map, on=key_cols, how="inner")

    # Wochen-Bin: -1 -> 0 (< 0), 0..7 -> 1..8 (Tage 0..55), 56..60 -> 9
    def _day_to_week_bin(day_arr: np.ndarray) -> np.ndarray:
        w = np.where(day_arr < 0, 0, np.clip((day_arr // 7).astype(np.int32) + 1, 1, N_WEEKS - 1))
        return w.astype(np.int32)

    ass_cut["week_bin"] = _day_to_week_bin(ass_cut["date_submitted"].to_numpy(dtype=float))
    ass_cut["is_fail_40"] = (ass_cut["score"] < 40.0).astype(float)
    ass_cut["submit_delay"] = (ass_cut["date_submitted"] - ass_cut["due_date"]).fillna(0.0)

    # Erwartete fällige Assessments pro (code_module, code_presentation) bis Tag landmark_day
    ass_due_tbl = ass.copy()
    ass_due_tbl["due_date"] = pd.to_numeric(ass_due_tbl["date"], errors="coerce")
    due_cnt = (
        ass_due_tbl.loc[ass_due_tbl["due_date"].notna() & (ass_due_tbl["due_date"] <= float(landmark_day))]
        .groupby(["code_module", "code_presentation"])["id_assessment"]
        .nunique()
        .rename("n_assessments_due_d60")
        .reset_index()
    )
    df = df.merge(due_cnt, on=["code_module", "code_presentation"], how="left")
    df["n_assessments_due_d60"] = df["n_assessments_due_d60"].fillna(0.0)

    # Aggregierte Assessment-Features
    ass_agg = (
        ass_cut.groupby("row_idx")
        .agg(
            n_subm_d60=("id_assessment", "count"),
            mean_score_d60=("score", "mean"),
            min_score_d60=("score", "min"),
            n_fail_d60=("is_fail_40", "sum"),
            mean_delay_d60=("submit_delay", "mean"),
            last_subm_day_d60=("date_submitted", "max"),
        )
        .reset_index()
    )
    df = df.merge(ass_agg, on="row_idx", how="left")
    df["n_subm_d60"] = df["n_subm_d60"].fillna(0.0)
    df["has_any_subm_d60"] = (df["n_subm_d60"] > 0).astype(float)
    df["missing_subm_d60"] = np.maximum(0.0, df["n_assessments_due_d60"] - df["n_subm_d60"])
    df["mean_score_d60"] = df["mean_score_d60"].fillna(0.0)
    df["min_score_d60"] = df["min_score_d60"].fillna(0.0)
    df["n_fail_d60"] = df["n_fail_d60"].fillna(0.0)
    df["mean_delay_d60"] = df["mean_delay_d60"].fillna(0.0)
    df["last_subm_day_d60"] = df["last_subm_day_d60"].fillna(-10.0)

    # --- 2. VLE-Klickstream bis landmark_day (Chunked Lesen wegen ~10,6 Mio. Zeilen!) ---
    seq_clicks = np.zeros((n_rows, N_WEEKS), dtype=np.float32)
    seq_active_days = np.zeros((n_rows, N_WEEKS), dtype=np.float32)
    seq_unique_sites = np.zeros((n_rows, N_WEEKS), dtype=np.float32)

    key_lookup = df.set_index(key_cols)["row_idx"]
    for chunk in pd.read_csv(
        p_vle,
        usecols=["code_module", "code_presentation", "id_student", "id_site", "date", "sum_click"],
        chunksize=500_000,
    ):
        chunk = chunk.loc[chunk["date"] <= landmark_day]
        if chunk.empty:
            continue
        idx_series = pd.MultiIndex.from_frame(chunk[key_cols]).map(key_lookup)
        valid = idx_series.notna()
        if not valid.any():
            continue
        sub = chunk.loc[valid].copy()
        r_idx = idx_series[valid].to_numpy(dtype=np.int32)
        w_bin = _day_to_week_bin(sub["date"].to_numpy(dtype=float))
        clicks = sub["sum_click"].to_numpy(dtype=np.float32)

        np.add.at(seq_clicks, (r_idx, w_bin), clicks)

        # Aktive Tage & eindeutige Materialien pro (row_idx, week_bin) im Chunk (schnelle Näherung / exakt bei Sortierung)
        sub_agg = pd.DataFrame({
            "r": r_idx,
            "w": w_bin,
            "d": sub["date"].to_numpy(dtype=np.int32),
            "s": sub["id_site"].to_numpy(dtype=np.int32),
        })
        g_days = sub_agg.groupby(["r", "w"])["d"].nunique()
        g_sites = sub_agg.groupby(["r", "w"])["s"].nunique()
        rr_d = g_days.index.get_level_values(0).to_numpy()
        ww_d = g_days.index.get_level_values(1).to_numpy()
        np.add.at(seq_active_days, (rr_d, ww_d), g_days.to_numpy(dtype=np.float32))
        np.add.at(seq_unique_sites, (rr_d, ww_d), g_sites.to_numpy(dtype=np.float32))

    # Assessment-Sequenzkanäle pro Woche
    seq_subm = np.zeros((n_rows, N_WEEKS), dtype=np.float32)
    seq_score_sum = np.zeros((n_rows, N_WEEKS), dtype=np.float32)
    seq_score_cnt = np.zeros((n_rows, N_WEEKS), dtype=np.float32)
    if not ass_cut.empty:
        ra = ass_cut["row_idx"].to_numpy(dtype=np.int32)
        wa = ass_cut["week_bin"].to_numpy(dtype=np.int32)
        np.add.at(seq_subm, (ra, wa), 1.0)
        sc_valid = ass_cut["score"].notna().to_numpy()
        if sc_valid.any():
            np.add.at(seq_score_sum, (ra[sc_valid], wa[sc_valid]), ass_cut["score"].to_numpy(dtype=np.float32)[sc_valid] / 100.0)
            np.add.at(seq_score_cnt, (ra[sc_valid], wa[sc_valid]), 1.0)

    seq_score_mean = np.where(seq_score_cnt > 0, seq_score_sum / np.maximum(seq_score_cnt, 1.0), 0.0).astype(np.float32)
    seq_has_score = (seq_score_cnt > 0).astype(np.float32)

    # Flache VLE-Zusammenfassungen für Tabellenmodelle (gleicher Informationshorizont bis Tag 60!)
    df["total_clicks_d60"] = np.log1p(seq_clicks.sum(axis=1))
    df["clicks_first_half_d60"] = np.log1p(seq_clicks[:, :5].sum(axis=1))
    df["clicks_second_half_d60"] = np.log1p(seq_clicks[:, 5:].sum(axis=1))
    df["clicks_trend_d60"] = df["clicks_second_half_d60"] - df["clicks_first_half_d60"]
    df["active_weeks_d60"] = (seq_clicks > 0).sum(axis=1).astype(float)
    df["total_active_days_d60"] = seq_active_days.sum(axis=1)
    df["total_unique_sites_d60"] = np.log1p(seq_unique_sites.sum(axis=1))
    df["last_week_clicks_d60"] = np.log1p(seq_clicks[:, -1])
    df["date_registration"] = pd.to_numeric(df["date_registration"], errors="coerce").fillna(-30.0)

    seq_full = np.stack(
        [
            np.log1p(seq_clicks),
            np.minimum(seq_active_days, 7.0) / 7.0,
            np.log1p(seq_unique_sites),
            seq_subm,
            seq_score_mean,
            seq_has_score,
        ],
        axis=-1,
    ).astype(np.float32)

    seq_blind = np.stack(
        [
            np.log1p(seq_clicks),
            np.minimum(seq_active_days, 7.0) / 7.0,
            np.log1p(seq_unique_sites),
            seq_subm,
        ],
        axis=-1,
    ).astype(np.float32)

    meta = {
        "total_raw_enrollments": total_raw,
        "landmark_active_enrollments": n_rows,
        "unique_students_landmark": int(df["id_student"].nunique()),
        "landmark_day": int(landmark_day),
        "raw_four_state_distribution": raw_four_state,
        "landmark_four_state_distribution": {
            str(k): int(v) for k, v in df["final_result"].value_counts().to_dict().items()
        },
        "noncompletion_rate_pct": round(100.0 * float(df["y_noncompletion"].mean()), 2),
        "withdrawn_rate_pct": round(100.0 * float(df["y_withdrawn"].mean()), 2),
        "studentInfo_sha256": _sha256_file(p_info),
    }
    return df, seq_full, seq_blind, meta


def _train_pytorch_weekly_gru_fold(
    seq_tr: np.ndarray,
    stat_tr: np.ndarray,
    y_tr: np.ndarray,
    seq_va: np.ndarray,
    stat_va: np.ndarray,
    *,
    epochs: int = 12,
    batch_size: int = 256,
    seed: int = 42,
) -> np.ndarray:
    """Kompaktes, sauber regularisiertes PyTorch 2-Layer-GRU + Static Fusion für OULAD."""
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, TensorDataset

    torch.manual_seed(seed)
    np.random.seed(seed)

    class WeeklyGRU(nn.Module):
        def __init__(self, seq_dim: int, stat_dim: int, hidden: int = 48):
            super().__init__()
            self.gru = nn.GRU(seq_dim, hidden, num_layers=2, batch_first=True, dropout=0.2)
            self.head = nn.Sequential(
                nn.Linear(hidden + stat_dim, 48),
                nn.LayerNorm(48),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(48, 1),
            )

        def forward(self, x_seq, x_stat):
            out, _ = self.gru(x_seq)
            h_last = out[:, -1, :]
            return self.head(torch.cat([h_last, x_stat], dim=-1)).squeeze(-1)

    # Fold-interne Normierung der Sequenzkanäle
    mu = seq_tr.mean(axis=(0, 1), keepdims=True)
    sd = seq_tr.std(axis=(0, 1), keepdims=True) + 1e-6
    s_tr = ((seq_tr - mu) / sd).astype(np.float32)
    s_va = ((seq_va - mu) / sd).astype(np.float32)

    # 90/10 innerer Early-Stopping-Split innerhalb des Trainingsfolds
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(y_tr))
    n_iv = max(1, int(round(0.10 * len(y_tr))))
    iv_idx, it_idx = perm[:n_iv], perm[n_iv:]

    model = WeeklyGRU(s_tr.shape[2], stat_tr.shape[1], hidden=48)
    opt = torch.optim.AdamW(model.parameters(), lr=2.5e-3, weight_decay=1e-4)
    crit = nn.BCEWithLogitsLoss()

    ds_tr = TensorDataset(
        torch.from_numpy(s_tr[it_idx]),
        torch.from_numpy(stat_tr[it_idx].astype(np.float32)),
        torch.from_numpy(y_tr[it_idx].astype(np.float32)),
    )
    dl_tr = DataLoader(ds_tr, batch_size=batch_size, shuffle=True)

    x_iv_s = torch.from_numpy(s_tr[iv_idx])
    x_iv_st = torch.from_numpy(stat_tr[iv_idx].astype(np.float32))
    y_iv_t = torch.from_numpy(y_tr[iv_idx].astype(np.float32))

    best_loss = float("inf")
    best_state = None
    for _ in range(epochs):
        model.train()
        for bx_s, bx_st, by in dl_tr:
            opt.zero_grad()
            loss = crit(model(bx_s, bx_st), by)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 2.0)
            opt.step()
        model.eval()
        with torch.no_grad():
            vl = float(crit(model(x_iv_s, x_iv_st), y_iv_t).item())
        if vl < best_loss:
            best_loss = vl
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        logits = model(torch.from_numpy(s_va), torch.from_numpy(stat_va.astype(np.float32)))
        probs = torch.sigmoid(logits).cpu().numpy()
    return np.asarray(probs, dtype=float)


def _evaluate_oof(y_true: np.ndarray, y_prob: np.ndarray, name: str, scope: str, train_s: float, out_dir: Path) -> Dict[str, Any]:
    ev = SurvivalEvaluator(
        base_dir=out_dir,
        model_name=f"oulad_{name}",
        mode=scope,
        temporal="d60_landmark",
        label_pos="NonCompletion",
        label_neg="Completion",
    )
    res = ev.evaluate_and_log(y_true=y_true, y_prob=y_prob, fit_time_s=train_s)
    ece = _ece_10bin(y_true, y_prob)
    # Top-10-% Präzision
    k10 = max(1, int(round(0.10 * len(y_true))))
    top10_idx = np.argsort(-y_prob)[:k10]
    prec10 = round(100.0 * float(np.mean(y_true[top10_idx])), 2)
    return {
        "roc_auc": round(float(res["roc_auc"]), 4),
        "pr_auc_noncompletion": round(float(res["pr_auc_class_1"]), 4),
        "pr_auc_completion": round(float(res["pr_auc_class_0"]), 4),
        "prevalence_pi0": round(float(np.mean(y_true)), 4),
        "brier_score": round(float(res["brier_score"]), 4),
        "brier_skill_score": round(float(res["brier_skill_score"]), 4),
        "ece_10bin": ece,
        "top10pct_precision_pct": prec10,
        "elapsed_s": round(train_s, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="AP 22.7 OULAD Real Longitudinal Sequence Anchor")
    parser.add_argument("--data_dir", type=str, default="data/oulad")
    parser.add_argument("--out_dir", type=str, default="outputs/oulad_real_sequence_anchor")
    parser.add_argument("--n_folds", type=int, default=5)
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    t_all = time.time()
    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = REPO_ROOT / data_dir
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO_ROOT / out_dir
    (out_dir / "metrics").mkdir(parents=True, exist_ok=True)

    print(f"[OULAD] Lade & baue Landmark-Tensoren (Tag <= {LANDMARK_DAY}) aus {data_dir} ...", flush=True)
    df, seq_full, seq_blind, meta = _load_and_build_landmark_tensors(data_dir, landmark_day=LANDMARK_DAY)
    print(
        f"[OULAD] Landmark-Kohorte: N = {meta['landmark_active_enrollments']:,} "
        f"({meta['unique_students_landmark']:,} eindeutige Studierende, "
        f"Nicht-Abschluss = {meta['noncompletion_rate_pct']} %)",
        flush=True,
    )

    cat_cols = [
        "code_module", "code_presentation", "gender", "region",
        "highest_education", "imd_band", "age_band", "disability",
    ]
    for c in cat_cols:
        df[c] = df[c].fillna("Unknown").astype(str)

    static_num_cols = ["num_of_prev_attempts", "studied_credits", "date_registration"]
    vle_num_cols = [
        "total_clicks_d60", "clicks_first_half_d60", "clicks_second_half_d60",
        "clicks_trend_d60", "active_weeks_d60", "total_active_days_d60",
        "total_unique_sites_d60", "last_week_clicks_d60",
        "n_assessments_due_d60", "n_subm_d60", "has_any_subm_d60", "missing_subm_d60",
        "mean_delay_d60", "last_subm_day_d60",
    ]
    score_num_cols = ["mean_score_d60", "min_score_d60", "n_fail_d60"]

    y = df["y_noncompletion"].to_numpy(dtype=int)
    groups = df["id_student"].to_numpy()
    sgkf = StratifiedGroupKFold(n_splits=int(args.n_folds), shuffle=True, random_state=int(args.seed))
    folds = list(sgkf.split(df, y, groups))

    # Prüfe, ob PyTorch verfügbar ist
    has_torch = True
    try:
        import torch  # noqa: F401
    except Exception:
        has_torch = False

    scopes_cfg = [
        ("full_with_scores", static_num_cols + vle_num_cols + score_num_cols, seq_full, True),
        ("gradeblind_activity_only", static_num_cols + vle_num_cols, seq_blind, False),
    ]

    results_by_scope: Dict[str, Any] = {}
    for scope_name, num_cols, seq_arr, include_2var in scopes_cfg:
        print(f"\n[OULAD] Scope: {scope_name} ({len(num_cols)} num + {len(cat_cols)} cat, seq={seq_arr.shape[1:]})", flush=True)
        model_names = (["admin_rule_2var"] if include_2var else []) + ["logistic_regression", "hist_gbdt", "xgboost"]
        if has_torch:
            model_names.append("pytorch_weekly_gru")
        oof_preds = {m: np.zeros(len(df), dtype=float) for m in model_names}
        timings = {m: 0.0 for m in model_names}

        for fi, (tr_idx, va_idx) in enumerate(folds):
            X_tr_df = df.iloc[tr_idx][cat_cols + num_cols]
            X_va_df = df.iloc[va_idx][cat_cols + num_cols]
            y_tr = y[tr_idx]

            # 0. Einfache 2-Variablen-Regel (nur fehlende Abgaben + Durchschnittsnote bis Tag 60)
            if include_2var:
                t0 = time.time()
                r_tr = df.iloc[tr_idx][["mean_score_d60", "missing_subm_d60"]].to_numpy(dtype=float)
                r_va = df.iloc[va_idx][["mean_score_d60", "missing_subm_d60"]].to_numpy(dtype=float)
                pipe_2v = Pipeline([("sc", StandardScaler()), ("lr", LogisticRegression(max_iter=500))])
                pipe_2v.fit(r_tr, y_tr)
                oof_preds["admin_rule_2var"][va_idx] = pipe_2v.predict_proba(r_va)[:, 1]
                timings["admin_rule_2var"] += time.time() - t0

            # Preprocessor für statische + tabellarische Features
            pre = ColumnTransformer([
                ("num", StandardScaler(), num_cols),
                ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
            ])
            X_tr_m = pre.fit_transform(X_tr_df)
            X_va_m = pre.transform(X_va_df)

            # 1. Logistische Regression
            t0 = time.time()
            lr = LogisticRegression(max_iter=500, C=1.0)
            lr.fit(X_tr_m, y_tr)
            oof_preds["logistic_regression"][va_idx] = lr.predict_proba(X_va_m)[:, 1]
            timings["logistic_regression"] += time.time() - t0

            # 2. HistGBDT
            t0 = time.time()
            hgb = HistGradientBoostingClassifier(max_iter=180, max_depth=5, learning_rate=0.06, random_state=args.seed + fi)
            hgb.fit(X_tr_m, y_tr)
            oof_preds["hist_gbdt"][va_idx] = hgb.predict_proba(X_va_m)[:, 1]
            timings["hist_gbdt"] += time.time() - t0

            # 3. XGBoost
            t0 = time.time()
            xgb = XGBClassifier(
                n_estimators=220, max_depth=5, learning_rate=0.05,
                subsample=0.85, colsample_bytree=0.85,
                eval_metric="logloss", random_state=args.seed + fi, n_jobs=4,
            )
            xgb.fit(X_tr_m, y_tr)
            oof_preds["xgboost"][va_idx] = xgb.predict_proba(X_va_m)[:, 1]
            timings["xgboost"] += time.time() - t0

            # 4. PyTorch Weekly GRU (statische Features + 10-Wochen-Sequenz)
            if has_torch:
                t0 = time.time()
                pre_stat = ColumnTransformer([
                    ("num", StandardScaler(), static_num_cols),
                    ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
                ])
                S_tr = pre_stat.fit_transform(df.iloc[tr_idx][cat_cols + static_num_cols])
                S_va = pre_stat.transform(df.iloc[va_idx][cat_cols + static_num_cols])
                oof_preds["pytorch_weekly_gru"][va_idx] = _train_pytorch_weekly_gru_fold(
                    seq_arr[tr_idx], S_tr, y_tr, seq_arr[va_idx], S_va,
                    epochs=int(args.epochs), seed=int(args.seed) + 100 * fi,
                )
                timings["pytorch_weekly_gru"] += time.time() - t0

        scope_out: Dict[str, Any] = {}
        for m in model_names:
            scope_out[m] = _evaluate_oof(y, oof_preds[m], m, scope_name, timings[m], out_dir)
            print(
                f"  - {m:22s}: ROC-AUC={scope_out[m]['roc_auc']:.4f} | "
                f"PR-AUC={scope_out[m]['pr_auc_noncompletion']:.4f} | "
                f"BSS={scope_out[m]['brier_skill_score']:.4f} | ECE={scope_out[m]['ece_10bin']:.4f}",
                flush=True,
            )
        if has_torch:
            scope_out["delta_gru_minus_xgb_roc_auc"] = round(
                scope_out["pytorch_weekly_gru"]["roc_auc"] - scope_out["xgboost"]["roc_auc"], 4
            )
            scope_out["delta_gru_minus_xgb_bss"] = round(
                scope_out["pytorch_weekly_gru"]["brier_skill_score"] - scope_out["xgboost"]["brier_skill_score"], 4
            )
        results_by_scope[scope_name] = scope_out

    payload = {
        "schema_version": "1.0",
        "package_version": read_package_version(REPO_ROOT),
        "dataset": {
            "name": "Open University Learning Analytics Dataset (OULAD)",
            "citation": "Kuzilek, Hlosta & Zdrahal (2017), Scientific Data 4:170171",
            "license": "CC BY 4.0",
            "cv_scheme": f"{int(args.n_folds)}-Fold StratifiedGroupKFold (gruppiert nach id_student, Landmark Tag <= {LANDMARK_DAY})",
            "epistemic_scope": "Ankert ausschließlich Prognose-, Sequenz- und Kalibrierungsfragen (Q1) auf realen Längsschnittdaten; enthält keine Förderangebote oder Potential Outcomes.",
            **meta,
        },
        "scopes": results_by_scope,
        "elapsed_seconds": round(time.time() - t_all, 2),
    }

    out_json = out_dir / "metrics" / "oulad_real_sequence_summary.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    write_run_manifest(
        out_dir,
        run_id="ap22_7_oulad_real_sequence_anchor",
        dgp_version="real_data_oulad_cc_by_4",
        config=CONFIG,
        population_seed=int(args.seed),
        split_seed=int(args.seed),
        n_students=int(meta["landmark_active_enrollments"]),
        data_dir="data/oulad",
        project_root=REPO_ROOT,
        extra={"landmark_day": LANDMARK_DAY, "n_folds": int(args.n_folds), "epochs": int(args.epochs)},
    )
    print(f"\n[OK] OULAD-Längsschnitt-Anker gespeichert: {out_json} ({payload['elapsed_seconds']}s)", flush=True)


if __name__ == "__main__":
    main()
