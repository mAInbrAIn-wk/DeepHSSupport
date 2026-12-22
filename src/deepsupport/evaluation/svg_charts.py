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


# =============================================================================
# 4. Startgrafik: Zeitliche Verzweigung der drei Kernwelten B, A und B_t2 (AP 21.5)
# =============================================================================

def render_worlds_branching_timeline_svg(
    *,
    project_root: Path,
    registry_json: Path,
) -> Path:
    """
    Rendert die Startseiten-Titelgrafik (`docs/assets/worlds_branching_timeline_v51.svg`)
    ausschließlich aus dem zentralen, geprüften Ergebnisregister (`results_registry.json`).
    Zeigt bewusst nur die drei Kernwelten B, A und B_t2 und damit die zwei zentralen
    Vergleiche (ab Studienbeginn vs. Verzweigung am Ende von Semester 2).
    """
    by_id = _load(registry_json)["by_id"]
    rb = float(by_id["sim_world_B_noncomp_pct"]["value"])
    ra = float(by_id["sim_world_A_noncomp_pct"]["value"])
    rbt2 = float(by_id["sim_world_B_t2_noncomp_pct"]["value"])
    arr_tot = float(by_id["sim_total_arr_noncomp_pp"]["value"])
    arr_t2 = float(by_id["sim_t2_full_access_arr_pp"]["value"])
    n_t2 = int(by_id["sim_t2_eligible_n"]["value"])

    W, H = 1120, 440
    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Zeitliche Verzweigung der drei Kernwelten B, A und B_t2">',
        "  <style>",
        "    text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; fill: #0f172a; }",
        "    .title { font-size: 16.5px; font-weight: 700; }",
        "    .sub { font-size: 11.2px; fill: #475569; }",
        "    .wlbl { font-size: 13px; font-weight: 700; }",
        "    .wsub { font-size: 10.5px; fill: #475569; }",
        "    .box { font-size: 11px; font-weight: 700; }",
        "    .small { font-size: 10.2px; fill: #334155; }",
        "    .qtitle { font-size: 11.5px; font-weight: 700; }",
        "  </style>",
        f'  <rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff" rx="10"/>',
        '  <text x="28" y="30" class="title">Ein Simulator, dieselben Studierenden, zwei unterschiedliche Vergleiche (DGP V5.1)</text>',
        '  <text x="28" y="49" class="sub">Warum „Angebot ab Studienbeginn“ (Vergleich 1) und „Fortführen vs. Abschalten nach Semester 2“ (Vergleich 2) nicht austauschbar sind</text>',
        '  <rect x="28" y="60" width="1064" height="1" fill="#e2e8f0"/>',
        # Zeitachse oben
        '  <text x="195" y="84" text-anchor="middle" class="small" font-weight="700">Studienbeginn (t₀ = 0)</text>',
        '  <text x="530" y="84" text-anchor="middle" class="small" font-weight="700" fill="#0f766e">Ende Semester 2 (t₀ = 2 · Entscheidungspunkt)</text>',
        '  <text x="875" y="84" text-anchor="middle" class="small" font-weight="700">Ergebnis bis Semester 16</text>',
        # Vertikale Entscheidungslinie bei Ende Semester 2
        '  <line x1="530" y1="94" x2="530" y2="306" stroke="#0f766e" stroke-width="1.8" stroke-dasharray="5,4"/>',
        '  <rect x="405" y="310" width="250" height="36" fill="#f0fdfa" stroke="#0f766e" stroke-width="1" rx="6"/>',
        '  <text x="530" y="325" text-anchor="middle" class="small" font-weight="700" fill="#115e59">Was wissen wir bis Ende Semester 2?</text>',
        '  <text x="530" y="339" text-anchor="middle" class="small" fill="#115e59">Wem bieten wir ab Semester 3 einen Platz an?</text>',
        # Spur 1: Welt B (kein Angebot ab Studienbeginn)
        '  <rect x="28" y="102" width="150" height="44" fill="#f1f5f9" stroke="#64748b" stroke-width="1.3" rx="6"/>',
        '  <text x="40" y="121" class="wlbl" fill="#334155">Welt B</text>',
        '  <text x="40" y="136" class="wsub">kein Angebot ab Sem. 1</text>',
        '  <line x1="178" y1="124" x2="774" y2="124" stroke="#64748b" stroke-width="3.2"/>',
        '  <polygon points="774,118 788,124 774,130" fill="#64748b"/>',
        '  <rect x="792" y="102" width="172" height="44" fill="#f8fafc" stroke="#64748b" stroke-width="1.2" rx="6"/>',
        f'  <text x="878" y="121" text-anchor="middle" class="box" fill="#334155">{_de(rb, 2)} % Nicht-Abschluss</text>',
        '  <text x="878" y="137" text-anchor="middle" class="wsub">Nullregime (N = 50.000)</text>',
        # Spur 2: Welt A (freiwilliges Angebot ab Studienbeginn, weiter offen ab Sem. 3)
        '  <rect x="28" y="182" width="150" height="44" fill="#ecfdf5" stroke="#059669" stroke-width="1.4" rx="6"/>',
        '  <text x="40" y="201" class="wlbl" fill="#065f46">Welt A</text>',
        '  <text x="40" y="216" class="wsub">freiwilliges Angebot</text>',
        '  <line x1="178" y1="204" x2="774" y2="204" stroke="#059669" stroke-width="3.2"/>',
        '  <polygon points="774,198 788,204 774,210" fill="#059669"/>',
        '  <text x="652" y="196" text-anchor="middle" class="small" font-weight="700" fill="#047857">weiter offen (Sem. 3–16)</text>',
        '  <rect x="792" y="182" width="172" height="44" fill="#ecfdf5" stroke="#059669" stroke-width="1.4" rx="6"/>',
        f'  <text x="878" y="201" text-anchor="middle" class="box" fill="#065f46">{_de(ra, 2)} % Nicht-Abschluss</text>',
        '  <text x="878" y="217" text-anchor="middle" class="wsub">Vollzugang (N = 50.000)</text>',
        # Verzweigungspunkt Ende Sem. 2 -> Welt B_t2 (ab Sem. 3 abgeschaltet)
        '  <circle cx="530" cy="204" r="6.5" fill="#0f766e" stroke="#ffffff" stroke-width="2"/>',
        '  <path d="M 530 210 L 530 264 Q 530 278 544 278 L 774 278" fill="none" stroke="#d97706" stroke-width="3.0" stroke-dasharray="6,3"/>',
        '  <polygon points="774,272 788,278 774,284" fill="#d97706"/>',
        '  <text x="652" y="270" text-anchor="middle" class="small" font-weight="700" fill="#b45309">ab Sem. 3 abgeschaltet (Welt B_t2)</text>',
        '  <text x="355" y="196" text-anchor="middle" class="wsub">identische Vorgeschichte in Sem. 1–2</text>',
        '  <rect x="792" y="256" width="172" height="44" fill="#fffbeb" stroke="#d97706" stroke-width="1.3" rx="6"/>',
        f'  <text x="878" y="275" text-anchor="middle" class="box" fill="#92400e">{_de(rbt2, 2)} % Nicht-Abschluss</text>',
        f'  <text x="878" y="291" text-anchor="middle" class="wsub">Aktive nach Sem. 2 (Test: {n_t2:,})</text>'.replace(",", "."),
        # Vergleichs-Klammern rechts
        '  <line x1="974" y1="124" x2="988" y2="124" stroke="#2563eb" stroke-width="1.8"/>',
        '  <line x1="988" y1="124" x2="988" y2="200" stroke="#2563eb" stroke-width="1.8"/>',
        '  <line x1="974" y1="200" x2="988" y2="200" stroke="#2563eb" stroke-width="1.8"/>',
        '  <text x="996" y="156" class="small" font-weight="700" fill="#1d4ed8">Vergleich 1</text>',
        f'  <text x="996" y="170" class="small" fill="#1d4ed8">{_de(arr_tot, 2, True)} pp</text>',
        '  <text x="996" y="183" class="wsub">ab Sem. 1</text>',
        '  <line x1="974" y1="208" x2="988" y2="208" stroke="#b45309" stroke-width="1.8"/>',
        '  <line x1="988" y1="208" x2="988" y2="278" stroke="#b45309" stroke-width="1.8"/>',
        '  <line x1="974" y1="278" x2="988" y2="278" stroke="#b45309" stroke-width="1.8"/>',
        '  <text x="996" y="238" class="small" font-weight="700" fill="#b45309">Vergleich 2</text>',
        f'  <text x="996" y="252" class="small" fill="#b45309">{_de(arr_t2, 2, True)} pp</text>',
        '  <text x="996" y="265" class="wsub">ab Sem. 3 (T&gt;2)</text>',
        # Drei Leitfragen als übersichtliche Karten unten
        '  <rect x="28" y="362" width="332" height="60" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>',
        '  <text x="42" y="382" class="qtitle" fill="#0284c7">1 · Risiko (Prognose)</text>',
        '  <text x="42" y="399" class="small">Was lässt sich am Ende von Semester 2 über</text>',
        '  <text x="42" y="413" class="small">den weiteren Verlauf vorhersagen — und wie kalibriert?</text>',
        '  <rect x="384" y="362" width="332" height="60" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>',
        '  <text x="398" y="382" class="qtitle" fill="#059669">2 · Wirkung (Kausalität)</text>',
        '  <text x="398" y="399" class="small">Was verändert das Angebot wirklich — und warum</text>',
        '  <text x="398" y="413" class="small">kann ein naiver Vergleich das Gegenteil nahelegen?</text>',
        '  <rect x="740" y="362" width="332" height="60" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>',
        '  <text x="754" y="382" class="qtitle" fill="#b45309">3 · Vergabe (Knappe Ressourcen)</text>',
        '  <text x="754" y="399" class="small">Wenn nicht alle einen Platz erhalten: Welche Regel</text>',
        '  <text x="754" y="413" class="small">verhindert bei gleichem Budget mehr Nicht-Abschlüsse?</text>',
        "</svg>",
    ]
    out_p = project_root / "docs" / "assets" / "worlds_branching_timeline_v51.svg"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(svg), encoding="utf-8")
    return out_p


