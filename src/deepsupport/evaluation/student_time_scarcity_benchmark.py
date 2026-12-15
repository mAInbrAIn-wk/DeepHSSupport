"""
AP 17 (Release v5.11.0) — Studierendenzeit als knappe Ressource:
Modulabwurf-Anatomie, Ex-ante-Vorhersagbarkeit von Nutzen vs. Zeitueberlastungs-Schaden
(`realistic`/DSGVO vs. `standard` vs. `oracle`) und proaktive Empfehlungs-Policies bei offenem Zugang
=====================================================================================================
Untersucht im synthetischen Simulator (DGP V5.1) die Perspektive knapper Studierendenzeit:

  1. AP 17.2 — Kontrafaktische Schaden-Nutzen- & Modulabwurf-Anatomie (`N = 50.000`, `Seed = 99999`):
     Vergleicht `Welt A` (freiwilliger Vollzugang), `Welt B` (kein Support), `Welt B_t2`
     (Verzweigung nach Sem. 2), `Welt F` (nur `30 h` fachlich) und `Welt G` (nur `10 h` ueberfachlich)
     entlang der Erwerbstaetigkeits-Verteilung (`0 h`, `1-14 h`, `15-24 h`, `>= 25 h/Woche`).

  2. AP 17.3 — Ex-ante-Vorhersagbarkeit von Rettung, Zeitueberlastungs-Schaden und Modulabwurf
     am Entscheidungspunkt Ende Semester 2 (`t0 = 2`, `K = 20` unabhaengige Zukunftsreplikate):
     Vergleicht drei Informationsregime auf identischem kanonischem 70/15/15-Studierenden-Split:
       - `realistic` (DSGVO / reine Pruefungsamtsdaten OHNE `erwerbstaetigkeit_std`,
         `migrationshintergrund`, `erstakademiker`, `psych_supp`)
       - `standard`  (mit bekannter `erwerbstaetigkeit_std` & Soziodemografie, ohne `hidden_*`)
       - `oracle`    (inkl. latentem `hidden_zeit_puffer`, `hidden_motivation`,
         `hidden_soziale_integration`, `hidden_erwartete_note`, `hidden_overload`)
     Alle binaeren und stetigen Modelle werden ueber die standardisierten OOP-Evaluatoren
     (`SurvivalEvaluator` inkl. PR-AUC fuer y=1 UND y=0 + pi_0, sowie `RegressionEvaluator`) ausgewertet;
     zusaetzlich wird auch die Auswirkung von `realistic` vs. `standard` bei knapper 10-%-Platzvergabe geprueft.

  3. AP 17.4 — Proaktive Empfehlungs-Policies (Encouragement-Nudges `+20 pp` in Sem. 3-4)
     bei offenem Angebotszugang ohne Platzdeckelung (`R = 20` Seeds à `N = 20.000`, Seeds `78000..78019`):
       - `open_access_no_nudge`              : Offenes Angebot ohne aktive Empfehlungsnachrichten
       - `blanket_fachlich_nudge`            : Pauschale Empfehlung des `30 h`-Fachtutoriums an alle Aktiven
       - `risk_top20_fachlich_nudge`         : `30 h`-Fachtutoriums-Empfehlung an Top-20-% nach Abbruchrisiko
       - `harm_aware_fachlich_realistic`     : DSGVO-konforme `30 h`-Fachempfehlung (nur Pruefungsamtsdaten,
                                               nutzt unverschuldetes CP-Defizit als Proxy fuer Zeitknappheit)
       - `harm_aware_fachlich_standard`      : Zeitbewusste `30 h`-Fachempfehlung mit bekannter Erwerbsstundenzahl
       - `time_aware_channel_routing`        : Sensitivitaetsvariante: `30 h` fachlich bei freiem Zeitkonto,
                                               zeitarme `10 h`-Beratung (`ueberfachlich`) bei Zeitknappheit
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import copy
import json
import os
from pathlib import Path
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from deepsupport.data_engine.config import CONFIG, STUDIENGAENGE, validate_sim_config_keys
from deepsupport.data_engine.feature_builder import HZB_ORDINAL_MAP, STUDIENGAENGE_LIST
from deepsupport.evaluation.alignment import assert_aligned_student_ids, assert_unique_student_ids
from deepsupport.evaluation.metrics_logger import RegressionEvaluator, SurvivalEvaluator
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    read_package_version,
    resolve_repo_root,
    write_run_manifest,
)
from deepsupport.simulation.engine import generiere_stammdaten, generiere_studierende, simuliere_verlaeufe
from deepsupport.simulation.export import derive_three_state_endpoints


REPO_ROOT = resolve_repo_root(__file__)
AP17_MULTISEED_BASE: int = 78000
NUDGE_BOOST_PP: float = 0.20
NUDGE_TARGET_SEMS: Tuple[int, ...] = (3, 4)

_SG_NAME_BY_ID: Dict[str, str] = {sg["studiengang_id"]: sg["name"] for sg in STUDIENGAENGE}
_SG_CP_PER_SEM_BY_ID: Dict[str, float] = {
    sg["studiengang_id"]: float(sg["cp_gesamt"]) / float(sg["regelstudienzeit"])
    for sg in STUDIENGAENGE
}


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _summ(vals: List[float], decimals: int = 3) -> Dict[str, Any]:
    arr = np.asarray(vals, dtype=float)
    if len(arr) == 0:
        return {
            "mean": None,
            "sd": None,
            "p2_5": None,
            "p97_5": None,
            "ci95_mean": None,
            "share_gt_0_pct": None,
            "n": 0,
        }
    mean_v = float(np.mean(arr))
    sd_v = float(np.std(arr, ddof=1)) if len(arr) > 1 else None
    se_v = (sd_v / float(np.sqrt(len(arr)))) if sd_v is not None else None
    return {
        "mean": round(mean_v, decimals),
        "sd": round(sd_v, decimals) if sd_v is not None else None,
        "p2_5": round(float(np.percentile(arr, 2.5)), decimals),
        "p97_5": round(float(np.percentile(arr, 97.5)), decimals),
        "ci95_mean": (
            [round(mean_v - 1.96 * se_v, decimals), round(mean_v + 1.96 * se_v, decimals)]
            if se_v is not None
            else None
        ),
        "share_gt_0_pct": round(100.0 * float(np.mean(arr > 0.0)), 1),
        "n": int(len(arr)),
    }


def _simulate_world_student_table(
    cfg_base: Dict[str, Any],
    population_seed: int,
    *,
    block_fach: bool = False,
    block_uebf: bool = False,
    block_psych: bool = False,
    block_after_fachsem: Optional[int] = None,
    post_t0_salt: int = 0,
    post_t0_after: int = 2,
    encouragement_nudge: Optional[Dict[str, Any]] = None,
    t0_landmark: int = 2,
) -> pd.DataFrame:
    """
    Simuliert eine synchronisierte Parallelwelt im Speicher und extrahiert sowohl
    Gesamt-Outcomes (H16) als auch strikt prae-t0 (Sem. 1..t0) und post-t0 (Sem. > t0)
    Zeitbudget-, Modulabwurf- und Pruefungsmerkmale.
    """
    cfg_run = copy.deepcopy(cfg_base)
    cfg_run["log_every_n_studis"] = max(1000000, int(cfg_run["n_studierende"]) + 1)
    if block_after_fachsem is not None:
        cfg_run["block_support_after_fachsem"] = int(block_after_fachsem)
    if post_t0_salt != 0:
        cfg_run["post_t0_replicate_salt"] = int(post_t0_salt)
        cfg_run["post_t0_replicate_after_fachsem"] = int(post_t0_after)
    if encouragement_nudge is not None:
        cfg_run["encouragement_nudge"] = encouragement_nudge
    validate_sim_config_keys(cfg_run)

    stammdaten = generiere_stammdaten(cfg_run)
    support_df = stammdaten["support_angebote_df"]
    modul_cp_map = stammdaten["module_df"].set_index("modul_id")["cp"].to_dict()
    supp_typ_map = support_df.set_index("angebot_id")["typ"].to_dict()
    supp_cost_map = support_df.set_index("angebot_id")["kosten_h"].to_dict()

    drop_types: List[str] = []
    if block_fach:
        drop_types.append("fachlich")
    if block_uebf:
        drop_types.append("ueberfachlich")
    if block_psych:
        drop_types.append("psychosozial")
    if drop_types:
        stammdaten["support_angebote_df"] = support_df[~support_df["typ"].isin(drop_types)]

    rng_init = np.random.default_rng(int(population_seed))
    studierende = generiere_studierende(stammdaten, rng_init, cfg=cfg_run)
    rng_sim = np.random.default_rng(int(population_seed) + 100)
    simuliere_verlaeufe(studierende, stammdaten, rng_sim, cfg=cfg_run, population_seed=int(population_seed))

    rows: List[Dict[str, Any]] = []
    for s in studierende:
        status = (
            "abgeschlossen"
            if s.abschluss_erreicht
            else ("exmatrikuliert" if s.exmatrikuliert else ("abgebrochen" if s.abgebrochen else "zeitueberschreitung"))
        )
        dur = int(s.einschreibungen[-1]["fachsemester"]) if s.einschreibungen else 0
        sem_id_to_fsem = {e["semester_id"]: int(e["fachsemester"]) for e in s.einschreibungen}

        mod_drop_pre = 0
        mod_drop_post = 0
        supp_h_pre = 0.0
        supp_h_post = 0.0
        ovl_h_pre_sum = 0.0
        ovl_sem_post = 0
        for e in s.einschreibungen:
            fs = int(e["fachsemester"])
            md = int(e.get("modules_dropped_sem", 0))
            sh = float(e.get("support_hours_sem", 0.0))
            oh = float(e.get("overload_h_sem", 0.0))
            if fs <= t0_landmark:
                mod_drop_pre += md
                supp_h_pre += sh
                ovl_h_pre_sum += oh
            else:
                mod_drop_post += md
                supp_h_post += sh
                if oh > 0.0:
                    ovl_sem_post += 1

        cp_pre = 0.0
        fails_pre = 0
        exams_pre = 0
        notes_pre: List[float] = []
        hid_mot_pre: List[float] = []
        hid_soz_pre: List[float] = []
        hid_en_pre: List[float] = []
        hid_ovl_pre: List[float] = []

        for p in s.pruefungen:
            fs = sem_id_to_fsem.get(p.semester_id, 999)
            if fs <= t0_landmark:
                exams_pre += 1
                notes_pre.append(float(p.note))
                if p.bestanden:
                    cp_pre += float(modul_cp_map.get(p.modul_id, 0.0))
                else:
                    fails_pre += 1
                if p.hidden_motivation is not None:
                    hid_mot_pre.append(float(p.hidden_motivation))
                if p.hidden_soziale_integration is not None:
                    hid_soz_pre.append(float(p.hidden_soziale_integration))
                if p.hidden_erwartete_note is not None:
                    hid_en_pre.append(float(p.hidden_erwartete_note))
                if p.hidden_overload is not None:
                    hid_ovl_pre.append(float(p.hidden_overload))

        fach_pre = 0
        uebf_pre = 0
        psych_pre = 0
        treat_s3_any = 0
        treat_s3_fach = 0
        fach_post = 0
        uebf_post = 0
        for st in s.support_teilnahmen:
            fs = sem_id_to_fsem.get(st["semester_id"], 999)
            tp = supp_typ_map.get(st["angebot_id"], "")
            if fs <= t0_landmark:
                if tp == "fachlich":
                    fach_pre += 1
                elif tp == "ueberfachlich":
                    uebf_pre += 1
                elif tp == "psychosozial":
                    psych_pre += 1
            else:
                if fs == t0_landmark + 1:
                    treat_s3_any = 1
                    if tp == "fachlich":
                        treat_s3_fach = 1
                if tp == "fachlich":
                    fach_post += 1
                elif tp == "ueberfachlich":
                    uebf_post += 1

        cp_soll_pre = float(t0_landmark) * _SG_CP_PER_SEM_BY_ID[s.studiengang_id]
        cp_rueck_pre = max(0.0, cp_soll_pre - cp_pre)
        stg_name = _SG_NAME_BY_ID[s.studiengang_id]

        row: Dict[str, Any] = {
            "studierenden_id": s.studierenden_id,
            "studiengang_id": s.studiengang_id,
            "stg_name": stg_name,
            "status": status,
            "studiendauer_semester": dur,
            "alive_after_t0": int(dur > t0_landmark),
            "hzb_note": float(s.hzb_note),
            "hzb_typ_ord": float(HZB_ORDINAL_MAP.get(s.hzb_typ, 3.0)),
            "migrationshintergrund": float(s.migrationshintergrund),
            "erstakademiker": float(s.erstakademiker),
            "erwerbstaetigkeit_std": float(s.erwerbstaetigkeit_std),
            "hidden_zeit_puffer": float(s.hidden_zeit_puffer),
            "cp_s1s2": float(cp_pre),
            "cp_rueckstand_s1s2": float(cp_rueck_pre),
            "exams_attempted_s1s2": float(exams_pre),
            "fails_s1s2": float(fails_pre),
            "gpa_s1s2": float(np.mean(notes_pre)) if notes_pre else 3.0,
            "fach_supp_s1s2": float(fach_pre),
            "uebf_supp_s1s2": float(uebf_pre),
            "psych_supp_s1s2": float(psych_pre),
            "treat_s3_any": int(treat_s3_any),
            "treat_s3_fach": int(treat_s3_fach),
            "fach_supp_post_t2": int(fach_post),
            "uebf_supp_post_t2": int(uebf_post),
            "hidden_motivation_s1s2": float(np.mean(hid_mot_pre)) if hid_mot_pre else float(s.motivation_initial),
            "hidden_soziale_integration_s1s2": float(np.mean(hid_soz_pre)) if hid_soz_pre else float(s.soziale_integration_initial),
            "hidden_erwartete_note_s1s2": float(np.mean(hid_en_pre)) if hid_en_pre else float(s.erwartete_note_initial),
            "hidden_overload_s1s2": float(np.mean(hid_ovl_pre)) if hid_ovl_pre else 0.0,
            "modules_dropped_total": int(s.stat_modules_dropped),
            "modules_dropped_pre_t2": int(mod_drop_pre),
            "modules_dropped_post_t2": int(mod_drop_post),
            "overload_semesters_total": int(s.stat_overload_semesters),
            "overload_semesters_post_t2": int(ovl_sem_post),
            "support_hours_total": round(float(s.stat_support_hours_total), 1),
            "support_hours_post_t2": round(float(supp_h_post), 1),
            "max_semester_overload_h": round(float(s.stat_max_overload_h), 1),
        }
        for s_nm in STUDIENGAENGE_LIST:
            row[f"stg_{s_nm.replace(' ', '_')}"] = 1.0 if stg_name == s_nm else 0.0
        rows.append(row)

    df = pd.DataFrame(rows).sort_values("studierenden_id").reset_index(drop=True)
    ep = derive_three_state_endpoints(df["status"], max_sem=int(cfg_base.get("max_simulations_semester", 16)))
    for col in ep.columns:
        df[col] = ep[col].values
    assert_unique_student_ids(df, "student_time_world_table")
    return df


def _replicate_branch_worker(args: Tuple[Dict[str, Any], int, int]) -> Dict[str, np.ndarray]:
    """Worker fuer ein einzelnes Post-t0-Replikatpaar (Welt A_>2 vs. Welt B_t2) mit Salt >= 1."""
    os.environ["OMP_NUM_THREADS"] = "1"
    cfg_base, pop_seed, rep_salt = args
    df_a = _simulate_world_student_table(cfg_base, pop_seed, post_t0_salt=rep_salt, post_t0_after=2)
    df_b = _simulate_world_student_table(
        cfg_base,
        pop_seed,
        block_after_fachsem=2,
        post_t0_salt=rep_salt,
        post_t0_after=2,
    )
    assert_aligned_student_ids(df_a, df_b, f"rep{rep_salt}_A", f"rep{rep_salt}_B_t2")
    ya = df_a["y_noncompletion_h16"].to_numpy(dtype=np.int8)
    yb = df_b["y_noncompletion_h16"].to_numpy(dtype=np.int8)
    ma = df_a["modules_dropped_post_t2"].to_numpy(dtype=np.int16)
    mb = df_b["modules_dropped_post_t2"].to_numpy(dtype=np.int16)
    return {
        "rescued": ((yb == 1) & (ya == 0)).astype(np.float32),
        "harmed": ((yb == 0) & (ya == 1)).astype(np.float32),
        "delta_mod_drop": (ma - mb).astype(np.float32),
        "extra_mod_drop_bin": (ma > mb).astype(np.float32),
    }


def get_feature_columns_by_mode(mode: str) -> List[str]:
    """
    Liefert die exakt geschichteten Landmark-Features (t0 = 2) fuer die 3 Informationsregime:
      - `realistic` : Reine DSGVO-Pruefungsamtsdaten (OHNE `erwerbstaetigkeit_std`,
                      `migrationshintergrund`, `erstakademiker`, `psych_supp_s1s2`)
      - `standard`  : Mit Selbstauskunft `erwerbstaetigkeit_std` & Soziodemografie (ohne `hidden_*`)
      - `oracle`    : Inkl. latentem `hidden_zeit_puffer` und allen `hidden_*`-Zustaenden
    """
    stg_cols = [f"stg_{s.replace(' ', '_')}" for s in STUDIENGAENGE_LIST]
    # Reine Verwaltungsmerkmale (in jedem Pruefungsamt vorhanden):
    base_admin = [
        "hzb_note",
        "hzb_typ_ord",
        *stg_cols,
        "cp_s1s2",
        "cp_rueckstand_s1s2",
        "exams_attempted_s1s2",
        "fails_s1s2",
        "gpa_s1s2",
        "fach_supp_s1s2",
        "uebf_supp_s1s2",
    ]
    if mode == "realistic":
        return base_admin
    std_cols = [
        *base_admin,
        "migrationshintergrund",
        "erstakademiker",
        "erwerbstaetigkeit_std",
        "psych_supp_s1s2",
    ]
    if mode == "standard":
        return std_cols
    if mode == "oracle":
        return [
            *std_cols,
            "hidden_motivation_s1s2",
            "hidden_soziale_integration_s1s2",
            "hidden_erwartete_note_s1s2",
            "hidden_overload_s1s2",
            "hidden_zeit_puffer",
        ]
    raise ValueError(f"Unbekannter Feature-Modus: {mode!r}")


def _canonical_split_indices(student_ids: np.ndarray, seed: int = 42) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Kanonischer 70/15/15-Studierenden-Split (identische Logik wie feature_builder.get_canonical_student_splits)."""
    from sklearn.model_selection import train_test_split

    uniq = np.sort(np.unique(student_ids))
    tr_ids, tmp_ids = train_test_split(uniq, test_size=0.30, random_state=seed)
    va_ids, te_ids = train_test_split(tmp_ids, test_size=0.50, random_state=seed)
    tr_idx = np.where(np.isin(student_ids, tr_ids))[0]
    va_idx = np.where(np.isin(student_ids, va_ids))[0]
    te_idx = np.where(np.isin(student_ids, te_ids))[0]
    return tr_idx, va_idx, te_idx


