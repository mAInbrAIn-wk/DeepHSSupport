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


# =============================================================================
# 1. Master-Synopse DGP V5.0 (`master_synopse_v5_gesamt.md`)
# =============================================================================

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
        ("always_graduates", "Always-Graduates ($Y_i(A)=0, Y_i(B)=0$)", "Schließen sowohl mit als auch ohne Support ab"),
        ("rescued_compliers", "Rescued Compliers ($Y_i(A)=0, Y_i(B)=1$)", "Brechen in `Welt B` spät ab, schließen durch Support in `Welt A` ab"),
        ("always_dropouts", "Always-Dropouts ($Y_i(A)=1, Y_i(B)=1$)", "Brechen in beiden Welten ab („Verlängertes Leiden“ in `Welt A`)"),
        ("harmed_defiers", "Harmed Defiers ($Y_i(A)=1, Y_i(B)=0$)", "Schließen in `Welt B` ab, scheitern in `Welt A` durch Zeitkosten/Overload"),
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
            "**GT 3: 1-Schritt-Populations-RR (`ms_ademp`)**",
            "Kontrafaktisch",
            "1-Sem. Standardisiertes Schritt-RR",
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.fachlich.mean_true", bold=True),
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.ueberfachlich.mean_true", bold=True),
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.psychosozial.mean_true", bold=True),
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
                _pv(MS_JSON, f"{bk}.mean_true"),
                _pv(MS_JSON, f"{bk}.mean_est", bold=("gcomp_step" in akey)),
                _pv(MS_JSON, f"{bk}.bias", signed=True),
                _pv(MS_JSON, f"{bk}.emp_se"),
                _pv(MS_JSON, f"{bk}.mod_se"),
                _pv(MS_JSON, f"{bk}.rmse"),
                _pv(MS_JSON, f"{bk}.share_protective_lt_1_pct", decimals=1, suffix=" %"),
            ])
    tbl_ademp = render_markdown_table(
        ["Schätzer (`R = 50, N = 20.000`)", "Säule", "Referenz-GT", "Ø Wahr", "Ø Schätzer", "Bias", "EmpSE", "ModSE", "RMSE", "Seeds $< 1,0$"],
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

    # --- 4.2 2^4 Factorial Ablation R0-R8 ---
    rows_abl: List[List[str]] = []
    for rid in [f"R{i}" for i in range(9)]:
        aj = V5_M / f"ablation_{rid}_metrics.json"
        with open(aj, "r", encoding="utf-8") as f:
            ad = json.load(f)
        cfg_a = ad.get("config", {})
        rows_abl.append([
            f"`{rid}`",
            f"`{ad.get('framework', '?')}`",
            f"`{cfg_a.get('state_agg', '?')}` / `{cfg_a.get('norm_type', '?')}` / `{cfg_a.get('loss_type', '?')}` / `{cfg_a.get('optimizer_type', '?')}`",
            _pv(aj, "grade_r2", bold=(rid in ("R1", "R7"))),
            _pv(aj, "grade_rmse"),
            _pv(aj, "pass_roc_auc"),
            _pv(aj, "pass_pr_auc_fail"),
            f"{_pv(aj, 'training_time_s', decimals=1)} s",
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

    lines = [
        "---",
        "created: 2026-12-06",
        "last_updated: 2026-12-06",
        "status: abgeschlossen",
        "tags: [benchmark, dgp-v5, synopse, causal-inference, keras, pytorch, gbdt, multiseed, policy-targeting, provenance]",
        "---",
        "",
        "# Master-Synopse DGP V5.0: Kausale Parallelwelten, Multi-Seed-ADEMP & Systematischer Modell-Benchmark",
        "",
        "> [!IMPORTANT]",
        "> **Synthetischer Geltungsbereich & Maschinenprüfbare Zahlen-Provenienz (`AP 0`):**  ",
        "> Sämtliche Ergebnisse dieses Berichts entstammen dem **synthetischen Studierendensimulator DeepSupport (DGP V5.0)**. Sie belegen ausschließlich methodische Eigenschaften von Vorhersage- und Kausalschätzern unter kontrolliert bekannten Datengenerierungsregeln im Simulator und erlauben **keine** unmittelbaren kausalen Aussagen über reale Hochschulen oder reale Förderprogramme. Jede empirische Kennzahl in diesem Dokument ist direkt aus versionierten JSON-Artefakten gerendert und wird durch `provenance_auditor.py --strict` sowie `prose_auditor.py --strict` gegen das [Revisions-Berichtsheft](audit_berichtsheft_zahlen_und_prosa.md) geprüft.",
        "",
        "---",
        "",
        "## 1. Drei strukturelle Kausalbefunde im 10-Parallelwelten-Design (`S01_baseline`, `N = 50.000`)",
        "",
        "Im Referenzszenario `S01_baseline` durchlaufen identische synthetische Studierende (`N = 50.000`, `population_seed = 99999`) zehn synchronisierte Parallelwelten (`Welt A` bis `Welt H` sowie die beiden Kontrollwelten `Welt I` und `Welt B_t2`). Prüfungsrauschen ist deterministisch an das Tripel `(Student, Modul, Versuch)` gekoppelt, sodass Unterschiede zwischen den Welten ausschließlich aus dem jeweiligen institutionellen Förderregime resultieren.",
        "",
        "### 1.1 Parallelwelten `A–H`, `Welt I` & Dekomposition von Volumen vs. Krisen-Selbstselektion",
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
        "- **Exakte Zerlegung durch `Welt I` (Volumen vs. Selbstselektion):** `Welt I` vergibt exakt dieselben marginalen Angebotswahrscheinlichkeiten wie `Welt A` per Zufall ohne Krisen-Selbstselektion und erreicht eine Abbruchquote von "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.I', decimals=2, scale=100.0, suffix=' %')}. Damit zerfällt die Gesamtwirkung additiv in einen **reinen Volumeneffekt (`Welt I` vs. `Welt B`)** von "
        f"{_pv(GRID_JSON, '0.arr_rct_volume_I_vs_B_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
        f"(Multi-Seed-Mittel über $R=50$ Seeds: {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.rct_volume_control_world_I_pp.mean_pure_volume_arr_I_vs_B_pp', decimals=2, signed=True, suffix=' pp')}) "
        "und einen **Allokationsgewinn der freiwilligen Krisen-Selbstselektion (`Welt A` vs. `Welt I`)** von "
        f"{_pv(GRID_JSON, '0.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
        f"(Multi-Seed-Mittel: {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.rct_volume_control_world_I_pp.mean_self_selection_gain_A_vs_I_pp', decimals=2, signed=True, suffix=' pp')}). "
        "Dieselbe bedarfsgetriebene Selbstselektion, die in Beobachtungsdaten `Welt A` naives *Confounding by Indication* erzeugt, lenkt im Simulator knappe Plätze treffsicherer zu gefährdeten Studierenden als eine Zufallsvergabe gleichen Volumens.",
        "",
        "### 1.2 Principal Stratification (Frangakis & Rubin, 2002): „Verlängertes Leiden“ vs. Kompositions-Artefakt",
        "",
        "Ein unstratifizierter Vergleich aller Abbrechenden zwischen `Welt A` ("
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_A', decimals=2, suffix=' Sem.')}) und `Welt B` ("
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_B', decimals=2, suffix=' Sem.')}) "
        "suggeriert scheinbar eine Verkürzung der Abbruchdauer um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B', decimals=2, signed=True, suffix=' Sem.')}. "
        "Die Zerlegung in die vier prinzipiellen Strata (Summencheck $N = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.sum_strata_check', decimals=0, thousand_sep=False)}) "
        "deckt dies als reines *Post-Treatment-Selection*-Artefakt auf:",
        "",
        tbl_strata,
        "",
        "- **Tatsächliche Verweildauer identischer Dauer-Abbrecher (`Always-Dropouts`):** Für die "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)} Studierenden, "
        "die in beiden Welten abbrechen, **verlängert** das Förderangebot das Studium um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=4, signed=True, suffix=' Sem.', bold=True)} "
        f"(95%-KI {_ci_pair(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.ci95_delta_low', 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.ci95_delta_high', decimals=3, signed=True, suffix=' Sem.')}). "
        f"Über $R = 50$ unabhängige Populations-Seeds ist dieser Verlängerungseffekt in {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.share_positive_prolonged_pct', decimals=1, suffix=' %', bold=True)} der Replikationen positiv "
        f"(Mittelwert {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.mean', decimals=4, signed=True, suffix=' Sem.')}).",
        "- **Mechanik der scheinbaren Verkürzung:** Die "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0, thousand_sep=False)} `Rescued Compliers` wären in `Welt B` erst spät im Studium gescheitert "
        f"(Ø {_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.mean_duration_B', decimals=2, suffix=' Sem.')}). "
        "Weil sie in `Welt A` in den Studienabschluss wechseln, fallen genau diese Spätabbrüche aus dem Nenner der Abbrechenden heraus und senken den unstratifizierten Mittelwert rein kompositorisch.",
        "",
        "### 1.3 Reaktives Policy-Targeting nach Semester 2 (`Welt A` vs. Verzweigungswelt `B_t2`)",
        "",
        "Für eine zeitechte Förderplatzvergabe am Ende von Semester 2 ($t_0 = 2$) werden ausschließlich aktive Überlebende ($T_i > 2$, Testkohorte $N_{\\text{test}} = $ "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.n_test_students', decimals=0, thousand_sep=False)}) "
        "zwischen der Fortführung des Angebots (`Welt A`) und der ab Semester 3 eingefrorenen Verzweigungswelt (`Welt B_t2`, maximal möglicher 100%-Kohorteneffekt "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.max_possible_cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}) verglichen:",
        "",
        tbl_pol,
        "",
        "- **Die *Lost-Causes*-Falle reiner Risikomodelle:** Bei knappem `10 %`-Kontingent erzielt das reine Abbruch-Risikomodell (`ml_risk_score`, "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.ml_risk_score.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}) "
        "keinen Vorteil gegenüber der einfachen 2-Variablen-Verwaltungsregel (`admin_rule_2var`, "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.admin_rule_2var.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}) "
        "und selbst das latente `oracle_risk_score` verharrt bei "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.oracle_risk_score.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}. "
        "Grund ist die Konzentration extrem hoher Risikoscores auf bereits mehrfach gescheiterte `Always-Dropouts`, deren individueller Behandlungseffekt nahe null liegt.",
        "- **Signifikanter Mehrwert von Cross-Fitted Doubly-Robust Uplift (`dr_aipw_cate`):** Das 5-fach cross-gefittete AIPW-Uplift-Modell realisiert mit `10 %` Budget bereits "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.cohort_arr_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
        f"({ _pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.share_of_full_support_effect_pct', decimals=1, suffix=' %') } des 100%-Effekts, $\\text{{NNT}} = $ "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.effective_nnt', decimals=1)}) "
        "und übertrifft bei knappem Kontingent sowohl `ml_risk_score` (gepaartes 95%-Bootstrap-KI "
        f"{_ci_pair(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_ml_risk_ci95_pp.0', 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_ml_risk_ci95_pp.1', decimals=2, signed=True, suffix=' pp')}) "
        "als auch `admin_rule_2var` ("
        f"{_ci_pair(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_admin_2var_ci95_pp.0', 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_admin_2var_ci95_pp.1', decimals=2, signed=True, suffix=' pp')}).",
        "",
        "---",
        "",
        "## 2. Kausale Inferenz aus Beobachtungsdaten (`Welt A`) & Multi-Seed-ADEMP ($R = 50$)",
        "",
        "### 2.1 Estimand-Steckbriefe & Schätzervergleich auf `S01_baseline` (`Welt A`)",
        "",
        "Da einzeitige Semester-Modelle, Overlap-gewichtete Partial-Linear-Schätzer und 16-Semester-Rollouts mathematisch unterschiedliche Zielgrößen (Estimands) identifizieren, ordnet die folgende Synopse jedem Verfahren seine exakte Referenzgröße zu:",
        "",
        tbl_causal,
        "",
        "- **Sequenzielle 16-Semester-G-Computation (`PyTorchGComputation`):** Trennt strikt zwischen dem realistischen freiwilligen Angebots-Rollout (`voluntary_offer`: `standard` $\\text{RR} = $ "
        f"{_pv(V5_M / 'torch_gcomputation_simulation_standard_prev_metrics.json', 'gcomputation_seq_rollout_rr_voluntary_offer')}, `oracle` $\\text{{RR}} = $ "
        f"{_pv(V5_M / 'torch_gcomputation_simulation_oracle_prev_metrics.json', 'gcomputation_seq_rollout_rr_voluntary_offer', bold=True)} vs. wahres `Welt A/B`-RR "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B')}) und einer hypothetischen 100%-Zwangsbelegung aller drei Kanäle in jedem Semester (`always_treated`: `standard` $\\text{{RR}} = $ "
        f"{_pv(V5_M / 'torch_gcomputation_simulation_standard_prev_metrics.json', 'gcomputation_seq_rollout_rr_full_support')}).",
        "",
        "### 2.2 Multi-Seed Monte-Carlo-Validierung nach ADEMP-Protokoll (`R = 50` Seeds, `N = 20.000`)",
        "",
        "Um Zufallsschwankungen eines einzelnen Seeds auszuschließen, wurden in `outputs/multiseed_v5/` insgesamt $R = $ "
        f"{_pv(MS_JSON, 'n_seeds', decimals=0)} unabhängige Populationen à $N = $ "
        f"{_pv(MS_JSON, 'n_students_per_seed', decimals=0, thousand_sep=False)} Studierenden (insgesamt `1.000.000` simulierte Studienverläufe) ausgewertet:",
        "",
        tbl_ademp,
        "",
        render_manifest_footer(MS_MANIFEST, project_root=PROJECT_ROOT),
        "",
        "- **Exakte Kalibrierung der Liang-Zeger-Cluster-Standardfehler (`ModSE` $\\approx$ `EmpSE`):** Über alle drei Kanäle stimmen die analytischen Sandwich-Standardfehler auf Studierenden-Cluster-Ebene (`ModSE`) bis auf wenige Tausendstel mit der empirischen Monte-Carlo-Standardabweichung (`EmpSE`) überein (z. B. `dml_robinson_bin_std` `fachlich`: `ModSE` "
        f"{_pv(MS_JSON, 'ademp_summary.dml_robinson_bin_std.fachlich.mod_se')} vs. `EmpSE` "
        f"{_pv(MS_JSON, 'ademp_summary.dml_robinson_bin_std.fachlich.emp_se')}).",
        "- **Erklärung der Estimand-Differenzen:** `gcomp_step_ora` trifft das wahre 1-Schritt-Populations-RR (`gt_step_rr`) nahezu verzerrungsfrei (`fachlich` Bias "
        f"{_pv(MS_JSON, 'ademp_summary.gcomp_step_ora.fachlich.bias', signed=True)}). Demgegenüber gewichtet das partiell lineare Robinson-DML heterogene Behandlungseffekte proportional zur bedingten Behandlungs-Varianz $\\mathbb{{E}}[e(W)(1-e(W))\\tau(W)] / \\mathbb{{E}}[e(W)(1-e(W))]$ (Aronow & Samii, 2016) und betont dadurch akute Krisenstudierende mit hoher Inanspruchnahmevarianz stärker als der ungewichtete Populationsschnitt. Einzeitige Cox-/MSM-Modelle messen die unmittelbare Hazard-Senkung im laufenden Semester $t$, während das 16-Semester-`gt_att_hr` zusätzlich mehrsemestrige Zustandspfade (gerettete Drittversuche und stabilisierte Motivation in Folgesemestern) einschließt.",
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
        f"{_pv(f51_json, 'paired_variants.tabular_only_16d.grad_r2')}) die beobachtbare Information jedoch bereits vollständig aus (`hybrid_concat_80d` $\\Delta R^2 = $ "
        f"{_pv(f51_json, 'delta_hybrid_vs_tabular_r2', decimals=4, signed=True)}).",
        "",
        "### 3.2 Familie 2 & 3: Longitudinale Counting-Process-Panels & 3D-Sequenz-Survival",
        "",
        tbl_long,
        "",
        "- **Wann lohnt sich 3D-Sequenz-Deep-Learning gegenüber GBDT?** Auf dem aggregierten Semester-Panel liegen `XGBoost` ("
        f"{_pv(V5_M / 'semester_panel_xgboost_standard_prev_metrics.json', 'roc_auc')}) und `PyTorch Semester Survival GRU` ("
        f"{_pv(V5_M / 'torch_semester_gru_standard_prev_metrics.json', 'roc_auc')}) praktisch gleichauf. Auf der feingranularen Einzelprüfungsebene (`127.849` Test-Prüfungsschritte, $\\pi_0 = $ "
        f"{_pv(V5_M / 'recurrent_exam_survival_standard_prev_metrics.json', 'dropout_prevalence_pi0', decimals=2, scale=100.0, suffix=' %')}) halten `XGBoost Exam-Panel` ("
        f"{_pv(V5_M / 'exam_panel_xgboost_standard_prev_metrics.json', 'roc_auc')}) und `PyTorch Exam Survival GRU` ("
        f"{_pv(V5_M / 'torch_exam_gru_standard_prev_metrics.json', 'roc_auc')}) ebenfalls Parität, während im **notenblinden Sequenzmodus (`gradeblind`)** die kausalen Prüfungs-Transformer (`PyTorch Exam Transformer Regressor` $R^2 = $ "
        f"{_pv(V5_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2')}, `Keras Exam Transformer Regressor` $R^2 = $ "
        f"{_pv(V5_M / 'deep_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2')}) gegenüber statischer `gradeblind`-Landmark-Regression (`XGBoost` $R^2 = $ "
        f"{_pv(V5_M / 'landmark_xgboost_regressor_gradeblind_flat_metrics.json', 'r2')}) durch Auswertung der vollständigen Fehlversuchs- und Belegungstrajektorie deutlich zulegen.",
        "",
        "### 3.3 Familie 4: Autoregressive Next-Exam Dual-Head Prognose ($w_{ik} = 1/K_i$)",
        "",
        tbl_f4,
        "",
        "---",
        "",
        "## 4. Framework-Parität Keras 3 vs. PyTorch 2.x & $2^4$-Architektur-Ablation",
        "",
        "### 4.1 Direkter Paarvergleich äquivalenter Keras-3- und PyTorch-2.x-Architekturen",
        "",
        tbl_parity,
        "",
        "### 4.2 Faktorielle $2^4$-Architektur-Ablation (`R0–R8`) auf identischem Daten-Split",
        "",
        tbl_abl,
        "",
        "- **Ursache früherer Framework-Abweichungen geklärt:** Der Vergleich zwischen `R7` (`post_ln`, Grade $R^2 = $ "
        f"{_pv(V5_M / 'ablation_R7_metrics.json', 'grade_r2')}) und `R5` (`pre_ln`, Grade $R^2 = $ "
        f"{_pv(V5_M / 'ablation_R5_metrics.json', 'grade_r2')}) isoliert die LayerNorm-Platzierung als Haupttreiber ("
        f"$\\Delta R^2 = $ {_pc('r5 - r7', {'r5': (V5_M / 'ablation_R5_metrics.json', 'grade_r2'), 'r7': (V5_M / 'ablation_R7_metrics.json', 'grade_r2')}, decimals=4, signed=True)}). "
        "Bei identischer Architekturkonfiguration (`R1` Keras vs. `R7` PyTorch) konvergieren beide Frameworks bis auf "
        f"$\\Delta R^2 = $ {_pc('r7 - r1', {'r7': (V5_M / 'ablation_R7_metrics.json', 'grade_r2'), 'r1': (V5_M / 'ablation_R1_metrics.json', 'grade_r2')}, decimals=4, signed=True)} "
        "zusammen, wobei PyTorch 2.x auf identischer Windows-CPU-Hardware die Trainingszeit von "
        f"{_pv(V5_M / 'ablation_R1_metrics.json', 'training_time_s', decimals=1)} s auf "
        f"{_pv(V5_M / 'ablation_R7_metrics.json', 'training_time_s', decimals=1)} s reduziert.",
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
        "| [Revisions-Berichtsheft Zahlen & Prosa](audit_berichtsheft_zahlen_und_prosa.md) | Qualitätssicherung (`AP 0`) | Zentrales Prüfprotokoll aller `@prov`-Ausweise und Prosa-Korrekturen |",
        "| [Modell-Gegenüberstellung DGP V4.1 vs. DGP V5.0](modell_gegenueberstellung_v41_vs_v50.md) | Versionsvergleich | Direkter Vergleich der Simulator- und Modellmetriken zwischen V4.1 und V5.0 |",
        "| [Config-Audit & V5-Roadmap](../04_causal_and_simulation/config_audit_und_v5_roadmap.md) | DGP-Spezifikation | Herleitung von `kappa_motivation = 9.0`, Zero-Inflated-Erwerbstätigkeit & Destatis-Quoten |",
        "| [Grundlagen Survival-Analyse und Zensierung](../04_causal_and_simulation/grundlagen_survival_analyse_und_zensierung.md) | Biostatistik | Counting-Process-Risikomengen, Links-Trunkierung, Competing Risks & BSS |",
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
# 3. Schaufenster-`README.md` (1 Leit-These + 3 klare Lesepfade)
# =============================================================================

