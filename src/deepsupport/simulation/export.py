import hashlib
import json
import sys
import copy
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Any, Dict, List, Optional, Union
from deepsupport.data_engine.config import (
    CONFIG,
    HZB_GEWICHTE,
    HZB_TYPEN,
    MODULE_CURRICULA,
    STUDIENGAENGE,
    SUPPORT_ANGEBOTE,
    SUPPORT_KEYWORDS,
)
from deepsupport.simulation.models import Student

_REPO_ROOT = Path(__file__).resolve().parents[3]
_NON_DGP_CONFIG_KEYS = {
    "log_every_n_studis",
    "output_dir",
    "csv_decimal",
    "csv_encoding",
    "csv_sep",
    "block_support_after_fachsem",
    "step_intervention",
}
_OPTIONAL_NOOP_CONFIG_DEFAULTS = {
    "soz_int_grade_feedback_fail": 0.0,
    "soz_int_grade_feedback_pass": 0.0,
    "post_t0_replicate_salt": 0,
    "post_t0_replicate_after_fachsem": 0,
    "exam_noise_mode": "crc32_v51",
}

ENDPOINT_PRIMARY = "y_noncompletion_h16"
ENDPOINT_OBSERVED_DROPOUT = "y_observed_dropout"


def derive_three_state_endpoints(status_series: pd.Series, max_sem: int = 16) -> pd.DataFrame:
    """
    Leitet aus `status` in `abschluesse.csv` einheitlich die drei disjunkten Endzustände
    (`abschluss`, `beobachteter_abbruch`, `aktiv_am_horizont`) sowie die beiden binären
    Endpunkte `y_noncompletion_h16` und `y_observed_dropout` ab (`AP 11.1`, `AP 14.3`).
    """
    if int(max_sem) != 16:
        raise ValueError(
            f"Endpunkt 'y_noncompletion_h16' erfordert max_sem=16, erhalten: max_sem={max_sem}."
        )
    s_clean = status_series.astype(str).str.strip().str.lower()
    is_grad = (s_clean == "abgeschlossen").astype(int)
    is_obs_drop = s_clean.isin(["abgebrochen", "exmatrikuliert"]).astype(int)
    is_active_h = (s_clean == "zeitueberschreitung").astype(int)
    rem = 1 - (is_grad + is_obs_drop + is_active_h)
    if bool((rem != 0).any()):
        is_obs_drop = is_obs_drop + rem
    if not bool(((is_grad + is_obs_drop + is_active_h) == 1).all()):
        raise ValueError("Endpunkt-Vertragsverletzung: Die drei Zustände sind nicht disjunkt und erschöpfend!")
    state = np.where(
        is_grad == 1,
        "abschluss",
        np.where(is_obs_drop == 1, "beobachteter_abbruch", "aktiv_am_horizont"),
    )
    return pd.DataFrame(
        {
            "endpoint_state": state,
            "is_abschluss": is_grad,
            "y_observed_dropout": is_obs_drop,
            "is_active_at_horizon": is_active_h,
            "y_noncompletion_h16": (1 - is_grad).astype(int),
        },
        index=status_series.index,
    )
_STAMMDATEN_TABLES_SHA256 = hashlib.sha256(
    json.dumps(
        {
            "studiengaenge": STUDIENGAENGE,
            "module_curricula": MODULE_CURRICULA,
            "support_angebote": SUPPORT_ANGEBOTE,
            "support_keywords": SUPPORT_KEYWORDS,
            "hzb_typen": HZB_TYPEN,
            "hzb_gewichte": HZB_GEWICHTE,
        },
        sort_keys=True,
        default=str,
        ensure_ascii=True,
    ).encode("utf-8")
).hexdigest()


def _sanitize_script_path(raw_path: Optional[str]) -> str:
    if not raw_path:
        return "unknown"
    try:
        p = Path(raw_path).resolve()
        if p.is_relative_to(_REPO_ROOT.resolve()):
            return p.relative_to(_REPO_ROOT.resolve()).as_posix()
        return p.name
    except Exception:
        return Path(str(raw_path)).name


