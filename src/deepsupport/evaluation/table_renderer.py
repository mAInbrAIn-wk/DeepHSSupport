"""
Run-Manifest-Verwaltung, JSON-Keypath-Auflösung und maschinenprüfbares Tabellen-Rendering.
==========================================================================================
Stellt sicher, dass jede publizierte Zahl in Markdown-Berichten und Tabellen direkt aus
versionierten JSON-Artefakten stammt und einen prüfbaren Inline-Herkunftsausweis trägt:

    **0,7843**<!-- @prov: outputs/S01_v5/metrics/causal_benchmark.json :: gt.rr_total -->
"""

from __future__ import annotations

import ast
import hashlib
import importlib.metadata
import json
import operator
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union


# =============================================================================
# 1. Run-Manifest (Ausweis auf Lauf-Ebene)
# =============================================================================

def resolve_repo_root(anchor_file: Optional[Union[str, Path]] = None) -> Path:
    """
    Ermittelt das Repository-Wurzelverzeichnis robust sowohl bei editierbarer Entwicklung
    (`pip install -e .`) als auch bei regulärer Paketinstallation (`site-packages`, `AP 15.2`).
    """
    start = Path(anchor_file).resolve().parent if anchor_file else Path(__file__).resolve().parent
    for cand in (start, *start.parents):
        if (cand / "pyproject.toml").exists():
            return cand
    cwd = Path.cwd().resolve()
    for cand in (cwd, *cwd.parents):
        if (cand / "pyproject.toml").exists():
            return cand
    return cwd


def read_package_version(project_root: Optional[Union[str, Path]] = None) -> str:
    """Liest die kanonische Release-Version zentral aus `pyproject.toml` (Fallback: `importlib.metadata`, `AP 15.3`)."""
    root = Path(project_root) if project_root else resolve_repo_root()
    pyproj = root / "pyproject.toml"
    if pyproj.exists():
        import re as _re
        m = _re.search(r'(?m)^version\s*=\s*"([^"]+)"', pyproj.read_text(encoding="utf-8"))
        if m:
            return m.group(1).strip()
    try:
        return importlib.metadata.version("deepsupport")
    except Exception:
        return "0.0.0"


def _git_short_commit(project_root: Path) -> str:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception:
        pass
    return "unknown"


def _inspect_git_dirty_status(project_root: Path) -> Dict[str, Any]:
    """
    Prüft uncommittete Änderungen getrennt nach Code (`src/`, `scripts/`, `pyproject.toml`),
    Dokumentation (`docs/`, `README.md`, `LIMITATIONEN_FUTURE_WORK.md`, `CHANGELOG.md`) und Sonstigem (`AP 14.10`).
    """
    code_prefixes = ("src/", "scripts/")
    code_exact = {"pyproject.toml", "requirements-lock.txt"}
    docs_prefixes = ("docs/",)
    docs_exact = {"README.md", "README_EN.md", "LIMITATIONEN_FUTURE_WORK.md", "CHANGELOG.md", "AGENTS.md", "GEMINI.md"}
    try:
        res = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=normal"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
        if res.returncode != 0:
            return {
                "git_dirty": None,
                "git_dirty_code": None,
                "git_dirty_docs": None,
                "git_dirty_files": [],
                "code_dirty_files": [],
                "docs_dirty_files": [],
            }
        code_files: List[str] = []
        docs_files: List[str] = []
        all_files: List[str] = []
        for raw_line in res.stdout.splitlines():
            if len(raw_line) < 4:
                continue
            path_part = raw_line[3:].strip()
            if " -> " in path_part:
                path_part = path_part.split(" -> ", 1)[1].strip()
            path_norm = path_part.strip('"').replace("\\", "/")
            if not path_norm:
                continue
            if path_norm.startswith(code_prefixes) or path_norm in code_exact:
                code_files.append(path_norm)
                all_files.append(path_norm)
            elif path_norm.startswith(docs_prefixes) or path_norm in docs_exact:
                docs_files.append(path_norm)
                all_files.append(path_norm)
            elif path_norm.startswith("tests/"):
                all_files.append(path_norm)
        return {
            "git_dirty": bool(all_files),
            "git_dirty_code": bool(code_files),
            "git_dirty_docs": bool(docs_files),
            "git_dirty_files": sorted(set(all_files)),
            "code_dirty_files": sorted(set(code_files)),
            "docs_dirty_files": sorted(set(docs_files)),
        }
    except Exception:
        return {
            "git_dirty": None,
            "git_dirty_code": None,
            "git_dirty_docs": None,
            "git_dirty_files": [],
            "code_dirty_files": [],
            "docs_dirty_files": [],
        }


