"""
AP 21.4 — Zentrales, geprüftes Ergebnisregister (`docs/site/results_registry.json`)
===================================================================================
Einzige kanonische Datenquelle für die neuen README-Grafiken (`AP 21.5`), den
geführten Ergebnisexplorer (`AP 21.7`) und maschinelle Integritätsprüfungen.

Grundprinzipien (Review #13):
  1. Keine zweite, von Hand gepflegte Ergebniswahrheit: Jede Zeile im Register
     verweist über `(artifact_path, json_keypath)` exakt auf ihre JSON-Quelle und
     wird beim Erzeugen direkt über `resolve_json_keypath` aufgelöst.
  2. Vollständige Metadaten je Kennzahl: `question`, `population`, `decision_time`,
     `intervention`, `comparison`, `endpoint`, `unit`, `uncertainty_type`, `n_seeds`,
     `artifact_path`, `json_keypath`, `value`, `ci_low`, `ci_high`, `q025`, `q975`,
     `what_not_to_conclude`.
  3. Explizite, dokumentierte Übersetzungstabelle für die eingefrorenen Alt-Strata-
     Schlüssel im sauberen `S01_baseline_v51`-Referenzlauf (`git_dirty: false`) —
     keine automatische oder heuristische Suche nach ähnlich benannten Feldern.

Ausgabe:
  - docs/site/results_registry.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from deepsupport.evaluation.table_renderer import (
    read_package_version,
    resolve_json_keypath,
)


REGISTRY_PATH = REPO_ROOT / "docs" / "site" / "results_registry.json"

# Explizite, dokumentierte Schlüsselübersetzung für den eingefrorenen Clean-Commit-Lauf
# `S01_baseline_v51` (Commit 6ee46a4, git_dirty=false), der vor AP 20.4 erzeugt wurde.
# Alle neuen Grafiken und der Ergebnisexplorer greifen ausschließlich über die kanonischen
# Register-IDs (`sim_ort_*`) auf diese Werte zu.
EXPLICIT_FROZEN_S01_STRATA_MAP: Dict[str, Tuple[str, str]] = {
    "immune": (
        "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_graduates",
        "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_graduates -> kanonisch outcome_response_types.immune",
    ),
    "helped": (
        "simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers",
        "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.rescued_compliers -> kanonisch outcome_response_types.helped",
    ),
    "doomed": (
        "simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts",
        "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.always_dropouts -> kanonisch outcome_response_types.doomed",
    ),
    "hurt": (
        "simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers",
        "Frozen Clean-Commit S01_baseline_v51 (6ee46a4): strata.harmed_defiers -> kanonisch outcome_response_types.hurt",
    ),
}

_JSON_CACHE: Dict[str, Any] = {}


def _load_json(rel_path: str) -> Any:
    if rel_path not in _JSON_CACHE:
        p = REPO_ROOT / rel_path
        if not p.exists():
            raise FileNotFoundError(f"Register-Quelle fehlt: {p}")
        _JSON_CACHE[rel_path] = json.loads(p.read_text(encoding="utf-8"))
    return _JSON_CACHE[rel_path]


def _resolve_scalar(rel_path: str, keypath: str, scale: float = 1.0) -> float:
    data = _load_json(rel_path)
    raw = resolve_json_keypath(data, keypath)
    return float(raw) * float(scale)


def _entry(
    *,
    entry_id: str,
    question: str,
    label: str,
    population: str,
    decision_time: str,
    intervention: str,
    comparison: str,
    endpoint: str,
    unit: str,
    uncertainty_type: str,
    n_seeds: int,
    artifact_path: str,
    json_keypath: str,
    what_not_to_conclude: str,
    scale: float = 1.0,
    decimals: int = 4,
    ci_low_keypath: Optional[str] = None,
    ci_high_keypath: Optional[str] = None,
    q025_keypath: Optional[str] = None,
    q975_keypath: Optional[str] = None,
    legacy_alias_translation: Optional[str] = None,
) -> Dict[str, Any]:
    val = _resolve_scalar(artifact_path, json_keypath, scale=scale)
    ci_lo = round(_resolve_scalar(artifact_path, ci_low_keypath, scale=scale), decimals) if ci_low_keypath else None
    ci_hi = round(_resolve_scalar(artifact_path, ci_high_keypath, scale=scale), decimals) if ci_high_keypath else None
    q025 = round(_resolve_scalar(artifact_path, q025_keypath, scale=scale), decimals) if q025_keypath else None
    q975 = round(_resolve_scalar(artifact_path, q975_keypath, scale=scale), decimals) if q975_keypath else None
    return {
        "id": entry_id,
        "question": question,
        "label": label,
        "population": population,
        "decision_time": decision_time,
        "intervention": intervention,
        "comparison": comparison,
        "endpoint": endpoint,
        "unit": unit,
        "uncertainty_type": uncertainty_type,
        "n_seeds": int(n_seeds),
        "artifact_path": artifact_path,
        "json_keypath": json_keypath,
        "scale": float(scale),
        "value": round(val, decimals) if decimals > 0 else int(round(val)),
        "ci_low": ci_lo,
        "ci_high": ci_hi,
        "q025": q025,
        "q975": q975,
        "what_not_to_conclude": what_not_to_conclude,
        "legacy_alias_translation": legacy_alias_translation,
    }


def build_registry() -> Dict[str, Any]:
    gt_p = "outputs/S01_baseline_v51/metrics/causal_ground_truth_benchmark.json"
    cif_p = "outputs/S01_baseline_v51/metrics/deepsurv_competing_risk_cif_calibration.json"
    xgb_std_p = "outputs/S01_baseline_v51/metrics/landmark_xgboost_standard_flat_metrics.json"
    xgb_gb_p = "outputs/S01_baseline_v51/metrics/landmark_xgboost_gradeblind_flat_metrics.json"
    uci_p = "outputs/uci_real_data_anchor/metrics/uci_real_data_anchor_summary.json"
    sel_p = "outputs/S01_baseline_v51/metrics/selection_bias_control_overview.json"
    pol50_p = "outputs/overnight_v57_local/policy_multiseed_R50_v51/policy_R50_summary.json"
    hb20_p = "outputs/hour_budget_multiseed_v51/metrics/hour_budget_multiseed_summary.json"
    knap_p = "outputs/knapsack_and_cost_stress_v51/metrics/knapsack_cost_stress_summary.json"
    iv_p = "outputs/iv_encouragement_v51/metrics/iv_encouragement_summary.json"
    ev_p = "outputs/evalues_psychosozial_v51/metrics/evalues_psychosozial_summary.json"
    fair_p = "outputs/fairness_allocation_v51/metrics/fairness_allocation_summary.json"
    gfor_p = "outputs/parametric_gformula_v51/metrics/parametric_gformula_summary.json"
    s2_p = "outputs/overnight_v51_extensions/stage2_multiseed_dl_and_policy/stage2_multiseed_summary.json"
    cases_p = "outputs/S01_baseline_v51/metrics/exante_vs_expost_case_example.json"
    crowding_p = "outputs/capacity_crowding_v51/metrics/capacity_crowding_summary.json"
    surv_grp_p = "outputs/S01_baseline_v51/metrics/survival_risk_group_curves.json"
    traj_p = "outputs/S01_baseline_v51/metrics/parallel_world_case_trajectories.json"
    ope_p = "outputs/off_policy_evaluation_v51/metrics/ope_benchmark_summary.json"
    oulad_p = "outputs/oulad_real_sequence_anchor/metrics/oulad_real_sequence_summary.json"

    entries: List[Dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Q0 / Q2: Parallelwelten A, B, B_t2, I & 2x2 Outcome-Response-Matrix
    # ------------------------------------------------------------------
    pop_full = "Simulierte Vollkohorte ab Studienbeginn (N = 50.000, Seed 99999)"
    for w_code, w_lbl in (
        ("A", "Welt A (freiwilliges Angebot ab Sem. 1)"),
        ("B", "Welt B (kein Angebot ab Sem. 1)"),
        ("B_t2", "Welt B_t2 (ab Sem. 3 ausgeschaltet)"),
        ("I", "Welt I (Zufallsvergabe gleicher Angebotsraten)"),
    ):
        entries.append(_entry(
            entry_id=f"sim_world_{w_code}_noncomp_pct",
            question="Q0_simulator_design",
            label=f"{w_lbl}: Nicht-Abschluss bis Sem. 16",
            population=pop_full,
            decision_time="t0 = 0 (Studienbeginn)" if w_code != "B_t2" else "t0 = 2 (Verzweigung Ende Sem. 2)",
            intervention=w_lbl,
            comparison="Parallelwelt auf identischen Studierenden",
            endpoint="y_noncompletion_h16",
            unit="%",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath=f"simulator_ground_truth.noncompletion_rates_h16.{w_code}",
            scale=100.0,
            decimals=2,
            what_not_to_conclude="Kein empirischer Hochschulwert, sondern eine Quote der simulierten DGP-V5.1-Welt; schließt am Horizont noch Aktive ein.",
        ))

    for w_code in ("A", "B", "B_t2"):
        entries.append(_entry(
            entry_id=f"sim_world_{w_code}_grad_n",
            question="Q0_simulator_design",
            label=f"Welt {w_code}: Abschlüsse bis Sem. 16 (n)",
            population=pop_full,
            decision_time="t0 = 0 (Studienbeginn)",
            intervention=f"Welt {w_code}",
            comparison="3-Zustands-Endpunktzählung",
            endpoint="y_noncompletion_h16",
            unit="Personen",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath=f"simulator_ground_truth.three_state_breakdown.{w_code}.abschluss.n",
            decimals=0,
            what_not_to_conclude="Zählung gilt für den synthetischen Horizont von 16 Semestern.",
        ))

    entries.extend([
        _entry(
            entry_id="sim_total_arr_noncomp_pp",
            question="Q2_causal_effect",
            label="Gesamt-Nettoeffekt Welt A vs. Welt B (Nicht-Abschluss H16)",
            population=pop_full,
            decision_time="t0 = 0 (Studienbeginn)",
            intervention="Freiwilliger Angebotszugang ab Sem. 1 (Welt A)",
            comparison="Kein Angebot ab Sem. 1 (Welt B)",
            endpoint="y_noncompletion_h16",
            unit="pp",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath="simulator_ground_truth.knockout_arr_pp.total_A_vs_B",
            decimals=3,
            what_not_to_conclude="Beschreibt das freiwillige 16-Semester-Angebotsregime im Simulator — kein realer Programmnachweis und nicht gleich dem Effekt einer einzelnen Teilnahme.",
        ),
        _entry(
            entry_id="sim_total_arr_obs_dropout_pp",
            question="Q2_causal_effect",
            label="Sensitivität: Effekt Welt A vs. Welt B auf beobachteten Abbruch",
            population=pop_full,
            decision_time="t0 = 0 (Studienbeginn)",
            intervention="Freiwilliger Angebotszugang ab Sem. 1 (Welt A)",
            comparison="Kein Angebot ab Sem. 1 (Welt B)",
            endpoint="y_observed_dropout",
            unit="pp",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath="simulator_ground_truth.observed_dropout_sensitivity.knockout_arr_pp.total_A_vs_B",
            decimals=3,
            what_not_to_conclude="Zählt am Horizont Semester 16 noch eingeschriebene Studierende nicht als Abbruch; daher leicht kleiner als Nicht-Abschluss H16.",
        ),
        _entry(
            entry_id="sim_total_rr_A_vs_B",
            question="Q2_causal_effect",
            label="Gesamt-Risikoverhältnis Welt A / Welt B (16 Sem.)",
            population=pop_full,
            decision_time="t0 = 0 (Studienbeginn)",
            intervention="Freiwilliger Angebotszugang (Welt A)",
            comparison="Kein Angebot (Welt B)",
            endpoint="y_noncompletion_h16",
            unit="RR",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath="simulator_ground_truth.knockout_rr.total_A_vs_B",
            decimals=4,
            what_not_to_conclude="16-Semester-Regime-RR; darf nicht direkt auf derselben Skala mit 1-Semester-DML- oder Cox-Schätzern verglichen werden.",
        ),
        _entry(
            entry_id="sim_t2_eligible_n",
            question="Q3_allocation",
            label="Nach Semester 2 aktive Testkohorte (t0 = 2)",
            population="Nach Semester 2 aktiv eingeschriebene Studierende (Test-Split)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Fortführung ab Sem. 3 (Welt A)",
            comparison="Abschalten ab Sem. 3 (Welt B_t2)",
            endpoint="y_noncompletion_h16",
            unit="Personen",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath="policy_targeting_showcase.t2_branched_landmark.n_test_students",
            decimals=0,
            what_not_to_conclude="Frühabbrecher der Semester 1–2 sind für eine Entscheidung nach Semester 2 nicht mehr erreichbar.",
        ),
        _entry(
            entry_id="sim_t2_full_access_arr_pp",
            question="Q3_allocation",
            label="Nettoeffekt Fortführung ab Sem. 3 (100 %-Zugang Welt A vs. B_t2)",
            population="Nach Semester 2 aktive Testkohorte (T_i > 2, N_test = 6.929)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Fortführung freiwilligen Zugangs ab Sem. 3 (Welt A)",
            comparison="Abschalten ab Sem. 3 bei identischer Vorgeschichte (Welt B_t2)",
            endpoint="y_noncompletion_h16",
            unit="pp",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath="policy_targeting_showcase.t2_branched_landmark.full_access_vs_no_access_arr_pp",
            decimals=2,
            what_not_to_conclude="Kleiner als der Effekt ab Studienbeginn (+7,78 pp), weil Semester 1–2 in beiden Welten identisch waren.",
        ),
    ])

    # Explizite kanonische 2x2 Outcome-Response-Typen (Greenland & Robins, 1986)
    for canon_k, lbl in (
        ("immune", "Immer Abschluss (Immune: B=0, A=0)"),
        ("helped", "Durch Angebot gerettet (Helped: B=1, A=0)"),
        ("doomed", "In beiden Welten kein Abschluss (Doomed: B=1, A=1)"),
        ("hurt", "Durch Zeitbelastung geschädigt (Hurt: B=0, A=1)"),
    ):
        src_base, note = EXPLICIT_FROZEN_S01_STRATA_MAP[canon_k]
        entries.append(_entry(
            entry_id=f"sim_ort_{canon_k}_n",
            question="Q2_causal_effect",
            label=lbl,
            population=pop_full,
            decision_time="t0 = 0 (Studienbeginn)",
            intervention="Freiwilliger Angebotszugang (Welt A)",
            comparison="Kein Angebot (Welt B)",
            endpoint="y_noncompletion_h16",
            unit="Personen",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath=f"{src_base}.n",
            decimals=0,
            what_not_to_conclude="Die vier Innenzellen sind nur dank synchronisierter Parallelwelten sichtbar — aus realen Randquoten lassen sie sich nicht eindeutig rekonstruieren.",
            legacy_alias_translation=note,
        ))

    doomed_base, doomed_note = EXPLICIT_FROZEN_S01_STRATA_MAP["doomed"]
    entries.extend([
        _entry(
            entry_id="sim_paradox_unstrat_diff_sem",
            question="Q2_causal_effect",
            label="Unstratifizierte Verweildauer-Differenz aller Nicht-Abschließenden (A − B)",
            population="Alle Nicht-Abschließenden in Welt A vs. Welt B (unterschiedliche Personen!)",
            decision_time="t0 = 0 (Studienbeginn)",
            intervention="Welt A",
            comparison="Welt B",
            endpoint="y_noncompletion_h16",
            unit="Semester",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath="simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B",
            decimals=2,
            what_not_to_conclude="Bedeutet NICHT, dass Förderung Abbrüche verkürzt: Der Nenner ändert sich, weil 3.940 spät gefährdete Personen in den Abschluss wechseln.",
        ),
        _entry(
            entry_id="sim_paradox_doomed_delta_sem",
            question="Q2_causal_effect",
            label="Individuelle Verweildauer-Differenz bei identischen Doomed-Personen (A − B)",
            population="Identische 13.869 Personen ohne Abschluss in beiden Welten (Doomed)",
            decision_time="t0 = 0 (Studienbeginn)",
            intervention="Welt A",
            comparison="Welt B",
            endpoint="y_noncompletion_h16",
            unit="Semester",
            uncertainty_type="mean_ci95",
            n_seeds=1,
            artifact_path=gt_p,
            json_keypath=f"{doomed_base}.mean_delta_A_minus_B",
            ci_low_keypath=f"{doomed_base}.ci95_delta_low",
            ci_high_keypath=f"{doomed_base}.ci95_delta_high",
            decimals=3,
            what_not_to_conclude="Für nicht gerettete Personen verlängert Förderung im Simulator die Verweildauer — das Gegenteil der unstratifizierten Durchschnitts-Differenz.",
            legacy_alias_translation=doomed_note,
        ),
    ])

    # ------------------------------------------------------------------
    # Q1: Prognose & Kalibrierung (UCI Realdaten + Simulator CIF + Gradeblind)
    # ------------------------------------------------------------------
    entries.extend([
        _entry(
            entry_id="uci_nc_2var_roc_auc",
            question="Q1_risk",
            label="UCI Realdaten: 2-Variablen-Regel (ROC-AUC, Nicht-Abschluss)",
            population="UCI-Hochschulstudierende (Realinho et al., 2022, N = 4.424)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention (reine Beobachtungsprognose)",
            comparison="5-Fold Stratified CV am Semester-2-Landmark",
            endpoint="uci_y_noncompletion",
            unit="ROC-AUC",
            uncertainty_type="cv_5fold_sd",
            n_seeds=5,
            artifact_path=uci_p,
            json_keypath="binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.roc_auc",
            decimals=4,
            what_not_to_conclude="Hohe Diskrimination sagt weder Kalibrierung noch Fördernutzen voraus; der UCI-Datensatz enthält keine Fördermaßnahmen.",
        ),
        _entry(
            entry_id="uci_nc_2var_bss",
            question="Q1_risk",
            label="UCI Realdaten: 2-Variablen-Regel (BSS, Nicht-Abschluss)",
            population="UCI-Hochschulstudierende (N = 4.424)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention",
            comparison="Gegen Basisrate π₀ = 50,1 %",
            endpoint="uci_y_noncompletion",
            unit="BSS",
            uncertainty_type="cv_5fold_sd",
            n_seeds=5,
            artifact_path=uci_p,
            json_keypath="binary_endpoints.y_noncompletion.full_tabular_s12.admin_rule_2var_academic.brier_skill_score",
            decimals=4,
            what_not_to_conclude="Gute Sortiergüte einer Regel bedeutet noch nicht bestmögliche Wahrscheinlichkeitskalibrierung.",
        ),
        _entry(
            entry_id="uci_nc_xgb_roc_auc",
            question="Q1_risk",
            label="UCI Realdaten: XGBoost voll (ROC-AUC, Nicht-Abschluss)",
            population="UCI-Hochschulstudierende (N = 4.424)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention",
            comparison="5-Fold Stratified CV (36 Merkmale)",
            endpoint="uci_y_noncompletion",
            unit="ROC-AUC",
            uncertainty_type="cv_5fold_sd",
            n_seeds=5,
            artifact_path=uci_p,
            json_keypath="binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.roc_auc",
            decimals=4,
            what_not_to_conclude="Validiert die Prognose- und Kalibrierungsstufe auf Realdaten, nicht die kausalen oder Allokationsbefunde des Simulators.",
        ),
        _entry(
            entry_id="uci_nc_xgb_bss",
            question="Q1_risk",
            label="UCI Realdaten: XGBoost voll (BSS, Nicht-Abschluss)",
            population="UCI-Hochschulstudierende (N = 4.424)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention",
            comparison="5-Fold Stratified CV gegen Basisrate π₀ = 50,1 %",
            endpoint="uci_y_noncompletion",
            unit="BSS",
            uncertainty_type="cv_5fold_sd",
            n_seeds=5,
            artifact_path=uci_p,
            json_keypath="binary_endpoints.y_noncompletion.full_tabular_s12.xgboost.brier_skill_score",
            decimals=4,
            what_not_to_conclude="Gute Kalibrierung des Risikos beantwortet noch nicht, wem ein Förderangebot am meisten hilft.",
        ),
        _entry(
            entry_id="sim_cif_obs_pi0_pct",
            question="Q1_risk",
            label="Simulator t0=2: Beobachtete Abbruch-Basisrate (τ = 16)",
            population="Nach Sem. 2 aktive Testkohorte in Welt A (N_test = 6.929)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Beobachtungswelt A",
            comparison="Horizont τ = 16 Semester",
            endpoint="y_noncompletion_h16",
            unit="%",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=cif_p,
            json_keypath="dropout_prevalence_pi0",
            scale=100.0,
            decimals=2,
            what_not_to_conclude="Gilt nur für Personen, die nach Semester 2 noch eingeschrieben sind.",
        ),
        _entry(
            entry_id="sim_cif_naive_mean_pred_pct",
            question="Q1_risk",
            label="DeepSurv naiv (Abschluss zensiert): Ø vorhergesagtes Risiko",
            population="Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention",
            comparison="Gegen beobachtete Basisrate 21,88 %",
            endpoint="y_noncompletion_h16",
            unit="%",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=cif_p,
            json_keypath="naive_net_risk_calibration.mean_predicted_risk",
            scale=100.0,
            decimals=2,
            what_not_to_conclude="Überschätzt das Risiko um +7,14 pp trotz fast unveränderter ROC-AUC (0,875), weil Absolventen als zensiert behandelt werden.",
        ),
        _entry(
            entry_id="sim_cif_corrected_mean_pred_pct",
            question="Q1_risk",
            label="DeepSurv Competing-Risk (Aalen-Johansen CIF): Ø vorhergesagtes Risiko",
            population="Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention",
            comparison="Gegen beobachtete Basisrate 21,88 %",
            endpoint="y_noncompletion_h16",
            unit="%",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=cif_p,
            json_keypath="cif_calibration.mean_predicted_risk",
            scale=100.0,
            decimals=2,
            what_not_to_conclude="Korrigiert die Kalibrierung (BSS 0,357 -> 0,404), macht aus einem Risikomodell aber kein Uplift-Modell.",
        ),
        _entry(
            entry_id="sim_xgb_std_roc_auc",
            question="Q1_risk",
            label="Simulator Landmark XGBoost (mit Einzelnoten, ROC-AUC)",
            population="Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention",
            comparison="standard vs. gradeblind",
            endpoint="y_noncompletion_h16",
            unit="ROC-AUC",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=xgb_std_p,
            json_keypath="roc_auc",
            decimals=4,
            what_not_to_conclude="Hohe Risiko-AUC verhindert bei engem Platzbudget nicht die Lost-Causes-Falle.",
        ),
        _entry(
            entry_id="sim_xgb_gradeblind_roc_auc",
            question="Q1_risk",
            label="Simulator Landmark XGBoost (ohne Einzelnoten, ROC-AUC)",
            population="Nach Sem. 2 aktive Testkohorte (N_test = 6.929)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention",
            comparison="gradeblind vs. standard",
            endpoint="y_noncompletion_h16",
            unit="ROC-AUC",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=xgb_gb_p,
            json_keypath="roc_auc",
            decimals=4,
            what_not_to_conclude="Bei der binären Abbruchprognose bleibt CP-/Fehlversuchssignal stark; bei der Noten-Regression (R²) gewinnen Sequenzmodelle ohne Noten deutlicher.",
        ),
        _entry(
            entry_id="sim_gradeblind_gpa_xgb_r2",
            question="Q1_risk",
            label="Ohne Einzelnoten (gradeblind): Abschlussnoten-R² XGBoost (R = 20)",
            population="R = 20 unabhängige DGP-V5.1-Kohorten (N = 20.000)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention",
            comparison="XGBoost vs. PyTorch Exam Transformer",
            endpoint="final_gpa_r2",
            unit="R²",
            uncertainty_type="mean_ci95",
            n_seeds=20,
            artifact_path=s2_p,
            json_keypath="predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.xgboost_r2.mean",
            decimals=4,
            what_not_to_conclude="Gilt speziell für fehlende Einzelnoten (gradeblind); mit Noten liegen Bäume und Sequenzmodelle nah beieinander.",
        ),
        _entry(
            entry_id="sim_gradeblind_gpa_transformer_r2",
            question="Q1_risk",
            label="Ohne Einzelnoten (gradeblind): Abschlussnoten-R² Exam Transformer (R = 20)",
            population="R = 20 unabhängige DGP-V5.1-Kohorten (N = 20.000)",
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="Keine Intervention",
            comparison="PyTorch Exam Transformer vs. XGBoost",
            endpoint="final_gpa_r2",
            unit="R²",
            uncertainty_type="mean_ci95",
            n_seeds=20,
            artifact_path=s2_p,
            json_keypath="predictive_gbdt_vs_dl_summary.landmark_gradeblind_gpa.exam_transformer_r2.mean",
            decimals=4,
            what_not_to_conclude="Sequenzvorteil zeigt sich beim Herausrechnen verrauschter Versuchsmuster ohne Einzelnoten, nicht als generelle DL-Überlegenheit.",
        ),
    ])

    # ------------------------------------------------------------------
    # Q2: Beobachter-Sicht (IV 2SLS, E-Values, 16-Sem.-g-Formula)
    # ------------------------------------------------------------------
    entries.extend([
        _entry(
            entry_id="iv_2sls_effect_pp",
            question="Q2_causal_effect",
            label="Encouragement-IV (2SLS auf SUP10, N = 50.000)",
            population="Einladungs-Compliers (24,4 % der Kohorte)",
            decision_time="t0 = 0 (Zufallseinladung Sem. 1)",
            intervention="Zufällige Beratungseinladung Z -> Nutzung A (SUP10)",
            comparison="Ohne Einladung (Z = 0) gegen wahren Complier-LATE (-14,20 pp)",
            endpoint="y_noncompletion_h16",
            unit="pp",
            uncertainty_type="mean_ci95",
            n_seeds=1,
            artifact_path=iv_p,
            json_keypath="reference_run.estimates.twosls_adjusted.effect_pp",
            ci_low_keypath="reference_run.estimates.twosls_adjusted.ci95_pp.0",
            ci_high_keypath="reference_run.estimates.twosls_adjusted.ci95_pp.1",
            decimals=2,
            what_not_to_conclude="Identifiziert nur den lokalen Effekt auf Compliers und erfordert, dass die Einladung selbst keinen direkten Effekt auf Abbruch hat.",
        ),
        _entry(
            entry_id="iv_true_late_pp",
            question="Q2_causal_effect",
            label="Wahrer lokaler Teilnahmeeffekt (Complier-LATE, SUP10)",
            population="Einladungs-Compliers (N = 50.000)",
            decision_time="t0 = 0",
            intervention="Teilnahme an psychosozialer Beratung SUP10",
            comparison="Kontrafaktisch ohne Teilnahme bei identischer Einladung",
            endpoint="y_noncompletion_h16",
            unit="pp",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=iv_p,
            json_keypath="reference_run.ground_truth.true_treatment_late_pp",
            decimals=2,
            what_not_to_conclude="Gilt für Compliers im Simulator, nicht für Never-Takers oder andere Förderkanäle.",
        ),
        _entry(
            entry_id="iv_2sls_coverage_r100_pct",
            question="Q2_causal_effect",
            label="95 %-KI-Überdeckung 2SLS über R = 100 Seeds",
            population="R = 100 unabhängige Kohorten à N = 20.000",
            decision_time="t0 = 0",
            intervention="Zufällige Einladung Z -> A",
            comparison="Überdeckung des wahren Complier-LATE",
            endpoint="y_noncompletion_h16",
            unit="%",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=100,
            artifact_path=iv_p,
            json_keypath="multiseed.estimators.twosls_adjusted.coverage_95_pct",
            decimals=1,
            what_not_to_conclude="Gilt nur unter gültiger Ausschlussrestriktion; im Verletzungs-Stresstest bricht 2SLS systematisch weg.",
        ),
        _entry(
            entry_id="ev_psych_dml_evalue_pt",
            question="Q2_causal_effect",
            label="E-Value Psychosozial DML(standard) auf S01",
            population="Personen-Semester Welt A (R = 50 Multi-Seed)",
            decision_time="Semester t (laufend)",
            intervention="Psychosoziale Beratung in Semester t",
            comparison="Ohne psychosoziale Beratung in Semester t",
            endpoint="semester_hazard",
            unit="E-Value",
            uncertainty_type="empirical_se",
            n_seeds=50,
            artifact_path=ev_p,
            json_keypath="psychosozial_diagnostic_verdict.dml_standard_s01_evalue_point",
            decimals=2,
            what_not_to_conclude="Ein E-Value misst Empfindlichkeit gegen unbeobachtetes Confounding, beweist aber keine kausale Unverzerrtheit.",
        ),
        _entry(
            entry_id="ev_psych_true_bounding_factor",
            question="Q2_causal_effect",
            label="Wahrer Confounder-Bounding-Faktor B (soziale_integration < 0,35 | X_std)",
            population="342.523 Personen-Semester in Welt A (N = 50.000)",
            decision_time="Semester t (laufend)",
            intervention="Latente Krisenschwelle soziale_integration < 0,35",
            comparison="Konditional auf allen 18 beobachtbaren standard-Kovariaten",
            endpoint="semester_hazard",
            unit="Bounding-Faktor B",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=1,
            artifact_path=ev_p,
            json_keypath="psychosozial_diagnostic_verdict.true_crisis_confounder_bounding_factor",
            decimals=4,
            what_not_to_conclude="Nur im Simulator messbar, da die latente soziale Integration real unbeobachtet bleibt.",
        ),
        _entry(
            entry_id="gformula_std_rr",
            question="Q2_causal_effect",
            label="Parametrische 16-Sem.-g-Formula (standard, RR Welt A vs. B)",
            population="Vollkohorte Welt A (N = 50.000, Cluster-Bootstrap B = 12)",
            decision_time="t0 = 0 (16-Semester-Rollout)",
            intervention="Geschätztes freiwilliges 16-Semester-Regime",
            comparison="do(A_t = 0) für alle t = 1..16 (exakt gleicher Estimand wie Welt A/B)",
            endpoint="y_noncompletion_h16",
            unit="RR",
            uncertainty_type="bootstrap_ci95",
            n_seeds=12,
            artifact_path=gfor_p,
            json_keypath="modes.standard.total_regime_A_vs_B.estimated_rr",
            ci_low_keypath="modes.standard.total_regime_A_vs_B.ci95_rr.0",
            ci_high_keypath="modes.standard.total_regime_A_vs_B.ci95_rr.1",
            decimals=4,
            what_not_to_conclude="Unterschätzt trotz identischen Estimands das wahre RR (0,7815) wegen fehlender latenter Zustände und kumulativer Übergangs-Fehlspezifikation.",
        ),
        _entry(
            entry_id="gformula_ora_rr",
            question="Q2_causal_effect",
            label="Parametrische 16-Sem.-g-Formula (oracle, RR Welt A vs. B)",
            population="Vollkohorte Welt A (N = 50.000, Cluster-Bootstrap B = 12)",
            decision_time="t0 = 0 (16-Semester-Rollout)",
            intervention="Geschätztes freiwilliges 16-Semester-Regime (mit latenten Zuständen)",
            comparison="do(A_t = 0) für alle t = 1..16",
            endpoint="y_noncompletion_h16",
            unit="RR",
            uncertainty_type="bootstrap_ci95",
            n_seeds=12,
            artifact_path=gfor_p,
            json_keypath="modes.oracle.total_regime_A_vs_B.estimated_rr",
            ci_low_keypath="modes.oracle.total_regime_A_vs_B.ci95_rr.0",
            ci_high_keypath="modes.oracle.total_regime_A_vs_B.ci95_rr.1",
            decimals=4,
            what_not_to_conclude="Auch mit Orakel-Zuständen zeigt die Natural-Course-Drift (+7,15 pp), dass kumulative 16-Semester-Übergangsmodelle fehlspezifiziert sind.",
        ),
    ])

    # ------------------------------------------------------------------
    # Q3: Allokation (Kopfzahl R = 50 vs. Stundenbudget R = 20, Deltas + Mittelwert-KI & Kohorten-Quantile)
    # ------------------------------------------------------------------
    for b_pct in (5, 10, 15, 20):
        bk = f"budget_{b_pct}pct"
        for sk, slbl in (
            ("random_lottery", "Zufallslotterie"),
            ("admin_rule_2var", "2-Variablen-Regel"),
            ("ml_risk_score", "ML-Risikoscore"),
            ("t_learner_cate", "Beobachtungs-Uplift (T-Learner)"),
            ("dr_aipw_cate", "Beobachtungs-Uplift (DR-AIPW)"),
            ("pilot_regime_cate", "50/50-Zufallspilot-Score"),
            ("oracle_features_paired_learner", "Orakel-Feature-Lerner (latente Zustände)"),
            ("exante_conditional_oracle_bound", "Ex-ante-MC-Referenz (nicht real beobachtbar)"),
            ("omniscient_outcome_bound", "Ex-post-Voraussicht (theoretisch)"),
        ):
            base = f"policy_t2_multi_budget_R50_summary.{bk}.strategies_prevented_per_1000.{sk}"
            entries.append(_entry(
                entry_id=f"pol_r50_b{b_pct}_{sk}",
                question="Q3_allocation",
                label=f"Kopfzahl {b_pct} %: {slbl}",
                population="Aktive Studierende nach Sem. 2 (R = 50 Kohorten à N = 20.000)",
                decision_time="t0 = 2 (Ende Semester 2)",
                intervention=f"Vergabe von {b_pct} % Plätzen für freiwilliges Folgeangebot ab Sem. 3 (Welt A)",
                comparison="Abschalten ab Sem. 3 (Welt B_t2)",
                endpoint="y_noncompletion_h16",
                unit="Verhinderte pro 1.000 Berechtigte",
                uncertainty_type="mean_ci95_and_cohort_quantiles",
                n_seeds=50,
                artifact_path=pol50_p,
                json_keypath=f"{base}.mean",
                ci_low_keypath=f"{base}.ci95_mean.0",
                ci_high_keypath=f"{base}.ci95_mean.1",
                q025_keypath=f"{base}.p2_5",
                q975_keypath=f"{base}.p97_5",
                decimals=2,
                what_not_to_conclude=(
                    "Der Beobachtungs-Score wurde auf Sem.-3-Teilnahme trainiert, aber am mehrsemestrigen Angebot bewertet; "
                    "Mittelwert-KI und Kohorten-Quantile (p2,5–p97,5) beantworten unterschiedliche Fragen."
                ),
            ))

        # Gepaarte Differenzen zur 2-Variablen-Regel (Kopfzahl R = 50)
        for dk, dlbl, sign in (
            ("dr_aipw_minus_admin_2var", "DR-AIPW minus 2-Var.-Regel", 1.0),
            ("t_learner_minus_admin_2var", "T-Learner minus 2-Var.-Regel", 1.0),
            ("pilot_regime_minus_admin_2var", "50/50-Pilot minus 2-Var.-Regel", 1.0),
            ("admin_2var_minus_ml_risk", "ML-Risiko minus 2-Var.-Regel", -1.0),
        ):
            base = f"policy_t2_multi_budget_R50_summary.{bk}.paired_deltas_per_1000.{dk}"
            out_id = f"pol_r50_b{b_pct}_delta_{'ml_risk_minus_admin' if sign < 0 else dk}"
            entries.append(_entry(
                entry_id=out_id,
                question="Q3_allocation",
                label=f"Kopfzahl {b_pct} %: {dlbl}",
                population="Gepaarter Vergleich auf identischen R = 50 Kohorten (N = 20.000)",
                decision_time="t0 = 2 (Ende Semester 2)",
                intervention=f"{b_pct} % Kopfzahlbudget ab Sem. 3",
                comparison="Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
                endpoint="y_noncompletion_h16",
                unit="Δ pro 1.000 Berechtigte",
                uncertainty_type="mean_ci95_and_cohort_quantiles",
                n_seeds=50,
                artifact_path=pol50_p,
                json_keypath=f"{base}.mean",
                scale=sign,
                ci_low_keypath=f"{base}.ci95_mean.{1 if sign < 0 else 0}",
                ci_high_keypath=f"{base}.ci95_mean.{0 if sign < 0 else 1}",
                q025_keypath=f"{base}.{'p97_5' if sign < 0 else 'p2_5'}",
                q975_keypath=f"{base}.{'p2_5' if sign < 0 else 'p97_5'}",
                decimals=2,
                what_not_to_conclude="Gilt für gleiche Platzzahl (Köpfe); unter fixiertem Stundenbudget kehrt sich das Bild bei 20 % wieder um.",
            ))

        # Stundenbudget-Kontingent (R = 20 Seeds, prospektiv aus Trainingsdaten)
        hbk = f"budget_{b_pct}pct_equiv_hours"
        for dk, dlbl in (
            ("dr_aipw_minus_admin_2var", "Stundenbudget: DR-AIPW minus 2-Var.-Regel"),
            ("pilot_regime_minus_admin_2var", "Stundenbudget: 50/50-Pilot minus 2-Var.-Regel"),
        ):
            base = f"budgets.{hbk}.paired_deltas_per_1000.{dk}"
            entries.append(_entry(
                entry_id=f"pol_h20_b{b_pct}_delta_{dk}",
                question="Q3_allocation",
                label=f"Stundenäquivalent {b_pct} % (R = 20): {dlbl}",
                population="Gepaarter Vergleich über R = 20 Kohorten (N = 20.000)",
                decision_time="t0 = 2 (Ende Semester 2)",
                intervention=f"Prospektives {b_pct} %-Stundenäquivalent (nur Trainingsdaten)",
                comparison="Gegen 2-Variablen-Verwaltungsregel (Nulllinie = 0)",
                endpoint="y_noncompletion_h16",
                unit="Δ pro 1.000 Berechtigte",
                uncertainty_type="mean_ci95_and_cohort_quantiles",
                n_seeds=20,
                artifact_path=hb20_p,
                json_keypath=f"{base}.mean",
                ci_low_keypath=f"{base}.ci95_mean.0",
                ci_high_keypath=f"{base}.ci95_mean.1",
                q025_keypath=f"{base}.p2_5",
                q975_keypath=f"{base}.p97_5",
                decimals=2,
                what_not_to_conclude="Basiert auf R = 20 Seeds (nicht R = 50 wie bei Kopfzahl) und vergleicht gleiche erwartete Beratungsstunden statt gleicher Platzzahl.",
            ))

        for sk, slbl in (
            ("admin_rule_2var", "2-Variablen-Regel"),
            ("ml_risk_score", "ML-Risikoscore"),
            ("t_learner_cate", "T-Learner"),
            ("dr_aipw_cate", "DR-AIPW"),
            ("pilot_regime_cate", "50/50-Pilot"),
        ):
            base = f"budgets.{hbk}.strategies.{sk}.prevented_per_1000_eligible"
            entries.append(_entry(
                entry_id=f"pol_h20_b{b_pct}_{sk}",
                question="Q3_allocation",
                label=f"Stundenäquivalent {b_pct} % (R = 20): {slbl}",
                population="Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000)",
                decision_time="t0 = 2 (Ende Semester 2)",
                intervention=f"Prospektives {b_pct} %-Stundenäquivalent",
                comparison="Abschalten ab Sem. 3 (Welt B_t2)",
                endpoint="y_noncompletion_h16",
                unit="Verhinderte pro 1.000 Berechtigte",
                uncertainty_type="mean_ci95_and_cohort_quantiles",
                n_seeds=20,
                artifact_path=hb20_p,
                json_keypath=f"{base}.mean",
                ci_low_keypath=f"{base}.ci95_mean.0",
                ci_high_keypath=f"{base}.ci95_mean.1",
                q025_keypath=f"{base}.p2_5",
                q975_keypath=f"{base}.p97_5",
                decimals=2,
                what_not_to_conclude="Erwartete Stunden bei der Vergabe und realisierte Stunden in der Auswertung können bei Kosten-Fehlschätzung auseinanderfallen.",
            ))

    # Knapsack-Solver-Vertrag als geprüfte Registerzeilen (AP 21.1)
    entries.extend([
        _entry(
            entry_id="knap_n_proven_optimal",
            question="Q3_allocation",
            label="0/1-Knapsack: Direkt bewiesen optimale Lösungen (HiGHS)",
            population="20 Seeds × 14 Knapsack-Probleme = 280 Lösungen",
            decision_time="t0 = 2 (Stundenbudget-Allokation)",
            intervention="Exakter 0/1-Knapsack unter prospektivem Stundenbudget",
            comparison="Strict-Vertrag (allow_suboptimal = False)",
            endpoint="solver_contract",
            unit="Lösungen",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=20,
            artifact_path=knap_p,
            json_keypath="knapsack_solver_contract.n_proven_optimal",
            decimals=0,
            what_not_to_conclude="Optimalität gilt für die geschätzten Scores und geschätzten Stunden, nicht für unbekannte wahre Einzelschicksale.",
        ),
        _entry(
            entry_id="knap_total_solves",
            question="Q3_allocation",
            label="0/1-Knapsack: Gesamtzahl gelöster Instanzen",
            population="20 Seeds × 14 Knapsack-Probleme",
            decision_time="t0 = 2",
            intervention="HiGHS MILP",
            comparison="Gesamtzahl",
            endpoint="solver_contract",
            unit="Lösungen",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=20,
            artifact_path=knap_p,
            json_keypath="knapsack_solver_contract.total_knapsack_solves",
            decimals=0,
            what_not_to_conclude="Prüfgröße der numerischen Optimierung, keine Qualitätsaussage über das zugrundeliegende Uplift-Modell.",
        ),
        _entry(
            entry_id="knap_n_repaired_solves",
            question="Q3_allocation",
            label="0/1-Knapsack: Notwendige Gleitkomma-Reparaturen",
            population="20 Seeds × 14 Knapsack-Probleme",
            decision_time="t0 = 2",
            intervention="Strict-Modus mit verschärfter Neulösung statt stiller Reparatur",
            comparison="Anzahl Reparaturen",
            endpoint="solver_contract",
            unit="Lösungen",
            uncertainty_type="none_deterministic_cohort",
            n_seeds=20,
            artifact_path=knap_p,
            json_keypath="knapsack_solver_contract.n_repaired_solves",
            decimals=0,
            what_not_to_conclude="Null Reparaturen garantieren Einhaltung der geschätzten Stundengrenze, nicht der später realisierten Beratungsstunden.",
        ),
    ])

    # Kapazitätsabhängige Förderwirkung / Überfüllung (AP 21.9, R = 20 Clean-Commit-Lauf auf PythonLXC)
    crowd_pop = "Aktive Studierende nach Sem. 2 (R = 20 Kohorten à N = 20.000, Clean-Commit 608e137)"
    crowd_note_parta = (
        "Gilt für gleichmäßige Wirkungsdämpfung f nach Semester 2 bei unveränderten studentischen Zeitkosten; "
        "zeigt Robustheit der Rangordnung im Simulator, kein empirisches Betreuungsverhältnis."
    )
    crowd_note_partb = (
        "Endogene Auslastungs-Überfüllung f(u) = 1 / (1 + γ·max(0, u − 1)) relativ zum prospektiven 10 %-Stundenäquivalent; "
        "für γ = 0,5 und γ = 1,0 liegen alle f(u) im exakt simulierten Raster [0,20; 1,00], bei γ = 2,0 und 20 % Budget wird f(u) < 0,20 am unteren Stützpunkt f = 0,20 gekappt."
    )
    entries.extend([
        _entry(
            entry_id="crowd_full_eff100",
            question="Q3_allocation",
            label="Crowding Teil A (f = 1,00): Vollzugang verhinderte Nicht-Abschlüsse",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="100 %-Angebotszugang ab Sem. 3 ohne Kapazitäts-Dämpfung (f = 1,00)",
            comparison="Welt B_t2 (ab Sem. 3 abgeschaltet)",
            endpoint="y_noncompletion_h16",
            unit="Verhinderte pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="direct_efficacy_decay.eff_100pct.full_access_prevented_per_1000.mean",
            ci_low_keypath="direct_efficacy_decay.eff_100pct.full_access_prevented_per_1000.ci95_mean.0",
            ci_high_keypath="direct_efficacy_decay.eff_100pct.full_access_prevented_per_1000.ci95_mean.1",
            q025_keypath="direct_efficacy_decay.eff_100pct.full_access_prevented_per_1000.p2_5",
            q975_keypath="direct_efficacy_decay.eff_100pct.full_access_prevented_per_1000.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_parta,
        ),
        _entry(
            entry_id="crowd_full_eff050",
            question="Q3_allocation",
            label="Crowding Teil A (f = 0,50): Vollzugang bei halbierter Wirksamkeit",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="100 %-Angebotszugang ab Sem. 3 mit halbierter Wirksamkeit (f = 0,50)",
            comparison="Welt B_t2",
            endpoint="y_noncompletion_h16",
            unit="Verhinderte pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="direct_efficacy_decay.eff_050pct.full_access_prevented_per_1000.mean",
            ci_low_keypath="direct_efficacy_decay.eff_050pct.full_access_prevented_per_1000.ci95_mean.0",
            ci_high_keypath="direct_efficacy_decay.eff_050pct.full_access_prevented_per_1000.ci95_mean.1",
            q025_keypath="direct_efficacy_decay.eff_050pct.full_access_prevented_per_1000.p2_5",
            q975_keypath="direct_efficacy_decay.eff_050pct.full_access_prevented_per_1000.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_parta,
        ),
        _entry(
            entry_id="crowd_full_eff020",
            question="Q3_allocation",
            label="Crowding Teil A (f = 0,20): Vollzugang bei starker Überfüllung",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="100 %-Angebotszugang ab Sem. 3 bei 20 % Restwirksamkeit (f = 0,20)",
            comparison="Welt B_t2",
            endpoint="y_noncompletion_h16",
            unit="Verhinderte pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="direct_efficacy_decay.eff_020pct.full_access_prevented_per_1000.mean",
            ci_low_keypath="direct_efficacy_decay.eff_020pct.full_access_prevented_per_1000.ci95_mean.0",
            ci_high_keypath="direct_efficacy_decay.eff_020pct.full_access_prevented_per_1000.ci95_mean.1",
            q025_keypath="direct_efficacy_decay.eff_020pct.full_access_prevented_per_1000.p2_5",
            q975_keypath="direct_efficacy_decay.eff_020pct.full_access_prevented_per_1000.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_parta,
        ),
        _entry(
            entry_id="crowd_hurt_eff100",
            question="Q3_allocation",
            label="Crowding Teil A (f = 1,00): Durch Zeitüberlastung Geschädigte (Hurt)",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="100 %-Angebotszugang ohne Dämpfung (f = 1,00)",
            comparison="Welt B_t2 (Anteil mit g_i = −1)",
            endpoint="y_noncompletion_h16",
            unit="Geschädigte pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.mean",
            ci_low_keypath="direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.ci95_mean.0",
            ci_high_keypath="direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.ci95_mean.1",
            q025_keypath="direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.p2_5",
            q975_keypath="direct_efficacy_decay.eff_100pct.full_access_harmed_per_1000.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_parta,
        ),
        _entry(
            entry_id="crowd_hurt_eff020",
            question="Q3_allocation",
            label="Crowding Teil A (f = 0,20): Geschädigte bei starker Überfüllung (Hurt)",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="100 %-Angebotszugang bei 20 % Restwirksamkeit (f = 0,20, fixe Zeitkosten)",
            comparison="Welt B_t2 (Anteil mit g_i = −1)",
            endpoint="y_noncompletion_h16",
            unit="Geschädigte pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.mean",
            ci_low_keypath="direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.ci95_mean.0",
            ci_high_keypath="direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.ci95_mean.1",
            q025_keypath="direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.p2_5",
            q975_keypath="direct_efficacy_decay.eff_020pct.full_access_harmed_per_1000.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_parta,
        ),
        _entry(
            entry_id="crowd_b10_eff050_dr_minus_admin",
            question="Q3_allocation",
            label="Crowding Teil A (f = 0,50, 10 % Budget): DR-AIPW minus 2-Var.-Regel",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="10 % Kopfzahlbudget bei halbierter Förderwirkung (f = 0,50)",
            comparison="Gepaarte Differenz gegen 2-Variablen-Regel",
            endpoint="y_noncompletion_h16",
            unit="Δ pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="direct_efficacy_decay.eff_050pct.budget_10pct.paired_deltas.dr_minus_admin.mean",
            ci_low_keypath="direct_efficacy_decay.eff_050pct.budget_10pct.paired_deltas.dr_minus_admin.ci95_mean.0",
            ci_high_keypath="direct_efficacy_decay.eff_050pct.budget_10pct.paired_deltas.dr_minus_admin.ci95_mean.1",
            q025_keypath="direct_efficacy_decay.eff_050pct.budget_10pct.paired_deltas.dr_minus_admin.p2_5",
            q975_keypath="direct_efficacy_decay.eff_050pct.budget_10pct.paired_deltas.dr_minus_admin.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_parta,
        ),
        _entry(
            entry_id="crowd_b10_eff020_dr_minus_admin",
            question="Q3_allocation",
            label="Crowding Teil A (f = 0,20, 10 % Budget): DR-AIPW minus 2-Var.-Regel",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="10 % Kopfzahlbudget bei 20 % Restwirksamkeit (f = 0,20)",
            comparison="Gepaarte Differenz gegen 2-Variablen-Regel",
            endpoint="y_noncompletion_h16",
            unit="Δ pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.mean",
            ci_low_keypath="direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.ci95_mean.0",
            ci_high_keypath="direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.ci95_mean.1",
            q025_keypath="direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.p2_5",
            q975_keypath="direct_efficacy_decay.eff_020pct.budget_10pct.paired_deltas.dr_minus_admin.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_parta,
        ),
        _entry(
            entry_id="crowd_g10_b5_pilot",
            question="Q3_allocation",
            label="Crowding Teil B (γ = 1,0, 5 % Budget): 50/50-Pilot (Maximum)",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="5 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
            comparison="Welt B_t2",
            endpoint="y_noncompletion_h16",
            unit="Verhinderte pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.mean",
            ci_low_keypath="endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.ci95_mean.0",
            ci_high_keypath="endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.ci95_mean.1",
            q025_keypath="endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.p2_5",
            q975_keypath="endogenous_load_crowding.gamma_1_0.budget_5pct.strategies.pilot_regime_cate.prevented_per_1000.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_partb,
        ),
        _entry(
            entry_id="crowd_g10_b20_pilot",
            question="Q3_allocation",
            label="Crowding Teil B (γ = 1,0, 20 % Budget): 50/50-Pilot (Abfall durch Überfüllung)",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="20 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
            comparison="Welt B_t2",
            endpoint="y_noncompletion_h16",
            unit="Verhinderte pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.mean",
            ci_low_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.ci95_mean.0",
            ci_high_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.ci95_mean.1",
            q025_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.p2_5",
            q975_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.strategies.pilot_regime_cate.prevented_per_1000.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_partb,
        ),
        _entry(
            entry_id="crowd_g05_b15_dr_minus_admin",
            question="Q3_allocation",
            label="Crowding Teil B (γ = 0,5, 15 % Budget): DR-AIPW minus 2-Var.-Regel",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="15 % Kopfzahlbudget unter moderater endogener Überfüllung (γ = 0,5)",
            comparison="Gepaarte Differenz gegen 2-Variablen-Regel",
            endpoint="y_noncompletion_h16",
            unit="Δ pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.mean",
            ci_low_keypath="endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0",
            ci_high_keypath="endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1",
            q025_keypath="endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.p2_5",
            q975_keypath="endogenous_load_crowding.gamma_0_5.budget_15pct.paired_deltas.dr_minus_admin.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_partb,
        ),
        _entry(
            entry_id="crowd_g10_b15_dr_minus_admin",
            question="Q3_allocation",
            label="Crowding Teil B (γ = 1,0, 15 % Budget): DR-AIPW minus 2-Var.-Regel",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="15 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
            comparison="Gepaarte Differenz gegen 2-Variablen-Regel",
            endpoint="y_noncompletion_h16",
            unit="Δ pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.mean",
            ci_low_keypath="endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.0",
            ci_high_keypath="endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.ci95_mean.1",
            q025_keypath="endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.p2_5",
            q975_keypath="endogenous_load_crowding.gamma_1_0.budget_15pct.paired_deltas.dr_minus_admin.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_partb,
        ),
        _entry(
            entry_id="crowd_g10_b20_dr_minus_admin",
            question="Q3_allocation",
            label="Crowding Teil B (γ = 1,0, 20 % Budget): DR-AIPW minus 2-Var.-Regel",
            population=crowd_pop,
            decision_time="t0 = 2 (Ende Semester 2)",
            intervention="20 % Kopfzahlbudget unter starker endogener Überfüllung (γ = 1,0)",
            comparison="Gepaarte Differenz gegen 2-Variablen-Regel",
            endpoint="y_noncompletion_h16",
            unit="Δ pro 1.000 Berechtigte",
            uncertainty_type="mean_ci95_and_cohort_quantiles",
            n_seeds=20,
            artifact_path=crowding_p,
            json_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.mean",
            ci_low_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.ci95_mean.0",
            ci_high_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.ci95_mean.1",
            q025_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.p2_5",
            q975_keypath="endogenous_load_crowding.gamma_1_0.budget_20pct.paired_deltas.dr_minus_admin.p97_5",
            decimals=2,
            what_not_to_conclude=crowd_note_partb,
        ),
    ])

    # Off-Policy Evaluation (OPE) ohne Parallelwelten (AP 22.6, R = 20)
    if (REPO_ROOT / ope_p).exists():
        ope_note = (
            "Prüft, wie zuverlässig reale Off-Policy-Schätzer ohne Parallelwelten den Politikwert schätzen: "
            "Beobachtungs-OPE bleibt wegen Selbstselektion und 1-Sem.-Mismatch verzerrt; erst ein 50/50-Pilot macht DR-OPE unverzerrt."
        )
        entries.extend([
            _entry(
                entry_id="ope_b10_dr_true",
                question="Q3_allocation",
                label="OPE (10 %): Wahrer kontrafaktischer Wert DR-AIPW (R = 20)",
                population="Evaluationskohorten (40 %-Split, R = 20 Seeds à N = 20.000)",
                decision_time="t0 = 2 (Ende Semester 2)",
                intervention="10 %-Kopfzahlvergabe nach DR-AIPW",
                comparison="Welt A vs. Welt B_t2 (unbeobachtete Referenz)",
                endpoint="y_noncompletion_h16",
                unit="Verhinderte pro 1.000 Berechtigte",
                uncertainty_type="mean_ci95",
                n_seeds=20,
                artifact_path=ope_p,
                json_keypath="budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.mean",
                ci_low_keypath="budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.ci95_mean.0",
                ci_high_keypath="budgets.budget_10pct.policies.dr_aipw_cate.true_prevented_per_1000.ci95_mean.1",
                decimals=2,
                what_not_to_conclude=ope_note,
            ),
            _entry(
                entry_id="ope_b10_dr_obs_est",
                question="Q3_allocation",
                label="OPE (10 %): Beobachtungs-DR-OPE auf Welt A (ohne Pilot)",
                population="Beobachtungswelt A ohne Parallelwelten (R = 20)",
                decision_time="t0 = 2",
                intervention="10 %-Kopfzahlvergabe nach DR-AIPW (geschätzt aus A_s3)",
                comparison="Gegen wahren kontrafaktischen Wert",
                endpoint="y_noncompletion_h16",
                unit="Verhinderte pro 1.000 Berechtigte",
                uncertainty_type="empirical_se",
                n_seeds=20,
                artifact_path=ope_p,
                json_keypath="budgets.budget_10pct.policies.dr_aipw_cate.observational_world_A_ope.dr_ope.mean_est",
                decimals=2,
                what_not_to_conclude=ope_note,
            ),
            _entry(
                entry_id="ope_b10_dr_pilot_est",
                question="Q3_allocation",
                label="OPE (10 %): 50/50-Pilot DR-OPE (1 beobachteter Ausgang je Person)",
                population="Randomisierter 50/50-Evaluationspilot ohne Parallelwelten (R = 20)",
                decision_time="t0 = 2",
                intervention="10 %-Kopfzahlvergabe nach DR-AIPW",
                comparison="Gegen wahren kontrafaktischen Wert",
                endpoint="y_noncompletion_h16",
                unit="Verhinderte pro 1.000 Berechtigte",
                uncertainty_type="empirical_se",
                n_seeds=20,
                artifact_path=ope_p,
                json_keypath="budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.mean_est",
                decimals=2,
                what_not_to_conclude=ope_note,
            ),
            _entry(
                entry_id="ope_b10_dr_pilot_cov_pct",
                question="Q3_allocation",
                label="OPE (10 %): 95 %-KI-Überdeckung von 50/50-Pilot DR-OPE",
                population="R = 20 Evaluationspiloten",
                decision_time="t0 = 2",
                intervention="50/50-Pilot DR-OPE",
                comparison="Anteil 95 %-KIs, die die wahre Wirkung einschließen",
                endpoint="y_noncompletion_h16",
                unit="%",
                uncertainty_type="none_deterministic_cohort",
                n_seeds=20,
                artifact_path=ope_p,
                json_keypath="budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_ope.coverage_95_pct",
                decimals=1,
                what_not_to_conclude=ope_note,
            ),
            _entry(
                entry_id="ope_b10_dr_pilot_varred_pct",
                question="Q3_allocation",
                label="OPE (10 %): Varianzreduktion Pilot DR-OPE vs. Pilot IPW",
                population="R = 20 Evaluationspiloten",
                decision_time="t0 = 2",
                intervention="Cross-Fitted Outcome-Modell in DR-OPE vs. reines IPW",
                comparison="Relative Reduktion der Schätzvarianz",
                endpoint="y_noncompletion_h16",
                unit="%",
                uncertainty_type="none_deterministic_cohort",
                n_seeds=20,
                artifact_path=ope_p,
                json_keypath="budgets.budget_10pct.policies.dr_aipw_cate.pilot_50_50_ope.dr_variance_reduction_vs_ipw_pct",
                decimals=1,
                what_not_to_conclude=ope_note,
            ),
        ])

    # OULAD Längsschnitt-Realdaten-Anker (AP 22.7, CC BY 4.0)
    if (REPO_ROOT / oulad_p).exists():
        oulad_note = (
            "Ankert ausschließlich die Prognose-, Sequenz- und Kalibrierungsfrage (Q1) auf realen Längsschnittdaten "
            "(Open University, CC BY 4.0); enthält keine Fördermaßnahmen oder Potential Outcomes."
        )
        entries.extend([
            _entry(
                entry_id="oulad_full_xgb_roc_auc",
                question="Q1_risk",
                label="OULAD Realdaten (Tag 60, mit Noten): XGBoost ROC-AUC",
                population="Open University Kursbelegungen aktiv nach Tag 60 (5-Fold GroupKFold nach Studierendem)",
                decision_time="Tag 60 (erste ~9 Kurswochen)",
                intervention="Keine Intervention (reine Beobachtungsprognose)",
                comparison="XGBoost vs. PyTorch Weekly GRU",
                endpoint="oulad_y_noncompletion",
                unit="ROC-AUC",
                uncertainty_type="cv_5fold_grouped",
                n_seeds=5,
                artifact_path=oulad_p,
                json_keypath="scopes.full_with_scores.xgboost.roc_auc",
                decimals=4,
                what_not_to_conclude=oulad_note,
            ),
            _entry(
                entry_id="oulad_full_gru_roc_auc",
                question="Q1_risk",
                label="OULAD Realdaten (Tag 60, mit Noten): PyTorch Weekly GRU ROC-AUC",
                population="Open University Kursbelegungen aktiv nach Tag 60",
                decision_time="Tag 60 (10-Wochen-Sequenz)",
                intervention="Keine Intervention",
                comparison="PyTorch Weekly GRU vs. XGBoost",
                endpoint="oulad_y_noncompletion",
                unit="ROC-AUC",
                uncertainty_type="cv_5fold_grouped",
                n_seeds=5,
                artifact_path=oulad_p,
                json_keypath="scopes.full_with_scores.pytorch_weekly_gru.roc_auc",
                decimals=4,
                what_not_to_conclude=oulad_note,
            ),
            _entry(
                entry_id="oulad_blind_xgb_roc_auc",
                question="Q1_risk",
                label="OULAD Realdaten (ohne Noten / gradeblind): XGBoost ROC-AUC",
                population="Open University Kursbelegungen aktiv nach Tag 60 (nur Klick-/Abgabemuster)",
                decision_time="Tag 60",
                intervention="Keine Intervention",
                comparison="XGBoost vs. PyTorch Weekly GRU ohne Punktzahlen",
                endpoint="oulad_y_noncompletion",
                unit="ROC-AUC",
                uncertainty_type="cv_5fold_grouped",
                n_seeds=5,
                artifact_path=oulad_p,
                json_keypath="scopes.gradeblind_activity_only.xgboost.roc_auc",
                decimals=4,
                what_not_to_conclude=oulad_note,
            ),
            _entry(
                entry_id="oulad_blind_gru_roc_auc",
                question="Q1_risk",
                label="OULAD Realdaten (ohne Noten / gradeblind): PyTorch Weekly GRU ROC-AUC",
                population="Open University Kursbelegungen aktiv nach Tag 60 (10-Wochen-Klicksequenz)",
                decision_time="Tag 60",
                intervention="Keine Intervention",
                comparison="PyTorch Weekly GRU vs. XGBoost ohne Punktzahlen",
                endpoint="oulad_y_noncompletion",
                unit="ROC-AUC",
                uncertainty_type="cv_5fold_grouped",
                n_seeds=5,
                artifact_path=oulad_p,
                json_keypath="scopes.gradeblind_activity_only.pytorch_weekly_gru.roc_auc",
                decimals=4,
                what_not_to_conclude=oulad_note,
            ),
        ])

    # Strukturierte Hilfsdaten für interaktive Kurven (alle direkt aus geprüften JSONs)
    uci_d = _load_json(uci_p)
    cif_d = _load_json(cif_p)
    sel_d = _load_json(sel_p)
    fair_d = _load_json(fair_p)
    knap_d = _load_json(knap_p)
    cases_d = _load_json(cases_p)
    ev_d = _load_json(ev_p)
    gf_d = _load_json(gfor_p)
    iv_d = _load_json(iv_p)
    crowd_d = _load_json(crowding_p)
    surv_grp_d = _load_json(surv_grp_p) if (REPO_ROOT / surv_grp_p).exists() else None
    traj_d = _load_json(traj_p) if (REPO_ROOT / traj_p).exists() else None
    ope_d = _load_json(ope_p) if (REPO_ROOT / ope_p).exists() else None
    oulad_d = _load_json(oulad_p) if (REPO_ROOT / oulad_p).exists() else None

    # Kompakte Crowding-Ansicht ohne per_seed-Rohdaten (für SVG & Explorer)
    crowd_part_a_compact: Dict[str, Any] = {}
    for fk in ("eff_100pct", "eff_080pct", "eff_065pct", "eff_050pct", "eff_035pct", "eff_020pct"):
        blk = crowd_d["direct_efficacy_decay"][fk]
        crowd_part_a_compact[fk] = {
            "efficacy_factor": blk["efficacy_factor"],
            "full_access_prevented_per_1000": blk["full_access_prevented_per_1000"],
            "full_access_harmed_per_1000": blk["full_access_harmed_per_1000"],
            "budget_10pct": blk["budget_10pct"],
            "budget_20pct": blk["budget_20pct"],
        }

    # Skalen-getrennte Adjustierungsleiter: HR-Panel (Cox & MSM) vs. RR-Panel (Naiv & DML)
    def _extract_ladder(world_key: str) -> Dict[str, Any]:
        w = sel_d.get(world_key) or {}
        rungs = [
            ("rung_0_naive_unadjusted", "Stufe 0: Naiv"),
            ("rung_1_static_blind_hzb_erwerb", "Stufe 1: Nur statisch (HZB + Erwerb)"),
            ("rung_2_contemporaneous_mediator_trap", "Stufe 2: Gleichzeitig t (Mediator-Falle)"),
            ("rung_3_dynamic_gradeblind_prev", "Stufe 3: Dynamisch t−1 (ohne Noten)"),
            ("rung_4_dynamic_standard_prev", "Stufe 4: Dynamisch t−1 (standard)"),
            ("rung_5_dynamic_standard_cum", "Stufe 5: Dynamisch kumulativ"),
            ("rung_6_dynamic_oracle_latent", "Stufe 6: Dynamisches Orakel (latente Zustände)"),
        ]
        out_rungs = []
        for rk, rlbl in rungs:
            blk = w.get(rk) or {}
            out_rungs.append({
                "rung_key": rk,
                "label": rlbl,
                "rr_scale": {
                    "naive_rr": blk.get("naive_rr"),
                    "robinson_dml_rr": blk.get("robinson_dml_rr"),
                },
                "hr_scale": {
                    "extended_cox_hr": blk.get("extended_cox_hr"),
                    "msm_cloglog_hr": blk.get("msm_cloglog_hr"),
                },
            })
        return {"world_key": world_key, "rungs": out_rungs}

    registry: Dict[str, Any] = {
        "schema_version": "1.0",
        "package_version": read_package_version(REPO_ROOT),
        "dgp_version": "5.1",
        "single_source_of_truth_note": (
            "Jeder Zahlenwert in `entries` wurde maschinell über `resolve_json_keypath` aus dem angegebenen "
            "`artifact_path` erzeugt. Alle neuen Grafiken (`AP 21.5`) und der geführte Ergebnisexplorer (`AP 21.7`) "
            "lesen ausschließlich aus dieser Datei."
        ),
        "explicit_legacy_strata_mapping": {
            k: {"source_prefix": v[0], "reason": v[1]}
            for k, v in EXPLICIT_FROZEN_S01_STRATA_MAP.items()
        },
        "n_entries": len(entries),
        "entries": entries,
        "by_id": {e["id"]: e for e in entries},
        "structured_views": {
            "uci_calibration": {
                "source_artifact": uci_p,
                "n_students": uci_d["dataset"]["n_students"],
                "three_state": uci_d["three_state_distribution"],
                "y_noncompletion": uci_d["binary_endpoints"]["y_noncompletion"],
                "y_observed_dropout": uci_d["binary_endpoints"]["y_observed_dropout"],
                "multiclass_3state": uci_d["multiclass_3state_full_tabular"],
            },
            "deepsurv_cif": {
                "source_artifact": cif_p,
                "n_test_students": cif_d["n_test_students"],
                "horizon_tau_semesters": cif_d["horizon_tau_semesters"],
                "observed_pi0_pct": round(float(cif_d["dropout_prevalence_pi0"]) * 100.0, 2),
                "naive": cif_d["naive_net_risk_calibration"],
                "cif": cif_d["cif_calibration"],
                "mlp_ref": cif_d["landmark_binary_mlp_reference"],
            },
            "selection_ladder_scale_separated": {
                "source_artifact": sel_p,
                "S00_placebo_sharp_null": _extract_ladder("S00_placebo_sharp_null"),
                "S01_baseline_active_effects": _extract_ladder("S01_baseline_active_effects"),
            },
            "evalues_and_gformula": {
                "evalues_source": ev_p,
                "gformula_source": gfor_p,
                "iv_source": iv_p,
                "evalues_verdict": ev_d.get("psychosozial_diagnostic_verdict"),
                "evalues_contrast": (ev_d.get("true_simulator_confounding") or {}).get("contrast_channels_given_X_std"),
                "gformula_gt": gf_d.get("ground_truth_reference"),
                "gformula_modes": gf_d.get("modes"),
                "iv_reference": iv_d.get("reference_run"),
                "iv_multiseed": iv_d.get("multiseed"),
            },
            "fairness_r20": {
                "source_artifact": fair_p,
                "n_seeds": fair_d.get("n_seeds"),
                "group_encoding": fair_d.get("group_encoding"),
                "baseline_by_group": fair_d.get("baseline_by_group"),
                "regimes": fair_d.get("regimes"),
            },
            "knapsack_contract": {
                "source_artifact": knap_p,
                "solver_contract": knap_d.get("knapsack_solver_contract"),
            },
            "cases": {
                "source_artifact": cases_p,
                "case_A": cases_d.get("case_A_high_exante_realized_miss"),
                "case_B": cases_d.get("case_B_low_exante_realized_lucky_rescue"),
            },
            "capacity_crowding_r20": {
                "source_artifact": crowding_p,
                "n_seeds": crowd_d.get("n_seeds"),
                "n_students_per_seed": crowd_d.get("n_students_per_seed"),
                "efficacy_grid": crowd_d.get("efficacy_grid"),
                "budget_fracs": crowd_d.get("budget_fracs"),
                "gamma_levels": crowd_d.get("gamma_levels"),
                "reference_capacity_definition": crowd_d.get("reference_capacity_definition"),
                "direct_efficacy_decay": crowd_part_a_compact,
                "endogenous_load_crowding": crowd_d.get("endogenous_load_crowding"),
            },
            "survival_risk_groups": {
                "source_artifact": surv_grp_p,
                **(surv_grp_d or {}),
            },
            "parallel_world_trajectories": {
                "source_artifact": traj_p,
                **(traj_d or {}),
            },
            "off_policy_evaluation_r20": {
                "source_artifact": ope_p,
                **(ope_d or {}),
            },
            "oulad_sequence_anchor": {
                "source_artifact": oulad_p,
                **(oulad_d or {}),
            },
        },
    }
    return registry


def main() -> None:
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    reg = build_registry()
    REGISTRY_PATH.write_text(json.dumps(reg, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Ergebnisregister gebaut: {REGISTRY_PATH} ({reg['n_entries']} geprüfte Kennzahlen)")


if __name__ == "__main__":
    main()
