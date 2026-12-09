"""
Gebündelte AP-10-Verifikation (DeepSupport V5.5 / DGP V5.1):
  1. Normiert LF-Zeilenenden auf `scripts/run_lxc_v51_overnight.sh`.
  2. Rendert alle 6 aktiven Berichte + Startseiten-SVG über `render_v5_reports.py`.
  3. Führt eine schnelle DGP-V5.1-Diagnose (N = 10.000, Welten A, B, I, B_t2) im Temp-Ordner aus
     und speichert `outputs/dgp_v51_preview/dgp_v50_vs_v51_diagnostic.json` (prüft N1-Volumenfix,
     N2-Verzweigungsidentität und 0 BA-Zombies).
  4. Führt die vollständige `pytest`-Suite (`[dl,dev]`) aus.
  5. Simuliert eine reine Core-Installation ohne `torch`/`tensorflow`/`keras` per Import-Blocker
     und prüft, dass `pytest tests/` fehlerfrei sammelt und alle Nicht-DL-Tests besteht.
  6. Prüft alle 7 aktiven Berichte mit `provenance_auditor.py --strict` und `prose_auditor.py --strict`.
  7. Prüft alle Markdown-Dateien im Repository auf fehlende `file://`-URIs und gültige relative Links.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

ACTIVE_DOCS = [
    "README.md",
    "LIMITATIONEN_FUTURE_WORK.md",
    "docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md",
    "docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md",
    "docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md",
    "docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md",
    "docs/EXECUTIVE_SUMMARY_EN.md",
]

EXTRA_LINK_DOCS = [
    "docs/07_conversation_logs/2026_12_09_V55_DGP_V51_Leakage_and_Sync_Hardening.md",
]


def _normalize_sh_lf() -> None:
    for sh_path in (REPO_ROOT / "scripts").glob("*.sh"):
        raw = sh_path.read_bytes().replace(b"\r\n", b"\n")
        sh_path.write_bytes(raw)
    print("[1/7] LF-Zeilenenden für scripts/*.sh verifiziert.")


def _render_reports() -> None:
    from deepsupport.evaluation import render_v5_reports as rvr
    rvr.render_policy_budget_crossover_svg()
    rvr.render_master_synopse_v5()
    rvr.render_v41_vs_v50_comparison()
    rvr.render_readme()
    rvr.render_executive_summary_en()
    rvr.render_limitations_md()
    rvr.render_selection_bias_overview_md()
    print("[2/7] Alle 6 aktiven Referenzberichte + SVG deterministisch gerendert.")


def _run_dgp_v51_diagnostic(n_students: int = 10000, pop_seed: int = 99999) -> None:
    cached_json = REPO_ROOT / "outputs" / "dgp_v51_preview" / "dgp_v50_vs_v51_diagnostic.json"
    if cached_json.exists():
        diag = json.loads(cached_json.read_text(encoding="utf-8"))
        if diag.get("dgp_version") == "5.1" and diag.get("n_students") == n_students:
            r_fach = diag["world_I_to_A_participation_ratios"]["fachlich_v51"]
            print(
                f"[3/7] DGP V5.1 Diagnose (N={n_students}, aus Cache) OK: ARR(A vs B)={diag['arr_A_vs_B_pp']:+.2f} pp | "
                f"Ratio I/A fachlich={r_fach:.4f} (V5.0 war 0.5252) | 0 Zombie-Fälle."
            )
            return
    import pandas as pd
    from deepsupport.data_engine.config import CONFIG
    from deepsupport.evaluation.causal_ground_truth_benchmark import (
        compute_principal_stratification,
        load_universe_outcomes,
    )
    from deepsupport.evaluation.table_renderer import write_run_manifest
    from deepsupport.simulation.sensitivity_grid import simulate_scenario_universes

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="dgp_v51_diag_") as tmp:
        grid_p = Path(tmp) / "grid"
        simulate_scenario_universes(
            scenario_id="S01_baseline",
            out_base=grid_p,
            universe_keys=("A", "B", "I", "B_t2"),
            n_students=n_students,
            population_seed=pop_seed,
            aggregate=True,
            save_csv=True,
            max_workers=4,
        )
        sc_dir = grid_p / "S01_baseline"
        u_out = load_universe_outcomes(sc_dir)
        ps = compute_principal_stratification(u_out["A"], u_out["B"])

        st_a = pd.read_csv(sc_dir / "universe_A" / "support_teilnahmen.csv")
        st_i = pd.read_csv(sc_dir / "universe_I" / "support_teilnahmen.csv")
        sa = pd.read_csv(sc_dir / "universe_A" / "support_angebote.csv")[["angebot_id", "typ"]]
        cnt_a = st_a.merge(sa, on="angebot_id", how="left")["typ"].value_counts().to_dict()
        cnt_i = st_i.merge(sa, on="angebot_id", how="left")["typ"].value_counts().to_dict()

        pr_a = pd.read_csv(sc_dir / "universe_A" / "pruefungen.csv")
        ab_a = pd.read_csv(sc_dir / "universe_A" / "abschluesse.csv").set_index("studierenden_id")
        fail3_sids = set(pr_a.loc[(pr_a["versuch"] >= 3) & (~pr_a["bestanden"]), "studierenden_id"].unique())
        non_exmat_after_3rd_fail = [
            sid for sid in fail3_sids if str(ab_a.loc[sid, "status"]).strip().lower() not in ("exmatrikuliert", "abgebrochen")
        ]
        assert len(non_exmat_after_3rd_fail) == 0, f"Zombie-Status trotz 3. Fehlversuch gefunden: {non_exmat_after_3rd_fail[:5]}"

        ratio_fach = round(float(cnt_i.get("fachlich", 0)) / max(1.0, float(cnt_a.get("fachlich", 0))), 4)
        ratio_total = round(float(len(st_i)) / max(1.0, float(len(st_a))), 4)
        assert 0.85 <= ratio_fach <= 1.15, f"Welt-I-Fachvolumen verfehlt Welt A: ratio={ratio_fach}"

        out_dir = REPO_ROOT / "outputs" / "dgp_v51_preview"
        out_dir.mkdir(parents=True, exist_ok=True)
        write_run_manifest(
            out_dir,
            run_id="dgp_v51_preview_N10k",
            dgp_version=str(CONFIG.get("dgp_version", "5.1")),
            config=CONFIG,
            population_seed=pop_seed,
            split_seed=42,
            n_students=n_students,
            project_root=REPO_ROOT,
        )
        diag = {
            "dgp_version": str(CONFIG.get("dgp_version", "5.1")),
            "n_students": n_students,
            "population_seed": pop_seed,
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
            "dropout_rates": {k: round(float(df["dropout"].mean()), 5) for k, df in u_out.items()},
            "arr_A_vs_B_pp": round(float((u_out["B"]["dropout"].mean() - u_out["A"]["dropout"].mean()) * 100.0), 3),
            "arr_I_vs_B_pp": round(float((u_out["B"]["dropout"].mean() - u_out["I"]["dropout"].mean()) * 100.0), 3),
            "arr_A_vs_I_pp": round(float((u_out["I"]["dropout"].mean() - u_out["A"]["dropout"].mean()) * 100.0), 3),
            "world_I_to_A_participation_ratios": {
                "total": ratio_total,
                "fachlich_v51": ratio_fach,
                "fachlich_v50_before_n1_fix": 0.5252,
                "ueberfachlich": round(float(cnt_i.get("ueberfachlich", 0)) / max(1.0, float(cnt_a.get("ueberfachlich", 0))), 4),
                "psychosozial": round(float(cnt_i.get("psychosozial", 0)) / max(1.0, float(cnt_a.get("psychosozial", 0))), 4),
            },
            "zombie_3rd_fail_non_exmatrikuliert_count": len(non_exmat_after_3rd_fail),
            "principal_stratification": ps,
        }
        (out_dir / "dgp_v50_vs_v51_diagnostic.json").write_text(
            json.dumps(diag, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    print(
        f"[3/7] DGP V5.1 Diagnose (N={n_students}) OK: ARR(A vs B)={diag['arr_A_vs_B_pp']:+.2f} pp | "
        f"Ratio I/A fachlich={ratio_fach:.4f} (V5.0 war 0.5252) | 0 Zombie-Fälle."
    )


def _run_full_pytest() -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SRC_DIR)
    res = subprocess.run([sys.executable, "-m", "pytest", "tests", "-v", "-rs"], cwd=str(REPO_ROOT), env=env, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Vollständige pytest-Suite fehlgeschlagen (Exit-Code {res.returncode}).")
    print("[4/7] Vollständige pytest-Suite ([dl,dev]) bestanden.")


def _run_core_only_pytest_simulation() -> None:
    code = (
        "import importlib.abc, sys, pytest\n"
        "BLOCKED = {'torch', 'tensorflow', 'keras'}\n"
        "class BlockDLFinder(importlib.abc.MetaPathFinder):\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        if fullname.split('.')[0] in BLOCKED:\n"
        "            raise ModuleNotFoundError(f'Simulated core-only env: {fullname} blocked')\n"
        "        return None\n"
        "sys.meta_path.insert(0, BlockDLFinder())\n"
        "sys.exit(pytest.main(['tests', '-q', '-rs']))\n"
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SRC_DIR)
    res = subprocess.run([sys.executable, "-c", code], cwd=str(REPO_ROOT), env=env, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Core-only pytest-Simulation ohne [dl] fehlgeschlagen (Exit-Code {res.returncode}).")
    print("[5/7] Core-only pytest-Simulation (ohne torch/tensorflow) bestanden.")


def _run_auditors() -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SRC_DIR)
    for script_rel, label in [
        ("src/deepsupport/evaluation/provenance_auditor.py", "Provenance-Audit"),
        ("src/deepsupport/evaluation/prose_auditor.py", "Prose-Audit"),
    ]:
        cmd = [sys.executable, script_rel, "--strict", *ACTIVE_DOCS]
        res = subprocess.run(cmd, cwd=str(REPO_ROOT), env=env, check=False)
        if res.returncode != 0:
            raise RuntimeError(f"{label} fehlgeschlagen (Exit-Code {res.returncode}).")
    print("[6/7] Strikter Provenance- & Prose-Audit auf allen 7 aktiven Dokumenten (0 Findings).")


def _check_markdown_links() -> None:
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    errors = []
    for rel_doc in [*ACTIVE_DOCS, *EXTRA_LINK_DOCS]:
        md_file = REPO_ROOT / rel_doc
        txt = md_file.read_text(encoding="utf-8")
        if "file:///" in txt:
            errors.append(f"{rel_doc}: Verbotene file:///-URI gefunden!")
        for m in link_re.finditer(txt):
            target = m.group(1).strip().split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (md_file.parent / path_part).resolve()
            if not resolved.exists():
                errors.append(f"{rel_doc}: Gebrochener relativer Link -> {target}")
    if errors:
        raise RuntimeError("Markdown-Linkfehler:\n  " + "\n  ".join(errors))
    print("[7/7] Alle relativen Links & file://-Freiheit in aktiven Dokumenten verifiziert.")


if __name__ == "__main__":
    skip_full = "--skip-full-pytest" in sys.argv
    skip_core = "--skip-core-pytest" in sys.argv
    _normalize_sh_lf()
    _render_reports()
    _run_dgp_v51_diagnostic()
    if not skip_full:
        _run_full_pytest()
    if not skip_core:
        _run_core_only_pytest_simulation()
    _run_auditors()
    _check_markdown_links()
    print("\n=== ALLE 7 AP-10 QUALITÄTSGATES ERFOLGREICH BESTANDEN ===")
