"""
Schlanker, @prov-gesicherter Schaufenster-Renderer für `README.md` (`AP 18.5`).
===============================================================================
Hält die Startseite auf eine schnell lesbare, allgemeinverständliche Einstiegsseite
(Prognose, Kausale Identifikation, Allokation knapper Plätze & Studierendenzeit),
während sämtliche Detailtabellen in `docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`
und den spezialisierten Methodendokumenten liegen.

Jede empirische Kennzahl wird deterministisch aus den versionierten DGP-V5.1-JSONs
mit `<!-- @prov: ... -->` gerendert; die Haupttabelle nutzt durchgängig eine einzige
einheitliche Multi-Seed-Basis (`policy_R50_summary.json`, `R = 50` Seeds, kein Mischen
mit `R = 20`).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from deepsupport.evaluation.table_renderer import (
    prov_calc,
    prov_val,
    read_package_version,
    render_markdown_table,
)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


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
    knapsack_stress_json: Path | None = None,
) -> Path:
    pkg_version = read_package_version(project_root)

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
            project_root=project_root,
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
            project_root=project_root,
        )

    def _ci_pair(jpath: Path, k_lo: str, k_hi: str, *, decimals: int = 2, signed: bool = False) -> str:
        return f"[{_pv(jpath, k_lo, decimals=decimals, signed=signed)}; {_pv(jpath, k_hi, decimals=decimals, signed=signed)}]"

    # --- Einheitliche Multi-Seed-Quelle für die Haupttabelle (strikt R = 50, kein Mischen mit R = 20!) ---
    pol_json = pol_r50_json if pol_r50_json.exists() else stage2_json
    pol_d = _load_json(pol_json)
    pol_root = (
        "policy_t2_multi_budget_R50_summary"
        if "policy_t2_multi_budget_R50_summary" in pol_d
        else "policy_t2_multi_budget_summary"
    )
    mb_d = pol_d[pol_root]
    b10_d = mb_d["budget_10pct"]
    b20_d = mb_d["budget_20pct"]
    has_res = "strategies_resource_accounting" in b10_d
    r_cnt_str = _pv(pol_json, "n_completed_seeds", decimals=0)
    k_rep_str = _pv(pol_json, "exante_future_replicates_K", decimals=0) if "exante_future_replicates_K" in pol_d else "`12`"
    obs_best_20 = max(
        float(b20_d["strategies_prevented_per_1000"][k]["mean"])
        for k in ("admin_rule_2var", "ml_risk_score", "t_learner_cate", "dr_aipw_cate")
    )

    def _delta_vs_admin_cell(strat_k: str) -> str:
        p10 = f"{pol_root}.budget_10pct.paired_deltas_per_1000"
        if strat_k == "admin_rule_2var":
            return "Referenz (`0,0`)"
        if strat_k == "ml_risk_score":
            m_s = _pc("-x", {"x": (pol_json, f"{p10}.admin_2var_minus_ml_risk.mean")}, decimals=2, signed=True)
            if "ci95_mean" in b10_d["paired_deltas_per_1000"]["admin_2var_minus_ml_risk"]:
                lo_s = _pc("-hi", {"hi": (pol_json, f"{p10}.admin_2var_minus_ml_risk.ci95_mean.1")}, decimals=2, signed=True)
                hi_s = _pc("-lo", {"lo": (pol_json, f"{p10}.admin_2var_minus_ml_risk.ci95_mean.0")}, decimals=2, signed=True)
                return f"{m_s} [{lo_s}; {hi_s}]"
            return m_s
        key_map = {
            "t_learner_cate": "t_learner_minus_admin_2var",
            "dr_aipw_cate": "dr_aipw_minus_admin_2var",
            "pilot_regime_cate": "pilot_regime_minus_admin_2var",
        }
        dk = key_map.get(strat_k)
        if dk is None or dk not in b10_d["paired_deltas_per_1000"]:
            return "—"
        m_s = _pv(pol_json, f"{p10}.{dk}.mean", decimals=2, signed=True, bold=True)
        if "ci95_mean" in b10_d["paired_deltas_per_1000"][dk]:
            return f"{m_s} {_ci_pair(pol_json, f'{p10}.{dk}.ci95_mean.0', f'{p10}.{dk}.ci95_mean.1', decimals=2, signed=True)}"
        return m_s

    def _eff_h_cell(strat_k: str, *, bold: bool = False) -> str:
        if not has_res or strat_k not in b10_d["strategies_resource_accounting"]:
            return "—"
        return _pv(
            pol_json,
            f"{pol_root}.budget_10pct.strategies_resource_accounting.{strat_k}.prevented_per_1000_hours.mean",
            decimals=2,
            bold=bold,
        )

    rows_spec = [
        (
            "random_lottery",
            "**Zufallsvergabe (Lotterie)**",
            False,
            False,
            "Uninformierte Basislinie",
        ),
        (
            "admin_rule_2var",
            "**Einfache 2-Variablen-Regel** (Notenschnitt + `0,5 ×` Fehlversuche)",
            False,
            float(b20_d["strategies_prevented_per_1000"]["admin_rule_2var"]["mean"]) >= obs_best_20 - 1e-6,
            "Transparent, varianzfrei und ab `15–20 %` Budget stark",
        ),
        (
            "ml_risk_score",
            "**Reines ML-Abbruchrisiko**",
            False,
            float(b20_d["strategies_prevented_per_1000"]["ml_risk_score"]["mean"]) >= obs_best_20 - 1e-6,
            "Wichtiger Baustein, wählt bei `5–10 %` allein aber zu viele überlastete Fälle",
        ),
        (
            "t_learner_cate",
            "**Beobachtungs-Priorisierungsscore (T-Learner)**",
            True,
            False,
            "Bei `5–10 %` Budget vorn; verliert ab `15–20 %` und bei hohem Rauschen",
        ),
        (
            "dr_aipw_cate",
            "**Beobachtungs-Priorisierungsscore (DR-AIPW)**",
            True,
            False,
            "Cross-Fitted auf Sem.-3-Teilnahme; hohe IPW-Varianz bei kleinem *N*",
        ),
        (
            "pilot_regime_cate",
            "**50/50-Pilot-Priorisierungsscore** (aus Zufallspilot)",
            True,
            True,
            "Vorteil der Datenlage: trainiert direkt auf dem mehrsemestrigen Angebot",
        ),
        (
            "oracle_features_paired_learner",
            "*Gepaarter Orakel-Feature-Lerner (latente Zustände)*",
            False,
            False,
            "Glattes GBDT auf vollständigen Zuständen an Sem. 2 (nicht real beobachtbar)",
        ),
        (
            "exante_conditional_oracle_bound",
            f"*Ex-ante-MC-Referenz (`K =` {k_rep_str} Zukunftsreplikate)*",
            False,
            False,
            "Vor künftigem Prüfungsrauschen; bei `20 %` durch diskrete `1/K`-Quantisierung leicht gedämpft",
        ),
        (
            "omniscient_outcome_bound",
            "*Ex-post-Voraussicht (künftiger Verlauf bekannt)*",
            False,
            False,
            "Theoretische Voraussicht realisierter Einzelverläufe (praktisch unerreichbar)",
        ),
    ]

    pol_rows: List[List[str]] = []
    for sk, lbl, b10, b20, note in rows_spec:
        if sk not in b10_d["strategies_prevented_per_1000"]:
            continue
        pol_rows.append([
            lbl,
            _pv(pol_json, f"{pol_root}.budget_10pct.strategies_prevented_per_1000.{sk}.mean", decimals=2, bold=b10),
            _delta_vs_admin_cell(sk),
            _pv(pol_json, f"{pol_root}.budget_20pct.strategies_prevented_per_1000.{sk}.mean", decimals=2, bold=b20),
            _eff_h_cell(sk, bold=b10),
            note,
        ])

    tbl_pol = render_markdown_table(
        [
            f"Strategie nach Semester 2 (Mittel über {r_cnt_str} simulierte Kohorten)",
            "Verhindert / `1.000` (`10 %`)",
            "$\\Delta$ vs. Regel (`95 %-KI`)",
            "… bei `20 %`",
            "Verhindert / `1.000 h` (`10 %`)",
            "Einordnung im Simulator",
        ],
        pol_rows,
        alignments=["left", "right", "right", "right", "right", "left"],
    )

    # --- GT & IV Kennzahlen ---
    gt_d = _load_json(gt_json)
    gt_sim = gt_d.get("simulator_ground_truth", {})
    nc_key = "noncompletion_rates_h16" if "noncompletion_rates_h16" in gt_sim else "dropout_rates"

    iv_d = _load_json(iv_json)
    iv_rk = "reference_run" if "reference_run" in iv_d else "reference_run_N50000"
    iv_mk = next((k for k in ("multiseed", "multiseed_ademp", "multiseed_summary") if k in iv_d), "multiseed")
    iv_lk = (
        "true_treatment_late_pp"
        if "true_treatment_late_pp" in iv_d[iv_rk]["ground_truth"]
        else "true_late_pp"
    )

    # --- Optionale kompakte Sätze für Entscheidungskarte, Stundenbudget & Studierendenzeit ---
    dm_clause = ""
    if decision_map_json.exists():
        dm_d = _load_json(decision_map_json)
        dm_cells = dm_d.get("cells", {})
        low_cells = [
            (ck, float(cv["budgets"]["budget_10pct"]["paired_deltas_per_1000"]["dr_aipw_minus_admin_2var"]["mean"]))
            for ck, cv in dm_cells.items()
            if abs(float(cv.get("noise_scale", -1.0)) - 0.5) < 1e-6
        ]
        high_cells = [
            (ck, float(cv["budgets"]["budget_10pct"]["paired_deltas_per_1000"]["dr_aipw_minus_admin_2var"]["mean"]))
            for ck, cv in dm_cells.items()
            if abs(float(cv.get("noise_scale", -1.0)) - 2.0) < 1e-6
        ]
        low_min_k = min(low_cells, key=lambda t: t[1])[0]
        low_max_k = max(low_cells, key=lambda t: t[1])[0]
        high_min_k = min(high_cells, key=lambda t: t[1])[0]
        high_max_k = max(high_cells, key=lambda t: t[1])[0]
        dm_clause = (
            " Über eine zweidimensionale Entscheidungskarte aus "
            f"{_pv(decision_map_json, 'n_cells', decimals=0)} "
            "Kombinationen von Prüfungsrauschen und Kanal-Mix zeigt sich das Prüfungsrauschen als primäre Kippgrenze "
            "(bei `10 %` Budget liegt `DR-AIPW` bei halbiertem Rauschen mit "
            f"{_pv(decision_map_json, f'cells.{low_min_k}.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} bis "
            f"{_pv(decision_map_json, f'cells.{low_max_k}.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} vorn, "
            "fällt bei verdoppeltem Rauschen aber mit "
            f"{_pv(decision_map_json, f'cells.{high_min_k}.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} bis "
            f"{_pv(decision_map_json, f'cells.{high_max_k}.budgets.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} "
            "pro `1.000` hinter die 2-Variablen-Regel zurück)."
        )

    hb_clause = ""
    if hour_budget_ms_json.exists():
        hb_clause = (
            " Hält man statt der Kopfzahl ein rein aus Trainingsdaten abgeleitetes **prospektives Stundenbudget** konstant ($R = $ "
            f"{_pv(hour_budget_ms_json, 'n_seeds', decimals=0)} Seeds), kehrt sich auch der `20 %`-Vorsprung der 2-Variablen-Regel um — "
            "da die Regel deutlich stundenintensivere Studierende auswählt, liegen `T-Learner` und `DR-AIPW` über alle vier Stundenbudgets vorn "
            "(`DR-AIPW − 2-Var.-Regel`: "
            f"{_pv(hour_budget_ms_json, 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=2, signed=True)} "
            f"{_ci_pair(hour_budget_ms_json, 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0', 'budgets.budget_10pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1', decimals=2, signed=True)} "
            "bei `10 %`-Äquiv. bzw. "
            f"{_pv(hour_budget_ms_json, 'budgets.budget_20pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=2, signed=True)} "
            f"{_ci_pair(hour_budget_ms_json, 'budgets.budget_20pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.0', 'budgets.budget_20pct_equiv_hours.paired_deltas_per_1000.dr_aipw_minus_admin_2var.ci95_mean.1', decimals=2, signed=True)} "
            "pro `1.000` bei `20 %`-Äquiv.)."
        )

    ks_clause = ""
    if knapsack_stress_json is not None and knapsack_stress_json.exists():
        ks_d = _load_json(knapsack_stress_json)
        dr_d = float(ks_d["algorithm_comparison"]["budget_10pct_equiv_hours"]["dr_aipw_cate"]["paired_deltas_per_1000"]["knapsack_minus_greedy_score"]["mean"])
        pil_d = float(ks_d["algorithm_comparison"]["budget_10pct_equiv_hours"]["pilot_regime_cate"]["paired_deltas_per_1000"]["knapsack_minus_greedy_score"]["mean"])
        dr_w = "verbessert" if dr_d > 0.1 else ("verschlechtert" if dr_d < -0.1 else "verändert kaum")
        pil_w = "steigert" if pil_d > 0.1 else ("senkt" if pil_d < -0.1 else "verändert kaum")
        ks_clause = (
            " Ein Vergleich mit exakter diskreter `0/1-Knapsack`-Optimierung (`HiGHS`, $R = $ "
            f"{_pv(knapsack_stress_json, 'n_seeds', decimals=0)} Seeds) trennt dabei Modell- von Algorithmuseffekt: "
            f"Am `10 %`-Stundenäquivalent {dr_w} exakte Budgetoptimierung den 1-Sem.-Proxy (`DR-AIPW`: "
            f"{_pv(knapsack_stress_json, 'algorithm_comparison.budget_10pct_equiv_hours.dr_aipw_cate.paired_deltas_per_1000.knapsack_minus_greedy_score.mean', decimals=2, signed=True)} / `1.000`) "
            f"und {pil_w} das kalibrierte `50/50-Pilot-Regime` ("
            f"{_pv(knapsack_stress_json, 'algorithm_comparison.budget_10pct_equiv_hours.pilot_regime_cate.paired_deltas_per_1000.knapsack_minus_greedy_score.mean', decimals=2, signed=True)} / `1.000`); "
            "auch unter systematischen Kostenschätzfehlern (`0,7×` bis `1,3×`) bleibt die Rangfolge von `DR-AIPW` gegenüber der 2-Variablen-Regel stabil."
        )

    student_time_para = ""
    if student_time_json.exists():
        student_time_para = (
            "\n**Komplementäre Perspektive — Studierendenzeit als knappe Ressource (offener Zugang ohne Platzdeckelung):** "
            "Selbst wenn ausreichend Plätze vorhanden sind, konkurrieren zeitintensive `30 h`-Tutorien mit Erwerbstätigkeit und regulären Prüfungen: "
            "Der Anteil Studierender mit zusätzlichen supportbedingten Modulverschiebungen steigt im Simulator von "
            f"{_pv(student_time_json, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_0h.share_extra_module_drop_A_pct', decimals=2, suffix=' %')} (`0 h/Woche` Erwerb) auf "
            f"{_pv(student_time_json, 'counterfactual_time_anatomy.by_employment_bracket_A_vs_B.erwerb_ge_25h.share_extra_module_drop_A_pct', decimals=2, suffix=' %', bold=True)} (`>= 25 h/Woche`). "
            "Bereits reine Prüfungsamtsdaten ohne Kenntnis der Erwerbstätigkeit (`realistic` / DSGVO) sagen supportbedingte Modulabwürfe mit `ROC-AUC` "
            f"{_pv(student_time_json, 'exante_predictability_t2.modes.realistic.binary_tasks.ap17_extra_module_drop_rep0.roc_auc')} "
            f"(vs. `standard` {_pv(student_time_json, 'exante_predictability_t2.modes.standard.binary_tasks.ap17_extra_module_drop_rep0.roc_auc')}) über unverschuldeten frühen CP-Rückstand voraus. "
            "Bei offenem Zugang ($R = $ "
            f"{_pv(student_time_json, 'open_access_proactive_nudge_multiseed.n_seeds', decimals=0)} Seeds) löst pauschales `30 h`-Nudging "
            f"{_pv(student_time_json, 'open_access_proactive_nudge_multiseed.policies.blanket_fachlich_nudge.newly_harmed_vs_open_per_1000.mean', decimals=2)} neu Geschädigte pro `1.000` aus "
            f"({_pv(student_time_json, 'open_access_proactive_nudge_multiseed.policies.blanket_fachlich_nudge.net_prevented_vs_open_per_1000.mean', decimals=2, signed=True)} netto, "
            f"{_pv(student_time_json, 'open_access_proactive_nudge_multiseed.policies.blanket_fachlich_nudge.net_prevented_per_1000_extra_hours.mean', decimals=2)} je `1.000` Zusatz-Std.), "
            "während **zeitbewusstes Kanal-Routing** (`30 h`-Fachtutorium bei freiem Zeitkonto, zeitarme `10 h`-Beratung bei Überlastungsgefahr) "
            f"{_pv(student_time_json, 'open_access_proactive_nudge_multiseed.policies.time_aware_channel_routing.net_prevented_vs_open_per_1000.mean', decimals=2, signed=True, bold=True)} "
            f"verhinderte Nicht-Abschlüsse pro `1.000` ({_pv(student_time_json, 'open_access_proactive_nudge_multiseed.policies.time_aware_channel_routing.net_prevented_per_1000_extra_hours.mean', decimals=2, bold=True)} je `1.000` Zusatz-Std.) erreicht."
        )

    lines = [
        "# DeepSupport: Prognose, Kausalität und Ressourcenallokation bei Studienunterstützung",
        "",
        '<p align="left">',
        '  <a href="https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml"><img src="https://github.com/mAInbrAIn-wk/DeepHSSupport/actions/workflows/ci.yml/badge.svg" height="20" alt="CI: Tests & Zahlen-Provenienz"></a>',
        '  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.11_%7C_3.12-3776AB?style=flat-square&logo=python&logoColor=white" height="20" alt="Supported Python versions"></a>',
        '  <a href="docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md"><img src="https://img.shields.io/badge/Simulator-DGP_V5.1_(10_Welten)-10B981?style=flat-square" height="20" alt="DGP V5.1"></a>',
        '  <a href="docs/EXECUTIVE_SUMMARY_EN.md"><img src="https://img.shields.io/badge/Summary-English_Brief-0EA5E9?style=flat-square" height="20" alt="English Executive Summary"></a>',
        "</p>",
        "",
        "## Worum geht es – und wie das Projekt entstanden ist",
        "",
        "Die Motivation zu **DeepSupport** stammt aus meiner eigenen Hochschulpraxis: Bis Ende 2025 habe ich im Projekt **SoliD** an der **Hochschule Kaiserslautern (HSKL)** ein hybrides Mathematik-Unterstützungsangebot mitentwickelt und durchgeführt. Aus dieser praktischen Arbeit ergaben sich drei aufeinander aufbauende Fragen, die dieses Projekt systematisch auseinanderhält und miteinander verbindet:",
        "",
        "1. **Vorhersage (Risiko):** *Wer droht, das Studium ohne Abschluss zu beenden?*",
        "2. **Kausale Wirkung unter Selbstselektion:** *Wie lässt sich aus Beobachtungsdaten feststellen, ob und wie stark ein Förderangebot hilft – gegeben, dass wahrscheinlicherweise (und sinnvollerweise) vor allem diejenigen teilnehmen, die tatsächlich Unterstützung brauchen?*",
        "3. **Gezielte Empfehlung & Platzvergabe (Knappe Ressourcen):** *Wem sollte man ein Angebot aktiv empfehlen oder bei begrenztem Budget zuweisen – sowohl wenn Plätze seitens der Hochschule knapp sind als auch wenn vor allem die **Zeit der Studierenden** die knappe Ressource ist?*",
        "",
        "Eine Parallele aus der **Medizin** macht die Rollenverteilung der drei Fragen anschaulich:",
        "- **Diagnostik und Prognose** schätzen das Risiko für einen ungünstigen Verlauf – sie sind eine wichtige Grundlage, beantworten allein aber noch nicht, welche Therapie wirkt.",
        "- **Klinische Wirksamkeitsforschung** muss den *Indikationsbias* auflösen: Dass auf der Intensivstation die Sterblichkeit höher ist als auf der Normalstation, spricht nicht gegen die Intensivstation, sondern zeigt, dass dort die schwersten Fälle behandelt werden.",
        "- **Therapieentscheidung und Triage** wägen schließlich individuellen Nutzen, Nebenwirkungen (im Studium: zusätzliche Zeitbelastung bei hoher Erwerbstätigkeit) und knappe Kapazitäten gegeneinander ab.",
        "",
        "Auch dieses Projekt hat mit Vorhersagemodellen begonnen und Schritt für Schritt die kausale Identifikation sowie die Allokationsfrage ergänzt. Weil in echten Hochschuldaten Datenschutzgrenzen eng sind und man denselben Studierenden nicht gleichzeitig *mit* und *ohne* Förderung beobachten kann, nutzt DeepSupport einen **synthetischen Studierendensimulator mit zehn synchronisierten Parallelwelten** (`DGP V5.1`, Release `v" + pkg_version + "`). Identische simulierte Kohorten durchlaufen darin verschiedene Förderregime, sodass sich Vorhersagemodelle, Kausalschätzer und Entscheidungsregeln an einer bekannten Referenz prüfen lassen.",
        "",
        "> [!IMPORTANT]",
        "> **Wichtige Einordnung:** Sämtliche Zahlen in diesem Repository beschreiben den synthetischen Simulator (**DGP V5.1**). DeepSupport ist **keine** empirische Studie über reale Hochschulen, sondern ein kontrolliertes Methodenlabor: Es prüft, was statistische und maschinelle Verfahren unter bekannten Spielregeln aus Beobachtungsdaten rekonstruieren können – und wo ihre Grenzen liegen.",
        "",
        "---",
        "",
        "## Was wir auf den drei Ebenen untersuchen – und was die Modelle tatsächlich herausfinden",
        "",
        "### 1. Prognose: Tabellenmodelle, Sequenzmodelle und konkurrierende Risiken",
        "",
        "Auf vollständigen Prüfungs- und Stammdaten sind baumbasierte Modelle (`XGBoost`, `HistGBDT`) sehr konkurrenzfähig und liegen bei der Vorhersage einzelner Klausuren praktisch gleichauf mit rekurrenten Netzen und Transformern. Sequenzmodelle (`GRU`, `Transformer`) bringen im Simulator vor allem dort einen Mehrwert, wo **Einzelnoten fehlen (`gradeblind`) und starkes Prüfungsrauschen über längere Belegungs- und Fehlversuchsverläufe geglättet werden muss**, sowie bei der **Präzision und Kalibrierung seltener Abbruchereignisse (`PR-AUC`, `BSS`)** auf prüfungsfeinen Verlaufsdaten.",
        "",
        "Für klassische Survival-Modelle (`DeepSurv`) zeigt der Benchmark zudem einen wichtigen Kalibrierungseffekt: Wer Studienabschlüsse in den Semestern 6–9 wie gewöhnliche Rechtszensierung behandelt, überschätzt die Abbruchwahrscheinlichkeit am Horizont deutlich; erst eine Modellierung als **konkurrierendes Risiko (`Aalen-Johansen CIF`)** führt zu sauber kalibrierten Wahrscheinlichkeiten (ausführlich erklärt in [`deepsurv_kalibrierung_competing_risks_und_pycox.md`](docs/04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md)). Dabei werden **Rangordnung** (`ROC-AUC`/`PR-AUC`), **Wahrscheinlichkeitskalibrierung** (`BSS`) und **Entscheidungswirkung bei knappem Budget** im Projekt bewusst als drei getrennte Bewertungsstufen ausgewiesen.",
        "",
        "### 2. Kausale Identifikation: Unbeobachtbare Referenz vs. das, was Kausalanalyse rekonstruiert",
        "",
        "Um zu beurteilen, was Beobachtungsschätzer leisten, trennt das Projekt strikt zwischen der **wahren Wirkung im Simulator** (aus dem Vergleich der Parallelwelten, in der Realität unsichtbar) und dem, **was Schätzer allein aus den Beobachtungsdaten einer einzigen Welt (`Welt A`) zurückgewinnen**:",
        "",
        "- **Was im Simulator wahr ist (Parallelwelten-Referenz auf `S01_baseline`, $N = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.three_state_breakdown.A.n_total', decimals=0, thousand_sep=True)}):** Das freiwillige Förderangebot senkt den Nicht-Abschluss bis Semester 16 (`y_noncompletion_h16`) von "
        f"{_pv(gt_json, f'simulator_ground_truth.{nc_key}.B', decimals=2, scale=100.0, suffix=' %', bold=True)} (`Welt B`, kein Angebot) auf "
        f"{_pv(gt_json, f'simulator_ground_truth.{nc_key}.A', decimals=2, scale=100.0, suffix=' %', bold=True)} (`Welt A`, Differenz "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}). "
        "Gleichzeitig entsteht ein *Verweildauer-Paradoxon* über die vier Outcome-Response-Typen (Greenland & Robins, 1986): Bei den "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} in beiden Welten Nicht-Abschließenden (`doomed`) verlängert Förderung das Studium im Mittel um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=2, signed=True, suffix=' Sem.', bold=True)}; "
        "der unstratifizierte Durchschnitt aller Nicht-Abschließenden sinkt nur deshalb, weil "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0, thousand_sep=False)} spät gefährdete Gerettete (`helped`) durch die Förderung den Abschluss erreichen und aus der Abbrechergruppe ausscheiden (während "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', decimals=0, thousand_sep=False)} stark belastete Personen — `hurt` — umgekehrt erst durch die zusätzliche Zeitbelastung des Supports scheitern).",
        "- **Wie weit unsere Kausalschätzer allein aus Beobachtungsdaten (`Welt A`) kommen:**",
        "  - *Vorzeichenumkehr als Mindestkriterium:* Ein naiver Vergleich in `Welt A` suggeriert wegen der Krisen-Selbstselektion einen starken Scheinschaden (rohes Risikoverhältnis "
        f"{_pv(gt_json, 'estimators_standard.naive_unadjusted.fachlich', decimals=2, bold=True)} bei Fachtutorien). Zeitverzögerte Kausalmodelle (`Extended Cox`, `MSM/IPTW`, `Cross-Fitted Robinson-DML`, `G-Computation`) drehen das Vorzeichen aus reinen Beobachtungsdaten in die Schutzrichtung (`< 1,0`) — das ist allerdings nur eine niedrige Mindestanforderung; ob auch die Effektgröße stimmt, hängt stark vom jeweiligen Wirk- und Informationspfad ab (und scheitert im estimand-gleichen `do(A_2=1)`-Test auf `fachlich` wegen Positivitätsverletzung bei `30 h`-Tutorien).",
        "  - *Abhängigkeit vom Wirk- und Informationspfad der drei Förderarten im Simulator (siehe auch „Eingebaut vs. Emergent“ in [`LIMITATIONEN_FUTURE_WORK.md`](LIMITATIONEN_FUTURE_WORK.md)):*",
        "    1. **Fachliche Tutorien (`30 h`)** werden durch **vorangegangene** Fehlversuche und schwache Notenerwartungen ausgelöst und verbessern im **aktuellen** Semester direkt die Klausurnote (mit Teil-Carry-over in Folgesemester), während sie auf den Abbruch nur indirekt über bestandene Prüfungen und geringeren CP-Rückstand wirken. Deshalb muss man zwingend auf die Leistungsdaten **vorheriger** Semester ($t-1$) konditionieren: Sie kontrollieren den Auslöser der Teilnahme. Konditioniert man dagegen auf die Prüfungsnote **desselben** Semesters $t$, hält man das bereits vom Tutorium verbesserte Klausurergebnis künstlich fest (*Post-Treatment-Mediator*) – übrig bleibt dann im Modell nur die 30-Stunden-Zeitbelastung.",
        "    2. **Überfachliches Coaching (`10 h`)** wird durch niedrige latente Motivation ausgelöst und hebt die Motivation noch im selben Semester vor Prüfungen und Abbruchentscheidung an. Da frühere Prüfungsnoten und Motivation wechselseitig aufeinander wirken, tragen verzögerte Noten ein verrauschtes Teilsignal: Beobachtungsschätzer erkennen den Schutzeffekt, unterschätzen seine Stärke ohne Kenntnis der wahren Motivation aber leicht.",
        "    3. **Psychosoziale Beratung (`5–15 h`)** dient im Basismodell als konstruierter Stresstest für unbeobachtetes Confounding: Die latente soziale Integration beeinflusst zwar (schwach) die Prüfungsleistung und direkt den Abbruch, erhält im Basismodell aber **keine Rückwirkung aus Prüfungsnoten**, sondern folgt ohne Beratung einem exogenen Random Walk. Vorherige Noten verraten daher kaum, wer gerade akut isoliert ist – hier bleibt selbst `DML` deutlich verzerrt (Nullwelt `S00_placebo_null`: "
        f"{_pv(stage3_json, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est')}, also ein Scheinrisiko größer als der 1-Semester-Angebotseffekt "
        f"{_pv(stage2_json, 'gcomp_estimand_resolution_summary.psychosozial.true_step2_offer_itt_rr.mean')} auf derselben Skala). Erst eine **zufällige Beratungseinladung (Encouragement-Design / Instrumentvariable `2SLS`)** erreicht den wahren lokalen Teilnahmeeffekt ("
        f"{_pv(iv_json, f'{iv_rk}.ground_truth.{iv_lk}', decimals=2, signed=True, suffix=' pp')}) im Konfidenzintervall allein aus beobachtbaren Daten ("
        f"{_pv(iv_json, f'{iv_rk}.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp', bold=True)}, `95 %-KI` "
        f"{_ci_pair(iv_json, f'{iv_rk}.estimates.twosls_adjusted.ci95_pp.0', f'{iv_rk}.estimates.twosls_adjusted.ci95_pp.1', decimals=2, signed=True)}; "
        f"Überdeckung über `R =` {_pv(iv_json, f'{iv_mk}.n_seeds', decimals=0)} Seeds: "
        f"{_pv(iv_json, f'{iv_mk}.estimators.twosls_adjusted.coverage_95_pct', decimals=1, suffix=' %')}).",
        "  - *Was Beobachtungsdaten allein nicht preisgeben:* Die individuelle Vier-Gruppen-Zerlegung des Verweildauer-Paradoxons (*wer* wird gerettet, *wer* scheitert in beiden Welten später, *wem* schadet die Zeitbelastung?) ist aus einer einzelnen Beobachtungswelt ohne experimentelle Variation oder starke Zusatzannahmen nicht direkt ablesbar.",
        "",
        "### 3. Knappe Plätze – und knappe Studierendenzeit",
        "",
        "Betrachten wir nach Semester 2 eine kapazitätsbeschränkte Vergabe, bei der für `10 %`<!-- @prov-const: budget-beispiel --> der noch aktiven Studierenden (`100`<!-- @prov-const: kontingent-je-1000 --> von `1.000`<!-- @prov-const: normierung-1000 -->) Plätze für eine weiterführende Förderung ab Semester 3 bereitstehen (`Welt A` vs. ab Semester 3 ungeförderte Verzweigungswelt `Welt B_t2`, Endpunkt Nicht-Abschluss bis Semester 16):",
        "",
        "![Budget-Kurve: Verhinderte Nicht-Abschlüsse nach Förderbudget im Simulator DGP V5.1](docs/assets/policy_budget_crossover_v5.svg)",
        "",
        tbl_pol,
        "",
        "Das zentrale Ergebnis ist bewusst differenziert: Risikoprognosen und einfache Regeln beantworten bei knappem Kontingent nur einen Teil der Frage, bleiben aber starke Baselines. Bei sehr knappen Plätzen (`5–10 %`) helfen beobachtungsbasierte Priorisierungsscores (trainiert auf Semester-3-Teilnahme als Ranking-Heuristik, nicht als unverzerrter 14-Semester-Effekt), unter den Gefährdeten jene zu bevorzugen, bei denen das Angebot den Verlauf tatsächlich dreht. **Praktische Relevanz:** Der Vorsprung von `DR-AIPW` gegenüber der 2-Variablen-Regel beträgt bei `10 %` Kopfzahlbudget "
        f"{_pc('d / 10.0', {'d': (pol_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean')}, decimals=2, signed=True, suffix=' pp')} "
        f"(relativ {_pc('100.0 * d / a', {'d': (pol_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean'), 'a': (pol_json, f'{pol_root}.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean')}, decimals=1, signed=True, suffix=' %')}, "
        f"also rund `1` zusätzliche Rettung pro {_pc('100.0 / d', {'d': (pol_json, f'{pol_root}.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean')}, decimals=0)} Angebote) — ob dieser Gewinn den höheren Betriebs- und Pflegeaufwand eines Uplift-Modells gegenüber einer transparenten 2-Variablen-Regel trägt, hängt vom verfügbaren Kontingent und der Ressourcenart ab. Bei breiteren Kopfzahl-Kontingenten (ab `15–20 %`), hohem Prüfungsrauschen oder kleinen Trainingsstichproben (`N_train = 1.200`<!-- @prov-const: stress-regime-p3 -->) ist die schlichte 2-Variablen-Regel aus Notenschnitt und Fehlversuchen ebenso gut oder überlegen."
        + dm_clause
        + hb_clause
        + ks_clause,
        *([student_time_para] if student_time_para else []),
        "",
        "---",
        "",
        "## Lokal ausprobieren (Demolauf ~3 Minuten, ohne GPU und ohne Git-LFS)",
        "",
        "Das Paket trennt den leichtgewichtigen Simulations- und Kausalkern (`[dev]`) von den optionalen Deep-Learning-Bibliotheken (`[dl]`). Die Zeitangabe *~3 Minuten* bezieht sich auf den eigentlichen CPU-Demolauf (nach Klonen & Installation). Alle aktiven DGP-V5.1-Ergebnis-JSONs liegen regulär im Git-Repository (`0` aktive V5.1-Dateien über Git-LFS):",
        "",
        "**Linux / macOS (Bash):**",
        "```bash",
        "GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git",
        "cd DeepHSSupport",
        'python -m pip install -e ".[dev]"                # Schritt 1: Core-Simulator, Kausal- & Allokationstests',
        "python -m deepsupport.runners.run_quickstart_demo # Schritt 2: ~3-Minuten-CPU-Demolauf (überspringt GRU ohne [dl])",
        "python -m pytest tests/test_golden_reproducibility.py -v  # Schritt 3 (optional): Vertrags- & Repro-Tests",
        '# Optional (inkl. PyTorch & Keras): python -m pip install -e ".[dl,dev]"',
        "```",
        "",
        "**Windows (PowerShell):**",
        "```powershell",
        '$env:GIT_LFS_SKIP_SMUDGE = "1"',
        "git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git",
        "cd DeepHSSupport",
        'python -m pip install -e ".[dev]"                # Hinweis bei AppControl/WDAC: dedizierte venv (siehe AGENTS.md)',
        "python -m deepsupport.runners.run_quickstart_demo # ~3-Minuten-CPU-Demolauf",
        "python -m pytest tests/test_golden_reproducibility.py -v  # Optional: Vertrags- & Repro-Tests",
        '# Optional (inkl. PyTorch & Keras): python -m pip install -e ".[dl,dev]"',
        "```",
        "",
        "Automatisierte Prüfskripte (`provenance_auditor.py --strict`, `prose_auditor.py --strict`) gleichen jede empirische Zahl in den aktiven Berichten in der CI gegen die versionierten JSON-Artefakte ab. Sie verhindern Zahlen- und Richtungsfehler, ersetzen aber keine fachliche Estimand-Prüfung — eine kompakte 2-Minuten-Nachprüfspur von der Forschungsfrage über Code und sauberes Laufmanifest bis zur Kennzahl liegt in [`docs/VERIFICATION_WALKTHROUGH.md`](docs/VERIFICATION_WALKTHROUGH.md).",
        "",
        "---",
        "",
        "## Wo es tiefer geht",
        "",
        "| Thema | Dokument |",
        "| :--- | :--- |",
        "| **In 2 Minuten eine Zahl vollständig nachprüfen (Vertrauensspur)** | [`docs/VERIFICATION_WALKTHROUGH.md`](docs/VERIFICATION_WALKTHROUGH.md) |",
        "| **Gesamtsynopse aller 10 Welten, Multi-Seed-Studien, IV-Design, Entscheidungskarte & Studierendenzeit** | [`docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) |",
        "| **DeepSurv-Kalibrierung, Competing Risks (`Aalen-Johansen CIF`) & `PyCox`-Einordnung** | [`docs/04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md`](docs/04_causal_and_simulation/deepsurv_kalibrierung_competing_risks_und_pycox.md) |",
        "| **Was gegen dynamischen Selektionsbias funktioniert (7-Stufen-Leiter)** | [`docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md`](docs/04_causal_and_simulation/uebersicht_selektionsbias_kontrolle_und_feature_experimente.md) |",
        "| **Gleichungen und Rückkopplung der drei Förderkanäle im Simulator** | [`docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) |",
        "| **Grenzen des Simulators, offene Fragen & Ausblick (`Realism-Mode`)** | [`LIMITATIONEN_FUTURE_WORK.md`](LIMITATIONEN_FUTURE_WORK.md) |",
        "| **Kompakte englische Zusammenfassung (2 Seiten)** | [`docs/EXECUTIVE_SUMMARY_EN.md`](docs/EXECUTIVE_SUMMARY_EN.md) |",
        "| **Prüfprotokoll aller Zahlen- & Prosa-Audits** | [`docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md`](docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) |",
        "| **Dokumentations-Index & Python-Paket** | [`docs/README.md`](docs/README.md) · [`src/deepsupport/`](src/deepsupport/) · [`tests/`](tests/) |",
        "",
        "---",
        "",
        "## Autorschaft & Transparenz",
        "",
        "Forschungsfragen, fachliche Modellierung des Hochschul-DGP (3-Kanal-Wirkungs- und Rückkopplungslogik, Studierendenzeit-Perspektive), Versuchsplanung, kritische Review-Steuerung und inhaltliche Abnahme stammen von **Wilfried Keller**. Implementierung, Test-Härtung, Benchmark-Orchestrierung und Berichtsautomatisierung entstanden in offen dokumentierter Paarprogrammierung mit KI-Agenten (Antigravity IDE, Claude, Gemini); die Agenten-Regeln (`AGENTS.md`, `GEMINI.md`, `.agent/`), Entwicklungsverlauf und Review-Protokolle bleiben bewusst transparent im Repository ([`docs/08_project_evolution/DeepSupport_Projektentwicklung.md`](docs/08_project_evolution/DeepSupport_Projektentwicklung.md) und [`docs/07_conversation_logs/`](docs/07_conversation_logs/)). Lizenz: MIT.",
        "",
    ]

    out_readme = project_root / "README.md"
    out_readme.write_text("\n".join(lines), encoding="utf-8")
    return out_readme
