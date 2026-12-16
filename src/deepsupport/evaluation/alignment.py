"""
Gemeinsame Studierenden-ID- und Kohorten-Ausrichtungsverträge (`AP 12.4` & `AP 14.4`).
======================================================================================
Erzwingt vor jedem kontrafaktischen Parallelwelten-Vergleich:
  1. Keine fehlenden oder doppelten `studierenden_id`-Einträge.
  2. Exakte 1:1-Übereinstimmung der sortierten `studierenden_id`-Folgen.
  3. Identische Prä-Treatment-Kovariaten über gekoppelte Parallelwelten hinweg.
"""

from __future__ import annotations

from typing import Sequence, Tuple

import numpy as np
import pandas as pd


def assert_unique_student_ids(df: pd.DataFrame, context: str) -> pd.DataFrame:
    """Prüft strikt auf doppelte oder fehlende `studierenden_id` statt stiller Deduplizierung."""
    if "studierenden_id" not in df.columns:
        raise ValueError(f"{context}: Pflichtspalte 'studierenden_id' fehlt!")
    if df["studierenden_id"].isna().any():
        raise ValueError(f"{context}: Fehlende Werte (NaN) in 'studierenden_id' gefunden!")
    dup_mask = df["studierenden_id"].duplicated(keep=False)
    if bool(dup_mask.any()):
        dup_ids = sorted(df.loc[dup_mask, "studierenden_id"].astype(str).unique().tolist())[:5]
        raise ValueError(
            f"{context}: Doppelte 'studierenden_id'-Einträge gefunden (Beispiele: {dup_ids})!"
        )
    return df.sort_values("studierenden_id").reset_index(drop=True)


def assert_aligned_student_ids(
    df_left: pd.DataFrame,
    df_right: pd.DataFrame,
    left_label: str,
    right_label: str,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Erzwingt 1:1-Identität der `studierenden_id`-Mengen vor kontrafaktischen Welten-Joins
    und gibt beide Tabellen nach `studierenden_id` sortiert zurück.
    """
    l_clean = assert_unique_student_ids(df_left, left_label)
    r_clean = assert_unique_student_ids(df_right, right_label)
    if len(l_clean) != len(r_clean) or not np.array_equal(
        l_clean["studierenden_id"].values, r_clean["studierenden_id"].values
    ):
        set_l = set(l_clean["studierenden_id"].tolist())
        set_r = set(r_clean["studierenden_id"].tolist())
        only_l = sorted(str(x) for x in (set_l - set_r))[:5]
        only_r = sorted(str(x) for x in (set_r - set_l))[:5]
        raise ValueError(
            f"Studierenden-ID-Mismatches zwischen {left_label} (N={len(l_clean)}) und "
            f"{right_label} (N={len(r_clean)}): nur links={only_l}, nur rechts={only_r}!"
        )
    return l_clean, r_clean


def assert_aligned_covariates(
    df_left: pd.DataFrame,
    df_right: pd.DataFrame,
    cols: Sequence[str],
    left_label: str,
    right_label: str,
    atol: float = 1e-9,
) -> None:
    """
    Prüft nach gesicherter ID-Ausrichtung, dass alle Prä-Treatment-Kovariaten in `cols`
    zwischen zwei Parallelwelten exakt übereinstimmen (`AP 19.2`: prüft Missingness-Masken,
    Schema-Typen und nicht-numerische Werte strikt ohne stilles `astype(str)`).
    """
    l_clean, r_clean = assert_aligned_student_ids(df_left, df_right, left_label, right_label)
    for col in cols:
        if col not in l_clean.columns or col not in r_clean.columns:
            raise KeyError(
                f"Kovariaten-Ausrichtung fehlgeschlagen: Spalte {col!r} fehlt in {left_label} oder {right_label}."
            )
        lv = l_clean[col]
        rv = r_clean[col]

        # 1. Zuerst explizite Missingness-Identität (trennt np.nan/None von "nan"/"None")
        na_l = pd.isna(lv).to_numpy(dtype=bool)
        na_r = pd.isna(rv).to_numpy(dtype=bool)
        if not np.array_equal(na_l, na_r):
            n_na_diff = int(np.sum(na_l != na_r))
            raise ValueError(
                f"Fehlwert-Abweichung (Missingness-Mismatch) in Spalte {col!r} zwischen "
                f"{left_label} und {right_label} ({n_na_diff} abweichende Positionen)!"
            )

        # 2. Schema-/Typ-Vertrag: Numerik vs. Bool vs. Nicht-Numerik nicht still mischen
        l_is_bool = pd.api.types.is_bool_dtype(lv)
        r_is_bool = pd.api.types.is_bool_dtype(rv)
        l_is_num = pd.api.types.is_numeric_dtype(lv) and not l_is_bool
        r_is_num = pd.api.types.is_numeric_dtype(rv) and not r_is_bool
        if l_is_bool != r_is_bool or l_is_num != r_is_num:
            raise ValueError(
                f"Schema-/Typ-Abweichung in Spalte {col!r} zwischen {left_label} ({lv.dtype}) "
                f"und {right_label} ({rv.dtype})!"
            )

        valid = ~na_l
        if not np.any(valid):
            continue

        if l_is_bool:
            if not np.array_equal(lv.to_numpy(dtype=bool)[valid], rv.to_numpy(dtype=bool)[valid]):
                raise ValueError(
                    f"Boolesche Kohorten-Abweichung in Spalte {col!r} zwischen {left_label} und {right_label}!"
                )
        elif l_is_num:
            la = lv.to_numpy(dtype=float)[valid]
            ra = rv.to_numpy(dtype=float)[valid]
            if not np.allclose(la, ra, atol=atol, rtol=0.0, equal_nan=False):
                max_diff = float(np.nanmax(np.abs(la - ra)))
                raise ValueError(
                    f"Kohorten-Kovariaten-Abweichung in Spalte {col!r} zwischen {left_label} und "
                    f"{right_label} (max |Δ| = {max_diff:.6g})!"
                )
        else:
            # 3. Typ- und werttreuer Vergleich nicht-numerischer / Object-Spalten (trennt 1 von "1")
            l_vals = lv.to_numpy(dtype=object)[valid]
            r_vals = rv.to_numpy(dtype=object)[valid]
            for idx_pos, (a, b) in enumerate(zip(l_vals, r_vals)):
                a_norm = a.item() if isinstance(a, np.generic) else a
                b_norm = b.item() if isinstance(b, np.generic) else b
                if type(a_norm) is not type(b_norm) or a_norm != b_norm:
                    raise ValueError(
                        f"Kategoriale/Objekt-Kohorten-Abweichung in Spalte {col!r} zwischen "
                        f"{left_label} und {right_label} an Position {idx_pos}: "
                        f"{a_norm!r} ({type(a_norm).__name__}) != {b_norm!r} ({type(b_norm).__name__})!"
                    )
