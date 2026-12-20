"""
Zahlen-Provenienz-Auditor (`provenance_auditor.py`) für DeepSupport V5.
======================================================================
Prüft aktive Markdown-Dokumente auf lückenlose und exakte Zahlen-Provenienz:
1. Validiert alle ausgewiesenen Zahlen mit `<!-- @prov: pfad.json :: key -->`
   sowie abgeleitete Rechnungen mit `<!-- @prov-calc: expr | a=pfad.json::key -->`
   gegen die realen JSON-Dateien auf der Festplatte (Rundungstoleranz <= 0,5 * 10^-d).
2. Erkennt unausgewiesene empirische Kennzahlen im Fließtext und in Tabellen
   (`MISSING_PROVENANCE`), abweichende Zahlenwerte (`VALUE_MISMATCH`) sowie
   fehlende JSON-Dateien/Keys (`BROKEN_PROVENANCE_REF`).
3. Schreibt Befunde strukturiert in das zentrale Revisions-Berichtsheft:
   `docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from deepsupport.evaluation.table_renderer import (
    read_package_version,
    resolve_json_keypath,
    safe_eval_arith,
)


# =============================================================================
# Datenstrukturen
# =============================================================================

@dataclass
class ProvenanceFinding:
    file_path: str
    line_no: int
    finding_type: str  # VALUE_MISMATCH | BROKEN_PROVENANCE_REF | MISSING_PROVENANCE
    text_value_raw: str
    source_spec: str
    expected_json_value: Optional[float]
    message: str


# =============================================================================
# Regex-Definitionen & Konstanten-Filter
# =============================================================================

HTML_COMMENT_RE = re.compile(r"<!--(.*?)-->")
STALE_V50_PATH_RE = re.compile(r"outputs/(?!quickstart_demo_v5/)[A-Za-z0-9_]+_v5/")
RELEASE_VER_RE = re.compile(r"(?<![A-Za-z0-9_/.-])[vV](5\.\d+\.\d+)(?![A-Za-z0-9_.-])")
RELEASE_VERSION_SKIP_FILES = {"CHANGELOG.md", "audit_berichtsheft_zahlen_und_prosa.md"}

# Richtungs-Gate (AP 16.4): prüft Vorzeichenkonsistenz von "steigt/sinkt von X auf Y" bzw. "rises/drops from X to Y"
_UP_VERBS = r"steigt|ansteigt|wächst|erhöht\s+sich|nimmt\s+zu|klettert|rises|increases|grows|climbs"
_DOWN_VERBS = r"sinkt|fällt|abfällt|schrumpft|reduziert\s+sich|verringert\s+sich|nimmt\s+ab|drops|falls|decreases|declines|shrinks"
_UP_VERB_SET = {
    "steigt", "ansteigt", "wächst", "erhöht sich", "nimmt zu", "klettert",
    "rises", "increases", "grows", "climbs",
}
DIRECTION_VF_RE = re.compile(
    rf"\b(?P<verb>{_UP_VERBS}|{_DOWN_VERBS})\b"
    r"[^,.;:\x00()]{0,95}?\b(?:von|from)\s+(?:[^,.;:\x00()]{0,25}?\s+)?"
    r"\x00P(?P<x>\d+)\x00"
    r"(?:\s+(?:über|via)\s+[^,.;:]{0,110}?)?"
    r"\s+(?:auf|to)\s+(?:[^,.;:\x00()]{0,25}?\s+)?"
    r"\x00P(?P<y>\d+)\x00",
    re.IGNORECASE,
)
DIRECTION_VL_RE = re.compile(
    r"\bvon\s+(?:[^,.;:\x00()]{0,25}?\s+)?"
    r"\x00P(?P<x>\d+)\x00"
    r"(?:\s+über\s+[^,.;:]{0,110}?)?"
    r"\s+auf\s+(?:[^,.;:\x00()]{0,25}?\s+)?"
    r"\x00P(?P<y>\d+)\x00"
    rf"[^,.;:\x00()]{{0,65}}?\b(?P<verb>{_UP_VERBS}|{_DOWN_VERBS})\b",
    re.IGNORECASE,
)

# Erfasst optional formatierte Zahl unmittelbar vor einem @prov / @prov-calc Kommentar:
# z.B. **+1,60 pp**<!-- @prov: ... --> oder 0,7843<!-- @prov: ... --> oder null<!-- @prov: ... -->
PROV_TAG_RE = re.compile(
    r"(?P<prefix>\*\*)?"
    r"(?P<num>(?:null|—|[+\-−]?\d[\d.,]*))"
    r"(?P<unit>(?:\s*(?:%|pp|×|x|Sem\.|Semester|h|s))?)"
    r"(?P<suffix>\*\*)?"
    r"\s*<!--\s*@(?P<kind>prov|prov-calc):\s*(?P<body>.*?)\s*-->"
)

# Expliziter Zeilen-Kommentar NUR für historische Fehlerzitate im Revisions-Berichtsheft
PROV_CONST_LINE_RE = re.compile(r"<!--\s*@prov-const-line(?::.*?)?\s*-->")

# Token-genauer Konstanten-Ausweis: maskiert ausschließlich das unmittelbar davorstehende Zahl-/Code-Token,
# niemals weitere Zahlen in derselben Zeile oder in Nachbarzellen einer Tabelle!
PROV_CONST_TOKEN_RE = re.compile(
    r"(?:\*\*)?"
    r"(?:`[^`]+`|[+\-−]?\d[\d.,]*(?:\s*(?:%|pp|×|x|Sem\.|Semester|h|s))?)"
    r"(?:\*\*)?"
    r"\s*<!--\s*@prov-const(?::.*?)?\s*-->"
)

# Empirisch aussehende Dezimalzahlen (mind. eine Nachkommastelle, keine Versions-/Abschnittsnummer)
BARE_EMPIRICAL_DECIMAL_RE = re.compile(
    r"(?<![A-Za-z0-9_./\\vV#§])"
    r"(?P<num>[+\-−]?\d{1,3}(?:[.,]\d{1,4}))"
    r"(?P<unit>\s*(?:%|pp|×|x|Sem\.))?"
    r"(?![A-Za-z0-9_.\-])"
)

# Empirisch aussehende Fallzahlen / Zähler (3- bis 7-stellige Integer sowie explizite N=... / n=... Zuweisungen)
BARE_EMPIRICAL_INTEGER_RE = re.compile(
    r"(?<![A-Za-z0-9_./\\vV#§\-\^])"
    r"(?P<num>\d{1,3}(?:[.,]\d{3})+|\d{3,7})"
    r"(?![A-Za-z0-9_.\-%])"
)

EMPIRICAL_SAMPLE_ASSIGN_RE = re.compile(
    r"(?:N(?:_\{?\\text\{[A-Za-z]+\}\}?|_[A-Za-z0-9]+)?|\bn)\s*=\s*\$?\s*(?P<num>\d{2,7})\b"
)

# Typische Design-/Methodenkonstanten, Jahreszahlen und Prozentskalen, die keine Ergebnis-Metriken sind
DESIGN_CONTEXT_PATTERNS = [
    re.compile(r"\b(?:DGP\s*)?V\d+[.,]\d+\b", re.IGNORECASE),
    re.compile(r"\b(?:Python|Keras|PyTorch|TensorFlow)\s+\d+[.,]\d+\b", re.IGNORECASE),
    re.compile(r"\bCC\s+BY(?:-[A-Z]{2})*\s+\d+\.\d+\b", re.IGNORECASE),
    re.compile(r"\b(?:100|95[.,]0?|99[.,]0?|5[.,]0?)\s*%(?:-|\s|[).,;:!?]|$)"),
    re.compile(r"\b100%-"),
    re.compile(r"\b(?:0[.,]05|0[.,]01|0[.,]5|0[.,]50|1[.,]0|1[.,]00|0[.,]0|0[.,]00)\b"),
    re.compile(r"\b(?:Pop-Seed|Split-Seed|Seed|seed)\s*=?\s*\d+\b"),
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
    re.compile(r"\b(?:199\d|20[0-3]\d)\b"),
    re.compile(r"(?:,\s*|\()\b(?:19[4-9]\d|20[0-3]\d)\b(?:\)|;)"),
    re.compile(r"\b(?:AP|Phase|Kapitel|Abschnitt|Schritt|Stufe|Tabelle|Abb\.)\s*\d+[.,]\d+\b", re.IGNORECASE),
]


# =============================================================================
# Hilfsfunktionen zum Parsen formatierter Zahlen
# =============================================================================

def parse_localized_number(
    raw: str,
    *,
    decimal_comma: Optional[bool] = None,
) -> Tuple[Optional[float], int]:
    """
    Parst eine lokalisierte Zahl aus Markdown (`0,7843`, `+1,23`, `-0.041`, `50.000`, `6.918`, `null`)
    und gibt `(float_wert, anzahl_nachkommastellen)` zurück (`AP 12.4`).

    Ist `decimal_comma=True` (deutsches Zahlenformat), fungiert `,` ausschließlich als Dezimalzeichen
    und `.` vor Dreierblöcken (auch vierstellig wie `6.918` oder `3.937`) als Tausendertrennzeichen.
    Ist `decimal_comma=False` (englisches Zahlenformat), fungiert `.` als Dezimalzeichen und `,` vor
    Dreierblöcken (z. B. `6,918` oder `50,000`) als Tausendertrennzeichen.
    """
    s = raw.strip().replace("−", "-").replace(" ", "")
    if s in ("null", "None", "—"):
        return None, 0

    sign = -1.0 if s.startswith("-") else 1.0
    if s[0] in "+-":
        s = s[1:]

    if "," in s and "." in s:
        # Letztes Trennzeichen entscheidet über Dezimaltrennzeichen
        if s.rfind(",") > s.rfind("."):
            int_part, dec_part = s.replace(".", "").split(",", 1)
        else:
            int_part, dec_part = s.replace(",", "").split(".", 1)
        return sign * float(f"{int_part}.{dec_part}"), len(dec_part)

    if "," in s:
        parts = s.split(",")
        if decimal_comma is False:
            if (
                len(parts) >= 2
                and parts[0] != "0"
                and 1 <= len(parts[0]) <= 3
                and all(len(p) == 3 for p in parts[1:])
            ):
                return sign * float(s.replace(",", "")), 0
        if decimal_comma is True and len(parts) == 2:
            return sign * float(f"{parts[0]}.{parts[1]}"), len(parts[1])
        if len(parts) == 2 and len(parts[1]) != 3:
            return sign * float(f"{parts[0]}.{parts[1]}"), len(parts[1])
        if len(parts) == 2 and parts[0] == "0":
            return sign * float(f"0.{parts[1]}"), len(parts[1])
        # Tausendertrennzeichen im Englischen (z.B. 50,000) vs. 3 Nachkommastellen im Deutschen (z.B. 1,234)
        if len(parts) == 2 and len(parts[0]) <= 2 and int(parts[0]) < 10:
            return sign * float(f"{parts[0]}.{parts[1]}"), len(parts[1])
        return sign * float(s.replace(",", "")), 0

    if "." in s:
        parts = s.split(".")
        if len(parts) == 2 and parts[0] == "0":
            return sign * float(f"0.{parts[1]}"), len(parts[1])
        if decimal_comma is True:
            if (
                len(parts) >= 2
                and parts[0] != "0"
                and 1 <= len(parts[0]) <= 3
                and all(len(p) == 3 for p in parts[1:])
            ):
                return sign * float(s.replace(".", "")), 0
        if decimal_comma is False and len(parts) == 2:
            return sign * float(s), len(parts[1])
        if len(parts) == 2 and len(parts[1]) == 3 and int(parts[0]) >= 10:
            # Deutsches Tausendertrennzeichen z.B. 50.000 oder 14.578
            return sign * float(s.replace(".", "")), 0
        if len(parts) > 2:
            return sign * float(s.replace(".", "")), 0
        return sign * float(s), len(parts[1])

    return sign * float(s), 0


def _detect_markdown_decimal_comma(md_path: Path, text: str) -> bool:
    """Erkennt auf Dokumentebene deterministisch, ob deutsches (`,`) oder englisches (`.`) Dezimalformat vorliegt."""
    stem_up = md_path.stem.upper()
    if stem_up.endswith("_EN") or "_EN_" in stem_up:
        return False
    comma_dec_hits = 0
    dot_dec_hits = 0
    for m in PROV_TAG_RE.finditer(text):
        rn = m.group("num").strip().lstrip("+-−")
        if re.fullmatch(r"\d+,(?:\d{1,2}|\d{4,})", rn) or re.fullmatch(r"0,\d+", rn):
            comma_dec_hits += 1
        elif re.fullmatch(r"\d+\.(?:\d{1,2}|\d{4,})", rn) or re.fullmatch(r"0\.\d+", rn):
            dot_dec_hits += 1
    if dot_dec_hits > comma_dec_hits and dot_dec_hits > 0:
        return False
    return True


def _strip_non_prose_segments(line: str) -> str:
    """Entfernt Inline-Code, Markdown-URLs, geprüfte @prov-Segmente und einzel-markierte @prov-const-Tokens."""
    # Entferne geprüfte Zahl+@prov-Paare vollständig
    cleaned = PROV_TAG_RE.sub(" ", line)
    # Entferne explizit als Einzelkonstante markierte Zahl/Token+@prov-const-Paare (nur dieses eine Token!)
    cleaned = PROV_CONST_TOKEN_RE.sub(" ", cleaned)
    # Entferne sonstige HTML-Kommentare
    cleaned = re.sub(r"<!--.*?-->", " ", cleaned)
    # Entferne Inline-Code `...`
    cleaned = re.sub(r"`[^`]*`", " ", cleaned)
    # Entferne Markdown-Link-Ziele ](...)
    cleaned = re.sub(r"\]\([^)]*\)", "]", cleaned)
    return cleaned


# =============================================================================
# Kern-Audit eines Markdown-Dokuments
# =============================================================================

def audit_markdown_file(
    md_path: Path,
    *,
    project_root: Path,
    check_untagged: bool = True,
    expected_release_version: Optional[str] = None,
) -> List[ProvenanceFinding]:
    """Prüft eine einzelne Markdown-Datei auf `@prov`-Korrektheit, Release-Version und unbelegte Zahlen."""
    findings: List[ProvenanceFinding] = []
    rel_md = str(md_path.resolve().relative_to(project_root.resolve())).replace("\\", "/") \
        if md_path.resolve().is_relative_to(project_root.resolve()) else str(md_path)

    text = md_path.read_text(encoding="utf-8")
    doc_decimal_comma = _detect_markdown_decimal_comma(md_path, text)
    lines = text.splitlines()

    resolved_release_ver = expected_release_version
    if resolved_release_ver is None and (project_root / "pyproject.toml").exists():
        resolved_release_ver = read_package_version(project_root)

    json_cache: Dict[Path, Any] = {}

    def _load_json(rel_p: str) -> Any:
        full_p = (project_root / rel_p).resolve()
        if full_p not in json_cache:
            if not full_p.exists():
                raise FileNotFoundError(f"JSON-Datei nicht gefunden: {rel_p}")
            with open(full_p, "r", encoding="utf-8") as f:
                json_cache[full_p] = json.load(f)
        return json_cache[full_p]

    in_frontmatter = False
    in_code_block = False
    is_historical_doc = ("<!-- @prov-historical-doc" in text) or ("<!-- @prov-version-archive" in text)
    check_release_ver = (
        resolved_release_ver is not None
        and not is_historical_doc
        and md_path.name not in RELEASE_VERSION_SKIP_FILES
    )

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if idx == 1 and stripped == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if stripped == "---":
                in_frontmatter = False
            continue

        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue

        # 0. GFM-Tabellen-Gate (AP 14.6): Ein unmaskiertes '|' in einem HTML-Kommentar
        # innerhalb einer Tabellenzeile zerbricht auf GitHub die Tabellenzelle!
        if stripped.startswith("|"):
            for cm in HTML_COMMENT_RE.finditer(line):
                if "|" in cm.group(1):
                    findings.append(ProvenanceFinding(
                        file_path=rel_md,
                        line_no=idx,
                        finding_type="TABLE_COMMENT_PIPE_BREAKS_RENDERING",
                        text_value_raw=cm.group(0)[:60],
                        source_spec="(GFM-Tabelle)",
                        expected_json_value=None,
                        message="HTML-Kommentar in Markdown-Tabellenzeile enthält '|' (bricht GFM-Spalten; ';' verwenden).",
                    ))

        line_is_historical = is_historical_doc or ("@prov-historical" in line)

        # 0b. Zentrales Release-Versions-Gate (AP 15.3): Verhindert Drift zwischen
        # pyproject.toml (z.B. 5.9.0) und aktiven Markdown-Dokumenten (z.B. v5.7.0).
        if check_release_ver and not line_is_historical:
            ver_scan = re.sub(r"<!--.*?-->", " ", re.sub(r"\]\([^)]*\)", "]", line))
            for vm in RELEASE_VER_RE.finditer(ver_scan):
                found_ver = vm.group(1)
                if found_ver != resolved_release_ver:
                    findings.append(ProvenanceFinding(
                        file_path=rel_md,
                        line_no=idx,
                        finding_type="RELEASE_VERSION_MISMATCH",
                        text_value_raw=vm.group(0),
                        source_spec="pyproject.toml::project.version",
                        expected_json_value=None,
                        message=(
                            f"Veraltete Release-Version {vm.group(0)!r} in aktivem Dokument "
                            f"(pyproject.toml: v{resolved_release_ver})."
                        ),
                    ))

        # 1. Prüfe alle expliziten @prov und @prov-calc Ausweise in dieser Zeile
        for m in PROV_TAG_RE.finditer(line):
            raw_num = m.group("num")
            kind = m.group("kind")
            body = m.group("body").strip()

            try:
                text_val, decimals = parse_localized_number(raw_num, decimal_comma=doc_decimal_comma)
            except Exception as exc:
                findings.append(ProvenanceFinding(
                    file_path=rel_md,
                    line_no=idx,
                    finding_type="VALUE_MISMATCH",
                    text_value_raw=raw_num,
                    source_spec=body,
                    expected_json_value=None,
                    message=f"Textzahl {raw_num!r} konnte nicht geparst werden: {exc}",
                ))
                continue

            referenced_paths: List[str] = []
            try:
                if kind == "prov":
                    if "::" not in body:
                        raise ValueError(f"Ungültiges @prov-Format (erwartet 'pfad.json :: key'): {body}")
                    jpath_str, kpath_str = [p.strip() for p in body.split("::", 1)]
                    referenced_paths.append(jpath_str)
                    jdata = _load_json(jpath_str)
                    raw_expected = resolve_json_keypath(jdata, kpath_str)
                    expected_val = None if raw_expected is None else float(raw_expected)
                else:
                    # @prov-calc: expr ; a=pfad::key ; b=pfad::key  (GFM-sicher) oder Legacy '|'
                    sep = ";" if ";" in body else "|"
                    parts = [p.strip() for p in body.split(sep)]
                    if len(parts) < 2:
                        raise ValueError(f"Ungültiges @prov-calc-Format: {body}")
                    expr = parts[0]
                    vars_map: Dict[str, float] = {}
                    any_null = False
                    for spec in parts[1:]:
                        vname, rhs = [x.strip() for x in spec.split("=", 1)]
                        jp, kp = [x.strip() for x in rhs.split("::", 1)]
                        referenced_paths.append(jp)
                        val = resolve_json_keypath(_load_json(jp), kp)
                        if val is None:
                            any_null = True
                        else:
                            vars_map[vname] = float(val)
                    expected_val = None if any_null else safe_eval_arith(expr, vars_map)
            except Exception as exc:
                findings.append(ProvenanceFinding(
                    file_path=rel_md,
                    line_no=idx,
                    finding_type="BROKEN_PROVENANCE_REF",
                    text_value_raw=raw_num,
                    source_spec=body,
                    expected_json_value=None,
                    message=str(exc),
                ))
                continue

            # Versions-Gate (AP 14.7): Keine ungekennzeichneten V5.0-Pfade in aktiven V5.1-Berichten
            if not line_is_historical:
                for rp in referenced_paths:
                    if STALE_V50_PATH_RE.search(rp):
                        findings.append(ProvenanceFinding(
                            file_path=rel_md,
                            line_no=idx,
                            finding_type="STALE_DGP_VERSION_REF",
                            text_value_raw=raw_num,
                            source_spec=rp,
                            expected_json_value=expected_val,
                            message=(
                                f"Veralteter DGP-V5.0-Pfad {rp!r} in aktivem Dokument ohne "
                                "'<!-- @prov-historical -->'-Kennzeichnung."
                            ),
                        ))

            # Abgleich zwischen Textwert und JSON-Wert
            if text_val is None and expected_val is None:
                continue
            if (text_val is None) != (expected_val is None):
                findings.append(ProvenanceFinding(
                    file_path=rel_md,
                    line_no=idx,
                    finding_type="VALUE_MISMATCH",
                    text_value_raw=raw_num,
                    source_spec=body,
                    expected_json_value=expected_val,
                    message=f"Null-Inkonsistenz: Text={raw_num!r}, JSON={expected_val!r}",
                ))
                continue

            assert text_val is not None and expected_val is not None
            tol = 0.5 * (10.0 ** (-decimals)) + 1e-9
            if abs(text_val - expected_val) > tol:
                findings.append(ProvenanceFinding(
                    file_path=rel_md,
                    line_no=idx,
                    finding_type="VALUE_MISMATCH",
                    text_value_raw=raw_num,
                    source_spec=body,
                    expected_json_value=expected_val,
                    message=(
                        f"Textzahl {raw_num!r} ({text_val}) weicht vom JSON-Istwert "
                        f"{expected_val:.6f} ab (Toleranz ±{tol:.6f})."
                    ),
                ))

        # 1b. Richtungs-Gate (AP 16.4): Prüft Vorzeichenkonsistenz ("steigt/sinkt von X auf Y")
        if not line_is_historical and not PROV_CONST_LINE_RE.search(line) and "<!--" in line:
            prov_vals: List[Tuple[str, Optional[float]]] = []

            def _repl_prov(pm: re.Match) -> str:
                p_idx = len(prov_vals)
                rn = pm.group("num")
                try:
                    pv_f, _ = parse_localized_number(rn, decimal_comma=doc_decimal_comma)
                except Exception:
                    pv_f = None
                prov_vals.append((rn, pv_f))
                return f"\x00P{p_idx}\x00"

            norm_line = HTML_COMMENT_RE.sub(" ", PROV_TAG_RE.sub(_repl_prov, line))
            checked_pairs = set()
            for pat in (DIRECTION_VF_RE, DIRECTION_VL_RE):
                for dm in pat.finditer(norm_line):
                    xi = int(dm.group("x"))
                    yi = int(dm.group("y"))
                    if (xi, yi) in checked_pairs or xi >= len(prov_vals) or yi >= len(prov_vals):
                        continue
                    checked_pairs.add((xi, yi))
                    x_raw, x_val = prov_vals[xi]
                    y_raw, y_val = prov_vals[yi]
                    if x_val is None or y_val is None:
                        continue
                    verb_norm = re.sub(r"\s+", " ", dm.group("verb").strip().lower())
                    is_up = verb_norm in _UP_VERB_SET
                    if is_up and y_val < x_val - 1e-9:
                        findings.append(ProvenanceFinding(
                            file_path=rel_md,
                            line_no=idx,
                            finding_type="DIRECTION_MISMATCH",
                            text_value_raw=f"{dm.group('verb')}: {x_raw} -> {y_raw}",
                            source_spec="(Richtungsprüfung)",
                            expected_json_value=y_val - x_val,
                            message=(
                                f"Widersprüchliche Richtung: '{dm.group('verb')}' behauptet Anstieg, "
                                f"aber Wert fällt von {x_raw} ({x_val}) auf {y_raw} ({y_val})."
                            ),
                        ))
                    elif (not is_up) and y_val > x_val + 1e-9:
                        findings.append(ProvenanceFinding(
                            file_path=rel_md,
                            line_no=idx,
                            finding_type="DIRECTION_MISMATCH",
                            text_value_raw=f"{dm.group('verb')}: {x_raw} -> {y_raw}",
                            source_spec="(Richtungsprüfung)",
                            expected_json_value=y_val - x_val,
                            message=(
                                f"Widersprüchliche Richtung: '{dm.group('verb')}' behauptet Rückgang, "
                                f"aber Wert steigt von {x_raw} ({x_val}) auf {y_raw} ({y_val})."
                            ),
                        ))

        # 2. Suche nach unausgewiesenen empirischen Dezimalzahlen
        if not check_untagged:
            continue
        if stripped.startswith("#") or PROV_CONST_LINE_RE.search(line):
            continue
        # Überspringe reine Markdown-Tabellentrennlinien
        if re.fullmatch(r"[\s|:\-]+", stripped):
            continue

        residual = _strip_non_prose_segments(line)
        for dm in DESIGN_CONTEXT_PATTERNS:
            residual = dm.sub(" ", residual)

        flagged_spans: List[Tuple[int, int]] = []

        for bm in BARE_EMPIRICAL_DECIMAL_RE.finditer(residual):
            token = bm.group(0).strip()
            flagged_spans.append(bm.span())
            findings.append(ProvenanceFinding(
                file_path=rel_md,
                line_no=idx,
                finding_type="MISSING_PROVENANCE",
                text_value_raw=token,
                source_spec="(kein @prov-Ausweis)",
                expected_json_value=None,
                message=f"Empirisch wirkende Kennzahl {token!r} ohne `<!-- @prov: ... -->` oder `@prov-const`.",
            ))

        for im in EMPIRICAL_SAMPLE_ASSIGN_RE.finditer(residual):
            s_i, e_i = im.span("num")
            if any(not (e_i <= fs or s_i >= fe) for fs, fe in flagged_spans):
                continue
            token = im.group("num").strip()
            flagged_spans.append((s_i, e_i))
            findings.append(ProvenanceFinding(
                file_path=rel_md,
                line_no=idx,
                finding_type="MISSING_PROVENANCE",
                text_value_raw=token,
                source_spec="(kein @prov-Ausweis)",
                expected_json_value=None,
                message=f"Unbelegte Stichproben-/Fallzahl {token!r} ohne `<!-- @prov: ... -->` oder `@prov-const`.",
            ))

        for im in BARE_EMPIRICAL_INTEGER_RE.finditer(residual):
            s_i, e_i = im.span("num")
            if any(not (e_i <= fs or s_i >= fe) for fs, fe in flagged_spans):
                continue
            token = im.group("num").strip()
            flagged_spans.append((s_i, e_i))
            findings.append(ProvenanceFinding(
                file_path=rel_md,
                line_no=idx,
                finding_type="MISSING_PROVENANCE",
                text_value_raw=token,
                source_spec="(kein @prov-Ausweis)",
                expected_json_value=None,
                message=f"Unbelegte empirische Ganzzahl/Anzahl {token!r} ohne `<!-- @prov: ... -->` oder `@prov-const`.",
            ))

    return findings


def append_findings_to_ledger(
    findings: Sequence[ProvenanceFinding],
    ledger_path: Path,
) -> int:
    """Hängt neue Provenienz-Befunde als Tabellenzeilen an das Revisions-Berichtsheft an."""
    if not findings:
        return 0
    existing_text = ledger_path.read_text(encoding="utf-8") if ledger_path.exists() else ""
    existing_ids = [int(m.group(1)) for m in re.finditer(r"^\|\s*(\d+)\s*\|", existing_text, re.MULTILINE)]
    next_id = (max(existing_ids) + 1) if existing_ids else 1
    today_str = date.today().isoformat()

    new_rows: List[str] = []
    for f in findings:
        ist_str = "—" if f.expected_json_value is None else f"{f.expected_json_value:.4f}"
        safe_src = str(f.source_spec or "").replace("|", "\\|")
        safe_msg = f.message.replace("|", "\\|")
        new_rows.append(
            f"| {next_id} | {today_str} | `{f.file_path}:{f.line_no}` | "
            f"`{f.text_value_raw}` | `{safe_src}` (Ist: `{ist_str}`) | "
            f"`{f.finding_type}` | {safe_msg} | Offen (Prüfung) |"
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
    parser = argparse.ArgumentParser(description="Prüft Zahlen-Provenienz (@prov) in Markdown-Berichten.")
    parser.add_argument("paths", nargs="+", help="Zu prüfende Markdown-Dateien oder Ordner.")
    parser.add_argument("--project-root", default=".", help="Projektwurzel für relative JSON-Pfade.")
    parser.add_argument("--skip-untagged", action="store_true", help="Prüft nur vorhandene @prov-Tags.")
    parser.add_argument(
        "--ledger",
        default="docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md",
        help="Pfad zum Revisions-Berichtsheft.",
    )
    parser.add_argument("--write-ledger", action="store_true", help="Schreibt Befunde ins Berichtsheft.")
    parser.add_argument("--json-out", default=None, help="Optionaler JSON-Export der Befunde.")
    parser.add_argument("--strict", action="store_true", help="Exit-Code 1 bei jeglichem Befund.")
    args = parser.parse_args(argv)

    root = Path(args.project_root).resolve()
    md_files: List[Path] = []
    for p_str in args.paths:
        p = Path(p_str)
        if not p.is_absolute():
            p = root / p
        if p.is_dir():
            md_files.extend(sorted(p.rglob("*.md")))
        elif p.is_file():
            md_files.append(p)

    all_findings: List[ProvenanceFinding] = []
    for md in md_files:
        all_findings.extend(audit_markdown_file(md, project_root=root, check_untagged=not args.skip_untagged))

    print(f"[provenance_auditor] Geprüfte Dateien: {len(md_files)} | Befunde: {len(all_findings)}")
    for f in all_findings[:30]:
        print(f"  - [{f.finding_type}] {f.file_path}:{f.line_no} -> {f.message}")
    if len(all_findings) > 30:
        print(f"  ... ({len(all_findings) - 30} weitere Befunde)")

    if args.write_ledger and all_findings:
        ledger_file = Path(args.ledger) if Path(args.ledger).is_absolute() else (root / args.ledger)
        n_written = append_findings_to_ledger(all_findings, ledger_file)
        print(f"[provenance_auditor] {n_written} Einträge in {ledger_file} protokolliert.")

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