def compute_counterfactual_time_anatomy(
    df_a: pd.DataFrame,
    df_b: pd.DataFrame,
    df_bt2: pd.DataFrame,
    df_f: pd.DataFrame,
    df_g: pd.DataFrame,
) -> Dict[str, Any]:
    """AP 17.2: Kontrafaktische Anatomie von Zeitknappheit, Modulabwurf, Rettung & Schaden."""
    for tag, d in (("B", df_b), ("B_t2", df_bt2), ("F", df_f), ("G", df_g)):
        assert_aligned_student_ids(df_a, d, "A", tag)

    ya = df_a["y_noncompletion_h16"].to_numpy()
    yb = df_b["y_noncompletion_h16"].to_numpy()
    erw = df_a["erwerbstaetigkeit_std"].to_numpy()

    brackets = [
        ("erwerb_0h", "Keine Erwerbstätigkeit (`0 h/Woche`)", erw == 0),
        ("erwerb_1_14h", "Geringe Erwerbstätigkeit (`1–14 h/Woche`)", (erw >= 1) & (erw <= 14)),
        ("erwerb_15_24h", "Mittlere Erwerbstätigkeit (`15–24 h/Woche`)", (erw >= 15) & (erw <= 24)),
        ("erwerb_ge_25h", "Hohe Erwerbstätigkeit (`>= 25 h/Woche`)", erw >= 25),
    ]

    by_employment: Dict[str, Any] = {}
    for b_key, b_label, mask in brackets:
        n_b = int(np.sum(mask))
        if n_b == 0:
            continue
        resc = (yb[mask] == 1) & (ya[mask] == 0)
        harm = (yb[mask] == 0) & (ya[mask] == 1)
        alw_grad = (yb[mask] == 0) & (ya[mask] == 0)
        dur_a_g = df_a.loc[mask, "studiendauer_semester"].to_numpy()[alw_grad]
        dur_b_g = df_b.loc[mask, "studiendauer_semester"].to_numpy()[alw_grad]
        dm_ab = df_a.loc[mask, "modules_dropped_total"].to_numpy() - df_b.loc[mask, "modules_dropped_total"].to_numpy()
        dm_fb = df_f.loc[mask, "modules_dropped_total"].to_numpy() - df_b.loc[mask, "modules_dropped_total"].to_numpy()
        dm_gb = df_g.loc[mask, "modules_dropped_total"].to_numpy() - df_b.loc[mask, "modules_dropped_total"].to_numpy()
        by_employment[b_key] = {
            "label": b_label,
            "n_students": n_b,
            "share_cohort_pct": round(100.0 * n_b / len(df_a), 2),
            "noncompletion_rate_B_pct": round(100.0 * float(np.mean(yb[mask])), 2),
            "noncompletion_rate_A_pct": round(100.0 * float(np.mean(ya[mask])), 2),
            "arr_A_vs_B_pp": round(100.0 * float(np.mean(yb[mask] - ya[mask])), 2),
            "rescued_n": int(np.sum(resc)),
            "rescued_per_1000": round(1000.0 * float(np.mean(resc)), 2),
            "harmed_n": int(np.sum(harm)),
            "harmed_per_1000": round(1000.0 * float(np.mean(harm)), 2),
            "harm_to_rescue_ratio_pct": round(100.0 * float(np.sum(harm)) / max(1, int(np.sum(resc))), 2),
            "mean_modules_dropped_B": round(float(df_b.loc[mask, "modules_dropped_total"].mean()), 3),
            "mean_modules_dropped_A": round(float(df_a.loc[mask, "modules_dropped_total"].mean()), 3),
            "mean_extra_modules_dropped_A_minus_B": round(float(np.mean(dm_ab)), 3),
            "mean_extra_modules_dropped_F_fachlich_30h": round(float(np.mean(dm_fb)), 3),
            "mean_extra_modules_dropped_G_ueberfachlich_10h": round(float(np.mean(dm_gb)), 3),
            "share_extra_module_drop_A_pct": round(100.0 * float(np.mean(dm_ab > 0)), 2),
            "always_graduates_delayed_share_pct": (
                round(100.0 * float(np.mean(dur_a_g > dur_b_g)), 2) if len(dur_a_g) > 0 else None
            ),
            "always_graduates_mean_delta_sem": (
                round(float(np.mean(dur_a_g - dur_b_g)), 4) if len(dur_a_g) > 0 else None
            ),
        }

    # Reaktive Verzweigung an t0 = 2 (nur aktive Studierende T_i > 2)
    act = (df_a["alive_after_t0"].to_numpy() == 1) & (df_bt2["alive_after_t0"].to_numpy() == 1)
    ya_t2 = df_a.loc[act, "y_noncompletion_h16"].to_numpy()
    yb_t2 = df_bt2.loc[act, "y_noncompletion_h16"].to_numpy()
    strata_masks = {
        "always_graduates": (ya_t2 == 0) & (yb_t2 == 0),
        "rescued_post_t2": (ya_t2 == 0) & (yb_t2 == 1),
        "always_noncompleters": (ya_t2 == 1) & (yb_t2 == 1),
        "harmed_by_overload_post_t2": (ya_t2 == 1) & (yb_t2 == 0),
    }
    sub_a = df_a.loc[act].reset_index(drop=True)
    sub_b = df_bt2.loc[act].reset_index(drop=True)
    dm_post = sub_a["modules_dropped_post_t2"].to_numpy() - sub_b["modules_dropped_post_t2"].to_numpy()

    t2_strata_profiles: Dict[str, Any] = {}
    for s_key, sm in strata_masks.items():
        n_s = int(np.sum(sm))
        t2_strata_profiles[s_key] = {
            "n": n_s,
            "share_active_pct": round(100.0 * n_s / len(sub_a), 2),
            "mean_erwerb_h_week": round(float(sub_a.loc[sm, "erwerbstaetigkeit_std"].mean()), 2) if n_s > 0 else None,
            "mean_hidden_zeit_puffer_h": round(float(sub_a.loc[sm, "hidden_zeit_puffer"].mean()), 2) if n_s > 0 else None,
            "mean_cp_rueckstand_s1s2": round(float(sub_a.loc[sm, "cp_rueckstand_s1s2"].mean()), 2) if n_s > 0 else None,
            "mean_fails_s1s2": round(float(sub_a.loc[sm, "fails_s1s2"].mean()), 2) if n_s > 0 else None,
            "mean_gpa_s1s2": round(float(sub_a.loc[sm, "gpa_s1s2"].mean()), 2) if n_s > 0 else None,
            "mean_support_hours_post_t2_A": round(float(sub_a.loc[sm, "support_hours_post_t2"].mean()), 2) if n_s > 0 else None,
            "mean_extra_modules_dropped_post_t2": round(float(np.mean(dm_post[sm])), 3) if n_s > 0 else None,
        }

    return {
        "n_cohort": int(len(df_a)),
        "total_modules_dropped_by_world": {
            "B_no_support": int(df_b["modules_dropped_total"].sum()),
            "A_full_support": int(df_a["modules_dropped_total"].sum()),
            "F_fachlich_30h_only": int(df_f["modules_dropped_total"].sum()),
            "G_ueberfachlich_10h_only": int(df_g["modules_dropped_total"].sum()),
            "extra_A_minus_B": int(df_a["modules_dropped_total"].sum() - df_b["modules_dropped_total"].sum()),
            "extra_F_minus_B": int(df_f["modules_dropped_total"].sum() - df_b["modules_dropped_total"].sum()),
            "extra_G_minus_B": int(df_g["modules_dropped_total"].sum() - df_b["modules_dropped_total"].sum()),
        },
        "by_employment_bracket_A_vs_B": by_employment,
        "branched_t2_active_n": int(len(sub_a)),
        "branched_t2_strata_profiles": t2_strata_profiles,
    }