def compute_effective_sim_config_sha256(cfg: Optional[Dict[str, Any]]) -> str:
    """SHA-256 über alle simulationswirksamen DGP-Parameter inkl. Curricula-/Support-Stammdaten."""
    src = cfg if cfg is not None else CONFIG
    filtered: Dict[str, Any] = {}
    for k, v in src.items():
        ks = str(k)
        if ks in _NON_DGP_CONFIG_KEYS:
            continue
        if ks in _OPTIONAL_NOOP_CONFIG_DEFAULTS:
            default_val = _OPTIONAL_NOOP_CONFIG_DEFAULTS[ks]
            if v is None:
                continue
            if isinstance(default_val, (int, float)) and isinstance(v, (int, float)):
                if float(v) == float(default_val):
                    continue
            elif str(v) == str(default_val):
                continue
        filtered[ks] = v
    filtered["__stammdaten_tables_sha256__"] = _STAMMDATEN_TABLES_SHA256
    canonical = json.dumps(filtered, sort_keys=True, default=str, ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def compute_cohort_sha256(source: Union[pd.DataFrame, List[Student], Path, str]) -> Optional[str]:
    """
    Berechnet einen deterministischen SHA-256-Fingerabdruck der Startkohorte über
    `(studierenden_id, studiengang_id, hzb_note, erwerbstaetigkeit_std, motivation_initial)`.
    """
    if isinstance(source, (Path, str)):
        p = Path(source)
        csv_p = p / "studierende.csv" if p.is_dir() else p
        if not csv_p.exists():
            return None
        df = pd.read_csv(
            csv_p,
            usecols=["studierenden_id", "studiengang_id", "hzb_note", "erwerbstaetigkeit_std", "motivation_initial"],
        )
    elif isinstance(source, list):
        if not source:
            return hashlib.sha256(b"empty").hexdigest()
        df = pd.DataFrame([
            {
                "studierenden_id": s.studierenden_id,
                "studiengang_id": s.studiengang_id,
                "hzb_note": s.hzb_note,
                "erwerbstaetigkeit_std": s.erwerbstaetigkeit_std,
                "motivation_initial": s.motivation_initial,
            }
            for s in source
        ])
    elif isinstance(source, pd.DataFrame):
        req = ["studierenden_id", "studiengang_id", "hzb_note", "erwerbstaetigkeit_std", "motivation_initial"]
        if not all(c in source.columns for c in req):
            return None
        df = source[req].copy()
    else:
        return None

    if df.empty:
        return hashlib.sha256(b"empty").hexdigest()
    df = df.sort_values("studierenden_id").reset_index(drop=True)
    h = hashlib.sha256()
    lines = (
        df["studierenden_id"].astype(str).str.strip()
        + "|"
        + df["studiengang_id"].astype(str).str.strip()
        + "|"
        + pd.to_numeric(df["hzb_note"], errors="coerce").fillna(0.0).map(lambda x: f"{float(x):.4f}")
        + "|"
        + pd.to_numeric(df["erwerbstaetigkeit_std"], errors="coerce").fillna(0.0).map(lambda x: f"{float(x):.4f}")
        + "|"
        + pd.to_numeric(df["motivation_initial"], errors="coerce").fillna(0.0).map(lambda x: f"{float(x):.4f}")
    )
    h.update("\n".join(lines.tolist()).encode("utf-8"))
    return h.hexdigest()

def as_dataframe(studierende: List[Student], stammdaten: Dict[str, pd.DataFrame] = None) -> Dict[str, pd.DataFrame]:
    studierende_rows = []
    einschreibungen_rows = []
    pruefungen_rows = []
    support_teilnahmen_rows = []
    abschluesse_rows = []

    # Map modul_id -> modul name for Bachelorarbeit lookup
    ba_modul_ids = set()
    if stammdaten is not None and "module_df" in stammdaten:
        module_df = stammdaten["module_df"]
        ba_modul_ids = set(module_df[module_df["name"].str.lower().str.contains("bachelorarbeit")]["modul_id"])

    for s in studierende:
        studierende_rows.append({
            "studierenden_id": s.studierenden_id,
            "studiengang_id": s.studiengang_id,
            "kohorten_semester_id": s.kohorten_semester_id,
            "geschlecht": s.geschlecht,
            "alter_immatrikulation": s.alter_immatrikulation,
            "hzb_note": s.hzb_note,
            "hzb_typ": s.hzb_typ,
            "migrationshintergrund": s.migrationshintergrund,
            "erstakademiker": s.erstakademiker,
            "erwerbstaetigkeit_std": s.erwerbstaetigkeit_std,
            "motivation_initial": s.motivation_initial,
            "soziale_integration_initial": s.soziale_integration_initial,
            "motivation_final": round(s.motivation, 3),
            "soziale_integration_final": round(s.soziale_integration, 3),
            "hidden_erwartete_note_initial": s.erwartete_note_initial,
            "hidden_erwartete_note_final": round(s.erwartete_note, 3),
            "hidden_zeit_puffer": round(getattr(s, 'hidden_zeit_puffer', 60.0), 1),
        })
        
        for e in s.einschreibungen:
            einschreibungen_rows.append({**e, "studierenden_id": s.studierenden_id})
            
        for st in s.support_teilnahmen:
            support_teilnahmen_rows.append({**st, "studierenden_id": s.studierenden_id})
            
        for p in s.pruefungen:
            pruefungen_rows.append({
                "studierenden_id": s.studierenden_id,
                "semester_id": p.semester_id,
                "modul_id": p.modul_id,
                "versuch": p.versuch,
                "note": p.note,
                "bestanden": p.bestanden,
                "note_counterfactual": p.note_counterfactual,
                "support_genutzt": p.support_genutzt,
                "hidden_motivation": round(p.hidden_motivation, 3) if p.hidden_motivation is not None else None,
                "hidden_soziale_integration": round(p.hidden_soziale_integration, 3) if p.hidden_soziale_integration is not None else None,
                "hidden_erwartete_note": round(p.hidden_erwartete_note, 3) if p.hidden_erwartete_note is not None else None,
                "hidden_overload": round(p.hidden_overload, 1) if p.hidden_overload is not None else 0.0,
                "hidden_zeit_puffer": round(p.hidden_zeit_puffer, 1) if p.hidden_zeit_puffer is not None else 60.0,
                "hidden_penalty_capped": bool(p.hidden_penalty_capped) if p.hidden_penalty_capped is not None else False,
                "hidden_support_capped": bool(p.hidden_support_capped) if p.hidden_support_capped is not None else False,
            })
            
        status = "abgeschlossen" if s.abschluss_erreicht else ("exmatrikuliert" if s.exmatrikuliert else ("abgebrochen" if s.abgebrochen else "zeitueberschreitung"))
        letztes_sem = s.einschreibungen[-1] if s.einschreibungen else None
        
        # Abschlussnote & Bachelorarbeitsnote NUR bei abgeschlossenem Studium berechnen
        abschlussnote = None
        bachelorarbeitsnote = None
        
        if status == "abgeschlossen":
            bestandene = [p for p in s.pruefungen if p.bestanden]
            letzte_versuche = {}
            for p in bestandene:
                letzte_versuche[p.modul_id] = p.note
                if p.modul_id in ba_modul_ids:
                    bachelorarbeitsnote = p.note
                    
            if letzte_versuche:
                abschlussnote = round(sum(letzte_versuche.values()) / len(letzte_versuche), 2)
        
        abschluesse_rows.append({
            "studierenden_id": s.studierenden_id,
            "status": status,
            "abschluss_semester_id": letztes_sem["semester_id"] if letztes_sem else None,
            "studiendauer_semester": letztes_sem["fachsemester"] if letztes_sem else 0,
            "abschlussnote": abschlussnote,
            "bachelorarbeitsnote": bachelorarbeitsnote,
            "anomalie_typ": s.anomalie_typ,
            "modules_dropped_total": int(getattr(s, "stat_modules_dropped", 0)),
            "overload_semesters_count": int(getattr(s, "stat_overload_semesters", 0)),
            "support_hours_total": round(float(getattr(s, "stat_support_hours_total", 0.0)), 1),
            "max_semester_overload_h": round(float(getattr(s, "stat_max_overload_h", 0.0)), 1),
        })

    return {
        "studierende_df": pd.DataFrame(studierende_rows),
        "einschreibungen_df": pd.DataFrame(einschreibungen_rows),
        "pruefungen_df": pd.DataFrame(pruefungen_rows),
        "support_teilnahmen_df": pd.DataFrame(support_teilnahmen_rows, columns=["studierenden_id", "semester_id", "angebot_id"]),
        "abschluesse_df": pd.DataFrame(abschluesse_rows),
    }

def _get_git_info() -> Dict[str, Optional[str]]:
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL, timeout=2).decode().strip()
    except Exception:
        commit = "unknown"
    try:
        branch = subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "HEAD"], stderr=subprocess.DEVNULL, timeout=2).decode().strip()
    except Exception:
        branch = "unknown"
    try:
        status_out = subprocess.check_output(["git", "status", "--porcelain", "src"], stderr=subprocess.DEVNULL, timeout=2).decode().strip()
        is_dirty = len(status_out) > 0
    except Exception:
        is_dirty = None
    return {
        "commit": commit,
        "branch": branch,
        "dirty": is_dirty
    }

