"""
AP 14.10 & AP 14.12 — PythonLXC Overnight Suite (Clean-Code Verification & 2-Variablen-Regel-Stresstest)
========================================================================================================
Zwei zerstörungsfreie Phasen für einen sauberen PythonLXC-Über-Nacht-Lauf (mit `--require_clean_code`):

  PHASE 1 (AP 14.10 — Clean-Code Canonical Verification):
    - Führt `S01_baseline` (`N = 50.000`, `Seed = 99999`) und `Encouragement-IV` (`N = 50.000`,
      `R = 100`, inkl. schwach-instrument-robustem Anderson-Rubin-95-%-KI) auf einem sauberen
      Git-Commit (`git_dirty_code = false`) in `outputs/clean_verify_v58/` aus.
    - Prüft numerisch die Übereinstimmung mit den publizierten V5.1-Referenzartefakten
      (`outputs/S01_baseline_v51/` & `outputs/iv_encouragement_v51/`) und schreibt einen
      maschinenprüfbaren Invarianzbericht (`clean_verification_diff.json`).

  PHASE 2 (AP 14.12 — Vorregistrierter Stresstest der 2-Variablen-Regel, R = 20 Seeds × 7 Regime):
    - Prüft systematisch die Falsifikationsgrenzen der akademischen 2-Variablen-Verwaltungsregel
      (`gpa_s1s2 + 0.5 * fails_s1s2`) gegenüber `ml_risk_score`, `dr_aipw_cate` und `pilot_regime_cate`
      über 4 Budgets (`5 %, 10 %, 15 %, 20 %`) und 7 vorab definierte Regime:
        R0_baseline_s01          : DGP V5.1 Standard-Basislinie
        R1_noise_double_s08      : Verdoppeltes Prüfungsrauschen (sigma_exam x 2)
        R2_noise_half_s07        : Halbiertes Prüfungsrauschen (sigma_exam x 0.5)
        R3_supp_double_s03       : Verdoppelte Förderwirkung (starke Heterogenität)
        R4_rct_uptake_s11        : Reine Zufallsteilnahme ohne Krisen-Selbstselektion
        R5_small_train_N1200     : Kleine Trainingskohorte (N_train = 1.200)
        R6_psychosocial_dominant : Adversarielles Regime (fachlich x 0.25, psychosozial x 2.5):
                                   Noten-/Fehlversuchs-Regel ist blind für psychosozialen Bedarf!
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from deepsupport.causal.iv_encouragement import run_iv_encouragement_benchmark
from deepsupport.data_engine.aggregate import aggregiere_daten
from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.causal_ground_truth_benchmark import main as run_causal_gt_main
from deepsupport.evaluation.table_renderer import (
    assert_clean_code_if_required,
    write_run_manifest,
)
from deepsupport.runners.run_overnight_extensions_v5 import _evaluate_branched_t2_custom
from deepsupport.simulation.sensitivity_grid import (
    UNIVERSES,
    _simulate_single_universe_worker,
    simulate_branched_landmark_universes,
)


RULE_STRESS_BUDGETS = (0.05, 0.10, 0.15, 0.20)

# Vorregistrierte Stresstest-Regime (AP 14.12)
PREREGISTERED_RULE_REGIMES: List[Dict[str, Any]] = [
    {
        "id": "R0_baseline_s01",
        "label": "Basislinie DGP V5.1 (Referenz)",
        "hypothesis": "Regel ≈ ML-Risiko bei 10 %; DR-AIPW führt bei 5–10 %, Regel führt bei 20 %.",
        "n_students": 20000,
        "max_train_n": None,
        "cfg_override": {},
    },
    {
        "id": "R1_noise_double_s08",
        "label": "Verdoppeltes Prüfungsrauschen (S08)",
        "hypothesis": "Bei hohem Notenrauschen bricht DR-AIPW ein, während Regel und ML-Risiko stabiler bleiben.",
        "n_students": 20000,
        "max_train_n": None,
        "cfg_override": {"gewicht_rauschen": round(float(CONFIG["gewicht_rauschen"]) * 2.0, 6)},
    },
    {
        "id": "R2_noise_half_s07",
        "label": "Halbiertes Prüfungsrauschen (S07)",
        "hypothesis": "Bei sauberem Notensignal wächst der Informationsgehalt der akademischen Historie für alle Lerner.",
        "n_students": 20000,
        "max_train_n": None,
        "cfg_override": {"gewicht_rauschen": round(float(CONFIG["gewicht_rauschen"]) * 0.5, 6)},
    },
    {
        "id": "R3_supp_double_s03",
        "label": "Verdoppelte Förderwirkung (S03)",
        "hypothesis": "Stärkere Effektheterogenität vergrößert den absoluten Vorsprung gezielter Allokation.",
        "n_students": 20000,
        "max_train_n": None,
        "cfg_override": {
            "gewicht_support_boost": round(float(CONFIG["gewicht_support_boost"]) * 2.0, 6),
            "support_boost_ueberfachlich_mot": round(float(CONFIG["support_boost_ueberfachlich_mot"]) * 2.0, 6),
            "support_boost_psychosozial_soz": round(float(CONFIG["support_boost_psychosozial_soz"]) * 2.0, 6),
        },
    },
    {
        "id": "R4_rct_uptake_s11",
        "label": "Zufallsteilnahme ohne Krisen-Selektion (S11)",
        "hypothesis": "Ohne Krisen-Selektion entfällt das Trainings-Confounding von DR-AIPW -> klarer Uplift-Vorsprung vor der Regel.",
        "n_students": 20000,
        "max_train_n": None,
        "cfg_override": {"rct_support_uptake": True},
    },
    {
        "id": "R5_small_train_N1200",
        "label": "Kleine Trainingskohorte (N_train = 1.200)",
        "hypothesis": "Bei kleinem N kippt DR-AIPW durch IPW-Varianz unter die varianzfreie 2-Variablen-Regel.",
        "n_students": 12000,
        "max_train_n": 1200,
        "cfg_override": {},
    },
    {
        "id": "R6_psychosocial_dominant",
        "label": "Adversariell: Psychosozial-dominant (fachlich ×0.25, psychosozial ×2.5)",
        "hypothesis": "Falsifikation der 2-Variablen-Regel: Wenn Wirkung primär psychosozial wirkt, verliert die reine Noten-/Fehlversuchs-Regel ihren Vorteil gegenüber ML-Risiko und Regime-Pilot.",
        "n_students": 20000,
        "max_train_n": None,
        "cfg_override": {
            "gewicht_support_boost": float(CONFIG.get("gewicht_support_boost", 0.15)) * 0.25,
            "support_boost_ueberfachlich_mot": float(CONFIG.get("support_boost_ueberfachlich_mot", 0.12)) * 0.5,
            "support_boost_psychosozial_soz": float(CONFIG.get("support_boost_psychosozial_soz", 0.12)) * 2.5,
            "support_boost_psychosozial_mot": float(CONFIG.get("support_boost_psychosozial_mot", 0.05)) * 2.5,
        },
    },
]


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _summ(vals: List[float]) -> Dict[str, Any]:
    arr = np.asarray(vals, dtype=float)
    if len(arr) == 0:
        return {"mean": None, "sd": None, "p2_5": None, "p97_5": None, "ci95_mean": None, "n": 0}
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


def run_phase1_clean_verification(out_root: Path, tmp_root: Path, max_workers: int, require_clean_code: bool) -> Dict[str, Any]:
    print("\n" + "=" * 84)
    print("  PHASE 1 (AP 14.10): CLEAN-CODE CANONICAL VERIFICATION (S01 N=50k + IV R=100)")
    print("=" * 84, flush=True)
    p1_dir = out_root / "clean_verify_v58"
    s01_out = p1_dir / "S01_baseline_v58"
    iv_out = p1_dir / "iv_encouragement_v58"
    s01_json = s01_out / "metrics" / "causal_ground_truth_benchmark.json"

    # 1A. S01_baseline (N=50.000, alle 10 Welten falls nicht vorhanden)
    s01_data_dir = PROJECT_ROOT / "data_v51_grid" / "S01_baseline"
    if not (s01_data_dir / "universe_A" / "abschluesse.csv").exists():
        s01_data_dir = tmp_root / "clean_S01_baseline"
        cfg_s01 = copy.deepcopy(CONFIG)
        cfg_s01["n_studierende"] = 50000
        for u_key in ("A", "B", "C", "D", "E", "F", "G", "H", "I"):
            _simulate_single_universe_worker(("clean_S01_baseline", u_key, UNIVERSES[u_key], cfg_s01, 99999, True, str(tmp_root)))
        aggregiere_daten(s01_data_dir / "universe_A", backend="duckdb")
        simulate_branched_landmark_universes(t0=2, cfg_override=cfg_s01, population_seed=99999, out_dir=s01_data_dir, save_csv=True)

    s01_res = run_causal_gt_main(
        scenario_dir=s01_data_dir,
        out_json=s01_json,
        population_seed=99999,
        n_boot=500,
        run_branched_t2=True,
        require_clean_code=require_clean_code,
    )

    # 1B. Encouragement-IV (N=50.000, R=100, inkl. Anderson-Rubin-95%-KI)
    iv_res = run_iv_encouragement_benchmark(
        n_students_ref=50000,
        n_seeds_mc=100,
        n_students_mc=20000,
        max_workers=max_workers,
        out_dir=iv_out,
        require_clean_code=require_clean_code,
    )

    # 1C. Numerischer Vergleich gegen eingefrorene V5.1-Referenzartefakte
    diff_report: Dict[str, Any] = {"s01_checks": {}, "iv_checks": {}, "all_matched": True}
    pub_s01_p = PROJECT_ROOT / "outputs" / "S01_baseline_v51" / "metrics" / "causal_ground_truth_benchmark.json"
    if pub_s01_p.exists():
        pub_s01 = json.loads(pub_s01_p.read_text(encoding="utf-8"))
        pub_gt = pub_s01["simulator_ground_truth"]
        new_gt = s01_res["simulator_ground_truth"]
        pub_nc = pub_gt.get("noncompletion_rates_h16") or pub_gt.get("dropout_rates") or pub_gt["_deprecated_compat_aliases"]["dropout_rates"]
        new_nc = new_gt.get("noncompletion_rates_h16") or new_gt.get("dropout_rates") or new_gt["_deprecated_compat_aliases"]["dropout_rates"]
        for k_u in ("A", "B", "I"):
            v_old = float(pub_nc[k_u])
            v_new = float(new_nc[k_u])
            d_abs = abs(v_new - v_old)
            diff_report["s01_checks"][f"noncompletion_rate_h16_{k_u}"] = {"published": v_old, "clean_verify": v_new, "abs_diff": round(d_abs, 8)}
            if d_abs > 1e-6:
                diff_report["all_matched"] = False

    pub_iv_p = PROJECT_ROOT / "outputs" / "iv_encouragement_v51" / "metrics" / "iv_encouragement_summary.json"
    if pub_iv_p.exists():
        pub_iv = json.loads(pub_iv_p.read_text(encoding="utf-8"))
        for k_iv in ("wald_iv", "twosls_adjusted"):
            v_old = float(pub_iv["reference_run"]["estimates"][k_iv]["effect_pp"])
            v_new = float(iv_res["reference_run"]["estimates"][k_iv]["effect_pp"])
            d_abs = abs(v_new - v_old)
            diff_report["iv_checks"][f"ref_{k_iv}_effect_pp"] = {
                "published": v_old,
                "clean_verify": v_new,
                "abs_diff": round(d_abs, 6),
                "anderson_rubin": iv_res["reference_run"]["estimates"][k_iv].get("anderson_rubin"),
            }
            if d_abs > 1e-4:
                diff_report["all_matched"] = False

    _atomic_write_json(p1_dir / "clean_verification_diff.json", diff_report)
    print(f"[OK] Phase 1 abgeschlossen | all_matched = {diff_report['all_matched']}", flush=True)
    return diff_report


def run_phase2_rule_stresstest(
    out_root: Path,
    tmp_root: Path,
    n_seeds: int,
    base_seed: int,
    require_clean_code: bool,
    n_students_override: Optional[int] = None,
    regime_filter: Optional[List[str]] = None,
    merge_existing: bool = False,
) -> Dict[str, Any]:
    from deepsupport.data_engine.config import validate_sim_config_keys

    indexed_regimes = [
        (idx, r)
        for idx, r in enumerate(PREREGISTERED_RULE_REGIMES)
        if (not regime_filter or r["id"] in regime_filter)
    ]
    # Fail-fast Validierung aller Regime-Overrides gegen den harten Config-Key-Vertrag (AP 15.1)
    for _, r in indexed_regimes:
        cfg_check = copy.deepcopy(CONFIG)
        cfg_check.update(r["cfg_override"])
        validate_sim_config_keys(cfg_check)

    print("\n" + "=" * 84)
    print(f"  PHASE 2 (AP 14.12): VORREGISTRIERTER 2-VARIABLEN-REGEL-STRESSTEST ({len(indexed_regimes)} REGIME x R={n_seeds})")
    print("=" * 84, flush=True)

    p2_dir = out_root / "stress_test_2var_rule_v51"
    per_cell_dir = p2_dir / "per_cell"
    per_cell_dir.mkdir(parents=True, exist_ok=True)
    hb_path = p2_dir / "logs" / "rule_stresstest_heartbeat.json"

    t0_all = time.time()
    total_steps = len(indexed_regimes) * int(n_seeds)
    done_steps = 0
    summary_file = p2_dir / "metrics" / "rule_stresstest_summary.json"
    regime_summaries: Dict[str, Any] = {}
    if merge_existing and summary_file.exists():
        prev_sum = json.loads(summary_file.read_text(encoding="utf-8"))
        regime_summaries = dict(prev_sum.get("regimes") or {})

    for reg_idx, reg in indexed_regimes:
        reg_id = reg["id"]
        eff_n_students = int(n_students_override) if n_students_override is not None else int(reg["n_students"])
        reg_records: List[Dict[str, Any]] = []
        # Seed-Blöcke strikt disjunkt mit Sicherheitsabstand >> 100 (verhindert population_seed+100 Kollisionen!)
        reg_base_seed = int(base_seed) + reg_idx * 1000

        for s_idx in range(int(n_seeds)):
            pop_seed = reg_base_seed + s_idx
            rec_file = per_cell_dir / reg_id / f"seed_{s_idx:02d}_{pop_seed}.json"
            if rec_file.exists():
                reg_records.append(json.loads(rec_file.read_text(encoding="utf-8")))
                done_steps += 1
                continue

            t0_c = time.time()
            scen_tag = f"{reg_id}_s{s_idx:02d}_{pop_seed}"
            scen_dir = tmp_root / scen_tag
            cfg_r = copy.deepcopy(CONFIG)
            cfg_r["n_studierende"] = eff_n_students
            cfg_r["log_every_n_studis"] = max(100000, eff_n_students + 1)
            cfg_r.update(reg["cfg_override"])

            _simulate_single_universe_worker((scen_tag, "A", UNIVERSES["A"], cfg_r, pop_seed, True, str(tmp_root)))
            aggregiere_daten(scen_dir / "universe_A", backend="duckdb")
            simulate_branched_landmark_universes(t0=2, cfg_override=cfg_r, population_seed=pop_seed, out_dir=scen_dir, save_csv=True)

            pol = _evaluate_branched_t2_custom(
                scen_dir,
                budgets=RULE_STRESS_BUDGETS,
                max_train_students=reg["max_train_n"],
                seed=42 + s_idx,
            )
            rec = {
                "regime_id": reg_id,
                "seed_idx": s_idx,
                "population_seed": pop_seed,
                "elapsed_s": round(time.time() - t0_c, 2),
                "budgets": {},
            }
            for b_frac in RULE_STRESS_BUDGETS:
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
                        "pilot_regime_minus_admin_2var": round(p1k["pilot_regime_cate"] - p1k["admin_rule_2var"], 4) if "pilot_regime_cate" in p1k else None,
                    },
                }

            _atomic_write_json(rec_file, rec)
            reg_records.append(rec)
            shutil.rmtree(scen_dir, ignore_errors=True)
            done_steps += 1
            _atomic_write_json(hb_path, {
                "status": "RUNNING",
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "current_regime": reg_id,
                "completed_steps": done_steps,
                "total_steps": total_steps,
                "progress_pct": round(100.0 * done_steps / max(1, total_steps), 1),
                "last_cell_s": rec["elapsed_s"],
            })
            b10 = rec["budgets"]["budget_10pct"]
            print(
                f"  [{done_steps:03d}/{total_steps:03d}] {reg_id} s={pop_seed}: "
                f"10% Rule={b10['prevented_per_1000']['admin_rule_2var']:.1f} | "
                f"ML-Risk={b10['prevented_per_1000']['ml_risk_score']:.1f} | "
                f"DR={b10['prevented_per_1000']['dr_aipw_cate']:.1f} | "
                f"Δ(DR-Rule)={b10['paired_deltas']['dr_aipw_minus_admin_2var']:+.1f} ({rec['elapsed_s']:.1f}s)",
                flush=True,
            )

        # Aggregiere Regime über alle R Seeds
        agg_budgets: Dict[str, Any] = {}
        for b_frac in RULE_STRESS_BUDGETS:
            b_key = f"budget_{int(round(b_frac * 100))}pct"
            agg_strats = {}
            for sk in ("random_lottery", "admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate", "pilot_regime_cate"):
                vals = [r["budgets"][b_key]["prevented_per_1000"][sk] for r in reg_records if sk in r["budgets"][b_key]["prevented_per_1000"]]
                if vals:
                    agg_strats[sk] = _summ(vals)
            agg_deltas = {}
            for dk in ("admin_2var_minus_ml_risk", "dr_aipw_minus_admin_2var", "t_learner_minus_admin_2var", "pilot_regime_minus_admin_2var"):
                vals = [r["budgets"][b_key]["paired_deltas"][dk] for r in reg_records if r["budgets"][b_key]["paired_deltas"].get(dk) is not None]
                if vals:
                    agg_deltas[dk] = _summ(vals)
            agg_budgets[b_key] = {"strategies_prevented_per_1000": agg_strats, "paired_deltas_per_1000": agg_deltas}

        regime_summaries[reg_id] = {
            "label": reg["label"],
            "preregistered_hypothesis": reg["hypothesis"],
            "n_students": reg["n_students"],
            "max_train_n": reg["max_train_n"],
            "n_completed_seeds": len(reg_records),
            "budgets": agg_budgets,
        }

    # Kanonische Reihenfolge gemäß PREREGISTERED_RULE_REGIMES wahren
    ordered_regimes = {
        r["id"]: regime_summaries[r["id"]]
        for r in PREREGISTERED_RULE_REGIMES
        if r["id"] in regime_summaries
    }
    summary = {
        "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
        "endpoint": "y_noncompletion_h16",
        "n_seeds_per_regime": int(n_seeds),
        "total_elapsed_s": round(time.time() - t0_all, 2),
        "regimes": ordered_regimes,
    }
    _atomic_write_json(p2_dir / "metrics" / "rule_stresstest_summary.json", summary)
    _atomic_write_json(hb_path, {
        "status": "COMPLETED",
        "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "completed_steps": done_steps,
        "total_steps": total_steps,
        "progress_pct": 100.0,
    })
    write_run_manifest(
        p2_dir,
        run_id="ap14_12_preregistered_2var_rule_stresstest_v51",
        dgp_version=str(CONFIG.get("dgp_version", "5.1")),
        config=CONFIG,
        population_seed=int(base_seed),
        split_seed=42,
        n_students=20000,
        project_root=PROJECT_ROOT,
        require_clean_code=require_clean_code,
        extra={"n_regimes": len(PREREGISTERED_RULE_REGIMES), "n_seeds_per_regime": int(n_seeds)},
    )
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="DeepSupport V5.8 (AP 14.10 & AP 14.12) PythonLXC Overnight Suite")
    ap.add_argument("--skip_phase1", action="store_true")
    ap.add_argument("--skip_phase2", action="store_true")
    ap.add_argument("--n_seeds_rule", type=int, default=20)
    ap.add_argument("--n_students_override", type=int, default=None, help="Optionales N-Override für schnelle Smoke-Tests")
    ap.add_argument("--regimes", type=str, default=None, help="Optional: kommagetrennte Regime-IDs für Teil-/Smoke-Tests")
    ap.add_argument("--merge_existing", action="store_true", help="Erhält bereits berechnete andere Regime im bestehenden summary-JSON")
    ap.add_argument("--base_seed_rule", type=int, default=50000)
    ap.add_argument("--max_workers", type=int, default=5)
    ap.add_argument("--out_root", type=str, default="outputs")
    ap.add_argument("--tmp_root", type=str, default="data_v51_overnight_tmp/lxc_v58")
    ap.add_argument("--require_clean_code", action="store_true")
    args = ap.parse_args()

    assert_clean_code_if_required(PROJECT_ROOT, require_clean_code=bool(args.require_clean_code))
    out_root = (PROJECT_ROOT / args.out_root).resolve() if not Path(args.out_root).is_absolute() else Path(args.out_root)
    tmp_root = (PROJECT_ROOT / args.tmp_root).resolve() if not Path(args.tmp_root).is_absolute() else Path(args.tmp_root)
    tmp_root.mkdir(parents=True, exist_ok=True)

    if not args.skip_phase1:
        run_phase1_clean_verification(out_root, tmp_root, max_workers=args.max_workers, require_clean_code=bool(args.require_clean_code))
    if not args.skip_phase2:
        reg_filter = [x.strip() for x in args.regimes.split(",") if x.strip()] if args.regimes else None
        run_phase2_rule_stresstest(
            out_root,
            tmp_root,
            n_seeds=args.n_seeds_rule,
            base_seed=args.base_seed_rule,
            require_clean_code=bool(args.require_clean_code),
            n_students_override=args.n_students_override,
            regime_filter=reg_filter,
            merge_existing=bool(args.merge_existing),
        )


if __name__ == "__main__":
    main()
