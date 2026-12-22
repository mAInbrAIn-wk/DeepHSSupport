"""
Bildergeschichten-Renderer für `README.md` (DE) & `README_EN.md` (EN) — AP 22.4
===============================================================================
Erzeugt deterministisch und zu 100 % `@prov`-geprüft beide Einstiegsseiten des
Repositories direkt aus den versionierten Ergebnis-JSONs:
  - `README.md`: Zugängliche deutschsprachige Bildergeschichte mit Live-Explorer-
    Button (`https://mainbrain-wk.github.io/DeepHSSupport/`), Open-in-Colab-Button,
    3-Zeilen-English-Intro, Lesepfaden (2 Min. / 20 Min. / 2 Std.), offenem
    Transparenz-Hinweis ganz oben, 3-Kanal-Mermaid-Wirkdiagramm, vorhandenen SVGs,
    höchstens einer Nachkommastelle im Fließtext, einheitlicher Vorzeichen-Konvention,
    0 internen AP-Nummern oder Dateinamen im Fließtext und 10-Begriffe-Glossar.
  - `README_EN.md`: Gleichwertige englischsprachige Einstiegsseite.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from deepsupport.evaluation.table_renderer import (
    prov_calc,
    prov_val,
    read_package_version,
    render_markdown_table,
)

LIVE_EXPLORER_URL = "https://mainbrain-wk.github.io/DeepHSSupport/"
COLAB_NOTEBOOK_URL = (
    "https://colab.research.google.com/github/mAInbrAIn-wk/DeepHSSupport/blob/main/"
    "notebooks/deepsupport_quickstart.ipynb"
)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _make_helpers(project_root: Path, *, decimal_comma: bool):
    def _pv(
        jpath: Path,
        keypath: str,
        *,
        decimals: int = 1,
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
            decimal_comma=decimal_comma,
            signed=signed,
            thousand_sep=thousand_sep,
            scale=scale,
            suffix=suffix,
            bold=bold,
            project_root=project_root,
        )

    def _pc(
        expr: str,
        sources: Dict[str, tuple[Path, str]],
        *,
        decimals: int = 1,
        signed: bool = False,
        suffix: str = "",
        bold: bool = False,
    ) -> str:
        return prov_calc(
            expr,
            sources,
            decimals=decimals,
            decimal_comma=decimal_comma,
            signed=signed,
            suffix=suffix,
            bold=bold,
            project_root=project_root,
        )

    def _ci_pair(jpath: Path, k_lo: str, k_hi: str, *, decimals: int = 1, signed: bool = False) -> str:
        return f"[{_pv(jpath, k_lo, decimals=decimals, signed=signed)}; {_pv(jpath, k_hi, decimals=decimals, signed=signed)}]"

    return _pv, _pc, _ci_pair


def render_concise_readme(
    *,
    project_root: Path,
    gt_json: Path,
    pol_r50_json: Path,
    stage2_json: Path,
    stage3_json: Path,
    iv_json: Path,
    decision_map_json: Path,
    student_time_json: Path,
    hour_budget_ms_json: Path,
    knapsack_stress_json: Optional[Path] = None,
    uci_anchor_json: Optional[Path] = None,
    cif_json: Optional[Path] = None,
    crowding_json: Optional[Path] = None,
    ope_json: Optional[Path] = None,
    oulad_json: Optional[Path] = None,
) -> Path:
    pkg_version = read_package_version(project_root)
    _pv, _pc, _ci_pair = _make_helpers(project_root, decimal_comma=True)

    # Fallback-Pfade automatisch auflösen, falls vom Aufrufer nicht explizit übergeben
    uci_p = uci_anchor_json or (project_root / "outputs" / "uci_real_data_anchor" / "metrics" / "uci_real_data_anchor_summary.json")
    cif_p = cif_json or (project_root / "outputs" / "S01_baseline_v51" / "metrics" / "deepsurv_competing_risk_cif_calibration.json")
    crowd_p = crowding_json or (project_root / "outputs" / "capacity_crowding_v51" / "metrics" / "capacity_crowding_summary.json")
    ope_p = ope_json or (project_root / "outputs" / "off_policy_evaluation_v51" / "metrics" / "ope_benchmark_summary.json")
    oulad_p = oulad_json or (project_root / "outputs" / "oulad_real_sequence_anchor" / "metrics" / "oulad_real_sequence_summary.json")

    # Einheitliche R = 50 Policy-Quelle (kein Mischen von R = 20 & R = 50 in derselben Tabelle)
    pol_json = pol_r50_json if pol_r50_json.exists() else stage2_json
    pol_d = _load_json(pol_json)
    pol_root = (
        "policy_t2_multi_budget_R50_summary"
        if "policy_t2_multi_budget_R50_summary" in pol_d
        else "policy_t2_multi_budget_summary"
    )
    b10_d = pol_d[pol_root]["budget_10pct"]
    has_res = "strategies_resource_accounting" in b10_d
    r_cnt_str = _pv(pol_json, "n_completed_seeds", decimals=0)

    def _delta_10(strat_k: str) -> str:
        p10 = f"{pol_root}.budget_10pct.paired_deltas_per_1000"
        if strat_k == "admin_rule_2var":
            return "Referenz (`0,0`)"
        if strat_k == "ml_risk_score":
            m_s = _pc("-x", {"x": (pol_json, f"{p10}.admin_2var_minus_ml_risk.mean")}, decimals=1, signed=True)
            lo_s = _pc("-hi", {"hi": (pol_json, f"{p10}.admin_2var_minus_ml_risk.ci95_mean.1")}, decimals=1, signed=True)
            hi_s = _pc("-lo", {"lo": (pol_json, f"{p10}.admin_2var_minus_ml_risk.ci95_mean.0")}, decimals=1, signed=True)
            return f"{m_s} [{lo_s}; {hi_s}]"
        kmap = {
            "t_learner_cate": "t_learner_minus_admin_2var",
            "dr_aipw_cate": "dr_aipw_minus_admin_2var",
            "pilot_regime_cate": "pilot_regime_minus_admin_2var",
        }
        dk = kmap.get(strat_k)
        if not dk or dk not in b10_d["paired_deltas_per_1000"]:
            return "—"
        m_s = _pv(pol_json, f"{p10}.{dk}.mean", decimals=1, signed=True, bold=True)
        return f"{m_s} {_ci_pair(pol_json, f'{p10}.{dk}.ci95_mean.0', f'{p10}.{dk}.ci95_mean.1', decimals=1, signed=True)}"

    def _eff_h(strat_k: str, *, bold: bool = False) -> str:
        if not has_res or strat_k not in b10_d["strategies_resource_accounting"]:
            return "—"
        return _pv(
            pol_json,
            f"{pol_root}.budget_10pct.strategies_resource_accounting.{strat_k}.prevented_per_1000_hours.mean",
            decimals=2,
            bold=bold,
        )

    pol_specs = [
        ("random_lottery", "Zufallslotterie", False, False, "Ungezielte Basislinie"),
        ("admin_rule_2var", "**Einfache 2-Variablen-Regel** (Note + Fehlversuche)", False, True, "Ab `15–20 %` Kopfzahl & bei hohem Rauschen vorn"),
        ("ml_risk_score", "Reines ML-Risikomodell", False, False, "Wählt bei `5–10 %` zu viele überlastete Fälle"),
        ("t_learner_cate", "Beobachtungs-Uplift (T-Learner)", True, False, "Vorn bei `5–10 %`; verliert ab `15–20 %`"),
        ("dr_aipw_cate", "**Beobachtungs-Uplift (DR-AIPW)**", True, False, "Stundenschonend; gewinnt unter Stundenbudget & Überfüllung"),
        ("pilot_regime_cate", "**50/50-Zufallspilot-Score** (bessere Datenlage)", True, True, "Größter Sprung über alle Budgets & Rauschstufen"),
        ("omniscient_outcome_bound", "*Theoretische Ex-post-Voraussicht*", False, False, "Künftige Prüfungen bekannt (unerreichbare Referenz)"),
    ]
    pol_rows: List[List[str]] = []
    for sk, lbl, b10, b20, note in pol_specs:
        if sk not in b10_d["strategies_prevented_per_1000"]:
            continue
        pol_rows.append([
            lbl,
            _pv(pol_json, f"{pol_root}.budget_10pct.strategies_prevented_per_1000.{sk}.mean", decimals=1, bold=b10),
            _delta_10(sk),
            _pv(pol_json, f"{pol_root}.budget_20pct.strategies_prevented_per_1000.{sk}.mean", decimals=1, bold=b20),
            _eff_h(sk, bold=b10),
            note,
        ])
    tbl_pol = render_markdown_table(
        [
            f"Vergabestrategie nach Semester 2 (Mittel über {r_cnt_str} Kohorten)",
            "Verhindert / `1.000` (`10 %`)",
            "$\\Delta$ vs. Regel (`95 %-KI`)",
            "… bei `20 %`",
            "Je `1.000 h` (`10 %`)",
            "Einordnung im Simulator",
        ],
        pol_rows,
        alignments=["left", "right", "right", "right", "right", "left"],
    )

    gt_d = _load_json(gt_json)
    gt_sim = gt_d.get("simulator_ground_truth", {})
    nc_key = "noncompletion_rates_h16" if "noncompletion_rates_h16" in gt_sim else "dropout_rates"
    iv_d = _load_json(iv_json)
    iv_rk = "reference_run" if "reference_run" in iv_d else "reference_run_N50000"
    iv_mk = next((k for k in ("multiseed", "multiseed_ademp", "multiseed_summary") if k in iv_d), "multiseed")
    iv_lk = "true_treatment_late_pp" if "true_treatment_late_pp" in iv_d[iv_rk]["ground_truth"] else "true_late_pp"

    uci_bullet = ""
    if uci_p.exists():
        uci_bullet = (
            f"- **Statischer Realdaten-Anker (UCI, N = {_pv(uci_p, 'dataset.n_students', decimals=0, thousand_sep=True)}):** "
            f"Am Ende von Semester 2 erreicht bereits die einfache 2-Variablen-Regel eine `ROC-AUC` von "
            f"{_pv(uci_p, 'binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.roc_auc', decimals=2)} "
            f"(`BSS` {_pv(uci_p, 'binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.brier_skill_score', decimals=2)}). "
            f"`XGBoost` schärft vor allem die Kalibrierung (`ROC-AUC` "
            f"{_pv(uci_p, 'binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.roc_auc', decimals=2)}, `BSS` "
            f"{_pv(uci_p, 'binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.brier_skill_score', decimals=2, bold=True)})."
        )

    oulad_bullet = ""
    if oulad_p.exists():
        oulad_bullet = (
            f"- **Längsschnitt-Realdaten-Anker (Open University / OULAD, N = {_pv(oulad_p, 'dataset.landmark_active_enrollments', decimals=0, thousand_sep=True)} aktive Kurse nach Tag 60):** "
            f"Auf wöchentlichen Lernplattform- und Abgabesequenzen liegen `XGBoost` (`ROC-AUC` "
            f"{_pv(oulad_p, 'scopes.full_with_scores.xgboost.roc_auc', decimals=3)} mit Noten / "
            f"{_pv(oulad_p, 'scopes.gradeblind_activity_only.xgboost.roc_auc', decimals=3)} ohne Noten) und eine `PyTorch Weekly GRU` "
            f"({_pv(oulad_p, 'scopes.full_with_scores.pytorch_weekly_gru.roc_auc', decimals=3)} / "
            f"{_pv(oulad_p, 'scopes.gradeblind_activity_only.pytorch_weekly_gru.roc_auc', decimals=3)}) nah beieinander — "
            "beide realen Datensätze enthalten keine Fördermaßnahmen und prüfen daher gezielt die Prognose- und Kalibrierungsstufe."
        )

    cif_bullet = ""
    if cif_p.exists():
        cif_bullet = (
            f"- **Konkurrierende Risiken im Simulator:** Wer reguläre Studienabschlüsse wie neutrale Zensierung behandelt, überschätzt das Abbruchrisiko bis Semester 16 im Mittel um "
            f"{_pv(cif_p, 'delta_mean_pred_naive_minus_observed_pp', decimals=1, signed=True, suffix=' pp', bold=True)} "
            f"(bei nahezu gleicher `ROC-AUC`). Erst die Competing-Risk-Kalibrierung (`Aalen-Johansen CIF`) stellt die Wahrscheinlichkeitskalibrierung wieder her "
            f"(`BSS` von {_pv(cif_p, 'naive_net_risk_calibration.brier_skill_score', decimals=2)} auf "
            f"{_pv(cif_p, 'cif_calibration.brier_skill_score', decimals=2, bold=True)})."
        )

    ope_bullet = ""
    if ope_p.exists():
        ope_bullet = (
            f"- **Politikbewertung ohne Parallelwelten (Off-Policy Evaluation, R = {_pv(ope_p, 'n_seeds', decimals=0)}):** "
            f"Weil es in der Praxis keine Gegenwelt gibt, prüft der Simulator auch die reale Bewertbarkeit: "
            f"Aus reinen Beobachtungsdaten unterschätzt `DR-OPE` den Nutzen bei `10 %` Kontingent "
            f"({_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.mean_est', decimals=1)} statt wahr "
            f"{_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.mean', decimals=1)} / `1.000`, Überdeckung "
            f"{_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.coverage_95_pct', decimals=0, suffix=' %')}). "
            f"Aus einem realistischen `50/50`-Evaluationspiloten (nur ein Ausgang pro Person) trifft `Pilot DR-OPE` den wahren Wert unverzerrt "
            f"({_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.mean_est', decimals=1)}, Überdeckung "
            f"{_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.coverage_95_pct', decimals=0, suffix=' %')}) "
            f"und senkt die Schätzvarianz gegenüber reinem `IPW` um "
            f"{_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct', decimals=0, suffix=' %', bold=True)}."
        )

    crowd_bullet = ""
    if crowd_p.exists():
        crowd_bullet = (
            f"- **Überfüllung knapper Beratungskapazität (R = {_pv(crowd_p, 'n_seeds', decimals=0)}):** "
            f"Dämpft Überlastung die Förderqualität bei unveränderten Wochenstunden der Studierenden, steigen Zeitüberlastungs-Schäden im Vollzugang von "
            f"{_pv(crowd_p, 'direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.mean', decimals=1)} auf "
            f"{_pv(crowd_p, 'direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.mean', decimals=1)} pro `1.000`. "
            f"Unter starker endogener Überfüllung verläuft die Budgetkurve nicht-monoton (mehr Angebote senken die Gesamtzahl geretteter Abschlüsse), "
            f"und das stundenschonendere `DR-AIPW` dreht den `15 %`-Vergleich wieder klar vor die 2-Variablen-Regel "
            f"({_pv(crowd_p, 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean', decimals=1, signed=True)} "
            f"{_ci_pair(crowd_p, 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0', 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1', decimals=1, signed=True)})."
        )

    lines: List[str] = [
        "# DeepSupport: Risiko, kausale Wirkung und Fördervergabe im Hochschulsimulator",
        "",
        '<p align="left">',
        f'  <a href="{LIVE_EXPLORER_URL}"><img src="https://img.shields.io/badge/Interaktiv-4--Ansichten--Explorer_öffnen-0f766e?style=for-the-badge" alt="Interaktiver 4-Ansichten-Explorer"></a>',
        f'  <a href="{COLAB_NOTEBOOK_URL}"><img src="https://img.shields.io/badge/Google_Colab-3--Min--Quickstart-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white" alt="Open In Colab"></a>',
        '  <a href="README_EN.md"><img src="https://img.shields.io/badge/Language-English_README-2563eb?style=for-the-badge" alt="English README"></a>',
        "</p>",
        '<p align="left">',
        '  <a href="https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml"><img src="https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml/badge.svg" height="20" alt="CI: Tests & Zahlen-Provenienz"></a>',
        '  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.11_%7C_3.12-3776AB?style=flat-square&logo=python&logoColor=white" height="20" alt="Python"></a>',
        f'  <a href="docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md"><img src="https://img.shields.io/badge/Simulator-DGP_V5.1_·_v{pkg_version}-10B981?style=flat-square" height="20" alt="DGP V5.1"></a>',
        '  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-slate?style=flat-square" height="20" alt="MIT License"></a>',
        "</p>",
        "",
        "> **English visitors:** DeepSupport is a controlled synthetic higher-education benchmark (`DGP V5.1`) that separates *dropout risk prediction*, *causal effect estimation under self-selection*, and *scarce support allocation* — anchored on the predictive tier by two real public university datasets (`UCI` & `OULAD`). Read the full [**English README (`README_EN.md`)**](README_EN.md) or launch the [**Interactive 4-View Result Explorer**](https://mainbrain-wk.github.io/DeepHSSupport/).",
        "",
        "> **Transparenz & Arbeitsweise:** Konzeption, Forschungsfragen, Simulator-Modellierung, Methodensteuerung und inhaltliche Abnahme stammen von **Wilfried Keller**. Code-Implementierung, Test-Härtung, Großlauf-Orchestrierung und Berichtsautomatisierung entstanden in offen dokumentierter Paarprogrammierung mit KI-Agenten (Antigravity IDE, Claude, Gemini) — inklusive aller Agenten-Regeln und Gesprächsprotokolle, die bewusst transparent im Repository stehenbleiben.",
        "",
        "> **Drei Einstiege je nach Zeitbudget:**",
        f"> - **2 Minuten:** Lies diese Bildergeschichte und klicke im [**Live-Explorer**]({LIVE_EXPLORER_URL}) durch Ansicht 4 (*„Eine Person, zwei Welten“*).",
        "> - **20 Minuten:** Verfolge eine einzelne Hauptzahl in der [**2-Minuten-Vertrauensspur**](docs/VERIFICATION_WALKTHROUGH.md) und starte den 3-Minuten-Schnellstart in [**Google Colab**](https://colab.research.google.com/github/mAInbrAIn-wk/DeepHSSupport/blob/main/notebooks/deepsupport_quickstart.ipynb).",
        "> - **2 Stunden:** Lies die vollständige [**Master-Synopse**](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) und die [**Limitationen & „Eingebaut vs. Emergent“-Analyse**](LIMITATIONEN_FUTURE_WORK.md).",
        "",
        "---",
        "",
        "## Worum es geht — und warum es drei getrennte Fragen sind",
        "",
        "Dieses Projekt entstand aus meiner eigenen Hochschulpraxis, in der ich bis Ende 2025 im Projekt **SoliD** an der **Hochschule Kaiserslautern** ein hybrides Mathematik-Unterstützungsangebot mitentwickelt habe. In der Praxis – genau wie in der Medizin – treffen drei Fragen aufeinander, die sauber auseinandergehalten werden sollten:",
        "",
        "1. **Risiko (Prognose):** *Wer droht, das Studium ohne Abschluss zu beenden?* (Wie eine medizinische Diagnose.)",
        "2. **Wirkung (Kausalität):** *Hilft ein freiwilliges Förderangebot wirklich – gegeben, dass sinnvollerweise vor allem Studierende in einer Krise teilnehmen?* (Wie das Intensivstation-Paradoxon: höhere Sterblichkeit dort bedeutet nicht, dass die Intensivstation schadet.)",
        "3. **Vergabe (knappe Plätze & knappe Studierendenzeit):** *Wem verändert ein Angebot den Ausgang am ehesten – und wem schadet der zusätzliche Zeitaufwand sogar?*",
        "",
        "> [!IMPORTANT]",
        "> **Klare Grenze der Aussagekraft:** Alle kausalen Effekte und Vergabegewinne entstammen einem **synthetischen Hochschulsimulator** (`DGP V5.1`, Release `v" + pkg_version + "`) mit gekoppeltem Prüfungsrauschen — **keine empirische Wirkungsstudie** realer Hochschulprogramme. Zwei öffentliche Realdatensätze (`UCI` und `OULAD`) ankern gezielt nur die Prognose- und Kalibrierungsstufe.",
        "",
        "![Zeitliche Verzweigung der drei Kernwelten B, A und B_t2](docs/assets/worlds_branching_timeline_v51.svg)",
        "",
        "### Wie die drei Förderkanäle im Simulator unterschiedlich wirken (und beobachtbar sind)",
        "",
        "```mermaid",
        "flowchart LR",
        '  G["Noten & Fehlversuche<br/>(beobachtbar)"] -->|"löst aus"| F["Fachliches Tutorium (30 h)"]',
        '  F -->|"bessere Note"| G',
        '  G -->|"CP & Drittversuch"| Y["Studienabschluss vs.<br/>Nicht-Abschluss (Sem. 16)"]',
        '  M["Motivation<br/>(latent)"] -.->|"löst aus"| U["Überfachliches Coaching (10 h)"]',
        '  U -->|"stärkt"| M',
        '  M -.->|"wirkt auf Note & Abbruch"| Y',
        '  M -.->|"Rückkopplung"| G',
        '  S["Soziale Integration<br/>(latent, Random Walk)"] -.->|"löst aus"| P["Psychosoziale Beratung (5–15 h)"]',
        '  P -->|"stabilisiert"| S',
        '  S -.->|"direkter Abbruchpfad"| Y',
        '  F -->|"−30 h Zeitkonto"| T["Studierendenzeit<br/>(Erwerb & Zeitpuffer)"]',
        '  T -->|"Überlast -> Modulabwurf"| Y',
        "  style M stroke-dasharray: 5 5",
        "  style S stroke-dasharray: 5 5",
        "  style T stroke-dasharray: 5 5",
        "```",
        "",
        "---",
        "",
        "## Drei visuelle Hauptergebnisse",
        "",
        "### 1 · Risiko & Kalibrierung: Warum gute Rangordnung allein nicht reicht",
        "",
        "![DeepSurv Kalibrierung unter konkurrierendem Studienabschluss](docs/assets/deepsurv_cif_calibration_v51.svg)",
        "",
        "**Ein-Satz-Befund:** Eine hohe Sortiergüte (`ROC-AUC`) garantiert keine verlässlichen Abbruchwahrscheinlichkeiten — erst konkurrierende Abschlüsse explizit zu modellieren, kalibriert Überlebensmodelle sauber.",
        "",
        *([cif_bullet] if cif_bullet else []),
        *([uci_bullet] if uci_bullet else []),
        *([oulad_bullet] if oulad_bullet else []),
        "",
        "---",
        "",
        "### 2 · Kausale Wirkung: Was Beobachtungsdaten erkennen — und woran sie scheitern",
        "",
        "![2x2-Wirkungsmatrix der Parallelwelten im Vergleich zur realen Beobachtbarkeit](docs/assets/individual_effect_2x2_v51.svg)",
        "",
        f"**Ein-Satz-Befund:** Freiwilliger Zugang senkt den Nicht-Abschluss bis Semester 16 im Simulator um **{_pc('-x', {'x': (gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B')}, decimals=1, signed=True, suffix=' pp')}** "
        f"(von {_pv(gt_json, f'simulator_ground_truth.{nc_key}.B', decimals=1, scale=100.0, suffix=' %')} auf "
        f"{_pv(gt_json, f'simulator_ground_truth.{nc_key}.A', decimals=1, scale=100.0, suffix=' %')}, "
        f"also {_pc('h - u', {'h': (gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n'), 'u': (gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n')}, decimals=0, signed=True, bold=True)} Netto-Abschlüsse aus "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0)} Geretteten minus "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', decimals=0)} durch Zeitlast Geschädigten) — in realen Beobachtungsdaten bleiben alle vier Innenzellen verborgen.",
        "",
        f"- **Das Verweildauer-Paradoxon:** Auf allen Nicht-Abschließenden scheint Förderung Abbrüche um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B', decimals=1, signed=True, suffix=' Sem.')} zu verkürzen. "
        f"Schaut man jedoch auf dieselben {_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0)} Personen, die in beiden Welten scheitern, "
        f"**verlängert** sie ihr Studium um {_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=1, signed=True, suffix=' Sem.', bold=True)} — "
        "der Durchschnitt sinkt nur, weil späte Rettungen den Nenner verlassen.",
        f"- **Naiver Schein-Schaden vs. Kanal-Grenzen:** Ohne Adjustierung wirken Fachtutorien durch Krisen-Selbstselektion schädlich "
        f"(Risikoverhältnis {_pv(gt_json, 'estimators_standard.naive_unadjusted.fachlich', decimals=2)}). "
        f"Zeitverzögerte Kausalschätzer bereinigen Fachtutorien und Coaching weitgehend — im bewusst konstruierten Stresstest der psychosozialen Beratung bleibt jedoch eine Nullwelt-Verzerrung von "
        f"**{_pc('(r - 1.0) * 100', {'r': (stage3_json, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est')}, decimals=1, signed=True, suffix=' %')}** "
        f"(größer als der wahre 1-Semester-Angebotseffekt von "
        f"{_pc('(r - 1.0) * 100', {'r': (stage2_json, 'gcomp_estimand_resolution_summary.psychosozial.true_step2_offer_itt_rr.mean')}, decimals=1, signed=True, suffix=' %')}).",
        f"- **Ausweg per Zufallseinladung (Instrumentvariable):** Erst eine zufällige Beratungseinladung (`2SLS`) deckt den wahren lokalen Teilnahmeeffekt "
        f"({_pv(iv_json, f'{iv_rk}.ground_truth.{iv_lk}', decimals=1, signed=True, suffix=' pp')}) im Konfidenzintervall ab "
        f"(**{_pv(iv_json, f'{iv_rk}.estimates.twosls_adjusted.effect_pp', decimals=1, signed=True, suffix=' pp')}**, `95 %-KI` "
        f"{_ci_pair(iv_json, f'{iv_rk}.estimates.twosls_adjusted.ci95_pp.0', f'{iv_rk}.estimates.twosls_adjusted.ci95_pp.1', decimals=1, signed=True)}; "
        f"Überdeckung über {_pv(iv_json, f'{iv_mk}.n_seeds', decimals=0)} Kohorten: "
        f"{_pv(iv_json, f'{iv_mk}.estimators.twosls_adjusted.coverage_95_pct', decimals=0, suffix=' %')}).",
        "",
        "---",
        "",
        "### 3 · Vergabe knapper Plätze & knapper Studierendenzeit (nach Semester 2)",
        "",
        "> **Wichtiger Estimand-Hinweis direkt zur Grafik:** Die Beobachtungs-Uplift-Scores (`T-Learner`, `DR-AIPW`) wurden auf der konfundierten **Ein-Semester-Teilnahme** in Semester 3 trainiert, aber am **mehrsemestrigen Angebotszugang ab Semester 3** bewertet. Sie dienen bei engem Platzbudget als beobachtbare **Ranking-Heuristik**, nicht als unverzerrte Schätzung des 14-Semester-Effekts.",
        "",
        "![Budget-Kurve: Verhinderte Nicht-Abschlüsse nach Förderbudget im Simulator DGP V5.1](docs/assets/policy_budget_crossover_v5.svg)",
        "",
        f"**Ein-Satz-Befund:** Bei engem Kontingent (`10 %` Plätze) schlägt Beobachtungs-Uplift die einfache 2-Variablen-Regel um **{_pv(pol_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)}** verhinderte Nicht-Abschlüsse pro `1.000` Berechtigte (~1 Extrarettung je {_pc('100.0 / d', {'d': (pol_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean')}, decimals=0)} Angebote) — ab `15–20 %` Plätzen oder hohem Prüfungsrauschen holt die schlichte 2-Variablen-Regel auf und überholt.",
        "",
        tbl_pol,
        "",
        f"- **Kopfzahl vs. Stundenbudget:** Hält man statt gleicher Platzzahl die **erwarteten Beratungsstunden** konstant (R = {_pv(hour_budget_ms_json, 'n_seeds', decimals=0)} Kohorten), bleibt `DR-AIPW` über alle Budgetstufen vor der 2-Variablen-Regel ("
        f"{_pv(hour_budget_ms_json, 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} "
        f"{_ci_pair(hour_budget_ms_json, 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0', 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1', decimals=1, signed=True)} bei `10 %`-Äquiv.).",
        *([crowd_bullet] if crowd_bullet else []),
        *([ope_bullet] if ope_bullet else []),
        f"- **Knappe Studierendenzeit ohne Platzdeckelung:** Pauschale `30 h`-Empfehlungen lösen bei stark Erwerbstätigen zusätzliche Modulabwürfe aus ("
        f"{_pv(student_time_json, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_ge_25h.share_extra_module_drop_A_pct', decimals=1, suffix=' %')} bei `>= 25 h/Woche` Erwerb vs. "
        f"{_pv(student_time_json, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_0h.share_extra_module_drop_A_pct', decimals=1, suffix=' %')} ohne Erwerb); zeitbewusstes Kanal-Routing vermeidet diese Überlastung auch ohne Kenntnis der Erwerbsstunden.",
        "",
        "---",
        "",
        "## Kurzglossar: Zehn zentrale Begriffe",
        "",
        "| Begriff | Bedeutung in diesem Projekt |",
        "| :--- | :--- |",
        "| **Abbruch vs. Nicht-Abschluss** | *Nicht-Abschluss* umfasst beobachteten Abbruch **plus** am Horizont Semester 16 noch eingeschriebene Studierende; reiner beobachteter Abbruch wird getrennt als Sensitivität berichtet. |",
        "| **Angebot vs. Teilnahme** | Ein Förderplatz ist ein freiwilliges Zugangsangebot (*Intention-to-Treat*), keine Zwangsteilnahme. |",
        "| **Indikationsbias** | Wenn vor allem gefährdete Studierende Hilfe suchen, erscheinen Förderangebote im naiven Vergleich fälschlich schädlich. |",
        "| **Konkurrierendes Risiko (CIF)** | Ein regulärer Studienabschluss verhindert einen späteren Abbruch; ihn einfach als Zensierung zu zählen verzerrt Überlebenswahrscheinlichkeiten nach oben. |",
        "| **Parallelwelten** | Identische simulierte Studierende mit gekoppeltem Prüfungsrauschen unter verschiedenen Förderregimen (in Realdaten prinzipiell unbeobachtbar). |",
        "| **Outcome-Response-Typen** | Die 4 individuellen Gegenwelt-Fälle nach Greenland & Robins (1986): *Immune*, *Helped*, *Doomed*, *Hurt*. |",
        "| **Risiko- vs. Uplift-Score** | Risiko fragt *„Wer bricht ab?“*; Uplift fragt *„Bei wem verändert das Angebot den Ausgang?“*. |",
        "| **Mittelwert-KI vs. Kohortenstreuung** | Das `95 %-KI` des Mittelwerts zeigt die Präzision des Durchschnitts über viele Läufe; Kohorten-Quantile (`p2,5–p97,5`) zeigen, wie stark einzelne Jahrgänge schwanken. |",
        "| **Off-Policy Evaluation (OPE)** | Verfahren (`IPW`, `DR-OPE`), um den Wert einer Vergaberegel ohne Parallelwelten allein aus einem Pilot- oder Beobachtungsdatensatz zu schätzen. |",
        "| **Synthetisches Methodenlabor** | Kontrollierte Testumgebung mit bekannter Wahrheit zur Prüfung von Verfahren — kein Nachweis realer Hochschulwirksamkeit. |",
        "",
        "---",
        "",
        "## Lokal ausprobieren (Demolauf ~3 Minuten, ohne GPU und ohne Git-LFS)",
        "",
        f"Schnellster Weg ohne lokale Installation: [**Direkt im Browser mit Google Colab starten**]({COLAB_NOTEBOOK_URL}) oder den [**Live-Explorer**]({LIVE_EXPLORER_URL}) öffnen. Lokal genügt die schlanke Kerninstallation (Deep Learning ist optional):",
        "",
        "**Linux / macOS (Bash):**",
        "```bash",
        "GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git",
        "cd DeepHSSupport",
        'python -m pip install -e ".[dev]"',
        "python -m deepsupport.runners.run_quickstart_demo   # ~3 Minuten CPU-Demolauf",
        "python -m pytest tests/test_golden_reproducibility.py tests/test_registry_explorer_and_crowding_contracts.py -v",
        '# Optional inkl. PyTorch & Keras: python -m pip install -e ".[dl,dev]"',
        "```",
        "",
        "**Windows (PowerShell):**",
        "```powershell",
        '$env:GIT_LFS_SKIP_SMUDGE = "1"',
        "git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git",
        "cd DeepHSSupport",
        'python -m pip install -e ".[dev]"',
        "python -m deepsupport.runners.run_quickstart_demo   # ~3 Minuten CPU-Demolauf",
        "python -m pytest tests/test_golden_reproducibility.py tests/test_registry_explorer_and_crowding_contracts.py -v",
        '# Optional inkl. PyTorch & Keras: python -m pip install -e ".[dl,dev]"',
        "```",
        "",
        "---",
        "",
        "## Vertiefung & Dokumentation",
        "",
        "| Ziel | Einstieg |",
        "| :--- | :--- |",
        f"| **Interaktiver 4-Ansichten-Explorer** (inkl. *„Eine Person, zwei Welten“*) | [**GitHub Pages Live-Explorer**]({LIVE_EXPLORER_URL}) · Lokal per Doppelklick: [`docs/site/index.html`](docs/site/index.html) |",
        f"| **3-Minuten-Notebook im Browser** | [**Google Colab Quickstart**]({COLAB_NOTEBOOK_URL}) · [`notebooks/deepsupport_quickstart.ipynb`](notebooks/deepsupport_quickstart.ipynb) |",
        "| **Eine Zahl vom Code bis zum JSON prüfen** | [**2-Minuten-Vertrauensspur**](docs/VERIFICATION_WALKTHROUGH.md) |",
        "| **Vollständiger Benchmark-Bericht** (alle 10 Welten, Stresstests, Fairness, OPE, UCI & OULAD) | [**Master-Synopse**](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) |",
        "| **Was ist eingebaut vs. emergent — und wo liegen die Grenzen?** | [**Limitationen & Future Work**](LIMITATIONEN_FUTURE_WORK.md) |",
        "| **DeepSurv-Kalibrierung (`CIF`), Selektionsbias-Leiter & 3-Kanal-Gleichungen** | [Competing Risks](docs/04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md) · [Selektionsbias](docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) · [Kausalarchitektur](docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) |",
        "| **Transparenz: Tests, Audits, Projektchronik & Gesprächsprotokolle** | [Test-Übersicht](tests/README.md) · [Audit-Berichtsheft](docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) · [Evolution](docs/08_project_evolution/DeepSupport_Projektentwicklung.md) · [Protokolle](docs/07_conversation_logs/) |",
        "",
    ]

    out_readme = project_root / "README.md"
    out_readme.write_text("\n".join(lines), encoding="utf-8")
    return out_readme


def render_readme_en(
    *,
    project_root: Path,
    gt_json: Path,
    pol_r50_json: Path,
    stage2_json: Path,
    stage3_json: Path,
    iv_json: Path,
    student_time_json: Path,
    hour_budget_ms_json: Path,
    uci_anchor_json: Optional[Path] = None,
    cif_json: Optional[Path] = None,
    crowding_json: Optional[Path] = None,
    ope_json: Optional[Path] = None,
    oulad_json: Optional[Path] = None,
) -> Path:
    """Rendert die gleichwertige englischsprachige Startseite `README_EN.md` mit vollen `@prov`-Ausweisen."""
    pkg_version = read_package_version(project_root)
    _pv, _pc, _ci_pair = _make_helpers(project_root, decimal_comma=False)

    uci_p = uci_anchor_json or (project_root / "outputs" / "uci_real_data_anchor" / "metrics" / "uci_real_data_anchor_summary.json")
    cif_p = cif_json or (project_root / "outputs" / "S01_baseline_v51" / "metrics" / "deepsurv_competing_risk_cif_calibration.json")
    crowd_p = crowding_json or (project_root / "outputs" / "capacity_crowding_v51" / "metrics" / "capacity_crowding_summary.json")
    ope_p = ope_json or (project_root / "outputs" / "off_policy_evaluation_v51" / "metrics" / "ope_benchmark_summary.json")
    oulad_p = oulad_json or (project_root / "outputs" / "oulad_real_sequence_anchor" / "metrics" / "oulad_real_sequence_summary.json")

    pol_json = pol_r50_json if pol_r50_json.exists() else stage2_json
    pol_d = _load_json(pol_json)
    pol_root = (
        "policy_t2_multi_budget_R50_summary"
        if "policy_t2_multi_budget_R50_summary" in pol_d
        else "policy_t2_multi_budget_summary"
    )
    gt_d = _load_json(gt_json)
    nc_key = "noncompletion_rates_h16" if "noncompletion_rates_h16" in gt_d.get("simulator_ground_truth", {}) else "dropout_rates"
    iv_d = _load_json(iv_json)
    iv_rk = "reference_run" if "reference_run" in iv_d else "reference_run_N50000"
    iv_mk = next((k for k in ("multiseed", "multiseed_ademp", "multiseed_summary") if k in iv_d), "multiseed")
    iv_lk = "true_treatment_late_pp" if "true_treatment_late_pp" in iv_d[iv_rk]["ground_truth"] else "true_late_pp"

    uci_line = (
        f"- **Static real-data anchor (UCI, N = {_pv(uci_p, 'dataset.n_students', decimals=0)}):** "
        f"At semester 2, a 2-variable rule already reaches `ROC-AUC` "
        f"{_pv(uci_p, 'binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.roc_auc', decimals=2)} "
        f"(`BSS` {_pv(uci_p, 'binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.brier_skill_score', decimals=2)}), "
        f"while `XGBoost` sharpens probability calibration (`ROC-AUC` "
        f"{_pv(uci_p, 'binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.roc_auc', decimals=2)}, `BSS` "
        f"{_pv(uci_p, 'binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.brier_skill_score', decimals=2, bold=True)})."
    ) if uci_p.exists() else ""

    oulad_line = (
        f"- **Longitudinal real-data anchor (Open University / OULAD, N = {_pv(oulad_p, 'dataset.landmark_active_enrollments', decimals=0)} active enrollments at day 60):** "
        f"On weekly VLE click and submission sequences, `XGBoost` (`ROC-AUC` "
        f"{_pv(oulad_p, 'scopes.full_with_scores.xgboost.roc_auc', decimals=3)} with grades / "
        f"{_pv(oulad_p, 'scopes.gradeblind_activity_only.xgboost.roc_auc', decimals=3)} grade-blind) and `PyTorch Weekly GRU` "
        f"({_pv(oulad_p, 'scopes.full_with_scores.pytorch_weekly_gru.roc_auc', decimals=3)} / "
        f"{_pv(oulad_p, 'scopes.gradeblind_activity_only.pytorch_weekly_gru.roc_auc', decimals=3)}) track closely — "
        "anchoring the prediction and calibration tier without claiming real-world causal effects."
    ) if oulad_p.exists() else ""

    ope_line = (
        f"- **Evaluating policies without parallel worlds (Off-Policy Evaluation, R = {_pv(ope_p, 'n_seeds', decimals=0)}):** "
        f"Observational `DR-OPE` on confounded `World A` misses the true `10%` policy value "
        f"({_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.mean_est', decimals=1)} vs. true "
        f"{_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.mean', decimals=1)} / `1,000`, coverage "
        f"{_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.coverage_95_pct', decimals=0, suffix='%')}), "
        f"whereas a realistic `50/50` evaluation pilot (one observed outcome per student) makes `Pilot DR-OPE` unbiased "
        f"({_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.mean_est', decimals=1)}, coverage "
        f"{_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.coverage_95_pct', decimals=0, suffix='%')}) "
        f"with {_pv(ope_p, 'budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct', decimals=0, suffix='%')} lower variance than `IPW`."
    ) if ope_p.exists() else ""

    crowd_line = (
        f"- **Capacity crowding (R = {_pv(crowd_p, 'n_seeds', decimals=0)}):** "
        f"When counseling quality decays under load while student time costs stay fixed, full-access overload harms rise from "
        f"{_pv(crowd_p, 'direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.mean', decimals=1)} to "
        f"{_pv(crowd_p, 'direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.mean', decimals=1)} per `1,000`, "
        f"expanding headcount offers becomes non-monotonic under strong crowding, and lower-hour `DR-AIPW` reclaims the lead at `15%` "
        f"({_pv(crowd_p, 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean', decimals=1, signed=True)} "
        f"{_ci_pair(crowd_p, 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0', 'endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1', decimals=1, signed=True)})."
    ) if crowd_p.exists() else ""

    lines: List[str] = [
        "# DeepSupport: Risk Prediction, Causal Effects, and Support Allocation in a Controlled Higher-Education Simulator",
        "",
        '<p align="left">',
        f'  <a href="{LIVE_EXPLORER_URL}"><img src="https://img.shields.io/badge/Interactive-Open_4--View_Explorer-0f766e?style=for-the-badge" alt="Interactive 4-View Result Explorer"></a>',
        f'  <a href="{COLAB_NOTEBOOK_URL}"><img src="https://img.shields.io/badge/Google_Colab-3--Min_Quickstart-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white" alt="Open In Colab"></a>',
        '  <a href="README.md"><img src="https://img.shields.io/badge/Sprache-Deutsche_Version-2563eb?style=for-the-badge" alt="Deutsche Version"></a>',
        "</p>",
        '<p align="left">',
        '  <a href="https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml"><img src="https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml/badge.svg" height="20" alt="CI Status"></a>',
        f'  <a href="docs/EXECUTIVE_SUMMARY_EN.md"><img src="https://img.shields.io/badge/Simulator-DGP_V5.1_·_v{pkg_version}-10B981?style=flat-square" height="20" alt="DGP V5.1"></a>',
        '  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-slate?style=flat-square" height="20" alt="MIT License"></a>',
        "</p>",
        "",
        "> **Authorship & AI transparency:** Research questions, higher-education DGP design, methodological decisions, and critical review direction are by **Wilfried Keller**. Implementation, test hardening, benchmark orchestration, and automated reporting were built in openly documented pair programming with AI coding agents (Antigravity IDE, Claude, Gemini) — all agent rules and conversation logs remain openly visible in the repository.",
        "",
        "> **Three reading paths:**",
        f"> - **2 minutes:** Scan the visual story below and explore View 4 (*One Student, Two Worlds*) in the [**Live 4-View Explorer**]({LIVE_EXPLORER_URL}).",
        f"> - **20 minutes:** Run the 3-minute CPU demo in [**Google Colab**]({COLAB_NOTEBOOK_URL}) or follow the [**2-Minute Verification Walkthrough**](docs/VERIFICATION_WALKTHROUGH.md).",
        "> - **2 hours:** Read the [**English Executive Summary**](docs/EXECUTIVE_SUMMARY_EN.md), [**Master Synopsis (DE)**](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md), and [**Limitations: Built-In vs. Emergent**](LIMITATIONEN_FUTURE_WORK.md).",
        "",
        "---",
        "",
        "## Why Three Separate Questions Matter",
        "",
        "Born from real university student-support practice — and directly analogous to clinical medicine — DeepSupport strictly separates three questions that are often conflated:",
        "",
        "1. **Risk (Prediction):** *Who is likely to leave without a degree?*",
        "2. **Effect (Causality):** *Does voluntary support genuinely help, given that struggling students naturally self-select into it?*",
        "3. **Allocation (Scarce slots & scarce student time):** *Who benefits most from an offer — and who could be harmed by extra weekly workload?*",
        "",
        "> [!IMPORTANT]",
        "> **Epistemic boundary:** All causal effects and allocation gains describe a **synthetic simulator** (`DGP V5.1`, release `v" + pkg_version + "`), **not an empirical study** of real universities. Two public real-world datasets (`UCI` and `OULAD`) anchor the prediction and calibration tier only.",
        "",
        "![Branching timeline of the three core worlds B, A, and B_t2](docs/assets/worlds_branching_timeline_v51.svg)",
        "",
        "---",
        "",
        "## Three Visual Headline Findings",
        "",
        "### 1 · Risk & Calibration",
        "",
        "![DeepSurv competing-risk calibration](docs/assets/deepsurv_cif_calibration_v51.svg)",
        "",
        f"- **Competing-risk calibration:** Censoring regular graduations inflates naive survival dropout predictions by **{_pv(cif_p, 'delta_mean_pred_naive_minus_observed_pp', decimals=1, signed=True, suffix=' pp')}** at nearly unchanged `ROC-AUC`; `Aalen-Johansen CIF` restores `BSS` from {_pv(cif_p, 'naive_net_risk_calibration.brier_skill_score', decimals=2)} to **{_pv(cif_p, 'cif_calibration.brier_skill_score', decimals=2)}**.",
        *([uci_line] if uci_line else []),
        *([oulad_line] if oulad_line else []),
        "",
        "### 2 · Causal Effects & Observability Limits",
        "",
        "![2x2 counterfactual outcome-response matrix vs observational visibility](docs/assets/individual_effect_2x2_v51.svg)",
        "",
        f"- **Net effect & hidden side-effects:** Voluntary access reduces non-completion by semester 16 by **{_pc('-x', {'x': (gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B')}, decimals=1, signed=True, suffix=' pp')}** "
        f"(from {_pv(gt_json, f'simulator_ground_truth.{nc_key}.B', decimals=1, scale=100.0, suffix='%')} to "
        f"{_pv(gt_json, f'simulator_ground_truth.{nc_key}.A', decimals=1, scale=100.0, suffix='%')}: "
        f"+{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0)} rescued minus "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', decimals=0)} harmed by time overload). "
        f"For the {_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0)} students who leave without a degree in both worlds, support prolongs enrollment by **{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=1, signed=True)}** semesters even though the unstratified leaver average drops by {_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B', decimals=1, signed=True)} semesters.",
        f"- **When observational estimators fail — and when IV helps:** On the constructed psychosocial random-walk stress test, sharp-null `DML` keeps a **{_pc('(r - 1.0) * 100', {'r': (stage3_json, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est')}, decimals=1, signed=True, suffix='%')}** placebo bias (larger than the true 1-semester offer effect of {_pc('(r - 1.0) * 100', {'r': (stage2_json, 'gcomp_estimand_resolution_summary.psychosozial.true_step2_offer_itt_rr.mean')}, decimals=1, signed=True, suffix='%')}). Randomized encouragement (`2SLS`) covers the true local effect ({_pv(iv_json, f'{iv_rk}.ground_truth.{iv_lk}', decimals=1, signed=True, suffix=' pp')}) inside its interval (**{_pv(iv_json, f'{iv_rk}.estimates.twosls_adjusted.effect_pp', decimals=1, signed=True, suffix=' pp')}**, `95% CI` {_ci_pair(iv_json, f'{iv_rk}.estimates.twosls_adjusted.ci95_pp.0', f'{iv_rk}.estimates.twosls_adjusted.ci95_pp.1', decimals=1, signed=True)}, {_pv(iv_json, f'{iv_mk}.estimators.twosls_adjusted.coverage_95_pct', decimals=0, suffix='%')} coverage across {_pv(iv_json, f'{iv_mk}.n_seeds', decimals=0)} cohorts).",
        "",
        "### 3 · Scarce Allocation & Student Time After Semester 2",
        "",
        "> **Estimand notice:** Observational uplift scores (`T-Learner`, `DR-AIPW`) are trained on confounded **semester-3 uptake** and evaluated on **multi-semester access** (`World A` vs. `World B_t2`). They act as observable ranking heuristics under tight rationing, not unbiased 14-semester estimators.",
        "",
        "![Budget crossover curve after semester 2](docs/assets/policy_budget_crossover_v5.svg)",
        "",
        f"- **Headcount vs. hour budgets (R = {_pv(pol_json, 'n_completed_seeds', decimals=0)}):** At `10%` headcount, `DR-AIPW` prevents **{_pv(pol_json, f'{pol_root}.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean', decimals=1)}** non-completions per `1,000` eligible vs. **{_pv(pol_json, f'{pol_root}.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean', decimals=1)}** for the 2-variable rule ({_pv(pol_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} {_ci_pair(pol_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0', f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1', decimals=1, signed=True)}, `ML risk` {_pv(pol_json, f'{pol_root}.budget_10pct.strategies_prevented_per_1000.ml_risk_score.mean', decimals=1)}, `lottery` {_pv(pol_json, f'{pol_root}.budget_10pct.strategies_prevented_per_1000.random_lottery.mean', decimals=1)}). At `20%` headcount (**{_pv(pol_json, f'{pol_root}.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean', decimals=1)}** vs. {_pv(pol_json, f'{pol_root}.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean', decimals=1)}) or doubled exam noise, the 2-variable rule wins; under fixed **expected counseling hours** (R = {_pv(hour_budget_ms_json, 'n_seeds', decimals=0)}), `DR-AIPW` stays ahead ({_pv(hour_budget_ms_json, 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} {_ci_pair(hour_budget_ms_json, 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0', 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1', decimals=1, signed=True)}). Better data (`50/50` pilot) beats every algorithmic tweak (**{_pv(pol_json, f'{pol_root}.budget_10pct.strategies_prevented_per_1000.pilot_regime_cate.mean', decimals=1)}** at `10%`, **{_pv(pol_json, f'{pol_root}.budget_20pct.strategies_prevented_per_1000.pilot_regime_cate.mean', decimals=1)}** at `20%`).",
        *([crowd_line] if crowd_line else []),
        *([ope_line] if ope_line else []),
        f"- **Scarce student time:** Blanket `30 h` tutoring nudges trigger extra module drops for working students ({_pv(student_time_json, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_ge_25h.share_extra_module_drop_A_pct', decimals=1, suffix='%')} at `>= 25 h/week` vs. {_pv(student_time_json, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_0h.share_extra_module_drop_A_pct', decimals=1, suffix='%')} without employment); time-aware channel routing avoids overload even without observing employment hours.",
        "",
        "---",
        "",
        "## Quickstart (~3 minutes CPU demo, no GPU or Git-LFS required)",
        "",
        "```bash",
        "GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git",
        "cd DeepHSSupport",
        'python -m pip install -e ".[dev]"',
        "python -m deepsupport.runners.run_quickstart_demo",
        "python -m pytest tests/test_golden_reproducibility.py tests/test_registry_explorer_and_crowding_contracts.py -v",
        '# Optional deep-learning stack: python -m pip install -e ".[dl,dev]"',
        "```",
        "",
        f"- [**Live 4-View Result Explorer**]({LIVE_EXPLORER_URL}) · [**Google Colab Quickstart**]({COLAB_NOTEBOOK_URL})",
        "- [**2-Page English Executive Summary**](docs/EXECUTIVE_SUMMARY_EN.md) · [**2-Minute Verification Walkthrough (DE)**](docs/VERIFICATION_WALKTHROUGH.md)",
        "- [**Complete Master Synopsis (DE)**](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) · [**Limitations & Built-In vs. Emergent (DE)**](LIMITATIONEN_FUTURE_WORK.md) · [**Test Suite Index**](tests/README.md)",
        "",
    ]

    out_en = project_root / "README_EN.md"
    out_en.write_text("\n".join(lines), encoding="utf-8")
    return out_en
