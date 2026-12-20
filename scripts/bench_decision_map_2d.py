"""
AP 16.9 (Release v5.10.0) — 2D-Entscheidungskarte: 2-Variablen-Regel vs. Priorisierungsscores
=============================================================================================
Systematische 16-Zellen-Erweiterung des AP-14.12-Stresstests fuer einen sauberen PythonLXC-
Ueber-Nacht-Lauf (`--require_clean_code`):

  Achse 1 — Pruefungsrauschen (`gewicht_rauschen` relativ zur DGP-V5.1-Basislinie):
    noise_scale in {0.5, 1.0, 1.5, 2.0}

  Achse 2 — Kanal-Mix-Interpolation `alpha` zwischen `R0_baseline_s01` (alpha=0.0)
            und `R6_psychosocial_dominant` (alpha=1.0):
    alpha in {0.0, 1/3, 2/3, 1.0}
      - gewicht_support_boost           * (1.0 - 0.75 * alpha)   # 1.00 -> 0.25
      - support_boost_ueberfachlich_mot * (1.0 - 0.50 * alpha)   # 1.00 -> 0.50
      - support_boost_psychosozial_soz  * (1.0 + 1.50 * alpha)   # 1.00 -> 2.50
      - support_boost_psychosozial_mot  * (1.0 + 1.50 * alpha)   # 1.00 -> 2.50

Pro Zelle werden standardmaessig `R = 10` unabhaengige Populations-Seeds simuliert
(`population_seed = 60000 + cell_idx * 1000 + r`, garantiert kollisionsfrei gegenueber
`population_seed + 100` und disjunkt zu allen bisherigen Multi-Seed-Bloecken).

Ausgaben:
  - `outputs/decision_map_2var_vs_uplift_v51/per_cell/<cell_id>/seed_<r>_<seed>.json`
  - `outputs/decision_map_2var_vs_uplift_v51/metrics/decision_map_summary.json`
  - `outputs/decision_map_2var_vs_uplift_v51/logs/decision_map_heartbeat.json`
  - `outputs/decision_map_2var_vs_uplift_v51/run_manifest.json`
  - `docs/assets/decision_map_2var_vs_uplift_v51.svg`
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
import os
from pathlib import Path
import shutil
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG, validate_sim_config_keys
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    read_package_version,
    write_run_manifest,
)
from deepsupport.runners.run_overnight_extensions_v5 import _evaluate_branched_t2_custom
from deepsupport.simulation.sensitivity_grid import (
    UNIVERSES,
    _simulate_single_universe_worker,
    simulate_branched_landmark_universes,
)


DECISION_MAP_BUDGETS: Tuple[float, ...] = (0.05, 0.10, 0.15, 0.20)
NOISE_SCALES: Tuple[float, ...] = (0.5, 1.0, 1.5, 2.0)
CHANNEL_MIX_ALPHAS: Tuple[float, ...] = (0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0)
DEFAULT_BASE_SEED: int = 60000


def build_decision_map_grid() -> List[Dict[str, Any]]:
    """Erzeugt das kanonische 4x4-Entscheidungsgitter und prueft alle Config-Schluessel."""
    cells: List[Dict[str, Any]] = []
    base_noise = float(CONFIG["gewicht_rauschen"])
    base_fach = float(CONFIG["gewicht_support_boost"])
    base_uebf = float(CONFIG["support_boost_ueberfachlich_mot"])
    base_psych_soz = float(CONFIG["support_boost_psychosozial_soz"])
    base_psych_mot = float(CONFIG["support_boost_psychosozial_mot"])

    idx = 0
    for r_idx, n_scale in enumerate(NOISE_SCALES):
        for c_idx, alpha in enumerate(CHANNEL_MIX_ALPHAS):
            n_tag = f"{int(round(n_scale * 10)):02d}"
            a_tag = f"{int(round(alpha * 100)):03d}"
            cell_id = f"C{r_idx}{c_idx}_n{n_tag}_a{a_tag}"
            cfg_override = {
                "gewicht_rauschen": round(base_noise * n_scale, 6),
                "gewicht_support_boost": round(base_fach * (1.0 - 0.75 * alpha), 6),
                "support_boost_ueberfachlich_mot": round(base_uebf * (1.0 - 0.50 * alpha), 6),
                "support_boost_psychosozial_soz": round(base_psych_soz * (1.0 + 1.50 * alpha), 6),
                "support_boost_psychosozial_mot": round(base_psych_mot * (1.0 + 1.50 * alpha), 6),
            }
            cfg_check = copy.deepcopy(CONFIG)
            cfg_check.update(cfg_override)
            validate_sim_config_keys(cfg_check)
            cells.append(
                {
                    "cell_idx": idx,
                    "row_idx": r_idx,
                    "col_idx": c_idx,
                    "cell_id": cell_id,
                    "noise_scale": float(n_scale),
                    "channel_mix_alpha": round(float(alpha), 4),
                    "cfg_override": cfg_override,
                }
            )
            idx += 1
    return cells


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _summ(vals: List[float]) -> Dict[str, Any]:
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
        "mean": round(mean_v, 3),
        "sd": round(sd_v, 3) if sd_v is not None else None,
        "p2_5": round(float(np.percentile(arr, 2.5)), 3),
        "p97_5": round(float(np.percentile(arr, 97.5)), 3),
        "ci95_mean": [round(mean_v - 1.96 * se_v, 3), round(mean_v + 1.96 * se_v, 3)] if se_v is not None else None,
        "share_gt_0_pct": round(100.0 * float(np.mean(arr > 0.0)), 1),
        "n": int(len(arr)),
    }


def _run_single_cell_seed_worker(job: Tuple[Dict[str, Any], int, int, int, str, str]) -> Dict[str, Any]:
    """Fuehrt exakt eine (Zelle, Seed)-Kombination isoliert aus und speichert atomar."""
    cell, s_idx, pop_seed, n_students, per_cell_root_s, tmp_root_s = job
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"

    cell_id = cell["cell_id"]
    rec_file = Path(per_cell_root_s) / cell_id / f"seed_{s_idx:02d}_{pop_seed}.json"
    if rec_file.exists():
        return json.loads(rec_file.read_text(encoding="utf-8"))

    t0 = time.time()
    tmp_root = Path(tmp_root_s)
    scen_tag = f"dm_{cell_id}_s{s_idx:02d}_{pop_seed}"
    scen_dir = tmp_root / scen_tag
    scen_dir.mkdir(parents=True, exist_ok=True)

    try:
        cfg_r = copy.deepcopy(CONFIG)
        cfg_r["n_studierende"] = int(n_students)
        cfg_r["log_every_n_studis"] = max(100000, int(n_students) + 1)
        cfg_r.update(cell["cfg_override"])
        validate_sim_config_keys(cfg_r)

        _simulate_single_universe_worker((scen_tag, "A", UNIVERSES["A"], cfg_r, pop_seed, True, str(tmp_root)))
        aggregiere_daten(scen_dir / "universe_A", backend="duckdb")
        simulate_branched_landmark_universes(
            t0=2,
            cfg_override=cfg_r,
            population_seed=pop_seed,
            out_dir=scen_dir,
            save_csv=True,
        )
        pol = _evaluate_branched_t2_custom(
            scen_dir,
            budgets=DECISION_MAP_BUDGETS,
            max_train_students=None,
            seed=42 + s_idx,
        )

        rec: Dict[str, Any] = {
            "cell_id": cell_id,
            "cell_idx": int(cell["cell_idx"]),
            "noise_scale": float(cell["noise_scale"]),
            "channel_mix_alpha": float(cell["channel_mix_alpha"]),
            "seed_idx": int(s_idx),
            "population_seed": int(pop_seed),
            "n_students": int(n_students),
            "elapsed_s": round(time.time() - t0, 2),
            "budgets": {},
        }
        for b_frac in DECISION_MAP_BUDGETS:
            b_key = f"budget_{int(round(b_frac * 100))}pct"
            b_blk = pol["policies_by_budget"][b_key]
            p1k = {
                sk: float(b_blk[sk]["prevented_per_1000_eligible"])
                for sk in (
                    "random_lottery",
                    "admin_rule_2var",
                    "ml_risk_score",
                    "t_learner_cate",
                    "dr_aipw_cate",
                    "pilot_regime_cate",
                )
                if sk in b_blk and isinstance(b_blk[sk], dict)
            }
            rec["budgets"][b_key] = {
                "prevented_per_1000": p1k,
                "paired_deltas": {
                    "admin_2var_minus_ml_risk": round(p1k["admin_rule_2var"] - p1k["ml_risk_score"], 4),
                    "dr_aipw_minus_admin_2var": round(p1k["dr_aipw_cate"] - p1k["admin_rule_2var"], 4),
                    "t_learner_minus_admin_2var": round(p1k["t_learner_cate"] - p1k["admin_rule_2var"], 4),
                    "pilot_regime_minus_admin_2var": (
                        round(p1k["pilot_regime_cate"] - p1k["admin_rule_2var"], 4)
                        if "pilot_regime_cate" in p1k
                        else None
                    ),
                },
            }
        _atomic_write_json(rec_file, rec)
        return rec
    finally:
        shutil.rmtree(scen_dir, ignore_errors=True)


def _diverging_hex(val: Optional[float], vmax: float = 6.0) -> str:
    """Blau (positiver Vorsprung Score > Regel) <-> Weiss (0) <-> Orange/Rot (Regel > Score)."""
    if val is None:
        return "#E2E8F0"
    t = max(-1.0, min(1.0, float(val) / max(1e-6, vmax)))
    if t >= 0.0:
        # #FFFFFF -> #1D4ED8
        r = int(round(255 - t * (255 - 37)))
        g = int(round(255 - t * (255 - 99)))
        b = int(round(255 - t * (255 - 235)))
    else:
        u = -t
        # #FFFFFF -> #DC2626
        r = int(round(255 - u * (255 - 220)))
        g = int(round(255 - u * (255 - 38)))
        b = int(round(255 - u * (255 - 38)))
    return f"#{r:02X}{g:02X}{b:02X}"


def render_decision_map_svg(summary: Dict[str, Any], out_svg: Path) -> Path:
    """Rendert eine deterministische 2-Panel-SVG-Heatmap (10% Budget: DR-Regel & Pilot-Regel)."""
    cells = summary.get("cells") or {}
    n_seeds = summary.get("n_seeds_per_cell", 0)
    pkg_ver = read_package_version()

    w, h = 1040, 500
    cell_w, cell_h = 92, 66
    panel_x = [115, 590]
    top_y = 128

    alpha_labels = ["0,00 (R0)", "0,33", "0,67", "1,00 (R6)"]
    noise_labels = ["×0,5", "×1,0", "×1,5", "×2,0"]

    panels = [
        ("dr_aipw_minus_admin_2var", "A: Beobachtungs-DR − 2-Var.-Regel (10 % Kontingent)"),
        ("pilot_regime_minus_admin_2var", "B: 50/50-Regime-Pilot − 2-Var.-Regel (10 % Kontingent)"),
    ]

    # Symmetrische Farbskala aus den beobachteten Werten
    abs_vals: List[float] = []
    for c_data in cells.values():
        b10 = (c_data.get("budgets") or {}).get("budget_10pct") or {}
        pd_blk = b10.get("paired_deltas_per_1000") or {}
        for dk, _ in panels:
            mv = (pd_blk.get(dk) or {}).get("mean")
            if mv is not None:
                abs_vals.append(abs(float(mv)))
    vmax = max(4.0, round(max(abs_vals, default=6.0) * 1.15, 1))

    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="system-ui,-apple-system,Segoe UI,Roboto,sans-serif">',
        f'  <rect width="{w}" height="{h}" fill="#FFFFFF"/>',
        f'  <text x="{w // 2}" y="34" text-anchor="middle" font-size="18" font-weight="700" fill="#0F172A">DeepSupport v{pkg_ver} (DGP V5.1): 2D-Entscheidungskarte — 2-Variablen-Regel vs. Priorisierungsscores</text>',
        f'  <text x="{w // 2}" y="56" text-anchor="middle" font-size="12.5" fill="#475569">Gepaarte Differenz verhinderter Nicht-Abschlüsse pro 1.000 Berechtigte bei 10 % Budget (R = {n_seeds} Seeds je Zelle; Endpunkt y_noncompletion_h16)</text>',
    ]

    # Gitter-Lookup (row_idx, col_idx) -> cell_data
    by_rc: Dict[Tuple[int, int], Dict[str, Any]] = {}
    for c_data in cells.values():
        by_rc[(int(c_data["row_idx"]), int(c_data["col_idx"]))] = c_data

    for p_idx, (delta_key, p_title) in enumerate(panels):
        px = panel_x[p_idx]
        svg.append(
            f'  <text x="{px + 2 * cell_w}" y="92" text-anchor="middle" font-size="14" font-weight="700" fill="#1E293B">{p_title}</text>'
        )
        # Spaltenbeschriftungen
        for c_idx, a_lab in enumerate(alpha_labels):
            cx = px + c_idx * cell_w + cell_w // 2
            svg.append(
                f'  <text x="{cx}" y="{top_y - 12}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#334155">{a_lab}</text>'
            )
        # Zeilenbeschriftungen
        for r_idx, n_lab in enumerate(noise_labels):
            cy = top_y + r_idx * cell_h + cell_h // 2 + 4
            svg.append(
                f'  <text x="{px - 10}" y="{cy}" text-anchor="end" font-size="11.5" font-weight="600" fill="#334155">{n_lab}</text>'
            )
        svg.append(
            f'  <text x="{px - 58}" y="{top_y + 2 * cell_h}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#475569" transform="rotate(-90 {px - 58} {top_y + 2 * cell_h})">Prüfungsrauschen</text>'
        )
        svg.append(
            f'  <text x="{px + 2 * cell_w}" y="{top_y + 4 * cell_h + 28}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#475569">Kanal-Mix α (0 = Basislinie R0 → 1 = Psychosozial-dominant R6)</text>'
        )

        for r_idx in range(len(NOISE_SCALES)):
            for c_idx in range(len(CHANNEL_MIX_ALPHAS)):
                x0 = px + c_idx * cell_w
                y0 = top_y + r_idx * cell_h
                c_data = by_rc.get((r_idx, c_idx))
                mv: Optional[float] = None
                pct_pos: Optional[float] = None
                if c_data is not None:
                    blk = ((c_data.get("budgets") or {}).get("budget_10pct") or {}).get("paired_deltas_per_1000") or {}
                    stat = blk.get(delta_key) or {}
                    mv = stat.get("mean")
                    pct_pos = stat.get("share_gt_0_pct")
                fill = _diverging_hex(mv, vmax=vmax)
                text_col = "#FFFFFF" if (mv is not None and abs(float(mv)) > 0.55 * vmax) else "#0F172A"
                sub_col = "#E2E8F0" if text_col == "#FFFFFF" else "#475569"
                svg.append(
                    f'  <rect x="{x0}" y="{y0}" width="{cell_w - 4}" height="{cell_h - 4}" rx="6" fill="{fill}" stroke="#CBD5E1" stroke-width="1"/>'
                )
                if mv is not None:
                    val_s = f"{float(mv):+.1f}".replace(".", ",")
                    pct_s = f"{int(round(float(pct_pos)))} % &gt; 0" if pct_pos is not None else "—"
                else:
                    val_s = "—"
                    pct_s = "ausstehend"
                svg.append(
                    f'  <text x="{x0 + (cell_w - 4) // 2}" y="{y0 + 28}" text-anchor="middle" font-size="14" font-weight="700" fill="{text_col}">{val_s}</text>'
                )
                svg.append(
                    f'  <text x="{x0 + (cell_w - 4) // 2}" y="{y0 + 47}" text-anchor="middle" font-size="10.5" fill="{sub_col}">{pct_s}</text>'
                )

    # Legende unten
    leg_y = 452
    svg.extend(
        [
            f'  <rect x="260" y="{leg_y - 12}" width="18" height="14" rx="3" fill="#2563EB" stroke="#CBD5E1"/>',
            f'  <text x="284" y="{leg_y}" font-size="11.5" fill="#334155">Blau (&gt; 0): Priorisierungsscore schlägt 2-Variablen-Regel</text>',
            f'  <rect x="615" y="{leg_y - 12}" width="18" height="14" rx="3" fill="#DC2626" stroke="#CBD5E1"/>',
            f'  <text x="639" y="{leg_y}" font-size="11.5" fill="#334155">Rot (&lt; 0): 2-Variablen-Regel liegt vorn</text>',
            f'  <text x="{w // 2}" y="484" text-anchor="middle" font-size="10.5" fill="#64748B">Synthetischer Simulator DGP V5.1 (keine empirische Hochschulstudie) · Farbskala symmetrisch ±{vmax:.1f} pro 1.000 · Quelle: outputs/decision_map_2var_vs_uplift_v51/metrics/decision_map_summary.json</text>',
            "</svg>",
        ]
    )
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text("\n".join(svg), encoding="utf-8")
    return out_svg


def run_decision_map(
    out_dir: Path,
    tmp_root: Path,
    n_seeds: int = 10,
    n_students: int = 20000,
    base_seed: int = DEFAULT_BASE_SEED,
    max_workers: int = 4,
    cell_filter: Optional[List[str]] = None,
    require_clean_code: bool = False,
    out_svg: Optional[Path] = None,
) -> Dict[str, Any]:
    assert_clean_code_if_required(PROJECT_ROOT, require_clean_code)
    grid = build_decision_map_grid()
    selected_cells = [c for c in grid if (not cell_filter or c["cell_id"] in cell_filter)]
    if not selected_cells:
        raise ValueError(f"Keine gueltigen Zellen fuer Filter: {cell_filter}")

    # Seed-Offset-+100-Kollisions-Guard vor dem Lauf
    all_seeds = [int(base_seed) + int(c["cell_idx"]) * 1000 + r for c in selected_cells for r in range(int(n_seeds))]
    s_set = set(all_seeds)
    if len(s_set) != len(all_seeds) or any((s + 100) in s_set for s in all_seeds):
        raise ValueError("Seed-Kollision (inkl. population_seed+100-Guard) erkannt!")

    per_cell_dir = out_dir / "per_cell"
    per_cell_dir.mkdir(parents=True, exist_ok=True)
    hb_path = out_dir / "logs" / "decision_map_heartbeat.json"

    jobs: List[Tuple[Dict[str, Any], int, int, int, str, str]] = []
    cached_records: Dict[str, List[Dict[str, Any]]] = {c["cell_id"]: [] for c in selected_cells}
    for c in selected_cells:
        c_base = int(base_seed) + int(c["cell_idx"]) * 1000
        for r in range(int(n_seeds)):
            pop_seed = c_base + r
            rec_file = per_cell_dir / c["cell_id"] / f"seed_{r:02d}_{pop_seed}.json"
            if rec_file.exists():
                cached_records[c["cell_id"]].append(json.loads(rec_file.read_text(encoding="utf-8")))
            else:
                jobs.append((c, r, pop_seed, int(n_students), str(per_cell_dir), str(tmp_root)))

    total_steps = len(selected_cells) * int(n_seeds)
    done_steps = sum(len(v) for v in cached_records.values())
    t0_all = time.time()

    print("\n" + "=" * 86)
    print(f"  DEEPSUPPORT v{read_package_version()} (AP 16.9): 2D-ENTSCHEIDUNGSKARTE ({len(selected_cells)} Zellen x R={n_seeds}, N={n_students})")
    print(f"  Bereits gecacht: {done_steps}/{total_steps} | Offen: {len(jobs)} | Worker: {max_workers}")
    print("=" * 86, flush=True)

    def _record_done(rec: Dict[str, Any]) -> None:
        nonlocal done_steps
        cached_records[rec["cell_id"]].append(rec)
        done_steps += 1
        elapsed_all = time.time() - t0_all
        rem = total_steps - done_steps
        eta_min = (elapsed_all / max(1, done_steps - (total_steps - len(jobs)))) * rem / 60.0 if done_steps > (total_steps - len(jobs)) else None
        _atomic_write_json(
            hb_path,
            {
                "status": "RUNNING",
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "last_cell": rec["cell_id"],
                "completed_steps": done_steps,
                "total_steps": total_steps,
                "progress_pct": round(100.0 * done_steps / max(1, total_steps), 1),
                "last_step_s": rec["elapsed_s"],
                "eta_minutes": round(eta_min, 1) if eta_min is not None else None,
            },
        )
        b10 = rec["budgets"]["budget_10pct"]
        print(
            f"  [{done_steps:03d}/{total_steps:03d}] {rec['cell_id']} s={rec['population_seed']}: "
            f"10% Rule={b10['prevented_per_1000']['admin_rule_2var']:.1f} | "
            f"DR={b10['prevented_per_1000']['dr_aipw_cate']:.1f} | "
            f"Pilot={b10['prevented_per_1000'].get('pilot_regime_cate', float('nan')):.1f} | "
            f"Δ(DR-Rule)={b10['paired_deltas']['dr_aipw_minus_admin_2var']:+.1f} ({rec['elapsed_s']:.1f}s)",
            flush=True,
        )

    if jobs:
        if int(max_workers) <= 1 or len(jobs) == 1:
            for j in jobs:
                _record_done(_run_single_cell_seed_worker(j))
        else:
            with ProcessPoolExecutor(max_workers=int(max_workers)) as ex:
                futs = [ex.submit(_run_single_cell_seed_worker, j) for j in jobs]
                for fut in as_completed(futs):
                    _record_done(fut.result())

    # Aggregiere alle Zellen in kanonischer Reihenfolge
    cells_summary: Dict[str, Any] = {}
    for c in selected_cells:
        cid = c["cell_id"]
        recs = sorted(cached_records[cid], key=lambda x: int(x["seed_idx"]))
        agg_budgets: Dict[str, Any] = {}
        for b_frac in DECISION_MAP_BUDGETS:
            b_key = f"budget_{int(round(b_frac * 100))}pct"
            agg_strats = {}
            for sk in ("random_lottery", "admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate", "pilot_regime_cate"):
                vals = [r["budgets"][b_key]["prevented_per_1000"][sk] for r in recs if sk in r["budgets"][b_key]["prevented_per_1000"]]
                if vals:
                    agg_strats[sk] = _summ(vals)
            agg_deltas = {}
            for dk in ("admin_2var_minus_ml_risk", "dr_aipw_minus_admin_2var", "t_learner_minus_admin_2var", "pilot_regime_minus_admin_2var"):
                vals = [r["budgets"][b_key]["paired_deltas"][dk] for r in recs if r["budgets"][b_key]["paired_deltas"].get(dk) is not None]
                if vals:
                    agg_deltas[dk] = _summ(vals)
            agg_budgets[b_key] = {
                "strategies_prevented_per_1000": agg_strats,
                "paired_deltas_per_1000": agg_deltas,
            }
        cells_summary[cid] = {
            "cell_idx": int(c["cell_idx"]),
            "row_idx": int(c["row_idx"]),
            "col_idx": int(c["col_idx"]),
            "noise_scale": float(c["noise_scale"]),
            "channel_mix_alpha": float(c["channel_mix_alpha"]),
            "cfg_override": c["cfg_override"],
            "n_completed_seeds": len(recs),
            "budgets": agg_budgets,
        }

    summary = {
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "package_version": read_package_version(),
        "endpoint": "y_noncompletion_h16",
        "grid_axes": {
            "noise_scales": list(NOISE_SCALES),
            "channel_mix_alphas": [round(a, 4) for a in CHANNEL_MIX_ALPHAS],
        },
        "n_cells": len(cells_summary),
        "n_seeds_per_cell": int(n_seeds),
        "n_students_per_seed": int(n_students),
        "base_seed": int(base_seed),
        "total_elapsed_s": round(time.time() - t0_all, 2),
        "cells": cells_summary,
    }
    _atomic_write_json(out_dir / "metrics" / "decision_map_summary.json", summary)
    _atomic_write_json(
        hb_path,
        {
            "status": "COMPLETED",
            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "completed_steps": done_steps,
            "total_steps": total_steps,
            "progress_pct": 100.0,
            "total_elapsed_s": summary["total_elapsed_s"],
        },
    )
    write_run_manifest(
        out_dir,
        run_id="ap16_9_decision_map_2var_vs_uplift_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=int(base_seed),
        split_seed=42,
        n_students=int(n_students),
        project_root=PROJECT_ROOT,
        require_clean_code=require_clean_code,
        extra={"n_cells": len(cells_summary), "n_seeds_per_cell": int(n_seeds)},
    )
    if out_svg is not None:
        render_decision_map_svg(summary, out_svg)
        print(f"[OK] Heatmap gerendert: {out_svg}", flush=True)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="AP 16.9: 2D-Entscheidungskarte 2-Var.-Regel vs. Priorisierungsscores.")
    parser.add_argument("--out_dir", type=str, default=str(PROJECT_ROOT / "outputs" / "decision_map_2var_vs_uplift_v51"))
    parser.add_argument("--tmp_root", type=str, default=str(PROJECT_ROOT / "outputs" / "_tmp_decision_map_v510"))
    parser.add_argument("--out_svg", type=str, default=str(PROJECT_ROOT / "docs" / "assets" / "decision_map_2var_vs_uplift_v51.svg"))
    parser.add_argument("--n_seeds", type=int, default=10)
    parser.add_argument("--n_students", type=int, default=20000)
    parser.add_argument("--base_seed", type=int, default=DEFAULT_BASE_SEED)
    parser.add_argument("--max_workers", type=int, default=4)
    parser.add_argument("--cells", type=str, default="", help="Optionale kommagetrennte Liste von cell_ids.")
    parser.add_argument("--require_clean_code", action="store_true")
    parser.add_argument("--svg_only", action="store_true", help="Rendert nur die SVG-Heatmap aus vorhandenem Summary-JSON.")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_svg = Path(args.out_svg) if args.out_svg else None

    if args.svg_only:
        sum_p = out_dir / "metrics" / "decision_map_summary.json"
        if not sum_p.exists():
            raise FileNotFoundError(f"Summary-JSON nicht gefunden: {sum_p}")
        summary = json.loads(sum_p.read_text(encoding="utf-8"))
        if out_svg is not None:
            render_decision_map_svg(summary, out_svg)
            print(f"[OK] Heatmap aus JSON gerendert: {out_svg}")
        return

    cell_filter = [x.strip() for x in args.cells.split(",") if x.strip()] if args.cells else None
    run_decision_map(
        out_dir=out_dir,
        tmp_root=Path(args.tmp_root),
        n_seeds=args.n_seeds,
        n_students=args.n_students,
        base_seed=args.base_seed,
        max_workers=args.max_workers,
        cell_filter=cell_filter,
        require_clean_code=bool(args.require_clean_code),
        out_svg=out_svg,
    )


if __name__ == "__main__":
    main()
