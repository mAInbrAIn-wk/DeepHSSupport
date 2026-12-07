"""
Deterministischer Berichts-Renderer für DeepSupport V5.0 (AP 4 + AP 0).
=======================================================================
Erzeugt ausschließlich aus versionierten JSON-Artefakten (`outputs/`) über
`table_renderer.py` die drei aktiven V5.0-Referenzdokumente:
  1. `docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`
  2. `docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md`
  3. `README.md`

Jede empirische Kennzahl trägt einen maschinenprüfbaren `<!-- @prov: ... -->`- bzw.
`<!-- @prov-calc: ... -->`-Herkunftsausweis für `provenance_auditor.py --strict`.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional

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
    pol_specs = [
        ("random_lottery", "Zufallslotterie (Gießkannen-Referenz)"),
        ("admin_rule_2var", "Administrative 2-Variablen-Regel (`hzb_note` + Erwerbsstunden)"),
        ("ml_risk_score", "Reines ML-Risikomodell $\\hat{P}(Y(B_{>2})=1 \\mid X_{\\le 2})$ (`standard`)"),
        ("t_learner_cate", "Zwei-Modell T-Learner CATE (`standard`)"),
        ("dr_aipw_cate", "5-Fold Cross-Fitted Doubly-Robust AIPW Uplift (`standard`)"),
        ("oracle_risk_score", "Latentes Orakel-Risikomodell (inkl. `hidden_*`)"),
        ("oracle_true_cate", "Wahres Orakel-CATE (inkl. `hidden_*`, Informations-Referenz)"),
    ]
    rows_pol: List[List[str]] = []
    for pkey, plabel in pol_specs:
        b10 = f"policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.{pkey}"
        b20 = f"policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_20pct.{pkey}"
        is_dr = pkey == "dr_aipw_cate"
        arr10 = _pv(gt_json, f"{b10}.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=is_dr)
        sh10 = _pv(gt_json, f"{b10}.share_of_full_support_effect_pct", decimals=1, suffix=" %")
        nnt10 = _pv(gt_json, f"{b10}.effective_nnt", decimals=1, bold=is_dr)
        lift10 = _pv(gt_json, f"{b10}.lift_vs_random", decimals=2, suffix=" ×", bold=is_dr)
        ci_vs_ml10 = (
            "—"
            if pkey == "random_lottery" or pkey == "ml_risk_score"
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

    tbl_pol = render_markdown_table(
        [
            "Zuweisungs-Policy an $t_0 = 2$ ($N_{\\text{test}}$ aktive Studierende)",
            "ARR (`10 %` Budget)",
            "Anteil Voll-Effekt",
            "NNT (`10 %`)",
            "Lift vs. Los (`10 %`)",
            "95%-KI $\\Delta$ARR vs. `ml_risk` (`10 %`)",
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
    tbl_lm_bin = render_markdown_table(
        ["Modell ($t_0 = 2$, `N_test = 7.164`)", "ROC-AUC (`std`)", "PR-AUC $y=1$ (`std`)", "Brier (`std`)", "BSS (`std`)", "ROC-AUC (`gb`)", "BSS (`gb`)"],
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
    tbl_lm_reg = render_markdown_table(
        ["Hurdle-Stage-2-Modell (`graduates_only=True`, `N_test = 5.414`)", "$R^2$ (`std`)", "RMSE (`std`)", "MAE (`std`)", "$R^2$ (`gb`)", "RMSE (`gb`)"],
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
    tbl_f4 = render_markdown_table(
        ["Modell ($1/K_i$-gewichtet, `N_test = 120.306` Übergänge)", "Framework", "Grade $R^2$", "Grade RMSE", "Grade MAE", "Pass ROC-AUC", "Fail PR-AUC ($y=0$)", "Pass BSS"],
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
            f"{sc['name']}<!-- @prov-const: szenario-parameter -->",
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

    # --- Zusatzblöcke für Welt-I-Realisierung, Multi-Budget-Policy, Falsifikation & IV ---
    vol_note = ""
    if VOL_AUDIT_JSON.exists():
        vol_note = (
            "- **Abgleich realisierter Fördermengen (`Welt A` vs. `Welt I`, `AP 8.2`):** Gleiche marginale Angebotsraten (`empirical_marginal_attempt_rates`) erzeugen nicht automatisch identische realisierte Förderhistorien (`world_I_realized_volume_audit.json`). Während sich die realisierten Teilnahmen bei `ueberfachlich` (Verhältnis `I/A` = "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.ueberfachlich.ratio_I_to_A', decimals=3)}) und `psychosozial` ("
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.psychosozial.ratio_I_to_A', decimals=3)}) eng decken, werden zufällig zugewiesene `30 h`-Tutorien (`fachlich`) bei erwerbstätigen Studierenden deutlich häufiger durch das Zeitbudget blockiert (`fachlich` Verhältnis `I/A` = "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.fachlich.ratio_I_to_A', decimals=3)}; gesamt `Welt I`: "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.world_I', decimals=0, thousand_sep=False)} vs. `Welt A`: "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.world_A', decimals=0, thousand_sep=False)}, Verhältnis "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.ratio_I_to_A', decimals=4)}). Der Pfad `Welt B -> Welt I -> Welt A` trennt daher präzise **zufällige Vergabe gleicher Angebotsraten** von **bedarfs- und zeitbudgetkonformer Selbstselektion**, nicht einen isolierten Effekt identischer realisierter Teilnahmemengen."
        )

    sec_13_multibudget = ""
    if STAGE2_JSON.exists():
        mb_rows: List[List[str]] = []
        for b_pct in (5, 10, 15, 20, 25, 30):
            bk = f"policy_t2_multi_budget_summary.budget_{b_pct}pct"
            mb_rows.append([
                f"`{b_pct} %`<!-- @prov-const: budget-kontingent -->",
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1, bold=(b_pct >= 15)),
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=(b_pct <= 10)),
                _pv(STAGE2_JSON, f"{bk}.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1, bold=(b_pct == 10)),
                _pv(STAGE2_JSON, f"{bk}.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean", decimals=1, signed=True),
                _pv(STAGE2_JSON, f"{bk}.paired_deltas_per_1000.dr_aipw_minus_ml_risk.mean", decimals=1, signed=True),
            ])
        sec_13_multibudget = (
            "\n**Multi-Seed-Budgetkurve über $R = $ "
            + f"{_pv(STAGE2_JSON, 'n_completed_seeds', decimals=0)} unabhängige Populationen (verhinderte Abbrüche pro `1.000`<!-- @prov-const: normierungsbasis --> Berechtigte nach Sem. 2):**\n\n"
            + render_markdown_table(
                [
                    "Budget",
                    "Zufall",
                    "2-Var.-Regel",
                    "ML-Risiko",
                    "T-Learner Uplift",
                    "DR-AIPW Uplift",
                    "$\\Delta$ (`DR − 2-Var.`)",
                    "$\\Delta$ (`DR − Risiko`)",
                ],
                mb_rows,
                alignments=["center", "right", "right", "right", "right", "right", "right", "right"],
            )
            + "\n\n- **Kipppunkt zwischen knappem und breitem Budget:** Solange Plätze stark rationiert sind (`5 %` und `10 %` Kontingent), übertreffen `t_learner_cate` und `dr_aipw_cate` sowohl die 2-Variablen-Regel als auch `ml_risk_score`, weil das Risikomodell die obersten Ränge mit kaum beeinflussbaren Dauer-Abbrechern besetzt (bei `5 %` schlägt sogar die einfache 2-Variablen-Regel das ML-Risikomodell). Ab `15 %` Budget reicht das Kontingent über diese Gruppe hinaus in das breite Mittelfeld, sodass die geringere Schätzvarianz eines einzelnen Risikomodells den Zwei-Modell-Differenzschätzer überholt.\n"
        )

    sec_13_stress = ""
    if STAGE3_JSON.exists():
        st_rows: List[List[str]] = []
        stress_labels = [
            ("P1_baseline", "Referenz (`S01`, $N_{\\text{train}} \\approx 11.500$)<!-- @prov-const: stresstest-design -->"),
            ("P2_high_exam_noise", "Verdoppeltes Prüfungsrauschen (`gewicht_rauschen = 0.36`)<!-- @prov-const: stresstest-design -->"),
            ("P3_small_train_N1200", "Kleine Trainingsstichprobe ($N_{\\text{train}} = 1.200$)<!-- @prov-const: stresstest-design -->"),
            ("P4_weak_homogeneous_rct", "Halbierte Wirkung ohne Selbstselektion (`rct_support_uptake = True`)<!-- @prov-const: stresstest-design -->"),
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
            "\n**Prä-spezifizierter Policy-Stresstest bei `10 %`<!-- @prov-const: budget-kontingent --> Budget ($R = $ "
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
            + "\n\n- **Empirische Einsatzgrenze komplexer Uplift-Modelle:** Unter verdoppeltem Prüfungsrauschen (`P2_high_exam_noise`) fällt `dr_aipw_cate` deutlich hinter das einfache Einzel-Risikomodell `ml_risk_score` zurück; bei kleiner Trainingsstichprobe (`P3_small_train_N1200`) büßt `dr_aipw_cate` durch die Varianz der inversen Propensity-Gewichte seinen gesamten Vorsprung gegenüber `ml_risk_score` ein (das 95%-Perzentilintervall gegenüber der 2-Variablen-Regel schließt die Null ein: "
            + f"[{_pv(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.p2_5', decimals=1, signed=True)}; {_pv(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.p97_5', decimals=1, signed=True)}]); und bei schwacher, homogenerer Wirkung ohne Selbstselektion (`P4_weak_homogeneous_rct`) unterscheidet sich `dr_aipw_cate` praktisch nicht mehr von der 2-Variablen-Regel.\n"
        )

    sec_22_gcomp = ""
    if STAGE2_JSON.exists():
        gc_rows: List[List[str]] = []
        for ch_k, ch_l in [("fachlich", "Fachlich"), ("ueberfachlich", "Überfachlich"), ("psychosozial", "Psychosozial")]:
            gk = f"gcomp_estimand_resolution_summary.{ch_k}"
            gc_rows.append([
                ch_l,
                _pv(STAGE2_JSON, f"{gk}.sem2_uptake_share_pct.mean", decimals=2, suffix=" %"),
                _pv(STAGE2_JSON, f"{gk}.true_step2_offer_itt_rr.mean"),
                _pv(STAGE2_JSON, f"{gk}.tabular_gcomp_oracle_do_all_rr.mean", bold=True),
                _pv(STAGE2_JSON, f"{gk}.true_step2_treated_att_rr.mean"),
            ])
        sec_22_gcomp = (
            "\n**Auflösung der Kanalunterschiede bei 1-Schritt-G-Computation ($R = $ "
            + f"{_pv(STAGE2_JSON, 'n_completed_seeds', decimals=0)} Seeds):**\n\n"
            + render_markdown_table(
                [
                    "Förderkanal",
                    "Freiwillige Teilnahme Sem. 2",
                    "Wahres Angebots-ITT (`gt_step_rr`)",
                    "Oracle G-Comp `do(A=1)` (alle)",
                    "Wahres Nutzer-ATT (`Treated-ATT`)",
                ],
                gc_rows,
                alignments=["left", "right", "right", "right", "right"],
            )
            + "\n\n- **Warum `gcomp_step_ora` auf `ueberfachlich` und `psychosozial` deutlich unter `gt_step_rr` liegt:** `gt_step_rr` misst die Öffnung des freiwilligen Angebots in Semester 2 (*Offer-Availability ITT*). Da `psychosozial` nur von rund "
            + f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.sem2_uptake_share_pct.mean', decimals=1, suffix=' %')} der Studierenden genutzt wird, ist `gt_step_rr` stark durch Nicht-Teilnehmende Richtung `1,00` verdünnt, während G-Computation `do(A=1)` die hypothetische Vollteilnahme über das gesamte Risikoset schätzt und folgerichtig zwischen dem verdünnten Angebots-ITT und dem unverdünnten Effekt unter Krisen-Teilnehmenden (`Treated-ATT`) liegt.\n"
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
        "zwischen der Fortführung des Angebots (`Welt A`) und der ab Semester 3 eingefrorenen Verzweigungswelt (`Welt B_t2`, maximal möglicher 100%-Kohorteneffekt "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.max_possible_cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}) verglichen:",
        "",
        tbl_pol,
        "",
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
        "- **Strikte Ceteris-Paribus-Paare (`tests/test_comparison_contracts.py`):** Die zwölf Läufe `R0–R11` bilden einen gezielten Pfad plus den vollständigen $2 \\times 2 \\times 2$-Teilwürfel (`Framework × LayerNorm × Optimierer`) auf `gather + logits`. Auf dem exakt abgeglichenen Paar `R10` (Keras `post_ln + logits + adam_fix`, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R10.grade_r2_score')}) vs. `R11` (PyTorch `post_ln + logits + adam_fix`, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R11.grade_r2_score')}) stimmen beide Frameworks bis auf "
        f"$\\Delta R^2 = $ {_pc('r11 - r10', {'r11': (ABL_V5_JSON, 'R11.grade_r2_score'), 'r10': (ABL_V5_JSON, 'R10.grade_r2_score')}, decimals=4, signed=True)} "
        "überein (`Pass ROC-AUC`: "
        f"{_pv(ABL_V5_JSON, 'R10.pass_roc_auc')} vs. {_pv(ABL_V5_JSON, 'R11.pass_roc_auc')}). "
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
        "last_updated: 2026-12-06",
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
        "| [Modell-Gegenüberstellung V4.2.5 (Archiv)](modell_gegenueberstellung_gesamt_v425.md) | Archivierte Einzelauswertung auf dem Vorgänger-Datensatz DGP V4.1 |",
        "",
    ]

    out_md = PROJECT_ROOT / "docs" / "03_evaluations_and_benchmarks" / "modell_gegenueberstellung_v41_vs_v50.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    return out_md


# =============================================================================
# 3. Zwei-Geschwindigkeiten-`README.md` (Entscheidungs-Fallstudie, 3-Kanal-Logik & Repro)
# =============================================================================

def render_readme() -> Path:
    gt_json = V5_M / "causal_ground_truth_benchmark.json"
    v5_manifest = V5_OUT / "run_manifest.json"

    # --- 1.1 Kompakte Entscheidungs-Fallstudie: 100 Plätze für 1.000 aktive Studierende nach Sem. 2 ---
    case_rows: List[List[str]] = [
        [
            "Zufallsvergabe (Lotterie)",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.random_lottery.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            "Ungezielte Basislinie ohne Vorwissen",
        ],
        [
            "2-Variablen-Verwaltungsregel (Fehlversuche + CP-Defizit)",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.admin_rule_2var.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            "Transparente Heuristik; bei `5 %` Budget vor reinem ML-Risiko",
        ],
        [
            "Reines ML-Abbruchrisiko (`ml_risk_score`)",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.ml_risk_score.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1, bold=True),
            "Bei knappem Budget *Lost-Causes*-Verlust; ab `15 %` Budget führend",
        ],
        [
            "**T-Learner Uplift (`t_learner_cate`)**",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.t_learner_cate.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1),
            "Schätzt individuellen Behandlungseffekt; stark bei `5–10 %` Kontingent",
        ],
        [
            "**5-Fold Doubly-Robust Uplift (`dr_aipw_cate`)**",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.cohort_arr_pp", decimals=2, signed=True, suffix=" pp", bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1, bold=True),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            "Cross-Fitted AIPW; empfindlich bei kleinem $N_{\\text{train}}$ (`P3`)",
        ],
        [
            "*Theoretische Orakel-Referenz (`oracle_true_cate`)*",
            _pv(gt_json, "policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.oracle_true_cate.cohort_arr_pp", decimals=2, signed=True, suffix=" pp"),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.oracle_true_cate.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.oracle_true_cate.mean", decimals=1),
            _pv(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.oracle_true_cate.mean", decimals=1),
            "Nicht beobachtbare Simulations-Obergrenze mit wahren Potential Outcomes",
        ],
    ]
    tbl_policy_case = render_markdown_table(
        [
            "Vergabestrategie nach Sem. 2 (`Welt A` vs. `Welt B_t2`)",
            "Referenz-ARR (`10 %`, $N_{\\text{test}}=7721$)",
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
            "- **Empirisch getestete Einsatzgrenzen von Uplift-Modellen (`AP 7.1` & `AP 8.2`):** "
            "Komplexe CATE-Schätzer sind **nicht** pauschal überlegen. Ihr Vorsprung verschwindet oder kehrt sich um (a) ab einem breiten Kontingent von `>= 15 %` Budget (bei `20 %` liegt `ml_risk_score` mit "
            f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean', decimals=1)} vor `dr_aipw_cate` mit "
            f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean', decimals=1)} verhinderten Abbrüchen pro `1.000`), "
            "(b) unter verdoppeltem Prüfungsrauschen (`P2_high_exam_noise` bei `10 %` Budget: `ml_risk_score` übertrifft mit "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.ml_risk_score_per_1000.mean', decimals=1)} sowohl `t_learner_cate` "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.t_learner_cate_per_1000.mean', decimals=1)} als auch `dr_aipw_cate` "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)} pro `1.000`; konsistent auf `S08_noise_double`: "
            f"{_pv(SWEEP_JSON, 'S08_noise_double.policy_t2_10pct_arr_pp.ml_risk_score', decimals=2, signed=True, suffix=' pp')} vs. "
            f"{_pv(SWEEP_JSON, 'S08_noise_double.policy_t2_10pct_arr_pp.dr_aipw_cate', decimals=2, signed=True, suffix=' pp')}), "
            "(c) bei kleiner Trainingsstichprobe (`P3_small_train_N1200`, $N_{\\text{train}} = 1.200$<!-- @prov-const: stresstest-design -->: `dr_aipw_cate` sinkt auf "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)} und verliert jeden Vorsprung gegenüber `ml_risk_score` "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.ml_risk_score_per_1000.mean', decimals=1)}) sowie "
            "(d) bei schwacher, homogenerer Wirkung ohne Selbstselektion (`P4_weak_homogeneous_rct`: Differenz `DR − 2-Var.` nur "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P4_weak_homogeneous_rct.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.mean', decimals=1, signed=True)} pro `1.000`, positiv in lediglich "
            f"{_pv(STAGE3_JSON, 'policy_stress_test_summary.P4_weak_homogeneous_rct.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.share_gt_0_pct', decimals=0, suffix=' %')} der Seeds)."
        )

    # --- 1.2 Strukturvergleich der drei Förderkanäle & Rückkopplungsschleifen ---
    channel_logic_rows = [
        [
            "**`fachlich`** (`SUP01–SUP05`: Tutorien, Brückenkurs)",
            "Überwiegend **beobachtbar**: Fehlversuche (`versuche > 0`) & Prüfungsnoten",
            "**Direkt auf Prüfungsnote** (`gewicht_support_boost`), **nur indirekt** über Noten/Fehlversuche/CP-Defizit auf Abbruch",
            "Endogene Noten-CP-Kette (`A_fach -> Note -> CP/Fails -> Dropout`)",
            "Kleine `standard`–`oracle`-Lücke; Konditionierung auf zeitgleiche Noten erzeugt Mediations-Überadjustierung",
        ],
        [
            "**`ueberfachlich`** (`SUP06–SUP08`: Lerncoaching, Zeitmanagement)",
            "Gemischt: **latente** `motivation` + beobachtbarer CP-Rückstand",
            "**Direkt auf latente `motivation`** (`support_boost_ueberfachlich_mot`) -> relativ direkt auf Abbruch",
            "**Geschlossene Rückkopplung** (`A_uebf -> motivation -> Prüfungserfolg -> motivation`)",
            "Mittlere `standard`–`oracle`-Lücke: spätere Noten tragen ein verrauschtes Teil-Proxy für `motivation`",
        ],
        [
            "**`psychosozial`** (`SUP09–SUP11`: Beratung, Mentoring)",
            "Stark **unbeobachtet**: latente `soziale_integration` (+ `motivation`)",
            "**Direkt auf `soziale_integration`** (`support_boost_psychosozial_soz`) -> direkt auf Abbruch",
            "**Keine Noten-Rückkopplung** im DGP V5.0 (nur **exogener Random Walk** `Normal(0, 0.04)`<!-- @prov-const: dgp-parameter -->)",
            "Beobachtbare Noten enthalten kaum Proxy-Signal -> Rest-Confounding in `standard`; identifizierbar über `oracle` oder Encouragement-IV (`Z -> A -> Y`)",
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
            "**GT: Kohorten-Knockout (`Welt A` vs. `C/D/E`)**",
            "Kontrafaktisch",
            _pv(gt_json, "simulator_ground_truth.knockout_rr.fachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.knockout_rr.ueberfachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.knockout_rr.psychosozial", bold=True),
            "16-Sem. Populations-Risikoverhältnis (`Offer-Knockout`)",
        ],
        [
            "**GT: Nutzer-Intervall-Hazard (`ATT-HR`)**",
            "Kontrafaktisch",
            _pv(gt_json, "simulator_ground_truth.att_knockout_hr.fachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.att_knockout_hr.ueberfachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.att_knockout_hr.psychosozial", bold=True),
            "16-Sem. kumulatives Hazard-Ratio auf Geförderten",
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
        vol_inline = (
            f" (wobei gleiche Angebotsraten bei `ueberfachlich`/`psychosozial` ein realisiertes Mengenverhältnis `I/A` von "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.ueberfachlich.ratio_I_to_A', decimals=3)} bzw. "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.psychosozial.ratio_I_to_A', decimals=3)} liefern, bei zeitintensiven `30 h`-Tutorien `fachlich` infolge der Zeitbudgetschranke jedoch "
            f"{_pv(VOL_AUDIT_JSON, 'by_channel.fachlich.ratio_I_to_A', decimals=3)}; gesamt `Welt I` "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.world_I', decimals=0, thousand_sep=False)} vs. `Welt A` "
            f"{_pv(VOL_AUDIT_JSON, 'total_participations.world_A', decimals=0, thousand_sep=False)})"
        )

    fals_iv_bullet = ""
    if STAGE3_JSON.exists() and IV_JSON.exists():
        fals_iv_bullet = (
            "- **Scharfe Null-Falsifikation (`S00_placebo_null`) & Instrumentvariablen-Brücke (`Z -> A -> Y`):** "
            "Wo die wahre Wirkung exakt null ist (`S00_placebo_null`, wahres Kohorten-RR "
            f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.true_cohort_rr.mean')}), treffen alle `oracle`-Schätzer sowie auf `fachlich` bereits die `standard`-Schätzer (`dml_robinson_bin_std`: "
            f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.fachlich.mean_est')}, 95%-KI deckt `1,0` in "
            f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.fachlich.ci95_covers_null_1_pct', decimals=0, suffix=' %')}) die scharfe Null, während auf `psychosozial` ohne `oracle` das strukturell erwartete Rest-Confounding ("
            f"{_pv(STAGE3_JSON, 'falsification_summary.S00_placebo_null.estimators.dml_robinson_bin_std.psychosozial.mean_est')}) sichtbar bleibt. "
            "Vergibt man auf `SUP10` (`psychosozial`, Sem. 1) jedoch eine zufällige Beratungseinladung $Z_i \\in \\{0, 1\\}$ (**Encouragement-IV**, `AP 7.2`), identifiziert `2SLS` **allein aus beobachtbaren Daten** den wahren Complier-LATE ("
            f"{_pv(IV_JSON, 'reference_run_N50k.ground_truth.true_late_pp', decimals=2, signed=True, suffix=' pp')}) mit "
            f"{_pv(IV_JSON, 'reference_run_N50k.estimates.twosls_adjusted.effect_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
            f"(Multi-Seed-Bias {_pv(IV_JSON, 'multiseed_ademp_R20.estimators.twosls_adjusted.bias', decimals=2, signed=True, suffix=' pp')}, "
            f"95%-Coverage {_pv(IV_JSON, 'multiseed_ademp_R20.estimators.twosls_adjusted.coverage_95_pct', decimals=1, suffix=' %')}), während naiver Vergleich ("
            f"{_pv(IV_JSON, 'reference_run_N50k.estimates.naive_unadjusted_diff.effect_pp', decimals=2, signed=True, suffix=' pp')}) und beobachtbares OLS ("
            f"{_pv(IV_JSON, 'reference_run_N50k.estimates.observational_ols_standard.effect_pp', decimals=2, signed=True, suffix=' pp')}) mangels Instrument eine konfundierte Mischpopulation aus `Always-Takers` und `Compliers` statt des reinen Complier-LATE schätzen (`exact_estimand_match = False`)."
        )

    repro_tiers = render_markdown_table(
        ["Stufe", "Befehl", "Umfang & Laufzeit (CPU)", "Erzeugtes Prüf-Artefakt"],
        [
            [
                "**1. Verträge & Quickstart**",
                "`python -m pytest tests -v`<br>`python -m deepsupport.runners.run_quickstart_demo`",
                "`N = 2.500`<!-- @prov-const: quickstart-design -->, keine Rohdaten nötig (~`3` Min.)",
                "`outputs/quickstart_demo_v5/quickstart_summary.json`",
            ],
            [
                "**2. Encouragement-IV (`AP 7.2`)**",
                "`python -m deepsupport.causal.iv_encouragement`",
                "`N = 50.000` + `R = 20` Seeds (~`3` Min. auf 5 Kernen)",
                "`outputs/iv_encouragement_v5/metrics/iv_encouragement_summary.json`",
            ],
            [
                "**3. Referenzlauf `S01_baseline`**",
                "`python -m deepsupport.runners.run_post_refactor_master_benchmark`",
                "`N = 50.000 × 10` Welten, 43 Schritte (~`2–4` Std.)",
                "`outputs/S01_baseline_v5/metrics/*.json`",
            ],
            [
                "**4. Multi-Seed, Gitter & Falsifikation**",
                "`python -m deepsupport.runners.run_multiseed_causal_validation`<br>`python -m deepsupport.runners.run_overnight_extensions_v5`",
                "`R = 50` ADEMP + `16 × 10` Gitter + `R = 20` Stresstests (~`8–14` Std.)",
                "`outputs/multiseed_v5/` · `outputs/overnight_v5_extensions/`",
            ],
        ],
        alignments=["left", "left", "left", "left"],
    )

    lines = [
        "# DeepSupport: Synthetischer Kausal-, Policy- & Survival-Benchmark für Studienunterstützung",
        "",
        "<p align=\"left\">",
        "  <a href=\"https://www.python.org/\"><img src=\"https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white\" height=\"20\" alt=\"Python 3.12\"></a>",
        "  <a href=\"https://keras.io/\"><img src=\"https://img.shields.io/badge/Keras_3-TensorFlow_2.x-FF6F00?style=flat-square&logo=tensorflow&logoColor=white\" height=\"20\" alt=\"TensorFlow / Keras 3\"></a>",
        "  <a href=\"docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md\"><img src=\"https://img.shields.io/badge/PyTorch_2.x-Survival_%26_Causal-EE4C2C?style=flat-square&logo=pytorch&logoColor=white\" height=\"20\" alt=\"PyTorch 2.x\"></a>",
        "  <a href=\"https://duckdb.org/\"><img src=\"https://img.shields.io/badge/DuckDB-In--Memory_SQL-FFF000?style=flat-square&logo=duckdb&logoColor=black\" height=\"20\" alt=\"DuckDB\"></a>",
        "  <a href=\"docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md\"><img src=\"https://img.shields.io/badge/DGP_V5.0-10_Parallel_Worlds-10B981?style=flat-square\" height=\"20\" alt=\"10 Parallel Worlds\"></a>",
        "  <a href=\"docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md\"><img src=\"https://img.shields.io/badge/Provenance-100%25_JSON_Verified-6366F1?style=flat-square\" height=\"20\" alt=\"Provenance Verified\"></a>",
        "  <a href=\"docs/EXECUTIVE_SUMMARY_EN.md\"><img src=\"https://img.shields.io/badge/Summary-English_2--Page_Brief-0EA5E9?style=flat-square\" height=\"20\" alt=\"English Executive Summary\"></a>",
        "</p>",
        "",
        "> **Drei Fragen auseinanderhalten, die in der Bildungs- und Interventionsanalytik leicht verwechselt werden:**  ",
        "> 1. **Prognose (*Risiko*):** *Wer bricht das Studium ohne Eingriff wahrscheinlich ab?*  ",
        "> 2. **Kausale Identifikation (*Wirkung*):** *Hilft ein freiwilliges Förderangebot tatsächlich – oder sehen wir in Beobachtungsdaten vor allem, wer in einer akuten Krise Hilfe sucht?*  ",
        "> 3. **Allokation (*Knappe Plätze*):** *Wem sollte man einen begrenzten Förderplatz anbieten, und unter welchen Bedingungen reicht eine transparente 2-Variablen-Regel statt komplexer Uplift-Modelle?*  ",
        ">",
        "> DeepSupport untersucht diese drei Ebenen in **zehn deterministisch synchronisierten Parallelwelten** (DGP V5.0) mit exakt bekannter kontrafaktischer Referenz ([English 2-Page Executive Summary](docs/EXECUTIVE_SUMMARY_EN.md)).",
        "",
        "> [!IMPORTANT]",
        "> **Epistemische Abgrenzung (Synthetischer Simulator vs. Hochschulrealität):** Sämtliche Zahlen in diesem Repository beschreiben Eigenschaften des synthetischen Datengenerators **DGP V5.0**. Sie erlauben **keine** empirischen Schlussfolgerungen über reale Hochschulen, sondern prüfen unter kontrollierten Bedingungen, wo Vorhersagemodelle, Beobachtungsschätzer und Vergaberegeln durch Selbstselektion, Kompositionseffekte, Prüfungsrauschen oder kleine Stichproben tragen – und wo sie versagen.",
        "",
        "### Drei direkte Lesepfade für den Einstieg",
        "1. **[Pfad 1 — Entscheidungs-Fallstudie, 3-Kanal-Rückkopplung & Kausalparadoxa](#1-entscheidungs-fallstudie-3-kanal-rueckkopplung--die-drei-kausalparadoxa):** Konkrete Vergabe von `100` Plätzen für `1.000` Studierende nach Semester 2 (inkl. Einsatzgrenzen), die unterschiedliche Rückkopplungslogik der drei Förderkanäle und drei strukturelle Paradoxa.",
        "2. **[Pfad 2 — Ohne Git-LFS auf CPU selbst ausführen (Bash & PowerShell)](#2-ohne-git-lfs-reproduzieren-quickstart-tests--4-stufen-matrix):** Editierbare Installation (`pip install -e \".[dev]\"`), Vertrags-Unit-Tests (`pytest`) und 3-Minuten-Quickstart.",
        "3. **[Pfad 3 — Methodenvergleich, Estimand-Disziplin & Engineering-Entscheidungen](#3-kernergebnisse-auf-dgp-v50-estimand-disziplin--engineering-entscheidungen):** Kompakte Einordnung von Kausalschätzern, GBDT vs. 3D-Sequenz-DL, verworfene Designpfade sowie die vollständige **[`master_synopse_v5_gesamt.md`](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md)**.",
        "",
        "---",
        "",
        "## 1. Entscheidungs-Fallstudie, 3-Kanal-Rückkopplung & die drei Kausalparadoxa",
        "",
        "Ausgangspunkt des Projekts war die Mitarbeit im Projekt **SoliD** an der **Hochschule Kaiserslautern (HSKL)** (bis Ende 2025) bei Konzeption und Durchführung eines hybriden Mathematik-Unterstützungsangebots. Weil in realen Hochschuldaten Datenschutzgrenzen eng und Selbstselektionsprozesse unbeobachtet sind, bildet DeepSupport eine identische Startkohorte (`N = 50.000`) über zehn synchronisierte Parallelwelten ab (`Welt A` bis `Welt H` + Zufalls-Kontrollwelt `Welt I` + Verzweigungswelt `Welt B_t2`). Prüfungsrauschen ist fest an `(Person, Modul, Versuch)` gebunden, sodass vergleichbare Prüfungen auch bei verändertem Studienverlauf vergleichbar bleiben.",
        "",
        "### 1.1 Konkrete Allokationsfrage: `100` Förderplätze für `1.000` aktive Studierende nach Semester 2",
        "",
        "Angenommen, nach Semester 2 stehen für genau `10 %` der noch aktiven Studierenden (`100` Plätze pro `1.000` Berechtigte) Plätze für eine weiterführende Förderung ab Semester 3 bereit (`Welt A` vs. ab Semester 3 ungeförderte Verzweigungswelt `Welt B_t2`, maximal möglicher 100%-Kohorteneffekt "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.max_possible_cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}):",
        "",
        tbl_policy_case,
        "",
        "- **Warum Risiko $\\neq$ Behandelbarkeit ist (*Lost-Causes*-Falle bei knappen Plätzen):** Bei `5 %` und `10 %` Kontingent belegt ein reines Abbruch-Risikomodell die vordersten Plätze mit stark gefährdeten Dauer-Abbrechern, deren Abbruchwahrscheinlichkeit sich kaum noch senken lässt (bei `5 %` schneidet sogar die einfache 2-Variablen-Regel besser ab als `ml_risk_score`). Uplift-Modelle (`t_learner_cate`, `dr_aipw_cate`) priorisieren hingegen Studierende an der Kippgrenze und erzielen über $R = 20$ Seeds im Mittel einen gepaarten Vorsprung von "
        f"{_pv(STAGE2_JSON, 'policy_t2_multi_budget_summary.budget_10pct.paired_deltas_per_1000.dr_aipw_minus_admin_2var.mean', decimals=1, signed=True)} verhinderten Abbrüchen pro `1.000` gegenüber der 2-Variablen-Regel.",
        *([stress_bullet] if stress_bullet else []),
        "",
        "### 1.2 Warum Kausalschätzer die drei Förderarten unterschiedlich gut erkennen: Rückkopplungsarchitektur",
        "",
        "Ein zentrales Konstruktionsmerkmal von DGP V5.0 ist, dass sich `fachlich`, `ueberfachlich` und `psychosozial` nicht bloß in ihren Effektstärken unterscheiden, sondern in ihrer **strukturellen Kopplung an beobachtbare Noten vs. latente Zustände** (vollständige mathematische Spezifikation in **[`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md)**):",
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
        "    Note -->|\"Folge\"| CP",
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
        "1. **Indikationsverzerrung vs. positiver Sortierunterschied (`Welt B -> Welt I -> Welt A`):**  ",
        "   In Beobachtungsdaten (`Welt A`) weisen Förderteilnehmer ein stark erhöhtes rohes Abbruchrisiko auf (`fachlich` rohes $\\text{RR} = $ "
        f"{_pv(gt_json, 'estimators_standard.naive_unadjusted.fachlich')}, `ueberfachlich` "
        f"{_pv(gt_json, 'estimators_standard.naive_unadjusted.ueberfachlich')}). Kontrafaktisch sinkt die Abbruchquote jedoch von "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.B', decimals=2, scale=100.0, suffix=' %')} (`Welt B`, ohne Angebot) über "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.I', decimals=2, scale=100.0, suffix=' %')} (`Welt I`, Zufallsvergabe gleicher Angebotsraten) auf "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.A', decimals=2, scale=100.0, suffix=' %')} (`Welt A`, freiwilliger Zugang; Gesamtdifferenz "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}, $\\text{{RR}} = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B', bold=True)}). Entlang dieses Vergleichspfads entfallen "
        f"{_pv(GRID_JSON, '0.arr_rct_volume_I_vs_B_pp', decimals=2, signed=True, suffix=' pp')} auf die Zufallsvergabe gleicher Angebotsraten (`Welt I` vs. `B`){vol_inline} und weitere "
        f"{_pv(GRID_JSON, '0.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} auf die zielgenauere Selbstselektion in `Welt A` gegenüber `Welt I`.",
        "2. **Verweildauer-Paradoxon — individuelle Verlängerung bei gegenläufigem Kompositionswechsel:**  ",
        "   Über alle Abbrechenden gemittelt sinkt die Studiendauer von "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_B', decimals=2, suffix=' Sem.')} (`Welt B`) auf "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_A', decimals=2, suffix=' Sem.')} (`Welt A`, Differenz "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B', decimals=2, signed=True, suffix=' Sem.')}). "
        "Bei den "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} Personen, die **in beiden Welten abbrechen**, steigt die Verweildauer jedoch um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=2, signed=True, suffix=' Sem.', bold=True)} "
        f"(positiv in {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.share_positive_prolonged_pct', decimals=1, suffix=' %')} der $R=50$ Seeds). "
        "Der Gruppenmittelwert sinkt, weil sich die Zusammensetzung des Abbrecher-Nenners in beide Richtungen verschiebt: "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0, thousand_sep=False)} Personen (*nur ohne Förderung abgebrochen*, in `Welt B` im Schnitt späte Abbrüche nach "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.mean_duration_B', decimals=2, suffix=' Sem.')}) scheiden durch Studienabschluss aus dem Abbrecher-Pool aus, während gegenläufig "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.n', decimals=0, thousand_sep=False)} Personen (*nur mit Förderung abgebrochen*, Ø "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.harmed_defiers.mean_duration_A', decimals=2, suffix=' Sem.')} in `Welt A`) durch Zeitbudget-Überlastung neu hinzukommen.",
        "",
        "---",
        "",
        "## 2. Ohne Git-LFS reproduzieren (Quickstart, Tests & 4-Stufen-Matrix)",
        "",
        "`pyproject.toml` trennt den leichtgewichtigen Tabular-/Kausal-Kern von den optionalen Deep-Learning-Abhängigkeiten (`[dl]`: Keras 3 / TensorFlow & PyTorch) sowie den Testwerkzeugen (`[dev]`): `requirements-lock.txt` dokumentiert zusätzlich die exakt gepinnte Referenzumgebung.",
        "",
        "**Linux / macOS (Bash):**",
        "```bash",
        "GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git",
        "cd DeepHSSupport",
        "python -m pip install -e \".[dev]\"        # Leichtgewichtiger Kern + pytest (oder \".[dl,dev]\" inkl. Keras & PyTorch)",
        "python -m pytest tests -v",
        "python -m deepsupport.runners.run_quickstart_demo",
        "python -m deepsupport.evaluation.provenance_auditor README.md docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md docs/EXECUTIVE_SUMMARY_EN.md --strict",
        "python -m deepsupport.evaluation.prose_auditor README.md docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md docs/EXECUTIVE_SUMMARY_EN.md --strict",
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
        "## 3. Kernergebnisse auf DGP V5.0, Estimand-Disziplin & Engineering-Entscheidungen",
        "",
        "### A. Kausale Verfahren & Trennung von Zielgrößen (`Estimands`)",
        "",
        tbl_readme_causal,
        "",
        render_manifest_footer(v5_manifest, project_root=PROJECT_ROOT),
        "",
        "- **Warum Abstand zur Referenz nicht automatisch Schätz-Bias ist (`AP 8.1`):** Ein 16-Semester-Kohorten-Risikoverhältnis, ein bedingtes 1-Semester-Hazard-Ratio (`Extended Cox`), ein Overlap-gewichteter Effekt (`Robinson-DML`) und eine hypothetische 100%-Vollteilnahme im Risikoset (`1-Schritt G-Computation`) beantworten verwandte, aber mathematisch verschiedene Fragen. So nutzt etwa in Semester 2 nur ein kleiner Teil der Kohorte freiwillig `psychosozial` ("
        f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.sem2_uptake_share_pct.mean', decimals=1, suffix=' %')}), weshalb das Angebots-ITT (`gt_step_rr` = "
        f"{_pv(MS_JSON, 'ademp_summary.gcomp_step_std.psychosozial.mean_ref')}) stark Richtung `1,00` verdünnt ist, während `Oracle G-Computation do(A=1)` ("
        f"{_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.psychosozial')}) konsistent zwischen Angebots-ITT und unverdünntem Nutzer-ATT ("
        f"{_pv(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.true_step2_treated_att_rr.mean')}) liegt. `multiseed_ademp_summary.json` weist `bias` und `coverage_95_pct` daher ausschließlich bei `exact_estimand_match = True` aus und führt Zielgrößendifferenzen separat als `reference_gap`.",
        *([fals_iv_bullet] if fals_iv_bullet else []),
        "",
        "### B. Tabular GBDT/XGBoost vs. 3D-Sequenzmodelle & gezielte Teil-Ablation (`R0–R11`)",
        "",
        "- **Tabellarische Parität vs. spezifischer Mehrwert von 3D-Sequenzen:** Auf beobachtbaren Landmark-Features ($t_0 = 2$) und auf der nächsten Einzelprüfung sind `XGBoost` und 3D-Sequenzmodelle **konkurrenzfähig auf Augenhöhe** (`Landmark XGBoost` `ROC-AUC` "
        f"{_pv(V5_M / 'landmark_xgboost_standard_flat_metrics.json', 'roc_auc')}, `BSS` "
        f"{_pv(V5_M / 'landmark_xgboost_standard_flat_metrics.json', 'brier_skill_score')}; `Next-Exam XGBoost` `Pass ROC-AUC` "
        f"{_pv(V5_M / 'next_exam_xgboost_pass_standard_prev_metrics.json', 'roc_auc')}, `Grade R²` "
        f"{_pv(V5_M / 'next_exam_xgboost_grade_standard_prev_metrics.json', 'r2')} vs. `PyTorch Next-Exam GRU` `Pass ROC-AUC` "
        f"{_pv(V5_M / 'torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json', 'roc_auc')}, `Grade R²` "
        f"{_pv(V5_M / 'torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json', 'r2')}). Einen substanziellen Vorsprung erzielen 3D-Sequenzmodelle dort, wo Einzelnoten fehlen (`gradeblind` GPA-Regression: `PyTorch Exam Transformer` $R^2 = $ "
        f"{_pv(V5_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2')} vs. statisches `XGBoost` "
        f"{_pv(V5_M / 'landmark_xgboost_regressor_gradeblind_flat_metrics.json', 'r2')}) oder verdoppeltes Prüfungsrauschen über lange Prüfungsfolgen geglättet werden muss (`S08_noise_double`: `PyTorch Exam-GRU` `ROC-AUC` "
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_gru_prev_standard.roc_auc')} vs. `Landmark XGBoost` "
        f"{_pv(CONTRAST_JSON, 'scenarios.S08_noise_double.landmark_xgboost_standard.roc_auc')}).",
        "- **Strikter Ceteris-Paribus-Frameworkvergleich (`AP 8.3`):** In der gezielten faktoriellen Teil-Ablation (`R0–R11` auf DGP V5.0, geprüft durch `tests/test_comparison_contracts.py`) stimmen Keras 3 (`R10`: `gather + post_ln + logits + adam_fix`, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R10.grade_r2_score')}, `Pass ROC-AUC` "
        f"{_pv(ABL_V5_JSON, 'R10.pass_roc_auc')}) und PyTorch 2.x (`R11`: identische 4 Faktoren, Grade $R^2 = $ "
        f"{_pv(ABL_V5_JSON, 'R11.grade_r2_score')}, `Pass ROC-AUC` "
        f"{_pv(ABL_V5_JSON, 'R11.pass_roc_auc')}) eng überein, während innerhalb von PyTorch die Normalisierungsplatzierung (`R7` `post_ln` "
        f"{_pv(ABL_V5_JSON, 'R7.grade_r2_score')} vs. `R5` `pre_ln` "
        f"{_pv(ABL_V5_JSON, 'R5.grade_r2_score')}) den Hauptunterschied erklärt.",
        "",
        "### C. Drei dokumentierte Engineering-Entscheidungen (*Was wurde verworfen und warum?*)",
        "",
        "1. **Verworfen: Unausgerichtetes 5-Fold-Pooling neuronaler Sequenz-Embeddings (`F5.1` / `F6.2`).** Separat trainierte Encoder-Folds sind bis auf orthogonale Rotationen unidentifiziert; direktes Zusammenfügen erzeugte auf OOF-Embeddings künstlich negatives $R^2$. Gelöst durch leckfreie Ridge-Procrustes-Ausrichtung aller Folds auf einen Anker-Fold (`embedding_only_64d` $R^2 = $ "
        f"{_pv(V5_M / 'landmark_representation_learning_standard_flat_metrics.json', 'paired_variants.embedding_only_64d.grad_r2')}).",
        "2. **Verworfen: Policy-Evaluation nach Semester 2 gegen die von Beginn an ungeförderte `Welt B`.** Wer erst nach Semester 2 Plätze vergibt, kann die Förderhistorie der Semester 1–2 nicht rückwirkend ungeschehen machen. Gelöst durch die Verzweigungswelt `Welt B_t2`, die bis Semester 2 exakt `Welt A` teilt.",
        "3. **Verworfen: Bewertung aller Kausalschätzer als „Bias“ gegen eine einzige Referenzskala.** Unterschiedliche Zeithorizonte und Zielpopulationen erzeugten scheinbare `0 %`-Intervallabdeckungen trotz korrekter Standardfehler (`ModSE` $\\approx$ `EmpSE`). Gelöst durch explizite `estimand_card`-Verträge (`reference_gap` vs. `bias`) plus scharfe Null- (`S00`) und IV-Designs (`Z -> A -> Y`), in denen Zielgröße und Referenz exakt übereinstimmen.",
        "",
        "---",
        "",
        "## 4. Paket-Architektur & Zentrale Dokumentations-Gateways",
        "",
        "| Bereich | Pfad | Inhalt |",
        "| :--- | :--- | :--- |",
        "| **Master-Synopse V5.0** | [`docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Vollständiger Referenzbericht (10 Welten, $R=50$ ADEMP, Falsifikation, IV, Policy-Stresstest, GBDT vs. DL, `R0–R11`, 16 Szenarien) |",
        "| **Executive Summary (EN)** | [`docs/EXECUTIVE_SUMMARY_EN.md`](docs/EXECUTIVE_SUMMARY_EN.md) | Zweiseitige englischsprachige Kurzfassung der Methodik, Befunde und Einsatzgrenzen (`@prov`-verifiziert) |",
        "| **3-Kanal-Kausalarchitektur** | [`docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](docs/04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) | Mathematische Spezifikation, DAG und Rückkopplungslogik von `fachlich`, `ueberfachlich` und `psychosozial` |",
        "| **Provenienz-Berichtsheft** | [`docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md`](docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Systematisches Prüfprotokoll von `provenance_auditor.py` & `prose_auditor.py` (inkl. Peer-Review-Korrekturen) |",
        "| **Versionsvergleich V4.1 vs. V5.0** | [`docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md`](docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md) | Bereinigter Vergleich zwischen DGP V4.1 und DGP V5.0 inkl. `BSS` |",
        "| **Python-Paket & Tests** | [`src/deepsupport/`](src/deepsupport/) · [`tests/`](tests/) · [`docs/README.md`](docs/README.md) | Modulares Paket (`simulation`, `data_engine`, `models`, `causal`, `evaluation`, `runners`), Vertrags-Tests & Gesamtindex |",
        "",
        "---",
        "",
        "## 5. Autorschaft & KI-Transparenz",
        "",
        "Dieses Projekt wurde von **Wilfried Keller** konzipiert, methodisch gesteuert und iterativ weiterentwickelt. Die technische Umsetzung, das Refactoring, die Benchmark-Orchestrierung und die formale Qualitätssicherung erfolgten in transparent dokumentierter Paarprogrammierung mit generativen KI-Systemen (Antigravity IDE, Claude Opus/Sonnet, Gemini); sämtliche Entwicklungs- und Prüfprotokolle sind in [`docs/07_conversation_logs/`](docs/07_conversation_logs/) und [`docs/08_project_evolution/DeepSupport_Projektentwicklung.md`](docs/08_project_evolution/DeepSupport_Projektentwicklung.md) archiviert.[^1]",
        "",
        "[^1]: **Abgrenzung von Metrik-Logging (Zero-Imputation) und Noten-Vorverarbeitung:** Nicht definierte Evaluationskennzahlen (etwa `c_index` bei reinen Klassifikatoren oder `effective_nnt` bei $\\text{ATT} \\le 0$) werden in [`metrics_logger.py`](src/deepsupport/evaluation/metrics_logger.py) strikt als `null` protokolliert. Auf Feature-Ebene erhalten nicht bestandene Einzelprüfungen die Prüfungsnote `5.0`, während die Abschlussnoten-Regression einer zweistufigen Hurdle-Architektur folgt (`graduates_only=True` für Stufe 2).",
        "",
    ]

    out_readme = PROJECT_ROOT / "README.md"
    out_readme.write_text("\n".join(lines), encoding="utf-8")
    return out_readme


# =============================================================================
# 4. Zweiseitige englische Kurzfassung (`docs/EXECUTIVE_SUMMARY_EN.md`, AP 7.4)
# =============================================================================

def render_executive_summary_en() -> Path:
    gt_json = V5_M / "causal_ground_truth_benchmark.json"

    pol_en_rows = [
        [
            "Random allocation (lottery)",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.random_lottery.mean", decimals=1),
            "Uninformed baseline",
        ],
        [
            "2-variable administrative rule (failed attempts + credit backlog)",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.admin_rule_2var.mean", decimals=1),
            "Outperforms pure risk score at `5%` budget; matches Uplift under weak homogeneous RCT (`P4`)",
        ],
        [
            "Pure ML dropout risk (`ml_risk_score`)",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.ml_risk_score.mean", decimals=1, bold=True),
            "Targets non-responsive *always-dropouts* at `5–10%`; leads at `>= 15%`",
        ],
        [
            "**T-Learner Uplift (`t_learner_cate`)**",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1, bold=True),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.t_learner_cate.mean", decimals=1),
            "Highest gain under scarce rationing (`5–10%` capacity)",
        ],
        [
            "**5-Fold Doubly-Robust Uplift (`dr_aipw_cate`)**",
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_5pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_10pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1, bold=True),
            _pv_en(STAGE2_JSON, "policy_t2_multi_budget_summary.budget_20pct.strategies_prevented_per_1000.dr_aipw_cate.mean", decimals=1),
            "Strong at `10%` baseline; high IPW variance when `N_train = 1,200`",
        ],
    ]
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
        stress_en_note = (
            "- **Falsification & Instrumental-Variable Identification (`AP 7.1` & `AP 7.2`):** "
            "In the sharp-null placebo world `S00_placebo_null` (true cohort risk ratio "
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
        "> **Synthetic Simulator Scope & Machine-Verified Provenance:** All quantitative results in this summary describe the **synthetic student trajectory generator DeepSupport (DGP V5.0)**. They do not constitute empirical findings about real universities; instead, they benchmark where predictive models, observational causal estimators, and resource allocation policies succeed or fail under controlled self-selection, latent confounding, and capacity constraints. Every empirical figure carries a machine-checked `<!-- @prov: ... -->` tag verified against committed JSON artifacts.",
        "",
        "---",
        "",
        "## 1. Core Research Problem & 10-World Synchronization",
        "",
        "Administrative higher-education data routinely conflate three distinct questions: **(1) Risk prediction** (*Who is likely to drop out?*), **(2) Causal identification** (*Does voluntary support reduce dropout despite crisis-driven self-selection?*), and **(3) Scarce resource allocation** (*Who benefits from a rationed support slot after Semester 2?*). DeepSupport propagates identical synthetic cohorts (`N = 50,000` in the reference run; `16 scenarios x 10 worlds = 8,000,000` trajectories plus `R = 50` multi-seed replications) across ten synchronized counterfactual worlds (`World A` voluntary full support, `World B` zero support, `World I` randomized offer-rate volume control, `World B_t2` reactive branch freezing support after Semester 2, and channel knockouts/isolations `C–H`). Exam noise is keyed deterministically to `(student, module, attempt)` so comparable exams experience identical stochastic shocks across diverging counterfactual histories.",
        "",
        "**Three Asymmetric Support Channels ([`dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md)):**",
        "- **`fachlich` (Academic tutoring):** Triggered by observable exam failures/grades; acts directly on exam grades and only indirectly on dropout via credit backlog and repeat attempts.",
        "- **`ueberfachlich` (Study skills coaching):** Triggered by latent `motivation` and credit backlog; boosts `motivation` directly and enters an endogenous grade-motivation feedback loop.",
        "- **`psychosozial` (Psychosocial counseling):** Triggered by latent `soziale_integration`, which acts directly on dropout but receives **no feedback from exam grades** (pure exogenous random walk between sessions), leaving minimal proxy signal in observable transcripts (`standard`).",
        "",
        "---",
        "",
        "## 2. Three Structural Findings & Policy Allocation Boundaries",
        "",
        "1. **Indication Bias vs. Positive Self-Selection Sorting (`World B -> World I -> World A`):** Naive observational comparisons in `World A` suggest severe apparent harm from support (`fachlich` raw risk ratio "
        f"{_pv_en(gt_json, 'estimators_standard.naive_unadjusted.fachlich')}, `ueberfachlich` "
        f"{_pv_en(gt_json, 'estimators_standard.naive_unadjusted.ueberfachlich')}). Counterfactually, dropout falls from "
        f"{_pv_en(gt_json, 'simulator_ground_truth.dropout_rates.B', decimals=2, scale=100.0, suffix=' %')} (`World B`) to "
        f"{_pv_en(gt_json, 'simulator_ground_truth.dropout_rates.I', decimals=2, scale=100.0, suffix=' %')} (`World I`, randomized offer rates) and "
        f"{_pv_en(gt_json, 'simulator_ground_truth.dropout_rates.A', decimals=2, scale=100.0, suffix=' %')} (`World A`, total reduction "
        f"{_pv_en(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}): "
        f"{_pv_en(GRID_JSON, '0.arr_rct_volume_I_vs_B_pp', decimals=2, signed=True, suffix=' pp')} stem from randomized offer rates (`World I` vs. `B`; realized participation ratio `I/A` = {_pv_en(VOL_AUDIT_JSON, 'total_participations.ratio_I_to_A', decimals=4)} overall, {_pv_en(VOL_AUDIT_JSON, 'by_channel.psychosozial.ratio_I_to_A', decimals=3)} on `psychosozial`, and {_pv_en(VOL_AUDIT_JSON, 'by_channel.fachlich.ratio_I_to_A', decimals=3)} on time-intensive `30h` `fachlich` tutoring) and an additional "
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
        "3. **Allocating Scarce Slots after Semester 2 (`World A` vs. Branched `World B_t2`) — When Uplift Helps and When It Fails:**",
        "",
        tbl_pol_en,
        "",
        *([f"- **Noise, Small-Sample & Homogeneity Failure Boundaries (`P2`–`P4`):** Under doubled exam noise (`P2_high_exam_noise` at `10%` budget), single-model `ml_risk_score` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.ml_risk_score_per_1000.mean', decimals=1)} prevented per `1,000`) outperforms `dr_aipw_cate` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P2_high_exam_noise.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)}); when training size drops to $N_{{\\text{{train}}}} = 1,200$<!-- @prov-const: stresstest-design --> (`P3_small_train_N1200`), IPW variance reduces `dr_aipw_cate` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.dr_aipw_cate_per_1000.mean', decimals=1)}) to parity with `ml_risk_score` ({_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P3_small_train_N1200.budget_10pct.ml_risk_score_per_1000.mean', decimals=1)}); and under weak homogeneous RCT effects (`P4_weak_homogeneous_rct`), `dr_aipw_cate` offers no reliable gain over the 2-variable rule (`delta` = {_pv_en(STAGE3_JSON, 'policy_stress_test_summary.P4_weak_homogeneous_rct.budget_10pct.delta_dr_aipw_minus_admin_2var_per_1000.mean', decimals=1, signed=True)} per `1,000`)."] if STAGE3_JSON.exists() else []),
        "",
        "---",
        "",
        "## 3. Estimand Discipline, Falsification & Predictive Parity",
        "",
        "- **Separating Estimand Differences from Estimation Bias (`AP 8.1`):** Long-horizon cohort risk ratios, conditional 1-step hazard ratios (`Extended Cox`), overlap-weighted partial-linear effects (`Robinson-DML`), and universal `do(A=1)` 1-step standardization (`G-Computation`) target distinct estimands. For example, voluntary Semester-2 `psychosozial` uptake is only "
        f"{_pv_en(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.sem2_uptake_share_pct.mean', decimals=1, suffix=' %')}, diluting the offer-availability ITT (`gt_step_rr` = "
        f"{_pv_en(MS_JSON, 'ademp_summary.gcomp_step_std.psychosozial.mean_ref')}) relative to `Oracle G-Computation do(A=1)` ("
        f"{_pv_en(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.psychosozial')}) and the true treated effect (`Treated-ATT` = "
        f"{_pv_en(STAGE2_JSON, 'gcomp_estimand_resolution_summary.psychosozial.true_step2_treated_att_rr.mean')}). All ADEMP artifacts report `bias` and `coverage_95_pct` exclusively when `exact_estimand_match = True`, recording cross-estimand distances as `reference_gap`.",
        *([stress_en_note] if stress_en_note else []),
        "- **Tabular GBDTs vs. 3D Sequence Models & Ceteris-Paribus Framework Parity (`AP 8.3`):** On standard tabular landmarks ($t_0 = 2$) and next-exam prediction, `XGBoost` and 3D sequence models perform comparably (`Next-Exam XGBoost` `Pass ROC-AUC` "
        f"{_pv_en(V5_M / 'next_exam_xgboost_pass_standard_prev_metrics.json', 'roc_auc')}, `Grade R²` "
        f"{_pv_en(V5_M / 'next_exam_xgboost_grade_standard_prev_metrics.json', 'r2')} vs. `PyTorch Next-Exam GRU` "
        f"{_pv_en(V5_M / 'torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json', 'roc_auc')} and "
        f"{_pv_en(V5_M / 'torch_autoregressive_next_exam_gru_grade_standard_flat_metrics.json', 'r2')}). 3D sequence models provide a clear gain when grades are withheld (`gradeblind` GPA $R^2$: `PyTorch Exam Transformer` "
        f"{_pv_en(V5_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2')} vs. `XGBoost` "
        f"{_pv_en(V5_M / 'landmark_xgboost_regressor_gradeblind_flat_metrics.json', 'r2')}) or under doubled exam noise (`S08_noise_double`: `PyTorch Exam-GRU` `ROC-AUC` "
        f"{_pv_en(CONTRAST_JSON, 'scenarios.S08_noise_double.torch_exam_gru_prev_standard.roc_auc')} vs. `Landmark XGBoost` "
        f"{_pv_en(CONTRAST_JSON, 'scenarios.S08_noise_double.landmark_xgboost_standard.roc_auc')}). Under strict 4-factor ceteris-paribus matching (`gather + post_ln + logits + adam_fix`), Keras 3 (`R10` Grade $R^2$ = "
        f"{_pv_en(ABL_V5_JSON, 'R10.grade_r2_score')}) and PyTorch 2.x (`R11` Grade $R^2$ = "
        f"{_pv_en(ABL_V5_JSON, 'R11.grade_r2_score')}) agree closely.",
        "",
        "---",
        "",
        "## Verwandte Dokumente",
        "",
        "| Document | Scope | Link |",
        "| :--- | :--- | :--- |",
        "| Project Overview & Quickstart (DE) | Decision case study, 3-channel logic, Bash/PowerShell reproduction | [`../README.md`](../README.md) |",
        "| Master Synopsis DGP V5.0 (DE) | Full empirical tables across 10 worlds, $R=50$ ADEMP, IV, stress tests | [`03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`](03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) |",
        "| DGP V5.0 Causal & Feedback Architecture (DE) | Structural equations and feedback loops of the three support channels | [`04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md`](04_causal_and_simulation/dgp_v5_kausalarchitektur_und_support_rueckkopplung.md) |",
        "| Provenance & Prose Audit Ledger (DE) | Machine-verified audit history (`0` open findings) | [`03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md`](03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) |",
        "",
    ]

    out_en = PROJECT_ROOT / "docs" / "EXECUTIVE_SUMMARY_EN.md"
    out_en.write_text("\n".join(lines), encoding="utf-8")
    return out_en


def main() -> None:
    write_run_manifest(
        V5_OUT,
        run_id="master_benchmark_S01_baseline_v5_and_grid16",
        dgp_version=str(CONFIG.get("dgp_version", "5.0")),
        config=CONFIG,
        population_seed=99999,
        split_seed=42,
        n_students=50000,
        data_dir="data_v5_grid/S01_baseline",
        project_root=PROJECT_ROOT,
        extra={"master_benchmark_steps_passed": 43, "grid_scenarios": 16, "worlds_per_scenario": 10},
    )
    p1 = render_master_synopse_v5()
    p2 = render_v41_vs_v50_comparison()
    p3 = render_readme()
    p4 = render_executive_summary_en()
    print(f"[OK] Gerendert:\n  1. {p1}\n  2. {p2}\n  3. {p3}\n  4. {p4}")


if __name__ == "__main__":
    main()