def evaluate_harm_and_rescue_predictability_t2(
    df_a: pd.DataFrame,
    df_bt2: pd.DataFrame,
    rep_outcomes: List[Dict[str, np.ndarray]],
    out_dir: Path,
) -> Dict[str, Any]:
    """
    AP 17.3: Ex-ante-Vorhersagbarkeit von Rettung, Zeitueberlastungs-Schaden und Modulabwurf
    ueber die 3 Informationsregime (`realistic`/DSGVO vs. `standard` vs. `oracle`) +
    Auswirkung auf die kapazitaetsbeschraenkte 10-%-Platzvergabe.
    """
    assert_aligned_student_ids(df_a, df_bt2, "A", "B_t2")
    act_mask = (df_a["alive_after_t0"].to_numpy() == 1) & (df_bt2["alive_after_t0"].to_numpy() == 1)
    sub_a = df_a.loc[act_mask].reset_index(drop=True)
    sub_b = df_bt2.loc[act_mask].reset_index(drop=True)

    K = len(rep_outcomes)
    resc_mat = np.column_stack([r["rescued"][act_mask] for r in rep_outcomes])
    harm_mat = np.column_stack([r["harmed"][act_mask] for r in rep_outcomes])
    dmod_mat = np.column_stack([r["delta_mod_drop"][act_mask] for r in rep_outcomes])
    emod_mat = np.column_stack([r["extra_mod_drop_bin"][act_mask] for r in rep_outcomes])

    # Ex-ante bedingte Erwartungswerte aus K unabhängigen Zukunftsreplikaten (Salt 1..K, ohne Testlauf Salt 0!)
    exante_rescue_prob = np.mean(resc_mat, axis=1)
    exante_harm_prob = np.mean(harm_mat, axis=1)
    exante_net_cate = exante_rescue_prob - exante_harm_prob
    exante_delta_mod = np.mean(dmod_mat, axis=1)
    exante_extra_mod_prob = np.mean(emod_mat, axis=1)

    # Realisierte Einzel-Trajektorien-Ereignisse im Referenzlauf (Salt 0)
    ya0 = sub_a["y_noncompletion_h16"].to_numpy(dtype=int)
    yb0 = sub_b["y_noncompletion_h16"].to_numpy(dtype=int)
    ma0 = sub_a["modules_dropped_post_t2"].to_numpy(dtype=int)
    mb0 = sub_b["modules_dropped_post_t2"].to_numpy(dtype=int)
    y_resc0 = ((yb0 == 1) & (ya0 == 0)).astype(int)
    y_harm0 = ((yb0 == 0) & (ya0 == 1)).astype(int)
    y_emod0 = (ma0 > mb0).astype(int)
    # Systematische Schadens-Anfälligkeit (mind. 1 Schadens-Replikat unter K=20 unabhängigen Zukünften, >= 5 % Risiko)
    y_harm_vuln = (exante_harm_prob > 0.0).astype(int)

    tr_idx, va_idx, te_idx = _canonical_split_indices(sub_a["studierenden_id"].to_numpy(), seed=42)
    fit_idx = np.concatenate([tr_idx, va_idx])
    n_test = len(te_idx)
    k_10pct = max(1, int(round(0.10 * n_test)))

    results_by_mode: Dict[str, Any] = {}
    scarce_10pct_by_mode: Dict[str, Any] = {}

    for mode in ("realistic", "standard", "oracle"):
        fcols = get_feature_columns_by_mode(mode)
        X_all = sub_a[fcols].to_numpy(dtype=float)
        X_fit, X_te = X_all[fit_idx], X_all[te_idx]

        # 1. Binäre Ereignis- & Vulnerabilitäts-Prognose (via OOP SurvivalEvaluator -> PR-AUC beider Klassen + pi_0!)
        tasks_bin = [
            ("ap17_extra_module_drop_rep0", y_emod0, exante_extra_mod_prob, "ExtraModDrop"),
            ("ap17_harm_vulnerability_gt0", y_harm_vuln, y_harm_vuln.astype(float), "HarmVuln"),
            ("ap17_realized_harm_rep0", y_harm0, exante_harm_prob, "HarmRep0"),
            ("ap17_realized_rescue_rep0", y_resc0, exante_rescue_prob, "RescueRep0"),
        ]
        mode_bin_metrics: Dict[str, Any] = {}
        preds_store: Dict[str, np.ndarray] = {}

        for m_name, y_bin_eval, y_soft_train, pos_lbl in tasks_bin:
            if m_name == "ap17_harm_vulnerability_gt0":
                clf = HistGradientBoostingClassifier(max_iter=200, max_depth=4, learning_rate=0.05, random_state=42)
                clf.fit(X_fit, y_bin_eval[fit_idx])
                p_te = np.clip(clf.predict_proba(X_te)[:, 1], 1e-6, 1.0 - 1e-6)
            else:
                # Regressiere auf die rauscharme K=20-Rate im Training, bewerte streng am realisierten Test-Event (Salt 0)!
                reg_p = HistGradientBoostingRegressor(max_iter=200, max_depth=4, learning_rate=0.05, random_state=42)
                reg_p.fit(X_fit, y_soft_train[fit_idx])
                p_te = np.clip(reg_p.predict(X_te), 1e-6, 1.0 - 1e-6)
            preds_store[m_name] = p_te

            y_te_bin = y_bin_eval[te_idx]
            base_pi0 = float(np.mean(y_te_bin))
            if len(np.unique(y_te_bin)) < 2:
                # Zero-Imputation-Policy (AGENTS.md): Nicht definierte Metriken bei 0 Positivfällen strikt als None loggen!
                mode_bin_metrics[m_name] = {
                    "roc_auc": None,
                    "pr_auc_pos": None,
                    "pr_auc_neg": None,
                    "prevalence_pi0": round(base_pi0, 5),
                    "brier_score": round(float(np.mean((y_te_bin - p_te) ** 2)), 5),
                    "brier_skill_score": None,
                    "top10pct_concentration_rate": round(float(np.mean(y_te_bin[np.argsort(-p_te, kind="mergesort")[:k_10pct]])), 5),
                    "top10pct_lift_vs_pi0": None,
                }
                continue

            ev_b = SurvivalEvaluator(
                model_name=m_name,
                base_dir=out_dir,
                mode=mode,
                temporal="flat",
                label_pos=pos_lbl,
                label_neg=f"No{pos_lbl}",
            )
            m_dict = ev_b.evaluate_and_log(y_true=y_te_bin, y_prob=p_te, verbose=False)
            top10_idx = np.argsort(-p_te, kind="mergesort")[:k_10pct]
            top10_rate = float(np.mean(y_te_bin[top10_idx]))
            pr_neg_raw = m_dict.get("pr_auc_class_0")
            if pr_neg_raw is None:
                pr_neg_raw = m_dict.get("pr_auc_nondropout")
            mode_bin_metrics[m_name] = {
                "roc_auc": round(float(m_dict["roc_auc"]), 4) if m_dict.get("roc_auc") is not None else None,
                "pr_auc_pos": round(float(m_dict["pr_auc_dropout"]), 4) if m_dict.get("pr_auc_dropout") is not None else None,
                "pr_auc_neg": round(float(pr_neg_raw), 4) if pr_neg_raw is not None else None,
                "prevalence_pi0": round(base_pi0, 5),
                "brier_score": round(float(m_dict["brier_score"]), 5),
                "brier_skill_score": round(float(m_dict["brier_skill_score"]), 4) if m_dict.get("brier_skill_score") is not None else None,
                "top10pct_concentration_rate": round(top10_rate, 5),
                "top10pct_lift_vs_pi0": round(top10_rate / base_pi0, 2) if base_pi0 > 0 else None,
            }

        # 2. Stetige Ex-ante-Erwartungswerte (R² / MAE via OOP RegressionEvaluator)
        mode_reg_metrics: Dict[str, Any] = {}
        for r_name, y_cont in (
            ("ap17_exante_extra_mod_drops", exante_delta_mod),
            ("ap17_exante_rescue_rate", exante_rescue_prob),
            ("ap17_exante_harm_rate", exante_harm_prob),
            ("ap17_exante_net_cate", exante_net_cate),
        ):
            reg = HistGradientBoostingRegressor(max_iter=220, max_depth=4, learning_rate=0.05, random_state=42)
            reg.fit(X_fit, y_cont[fit_idx])
            yhat_te = reg.predict(X_te)
            preds_store[r_name] = yhat_te
            ev_r = RegressionEvaluator(model_name=r_name, base_dir=out_dir, mode=mode, temporal="flat")
            rm = ev_r.evaluate_and_log(y_true=y_cont[te_idx], y_pred=yhat_te, verbose=False)
            mode_reg_metrics[r_name] = {
                "r2": round(float(rm["r2"]), 4) if rm.get("r2") is not None else None,
                "rmse": round(float(rm["rmse"]), 5),
                "mae": round(float(rm["mae"]), 5),
            }

        # 3. Beobachtbarer 5-Fold-DR-AIPW-Score (nur aus Welt A `treat_s3_any`, ohne Parallelwelten im Training!)
        a_fit = sub_a["treat_s3_any"].to_numpy(dtype=int)[fit_idx]
        y_fit = ya0[fit_idx]
        gkf = GroupKFold(n_splits=5)
        e_oof = np.zeros(len(fit_idx), dtype=float)
        m1_oof = np.zeros(len(fit_idx), dtype=float)
        m0_oof = np.zeros(len(fit_idx), dtype=float)
        for f_tr, f_va in gkf.split(X_fit, y_fit, groups=sub_a["studierenden_id"].to_numpy()[fit_idx]):
            e_m = HistGradientBoostingClassifier(max_iter=120, max_depth=3, learning_rate=0.05, random_state=42)
            e_m.fit(X_fit[f_tr], a_fit[f_tr])
            e_oof[f_va] = np.clip(e_m.predict_proba(X_fit[f_va])[:, 1], 0.025, 0.975)

            m1 = HistGradientBoostingClassifier(max_iter=120, max_depth=3, learning_rate=0.05, random_state=42)
            m0 = HistGradientBoostingClassifier(max_iter=120, max_depth=3, learning_rate=0.05, random_state=42)
            m1.fit(X_fit[f_tr][a_fit[f_tr] == 1], y_fit[f_tr][a_fit[f_tr] == 1])
            m0.fit(X_fit[f_tr][a_fit[f_tr] == 0], y_fit[f_tr][a_fit[f_tr] == 0])
            m1_oof[f_va] = m1.predict_proba(X_fit[f_va])[:, 1]
            m0_oof[f_va] = m0.predict_proba(X_fit[f_va])[:, 1]

        psi_dr = (m0_oof - m1_oof) + (1.0 - a_fit) * (y_fit - m0_oof) / (1.0 - e_oof) - a_fit * (y_fit - m1_oof) / e_oof
        dr_reg = HistGradientBoostingRegressor(max_iter=150, max_depth=3, learning_rate=0.04, min_samples_leaf=40, random_state=42)
        dr_reg.fit(X_fit, psi_dr)
        dr_score_te = dr_reg.predict(X_te)

        # Prüfe 10-%-Platzvergabe auf Testset unter diesem Feature-Regime:
        # (a) Beobachtungs-DR-Score vs. (b) Paarweiser CATE-Lerner (r_hat - lambda * h_hat, lambda in {1, 3})
        g0_te = yb0[te_idx] - ya0[te_idx]  # +1 gerettet, -1 geschädigt, 0 neutral
        dm0_te = ma0[te_idx] - mb0[te_idx]
        sel_dr = np.argsort(-dr_score_te, kind="mergesort")[:k_10pct]
        sel_paired_l1 = np.argsort(-(preds_store["ap17_realized_rescue_rep0"] - 1.0 * preds_store["ap17_realized_harm_rep0"]), kind="mergesort")[:k_10pct]
        sel_paired_l3 = np.argsort(-(preds_store["ap17_realized_rescue_rep0"] - 3.0 * preds_store["ap17_realized_harm_rep0"]), kind="mergesort")[:k_10pct]

        def _eval_top10(sel_idx: np.ndarray) -> Dict[str, Any]:
            resc_c = int(np.sum(g0_te[sel_idx] == 1))
            harm_c = int(np.sum(g0_te[sel_idx] == -1))
            net_c = resc_c - harm_c
            return {
                "n_offered": int(len(sel_idx)),
                "rescued_n": resc_c,
                "harmed_n": harm_c,
                "net_prevented_per_1000_eligible": round(1000.0 * net_c / n_test, 2),
                "extra_module_drops_per_1000_eligible": round(1000.0 * float(np.sum(dm0_te[sel_idx])) / n_test, 2),
            }

        scarce_10pct_by_mode[mode] = {
            "observational_dr_score": _eval_top10(sel_dr),
            "paired_net_benefit_lambda1": _eval_top10(sel_paired_l1),
            "paired_harm_averse_lambda3": _eval_top10(sel_paired_l3),
        }
        results_by_mode[mode] = {
            "n_features": len(fcols),
            "feature_columns": fcols,
            "includes_erwerbstaetigkeit_std": ("erwerbstaetigkeit_std" in fcols),
            "includes_hidden_zeit_puffer": ("hidden_zeit_puffer" in fcols),
            "binary_tasks": mode_bin_metrics,
            "continuous_exante_tasks": mode_reg_metrics,
        }

    return {
        "n_active_t2": int(len(sub_a)),
        "n_train_val": int(len(fit_idx)),
        "n_test": int(n_test),
        "n_post_t0_replicates_K": int(K),
        "test_base_rates": {
            "realized_rescue_pi0": round(float(np.mean(y_resc0[te_idx])), 5),
            "realized_harm_pi0": round(float(np.mean(y_harm0[te_idx])), 5),
            "harm_vulnerability_gt0_pi0": round(float(np.mean(y_harm_vuln[te_idx])), 5),
            "extra_module_drop_rep0_pi0": round(float(np.mean(y_emod0[te_idx])), 5),
        },
        "modes": results_by_mode,
        "scarce_10pct_allocation_by_visibility_mode": scarce_10pct_by_mode,
    }


