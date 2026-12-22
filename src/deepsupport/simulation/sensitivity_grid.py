"""
DGP V5.1 Simulation Sensitivity Grid Search Runner (Multiprocessing)
====================================================================
Führt eine systematische Sensitivitätsanalyse der DGP-V5-Simulations-Engine
über 16 Szenarien (S01–S16) und jeweils 10 synchronisierte Parallelwelten
(A–H sowie Kontrollwelten I und B_t2) durch.
"""

import os
import sys
import copy
import time
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

if __package__ in (None, ""):
    sys.path.insert(0, str(Path("src").absolute()))
from deepsupport.data_engine.config import CONFIG
from deepsupport.simulation.export import (
    as_dataframe,
    compute_cohort_sha256,
    compute_effective_sim_config_sha256,
    exportiere_csv,
)
from deepsupport.simulation.engine import (
    generiere_stammdaten,
    generiere_studierende,
    simuliere_verlaeufe,
    spawn_simulation_rng,
)


UNIVERSES = {
    "A": {"label": "Alle Support-Typen erlaubt",       "block_fach": False, "block_uebf": False, "block_psych": False},
    "B": {"label": "Kein Support (komplett blockiert)",  "block_fach": True,  "block_uebf": True,  "block_psych": True},
    "C": {"label": "Kein fachlicher Support",           "block_fach": True,  "block_uebf": False, "block_psych": False},
    "D": {"label": "Kein ueberfachlicher Support",      "block_fach": False, "block_uebf": True,  "block_psych": False},
    "E": {"label": "Kein psychosozialer Support",       "block_fach": False, "block_uebf": False, "block_psych": True},
    "F": {"label": "Nur fachlicher Support",            "block_fach": False, "block_uebf": True,  "block_psych": True},
    "G": {"label": "Nur ueberfachlicher Support",       "block_fach": True,  "block_uebf": False, "block_psych": True},
    "H": {"label": "Nur psychosozialer Support",        "block_fach": True,  "block_uebf": True,  "block_psych": False},
}

CONTROL_UNIVERSES_V5 = {
    "I": {
        "label": "RCT-Volumen-Kontrollwelt (selektionsfrei, auf Welt-A-Volumen kalibriert)",
        "block_fach": False,
        "block_uebf": False,
        "block_psych": False,
        "rct_volume_matched": True,
    },
    "B_t2": {
        "label": "Kein Support ab Semester 3 (reaktive t0=2-Verzweigung)",
        "block_fach": False,
        "block_uebf": False,
        "block_psych": False,
        "block_after_fachsem": 2,
    },
}

GRID_SCENARIOS = [
    # --- S01 ist implizit: Baseline ohne Override (wird separat via run_v4_universes.py erzeugt) ---
    # --- Support-Wirkung ---
    {
        "id": "S02_supp_half",
        "name": "Support-Wirkung Halbiert (2.5 = 0.5x Baseline 5.0)",
        "dim": "Support-Wirkung",
        "override": {"support_effect_multiplier": 2.5}
    },
    {
        "id": "S03_supp_double",
        "name": "Support-Wirkung Verdoppelt (10.0 = 2x Baseline 5.0)",
        "dim": "Support-Wirkung",
        "override": {"support_effect_multiplier": 10.0}
    },
    # --- Notenboost ---
    {
        "id": "S04_grade_half",
        "name": "Notenboost Halbiert (0.04 statt 0.08)",
        "dim": "Notenboost",
        "override": {"gewicht_support_boost": 0.04}
    },
    {
        "id": "S05_grade_double",
        "name": "Notenboost Verdoppelt (0.16 statt 0.08)",
        "dim": "Notenboost",
        "override": {"gewicht_support_boost": 0.16}
    },
    {
        "id": "S06_grade_quad",
        "name": "Notenboost Vervierfacht (0.32 statt 0.08)",
        "dim": "Notenboost",
        "override": {"gewicht_support_boost": 0.32}
    },
    # --- Rauschen ---
    {
        "id": "S07_noise_half",
        "name": "Rauschen Halbiert (0.09 statt 0.18)",
        "dim": "Rauschen",
        "override": {"gewicht_rauschen": 0.09}
    },
    {
        "id": "S08_noise_double",
        "name": "Rauschen Verdoppelt (0.36 statt 0.18)",
        "dim": "Rauschen",
        "override": {"gewicht_rauschen": 0.36}
    },
    # --- Zeitkosten ---
    {
        "id": "S09_cost_zero",
        "name": "Support Kostenlos (Faktor 0)",
        "dim": "Zeitkosten",
        "override": {"support_kosten_faktor": 0.0}
    },
    {
        "id": "S10_cost_double",
        "name": "Support-Kosten Verdoppelt (Faktor 2)",
        "dim": "Zeitkosten",
        "override": {"support_kosten_faktor": 2.0}
    },
    # --- Selektion ---
    {
        "id": "S11_rct_calibrated",
        "name": "RCT Kalibriert (Gleiches Volumen, zufaellige Zuordnung)",
        "dim": "Selektion",
        "override": {"rct_support_uptake": True}
    },
    # --- Overload-Penalty ---
    {
        "id": "S12_overload_half",
        "name": "Overload-Penalty Halbiert (0.05 statt 0.1)",
        "dim": "Overload-Penalty",
        "override": {"overload_penalty_factor": 0.05}
    },
    {
        "id": "S13_overload_double",
        "name": "Overload-Penalty Verdoppelt (0.2 statt 0.1)",
        "dim": "Overload-Penalty",
        "override": {"overload_penalty_factor": 0.2}
    },
    {
        "id": "S14_overload_cap",
        "name": "Overload-Penalty mit Cap (0.15, wie V3.6)",
        "dim": "Overload-Penalty",
        "override": {"overload_penalty_cap": 0.15}
    },
    # --- Kombi-Szenarien ---
    {
        "id": "S15_cost_effect_double",
        "name": "Kosten UND Wirkung Verdoppelt (Faktor 2 + Mult 10.0)",
        "dim": "Kombi",
        "override": {"support_kosten_faktor": 2.0, "support_effect_multiplier": 10.0}
    },
    # --- Selektionsmechanismen / Apathie-Ablation ---
    {
        "id": "S16_no_apathy_dampening",
        "name": "Ohne Apathie-Dämpfung (Lineare Support-Suche ohne Kollaps bei mot<0.2)",
        "dim": "Selektion",
        "override": {"disable_apathy_dampening": True}
    }
]

# Gezielte Falsifikations- & Encouragement-Szenarien (Stufe 2 / AP 7.1 & AP 7.2)
FALSIFICATION_SCENARIOS_V5 = [
    {
        "id": "S00_placebo_null",
        "name": "Placebo-Nullwirkung unter voller Krisen-Selbstselektion (RR_true = 1.00)",
        "dim": "Falsifikation",
        "override": {
            "support_effect_multiplier": 0.0,
            "support_kosten_faktor": 0.0,
            "overload_penalty_factor": 0.0,
            "overload_penalty_cap": 0.0,
        },
    },
    {
        "id": "S17_harmful_overload",
        "name": "Netto-Schaden durch Null-Nutzen und hohe Zeitüberlastung (RR_true > 1.00)",
        "dim": "Falsifikation",
        "override": {
            "support_effect_multiplier": 0.0,
            "support_kosten_faktor": 2.0,
            "overload_penalty_factor": 0.20,
            "overload_penalty_cap": 0.45,
        },
    },
    {
        "id": "S18_iv_encouragement",
        "name": "Randomisierte Beratungs-Einladung Z -> A -> Y (+15 pp Aufnahme-Impuls)",
        "dim": "Instrumentvariable",
        "override": {
            "encouragement_nudge": {
                "enabled": True,
                "p_assign": 0.50,
                "uptake_boost_pp": 0.15,
                "target_fachsem": [1, 2],
                "target_typ": "all",
            }
        },
    },
]