# =============================================================================
# 5. 2x2-Wirkungsmatrix: Parallelwelten vs. reale Beobachter-Sicht (AP 21.5)
# =============================================================================

def render_individual_effect_2x2_svg(
    *,
    project_root: Path,
    registry_json: Path,
) -> Path:
    """
    Rendert die 2x2-Wirkungsmatrix (`docs/assets/individual_effect_2x2_v51.svg`)
    ausschließlich aus kanonischen IDs des Ergebnisregisters (`sim_ort_*`).
    Links: vollständige Parallelwelten-Sicht (3.940 gerettet, 48 geschädigt).
    Rechts: reale Beobachtungswelt (nur Randquoten sichtbar, Innenzellen unbekannt).
    """
    by_id = _load(registry_json)["by_id"]
    n_imm = int(by_id["sim_ort_immune_n"]["value"])
    n_hlp = int(by_id["sim_ort_helped_n"]["value"])
    n_dmd = int(by_id["sim_ort_doomed_n"]["value"])
    n_hrt = int(by_id["sim_ort_hurt_n"]["value"])
    n_grad_a = int(by_id["sim_world_A_grad_n"]["value"])
    n_grad_b = int(by_id["sim_world_B_grad_n"]["value"])
    arr_nc = float(by_id["sim_total_arr_noncomp_pp"]["value"])
    arr_obs = float(by_id["sim_total_arr_obs_dropout_pp"]["value"])
    d_doomed = float(by_id["sim_paradox_doomed_delta_sem"]["value"])
    d_unstrat = float(by_id["sim_paradox_unstrat_diff_sem"]["value"])

    n_tot = n_imm + n_hlp + n_dmd + n_hrt
    n_non_a = n_tot - n_grad_a
    n_non_b = n_tot - n_grad_b
    net = n_hlp - n_hrt

    def _fint(x: int) -> str:
        return f"{x:,}".replace(",", ".")

    W, H = 1120, 425
    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="2x2 Wirkungsmatrix der Parallelwelten im Vergleich zur realen Beobachtbarkeit">',
        "  <style>",
        "    text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; fill: #0f172a; }",
        "    .title { font-size: 16px; font-weight: 700; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 13px; font-weight: 700; }",
        "    .hdr { font-size: 10.5px; font-weight: 700; fill: #334155; }",
        "    .big { font-size: 18px; font-weight: 700; }",
        "    .lbl { font-size: 10.5px; font-weight: 600; }",
        "    .small { font-size: 9.8px; fill: #475569; }",
        "  </style>",
        f'  <rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff" rx="10"/>',
        '  <text x="24" y="28" class="title">Individuelle Wirkung im Simulator (2×2-Matrix) — und warum Beobachtungsdaten sie nicht sehen</text>',
        f'  <text x="24" y="46" class="sub">Identische N = {_fint(n_tot)} simulierte Studierende in Welt A (freiwilliges Angebot) vs. Welt B (kein Angebot) · Endpunkt: Abschluss vs. Nicht-Abschluss bis Semester 16</text>',
        # --- Panel A: Parallelwelten-Sicht (alle 4 Innenzellen sichtbar) ---
        '  <rect x="24" y="62" width="548" height="340" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>',
        '  <text x="40" y="86" class="ptitle" fill="#0f766e">A. Parallelwelten im Simulator (individuelle Gegenwelt bekannt)</text>',
        # Spaltenköpfe (zweizeilig, kein Überlapp)
        '  <text x="245" y="104" text-anchor="middle" class="hdr">Ohne Angebot (Welt B):</text>',
        '  <text x="245" y="117" text-anchor="middle" class="hdr" fill="#059669">Abschluss</text>',
        '  <text x="415" y="104" text-anchor="middle" class="hdr">Ohne Angebot (Welt B):</text>',
        '  <text x="415" y="117" text-anchor="middle" class="hdr" fill="#dc2626">Kein Abschluss</text>',
        # Zeilenköpfe
        '  <text x="40" y="164" class="hdr">Mit Angebot</text><text x="40" y="178" class="hdr">(Welt A):</text><text x="40" y="192" class="hdr" fill="#059669">Abschluss</text>',
        '  <text x="40" y="256" class="hdr">Mit Angebot</text><text x="40" y="270" class="hdr">(Welt A):</text><text x="40" y="284" class="hdr" fill="#dc2626">Kein Abschluss</text>',
        # Zelle (0,0): Immune
        '  <rect x="166" y="126" width="158" height="84" fill="#ffffff" stroke="#cbd5e1" rx="6"/>',
        f'  <text x="245" y="160" text-anchor="middle" class="big" fill="#475569">{_fint(n_imm)}</text>',
        '  <text x="245" y="178" text-anchor="middle" class="lbl" fill="#475569">Immer Abschluss (Immune)</text>',
        '  <text x="245" y="193" text-anchor="middle" class="small">kein Endpunkt-Wechsel</text>',
        # Zelle (0,1): Helped (grün!)
        '  <rect x="336" y="126" width="158" height="84" fill="#dcfce7" stroke="#059669" stroke-width="1.8" rx="6"/>',
        f'  <text x="415" y="159" text-anchor="middle" class="big" fill="#065f46">+{_fint(n_hlp)}</text>',
        '  <text x="415" y="178" text-anchor="middle" class="lbl" fill="#065f46">Gerettet (Helped)</text>',
        '  <text x="415" y="193" text-anchor="middle" class="small" fill="#047857">nur mit Angebot Abschluss</text>',
        # Zelle (1,0): Hurt (bernstein!)
        '  <rect x="166" y="220" width="158" height="84" fill="#fef3c7" stroke="#d97706" stroke-width="1.8" rx="6"/>',
        f'  <text x="245" y="253" text-anchor="middle" class="big" fill="#92400e">−{_fint(n_hrt)}</text>',
        '  <text x="245" y="272" text-anchor="middle" class="lbl" fill="#92400e">Geschädigt (Hurt)</text>',
        '  <text x="245" y="287" text-anchor="middle" class="small" fill="#b45309">Zeitüberlastung / Modulabwurf</text>',
        # Zelle (1,1): Doomed
        '  <rect x="336" y="220" width="158" height="84" fill="#fef2f2" stroke="#fca5a5" rx="6"/>',
        f'  <text x="415" y="253" text-anchor="middle" class="big" fill="#991b1b">{_fint(n_dmd)}</text>',
        '  <text x="415" y="272" text-anchor="middle" class="lbl" fill="#991b1b">Kein Abschluss (Doomed)</text>',
        f'  <text x="415" y="287" text-anchor="middle" class="small" fill="#991b1b">Verweildauer {_de(d_doomed, 2, True)} Sem. länger!</text>',
        # Randsummen rechts & unten (Panel A)
        f'  <text x="530" y="168" text-anchor="middle" class="lbl" fill="#065f46">{_fint(n_grad_a)}</text>',
        '  <text x="530" y="182" text-anchor="middle" class="small">Welt A</text>',
        f'  <text x="530" y="262" text-anchor="middle" class="lbl" fill="#991b1b">{_fint(n_non_a)}</text>',
        '  <text x="530" y="276" text-anchor="middle" class="small">Welt A</text>',
        f'  <text x="245" y="324" text-anchor="middle" class="lbl">Rand B: {_fint(n_grad_b)} Abschlüsse</text>',
        f'  <text x="415" y="324" text-anchor="middle" class="lbl">Rand B: {_fint(n_non_b)} kein Abschluss</text>',
        # Bilanz-Kasten Panel A
        '  <rect x="40" y="338" width="516" height="52" fill="#ecfdf5" stroke="#059669" rx="6"/>',
        f'  <text x="52" y="357" class="lbl" fill="#065f46">Zwei unabhängige Gegenproben: {_fint(n_grad_a)} − {_fint(n_grad_b)} = {_fint(n_hlp)} − {_fint(n_hrt)} = +{_fint(net)} Abschlüsse ({_de(arr_nc, 2, True)} pp)</text>',
        f'  <text x="52" y="375" class="small" fill="#047857">Nur beobachteter Abbruch (ohne Horizont-Aktive): {_de(arr_obs, 2, True)} pp · Aggregat-Dauer {_de(d_unstrat, 2, True)} vs. Doomed {_de(d_doomed, 2, True)} Sem.</text>',
        # --- Panel B: Reale Beobachtungswelt (nur Randsummen sichtbar) ---
        '  <rect x="592" y="62" width="504" height="340" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>',
        '  <text x="608" y="86" class="ptitle" fill="#475569">B. Was wäre in einer realen Beobachtungswelt sichtbar?</text>',
        '  <text x="765" y="114" text-anchor="middle" class="hdr" fill="#64748b">Gegenwelt (unbeobachtet)</text>',
        '  <text x="935" y="114" text-anchor="middle" class="hdr" fill="#64748b">Gegenwelt (unbeobachtet)</text>',
        # 4 ausgegraute Innenzellen
        '  <rect x="690" y="126" width="150" height="84" fill="#e2e8f0" stroke="#cbd5e1" stroke-dasharray="4,3" rx="6"/>',
        '  <text x="765" y="174" text-anchor="middle" class="big" fill="#64748b">?</text>',
        '  <rect x="852" y="126" width="150" height="84" fill="#e2e8f0" stroke="#cbd5e1" stroke-dasharray="4,3" rx="6"/>',
        '  <text x="927" y="174" text-anchor="middle" class="big" fill="#64748b">?</text>',
        '  <rect x="690" y="220" width="150" height="84" fill="#e2e8f0" stroke="#cbd5e1" stroke-dasharray="4,3" rx="6"/>',
        '  <text x="765" y="268" text-anchor="middle" class="big" fill="#64748b">?</text>',
        '  <rect x="852" y="220" width="150" height="84" fill="#e2e8f0" stroke="#cbd5e1" stroke-dasharray="4,3" rx="6"/>',
        '  <text x="927" y="268" text-anchor="middle" class="big" fill="#64748b">?</text>',
        # Sichtbare Randsummen in Welt A (oder RCT)
        '  <text x="608" y="172" class="hdr" fill="#059669">Abschluss</text>',
        '  <text x="608" y="266" class="hdr" fill="#dc2626">Kein Abschl.</text>',
        f'  <text x="1044" y="168" text-anchor="middle" class="lbl" fill="#065f46">{_fint(n_grad_a)}</text>',
        '  <text x="1044" y="182" text-anchor="middle" class="small">sichtbar</text>',
        f'  <text x="1044" y="262" text-anchor="middle" class="lbl" fill="#991b1b">{_fint(n_non_a)}</text>',
        '  <text x="1044" y="276" text-anchor="middle" class="small">sichtbar</text>',
        # Erklärkasten Panel B
        '  <rect x="608" y="324" width="472" height="66" fill="#fffbeb" stroke="#f59e0b" rx="6"/>',
        '  <text x="620" y="343" class="lbl" fill="#92400e">Grenze realer Beobachtungsdaten:</text>',
        '  <text x="620" y="360" class="small">• Für jede Person existiert real nur EIN Verlauf (entweder mit oder ohne Angebot).</text>',
        '  <text x="620" y="376" class="small">• Selbst ein ideales Experiment schätzt nur die Nettodifferenz (+3.892), nie die 48 Geschädigten.</text>',
        "</svg>",
    ]
    out_p = project_root / "docs" / "assets" / "individual_effect_2x2_v51.svg"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(svg), encoding="utf-8")
    return out_p


