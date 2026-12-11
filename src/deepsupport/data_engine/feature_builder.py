"""
Feature Builder & Harmonization Module (Feature Factory)
=========================================================
Stellt standardisierte, hochperformante und konsistente Datenstrukturen (3D-Tensoren für Sequenzmodelle,
2D-DataFrames für Panel- & Landmark-Modelle) für alle Modell-Klassen bereit.

Unterstützt beliebig kombinierbare Flags bzw. Modi:
- standard:    Vollständiges, bereinigtes Standard-Feature-Set.
- gradeblind:  Entfernt alle Noten-Leistungsdaten (gpa, note, delta_gpa), behält aber CP, Fehlversuche und HZB.
- blind:       Entfernt jeglichen akademischen Fortschritt (Noten, CP, Fails, Rückstand). Reine Eingangsprognose.
- oracle:      Fügt latente DGP-Variablen (Motivation, Soziale Integration, Erwartete Note) hinzu.
- realistic:   Entfernt sensible/nicht erfassbare Merkmale (Migration, Erstakademiker, Erwerb, Psych. Support, Schwierigkeit).

Temporale Steuerung:
- temporal='prev' (Default): Nutzt lokale Vorsemester-Merkmale (fails_prev, delta_cp_prev, gpa_prev).
- temporal='cum': Nutzt aufgelaufene Historie (cum_fails, cum_cp, gpa_cum).
(Support-Variablen bleiben als Treatment-Variablen vom temporal-Switch unberührt.)
"""

from pathlib import Path
from typing import Dict, List, Tuple, Union, Optional
import numpy as np
import pandas as pd

try:
    import duckdb
    HAS_DUCKDB = True
except ImportError:
    HAS_DUCKDB = False

PADDING_VALUE = -99.0

HZB_ORDINAL_MAP = {
    'Allg. Hochschulreife': 3.0,
    'Fachgebundene HR': 2.0,
    'Fachhochschulreife': 1.0,
    'Berufl. Qualifikation': 0.0
}

STUDIENGAENGE_LIST = ['Informatik', 'BWL', 'Maschinenbau', 'Psychologie', 'Soziale Arbeit']

try:
    from deepsupport.data_engine.config import STUDIENGAENGE as _CFG_STUDIENGAENGE
    STUDIENGAENGE_CP_PER_SEM: Dict[str, float] = {
        sg['name']: float(sg['cp_gesamt']) / float(sg['regelstudienzeit'])
        for sg in _CFG_STUDIENGAENGE
    }
except Exception:
    STUDIENGAENGE_CP_PER_SEM = {
        'Informatik': 20.0,
        'BWL': 20.0,
        'Maschinenbau': 153.0 / 8.0,
        'Psychologie': 132.0 / 7.0,
        'Soziale Arbeit': 132.0 / 7.0,
    }

_CANONICAL_SPLIT_CACHE: Dict[Tuple[str, int, int, int], Tuple[np.ndarray, np.ndarray, np.ndarray]] = {}


def _sort_exam_records_deterministically(df_pr: pd.DataFrame) -> pd.DataFrame:
    """Sortiert Prüfungsdatensätze deterministisch nach (studierenden_id, fachsemester, modul_id, versuch)."""
    sort_cols = [
        c for c in ('studierenden_id', 'fachsemester', 'modul_id', 'versuch', 'pruefung_id')
        if c in df_pr.columns
    ]
    if not sort_cols:
        return df_pr.reset_index(drop=True)
    return df_pr.sort_values(sort_cols, kind='mergesort').reset_index(drop=True)


def _compute_strict_prior_semester_exam_history(
    data_dir: Union[str, Path],
    df_abschluesse: pd.DataFrame,
    df_pruefungen: pd.DataFrame,
) -> pd.DataFrame:
    """
    Berechnet für jede (studierenden_id, fachsemester)-Kombination ausschließlich strikt
    prä-semesterliche (< fachsemester) Prüfungs- und Latenzhistorien.
    Verhindert Intra-Semester-Leckage (z. B. durch gleichzeitige Klausuren desselben Semesters
    oder post-interventionelle Motivations-/Overload-Updates innerhalb von Semester t).
    """
    has_hid = 'hidden_motivation' in df_pruefungen.columns
    agg_spec = {
        '_sem_fails': ('is_fail', 'sum'),
        '_sem_cp_earned': ('cp_earned', 'sum'),
        '_sem_note_sum': ('note_clean', 'sum'),
        '_sem_exam_cnt': ('note_clean', 'count'),
    }
    if has_hid:
        agg_spec['_sem_hid_mot'] = ('hidden_motivation', 'mean')
        agg_spec['_sem_hid_soz'] = ('hidden_soziale_integration', 'mean')
        agg_spec['_sem_hid_ovl'] = ('hidden_overload', 'mean')

    sem_h = (
        df_pruefungen.groupby(['studierenden_id', 'fachsemester'], as_index=False)
        .agg(**agg_spec)
    )

    ein_path = Path(data_dir) / 'einschreibungen.csv'
    if ein_path.exists():
        ein_df = pd.read_csv(ein_path, usecols=['studierenden_id', 'fachsemester'])
        if pd.api.types.is_string_dtype(df_pruefungen['studierenden_id']) or df_pruefungen['studierenden_id'].dtype == object:
            ein_df['studierenden_id'] = ein_df['studierenden_id'].astype(str).str.strip()
        ein_df['fachsemester'] = pd.to_numeric(ein_df['fachsemester'], errors='coerce').fillna(1).astype(int)
        ein_df = ein_df.drop_duplicates(subset=['studierenden_id', 'fachsemester'])
        sem_h = ein_df.merge(sem_h, on=['studierenden_id', 'fachsemester'], how='outer')
        for zc in ('_sem_fails', '_sem_cp_earned', '_sem_note_sum', '_sem_exam_cnt'):
            sem_h[zc] = sem_h[zc].fillna(0.0)

    sem_h = sem_h.sort_values(['studierenden_id', 'fachsemester'], kind='mergesort').reset_index(drop=True)
    sem_h['_fails_cum_end'] = sem_h.groupby('studierenden_id')['_sem_fails'].cumsum()
    sem_h['_cp_cum_end'] = sem_h.groupby('studierenden_id')['_sem_cp_earned'].cumsum()
    sem_h['_note_sum_cum'] = sem_h.groupby('studierenden_id')['_sem_note_sum'].cumsum()
    sem_h['_exam_cnt_cum'] = sem_h.groupby('studierenden_id')['_sem_exam_cnt'].cumsum()
    sem_h['_gpa_cum_end'] = np.where(
        sem_h['_exam_cnt_cum'] > 0,
        sem_h['_note_sum_cum'] / np.maximum(sem_h['_exam_cnt_cum'], 1.0),
        np.nan,
    )
    sem_h['_gpa_cum_end'] = sem_h.groupby('studierenden_id')['_gpa_cum_end'].ffill().fillna(3.0)
    sem_h['_sem_gpa_end'] = np.where(
        sem_h['_sem_exam_cnt'] > 0,
        sem_h['_sem_note_sum'] / np.maximum(sem_h['_sem_exam_cnt'], 1.0),
        np.nan,
    )
    sem_h['_sem_gpa_end'] = sem_h.groupby('studierenden_id')['_sem_gpa_end'].ffill().fillna(3.0)

    out_cols = [
        'studierenden_id', 'fachsemester',
        'prior_sem_fails', 'prior_sem_cp_earned', 'prior_sem_gpa',
        'prior_cum_fails', 'prior_cum_cp', 'prior_cum_gpa',
    ]
    sem_h['prior_sem_fails'] = sem_h.groupby('studierenden_id')['_sem_fails'].shift(1).fillna(0.0)
    sem_h['prior_sem_cp_earned'] = sem_h.groupby('studierenden_id')['_sem_cp_earned'].shift(1).fillna(0.0)
    sem_h['prior_sem_gpa'] = sem_h.groupby('studierenden_id')['_sem_gpa_end'].shift(1).fillna(3.0)
    sem_h['prior_cum_fails'] = sem_h.groupby('studierenden_id')['_fails_cum_end'].shift(1).fillna(0.0)
    sem_h['prior_cum_cp'] = sem_h.groupby('studierenden_id')['_cp_cum_end'].shift(1).fillna(0.0)
    sem_h['prior_cum_gpa'] = sem_h.groupby('studierenden_id')['_gpa_cum_end'].shift(1).fillna(3.0)

    if has_hid:
        init_map = df_abschluesse.drop_duplicates(subset=['studierenden_id']).set_index('studierenden_id')
        sem_h['_sem_hid_mot'] = sem_h.groupby('studierenden_id')['_sem_hid_mot'].ffill()
        sem_h['_sem_hid_soz'] = sem_h.groupby('studierenden_id')['_sem_hid_soz'].ffill()
        sem_h['_sem_hid_ovl'] = sem_h['_sem_hid_ovl'].fillna(0.0)

        sem_h['prior_hid_mot'] = sem_h.groupby('studierenden_id')['_sem_hid_mot'].shift(1)
        if 'motivation_initial' in init_map.columns:
            sem_h['prior_hid_mot'] = sem_h['prior_hid_mot'].fillna(
                sem_h['studierenden_id'].map(init_map['motivation_initial'])
            )
        sem_h['prior_hid_mot'] = sem_h['prior_hid_mot'].fillna(0.5)

        sem_h['prior_hid_soz'] = sem_h.groupby('studierenden_id')['_sem_hid_soz'].shift(1)
        if 'soziale_integration_initial' in init_map.columns:
            sem_h['prior_hid_soz'] = sem_h['prior_hid_soz'].fillna(
                sem_h['studierenden_id'].map(init_map['soziale_integration_initial'])
            )
        sem_h['prior_hid_soz'] = sem_h['prior_hid_soz'].fillna(0.5)

        sem_h['prior_hid_ovl'] = sem_h.groupby('studierenden_id')['_sem_hid_ovl'].shift(1).fillna(0.0)
        out_cols.extend(['prior_hid_mot', 'prior_hid_soz', 'prior_hid_ovl'])

    return sem_h[out_cols]


def _map_cp_per_semester(stg_series: pd.Series) -> np.ndarray:
    """Ordnet jedem Studiengang das exakte curriculare Soll-CP/Semester aus `config.py` zu."""
    return stg_series.map(STUDIENGAENGE_CP_PER_SEM).fillna(20.0).values.astype(float)