def simulate_scenario_universes(
    scenario_id: str,
    out_base: Path,
    universe_keys: List[str] | Tuple[str, ...] = ("A", "B"),
    n_students: int = 2500,
    population_seed: int = 99999,
    cfg_override: Dict | None = None,
    aggregate: bool = True,
    save_csv: bool = True,
    max_workers: int = 1,
) -> Dict[str, Dict]:
    """
    Öffentliche API zur synchronisierten Simulation ausgewählter Parallelwelten eines Szenarios.
    Kapselt Konfiguration, Welt-I-Volumenkalibrierung und optionale DuckDB-Voraggregation sauber,
    ohne dass externe Aufrufer interne Multiprocessing-Worker importieren müssen.
    """
    from deepsupport.data_engine.aggregate import aggregiere_daten

    out_base = Path(out_base)
    cfg_run = copy.deepcopy(CONFIG)
    cfg_run["n_studierende"] = int(n_students)
    cfg_run["log_every_n_studis"] = max(100000, int(n_students) + 1)
    if cfg_override:
        cfg_run.update(cfg_override)

    all_universe_defs = {**UNIVERSES, **CONTROL_UNIVERSES_V5}
    for uk in universe_keys:
        if uk not in all_universe_defs:
            raise KeyError(f"Unbekannter Universums-Schlüssel {uk!r} (erlaubt: {sorted(all_universe_defs.keys())}).")

    results_by_uni: Dict[str, Dict] = {}
    ordered_keys = list(universe_keys)
    # Falls Welt I angefordert ist, zuerst Welt A simulieren, um exakte Angebotsraten zu kalibrieren
    if "I" in ordered_keys and "A" in ordered_keys and ordered_keys.index("I") < ordered_keys.index("A"):
        ordered_keys.remove("A")
        ordered_keys.insert(0, "A")

    calibrated_rates = (cfg_override or {}).get("rct_rates")
    if "I" in ordered_keys and "A" not in ordered_keys and calibrated_rates is None:
        # Simuliere Welt A speicherintern (ohne CSV-Export), damit Welt I nie unkalibriert läuft!
        res_a_cal = _simulate_single_universe_worker(
            (scenario_id, "A", copy.deepcopy(UNIVERSES["A"]), cfg_run, int(population_seed), False, str(out_base))
        )
        calibrated_rates = res_a_cal.get("empirical_marginal_attempt_rates")
        if not calibrated_rates:
            raise RuntimeError("Konnte Welt-I-Kalibrierungsraten nicht aus Welt A bestimmen.")

    # Falls Welt A angefordert ist und Welt I Kalibrierung benötigt, zuerst Welt A ausführen
    remaining_keys = list(ordered_keys)
    if "I" in remaining_keys and "A" in remaining_keys and calibrated_rates is None:
        remaining_keys.remove("A")
        res_a = _simulate_single_universe_worker(
            (scenario_id, "A", copy.deepcopy(all_universe_defs["A"]), cfg_run, int(population_seed), bool(save_csv), str(out_base))
        )
        results_by_uni["A"] = res_a
        if res_a.get("empirical_marginal_attempt_rates"):
            calibrated_rates = res_a["empirical_marginal_attempt_rates"]
        if aggregate and save_csv:
            aggregiere_daten(out_base / scenario_id / "universe_A")

    worker_tasks = []
    for u_key in remaining_keys:
        u_cfg = copy.deepcopy(all_universe_defs[u_key])
        if u_key == "I":
            if calibrated_rates is None:
                raise RuntimeError("Welt I erfordert kalibrierte Angebotsraten aus Welt A.")
            u_cfg["calibrated_rct_rates"] = calibrated_rates
        worker_tasks.append(
            (scenario_id, u_key, u_cfg, cfg_run, int(population_seed), bool(save_csv), str(out_base))
        )

    if int(max_workers) > 1 and len(worker_tasks) > 1:
        with ProcessPoolExecutor(max_workers=int(max_workers), initializer=_init_worker_single_thread) as pool:
            worker_results = list(pool.map(_simulate_single_universe_worker, worker_tasks))
        for u_key, res in zip(remaining_keys, worker_results):
            results_by_uni[u_key] = res
            if aggregate and save_csv:
                aggregiere_daten(out_base / scenario_id / f"universe_{u_key}")
    else:
        for u_key, task in zip(remaining_keys, worker_tasks):
            res = _simulate_single_universe_worker(task)
            results_by_uni[u_key] = res
            if u_key == "A" and res.get("empirical_marginal_attempt_rates"):
                calibrated_rates = res["empirical_marginal_attempt_rates"]
            if aggregate and save_csv:
                aggregiere_daten(out_base / scenario_id / f"universe_{u_key}")
    return results_by_uni


def _init_worker_single_thread():
    for _ev in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[_ev] = "1"