def _git_is_dirty(project_root: Path) -> Optional[bool]:
    return _inspect_git_dirty_status(project_root)["git_dirty"]


def _git_code_diff_text(project_root: Path) -> str:
    try:
        res = subprocess.run(
            ["git", "diff", "HEAD", "--", "src", "scripts", "pyproject.toml"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
        if res.returncode == 0:
            return res.stdout
    except Exception:
        pass
    return ""


def compute_config_sha256(cfg: Dict[str, Any]) -> str:
    """Berechnet einen deterministischen SHA-256-Hash über ein Konfigurations-Dictionary."""
    canonical = json.dumps(cfg, sort_keys=True, default=str, ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def collect_runtime_environment_telemetry() -> Dict[str, Any]:
    """Erfasst Hardware-, Thread- und Paketversionen leichtgewichtig über `importlib.metadata` (ohne DL-Import)."""
    tracked_pkgs = (
        "numpy", "pandas", "scipy", "scikit-learn", "statsmodels",
        "xgboost", "lifelines", "scikit-survival", "duckdb",
        "torch", "tensorflow", "keras",
    )
    versions: Dict[str, Optional[str]] = {}
    for pkg in tracked_pkgs:
        try:
            versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versions[pkg] = None

    ram_gb: Optional[float] = None
    try:
        import psutil
        ram_gb = round(float(psutil.virtual_memory().total) / (1024.0 ** 3), 2)
    except Exception:
        ram_gb = None

    return {
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_count_logical": os.cpu_count(),
        "ram_total_gb": ram_gb,
        "omp_num_threads": os.environ.get("OMP_NUM_THREADS"),
        "package_versions": versions,
    }


def validate_estimand_evaluation_record(rec: Dict[str, Any], label: str = "") -> List[str]:
    """
    Prüft den Estimand-Vertrag eines ADEMP-/IV-Evaluations-Eintrags:
      - Bei `exact_estimand_match == False` MÜSSEN `bias`, `rmse` und `coverage_95_pct` `None` sein;
        `reference_gap` muss vorhanden sein.
      - Bei `exact_estimand_match == True` muss `bias` numerisch ausgewiesen sein.
    """
    errors: List[str] = []
    exact = rec.get("exact_estimand_match")
    if not isinstance(exact, bool):
        errors.append(f"{label}: 'exact_estimand_match' fehlt oder ist kein bool ({exact!r}).")
        return errors

    if not exact:
        for forbidden_key in ("bias", "rmse", "coverage_95_pct"):
            if rec.get(forbidden_key) is not None:
                errors.append(
                    f"{label}: '{forbidden_key}' darf bei exact_estimand_match=False nicht gesetzt sein "
                    f"(gefunden: {rec.get(forbidden_key)!r})."
                )
        if "reference_gap" not in rec:
            errors.append(f"{label}: 'reference_gap' muss bei exact_estimand_match=False ausgewiesen werden.")
    else:
        if rec.get("bias") is None:
            errors.append(f"{label}: 'bias' darf bei exact_estimand_match=True nicht None sein.")
    return errors


def assert_clean_code_if_required(
    project_root: Optional[Union[str, Path]] = None,
    require_clean_code: bool = False,
) -> Dict[str, Any]:
    """
    Prüft optional bereits beim Start eines kanonischen Laufs (`fail-fast`), ob
    uncommittete Code-Änderungen in `src/`, `scripts/` oder `pyproject.toml` vorliegen (`AP 14.10`).
    """
    root = Path(project_root) if project_root else resolve_repo_root(__file__)
    dirty_info = _inspect_git_dirty_status(root)
    if require_clean_code and dirty_info.get("git_dirty_code"):
        raise RuntimeError(
            "Kanonischer Lauf abgebrochen (--require_clean_code): uncommittete Code-Änderungen in "
            f"{dirty_info.get('code_dirty_files')}. Bitte zuerst sauber committen!"
        )
    return dirty_info


def write_run_manifest(
    output_dir: Union[str, Path],
    *,
    run_id: str,
    dgp_version: str = "5.0",
    config: Optional[Dict[str, Any]] = None,
    population_seed: Optional[int] = None,
    split_seed: Optional[int] = 42,
    n_students: Optional[int] = None,
    data_dir: Optional[Union[str, Path]] = None,
    project_root: Optional[Union[str, Path]] = None,
    require_clean_code: bool = False,
    extra: Optional[Dict[str, Any]] = None,
) -> Path:
    """
    Schreibt `run_manifest.json` in `output_dir` und gibt den Dateipfad zurück (`AP 14.10`).
    Unterscheidet `git_dirty_code` (`src/`, `scripts/`, `pyproject.toml`) von `git_dirty_docs`.
    Bei `require_clean_code=True` bricht der Lauf mit `RuntimeError` ab, sobald uncommittete
    Code-Änderungen vorliegen; andernfalls wird ein vorhandener Code-Diff als
    `run_manifest.code_diff.patch` samt SHA-256 neben dem Manifest archiviert.
    """
    out_path = Path(output_dir)
    root = Path(project_root) if project_root else resolve_repo_root(__file__)
    dirty_info = assert_clean_code_if_required(root, require_clean_code=require_clean_code)

    out_path.mkdir(parents=True, exist_ok=True)
    code_diff_sha256: Optional[str] = None
    code_diff_patch_name: Optional[str] = None
    if dirty_info.get("git_dirty_code"):
        diff_txt = _git_code_diff_text(root)
        if diff_txt.strip():
            code_diff_sha256 = hashlib.sha256(diff_txt.encode("utf-8")).hexdigest()
            patch_file = out_path / "run_manifest.code_diff.patch"
            patch_file.write_text(diff_txt, encoding="utf-8")
            code_diff_patch_name = patch_file.name

    manifest: Dict[str, Any] = {
        "run_id": str(run_id),
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": _git_short_commit(root),
        "git_dirty": dirty_info.get("git_dirty"),
        "git_dirty_code": dirty_info.get("git_dirty_code"),
        "git_dirty_docs": dirty_info.get("git_dirty_docs"),
        "git_dirty_files": dirty_info.get("git_dirty_files", []),
        "git_code_diff_sha256": code_diff_sha256,
        "git_code_diff_patch": code_diff_patch_name,
        "dgp_version": str(dgp_version),
        "config_sha256": compute_config_sha256(config) if config is not None else None,
        "population_seed": int(population_seed) if population_seed is not None else None,
        "split_seed": int(split_seed) if split_seed is not None else None,
        "n_students": int(n_students) if n_students is not None else None,
        "data_dir": _rel_posix(data_dir, root) if data_dir is not None else None,
        "environment": collect_runtime_environment_telemetry(),
    }
    if extra:
        manifest["extra"] = extra

    manifest_file = out_path / "run_manifest.json"
    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    return manifest_file


def load_run_manifest(manifest_or_dir: Union[str, Path]) -> Dict[str, Any]:
    path = Path(manifest_or_dir)
    if path.is_dir():
        path = path / "run_manifest.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# =============================================================================
# 2. Sichere JSON-Keypath-Auflösung & Arithmetik
# =============================================================================

def resolve_json_keypath(data: Any, keypath: str) -> Any:
    """
    Löst verschachtelte Pfade in geladenen JSON-Objekten auf.
    Unterstützt Punktnotation (`a.b.c`), numerische Listenindizes (`items.0.val`)
    sowie Feld-Selektoren auf Listen von Objekten (`estimators[name=dml].ate_pp`).
    """
    cur = data
    if not keypath or not keypath.strip():
        return cur

    tokens: List[str] = []
    buf = []
    in_bracket = False
    for ch in keypath.strip():
        if ch == "[":
            if buf:
                tokens.append("".join(buf))
                buf = []
            in_bracket = True
            buf.append(ch)
        elif ch == "]":
            buf.append(ch)
            tokens.append("".join(buf))
            buf = []
            in_bracket = False
        elif ch == "." and not in_bracket:
            if buf:
                tokens.append("".join(buf))
                buf = []
        else:
            buf.append(ch)
    if buf:
        tokens.append("".join(buf))

    for tok in tokens:
        if tok.startswith("[") and tok.endswith("]"):
            inner = tok[1:-1].strip()
            if "=" in inner:
                field, expected = [p.strip() for p in inner.split("=", 1)]
                expected = expected.strip("'\"")
                if not isinstance(cur, list):
                    raise KeyError(f"Selektor {tok} erwartet Liste, erhielt {type(cur).__name__}")
                matched = [
                    item for item in cur
                    if isinstance(item, dict) and str(item.get(field)) == expected
                ]
                if not matched:
                    raise KeyError(f"Kein Listenelement mit {field}={expected!r} gefunden")
                cur = matched[0]
            else:
                idx = int(inner)
                cur = cur[idx]
        elif isinstance(cur, list) and tok.isdigit():
            cur = cur[int(tok)]
        elif isinstance(cur, dict):
            if tok not in cur:
                raise KeyError(f"Schlüssel {tok!r} fehlt (verfügbar: {list(cur.keys())[:10]})")
            cur = cur[tok]
        else:
            raise KeyError(f"Kann Token {tok!r} nicht auf Typ {type(cur).__name__} anwenden")
    return cur


_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_ALLOWED_UNARYOPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}
_ALLOWED_FUNCS = {
    "abs": abs,
    "min": min,
    "max": max,
}


def safe_eval_arith(expr: str, variables: Dict[str, float]) -> float:
    """Wertet einen rein arithmetischen Ausdruck sicher über `ast` aus (ohne `eval`)."""
    tree = ast.parse(expr.strip(), mode="eval")

    def _eval_node(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval_node(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id not in variables:
                raise KeyError(f"Unbekannte Variable {node.id!r} in Formel {expr!r}")
            return float(variables[node.id])
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            return _ALLOWED_BINOPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
            return _ALLOWED_UNARYOPS[type(node.op)](_eval_node(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _ALLOWED_FUNCS:
            args = [_eval_node(a) for a in node.args]
            return float(_ALLOWED_FUNCS[node.func.id](*args))
        raise ValueError(f"Nicht erlaubtes AST-Konstrukt {type(node).__name__} in {expr!r}")

    return float(_eval_node(tree))


# =============================================================================
# 3. Zahlenformatierung mit Inline-Herkunftsausweis (@prov / @prov-calc)
# =============================================================================

def _rel_posix(path: Union[str, Path], project_root: Optional[Union[str, Path]]) -> str:
    p = Path(path)
    if project_root is not None:
        try:
            p = p.resolve().relative_to(Path(project_root).resolve())
        except Exception:
            pass
    return str(p).replace("\\", "/")


def repo_relative_posix(path: Union[str, Path], project_root: Optional[Union[str, Path]] = None) -> str:
    """Gibt einen plattformunabhängigen POSIX-Relativpfad relativ zu `project_root` zurück."""
    return _rel_posix(path, project_root)


def format_number(
    val: Optional[Union[int, float]],
    *,
    decimals: int = 4,
    decimal_comma: bool = True,
    signed: bool = False,
    thousand_sep: bool = False,
    null_repr: str = "null",
) -> str:
    """Formatiert numerische Werte unter strikter Wahrung der Zero-Imputation-Policy."""
    if val is None:
        return null_repr
    if isinstance(val, (int,)) and decimals == 0:
        if thousand_sep:
            raw = f"{val:+d}" if signed else f"{val:,d}"
            if signed and thousand_sep:
                sign = "+" if val >= 0 else "-"
                raw = sign + f"{abs(val):,d}"
            return raw.replace(",", ".") if decimal_comma else raw
        return f"{val:+d}" if signed else f"{val:d}"

    fval = float(val)
    fmt = f"{fval:+,.{decimals}f}" if (signed and thousand_sep) else (
        f"{fval:+.{decimals}f}" if signed else (
            f"{fval:,.{decimals}f}" if thousand_sep else f"{fval:.{decimals}f}"
        )
    )
    if decimal_comma:
        fmt = fmt.replace(",", "_THOU_").replace(".", ",").replace("_THOU_", ".")
    return fmt


def prov_val(
    json_path: Union[str, Path],
    keypath: str,
    *,
    decimals: int = 4,
    decimal_comma: bool = True,
    signed: bool = False,
    thousand_sep: bool = False,
    scale: float = 1.0,
    suffix: str = "",
    bold: bool = False,
    null_repr: str = "null",
    project_root: Optional[Union[str, Path]] = None,
) -> str:
    """
    Liest einen Einzelwert aus `json_path :: keypath`, formatiert ihn und hängt den
    maschinenprüfbaren HTML-Kommentar `<!-- @prov: ... -->` an.
    """
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    raw = resolve_json_keypath(data, keypath)
    rel_path = _rel_posix(json_path, project_root)

    if raw is None:
        txt = f"**{null_repr}**" if bold else null_repr
        return f"{txt}<!-- @prov: {rel_path} :: {keypath} -->"

    scaled = float(raw) * float(scale) if scale != 1.0 else raw
    num_str = format_number(
        scaled,
        decimals=decimals,
        decimal_comma=decimal_comma,
        signed=signed,
        thousand_sep=thousand_sep,
        null_repr=null_repr,
    )
    full_txt = f"{num_str}{suffix}"
    if bold:
        full_txt = f"**{full_txt}**"

    if scale == 1.0:
        tag = f"<!-- @prov: {rel_path} :: {keypath} -->"
    else:
        tag = f"<!-- @prov-calc: a*{scale} ; a={rel_path}::{keypath} -->"
    return f"{full_txt}{tag}"


def prov_calc(
    expr: str,
    sources: Dict[str, Tuple[Union[str, Path], str]],
    *,
    decimals: int = 2,
    decimal_comma: bool = True,
    signed: bool = False,
    suffix: str = "",
    bold: bool = False,
    null_repr: str = "null",
    project_root: Optional[Union[str, Path]] = None,
) -> str:
    """
    Berechnet eine abgeleitete Kennzahl über `expr` aus benannten JSON-Quellen `sources`
    und hängt das GFM-tabellensichere `<!-- @prov-calc: expr ; var=path::key ; ... -->` an.
    """
    resolved_vars: Dict[str, float] = {}
    src_specs: List[str] = []
    has_null = False

    for var_name, (jpath, kpath) in sources.items():
        rel_p = _rel_posix(jpath, project_root)
        src_specs.append(f"{var_name}={rel_p}::{kpath}")
        with open(jpath, "r", encoding="utf-8") as f:
            data = json.load(f)
        val = resolve_json_keypath(data, kpath)
        if val is None:
            has_null = True
        else:
            resolved_vars[var_name] = float(val)

    tag = f"<!-- @prov-calc: {expr} ; {' ; '.join(src_specs)} -->"
    if has_null:
        txt = f"**{null_repr}**" if bold else null_repr
        return f"{txt}{tag}"

    result = safe_eval_arith(expr, resolved_vars)
    num_str = format_number(result, decimals=decimals, decimal_comma=decimal_comma, signed=signed)
    full_txt = f"{num_str}{suffix}"
    if bold:
        full_txt = f"**{full_txt}**"
    return f"{full_txt}{tag}"


# =============================================================================
# 4. Markdown-Tabellen- & Framework-Paritäts-Renderer
# =============================================================================

def render_markdown_table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    alignments: Optional[Sequence[str]] = None,
) -> str:
    """Erzeugt eine sauber formatierte GitHub-Flavored-Markdown-Tabelle."""
    if alignments is None:
        alignments = ["left"] + ["right"] * (len(headers) - 1)
    align_map = {"left": ":---", "center": ":---:", "right": "---:"}
    sep_cells = [align_map.get(a, "---") for a in alignments]

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(sep_cells) + " |",
    ]
    for r in rows:
        lines.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(lines)


def render_manifest_footer(
    manifest_path: Union[str, Path],
    *,
    project_root: Optional[Union[str, Path]] = None,
) -> str:
    """Erzeugt die standardisierte sichtbare Herkunftszeile unter Haupttabellen (mit @prov-geprüften Integer-Feldern)."""
    m = load_run_manifest(manifest_path)
    rel = _rel_posix(manifest_path, project_root)
    p_seed = (
        prov_val(manifest_path, "population_seed", decimals=0, thousand_sep=False, project_root=project_root)
        if m.get("population_seed") is not None
        else "?"
    )
    s_seed = (
        prov_val(manifest_path, "split_seed", decimals=0, thousand_sep=False, project_root=project_root)
        if m.get("split_seed") is not None
        else "?"
    )
    n_stud = (
        prov_val(manifest_path, "n_students", decimals=0, thousand_sep=False, project_root=project_root)
        if m.get("n_students") is not None
        else "?"
    )
    cfg_sha_short = str(m.get("config_sha256") or "unknown")[:12]
    return (
        f"*Quelle: `{rel}` "
        f"(DGP V{m.get('dgp_version', '?')}, "
        f"Pop-Seed {p_seed}, "
        f"Split-Seed {s_seed}, "
        f"N = {n_stud}, "
        f"Config-SHA `{cfg_sha_short}`, "
        f"Commit `{m.get('git_commit', 'unknown')}`).*"
    )


def render_keras_vs_pytorch_table(
    pairs: Iterable[Dict[str, Any]],
    *,
    decimal_comma: bool = True,
    project_root: Optional[Union[str, Path]] = None,
) -> str:
    """
    Rendert eine 100 % JSON-basierte Vergleichstabelle zwischen gepaarten Keras-3- und
    PyTorch-2.x-Modellen mit primärer Diskriminations-/Regressionsmetrik, BSS und Delta.

    Jeder Eintrag in `pairs` erwartet:
        {
            "label": "Semester GRU (Standard, prev)",
            "keras_json": Path(...),
            "torch_json": Path(...),
            "primary_key": "roc_auc",     # oder "r2", "c_index"
            "bss_key": "brier_skill_score" # optional
        }
    """
    headers = [
        "Modellfamilie & Setup",
        "Primärmetrik",
        "Keras 3",
        "PyTorch 2.x",
        "Δ (PyTorch − Keras)",
        "BSS Keras",
        "BSS PyTorch",
    ]
    rows: List[List[str]] = []
    for item in pairs:
        k_path = Path(item["keras_json"])
        t_path = Path(item["torch_json"])
        pkey = item["primary_key"]
        bss_key = item.get("bss_key", "brier_skill_score")

        k_val = prov_val(k_path, pkey, decimals=4, decimal_comma=decimal_comma, project_root=project_root)
        t_val = prov_val(t_path, pkey, decimals=4, decimal_comma=decimal_comma, project_root=project_root)
        diff_val = prov_calc(
            "t - k",
            {"t": (t_path, pkey), "k": (k_path, pkey)},
            decimals=4,
            decimal_comma=decimal_comma,
            signed=True,
            project_root=project_root,
        )

        with open(k_path, "r", encoding="utf-8") as fk:
            kd = json.load(fk)
        with open(t_path, "r", encoding="utf-8") as ft:
            td = json.load(ft)

        k_bss = (
            prov_val(k_path, bss_key, decimals=4, decimal_comma=decimal_comma, project_root=project_root)
            if bss_key in kd and kd[bss_key] is not None
            else "null"
        )
        t_bss = (
            prov_val(t_path, bss_key, decimals=4, decimal_comma=decimal_comma, project_root=project_root)
            if bss_key in td and td[bss_key] is not None
            else "null"
        )

        rows.append([item["label"], f"`{pkey}`", k_val, t_val, diff_val, k_bss, t_bss])

    return render_markdown_table(
        headers,
        rows,
        alignments=["left", "center", "right", "right", "right", "right", "right"],
    )
