"""
AP 21.7 — Geführter Ergebnisexplorer (`docs/site/index.html`) auf Basis einer einzigen Quelle
=============================================================================================
Liest **ausschließlich** das maschinell geprüfte Ergebnisregister `docs/site/results_registry.json`
(erzeugt durch `scripts/build_results_registry.py`) und baut daraus den statischen, serverlosen
3-Ansichten-Ergebnisexplorer (`docs/site/index.html`):

  1. Ansicht 1 — Wer ist gefährdet? (Risiko & Kalibrierung: UCI-Realdaten, Ohne-Noten-Vergleich, DeepSurv-CIF)
  2. Ansicht 2 — Was bewirkt das Angebot? (Interaktive 2×2-Matrix mit Beobachter-Schalter, skalengetrennte
     Adjustierungsleiter RR vs. HR, E-Values, IV-2SLS, 16-Sem.-g-Formula)
  3. Ansicht 3 — Wem einen Platz anbieten? (Differenz zur 2-Variablen-Regel pro 1.000 Berechtigte,
     diskrete Budgetstufen 5/10/15/20 %, Kopfzahl R=50 vs. Stundenbudget R=20,
     Unsicherheits-Umschalter Mittelwert-KI vs. Kohorten-Quantile p2,5–p97,5,
     Pilot/Referenzen per Opt-in, Fairness- & Knapsack-Drill-down)

Ausführung:
    $env:PYTHONPATH = "src"
    C:\\GitHub_public\\.venv\\Scripts\\python.exe scripts/build_results_registry.py
    C:\\GitHub_public\\.venv\\Scripts\\python.exe scripts/build_static_site.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

SITE_DIR = REPO_ROOT / "docs" / "site"
REGISTRY_PATH = SITE_DIR / "results_registry.json"


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>DeepSupport — Geführter 4-Ansichten-Ergebnisexplorer (Risiko · Wirkung · Vergabe · Einzelfälle)</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js" defer></script>
  <script src="results_registry.js"></script>
  <style>
    :root {
      --bg: #f8fafc;
      --card: #ffffff;
      --ink: #0f172a;
      --muted: #475569;
      --border: #e2e8f0;
      --accent: #0f766e;
      --accent-dark: #115e59;
      --accent-soft: #f0fdfa;
      --blue: #2563eb;
      --amber: #b45309;
      --amber-bg: #fffbeb;
      --amber-border: #f59e0b;
      --red: #dc2626;
      --green: #059669;
      --slate: #64748b;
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
      padding: 2rem 1.25rem 1.65rem;
    }
    .wrap { max-width: 1160px; margin: 0 auto; }
    header h1 { margin: 0 0 0.45rem; font-size: clamp(1.45rem, 2.7vw, 2.05rem); letter-spacing: -0.02em; }
    header p.lead { margin: 0 0 0.95rem; color: #cbd5e1; max-width: 840px; font-size: 1rem; }
    .banner {
      background: rgba(254, 243, 199, 0.14);
      border: 1px solid rgba(251, 191, 36, 0.45);
      border-radius: 8px;
      padding: 0.7rem 1rem;
      font-size: 0.89rem;
      color: #fef3c7;
    }
    .banner code { background: rgba(15, 23, 42, 0.35); padding: 0.08rem 0.32rem; border-radius: 4px; color: #fef9c3; }
    nav.tabs {
      position: sticky;
      top: 0;
      z-index: 20;
      background: #ffffff;
      border-bottom: 1px solid var(--border);
      box-shadow: 0 1px 4px rgba(15,23,42,0.04);
    }
    nav.tabs .wrap { display: flex; flex-wrap: wrap; gap: 0.45rem; padding: 0.6rem 1.25rem; align-items: center; }
    .tab-btn {
      border: 1px solid var(--border);
      background: #f8fafc;
      color: var(--ink);
      border-radius: 999px;
      padding: 0.5rem 1.05rem;
      font-size: 0.92rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .tab-btn:hover { border-color: var(--accent); color: var(--accent-dark); }
    .tab-btn.active { background: var(--accent); color: #ffffff; border-color: var(--accent); }
    .nav-meta { margin-left: auto; font-size: 0.82rem; color: var(--muted); }
    main { padding: 1.4rem 1.25rem 3.2rem; }
    section.panel { display: none; }
    section.panel.active { display: block; }
    .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 1.15rem; }
    .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 0.95rem; margin-bottom: 1rem; }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.2rem 1.3rem;
      box-shadow: 0 1px 2px rgba(15,23,42,0.03);
      margin-bottom: 1.2rem;
    }
    .card h2 { margin: 0 0 0.35rem; font-size: 1.2rem; }
    .card h3 { margin: 0 0 0.4rem; font-size: 1.02rem; }
    .lead-interpret {
      background: var(--accent-soft);
      border-left: 4px solid var(--accent);
      border-radius: 6px;
      padding: 0.72rem 0.95rem;
      margin: 0.65rem 0 1rem;
      font-size: 0.93rem;
      color: #134e4a;
    }
    .dont-conclude {
      background: var(--amber-bg);
      border: 1px solid var(--amber-border);
      border-left: 4px solid var(--amber);
      border-radius: 8px;
      padding: 0.8rem 1rem;
      margin-top: 1rem;
      font-size: 0.88rem;
      color: #78350f;
    }
    .dont-conclude strong { color: #92400e; display: block; margin-bottom: 0.25rem; }
    .dont-conclude ul { margin: 0.25rem 0 0 1.1rem; padding: 0; }
    .dont-conclude li { margin-bottom: 0.2rem; }
    .sub { color: var(--muted); font-size: 0.9rem; margin: 0 0 0.85rem; }
    .controls {
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem 1.1rem;
      align-items: center;
      background: #f1f5f9;
      border-radius: 8px;
      padding: 0.72rem 0.95rem;
      margin-bottom: 1rem;
    }
    .ctrl-group { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem; font-size: 0.86rem; font-weight: 600; color: var(--ink); }
    .seg-btn {
      border: 1px solid #cbd5e1;
      background: #ffffff;
      color: var(--ink);
      border-radius: 6px;
      padding: 0.34rem 0.72rem;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
    }
    .seg-btn.active { background: var(--accent); color: #ffffff; border-color: var(--accent); }
    .seg-btn.warn.active { background: var(--amber); border-color: var(--amber); color: #ffffff; }
    .toggle-chk { display: inline-flex; align-items: center; gap: 0.38rem; font-size: 0.84rem; font-weight: 500; cursor: pointer; }
    .badge {
      display: inline-block;
      padding: 0.14rem 0.55rem;
      border-radius: 999px;
      font-size: 0.77rem;
      font-weight: 700;
      vertical-align: middle;
    }
    .badge-teal { background: #ccfbf1; color: #115e59; }
    .badge-amber { background: #fef3c7; color: #92400e; }
    .badge-slate { background: #e2e8f0; color: #334155; }
    .kpi { border-left: 4px solid var(--accent); padding: 0.68rem 0.9rem; background: #f8fafc; border-radius: 8px; }
    .kpi .k-lbl { font-size: 0.77rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
    .kpi .k-val { font-size: 1.35rem; font-weight: 700; margin-top: 0.15rem; }
    .kpi .k-note { font-size: 0.81rem; color: var(--muted); margin-top: 0.15rem; }
    .plot { width: 100%; min-height: 350px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.86rem; margin-top: 0.6rem; }
    th, td { padding: 0.45rem 0.58rem; border-bottom: 1px solid var(--border); text-align: left; }
    th { background: #f8fafc; font-weight: 700; color: #334155; }
    td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
    details.proof, details.drill {
      margin-top: 0.85rem;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: #f8fafc;
      padding: 0.55rem 0.85rem;
    }
    details.proof summary, details.drill summary {
      cursor: pointer;
      font-weight: 600;
      font-size: 0.88rem;
      color: #1e293b;
    }
    .matrix-grid {
      display: grid;
      grid-template-columns: 140px 1fr 1fr 110px;
      gap: 0.55rem;
      align-items: stretch;
      margin: 0.8rem 0;
    }
    .m-hdr { font-size: 0.82rem; font-weight: 700; color: #334155; display: flex; align-items: center; justify-content: center; text-align: center; padding: 0.35rem; }
    .m-cell {
      border-radius: 8px;
      padding: 0.85rem 0.7rem;
      text-align: center;
      border: 1.5px solid var(--border);
      background: #ffffff;
      transition: all 0.2s ease;
    }
    .m-cell.helped { background: #dcfce7; border-color: #059669; }
    .m-cell.hurt { background: #fef3c7; border-color: #d97706; }
    .m-cell.doomed { background: #fef2f2; border-color: #fca5a5; }
    .m-cell.hidden-obs { background: #e2e8f0; border-style: dashed; border-color: #94a3b8; color: #475569; }
    .m-num { font-size: 1.45rem; font-weight: 700; }
    .m-lbl { font-size: 0.82rem; font-weight: 600; margin-top: 0.15rem; }
    .m-sub { font-size: 0.76rem; color: var(--muted); margin-top: 0.12rem; }
    .m-marg { background: #f1f5f9; border-radius: 8px; padding: 0.55rem; text-align: center; font-size: 0.82rem; display: flex; flex-direction: column; justify-content: center; }
    .unc-callout {
      background: #eef2ff;
      border: 1px solid #c7d2fe;
      border-radius: 8px;
      padding: 0.65rem 0.9rem;
      font-size: 0.87rem;
      color: #1e1b4b;
      margin-bottom: 0.85rem;
    }
    select { padding: 0.32rem 0.55rem; border-radius: 6px; border: 1px solid #cbd5e1; background: #fff; font-size: 0.85rem; }
    footer {
      border-top: 1px solid var(--border);
      padding: 1.25rem;
      color: var(--muted);
      font-size: 0.84rem;
      background: #ffffff;
    }
    footer a { color: var(--accent); text-decoration: none; font-weight: 600; }
    @media (max-width: 720px) {
      .matrix-grid { grid-template-columns: 95px 1fr 1fr 82px; font-size: 0.8rem; }
      .m-num { font-size: 1.15rem; }
    }
  </style>
</head>
<body>
<header>
  <div class="wrap">
    <h1>DeepSupport — Geführter Ergebnisexplorer</h1>
    <p class="lead">
      Drei getrennte Fragen für die Hochschulpraxis, gespeist aus einem einzigen maschinell geprüften Ergebnisregister
      (<code>results_registry.json</code>): <strong>Wer ist gefährdet?</strong> · <strong>Was bewirkt das Angebot?</strong> ·
      <strong>Wem sollte man bei knappem Budget einen Platz anbieten?</strong>
    </p>
    <div class="banner">
      <strong>Epistemische Einordnung:</strong> Alle Simulatorwerte stammen aus dem synthetischen Methodenlabor
      (<code>DGP V5.1</code>, Release <code id="meta-ver">v5.15.0</code>) mit bekannter kontrafaktischer Wahrheit — keine empirische Wirkungsstudie.
      Ansicht 1 enthält zusätzlich den externen Realdaten-Anker auf dem öffentlichen UCI-Hochschuldatensatz (<em>Realinho et al., 2022</em>, <code>N = 4.424</code>).
    </div>
  </div>
</header>

<nav class="tabs" aria-label="Vier Ansichten">
  <div class="wrap">
    <button class="tab-btn active" data-tab="risk">1. Wer ist gefährdet? (Risiko)</button>
    <button class="tab-btn" data-tab="effect">2. Was bewirkt das Angebot? (Wirkung)</button>
    <button class="tab-btn" data-tab="alloc">3. Wem einen Platz anbieten? (Vergabe)</button>
    <button class="tab-btn" data-tab="cases">4. Eine Person, zwei Welten (Verläufe)</button>
    <span class="nav-meta" id="registry-meta">Register wird geladen …</span>
  </div>
</nav>

<main class="wrap">
  <!-- Kompakte Orientierung zu den 3 Kernwelten -->
  <details class="drill" style="margin-top:0;margin-bottom:1.15rem;background:#ffffff;">
    <summary>Orientierung: Die drei Kernwelten des Simulators (B · A · B_t2) &amp; archivierte Dash-Einzelansicht</summary>
    <div style="margin-top:0.65rem;font-size:0.88rem;color:#334155;">
      <p style="margin:0 0 0.5rem;">
        Alle Simulator-Ergebnisse beruhen auf identischen synthetischen Studierenden mit synchronisiertem Prüfungsrauschen:
        <strong>Welt B</strong> (kein Angebot ab Sem. 1), <strong>Welt A</strong> (freiwilliges Angebot ab Sem. 1) und
        <strong>Welt B_t2</strong> (identische Vorgeschichte bis Ende Semester 2, ab Semester 3 abgeschaltet — die faire Referenz für Platzentscheidungen nach Semester 2).
      </p>
      <div class="grid-3" id="core-worlds-kpis" style="margin-bottom:0.4rem;"></div>
      <p style="margin:0.35rem 0 0;font-size:0.82rem;color:#64748b;">
        Hinweis: Für lokale Survival-Kurven einzelner Studierender existiert zusätzlich das archivierte Dash-Drill-down unter
        <code>src/deepsupport/visualization/_archive/</code>.
      </p>
    </div>
  </details>

  <!-- ====================================================================== -->
  <!-- ANSICHT 1: WER IST GEFÄHRDET? (RISIKO & KALIBRIERUNG)                  -->
  <!-- ====================================================================== -->
  <section id="panel-risk" class="panel active" aria-label="Ansicht 1: Risiko und Kalibrierung">
    <div class="card">
      <h2>Ansicht 1 · Wer ist gefährdet? — Kalibrierung am Ende von Semester 2</h2>
      <div class="lead-interpret">
        <strong>Kernaussage vorweg:</strong> Eine gute Risiko-Rangfolge (<code>ROC-AUC</code>) garantiert noch keine kalibrierten Wahrscheinlichkeiten — und fehlende Einzelnoten verschieben den Vorteil zwischen Bäumen und Sequenzmodellen nur bei der Notenprognose, kaum bei der binären Abbruch-Sortierung.
      </div>
      <div class="controls">
        <div class="ctrl-group">
          <span>Endpunkt (UCI, t₀ = 2):</span>
          <button class="seg-btn active" data-risk-ep="y_noncompletion">Nicht-Abschluss (Dropout + Enrolled · 50,1 %)</button>
          <button class="seg-btn" data-risk-ep="y_observed_dropout">Beobachteter Abbruch (32,1 %)</button>
        </div>
        <div class="ctrl-group">
          <span>Merkmalsumfang:</span>
          <button class="seg-btn active" data-risk-scope="full_tabular_s12">Alle 36 Merkmale</button>
          <button class="seg-btn" data-risk-scope="academic_only_s12">Nur 14 Leistungsmerkmale Sem. 1–2</button>
        </div>
      </div>
      <div class="grid-2">
        <div id="plot-risk-cal" class="plot"></div>
        <div>
          <h3>Zugängliche Wertetabelle (UCI 5-Fold CV, N = 4.424)</h3>
          <div id="table-risk-uci"></div>
          <h3 style="margin-top:1.1rem;">Kontrast im Simulator: Mit vs. ohne Einzelnoten (<code>gradeblind</code>)</h3>
          <div id="table-risk-gradeblind"></div>
          <h3 style="margin-top:1.1rem;">Zweiter Realdaten-Anker: Längsschnitt-Sequenzen (OULAD, Tag 60)</h3>
          <div id="table-risk-oulad"></div>
        </div>
      </div>

      <details class="drill">
        <summary>Drill-down Survival &amp; Cox: Verlaufskurven nach Risikogruppe (Naiv vs. Competing-Risk CIF)</summary>
        <p class="sub" style="margin-top:0.55rem;">
          Wenn reguläre Studienabschlüsse (Semester 6–9) als neutrale Rechtszensierung behandelt werden, überschätzt die naive Breslow-Formel das Abbruchrisiko bis Semester 16 deutlich — besonders im niedrigen und mittleren Risikoterzil, wo fast alle abschließen. Erst die Competing-Risk-CIF (Aalen-Johansen) korrigiert die Verlaufskurve und den Brier Skill Score (<code>BSS</code>).
        </p>
        <div class="controls">
          <div class="ctrl-group">
            <span>Risikogruppe am Ende von Semester 2:</span>
            <button class="seg-btn" data-surv-grp="low_risk">Niedriges Risiko</button>
            <button class="seg-btn active" data-surv-grp="mid_risk">Mittleres Risiko</button>
            <button class="seg-btn" data-surv-grp="high_risk">Hohes Risiko</button>
            <button class="seg-btn" data-surv-grp="all_test">Gesamte Testkohorte</button>
          </div>
        </div>
        <div class="grid-2">
          <div id="plot-risk-surv-groups" class="plot" style="min-height:310px;"></div>
          <div id="plot-risk-cif" class="plot" style="min-height:310px;"></div>
        </div>
      </details>

      <details class="proof">
        <summary>Nachweis aus dem Ergebnisregister (exakte JSON-Pfade &amp; Quellen für Ansicht 1)</summary>
        <div id="proof-risk"></div>
      </details>

      <div class="dont-conclude" id="dont-risk"></div>
    </div>
  </section>

  <!-- ====================================================================== -->
  <!-- ANSICHT 2: WAS BEWIRKT DAS ANGEBOT? (WIRKUNG & BEOBACHTBARKEIT)        -->
  <!-- ====================================================================== -->
  <section id="panel-effect" class="panel" aria-label="Ansicht 2: Wirkung und Beobachtbarkeit">
    <div class="card" id="naive-cox-trap-box" style="border-left:4px solid var(--red);background:#fef2f2;">
      <h2 style="color:#991b1b;">Einstiegsfalle: Warum ein naiver Vergleich (und naives Cox) Förderung schädlich erscheinen lässt</h2>
      <p style="margin:0.35rem 0 0;font-size:0.93rem;color:#7f1d1d;" id="naive-cox-trap-text">Lade Werte …</p>
    </div>

    <div class="card">
      <h2>Ansicht 2 · Was bewirkt das Angebot? — 2×2-Wirkungsmatrix &amp; Grenze der Beobachtbarkeit</h2>
      <div class="lead-interpret">
        <strong>Kernaussage vorweg:</strong> Auf identischen <code>50.000</code> Studierenden rettet der freiwillige Angebotszugang <code>3.940</code> Personen, schädigt aber <code>48</code> Personen durch zusätzliche Zeitbelastung (Netto <code>+3.892</code> Abschlüsse = <code>+7,78 pp</code>; reiner beobachteter Abbruch <code>+7,67 pp</code>). In einer realen Beobachtungswelt bleiben alle vier Innenzellen verborgen.
      </div>
      <div class="controls">
        <div class="ctrl-group">
          <span>Sichtweise auf die 2×2-Matrix:</span>
          <button class="seg-btn active" id="btn-mat-sim">Parallelwelten im Simulator (Wahrheit)</button>
          <button class="seg-btn warn" id="btn-mat-obs">Beobachter-Sicht („Was wäre real sichtbar?“)</button>
        </div>
        <span id="mat-status-note" class="badge badge-teal">Alle 4 kontrafaktischen Zellen sichtbar</span>
      </div>
      <div id="matrix-2x2-container"></div>
      <div id="table-effect-2x2"></div>
    </div>

    <div class="card">
      <h2>Was sieht ein Beobachter? — Adjustierungsleiter streng getrennt nach Skala (RR vs. HR)</h2>
      <div class="lead-interpret">
        <strong>Skalen-Disziplin:</strong> Risikoverhältnisse (<code>RR</code>: Naiv, Robinson-DML) und Hazard Ratios (<code>HR</code>: Extended Cox, MSM/IPTW) stehen bewusst in <strong>zwei getrennten Grafiken</strong>. Wählen Sie eine diskrete Adjustierungsstufe — ab Stufe 2 zeigt sich die Mediator-Falle zeitgleicher Noten, und erst in Stufe 6 (Orakel) verschwindet der Rest-Bias im psychosozialen Kanal.
      </div>
      <div class="controls">
        <div class="ctrl-group">
          <span>Szenario:</span>
          <button class="seg-btn active" data-lad-world="S00_placebo_sharp_null">S00 Scharfe Nullwelt (Wahrheit = 1,00)</button>
          <button class="seg-btn" data-lad-world="S01_baseline_active_effects">S01 Aktive Förderung (Schutz &lt; 1,00)</button>
        </div>
        <div class="ctrl-group" id="rung-buttons"></div>
      </div>
      <div class="grid-2">
        <div id="plot-ladder-rr" class="plot"></div>
        <div id="plot-ladder-hr" class="plot"></div>
      </div>
      <div id="table-ladder"></div>

      <details class="drill">
        <summary>Ergänzende Identifikations-Prüfungen: E-Values, Encouragement-IV (2SLS, pp-Skala) &amp; 16-Sem.-g-Formula (RR-Skala)</summary>
        <div class="grid-2" style="margin-top:0.75rem;">
          <div>
            <h3>E-Value &amp; Encouragement-IV (<code>SUP10</code>)</h3>
            <div id="table-evalue-iv"></div>
          </div>
          <div>
            <h3>Parametrische 16-Semester-g-Formula (identischer 16-Sem.-Estimand)</h3>
            <div id="table-gformula"></div>
          </div>
        </div>
      </details>

      <details class="proof">
        <summary>Nachweis aus dem Ergebnisregister (exakte JSON-Pfade &amp; Quellen für Ansicht 2)</summary>
        <div id="proof-effect"></div>
      </details>

      <div class="dont-conclude" id="dont-effect"></div>
    </div>
  </section>

  <!-- ====================================================================== -->
  <!-- ANSICHT 3: WEM EINEN PLATZ ANBIETEN? (VERGABE UNTER KNAPPEM BUDGET)    -->
  <!-- ====================================================================== -->
  <section id="panel-alloc" class="panel" aria-label="Ansicht 3: Vergabe unter knappen Ressourcen">
    <div class="card">
      <h2>Ansicht 3 · Wem einen Platz anbieten? — Gewinn gegenüber der einfachen 2-Variablen-Regel</h2>
      <div class="lead-interpret">
        <strong>Interpretationshinweis vor der Zahl:</strong> Die Beobachtungs-Uplift-Scores (<code>T-Learner</code>, <code>DR-AIPW</code>) wurden auf der konfundierten Semester-3-Teilnahme trainiert, aber am <strong>mehrsemestrigen Angebotszugang ab Semester 3</strong> (<code>Welt A</code> vs. <code>Welt B_t2</code>) bewertet. Sie liefern bei engem Kontingent eine nützliche Ranking-Heuristik — keinen unverzerrten 14-Semester-Effekt.
      </div>

      <div class="controls">
        <div class="ctrl-group">
          <span>Ressourcen-Budget:</span>
          <button class="seg-btn active" data-alloc-mode="headcount">Gleiche Zahl Plätze <span class="badge badge-teal">R = 50 Seeds</span></button>
          <button class="seg-btn" data-alloc-mode="hours">Gleiche erwartete Stunden <span class="badge badge-amber">R = 20 Seeds</span></button>
        </div>
        <div class="ctrl-group">
          <span>Diskrete Budgetstufe:</span>
          <button class="seg-btn" data-alloc-budget="5">5 %</button>
          <button class="seg-btn active" data-alloc-budget="10">10 %</button>
          <button class="seg-btn" data-alloc-budget="15">15 %</button>
          <button class="seg-btn" data-alloc-budget="20">20 %</button>
        </div>
      </div>

      <div class="controls" style="background:#eef2ff;">
        <div class="ctrl-group">
          <span>Unsicherheitsmaß umschalten:</span>
          <button class="seg-btn active" data-unc-mode="mean_ci">Wie genau kennen wir den Durchschnitt? (95 %-KI des Mittelwerts)</button>
          <button class="seg-btn" data-unc-mode="cohort_q">Wie unterschiedlich fallen einzelne Kohorten aus? (Quantile p2,5–p97,5)</button>
        </div>
        <div class="ctrl-group">
          <label class="toggle-chk"><input type="checkbox" id="chk-pilot" /> 50/50-Zufallspilot einblenden (bessere Datenerhebung)</label>
          <label class="toggle-chk"><input type="checkbox" id="chk-refs" /> Orakel-/Ex-ante-Referenzen einblenden (nicht beobachtbar)</label>
        </div>
      </div>

      <div class="unc-callout" id="unc-callout-box"></div>

      <div class="grid-2">
        <div id="plot-alloc-delta" class="plot"></div>
        <div id="plot-alloc-abs" class="plot"></div>
      </div>

      <h3>Zugängliche Wertetabelle (<span id="alloc-table-title">10 % Kopfzahlbudget · R = 50 Seeds</span>)</h3>
      <div id="table-alloc"></div>

      <details class="drill">
        <summary>Drill-down: Subgruppen-Fairness (R = 20), Exakter 0/1-Knapsack-Vertrag &amp; Einzelfälle Ex-ante vs. Ex-post</summary>
        <div class="controls" style="margin-top:0.7rem;">
          <div class="ctrl-group">
            <span>Subgruppe:</span>
            <select id="fair-group">
              <option value="erstakademiker" selected>Erstakademiker vs. Akademiker-Elternhaus</option>
              <option value="migrationshintergrund">Mit vs. ohne Migrationshintergrund</option>
            </select>
          </div>
          <div class="ctrl-group">
            <span>Regime:</span>
            <select id="fair-regime">
              <option value="headcount_10pct" selected>10 % Kopfzahl</option>
              <option value="headcount_20pct">20 % Kopfzahl</option>
              <option value="hour_budget_10pct_greedy">10 % Stundenbudget (Greedy)</option>
              <option value="hour_budget_10pct_knapsack">10 % Stundenbudget (0/1-Knapsack)</option>
            </select>
          </div>
        </div>
        <div id="plot-fairness" class="plot" style="min-height:300px;"></div>
        <div id="knapsack-and-cases" style="margin-top:0.9rem;"></div>
      </details>

      <details class="drill">
        <summary>Drill-down: Kapazitätsabhängige Förderwirkung / Überfüllung (AP 21.9, R = 20 Seeds auf PythonLXC)</summary>
        <p class="sub" style="margin-top:0.55rem;">
          Was passiert, wenn wachsende Angebotskontingente bei knapper Beratungskapazität (<code>C_ref = 10 %-Stundenäquivalent</code>) die Wirksamkeit <code>f(u) = 1 / (1 + γ·max(0, u − 1))</code> dämpfen, während studentische Zeitkosten unverändert bleiben?
        </p>
        <div class="controls">
          <div class="ctrl-group">
            <span>Überfüllungs-Stärke γ (Teil B):</span>
            <button class="seg-btn" data-crowd-gamma="gamma_0_0">γ = 0,0 (keine Überfüllung)</button>
            <button class="seg-btn" data-crowd-gamma="gamma_0_5">γ = 0,5 (moderat)</button>
            <button class="seg-btn active" data-crowd-gamma="gamma_1_0">γ = 1,0 (stark)</button>
            <button class="seg-btn warn" data-crowd-gamma="gamma_2_0">γ = 2,0 (extrem*)</button>
          </div>
        </div>
        <div id="crowd-clamp-note" class="unc-callout" style="display:none;background:#fffbeb;border-color:#f59e0b;color:#78350f;"></div>
        <div class="grid-2">
          <div id="plot-crowd-parta" class="plot" style="min-height:310px;"></div>
          <div id="plot-crowd-partb" class="plot" style="min-height:310px;"></div>
        </div>
        <div id="table-crowd"></div>
      </details>

      <details class="drill">
        <summary>Drill-down: Politikbewertung ohne Parallelwelten — Off-Policy Evaluation (OPE, R = 20 Seeds)</summary>
        <p class="sub" style="margin-top:0.55rem;">
          In einer realen Hochschule gibt es keine Parallelwelten — für jede Person beobachtet man nur <strong>einen</strong> Ausgang. Wie genau schätzen reale Off-Policy-Verfahren (<code>IPW</code>, <code>SNIPS</code>, <code>Direct Method</code>, <code>Doubly-Robust OPE</code>) den wahren Politikwert aus Beobachtungsdaten (<code>Welt A</code>) vs. einem realistischen <code>50/50</code>-Piloten?
        </p>
        <div class="controls">
          <div class="ctrl-group">
            <span>Budgetstufe (OPE, R = 20):</span>
            <button class="seg-btn active" data-ope-budget="budget_10pct">10 % Kopfzahl</button>
            <button class="seg-btn" data-ope-budget="budget_20pct">20 % Kopfzahl</button>
          </div>
        </div>
        <div id="plot-ope-compare" class="plot" style="min-height:320px;"></div>
        <div id="table-ope"></div>
      </details>

      <details class="proof">
        <summary>Nachweis aus dem Ergebnisregister (exakte JSON-Pfade &amp; Quellen für Ansicht 3)</summary>
        <div id="proof-alloc"></div>
      </details>

      <div class="dont-conclude" id="dont-alloc"></div>
    </div>
  </section>

  <!-- ====================================================================== -->
  <!-- ANSICHT 4: EINE PERSON, ZWEI WELTEN (EINZELVERLÄUFE SEM. FÜR SEM.)     -->
  <!-- ====================================================================== -->
  <section id="panel-cases" class="panel" aria-label="Ansicht 4: Eine Person, zwei Welten">
    <div class="card">
      <h2>Ansicht 4 · Eine Person, zwei Welten — Identische Studierende Semester für Semester</h2>
      <div class="lead-interpret">
        <strong>Warum Parallelwelten sofort einleuchten:</strong> Jede Person unten startet mit exakt demselben Profil und demselben Prüfungsrauschen einmal <strong>ohne Angebot (Welt B)</strong> und einmal <strong>mit freiwilligem Zugang (Welt A)</strong>. So werden Rettung, Zeitüberlastungs-Schaden und das Verweildauer-Paradoxon konkret am einzelnen Lebenslauf sichtbar.
      </div>
      <div class="controls">
        <div class="ctrl-group">
          <span>Wirktyp aus S01 (N = 50.000, Seed 99999) wählen:</span>
          <button class="seg-btn active" data-case-type="helped">1 · Gerettet (Helped)</button>
          <button class="seg-btn warn" data-case-type="hurt">2 · Geschädigt durch Zeitlast (Hurt)</button>
          <button class="seg-btn" data-case-type="doomed">3 · Verlängertes Scheitern (Doomed)</button>
        </div>
      </div>
      <div id="case-profile-cards" class="grid-3"></div>
      <div id="case-takeaway-box" class="unc-callout"></div>
      <div id="plot-case-cp" class="plot" style="min-height:340px;"></div>
      <h3>Semester-für-Semester-Vergleich (<code>Welt B</code> ohne Angebot vs. <code>Welt A</code> mit Angebot)</h3>
      <div id="table-case-semesters"></div>
      <div class="dont-conclude">
        <strong>Was darf ich daraus nicht schließen?</strong>
        <ul>
          <li>Einzelverläufe veranschaulichen den Mechanismus im Simulator — sie ersetzen keine Kohortenstatistik und beweisen keine Wirkung realer Beratungsstellen.</li>
          <li>In realen Hochschuldaten existiert für jede Person stets nur <em>eine</em> der beiden Spalten; die jeweilige Gegenwelt bleibt prinzipiell unbeobachtbar.</li>
        </ul>
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap">
    <strong>DeepSupport</strong> (<span id="foot-ver">v5.15.0</span>) · Gespeist ausschließlich aus
    <a href="results_registry.json" target="_blank" rel="noopener"><code>results_registry.json</code></a> ·
    Quellcode &amp; Verifikationsspur im <a href="https://github.com/mAInbrAIn-wk/DeepHSSupport" target="_blank" rel="noopener">GitHub-Repository</a>.
  </div>
</footer>

<script>
let REG = null;
const STATE = {
  riskEp: "y_noncompletion",
  riskScope: "full_tabular_s12",
  matrixObserver: false,
  ladderWorld: "S00_placebo_sharp_null",
  ladderRungIdx: 4,
  allocMode: "headcount",
  allocBudget: 10,
  uncMode: "mean_ci",
  showPilot: false,
  showRefs: false,
  crowdGamma: "gamma_1_0",
  survGroup: "mid_risk",
  opeBudget: "budget_10pct",
  caseType: "helped"
};

const fmt = (v, d = 2) => (v === null || v === undefined || Number.isNaN(Number(v))) ? "—" : Number(v).toFixed(d).replace(".", ",");
const fmtSigned = (v, d = 2) => {
  if (v === null || v === undefined || Number.isNaN(Number(v))) return "—";
  const n = Number(v);
  return (n > 0 ? "+" : "") + n.toFixed(d).replace(".", ",");
};
const fmtInt = (v) => (v === null || v === undefined) ? "—" : Number(v).toLocaleString("de-DE");
const byId = (id) => (REG && REG.by_id && REG.by_id[id]) ? REG.by_id[id] : null;

function intervalPair(entry, uncMode) {
  if (!entry) return [null, null];
  if (uncMode === "cohort_q" && entry.q025 !== null && entry.q975 !== null) {
    return [entry.q025, entry.q975];
  }
  return [entry.ci_low, entry.ci_high];
}

function renderProofTable(entries) {
  const rows = entries.filter(Boolean).map(e => `
    <tr>
      <td><code>${e.id}</code></td>
      <td>${e.label}</td>
      <td class="num"><strong>${typeof e.value === "number" && Number.isInteger(e.value) ? fmtInt(e.value) : fmt(e.value, 2)}</strong> ${e.unit}</td>
      <td class="num">R = ${e.n_seeds}</td>
      <td><code>${e.artifact_path}</code><br/><span style="color:#64748b;font-size:0.78rem;">${e.json_keypath}</span></td>
    </tr>
  `).join("");
  return `<table><thead><tr><th>Register-ID</th><th>Kennzahl</th><th class="num">Wert</th><th class="num">Seeds</th><th>Quelle &amp; JSON-Pfad</th></tr></thead><tbody>${rows}</tbody></table>`;
}

function renderDontBox(targetId, entries) {
  const seen = new Set();
  const items = [];
  for (const e of entries.filter(Boolean)) {
    if (e.what_not_to_conclude && !seen.has(e.what_not_to_conclude)) {
      seen.add(e.what_not_to_conclude);
      items.push(`<li>${e.what_not_to_conclude}</li>`);
    }
  }
  document.getElementById(targetId).innerHTML = `
    <strong>Was darf ich daraus nicht schließen?</strong>
    <ul>${items.join("")}</ul>
  `;
}

function renderCoreWorldsOverview() {
  const wB = byId("sim_world_B_noncomp_pct");
  const wA = byId("sim_world_A_noncomp_pct");
  const wBt2 = byId("sim_world_B_t2_noncomp_pct");
  const arrTot = byId("sim_total_arr_noncomp_pp");
  const arrT2 = byId("sim_t2_full_access_arr_pp");
  const nT2 = byId("sim_t2_eligible_n");
  document.getElementById("core-worlds-kpis").innerHTML = `
    <div class="kpi"><div class="k-lbl">Welt B → Welt A (ab Sem. 1)</div><div class="k-val">${fmt(wB.value, 2)} % → ${fmt(wA.value, 2)} %</div><div class="k-note">Vergleich 1: ${fmtSigned(arrTot.value, 2)} pp Nicht-Abschluss (N = 50.000)</div></div>
    <div class="kpi" style="border-color:var(--amber)"><div class="k-lbl">Welt B_t2 → Welt A (ab Sem. 3)</div><div class="k-val">${fmt(wBt2.value, 2)} % → ${fmt(wA.value, 2)} %</div><div class="k-note">Vergleich 2 (T &gt; 2, Test N = ${fmtInt(nT2.value)}): ${fmtSigned(arrT2.value, 2)} pp bei 100 %-Zugang</div></div>
    <div class="kpi" style="border-color:var(--blue)"><div class="k-lbl">Verweildauer-Paradoxon</div><div class="k-val">${fmtSigned(byId("sim_paradox_doomed_delta_sem").value, 2)} Sem.</div><div class="k-note">Identische Doomed-Personen bleiben länger (Aggregat scheint ${fmtSigned(byId("sim_paradox_unstrat_diff_sem").value, 2)} Sem.)</div></div>
  `;
}

function renderRiskView() {
  const uci = REG.structured_views.uci_calibration;
  const block = (uci[STATE.riskEp] || {})[STATE.riskScope] || {};
  const epLabel = STATE.riskEp === "y_noncompletion" ? "Nicht-Abschluss (50,1 %)" : "Beobachteter Abbruch (32,1 %)";
  const scLabel = STATE.riskScope === "full_tabular_s12" ? "Alle 36 Merkmale" : "Nur 14 Leistungsmerkmale Sem. 1–2";

  const makeRel = (key, name, color, dash) => {
    const bins = ((block[key] || {}).reliability_bins_10 || []).filter(b => b.n > 0 && b.mean_pred !== null);
    return {
      type: "scatter",
      mode: "lines+markers",
      name: `${name} (ECE ${fmt((block[key] || {}).ece_10bin, 3)})`,
      x: bins.map(b => b.mean_pred * 100),
      y: bins.map(b => b.obs_rate * 100),
      line: { color, width: 2.5, dash: dash || "solid" }
    };
  };

  Plotly.newPlot("plot-risk-cal", [
    { type: "scatter", mode: "lines", name: "Ideale Kalibrierung (Diagonale)", x: [0, 100], y: [0, 100], line: { color: "#0f172a", dash: "dash", width: 1.4 } },
    makeRel("xgboost", "XGBoost", "#059669"),
    makeRel("logistic_regression", "Logistische Regression", "#2563eb", "dot"),
    makeRel("admin_rule_2var_academic", "2-Variablen-Regel", "#d97706", "dash")
  ], {
    title: { text: `Kalibrierungskurve (10 Bins · UCI Realdaten · ${epLabel})`, font: { size: 13.5 } },
    xaxis: { title: "Vorhergesagtes Risiko (%)", range: [0, 102] },
    yaxis: { title: "Beobachtete Quote (%)", range: [0, 102] },
    legend: { orientation: "h", y: -0.24 },
    margin: { t: 44, b: 78, l: 54, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const modelSpecs = [
    ["admin_rule_2var_academic", "2-Variablen-Regel (nur Sem. 1–2)"],
    ["logistic_regression", "Logistische Regression"],
    ["hist_gbdt", "HistGBDT"],
    ["xgboost", "XGBoost"],
    ["mlp_tabular", "Tabular-MLP"]
  ];
  document.getElementById("table-risk-uci").innerHTML = `
    <table>
      <thead><tr><th>Modell (${scLabel})</th><th class="num">ROC-AUC</th><th class="num">BSS</th><th class="num">ECE (10-Bin)</th></tr></thead>
      <tbody>
        ${modelSpecs.map(([k, n]) => `<tr><td>${n}</td><td class="num">${fmt((block[k] || {}).roc_auc, 3)}</td><td class="num">${fmt((block[k] || {}).brier_skill_score, 3)}</td><td class="num">${fmt((block[k] || {}).ece_10bin, 3)}</td></tr>`).join("")}
      </tbody>
    </table>
  `;

  document.getElementById("table-risk-gradeblind").innerHTML = `
    <table>
      <thead><tr><th>Simulator-Aufgabe (Ende Sem. 2)</th><th class="num">Mit Noten / XGB</th><th class="num">Ohne Einzelnoten / Sequenz</th></tr></thead>
      <tbody>
        <tr><td>Abbruch-Prognose Landmark XGBoost (<code>ROC-AUC</code>)</td><td class="num">${fmt(byId("sim_xgb_std_roc_auc").value, 4)}</td><td class="num">${fmt(byId("sim_xgb_gradeblind_roc_auc").value, 4)} (<code>gradeblind</code>)</td></tr>
        <tr><td>Abschlussnote ohne Einzelnoten (<code>R = 20</code>, <code>R²</code>)</td><td class="num">${fmt(byId("sim_gradeblind_gpa_xgb_r2").value, 4)} (XGB)</td><td class="num"><strong>${fmt(byId("sim_gradeblind_gpa_transformer_r2").value, 4)}</strong> (Exam-Transformer)</td></tr>
      </tbody>
    </table>
  `;

  const cif = REG.structured_views.deepsurv_cif;
  const obs = byId("sim_cif_obs_pi0_pct").value;
  const nav = byId("sim_cif_naive_mean_pred_pct").value;
  const cor = byId("sim_cif_corrected_mean_pred_pct").value;
  Plotly.newPlot("plot-risk-cif", [{
    type: "bar",
    x: ["Beobachtete Basisrate π₀", "DeepSurv naiv (Abschluss zensiert)", "DeepSurv Competing-Risk (CIF)"],
    y: [obs, nav, cor],
    marker: { color: ["#0f172a", "#dc2626", "#059669"] },
    text: [obs, nav, cor].map(v => fmt(v, 2) + " %"),
    textposition: "outside"
  }], {
    title: { text: `DeepSurv (τ = 16): Naiv BSS ${fmt(cif.naive.brier_skill_score, 3)} → CIF BSS ${fmt(cif.cif.brier_skill_score, 3)}`, font: { size: 13 } },
    yaxis: { title: "Mittlere Risiko-Prognose (%)", range: [0, 35] },
    margin: { t: 40, b: 50, l: 54, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  // OULAD Längsschnitt-Tabelle (falls vorhanden)
  const oulad = REG.structured_views.oulad_sequence_anchor || {};
  const oScopes = oulad.scopes || {};
  if (oScopes.full_with_scores && oScopes.gradeblind_activity_only) {
    const fS = oScopes.full_with_scores;
    const bS = oScopes.gradeblind_activity_only;
    const oModels = [
      ["logistic_regression", "Logistische Regression"],
      ["hist_gbdt", "HistGBDT"],
      ["xgboost", "XGBoost (flache Aggregate)"],
      ["pytorch_weekly_gru", "PyTorch Weekly GRU (10-Wochen-Sequenz)"]
    ].filter(([k]) => fS[k]);
    document.getElementById("table-risk-oulad").innerHTML = `
      <table>
        <thead><tr><th>OULAD Realdaten (N = ${fmtInt((oulad.dataset || {}).landmark_active_enrollments)}, 5-Fold GroupCV)</th><th class="num">Mit Noten (AUC / BSS)</th><th class="num">Ohne Noten / Klicks (AUC / BSS)</th></tr></thead>
        <tbody>
          ${oModels.map(([k, n]) => `<tr><td>${n}</td><td class="num">${fmt(fS[k].roc_auc, 3)} / ${fmt(fS[k].brier_skill_score, 3)}</td><td class="num">${fmt(bS[k].roc_auc, 3)} / ${fmt(bS[k].brier_skill_score, 3)}</td></tr>`).join("")}
        </tbody>
      </table>
    `;
  } else {
    document.getElementById("table-risk-oulad").innerHTML = "<p class='sub'>OULAD-Längsschnittdaten noch nicht geladen.</p>";
  }

  // Verlaufskurven nach Risikogruppe (Naiv vs. Competing-Risk CIF vs. Beobachtet)
  const sg = REG.structured_views.survival_risk_groups || {};
  const grpObj = (sg.groups || {})[STATE.survGroup];
  if (grpObj && sg.semesters) {
    Plotly.newPlot("plot-risk-surv-groups", [
      { type: "scatter", mode: "lines+markers", name: "Beobachteter Abbruch (%)", x: sg.semesters, y: grpObj.observed_cum_dropout_pct, line: { color: "#0f172a", width: 2.8 } },
      { type: "scatter", mode: "lines+markers", name: "Naiv Breslow (Abschluss zensiert)", x: sg.semesters, y: grpObj.naive_breslow_pct, line: { color: "#dc2626", width: 2.4, dash: "dash" } },
      { type: "scatter", mode: "lines+markers", name: "Competing-Risk Aalen-Johansen CIF", x: sg.semesters, y: grpObj.competing_risk_cif_pct, line: { color: "#059669", width: 2.6 } },
      { type: "scatter", mode: "lines", name: "Konkurrierendes Ereignis: Abschlüsse (%)", x: sg.semesters, y: grpObj.observed_cum_graduation_pct, line: { color: "#94a3b8", width: 1.8, dash: "dot" } }
    ], {
      title: { text: `${grpObj.label} (n = ${fmtInt(grpObj.n_students)}) · Naiv-Fehler H16: ${fmtSigned(grpObj.overshoot_h16_naive_minus_obs_pp, 2)} pp`, font: { size: 12.5 } },
      xaxis: { title: "Fachsemester (Landmark Ende Sem. 2)", dtick: 2 },
      yaxis: { title: "Kumulative Inzidenz (%)", rangemode: "tozero" },
      legend: { orientation: "h", y: -0.28 },
      margin: { t: 42, b: 84, l: 54, r: 16 },
      paper_bgcolor: "transparent", plot_bgcolor: "transparent"
    }, { responsive: true, displayModeBar: false });
  }

  const q1Entries = REG.entries.filter(e => e.question === "Q1_risk");
  document.getElementById("proof-risk").innerHTML = renderProofTable(q1Entries);
  renderDontBox("dont-risk", [
    byId("uci_nc_xgb_roc_auc"),
    byId("sim_cif_naive_mean_pred_pct"),
    byId("sim_xgb_std_roc_auc"),
    byId("sim_gradeblind_gpa_transformer_r2")
  ]);
}

function renderEffectView() {
  // Einstiegsfalle: Naiver Vergleich & nur statisch adjustiertes Cox (Intensivstation-Paradoxon)
  const s01Rungs = (REG.structured_views.selection_ladder_scale_separated.S01_baseline_active_effects || {}).rungs || [];
  const r0 = s01Rungs[0] || {};
  const r1 = s01Rungs[1] || {};
  const nFach = ((r0.rr_scale || {}).naive_rr || {}).fachlich;
  const nPsych = ((r0.rr_scale || {}).naive_rr || {}).psychosozial;
  const cox1Fach = ((r1.hr_scale || {}).extended_cox_hr || {}).fachlich;
  const cox1Psych = ((r1.hr_scale || {}).extended_cox_hr || {}).psychosozial;
  document.getElementById("naive-cox-trap-text").innerHTML = `
    Vergleicht man in Beobachtungsdaten (<code>Welt A</code>) einfach Teilnehmende mit Nicht-Teilnehmenden, wirkt freiwillige Förderung drastisch schädlich:
    Fachtutorien zeigen naiv ein Risikoverhältnis von <strong>RR = ${fmt(nFach, 2)}</strong>, psychosoziale Beratung <strong>RR = ${fmt(nPsych, 2)}</strong> —
    und selbst ein statisch auf Abiturnote und Erwerbstätigkeit adjustiertes Cox-Modell (Stufe 1) liefert noch scheinbares Mehr-Risiko
    (<strong>HR = ${fmt(cox1Fach, 2)}</strong> fachlich, <strong>HR = ${fmt(cox1Psych, 2)}</strong> psychosozial).
    Das ist das <em>Intensivstation-Paradoxon</em> (Selbstselektion in Krisen) — darunter zeigen die 2×2-Gegenwelt und die 7-Stufen-Adjustierungsleiter die Auflösung.
  `;

  const nImm = byId("sim_ort_immune_n").value;
  const nHlp = byId("sim_ort_helped_n").value;
  const nDmd = byId("sim_ort_doomed_n").value;
  const nHrt = byId("sim_ort_hurt_n").value;
  const nGradA = byId("sim_world_A_grad_n").value;
  const nGradB = byId("sim_world_B_grad_n").value;
  const nTot = nImm + nHlp + nDmd + nHrt;
  const nNonA = nTot - nGradA;
  const nNonB = nTot - nGradB;
  const net = nHlp - nHrt;
  const obs = STATE.matrixObserver;

  document.getElementById("btn-mat-sim").classList.toggle("active", !obs);
  document.getElementById("btn-mat-obs").classList.toggle("active", obs);
  document.getElementById("mat-status-note").className = obs ? "badge badge-amber" : "badge badge-teal";
  document.getElementById("mat-status-note").textContent = obs
    ? "Beobachter-Sicht: 4 Innenzellen unbekannt (nur Randquoten sichtbar)"
    : "Simulator-Sicht: Alle 4 kontrafaktischen Zellen sichtbar";

  const cellHtml = (cls, numStr, lbl, sub) => obs
    ? `<div class="m-cell hidden-obs"><div class="m-num">?</div><div class="m-lbl">unbeobachtet</div><div class="m-sub">Gegenwelt fehlt real</div></div>`
    : `<div class="m-cell ${cls}"><div class="m-num">${numStr}</div><div class="m-lbl">${lbl}</div><div class="m-sub">${sub}</div></div>`;

  document.getElementById("matrix-2x2-container").innerHTML = `
    <div class="matrix-grid">
      <div></div>
      <div class="m-hdr">${obs ? "Gegenwelt ohne Angebot: Abschluss (?)" : "Ohne Angebot (Welt B): Abschluss"}</div>
      <div class="m-hdr">${obs ? "Gegenwelt ohne Angebot: Kein Abschluss (?)" : "Ohne Angebot (Welt B): Kein Abschluss"}</div>
      <div class="m-hdr">Sichtbarer Rand (Welt A)</div>

      <div class="m-hdr" style="color:var(--green);">Mit Angebot (Welt A):<br/>Abschluss</div>
      ${cellHtml("", fmtInt(nImm), "Immer Abschluss (Immune)", "kein Endpunkt-Wechsel")}
      ${cellHtml("helped", "+" + fmtInt(nHlp), "Gerettet (Helped)", "nur mit Angebot Abschluss")}
      <div class="m-marg"><strong>${fmtInt(nGradA)}</strong><span>Abschlüsse (${fmt(100 * nGradA / nTot, 2)} %)</span></div>

      <div class="m-hdr" style="color:var(--red);">Mit Angebot (Welt A):<br/>Kein Abschluss</div>
      ${cellHtml("hurt", "−" + fmtInt(nHrt), "Geschädigt (Hurt)", "Zeitüberlastung / Modulabwurf")}
      ${cellHtml("doomed", fmtInt(nDmd), "Beide kein Abschluss (Doomed)", `Verweildauer ${fmtSigned(byId("sim_paradox_doomed_delta_sem").value, 2)} Sem. länger`)}
      <div class="m-marg"><strong>${fmtInt(nNonA)}</strong><span>kein Abschluss (${fmt(100 * nNonA / nTot, 2)} %)</span></div>

      <div class="m-hdr">Rand (Welt B)</div>
      <div class="m-marg">${obs ? "<em>ohne Kontrollgruppe unbekannt</em>" : `<strong>${fmtInt(nGradB)}</strong><span>Abschlüsse</span>`}</div>
      <div class="m-marg">${obs ? "<em>ohne Kontrollgruppe unbekannt</em>" : `<strong>${fmtInt(nNonB)}</strong><span>kein Abschluss</span>`}</div>
      <div class="m-marg"><strong>N = ${fmtInt(nTot)}</strong><span>${obs ? "Netto nur per RCT" : `Netto +${fmtInt(net)}`}</span></div>
    </div>
  `;

  document.getElementById("table-effect-2x2").innerHTML = `
    <table>
      <thead><tr><th>Gegenprobe (Welt A vs. Welt B, N = 50.000)</th><th class="num">Wert</th><th>Bedeutung</th></tr></thead>
      <tbody>
        <tr><td>Nettoeffekt Nicht-Abschluss bis Sem. 16 (<code>y_noncompletion_h16</code>)</td><td class="num"><strong>${fmtSigned(byId("sim_total_arr_noncomp_pp").value, 2)} pp</strong></td><td><code>${fmtInt(nHlp)} − ${fmtInt(nHrt)} = +${fmtInt(net)}</code> Abschlüsse (<code>RR = ${fmt(byId("sim_total_rr_A_vs_B").value, 4)}</code>)</td></tr>
        <tr><td>Sensitivität: reiner beobachteter Abbruch (<code>y_observed_dropout</code>)</td><td class="num"><strong>${fmtSigned(byId("sim_total_arr_obs_dropout_pp").value, 2)} pp</strong></td><td>Ohne am Horizont Sem. 16 noch aktive Studierende</td></tr>
        <tr><td>Verweildauer-Paradoxon (Aggregat vs. identische <code>Doomed</code>)</td><td class="num">${fmtSigned(byId("sim_paradox_unstrat_diff_sem").value, 2)} vs. <strong>${fmtSigned(byId("sim_paradox_doomed_delta_sem").value, 2)} Sem.</strong></td><td>Aggregat kürzer nur durch Kompositionswechsel (3.940 späte Rettungen)</td></tr>
      </tbody>
    </table>
  `;

  // Skalengetrennte Adjustierungsleiter: RR-Panel links, HR-Panel rechts
  const ladder = REG.structured_views.selection_ladder_scale_separated[STATE.ladderWorld];
  const rungs = ladder.rungs;
  document.getElementById("rung-buttons").innerHTML = "<span>Adjustierungsstufe:</span>" + rungs.map((r, i) =>
    `<button class="seg-btn ${i === STATE.ladderRungIdx ? "active" : ""}" data-rung-idx="${i}">Stufe ${i}</button>`
  ).join("");
  document.querySelectorAll("[data-rung-idx]").forEach(btn => {
    btn.addEventListener("click", () => {
      STATE.ladderRungIdx = parseInt(btn.dataset.rungIdx, 10);
      renderEffectView();
    });
  });

  const cur = rungs[STATE.ladderRungIdx];
  const chKeys = ["fachlich", "ueberfachlich", "psychosozial"];
  const chLbls = ["Fachlich (30 h)", "Überfachlich (10 h)", "Psychosozial (5–15 h)"];
  const isNull = STATE.ladderWorld === "S00_placebo_sharp_null";

  const rrTraces = [];
  if (STATE.ladderRungIdx === 0) {
    const v = chKeys.map(c => (cur.rr_scale.naive_rr || {})[c]);
    rrTraces.push({ type: "bar", name: "Naives RR (unadjustiert)", x: chLbls, y: v, marker: { color: "#dc2626" }, text: v.map(x => fmt(x, 3)), textposition: "outside" });
  } else {
    const v = chKeys.map(c => (cur.rr_scale.robinson_dml_rr || {})[c]);
    rrTraces.push({ type: "bar", name: "Robinson-DML (RR, 1 Sem.)", x: chLbls, y: v, marker: { color: "#0f766e" }, text: v.map(x => fmt(x, 3)), textposition: "outside" });
  }
  Plotly.newPlot("plot-ladder-rr", rrTraces, {
    title: { text: `Panel A · Risikoverhältnis-Skala (RR) — ${cur.label}`, font: { size: 13 } },
    yaxis: { title: "Risikoverhältnis (RR)", range: [0.55, STATE.ladderRungIdx === 0 ? 2.4 : 1.38] },
    shapes: [{ type: "line", x0: -0.5, x1: 2.5, y0: 1.0, y1: 1.0, line: { color: "#0f172a", width: 1.7, dash: "dash" } }],
    annotations: [{ x: 2.35, y: 1.02, text: isNull ? "Null = 1,00" : "Neutral = 1,00", showarrow: false, font: { size: 10.5 } }],
    legend: { orientation: "h", y: -0.22 },
    margin: { t: 44, b: 64, l: 54, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const hrTraces = [];
  if (STATE.ladderRungIdx === 0) {
    Plotly.newPlot("plot-ladder-hr", [], {
      title: { text: "Panel B · Hazard-Ratio-Skala (HR) — ab Stufe 1 definiert", font: { size: 13 } },
      xaxis: { visible: false }, yaxis: { visible: false },
      annotations: [{ text: "Stufe 0 enthält nur den unadjustierten Querschnitts-Vergleich (RR).<br/>Wählen Sie Stufe 1 bis 6 für Extended Cox (HR) und MSM/IPTW (HR).", showarrow: false, font: { size: 12.5, color: "#475569" } }],
      paper_bgcolor: "transparent", plot_bgcolor: "transparent"
    }, { responsive: true, displayModeBar: false });
  } else {
    const vCox = chKeys.map(c => (cur.hr_scale.extended_cox_hr || {})[c]);
    const vMsm = chKeys.map(c => (cur.hr_scale.msm_cloglog_hr || {})[c]);
    hrTraces.push(
      { type: "bar", name: "Extended Cox (HR)", x: chLbls, y: vCox, marker: { color: "#2563eb" }, text: vCox.map(x => fmt(x, 3)), textposition: "outside" },
      { type: "bar", name: "MSM / IPTW (HR)", x: chLbls, y: vMsm, marker: { color: "#0891b2" }, text: vMsm.map(x => fmt(x, 3)), textposition: "outside" }
    );
    Plotly.newPlot("plot-ladder-hr", hrTraces, {
      barmode: "group",
      title: { text: `Panel B · Hazard-Ratio-Skala (HR) — ${cur.label}`, font: { size: 13 } },
      yaxis: { title: "Hazard Ratio (HR)", range: [0.55, 1.38] },
      shapes: [{ type: "line", x0: -0.5, x1: 2.5, y0: 1.0, y1: 1.0, line: { color: "#0f172a", width: 1.7, dash: "dash" } }],
      legend: { orientation: "h", y: -0.22 },
      margin: { t: 44, b: 64, l: 54, r: 16 },
      paper_bgcolor: "transparent", plot_bgcolor: "transparent"
    }, { responsive: true, displayModeBar: false });
  }

  document.getElementById("table-ladder").innerHTML = `
    <table>
      <thead><tr><th>Kanal (${cur.label})</th><th class="num">RR-Skala (${STATE.ladderRungIdx === 0 ? "Naiv" : "DML"})</th><th class="num">HR-Skala (Extended Cox)</th><th class="num">HR-Skala (MSM/IPTW)</th></tr></thead>
      <tbody>
        ${chKeys.map((c, idx) => `
          <tr>
            <td>${chLbls[idx]}</td>
            <td class="num">${fmt(STATE.ladderRungIdx === 0 ? (cur.rr_scale.naive_rr || {})[c] : (cur.rr_scale.robinson_dml_rr || {})[c], 4)}</td>
            <td class="num">${STATE.ladderRungIdx === 0 ? "—" : fmt((cur.hr_scale.extended_cox_hr || {})[c], 4)}</td>
            <td class="num">${STATE.ladderRungIdx === 0 ? "—" : fmt((cur.hr_scale.msm_cloglog_hr || {})[c], 4)}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;

  const evg = REG.structured_views.evalues_and_gformula;
  const ivE = byId("iv_2sls_effect_pp");
  const ivT = byId("iv_true_late_pp");
  const ivC = byId("iv_2sls_coverage_r100_pct");
  document.getElementById("table-evalue-iv").innerHTML = `
    <table>
      <thead><tr><th>Diagnose (Psychosozial)</th><th class="num">Wert</th><th>Skala</th></tr></thead>
      <tbody>
        <tr><td>E-Value DML(standard) auf S01</td><td class="num">${fmt(byId("ev_psych_dml_evalue_pt").value, 2)}</td><td>E-Value</td></tr>
        <tr><td>Wahrer Confounder-Faktor B (SI &lt; 0,35 | X)</td><td class="num">${fmt(byId("ev_psych_true_bounding_factor").value, 4)}</td><td>Bounding-Faktor</td></tr>
        <tr><td>Encouragement-IV 2SLS (Referenz)</td><td class="num">${fmtSigned(ivE.value, 2)} [${fmtSigned(ivE.ci_low, 2)}; ${fmtSigned(ivE.ci_high, 2)}]</td><td>pp (Complier-LATE)</td></tr>
        <tr><td>Wahrer Complier-LATE (R = 100 Cov.: ${fmt(ivC.value, 1)} %)</td><td class="num">${fmtSigned(ivT.value, 2)}</td><td>pp</td></tr>
      </tbody>
    </table>
  `;
  const gfStd = byId("gformula_std_rr");
  const gfOra = byId("gformula_ora_rr");
  document.getElementById("table-gformula").innerHTML = `
    <table>
      <thead><tr><th>16-Sem.-Regime (Welt A vs. Welt B)</th><th class="num">RR (95 %-KI)</th></tr></thead>
      <tbody>
        <tr><td>Simulator-Wahrheit (exakt gleicher Estimand)</td><td class="num"><strong>${fmt(byId("sim_total_rr_A_vs_B").value, 4)}</strong></td></tr>
        <tr><td>Parametrische g-Formula (<code>standard</code>)</td><td class="num">${fmt(gfStd.value, 4)} [${fmt(gfStd.ci_low, 3)}; ${fmt(gfStd.ci_high, 3)}]</td></tr>
        <tr><td>Parametrische g-Formula (<code>oracle</code>)</td><td class="num">${fmt(gfOra.value, 4)} [${fmt(gfOra.ci_low, 3)}; ${fmt(gfOra.ci_high, 3)}]</td></tr>
      </tbody>
    </table>
  `;

  const q2Entries = REG.entries.filter(e => e.question === "Q2_causal_effect");
  document.getElementById("proof-effect").innerHTML = renderProofTable(q2Entries);
  renderDontBox("dont-effect", [
    byId("sim_ort_helped_n"),
    byId("sim_paradox_unstrat_diff_sem"),
    byId("sim_total_rr_A_vs_B"),
    byId("iv_2sls_effect_pp"),
    byId("gformula_std_rr")
  ]);
}

function renderAllocationView() {
  const isHead = STATE.allocMode === "headcount";
  const bSel = STATE.allocBudget;
  const unc = STATE.uncMode;
  const budgets = [5, 10, 15, 20];
  const seedTag = isHead ? "R = 50 Seeds" : "R = 20 Seeds";
  const uncLbl = unc === "mean_ci" ? "95 %-KI des Mittelwerts" : "Kohorten-Quantile (p2,5–p97,5)";

  // Unsicherheits-Kontrast-Box (konkretes Beispiel am aktiven Budget)
  const drCur = byId(isHead ? `pol_r50_b${bSel}_dr_aipw_cate` : `pol_h20_b${bSel}_dr_aipw_cate`);
  const dDrCur = byId(isHead ? `pol_r50_b${bSel}_delta_dr_aipw_minus_admin_2var` : `pol_h20_b${bSel}_delta_dr_aipw_minus_admin_2var`);
  document.getElementById("unc-callout-box").innerHTML = `
    <strong>Aktiver Fokus (${bSel} % ${isHead ? "Kopfzahl" : "Stundenäquivalent"} · ${seedTag} · ${uncLbl}):</strong>
    <code>DR-AIPW</code> verhindert im Mittel <strong>${fmt(drCur.value, 2)}</strong> Nicht-Abschlüsse pro 1.000 Berechtigte —
    Mittelwert-95%-KI <code>[${fmt(drCur.ci_low, 2)}; ${fmt(drCur.ci_high, 2)}]</code> (Präzision des Durchschnitts) vs.
    Kohorten-Streuung <code>p2,5–p97,5 = [${fmt(drCur.q025, 2)}; ${fmt(drCur.q975, 2)}]</code> (was einzelne Jahrgänge erleben).
    Gepaarte Differenz zur 2-Variablen-Regel: <strong>${fmtSigned(dDrCur.value, 2)}</strong>
    (${unc === "mean_ci"
      ? `95 %-KI [${fmtSigned(dDrCur.ci_low, 2)}; ${fmtSigned(dDrCur.ci_high, 2)}]`
      : `Kohorten-Quantile [${fmtSigned(dDrCur.q025, 2)}; ${fmtSigned(dDrCur.q975, 2)}]`}).
  `;

  // Linker Plot: Gepaarte Differenz zur 2-Variablen-Regel über die 4 diskreten Budgetstufen
  const deltaSeries = isHead
    ? [
        { key: "delta_ml_risk_minus_admin", name: "ML-Risikoscore − 2-Var.-Regel", color: "#dc2626", show: true },
        { key: "delta_t_learner_minus_admin_2var", name: "T-Learner − 2-Var.-Regel", color: "#2563eb", show: true },
        { key: "delta_dr_aipw_minus_admin_2var", name: "DR-AIPW − 2-Var.-Regel", color: "#0f766e", show: true },
        { key: "delta_pilot_regime_minus_admin_2var", name: "50/50-Pilot − 2-Var.-Regel (bessere Daten)", color: "#7c3aed", show: STATE.showPilot }
      ]
    : [
        { key: "delta_dr_aipw_minus_admin_2var", name: "DR-AIPW − 2-Var.-Regel (Stunden)", color: "#0f766e", show: true },
        { key: "delta_pilot_regime_minus_admin_2var", name: "50/50-Pilot − 2-Var.-Regel (Stunden)", color: "#7c3aed", show: STATE.showPilot }
      ];

  const prefix = isHead ? "pol_r50" : "pol_h20";
  const xLabels = budgets.map(b => `${b} %`);
  const dTraces = deltaSeries.filter(s => s.show).map(s => {
    const entries = budgets.map(b => byId(`${prefix}_b${b}_${s.key}`));
    const ys = entries.map(e => e.value);
    const errPlus = entries.map(e => {
      const [, hi] = intervalPair(e, unc);
      return hi !== null ? Math.max(0, hi - e.value) : 0;
    });
    const errMinus = entries.map(e => {
      const [lo] = intervalPair(e, unc);
      return lo !== null ? Math.max(0, e.value - lo) : 0;
    });
    return {
      type: "scatter",
      mode: "lines+markers",
      name: s.name,
      x: xLabels,
      y: ys,
      marker: { size: budgets.map(b => b === bSel ? 12 : 7), color: s.color },
      line: { color: s.color, width: 2.6 },
      error_y: { type: "data", symmetric: false, array: errPlus, arrayminus: errMinus, visible: true, thickness: 1.7 }
    };
  });

  Plotly.newPlot("plot-alloc-delta", dTraces, {
    title: { text: `Differenz zur 2-Variablen-Regel (Δ / 1.000 Berechtigte · ${seedTag})`, font: { size: 13.5 } },
    xaxis: { title: "Diskrete Budgetstufe (keine Interpolation)", type: "category" },
    yaxis: { title: "Δ Verhinderte pro 1.000 Berechtigte" },
    shapes: [{ type: "line", x0: -0.4, x1: 3.4, y0: 0, y1: 0, line: { color: "#0f172a", width: 2.0, dash: "dash" } }],
    annotations: [{ x: "20 %", y: 0.25, text: "2-Var.-Regel = 0", showarrow: false, font: { size: 10.5 } }],
    legend: { orientation: "h", y: -0.25 },
    margin: { t: 44, b: 82, l: 58, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  // Rechter Plot: Absolute Werte bei der gewählten diskreten Budgetstufe
  const absSpecs = [
    { key: "admin_rule_2var", name: "2-Var.-Regel", color: "#d97706", show: true },
    { key: "ml_risk_score", name: "ML-Risiko", color: "#dc2626", show: true },
    { key: "t_learner_cate", name: "T-Learner", color: "#2563eb", show: true },
    { key: "dr_aipw_cate", name: "DR-AIPW", color: "#0f766e", show: true },
    { key: "pilot_regime_cate", name: "50/50-Pilot", color: "#7c3aed", show: STATE.showPilot },
    { key: "oracle_features_paired_learner", name: "Orakel-Lerner*", color: "#475569", show: isHead && STATE.showRefs },
    { key: "exante_conditional_oracle_bound", name: "Ex-ante-MC*", color: "#0f172a", show: isHead && STATE.showRefs }
  ].filter(s => s.show);

  const absEntries = absSpecs.map(s => byId(`${prefix}_b${bSel}_${s.key}`));
  const absY = absEntries.map(e => e.value);
  const absErrP = absEntries.map(e => { const [, hi] = intervalPair(e, unc); return hi !== null ? Math.max(0, hi - e.value) : 0; });
  const absErrM = absEntries.map(e => { const [lo] = intervalPair(e, unc); return lo !== null ? Math.max(0, e.value - lo) : 0; });

  Plotly.newPlot("plot-alloc-abs", [{
    type: "bar",
    x: absSpecs.map(s => s.name),
    y: absY,
    marker: { color: absSpecs.map(s => s.color) },
    error_y: { type: "data", symmetric: false, array: absErrP, arrayminus: absErrM, visible: true, thickness: 1.7 },
    text: absY.map(v => fmt(v, 1)),
    textposition: "outside"
  }], {
    title: { text: `Verhinderte pro 1.000 Berechtigte bei ${bSel} % (${isHead ? "Kopfzahl" : "Stunden"}, ${uncLbl})`, font: { size: 13 } },
    yaxis: { title: "Verhinderte Nicht-Abschlüsse / 1.000", rangemode: "tozero" },
    margin: { t: 44, b: 64, l: 58, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  document.getElementById("alloc-table-title").textContent =
    `${bSel} % ${isHead ? "Kopfzahlbudget" : "Stundenäquivalent"} · ${seedTag} · ${uncLbl}`;

  document.getElementById("table-alloc").innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Strategie</th>
          <th class="num">Mittel (/ 1.000 Berechtigte)</th>
          <th class="num">95 %-KI (Durchschnitt)</th>
          <th class="num">Kohorten-Quantile (p2,5–p97,5)</th>
        </tr>
      </thead>
      <tbody>
        ${absSpecs.map((s, i) => {
          const e = absEntries[i];
          return `<tr>
            <td>${s.name}</td>
            <td class="num"><strong>${fmt(e.value, 2)}</strong></td>
            <td class="num">[${fmt(e.ci_low, 2)}; ${fmt(e.ci_high, 2)}]</td>
            <td class="num">[${fmt(e.q025, 2)}; ${fmt(e.q975, 2)}]</td>
          </tr>`;
        }).join("")}
      </tbody>
    </table>
  `;

  // Fairness Drill-down
  const fair = REG.structured_views.fairness_r20 || {};
  const fg = document.getElementById("fair-group").value;
  const fr = document.getElementById("fair-regime").value;
  const fReg = (fair.regimes || {})[fr] || {};
  const fPols = Object.keys(fReg);
  const fLbl = {
    admin_rule_2var: "2-Var.-Regel",
    ml_risk_score: "ML-Risiko",
    ml_risk_score_blind: "ML-Risiko (blind)",
    t_learner_cate: "T-Learner",
    dr_aipw_cate: "DR-AIPW",
    dr_aipw_cate_blind: "DR-AIPW (blind)",
    pilot_regime_cate: "50/50-Pilot",
    oracle_features_paired_learner: "Orakel-Lerner"
  };
  const gEnc = (fair.group_encoding || {})[fg] || { group_0: "Gruppe 0", group_1: "Gruppe 1" };
  const g0 = fPols.map(p => ((((fReg[p] || {})[fg] || {}).group_0 || {}).offer_rate_pct || {}).mean);
  const g1 = fPols.map(p => ((((fReg[p] || {})[fg] || {}).group_1 || {}).offer_rate_pct || {}).mean);

  Plotly.newPlot("plot-fairness", [
    { type: "bar", name: `${gEnc.group_0} — Angebotsquote (%)`, x: fPols.map(p => fLbl[p] || p), y: g0, marker: { color: "#64748b" }, text: g0.map(v => fmt(v, 1) + " %"), textposition: "outside" },
    { type: "bar", name: `${gEnc.group_1} — Angebotsquote (%)`, x: fPols.map(p => fLbl[p] || p), y: g1, marker: { color: "#0f766e" }, text: g1.map(v => fmt(v, 1) + " %"), textposition: "outside" }
  ], {
    barmode: "group",
    title: { text: `Angebotsquoten nach Subgruppe (R = ${fair.n_seeds || 20} Seeds)`, font: { size: 13 } },
    yaxis: { title: "Anteil mit Angebot (%)", rangemode: "tozero" },
    legend: { orientation: "h", y: -0.24 },
    margin: { t: 40, b: 74, l: 54, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const kOpt = byId("knap_n_proven_optimal");
  const kTot = byId("knap_total_solves");
  const kRep = byId("knap_n_repaired_solves");
  const cases = REG.structured_views.cases || {};
  const cA = cases.case_A || {};
  const cB = cases.case_B || {};
  document.getElementById("knapsack-and-cases").innerHTML = `
    <div class="grid-3">
      <div class="kpi"><div class="k-lbl">0/1-Knapsack-Vertrag (HiGHS)</div><div class="k-val">${kOpt.value} / ${kTot.value} optimal</div><div class="k-note">Reparaturen im Strict-Modus: ${kRep.value}</div></div>
      <div class="kpi" style="border-color:var(--red)"><div class="k-lbl">Einzelfall A · ${cA.studierenden_id || "—"}</div><div class="k-val">Ex-ante ${fmtSigned(cA.exante_cate_pp, 1)} pp → Real 0</div><div class="k-note">Trotz hoher Chance (${fmt(cA.expected_rescues_out_of_K, 0)}/20 Replikate) im realisierten Lauf Abbruch.</div></div>
      <div class="kpi" style="border-color:var(--green)"><div class="k-lbl">Einzelfall B · ${cB.studierenden_id || "—"}</div><div class="k-val">Ex-ante ${fmtSigned(cB.exante_cate_pp, 1)} pp → Real +1</div><div class="k-note">Zufälliger Rettungstreffer trotz nur ${fmt(cB.expected_rescues_out_of_K, 0)}/20 geretteten Replikaten.</div></div>
    </div>
  `;

  const q3Proof = [
    byId("sim_t2_eligible_n"),
    byId("sim_t2_full_access_arr_pp"),
    byId(`${prefix}_b${bSel}_admin_rule_2var`),
    byId(`${prefix}_b${bSel}_ml_risk_score`),
    byId(`${prefix}_b${bSel}_dr_aipw_cate`),
    dDrCur,
    kOpt,
    kRep,
    byId("crowd_g10_b5_pilot"),
    byId("crowd_g10_b15_dr_minus_admin")
  ];
  document.getElementById("proof-alloc").innerHTML = renderProofTable(q3Proof);
  renderDontBox("dont-alloc", [
    byId("pol_r50_b10_dr_aipw_cate"),
    byId("pol_r50_b10_delta_dr_aipw_minus_admin_2var"),
    byId("pol_h20_b10_delta_dr_aipw_minus_admin_2var"),
    byId("knap_n_proven_optimal"),
    byId("crowd_g10_b15_dr_minus_admin")
  ]);
  renderCrowdingDrilldown();
  renderOpeDrilldown();
}

function renderOpeDrilldown() {
  const ope = REG.structured_views.off_policy_evaluation_r20 || {};
  const bObj = (ope.budgets || {})[STATE.opeBudget];
  if (!bObj) return;
  const pols = [
    ["admin_rule_2var", "2-Var.-Regel"],
    ["ml_risk_score", "ML-Risiko"],
    ["t_learner_cate", "T-Learner"],
    ["dr_aipw_cate", "DR-AIPW"],
    ["pilot_regime_cate", "50/50-Pilot"]
  ];
  const lbls = pols.map(([, n]) => n);
  const trues = pols.map(([k]) => bObj.policies[k].true_prevented_per_1000.mean);
  const obsDr = pols.map(([k]) => bObj.policies[k].observational_world_A_ope.dr_ope.mean_est);
  const pilIpw = pols.map(([k]) => bObj.policies[k].pilot_50_50_ope.ipw.mean_est);
  const pilDr = pols.map(([k]) => bObj.policies[k].pilot_50_50_ope.dr_ope.mean_est);

  Plotly.newPlot("plot-ope-compare", [
    { type: "bar", name: "Wahrheit (Parallelwelten)", x: lbls, y: trues, marker: { color: "#0f172a" }, text: trues.map(v => fmt(v, 1)), textposition: "outside" },
    { type: "bar", name: "Beobachtungs-DR-OPE (Welt A)", x: lbls, y: obsDr, marker: { color: "#dc2626" }, text: obsDr.map(v => fmt(v, 1)), textposition: "outside" },
    { type: "bar", name: "50/50-Pilot IPW", x: lbls, y: pilIpw, marker: { color: "#2563eb" }, text: pilIpw.map(v => fmt(v, 1)), textposition: "outside" },
    { type: "bar", name: "50/50-Pilot DR-OPE", x: lbls, y: pilDr, marker: { color: "#059669" }, text: pilDr.map(v => fmt(v, 1)), textposition: "outside" }
  ], {
    barmode: "group",
    title: { text: `Off-Policy Evaluation (${STATE.opeBudget === "budget_10pct" ? "10 %" : "20 %"} Kontingent, R = ${ope.n_seeds} Seeds)`, font: { size: 13 } },
    yaxis: { title: "Geschätzte verhinderte / 1.000 Berechtigte" },
    legend: { orientation: "h", y: -0.25 },
    margin: { t: 42, b: 80, l: 56, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const dr = bObj.policies.dr_aipw_cate;
  const rkO = bObj.ranking.observational_world_A_ope;
  const rkP = bObj.ranking.pilot_50_50_ope;
  document.getElementById("table-ope").innerHTML = `
    <table>
      <thead>
        <tr>
          <th>OPE-Verfahren (auf DR-AIPW, R = ${ope.n_seeds})</th>
          <th class="num">Mittel (Wahr = ${fmt(dr.true_prevented_per_1000.mean, 2)})</th>
          <th class="num">Bias</th>
          <th class="num">RMSE</th>
          <th class="num">95 %-KI-Überdeckung</th>
          <th class="num">Spearman ρ (5 Strategien)</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>Beobachtungs-DR-OPE (nur Welt A, kein Pilot)</td><td class="num">${fmt(dr.observational_world_A_ope.dr_ope.mean_est, 2)}</td><td class="num">${fmtSigned(dr.observational_world_A_ope.dr_ope.bias, 2)}</td><td class="num">${fmt(dr.observational_world_A_ope.dr_ope.rmse, 2)}</td><td class="num">${fmt(dr.observational_world_A_ope.dr_ope.coverage_95_pct, 1)} %</td><td class="num">${fmt(rkO.dr_ope.mean_spearman_rho, 3)}</td></tr>
        <tr><td>50/50-Pilot IPW (1 Ausgang/Person)</td><td class="num">${fmt(dr.pilot_50_50_ope.ipw.mean_est, 2)}</td><td class="num">${fmtSigned(dr.pilot_50_50_ope.ipw.bias, 2)}</td><td class="num">${fmt(dr.pilot_50_50_ope.ipw.rmse, 2)}</td><td class="num">${fmt(dr.pilot_50_50_ope.ipw.coverage_95_pct, 1)} %</td><td class="num">${fmt(rkP.ipw.mean_spearman_rho, 3)}</td></tr>
        <tr><td><strong>50/50-Pilot DR-OPE (Varianzreduktion −${fmt(dr.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct, 1)} % vs. IPW)</strong></td><td class="num"><strong>${fmt(dr.pilot_50_50_ope.dr_ope.mean_est, 2)}</strong></td><td class="num"><strong>${fmtSigned(dr.pilot_50_50_ope.dr_ope.bias, 2)}</strong></td><td class="num"><strong>${fmt(dr.pilot_50_50_ope.dr_ope.rmse, 2)}</strong></td><td class="num"><strong>${fmt(dr.pilot_50_50_ope.dr_ope.coverage_95_pct, 1)} %</strong></td><td class="num"><strong>${fmt(rkP.dr_ope.mean_spearman_rho, 3)}</strong></td></tr>
      </tbody>
    </table>
  `;
}

function renderCasesView() {
  const tr = REG.structured_views.parallel_world_trajectories || {};
  const c = (tr.cases || {})[STATE.caseType];
  if (!c) return;
  const bp = c.baseline_profile;
  const wB = c.world_B_no_support;
  const wA = c.world_A_voluntary_support;
  const outLbl = (o) => o === "abschluss" ? "Studienabschluss" : (o === "beobachteter_abbruch" ? "Beobachteter Abbruch" : "Am Horizont aktiv");

  document.getElementById("case-profile-cards").innerHTML = `
    <div class="kpi" style="border-color:var(--slate)">
      <div class="k-lbl">Identisches Startprofil · ${c.studierenden_id}</div>
      <div class="k-val">${bp.studiengang}</div>
      <div class="k-note">HZB-Note ${fmt(bp.hzb_note, 2)} · Erwerb ${fmt(bp.erwerbstaetigkeit_std, 0)} h/Woche · ${bp.erstakademiker ? "Erstakademiker:in" : "Akademikerhaus"}</div>
    </div>
    <div class="kpi" style="border-color:${wB.y_noncompletion_h16 === 0 ? "var(--green)" : "var(--red)"}">
      <div class="k-lbl">Welt B (ohne Angebot)</div>
      <div class="k-val">${outLbl(wB.outcome)} (${wB.duration_semesters} Sem.)</div>
      <div class="k-note">${wB.total_cp} CP erreicht · ${wB.total_modules_dropped} Modulabwürfe wegen Zeitlast</div>
    </div>
    <div class="kpi" style="border-color:${wA.y_noncompletion_h16 === 0 ? "var(--green)" : "var(--red)"}">
      <div class="k-lbl">Welt A (freiwilliger Zugang)</div>
      <div class="k-val">${outLbl(wA.outcome)} (${wA.duration_semesters} Sem.)</div>
      <div class="k-note">${wA.total_cp} CP · ${wA.total_support_uses} Support-Nutzungen (${fmt(wA.total_support_hours, 0)} h) · ${wA.total_modules_dropped} Modulabwürfe</div>
    </div>
  `;
  document.getElementById("case-takeaway-box").innerHTML = `<strong>${c.title}:</strong> ${c.takeaway}`;

  const suppMarks = wA.semesters.filter(s => s.support_hours > 0);
  Plotly.newPlot("plot-case-cp", [
    { type: "scatter", mode: "lines+markers", name: `Welt B ohne Angebot (${outLbl(wB.outcome)})`, x: wB.semesters.map(s => s.fachsemester), y: wB.semesters.map(s => s.cp_cum), line: { color: "#64748b", width: 2.8, dash: "dash" }, marker: { size: 8 } },
    { type: "scatter", mode: "lines+markers", name: `Welt A mit Angebot (${outLbl(wA.outcome)})`, x: wA.semesters.map(s => s.fachsemester), y: wA.semesters.map(s => s.cp_cum), line: { color: "#0f766e", width: 3.0 }, marker: { size: 8 } },
    { type: "scatter", mode: "markers", name: "Support genutzt in Welt A", x: suppMarks.map(s => s.fachsemester), y: suppMarks.map(s => s.cp_cum), marker: { color: "#d97706", size: 13, symbol: "star" } }
  ], {
    title: { text: `Kumulierter Studienfortschritt (ECTS-CP) derselben Person ${c.studierenden_id}`, font: { size: 13.5 } },
    xaxis: { title: "Fachsemester", dtick: 1 },
    yaxis: { title: "Kumulierte Credit Points (Ziel: 180 CP)", rangemode: "tozero" },
    legend: { orientation: "h", y: -0.24 },
    margin: { t: 44, b: 78, l: 58, r: 16 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const maxSem = Math.max(wA.duration_semesters, wB.duration_semesters);
  const byFsB = Object.fromEntries(wB.semesters.map(s => [s.fachsemester, s]));
  const byFsA = Object.fromEntries(wA.semesters.map(s => [s.fachsemester, s]));
  const rows = [];
  for (let fs = 1; fs <= maxSem; fs++) {
    const rb = byFsB[fs];
    const ra = byFsA[fs];
    const cellB = rb ? `${rb.cp_cum} CP · Note ${fmt(rb.gpa_sem, 2)} · ${rb.fails_sem} Fehlvers.` : "<em>nicht mehr eingeschrieben</em>";
    const suppTxt = (ra && ra.support_hours > 0) ? ` <span class="badge badge-amber">${ra.support_types.join("+")} (${fmt(ra.support_hours, 0)} h)</span>` : "";
    const cellA = ra ? `${ra.cp_cum} CP · Note ${fmt(ra.gpa_sem, 2)} · ${ra.fails_sem} Fehlvers.${suppTxt}` : "<em>nicht mehr eingeschrieben</em>";
    rows.push(`<tr><td><strong>Sem. ${fs}</strong></td><td>${cellB}</td><td>${cellA}</td></tr>`);
  }
  document.getElementById("table-case-semesters").innerHTML = `
    <table>
      <thead><tr><th>Fachsemester</th><th>Welt B (ohne Angebot)</th><th>Welt A (mit freiwilligem Angebot)</th></tr></thead>
      <tbody>${rows.join("")}</tbody>
    </table>
  `;
}

function renderCrowdingDrilldown() {
  const cr = REG.structured_views.capacity_crowding_r20;
  if (!cr) return;
  const pa = cr.direct_efficacy_decay;
  const pb = (cr.endogenous_load_crowding || {})[STATE.crowdGamma] || {};
  const effKeys = ["eff_100pct", "eff_080pct", "eff_065pct", "eff_050pct", "eff_035pct", "eff_020pct"];
  const effLbls = ["1,00", "0,80", "0,65", "0,50", "0,35", "0,20"];
  const budKeys = ["budget_5pct", "budget_10pct", "budget_15pct", "budget_20pct"];
  const budLbls = ["5 %", "10 %", "15 %", "20 %"];
  const polSpecs = [
    { k: "pilot_regime_cate", n: "50/50-Pilot", c: "#7c3aed", d: "dash" },
    { k: "dr_aipw_cate", n: "DR-AIPW", c: "#0f766e", d: "solid" },
    { k: "admin_rule_2var", n: "2-Var.-Regel", c: "#d97706", d: "solid" },
    { k: "ml_risk_score", n: "ML-Risiko", c: "#dc2626", d: "dot" }
  ];

  const noteEl = document.getElementById("crowd-clamp-note");
  if (STATE.crowdGamma === "gamma_2_0") {
    noteEl.style.display = "block";
    noteEl.innerHTML = "<strong>Methodischer Randhinweis zu γ = 2,0:</strong> Bei 15–20 % Kopfzahl fällt <code>f(u) ≈ 0,14–0,19</code> leicht unter den niedrigsten direkt simulierten Stützpunkt <code>f = 0,20</code> und wird dort gekappt (deshalb der leichte Wiederanstieg von 15 % auf 20 %). Für <code>γ = 0,5</code> und <code>γ = 1,0</code> liegen alle <code>f(u)</code> streng innerhalb des simulierten Rasters <code>[0,20; 1,00]</code>.";
  } else {
    noteEl.style.display = "none";
  }

  Plotly.newPlot("plot-crowd-parta", polSpecs.map(s => ({
    type: "scatter", mode: "lines+markers", name: s.n,
    x: effLbls,
    y: effKeys.map(fk => pa[fk].budget_10pct.strategies[s.k].prevented_per_1000.mean),
    line: { color: s.c, width: 2.5, dash: s.d }
  })), {
    title: { text: "Teil A · Exakte Dämpfung f (10 % Kopfzahl · Rangfolge stabil)", font: { size: 12.8 } },
    xaxis: { title: "Wirkungsfaktor f nach Sem. 2", type: "category" },
    yaxis: { title: "Verhindert / 1.000 Berechtigte", rangemode: "tozero" },
    legend: { orientation: "h", y: -0.26 },
    margin: { t: 42, b: 78, l: 54, r: 14 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  const gLblMap = { gamma_0_0: "γ = 0,0", gamma_0_5: "γ = 0,5", gamma_1_0: "γ = 1,0", gamma_2_0: "γ = 2,0*" };
  Plotly.newPlot("plot-crowd-partb", polSpecs.map(s => ({
    type: "scatter", mode: "lines+markers", name: s.n,
    x: budLbls,
    y: budKeys.map(bk => ((pb[bk] || {}).strategies || {})[s.k].prevented_per_1000.mean),
    line: { color: s.c, width: 2.6, dash: s.d }
  })), {
    title: { text: `Teil B · Endogene Auslastungs-Überfüllung (${gLblMap[STATE.crowdGamma]})`, font: { size: 12.8 } },
    xaxis: { title: "Kopfzahl-Kontingent", type: "category" },
    yaxis: { title: "Verhindert / 1.000 Berechtigte", rangemode: "tozero" },
    legend: { orientation: "h", y: -0.26 },
    margin: { t: 42, b: 78, l: 54, r: 14 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent"
  }, { responsive: true, displayModeBar: false });

  document.getElementById("table-crowd").innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Kontingent (${gLblMap[STATE.crowdGamma]}, R = 20)</th>
          <th class="num">2-Var.-Regel (u / f)</th>
          <th class="num">DR-AIPW (u / f)</th>
          <th class="num">50/50-Pilot (u / f)</th>
          <th class="num">Δ DR − 2-Var. (95 %-KI)</th>
        </tr>
      </thead>
      <tbody>
        ${budKeys.map((bk, idx) => {
          const st = pb[bk].strategies;
          const d = pb[bk].paired_deltas.dr_minus_admin;
          const fmtCell = (obj) => `<strong>${fmt(obj.prevented_per_1000.mean, 2)}</strong> <span style="color:#64748b;font-size:0.79rem;">(u=${fmt(obj.utilization_ratio_u.mean, 2)}, f=${fmt(obj.effective_efficacy_f.mean, 2)})</span>`;
          return `<tr>
            <td>${budLbls[idx]}</td>
            <td class="num">${fmtCell(st.admin_rule_2var)}</td>
            <td class="num">${fmtCell(st.dr_aipw_cate)}</td>
            <td class="num">${fmtCell(st.pilot_regime_cate)}</td>
            <td class="num"><strong>${fmtSigned(d.mean, 2)}</strong> [${fmtSigned(d.ci95_mean[0], 2)}; ${fmtSigned(d.ci95_mean[1], 2)}]</td>
          </tr>`;
        }).join("")}
      </tbody>
    </table>
  `;
}

function switchTab(tabId) {
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === tabId));
  document.querySelectorAll("section.panel").forEach(p => p.classList.toggle("active", p.id === "panel-" + tabId));
  window.dispatchEvent(new Event("resize"));
}

async function init() {
  try {
    const res = await fetch("results_registry.json");
    if (!res.ok) throw new Error("HTTP " + res.status);
    REG = await res.json();
  } catch (_err) {
    if (window.__DEEPSUPPORT_REGISTRY__) {
      REG = window.__DEEPSUPPORT_REGISTRY__;
    } else {
      throw _err;
    }
  }
  const ver = "v" + (REG.package_version || "5.16.0");
  document.getElementById("meta-ver").textContent = ver;
  document.getElementById("foot-ver").textContent = ver;
  document.getElementById("registry-meta").textContent = `${REG.n_entries} geprüfte Kennzahlen · ${ver}`;

  document.querySelectorAll(".tab-btn").forEach(btn => btn.addEventListener("click", () => switchTab(btn.dataset.tab)));

  document.querySelectorAll("[data-risk-ep]").forEach(btn => btn.addEventListener("click", () => {
    STATE.riskEp = btn.dataset.riskEp;
    document.querySelectorAll("[data-risk-ep]").forEach(b => b.classList.toggle("active", b === btn));
    renderRiskView();
  }));
  document.querySelectorAll("[data-risk-scope]").forEach(btn => btn.addEventListener("click", () => {
    STATE.riskScope = btn.dataset.riskScope;
    document.querySelectorAll("[data-risk-scope]").forEach(b => b.classList.toggle("active", b === btn));
    renderRiskView();
  }));

  document.getElementById("btn-mat-sim").addEventListener("click", () => { STATE.matrixObserver = false; renderEffectView(); });
  document.getElementById("btn-mat-obs").addEventListener("click", () => { STATE.matrixObserver = true; renderEffectView(); });
  document.querySelectorAll("[data-lad-world]").forEach(btn => btn.addEventListener("click", () => {
    STATE.ladderWorld = btn.dataset.ladWorld;
    document.querySelectorAll("[data-lad-world]").forEach(b => b.classList.toggle("active", b === btn));
    renderEffectView();
  }));

  document.querySelectorAll("[data-alloc-mode]").forEach(btn => btn.addEventListener("click", () => {
    STATE.allocMode = btn.dataset.allocMode;
    document.querySelectorAll("[data-alloc-mode]").forEach(b => b.classList.toggle("active", b === btn));
    renderAllocationView();
  }));
  document.querySelectorAll("[data-alloc-budget]").forEach(btn => btn.addEventListener("click", () => {
    STATE.allocBudget = parseInt(btn.dataset.allocBudget, 10);
    document.querySelectorAll("[data-alloc-budget]").forEach(b => b.classList.toggle("active", b === btn));
    renderAllocationView();
  }));
  document.querySelectorAll("[data-unc-mode]").forEach(btn => btn.addEventListener("click", () => {
    STATE.uncMode = btn.dataset.uncMode;
    document.querySelectorAll("[data-unc-mode]").forEach(b => b.classList.toggle("active", b === btn));
    renderAllocationView();
  }));
  document.getElementById("chk-pilot").addEventListener("change", (e) => { STATE.showPilot = e.target.checked; renderAllocationView(); });
  document.getElementById("chk-refs").addEventListener("change", (e) => { STATE.showRefs = e.target.checked; renderAllocationView(); });
  document.getElementById("fair-group").addEventListener("change", renderAllocationView);
  document.getElementById("fair-regime").addEventListener("change", renderAllocationView);
  document.querySelectorAll("[data-crowd-gamma]").forEach(btn => btn.addEventListener("click", () => {
    STATE.crowdGamma = btn.dataset.crowdGamma;
    document.querySelectorAll("[data-crowd-gamma]").forEach(b => b.classList.toggle("active", b === btn));
    renderCrowdingDrilldown();
  }));
  document.querySelectorAll("[data-surv-grp]").forEach(btn => btn.addEventListener("click", () => {
    STATE.survGroup = btn.dataset.survGrp;
    document.querySelectorAll("[data-surv-grp]").forEach(b => b.classList.toggle("active", b === btn));
    renderRiskView();
  }));
  document.querySelectorAll("[data-ope-budget]").forEach(btn => btn.addEventListener("click", () => {
    STATE.opeBudget = btn.dataset.opeBudget;
    document.querySelectorAll("[data-ope-budget]").forEach(b => b.classList.toggle("active", b === btn));
    renderOpeDrilldown();
  }));
  document.querySelectorAll("[data-case-type]").forEach(btn => btn.addEventListener("click", () => {
    STATE.caseType = btn.dataset.caseType;
    document.querySelectorAll("[data-case-type]").forEach(b => b.classList.toggle("active", b === btn));
    renderCasesView();
  }));

  renderCoreWorldsOverview();
  renderRiskView();
  renderEffectView();
  renderAllocationView();
  renderCasesView();
}

window.addEventListener("DOMContentLoaded", init);
</script>
</body>
</html>
"""