def _simulate_single_universe_worker(args: Tuple) -> Dict:
    """Worker-Funktion fuer Multiprocessing eines einzelnen Universums."""
    scenario_id, uni_key, uni_cfg, cfg_scenario, population_seed, save_csv, out_base_str = args
    out_base = Path(out_base_str)
    
    t0 = time.time()
    
    # 1. Konfig & Stammdaten (unter Berücksichtigung der Szenario-Konfiguration)
    cfg_run = copy.deepcopy(cfg_scenario)
    if uni_cfg.get("rct_volume_matched"):
        cfg_run["rct_support_uptake"] = True
        if uni_cfg.get("calibrated_rct_rates"):
            cfg_run["rct_rates"] = dict(uni_cfg["calibrated_rct_rates"])
    if uni_cfg.get("block_after_fachsem") is not None:
        cfg_run["block_support_after_fachsem"] = int(uni_cfg["block_after_fachsem"])
    stammdaten = generiere_stammdaten(cfg_run)

    support_df = stammdaten["support_angebote_df"]
    drop_types = []
    if uni_cfg["block_fach"]: drop_types.append("fachlich")
    if uni_cfg["block_uebf"]: drop_types.append("ueberfachlich")
    if uni_cfg["block_psych"]: drop_types.append("psychosozial")
    stammdaten["support_angebote_df"] = support_df[~support_df["typ"].isin(drop_types)]
    
    # 3. Studierende mit fixem Population-Seed generieren
    rng_init = np.random.default_rng(population_seed)
    base_studierende = generiere_studierende(stammdaten, rng_init, cfg=cfg_run)
    
    # 4. Klonen und Simulation mit kollisionsfreiem SeedSequence-Simulations-RNG
    rng_sim = spawn_simulation_rng(population_seed)
    studierende = simuliere_verlaeufe(base_studierende, stammdaten, rng_sim, cfg=cfg_run, population_seed=population_seed)
    tracker_stats = stammdaten.pop("_last_tracker_stats", {})
    
    # 5. Metriken berechnen (exklusives Status-Mapping analog zu export.py)
    max_sem_cfg = int(cfg_run.get("max_simulations_semester", CONFIG["max_simulations_semester"]))
    N = len(studierende)
    grad_studis = [s for s in studierende if s.abschluss_erreicht and not s.exmatrikuliert]
    grad_ids = {s.studierenden_id for s in grad_studis}
    dropout_studis = [
        s for s in studierende
        if s.studierenden_id not in grad_ids
        and (s.abgebrochen or s.exmatrikuliert or len(s.einschreibungen) >= max_sem_cfg)
    ]
    
    drop_rate = len(dropout_studis) / N
    grad_rate = len(grad_studis) / N
    
    # Subgruppen: First-Gen & Migration (O(N) ID-Set-Lookup statt O(N^2) Dataclass-Listensuche!)
    dropout_ids = {s.studierenden_id for s in dropout_studis}
    fg_studis = [s for s in studierende if s.erstakademiker]
    nfg_studis = [s for s in studierende if not s.erstakademiker]
    fg_drop = sum(1 for s in fg_studis if s.studierenden_id in dropout_ids) / len(fg_studis) if fg_studis else 0.0
    nfg_drop = sum(1 for s in nfg_studis if s.studierenden_id in dropout_ids) / len(nfg_studis) if nfg_studis else 0.0
    
    mig_studis = [s for s in studierende if s.migrationshintergrund]
    nmig_studis = [s for s in studierende if not s.migrationshintergrund]
    mig_drop = sum(1 for s in mig_studis if s.studierenden_id in dropout_ids) / len(mig_studis) if mig_studis else 0.0
    nmig_drop = sum(1 for s in nmig_studis if s.studierenden_id in dropout_ids) / len(nmig_studis) if nmig_studis else 0.0
    
    # Noten & Dauer
    gpa_list = []
    for s in grad_studis:
        passed = [p.note for p in s.pruefungen if p.bestanden]
        if passed:
            gpa_list.append(np.mean(passed))
    gpa_grad = float(np.mean(gpa_list)) if gpa_list else np.nan
    dauer_grad = float(np.mean([len(s.einschreibungen) for s in grad_studis])) if grad_studis else np.nan
    
    # Workload drops & Support-Volumen
    total_mod_drops = sum(s.stat_modules_dropped for s in studierende)
    total_supp_participations = sum(len(s.support_teilnahmen) for s in studierende)
    
    # Optional CSV Export (nur wenn save_csv=True, spart I/O)
    if save_csv:
        df_dict = {k: v for k, v in stammdaten.items() if isinstance(v, pd.DataFrame)}
        df_dict.update(as_dataframe(studierende, stammdaten))
        uni_out = out_base / scenario_id / f"universe_{uni_key}"
        uni_out.mkdir(parents=True, exist_ok=True)
        exportiere_csv(
            df_dict,
            uni_out,
            cfg=cfg_run,
            generator_script=__file__,
            extra_info={
                "scenario_id": scenario_id,
                "universe": uni_key,
                "universe_label": uni_cfg["label"],
                "population_seed": int(population_seed),
            },
            population_seed=int(population_seed),
        )
        
    duration = time.time() - t0
    
    return {
        "scenario_id": scenario_id,
        "universe_key": uni_key,
        "label": uni_cfg["label"],
        "n_studierende": N,
        "dropout_count": len(dropout_studis),
        "dropout_rate": round(drop_rate, 5),
        "grad_rate": round(grad_rate, 5),
        "first_gen_dropout": round(fg_drop, 5),
        "non_first_gen_dropout": round(nfg_drop, 5),
        "first_gen_gap": round(fg_drop - nfg_drop, 5),
        "migration_dropout": round(mig_drop, 5),
        "non_migration_dropout": round(nmig_drop, 5),
        "migration_gap": round(mig_drop - nmig_drop, 5),
        "gpa_graduation": round(float(gpa_grad), 3) if not np.isnan(gpa_grad) else None,
        "duration_graduation": round(float(dauer_grad), 2) if not np.isnan(dauer_grad) else None,
        "total_modules_dropped": total_mod_drops,
        "total_support_participations": int(total_supp_participations),
        "empirical_marginal_attempt_rates": tracker_stats.get("empirical_marginal_attempt_rates"),
        "calc_duration_sec": round(duration, 2)
    }


def _branch_meta_path(out_dir: Path, t0: int) -> Path:
    return Path(out_dir) / f"branched_landmark_t{t0}.meta.json"


def _write_branch_cache_meta(
    out_dir: Path,
    *,
    t0: int,
    n_students: int,
    dgp_version: str,
    config_sha256: str,
    cohort_sha256: Optional[str],
    population_seed: Optional[int],
    source: str,
) -> Path:
    meta_path = _branch_meta_path(out_dir, t0)
    payload = {
        "schema_version": "1.0",
        "t0": int(t0),
        "n_students": int(n_students),
        "dgp_version": str(dgp_version),
        "population_seed": int(population_seed) if population_seed is not None else None,
        "config_sha256": str(config_sha256),
        "cohort_sha256": cohort_sha256,
        "source": str(source),
    }
    meta_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return meta_path


