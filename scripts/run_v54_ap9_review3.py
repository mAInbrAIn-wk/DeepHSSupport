"""
Konsolidierungs- & Verifikations-Pipeline für DeepSupport V5.4 (AP 9 — Review #3 Fixes)
=======================================================================================
Führt sämtliche Daten-Upgrades, Neuberechnungen, Berichts-/SVG-Renderings und
Qualitätsprüfungen für `AP 9.1` bis `AP 9.5` in einem einzigen deterministischen
Batch-Durchlauf aus:
  1. Upgrade von `data_v5_grid/S01_baseline/universe_*/generation_metadata.json` auf
     Schema 1.1 (`population_seed=99999`, `cohort_sha256`, `config_sha256`, sanitisierte
     Skriptpfade), Erzeugung des validierten `branched_landmark_t2.meta.json`-Sidecars
     und Neuauswertung von `causal_ground_truth_benchmark.json` auf `S01_baseline`
     (`pilot_regime_cate`, exakte hypergeometrische Lotterie, `oracle_features_paired_learner`,
     `full_access_vs_no_access_arr_pp` vs. `theoretical_max_positive_arr_pp`, `design_card`).
  2. Exakte Berechnung der realisierten Förderstunden (`total_realized_hours` nach `kosten_h`
     in `SUPPORT_ANGEBOTE`) für `Welt A`, `Welt I` und `Welt I_vol` (`N = 50.000`, `Seed = 99999`)
     in `outputs/S01_baseline_v5/metrics/world_I_realized_volume_audit.json`.
  3. Parallele Aktualisierung aller 20 Seeds der Multi-Seed-Budgetkurve (`STAGE2_JSON`:
     `5 %..30 %` Kontingent) inkl. `pilot_regime_cate`, analytischer Lotterie und
     `pilot_regime_minus_dr_aipw`.
  4. Aktualisierung von `outputs/quickstart_demo_v5/` (`quickstart_summary.json`, dynamische
     `demo_note`), Pfad-Sanitisierung & Manifest-Ergänzung sowie Neu-Rendering von
     `docs/assets/policy_budget_crossover_v5.svg` und allen 6 aktiven Referenzdokumenten.
  5. Strenge End-to-End-Verifikation (`pytest`, `provenance_auditor --strict` mit
     Token-Scope `@prov-const` & Integer-Audit, `prose_auditor --strict`, XML-SVG-Check
     und Repository-weiter Markdown-Link-Check).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Tuple
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
for _p in (str(REPO_ROOT), str(SRC_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _init_worker_single_thread() -> None:
    for ev in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[ev] = "1"


def step1_upgrade_s01_metadata_and_refresh_causal_benchmark() -> Dict[str, Any]:
    print("\n[1/5] Aktualisiere S01_baseline Metadaten (Schema 1.1 + SHA-256) & causal_ground_truth_benchmark.json ...")
    from deepsupport.evaluation.causal_ground_truth_benchmark import main as bench_main
    from deepsupport.simulation.export import (
        _sanitize_script_path,
        compute_cohort_sha256,
        compute_effective_sim_config_sha256,
    )
    from deepsupport.simulation.sensitivity_grid import get_or_create_validated_branched_landmark

    s01_dir = REPO_ROOT / "data_v5_grid" / "S01_baseline"
    upgraded = 0
    for u_dir in sorted(s01_dir.glob("universe_*")):
        if not u_dir.is_dir():
            continue
        meta_p = u_dir / "generation_metadata.json"
        if not meta_p.exists():
            continue
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        cfg = meta.get("config", {})
        meta["schema_version"] = "1.1"
        meta["population_seed"] = 99999
        meta["config_sha256"] = compute_effective_sim_config_sha256(cfg)
        meta["cohort_sha256"] = compute_cohort_sha256(u_dir)
        if isinstance(meta.get("extra_info"), dict):
            meta["extra_info"]["population_seed"] = 99999
        if isinstance(meta.get("environment"), dict) and meta["environment"].get("executable"):
            meta["environment"]["executable"] = Path(str(meta["environment"]["executable"])).name
        if isinstance(meta.get("generator"), dict):
            for gk in ("entry_script", "generator_script"):
                if meta["generator"].get(gk):
                    meta["generator"][gk] = _sanitize_script_path(str(meta["generator"][gk]))
        meta_p.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
        upgraded += 1

    # Erzwinge einmalige frisch validierte Materialisierung des Sidecars branched_landmark_t2.meta.json
    (s01_dir / "branched_landmark_t2.meta.json").unlink(missing_ok=True)
    df_b = get_or_create_validated_branched_landmark(s01_dir, t0=2, population_seed=99999)
    print(f"  -> {upgraded} Universen auf Schema 1.1 aktualisiert; branched_landmark_t2 validiert (N={len(df_b)}).")

    out_json = REPO_ROOT / "outputs" / "S01_baseline_v5" / "metrics" / "causal_ground_truth_benchmark.json"
    res = bench_main(scenario_dir=s01_dir, out_json=out_json, population_seed=99999, n_boot=500, run_branched_t2=True)
    t2_blk = res["policy_targeting_showcase"]["t2_branched_landmark"]
    b10 = t2_blk["policies_by_budget"]["budget_10pct"]
    print(
        f"  -> S01 t0=2 (10% Budget): Lottery={b10['random_lottery']['cohort_arr_pp']:+.2f} pp | "
        f"2-Var={b10['admin_rule_2var']['cohort_arr_pp']:+.2f} pp | "
        f"DR-AIPW={b10['dr_aipw_cate']['cohort_arr_pp']:+.2f} pp | "
        f"Pilot-Regime={b10['pilot_regime_cate']['cohort_arr_pp']:+.2f} pp | "
        f"Oracle-Paired={b10['oracle_features_paired_learner']['cohort_arr_pp']:+.2f} pp | "
        f"Omniscient={b10['omniscient_outcome_bound']['cohort_arr_pp']:+.2f} pp "
        f"(Full-Access={t2_blk['full_access_vs_no_access_arr_pp']:+.2f} pp, "
        f"Max-Pos={t2_blk['theoretical_max_positive_arr_pp']:+.2f} pp)"
    )
    return res


def step2_enrich_world_i_realized_hours() -> None:
    print("\n[2/5] Berechne exakte realisierte Förderstunden (kosten_h) für Welt A, Welt I & Welt I_vol ...")
    from deepsupport.data_engine.config import CONFIG
    from deepsupport.simulation.engine import generiere_stammdaten, generiere_studierende, simuliere_verlaeufe

    vol_path = REPO_ROOT / "outputs" / "S01_baseline_v5" / "metrics" / "world_I_realized_volume_audit.json"
    vol_data = json.loads(vol_path.read_text(encoding="utf-8"))
    s01_dir = REPO_ROOT / "data_v5_grid" / "S01_baseline"

    stamm = generiere_stammdaten()
    ang_records = stamm["support_angebote_df"].to_dict("records")
    ang_typ = {r["angebot_id"]: str(r["typ"]) for r in ang_records}
    ang_cost = {r["angebot_id"]: int(r["kosten_h"]) for r in ang_records}

    def _hours_from_csv(csv_p: Path) -> Dict[str, int]:
        df_st = pd.read_csv(csv_p)
        by_ch = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}
        if not df_st.empty:
            vc = df_st["angebot_id"].value_counts().to_dict()
            for aid, cnt in vc.items():
                by_ch[ang_typ[aid]] += int(cnt) * ang_cost[aid]
        return by_ch

    hrs_a = _hours_from_csv(s01_dir / "universe_A" / "support_teilnahmen.csv")
    hrs_i = _hours_from_csv(s01_dir / "universe_I" / "support_teilnahmen.csv")

    cal_rates = vol_data["world_I_vol_matched"]["calibrated_rct_rates"]
    cfg_ivol = copy.deepcopy(CONFIG)
    cfg_ivol["n_studierende"] = 50000
    cfg_ivol["log_every_n_studis"] = 200000
    cfg_ivol["rct_support_uptake"] = True
    cfg_ivol["rct_rates"] = dict(cal_rates)
    s_init = generiere_studierende(stamm, np.random.default_rng(99999), cfg=cfg_ivol)
    s_ivol = simuliere_verlaeufe(s_init, stamm, np.random.default_rng(99999 + 100), cfg=cfg_ivol, population_seed=99999)

    hrs_ivol = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}
    for s in s_ivol:
        for t in s.support_teilnahmen:
            aid = t["angebot_id"]
            hrs_ivol[ang_typ[aid]] += ang_cost[aid]

    tot_h_a = int(sum(hrs_a.values()))
    tot_h_i = int(sum(hrs_i.values()))
    tot_h_ivol = int(sum(hrs_ivol.values()))

    vol_data["total_realized_hours"] = {
        "world_A": tot_h_a,
        "world_I": tot_h_i,
        "world_I_vol": tot_h_ivol,
        "ratio_I_to_A": round(tot_h_i / max(tot_h_a, 1), 4),
        "ratio_I_vol_to_A": round(tot_h_ivol / max(tot_h_a, 1), 4),
        "by_channel": {
            ch: {
                "world_A": int(hrs_a[ch]),
                "world_I": int(hrs_i[ch]),
                "world_I_vol": int(hrs_ivol[ch]),
                "ratio_I_to_A": round(hrs_i[ch] / max(hrs_a[ch], 1), 4),
                "ratio_I_vol_to_A": round(hrs_ivol[ch] / max(hrs_a[ch], 1), 4),
            }
            for ch in ("fachlich", "ueberfachlich", "psychosozial")
        },
    }
    vol_path.write_text(json.dumps(vol_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"  -> Realisierte Stunden: Welt A={tot_h_a:,} h | Welt I={tot_h_i:,} h "
        f"(Ratio={tot_h_i/tot_h_a:.4f}) | Welt I_vol={tot_h_ivol:,} h (Ratio={tot_h_ivol/tot_h_a:.4f})"
    )


def _stage2_policy_refresh_worker(args: tuple) -> Tuple[int, Dict[str, Any]]:
    seed_idx, pop_seed, n_students = args
    from deepsupport.data_engine.aggregate import aggregiere_daten
    from deepsupport.data_engine.config import CONFIG
    from deepsupport.runners.run_overnight_extensions_v5 import POLICY_BUDGETS, _evaluate_branched_t2_custom
    from deepsupport.simulation.sensitivity_grid import (
        CONTROL_UNIVERSES_V5,
        UNIVERSES,
        _simulate_single_universe_worker,
        get_or_create_validated_branched_landmark,
    )

    with tempfile.TemporaryDirectory(prefix=f"s2_v54_{seed_idx:02d}_") as tmp:
        tmp_p = Path(tmp)
        scen_id = f"s2_{seed_idx:02d}"
        scen_dir = tmp_p / scen_id
        cfg_s = copy.deepcopy(CONFIG)
        cfg_s["n_studierende"] = int(n_students)
        cfg_s["log_every_n_studis"] = 200000
        _simulate_single_universe_worker((scen_id, "A", UNIVERSES["A"], cfg_s, pop_seed, True, str(tmp_p)))
        _simulate_single_universe_worker((scen_id, "B_t2", CONTROL_UNIVERSES_V5["B_t2"], cfg_s, pop_seed, True, str(tmp_p)))
        aggregiere_daten(scen_dir / "universe_A", backend="duckdb")
        get_or_create_validated_branched_landmark(scen_dir, t0=2, population_seed=pop_seed)
        pol_t2 = _evaluate_branched_t2_custom(scen_dir, budgets=POLICY_BUDGETS, seed=42 + seed_idx)
    return seed_idx, pol_t2


def step3_refresh_stage2_multiseed_policy(max_workers: int = 6) -> None:
    print(f"\n[3/5] Aktualisiere 20-Seed Multi-Budget-Policy in Stage 2 parallel ({max_workers} Worker) ...")
    from deepsupport.data_engine.config import CONFIG
    from deepsupport.evaluation.table_renderer import write_run_manifest
    from deepsupport.runners.run_overnight_extensions_v5 import _aggregate_stage2, _aggregate_stage3

    s2_root = REPO_ROOT / "outputs" / "overnight_v5_extensions" / "stage2_multiseed_dl_and_policy"
    s3_root = REPO_ROOT / "outputs" / "overnight_v5_extensions" / "stage3_falsification_and_policy_stress"

    t0 = time.time()
    s2_tasks = [(i, 20000 + i, 20000) for i in range(20)]
    s2_pol_by_idx: Dict[int, Dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=max_workers, initializer=_init_worker_single_thread) as ex:
        futs = [ex.submit(_stage2_policy_refresh_worker, t) for t in s2_tasks]
        for fut in as_completed(futs):
            idx, pol = fut.result()
            s2_pol_by_idx[idx] = pol

    s2_records: List[Dict[str, Any]] = []
    for i in range(20):
        rf = s2_root / "per_seed" / f"seed_{i:02d}_{20000 + i}" / "seed_record.json"
        rec = json.loads(rf.read_text(encoding="utf-8"))
        rec["policy_t2_multi_budget"] = s2_pol_by_idx[i]
        rf.write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
        s2_records.append(rec)
    s2_agg = _aggregate_stage2(s2_records)
    (s2_root / "stage2_multiseed_summary.json").write_text(json.dumps(s2_agg, indent=2, ensure_ascii=False), encoding="utf-8")

    # Re-Aggregiere Stage 3 aus bestehenden 20 Seed-Records, damit oracle_features_paired_learner-Aliase konsistent sind
    s3_records = [
        json.loads((s3_root / "per_seed" / f"seed_{i:02d}_{30000 + i}" / "seed_record.json").read_text(encoding="utf-8"))
        for i in range(20)
    ]
    s3_agg = _aggregate_stage3(s3_records)
    (s3_root / "stage3_falsification_stress_summary.json").write_text(
        json.dumps(s3_agg, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    write_run_manifest(
        REPO_ROOT / "outputs" / "overnight_v5_extensions",
        run_id="overnight_v5_extensions_stages1_2_3",
        dgp_version=str(CONFIG.get("dgp_version", "5.0")),
        config=CONFIG,
        population_seed=20000,
        split_seed=42,
        n_students=20000,
        project_root=REPO_ROOT,
        extra={"stage2_seeds": 20, "stage3_seeds": 20, "ablation_runs": 12},
    )
    write_run_manifest(
        REPO_ROOT / "outputs" / "iv_encouragement_v5",
        run_id="iv_encouragement_SUP10_N50k_R20",
        dgp_version=str(CONFIG.get("dgp_version", "5.0")),
        config=CONFIG,
        population_seed=99999,
        split_seed=42,
        n_students=50000,
        project_root=REPO_ROOT,
        extra={"multiseed_replications": 20, "target_offer": "SUP10"},
    )

    b10_s2 = s2_agg["policy_t2_multi_budget_summary"]["budget_10pct"]["strategies_prevented_per_1000"]
    print(
        f"  -> Stage 2 (20 Seeds) aktualisiert in {time.time()-t0:.1f}s: "
        f"10% Budget -> Lottery={b10_s2['random_lottery']['mean']:.2f} | "
        f"2-Var={b10_s2['admin_rule_2var']['mean']:.2f} | "
        f"ML-Risk={b10_s2['ml_risk_score']['mean']:.2f} | "
        f"DR-AIPW={b10_s2['dr_aipw_cate']['mean']:.2f} | "
        f"Pilot-Regime={b10_s2['pilot_regime_cate']['mean']:.2f} | "
        f"Omniscient={b10_s2['omniscient_outcome_bound']['mean']:.2f}"
    )


def step4_refresh_quickstart_and_render_reports() -> None:
    print("\n[4/5] Aktualisiere Quickstart-Demo, bereinige Pfade & rendere SVG + alle 6 Berichte ...")
    from deepsupport.evaluation.render_v5_reports import main as render_main
    from deepsupport.runners.run_quickstart_demo import run_demo
    from scripts.run_final_v52_completion import step4_sanitize_paths_and_export_lockfile

    run_demo(n_students=2500, pop_seed=202605, out_dir=REPO_ROOT / "outputs" / "quickstart_demo_v5", epochs_gru=3)
    step4_sanitize_paths_and_export_lockfile()
    render_main()


def step5_verify_all_gates() -> None:
    print("\n[5/5] Starte strenge V5.4-Verifikation (pytest, provenance_auditor, prose_auditor, SVG & Link-Check) ...")
    active_docs = [
        "README.md",
        "LIMITATIONEN_FUTURE_WORK.md",
        "docs/EXECUTIVE_SUMMARY_EN.md",
        "docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md",
        "docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md",
        "docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md",
        "docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md",
    ]
    subprocess.run([sys.executable, "-m", "pytest", "tests", "-v"], cwd=REPO_ROOT, check=True)
    subprocess.run(
        [sys.executable, "src/deepsupport/evaluation/provenance_auditor.py", "--strict", *active_docs],
        cwd=REPO_ROOT,
        check=True,
    )
    subprocess.run(
        [sys.executable, "src/deepsupport/evaluation/prose_auditor.py", "--strict", *active_docs],
        cwd=REPO_ROOT,
        check=True,
    )

    svg_path = REPO_ROOT / "docs" / "assets" / "policy_budget_crossover_v5.svg"
    if not svg_path.exists():
        raise FileNotFoundError(f"Startseiten-SVG fehlt: {svg_path}")
    ET.fromstring(svg_path.read_text(encoding="utf-8"))
    print(f"  -> [SVG-CHECK OK] {svg_path.relative_to(REPO_ROOT).as_posix()} wohlgeformt ({svg_path.stat().st_size:,} Bytes).")

    md_files = [REPO_ROOT / "README.md", REPO_ROOT / "LIMITATIONEN_FUTURE_WORK.md", *sorted((REPO_ROOT / "docs").rglob("*.md"))]
    strict_no_file_uri_docs = {
        *active_docs,
        "docs/README.md",
        "docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md",
        "docs/04_causal_and_simulation/config_audit_und_v5_roadmap.md",
        "docs/04_causal_and_simulation/grundlagen_survival_analyse_und_zensierung.md",
        "docs/04_causal_and_simulation/simulation_kausal_doku.md",
        "docs/07_conversation_logs/00_Historisches_Gesamtprotokoll.md",
        "docs/07_conversation_logs/2026_12_07_V52_Master_Audit_Multiseed_Grid_and_Review_Hardening.md",
        "docs/08_project_evolution/DeepSupport_Projektentwicklung.md",
        "docs/08_project_evolution/Done.md",
        "docs/08_project_evolution/ToDo.md",
    }
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    broken = []
    file_uris = []
    for md in md_files:
        rel_posix = md.relative_to(REPO_ROOT).as_posix()
        enforce_no_file_uri = rel_posix in strict_no_file_uri_docs
        txt = md.read_text(encoding="utf-8", errors="ignore")
        for m in link_re.finditer(txt):
            href = m.group(1).strip()
            if href.startswith("file://"):
                if enforce_no_file_uri:
                    file_uris.append((rel_posix, href))
                continue
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_part = href.split("#", 1)[0].strip()
            if not target_part:
                continue
            resolved = (md.parent / target_part).resolve()
            if not resolved.exists():
                broken.append((rel_posix, href))
    if file_uris or broken:
        raise AssertionError(f"Markdown-Link-Fehler gefunden! file_uris={file_uris}, broken={broken}")
    print(f"  -> [LINK-CHECK OK] {len(md_files)} Markdown-Dateien geprüft: 0 gebrochene Links, 0 file://-URIs in aktiven V5-Dokumenten.")
    print("\n=== ALLE V5.4 / AP 9 QUALITÄTS-GATES ERFOLGREICH BESTANDEN ===")


if __name__ == "__main__":
    if "--verify-only" not in sys.argv:
        step1_upgrade_s01_metadata_and_refresh_causal_benchmark()
        step2_enrich_world_i_realized_hours()
        step3_refresh_stage2_multiseed_policy(max_workers=6)
        step4_refresh_quickstart_and_render_reports()
    else:
        from deepsupport.evaluation.render_v5_reports import main as render_main
        render_main()
    step5_verify_all_gates()