def _evaluate_single_seed_open_access_nudges(args: Tuple[int, int, int]) -> Dict[str, Any]:
    """
    AP 17.4: Ein einzelner Seed fuer das proaktive Empfehlungs-/Nudge-System bei offenem Zugang
    (keine Platzdeckelung; alle Studierenden behalten freien Zugang, und das System entscheidet
    rein aus Beobachtungsdaten von `Welt A`, wem es Ende Sem. 2 eine Empfehlungsnachricht schickt).
    """
    os.environ["OMP_NUM_THREADS"] = "1"
    s_idx, pop_seed, n_students = args
    t0 = time.time()

    cfg_s = copy.deepcopy(CONFIG)
    cfg_s["n_studierende"] = int(n_students)

    # 1. Offener Status quo (Welt A ohne proaktive Empfehlungsnachrichten)
    df_open = _simulate_world_student_table(cfg_s, pop_seed)
    act_mask = df_open["alive_after_t0"].to_numpy() == 1
    df_act = df_open.loc[act_mask].reset_index(drop=True)

    tr_idx, va_idx, te_idx = _canonical_split_indices(df_act["studierenden_id"].to_numpy(), seed=42 + s_idx)
    fit_idx = np.concatenate([tr_idx, va_idx])
    te_sids = df_act["studierenden_id"].to_numpy()[te_idx]
    n_test_act = len(te_idx)

    # 2. Beobachtungsmodelle ausschliesslich aus `df_act[fit_idx]` (reine Beobachtungswelt, kein Orakel!)
    y_fit = df_act["y_noncompletion_h16"].to_numpy(dtype=int)[fit_idx]
    a_fach_fit = df_act["treat_s3_fach"].to_numpy(dtype=int)[fit_idx]
    mod_post_fit = (df_act["modules_dropped_post_t2"].to_numpy()[fit_idx] > 0).astype(int)

    def _fit_obs_scores(mode: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        fcols = get_feature_columns_by_mode(mode)
        X_fit = df_act[fcols].to_numpy(dtype=float)[fit_idx]
        X_te = df_act[fcols].to_numpy(dtype=float)[te_idx]

        # (i) Abbruchrisiko unter Kontrolle (A_fach,3 = 0)
        risk_m = HistGradientBoostingClassifier(max_iter=140, max_depth=3, learning_rate=0.05, random_state=42 + s_idx)
        risk_m.fit(X_fit[a_fach_fit == 0], y_fit[a_fach_fit == 0])
        risk_te = risk_m.predict_proba(X_te)[:, 1]

        # (ii) Cross-Fitted DR-AIPW-Nutzen fuer `treat_s3_fach` (`30 h`-Fachtutorium)
        gkf = GroupKFold(n_splits=5)
        e_oof = np.zeros(len(fit_idx), dtype=float)
        m1_oof = np.zeros(len(fit_idx), dtype=float)
        m0_oof = np.zeros(len(fit_idx), dtype=float)
        for f_tr, f_va in gkf.split(X_fit, y_fit, groups=df_act["studierenden_id"].to_numpy()[fit_idx]):
            em = HistGradientBoostingClassifier(max_iter=100, max_depth=3, learning_rate=0.05, random_state=42)
            em.fit(X_fit[f_tr], a_fach_fit[f_tr])
            e_oof[f_va] = np.clip(em.predict_proba(X_fit[f_va])[:, 1], 0.025, 0.975)
            m1 = HistGradientBoostingClassifier(max_iter=100, max_depth=3, learning_rate=0.05, random_state=42)
            m0 = HistGradientBoostingClassifier(max_iter=100, max_depth=3, learning_rate=0.05, random_state=42)
            m1.fit(X_fit[f_tr][a_fach_fit[f_tr] == 1], y_fit[f_tr][a_fach_fit[f_tr] == 1])
            m0.fit(X_fit[f_tr][a_fach_fit[f_tr] == 0], y_fit[f_tr][a_fach_fit[f_tr] == 0])
            m1_oof[f_va] = m1.predict_proba(X_fit[f_va])[:, 1]
            m0_oof[f_va] = m0.predict_proba(X_fit[f_va])[:, 1]

        psi_fach = (
            (m0_oof - m1_oof)
            + (1.0 - a_fach_fit) * (y_fit - m0_oof) / (1.0 - e_oof)
            - a_fach_fit * (y_fit - m1_oof) / e_oof
        )
        dr_m = HistGradientBoostingRegressor(max_iter=130, max_depth=3, learning_rate=0.04, min_samples_leaf=35, random_state=42)
        dr_m.fit(X_fit, psi_fach)
        benefit_te = dr_m.predict(X_te)

        # (iii) Beobachtbares Zeitueberlastungs-/Modulabwurf-Risiko bei Fach-Teilnahme (oder aus unverschuldetem CP-Defizit!)
        # In Prüfungsamtsdaten beobachtbar: Wer ein Modul aufschiebt, erwirbt weniger CP als das Regel-Curriculum vorsieht,
        # OHNE entsprechend durchgefallen zu sein! Wir lernen daher direkt P(Modulaufschub post-t2 | X_<=2, A_fach,3 = 1).
        ovl_m = HistGradientBoostingClassifier(max_iter=120, max_depth=3, learning_rate=0.05, random_state=42 + s_idx)
        ovl_m.fit(X_fit[a_fach_fit == 1], mod_post_fit[a_fach_fit == 1])
        ovl_risk_te = ovl_m.predict_proba(X_te)[:, 1]
        return risk_te, benefit_te, ovl_risk_te

    risk_real, ben_real, ovl_real = _fit_obs_scores("realistic")
    risk_std, ben_std, ovl_std = _fit_obs_scores("standard")

    # Akademischer Fachbedarf im Testset (Fehlversuch oder schwacher Schnitt / positiv geschaetzter Fach-Nutzen)
    fails_te = df_act["fails_s1s2"].to_numpy()[te_idx]
    gpa_te = df_act["gpa_s1s2"].to_numpy()[te_idx]
    acad_need = (fails_te >= 1) | (gpa_te >= 2.7)

    # Top-20-% nach reinem ML-Risikoscore (`standard`)
    k_top20 = max(1, int(round(0.20 * n_test_act)))
    risk_top20_mask = np.zeros(n_test_act, dtype=bool)
    risk_top20_mask[np.argsort(-risk_std, kind="mergesort")[:k_top20]] = True

    # Harm-Aware Fach-Empfehlung: akademischer Bedarf + positiver Nettonutzen nach Abzug der Überlastungsstrafe
    # (vermeidet 30h-Nudges für Personen mit hohem prognostiziertem Modulaufschub-Risiko >= 0.45)
    util_real = ben_real - 0.08 * ovl_real
    harm_aware_real_mask = acad_need & (util_real > 0.01) & (ovl_real < 0.45)

    util_std = ben_std - 0.08 * ovl_std
    harm_aware_std_mask = acad_need & (util_std > 0.01) & (ovl_std < 0.45)

    # Kanalspezifisches Routing (`standard`): `30 h fachlich` wenn Zeitkonto frei (`ovl_std < 0.45`),
    # sonst zeitarme `10 h ueberfachlich`-Empfehlung fuer gefaehrdete Zeitknappe!
    routing_z: Dict[str, int] = {}
    routing_typ: Dict[str, str] = {}
    for idx_local, sid in enumerate(te_sids):
        if harm_aware_std_mask[idx_local]:
            routing_z[sid] = 1
            routing_typ[sid] = "fachlich"
        elif (acad_need[idx_local] or risk_std[idx_local] >= 0.25) and ovl_std[idx_local] >= 0.45:
            routing_z[sid] = 1
            routing_typ[sid] = "ueberfachlich"

    policies_spec: List[Tuple[str, Optional[Dict[str, Any]]]] = [
        (
            "blanket_fachlich_nudge",
            {
                "enabled": True,
                "per_student_z": {sid: 1 for sid in te_sids},
                "target_fachsem": list(NUDGE_TARGET_SEMS),
                "target_typ": "fachlich",
                "uptake_boost_pp": NUDGE_BOOST_PP,
            },
        ),
        (
            "risk_top20_fachlich_nudge",
            {
                "enabled": True,
                "per_student_z": {te_sids[i]: 1 for i in np.where(risk_top20_mask)[0]},
                "target_fachsem": list(NUDGE_TARGET_SEMS),
                "target_typ": "fachlich",
                "uptake_boost_pp": NUDGE_BOOST_PP,
            },
        ),
        (
            "harm_aware_fachlich_realistic",
            {
                "enabled": True,
                "per_student_z": {te_sids[i]: 1 for i in np.where(harm_aware_real_mask)[0]},
                "target_fachsem": list(NUDGE_TARGET_SEMS),
                "target_typ": "fachlich",
                "uptake_boost_pp": NUDGE_BOOST_PP,
            },
        ),
        (
            "harm_aware_fachlich_standard",
            {
                "enabled": True,
                "per_student_z": {te_sids[i]: 1 for i in np.where(harm_aware_std_mask)[0]},
                "target_fachsem": list(NUDGE_TARGET_SEMS),
                "target_typ": "fachlich",
                "uptake_boost_pp": NUDGE_BOOST_PP,
            },
        ),
        (
            "time_aware_channel_routing",
            {
                "enabled": True,
                "per_student_z": routing_z,
                "per_student_target_typ": routing_typ,
                "target_fachsem": list(NUDGE_TARGET_SEMS),
                "target_typ": "fachlich",
                "uptake_boost_pp": NUDGE_BOOST_PP,
            },
        ),
    ]

    # Basiswerte auf exakt denselben Test-Studierenden (`df_open`)
    open_te = df_open.set_index("studierenden_id").loc[te_sids]
    y_open = open_te["y_noncompletion_h16"].to_numpy(dtype=int)
    m_open = open_te["modules_dropped_post_t2"].to_numpy(dtype=int)
    h_open = open_te["support_hours_post_t2"].to_numpy(dtype=float)

    pol_out: Dict[str, Any] = {
        "open_access_no_nudge": {
            "nudged_share_pct": 0.0,
            "noncompletion_rate_pct": round(100.0 * float(np.mean(y_open)), 3),
            "net_prevented_vs_open_per_1000": 0.0,
            "newly_rescued_vs_open_per_1000": 0.0,
            "newly_harmed_vs_open_per_1000": 0.0,
            "extra_module_drops_vs_open_per_1000": 0.0,
            "extra_support_hours_vs_open_per_1000": 0.0,
            "net_prevented_per_1000_extra_hours": None,
        }
    }

    for p_name, enc_dict in policies_spec:
        df_pol = _simulate_world_student_table(cfg_s, pop_seed, encouragement_nudge=enc_dict)
        assert_aligned_student_ids(df_open, df_pol, "open", p_name)
        pol_te = df_pol.set_index("studierenden_id").loc[te_sids]
        y_pol = pol_te["y_noncompletion_h16"].to_numpy(dtype=int)
        m_pol = pol_te["modules_dropped_post_t2"].to_numpy(dtype=int)
        h_pol = pol_te["support_hours_post_t2"].to_numpy(dtype=float)

        resc = int(np.sum((y_open == 1) & (y_pol == 0)))
        harm = int(np.sum((y_open == 0) & (y_pol == 1)))
        net_prev = resc - harm
        extra_mod = int(np.sum(m_pol - m_open))
        extra_hrs = float(np.sum(h_pol - h_open))
        n_nudged = len((enc_dict or {}).get("per_student_z", {}))

        pol_out[p_name] = {
            "nudged_share_pct": round(100.0 * n_nudged / n_test_act, 2),
            "noncompletion_rate_pct": round(100.0 * float(np.mean(y_pol)), 3),
            "net_prevented_vs_open_per_1000": round(1000.0 * net_prev / n_test_act, 3),
            "newly_rescued_vs_open_per_1000": round(1000.0 * resc / n_test_act, 3),
            "newly_harmed_vs_open_per_1000": round(1000.0 * harm / n_test_act, 3),
            "extra_module_drops_vs_open_per_1000": round(1000.0 * extra_mod / n_test_act, 2),
            "extra_support_hours_vs_open_per_1000": round(1000.0 * extra_hrs / n_test_act, 1),
            "net_prevented_per_1000_extra_hours": (
                round(1000.0 * net_prev / extra_hrs, 3) if extra_hrs >= 10.0 else None
            ),
        }

    return {
        "seed_idx": int(s_idx),
        "population_seed": int(pop_seed),
        "n_students": int(n_students),
        "n_test_active_t2": int(n_test_act),
        "elapsed_s": round(time.time() - t0, 2),
        "policies": pol_out,
    }


def render_student_time_tradeoff_svg(summary: Dict[str, Any], out_svg: Path) -> Path:
    """Rendert ein kompaktes 2-Panel-SVG: (A) Vorhersagbarkeit realistic/standard/oracle, (B) Nudge-Trade-off."""
    pkg_ver = read_package_version()
    pred = summary["exante_predictability_t2"]["modes"]
    nudge = summary["open_access_proactive_nudge_multiseed"]["policies"]
    n_seeds = summary["open_access_proactive_nudge_multiseed"]["n_seeds"]

    w, h = 1040, 440
    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="system-ui,-apple-system,Segoe UI,Roboto,sans-serif">',
        f'  <rect width="{w}" height="{h}" fill="#FFFFFF"/>',
        f'  <text x="{w // 2}" y="32" text-anchor="middle" font-size="17.5" font-weight="700" fill="#0F172A">DeepSupport v{pkg_ver} (DGP V5.1): Studierendenzeit als knappe Ressource — Überlastungs-Prognose &amp; Nudge-Policies</text>',
        f'  <text x="{w // 2}" y="53" text-anchor="middle" font-size="12" fill="#475569">Links: Ex-ante-Erkennung von Modulaufschub &amp; Schaden nach Merkmalszugang (S01, K = 20) · Rechts: Proaktive Empfehlungen bei offenem Zugang (R = {n_seeds} Seeds)</text>',
    ]

    # Panel A: Balkendiagramm ROC-AUC für Modulabwurf-Risiko & Schadens-Vulnerabilität über realistic / standard / oracle
    px_a, py_a, pw_a, ph_a = 80, 96, 390, 265
    svg.append(f'  <text x="{px_a + pw_a // 2}" y="82" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1E293B">A: Ex-ante ROC-AUC (Prüfungsamt vs. Erwerb vs. Orakel)</text>')
    svg.append(f'  <line x1="{px_a}" y1="{py_a + ph_a}" x2="{px_a + pw_a}" y2="{py_a + ph_a}" stroke="#94A3B8" stroke-width="1.2"/>')
    for yv in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        yy = py_a + ph_a - int(round((yv - 0.5) / 0.5 * ph_a))
        svg.append(f'  <line x1="{px_a}" y1="{yy}" x2="{px_a + pw_a}" y2="{yy}" stroke="#E2E8F0" stroke-dasharray="3,3"/>')
        svg.append(f'  <text x="{px_a - 8}" y="{yy + 4}" text-anchor="end" font-size="10.5" fill="#64748B">{yv:.1f}</text>')

    mode_meta = [
        ("realistic", "DSGVO / Prüfungsamt\n(ohne Erwerbsstd.)", "#0EA5E9"),
        ("standard", "Standard\n(mit Erwerbsstd.)", "#2563EB"),
        ("oracle", "Orakel\n(mit Zeitpuffer)", "#0F766E"),
    ]
    tasks_a = [
        ("ap17_extra_module_drop_rep0", "Support-Modulabwurf"),
        ("ap17_harm_vulnerability_gt0", "Schadens-Anfälligkeit"),
        ("ap17_realized_rescue_rep0", "Rettungschance"),
    ]
    grp_w = pw_a // len(tasks_a)
    bar_w = 28
    for g_idx, (t_key, t_lbl) in enumerate(tasks_a):
        gx = px_a + g_idx * grp_w + 18
        for m_idx, (m_key, _, col) in enumerate(mode_meta):
            auc_v = float(pred[m_key]["binary_tasks"][t_key]["roc_auc"] or 0.5)
            bh = max(4, int(round(max(0.0, auc_v - 0.5) / 0.5 * ph_a)))
            bx = gx + m_idx * (bar_w + 5)
            by = py_a + ph_a - bh
            svg.append(f'  <rect x="{bx}" y="{by}" width="{bar_w}" height="{bh}" rx="3" fill="{col}"/>')
            svg.append(f'  <text x="{bx + bar_w // 2}" y="{by - 5}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#1E293B">{auc_v:.2f}</text>')
        svg.append(f'  <text x="{gx + 46}" y="{py_a + ph_a + 18}" text-anchor="middle" font-size="11" font-weight="600" fill="#334155">{t_lbl}</text>')

    for m_idx, (_, m_lbl, col) in enumerate(mode_meta):
        lx = px_a + m_idx * 132
        short_l = m_lbl.split("\n")[0]
        svg.append(f'  <rect x="{lx}" y="392" width="12" height="12" rx="2" fill="{col}"/>')
        svg.append(f'  <text x="{lx + 17}" y="402" font-size="10.5" fill="#334155">{short_l}</text>')

    # Panel B: Trade-off x = Neu geschädigt pro 1.000 Aktive vs. y = Netto verhinderte Nicht-Abschlüsse pro 1.000
    px_b, py_b, pw_b, ph_b = 565, 96, 420, 265
    svg.append(f'  <text x="{px_b + pw_b // 2}" y="82" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1E293B">B: Offener Zugang — Netto-Rettungen vs. Überlastungs-Schaden</text>')
    svg.append(f'  <rect x="{px_b}" y="{py_b}" width="{pw_b}" height="{ph_b}" fill="#F8FAFC" stroke="#CBD5E1"/>')

    pol_pts = [
        ("blanket_fachlich_nudge", "Gießkanne 30h-Fach", "#DC2626"),
        ("risk_top20_fachlich_nudge", "Top-20%-Risiko 30h", "#D97706"),
        ("harm_aware_fachlich_realistic", "Zeitbewusst DSGVO 30h", "#0EA5E9"),
        ("harm_aware_fachlich_standard", "Zeitbewusst Standard 30h", "#2563EB"),
        ("time_aware_channel_routing", "Kanal-Routing (30h / 10h)", "#059669"),
    ]
    xs = [float(nudge[k]["newly_harmed_vs_open_per_1000"]["mean"]) for k, _, _ in pol_pts if k in nudge]
    ys = [float(nudge[k]["net_prevented_vs_open_per_1000"]["mean"]) for k, _, _ in pol_pts if k in nudge]
    xmax = max(0.5, max(xs, default=1.5) * 1.25)
    ymin = min(-0.5, min(ys, default=0.0) * 1.15)
    ymax = max(4.0, max(ys, default=5.0) * 1.18)

    def _map_xy(xv: float, yv: float) -> Tuple[int, int]:
        sx = px_b + 28 + int(round(max(0.0, xv) / xmax * (pw_b - 56)))
        sy = py_b + ph_b - 24 - int(round((yv - ymin) / max(1e-6, ymax - ymin) * (ph_b - 48)))
        return sx, sy

    _, y_zero = _map_xy(0.0, 0.0)
    svg.append(f'  <line x1="{px_b}" y1="{y_zero}" x2="{px_b + pw_b}" y2="{y_zero}" stroke="#94A3B8" stroke-dasharray="4,3"/>')

    dy_offsets = {
        "blanket_fachlich_nudge": -12,
        "risk_top20_fachlich_nudge": 17,
        "harm_aware_fachlich_realistic": 16,
        "harm_aware_fachlich_standard": -12,
        "time_aware_channel_routing": -10,
    }
    for k, lbl, col in pol_pts:
        if k not in nudge:
            continue
        xv = float(nudge[k]["newly_harmed_vs_open_per_1000"]["mean"])
        yv = float(nudge[k]["net_prevented_vs_open_per_1000"]["mean"])
        sx, sy = _map_xy(xv, yv)
        dy_lbl = dy_offsets.get(k, -11)
        anchor = "end" if sx > px_b + pw_b - 155 else "start"
        dx_lbl = -10 if anchor == "end" else 10
        svg.append(f'  <circle cx="{sx}" cy="{sy}" r="6.5" fill="{col}" stroke="#FFFFFF" stroke-width="1.5"/>')
        svg.append(
            f'  <text x="{sx + dx_lbl}" y="{sy + dy_lbl}" text-anchor="{anchor}" font-size="10.5" font-weight="600" fill="{col}">{lbl} ({yv:+.1f} netto / {xv:.2f} Schad.)</text>'
        )

    svg.append(f'  <text x="{px_b + pw_b // 2}" y="{py_b + ph_b + 20}" text-anchor="middle" font-size="11" font-weight="600" fill="#475569">Neu geschädigt pro 1.000 Aktive (Zeitbudget-Überlastung →)</text>')
    svg.append(
        f'  <text x="{px_b - 28}" y="{py_b + ph_b // 2}" text-anchor="middle" font-size="11" font-weight="600" fill="#475569" transform="rotate(-90 {px_b - 28} {py_b + ph_b // 2})">Netto verhinderte Nicht-Abschlüsse / 1.000</text>'
    )
    svg.append(
        f'  <text x="{w // 2}" y="428" text-anchor="middle" font-size="10.5" fill="#64748B">Synthetischer Simulator DGP V5.1 (keine empirische Hochschulstudie) · Quelle: outputs/student_time_scarcity_v51/metrics/student_time_scarcity_summary.json</text>'
    )
    svg.append("</svg>")

    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text("\n".join(svg), encoding="utf-8")
    return out_svg


