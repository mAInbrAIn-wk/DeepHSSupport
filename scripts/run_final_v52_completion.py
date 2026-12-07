"""
Finalisierungs-Pipeline für DeepSupport V5.2 (`AP 0` bis `AP 8`)
===============================================================
Führt nach Abschluss von Stage 3 in einem einzigen reproduzierbaren Durchlauf aus:
  1. Re-Aggregation von `outputs/multiseed_v5/metrics/multiseed_ademp_summary.json`
     unter dem strengen Estimand-Vertrag (`estimand_card`, `exact_estimand_match`, `reference_gap`).
  2. Realisierter Fördermengen-Abgleich `Welt A` vs. `Welt I` pro Kanal und Studienphase
     (`outputs/S01_baseline_v5/metrics/world_I_realized_volume_audit.json`).
  3. Ausführung des Encouragement-IV-Benchmarks (`Z -> A -> Y` auf `SUP10`, `N = 50.000` + `R = 20` Seeds,
     `outputs/iv_encouragement_v5/metrics/iv_encouragement_summary.json`).
  4. Bereinigung verbliebener lokaler Absolutpfade in Ergebnis-JSONs auf relative POSIX-Pfade
     sowie Export der gepinnten Referenzumgebung `requirements-lock.txt`.
  5. Deterministisches Neu-Rendern aller vier aktiven Referenzdokumente via `render_v5_reports.py`
     (`master_synopse_v5_gesamt.md`, `modell_gegenueberstellung_v41_vs_v50.md`, `README.md`,
     `docs/EXECUTIVE_SUMMARY_EN.md`) + Fortschreibung des Revisions-Berichtshefts.
  6. Vollständige Qualitätsprüfung:
     - `pytest tests/ -v`
     - `provenance_auditor.py --strict`
     - `prose_auditor.py --strict`
     - Prüfung aller relativen Markdown-Links im gesamten Repository (`0` gebrochene Links, `0` `file:///`-Links).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def step1_reaggregate_multiseed_ademp() -> None:
    print("\n[1/6] Aktualisiere multiseed_ademp_summary.json nach Estimand-Vertrag (AP 8.1) ...")
    from deepsupport.runners.run_multiseed_causal_validation import _aggregate_ademp_records

    ms_path = REPO_ROOT / "outputs" / "multiseed_v5" / "metrics" / "multiseed_ademp_summary.json"
    data = json.loads(ms_path.read_text(encoding="utf-8"))
    seed_records = data["seed_records"]
    data["ademp_summary"] = _aggregate_ademp_records(seed_records)
    data["manifest_path"] = "outputs/multiseed_v5/run_manifest.json"
    ms_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  -> Aktualisiert: {ms_path.relative_to(REPO_ROOT).as_posix()} ({len(seed_records)} Seeds)")


def step2_compute_world_i_realized_volumes() -> None:
    print("\n[2/6] Berechne realisierte Fördermengen Welt A vs. Welt I (AP 8.2) ...")
    s01_dir = REPO_ROOT / "data_v5_grid" / "S01_baseline"
    out_json = REPO_ROOT / "outputs" / "S01_baseline_v5" / "metrics" / "world_I_realized_volume_audit.json"
    if not (s01_dir / "universe_A" / "support_teilnahmen.csv").exists():
        if out_json.exists():
            print("  -> Rohdaten nicht lokal vorhanden, behalte bestehendes world_I_realized_volume_audit.json.")
            return
        raise FileNotFoundError("Weder data_v5_grid/S01_baseline noch world_I_realized_volume_audit.json gefunden.")

    sa_df = pd.read_csv(s01_dir / "universe_A" / "support_angebote.csv")[["angebot_id", "typ"]]
    n_students = len(pd.read_csv(s01_dir / "universe_A" / "studierende.csv", usecols=["studierenden_id"]))

    stats_by_world = {}
    for u_k in ("A", "I"):
        u_dir = s01_dir / f"universe_{u_k}"
        st_df = pd.read_csv(u_dir / "support_teilnahmen.csv")
        ein_df = pd.read_csv(u_dir / "einschreibungen.csv", usecols=["studierenden_id", "semester_id", "fachsemester"])
        m = st_df.merge(sa_df, on="angebot_id", how="left").merge(
            ein_df, on=["studierenden_id", "semester_id"], how="left"
        )
        stats_by_world[u_k] = {
            "total": int(len(m)),
            "by_typ": {t: int((m["typ"] == t).sum()) for t in ("fachlich", "ueberfachlich", "psychosozial")},
            "by_phase": {
                "sem_1_2": int((m["fachsemester"] <= 2).sum()),
                "sem_3_6": int(((m["fachsemester"] >= 3) & (m["fachsemester"] <= 6)).sum()),
                "sem_7_plus": int((m["fachsemester"] >= 7).sum()),
            },
            "active_person_semesters": int(len(ein_df)),
        }

    tot_a = stats_by_world["A"]["total"]
    tot_i = stats_by_world["I"]["total"]
    payload = {
        "scenario_id": "S01_baseline",
        "n_students": n_students,
        "active_person_semesters": {
            "world_A": stats_by_world["A"]["active_person_semesters"],
            "world_I": stats_by_world["I"]["active_person_semesters"],
        },
        "total_participations": {
            "world_A": tot_a,
            "world_I": tot_i,
            "ratio_I_to_A": round(tot_i / max(tot_a, 1), 4),
            "mean_per_student_A": round(tot_a / n_students, 4),
            "mean_per_student_I": round(tot_i / n_students, 4),
        },
        "by_channel": {
            ch: {
                "world_A": stats_by_world["A"]["by_typ"][ch],
                "world_I": stats_by_world["I"]["by_typ"][ch],
                "ratio_I_to_A": round(stats_by_world["I"]["by_typ"][ch] / max(stats_by_world["A"]["by_typ"][ch], 1), 4),
                "mean_per_student_A": round(stats_by_world["A"]["by_typ"][ch] / n_students, 4),
                "mean_per_student_I": round(stats_by_world["I"]["by_typ"][ch] / n_students, 4),
            }
            for ch in ("fachlich", "ueberfachlich", "psychosozial")
        },
        "by_semester_phase": {
            ph: {
                "world_A": stats_by_world["A"]["by_phase"][ph],
                "world_I": stats_by_world["I"]["by_phase"][ph],
            }
            for ph in ("sem_1_2", "sem_3_6", "sem_7_plus")
        },
    }
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  -> Geschrieben: {out_json.relative_to(REPO_ROOT).as_posix()} (Welt A={tot_a:,} vs. Welt I={tot_i:,})")


def step3_run_iv_encouragement() -> None:
    print("\n[3/6] Führe Encouragement-IV-Benchmark (Z -> A -> Y, SUP10, N=50.000 + R=20) aus (AP 7.2) ...")
    iv_json = REPO_ROOT / "outputs" / "iv_encouragement_v5" / "metrics" / "iv_encouragement_summary.json"
    if iv_json.exists():
        print(f"  -> Bereits vorhanden: {iv_json.relative_to(REPO_ROOT).as_posix()}")
        return
    from deepsupport.causal.iv_encouragement import run_iv_encouragement_benchmark
    run_iv_encouragement_benchmark(
        n_students_ref=50000,
        n_seeds_mc=20,
        n_students_mc=20000,
        max_workers=5,
        out_dir=REPO_ROOT / "outputs" / "iv_encouragement_v5",
    )
    print(f"  -> Fertig: {iv_json.relative_to(REPO_ROOT).as_posix()}")


def step4_sanitize_paths_and_export_lockfile() -> None:
    print("\n[4/6] Bereinige lokale Absolutpfade in JSON-Artefakten & schreibe requirements-lock.txt (AP 8.4) ...")
    repo_posix = REPO_ROOT.resolve().as_posix()
    repo_win = str(REPO_ROOT.resolve())
    repo_win_escaped = repo_win.replace("\\", "\\\\")

    def _clean_obj(obj: Any) -> Any:
        if isinstance(obj, str):
            s = obj.replace("\\", "/")
            for prefix in (
                repo_posix + "/",
                repo_posix.lower() + "/",
                "C:/GitHub_public/Abschlussprojekt/",
                "c:/GitHub_public/Abschlussprojekt/",
                "/home/mluser/projects/DeepHSSurvial/",
            ):
                if s.startswith(prefix):
                    s = s[len(prefix):]
                elif prefix.lower() in s.lower():
                    idx = s.lower().find(prefix.lower())
                    s = s[:idx] + s[idx + len(prefix):]
            return s
        if isinstance(obj, dict):
            return {k: _clean_obj(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_clean_obj(x) for x in obj]
        return obj

    target_dirs = [
        REPO_ROOT / "outputs" / "S01_baseline_v5",
        REPO_ROOT / "outputs" / "multiseed_v5",
        REPO_ROOT / "outputs" / "contrast_scenarios_v5",
        REPO_ROOT / "outputs" / "quickstart_demo_v5",
        REPO_ROOT / "outputs" / "iv_encouragement_v5",
        REPO_ROOT / "outputs" / "overnight_v5_extensions",
    ]
    cleaned_files = 0
    for d in target_dirs:
        if not d.exists():
            continue
        for jf in d.rglob("*.json"):
            if "checkpoints" in jf.parts:
                continue
            try:
                raw = jf.read_text(encoding="utf-8")
                if ("GitHub_public" in raw) or ("DeepHSSurvial" in raw):
                    parsed = json.loads(raw)
                    cleaned = _clean_obj(parsed)
                    jf.write_text(json.dumps(cleaned, indent=2, ensure_ascii=False), encoding="utf-8")
                    cleaned_files += 1
            except Exception:
                pass
    print(f"  -> {cleaned_files} JSON-Dateien von lokalen Pfadpräfixen bereinigt.")

    frz = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True, check=True)
    lock_lines = [
        "# Pinned reference environment for DeepSupport V5.2 (Python 3.12)",
        "# Generated deterministically for reproducible benchmark verification (AP 8.4)",
    ]
    for ln in frz.stdout.splitlines():
        if "deepsupport" in ln.lower() or "file://" in ln or "@ " in ln:
            continue
        lock_lines.append(ln.strip())
    (REPO_ROOT / "requirements-lock.txt").write_text("\n".join(lock_lines) + "\n", encoding="utf-8")
    print("  -> requirements-lock.txt aktualisiert.")


def step5_render_reports() -> None:
    print("\n[5/6] Rendere alle vier aktiven V5.2-Referenzdokumente via render_v5_reports.py ...")
    from deepsupport.evaluation.render_v5_reports import main as render_main
    render_main()


def step6_run_verification_gates() -> None:
    print("\n[6/6] Starte vollständige Verifikation (pytest, provenance_auditor, prose_auditor, Link-Check) ...")
    active_docs = [
        "README.md",
        "docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md",
        "docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md",
        "docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md",
        "docs/EXECUTIVE_SUMMARY_EN.md",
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

    # Relativer Link-Check über ALLE Markdown-Dokumente + file://-Verbot in allen aktiven V5-/Gateway-Dokumenten
    md_files = [REPO_ROOT / "README.md", *sorted((REPO_ROOT / "docs").rglob("*.md"))]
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
    print("\n=== ALLE V5.2 QUALITÄTS-GATES ERFOLGREICH BESTANDEN ===")


if __name__ == "__main__":
    step1_reaggregate_multiseed_ademp()
    step2_compute_world_i_realized_volumes()
    step3_run_iv_encouragement()
    step4_sanitize_paths_and_export_lockfile()
    step5_render_reports()
    step6_run_verification_gates()