def schreibe_generation_metadata(
    output_dir: Path, 
    cfg: Optional[Dict] = None, 
    generator_script: Optional[str] = None, 
    extra_info: Optional[Dict] = None,
    population_seed: Optional[int] = None,
    cohort_sha256: Optional[str] = None,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    meta_path = output_dir / "generation_metadata.json"
    
    config_dump = copy.deepcopy(cfg if cfg is not None else CONFIG)
    safe_config = {}
    for k, v in config_dump.items():
        if isinstance(v, (str, int, float, bool, list, dict)) or v is None:
            safe_config[k] = v
        else:
            safe_config[k] = str(v)

    eff_pop_seed = population_seed
    if eff_pop_seed is None and isinstance(extra_info, dict) and extra_info.get("population_seed") is not None:
        eff_pop_seed = int(extra_info["population_seed"])
    eff_cohort_sha = cohort_sha256 or compute_cohort_sha256(output_dir)

    meta = {
        "schema_version": "1.1",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "population_seed": int(eff_pop_seed) if eff_pop_seed is not None else None,
        "config_sha256": compute_effective_sim_config_sha256(safe_config),
        "cohort_sha256": eff_cohort_sha,
        "git": _get_git_info(),
        "environment": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "executable": Path(sys.executable).name if sys.executable else "python",
        },
        "generator": {
            "entry_script": _sanitize_script_path(sys.argv[0] if sys.argv else "unknown"),
            "generator_script": _sanitize_script_path(generator_script or (sys.argv[0] if sys.argv else "unknown")),
        },
        "config": safe_config,
    }
    if extra_info:
        meta["extra_info"] = extra_info
        
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    print(f"  [OK] {'generation_metadata.json':<25} geschrieben")

def exportiere_csv(
    daten: Dict[str, pd.DataFrame], 
    output_dir: Path, 
    cfg: Optional[Dict] = None,
    generator_script: Optional[str] = None,
    extra_info: Optional[Dict] = None,
    population_seed: Optional[int] = None,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for key, df in daten.items():
        if df is not None:
            pfad = output_dir / f"{key.replace('_df', '')}.csv"
            df.to_csv(pfad, index=False, sep=",", decimal=".")
            print(f"  [OK] {pfad.name:<25} {len(df):>8} Zeilen")
    c_sha = compute_cohort_sha256(daten["studierende_df"]) if "studierende_df" in daten and daten["studierende_df"] is not None else None
    schreibe_generation_metadata(
        output_dir,
        cfg=cfg,
        generator_script=generator_script,
        extra_info=extra_info,
        population_seed=population_seed,
        cohort_sha256=c_sha,
    )