def _merge_enrolled_semesters_and_support(
    data_dir: Union[str, Path],
    df_abschluesse: pd.DataFrame,
    pr_sem_agg: pd.DataFrame,
) -> pd.DataFrame:
    """
    Ergänzt prüfungslose eingeschriebene Semester per Left-Join aus `einschreibungen.csv`
    und berechnet — falls `support_teilnahmen.csv` vorliegt — die exakten Semester-Support-Zähler
    unabhängig von der Klausuranzahl (verhindert Multiplikation mit Klausuranzahl sowie
    Auslassung von 2.199 prüfungslosen Semestern / 109 Dropouts).
    """
    base_dir = Path(data_dir)
    ein_path = base_dir / 'einschreibungen.csv'
    if not ein_path.exists():
        return pr_sem_agg

    ein_df = pd.read_csv(ein_path, usecols=['studierenden_id', 'semester_id', 'fachsemester'])
    ein_df['studierenden_id'] = ein_df['studierenden_id'].astype(str).str.strip()
    ein_df['fachsemester'] = pd.to_numeric(ein_df['fachsemester'], errors='coerce').fillna(1).astype(int)
    ein_df = ein_df.drop_duplicates(subset=['studierenden_id', 'fachsemester']).sort_values(
        ['studierenden_id', 'fachsemester']
    ).reset_index(drop=True)

    merged = ein_df.merge(pr_sem_agg, on=['studierenden_id', 'fachsemester'], how='left')

    st_path = base_dir / 'support_teilnahmen.csv'
    sa_path = base_dir / 'support_angebote.csv'
    if st_path.exists() and sa_path.exists():
        st_df = pd.read_csv(st_path)
        sa_df = pd.read_csv(sa_path, usecols=['angebot_id', 'typ'])
        if not st_df.empty:
            st_df['studierenden_id'] = st_df['studierenden_id'].astype(str).str.strip()
            st_typed = st_df.merge(sa_df, on='angebot_id', how='left')
            st_counts = (
                st_typed.groupby(['studierenden_id', 'semester_id', 'typ'])
                .size()
                .unstack(fill_value=0)
                .reset_index()
            )
            for t_name, col_out in [
                ('fachlich', '_true_supp_fach'),
                ('ueberfachlich', '_true_supp_uebf'),
                ('psychosozial', '_true_supp_psych'),
            ]:
                st_counts[col_out] = st_counts[t_name] if t_name in st_counts.columns else 0
            merged = merged.merge(
                st_counts[['studierenden_id', 'semester_id', '_true_supp_fach', '_true_supp_uebf', '_true_supp_psych']],
                on=['studierenden_id', 'semester_id'],
                how='left',
            )
            merged['support_glz_fachlich'] = merged['_true_supp_fach'].fillna(0).astype(float)
            merged['support_glz_ueberfachlich'] = merged['_true_supp_uebf'].fillna(0).astype(float)
            merged['support_glz_psychosozial'] = merged['_true_supp_psych'].fillna(0).astype(float)
            merged = merged.drop(columns=['_true_supp_fach', '_true_supp_uebf', '_true_supp_psych'])
        else:
            for sc in ('support_glz_fachlich', 'support_glz_ueberfachlich', 'support_glz_psychosozial'):
                if sc in merged.columns:
                    merged[sc] = 0.0

    zero_fill_cols = [
        'sem_cp', 'sem_cp_attempted', 'sem_fails',
        'cp_earned', 'is_fail', 'n_zweitversuche', 'n_drittversuche',
        'max_versuch', 'mean_schwierigkeit',
        'support_glz_fachlich', 'support_glz_ueberfachlich', 'support_glz_psychosozial',
        'hidden_overload',
    ]
    for zc in zero_fill_cols:
        if zc in merged.columns:
            merged[zc] = merged[zc].fillna(0.0)

    init_cols = [c for c in ['studierenden_id', 'motivation_initial', 'soziale_integration_initial', 'hidden_erwartete_note_initial'] if c in df_abschluesse.columns]
    if len(init_cols) > 1:
        merged = merged.merge(df_abschluesse[init_cols], on='studierenden_id', how='left')

    for h_col, init_col, fallback in [
        ('hidden_motivation', 'motivation_initial', 0.5),
        ('hidden_soziale_integration', 'soziale_integration_initial', 0.5),
        ('hidden_erwartete_note', 'hidden_erwartete_note_initial', 3.0),
    ]:
        if h_col in merged.columns:
            merged[h_col] = merged.groupby('studierenden_id')[h_col].ffill()
            if init_col in merged.columns:
                merged[h_col] = merged[h_col].fillna(merged[init_col])
            merged[h_col] = merged[h_col].fillna(fallback)

    for drop_init in ('motivation_initial', 'soziale_integration_initial', 'hidden_erwartete_note_initial'):
        if drop_init in merged.columns:
            merged = merged.drop(columns=[drop_init])

    return merged.drop(columns=['semester_id']).sort_values(['studierenden_id', 'fachsemester']).reset_index(drop=True)


def _resolve_modes(mode: str = 'standard',
                   gradeblind: bool = False,
                   blind: bool = False,
                   oracle: bool = False,
                   realistic: bool = False,
                   inside_view: bool = False) -> Tuple[bool, bool, bool, bool, bool]:
    """Löst mode-String und boolesche Flags konsistent auf."""
    m = mode.lower().strip()
    if 'inside_view' in m or 'pure_latent' in m or 'dgp_core' in m:
        inside_view = True
        oracle = True
    if 'gradeblind' in m:
        gradeblind = True
    if 'blind' in m and 'gradeblind' not in m and not inside_view:
        blind = True
    if 'oracle' in m:
        oracle = True
    if 'realistic' in m or 'dsgvo' in m:
        realistic = True

    if blind:
        gradeblind = True

    return gradeblind, blind, oracle, realistic, inside_view