def _read_strict_universe_metadata(uni_dir: Path) -> Dict[str, Any]:
    """Liest `generation_metadata.json` strikt ohne stillen Fallback auf Default-CONFIG."""
    meta_p = Path(uni_dir) / "generation_metadata.json"
    if not meta_p.exists():
        raise FileNotFoundError(
            f"Fehlende generation_metadata.json in {uni_dir}: Kein stiller Fallback auf Default-CONFIG erlaubt."
        )
    try:
        meta_j = json.loads(meta_p.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ValueError(f"Unlesbare oder korrupte generation_metadata.json ({meta_p}): {exc}") from exc
    if not isinstance(meta_j, dict) or not isinstance(meta_j.get("config"), dict):
        raise ValueError(f"Ungültiges Format in generation_metadata.json ({meta_p}): Feld 'config' fehlt.")
    return meta_j


def simulate_branched_landmark_universes(
    t0: int = 2,
    cfg_override: Dict = None,
    population_seed: int = 99999,
    out_dir: Path = None,
    save_csv: bool = False,
) -> pd.DataFrame:
    """
    Erzeugt das exakt zeitkonsistente Verzweigungs-Experiment am Landmark `t0` (Default: Ende Sem. 2):
    - In Semester 1..t0 durchlaufen alle Studierenden identisch Welt A (voller Support verfügbar).
    - Für alle zu Beginn von Semester t0+1 noch aktiven Studierenden (`T_i > t0`) verzweigt die
      Simulation mit synchronisierten Per-Student-RNG-Streams in:
        * Welt A_{>t0}: Support bleibt in Semester t0+1..16 offen verfügbar.
        * Welt B_{>t0}: Jeglicher neuer Support ist ab Semester t0+1 blockiert.
    Gibt einen Studierenden-DataFrame mit `alive_after_t0`, `y_drop_A_branch`, `y_drop_B_branch`,
    `dur_A_branch` und `dur_B_branch` zurück (und speichert optional `branched_landmark_t{t0}.csv` + `.meta.json`).
    """
    base_cfg = copy.deepcopy(CONFIG)
    if cfg_override:
        base_cfg.update(cfg_override)

    stammdaten_a = generiere_stammdaten(base_cfg)
    studis_init_a = generiere_studierende(stammdaten_a, np.random.default_rng(population_seed), cfg=base_cfg)
    cohort_sha = compute_cohort_sha256(studis_init_a)
    studis_a = simuliere_verlaeufe(
        studis_init_a, stammdaten_a, spawn_simulation_rng(population_seed),
        cfg=base_cfg, population_seed=population_seed,
    )

    cfg_b_branch = copy.deepcopy(base_cfg)
    cfg_b_branch["block_support_after_fachsem"] = int(t0)
    stammdaten_b = generiere_stammdaten(cfg_b_branch)
    studis_init_b = generiere_studierende(stammdaten_b, np.random.default_rng(population_seed), cfg=cfg_b_branch)
    studis_b = simuliere_verlaeufe(
        studis_init_b, stammdaten_b, spawn_simulation_rng(population_seed),
        cfg=cfg_b_branch, population_seed=population_seed,
    )

    rows = []
    for sa, sb in zip(studis_a, studis_b):
        dur_a = len(sa.einschreibungen)
        dur_b = len(sb.einschreibungen)
        grad_a = bool(sa.abschluss_erreicht and not sa.exmatrikuliert)
        grad_b = bool(sb.abschluss_erreicht and not sb.exmatrikuliert)
        drop_a = int(not grad_a)
        drop_b = int(not grad_b)
        obs_drop_a = int((not grad_a) and (sa.abgebrochen or sa.exmatrikuliert))
        obs_drop_b = int((not grad_b) and (sb.abgebrochen or sb.exmatrikuliert))
        # Bis einschließlich t0 ist die Historie identisch -> wer > t0 eingeschrieben war, lebte zu Beginn von t0+1
        alive_after_t0 = int(dur_a > t0 and dur_b > t0)
        rows.append({
            "studierenden_id": sa.studierenden_id,
            "alive_after_t0": alive_after_t0,
            "y_drop_A_branch": drop_a,
            "y_drop_B_branch": drop_b,
            "y_obs_drop_A_branch": obs_drop_a,
            "y_obs_drop_B_branch": obs_drop_b,
            "dur_A_branch": dur_a,
            "dur_B_branch": dur_b,
        })

    df_branch = pd.DataFrame(rows).sort_values("studierenden_id").reset_index(drop=True)
    if out_dir is not None and save_csv:
        out_path = Path(out_dir) / f"branched_landmark_t{t0}.csv"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        df_branch.to_csv(out_path, index=False)
        _write_branch_cache_meta(
            Path(out_dir),
            t0=t0,
            n_students=len(df_branch),
            dgp_version=str(base_cfg.get("dgp_version", CONFIG.get("dgp_version", "5.0"))),
            config_sha256=compute_effective_sim_config_sha256(base_cfg),
            cohort_sha256=cohort_sha,
            population_seed=population_seed,
            source="simulate_branched_landmark_universes",
        )
    df_branch.attrs["cohort_sha256"] = cohort_sha
    return df_branch


def materialize_branched_landmark_from_exports(scenario_dir: Path, t0: int = 2) -> Optional[Path]:
    """
    Erzeugt `branched_landmark_t{t0}.csv` + `.meta.json` direkt aus den bereits exportierten CSVs von
    `universe_A` und `universe_B_t{t0}` nach Prüfung der Kohorten- und Konfigurationsidentität.
    """
    scen_p = Path(scenario_dir)
    u_a_dir = scen_p / "universe_A"
    u_b_dir = scen_p / f"universe_B_t{t0}"
    ab_a_path = u_a_dir / "abschluesse.csv"
    ab_b_path = u_b_dir / "abschluesse.csv"
    if not (ab_a_path.exists() and ab_b_path.exists()):
        return None

    sha_a = compute_cohort_sha256(u_a_dir)
    sha_b = compute_cohort_sha256(u_b_dir)
    if sha_a is None or sha_b is None:
        raise FileNotFoundError(f"studierende.csv fehlt in {u_a_dir} oder {u_b_dir}: Kohorten-Identität nicht prüfbar!")
    if sha_a != sha_b:
        raise ValueError(
            f"Kohorten-Mismatch zwischen {u_a_dir} ({sha_a[:12]}) und {u_b_dir} ({sha_b[:12]}): "
            "Materialisierung abgebrochen!"
        )

    meta_a = _read_strict_universe_metadata(u_a_dir)
    meta_b = _read_strict_universe_metadata(u_b_dir)
    cfg_sha = compute_effective_sim_config_sha256(meta_a["config"])
    cfg_sha_b = compute_effective_sim_config_sha256(meta_b["config"])
    if cfg_sha != cfg_sha_b:
        raise ValueError(
            f"Konfigurations-Mismatch zwischen {u_a_dir} ({cfg_sha[:12]}) und {u_b_dir} ({cfg_sha_b[:12]})!"
        )
    # Welt-Identitätsprüfung für universe_B_t{t0} (block_support_after_fachsem == t0)
    b_block_t0 = meta_b["config"].get("block_support_after_fachsem")
    b_uni_tag = (meta_b.get("extra_info") or {}).get("universe")
    if b_block_t0 is not None and int(b_block_t0) != int(t0):
        raise ValueError(
            f"Welt-Identitätsfehler in {u_b_dir}: block_support_after_fachsem={b_block_t0} != t0={t0}!"
        )
    if b_uni_tag is not None and str(b_uni_tag) != f"B_t{t0}":
        raise ValueError(f"Welt-Identitätsfehler in {u_b_dir}: extra_info.universe={b_uni_tag!r} != 'B_t{t0}'!")

    dgp_ver = str(meta_a["config"].get("dgp_version", CONFIG.get("dgp_version", "5.1")))
    pop_seed = (
        meta_a["population_seed"]
        if meta_a.get("population_seed") is not None
        else (meta_a.get("extra_info") or {}).get("population_seed")
    )

    df_a_raw = pd.read_csv(ab_a_path)
    df_b_raw = pd.read_csv(ab_b_path)
    if df_a_raw["studierenden_id"].duplicated().any():
        raise ValueError(f"Doppelte studierenden_id in {ab_a_path} gefunden!")
    if df_b_raw["studierenden_id"].duplicated().any():
        raise ValueError(f"Doppelte studierenden_id in {ab_b_path} gefunden!")
    df_a = df_a_raw.sort_values("studierenden_id").reset_index(drop=True)
    df_b = df_b_raw.sort_values("studierenden_id").reset_index(drop=True)
    if len(df_b) != len(df_a) or not np.array_equal(df_a["studierenden_id"].values, df_b["studierenden_id"].values):
        raise ValueError(
            f"Abweichende Kohorten-IDs zwischen universe_A ({len(df_a)}) und universe_B_t{t0} ({len(df_b)})!"
        )
    m = pd.merge(
        df_a[["studierenden_id", "status", "studiendauer_semester"]],
        df_b[["studierenden_id", "status", "studiendauer_semester"]],
        on="studierenden_id",
        how="inner",
        validate="one_to_one",
        suffixes=("_A", "_B"),
    )
    if len(m) != len(df_a):
        raise ValueError(f"Unvollständiger Studierenden-Join zwischen universe_A ({len(df_a)}) und universe_B_t{t0} ({len(m)})!")

    s_a_clean = m["status_A"].astype(str).str.strip().str.lower()
    s_b_clean = m["status_B"].astype(str).str.strip().str.lower()
    drop_a = (s_a_clean != "abgeschlossen").astype(int)
    drop_b = (s_b_clean != "abgeschlossen").astype(int)
    obs_drop_a = s_a_clean.isin(["abgebrochen", "exmatrikuliert"]).astype(int)
    obs_drop_b = s_b_clean.isin(["abgebrochen", "exmatrikuliert"]).astype(int)
    dur_a = m["studiendauer_semester_A"].astype(int)
    dur_b = m["studiendauer_semester_B"].astype(int)
    alive_after = ((dur_a > t0) & (dur_b > t0)).astype(int)

    out_df = pd.DataFrame({
        "studierenden_id": m["studierenden_id"],
        "alive_after_t0": alive_after,
        "y_drop_A_branch": drop_a,
        "y_drop_B_branch": drop_b,
        "y_obs_drop_A_branch": obs_drop_a,
        "y_obs_drop_B_branch": obs_drop_b,
        "dur_A_branch": dur_a,
        "dur_B_branch": dur_b,
    })
    out_path = scen_p / f"branched_landmark_t{t0}.csv"
    out_df.to_csv(out_path, index=False)
    _write_branch_cache_meta(
        scen_p,
        t0=t0,
        n_students=len(out_df),
        dgp_version=dgp_ver,
        config_sha256=cfg_sha,
        cohort_sha256=sha_a,
        population_seed=int(pop_seed) if pop_seed is not None else None,
        source="materialize_branched_landmark_from_exports",
    )
    return out_path


def get_or_create_validated_branched_landmark(
    scenario_dir: Path,
    *,
    t0: int = 2,
    population_seed: Optional[int] = None,
) -> pd.DataFrame:
    """
    Lädt `branched_landmark_t{t0}.csv` ausschließlich dann aus dem Cache, wenn das zugehörige
    `.meta.json`-Sidecar in `t0`, `dgp_version`, `config_sha256`, `cohort_sha256` (live gegen
    `universe_A/studierende.csv`) und `population_seed` exakt mit `universe_A` übereinstimmt.
    Bei fehlendem oder veraltetem Cache wird neu materialisiert bzw. neu simuliert; bei korrupter
    `generation_metadata.json` wird ein expliziter Fehler ausgelöst (kein stiller Default-Fallback).
    """
    scen_p = Path(scenario_dir)
    u_a_dir = scen_p / "universe_A"
    meta_a = _read_strict_universe_metadata(u_a_dir)
    cfg_a = meta_a["config"]
    expected_cfg_sha = compute_effective_sim_config_sha256(cfg_a)
    expected_dgp_ver = str(cfg_a.get("dgp_version", CONFIG.get("dgp_version", "5.1")))
    live_cohort_sha = compute_cohort_sha256(u_a_dir)
    if live_cohort_sha is None:
        raise FileNotFoundError(f"studierende.csv fehlt in {u_a_dir}: Kohorten-SHA-256 kann nicht berechnet werden.")
    meta_pop_seed = (
        meta_a["population_seed"]
        if meta_a.get("population_seed") is not None
        else (meta_a.get("extra_info") or {}).get("population_seed")
    )

    if meta_pop_seed is not None and population_seed is not None and int(meta_pop_seed) != int(population_seed):
        raise ValueError(
            f"Übergebener population_seed={population_seed} widerspricht universe_A generation_metadata.json "
            f"(population_seed={meta_pop_seed})!"
        )
    if meta_pop_seed is not None:
        eff_seed = int(meta_pop_seed)
    elif population_seed is not None:
        eff_seed = int(population_seed)
    else:
        raise ValueError(f"Weder in {u_a_dir}/generation_metadata.json noch als Argument ist population_seed angegeben!")

    def _matches_universe_a_outcomes(df_cand: pd.DataFrame) -> bool:
        ab_a_p = u_a_dir / "abschluesse.csv"
        if not ab_a_p.exists():
            return True
        ab_a_raw = pd.read_csv(ab_a_p)
        if ab_a_raw["studierenden_id"].duplicated().any() or df_cand["studierenden_id"].duplicated().any():
            return False
        ab_a = ab_a_raw.sort_values("studierenden_id").reset_index(drop=True)
        cand = df_cand.sort_values("studierenden_id").reset_index(drop=True)
        if len(ab_a) != len(cand) or not np.array_equal(ab_a["studierenden_id"].values, cand["studierenden_id"].values):
            return False
        exp_drop_a = (ab_a["status"].astype(str).str.strip().str.lower() != "abgeschlossen").astype(int).values
        exp_dur_a = ab_a["studiendauer_semester"].astype(int).values
        return bool(
            np.array_equal(cand["y_drop_A_branch"].astype(int).values, exp_drop_a)
            and np.array_equal(cand["dur_A_branch"].astype(int).values, exp_dur_a)
        )

    branch_csv = scen_p / f"branched_landmark_t{t0}.csv"
    branch_meta = _branch_meta_path(scen_p, t0)

    if branch_csv.exists() and branch_meta.exists():
        try:
            c_meta = json.loads(branch_meta.read_text(encoding="utf-8"))
            c_t0 = int(c_meta["t0"]) if isinstance(c_meta, dict) and c_meta.get("t0") is not None else -1
            c_n = int(c_meta["n_students"]) if isinstance(c_meta, dict) and c_meta.get("n_students") is not None else -1
            c_seed = int(c_meta["population_seed"]) if isinstance(c_meta, dict) and c_meta.get("population_seed") is not None else None
        except Exception:
            c_meta, c_t0, c_n, c_seed = None, -1, -1, None
        if isinstance(c_meta, dict):
            seed_ok = (c_seed is not None) and (c_seed == eff_seed)
            if (
                c_t0 == int(t0)
                and str(c_meta.get("dgp_version", "")) == expected_dgp_ver
                and c_meta.get("config_sha256") == expected_cfg_sha
                and c_meta.get("cohort_sha256") == live_cohort_sha
                and seed_ok
            ):
                df_cached = pd.read_csv(branch_csv)
                has_obs_cols = {"y_obs_drop_A_branch", "y_obs_drop_B_branch"}.issubset(df_cached.columns)
                if len(df_cached) == c_n and has_obs_cols and _matches_universe_a_outcomes(df_cached):
                    return df_cached

    # Cache fehlt oder ist veraltet -> 1. Versuch: aus aktuellem universe_B_t{t0} materialisieren (mit strenger Welt-Prüfung!)
    u_b_dir = scen_p / f"universe_B_t{t0}"
    if (u_b_dir / "abschluesse.csv").exists() and (u_b_dir / "generation_metadata.json").exists():
        sha_b = compute_cohort_sha256(u_b_dir)
        meta_b = _read_strict_universe_metadata(u_b_dir)
        cfg_b_ok = (
            compute_effective_sim_config_sha256(meta_b["config"]) == expected_cfg_sha
            and meta_b["config"].get("block_support_after_fachsem") == int(t0)
        )
        if sha_b == live_cohort_sha and cfg_b_ok:
            mat_path = materialize_branched_landmark_from_exports(scen_p, t0=t0)
            if mat_path is not None and mat_path.exists():
                df_mat = pd.read_csv(mat_path)
                if _matches_universe_a_outcomes(df_mat):
                    return df_mat

    # 2. Versuch: Frische Verzweigungs-Simulation mit Kohorten- & Welt-A-Outcome-Identitätsbeweis!
    df_fresh = simulate_branched_landmark_universes(
        t0=t0,
        cfg_override=cfg_a,
        population_seed=eff_seed,
        out_dir=scen_p,
        save_csv=True,
    )
    fresh_sha = df_fresh.attrs.get("cohort_sha256")
    if (fresh_sha is not None and fresh_sha != live_cohort_sha) or not _matches_universe_a_outcomes(df_fresh):
        branch_csv.unlink(missing_ok=True)
        branch_meta.unlink(missing_ok=True)
        raise ValueError(
            f"Neu simulierter Branch-Lauf (population_seed={eff_seed}) stimmt nicht mit den exportierten Outcomes "
            f"von universe_A in {u_a_dir} überein!"
        )
    return df_fresh


def _exante_replicate_worker(args: Tuple) -> Tuple[int, np.ndarray, np.ndarray, np.ndarray]:
    """Simuliert ein unabhängiges Zukunftsreplikat `k >= 1` ab Fachsemester `t0 + 1` für `A_{>t0}` und `B_{>t0}`."""
    rep_k, t0, cfg_base, pop_seed = args
    cfg_a = copy.deepcopy(cfg_base)
    cfg_a["log_every_n_studis"] = max(200000, int(cfg_a.get("n_studierende", 50000)) + 1)
    cfg_a["post_t0_replicate_salt"] = int(rep_k)
    cfg_a["post_t0_replicate_after_fachsem"] = int(t0)

    stamm_a = generiere_stammdaten(cfg_a)
    init_a = generiere_studierende(stamm_a, np.random.default_rng(pop_seed), cfg=cfg_a)
    studis_a = simuliere_verlaeufe(
        init_a, stamm_a, spawn_simulation_rng(pop_seed), cfg=cfg_a, population_seed=pop_seed
    )

    cfg_b = copy.deepcopy(cfg_a)
    cfg_b["block_support_after_fachsem"] = int(t0)
    stamm_b = generiere_stammdaten(cfg_b)
    init_b = generiere_studierende(stamm_b, np.random.default_rng(pop_seed), cfg=cfg_b)
    studis_b = simuliere_verlaeufe(
        init_b, stamm_b, spawn_simulation_rng(pop_seed), cfg=cfg_b, population_seed=pop_seed
    )

    pairs = sorted(zip(studis_a, studis_b), key=lambda p: p[0].studierenden_id)
    n = len(pairs)
    alive = np.empty(n, dtype=np.int8)
    g_noncomp = np.empty(n, dtype=np.int8)
    g_obsdrop = np.empty(n, dtype=np.int8)
    for idx, (sa, sb) in enumerate(pairs):
        alive[idx] = 1 if (len(sa.einschreibungen) > t0 and len(sb.einschreibungen) > t0) else 0
        grad_a = bool(sa.abschluss_erreicht and not sa.exmatrikuliert)
        grad_b = bool(sb.abschluss_erreicht and not sb.exmatrikuliert)
        ya = 0 if grad_a else 1
        yb = 0 if grad_b else 1
        obs_a = 1 if ((not grad_a) and (sa.abgebrochen or sa.exmatrikuliert)) else 0
        obs_b = 1 if ((not grad_b) and (sb.abgebrochen or sb.exmatrikuliert)) else 0
        g_noncomp[idx] = yb - ya
        g_obsdrop[idx] = obs_b - obs_a
    return int(rep_k), alive, g_noncomp, g_obsdrop


def compute_exante_conditional_oracle_t2(
    scenario_dir: Path,
    *,
    t0: int = 2,
    population_seed: Optional[int] = None,
    n_replicates: int = 20,
    max_workers: int = 4,
) -> pd.DataFrame:
    """
    Berechnet die wahre **Ex-ante-Obergrenze** an `t0` (`AP 11.4`):
    Simuliert `K = n_replicates` unabhängige Zukunftsverläufe (`post_t0_replicate_salt = 1..K`,
    ohne Leckage des primären Testlaufs `rep_salt = 0`!) ab exakt demselben vollständigen Zustand
    an `t0` (inkl. latenter `motivation`, `soziale_integration`, `erwartete_note` und Modulständen)
    und schätzt `exante_cate_i = E[Y_i(B_{>t0}) - Y_i(A_{>t0}) | H_{i,<=t0}^{full}]` sowie die
    individuelle Post-`t0`-Zufallsvarianz `within_var_i = Var(g_{i,k} | H_{i,<=t0}^{full})`.
    """
    scen_p = Path(scenario_dir)
    u_a_dir = scen_p / "universe_A"
    meta_a = _read_strict_universe_metadata(u_a_dir)
    cfg_a = copy.deepcopy(meta_a["config"])
    expected_cfg_sha = compute_effective_sim_config_sha256(cfg_a)
    expected_dgp_ver = str(cfg_a.get("dgp_version", CONFIG.get("dgp_version", "5.1")))
    live_cohort_sha = compute_cohort_sha256(u_a_dir)
    if live_cohort_sha is None:
        raise FileNotFoundError(f"studierende.csv fehlt in {u_a_dir}: Kohorten-SHA-256 nicht prüfbar.")

    meta_pop_seed = (
        meta_a["population_seed"]
        if meta_a.get("population_seed") is not None
        else (meta_a.get("extra_info") or {}).get("population_seed")
    )
    eff_seed = int(meta_pop_seed) if meta_pop_seed is not None else (int(population_seed) if population_seed is not None else None)
    if eff_seed is None:
        raise ValueError(f"Kein population_seed für Ex-ante-Orakel in {u_a_dir} bestimmbar!")

    k_rep = max(2, int(n_replicates))
    cache_csv = scen_p / f"exante_oracle_t{t0}_K{k_rep}.csv"
    cache_meta = scen_p / f"exante_oracle_t{t0}_K{k_rep}.meta.json"

    df_branch_ref = get_or_create_validated_branched_landmark(scen_p, t0=t0, population_seed=eff_seed)
    ref_ids = df_branch_ref["studierenden_id"].values
    ref_alive = df_branch_ref["alive_after_t0"].astype(np.int8).values
    n_total = len(ref_ids)

    if cache_csv.exists() and cache_meta.exists():
        try:
            cm = json.loads(cache_meta.read_text(encoding="utf-8"))
        except Exception:
            cm = None
        if (
            isinstance(cm, dict)
            and int(cm.get("t0", -1)) == int(t0)
            and int(cm.get("n_replicates", -1)) == k_rep
            and int(cm.get("n_students", -1)) == n_total
            and int(cm.get("population_seed", -1)) == eff_seed
            and str(cm.get("dgp_version", "")) == expected_dgp_ver
            and cm.get("config_sha256") == expected_cfg_sha
            and cm.get("cohort_sha256") == live_cohort_sha
        ):
            df_c = pd.read_csv(cache_csv).sort_values("studierenden_id").reset_index(drop=True)
            if len(df_c) == n_total and np.array_equal(df_c["studierenden_id"].values, ref_ids):
                return df_c

    tasks = [(rk, int(t0), cfg_a, eff_seed) for rk in range(1, k_rep + 1)]
    if int(max_workers) > 1 and len(tasks) > 1:
        with ProcessPoolExecutor(max_workers=int(max_workers), initializer=_init_worker_single_thread) as pool:
            rep_out = list(pool.map(_exante_replicate_worker, tasks))
    else:
        rep_out = [_exante_replicate_worker(t) for t in tasks]

    g_noncomp_mat = np.empty((k_rep, n_total), dtype=np.float64)
    g_obs_mat = np.empty((k_rep, n_total), dtype=np.float64)
    for row_i, (rk, alive_k, gn_k, go_k) in enumerate(sorted(rep_out, key=lambda x: x[0])):
        if not np.array_equal(alive_k, ref_alive):
            raise AssertionError(
                f"Ex-ante-Synchronisationsfehler in Replikat k={rk}: alive_after_t0 weicht vom Referenzlauf ab!"
            )
        g_noncomp_mat[row_i, :] = gn_k.astype(np.float64)
        g_obs_mat[row_i, :] = go_k.astype(np.float64)

    out_df = pd.DataFrame({
        "studierenden_id": ref_ids,
        "alive_after_t0": ref_alive.astype(int),
        "exante_cate_noncomp_h16": np.mean(g_noncomp_mat, axis=0),
        "within_var_noncomp_h16": np.var(g_noncomp_mat, axis=0, ddof=1),
        "exante_cate_observed_dropout": np.mean(g_obs_mat, axis=0),
        "within_var_observed_dropout": np.var(g_obs_mat, axis=0, ddof=1),
    })
    out_df.to_csv(cache_csv, index=False)
    cache_meta.write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "t0": int(t0),
                "n_replicates": k_rep,
                "n_students": n_total,
                "dgp_version": expected_dgp_ver,
                "population_seed": eff_seed,
                "config_sha256": expected_cfg_sha,
                "cohort_sha256": live_cohort_sha,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return out_df


def run_full_sensitivity_grid(
    n_studierende: int = 50000,
    population_seed: int = 99999,
    max_workers: int = 5,
    out_dir: Path = Path("data_v5_grid"),
    include_s01: bool = True,
    include_control_worlds: bool = True,
    scenario_filter: Optional[List[str]] = None,
):
    scenarios_all = []
    if include_s01:
        scenarios_all.append({
            "id": "S01_baseline",
            "name": f"DGP V{CONFIG.get('dgp_version', '5.1')} Baseline (Referenzszenario)",
            "dim": "Baseline",
            "override": {},
        })
    scenarios_all.extend(GRID_SCENARIOS)
    if scenario_filter:
        allowed = set(scenario_filter)
        scenarios_all = [s for s in scenarios_all if s["id"] in allowed]

    n_unis_per_sc = len(UNIVERSES) + (len(CONTROL_UNIVERSES_V5) if include_control_worlds else 0)
    print("=" * 95)
    print(f"DGP V{CONFIG.get('dgp_version', '5.1')} SIMULATION SENSITIVITY GRID ({len(scenarios_all)} SZENARIEN x {n_unis_per_sc} WELTEN)")
    print(f"Cohort Size per Universe: N = {n_studierende:,} | Workers: {max_workers} | Seed: {population_seed}")
    print("=" * 95)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir = out_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    start_total = time.time()
    results_raw: Dict[str, Dict[str, Dict]] = {sc["id"]: {} for sc in scenarios_all}

    # Bereits fertig berechnete Szenario-Summaries (z.B. S01_baseline) laden, um Doppelarbeit zu vermeiden
    for sc in scenarios_all:
        sc_sum_p = out_dir / sc["id"] / "v5_generation_summary.json"
        if sc_sum_p.exists():
            try:
                with open(sc_sum_p, "r", encoding="utf-8") as f:
                    s_data = json.load(f)
                expected_sc_cfg = copy.deepcopy(CONFIG)
                expected_sc_cfg["n_studierende"] = n_studierende
                expected_sc_cfg.update(sc["override"])
                expected_sc_sha = compute_effective_sim_config_sha256(expected_sc_cfg)
                if (
                    s_data.get("n_studierende") == n_studierende
                    and s_data.get("population_seed") == population_seed
                    and s_data.get("config_sha256") == expected_sc_sha
                ):
                    for uk, ures in (s_data.get("universes") or {}).items():
                        if (out_dir / sc["id"] / f"universe_{uk}" / "abschluesse.csv").exists():
                            results_raw[sc["id"]][uk] = ures
            except Exception:
                pass

    # Stufe 1: Zuerst Welt A aller Szenarien parallel berechnen, um für Welt I exakt das
    # jeweilige Szenario-Supportvolumen (empirical_marginal_attempt_rates) zu kalibrieren!
    tasks_stage1 = []
    sc_cfgs: Dict[str, Dict] = {}
    for sc in scenarios_all:
        sc_cfg = copy.deepcopy(CONFIG)
        sc_cfg["n_studierende"] = n_studierende
        sc_cfg["log_every_n_studis"] = max(10000, n_studierende)
        sc_cfg.update(sc["override"])
        sc_cfgs[sc["id"]] = sc_cfg
        if "A" not in results_raw[sc["id"]]:
            tasks_stage1.append((sc["id"], "A", UNIVERSES["A"], sc_cfg, population_seed, True, str(out_dir)))

    total_tasks = len(scenarios_all) * n_unis_per_sc
    completed_count = sum(len(v) for v in results_raw.values())

    if tasks_stage1:
        print(f"\n[Stufe 1/2] Berechne {len(tasks_stage1)} Welt-A-Referenzuniversen (inkl. Volumenkalibrierung fuer Welt I)...")
        with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as executor:
            futs1 = {executor.submit(_simulate_single_universe_worker, t): t for t in tasks_stage1}
            for future in as_completed(futs1):
                res = future.result()
                results_raw[res["scenario_id"]]["A"] = res
                completed_count += 1
                elapsed = time.time() - start_total
                print(
                    f" [{completed_count:3d}/{total_tasks}] Fertig ({elapsed:.1f}s) -> "
                    f"{res['scenario_id']} Uni A (Drop: {res['dropout_rate']*100:.2f}%, "
                    f"Grad: {res['grad_rate']*100:.2f}%)"
                )

    # Stufe 2: Alle Gegen- und Kontrollwelten (B..H + optional I & B_t2) parallel berechnen
    tasks_stage2 = []
    for sc in scenarios_all:
        sc_id = sc["id"]
        sc_cfg = sc_cfgs[sc_id]
        for u_key, u_cfg in UNIVERSES.items():
            if u_key == "A" or u_key in results_raw[sc_id]:
                continue
            tasks_stage2.append((sc_id, u_key, u_cfg, sc_cfg, population_seed, True, str(out_dir)))
        if include_control_worlds:
            cal_rates = results_raw[sc_id]["A"].get("empirical_marginal_attempt_rates")
            if not cal_rates:
                raise RuntimeError(f"Welt-A-Ergebnis für {sc_id} enthält keine empirical_marginal_attempt_rates!")
            for c_key, c_cfg_raw in CONTROL_UNIVERSES_V5.items():
                if c_key in results_raw[sc_id]:
                    continue
                c_cfg = copy.deepcopy(c_cfg_raw)
                if c_cfg.get("rct_volume_matched"):
                    c_cfg["calibrated_rct_rates"] = cal_rates
                tasks_stage2.append((sc_id, c_key, c_cfg, sc_cfg, population_seed, True, str(out_dir)))

    if tasks_stage2:
        print(f"\n[Stufe 2/2] Berechne {len(tasks_stage2)} kontrafaktische Gegen- & Kontrollwelten parallel...")
        with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as executor:
            futs2 = {executor.submit(_simulate_single_universe_worker, t): t for t in tasks_stage2}
            for future in as_completed(futs2):
                res = future.result()
                sc_id = res["scenario_id"]
                u_key = res["universe_key"]
                results_raw[sc_id][u_key] = res
                completed_count += 1
                if completed_count % 8 == 0 or completed_count == total_tasks:
                    elapsed = time.time() - start_total
                    print(
                        f" [{completed_count:3d}/{total_tasks}] Fertig ({elapsed:.1f}s) -> "
                        f"Zuletzt: {sc_id} Uni {u_key} (Drop: {res['dropout_rate']*100:.2f}%)"
                    )

    if include_control_worlds:
        for sc in scenarios_all:
            materialize_branched_landmark_from_exports(out_dir / sc["id"], t0=2)

    print("\n" + "=" * 95)
    print("AGGREGIERE MAKRO-EFFEKTE & RELATIVE RISIKEN FUER ALLE SZENARIEN")
    print("=" * 95)

    grid_summary = []

    for sc in scenarios_all:
        sc_id = sc["id"]
        unis = results_raw[sc_id]

        drop_A = unis["A"]["dropout_rate"]
        drop_B = unis["B"]["dropout_rate"]
        drop_C = unis["C"]["dropout_rate"]
        drop_D = unis["D"]["dropout_rate"]
        drop_E = unis["E"]["dropout_rate"]
        drop_F = unis["F"]["dropout_rate"]
        drop_G = unis["G"]["dropout_rate"]
        drop_H = unis["H"]["dropout_rate"]
        drop_I = unis["I"]["dropout_rate"] if "I" in unis else None
        drop_Bt2 = unis["B_t2"]["dropout_rate"] if "B_t2" in unis else None

        # Relative Risiken vs Universum A (Full Support — strikte Zero-Imputation: None statt 1.0 bei Nenner 0)
        rr_B = drop_B / drop_A if drop_A > 0 else None
        rr_C = drop_C / drop_A if drop_A > 0 else None
        rr_D = drop_D / drop_A if drop_A > 0 else None
        rr_E = drop_E / drop_A if drop_A > 0 else None

        # Relative Risiken vs Universum B (No Support - Isolierte Effekte)
        rr_F_vs_B = drop_F / drop_B if drop_B > 0 else None
        rr_G_vs_B = drop_G / drop_B if drop_B > 0 else None
        rr_H_vs_B = drop_H / drop_B if drop_B > 0 else None
        rr_I_vs_B = (drop_I / drop_B) if (drop_I is not None and drop_B > 0) else None

        # Synergie / Superadditivitaet
        red_F = (1.0 - rr_F_vs_B) * 100 if rr_F_vs_B is not None else None
        red_G = (1.0 - rr_G_vs_B) * 100 if rr_G_vs_B is not None else None
        red_H = (1.0 - rr_H_vs_B) * 100 if rr_H_vs_B is not None else None
        red_all = (1.0 - (drop_A / drop_B)) * 100 if drop_B > 0 else None
        synergy_gap = (
            red_all - (red_F + red_G + red_H)
            if (red_all is not None and red_F is not None and red_G is not None and red_H is not None)
            else None
        )

        # Equalizer Effekt (First-Gen Schutz in A vs B)
        fg_gap_A = unis["A"]["first_gen_gap"]
        fg_gap_B = unis["B"]["first_gen_gap"]
        equalizer_gain = fg_gap_B - fg_gap_A

        sc_res = {
            "scenario_id": sc_id,
            "name": sc["name"],
            "dimension": sc["dim"],
            "n_studierende": n_studierende,
            "population_seed": population_seed,
            "config_sha256": compute_effective_sim_config_sha256(sc_cfgs[sc_id]),
            "dropout_A": drop_A,
            "dropout_B": drop_B,
            "dropout_C": drop_C,
            "dropout_D": drop_D,
            "dropout_E": drop_E,
            "dropout_F": drop_F,
            "dropout_G": drop_G,
            "dropout_H": drop_H,
            "dropout_I_rct_volume_control": drop_I,
            "dropout_B_t2_branched": drop_Bt2,
            "arr_total_A_vs_B_pp": round((drop_B - drop_A) * 100.0, 3),
            "arr_rct_volume_I_vs_B_pp": round((drop_B - drop_I) * 100.0, 3) if drop_I is not None else None,
            "arr_self_selection_allocation_A_vs_I_pp": round((drop_I - drop_A) * 100.0, 3) if drop_I is not None else None,
            "arr_post_t2_A_vs_Bt2_pp": round((drop_Bt2 - drop_A) * 100.0, 3) if drop_Bt2 is not None else None,
            "RR_B_vs_A": round(rr_B, 4) if rr_B is not None else None,
            "RR_C_vs_A": round(rr_C, 4) if rr_C is not None else None,
            "RR_D_vs_A": round(rr_D, 4) if rr_D is not None else None,
            "RR_E_vs_A": round(rr_E, 4) if rr_E is not None else None,
            "RR_F_vs_B_isol_fach": round(rr_F_vs_B, 4) if rr_F_vs_B is not None else None,
            "RR_G_vs_B_isol_uebf": round(rr_G_vs_B, 4) if rr_G_vs_B is not None else None,
            "RR_H_vs_B_isol_psych": round(rr_H_vs_B, 4) if rr_H_vs_B is not None else None,
            "RR_I_vs_B_rct_volume": round(rr_I_vs_B, 4) if rr_I_vs_B is not None else None,
            "protection_all_pct": round(red_all, 2) if red_all is not None else None,
            "protection_fach_pct": round(red_F, 2) if red_F is not None else None,
            "protection_uebf_pct": round(red_G, 2) if red_G is not None else None,
            "protection_psych_pct": round(red_H, 2) if red_H is not None else None,
            "synergy_gap_pct_pts": round(synergy_gap, 2) if synergy_gap is not None else None,
            "first_gen_gap_A": fg_gap_A,
            "first_gen_gap_B": fg_gap_B,
            "equalizer_gain_pct_pts": round(equalizer_gain * 100, 2),
            "modules_dropped_A": unis["A"]["total_modules_dropped"],
            "modules_dropped_B": unis["B"]["total_modules_dropped"],
            "support_participations_A": unis["A"].get("total_support_participations"),
            "support_participations_I": unis["I"].get("total_support_participations") if "I" in unis else None,
            "universes": unis
        }
        
        grid_summary.append(sc_res)
        
        # Speichern des Szenario-Einzelberichts
        sc_dir = out_dir / sc_id / "metrics"
        sc_dir.mkdir(parents=True, exist_ok=True)
        with open(sc_dir / "true_macro_effects.json", "w") as f:
            json.dump(sc_res, f, indent=2)

    # Gesamtergebnis speichern
    with open(metrics_dir / "full_sensitivity_grid_results.json", "w") as f:
        json.dump(grid_summary, f, indent=2)
        
    total_time = time.time() - start_total
    print(f"\n[OK] Gridsearch erfolgreich abgeschlossen in {total_time:.1f} Sekunden ({total_time/60:.2f} Minuten)!")
    print(f"[OK] Gespeichert unter {metrics_dir / 'full_sensitivity_grid_results.json'}")
    return grid_summary


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="DGP V5.1 Sensitivity Grid Generator")
    ap.add_argument("--n_studierende", type=int, default=50000)
    ap.add_argument("--population_seed", type=int, default=99999)
    ap.add_argument("--max_workers", type=int, default=5)
    ap.add_argument("--out_dir", type=str, default="data_v5_grid")
    ap.add_argument("--scenarios", nargs="*", default=None)
    args = ap.parse_args()
    run_full_sensitivity_grid(
        n_studierende=args.n_studierende,
        population_seed=args.population_seed,
        max_workers=args.max_workers,
        out_dir=Path(args.out_dir),
        scenario_filter=args.scenarios,
    )
