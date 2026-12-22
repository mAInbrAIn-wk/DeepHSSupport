"""
Deterministischer Berichts-Renderer für DeepSupport (Simulator DGP V5.1).
=========================================================================
Erzeugt ausschließlich aus versionierten JSON-Artefakten (`outputs/`) über
`table_renderer.py` die zweigeteilte Startseiten-Vektorgrafik
`docs/assets/policy_budget_crossover_v5.svg` (inkl. `p2,5–p97,5`-Seed-Bändern
und gepaarter Differenz zur 2-Variablen-Regel) sowie die sechs aktiven Referenzdokumente:
  1. `docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`
  2. `docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md`
  3. `README.md`
  4. `docs/EXECUTIVE_SUMMARY_EN.md`
  5. `LIMITATIONEN_FUTURE_WORK.md`
  6. `docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`

Jede empirische Kennzahl (Dezimalzahl wie Fallzahl/Ganzzahl) trägt einen maschinenprüfbaren
`<!-- @prov: ... -->`- bzw. `<!-- @prov-calc: ... -->`-Herkunftsausweis für `provenance_auditor.py --strict`.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional
import xml.etree.ElementTree as ET

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from deepsupport.data_engine.config import CONFIG
from deepsupport.evaluation.readme_renderer import (
    LIVE_EXPLORER_URL,
    render_concise_readme,
    render_readme_en,
)
from deepsupport.evaluation.svg_charts import (
    render_capacity_crowding_svg,
    render_causal_forest_plot_svg,
    render_deepsurv_cif_calibration_svg,
    render_individual_effect_2x2_svg,
    render_off_policy_evaluation_svg,
    render_worlds_branching_timeline_svg,
    render_worlds_waterfall_and_strata_svg,
)
from deepsupport.evaluation.table_renderer import (
    prov_calc,
    prov_val,
    read_package_version,
    render_keras_vs_pytorch_table,
    render_manifest_footer,
    render_markdown_table,
    write_run_manifest,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
PKG_VERSION = read_package_version(PROJECT_ROOT)
PKG_MAJOR_MINOR = ".".join(PKG_VERSION.split(".")[:2])
PKG_TAG_LOWER = f"v{PKG_MAJOR_MINOR}"

# Primäre DGP-V5.1-Artefaktpfade (Release dynamisch aus pyproject.toml)
V51_OUT = PROJECT_ROOT / "outputs" / "S01_baseline_v51"
V51_M = V51_OUT / "metrics"
V50_OUT = PROJECT_ROOT / "outputs" / "_archive" / "S01_baseline_v5"
V50_M = V50_OUT / "metrics"

V5_OUT = V50_OUT
V5_M = V50_M
V4_M = PROJECT_ROOT / "outputs" / "_archive" / "S01_baseline_post_refactor" / "metrics"
V4_GT = PROJECT_ROOT / "outputs" / "_archive" / "S01_baseline" / "metrics" / "causal_ground_truth_benchmark.json"

_MS_V51 = PROJECT_ROOT / "outputs" / "multiseed_v51" / "metrics" / "multiseed_ademp_summary.json"
MS_JSON = _MS_V51
MS_MANIFEST = MS_JSON.parent.parent / "run_manifest.json"
GRID_JSON = V50_M / "full_sensitivity_grid_v5_results.json"
SWEEP_JSON = V50_M / "v5_grid_causal_sweep_summary.json"

_CONTRAST_V51 = PROJECT_ROOT / "outputs" / "contrast_scenarios_v51" / "metrics" / "contrast_scenarios_v5_summary.json"
CONTRAST_JSON = _CONTRAST_V51
CONTRAST_MANIFEST = CONTRAST_JSON.parent.parent / "run_manifest.json"
CONTRAST_IS_V51 = False

VOL_AUDIT_JSON = V50_M / "world_I_realized_volume_audit.json"

_ABL_V51 = PROJECT_ROOT / "outputs" / "ablation_twin_v51" / "ablation_benchmark_summary.json"
TWIN_V51_JSON = PROJECT_ROOT / "outputs" / "ablation_twin_v51" / "strict_twin_multiseed_summary.json"
ABL_V5_JSON = _ABL_V51
ABL_IS_V51 = False

_STAGE2_V51 = PROJECT_ROOT / "outputs" / "overnight_v51_extensions" / "stage2_multiseed_dl_and_policy" / "stage2_multiseed_summary.json"
STAGE2_JSON = _STAGE2_V51

_STAGE3_V51 = PROJECT_ROOT / "outputs" / "overnight_v51_extensions" / "stage3_falsification_and_policy_stress" / "stage3_falsification_stress_summary.json"
STAGE3_JSON = _STAGE3_V51

_IV_V51 = PROJECT_ROOT / "outputs" / "iv_encouragement_v51" / "metrics" / "iv_encouragement_summary.json"
IV_JSON = _IV_V51

SEL_BIAS_JSON = V50_M / "selection_bias_control_overview.json"
MECH_V51_JSON = V51_M / "psychosocial_feedback_mechanism_experiment.json"
DEEPSURV_CIF_V51_JSON = V51_M / "deepsurv_competing_risk_cif_calibration.json"
OVERNIGHT_V57_DIR = PROJECT_ROOT / "outputs" / "overnight_v57_local"
SPLITMIX64_AUDIT_JSON = OVERNIGHT_V57_DIR / "exam_noise_splitmix64_audit.json"
NEURAL_DML_NULL_JSON = OVERNIGHT_V57_DIR / "neural_dml_sharp_null_audit.json"
POLICY_R50_V51_JSON = OVERNIGHT_V57_DIR / "policy_multiseed_R50_v51" / "policy_R50_summary.json"
LC_AUDIT_JSON = PROJECT_ROOT / "outputs" / "learning_curves_v51" / "metrics" / "learning_curve_audit_summary.json"
STAGE2_GRU_V57_JSON = PROJECT_ROOT / "outputs" / "overnight_v51_extensions" / "stage2_multiseed_dl_v57" / "stage2_exam_gru_v57_summary.json"
CLEAN_VERIFY_DIFF_JSON = PROJECT_ROOT / "outputs" / "clean_verify_v58" / "clean_verification_diff.json"
CLEAN_VERIFY_IV_JSON = PROJECT_ROOT / "outputs" / "clean_verify_v58" / "iv_encouragement_v58" / "metrics" / "iv_encouragement_summary.json"
RULE_STRESS_JSON = PROJECT_ROOT / "outputs" / "stress_test_2var_rule_v51" / "metrics" / "rule_stresstest_summary.json"
EXANTE_CASE_JSON = V51_M / "exante_vs_expost_case_example.json"
FAIR_XGB_50K_JSON = PROJECT_ROOT / "outputs" / "fair_xgb_vs_gru_v51" / "metrics" / "fair_xgb_tuning_50k_summary.json"
FAIR_XGB_R20_JSON = PROJECT_ROOT / "outputs" / "fair_xgb_vs_gru_v51" / "metrics" / "fair_xgb_tuning_R20_summary.json"
DECISION_MAP_JSON = PROJECT_ROOT / "outputs" / "decision_map_2var_vs_uplift_v51" / "metrics" / "decision_map_summary.json"
STUDENT_TIME_JSON = PROJECT_ROOT / "outputs" / "student_time_scarcity_v51" / "metrics" / "student_time_scarcity_summary.json"
EXANTE_K_CONV_JSON = V51_M / "exante_k_convergence_audit.json"
HOUR_BUDGET_MS_JSON = PROJECT_ROOT / "outputs" / "hour_budget_multiseed_v51" / "metrics" / "hour_budget_multiseed_summary.json"
KNAPSACK_STRESS_JSON = PROJECT_ROOT / "outputs" / "knapsack_and_cost_stress_v51" / "metrics" / "knapsack_cost_stress_summary.json"
UCI_ANCHOR_JSON = PROJECT_ROOT / "outputs" / "uci_real_data_anchor" / "metrics" / "uci_real_data_anchor_summary.json"
EVALUES_JSON = PROJECT_ROOT / "outputs" / "evalues_psychosozial_v51" / "metrics" / "evalues_psychosozial_summary.json"
FAIRNESS_JSON = PROJECT_ROOT / "outputs" / "fairness_allocation_v51" / "metrics" / "fairness_allocation_summary.json"
GFORMULA_JSON = PROJECT_ROOT / "outputs" / "parametric_gformula_v51" / "metrics" / "parametric_gformula_summary.json"
CROWDING_JSON = PROJECT_ROOT / "outputs" / "capacity_crowding_v51" / "metrics" / "capacity_crowding_summary.json"
CROWDING_MANIFEST = CROWDING_JSON.parent.parent / "run_manifest.json"
OPE_JSON = PROJECT_ROOT / "outputs" / "off_policy_evaluation_v51" / "metrics" / "ope_benchmark_summary.json"
OPE_MANIFEST = OPE_JSON.parent.parent / "run_manifest.json"
OULAD_JSON = PROJECT_ROOT / "outputs" / "oulad_real_sequence_anchor" / "metrics" / "oulad_real_sequence_summary.json"
OULAD_MANIFEST = OULAD_JSON.parent.parent / "run_manifest.json"


def _grid_arr_min_max_indices(grid_path: Path) -> tuple[int, str, int, str]:
    """Bestimmt Minimum- und Maximum-Index von `arr_total_A_vs_B_pp` dynamisch (AP 18.3, kein Hardcoding!)."""
    rows = _load_json_dict(grid_path)
    min_i = min(range(len(rows)), key=lambda i: float(rows[i]["arr_total_A_vs_B_pp"]))
    max_i = max(range(len(rows)), key=lambda i: float(rows[i]["arr_total_A_vs_B_pp"]))
    return (
        min_i,
        str(rows[min_i].get("scenario_id") or rows[min_i].get("scenario") or f"S{min_i + 1:02d}"),
        max_i,
        str(rows[max_i].get("scenario_id") or rows[max_i].get("scenario") or f"S{max_i + 1:02d}"),
    )


def _refresh_paths() -> None:
    """Aktualisiert die Artefaktpfade dynamisch auf den jeweils neuesten `*_v51`-Stand."""
    global V5_OUT, V5_M, MS_JSON, MS_MANIFEST, GRID_JSON, SWEEP_JSON
    global CONTRAST_JSON, CONTRAST_MANIFEST, CONTRAST_IS_V51, VOL_AUDIT_JSON
    global ABL_V5_JSON, ABL_IS_V51, STAGE2_JSON, STAGE3_JSON, IV_JSON, SEL_BIAS_JSON

    V5_OUT = V51_OUT if (V51_M / "causal_ground_truth_benchmark.json").exists() else V50_OUT
    V5_M = V5_OUT / "metrics"

    MS_JSON = _MS_V51 if _MS_V51.exists() else (PROJECT_ROOT / "outputs" / "_archive" / "multiseed_v5" / "metrics" / "multiseed_ademp_summary.json")
    MS_MANIFEST = MS_JSON.parent.parent / "run_manifest.json"

    GRID_JSON = (
        V51_M / "full_sensitivity_grid_v51_results.json"
        if (V51_M / "full_sensitivity_grid_v51_results.json").exists()
        else (V50_M / "full_sensitivity_grid_v5_results.json")
    )
    SWEEP_JSON = (
        V51_M / "v51_grid_causal_sweep_summary.json"
        if (V51_M / "v51_grid_causal_sweep_summary.json").exists()
        else (V50_M / "v5_grid_causal_sweep_summary.json")
    )

    CONTRAST_IS_V51 = _CONTRAST_V51.exists()
    CONTRAST_JSON = _CONTRAST_V51 if CONTRAST_IS_V51 else (PROJECT_ROOT / "outputs" / "_archive" / "contrast_scenarios_v5" / "metrics" / "contrast_scenarios_v5_summary.json")
    CONTRAST_MANIFEST = CONTRAST_JSON.parent.parent / "run_manifest.json"

    VOL_AUDIT_JSON = (
        V51_M / "world_I_realized_volume_audit.json"
        if (V51_M / "world_I_realized_volume_audit.json").exists()
        else (V50_M / "world_I_realized_volume_audit.json")
    )

    ABL_IS_V51 = _ABL_V51.exists()
    ABL_V5_JSON = _ABL_V51 if ABL_IS_V51 else (PROJECT_ROOT / "outputs" / "_archive" / "overnight_v5_extensions" / "stage1_ablation_v5" / "ablation_benchmark_summary.json")

    STAGE2_JSON = _STAGE2_V51 if _STAGE2_V51.exists() else (PROJECT_ROOT / "outputs" / "_archive" / "overnight_v5_extensions" / "stage2_multiseed_dl_and_policy" / "stage2_multiseed_summary.json")
    STAGE3_JSON = _STAGE3_V51 if _STAGE3_V51.exists() else (PROJECT_ROOT / "outputs" / "_archive" / "overnight_v5_extensions" / "stage3_falsification_and_policy_stress" / "stage3_falsification_stress_summary.json")
    IV_JSON = _IV_V51 if _IV_V51.exists() else (PROJECT_ROOT / "outputs" / "_archive" / "iv_encouragement_v5" / "metrics" / "iv_encouragement_summary.json")

    SEL_BIAS_JSON = (
        V51_M / "selection_bias_control_overview.json"
        if (V51_M / "selection_bias_control_overview.json").exists()
        else (V50_M / "selection_bias_control_overview.json")
    )


_refresh_paths()


def _dl_single_metric(fname: str) -> Path:
    """Löst Einzelmodell-Metrikdateien bevorzugt in `S01_baseline_v51/metrics/` auf (Fallback `S01_baseline_v5/metrics/`)."""
    p51 = V51_M / fname
    return p51 if p51.exists() else (V50_M / fname)


def _iv_keys(iv_path: Path) -> tuple[str, str, str]:
    """Liefert `(ref_key, mc_key, true_late_key)` kompatibel mit parameterneutralem V5.6- und Alt-Schema."""
    d = _load_json_dict(iv_path)
    rk = "reference_run" if "reference_run" in d else "reference_run_N50k"
    mk = "multiseed" if "multiseed" in d else "multiseed_ademp_R20"
    lk = "true_treatment_late_pp" if "true_treatment_late_pp" in d[rk]["ground_truth"] else "true_late_pp"
    return rk, mk, lk


def _load_json_dict(jpath: Path) -> Dict[str, Any]:
    with open(jpath, "r", encoding="utf-8") as f:
        return json.load(f)


def _pv(
    jpath: Path,
    keypath: str,
    *,
    decimals: int = 4,
    signed: bool = False,
    thousand_sep: bool = False,
    scale: float = 1.0,
    suffix: str = "",
    bold: bool = False,
) -> str:
    return prov_val(
        jpath,
        keypath,
        decimals=decimals,
        decimal_comma=True,
        signed=signed,
        thousand_sep=thousand_sep,
        scale=scale,
        suffix=suffix,
        bold=bold,
        project_root=PROJECT_ROOT,
    )


def _pc(
    expr: str,
    sources: Dict[str, tuple[Path, str]],
    *,
    decimals: int = 2,
    signed: bool = False,
    suffix: str = "",
    bold: bool = False,
) -> str:
    return prov_calc(
        expr,
        sources,
        decimals=decimals,
        decimal_comma=True,
        signed=signed,
        suffix=suffix,
        bold=bold,
        project_root=PROJECT_ROOT,
    )


def _ci_pair(jpath: Path, low_key: str, high_key: str, *, decimals: int = 3, signed: bool = False, suffix: str = "") -> str:
    lo = _pv(jpath, low_key, decimals=decimals, signed=signed, suffix=suffix)
    hi = _pv(jpath, high_key, decimals=decimals, signed=signed, suffix=suffix)
    return f"[{lo}; {hi}]"


def _pv_en(
    jpath: Path,
    keypath: str,
    *,
    decimals: int = 4,
    signed: bool = False,
    thousand_sep: bool = False,
    scale: float = 1.0,
    suffix: str = "",
    bold: bool = False,
) -> str:
    return prov_val(
        jpath,
        keypath,
        decimals=decimals,
        decimal_comma=False,
        signed=signed,
        thousand_sep=thousand_sep,
        scale=scale,
        suffix=suffix,
        bold=bold,
        project_root=PROJECT_ROOT,
    )


def _pc_en(
    expr: str,
    sources: Dict[str, tuple[Path, str]],
    *,
    decimals: int = 2,
    signed: bool = False,
    suffix: str = "",
    bold: bool = False,
) -> str:
    return prov_calc(
        expr,
        sources,
        decimals=decimals,
        decimal_comma=False,
        signed=signed,
        suffix=suffix,
        bold=bold,
        project_root=PROJECT_ROOT,
    )

def render_policy_budget_crossover_svg() -> Optional[Path]:
    """
    Rendert `docs/assets/policy_budget_crossover_v5.svg` als zweigeteilte Vektorgrafik (`AP 11.7`):
      - Oberes Panel: Verhinderte Nicht-Abschlüsse (`y_noncompletion_h16`) pro 1.000 Aktive gegen Budget
        (`5 %..30 %`) inkl. `p2,5–p97,5`-Seed-Unsicherheitsbändern (`R = 50`) und Ex-ante-Referenz.
      - Unteres Panel: Gepaarte Differenz gegenüber der 2-Variablen-Regel (`DR-AIPW − 2-Var.` &
        `Pilot-Regime − 2-Var.`) inkl. `p2,5–p97,5`-Seed-Bändern und Nulllinie.
    """
    src_svg_json = POLICY_R50_V51_JSON if POLICY_R50_V51_JSON.exists() else STAGE2_JSON
    if not src_svg_json.exists():
        return None
    s2 = _load_json_dict(src_svg_json)
    mb_key = "policy_t2_multi_budget_R50_summary" if "policy_t2_multi_budget_R50_summary" in s2 else "policy_t2_multi_budget_summary"
    mb = s2.get(mb_key, {})
    k_rep_svg = int(s2.get("exante_future_replicates_K", 12))
    budgets = [5, 10, 15, 20, 25, 30]
    if not all(f"budget_{b}pct" in mb for b in budgets):
        return None

    b10_strats = mb["budget_10pct"]["strategies_prevented_per_1000"]
    has_pilot = "pilot_regime_cate" in b10_strats
    has_exante = "exante_conditional_oracle_bound" in b10_strats

    series_specs = []
    if has_exante:
        series_specs.append((
            "exante_conditional_oracle_bound",
            f"Ex-ante-MC-Referenz (K = {k_rep_svg} Zukunftsreplikate an t0 = 2)",
            "#0f172a",
            "3,3",
            2.1,
            False,
        ))
    if has_pilot:
        series_specs.append((
            "pilot_regime_cate",
            "Regime-Pilot-Priorisierungsscore (50/50-Pilot, Mehrsemester-Zugang)",
            "#059669",
            "6,4",
            2.6,
            True,
        ))
    series_specs.extend([
        ("dr_aipw_cate", "Beobachtungs-Priorisierungsscore DR-AIPW (Sem.-3-Teilnahme)", "#4f46e5", "", 3.0, True),
        ("admin_rule_2var", "2-Variablen-Verwaltungsregel (gpa_s1s2 + 0,5 * fails_s1s2)", "#d97706", "", 2.8, True),
        ("ml_risk_score", "Reines ML-Abbruchrisiko (standard)", "#e11d48", "", 2.4, False),
        ("random_lottery", "Zufallslotterie (analytischer Erwartungswert k / N_test)", "#64748b", "4,4", 2.0, False),
    ])

    vals_by_key: Dict[str, List[float]] = {}
    band_lo_by_key: Dict[str, List[float]] = {}
    band_hi_by_key: Dict[str, List[float]] = {}
    max_v = 30.0
    for key, *_ in series_specs:
        pts = [float(mb[f"budget_{b}pct"]["strategies_prevented_per_1000"][key]["mean"]) for b in budgets]
        los = [float(mb[f"budget_{b}pct"]["strategies_prevented_per_1000"][key].get("p2_5") or pt) for b, pt in zip(budgets, pts)]
        his = [float(mb[f"budget_{b}pct"]["strategies_prevented_per_1000"][key].get("p97_5") or pt) for b, pt in zip(budgets, pts)]
        vals_by_key[key] = pts
        band_lo_by_key[key] = los
        band_hi_by_key[key] = his
        max_v = max(max_v, max(his))

    y_top = float(max(40, int(math.ceil((max_v + 3.0) / 5.0) * 5)))
    w_svg, h_svg = 880, 575
    x_left, x_right = 82.0, 846.0
    y_high, y_low = 76.0, 332.0
    y2_high, y2_low = 392.0, 524.0

    def _x(b: float) -> float:
        return x_left + 24.0 + ((b - 5.0) / 25.0) * (x_right - x_left - 48.0)

    def _y(v: float) -> float:
        return y_low - (v / y_top) * (y_low - y_high)

    n_seeds = int(s2.get("n_completed_seeds", 20))
    dgp_tag = "DGP V5.1" if STAGE2_JSON == _STAGE2_V51 else "DGP V5.0"
    omni_10 = b10_strats.get("omniscient_outcome_bound", {}).get("mean")
    exante_10 = b10_strats.get("exante_conditional_oracle_bound", {}).get("mean")
    bounds_note = ""
    if exante_10 is not None and omni_10 is not None:
        bounds_note = f" | 10 %-Grenzen: Ex-ante {exante_10:.1f}, Ex-post {omni_10:.1f}".replace(".", ",")
    elif omni_10 is not None:
        bounds_note = f" | Ex-post-Voraussicht bei 10 %: {omni_10:.1f}".replace(".", ",")

    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_svg}" height="{h_svg}" viewBox="0 0 {w_svg} {h_svg}" role="img" aria-label="Budget-Kurve und gepaarte Differenz der Förderplatz-Allokation nach Semester 2">',
        f'  <rect x="1" y="1" width="{w_svg - 2}" height="{h_svg - 2}" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2"/>',
        '  <text x="28" y="30" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="16" font-weight="700" fill="#0f172a">Förderplatz-Vergabe nach Semester 2: Verhinderte Nicht-Abschlüsse pro 1.000 Aktive (mit Seed-Bändern p2,5–p97,5)</text>',
        f'  <text x="28" y="50" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11.8" fill="#475569">Synthetischer Simulator {dgp_tag} (Welt A vs. Verzweigungswelt B_t2, Endpunkt y_noncompletion_h16, R = {n_seeds} Populations-Seeds{bounds_note})</text>',
    ]

    # Gewinnfenster für knappe Kontingente (5-12,5 %) + Kipppunktlinie bei 15 %
    x_shade_0 = _x(5.0) - 14.0
    x_shade_1 = _x(12.5)
    svg.append(
        f'  <rect x="{x_shade_0:.1f}" y="{y_high:.1f}" width="{(x_shade_1 - x_shade_0):.1f}" height="{(y_low - y_high):.1f}" fill="#eef2ff" opacity="0.65"/>'
    )
    x_cross = _x(15.0)
    svg.append(
        f'  <line x1="{x_cross:.1f}" y1="{y_high:.1f}" x2="{x_cross:.1f}" y2="{y_low:.1f}" stroke="#b45309" stroke-width="1.2" stroke-dasharray="5,4"/>'
    )
    svg.append(
        f'  <text x="{x_cross + 7:.1f}" y="{y_high + 15:.1f}" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="10.8" font-weight="600" fill="#92400e">Ab 15 %: 2-Var.-Regel &amp; ML-Risiko holen Beobachtungs-Uplift ein</text>'
    )

    # Panel A: Gitter & Y-Achse
    y_step = 5 if y_top <= 45 else 10
    for y_val in range(0, int(y_top) + 1, y_step):
        yp = _y(float(y_val))
        stroke = "#94a3b8" if y_val == 0 else "#e2e8f0"
        sw = "1.3" if y_val == 0 else "1.0"
        svg.append(f'  <line x1="{x_left:.1f}" y1="{yp:.1f}" x2="{x_right:.1f}" y2="{yp:.1f}" stroke="{stroke}" stroke-width="{sw}"/>')
        svg.append(
            f'  <text x="{x_left - 10:.1f}" y="{yp + 4:.1f}" text-anchor="end" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11" fill="#334155">{y_val}</text>'
        )

    svg.append(
        f'  <text x="22" y="{(y_high + y_low) / 2.0:.1f}" text-anchor="middle" transform="rotate(-90 22 {(y_high + y_low) / 2.0:.1f})" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#1e293b">Verhindert / 1.000 Aktive</text>'
    )

    # Panel A: Unsicherheitsbänder (p2,5..p97,5) zuerst zeichnen
    for key, _label, color, _dash, _width, show_band in series_specs:
        if not show_band:
            continue
        upper_pts = [f"{_x(float(b)):.1f},{_y(v):.1f}" for b, v in zip(budgets, band_hi_by_key[key])]
        lower_pts = [f"{_x(float(b)):.1f},{_y(v):.1f}" for b, v in reversed(list(zip(budgets, band_lo_by_key[key])))]
        poly_pts = " ".join(upper_pts + lower_pts)
        svg.append(f'  <polygon points="{poly_pts}" fill="{color}" fill-opacity="0.11"/>')

    # Panel A: Mittelwertkurven & Punkte
    for key, _label, color, dash, width, _show_band in series_specs:
        pts = vals_by_key[key]
        coord_str = " ".join(f"{_x(float(b)):.1f},{_y(v):.1f}" for b, v in zip(budgets, pts))
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        svg.append(
            f'  <polyline fill="none" stroke="{color}" stroke-width="{width:.1f}" stroke-linecap="round" stroke-linejoin="round"{dash_attr} points="{coord_str}"/>'
        )
        for b, v in zip(budgets, pts):
            xp, yp = _x(float(b)), _y(v)
            svg.append(f'  <circle cx="{xp:.1f}" cy="{yp:.1f}" r="3.4" fill="{color}" stroke="#ffffff" stroke-width="1.1"/>')

    # Panel A: Legende oben links
    leg_x, leg_y = x_left + 8.0, y_high + 22.0
    leg_h = 14.0 + 18.5 * len(series_specs)
    svg.append(
        f'  <rect x="{leg_x:.1f}" y="{leg_y:.1f}" width="398" height="{leg_h:.1f}" rx="6" fill="#ffffff" fill-opacity="0.94" stroke="#cbd5e1" stroke-width="1.0"/>'
    )
    for idx, (_key, label, color, dash, width, show_band) in enumerate(series_specs):
        ry = leg_y + 15.5 + idx * 18.5
        if show_band:
            svg.append(
                f'  <rect x="{leg_x + 9:.1f}" y="{ry - 8.5:.1f}" width="26" height="9" fill="{color}" fill-opacity="0.16"/>'
            )
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        svg.append(
            f'  <line x1="{leg_x + 9:.1f}" y1="{ry - 4:.1f}" x2="{leg_x + 35:.1f}" y2="{ry - 4:.1f}" stroke="{color}" stroke-width="{width:.1f}"{dash_attr}/>'
        )
        svg.append(f'  <circle cx="{leg_x + 22:.1f}" cy="{ry - 4:.1f}" r="2.9" fill="{color}"/>')
        esc_label = label.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        svg.append(
            f'  <text x="{leg_x + 42:.1f}" y="{ry:.1f}" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="10.6" fill="#0f172a">{esc_label}</text>'
        )

    # Panel B: Gepaarte Differenz zur 2-Variablen-Verwaltungsregel (pro 1.000 Aktive, mit p2,5-p97,5-Band)
    delta_specs = [
        ("dr_aipw_minus_admin_2var", "DR-AIPW minus 2-Var.-Regel (Mittel & p2,5–p97,5)", "#4f46e5", ""),
    ]
    if has_pilot and "pilot_regime_minus_admin_2var" in mb["budget_10pct"].get("paired_deltas_per_1000", {}):
        delta_specs.insert(0, ("pilot_regime_minus_admin_2var", "50/50-Pilot-Regime minus 2-Var.-Regel (Mittel & p2,5–p97,5)", "#059669", "6,4"))

    d_min, d_max = -6.0, 6.0
    d_means: Dict[str, List[float]] = {}
    d_los: Dict[str, List[float]] = {}
    d_his: Dict[str, List[float]] = {}
    for dkey, *_ in delta_specs:
        ms = [float(mb[f"budget_{b}pct"]["paired_deltas_per_1000"][dkey]["mean"]) for b in budgets]
        ls = [float(mb[f"budget_{b}pct"]["paired_deltas_per_1000"][dkey].get("p2_5") or m) for b, m in zip(budgets, ms)]
        hs = [float(mb[f"budget_{b}pct"]["paired_deltas_per_1000"][dkey].get("p97_5") or m) for b, m in zip(budgets, ms)]
        d_means[dkey], d_los[dkey], d_his[dkey] = ms, ls, hs
        d_min = min(d_min, min(ls) - 1.5)
        d_max = max(d_max, max(hs) + 1.5)
    d_lo_lim = float(math.floor(d_min / 5.0) * 5.0)
    d_hi_lim = float(math.ceil(d_max / 5.0) * 5.0)
    if d_hi_lim <= d_lo_lim:
        d_lo_lim, d_hi_lim = -10.0, 10.0

    def _y2(dv: float) -> float:
        return y2_low - ((dv - d_lo_lim) / (d_hi_lim - d_lo_lim)) * (y2_low - y2_high)

    svg.append(
        f'  <text x="{x_left:.1f}" y="{y2_high - 14:.1f}" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11.8" font-weight="700" fill="#0f172a">Gepaarte Differenz gegenüber der 2-Variablen-Verwaltungsregel (Δ verhinderte Nicht-Abschlüsse / 1.000, R = {n_seeds} Seeds)</text>'
    )
    d_step = 5 if (d_hi_lim - d_lo_lim) <= 25 else 10
    for dv in range(int(d_lo_lim), int(d_hi_lim) + 1, d_step):
        yp2 = _y2(float(dv))
        is_zero = dv == 0
        stroke2 = "#475569" if is_zero else "#e2e8f0"
        sw2 = "1.4" if is_zero else "1.0"
        dash2 = ' stroke-dasharray="4,3"' if is_zero else ""
        svg.append(f'  <line x1="{x_left:.1f}" y1="{yp2:.1f}" x2="{x_right:.1f}" y2="{yp2:.1f}" stroke="{stroke2}" stroke-width="{sw2}"{dash2}/>')
        lbl_dv = f"{dv:+d}" if dv != 0 else "0"
        svg.append(
            f'  <text x="{x_left - 10:.1f}" y="{yp2 + 4:.1f}" text-anchor="end" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="10.8" fill="#334155">{lbl_dv}</text>'
        )

    svg.append(
        f'  <text x="22" y="{(y2_high + y2_low) / 2.0:.1f}" text-anchor="middle" transform="rotate(-90 22 {(y2_high + y2_low) / 2.0:.1f})" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11" font-weight="600" fill="#1e293b">Δ vs. 2-Var.-Regel</text>'
    )

    for dkey, _dlab, dcol, ddash in delta_specs:
        up2 = [f"{_x(float(b)):.1f},{_y2(v):.1f}" for b, v in zip(budgets, d_his[dkey])]
        lo2 = [f"{_x(float(b)):.1f},{_y2(v):.1f}" for b, v in reversed(list(zip(budgets, d_los[dkey])))]
        svg.append(f'  <polygon points="{" ".join(up2 + lo2)}" fill="{dcol}" fill-opacity="0.14"/>')
        pts2 = " ".join(f"{_x(float(b)):.1f},{_y2(v):.1f}" for b, v in zip(budgets, d_means[dkey]))
        dash2_attr = f' stroke-dasharray="{ddash}"' if ddash else ""
        svg.append(
            f'  <polyline fill="none" stroke="{dcol}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"{dash2_attr} points="{pts2}"/>'
        )
        for b, v in zip(budgets, d_means[dkey]):
            svg.append(f'  <circle cx="{_x(float(b)):.1f}" cy="{_y2(v):.1f}" r="3.2" fill="{dcol}" stroke="#ffffff" stroke-width="1.0"/>')

    # Kleine Legende rechts oben in Panel B + gemeinsame X-Achse
    for idx, (_dkey, dlab, dcol, ddash) in enumerate(delta_specs):
        lx2 = x_right - 350.0
        ly2 = y2_high + 13.0 + idx * 16.0
        dash2_attr = f' stroke-dasharray="{ddash}"' if ddash else ""
        svg.append(f'  <line x1="{lx2:.1f}" y1="{ly2 - 4:.1f}" x2="{lx2 + 22:.1f}" y2="{ly2 - 4:.1f}" stroke="{dcol}" stroke-width="2.3"{dash2_attr}/>')
        esc_dlab = dlab.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        svg.append(
            f'  <text x="{lx2 + 28:.1f}" y="{ly2:.1f}" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="10.4" fill="#0f172a">{esc_dlab}</text>'
        )

    for b in budgets:
        xp = _x(float(b))
        svg.append(f'  <line x1="{xp:.1f}" y1="{y_low:.1f}" x2="{xp:.1f}" y2="{y_low + 4:.1f}" stroke="#64748b" stroke-width="1.1"/>')
        svg.append(
            f'  <text x="{xp:.1f}" y="{y_low + 17:.1f}" text-anchor="middle" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11" fill="#475569">{b} %</text>'
        )
        svg.append(f'  <line x1="{xp:.1f}" y1="{y2_low:.1f}" x2="{xp:.1f}" y2="{y2_low + 5:.1f}" stroke="#64748b" stroke-width="1.2"/>')
        svg.append(
            f'  <text x="{xp:.1f}" y="{y2_low + 20:.1f}" text-anchor="middle" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11.8" font-weight="600" fill="#1e293b">{b} %</text>'
        )
    svg.append(
        f'  <text x="{(x_left + x_right) / 2.0:.1f}" y="{h_svg - 12}" text-anchor="middle" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="12.2" font-weight="600" fill="#1e293b">Verfügbares Förderplatz-Kontingent (Zugangsangebote je Aktive nach Semester 2)</text>'
    )
    svg.append("</svg>\n")

    svg_content = "\n".join(svg)
    ET.fromstring(svg_content)  # Validiert wohlgeformtes XML
    out_svg = PROJECT_ROOT / "docs" / "assets" / "policy_budget_crossover_v5.svg"
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(svg_content, encoding="utf-8")
    return out_svg


def render_master_synopse_v5() -> Path:
    gt_json = V5_M / "causal_ground_truth_benchmark.json"
    v5_manifest = V5_OUT / "run_manifest.json"

    # --- 1.1 Parallelwelten A-H + I + B_t2 ---
    world_specs = [
        ("A", "Voll-Support (freiwillige Krisen-Selbstselektion)", "dropout_A", True),
        ("B", "Null-Support (kontrafaktische Gegenwelt)", "dropout_B", False),
        ("I", "RCT-Volumen-Kontrollwelt (gleiche Angebotsraten wie Welt A, ohne Selbstselektion)", "dropout_I_rct_volume_control", False),
        ("B_t2", "Reaktive Verzweigungswelt (identisch zu Welt A bis Sem. 2, ab Sem. 3 kein Support)", "dropout_B_t2_branched", False),
        ("C", "Knockout: Kein fachlicher Support", "dropout_C", False),
        ("D", "Knockout: Kein überfachlicher Support", "dropout_D", False),
        ("E", "Knockout: Kein psychosozialer Support", "dropout_E", False),
        ("F", "Isoliert: Nur fachlicher Support", "dropout_F", False),
        ("G", "Isoliert: Nur überfachlicher Support", "dropout_G", False),
        ("H", "Isoliert: Nur psychosozialer Support", "dropout_H", False),
    ]
    gt_full_d = _load_json_dict(gt_json)
    gt_sim_d = gt_full_d.get("simulator_ground_truth", {})
    nc_rate_key = "noncompletion_rates_h16" if "noncompletion_rates_h16" in gt_sim_d else "dropout_rates"
    obs_rate_key = (
        "observed_dropout_rates"
        if "observed_dropout_rates" in gt_sim_d.get("observed_dropout_sensitivity", {})
        else "dropout_rates"
    )
    rows_worlds: List[List[str]] = []
    for u_code, label, g_key, is_bold in world_specs:
        dr = _pv(gt_json, f"simulator_ground_truth.{nc_rate_key}.{u_code}", decimals=2, scale=100.0, suffix=" %", bold=is_bold)
        dur = _pv(gt_json, f"simulator_ground_truth.mean_durations.{u_code}", decimals=2, suffix=" Sem.")
        arr_vs_b = (
            "Referenz"
            if u_code == "B"
            else _pc(
                "(b - u) * 100",
                {
                    "b": (gt_json, f"simulator_ground_truth.{nc_rate_key}.B"),
                    "u": (gt_json, f"simulator_ground_truth.{nc_rate_key}.{u_code}"),
                },
                decimals=2,
                signed=True,
                suffix=" pp",
                bold=(u_code in ("A", "I")),
            )
        )
        rr_vs_b = (
            "1,0000<!-- @prov-const: referenzwelt -->"
            if u_code == "B"
            else _pc(
                "u / b",
                {
                    "u": (gt_json, f"simulator_ground_truth.{nc_rate_key}.{u_code}"),
                    "b": (gt_json, f"simulator_ground_truth.{nc_rate_key}.B"),
                },
                decimals=4,
                bold=(u_code in ("A", "I")),
            )
        )
        rows_worlds.append([f"`Welt {u_code}`", label, dr, dur, arr_vs_b, rr_vs_b])

    tbl_worlds = render_markdown_table(
        [
            "Welt",
            "Institutionelles Regime im Simulator",
            "Nicht-Abschluss (`y_noncompletion_h16`)",
            "Ø Studiendauer",
            "ARR vs. `Welt B`",
            "RR (`Welt / B`)",
        ],
        rows_worlds,
        alignments=["left", "left", "right", "right", "right", "right"],
    )

    tbl_three_state = ""
    dual_ep_bullet = ""
    if "three_state_breakdown" in gt_sim_d:
        ts_rows: List[List[str]] = []
        for u_code, u_short in [
            ("A", "`Welt A` (Voll-Support, Selbstselektion)"),
            ("B", "`Welt B` (Null-Support)"),
            ("I", "`Welt I` (RCT-Angebotsraten)"),
            ("B_t2", "`Welt B_t2` (Verzweigung ab Sem. 3 ohne Support)"),
        ]:
            if u_code not in gt_sim_d["three_state_breakdown"]:
                continue
            tb_k = f"simulator_ground_truth.three_state_breakdown.{u_code}"
            ts_rows.append([
                u_short,
                f"{_pv(gt_json, f'{tb_k}.abschluss.n', decimals=0, thousand_sep=False)} ({_pv(gt_json, f'{tb_k}.abschluss.pct', decimals=2, suffix=' %')})",
                f"{_pv(gt_json, f'{tb_k}.beobachteter_abbruch.n', decimals=0, thousand_sep=False)} ({_pv(gt_json, f'{tb_k}.beobachteter_abbruch.pct', decimals=2, suffix=' %')})",
                f"{_pv(gt_json, f'{tb_k}.aktiv_am_horizont.n', decimals=0, thousand_sep=False)} ({_pv(gt_json, f'{tb_k}.aktiv_am_horizont.pct', decimals=2, suffix=' %')})",
                _pv(gt_json, f"{tb_k}.sum_check", decimals=0, thousand_sep=False),
            ])
        tbl_three_state = render_markdown_table(
            [
                "Parallelwelt (`S01_baseline`)",
                "Studienabschluss (`abschluss`)",
                "Beobachteter Abbruch (`beobachteter_abbruch`)",
                "Am Horizont aktiv (`aktiv_am_horizont`, Sem. 16)",
                "Summencheck ($N$)",
            ],
            ts_rows,
            alignments=["left", "right", "right", "right", "right"],
        )
    if "observed_dropout_sensitivity" in gt_sim_d:
        dual_ep_bullet = (
            "- **Drei-Zustands-Endpunktvertrag & Sensitivität (`y_noncompletion_h16` vs. `y_observed_dropout`, `AP 11.1`):** "
            "Der primäre Kohorten-Endpunkt `y_noncompletion_h16` fasst dokumentierten Abbruch/Exmatrikulation (`beobachteter_abbruch`) und am Horizont Semester 16 noch Aktive ohne Abschluss (`aktiv_am_horizont`, `zeitueberschreitung`) als Nicht-Abschluss zusammen. Beschränkt man die Auswertung ausschließlich auf den **beobachteten Studienabbruch (`y_observed_dropout`)**, sinkt die Ereignisrate in `Welt B` auf "
            f"{_pv(gt_json, f'simulator_ground_truth.observed_dropout_sensitivity.{obs_rate_key}.B', decimals=2, scale=100.0, suffix=' %')} und in `Welt A` auf "
            f"{_pv(gt_json, f'simulator_ground_truth.observed_dropout_sensitivity.{obs_rate_key}.A', decimals=2, scale=100.0, suffix=' %')} "
            f"($\\text{{ARR}} = $ {_pv(gt_json, 'simulator_ground_truth.observed_dropout_sensitivity.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}, "
            f"$\\text{{RR}} = $ {_pv(gt_json, 'simulator_ground_truth.observed_dropout_sensitivity.knockout_rr.total_A_vs_B', decimals=4)}); auch das Verweildauer-Paradoxon der in beiden Welten Abbrechenden bleibt mit "
            f"{_pv(gt_json, 'simulator_ground_truth.observed_dropout_sensitivity.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=4, signed=True, suffix=' Sem.')} richtungs- und größenordnungsstabil."
        )

    # --- 1.2 Principal Stratification ---
    strata_specs = [
        ("always_graduates", "Immer abgeschlossen ($Y_i(A)=0, Y_i(B)=0$)", "Schließen sowohl mit als auch ohne Förderangebot ab"),
        ("rescued_compliers", "Nur ohne Förderung abgebrochen ($Y_i(A)=0, Y_i(B)=1$)", "Brechen in `Welt B` spät ab, erreichen in `Welt A` den Abschluss"),
        ("always_dropouts", "In beiden Welten abgebrochen ($Y_i(A)=1, Y_i(B)=1$)", "Brechen in beiden Welten ab (längere Verweildauer in `Welt A`)"),
        ("harmed_defiers", "Nur mit Förderung abgebrochen ($Y_i(A)=1, Y_i(B)=0$)", "Schließen in `Welt B` ab, scheitern in `Welt A` durch Zeitkosten/Overload"),
    ]
    rows_strata: List[List[str]] = []
    for skey, slabel, sdesc in strata_specs:
        base_k = f"simulator_ground_truth.principal_stratification_A_vs_B.strata.{skey}"
        n_cell = _pv(gt_json, f"{base_k}.n", decimals=0, thousand_sep=False)
        sh_cell = _pv(gt_json, f"{base_k}.share_pct", decimals=2, suffix=" %")
        da_cell = _pv(gt_json, f"{base_k}.mean_duration_A", decimals=2, suffix=" Sem.")
        db_cell = _pv(gt_json, f"{base_k}.mean_duration_B", decimals=2, suffix=" Sem.")
        dd_cell = _pc(
            "da - db",
            {"da": (gt_json, f"{base_k}.mean_duration_A"), "db": (gt_json, f"{base_k}.mean_duration_B")},
            decimals=2,
            signed=True,
            suffix=" Sem.",
            bold=(skey == "always_dropouts"),
        )
        rows_strata.append([slabel, n_cell, sh_cell, da_cell, db_cell, dd_cell, sdesc])

    tbl_strata = render_markdown_table(
        ["Prinzipielles Stratum (`y_noncompletion_h16`)", "Fallzahl $n$", "Anteil", "Ø Dauer `Welt A`", "Ø Dauer `Welt B`", "$\\Delta$ (`A − B`)", "Mechanistische Bedeutung im DGP V5.1"],
        rows_strata,
        alignments=["left", "right", "right", "right", "right", "right", "left"],
    )

    # --- 1.3 Policy-Targeting (t0=2 Branched Landmark, Budget 10% & 20%) ---
    gt_pol_d = gt_full_d["policy_targeting_showcase"]["t2_branched_landmark"]
    b10_keys = gt_pol_d["policies_by_budget"]["budget_10pct"]
    pol_specs = [
        ("random_lottery", "Zufallslotterie (exakter hypergeometrischer Erwartungswert $k / N_{\\text{test}}$)"),
        ("admin_rule_2var", "Administrative 2-Variablen-Regel (`gpa_s1s2` + `0,5 * fails_s1s2`)"),
        ("ml_risk_score", "Reines ML-Risikomodell $\\hat{P}(Y(B_{>2})=1 \\mid X_{\\le 2})$ (`standard`)"),
        ("t_learner_cate", "Beobachtungsbasierter Priorisierungsscore (T-Learner, `t_learner_cate`, auf 1-Sem.-Teilnahme `treat_s3`)"),
        ("dr_aipw_cate", "Beobachtungsbasierter Priorisierungsscore (5-Fold DR-AIPW, `dr_aipw_cate`, auf 1-Sem.-Teilnahme `treat_s3`)"),
    ]
    if "pilot_regime_cate" in b10_keys:
        pol_specs.append((
            "pilot_regime_cate",
            "Regime-Pilot-Priorisierungsscore (50/50-Pilot, `pilot_regime_cate`, `standard` $X_{\\le 2}$)",
        ))
    pol_specs.append(("oracle_risk_score", "Latentes Orakel-Risikomodell (inkl. `hidden_*`)"))
    ora_paired_key = "oracle_features_paired_learner" if "oracle_features_paired_learner" in b10_keys else "oracle_feature_cate"
    pol_specs.append((
        ora_paired_key,
        "Gepaarter Orakel-Feature-Lerner (GBDT inkl. `hidden_*` auf $Y(B_{>2}), Y(A_{>2})$)",
    ))
    if "exante_conditional_oracle_bound" in b10_keys:
        pol_specs.append((
            "exante_conditional_oracle_bound",
            "Ex-ante-MC-Referenz an $t_0 = 2$ ($E[Y(B_{>2}) - Y(A_{>2}) \\mid \\text{voller Zustand } t_0=2]$, vor Zukunftsrauschen)",
        ))
    pol_specs.append((
        "omniscient_outcome_bound",
        "Ex-post-Voraussicht realisierter Einzelverläufe ($Y_i(B_{>2}) - Y_i(A_{>2})$ bekannt)",
    ))
    share_field = (
        "share_of_full_access_effect_pct"
        if "share_of_full_access_effect_pct" in b10_keys["dr_aipw_cate"]
        else "share_of_full_support_effect_pct"
    )
    rows_pol: List[List[str]] = []
    for pkey, plabel in pol_specs:
        b10 = f"policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.{pkey}"
        b20 = f"policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_20pct.{pkey}"
        is_dr = pkey in ("dr_aipw_cate", "pilot_regime_cate", "exante_conditional_oracle_bound", "omniscient_outcome_bound")
        arr10 = _pv(gt_json, f"{b10}.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=is_dr)
        sh10 = _pv(gt_json, f"{b10}.{share_field}", decimals=1, suffix=" %")
        nnt10 = _pv(gt_json, f"{b10}.effective_nnt", decimals=1, bold=(pkey in ("dr_aipw_cate", "pilot_regime_cate")))
        lift10 = _pv(gt_json, f"{b10}.lift_vs_random", decimals=2, suffix=" ×", bold=(pkey in ("dr_aipw_cate", "pilot_regime_cate")))
        ci_vs_ml10 = (
            "—"
            if pkey in ("random_lottery", "ml_risk_score")
            else _ci_pair(
                gt_json,
                f"{b10}.delta_arr_vs_ml_risk_ci95_pp.0",
                f"{b10}.delta_arr_vs_ml_risk_ci95_pp.1",
                decimals=2,
                signed=True,
                suffix=" pp",
            )
        )
        arr20 = _pv(gt_json, f"{b20}.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=is_dr)
        lift20 = _pv(gt_json, f"{b20}.lift_vs_random", decimals=2, suffix=" ×")
        rows_pol.append([plabel, arr10, sh10, nnt10, lift10, ci_vs_ml10, arr20, lift20])

    n_pol_te = _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.n_test_students", decimals=0, thousand_sep=False)
    tbl_pol_design = render_markdown_table(
        [
            "Population",
            "Entscheidungszeitpunkt",
            "Trainings-Treatment",
            "Evaluierte Intervention",
            "Endpunkt & KI-Unsicherheit",
        ],
        [
            [
                f"Aktive Überlebende ($T_i > 2$, $N_{{\\text{{test}}}} = $ {n_pol_te})",
                "Ende Sem. 2 ($t_0 = 2$, Historie $X_{\\le 2}$)",
                "`t_learner` / `dr_aipw`: 1-Sem.-Teilnahme `treat_s3` in `Welt A`; `pilot_regime_cate`: `50/50`-Zufallspilot `A_{>2}` vs. `B_t2`",
                "Mehrsemestriger Angebotszugang Sem. 3–16 (`Welt A` vs. `Welt B_t2`)",
                "`y_noncompletion_h16` (ARR in `pp`); 95%-KI = **bedingter Test-Bootstrap** bei fixierten Modellen (`R = 20` Multi-Seed darunter)",
            ]
        ],
        alignments=["left", "left", "left", "left", "left"],
    )
    tbl_pol = render_markdown_table(
        [
            f"Zuweisungs-Policy an $t_0 = 2$ (Endpunkt `y_noncompletion_h16`, $N_{{\\text{{test}}}} = $ {n_pol_te})",
            "ARR (`10 %` Budget)",
            "Anteil 100%-Vollzugang",
            "NNT (`10 %`)",
            "Lift vs. Los (`10 %`)",
            "Bedingtes 95%-KI $\\Delta$ARR vs. `ml_risk` (`10 %`)",
            "ARR (`20 %` Budget)",
            "Lift vs. Los (`20 %`)",
        ],
        rows_pol,
        alignments=["left", "right", "right", "right", "right", "right", "right", "right"],
    )

    # AP 11.4 & AP 11.5: Ressourcenbilanz, Stunden-Greedy, Ex-ante/Ex-post-Varianzzerlegung & Dual-Endpunkt-Policy
    sec_13_res_and_exante = ""
    if "realized_support_hours" in b10_keys.get("dr_aipw_cate", {}):
        res_rows: List[List[str]] = []
        for pkey, plabel in pol_specs:
            if pkey == "oracle_risk_score":
                continue
            b10r = f"policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.{pkey}"
            is_hi = pkey in ("dr_aipw_cate", "pilot_regime_cate", "exante_conditional_oracle_bound")
            res_rows.append([
                plabel,
                _pv(gt_json, f"{b10r}.n_offered_access", decimals=0, thousand_sep=False),
                _pv(gt_json, f"{b10r}.realized_participations", decimals=0, thousand_sep=False),
                _pv(gt_json, f"{b10r}.active_users_among_offered_pct", decimals=1, suffix=" %"),
                _pv(gt_json, f"{b10r}.realized_support_hours", decimals=0, thousand_sep=False, suffix=" h"),
                _pv(gt_json, f"{b10r}.prevented_per_100_offers", decimals=2, bold=is_hi),
                _pv(gt_json, f"{b10r}.prevented_per_1000_hours", decimals=2, bold=is_hi),
            ])
        tbl_res = render_markdown_table(
            [
                "Strategie bei `10 %` Angebots-Kontingent (`S01_baseline`, Endpunkt `y_noncompletion_h16`)",
                "Angebote ($k$)",
                "Realisierte Teilnahmen (`Sem. 3–16`)",
                "Nutzende unter Angebotenen",
                "Verbrauchte Förderstunden",
                "Verhindert / `100` Angebote",
                "Verhindert / `1.000 h`",
            ],
            res_rows,
            alignments=["left", "right", "right", "right", "right", "right", "right"],
        )
        greedy_line = ""
        if "hour_budget_allocation_experiments" in gt_pol_d:
            hb_base = "policy_targeting_showcase.t2_branched_landmark.hour_budget_allocation_experiments"
            hb_d = gt_pol_d["hour_budget_allocation_experiments"]
            hb_rows: List[List[str]] = []
            prosp_p = f"{hb_base}.prospective_training_based"
            hb_rows.append([
                "**Prospektiv** (Trainingsbudget `k_10% × Ø h_train`): DR-Score gedeckelt",
                _pv(gt_json, f"{prosp_p}.rank_by_dr_score.target_hour_budget_h", decimals=0, thousand_sep=False, suffix=" h"),
                _pv(gt_json, f"{prosp_p}.rank_by_dr_score.n_offered_access", decimals=0, thousand_sep=False),
                _pv(gt_json, f"{prosp_p}.rank_by_dr_score.expected_support_hours_exante", decimals=0, thousand_sep=False, suffix=" h"),
                _pv(gt_json, f"{prosp_p}.rank_by_dr_score.realized_support_hours", decimals=0, thousand_sep=False, suffix=" h"),
                _pv(gt_json, f"{prosp_p}.rank_by_dr_score.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                _pv(gt_json, f"{prosp_p}.rank_by_dr_score.prevented_per_1000_hours", decimals=2, bold=True),
            ])
            hb_rows.append([
                "**Prospektiv** (Trainingsbudget `k_10% × Ø h_train`): Nutzen pro Stunde",
                _pv(gt_json, f"{prosp_p}.rank_by_benefit_per_hour.target_hour_budget_h", decimals=0, thousand_sep=False, suffix=" h"),
                _pv(gt_json, f"{prosp_p}.rank_by_benefit_per_hour.n_offered_access", decimals=0, thousand_sep=False),
                _pv(gt_json, f"{prosp_p}.rank_by_benefit_per_hour.expected_support_hours_exante", decimals=0, thousand_sep=False, suffix=" h"),
                _pv(gt_json, f"{prosp_p}.rank_by_benefit_per_hour.realized_support_hours", decimals=0, thousand_sep=False, suffix=" h"),
                _pv(gt_json, f"{prosp_p}.rank_by_benefit_per_hour.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(gt_json, f"{prosp_p}.rank_by_benefit_per_hour.prevented_per_1000_hours", decimals=2),
            ])
            if hb_d.get("retrospective_matched_to_realized_dr_hours"):
                ret_p = f"{hb_base}.retrospective_matched_to_realized_dr_hours"
                hb_rows.append([
                    "Retrospektiver Abgleich (Kopfzahl `10 %` DR-AIPW, beobachteter Verbrauch)",
                    _pv(gt_json, f"{ret_p}.headcount_10pct_dr_aipw.target_hour_budget_h", decimals=0, thousand_sep=False, suffix=" h"),
                    _pv(gt_json, f"{ret_p}.headcount_10pct_dr_aipw.n_offered_access", decimals=0, thousand_sep=False),
                    _pv(gt_json, f"{ret_p}.headcount_10pct_dr_aipw.expected_support_hours_exante", decimals=0, thousand_sep=False, suffix=" h"),
                    _pv(gt_json, f"{ret_p}.headcount_10pct_dr_aipw.realized_support_hours", decimals=0, thousand_sep=False, suffix=" h"),
                    _pv(gt_json, f"{ret_p}.headcount_10pct_dr_aipw.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
                    _pv(gt_json, f"{ret_p}.headcount_10pct_dr_aipw.prevented_per_1000_hours", decimals=2, bold=True),
                ])
                hb_rows.append([
                    "Retrospektiver Abgleich (gleiches Stundenlimit): DR-Score gedeckelt",
                    _pv(gt_json, f"{ret_p}.rank_by_dr_score.target_hour_budget_h", decimals=0, thousand_sep=False, suffix=" h"),
                    _pv(gt_json, f"{ret_p}.rank_by_dr_score.n_offered_access", decimals=0, thousand_sep=False),
                    _pv(gt_json, f"{ret_p}.rank_by_dr_score.expected_support_hours_exante", decimals=0, thousand_sep=False, suffix=" h"),
                    _pv(gt_json, f"{ret_p}.rank_by_dr_score.realized_support_hours", decimals=0, thousand_sep=False, suffix=" h"),
                    _pv(gt_json, f"{ret_p}.rank_by_dr_score.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                    _pv(gt_json, f"{ret_p}.rank_by_dr_score.prevented_per_1000_hours", decimals=2),
                ])
                hb_rows.append([
                    "Retrospektiver Abgleich (gleiches Stundenlimit): Nutzen pro Stunde",
                    _pv(gt_json, f"{ret_p}.rank_by_benefit_per_hour.target_hour_budget_h", decimals=0, thousand_sep=False, suffix=" h"),
                    _pv(gt_json, f"{ret_p}.rank_by_benefit_per_hour.n_offered_access", decimals=0, thousand_sep=False),
                    _pv(gt_json, f"{ret_p}.rank_by_benefit_per_hour.expected_support_hours_exante", decimals=0, thousand_sep=False, suffix=" h"),
                    _pv(gt_json, f"{ret_p}.rank_by_benefit_per_hour.realized_support_hours", decimals=0, thousand_sep=False, suffix=" h"),
                    _pv(gt_json, f"{ret_p}.rank_by_benefit_per_hour.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
                    _pv(gt_json, f"{ret_p}.rank_by_benefit_per_hour.prevented_per_1000_hours", decimals=2),
                ])
            tbl_hb = render_markdown_table(
                ["Stundenbudget-Experiment (`AP 16.1`, strikte Schranke `expected_h <= Soll`)", "Soll-Stunden", "Angebote", "Erwartete h", "Realisierte h", "Kohorten-ARR", "Verhindert / `1.000 h`"],
                hb_rows,
                alignments=["left", "right", "right", "right", "right", "right", "right"],
            )
            greedy_line = (
                "\n\n**Getrennte Stundenbudget-Experimente: Prospektives Trainingsbudget vs. retrospektiver Abgleich (`AP 16.1`):**\n\n"
                + tbl_hb
                + "\n\n- **Einordnung des Simulator-Befunds (`DR-Score` vs. `Nutzen pro Stunde`):** In beiden getrennten Budgetmodi (`prospective_training_based` ohne jeden Testdaten-Zugriff und `retrospective_matched_to_realized_dr_hours` als nachträglicher Ressourcenabgleich) hält die strikte Funktion `allocate_under_hour_budget` die erwartete Stundenschranke immer ein (realisierter Mehrverbrauch durch Prognosestreuung "
                + f"{_pv(gt_json, f'{prosp_p}.rank_by_benefit_per_hour.realized_vs_budget_pct', decimals=2, signed=True, suffix=' %')} prospektiv bzw. "
                + (
                    f"{_pv(gt_json, f'{hb_base}.retrospective_matched_to_realized_dr_hours.rank_by_benefit_per_hour.realized_vs_budget_pct', decimals=2, signed=True, suffix=' %')} retrospektiv). "
                    if hb_d.get("retrospective_matched_to_realized_dr_hours")
                    else "). "
                )
                + "Dass die Division durch erwartete 14-Semester-Stunden (`Nutzen pro Stunde`) im Simulator **schlechter** abschneidet als die direkte Sortierung nach dem DR-Score (prospektiv: "
                + f"{_pv(gt_json, f'{prosp_p}.rank_by_benefit_per_hour.prevented_per_1000_hours', decimals=2)} vs. "
                + f"{_pv(gt_json, f'{prosp_p}.rank_by_dr_score.prevented_per_1000_hours', decimals=2)} pro `1.000 h`), ist eine Eigenschaft **dieses Simulators und der 1-Semester-Proxy-Kopplung**: Der mehrsemestrige Stundenbedarf steigt im Simulator mit der Krisentiefe, während der auf 1-Semester-Teilnahme (`treat_s3`) geschätzte Zähler weniger steil variiert als der wahre 14-Semester-Gesamteffekt und die Ratio deshalb Angebote zu moderat belasteten Studierenden mit geringerer aktiver Nutzung ("
                + f"{_pv(gt_json, f'{prosp_p}.rank_by_benefit_per_hour.active_users_among_offered_pct', decimals=1, suffix=' %')} vs. "
                + f"{_pv(gt_json, f'{prosp_p}.rank_by_dr_score.active_users_among_offered_pct', decimals=1, suffix=' %')}) verschiebt."
            )
        elif "hour_budget_greedy_comparison_at_10pct_hours" in gt_pol_d:
            gk_base = "policy_targeting_showcase.t2_branched_landmark.hour_budget_greedy_comparison_at_10pct_hours"
            greedy_line = (
                "\n- **Kopfzahl-Kontingent vs. retrospektiver Stundenabgleich (`AP 11.5`):** Beim nachträglichen Abgleich auf die beobachteten Förderstunden der 10-%-Vergabe ("
                f"{_pv(gt_json, f'{gk_base}.matched_hour_budget_h', decimals=0, thousand_sep=False, suffix=' h')}) erhalten "
                f"{_pv(gt_json, f'{gk_base}.benefit_per_hour_greedy_dr_aipw.n_offered_access', decimals=0, thousand_sep=False)} statt "
                f"{_pv(gt_json, f'{gk_base}.headcount_10pct_dr_aipw.n_offered_access', decimals=0, thousand_sep=False)} Studierende ein Angebot (realisierter Verbrauch: "
                f"{_pv(gt_json, f'{gk_base}.benefit_per_hour_greedy_dr_aipw.realized_support_hours', decimals=0, thousand_sep=False, suffix=' h')}); die Stunden-Effizienz sinkt dabei von "
                f"{_pv(gt_json, f'{gk_base}.headcount_10pct_dr_aipw.prevented_per_1000_hours', decimals=2)} auf "
                f"{_pv(gt_json, f'{gk_base}.benefit_per_hour_greedy_dr_aipw.prevented_per_1000_hours', decimals=2, bold=True)} verhinderte Nicht-Abschlüsse pro `1.000 h`."
            )
        exante_line = ""
        if "exante_vs_expost_variance_decomposition" in gt_pol_d:
            vk_base = "policy_targeting_showcase.t2_branched_landmark.exante_vs_expost_variance_decomposition"
            exante_line = (
                "\n- **Ex-ante-MC-Referenz vs. Ex-post-Voraussicht (`AP 11.4` & `AP 18.1`):** `omniscient_outcome_bound` ("
                f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.omniscient_outcome_bound.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')} bei `10 %`) kennt den realisierten Zufallsausgang nach Semester 2. Simuliert man dagegen ab dem vollständigen latenten Zustand an $t_0 = 2$ $K = $ "
                f"{_pv(gt_json, f'{vk_base}.n_future_replicates_K', decimals=0)} unabhängige Zukunftsreplikate (`post_t0_replicate_salt = 1..K`, disjunkt vom Testlauf), liegt die **endliche Ex-ante-MC-Referenz (`exante_conditional_oracle_bound`)** bei "
                f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.exante_conditional_oracle_bound.cohort_arr_pp', decimals=2, signed=True, suffix=' pp', bold=True)}: In der unverzerrten ANOVA-Zerlegung entfallen "
                f"{_pv(gt_json, f'{vk_base}.irreducible_post_t0_noise_variance_share_pct', decimals=1, suffix=' %', bold=True)} der individuellen Effektvarianz auf nach $t_0 = 2$ eintretendes Prüfungs- und Verlaufsrauschen und nur "
                f"{_pv(gt_json, f'{vk_base}.exante_explainable_variance_share_pct', decimals=1, suffix=' %')} auf zum Vergabezeitpunkt prinzipiell erklärbare Heterogenität — der Abstand zwischen Ex-ante- und Ex-post-Grenze ist damit **nicht** durch besseres Machine Learning aufholbar."
            )
            if EXANTE_CASE_JSON.exists():
                ec_d = _load_json_dict(EXANTE_CASE_JSON)
                sid_a = ec_d["case_A_high_exante_realized_miss"]["studierenden_id"]
                sid_b = ec_d["case_B_low_exante_realized_lucky_rescue"]["studierenden_id"]
                exante_line += (
                    "\n- **Konkretes Einzelpersonen-Fallbeispiel für Ex-ante vs. Ex-post (`AP 14.8`, `exante_vs_expost_case_example.json`):** "
                    f"Unter den {_pv(EXANTE_CASE_JSON, 'cohort_luck_diagnostics.n_realized_rescued_g_pos1', decimals=0, thousand_sep=False)} im Referenzlauf (`rep = 0`) realisiert geretteten Test-Studierenden ($g_i = +1$) hatten "
                    f"{_pv(EXANTE_CASE_JSON, 'cohort_luck_diagnostics.share_rescued_with_exante_cate_le_15pct_pct', decimals=1, suffix=' %')} an $t_0 = 2$ lediglich eine erwartete Rettungschance $\\le 15\\,\\%$, und "
                    f"{_pv(EXANTE_CASE_JSON, 'cohort_luck_diagnostics.share_rescued_missed_by_exante_top10_pct', decimals=1, suffix=' %')} lagen außerhalb der Ex-ante-Top-`10 %`, während umgekehrt "
                    f"{_pv(EXANTE_CASE_JSON, 'cohort_luck_diagnostics.share_exante_top10_without_realized_rescue_pct', decimals=1, suffix=' %')} der "
                    f"{_pv(EXANTE_CASE_JSON, 'budget_10pct_slots', decimals=0, thousand_sep=False)} rational ausgewählten Ex-ante-Top-Plätze im einzelnen Referenzlauf ohne realisierte Rettung blieben. Zwei reale Test-Fälle verdeutlichen beide Seiten: "
                    f"(1) **`{sid_a}`** (`Ex-ante`-Rang {_pv(EXANTE_CASE_JSON, 'case_A_high_exante_realized_miss.exante_oracle_rank', decimals=0)}, `gpa_s1s2` "
                    f"{_pv(EXANTE_CASE_JSON, 'case_A_high_exante_realized_miss.gpa_s1s2', decimals=2)}, "
                    f"{_pv(EXANTE_CASE_JSON, 'case_A_high_exante_realized_miss.fails_s1s2', decimals=0)} Fehlversuche, Motivation "
                    f"{_pv(EXANTE_CASE_JSON, 'case_A_high_exante_realized_miss.hidden_motivation_t2', decimals=3)}) wird in "
                    f"{_pv(EXANTE_CASE_JSON, 'case_A_high_exante_realized_miss.expected_rescues_out_of_K', decimals=0)} von `20` unabhängigen Zukünften gerettet (`exante_cate` = "
                    f"{_pv(EXANTE_CASE_JSON, 'case_A_high_exante_realized_miss.exante_cate_pp', decimals=1, suffix=' %', bold=True)}), bricht im Referenzlauf aber in beiden Zweigen ab ($g_i = 0$) und wird vom Ex-post-Orakel nur per Rückschau übersprungen; "
                    f"(2) **`{sid_b}`** (`Ex-ante`-Rang {_pv(EXANTE_CASE_JSON, 'case_B_low_exante_realized_lucky_rescue.exante_oracle_rank', decimals=0, thousand_sep=False)}, `gpa_s1s2` "
                    f"{_pv(EXANTE_CASE_JSON, 'case_B_low_exante_realized_lucky_rescue.gpa_s1s2', decimals=2)}, "
                    f"{_pv(EXANTE_CASE_JSON, 'case_B_low_exante_realized_lucky_rescue.fails_s1s2', decimals=0)} Fehlversuch) erreicht ex ante nur "
                    f"{_pv(EXANTE_CASE_JSON, 'case_B_low_exante_realized_lucky_rescue.exante_cate_pp', decimals=1, suffix=' %')} (`1` von `20` Zukünften), trifft im Referenzlauf aber zufällig eine Rettung ($g_i = +1$, Abschluss Sem. "
                    f"{_pv(EXANTE_CASE_JSON, 'case_B_low_exante_realized_lucky_rescue.realized_dur_A_sem', decimals=0)} vs. Abbruch Sem. "
                    f"{_pv(EXANTE_CASE_JSON, 'case_B_low_exante_realized_lucky_rescue.realized_dur_B_sem', decimals=0)})."
                )
        obs_pol_line = ""
        if "observed_dropout_only_policy" in gt_pol_d:
            ok_b10 = "policy_targeting_showcase.t2_branched_landmark.observed_dropout_only_policy.policies_by_budget.budget_10pct"
            obs_pol_line = (
                "\n- **Dual-Endpunkt-Check der Platzvergabe (`y_observed_dropout` ohne Horizont-Aktive):** Bewertet man dieselben Auswahlmasken bei `10 %` Budget streng am beobachteten Studienabbruch (`y_observed_dropout`), bleibt die Rangfolge erhalten (`2-Variablen-Regel`: "
                f"{_pv(gt_json, f'{ok_b10}.admin_rule_2var.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}, `ml_risk_score`: "
                f"{_pv(gt_json, f'{ok_b10}.ml_risk_score.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}, `dr_aipw_cate`: "
                f"{_pv(gt_json, f'{ok_b10}.dr_aipw_cate.cohort_arr_pp', decimals=2, signed=True, suffix=' pp', bold=True)}, `pilot_regime_cate`: "
                f"{_pv(gt_json, f'{ok_b10}.pilot_regime_cate.cohort_arr_pp', decimals=2, signed=True, suffix=' pp', bold=True)})."
            )
        sec_13_res_and_exante = (
            "\n**Ressourcenbilanz bei `10 %` Budget — Angebote vs. realisierte Teilnahmen vs. Förderstunden (`AP 11.5`):**\n\n"
            + tbl_res
            + "\n"
            + exante_line
            + greedy_line
            + obs_pol_line
            + "\n"
        )

    # --- 2.1 Kausale Schätzer-Synopse auf S01_baseline ---
    kdml_std = _dl_single_metric("dml_orthogonal_survival_standard_prev_metrics.json")
    kdml_ora = _dl_single_metric("dml_orthogonal_survival_oracle_prev_metrics.json")
    tdml_std = _dl_single_metric("transformer_dml_standard_prev_metrics.json")
    tdml_ora = _dl_single_metric("transformer_dml_oracle_prev_metrics.json")
    pdml_std = _dl_single_metric("torch_dml_orthogonal_survival_standard_prev_metrics.json")
    pdml_ora = _dl_single_metric("torch_dml_orthogonal_survival_oracle_prev_metrics.json")
    pmsm_std = _dl_single_metric("torch_marginal_structural_model_standard_prev_metrics.json")
    pmsm_ora = _dl_single_metric("torch_marginal_structural_model_oracle_prev_metrics.json")

    rows_causal: List[List[str]] = [
        [
            "**GT 1: Knockout-RR (`Welt A` vs. `C/D/E`)**",
            "Kontrafaktisch",
            "16-Sem. Kumulatives RR (Kohorte)",
            _pv(gt_json, "simulator_ground_truth.knockout_rr.fachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.knockout_rr.ueberfachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.knockout_rr.psychosozial", bold=True),
        ],
        [
            "**GT 2: Personen-Semester-ATT-IRR (Nutzer in `Welt A`)**",
            "Kontrafaktisch",
            "16-Sem. Inzidenzratenverhältnis (Quote/Dauer, ATT)",
            _pv(gt_json, "simulator_ground_truth.att_knockout_hr.fachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.att_knockout_hr.ueberfachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.att_knockout_hr.psychosozial", bold=True),
        ],
        [
            "**GT 3: 1-Sem. Angebots-ITT Sem. 2 (`ms_ademp`)**",
            "Kontrafaktisch",
            "1-Sem. Angebots-ITT (freiwillige Teilnahme)",
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.fachlich.mean_ref", bold=True),
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.ueberfachlich.mean_ref", bold=True),
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.psychosozial.mean_ref", bold=True),
        ],
        [
            "1. Naiver unbereinigter Vergleich",
            "`standard`",
            "Rohes Schritt-RR (verzerrt)",
            _pv(gt_json, "estimators_standard.naive_unadjusted.fachlich"),
            _pv(gt_json, "estimators_standard.naive_unadjusted.ueberfachlich"),
            _pv(gt_json, "estimators_standard.naive_unadjusted.psychosozial"),
        ],
        [
            "2a. Extended Cox (`PHReg`, `strata=t_stop`)",
            "`standard`",
            "Bedingtes 1-Sem. Step-HR",
            f"{_pv(gt_json, 'estimators_standard.extended_cox_tvc.fachlich')} {_ci_pair(gt_json, 'estimators_standard.extended_cox_tvc.ci95.fachlich.0', 'estimators_standard.extended_cox_tvc.ci95.fachlich.1')}",
            f"{_pv(gt_json, 'estimators_standard.extended_cox_tvc.ueberfachlich')} {_ci_pair(gt_json, 'estimators_standard.extended_cox_tvc.ci95.ueberfachlich.0', 'estimators_standard.extended_cox_tvc.ci95.ueberfachlich.1')}",
            f"{_pv(gt_json, 'estimators_standard.extended_cox_tvc.psychosozial')} {_ci_pair(gt_json, 'estimators_standard.extended_cox_tvc.ci95.psychosozial.0', 'estimators_standard.extended_cox_tvc.ci95.psychosozial.1')}",
        ],
        [
            "2b. Extended Cox (`PHReg`, `strata=t_stop`)",
            "`oracle`",
            "Bedingtes 1-Sem. Step-HR",
            f"{_pv(gt_json, 'estimators_oracle.extended_cox_tvc.fachlich')} {_ci_pair(gt_json, 'estimators_oracle.extended_cox_tvc.ci95.fachlich.0', 'estimators_oracle.extended_cox_tvc.ci95.fachlich.1')}",
            f"{_pv(gt_json, 'estimators_oracle.extended_cox_tvc.ueberfachlich')} {_ci_pair(gt_json, 'estimators_oracle.extended_cox_tvc.ci95.ueberfachlich.0', 'estimators_oracle.extended_cox_tvc.ci95.ueberfachlich.1')}",
            f"{_pv(gt_json, 'estimators_oracle.extended_cox_tvc.psychosozial')} {_ci_pair(gt_json, 'estimators_oracle.extended_cox_tvc.ci95.psychosozial.0', 'estimators_oracle.extended_cox_tvc.ci95.psychosozial.1')}",
        ],
        [
            "3a. Stabilisiertes MSM / IPTW (`cloglog`, GBDT)",
            "`standard`",
            "Marginales 1-Sem. Step-HR",
            f"{_pv(gt_json, 'estimators_standard.msm_iptw_cloglog_hr.fachlich')} {_ci_pair(gt_json, 'estimators_standard.msm_iptw_cloglog_hr.ci95.fachlich.0', 'estimators_standard.msm_iptw_cloglog_hr.ci95.fachlich.1')}",
            f"{_pv(gt_json, 'estimators_standard.msm_iptw_cloglog_hr.ueberfachlich')} {_ci_pair(gt_json, 'estimators_standard.msm_iptw_cloglog_hr.ci95.ueberfachlich.0', 'estimators_standard.msm_iptw_cloglog_hr.ci95.ueberfachlich.1')}",
            f"{_pv(gt_json, 'estimators_standard.msm_iptw_cloglog_hr.psychosozial')} {_ci_pair(gt_json, 'estimators_standard.msm_iptw_cloglog_hr.ci95.psychosozial.0', 'estimators_standard.msm_iptw_cloglog_hr.ci95.psychosozial.1')}",
        ],
        [
            "3b. Stabilisiertes MSM / IPTW (`cloglog`, GBDT)",
            "`oracle`",
            "Marginales 1-Sem. Step-HR",
            f"{_pv(gt_json, 'estimators_oracle.msm_iptw_cloglog_hr.fachlich')} {_ci_pair(gt_json, 'estimators_oracle.msm_iptw_cloglog_hr.ci95.fachlich.0', 'estimators_oracle.msm_iptw_cloglog_hr.ci95.fachlich.1')}",
            f"{_pv(gt_json, 'estimators_oracle.msm_iptw_cloglog_hr.ueberfachlich')} {_ci_pair(gt_json, 'estimators_oracle.msm_iptw_cloglog_hr.ci95.ueberfachlich.0', 'estimators_oracle.msm_iptw_cloglog_hr.ci95.ueberfachlich.1')}",
            f"{_pv(gt_json, 'estimators_oracle.msm_iptw_cloglog_hr.psychosozial')} {_ci_pair(gt_json, 'estimators_oracle.msm_iptw_cloglog_hr.ci95.psychosozial.0', 'estimators_oracle.msm_iptw_cloglog_hr.ci95.psychosozial.1')}",
        ],
        [
            "4a. Tabellarisches Robinson-DML (5-Fold GroupKFold)",
            "`standard`",
            "Overlap-gewichtetes `RR_step`",
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.fachlich')} {_ci_pair(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ci95.fachlich.0', 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ci95.fachlich.1')}",
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ueberfachlich')} {_ci_pair(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ci95.ueberfachlich.0', 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ci95.ueberfachlich.1')}",
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.psychosozial')} {_ci_pair(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ci95.psychosozial.0', 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ci95.psychosozial.1')}",
        ],
        [
            "4b. Keras Orthogonal DML (5-Fold GroupKFold)",
            "`standard` / `oracle`",
            "Overlap-gewichtetes `RR_step`",
            f"{_pv(kdml_std, 'rr_step_binary_fachlich')} / {_pv(kdml_ora, 'rr_step_binary_fachlich')}",
            f"{_pv(kdml_std, 'rr_step_binary_ueberfachlich')} / {_pv(kdml_ora, 'rr_step_binary_ueberfachlich')}",
            f"{_pv(kdml_std, 'rr_step_binary_psychosozial')} / {_pv(kdml_ora, 'rr_step_binary_psychosozial')}",
        ],
        [
            "4c. Keras Deep Transformer-DML (64-D Basis-Aligned)",
            "`standard` / `oracle`",
            "Overlap-gewichtetes `RR_step`",
            f"{_pv(tdml_std, 'rr_step_fachlich')} / {_pv(tdml_ora, 'rr_step_fachlich')}",
            f"{_pv(tdml_std, 'rr_step_ueberfachlich')} / {_pv(tdml_ora, 'rr_step_ueberfachlich')}",
            f"{_pv(tdml_std, 'rr_step_psychosozial')} / {_pv(tdml_ora, 'rr_step_psychosozial')}",
        ],
        [
            "4d. PyTorch Cross-Fitted DML (5-Fold + Cluster-Boot.)",
            "`standard` / `oracle`",
            "Overlap-gewichtetes `RR_step`",
            f"{_pv(pdml_std, 'rr_step_fach')} / {_pv(pdml_ora, 'rr_step_fach')}",
            f"{_pv(pdml_std, 'rr_step_uebf')} / {_pv(pdml_ora, 'rr_step_uebf')}",
            f"{_pv(pdml_std, 'rr_step_psych')} / {_pv(pdml_ora, 'rr_step_psych')}",
        ],
        [
            "5. PyTorch Neuronales MSM (`cloglog`-Link)",
            "`standard` / `oracle`",
            "Marginales 1-Sem. Step-HR",
            f"{_pv(pmsm_std, 'hr_fachlich')} / {_pv(pmsm_ora, 'hr_fachlich')}",
            f"{_pv(pmsm_std, 'hr_ueberfachlich')} / {_pv(pmsm_ora, 'hr_ueberfachlich')}",
            f"{_pv(pmsm_std, 'hr_psychosozial')} / {_pv(pmsm_ora, 'hr_psychosozial')}",
        ],
        [
            "6. Tabellarische 1-Schritt G-Computation (OOS)",
            "`standard` / `oracle`",
            "Standardisiertes 1-Sem. RR",
            f"{_pv(gt_json, 'estimators_standard.gcomp_step_standardized_rr.fachlich')} / {_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.fachlich')}",
            f"{_pv(gt_json, 'estimators_standard.gcomp_step_standardized_rr.ueberfachlich')} / {_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.ueberfachlich')}",
            f"{_pv(gt_json, 'estimators_standard.gcomp_step_standardized_rr.psychosozial')} / {_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.psychosozial')}",
        ],
    ]
    tbl_causal = render_markdown_table(
        ["Schätzer / Referenz (`S01_baseline`, `N = 50.000`)", "Modus", "Zielgröße (Estimand-Skala)", "Fachlich", "Überfachlich", "Psychosozial"],
        rows_causal,
        alignments=["left", "center", "left", "right", "right", "right"],
    )

    # --- 2.2 Multi-Seed ADEMP (R=50, N=20.000) ---
    ademp_specs = [
        ("naive_unadjusted_std", "Naiv unbereinigt (`standard`)", "gt_att_hr"),
        ("extended_cox_std", "Extended Cox (`standard`)", "gt_att_hr"),
        ("extended_cox_ora", "Extended Cox (`oracle`)", "gt_att_hr"),
        ("msm_cloglog_std", "MSM IPTW `cloglog` (`standard`)", "gt_att_hr"),
        ("msm_cloglog_ora", "MSM IPTW `cloglog` (`oracle`)", "gt_att_hr"),
        ("dml_robinson_bin_std", "Robinson-DML (`standard`)", "gt_step_rr"),
        ("dml_robinson_bin_ora", "Robinson-DML (`oracle`)", "gt_step_rr"),
        ("gcomp_step_std", "1-Step G-Computation (`standard`)", "gt_step_rr"),
        ("gcomp_step_ora", "1-Step G-Computation (`oracle`)", "gt_step_rr"),
    ]
    rows_ademp: List[List[str]] = []
    for akey, alabel, gt_ref in ademp_specs:
        for ch_key, ch_label in [("fachlich", "Fachlich"), ("ueberfachlich", "Überfachlich"), ("psychosozial", "Psychosozial")]:
            bk = f"ademp_summary.{akey}.{ch_key}"
            rows_ademp.append([
                alabel,
                ch_label,
                f"`{gt_ref}`",
                _pv(MS_JSON, f"{bk}.mean_ref"),
                _pv(MS_JSON, f"{bk}.mean_est", bold=("gcomp_step" in akey)),
                _pv(MS_JSON, f"{bk}.reference_gap", signed=True),
                _pv(MS_JSON, f"{bk}.emp_se"),
                _pv(MS_JSON, f"{bk}.mod_se"),
                _pv(MS_JSON, f"{bk}.rms_reference_gap"),
                _pv(MS_JSON, f"{bk}.share_protective_lt_1_pct", decimals=1, suffix=" %"),
            ])
    tbl_ademp = render_markdown_table(
        ["Schätzer (`R = 50, N = 20.000`)", "Säule", "Vergleichs-Ref.", "Ø Referenz", "Ø Schätzer", "Ref.-Abstand", "EmpSE", "ModSE", "RMS-Abstand", "Seeds $< 1,0$"],
        rows_ademp,
        alignments=["left", "left", "center", "right", "right", "right", "right", "right", "right", "right"],
    )

    # --- 3.0 Multi-Seed Head-to-Head auf DGP V5.1 (R=20, XGBoost vs. PyTorch 3D) ---
    tbl_s2_pred = ""
    if STAGE2_JSON.exists() and "predictive_gbdt_vs_dl_summary" in _load_json_dict(STAGE2_JSON):
        pk_base = "predictive_gbdt_vs_dl_summary"
        tbl_s2_pred = render_markdown_table(
            [
                "Prädiktionsaufgabe (`DGP V5.1`, $R = $ " + _pv(STAGE2_JSON, "n_completed_seeds", decimals=0) + " Populationen à `N = 20.000`)",
                "Tabellarisches `XGBoost` (Ø)",
                "PyTorch 3D-Sequenzmodell (Ø)",
                "Gepaarte Differenz `DL − XGB` (Ø)",
                "`95 %`-Seed-Spanne `[p2,5; p97,5]`",
            ],
            [
                [
                    "Abschlussnoten-Regression ohne Einzelnoten (`gradeblind`, Landmark $t_0 = 2$ vs. Exam-Transformer $R^2$)",
                    _pv(STAGE2_JSON, f"{pk_base}.landmark_gradeblind_gpa.xgboost_r2.mean"),
                    _pv(STAGE2_JSON, f"{pk_base}.landmark_gradeblind_gpa.exam_transformer_r2.mean", bold=True),
                    _pv(STAGE2_JSON, f"{pk_base}.landmark_gradeblind_gpa.delta_transformer_minus_xgb_r2.mean", signed=True, bold=True),
                    _ci_pair(STAGE2_JSON, f"{pk_base}.landmark_gradeblind_gpa.delta_transformer_minus_xgb_r2.p2_5", f"{pk_base}.landmark_gradeblind_gpa.delta_transformer_minus_xgb_r2.p97_5", decimals=4, signed=True),
                ],
                [
                    "Prüfungs-Panel Survival (`standard`, Exam-Panel `XGBoost` vs. `PyTorch Exam-GRU` Step ROC-AUC; *Stage-2-GRU vor `AP 13` untertrainiert*)",
                    _pv(STAGE2_JSON, f"{pk_base}.exam_panel_survival.exam_xgboost_roc_auc.mean", bold=True),
                    _pv(STAGE2_JSON, f"{pk_base}.exam_panel_survival.exam_gru_roc_auc.mean"),
                    _pv(STAGE2_JSON, f"{pk_base}.exam_panel_survival.delta_gru_minus_xgb_auc.mean", signed=True),
                    _ci_pair(STAGE2_JSON, f"{pk_base}.exam_panel_survival.delta_gru_minus_xgb_auc.p2_5", f"{pk_base}.exam_panel_survival.delta_gru_minus_xgb_auc.p97_5", decimals=4, signed=True),
                ],
                [
                    "Nächste Einzelprüfung — Note (`standard`, `Next-Exam XGBoost` vs. `PyTorch Dual-Head GRU` $R^2$)",
                    _pv(STAGE2_JSON, f"{pk_base}.next_exam_dual_head.xgboost_grade_r2.mean", bold=True),
                    _pv(STAGE2_JSON, f"{pk_base}.next_exam_dual_head.gru_grade_r2.mean"),
                    _pv(STAGE2_JSON, f"{pk_base}.next_exam_dual_head.delta_gru_minus_xgb_r2.mean", signed=True),
                    _ci_pair(STAGE2_JSON, f"{pk_base}.next_exam_dual_head.delta_gru_minus_xgb_r2.p2_5", f"{pk_base}.next_exam_dual_head.delta_gru_minus_xgb_r2.p97_5", decimals=4, signed=True),
                ],
                [
                    "Nächste Einzelprüfung — Bestehen (`standard`, `Next-Exam XGBoost` vs. `PyTorch Dual-Head GRU` Pass ROC-AUC)",
                    _pv(STAGE2_JSON, f"{pk_base}.next_exam_dual_head.xgboost_pass_roc_auc.mean", bold=True),
                    _pv(STAGE2_JSON, f"{pk_base}.next_exam_dual_head.gru_pass_roc_auc.mean", bold=True),
                    _pv(STAGE2_JSON, f"{pk_base}.next_exam_dual_head.delta_gru_minus_xgb_pass_auc.mean", signed=True),
                    _ci_pair(STAGE2_JSON, f"{pk_base}.next_exam_dual_head.delta_gru_minus_xgb_pass_auc.p2_5", f"{pk_base}.next_exam_dual_head.delta_gru_minus_xgb_pass_auc.p97_5", decimals=4, signed=True),
                ],
            ],
            alignments=["left", "right", "right", "right", "right"],
        )

    # --- 3.1 Landmark Baselines & Representation Learning ---
    lm_bin_specs = [
        ("Logistic Regression", _dl_single_metric("landmark_logreg_standard_flat_metrics.json"), _dl_single_metric("landmark_logreg_gradeblind_flat_metrics.json")),
        ("Naive Bayes", _dl_single_metric("landmark_naive_bayes_standard_flat_metrics.json"), _dl_single_metric("landmark_naive_bayes_gradeblind_flat_metrics.json")),
        ("Random Forest", _dl_single_metric("landmark_random_forest_standard_flat_metrics.json"), _dl_single_metric("landmark_random_forest_gradeblind_flat_metrics.json")),
        ("SVM (RBF)", _dl_single_metric("landmark_svm_rbf_standard_flat_metrics.json"), _dl_single_metric("landmark_svm_rbf_gradeblind_flat_metrics.json")),
        ("HistGradientBoosting", _dl_single_metric("landmark_hist_gbdt_standard_flat_metrics.json"), _dl_single_metric("landmark_hist_gbdt_gradeblind_flat_metrics.json")),
        ("XGBoost", _dl_single_metric("landmark_xgboost_standard_flat_metrics.json"), _dl_single_metric("landmark_xgboost_gradeblind_flat_metrics.json")),
        ("Keras MLP Classifier", _dl_single_metric("mlp_baseline_standard_flat_metrics.json"), _dl_single_metric("mlp_baseline_gradeblind_flat_metrics.json")),
        ("Keras Logistic Hazard Landmark", _dl_single_metric("logistic_hazard_landmark_standard_flat_metrics.json"), None),
        ("Keras Breslow DeepSurv ($\\tau=16$)", _dl_single_metric("deep_survival_standard_flat_metrics.json"), None),
    ]
    rows_lm_bin: List[List[str]] = []
    for name, p_std, p_gb in lm_bin_specs:
        is_xgb = "XGBoost" in name
        rows_lm_bin.append([
            name,
            _pv(p_std, "roc_auc", bold=is_xgb),
            _pv(p_std, "pr_auc_dropout", bold=is_xgb),
            _pv(p_std, "brier_score"),
            _pv(p_std, "brier_skill_score", bold=is_xgb),
            _pv(p_gb, "roc_auc") if p_gb is not None else "null",
            _pv(p_gb, "brier_skill_score") if p_gb is not None else "null",
        ])
    n_lm_bin_te = _pv(_dl_single_metric("landmark_xgboost_standard_flat_metrics.json"), "n_samples", decimals=0, thousand_sep=False)
    tbl_lm_bin = render_markdown_table(
        [f"Modell ($t_0 = 2$, $N_{{\\text{{test}}}} = $ {n_lm_bin_te})", "ROC-AUC (`std`)", "PR-AUC $y=1$ (`std`)", "Brier (`std`)", "BSS (`std`)", "ROC-AUC (`gb`)", "BSS (`gb`)"],
        rows_lm_bin,
    )

    lm_reg_specs = [
        ("Ridge Regression", _dl_single_metric("landmark_ridge_regression_standard_flat_metrics.json"), _dl_single_metric("landmark_ridge_regression_gradeblind_flat_metrics.json")),
        ("Random Forest Regressor", _dl_single_metric("landmark_rf_regressor_standard_flat_metrics.json"), _dl_single_metric("landmark_rf_regressor_gradeblind_flat_metrics.json")),
        ("SVR (RBF)", _dl_single_metric("landmark_svr_rbf_standard_flat_metrics.json"), _dl_single_metric("landmark_svr_rbf_gradeblind_flat_metrics.json")),
        ("HistGradientBoosting Regressor", _dl_single_metric("landmark_hist_gbdt_regressor_standard_flat_metrics.json"), _dl_single_metric("landmark_hist_gbdt_regressor_gradeblind_flat_metrics.json")),
        ("XGBoost Regressor", _dl_single_metric("landmark_xgboost_regressor_standard_flat_metrics.json"), _dl_single_metric("landmark_xgboost_regressor_gradeblind_flat_metrics.json")),
        ("Keras MLP Regressor", _dl_single_metric("mlp_regression_standard_flat_metrics.json"), _dl_single_metric("mlp_regression_gradeblind_flat_metrics.json")),
    ]
    rows_lm_reg: List[List[str]] = []
    for name, p_std, p_gb in lm_reg_specs:
        is_xgb = "XGBoost" in name
        rows_lm_reg.append([
            name,
            _pv(p_std, "r2", bold=is_xgb),
            _pv(p_std, "rmse"),
            _pv(p_std, "mae"),
            _pv(p_gb, "r2"),
            _pv(p_gb, "rmse"),
        ])
    n_lm_reg_te = _pv(_dl_single_metric("landmark_xgboost_regressor_standard_flat_metrics.json"), "n_samples", decimals=0, thousand_sep=False)
    tbl_lm_reg = render_markdown_table(
        [f"Hurdle-Stage-2-Modell (`graduates_only=True`, $N_{{\\text{{test}}}} = $ {n_lm_reg_te})", "$R^2$ (`std`)", "RMSE (`std`)", "MAE (`std`)", "$R^2$ (`gb`)", "RMSE (`gb`)"],
        rows_lm_reg,
    )

    f51_json = _dl_single_metric("landmark_representation_learning_standard_flat_metrics.json")
    rows_f51 = []
    for vkey, vlabel in [
        ("tabular_only_16d", "`tabular_only_16d` (16-D Handcrafted Features + XGBoost)"),
        ("embedding_only_64d", "`embedding_only_64d` (64-D Basis-Aligned OOF Exam-Transformer + XGBoost)"),
        ("hybrid_concat_80d", "`hybrid_concat_80d` (80-D Verkettung Tabular + Embedding + XGBoost)"),
    ]:
        bk = f"paired_variants.{vkey}"
        rows_f51.append([
            vlabel,
            _pv(f51_json, f"{bk}.feature_dim", decimals=0),
            _pv(f51_json, f"{bk}.status_accuracy"),
            _pv(f51_json, f"{bk}.status_macro_f1"),
            _pv(f51_json, f"{bk}.status_roc_auc_ovr_macro", bold=(vkey == "tabular_only_16d")),
            _pv(f51_json, f"{bk}.grad_r2", bold=(vkey == "tabular_only_16d")),
            _pv(f51_json, f"{bk}.grad_rmse"),
        ])
    tbl_f51 = render_markdown_table(
        ["Repräsentationsvariante (`F5.1`, Überlebende $T_i > 2$, Overlap $= 0$)", "Dim.", "4-Class Acc", "Macro-F1", "OvR ROC-AUC", "Grad $R^2$", "Grad RMSE"],
        rows_f51,
    )

    # --- 3.2 Longitudinal Panel & Sequence Survival ---
    long_specs = [
        ("Extended Cox (`PHReg`)", "Statsmodels", "Semester-Panel", _dl_single_metric("extended_cox_panel_standard_prev_metrics.json")),
        ("HistGradientBoosting Panel", "Sklearn", "Semester-Panel", _dl_single_metric("semester_panel_hist_gbdt_standard_prev_metrics.json")),
        ("XGBoost Panel", "XGBoost", "Semester-Panel", _dl_single_metric("semester_panel_xgboost_standard_prev_metrics.json")),
        ("Keras Extended DeepSurv", "Keras 3", "Semester-Panel", _dl_single_metric("extended_deepsurv_standard_prev_metrics.json")),
        ("Keras Extended Logistic Hazard", "Keras 3", "Semester-Panel", _dl_single_metric("extended_logistic_hazard_standard_prev_metrics.json")),
        ("Keras Dynamic DeepHit (3-State)", "Keras 3", "Semester-3D", _dl_single_metric("dynamic_deephit_standard_prev_metrics.json")),
        ("PyTorch Logistic Hazard", "PyTorch 2.x", "Semester-Panel", _dl_single_metric("torch_logistic_hazard_standard_prev_metrics.json")),
        ("PyTorch Extended CoxPH", "PyTorch 2.x", "Semester-Panel", _dl_single_metric("torch_coxph_extended_standard_prev_metrics.json")),
        ("PyTorch CoxTime", "PyTorch 2.x", "Semester-Panel", _dl_single_metric("torch_coxtime_standard_prev_metrics.json")),
        ("Keras Semester Survival GRU", "Keras 3", "Semester-3D", _dl_single_metric("recurrent_survival_gru_standard_prev_metrics.json")),
        ("PyTorch Semester Survival GRU", "PyTorch 2.x", "Semester-3D", _dl_single_metric("torch_semester_gru_standard_prev_metrics.json")),
        ("Keras Semester Causal Transformer", "Keras 3", "Semester-3D", _dl_single_metric("transformer_survival_standard_prev_metrics.json")),
        ("PyTorch Semester Causal Transformer", "PyTorch 2.x", "Semester-3D", _dl_single_metric("torch_semester_transformer_standard_prev_metrics.json")),
        ("HistGradientBoosting Exam-Panel", "Sklearn", "Prüfungs-Panel", _dl_single_metric("exam_panel_hist_gbdt_standard_prev_metrics.json")),
        ("XGBoost Exam-Panel", "XGBoost", "Prüfungs-Panel", _dl_single_metric("exam_panel_xgboost_standard_prev_metrics.json")),
        ("Keras Exam Survival GRU", "Keras 3", "Prüfungs-3D", _dl_single_metric("recurrent_exam_survival_standard_prev_metrics.json")),
        ("PyTorch Exam Survival GRU", "PyTorch 2.x", "Prüfungs-3D", _dl_single_metric("torch_exam_gru_standard_prev_metrics.json")),
        ("Keras Exam Causal Transformer", "Keras 3", "Prüfungs-3D", _dl_single_metric("transformer_exam_survival_standard_prev_metrics.json")),
    ]
    rows_long: List[List[str]] = []
    for mname, fw, gran, jp in long_specs:
        with open(jp, "r", encoding="utf-8") as f:
            jd = json.load(f)
        auc_key = "roc_auc" if "roc_auc" in jd else "test_roc_auc"
        c_key = "c_index_within_semester" if "c_index_within_semester" in jd else ("test_c_index" if "test_c_index" in jd else None)
        pr_cell = _pv(jp, "pr_auc_dropout") if "pr_auc_dropout" in jd else "null"
        bss_cell = _pv(jp, "brier_skill_score") if "brier_skill_score" in jd else "null"
        c_cell = _pv(jp, c_key) if c_key is not None else "null"
        stu_auc = _pv(jp, "roc_auc_student") if "roc_auc_student" in jd else "null"
        rows_long.append([
            mname,
            fw,
            gran,
            _pv(jp, auc_key, bold=("Exam" in mname and "XGBoost" in mname) or ("PyTorch Exam Survival GRU" in mname)),
            pr_cell,
            bss_cell,
            c_cell,
            stu_auc,
        ])
    tbl_long = render_markdown_table(
        ["Modell (`standard`, `prev`)", "Framework", "Granularität", "Step ROC-AUC", "PR-AUC ($y=1$)", "BSS", "Within-Sem. C", "Student ROC-AUC"],
        rows_long,
        alignments=["left", "center", "center", "right", "right", "right", "right", "right"],
    )

    # --- 3.3 Family 4 Next-Exam Autoregressive vs GBDT ---
    f4_specs = [
        ("HistGradientBoosting (`max_history_len=30`)", "Sklearn", _dl_single_metric("next_exam_hist_gbdt_grade_standard_prev_metrics.json"), _dl_single_metric("next_exam_hist_gbdt_pass_standard_prev_metrics.json")),
        ("XGBoost (`max_history_len=30`)", "XGBoost", _dl_single_metric("next_exam_xgboost_grade_standard_prev_metrics.json"), _dl_single_metric("next_exam_xgboost_pass_standard_prev_metrics.json")),
        ("Keras Next-Exam Dual-Head GRU", "Keras 3", _dl_single_metric("autoregressive_next_exam_dual_head_grade_standard_flat_metrics.json"), _dl_single_metric("autoregressive_next_exam_dual_head_pass_standard_flat_metrics.json")),
        ("Keras Next-Exam Deep Transformer (`Sin/Cos PE`)", "Keras 3", _dl_single_metric("autoregressive_deep_transformer_grade_standard_flat_metrics.json"), _dl_single_metric("autoregressive_deep_transformer_pass_standard_flat_metrics.json")),
        ("PyTorch Next-Exam Dual-Head GRU", "PyTorch 2.x", _dl_single_metric("torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json"), _dl_single_metric("torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json")),
        ("PyTorch Next-Exam Dual-Head Transformer", "PyTorch 2.x", _dl_single_metric("torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json"), _dl_single_metric("torch_autoregressive_next_exam_transformer_pass_standard_flat_metrics.json")),
    ]
    rows_f4: List[List[str]] = []
    for mname, fw, jg, jp in f4_specs:
        is_top = ("XGBoost" in mname) or ("PyTorch Next-Exam Dual-Head GRU" in mname)
        rows_f4.append([
            mname,
            fw,
            _pv(jg, "r2", bold=is_top),
            _pv(jg, "rmse"),
            _pv(jg, "mae"),
            _pv(jp, "roc_auc", bold=is_top),
            _pv(jp, "pr_auc_class_0", bold=is_top),
            _pv(jp, "brier_skill_score"),
        ])
    n_f4_te = _pv(_dl_single_metric("next_exam_xgboost_grade_standard_prev_metrics.json"), "n_samples", decimals=0, thousand_sep=False)
    tbl_f4 = render_markdown_table(
        [f"Modell ($1/K_i$-gewichtet, $N_{{\\text{{test}}}} = $ {n_f4_te} Übergänge)", "Framework", "Grade $R^2$", "Grade RMSE", "Grade MAE", "Pass ROC-AUC", "Fail PR-AUC ($y=0$)", "Pass BSS"],
        rows_f4,
        alignments=["left", "center", "right", "right", "right", "right", "right", "right"],
    )

    # --- 4.1 Keras 3 vs PyTorch 2.x Parity Table ---
    parity_pairs = [
        {
            "label": "Extended DeepSurv / CoxPH (`standard`, `prev`)",
            "keras_json": _dl_single_metric("extended_deepsurv_standard_prev_metrics.json"),
            "torch_json": _dl_single_metric("torch_coxph_extended_standard_prev_metrics.json"),
            "primary_key": "roc_auc",
        },
        {
            "label": "Extended Logistic Hazard (`standard`, `prev`)",
            "keras_json": _dl_single_metric("extended_logistic_hazard_standard_prev_metrics.json"),
            "torch_json": _dl_single_metric("torch_logistic_hazard_standard_prev_metrics.json"),
            "primary_key": "roc_auc",
        },
        {
            "label": "Semester Survival GRU (`standard`, `prev`)",
            "keras_json": _dl_single_metric("recurrent_survival_gru_standard_prev_metrics.json"),
            "torch_json": _dl_single_metric("torch_semester_gru_standard_prev_metrics.json"),
            "primary_key": "roc_auc",
        },
        {
            "label": "Semester Causal Transformer (`standard`, `prev`)",
            "keras_json": _dl_single_metric("transformer_survival_standard_prev_metrics.json"),
            "torch_json": _dl_single_metric("torch_semester_transformer_standard_prev_metrics.json"),
            "primary_key": "roc_auc",
        },
        {
            "label": "Exam Survival GRU (`standard`, `prev`)",
            "keras_json": _dl_single_metric("recurrent_exam_survival_standard_prev_metrics.json"),
            "torch_json": _dl_single_metric("torch_exam_gru_standard_prev_metrics.json"),
            "primary_key": "roc_auc",
        },
        {
            "label": "Exam Causal Transformer Survival (`gradeblind`, `prev`)",
            "keras_json": _dl_single_metric("deep_exam_transformer_survival_bce_gradeblind_prev_metrics.json"),
            "torch_json": _dl_single_metric("torch_causal_exam_transformer_survival_gradeblind_prev_metrics.json"),
            "primary_key": "roc_auc",
        },
        {
            "label": "Exam Transformer GPA Regressor (`gradeblind`, `prev`)",
            "keras_json": _dl_single_metric("deep_exam_transformer_regressor_gradeblind_prev_metrics.json"),
            "torch_json": _dl_single_metric("torch_exam_transformer_regressor_gradeblind_prev_metrics.json"),
            "primary_key": "r2",
        },
        {
            "label": "Autoregressive Next-Exam GRU — Note (`standard`)",
            "keras_json": _dl_single_metric("autoregressive_next_exam_dual_head_grade_standard_flat_metrics.json"),
            "torch_json": _dl_single_metric("torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json"),
            "primary_key": "r2",
        },
        {
            "label": "Autoregressive Next-Exam Transformer — Note (`standard`)",
            "keras_json": _dl_single_metric("autoregressive_deep_transformer_grade_standard_flat_metrics.json"),
            "torch_json": _dl_single_metric("torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json"),
            "primary_key": "r2",
        },
    ]
    tbl_parity = render_keras_vs_pytorch_table(parity_pairs, decimal_comma=True, project_root=PROJECT_ROOT)

    # --- 4.2 Gezielte faktorielle Teil-Ablation R0-R11/R13 ---
    rows_abl: List[List[str]] = []
    with open(ABL_V5_JSON, "r", encoding="utf-8") as f:
        abl_all = json.load(f)
    abl_ids = [f"R{i}" for i in range(14) if f"R{i}" in abl_all]
    for rid in abl_ids:
        ad = abl_all[rid]
        cfg_a = ad.get("config", {})
        is_pair = rid in ("R7", "R9", "R10", "R11", "R12", "R13")
        rows_abl.append([
            f"`{rid}`",
            f"`{ad.get('framework', '?')}`",
            f"`{cfg_a.get('state_agg', '?')}` / `{cfg_a.get('norm_type', '?')}` / `{cfg_a.get('loss_type', '?')}` / `{cfg_a.get('optimizer_type', '?')}`",
            _pv(ABL_V5_JSON, f"{rid}.grade_r2_score", bold=is_pair),
            _pv(ABL_V5_JSON, f"{rid}.grade_rmse"),
            _pv(ABL_V5_JSON, f"{rid}.pass_roc_auc"),
            _pv(ABL_V5_JSON, f"{rid}.pass_pr_auc_fail"),
            f"{_pv(ABL_V5_JSON, f'{rid}.training_time_s', decimals=1)} s",
        ])
    tbl_abl = render_markdown_table(
        ["Run", "Framework", "Faktoren (`state / norm / loss / opt`)", "Grade $R^2$", "Grade RMSE", "Pass ROC-AUC", "Fail PR-AUC", "Laufzeit"],
        rows_abl,
        alignments=["center", "center", "left", "right", "right", "right", "right", "right"],
    )

    # --- 5.1 16-Scenario Sensitivity Grid ---
    with open(GRID_JSON, "r", encoding="utf-8") as f:
        grid_list = json.load(f)
    rows_grid: List[List[str]] = []
    for idx, sc in enumerate(grid_list):
        sid = sc["scenario_id"]
        rows_grid.append([
            f"`{sid}`",
            f"`{sc['name']}`",
            _pv(GRID_JSON, f"{idx}.dropout_A", decimals=2, scale=100.0, suffix=" %"),
            _pv(GRID_JSON, f"{idx}.dropout_B", decimals=2, scale=100.0, suffix=" %"),
            _pv(GRID_JSON, f"{idx}.dropout_I_rct_volume_control", decimals=2, scale=100.0, suffix=" %"),
            _pv(GRID_JSON, f"{idx}.arr_total_A_vs_B_pp", decimals=2, signed=True, suffix=" pp", bold=(sid in ("S01_baseline", "S03_supp_double", "S11_rct_calibrated"))),
            _pv(GRID_JSON, f"{idx}.arr_rct_volume_I_vs_B_pp", decimals=2, signed=True, suffix=" pp"),
            _pv(GRID_JSON, f"{idx}.arr_self_selection_allocation_A_vs_I_pp", decimals=2, signed=True, suffix=" pp", bold=(sid == "S11_rct_calibrated")),
            _pv(GRID_JSON, f"{idx}.arr_post_t2_A_vs_Bt2_pp", decimals=2, signed=True, suffix=" pp"),
        ])
    tbl_grid = render_markdown_table(
        [
            "Szenario",
            "Simulierte Variation (`N = 50.000` je Welt)",
            "Drop `Welt A`",
            "Drop `Welt B`",
            "Drop `Welt I`",
            "Gesamt-ARR (`A vs. B`)",
            "Volumen (`I vs. B`)",
            "Selbstselektion (`A vs. I`)",
            "Post-$t_2$ (`A vs. B_t2`)",
        ],
        rows_grid,
        alignments=["left", "left", "right", "right", "right", "right", "right", "right", "right"],
    )

    # --- 5.2 Cross-Scenario Causal & Policy Sweep (S01-S16) ---
    if SWEEP_JSON.exists():
        with open(SWEEP_JSON, "r", encoding="utf-8") as f:
            sweep_data = json.load(f)
        rows_sweep: List[List[str]] = []
        for sid in sweep_data.keys():
            rows_sweep.append([
                f"`{sid}`",
                _pv(SWEEP_JSON, f"{sid}.simulator_ground_truth.knockout_rr.total_A_vs_B"),
                _pv(SWEEP_JSON, f"{sid}.estimators_standard_summary.naive_unadjusted.fachlich"),
                _pv(SWEEP_JSON, f"{sid}.estimators_standard_summary.extended_cox_tvc.fachlich"),
                _pv(SWEEP_JSON, f"{sid}.estimators_standard_summary.msm_iptw_cloglog_hr.ueberfachlich"),
                _pv(SWEEP_JSON, f"{sid}.estimators_standard_summary.dml_multivariate_robinson_rr_step_binary.ueberfachlich"),
                _pv(SWEEP_JSON, f"{sid}.estimators_oracle_summary.gcomp_step_standardized_rr.fachlich"),
                _pv(SWEEP_JSON, f"{sid}.policy_t2_10pct_arr_pp.ml_risk_score", decimals=2, signed=True, suffix=" pp"),
                _pv(SWEEP_JSON, f"{sid}.policy_t2_10pct_arr_pp.dr_aipw_cate", decimals=2, signed=True, suffix=" pp", bold=True),
            ])
        sec_52_body = render_markdown_table(
            [
                "Szenario",
                "GT `RR(A/B)`",
                "Naiv (`fach`)",
                "Cox `std` (`fach`)",
                "MSM `std` (`uebf`)",
                "DML `std` (`uebf`)",
                "G-Comp `ora` (`fach`)",
                "Policy `ml_risk` (`10 %`)",
                "Policy `dr_aipw` (`10 %`)",
            ],
            rows_sweep,
            alignments=["left", "right", "right", "right", "right", "right", "right", "right", "right"],
        )
    else:
        sec_52_body = "> [!NOTE]\n> Der tabellarische 16-Szenarien-Kausal-Sweep (`v5_grid_causal_sweep_summary.json`) wird unmittelbar nach Abschluss des Hintergrundlaufs eingebunden."

    # --- 5.3 LXC Contrast Scenarios Predictive & Deep-Causal Suite ---
    if CONTRAST_JSON.exists():
        with open(CONTRAST_JSON, "r", encoding="utf-8") as f:
            cdata = json.load(f)
        rows_contrast: List[List[str]] = []
        for sid in cdata.get("scenarios", {}).keys():
            sk = f"scenarios.{sid}"
            rows_contrast.append([
                f"`{sid}`",
                _pv(CONTRAST_JSON, f"{sk}.landmark_xgboost_standard.roc_auc"),
                _pv(CONTRAST_JSON, f"{sk}.landmark_xgboost_regressor_standard.r2"),
                _pv(CONTRAST_JSON, f"{sk}.torch_exam_gru_prev_standard.roc_auc"),
                _pv(CONTRAST_JSON, f"{sk}.torch_exam_transformer_reg_gradeblind.r2"),
                _pv(CONTRAST_JSON, f"{sk}.next_exam_xgboost.grade_r2"),
                _pv(CONTRAST_JSON, f"{sk}.torch_autoregressive_next_exam_gru.grade_r2"),
                _pv(CONTRAST_JSON, f"{sk}.torch_dml_orthogonal_survival_standard_prev.rr_step_uebf"),
                _pv(CONTRAST_JSON, f"{sk}.torch_gcomputation_simulation_oracle_prev.gcomputation_seq_rollout_rr_voluntary_offer"),
            ])
        sec_53_body = (
            render_markdown_table(
                [
                    "Kontrastszenario",
                    "Landmark XGB AUC",
                    "Landmark XGB $R^2$",
                    "PyTorch Exam-GRU AUC",
                    "Exam-Transf. $R^2$ (`gb`)",
                    "Next-Exam XGB $R^2$",
                    "Next-Exam GRU $R^2$",
                    "PyTorch DML `uebf`",
                    "Seq. G-Comp (`ora`)",
                ],
                rows_contrast,
            )
            + ("\n\n" + render_manifest_footer(CONTRAST_MANIFEST, project_root=PROJECT_ROOT) if CONTRAST_MANIFEST.exists() else "")
        )
    else:
        sec_53_body = (
            "> [!NOTE]\n"
            "> **Ausgelagerter LXC-Kontrastlauf (`outputs/contrast_scenarios_v5/`):** "
            "Die Vorhersage- und Deep-Causal-Suite über die fünf Kontrastszenarien (`S07_noise_half`, `S08_noise_double`, "
            "`S11_rct_calibrated`, `S02_supp_half`, `S03_supp_double`) wird über `scripts/run_lxc_contrast_scenarios.sh` auf "
            "`PythonLXC` berechnet und beim nächsten Aufruf von `render_v5_reports.py` automatisch mit `@prov`-Ausweisen in "
            "diesen Abschnitt gerendert."
        )

    # --- Zusatzblöcke für Welt-I-Realisierung, Welt I_vol, Sem.-16-Zensierung, Multi-Budget-Policy, Falsifikation & IV ---
    vol_note = ""
    if VOL_AUDIT_JSON.exists():
        vol_d = _load_json_dict(VOL_AUDIT_JSON)
        ivol_clause = ""
        if "world_I_vol_matched" in vol_d:
            hrs_clause = ""
            if "total_realized_hours" in vol_d:
                hrs_clause = (
                    f"; realisierte Förderstunden: `Welt A` "
                    f"{_pv(VOL_AUDIT_JSON, 'total_realized_hours.world_A', decimals=0, thousand_sep=False)} h, "
                    f"`Welt I` {_pv(VOL_AUDIT_JSON, 'total_realized_hours.world_I', decimals=0, thousand_sep=False)} h, "
                    f"`Welt I_vol` {_pv(VOL_AUDIT_JSON, 'total_realized_hours.world_I_vol', decimals=0, thousand_sep=False)} h, "
                    f"Stunden-Verhältnis `I_vol / A` = {_pv(VOL_AUDIT_JSON, 'total_realized_hours.ratio_I_vol_to_A', decimals=4)}"
                )
            ivol_clause = (
                " Kalibriert man die Zufalls-Angebotsraten in einer zusätzlichen Kontrollwelt **`Welt I_vol`** kanalweise so nach, dass die **realisierten** Teilnahmen mit `Welt A` übereinstimmen ("
                f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.total_participations_I_vol', decimals=0, thousand_sep=False)} Teilnahmen, Verhältnis `I_vol / A` = "
                f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.ratio_I_vol_to_A', decimals=4)}{hrs_clause}), sinkt die Abbruchquote auf "
                f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.dropout_rate_I_vol_pct', decimals=2, suffix=' %')}: Bei identischer realisierter Fördermenge entfallen damit "
                f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_equal_realized_volume_I_vol_vs_B_pp', decimals=2, signed=True, suffix=' pp', bold=True)} (`Welt I_vol` vs. `Welt B`) auf das reine Teilnahmevolumen ohne Selbstselektion und weitere "
                f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_pure_sorting_at_equal_volume_A_vs_I_vol_pp', decimals=2, signed=True, suffix=' pp', bold=True)} (`Welt A` vs. `Welt I_vol`) auf die bedarfsgerechtere Zuordnung durch Krisen-Selbstselektion."
            )
        gt_d = _load_json_dict(gt_json)
        sem16_clause = ""
        if "status_breakdown" in gt_d.get("simulator_ground_truth", {}) and "estimators_standard_right_censored_sem16" in gt_d:
            sem16_clause = (
                "\n- **Endstatus-Zerlegung & administrative Rechtszensierung nach Semester 16 (`zeitueberschreitung`):** "
                "Die Kohorten-Abbruchquote fasst `abgebrochen` (`Welt A`: "
                f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.A.abgebrochen.pct', decimals=2, suffix=' %')}), `exmatrikuliert` ("
                f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.A.exmatrikuliert.pct', decimals=2, suffix=' %')}) und `zeitueberschreitung` am Simulationsende Semester 16 (`Welt A`: $n = $ "
                f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.A.zeitueberschreitung.n', decimals=0, thousand_sep=False)} bzw. "
                f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.A.zeitueberschreitung.pct', decimals=2, suffix=' %')}; `Welt B`: "
                f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.B.zeitueberschreitung.pct', decimals=2, suffix=' %')}) als Nicht-Abschluss gegenüber `abgeschlossen` (`Welt A`: "
                f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.A.abgeschlossen.pct', decimals=2, suffix=' %')}) zusammen. Behandelt man `zeitueberschreitung` im Personen-Semester-Panel streng als administrative Rechtszensierung (`event = 0`), bleiben die 1-Schritt-Kausalschätzer nahezu unverändert (`Robinson-DML standard` `fachlich`: "
                f"{_pv(gt_json, 'estimators_standard_right_censored_sem16.dml_multivariate_robinson_rr_step_binary.fachlich')} vs. "
                f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.fachlich')}; `ueberfachlich`: "
                f"{_pv(gt_json, 'estimators_standard_right_censored_sem16.dml_multivariate_robinson_rr_step_binary.ueberfachlich')} vs. "
                f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ueberfachlich')})."
            )
        vol_note = (
            "- **In-Simulator-Volumenkalibrierung von `Welt I` & Feinkontrolle `Welt I_vol` (`AP 10.6`):** Da bloß gleiche Angebotsraten bei `30 h`-Tutorien (`fachlich`) häufiger an der Zeitbudgetgrenze erwerbstätiger Studierender scheitern würden, kalibriert `DGP V5.1` die Zufallsraten von `Welt I` bereits im Simulator per gedämpftem Newton-Schritt auf die **realisierten** Kanalteilnahmen von `Welt A` (`world_I_realized_volume_audit.json`: Verhältnis `I/A` gesamt "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.ratio_I_to_A', decimals=4)} mit "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.world_I', decimals=0, thousand_sep=False)} vs. "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.world_A', decimals=0, thousand_sep=False)} Teilnahmen; `fachlich` "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.fachlich.ratio_I_to_A', decimals=4)}, `ueberfachlich` "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.ueberfachlich.ratio_I_to_A', decimals=4)}, `psychosozial` "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.psychosozial.ratio_I_to_A', decimals=4)}).{ivol_clause}{sem16_clause}"
        )

    sec_13_multibudget = ""
    pol_ms_json = POLICY_R50_V51_JSON if POLICY_R50_V51_JSON.exists() else STAGE2_JSON
    if pol_ms_json.exists():
        s2_d = _load_json_dict(pol_ms_json)
        pol_root = "policy_t2_multi_budget_R50_summary" if "policy_t2_multi_budget_R50_summary" in s2_d else "policy_t2_multi_budget_summary"
        pol_mb_d = s2_d[pol_root]
        b10_strats_s2 = pol_mb_d["budget_10pct"]["strategies_prevented_per_1000"]
        has_exante_s2 = "exante_conditional_oracle_bound" in b10_strats_s2
        has_omni_s2 = "omniscient_outcome_bound" in b10_strats_s2
        has_pilot_s2 = "pilot_regime_cate" in b10_strats_s2
        k_rep_ms = int(s2_d.get("exante_future_replicates_K", 12))
        mb_rows: List[List[str]] = []
        for b_pct in (5, 10, 15, 20, 25, 30):
            bk = f"{pol_root}.budget_{b_pct}pct"
            b_means = pol_mb_d[f"budget_{b_pct}pct"]["strategies_prevented_per_1000"]
            obs_best = max(b_means[k]["mean"] for k in ("admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate"))
            pilot_cell = (
                _pv(pol_ms_json, f"{bk}.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True)
                if has_pilot_s2
                else "—"
            )
            exante_cell = (
                _pv(pol_ms_json, f"{bk}.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean", decimals=1)
                if has_exante_s2
                else "—"
            )
            omni_cell = (
                _pv(pol_ms_json, f"{bk}.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1)
                if has_omni_s2
                else "—"
            )
            mb_rows.append([
                f"`{b_pct} %`<!-- @prov-const: budget-kontingent -->",
                _pv(pol_ms_json, f"{bk}.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
                _pv(pol_ms_json, f"{bk}.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1, bold=(b_means["admin_rule_2var"]["mean"] >= obs_best - 1e-6)),
                _pv(pol_ms_json, f"{bk}.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1, bold=(b_means["ml_risk_score"]["mean"] >= obs_best - 1e-6)),
                _pv(pol_ms_json, f"{bk}.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=(b_means["t_learner_cate"]["mean"] >= obs_best - 1e-6)),
                _pv(pol_ms_json, f"{bk}.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1, bold=(b_means["dr_aipw_cate"]["mean"] >= obs_best - 1e-6)),
                pilot_cell,
                exante_cell,
                omni_cell,
                _pv(pol_ms_json, f"{bk}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean", decimals=2, signed=True),
                _pv(pol_ms_json, f"{bk}.paired_deltas_per_1000.dr_aipw_minus_ml_risk.mean", decimals=2, signed=True),
            ])
        d_dr_adm_10 = pol_mb_d["budget_10pct"]["paired_deltas_per_1000"]["dr_aipw_minus_admin_2var"]["mean"]
        adm_20 = pol_mb_d["budget_20pct"]["strategies_prevented_per_1000"]["admin_rule_2var"]["mean"]
        dr_20 = pol_mb_d["budget_20pct"]["strategies_prevented_per_1000"]["dr_aipw_cate"]["mean"]
        cmp_10_adm = (
            "übertreffen `t_learner_cate` und `dr_aipw_cate` sowohl `ml_risk_score` als auch moderat die vereinheitlichte akademische 2-Variablen-Regel (`gpa_s1s2 + 0,5 * fails_s1s2`)"
            if d_dr_adm_10 > 0.2
            else "übertreffen `t_learner_cate` und `dr_aipw_cate` das reine Risikomodell `ml_risk_score`, liegen gegenüber der starken akademischen 2-Variablen-Regel (`gpa_s1s2 + 0,5 * fails_s1s2`) jedoch nahezu gleichauf"
        )
        cmp_20_adm = (
            "erreichen oder übertreffen die einfache 2-Variablen-Regel und `ml_risk_score` den Zwei-Modell-Differenzschätzer `dr_aipw_cate`"
            if adm_20 >= dr_20 - 0.5
            else "holt `ml_risk_score` infolge geringerer Schätzvarianz gegenüber `dr_aipw_cate` auf"
        )
        pilot_bullet_s2 = ""
        if has_pilot_s2 and "pilot_regime_minus_dr_aipw" in pol_mb_d["budget_10pct"]["paired_deltas_per_1000"]:
            pilot_bullet_s2 = (
                " Im Vergleich dazu trainiert **`pilot_regime_cate`** mit denselben beobachtbaren Merkmalen $X_{\\le 2}$ (`standard`, ohne `hidden_*`) auf einem randomisierten `50/50`-Mehrsemester-Pilot (`Welt A_{>2}` vs. `Welt B_t2`, je Trainingsperson nur ein realisiertes Outcome) und gewinnt gegenüber dem einsemestrigen Beobachtungs-Proxy `dr_aipw_cate` im Mittel weitere "
                f"{_pv(pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_dr_aipw.mean', decimals=2, signed=True)} verhinderte Nicht-Abschlüsse pro `1.000` bei `10 %` Budget bzw. "
                f"{_pv(pol_ms_json, f'{pol_root}.budget_20pct.paired_deltas_per_1000.pilot_regime_minus_dr_aipw.mean', decimals=2, signed=True)} pro `1.000` bei `20 %` Budget."
            )

        k_conv_block = ""
        if EXANTE_K_CONV_JSON.exists():
            kc_d = _load_json_dict(EXANTE_K_CONV_JSON)
            kc_rows: List[List[str]] = []
            for kv in (12, 20, 50, 100):
                kk = f"K_{kv}"
                if kk not in kc_d.get("exante_mc_convergence_by_K", {}):
                    continue
                kb = f"exante_mc_convergence_by_K.{kk}"
                kc_rows.append([
                    f"Rohes Ex-ante-MC (`K = {kv}` Replikate)",
                    _pv(EXANTE_K_CONV_JSON, f"{kb}.share_ge_2_of_K_pct", decimals=2, suffix=" %"),
                    _pv(EXANTE_K_CONV_JSON, f"{kb}.tie_block_1_of_K_share_pct", decimals=2, suffix=" %"),
                    _pv(EXANTE_K_CONV_JSON, f"{kb}.raw_mc_zero_filtered.budget_5pct.prevented_per_1000_eligible", decimals=2),
                    _pv(EXANTE_K_CONV_JSON, f"{kb}.raw_mc_zero_filtered.budget_10pct.prevented_per_1000_eligible", decimals=2),
                    _pv(EXANTE_K_CONV_JSON, f"{kb}.raw_mc_zero_filtered.budget_15pct.prevented_per_1000_eligible", decimals=2),
                    _pv(EXANTE_K_CONV_JSON, f"{kb}.raw_mc_zero_filtered.budget_20pct.prevented_per_1000_eligible", decimals=2, bold=(kv == 100)),
                ])
            kc_rows.extend([
                [
                    "`oracle_features_paired_learner` (GBDT auf Salt-0-Labels, $H_{\\le 2}$)",
                    "—",
                    "—",
                    _pv(EXANTE_K_CONV_JSON, "reference_learners.oracle_features_paired_learner.budget_5pct.prevented_per_1000_eligible", decimals=2),
                    _pv(EXANTE_K_CONV_JSON, "reference_learners.oracle_features_paired_learner.budget_10pct.prevented_per_1000_eligible", decimals=2),
                    _pv(EXANTE_K_CONV_JSON, "reference_learners.oracle_features_paired_learner.budget_15pct.prevented_per_1000_eligible", decimals=2),
                    _pv(EXANTE_K_CONV_JSON, "reference_learners.oracle_features_paired_learner.budget_20pct.prevented_per_1000_eligible", decimals=2),
                ],
                [
                    "**Geglättetes Ex-ante-Orakel (`smoothed_exante_oracle_gbdt`, $H_{\\le 2}$)**",
                    "—",
                    "—",
                    _pv(EXANTE_K_CONV_JSON, "reference_learners.smoothed_exante_oracle_gbdt.budget_5pct.prevented_per_1000_eligible", decimals=2, bold=True),
                    _pv(EXANTE_K_CONV_JSON, "reference_learners.smoothed_exante_oracle_gbdt.budget_10pct.prevented_per_1000_eligible", decimals=2, bold=True),
                    _pv(EXANTE_K_CONV_JSON, "reference_learners.smoothed_exante_oracle_gbdt.budget_15pct.prevented_per_1000_eligible", decimals=2, bold=True),
                    _pv(EXANTE_K_CONV_JSON, "reference_learners.smoothed_exante_oracle_gbdt.budget_20pct.prevented_per_1000_eligible", decimals=2, bold=True),
                ],
            ])
            k_conv_block = (
                "\n\n**Konvergenz-Audit der endlichen Monte-Carlo-Ex-ante-Referenz (`AP 18.1`, `S01_baseline`, $N_{\\text{test}} = $ "
                + f"{_pv(EXANTE_K_CONV_JSON, 'n_test_active_t2', decimals=0, thousand_sep=False)}, SUTVA-Bit-Identität zu 50k-Cache `max |Δ| = 0,0`):**\n\n"
                + render_markdown_table(
                    ["Ex-ante-Referenzverfahren an $t_0 = 2$", "Anteil `>= 2/K`", "Anteil `1/K`-Block", "`5 %`", "`10 %`", "`15 %`", "`20 %`"],
                    kc_rows,
                    alignments=["left", "right", "right", "right", "right", "right", "right"],
                )
                + "\n\n- **Auflösung der `20 %`-Überschreitung (kein Leakage, sondern endliche $K$-Quantisierung):** Bei `K = 12` bzw. `K = 20` Replikaten je Person überschreiten nur "
                + f"{_pv(EXANTE_K_CONV_JSON, 'exante_mc_convergence_by_K.K_12.share_ge_2_of_K_pct', decimals=2, suffix=' %')} (`K = 12`) bzw. "
                + f"{_pv(EXANTE_K_CONV_JSON, 'exante_mc_convergence_by_K.K_20.share_ge_2_of_K_pct', decimals=2, suffix=' %')} (`K = 20`) die Schwelle `>= 2/K`, sodass der `20 %`-Cut-off mitten im verrauschten `1/K`-Gleichstandsblock ("
                + f"{_pv(EXANTE_K_CONV_JSON, 'exante_mc_convergence_by_K.K_12.tie_block_1_of_K_share_pct', decimals=2, suffix=' %')} bzw. "
                + f"{_pv(EXANTE_K_CONV_JSON, 'exante_mc_convergence_by_K.K_20.tie_block_1_of_K_share_pct', decimals=2, suffix=' %')}) landet und dort zufällig gebrochen wird, während `oracle_features_paired_learner` glatt über tausende Trainingsnachbarn in $H_{{\\le 2}}$ interpoliert. Ab `K = 50` / `K = 100` steigt der Anteil `>= 2/K` auf "
                + f"{_pv(EXANTE_K_CONV_JSON, 'exante_mc_convergence_by_K.K_50.share_ge_2_of_K_pct', decimals=2, suffix=' %')} bzw. "
                + f"{_pv(EXANTE_K_CONV_JSON, 'exante_mc_convergence_by_K.K_100.share_ge_2_of_K_pct', decimals=2, suffix=' %')} (`> 20 %`), und die Ex-ante-Referenz übertrifft bei `20 %` mit "
                + f"{_pv(EXANTE_K_CONV_JSON, 'exante_mc_convergence_by_K.K_100.raw_mc_zero_filtered.budget_20pct.prevented_per_1000_eligible', decimals=2, bold=True)} (`K = 100`) bzw. "
                + f"{_pv(EXANTE_K_CONV_JSON, 'reference_learners.smoothed_exante_oracle_gbdt.budget_20pct.prevented_per_1000_eligible', decimals=2, bold=True)} (`smoothed_exante_oracle_gbdt`) den gepaarten Lerner ("
                + f"{_pv(EXANTE_K_CONV_JSON, 'reference_learners.oracle_features_paired_learner.budget_20pct.prevented_per_1000_eligible', decimals=2)})."
            )

        hb_ms_block = ""
        if HOUR_BUDGET_MS_JSON.exists():
            hb_ms_rows: List[List[str]] = []
            for b_pct in (5, 10, 15, 20):
                hbk = f"budgets.budget_{b_pct}pct_equiv_hours"
                hb_ms_rows.append([
                    f"`{b_pct} %`-Äquiv. ({_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.target_hour_budget_per_1000_eligible.mean', decimals=0, thousand_sep=False, suffix=' h')} / `1.000`)",
                    f"{_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.admin_rule_2var.prevented_per_1000_eligible.mean', decimals=1)} ({_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.admin_rule_2var.prevented_per_1000_hours.mean', decimals=2)}/kh)",
                    f"{_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.ml_risk_score.prevented_per_1000_eligible.mean', decimals=1)} ({_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.ml_risk_score.prevented_per_1000_hours.mean', decimals=2)}/kh)",
                    f"{_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.t_learner_cate.prevented_per_1000_eligible.mean', decimals=1)} ({_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.t_learner_cate.prevented_per_1000_hours.mean', decimals=2)}/kh)",
                    f"{_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.dr_aipw_cate.prevented_per_1000_eligible.mean', decimals=1)} ({_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.dr_aipw_cate.prevented_per_1000_hours.mean', decimals=2)}/kh)",
                    f"{_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.dr_aipw_benefit_per_hour.prevented_per_1000_eligible.mean', decimals=1)} ({_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.dr_aipw_benefit_per_hour.prevented_per_1000_hours.mean', decimals=2)}/kh)",
                    f"{_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.pilot_regime_cate.prevented_per_1000_eligible.mean', decimals=1, bold=True)} ({_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.strategies.pilot_regime_cate.prevented_per_1000_hours.mean', decimals=2)}/kh)",
                    f"{_pv(HOUR_BUDGET_MS_JSON, f'{hbk}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=2, signed=True)} {_ci_pair(HOUR_BUDGET_MS_JSON, f'{hbk}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0', f'{hbk}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1', decimals=2, signed=True)}",
                ])
            hb_ms_block = (
                "\n\n**Multi-Seed-Stundenbudget-Vergleich (`AP 18.8`, $R = $ "
                + f"{_pv(HOUR_BUDGET_MS_JSON, 'n_seeds', decimals=0)} unabhängige Populationen, rein prospektives Trainings-Stundenkontingent ohne Test-Leakage):**\n\n"
                + render_markdown_table(
                    [
                        "Prospektives Stundenkontingent",
                        "2-Var.-Regel (Verh. / `1.000`, /kh)",
                        "ML-Risiko",
                        "T-Learner",
                        "DR-AIPW (Score)",
                        "DR-AIPW (`Nutzen/h`)",
                        "Pilot-Regime",
                        "$\\Delta$ `DR − Regel` (`95 %-KI`)",
                    ],
                    hb_ms_rows,
                    alignments=["left", "right", "right", "right", "right", "right", "right", "right"],
                )
                + "\n\n- **Entscheidender Unterschied zwischen Kopfzahl- und Stundenbudget:** Der Kopfzahl-Vorsprung der 2-Variablen-Regel bei `20 %` Angeboten beruht im Simulator wesentlich darauf, dass sie stark tutorienintensive Personen auswählt und damit fast doppelt so viele Stunden verbraucht. Hält man das prospektive Stundenbudget fest, reicht das `20 %`-Stundenäquivalent bei der 2-Variablen-Regel nur für "
                + f"{_pv(HOUR_BUDGET_MS_JSON, 'budgets.budget_20pct_equiv_hours.strategies.admin_rule_2var.offered_share_pct.mean', decimals=2, suffix=' %')} der Kohorte — und `T-Learner`, `DR-AIPW` sowie `Pilot-Regime` liegen über **alle vier** Stundenbudgets hinweg deutlich vor 2-Variablen-Regel und ML-Risiko (`DR − Regel` von "
                + f"{_pv(HOUR_BUDGET_MS_JSON, 'budgets.budget_5pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=2, signed=True)} bis "
                + f"{_pv(HOUR_BUDGET_MS_JSON, 'budgets.budget_20pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=2, signed=True)} pro `1.000`, alle `95 %-KI` oberhalb von `0`).\n"
                + "- **Konsistente Unterlegenheit der `Nutzen/h`-Division (`dr_aipw_benefit_per_hour`):** Über alle vier Budgets hinweg fällt `DR / erwartete Stunden` um "
                + f"{_pv(HOUR_BUDGET_MS_JSON, 'budgets.budget_5pct_equiv_hours.paired_deltas_per_1000.dr_bph_minus_dr_score.mean', decimals=2, signed=True)} bis "
                + f"{_pv(HOUR_BUDGET_MS_JSON, 'budgets.budget_20pct_equiv_hours.paired_deltas_per_1000.dr_bph_minus_dr_score.mean', decimals=2, signed=True)} pro `1.000` hinter das direkte Score-Ranking (`dr_aipw_cate`) zurück, weil die Division des verrauschten 1-Semester-Proxys durch erwartete 14-Semester-Stunden überproportional Angebote an Personen mit sehr geringer realer Teilnahmeneigung streut (`offered_share`: "
                + f"{_pv(HOUR_BUDGET_MS_JSON, 'budgets.budget_20pct_equiv_hours.strategies.dr_aipw_benefit_per_hour.offered_share_pct.mean', decimals=2, suffix=' %')} statt "
                + f"{_pv(HOUR_BUDGET_MS_JSON, 'budgets.budget_20pct_equiv_hours.strategies.dr_aipw_cate.offered_share_pct.mean', decimals=2, suffix=' %')})."
            )

        ks_block = ""
        if KNAPSACK_STRESS_JSON.exists():
            ks_d = _load_json_dict(KNAPSACK_STRESS_JSON)
            ks_rows: List[List[str]] = []
            for b_pct in (10, 20):
                bk = f"budget_{b_pct}pct_equiv_hours"
                for pol_k, pol_lbl in (
                    ("dr_aipw_cate", "DR-AIPW (`1-Sem.-Proxy`)"),
                    ("pilot_regime_cate", "Pilot-Regime (`50/50`)"),
                    ("oracle_features_paired_learner", "Orakel-Feature-Lerner"),
                ):
                    kp = f"algorithm_comparison.{bk}.{pol_k}"
                    ks_rows.append([
                        f"`{b_pct} %`-Std. · {pol_lbl}",
                        f"{_pv(KNAPSACK_STRESS_JSON, f'{kp}.greedy_by_score.prevented_per_1000_eligible.mean', decimals=2)} ({_pv(KNAPSACK_STRESS_JSON, f'{kp}.greedy_by_score.prevented_per_1000_hours.mean', decimals=2)}/kh)",
                        f"{_pv(KNAPSACK_STRESS_JSON, f'{kp}.greedy_by_benefit_per_hour.prevented_per_1000_eligible.mean', decimals=2)} ({_pv(KNAPSACK_STRESS_JSON, f'{kp}.greedy_by_benefit_per_hour.prevented_per_1000_hours.mean', decimals=2)}/kh)",
                        f"{_pv(KNAPSACK_STRESS_JSON, f'{kp}.optimal_knapsack_milp.prevented_per_1000_eligible.mean', decimals=2, bold=True)} ({_pv(KNAPSACK_STRESS_JSON, f'{kp}.optimal_knapsack_milp.prevented_per_1000_hours.mean', decimals=2)}/kh)",
                        f"{_pv(KNAPSACK_STRESS_JSON, f'{kp}.paired_deltas_per_1000.knapsack_minus_greedy_score.mean', decimals=2, signed=True)} {_ci_pair(KNAPSACK_STRESS_JSON, f'{kp}.paired_deltas_per_1000.knapsack_minus_greedy_score.ci95_mean.0', f'{kp}.paired_deltas_per_1000.knapsack_minus_greedy_score.ci95_mean.1', decimals=2, signed=True)}",
                    ])

            cs_rows: List[List[str]] = []
            for r_key, r_lbl in (
                ("scale_0_7x_underest", "Stunden systematisch unterschätzt (`0,7×`)"),
                ("scale_1_0x_calibrated", "Kalibrierte Kostenschätzung (`1,0×`, Referenz)"),
                ("scale_1_3x_overest", "Stunden systematisch überschätzt (`1,3×`)"),
                ("risk_correlated_underest", "Krisenkorrelierte Unterschätzung (`-30 %` bei Hochrisiko)"),
            ):
                cp = f"cost_misestimation_stress_10pct.{r_key}"
                cs_rows.append([
                    r_lbl,
                    f"{_pv(KNAPSACK_STRESS_JSON, f'{cp}.admin_rule_2var.greedy_by_score.prevented_per_1000_eligible.mean', decimals=2)} ({_pv(KNAPSACK_STRESS_JSON, f'{cp}.admin_rule_2var.greedy_by_score.realized_vs_budget_pct.mean', decimals=1, signed=True, suffix=' %')})",
                    f"{_pv(KNAPSACK_STRESS_JSON, f'{cp}.dr_aipw_cate.greedy_by_score.prevented_per_1000_eligible.mean', decimals=2)} ({_pv(KNAPSACK_STRESS_JSON, f'{cp}.dr_aipw_cate.greedy_by_score.realized_vs_budget_pct.mean', decimals=1, signed=True, suffix=' %')})",
                    f"{_pv(KNAPSACK_STRESS_JSON, f'{cp}.dr_aipw_cate.optimal_knapsack_milp.prevented_per_1000_eligible.mean', decimals=2)} ({_pv(KNAPSACK_STRESS_JSON, f'{cp}.dr_aipw_cate.optimal_knapsack_milp.realized_vs_budget_pct.mean', decimals=1, signed=True, suffix=' %')})",
                    f"{_pv(KNAPSACK_STRESS_JSON, f'{cp}.pilot_regime_cate.optimal_knapsack_milp.prevented_per_1000_eligible.mean', decimals=2, bold=True)} ({_pv(KNAPSACK_STRESS_JSON, f'{cp}.pilot_regime_cate.optimal_knapsack_milp.realized_vs_budget_pct.mean', decimals=1, signed=True, suffix=' %')})",
                    f"{_pv(KNAPSACK_STRESS_JSON, f'{cp}.paired_deltas_per_1000.dr_greedy_minus_admin.mean', decimals=2, signed=True)}",
                ])

            dr10_ks_d = float(ks_d["algorithm_comparison"]["budget_10pct_equiv_hours"]["dr_aipw_cate"]["paired_deltas_per_1000"]["knapsack_minus_greedy_score"]["mean"])
            pil10_ks_d = float(ks_d["algorithm_comparison"]["budget_10pct_equiv_hours"]["pilot_regime_cate"]["paired_deltas_per_1000"]["knapsack_minus_greedy_score"]["mean"])
            ora10_ks_d = float(ks_d["algorithm_comparison"]["budget_10pct_equiv_hours"]["oracle_features_paired_learner"]["paired_deltas_per_1000"]["knapsack_minus_greedy_score"]["mean"])
            dr_verb = "verbessert" if dr10_ks_d > 0.1 else ("verschlechtert" if dr10_ks_d < -0.1 else "verändert kaum")
            pil_verb = "steigert" if pil10_ks_d > 0.1 else ("senkt" if pil10_ks_d < -0.1 else "verändert kaum")
            ora_verb = "steigert" if ora10_ks_d > 0.1 else ("senkt" if ora10_ks_d < -0.1 else "verändert kaum")

            cs_regimes = ("scale_0_7x_underest", "scale_1_0x_calibrated", "scale_1_3x_overest", "risk_correlated_underest")
            cs_min_r = min(
                cs_regimes,
                key=lambda rk: float(ks_d["cost_misestimation_stress_10pct"][rk]["paired_deltas_per_1000"]["dr_greedy_minus_admin"]["mean"]),
            )
            cs_max_r = max(
                cs_regimes,
                key=lambda rk: float(ks_d["cost_misestimation_stress_10pct"][rk]["paired_deltas_per_1000"]["dr_greedy_minus_admin"]["mean"]),
            )
            ks_contract = ks_d.get("knapsack_solver_contract") or {}
            ks_all_opt = bool(ks_contract.get("all_proven_optimal", False))
            ks_n_rep = int(ks_contract.get("n_repaired_solves", 0))
            ks_col_title = "Exakter `0/1-Knapsack` (HiGHS)" if ks_all_opt else "`0/1-Knapsack` (HiGHS MILP)"
            ks_gap_key = (
                "knapsack_solver_contract.max_mip_gap_achieved"
                if "max_mip_gap_achieved" in ks_contract
                else "knapsack_solver_contract.max_mip_gap"
            )
            if ks_contract and ks_all_opt and ks_n_rep == 0:
                ks_opt_note = (
                    f" *(Solver-Optimalitätsvertrag `AP 21.1`: alle {_pv(KNAPSACK_STRESS_JSON, 'knapsack_solver_contract.n_proven_optimal', decimals=0)}/"
                    f"{_pv(KNAPSACK_STRESS_JSON, 'knapsack_solver_contract.total_knapsack_solves', decimals=0)} Lösungen direkt bewiesen optimal bei `status = 0`, "
                    f"`max_mip_gap_achieved = ` {_pv(KNAPSACK_STRESS_JSON, ks_gap_key, decimals=4)} und "
                    f"{_pv(KNAPSACK_STRESS_JSON, 'knapsack_solver_contract.n_repaired_solves', decimals=0)} Reparaturfällen)*"
                )
            elif ks_contract:
                ks_opt_note = (
                    f" *(Solver-Optimalitätsvertrag `AP 21.1`: {_pv(KNAPSACK_STRESS_JSON, 'knapsack_solver_contract.n_proven_optimal', decimals=0)}/"
                    f"{_pv(KNAPSACK_STRESS_JSON, 'knapsack_solver_contract.total_knapsack_solves', decimals=0)} Lösungen direkt bewiesen optimal bei `status = 0` und `max_mip_gap = ` {_pv(KNAPSACK_STRESS_JSON, ks_gap_key, decimals=4)}; "
                    f"{_pv(KNAPSACK_STRESS_JSON, 'knapsack_solver_contract.n_repaired_solves', decimals=0)} Reparaturfälle)*"
                )
            else:
                ks_opt_note = ""
            ks_block = (
                "\n\n**Zerlegung Modell vs. Auswahlalgorithmus (`0/1-Knapsack` via HiGHS MILP) & Kosten-Fehlschätzungs-Stresstest (`AP 19.4` / `AP 20.1`, $R = $ "
                + f"{_pv(KNAPSACK_STRESS_JSON, 'n_seeds', decimals=0)} unabhängige Populationen):**{ks_opt_note}\n\n"
                + render_markdown_table(
                    [
                        "Stundenbudget & Schätzmodell",
                        "Greedy nach Score (Verh. / `1.000`, /kh)",
                        "Greedy nach `Nutzen/h`",
                        ks_col_title,
                        "$\\Delta$ `Knapsack − Greedy-Score` (`95 %-KI`)",
                    ],
                    ks_rows,
                    alignments=["left", "right", "right", "right", "right"],
                )
                + "\n\n**Kosten-Fehlschätzungs-Stresstest (`10 %`-Stundenäquivalent, Wert = Verhindert / `1.000`, in Klammern reale Budgetabweichung `realized_vs_budget_pct`):**\n\n"
                + render_markdown_table(
                    [
                        "Kostenschätz-Regime (`10 %`-Budget)",
                        "2-Var.-Regel (Greedy)",
                        "DR-AIPW (Greedy)",
                        "DR-AIPW (Knapsack)",
                        "Pilot-Regime (Knapsack)",
                        "$\\Delta$ `DR-Greedy − Regel`",
                    ],
                    cs_rows,
                    alignments=["left", "right", "right", "right", "right", "right"],
                )
                + "\n\n- **Trennung von Schätzqualität und Optimierungsalgorithmus:** Ein exakter `0/1-Knapsack`-Optimierer maximiert $\\sum \\hat{\\tau}_i x_i$ unter $\\sum \\hat{h}_i x_i \\le B$ und nutzt damit konsequent das Verhältnis von geschätztem Score zu geschätzten Stunden. Auf dem `10 %`-Stundenäquivalent "
                + f"{dr_verb} exakter Knapsack den `1-Semester-Proxy` (`dr_aipw_cate`: $\\Delta =$ {_pv(KNAPSACK_STRESS_JSON, 'algorithm_comparison.budget_10pct_equiv_hours.dr_aipw_cate.paired_deltas_per_1000.knapsack_minus_greedy_score.mean', decimals=2, signed=True)}), "
                + f"{pil_verb} das kalibrierte `50/50-Pilot-Regime` ($\\Delta =$ {_pv(KNAPSACK_STRESS_JSON, 'algorithm_comparison.budget_10pct_equiv_hours.pilot_regime_cate.paired_deltas_per_1000.knapsack_minus_greedy_score.mean', decimals=2, signed=True)}) "
                + f"und {ora_verb} den `Orakel-Feature-Lerner` ($\\Delta =$ {_pv(KNAPSACK_STRESS_JSON, 'algorithm_comparison.budget_10pct_equiv_hours.oracle_features_paired_learner.paired_deltas_per_1000.knapsack_minus_greedy_score.mean', decimals=2, signed=True)} pro `1.000`).\n"
                + "- **Robustheit unter systematischer Kosten-Fehlschätzung:** Werden die Stundenkosten systematisch um `30 %` unterschätzt (`0,7×`), überschreiten alle Verfahren das reale Stundenbudget deutlich (`DR-Greedy`: "
                + f"{_pv(KNAPSACK_STRESS_JSON, 'cost_misestimation_stress_10pct.scale_0_7x_underest.dr_aipw_cate.greedy_by_score.realized_vs_budget_pct.mean', decimals=1, signed=True, suffix=' %')}, `2-Var.-Regel`: "
                + f"{_pv(KNAPSACK_STRESS_JSON, 'cost_misestimation_stress_10pct.scale_0_7x_underest.admin_rule_2var.greedy_by_score.realized_vs_budget_pct.mean', decimals=1, signed=True, suffix=' %')}); der Vorsprung von `DR-AIPW` gegenüber der 2-Variablen-Regel bleibt dabei über alle vier Kosten-Regime hinweg erhalten ("
                + f"{_pv(KNAPSACK_STRESS_JSON, f'cost_misestimation_stress_10pct.{cs_min_r}.paired_deltas_per_1000.dr_greedy_minus_admin.mean', decimals=2, signed=True)} bis "
                + f"{_pv(KNAPSACK_STRESS_JSON, f'cost_misestimation_stress_10pct.{cs_max_r}.paired_deltas_per_1000.dr_greedy_minus_admin.mean', decimals=2, signed=True)} pro `1.000`)."
            )

        sec_13_multibudget = (
            "\n**Multi-Seed-Budgetkurve über $R = $ "
            + f"{_pv(pol_ms_json, 'n_completed_seeds', decimals=0)} unabhängige Populationen (einheitliche Seed-Basis, Endpunkt `y_noncompletion_h16`, verhindert pro `1.000` Berechtigte nach Sem. 2):**\n\n"
            + render_markdown_table(
                [
                    "Budget",
                    "Zufall",
                    "2-Var.-Regel",
                    "ML-Risiko",
                    "T-Learner",
                    "DR-AIPW",
                    "Pilot-Regime",
                    f"Ex-ante-MC (`K={k_rep_ms}`)",
                    "Ex-post-Bound",
                    "$\\Delta$ (`DR − 2-Var.`)",
                    "$\\Delta$ (`DR − Risiko`)",
                ],
                mb_rows,
                alignments=["center", "right", "right", "right", "right", "right", "right", "right", "right", "right", "right"],
            )
            + f"\n\n- **1-Semester-Teilnahme als Ranking-Heuristik vs. Mehrsemester-Regime-Pilot (`AP 9.2` & `AP 18.2`):** Die Beobachtungslerner (`ml_risk_score`, `t_learner_cate`, `dr_aipw_cate`) werden ausschließlich auf der konfundierten Ein-Semester-Teilnahme `treat_s3` innerhalb von `Welt A` trainiert, aber nach dem Nutzen des mehrsemestrigen Angebotsregimes (`Welt A` vs. `Welt B_t2`, Sem. 3–16) bewertet. Ihr Erfolg bei starker Rationierung (`5 %` und `10 %` Kontingent) belegt daher eine **nützliche beobachtbare Ranking-Heuristik**, keine unverzerrte Schätzung des 14-Semester-Regimeeffekts: Solange Plätze knapp sind, {cmp_10_adm} (gepaarter Mittelwert über alle $R = $ "
            + f"{_pv(pol_ms_json, 'n_completed_seeds', decimals=0)} Seeds bei `10 %`: `DR − Risiko` = "
            + f"{_pv(pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_ml_risk.mean', decimals=2, signed=True)}, `DR − 2-Var.` = "
            + f"{_pv(pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=2, signed=True, bold=True)} "
            + (
                f"{_ci_pair(pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0', f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1', decimals=2, signed=True)}, `T-Learner − 2-Var.` = "
                f"{_pv(pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.t_learner_minus_admin_2var.mean', decimals=2, signed=True)} "
                f"{_ci_pair(pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.t_learner_minus_admin_2var.ci95_mean.0', f'{pol_root}.budget_10pct.paired_deltas_per_1000.t_learner_minus_admin_2var.ci95_mean.1', decimals=2, signed=True)}"
                if "ci95_mean" in pol_mb_d["budget_10pct"]["paired_deltas_per_1000"]["dr_aipw_minus_admin_2var"]
                else ""
            )
            + " pro `1.000`; zwischen `t_learner_cate` und `dr_aipw_cate` besteht angesichts überlappender Intervalle keine belastbare Rangfolge). Ab `15 %` Budget kehrt sich das Vorzeichen um (`DR − 2-Var.` = "
            + f"{_pv(pol_ms_json, f'{pol_root}.budget_15pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=2, signed=True)}), und ab `15–20 %` {cmp_20_adm}.{pilot_bullet_s2} Die Spalte `Ex-ante-MC (K={k_rep_ms})` schätzt das vor Zukunftsrauschen erreichbare Limit aus $K = {k_rep_ms}$ unabhängigen Post-$t_0$-Replikaten (getrennt von der Ex-post-Voraussicht `omniscient_outcome_bound`)."
            + "\n- **Praktische Effektgröße & Aufwandsabwägung (`AP 20.6`):** Im `R = 50`-Mittel bei `10 %` Kopfzahlbudget (`100` Angebote je `1.000` Berechtigte) beträgt der Vorsprung von `dr_aipw_cate` gegenüber `admin_rule_2var` absolut **"
            + f"{_pc('d / 10.0', {'d': (pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean')}, decimals=2, signed=True, suffix=' pp')}** "
            + f"(relativ {_pc('100.0 * d / a', {'d': (pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean'), 'a': (pol_ms_json, f'{pol_root}.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean')}, decimals=1, signed=True, suffix=' %')}, "
            + f"{_pc('d / 1.0', {'d': (pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean')}, decimals=2, signed=True)} zusätzliche Rettungen pro `100` Angebote bzw. rund `1` zusätzliche Rettung je "
            + f"{_pc('100.0 / d', {'d': (pol_ms_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean')}, decimals=0)} Angebote). "
            + (
                "Unter einem fixierten prospektiven `10 %`-Stundenbudget (`AP 18.8`, `R = 20`) wächst die Differenz auf absolut **"
                f"{_pc('d / 10.0', {'d': (HOUR_BUDGET_MS_JSON, 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean')}, decimals=2, signed=True, suffix=' pp')}** "
                f"(relativ {_pc('100.0 * d / a', {'d': (HOUR_BUDGET_MS_JSON, 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean'), 'a': (HOUR_BUDGET_MS_JSON, 'budgets.budget_10pct_equiv_hours.strategies.admin_rule_2var.prevented_per_1000_eligible.mean')}, decimals=1, signed=True, suffix=' %')}). "
                if HOUR_BUDGET_MS_JSON.exists()
                else ""
            )
            + "Ob dieser Gewinn den deutlich höheren Entwicklungs-, Validierungs- und Monitoring-Aufwand eines Uplift-Modells gegenüber der varianzfreien 2-Variablen-Regel (oder eines `50/50`-Zufallspilots) rechtfertigt, bleibt eine konkrete Kosten-Nutzen-Entscheidung je nach Kontingentgröße und Ressourcenengpass."
            + k_conv_block
            + hb_ms_block
            + ks_block
            + "\n"
        )

    sec_13_stress = ""
    if STAGE3_JSON.exists():
        st_rows: List[List[str]] = []
        stress_labels = [
            ("P1_baseline", "Referenz (`S01`, `N_train ~ 11.500`)"),
            ("P2_high_exam_noise", "Verdoppeltes Prüfungsrauschen (`gewicht_rauschen = 0.36`)"),
            ("P3_small_train_N1200", "Kleine Trainingsstichprobe (`N_train = 1.200`)"),
            ("P4_weak_homogeneous_rct", "Halbierte Wirkung ohne Selbstselektion (`rct_support_uptake = True`)"),
        ]
        for pid, plab in stress_labels:
            pk = f"policy_stress_test_summary.{pid}.budget_10pct"
            st_rows.append([
                plab,
                _pv(STAGE3_JSON, f"{pk}.admin_rule_2var_per_1000.mean", decimals=1),
                _pv(STAGE3_JSON, f"{pk}.ml_risk_score_per_1000.mean", decimals=1),
                _pv(STAGE3_JSON, f"{pk}.t_learner_cate_per_1000.mean", decimals=1),
                _pv(STAGE3_JSON, f"{pk}.dr_aipw_cate_per_1000.mean", decimals=1),
                _pv(STAGE3_JSON, f"{pk}.delta_dr_aipw_minus_admin_2var_per_1000.mean", decimals=1, signed=True),
            ])
        sec_13_stress = (
            "\n**Prä-spezifizierter Policy-Stresstest bei `10 %` Budget ($R = $ "
            + f"{_pv(STAGE3_JSON, 'n_completed_seeds', decimals=0)} Seeds — Wo verliert Uplift seinen Vorsprung?):**\n\n"
            + render_markdown_table(
                [
                    "Stresstest-Regime (`10 %` Kontingent, pro `1.000` Berechtigte)",
                    "2-Var.-Regel",
                    "ML-Risiko",
                    "T-Learner",
                    "DR-AIPW",
                    "$\\Delta$ (`DR − 2-Var.`)",
                ],
                st_rows,
                alignments=["left", "right", "right", "right", "right", "right"],
            )
            + "\n\n- **Empirische Einsatzgrenze komplexer Uplift-Modelle:** Unter verdoppeltem Prüfungsrauschen (`P2_high_exam_noise`) fällt `dr_aipw_cate` hinter die einfache 2-Variablen-Regel und `ml_risk_score` zurück; bei kleiner Trainingsstichprobe (`P3_small_train_N1200`, `N_train = 1.200`) büßt `dr_aipw_cate` durch die Varianz der inversen Propensity-Gewichte seinen Vorsprung ein (95%-Perzentilintervall für `DR − 2-Var.`: "
            + f"[{_pv(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.p2_5', decimals=1, signed=True)}; {_pv(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.p97_5', decimals=1, signed=True)}]); und bei schwacher, homogenerer Wirkung ohne Selbstselektion (`P4_weak_homogeneous_rct`) schneidet `dr_aipw_cate` nicht besser ab als die 2-Variablen-Regel (`DR − 2-Var.` = "
            + f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P4_weak_homogeneous_rct.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.mean', decimals=1, signed=True)} pro `1.000`).\n"
        )
    if RULE_STRESS_JSON.exists():
        rs_d = _load_json_dict(RULE_STRESS_JSON)
        rs_regs = rs_d.get("regimes", {})
        rs_order = [
            "R0_baseline_s01",
            "R1_noise_double_s08",
            "R2_noise_half_s07",
            "R3_supp_double_s03",
            "R4_rct_uptake_s11",
            "R5_small_train_N1200",
            "R6_psychosocial_dominant",
        ]
        rs_label_map = {
            "R0_baseline_s01": "Basislinie DGP V5.1 (Referenz)",
            "R1_noise_double_s08": "Verdoppeltes Prüfungsrauschen (`S08`)",
            "R2_noise_half_s07": "Halbiertes Prüfungsrauschen (`S07`)",
            "R3_supp_double_s03": "Verdoppelte Förderwirkung (`S03`)",
            "R4_rct_uptake_s11": "Zufallsteilnahme ohne Krisen-Selektion (`S11`)",
            "R5_small_train_N1200": "Kleine Trainingskohorte (`N_train = 1.200`)",
            "R6_psychosocial_dominant": "Adversariell: Psychosozial-dominant (`fachlich ×0.25`, `psychosozial ×2.5`)",
        }
        rs_rows: List[List[str]] = []
        for rid in rs_order:
            if rid not in rs_regs:
                continue
            r_meta = rs_regs[rid]
            b10p = f"regimes.{rid}.budgets.budget_10pct"
            b20p = f"regimes.{rid}.budgets.budget_20pct"
            rs_rows.append([
                f"`{rid}` ({rs_label_map.get(rid, r_meta.get('label', rid))})",
                _pv(RULE_STRESS_JSON, f"{b10p}.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1, bold=(rid == "R6_psychosocial_dominant")),
                _pv(RULE_STRESS_JSON, f"{b10p}.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
                _pv(RULE_STRESS_JSON, f"{b10p}.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1, bold=(rid == "R6_psychosocial_dominant")),
                _pv(RULE_STRESS_JSON, f"{b10p}.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=(rid == "R6_psychosocial_dominant")),
                f"{_pv(RULE_STRESS_JSON, f'{b10p}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True, bold=(rid == 'R6_psychosocial_dominant'))} "
                f"{_ci_pair(RULE_STRESS_JSON, f'{b10p}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0', f'{b10p}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1', decimals=1, signed=True)}",
                _pv(RULE_STRESS_JSON, f"{b20p}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean", decimals=1, signed=True),
            ])
        if rs_rows:
            n_val_regs = len(rs_rows)
            pending_regs = rs_d.get("pending_regimes_for_v59_rerun") or []
            pending_note = (
                f" *(Hinweis `AP 15.1`: Die drei Regime `{'`, `'.join(pending_regs)}` werden nach Härtung des Konfigurations-Schlüsselvertrags `validate_sim_config_keys` im nächsten `PythonLXC`-Lauf über `--merge_existing` ergänzt.)*"
                if pending_regs
                else ""
            )
            sec_13_stress += (
                f"\n**Vorregistrierter Falsifikations-Stresstest der 2-Variablen-Regel (`AP 14.12`, $R = $ "
                + f"{_pv(RULE_STRESS_JSON, 'n_seeds_per_regime', decimals=0)} Seeds auf `PythonLXC`, `{n_val_regs}` validierte Regime):**\n\n"
                + render_markdown_table(
                    [
                        "Regime (`10 %` Kontingent, verhinderte Nicht-Abschlüsse / `1.000`)",
                        "2-Var.-Regel",
                        "ML-Risiko",
                        "DR-AIPW",
                        "Pilot-Regime",
                        "$\\Delta$ `DR − 2-Var.` (`10 %`, 95%-KI)",
                        "$\\Delta$ `DR − 2-Var.` (`20 %`)",
                    ],
                    rs_rows,
                    alignments=["left", "right", "right", "right", "right", "right", "right"],
                )
                + "\n\n"
                + (
                    render_manifest_footer(RULE_STRESS_JSON.parent.parent / "run_manifest.json", project_root=PROJECT_ROOT) + "\n\n"
                    if (RULE_STRESS_JSON.parent.parent / "run_manifest.json").exists()
                    else ""
                )
                + "- **Symmetrisches Einsatzprofil über alle 7 Regime (`R0–R6`):** Bei knappem `10 %`-Kontingent übertrifft `DR-AIPW` die 2-Variablen-Regel in vier Regimen — am stärksten bei **halbiertem Prüfungsrauschen** (`R2`: "
                + (
                    f"{_pv(RULE_STRESS_JSON, 'regimes.R2_noise_half_s07.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True, bold=True)} pro `1.000`), bei **randomisierter Teilnahme ohne Confounding** (`R4`: "
                    f"{_pv(RULE_STRESS_JSON, 'regimes.R4_rct_uptake_s11.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)}), in der Basislinie (`R0`: "
                    if ("R2_noise_half_s07" in rs_regs and "R4_rct_uptake_s11" in rs_regs)
                    else "in der Basislinie (`R0`: "
                )
                + f"{_pv(RULE_STRESS_JSON, 'regimes.R0_baseline_s01.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)}) sowie im **adversariellen psychosozial-dominanten Regime `R6`**, wo die reine Noten-/Fehlversuchs-Regel auf "
                + f"{_pv(RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean', decimals=1, bold=True)} pro `1.000` einbricht, während `DR-AIPW` "
                + f"{_pv(RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean', decimals=1, bold=True)} ("
                + f"{_pc('(dr / adm - 1) * 100', {'dr': (RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean'), 'adm': (RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean')}, decimals=1, signed=True, suffix=' %')} relativ) und `Pilot-Regime` "
                + f"{_pv(RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_10pct.strategies_prevented_per_1000.pilot_regime_cate.mean', decimals=1, bold=True)} erreichen. "
                + "Umgekehrt liegt die 2-Variablen-Regel bei `10 %` klar vorn unter **verdoppeltem Rauschen** ("
                + (
                    f"`R1`: `DR − 2-Var.` = {_pv(RULE_STRESS_JSON, 'regimes.R1_noise_double_s08.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)}), bei **doppelter Förderung** (`R3`: "
                    if "R1_noise_double_s08" in rs_regs
                    else "bei **doppelter Förderung** (`R3`: "
                )
                + f"{_pv(RULE_STRESS_JSON, 'regimes.R3_supp_double_s03.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)}) und bei **kleiner Stichprobe** (`R5`: "
                + f"{_pv(RULE_STRESS_JSON, 'regimes.R5_small_train_N1200.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)}). "
                + "Bei breitem `20 %`-Budget fällt `DR-AIPW` in sämtlichen sieben Regimen hinter die 2-Variablen-Regel zurück (auch in `R6`: "
                + f"{_pv(RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_20pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)}), während der direkte Mehrsemester-**`Pilot-Regime`**-Lerner in `R6` auch bei `20 %` vorn bleibt (`Pilot − 2-Var.` = "
                + f"{_pv(RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_20pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean', decimals=1, signed=True)} pro `1.000`).{pending_note}\n"
            )

    if DECISION_MAP_JSON.exists():
        dm_d = _load_json_dict(DECISION_MAP_JSON)
        dm_cells = dm_d.get("cells") or {}
        dm_rows: List[List[str]] = []
        for cid, cmeta in dm_cells.items():
            b10_dm = f"cells.{cid}.budgets.budget_10pct"
            b20_dm = f"cells.{cid}.budgets.budget_20pct"
            dm_rows.append([
                f"`{cid}` (`×`{_pv(DECISION_MAP_JSON, f'cells.{cid}.noise_scale', decimals=1)}, $\\alpha = $ {_pv(DECISION_MAP_JSON, f'cells.{cid}.channel_mix_alpha', decimals=2)})",
                _pv(DECISION_MAP_JSON, f"{b10_dm}.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
                _pv(DECISION_MAP_JSON, f"{b10_dm}.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
                _pv(DECISION_MAP_JSON, f"{b10_dm}.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1),
                f"{_pv(DECISION_MAP_JSON, f'{b10_dm}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} ({_pv(DECISION_MAP_JSON, f'{b10_dm}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.share_gt_0_pct', decimals=0, suffix=' %')})",
                f"{_pv(DECISION_MAP_JSON, f'{b10_dm}.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean', decimals=1, signed=True)} ({_pv(DECISION_MAP_JSON, f'{b10_dm}.paired_deltas_per_1000.pilot_regime_minus_admin_2var.share_gt_0_pct', decimals=0, suffix=' %')})",
                _pv(DECISION_MAP_JSON, f"{b20_dm}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean", decimals=1, signed=True),
            ])
        if dm_rows:
            dm_svg_rel = "../assets/decision_map_2var_vs_uplift_v51.svg"
            dm_svg_block = (
                f"\n![Entscheidungskarte: 2-Variablen-Regel vs. Priorisierungsscores über Prüfungsrauschen × Kanal-Mix]({dm_svg_rel})\n"
                if (PROJECT_ROOT / "docs" / "assets" / "decision_map_2var_vs_uplift_v51.svg").exists()
                else ""
            )
            sec_13_stress += (
                f"\n**2D-Entscheidungskarte: Prüfungsrauschen × Kanal-Mix (`AP 16.9`, `{len(dm_rows)}` Zellen × $R = $ "
                + f"{_pv(DECISION_MAP_JSON, 'n_seeds_per_cell', decimals=0)} Seeds auf `PythonLXC`):**\n"
                + dm_svg_block
                + "\n"
                + render_markdown_table(
                    [
                        "Gitterzelle (`noise_scale`, Kanal-Mix $\\alpha$)",
                        "2-Var.-Regel (`10 %`)",
                        "Beob.-DR (`10 %`)",
                        "Pilot-Regime (`10 %`)",
                        "$\\Delta$ `DR − Regel` (`10 %`, `% > 0`)",
                        "$\\Delta$ `Pilot − Regel` (`10 %`, `% > 0`)",
                        "$\\Delta$ `DR − Regel` (`20 %`)",
                    ],
                    dm_rows,
                    alignments=["left", "right", "right", "right", "right", "right", "right"],
                )
                + "\n\n"
                + (
                    render_manifest_footer(DECISION_MAP_JSON.parent.parent / "run_manifest.json", project_root=PROJECT_ROOT) + "\n\n"
                    if (DECISION_MAP_JSON.parent.parent / "run_manifest.json").exists()
                    else ""
                )
                + "- **Zweidimensionale Regimegrenze über `16 × 10 = 160` Läufe:** Bei `10 %` Kontingent bildet das **Prüfungsrauschen** die primäre Kippgrenze für beobachtungsbasiertes `DR-AIPW`: Unter halbiertem (`0,5×`: `C00` "
                + f"{_pv(DECISION_MAP_JSON, 'cells.C00_n05_a000.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True, bold=True)} bis `C01` "
                + f"{_pv(DECISION_MAP_JSON, 'cells.C01_n05_a033.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True, bold=True)} pro `1.000`) und regulärem Rauschen (`1,0×`: `C10` "
                + f"{_pv(DECISION_MAP_JSON, 'cells.C10_n10_a000.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} bis `C13` "
                + f"{_pv(DECISION_MAP_JSON, 'cells.C13_n10_a100.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)}) liegt `DR-AIPW` über alle vier Kanal-Mischungen vor der 2-Variablen-Regel, pendelt bei `1,5×` um den Gleichstand und fällt bei verdoppeltem Rauschen (`2,0×`: `C30` "
                + f"{_pv(DECISION_MAP_JSON, 'cells.C30_n20_a000.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} bis `C32` "
                + f"{_pv(DECISION_MAP_JSON, 'cells.C32_n20_a067.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)}) in allen vier Kanal-Mischungen hinter die 2-Variablen-Regel zurück. Der auf einem `50/50`-Mehrsemester-Zugangspiloten trainierte `pilot_regime_cate` behält dagegen bei `10 %` über alle 16 Zellen einen positiven Mittelwert-Vorsprung (`C01`: "
                + f"{_pv(DECISION_MAP_JSON, 'cells.C01_n05_a033.budgets.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean', decimals=1, signed=True, bold=True)}; `C13`: "
                + f"{_pv(DECISION_MAP_JSON, 'cells.C13_n10_a100.budgets.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_admin_2var.mean', decimals=1, signed=True)}), während `DR-AIPW` bei `20 %` Budget in allen 16 Zellen hinter der einfachen 2-Variablen-Regel bleibt.\n"
            )

    sec_14_student_time = ""
    if STUDENT_TIME_JSON.exists():
        st_svg_rel = "../assets/student_time_recommender_tradeoff_v51.svg"
        st_svg_blk = (
            f"\n![Studierendenzeit als knappe Ressource: Überlastungs-Prognose & Nudge-Trade-off]({st_svg_rel})\n\n"
            if (PROJECT_ROOT / "docs" / "assets" / "student_time_recommender_tradeoff_v51.svg").exists()
            else ""
        )
        emp_rows: List[List[str]] = []
        for ek in ("erwerb_0h", "erwerb_1_14h", "erwerb_15_24h", "erwerb_ge_25h"):
            eb = f"counterfactual_time_anatomy.by_employment_bracket_A_vs_B.{ek}"
            emp_rows.append([
                _load_json_dict(STUDENT_TIME_JSON)["counterfactual_time_anatomy"]["by_employment_bracket_A_vs_B"][ek]["label"],
                _pv(STUDENT_TIME_JSON, f"{eb}.n_students", decimals=0, thousand_sep=False),
                _pv(STUDENT_TIME_JSON, f"{eb}.arr_A_vs_B_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(STUDENT_TIME_JSON, f"{eb}.rescued_per_1000", decimals=1),
                _pv(STUDENT_TIME_JSON, f"{eb}.harmed_per_1000", decimals=2, bold=(ek in ("erwerb_15_24h", "erwerb_ge_25h"))),
                _pv(STUDENT_TIME_JSON, f"{eb}.share_extra_module_drop_A_pct", decimals=2, suffix=" %", bold=(ek == "erwerb_ge_25h")),
                _pv(STUDENT_TIME_JSON, f"{eb}.always_graduates_delayed_share_pct", decimals=2, suffix=" %"),
            ])
        tbl_emp_time = render_markdown_table(
            [
                "Erwerbstätigkeits-Gruppe (`S01_baseline`, `N = 50.000`)",
                "$n$",
                "ARR (`A vs. B`)",
                "Gerettet / `1.000`",
                "Geschädigt / `1.000`",
                "Zusatz-Modulabwurf (`A > B`)",
                "Verzögerte Absolventen (`A > B`)",
            ],
            emp_rows,
            alignments=["left", "right", "right", "right", "right", "right", "right"],
        )

        pred_rows: List[List[str]] = []
        for mk, mlab in [
            ("realistic", "**`realistic` (DSGVO / Prüfungsamt, ohne Erwerbsstd.)**"),
            ("standard", "**`standard` (mit Erwerbsstd., ohne `hidden_*`)**"),
            ("oracle", "*`oracle` (inkl. latentem `hidden_zeit_puffer`)*"),
        ]:
            mb = f"exante_predictability_t2.modes.{mk}"
            sc = f"exante_predictability_t2.scarce_10pct_allocation_by_visibility_mode.{mk}"
            pred_rows.append([
                mlab,
                f"{_pv(STUDENT_TIME_JSON, f'{mb}.binary_tasks.ap17_extra_module_drop_rep0.roc_auc')} (PR {_pv(STUDENT_TIME_JSON, f'{mb}.binary_tasks.ap17_extra_module_drop_rep0.pr_auc_pos')})",
                f"{_pv(STUDENT_TIME_JSON, f'{mb}.binary_tasks.ap17_harm_vulnerability_gt0.roc_auc')} (PR {_pv(STUDENT_TIME_JSON, f'{mb}.binary_tasks.ap17_harm_vulnerability_gt0.pr_auc_pos')})",
                f"{_pv(STUDENT_TIME_JSON, f'{mb}.binary_tasks.ap17_realized_rescue_rep0.roc_auc')} (PR {_pv(STUDENT_TIME_JSON, f'{mb}.binary_tasks.ap17_realized_rescue_rep0.pr_auc_pos')})",
                _pv(STUDENT_TIME_JSON, f"{mb}.continuous_exante_tasks.ap17_exante_extra_mod_drops.r2"),
                _pv(STUDENT_TIME_JSON, f"{sc}.observational_dr_score.net_prevented_per_1000_eligible", decimals=1),
                _pv(STUDENT_TIME_JSON, f"{sc}.paired_harm_averse_lambda3.net_prevented_per_1000_eligible", decimals=1),
            ])
        tbl_pred_time = render_markdown_table(
            [
                "Informationsregime an $t_0 = 2$ (`K = 20` Replikate)",
                "Support-Modulabwurf ROC (PR $y=1$)",
                "Schadens-Anfälligkeit ROC (PR $y=1$)",
                "Rettung ROC (PR $y=1$)",
                "$R^2$ ($\\mathbb{E}[\\Delta M]$)",
                "`10 %`-Platzvergabe Beob.-DR / `1.000`",
                "`10 %`-Platzvergabe Harm-Averse / `1.000`",
            ],
            pred_rows,
            alignments=["left", "right", "right", "right", "right", "right", "right"],
        )

        nudge_rows: List[List[str]] = []
        for pk, plab in [
            ("open_access_no_nudge", "Offener Zugang ohne Nudge (Referenz)"),
            ("blanket_fachlich_nudge", "Pauschale `30 h`-Fachempfehlung an alle (*Gießkanne*)"),
            ("risk_top20_fachlich_nudge", "Risiko-Fachempfehlung (`Top 20 %` Abbruchrisiko, `30 h`)"),
            ("harm_aware_fachlich_realistic", "**Zeitbewusste `30 h`-Fachempfehlung (`realistic` / DSGVO, ohne Erwerbsstd.)**"),
            ("harm_aware_fachlich_standard", "**Zeitbewusste `30 h`-Fachempfehlung (`standard`, mit Erwerbsstd.)**"),
            ("time_aware_channel_routing", "**Zeitbewusstes Kanal-Routing (`30 h` Fach vs. `10 h` Beratung)**"),
        ]:
            nb = f"open_access_proactive_nudge_multiseed.policies.{pk}"
            eff_h_mean = (
                _load_json_dict(STUDENT_TIME_JSON)["open_access_proactive_nudge_multiseed"]["policies"][pk]
                .get("net_prevented_per_1000_extra_hours", {})
                .get("mean")
            )
            eff_h = (
                "—"
                if (pk == "open_access_no_nudge" or eff_h_mean is None)
                else _pv(STUDENT_TIME_JSON, f"{nb}.net_prevented_per_1000_extra_hours.mean", decimals=2)
            )
            nudge_rows.append([
                plab,
                _pv(STUDENT_TIME_JSON, f"{nb}.nudged_share_pct.mean", decimals=1, suffix=" %"),
                _pv(STUDENT_TIME_JSON, f"{nb}.net_prevented_vs_open_per_1000.mean", decimals=2, signed=(pk != "open_access_no_nudge"), bold=("harm_aware" in pk or "routing" in pk)),
                _pv(STUDENT_TIME_JSON, f"{nb}.newly_rescued_vs_open_per_1000.mean", decimals=2),
                _pv(STUDENT_TIME_JSON, f"{nb}.newly_harmed_vs_open_per_1000.mean", decimals=2),
                _pv(STUDENT_TIME_JSON, f"{nb}.extra_module_drops_vs_open_per_1000.mean", decimals=1, signed=(pk != "open_access_no_nudge")),
                eff_h,
            ])
        tbl_nudge_time = render_markdown_table(
            [
                "Proaktive Empfehlungs-Policy bei offenem Zugang ($R = $ "
                + _pv(STUDENT_TIME_JSON, "open_access_proactive_nudge_multiseed.n_seeds", decimals=0)
                + " Seeds)",
                "Empfohlen (`%`)",
                "Netto verhindert / `1.000`",
                "Neu gerettet / `1.000`",
                "Neu geschädigt / `1.000`",
                "Zusatz-Modulabwürfe / `1.000`",
                "Netto / `1.000` Zusatz-Std.",
            ],
            nudge_rows,
            alignments=["left", "right", "right", "right", "right", "right", "right"],
        )

        sec_14_student_time = (
            "\n### 1.4 Studierendenzeit als knappe Ressource: Modulabwurf, 3-Stufen-Vorhersagbarkeit (`realistic` / `standard` / `oracle`) & proaktive Empfehlungen (`AP 17`)\n\n"
            "Während Abschnitt `1.3` knappe **institutionelle Förderplätze** untersucht, betrachtet `AP 17` (`student_time_scarcity_summary.json`) den komplementären Fall **offenen Angebotszugangs unter knapper Studierendenzeit**: Über alle 16 Semester sinkt die Gesamtzahl verschobener Modulprüfungen im Simulator zwar netto von "
            f"{_pv(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.total_modules_dropped_by_world.B_no_support', decimals=0, thousand_sep=False)} in `Welt B` auf "
            f"{_pv(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.total_modules_dropped_by_world.A_full_support', decimals=0, thousand_sep=False)} in `Welt A` (Differenz "
            f"{_pv(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.total_modules_dropped_by_world.extra_A_minus_B', decimals=0, signed=True, thousand_sep=False)}, da bestandene Prüfungen spätere Wiederholungsstaus verhindern), doch hinter diesem Aggregat verbirgt sich eine deutliche Belastungsschere zuungunsten stark erwerbstätiger Studierender sowie nicht geretteter Dauer-Abbrecher (`mean_extra_modules_dropped_post_t2` = "
            f"{_pv(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.branched_t2_strata_profiles.always_noncompleters.mean_extra_modules_dropped_post_t2', decimals=3, signed=True)} Module bei `always_noncompleters`):\n"
            + st_svg_blk
            + "**1. Kontrafaktische Modulabwurf- und Schadens-Anatomie nach Erwerbstätigkeit (`Welt A` vs. `Welt B`):**\n\n"
            + tbl_emp_time
            + "\n\n**2. Können wir Modulabwurf, Überlastungs-Schaden und Rettung ex ante vorhersagen (`realistic`/DSGVO ohne Erwerbsstunden vs. `standard` vs. `oracle`)?**\n\n"
            + tbl_pred_time
            + "\n\n**3. Proaktive Empfehlungsnachrichten (Encouragement-Nudge `+20 pp` in Sem. 3–4) bei offenem Zugang ohne Platzsperre:**\n\n"
            + tbl_nudge_time
            + "\n\n"
            + (
                render_manifest_footer(STUDENT_TIME_JSON.parent.parent / "run_manifest.json", project_root=PROJECT_ROOT) + "\n\n"
                if (STUDENT_TIME_JSON.parent.parent / "run_manifest.json").exists()
                else ""
            )
            + "- **Belastungsschere nach Erwerbsumfang:** Der Anteil Studierender mit zusätzlichen supportbedingten Modulverschiebungen (`Welt A > Welt B`) steigt von "
            + f"{_pv(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_0h.share_extra_module_drop_A_pct', decimals=2, suffix=' %')} (`0 h/Woche`) auf "
            + f"{_pv(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_15_24h.share_extra_module_drop_A_pct', decimals=2, suffix=' %')} (`15–24 h/Woche`) und "
            + f"{_pv(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_ge_25h.share_extra_module_drop_A_pct', decimals=2, suffix=' %', bold=True)} (`>= 25 h/Woche`); die Überlastungs-Schadensrate steigt von "
            + f"{_pv(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_0h.harmed_per_1000', decimals=2)} auf "
            + f"{_pv(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_15_24h.harmed_per_1000', decimals=2, bold=True)} pro `1.000` (`15–24 h/Woche`; ab `25 h/Woche` blockiert die harte Zeitbudgetschranke bereits zahlreiche `30 h`-Tutorien).\n"
            + "- **DSGVO-Sichtbarkeitsleiter (`realistic` ohne Erwerbsstunden vs. `standard` vs. `oracle`):** Reine Prüfungsamtsdaten (`realistic`, ohne `erwerbstaetigkeit_std`, Basisrate $\\pi_0 = $ "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.test_base_rates.extra_module_drop_rep0_pi0', decimals=2, scale=100.0, suffix=' %')}) sagen supportbedingte Modulabwürfe bereits mit `ROC-AUC` "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.realistic.binary_tasks.ap17_extra_module_drop_rep0.roc_auc', bold=True)} (`PR-AUC` $y=1$: "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.realistic.binary_tasks.ap17_extra_module_drop_rep0.pr_auc_pos')}, $y=0$: "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.realistic.binary_tasks.ap17_extra_module_drop_rep0.pr_auc_neg')}) und strukturelle Schadens-Anfälligkeit ($\\pi_0 = $ "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.test_base_rates.harm_vulnerability_gt0_pi0', decimals=2, scale=100.0, suffix=' %')}) mit `ROC-AUC` "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.realistic.binary_tasks.ap17_harm_vulnerability_gt0.roc_auc')} (`standard`: "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.standard.binary_tasks.ap17_harm_vulnerability_gt0.roc_auc')}, `oracle`: "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.oracle.binary_tasks.ap17_harm_vulnerability_gt0.roc_auc')}) voraus, weil ein früher CP-Rückstand ohne proportionale Fehlversuche (`cp_rueckstand_s1s2` vs. `fails_s1s2`) im Simulator bereits als indirekter Fingerabdruck knapper Studierendenzeit wirkt. Welcher einzelne Verlauf tatsächlich in einen Netto-Abbruchschaden kippt ($\\pi_0 = $ "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.test_base_rates.realized_harm_pi0', decimals=3, scale=100.0, suffix=' %')}), bleibt dagegen selbst für `oracle` stark durch Nach-$t_0$-Prüfungsrauschen geprägt (`ROC-AUC` "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.oracle.binary_tasks.ap17_realized_harm_rep0.roc_auc')}, Ex-ante-$R^2 = $ "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.oracle.continuous_exante_tasks.ap17_exante_harm_rate.r2')}). Bei knapper `10 %`-Platzvergabe steigert die Kenntnis von `erwerbstaetigkeit_std` (`standard` vs. `realistic`) den Beobachtungs-`DR-AIPW` von "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.scarce_10pct_allocation_by_visibility_mode.realistic.observational_dr_score.net_prevented_per_1000_eligible', decimals=2)} auf "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.scarce_10pct_allocation_by_visibility_mode.standard.observational_dr_score.net_prevented_per_1000_eligible', decimals=2)} pro `1.000` und dreht die Zusatz-Modulabwürfe von "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.scarce_10pct_allocation_by_visibility_mode.realistic.observational_dr_score.extra_module_drops_per_1000_eligible', decimals=2, signed=True)} auf "
            + f"{_pv(STUDENT_TIME_JSON, 'exante_predictability_t2.scarce_10pct_allocation_by_visibility_mode.standard.observational_dr_score.extra_module_drops_per_1000_eligible', decimals=2, signed=True)}.\n"
            + "- **Offener Zugang & zeitbewusstes Kanal-Routing ($R = 20$ Seeds):** Pauschale `30 h`-Fachempfehlungen (`blanket_fachlich_nudge`: "
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.blanket_fachlich_nudge.net_prevented_vs_open_per_1000.mean', decimals=2, signed=True)} netto, aber "
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.blanket_fachlich_nudge.newly_harmed_vs_open_per_1000.mean', decimals=2)} neu Geschädigte pro `1.000` und nur "
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.blanket_fachlich_nudge.net_prevented_per_1000_extra_hours.mean', decimals=2)} Netto-Rettungen je `1.000` Zusatz-Stunden) erzeugen unnötige Überlastung; bloßes Weglassen der `30 h`-Empfehlung bei Zeitknappheit (`harm_aware_fachlich_realistic`: "
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.harm_aware_fachlich_realistic.newly_harmed_vs_open_per_1000.mean', decimals=2)} Geschädigte, "
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.harm_aware_fachlich_realistic.net_prevented_vs_open_per_1000.mean', decimals=2, signed=True)} netto) vermeidet Schäden fast ganz, lässt Zeitknappe aber unversorgt. Erst die **Umleitung zeitknapper Gefährdeter auf zeitarme `10 h`-Beratung** (`time_aware_channel_routing`) verbindet hohe Reichweite ("
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.time_aware_channel_routing.net_prevented_vs_open_per_1000.mean', decimals=2, signed=True, bold=True)} netto verhindert pro `1.000`, Vorsprung gegenüber Pauschale "
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.paired_deltas_per_1000.channel_routing_minus_blanket_net_prevented.mean', decimals=2, signed=True)} in "
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.paired_deltas_per_1000.channel_routing_minus_blanket_net_prevented.share_gt_0_pct', decimals=0, suffix=' %')} der Seeds) mit gesenkten Modulabwürfen ("
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.time_aware_channel_routing.extra_module_drops_vs_open_per_1000.mean', decimals=1, signed=True)} / `1.000`) und hoher Studierendenzeit-Effizienz ("
            + f"{_pv(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.time_aware_channel_routing.net_prevented_per_1000_extra_hours.mean', decimals=2, bold=True)} je `1.000` Zusatz-Stunden).\n"
        )

    sec_22_gcomp = ""
    if STAGE2_JSON.exists():
        vol_d2 = _load_json_dict(VOL_AUDIT_JSON) if VOL_AUDIT_JSON.exists() else {}
        has_exact_s2 = "step2_do_all_exact_match" in vol_d2
        gc_rows: List[List[str]] = []
        for ch_k, ch_l in [("fachlich", "Fachlich"), ("ueberfachlich", "Überfachlich"), ("psychosozial", "Psychosozial")]:
            gk = f"gcomp_estimand_resolution_summary.{ch_k}"
            row_gc = [
                ch_l,
                _pv(STAGE2_JSON, f"{gk}.sem2_uptake_share_pct.mean", decimals=2, suffix=" %"),
                _pv(STAGE2_JSON, f"{gk}.true_step2_offer_itt_rr.mean"),
                _pv(STAGE2_JSON, f"{gk}.tabular_gcomp_oracle_do_all_rr.mean", bold=True),
                _pv(STAGE2_JSON, f"{gk}.true_step2_treated_att_rr.mean"),
            ]
            if has_exact_s2:
                row_gc.extend([
                    _pv(VOL_AUDIT_JSON, f"step2_do_all_exact_match.{ch_k}.true_sem2_do_all_rr", bold=True),
                    _pv(VOL_AUDIT_JSON, f"step2_do_all_exact_match.{ch_k}.oracle_gcomp_sem2_do_all_rr"),
                ])
            gc_rows.append(row_gc)
        gc_headers = [
            "Förderkanal",
            "Freiwillige Teilnahme Sem. 2",
            "Wahres Angebots-ITT (`gt_step_rr`)",
            "Oracle G-Comp `do(A=1)` ($R=20$)",
            "Wahres Nutzer-ATT (`Treated-ATT`)",
        ]
        gc_align = ["left", "right", "right", "right", "right"]
        exact_s2_bullet = ""
        if has_exact_s2:
            gc_headers.extend(["Wahres Sem.-2 `do(A_2=1)`", "Oracle G-Comp Sem. 2"])
            gc_align.extend(["right", "right"])
            exact_s2_bullet = (
                "- **1-Schritt-`do(A_2=1)`-Gegenfaktum & ausdrücklicher Fehlschlag auf `fachlich` (`step2_do_all_exact_match`):** "
                "Erzwingt man im Simulator für alle Aktiven in Semester 2 unter Aufhebung der Zeitbudgetschranke (`ignore_time_cap = True`) das universelle Gegenfaktum `do(I(A_{2,k}>0)=1)` gegen `do(A_2=0)` (`N = 50.000`), bleibt Out-of-Sample `Oracle G-Computation` auf den zeitärmeren Kanälen `ueberfachlich` (`SUP07`: `10 h`, "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.ueberfachlich.oracle_gcomp_sem2_do_all_rr')} vs. wahr "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.ueberfachlich.true_sem2_do_all_rr')}, Differenz "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.ueberfachlich.bias_oracle_gcomp_vs_true_do_all', signed=True)}) und `psychosozial` (`SUP10`: `5 h`, "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.oracle_gcomp_sem2_do_all_rr')} vs. wahr "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.true_sem2_do_all_rr')}, Differenz "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.bias_oracle_gcomp_vs_true_do_all', signed=True)}) deutlich näher am Gegenfaktum, **verfehlt den estimand-gleichen Test auf `fachlich` jedoch klar** (`SUP01–SUP06`: `30 h`, "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.oracle_gcomp_sem2_do_all_rr')} vs. wahr "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.true_sem2_do_all_rr')}, Differenz "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.bias_oracle_gcomp_vs_true_do_all', signed=True)}): Ursache ist eine harte **Positivitätsverletzung** für universelles `do(A=1)`, weil stark erwerbstätige Studierende in Beobachtungsdaten (`Welt A`) wegen der Zeitbudgetschranke kaum `30 h`-Tutorien erhalten und erzwungener `30 h`-Support zusätzlich Modulaufschub (`geplante_module.pop()`) auslöst. Innerhalb des zeitbudgetkonformen Beobachtungsträgers liegt `Oracle G-Computation` (`fachlich`: "
                f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.fachlich.tabular_gcomp_oracle_do_all_rr.mean')}) hingegen konsistent zwischen `Offer-ITT` ("
                f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.fachlich.true_step2_offer_itt_rr.mean')}) und `Treated-ATT` ("
                f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.fachlich.true_step2_treated_att_rr.mean')}; ausführliche 7-Stufen-Diagnose in [`uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](../04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md)).\n"
            )
        sec_22_gcomp = (
            "\n**Auflösung der Kanalunterschiede & exakter Semester-2-`do(A_2=1)`-Abgleich ($R = $ "
            + f"{_pv(STAGE2_JSON, 'n_completed_seeds', decimals=0)} Seeds + `N = 50.000` Gegenfaktum):**\n\n"
            + render_markdown_table(gc_headers, gc_rows, alignments=gc_align)
            + "\n\n- **Warum `gcomp_step_ora` auf `ueberfachlich` und `psychosozial` deutlich unter `gt_step_rr` liegt:** `gt_step_rr` misst die Öffnung des freiwilligen Angebots in Semester 2 (*Offer-Availability ITT*). Da `psychosozial` nur von rund "
            + f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.sem2_uptake_share_pct.mean', decimals=1, suffix=' %')} der Studierenden genutzt wird, ist `gt_step_rr` stark durch Nicht-Teilnehmende Richtung `1,00` verdünnt, während G-Computation `do(A=1)` die hypothetische Vollteilnahme über das gesamte Risikoset schätzt und folgerichtig zwischen dem verdünnten Angebots-ITT und dem unverdünnten Effekt unter Krisen-Teilnehmenden (`Treated-ATT`) liegt.\n"
            + exact_s2_bullet
        )

    sec_23_fals_iv = ""
    if STAGE3_JSON.exists():
        f_rows: List[List[str]] = []
        for est_k, est_l in [
            ("naive_unadjusted_std", "Naiv unbereinigt (`standard`)"),
            ("extended_cox_std", "Extended Cox (`standard`)"),
            ("extended_cox_ora", "Extended Cox (`oracle`)"),
            ("msm_cloglog_std", "MSM IPTW `cloglog` (`standard`)"),
            ("msm_cloglog_ora", "MSM IPTW `cloglog` (`oracle`)"),
            ("dml_robinson_bin_std", "Robinson-DML (`standard`)"),
            ("dml_robinson_bin_ora", "Robinson-DML (`oracle`)"),
        ]:
            p0 = f"falsification_summary.S00_placebo_null.estimators.{est_k}"
            p17 = f"falsification_summary.S17_harmful_overload.estimators.{est_k}"
            cov_cell = (
                "—"
                if est_k == "naive_unadjusted_std"
                else f"{_pv(STAGE3_JSON, f'{p0}.fachlich.ci95_covers_null_1_pct', decimals=0, suffix=' %')} / {_pv(STAGE3_JSON, f'{p0}.psychosozial.ci95_covers_null_1_pct', decimals=0, suffix=' %')}"
            )
            f_rows.append([
                est_l,
                _pv(STAGE3_JSON, f"{p0}.fachlich.mean_est"),
                _pv(STAGE3_JSON, f"{p0}.ueberfachlich.mean_est"),
                _pv(STAGE3_JSON, f"{p0}.psychosozial.mean_est"),
                cov_cell,
                _pv(STAGE3_JSON, f"{p17}.fachlich.mean_est"),
            ])
        sec_23_fals_iv += (
            "\n### 2.3 Gezielte Falsifikationswelten (`S00_placebo_null` & `S17_harmful_overload`, `AP 7.1`)\n\n"
            f"In `S00_placebo_null` ist sowohl der Nutzeneffekt als auch der Zeitkostenfaktor exakt null (`wahres Kohorten-RR = ` {_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.true_cohort_rr.mean')}), sodass sämtliche kausalen Zielgrößen identisch bei `1,0000`<!-- @prov-const: scharfe-null --> zusammenfallen (`exact_estimand_match = True`), während die volle Krisen-Selbstselektion erhalten bleibt. `S17_harmful_overload` prüft umgekehrt reinen Zeitüberlastungs-Schaden (`wahres Kohorten-RR = ` {_pv(STAGE3_JSON, 'falsification_summary.S17_harmful_overload.true_cohort_rr.mean')}):\n\n"
            + render_markdown_table(
                [
                    "Schätzer ($R = 20$ Seeds)",
                    "`S00` Ø `fachlich`",
                    "`S00` Ø `uebf.`",
                    "`S00` Ø `psych.`",
                    "`S00` 95%-KI deckt `1,0` (`fach` / `psych`)",
                    "`S17` Schaden Ø `fachlich`",
                ],
                f_rows,
                alignments=["left", "right", "right", "right", "right", "right"],
            )
            + "\n\n- **Struktureller Befund zur 3-Kanal-Rückkopplung ([`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](../04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md)):** Auf `fachlich` (beobachtbare Noten-Selektion) treffen bereits die `standard`-Schätzer die scharfe Null zuverlässig. Auf `psychosozial` verbleibt im `standard`-Modus hingegen eine leichte Schein-Risikoerhöhung (`> 1,0`), weil `soziale_integration` einem exogenen Random Walk ohne Rückkopplung in Prüfungsnoten folgt und erst im `oracle`-Modus direkt beobachtbar wird.\n"
        )

    if IV_JSON.exists():
        iv_rk, iv_mk, iv_lk = _iv_keys(IV_JSON)
        iv_d = _load_json_dict(IV_JSON)
        has_cp_iv = "coverage_95_ci_clopper_pearson_pct" in iv_d[iv_mk]["estimators"]["wald_iv"]
        wald_cov_cell = (
            f"{_pv(IV_JSON, f'{iv_mk}.estimators.wald_iv.coverage_95_pct', decimals=1, suffix=' %')} "
            f"{_ci_pair(IV_JSON, f'{iv_mk}.estimators.wald_iv.coverage_95_ci_clopper_pearson_pct.0', f'{iv_mk}.estimators.wald_iv.coverage_95_ci_clopper_pearson_pct.1', decimals=1, suffix=' %')}"
            if has_cp_iv
            else _pv(IV_JSON, f"{iv_mk}.estimators.wald_iv.coverage_95_pct", decimals=1, suffix=" %")
        )
        tsls_cov_cell = (
            f"{_pv(IV_JSON, f'{iv_mk}.estimators.twosls_adjusted.coverage_95_pct', decimals=1, suffix=' %')} "
            f"{_ci_pair(IV_JSON, f'{iv_mk}.estimators.twosls_adjusted.coverage_95_ci_clopper_pearson_pct.0', f'{iv_mk}.estimators.twosls_adjusted.coverage_95_ci_clopper_pearson_pct.1', decimals=1, suffix=' %')}"
            if has_cp_iv
            else _pv(IV_JSON, f"{iv_mk}.estimators.twosls_adjusted.coverage_95_pct", decimals=1, suffix=" %")
        )
        iv_r_cnt = _pv(IV_JSON, f"{iv_mk}.n_seeds", decimals=0)
        iv_rows = [
            [
                "Naiver Risikovergleich ($\\bar{Y}_{A=1} - \\bar{Y}_{A=0}$)",
                "`Nein` (`reference_gap`)",
                _pv(IV_JSON, f"{iv_rk}.estimates.naive_unadjusted_diff.effect_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, f"{iv_mk}.estimators.naive_unadjusted_diff.mean_est_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, f"{iv_mk}.estimators.naive_unadjusted_diff.reference_gap", decimals=2, signed=True, suffix=" pp"),
                "—",
            ],
            [
                "Beobachtbares OLS auf `standard`-Merkmalen (ohne $Z_i$)",
                "`Nein` (`reference_gap`)",
                _pv(IV_JSON, f"{iv_rk}.estimates.observational_ols_standard.effect_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, f"{iv_mk}.estimators.observational_ols_standard.mean_est_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, f"{iv_mk}.estimators.observational_ols_standard.reference_gap", decimals=2, signed=True, suffix=" pp"),
                "—",
            ],
            [
                "**Klassischer Wald-IV-Schätzer (`Z -> A -> Y`)**",
                "**`Ja` (Complier-LATE)**",
                _pv(IV_JSON, f"{iv_rk}.estimates.wald_iv.effect_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                _pv(IV_JSON, f"{iv_mk}.estimators.wald_iv.mean_est_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                _pv(IV_JSON, f"{iv_mk}.estimators.wald_iv.bias", decimals=2, signed=True, suffix=" pp"),
                wald_cov_cell,
            ],
            [
                "**Kovariaten-adjustierter 2SLS-Schätzer (`standard` + $Z_i$)**",
                "**`Ja` (Complier-LATE)**",
                _pv(IV_JSON, f"{iv_rk}.estimates.twosls_adjusted.effect_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                _pv(IV_JSON, f"{iv_mk}.estimators.twosls_adjusted.mean_est_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                _pv(IV_JSON, f"{iv_mk}.estimators.twosls_adjusted.bias", decimals=2, signed=True, suffix=" pp"),
                tsls_cov_cell,
            ],
        ]
        iv_stress_note = ""
        if "stress_regimes" in iv_d and "world_direct_only" in str(iv_d["stress_regimes"]) or (
            "stress_regimes" in iv_d
            and "direct_effect_compliers_pp" in iv_d["stress_regimes"].get("violated_exclusion_direct_effect", {}).get("ground_truth", {})
        ):
            wk_sub = "weak_instrument" if "weak_instrument" in iv_d["stress_regimes"] else "weak_instrument_5pp_boost"
            wk_k = f"stress_regimes.{wk_sub}"
            ex_k = "stress_regimes.violated_exclusion_direct_effect"
            iv_obs_clause = ""
            if "estimates_observed_dropout_only" in iv_d[iv_rk]:
                iv_obs_clause = (
                    f" Auf dem strikt beobachteten Studienabbruch (`y_observed_dropout`) beträgt der `2SLS`-Schätzwert im Referenzlauf "
                    f"{_pv(IV_JSON, f'{iv_rk}.estimates_observed_dropout_only.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp')} "
                    f"(wahrer Complier-LATE {_pv(IV_JSON, f'{iv_rk}.ground_truth.observed_dropout_only.true_treatment_late_pp', decimals=2, signed=True, suffix=' pp')})."
                )
            iv_stress_note = (
                "\n- **Identifikationsprüfung, Schwach-Instrument-Diagnose & 4-Welten-Zerlegung bei verletzter Ausschlussrestriktion (`AP 11.2`):** "
                "`_hc1_2sls_checked` prüft vor jeder Schätzung Instrumentvarianz, vollen Spaltenrang und Konditionszahl (`identification_status = not_identified` $\\to$ `null` statt Pseudoinversen-Zahl). "
                f"Bei schwachem Instrument (`+5 pp` Boost, First-Stage-$F = $ {_pv(IV_JSON, f'{wk_k}.estimates.first_stage_f_stat', decimals=1)}) wächst der Standardfehler erwartungsgemäß (`2SLS`: {_pv(IV_JSON, f'{wk_k}.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp')} $\\pm$ `1,96 *` {_pv(IV_JSON, f'{wk_k}.estimates.twosls_adjusted.se_pp', decimals=2, suffix=' pp')}). "
                "Unter verletzter Ausschlussrestriktion (`direct_dropout_delta_pp = -0.015`) trennt eine vierte synchronisierte Gegenwelt **`world_direct_only`** (`force_z = 1, uptake_boost_pp = 0.0`, identische Teilnahme wie `world_z0`) den **Complier-Einladungskontrast** ("
                f"`complier_assignment_effect_pp` = {_pv(IV_JSON, f'{ex_k}.ground_truth.complier_assignment_effect_pp', decimals=2, signed=True, suffix=' pp')}) exakt in den **direkten Einladungseffekt** ("
                f"{_pv(IV_JSON, f'{ex_k}.ground_truth.direct_effect_compliers_pp', decimals=2, signed=True, suffix=' pp')}) und den **wahren Teilnahme-LATE** ("
                f"`true_treatment_late_pp` = {_pv(IV_JSON, f'{ex_k}.ground_truth.true_treatment_late_pp', decimals=2, signed=True, suffix=' pp', bold=True)}); `2SLS` ("
                f"{_pv(IV_JSON, f'{ex_k}.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp')}) überschätzt den Teilnahmeeffekt in diesem Verletzungsregime systematisch (`exact_estimand_match_to_complier_late = False`)."
                + iv_obs_clause
                + (
                    "\n- **Clean-Code-Verifikation (`git_dirty_code = false`, `AP 14.10`) & schwach-instrument-robuste Anderson-Rubin-Konfidenzmengen (`AP 14.2`):** "
                    "Die unabhängige Nachrechnung auf `PythonLXC` (`outputs/clean_verify_v58/clean_verification_diff.json`, Commit `d8a378c`) reproduziert sowohl `S01_baseline` (`Welt A/B/I`: `abs_diff` = "
                    f"{_pv(CLEAN_VERIFY_DIFF_JSON, 's01_checks.dropout_rate_A.abs_diff', decimals=1)} / "
                    f"{_pv(CLEAN_VERIFY_DIFF_JSON, 's01_checks.dropout_rate_B.abs_diff', decimals=1)} / "
                    f"{_pv(CLEAN_VERIFY_DIFF_JSON, 's01_checks.dropout_rate_I.abs_diff', decimals=1)}) als auch die IV-Referenzwerte (`Wald-IV`: "
                    f"{_pv(CLEAN_VERIFY_DIFF_JSON, 'iv_checks.ref_wald_iv_effect_pp.clean_verify', decimals=2, signed=True, suffix=' pp')}, `2SLS`: "
                    f"{_pv(CLEAN_VERIFY_DIFF_JSON, 'iv_checks.ref_twosls_adjusted_effect_pp.clean_verify', decimals=2, signed=True, suffix=' pp')}, `abs_diff` = "
                    f"{_pv(CLEAN_VERIFY_DIFF_JSON, 'iv_checks.ref_twosls_adjusted_effect_pp.abs_diff', decimals=1)}) numerisch identisch. "
                    "Die HC1-**Anderson-Rubin-95%-Konfidenzintervalle** decken sich im starken Referenzlauf eng mit den asymptotischen Wald-/2SLS-Intervallen (`Wald-IV AR`: "
                    f"{_ci_pair(CLEAN_VERIFY_DIFF_JSON, 'iv_checks.ref_wald_iv_effect_pp.anderson_rubin.ci95_pp.0', 'iv_checks.ref_wald_iv_effect_pp.anderson_rubin.ci95_pp.1', decimals=2, signed=True, suffix=' pp')}; `2SLS AR`: "
                    f"{_ci_pair(CLEAN_VERIFY_DIFF_JSON, 'iv_checks.ref_twosls_adjusted_effect_pp.anderson_rubin.ci95_pp.0', 'iv_checks.ref_twosls_adjusted_effect_pp.anderson_rubin.ci95_pp.1', decimals=2, signed=True, suffix=' pp')})"
                    + (
                        " und zeigen im Schwach-Instrument-Stresstest erwartungsgemäß die asymmetrische Unsicherheitsaufweitung (`Wald-IV AR`: "
                        f"{_ci_pair(CLEAN_VERIFY_IV_JSON, 'stress_regimes.weak_instrument_5pp_boost.estimates.wald_iv.anderson_rubin.ci95_pp.0', 'stress_regimes.weak_instrument_5pp_boost.estimates.wald_iv.anderson_rubin.ci95_pp.1', decimals=2, signed=True, suffix=' pp')}, "
                        f"$p_{{\\text{{AR}}}}(\\beta=0) = $ {_pv(CLEAN_VERIFY_IV_JSON, 'stress_regimes.weak_instrument_5pp_boost.estimates.wald_iv.anderson_rubin.ar_p_value_beta0', decimals=3)}; `2SLS AR`: "
                        f"{_ci_pair(CLEAN_VERIFY_IV_JSON, 'stress_regimes.weak_instrument_5pp_boost.estimates.twosls_adjusted.anderson_rubin.ci95_pp.0', 'stress_regimes.weak_instrument_5pp_boost.estimates.twosls_adjusted.anderson_rubin.ci95_pp.1', decimals=2, signed=True, suffix=' pp')})."
                        if CLEAN_VERIFY_IV_JSON.exists() and "weak_instrument_5pp_boost" in _load_json_dict(CLEAN_VERIFY_IV_JSON).get("stress_regimes", {})
                        else (
                            " und zeigen im Schwach-Instrument-Stresstest erwartungsgemäß die asymmetrische Unsicherheitsaufweitung (`Wald-IV AR`: "
                            f"{_ci_pair(CLEAN_VERIFY_IV_JSON, 'stress_regimes.weak_instrument.estimates.wald_iv.anderson_rubin.ci95_pp.0', 'stress_regimes.weak_instrument.estimates.wald_iv.anderson_rubin.ci95_pp.1', decimals=2, signed=True, suffix=' pp')}, "
                            f"$p_{{\\text{{AR}}}}(\\beta=0) = $ {_pv(CLEAN_VERIFY_IV_JSON, 'stress_regimes.weak_instrument.estimates.wald_iv.anderson_rubin.ar_p_value_beta0', decimals=3)}; `2SLS AR`: "
                            f"{_ci_pair(CLEAN_VERIFY_IV_JSON, 'stress_regimes.weak_instrument.estimates.twosls_adjusted.anderson_rubin.ci95_pp.0', 'stress_regimes.weak_instrument.estimates.twosls_adjusted.anderson_rubin.ci95_pp.1', decimals=2, signed=True, suffix=' pp')})."
                            if CLEAN_VERIFY_IV_JSON.exists() and "weak_instrument" in _load_json_dict(CLEAN_VERIFY_IV_JSON).get("stress_regimes", {})
                            else "."
                        )
                    )
                    if CLEAN_VERIFY_DIFF_JSON.exists()
                    else ""
                )
                + "\n"
            )
        sec_23_fals_iv += (
            "\n### 2.4 Encouragement-Design / Instrumentvariablen-Brücke (`Z -> A -> Y` auf `SUP10`, `AP 7.2` & `AP 11.2`)\n\n"
            f"Um zu zeigen, wie sich selbst der unbeobachtet konfundierte Kanal `psychosozial` (`SUP10` in Sem. 1, Endpunkt `y_noncompletion_h16`) **ohne `oracle`-Variablen** identifizieren lässt, vergibt das Encouragement-Design zufällige Beratungseinladungen $Z_i \\in \\{{0, 1\\}}$ (Complier-Anteil {_pv(IV_JSON, f'{iv_rk}.ground_truth.strata_shares_pct.compliers', decimals=2, suffix=' %')}, Defier-Anteil {_pv(IV_JSON, f'{iv_rk}.ground_truth.strata_shares_pct.defiers', decimals=2, suffix=' %')}, First-Stage-$F = $ {_pv(IV_JSON, f'{iv_rk}.estimates.first_stage_f_stat', decimals=1)}, wahrer Teilnahme-LATE auf `N = 50.000`: {_pv(IV_JSON, f'{iv_rk}.ground_truth.{iv_lk}', decimals=2, signed=True, suffix=' pp', bold=True)} bzw. Multi-Seed-Mittel über $R = $ {iv_r_cnt} Seeds: {_pv(IV_JSON, f'{iv_mk}.estimators.wald_iv.mean_true_complier_late_pp', decimals=2, signed=True, suffix=' pp')}):\n\n"
            + render_markdown_table(
                [
                    "Schätzer (nur beobachtbare Daten, Endpunkt `y_noncompletion_h16`)",
                    "Exakter LATE-Match?",
                    "Schätzwert (`N = 50.000`)",
                    f"Ø Schätzwert ($R = $ {iv_r_cnt})",
                    "Bias / Ref.-Abstand",
                    "95%-KI-Coverage `[Clopper-Pearson]`",
                ],
                iv_rows,
                alignments=["left", "center", "right", "right", "right", "right"],
            )
            + "\n"
            + iv_stress_note
        )

    if MECH_V51_JSON.exists():
        m_rows: List[List[str]] = []
        for m_key, m_label in [
            ("M0_baseline_exogenous_walk", "`M0`: Exogener Random Walk (DGP-V5.1-Basis, `feedback = 0,0`, `drift = 0,05`)"),
            ("M1_grade_feedback_only", "`M1`: Aktivierte Noten-Rückkopplung (`fail = -0,05`, `pass = +0,02`, `drift = 0,05`)"),
            ("M2_coupled_transcript_trace", "`M2`: Gekoppelte Leistungs-Spur (`fail = -0,06`, `pass = +0,025`, `drift = 0,015`, `gewicht_integration = 0,40`)"),
        ]:
            mk_b = f"placebo_null_multiseed_regimes.{m_key}"
            m_rows.append([
                m_label,
                _pv(MECH_V51_JSON, f"{mk_b}.fachlich.mean_dml_std_rr"),
                _pv(MECH_V51_JSON, f"{mk_b}.psychosozial.mean_dml_std_rr", bold=(m_key == "M2_coupled_transcript_trace")),
                _pv(MECH_V51_JSON, f"{mk_b}.psychosozial.mean_dml_ora_rr"),
                _pv(MECH_V51_JSON, f"{mk_b}.psychosozial.mean_dml_std_minus_ora_gap", signed=True, bold=True),
                _pv(MECH_V51_JSON, f"{mk_b}.psychosozial.dml_std_covers_1_pct", decimals=1, suffix=" %"),
            ])
        sec_23_fals_iv += (
            "\n### 2.5 Kontrollierte Mechanismus-Variation auf `psychosozial` (`AP 11.8`, $R = $ "
            + f"{_pv(MECH_V51_JSON, 'n_seeds', decimals=0)} Seeds unter scharfer Nullwirkung `S00_placebo_null`)\n\n"
            "Um zu prüfen, ob das beobachtbare Rest-Confounding auf `psychosozial` tatsächlich ursächlich aus der fehlenden Rückkopplung von Prüfungsnoten in `soziale_integration` und der exogenen Random-Walk-Drift resultiert, variiert `psychosocial_feedback_mechanism_experiment.json` gezielt diese Strukturparameter unter scharfer Nullwirkung (`wahres RR = 1,0000`<!-- @prov-const: scharfe-null -->):\n\n"
            + render_markdown_table(
                [
                    "Mechanismus-Regime (`S00_placebo_null`, `N = 20.000` je Seed)",
                    "DML `std` (`fachlich`)",
                    "DML `std` (`psychosozial`)",
                    "DML `ora` (`psychosozial`)",
                    "Lücke `std − ora` (`psych.`)",
                    "`std`-95%-KI deckt `1,0` (`psych.`)",
                ],
                m_rows,
                alignments=["left", "right", "right", "right", "right", "right"],
            )
            + "\n\n- **Empirische Mechanismus-Bestätigung:** Sobald Prüfungsnoten auf `soziale_integration` zurückwirken (`M1`) und die unbeobachtete exogene Drift zugunsten der beobachtbaren Leistungskopplung gedämpft wird (`M2`), schrumpft die `standard − oracle`-Lücke auf `psychosozial` von "
            + f"{_pv(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.m0_baseline_std_minus_ora_gap', signed=True)} über "
            + f"{_pv(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.m1_grade_feedback_std_minus_ora_gap', signed=True)} (Reduktion um "
            + f"{_pv(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.gap_reduction_m1_vs_m0_pct', decimals=1, suffix=' %')}) auf "
            + f"{_pv(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.m2_coupled_trace_std_minus_ora_gap', signed=True, bold=True)} (Reduktion um "
            + f"{_pv(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.gap_reduction_m2_vs_m0_pct', decimals=1, suffix=' %', bold=True)}), während `fachlich` bei "
            + f"{_pv(MECH_V51_JSON, 'placebo_null_multiseed_regimes.M2_coupled_transcript_trace.fachlich.mean_dml_std_rr')} nahe `1,0000`<!-- @prov-const: scharfe-null --> stabil bleibt (aktiver Kontrolllauf `S19_psych_grade_feedback` mit `N = 50.000`: Kohorten-ARR "
            + f"{_pv(MECH_V51_JSON, 'active_effect_scenario_S19_N50k.arr_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')}, `psychosozial` DML `standard` "
            + f"{_pv(MECH_V51_JSON, 'active_effect_scenario_S19_N50k.dml_std_rr.psychosozial')} vs. `oracle` "
            + f"{_pv(MECH_V51_JSON, 'active_effect_scenario_S19_N50k.dml_ora_rr.psychosozial')})."
            + (
                "\n- **Scharf-Null-Prüfung der aktualisierten neuronalen DML-/R-Learner-Module (`AP 12.2`, `neural_dml_sharp_null_audit.json`):** Über $R = $ "
                + f"{_pv(NEURAL_DML_NULL_JSON, 'n_seeds', decimals=0)} unabhängige `S00_placebo_null`-Populationen (`N = 15.000`, wahres `RR = 1,0000`<!-- @prov-const: scharfe-null -->) liegen die auf nichtlineares `HistGradientBoostingRegressor` umgestellten `oracle`-Schätzer (`dml_orthogonal_survival`) im Umfeld von `1,0000`<!-- @prov-const: scharfe-null --> und ihre 95%-Mittelwert-Intervalle enthalten die Null (`fachlich`: Mittel "
                + f"{_pv(NEURAL_DML_NULL_JSON, 'summary.keras_histgbdt_dml_oracle.fachlich.robinson_bin_rr.mean')}, 95%-KI "
                + f"{_ci_pair(NEURAL_DML_NULL_JSON, 'summary.keras_histgbdt_dml_oracle.fachlich.robinson_bin_rr.ci95_mean.0', 'summary.keras_histgbdt_dml_oracle.fachlich.robinson_bin_rr.ci95_mean.1')}, Einzel-KI-Coverage "
                + f"{_pv(NEURAL_DML_NULL_JSON, 'summary.keras_histgbdt_dml_oracle.fachlich.ci95_covers_null_1_pct', decimals=1, suffix=' %')}; `ueberfachlich`: "
                + f"{_pv(NEURAL_DML_NULL_JSON, 'summary.keras_histgbdt_dml_oracle.ueberfachlich.robinson_bin_rr.mean')}, Coverage "
                + f"{_pv(NEURAL_DML_NULL_JSON, 'summary.keras_histgbdt_dml_oracle.ueberfachlich.ci95_covers_null_1_pct', decimals=1, suffix=' %')}; `psychosozial`: "
                + f"{_pv(NEURAL_DML_NULL_JSON, 'summary.keras_histgbdt_dml_oracle.psychosozial.robinson_bin_rr.mean')}, Coverage "
                + f"{_pv(NEURAL_DML_NULL_JSON, 'summary.keras_histgbdt_dml_oracle.psychosozial.ci95_covers_null_1_pct', decimals=1, suffix=' %')}; `PyTorchDMLSurvival oracle` `fachlich`: "
                + f"{_pv(NEURAL_DML_NULL_JSON, 'summary.torch_mlp_dml_oracle.fachlich.robinson_dose_rr.mean')}, 95%-KI "
                + f"{_ci_pair(NEURAL_DML_NULL_JSON, 'summary.torch_mlp_dml_oracle.fachlich.robinson_dose_rr.ci95_mean.0', 'summary.torch_mlp_dml_oracle.fachlich.robinson_dose_rr.ci95_mean.1')}, Coverage "
                + f"{_pv(NEURAL_DML_NULL_JSON, 'summary.torch_mlp_dml_oracle.fachlich.ci95_covers_null_1_pct', decimals=1, suffix=' %')}); angesichts der Breite bei `R = 10` schließt dies große lineare Fehlspezifikationsfehler aus, ohne kleine Restabweichungen im Bereich weniger Prozentpunkte auszuschließen."
                if NEURAL_DML_NULL_JSON.exists()
                else ""
            )
            + (
                "\n- **Sensitivitäts- & Äquivalenzschranken zwischen 64-Bit-`SplitMix64`- und 32-Bit-`CRC32`-Prüfungsrauschen (`AP 12.5`, `exam_noise_splitmix64_audit.json`):** Da beide Modi auf derselben Startkohorte unabhängige Realisierungen aller Prüfungsrausch-Ziehungen erzeugen, streut ihre Differenz mit der endlichen Monte-Carlo-Stichprobe. Über $R = $ "
                + f"{_pv(SPLITMIX64_AUDIT_JSON, 'n_seeds', decimals=0)} Populationen (`N = 20.000`) schließen die 95%-Mittelwert-Intervalle von `splitmix64 − crc32_v51` die Null ein, sind aber als **Größenordnungsschranke** und nicht als Nachweis exakter Gleichheit zu lesen (`ARR Welt A vs. B`: "
                + f"{_pv(SPLITMIX64_AUDIT_JSON, 'structural_metrics_comparison.arr_A_vs_B_pp.splitmix64.mean', decimals=2, suffix=' pp')} vs. "
                + f"{_pv(SPLITMIX64_AUDIT_JSON, 'structural_metrics_comparison.arr_A_vs_B_pp.crc32_v51.mean', decimals=2, suffix=' pp')}, Punktabstand $\\Delta = $ "
                + f"{_pv(SPLITMIX64_AUDIT_JSON, 'structural_metrics_comparison.arr_A_vs_B_pp.delta_splitmix64_minus_crc32.mean', decimals=2, signed=True, suffix=' pp')}, 95%-KI "
                + f"{_ci_pair(SPLITMIX64_AUDIT_JSON, 'structural_metrics_comparison.arr_A_vs_B_pp.delta_splitmix64_minus_crc32.ci95_mean.0', 'structural_metrics_comparison.arr_A_vs_B_pp.delta_splitmix64_minus_crc32.ci95_mean.1', decimals=2, signed=True, suffix=' pp')}; `Always-Dropouts` $\\Delta T$: "
                + f"{_pv(SPLITMIX64_AUDIT_JSON, 'structural_metrics_comparison.always_dropouts_delta_dur_sem.splitmix64.mean', decimals=4, signed=True, suffix=' Sem.')} vs. "
                + f"{_pv(SPLITMIX64_AUDIT_JSON, 'structural_metrics_comparison.always_dropouts_delta_dur_sem.crc32_v51.mean', decimals=4, signed=True, suffix=' Sem.')}; `2-Var.-Regel` bei `10 %`: $\\Delta = $ "
                + f"{_pv(SPLITMIX64_AUDIT_JSON, 'policy_10pct_prevented_per_1000_comparison.admin_rule_2var.delta_splitmix64_minus_crc32.mean', decimals=2, signed=True)} pro `1.000`, 95%-KI "
                + f"{_ci_pair(SPLITMIX64_AUDIT_JSON, 'policy_10pct_prevented_per_1000_comparison.admin_rule_2var.delta_splitmix64_minus_crc32.ci95_mean.0', 'policy_10pct_prevented_per_1000_comparison.admin_rule_2var.delta_splitmix64_minus_crc32.ci95_mean.1', decimals=2, signed=True)}); qualitative Befunde und Policy-Rangfolgen bleiben unverändert."
                if SPLITMIX64_AUDIT_JSON.exists()
                else ""
            )
            + "\n"
        )

    sec_15_fairness = ""
    if FAIRNESS_JSON.exists():
        fair_rows: List[List[str]] = []
        for g_key, g_lbl in (
            ("erstakademiker", "Erstakademiker (`1`) vs. Akademikerhaus (`0`)"),
            ("migrationshintergrund", "Migrationshintergrund (`1`) vs. ohne (`0`)"),
        ):
            for p_key, p_lbl in (
                ("admin_rule_2var", "2-Variablen-Regel (ohne geschützte Merkmale)"),
                ("ml_risk_score", "ML-Risiko (`standard`)"),
                ("ml_risk_score_blind", "ML-Risiko (ohne geschützte Merkmale)"),
                ("dr_aipw_cate", "DR-AIPW Uplift (`standard`)"),
                ("dr_aipw_cate_blind", "DR-AIPW Uplift (ohne geschützte Merkmale)"),
                ("pilot_regime_cate", "50/50-Pilot-Regime (`standard`)"),
            ):
                fp = f"regimes.headcount_10pct.{p_key}.{g_key}"
                fair_rows.append([
                    g_lbl if p_key == "admin_rule_2var" else "",
                    p_lbl,
                    _pv(FAIRNESS_JSON, f"{fp}.group_0.offer_rate_pct.mean", decimals=1, suffix=" %"),
                    _pv(FAIRNESS_JSON, f"{fp}.group_1.offer_rate_pct.mean", decimals=1, suffix=" %"),
                    _pv(FAIRNESS_JSON, f"{fp}.parity_offer_diff_g1_minus_g0_pp.mean", decimals=2, signed=True, suffix=" pp"),
                    _pv(FAIRNESS_JSON, f"{fp}.group_0.prevented_per_1000_in_group.mean", decimals=1),
                    _pv(FAIRNESS_JSON, f"{fp}.group_1.prevented_per_1000_in_group.mean", decimals=1),
                ])
        tbl_fair = render_markdown_table(
            [
                "Subgruppen-Achse",
                "Vergabestrategie (`10 %` Kopfzahl, $R = 20$)",
                "Angebotsquote `0`",
                "Angebotsquote `1`",
                "$\\Delta$ Parität (`1 − 0`)",
                "Verh./`1.000` (`0`)",
                "Verh./`1.000` (`1`)",
            ],
            fair_rows,
            alignments=["left", "left", "right", "right", "right", "right", "right"],
        )
        sec_15_fairness = (
            "\n### 1.5 Allokations-Fairness-Audit nach Erstakademiker- und Migrationsstatus (`AP 20.12`, $R = $ "
            + _pv(FAIRNESS_JSON, "n_seeds", decimals=0)
            + " Seeds)\n\n"
            + "Ergänzend zur Gesamtwirksamkeit prüft `outputs/fairness_allocation_v51/metrics/fairness_allocation_summary.json`, wie sich knappe Förderangebote (`10 %` und `20 %` Kopfzahl sowie `10 %` Stundenbudget) auf Erstakademikerinnen/Erstakademiker (Baseline-Nicht-Abschluss `Welt B_t2`: "
            + _pv(FAIRNESS_JSON, "baseline_by_group.erstakademiker.group_1.baseline_noncomp_B_t2_pct.mean", decimals=2, suffix=" %")
            + " vs. "
            + _pv(FAIRNESS_JSON, "baseline_by_group.erstakademiker.group_0.baseline_noncomp_B_t2_pct.mean", decimals=2, suffix=" %")
            + ") und Studierende mit Migrationshintergrund ("
            + _pv(FAIRNESS_JSON, "baseline_by_group.migrationshintergrund.group_1.baseline_noncomp_B_t2_pct.mean", decimals=2, suffix=" %")
            + " vs. "
            + _pv(FAIRNESS_JSON, "baseline_by_group.migrationshintergrund.group_0.baseline_noncomp_B_t2_pct.mean", decimals=2, suffix=" %")
            + ") verteilen — einschließlich eines direkten Vergleichs mit **geschützte-Merkmale-blinden Modellen** (ohne `erstakademiker` und `migrationshintergrund` im Training):\n\n"
            + tbl_fair
            + "\n\n"
            + "- **Risiko- vs. Uplift-Verteilung auf Erstakademiker & Effekt blinder Features:** Obwohl Erstakademiker in `Welt B_t2` nach Semester 2 einen höheren wahren Vollzugangsnutzen aufweisen ("
            + _pv(FAIRNESS_JSON, "baseline_by_group.erstakademiker.group_1.true_full_access_gain_per_1000.mean", decimals=1)
            + " vs. "
            + _pv(FAIRNESS_JSON, "baseline_by_group.erstakademiker.group_0.true_full_access_gain_per_1000.mean", decimals=1)
            + " Verhinderte / `1.000`), vergibt reines `ML-Risiko` ihnen weniger Plätze ("
            + _pv(FAIRNESS_JSON, "regimes.headcount_10pct.ml_risk_score.erstakademiker.parity_offer_diff_g1_minus_g0_pp.mean", decimals=2, signed=True, suffix=" pp")
            + "; ohne geschützte Merkmale: "
            + _pv(FAIRNESS_JSON, "regimes.headcount_10pct.ml_risk_score_blind.erstakademiker.parity_offer_diff_g1_minus_g0_pp.mean", decimals=2, signed=True, suffix=" pp")
            + "). Uplift-Verfahren verschieben Angebote dagegen stärker in die besser ansprechende Erstakademiker-Gruppe (`DR-AIPW`: "
            + _pv(FAIRNESS_JSON, "regimes.headcount_10pct.dr_aipw_cate.erstakademiker.parity_offer_diff_g1_minus_g0_pp.mean", decimals=2, signed=True, suffix=" pp")
            + ", blind "
            + _pv(FAIRNESS_JSON, "regimes.headcount_10pct.dr_aipw_cate_blind.erstakademiker.parity_offer_diff_g1_minus_g0_pp.mean", decimals=2, signed=True, suffix=" pp")
            + "; `50/50-Pilot`: "
            + _pv(FAIRNESS_JSON, "regimes.headcount_10pct.pilot_regime_cate.erstakademiker.parity_offer_diff_g1_minus_g0_pp.mean", decimals=2, signed=True, suffix=" pp")
            + "). Nach `migrationshintergrund` bleiben alle Strategien innerhalb von `±0,2 pp` der demografischen Parität.\n"
        )

    sec_16_crowding = ""
    if CROWDING_JSON.exists():
        pa_rows: List[List[str]] = []
        for fk, flbl in (
            ("eff_100pct", "`f = 1,00` (Basislinie)"),
            ("eff_080pct", "`f = 0,80`"),
            ("eff_065pct", "`f = 0,65`"),
            ("eff_050pct", "`f = 0,50` (halbiert)"),
            ("eff_035pct", "`f = 0,35`"),
            ("eff_020pct", "`f = 0,20` (stark gedämpft)"),
        ):
            pbase = f"direct_efficacy_decay.{fk}"
            b10 = f"{pbase}.budget_10pct"
            pa_rows.append([
                flbl,
                _pv(CROWDING_JSON, f"{pbase}.full_access_prevented_per_1000.mean", decimals=2),
                _pv(CROWDING_JSON, f"{pbase}.full_access_harmed_per_1000.mean", decimals=2, bold=(fk == "eff_020pct")),
                _pv(CROWDING_JSON, f"{b10}.strategies.admin_rule_2var.prevented_per_1000.mean", decimals=2),
                _pv(CROWDING_JSON, f"{b10}.strategies.ml_risk_score.prevented_per_1000.mean", decimals=2),
                _pv(CROWDING_JSON, f"{b10}.strategies.dr_aipw_cate.prevented_per_1000.mean", decimals=2),
                _pv(CROWDING_JSON, f"{b10}.strategies.pilot_regime_cate.prevented_per_1000.mean", decimals=2),
                f"{_pv(CROWDING_JSON, f'{b10}.paired_deltas.dr_minus_admin.mean', decimals=2, signed=True, bold=True)} {_ci_pair(CROWDING_JSON, f'{b10}.paired_deltas.dr_minus_admin.ci95_mean.0', f'{b10}.paired_deltas.dr_minus_admin.ci95_mean.1', decimals=2, signed=True)}",
            ])
        tbl_crowd_a = render_markdown_table(
            [
                "Wirkungsfaktor (`Teil A`, ohne Interpolation)",
                "Vollzugang (`/ 1.000`)",
                "Geschädigte `Hurt` (`/ 1.000`)",
                "2-Var.-Regel (`10 %`)",
                "ML-Risiko (`10 %`)",
                "DR-AIPW (`10 %`)",
                "50/50-Pilot (`10 %`)",
                "$\\Delta$ `DR − 2-Var.` (`10 %`, `95 %-KI`)",
            ],
            pa_rows,
            alignments=["left", "right", "right", "right", "right", "right", "right", "right"],
        )

        pb_rows: List[List[str]] = []
        for gk, glbl in (
            ("gamma_0_0", "`γ = 0,0` (ohne Überfüllung)"),
            ("gamma_0_5", "`γ = 0,5` (moderat)"),
            ("gamma_1_0", "`γ = 1,0` (stark)"),
            ("gamma_2_0", "`γ = 2,0` (extrem*)"),
        ):
            for bk, blbl in (
                ("budget_5pct", "`5 %`"),
                ("budget_10pct", "`10 %`"),
                ("budget_15pct", "`15 %`"),
                ("budget_20pct", "`20 %`"),
            ):
                pbb = f"endogenous_load_crowding.{gk}.{bk}"
                pb_rows.append([
                    glbl if bk == "budget_5pct" else "",
                    blbl,
                    _pv(CROWDING_JSON, f"{pbb}.strategies.admin_rule_2var.prevented_per_1000.mean", decimals=2),
                    _pv(CROWDING_JSON, f"{pbb}.strategies.dr_aipw_cate.prevented_per_1000.mean", decimals=2, bold=(gk == "gamma_1_0" and bk == "budget_15pct")),
                    _pv(CROWDING_JSON, f"{pbb}.strategies.pilot_regime_cate.prevented_per_1000.mean", decimals=2, bold=(gk == "gamma_1_0" and bk == "budget_5pct")),
                    f"{_pv(CROWDING_JSON, f'{pbb}.strategies.dr_aipw_cate.utilization_ratio_u.mean', decimals=2)} / {_pv(CROWDING_JSON, f'{pbb}.strategies.admin_rule_2var.utilization_ratio_u.mean', decimals=2)}",
                    f"{_pv(CROWDING_JSON, f'{pbb}.strategies.dr_aipw_cate.effective_efficacy_f.mean', decimals=2)} / {_pv(CROWDING_JSON, f'{pbb}.strategies.admin_rule_2var.effective_efficacy_f.mean', decimals=2)}",
                    f"{_pv(CROWDING_JSON, f'{pbb}.paired_deltas.dr_minus_admin.mean', decimals=2, signed=True, bold=(gk in ('gamma_0_5', 'gamma_1_0') and bk == 'budget_15pct'))} {_ci_pair(CROWDING_JSON, f'{pbb}.paired_deltas.dr_minus_admin.ci95_mean.0', f'{pbb}.paired_deltas.dr_minus_admin.ci95_mean.1', decimals=2, signed=True)}",
                ])
        tbl_crowd_b = render_markdown_table(
            [
                "Überfüllungs-Stärke (`Teil B`)",
                "Budget",
                "2-Var.-Regel",
                "DR-AIPW",
                "50/50-Pilot",
                "Auslastung $u$ (`DR / 2-Var.`)",
                "Eff. $f$ (`DR / 2-Var.`)",
                "$\\Delta$ `DR − 2-Var.` (`95 %-KI`)",
            ],
            pb_rows,
            alignments=["left", "center", "right", "right", "right", "right", "right", "right"],
        )

        sec_16_crowding = (
            "\n### 1.6 Kapazitätsabhängige Förderwirkung & Überfüllungs-Stresstest (`AP 21.9`, $R = $ "
            + _pv(CROWDING_JSON, "n_seeds", decimals=0)
            + " Seeds auf `PythonLXC`)\n\n"
            + "![Kapazitätsabhängige Förderwirkung und endogene Überfüllung](../assets/capacity_crowding_v51.svg)\n\n"
            + "Um die Basisannahme kapazitätsunabhängiger Förderwirkung gezielt zu prüfen, variiert `outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json` über $R = $ "
            + _pv(CROWDING_JSON, "n_seeds", decimals=0)
            + " unabhängige Kohorten à $N = $ "
            + _pv(CROWDING_JSON, "n_students_per_seed", decimals=0, thousand_sep=False)
            + " Studierenden den Wirkungsfaktor `crowding_efficacy_factor` nach Semester 2 (bei unveränderten studentischen Zeitkosten und identischer Vorgeschichte in Semester 1–2): **Teil A** wertet sechs Stufen direkt ohne Interpolation aus; **Teil B** koppelt die effektive Wirksamkeit endogen an die realisierten Beratungsstunden $H_{\\text{real}}$ jeder Strategie relativ zur prospektiven `10 %`-Stunden-Referenzkapazität $C_{\\text{ref}}$ ($u = H_{\\text{real}} / C_{\\text{ref}}$, $f(u) = 1 / (1 + \\gamma \\cdot \\max(0, u - 1))$).\n\n"
            + "**Teil A — Gleichmäßige Wirkungsdämpfung (`f = 1,00 -> 0,20`, Endpunkt `y_noncompletion_h16`, verhinderte Nicht-Abschlüsse / `1.000` Berechtigte):**\n\n"
            + tbl_crowd_a
            + "\n\n**Teil B — Endogene Auslastungs-Überfüllung je Strategie (`f(u)` relativ zu `10 %`-Stundenäquivalent):**\n\n"
            + tbl_crowd_b
            + "\n\n"
            + "- **Gleichmäßige Dämpfung (`Teil A`) — Rangstabilität bei steigenden Zeitüberlastungs-Schäden:** Sinkt die Förderwirksamkeit von `f = 1,00` auf `f = 0,20` bei unveränderten Wochenstunden der Studierenden, fällt der Vollzugangs-Nettoeffekt von "
            + _pv(CROWDING_JSON, "direct_efficacy_decay.eff_100pct.full_access_prevented_per_1000.mean", decimals=2)
            + " auf "
            + _pv(CROWDING_JSON, "direct_efficacy_decay.eff_020pct.full_access_prevented_per_1000.mean", decimals=2)
            + " verhinderte Nicht-Abschlüsse pro `1.000` Berechtigte, während die Zahl durch Zeitüberlastung Geschädigter (`Hurt`) von "
            + _pv(CROWDING_JSON, "direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.mean", decimals=2)
            + " "
            + _ci_pair(CROWDING_JSON, "direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.ci95_mean.0", "direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.ci95_mean.1", decimals=2)
            + " auf "
            + _pv(CROWDING_JSON, "direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.mean", decimals=2, bold=True)
            + " "
            + _ci_pair(CROWDING_JSON, "direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.ci95_mean.0", "direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.ci95_mean.1", decimals=2)
            + " pro `1.000` ansteigt. Bei festem `f` bleibt die Rangfolge am `10 %`-Kontingent dennoch bis `f = 0,20` erhalten (`Δ(DR − 2-Var.)` = "
            + _pv(CROWDING_JSON, "direct_efficacy_decay.eff_100pct.budget_10pct.paired_deltas.dr_minus_admin.mean", decimals=2, signed=True)
            + " "
            + _ci_pair(CROWDING_JSON, "direct_efficacy_decay.eff_100pct.budget_10pct.paired_deltas.dr_minus_admin.ci95_mean.0", "direct_efficacy_decay.eff_100pct.budget_10pct.paired_deltas.dr_minus_admin.ci95_mean.1", decimals=2, signed=True)
            + " bei `f = 1,00` bis "
            + _pv(CROWDING_JSON, "direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.mean", decimals=2, signed=True)
            + " "
            + _ci_pair(CROWDING_JSON, "direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.ci95_mean.0", "direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.ci95_mean.1", decimals=2, signed=True)
            + " bei `f = 0,20`).\n"
            + "- **Endogene Auslastungs-Überfüllung (`Teil B`) — nicht-monotone Budgetkurve & Stundenlast-Vorteil für `DR-AIPW`:** Weil gezielte Strategien überdurchschnittlich beratungsintensive Studierende auswählen, übersteigt ihre Auslastung bereits am `10 %`-Kopfzahlkontingent die `10 %`-Kohortendurchschnittskapazität (`u` ≈ "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_10pct.strategies.dr_aipw_cate.utilization_ratio_u.mean", decimals=2)
            + " für `DR-AIPW` vs. "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_10pct.strategies.admin_rule_2var.utilization_ratio_u.mean", decimals=2)
            + " für `2-Var.-Regel` und "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_10pct.strategies.pilot_regime_cate.utilization_ratio_u.mean", decimals=2)
            + " für `50/50-Pilot`). Unter `γ = 1,0` entstehen zwei emergente Effekte: (1) Eine Ausweitung der Angebotszahl kann die Gesamtzahl geretteter Abschlüsse senken — `50/50-Pilot` erreicht sein Maximum bereits bei `5 %` mit "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.mean", decimals=2, bold=True)
            + " "
            + _ci_pair(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.ci95_mean.0", "endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.ci95_mean.1", decimals=2)
            + " und fällt bei `20 %` auf "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.mean", decimals=2)
            + " "
            + _ci_pair(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.ci95_mean.0", "endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.ci95_mean.1", decimals=2)
            + " pro `1.000`. (2) Weil `DR-AIPW` bei `15 %` eine geringere Stundenlast erzeugt ($u = $ "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_15pct.strategies.dr_aipw_cate.utilization_ratio_u.mean", decimals=2)
            + " vs. "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_15pct.strategies.admin_rule_2var.utilization_ratio_u.mean", decimals=2)
            + " bei `2-Var.-Regel`), bleibt seine effektive Qualität höher (`f = ` "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_15pct.strategies.dr_aipw_cate.effective_efficacy_f.mean", decimals=2)
            + " vs. "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_15pct.strategies.admin_rule_2var.effective_efficacy_f.mean", decimals=2)
            + "): Die Differenz `Δ(DR − 2-Var.)` steigt bei `15 %` von "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_0_0.budget_15pct.paired_deltas.dr_minus_admin.mean", decimals=2, signed=True)
            + " "
            + _ci_pair(CROWDING_JSON, "endogenous_load_crowding.gamma_0_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0", "endogenous_load_crowding.gamma_0_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1", decimals=2, signed=True)
            + " (`γ = 0,0`) auf "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.mean", decimals=2, signed=True)
            + " "
            + _ci_pair(CROWDING_JSON, "endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0", "endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1", decimals=2, signed=True)
            + " (`γ = 0,5`) und "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean", decimals=2, signed=True, bold=True)
            + " "
            + _ci_pair(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0", "endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1", decimals=2, signed=True)
            + " (`γ = 1,0`) — und der `20 %`-Nachteil von `DR-AIPW` ("
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_0_0.budget_20pct.paired_deltas.dr_minus_admin.mean", decimals=2, signed=True)
            + " "
            + _ci_pair(CROWDING_JSON, "endogenous_load_crowding.gamma_0_0.budget_20pct.paired_deltas.dr_minus_admin.ci95_mean.0", "endogenous_load_crowding.gamma_0_0.budget_20pct.paired_deltas.dr_minus_admin.ci95_mean.1", decimals=2, signed=True)
            + " bei `γ = 0,0`) verschwindet unter `γ = 1,0` ("
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.mean", decimals=2, signed=True)
            + " "
            + _ci_pair(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.ci95_mean.0", "endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.ci95_mean.1", decimals=2, signed=True)
            + ").\n"
            + "- **Transparenter Hinweis zur unteren Rastergrenze (`γ = 2,0*`):** Für `γ = 0,5` und `γ = 1,0` liegen sämtliche realisierten Wirkungsfaktoren $f(u)$ innerhalb des direkt simulierten Rasters `[0,20; 1,00]`. Nur unter dem Extremwert `γ = 2,0` fällt $f(u)$ bei `15–20 %` Budget unter `0,20` ("
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_2_0.budget_20pct.strategies.admin_rule_2var.effective_efficacy_f.mean", decimals=2)
            + " bis "
            + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_2_0.budget_20pct.strategies.dr_aipw_cate.effective_efficacy_f.mean", decimals=2)
            + ") und wird am unteren Stützpunkt `f = 0,20` gekappt, was den leichten rechnerischen Wiederanstieg zwischen `15 %` und `20 %` erklärt.\n\n"
            + (render_manifest_footer(CROWDING_MANIFEST, project_root=PROJECT_ROOT) + "\n" if CROWDING_MANIFEST.exists() else "")
        )

    sec_17_ope = ""
    if OPE_JSON.exists():
        ope_rows: List[List[str]] = []
        for bk, blbl in (("budget_10pct", "`10 %`"), ("budget_20pct", "`20 %`")):
            for pk, plbl in (
                ("admin_rule_2var", "2-Variablen-Regel"),
                ("ml_risk_score", "ML-Risikoscore"),
                ("t_learner_cate", "T-Learner Uplift"),
                ("dr_aipw_cate", "**DR-AIPW Uplift**"),
                ("pilot_regime_cate", "**50/50-Pilot-Regime**"),
            ):
                pbase = f"budgets.{bk}.policies.{pk}"
                ope_rows.append([
                    blbl if pk == "admin_rule_2var" else "",
                    plbl,
                    _pv(OPE_JSON, f"{pbase}.true_prevented_per_1000.mean", decimals=2, bold=(pk in ("dr_aipw_cate", "pilot_regime_cate"))),
                    f"{_pv(OPE_JSON, f'{pbase}.observational_world_A_ope.dr_ope.mean_est', decimals=2)} (Cov. {_pv(OPE_JSON, f'{pbase}.observational_world_A_ope.dr_ope.coverage_95_pct', decimals=0, suffix=' %')})",
                    f"{_pv(OPE_JSON, f'{pbase}.pilot_50_50_ope.ipw.mean_est', decimals=2)} (SE {_pv(OPE_JSON, f'{pbase}.pilot_50_50_ope.ipw.mean_se', decimals=2)})",
                    f"{_pv(OPE_JSON, f'{pbase}.pilot_50_50_ope.dr_ope.mean_est', decimals=2, bold=(pk in ('dr_aipw_cate', 'pilot_regime_cate')))} (SE {_pv(OPE_JSON, f'{pbase}.pilot_50_50_ope.dr_ope.mean_se', decimals=2)})",
                    _pv(OPE_JSON, f"{pbase}.pilot_50_50_ope.dr_ope.coverage_95_pct", decimals=0, suffix=" %"),
                    _pv(OPE_JSON, f"{pbase}.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct", decimals=1, suffix=" %", bold=(pk == "dr_aipw_cate")),
                ])
        tbl_ope = render_markdown_table(
            [
                "Budget",
                "Ziel-Policy ($R = 20$)",
                "Wahr (`/ 1.000`)",
                "Beob. `DR-OPE` (`Welt A`)",
                "Pilot `IPW` (`Ø / SE`)",
                "Pilot `DR-OPE` (`Ø / SE`)",
                "Pilot `DR` 95%-Cov.",
                "Var.-Red. `DR` vs. `IPW`",
            ],
            ope_rows,
            alignments=["center", "left", "right", "right", "right", "right", "right", "right"],
        )
        sec_17_ope = (
            "\n### 1.7 Politikbewertung ohne Parallelwelten: Off-Policy Evaluation (`OPE`, `AP 22.6`, $R = $ "
            + _pv(OPE_JSON, "n_seeds", decimals=0)
            + " Seeds)\n\n"
            + (
                "![Off-Policy Evaluation ohne Parallelwelten: Beobachtungs-OPE vs. 50/50-Pilot-OPE](../assets/off_policy_evaluation_v51.svg)\n\n"
                if (PROJECT_ROOT / "docs" / "assets" / "off_policy_evaluation_v51.svg").exists()
                else ""
            )
            + "In realen Hochschulen stehen keine synchronisierten Parallelwelten zur Verfügung — pro Person wird exakt **ein** Ausgang beobachtet. `outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json` prüft über $R = $ "
            + _pv(OPE_JSON, "n_seeds", decimals=0)
            + " unabhängige Kohorten (Ø $N_{\\text{eval}} = $ "
            + _pv(OPE_JSON, "mean_n_eval_eligible", decimals=0, thousand_sep=False)
            + " aktive Teststudierende nach Semester 2), ob gängige Off-Policy-Schätzer (`IPW`, `SNIPS`, `Direct Method`, `Cross-Fitted DR-OPE`) den wahren Policy-Wert aus (a) rein konfundierten Beobachtungsdaten (`Welt A`, geschätzte Propensity) oder (b) einem realistischen `50/50`-Evaluationspiloten (bekannte Zugangs-Propensity `0,5`, ein beobachteter Ausgang pro Person) rekonstruieren können:\n\n"
            + tbl_ope
            + "\n\n"
            + "- **Beobachtungs-OPE (`Welt A`) verfehlt den wahren Policy-Wert systematisch:** Weil Beobachtungsdaten an die 1-Semester-Teilnahme mit Krisen-Selbstselektion gekoppelt sind, weicht `Beob. DR-OPE` bei `10 %` Kontingent stark von der Wahrheit ab (`DR-AIPW`: "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.mean_est", decimals=2)
            + " statt wahr "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.mean", decimals=2)
            + ", Bias "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.bias", decimals=2, signed=True)
            + ", 95%-Überdeckung "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.coverage_95_pct", decimals=1, suffix=" %")
            + "; gepaarter Kontrast `Δ(DR − 2-Var.)`: geschätzt "
            + _pv(OPE_JSON, "budgets.budget_10pct.paired_dr_minus_admin.observational_world_A_ope.dr_ope.mean_est_delta", decimals=2, signed=True)
            + " vs. wahr "
            + _pv(OPE_JSON, "budgets.budget_10pct.paired_dr_minus_admin.true_delta.mean", decimals=2, signed=True)
            + ").\n"
            + "- **Randomisierter `50/50`-Evaluationspilot macht `DR-OPE` unverzerrt und deutlich präziser als `IPW`:** Mit nur einem beobachteten Ausgang je Person trifft `Pilot DR-OPE` bei `10 %` Budget den wahren Wert aller fünf Strategien praktisch verzerrungsfrei (`DR-AIPW`: "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.mean_est", decimals=2, bold=True)
            + ", Bias "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.bias", decimals=2, signed=True)
            + ", 95%-Überdeckung "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.coverage_95_pct", decimals=1, suffix=" %")
            + "; `2-Var.-Regel`: "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.admin_rule_2var.pilot_50_50_ope.dr_ope.mean_est", decimals=2)
            + " vs. wahr "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.admin_rule_2var.true_prevented_per_1000.mean", decimals=2)
            + "), reduziert die Schätzvarianz gegenüber reinem `IPW` durch Cross-Fitted-Outcome-Kontrollvariablen um "
            + _pv(OPE_JSON, "budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct", decimals=1, suffix=" %", bold=True)
            + " (`10 %`) bzw. "
            + _pv(OPE_JSON, "budgets.budget_20pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct", decimals=1, suffix=" %", bold=True)
            + " (`20 %`) und erkennt die Policy-Rangordnung mit mittlerem Spearman-$\\rho = $ "
            + _pv(OPE_JSON, "budgets.budget_10pct.ranking.pilot_50_50_ope.dr_ope.mean_spearman_rho", decimals=3)
            + " (gegenüber "
            + _pv(OPE_JSON, "budgets.budget_10pct.ranking.observational_world_A_ope.dr_ope.mean_spearman_rho", decimals=3)
            + " im Beobachtungs-OPE; gepaarte Vorzeichen-Trefferquote für `Δ(DR − 2-Var.)`: "
            + _pv(OPE_JSON, "budgets.budget_10pct.paired_dr_minus_admin.pilot_50_50_ope.dr_ope.sign_agreement_pct", decimals=0, suffix=" %")
            + " bei `10 %` und "
            + _pv(OPE_JSON, "budgets.budget_20pct.paired_dr_minus_admin.pilot_50_50_ope.dr_ope.sign_agreement_pct", decimals=0, suffix=" %")
            + " bei `20 %`).\n\n"
            + (render_manifest_footer(OPE_MANIFEST, project_root=PROJECT_ROOT) + "\n" if OPE_MANIFEST.exists() else "")
        )

    sec_26_evalues_gformula = ""
    if EVALUES_JSON.exists() or GFORMULA_JSON.exists():
        parts_26 = ["\n### 2.6 E-Value-Sensitivitätsanalyse (`psychosozial`) & Parametrische 16-Semester-g-Formula (`AP 20.11` & `AP 20.13`)\n"]
        if EVALUES_JSON.exists():
            ev_rows = [
                [
                    "Fachliche Tutorien (`30 h`)",
                    _pv(EVALUES_JSON, "observed_evalues.S01_multiseed_R50.dml_robinson_bin_std.fachlich.rr"),
                    _pv(EVALUES_JSON, "observed_evalues.S01_multiseed_R50.dml_robinson_bin_std.fachlich.evalue_point", decimals=2),
                    _pv(EVALUES_JSON, "observed_evalues.S01_multiseed_R50.dml_robinson_bin_std.fachlich.evalue_ci_bound", decimals=2),
                    _pv(EVALUES_JSON, "true_simulator_confounding.contrast_channels_given_X_std.fachlich_erwartete_note_gt_3_5.rr_u_to_exposure_given_X", decimals=2),
                    _pv(EVALUES_JSON, "true_simulator_confounding.contrast_channels_given_X_std.fachlich_erwartete_note_gt_3_5.rr_u_to_dropout_given_XA", decimals=2),
                    _pv(EVALUES_JSON, "true_simulator_confounding.contrast_channels_given_X_std.fachlich_erwartete_note_gt_3_5.ding_vanderweele_bounding_factor"),
                ],
                [
                    "Überfachliches Coaching (`10 h`)",
                    _pv(EVALUES_JSON, "observed_evalues.S01_multiseed_R50.dml_robinson_bin_std.ueberfachlich.rr"),
                    _pv(EVALUES_JSON, "observed_evalues.S01_multiseed_R50.dml_robinson_bin_std.ueberfachlich.evalue_point", decimals=2),
                    _pv(EVALUES_JSON, "observed_evalues.S01_multiseed_R50.dml_robinson_bin_std.ueberfachlich.evalue_ci_bound", decimals=2),
                    _pv(EVALUES_JSON, "true_simulator_confounding.contrast_channels_given_X_std.ueberfachlich_motivation_lt_0_35.rr_u_to_exposure_given_X", decimals=2),
                    _pv(EVALUES_JSON, "true_simulator_confounding.contrast_channels_given_X_std.ueberfachlich_motivation_lt_0_35.rr_u_to_dropout_given_XA", decimals=2),
                    _pv(EVALUES_JSON, "true_simulator_confounding.contrast_channels_given_X_std.ueberfachlich_motivation_lt_0_35.ding_vanderweele_bounding_factor"),
                ],
                [
                    "**Psychosoziale Beratung (`5–15 h`)**",
                    _pv(EVALUES_JSON, "observed_evalues.S01_multiseed_R50.dml_robinson_bin_std.psychosozial.rr", bold=True),
                    _pv(EVALUES_JSON, "observed_evalues.S01_multiseed_R50.dml_robinson_bin_std.psychosozial.evalue_point", decimals=2, bold=True),
                    _pv(EVALUES_JSON, "observed_evalues.S01_multiseed_R50.dml_robinson_bin_std.psychosozial.evalue_ci_bound", decimals=2),
                    _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.true_crisis_confounder_rr_ua", decimals=2, bold=True),
                    _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.true_crisis_confounder_rr_uy", decimals=2),
                    _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.true_crisis_confounder_bounding_factor", bold=True),
                ],
            ]
            tbl_ev = render_markdown_table(
                ["Kanal (`DML standard`, `S01`)", "RR", "E-Value (Punkt)", "E-Value (95 %-KI)", "Wahres $RR_{U\\to A\\mid X}$", "Wahres $RR_{U\\to Y\\mid X,A}$", "Bounding-Faktor $B$"],
                ev_rows,
                alignments=["left", "right", "right", "right", "right", "right", "right"],
            )
            parts_26.append(
                "\n**A. E-Values (VanderWeele & Ding, 2017) vs. wahre eingebaute Confounding-Stärke im Simulator (`evalues_psychosozial_summary.json`):**\n\n"
                + tbl_ev
                + "\n\n"
                + "- **Skalengetreue Diagnose ohne Orakelwissen:** Für `psychosozial` erfordert das `95 %-KI` von `DML(standard)` (`RR` = "
                + _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.dml_standard_s01_rr")
                + ", E-Value Punkt "
                + _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.dml_standard_s01_evalue_point", decimals=2)
                + ", KI-Grenze "
                + _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.dml_standard_s01_evalue_ci_bound", decimals=2)
                + ") nur einen kleinen Bias-Faktor von "
                + _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.dml_standard_s01_rr_star_ci_bound")
                + ", um die Null zu kreuzen (`1/RR` = "
                + _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.dml_standard_s01_rr_star_point")
                + " für den Punktschätzer). Im Simulator erzeugt bereits die unbeobachtete Krisenschwelle `soziale_integration < 0,35` (gegeben `X_std`) ein `RR_{U->A}` von "
                + _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.true_crisis_confounder_rr_ua", decimals=2)
                + " und `RR_{U->Y}` von "
                + _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.true_crisis_confounder_rr_uy", decimals=2)
                + ", also einen Ding-&-VanderWeele-Bounding-Faktor $B = $ "
                + _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.true_crisis_confounder_bounding_factor", bold=True)
                + " — größer als die `95 %-KI`-Schwelle und größer als der reale `S00`-Placebo-Bias ("
                + _pv(EVALUES_JSON, "psychosozial_diagnostic_verdict.dml_standard_s00_placebo_rr")
                + "). Demgegenüber liegt $B$ bei `fachlich` nach Kontrolle von `X_std` bei praktisch `1,00` ("
                + _pv(EVALUES_JSON, "true_simulator_confounding.contrast_channels_given_X_std.fachlich_erwartete_note_gt_3_5.ding_vanderweele_bounding_factor")
                + ").\n"
            )
        if GFORMULA_JSON.exists():
            gf_rows = [
                [
                    "**Simulator-Wahrheit (`Welt A` vs. `Welt B`)**",
                    _pv(GFORMULA_JSON, "ground_truth_reference.world_A_noncomp_pct", decimals=2, suffix=" %"),
                    _pv(GFORMULA_JSON, "ground_truth_reference.world_B_noncomp_pct", decimals=2, suffix=" %"),
                    _pv(GFORMULA_JSON, "ground_truth_reference.total_arr_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                    _pv(GFORMULA_JSON, "ground_truth_reference.total_rr", bold=True),
                    _pv(GFORMULA_JSON, "ground_truth_reference.knockout_rr.fachlich"),
                    _pv(GFORMULA_JSON, "ground_truth_reference.knockout_rr.psychosozial"),
                ],
                [
                    "Parametrische 16-Sem.-g-Formula (`standard`)",
                    _pv(GFORMULA_JSON, "modes.standard.natural_course_validation.estimated_world_A_noncomp_pct", decimals=2, suffix=" %"),
                    _pv(GFORMULA_JSON, "modes.standard.counterfactual_no_support_B.estimated_world_B_noncomp_pct", decimals=2, suffix=" %"),
                    _pv(GFORMULA_JSON, "modes.standard.total_regime_A_vs_B.estimated_arr_pp", decimals=2, signed=True, suffix=" pp"),
                    f"{_pv(GFORMULA_JSON, 'modes.standard.total_regime_A_vs_B.estimated_rr')} {_ci_pair(GFORMULA_JSON, 'modes.standard.total_regime_A_vs_B.ci95_rr.0', 'modes.standard.total_regime_A_vs_B.ci95_rr.1', decimals=3)}",
                    _pv(GFORMULA_JSON, "modes.standard.channel_knockouts_16sem.fachlich.estimated_rr"),
                    _pv(GFORMULA_JSON, "modes.standard.channel_knockouts_16sem.psychosozial.estimated_rr"),
                ],
                [
                    "Parametrische 16-Sem.-g-Formula (`oracle`)",
                    _pv(GFORMULA_JSON, "modes.oracle.natural_course_validation.estimated_world_A_noncomp_pct", decimals=2, suffix=" %"),
                    _pv(GFORMULA_JSON, "modes.oracle.counterfactual_no_support_B.estimated_world_B_noncomp_pct", decimals=2, suffix=" %"),
                    _pv(GFORMULA_JSON, "modes.oracle.total_regime_A_vs_B.estimated_arr_pp", decimals=2, signed=True, suffix=" pp"),
                    f"{_pv(GFORMULA_JSON, 'modes.oracle.total_regime_A_vs_B.estimated_rr')} {_ci_pair(GFORMULA_JSON, 'modes.oracle.total_regime_A_vs_B.ci95_rr.0', 'modes.oracle.total_regime_A_vs_B.ci95_rr.1', decimals=3)}",
                    _pv(GFORMULA_JSON, "modes.oracle.channel_knockouts_16sem.fachlich.estimated_rr"),
                    _pv(GFORMULA_JSON, "modes.oracle.channel_knockouts_16sem.psychosozial.estimated_rr"),
                ],
            ]
            tbl_gf = render_markdown_table(
                ["16-Semester-Verfahren (`exact_estimand_match = True`)", "Nat. Verlauf `A`", "Kein Support `B`", "ARR (`A` vs. `B`)", "Gesamt-RR (`95 %-KI`)", "Knockout `fachlich`", "Knockout `psychosozial`"],
                gf_rows,
                alignments=["left", "right", "right", "right", "right", "right", "right"],
            )
            parts_26.append(
                "\n**B. Parametrische 16-Semester-g-Formula (`parametric_gformula_summary.json`, exakt identischer Estimand zu `Welt A` vs. `Welt B`):**\n\n"
                + tbl_gf
                + "\n\n"
                + "- **Lehrreicher Fehlspezifikations-Befund mit eingebauter Beobachtungs-Diagnose:** Erstmals schätzt ein Beobachtungsverfahren (`Welt A` allein, `N = 50.000`) direkt das 16-Semester-Freiwillig-vs.-Null-Regime. Auf `fachlich` kommt schon `standard` nahe an das wahre Knockout-RR ("
                + _pv(GFORMULA_JSON, "modes.standard.channel_knockouts_16sem.fachlich.estimated_rr")
                + " vs. "
                + _pv(GFORMULA_JSON, "ground_truth_reference.knockout_rr.fachlich")
                + "), während `ueberfachlich` und `psychosozial` im `standard`-Modus stark abgeschwächt bleiben und erst im `oracle`-Modus deutlich an die Wahrheit heranrücken (`ARR`: "
                + _pv(GFORMULA_JSON, "modes.standard.total_regime_A_vs_B.estimated_arr_pp", decimals=2, signed=True, suffix=" pp")
                + " -> "
                + _pv(GFORMULA_JSON, "modes.oracle.total_regime_A_vs_B.estimated_arr_pp", decimals=2, signed=True, suffix=" pp")
                + " vs. wahr "
                + _pv(GFORMULA_JSON, "ground_truth_reference.total_arr_pp", decimals=2, signed=True, suffix=" pp")
                + "). Gleichzeitig verfehlt selbst `oracle` das wahre `RR` ("
                + _pv(GFORMULA_JSON, "modes.oracle.total_regime_A_vs_B.estimated_rr")
                + " vs. "
                + _pv(GFORMULA_JSON, "ground_truth_reference.total_rr")
                + ") — und genau diese Fehlspezifikation kumulierender Übergangsmodelle über 16 Semester deckt bereits die **Natural-Course-Validierung** aus reinen Beobachtungsdaten auf (simulierter Verlauf `A` weicht um "
                + _pv(GFORMULA_JSON, "modes.standard.natural_course_validation.natural_course_error_pp", decimals=2, signed=True, suffix=" pp")
                + " bzw. "
                + _pv(GFORMULA_JSON, "modes.oracle.natural_course_validation.natural_course_error_pp", decimals=2, signed=True, suffix=" pp")
                + " von der beobachteten `Welt A`-Quote ab).\n"
            )
        sec_26_evalues_gformula = "\n".join(parts_26)

    sec_34_uci_anchor = ""
    if UCI_ANCHOR_JSON.exists():
        uci_rows: List[List[str]] = []
        for sc_k, sc_lbl, m_k, m_lbl in (
            ("full_tabular_s12", "Sem. 1–2 (2 Var.)", "admin_rule_2var_academic", "2-Variablen-Verwaltungsregel (offene + fehlende Module)"),
            ("academic_only_s12", "Nur Noten/Module (14)", "xgboost", "XGBoost (`academic_only_s12`)"),
            ("full_tabular_s12", "Voll (36 Merkmale)", "logistic_regression", "Logistische Regression (L2)"),
            ("full_tabular_s12", "Voll (36 Merkmale)", "hist_gbdt", "HistGradientBoosting (GBDT)"),
            ("full_tabular_s12", "Voll (36 Merkmale)", "xgboost", "**XGBoost (`full_tabular_s12`)**"),
            ("full_tabular_s12", "Voll (36 Merkmale)", "mlp_tabular", "Tabular-MLP (`64-32`)"),
        ):
            up = f"binary_endpoints.y_noncompletion.{sc_k}.{m_k}"
            uci_rows.append([
                m_lbl,
                sc_lbl,
                _pv(UCI_ANCHOR_JSON, f"{up}.roc_auc", bold=(m_k == "xgboost" and sc_k == "full_tabular_s12")),
                _pv(UCI_ANCHOR_JSON, f"{up}.pr_auc_event"),
                _pv(UCI_ANCHOR_JSON, f"{up}.pr_auc_negative_class"),
                _pv(UCI_ANCHOR_JSON, f"{up}.brier_skill_score", bold=(m_k == "xgboost" and sc_k == "full_tabular_s12")),
                _pv(UCI_ANCHOR_JSON, f"{up}.ece_10bin"),
                _pv(UCI_ANCHOR_JSON, f"{up}.top_k_risk_selection.budget_10pct.precision_pct", decimals=1, suffix=" %"),
            ])
        tbl_uci = render_markdown_table(
            ["Modell (UCI `N = 4.424`, 5-Fold CV, `y_noncompletion`)", "Umfang", "ROC-AUC", "PR-AUC (`y=1`)", "PR-AUC (`y=0`)", "BSS", "ECE (10 Bin)", "Top-10 %-Präz."],
            uci_rows,
            alignments=["left", "left", "right", "right", "right", "right", "right", "right"],
        )
        sec_34_uci_anchor = (
            "\n### 3.4 Externer Realdaten-Anker: UCI-Hochschuldaten (*Realinho et al., 2022*, CC BY 4.0, `AP 20.14`)\n\n"
            + "Um die Prognose- und Kalibrierungsbefunde des synthetischen Simulators an realen Hochschuldaten gegenzuprüfen, wendet `scripts/bench_uci_real_data_anchor.py` dieselbe leckagefreie Semester-2-Landmark-Pipeline (`Stratified 5-Fold CV`, `SurvivalEvaluator` & `MulticlassEvaluator`) auf den öffentlichen UCI-Datensatz *Predict Students' Dropout and Academic Success* (`N = ` "
            + _pv(UCI_ANCHOR_JSON, "dataset.n_students", decimals=0)
            + " reale Studierende: `Graduate` "
            + _pv(UCI_ANCHOR_JSON, "three_state_distribution.graduate.pct", decimals=2, suffix=" %")
            + ", `Dropout` "
            + _pv(UCI_ANCHOR_JSON, "three_state_distribution.dropout.pct", decimals=2, suffix=" %")
            + ", `Enrolled` "
            + _pv(UCI_ANCHOR_JSON, "three_state_distribution.enrolled.pct", decimals=2, suffix=" %")
            + ") an (`outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json`):\n\n"
            + "![UCI Realdaten-Anker: Diskrimination, Kalibrierung und Reliability-Kurve](../assets/uci_vs_simulator_calibration_v51.svg)\n\n"
            + tbl_uci
            + "\n\n"
            + "- **Was sich auf Realdaten bestätigt:** (1) Schon eine schlichte 2-Variablen-Verwaltungsregel aus Semester-1/2-Modulen erreicht eine hohe Sortiergüte (`ROC-AUC` "
            + _pv(UCI_ANCHOR_JSON, "binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.roc_auc")
            + ", `Top-10 %-Präzision` "
            + _pv(UCI_ANCHOR_JSON, "binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.top_k_risk_selection.budget_10pct.precision_pct", decimals=1, suffix=" %")
            + "), während `XGBoost` vor allem die **Wahrscheinlichkeitskalibrierung** verbessert (`BSS` "
            + _pv(UCI_ANCHOR_JSON, "binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.brier_skill_score", bold=True)
            + " vs. "
            + _pv(UCI_ANCHOR_JSON, "binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.brier_skill_score")
            + ", `ECE` "
            + _pv(UCI_ANCHOR_JSON, "binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.ece_10bin")
            + " vs. "
            + _pv(UCI_ANCHOR_JSON, "binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.ece_10bin")
            + "). (2) Auf tabellarischen Semester-2-Daten liegen `XGBoost` ("
            + _pv(UCI_ANCHOR_JSON, "binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.roc_auc")
            + ") und `Logistische Regression` ("
            + _pv(UCI_ANCHOR_JSON, "binary_endpoints.y_noncompletion.full_tabular_s12.logistic_regression.roc_auc")
            + ") vor dem `Tabular-MLP` ("
            + _pv(UCI_ANCHOR_JSON, "binary_endpoints.y_noncompletion.full_tabular_s12.mlp_tabular.roc_auc")
            + "). (3) In der 3-Klassen-Auswertung ist die Zwischenklasse `Enrolled` (`PR-AUC` "
            + _pv(UCI_ANCHOR_JSON, "multiclass_3state_full_tabular.xgboost.per_class_pr_auc.Enrolled")
            + ") deutlich schwerer trennbar als `Graduate` ("
            + _pv(UCI_ANCHOR_JSON, "multiclass_3state_full_tabular.xgboost.per_class_pr_auc.Graduate")
            + ") und `Dropout` ("
            + _pv(UCI_ANCHOR_JSON, "multiclass_3state_full_tabular.xgboost.per_class_pr_auc.Dropout")
            + ").\n"
            + "- **Epistemische Grenze:** Der UCI-Datensatz enthält keine dokumentierte Förderteilnahme und keine kontrafaktischen Potential Outcomes; er verankert daher gezielt die Prognose-, Kalibrierungs- und 3-Zustands-Befunde, nicht aber kausale Effektidentifikation oder Uplift-Allokation.\n"
        )

    sec_35_oulad_anchor = ""
    if OULAD_JSON.exists():
        oulad_d = _load_json_dict(OULAD_JSON)
        ou_rows: List[List[str]] = []
        for sc_k, sc_lbl in (
            ("full_with_scores", "Mit Noten & Klicks (Tag ≤ 60)"),
            ("gradeblind_activity_only", "Notenblind (nur VLE-Aktivität)"),
        ):
            sc_dict = oulad_d.get("scopes", {}).get(sc_k, {})
            for m_k, m_lbl in (
                ("admin_rule_2var", "2-Variablen-Regel (Abgaben + Schnitt)"),
                ("logistic_regression", "Logistische Regression (L2)"),
                ("hist_gbdt", "HistGradientBoosting (GBDT)"),
                ("xgboost", "**XGBoost (tabellarisch)**"),
                ("pytorch_weekly_gru", "**PyTorch Weekly GRU (10-Wochen-Sequenz)**"),
            ):
                if m_k not in sc_dict:
                    continue
                op = f"scopes.{sc_k}.{m_k}"
                ou_rows.append([
                    sc_lbl if m_k in ("admin_rule_2var", "logistic_regression") and (sc_k == "gradeblind_activity_only" or m_k == "admin_rule_2var") else "",
                    m_lbl,
                    _pv(OULAD_JSON, f"{op}.roc_auc", bold=(m_k in ("xgboost", "pytorch_weekly_gru"))),
                    _pv(OULAD_JSON, f"{op}.pr_auc_noncompletion"),
                    _pv(OULAD_JSON, f"{op}.pr_auc_completion"),
                    _pv(OULAD_JSON, f"{op}.brier_skill_score", bold=(m_k in ("xgboost", "pytorch_weekly_gru"))),
                    _pv(OULAD_JSON, f"{op}.ece_10bin"),
                    _pv(OULAD_JSON, f"{op}.top10pct_precision_pct", decimals=1, suffix=" %"),
                ])
        tbl_oulad = render_markdown_table(
            ["OULAD-Umfang (`5-Fold GroupKFold`)", "Modell (`y_noncompletion`)", "ROC-AUC", "PR-AUC (`y=1`)", "PR-AUC (`y=0`)", "BSS", "ECE (10 Bin)", "Top-10 %-Präz."],
            ou_rows,
            alignments=["left", "left", "right", "right", "right", "right", "right", "right"],
        )
        sec_35_oulad_anchor = (
            "\n### 3.5 Externer Längsschnitt-Realdaten-Anker: Open University Learning Analytics (`OULAD`, CC BY 4.0, `AP 22.7`)\n\n"
            + "Ergänzend zum rein tabellarischen UCI-Anker prüft `scripts/bench_oulad_real_sequence_anchor.py` die Frage **Tabellenbäume vs. 3D-Sequenznetze (mit Noten vs. notenblind)** auf realen wöchentlichen Klick- und Prüfungsverläufen der britischen Open University (*Kuzilek, Hlosta & Zdrahal, 2017*, CC BY 4.0, `N = ` "
            + _pv(OULAD_JSON, "dataset.total_raw_enrollments", decimals=0)
            + " Belegungen insgesamt; nach strengem Tag-60-Landmark "
            + _pv(OULAD_JSON, "dataset.landmark_active_enrollments", decimals=0)
            + " aktive Belegungen von "
            + _pv(OULAD_JSON, "dataset.unique_students_landmark", decimals=0)
            + " eindeutigen Studierenden, Nicht-Abschlussrate "
            + _pv(OULAD_JSON, "dataset.noncompletion_rate_pct", decimals=2, suffix=" %")
            + ", gruppierter 5-Fold-`StratifiedGroupKFold` nach `id_student` ohne Personenleckage):\n\n"
            + tbl_oulad
            + "\n\n"
            + "- **Vergleich Tabellenmodelle vs. 10-Wochen-`PyTorch GRU` auf realen Längsschnittdaten:** Mit vollständigen Noten- und Klickmerkmalen liegt `XGBoost` bei `ROC-AUC` "
            + _pv(OULAD_JSON, "scopes.full_with_scores.xgboost.roc_auc", bold=True)
            + " (`BSS` "
            + _pv(OULAD_JSON, "scopes.full_with_scores.xgboost.brier_skill_score")
            + ") gegenüber `PyTorch Weekly GRU` mit `ROC-AUC` "
            + _pv(OULAD_JSON, "scopes.full_with_scores.pytorch_weekly_gru.roc_auc", bold=True)
            + " (`BSS` "
            + _pv(OULAD_JSON, "scopes.full_with_scores.pytorch_weekly_gru.brier_skill_score")
            + ", Differenz `GRU − XGB` = "
            + _pv(OULAD_JSON, "scopes.full_with_scores.delta_gru_minus_xgb_roc_auc", signed=True)
            + "). Im notenblinden Aktivitätsmodus (`gradeblind_activity_only`, ohne Bewertungsnoten) erreichen `XGBoost` "
            + _pv(OULAD_JSON, "scopes.gradeblind_activity_only.xgboost.roc_auc")
            + " (`BSS` "
            + _pv(OULAD_JSON, "scopes.gradeblind_activity_only.xgboost.brier_skill_score")
            + ") und `PyTorch Weekly GRU` "
            + _pv(OULAD_JSON, "scopes.gradeblind_activity_only.pytorch_weekly_gru.roc_auc")
            + " (`BSS` "
            + _pv(OULAD_JSON, "scopes.gradeblind_activity_only.pytorch_weekly_gru.brier_skill_score")
            + ", Differenz `GRU − XGB` = "
            + _pv(OULAD_JSON, "scopes.gradeblind_activity_only.delta_gru_minus_xgb_roc_auc", signed=True)
            + "). Damit zeigt sich auch auf realen wöchentlichen Verlaufsdaten, dass stark aggregierte Aktivitäts- und Terminmerkmale den Großteil des prognostischen Signals bereits tabellarisch erfassen und komplexe Sequenznetze keinen automatischen Leistungssprung garantieren.\n"
            + "- **Epistemische Grenze:** Auch OULAD dokumentiert keine Förderinterventionen oder Potential Outcomes; es verankert gezielt die Prädiktions-, Sequenz- und Kalibrierungsstufe (`Q1`), während Kausalität (`Q2`) und Vergabe (`Q3`) im kontrollierten Simulator bleiben.\n\n"
            + (render_manifest_footer(OULAD_MANIFEST, project_root=PROJECT_ROOT) + "\n" if OULAD_MANIFEST.exists() else "")
        )

    gcomp_single_std = _dl_single_metric("torch_gcomputation_simulation_standard_prev_metrics.json")
    gcomp_single_ora = _dl_single_metric("torch_gcomputation_simulation_oracle_prev_metrics.json")
    single_dl_is_v50_fallback = (_dl_single_metric("landmark_xgboost_standard_flat_metrics.json").parent == V50_M)
    single_dl_note = (
        "> [!NOTE]\n"
        "> **Herkunft der 43-Modell-Einzellauf-Tabellen (Abschnitte `3.1–3.3` & `4.1`):** Abschnitt `3.0` zeigt den primären **$R = 20$ Multi-Seed-Vergleich auf DGP V5.1** (`stage2_multiseed_summary.json`). Die detaillierten 43-Modell-Einzelläufe in den Abschnitten `3.1–3.3` und `4.1` entstammen dem vollständigen Referenzkatalog `outputs/S01_baseline_v5/metrics/` (mit `@prov`-Ausweisen direkt auf diese JSON-Artefakte)."
        if single_dl_is_v50_fallback
        else ""
    )
    torch_causal_v51_bullet = ""
    if STAGE2_JSON.exists() and "torch_causal_multiseed_summary" in _load_json_dict(STAGE2_JSON):
        torch_causal_v51_bullet = (
            "- **Neuronale PyTorch-Kausalschätzer im $R = 20$ Multi-Seed-Lauf auf DGP V5.1 (`stage2_multiseed_summary.json`):** "
            "Über `20` unabhängige Populationen erreicht `PyTorch Sequenzielle G-Computation` (`voluntary_offer`) im `oracle`-Modus $\\text{RR} = $ "
            f"{_pv(STAGE2_JSON, 'torch_causal_multiseed_summary.oracle.gcomp_seq_voluntary_rr.mean', bold=True)} (`standard`: "
            f"{_pv(STAGE2_JSON, 'torch_causal_multiseed_summary.standard.gcomp_seq_voluntary_rr.mean')}) gegenüber dem wahren Kohorten-RR "
            f"{_pv(STAGE2_JSON, 'torch_causal_multiseed_summary.oracle.true_cohort_rr.mean')}; `PyTorch Cross-Fitted DML` schätzt im Mittel `fachlich` "
            f"{_pv(STAGE2_JSON, 'torch_causal_multiseed_summary.standard.dml_hr.fachlich.mean')} (`oracle`: "
            f"{_pv(STAGE2_JSON, 'torch_causal_multiseed_summary.oracle.dml_hr.fachlich.mean')}), `ueberfachlich` "
            f"{_pv(STAGE2_JSON, 'torch_causal_multiseed_summary.standard.dml_hr.ueberfachlich.mean')} (`oracle`: "
            f"{_pv(STAGE2_JSON, 'torch_causal_multiseed_summary.oracle.dml_hr.ueberfachlich.mean')}) und `psychosozial` "
            f"{_pv(STAGE2_JSON, 'torch_causal_multiseed_summary.standard.dml_hr.psychosozial.mean')} (`oracle`: "
            f"{_pv(STAGE2_JSON, 'torch_causal_multiseed_summary.oracle.dml_hr.psychosozial.mean')})."
        )
    twin_v51_block = ""
    if TWIN_V51_JSON.exists():
        td = _load_json_dict(TWIN_V51_JSON)
        k_key = "keras_R12" if "keras_R12" in td else "R12_keras_strict_twin"
        t_key = "pytorch_R13" if "pytorch_R13" in td else "R13_pytorch_strict_twin"
        if k_key in td and t_key in td:
            twin_v51_block = (
                "\n- **5-Seed Strict-Twin-Replikation auf `PythonLXC` (`R12` Keras 3 vs. `R13` PyTorch 2.x auf DGP V5.1, je exakt "
                f"{_pv(TWIN_V51_JSON, 'exact_param_count', decimals=0, thousand_sep=True)} Parameter, "
                f"{_pv(TWIN_V51_JSON, 'pinned_threads', decimals=0)} fixierte vCPU-Threads):** "
                f"Über $R = $ {_pv(TWIN_V51_JSON, 'n_seeds', decimals=0)} unabhängige Trainings-Seeds erreichen Keras (`R12` `Pass ROC-AUC` = "
                f"{_pv(TWIN_V51_JSON, f'{k_key}.pass_roc_auc.mean')} $\\pm$ {_pv(TWIN_V51_JSON, f'{k_key}.pass_roc_auc.sd')}, `Grade R²` = "
                f"{_pv(TWIN_V51_JSON, f'{k_key}.grade_r2_score.mean', bold=True)} $\\pm$ {_pv(TWIN_V51_JSON, f'{k_key}.grade_r2_score.sd')}) "
                f"und PyTorch (`R13` `Pass ROC-AUC` = {_pv(TWIN_V51_JSON, f'{t_key}.pass_roc_auc.mean')} $\\pm$ {_pv(TWIN_V51_JSON, f'{t_key}.pass_roc_auc.sd')}, `Grade R²` = "
                f"{_pv(TWIN_V51_JSON, f'{t_key}.grade_r2_score.mean', bold=True)} $\\pm$ {_pv(TWIN_V51_JSON, f'{t_key}.grade_r2_score.sd')}) "
                "identische Bestehens-Diskrimination und eng benachbarte Notenvorhersagen, womit sich der Einzellauf-Abstand zwischen `R10` und `R11` als Kombination aus fehlender Eingangsprojektion in `R10` und Seed-Streuung erklärt. "
                "Bei identischer Architektur und `7` fixierten CPU-Threads liegt die Steady-State-Epochenzeit (ohne Warm-up-Epoche 1) in PyTorch `2.13` bei "
                f"{_pv(TWIN_V51_JSON, f'{t_key}.steady_state_epoch_time_s.mean', decimals=1, suffix=' s', bold=True)} gegenüber "
                f"{_pv(TWIN_V51_JSON, f'{k_key}.steady_state_epoch_time_s.mean', decimals=1, suffix=' s')} in Keras `3.15` / TensorFlow `2.21` ("
                f"{_pc('(1 - p / k) * 100', {'p': (TWIN_V51_JSON, f'{t_key}.steady_state_epoch_time_s.mean'), 'k': (TWIN_V51_JSON, f'{k_key}.steady_state_epoch_time_s.mean')}, decimals=1, suffix=' %')} kürzere Epochenlaufzeit)."
            )
    abl_dgp_label = "DGP V5.1 (`R0–R13`)" if ABL_IS_V51 else "DGP V5.0 (`R0–R11`, `stage1_ablation_v5`)"

    v5_man_d = _load_json_dict(v5_manifest) if v5_manifest.exists() else {}
    v5_man_commit = str(v5_man_d.get("git_commit", "unbekannt"))
    v5_man_dirty_code = v5_man_d.get("git_dirty_code", v5_man_d.get("git_dirty", None))
    v5_man_clean_label = "sauberer Commit (`git_dirty_code = false`)" if v5_man_dirty_code is False else f"`git_dirty_code = {v5_man_dirty_code}`"

    lines = [
        "---",
        "created: 2026-12-06",
        "last_updated: 2026-12-16",
        "status: abgeschlossen",
        f"tags: [benchmark, dgp-v5.1, {PKG_TAG_LOWER}, synopse, causal-inference, keras, pytorch, gbdt, multiseed, policy-targeting, iv, ex-ante-oracle, provenance]",
        "---",
        "",
        f"# Master-Synopse DeepSupport V{PKG_MAJOR_MINOR} (DGP V5.1): Kausale Parallelwelten, Multi-Seed-ADEMP & Systematischer Modell-Benchmark",
        "",
        "> [!IMPORTANT]",
        f"> **Versions- & Referenzkopf (`AP 0` – `AP 21`):** **Aktiver Referenzbericht** · Simulator **`DGP V5.1`** · Paket-Release **`v{PKG_VERSION}`** · Primärer Endpunkt **`y_noncompletion_h16`** (Nicht-Abschluss bis Sem. 16 inkl. am Horizont Aktiver; Sensitivität `y_observed_dropout` getrennt ausgewiesen) · Kanonisches Referenz-Manifest [`outputs/S01_baseline_v51/run_manifest.json`](../../outputs/S01_baseline_v51/run_manifest.json) (Commit `{v5_man_commit}`, {v5_man_clean_label}) · Historische Vorgängerstände (`DGP V4.1 / V5.0`) liegen ausschließlich im [Versionsvergleich V4.1 vs. V5.0](modell_gegenueberstellung_v41_vs_v50.md).  ",
        "> **Synthetischer Geltungsbereich:** Sämtliche Ergebnisse dieses Berichts beschreiben den synthetischen Studierendensimulator und erlauben **keine** unmittelbaren kausalen Aussagen über reale Hochschulen. Automatisierte Prüfungen (`provenance_auditor.py --strict`, `prose_auditor.py --strict`) sichern Zahlen-Identität, Vorzeichen und Sprache gegen das [Revisions-Berichtsheft](audit_berichtsheft_zahlen_und_prosa.md), ersetzen jedoch keine fachliche Prüfung der Estimand-Passung (siehe Abschnitt 2.1 und [`VERIFICATION_WALKTHROUGH.md`](../VERIFICATION_WALKTHROUGH.md)).",
        "",
        "---",
        "",
        "## 1. Drei strukturelle Kausalbefunde im 10-Parallelwelten-Design (`S01_baseline`, `N = 50.000`)",
        "",
        "Im Referenzszenario `S01_baseline` durchlaufen identische synthetische Studierende (`N = 50.000`, `population_seed = 99999`) zehn synchronisierte Parallelwelten (`Welt A` bis `Welt H` sowie die beiden Kontrollwelten `Welt I` und `Welt B_t2`). Prüfungsrauschen sowie personenspezifische Semester-Streams sind deterministisch synchronisiert, sodass Unterschiede zwischen den Welten ausschließlich aus dem jeweiligen institutionellen Förderregime resultieren ([`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](../04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md)).",
        "",
        "### 1.1 Parallelwelten `A–H`, 3-Zustands-Endpunktvertrag (`AP 11.1`) & Regimezerlegung",
        "",
        "![Zeitliche Verzweigung der drei Kernwelten B, A und B_t2](../assets/worlds_branching_timeline_v51.svg)",
        "",
        tbl_worlds,
        "",
        render_manifest_footer(v5_manifest, project_root=PROJECT_ROOT),
        *([ "\n**Drei-Zustands-Endpunktzerlegung am Horizont Semester 16 (`abschluss` + `beobachteter_abbruch` + `aktiv_am_horizont` = $N$):**\n\n" + tbl_three_state ] if tbl_three_state else []),
        "",
        "- **Gesamteffekt (`Welt A` vs. `Welt B`, Endpunkt `y_noncompletion_h16`):** Das freiwillige Förderangebot senkt die Nicht-Abschluss-Quote im Simulator von "
        f"{_pv(gt_json, f'simulator_ground_truth.{nc_rate_key}.B', decimals=2, scale=100.0, suffix=' %')} auf "
        f"{_pv(gt_json, f'simulator_ground_truth.{nc_rate_key}.A', decimals=2, scale=100.0, suffix=' %')} "
        f"($\\text{{ARR}} = $ {_pv(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}, "
        f"$\\text{{RR}} = $ {_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B', decimals=4, bold=True)}).",
        *([dual_ep_bullet] if dual_ep_bullet else []),
        "- **Regimezerlegung entlang `Welt B -> Welt I -> Welt A`:** `Welt I` vergibt dieselben marginalen Angebotswahrscheinlichkeiten wie `Welt A` per Zufall ohne Krisen-Selbstselektion und erreicht eine Nicht-Abschluss-Quote von "
        f"{_pv(gt_json, f'simulator_ground_truth.{nc_rate_key}.I', decimals=2, scale=100.0, suffix=' %')}. Entlang dieses Vergleichspfads entfallen "
        f"{_pv(GRID_JSON, '0.arr_rct_volume_I_vs_B_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
        f"(Multi-Seed-Mittel über $R=50$ Seeds: {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.rct_volume_control_world_I_pp.mean_pure_volume_arr_I_vs_B_pp', decimals=2, signed=True, suffix=' pp')}) "
        "auf die **Zufallsvergabe gleicher Angebotsraten (`Welt I` vs. `Welt B`)** und weitere "
        f"{_pv(GRID_JSON, '0.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
        f"(Multi-Seed-Mittel: {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.rct_volume_control_world_I_pp.mean_self_selection_gain_A_vs_I_pp', decimals=2, signed=True, suffix=' pp')}) "
        "auf den **Sortierunterschied durch freiwillige Krisen-Selbstselektion (`Welt A` vs. `Welt I`)**.",
        *([vol_note] if vol_note else []),
        "",
        "### 1.2 Outcome-Response-Typen (Greenland & Robins, 1986; Principal Stratification): „Verlängertes Leiden“ vs. beidseitiger Kompositionswechsel",
        "",
        "![2x2-Wirkungsmatrix der Parallelwelten im Vergleich zur realen Beobachtbarkeit](../assets/individual_effect_2x2_v51.svg)",
        "",
        "![Parallelwelten-Zerlegung B nach I nach A und vier Outcome-Response-Typen](../assets/worlds_waterfall_and_strata_v51.svg)",
        "",
        "Ein unstratifizierter Vergleich aller Nicht-Abschließenden (`y_noncompletion_h16`) zwischen `Welt A` ("
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_A', decimals=2, suffix=' Sem.')}) und `Welt B` ("
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_B', decimals=2, suffix=' Sem.')}) "
        "zeigt eine niedrigere mittlere Verweildauer um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B', decimals=2, signed=True, suffix=' Sem.')}. "
        "Die Zerlegung in die vier kontrafaktischen Gruppen (Summencheck $N = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.sum_strata_check', decimals=0, thousand_sep=False)}) "
        "zeigt jedoch gegenläufige individuelle und kompositorische Effekte:",
        "",
        tbl_strata,
        "",
        "- **Tatsächliche Verweildauer der in beiden Welten Abbrechenden:** Für die "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} Studierenden, "
        "die sowohl mit als auch ohne Angebot keinen Abschluss erreichen, **verlängert** das Förderangebot das Studium um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=4, signed=True, suffix=' Sem.', bold=True)} "
        f"(95%-KI {_ci_pair(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.ci95_delta_low', 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.ci95_delta_high', decimals=3, signed=True, suffix=' Sem.')}). "
        f"Über $R = 50$ unabhängige Populations-Seeds ist dieser Verlängerungseffekt in {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.share_positive_prolonged_pct', decimals=1, suffix=' %', bold=True)} der Replikationen positiv "
        f"(Mittelwert {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.mean', decimals=4, signed=True, suffix=' Sem.')}).",
        "- **Beidseitige Kompositionsänderung des Abbrecher-Nenners:** Die Zusammensetzung ändert sich in beide Richtungen: Einerseits wechseln "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0, thousand_sep=False)} Personen (*nur ohne Förderung abgebrochen*), die in `Welt B` erst spät gescheitert wären "
        f"(Ø {_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.mean_duration_B', decimals=2, suffix=' Sem.')}), in `Welt A` in den Studienabschluss; andererseits kommen "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', decimals=0, thousand_sep=False)} Personen (*nur mit Förderung abgebrochen*, Ø Dauer in `Welt A` "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.mean_duration_A', decimals=2, suffix=' Sem.')}) durch Zeitbudget-Überlastung neu hinzu. Da der Wegfall der großen Spätabbrecher-Gruppe dominiert, sinkt der unstratifizierte Gruppenmittelwert trotz individueller Verlängerung.",
        "",
        "### 1.3 Reaktives Policy-Targeting nach Semester 2 (`Welt A` vs. Verzweigungswelt `B_t2`), Ressourcenbilanz, Praktische Relevanz & Ex-ante-Referenz",
        "",
        "Für eine zeitechte Förderplatzvergabe am Ende von Semester 2 ($t_0 = 2$, Endpunkt `y_noncompletion_h16`) werden ausschließlich aktive Überlebende ($T_i > 2$, Testkohorte $N_{\\text{test}} = $ "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.n_test_students', decimals=0, thousand_sep=False)}) "
        "zwischen der Fortführung des Angebots (`Welt A`) und der ab Semester 3 eingefrorenen Verzweigungswelt (`Welt B_t2`, Netto-Kohorteneffekt bei 100%-Vollzugang "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.full_access_vs_no_access_arr_pp' if 'full_access_vs_no_access_arr_pp' in gt_pol_d else 'policy_targeting_showcase.t2_branched_landmark.max_possible_cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}; "
        + (
            "theoretisches Positiv-Maximum ohne Geschädigte $g_i = -1$: "
            f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.theoretical_max_positive_arr_pp', decimals=2, signed=True, suffix=' pp')}) verglichen:"
            if "theoretical_max_positive_arr_pp" in gt_pol_d
            else ") verglichen:"
        ),
        "",
        tbl_pol_design,
        "",
        tbl_pol,
        "",
        "- **Warum `omniscient_outcome_bound` über 100 % des Vollzugangs-Effekts liegt & Bedeutung der 95%-Intervalle:** Der Netto-Effekt bei 100%-Vollzugang schließt auch diejenigen Studierenden ein, die durch Zeitbudget-Überlastung nur mit Förderung scheitern ($g_i = Y_i(B_{>2}) - Y_i(A_{>2}) = -1$). Die Ex-post-Voraussicht (`omniscient_outcome_bound`) vergibt Plätze ausschließlich an Personen mit $g_i = +1$ und vermeidet zugleich Geschädigte, weshalb ihr Kohorten-ARR den unselektierten 100%-Vollzugang übersteigen kann. Die 95%-Intervalle in der Einzel-Run-Tabelle messen die **bedingte Teststichproben-Unsicherheit bei festgehaltenen trainierten Modellen** (`conditional_test_bootstrap_fixed_models`), während die nachfolgende $R = 20$ Tabelle die unbedingte Streuung über komplett neu gezogene Trainings- und Testpopulationen ausweist.",
        "- **Die *Lost-Causes*-Falle reiner Risikomodelle bei knappem Kontingent:** Bei `10 %` Budget erzielt das reine Abbruch-Risikomodell (`ml_risk_score`, "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.ml_risk_score.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}) "
        "auf dem Referenzlauf keinen Vorteil gegenüber der einfachen 2-Variablen-Regel (`admin_rule_2var`, "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.admin_rule_2var.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}) "
        "und selbst `oracle_risk_score` liegt bei "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.oracle_risk_score.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}, "
        "während Cross-Fitted Doubly-Robust Uplift (`dr_aipw_cate`) "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.cohort_arr_pp', decimals=2, signed=True, suffix=' pp', bold=True)} erreicht "
        f"(95%-KI vs. `ml_risk_score`: {_ci_pair(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_ml_risk_ci95_pp.0', 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_ml_risk_ci95_pp.1', decimals=2, signed=True, suffix=' pp')}; "
        f"vs. `admin_rule_2var`: {_ci_pair(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_admin_2var_ci95_pp.0', 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_admin_2var_ci95_pp.1', decimals=2, signed=True, suffix=' pp')}).",
        *([sec_13_res_and_exante] if sec_13_res_and_exante else []),
        *([sec_13_multibudget] if sec_13_multibudget else []),
        *([sec_13_stress] if sec_13_stress else []),
        *([sec_14_student_time] if sec_14_student_time else []),
        *([sec_15_fairness] if sec_15_fairness else []),
        *([sec_16_crowding] if sec_16_crowding else []),
        *([sec_17_ope] if sec_17_ope else []),
        "",
        "---",
        "",
        "## 2. Kausale Inferenz, Estimand-Vertrag, Falsifikation, IV & Mechanismus-Variation",
        "",
        "### 2.1 Estimand-Steckbriefe, 5-Fragen-Vergleichsmatrix & Schätzervergleich auf `S01_baseline` (`Welt A`)",
        "",
        "![Skalen-ehrlicher 3-Kanal-Forest-Plot der Kausalschätzer](../assets/causal_forest_plot_v51.svg)",
        "",
        "Da einzeitige Semester-Modelle, Overlap-gewichtete Partial-Linear-Schätzer, Instrumentvariablen und 16-Semester-Rollouts mathematisch unterschiedliche Zielgrößen (Estimands) identifizieren, trennt die folgende 5-Fragen-Checkliste streng zwischen **exaktem Genauigkeitstest** und **Richtungs-/Plausibilitätsvergleich**:",
        "",
        "| Analysestrang | Endpunkt | Population | Intervention | Zeitraum | Skala & Vergleichsart |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
        "| **Parallelwelten-Ground-Truth (`Welt A` vs. `B`)** | `y_noncompletion_h16` (Sens.: `y_observed_dropout`) | Vollkohorte ($t_0 = 0$) | Freiwilliger Zugang vs. kein Support | `16` Sem. | `ARR (pp)` / `RR` (**Simulationswahrheit**) |",
        "| **Beobachtungs-Schrittschätzer (`Cox`, `MSM`, `DML`, `Step-G-Comp`)** | Semester-Abbruchereignis $Y_{it}$ | Aktive Personen-Semester (`Welt A`) | Tatsächliche Nutzung $A_{it}$ | `1` Sem. | Bedingte/marginale `HR`/`RR` (**Richtungs- & Nulltest**, kein 16-Sem.-Match) |",
        "| **16-Sem.-Sequenz-G-Computation (`voluntary_offer`)** | Kumulativer Nicht-Abschluss | Vollkohorte (`Welt A`) | Freiwilliges Regime-Rollout | `16` Sem. | Kohorten-`RR` (**Regime-Abgleich** gegen `Welt A/B`) |",
        "| **Encouragement-IV (`Wald`, `2SLS`, `AR-KI`)** | `y_noncompletion_h16` (Sens.: `y_observed_dropout`) | Compliers ($A_i(1) > A_i(0)$) | Zufällige Einladung $Z_i \\to A_i$ | `16` Sem. | `LATE (pp)` (**exakter Genauigkeitstest** gegen `true_treatment_late_pp`) |",
        "| **Policy-Targeting nach Sem. 2 (`Welt A` vs. `B_t2`)** | `y_noncompletion_h16` | Aktive nach Sem. 2 ($T_i > 2$) | Fortführung ab Sem. 3 vs. Stopp (`B_t2`) | Sem. `3–16` | Verhindert / `1.000` Berechtigte (**exakte kontrafaktische Bewertung**) |",
        "",
        tbl_causal,
        "",
        "- **Sequenzielle 16-Semester-G-Computation (`PyTorchGComputation`, Einzellauf):** Trennt strikt zwischen dem freiwilligen Angebots-Rollout (`voluntary_offer`: `standard` $\\text{RR} = $ "
        f"{_pv(gcomp_single_std, 'gcomputation_seq_rollout_rr_voluntary_offer')}, `oracle` $\\text{{RR}} = $ "
        f"{_pv(gcomp_single_ora, 'gcomputation_seq_rollout_rr_voluntary_offer', bold=True)} vs. wahres `Welt A/B`-RR "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B')}) und einer hypothetischen 100%-Vollbelegung (`always_treated`: `standard` $\\text{{RR}} = $ "
        f"{_pv(gcomp_single_std, 'gcomputation_seq_rollout_rr_full_support')}).",
        *([torch_causal_v51_bullet] if torch_causal_v51_bullet else []),
        "",
        "### 2.2 Multi-Seed-Auswertung (`R = 50` Seeds, `N = 20.000`) & Trennung von Referenzabstand vs. Bias (`AP 8.1`)",
        "",
        "Über $R = $ "
        f"{_pv(MS_JSON, 'n_seeds', decimals=0)} unabhängige Populationen à $N = $ "
        f"{_pv(MS_JSON, 'n_students_per_seed', decimals=0, thousand_sep=False)} Studierenden (`1.000.000` Verläufe) weist `multiseed_ademp_summary.json` für jedes Verfahren eine explizite `estimand_card` aus. Da bedingte 16-Semester-Hazard-Ratios (`Extended Cox`), marginale 1-Semester-IPTW-Hazards (`MSM`), Overlap-gewichtete Effekte (`Robinson-DML`) und universelle `do(A=1)`-Standardisierung (`G-Computation`) nicht exakt dieselbe Zielgröße messen wie das 16-Semester-Personen-Semester-Inzidenzratenverhältnis der Nutzer (`gt_att_hr` = `Quote / mittlere Dauer`, `IRR`) bzw. das freiwillige Semester-2-Angebots-ITT (`gt_step_rr`), wird die Differenz hier streng als **Abstand zur gewählten Referenz (`Ref.-Abstand`)** statt als statistischer Schätz-Bias geführt (abgesichert durch `tests/test_comparison_contracts.py`):",
        "",
        tbl_ademp,
        "",
        render_manifest_footer(MS_MANIFEST, project_root=PROJECT_ROOT),
        "",
        "- **Präzision der Liang-Zeger-Cluster-Standardfehler (`ModSE` $\\approx$ `EmpSE`):** Die analytischen Sandwich-Standardfehler auf Studierenden-Ebene (`ModSE`) decken sich eng mit der empirischen Stichprobenstreuung (`EmpSE`, z. B. `dml_robinson_bin_std` `fachlich`: `ModSE` "
        f"{_pv(MS_JSON, 'ademp_summary.dml_robinson_bin_std.fachlich.mod_se')} vs. `EmpSE` "
        f"{_pv(MS_JSON, 'ademp_summary.dml_robinson_bin_std.fachlich.emp_se')}). Eine formale 95%-KI-Überdeckung (`Coverage`) ist jedoch nur dort sinnvoll interpretierbar, wo Schätzer und Referenz exakt dieselbe Zielgröße teilen (siehe Abschnitt 2.3 und Abschnitt 2.4).",
        *([sec_22_gcomp] if sec_22_gcomp else []),
        *([sec_23_fals_iv] if sec_23_fals_iv else []),
        *([sec_26_evalues_gformula] if sec_26_evalues_gformula else []),
        "",
        "---",
        "",
        "## 3. Prädiktions-Benchmark: Linear vs. Tabular GBDT/XGBoost vs. 3D-Sequenzmodelle",
        "",
        "> [!NOTE]",
        "> **Methodischer Hinweis zu Brier Score und Kalibrierung:** Der rohe `Brier Score` hängt mechanisch von der Ereignisprävalenz $\\pi_0$ ab ($\\text{Brier}_{\\text{null}} = \\pi_0(1-\\pi_0)$). Vergleiche der Wahrscheinlichkeitskalibrierung über unterschiedliche Kohorten oder Granularitäten stützen sich daher verbindlich auf den prävalenzbereinigten **Brier Skill Score (`BSS`)** zusammen mit der jeweiligen Basisrate $\\pi_0$.",
        *([ "\n### 3.0 Multi-Seed-Direktvergleich GBDT vs. 3D-Sequenzmodelle auf DGP V5.1 ($R = 20$ Seeds)\n\n" + tbl_s2_pred ] if tbl_s2_pred else []),
        *(
            [
                "",
                "- **Einordnung des Stage-2-`Exam-GRU`-Rückstands (`AP 13` Learning-Curve-Diagnose):** Der obige Multi-Seed-Mittelwert von "
                f"{_pv(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.exam_panel_survival.exam_gru_roc_auc.mean')} stammt noch aus dem untertrainierten Kurzbudget-Rezept vor `AP 13` (`8` Epochen, `batch_size = 512` -> "
                f"{_pv(LC_AUDIT_JSON, 'exam_gru_recipe_ablation.n20k_stage2_legacy.total_grad_steps', decimals=0)} Gradientenschritte, unkalibrierter Start-Bias `0`, Eingangs-`LayerNorm`, ohne `exam_step_k`). Mit dem neuen `AP 13`-Standardrezept (Prior-Logit-Bias, ohne Eingangs-`LayerNorm`, `+exam_step_k`, `min_grad_steps = 700`, `CosineAnnealingLR`) steigt `PyTorch Exam-GRU` im Learning-Curve-Audit (`outputs/learning_curves_v51/`) auf `N = 20.000` auf `Step ROC-AUC` "
                f"{_pv(LC_AUDIT_JSON, 'exam_gru_recipe_ablation.n20k_optimized_recipe.step_roc_auc', bold=True)} und auf dem vollen `N = 50.000`-Referenzsplit auf "
                f"{_pv(LC_AUDIT_JSON, 'exam_gru_recipe_ablation.n50k_full_comparison.optimized_exam_gru_50k_step_roc_auc', bold=True)} (`Step PR-AUC` "
                f"{_pv(LC_AUDIT_JSON, 'exam_gru_recipe_ablation.n50k_full_comparison.optimized_exam_gru_50k_step_pr_auc', bold=True)}) gegenüber `Exam-Panel XGBoost` "
                f"({_pv(LC_AUDIT_JSON, 'exam_gru_recipe_ablation.n50k_full_comparison.exam_panel_xgboost_50k_step_roc_auc')} / "
                f"{_pv(LC_AUDIT_JSON, 'exam_gru_recipe_ablation.n50k_full_comparison.exam_panel_xgboost_50k_step_pr_auc')}).",
            ]
            if (tbl_s2_pred and LC_AUDIT_JSON.exists())
            else []
        ),
        *(
            [
                "- **Gepaarter Multi-Seed-Nachlauf des kalibrierten `AP 13`-`Exam-GRU` (`AP 14.9`, $R = $ "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'n_completed_seeds', decimals=0)} identische Stage-2-Seeds `20000..20019`, `stage2_exam_gru_v57_summary.json`):** "
                + "Auf denselben `20` Populationen kehrt der kalibrierte `PyTorch Exam-GRU` (`0` Undertraining-Warnungen) den Rückstand gegenüber Default-`Exam-Panel XGBoost` in sämtlichen Schritt-Metriken um: `Step ROC-AUC` "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_gru_roc_auc.mean', bold=True)} vs. "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_xgboost_roc_auc.mean')} ($\\Delta = $ "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.delta_gru_minus_xgb_auc.mean', signed=True)}, positiv in "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.delta_gru_minus_xgb_auc.share_gt_0_pct', decimals=0, suffix=' %')} der Seeds), `Step PR-AUC` "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_gru_pr_auc.mean', bold=True)} vs. "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_xgboost_pr_auc.mean')} ($\\Delta = $ "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.delta_gru_minus_xgb_pr_auc.mean', signed=True, bold=True)}, positiv in "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.delta_gru_minus_xgb_pr_auc.share_gt_0_pct', decimals=0, suffix=' %')} der Seeds) und `Step BSS` "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_gru_bss.mean', bold=True)} vs. "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_xgboost_bss.mean')} ($\\Delta = $ "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.delta_gru_minus_xgb_bss.mean', signed=True)}, positiv in "
                + f"{_pv(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.delta_gru_minus_xgb_bss.share_gt_0_pct', decimals=0, suffix=' %')}).",
            ]
            if STAGE2_GRU_V57_JSON.exists()
            else []
        ),
        *(
            [
                "- **Fairness-Kontrolle mit symmetrischem Hyperparameter-Tuning für `Exam-Panel XGBoost` (`AP 15.6`, "
                + f"{_pv(FAIR_XGB_50K_JSON, 'tuning_grid_size', decimals=0)}-Config-Grid mit Val-Early-Stopping auf `S01_baseline`, `N = 50.000`):** "
                + "Um zu prüfen, ob der `Exam-GRU`-Vorsprung aus echter Sequenzmodellierung oder primär aus stärkerem Rezept-Tuning stammt, wurde `Exam-Panel XGBoost` auf demselben `70/15/15`-Split über "
                + f"{_pv(FAIR_XGB_50K_JSON, 'tuning_grid_size', decimals=0)} Konfigurationen strikt nach `Val-Logloss` selektiert (`fair_xgb_tuning_50k_summary.json`): Das Val-Tuning verbessert `XGBoost` von Default (`Step ROC-AUC` "
                + f"{_pv(FAIR_XGB_50K_JSON, 'default_xgb.step_roc_auc')}, `Step PR-AUC` "
                + f"{_pv(FAIR_XGB_50K_JSON, 'default_xgb.step_pr_auc')}, `Step BSS` "
                + f"{_pv(FAIR_XGB_50K_JSON, 'default_xgb.step_bss')}) auf `Step ROC-AUC` "
                + f"{_pv(FAIR_XGB_50K_JSON, 'tuned_xgb.step_roc_auc', bold=True)}, `Step PR-AUC` "
                + f"{_pv(FAIR_XGB_50K_JSON, 'tuned_xgb.step_pr_auc', bold=True)} und `Step BSS` "
                + f"{_pv(FAIR_XGB_50K_JSON, 'tuned_xgb.step_bss', bold=True)} (`best_n_trees` = "
                + f"{_pv(FAIR_XGB_50K_JSON, 'tuned_xgb.best_n_trees', decimals=0)}). Gegenüber dem kalibrierten `50k`-`Exam-GRU` (`Step ROC-AUC` "
                + f"{_pv(FAIR_XGB_50K_JSON, 'comparison.calibrated_exam_gru_50k.step_roc_auc')}, `Step PR-AUC` "
                + f"{_pv(FAIR_XGB_50K_JSON, 'comparison.calibrated_exam_gru_50k.step_pr_auc')}, `Step BSS` "
                + f"{_pv(FAIR_XGB_50K_JSON, 'comparison.calibrated_exam_gru_50k.step_bss')}) verbleibt eine Differenz `GRU − Tuned-XGB` von "
                + f"$\\Delta\\text{{ROC}} = $ {_pv(FAIR_XGB_50K_JSON, 'comparison.delta_gru_minus_tuned_xgb.step_roc_auc', signed=True)}, "
                + f"$\\Delta\\text{{PR}} = $ {_pv(FAIR_XGB_50K_JSON, 'comparison.delta_gru_minus_tuned_xgb.step_pr_auc', signed=True, bold=True)} und "
                + f"$\\Delta\\text{{BSS}} = $ {_pv(FAIR_XGB_50K_JSON, 'comparison.delta_gru_minus_tuned_xgb.step_bss', signed=True)}."
                + (
                    " Im gepaarten Multi-Seed-Vergleich über $R = $ "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'n_paired_seeds_with_gru', decimals=0)} identische Seeds (`fair_xgb_tuning_R20_summary.json`, `git_dirty_code = false`) schließt das `36`-Config-Val-Tuning den Abstand in `Step ROC-AUC` bis zum statistischen Gleichstand (`Tuned-XGB` "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.tuned_xgb_roc_auc.mean')} vs. `GRU` "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.calibrated_gru_roc_auc.mean')}, $\\Delta = $ "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_roc_auc.mean', signed=True)}, 95%-KI "
                    + f"{_ci_pair(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_roc_auc.ci95_mean.0', 'metrics.delta_gru_minus_tuned_xgb_roc_auc.ci95_mean.1', decimals=4, signed=True)}), während der rekurrente `Exam-GRU` auf der seltenen Ereignis-Präzision und Kalibrierung konsistent vorn bleibt: `Step PR-AUC` "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.calibrated_gru_pr_auc.mean', bold=True)} vs. `Tuned-XGB` "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.tuned_xgb_pr_auc.mean')} ($\\Delta = $ "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_pr_auc.mean', signed=True, bold=True)}, 95%-KI "
                    + f"{_ci_pair(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_pr_auc.ci95_mean.0', 'metrics.delta_gru_minus_tuned_xgb_pr_auc.ci95_mean.1', decimals=4, signed=True)}, positiv in "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_pr_auc.share_gt_0_pct', decimals=0, suffix=' %')} der Seeds) und `Step BSS` "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.calibrated_gru_bss.mean', bold=True)} vs. "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.tuned_xgb_bss.mean')} ($\\Delta = $ "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_bss.mean', signed=True, bold=True)}, 95%-KI "
                    + f"{_ci_pair(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_bss.ci95_mean.0', 'metrics.delta_gru_minus_tuned_xgb_bss.ci95_mean.1', decimals=4, signed=True)}, positiv in "
                    + f"{_pv(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_bss.share_gt_0_pct', decimals=0, suffix=' %')})."
                    if FAIR_XGB_R20_JSON.exists()
                    else ""
                ),
            ]
            if FAIR_XGB_50K_JSON.exists()
            else []
        ),
        *([ "\n" + single_dl_note ] if single_dl_note else []),
        "",
        "### 3.1 Familie 1 & 5: Statische Landmark-Prognose ($t_0 = 2$) & 3-Wege-Repräsentationsvergleich",
        "",
        f"Auf dem kanonischen Test-Split ($N_{{\\text{{test}}}} = $ {_pv(_dl_single_metric('landmark_xgboost_standard_flat_metrics.json'), 'n_samples', decimals=0, thousand_sep=False)}, Dropout-Basisrate $\\pi_0 = $ {_pv(_dl_single_metric('landmark_xgboost_standard_flat_metrics.json'), 'dropout_prevalence_pi0', decimals=2, scale=100.0, suffix=' %')}) zeigt sich für die binäre Abbruchprognose:",
        "",
        tbl_lm_bin,
        *(
            [
                "",
                "- **Competing-Risk-Kalibrierung (`Aalen-Johansen CIF`) für `Landmark DeepSurv` auf `DGP V5.1` (`AP 12.1`):** "
                + (
                    "In der eingefrorenen `DGP V5.0`-Einzelmodelltabelle oben berechnete `Landmark DeepSurv` das Horizontrisiko noch als "
                    if single_dl_is_v50_fallback
                    else "Vor `AP 12.1` berechnete `Landmark DeepSurv` das Horizontrisiko als "
                )
                + "hypothetisches Netto-Risiko $1 - \\exp(-H_{0,\\text{drop}}(16)\\,e^{\\eta_i})$, das den konkurrierenden Studienabschluss in Semester 6–9 ignoriert und dadurch die kumulative Abbruchwahrscheinlichkeit systematisch überschätzt. Auf `DGP V5.1` (`S01_baseline`, $N_{\\text{test}} = $ "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'n_test_students', decimals=0, thousand_sep=False)}, Basisrate $\\pi_0 = $ "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'dropout_prevalence_pi0', decimals=2, scale=100.0, suffix=' %')}) überschätzt die naive Breslow-Formel das mittlere Risiko auf "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'naive_net_risk_calibration.mean_predicted_risk', decimals=2, scale=100.0, suffix=' %')} (`BSS` = "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'naive_net_risk_calibration.brier_skill_score')}, `Brier` = "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'naive_net_risk_calibration.brier_score')}), während die diskrete **Aalen-Johansen Competing-Risk `CIF`** (`estimate_competing_risk_cif_tau`) ein mittleres Risiko von "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'cif_calibration.mean_predicted_risk', decimals=2, scale=100.0, suffix=' %')} liefert und den **Brier Skill Score (`BSS`)** um "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'delta_cif_minus_naive_bss', signed=True)} auf "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'cif_calibration.brier_skill_score', bold=True)} (`Brier` = "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'cif_calibration.brier_score')}, `ROC-AUC` = "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'cif_calibration.roc_auc')}) anhebt — nahezu identisch zum `Landmark Binary MLP` (`BSS` = "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'landmark_binary_mlp_reference.brier_skill_score')}, `Brier` = "
                + f"{_pv(DEEPSURV_CIF_V51_JSON, 'landmark_binary_mlp_reference.brier_score')}).",
            ]
            if DEEPSURV_CIF_V51_JSON.exists()
            else []
        ),
        "",
        "**Hurdle Stage 2 — Konditionale Abschlussnoten-Regression (`graduates_only=True`):**",
        "",
        tbl_lm_reg,
        "",
        "**Familie 5 (`F5.1`) — Strikter Zero-Leakage 3-Wege-Vergleich (5-Fold Basis-Aligned OOF Exam-Transformer):**",
        "",
        tbl_f51,
        "",
        "- **Einordnung GBDT vs. Sequenz-Embedding an $t_0 = 2$:** Nach Behebung der 5-Fold-Rotationsinkompatibilität mittels Ridge-Procrustes-Ausrichtung erreicht das reine 64-D-Prüfungs-Embedding bereits ein $R^2$ von "
        f"{_pv(f51_json, 'paired_variants.embedding_only_64d.grad_r2')}. Auf den kompakten zwei Anfangssemestern schöpfen die domänenspezifischen 16-D-Tabellenmerkmale (`tabular_only_16d`, $R^2 = $ "
        f"{_pv(f51_json, 'paired_variants.tabular_only_16d.grad_r2')}) die beobachtbare Information jedoch bereits aus (`hybrid_concat_80d` $\\Delta R^2 = $ "
        f"{_pv(f51_json, 'delta_hybrid_vs_tabular_r2', decimals=4, signed=True)}).",
        "",
        "### 3.2 Familie 2 & 3: Longitudinale Counting-Process-Panels & 3D-Sequenz-Survival",
        "",
        tbl_long,
        "",
        "- **Differenzierte Einordnung GBDT vs. 3D-Sequenzmodelle:** Auf dem aggregierten Semester-Panel liegen `XGBoost` ("
        f"{_pv(_dl_single_metric('semester_panel_xgboost_standard_prev_metrics.json'), 'roc_auc')}) und `PyTorch Semester Survival GRU` ("
        f"{_pv(_dl_single_metric('torch_semester_gru_standard_prev_metrics.json'), 'roc_auc')}) gleichauf. Einen konsistenten Vorteil zeigen 3D-Sequenzmodelle in zwei klar abgegrenzten Situationen: (a) im **notenblinden Modus (`gradeblind`)**, in dem `PyTorch Exam Transformer Regressor` ($R^2 = $ "
        f"{_pv(_dl_single_metric('torch_exam_transformer_regressor_gradeblind_prev_metrics.json'), 'r2')}) das statische `gradeblind`-`XGBoost` ($R^2 = $ "
        f"{_pv(_dl_single_metric('landmark_xgboost_regressor_gradeblind_flat_metrics.json'), 'r2')}) über die längere Belegungs- und Fehlversuchstrajektorie schlägt (DGP-V5.1-Multi-Seed-Mittel über $R=20$ Seeds: $\\Delta R^2 = $ "
        f"{_pv(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.delta_transformer_minus_xgb_r2.mean', signed=True)}), wobei sich dieser Vorsprung auf exakt derselben $t_0 = 2$-Kohorte unter **verdoppeltem Einzelprüfungsrauschen (`S08_noise_double`)** auf "
        f"{_pc('tr - xgb', {'tr': (CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_transformer_reg_gradeblind.r2'), 'xgb': (CONTRAST_JSON, 'scenarios.S08_noise_double.landmark_xgboost_regressor_gradeblind.r2')}, decimals=4, signed=True)} mehr als verdoppelt (`Exam Transformer gradeblind` $R^2 = $ "
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_transformer_reg_gradeblind.r2')} vs. `Landmark XGBoost gradeblind` "
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.landmark_xgboost_regressor_gradeblind.r2')}; bei `S07_noise_half`: "
        f"{_pv(CONTRAST_JSON, 'scenarios.S07_noise_half.torch_exam_transformer_reg_gradeblind.r2')} vs. "
        f"{_pv(CONTRAST_JSON, 'scenarios.S07_noise_half.landmark_xgboost_regressor_gradeblind.r2')}), sowie (b) auf dem **gleichen Prüfungs-Survival-Panel** unter `S08_noise_double`, wo `PyTorch Exam-GRU` (`Step ROC-AUC` "
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_gru_prev_standard.roc_auc')}, Rückgang gegenüber `S07_noise_half` "
        f"{_pv(CONTRAST_JSON, 'scenarios.S07_noise_half.torch_exam_gru_prev_standard.roc_auc')}) durch zeitliche Glättung zu `Exam-Panel XGBoost` ("
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.exam_panel_xgboost.roc_auc')}, `S07_noise_half`: "
        f"{_pv(CONTRAST_JSON, 'scenarios.S07_noise_half.exam_panel_xgboost.roc_auc')}) aufschließt.",
        "",
        "### 3.3 Familie 4: Autoregressive Next-Exam Dual-Head Prognose ($w_{ik} = 1/K_i$)",
        "",
        tbl_f4,
        "",
        "- **Konkurrenzfähigkeit statt DL-Überlegenheit bei der Einzelklausur-Prognose:** Beim nächsten Prüfungserfolg liegen `Next-Exam XGBoost` (`Pass ROC-AUC` "
        f"{_pv(_dl_single_metric('next_exam_xgboost_pass_standard_prev_metrics.json'), 'roc_auc')}, `Grade R²` "
        f"{_pv(_dl_single_metric('next_exam_xgboost_grade_standard_prev_metrics.json'), 'r2')}) und `PyTorch Next-Exam GRU` (`Pass ROC-AUC` "
        f"{_pv(_dl_single_metric('torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json'), 'roc_auc')}, `Grade R²` "
        f"{_pv(_dl_single_metric('torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json'), 'r2')}) praktisch gleichauf (`XGBoost` liegt im DGP-V5.1-Multi-Seed-Vergleich über $R=20$ Seeds im Mittel um "
        f"{_pv(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.next_exam_dual_head.delta_gru_minus_xgb_r2.mean', signed=True)} in $R^2$ leicht vorn; auch bei halbiertem Prüfungsrauschen `S07_noise_half` liegen die GRU mit "
        f"{_pv(CONTRAST_JSON, 'scenarios.S07_noise_half.torch_autoregressive_next_exam_gru.grade_r2')} und `XGBoost` mit "
        f"{_pv(CONTRAST_JSON, 'scenarios.S07_noise_half.next_exam_xgboost.grade_r2')} gleichauf).",
        *([sec_34_uci_anchor] if sec_34_uci_anchor else []),
        *([sec_35_oulad_anchor] if sec_35_oulad_anchor else []),
        "",
        "---",
        "",
        "## 4. Framework-Vergleich Keras 3 vs. PyTorch 2.x & Gezielte Teil-Ablation",
        "",
        "### 4.1 Direkter Paarvergleich äquivalenter Keras-3- und PyTorch-2.x-Architekturen",
        "",
        tbl_parity,
        "",
        f"### 4.2 Gezielte faktorielle Teil-Ablation auf {abl_dgp_label} (`AP 8.3` & `AP 10.7`)",
        "",
        tbl_abl,
        *(["", render_manifest_footer(ABL_V5_JSON.parent / "run_manifest.json", project_root=PROJECT_ROOT)] if (ABL_V5_JSON.parent / "run_manifest.json").exists() else []),
        "",
        "- **Kontrollierte 4-Faktor-Paare vs. parameteridentischer Strict Twin (`tests/test_comparison_contracts.py`):** Die Läufe `R0–R11` bilden einen gezielten Pfad plus den $2 \\times 2 \\times 2$-Teilwürfel (`Framework × LayerNorm × Optimierer`) auf `gather + logits`. Im Einzellauf (`seed = 42`) weichen `R10` (Keras `post_ln + logits + adam_fix`, "
        f"{_pv(ABL_V5_JSON, 'R10.param_count', decimals=0, thousand_sep=True)} Parameter ohne `seq_proj`, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R10.grade_r2_score')}, `Pass ROC-AUC` "
        f"{_pv(ABL_V5_JSON, 'R10.pass_roc_auc')}) und `R11` (PyTorch `post_ln + logits + adam_fix`, "
        f"{_pv(ABL_V5_JSON, 'R11.param_count', decimals=0, thousand_sep=True)} Parameter mit `seq_proj`, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R11.grade_r2_score')}, `Pass ROC-AUC` "
        f"{_pv(ABL_V5_JSON, 'R11.pass_roc_auc')}) in $R^2$ noch um "
        f"$\\Delta R^2 = $ {_pc('r11 - r10', {'r11': (ABL_V5_JSON, 'R11.grade_r2_score'), 'r10': (ABL_V5_JSON, 'R10.grade_r2_score')}, decimals=4, signed=True)} "
        "voneinander ab; erst das schicht- und parameteridentische Zwillingspaar `R12`/`R13` (je "
        f"{_pv(ABL_V5_JSON, 'R12.param_count', decimals=0, thousand_sep=True)} Parameter, symmetrisch fixierte CPU-Threads) isoliert den reinen Framework-Unterschied. "
        "Innerhalb von PyTorch zeigt sich zugleich der deutliche lokale Effekt der Normalisierungsplatzierung zwischen `R7` (`post_ln`, "
        f"{_pv(ABL_V5_JSON, 'R7.grade_r2_score')}) und `R5` (`pre_ln`, "
        f"{_pv(ABL_V5_JSON, 'R5.grade_r2_score')}, $\\Delta R^2 = $ "
        f"{_pc('r5 - r7', {'r5': (ABL_V5_JSON, 'R5.grade_r2_score'), 'r7': (ABL_V5_JSON, 'R7.grade_r2_score')}, decimals=4, signed=True)}), "
        "wobei die lineare Eingangsprojektion (`Linear -> 64`) vor der GRU bei `pre_ln` (`R5`, `R8` vs. `R4`, `R3`) stärker dämpfend wirkt als der direkte GRU-Eingang in Keras."
        + twin_v51_block,
        "",
        "---",
        "",
        "## 5. Sensitivitätsgitter (`S01–S16 × 10 Welten`) & Cross-Szenario-Evaluation",
        "",
        "### 5.1 Kontrafaktische Ground Truth & `Welt I`-Zerlegung über alle 16 Szenarien (`8.000.000` Verläufe, Endpunkt `y_noncompletion_h16`)",
        "",
        tbl_grid,
        "",
        "- **Spannweite & Interne Konsistenzprobe (`S11_rct_calibrated`):** Über alle 16 Szenarien reicht die wahre Gesamtrisikoreduktion (`Welt A` vs. `Welt B`) von "
        + (lambda mi, mid, ma, mad: (
            f"{_pv(GRID_JSON, f'{mi}.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} (`{mid}`) bis "
            f"{_pv(GRID_JSON, f'{ma}.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} (`{mad}`). "
        ))(*_grid_arr_min_max_indices(GRID_JSON))
        + "In `S11_rct_calibrated` (`rct_support_uptake = True`, keine Selbstselektion) ergibt der Differenztest zwischen `Welt A` und `Welt I` exakt "
        f"{_pv(GRID_JSON, '10.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} — "
        "eine direkte numerische Bestätigung der dynamischen Volumenkalibrierung von `Welt I`.",
        "",
        "### 5.2 Tabellarischer Kausal- & Policy-Targeting-Sweep über `S01–S16`",
        "",
        sec_52_body,
        "",
        f"### 5.3 Vorhersage- & Deep-Causal-Suite auf den 5 Kontrastszenarien (`S07, S08, S11, S02, S03`, {'DGP V5.1' if CONTRAST_IS_V51 else 'DGP V5.0'})",
        "",
        sec_53_body,
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        f"| Dokument | Themenbereich | Bezug zur V{PKG_MAJOR_MINOR}-Gesamtsynopse |",
        "| :--- | :--- | :--- |",
        "| [Kausalarchitektur & Rückkopplungslogik DGP V5.1](../04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Simulator-Theorie | Strukturelle Rolle und Rückkopplung der drei Förderkanäle (`fachlich`, `ueberfachlich`, `psychosozial`) |",
        "| [Übersicht Selektionsbias-Kontrolle & Feature-Experimente](../04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) | Kausale Diagnose | 7-stufiger Vergleich von statischen, zeitgleichen, verzögerten und `oracle`-Features auf `S00` und `S01` |",
        "| [DeepSurv, Competing Risks (`CIF`) & `PyCox`](../04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md) | Survival-Methodik | Mathematische Herleitung der `Aalen-Johansen CIF`-Kalibrierung gegenüber naivem Breslow-Risiko und `PyCox`-Vergleich |",
        "| [Limitationen & Future Work](../../LIMITATIONEN_FUTURE_WORK.md) | Methodische Grenzen & Ausblick | Simulator-Grenzen, 3-Zustands-Endpunkte, Ex-ante/Ex-post-Grenzen, `Welt I_vol` und `Realism-Mode`-Netzwerkausblick |",
        "| [Revisions-Berichtsheft Zahlen & Prosa](audit_berichtsheft_zahlen_und_prosa.md) | Qualitätssicherung (`AP 0` – `AP 17`) | Zentrales Prüfprotokoll aller `@prov`-Ausweise, Estimand-Verträge und Prosa-Korrekturen |",
        "| [Modell-Gegenüberstellung DGP V4.1 vs. DGP V5.0](modell_gegenueberstellung_v41_vs_v50.md) | Versionsvergleich | Historischer Direktvergleich der Simulator- und Modellmetriken zwischen V4.1 und V5.0 |",
        "| [Executive Summary (EN)](../EXECUTIVE_SUMMARY_EN.md) | Kurzfassung (Englisch) | Kompakte englischsprachige Synthese der Kausal-, Policy- und Benchmark-Befunde |",
        "| [Master-Synopse V4.2 (Archiv)](master_synopse_v4_gesamt.md) | Projektgeschichte | Historischer Archivstand der V4.1/V4.2-Sensitivitätsanalyse |",
        "",
    ]

    out_md = PROJECT_ROOT / "docs" / "03_evaluations_and_benchmarks" / "master_synopse_v5_gesamt.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    return out_md


# =============================================================================
# 2. Bereinigter Versionsvergleich (`modell_gegenueberstellung_v41_vs_v50.md`)
# =============================================================================

def render_v41_vs_v50_comparison() -> Path:
    gt_v5 = V50_M / "causal_ground_truth_benchmark.json"
    v5_manifest = V50_OUT / "run_manifest.json"

    # 1. Universes A-H comparison
    u_rows: List[List[str]] = []
    u_labels = [
        ("A", "Full Support (Alle 3 Kanäle aktiv)"),
        ("B", "No Support (Kontrafaktische Nullwelt)"),
        ("C", "Knockout: Ohne fachlichen Support"),
        ("D", "Knockout: Ohne überfachlichen Support"),
        ("E", "Knockout: Ohne psychosozialen Support"),
        ("F", "Stand-Alone: Nur fachlicher Support"),
        ("G", "Stand-Alone: Nur überfachlicher Support"),
        ("H", "Stand-Alone: Nur psychosozialer Support"),
    ]
    for uk, ulab in u_labels:
        d4 = _pv(V4_GT, f"simulator_ground_truth.dropout_rates.{uk}", decimals=2, scale=100.0, suffix=" %")
        d5 = _pv(gt_v5, f"simulator_ground_truth.dropout_rates.{uk}", decimals=2, scale=100.0, suffix=" %", bold=(uk in ("A", "B")))
        delta = _pc(
            "(v5 - v4) * 100",
            {"v5": (gt_v5, f"simulator_ground_truth.dropout_rates.{uk}"), "v4": (V4_GT, f"simulator_ground_truth.dropout_rates.{uk}")},
            decimals=2,
            signed=True,
            suffix=" pp",
        )
        rr4 = "1,0000<!-- @prov-const: referenz -->" if uk == "B" else _pc(
            "u / b",
            {"u": (V4_GT, f"simulator_ground_truth.dropout_rates.{uk}"), "b": (V4_GT, "simulator_ground_truth.dropout_rates.B")},
            decimals=4,
        )
        rr5 = "1,0000<!-- @prov-const: referenz -->" if uk == "B" else _pc(
            "u / b",
            {"u": (gt_v5, f"simulator_ground_truth.dropout_rates.{uk}"), "b": (gt_v5, "simulator_ground_truth.dropout_rates.B")},
            decimals=4,
            bold=(uk == "A"),
        )
        u_rows.append([f"`Universum {uk}`", ulab, d4, d5, delta, rr4, rr5])

    tbl_u = render_markdown_table(
        ["Universum", "Support-Regime", "Dropout V4.1", "Dropout V5.0", "$\\Delta$ (V5.0 − V4.1)", "RR vs. `B` (V4.1)", "RR vs. `B` (V5.0)"],
        u_rows,
        alignments=["left", "left", "right", "right", "right", "right", "right"],
    )

    # 2. Predictive Model Comparison V4.1 vs V5.0 (including BSS!)
    pred_specs = [
        ("Landmark Logistic Hazard (`standard`)", "Keras 3", V4_M / "logistic_hazard_landmark_standard_flat_metrics.json", V50_M / "logistic_hazard_landmark_standard_flat_metrics.json", "roc_auc"),
        ("Landmark Breslow DeepSurv ($\\tau=16$, `standard`)", "Keras 3", V4_M / "deep_survival_standard_flat_metrics.json", V50_M / "deep_survival_standard_flat_metrics.json", "roc_auc"),
        ("Landmark MLP Classifier (`standard`)", "Keras 3", V4_M / "mlp_baseline_standard_flat_metrics.json", V50_M / "mlp_baseline_standard_flat_metrics.json", "roc_auc"),
        ("Landmark MLP Classifier (`gradeblind`)", "Keras 3", V4_M / "mlp_baseline_gradeblind_flat_metrics.json", V50_M / "mlp_baseline_gradeblind_flat_metrics.json", "roc_auc"),
        ("Extended Cox `PHReg` (`standard`)", "Statsmodels", V4_M / "extended_cox_panel_standard_prev_metrics.json", V50_M / "extended_cox_panel_standard_prev_metrics.json", "test_roc_auc"),
        ("Extended Cox `PHReg` (`oracle`)", "Statsmodels", V4_M / "extended_cox_panel_oracle_prev_metrics.json", V50_M / "extended_cox_panel_oracle_prev_metrics.json", "test_roc_auc"),
        ("PyTorch Logistic Hazard (`standard`)", "PyTorch 2.x", V4_M / "torch_logistic_hazard_standard_prev_metrics.json", V50_M / "torch_logistic_hazard_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch Extended CoxPH (`standard`)", "PyTorch 2.x", V4_M / "torch_coxph_extended_standard_prev_metrics.json", V50_M / "torch_coxph_extended_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch CoxTime (`standard`)", "PyTorch 2.x", V4_M / "torch_coxtime_standard_prev_metrics.json", V50_M / "torch_coxtime_standard_prev_metrics.json", "roc_auc"),
        ("Keras Semester Survival GRU (`standard`)", "Keras 3", V4_M / "recurrent_survival_gru_prev_standard_prev_metrics.json", V50_M / "recurrent_survival_gru_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch Semester Survival GRU (`standard`)", "PyTorch 2.x", V4_M / "torch_semester_gru_standard_prev_metrics.json", V50_M / "torch_semester_gru_standard_prev_metrics.json", "roc_auc"),
        ("Keras Exam Survival GRU (`standard`)", "Keras 3", V4_M / "recurrent_exam_survival_prev_standard_prev_metrics.json", V50_M / "recurrent_exam_survival_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch Exam Survival GRU (`standard`)", "PyTorch 2.x", V4_M / "torch_exam_gru_standard_prev_metrics.json", V50_M / "torch_exam_gru_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch Dynamic DeepHit (`standard`)", "PyTorch 2.x", V4_M / "torch_dynamic_deephit_standard_prev_metrics.json", V50_M / "torch_dynamic_deephit_standard_prev_metrics.json", "roc_auc"),
    ]
    p_rows: List[List[str]] = []
    for label, fw, j4, j5, mkey in pred_specs:
        with open(j4, "r", encoding="utf-8") as f:
            d4 = json.load(f)
        with open(j5, "r", encoding="utf-8") as f:
            d5 = json.load(f)
        bss4 = _pv(j4, "brier_skill_score") if d4.get("brier_skill_score") is not None else "null"
        bss5 = _pv(j5, "brier_skill_score") if d5.get("brier_skill_score") is not None else "null"
        p_rows.append([
            label,
            fw,
            _pv(j4, mkey),
            _pv(j5, mkey, bold=True),
            _pc("(b - a) * 100", {"b": (j5, mkey), "a": (j4, mkey)}, decimals=2, signed=True, suffix=" pp"),
            bss4,
            bss5,
        ])
    tbl_pred = render_markdown_table(
        ["Modell & Modus", "Framework", "ROC-AUC V4.1", "ROC-AUC V5.0", "$\\Delta$ ROC-AUC", "BSS V4.1", "BSS V5.0"],
        p_rows,
        alignments=["left", "center", "right", "right", "right", "right", "right"],
    )

    # 3. Regression & Next-Exam comparison
    reg_specs = [
        ("Landmark MLP Regressor (`standard`)", "Keras 3", V4_M / "mlp_regression_standard_flat_metrics.json", V50_M / "mlp_regression_standard_flat_metrics.json", "r2"),
        ("Landmark MLP Regressor (`gradeblind`)", "Keras 3", V4_M / "mlp_regression_gradeblind_flat_metrics.json", V50_M / "mlp_regression_gradeblind_flat_metrics.json", "r2"),
        ("Keras Exam Transformer Regressor (`gradeblind`)", "Keras 3", V4_M / "deep_exam_transformer_regressor_gradeblind_prev_metrics.json", V50_M / "deep_exam_transformer_regressor_gradeblind_prev_metrics.json", "r2"),
        ("PyTorch Exam Transformer Regressor (`gradeblind`)", "PyTorch 2.x", V4_M / "torch_exam_transformer_regressor_gradeblind_prev_metrics.json", V50_M / "torch_exam_transformer_regressor_gradeblind_prev_metrics.json", "r2"),
        ("Keras Next-Exam Dual-Head GRU (`standard`)", "Keras 3", V4_M / "autoregressive_next_exam_dual_head_grade_standard_flat_metrics.json", V50_M / "autoregressive_next_exam_dual_head_grade_standard_flat_metrics.json", "r2"),
        ("PyTorch Next-Exam Dual-Head GRU (`standard`)", "PyTorch 2.x", V4_M / "torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json", V50_M / "torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json", "r2"),
        ("PyTorch Next-Exam Dual-Head Transformer (`standard`)", "PyTorch 2.x", V4_M / "torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json", V50_M / "torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json", "r2"),
    ]
    r_rows: List[List[str]] = []
    for label, fw, j4, j5, mkey in reg_specs:
        with open(j4, "r", encoding="utf-8") as f:
            d4 = json.load(f)
        with open(j5, "r", encoding="utf-8") as f:
            d5 = json.load(f)
        k4 = mkey if mkey in d4 else "r2_score"
        k5 = mkey if mkey in d5 else "r2_score"
        r_rows.append([
            label,
            fw,
            _pv(j4, k4),
            _pv(j5, k5, bold=True),
            _pc("b - a", {"b": (j5, k5), "a": (j4, k4)}, decimals=4, signed=True),
            _pv(j4, "rmse"),
            _pv(j5, "rmse"),
        ])
    tbl_reg = render_markdown_table(
        ["Regressions- / Dual-Head-Modell", "Framework", "$R^2$ V4.1", "$R^2$ V5.0", "$\\Delta R^2$", "RMSE V4.1", "RMSE V5.0"],
        r_rows,
        alignments=["left", "center", "right", "right", "right", "right", "right"],
    )

    lines = [
        "---",
        "created: 2026-10-18",
        "last_updated: 2026-12-11",
        "status: abgeschlossen",
        "tags: [benchmark, v4.1, v5.0, dgp-comparison, keras, pytorch, survival, causal-inference, provenance]",
        "---",
        "",
        "<!-- @prov-historical-doc: Historischer Direktvergleich DGP V4.1 vs. DGP V5.0 -->",
        "",
        "# Systematische Modell-Gegenüberstellung: DGP V4.1 vs. DGP V5.0",
        "",
        "> [!IMPORTANT]",
        "> **Synthetischer Geltungsbereich & Revisionsstand V5.2 (`AP 0`):**  ",
        "> Dieses Dokument vergleicht die Ergebnisse des **synthetischen Studierendensimulators** zwischen dem Vorgängerstand **DGP V4.1** (`outputs/_archive/S01_baseline_post_refactor/`) und dem rekalibrierten **DGP V5.0** (`outputs/_archive/S01_baseline_v5/`, 43/43 Benchmark-Schritte inkl. `XGBoost`/`HistGBDT`, exaktem $\\tau=16$ Landmark-DeepSurv und Ridge-Procrustes-Basis-Alignment). Alle Kennzahlen beschreiben ausschließlich Eigenschaften der simulierten Modellwelten und sind vollständig mit `@prov`-Ausweisen hinterlegt. Für die vollständige DGP-V5.1-Auswertung inklusive `Welt I`, Outcome-Response-Typen, $t_0=2$ Policy-Targeting und $R=50$ Multi-Seed-Studie siehe **[`master_synopse_v5_gesamt.md`](master_synopse_v5_gesamt.md)**.",
        "",
        "---",
        "",
        "## 1. Kontrafaktische Simulator-Ground-Truth: DGP V4.1 vs. DGP V5.0 (`N = 50.000`)",
        "",
        "In DGP V5.0 wurden drei zentrale Strukturparameter in `config.py` und `engine.py` gegenüber V4.1 rekalibriert ([`config_audit_und_v5_roadmap.md`](../04_causal_and_simulation/config_audit_und_v5_roadmap.md)): (1) Aufhebung des Varianzkollapses der Startmotivation (`kappa_motivation`: `20.0` $\\to$ `9.0`), (2) Einführung der stetigen Zero-Inflated-Beta-Erwerbstätigkeit (`erwerb_p_zero = 0.37` nach 22. DSW-Sozialerhebung) sowie (3) fachspezifische Geschlechterquoten nach Destatis und exakte Parametrisierung von `hzb_referenz_note = 2.5`.",
        "",
        tbl_u,
        "",
        render_manifest_footer(v5_manifest, project_root=PROJECT_ROOT),
        "",
        "- **Stabile relative Schutzwirkung bei geringerer Basis-Überlast:** Durch den höheren Anteil nicht-erwerbstätiger Vollzeitstudierender (`erwerb_p_zero = 0.37`) sinkt die Basis-Abbruchquote in `Universum B` von "
        f"{_pv(V4_GT, 'simulator_ground_truth.dropout_rates.B', decimals=2, scale=100.0, suffix=' %')} auf "
        f"{_pv(gt_v5, 'simulator_ground_truth.dropout_rates.B', decimals=2, scale=100.0, suffix=' %')}, während das Gesamtrisiko-Verhältnis `Universum A / B` mit "
        f"{_pv(gt_v5, 'simulator_ground_truth.knockout_rr.total_A_vs_B', bold=True)} gegenüber V4.1 ("
        f"{_pv(V4_GT, 'simulator_ground_truth.knockout_rr.total_A_vs_B')}) nahezu invariant bleibt.",
        "",
        "---",
        "",
        "## 2. Prädiktive Diskrimination & Kalibrierung (inkl. Brier Skill Score `BSS`)",
        "",
        "Da die niedrigere Abbruch-Basisrate in DGP V5.0 den rohen Brier Score bereits mechanisch senkt, wird die Wahrscheinlichkeitskalibrierung neben der Diskrimination (`ROC-AUC`) über den prävalenzbereinigten **Brier Skill Score (`BSS`)** bewertet:",
        "",
        tbl_pred,
        "",
        "- **Behebung des Landmark-DeepSurv-Summenfehlers ($\\tau = 16$):** Im Landmark-Modell `deep_survival` sprang `ROC-AUC` von "
        f"{_pv(V4_M / 'deep_survival_standard_flat_metrics.json', 'roc_auc')} auf "
        f"{_pv(V50_M / 'deep_survival_standard_flat_metrics.json', 'roc_auc', bold=True)} (`BSS` von "
        f"{_pv(V4_M / 'deep_survival_standard_flat_metrics.json', 'brier_skill_score')} auf "
        f"{_pv(V50_M / 'deep_survival_standard_flat_metrics.json', 'brier_skill_score', bold=True)}), nachdem die fehlerhafte Summierung kumulativer Basis-Hazards durch die Auswertung am festen Horizont $H_0(\\tau = 16)$ ersetzt wurde.",
        "- **Breitere latente Motivationsstreuung (`kappa_motivation = 9.0`):** Im Großteil der dynamischen Panel- und Sequenzmodelle steigt die Trennschärfe in DGP V5.0 moderat an (z. B. `Extended Cox oracle` um "
        f"{_pc('(b - a) * 100', {'b': (V50_M / 'extended_cox_panel_oracle_prev_metrics.json', 'test_roc_auc'), 'a': (V4_M / 'extended_cox_panel_oracle_prev_metrics.json', 'test_roc_auc')}, decimals=2, signed=True, suffix=' pp')} und `Keras Exam Survival GRU` um "
        f"{_pc('(b - a) * 100', {'b': (V50_M / 'recurrent_exam_survival_standard_prev_metrics.json', 'roc_auc'), 'a': (V4_M / 'recurrent_exam_survival_prev_standard_prev_metrics.json', 'roc_auc')}, decimals=2, signed=True, suffix=' pp')}).",
        "",
        "---",
        "",
        "## 3. Abschlussnoten-Regression (Hurdle Stage 2) & Next-Exam Autoregression",
        "",
        tbl_reg,
        "",
        "- **Erwarteter `gradeblind`-Effekt bei höherer Motivationsdispersion:** Weil die individuelle Motivation unter `kappa_motivation = 9.0` stärker um den durch `hzb_note` bestimmten Erwartungswert streut, sinkt das $R^2$ des statischen notenblinden Regressors an $t_0 = 2$ erwartungsgemäß von "
        f"{_pv(V4_M / 'mlp_regression_gradeblind_flat_metrics.json', 'r2_score')} auf "
        f"{_pv(V50_M / 'mlp_regression_gradeblind_flat_metrics.json', 'r2_score')}. Gleichzeitig steigern die kausalen Sequenz-Transformer über die gesamte Prüfungshistorie (`PyTorch Exam Transformer Regressor gradeblind`) ihr $R^2$ von "
        f"{_pv(V4_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2_score')} auf "
        f"{_pv(V50_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2_score', bold=True)}.",
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        "| Dokument | Thema & Verbindung zu dieser Gegenüberstellung |",
        "| :--- | :--- |",
        "| [Master-Synopse DGP V5.0](master_synopse_v5_gesamt.md) | Aktuelle Gesamtsynopse über alle 10 Welten, `R = 50` Seeds, GBDTs und 6 Modellfamilien |",
        "| [Revisions-Berichtsheft Zahlen & Prosa](audit_berichtsheft_zahlen_und_prosa.md) | Dokumentation der bereinigten Alt-Befunde (u. a. Entfernung des Phantom-Parameters) |",
        "| [Config-Audit & V5-Roadmap](../04_causal_and_simulation/config_audit_und_v5_roadmap.md) | Fachliche und mathematische Spezifikation der DGP-V5.0-Parameter |",
        "| [Limitationen & Future Work](../../LIMITATIONEN_FUTURE_WORK.md) | Methodische Grenzen, Rolle der Ground Truth und zukünftige `Realism-Mode`-Erweiterungen |",
        "| [Modell-Gegenüberstellung V4.2.5 (Archiv)](modell_gegenueberstellung_gesamt_v425.md) | Archivierte Einzelauswertung auf dem Vorgänger-Datensatz DGP V4.1 |",
        "",
    ]

    out_md = PROJECT_ROOT / "docs" / "03_evaluations_and_benchmarks" / "modell_gegenueberstellung_v41_vs_v50.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    return out_md


# =============================================================================
# 3. Kompaktes, jargonfreies `README.md` (Entscheidungs-Fallstudie, 3-Kanal-Logik & Repro)
# =============================================================================

def render_readme() -> Path:
    """Rendert das zugängliche Bildergeschichten-`README.md` (`AP 22.4`) über `readme_renderer.py`."""
    return render_concise_readme(
        project_root=PROJECT_ROOT,
        gt_json=V5_M / "causal_ground_truth_benchmark.json",
        pol_r50_json=POLICY_R50_V51_JSON if POLICY_R50_V51_JSON.exists() else STAGE2_JSON,
        stage2_json=STAGE2_JSON,
        stage3_json=STAGE3_JSON,
        iv_json=IV_JSON,
        decision_map_json=DECISION_MAP_JSON,
        student_time_json=STUDENT_TIME_JSON,
        hour_budget_ms_json=HOUR_BUDGET_MS_JSON,
        knapsack_stress_json=KNAPSACK_STRESS_JSON,
        uci_anchor_json=UCI_ANCHOR_JSON,
        cif_json=DEEPSURV_CIF_V51_JSON,
        crowding_json=CROWDING_JSON,
        ope_json=OPE_JSON,
        oulad_json=OULAD_JSON,
    )


def render_readme_en_doc() -> Path:
    """Rendert die gleichwertige englische Einstiegsseite `README_EN.md` (`AP 22.4`)."""
    return render_readme_en(
        project_root=PROJECT_ROOT,
        gt_json=V5_M / "causal_ground_truth_benchmark.json",
        pol_r50_json=POLICY_R50_V51_JSON if POLICY_R50_V51_JSON.exists() else STAGE2_JSON,
        stage2_json=STAGE2_JSON,
        stage3_json=STAGE3_JSON,
        iv_json=IV_JSON,
        student_time_json=STUDENT_TIME_JSON,
        hour_budget_ms_json=HOUR_BUDGET_MS_JSON,
        uci_anchor_json=UCI_ANCHOR_JSON,
        cif_json=DEEPSURV_CIF_V51_JSON,
        crowding_json=CROWDING_JSON,
        ope_json=OPE_JSON,
        oulad_json=OULAD_JSON,
    )


# =============================================================================
# 4. Zweiseitige englische Kurzfassung (`docs/EXECUTIVE_SUMMARY_EN.md`)
# =============================================================================

def render_executive_summary_en() -> Path:
    gt_json = V5_M / "causal_ground_truth_benchmark.json"
    gt_sim_en = _load_json_dict(gt_json).get("simulator_ground_truth", {})
    nc_rate_key_en = "noncompletion_rates_h16" if "noncompletion_rates_h16" in gt_sim_en else "dropout_rates"
    pol_en_json = POLICY_R50_V51_JSON if POLICY_R50_V51_JSON.exists() else STAGE2_JSON
    pol_en_d = _load_json_dict(pol_en_json)
    pol_en_root = "policy_t2_multi_budget_R50_summary" if "policy_t2_multi_budget_R50_summary" in pol_en_d else "policy_t2_multi_budget_summary"
    r_en_cnt = _pv_en(pol_en_json, "n_completed_seeds", decimals=0)
    k_en_rep = int(pol_en_d.get("exante_future_replicates_K", 12))
    b10_en = pol_en_d[pol_en_root]["budget_10pct"]["strategies_prevented_per_1000"]
    b20_en = pol_en_d[pol_en_root]["budget_20pct"]["strategies_prevented_per_1000"]
    obs_best_20_en = max(b20_en[k]["mean"] for k in ("admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate"))

    pol_en_rows = [
        [
            "Random allocation (lottery)",
            _pv_en(pol_en_json, f"{pol_en_root}.budget_5pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_10pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_20pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            "Uninformed baseline",
        ],
        [
            "2-variable administrative rule (Sem. 1–2 GPA + `0.5 *` failed attempts)",
            _pv_en(pol_en_json, f"{pol_en_root}.budget_5pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1, bold=(b20_en["admin_rule_2var"]["mean"] >= obs_best_20_en - 1e-6)),
            "Strong academic heuristic (`gpa_s1s2 + 0.5 * fails_s1s2`); leads observable rules at `>= 15–20%`",
        ],
        [
            "Pure ML dropout risk (`ml_risk_score`)",
            _pv_en(pol_en_json, f"{pol_en_root}.budget_5pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_10pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1, bold=(b20_en["ml_risk_score"]["mean"] >= obs_best_20_en - 1e-6)),
            "Over-selects overloaded *always-dropouts* at `5–10%`; strong at `>= 15–20%`",
        ],
        [
            "**Observational prioritization score (T-Learner, `t_learner_cate`)**",
            _pv_en(pol_en_json, f"{pol_en_root}.budget_5pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_10pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_20pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1),
            "Trained on observational Sem.-3 uptake (`World A`); leads under scarce rationing (`5–10%`)",
        ],
        [
            "**Observational prioritization score (5-Fold DR-AIPW, `dr_aipw_cate`)**",
            _pv_en(pol_en_json, f"{pol_en_root}.budget_5pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1, bold=True),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            "Cross-fitted AIPW on 1-semester uptake (`treat_s3` in `World A`); high IPW variance when `N_train = 1,200`",
        ],
    ]
    if "pilot_regime_cate" in b10_en:
        pol_en_rows.append([
            "**Regime-Pilot prioritization score (50/50 pilot, `pilot_regime_cate`)**",
            _pv_en(pol_en_json, f"{pol_en_root}.budget_5pct.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_10pct.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_20pct.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True),
            "Observable `standard` features $X_{\\le 2}$ trained on `50/50` multi-semester access pilot (`A_{>2}` vs. `B_t2`)",
        ])
    ora_en_k = "oracle_features_paired_learner" if "oracle_features_paired_learner" in b10_en else "oracle_feature_cate"
    pol_en_rows.append([
        "*Paired latent-feature learner (`oracle_features_paired_learner`)*",
        _pv_en(pol_en_json, f"{pol_en_root}.budget_5pct.strategies_prevented_per_1000.{ora_en_k}.mean", decimals=1),
        _pv_en(pol_en_json, f"{pol_en_root}.budget_10pct.strategies_prevented_per_1000.{ora_en_k}.mean", decimals=1),
        _pv_en(pol_en_json, f"{pol_en_root}.budget_20pct.strategies_prevented_per_1000.{ora_en_k}.mean", decimals=1),
        "Smooth GBDT with latent `hidden_*` states at $t_0 = 2$ on paired regime outcomes",
    ])
    if "exante_conditional_oracle_bound" in b10_en:
        pol_en_rows.append([
            f"*Ex-ante Monte-Carlo reference (`K = {k_en_rep}` replicates, `exante_conditional_oracle_bound`)*",
            _pv_en(pol_en_json, f"{pol_en_root}.budget_5pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_10pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_20pct.strategies_prevented_per_1000.exante_conditional_oracle_bound.mean", decimals=1),
            f"Finite-`K` MC estimate prior to post-$t_0$ exam noise (attenuated in the `1/K` tie block at `20%`)",
        ])
    if "omniscient_outcome_bound" in b10_en:
        pol_en_rows.append([
            "*Ex-post realized-trajectory foresight (`omniscient_outcome_bound`)*",
            _pv_en(pol_en_json, f"{pol_en_root}.budget_5pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_10pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1),
            _pv_en(pol_en_json, f"{pol_en_root}.budget_20pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1),
            "Inaccessible ex-post bound knowing realized $Y_i(B_{>2}) - Y_i(A_{>2})$",
        ])

    tbl_pol_en = render_markdown_table(
        [
            f"Allocation Policy after Semester 2 (Endpoint `y_noncompletion_h16`, $R = $ {r_en_cnt} Seeds)",
            "Prevented / `1,000` (`5%`)",
            "Prevented / `1,000` (`10%`)",
            "Prevented / `1,000` (`20%`)",
            "Empirical Scope & Boundary Condition",
        ],
        pol_en_rows,
        alignments=["left", "right", "right", "right", "left"],
    )

    stress_en_note = ""
    if STAGE3_JSON.exists() and IV_JSON.exists():
        iv_rk_en, iv_mk_en, iv_lk_en = _iv_keys(IV_JSON)
        vol_en_d = _load_json_dict(VOL_AUDIT_JSON) if VOL_AUDIT_JSON.exists() else {}
        exact_en = ""
        if "step2_do_all_exact_match" in vol_en_d:
            exact_en = (
                "Under an unconstrained Semester-2 `do(I(A_{2,k}>0)=1)` intervention, `Oracle G-Computation` tracks the true 1-step risk ratio closely on `10h` `ueberfachlich` ("
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.ueberfachlich.oracle_gcomp_sem2_do_all_rr')} vs. "
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.ueberfachlich.true_sem2_do_all_rr')}) and `5h` `psychosozial` ("
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.oracle_gcomp_sem2_do_all_rr')} vs. "
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.true_sem2_do_all_rr')}) while **clearly failing the exact-estimand test on `30h` `fachlich`** ("
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.oracle_gcomp_sem2_do_all_rr')} vs. "
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.true_sem2_do_all_rr')}) due to time-cap positivity violations. "
            )
        mech_en = ""
        if MECH_V51_JSON.exists():
            mech_en = (
                " Enabling exam-grade feedback into `soziale_integration` with coupled transcript trace (`AP 11.8`, `M2`) shrinks this `standard - oracle` DML gap by "
                f"{_pv_en(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.gap_reduction_m2_vs_m0_pct', decimals=1, suffix=' %')}. "
            )
        stress_en_note = (
            "- **Exact-Estimand Verification, Falsification & Instrumental-Variable Bridge:** "
            + exact_en
            + "In the sharp-null placebo world `S00_placebo_null` (true cohort risk ratio "
            f"{_pv_en(STAGE3_JSON, 'falsification_summary.S00_placebo_null.true_cohort_rr.mean')}), "
            "observational `standard` estimators recover the null on `fachlich` (`Robinson-DML`: "
            f"{_pv_en(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.fachlich.mean_est')}, "
            f"{_pv_en(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.fachlich.ci95_covers_null_1_pct', decimals=0, suffix=' %')} 95% CI coverage) "
            "but retain residual upward confounding on `psychosozial` ("
            f"{_pv_en(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est')}) because latent `soziale_integration` follows an exogenous random walk without exam-grade feedback."
            + mech_en
            + "Introducing a randomized encouragement invitation $Z_i \\in \\{0, 1\\}$ on psychosocial mentoring `SUP10` (`First-Stage F` = "
            f"{_pv_en(IV_JSON, f'{iv_rk_en}.estimates.first_stage_f_stat', decimals=1)}) recovers the true Complier treatment LATE ("
            f"{_pv_en(IV_JSON, f'{iv_rk_en}.ground_truth.{iv_lk_en}', decimals=2, signed=True, suffix=' pp')}) within its 95% confidence interval via covariate-adjusted `2SLS` using observable features alone ("
            f"{_pv_en(IV_JSON, f'{iv_rk_en}.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp', bold=True)}, 95% CI "
            f"[{_pv_en(IV_JSON, f'{iv_rk_en}.estimates.twosls_adjusted.ci95_pp.0', decimals=2, signed=True)}; {_pv_en(IV_JSON, f'{iv_rk_en}.estimates.twosls_adjusted.ci95_pp.1', decimals=2, signed=True)}]; $R = $ "
            f"{_pv_en(IV_JSON, f'{iv_mk_en}.n_seeds', decimals=0)} multi-seed bias "
            f"{_pv_en(IV_JSON, f'{iv_mk_en}.estimators.twosls_adjusted.bias', decimals=2, signed=True, suffix=' pp')}, 95% coverage "
            f"{_pv_en(IV_JSON, f'{iv_mk_en}.estimators.twosls_adjusted.coverage_95_pct', decimals=1, suffix=' %')})."
        )

    vol_en_ivol = ""
    if VOL_AUDIT_JSON.exists() and "world_I_vol_matched" in _load_json_dict(VOL_AUDIT_JSON):
        vol_en_ivol = (
            f"; recalibrating random rates to match `World A`'s exact realized participations (`World I_vol`, ratio "
            f"{_pv_en(VOL_AUDIT_JSON, 'world_I_vol_matched.ratio_I_vol_to_A', decimals=4)}) yields "
            f"{_pv_en(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_equal_realized_volume_I_vol_vs_B_pp', decimals=2, signed=True, suffix=' pp')} from realized volume (`World I_vol` vs. `B`) and "
            f"{_pv_en(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_pure_sorting_at_equal_volume_A_vs_I_vol_pp', decimals=2, signed=True, suffix=' pp')} from self-selection sorting at equal volume (`World A` vs. `I_vol`)"
        )

    lines = [
        "---",
        "created: 2026-12-07",
        "last_updated: 2026-12-15",
        "status: abgeschlossen",
        f"tags: [executive-summary, english, dgp-v5.1, {PKG_TAG_LOWER}, causal-inference, policy-targeting, survival-analysis, provenance]",
        "---",
        "",
        f"# DeepSupport V{PKG_MAJOR_MINOR} (DGP V5.1): Executive Summary — Counterfactual Parallel Worlds for Academic Support Evaluation",
        "",
        "> [!IMPORTANT]",
        f"> **Synthetic Simulator Scope & Machine-Verified Provenance:** All quantitative results in this summary describe the **synthetic student trajectory generator DeepSupport (DGP V5.1, release `v{PKG_VERSION}`)**. They do not constitute empirical findings about real universities; instead, they benchmark where predictive models, observational causal estimators, and resource allocation policies succeed or fail under controlled self-selection, latent confounding, and capacity constraints. Every empirical figure (decimals and integer counts alike) carries a machine-checked `<!-- @prov: ... -->` tag verified against committed JSON artifacts.",
        "",
        "---",
        "",
        "## 1. Core Research Problem & 10-World Synchronization",
        "",
        "Longitudinal student support evaluation connects three distinct questions: **(1) Risk prediction** (*Who is likely to drop out?*), **(2) Causal identification** (*How can we determine from observational data whether voluntary support helps, given that students with acute need are the ones who seek help?*), and **(3) Scarce resource allocation** (*Who benefits from a rationed support offer or proactive recommendation after Semester 2?*). DeepSupport propagates identical synthetic cohorts (`N = 50,000` in the reference run; `16 scenarios x 10 worlds = 8,000,000` trajectories plus `R = 50` ADEMP and `R = 100` IV multi-seed replications) across ten synchronized counterfactual worlds (`World A` voluntary full support, `World B` zero support, `World I` randomized offer-rate control, `World B_t2` reactive branch freezing support after Semester 2, and channel knockouts/isolations `C–H`). Both exam noise and per-student semester streams are keyed deterministically, and horizon-16 outcomes are partitioned into three disjoint states (`abschluss`, `beobachteter_abbruch`, `aktiv_am_horizont`; primary endpoint `y_noncompletion_h16`).",
        "",
        "**Three Asymmetric Support Channels ([`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md)):**",
        "- **`fachlich` (Academic tutoring):** Triggered by observable exam failures/grades; acts directly on exam grades and only indirectly on dropout across subsequent semesters via credit backlog and repeat attempts.",
        "- **`ueberfachlich` (Study skills coaching):** Triggered by latent `motivation` and credit backlog; boosts `motivation` directly and enters an endogenous grade-motivation feedback loop.",
        "- **`psychosozial` (Psychosocial counseling):** Stylized unobserved-confounding stress channel triggered by latent `soziale_integration`, which acts directly on dropout (and weakly on exam performance) while receiving **no feedback from exam grades** in the baseline mode (exogenous random walk), leaving minimal proxy signal in observable transcripts (`standard`).",
        "",
        "---",
        "",
        "## 2. Three Structural Findings & Policy Allocation Boundaries",
        "",
        "1. **Indication Bias vs. Positive Self-Selection Sorting (`World B -> World I / I_vol -> World A`, endpoint `y_noncompletion_h16`):** Naive observational comparisons in `World A` suggest severe apparent harm from support (`fachlich` raw risk ratio "
        f"{_pv_en(gt_json, 'estimators_standard.naive_unadjusted.fachlich')}, `ueberfachlich` "
        f"{_pv_en(gt_json, 'estimators_standard.naive_unadjusted.ueberfachlich')}). Counterfactually, non-completion falls from "
        f"{_pv_en(gt_json, f'simulator_ground_truth.{nc_rate_key_en}.B', decimals=2, scale=100.0, suffix=' %')} (`World B`) to "
        f"{_pv_en(gt_json, f'simulator_ground_truth.{nc_rate_key_en}.I', decimals=2, scale=100.0, suffix=' %')} (`World I`, randomized offer rates) and "
        f"{_pv_en(gt_json, f'simulator_ground_truth.{nc_rate_key_en}.A', decimals=2, scale=100.0, suffix=' %')} (`World A`, total reduction "
        f"{_pv_en(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}): "
        f"{_pv_en(GRID_JSON, '0.arr_rct_volume_I_vs_B_pp', decimals=2, signed=True, suffix=' pp')} stem from randomized offer rates (`World I` vs. `B`; realized participation ratio `I/A` = {_pv_en(VOL_AUDIT_JSON, 'total_participations.ratio_I_to_A', decimals=4)} overall and {_pv_en(VOL_AUDIT_JSON, 'by_channel.fachlich.ratio_I_to_A', decimals=3)} on time-intensive `30h` `fachlich` tutoring{vol_en_ivol}) and "
        f"{_pv_en(GRID_JSON, '0.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} from need- and time-budget-aligned self-selection (`World A` vs. `I`).",
        "2. **Duration Paradox under Two-Sided Compositional Shift:** Mean time-to-event among all non-completers appears shorter with support ("
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_A', decimals=2, suffix=' Sem.')} in `World A` vs. "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_B', decimals=2, suffix=' Sem.')} in `World B`), yet for the "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} students who fail to complete in **both** worlds, support prolongs enrollment by "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=2, signed=True, suffix=' Sem.', bold=True)} "
        f"(positive in {_pv_en(MS_JSON, 'ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.share_positive_prolonged_pct', decimals=1, suffix=' %')} of $R=50$ seeds). "
        "The aggregate mean drops because "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0, thousand_sep=False)} *helped* students (non-completers only without support, mean `World B` duration "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.mean_duration_B', decimals=2, suffix=' Sem.')}) graduate and exit the denominator, outweighing "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', decimals=0, thousand_sep=False)} *hurt* students (non-completers only with support) affected by time-budget overload.",
        "3. **Allocating Scarce Offers after Semester 2 (`World A` vs. Branched `World B_t2`) — Ranking Proxy, Ex-ante vs. Ex-post Bounds & Failure Boundaries:** Observational learners (`ml_risk_score`, `t_learner_cate`, `dr_aipw_cate`) train on confounded 1-semester uptake (`treat_s3` in `World A`) as an observable ranking score evaluated against the multi-semester offer regime (`Semesters 3–16`), whereas `pilot_regime_cate` trains observable features $X_{\\le 2}$ directly on a `50/50` multi-semester access pilot:",
        "",
        tbl_pol_en,
        "",
        *([f"- **Noise, Small-Sample, Homogeneity & Adversarial Psychosocial Boundaries:** Under doubled exam noise at `10%` budget, the 2-variable academic rule ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.admin_rule_2var_per_1000.mean', decimals=1)} prevented per `1,000`) and single-model `ml_risk_score` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.ml_risk_score_per_1000.mean', decimals=1)}) outperform `dr_aipw_cate` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)}); when training size drops to `N_train = 1,200`, IPW variance reduces `dr_aipw_cate` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)}) below the 2-variable rule ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.admin_rule_2var_per_1000.mean', decimals=1)}); and under weak homogeneous RCT effects, `dr_aipw_cate` offers no gain over the 2-variable rule (`delta` = {_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P4_weak_homogeneous_rct.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.mean', decimals=1, signed=True)} per `1,000`)." + (f" Conversely, in the adversarial psychosocial-dominant stress regime (`R6_psychosocial_dominant`, $R = $ {_pv_en(RULE_STRESS_JSON, 'n_seeds_per_regime', decimals=0)} seeds), the academic 2-variable rule drops to {_pv_en(RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean', decimals=1)} per `1,000` whereas `dr_aipw_cate` achieves {_pv_en(RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean', decimals=1)} and `pilot_regime_cate` reaches {_pv_en(RULE_STRESS_JSON, 'regimes.R6_psychosocial_dominant.budgets.budget_10pct.strategies_prevented_per_1000.pilot_regime_cate.mean', decimals=1)}." if RULE_STRESS_JSON.exists() and "R6_psychosocial_dominant" in _load_json_dict(RULE_STRESS_JSON).get("regimes", {}) else "") + (f" Across the 2D `16 x 10` decision map (`AP 16.9`, {_pv_en(DECISION_MAP_JSON, 'n_cells', decimals=0)} cells), exam noise forms the primary switching boundary for `dr_aipw_cate` at `10%` budget (`0.5x`: {_pv_en(DECISION_MAP_JSON, 'cells.C00_n05_a000.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} to {_pv_en(DECISION_MAP_JSON, 'cells.C01_n05_a033.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} vs. `2.0x`: {_pv_en(DECISION_MAP_JSON, 'cells.C30_n20_a000.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} to {_pv_en(DECISION_MAP_JSON, 'cells.C32_n20_a067.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} per `1,000`), whereas `pilot_regime_cate` keeps a positive mean lead across all 16<!-- @prov: outputs/decision_map_2var_vs_uplift_v51/metrics/decision_map_summary.json :: n_cells --> cells." if DECISION_MAP_JSON.exists() else "")] if STAGE3_JSON.exists() else []),
        *([f"4. **Student Time as a Scarce Resource, GDPR Visibility Ladder & Open-Access Nudges (`AP 17`):** Under open access, support-induced extra module deferrals (`World A > World B`) rise from {_pv_en(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_0h.share_extra_module_drop_A_pct', decimals=2, suffix='%')} (`0h/week` employment) to {_pv_en(STUDENT_TIME_JSON, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_ge_25h.share_extra_module_drop_A_pct', decimals=2, suffix='%')} (`>=25h/week`). Pure transcript records without employment hours (**`realistic`/GDPR**) already predict support-induced module deferral (`ROC-AUC` {_pv_en(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.realistic.binary_tasks.ap17_extra_module_drop_rep0.roc_auc')} vs. `standard` {_pv_en(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.standard.binary_tasks.ap17_extra_module_drop_rep0.roc_auc')} and `oracle` {_pv_en(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.oracle.binary_tasks.ap17_extra_module_drop_rep0.roc_auc')}) and structural harm vulnerability ({_pv_en(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.realistic.binary_tasks.ap17_harm_vulnerability_gt0.roc_auc')} vs. {_pv_en(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.standard.binary_tasks.ap17_harm_vulnerability_gt0.roc_auc')}) via unfailed early credit backlog, whereas single-trajectory realized harm ($\\pi_0 = $ {_pv_en(STUDENT_TIME_JSON, 'exante_predictability_t2.test_base_rates.realized_harm_pi0', decimals=3, scale=100.0, suffix='%')}) stays noise-dominated even for `oracle` (`ROC-AUC` {_pv_en(STUDENT_TIME_JSON, 'exante_predictability_t2.modes.oracle.binary_tasks.ap17_realized_harm_rep0.roc_auc')}). Across $R = $ {_pv_en(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.n_seeds', decimals=0)} open-access seeds, blanket `30h` tutoring nudges cause {_pv_en(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.blanket_fachlich_nudge.newly_harmed_vs_open_per_1000.mean', decimals=2)} newly harmed per `1,000` ({_pv_en(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.blanket_fachlich_nudge.net_prevented_per_1000_extra_hours.mean', decimals=2)} net prevented per `1,000` extra hours), pure harm-aware abstention lowers new harm to {_pv_en(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.harm_aware_fachlich_realistic.newly_harmed_vs_open_per_1000.mean', decimals=2)} (`realistic`, net {_pv_en(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.harm_aware_fachlich_realistic.net_prevented_vs_open_per_1000.mean', decimals=2, signed=True)}), and **time-aware channel routing** (`30h` academic vs. `10h` study-skills consultation) achieves {_pv_en(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.time_aware_channel_routing.net_prevented_vs_open_per_1000.mean', decimals=2, signed=True, bold=True)} net prevented per `1,000` ({_pv_en(STUDENT_TIME_JSON, 'open_access_proactive_nudge_multiseed.policies.time_aware_channel_routing.net_prevented_per_1000_extra_hours.mean', decimals=2, bold=True)} per `1,000` extra hours)."] if STUDENT_TIME_JSON.exists() else []),
        "",
        "---",
        "",
        "## 3. Estimand Discipline, Falsification & Predictive Parity",
        "",
        "- **Global Regime Calibration vs. Local Estimands:** Long-horizon 16-semester cohort risk ratios (`World A` vs. `C/D/E`) serve as institutional regime benchmarks, whereas conditional 1-step hazard ratios (`Extended Cox`), overlap-weighted partial-linear effects (`Robinson-DML`), and universal `do(A=1)` 1-step standardization (`G-Computation`) target distinct local estimands. For example, voluntary Semester-2 `psychosozial` uptake is only "
        f"{_pv_en(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.sem2_uptake_share_pct.mean', decimals=1, suffix=' %')}, diluting the offer-availability ITT (`gt_step_rr` = "
        f"{_pv_en(MS_JSON, 'ademp_summary.gcomp_step_std.psychosozial.mean_ref')}) relative to `Oracle G-Computation do(A=1)` ("
        f"{_pv_en(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.psychosozial')}) and the true treated effect (`Treated-ATT` = "
        f"{_pv_en(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.true_step2_treated_att_rr.mean')}). All ADEMP artifacts report `bias` and `coverage_95_pct` exclusively when `exact_estimand_match = True`, recording cross-estimand distances as `reference_gap`.",
        *([stress_en_note] if stress_en_note else []),
        "- **Tabular GBDTs vs. 3D Sequence Models & Ceteris-Paribus Framework Parity:** Across $R = 20$ DGP-V5.1 populations, `XGBoost` and 3D sequence models perform comparably on standard features (`Next-Exam XGBoost` `Pass ROC-AUC` "
        f"{_pv_en(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.next_exam_dual_head.xgboost_pass_roc_auc.mean')}, `Grade R²` "
        f"{_pv_en(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.next_exam_dual_head.xgboost_grade_r2.mean')} vs. `PyTorch Dual-Head GRU` "
        f"{_pv_en(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.next_exam_dual_head.gru_pass_roc_auc.mean')} and "
        f"{_pv_en(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.next_exam_dual_head.gru_grade_r2.mean')}; note that the earlier Stage-2 `Exam-GRU` shortfall of "
        f"{_pv_en(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.exam_panel_survival.exam_gru_roc_auc.mean')} vs. `Exam-Panel XGBoost` "
        f"{_pv_en(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.exam_panel_survival.exam_xgboost_roc_auc.mean')} reflected pre-`AP 13` undertraining at "
        f"{_pv_en(LC_AUDIT_JSON, 'exam_gru_recipe_ablation.n20k_stage2_legacy.total_grad_steps', decimals=0)} updates, whereas the calibrated `AP 13` recipe reaches "
        f"{_pv_en(LC_AUDIT_JSON, 'exam_gru_recipe_ablation.n50k_full_comparison.optimized_exam_gru_50k_step_roc_auc')} vs. "
        f"{_pv_en(LC_AUDIT_JSON, 'exam_gru_recipe_ablation.n50k_full_comparison.exam_panel_xgboost_50k_step_roc_auc')} on `N = 50,000`"
        + (
            f" and {_pv_en(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_gru_roc_auc.mean')} vs. {_pv_en(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_xgboost_roc_auc.mean')} (`PR-AUC` {_pv_en(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_gru_pr_auc.mean')} vs. {_pv_en(STAGE2_GRU_V57_JSON, 'exam_panel_survival_v57.exam_xgboost_pr_auc.mean')}) across the same $R = $ {_pv_en(STAGE2_GRU_V57_JSON, 'n_completed_seeds', decimals=0)} seeds"
            if STAGE2_GRU_V57_JSON.exists()
            else ""
        )
        + (
            f"; after symmetric {_pv_en(FAIR_XGB_50K_JSON, 'tuning_grid_size', decimals=0)}-config validation tuning for `Exam-Panel XGBoost` on `N = 50,000` (`ROC-AUC` {_pv_en(FAIR_XGB_50K_JSON, 'tuned_xgb.step_roc_auc')}, `PR-AUC` {_pv_en(FAIR_XGB_50K_JSON, 'tuned_xgb.step_pr_auc')}), the `GRU − Tuned-XGB` delta is {_pv_en(FAIR_XGB_50K_JSON, 'comparison.delta_gru_minus_tuned_xgb.step_roc_auc', signed=True)} `ROC-AUC` / {_pv_en(FAIR_XGB_50K_JSON, 'comparison.delta_gru_minus_tuned_xgb.step_pr_auc', signed=True)} `PR-AUC`"
            + (
                f", and across all $R = $ {_pv_en(FAIR_XGB_R20_JSON, 'n_paired_seeds_with_gru', decimals=0)} paired seeds `Step ROC-AUC` ties statistically ({_pv_en(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_roc_auc.mean', signed=True)} [{_pv_en(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_roc_auc.ci95_mean.0', signed=True)}; {_pv_en(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_roc_auc.ci95_mean.1', signed=True)}]) while `Exam-GRU` retains a consistent lead in `Step PR-AUC` ({_pv_en(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_pr_auc.mean', signed=True)} [{_pv_en(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_pr_auc.ci95_mean.0', signed=True)}; {_pv_en(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_pr_auc.ci95_mean.1', signed=True)}], positive in {_pv_en(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_pr_auc.share_gt_0_pct', decimals=0, suffix='%')}) and `Step BSS` ({_pv_en(FAIR_XGB_R20_JSON, 'metrics.delta_gru_minus_tuned_xgb_bss.mean', signed=True)})"
                if FAIR_XGB_R20_JSON.exists()
                else ""
            )
            if FAIR_XGB_50K_JSON.exists()
            else ""
        )
        + "). 3D sequence models provide a clear gain when grades are withheld (`gradeblind` GPA $R^2$: `PyTorch Exam Transformer` "
        f"{_pv_en(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.exam_transformer_r2.mean')} vs. `XGBoost` "
        f"{_pv_en(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.xgboost_r2.mean')}; under doubled exam noise `S08_noise_double`, this same-cohort $t_0 = 2$ lead widens to "
        f"{_pc_en('tr - xgb', {'tr': (CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_transformer_reg_gradeblind.r2'), 'xgb': (CONTRAST_JSON, 'scenarios.S08_noise_double.landmark_xgboost_regressor_gradeblind.r2')}, decimals=4, signed=True)} at $R^2 = $ "
        f"{_pv_en(CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_transformer_reg_gradeblind.r2')} vs. "
        f"{_pv_en(CONTRAST_JSON, 'scenarios.S08_noise_double.landmark_xgboost_regressor_gradeblind.r2')}, while `PyTorch Exam-GRU` catches up to `Exam-Panel XGBoost` on exam-step survival `ROC-AUC` at "
        f"{_pv_en(CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_gru_prev_standard.roc_auc')} vs. "
        f"{_pv_en(CONTRAST_JSON, 'scenarios.S08_noise_double.exam_panel_xgboost.roc_auc')}). In the parameter-identical 5-seed strict twin on `PythonLXC` ("
        f"{_pv_en(TWIN_V51_JSON, 'exact_param_count', decimals=0, thousand_sep=True)} parameters, "
        f"{_pv_en(TWIN_V51_JSON, 'pinned_threads', decimals=0)} pinned CPU threads, `gather + post_ln + logits + adam_fix`), Keras 3 (`R12` mean `Pass ROC-AUC` "
        f"{_pv_en(TWIN_V51_JSON, 'keras_R12.pass_roc_auc.mean')}, `Grade R²` "
        f"{_pv_en(TWIN_V51_JSON, 'keras_R12.grade_r2_score.mean')}, steady-state epoch "
        f"{_pv_en(TWIN_V51_JSON, 'keras_R12.steady_state_epoch_time_s.mean', decimals=1, suffix=' s')}) and PyTorch 2.x (`R13` mean `Pass ROC-AUC` "
        f"{_pv_en(TWIN_V51_JSON, 'pytorch_R13.pass_roc_auc.mean')}, `Grade R²` "
        f"{_pv_en(TWIN_V51_JSON, 'pytorch_R13.grade_r2_score.mean')}, steady-state epoch "
        f"{_pv_en(TWIN_V51_JSON, 'pytorch_R13.steady_state_epoch_time_s.mean', decimals=1, suffix=' s')}) achieve identical pass discrimination and close grade accuracy while PyTorch runs "
        f"{_pc_en('(1 - p / k) * 100', {'p': (TWIN_V51_JSON, 'pytorch_R13.steady_state_epoch_time_s.mean'), 'k': (TWIN_V51_JSON, 'keras_R12.steady_state_epoch_time_s.mean')}, decimals=1, suffix=' %')} faster per epoch.",
        *(
            [
                f"- **External Real-Data Prediction Anchor (UCI *Realinho et al., 2022*, CC BY 4.0, `N = ` {_pv_en(UCI_ANCHOR_JSON, 'dataset.n_students', decimals=0)}):** On real university data at the Semester-2 landmark (`5-fold CV`, `y_noncompletion` = `Dropout + Enrolled`), a 2-variable academic rule already reaches `ROC-AUC` {_pv_en(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.roc_auc')} (`BSS` {_pv_en(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.brier_skill_score')}), while `XGBoost` improves calibration (`ROC-AUC` {_pv_en(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.roc_auc')}, `BSS` {_pv_en(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.brier_skill_score')}, `ECE` {_pv_en(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.ece_10bin')}) and outperforms a `Tabular-MLP` ({_pv_en(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.mlp_tabular.roc_auc')}); because UCI contains no support interventions, causal and uplift evaluations remain simulator-only."
            ]
            if UCI_ANCHOR_JSON.exists()
            else []
        ),
        *(
            [
                f"- **Longitudinal Real-Data Sequence Anchor (OULAD, CC BY 4.0, `N = ` {_pv_en(OULAD_JSON, 'dataset.landmark_active_enrollments', decimals=0)} active enrollments at day 60, `5-fold StratifiedGroupKFold`):** On real weekly VLE click and submission sequences, `XGBoost` (`ROC-AUC` {_pv_en(OULAD_JSON, 'scopes.full_with_scores.xgboost.roc_auc')}, `BSS` {_pv_en(OULAD_JSON, 'scopes.full_with_scores.xgboost.brier_skill_score')}; grade-blind {_pv_en(OULAD_JSON, 'scopes.gradeblind_activity_only.xgboost.roc_auc')}) and `PyTorch Weekly GRU` ({_pv_en(OULAD_JSON, 'scopes.full_with_scores.pytorch_weekly_gru.roc_auc')}, `BSS` {_pv_en(OULAD_JSON, 'scopes.full_with_scores.pytorch_weekly_gru.brier_skill_score')}; grade-blind {_pv_en(OULAD_JSON, 'scopes.gradeblind_activity_only.pytorch_weekly_gru.roc_auc')}) track closely, anchoring the tabular-vs-sequence predictive tier on real longitudinal data without claiming real-world causal effects."
            ]
            if OULAD_JSON.exists()
            else []
        ),
        *(
            [
                f"- **Off-Policy Evaluation without Parallel Worlds (`AP 22.6`, $R = $ {_pv_en(OPE_JSON, 'n_seeds', decimals=0)} seeds) & Capacity Crowding (`AP 21.9`, $R = $ {_pv_en(CROWDING_JSON, 'n_seeds', decimals=0)} seeds):** Observational `DR-OPE` on confounded `World A` misses the true `10%` policy gain (`DR-AIPW`: {_pv_en(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.mean_est', decimals=2)} vs. true {_pv_en(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.mean', decimals=2)} per `1,000`, `95%` coverage {_pv_en(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.coverage_95_pct', decimals=0, suffix='%')}), whereas a realistic `50/50` evaluation pilot (one observed outcome per student) makes `Pilot DR-OPE` unbiased ({_pv_en(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.mean_est', decimals=2)}, coverage {_pv_en(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.coverage_95_pct', decimals=0, suffix='%')}) with {_pv_en(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct', decimals=1, suffix='%')} lower variance than `IPW`. Under endogenous counseling capacity crowding (`gamma = 1.0`), expanding offers becomes non-monotonic (`50/50 pilot` drops from {_pv_en(CROWDING_JSON, 'endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.mean', decimals=2)} at `5%` to {_pv_en(CROWDING_JSON, 'endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.mean', decimals=2)} at `20%`) and lower-hour `DR-AIPW` reclaims the `15%` lead ({_pv_en(CROWDING_JSON, 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean', decimals=2, signed=True)} [{_pv_en(CROWDING_JSON, 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0', decimals=2, signed=True)}; {_pv_en(CROWDING_JSON, 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1', decimals=2, signed=True)}])."
            ]
            if (OPE_JSON.exists() and CROWDING_JSON.exists())
            else []
        ),
        *(
            [
                f"- **Sensitivity & Exact-Estimand Longitudinal Checks (`AP 20.11`, `AP 20.13`):** On `psychosozial`, the observed `S01` `DML(standard)` E-value is {_pv_en(EVALUES_JSON, 'psychosozial_diagnostic_verdict.dml_standard_s01_evalue_point', decimals=2)} (`95% CI` bound {_pv_en(EVALUES_JSON, 'psychosozial_diagnostic_verdict.dml_standard_s01_evalue_ci_bound', decimals=2)}), while the simulator's built-in unobserved confounder (`soziale_integration < 0.35 | X_std`) generates a Ding-VanderWeele bounding factor $B = $ {_pv_en(EVALUES_JSON, 'psychosozial_diagnostic_verdict.true_crisis_confounder_bounding_factor')} exceeding both the CI bias threshold and the `S00` placebo RR ({_pv_en(EVALUES_JSON, 'psychosozial_diagnostic_verdict.dml_standard_s00_placebo_rr')}). A parametric 16-semester g-formula targeting the exact `World A` vs. `World B` regime (`true RR` {_pv_en(GFORMULA_JSON, 'ground_truth_reference.total_rr')}) yields {_pv_en(GFORMULA_JSON, 'modes.standard.total_regime_A_vs_B.estimated_rr')} (`standard`) and {_pv_en(GFORMULA_JSON, 'modes.oracle.total_regime_A_vs_B.estimated_rr')} (`oracle`), with natural-course drift ({_pv_en(GFORMULA_JSON, 'modes.standard.natural_course_validation.natural_course_error_pp', decimals=2, signed=True, suffix=' pp')} / {_pv_en(GFORMULA_JSON, 'modes.oracle.natural_course_validation.natural_course_error_pp', decimals=2, signed=True, suffix=' pp')}) directly diagnosing cumulative state-transition misspecification from observational data alone."
            ]
            if (EVALUES_JSON.exists() and GFORMULA_JSON.exists())
            else []
        ),
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        "| Document | Scope | Link |",
        "| :--- | :--- | :--- |",
        f"| Interactive 4-View Result Explorer | Live GitHub Pages site (`Risk · Causal · Allocation · One Student, Two Worlds`) | [{LIVE_EXPLORER_URL}]({LIVE_EXPLORER_URL}) |",
        "| English Visual Entry (`README_EN.md`) | Concise visual overview, Colab button, quickstart | [`../README_EN.md`](../README_EN.md) |",
        "| Project Overview & Quickstart (DE) | Visual story, 3-channel logic, glossary, reproduction | [`../README.md`](../README.md) |",
        "| Limitations & Future Work (DE) | Methodological boundaries, 3-state endpoints, Ex-ante bound, `World I_vol`, `Realism-Mode` | [`../LIMITATIONEN_FUTURE_WORK.md`](../LIMITATIONEN_FUTURE_WORK.md) |",
        "| Selection-Bias Control Ladder (DE) | 7-rung conditioning & feature synthesis across `S00` and `S01` | [`04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) |",
        "| Master Synopsis DGP V5.1 (DE) | Full empirical tables across 10 worlds, `R = 50` ADEMP, `R = 100` IV, stress tests | [`03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`](03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) |",
        "| DGP V5.1 Causal & Feedback Architecture (DE) | Structural equations and feedback loops of the three support channels | [`04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) |",
        "| DeepSurv, Competing Risks & PyCox (DE) | Why `DeepSurv` requires discrete `Aalen-Johansen CIF` under competing graduation | [`04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md`](04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md) |",
        "| Provenance & Prose Audit Ledger (DE) | Machine-verified audit history (`0` open findings) | [`03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md`](03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) |",
        "",
    ]

    out_en = PROJECT_ROOT / "docs" / "EXECUTIVE_SUMMARY_EN.md"
    out_en.write_text("\n".join(lines), encoding="utf-8")
    return out_en


# =============================================================================
# 5. Dedizierte Limitationen & Future Work (`LIMITATIONEN_FUTURE_WORK.md`)
# =============================================================================

def render_limitations_md() -> Path:
    gt_json = V5_M / "causal_ground_truth_benchmark.json"
    gt_d = _load_json_dict(gt_json)
    iv_rk_l, _iv_mk_l, iv_lk_l = _iv_keys(IV_JSON)
    vol_d = _load_json_dict(VOL_AUDIT_JSON) if VOL_AUDIT_JSON.exists() else {}
    has_ivol = "world_I_vol_matched" in vol_d
    has_exact_s2 = "step2_do_all_exact_match" in vol_d
    has_sb = "status_breakdown" in gt_d.get("simulator_ground_truth", {}) and "estimators_standard_right_censored_sem16" in gt_d

    ivol_line = ""
    if has_ivol:
        ivol_line = (
            " Deshalb ergänzt die nachkalibrierte Kontrollwelt **`Welt I_vol`** identische realisierte Teilnahmen zu `Welt A` (Verhältnis `I_vol / A` = "
            f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.ratio_I_vol_to_A', decimals=4)}, Nicht-Abschluss-Quote "
            f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.dropout_rate_I_vol_pct', decimals=2, suffix=' %')}) und trennt dadurch den Mengeneffekt bei gleichem realisierten Volumen (`Welt I_vol` vs. `Welt B`: "
            f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_equal_realized_volume_I_vol_vs_B_pp', decimals=2, signed=True, suffix=' pp')}) sauber vom Sortiervorteil bei gleichem Volumen (`Welt A` vs. `Welt I_vol`: "
            f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_pure_sorting_at_equal_volume_A_vs_I_vol_pp', decimals=2, signed=True, suffix=' pp')})."
        )

    exact_s2_line = ""
    if has_exact_s2:
        exact_s2_line = (
            " (1) dem **1-Schritt-Gegenfaktum `do(I(A_{2,k}>0)=1)` in Semester 2**, das auf `ueberfachlich` (`SUP07`: `10 h`, "
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.ueberfachlich.oracle_gcomp_sem2_do_all_rr')} vs. wahr "
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.ueberfachlich.true_sem2_do_all_rr')}) und `psychosozial` (`SUP10`: `5 h`, "
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.oracle_gcomp_sem2_do_all_rr')} vs. wahr "
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.true_sem2_do_all_rr')}) eine wesentlich geringere Abweichung von `Oracle 1-Schritt G-Computation` zeigt als bei `30 h`-Tutorien (`fachlich`: "
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.oracle_gcomp_sem2_do_all_rr')} vs. unbeschränktes `do(A_2=1)` "
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.true_sem2_do_all_rr')}, klarer Fehlschlag wegen harter Positivitäts- und Zeitbudgetverletzung bei universeller `do(A=1)`-Extrapolation),"
        )

    sem16_line = ""
    if has_sb:
        obs_sens_clause = ""
        if "observed_dropout_sensitivity" in gt_d.get("simulator_ground_truth", {}):
            obs_sens_clause = (
                f" Auf dem strikt beobachteten Studienabbruch (`y_observed_dropout`) beträgt der Kohorten-ARR `Welt A` vs. `Welt B` "
                f"{_pv(gt_json, 'simulator_ground_truth.observed_dropout_sensitivity.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp')}."
            )
        horizon_prof_clause = ""
        if DEEPSURV_CIF_V51_JSON.exists() and "horizon_active_profile_world_A" in _load_json_dict(DEEPSURV_CIF_V51_JSON):
            hp_base = "horizon_active_profile_world_A"
            horizon_prof_clause = (
                " Dieser Status entsteht **nicht** durch einen fehlenden Kalenderpuffer (`semester.csv` umfasst "
                f"{_pv(DEEPSURV_CIF_V51_JSON, f'{hp_base}.calendar_semesters_available', decimals=0)} chronologische Semester gegenüber maximal benötigten "
                f"{_pv(DEEPSURV_CIF_V51_JSON, f'{hp_base}.max_calendar_semesters_needed', decimals=0)}): Sämtliche $n = $ "
                f"{_pv(DEEPSURV_CIF_V51_JSON, f'{hp_base}.n_active_at_horizon', decimals=0, thousand_sep=False)} Fälle in `Welt A` erreichen `studiendauer_semester` = "
                f"{_pv(DEEPSURV_CIF_V51_JSON, f'{hp_base}.min_studiendauer_semester', decimals=0)} (`max` = "
                f"{_pv(DEEPSURV_CIF_V51_JSON, f'{hp_base}.max_studiendauer_semester', decimals=0)}) und weisen eine hohe Erwerbstätigkeit von Ø "
                f"{_pv(DEEPSURV_CIF_V51_JSON, f'{hp_base}.mean_erwerbstaetigkeit_std_h', decimals=1, suffix=' h')} pro Woche (`min` "
                f"{_pv(DEEPSURV_CIF_V51_JSON, f'{hp_base}.min_erwerbstaetigkeit_std_h', decimals=1, suffix=' h')} pro Woche) auf — es handelt sich um motivierte De-facto-Teilzeitstudierende, die durch die Semester-Zeitbudgetschranke wiederholt Module aufschieben, ohne freiwillig abzubrechen oder dreimal zu scheitern."
            )
        sem16_line = (
            "- **Drei-Zustands-Endpunktvertrag (`y_noncompletion_h16` vs. `y_observed_dropout`, `AP 11.1`) & administrative Rechtszensierung:** Am Simulationshorizont (`max_simulations_semester = 16`) verbleibt ein Teil der Kohorte ohne Abschluss und ohne expliziten Abbruch im Status `zeitueberschreitung` (`aktiv_am_horizont`, `Welt A`: $n = $ "
            f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.A.zeitueberschreitung.n', decimals=0, thousand_sep=False)} bzw. "
            f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.A.zeitueberschreitung.pct', decimals=2, suffix=' %')}; `Welt B`: "
            f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.B.zeitueberschreitung.pct', decimals=2, suffix=' %')}).{horizon_prof_clause} Im primären Kohorten-Endpunkt `y_noncompletion_h16` zählt dieser Zustand als Nicht-Abschluss.{obs_sens_clause} Behandelt man ihn im Personen-Semester-Panel als administrative Rechtszensierung (`right_censor_timeout = True`, `event = 0`), ändern sich die 1-Schritt-Schätzer nur minimal (`Robinson-DML standard` `fachlich`: "
            f"{_pv(gt_json, 'estimators_standard_right_censored_sem16.dml_multivariate_robinson_rr_step_binary.fachlich')} statt "
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.fachlich')}; `ueberfachlich`: "
            f"{_pv(gt_json, 'estimators_standard_right_censored_sem16.dml_multivariate_robinson_rr_step_binary.ueberfachlich')} statt "
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ueberfachlich')})."
        )

    mech_lim_clause = ""
    if MECH_V51_JSON.exists():
        mech_lim_clause = (
            " Das kontrollierte Mechanismus-Experiment (`AP 11.8`, `psychosocial_feedback_mechanism_experiment.json`) bestätigt diese Ursache direkt: Aktiviert man die Rückkopplung von Prüfungsnoten in `soziale_integration` bei gedämpfter exogener Drift (`M2`), geht die `standard − oracle`-Lücke unter `S00_placebo_null` um "
            f"{_pv(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.gap_reduction_m2_vs_m0_pct', decimals=1, suffix=' %')} zurück."
        )

    lines = [
        "---",
        "created: 2026-08-30",
        "last_updated: 2026-12-22",
        "status: abgeschlossen",
        f"tags: [limitationen, future-work, dgp-v5.1, {PKG_TAG_LOWER}, kausalinferenz, methodik, realism-mode, provenance]",
        "---",
        "",
        f"# Limitationen & Future Work (DeepSupport V{PKG_MAJOR_MINOR} / DGP V5.1)",
        "",
        "> [!IMPORTANT]",
        f"> **Geltungsbereich & Prüfstatus:** Dieses Dokument bündelt transparent sämtliche konzeptionellen, simulatorischen und statistischen Einschränkungen von **DeepSupport (DGP V5.1, Release `v{PKG_VERSION}`)** sowie die darauf aufbauende Forschungs-Roadmap. Alle empirischen Kennzahlen sind mit `@prov`-Ausweisen gegen die aktiven V5.1-Artefakte verifiziert und werden in der CI durch [`provenance_auditor.py`](src/deepsupport/evaluation/provenance_auditor.py) und [`prose_auditor.py`](src/deepsupport/evaluation/prose_auditor.py) geprüft.",
        "",
        "---",
        "",
        "## 1. Epistemische & Domänenspezifische Grenzen des Simulators (`engine.py`)",
        "",
        "1. **Synthetischer Methodensandkasten — keine empirische Wirkungsstudie:**  ",
        "   Obwohl zentrale Randverteilungen in DGP V5.1 an veröffentlichte Hochschulstatistiken angelehnt sind (`kappa_motivation = 9.0` nach AMS/SELLMO, `erwerb_p_zero = 0.37` nach der 22. DSW-Sozialerhebung, fachbereichsspezifische Geschlechterquoten nach Destatis Fachserie 11; siehe [`config_audit_und_v5_roadmap.md`](docs/04_causal_and_simulation/config_audit_und_v5_roadmap.md)), sind sämtliche Übergangs-, Selbstselektions- und Wirkungsfunktionen **modellhaft gesetzt** und nicht an echten longitudinalen Prüfungsämterdaten geschätzt. Numerische Effektstärken (wie die Gesamtrisikoreduktion von "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp')} auf `S01_baseline` bzw. die Spannweite von "
        + (lambda mi, mid, ma, mad: (
            f"{_pv(GRID_JSON, f'{mi}.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} (`{mid}`) bis "
            f"{_pv(GRID_JSON, f'{ma}.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} (`{mad}`)"
        ))(*_grid_arr_min_max_indices(GRID_JSON))
        + " über die 16 Szenarien) dürfen nicht als reale Wirksamkeit bestehender Hochschulprogramme gelesen werden.",
        "2. **Fehlende Fachbereichskultur & fehlende soziale Netzwerkkopplung im Basismodus (strikte SUTVA, Ausnahme Kapazitäts-Crowding `AP 21.9`):**  ",
        "   Studiengänge unterscheiden sich über Modulkataloge, Schwierigkeitsprofile, Credit-Point-Taktung und Geschlechterverteilung, modellieren bislang aber weder fachspezifische Hürdenkulturen (*Stereotype Threat*, Kohortenklima) noch direkte Peer-Interaktionen zwischen Studierenden. Jeder Verlauf wird im Basismodus unabhängig simuliert (*No Interference* / SUTVA). Während der kapazitätsbedingte Überfüllungs-Kanal (*Kapazitäts-Interferenz* bei begrenzten Beratungsstunden) inzwischen als Opt-in-Stresstest (`AP 21.9`, $R = 20$) explizit untersucht ist — mit nicht-monotoner Budgetkurve unter `γ = 1,0` (`50/50-Pilot` fällt von "
        + (
            f"{_pv(CROWDING_JSON, 'endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.mean', decimals=2)} bei `5 %` auf "
            f"{_pv(CROWDING_JSON, 'endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.mean', decimals=2)} / `1.000` bei `20 %`, "
            f"und `Δ(DR − 2-Var.)` steigt bei `15 %` auf {_pv(CROWDING_JSON, 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean', decimals=2, signed=True)} "
            f"{_ci_pair(CROWDING_JSON, 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0', 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1', decimals=2, signed=True)}) —, "
            if CROWDING_JSON.exists()
            else ") —, "
        )
        + "fehlen Lerngruppen-Spillover und soziale Ansteckungseffekte weiterhin (siehe Abschnitt 3.A zum `Realism-Mode`).",
        "3. **Idealisierte Rauschkopplung über `(Person, Modul, Versuch)` & personenspezifische Semester-Streams:**  ",
        "   Um individuelle Potential Outcomes wie die Verweildauer der "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} in beiden Welten Nicht-Abschließenden (`Always-Dropouts`, Verlängerung "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=4, signed=True, suffix=' Sem.')}) berechnen zu können, koppelt DGP V5.1 Prüfungsrauschen an `(Person, Modul, Versuch)` und isoliert je Person und Semester unabhängige RNG-Ströme. Dies blendet aus, dass eine spätere Prüfungswiederholung in der Realität unter anderer Kohortenzusammensetzung oder geänderter Klausurstellung stattfinden kann.",
        "4. **Parametrische Funktionsformen & diskrete Semestertaktung:**  ",
        "   Noten-, Motivations- und Abbruchgleichungen folgen additiv-logistischen Schwellenregeln im Halb- bzw. Ganzsemestertakt (`max_simulations_semester = 16`). Innersemestrige Dynamiken (z. B. Abbruch der Vorlesungsteilnahme in Woche 4 vor der Prüfungsanmeldung) sowie seltene Sonderfälle (Beurlaubung, Hochschul- oder Fachwechsel, der in deutschen DZHW-Studien von echtem Studienabbruch getrennt wird) sind im aktuellen Zustandsraum nicht separat abgebildet.",
        "",
        "### 1.2 Eingebaut vs. Emergent: Welche Befunde folgen direkt aus den Gleichungen, welche nicht? (`AP 20.5`)",
        "",
        "In einem synthetischen Simulator ist streng zu trennen zwischen Eigenschaften, die als **Stresstest direkt konstruiert** wurden, und solchen, die erst aus dem Zusammenspiel mehrerer Gleichungen und Schätzer **emergent** entstehen:",
        "",
        "| Befund im Benchmark | Direkt eingebaut durch (Parameter / Gleichung) | Nicht direkt spezifiziert (emergentes Zusammenspiel) | Nachweis / Gegenprobe |",
        "| :--- | :--- | :--- | :--- |",
        "| **Rest-Confounding auf `psychosozial` (`S00` DML `1,0674`<!-- @prov: outputs/overnight_v51_extensions/stage3_falsification_and_policy_stress/stage3_falsification_stress_summary.json :: falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est -->)** | **Konstruiert:** Exogener Random Walk für `soziale_integration` ohne Rückwirkung aus Prüfungsnoten (`engine.py`) | Größe des Rest-Bias relativ zum 1-Sem.-Angebotseffekt (`0,9832`<!-- @prov: outputs/overnight_v51_extensions/stage2_multiseed_dl_and_policy/stage2_multiseed_summary.json :: gcomp_estimand_resolution_summary.psychosozial.true_step2_offer_itt_rr.mean -->) | Mechanismus-Experiment `M0/M1/M2` (`AP 11.8`): Einschalten der Rückkopplung schrumpft die Lücke messbar |",
        "| **Positiver Sortiervorteil (`Welt A` vs. `Welt I` / `I_vol`)** | **Weitgehend eingebaut:** Krisenabhängige Teilnahmewahrscheinlichkeiten kombiniert mit Zeitbudget-Filter | Verhältnis von Volumen- zu Sortiereffekt über 16 Szenarien | `S11_rct_calibrated` (Null-Kontrolle `A vs. I = 0,00 pp`<!-- @prov-const: nullkontrolle -->) & `Welt I_vol` |",
        "| **Verweildauer-Paradoxon (`doomed` länger, Aggregat kürzer)** | Keine Dauer-Regel für Abbrecher codiert | **Emergent:** Entsteht aus spätem Ausscheiden geretteter Studierender (`helped`) aus dem Abbrecher-Nenner vs. Stabilisierung der `doomed`-Gruppe | Vier-Strata-Zerlegung über `R = 50` Seeds (`100 %`<!-- @prov: outputs/multiseed_v51/metrics/multiseed_ademp_summary.json :: ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.share_positive_prolonged_pct --> positiv) |",
        "| **Budget- & Rausch-Crossover (`2-Var.-Regel` vs. `DR-AIPW`)** | Keine Entscheidungsregel im DGP vorgegeben | **Emergent:** Kippgrenzen zwischen `10 %` und `20 %` Kopfzahl, Umkehr bei fixiertem Stundenbudget (`AP 18.8`) und Rausch-Grenze (`16 × 10`-Karte) | `7`-Regime-Stresstest (`AP 14/15`) & `16 × 10`-Entscheidungskarte (`AP 16.9`) |",
        "| **Optimizer's Curse bei `0/1-Knapsack` vs. `Greedy-Score`** | Keine Optimierer-Annahme im DGP | **Emergent:** Knapsack verschlechtert unkalibrierte Beobachtungs-Scores, verbessert erst den kalibrierten `oracle`-Lerner | `AP 19.4` / `AP 20.1` (`R = 20` Seeds, HiGHS MILP) |",
        "| **DeepSurv-Fehlkalibrierung ohne `Aalen-Johansen CIF`** | Kein Kalibrierungsfehler eingebaut | **Emergent:** Folge der regulären Studienabschlüsse in Sem. 6–9 als konkurrierendes Ereignis | `AP 12.1` (`BSS`-Sprung `+0,0469`<!-- @prov: outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json :: delta_cif_minus_naive_bss --> durch `CIF`) |",
        "| **Tabellenbäume ≈ Sequenzmodelle auf vollständigen Semesterdaten** | **Weitgehend eingebaut:** Additiv-logistischer Semester-DGP mit kompakten Zustandsübergängen begünstigt tabellarische Bäume (`XGBoost`) | **Emergent:** Ein Sequenzvorteil (`Exam-GRU`/`Transformer`) entsteht erst auf verrauschten Einzelprüfungen oder ohne Noten (`gradeblind`) | `AP 15.6` (`R = 20` Fair-XGBoost vs. GRU) & Realdaten-Gegenproben `UCI` (`AP 20.14`) und `OULAD` (`AP 22.7`) |",
        *(
            [
                "| **Nicht-monotone Budgetkurve & `DR-AIPW`-Umkehr unter Überfüllung (`γ = 1,0`)** | **Teilweise eingebaut:** Monotone Dämpfungsfunktion $f(u)$ je Stundenauslastung (`AP 21.9`) | **Emergent:** Nicht-monotones Optimum bei `5–15 %`, `3,5×`-Anstieg von `Hurt` bei fixen Zeitkosten sowie Rangumkehr bei `15 %` durch geringere Stundenlast von `DR-AIPW` | `AP 21.9` (`R = 20`, `Δ(DR − 2-Var.) = ` "
                + _pv(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean", decimals=2, signed=True)
                + " "
                + _ci_pair(CROWDING_JSON, "endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0", "endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1", decimals=2, signed=True)
                + ") |"
            ]
            if CROWDING_JSON.exists()
            else []
        ),
        "",
        "---",
        "",
        "## 2. Methodische Grenzen der Kausalinferenz, Ground-Truth-Rolle & Policy-Allokation",
        "",
        "- **Rolle der globalen Parallelwelten-Ground-Truth vs. lokale Schätzer-Zielgrößen (`Estimands`):**  ",
        "  Die 16-Semester-Knockout-Kontraste (`Welt A` vs. `Welt B/C/D/E`, z. B. `fachlich` Kohorten-RR = "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.fachlich')}, `ueberfachlich` = "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.ueberfachlich')}, `psychosozial` = "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.psychosozial')}) beantworten eine **makro-institutionelle Regimefrage** (*Was wäre, wenn ein Förderkanal über alle 16 Semester komplett fehlte?*). Einzeitige Beobachtungsschätzer (`Extended Cox`, `MSM/IPTW`, `Robinson-DML`, `1-Schritt G-Computation`) schätzen demgegenüber **lokale 1-Semester-Übergangseffekte** auf unterschiedlichen Subpopulationen (`exact_estimand_match = False`). Ein starrer numerischer Soll-Ist-Abgleich gegen das 16-Semester-Knockout-RR wäre daher irreführend: Die globale Ground Truth dient als **qualitative Mechanismus- und Kalibrationsgröße**, während die quantitative Unverzerrtheit der Schätzer an drei **estimand-identischen Prüfdesigns** (`exact_estimand_match = True`) gemessen wird:{exact_s2_line} (2) der scharfen Nullwelt `S00_placebo_null` (wahres RR = "
        f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.true_cohort_rr.mean')}) und (3) dem Encouragement-IV-Design (`Z -> A -> Y`, wahrer Teilnahme-LATE = "
        f"{_pv(IV_JSON, f'{iv_rk_l}.ground_truth.{iv_lk_l}', decimals=2, signed=True, suffix=' pp')}, `2SLS` = "
        f"{_pv(IV_JSON, f'{iv_rk_l}.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp')}, `95 %-KI` "
        f"{_ci_pair(IV_JSON, f'{iv_rk_l}.estimates.twosls_adjusted.ci95_pp.0', f'{iv_rk_l}.estimates.twosls_adjusted.ci95_pp.1', decimals=2, signed=True)}).",
        "- **Strukturelles Rest-Confounding auf `psychosozial` ohne Befragungsdaten oder Instrument:**  ",
        "  Weil `soziale_integration` im DGP-V5.1-Basismodus als exogener Random Walk **keine Rückwirkung aus Prüfungsnoten** besitzt, hinterlässt dieser Selektionspfad kaum Spuren in beobachtbaren Prüfungsakten (`standard`). Selbst in `S00_placebo_null` verbleibt für `Robinson-DML` (`standard`) auf `psychosozial` ein erhebliches Rest-Scheinrisiko von "
        f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est')} — größer als der 1-Semester-Angebotseffekt ({_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.true_step2_offer_itt_rr.mean')}) auf derselben Skala (gegenüber "
        f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_ora.psychosozial.mean_est')} im `oracle`-Modus; vollständige 7-Stufen-Diagnose in [`uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md)).{mech_lim_clause}",
        "- **Volumenkalibrierte Zufallswelt (`Welt I`) & Feinkontrolle (`Welt I_vol`, `AP 10.6`):**  ",
        "  Während bloß gleiche Angebotsraten bei zeitintensiven `30 h`-Tutorien (`fachlich`) häufiger an der Zeitbudgetgrenze erwerbstätiger Studierender scheitern würden, kalibriert `DGP V5.1` die Zufallsraten von `Welt I` bereits im Simulator per Newton-Schritt auf die realisierten Teilnahmen von `Welt A` (realisiertes Gesamtverhältnis `Welt I / Welt A` = "
        f"{_pv(VOL_AUDIT_JSON, 'total_participations.ratio_I_to_A', decimals=4)}).{ivol_line}",
        *([sem16_line] if sem16_line else []),
        "- **Diskrepanz zwischen 1-Semester-Trainings-Treatment (`treat_s3`), Mehrsemester-Evaluationsregime (`Welt A` vs. `Welt B_t2`), Ex-ante/Ex-post-Grenzen & Einsatzgrenzen von Uplift-Targeting:**  ",
        "  Die Beobachtungs-Uplift-Modelle (`t_learner_cate`, `dr_aipw_cate`) werden auf konfundierter Ein-Semester-Teilnahme in Semester 3 (`treat_s3` in `Welt A`) trainiert, aber nach dem Nutzen des 14-semestrigen Angebotszugangs (`Sem. 3–16`) bewertet. Sie identifizieren daher keinen mehrsemestrigen Regimeeffekt, sondern fungieren als beobachtbare **Ranking-Heuristik** (der direkte Regime-Pilot `pilot_regime_cate` gewinnt auf denselben beobachtbaren Merkmalen $X_{\\le 2}$ gegenüber `dr_aipw_cate` bei `10 %` Budget im Multi-Seed-Mittel weitere "
        + (
            f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_dr_aipw.mean', decimals=1, signed=True)} pro `1.000`, falls ein `50/50`-Zufallspilot vorliegt; "
            if STAGE2_JSON.exists() and "pilot_regime_minus_dr_aipw" in _load_json_dict(STAGE2_JSON)["policy_t2_multi_budget_summary"]["budget_10pct"]["paired_deltas_per_1000"]
            else ""
        )
        + "zudem ist der Abstand zwischen der Ex-ante-MC-Referenz `exante_conditional_oracle_bound` und der Ex-post-Voraussicht `omniscient_outcome_bound` durch irreduzibles Nach-$t_0$-Prüfungsrauschen bedingt und nicht durch ML aufholbar). Gegenüber der vereinheitlichten akademischen 2-Variablen-Regel (`gpa_s1s2 + 0,5 * fails_s1s2`) fällt der Vorsprung von `dr_aipw_cate` moderat aus (`DR − 2-Var.` bei `10 %` im Multi-Seed-Mittel: "
        f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} pro `1.000`) und verschwindet ab `15–20 %` Kontingent, unter verdoppeltem Prüfungsrauschen sowie bei kleinen Stichproben (`N_train = 1.200`).",
        "- **Realdaten-Brücken (`UCI` & `OULAD`) und Off-Policy Evaluation ohne Parallelwelten (`AP 20.14`, `AP 22.6`, `AP 22.7`):** "
        + (
            f"Zwei öffentliche Realdatensätze ankern gezielt die Prognose- und Kalibrierungsstufe: Der statische UCI-Realdaten-Anker (*Realinho et al., 2022*, CC BY 4.0, `N = ` {_pv(UCI_ANCHOR_JSON, 'dataset.n_students', decimals=0)}) bestätigt am Semester-2-Landmark die Trennung von Rangordnung vs. Kalibrierung (`2-Var.-Regel` `ROC-AUC` {_pv(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.roc_auc')} vs. `XGBoost` {_pv(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.roc_auc')}, `BSS` {_pv(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.brier_skill_score')} vs. {_pv(UCI_ANCHOR_JSON, 'binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.brier_skill_score')}) sowie die schwierige Trennbarkeit von `Enrolled` (`PR-AUC` {_pv(UCI_ANCHOR_JSON, 'multiclass_3state_full_tabular.xgboost.per_class_pr_auc.Enrolled')}). "
            if UCI_ANCHOR_JSON.exists()
            else ""
        )
        + (
            f"Der longitudinale **OULAD-Anker** (*Kuzilek et al., 2017*, CC BY 4.0, `N = ` {_pv(OULAD_JSON, 'dataset.landmark_active_enrollments', decimals=0)} aktive Belegungen am Tag-60-Landmark, `5-Fold StratifiedGroupKFold`) ergänzt wöchentliche Klick- und Abgabesequenzen (`XGBoost` `ROC-AUC` {_pv(OULAD_JSON, 'scopes.full_with_scores.xgboost.roc_auc')} vs. `PyTorch Weekly GRU` {_pv(OULAD_JSON, 'scopes.full_with_scores.pytorch_weekly_gru.roc_auc')}; notenblind {_pv(OULAD_JSON, 'scopes.gradeblind_activity_only.xgboost.roc_auc')} vs. {_pv(OULAD_JSON, 'scopes.gradeblind_activity_only.pytorch_weekly_gru.roc_auc')}). "
            if OULAD_JSON.exists()
            else ""
        )
        + (
            f"Da beide Realdatensätze keine Förderinterventionen enthalten, prüft `AP 22.6` (`R = ` {_pv(OPE_JSON, 'n_seeds', decimals=0)} Seeds) ergänzend, wie Politikbewertung **ohne Parallelwelten** funktioniert: Beobachtungs-`DR-OPE` verfehlt den wahren `10 %`-Policy-Wert ({_pv(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.mean_est', decimals=2)} statt wahr {_pv(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.mean', decimals=2)} / `1.000`, Überdeckung {_pv(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.coverage_95_pct', decimals=0, suffix=' %')}), während ein realistischer `50/50`-Evaluationspilot mit nur einem Ausgang je Person `Pilot DR-OPE` unverzerrt macht ({_pv(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.mean_est', decimals=2)}, Überdeckung {_pv(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.coverage_95_pct', decimals=0, suffix=' %')}, Varianzreduktion gegenüber `IPW`: {_pv(OPE_JSON, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct', decimals=1, suffix=' %')}). Kausale und Allokations-Befunde bleiben insgesamt auf den Simulator beschränkt."
            if OPE_JSON.exists()
            else "Da reale Interventionsdaten fehlen, bleiben kausale Identifikation und Policy-Targeting vollständig auf den Simulator beschränkt."
        ),
        "- **Geltungsbereich automatischer Provenienz-Audits, historische Archive & Namenskonventionen:**  ",
        "  Die maschinellen Prüfungen (`provenance_auditor.py`, `prose_auditor.py`, `results_registry.json`) garantieren interne **Konsistenz zwischen Text, Grafiken und JSON-Artefakten** — sie belegen ausdrücklich *keine* empirische Gültigkeit an realen Hochschulen. Historische V4.1-Archive unter `outputs/_archive/` und `docs/` sind als Entwicklungsnachweis (`status: archiv`) erhalten; die aktive Reproduktion gilt ausschließlich für `DGP V5.1`. Domänenvariablen im Simulator (`hzb_note`, `erwerbstaetigkeit_std`, `soziale_integration`) sind aus dem ursprünglichen Hochschul-Data-Warehouse heraus deutsch benannt, während statistische Methodensymbole (`ROC-AUC`, `CIF`, `DR-AIPW`, `OPE`) der internationalen Literatur folgen.",
        "- **Repräsentations- und Format-Konventionen (`feature_builder.py`):**  ",
        "  In `temporal = 'cum'` und `temporal = 'prev'` sind sämtliche Leistungsmerkmale strikt prä-interventionell verzögert (`shift(1)` bis $t-1$), um Post-Treatment-Mediatorverzerrungen auszuschließen. Zwischen 3D-Tensoren (`5` One-Hot-Spalten `stg_*`) und tabellarischen Regressions-/Cox-Panels (`4` Referenz-kodierte Spalten zur Vermeidung kollinearer Designmatrizen) besteht eine bewusste Kodierungsdifferenz.",
        "",
        "---",
        "",
        "## 3. Forschungs-Backlog & Future Work (`Realism-Mode` & Praxis-Brücke)",
        "",
        "### A. Soziales Kohorten-Netzwerk & Peer-Gruppen-Dynamik (`Realism-Mode` nach Tinto)",
        "- **Idee:** Aufbau eines expliziten, zeitveränderlichen Kontakt- und Lerngruppen-Graphen $G_t = (V, E_t)$ innerhalb jeder Studienkohorte statt unabhängiger Random Walks für `soziale_integration`.",
        "- **Mechanistische & kausale Auswirkung:**  ",
        "  1. *Geänderter Wirkungspfad für `psychosozial`:* Beratungs- und Peer-Support-Angebote (`SUP10–SUP12`) stabilisieren nicht mehr nur isoliert den eigenen Knotenwert, sondern fördern die Einbindung in Lerngruppen, puffern darüber indirekt Prüfungsvorbereitung und Workload ab und hinterlassen erstmals ein indirektes Signal in späteren Leistungsdaten.  ",
        "  2. *Interferenz & Aufhebung von SUTVA:* Wenn geförderte Studierende im Netzwerk verbleiben, sinkt auch das Isolationsrisiko ihrer ungeförderten Lernpartner (*Peer-Spillover*), während der Abbruch zentraler Peers Kettenreaktionen auslösen kann. Dies eröffnet ein Testfeld für netzwerkkausale Schätzer (*Exposure Mappings*, Graph-DML).",
        "",
        "### B. Nicht-lineare Desillusions- & Entfremdungsverläufe (Erwartungs-Wert-Theorie)",
        "- Erweiterung der linearen Motivationsfortschreibung um kumulative Erwartungs-Enttäuschungs-Schwellen und Fachwechsel-Neigungen nach Eccles & Wigfield sowie den DZHW-Abbruchstudien (Heublein et al.), einschließlich getrennter Competing-Risks-Zustände für *Fachwechsel* vs. *endgültigen Hochschulabbruch*.",
        "",
        "### C. Minimale Befragungs-Proxys zur Schließung der `standard`–`oracle`-Lücke",
        "- Untersuchung im Simulator, wie stark bereits verrauschte, freiwillige 2- bis 3-Item-Kurzcheck-ins zu Semesterbeginn (mit realistischem Non-Response-Bias gerade bei niedrig motivierten Studierenden!) das unbeobachtete Confounding auf `ueberfachlich` und `psychosozial` reduzieren können.",
        "",
        "### D. Reale Encouragement-Designs, Seed-Streams & interaktives Beratungs-Cockpit",
        "- Übertragung der Instrumentvariablen-Pipeline ([`iv_encouragement.py`](src/deepsupport/causal/iv_encouragement.py)) auf datenschutzkonforme, randomisierte Einladungs-Interventionen (E-Mail-/Portal-Nudges zu freiwilligen Brücken- oder Coaching-Angeboten) sowie Anbindung der kalibrierten Risiko-, Uplift- und 2-Variablen-Scores an ein transparentes Entscheidungs-Cockpit für Studienberatungen.",
        "- **RNG-Stream-Migration (`SeedSequence` erledigt) & Hash-Ablösung bei nächstem DGP-Versionssprung (`DGP V6.0`):** Die frühere lineare Verlaufs-Seed-Ableitung `population_seed + 100` wurde in `v5.16.0` (`AP 22.1`) durchgängig durch `spawn_simulation_rng` (`numpy.random.SeedSequence`, 100 % bit-identisch zu `DGP V5.1`) ersetzt. Nur die Umstellung des Standard-Prüfungsrauschens von `crc32_v51` auf `splitmix64` verbleibt aus Bit-Kompatibilitätsgründen für `DGP V6.0` (durch `validate_sim_config_keys`, den erschöpfenden 1.000.000-Schlüssel-Test und Seed-Verträge in `tests/test_config_keys_and_seed_contracts.py` sowie `tests/test_off_policy_evaluation_and_trajectories.py` abgesichert).",
        "",
        "---",
        "",
        "## 4. Dokumentations- & KI-Transparenz",
        "",
        "Konzeption, Forschungsfragen, Simulator-Architektur und methodische Leitentscheidungen stammen von **Wilfried Keller**. Code-Implementierung, Test-Härtung, Großlauf-Orchestrierung und Berichts-Rendering entstanden in dokumentierter Paarprogrammierung mit KI-Agenten (Antigravity IDE, Claude, Gemini); alle Konversations- und Revisionsprotokolle liegen offen unter [`docs/07_conversation_logs/`](docs/07_conversation_logs/) und im [`audit_berichtsheft_zahlen_und_prosa.md`](docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md).",
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        "| Dokument | Themenbereich | Bezug zu Limitationen & Future Work |",
        "| :--- | :--- | :--- |",
        "| [Projektübersicht (`README.md`)](README.md) | Einstieg & Fallstudie | Drei Leitfragen, Allokations-Fallstudie nach Sem. 2 und Reproduktionsmatrix |",
        "| [Master-Synopse DGP V5.1](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Vollständiger Benchmark | Alle 10 Parallelwelten, Multi-Seed-ADEMP, `R = 100` IV, Stresstests und 16 Szenarien |",
        "| [Übersicht Selektionsbias-Kontrolle](docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) | Kausale Diagnose | 7-stufiger Vergleich aller erprobten Kontroll-Features auf `S00` und `S01` |",
        "| [3-Kanal-Kausalarchitektur DGP V5.1](docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Simulator-Theorie | Strukturelle Gleichungen und Rückkopplungspfade im aktuellen Basismodus |",
        "| [DeepSurv, Competing Risks (`CIF`) & `PyCox`](docs/04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md) | Survival-Kalibrierung | Mathematische Herleitung der `Aalen-Johansen CIF` unter konkurrierendem Abschluss |",
        "| [Config-Audit & V5-Roadmap](docs/04_causal_and_simulation/config_audit_und_v5_roadmap.md) | Parameter-Herkunft | Dokumentation der DGP-V5.0-Rekalibrierung und bereinigter V4.1-Altlasten |",
        "| [Revisions-Berichtsheft Zahlen & Prosa](docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Qualitätssicherung | Systematisches Protokoll aller behobenen Review- und Audit-Befunde |",
        "",
    ]

    out_lim = PROJECT_ROOT / "LIMITATIONEN_FUTURE_WORK.md"
    out_lim.write_text("\n".join(lines), encoding="utf-8")
    return out_lim


# =============================================================================
# 6. Synthese zur Selektionsbias-Kontrolle (`uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`)
# =============================================================================

def render_selection_bias_overview_md() -> Path:
    gt_json = V5_M / "causal_ground_truth_benchmark.json"
    gcomp_std_j = _dl_single_metric("torch_gcomputation_simulation_standard_prev_metrics.json")
    gcomp_ora_j = _dl_single_metric("torch_gcomputation_simulation_oracle_prev_metrics.json")
    s2_sel_d = _load_json_dict(STAGE2_JSON) if STAGE2_JSON.exists() else {}
    gcomp_seq_std_sel = (
        _pv(STAGE2_JSON, "torch_causal_multiseed_summary.standard.gcomp_seq_voluntary_rr.mean")
        if "torch_causal_multiseed_summary" in s2_sel_d
        else _pv(gcomp_std_j, "gcomputation_seq_rollout_rr_voluntary_offer")
    )
    gcomp_seq_ora_sel = (
        _pv(STAGE2_JSON, "torch_causal_multiseed_summary.oracle.gcomp_seq_voluntary_rr.mean", bold=True)
        if "torch_causal_multiseed_summary" in s2_sel_d
        else _pv(gcomp_ora_j, "gcomputation_seq_rollout_rr_voluntary_offer", bold=True)
    )

    iv_rk_s, _iv_mk_s, iv_lk_s = _iv_keys(IV_JSON)

    rungs_meta = [
        ("rung_0_naive_unadjusted", "0. Naiv unbereinigt", "Keine Kontrollvariablen", "naive_rr"),
        ("rung_1_static_blind_hzb_erwerb", "1. Statisch (`blind`)", "`hzb_note`, `erwerbstaetigkeit_std`, Demografie, Studiengang", "robinson_dml_rr"),
        ("rung_2_contemporaneous_mediator_trap", "2. Zeitgleiche Leistung (Mediator-Falle)", "`standard prev` + **aktuelle** `note_clean`, `is_fail`, `cp_earned` aus Sem. $t$", "robinson_dml_rr"),
        ("rung_3_dynamic_gradeblind_prev", "3. Dynamisch notenblind (`gradeblind`, `prev`)", "Statisch + verzögerte Fehlversuche (`fails_prev`), `cp_rueckstand`, Wiederholungsstatus", "robinson_dml_rr"),
        ("rung_4_dynamic_standard_prev", "4. Dynamisch lokal (`standard`, `prev`)", "Wie Stufe 3 + verzögerte Vorsemester-Note (`gpa_prev` aus $t-1$)", "robinson_dml_rr"),
        ("rung_5_dynamic_standard_cum", "5. Dynamisch kumulativ (`standard`, `cum`)", "Statisch + kumulative Vorhistorie (`gpa_cum_vorher`, `cum_fails_vorher`, `cp_rueckstand` bis $t-1$)", "robinson_dml_rr"),
        ("rung_6_dynamic_oracle_latent", "6. Latentes Orakel (`oracle`, `prev`)", "Wie Stufe 4 + `hidden_motivation_prev`, `hidden_soziale_integration_prev`, `hidden_erwartete_note_prev`, `hidden_overload_prev`", "robinson_dml_rr"),
    ]

    rows_s00: List[List[str]] = []
    rows_s01: List[List[str]] = []
    for r_key, r_title, r_feats, main_est in rungs_meta:
        is_ora = "oracle" in r_key
        is_std = r_key == "rung_4_dynamic_standard_prev"
        for bucket, target_rows in [("S00_placebo_sharp_null", rows_s00), ("S01_baseline_active_effects", rows_s01)]:
            bp = f"{bucket}.{r_key}"
            if main_est == "naive_rr":
                cox_f = "—"
                msm_f = "—"
                dml_f = _pv(SEL_BIAS_JSON, f"{bp}.naive_rr.fachlich")
                dml_u = _pv(SEL_BIAS_JSON, f"{bp}.naive_rr.ueberfachlich")
                dml_p = _pv(SEL_BIAS_JSON, f"{bp}.naive_rr.psychosozial")
            else:
                cox_f = _pv(SEL_BIAS_JSON, f"{bp}.extended_cox_hr.fachlich")
                msm_f = _pv(SEL_BIAS_JSON, f"{bp}.msm_cloglog_hr.fachlich")
                dml_f = _pv(SEL_BIAS_JSON, f"{bp}.robinson_dml_rr.fachlich", bold=(is_ora or is_std))
                dml_u = _pv(SEL_BIAS_JSON, f"{bp}.robinson_dml_rr.ueberfachlich", bold=is_ora)
                dml_p = _pv(SEL_BIAS_JSON, f"{bp}.robinson_dml_rr.psychosozial", bold=is_ora)
            target_rows.append([r_title, r_feats, cox_f, msm_f, dml_f, dml_u, dml_p])

    tbl_s00 = render_markdown_table(
        [
            "Konditionierungsstufe",
            "Kontrollierte Merkmale",
            "Cox HR (`fach`)",
            "MSM HR (`fach`)",
            "DML `RR_step` (`fach`)",
            "DML `RR_step` (`uebf`)",
            "DML `RR_step` (`psych`)",
        ],
        rows_s00,
        alignments=["left", "left", "right", "right", "right", "right", "right"],
    )

    tbl_s01 = render_markdown_table(
        [
            "Konditionierungsstufe",
            "Kontrollierte Merkmale",
            "Cox HR (`fach`)",
            "MSM HR (`fach`)",
            "DML `RR_step` (`fach`)",
            "DML `RR_step` (`uebf`)",
            "DML `RR_step` (`psych`)",
        ],
        rows_s01,
        alignments=["left", "left", "right", "right", "right", "right", "right"],
    )

    mech_sel_line = ""
    if MECH_V51_JSON.exists():
        mech_sel_line = (
            "4. **Direkte Mechanismus-Gegenprobe durch aktivierte Noten-Rückkopplung (`AP 11.8`, $R = $ "
            f"{_pv(MECH_V51_JSON, 'n_seeds', decimals=0)} Seeds auf `S00_placebo_null`):** Schaltet man im Simulator gezielt eine Rückkopplung von Prüfungsnoten auf `soziale_integration` ein (`M1`) und koppelt den Prozess bei gedämpfter exogener Drift stärker an den beobachtbaren Leistungsverlauf (`M2`), schrumpft die `standard − oracle`-Lücke von `Robinson-DML` auf `psychosozial` von "
            f"{_pv(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.m0_baseline_std_minus_ora_gap', signed=True)} auf "
            f"{_pv(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.m2_coupled_trace_std_minus_ora_gap', signed=True, bold=True)} (Reduktion um "
            f"{_pv(MECH_V51_JSON, 'psychosozial_gap_reduction_summary.gap_reduction_m2_vs_m0_pct', decimals=1, suffix=' %', bold=True)}), während `fachlich` bei "
            f"{_pv(MECH_V51_JSON, 'placebo_null_multiseed_regimes.M2_coupled_transcript_trace.fachlich.mean_dml_std_rr')} stabil bleibt."
        )

    lines = [
        "---",
        "created: 2026-12-07",
        "last_updated: 2026-12-15",
        "status: abgeschlossen",
        f"tags: [selektionsbias, confounding, feature-engineering, dml, cox, msm, oracle, dgp-v5.1, {PKG_TAG_LOWER}, provenance]",
        "---",
        "",
        "# Dynamischer Selektionsbias & Feature-Kontrollexperimente (DGP V5.1): Was funktioniert auf welchem Förderkanal?",
        "",
        "> [!IMPORTANT]",
        "> **Leitfrage dieses Synthesedokuments:** Im Verlauf der Projektentwicklung wurden gegen die starke Krisen-Selbstselektion (*Confounding by Indication*) schrittweise verschiedene Kontrollstrategien erprobt — von statischen Eingangsmerkmalen (`hzb_note` + `erwerbstaetigkeit_std`) über zeitgleiche vs. verzögerte Prüfungsmerkmale (`prev` vs. `cum`, `gradeblind` vs. `standard`) bis hin zu latenten `oracle`-Zuständen, 16-Semester-Rollouts, Instrumentvariablen und gezielter Rückkopplungsvariation (`AP 11.8`). Dieses Dokument stellt alle sieben Stufen auf identischen synthetischen Kohorten (`N = 50.000` Studierende, `population_seed = 99999`, **DGP V5.1**) sowohl unter **scharfer Nullwirkung (`S00_placebo_null`, wahres RR exakt `1,0000`)** als auch unter **aktiver Förderung (`S01_baseline`)** direkt nebeneinander.",
        "",
        "---",
        "",
        "## 1. Reiner Deconfounding-Test unter scharfer Nullwirkung (`S00_placebo_null`, wahres RR = `1,0000`)",
        "",
        "Weil in `S00_placebo_null` sowohl Nutzeneffekte als auch Zeitkosten exakt auf `0.0` gesetzt sind, während die Krisen-Selbstselektion vollständig aktiv bleibt, ist jede Abweichung von `1,0000` unmittelbar **verbleibender Selektionsbias**:",
        "",
        tbl_s00,
        "",
        "**Was der Null-Test über die sieben Stufen zeigt:**",
        "1. **Statische Eingangskontrolle (`Stufe 1: blind`, nur `hzb_note` + `erwerbstaetigkeit_std` + Demografie) reicht bei dynamischer Selektion nicht aus:** Zwar sinkt das Scheinrisiko gegenüber dem naiven Vergleich (`fachlich` von "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_0_naive_unadjusted.naive_rr.fachlich')} auf "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_1_static_blind_hzb_erwerb.robinson_dml_rr.fachlich')}), doch weil Studierende erst **nach** konkreten Fehlversuchen und Noteneinbrüchen im Studienverlauf Hilfe suchen, bleibt ein deutlicher dynamischer Selektionsbias bestehen.",
        "2. **Verzögerte dynamische Leistungsmerkmale (`Stufe 3: gradeblind` und `Stufe 4/5: standard prev/cum`) lösen das Problem auf `fachlich` nahezu ganz und auf `ueberfachlich` größtenteils:** Sobald verzögerte Fehlversuche, CP-Rückstand und Vorsemester-Noten (`gpa_prev` bzw. `gpa_cum_vorher`) kontrolliert werden, landet `Robinson-DML` auf `fachlich` bei "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_4_dynamic_standard_prev.robinson_dml_rr.fachlich')} (`prev`) bzw. "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_5_dynamic_standard_cum.robinson_dml_rr.fachlich')} (`cum`) — die beobachtbare Leistungsselektion ist damit kontrolliert.",
        "3. **Auf `psychosozial` scheitern alle rein beobachtbaren Feature-Varianten (`Stufen 1–5`), und erst `oracle` (`Stufe 6`) schließt die Lücke:** Da `soziale_integration` im DGP-V5.1-Basismodus als exogener Random Walk keinem Noten-Feedback unterliegt, bleibt selbst unter `standard cum` ein positiver Rest-Bias ("
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_5_dynamic_standard_cum.robinson_dml_rr.psychosozial')}) stehen; mit Zugriff auf die verzögerten latenten Zustände (`oracle`, `Stufe 6`) fällt der Schätzer sofort auf "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_6_dynamic_oracle_latent.robinson_dml_rr.psychosozial')} (und auf `fachlich` / `ueberfachlich` auf "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_6_dynamic_oracle_latent.robinson_dml_rr.fachlich')} bzw. "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_6_dynamic_oracle_latent.robinson_dml_rr.ueberfachlich')}).",
        *([mech_sel_line] if mech_sel_line else []),
        "",
        "---",
        "",
        "## 2. Dieselben sieben Stufen bei aktiver Förderwirkung (`S01_baseline`, `N = 50.000`)",
        "",
        tbl_s01,
        "",
        "### Auflösung von zwei zentralen Überraschungen auf `S01_baseline`",
        "",
        "1. **Die Mediator-/Overadjustment-Falle zeitgleicher Noten (`Stufe 2`):**  ",
        "   Konditioniert man auf `note_clean`, `is_fail` und `cp_earned` **desselben** Semesters $t$, rechnet man auf `fachlich` genau den kausalen Hauptwirkungspfad (`Support_t -> bessere Prüfungsnote_t -> Bestehen_t`) heraus! Bei festgehaltener Endnote des Semesters $t$ bleibt nur noch die `30 h`-Zeitbelastung des Tutoriums übrig, sodass `Robinson-DML` auf `fachlich` von "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_4_dynamic_standard_prev.robinson_dml_rr.fachlich')} (`standard prev`) auf ein scheinbar schädliches "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_2_contemporaneous_mediator_trap.robinson_dml_rr.fachlich')} springt (`Extended Cox`: "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_2_contemporaneous_mediator_trap.extended_cox_hr.fachlich')}). Deshalb erzwingt `feature_builder.py` strikt verzögerte Leistungsmerkmale bis $t-1$.",
        "2. **Warum selbst `oracle` (`Stufe 6`) im 1-Schritt-Modell auf `fachlich` bei "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_6_dynamic_oracle_latent.robinson_dml_rr.fachlich')} liegt — obwohl das 16-Semester-Knockout-RR "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.fachlich')} beträgt:**  ",
        "   Der Null-Test in Abschnitt 1 belegt, dass `oracle` den Selektionsbias auf `fachlich` bereits bereinigt hat ("
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_6_dynamic_oracle_latent.robinson_dml_rr.fachlich')}). Der verbleibende Unterschied zwischen dem 1-Schritt-Wert und dem 16-Semester-Knockout bzw. "
        f"{_pv(gt_json, 'simulator_ground_truth.att_knockout_hr.fachlich')} (`16-Sem. Nutzer-ATT-IRR`, Personen-Semester-Inzidenzratenverhältnis `Quote / mittlere Dauer`) ist **kein ungelöster Selektionsbias, sondern ein echter Zeithorizont-Unterschied der Wirkungsmechanik**:  ",
        "   - **`ueberfachlich` und `psychosozial`** heben `motivation` bzw. `soziale_integration` direkt in Semester $t$ an und senken damit **sofort im selben Semester $t$** die Abbruchwahrscheinlichkeit (`oracle Robinson-DML`: "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_6_dynamic_oracle_latent.robinson_dml_rr.ueberfachlich')} bzw. "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_6_dynamic_oracle_latent.robinson_dml_rr.psychosozial')}).  ",
        "   - **`fachlich`** verbessert in Semester $t$ zunächst nur die Klausurnoten (bei gleichzeitigen `30 h` Zeitkosten im selben Semester $t$). Innerhalb der zeitbudgetkonformen Teilnahme in Semester 2 liegen das wahre Angebots-ITT (`gt_step_rr` = "
        f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.fachlich.true_step2_offer_itt_rr.mean')}) und der Nutzer-Effekt (`Treated-ATT` = "
        f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.fachlich.true_step2_treated_att_rr.mean')}) eng um die 1-Schritt-`oracle`-Schätzer, während ein unbeschränktes `do(A_2=1)` über die Zeitbudgetgrenze hinweg (`ignore_time_cap = True`: "
        f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.true_sem2_do_all_rr')} vs. `Oracle G-Comp` "
        f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.oracle_gcomp_sem2_do_all_rr')}) zusätzlich Workload-Modulaufschub außerhalb des Beobachtungsträgers auslöst. Seine eigentliche Hauptwirkung entfaltet `fachlich` erst **kumulativ über die Folge-Semester $t+1 \\dots 16$** über Wissens-Carryover (`carryover_wissen`), dauerhaft niedrigere `erwartete_note`, geringeren CP-Rückstand und vermiedene Drittversuche. Sobald man statt eines 1-Schritt-Modells die **16-Semester-Sequenz-G-Computation (`voluntary_offer`)** ausrollt, erfasst das Modell diese Mehrsemester-Kette (`standard`: "
        f"{gcomp_seq_std_sel}, `oracle`: "
        f"{gcomp_seq_ora_sel} gegenüber dem wahren 16-Semester-Gesamteffekt `Welt A/B` = "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B', bold=True)}).",
        "",
        "---",
        "",
        "## 3. Praktische Zusammenfassung: Was funktioniert wann (ohne `oracle`-Zugang)?",
        "",
        "| Förderkanal | Reicht `standard` (`prev` / `cum`) gegen Selektionsbias? | Wichtigste Fallstricke | Empfohlene Identifikationsstrategie ohne `oracle` |",
        "| :--- | :--- | :--- | :--- |",
        "| **`fachlich`** | **Ja, weitgehend** (`S00` DML `prev`: "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_4_dynamic_standard_prev.robinson_dml_rr.fachlich')}) | **1.** Keine zeitgleichen Noten aus Sem. $t$ verwenden (Mediator-Falle!)<br>**2.** 1-Sem.-Modelle sehen nur den kleinen Soforteffekt | Verzögerte `standard`-Historie (`prev`/`cum`) + **mehrsemestriger G-Computation-Rollout** oder verzweigter Landmark-Vergleich (`Welt B_t2`) |",
        "| **`ueberfachlich`** | **Richtung ja, Stärke leicht konservativ** (`S00` DML `prev`: "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_4_dynamic_standard_prev.robinson_dml_rr.ueberfachlich')}; `S01` `std` "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_4_dynamic_standard_prev.robinson_dml_rr.ueberfachlich')} vs. `ora` "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_6_dynamic_oracle_latent.robinson_dml_rr.ueberfachlich')}) | Vorsemester-Noten sind nur ein verrauschtes Teil-Proxy für `motivation` | Cross-Fitted `Robinson-DML` oder `MSM/IPTW` auf verzögerter Historie; ergänzbar durch kurze Motivations-Check-ins |",
        "| **`psychosozial`** | **Nein, strukturelles Rest-Confounding** (`S00` DML `prev`: "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_4_dynamic_standard_prev.robinson_dml_rr.psychosozial')}; `S01` `std` "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_4_dynamic_standard_prev.robinson_dml_rr.psychosozial')} vs. `ora` "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_6_dynamic_oracle_latent.robinson_dml_rr.psychosozial')}) | Keine Rückwirkung der Noten auf `soziale_integration` (im Basismodus unabhängiger Random Walk; nur schwacher Pfad `soziale_integration -> Note`) -> reines Feature-Engineering bleibt weitgehend blind | **Randomisiertes Encouragement-Design (`Z -> A -> Y`, `2SLS`:** schätzt Teilnahme-LATE "
        f"{_pv(IV_JSON, f'{iv_rk_s}.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp')} vs. wahr "
        f"{_pv(IV_JSON, f'{iv_rk_s}.ground_truth.{iv_lk_s}', decimals=2, signed=True, suffix=' pp')}) oder direkte Längsschnitt-Befragung |",
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        "| Dokument | Themenbereich | Bezug zu dieser Übersicht |",
        "| :--- | :--- | :--- |",
        "| [Kausalarchitektur & Rückkopplungslogik DGP V5.1](dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Simulator-Gleichungen | Mathematische Herleitung der 3-Kanal-Selektions- und Wirkungspfade |",
        "| [Master-Synopse DGP V5.1](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Gesamt-Benchmark | Alle 10 Parallelwelten, `R = 50` Multi-Seed-ADEMP, `R = 100` IV und Policy-Targeting |",
        "| [Limitationen & Future Work](../../LIMITATIONEN_FUTURE_WORK.md) | Methodische Grenzen & Ausblick | Rolle der Ground Truth und wie ein soziales Peer-Netzwerk (`Realism-Mode`) den `psychosozial`-Pfad verändert |",
        "| [Grundlagen Survival-Analyse & Zensierung](grundlagen_survival_analyse_und_zensierung.md) | Methodik | Counting-Process-Risikosets, Links-Trunkierung und Zensierungsregeln |",
        "| [Projektübersicht (`README.md`)](../../README.md) | Einstieg | Kompakte Darstellung der drei Leitfragen und 3-Kanal-Logik |",
        "",
    ]

    out_sel = PROJECT_ROOT / "docs" / "04_causal_and_simulation" / "uebersicht_selektionsbias_kontrolle_und_feature_experimente.md"
    out_sel.parent.mkdir(parents=True, exist_ok=True)
    out_sel.write_text("\n".join(lines), encoding="utf-8")
    return out_sel


def main() -> None:
    _refresh_paths()
    if not (V5_OUT / "run_manifest.json").exists():
        is_v51 = (V5_OUT == V51_OUT)
        write_run_manifest(
            V5_OUT,
            run_id="master_benchmark_S01_baseline_v51_and_grid16" if is_v51 else "master_benchmark_S01_baseline_v5_and_grid16",
            dgp_version=str(CONFIG.get("dgp_version", "5.1")) if is_v51 else "5.0",
            config=CONFIG,
            population_seed=99999,
            split_seed=42,
            n_students=50000,
            data_dir="data_v51_grid/S01_baseline" if is_v51 else "data_v5_grid/S01_baseline",
            project_root=PROJECT_ROOT,
            extra={"grid_scenarios": 16, "worlds_per_scenario": 10},
        )
    p_svg = render_policy_budget_crossover_svg()
    p_forest = render_causal_forest_plot_svg(
        project_root=PROJECT_ROOT,
        gt_json=V5_M / "causal_ground_truth_benchmark.json",
        ms_json=MS_JSON,
        stage2_json=STAGE2_JSON,
        stage3_json=STAGE3_JSON,
        vol_audit_json=VOL_AUDIT_JSON,
        iv_json=IV_JSON,
    )
    p_wf = render_worlds_waterfall_and_strata_svg(
        project_root=PROJECT_ROOT,
        gt_json=V5_M / "causal_ground_truth_benchmark.json",
    )
    p_cif = render_deepsurv_cif_calibration_svg(
        project_root=PROJECT_ROOT,
        cif_json=DEEPSURV_CIF_V51_JSON,
    )
    registry_json = PROJECT_ROOT / "docs" / "site" / "results_registry.json"
    p_branch = None
    p_2x2 = None
    p_crowd = None
    p_ope = None
    if registry_json.exists():
        p_branch = render_worlds_branching_timeline_svg(
            project_root=PROJECT_ROOT,
            registry_json=registry_json,
        )
        p_2x2 = render_individual_effect_2x2_svg(
            project_root=PROJECT_ROOT,
            registry_json=registry_json,
        )
        if CROWDING_JSON.exists():
            p_crowd = render_capacity_crowding_svg(
                project_root=PROJECT_ROOT,
                registry_json=registry_json,
            )
        if OPE_JSON.exists():
            p_ope = render_off_policy_evaluation_svg(
                project_root=PROJECT_ROOT,
                registry_json=registry_json,
            )
    p1 = render_master_synopse_v5()
    p2 = render_v41_vs_v50_comparison()
    p3 = render_readme()
    p3_en = render_readme_en_doc()
    p4 = render_executive_summary_en()
    p5 = render_limitations_md()
    p6 = render_selection_bias_overview_md()
    print(
        f"[OK] Gerendert:\n  0a. {p_svg}\n  0b. {p_forest}\n  0c. {p_wf}\n  0d. {p_cif}\n"
        f"  0e. {p_branch}\n  0f. {p_2x2}\n  0g. {p_crowd}\n  0h. {p_ope}\n"
        f"  1. {p1}\n  2. {p2}\n  3a. {p3}\n  3b. {p3_en}\n  4. {p4}\n  5. {p5}\n  6. {p6}"
    )


if __name__ == "__main__":
    main()