def run_student_time_scarcity_benchmark(
    out_dir: Path,
    *,
    n_students_ref: int = 50000,
    population_seed_ref: int = 99999,
    n_replicates_k: int = 20,
    n_seeds_nudge: int = 20,
    n_students_nudge: int = 20000,
    max_workers: int = 4,
    out_svg: Optional[Path] = None,
    require_clean_code: bool = False,
) -> Dict[str, Any]:
    assert_clean_code_if_required(REPO_ROOT, require_clean_code)
    t0_all = time.time()

    # Seed-Offset-+100-Kollisions-Guard fuer den Multi-Seed-Nudge-Block
    nudge_seeds = [AP17_MULTISEED_BASE + r for r in range(int(n_seeds_nudge))]
    s_set = set(nudge_seeds) | {int(population_seed_ref)}
    if any((s + 100) in s_set for s in s_set):
        raise ValueError("Seed-Offset-+100-Kollision in AP 17 erkannt!")

    print("=" * 86)
    print(
        f"  DEEPSUPPORT v{read_package_version()} (AP 17): STUDIERENDENZEIT ALS KNAPPE RESSOURCE "
        f"(N_ref={n_students_ref}, K={n_replicates_k}, R_nudge={n_seeds_nudge})"
    )
    print("=" * 86, flush=True)

    cfg_ref = copy.deepcopy(CONFIG)
    cfg_ref["n_studierende"] = int(n_students_ref)

    print("[1/3] Simuliere 5 synchronisierte Referenzwelten (A, B, B_t2, F=30h-fachlich, G=10h-ueberfachlich) ...", flush=True)
    df_a = _simulate_world_student_table(cfg_ref, population_seed_ref)
    df_b = _simulate_world_student_table(cfg_ref, population_seed_ref, block_fach=True, block_uebf=True, block_psych=True)
    df_bt2 = _simulate_world_student_table(cfg_ref, population_seed_ref, block_after_fachsem=2)
    df_f = _simulate_world_student_table(cfg_ref, population_seed_ref, block_uebf=True, block_psych=True)
    df_g = _simulate_world_student_table(cfg_ref, population_seed_ref, block_fach=True, block_psych=True)
    anatomy = compute_counterfactual_time_anatomy(df_a, df_b, df_bt2, df_f, df_g)

    print(f"[2/3] Berechne K={n_replicates_k} Post-Sem.-2-Zukunftsreplikate & 3-Stufen-Vorhersagbarkeit (realistic / standard / oracle) ...", flush=True)
    rep_jobs = [(cfg_ref, int(population_seed_ref), int(k)) for k in range(1, int(n_replicates_k) + 1)]
    if int(max_workers) <= 1 or len(rep_jobs) == 1:
        rep_outcomes = [_replicate_branch_worker(j) for j in rep_jobs]
    else:
        with ProcessPoolExecutor(max_workers=int(max_workers)) as ex:
            rep_outcomes = list(ex.map(_replicate_branch_worker, rep_jobs))
    predictability = evaluate_harm_and_rescue_predictability_t2(df_a, df_bt2, rep_outcomes, out_dir=out_dir)

    print(f"[3/3] Evaluiere proaktive Empfehlungs-Policies bei offenem Zugang ueber R={n_seeds_nudge} Seeds (N={n_students_nudge}) ...", flush=True)
    per_seed_dir = out_dir / "per_seed"
    per_seed_dir.mkdir(parents=True, exist_ok=True)
    seed_records: List[Dict[str, Any]] = []
    pending_jobs: List[Tuple[int, int, int]] = []
    for s_idx, p_seed in enumerate(nudge_seeds):
        rec_p = per_seed_dir / f"seed_{s_idx:02d}_{p_seed}.json"
        if rec_p.exists():
            seed_records.append(json.loads(rec_p.read_text(encoding="utf-8")))
        else:
            pending_jobs.append((s_idx, p_seed, int(n_students_nudge)))

    if pending_jobs:
        if int(max_workers) <= 1 or len(pending_jobs) == 1:
            for j in pending_jobs:
                rec = _evaluate_single_seed_open_access_nudges(j)
                _atomic_write_json(per_seed_dir / f"seed_{rec['seed_idx']:02d}_{rec['population_seed']}.json", rec)
                seed_records.append(rec)
        else:
            with ProcessPoolExecutor(max_workers=int(max_workers)) as ex:
                for rec in ex.map(_evaluate_single_seed_open_access_nudges, pending_jobs):
                    _atomic_write_json(per_seed_dir / f"seed_{rec['seed_idx']:02d}_{rec['population_seed']}.json", rec)
                    seed_records.append(rec)

    seed_records.sort(key=lambda r: int(r["seed_idx"]))
    pol_names = [
        "open_access_no_nudge",
        "blanket_fachlich_nudge",
        "risk_top20_fachlich_nudge",
        "harm_aware_fachlich_realistic",
        "harm_aware_fachlich_standard",
        "time_aware_channel_routing",
    ]
    agg_policies: Dict[str, Any] = {}
    for pn in pol_names:
        agg_policies[pn] = {}
        for mk in (
            "nudged_share_pct",
            "noncompletion_rate_pct",
            "net_prevented_vs_open_per_1000",
            "newly_rescued_vs_open_per_1000",
            "newly_harmed_vs_open_per_1000",
            "extra_module_drops_vs_open_per_1000",
            "extra_support_hours_vs_open_per_1000",
            "net_prevented_per_1000_extra_hours",
        ):
            vals = [
                float(r["policies"][pn][mk])
                for r in seed_records
                if r["policies"][pn].get(mk) is not None
            ]
            agg_policies[pn][mk] = _summ(vals, decimals=3) if vals else {"mean": None, "n": 0}

    # Gepaarte Differenzen für zentrale Hypothesentests
    paired_deltas = {
        "harm_aware_standard_minus_risk_top20_net_prevented": _summ(
            [
                r["policies"]["harm_aware_fachlich_standard"]["net_prevented_vs_open_per_1000"]
                - r["policies"]["risk_top20_fachlich_nudge"]["net_prevented_vs_open_per_1000"]
                for r in seed_records
            ]
        ),
        "harm_aware_realistic_minus_risk_top20_net_prevented": _summ(
            [
                r["policies"]["harm_aware_fachlich_realistic"]["net_prevented_vs_open_per_1000"]
                - r["policies"]["risk_top20_fachlich_nudge"]["net_prevented_vs_open_per_1000"]
                for r in seed_records
            ]
        ),
        "channel_routing_minus_blanket_net_prevented": _summ(
            [
                r["policies"]["time_aware_channel_routing"]["net_prevented_vs_open_per_1000"]
                - r["policies"]["blanket_fachlich_nudge"]["net_prevented_vs_open_per_1000"]
                for r in seed_records
            ]
        ),
        "harm_aware_standard_minus_blanket_extra_mod_drops": _summ(
            [
                r["policies"]["harm_aware_fachlich_standard"]["extra_module_drops_vs_open_per_1000"]
                - r["policies"]["blanket_fachlich_nudge"]["extra_module_drops_vs_open_per_1000"]
                for r in seed_records
            ]
        ),
    }

    summary: Dict[str, Any] = {
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "package_version": read_package_version(),
        "endpoint": "y_noncompletion_h16",
        "reference_cohort": {
            "n_students": int(n_students_ref),
            "population_seed": int(population_seed_ref),
            "n_post_t0_replicates_K": int(n_replicates_k),
        },
        "counterfactual_time_anatomy": anatomy,
        "exante_predictability_t2": predictability,
        "open_access_proactive_nudge_multiseed": {
            "n_seeds": len(seed_records),
            "n_students_per_seed": int(n_students_nudge),
            "base_seed": AP17_MULTISEED_BASE,
            "nudge_uptake_boost_pp": NUDGE_BOOST_PP,
            "nudge_target_fachsemester": list(NUDGE_TARGET_SEMS),
            "policies": agg_policies,
            "paired_deltas_per_1000": paired_deltas,
        },
        "elapsed_seconds": round(time.time() - t0_all, 2),
    }

    sum_path = out_dir / "metrics" / "student_time_scarcity_summary.json"
    _atomic_write_json(sum_path, summary)
    write_run_manifest(
        out_dir,
        run_id="ap17_student_time_scarcity_and_proactive_nudges_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=int(population_seed_ref),
        split_seed=42,
        n_students=int(n_students_ref),
        project_root=REPO_ROOT,
        require_clean_code=require_clean_code,
        extra={
            "n_post_t0_replicates_K": int(n_replicates_k),
            "n_seeds_nudge": len(seed_records),
            "n_students_nudge": int(n_students_nudge),
        },
    )
    if out_svg is not None:
        render_student_time_tradeoff_svg(summary, out_svg)
        print(f"[OK] SVG gespeichert: {out_svg}", flush=True)
    print(f"[DONE] AP 17 abgeschlossen in {summary['elapsed_seconds']:.1f}s -> {sum_path}", flush=True)
    return summary