def _load_raw_data(data_dir: Union[str, Path]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Lädt agg_abschluesse.csv und agg_pruefungen.csv mit Fallback-Prüfung."""
    data_dir = Path(data_dir)
    agg_abschluesse_path = data_dir / 'agg_abschluesse.csv'
    agg_pruefungen_path = data_dir / 'agg_pruefungen.csv'

    if not agg_abschluesse_path.exists() or not agg_pruefungen_path.exists():
        # Falls Rohdaten vorhanden sind, automatisch on-the-fly aggregieren
        if (data_dir / 'abschluesse.csv').exists() and (data_dir / 'pruefungen.csv').exists():
            print(f"[FeatureBuilder] Aggregierte Daten fehlen in {data_dir}. Starte automatische Aggregation ...")
            try:
                from deepsupport.data_engine.aggregate import aggregiere_daten
            except ImportError:
                from aggregate import aggregiere_daten
            aggregiere_daten(data_dir)
        else:
            raise FileNotFoundError(
                f"Simulations- oder Aggregationsdaten fehlen in '{data_dir}' "
                f"(erwartet agg_abschluesse.csv/agg_pruefungen.csv oder abschluesse.csv/pruefungen.csv)."
            )

    df_abschluesse = pd.read_csv(agg_abschluesse_path)
    df_pruefungen = pd.read_csv(agg_pruefungen_path)

    df_abschluesse.columns = df_abschluesse.columns.str.strip()
    df_pruefungen.columns = df_pruefungen.columns.str.strip()

    studi_path = agg_abschluesse_path.parent / 'studierende.csv'
    if studi_path.exists():
        df_studi = pd.read_csv(studi_path)
        df_studi.columns = df_studi.columns.str.strip()
        latent_initial_cols = [
            'studierenden_id', 'migrationshintergrund', 'erstakademiker', 'erwerbstaetigkeit_std',
            'hzb_typ', 'hzb_note', 'motivation_initial', 'soziale_integration_initial',
            'hidden_erwartete_note_initial', 'hidden_motivation_initial', 'hidden_soziale_integration_initial',
            'hidden_zeit_puffer'
        ]
        merge_cols = [c for c in latent_initial_cols if c in df_studi.columns and (c == 'studierenden_id' or c not in df_abschluesse.columns)]
        if len(merge_cols) > 1:
            df_abschluesse = pd.merge(df_abschluesse, df_studi[merge_cols], on='studierenden_id', how='left')

    return df_abschluesse, df_pruefungen


# =========================================================================
# 1. SEMESTER SEQUENCE TENSOR (Klasse 6: GRU, Transformer, DeepHit, Regr.)
# =========================================================================
def build_semester_sequence_tensor(
    data_dir: Union[str, Path],
    max_semesters: int = 16,
    mode: str = 'standard',
    temporal: str = 'prev',
    target_type: str = 'dropout',
    gradeblind: bool = False,
    blind: bool = False,
    oracle: bool = False,
    realistic: bool = False,
    inside_view: bool = False,
    backend: str = 'duckdb'
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, List[str], Dict[str, Optional[int]]]:
    """
    Erstellt den 3D-Sequenztensor für Semester-Modelle: (N, max_semesters, n_features).
    """
    gradeblind, blind, oracle, realistic, inside_view = _resolve_modes(
        mode, gradeblind, blind, oracle, realistic, inside_view
    )
    df_abschluesse, df_pruefungen = _load_raw_data(data_dir)

    df_pruefungen['cp_earned'] = np.where(df_pruefungen['bestanden'], df_pruefungen['cp'], 0)
    df_pruefungen['is_fail'] = np.where(~df_pruefungen['bestanden'], 1, 0)
    cp_att_col = 'cp_attempted' if 'cp_attempted' in df_pruefungen.columns else 'cp'

    agg_dict = {
        'sem_cp': ('cp_earned', 'sum'),
        'sem_cp_attempted': (cp_att_col, 'sum'),
        'sem_fails': ('is_fail', 'sum'),
        'sem_gpa': ('note', 'mean'),
        'support_glz_fachlich': ('support_glz_fachlich', 'sum'),
        'support_glz_ueberfachlich': ('support_glz_ueberfachlich', 'sum'),
        'support_glz_psychosozial': ('support_glz_psychosozial', 'sum'),
    }
    if 'hidden_motivation' in df_pruefungen.columns:
        agg_dict['hidden_motivation'] = ('hidden_motivation', 'mean')
        agg_dict['hidden_soziale_integration'] = ('hidden_soziale_integration', 'mean')
        agg_dict['hidden_erwartete_note'] = ('hidden_erwartete_note', 'mean')
        agg_dict['hidden_overload'] = ('hidden_overload', 'mean')

    sem_agg = df_pruefungen.groupby(['studierenden_id', 'fachsemester']).agg(**agg_dict).reset_index().sort_values(['studierenden_id', 'fachsemester']).reset_index(drop=True)
    sem_agg = _merge_enrolled_semesters_and_support(data_dir, df_abschluesse, sem_agg)
    stg_lookup = df_abschluesse.set_index('studierenden_id')['stg_name']
    cp_soll_sem = _map_cp_per_semester(sem_agg['studierenden_id'].map(stg_lookup))

    sem_agg['cum_cp'] = sem_agg.groupby('studierenden_id')['sem_cp'].cumsum()
    sem_agg['cum_cp_vorher'] = sem_agg.groupby('studierenden_id')['cum_cp'].shift(1).fillna(0.0)
    sem_agg['cum_fails'] = sem_agg.groupby('studierenden_id')['sem_fails'].cumsum()
    sem_agg['cum_fails_vorher'] = sem_agg.groupby('studierenden_id')['cum_fails'].shift(1).fillna(0.0)
    sem_agg['fails_prev'] = sem_agg.groupby('studierenden_id')['sem_fails'].shift(1).fillna(0.0)
    sem_agg['delta_cp_prev'] = sem_agg.groupby('studierenden_id')['sem_cp'].shift(1).fillna(0.0)
    # Strikt prä-semesterlich (< t): verhindert Post-Treatment-Leckage über supportbedingten Modulabwurf in Semester t
    sem_agg['sem_cp_attempted'] = sem_agg.groupby('studierenden_id')['sem_cp_attempted'].shift(1).fillna(0.0)

    sem_agg['gpa_clean'] = sem_agg.groupby('studierenden_id')['sem_gpa'].ffill().fillna(3.0)
    sem_agg['gpa_prev'] = sem_agg.groupby('studierenden_id')['gpa_clean'].shift(1).fillna(3.0)
    sem_agg['gpa_cum'] = sem_agg.groupby('studierenden_id')['gpa_clean'].expanding().mean().reset_index(level=0, drop=True)
    sem_agg['gpa_cum_vorher'] = sem_agg.groupby('studierenden_id')['gpa_cum'].shift(1).fillna(3.0)
    sem_agg['is_first_semester'] = (sem_agg['fachsemester'] == 1).astype(float)

    sem_agg['fach_supp_count'] = sem_agg['support_glz_fachlich']
    sem_agg['uebf_supp_count'] = sem_agg['support_glz_ueberfachlich']
    sem_agg['psych_supp_count'] = sem_agg['support_glz_psychosozial']
    sem_agg['cp_rueckstand_vorher'] = np.maximum(0.0, (sem_agg['fachsemester'] - 1) * cp_soll_sem - sem_agg['cum_cp_vorher'])

    if 'hidden_motivation' in sem_agg.columns:
        init_map = df_abschluesse.set_index('studierenden_id')
        sem_agg['hidden_motivation_prev'] = sem_agg.groupby('studierenden_id')['hidden_motivation'].shift(1)
        if 'motivation_initial' in init_map.columns:
            sem_agg['hidden_motivation_prev'] = sem_agg['hidden_motivation_prev'].fillna(sem_agg['studierenden_id'].map(init_map['motivation_initial']))
        sem_agg['hidden_motivation_prev'] = sem_agg['hidden_motivation_prev'].fillna(0.5)

        sem_agg['hidden_soziale_integration_prev'] = sem_agg.groupby('studierenden_id')['hidden_soziale_integration'].shift(1)
        if 'soziale_integration_initial' in init_map.columns:
            sem_agg['hidden_soziale_integration_prev'] = sem_agg['hidden_soziale_integration_prev'].fillna(sem_agg['studierenden_id'].map(init_map['soziale_integration_initial']))
        sem_agg['hidden_soziale_integration_prev'] = sem_agg['hidden_soziale_integration_prev'].fillna(0.5)

        sem_agg['hidden_erwartete_note_prev'] = sem_agg['hidden_erwartete_note'].fillna(3.0)
        sem_agg['hidden_overload_prev'] = sem_agg.groupby('studierenden_id')['hidden_overload'].shift(1).fillna(0.0)

    if inside_view:
        feature_names: List[str] = [
            'hzb_note',
            'stg_BWL', 'stg_Maschinenbau', 'stg_Psychologie', 'stg_Soziale_Arbeit',
            'erwerbstaetigkeit_std',
            'fach_supp_count', 'uebf_supp_count', 'psych_supp_count',
            'hidden_motivation_prev',
            'hidden_soziale_integration_prev',
        ]
        if not gradeblind:
            feature_names.append('hidden_erwartete_note_prev')
        feature_names.extend(['hidden_overload_prev', 'hidden_zeit_puffer'])
    else:
        feature_names: List[str] = [
            'hzb_note',
            'hzb_typ_ord',
            'stg_Informatik', 'stg_BWL', 'stg_Maschinenbau', 'stg_Psychologie', 'stg_Soziale_Arbeit'
        ]

        if not realistic:
            feature_names.extend(['migrationshintergrund', 'erstakademiker', 'erwerbstaetigkeit_std'])

        if not blind:
            if temporal == 'cum':
                feature_names.extend(['cum_fails_vorher', 'cum_cp_vorher', 'cp_rueckstand_vorher', 'sem_cp_attempted'])
                if not gradeblind:
                    feature_names.append('gpa_cum_vorher')
            else:
                feature_names.extend(['fails_prev', 'delta_cp_prev', 'cp_rueckstand_vorher', 'sem_cp_attempted'])
                if not gradeblind:
                    feature_names.append('gpa_prev')
            feature_names.append('is_first_semester')

        feature_names.extend(['fach_supp_count', 'uebf_supp_count'])
        if not realistic:
            feature_names.append('psych_supp_count')

        if oracle:
            feature_names.extend([
                'hidden_motivation_prev',
                'hidden_soziale_integration_prev',
            ])
            if not gradeblind:
                feature_names.append('hidden_erwartete_note_prev')
            feature_names.extend([
                'hidden_overload_prev',
                'hidden_zeit_puffer'
            ])

    feature_indices: Dict[str, Optional[int]] = {
        'fach_supp': feature_names.index('fach_supp_count') if 'fach_supp_count' in feature_names else None,
        'uebf_supp': feature_names.index('uebf_supp_count') if 'uebf_supp_count' in feature_names else None,
        'psych_supp': feature_names.index('psych_supp_count') if 'psych_supp_count' in feature_names else None,
    }

    n_features = len(feature_names)
    studis = df_abschluesse['studierenden_id'].unique()
    num_studis = len(studis)

    target_dim = 2 if target_type == 'competing_risks' else 1
    X_seq = np.full((num_studis, max_semesters, n_features), PADDING_VALUE, dtype=np.float32)
    y_seq = np.full((num_studis, max_semesters, target_dim), PADDING_VALUE, dtype=np.float32)

    stud_id_map = {sid: idx for idx, sid in enumerate(studis)}
    sem_agg['i_idx'] = sem_agg['studierenden_id'].map(stud_id_map)
    sem_agg['t_idx'] = sem_agg['fachsemester'] - 1

    valid_mask = (sem_agg['t_idx'] >= 0) & (sem_agg['t_idx'] < max_semesters)
    v_i = sem_agg.loc[valid_mask, 'i_idx'].values
    v_t = sem_agg.loc[valid_mask, 't_idx'].values

    # Demografische Werte vorbereiten
    df_abschluesse['hzb_typ_ord'] = df_abschluesse['hzb_typ'].map(HZB_ORDINAL_MAP).fillna(3.0)
    for s_name in STUDIENGAENGE_LIST:
        df_abschluesse[f"stg_{s_name.replace(' ', '_')}"] = (df_abschluesse['stg_name'] == s_name).astype(float)
    df_abschluesse['mig_f'] = df_abschluesse['migrationshintergrund'].fillna(False).astype(float)
    df_abschluesse['erst_f'] = df_abschluesse['erstakademiker'].fillna(False).astype(float)
    df_abschluesse['erw_f'] = pd.to_numeric(df_abschluesse['erwerbstaetigkeit_std'], errors='coerce').fillna(0.0)

    # 1. Statische Werte über alle gültigen Zeitschritte broadcasten
    if 'hzb_note' in feature_names:
        X_seq[v_i, v_t, feature_names.index('hzb_note')] = df_abschluesse.loc[v_i, 'hzb_note'].values
    if 'hidden_zeit_puffer' in feature_names:
        X_seq[v_i, v_t, feature_names.index('hidden_zeit_puffer')] = df_abschluesse.loc[v_i, 'hidden_zeit_puffer'].fillna(60.0).values
    if 'hzb_typ_ord' in feature_names:
        X_seq[v_i, v_t, feature_names.index('hzb_typ_ord')] = df_abschluesse.loc[v_i, 'hzb_typ_ord'].values
    for s_name in STUDIENGAENGE_LIST:
        f_name = f"stg_{s_name.replace(' ', '_')}"
        if f_name in feature_names:
            X_seq[v_i, v_t, feature_names.index(f_name)] = df_abschluesse.loc[v_i, f_name].values

    if 'migrationshintergrund' in feature_names:
        X_seq[v_i, v_t, feature_names.index('migrationshintergrund')] = df_abschluesse.loc[v_i, 'mig_f'].values
    if 'erstakademiker' in feature_names:
        X_seq[v_i, v_t, feature_names.index('erstakademiker')] = df_abschluesse.loc[v_i, 'erst_f'].values
    if 'erwerbstaetigkeit_std' in feature_names:
        X_seq[v_i, v_t, feature_names.index('erwerbstaetigkeit_std')] = df_abschluesse.loc[v_i, 'erw_f'].values

    # 2. Dynamische Semester-Features
    if not blind and not inside_view:
        if temporal == 'cum':
            X_seq[v_i, v_t, feature_names.index('cum_fails_vorher')] = sem_agg.loc[valid_mask, 'cum_fails_vorher'].values
            X_seq[v_i, v_t, feature_names.index('cum_cp_vorher')] = sem_agg.loc[valid_mask, 'cum_cp_vorher'].values
            X_seq[v_i, v_t, feature_names.index('cp_rueckstand_vorher')] = sem_agg.loc[valid_mask, 'cp_rueckstand_vorher'].values
            if not gradeblind:
                X_seq[v_i, v_t, feature_names.index('gpa_cum_vorher')] = sem_agg.loc[valid_mask, 'gpa_cum_vorher'].values
        else:
            X_seq[v_i, v_t, feature_names.index('fails_prev')] = sem_agg.loc[valid_mask, 'fails_prev'].values
            X_seq[v_i, v_t, feature_names.index('delta_cp_prev')] = sem_agg.loc[valid_mask, 'delta_cp_prev'].values
            X_seq[v_i, v_t, feature_names.index('cp_rueckstand_vorher')] = sem_agg.loc[valid_mask, 'cp_rueckstand_vorher'].values
            if not gradeblind:
                X_seq[v_i, v_t, feature_names.index('gpa_prev')] = sem_agg.loc[valid_mask, 'gpa_prev'].values
        X_seq[v_i, v_t, feature_names.index('sem_cp_attempted')] = sem_agg.loc[valid_mask, 'sem_cp_attempted'].values
        if 'is_first_semester' in feature_names:
            X_seq[v_i, v_t, feature_names.index('is_first_semester')] = sem_agg.loc[valid_mask, 'is_first_semester'].values

    if 'fach_supp_count' in feature_names:
        X_seq[v_i, v_t, feature_names.index('fach_supp_count')] = sem_agg.loc[valid_mask, 'fach_supp_count'].values
    if 'uebf_supp_count' in feature_names:
        X_seq[v_i, v_t, feature_names.index('uebf_supp_count')] = sem_agg.loc[valid_mask, 'uebf_supp_count'].values
    if 'psych_supp_count' in feature_names:
        X_seq[v_i, v_t, feature_names.index('psych_supp_count')] = sem_agg.loc[valid_mask, 'psych_supp_count'].values

    if oracle and 'hidden_motivation_prev' in sem_agg.columns:
        if 'hidden_motivation_prev' in feature_names:
            X_seq[v_i, v_t, feature_names.index('hidden_motivation_prev')] = sem_agg.loc[valid_mask, 'hidden_motivation_prev'].values
        if 'hidden_soziale_integration_prev' in feature_names:
            X_seq[v_i, v_t, feature_names.index('hidden_soziale_integration_prev')] = sem_agg.loc[valid_mask, 'hidden_soziale_integration_prev'].values
        if 'hidden_erwartete_note_prev' in feature_names:
            X_seq[v_i, v_t, feature_names.index('hidden_erwartete_note_prev')] = sem_agg.loc[valid_mask, 'hidden_erwartete_note_prev'].values
        if 'hidden_overload_prev' in feature_names:
            X_seq[v_i, v_t, feature_names.index('hidden_overload_prev')] = sem_agg.loc[valid_mask, 'hidden_overload_prev'].values

    # 3. Targets zuweisen (Exakte DGP-Werte: 'abgeschlossen' vs. ['abgebrochen', 'exmatrikuliert', 'zeitueberschreitung'])
    df_abschluesse['is_dropout'] = df_abschluesse['status'].str.strip().isin(['abgebrochen', 'exmatrikuliert', 'zeitueberschreitung']).astype(int)
    df_abschluesse['is_grad'] = (df_abschluesse['status'].str.strip() == 'abgeschlossen').astype(int)
    
    studi_events = np.where(df_abschluesse['is_dropout'] == 1, 1, np.where(df_abschluesse['is_grad'] == 1, 2, 0))

    if target_type == 'gpa':
        y_seq[v_i, v_t, 0] = sem_agg.loc[valid_mask, 'gpa_clean'].values
    else:
        # Standard: 0.0 an allen Zeitschritten mit Daten
        y_seq[v_i, v_t, 0] = 0.0
        if target_type == 'competing_risks':
            y_seq[v_i, v_t, 1] = 0.0
            
        # Event am letzten Semester
        for i, row in enumerate(df_abschluesse.itertuples(index=False)):
            max_sem = min(int(row.studiendauer_semester), max_semesters)
            t_last = max_sem - 1
            if 0 <= t_last < max_semesters:
                if target_type == 'competing_risks':
                    y_seq[i, t_last, 0] = 1.0 if row.is_dropout == 1 else 0.0
                    y_seq[i, t_last, 1] = 1.0 if row.is_grad == 1 else 0.0
                else:
                    y_seq[i, t_last, 0] = 1.0 if row.is_dropout == 1 else 0.0

    return studis, X_seq, y_seq, studi_events, feature_names, feature_indices


# =========================================================================
# 2. EXAM SEQUENCE TENSOR (Klasse 7: Exam-GRU, Exam-Transformer, Regr.)
# =========================================================================
def build_exam_sequence_tensor(
    data_dir: Union[str, Path],
    max_exams: int = 50,
    mode: str = 'standard',
    temporal: str = 'prev',
    target_type: str = 'dropout',
    gradeblind: bool = False,
    blind: bool = False,
    oracle: bool = False,
    realistic: bool = False,
    inside_view: bool = False,
    backend: str = 'duckdb',
    right_censor_timeout: bool = False,
    include_exam_step_index: bool = False,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, List[str], Dict[str, Optional[int]]]:
    """
    Erstellt den 3D-Sequenztensor für Prüfungs-Modelle: (N, max_exams, n_features).
    `right_censor_timeout=True` behandelt `zeitueberschreitung` als Rechtszensierung statt als Abbruch.
    """
    gradeblind, blind, oracle, realistic, inside_view = _resolve_modes(
        mode, gradeblind, blind, oracle, realistic, inside_view
    )
    df_abschluesse, df_pruefungen = _load_raw_data(data_dir)

    df_pruefungen = _sort_exam_records_deterministically(df_pruefungen)
    df_pruefungen['is_fail'] = (~df_pruefungen['bestanden']).astype(int)
    df_pruefungen['cp_earned'] = np.where(df_pruefungen['bestanden'], df_pruefungen['cp'], 0)
    df_pruefungen['note_clean'] = df_pruefungen['note'].fillna(3.0)
    df_pruefungen['k_idx'] = df_pruefungen.groupby('studierenden_id').cumcount()

    prior_sem_hist = _compute_strict_prior_semester_exam_history(data_dir, df_abschluesse, df_pruefungen)
    df_pruefungen = df_pruefungen.merge(prior_sem_hist, on=['studierenden_id', 'fachsemester'], how='left')
    df_pruefungen['fails_prev_exam'] = df_pruefungen['prior_sem_fails'].fillna(0.0)
    df_pruefungen['cp_earned_prev_exam'] = df_pruefungen['prior_sem_cp_earned'].fillna(0.0)
    df_pruefungen['note_prev_exam'] = df_pruefungen['prior_sem_gpa'].fillna(3.0)
    df_pruefungen['fails_cum_prev'] = df_pruefungen['prior_cum_fails'].fillna(0.0)
    df_pruefungen['cp_cum_prev'] = df_pruefungen['prior_cum_cp'].fillna(0.0)
    df_pruefungen['gpa_cum_prev'] = df_pruefungen['prior_cum_gpa'].fillna(3.0)

    stg_lookup_ex = df_abschluesse.set_index('studierenden_id')['stg_name']
    cp_soll_ex = _map_cp_per_semester(df_pruefungen['studierenden_id'].map(stg_lookup_ex))
    df_pruefungen['cp_rueckstand'] = np.maximum(0.0, (df_pruefungen['fachsemester'] - 1) * cp_soll_ex - df_pruefungen['cp_cum_prev'])

    if 'hidden_motivation' in df_pruefungen.columns:
        df_pruefungen['hidden_motivation_prev'] = df_pruefungen['prior_hid_mot'].fillna(0.5)
        df_pruefungen['hidden_soziale_integration_prev'] = df_pruefungen['prior_hid_soz'].fillna(0.5)
        # hidden_erwartete_note wird in engine.py strikt vor Prüfungs- und Fähigkeits-Updates geloggt
        df_pruefungen['hidden_erwartete_note_prev'] = df_pruefungen['hidden_erwartete_note'].fillna(3.0)
        df_pruefungen['hidden_overload_prev'] = df_pruefungen['prior_hid_ovl'].fillna(0.0)

    if inside_view:
        feature_names: List[str] = [
            'hzb_note',
            'stg_BWL', 'stg_Maschinenbau', 'stg_Psychologie', 'stg_Soziale_Arbeit',
            'erwerbstaetigkeit_std',
            'fachsemester', 'versuch', 'cp_value', 'schwierigkeit',
            'support_vorher_fachlich', 'support_glz_fachlich',
            'support_vorher_ueberfachlich', 'support_glz_ueberfachlich',
            'support_vorher_psychosozial', 'support_glz_psychosozial',
            'hidden_motivation_prev', 'hidden_soziale_integration_prev',
        ]
        if not gradeblind:
            feature_names.append('hidden_erwartete_note_prev')
        feature_names.extend(['hidden_overload_prev', 'hidden_zeit_puffer'])
    else:
        feature_names: List[str] = [
            'hzb_note',
            'hzb_typ_ord',
            'stg_Informatik', 'stg_BWL', 'stg_Maschinenbau', 'stg_Psychologie', 'stg_Soziale_Arbeit'
        ]

        if not realistic:
            feature_names.extend(['migrationshintergrund', 'erstakademiker', 'erwerbstaetigkeit_std'])

        feature_names.extend(['fachsemester', 'versuch', 'cp_value'])
        if include_exam_step_index:
            feature_names.append('exam_step_k')
        if not realistic:
            feature_names.append('schwierigkeit')

        if not blind:
            if temporal == 'cum':
                feature_names.extend(['fails_cum_prev', 'cp_cum_prev', 'cp_rueckstand'])
                if not gradeblind:
                    feature_names.append('gpa_cum_prev')
            else:
                feature_names.extend(['fails_prev_exam', 'cp_earned_prev_exam', 'cp_rueckstand'])
                if not gradeblind:
                    feature_names.append('note_prev_exam')

        feature_names.extend([
            'support_vorher_fachlich', 'support_glz_fachlich',
            'support_vorher_ueberfachlich', 'support_glz_ueberfachlich'
        ])
        if not realistic:
            feature_names.extend(['support_vorher_psychosozial', 'support_glz_psychosozial'])

        if oracle:
            feature_names.extend(['hidden_motivation_prev', 'hidden_soziale_integration_prev'])
            if not gradeblind:
                feature_names.append('hidden_erwartete_note_prev')
            feature_names.extend(['hidden_overload_prev', 'hidden_zeit_puffer'])

    feature_indices: Dict[str, Optional[int]] = {
        'fach_glz': feature_names.index('support_glz_fachlich') if 'support_glz_fachlich' in feature_names else None,
        'fach_vorher': feature_names.index('support_vorher_fachlich') if 'support_vorher_fachlich' in feature_names else None,
        'uebf_glz': feature_names.index('support_glz_ueberfachlich') if 'support_glz_ueberfachlich' in feature_names else None,
        'uebf_vorher': feature_names.index('support_vorher_ueberfachlich') if 'support_vorher_ueberfachlich' in feature_names else None,
        'psych_glz': feature_names.index('support_glz_psychosozial') if 'support_glz_psychosozial' in feature_names else None,
        'psych_vorher': feature_names.index('support_vorher_psychosozial') if 'support_vorher_psychosozial' in feature_names else None,
    }

    n_features = len(feature_names)
    studis = df_abschluesse['studierenden_id'].unique()
    num_studis = len(studis)

    X_seq = np.full((num_studis, max_exams, n_features), PADDING_VALUE, dtype=np.float32)
    y_seq = np.full((num_studis, max_exams, 1), PADDING_VALUE, dtype=np.float32)

    stud_id_map = {sid: idx for idx, sid in enumerate(studis)}
    df_pruefungen['i_idx'] = df_pruefungen['studierenden_id'].map(stud_id_map)

    valid_mask = (df_pruefungen['k_idx'] < max_exams)
    v_i = df_pruefungen.loc[valid_mask, 'i_idx'].values
    v_k = df_pruefungen.loc[valid_mask, 'k_idx'].values

    # Demografische Werte vorbereiten
    df_abschluesse['hzb_typ_ord'] = df_abschluesse['hzb_typ'].map(HZB_ORDINAL_MAP).fillna(3.0)
    for s_name in STUDIENGAENGE_LIST:
        df_abschluesse[f"stg_{s_name.replace(' ', '_')}"] = (df_abschluesse['stg_name'] == s_name).astype(float)
    df_abschluesse['mig_f'] = df_abschluesse['migrationshintergrund'].fillna(False).astype(float)
    df_abschluesse['erst_f'] = df_abschluesse['erstakademiker'].fillna(False).astype(float)
    df_abschluesse['erw_f'] = pd.to_numeric(df_abschluesse['erwerbstaetigkeit_std'], errors='coerce').fillna(0.0)

    # 1. Statische Merkmale
    if 'hzb_note' in feature_names:
        X_seq[v_i, v_k, feature_names.index('hzb_note')] = df_abschluesse.loc[v_i, 'hzb_note'].values
    if 'hzb_typ_ord' in feature_names:
        X_seq[v_i, v_k, feature_names.index('hzb_typ_ord')] = df_abschluesse.loc[v_i, 'hzb_typ_ord'].values
    for s_name in STUDIENGAENGE_LIST:
        f_name = f"stg_{s_name.replace(' ', '_')}"
        if f_name in feature_names:
            X_seq[v_i, v_k, feature_names.index(f_name)] = df_abschluesse.loc[v_i, f_name].values

    if 'migrationshintergrund' in feature_names:
        X_seq[v_i, v_k, feature_names.index('migrationshintergrund')] = df_abschluesse.loc[v_i, 'mig_f'].values
    if 'erstakademiker' in feature_names:
        X_seq[v_i, v_k, feature_names.index('erstakademiker')] = df_abschluesse.loc[v_i, 'erst_f'].values
    if 'erwerbstaetigkeit_std' in feature_names:
        X_seq[v_i, v_k, feature_names.index('erwerbstaetigkeit_std')] = df_abschluesse.loc[v_i, 'erw_f'].values

    # 2. Prüfungs-Features
    mask = valid_mask
    if 'fachsemester' in feature_names:
        X_seq[v_i, v_k, feature_names.index('fachsemester')] = df_pruefungen.loc[mask, 'fachsemester'].values
    if 'versuch' in feature_names:
        X_seq[v_i, v_k, feature_names.index('versuch')] = df_pruefungen.loc[mask, 'versuch'].values
    if 'cp_value' in feature_names:
        X_seq[v_i, v_k, feature_names.index('cp_value')] = df_pruefungen.loc[mask, 'cp'].values
    if 'exam_step_k' in feature_names:
        X_seq[v_i, v_k, feature_names.index('exam_step_k')] = (v_k + 1).astype(np.float32)

    if 'schwierigkeit' in feature_names:
        X_seq[v_i, v_k, feature_names.index('schwierigkeit')] = df_pruefungen.loc[mask, 'schwierigkeit'].values

    if not blind and not inside_view:
        if temporal == 'cum':
            X_seq[v_i, v_k, feature_names.index('fails_cum_prev')] = df_pruefungen.loc[mask, 'fails_cum_prev'].values
            X_seq[v_i, v_k, feature_names.index('cp_cum_prev')] = df_pruefungen.loc[mask, 'cp_cum_prev'].values
            X_seq[v_i, v_k, feature_names.index('cp_rueckstand')] = df_pruefungen.loc[mask, 'cp_rueckstand'].values
            if not gradeblind:
                X_seq[v_i, v_k, feature_names.index('gpa_cum_prev')] = df_pruefungen.loc[mask, 'gpa_cum_prev'].values
        else:
            X_seq[v_i, v_k, feature_names.index('fails_prev_exam')] = df_pruefungen.loc[mask, 'fails_prev_exam'].values
            X_seq[v_i, v_k, feature_names.index('cp_earned_prev_exam')] = df_pruefungen.loc[mask, 'cp_earned_prev_exam'].values
            X_seq[v_i, v_k, feature_names.index('cp_rueckstand')] = df_pruefungen.loc[mask, 'cp_rueckstand'].values
            if not gradeblind:
                X_seq[v_i, v_k, feature_names.index('note_prev_exam')] = df_pruefungen.loc[mask, 'note_prev_exam'].values

    if 'support_vorher_fachlich' in feature_names:
        X_seq[v_i, v_k, feature_names.index('support_vorher_fachlich')] = df_pruefungen.loc[mask, 'support_vorher_fachlich'].values
    if 'support_glz_fachlich' in feature_names:
        X_seq[v_i, v_k, feature_names.index('support_glz_fachlich')] = df_pruefungen.loc[mask, 'support_glz_fachlich'].values
    if 'support_vorher_ueberfachlich' in feature_names:
        X_seq[v_i, v_k, feature_names.index('support_vorher_ueberfachlich')] = df_pruefungen.loc[mask, 'support_vorher_ueberfachlich'].values
    if 'support_glz_ueberfachlich' in feature_names:
        X_seq[v_i, v_k, feature_names.index('support_glz_ueberfachlich')] = df_pruefungen.loc[mask, 'support_glz_ueberfachlich'].values

    if 'support_vorher_psychosozial' in feature_names:
        X_seq[v_i, v_k, feature_names.index('support_vorher_psychosozial')] = df_pruefungen.loc[mask, 'support_vorher_psychosozial'].values
    if 'support_glz_psychosozial' in feature_names:
        X_seq[v_i, v_k, feature_names.index('support_glz_psychosozial')] = df_pruefungen.loc[mask, 'support_glz_psychosozial'].values

    if oracle and 'hidden_motivation_prev' in df_pruefungen.columns:
        if 'hidden_motivation_prev' in feature_names:
            X_seq[v_i, v_k, feature_names.index('hidden_motivation_prev')] = df_pruefungen.loc[mask, 'hidden_motivation_prev'].values
        if 'hidden_soziale_integration_prev' in feature_names:
            X_seq[v_i, v_k, feature_names.index('hidden_soziale_integration_prev')] = df_pruefungen.loc[mask, 'hidden_soziale_integration_prev'].values
        if 'hidden_erwartete_note_prev' in feature_names:
            X_seq[v_i, v_k, feature_names.index('hidden_erwartete_note_prev')] = df_pruefungen.loc[mask, 'hidden_erwartete_note_prev'].values
        if 'hidden_overload_prev' in feature_names:
            X_seq[v_i, v_k, feature_names.index('hidden_overload_prev')] = df_pruefungen.loc[mask, 'hidden_overload_prev'].values
        if 'hidden_zeit_puffer' in feature_names:
            X_seq[v_i, v_k, feature_names.index('hidden_zeit_puffer')] = df_abschluesse.loc[v_i, 'hidden_zeit_puffer'].fillna(60.0).values

    # 3. Targets zuweisen
    drop_statuses = ['abgebrochen', 'exmatrikuliert'] if right_censor_timeout else ['abgebrochen', 'exmatrikuliert', 'zeitueberschreitung']
    df_abschluesse['is_dropout'] = df_abschluesse['status'].str.strip().str.lower().isin(drop_statuses).astype(int)
    studi_events = df_abschluesse['is_dropout'].values

    if target_type == 'gpa':
        y_seq[v_i, v_k, 0] = df_pruefungen.loc[mask, 'note_clean'].values
    else:
        y_seq[v_i, v_k, 0] = 0.0
        df_pruefungen['exam_count_total'] = df_pruefungen.groupby('studierenden_id')['pruefung_id'].transform('count')
        last_exam_mask = mask & (df_pruefungen['k_idx'] == (df_pruefungen['exam_count_total'] - 1))
        last_i = df_pruefungen.loc[last_exam_mask, 'i_idx'].values
        last_k = df_pruefungen.loc[last_exam_mask, 'k_idx'].values
        y_seq[last_i, last_k, 0] = df_abschluesse.loc[last_i, 'is_dropout'].values

    return studis, X_seq, y_seq, studi_events, feature_names, feature_indices


# =========================================================================
# 3. SEMESTER PANEL DATAFRAME (Klasse 5: Extended Cox, DeepSurv, DML)
# =========================================================================
def build_semester_panel_df(
    data_dir: Union[str, Path],
    mode: str = 'standard',
    temporal: str = 'prev',
    gradeblind: bool = False,
    blind: bool = False,
    oracle: bool = False,
    realistic: bool = False,
    inside_view: bool = False,
    backend: str = 'duckdb',
    right_censor_timeout: bool = False,
) -> Tuple[pd.DataFrame, List[str], str, Dict[str, Optional[str]]]:
    """
    Erstellt ein Person-Semester Längsschnitt-Panel im Counting Process Format
    (t_start, t_stop, event, X_features...).
    """
    gradeblind, blind, oracle, realistic, inside_view = _resolve_modes(
        mode, gradeblind, blind, oracle, realistic, inside_view
    )
    df_abschluesse, df_pruefungen = _load_raw_data(data_dir)

    df_pruefungen['cp_earned'] = np.where(df_pruefungen['bestanden'], df_pruefungen['cp'], 0)
    df_pruefungen['is_fail'] = np.where(~df_pruefungen['bestanden'], 1, 0)
    df_pruefungen['is_zweitversuch'] = (df_pruefungen['versuch'] == 2).astype(int)
    df_pruefungen['is_drittversuch'] = (df_pruefungen['versuch'] >= 3).astype(int)

    pr_sem = df_pruefungen.groupby(['studierenden_id', 'fachsemester']).agg({
        'support_glz_fachlich': 'sum',
        'support_glz_ueberfachlich': 'sum',
        'support_glz_psychosozial': 'sum',
        'cp_earned': 'sum',
        'is_fail': 'sum',
        'is_zweitversuch': 'sum',
        'is_drittversuch': 'sum',
        'versuch': 'max',
        'schwierigkeit': 'mean',
        'note': 'mean',
        'hidden_motivation': 'mean',
        'hidden_soziale_integration': 'mean',
        'hidden_erwartete_note': 'mean',
        'hidden_overload': 'mean'
    }).reset_index().rename(columns={
        'is_zweitversuch': 'n_zweitversuche',
        'is_drittversuch': 'n_drittversuche',
        'versuch': 'max_versuch',
        'schwierigkeit': 'mean_schwierigkeit',
    }).sort_values(['studierenden_id', 'fachsemester']).reset_index(drop=True)

    pr_sem = _merge_enrolled_semesters_and_support(data_dir, df_abschluesse, pr_sem)
    stg_lookup_p = df_abschluesse.set_index('studierenden_id')['stg_name']
    cp_soll_p = _map_cp_per_semester(pr_sem['studierenden_id'].map(stg_lookup_p))

    pr_sem['t_start'] = pr_sem['fachsemester'] - 1
    pr_sem['t_stop'] = pr_sem['fachsemester']

    pr_sem['cum_cp'] = pr_sem.groupby('studierenden_id')['cp_earned'].cumsum()
    pr_sem['cum_fails'] = pr_sem.groupby('studierenden_id')['is_fail'].cumsum()
    pr_sem['note_clean'] = pr_sem.groupby('studierenden_id')['note'].ffill().fillna(3.0)
    pr_sem['gpa_cum'] = pr_sem.groupby('studierenden_id')['note_clean'].expanding().mean().reset_index(level=0, drop=True)
    pr_sem['gpa_cum_vorher'] = pr_sem.groupby('studierenden_id')['gpa_cum'].shift(1).fillna(3.0)

    pr_sem['cum_cp_vorher'] = pr_sem.groupby('studierenden_id')['cum_cp'].shift(1).fillna(0.0)
    pr_sem['cum_fails_vorher'] = pr_sem.groupby('studierenden_id')['cum_fails'].shift(1).fillna(0.0)
    pr_sem['fails_prev'] = pr_sem.groupby('studierenden_id')['is_fail'].shift(1).fillna(0)
    pr_sem['delta_cp_prev'] = pr_sem.groupby('studierenden_id')['cp_earned'].shift(1).fillna(0.0)
    pr_sem['gpa_prev'] = pr_sem.groupby('studierenden_id')['note_clean'].shift(1).fillna(3.0)
    # Strikt prä-semesterliche (< t) Versuchs- und Schwierigkeitsmerkmale (verhindert Post-Treatment-Leckage in Semester t)
    for lag_col in ('n_zweitversuche', 'n_drittversuche', 'max_versuch', 'mean_schwierigkeit'):
        if lag_col in pr_sem.columns:
            pr_sem[lag_col] = pr_sem.groupby('studierenden_id')[lag_col].shift(1).fillna(0.0)
    pr_sem['is_first_semester'] = (pr_sem['fachsemester'] == 1).astype(float)
    pr_sem['cp_rueckstand'] = np.maximum(0.0, (pr_sem['fachsemester'] - 1) * cp_soll_p - pr_sem['cum_cp_vorher'])

    pr_sem['fach_supp_count'] = pr_sem['support_glz_fachlich']
    pr_sem['uebf_supp_count'] = pr_sem['support_glz_ueberfachlich']
    pr_sem['psych_supp_count'] = pr_sem['support_glz_psychosozial']
    pr_sem['fach_supp_active'] = pr_sem['support_glz_fachlich']
    pr_sem['uebf_supp_active'] = pr_sem['support_glz_ueberfachlich']
    pr_sem['psych_supp_active'] = pr_sem['support_glz_psychosozial']

    if 'hidden_motivation' in pr_sem.columns:
        pr_sem['hidden_motivation_prev'] = pr_sem.groupby('studierenden_id')['hidden_motivation'].shift(1)
        pr_sem['hidden_soziale_integration_prev'] = pr_sem.groupby('studierenden_id')['hidden_soziale_integration'].shift(1)
        # In engine.py wird hidden_erwartete_note VOR dem Prüfungs-Update geloggt (prä-interventionell in Semester t)
        pr_sem['hidden_erwartete_note_prev'] = pr_sem['hidden_erwartete_note'].fillna(3.0)
        pr_sem['hidden_overload_prev'] = pr_sem.groupby('studierenden_id')['hidden_overload'].shift(1).fillna(0.0)

    drop_statuses = ['abgebrochen', 'exmatrikuliert'] if right_censor_timeout else ['abgebrochen', 'exmatrikuliert', 'zeitueberschreitung']
    df_abschluesse['is_dropout'] = df_abschluesse['status'].str.strip().str.lower().isin(drop_statuses).astype(int)
    df_abschluesse['is_grad'] = (df_abschluesse['status'].str.strip().str.lower() == 'abgeschlossen').astype(int)
    df_abschluesse['hzb_typ_ord'] = df_abschluesse['hzb_typ'].map(HZB_ORDINAL_MAP).fillna(3.0)
    df_abschluesse['migrationshintergrund'] = df_abschluesse['migrationshintergrund'].fillna(False).astype(float)
    df_abschluesse['erstakademiker'] = df_abschluesse['erstakademiker'].fillna(False).astype(float)
    df_abschluesse['erwerbstaetigkeit_std'] = pd.to_numeric(df_abschluesse['erwerbstaetigkeit_std'], errors='coerce').fillna(0.0)
    for s_name in STUDIENGAENGE_LIST:
        df_abschluesse[f"stg_{s_name.replace(' ', '_')}"] = (df_abschluesse['stg_name'] == s_name).astype(float)

    stud_cols = [
        'studierenden_id', 'status', 'is_dropout', 'is_grad', 'studiendauer_semester',
        'hzb_note', 'hzb_typ_ord', 'stg_name', 'migrationshintergrund', 'erstakademiker',
        'erwerbstaetigkeit_std', 'hidden_zeit_puffer',
        'motivation_initial', 'soziale_integration_initial',
    ] + [f"stg_{s.replace(' ', '_')}" for s in STUDIENGAENGE_LIST]
    stud_cols = [c for c in stud_cols if c in df_abschluesse.columns]

    panel_df = pr_sem.merge(df_abschluesse[stud_cols], on='studierenden_id', how='left')
    if 'hidden_motivation_prev' in panel_df.columns:
        if 'motivation_initial' in panel_df.columns:
            panel_df['hidden_motivation_prev'] = panel_df['hidden_motivation_prev'].fillna(panel_df['motivation_initial'])
        if 'soziale_integration_initial' in panel_df.columns:
            panel_df['hidden_soziale_integration_prev'] = panel_df['hidden_soziale_integration_prev'].fillna(panel_df['soziale_integration_initial'])
        panel_df['hidden_motivation_prev'] = panel_df['hidden_motivation_prev'].fillna(0.5)
        panel_df['hidden_soziale_integration_prev'] = panel_df['hidden_soziale_integration_prev'].fillna(0.5)

    panel_df['event'] = np.where((panel_df['fachsemester'] == panel_df['studiendauer_semester']) & (panel_df['is_dropout'] == 1), 1, 0)
    panel_df['competing_event'] = np.where(
        panel_df['fachsemester'] == panel_df['studiendauer_semester'],
        np.where(panel_df['is_dropout'] == 1, 1, np.where(panel_df['is_grad'] == 1, 2, 0)),
        0
    )
    panel_df['delta_gpa'] = panel_df['gpa_prev'] - panel_df['hzb_note']

    if inside_view:
        feature_cols: List[str] = ['hzb_note'] + [f"stg_{s.replace(' ', '_')}" for s in STUDIENGAENGE_LIST[1:]]
        feature_cols.extend(['erwerbstaetigkeit_std', 'n_zweitversuche', 'n_drittversuche', 'max_versuch', 'mean_schwierigkeit'])
        feature_cols.extend(['fach_supp_count', 'uebf_supp_count', 'psych_supp_count'])
        if 'hidden_motivation_prev' in panel_df.columns:
            feature_cols.extend([
                'hidden_motivation_prev',
                'hidden_soziale_integration_prev',
            ])
            if not gradeblind:
                feature_cols.append('hidden_erwartete_note_prev')
            feature_cols.extend([
                'hidden_overload_prev',
                'hidden_zeit_puffer_static'
            ])
            panel_df['hidden_zeit_puffer_static'] = panel_df['hidden_zeit_puffer'].fillna(60.0)
    else:
        feature_cols: List[str] = ['hzb_note', 'hzb_typ_ord'] + [f"stg_{s.replace(' ', '_')}" for s in STUDIENGAENGE_LIST[1:]]

        if not realistic:
            feature_cols.extend(['migrationshintergrund', 'erstakademiker', 'erwerbstaetigkeit_std'])

        if not blind:
            if temporal == 'cum':
                feature_cols.extend(['cum_fails_vorher', 'cum_cp_vorher', 'cp_rueckstand'])
                if not gradeblind:
                    feature_cols.append('gpa_cum_vorher')
            else:
                feature_cols.extend(['fails_prev', 'delta_cp_prev', 'cp_rueckstand'])
                if not gradeblind:
                    feature_cols.append('gpa_prev')
            feature_cols.extend(['n_zweitversuche', 'n_drittversuche', 'max_versuch'])
            if not realistic:
                feature_cols.append('mean_schwierigkeit')
            feature_cols.append('is_first_semester')

        feature_cols.extend(['fach_supp_count', 'uebf_supp_count'])
        if not realistic:
            feature_cols.append('psych_supp_count')

        if oracle and 'hidden_motivation_prev' in panel_df.columns:
            feature_cols.extend([
                'hidden_motivation_prev',
                'hidden_soziale_integration_prev',
            ])
            if not gradeblind:
                feature_cols.append('hidden_erwartete_note_prev')
            feature_cols.extend([
                'hidden_overload_prev',
                'hidden_zeit_puffer_static'
            ])
            panel_df['hidden_zeit_puffer_static'] = panel_df['hidden_zeit_puffer'].fillna(60.0)

    feature_indices = {
        'fach_supp': 'fach_supp_count',
        'uebf_supp': 'uebf_supp_count',
        'psych_supp': 'psych_supp_count' if not realistic else None
    }

    return panel_df, feature_cols, 'event', feature_indices


# =========================================================================
# 3b. EXAM PANEL DATAFRAME (Klasse 5b: Extended Exam Survival)
# =========================================================================
def build_exam_panel_df(
    data_dir: Union[str, Path],
    mode: str = 'standard',
    temporal: str = 'prev',
    gradeblind: bool = False,
    blind: bool = False,
    oracle: bool = False,
    realistic: bool = False,
    inside_view: bool = False,
    backend: str = 'duckdb'
) -> Tuple[pd.DataFrame, List[str], str, Dict[str, Optional[str]]]:
    """
    Erstellt ein Person-Prüfung Counting Process Längsschnitt-Panel für Cox-Modelle auf Prüfungsebene.
    """
    gradeblind, blind, oracle, realistic, inside_view = _resolve_modes(
        mode, gradeblind, blind, oracle, realistic, inside_view
    )
    df_abschluesse, df_pruefungen = _load_raw_data(data_dir)

    df_pruefungen = _sort_exam_records_deterministically(df_pruefungen)
    df_pruefungen['is_fail'] = (~df_pruefungen['bestanden']).astype(int)
    df_pruefungen['cp_earned'] = np.where(df_pruefungen['bestanden'], df_pruefungen['cp'], 0)
    df_pruefungen['note_clean'] = df_pruefungen['note'].fillna(3.0)

    df_pruefungen['t_start'] = df_pruefungen.groupby('studierenden_id').cumcount()
    df_pruefungen['t_stop'] = df_pruefungen['t_start'] + 1
    df_pruefungen['exam_count_total'] = df_pruefungen.groupby('studierenden_id')['t_start'].transform('count')
    df_pruefungen['is_last_exam'] = df_pruefungen['t_stop'] == df_pruefungen['exam_count_total']

    prior_sem_ep = _compute_strict_prior_semester_exam_history(data_dir, df_abschluesse, df_pruefungen)
    df_pruefungen = df_pruefungen.merge(prior_sem_ep, on=['studierenden_id', 'fachsemester'], how='left')
    df_pruefungen['fails_prev'] = df_pruefungen['prior_sem_fails'].fillna(0.0)
    df_pruefungen['delta_cp_prev'] = df_pruefungen['prior_sem_cp_earned'].fillna(0.0)
    df_pruefungen['gpa_prev'] = df_pruefungen['prior_sem_gpa'].fillna(3.0)
    df_pruefungen['fails_cum_prev'] = df_pruefungen['prior_cum_fails'].fillna(0.0)
    df_pruefungen['cp_cum_prev'] = df_pruefungen['prior_cum_cp'].fillna(0.0)
    df_pruefungen['gpa_cum_prev'] = df_pruefungen['prior_cum_gpa'].fillna(3.0)

    stg_lookup_ep = df_abschluesse.set_index('studierenden_id')['stg_name']
    cp_soll_ep = _map_cp_per_semester(df_pruefungen['studierenden_id'].map(stg_lookup_ep))
    df_pruefungen['cp_rueckstand'] = np.maximum(0.0, (df_pruefungen['fachsemester'] - 1) * cp_soll_ep - df_pruefungen['cp_cum_prev'])
    df_pruefungen['cp_value'] = df_pruefungen['cp']

    if 'hidden_motivation' in df_pruefungen.columns:
        df_pruefungen['hidden_motivation_prev'] = df_pruefungen['prior_hid_mot'].fillna(0.5)
        df_pruefungen['hidden_soziale_integration_prev'] = df_pruefungen['prior_hid_soz'].fillna(0.5)
        df_pruefungen['hidden_erwartete_note_prev'] = df_pruefungen['hidden_erwartete_note'].fillna(3.0)
        df_pruefungen['hidden_overload_prev'] = df_pruefungen['prior_hid_ovl'].fillna(0.0)

    df_abschluesse['is_dropout'] = df_abschluesse['status'].str.strip().str.lower().isin(
        ['abgebrochen', 'exmatrikuliert', 'zeitueberschreitung']
    ).astype(int)
    df_abschluesse['is_grad'] = (df_abschluesse['status'].str.strip().str.lower() == 'abgeschlossen').astype(int)
    df_abschluesse['hzb_typ_ord'] = df_abschluesse['hzb_typ'].map(HZB_ORDINAL_MAP).fillna(3.0)
    for s_name in STUDIENGAENGE_LIST:
        df_abschluesse[f"stg_{s_name.replace(' ', '_')}"] = (df_abschluesse['stg_name'] == s_name).astype(float)

    stud_cols = ['studierenden_id', 'status', 'is_dropout', 'is_grad', 'hzb_note', 'hzb_typ_ord', 'migrationshintergrund', 'erstakademiker', 'erwerbstaetigkeit_std'] + [f"stg_{s.replace(' ', '_')}" for s in STUDIENGAENGE_LIST]
    stud_cols = [c for c in stud_cols if c in df_abschluesse.columns]

    panel_df = df_pruefungen.merge(df_abschluesse[stud_cols], on='studierenden_id', how='left')
    panel_df['event'] = np.where(panel_df['is_last_exam'] & (panel_df['is_dropout'] == 1), 1, 0)
    panel_df['competing_event'] = np.where(
        panel_df['is_last_exam'],
        np.where(panel_df['is_dropout'] == 1, 1, np.where(panel_df['is_grad'] == 1, 2, 0)),
        0
    )

    if inside_view:
        feature_cols: List[str] = ['hzb_note'] + [f"stg_{s.replace(' ', '_')}" for s in STUDIENGAENGE_LIST[1:]]
        feature_cols.extend(['erwerbstaetigkeit_std', 'fachsemester', 'versuch', 'cp_value', 'schwierigkeit'])
        feature_cols.extend(['support_vorher_fachlich', 'support_glz_fachlich',
                             'support_vorher_ueberfachlich', 'support_glz_ueberfachlich',
                             'support_vorher_psychosozial', 'support_glz_psychosozial'])
        if 'hidden_motivation_prev' in panel_df.columns:
            feature_cols.extend(['hidden_motivation_prev', 'hidden_soziale_integration_prev'])
            if not gradeblind:
                feature_cols.append('hidden_erwartete_note_prev')
            feature_cols.extend(['hidden_overload_prev', 'hidden_zeit_puffer'])
            panel_df['hidden_zeit_puffer'] = panel_df['hidden_zeit_puffer'].fillna(60.0)
    else:
        feature_cols: List[str] = ['hzb_note', 'hzb_typ_ord'] + [f"stg_{s.replace(' ', '_')}" for s in STUDIENGAENGE_LIST[1:]]
        if not realistic:
            feature_cols.extend(['migrationshintergrund', 'erstakademiker', 'erwerbstaetigkeit_std'])
        feature_cols.extend(['fachsemester', 'versuch', 'cp_value'])
        if not realistic:
            feature_cols.append('schwierigkeit')

        if not blind:
            if temporal == 'cum':
                feature_cols.extend(['fails_cum_prev', 'cp_cum_prev', 'cp_rueckstand'])
                if not gradeblind:
                    feature_cols.append('gpa_cum_prev')
            else:
                feature_cols.extend(['fails_prev', 'delta_cp_prev', 'cp_rueckstand'])
                if not gradeblind:
                    feature_cols.append('gpa_prev')

        feature_cols.extend(['support_vorher_fachlich', 'support_glz_fachlich',
                             'support_vorher_ueberfachlich', 'support_glz_ueberfachlich'])
        if not realistic:
            feature_cols.extend(['support_vorher_psychosozial', 'support_glz_psychosozial'])

        if oracle and 'hidden_motivation_prev' in panel_df.columns:
            feature_cols.extend(['hidden_motivation_prev', 'hidden_soziale_integration_prev'])
            if not gradeblind:
                feature_cols.append('hidden_erwartete_note_prev')
            feature_cols.extend(['hidden_overload_prev', 'hidden_zeit_puffer'])
            panel_df['hidden_zeit_puffer'] = panel_df['hidden_zeit_puffer'].fillna(60.0)
        panel_df['hidden_zeit_puffer'] = panel_df['hidden_zeit_puffer'].fillna(60.0)
    feature_indices = {
        'fach_glz': 'support_glz_fachlich',
        'fach_vorher': 'support_vorher_fachlich',
        'uebf_glz': 'support_glz_ueberfachlich',
        'uebf_vorher': 'support_vorher_ueberfachlich',
        'psych_glz': 'support_glz_psychosozial' if not realistic else None,
        'psych_vorher': 'support_vorher_psychosozial' if not realistic else None
    }

    return panel_df, feature_cols, 'event', feature_indices


# =========================================================================
# 4. LANDMARK DATASET (Klassen 1, 2a, 4: S1-S2 Landmark bis T0=2)
# =========================================================================
def build_landmark_dataset(
    data_dir: Union[str, Path],
    t0: int = 2,
    mode: str = 'standard',
    target: str = 'dropout',
    target_type: str = 'binary',
    graduates_only: bool = False,
    strict_after_t0: Optional[bool] = None,
    gradeblind: bool = False,
    blind: bool = False,
    oracle: bool = False,
    realistic: bool = False,
    inside_view: bool = False,
    backend: str = 'duckdb'
) -> Tuple[pd.DataFrame, List[str], str, Dict[str, Optional[str]]]:
    """
    Erstellt ein statisches Landmark-Dataset mit Aggregaten bis Semester T0 (Default: 2;
    für T0=0 reine Immatrikulations-Stammdaten vor Semester 1).
    Für `t0 > 0` ist `strict_after_t0` standardmäßig `True`, sodass ausschließlich zu Beginn
    von Semester `t0 + 1` noch aktive Studierende (`studiendauer_semester > t0`) im Risk-Set
    enthalten sind (verhindert retrospektive Einschlüsse bereits in Semester `t0` Exmatrikulierter).
    """
    if strict_after_t0 is None:
        strict_after_t0 = bool(t0 > 0)
    gradeblind, blind, oracle, realistic, inside_view = _resolve_modes(
        mode, gradeblind, blind, oracle, realistic, inside_view
    )
    df_abschluesse, df_pruefungen = _load_raw_data(data_dir)

    if t0 <= 0:
        df_valid = df_abschluesse.copy()
    elif strict_after_t0:
        df_valid = df_abschluesse[df_abschluesse['studiendauer_semester'] > t0].copy()
    else:
        df_valid = df_abschluesse[df_abschluesse['studiendauer_semester'] >= t0].copy()
    if graduates_only:
        df_valid = df_valid[df_valid['status'].str.strip().str.lower().isin(
            ['abgeschlossen', 'absolviert', 'abschluss', 'bestanden', 'erfolgreich']
        )].copy()

    df_pruefungen['cp_earned'] = np.where(df_pruefungen['bestanden'], df_pruefungen['cp'], 0)
    df_pruefungen['is_fail'] = np.where(~df_pruefungen['bestanden'], 1, 0)
    pr_t0 = df_pruefungen[df_pruefungen['fachsemester'] <= t0]

    lm_agg = pr_t0.groupby('studierenden_id').agg({
        'cp_earned': 'sum',
        'is_fail': 'sum',
        'note': 'mean',
        'support_glz_fachlich': 'sum',
        'support_glz_ueberfachlich': 'sum',
        'support_glz_psychosozial': 'sum',
        'hidden_motivation': 'mean',
        'hidden_soziale_integration': 'mean',
        'hidden_erwartete_note': 'mean',
        'hidden_overload': 'mean'
    }).reset_index().rename(columns={
        'cp_earned': 'cp_s1s2',
        'is_fail': 'fails_s1s2',
        'note': 'gpa_s1s2',
        'support_glz_fachlich': 'fach_supp_s1s2',
        'support_glz_ueberfachlich': 'uebf_supp_s1s2',
        'support_glz_psychosozial': 'psych_supp_s1s2',
        'hidden_motivation': 'hidden_motivation_s1s2',
        'hidden_soziale_integration': 'hidden_soziale_integration_s1s2',
        'hidden_erwartete_note': 'hidden_erwartete_note_s1s2',
        'hidden_overload': 'hidden_overload_s1s2'
    })

    df_lm = pd.merge(df_valid, lm_agg, on='studierenden_id', how='left')
    df_lm['cp_s1s2'] = df_lm['cp_s1s2'].fillna(0.0)
    df_lm['fails_s1s2'] = df_lm['fails_s1s2'].fillna(0.0)
    df_lm['gpa_s1s2'] = df_lm['gpa_s1s2'].fillna(3.0)
    df_lm['fach_supp_s1s2'] = df_lm['fach_supp_s1s2'].fillna(0.0)
    df_lm['uebf_supp_s1s2'] = df_lm['uebf_supp_s1s2'].fillna(0.0)
    df_lm['psych_supp_s1s2'] = df_lm['psych_supp_s1s2'].fillna(0.0)

    if 'motivation_initial' in df_lm.columns:
        df_lm['hidden_motivation_s1s2'] = df_lm['hidden_motivation_s1s2'].fillna(df_lm['motivation_initial'])
        df_lm['hidden_soziale_integration_s1s2'] = df_lm['hidden_soziale_integration_s1s2'].fillna(df_lm['soziale_integration_initial'])
        df_lm['hidden_erwartete_note_s1s2'] = df_lm['hidden_erwartete_note_s1s2'].fillna(df_lm['hidden_erwartete_note_initial'])
    df_lm['hidden_motivation_s1s2'] = df_lm['hidden_motivation_s1s2'].fillna(0.5)
    df_lm['hidden_soziale_integration_s1s2'] = df_lm['hidden_soziale_integration_s1s2'].fillna(0.5)
    df_lm['hidden_erwartete_note_s1s2'] = df_lm['hidden_erwartete_note_s1s2'].fillna(3.0)
    df_lm['hidden_overload_s1s2'] = df_lm['hidden_overload_s1s2'].fillna(0.0)
    if 'hidden_zeit_puffer' in df_lm.columns:
        df_lm['hidden_zeit_puffer'] = df_lm['hidden_zeit_puffer'].fillna(60.0)

    df_lm['hzb_typ_ord'] = df_lm['hzb_typ'].map(HZB_ORDINAL_MAP).fillna(3.0)
    for s_name in STUDIENGAENGE_LIST:
        df_lm[f"stg_{s_name.replace(' ', '_')}"] = (df_lm['stg_name'] == s_name).astype(float)

    if target == 'abschlussnote':
        if not graduates_only:
            raise ValueError(
                "build_landmark_dataset mit target='abschlussnote' erfordert graduates_only=True, "
                "um keine fiktive Note (3.0) für Studienabbrecher zu imputieren."
            )
        target_col = 'abschlussnote'
        df_lm[target_col] = pd.to_numeric(df_lm['abschlussnote'], errors='coerce')
        df_lm = df_lm.dropna(subset=[target_col]).copy().reset_index(drop=True)
    elif target == 'status':
        target_col = 'status'
    else:
        target_col = 'is_dropout'
        df_lm['is_dropout'] = df_lm['status'].str.strip().str.lower().isin(
            ['abgebrochen', 'exmatrikuliert', 'zeitueberschreitung']
        ).astype(int)

    if inside_view:
        feature_cols: List[str] = ['hzb_note'] + [f"stg_{s.replace(' ', '_')}" for s in STUDIENGAENGE_LIST]
        feature_cols.extend(['erwerbstaetigkeit_std'])
        if t0 > 0:
            feature_cols.extend(['fach_supp_s1s2', 'uebf_supp_s1s2', 'psych_supp_s1s2'])
            feature_cols.extend(['hidden_motivation_s1s2', 'hidden_soziale_integration_s1s2'])
            if not gradeblind:
                feature_cols.append('hidden_erwartete_note_s1s2')
            feature_cols.extend(['hidden_overload_s1s2', 'hidden_zeit_puffer'])
        else:
            for c_init in ('motivation_initial', 'soziale_integration_initial'):
                if c_init in df_lm.columns:
                    feature_cols.append(c_init)
            if not gradeblind and 'hidden_erwartete_note_initial' in df_lm.columns:
                feature_cols.append('hidden_erwartete_note_initial')
            if 'hidden_zeit_puffer' in df_lm.columns:
                feature_cols.append('hidden_zeit_puffer')
    else:
        feature_cols: List[str] = ['hzb_note', 'hzb_typ_ord'] + [f"stg_{s.replace(' ', '_')}" for s in STUDIENGAENGE_LIST]

        if not realistic:
            feature_cols.extend(['migrationshintergrund', 'erstakademiker', 'erwerbstaetigkeit_std'])

        if t0 > 0 and not blind:
            feature_cols.extend(['cp_s1s2', 'fails_s1s2'])
            if not gradeblind:
                feature_cols.append('gpa_s1s2')

        if t0 > 0:
            feature_cols.extend(['fach_supp_s1s2', 'uebf_supp_s1s2'])
            if not realistic:
                feature_cols.append('psych_supp_s1s2')

        if oracle:
            if t0 > 0:
                feature_cols.extend(['hidden_motivation_s1s2', 'hidden_soziale_integration_s1s2'])
                if not gradeblind:
                    feature_cols.append('hidden_erwartete_note_s1s2')
                feature_cols.extend(['hidden_overload_s1s2', 'hidden_zeit_puffer'])
            else:
                for c_init in ('motivation_initial', 'soziale_integration_initial'):
                    if c_init in df_lm.columns:
                        feature_cols.append(c_init)
                if not gradeblind and 'hidden_erwartete_note_initial' in df_lm.columns:
                    feature_cols.append('hidden_erwartete_note_initial')
                if 'hidden_zeit_puffer' in df_lm.columns:
                    feature_cols.append('hidden_zeit_puffer')

    feature_indices = {
        'fach_supp': 'fach_supp_s1s2',
        'uebf_supp': 'uebf_supp_s1s2',
        'psych_supp': 'psych_supp_s1s2' if not realistic else None
    }

    return df_lm, feature_cols, target_col, feature_indices


# =========================================================================
# 5. NEXT-EXAM AUTOREGRESSIVE DATASET & CENTRALIZED SPLIT / SCALING HELPERS
# =========================================================================
def prepare_next_exam_dataset(
    data_dir: Union[str, Path],
    max_history_len: int = 30,
    mode: str = 'standard',
    temporal: str = 'prev',
    gradeblind: bool = False,
    blind: bool = False,
    oracle: bool = False,
    realistic: bool = False,
    inside_view: bool = False,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Erstellt Paare von (Historie 1..k, Kontext k+1 -> Note k+1, Bestanden k+1)
    für die autoregressiven Dual-Head Next-Exam Modelle (GRU & Transformer)
    mit konsistenter Unterstützung für mode ('standard', 'gradeblind', 'realistic', 'oracle').
    """
    gradeblind, blind, oracle, realistic, inside_view = _resolve_modes(
        mode, gradeblind, blind, oracle, realistic, inside_view
    )
    df_ab, df_pr = _load_raw_data(data_dir)

    df_pr = _sort_exam_records_deterministically(df_pr)
    df_pr['bestanden_int'] = df_pr['bestanden'].astype(int)
    df_pr['note_clean'] = np.where(
        ~df_pr['bestanden'],
        df_pr['note'].fillna(5.0),
        df_pr['note'].fillna(3.0)
    )

    df_ab['hzb_ord'] = df_ab['hzb_typ'].map(HZB_ORDINAL_MAP).fillna(3.0)
    demo_cols = ['hzb_note', 'hzb_ord']
    if not realistic:
        demo_cols.extend(['erwerbstaetigkeit_std', 'erstakademiker'])
    demo_dict = df_ab.set_index('studierenden_id')[demo_cols].to_dict('index')

    # Historien-Features (1..k)
    hist_feats = ['versuch']
    if not realistic:
        hist_feats.append('schwierigkeit')
    hist_feats.extend(['cp', 'bestanden_int'])
    if not gradeblind:
        hist_feats.append('note_clean')
    hist_feats.extend([
        'support_vorher_fachlich', 'support_vorher_ueberfachlich',
        'support_glz_fachlich', 'support_glz_ueberfachlich',
    ])
    if not realistic:
        hist_feats.extend(['support_vorher_psychosozial', 'support_glz_psychosozial'])
    hist_feats.append('fachsemester')

    if oracle and 'hidden_motivation' in df_pr.columns:
        for h_col, default_val in [
            ('hidden_motivation', 0.5),
            ('hidden_soziale_integration', 0.5),
            ('hidden_erwartete_note', 3.0),
            ('hidden_overload', 0.0),
        ]:
            if gradeblind and h_col == 'hidden_erwartete_note':
                continue
            if h_col in df_pr.columns:
                df_pr[h_col] = df_pr[h_col].fillna(default_val)
                hist_feats.append(h_col)

    # Kontext-Spalten für Prüfung k+1 (alle außer Zielvariablen bestanden_int & note_clean)
    ctx_feat_indices = np.array(
        [i for i, f in enumerate(hist_feats) if f not in ('bestanden_int', 'note_clean')],
        dtype=np.int64,
    )

    # Vektorisierte / vorallokierte NumPy-Konstruktion (identische Semantik, ~2s statt ~50 Min. auf 1 vCPU)
    sids_col = df_pr['studierenden_id'].to_numpy()
    n_rows_pr = len(sids_col)
    if n_rows_pr == 0:
        return (
            np.empty((0, max_history_len, len(hist_feats)), dtype=np.float32),
            np.empty((0, len(ctx_feat_indices) + len(demo_cols)), dtype=np.float32),
            np.empty((0,), dtype=np.float32),
            np.empty((0,), dtype=np.float32),
            np.empty((0,), dtype=sids_col.dtype),
        )

    change_pos = np.flatnonzero(sids_col[1:] != sids_col[:-1]) + 1
    starts = np.concatenate(([0], change_pos))
    ends = np.concatenate((change_pos, [n_rows_pr]))
    group_sids = sids_col[starts]
    n_groups = len(starts)
    print(f"[FeatureBuilder] Erstelle Autoregressive Next-Exam Samples für {n_groups} Studierende (mode={mode}) ...")

    # Demographie einmalig als dichtes float32-Lookup pro Gruppe aufbauen
    ab_dedup = df_ab.drop_duplicates(subset=['studierenden_id']).set_index('studierenden_id')
    ab_aligned = ab_dedup.reindex(group_sids)
    demo_mat = np.empty((n_groups, 2 if realistic else 4), dtype=np.float32)
    demo_mat[:, 0] = pd.to_numeric(ab_aligned['hzb_note'], errors='coerce').fillna(2.5).to_numpy(dtype=np.float32)
    demo_mat[:, 1] = pd.to_numeric(ab_aligned['hzb_ord'], errors='coerce').fillna(3.0).to_numpy(dtype=np.float32)
    if not realistic:
        demo_mat[:, 2] = pd.to_numeric(ab_aligned['erwerbstaetigkeit_std'], errors='coerce').fillna(0.0).to_numpy(dtype=np.float32)
        demo_mat[:, 3] = ab_aligned['erstakademiker'].fillna(False).astype(bool).to_numpy(dtype=np.float32)

    all_records = df_pr[hist_feats].to_numpy(dtype=np.float32)
    all_notes = df_pr['note_clean'].to_numpy(dtype=np.float32)
    all_passes = df_pr['bestanden_int'].to_numpy(dtype=np.float32)

    group_counts = ends - starts
    samples_per_group = np.clip(group_counts - 1, 0, 34)
    total_samples = int(samples_per_group.sum())
    n_hist_f = len(hist_feats)
    n_ctx_pr = len(ctx_feat_indices)

    X_hist = np.full((total_samples, max_history_len, n_hist_f), PADDING_VALUE, dtype=np.float32)
    X_ctx = np.empty((total_samples, n_ctx_pr + demo_mat.shape[1]), dtype=np.float32)
    y_grade = np.empty((total_samples,), dtype=np.float32)
    y_pass = np.empty((total_samples,), dtype=np.float32)
    student_ids = np.repeat(group_sids.astype(str), samples_per_group)

    out_pos = 0
    for g_idx in range(n_groups):
        m_cnt = int(samples_per_group[g_idx])
        if m_cnt <= 0:
            continue
        st = int(starts[g_idx])
        recs = all_records[st : st + m_cnt + 1]
        X_ctx[out_pos : out_pos + m_cnt, :n_ctx_pr] = recs[1 : m_cnt + 1][:, ctx_feat_indices]
        X_ctx[out_pos : out_pos + m_cnt, n_ctx_pr:] = demo_mat[g_idx]
        y_grade[out_pos : out_pos + m_cnt] = all_notes[st + 1 : st + m_cnt + 1]
        y_pass[out_pos : out_pos + m_cnt] = all_passes[st + 1 : st + m_cnt + 1]

        for k in range(1, m_cnt + 1):
            hlen = k if k < max_history_len else max_history_len
            X_hist[out_pos, :hlen] = recs[k - hlen : k]
            out_pos += 1

    print(f"[FeatureBuilder] Gesamtanzahl Next-Exam Samples: {len(X_hist):,}")
    return X_hist, X_ctx, y_grade, y_pass, student_ids


def split_student_ids(
    student_ids: np.ndarray,
    seed: int = 42,
    test_size: float = 0.30,
    val_ratio_of_temp: float = 0.50,
    stratify: Optional[np.ndarray] = None,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Einheitlicher, leckagefreier 70/15/15 3-Wege-Split auf Studierenden-Ebene.
    Gibt (train_ids, val_ids, test_ids) zurück.
    """
    from sklearn.model_selection import train_test_split

    unique_studis = np.unique(student_ids)
    if stratify is not None and len(stratify) == len(unique_studis):
        tr_ids, temp_ids, _, temp_strat = train_test_split(
            unique_studis, stratify, test_size=test_size, random_state=seed, stratify=stratify
        )
        va_ids, te_ids = train_test_split(
            temp_ids, test_size=val_ratio_of_temp, random_state=seed, stratify=temp_strat
        )
    else:
        tr_ids, temp_ids = train_test_split(unique_studis, test_size=test_size, random_state=seed)
        va_ids, te_ids = train_test_split(temp_ids, test_size=val_ratio_of_temp, random_state=seed)
    return tr_ids, va_ids, te_ids


def get_canonical_student_splits(
    data_dir: Union[str, Path],
    seed: int = 42,
    save_json: bool = False,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Liefert den global kanonischen, leckagefreien 70/15/15 Studierenden-Split über die
    GESAMTE Kohorte eines Datenordners (vor jeglicher Landmark- oder Absolventen-Filterung).
    """
    import json

    base_path = Path(data_dir).resolve()
    abs_csv = base_path / 'abschluesse.csv'
    agg_abs_csv = base_path / 'agg_abschluesse.csv'
    stat_ref = abs_csv if abs_csv.exists() else (agg_abs_csv if agg_abs_csv.exists() else None)
    st_info = stat_ref.stat() if stat_ref is not None else None
    cache_key = (
        str(base_path),
        int(seed),
        int(st_info.st_mtime_ns) if st_info is not None else 0,
        int(st_info.st_size) if st_info is not None else 0,
    )
    if cache_key in _CANONICAL_SPLIT_CACHE:
        return _CANONICAL_SPLIT_CACHE[cache_key]

    if abs_csv.exists():
        df_s = pd.read_csv(abs_csv, usecols=['studierenden_id', 'status'])
    elif agg_abs_csv.exists():
        df_s = pd.read_csv(agg_abs_csv, usecols=['studierenden_id', 'status'])
    else:
        df_s, _ = _load_raw_data(base_path)
        df_s = df_s[['studierenden_id', 'status']]

    df_s = df_s.drop_duplicates(subset=['studierenden_id']).sort_values('studierenden_id').reset_index(drop=True)
    stud_ids = df_s['studierenden_id'].astype(str).to_numpy(dtype=str)
    is_drop = df_s['status'].astype(str).str.strip().str.lower().isin(
        ['abgebrochen', 'exmatrikuliert', 'zeitueberschreitung']
    ).astype(int).values

    tr_ids, va_ids, te_ids = split_student_ids(stud_ids, seed=seed, stratify=is_drop)
    _CANONICAL_SPLIT_CACHE[cache_key] = (tr_ids, va_ids, te_ids)

    if save_json:
        out_json = base_path / f"split_ids_seed{seed}.json"
        with open(out_json, 'w', encoding='utf-8') as f:
            json.dump({
                "seed": int(seed),
                "n_total": int(len(stud_ids)),
                "train_ids": [str(x) for x in tr_ids],
                "val_ids": [str(x) for x in va_ids],
                "test_ids": [str(x) for x in te_ids],
            }, f, indent=2)

    return tr_ids, va_ids, te_ids


def scale_3d_sequences(
    X_seq_or_splits: Union[np.ndarray, Dict[str, np.ndarray]],
    tr_idx: Optional[np.ndarray] = None,
    va_idx: Optional[np.ndarray] = None,
    te_idx: Optional[np.ndarray] = None,
    fit_key: str = "train",
    padding_value: float = PADDING_VALUE,
):
    """
    Skaliert 3D-Sequenztensoren (N, T, F) leckagefrei:
    - Fittet StandardScaler ausschließlich auf nicht-gepaddeten Tokens des Trainings-Splits
    - Transformiert alle angegebenen Splits über explizite Kopien (verhindert den NumPy Fancy-Indexing-Bug!)
    - Lässt Padding-Werte (-99.0) unverändert.

    Unterstützt drei Aufruf-Signaturen:
      1. Dict-Modus: `scale_3d_sequences({"train": X_tr, "val": X_va, "test": X_te}, fit_key="train")`
         -> gibt `(scaled_dict, scaler)` zurück.
      2. 3-Array-Modus: `scale_3d_sequences(X_tr, X_va, X_te)` (wenn `tr_idx` ebenfalls 3D ist)
         -> gibt `(X_tr_s, X_va_s, X_te_s, scaler)` zurück.
      3. Index-Modus: `scale_3d_sequences(X_seq, tr_idx, va_idx, te_idx)`
         -> gibt `(X_scaled, scaler)` zurück.
    """
    from sklearn.preprocessing import StandardScaler

    scaler = StandardScaler()

    def _fit_on_3d(arr_3d: np.ndarray):
        vm = arr_3d[:, :, 0] != padding_value
        if np.any(vm):
            scaler.fit(arr_3d[vm])

    def _transform_3d(arr_3d: np.ndarray) -> np.ndarray:
        out = arr_3d.copy().astype(np.float32)
        vm = out[:, :, 0] != padding_value
        if np.any(vm):
            out[vm] = scaler.transform(out[vm])
        return out

    # 1. Dict-Modus: {"train": X_tr, "val": X_va, ...}
    if isinstance(X_seq_or_splits, dict):
        fit_arr = X_seq_or_splits[fit_key].astype(np.float32)
        _fit_on_3d(fit_arr)
        scaled_dict = {
            k: _transform_3d(v) if v is not None else None
            for k, v in X_seq_or_splits.items()
        }
        return scaled_dict, scaler

    # 2. 3-Array-Modus: (X_tr, X_va, X_te) jeweils als 3D-Array übergeben
    if isinstance(tr_idx, np.ndarray) and tr_idx.ndim == 3:
        X_tr = X_seq_or_splits.astype(np.float32)
        _fit_on_3d(X_tr)
        X_tr_s = _transform_3d(X_tr)
        X_va_s = _transform_3d(tr_idx)
        if isinstance(va_idx, np.ndarray) and va_idx.ndim == 3:
            X_te_s = _transform_3d(va_idx)
            return X_tr_s, X_va_s, X_te_s, scaler
        return X_tr_s, X_va_s, scaler

    # 3. Index-Modus: (X_seq, tr_idx, va_idx=None, te_idx=None)
    X_scaled = X_seq_or_splits.copy().astype(np.float32)
    _fit_on_3d(X_scaled[tr_idx])

    splits = [s for s in (tr_idx, va_idx, te_idx) if s is not None]
    for s_idx in splits:
        X_scaled[s_idx] = _transform_3d(X_scaled[s_idx])

    return X_scaled, scaler
