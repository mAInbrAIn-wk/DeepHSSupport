"""
AP 20.10 — Statische GitHub-Pages-Erklär-Website (`docs/site/index.html` + `docs/site/data.json`)
==================================================================================================
Kompiliert ausschließlich geprüfte, committete JSON-Artefakte aus `outputs/` in eine
eigenständige, serverlose, interaktive HTML5/Plotly-Erklärseite mit 4 Modulen:
  1. Simulator & Parallelwelten (Welten-Vergleich A–I, Outcome-Response-Typen, Einzelfälle A vs. B)
  2. Prognose & Realdaten-Anker (UCI-Hochschuldaten N = 4.424 + DeepSurv Competing-Risk CIF)
  3. Kausale Identifikation (Interaktive 7-Stufen-Adjustierungsleiter S00/S01, E-Values, 16-Sem.-g-Formula)
  4. Ressourcen-Allokation (Interaktive 16-Zellen-Entscheidungskarte, R=50-Budgetkurve, Fairness-Audit)

Ausführung:
    $env:PYTHONPATH = "src"
    C:\\GitHub_public\\.venv\\Scripts\\python.exe scripts/build_static_site.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from deepsupport.evaluation.table_renderer import read_package_version


SITE_DIR = REPO_ROOT / "docs" / "site"


def _load_opt(rel_path: str) -> Any:
    p = REPO_ROOT / rel_path
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def build_data_bundle() -> Dict[str, Any]:
    gt = _load_opt("outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json") or {}
    cases = _load_opt("outputs/S01_baseline_v51/metrics/exante_vs_expost_case_example.json") or {}
    cif = _load_opt("outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json") or {}
    sel = _load_opt("outputs/S01_baseline_v51/metrics/selection_bias_control_overview.json") or {}
    uci = _load_opt("outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json") or {}
    dmap = _load_opt("outputs/decision_map_2var_vs_uplift_v51/metrics/decision_map_summary.json") or {}
    pol50 = _load_opt("outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json") or {}
    knap = _load_opt("outputs/knapsack_and_cost_stress_v51/metrics/knapsack_cost_stress_summary.json") or {}
    ev = _load_opt("outputs/evalues_psychosozial_v51/metrics/evalues_psychosozial_summary.json") or {}
    fair = _load_opt("outputs/fairness_allocation_v51/metrics/fairness_allocation_summary.json") or {}
    gfor = _load_opt("outputs/parametric_gformula_v51/metrics/parametric_gformula_summary.json") or {}
    iv = _load_opt("outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json") or {}

    # Kompakter Auszug der 16 Decision-Map-Zellen für schnelles Laden im Browser
    compact_cells: Dict[str, Any] = {}
    for cid, c in (dmap.get("cells") or {}).items():
        b_map: Dict[str, Any] = {}
        for bk, bv in (c.get("budgets") or {}).items():
            b_map[bk] = {
                "strategies": {
                    sk: {
                        "mean": sv.get("mean"),
                        "ci95": sv.get("ci95_mean"),
                    }
                    for sk, sv in (bv.get("strategies_prevented_per_1000") or {}).items()
                },
                "delta_dr_minus_admin": (bv.get("paired_deltas_per_1000") or {}).get("dr_minus_admin_2var", {}).get("mean"),
                "delta_t_minus_admin": (bv.get("paired_deltas_per_1000") or {}).get("t_minus_admin_2var", {}).get("mean"),
            }
        compact_cells[cid] = {
            "noise_scale": c.get("noise_scale"),
            "channel_mix_alpha": c.get("channel_mix_alpha"),
            "row_idx": c.get("row_idx"),
            "col_idx": c.get("col_idx"),
            "budgets": b_map,
        }

    gt_core = gt.get("simulator_ground_truth") or {}
    return {
        "meta": {
            "package_version": read_package_version(REPO_ROOT),
            "dgp_version": "5.1",
            "title": "DeepSupport — Interaktives Methodenlabor",
        },
        "simulator": {
            "noncompletion_rates_h16": gt_core.get("noncompletion_rates_h16"),
            "knockout_arr_pp": gt_core.get("knockout_arr_pp"),
            "knockout_rr": gt_core.get("knockout_rr"),
            "three_state_breakdown": gt_core.get("three_state_breakdown"),
            "principal_stratification": gt_core.get("principal_stratification_A_vs_B"),
            "cases": cases,
        },
        "prediction": {
            "deepsurv_cif": cif,
            "uci_anchor": uci,
        },
        "causality": {
            "selection_ladder": sel,
            "evalues": ev,
            "parametric_gformula": gfor,
            "iv_reference": (iv.get("reference_run") or {}),
            "iv_multiseed": (iv.get("multiseed") or {}),
        },
        "allocation": {
            "policy_r50": pol50,
            "decision_map": {
                "noise_scales": (dmap.get("grid_axes") or {}).get("noise_scales"),
                "channel_mix_alphas": (dmap.get("grid_axes") or {}).get("channel_mix_alphas"),
                "cells": compact_cells,
            },
            "knapsack": knap,
            "fairness": fair,
        },
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>DeepSupport — Prognose, Kausalität &amp; Ressourcenvergabe im Hochschulsimulator</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js" defer></script>
  <style>
    :root {
      --bg: #f8fafc;
      --card: #ffffff;
      --ink: #0f172a;
      --muted: #475569;
      --border: #e2e8f0;
      --accent: #0f766e;
      --accent-soft: #ccfbf1;
      --blue: #2563eb;
      --amber: #d97706;
      --red: #dc2626;
      --violet: #7c3aed;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.55;
    }
    header {
      background: linear-gradient(135deg, #0f172a 0%, #134e4a 100%);
      color: #f8fafc;
      padding: 2.2rem 1.25rem 1.8rem;
    }
    .wrap { max-width: 1180px; margin: 0 auto; }
    header h1 { margin: 0 0 0.45rem; font-size: clamp(1.5rem, 2.8vw, 2.15rem); letter-spacing: -0.02em; }
    header p.lead { margin: 0 0 1rem; color: #cbd5e1; max-width: 820px; font-size: 1.02rem; }
    .banner {
      background: rgba(254, 243, 199, 0.14);
      border: 1px solid rgba(251, 191, 36, 0.45);
      border-radius: 8px;
      padding: 0.7rem 1rem;
      font-size: 0.9rem;
      color: #fef3c7;
    }
    nav.tabs {
      position: sticky;
      top: 0;
      z-index: 20;
      background: #ffffff;
      border-bottom: 1px solid var(--border);
      box-shadow: 0 1px 4px rgba(15,23,42,0.04);
    }
    nav.tabs .wrap { display: flex; gap: 0.4rem; overflow-x: auto; padding: 0.55rem 1.25rem; }
    .tab-btn {
      border: 1px solid var(--border);
      background: #f8fafc;
      color: var(--ink);
      border-radius: 999px;
      padding: 0.48rem 1rem;
      font-size: 0.92rem;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.15s ease;
    }
    .tab-btn.active { background: var(--accent); color: #ffffff; border-color: var(--accent); }
    main { padding: 1.5rem 1.25rem 3.5rem; }
    section.panel { display: none; }
    section.panel.active { display: block; }
    .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 1.25rem; }
    .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; margin-bottom: 1.25rem; }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.15rem 1.25rem;
      box-shadow: 0 1px 2px rgba(15,23,42,0.03);
      margin-bottom: 1.25rem;
    }
    .card h2 { margin: 0 0 0.35rem; font-size: 1.18rem; }
    .card h3 { margin: 0 0 0.4rem; font-size: 1.02rem; }
    .sub { color: var(--muted); font-size: 0.9rem; margin: 0 0 0.9rem; }
    .kpi { border-left: 4px solid var(--accent); padding: 0.7rem 0.95rem; background: #f8fafc; border-radius: 8px; }
    .kpi .k-lbl { font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
    .kpi .k-val { font-size: 1.45rem; font-weight: 700; margin-top: 0.15rem; }
    .kpi .k-note { font-size: 0.82rem; color: var(--muted); }
    .controls {
      display: flex;
      flex-wrap: wrap;
      gap: 1rem;
      align-items: center;
      background: #f1f5f9;
      border-radius: 8px;
      padding: 0.75rem 1rem;
      margin-bottom: 1rem;
    }
    .controls label { font-size: 0.86rem; font-weight: 600; color: var(--ink); display: flex; align-items: center; gap: 0.5rem; }
    select, input[type="range"] { accent-color: var(--accent); }
    select { padding: 0.3rem 0.55rem; border-radius: 6px; border: 1px solid #cbd5e1; background: #fff; font-size: 0.88rem; }
    .plot { width: 100%; min-height: 360px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
    th, td { padding: 0.48rem 0.6rem; border-bottom: 1px solid var(--border); text-align: left; }
    th { background: #f8fafc; font-weight: 700; color: #334155; }
    td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
    .pill { display: inline-block; padding: 0.15rem 0.55rem; border-radius: 999px; font-size: 0.78rem; font-weight: 700; }
    .pill-ok { background: #dcfce7; color: #166534; }
    .pill-warn { background: #fef3c7; color: #92400e; }
    .pill-bad { background: #fee2e2; color: #991b1b; }
    footer {
      border-top: 1px solid var(--border);
      padding: 1.4rem 1.25rem;
      color: var(--muted);
      font-size: 0.86rem;
      background: #ffffff;
    }
    footer a { color: var(--accent); text-decoration: none; font-weight: 600; }
  </style>
</head>
<body>
<header>
  <div class="wrap">
    <h1>DeepSupport — Prognose, Kausalität &amp; Ressourcenvergabe</h1>
    <p class="lead">
      Ein interaktives Methodenlabor für drei Fragen, die leicht vermischt werden:
      <strong>Wer ist gefährdet?</strong> · <strong>Wirkt Förderung trotz Selbstselektion?</strong> ·
      <strong>Wem hilft ein knappes Förderangebot am meisten?</strong>
    </p>
    <div class="banner">
      <strong>Epistemischer Hinweis:</strong> Alle Simulator-Zahlen entstammen dem kontrollierten synthetischen Hochschulsimulator
      (<code>DGP V5.1</code>, Release <code id="meta-ver">v5.14.0</code>) mit bekannter kontrafaktischer Wahrheit — keine empirische Wirkungsstudie.
      Tab 2 enthält zusätzlich einen externen <strong>Realdaten-Anker</strong> auf dem öffentlichen UCI-Hochschuldatensatz (<em>Realinho et al., 2022</em>, CC BY 4.0, <code>N = 4.424</code>).
    </div>
  </div>
</header>

<nav class="tabs" aria-label="Abschnitte">
  <div class="wrap">
    <button class="tab-btn active" data-tab="sim">1. Simulator &amp; Parallelwelten</button>
    <button class="tab-btn" data-tab="pred">2. Prognose &amp; UCI-Realdaten</button>
    <button class="tab-btn" data-tab="causal">3. Kausale Identifikation</button>
    <button class="tab-btn" data-tab="alloc">4. Ressourcen-Allokation &amp; Fairness</button>
  </div>
</nav>

<main class="wrap">
  <!-- TAB 1: SIMULATOR -->
  <section id="panel-sim" class="panel active">
    <div class="grid-3" id="sim-kpis"></div>
    <div class="card">
      <h2>Parallelwelten A–I &amp; Drei-Zustands-Endpunktvertrag (N = 50.000)</h2>
      <p class="sub">Identische synthetische Studierende mit synchronisiertem Prüfungsrauschen durchlaufen zehn institutionelle Förderregimes bis Semester 16.</p>
      <div class="controls">
        <label>Vergleichswelt hervorheben:
          <select id="world-select">
            <option value="A">Welt A — Freiwilliger Zugang (alle Kanäle)</option>
            <option value="B" selected>Welt B — Kein Support (Nullregime)</option>
            <option value="I">Welt I — Zufallsvergabe gleicher Angebotsraten (RCT-Kontrolle)</option>
            <option value="C">Welt C — ohne Fachliche Tutorien (30 h)</option>
            <option value="D">Welt D — ohne Überfachliches Coaching (10 h)</option>
            <option value="E">Welt E — ohne Psychosoziale Beratung (5–15 h)</option>
          </select>
        </label>
        <span id="world-detail" style="font-size:0.88rem;color:#334155;"></span>
      </div>
      <div class="grid-2">
        <div id="plot-worlds" class="plot"></div>
        <div id="plot-strata" class="plot"></div>
      </div>
    </div>
    <div class="card">
      <h2>Einzelfall-Explorer: Warum Ex-ante-Wissen und Ex-post-Voraussicht auseinanderfallen</h2>
      <p class="sub">Zwei reale Personen aus <code>S01_baseline</code> (<code>K = 20</code> Zukunftsreplikate nach Semester 2): eine Person mit hoher Ex-ante-Chance, die im realisierten Lauf dennoch scheitert, und ein zufälliger Rettungstreffer mit geringer Ex-ante-Wahrscheinlichkeit.</p>
      <div class="grid-2" id="case-cards"></div>
    </div>
  </section>

  <!-- TAB 2: PREDICTION & UCI -->
  <section id="panel-pred" class="panel">
    <div class="card">
      <h2>Externer Realdaten-Anker: UCI-Hochschuldaten (N = 4.424, 5-Fold CV am Semester-2-Landmark)</h2>
      <p class="sub"><em>Realinho et al. (2022), CC BY 4.0.</em> Prüft Diskrimination (<code>ROC-AUC</code>), Kalibrierung (<code>BSS</code>, <code>ECE</code>) und die 2-Variablen-Verwaltungsregel auf realen Hochschuldaten. Keine Support-Interventionen enthalten — rein prädiktiver Anker.</p>
      <div class="controls">
        <label>Endpunkt:
          <select id="uci-endpoint">
            <option value="y_noncompletion" selected>Nicht-Abschluss (Dropout + Enrolled = 50,1 %)</option>
            <option value="y_observed_dropout">Beobachteter Abbruch (Dropout = 32,1 %)</option>
          </select>
        </label>
        <label>Merkmalsumfang:
          <select id="uci-scope">
            <option value="full_tabular_s12" selected>Alle 36 Merkmale (Noten + Sozioökonomie/Gebühren)</option>
            <option value="academic_only_s12">Nur 14 Leistungs-/Notenmerkmale (Sem. 1–2)</option>
          </select>
        </label>
      </div>
      <div class="grid-2">
        <div id="plot-uci-bars" class="plot"></div>
        <div id="plot-uci-cal" class="plot"></div>
      </div>
    </div>
    <div class="card">
      <h2>Simulator DGP V5.1: Warum DeepSurv ohne Competing-Risk-CIF fehlkalibriert ist</h2>
      <p class="sub">Wer reguläre Studienabschlüsse (Sem. 6–9) als neutrale Rechtszensierung behandelt, überschätzt das Abbruchrisiko um +7,14 pp — bei unveränderter <code>ROC-AUC</code>.</p>
      <div id="plot-cif" class="plot" style="min-height:320px;"></div>
    </div>
  </section>

  <!-- TAB 3: CAUSALITY -->
  <section id="panel-causal" class="panel">
    <div class="card">
      <h2>Interaktive 7-Stufen-Adjustierungsleiter (S00 Nullwelt vs. S01 Aktive Förderung)</h2>
      <p class="sub">Ziehen Sie den Regler von Stufe 0 (naiv) bis Stufe 6 (Orakel), um zu beobachten, wie die Mediator-Falle (Stufe 2) entsteht und warum <code>psychosozial</code> erst im Orakel oder per Instrumentvariable (<code>2SLS</code>) unverzerrt wird.</p>
      <div class="controls">
        <label>Szenario:
          <select id="ladder-world">
            <option value="S00_placebo_sharp_null" selected>S00 Scharfe Nullwelt (Wahrheit = 1,0000)</option>
            <option value="S01_baseline_active_effects">S01 Aktive Förderung (Schutz &lt; 1,00)</option>
          </select>
        </label>
        <label>Adjustierungsstufe:
          <input type="range" id="ladder-slider" min="0" max="6" step="1" value="4" />
          <strong id="ladder-label">Stufe 4</strong>
        </label>
      </div>
      <div id="plot-ladder" class="plot"></div>
    </div>
    <div class="grid-2">
      <div class="card">
        <h2>E-Value-Diagnose &amp; wahre Confounding-Stärke (AP 20.11)</h2>
        <p class="sub">VanderWeele &amp; Ding (2017) E-Values aus Beobachtungsdaten gegenüber dem tatsächlichen latenten Confounder-Bounding-Faktor <code>B</code> im Simulator.</p>
        <div id="evalue-table"></div>
      </div>
      <div class="card">
        <h2>Parametrische 16-Semester-g-Formula (AP 20.13)</h2>
        <p class="sub">Erster beobachtungsbasierter Schätzer auf dem <strong>exakt identischen 16-Semester-Estimand</strong> (<code>Welt A</code> freiwillig vs. <code>Welt B</code> kein Support).</p>
        <div id="gformula-table"></div>
      </div>
    </div>
  </section>

  <!-- TAB 4: ALLOCATION & FAIRNESS -->
  <section id="panel-alloc" class="panel">
    <div class="card">
      <h2>Interaktive 16-Zellen-Entscheidungskarte: Wann schlägt Uplift die 2-Variablen-Regel?</h2>
      <p class="sub">16 Welten (<code>4</code> Prüfungsrausch-Stufen × <code>4</code> Kanal-Mix-Stufen, je <code>R = 10</code> Seeds à <code>N = 20.000</code>). Grün = <code>DR-AIPW</code> vorn, Bernstein = einfache 2-Variablen-Regel vorn.</p>
      <div class="controls">
        <label>Budget:
          <select id="dm-budget">
            <option value="budget_5pct">5 % Kopfzahl</option>
            <option value="budget_10pct" selected>10 % Kopfzahl</option>
            <option value="budget_15pct">15 % Kopfzahl</option>
            <option value="budget_20pct">20 % Kopfzahl</option>
          </select>
        </label>
        <label>Prüfungsrauschen:
          <select id="dm-noise">
            <option value="0.5">0,5× (niedrig)</option>
            <option value="1.0" selected>1,0× (Baseline)</option>
            <option value="1.5">1,5× (hoch)</option>
            <option value="2.0">2,0× (sehr hoch)</option>
          </select>
        </label>
        <label>Kanal-Mix α (0 = fachlich, 1 = psychosozial):
          <select id="dm-alpha">
            <option value="0.0">0,00 (fachlich dominiert)</option>
            <option value="0.3333" selected>0,33 (ausgewogen)</option>
            <option value="0.6667">0,67 (überfachl./psych. stark)</option>
            <option value="1.0">1,00 (psychosozial dominiert)</option>
          </select>
        </label>
      </div>
      <div class="grid-2">
        <div id="plot-dm-heat" class="plot"></div>
        <div id="plot-dm-cell" class="plot"></div>
      </div>
    </div>
    <div class="card">
      <h2>Allokations-Fairness-Audit nach Subgruppen (R = 20 Seeds, AP 20.12)</h2>
      <p class="sub">Angebotsquoten (%) und verhinderte Nicht-Abschlüsse pro 1.000 Berechtigte je Subgruppe (inkl. geschützte-Merkmale-blinder Kontrolle).</p>
      <div class="controls">
        <label>Subgruppe:
          <select id="fair-group">
            <option value="erstakademiker" selected>Erstakademiker (1) vs. Akademiker-Elternhaus (0)</option>
            <option value="migrationshintergrund">Mit Migrationshintergrund (1) vs. ohne (0)</option>
          </select>
        </label>
        <label>Budget-Regime:
          <select id="fair-regime">
            <option value="headcount_10pct" selected>10 % Kopfzahl</option>
            <option value="headcount_20pct">20 % Kopfzahl</option>
            <option value="hour_budget_10pct_greedy">10 % Stundenbudget (Greedy)</option>
            <option value="hour_budget_10pct_knapsack">10 % Stundenbudget (Knapsack MILP)</option>
          </select>
        </label>
      </div>
      <div id="plot-fairness" class="plot"></div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap">
    <strong>DeepSupport</strong> (<span id="foot-ver">v5.14.0</span>) · Deterministisch kompiliert aus geprüften JSON-Artefakten (`scripts/build_static_site.py`) ·
    Quellcode &amp; vollständige Berichte im <a href="https://github.com/mAInbrAIn-wk/DeepHSSupport" target="_blank" rel="noopener">GitHub-Repository</a>.
  </div>
</footer>

<script>
let DATA = null;
const fmt = (v, d = 2) => (v === null || v === undefined || Number.isNaN(Number(v))) ? "—" : Number(v).toFixed(d).replace(".", ",");
const fmtSigned = (v, d = 2) => {
  if (v === null || v === undefined || Number.isNaN(Number(v))) return "—";
  const n = Number(v);
  return (n > 0 ? "+" : "") + n.toFixed(d).replace(".", ",");
};

const RUNG_META = [
  ["rung_0_naive_unadjusted", "Stufe 0: Naiv (unadjustiert)"],
  ["rung_1_static_blind_hzb_erwerb", "Stufe 1: Nur statisch (HZB + Erwerb)"],
  ["rung_2_contemporaneous_mediator_trap", "Stufe 2: Gleichzeitig t (Mediator-Falle!)"],
  ["rung_3_dynamic_gradeblind_prev", "Stufe 3: Dynamisch t-1 (notenblind)"],
  ["rung_4_dynamic_standard_prev", "Stufe 4: Dynamisch t-1 (standard)"],
  ["rung_5_dynamic_standard_cum", "Stufe 5: Dynamisch kumulativ (standard)"],
  ["rung_6_dynamic_oracle_latent", "Stufe 6: Dynamisches Orakel (latente Zustände)"]
];

function switchTab(tabId) {
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === tabId));
  document.querySelectorAll("section.panel").forEach(p => p.classList.toggle("active", p.id === "panel-" + tabId));
  window.dispatchEvent(new Event("resize"));
}

function renderSimulator() {
  const sim = DATA.simulator;
  const nc = sim.noncompletion_rates_h16 || {};
  const arr = sim.knockout_arr_pp || {};
  const ps = sim.principal_stratification || {};
  const st = ps.strata || {};

  document.getElementById("sim-kpis").innerHTML = `
    <div class="kpi"><div class="k-lbl">Welt B → Welt A (16 Sem.)</div><div class="k-val">${fmt(nc.B * 100, 2)} % → ${fmt(nc.A * 100, 2)} %</div><div class="k-note">Gesamt-ARR ${fmtSigned(arr.total_A_vs_B, 2)} pp (RR ${fmt((sim.knockout_rr || {}).total_A_vs_B, 4)})</div></div>
    <div class="kpi" style="border-color:var(--blue)"><div class="k-lbl">Gerettet (Helped) vs. Geschädigt (Hurt)</div><div class="k-val">${(st.rescued_compliers || {}).n || "—"} vs. ${(st.harmed_defiers || {}).n || "—"}</div><div class="k-note">von 50.000 Personen (Netto +${((st.rescued_compliers || {}).n || 0) - ((st.harmed_defiers || {}).n || 0)} Abschlüsse)</div></div>
    <div class="kpi" style="border-color:var(--amber)"><div class="k-lbl">Verweildauer-Paradoxon (Doomed)</div><div class="k-val">${fmtSigned((st.always_dropouts || {}).mean_delta_A_minus_B, 2)} Sem.</div><div class="k-note">Individuell länger trotz ${fmtSigned(ps.naive_unstratified_diff_A_minus_B, 2)} Sem. im Aggregat</div></div>
  `;

  const selW = document.getElementById("world-select").value;
  const worlds = ["B", "I", "C", "D", "E", "A"];
  const labels = {
    A: "Welt A (freiwillig)", B: "Welt B (kein Support)", I: "Welt I (RCT-Raten)",
    C: "Welt C (ohne Fachl.)", D: "Welt D (ohne Überf.)", E: "Welt E (ohne Psych.)"
  };
  const vals = worlds.map(w => (nc[w] || 0) * 100);
  const cols = worlds.map(w => w === selW ? "#0f766e" : (w === "B" ? "#64748b" : "#94a3b8"));
  const ts = (sim.three_state_breakdown || {})[selW] || {};
  document.getElementById("world-detail").innerHTML =
    `<strong>${labels[selW] || selW}:</strong> Nicht-Abschluss <strong>${fmt((nc[selW] || 0) * 100, 2)} %</strong> · Abschluss ${(ts.abschluss || {}).n || "—"} · Abbruch ${(ts.beobachteter_abbruch || {}).n || "—"} · Aktiv am Horizont ${(ts.aktiv_am_horizont || {}).n || "—"}`;

  Plotly.newPlot("plot-worlds", [{
    type: "bar",
    x: worlds.map(w => labels[w]),
    y: vals,
    marker: { color: cols },
    text: vals.map(v => fmt(v, 2) + " %"),
    textposition: "outside"
  }], {
    title: { text: "Nicht-Abschlussquote bis Semester 16 je Welt (%)", font: { size: 14 } },
    yaxis: { range: [0, 42], title: "Nicht-Abschluss (%)" },
    margin: { t: 44, b: 70, l: 52, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const sNames = ["Immune (A=0, B=0)", "Doomed (A=1, B=1)", "Helped (B=1 → A=0)", "Hurt (B=0 → A=1)"];
  const sCounts = [
    (st.always_graduates || {}).n || 0,
    (st.always_dropouts || {}).n || 0,
    (st.rescued_compliers || {}).n || 0,
    (st.harmed_defiers || {}).n || 0
  ];
  Plotly.newPlot("plot-strata", [{
    type: "bar",
    orientation: "h",
    y: sNames.slice().reverse(),
    x: sCounts.slice().reverse(),
    marker: { color: ["#d97706", "#059669", "#dc2626", "#64748b"] },
    text: sCounts.slice().reverse().map(n => n.toLocaleString("de-DE")),
    textposition: "outside"
  }], {
    title: { text: "Vier Outcome-Response-Typen (Greenland & Robins, 1986)", font: { size: 14 } },
    xaxis: { title: "Studierende (N = 50.000)", range: [0, 38500] },
    margin: { t: 44, b: 48, l: 155, r: 45 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const cA = (sim.cases || {}).case_A_high_exante_realized_miss || {};
  const cB = (sim.cases || {}).case_B_low_exante_realized_lucky_rescue || {};
  document.getElementById("case-cards").innerHTML = `
    <div class="kpi" style="border-color:var(--red)">
      <div class="k-lbl">Fall A · ${cA.studierenden_id || "—"} (Ex-ante Rang #${cA.exante_oracle_rank || "—"})</div>
      <div class="k-val">Ex-ante CATE: ${fmtSigned(cA.exante_cate_pp, 1)} pp → Realisiert: ${cA.realized_gain_g_i}</div>
      <div class="k-note">Sem. 1–2: Note ${fmt(cA.gpa_s1s2, 2)}, ${cA.fails_s1s2} Fehlversuche, ${fmt(cA.cp_s1s2, 0)} CP · Gerettet in ${fmt(cA.expected_rescues_out_of_K, 0)}/20 Zukunftsreplikaten, aber im realisierten Lauf in beiden Welten nach Sem. ${cA.realized_dur_A_sem} abgebrochen.</div>
    </div>
    <div class="kpi" style="border-color:var(--accent)">
      <div class="k-lbl">Fall B · ${cB.studierenden_id || "—"} (Ex-ante Rang #${cB.exante_oracle_rank || "—"})</div>
      <div class="k-val">Ex-ante CATE: ${fmtSigned(cB.exante_cate_pp, 1)} pp → Realisiert: +${cB.realized_gain_g_i}</div>
      <div class="k-note">Sem. 1–2: Note ${fmt(cB.gpa_s1s2, 2)}, ${cB.fails_s1s2} Fehlversuch, ${fmt(cB.cp_s1s2, 0)} CP · Nur in ${fmt(cB.expected_rescues_out_of_K, 0)}/20 Zukunftsreplikaten gerettet, aber im realisierten Lauf in Welt A Abschluss (Sem. ${cB.realized_dur_A_sem}) statt Abbruch in Welt B (Sem. ${cB.realized_dur_B_sem}).</div>
    </div>
  `;
}

function renderPrediction() {
  const uci = DATA.prediction.uci_anchor;
  const ep = document.getElementById("uci-endpoint").value;
  const sc = document.getElementById("uci-scope").value;
  const block = (((uci || {}).binary_endpoints || {})[ep] || {})[sc] || {};
  const keys = ["admin_rule_2var_academic", "logistic_regression", "hist_gbdt", "xgboost", "mlp_tabular"];
  const names = ["2-Var-Regel", "LogReg", "HistGBDT", "XGBoost", "Tabular-MLP"];
  const aucs = keys.map(k => (block[k] || {}).roc_auc);
  const bsss = keys.map(k => (block[k] || {}).brier_skill_score);

  Plotly.newPlot("plot-uci-bars", [
    { type: "bar", name: "ROC-AUC (Sortierung)", x: names, y: aucs, marker: { color: "#0284c7" }, text: aucs.map(v => fmt(v, 3)), textposition: "outside" },
    { type: "bar", name: "BSS (Kalibrierung)", x: names, y: bsss, marker: { color: "#0f766e" }, text: bsss.map(v => fmt(v, 3)), textposition: "outside" }
  ], {
    barmode: "group",
    title: { text: "UCI Realdaten: Diskrimination vs. Kalibrierung", font: { size: 14 } },
    yaxis: { range: [0, 1.05] },
    legend: { orientation: "h", y: -0.22 },
    margin: { t: 44, b: 68, l: 46, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const makeRelTrace = (key, name, color, dash) => {
    const bins = ((block[key] || {}).reliability_bins_10 || []).filter(b => b.n > 0 && b.mean_pred !== null);
    return {
      type: "scatter", mode: "lines+markers", name: `${name} (ECE ${fmt((block[key] || {}).ece_10bin, 3)})`,
      x: bins.map(b => b.mean_pred * 100), y: bins.map(b => b.obs_rate * 100),
      line: { color, width: 2.5, dash: dash || "solid" }
    };
  };
  Plotly.newPlot("plot-uci-cal", [
    { type: "scatter", mode: "lines", name: "Perfekte Kalibrierung", x: [0, 100], y: [0, 100], line: { color: "#0f172a", dash: "dash", width: 1.3 } },
    makeRelTrace("xgboost", "XGBoost", "#059669"),
    makeRelTrace("logistic_regression", "LogReg", "#6366f1", "dot"),
    makeRelTrace("admin_rule_2var_academic", "2-Var-Regel", "#d97706", "dash")
  ], {
    title: { text: "Kalibrierungskurve (10 Bins, UCI)", font: { size: 14 } },
    xaxis: { title: "Vorhergesagtes Risiko (%)", range: [0, 102] },
    yaxis: { title: "Beobachtete Quote (%)", range: [0, 102] },
    legend: { orientation: "h", y: -0.24 },
    margin: { t: 44, b: 74, l: 52, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const cif = DATA.prediction.deepsurv_cif || {};
  const obs = (cif.dropout_prevalence_pi0 || 0) * 100;
  const nav = ((cif.naive_net_risk_calibration || {}).mean_predicted_risk || 0) * 100;
  const cfm = ((cif.cif_calibration || {}).mean_predicted_risk || 0) * 100;
  Plotly.newPlot("plot-cif", [
    {
      type: "bar",
      x: ["Beobachtete Basisrate π₀", "DeepSurv naiv (Abschluss zensiert)", "DeepSurv Competing-Risk (CIF)"],
      y: [obs, nav, cfm],
      marker: { color: ["#0f172a", "#dc2626", "#059669"] },
      text: [obs, nav, cfm].map(v => fmt(v, 2) + " %"),
      textposition: "outside"
    }
  ], {
    title: { text: `Mittlere Risiko-Prognose (τ = 16): Naiv BSS ${fmt((cif.naive_net_risk_calibration || {}).brier_skill_score, 4)} → CIF BSS ${fmt((cif.cif_calibration || {}).brier_skill_score, 4)}`, font: { size: 14 } },
    yaxis: { title: "Abbruchwahrscheinlichkeit (%)", range: [0, 35] },
    margin: { t: 44, b: 56, l: 54, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });
}

function renderCausality() {
  const sel = DATA.causality.selection_ladder || {};
  const worldKey = document.getElementById("ladder-world").value;
  const idx = parseInt(document.getElementById("ladder-slider").value, 10);
  const [rungKey, rungLabel] = RUNG_META[idx];
  document.getElementById("ladder-label").textContent = rungLabel;

  const block = (sel[worldKey] || {})[rungKey] || {};
  const channels = ["fachlich", "ueberfachlich", "psychosozial"];
  const chLabels = ["Fachlich (30 h)", "Überfachlich (10 h)", "Psychosozial (5–15 h)"];
  const traces = [];
  if (idx === 0) {
    const vals = channels.map(c => (block.naive_rr || {})[c]);
    traces.push({ type: "bar", name: "Naives RR", x: chLabels, y: vals, marker: { color: "#dc2626" }, text: vals.map(v => fmt(v, 3)), textposition: "outside" });
  } else {
    const specs = [
      ["extended_cox_hr", "Extended Cox (HR)", "#6366f1"],
      ["msm_cloglog_hr", "MSM / IPTW (HR)", "#0891b2"],
      ["robinson_dml_rr", "Robinson-DML (RR)", "#0f766e"]
    ];
    for (const [ek, el, ec] of specs) {
      const vals = channels.map(c => (block[ek] || {})[c]);
      traces.push({ type: "bar", name: el, x: chLabels, y: vals, marker: { color: ec }, text: vals.map(v => fmt(v, 3)), textposition: "outside" });
    }
  }
  Plotly.newPlot("plot-ladder", traces, {
    barmode: "group",
    title: { text: `${rungLabel} — ${worldKey === "S00_placebo_sharp_null" ? "S00 Nullwelt (Ziel = 1,00)" : "S01 Aktive Förderung (Schutz < 1,00)"}`, font: { size: 14 } },
    yaxis: { title: "Risiko- / Hazard-Verhältnis", range: [0.6, idx === 0 ? 2.4 : 1.35] },
    shapes: [{ type: "line", x0: -0.5, x1: 2.5, y0: 1.0, y1: 1.0, line: { color: "#0f172a", width: 1.8, dash: "dash" } }],
    legend: { orientation: "h", y: -0.2 },
    margin: { t: 44, b: 64, l: 56, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  // E-Value Tabelle
  const ev = (DATA.causality.evalues || {}).psychosozial_diagnostic_verdict || {};
  const tc = ((DATA.causality.evalues || {}).true_simulator_confounding || {});
  const cc = tc.contrast_channels_given_X_std || {};
  document.getElementById("evalue-table").innerHTML = `
    <table>
      <thead><tr><th>Größe (psychosozial)</th><th class="num">Wert</th><th>Einordnung</th></tr></thead>
      <tbody>
        <tr><td>S01 DML(standard) RR</td><td class="num">${fmt(ev.dml_standard_s01_rr, 4)}</td><td>E-Value = <strong>${fmt(ev.dml_standard_s01_evalue_point, 2)}</strong> (KI-Grenze: ${fmt(ev.dml_standard_s01_evalue_ci_bound, 2)})</td></tr>
        <tr><td>S00 Placebo DML(standard) RR</td><td class="num">${fmt(ev.dml_standard_s00_placebo_rr, 4)}</td><td>Scheinrisiko (E-Value = ${fmt(ev.dml_standard_s00_placebo_evalue_point, 2)})</td></tr>
        <tr><td>Wahres Confounding (SI &lt; 0,35 | X)</td><td class="num">B = ${fmt(ev.true_crisis_confounder_bounding_factor, 4)}</td><td>RR<sub>U→A</sub> = ${fmt(ev.true_crisis_confounder_rr_ua, 2)} · RR<sub>U→Y</sub> = ${fmt(ev.true_crisis_confounder_rr_uy, 2)}</td></tr>
        <tr><td>Kontrast: fachlich (Note &gt; 3,5 | X)</td><td class="num">B = ${fmt((cc.fachlich_erwartete_note_gt_3_5 || {}).ding_vanderweele_bounding_factor, 4)}</td><td><span class="pill pill-ok">durch X_std abgedeckt</span></td></tr>
        <tr><td>Encouragement-IV (2SLS, R=100)</td><td class="num">${fmtSigned((((DATA.causality.iv_reference || {}).estimates || {}).twosls_adjusted || {}).effect_pp, 2)} pp</td><td>Wahrheit: ${fmtSigned(((DATA.causality.iv_reference || {}).ground_truth || {}).true_treatment_late_pp, 2)} pp (Cov. ${fmt((((DATA.causality.iv_multiseed || {}).estimators || {}).twosls_adjusted || {}).coverage_95_pct, 1)} %)</td></tr>
      </tbody>
    </table>
  `;

  // g-Formula Tabelle
  const gf = DATA.causality.parametric_gformula || {};
  const ggt = gf.ground_truth_reference || {};
  const gstd = (gf.modes || {}).standard || {};
  const gora = (gf.modes || {}).oracle || {};
  document.getElementById("gformula-table").innerHTML = `
    <table>
      <thead><tr><th>16-Sem.-Regime (Welt A vs. B)</th><th class="num">Nat. Verlauf A</th><th class="num">Kein Support B</th><th class="num">ARR (pp)</th><th class="num">RR (95%-KI)</th></tr></thead>
      <tbody>
        <tr><td><strong>Simulator-Wahrheit (exact match)</strong></td><td class="num">${fmt(ggt.world_A_noncomp_pct, 2)} %</td><td class="num">${fmt(ggt.world_B_noncomp_pct, 2)} %</td><td class="num"><strong>${fmtSigned(ggt.total_arr_pp, 2)}</strong></td><td class="num"><strong>${fmt(ggt.total_rr, 4)}</strong></td></tr>
        <tr><td>Param. g-Formula (<code>standard</code>)</td><td class="num">${fmt((gstd.natural_course_validation || {}).estimated_world_A_noncomp_pct, 2)} %</td><td class="num">${fmt((gstd.counterfactual_no_support_B || {}).estimated_world_B_noncomp_pct, 2)} %</td><td class="num">${fmtSigned((gstd.total_regime_A_vs_B || {}).estimated_arr_pp, 2)}</td><td class="num">${fmt((gstd.total_regime_A_vs_B || {}).estimated_rr, 4)} [${fmt(((gstd.total_regime_A_vs_B || {}).ci95_rr || [])[0], 3)}; ${fmt(((gstd.total_regime_A_vs_B || {}).ci95_rr || [])[1], 3)}]</td></tr>
        <tr><td>Param. g-Formula (<code>oracle</code>)</td><td class="num">${fmt((gora.natural_course_validation || {}).estimated_world_A_noncomp_pct, 2)} %</td><td class="num">${fmt((gora.counterfactual_no_support_B || {}).estimated_world_B_noncomp_pct, 2)} %</td><td class="num">${fmtSigned((gora.total_regime_A_vs_B || {}).estimated_arr_pp, 2)}</td><td class="num">${fmt((gora.total_regime_A_vs_B || {}).estimated_rr, 4)} [${fmt(((gora.total_regime_A_vs_B || {}).ci95_rr || [])[0], 3)}; ${fmt(((gora.total_regime_A_vs_B || {}).ci95_rr || [])[1], 3)}]</td></tr>
      </tbody>
    </table>
  `;
}

function renderAllocation() {
  const dm = DATA.allocation.decision_map || {};
  const bKey = document.getElementById("dm-budget").value;
  const selNoise = parseFloat(document.getElementById("dm-noise").value);
  const selAlpha = parseFloat(document.getElementById("dm-alpha").value);
  const noises = dm.noise_scales || [0.5, 1.0, 1.5, 2.0];
  const alphas = dm.channel_mix_alphas || [0.0, 0.3333, 0.6667, 1.0];
  const cells = Object.values(dm.cells || {});

  const zMat = noises.map(n => alphas.map(a => {
    const c = cells.find(x => Math.abs(x.noise_scale - n) < 1e-3 && Math.abs(x.channel_mix_alpha - a) < 1e-3);
    return c && c.budgets[bKey] ? c.budgets[bKey].delta_dr_minus_admin : null;
  }));

  Plotly.newPlot("plot-dm-heat", [{
    type: "heatmap",
    z: zMat,
    x: alphas.map(a => "α = " + fmt(a, 2)),
    y: noises.map(n => fmt(n, 1) + "×"),
    colorscale: [[0, "#d97706"], [0.5, "#f8fafc"], [1, "#0f766e"]],
    zmid: 0,
    text: zMat.map(row => row.map(v => fmtSigned(v, 2))),
    texttemplate: "%{text}",
    colorbar: { title: "Δ / 1.000" }
  }], {
    title: { text: "Δ (DR-AIPW − 2-Var-Regel) pro 1.000 Berechtigte", font: { size: 14 } },
    xaxis: { title: "Kanal-Mix α" },
    yaxis: { title: "Prüfungsrauschen" },
    margin: { t: 44, b: 56, l: 64, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const cur = cells.find(x => Math.abs(x.noise_scale - selNoise) < 1e-3 && Math.abs(x.channel_mix_alpha - selAlpha) < 1e-3);
  const sMap = (cur && cur.budgets[bKey] && cur.budgets[bKey].strategies) || {};
  const sKeys = ["random_lottery", "admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate", "pilot_regime_cate"];
  const sLbls = ["Zufall", "2-Var-Regel", "ML-Risiko", "T-Learner", "DR-AIPW", "50/50-Pilot"];
  const sVals = sKeys.map(k => (sMap[k] || {}).mean);
  const sCols = ["#94a3b8", "#d97706", "#dc2626", "#2563eb", "#0f766e", "#7c3aed"];

  Plotly.newPlot("plot-dm-cell", [{
    type: "bar",
    x: sLbls,
    y: sVals,
    marker: { color: sCols },
    text: sVals.map(v => fmt(v, 1)),
    textposition: "outside"
  }], {
    title: { text: `Gewählte Zelle (${fmt(selNoise, 1)}× Rauschen, α = ${fmt(selAlpha, 2)}): Verhindert / 1.000`, font: { size: 14 } },
    yaxis: { title: "Verhinderte Nicht-Abschlüsse / 1.000", rangemode: "tozero" },
    margin: { t: 44, b: 64, l: 56, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  // Fairness Chart
  const fair = DATA.allocation.fairness || {};
  const fg = document.getElementById("fair-group").value;
  const fr = document.getElementById("fair-regime").value;
  const fReg = (fair.regimes || {})[fr] || {};
  const fPols = Object.keys(fReg);
  const fLblMap = {
    admin_rule_2var: "2-Var-Regel",
    ml_risk_score: "ML-Risiko",
    ml_risk_score_blind: "ML-Risiko (blind)",
    t_learner_cate: "T-Learner",
    dr_aipw_cate: "DR-AIPW",
    dr_aipw_cate_blind: "DR-AIPW (blind)",
    pilot_regime_cate: "50/50-Pilot",
    oracle_features_paired_learner: "Orakel-Lerner"
  };
  const gEnc = (fair.group_encoding || {})[fg] || { group_0: "Gruppe 0", group_1: "Gruppe 1" };
  const g0Rates = fPols.map(p => ((((fReg[p] || {})[fg] || {}).group_0 || {}).offer_rate_pct || {}).mean);
  const g1Rates = fPols.map(p => ((((fReg[p] || {})[fg] || {}).group_1 || {}).offer_rate_pct || {}).mean);

  Plotly.newPlot("plot-fairness", [
    { type: "bar", name: `${gEnc.group_0} — Angebotsquote (%)`, x: fPols.map(p => fLblMap[p] || p), y: g0Rates, marker: { color: "#64748b" }, text: g0Rates.map(v => fmt(v, 1) + " %"), textposition: "outside" },
    { type: "bar", name: `${gEnc.group_1} — Angebotsquote (%)`, x: fPols.map(p => fLblMap[p] || p), y: g1Rates, marker: { color: "#0f766e" }, text: g1Rates.map(v => fmt(v, 1) + " %"), textposition: "outside" }
  ], {
    barmode: "group",
    title: { text: `Angebotsquoten je Subgruppe (${fg}, R = ${fair.n_seeds || 20} Seeds)`, font: { size: 14 } },
    yaxis: { title: "Anteil mit Förderangebot (%)", rangemode: "tozero" },
    legend: { orientation: "h", y: -0.22 },
    margin: { t: 44, b: 74, l: 56, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });
}

async function init() {
  const res = await fetch("data.json");
  DATA = await res.json();
  document.getElementById("meta-ver").textContent = "v" + (DATA.meta.package_version || "5.14.0");
  document.getElementById("foot-ver").textContent = "v" + (DATA.meta.package_version || "5.14.0");

  document.querySelectorAll(".tab-btn").forEach(btn => btn.addEventListener("click", () => switchTab(btn.dataset.tab)));
  document.getElementById("world-select").addEventListener("change", renderSimulator);
  document.getElementById("uci-endpoint").addEventListener("change", renderPrediction);
  document.getElementById("uci-scope").addEventListener("change", renderPrediction);
  document.getElementById("ladder-world").addEventListener("change", renderCausality);
  document.getElementById("ladder-slider").addEventListener("input", renderCausality);
  document.getElementById("dm-budget").addEventListener("change", renderAllocation);
  document.getElementById("dm-noise").addEventListener("change", renderAllocation);
  document.getElementById("dm-alpha").addEventListener("change", renderAllocation);
  document.getElementById("fair-group").addEventListener("change", renderAllocation);
  document.getElementById("fair-regime").addEventListener("change", renderAllocation);

  renderSimulator();
  renderPrediction();
  renderCausality();
  renderAllocation();
}

window.addEventListener("DOMContentLoaded", init);
</script>
</body>
</html>
"""


def main() -> None:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    bundle = build_data_bundle()
    data_path = SITE_DIR / "data.json"
    html_path = SITE_DIR / "index.html"
    data_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    html_path.write_text(HTML_TEMPLATE, encoding="utf-8")
    print(f"[OK] Statische Website gebaut: {html_path} ({html_path.stat().st_size} B) & {data_path} ({data_path.stat().st_size} B)")


if __name__ == "__main__":
    main()