def refresh_summary_and_svg_from_saved_metrics(out_dir: Path, out_svg: Optional[Path] = None) -> Dict[str, Any]:
    """Aktualisiert `pr_auc_neg` aus den gespeicherten `SurvivalEvaluator`-JSONs und rendert das SVG neu."""
    sum_path = out_dir / "metrics" / "student_time_scarcity_summary.json"
    summary = json.loads(sum_path.read_text(encoding="utf-8"))
    modes = summary.get("exante_predictability_t2", {}).get("modes", {})
    for mode_k, m_blk in modes.items():
        for t_name, t_blk in m_blk.get("binary_tasks", {}).items():
            m_file = out_dir / "metrics" / f"{t_name}_{mode_k}_flat_metrics.json"
            if m_file.exists():
                md = json.loads(m_file.read_text(encoding="utf-8"))
                pr0 = md.get("pr_auc_class_0")
                if pr0 is None:
                    pr0 = md.get("pr_auc_nondropout")
                if pr0 is not None:
                    t_blk["pr_auc_neg"] = round(float(pr0), 4)
    summary["package_version"] = read_package_version()
    _atomic_write_json(sum_path, summary)
    if out_svg is not None:
        render_student_time_tradeoff_svg(summary, out_svg)
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="AP 17: Studierendenzeit als knappe Ressource & proaktive Nudge-Policies.")
    ap.add_argument("--out_dir", type=str, default=str(REPO_ROOT / "outputs" / "student_time_scarcity_v51"))
    ap.add_argument("--out_svg", type=str, default=str(REPO_ROOT / "docs" / "assets" / "student_time_recommender_tradeoff_v51.svg"))
    ap.add_argument("--n_students_ref", type=int, default=50000)
    ap.add_argument("--population_seed_ref", type=int, default=99999)
    ap.add_argument("--n_replicates_k", type=int, default=20)
    ap.add_argument("--n_seeds_nudge", type=int, default=20)
    ap.add_argument("--n_students_nudge", type=int, default=20000)
    ap.add_argument("--max_workers", type=int, default=4)
    ap.add_argument("--require_clean_code", action="store_true")
    ap.add_argument("--refresh_from_saved_metrics", action="store_true")
    args = ap.parse_args()

    if args.refresh_from_saved_metrics:
        refresh_summary_and_svg_from_saved_metrics(
            Path(args.out_dir),
            Path(args.out_svg) if args.out_svg else None,
        )
        print("[OK] Summary (`pr_auc_neg`) und Trade-off-SVG aus gespeicherten Metriken aktualisiert.")
        return

    run_student_time_scarcity_benchmark(
        out_dir=Path(args.out_dir),
        n_students_ref=args.n_students_ref,
        population_seed_ref=args.population_seed_ref,
        n_replicates_k=args.n_replicates_k,
        n_seeds_nudge=args.n_seeds_nudge,
        n_students_nudge=args.n_students_nudge,
        max_workers=args.max_workers,
        out_svg=Path(args.out_svg) if args.out_svg else None,
        require_clean_code=bool(args.require_clean_code),
    )


if __name__ == "__main__":
    main()
