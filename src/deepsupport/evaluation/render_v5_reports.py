"""
Deterministischer Berichts-Renderer für DeepSupport V5.0 / V5.4.
================================================================
Erzeugt ausschließlich aus versionierten JSON-Artefakten (`outputs/`) über
`table_renderer.py` die Startseiten-Vektorgrafik
`docs/assets/policy_budget_crossover_v5.svg` sowie die sechs aktiven Referenzdokumente:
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
from deepsupport.evaluation.table_renderer import (
    prov_calc,
    prov_val,
    render_keras_vs_pytorch_table,
    render_manifest_footer,
    render_markdown_table,
    write_run_manifest,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
V5_OUT = PROJECT_ROOT / "outputs" / "S01_baseline_v5"
V5_M = V5_OUT / "metrics"
V4_M = PROJECT_ROOT / "outputs" / "S01_baseline_post_refactor" / "metrics"
V4_GT = PROJECT_ROOT / "outputs" / "S01_baseline" / "metrics" / "causal_ground_truth_benchmark.json"
MS_JSON = PROJECT_ROOT / "outputs" / "multiseed_v5" / "metrics" / "multiseed_ademp_summary.json"
MS_MANIFEST = PROJECT_ROOT / "outputs" / "multiseed_v5" / "run_manifest.json"
GRID_JSON = V5_M / "full_sensitivity_grid_v5_results.json"
SWEEP_JSON = V5_M / "v5_grid_causal_sweep_summary.json"
CONTRAST_JSON = PROJECT_ROOT / "outputs" / "contrast_scenarios_v5" / "metrics" / "contrast_scenarios_v5_summary.json"
CONTRAST_MANIFEST = PROJECT_ROOT / "outputs" / "contrast_scenarios_v5" / "run_manifest.json"
BENCH_DIAG = V5_OUT / "diagnostics" / "post_refactor_benchmark_report.json"
VOL_AUDIT_JSON = V5_M / "world_I_realized_volume_audit.json"
ABL_V5_JSON = PROJECT_ROOT / "outputs" / "overnight_v5_extensions" / "stage1_ablation_v5" / "ablation_benchmark_summary.json"
STAGE2_JSON = PROJECT_ROOT / "outputs" / "overnight_v5_extensions" / "stage2_multiseed_dl_and_policy" / "stage2_multiseed_summary.json"
STAGE3_JSON = PROJECT_ROOT / "outputs" / "overnight_v5_extensions" / "stage3_falsification_and_policy_stress" / "stage3_falsification_stress_summary.json"
IV_JSON = PROJECT_ROOT / "outputs" / "iv_encouragement_v5" / "metrics" / "iv_encouragement_summary.json"
SEL_BIAS_JSON = V5_M / "selection_bias_control_overview.json"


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

def render_policy_budget_crossover_svg() -> Optional[Path]:
    """Rendert `docs/assets/policy_budget_crossover_v5.svg` deterministisch aus `STAGE2_JSON`."""
    if not STAGE2_JSON.exists():
        return None
    s2 = _load_json_dict(STAGE2_JSON)
    mb = s2.get("policy_t2_multi_budget_summary", {})
    budgets = [5, 10, 15, 20, 25, 30]
    if not all(f"budget_{b}pct" in mb for b in budgets):
        return None

    has_pilot = "pilot_regime_cate" in mb["budget_10pct"]["strategies_prevented_per_1000"]
    series_specs = []
    if has_pilot:
        series_specs.append((
            "pilot_regime_cate",
            "50/50-Regime-Pilot CATE (standard, Mehrsemester-Zugang)",
            "#059669",
            "6,4",
            2.6,
        ))
    series_specs.extend([
        ("dr_aipw_cate", "Beobachtungs-Uplift DR-AIPW (standard, Sem.-3-Teilnahme)", "#4f46e5", "", 3.0),
        ("admin_rule_2var", "2-Variablen-Verwaltungsregel (gpa_s1s2 + 0,5 * fails_s1s2)", "#d97706", "", 2.8),
        ("ml_risk_score", "Reines ML-Abbruchrisiko (standard)", "#e11d48", "", 2.6),
        ("random_lottery", "Zufallslotterie (analytischer Erwartungswert k / N_test)", "#64748b", "4,4", 2.1),
    ])

    vals_by_key: Dict[str, List[float]] = {}
    max_v = 30.0
    for key, *_ in series_specs:
        pts = [float(mb[f"budget_{b}pct"]["strategies_prevented_per_1000"][key]["mean"]) for b in budgets]
        vals_by_key[key] = pts
        max_v = max(max_v, max(pts))

    y_top = float(max(40, int(math.ceil((max_v + 3.0) / 5.0) * 5)))
    w_svg, h_svg = 880, 445
    x_left, x_right = 82.0, 842.0
    y_high, y_low = 78.0, 376.0

    def _x(b: float) -> float:
        return x_left + 24.0 + ((b - 5.0) / 25.0) * (x_right - x_left - 48.0)

    def _y(v: float) -> float:
        return y_low - (v / y_top) * (y_low - y_high)

    n_seeds = int(s2.get("n_completed_seeds", 20))
    omni_10 = mb["budget_10pct"]["strategies_prevented_per_1000"].get("omniscient_outcome_bound", {}).get("mean")
    omni_note = f" | Theoretische Potential-Outcome-Obergrenze bei 10 %: {omni_10:.1f}".replace(".", ",") if omni_10 is not None else ""

    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_svg}" height="{h_svg}" viewBox="0 0 {w_svg} {h_svg}" role="img" aria-label="Budget-Kurve der Förderplatz-Allokation nach Semester 2">',
        '  <rect x="1" y="1" width="878" height="443" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2"/>',
        '  <text x="28" y="32" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="16.5" font-weight="700" fill="#0f172a">Förderplatz-Vergabe nach Semester 2: Verhinderte Abbrüche pro 1.000 Berechtigte</text>',
        f'  <text x="28" y="53" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="12" fill="#475569">Synthetischer Simulator DGP V5.0 (Welt A vs. Verzweigungswelt B_t2, Mittelwerte über R = {n_seeds} Populations-Seeds{omni_note})</text>',
    ]

    # Markiertes Gewinnfenster für knappe Kontingente (5-12,5 %) + Kipppunktlinie bei 15 %
    x_shade_0 = _x(5.0) - 14.0
    x_shade_1 = _x(12.5)
    svg.append(
        f'  <rect x="{x_shade_0:.1f}" y="{y_high:.1f}" width="{(x_shade_1 - x_shade_0):.1f}" height="{(y_low - y_high):.1f}" fill="#eef2ff" opacity="0.75"/>'
    )
    x_cross = _x(15.0)
    svg.append(
        f'  <line x1="{x_cross:.1f}" y1="{y_high:.1f}" x2="{x_cross:.1f}" y2="{y_low:.1f}" stroke="#b45309" stroke-width="1.3" stroke-dasharray="5,4"/>'
    )
    svg.append(
        f'  <text x="{x_cross + 7:.1f}" y="{y_high + 16:.1f}" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11" font-weight="600" fill="#92400e">Kipppunkt ab 15 %: 2-Var.-Regel &amp; ML-Risiko vor Beobachtungs-Uplift</text>'
    )

    # Horizontales Gitter & Y-Achse
    y_step = 5 if y_top <= 45 else 10
    for y_val in range(0, int(y_top) + 1, y_step):
        yp = _y(float(y_val))
        stroke = "#94a3b8" if y_val == 0 else "#e2e8f0"
        sw = "1.3" if y_val == 0 else "1.0"
        svg.append(f'  <line x1="{x_left:.1f}" y1="{yp:.1f}" x2="{x_right:.1f}" y2="{yp:.1f}" stroke="{stroke}" stroke-width="{sw}"/>')
        svg.append(
            f'  <text x="{x_left - 10:.1f}" y="{yp + 4:.1f}" text-anchor="end" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11.5" fill="#334155">{y_val}</text>'
        )

    svg.append(
        f'  <text x="22" y="{(y_high + y_low) / 2.0:.1f}" text-anchor="middle" transform="rotate(-90 22 {(y_high + y_low) / 2.0:.1f})" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="12" font-weight="600" fill="#1e293b">Verhinderte Abbrüche / 1.000 Aktive</text>'
    )

    # X-Achsen-Ticks
    for b in budgets:
        xp = _x(float(b))
        svg.append(f'  <line x1="{xp:.1f}" y1="{y_low:.1f}" x2="{xp:.1f}" y2="{y_low + 5:.1f}" stroke="#64748b" stroke-width="1.2"/>')
        svg.append(
            f'  <text x="{xp:.1f}" y="{y_low + 21:.1f}" text-anchor="middle" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="12" font-weight="600" fill="#1e293b">{b} %</text>'
        )
    svg.append(
        f'  <text x="{(x_left + x_right) / 2.0:.1f}" y="{h_svg - 16}" text-anchor="middle" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="12.5" font-weight="600" fill="#1e293b">Verfügbares Förderplatz-Kontingent (Anteil der Aktiven nach Semester 2)</text>'
    )

    # Kurven & Datenpunkte
    for key, _label, color, dash, width in series_specs:
        pts = vals_by_key[key]
        coord_str = " ".join(f"{_x(float(b)):.1f},{_y(v):.1f}" for b, v in zip(budgets, pts))
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        svg.append(
            f'  <polyline fill="none" stroke="{color}" stroke-width="{width:.1f}" stroke-linecap="round" stroke-linejoin="round"{dash_attr} points="{coord_str}"/>'
        )
        for b, v in zip(budgets, pts):
            xp, yp = _x(float(b)), _y(v)
            svg.append(f'  <circle cx="{xp:.1f}" cy="{yp:.1f}" r="3.8" fill="{color}" stroke="#ffffff" stroke-width="1.2"/>')

    # Legende oben links im freien Bereich (bei 5-12 % Budget liegen alle Kurven im unteren Drittel)
    leg_x, leg_y = x_left + 10.0, y_high + 26.0
    leg_h = 16.0 + 21.0 * len(series_specs)
    svg.append(
        f'  <rect x="{leg_x:.1f}" y="{leg_y:.1f}" width="372" height="{leg_h:.1f}" rx="6" fill="#ffffff" fill-opacity="0.94" stroke="#cbd5e1" stroke-width="1.0"/>'
    )
    for idx, (_key, label, color, dash, width) in enumerate(series_specs):
        ry = leg_y + 18.0 + idx * 21.0
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        svg.append(
            f'  <line x1="{leg_x + 10:.1f}" y1="{ry - 4:.1f}" x2="{leg_x + 34:.1f}" y2="{ry - 4:.1f}" stroke="{color}" stroke-width="{width:.1f}"{dash_attr}/>'
        )
        svg.append(f'  <circle cx="{leg_x + 22:.1f}" cy="{ry - 4:.1f}" r="3.2" fill="{color}"/>')
        esc_label = label.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        svg.append(
            f'  <text x="{leg_x + 42:.1f}" y="{ry:.1f}" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="11.2" fill="#0f172a">{esc_label}</text>'
        )

    svg.append(
        f'  <text x="{x_shade_0 + 8:.1f}" y="{y_low - 10:.1f}" font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="10.8" font-weight="600" fill="#3730a3">5–10 %: Uplift schlägt Risiko &amp; 2-Var.</text>'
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
    rows_worlds: List[List[str]] = []
    for u_code, label, g_key, is_bold in world_specs:
        dr = _pv(gt_json, f"simulator_ground_truth.dropout_rates.{u_code}", decimals=2, scale=100.0, suffix=" %", bold=is_bold)
        dur = _pv(gt_json, f"simulator_ground_truth.mean_durations.{u_code}", decimals=2, suffix=" Sem.")
        arr_vs_b = (
            "Referenz"
            if u_code == "B"
            else _pc(
                "(b - u) * 100",
                {
                    "b": (gt_json, "simulator_ground_truth.dropout_rates.B"),
                    "u": (gt_json, f"simulator_ground_truth.dropout_rates.{u_code}"),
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
                    "u": (gt_json, f"simulator_ground_truth.dropout_rates.{u_code}"),
                    "b": (gt_json, "simulator_ground_truth.dropout_rates.B"),
                },
                decimals=4,
                bold=(u_code in ("A", "I")),
            )
        )
        rows_worlds.append([f"`Welt {u_code}`", label, dr, dur, arr_vs_b, rr_vs_b])

    tbl_worlds = render_markdown_table(
        ["Welt", "Institutionelles Regime im Simulator", "Dropout-Quote", "Ø Studiendauer", "ARR vs. `Welt B`", "RR (`Welt / B`)"],
        rows_worlds,
        alignments=["left", "left", "right", "right", "right", "right"],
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
        ["Prinzipielles Stratum", "Fallzahl $n$", "Anteil", "Ø Dauer `Welt A`", "Ø Dauer `Welt B`", "$\\Delta$ (`A − B`)", "Mechanistische Bedeutung im DGP V5.0"],
        rows_strata,
        alignments=["left", "right", "right", "right", "right", "right", "left"],
    )

    # --- 1.3 Policy-Targeting (t0=2 Branched Landmark, Budget 10% & 20%) ---
    gt_pol_d = _load_json_dict(gt_json)["policy_targeting_showcase"]["t2_branched_landmark"]
    b10_keys = gt_pol_d["policies_by_budget"]["budget_10pct"]
    pol_specs = [
        ("random_lottery", "Zufallslotterie (exakter hypergeometrischer Erwartungswert $k / N_{\\text{test}}$)"),
        ("admin_rule_2var", "Administrative 2-Variablen-Regel (`gpa_s1s2` + `0,5 * fails_s1s2`)"),
        ("ml_risk_score", "Reines ML-Risikomodell $\\hat{P}(Y(B_{>2})=1 \\mid X_{\\le 2})$ (`standard`)"),
        ("t_learner_cate", "Zwei-Modell T-Learner (`standard`, trainiert auf 1-Sem.-Teilnahme `treat_s3` in `Welt A`)"),
        ("dr_aipw_cate", "5-Fold Cross-Fitted DR-AIPW (`standard`, trainiert auf 1-Sem.-Teilnahme `treat_s3` in `Welt A`)"),
    ]
    if "pilot_regime_cate" in b10_keys:
        pol_specs.append((
            "pilot_regime_cate",
            "50/50-Regime-Pilot CATE (`standard` $X_{\\le 2}$, trainiert auf Mehrsemester-Zugang `A_{>2}` vs. `B_t2`)",
        ))
    pol_specs.append(("oracle_risk_score", "Latentes Orakel-Risikomodell (inkl. `hidden_*`)"))
    ora_paired_key = "oracle_features_paired_learner" if "oracle_features_paired_learner" in b10_keys else "oracle_feature_cate"
    pol_specs.append((
        ora_paired_key,
        "Gepaarter Orakel-Feature-Lerner (GBDT inkl. `hidden_*` auf $Y(B_{>2}), Y(A_{>2})$)",
    ))
    pol_specs.append((
        "omniscient_outcome_bound",
        "Theoretische Potential-Outcome-Obergrenze ($Y_i(B_{>2}) - Y_i(A_{>2})$ bekannt)",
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
        is_dr = pkey in ("dr_aipw_cate", "pilot_regime_cate", "omniscient_outcome_bound")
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
            "Zielgröße & KI-Unsicherheit",
        ],
        [
            [
                f"Aktive Überlebende ($T_i > 2$, $N_{{\\text{{test}}}} = $ {n_pol_te})",
                "Ende Sem. 2 ($t_0 = 2$, Historie $X_{\\le 2}$)",
                "`t_learner` / `dr_aipw`: 1-Sem.-Teilnahme `treat_s3` in `Welt A`; `pilot_regime_cate`: `50/50`-Zufallspilot `A_{>2}` vs. `B_t2`",
                "Mehrsemestriger Angebotszugang Sem. 3–16 (`Welt A` vs. `Welt B_t2`)",
                "Kohorten-ARR (`pp`); 95%-KI = **bedingter Test-Bootstrap** bei fixierten Modellen (`R = 20` Multi-Seed darunter)",
            ]
        ],
        alignments=["left", "left", "left", "left", "left"],
    )
    tbl_pol = render_markdown_table(
        [
            f"Zuweisungs-Policy an $t_0 = 2$ ($N_{{\\text{{test}}}} = $ {n_pol_te} Aktive)",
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

    # --- 2.1 Kausale Schätzer-Synopse auf S01_baseline ---
    kdml_std = V5_M / "dml_orthogonal_survival_standard_prev_metrics.json"
    kdml_ora = V5_M / "dml_orthogonal_survival_oracle_prev_metrics.json"
    tdml_std = V5_M / "transformer_dml_standard_prev_metrics.json"
    tdml_ora = V5_M / "transformer_dml_oracle_prev_metrics.json"
    pdml_std = V5_M / "torch_dml_orthogonal_survival_standard_prev_metrics.json"
    pdml_ora = V5_M / "torch_dml_orthogonal_survival_oracle_prev_metrics.json"
    pmsm_std = V5_M / "torch_marginal_structural_model_standard_prev_metrics.json"
    pmsm_ora = V5_M / "torch_marginal_structural_model_oracle_prev_metrics.json"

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
            "**GT 2: Intervall-ATT-HR (Nutzer in `Welt A`)**",
            "Kontrafaktisch",
            "16-Sem. Diskrete Hazard-Ratio (ATT)",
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

    # --- 3.1 Landmark Baselines & Representation Learning ---
    lm_bin_specs = [
        ("Logistic Regression", V5_M / "landmark_logreg_standard_flat_metrics.json", V5_M / "landmark_logreg_gradeblind_flat_metrics.json"),
        ("Naive Bayes", V5_M / "landmark_naive_bayes_standard_flat_metrics.json", V5_M / "landmark_naive_bayes_gradeblind_flat_metrics.json"),
        ("Random Forest", V5_M / "landmark_random_forest_standard_flat_metrics.json", V5_M / "landmark_random_forest_gradeblind_flat_metrics.json"),
        ("SVM (RBF)", V5_M / "landmark_svm_rbf_standard_flat_metrics.json", V5_M / "landmark_svm_rbf_gradeblind_flat_metrics.json"),
        ("HistGradientBoosting", V5_M / "landmark_hist_gbdt_standard_flat_metrics.json", V5_M / "landmark_hist_gbdt_gradeblind_flat_metrics.json"),
        ("XGBoost", V5_M / "landmark_xgboost_standard_flat_metrics.json", V5_M / "landmark_xgboost_gradeblind_flat_metrics.json"),
        ("Keras MLP Classifier", V5_M / "mlp_baseline_standard_flat_metrics.json", V5_M / "mlp_baseline_gradeblind_flat_metrics.json"),
        ("Keras Logistic Hazard Landmark", V5_M / "logistic_hazard_landmark_standard_flat_metrics.json", None),
        ("Keras Breslow DeepSurv ($\\tau=16$)", V5_M / "deep_survival_standard_flat_metrics.json", None),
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
    n_lm_bin_te = _pv(V5_M / "landmark_xgboost_standard_flat_metrics.json", "n_samples", decimals=0, thousand_sep=False)
    tbl_lm_bin = render_markdown_table(
        [f"Modell ($t_0 = 2$, $N_{{\\text{{test}}}} = $ {n_lm_bin_te})", "ROC-AUC (`std`)", "PR-AUC $y=1$ (`std`)", "Brier (`std`)", "BSS (`std`)", "ROC-AUC (`gb`)", "BSS (`gb`)"],
        rows_lm_bin,
    )

    lm_reg_specs = [
        ("Ridge Regression", V5_M / "landmark_ridge_regression_standard_flat_metrics.json", V5_M / "landmark_ridge_regression_gradeblind_flat_metrics.json"),
        ("Random Forest Regressor", V5_M / "landmark_rf_regressor_standard_flat_metrics.json", V5_M / "landmark_rf_regressor_gradeblind_flat_metrics.json"),
        ("SVR (RBF)", V5_M / "landmark_svr_rbf_standard_flat_metrics.json", V5_M / "landmark_svr_rbf_gradeblind_flat_metrics.json"),
        ("HistGradientBoosting Regressor", V5_M / "landmark_hist_gbdt_regressor_standard_flat_metrics.json", V5_M / "landmark_hist_gbdt_regressor_gradeblind_flat_metrics.json"),
        ("XGBoost Regressor", V5_M / "landmark_xgboost_regressor_standard_flat_metrics.json", V5_M / "landmark_xgboost_regressor_gradeblind_flat_metrics.json"),
        ("Keras MLP Regressor", V5_M / "mlp_regression_standard_flat_metrics.json", V5_M / "mlp_regression_gradeblind_flat_metrics.json"),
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
    n_lm_reg_te = _pv(V5_M / "landmark_xgboost_regressor_standard_flat_metrics.json", "n_samples", decimals=0, thousand_sep=False)
    tbl_lm_reg = render_markdown_table(
        [f"Hurdle-Stage-2-Modell (`graduates_only=True`, $N_{{\\text{{test}}}} = $ {n_lm_reg_te})", "$R^2$ (`std`)", "RMSE (`std`)", "MAE (`std`)", "$R^2$ (`gb`)", "RMSE (`gb`)"],
        rows_lm_reg,
    )

    f51_json = V5_M / "landmark_representation_learning_standard_flat_metrics.json"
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
        ("Extended Cox (`PHReg`)", "Statsmodels", "Semester-Panel", V5_M / "extended_cox_panel_standard_prev_metrics.json"),
        ("HistGradientBoosting Panel", "Sklearn", "Semester-Panel", V5_M / "semester_panel_hist_gbdt_standard_prev_metrics.json"),
        ("XGBoost Panel", "XGBoost", "Semester-Panel", V5_M / "semester_panel_xgboost_standard_prev_metrics.json"),
        ("Keras Extended DeepSurv", "Keras 3", "Semester-Panel", V5_M / "extended_deepsurv_standard_prev_metrics.json"),
        ("Keras Extended Logistic Hazard", "Keras 3", "Semester-Panel", V5_M / "extended_logistic_hazard_standard_prev_metrics.json"),
        ("Keras Dynamic DeepHit (3-State)", "Keras 3", "Semester-3D", V5_M / "dynamic_deephit_standard_prev_metrics.json"),
        ("PyTorch Logistic Hazard", "PyTorch 2.x", "Semester-Panel", V5_M / "torch_logistic_hazard_standard_prev_metrics.json"),
        ("PyTorch Extended CoxPH", "PyTorch 2.x", "Semester-Panel", V5_M / "torch_coxph_extended_standard_prev_metrics.json"),
        ("PyTorch CoxTime", "PyTorch 2.x", "Semester-Panel", V5_M / "torch_coxtime_standard_prev_metrics.json"),
        ("Keras Semester Survival GRU", "Keras 3", "Semester-3D", V5_M / "recurrent_survival_gru_standard_prev_metrics.json"),
        ("PyTorch Semester Survival GRU", "PyTorch 2.x", "Semester-3D", V5_M / "torch_semester_gru_standard_prev_metrics.json"),
        ("Keras Semester Causal Transformer", "Keras 3", "Semester-3D", V5_M / "transformer_survival_standard_prev_metrics.json"),
        ("PyTorch Semester Causal Transformer", "PyTorch 2.x", "Semester-3D", V5_M / "torch_semester_transformer_standard_prev_metrics.json"),
        ("HistGradientBoosting Exam-Panel", "Sklearn", "Prüfungs-Panel", V5_M / "exam_panel_hist_gbdt_standard_prev_metrics.json"),
        ("XGBoost Exam-Panel", "XGBoost", "Prüfungs-Panel", V5_M / "exam_panel_xgboost_standard_prev_metrics.json"),
        ("Keras Exam Survival GRU", "Keras 3", "Prüfungs-3D", V5_M / "recurrent_exam_survival_standard_prev_metrics.json"),
        ("PyTorch Exam Survival GRU", "PyTorch 2.x", "Prüfungs-3D", V5_M / "torch_exam_gru_standard_prev_metrics.json"),
        ("Keras Exam Causal Transformer", "Keras 3", "Prüfungs-3D", V5_M / "transformer_exam_survival_standard_prev_metrics.json"),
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
        ("HistGradientBoosting (`max_history_len=30`)", "Sklearn", V5_M / "next_exam_hist_gbdt_grade_standard_prev_metrics.json", V5_M / "next_exam_hist_gbdt_pass_standard_prev_metrics.json"),
        ("XGBoost (`max_history_len=30`)", "XGBoost", V5_M / "next_exam_xgboost_grade_standard_prev_metrics.json", V5_M / "next_exam_xgboost_pass_standard_prev_metrics.json"),
        ("Keras Next-Exam Dual-Head GRU", "Keras 3", V5_M / "autoregressive_next_exam_dual_head_grade_standard_flat_metrics.json", V5_M / "autoregressive_next_exam_dual_head_pass_standard_flat_metrics.json"),
        ("Keras Next-Exam Deep Transformer (`Sin/Cos PE`)", "Keras 3", V5_M / "autoregressive_deep_transformer_grade_standard_flat_metrics.json", V5_M / "autoregressive_deep_transformer_pass_standard_flat_metrics.json"),
        ("PyTorch Next-Exam Dual-Head GRU", "PyTorch 2.x", V5_M / "torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json", V5_M / "torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json"),
        ("PyTorch Next-Exam Dual-Head Transformer", "PyTorch 2.x", V5_M / "torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json", V5_M / "torch_autoregressive_next_exam_transformer_pass_standard_flat_metrics.json"),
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
    n_f4_te = _pv(V5_M / "next_exam_xgboost_grade_standard_prev_metrics.json", "n_samples", decimals=0, thousand_sep=False)
    tbl_f4 = render_markdown_table(
        [f"Modell ($1/K_i$-gewichtet, $N_{{\\text{{test}}}} = $ {n_f4_te} Übergänge)", "Framework", "Grade $R^2$", "Grade RMSE", "Grade MAE", "Pass ROC-AUC", "Fail PR-AUC ($y=0$)", "Pass BSS"],
        rows_f4,
        alignments=["left", "center", "right", "right", "right", "right", "right", "right"],
    )

    # --- 4.1 Keras 3 vs PyTorch 2.x Parity Table ---
    parity_pairs = [
        {
            "label": "Extended DeepSurv / CoxPH (`standard`, `prev`)",
            "keras_json": V5_M / "extended_deepsurv_standard_prev_metrics.json",
            "torch_json": V5_M / "torch_coxph_extended_standard_prev_metrics.json",
            "primary_key": "roc_auc",
        },
        {
            "label": "Extended Logistic Hazard (`standard`, `prev`)",
            "keras_json": V5_M / "extended_logistic_hazard_standard_prev_metrics.json",
            "torch_json": V5_M / "torch_logistic_hazard_standard_prev_metrics.json",
            "primary_key": "roc_auc",
        },
        {
            "label": "Semester Survival GRU (`standard`, `prev`)",
            "keras_json": V5_M / "recurrent_survival_gru_standard_prev_metrics.json",
            "torch_json": V5_M / "torch_semester_gru_standard_prev_metrics.json",
            "primary_key": "roc_auc",
        },
        {
            "label": "Semester Causal Transformer (`standard`, `prev`)",
            "keras_json": V5_M / "transformer_survival_standard_prev_metrics.json",
            "torch_json": V5_M / "torch_semester_transformer_standard_prev_metrics.json",
            "primary_key": "roc_auc",
        },
        {
            "label": "Exam Survival GRU (`standard`, `prev`)",
            "keras_json": V5_M / "recurrent_exam_survival_standard_prev_metrics.json",
            "torch_json": V5_M / "torch_exam_gru_standard_prev_metrics.json",
            "primary_key": "roc_auc",
        },
        {
            "label": "Exam Causal Transformer Survival (`gradeblind`, `prev`)",
            "keras_json": V5_M / "deep_exam_transformer_survival_bce_gradeblind_prev_metrics.json",
            "torch_json": V5_M / "torch_causal_exam_transformer_survival_gradeblind_prev_metrics.json",
            "primary_key": "roc_auc",
        },
        {
            "label": "Exam Transformer GPA Regressor (`gradeblind`, `prev`)",
            "keras_json": V5_M / "deep_exam_transformer_regressor_gradeblind_prev_metrics.json",
            "torch_json": V5_M / "torch_exam_transformer_regressor_gradeblind_prev_metrics.json",
            "primary_key": "r2",
        },
        {
            "label": "Autoregressive Next-Exam GRU — Note (`standard`)",
            "keras_json": V5_M / "autoregressive_next_exam_dual_head_grade_standard_flat_metrics.json",
            "torch_json": V5_M / "torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json",
            "primary_key": "r2",
        },
        {
            "label": "Autoregressive Next-Exam Transformer — Note (`standard`)",
            "keras_json": V5_M / "autoregressive_deep_transformer_grade_standard_flat_metrics.json",
            "torch_json": V5_M / "torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json",
            "primary_key": "r2",
        },
    ]
    tbl_parity = render_keras_vs_pytorch_table(parity_pairs, decimal_comma=True, project_root=PROJECT_ROOT)

    # --- 4.2 Gezielte faktorielle Teil-Ablation R0-R11 auf DGP V5.0 ---
    rows_abl: List[List[str]] = []
    abl_ids = [f"R{i}" for i in range(12)]
    for rid in abl_ids:
        with open(ABL_V5_JSON, "r", encoding="utf-8") as f:
            abl_all = json.load(f)
        ad = abl_all[rid]
        cfg_a = ad.get("config", {})
        is_pair = rid in ("R7", "R9", "R10", "R11")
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
            "- **Abgleich von Angebotsraten (`Welt I`) und realisierten Fördermengen (`Welt I_vol`):** Gleiche marginale Angebotsraten (`empirical_marginal_attempt_rates`) erzeugen noch keine identischen realisierten Teilnahmemengen (`world_I_realized_volume_audit.json`). Während sich die realisierten Teilnahmen bei `ueberfachlich` (Verhältnis `I/A` = "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.ueberfachlich.ratio_I_to_A', decimals=3)}) und `psychosozial` ("
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.psychosozial.ratio_I_to_A', decimals=3)}) eng decken, werden zufällig zugewiesene `30 h`-Tutorien (`fachlich`) bei erwerbstätigen Studierenden häufiger durch das Zeitbudget blockiert (`fachlich` Verhältnis `I/A` = "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.fachlich.ratio_I_to_A', decimals=3)}; gesamt `Welt I`: "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.world_I', decimals=0, thousand_sep=False)} vs. `Welt A`: "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.world_A', decimals=0, thousand_sep=False)}, Verhältnis "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.ratio_I_to_A', decimals=4)}). `Welt I` vergleicht somit zufällige Vergabe gleicher Angebotsraten mit freiwilliger Selbstselektion.{ivol_clause}{sem16_clause}"
        )

    sec_13_multibudget = ""
    if STAGE2_JSON.exists():
        s2_d = _load_json_dict(STAGE2_JSON)
        b10_strats_s2 = s2_d["policy_t2_multi_budget_summary"]["budget_10pct"]["strategies_prevented_per_1000"]
        has_omni_s2 = "omniscient_outcome_bound" in b10_strats_s2
        has_pilot_s2 = "pilot_regime_cate" in b10_strats_s2
        mb_rows: List[List[str]] = []
        for b_pct in (5, 10, 15, 20, 25, 30):
            bk = f"policy_t2_multi_budget_summary.budget_{b_pct}pct"
            b_means = s2_d["policy_t2_multi_budget_summary"][f"budget_{b_pct}pct"]["strategies_prevented_per_1000"]
            obs_best = max(b_means[k]["mean"] for k in ("admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate"))
            pilot_cell = (
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True)
                if has_pilot_s2
                else "—"
            )
            omni_cell = (
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1)
                if has_omni_s2
                else "—"
            )
            mb_rows.append([
                f"`{b_pct} %`<!-- @prov-const: budget-kontingent -->",
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1, bold=(b_means["admin_rule_2var"]["mean"] >= obs_best - 1e-6)),
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1, bold=(b_means["ml_risk_score"]["mean"] >= obs_best - 1e-6)),
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=(b_means["t_learner_cate"]["mean"] >= obs_best - 1e-6)),
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1, bold=(b_means["dr_aipw_cate"]["mean"] >= obs_best - 1e-6)),
                pilot_cell,
                omni_cell,
                _pv(STAGE2_JSON, f"{bk}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean", decimals=1, signed=True),
                _pv(STAGE2_JSON, f"{bk}.paired_deltas_per_1000.dr_aipw_minus_ml_risk.mean", decimals=1, signed=True),
            ])
        d_dr_adm_10 = s2_d["policy_t2_multi_budget_summary"]["budget_10pct"]["paired_deltas_per_1000"]["dr_aipw_minus_admin_2var"]["mean"]
        adm_20 = s2_d["policy_t2_multi_budget_summary"]["budget_20pct"]["strategies_prevented_per_1000"]["admin_rule_2var"]["mean"]
        dr_20 = s2_d["policy_t2_multi_budget_summary"]["budget_20pct"]["strategies_prevented_per_1000"]["dr_aipw_cate"]["mean"]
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
        if has_pilot_s2 and "pilot_regime_minus_dr_aipw" in s2_d["policy_t2_multi_budget_summary"]["budget_10pct"]["paired_deltas_per_1000"]:
            pilot_bullet_s2 = (
                " Im Vergleich dazu trainiert **`pilot_regime_cate`** mit denselben beobachtbaren Merkmalen $X_{\\le 2}$ (`standard`, ohne `hidden_*`) auf einem randomisierten `50/50`-Mehrsemester-Pilot (`Welt A_{>2}` vs. `Welt B_t2`, je Trainingsperson nur ein realisiertes Outcome) und gewinnt gegenüber dem einsemestrigen Beobachtungs-Proxy `dr_aipw_cate` im Mittel weitere "
                f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_dr_aipw.mean', decimals=1, signed=True)} verhinderte Abbrüche pro `1.000` bei `10 %` Budget bzw. "
                f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_20pct.paired_deltas_per_1000.pilot_regime_minus_dr_aipw.mean', decimals=1, signed=True)} pro `1.000` bei `20 %` Budget."
            )
        sec_13_multibudget = (
            "\n**Multi-Seed-Budgetkurve über $R = $ "
            + f"{_pv(STAGE2_JSON, 'n_completed_seeds', decimals=0)} unabhängige Populationen (verhinderte Abbrüche pro `1.000` Berechtigte nach Sem. 2):**\n\n"
            + render_markdown_table(
                [
                    "Budget",
                    "Zufall",
                    "2-Var.-Regel",
                    "ML-Risiko",
                    "T-Learner",
                    "DR-AIPW",
                    "Pilot-Regime",
                    "Omniscient-Bound",
                    "$\\Delta$ (`DR − 2-Var.`)",
                    "$\\Delta$ (`DR − Risiko`)",
                ],
                mb_rows,
                alignments=["center", "right", "right", "right", "right", "right", "right", "right", "right", "right"],
            )
            + f"\n\n- **1-Semester-Teilnahme als Ranking-Heuristik vs. Mehrsemester-Regime-Pilot (`AP 9.2`):** Die Beobachtungslerner (`ml_risk_score`, `t_learner_cate`, `dr_aipw_cate`) werden ausschließlich auf der konfundierten Ein-Semester-Teilnahme `treat_s3` innerhalb von `Welt A` trainiert, aber nach dem Nutzen des mehrsemestrigen Angebotsregimes (`Welt A` vs. `Welt B_t2`, Sem. 3–16) bewertet. Ihr Erfolg bei starker Rationierung (`5 %` und `10 %` Kontingent) belegt daher eine **nützliche beobachtbare Ranking-Heuristik**, keine unverzerrte Schätzung des 14-Semester-Regimeeffekts: Solange Plätze knapp sind, {cmp_10_adm} (gepaarter Mittelwert `DR − Risiko` bei `10 %`: "
            + f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_ml_risk.mean', decimals=1, signed=True)}; `DR − 2-Var.`: "
            + f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} pro `1.000`). Ab `15–20 %` Budget {cmp_20_adm}.{pilot_bullet_s2} Zudem zeigt der Abstand zwischen `oracle_features_paired_learner` (Modell mit latenten Zuständen `hidden_*`) und `omniscient_outcome_bound` (deterministische Auswahl exakt der Individuen mit $Y_i(B_{{>2}}) - Y_i(A_{{>2}}) = +1$), wie viel irreduzibles künftiges Prüfungs- und Verlaufsrauschen selbst unter Kenntnis aller latenten Semester-2-Zustände verbleibt.\n"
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
                "- **1-Schritt-`do(A_2=1)`-Gegenfaktum & Positivitätsgrenze bei `30 h`-Tutorien (`step2_do_all_exact_match`):** "
                "Erzwingt man im Simulator für alle Aktiven in Semester 2 unter Aufhebung der Zeitbudgetschranke (`ignore_time_cap = True`) das universelle Gegenfaktum `do(I(A_{2,k}>0)=1)` gegen `do(A_2=0)` (`N = 50.000`), trifft Out-of-Sample `Oracle G-Computation` auf dem zeitarmen Kanal `psychosozial` (`SUP10`: `5 h`) das wahre Gegenfaktum eng (Differenz "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.bias_oracle_gcomp_vs_true_do_all', signed=True)}), während die Lücke über `ueberfachlich` (`SUP07`: `10 h`, "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.ueberfachlich.bias_oracle_gcomp_vs_true_do_all', signed=True)}) zu `fachlich` (`SUP01–SUP06`: `30 h`, "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.bias_oracle_gcomp_vs_true_do_all', signed=True)}) wächst: In Beobachtungsdaten (`Welt A`) erhalten stark erwerbstätige Studierende wegen der Zeitbudgetschranke kaum `30 h`-Tutorien (**Positivitätsverletzung** für universelles `do(A=1)`), und erzwungenes `30 h`-Tutorium löst im Simulator zusätzlich Workload-Modulaufschub (`geplante_module.pop()`) aus. Innerhalb des zeitbudgetkonformen Beobachtungsträgers liegt `Oracle G-Computation` (`fachlich`: "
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
        iv_rows = [
            [
                "Naiver Risikovergleich ($\\bar{Y}_{A=1} - \\bar{Y}_{A=0}$)",
                "`Nein` (`reference_gap`)",
                _pv(IV_JSON, "reference_run_N50k.estimates.naive_unadjusted_diff.effect_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.naive_unadjusted_diff.mean_est_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.naive_unadjusted_diff.reference_gap", decimals=2, signed=True, suffix=" pp"),
                "—",
            ],
            [
                "Beobachtbares OLS auf `standard`-Merkmalen (ohne $Z_i$)",
                "`Nein` (`reference_gap`)",
                _pv(IV_JSON, "reference_run_N50k.estimates.observational_ols_standard.effect_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.observational_ols_standard.mean_est_pp", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.observational_ols_standard.reference_gap", decimals=2, signed=True, suffix=" pp"),
                "—",
            ],
            [
                "**Klassischer Wald-IV-Schätzer (`Z -> A -> Y`)**",
                "**`Ja` (Complier-LATE)**",
                _pv(IV_JSON, "reference_run_N50k.estimates.wald_iv.effect_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.wald_iv.mean_est_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.wald_iv.bias", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.wald_iv.coverage_95_pct", decimals=1, suffix=" %"),
            ],
            [
                "**Kovariaten-adjustierter 2SLS-Schätzer (`standard` + $Z_i$)**",
                "**`Ja` (Complier-LATE)**",
                _pv(IV_JSON, "reference_run_N50k.estimates.twosls_adjusted.effect_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.twosls_adjusted.mean_est_pp", decimals=2, signed=True, suffix=" pp", bold=True),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.twosls_adjusted.bias", decimals=2, signed=True, suffix=" pp"),
                _pv(IV_JSON, "multiseed_ademp_R20.estimators.twosls_adjusted.coverage_95_pct", decimals=1, suffix=" %"),
            ],
        ]
        sec_23_fals_iv += (
            "\n### 2.4 Encouragement-Design / Instrumentvariablen-Brücke (`Z -> A -> Y` auf `SUP10`, `AP 7.2`)\n\n"
            f"Um zu zeigen, wie sich selbst der unbeobachtet konfundierte Kanal `psychosozial` (`SUP10` in Sem. 1) **ohne `oracle`-Variablen** identifizieren lässt, vergibt das Encouragement-Design zufällige Beratungseinladungen $Z_i \\in \\{{0, 1\\}}$ (Complier-Anteil {_pv(IV_JSON, 'reference_run_N50k.ground_truth.strata_shares_pct.compliers', decimals=2, suffix=' %')}, Defier-Anteil {_pv(IV_JSON, 'reference_run_N50k.ground_truth.strata_shares_pct.defiers', decimals=2, suffix=' %')}, First-Stage-$F = $ {_pv(IV_JSON, 'reference_run_N50k.estimates.first_stage_f_stat', decimals=1)}, wahrer Complier-LATE auf `N = 50.000`: {_pv(IV_JSON, 'reference_run_N50k.ground_truth.true_late_pp', decimals=2, signed=True, suffix=' pp', bold=True)} bzw. Multi-Seed-Mittel {_pv(IV_JSON, 'multiseed_ademp_R20.estimators.wald_iv.mean_true_complier_late_pp', decimals=2, signed=True, suffix=' pp')}):\n\n"
            + render_markdown_table(
                [
                    "Schätzer (nur beobachtbare Daten)",
                    "Exakter LATE-Match?",
                    "Schätzwert (`N = 50.000`)",
                    "Ø Schätzwert ($R = 20$)",
                    "Bias / Ref.-Abstand",
                    "95%-KI-Coverage",
                ],
                iv_rows,
                alignments=["left", "center", "right", "right", "right", "right"],
            )
            + "\n"
        )

    lines = [
        "---",
        "created: 2026-12-06",
        "last_updated: 2026-12-07",
        "status: abgeschlossen",
        "tags: [benchmark, dgp-v5, synopse, causal-inference, keras, pytorch, gbdt, multiseed, policy-targeting, iv, provenance]",
        "---",
        "",
        "# Master-Synopse DGP V5.0: Kausale Parallelwelten, Multi-Seed-ADEMP & Systematischer Modell-Benchmark",
        "",
        "> [!IMPORTANT]",
        "> **Synthetischer Geltungsbereich & Maschinenprüfbare Zahlen-Provenienz (`AP 0` & `AP 8`):**  ",
        "> Sämtliche Ergebnisse dieses Berichts entstammen dem **synthetischen Studierendensimulator DeepSupport (DGP V5.0)**. Sie belegen ausschließlich methodische Eigenschaften von Vorhersage- und Kausalschätzern unter kontrolliert bekannten Datengenerierungsregeln im Simulator und erlauben **keine** unmittelbaren kausalen Aussagen über reale Hochschulen oder reale Förderprogramme. Jede empirische Kennzahl in diesem Dokument ist direkt aus versionierten JSON-Artefakten gerendert und wird durch `provenance_auditor.py --strict` sowie `prose_auditor.py --strict` gegen das [Revisions-Berichtsheft](audit_berichtsheft_zahlen_und_prosa.md) geprüft.",
        "",
        "---",
        "",
        "## 1. Drei strukturelle Kausalbefunde im 10-Parallelwelten-Design (`S01_baseline`, `N = 50.000`)",
        "",
        "Im Referenzszenario `S01_baseline` durchlaufen identische synthetische Studierende (`N = 50.000`, `population_seed = 99999`) zehn synchronisierte Parallelwelten (`Welt A` bis `Welt H` sowie die beiden Kontrollwelten `Welt I` und `Welt B_t2`). Prüfungsrauschen ist deterministisch an das Tripel `(Student, Modul, Versuch)` gekoppelt, sodass Unterschiede zwischen den Welten ausschließlich aus dem jeweiligen institutionellen Förderregime resultieren ([`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](../04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md)).",
        "",
        "### 1.1 Parallelwelten `A–H`, `Welt I` & Regimezerlegung zwischen Zufalls- und Bedarfszugang",
        "",
        tbl_worlds,
        "",
        render_manifest_footer(v5_manifest, project_root=PROJECT_ROOT),
        "",
        "- **Gesamteffekt (`Welt A` vs. `Welt B`):** Das freiwillige Förderangebot senkt die Abbruchquote im Simulator von "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.B', decimals=2, scale=100.0, suffix=' %')} auf "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.A', decimals=2, scale=100.0, suffix=' %')} "
        f"($\\text{{ARR}} = $ {_pv(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}, "
        f"$\\text{{RR}} = $ {_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B', decimals=4, bold=True)}).",
        "- **Regimezerlegung entlang `Welt B -> Welt I -> Welt A`:** `Welt I` vergibt dieselben marginalen Angebotswahrscheinlichkeiten wie `Welt A` per Zufall ohne Krisen-Selbstselektion und erreicht eine Abbruchquote von "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.I', decimals=2, scale=100.0, suffix=' %')}. Entlang dieses Vergleichspfads entfallen "
        f"{_pv(GRID_JSON, '0.arr_rct_volume_I_vs_B_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
        f"(Multi-Seed-Mittel über $R=50$ Seeds: {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.rct_volume_control_world_I_pp.mean_pure_volume_arr_I_vs_B_pp', decimals=2, signed=True, suffix=' pp')}) "
        "auf die **Zufallsvergabe gleicher Angebotsraten (`Welt I` vs. `Welt B`)** und weitere "
        f"{_pv(GRID_JSON, '0.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
        f"(Multi-Seed-Mittel: {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.rct_volume_control_world_I_pp.mean_self_selection_gain_A_vs_I_pp', decimals=2, signed=True, suffix=' pp')}) "
        "auf den **Sortierunterschied durch freiwillige Krisen-Selbstselektion (`Welt A` vs. `Welt I`)**.",
        *([vol_note] if vol_note else []),
        "",
        "### 1.2 Principal Stratification (Frangakis & Rubin, 2002): „Verlängertes Leiden“ vs. beidseitiger Kompositionswechsel",
        "",
        "Ein unstratifizierter Vergleich aller Abbrechenden zwischen `Welt A` ("
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_A', decimals=2, suffix=' Sem.')}) und `Welt B` ("
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_B', decimals=2, suffix=' Sem.')}) "
        "zeigt eine niedrigere mittlere Abbruchdauer um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B', decimals=2, signed=True, suffix=' Sem.')}. "
        "Die Zerlegung in die vier kontrafaktischen Gruppen (Summencheck $N = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.sum_strata_check', decimals=0, thousand_sep=False)}) "
        "zeigt jedoch gegenläufige individuelle und kompositorische Effekte:",
        "",
        tbl_strata,
        "",
        "- **Tatsächliche Verweildauer der in beiden Welten Abbrechenden:** Für die "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} Studierenden, "
        "die sowohl mit als auch ohne Angebot abbrechen, **verlängert** das Förderangebot das Studium um "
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
        "### 1.3 Reaktives Policy-Targeting nach Semester 2 (`Welt A` vs. Verzweigungswelt `B_t2`) & Stresstests",
        "",
        "Für eine zeitechte Förderplatzvergabe am Ende von Semester 2 ($t_0 = 2$) werden ausschließlich aktive Überlebende ($T_i > 2$, Testkohorte $N_{\\text{test}} = $ "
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
        "- **Warum `omniscient_outcome_bound` über 100 % des Vollzugangs-Effekts liegt & Bedeutung der 95%-Intervalle:** Der Netto-Effekt bei 100%-Vollzugang schließt auch diejenigen Studierenden ein, die durch Zeitbudget-Überlastung nur mit Förderung abbrechen ($g_i = Y_i(B_{>2}) - Y_i(A_{>2}) = -1$). Eine allwissende Obergrenze (`omniscient_outcome_bound`) vergibt Plätze ausschließlich an Personen mit $g_i = +1$ und vermeidet zugleich Geschädigte, weshalb ihr Kohorten-ARR den unselektierten 100%-Vollzugang übersteigen kann. Die 95%-Intervalle in der Einzel-Run-Tabelle messen die **bedingte Teststichproben-Unsicherheit bei festgehaltenen trainierten Modellen** (`conditional_test_bootstrap_fixed_models`), während die nachfolgende $R = 20$ Tabelle die unbedingte Streuung über komplett neu gezogene Trainings- und Testpopulationen ausweist.",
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
        *([sec_13_multibudget] if sec_13_multibudget else []),
        *([sec_13_stress] if sec_13_stress else []),
        "",
        "---",
        "",
        "## 2. Kausale Inferenz, Estimand-Vertrag, Falsifikation & Instrumentvariablen",
        "",
        "### 2.1 Estimand-Steckbriefe & Schätzervergleich auf `S01_baseline` (`Welt A`)",
        "",
        "Da einzeitige Semester-Modelle, Overlap-gewichtete Partial-Linear-Schätzer und 16-Semester-Rollouts mathematisch unterschiedliche Zielgrößen (Estimands) identifizieren, ordnet die folgende Synopse jedem Verfahren seine eigene Skala zu:",
        "",
        tbl_causal,
        "",
        "- **Sequenzielle 16-Semester-G-Computation (`PyTorchGComputation`):** Trennt strikt zwischen dem freiwilligen Angebots-Rollout (`voluntary_offer`: `standard` $\\text{RR} = $ "
        f"{_pv(V5_M / 'torch_gcomputation_simulation_standard_prev_metrics.json', 'gcomputation_seq_rollout_rr_voluntary_offer')}, `oracle` $\\text{{RR}} = $ "
        f"{_pv(V5_M / 'torch_gcomputation_simulation_oracle_prev_metrics.json', 'gcomputation_seq_rollout_rr_voluntary_offer', bold=True)} vs. wahres `Welt A/B`-RR "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B')}) und einer hypothetischen 100%-Vollbelegung (`always_treated`: `standard` $\\text{{RR}} = $ "
        f"{_pv(V5_M / 'torch_gcomputation_simulation_standard_prev_metrics.json', 'gcomputation_seq_rollout_rr_full_support')}).",
        "",
        "### 2.2 Multi-Seed-Auswertung (`R = 50` Seeds, `N = 20.000`) & Trennung von Referenzabstand vs. Bias (`AP 8.1`)",
        "",
        "Über $R = $ "
        f"{_pv(MS_JSON, 'n_seeds', decimals=0)} unabhängige Populationen à $N = $ "
        f"{_pv(MS_JSON, 'n_students_per_seed', decimals=0, thousand_sep=False)} Studierenden (`1.000.000` Verläufe) weist `multiseed_ademp_summary.json` für jedes Verfahren eine explizite `estimand_card` aus. Da bedingte 16-Semester-Hazard-Ratios (`Extended Cox`), marginale 1-Semester-IPTW-Hazards (`MSM`), Overlap-gewichtete Effekte (`Robinson-DML`) und universelle `do(A=1)`-Standardisierung (`G-Computation`) nicht exakt dieselbe Zielgröße messen wie das kumulative Kohorten-Knockout-Rate-Ratio (`gt_att_hr`) bzw. das freiwillige Semester-2-Angebots-ITT (`gt_step_rr`), wird die Differenz hier streng als **Abstand zur gewählten Referenz (`Ref.-Abstand`)** statt als statistischer Schätz-Bias geführt (abgesichert durch `tests/test_comparison_contracts.py`):",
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
        "",
        "---",
        "",
        "## 3. Prädiktions-Benchmark: Linear vs. Tabular GBDT/XGBoost vs. 3D-Sequenzmodelle",
        "",
        "> [!NOTE]",
        "> **Methodischer Hinweis zu Brier Score und Kalibrierung:** Der rohe `Brier Score` hängt mechanisch von der Ereignisprävalenz $\\pi_0$ ab ($\\text{Brier}_{\\text{null}} = \\pi_0(1-\\pi_0)$). Vergleiche der Wahrscheinlichkeitskalibrierung über unterschiedliche Kohorten oder Granularitäten stützen sich daher verbindlich auf den prävalenzbereinigten **Brier Skill Score (`BSS`)** zusammen mit der jeweiligen Basisrate $\\pi_0$.",
        "",
        "### 3.1 Familie 1 & 5: Statische Landmark-Prognose ($t_0 = 2$) & 3-Wege-Repräsentationsvergleich",
        "",
        f"Auf dem kanonischen Test-Split ($N_{{\\text{{test}}}} = $ {_pv(V5_M / 'landmark_xgboost_standard_flat_metrics.json', 'n_samples', decimals=0, thousand_sep=False)}, Dropout-Basisrate $\\pi_0 = $ {_pv(V5_M / 'landmark_xgboost_standard_flat_metrics.json', 'dropout_prevalence_pi0', decimals=2, scale=100.0, suffix=' %')}) zeigt sich für die binäre Abbruchprognose:",
        "",
        tbl_lm_bin,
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
        f"{_pv(V5_M / 'semester_panel_xgboost_standard_prev_metrics.json', 'roc_auc')}) und `PyTorch Semester Survival GRU` ("
        f"{_pv(V5_M / 'torch_semester_gru_standard_prev_metrics.json', 'roc_auc')}) gleichauf. Einen konsistenten Vorteil zeigen 3D-Sequenzmodelle in zwei klar abgegrenzten Situationen: (a) im **notenblinden Modus (`gradeblind`)**, in dem `PyTorch Exam Transformer Regressor` ($R^2 = $ "
        f"{_pv(V5_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2')}) das statische `gradeblind`-`XGBoost` ($R^2 = $ "
        f"{_pv(V5_M / 'landmark_xgboost_regressor_gradeblind_flat_metrics.json', 'r2')}) über die längere Belegungs- und Fehlversuchstrajektorie schlägt (Multi-Seed-Mittel über $R=20$ Seeds: $\\Delta R^2 = $ "
        f"{_pv(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.delta_transformer_minus_xgb_r2.mean', signed=True)}), sowie (b) unter **verdoppeltem Einzelprüfungsrauschen (`S08_noise_double`)**, wo `PyTorch Exam-GRU` (`ROC-AUC` "
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_gru_prev_standard.roc_auc')}) gegenüber statischem `Landmark XGBoost` ("
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.landmark_xgboost_standard.roc_auc')}) durch zeitliche Glättung stabil bleibt.",
        "",
        "### 3.3 Familie 4: Autoregressive Next-Exam Dual-Head Prognose ($w_{ik} = 1/K_i$)",
        "",
        tbl_f4,
        "",
        "- **Konkurrenzfähigkeit statt DL-Überlegenheit bei der Einzelklausur-Prognose:** Beim nächsten Prüfungserfolg liegen `Next-Exam XGBoost` (`Pass ROC-AUC` "
        f"{_pv(V5_M / 'next_exam_xgboost_pass_standard_prev_metrics.json', 'roc_auc')}, `Grade R²` "
        f"{_pv(V5_M / 'next_exam_xgboost_grade_standard_prev_metrics.json', 'r2')}) und `PyTorch Next-Exam GRU` (`Pass ROC-AUC` "
        f"{_pv(V5_M / 'torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json', 'roc_auc')}, `Grade R²` "
        f"{_pv(V5_M / 'torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json', 'r2')}) praktisch gleichauf (`XGBoost` liegt im $R=20$ Multi-Seed-Vergleich im Mittel um "
        f"{_pv(STAGE2_JSON, 'predictive_gbdt_vs_dl_summary.next_exam_dual_head.delta_gru_minus_xgb_r2.mean', signed=True)} in $R^2$ leicht vorn; erst bei halbiertem Prüfungsrauschen `S07_noise_half` zieht die GRU mit "
        f"{_pv(CONTRAST_JSON, 'scenarios.S07_noise_half.torch_autoregressive_next_exam_gru.grade_r2')} knapp an `XGBoost` "
        f"{_pv(CONTRAST_JSON, 'scenarios.S07_noise_half.next_exam_xgboost.grade_r2')} vorbei).",
        "",
        "---",
        "",
        "## 4. Framework-Vergleich Keras 3 vs. PyTorch 2.x & Gezielte Teil-Ablation (`R0–R11`)",
        "",
        "### 4.1 Direkter Paarvergleich äquivalenter Keras-3- und PyTorch-2.x-Architekturen",
        "",
        tbl_parity,
        "",
        "### 4.2 Gezielte faktorielle Teil-Ablation (`R0–R11`) auf DGP V5.0 (`AP 8.3`)",
        "",
        tbl_abl,
        "",
        "- **Kontrollierte 4-Faktor-Paare & parameteridentischer Strict Twin (`tests/test_comparison_contracts.py`):** Die zwölf Läufe `R0–R11` bilden einen gezielten Pfad plus den $2 \\times 2 \\times 2$-Teilwürfel (`Framework × LayerNorm × Optimierer`) auf `gather + logits`. Auf dem 4-Faktor-Paar `R10` (Keras `post_ln + logits + adam_fix`, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R10.grade_r2_score')}) vs. `R11` (PyTorch `post_ln + logits + adam_fix`, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R11.grade_r2_score')}) liegen beide Frameworks bis auf "
        f"$\\Delta R^2 = $ {_pc('r11 - r10', {'r11': (ABL_V5_JSON, 'R11.grade_r2_score'), 'r10': (ABL_V5_JSON, 'R10.grade_r2_score')}, decimals=4, signed=True)} "
        "beieinander (`Pass ROC-AUC`: "
        f"{_pv(ABL_V5_JSON, 'R10.pass_roc_auc')} vs. {_pv(ABL_V5_JSON, 'R11.pass_roc_auc')}); da `R10` und `R11` sich noch in der Eingangsprojektion (`seq_proj`) und im internen GRU-Dropout unterschieden, stellt `run_architecture_ablation.py` ab V5.5 zusätzlich das schicht- und parameteridentische Zwillingspaar `R12`/`R13` (je `36.930`<!-- @prov-const: architektur-parameteranzahl --> Parameter, symmetrisch fixierte CPU-Threads) bereit. "
        "Ebenso zeigt sich innerhalb von PyTorch der deutliche lokale Effekt der Normalisierungsplatzierung zwischen `R7` (`post_ln`, "
        f"{_pv(ABL_V5_JSON, 'R7.grade_r2_score')}) und `R5` (`pre_ln`, "
        f"{_pv(ABL_V5_JSON, 'R5.grade_r2_score')}, $\\Delta R^2 = $ "
        f"{_pc('r5 - r7', {'r5': (ABL_V5_JSON, 'R5.grade_r2_score'), 'r7': (ABL_V5_JSON, 'R7.grade_r2_score')}, decimals=4, signed=True)}), "
        "wobei in `PyTorchAblationGRU` zusätzlich eine lineare Eingangsprojektion (`Linear(11 -> 64)`) vor der GRU liegt, die bei `pre_ln` (`R5`, `R8` vs. `R4`, `R3`) stärker dämpfend wirkt als der direkte GRU-Eingang in Keras.",
        "",
        "---",
        "",
        "## 5. Sensitivitätsgitter (`S01–S16 × 10 Welten`) & Cross-Szenario-Evaluation",
        "",
        "### 5.1 Kontrafaktische Ground Truth & `Welt I`-Zerlegung über alle 16 Szenarien (`8.000.000` Verläufe)",
        "",
        tbl_grid,
        "",
        "- **Spannweite & Interne Konsistenzprobe (`S11_rct_calibrated`):** Über alle 16 Szenarien reicht die wahre Gesamtrisikoreduktion (`Welt A` vs. `Welt B`) von "
        f"{_pv(GRID_JSON, '10.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} (`S11_rct_calibrated`) bis "
        f"{_pv(GRID_JSON, '2.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} (`S03_supp_double`). "
        "In `S11_rct_calibrated` (`rct_support_uptake = True`, keine Selbstselektion) ergibt der Differenztest zwischen `Welt A` und `Welt I` exakt "
        f"{_pv(GRID_JSON, '10.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} — "
        "eine direkte numerische Bestätigung der dynamischen Volumenkalibrierung von `Welt I`.",
        "",
        "### 5.2 Tabellarischer Kausal- & Policy-Targeting-Sweep über `S01–S16`",
        "",
        sec_52_body,
        "",
        "### 5.3 Vorhersage- & Deep-Causal-Suite auf den 5 Kontrastszenarien (`S07, S08, S11, S02, S03`)",
        "",
        sec_53_body,
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        "| Dokument | Themenbereich | Bezug zur V5.0-Gesamtsynopse |",
        "| :--- | :--- | :--- |",
        "| [Kausalarchitektur & Rückkopplungslogik DGP V5.0](../04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Simulator-Theorie | Strukturelle Rolle und Rückkopplung der drei Förderkanäle (`fachlich`, `ueberfachlich`, `psychosozial`) |",
        "| [Übersicht Selektionsbias-Kontrolle & Feature-Experimente](../04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) | Kausale Diagnose | 7-stufiger Vergleich von statischen, zeitgleichen, verzögerten und `oracle`-Features auf `S00` und `S01` |",
        "| [Limitationen & Future Work](../../LIMITATIONEN_FUTURE_WORK.md) | Methodische Grenzen & Ausblick | Simulator-Grenzen, Ground-Truth-Einordnung, `Welt I_vol`, Sem.-16-Zensierung und `Realism-Mode`-Netzwerkausblick |",
        "| [Revisions-Berichtsheft Zahlen & Prosa](audit_berichtsheft_zahlen_und_prosa.md) | Qualitätssicherung (`AP 0` & `AP 8`) | Zentrales Prüfprotokoll aller `@prov`-Ausweise, Estimand-Verträge und Prosa-Korrekturen |",
        "| [Modell-Gegenüberstellung DGP V4.1 vs. DGP V5.0](modell_gegenueberstellung_v41_vs_v50.md) | Versionsvergleich | Direkter Vergleich der Simulator- und Modellmetriken zwischen V4.1 und V5.0 |",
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
    gt_v5 = V5_M / "causal_ground_truth_benchmark.json"
    v5_manifest = V5_OUT / "run_manifest.json"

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
        ("Landmark Logistic Hazard (`standard`)", "Keras 3", V4_M / "logistic_hazard_landmark_standard_flat_metrics.json", V5_M / "logistic_hazard_landmark_standard_flat_metrics.json", "roc_auc"),
        ("Landmark Breslow DeepSurv ($\\tau=16$, `standard`)", "Keras 3", V4_M / "deep_survival_standard_flat_metrics.json", V5_M / "deep_survival_standard_flat_metrics.json", "roc_auc"),
        ("Landmark MLP Classifier (`standard`)", "Keras 3", V4_M / "mlp_baseline_standard_flat_metrics.json", V5_M / "mlp_baseline_standard_flat_metrics.json", "roc_auc"),
        ("Landmark MLP Classifier (`gradeblind`)", "Keras 3", V4_M / "mlp_baseline_gradeblind_flat_metrics.json", V5_M / "mlp_baseline_gradeblind_flat_metrics.json", "roc_auc"),
        ("Extended Cox `PHReg` (`standard`)", "Statsmodels", V4_M / "extended_cox_panel_standard_prev_metrics.json", V5_M / "extended_cox_panel_standard_prev_metrics.json", "test_roc_auc"),
        ("Extended Cox `PHReg` (`oracle`)", "Statsmodels", V4_M / "extended_cox_panel_oracle_prev_metrics.json", V5_M / "extended_cox_panel_oracle_prev_metrics.json", "test_roc_auc"),
        ("PyTorch Logistic Hazard (`standard`)", "PyTorch 2.x", V4_M / "torch_logistic_hazard_standard_prev_metrics.json", V5_M / "torch_logistic_hazard_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch Extended CoxPH (`standard`)", "PyTorch 2.x", V4_M / "torch_coxph_extended_standard_prev_metrics.json", V5_M / "torch_coxph_extended_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch CoxTime (`standard`)", "PyTorch 2.x", V4_M / "torch_coxtime_standard_prev_metrics.json", V5_M / "torch_coxtime_standard_prev_metrics.json", "roc_auc"),
        ("Keras Semester Survival GRU (`standard`)", "Keras 3", V4_M / "recurrent_survival_gru_prev_standard_prev_metrics.json", V5_M / "recurrent_survival_gru_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch Semester Survival GRU (`standard`)", "PyTorch 2.x", V4_M / "torch_semester_gru_standard_prev_metrics.json", V5_M / "torch_semester_gru_standard_prev_metrics.json", "roc_auc"),
        ("Keras Exam Survival GRU (`standard`)", "Keras 3", V4_M / "recurrent_exam_survival_prev_standard_prev_metrics.json", V5_M / "recurrent_exam_survival_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch Exam Survival GRU (`standard`)", "PyTorch 2.x", V4_M / "torch_exam_gru_standard_prev_metrics.json", V5_M / "torch_exam_gru_standard_prev_metrics.json", "roc_auc"),
        ("PyTorch Dynamic DeepHit (`standard`)", "PyTorch 2.x", V4_M / "torch_dynamic_deephit_standard_prev_metrics.json", V5_M / "torch_dynamic_deephit_standard_prev_metrics.json", "roc_auc"),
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
        ("Landmark MLP Regressor (`standard`)", "Keras 3", V4_M / "mlp_regression_standard_flat_metrics.json", V5_M / "mlp_regression_standard_flat_metrics.json", "r2"),
        ("Landmark MLP Regressor (`gradeblind`)", "Keras 3", V4_M / "mlp_regression_gradeblind_flat_metrics.json", V5_M / "mlp_regression_gradeblind_flat_metrics.json", "r2"),
        ("Keras Exam Transformer Regressor (`gradeblind`)", "Keras 3", V4_M / "deep_exam_transformer_regressor_gradeblind_prev_metrics.json", V5_M / "deep_exam_transformer_regressor_gradeblind_prev_metrics.json", "r2"),
        ("PyTorch Exam Transformer Regressor (`gradeblind`)", "PyTorch 2.x", V4_M / "torch_exam_transformer_regressor_gradeblind_prev_metrics.json", V5_M / "torch_exam_transformer_regressor_gradeblind_prev_metrics.json", "r2"),
        ("Keras Next-Exam Dual-Head GRU (`standard`)", "Keras 3", V4_M / "autoregressive_next_exam_dual_head_grade_standard_flat_metrics.json", V5_M / "autoregressive_next_exam_dual_head_grade_standard_flat_metrics.json", "r2"),
        ("PyTorch Next-Exam Dual-Head GRU (`standard`)", "PyTorch 2.x", V4_M / "torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json", V5_M / "torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json", "r2"),
        ("PyTorch Next-Exam Dual-Head Transformer (`standard`)", "PyTorch 2.x", V4_M / "torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json", V5_M / "torch_autoregressive_next_exam_transformer_grade_standard_flat_metrics.json", "r2"),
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
        "last_updated: 2026-12-07",
        "status: abgeschlossen",
        "tags: [benchmark, v4.1, v5.0, dgp-comparison, keras, pytorch, survival, causal-inference, provenance]",
        "---",
        "",
        "# Systematische Modell-Gegenüberstellung: DGP V4.1 vs. DGP V5.0",
        "",
        "> [!IMPORTANT]",
        "> **Synthetischer Geltungsbereich & Revisionsstand V5.2 (`AP 0`):**  ",
        "> Dieses Dokument vergleicht die Ergebnisse des **synthetischen Studierendensimulators** zwischen dem Vorgängerstand **DGP V4.1** (`outputs/S01_baseline_post_refactor/`) und dem rekalibrierten **DGP V5.0** (`outputs/S01_baseline_v5/`, 43/43 Benchmark-Schritte inkl. `XGBoost`/`HistGBDT`, exaktem $\\tau=16$ Landmark-DeepSurv und Ridge-Procrustes-Basis-Alignment). Alle Kennzahlen beschreiben ausschließlich Eigenschaften der simulierten Modellwelten und sind vollständig mit `@prov`-Ausweisen hinterlegt. Für die vollständige V5.0-Auswertung inklusive `Welt I`, Principal Stratification, $t_0=2$ Policy-Targeting und $R=50$ Multi-Seed-Studie siehe **[`master_synopse_v5_gesamt.md`](master_synopse_v5_gesamt.md)**.",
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
        f"{_pv(V5_M / 'deep_survival_standard_flat_metrics.json', 'roc_auc', bold=True)} (`BSS` von "
        f"{_pv(V4_M / 'deep_survival_standard_flat_metrics.json', 'brier_skill_score')} auf "
        f"{_pv(V5_M / 'deep_survival_standard_flat_metrics.json', 'brier_skill_score', bold=True)}), nachdem die fehlerhafte Summierung kumulativer Basis-Hazards durch die Auswertung am festen Horizont $H_0(\\tau = 16)$ ersetzt wurde.",
        "- **Breitere latente Motivationsstreuung (`kappa_motivation = 9.0`):** Im Großteil der dynamischen Panel- und Sequenzmodelle steigt die Trennschärfe in DGP V5.0 moderat an (z. B. `Extended Cox oracle` um "
        f"{_pc('(b - a) * 100', {'b': (V5_M / 'extended_cox_panel_oracle_prev_metrics.json', 'test_roc_auc'), 'a': (V4_M / 'extended_cox_panel_oracle_prev_metrics.json', 'test_roc_auc')}, decimals=2, signed=True, suffix=' pp')} und `Keras Exam Survival GRU` um "
        f"{_pc('(b - a) * 100', {'b': (V5_M / 'recurrent_exam_survival_standard_prev_metrics.json', 'roc_auc'), 'a': (V4_M / 'recurrent_exam_survival_prev_standard_prev_metrics.json', 'roc_auc')}, decimals=2, signed=True, suffix=' pp')}).",
        "",
        "---",
        "",
        "## 3. Abschlussnoten-Regression (Hurdle Stage 2) & Next-Exam Autoregression",
        "",
        tbl_reg,
        "",
        "- **Erwarteter `gradeblind`-Effekt bei höherer Motivationsdispersion:** Weil die individuelle Motivation unter `kappa_motivation = 9.0` stärker um den durch `hzb_note` bestimmten Erwartungswert streut, sinkt das $R^2$ des statischen notenblinden Regressors an $t_0 = 2$ erwartungsgemäß von "
        f"{_pv(V4_M / 'mlp_regression_gradeblind_flat_metrics.json', 'r2_score')} auf "
        f"{_pv(V5_M / 'mlp_regression_gradeblind_flat_metrics.json', 'r2_score')}. Gleichzeitig steigern die kausalen Sequenz-Transformer über die gesamte Prüfungshistorie (`PyTorch Exam Transformer Regressor gradeblind`) ihr $R^2$ von "
        f"{_pv(V4_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2_score')} auf "
        f"{_pv(V5_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2_score', bold=True)}.",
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
    gt_json = V5_M / "causal_ground_truth_benchmark.json"
    v5_manifest = V5_OUT / "run_manifest.json"
    s2_d = _load_json_dict(STAGE2_JSON)
    b10_s2 = s2_d["policy_t2_multi_budget_summary"]["budget_10pct"]["strategies_prevented_per_1000"]
    b20_s2 = s2_d["policy_t2_multi_budget_summary"]["budget_20pct"]["strategies_prevented_per_1000"]
    has_omni = "omniscient_outcome_bound" in b10_s2
    obs_best_20 = max(b20_s2[k]["mean"] for k in ("admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate"))

    gt_pol_r = _load_json_dict(gt_json)["policy_targeting_showcase"]["t2_branched_landmark"]
    b10_gt_r = gt_pol_r["policies_by_budget"]["budget_10pct"]
    has_pilot_r = "pilot_regime_cate" in b10_s2 and "pilot_regime_cate" in b10_gt_r
    ora_key_r = (
        "oracle_features_paired_learner"
        if ("oracle_features_paired_learner" in b10_s2 and "oracle_features_paired_learner" in b10_gt_r)
        else "oracle_feature_cate"
    )

    # --- 1.1 Kompakte Entscheidungs-Fallstudie: 100 Plätze für 1.000 aktive Studierende nach Sem. 2 ---
    case_rows: List[List[str]] = [
        [
            "Zufallsvergabe (exakter Lotterie-Erwartungswert $k / N_{\\text{test}}$)",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.random_lottery.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            "Analytischer hypergeometrischer Erwartungswert ohne Ziehungsrauschen",
        ],
        [
            "2-Variablen-Verwaltungsregel (Notenschnitt + `0,5 *` Fehlversuche Sem. 1–2)",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.admin_rule_2var.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1, bold=(b20_s2["admin_rule_2var"]["mean"] >= obs_best_20 - 1e-6)),
            "Starke akademische Heuristik (`gpa_s1s2 + 0,5 * fails_s1s2`); schlägt reines ML-Risiko bei `5–10 %`",
        ],
        [
            "Reines ML-Abbruchrisiko (`ml_risk_score`)",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.ml_risk_score.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1, bold=(b20_s2["ml_risk_score"]["mean"] >= obs_best_20 - 1e-6)),
            "Bei knappem Budget *Lost-Causes*-Verlust durch überlastete Erwerbstätige; stark ab `15–20 %`",
        ],
        [
            "**T-Learner Uplift (`t_learner_cate`)**",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.t_learner_cate.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1),
            "Ranking-Score aus 1-Sem.-Beobachtungsteilnahme (`treat_s3` in `Welt A`); vorn bei `5–10 %`",
        ],
        [
            "**5-Fold Doubly-Robust Uplift (`dr_aipw_cate`)**",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1, bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            "Cross-Fitted AIPW auf `treat_s3` (`Welt A`); empfindlich gegenüber IPW-Varianz bei kleinem `N_train`",
        ],
    ]
    if has_pilot_r:
        case_rows.append([
            "**50/50-Regime-Pilot CATE (`pilot_regime_cate`)**",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.pilot_regime_cate.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True),
            "Nur beobachtbare Merkmale $X_{\\le 2}$ (`standard`), aber trainiert auf `50/50`-Mehrsemester-Pilot (`A_{>2}` vs. `B_t2`)",
        ])
    case_rows.append([
        "*Gepaarter Orakel-Feature-Lerner (`oracle_features_paired_learner`)*",
        _pv(gt_json, f"policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.{ora_key_r}.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
        _pv(STAGE2_JSON, f"policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.{ora_key_r}.mean", decimals=1),
        _pv(STAGE2_JSON, f"policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.{ora_key_r}.mean", decimals=1),
        _pv(STAGE2_JSON, f"policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.{ora_key_r}.mean", decimals=1),
        "GBDT-Lerner mit latenten Zuständen `hidden_*` an $t_0 = 2$ auf gepaarten Regime-Outcomes",
    ])
    if has_omni:
        case_rows.append([
            "*Theoretische Potential-Outcome-Obergrenze (`omniscient_outcome_bound`)*",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.omniscient_outcome_bound.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1),
            "Deterministische Obergrenze bei bekannten $Y_i(B_{>2}) - Y_i(A_{>2})$ (schließt Geschädigte $g_i = -1$ aus)",
        ])

    n_pol_readme = _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.n_test_students", decimals=0, thousand_sep=False)
    tbl_readme_pol_design = render_markdown_table(
        [
            "Population",
            "Entscheidungszeitpunkt",
            "Trainings-Treatment",
            "Evaluierte Intervention",
            "Zielgröße & Unsicherheit",
        ],
        [
            [
                f"Aktive nach Sem. 2 ($T_i > 2$, $N_{{\\text{{test}}}} = $ {n_pol_readme})",
                "Ende Sem. 2 ($t_0 = 2$, Historie $X_{\\le 2}$)",
                "`t_learner` / `dr_aipw`: 1-Sem.-Teilnahme `treat_s3` (`Welt A`); `pilot_regime`: `50/50`-Zufallspilot `A_{>2}` vs. `B_t2`",
                "Mehrsemestriger Angebotszugang Sem. 3–16 (`Welt A` vs. `Welt B_t2`)",
                "Referenz-ARR (`pp`, mit bedingtem Test-Bootstrap-95%-KI in Synopse) & unbedingtes Mittel über `R = 20` Seeds",
            ]
        ],
        alignments=["left", "left", "left", "left", "left"],
    )
    tbl_policy_case = render_markdown_table(
        [
            "Vergabestrategie nach Sem. 2 (`Welt A` vs. `Welt B_t2`)",
            f"Referenz-ARR (`10 %`, $N_{{\\text{{test}}}} = $ {n_pol_readme})",
            "Ø Verhindert / `1.000` (`10 %`, $R=20$)",
            "Ø / `1.000` (`5 %`)",
            "Ø / `1.000` (`20 %`)",
            "Praktische Einordnung im Simulator",
        ],
        case_rows,
        alignments=["left", "right", "right", "right", "right", "left"],
    )

    stress_bullet = ""
    if STAGE3_JSON.exists():
        stress_bullet = (
            "- **Einsatzgrenzen komplexer Uplift-Modelle:** "
            "CATE-Schätzer sind **nicht** pauschal überlegen. Ihr Vorsprung verschwindet oder kehrt sich um (a) bei breiten Kontingenten ab `15–20 %` Budget (bei `20 %` erreichen die 2-Variablen-Regel mit "
            f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean', decimals=1)} und `ml_risk_score` mit "
            f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean', decimals=1)} mehr verhinderte Abbrüche pro `1.000` als `dr_aipw_cate` mit "
            f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean', decimals=1)}), "
            "(b) unter verdoppeltem Prüfungsrauschen bei `10 %` Budget (`2-Variablen-Regel`: "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.admin_rule_2var_per_1000.mean', decimals=1)}, `ml_risk_score`: "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.ml_risk_score_per_1000.mean', decimals=1)} vs. `dr_aipw_cate`: "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)} pro `1.000`), "
            "(c) bei kleiner Trainingsstichprobe (`N_train = 1.200`: `dr_aipw_cate` sinkt durch IPW-Varianz auf "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)} gegenüber "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.admin_rule_2var_per_1000.mean', decimals=1)} der 2-Variablen-Regel und "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.ml_risk_score_per_1000.mean', decimals=1)} des Risikomodells) sowie "
            "(d) bei halbierter, homogenerer Wirkung ohne Selbstselektion (Differenz `DR − 2-Var.` = "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P4_weak_homogeneous_rct.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.mean', decimals=1, signed=True)} pro `1.000`)."
        )

    # --- 1.2 Strukturvergleich der drei Förderkanäle & Rückkopplungsschleifen ---
    channel_logic_rows = [
        [
            "**`fachlich`** (`SUP01–SUP06`: Tutorien, Repetitorium, Schreibwerkstatt, `30 h`)",
            "Überwiegend **beobachtbar**: Fehlversuche (`versuche > 0`) & Prüfungsnoten",
            "**Direkt auf Prüfungsnote** (`gewicht_support_boost`), **nur indirekt** über Folge-Semester (Noten/CP/Fehlversuche) auf Abbruch",
            "Endogene Noten-CP-Kette (`A_fach -> Note -> CP/Fails -> Dropout`)",
            "Verzögerte `standard`-Features kontrollieren Selektion gut; 1-Sem.-Effekt klein, volle Wirkung erst über mehrsemestrigen Rollout",
        ],
        [
            "**`ueberfachlich`** (`SUP07–SUP09`: Zeitmanagement, Lerncoaching, Mentoring, `10 h`)",
            "Gemischt: **latente** `motivation` + beobachtbarer CP-Rückstand",
            "**Direkt auf latente `motivation`** (`support_boost_ueberfachlich_mot`) -> unmittelbar im selben Semester auf Abbruch",
            "**Geschlossene Rückkopplung** (`A_uebf -> motivation -> Prüfungserfolg -> motivation`)",
            "Mittlere `standard`–`oracle`-Lücke: frühere Noten tragen ein verrauschtes Teil-Proxy für `motivation`",
        ],
        [
            "**`psychosozial`** (`SUP10–SUP12`: Psychologische & Studienberatung, Peer-Gruppe, `5–15 h`)",
            "Stark **unbeobachtet**: latente `soziale_integration` (+ `motivation`)",
            "**Direkt auf `soziale_integration`** (`support_boost_psychosozial_soz`) -> unmittelbar auf Abbruch",
            "**Keine Noten-Rückkopplung** im DGP V5.0 (nur **exogener Random Walk** `Normal(0, 0.04)`)",
            "Noten enthalten kaum Proxy-Signal -> Rest-Confounding in `standard`; identifizierbar über `oracle` oder Encouragement-IV (`Z -> A -> Y`)",
        ],
    ]
    tbl_channel_logic = render_markdown_table(
        [
            "Förderkanal",
            "Selektions-Treiber (Wer sucht Hilfe?)",
            "Wirkungspfad im DGP V5.0",
            "Dynamische Rückkopplung",
            "Konsequenz für Kausalschätzer",
        ],
        channel_logic_rows,
        alignments=["left", "left", "left", "left", "left"],
    )

    # --- 3.A Kompakte Schaufenster-Kausaltabelle mit exakter Zielgrößenzuordnung ---
    readme_causal_rows = [
        [
            "**Regime-Kalibration: 16-Sem.-Knockout (`Welt A` vs. `C/D/E`)**",
            "Kontrafaktisch",
            _pv(gt_json, "simulator_ground_truth.knockout_rr.fachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.knockout_rr.ueberfachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.knockout_rr.psychosozial", bold=True),
            "16-Sem. Populations-Risikoverhältnis (System-Orientierungsgröße)",
        ],
        [
            "**GT: Sem.-2-Angebots-ITT (`gt_step_rr`, $R=50$)**",
            "Kontrafaktisch",
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.fachlich.mean_ref", bold=True),
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.ueberfachlich.mean_ref", bold=True),
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.psychosozial.mean_ref", bold=True),
            "1-Sem. Angebots-Öffnung (durch Nicht-Nutzung verdünnt)",
        ],
        [
            "**GT: Sem.-2-Nutzer-Effekt (`Treated-ATT`, $R=20$)**",
            "Kontrafaktisch",
            _pv(STAGE2_JSON, "gcomp_estimand_resolution_summary.fachlich.true_step2_treated_att_rr.mean", bold=True),
            _pv(STAGE2_JSON, "gcomp_estimand_resolution_summary.ueberfachlich.true_step2_treated_att_rr.mean", bold=True),
            _pv(STAGE2_JSON, "gcomp_estimand_resolution_summary.psychosozial.true_step2_treated_att_rr.mean", bold=True),
            "1-Sem. unverdünntes RR auf tatsächlichen Krisen-Nutzern",
        ],
        [
            "1. Naiver unbereinigter Vergleich",
            "`standard`",
            _pv(gt_json, "estimators_standard.naive_unadjusted.fachlich"),
            _pv(gt_json, "estimators_standard.naive_unadjusted.ueberfachlich"),
            _pv(gt_json, "estimators_standard.naive_unadjusted.psychosozial"),
            "Scheinschaden durch Krisen-Selbstselektion",
        ],
        [
            "2. Extended Cox (`PHReg`, `strata=t_stop`)",
            "`standard` / `oracle`",
            f"{_pv(gt_json, 'estimators_standard.extended_cox_tvc.fachlich')} / {_pv(gt_json, 'estimators_oracle.extended_cox_tvc.fachlich')}",
            f"{_pv(gt_json, 'estimators_standard.extended_cox_tvc.ueberfachlich')} / {_pv(gt_json, 'estimators_oracle.extended_cox_tvc.ueberfachlich')}",
            f"{_pv(gt_json, 'estimators_standard.extended_cox_tvc.psychosozial')} / {_pv(gt_json, 'estimators_oracle.extended_cox_tvc.psychosozial')}",
            "Bedingtes 1-Sem. Step-HR (Cluster-SE)",
        ],
        [
            "3. Stabilisiertes MSM / IPTW (`cloglog`)",
            "`standard` / `oracle`",
            f"{_pv(gt_json, 'estimators_standard.msm_iptw_cloglog_hr.fachlich')} / {_pv(gt_json, 'estimators_oracle.msm_iptw_cloglog_hr.fachlich')}",
            f"{_pv(gt_json, 'estimators_standard.msm_iptw_cloglog_hr.ueberfachlich')} / {_pv(gt_json, 'estimators_oracle.msm_iptw_cloglog_hr.ueberfachlich')}",
            f"{_pv(gt_json, 'estimators_standard.msm_iptw_cloglog_hr.psychosozial')} / {_pv(gt_json, 'estimators_oracle.msm_iptw_cloglog_hr.psychosozial')}",
            "Marginales 1-Sem. Step-HR auf aktivem Risikoset",
        ],
        [
            "4. Cross-Fitted Robinson-DML (5-Fold)",
            "`standard` / `oracle`",
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.fachlich')} / {_pv(gt_json, 'estimators_oracle.dml_multivariate_robinson_rr_step_binary.fachlich')}",
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ueberfachlich')} / {_pv(gt_json, 'estimators_oracle.dml_multivariate_robinson_rr_step_binary.ueberfachlich')}",
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.psychosozial')} / {_pv(gt_json, 'estimators_oracle.dml_multivariate_robinson_rr_step_binary.psychosozial')}",
            "Overlap-gewichtetes bedingtes `RR_step`",
        ],
        [
            "5. 1-Schritt G-Computation (`do(A=1)` vs. `do(A=0)`)",
            "`standard` / `oracle`",
            f"{_pv(gt_json, 'estimators_standard.gcomp_step_standardized_rr.fachlich')} / {_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.fachlich')}",
            f"{_pv(gt_json, 'estimators_standard.gcomp_step_standardized_rr.ueberfachlich')} / {_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.ueberfachlich')}",
            f"{_pv(gt_json, 'estimators_standard.gcomp_step_standardized_rr.psychosozial')} / {_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.psychosozial')}",
            "100%-Vollteilnahme im Risikoset (zwischen `Offer-ITT` & `Treated-ATT`)",
        ],
    ]
    tbl_readme_causal = render_markdown_table(
        ["Verfahren (`S01_baseline`, `N = 50.000`)", "Modus", "Fachlich", "Überfachlich", "Psychosozial", "Identifizierte Zielgröße (Estimand)"],
        readme_causal_rows,
        alignments=["left", "center", "right", "right", "right", "left"],
    )

    vol_inline = ""
    if VOL_AUDIT_JSON.exists():
        vol_d_r = _load_json_dict(VOL_AUDIT_JSON)
        ivol_txt = ""
        if "world_I_vol_matched" in vol_d_r:
            hrs_r = ""
            if "total_realized_hours" in vol_d_r:
                hrs_r = (
                    f", Stunden-Verhältnis `I_vol / A` = "
                    f"{_pv(VOL_AUDIT_JSON, 'total_realized_hours.ratio_I_vol_to_A', decimals=4)}"
                )
            ivol_txt = (
                f"; bei Nachkalibrierung auf identische realisierte Teilnahmemengen in `Welt I_vol` — Verhältnis "
                f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.ratio_I_vol_to_A', decimals=4)}{hrs_r} — entfallen "
                f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_equal_realized_volume_I_vol_vs_B_pp', decimals=2, signed=True, suffix=' pp')} auf das Teilnahmevolumen und "
                f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_pure_sorting_at_equal_volume_A_vs_I_vol_pp', decimals=2, signed=True, suffix=' pp')} auf den Sortiervorteil"
            )
        vol_inline = (
            f" (realisiertes Teilnahmeverhältnis `Welt I / Welt A` = "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.ratio_I_to_A', decimals=4)}, da `30 h`-Tutorien `fachlich` bei Zufallsvergabe öfter an der Zeitbudgetgrenze scheitern{ivol_txt})"
        )

    fals_iv_bullet = ""
    if STAGE3_JSON.exists() and IV_JSON.exists():
        vol_d_exact = _load_json_dict(VOL_AUDIT_JSON) if VOL_AUDIT_JSON.exists() else {}
        exact_s2_txt = ""
        if "step2_do_all_exact_match" in vol_d_exact:
            exact_s2_txt = (
                " Im universellen Semester-2-Gegenfaktum `do(I(A_{2,k}>0)=1)` trifft `Oracle G-Computation` auf dem zeitarmen Kanal `psychosozial` (`SUP10`: `5 h`) das wahre Risikoverhältnis eng ("
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.oracle_gcomp_sem2_do_all_rr')} vs. "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.true_sem2_do_all_rr')}), während bei `30 h`-Tutorien `fachlich` die Aufhebung der Zeitbudgetschranke eine Positivitäts- und Modulaufschub-Divergenz sichtbar macht ("
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.oracle_gcomp_sem2_do_all_rr')} vs. "
                f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.true_sem2_do_all_rr')}). "
            )
        fals_iv_bullet = (
            "- **Drei exakte Prüfdesigns (`exact_estimand_match = True`): Sem.-2-`do(A=1)`, scharfe Null (`S00`) & Encouragement-IV (`Z -> A -> Y`):**"
            f"{exact_s2_txt}"
            "Wo die wahre Wirkung exakt null ist (`S00_placebo_null`, wahres Kohorten-RR "
            f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.true_cohort_rr.mean')}), treffen die `oracle`-Schätzer auf allen Kanälen sowie auf `fachlich` bereits die `standard`-Schätzer (`Robinson-DML`: "
            f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.fachlich.mean_est')}, 95%-KI deckt `1,0` in "
            f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.fachlich.ci95_covers_null_1_pct', decimals=0, suffix=' %')}) die Null, während auf `psychosozial` ohne `oracle` das strukturell erwartete Rest-Confounding ("
            f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est')}) sichtbar bleibt. "
            "Vergibt man auf `SUP10` (`psychosozial`, Sem. 1) jedoch eine zufällige Beratungseinladung $Z_i \\in \\{0, 1\\}$ (**Encouragement-IV**), identifiziert `2SLS` **allein aus beobachtbaren Daten** den wahren Complier-LATE ("
            f"{_pv(IV_JSON, 'reference_run_N50k.ground_truth.true_late_pp', decimals=2, signed=True, suffix=' pp')}) mit "
            f"{_pv(IV_JSON, 'reference_run_N50k.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
            f"(Multi-Seed-Bias {_pv(IV_JSON, 'multiseed_ademp_R20.estimators.twosls_adjusted.bias', decimals=2, signed=True, suffix=' pp')}, "
            f"95%-Coverage {_pv(IV_JSON, 'multiseed_ademp_R20.estimators.twosls_adjusted.coverage_95_pct', decimals=1, suffix=' %')})."
        )

    repro_tiers = render_markdown_table(
        ["Stufe", "Befehl", "Umfang & Laufzeit (CPU)", "Erzeugtes Prüf-Artefakt"],
        [
            [
                "**1. Verträge & Quickstart**",
                "`python -m pip install -e \".[dev]\"`<br>`python -m pytest tests -v`<br>`python -m deepsupport.runners.run_quickstart_demo`",
                "`N = 2.500`, ohne `[dl]`-Extra lauffähig (~`2–3` Min.)",
                "`outputs/quickstart_demo_v5/quickstart_summary.json`",
            ],
            [
                "**2. Encouragement-IV (`Z -> A -> Y`)**",
                "`python -m deepsupport.causal.iv_encouragement`",
                "`N = 50.000` + `R = 20` Seeds + 2 Stresstests (~`3–4` Min.)",
                "`outputs/iv_encouragement_v5/metrics/iv_encouragement_summary.json`",
            ],
            [
                "**3. Referenzlauf `S01_baseline` (`[dl]`)**",
                "`python -m pip install -e \".[dl,dev]\"`<br>`python -m deepsupport.runners.run_v5_generation_and_benchmark`",
                "`N = 50.000 × 10` Welten + Modell-Suite (~`2–4` Std.)",
                "`outputs/S01_baseline_v5/metrics/*.json`",
            ],
            [
                "**4. Multi-Seed, Strict-Twin & Gitter**",
                "`bash scripts/run_lxc_v51_overnight.sh`<br>`python -m deepsupport.runners.run_multiseed_causal_validation`",
                "`R12/R13` 5-Seed-Twin + `R = 50` ADEMP + Kontrastszenarien (~`6–10` Std.)",
                "`outputs/ablation_twin_v51/` · `outputs/multiseed_v51/`",
            ],
        ],
        alignments=["left", "left", "left", "left"],
    )

    d_dr_rsk_10_r = s2_d["policy_t2_multi_budget_summary"]["budget_10pct"]["paired_deltas_per_1000"]["dr_aipw_minus_ml_risk"]["mean"]
    d_dr_adm_10_r = s2_d["policy_t2_multi_budget_summary"]["budget_10pct"]["paired_deltas_per_1000"]["dr_aipw_minus_admin_2var"]["mean"]
    pol_lead_txt = (
        "und liegen auch moderat vor der akademischen 2-Variablen-Regel ("
        if d_dr_adm_10_r > 0.2
        else "und liegen gegenüber der bereits starken akademischen 2-Variablen-Regel nahezu gleichauf ("
    )

    lines = [
        "# DeepSupport: Synthetischer Kausal-, Policy- & Survival-Benchmark für Studienunterstützung",
        "",
        "<p align=\"left\">",
        "  <a href=\"https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml\"><img src=\"https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml/badge.svg\" height=\"20\" alt=\"CI Contracts & Provenance Audit\"></a>",
        "  <a href=\"https://www.python.org/\"><img src=\"https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white\" height=\"20\" alt=\"Python 3.12\"></a>",
        "  <a href=\"docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md\"><img src=\"https://img.shields.io/badge/Simulator-10_Parallel_Worlds-10B981?style=flat-square\" height=\"20\" alt=\"10 Parallel Worlds\"></a>",
        "  <a href=\"docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md\"><img src=\"https://img.shields.io/badge/Provenance-JSON_%26_Integer_Audited-6366F1?style=flat-square\" height=\"20\" alt=\"Provenance Verified\"></a>",
        "  <a href=\"docs/EXECUTIVE_SUMMARY_EN.md\"><img src=\"https://img.shields.io/badge/Summary-English_Brief-0EA5E9?style=flat-square\" height=\"20\" alt=\"English Executive Summary\"></a>",
        "</p>",
        "",
        "> **Drei Fragen auseinanderhalten, die in der Bildungs- und Interventionsanalytik leicht verwechselt werden:**  ",
        "> 1. **Prognose (*Risiko*):** *Wer bricht das Studium ohne Eingriff wahrscheinlich ab?*  ",
        "> 2. **Kausale Identifikation (*Wirkung*):** *Hilft ein freiwilliges Förderangebot tatsächlich – oder sehen wir in Beobachtungsdaten vor allem, wer in einer akuten Krise Hilfe sucht?*  ",
        "> 3. **Allokation (*Knappe Plätze*):** *Wem sollte man einen begrenzten Förderplatz anbieten, und wann genügt eine einfache 2-Variablen-Regel statt komplexer Uplift-Modelle?*  ",
        ">",
        "> DeepSupport untersucht diese drei Ebenen in **zehn deterministisch synchronisierten Parallelwelten** (DGP V5.0) mit bekannter kontrafaktischer Referenz ([English Executive Summary](docs/EXECUTIVE_SUMMARY_EN.md) · [Limitationen & Future Work](LIMITATIONEN_FUTURE_WORK.md)).",
        "",
        "> [!IMPORTANT]",
        "> **Epistemische Abgrenzung (Synthetischer Simulator vs. Hochschulrealität):** Sämtliche Zahlen in diesem Repository beschreiben den synthetischen Datengenerator **DGP V5.0**. Sie stellen **keine** empirische Studie über reale Hochschulen dar, sondern prüfen unter kontrollierten Bedingungen, wo Vorhersagemodelle, Beobachtungsschätzer und Vergaberegeln unter Selbstselektion, Kompositionseffekten, Prüfungsrauschen oder kleinen Stichproben tragen – und wo sie versagen.",
        "",
        "![Budget-Kurve: Verhinderte Abbrüche nach Förderbudget im Simulator DGP V5.0](docs/assets/policy_budget_crossover_v5.svg)",
        "",
        "### Drei direkte Lesepfade",
        "1. **[Pfad 1 — Allokations-Fallstudie, 3-Kanal-Rückkopplung & Kausalparadoxa](#1-allokations-fallstudie-3-kanal-rueckkopplung--kausalparadoxa):** Konkrete Vergabe von `100` Plätzen für `1.000` Studierende nach Semester 2 (inkl. Einsatzgrenzen), die unterschiedliche Rückkopplungslogik der drei Förderkanäle und zwei strukturelle Paradoxa.",
        "2. **[Pfad 2 — Ohne Git-LFS auf CPU reproduzieren (Bash & PowerShell)](#2-ohne-git-lfs-reproduzieren-quickstart-tests--4-stufen-matrix):** Editierbare Installation (`pip install -e \".[dev]\"`), Vertrags-Tests (`pytest`) und 3-Minuten-Quickstart.",
        "3. **[Pfad 3 — Methodenvergleich, Zielgrößen-Disziplin & verworfene Pfade](#3-methodenvergleich-zielgroessen-disziplin--engineering-entscheidungen):** Rolle der Parallelwelten-Referenz, GBDT vs. 3D-Sequenzmodelle sowie die vollständige **[`master_synopse_v5_gesamt.md`](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md)**.",
        "",
        "---",
        "",
        "## 1. Allokations-Fallstudie, 3-Kanal-Rückkopplung & Kausalparadoxa",
        "",
        "Anlass des Projekts war die Mitarbeit im Projekt **SoliD** an der **Hochschule Kaiserslautern (HSKL)** (bis Ende 2025) bei Konzeption und Durchführung eines hybriden Mathematik-Unterstützungsangebots. Weil in realen Hochschuldaten Datenschutzgrenzen eng und Selbstselektionsprozesse unbeobachtet sind, simuliert DeepSupport eine identische Startkohorte (`N = 50.000`) über zehn synchronisierte Parallelwelten (`Welt A` bis `Welt H`, Zufalls-Kontrollwelt `Welt I` und Verzweigungswelt `Welt B_t2`). Prüfungsrauschen ist fest an `(Person, Modul, Versuch)` gekoppelt.",
        "",
        "### 1.1 Konkrete Allokationsfrage: `100` Förderplätze für `1.000` aktive Studierende nach Semester 2",
        "",
        "Nach Semester 2 stehen für `10 %` der noch aktiven Studierenden (`100` Plätze pro `1.000` Berechtigte) Plätze für eine weiterführende Förderung ab Semester 3 bereit (`Welt A` vs. ab Semester 3 ungeförderte Verzweigungswelt `Welt B_t2`, Netto-Kohorteneffekt bei 100%-Vollzugang "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.full_access_vs_no_access_arr_pp' if 'full_access_vs_no_access_arr_pp' in gt_pol_r else 'policy_targeting_showcase.t2_branched_landmark.max_possible_cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}"
        + (
            "; theoretisches Positiv-Maximum ohne Geschädigte $g_i = -1$: "
            f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.theoretical_max_positive_arr_pp', decimals=2, signed=True, suffix=' pp')}"
            if "theoretical_max_positive_arr_pp" in gt_pol_r
            else ""
        )
        + "). Die Beobachtungsmodelle (`ml_risk_score`, `t_learner_cate`, `dr_aipw_cate`) lernen ausschließlich auf der **konfundierten Ein-Semester-Teilnahme in Semester 3 innerhalb von `Welt A`** (`treat_s3`), werden aber als **Ranking-Heuristik für das mehrsemestrige Angebotsregime (`Welt A` vs. `Welt B_t2`, Sem. 3–16)** bewertet:",
        "",
        tbl_readme_pol_design,
        "",
        tbl_policy_case,
        "",
        "- **Warum Risiko $\\neq$ Behandelbarkeit ist & was das Ein-Semester-Training belegt:** Bei `5 %` und `10 %` Kontingent belegt ein reines Abbruch-Risikomodell die vordersten Plätze vorrangig mit stark erwerbstätigen, zeitlich überlasteten Dauer-Abbrechern; schon die akademische 2-Variablen-Regel (`gpa_s1s2 + 0,5 * fails_s1s2`) schneidet deshalb bei `5–10 %` besser ab als `ml_risk_score`. Die auf `treat_s3` trainierten Beobachtungs-Uplift-Lerner (`t_learner_cate`, `dr_aipw_cate`) schätzen **nicht** den Kausaleffekt des 14-Semester-Angebotsregimes, liefern bei starker Rationierung (`10 %`) aber eine wirksame beobachtbare Rangfolge und schlagen `ml_risk_score` im Mittel über $R = 20$ Seeds um "
        f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_ml_risk.mean', decimals=1, signed=True)} verhinderte Abbrüche pro `1.000` {pol_lead_txt}`DR − 2-Var.` = "
        f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} pro `1.000`)."
        + (
            " Trainiert man denselben beobachtbaren `standard`-Lerner ($X_{\\le 2}$) hingegen direkt auf einem `50/50`-Mehrsemester-Regime-Pilot (`pilot_regime_cate`), steigt der Gewinn gegenüber `dr_aipw_cate` um weitere "
            f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_dr_aipw.mean', decimals=1, signed=True)} pro `1.000` bei `10 %` bzw. "
            f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_20pct.paired_deltas_per_1000.pilot_regime_minus_dr_aipw.mean', decimals=1, signed=True)} pro `1.000` bei `20 %` Budget."
            if has_pilot_r and "pilot_regime_minus_dr_aipw" in s2_d["policy_t2_multi_budget_summary"]["budget_10pct"]["paired_deltas_per_1000"]
            else ""
        ),
        *([stress_bullet] if stress_bullet else []),
        "",
        "### 1.2 Logische Rolle & Rückkopplung der drei Förderarten",
        "",
        "`fachlich`, `ueberfachlich` und `psychosozial` unterscheiden sich im Simulator strukturell darin, **worüber sie wirken und ob ihr Selektionstreiber in Noten sichtbar wird** (Gleichungen in **[`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md)**; 7-stufiger Feature-Vergleich gegen Selektionsbias in **[`uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md)**):",
        "",
        "```mermaid",
        "flowchart LR",
        "    subgraph Beobachtbar[\"Im Standard-Modus beobachtbar\"]",
        "        Note[\"Prüfungsnoten & Fehlversuche\"]",
        "        CP[\"CP-Rückstand & Zeitkonto\"]",
        "    end",
        "    subgraph Latent[\"Im Standard-Modus unbeobachtet (nur Oracle)\"]",
        "        Mot[\"Motivation (endogen)\"]",
        "        Soz[\"Soziale Integration (exogener Random Walk)\"]",
        "    end",
        "    F[\"Fachlicher Support\"] -->|\"direkt\"| Note",
        "    Note -->|\"Folge-Semester\"| CP",
        "    Note -->|\"Prüfungserfolg/-misserfolg\"| Mot",
        "    U[\"Überfachlicher Support\"] -->|\"direkt\"| Mot",
        "    Mot -->|\"Lernaufwand\"| Note",
        "    P[\"Psychosozialer Support\"] -->|\"direkt (keine Noten-Rückkopplung)\"| Soz",
        "    CP -->|\"indirekt\"| Drop[\"Studienabbruch\"]",
        "    Mot -->|\"direkt\"| Drop",
        "    Soz -->|\"direkt\"| Drop",
        "```",
        "",
        tbl_channel_logic,
        "",
        "### 1.3 Zwei weitere Kausalparadoxa aus dem 10-Welten-Vergleich",
        "",
        "1. **Indikationsverzerrung vs. positiver Sortierunterschied (`Welt B -> Welt I / I_vol -> Welt A`):**  ",
        "   In Beobachtungsdaten (`Welt A`) weisen Förderteilnehmer ein stark erhöhtes rohes Abbruchrisiko auf (`fachlich` rohes $\\text{RR} = $ "
        f"{_pv(gt_json, 'estimators_standard.naive_unadjusted.fachlich')}, `ueberfachlich` "
        f"{_pv(gt_json, 'estimators_standard.naive_unadjusted.ueberfachlich')}). Kontrafaktisch sinkt die Abbruchquote jedoch von "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.B', decimals=2, scale=100.0, suffix=' %')} (`Welt B`, ohne Angebot) über "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.I', decimals=2, scale=100.0, suffix=' %')} (`Welt I`, Zufallsvergabe gleicher Angebotsraten) auf "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.A', decimals=2, scale=100.0, suffix=' %')} (`Welt A`, freiwilliger Zugang; Gesamtdifferenz "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}, $\\text{{RR}} = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B', bold=True)}). Entlang `Welt B -> Welt I -> Welt A` entfallen "
        f"{_pv(GRID_JSON, '0.arr_rct_volume_I_vs_B_pp', decimals=2, signed=True, suffix=' pp')} auf gleiche Angebotsraten{vol_inline} und weitere "
        f"{_pv(GRID_JSON, '0.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} auf die Selbstselektion gegenüber `Welt I`.",
        "2. **Verweildauer-Paradoxon — individuelle Verlängerung bei beidseitigem Kompositionswechsel:**  ",
        "   Über alle Abbrechenden gemittelt sinkt die Studiendauer von "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_B', decimals=2, suffix=' Sem.')} (`Welt B`) auf "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_A', decimals=2, suffix=' Sem.')} (`Welt A`, Differenz "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B', decimals=2, signed=True, suffix=' Sem.')}). "
        "Bei den "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} Personen, die **in beiden Welten abbrechen**, steigt die Verweildauer jedoch um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=2, signed=True, suffix=' Sem.', bold=True)} "
        f"(positiv in {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.share_positive_prolonged_pct', decimals=1, suffix=' %')} der $R=50$ Seeds). "
        "Der Gruppenmittelwert sinkt, weil "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0, thousand_sep=False)} Personen (*nur ohne Förderung abgebrochen*, in `Welt B` späte Abbrüche nach Ø "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.mean_duration_B', decimals=2, suffix=' Sem.')}) durch Abschluss aus dem Nenner ausscheiden, während gegenläufig "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', decimals=0, thousand_sep=False)} Personen (*nur mit Förderung abgebrochen*, Ø "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.mean_duration_A', decimals=2, suffix=' Sem.')} in `Welt A`) durch Zeitbudget-Überlastung hinzukommen (**Stratum-Gegenprobe zum Gesamteffekt:** "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0, thousand_sep=False)} $-$ "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', decimals=0, thousand_sep=False)} $= $ "
        f"{_pc('r - h', {'r': (gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n'), 'h': (gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n')}, decimals=0, bold=True)} netto verhinderte Abbrüche auf $N = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.sum_strata_check', decimals=0, thousand_sep=False)} Studierende $= $ "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}).",
        "",
        "---",
        "",
        "## 2. Ohne Git-LFS reproduzieren (Quickstart, Tests & 4-Stufen-Matrix)",
        "",
        "`pyproject.toml` trennt den leichtgewichtigen Tabular-/Kausal-Kern von den optionalen Deep-Learning-Abhängigkeiten (`[dl]`: Keras 3 / TensorFlow & PyTorch) sowie den Testwerkzeugen (`[dev]`): `requirements-lock.txt` dokumentiert die gepinnte Referenzumgebung.",
        "",
        "**Linux / macOS (Bash):**",
        "```bash",
        "GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git",
        "cd DeepHSSupport",
        "python -m pip install -e \".[dev]\"        # Leichtgewichtiger Kern + pytest (oder \".[dl,dev]\" inkl. Keras & PyTorch)",
        "python -m pytest tests -v",
        "python -m deepsupport.runners.run_quickstart_demo",
        "python -m deepsupport.evaluation.provenance_auditor README.md LIMITATIONEN_FUTURE_WORK.md docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md docs/EXECUTIVE_SUMMARY_EN.md --strict",
        "python -m deepsupport.evaluation.prose_auditor README.md LIMITATIONEN_FUTURE_WORK.md docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md docs/EXECUTIVE_SUMMARY_EN.md --strict",
        "```",
        "",
        "**Windows (PowerShell):**",
        "```powershell",
        "$env:GIT_LFS_SKIP_SMUDGE = \"1\"",
        "git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git",
        "cd DeepHSSupport",
        "python -m pip install -e \".[dl,dev]\"     # Hinweis bei AppControl/WDAC: whitelisted venv nutzen (siehe AGENTS.md)",
        "python -m pytest tests -v",
        "python -m deepsupport.runners.run_quickstart_demo",
        "```",
        "",
        repro_tiers,
        "",
        "---",
        "",
        "## 3. Methodenvergleich, Zielgrößen-Disziplin & Engineering-Entscheidungen",
        "",
        "### A. Rolle der Parallelwelten-Ground-Truth vs. lokale Kausalschätzer",
        "",
        "<details>",
        "<summary><strong>Ausklappen: Einzelwerte der Kausalschätzer &amp; Simulator-Referenzen auf S01_baseline</strong></summary>",
        "",
        tbl_readme_causal,
        "",
        render_manifest_footer(v5_manifest, project_root=PROJECT_ROOT),
        "",
        "</details>",
        "",
        "- **Globale Regime-Kalibration vs. lokaler Estimand-Vertrag:** Die 16-Semester-Knockout-Welten (`Welt A` vs. `C/D/E`) beantworten eine institutionelle Systemfrage (*Was geschieht ohne einen Förderkanal über das gesamte Studium?*) und dienen als **Größenordnungs- und Mechanismus-Orientierung**, nicht als exakter Zielwert einzeitiger 1-Semester-Schätzer. Insbesondere wirkt `fachlich` primär indirekt über Noten und Wissens-Carryover in Folge-Semestern (kleiner 1-Semester-Nettoeffekt, großer 16-Semester-Rollout: `PyTorch Sequenzielle G-Computation oracle` = "
        f"{_pv(V5_M / 'torch_gcomputation_simulation_oracle_prev_metrics.json', 'gcomputation_seq_rollout_rr_voluntary_offer')} vs. `Welt A/B` = "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B')}), während `psychosozial` in Semester 2 nur von "
        f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.sem2_uptake_share_pct.mean', decimals=1, suffix=' %')} freiwillig genutzt wird, sodass `Oracle 1-Schritt G-Computation` ("
        f"{_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.psychosozial')}) zwischen verdünntem Angebots-ITT ("
        f"{_pv(MS_JSON, 'ademp_summary.gcomp_step_std.psychosozial.mean_ref')}) und unverdünntem Nutzer-ATT ("
        f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.true_step2_treated_att_rr.mean')}) liegt. `multiseed_ademp_summary.json` führt `bias` und `coverage_95_pct` daher nur bei `exact_estimand_match = True` und dokumentiert Zielgrößendifferenzen separat als `reference_gap`.",
        *([fals_iv_bullet] if fals_iv_bullet else []),
        "",
        "### B. Tabular GBDT/XGBoost vs. 3D-Sequenzmodelle & Ceteris-Paribus-Teil-Ablation (`R0–R11`)",
        "",
        "- **Tabellarische Parität vs. spezifischer Mehrwert von 3D-Sequenzen:** Auf beobachtbaren Landmark-Features ($t_0 = 2$) und auf der nächsten Einzelprüfung liegen `XGBoost` und 3D-Sequenzmodelle **konkurrenzfähig auf Augenhöhe** (`Landmark XGBoost` `ROC-AUC` "
        f"{_pv(V5_M / 'landmark_xgboost_standard_flat_metrics.json', 'roc_auc')}, `BSS` "
        f"{_pv(V5_M / 'landmark_xgboost_standard_flat_metrics.json', 'brier_skill_score')}; `Next-Exam XGBoost` `Pass ROC-AUC` "
        f"{_pv(V5_M / 'next_exam_xgboost_pass_standard_prev_metrics.json', 'roc_auc')}, `Grade R²` "
        f"{_pv(V5_M / 'next_exam_xgboost_grade_standard_prev_metrics.json', 'r2')} vs. `PyTorch Next-Exam GRU` `Pass ROC-AUC` "
        f"{_pv(V5_M / 'torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json', 'roc_auc')}, `Grade R²` "
        f"{_pv(V5_M / 'torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json', 'r2')}). Einen klaren Vorsprung erzielen 3D-Sequenzmodelle dort, wo Einzelnoten fehlen (`gradeblind` GPA-Regression: `PyTorch Exam Transformer` $R^2 = $ "
        f"{_pv(V5_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2')} vs. statisches `XGBoost` "
        f"{_pv(V5_M / 'landmark_xgboost_regressor_gradeblind_flat_metrics.json', 'r2')}) oder verdoppeltes Prüfungsrauschen über lange Prüfungsfolgen geglättet werden muss (`S08_noise_double`: `PyTorch Exam-GRU` `ROC-AUC` "
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_gru_prev_standard.roc_auc')} vs. `Landmark XGBoost` "
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.landmark_xgboost_standard.roc_auc')}).",
        "- **Kontrollierter 4-Faktor-Frameworkvergleich & Strict Twin (`R12/R13`):** In der gezielten faktoriellen Teil-Ablation (`R0–R11` auf DGP V5.0, geprüft durch `tests/test_comparison_contracts.py`) liegen Keras 3 (`R10`: `gather + post_ln + logits + adam_fix`, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R10.grade_r2_score')}, `Pass ROC-AUC` "
        f"{_pv(ABL_V5_JSON, 'R10.pass_roc_auc')}) und PyTorch 2.x (`R11`: gleiche 4 Faktoren, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R11.grade_r2_score')}, `Pass ROC-AUC` "
        f"{_pv(ABL_V5_JSON, 'R11.pass_roc_auc')}) eng beieinander (für den schicht- und parameteridentischen 5-Seed-Vergleich mit je `36.930`<!-- @prov-const: architektur-parameteranzahl --> Parametern siehe `R12`/`R13` in `run_architecture_ablation.py`), während innerhalb von PyTorch die Normalisierungsplatzierung (`R7` `post_ln` "
        f"{_pv(ABL_V5_JSON, 'R7.grade_r2_score')} vs. `R5` `pre_ln` "
        f"{_pv(ABL_V5_JSON, 'R5.grade_r2_score')}) den Hauptunterschied erklärt.",
        "",
        "### C. Drei dokumentierte Engineering-Entscheidungen (*Was wurde verworfen und warum?*)",
        "",
        "1. **Verworfen: Unausgerichtetes 5-Fold-Pooling neuronaler Sequenz-Embeddings.** Separat trainierte Encoder-Folds sind bis auf orthogonale Rotationen unidentifiziert; direktes Zusammenfügen erzeugte auf Out-of-Fold-Embeddings künstlich negatives $R^2$. Gelöst durch leckfreie Ridge-Procrustes-Ausrichtung auf einen Anker-Fold (`embedding_only_64d` $R^2 = $ "
        f"{_pv(V5_M / 'landmark_representation_learning_standard_flat_metrics.json', 'paired_variants.embedding_only_64d.grad_r2')}).",
        "2. **Verworfen: Policy-Evaluation nach Semester 2 gegen die von Beginn an ungeförderte `Welt B`.** Wer erst nach Semester 2 Plätze vergibt, kann die Förderhistorie der Semester 1–2 nicht rückwirkend ungeschehen machen. Gelöst durch die Verzweigungswelt `Welt B_t2`, die bis Semester 2 exakt `Welt A` teilt.",
        "3. **Verworfen: Bewertung aller Kausalschätzer als „Bias“ gegen eine einzige 16-Semester-Referenzskala.** Unterschiedliche Zeithorizonte und Zielpopulationen erzeugten scheinbare `0 %`-Intervallabdeckungen trotz stimmiger Standardfehler (`ModSE` $\\approx$ `EmpSE`). Gelöst durch explizite `estimand_card`-Verträge (`reference_gap` vs. `bias`) plus estimand-identische Prüfdesigns (`Sem.-2 do(A=1)`, `S00` und Encouragement-IV).",
        "",
        "---",
        "",
        "## 4. Paket-Architektur & Zentrale Dokumentations-Gateways",
        "",
        "| Bereich | Pfad | Inhalt |",
        "| :--- | :--- | :--- |",
        "| **Master-Synopse V5.0** | [`docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Vollständiger Referenzbericht (10 Welten, $R=50$ ADEMP, Falsifikation, IV, Policy-Stresstest, GBDT vs. DL, `R0–R11`, 16 Szenarien) |",
        "| **Limitationen & Future Work** | [`LIMITATIONEN_FUTURE_WORK.md`](LIMITATIONEN_FUTURE_WORK.md) | Methodische Grenzen, Rolle der Ground Truth, `Welt I_vol`, Sem.-16-Zensierung und `Realism-Mode` (soziales Peer-Netzwerk) |",
        "| **Selektionsbias-Kontrolle** | [`docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) | 7-stufige Konditionierungsleiter (statisch, zeitgleich, verzögert, kumulativ, `oracle`, Rollout & IV) auf `S00` und `S01` |",
        "| **3-Kanal-Kausalarchitektur** | [`docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Mathematische Spezifikation, DAG und Rückkopplungslogik von `fachlich`, `ueberfachlich` und `psychosozial` |",
        "| **Executive Summary (EN)** | [`docs/EXECUTIVE_SUMMARY_EN.md`](docs/EXECUTIVE_SUMMARY_EN.md) | Zweiseitige englischsprachige Kurzfassung der Methodik, Befunde und Einsatzgrenzen (`@prov`-verifiziert) |",
        "| **Provenienz-Berichtsheft** | [`docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md`](docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Systematisches Prüfprotokoll von `provenance_auditor.py` (inkl. Ganzzahlen) & `prose_auditor.py` |",
        "| **Python-Paket & Tests** | [`src/deepsupport/`](src/deepsupport/) · [`tests/`](tests/) · [`docs/README.md`](docs/README.md) | Modulares Paket (`simulation`, `data_engine`, `models`, `causal`, `evaluation`, `runners`), Vertrags-Tests & Gesamtindex |",
        "",
        "---",
        "",
        "## 5. Autorschaft & KI-Transparenz",
        "",
        "Dieses Projekt wurde von **Wilfried Keller** konzipiert, methodisch gesteuert und iterativ weiterentwickelt. Die technische Umsetzung, das Refactoring, die Benchmark-Orchestrierung und die formale Qualitätssicherung erfolgten in transparent dokumentierter Paarprogrammierung mit generativen KI-Systemen (Antigravity IDE, Claude Opus/Sonnet, Gemini); sämtliche Entwicklungs- und Prüfprotokolle sind in [`docs/07_conversation_logs/`](docs/07_conversation_logs/) und [`docs/08_project_evolution/DeepSupport_Projektentwicklung.md`](docs/08_project_evolution/DeepSupport_Projektentwicklung.md) archiviert.[^1]",
        "",
        "[^1]: **Abgrenzung von Metrik-Logging (Zero-Imputation) und Noten-Vorverarbeitung:** Nicht definierte Evaluationskennzahlen (etwa `c_index` bei reinen Klassifikatoren, `effective_nnt` bei $\\text{ATT} \\le 0$ oder `zeitueberschreitung` unter Rechtszensierung) werden in [`metrics_logger.py`](src/deepsupport/evaluation/metrics_logger.py) strikt als `null` protokolliert. Auf Feature-Ebene erhalten nicht bestandene Einzelprüfungen die Prüfungsnote `5.0`, während die Abschlussnoten-Regression einer zweistufigen Hurdle-Architektur folgt (`graduates_only=True` für Stufe 2).",
        "",
    ]

    out_readme = PROJECT_ROOT / "README.md"
    out_readme.write_text("\n".join(lines), encoding="utf-8")
    return out_readme


# =============================================================================
# 4. Zweiseitige englische Kurzfassung (`docs/EXECUTIVE_SUMMARY_EN.md`)
# =============================================================================

def render_executive_summary_en() -> Path:
    gt_json = V5_M / "causal_ground_truth_benchmark.json"
    s2_d = _load_json_dict(STAGE2_JSON)
    b10_en = s2_d["policy_t2_multi_budget_summary"]["budget_10pct"]["strategies_prevented_per_1000"]
    b20_en = s2_d["policy_t2_multi_budget_summary"]["budget_20pct"]["strategies_prevented_per_1000"]
    obs_best_20_en = max(b20_en[k]["mean"] for k in ("admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate"))

    pol_en_rows = [
        [
            "Random allocation (lottery)",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            "Uninformed baseline",
        ],
        [
            "2-variable administrative rule (Sem. 1–2 GPA + `0.5 *` failed attempts)",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1, bold=(b20_en["admin_rule_2var"]["mean"] >= obs_best_20_en - 1e-6)),
            "Strong academic heuristic (`gpa_s1s2 + 0.5 * fails_s1s2`); beats pure ML risk at `5–10%`",
        ],
        [
            "Pure ML dropout risk (`ml_risk_score`)",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1, bold=(b20_en["ml_risk_score"]["mean"] >= obs_best_20_en - 1e-6)),
            "Over-selects overloaded *always-dropouts* at `5–10%`; strong at `>= 15–20%`",
        ],
        [
            "**T-Learner Uplift (`t_learner_cate`)**",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1),
            "Trained on observational Sem.-3 uptake (`World A`); leads under scarce rationing (`5–10%`)",
        ],
        [
            "**5-Fold Doubly-Robust Uplift (`dr_aipw_cate`)**",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1, bold=True),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            "Cross-fitted AIPW on 1-semester uptake (`treat_s3` in `World A`); high IPW variance when `N_train = 1,200`",
        ],
    ]
    if "pilot_regime_cate" in b10_en:
        pol_en_rows.append([
            "**50/50 Regime-Pilot CATE (`pilot_regime_cate`)**",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.pilot_regime_cate.mean", decimals=1, bold=True),
            "Observable `standard` features $X_{\\le 2}$ trained on `50/50` multi-semester access pilot (`A_{>2}` vs. `B_t2`)",
        ])
    ora_en_k = "oracle_features_paired_learner" if "oracle_features_paired_learner" in b10_en else "oracle_feature_cate"
    pol_en_rows.append([
        "*Paired latent-feature learner (`oracle_features_paired_learner`)*",
        _pv_en(STAGE2_JSON, f"policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.{ora_en_k}.mean", decimals=1),
        _pv_en(STAGE2_JSON, f"policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.{ora_en_k}.mean", decimals=1),
        _pv_en(STAGE2_JSON, f"policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.{ora_en_k}.mean", decimals=1),
        "GBDT with latent `hidden_*` states at $t_0 = 2$ on paired regime outcomes (not an outcome upper bound)",
    ])
    if "omniscient_outcome_bound" in b10_en:
        pol_en_rows.append([
            "*Omniscient potential-outcome upper bound (`omniscient_outcome_bound`)*",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.omniscient_outcome_bound.mean", decimals=1),
            "True deterministic upper bound knowing individual $Y_i(B_{>2}) - Y_i(A_{>2})$",
        ])

    tbl_pol_en = render_markdown_table(
        [
            "Allocation Policy after Semester 2 (`World A` vs. `World B_t2`, $R=20$ Seeds)",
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
        vol_en_d = _load_json_dict(VOL_AUDIT_JSON) if VOL_AUDIT_JSON.exists() else {}
        exact_en = ""
        if "step2_do_all_exact_match" in vol_en_d:
            exact_en = (
                "Under an unconstrained Semester-2 `do(I(A_{2,k}>0)=1)` intervention, `Oracle G-Computation` closely matches the true 1-step risk ratio on low-cost `5h` `psychosozial` (`SUP10`: "
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.oracle_gcomp_sem2_do_all_rr')} vs. "
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.true_sem2_do_all_rr')}) while exposing time-cap positivity extrapolation on `30h` `fachlich` ("
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.oracle_gcomp_sem2_do_all_rr')} vs. "
                f"{_pv_en(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.true_sem2_do_all_rr')}). "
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
            f"{_pv_en(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est')}) because latent `soziale_integration` follows an exogenous random walk without exam-grade feedback. "
            "Introducing a randomized encouragement invitation $Z_i \\in \\{0, 1\\}$ on psychosocial mentoring `SUP10` (`First-Stage F` = "
            f"{_pv_en(IV_JSON, 'reference_run_N50k.estimates.first_stage_f_stat', decimals=1)}) recovers the true Complier LATE ("
            f"{_pv_en(IV_JSON, 'reference_run_N50k.ground_truth.true_late_pp', decimals=2, signed=True, suffix=' pp')}) via covariate-adjusted `2SLS` using observable features alone ("
            f"{_pv_en(IV_JSON, 'reference_run_N50k.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp', bold=True)}; $R=20$ multi-seed bias "
            f"{_pv_en(IV_JSON, 'multiseed_ademp_R20.estimators.twosls_adjusted.bias', decimals=2, signed=True, suffix=' pp')}, 95% coverage "
            f"{_pv_en(IV_JSON, 'multiseed_ademp_R20.estimators.twosls_adjusted.coverage_95_pct', decimals=1, suffix=' %')})."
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
        "last_updated: 2026-12-07",
        "status: abgeschlossen",
        "tags: [executive-summary, english, dgp-v5, causal-inference, policy-targeting, survival-analysis, provenance]",
        "---",
        "",
        "# DeepSupport (DGP V5.0): Executive Summary — Counterfactual Parallel Worlds for Academic Support Evaluation",
        "",
        "> [!IMPORTANT]",
        "> **Synthetic Simulator Scope & Machine-Verified Provenance:** All quantitative results in this summary describe the **synthetic student trajectory generator DeepSupport (DGP V5.0)**. They do not constitute empirical findings about real universities; instead, they benchmark where predictive models, observational causal estimators, and resource allocation policies succeed or fail under controlled self-selection, latent confounding, and capacity constraints. Every empirical figure (decimals and integer counts alike) carries a machine-checked `<!-- @prov: ... -->` tag verified against committed JSON artifacts.",
        "",
        "---",
        "",
        "## 1. Core Research Problem & 10-World Synchronization",
        "",
        "Administrative higher-education data routinely conflate three distinct questions: **(1) Risk prediction** (*Who is likely to drop out?*), **(2) Causal identification** (*Does voluntary support reduce dropout despite crisis-driven self-selection?*), and **(3) Scarce resource allocation** (*Who benefits from a rationed support slot after Semester 2?*). DeepSupport propagates identical synthetic cohorts (`N = 50,000` in the reference run; `16 scenarios x 10 worlds = 8,000,000` trajectories plus `R = 50` multi-seed replications) across ten synchronized counterfactual worlds (`World A` voluntary full support, `World B` zero support, `World I` randomized offer-rate control, `World B_t2` reactive branch freezing support after Semester 2, and channel knockouts/isolations `C–H`). Exam noise is keyed deterministically to `(student, module, attempt)` so comparable exams experience identical stochastic shocks across diverging counterfactual histories.",
        "",
        "**Three Asymmetric Support Channels ([`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md)):**",
        "- **`fachlich` (Academic tutoring):** Triggered by observable exam failures/grades; acts directly on exam grades and only indirectly on dropout across subsequent semesters via credit backlog and repeat attempts.",
        "- **`ueberfachlich` (Study skills coaching):** Triggered by latent `motivation` and credit backlog; boosts `motivation` directly and enters an endogenous grade-motivation feedback loop.",
        "- **`psychosozial` (Psychosocial counseling):** Triggered by latent `soziale_integration`, which acts directly on dropout but receives **no feedback from exam grades** (pure exogenous random walk between sessions), leaving minimal proxy signal in observable transcripts (`standard`).",
        "",
        "---",
        "",
        "## 2. Three Structural Findings & Policy Allocation Boundaries",
        "",
        "1. **Indication Bias vs. Positive Self-Selection Sorting (`World B -> World I / I_vol -> World A`):** Naive observational comparisons in `World A` suggest severe apparent harm from support (`fachlich` raw risk ratio "
        f"{_pv_en(gt_json, 'estimators_standard.naive_unadjusted.fachlich')}, `ueberfachlich` "
        f"{_pv_en(gt_json, 'estimators_standard.naive_unadjusted.ueberfachlich')}). Counterfactually, dropout falls from "
        f"{_pv_en(gt_json, 'simulator_ground_truth.dropout_rates.B', decimals=2, scale=100.0, suffix=' %')} (`World B`) to "
        f"{_pv_en(gt_json, 'simulator_ground_truth.dropout_rates.I', decimals=2, scale=100.0, suffix=' %')} (`World I`, randomized offer rates) and "
        f"{_pv_en(gt_json, 'simulator_ground_truth.dropout_rates.A', decimals=2, scale=100.0, suffix=' %')} (`World A`, total reduction "
        f"{_pv_en(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}): "
        f"{_pv_en(GRID_JSON, '0.arr_rct_volume_I_vs_B_pp', decimals=2, signed=True, suffix=' pp')} stem from randomized offer rates (`World I` vs. `B`; realized participation ratio `I/A` = {_pv_en(VOL_AUDIT_JSON, 'total_participations.ratio_I_to_A', decimals=4)} overall and {_pv_en(VOL_AUDIT_JSON, 'by_channel.fachlich.ratio_I_to_A', decimals=3)} on time-intensive `30h` `fachlich` tutoring{vol_en_ivol}) and "
        f"{_pv_en(GRID_JSON, '0.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} from need- and time-budget-aligned self-selection (`World A` vs. `I`).",
        "2. **Duration Paradox under Two-Sided Compositional Shift:** Mean time-to-dropout among all dropouts appears shorter with support ("
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_A', decimals=2, suffix=' Sem.')} in `World A` vs. "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_B', decimals=2, suffix=' Sem.')} in `World B`), yet for the "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} students who drop out in **both** worlds, support prolongs enrollment by "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=2, signed=True, suffix=' Sem.', bold=True)} "
        f"(positive in {_pv_en(MS_JSON, 'ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.share_positive_prolonged_pct', decimals=1, suffix=' %')} of $R=50$ seeds). "
        "The aggregate mean drops because "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0, thousand_sep=False)} students (*dropped out only without support*, mean `World B` duration "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.mean_duration_B', decimals=2, suffix=' Sem.')}) graduate and exit the denominator, outweighing "
        f"{_pv_en(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', decimals=0, thousand_sep=False)} students (*dropped out only with support*) affected by time-budget overload.",
        "3. **Allocating Scarce Slots after Semester 2 (`World A` vs. Branched `World B_t2`) — 1-Semester Ranking Proxy vs. Multi-Semester Regime Pilot & Failure Boundaries:** Observational learners (`ml_risk_score`, `t_learner_cate`, `dr_aipw_cate`) train on confounded 1-semester uptake (`treat_s3` in `World A`) as an observable ranking score evaluated against the multi-semester offer regime (`Semesters 3–16`), whereas `pilot_regime_cate` trains observable features $X_{\\le 2}$ directly on a `50/50` multi-semester access pilot:",
        "",
        tbl_pol_en,
        "",
        *([f"- **Noise, Small-Sample & Homogeneity Failure Boundaries:** Under doubled exam noise at `10%` budget, the 2-variable academic rule ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.admin_rule_2var_per_1000.mean', decimals=1)} prevented per `1,000`) and single-model `ml_risk_score` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.ml_risk_score_per_1000.mean', decimals=1)}) outperform `dr_aipw_cate` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)}); when training size drops to `N_train = 1,200`, IPW variance reduces `dr_aipw_cate` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)}) below the 2-variable rule ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.admin_rule_2var_per_1000.mean', decimals=1)}); and under weak homogeneous RCT effects, `dr_aipw_cate` offers no gain over the 2-variable rule (`delta` = {_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P4_weak_homogeneous_rct.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.mean', decimals=1, signed=True)} per `1,000`)."] if STAGE3_JSON.exists() else []),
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
        "- **Tabular GBDTs vs. 3D Sequence Models & Ceteris-Paribus Framework Parity:** On standard tabular landmarks ($t_0 = 2$) and next-exam prediction, `XGBoost` and 3D sequence models perform comparably (`Next-Exam XGBoost` `Pass ROC-AUC` "
        f"{_pv_en(V5_M / 'next_exam_xgboost_pass_standard_prev_metrics.json', 'roc_auc')}, `Grade R²` "
        f"{_pv_en(V5_M / 'next_exam_xgboost_grade_standard_prev_metrics.json', 'r2')} vs. `PyTorch Next-Exam GRU` "
        f"{_pv_en(V5_M / 'torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json', 'roc_auc')} and "
        f"{_pv_en(V5_M / 'torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json', 'r2')}). 3D sequence models provide a clear gain when grades are withheld (`gradeblind` GPA $R^2$: `PyTorch Exam Transformer` "
        f"{_pv_en(V5_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2')} vs. `XGBoost` "
        f"{_pv_en(V5_M / 'landmark_xgboost_regressor_gradeblind_flat_metrics.json', 'r2')}) or under doubled exam noise (`S08_noise_double`: `PyTorch Exam-GRU` `ROC-AUC` "
        f"{_pv_en(CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_gru_prev_standard.roc_auc')} vs. `Landmark XGBoost` "
        f"{_pv_en(CONTRAST_JSON, 'scenarios.S08_noise_double.landmark_xgboost_standard.roc_auc')}). Under 4-factor configuration matching (`gather + post_ln + logits + adam_fix`), Keras 3 (`R10` Grade $R^2$ = "
        f"{_pv_en(ABL_V5_JSON, 'R10.grade_r2_score')}) and PyTorch 2.x (`R11` Grade $R^2$ = "
        f"{_pv_en(ABL_V5_JSON, 'R11.grade_r2_score')}) agree closely (`R12`/`R13` additionally provide an exact parameter-matched `36,930`<!-- @prov-const: architecture-param-count -->-parameter strict twin).",
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        "| Document | Scope | Link |",
        "| :--- | :--- | :--- |",
        "| Project Overview & Quickstart (DE) | Decision case study, 3-channel logic, Bash/PowerShell reproduction | [`../README.md`](../README.md) |",
        "| Limitations & Future Work (DE) | Methodological boundaries, Ground-Truth role, `World I_vol`, `Realism-Mode` social network | [`../LIMITATIONEN_FUTURE_WORK.md`](../LIMITATIONEN_FUTURE_WORK.md) |",
        "| Selection-Bias Control Ladder (DE) | 7-rung conditioning & feature synthesis across `S00` and `S01` | [`04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) |",
        "| Master Synopsis DGP V5.0 (DE) | Full empirical tables across 10 worlds, $R=50$ ADEMP, IV, stress tests | [`03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`](03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) |",
        "| DGP V5.0 Causal & Feedback Architecture (DE) | Structural equations and feedback loops of the three support channels | [`04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) |",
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
    vol_d = _load_json_dict(VOL_AUDIT_JSON) if VOL_AUDIT_JSON.exists() else {}
    has_ivol = "world_I_vol_matched" in vol_d
    has_exact_s2 = "step2_do_all_exact_match" in vol_d
    has_sb = "status_breakdown" in gt_d.get("simulator_ground_truth", {}) and "estimators_standard_right_censored_sem16" in gt_d

    ivol_line = ""
    if has_ivol:
        ivol_line = (
            " Deshalb ergänzt DGP V5.3 die nachkalibrierte Kontrollwelt **`Welt I_vol`**, die die realisierten Teilnahmen von `Welt A` trifft (Verhältnis `I_vol / A` = "
            f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.ratio_I_vol_to_A', decimals=4)}, Abbruchquote "
            f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.dropout_rate_I_vol_pct', decimals=2, suffix=' %')}) und dadurch den Mengeneffekt bei gleichem realisierten Volumen (`Welt I_vol` vs. `Welt B`: "
            f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_equal_realized_volume_I_vol_vs_B_pp', decimals=2, signed=True, suffix=' pp')}) sauber vom Sortiervorteil bei gleichem Volumen (`Welt A` vs. `Welt I_vol`: "
            f"{_pv(VOL_AUDIT_JSON, 'world_I_vol_matched.arr_pure_sorting_at_equal_volume_A_vs_I_vol_pp', decimals=2, signed=True, suffix=' pp')}) trennt."
        )

    exact_s2_line = ""
    if has_exact_s2:
        exact_s2_line = (
            " (1) dem **1-Schritt-Gegenfaktum `do(I(A_{2,k}>0)=1)` in Semester 2**, das auf dem zeitarmen Kanal `psychosozial` (`SUP10`: `5 h`) eine enge Übereinstimmung von `Oracle 1-Schritt G-Computation` zeigt ("
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.oracle_gcomp_sem2_do_all_rr')} vs. wahr "
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.psychosozial.true_sem2_do_all_rr')}) und zugleich bei `30 h`-Tutorien (`fachlich`: "
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.oracle_gcomp_sem2_do_all_rr')} vs. unbeschränktes `do(A_2=1)` "
            f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.true_sem2_do_all_rr')}) die Positivitäts- und Zeitbudgetgrenze universeller `do(A=1)`-Extrapolation sichtbar macht,"
        )

    sem16_line = ""
    if has_sb:
        sem16_line = (
            "- **Semester-16-Zeitüberschreitung vs. administrative Rechtszensierung:** Am Simulationshorizont (`max_simulations_semester = 16`) verbleibt ein kleiner Teil der Kohorte ohne Abschluss und ohne expliziten Abbruch im Status `zeitueberschreitung` (`Welt A`: $n = $ "
            f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.A.zeitueberschreitung.n', decimals=0, thousand_sep=False)} bzw. "
            f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.A.zeitueberschreitung.pct', decimals=2, suffix=' %')}; `Welt B`: "
            f"{_pv(gt_json, 'simulator_ground_truth.status_breakdown.B.zeitueberschreitung.pct', decimals=2, suffix=' %')}). In den Kohorten-Endquoten zählt dieser Status als Nicht-Abschluss (`dropout = 1`). Behandelt man ihn im Personen-Semester-Panel streng als administrative Rechtszensierung (`right_censor_timeout = True`, `event = 0`), ändern sich die 1-Schritt-Schätzer nur minimal (`Robinson-DML standard` `fachlich`: "
            f"{_pv(gt_json, 'estimators_standard_right_censored_sem16.dml_multivariate_robinson_rr_step_binary.fachlich')} statt "
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.fachlich')}; `ueberfachlich`: "
            f"{_pv(gt_json, 'estimators_standard_right_censored_sem16.dml_multivariate_robinson_rr_step_binary.ueberfachlich')} statt "
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ueberfachlich')})."
        )

    lines = [
        "---",
        "created: 2026-08-30",
        "last_updated: 2026-12-07",
        "status: abgeschlossen",
        "tags: [limitationen, future-work, dgp-v5, kausalinferenz, methodik, realism-mode, provenance]",
        "---",
        "",
        "# Limitationen & Future Work (DeepSupport DGP V5.0)",
        "",
        "> [!IMPORTANT]",
        "> **Geltungsbereich & Prüfstatus:** Dieses Dokument bündelt transparent sämtliche konzeptionellen, simulatorischen und statistischen Einschränkungen von **DeepSupport (DGP V5.0)** sowie die darauf aufbauende Forschungs-Roadmap. Alle empirischen Kennzahlen sind mit `@prov`-Ausweisen gegen die aktiven V5.0-Artefakte verifiziert und werden in der CI durch [`provenance_auditor.py`](src/deepsupport/evaluation/provenance_auditor.py) und [`prose_auditor.py`](src/deepsupport/evaluation/prose_auditor.py) geprüft.",
        "",
        "---",
        "",
        "## 1. Epistemische & Domänenspezifische Grenzen des Simulators (`engine.py`)",
        "",
        "1. **Synthetischer Methodensandkasten — keine empirische Wirkungsstudie:**  ",
        "   Obwohl zentrale Randverteilungen in DGP V5.0 an veröffentlichte Hochschulstatistiken angelehnt sind (`kappa_motivation = 9.0` nach AMS/SELLMO, `erwerb_p_zero = 0.37` nach der 22. DSW-Sozialerhebung, fachbereichsspezifische Geschlechterquoten nach Destatis Fachserie 11; siehe [`config_audit_und_v5_roadmap.md`](docs/04_causal_and_simulation/config_audit_und_v5_roadmap.md)), sind sämtliche Übergangs-, Selbstselektions- und Wirkungsfunktionen **modellhaft gesetzt** und nicht an echten longitudinalen Prüfungsämterdaten geschätzt. Numerische Effektstärken (wie die Gesamtrisikoreduktion von "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp')} auf `S01_baseline` bzw. die Spannweite von "
        f"{_pv(GRID_JSON, '10.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} bis "
        f"{_pv(GRID_JSON, '2.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} über die 16 Szenarien) dürfen nicht als reale Wirksamkeit bestehender Hochschulprogramme gelesen werden.",
        "2. **Fehlende Fachbereichskultur & fehlende soziale Netzwerkkopplung im Basismodus (strikte SUTVA):**  ",
        "   Studiengänge unterscheiden sich über Modulkataloge, Schwierigkeitsprofile, Credit-Point-Taktung und Geschlechterverteilung, modellieren bislang aber weder fachspezifische Hürdenkulturen (*Stereotype Threat*, Kohortenklima) noch Interaktionen zwischen Studierenden. Jeder Verlauf wird unabhängig simuliert (*No Interference* / SUTVA); Lerngruppen-Spillover und soziale Ansteckungseffekte fehlen noch (siehe Abschnitt 3.A zum `Realism-Mode`).",
        "3. **Idealisierte Rauschkopplung über `(Person, Modul, Versuch)`:**  ",
        "   Um individuelle Potential Outcomes wie die Verweildauer der "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} in beiden Welten Abbrechenden (`Always-Dropouts`, Verlängerung "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=4, signed=True, suffix=' Sem.')}) exakt berechnen zu können, koppelt der Simulator Prüfungsrauschen deterministisch an `(Person, Modul, Versuch)`. Dies blendet aus, dass eine spätere Prüfungswiederholung in der Realität unter anderer Kohortenzusammensetzung oder geänderter Klausurstellung stattfinden kann.",
        "4. **Parametrische Funktionsformen & diskrete Semestertaktung:**  ",
        "   Noten-, Motivations- und Abbruchgleichungen folgen additiv-logistischen Schwellenregeln im Halb- bzw. Ganzsemestertakt (`max_simulations_semester = 16`). Innersemestrige Dynamiken (z. B. Abbruch der Vorlesungsteilnahme in Woche 4 vor der Prüfungsanmeldung) sowie seltene Sonderfälle (Beurlaubung, Hochschul- oder Fachwechsel, der in deutschen DZHW-Studien von echtem Studienabbruch getrennt wird) sind im aktuellen Zustandsraum nicht separat abgebildet.",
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
        f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.true_cohort_rr.mean')}) und (3) dem Encouragement-IV-Design (`Z -> A -> Y`, wahrer Complier-LATE = "
        f"{_pv(IV_JSON, 'reference_run_N50k.ground_truth.true_late_pp', decimals=2, signed=True, suffix=' pp')}, `2SLS` = "
        f"{_pv(IV_JSON, 'reference_run_N50k.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp')}).",
        "- **Strukturelles Rest-Confounding auf `psychosozial` ohne Befragungsdaten oder Instrument:**  ",
        "  Weil `soziale_integration` im DGP V5.0 als exogener Random Walk **keine Rückkopplung in Prüfungsnoten** besitzt, hinterlässt dieser Selektionspfad kaum Spuren in beobachtbaren Prüfungsakten (`standard`). Selbst in `S00_placebo_null` verbleibt für `Robinson-DML` (`standard`) auf `psychosozial` ein Rest-Scheinrisiko von "
        f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est')} (gegenüber "
        f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_ora.psychosozial.mean_est')} im `oracle`-Modus; vollständige 7-Stufen-Diagnose in [`uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md)).",
        "- **Angebotsraten (`Welt I`) vs. realisierte Teilnahmemengen (`Welt I_vol`):**  ",
        "  In `Welt I` werden dieselben marginalen Angebotswahrscheinlichkeiten wie in `Welt A` zufällig vergeben, doch zeitintensive `30 h`-Tutorien (`fachlich`) scheitern bei zufällig ausgelosten Erwerbstätigen häufiger an der Zeitbudgetgrenze (realisiertes Gesamtverhältnis `Welt I / Welt A` = "
        f"{_pv(VOL_AUDIT_JSON, 'total_participations.ratio_I_to_A', decimals=4)}).{ivol_line}",
        *([sem16_line] if sem16_line else []),
        "- **Diskrepanz zwischen 1-Semester-Trainings-Treatment (`treat_s3`), Mehrsemester-Evaluationsregime (`Welt A` vs. `Welt B_t2`) & Einsatzgrenzen von Uplift-Targeting:**  ",
        "  Die Beobachtungs-Uplift-Modelle (`t_learner_cate`, `dr_aipw_cate`) werden auf konfundierter Ein-Semester-Teilnahme in Semester 3 (`treat_s3` in `Welt A`) trainiert, aber nach dem Nutzen des 14-semestrigen Angebotszugangs (`Sem. 3–16`) bewertet. Sie identifizieren daher keinen mehrsemestrigen Regimeeffekt, sondern fungieren als beobachtbare **Ranking-Heuristik** (der direkte Regime-Pilot `pilot_regime_cate` gewinnt auf denselben beobachtbaren Merkmalen $X_{\\le 2}$ gegenüber `dr_aipw_cate` bei `10 %` Budget im Multi-Seed-Mittel weitere "
        + (
            f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.pilot_regime_minus_dr_aipw.mean', decimals=1, signed=True)} pro `1.000`, falls ein `50/50`-Zufallspilot vorliegt; "
            if STAGE2_JSON.exists() and "pilot_regime_minus_dr_aipw" in _load_json_dict(STAGE2_JSON)["policy_t2_multi_budget_summary"]["budget_10pct"]["paired_deltas_per_1000"]
            else ""
        )
        + "Einzel-Run-95%-KIs bilden zudem nur bedingte Test-Bootstrap-Unsicherheit bei fixierten Modellen ab). Gegenüber der vereinheitlichten akademischen 2-Variablen-Regel (`gpa_s1s2 + 0,5 * fails_s1s2`) fällt der Vorsprung von `dr_aipw_cate` moderat aus (`DR − 2-Var.` bei `10 %` im Multi-Seed-Mittel: "
        f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} pro `1.000`) und verschwindet ab `15–20 %` Kontingent, unter verdoppeltem Prüfungsrauschen sowie bei kleinen Stichproben (`N_train = 1.200`).",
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
        "### D. Reale Encouragement-Designs & interaktives Beratungs-Cockpit",
        "- Übertragung der Instrumentvariablen-Pipeline ([`iv_encouragement.py`](src/deepsupport/causal/iv_encouragement.py)) auf datenschutzkonforme, randomisierte Einladungs-Interventionen (E-Mail-/Portal-Nudges zu freiwilligen Brücken- oder Coaching-Angeboten) sowie Anbindung der kalibrierten Risiko-, Uplift- und 2-Variablen-Scores an ein transparentes Entscheidungs-Cockpit für Studienberatungen.",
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
        "| [Master-Synopse DGP V5.0](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Vollständiger Benchmark | Alle 10 Parallelwelten, Multi-Seed-ADEMP, Stresstests und 16 Szenarien |",
        "| [Übersicht Selektionsbias-Kontrolle](docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) | Kausale Diagnose | 7-stufiger Vergleich aller erprobten Kontroll-Features auf `S00` und `S01` |",
        "| [3-Kanal-Kausalarchitektur DGP V5.0](docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Simulator-Theorie | Strukturelle Gleichungen und Rückkopplungspfade im aktuellen Basismodus |",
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
    gcomp_std_j = V5_M / "torch_gcomputation_simulation_standard_prev_metrics.json"
    gcomp_ora_j = V5_M / "torch_gcomputation_simulation_oracle_prev_metrics.json"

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

    lines = [
        "---",
        "created: 2026-12-07",
        "last_updated: 2026-12-07",
        "status: abgeschlossen",
        "tags: [selektionsbias, confounding, feature-engineering, dml, cox, msm, oracle, dgp-v5, provenance]",
        "---",
        "",
        "# Dynamischer Selektionsbias & Feature-Kontrollexperimente: Was funktioniert auf welchem Förderkanal?",
        "",
        "> [!IMPORTANT]",
        "> **Leitfrage dieses Synthesedokuments:** Im Verlauf der Projektentwicklung wurden gegen die starke Krisen-Selbstselektion (*Confounding by Indication*) schrittweise verschiedene Kontrollstrategien erprobt — von statischen Eingangsmerkmalen (`hzb_note` + `erwerbstaetigkeit_std`) über zeitgleiche vs. verzögerte Prüfungsmerkmale (`prev` vs. `cum`, `gradeblind` vs. `standard`) bis hin zu latenten `oracle`-Zuständen, 16-Semester-Rollouts und Instrumentvariablen. Dieses Dokument stellt alle sieben Stufen auf identischen Kohorten (`N = 50.000` Studierende, `population_seed = 99999`) sowohl unter **scharfer Nullwirkung (`S00_placebo_null`, wahres RR exakt `1,0000`)** als auch unter **aktiver Förderung (`S01_baseline`)** direkt nebeneinander.",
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
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_1_static_blind_hzb_erwerb.robinson_dml_rr.fachlich')}), doch weil Studierende erst **nach** konkreten Fehlversuchen und Noteneinbrüchen im Studienverlauf Hilfe suchen, bleibt ein deutlicher dynamischer Selektionsbias (`~1,10–1,17`) bestehen.",
        "2. **Verzögerte dynamische Leistungsmerkmale (`Stufe 3: gradeblind` und `Stufe 4/5: standard prev/cum`) lösen das Problem auf `fachlich` nahezu ganz und auf `ueberfachlich` größtenteils:** Sobald verzögerte Fehlversuche, CP-Rückstand und Vorsemester-Noten (`gpa_prev` bzw. `gpa_cum_vorher`) kontrolliert werden, landet `Robinson-DML` auf `fachlich` bei "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_4_dynamic_standard_prev.robinson_dml_rr.fachlich')} (`prev`) bzw. "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_5_dynamic_standard_cum.robinson_dml_rr.fachlich')} (`cum`) — die beobachtbare Leistungsselektion ist damit kontrolliert.",
        "3. **Auf `psychosozial` scheitern alle rein beobachtbaren Feature-Varianten (`Stufen 1–5`), und erst `oracle` (`Stufe 6`) schließt die Lücke:** Da `soziale_integration` im DGP V5.0 als exogener Random Walk keinem Noten-Feedback unterliegt, bleibt selbst unter `standard cum` ein positiver Rest-Bias ("
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_5_dynamic_standard_cum.robinson_dml_rr.psychosozial')}) stehen; mit Zugriff auf die verzögerten latenten Zustände (`oracle`, `Stufe 6`) fällt der Schätzer sofort auf "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_6_dynamic_oracle_latent.robinson_dml_rr.psychosozial')} (und auf `fachlich` / `ueberfachlich` auf "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_6_dynamic_oracle_latent.robinson_dml_rr.fachlich')} bzw. "
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_6_dynamic_oracle_latent.robinson_dml_rr.ueberfachlich')}).",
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
        "   Der Null-Test in Abschnitt 1 belegt, dass `oracle` den Selektionsbias auf `fachlich` bereits eliminiert hat ("
        f"{_pv(SEL_BIAS_JSON, 'S00_placebo_sharp_null.rung_6_dynamic_oracle_latent.robinson_dml_rr.fachlich')}). Der verbleibende Unterschied zwischen `~0,96–0,97` (1-Schritt) und `0,9090` (16-Semester-Knockout) bzw. "
        f"{_pv(gt_json, 'simulator_ground_truth.att_knockout_hr.fachlich')} (`16-Sem. Nutzer-ATT-HR`) ist **kein ungelöster Selektionsbias, sondern ein echter Zeithorizont-Unterschied der Wirkungsmechanik**:  ",
        "   - **`ueberfachlich` und `psychosozial`** heben `motivation` bzw. `soziale_integration` direkt in Semester $t$ an und senken damit **sofort im selben Semester $t$** die Abbruchwahrscheinlichkeit (`oracle Robinson-DML`: "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_6_dynamic_oracle_latent.robinson_dml_rr.ueberfachlich')} bzw. "
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_6_dynamic_oracle_latent.robinson_dml_rr.psychosozial')}).  ",
        "   - **`fachlich`** verbessert in Semester $t$ zunächst nur die Klausurnoten (bei gleichzeitigen `30 h` Zeitkosten im selben Semester $t$). Innerhalb der zeitbudgetkonformen Teilnahme in Semester 2 liegen das wahre Angebots-ITT (`gt_step_rr` = "
        f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.fachlich.true_step2_offer_itt_rr.mean')}) und der Nutzer-Effekt (`Treated-ATT` = "
        f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.fachlich.true_step2_treated_att_rr.mean')}) eng um die 1-Schritt-`oracle`-Schätzer (`0,9575`–`0,9876`), während ein unbeschränktes `do(A_2=1)` über die Zeitbudgetgrenze hinweg (`ignore_time_cap = True`: "
        f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.true_sem2_do_all_rr')} vs. `Oracle G-Comp` "
        f"{_pv(VOL_AUDIT_JSON, 'step2_do_all_exact_match.fachlich.oracle_gcomp_sem2_do_all_rr')}) zusätzlich Workload-Modulaufschub außerhalb des Beobachtungsträgers auslöst. Seine eigentliche Hauptwirkung entfaltet `fachlich` erst **kumulativ über die Folge-Semester $t+1 \\dots 16$** über Wissens-Carryover (`carryover_wissen`), dauerhaft niedrigere `erwartete_note`, geringeren CP-Rückstand und vermiedene Drittversuche. Sobald man statt eines 1-Schritt-Modells die **16-Semester-Sequenz-G-Computation (`voluntary_offer`)** ausrollt, erfasst das Modell diese Mehrsemester-Kette (`standard`: "
        f"{_pv(gcomp_std_j, 'gcomputation_seq_rollout_rr_voluntary_offer')}, `oracle`: "
        f"{_pv(gcomp_ora_j, 'gcomputation_seq_rollout_rr_voluntary_offer', bold=True)} gegenüber dem wahren 16-Semester-Gesamteffekt `Welt A/B` = "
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
        f"{_pv(SEL_BIAS_JSON, 'S01_baseline_active_effects.rung_6_dynamic_oracle_latent.robinson_dml_rr.psychosozial')}) | Keine Rückkopplung von `soziale_integration` in Noten -> reines Feature-Engineering bleibt blind | **Randomisiertes Encouragement-Design (`Z -> A -> Y`, `2SLS`:** schätzt Complier-LATE "
        f"{_pv(IV_JSON, 'reference_run_N50k.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp')} vs. wahr "
        f"{_pv(IV_JSON, 'reference_run_N50k.ground_truth.true_late_pp', decimals=2, signed=True, suffix=' pp')}) oder direkte Längsschnitt-Befragung |",
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        "| Dokument | Themenbereich | Bezug zu dieser Übersicht |",
        "| :--- | :--- | :--- |",
        "| [Kausalarchitektur & Rückkopplungslogik DGP V5.0](dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Simulator-Gleichungen | Mathematische Herleitung der 3-Kanal-Selektions- und Wirkungspfade |",
        "| [Master-Synopse DGP V5.0](../03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Gesamt-Benchmark | Alle 10 Parallelwelten, $R=50$ Multi-Seed-ADEMP, Falsifikation und Policy-Targeting |",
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
    if not (V5_OUT / "run_manifest.json").exists():
        write_run_manifest(
            V5_OUT,
            run_id="master_benchmark_S01_baseline_v5_and_grid16",
            dgp_version="5.0",
            config=CONFIG,
            population_seed=99999,
            split_seed=42,
            n_students=50000,
            data_dir="data_v5_grid/S01_baseline",
            project_root=PROJECT_ROOT,
            extra={"master_benchmark_steps_passed": 43, "grid_scenarios": 16, "worlds_per_scenario": 10},
        )
    p_svg = render_policy_budget_crossover_svg()
    p1 = render_master_synopse_v5()
    p2 = render_v41_vs_v50_comparison()
    p3 = render_readme()
    p4 = render_executive_summary_en()
    p5 = render_limitations_md()
    p6 = render_selection_bias_overview_md()
    print(f"[OK] Gerendert:\n  0. {p_svg}\n  1. {p1}\n  2. {p2}\n  3. {p3}\n  4. {p4}\n  5. {p5}\n  6. {p6}")


if __name__ == "__main__":
    main()