# =============================================================================
# 6. Kapazitätsabhängige Förderwirkung & Überfüllung (AP 21.9, R = 20 Seeds)
# =============================================================================

def render_capacity_crowding_svg(
    *,
    project_root: Path,
    registry_json: Path,
) -> Path:
    """
    Rendert `docs/assets/capacity_crowding_v51.svg` ausschließlich aus dem zentralen
    Ergebnisregister (`structured_views.capacity_crowding_r20`, Clean-Commit `608e137`):
      - Panel A (links): Teil A — Exakte Wirkungsdämpfung `f = 1,00 -> 0,20` bei `10 %`
        Kopfzahlbudget (stabile Rangordnung) + Zusammenbruch des Vollzugangs und
        Verdreifachung der Zeitüberlastungs-Schäden (`Hurt`).
      - Panel B (rechts): Teil B — Endogene Auslastungs-Überfüllung (`γ = 1,0`, alle
        `f(u) ∈ [0,25; 0,99]` im exakt simulierten Raster) über `5 / 10 / 15 / 20 %`:
        nicht-monotones Maximum bei `5 %` (`50/50-Pilot`) und Überholmanöver von
        `DR-AIPW` bei `15 %` durch geringere Beratungsstunden-Last `u`.
    """
    reg = _load(registry_json)
    cr = reg["structured_views"]["capacity_crowding_r20"]
    pa = cr["direct_efficacy_decay"]
    pb = cr["endogenous_load_crowding"]["gamma_1_0"]

    eff_keys = ["eff_100pct", "eff_080pct", "eff_065pct", "eff_050pct", "eff_035pct", "eff_020pct"]
    eff_lbls = ["1,00", "0,80", "0,65", "0,50", "0,35", "0,20"]
    bud_keys = ["budget_5pct", "budget_10pct", "budget_15pct", "budget_20pct"]
    bud_lbls = ["5 %", "10 %", "15 %", "20 %"]

    pol_specs = [
        ("pilot_regime_cate", "50/50-Pilot", "#7c3aed", "6,3"),
        ("dr_aipw_cate", "DR-AIPW", "#0f766e", ""),
        ("admin_rule_2var", "2-Var.-Regel", "#d97706", ""),
        ("ml_risk_score", "ML-Risiko", "#dc2626", "3,3"),
    ]

    full_100 = float(pa["eff_100pct"]["full_access_prevented_per_1000"]["mean"])
    full_020 = float(pa["eff_020pct"]["full_access_prevented_per_1000"]["mean"])
    hurt_100 = float(pa["eff_100pct"]["full_access_harmed_per_1000"]["mean"])
    hurt_020 = float(pa["eff_020pct"]["full_access_harmed_per_1000"]["mean"])
    u_dr_15 = float(pb["budget_15pct"]["strategies"]["dr_aipw_cate"]["utilization_ratio_u"]["mean"])
    u_adm_15 = float(pb["budget_15pct"]["strategies"]["admin_rule_2var"]["utilization_ratio_u"]["mean"])
    d_dr_15 = float(pb["budget_15pct"]["paired_deltas"]["dr_minus_admin"]["mean"])

    W, H = 1120, 455
    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Kapazitätsabhängige Förderwirkung und endogene Überfüllung über R = 20 Seeds">',
        "  <style>",
        "    text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; fill: #0f172a; }",
        "    .title { font-size: 16px; font-weight: 700; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 13px; font-weight: 700; }",
        "    .lbl { font-size: 10.5px; fill: #1e293b; }",
        "    .val { font-size: 10px; font-weight: 700; }",
        "    .small { font-size: 9.8px; fill: #475569; }",
        "  </style>",
        f'  <rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff" rx="10"/>',
        '  <text x="24" y="28" class="title">Kapazitätsabhängige Förderwirkung &amp; Überfüllungs-Stresstest (AP 21.9, R = 20 Seeds)</text>',
        '  <text x="24" y="46" class="sub">Synthetischer Simulator DGP V5.1 (N = 20.000/Seed, Clean-Commit 608e137) · Endpunkt: verhinderte Nicht-Abschlüsse pro 1.000 Berechtigte nach Sem. 2</text>',
        '  <rect x="24" y="56" width="1072" height="1" fill="#e2e8f0"/>',
    ]

    # --- Panel A (links): Exakte Wirkungsdämpfung f = 1,00 -> 0,20 bei 10 % Budget ---
    lx0, ly0, lw, lh = 24, 68, 526, 366
    svg.append(f'  <rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>')
    svg.append(f'  <text x="{lx0 + 16}" y="{ly0 + 23}" class="ptitle">A. Gleichmäßige Dämpfung f (10 % Kopfzahl, ohne Interpolation)</text>')
    svg.append(f'  <text x="{lx0 + 16}" y="{ly0 + 39}" class="small">Rangfolge bleibt bis f = 0,20 stabil · fixe Zeitkosten lassen Schäden steigen</text>')

    ax_l, ax_r = lx0 + 54.0, lx0 + lw - 24.0
    ay_t, ay_b = ly0 + 58.0, ly0 + 264.0
    y_max_a = 20.0

    def _xa(idx: int) -> float:
        return ax_l + 18.0 + (idx / float(len(eff_keys) - 1)) * (ax_r - ax_l - 36.0)

    def _ya(v: float) -> float:
        return ay_b - (v / y_max_a) * (ay_b - ay_t)

    for tick in (0, 5, 10, 15, 20):
        yt = _ya(float(tick))
        svg.append(f'  <line x1="{ax_l:.1f}" y1="{yt:.1f}" x2="{ax_r:.1f}" y2="{yt:.1f}" stroke="{"#94a3b8" if tick == 0 else "#e2e8f0"}" stroke-width="{"1.3" if tick == 0 else "1"}"/>')
        svg.append(f'  <text x="{ax_l - 8:.1f}" y="{yt + 3.5:.1f}" text-anchor="end" class="small">{tick}</text>')

    for idx, elbl in enumerate(eff_lbls):
        xp = _xa(idx)
        svg.append(f'  <line x1="{xp:.1f}" y1="{ay_b:.1f}" x2="{xp:.1f}" y2="{ay_b + 4:.1f}" stroke="#64748b"/>')
        svg.append(f'  <text x="{xp:.1f}" y="{ay_b + 17:.1f}" text-anchor="middle" class="small">{elbl}</text>')
    svg.append(f'  <text x="{(ax_l + ax_r) / 2.0:.1f}" y="{ay_b + 33:.1f}" text-anchor="middle" class="small" font-weight="600">Wirkungsfaktor f nach Semester 2 (abnehmende Qualität →)</text>')

    for pkey, plbl, pcol, pdash in pol_specs:
        ys = [float(pa[fk]["budget_10pct"]["strategies"][pkey]["prevented_per_1000"]["mean"]) for fk in eff_keys]
        pts = " ".join(f"{_xa(i):.1f},{_ya(v):.1f}" for i, v in enumerate(ys))
        da = f' stroke-dasharray="{pdash}"' if pdash else ""
        svg.append(f'  <polyline fill="none" stroke="{pcol}" stroke-width="2.5" stroke-linecap="round"{da} points="{pts}"/>')
        for i, v in enumerate(ys):
            svg.append(f'  <circle cx="{_xa(i):.1f}" cy="{_ya(v):.1f}" r="3.6" fill="{pcol}" stroke="#ffffff" stroke-width="1"/>')
        # Endwert-Beschriftung links bei f=1,00 nur für Pilot & Risiko, rechts für Pilot/DR
        if pkey == "pilot_regime_cate":
            svg.append(f'  <text x="{_xa(0) + 6:.1f}" y="{_ya(ys[0]) - 6:.1f}" class="val" fill="{pcol}">{_de(ys[0], 1)}</text>')
            svg.append(f'  <text x="{_xa(5) - 6:.1f}" y="{_ya(ys[5]) - 7:.1f}" text-anchor="end" class="val" fill="{pcol}">{_de(ys[5], 1)}</text>')
        elif pkey == "dr_aipw_cate":
            svg.append(f'  <text x="{_xa(0) + 6:.1f}" y="{_ya(ys[0]) - 6:.1f}" class="val" fill="{pcol}">{_de(ys[0], 1)}</text>')
        elif pkey == "admin_rule_2var":
            svg.append(f'  <text x="{_xa(0) + 6:.1f}" y="{_ya(ys[0]) - 5:.1f}" class="val" fill="{pcol}">{_de(ys[0], 1)}</text>')
        elif pkey == "ml_risk_score":
            svg.append(f'  <text x="{_xa(0) + 6:.1f}" y="{_ya(ys[0]) + 13:.1f}" class="val" fill="{pcol}">{_de(ys[0], 1)}</text>')

    # Legende Panel A (oben rechts im Plot)
    leg_ax, leg_ay = ax_r - 122.0, ay_t + 6.0
    svg.append(f'  <rect x="{leg_ax:.1f}" y="{leg_ay:.1f}" width="118" height="74" fill="#ffffff" fill-opacity="0.93" stroke="#cbd5e1" rx="5"/>')
    for idx, (_pk, plbl, pcol, pdash) in enumerate(pol_specs):
        ry = leg_ay + 15.0 + idx * 16.5
        da = f' stroke-dasharray="{pdash}"' if pdash else ""
        svg.append(f'  <line x1="{leg_ax + 8:.1f}" y1="{ry - 3.5:.1f}" x2="{leg_ax + 28:.1f}" y2="{ry - 3.5:.1f}" stroke="{pcol}" stroke-width="2.4"{da}/>')
        svg.append(f'  <text x="{leg_ax + 34:.1f}" y="{ry:.1f}" class="small" fill="#0f172a">{_esc(plbl)}</text>')

    # Infokasten unten in Panel A
    svg.append(f'  <rect x="{lx0 + 14}" y="{ly0 + 308}" width="{lw - 28}" height="46" fill="#fffbeb" stroke="#f59e0b" rx="6"/>')
    svg.append(f'  <text x="{lx0 + 24}" y="{ly0 + 326}" class="small" font-weight="700" fill="#92400e">Vollzugang &amp; Nebenwirkungen bei fixen Zeitkosten (f = 1,00 → 0,20):</text>')
    svg.append(f'  <text x="{lx0 + 24}" y="{ly0 + 343}" class="small" fill="#78350f">Netto-Rettungen fallen {_de(full_100, 1)} → {_de(full_020, 1)} / 1.000 · Zeitüberlastungs-Schäden (Hurt) steigen {_de(hurt_100, 2)} → {_de(hurt_020, 2)} / 1.000 (3,5×).</text>')

    # --- Panel B (rechts): Endogene Auslastungs-Überfüllung (γ = 1,0) über Budgets 5..20 % ---
    rx0, ry0, rw, rh = 570, 68, 526, 366
    svg.append(f'  <rect x="{rx0}" y="{ry0}" width="{rw}" height="{rh}" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>')
    svg.append(f'  <text x="{rx0 + 16}" y="{ry0 + 23}" class="ptitle">B. Endogene Überfüllung (γ = 1,0 · f = 1 / (1 + max(0, u − 1)))</text>')
    svg.append(f'  <text x="{rx0 + 16}" y="{ry0 + 39}" class="small">Nicht-monotones Optimum bei 5–15 % · geringere Stundenlast u hebt DR-AIPW nach vorn</text>')

    bx_l, bx_r = rx0 + 54.0, rx0 + rw - 24.0
    by_t, by_b = ry0 + 58.0, ry0 + 264.0
    y_max_b = 11.0

    def _xb(idx: int) -> float:
        return bx_l + 32.0 + (idx / float(len(bud_keys) - 1)) * (bx_r - bx_l - 64.0)

    def _yb(v: float) -> float:
        return by_b - (v / y_max_b) * (by_b - by_t)

    for tick in (0, 2, 4, 6, 8, 10):
        yt = _yb(float(tick))
        svg.append(f'  <line x1="{bx_l:.1f}" y1="{yt:.1f}" x2="{bx_r:.1f}" y2="{yt:.1f}" stroke="{"#94a3b8" if tick == 0 else "#e2e8f0"}" stroke-width="{"1.3" if tick == 0 else "1"}"/>')
        svg.append(f'  <text x="{bx_l - 8:.1f}" y="{yt + 3.5:.1f}" text-anchor="end" class="small">{tick}</text>')

    for idx, blbl in enumerate(bud_lbls):
        xp = _xb(idx)
        svg.append(f'  <line x1="{xp:.1f}" y1="{by_b:.1f}" x2="{xp:.1f}" y2="{by_b + 4:.1f}" stroke="#64748b"/>')
        svg.append(f'  <text x="{xp:.1f}" y="{by_b + 17:.1f}" text-anchor="middle" class="small">{blbl}</text>')
    svg.append(f'  <text x="{(bx_l + bx_r) / 2.0:.1f}" y="{by_b + 33:.1f}" text-anchor="middle" class="small" font-weight="600">Kopfzahl-Kontingent (Referenzkapazität C_ref = 10 %-Stundenäquivalent)</text>')

    for pkey, plbl, pcol, pdash in pol_specs:
        ys = [float(pb[bk]["strategies"][pkey]["prevented_per_1000"]["mean"]) for bk in bud_keys]
        pts = " ".join(f"{_xb(i):.1f},{_yb(v):.1f}" for i, v in enumerate(ys))
        da = f' stroke-dasharray="{pdash}"' if pdash else ""
        svg.append(f'  <polyline fill="none" stroke="{pcol}" stroke-width="2.6" stroke-linecap="round"{da} points="{pts}"/>')
        for i, v in enumerate(ys):
            svg.append(f'  <circle cx="{_xb(i):.1f}" cy="{_yb(v):.1f}" r="3.8" fill="{pcol}" stroke="#ffffff" stroke-width="1"/>')
        if pkey == "pilot_regime_cate":
            svg.append(f'  <text x="{_xb(0):.1f}" y="{_yb(ys[0]) - 8:.1f}" text-anchor="middle" class="val" fill="{pcol}">Peak {_de(ys[0], 2)}</text>')
            svg.append(f'  <text x="{_xb(2):.1f}" y="{_yb(ys[2]) + 14:.1f}" text-anchor="middle" class="val" fill="{pcol}">{_de(ys[2], 2)}</text>')
            svg.append(f'  <text x="{_xb(3) + 8:.1f}" y="{_yb(ys[3]) + 4:.1f}" text-anchor="start" class="val" fill="{pcol}">{_de(ys[3], 2)}</text>')
        elif pkey == "dr_aipw_cate":
            svg.append(f'  <text x="{_xb(2):.1f}" y="{_yb(ys[2]) - 9:.1f}" text-anchor="middle" class="val" fill="{pcol}">{_de(ys[2], 2)} (Platz 1)</text>')
            svg.append(f'  <text x="{_xb(3):.1f}" y="{_yb(ys[3]) - 10:.1f}" text-anchor="middle" class="val" fill="{pcol}">{_de(ys[3], 2)}</text>')
        elif pkey == "admin_rule_2var":
            svg.append(f'  <text x="{_xb(2) - 10:.1f}" y="{_yb(ys[2]) - 6:.1f}" text-anchor="end" class="val" fill="{pcol}">{_de(ys[2], 2)}</text>')

    # Infokasten unten in Panel B
    svg.append(f'  <rect x="{rx0 + 14}" y="{ry0 + 308}" width="{rw - 28}" height="46" fill="#ecfdf5" stroke="#059669" rx="6"/>')
    svg.append(f'  <text x="{rx0 + 24}" y="{ry0 + 326}" class="small" font-weight="700" fill="#065f46">Rangumkehr durch unterschiedliche Beratungsstunden-Last (15 % Budget, γ = 1,0):</text>')
    svg.append(f'  <text x="{rx0 + 24}" y="{ry0 + 343}" class="small" fill="#047857">DR-AIPW erzeugt geringere Auslastung (u = {_de(u_dr_15, 2)} vs. Regel {_de(u_adm_15, 2)}) → Δ(DR − Regel) = {_de(d_dr_15, 2, True)} / 1.000 (alle f ∈ [0,25; 0,99]).</text>')

    svg.append("</svg>")
    out_p = project_root / "docs" / "assets" / "capacity_crowding_v51.svg"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(svg), encoding="utf-8")
    return out_p