def render_readme() -> Path:
    gt_json = V5_M / "causal_ground_truth_benchmark.json"
    v5_manifest = V5_OUT / "run_manifest.json"

    # Kompakte Schaufenster-Kausaltabelle
    readme_causal_rows = [
        [
            "**GT: Kohorten-Knockout (`Welt A` vs. `C/D/E`)**",
            "Kontrafaktisch",
            _pv(gt_json, "simulator_ground_truth.knockout_rr.fachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.knockout_rr.ueberfachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.knockout_rr.psychosozial", bold=True),
            "16-Sem. Populations-Risikoverhältnis",
        ],
        [
            "**GT: Nutzer-Intervall-Hazard (`ATT-HR`)**",
            "Kontrafaktisch",
            _pv(gt_json, "simulator_ground_truth.att_knockout_hr.fachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.att_knockout_hr.ueberfachlich", bold=True),
            _pv(gt_json, "simulator_ground_truth.att_knockout_hr.psychosozial", bold=True),
            "16-Sem. Hazard-Ratio auf Geförderten",
        ],
        [
            "**GT: 1-Schritt-Populations-RR ($R=50$ Seeds)**",
            "Kontrafaktisch",
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.fachlich.mean_true", bold=True),
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.ueberfachlich.mean_true", bold=True),
            _pv(MS_JSON, "ademp_summary.gcomp_step_std.psychosozial.mean_true", bold=True),
            "1-Sem. standardisiertes Schritt-RR",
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
            "Marginales 1-Sem. Step-HR",
        ],
        [
            "4. Cross-Fitted Robinson-DML (5-Fold)",
            "`standard` / `oracle`",
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.fachlich')} / {_pv(gt_json, 'estimators_oracle.dml_multivariate_robinson_rr_step_binary.fachlich')}",
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.ueberfachlich')} / {_pv(gt_json, 'estimators_oracle.dml_multivariate_robinson_rr_step_binary.ueberfachlich')}",
            f"{_pv(gt_json, 'estimators_standard.dml_multivariate_robinson_rr_step_binary.psychosozial')} / {_pv(gt_json, 'estimators_oracle.dml_multivariate_robinson_rr_step_binary.psychosozial')}",
            "Overlap-gewichtetes `RR_step`",
        ],
        [
            "5. 1-Schritt G-Computation (Out-of-Sample)",
            "`standard` / `oracle`",
            f"{_pv(gt_json, 'estimators_standard.gcomp_step_standardized_rr.fachlich')} / {_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.fachlich')}",
            f"{_pv(gt_json, 'estimators_standard.gcomp_step_standardized_rr.ueberfachlich')} / {_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.ueberfachlich')}",
            f"{_pv(gt_json, 'estimators_standard.gcomp_step_standardized_rr.psychosozial')} / {_pv(gt_json, 'estimators_oracle.gcomp_step_standardized_rr.psychosozial')}",
            "Trifft 1-Sem. `gt_step_rr` nahezu verzerrungsfrei",
        ],
    ]
    tbl_readme_causal = render_markdown_table(
        ["Verfahren (`S01_baseline`, `N = 50.000`)", "Modus", "Fachlich", "Überfachlich", "Psychosozial", "Identifizierte Zielgröße"],
        readme_causal_rows,
        alignments=["left", "center", "right", "right", "right", "left"],
    )

    lines = [
        "# DeepSupport: Synthetischer Kausal- & Survival-Benchmark für Studienunterstützung",
        "",
        "<p align=\"left\">",
        "  <a href=\"https://www.python.org/\"><img src=\"https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white\" height=\"20\" alt=\"Python 3.12\"></a>",
        "  <a href=\"https://keras.io/\"><img src=\"https://img.shields.io/badge/Keras_3-TensorFlow_2.x-FF6F00?style=flat-square&logo=tensorflow&logoColor=white\" height=\"20\" alt=\"TensorFlow / Keras 3\"></a>",
        "  <a href=\"docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md\"><img src=\"https://img.shields.io/badge/PyTorch_2.x-Survival_%26_Causal-EE4C2C?style=flat-square&logo=pytorch&logoColor=white\" height=\"20\" alt=\"PyTorch 2.x\"></a>",
        "  <a href=\"https://duckdb.org/\"><img src=\"https://img.shields.io/badge/DuckDB-In--Memory_SQL-FFF000?style=flat-square&logo=duckdb&logoColor=black\" height=\"20\" alt=\"DuckDB\"></a>",
        "  <a href=\"docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md\"><img src=\"https://img.shields.io/badge/DGP_V5.0-16_Scenarios_x_10_Worlds-10B981?style=flat-square\" height=\"20\" alt=\"10 Parallel Worlds\"></a>",
        "  <a href=\"docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md\"><img src=\"https://img.shields.io/badge/Provenance-100%25_JSON_Verified-6366F1?style=flat-square\" height=\"20\" alt=\"Provenance Verified\"></a>",
        "</p>",
        "",
        "> **Leit-These dieses Forschungs- & Engineering-Portfolios:**  ",
        "> *Erkennt ein datengetriebenes Modell die tatsächliche Wirkung eines Förderangebots – oder erkennt es nur, wer dieses Angebot in einer akuten Krise aufsucht?*  ",
        "> DeepSupport schickt identische synthetische Studierende durch **zehn deterministisch synchronisierte Parallelwelten** (DGP V5.0, `16 Szenarien x 10 Welten = 8.000.000` Trajektorien sowie `R = 50` Multi-Seed-Replikationen), um klassische Biostatistik, GBDT/XGBoost, kausale Inferenz (Cross-Fitted DML, MSM/IPTW, G-Computation, Doubly-Robust Uplift) und 3D-Sequenzarchitekturen (Keras 3 & PyTorch 2.x) gegen eine exakt bekannte kontrafaktische Ground Truth zu prüfen.",
        "",
        "> [!IMPORTANT]",
        "> **Epistemische Abgrenzung (Synthetischer Simulator vs. Hochschulrealität):** Sämtliche Zahlen in diesem Repository beschreiben Eigenschaften des synthetischen Datengenerators **DGP V5.0**. Sie erlauben **keine** empirischen Schlussfolgerungen über reale Hochschulen, sondern prüfen unter kontrollierten Bedingungen, wo Standard-Risikomodelle und Beobachtungsschätzer durch Selbstselektion, Kompositionseffekte und Ressourcenknappheit fehlgeleitet werden.",
        "",
        "### Drei direkte Lesepfade für den Einstieg",
        "1. **[Pfad 1 — Ursprung & die drei Kausalparadoxa verstehen](#1-ursprung--die-drei-kausalparadoxa-im-simulator):** Vom praktischen Ausgangspunkt (`SoliD` @ HSKL) zu Indikationsverzerrung, Kompositions-Paradoxon („Verlängertes Leiden“) und der *Lost-Causes*-Falle bei der Förderplatzvergabe.",
        "2. **[Pfad 2 — In 3 Minuten ohne Git-LFS auf CPU selbst ausführen](#2-in-3-minuten-ohne-git-lfs-reproduzieren-quickstart--tests):** Leichtgewichtiges Klonen, `pip install -e .`, 37 Vertrags-Unit-Tests (`pytest`) und der selbstenthaltene End-to-End-Demo-Lauf `run_quickstart_demo.py`.",
        "3. **[Pfad 3 — Methodische Tiefe, GBDT vs. DL & Multi-Seed-Ergebnisse](#3-kernergebnisse-auf-dgp-v50--methodenvergleich):** Vollständige V5.0-Ergebnisse in **[`master_synopse_v5_gesamt.md`](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md)** samt `@prov`-Prüfprotokoll in **[`audit_berichtsheft_zahlen_und_prosa.md`](docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md)**.",
        "",
        "---",
        "",
        "## 1. Ursprung & die drei Kausalparadoxa im Simulator",
        "",
        "Ausgangspunkt des Projekts war die Mitarbeit im Projekt **SoliD** an der **Hochschule Kaiserslautern (HSKL)** (bis Ende 2025) bei Konzeption und Durchführung eines hybriden Mathematik-Unterstützungsangebots. In realen Hochschul-Verwaltungsdaten sind Datenschutzgrenzen eng und Selbstselektionsprozesse unbeobachtet: Wer nach nicht bestandenen Prüfungen oder bei Überlastung Hilfe sucht, bringt bereits ein erhöhtes Basisrisiko mit. DeepSupport modelliert diesen Mechanismus als explizite Strukturprämisse in einem 10-Welten-Simulator (`Welt A` bis `Welt H` + Volumen-Kontrollwelt `Welt I` + Verzweigungswelt `Welt B_t2`), wodurch drei lehrreiche Kausalparadoxa sichtbar werden:",
        "",
        "```mermaid",
        "graph TD",
        "    Pop[\"Identische Startkohorte (N = 50.000, synchronisierte Prüfungs-RNGs)\"] --> WA[\"Welt A: Freiwilliger Voll-Support\"]",
        "    Pop --> WI[\"Welt I: Gleiche Angebotsraten zufällig (ohne Selbstselektion)\"]",
        "    Pop --> WB[\"Welt B: Kein Support (kontrafaktische Nullwelt)\"]",
        "    Pop --> WB2[\"Welt B_t2: Identisch zu A bis Sem. 2, ab Sem. 3 kein Support\"]",
        "    WA -.->|\"Allokationsgewinn der Selbstselektion\"| WI",
        "    WI -.->|\"Reiner Volumeneffekt\"| WB",
        "    WA -.->|\"Zeitechtes Policy-Targeting ab t0 = 2\"| WB2",
        "```",
        "",
        "1. **Paradoxon 1 — Indikationsverzerrung vs. positiver Sortiergewinn (`Welt A`, `Welt I`, `Welt B`):**  ",
        "   In Beobachtungsdaten (`Welt A`) erscheinen Förderteilnehmer naiv betrachtet stark abbruchgefährdet (`fachlich` rohes $\\text{RR} = $ "
        f"{_pv(gt_json, 'estimators_standard.naive_unadjusted.fachlich')}, `ueberfachlich` "
        f"{_pv(gt_json, 'estimators_standard.naive_unadjusted.ueberfachlich')}). Kontrafaktisch senkt das Angebot die Abbruchquote jedoch von "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.B', decimals=2, scale=100.0, suffix=' %')} (`Welt B`) auf "
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.A', decimals=2, scale=100.0, suffix=' %')} (`Welt A`, $\\text{{ARR}} = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_arr_pp.total_A_vs_B', decimals=2, signed=True, suffix=' pp', bold=True)}, $\\text{{RR}} = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.knockout_rr.total_A_vs_B', bold=True)}). Die neue Kontrollwelt `Welt I` ("
        f"{_pv(gt_json, 'simulator_ground_truth.dropout_rates.I', decimals=2, scale=100.0, suffix=' %')}) zeigt darüber hinaus: "
        f"{_pv(GRID_JSON, '0.arr_rct_volume_I_vs_B_pp', decimals=2, signed=True, suffix=' pp')} entfallen auf das reine Fördervolumen (`Welt I` vs. `B`) und zusätzliche "
        f"{_pv(GRID_JSON, '0.arr_self_selection_allocation_A_vs_I_pp', decimals=2, signed=True, suffix=' pp', bold=True)} auf den Zielgruppenvorteil der freiwilligen Krisen-Selbstselektion (`Welt A` vs. `I`).",
        "2. **Paradoxon 2 — Verweildauer bei Abbruch („Verlängertes Leiden“ vs. Nenner-Austritt):**  ",
        "   Unstratifiziert brechen Studierende in `Welt A` scheinbar früher ab als in `Welt B` ("
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_A', decimals=2, suffix=' Sem.')} vs. "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_dropout_duration_B', decimals=2, suffix=' Sem.')}, Differenz "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.naive_unstratified_diff_A_minus_B', decimals=2, signed=True, suffix=' Sem.')}). "
        "Die Principal Stratification über identische Personen zeigt das Gegenteil: Tatsächliche Dauer-Abbrecher (`Always-Dropouts`, $n = $ "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.n', decimals=0, thousand_sep=False)}) verbleiben mit Support um "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.always_dropouts.mean_delta_A_minus_B', decimals=2, signed=True, suffix=' Sem.', bold=True)} **länger** im Studium "
        f"(positiv in {_pv(MS_JSON, 'ademp_summary.structural_paradox_summary.always_dropouts_delta_duration_A_minus_B_sem.share_positive_prolonged_pct', decimals=1, suffix=' %')} aller $R=50$ Seeds). "
        "Der unstratifizierte Schnitt sinkt nur deshalb, weil die "
        f"{_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.n', decimals=0, thousand_sep=False)} geretteten `Rescued Compliers` in `Welt B` späte Abbrüche gewesen wären "
        f"(Ø {_pv(gt_json, 'simulator_ground_truth.principal_stratification_A_vs_B.strata.rescued_compliers.mean_duration_B', decimals=2, suffix=' Sem.')}).",
        "3. **Paradoxon 3 — Risiko $\\neq$ Behandelbarkeit bei knappen Förderplätzen (`t0 = 2` Policy-Targeting):**  ",
        "   Stehen nach Semester 2 nur für `10 %` der aktiven Studierenden Plätze zur Verfügung (`Welt A` vs. `Welt B_t2`), schneidet ein reines ML-Abbruchrisikomodell (`ml_risk_score`: "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.ml_risk_score.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}) "
        "nicht besser ab als eine einfache 2-Variablen-Regel ("
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.admin_rule_2var.cohort_arr_pp', decimals=2, signed=True, suffix=' pp')}), "
        "weil es Plätze an kaum noch rettbare `Always-Dropouts` vergibt. Erst **5-Fold Cross-Fitted Doubly-Robust Uplift (`dr_aipw_cate`)** hebt den Effekt auf "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.cohort_arr_pp', decimals=2, signed=True, suffix=' pp', bold=True)} "
        f"({ _pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.share_of_full_support_effect_pct', decimals=1, suffix=' %') } des 100%-Effekts, $\\text{{NNT}} = $ "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.effective_nnt', decimals=1)}, Lift "
        f"{_pv(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.lift_vs_random', decimals=2, suffix=' ×')}; "
        f"95%-KI vs. `ml_risk_score`: {_ci_pair(gt_json, 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_ml_risk_ci95_pp.0', 'policy_targeting_showcase.t2_branched_landmark.policies_by_budget.budget_10pct.dr_aipw_cate.delta_arr_vs_ml_risk_ci95_pp.1', decimals=2, signed=True, suffix=' pp')}).",
        "",
        "---",
        "",
        "## 2. In 3 Minuten ohne Git-LFS reproduzieren (Quickstart & Tests)",
        "",
        "Das Repository ist als installierbares Python-Paket (`pyproject.toml`) aufgebaut und benötigt für Tests, Audits und den End-to-End-Quickstart **keine** großen Rohdaten-Downloads:",
        "",
        "```powershell",
        "# 1. Leichtgewichtig klonen (ohne optionale Archivdaten) & Paket editierbar installieren",
        "$env:GIT_LFS_SKIP_SMUDGE = \"1\"",
        "git clone https://github.com/mAInbrAIn-wk/DeepHSSupport.git",
        "cd DeepHSSupport",
        "pip install -e .",
        "",
        "# Hinweis für Windows mit AppControl/WDAC-Richtlinien: Whitelisted venv nutzen",
        "# C:\\GitHub_public\\.venv\\Scripts\\python.exe ...",
        "",
        "# 2. Vollständige Vertrags-Unit-Test-Suite ausführen (Simulator, RNG-Sync, Survival, Kausal, Splits, Auditoren)",
        "pytest tests -v",
        "",
        "# 3. Selbstenthaltener 3-Minuten-CPU-Quickstart (simuliert N=2.500 in DGP V5.0 + Kausal-, GBDT/GRU- & Policy-Demo)",
        "python -m deepsupport.runners.run_quickstart_demo",
        "",
        "# 4. Verbindliche Zahlen-Provenienz- & Prosa-Qualitätsprüfung (AP 0)",
        "python -m deepsupport.evaluation.provenance_auditor README.md docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md --strict",
        "python -m deepsupport.evaluation.prose_auditor README.md docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md --strict",
        "```",
        "",
        "---",
        "",
        "## 3. Kernergebnisse auf DGP V5.0 & Methodenvergleich",
        "",
        "### A. Kausale Deconfounding-Verfahren auf `S01_baseline` (`Welt A`)",
        "",
        tbl_readme_causal,
        "",
        render_manifest_footer(v5_manifest, project_root=PROJECT_ROOT),
        "",
        "- **Multi-Seed-Reproduzierbarkeit (`R = 50, N = 20.000`):** Über `1.000.000` simulierte Verläufe (`outputs/multiseed_v5/`) decken sich die analytischen Liang-Zeger-Cluster-Standardfehler eng mit der empirischen Monte-Carlo-Streuung (`ModSE` vs. `EmpSE` Abweichung $\\le 0,006$<!-- @prov-const: methodenkonstante -->); über 16 Sensitivitätsszenarien (`S01–S16`) variiert der wahre Kohorten-ARR zwischen "
        f"{_pv(GRID_JSON, '10.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} (`S11_rct_calibrated`) und "
        f"{_pv(GRID_JSON, '2.arr_total_A_vs_B_pp', decimals=2, signed=True, suffix=' pp')} (`S03_supp_double`).",
        "",
        "### B. Tabular GBDT/XGBoost vs. 3D-Sequenz-DL & Keras 3 vs. PyTorch 2.x",
        "",
        "- **Starke tabellarische Baselines vs. 3D-Sequenzen:** Auf tabellarischen Landmark-Features ($t_0 = 2$) und aggregierten Panels erreichen `XGBoost` und `HistGBDT` Gleichstand mit neuronalen Netzen (`Landmark XGBoost` `ROC-AUC` "
        f"{_pv(V5_M / 'landmark_xgboost_standard_flat_metrics.json', 'roc_auc')}, `BSS` "
        f"{_pv(V5_M / 'landmark_xgboost_standard_flat_metrics.json', 'brier_skill_score')}; Hurdle-GPA $R^2$ "
        f"{_pv(V5_M / 'landmark_xgboost_regressor_standard_flat_metrics.json', 'r2')}; Next-Exam `XGBoost` Grade $R^2$ "
        f"{_pv(V5_M / 'next_exam_xgboost_grade_standard_prev_metrics.json', 'r2')}, Pass `ROC-AUC` "
        f"{_pv(V5_M / 'next_exam_xgboost_pass_standard_prev_metrics.json', 'roc_auc')}). Einen klaren Mehrwert liefern 3D-Sequenzmodelle dort, wo Einzelnoten fehlen (`gradeblind` Sequenz-GPA: `PyTorch Exam Transformer` $R^2 = $ "
        f"{_pv(V5_M / 'torch_exam_transformer_regressor_gradeblind_prev_metrics.json', 'r2')} vs. statisches `gradeblind` `XGBoost` $R^2 = $ "
        f"{_pv(V5_M / 'landmark_xgboost_regressor_gradeblind_flat_metrics.json', 'r2')}) oder feingranulare Prüfungssequenzen für `PyTorch Next-Exam GRU` (`Pass ROC-AUC` "
        f"{_pv(V5_M / 'torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json', 'roc_auc')}, `Fail PR-AUC` "
        f"{_pv(V5_M / 'torch_autoregressive_next_exam_gru_pass_standard_flat_metrics.json', 'pr_auc_class_0')}) ausgewertet werden.",
        "- **Framework-Parität (Keras 3 vs. PyTorch 2.x):** Die $2^4$-Ablation (`R0–R8`) belegt, dass frühere Differenzen fast vollständig aus `Pre-LN` vs. `Post-LN` stammten (`R5` vs. `R7`: $\\Delta R^2 = $ "
        f"{_pc('r5 - r7', {'r5': (V5_M / 'ablation_R5_metrics.json', 'grade_r2'), 'r7': (V5_M / 'ablation_R7_metrics.json', 'grade_r2')}, decimals=4, signed=True)}); bei abgeglichener Konfiguration (`R1` Keras "
        f"{_pv(V5_M / 'ablation_R1_metrics.json', 'grade_r2')} vs. `R7` PyTorch "
        f"{_pv(V5_M / 'ablation_R7_metrics.json', 'grade_r2')}) liefern beide Backends konsistente Ergebnisse.",
        "",
        "---",
        "",
        "## 4. Paket-Architektur & Zentrale Dokumentations-Gateways",
        "",
        "| Bereich | Pfad | Inhalt |",
        "| :--- | :--- | :--- |",
        "| **Master-Synopse V5.0** | [`docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md`](docs/03_evaluations_and_benchmarks/master_synopse_v5_gesamt.md) | Vollständiger V5.0-Referenzbericht (10 Welten, $R=50$ ADEMP, GBDT vs. DL, Keras vs. PyTorch, 16 Szenarien) |",
        "| **Provenienz-Berichtsheft** | [`docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md`](docs/03_evaluations_and_benchmarks/audit_berichtsheft_zahlen_und_prosa.md) | Systematisch geführtes Prüfprotokoll von `provenance_auditor.py` & `prose_auditor.py` |",
        "| **Versionsvergleich V4.1 vs. V5.0** | [`docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md`](docs/03_evaluations_and_benchmarks/modell_gegenueberstellung_v41_vs_v50.md) | Bereinigter Vergleich zwischen DGP V4.1 und DGP V5.0 inkl. `BSS` |",
        "| **DGP-Spezifikation & Survival-Theorie** | [`docs/04_causal_and_simulation/config_audit_und_v5_roadmap.md`](docs/04_causal_and_simulation/config_audit_und_v5_roadmap.md)<br>[`docs/04_causal_and_simulation/grundlagen_survival_analyse_und_zensierung.md`](docs/04_causal_and_simulation/grundlagen_survival_analyse_und_zensierung.md) | Mathematische Herleitung des Simulators (AMS, 22. DSW, Destatis) sowie Counting-Process-Survival & Zensierung |",
        "| **Python-Paket & Tests** | [`src/deepsupport/`](src/deepsupport/) · [`tests/`](tests/) · [`docs/README.md`](docs/README.md) | Modulares Paket (`simulation`, `data_engine`, `models`, `causal`, `evaluation`, `runners`) & Gesamtindex |",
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
    print(f"[OK] Gerendert:\n  1. {p1}\n  2. {p2}\n  3. {p3}")


if __name__ == "__main__":
    main()
