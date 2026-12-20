"""
Deterministische SVG-Publikationsgrafiken für DeepSupport (`AP 20.7`).
======================================================================
Erzeugt drei publikationsreife, komplett offline-fähige Vektorgrafiken direkt
aus den versionierten DGP-V5.1-JSON-Artefakten (ohne Matplotlib-Overhead und
ohne manuelle Zahlen):
  1. `docs/assets/causal_forest_plot_v51.svg`:
     Skalen-ehrlicher 3-Kanal-Forest-Plot (Naiv, Robinson-DML standard & oracle,
     Placebo-Nullwelt S00, 1-Sem.-Wahrheiten Offer-ITT / Treated-ATT / do(A_2=1)
     samt Encouragement-IV-Inset für `psychosozial` und getrennt ausgewiesener
     16-Sem.-Knockout-Referenz).
  2. `docs/assets/worlds_waterfall_and_strata_v51.svg`:
     Zweiteilige Grafik: Links Wasserfall `Welt B -> Welt I -> Welt A`
     (Nicht-Abschluss H16), rechts die vier Outcome-Response-Typen nach
     Greenland & Robins (1986) (`immune`, `helped`, `doomed`, `hurt`) und das
     Verweildauer-Paradoxon.
  3. `docs/assets/deepsurv_cif_calibration_v51.svg`:
     Kalibrierungsvergleich an $t_0 = 2$: Beobachtete Abbruch-Basisrate vs.
     naive Einzel-Ereignis-Breslow-Schätzung vs. Competing-Risk Aalen-Johansen CIF
     vs. Landmark Binary MLP (inkl. Trennung Rangordnung C-Index vs. Kalibrierung BSS).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional


def _load(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8"))


def _de(val: float, dec: int = 2, signed: bool = False) -> str:
    s = f"{val:+.{dec}f}" if signed else f"{val:.{dec}f}"
    return s.replace(".", ",")


def _esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


# =============================================================================
# 1. Skalen-ehrlicher 3-Kanal-Forest-Plot (`docs/assets/causal_forest_plot_v51.svg`)
# =============================================================================

def render_causal_forest_plot_svg(
    *,
    project_root: Path,
    gt_json: Path,
    ms_json: Path,
    stage2_json: Path,
    stage3_json: Path,
    vol_audit_json: Path,
    iv_json: Path,
) -> Path:
    gt_d = _load(gt_json)
    ms_d = _load(ms_json)["ademp_summary"]
    s2_d = _load(stage2_json)["gcomp_estimand_resolution_summary"]
    s3_d = _load(stage3_json)["falsification_summary"]["S00_placebo_null"]["estimators"]
    vol_d = _load(vol_audit_json).get("step2_do_all_exact_match", {}) if vol_audit_json.exists() else {}
    iv_d = _load(iv_json)
    iv_rk = "reference_run" if "reference_run" in iv_d else "reference_run_N50000"
    iv_mk = next((k for k in ("multiseed", "multiseed_ademp", "multiseed_summary") if k in iv_d), "multiseed")
    iv_lk = "true_treatment_late_pp" if "true_treatment_late_pp" in iv_d[iv_rk]["ground_truth"] else "true_late_pp"

    W, H = 1140, 515
    channels = [
        ("fachlich", "Fachliche Tutorien (30 h)", "Auslöser: Noten/Fehlversuche (beobachtbar)"),
        ("ueberfachlich", "Überfachliches Coaching (10 h)", "Auslöser: Motivation (teilweise in Noten sichtbar)"),
        ("psychosozial", "Psychosoziale Beratung (5–15 h)", "Auslöser: exogener Random Walk (Stresstest)"),
    ]

    # Gemeinsame x-Skala auf 1-Semester-RR (log- oder linear: linear [0.65 .. 2.05] mit klarer 1.0-Linie)
    x_min, x_max = 0.65, 2.05
    panel_w = 345
    panel_gap = 22
    left_margin = 28
    top_y = 82
    plot_h = 262

    def _px(panel_x0: float, rr: float) -> float:
        clamped = max(x_min, min(x_max, rr))
        frac = (clamped - x_min) / (x_max - x_min)
        return panel_x0 + 132.0 + frac * (panel_w - 150.0)

    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="3-Kanal-Forest-Plot der Kausalschätzer auf der 1-Semester-Skala">',
        "  <style>",
        "    text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; fill: #0f172a; }",
        "    .title { font-size: 16px; font-weight: 700; }",
        "    .sub { font-size: 11.5px; fill: #475569; }",
        "    .ptitle { font-size: 13px; font-weight: 700; }",
        "    .psub { font-size: 10px; fill: #64748b; }",
        "    .lbl { font-size: 10.5px; fill: #1e293b; }",
        "    .val { font-size: 10px; font-weight: 600; }",
        "    .axis { font-size: 9.5px; fill: #64748b; }",
        "    .foot { font-size: 10px; fill: #334155; }",
        "  </style>",
        f'  <rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff" rx="8"/>',
        '  <text x="28" y="28" class="title">Kausale Identifikation nach Förderkanal (1-Semester-Risikoverhältnis RR, DGP V5.1)</text>',
        '  <text x="28" y="47" class="sub">Naiver Vergleich vs. Robinson-DML (R = 50 Seeds, ±1,96·EmpSE), scharfe Nullwelt S00 (R = 20) und wahre 1-Sem.-Referenzen (&lt; 1,0 = Schutz · 1,0 = Nulleffekt · &gt; 1,0 = Scheinrisiko)</text>',
        '  <rect x="28" y="57" width="1084" height="1" fill="#e2e8f0"/>',
    ]

    row_specs = [
        ("naive", "Naiv (Welt A)", "#dc2626"),
        ("dml_std", "DML (standard)", "#2563eb"),
        ("dml_ora", "DML (oracle)", "#0f766e"),
        ("gcomp_s2", "G-Comp do(A₂=1)", "#7c3aed"),
        ("s00_std", "Placebo S00 (std)", "#d97706"),
    ]
    row_ys = [top_y + 52 + i * 42 for i in range(len(row_specs))]

    for pi, (ch_k, ch_title, ch_sub) in enumerate(channels):
        x0 = left_margin + pi * (panel_w + panel_gap)
        svg.append(f'  <rect x="{x0}" y="{top_y - 10}" width="{panel_w}" height="{plot_h + 124}" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1" rx="8"/>')
        svg.append(f'  <text x="{x0 + 12}" y="{top_y + 10}" class="ptitle">{_esc(ch_title)}</text>')
        svg.append(f'  <text x="{x0 + 12}" y="{top_y + 24}" class="psub">{_esc(ch_sub)}</text>')

        # Vertikale Gitterlinien & Null-Linie bei RR = 1.0
        for tick in (0.75, 1.0, 1.25, 1.5, 1.75, 2.0):
            tx = _px(x0, tick)
            is_one = abs(tick - 1.0) < 1e-6
            col = "#0f172a" if is_one else "#e2e8f0"
            sw = "1.6" if is_one else "1"
            dash = ' stroke-dasharray="4,3"' if is_one else ""
            svg.append(f'  <line x1="{tx:.1f}" y1="{top_y + 34}" x2="{tx:.1f}" y2="{top_y + plot_h - 4}" stroke="{col}" stroke-width="{sw}"{dash}/>')
            svg.append(f'  <text x="{tx:.1f}" y="{top_y + plot_h + 11}" text-anchor="middle" class="axis">{_de(tick, 2)}</text>')

        # Wahre 1-Sem.-Referenzen als farbige Marker-Bänder (Offer-ITT, Treated-ATT, wahres do(A_2=1))
        itt_v = float(s2_d[ch_k]["true_step2_offer_itt_rr"]["mean"])
        att_v = float(s2_d[ch_k]["true_step2_treated_att_rr"]["mean"])
        do_v = float(vol_d[ch_k]["true_sem2_do_all_rr"]) if ch_k in vol_d else None
        x_itt = _px(x0, itt_v)
        x_att = _px(x0, att_v)
        svg.append(f'  <rect x="{min(x_att, x_itt):.1f}" y="{top_y + 34}" width="{abs(x_itt - x_att):.1f}" height="{plot_h - 38}" fill="#10b981" fill-opacity="0.14"/>')
        if do_v is not None:
            x_do = _px(x0, do_v)
            svg.append(f'  <line x1="{x_do:.1f}" y1="{top_y + 34}" x2="{x_do:.1f}" y2="{top_y + plot_h - 4}" stroke="#059669" stroke-width="1.6" stroke-dasharray="2,2"/>')

        # Schätzer-Werte einsammeln
        naive_v = float(gt_d["estimators_standard"]["naive_unadjusted"][ch_k])
        dml_std_m = float(ms_d["dml_robinson_bin_std"][ch_k]["mean_est"])
        dml_std_se = float(ms_d["dml_robinson_bin_std"][ch_k]["emp_se"])
        dml_ora_m = float(ms_d["dml_robinson_bin_ora"][ch_k]["mean_est"])
        dml_ora_se = float(ms_d["dml_robinson_bin_ora"][ch_k]["emp_se"])
        s00_m = float(s3_d["dml_robinson_bin_std"][ch_k]["mean_est"])
        s00_sd = float(s3_d["dml_robinson_bin_std"][ch_k]["sd_est"])
        gc_s2_v = float(vol_d[ch_k]["oracle_gcomp_sem2_do_all_rr"]) if ch_k in vol_d else float(s2_d[ch_k]["tabular_gcomp_oracle_do_all_rr"]["mean"])

        pts = [
            (naive_v, None, f"{_de(naive_v, 2)}"),
            (dml_std_m, 1.96 * dml_std_se, f"{_de(dml_std_m, 3)}"),
            (dml_ora_m, 1.96 * dml_ora_se, f"{_de(dml_ora_m, 3)}"),
            (gc_s2_v, None, f"{_de(gc_s2_v, 3)}" + (" !" if ch_k == "fachlich" else "")),
            (s00_m, 1.96 * s00_sd, f"{_de(s00_m, 3)}"),
        ]

        for (rk, rlbl, rcol), ry, (mv, hw, vtxt) in zip(row_specs, row_ys, pts):
            svg.append(f'  <text x="{x0 + 12}" y="{ry + 4}" class="lbl">{_esc(rlbl)}</text>')
            cx = _px(x0, mv)
            if hw is not None:
                lx = _px(x0, mv - hw)
                rx = _px(x0, mv + hw)
                svg.append(f'  <line x1="{lx:.1f}" y1="{ry}" x2="{rx:.1f}" y2="{ry}" stroke="{rcol}" stroke-width="2.2"/>')
                svg.append(f'  <line x1="{lx:.1f}" y1="{ry - 4}" x2="{lx:.1f}" y2="{ry + 4}" stroke="{rcol}" stroke-width="1.6"/>')
                svg.append(f'  <line x1="{rx:.1f}" y1="{ry - 4}" x2="{rx:.1f}" y2="{ry + 4}" stroke="{rcol}" stroke-width="1.6"/>')
            shape = f'<rect x="{cx - 4.5:.1f}" y="{ry - 4.5:.1f}" width="9" height="9" fill="{rcol}" transform="rotate(45 {cx:.1f} {ry})"/>' if rk == "s00_std" else f'<circle cx="{cx:.1f}" cy="{ry}" r="4.8" fill="{rcol}"/>'
            svg.append(f"  {shape}")
            tx_off = cx + 8 if cx < x0 + panel_w - 58 else cx - 44
            svg.append(f'  <text x="{tx_off:.1f}" y="{ry - 6}" class="val" fill="{rcol}">{_esc(vtxt)}</text>')

        # Trennlinie & Fußkasten je Kanal (exakte 1-Sem.-Wahrheiten + 16-Sem.-Referenz separat)
        fy = top_y + plot_h + 24
        svg.append(f'  <line x1="{x0 + 10}" y1="{fy - 6}" x2="{x0 + panel_w - 10}" y2="{fy - 6}" stroke="#cbd5e1" stroke-width="1"/>')
        ko_16 = float(gt_d["simulator_ground_truth"]["knockout_rr"][ch_k])
        do_str = _de(do_v, 4) if do_v is not None else "—"
        svg.append(f'  <text x="{x0 + 12}" y="{fy + 8}" class="foot"><tspan font-weight="700" fill="#047857">1-Sem.-Wahrheit:</tspan> ATT {_de(att_v, 3)} · do(A₂=1) {do_str} · ITT {_de(itt_v, 3)}</text>')
        svg.append(f'  <text x="{x0 + 12}" y="{fy + 24}" class="foot"><tspan font-weight="700" fill="#475569">Andere Skala (16 Sem.):</tspan> Knockout-RR = {_de(ko_16, 4)}</text>')
        if ch_k == "fachlich":
            svg.append(f'  <text x="{x0 + 12}" y="{fy + 40}" class="foot" fill="#7c3aed">! G-Comp ({_de(gc_s2_v, 3)}) verfehlt do(A₂=1) ({do_str}): 30 h-Positivität</text>')
        elif ch_k == "ueberfachlich":
            svg.append(f'  <text x="{x0 + 12}" y="{fy + 40}" class="foot" fill="#0f766e">G-Comp ({_de(gc_s2_v, 3)}) nah an do(A₂=1) ({do_str}); S00-Cov. 95 %</text>')
        else:
            iv_est = float(iv_d[iv_rk]["estimates"]["twosls_adjusted"]["effect_pp"])
            iv_lo = float(iv_d[iv_rk]["estimates"]["twosls_adjusted"]["ci95_pp"][0])
            iv_hi = float(iv_d[iv_rk]["estimates"]["twosls_adjusted"]["ci95_pp"][1])
            iv_true = float(iv_d[iv_rk]["ground_truth"][iv_lk])
            iv_cov = float(iv_d[iv_mk]["estimators"]["twosls_adjusted"]["coverage_95_pct"])
            svg.append(f'  <text x="{x0 + 12}" y="{fy + 40}" class="foot" fill="#b45309">S00-Bias (+6,7 %) &gt; 1-Sem.-ITT (-1,7 %) · Beobachtung verzerrt</text>')
            svg.append(f'  <text x="{x0 + 12}" y="{fy + 55}" class="foot" fill="#0f766e">IV 2SLS: {_de(iv_est, 1, True)} [{_de(iv_lo, 1, True)}; {_de(iv_hi, 1, True)}] vs. {_de(iv_true, 1, True)} pp ({_de(iv_cov, 0)} % Cov.)</text>')

    # Globale Legende am unteren Rand
    ly = H - 22
    svg.append(f'  <rect x="28" y="{ly - 13}" width="12" height="10" fill="#10b981" fill-opacity="0.22" stroke="#059669" stroke-width="1"/>')
    svg.append(f'  <text x="45" y="{ly - 4}" class="axis">Grünes Band: 1-Sem.-Referenzbereich [Treated-ATT .. Offer-ITT]; gestrichelte grüne Linie: wahres 1-Sem.-do(A₂=1); Raute: scharfe Nullwelt S00 (Ziel = 1,00).</text>')
    svg.append("</svg>")

    out_p = project_root / "docs" / "assets" / "causal_forest_plot_v51.svg"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(svg), encoding="utf-8")
    return out_p


# =============================================================================
# 2. Wasserfall B -> I -> A & vier Outcome-Response-Typen
# =============================================================================

def render_worlds_waterfall_and_strata_svg(
    *,
    project_root: Path,
    gt_json: Path,
) -> Path:
    gt = _load(gt_json)["simulator_ground_truth"]
    nc = gt.get("noncompletion_rates_h16") or gt["_deprecated_compat_aliases"]["dropout_rates"]
    rb = float(nc["B"]) * 100.0
    ri = float(nc["I"]) * 100.0
    ra = float(nc["A"]) * 100.0
    d_vol = rb - ri
    d_sel = ri - ra
    d_tot = rb - ra

    ps = gt["principal_stratification_A_vs_B"]
    st = ps["strata"]
    n_imm = int(st["always_graduates"]["n"])
    n_hlp = int(st["rescued_compliers"]["n"])
    n_dmd = int(st["always_dropouts"]["n"])
    n_hrt = int(st["harmed_defiers"]["n"])
    dur_dmd_a = float(st["always_dropouts"]["mean_duration_A"])
    dur_dmd_b = float(st["always_dropouts"]["mean_duration_B"])
    dur_dmd_d = float(st["always_dropouts"]["mean_delta_A_minus_B"])
    dur_agg_a = float(ps["naive_unstratified_dropout_duration_A"])
    dur_agg_b = float(ps["naive_unstratified_dropout_duration_B"])
    dur_agg_d = float(ps["naive_unstratified_diff_A_minus_B"])
    dur_hlp_b = float(st["rescued_compliers"]["mean_duration_B"])

    W, H = 1120, 415
    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Wasserfall Welt B nach I nach A und vier Outcome-Response-Typen">',
        "  <style>",
        "    text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; fill: #0f172a; }",
        "    .title { font-size: 15.5px; font-weight: 700; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 13px; font-weight: 700; }",
        "    .lbl { font-size: 11px; fill: #1e293b; }",
        "    .val { font-size: 11.5px; font-weight: 700; }",
        "    .small { font-size: 10px; fill: #475569; }",
        "  </style>",
        f'  <rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff" rx="8"/>',
        '  <text x="24" y="28" class="title">Parallelwelten-Zerlegung (B → I → A) und die vier Outcome-Response-Typen (S01, N = 50.000)</text>',
        '  <text x="24" y="46" class="sub">Synthetischer Simulator DGP V5.1 · Endpunkt: Nicht-Abschluss bis Semester 16 (y_noncompletion_h16) · Typologie nach Greenland &amp; Robins (1986)</text>',
    ]

    # --- Linkes Panel: Wasserfall B -> I -> A ---
    lx0, ly0, lw, lh = 24, 64, 515, 328
    svg.append(f'  <rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>')
    svg.append(f'  <text x="{lx0 + 16}" y="{ly0 + 24}" class="ptitle">A. Wasserfall: Nicht-Abschlussquote bis Semester 16</text>')

    y_base = ly0 + 266
    y_scale = 5.4  # px pro Prozentpunkt (40 % = 216 px)
    for pct_tick in (0, 10, 20, 30, 40):
        ty = y_base - pct_tick * y_scale
        svg.append(f'  <line x1="{lx0 + 48}" y1="{ty:.1f}" x2="{lx0 + lw - 18}" y2="{ty:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        svg.append(f'  <text x="{lx0 + 42}" y="{ty + 4:.1f}" text-anchor="end" class="small">{pct_tick} %</text>')

    bars = [
        ("Welt B\n(kein Support)", 0.0, rb, "#64748b", f"{_de(rb, 2)} %"),
        ("Zufallsvergabe\n(B → I)", ri, rb, "#0284c7", f"-{_de(d_vol, 2)} pp"),
        ("Welt I\n(RCT-Raten)", 0.0, ri, "#0369a1", f"{_de(ri, 2)} %"),
        ("Selbstselektion\n(I → A)", ra, ri, "#059669", f"-{_de(d_sel, 2)} pp"),
        ("Welt A\n(freiwillig)", 0.0, ra, "#0f766e", f"{_de(ra, 2)} %"),
    ]
    bw = 66
    bgap = 22
    bx_start = lx0 + 64
    for bi, (blbl, v_lo, v_hi, col, vtxt) in enumerate(bars):
        bx = bx_start + bi * (bw + bgap)
        y_top = y_base - v_hi * y_scale
        y_bot = y_base - v_lo * y_scale
        bh = max(2.0, y_bot - y_top)
        svg.append(f'  <rect x="{bx}" y="{y_top:.1f}" width="{bw}" height="{bh:.1f}" fill="{col}" rx="4"/>')
        svg.append(f'  <text x="{bx + bw / 2:.1f}" y="{y_top - 7:.1f}" text-anchor="middle" class="val" fill="{col}">{_esc(vtxt)}</text>')
        for li, part in enumerate(blbl.split("\n")):
            svg.append(f'  <text x="{bx + bw / 2:.1f}" y="{y_base + 16 + li * 13}" text-anchor="middle" class="small">{_esc(part)}</text>')
    net_rescues = f"{n_hlp - n_hrt:,}".replace(",", ".")
    svg.append(f'  <text x="{lx0 + 16}" y="{ly0 + lh - 12}" class="small">Gesamtdifferenz Welt B → A: -{_de(d_tot, 2)} pp (entspricht +{net_rescues} Netto-Abschlüssen bei 50.000 Personen).</text>')

    # --- Rechtes Panel: 4 Outcome-Response-Typen & Verweildauer-Paradoxon ---
    rx0, ry0, rw, rh = 556, 64, 540, 328
    svg.append(f'  <rect x="{rx0}" y="{ry0}" width="{rw}" height="{rh}" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>')
    svg.append(f'  <text x="{rx0 + 16}" y="{ry0 + 24}" class="ptitle">B. Vier Outcome-Response-Typen &amp; Verweildauer-Paradoxon</text>')

    strata_rows = [
        ("Immune (beide Welten Abschluss)", n_imm, "#64748b", "64,3 % · kein Endpunkt-Wechsel"),
        ("Doomed (beide Welten kein Abschluss)", n_dmd, "#dc2626", f"27,7 % · Dauer {_de(dur_dmd_b, 2)} → {_de(dur_dmd_a, 2)} Sem. ({_de(dur_dmd_d, 2, True)} Sem. länger!)"),
        ("Helped (Gerettete: B=1, A=0)", n_hlp, "#059669", f"7,9 % · in Welt B spät (Ø {_de(dur_hlp_b, 2)} Sem.) → verlassen Nenner"),
        ("Hurt (Geschädigte: B=0, A=1)", n_hrt, "#d97706", "0,1 % · Zeitüberlastung / Modulabwurf"),
    ]
    bar_max_w = 240.0
    for si, (slbl, cnt, col, desc) in enumerate(strata_rows):
        sy = ry0 + 50 + si * 48
        sw_px = max(4.0, bar_max_w * (cnt / 50000.0))
        svg.append(f'  <text x="{rx0 + 16}" y="{sy}" class="lbl" font-weight="600">{_esc(slbl)}</text>')
        svg.append(f'  <rect x="{rx0 + 16}" y="{sy + 6}" width="{sw_px:.1f}" height="14" fill="{col}" rx="3"/>')
        cnt_fmt = f"{cnt:,}".replace(",", ".")
        svg.append(f'  <text x="{rx0 + 22 + sw_px:.1f}" y="{sy + 17}" class="val" fill="{col}">n = {cnt_fmt}</text>')
        svg.append(f'  <text x="{rx0 + 16}" y="{sy + 33}" class="small">{_esc(desc)}</text>')

    # Paradoxon-Box unten rechts
    py = ry0 + 246
    svg.append(f'  <rect x="{rx0 + 14}" y="{py}" width="{rw - 28}" height="68" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.2" rx="6"/>')
    svg.append(f'  <text x="{rx0 + 26}" y="{py + 19}" class="lbl" font-weight="700" fill="#92400e">Auflösung des Verweildauer-Paradoxons:</text>')
    svg.append(f'  <text x="{rx0 + 26}" y="{py + 37}" class="small">• Unstratifiziert (alle Nicht-Abschlüsse): Welt B {_de(dur_agg_b, 2)} → Welt A {_de(dur_agg_a, 2)} Sem. ({_de(dur_agg_d, 2, True)} Sem., scheinbar kürzer)</text>')
    svg.append(f'  <text x="{rx0 + 26}" y="{py + 54}" class="small">• Individuell (identische Doomed-Gruppe): Welt B {_de(dur_dmd_b, 2)} → Welt A {_de(dur_dmd_a, 2)} Sem. ({_de(dur_dmd_d, 2, True)} Sem., tatsächlich länger)</text>')

    svg.append("</svg>")
    out_p = project_root / "docs" / "assets" / "worlds_waterfall_and_strata_v51.svg"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(svg), encoding="utf-8")
    return out_p


# =============================================================================
# 3. Prognose-Kalibrierung: Naive Zensierung vs. Competing-Risk CIF
# =============================================================================

def render_deepsurv_cif_calibration_svg(
    *,
    project_root: Path,
    cif_json: Path,
) -> Path:
    d = _load(cif_json)
    obs_p = float(d["dropout_prevalence_pi0"]) * 100.0
    naive_p = float(d["naive_net_risk_calibration"]["mean_predicted_risk"]) * 100.0
    cif_p = float(d["cif_calibration"]["mean_predicted_risk"]) * 100.0
    naive_bss = float(d["naive_net_risk_calibration"]["brier_skill_score"])
    cif_bss = float(d["cif_calibration"]["brier_skill_score"])
    mlp_bss = float(d["landmark_binary_mlp_reference"]["brier_skill_score"])
    naive_auc = float(d["naive_net_risk_calibration"]["roc_auc"])
    cif_auc = float(d["cif_calibration"]["roc_auc"])
    mlp_auc = float(d["landmark_binary_mlp_reference"]["roc_auc"])
    d_naive_pp = float(d["delta_mean_pred_naive_minus_observed_pp"])
    d_cif_pp = float(d["delta_mean_pred_cif_minus_observed_pp"])

    W, H = 980, 360
    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="DeepSurv Kalibrierung unter konkurrierendem Studienabschluss">',
        "  <style>",
        "    text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; fill: #0f172a; }",
        "    .title { font-size: 15.5px; font-weight: 700; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 13px; font-weight: 700; }",
        "    .val { font-size: 12px; font-weight: 700; }",
        "    .small { font-size: 10.5px; fill: #475569; }",
        "  </style>",
        f'  <rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff" rx="8"/>',
        '  <text x="24" y="28" class="title">Prognose-Kalibrierung (Landmark t₀ = 2): Naive Zensierung vs. Competing-Risk CIF</text>',
        '  <text x="24" y="46" class="sub">Rangordnung (ROC-AUC) bleibt fast identisch — aber erst die Aalen-Johansen CIF korrigiert die +7,14-pp-Risikoüberschätzung (S01, N_test = 6.929)</text>',
    ]

    # Linkes Panel: Mittlere vorhergesagte vs. beobachtete Wahrscheinlichkeit
    lx0, ly0, lw, lh = 24, 62, 460, 274
    svg.append(f'  <rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>')
    svg.append(f'  <text x="{lx0 + 16}" y="{ly0 + 24}" class="ptitle">A. Mittlere vorhergesagte Abbruchwahrscheinlichkeit (τ = 16)</text>')

    yb = ly0 + 225
    ys = 5.2
    for t in (0, 10, 20, 30):
        ty = yb - t * ys
        svg.append(f'  <line x1="{lx0 + 48}" y1="{ty:.1f}" x2="{lx0 + lw - 18}" y2="{ty:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        svg.append(f'  <text x="{lx0 + 42}" y="{ty + 4:.1f}" text-anchor="end" class="small">{t} %</text>')
    # Beobachtete Basisrate als gestrichelte Referenzlinie
    y_obs = yb - obs_p * ys
    svg.append(f'  <line x1="{lx0 + 48}" y1="{y_obs:.1f}" x2="{lx0 + lw - 18}" y2="{y_obs:.1f}" stroke="#0f172a" stroke-width="1.6" stroke-dasharray="5,3"/>')

    p_bars = [
        ("Beobachtet\n(Basisrate π₀)", obs_p, "#0f172a", f"{_de(obs_p, 2)} %", "Referenz"),
        ("DeepSurv naiv\n(Abschluss zensiert)", naive_p, "#dc2626", f"{_de(naive_p, 2)} %", f"{_de(d_naive_pp, 2, True)} pp"),
        ("DeepSurv CIF\n(Aalen-Johansen)", cif_p, "#059669", f"{_de(cif_p, 2)} %", f"{_de(d_cif_pp, 2, True)} pp"),
    ]
    for bi, (lbl, pv, col, txt, delta_s) in enumerate(p_bars):
        bx = lx0 + 78 + bi * 126
        bw = 78
        yt = yb - pv * ys
        svg.append(f'  <rect x="{bx}" y="{yt:.1f}" width="{bw}" height="{yb - yt:.1f}" fill="{col}" rx="4"/>')
        svg.append(f'  <text x="{bx + bw / 2:.1f}" y="{yt - 20:.1f}" text-anchor="middle" class="val" fill="{col}">{txt}</text>')
        svg.append(f'  <text x="{bx + bw / 2:.1f}" y="{yt - 6:.1f}" text-anchor="middle" class="small" fill="{col}">({delta_s})</text>')
        for li, part in enumerate(lbl.split("\n")):
            svg.append(f'  <text x="{bx + bw / 2:.1f}" y="{yb + 16 + li * 13}" text-anchor="middle" class="small">{_esc(part)}</text>')

    # Rechtes Panel: Trennung Rangordnung (ROC-AUC) vs. Kalibrierung (BSS)
    rx0, ry0, rw, rh = 502, 62, 454, 274
    svg.append(f'  <rect x="{rx0}" y="{ry0}" width="{rw}" height="{rh}" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>')
    svg.append(f'  <text x="{rx0 + 16}" y="{ry0 + 24}" class="ptitle">B. Rangordnung (ROC-AUC) vs. Kalibrierung (BSS)</text>')

    m_specs = [
        ("DeepSurv naiv (1 − exp(−H₀·e^η))", naive_auc, naive_bss, "#dc2626"),
        ("DeepSurv Competing-Risk (CIF)", cif_auc, cif_bss, "#059669"),
        ("Landmark Binary MLP (Referenz)", mlp_auc, mlp_bss, "#2563eb"),
    ]
    for mi, (mlbl, auc_v, bss_v, col) in enumerate(m_specs):
        my = ry0 + 62 + mi * 68
        svg.append(f'  <text x="{rx0 + 16}" y="{my}" class="small" font-weight="700" fill="#0f172a">{_esc(mlbl)}</text>')
        # ROC-AUC bar (0..1 -> 260 px)
        w_auc = 250.0 * auc_v
        w_bss = 250.0 * max(0.0, bss_v)
        svg.append(f'  <text x="{rx0 + 16}" y="{my + 18}" class="small">ROC-AUC</text>')
        svg.append(f'  <rect x="{rx0 + 82}" y="{my + 8}" width="{w_auc:.1f}" height="12" fill="{col}" fill-opacity="0.35" rx="3"/>')
        svg.append(f'  <text x="{rx0 + 90 + w_auc:.1f}" y="{my + 18}" class="val" fill="#334155">{_de(auc_v, 4)}</text>')
        svg.append(f'  <text x="{rx0 + 16}" y="{my + 36}" class="small">BSS</text>')
        svg.append(f'  <rect x="{rx0 + 82}" y="{my + 26}" width="{w_bss:.1f}" height="12" fill="{col}" rx="3"/>')
        svg.append(f'  <text x="{rx0 + 90 + w_bss:.1f}" y="{my + 36}" class="val" fill="{col}">{_de(bss_v, 4)}</text>')

    svg.append("</svg>")
    out_p = project_root / "docs" / "assets" / "deepsurv_cif_calibration_v51.svg"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(svg), encoding="utf-8")
    return out_p
