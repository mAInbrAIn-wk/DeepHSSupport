"""
AP 22.3 — Deterministische Daten für 4-Ansichten-Explorer (Survival-Risikogruppen & Einzelverläufe)
===================================================================================================
Erzeugt zwei kompakte, 100 % aus dem echten `DGP V5.1`-Simulator (`S01_baseline_v51`, Seed `99999`)
abgeleitete JSON-Artefakte für den geführten 4-Ansichten-Ergebnisexplorer (`docs/site/index.html`):

  1. `outputs/S01_baseline_v51/metrics/survival_risk_group_curves.json`:
     Verlaufskurven am Semester-2-Landmark (Sem. 3..16) für drei Risikoterzile
     (`Niedriges Risiko`, `Mittleres Risiko`, `Hohes Risiko`) aus der Testkohorte (`N_test = 6.929`):
       - Beobachtete kumulative Abbruchrate & beobachtete kumulative Abschlussrate
       - Naive Einzel-Ereignis-Breslow-Schätzung `1 - exp(-H0_drop(t) * exp(eta))`
       - Competing-Risk Aalen-Johansen CIF (berücksichtigt Abschlüsse in Sem. 6–9)
  2. `outputs/S01_baseline_v51/metrics/parallel_world_case_trajectories.json`:
     Drei reale, deterministisch ausgewählte simulierte Einzelpersonen Semester für Semester
     nebeneinander in `Welt B` (ohne Angebot) und `Welt A` (mit freiwilligem Angebot):
       - `helped`  (Gerettet: B = kein Abschluss, A = Abschluss)
       - `hurt`    (Geschädigt durch Zeitüberlastung / Modulabwurf: B = Abschluss, A = kein Abschluss)
       - `doomed`  (Verlängertes Scheitern: beide kein Abschluss, A dauert länger als B)

Ausführung:
    $env:PYTHONPATH = "src"
    C:\\GitHub_public\\.venv\\Scripts\\python.exe scripts/build_explorer_trajectories_and_survival.py
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.table_renderer import read_package_version
from deepsupport.simulation.engine import (
    generiere_stammdaten,
    generiere_studierende,
    simuliere_verlaeufe,
    spawn_simulation_rng,
)


OUT_DIR = REPO_ROOT / "outputs" / "S01_baseline_v51" / "metrics"


def _extract_semester_trajectory(
    studi: Any,
    angebots_map: Dict[str, Dict[str, Any]],
    modul_cp_map: Dict[str, int],
) -> Dict[str, Any]:
    """Extrahiert den vollständigen Semester-für-Semester-Verlauf einer simulierten Person."""
    sem_id_to_fach = {e["semester_id"]: int(e["fachsemester"]) for e in studi.einschreibungen}
    exams_by_fs: Dict[int, List[Any]] = {}
    for p in studi.pruefungen:
        fs = sem_id_to_fach.get(p.semester_id)
        if fs is not None:
            exams_by_fs.setdefault(fs, []).append(p)

    supp_by_fs: Dict[int, List[Dict[str, Any]]] = {}
    for t in studi.support_teilnahmen:
        fs = sem_id_to_fach.get(t["semester_id"])
        if fs is not None:
            supp_by_fs.setdefault(fs, []).append(t)

    cp_cum = 0
    rows: List[Dict[str, Any]] = []
    for e in sorted(studi.einschreibungen, key=lambda x: int(x["fachsemester"])):
        fs = int(e["fachsemester"])
        ex_list = exams_by_fs.get(fs, [])
        passed_cp = sum(int(modul_cp_map.get(p.modul_id, 5)) for p in ex_list if p.bestanden)
        cp_cum += passed_cp
        fails = sum(1 for p in ex_list if not p.bestanden)
        gpa_sem = round(float(np.mean([p.note for p in ex_list])), 2) if ex_list else None
        mots = [float(p.hidden_motivation) for p in ex_list if p.hidden_motivation is not None]
        ovls = [float(p.hidden_overload) for p in ex_list if p.hidden_overload is not None]
        supps = supp_by_fs.get(fs, [])
        supp_types = sorted({str(angebots_map.get(s["angebot_id"], {}).get("typ", "?")) for s in supps})
        supp_hours = round(float(sum(float(angebots_map.get(s["angebot_id"], {}).get("aufwand_stunden", 0.0)) for s in supps)), 1)
        rows.append({
            "fachsemester": fs,
            "cp_earned_sem": int(passed_cp),
            "cp_cum": int(cp_cum),
            "exams_n": int(len(ex_list)),
            "fails_sem": int(fails),
            "gpa_sem": gpa_sem,
            "support_types": supp_types,
            "support_hours": supp_hours,
            "mean_motivation": round(float(np.mean(mots)), 3) if mots else None,
            "mean_overload_h": round(float(np.mean(ovls)), 1) if ovls else 0.0,
        })

    grad = bool(studi.abschluss_erreicht and not studi.exmatrikuliert)
    if grad:
        outcome = "abschluss"
    elif studi.abgebrochen or studi.exmatrikuliert:
        outcome = "beobachteter_abbruch"
    else:
        outcome = "aktiv_am_horizont"

    return {
        "outcome": outcome,
        "y_noncompletion_h16": int(not grad),
        "duration_semesters": int(len(studi.einschreibungen)),
        "total_cp": int(cp_cum),
        "total_support_uses": int(len(studi.support_teilnahmen)),
        "total_support_hours": round(float(sum(r["support_hours"] for r in rows)), 1),
        "total_modules_dropped": int(getattr(studi, "stat_modules_dropped", 0)),
        "semesters": rows,
    }


def _select_representative_cases(
    studis_a: List[Any],
    studis_b: List[Any],
    angebots_map: Dict[str, Dict[str, Any]],
    sg_name_map: Dict[str, str],
    modul_cp_map: Dict[str, int],
) -> Dict[str, Any]:
    """Wählt deterministisch 3 lehrreiche, real simulierte Einzelfälle (Helped, Hurt, Doomed)."""
    helped_cands: List[Tuple[float, Any, Any]] = []
    hurt_cands: List[Tuple[float, Any, Any]] = []
    doomed_cands: List[Tuple[float, Any, Any]] = []

    for sa, sb in zip(studis_a, studis_b):
        ga = bool(sa.abschluss_erreicht and not sa.exmatrikuliert)
        gb = bool(sb.abschluss_erreicht and not sb.exmatrikuliert)
        da = len(sa.einschreibungen)
        db = len(sb.einschreibungen)
        n_supp_a = len(sa.support_teilnahmen)
        n_drop_a = int(getattr(sa, "stat_modules_dropped", 0))
        n_drop_b = int(getattr(sb, "stat_modules_dropped", 0))

        # 1. Helped: in Welt B nach Sem. 3-7 gescheitert, in Welt A durch Support (2-5 Nutzungen) in 6-9 Sem. fertig
        if ga and (not gb) and (4 <= db <= 7) and (6 <= da <= 9) and (2 <= n_supp_a <= 5):
            # Bevorzuge Nutzung von mindestens 2 Typen oder klarer Stabilisierung ab Sem. 2-3
            typs = {angebots_map.get(t["angebot_id"], {}).get("typ") for t in sa.support_teilnahmen}
            score = (10.0 if len(typs) >= 2 else 0.0) - abs(da - 7.0) - abs(db - 5.0)
            helped_cands.append((score, sa, sb))

        # 2. Hurt: in Welt B regulär fertig (6-9 Sem.), in Welt A mehr Modulabwürfe durch Zeitbelastung & Abbruch
        if (not ga) and gb and (6 <= db <= 9) and (4 <= da <= 9) and n_supp_a >= 1 and n_drop_a > n_drop_b:
            score = 5.0 * (n_drop_a - n_drop_b) + 0.1 * float(sa.erwerbstaetigkeit_std) - abs(da - 6.0)
            hurt_cands.append((score, sa, sb))

        # 3. Doomed (Verweildauer-Paradoxon): in beiden Welten Abbruch, aber in Welt A genau +2 Sem. länger
        if (not ga) and (not gb) and (sa.abgebrochen or sa.exmatrikuliert) and (sb.abgebrochen or sb.exmatrikuliert):
            if (da - db == 2) and (3 <= db <= 5) and (2 <= n_supp_a <= 5):
                score = -abs(db - 4.0) - abs(n_supp_a - 3.0)
                doomed_cands.append((score, sa, sb))

    def _pick(cands: List[Tuple[float, Any, Any]], label: str) -> Tuple[Any, Any]:
        if not cands:
            raise RuntimeError(f"Kein passender Einzelfall für Kategorie {label!r} gefunden.")
        cands.sort(key=lambda x: (-x[0], x[1].studierenden_id))
        return cands[0][1], cands[0][2]

    def _pack(sa: Any, sb: Any, archetype: str, title: str, takeaway: str) -> Dict[str, Any]:
        tr_a = _extract_semester_trajectory(sa, angebots_map, modul_cp_map)
        tr_b = _extract_semester_trajectory(sb, angebots_map, modul_cp_map)
        return {
            "archetype": archetype,
            "title": title,
            "takeaway": takeaway,
            "studierenden_id": str(sa.studierenden_id),
            "baseline_profile": {
                "studiengang": sg_name_map.get(sa.studiengang_id, sa.studiengang_id),
                "hzb_note": round(float(sa.hzb_note), 2),
                "erwerbstaetigkeit_std": round(float(sa.erwerbstaetigkeit_std), 1),
                "erstakademiker": bool(sa.erstakademiker),
                "alter_immatrikulation": int(sa.alter_immatrikulation),
            },
            "delta_duration_A_minus_B": int(tr_a["duration_semesters"] - tr_b["duration_semesters"]),
            "world_B_no_support": tr_b,
            "world_A_voluntary_support": tr_a,
        }

    sa_h, sb_h = _pick(helped_cands, "helped")
    sa_u, sb_u = _pick(hurt_cands, "hurt")
    sa_d, sb_d = _pick(doomed_cands, "doomed")

    return {
        "schema_version": "1.0",
        "dgp_version": "5.1",
        "package_version": read_package_version(REPO_ROOT),
        "source_world_pair": "S01_baseline_v51 (Welt A vs. Welt B, population_seed=99999, N=50.000)",
        "selection_note": (
            "Deterministisch aus der realen DGP-V5.1-Referenzkohorte ausgewählte Einzelpersonen "
            "(identisches Prüfungsrauschen & Startprofil in Welt A und Welt B) zur Veranschaulichung "
            "der drei zentralen kontrafaktischen Wirktypen."
        ),
        "cases": {
            "helped": _pack(
                sa_h,
                sb_h,
                "helped",
                "Gerettet (Helped): Ohne Angebot Abbruch — mit Angebot Abschluss",
                "Identisches Startprofil und identisches Prüfungsrauschen: In Welt A stabilisiert rechtzeitige Unterstützung Noten und Fortschritt bis zum Abschluss; in Welt B kippt derselbe Verlauf in den Abbruch.",
            ),
            "hurt": _pack(
                sa_u,
                sb_u,
                "hurt",
                "Geschädigt (Hurt): Nebenwirkung durch knappe Studierendenzeit",
                "Die 48 Geschädigten in S01 entstehen nicht durch schlechten Inhalt, sondern durch feste Wochenstunden: Zusätzlicher Support-Zeitaufwand löst bei knappem Zeitpuffer Modulabwürfe aus.",
            ),
            "doomed": _pack(
                sa_d,
                sb_d,
                "doomed",
                "Verlängertes Scheitern (Doomed): Konkretes Verweildauer-Paradoxon",
                "In beiden Welten kein Abschluss — aber das Angebot hält diese Person in Welt A zwei Semester länger im Studium. Auf Gruppenebene wirkt die mittlere Abbruchdauer dennoch kürzer, weil späte Rettungen den Nenner verlassen.",
            ),
        },
    }


def _compute_survival_risk_group_curves(
    studis_a: List[Any],
    angebots_map: Dict[str, Dict[str, Any]],
    modul_cp_map: Dict[str, int],
) -> Dict[str, Any]:
    """
    Berechnet am Landmark Ende Semester 2 (T_i > 2, 85/15-Split, split_seed=42)
    Verlaufskurven (Sem. 3..16) für 3 Risikoterzile:
      - beobachtete kumulative Abbruch- und Abschlusskurve
      - naive Einzel-Ereignis-Breslow-Kurve `1 - exp(-H0_drop(t) * exp(eta))`
      - Competing-Risk Aalen-Johansen CIF (berücksichtigt Abschluss als konkurrierendes Risiko)
    """
    rows: List[Dict[str, Any]] = []
    for s in studis_a:
        dur = len(s.einschreibungen)
        if dur <= 2:
            continue
        sem_map = {e["semester_id"]: int(e["fachsemester"]) for e in s.einschreibungen}
        ex_12 = [p for p in s.pruefungen if sem_map.get(p.semester_id, 99) <= 2]
        cp_12 = sum(int(modul_cp_map.get(p.modul_id, 5)) for p in ex_12 if p.bestanden)
        fails_12 = sum(1 for p in ex_12 if not p.bestanden)
        gpa_12 = float(np.mean([p.note for p in ex_12])) if ex_12 else 4.0
        supp_12 = sum(1 for t in s.support_teilnahmen if sem_map.get(t["semester_id"], 99) <= 2)
        grad = bool(s.abschluss_erreicht and not s.exmatrikuliert)
        obs_drop = bool((not grad) and (s.abgebrochen or s.exmatrikuliert))
        # Event code: 1 = beobachteter Abbruch, 2 = Abschluss, 0 = am Horizont Sem. 16 aktiv
        ev_type = 1 if obs_drop else (2 if grad else 0)
        rows.append({
            "studierenden_id": s.studierenden_id,
            "duration": int(dur),
            "event_drop": int(ev_type == 1),
            "event_grad": int(ev_type == 2),
            "event_type": int(ev_type),
            "hzb_note": float(s.hzb_note),
            "erwerb_std": float(s.erwerbstaetigkeit_std),
            "cp_12": float(cp_12),
            "fails_12": float(fails_12),
            "gpa_12": float(gpa_12),
            "supp_12": float(supp_12),
            "erstakademiker": float(bool(s.erstakademiker)),
        })

    df = pd.DataFrame(rows).sort_values("studierenden_id").reset_index(drop=True)
    rng = np.random.default_rng(42)
    perm = rng.permutation(len(df))
    n_tr = int(round(0.85 * len(df)))
    tr_df = df.iloc[perm[:n_tr]].reset_index(drop=True)
    te_df = df.iloc[perm[n_tr:]].reset_index(drop=True)

    fcols = ["hzb_note", "erwerb_std", "cp_12", "fails_12", "gpa_12", "supp_12", "erstakademiker"]
    cph_drop = CoxPHFitter(penalizer=0.05)
    cph_drop.fit(tr_df[fcols + ["duration", "event_drop"]], duration_col="duration", event_col="event_drop")

    cph_grad = CoxPHFitter(penalizer=0.05)
    cph_grad.fit(tr_df[fcols + ["duration", "event_grad"]], duration_col="duration", event_col="event_grad")

    # Diskrete Breslow-Basis-Hazards h0_drop(t) und h0_grad(t) für t = 3..16 auf Training
    eta_tr_d = np.asarray(cph_drop.predict_log_partial_hazard(tr_df[fcols]), dtype=float)
    eta_tr_g = np.asarray(cph_grad.predict_log_partial_hazard(tr_df[fcols]), dtype=float)
    t_tr = tr_df["duration"].to_numpy(dtype=int)
    ed_tr = tr_df["event_drop"].to_numpy(dtype=int)
    eg_tr = tr_df["event_grad"].to_numpy(dtype=int)

    sems = list(range(3, 17))
    h0_drop = np.zeros(len(sems), dtype=float)
    h0_grad = np.zeros(len(sems), dtype=float)
    for idx, t in enumerate(sems):
        at_risk = t_tr >= t
        denom_d = float(np.sum(np.exp(eta_tr_d[at_risk])))
        denom_g = float(np.sum(np.exp(eta_tr_g[at_risk])))
        h0_drop[idx] = float(np.sum((t_tr == t) & (ed_tr == 1))) / max(denom_d, 1e-12)
        h0_grad[idx] = float(np.sum((t_tr == t) & (eg_tr == 1))) / max(denom_g, 1e-12)

    # Test-Kurven für jede Person: Naiv vs. Aalen-Johansen CIF
    eta_te_d = np.asarray(cph_drop.predict_log_partial_hazard(te_df[fcols]), dtype=float)
    eta_te_g = np.asarray(cph_grad.predict_log_partial_hazard(te_df[fcols]), dtype=float)
    exp_d = np.exp(eta_te_d)[:, None]  # (N_te, 1)
    exp_g = np.exp(eta_te_g)[:, None]

    # Naiv: 1 - exp(-cumsum(h0_drop) * exp(eta_d))
    cum_h_drop = np.cumsum(h0_drop)[None, :] * exp_d
    naive_curves = 1.0 - np.exp(-cum_h_drop)

    # Cause-specific Aalen-Johansen CIF:
    # S_all(t) = prod_{s<=t} exp(-(h_d(s) + h_g(s))) ; CIF_drop(t) = sum_{s<=t} S_all(s-) * (1 - exp(-h_d(s)))
    hd_mat = h0_drop[None, :] * exp_d
    hg_mat = h0_grad[None, :] * exp_g
    inc_tot = hd_mat + hg_mat
    cum_tot_prev = np.concatenate([np.zeros((len(te_df), 1)), np.cumsum(inc_tot, axis=1)[:, :-1]], axis=1)
    s_all_prev = np.exp(-cum_tot_prev)
    # Exakter Schritt-Zuwachs bei kontinuierlicher konstanter Hazard-Rate auf Schritt s:
    # P(cause=drop in step s | alive at s-) = (hd / (hd + hg)) * (1 - exp(-(hd + hg)))
    frac_d = np.where(inc_tot > 1e-15, hd_mat / np.maximum(inc_tot, 1e-15), 0.0)
    cif_inc = s_all_prev * frac_d * (1.0 - np.exp(-inc_tot))
    cif_curves = np.cumsum(cif_inc, axis=1)

    # 3 Risikoterzile nach Cox-Risikoscore (eta_te_d)
    q33, q67 = np.quantile(eta_te_d, [1.0 / 3.0, 2.0 / 3.0])
    groups = [
        ("low_risk", "Niedriges Risiko (unteres Terzil)", eta_te_d <= q33),
        ("mid_risk", "Mittleres Risiko (mittleres Terzil)", (eta_te_d > q33) & (eta_te_d <= q67)),
        ("high_risk", "Hohes Risiko (oberes Terzil)", eta_te_d > q67),
        ("all_test", "Gesamte Testkohorte (alle Aktiven T > 2)", np.ones(len(te_df), dtype=bool)),
    ]

    t_te = te_df["duration"].to_numpy(dtype=int)
    ed_te = te_df["event_drop"].to_numpy(dtype=int)
    eg_te = te_df["event_grad"].to_numpy(dtype=int)

    group_out: Dict[str, Any] = {}
    for gk, glbl, mask in groups:
        n_g = int(np.sum(mask))
        obs_drop_c = [round(100.0 * float(np.mean((t_te[mask] <= t) & (ed_te[mask] == 1))), 2) for t in sems]
        obs_grad_c = [round(100.0 * float(np.mean((t_te[mask] <= t) & (eg_te[mask] == 1))), 2) for t in sems]
        nav_c = [round(100.0 * float(np.mean(naive_curves[mask, i])), 2) for i in range(len(sems))]
        cif_c = [round(100.0 * float(np.mean(cif_curves[mask, i])), 2) for i in range(len(sems))]
        group_out[gk] = {
            "label": glbl,
            "n_students": n_g,
            "observed_cum_dropout_pct": obs_drop_c,
            "observed_cum_graduation_pct": obs_grad_c,
            "naive_breslow_pct": nav_c,
            "competing_risk_cif_pct": cif_c,
            "overshoot_h16_naive_minus_obs_pp": round(nav_c[-1] - obs_drop_c[-1], 2),
            "error_h16_cif_minus_obs_pp": round(cif_c[-1] - obs_drop_c[-1], 2),
        }

    return {
        "schema_version": "1.0",
        "dgp_version": "5.1",
        "package_version": read_package_version(REPO_ROOT),
        "landmark_fachsem": 2,
        "semesters": sems,
        "n_train": int(len(tr_df)),
        "n_test": int(len(te_df)),
        "groups": group_out,
    }


def main() -> None:
    cfg_a = copy.deepcopy(CONFIG)
    cfg_a["log_every_n_studis"] = 100000
    stamm_a = generiere_stammdaten(cfg_a)
    angebots_map = {a["angebot_id"]: a for a in stamm_a["support_angebote_df"].to_dict("records")}
    sg_name_map = {r["studiengang_id"]: r["name"] for r in stamm_a["studiengaenge_df"].to_dict("records")}
    modul_cp_map = {r["modul_id"]: int(r["cp"]) for r in stamm_a["module_df"].to_dict("records")}

    init_a = generiere_studierende(stamm_a, np.random.default_rng(99999), cfg=cfg_a)
    studis_a = simuliere_verlaeufe(init_a, stamm_a, spawn_simulation_rng(99999), cfg=cfg_a, population_seed=99999)

    cfg_b = copy.deepcopy(cfg_a)
    stamm_b = generiere_stammdaten(cfg_b)
    stamm_b["support_angebote_df"] = stamm_b["support_angebote_df"].iloc[0:0].copy()
    init_b = generiere_studierende(stamm_b, np.random.default_rng(99999), cfg=cfg_b)
    studis_b = simuliere_verlaeufe(init_b, stamm_b, spawn_simulation_rng(99999), cfg=cfg_b, population_seed=99999)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cases_payload = _select_representative_cases(studis_a, studis_b, angebots_map, sg_name_map, modul_cp_map)
    p_cases = OUT_DIR / "parallel_world_case_trajectories.json"
    p_cases.write_text(json.dumps(cases_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    surv_payload = _compute_survival_risk_group_curves(studis_a, angebots_map, modul_cp_map)
    p_surv = OUT_DIR / "survival_risk_group_curves.json"
    p_surv.write_text(json.dumps(surv_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[OK] Einzelfälle exportiert: {p_cases}")
    for k, c in cases_payload["cases"].items():
        print(
            f"  - {k}: {c['studierenden_id']} ({c['baseline_profile']['studiengang']}) | "
            f"Welt B: {c['world_B_no_support']['outcome']} ({c['world_B_no_support']['duration_semesters']} Sem.) -> "
            f"Welt A: {c['world_A_voluntary_support']['outcome']} ({c['world_A_voluntary_support']['duration_semesters']} Sem., "
            f"Supp={c['world_A_voluntary_support']['total_support_uses']}, Drops={c['world_A_voluntary_support']['total_modules_dropped']})"
        )
    print(f"[OK] Survival-Risikogruppen exportiert: {p_surv}")
    for gk, g in surv_payload["groups"].items():
        print(
            f"  - {gk} (n={g['n_students']}): H16 obs={g['observed_cum_dropout_pct'][-1]} %, "
            f"naiv={g['naive_breslow_pct'][-1]} % ({g['overshoot_h16_naive_minus_obs_pp']:+.2f} pp), "
            f"CIF={g['competing_risk_cif_pct'][-1]} % ({g['error_h16_cif_minus_obs_pp']:+.2f} pp)"
        )


if __name__ == "__main__":
    main()