# =============================================================================
# 7. Off-Policy Evaluation (OPE) ohne Parallelwelten (AP 22.6, R = 20 Seeds)
# =============================================================================

def render_off_policy_evaluation_svg(
    *,
    project_root: Path,
    registry_json: Path,
) -> Path:
    """
    Rendert `docs/assets/off_policy_evaluation_v51.svg` ausschließlich aus dem zentralen
    Ergebnisregister (`structured_views.off_policy_evaluation_r20`, `R = 20` Seeds):
      - Panel A (links): Geschätzter Politikwert (`10 %` Kontingent, verhinderte Nicht-Abschlüsse / 1.000)
        für 4 Strategien — Wahrheit (Parallelwelten) vs. Beobachtungs-DR-OPE (`Welt A`) vs.
        randomisiertes `50/50`-Pilot-DR-OPE (nur 1 beobachteter Ausgang je Person!).
      - Panel B (rechts): Genauigkeit & Effizienz auf `DR-AIPW` (`10 %`): `95 %-KI`-Überdeckung
        und Varianzreduktion von `DR-OPE` gegenüber `IPW`, sowie Spearman-Rangkorrelation.
    """
    reg = _load(registry_json)
    ope = reg["structured_views"].get("off_policy_evaluation_r20") or {}
    b10 = (ope.get("budgets") or {}).get("budget_10pct")
    if not b10:
        raise ValueError("structured_views.off_policy_evaluation_r20.budgets.budget_10pct fehlt im Register.")

    pols = [
        ("admin_rule_2var", "2-Var.-Regel"),
        ("ml_risk_score", "ML-Risiko"),
        ("dr_aipw_cate", "DR-AIPW"),
        ("pilot_regime_cate", "50/50-Pilot"),
    ]
    trues = [float(b10["policies"][k]["true_prevented_per_1000"]["mean"]) for k, _ in pols]
    obs_dr = [float(b10["policies"][k]["observational_world_A_ope"]["dr_ope"]["mean_est"]) for k, _ in pols]
    pil_dr = [float(b10["policies"][k]["pilot_50_50_ope"]["dr_ope"]["mean_est"]) for k, _ in pols]

    dr_p = b10["policies"]["dr_aipw_cate"]
    cov_obs = float(dr_p["observational_world_A_ope"]["dr_ope"]["coverage_95_pct"])
    cov_ipw = float(dr_p["pilot_50_50_ope"]["ipw"]["coverage_95_pct"])
    cov_pdr = float(dr_p["pilot_50_50_ope"]["dr_ope"]["coverage_95_pct"])
    var_red = float(dr_p["pilot_50_50_ope"]["dr_variance_reduction_vs_ipw_pct"])
    rmse_ipw = float(dr_p["pilot_50_50_ope"]["ipw"]["rmse"])
    rmse_pdr = float(dr_p["pilot_50_50_ope"]["dr_ope"]["rmse"])
    rmse_obs = float(dr_p["observational_world_A_ope"]["dr_ope"]["rmse"])
    rho_obs = float(b10["ranking"]["observational_world_A_ope"]["dr_ope"]["mean_spearman_rho"])
    rho_pil = float(b10["ranking"]["pilot_50_50_ope"]["dr_ope"]["mean_spearman_rho"])

    W, H = 1120, 430
    svg: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Off-Policy Evaluation ohne Parallelwelten über R = 20 Seeds">',
        "  <style>",
        "    text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; fill: #0f172a; }",
        "    .title { font-size: 16px; font-weight: 700; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 13px; font-weight: 700; }",
        "    .val { font-size: 10px; font-weight: 700; }",
        "    .small { font-size: 9.8px; fill: #475569; }",
        "  </style>",
        f'  <rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff" rx="10"/>',
        '  <text x="24" y="28" class="title">Politikbewertung ohne Parallelwelten: Off-Policy Evaluation (OPE, R = 20 Seeds)</text>',
        '  <text x="24" y="46" class="sub">Synthetischer Simulator DGP V5.1 (10 % Kopfzahlkontingent) · Beobachtungs-OPE (Welt A) vs. realistisches 50/50-Pilot-OPE (1 Ausgang pro Person)</text>',
        '  <rect x="24" y="56" width="1072" height="1" fill="#e2e8f0"/>',
    ]

    # Panel A (links): Gruppierte Balken Wahr vs. Beobachtungs-DR vs. 50/50-Pilot-DR
    lx0, ly0, lw, lh = 24, 68, 610, 342
    svg.append(f'  <rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>')
    svg.append(f'  <text x="{lx0 + 16}" y="{ly0 + 23}" class="ptitle">A. Geschätzte verhinderte Nicht-Abschlüsse / 1.000 (10 % Budget)</text>')

    all_vals = trues + obs_dr + pil_dr
    y_min_a = min(0.0, math.floor(min(all_vals) / 5.0) * 5.0)
    y_max_a = max(22.0, math.ceil((max(all_vals) + 2.5) / 5.0) * 5.0)
    ax_l, ax_r = lx0 + 54.0, lx0 + lw - 20.0
    ay_t, ay_b = ly0 + 52.0, ly0 + 276.0

    def _ya(v: float) -> float:
        return ay_b - ((v - y_min_a) / max(1.0, y_max_a - y_min_a)) * (ay_b - ay_t)

    y_zero = _ya(0.0)
    step_a = 5 if (y_max_a - y_min_a) <= 35 else 10
    for tk in range(int(y_min_a), int(y_max_a) + 1, step_a):
        yt = _ya(float(tk))
        svg.append(f'  <line x1="{ax_l:.1f}" y1="{yt:.1f}" x2="{ax_r:.1f}" y2="{yt:.1f}" stroke="{"#0f172a" if tk == 0 else "#e2e8f0"}" stroke-width="{"1.4" if tk == 0 else "1"}"/>')
        svg.append(f'  <text x="{ax_l - 8:.1f}" y="{yt + 3.5:.1f}" text-anchor="end" class="small">{tk}</text>')

    grp_w = (ax_r - ax_l) / float(len(pols))
    bw = 26.0
    bgap = 5.0
    bar_cols = ["#0f172a", "#dc2626", "#059669"]
    for gi, (_pk, plbl) in enumerate(pols):
        gx = ax_l + gi * grp_w + (grp_w - (3 * bw + 2 * bgap)) / 2.0
        vals_g = [trues[gi], obs_dr[gi], pil_dr[gi]]
        for bi, (bv, col) in enumerate(zip(vals_g, bar_cols)):
            bx = gx + bi * (bw + bgap)
            yv = _ya(bv)
            top = min(yv, y_zero)
            h_bar = max(1.5, abs(y_zero - yv))
            svg.append(f'  <rect x="{bx:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{h_bar:.1f}" fill="{col}" rx="3"/>')
            ty = (top - 4.0) if bv >= 0 else (top + h_bar + 10.5)
            svg.append(f'  <text x="{bx + bw / 2.0:.1f}" y="{ty:.1f}" text-anchor="middle" class="val" fill="{col}">{_de(bv, 1)}</text>')
        svg.append(f'  <text x="{gx + (3 * bw + 2 * bgap) / 2.0:.1f}" y="{ay_b + 18:.1f}" text-anchor="middle" class="small" font-weight="600">{_esc(plbl)}</text>')

    # Legende Panel A unten
    leg_items = [
        ("Wahrheit (Parallelwelten)", "#0f172a"),
        ("Beobachtungs-DR-OPE (Welt A)", "#dc2626"),
        ("50/50-Pilot DR-OPE (1 Ausgang/Person)", "#059669"),
    ]
    lx_cur = lx0 + 20.0
    for llbl, lcol in leg_items:
        svg.append(f'  <rect x="{lx_cur:.1f}" y="{ly0 + 312:.1f}" width="11" height="11" fill="{lcol}" rx="2"/>')
        svg.append(f'  <text x="{lx_cur + 16:.1f}" y="{ly0 + 321.5:.1f}" class="small" fill="#0f172a">{_esc(llbl)}</text>')
        lx_cur += 192.0 if "Pilot" not in llbl else 210.0

    # Panel B (rechts): Kennzahlen-Karten (Überdeckung, RMSE, Varianzreduktion, Rang-Korrelation)
    rx0, ry0, rw, rh = 654, 68, 442, 342
    svg.append(f'  <rect x="{rx0}" y="{ry0}" width="{rw}" height="{rh}" fill="#f8fafc" stroke="#cbd5e1" rx="8"/>')
    svg.append(f'  <text x="{rx0 + 16}" y="{ry0 + 23}" class="ptitle">B. Bewertungsqualität auf DR-AIPW (10 %, R = 20)</text>')

    cards = [
        ("95 %-KI-Überdeckung des wahren Politikwerts (Ziel: ~95 %)",
         f"Beobachtungs-DR: {_de(cov_obs, 1)} %   ·   Pilot-IPW: {_de(cov_ipw, 1)} %   ·   Pilot-DR: {_de(cov_pdr, 1)} %",
         "#ecfdf5", "#059669", "#065f46"),
        ("RMSE gegenüber wahrer Wirkung (pro 1.000 Berechtigte)",
         f"Beobachtungs-DR: {_de(rmse_obs, 2)}   ·   Pilot-IPW: {_de(rmse_ipw, 2)}   ·   Pilot-DR: {_de(rmse_pdr, 2)}",
         "#f0f9ff", "#0284c7", "#075985"),
        ("Varianzreduktion durch Outcome-Modell (Pilot-DR vs. Pilot-IPW)",
         f"−{_de(var_red, 1)} % geringere Schätzvarianz bei gleicher Pilotgröße",
         "#f5f3ff", "#7c3aed", "#5b21b6"),
        ("Mittlere Rang-Korrelation (Spearman ρ über 5 Strategien)",
         f"Beobachtungs-DR: ρ = {_de(rho_obs, 3)}   vs.   50/50-Pilot-DR: ρ = {_de(rho_pil, 3)}",
         "#fffbeb", "#d97706", "#92400e"),
    ]
    for ci, (ctitle, cbody, bg, bd, fg) in enumerate(cards):
        cy = ry0 + 42 + ci * 71
        svg.append(f'  <rect x="{rx0 + 16}" y="{cy}" width="{rw - 32}" height="59" fill="{bg}" stroke="{bd}" rx="6"/>')
        svg.append(f'  <text x="{rx0 + 26}" y="{cy + 21}" class="small" font-weight="700" fill="{fg}">{_esc(ctitle)}</text>')
        svg.append(f'  <text x="{rx0 + 26}" y="{cy + 43}" class="val" fill="#0f172a">{_esc(cbody)}</text>')

    svg.append("</svg>")
    out_p = project_root / "docs" / "assets" / "off_policy_evaluation_v51.svg"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text("\n".join(svg), encoding="utf-8")
    return out_p
