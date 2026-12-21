"""
Epistemischer & Stilistischer Prosa-Prüfer (`prose_auditor.py`) für DeepSupport V5.
==================================================================================
Prüft aktive Markdown-Dokumente systematisch auf fünf Fehlerklassen (AP 0.3):
1. `HYPE_SUPERLATIVE`: Werbesprache, Superlative & unbelegte Beweis-Rhetorik
   (mit optionaler direkter Bereinigung eindeutiger Fälle).
2. `UNIVERSAL_QUANTIFIER`: Ungedeckte Allquantoren ("ausnahmslos alle", "niemals", ...).
3. `SANDBOX_EPISTEMIC_OVERREACH`: Praktische/kausale Aussagen über Hochschulen oder
   Studierende ohne klaren Bezug auf den synthetischen Simulator-Geltungsbereich.
4. `TEXT_NUMBER_DISSONANCE`: Text-Zahlen-Widersprüche (z. B. "protektiv" bei HR >= 0,99,
   Kalibrierungslob nur über Roh-Brier ohne BSS, "Upper Bound" für reine Risikomodelle).
5. `UNKNOWN_CODE_IDENTIFIER`: In Backticks genannte Simulator-/Config-Parameter, die im
   echten AST von `config.py`, `engine.py`, `models.py`, `sensitivity_grid.py` oder
   `feature_builder.py` nicht existieren (stoppt Phantom-Erklärungen wie `apathy_sem_factor`).
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from dataclasses import dataclass, asdict
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple


@dataclass
class ProseFinding:
    file_path: str
    line_no: int
    category: str
    matched_text: str
    suggestion: str
    auto_fixable: bool


# =============================================================================
# 1. Wörterbücher & Muster für die 5 Prüfklassen
# =============================================================================

# Eindeutige Superlative / Werbesprache -> nüchterner Ersatzvorschlag
SUPERLATIVE_REPLACEMENTS: List[Tuple[re.Pattern[str], str, bool]] = [
    (re.compile(r"\bDurchbruch\b", re.IGNORECASE), "methodischer Fortschritt", False),
    (re.compile(r"\bbrillant(?:e|en|er|es)?\b", re.IGNORECASE), "konsistent", True),
    (re.compile(r"\brevolutionär(?:e|en|er|es)?\b", re.IGNORECASE), "neu strukturiert", True),
    (re.compile(r"\bspektakulär(?:e|en|er|es)?\b", re.IGNORECASE), "deutlich", True),
    (re.compile(r"\büberragend(?:e|en|er|es)?\b", re.IGNORECASE), "leistungsstark", True),
    (re.compile(r"\bkonkurrenzlos(?:e|en|er|es)?\b", re.IGNORECASE), "führend im Vergleich", True),
    (re.compile(r"\bQuantensprung\b", re.IGNORECASE), "deutlicher Unterschied", True),
    (re.compile(r"\bzweifelsfrei\s+bewiesen\b", re.IGNORECASE), "im Simulator empirisch belegt", True),
    (re.compile(r"\bformaler?\s+Beweis\b", re.IGNORECASE), "empirischer Konsistenzbeleg im Simulator", False),
    (re.compile(r"\blückenlos(?:e|en|er|es)?\b", re.IGNORECASE), "systematisch", True),
    (re.compile(r"\bmodernste(?:n|r|s)?\b", re.IGNORECASE), "aktuelle", True),
    (re.compile(r"\bperfekt(?:e|en|er|es)?\b", re.IGNORECASE), "nahezu deckungsgleich", False),
]

UNIVERSAL_QUANTIFIER_PATTERNS: List[Tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bausnahmslos\s+alle\b", re.IGNORECASE), "Prüfen, ob wirklich jede Zeile der Tabelle gemeint ist; sonst konkret beziffern."),
    (re.compile(r"\bimmer\s+überlegen\b", re.IGNORECASE), "Gegen Konfidenzintervalle und alle Teilaufgaben prüfen."),
    (re.compile(r"\bniemals\b", re.IGNORECASE), "Allquantor prüfen: Gilt dies per Code-Konstruktion oder nur in beobachteten Stichproben?"),
    (re.compile(r"\bvollständig\s+eliminiert\b", re.IGNORECASE), "Prüfen, ob Rest-Bias verbleibt (besser: Restabweichung konkret angeben)."),
]

SANDBOX_REALWORLD_CLAIM_RE = re.compile(
    r"\b(?:beweist,\s*dass\s+Hochschulen|senkt\s+in\s+der\s+Realität|"
    r"Hochschulen\s+sollten\s+daher\s+zwingend|in\s+echten\s+Studiengängen\s+belegt)\b",
    re.IGNORECASE,
)

SANDBOX_SCOPE_MARKERS = re.compile(
    r"\b(?:Simulat(?:or|ion)|synthetisch|DGP|Modellwelt|Parallelwelt|Sandkasten|in\s+diesem\s+Benchmark)\b",
    re.IGNORECASE,
)

PROTECTIVE_WORD_RE = re.compile(r"\b(?:klar\s+protektiv|deutlich\s+protektiv|stark\s+schützend|klar\s+schützend)\b", re.IGNORECASE)
NEAR_NULL_OR_HARM_RATIO_RE = re.compile(r"(?:HR|RR|OR|Wert|Schätzer)?[^\n]{0,35}\b(?:0[.,]99\d*|1[.,]\d{2,4})\b")

RAW_BRIER_CALIBRATION_RE = re.compile(r"\bKalibrierung\b[^\n]*\bBrier\b|\bBrier\b[^\n]*\bkalibrier", re.IGNORECASE)
BSS_MENTION_RE = re.compile(r"\b(?:BSS|Brier\s+Skill\s+Score|Prävalenz|Basisrate)\b", re.IGNORECASE)

MISLEADING_UPPER_BOUND_RE = re.compile(
    r"\boracle_latent_upper_bound\b|\bUpper\s+Bound\b[^\n]{0,50}\bRisiko",
    re.IGNORECASE,
)

# AP 20.4: "trifft / hits / recovers" bei Effektschätzungen verlangt ein Intervall / Coverage im selben Satz
CLAIM_RECOVERY_VERB_RE = re.compile(r"\b(?:trifft|hits|recovers)\b", re.IGNORECASE)
CLAIM_ESTIMATOR_CTX_RE = re.compile(
    r"\b(?:LATE|2SLS|Wald|DML|G-Comp(?:utation)?|MSM|Cox|Effekt|Gegenfaktum|null|Null|pp|RR|HR)\b",
    re.IGNORECASE,
)
INTERVAL_OR_COVERAGE_RE = re.compile(
    r"\[[^\]]{2,40};[^\]]{2,40}\]|\b(?:95\s*%-?KI|95\s*%\s*CI|CI95|KI\s*\[|CI\s*\[|Coverage|Überdeckung|Konfidenzintervall)\b",
    re.IGNORECASE,
)

# AP 21.6: Endpunkt- & Interventions-Terminologie-Gate (`ENDPOINT_TERM_MISMATCH`)
PROV_NONCOMP_RE = re.compile(
    r"<!--\s*@prov(?:-calc)?:\s*[^>]*(?:noncompletion_rates_h16|y_noncompletion_h16|noncomp)[^>]*-->",
    re.IGNORECASE,
)
PROV_OBS_DROPOUT_RE = re.compile(
    r"<!--\s*@prov(?:-calc)?:\s*[^>]*(?:observed_dropout_rates|y_observed_dropout|observed_dropout_sensitivity)[^>]*-->",
    re.IGNORECASE,
)
PROV_OFFER_REGIME_RE = re.compile(
    r"<!--\s*@prov(?:-calc)?:\s*[^>]*(?:full_access_vs_no_access|knockout_arr_pp\.total_A_vs_B|strategies_prevented_per_1000)[^>]*-->",
    re.IGNORECASE,
)
BARE_DROPOUT_RATE_PROSE_RE = re.compile(
    r"\b(?:Abbruchquote|Abbruchrate|Abbruchwahrscheinlichkeit|dropout\s+rate)\b",
    re.IGNORECASE,
)
NONCOMP_DISAMBIG_RE = re.compile(
    r"\b(?:Nicht-Abschluss|Non-Completion|noncompletion|inkl\.|Horizont|beobachtet|observed|Sensitivität|Verweildauer|zeitueberschreitung)\b",
    re.IGNORECASE,
)
BARE_NONCOMP_RATE_PROSE_RE = re.compile(
    r"\b(?:Nicht-Abschlussquote|Nicht-Abschlussrate|non-completion\s+rate)\b",
    re.IGNORECASE,
)
OBS_DISAMBIG_RE = re.compile(
    r"\b(?:beobachtet|observed|ohne\s+Horizont|Sensitivität|gegenüber|vs\.|statt)\b",
    re.IGNORECASE,
)
PURE_PARTICIPATION_EFFECT_RE = re.compile(
    r"\b(?:reiner?\s+Teilnahmeeffekt|Effekt\s+einer\s+Teilnahme|Teilnahme-Effekt|effect\s+of\s+participation)\b",
    re.IGNORECASE,
)
OFFER_DISAMBIG_RE = re.compile(
    r"\b(?:Angebot|Zugang|Regime|nicht|kein|statt|vs\.|offer|access|regime|not)\b",
    re.IGNORECASE,
)

# Backtick-Identifier, die wie Simulator-/Config-Parameter aussehen
SIM_PARAM_PREFIX_RE = re.compile(
    r"^(?:gewicht_|support_|kappa_|hzb_|alter_|erwerb_|motivation_|integration_|"
    r"zeit_puffer_|anomalie_|zeitkonto_|modulabwurf_|ba_zulassung_|rct_|apathy_|"
    r"overload_|super_klausur_|erwartete_note_|abbruch_|dgp_version|n_studierende|"
    r"max_simulations_semester)[a-z0-9_]*$"
)


# =============================================================================
# 2. AST-Symbolindex des echten Simulator- & Feature-Codes
# =============================================================================

def collect_known_code_symbols(project_root: Path) -> Set[str]:
    """
    Sammelt per `ast` alle Variablennamen, Funktions-/Klassenattribute und String-Keys
    aus den echten Konfigurations-, Simulations- und Feature-Modulen.
    """
    candidate_files = [
        project_root / "src" / "deepsupport" / "data_engine" / "config.py",
        project_root / "src" / "deepsupport" / "data_engine" / "feature_builder.py",
        project_root / "src" / "deepsupport" / "simulation" / "engine.py",
        project_root / "src" / "deepsupport" / "simulation" / "export.py",
        project_root / "src" / "deepsupport" / "simulation" / "models.py",
        project_root / "src" / "deepsupport" / "simulation" / "sensitivity_grid.py",
    ]
    symbols: Set[str] = set()
    for py_path in candidate_files:
        if not py_path.exists():
            continue
        try:
            tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
        except Exception:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                symbols.add(node.id)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                symbols.add(node.name)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for arg in node.args.args + node.args.kwonlyargs:
                        symbols.add(arg.arg)
            elif isinstance(node, ast.Attribute):
                symbols.add(node.attr)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", node.value):
                    symbols.add(node.value)
    return symbols


# =============================================================================
# 3. Dokument-Prüfung & optionale Bereinigung
# =============================================================================

def audit_prose_file(
    md_path: Path,
    *,
    project_root: Path,
    known_symbols: Optional[Set[str]] = None,
    fix_clear_superlatives: bool = False,
) -> List[ProseFinding]:
    """Prüft ein Markdown-Dokument auf alle 5 Prosa- und Epistemik-Fehlerklassen."""
    if known_symbols is None:
        known_symbols = collect_known_code_symbols(project_root)

    rel_md = str(md_path.resolve().relative_to(project_root.resolve())).replace("\\", "/") \
        if md_path.resolve().is_relative_to(project_root.resolve()) else str(md_path)

    raw_text = md_path.read_text(encoding="utf-8")
    has_global_sandbox_scope = bool(SANDBOX_SCOPE_MARKERS.search(raw_text[:2500]))
    lines = raw_text.splitlines()

    findings: List[ProseFinding] = []
    new_lines: List[str] = []
    in_frontmatter = False
    in_code_block = False

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if idx == 1 and stripped == "---":
            in_frontmatter = True
            new_lines.append(line)
            continue
        if in_frontmatter:
            if stripped == "---":
                in_frontmatter = False
            new_lines.append(line)
            continue

        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code_block = not in_code_block
            new_lines.append(line)
            continue
        if in_code_block or "<!-- @prose-ignore -->" in line or "<!-- @prose-quote-historical -->" in line:
            new_lines.append(line)
            continue

        working_line = line
        prose_without_code = re.sub(r"`[^`]*`", " ", working_line)
        prose_without_code = re.sub(r"<!--.*?-->", " ", prose_without_code)

        # 1. Superlative & Werbesprache
        for pat, replacement, auto_ok in SUPERLATIVE_REPLACEMENTS:
            for m in pat.finditer(prose_without_code):
                findings.append(ProseFinding(
                    file_path=rel_md,
                    line_no=idx,
                    category="HYPE_SUPERLATIVE",
                    matched_text=m.group(0),
                    suggestion=f"Nüchtern formulieren, z. B. {replacement!r}.",
                    auto_fixable=auto_ok,
                ))
                if fix_clear_superlatives and auto_ok:
                    working_line = pat.sub(replacement, working_line)

        # 2. Allquantoren
        for pat, hint in UNIVERSAL_QUANTIFIER_PATTERNS:
            for m in pat.finditer(prose_without_code):
                findings.append(ProseFinding(
                    file_path=rel_md,
                    line_no=idx,
                    category="UNIVERSAL_QUANTIFIER",
                    matched_text=m.group(0),
                    suggestion=hint,
                    auto_fixable=False,
                ))

        # 3. Synthetik-vs.-Realwelt-Abgrenzung
        for m in SANDBOX_REALWORLD_CLAIM_RE.finditer(prose_without_code):
            if not SANDBOX_SCOPE_MARKERS.search(prose_without_code) and not has_global_sandbox_scope:
                findings.append(ProseFinding(
                    file_path=rel_md,
                    line_no=idx,
                    category="SANDBOX_EPISTEMIC_OVERREACH",
                    matched_text=m.group(0),
                    suggestion="Geltungsbereich explizit auf den synthetischen Simulator (DGP V5.1) eingrenzen.",
                    auto_fixable=False,
                ))
            elif "Realität" in m.group(0) or "echten Studiengängen" in m.group(0):
                findings.append(ProseFinding(
                    file_path=rel_md,
                    line_no=idx,
                    category="SANDBOX_EPISTEMIC_OVERREACH",
                    matched_text=m.group(0),
                    suggestion="Keine direkte Übertragung numerischer Effektgrößen auf reale Hochschulen behaupten.",
                    auto_fixable=False,
                ))

        # 4. Text-Zahlen-Konsistenz
        if PROTECTIVE_WORD_RE.search(prose_without_code) and NEAR_NULL_OR_HARM_RATIO_RE.search(working_line):
            findings.append(ProseFinding(
                file_path=rel_md,
                line_no=idx,
                category="TEXT_NUMBER_DISSONANCE",
                matched_text=PROTECTIVE_WORD_RE.search(prose_without_code).group(0),  # type: ignore[union-attr]
                suggestion="Wertung 'protektiv/schützend' widerspricht einem Schätzer >= 0,99 oder eins-einschließendem KI.",
                auto_fixable=False,
            ))

        if RAW_BRIER_CALIBRATION_RE.search(prose_without_code) and not BSS_MENTION_RE.search(working_line):
            findings.append(ProseFinding(
                file_path=rel_md,
                line_no=idx,
                category="TEXT_NUMBER_DISSONANCE",
                matched_text="Kalibrierung via Roh-Brier ohne BSS",
                suggestion="Bei unterschiedlichen Ereignisraten immer Brier Skill Score (BSS) statt Roh-Brier heranziehen.",
                auto_fixable=False,
            ))

        if MISLEADING_UPPER_BOUND_RE.search(working_line):
            findings.append(ProseFinding(
                file_path=rel_md,
                line_no=idx,
                category="TEXT_NUMBER_DISSONANCE",
                matched_text=MISLEADING_UPPER_BOUND_RE.search(working_line).group(0),  # type: ignore[union-attr]
                suggestion="Ein Orakel-Risikomodell ist für Policy-Uplift keine Obergrenze ('Lost-Causes'-Effekt); präzise als `oracle_risk_score` vs. `oracle_true_cate` trennen.",
                auto_fixable=False,
            ))

        # AP 20.4: Satzweise Prüfung auf "trifft / hits / recovers" bei Schätzer-Aussagen ohne Intervall
        for sent in re.split(r"(?<=[.!?])\s+", prose_without_code):
            m_rec = CLAIM_RECOVERY_VERB_RE.search(sent)
            if m_rec and CLAIM_ESTIMATOR_CTX_RE.search(sent) and not INTERVAL_OR_COVERAGE_RE.search(sent):
                # Ausnahmen für rein nicht-statistische Wendungen ("trifft im Referenzlauf aber zufällig eine Rettung")
                if re.search(r"zufällig\s+eine\s+Rettung|Kernaussage|Aussage\s+trifft", sent, re.IGNORECASE):
                    continue
                findings.append(ProseFinding(
                    file_path=rel_md,
                    line_no=idx,
                    category="CLAIM_WITHOUT_INTERVAL",
                    matched_text=m_rec.group(0),
                    suggestion="Behauptung 'trifft/hits/recovers' bei Effektschätzungen nur mit 95-%-KI oder Multi-Seed-Coverage im selben Satz verwenden.",
                    auto_fixable=False,
                ))

        # AP 21.6: Terminologie-Gate (`ENDPOINT_TERM_MISMATCH`) — prüft @prov-Endpunkt gegen Satzprosa
        if not stripped.startswith("|"):
            for raw_sent in re.split(r"(?<=[.!?])\s+", working_line):
                clean_sent = re.sub(r"<!--.*?-->", " ", re.sub(r"`[^`]*`", " ", raw_sent))
                has_nc_prov = bool(PROV_NONCOMP_RE.search(raw_sent))
                has_obs_prov = bool(PROV_OBS_DROPOUT_RE.search(raw_sent))
                has_offer_prov = bool(PROV_OFFER_REGIME_RE.search(raw_sent))
                if has_nc_prov and not has_obs_prov:
                    m_dr = BARE_DROPOUT_RATE_PROSE_RE.search(clean_sent)
                    if m_dr and not NONCOMP_DISAMBIG_RE.search(clean_sent):
                        findings.append(ProseFinding(
                            file_path=rel_md,
                            line_no=idx,
                            category="ENDPOINT_TERM_MISMATCH",
                            matched_text=m_dr.group(0),
                            suggestion="Der `@prov`-Schlüssel verweist auf `y_noncompletion_h16` (Nicht-Abschluss inkl. Horizont-Aktive); im Satz präzise 'Nicht-Abschlussquote' statt bloß 'Abbruchquote' verwenden.",
                            auto_fixable=False,
                        ))
                if has_obs_prov and not has_nc_prov:
                    m_nc = BARE_NONCOMP_RATE_PROSE_RE.search(clean_sent)
                    if m_nc and not OBS_DISAMBIG_RE.search(clean_sent):
                        findings.append(ProseFinding(
                            file_path=rel_md,
                            line_no=idx,
                            category="ENDPOINT_TERM_MISMATCH",
                            matched_text=m_nc.group(0),
                            suggestion="Der `@prov`-Schlüssel verweist auf `y_observed_dropout` (nur beobachteter Abbruch); im Satz präzise als beobachteten Abbruch benennen.",
                            auto_fixable=False,
                        ))
                if has_offer_prov:
                    m_part = PURE_PARTICIPATION_EFFECT_RE.search(clean_sent)
                    if m_part and not OFFER_DISAMBIG_RE.search(clean_sent):
                        findings.append(ProseFinding(
                            file_path=rel_md,
                            line_no=idx,
                            category="ENDPOINT_TERM_MISMATCH",
                            matched_text=m_part.group(0),
                            suggestion="Der `@prov`-Schlüssel misst ein Angebots-/Zugangsregime (ITT), nicht den Effekt einer einzelnen Teilnahme; präzise als Angebots-/Regime-Effekt bezeichnen.",
                            auto_fixable=False,
                        ))

        # 5. "Weil-Kausalitäts"-Check für Backtick-Simulatorparameter gegen echten Code-AST
        for code_match in re.finditer(r"`([a-z][a-z0-9_]*)`", working_line):
            ident = code_match.group(1)
            if SIM_PARAM_PREFIX_RE.match(ident) and ident not in known_symbols:
                findings.append(ProseFinding(
                    file_path=rel_md,
                    line_no=idx,
                    category="UNKNOWN_CODE_IDENTIFIER",
                    matched_text=f"`{ident}`",
                    suggestion=(
                        f"Bezeichner `{ident}` existiert weder in `config.py`, `engine.py`, "
                        f"`sensitivity_grid.py` noch in `feature_builder.py` (Phantom-Parameter prüfen!)."
                    ),
                    auto_fixable=False,
                ))

        new_lines.append(working_line)

    if fix_clear_superlatives:
        updated_text = "\n".join(new_lines) + ("\n" if raw_text.endswith("\n") else "")
        if updated_text != raw_text:
            md_path.write_text(updated_text, encoding="utf-8")

    return findings


def append_prose_findings_to_ledger(findings: Sequence[ProseFinding], ledger_path: Path) -> int:
    """Schreibt Prosa-/Epistemik-Befunde in das zentrale Revisions-Berichtsheft."""
    if not findings:
        return 0
    existing_text = ledger_path.read_text(encoding="utf-8") if ledger_path.exists() else ""
    existing_ids = [int(m.group(1)) for m in re.finditer(r"^\|\s*(\d+)\s*\|", existing_text, re.MULTILINE)]
    next_id = (max(existing_ids) + 1) if existing_ids else 1
    today_str = date.today().isoformat()

    new_rows: List[str] = []
    for f in findings:
        safe_match = f.matched_text.replace("|", "\\|")
        safe_sugg = f.suggestion.replace("|", "\\|")
        status = "Auto-Bereinigt" if f.auto_fixable else "User-Review / Manuell"
        new_rows.append(
            f"| {next_id} | {today_str} | `{f.file_path}:{f.line_no}` | "
            f"`{safe_match}` | AST / Regelwerk (`{f.category}`) | "
            f"`{f.category}` | {safe_sugg} | {status} |"
        )
        next_id += 1

    marker = "<!-- AUDIT_LEDGER_ROWS_END -->"
    block = "\n".join(new_rows)
    if marker in existing_text:
        updated = existing_text.replace(marker, f"{block}\n{marker}")
    else:
        updated = existing_text.rstrip() + "\n" + block + "\n"
    ledger_path.write_text(updated, encoding="utf-8")
    return len(new_rows)


# =============================================================================
# CLI-Einstiegspunkt
# =============================================================================

def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Prüft Prosa, Epistemik & Code-Bezeichner in Markdown-Dokumenten.")
    parser.add_argument("paths", nargs="+", help="Zu prüfende Markdown-Dateien oder Ordner.")
    parser.add_argument("--project-root", default=".", help="Projektwurzel.")
    parser.add_argument("--fix-clear-superlatives", action="store_true", help="Ersetzt eindeutige Superlative direkt.")
    parser.add_argument(
        "--ledger",
        default="docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md",
        help="Pfad zum Revisions-Berichtsheft.",
    )
    parser.add_argument("--write-ledger", action="store_true", help="Schreibt Befunde ins Berichtsheft.")
    parser.add_argument("--json-out", default=None, help="Optionaler JSON-Export.")
    parser.add_argument("--strict", action="store_true", help="Exit-Code 1 bei Befunden.")
    args = parser.parse_args(argv)

    root = Path(args.project_root).resolve()
    symbols = collect_known_code_symbols(root)
    md_files: List[Path] = []
    for p_str in args.paths:
        p = Path(p_str) if Path(p_str).is_absolute() else (root / p_str)
        if p.is_dir():
            md_files.extend(sorted(p.rglob("*.md")))
        elif p.is_file():
            md_files.append(p)

    all_findings: List[ProseFinding] = []
    for md in md_files:
        all_findings.extend(
            audit_prose_file(
                md,
                project_root=root,
                known_symbols=symbols,
                fix_clear_superlatives=args.fix_clear_superlatives,
            )
        )

    print(f"[prose_auditor] Geprüfte Dateien: {len(md_files)} | Befunde: {len(all_findings)}")
    for f in all_findings[:30]:
        print(f"  - [{f.category}] {f.file_path}:{f.line_no} ({f.matched_text}) -> {f.suggestion}")
    if len(all_findings) > 30:
        print(f"  ... ({len(all_findings) - 30} weitere Befunde)")

    if args.write_ledger and all_findings:
        ledger_file = Path(args.ledger) if Path(args.ledger).is_absolute() else (root / args.ledger)
        n_written = append_prose_findings_to_ledger(all_findings, ledger_file)
        print(f"[prose_auditor] {n_written} Einträge in {ledger_file} protokolliert.")

    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        with open(out_p, "w", encoding="utf-8") as f:
            json.dump([asdict(x) for x in all_findings], f, indent=2, ensure_ascii=False)

    if args.strict and all_findings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