def main() -> None:
    if not REGISTRY_PATH.exists():
        raise FileNotFoundError(
            f"Ergebnisregister fehlt ({REGISTRY_PATH}). Bitte zuerst `scripts/build_results_registry.py` ausführen."
        )
    # Prüfe, dass das Register valides JSON ist
    raw_json_text = REGISTRY_PATH.read_text(encoding="utf-8")
    reg = json.loads(raw_json_text)
    if not reg.get("entries") or not reg.get("by_id"):
        raise ValueError(f"Ergebnisregister {REGISTRY_PATH} ist unvollständig.")

    SITE_DIR.mkdir(parents=True, exist_ok=True)
    html_path = SITE_DIR / "index.html"
    html_path.write_text(HTML_TEMPLATE, encoding="utf-8")

    # Dünner JS-Wrapper aus derselben Einzelquelle für lokalen Doppelklick (file://)
    js_path = SITE_DIR / "results_registry.js"
    js_path.write_text(f"window.__DEEPSUPPORT_REGISTRY__ = {raw_json_text.strip()};\n", encoding="utf-8")

    # Entferne veraltetes Zweit-Bundle `data.json`, damit `results_registry.json` die einzige Wahrheit bleibt
    legacy_data = SITE_DIR / "data.json"
    if legacy_data.exists():
        legacy_data.unlink()

    print(
        f"[OK] Geführter 4-Ansichten-Ergebnisexplorer gebaut: {html_path} ({html_path.stat().st_size} B) "
        f"+ {js_path.name} auf Basis von {REGISTRY_PATH.name} ({reg['n_entries']} Kennzahlen)"
    )


if __name__ == "__main__":
    main()
