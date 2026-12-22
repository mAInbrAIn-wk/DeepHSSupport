import hashlib
import math
import zlib
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
from pathlib import Path
from deepsupport.simulation.models import Student, ModulState, PruefungsErgebnis
from deepsupport.data_engine.config import (
    CONFIG,
    HZB_GEWICHTE,
    HZB_TYPEN,
    MODULE_CURRICULA,
    STUDIENGAENGE,
    SUPPORT_ANGEBOTE,
    SUPPORT_KEYWORDS,
    validate_sim_config_keys,
)

# DGP V5.1: Deterministische, schlüsseladressierte Zufallssynchronisation (Keyed Common Random Numbers)
#
# DESIGNENTSCHEIDUNG:
# 1. Prüfungsrauschen ist deterministisch an (Student, Modul, Versuch) gekoppelt.
# 2. Semester- und Angebotsentscheidungen (Support-Ziehung, Zeitausnahme, Modulabwurf pro Kandidatenmodul,
#    soziale Drift, Abbruchentscheidung) sind in DGP V5.1 direkt an (Student, Fachsemester, Ereignis-Schlüssel)
#    gekoppelt (64-Bit SplitMix64). Dadurch laufen alle 10+ Parallelwelten (A-H, I, I_vol, B_t2, Step-Do)
#    selbst dann nicht auseinander, wenn eine Welt wegen Support-Zeitkosten zusätzliche Modulabwurf-Prüfungen
#    auslöst.
_EXAM_CRC_CACHE: Dict[Tuple[str, int], int] = {}
_EXAM_KEY64_CACHE: Dict[Tuple[str, int], int] = {}
_SLOT_CRC_CACHE: Dict[Tuple[int, str], int] = {}
_MASK64 = 0xFFFFFFFFFFFFFFFF
_INV_2_53 = 1.0 / float(1 << 53)
_GUELTIGE_NOTEN = (1.0, 1.3, 1.7, 2.0, 2.3, 2.7, 3.0, 3.3, 3.7, 4.0, 5.0)


def _splitmix64_word(seed64: int) -> int:
    """Bijektiver 64-Bit-SplitMix64-Mischschritt auf vollen 64-Bit-Schlüsseln."""
    z = (seed64 + 0x9E3779B97F4A7C15) & _MASK64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
    return (z ^ (z >> 31)) & _MASK64


def _splitmix64_uniform(seed64: int) -> float:
    """Wandelt einen 64-Bit-Schlüssel via SplitMix64 deterministisch in U in [0.0, 1.0) (53-Bit-Mantisse) um."""
    return float(_splitmix64_word(seed64) >> 11) * _INV_2_53


def _keyed_uniform(base_seed: int, fachsem: int, slot_key: str) -> float:
    """Welt-invariante Zufallszahl U(0,1) für (Student, Fachsemester, Ereignis-Slot)."""
    ck = (fachsem, slot_key)
    crc = _SLOT_CRC_CACHE.get(ck)
    if crc is None:
        crc = zlib.crc32(f"{fachsem}:{slot_key}".encode("utf-8")) & 0xFFFFFFFF
        _SLOT_CRC_CACHE[ck] = crc
    seed64 = ((int(base_seed) & 0xFFFFFFFF) << 32) | int(crc)
    return _splitmix64_uniform(seed64)


def _keyed_std_normal(base_seed: int, fachsem: int, slot_key: str) -> float:
    """Welt-invariante Standardnormal-Ziehung N(0,1) via Box-Muller auf zwei SplitMix64-Schlüsseln."""
    u1 = max(1e-15, _keyed_uniform(base_seed, fachsem, f"{slot_key}:u1"))
    u2 = _keyed_uniform(base_seed, fachsem, f"{slot_key}:u2")
    return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)


def _salted_sem_seed(base_seed: int, rep_salt: int) -> int:
    """Mischt ein Replikat-Salt deterministisch in `base_seed` (für Ex-ante-Zukunftsreplikate nach t0, AP 11.4)."""
    z = (((int(base_seed) & 0xFFFFFFFF) << 32) | (int(rep_salt) & 0xFFFFFFFF)) & _MASK64
    z = (z + 0x9E3779B97F4A7C15) & _MASK64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
    z = (z ^ (z >> 31)) & _MASK64
    return int(z & 0xFFFFFFFF)


def spawn_simulation_rng(population_seed: int) -> np.random.Generator:
    """
    Erzeugt einen kryptografisch unabhängigen Simulations-RNG-Stream via `SeedSequence`
    ohne lineare `population_seed + 100`-Offset-Kollision (`AP 22.1`).
    Bit-identisch zu DGP V5.1, da `simuliere_verlaeufe()` in DGP V5.1 alle Zufallszahlen
    deterministisch über `SplitMix64(population_seed)` zieht.
    """
    return np.random.default_rng(np.random.SeedSequence([int(population_seed), 1]))


def _clip_float(val: float, lo: float, hi: float) -> float:
    if val < lo:
        return float(lo)
    if val > hi:
        return float(hi)
    return float(val)


def _leistung_zu_note_fast(l: float) -> float:
    """
    Bildet latente Prüfungsleistung `l` auf die deutsche Drittelnotenskala `_GUELTIGE_NOTEN` ab.
    Bewusste einseitige Bestehensgrenze (`DGP V5.1`):
      - `note_raw in (3.85, 4.0)` rundet auf `4.0` (bestanden; empirisch ~2,3 % aller Prüfungen in S01).
      - `note_raw >= 4.0` springt direkt auf `5.0` (nicht bestanden; verhindert unplausibles
        Abrunden einer rechnerisch nicht bestandenen Leistung > 4,0 auf 4,0).
    """
    note_raw = _clip_float(5.0 - l * 4.0, 1.0, 5.0)
    if note_raw >= 4.0:
        return 5.0
    best_n = 1.0
    best_d = abs(1.0 - note_raw)
    for gn in _GUELTIGE_NOTEN[1:]:
        d = abs(gn - note_raw)
        if d < best_d:
            best_d = d
            best_n = gn
    return best_n


def get_exam_noise(base_seed: int, modul_id: str, versuch: int, cfg: Dict = None) -> float:
    """
    Welt-synchronisiertes Prüfungsrauschen N(0, sigma^2) für (Student, Modul, Versuch).
    - `exam_noise_mode == 'crc32_v51'` (Default): Bit-identisch zu DGP V5.1 (`*_v51`-Artefakte).
    - `exam_noise_mode == 'splitmix64'` (`AP 12.5`): Allokationsfreier 64-Bit-SplitMix64 + Box-Muller-Pfad
      ohne 32-Bit-CRC32-Seed-Trunkierung und ohne `default_rng`-Objekterzeugung pro Prüfung.
    """
    if cfg is None:
        cfg = CONFIG
    mode = str(cfg.get("exam_noise_mode", "crc32_v51") or "crc32_v51")
    key = (modul_id, int(versuch))
    if mode == "crc32_v51":
        crc = _EXAM_CRC_CACHE.get(key)
        if crc is None:
            crc = zlib.crc32(f"{modul_id}_{versuch}".encode("utf-8"))
            _EXAM_CRC_CACHE[key] = crc
        exam_seed = (base_seed ^ crc) & 0xFFFFFFFF
        return float(np.random.default_rng(exam_seed).normal(0, cfg["gewicht_rauschen"]))
    if mode == "splitmix64":
        key64 = _EXAM_KEY64_CACHE.get(key)
        if key64 is None:
            digest = hashlib.blake2b(f"{modul_id}:{int(versuch)}".encode("utf-8"), digest_size=8).digest()
            key64 = int.from_bytes(digest, byteorder="little", signed=False)
            _EXAM_KEY64_CACHE[key] = key64
        m_base = _splitmix64_word(int(base_seed) & _MASK64)
        state64 = ((m_base * 0xD1342543DE82EF95) + key64) & _MASK64
        u1 = max(1e-15, _splitmix64_uniform(state64))
        u2 = _splitmix64_uniform((state64 ^ 0xA0761D6478BD642F) & _MASK64)
        z_std = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
        return float(z_std * float(cfg["gewicht_rauschen"]))
    raise ValueError(
        f"Unbekannter exam_noise_mode={mode!r} (erlaubt: 'crc32_v51', 'splitmix64')."
    )

def _erzeuge_semester_liste(start_jahr: int, end_jahr: int, puffer_semester: int = 16) -> List[Dict]:
    semesters = []
    nr = 1
    for jahr in range(start_jahr, end_jahr + 1 + math.ceil(puffer_semester / 2)):
        semesters.append({"semester_id": f"WS{jahr}", "semester_nr": nr, "typ": "WS", "jahr": jahr})
        nr += 1
        semesters.append({"semester_id": f"SS{jahr + 1}", "semester_nr": nr, "typ": "SS", "jahr": jahr + 1})
        nr += 1
    return semesters

def generiere_stammdaten(cfg: Dict = None) -> Dict[str, pd.DataFrame]:
    c = cfg if cfg is not None else CONFIG
    puffer_sem = max(16, int(c.get("max_simulations_semester", CONFIG["max_simulations_semester"])) + 2)
    semester_df = pd.DataFrame(_erzeuge_semester_liste(c["start_jahr"], c["end_jahr"], puffer_semester=puffer_sem))
    studiengaenge_df = pd.DataFrame(STUDIENGAENGE)
    
    module_rows, modul_sg_rows = [], []
    modul_id_counter = 1

    for sg_id, curriculum in MODULE_CURRICULA.items():
        for eintrag in curriculum:
            modul_id = f"MOD{modul_id_counter:04d}"
            module_rows.append({
                "modul_id": modul_id,
                "name": eintrag["name"],
                "cp": eintrag["cp"],
                "schwierigkeit": eintrag["schwierigkeit"],
                "turnus": eintrag.get("turnus", "beides"),
                "workload_h": eintrag.get("workload_h", eintrag["cp"] * 30),
            })
            modul_sg_rows.append({
                "modul_id": modul_id,
                "studiengang_id": sg_id,
                "empfohlenes_fachsemester": eintrag["fachsem"],
                "pflicht": eintrag["pflicht"],
            })
            modul_id_counter += 1

    module_df = pd.DataFrame(module_rows)
    modul_studiengang_df = pd.DataFrame(modul_sg_rows)
    support_angebote_df = pd.DataFrame(SUPPORT_ANGEBOTE)

    zuordnung_rows = []
    seen = set()
    for _, modul in module_df.iterrows():
        modul_name_lower = modul["name"].lower()
        for keyword, angebot_id, wirkung in SUPPORT_KEYWORDS:
            if keyword in modul_name_lower:
                key = (angebot_id, modul["modul_id"])
                if key not in seen:
                    zuordnung_rows.append({
                        "angebot_id": angebot_id,
                        "modul_id": modul["modul_id"],
                        "wirkungsstaerke": wirkung,
                    })
                    seen.add(key)

    support_modul_zuordnung_df = pd.DataFrame(zuordnung_rows)

    return {
        "semester_df": semester_df,
        "studiengaenge_df": studiengaenge_df,
        "module_df": module_df,
        "modul_studiengang_df": modul_studiengang_df,
        "support_angebote_df": support_angebote_df,
        "support_modul_zuordnung_df": support_modul_zuordnung_df,
    }

def generiere_studierende(stammdaten: Dict[str, pd.DataFrame], rng: np.random.Generator, cfg: Dict = None) -> List[Student]:
    if cfg is None:
        cfg = CONFIG
    validate_sim_config_keys(cfg)
    n = cfg["n_studierende"]
    studiengaenge = stammdaten["studiengaenge_df"]
    semester_df = stammdaten["semester_df"]
    kohorten_semester = semester_df[
        (semester_df["typ"] == "WS")
        & (semester_df["jahr"] >= cfg["start_jahr"])
        & (semester_df["jahr"] <= cfg["end_jahr"])
    ]["semester_id"].tolist()

    sg_gewichte = np.array(cfg.get("studiengang_gewichte", CONFIG["studiengang_gewichte"]), dtype=float)
    sg_gewichte = sg_gewichte / sg_gewichte.sum()

    # Fachbereichsspezifische Geschlechtergewichte aus STUDIENGAENGE (V5 Destatis-Kalibrierung)
    sg_gender_map = {}
    for sg_entry in STUDIENGAENGE:
        sid_key = sg_entry["studiengang_id"]
        if cfg.get("dgp_version", "5.0") == "4.1":
            sg_gender_map[sid_key] = [0.68, 0.30, 0.02] if sid_key in ("SG01", "SG03") else [0.48, 0.50, 0.02]
        else:
            w = np.array(sg_entry.get("geschlecht_gewichte", [0.48, 0.50, 0.02]), dtype=float)
            sg_gender_map[sid_key] = (w / w.sum()).tolist()

    alter_min = cfg.get("alter_min", CONFIG["alter_min"])
    alter_max = cfg.get("alter_max", CONFIG["alter_max"])
    alter_norm_mean = cfg.get("alter_norm_mean", CONFIG["alter_norm_mean"])
    kappa_alter = cfg.get("kappa_alter", CONFIG["kappa_alter"])
    alter_beruf_min = cfg.get("alter_beruflich_min", CONFIG["alter_beruflich_min"])
    alter_beruf_max = cfg.get("alter_beruflich_max", CONFIG["alter_beruflich_max"])

    hzb_min = cfg.get("hzb_min", CONFIG["hzb_min"])
    hzb_max = cfg.get("hzb_max", CONFIG["hzb_max"])
    hzb_span = hzb_max - hzb_min
    hzb_norm_mean = cfg.get("hzb_norm_mean", CONFIG["hzb_norm_mean"])
    kappa_hzb = cfg.get("kappa_hzb", CONFIG["kappa_hzb"])
    hzb_off_allg = cfg.get("hzb_offset_allgemein", CONFIG["hzb_offset_allgemein"])
    hzb_off_fach = cfg.get("hzb_offset_fachgebunden_beruflich", CONFIG["hzb_offset_fachgebunden_beruflich"])

    mig_quote = cfg.get("migrations_quote", CONFIG["migrations_quote"])
    erst_quote = cfg.get("erstakademiker_quote", CONFIG["erstakademiker_quote"])

    erwerb_modell = cfg.get("erwerb_modell", CONFIG["erwerb_modell"])
    erwerb_quote = cfg.get("erwerb_erwerbstaetig_quote", CONFIG["erwerb_erwerbstaetig_quote"])
    erwerb_min_h = cfg.get("erwerb_min_h", CONFIG["erwerb_min_h"])
    erwerb_max_h = cfg.get("erwerb_max_h", CONFIG["erwerb_max_h"])
    erwerb_norm_mean = cfg.get("erwerb_aktiv_norm_mean", CONFIG["erwerb_aktiv_norm_mean"])
    kappa_erwerb = cfg.get("kappa_erwerb", CONFIG["kappa_erwerb"])

    kappa_mot = cfg.get("kappa_motivation", CONFIG["kappa_motivation"])
    mot_boost_beruf = cfg.get("motivation_boost_beruflich", CONFIG["motivation_boost_beruflich"])
    kappa_soz = cfg.get("kappa_integration", CONFIG["kappa_integration"])

    zp_max = cfg.get("zeit_puffer_max_h", CONFIG["zeit_puffer_max_h"])
    zp_mean = cfg.get("zeit_puffer_norm_mean", CONFIG["zeit_puffer_norm_mean"])
    kappa_zp = cfg.get("kappa_zeit_puffer", CONFIG["kappa_zeit_puffer"])

    sg_ids_arr = studiengaenge["studiengang_id"].values
    sg_module_df = stammdaten["modul_studiengang_df"]
    sg_to_mod_ids = {
        sg_key: sg_module_df[sg_module_df["studiengang_id"] == sg_key]["modul_id"].tolist()
        for sg_key in sg_ids_arr
    }
    hzb_ref_gen = cfg.get("hzb_referenz_note", CONFIG["hzb_referenz_note"])
    mot_start = cfg["motivation_startwert"]
    gew_mot_hzb = cfg["gewicht_motivation_hzb"]
    gew_mot_erw = cfg["gewicht_motivation_erwerb"]
    int_start = cfg["integration_startwert"]
    gew_int_erst = cfg["gewicht_integration_erstakademiker"]
    gew_int_mig = cfg["gewicht_integration_migration"]
    gew_int_erw = cfg["gewicht_integration_erwerb"]

    studierende = []
    for i in range(n):
        sid = f"STUD{i + 1:06d}"
        sg_id = rng.choice(sg_ids_arr, p=sg_gewichte)
        koh = rng.choice(kohorten_semester)

        # Geschlecht (V5: fachbereichsspezifisch nach Destatis), Alter, HZB
        geschlecht = rng.choice(["m", "w", "d"], p=sg_gender_map[sg_id])
        alter = int(alter_min + rng.beta(alter_norm_mean * kappa_alter, (1.0 - alter_norm_mean) * kappa_alter) * (alter_max - alter_min))
        hzb_note = round(float(hzb_min + rng.beta(hzb_norm_mean * kappa_hzb, (1.0 - hzb_norm_mean) * kappa_hzb) * hzb_span), 1)
        hzb_typ = rng.choice(HZB_TYPEN, p=HZB_GEWICHTE)

        # HZB-Typ Offsets & Spezialbehandlung
        hzb_offset = 0.0
        if hzb_typ == 'Allg. Hochschulreife':
            hzb_offset = hzb_off_allg
        elif hzb_typ in ('Fachgebundene HR', 'Berufl. Qualifikation'):
            hzb_offset = hzb_off_fach

        if hzb_typ == 'Berufl. Qualifikation':
            alter = max(alter, int(rng.uniform(alter_beruf_min, alter_beruf_max)))

        erwartete_note = _clip_float(hzb_note + hzb_offset, hzb_min, hzb_max)

        migration = bool(rng.random() < mig_quote)
        erstakademiker = bool(rng.random() < erst_quote)

        # V5: Zero-Inflated Erwerbstätigkeitsmodell nach 22. DSW-Sozialerhebung (37% 0h, 63% aktiv)
        if erwerb_modell == "discrete_v41":
            erwerb = int(np.clip(rng.choice([0, 5, 10, 15, 20, 25, 30], p=[0.25, 0.15, 0.20, 0.15, 0.13, 0.07, 0.05]), 0, 40))
        else:
            ist_erwerbstaetig = rng.random() < erwerb_quote
            erwerb_beta_draw = rng.beta(erwerb_norm_mean * kappa_erwerb, (1.0 - erwerb_norm_mean) * kappa_erwerb)
            if ist_erwerbstaetig:
                erwerb = int(_clip_float(round(erwerb_min_h + erwerb_beta_draw * (erwerb_max_h - erwerb_min_h)), erwerb_min_h, 40))
            else:
                erwerb = 0

        mean_mot = _clip_float(
            mot_start
            + (hzb_ref_gen - hzb_note) * gew_mot_hzb
            - erwerb * gew_mot_erw,
            0.01,
            0.99,
        )
        motivation = float(rng.beta(mean_mot * kappa_mot, (1.0 - mean_mot) * kappa_mot))
        if hzb_typ == 'Berufl. Qualifikation':
            motivation = min(1.0, motivation + mot_boost_beruf)

        mean_soz = _clip_float(
            int_start
            - (gew_int_erst if erstakademiker else 0.0)
            - (gew_int_mig if migration else 0.0)
            - erwerb * gew_int_erw,
            0.01,
            0.99,
        )
        soz_int = float(rng.beta(mean_soz * kappa_soz, (1.0 - mean_soz) * kappa_soz))

        # Individueller Zeitpuffer als Beta-Verteilung
        zeit_puffer = round(float(rng.beta(zp_mean * kappa_zp, (1.0 - zp_mean) * kappa_zp) * zp_max), 1)

        studi = Student(
            studierenden_id=sid, studiengang_id=sg_id, kohorten_semester_id=koh, geschlecht=geschlecht, alter_immatrikulation=alter,
            hzb_note=hzb_note, hzb_typ=hzb_typ, migrationshintergrund=migration, erstakademiker=erstakademiker, erwerbstaetigkeit_std=erwerb,
            motivation=round(motivation, 3), soziale_integration=round(soz_int, 3), motivation_initial=round(motivation, 3), soziale_integration_initial=round(soz_int, 3),
            erwartete_note=erwartete_note, erwartete_note_initial=erwartete_note,
            hidden_zeit_puffer=zeit_puffer
        )

        for m_id in sg_to_mod_ids[sg_id]:
            studi.modul_states[m_id] = ModulState(modul_id=m_id)

        studierende.append(studi)
    return studierende

# ---- Simulation Logic ----

def simuliere_pruefung(schwierigkeit: float, erwartete_note: float, motivation: float, soz_int: float, fachlicher_boost: float, versuch: int, overload_penalty: float, exam_noise: float, cfg: Dict = None) -> Tuple[float, bool, float]:
    if cfg is None: cfg = CONFIG
    hzb_ref = cfg.get("hzb_referenz_note", CONFIG["hzb_referenz_note"])
    # Berechne latente Leistung ohne Support
    leistung_base = (
        cfg["leistung_startwert"] +
        (hzb_ref - erwartete_note) * cfg["gewicht_hzb"] +
        (motivation - 0.5) * cfg["gewicht_motivation"] +
        (soz_int - 0.5) * cfg["gewicht_integration"] -
        schwierigkeit * cfg["gewicht_schwierigkeit"] +
        (versuch - 1) * cfg["gewicht_lerneffekt"] -
        overload_penalty +
        exam_noise
    )

    leistung_mit_support = leistung_base + fachlicher_boost

    note = _leistung_zu_note_fast(leistung_mit_support)
    note_counterfactual = _leistung_zu_note_fast(leistung_base)
    return note, (note <= 4.0), note_counterfactual

def berechne_dropout(motivation: float, soz_int: float, cp_rueckstand: float, durchgefallen_aktuell: int, fachsemester: int, overload_penalty: float, cfg: Dict = None) -> float:
    """Dropout-Wahrscheinlichkeit. Erwerbstätigkeit wirkt hier NICHT direkt,
    sondern indirekt über das Zeitkontomodell (overload_penalty)."""
    if cfg is None:
        cfg = CONFIG
    p_base = cfg.get("dropout_base", CONFIG["dropout_base"])
    mot_thresh = cfg.get("dropout_schwelle_motivation", CONFIG["dropout_schwelle_motivation"])
    mot_weight = cfg.get("dropout_gewicht_motivation", CONFIG["dropout_gewicht_motivation"])
    soz_thresh = cfg.get("dropout_schwelle_integration", CONFIG["dropout_schwelle_integration"])
    soz_weight = cfg.get("dropout_gewicht_integration", CONFIG["dropout_gewicht_integration"])
    cp_scale = cfg.get("dropout_cp_skala", CONFIG["dropout_cp_skala"])
    cp_weight = cfg.get("dropout_gewicht_cp_rueckstand", CONFIG["dropout_gewicht_cp_rueckstand"])
    fail_weight = cfg.get("dropout_gewicht_fehlversuch", CONFIG["dropout_gewicht_fehlversuch"])
    ovl_cap = cfg.get("dropout_overload_cap", CONFIG["dropout_overload_cap"])
    ovl_weight = cfg.get("dropout_gewicht_overload", CONFIG["dropout_gewicht_overload"])

    p = (
        p_base
        + max(0.0, (mot_thresh - motivation)) * mot_weight
        + max(0.0, (soz_thresh - soz_int)) * soz_weight
        + min(cp_rueckstand / cp_scale, 1.0) * cp_weight
        + durchgefallen_aktuell * fail_weight
        + min(overload_penalty, ovl_cap) * ovl_weight
    )
    if fachsemester == 1:
        p *= cfg.get("dropout_faktor_sem1", CONFIG["dropout_faktor_sem1"])
    if fachsemester >= 5:
        p *= cfg.get("dropout_faktor_ab_sem5", CONFIG["dropout_faktor_ab_sem5"])
    global_scale = cfg.get("dropout_global_skalierer", CONFIG["dropout_global_skalierer"])
    max_p = cfg.get("dropout_max_p", CONFIG["dropout_max_p"])
    return _clip_float(p * global_scale, 0.0, max_p)

def simuliere_verlaeufe(studierende: List[Student], stammdaten: Dict[str, pd.DataFrame], rng: np.random.Generator, cfg: Dict = None, population_seed: int = 12345):
    if cfg is None: cfg = CONFIG
    validate_sim_config_keys(cfg)
    module_df = stammdaten["module_df"]
    modul_sg_df = stammdaten["modul_studiengang_df"]
    support_df = stammdaten["support_angebote_df"]
    support_zuord_df = stammdaten["support_modul_zuordnung_df"]
    semester_df = stammdaten["semester_df"].sort_values("semester_nr").reset_index(drop=True)
    studiengaenge_df = stammdaten["studiengaenge_df"]

    semester_order = semester_df["semester_id"].tolist()
    semester_typ_order = semester_df["typ"].tolist()
    semester_lookup = {sid: i for i, sid in enumerate(semester_order)}

    # --- PRECOMPUTE PHASE (V4/V5 PERFORMANCE OPTIMIZATION) ---
    modul_data = module_df.set_index("modul_id").to_dict("index")
    modul_cp_map = {m: d["cp"] for m, d in modul_data.items()}
    modul_is_ba = {m: ("bachelorarbeit" in d["name"].lower()) for m, d in modul_data.items()}
    sg_infos = studiengaenge_df.set_index("studiengang_id").to_dict("index")

    # Precompute Studiengang-Module Lists and Sets
    sg_module_cache = {}
    sg_pflicht_cache = {}
    sg_ba_cache = {}
    for sg_id in sg_infos.keys():
        df = modul_sg_df[modul_sg_df["studiengang_id"] == sg_id]
        sg_module_cache[sg_id] = df.to_dict("records")
        sg_pflicht_cache[sg_id] = [r["modul_id"] for _, r in df.iterrows() if r["pflicht"]]
        sg_ba_cache[sg_id] = [r["modul_id"] for _, r in df.iterrows() if "bachelorarbeit" in modul_data[r["modul_id"]]["name"].lower()]

    # Precompute Support Offers
    support_list = support_df.to_dict("records")

    # Precompute Support Assignments (angebot_id -> list of modul_id)
    ang_to_mod = {}
    mod_to_ang_boost = {}
    for _, row in support_zuord_df.iterrows():
        a_id = row["angebot_id"]
        m_id = row["modul_id"]
        boost = row["wirkungsstaerke"]

        if a_id not in ang_to_mod: ang_to_mod[a_id] = []
        ang_to_mod[a_id].append(m_id)

        if m_id not in mod_to_ang_boost: mod_to_ang_boost[m_id] = {}
        mod_to_ang_boost[m_id][a_id] = boost

    # Semester types precomputed
    sem_types = semester_df.set_index("semester_id")["typ"].to_dict()
    ang_to_mod_sets = {a_id: set(m_list) for a_id, m_list in ang_to_mod.items()}

    # Support-Zuordnungs-Dict für Carry-over
    support_zuord_dict = {(r["modul_id"], r["angebot_id"]): float(r["wirkungsstaerke"]) for _, r in support_zuord_df.iterrows()}
    support_by_id = {r["angebot_id"]: r for r in support_df.to_dict("records")}

    # Vollständige Support-Liste (ALLE Angebote, auch blockierte) für Pad-Draws
    full_support_df = pd.DataFrame(SUPPORT_ANGEBOTE)
    support_list_all = full_support_df.to_dict("records")
    # Aktive Angebote (nach Universum-Filterung)
    active_support_ids = set(support_df["angebot_id"].tolist())

    # Konfigurierte Parameter (V5 Parametrisierung)
    anomalie_quote = cfg.get("anomalie_quote", CONFIG["anomalie_quote"])
    anomalie_typen = cfg.get("anomalie_typen", CONFIG["anomalie_typen"])
    anomalie_gewichte = cfg.get("anomalie_gewichte", CONFIG["anomalie_gewichte"])
    max_sem = cfg.get("max_simulations_semester", CONFIG["max_simulations_semester"])
    max_versuche = int(cfg.get("max_pruefungsversuche", CONFIG.get("max_pruefungsversuche", 3)))
    plateau_max_pausen = int(cfg.get("plateau_max_pausen", CONFIG.get("plateau_max_pausen", 2)))
    plateau_mot_pen = float(cfg.get("plateau_motivation_penalty", CONFIG.get("plateau_motivation_penalty", 0.08)))
    sehr_lang_trim_p = float(cfg.get("sehr_lang_trim_p", CONFIG.get("sehr_lang_trim_p", 0.40)))
    sehr_lang_drop_faktor = float(cfg.get("sehr_lang_dropout_faktor", CONFIG.get("sehr_lang_dropout_faktor", 0.30)))
    frueh_drop_faktor = float(cfg.get("fruehabbruch_dropout_faktor", CONFIG.get("fruehabbruch_dropout_faktor", 1.75)))
    fach_ref_note = float(cfg.get("support_referenz_note_fachlich", CONFIG.get("support_referenz_note_fachlich", 2.0)))
    max_p_drop = float(cfg.get("dropout_max_p", CONFIG["dropout_max_p"]))
    zeitkonto_budget_h = cfg.get("zeitkonto_budget_h", CONFIG["zeitkonto_budget_h"])
    sem_wochen = cfg.get("semester_wochen_faktor", CONFIG["semester_wochen_faktor"])
    zeitkonto_min_h = cfg.get("zeitkonto_min_h", CONFIG["zeitkonto_min_h"])
    ba_rest_cp = cfg.get("ba_zulassung_rest_cp", CONFIG["ba_zulassung_rest_cp"])
    drop_sig_const = cfg.get("modulabwurf_sigmoid_konstante_h", CONFIG["modulabwurf_sigmoid_konstante_h"])

    kosten_faktor = cfg.get("support_kosten_faktor", CONFIG["support_kosten_faktor"])
    rct_mode = cfg.get("rct_support_uptake", CONFIG["rct_support_uptake"])
    rct_rates = cfg.get("rct_rates", CONFIG["rct_rates"])
    disable_apathy = cfg.get("disable_apathy_dampening", CONFIG["disable_apathy_dampening"])
    apathy_thresh = cfg.get("apathy_threshold", CONFIG["apathy_threshold"])

    p_base_fach = cfg.get("support_p_base_fachlich", CONFIG["support_p_base_fachlich"])
    p_slope_fach = cfg.get("support_p_slope_fachlich", CONFIG["support_p_slope_fachlich"])
    p_rep_fach = cfg.get("support_p_repeat_bonus_fachlich", CONFIG["support_p_repeat_bonus_fachlich"])
    p_base_uebf = cfg.get("support_p_base_ueberfachlich", CONFIG["support_p_base_ueberfachlich"])
    p_slope_uebf = cfg.get("support_p_slope_ueberfachlich", CONFIG["support_p_slope_ueberfachlich"])
    p_base_psych = cfg.get("support_p_base_psychosozial", CONFIG["support_p_base_psychosozial"])
    p_slope_psych = cfg.get("support_p_slope_psychosozial", CONFIG["support_p_slope_psychosozial"])
    p_erst_bonus = cfg.get("support_p_erstakademiker_bonus", CONFIG["support_p_erstakademiker_bonus"])
    p_supp_max = cfg.get("support_p_max", CONFIG["support_p_max"])
    p_zeit_ausnahme = cfg.get("support_zeit_ausnahme_p", CONFIG["support_zeit_ausnahme_p"])

    boost_uebf_mot = cfg.get("support_boost_ueberfachlich_mot", CONFIG["support_boost_ueberfachlich_mot"])
    boost_uebf_soz = cfg.get("support_boost_ueberfachlich_soz", CONFIG["support_boost_ueberfachlich_soz"])
    boost_psych_mot = cfg.get("support_boost_psychosozial_mot", CONFIG["support_boost_psychosozial_mot"])
    boost_psych_soz = cfg.get("support_boost_psychosozial_soz", CONFIG["support_boost_psychosozial_soz"])
    carryover_faktor = cfg.get("support_carryover_faktor", CONFIG["support_carryover_faktor"])

    super_diff_thresh = cfg.get("super_klausur_diff_schwelle", CONFIG["super_klausur_diff_schwelle"])
    super_boost_base = cfg.get("super_klausur_boost_base", CONFIG["super_klausur_boost_base"])
    super_boost_slope = cfg.get("super_klausur_boost_slope", CONFIG["super_klausur_boost_slope"])
    glaett_alt = cfg.get("erwartete_note_glaettung_alt", CONFIG["erwartete_note_glaettung_alt"])
    glaett_neu = cfg.get("erwartete_note_glaettung_neu", CONFIG["erwartete_note_glaettung_neu"])
    mot_pen_fail = cfg.get("motivation_penalty_fehlversuch", CONFIG["motivation_penalty_fehlversuch"])
    mot_bon_pass = cfg.get("motivation_bonus_alle_bestanden", CONFIG["motivation_bonus_alle_bestanden"])
    soz_drift_std = cfg.get("soziale_integration_drift_std", CONFIG["soziale_integration_drift_std"])
    soz_pen_fail = float(cfg.get("soz_int_grade_feedback_fail", CONFIG.get("soz_int_grade_feedback_fail", 0.0)))
    soz_bon_pass = float(cfg.get("soz_int_grade_feedback_pass", CONFIG.get("soz_int_grade_feedback_pass", 0.0)))
    rep_salt = int(cfg.get("post_t0_replicate_salt", 0) or 0)
    rep_after_t0 = int(cfg.get("post_t0_replicate_after_fachsem", 0) or 0)
    # AP 21.9: Opt-in Kapazitäts-/Überfüllungs-Wirkdämpfung (Default 1.0 = bit-identisch zu DGP V5.1)
    crowding_eff_factor = float(cfg.get("crowding_efficacy_factor", 1.0))
    if not np.isfinite(crowding_eff_factor) or not (0.0 <= crowding_eff_factor <= 1.0):
        raise ValueError(f"crowding_efficacy_factor muss in [0.0, 1.0] liegen, erhalten: {crowding_eff_factor}")
    crowding_after_t0 = int(cfg.get("crowding_after_fachsem", 0) or 0)
    mult = cfg.get("support_effect_multiplier", CONFIG["support_effect_multiplier"])
    overload_penalty_factor = cfg.get("overload_penalty_factor", CONFIG["overload_penalty_factor"])
    overload_cap = cfg.get("overload_penalty_cap", CONFIG["overload_penalty_cap"])
    supp_deckel = cfg.get("support_deckel", CONFIG["support_deckel"])
    gew_supp_boost = cfg.get("gewicht_support_boost", CONFIG["gewicht_support_boost"])
    block_after_t0 = cfg.get("block_support_after_fachsem", None)
    step_int_cfg = cfg.get("step_intervention", None)
    enc_cfg = cfg.get("encouragement_nudge", None)
    log_every_n = cfg.get("log_every_n_studis", 5000)

    # --- Tracker ---
    tracker_modules_dropped = 0
    tracker_overload_hits = 0
    sum_p_by_typ = {"fachlich": 0.0, "ueberfachlich": 0.0, "psychosozial": 0.0}
    cnt_elig_by_typ = {"fachlich": 0, "ueberfachlich": 0, "psychosozial": 0}

    for idx, studi in enumerate(studierende):
        studi.stat_modules_dropped = 0  # Dynamisches Attribut fuer spaetere Auswertung
        studi.stat_overload_semesters = 0
        studi.stat_support_hours_total = 0.0
        studi.stat_max_overload_h = 0.0
        if (idx + 1) % log_every_n == 0: print(f"Simuliert: {idx+1}/{len(studierende)}")

        # Per-Student-Basis-Seed (synchronisiert über alle 10+ Parallelwelten)
        base_seed = (zlib.crc32(studi.studierenden_id.encode('utf-8')) ^ population_seed) & 0xFFFFFFFF
        rng_anomalie = np.random.default_rng((base_seed + 4) & 0xFFFFFFFF)

        # Exogene Beratungs-/Empfehlungs-Einladung Z_i in {0, 1} (Encouragement-IV AP 7.2 & Targeted Nudge AP 17.4; 0 Draws falls inaktiv oder deterministisch)
        z_encourage = 0
        if isinstance(enc_cfg, dict) and enc_cfg.get("enabled", True):
            per_student_z = enc_cfg.get("per_student_z")
            if isinstance(per_student_z, dict):
                z_encourage = int(per_student_z.get(studi.studierenden_id, 0))
            elif enc_cfg.get("force_z") is not None:
                z_encourage = int(enc_cfg["force_z"])
            else:
                rng_iv = np.random.default_rng((base_seed + 7) & 0xFFFFFFFF)
                z_encourage = int(rng_iv.random() < float(enc_cfg.get("p_assign", 0.50)))
        studi.encouragement_z = z_encourage

        bisherige_fach_supports = set()

        sg_info = sg_infos[studi.studiengang_id]
        sg_module_list = sg_module_cache[studi.studiengang_id]

        koh_idx = semester_lookup[studi.kohorten_semester_id]

        fachsem = 1
        chron_sem_idx = koh_idx

        anomalie_mask = rng_anomalie.random() < anomalie_quote
        if anomalie_mask:
            studi.anomalie_typ = rng_anomalie.choice(anomalie_typen, p=anomalie_gewichte)

        plateau_pausen = 0

        while chron_sem_idx < len(semester_order) and fachsem <= max_sem and not studi.abgebrochen and not studi.abschluss_erreicht and not studi.exmatrikuliert:
            akt_sem_id = semester_order[chron_sem_idx]
            akt_sem_typ = semester_typ_order[chron_sem_idx]

            # Anomalie Plateau (pausiert Fachsemester)
            if studi.anomalie_typ == "plateau" and fachsem in (3, 4) and plateau_pausen < plateau_max_pausen:
                plateau_pausen += 1
                studi.motivation = max(0.05, studi.motivation - plateau_mot_pen)
                chron_sem_idx += 1
                continue

            studi.einschreibungen.append({"semester_id": akt_sem_id, "fachsemester": fachsem, "status": "aktiv"})
            sem_seed = _salted_sem_seed(base_seed, rep_salt) if (rep_salt != 0 and fachsem > rep_after_t0) else base_seed

            # --- Zeitkonto berechnen ---
            verfuegbare_zeit = max(zeitkonto_min_h, zeitkonto_budget_h - (studi.erwerbstaetigkeit_std * sem_wochen))
            cp_bestanden_vor_sem = studi.cp_bestanden(modul_cp_map)

            # --- Module auswählen (Beachtung von Turnus und Voraussetzungen) ---
            geplante_module = []
            for row in sg_module_list:
                m_id = row["modul_id"]
                m_state = studi.modul_states[m_id]
                m_info = modul_data[m_id]

                # Check Turnus
                if m_info["turnus"] not in ("beides", akt_sem_typ):
                    continue

                # Offen und empfohlen <= fachsem ODER Wiederholung
                if m_state.status == "offen" and (row["empfohlenes_fachsemester"] <= fachsem or m_state.versuche > 0):
                    if modul_is_ba[m_id]:
                        if cp_bestanden_vor_sem < sg_info["cp_gesamt"] - ba_rest_cp:
                            continue
                    geplante_module.append(m_id)

            # Optional: Limit modules by Anomalie
            if studi.anomalie_typ == "super_schnell":
                voraus = [
                    r["modul_id"]
                    for r in sg_module_list
                    if r["empfohlenes_fachsemester"] == fachsem + 1
                    and studi.modul_states[r["modul_id"]].status == "offen"
                ]
                for v_m in voraus:
                    if modul_is_ba[v_m] and cp_bestanden_vor_sem < sg_info["cp_gesamt"] - ba_rest_cp:
                        continue
                    if modul_data[v_m]["turnus"] in ("beides", akt_sem_typ):
                        geplante_module.append(v_m)
                        break
            elif studi.anomalie_typ == "sehr_lang" and _keyed_uniform(sem_seed, fachsem, "sehr_lang_trim") < sehr_lang_trim_p:
                geplante_module = geplante_module[:max(1, len(geplante_module) - 1)]

            # --- Reaktive Support-Nutzung simulieren (Keyed Common Random Numbers pro Angebot) ---
            teilgenommene_angebote = []
            support_zeit_kosten = 0
            forced_typ_assigned = False

            for angebot in support_list_all:
                ang_id = angebot["angebot_id"]
                typ = angebot["typ"]
                rel_mod_set = ang_to_mod_sets.get(ang_id) if typ == "fachlich" else None
                geplante_relevante = [m for m in geplante_module if m in rel_mod_set] if rel_mod_set else []
                is_fach_elig = (typ != "fachlich") or bool(geplante_relevante)

                blocked = ang_id not in active_support_ids
                if block_after_t0 is not None and fachsem > int(block_after_t0):
                    blocked = True
                force_this_offer = False
                ignore_time_cap_step = False
                if isinstance(step_int_cfg, dict) and fachsem == int(step_int_cfg.get("fachsem", -1)):
                    allowed_typ = step_int_cfg.get("allow_only_typ", None)
                    if allowed_typ == "none":
                        blocked = True
                    elif allowed_typ is not None and typ != allowed_typ:
                        blocked = True
                    elif allowed_typ is not None and bool(step_int_cfg.get("force_do_all", False)) and not blocked and not forced_typ_assigned:
                        if is_fach_elig:
                            force_this_offer = True
                            ignore_time_cap_step = bool(step_int_cfg.get("ignore_time_cap", False))
                p = 0.0

                if rct_mode:
                    if typ == "fachlich":
                        if is_fach_elig:
                            p = rct_rates["fachlich"]
                    else:
                        p = rct_rates.get(typ, 0.02)
                else:
                    if typ == "fachlich":
                        if is_fach_elig:
                            p = p_base_fach + (studi.erwartete_note - fach_ref_note) * p_slope_fach
                            for m in geplante_relevante:
                                if studi.modul_states[m].versuche > 0:
                                    p += p_rep_fach
                            if studi.erstakademiker:
                                p += p_erst_bonus
                    elif typ == "ueberfachlich":
                        p = p_base_uebf + (0.5 - studi.motivation) * p_slope_uebf
                        if not disable_apathy and studi.motivation < apathy_thresh:
                            p *= (studi.motivation / apathy_thresh)
                    else:  # psychosozial
                        p = p_base_psych + (0.5 - studi.soziale_integration) * p_slope_psych
                        if studi.erstakademiker:
                            p += p_erst_bonus
                        if not disable_apathy and studi.soziale_integration < apathy_thresh:
                            p *= (studi.soziale_integration / apathy_thresh)

                    if z_encourage == 1 and isinstance(enc_cfg, dict) and enc_cfg.get("enabled", True):
                        enc_sem = enc_cfg.get("target_fachsem", None)
                        per_student_typ = enc_cfg.get("per_student_target_typ")
                        enc_typ = (
                            per_student_typ.get(studi.studierenden_id, enc_cfg.get("target_typ", "all"))
                            if isinstance(per_student_typ, dict)
                            else enc_cfg.get("target_typ", "all")
                        )
                        enc_ang = enc_cfg.get("target_angebot_id", None)
                        sem_ok = (enc_sem is None) or (
                            fachsem in enc_sem if isinstance(enc_sem, (list, tuple, set)) else fachsem == int(enc_sem)
                        )
                        typ_ok = (enc_typ == "all") or (typ == enc_typ)
                        ang_ok = (enc_ang is None) or (
                            ang_id in enc_ang if isinstance(enc_ang, (list, tuple, set)) else ang_id == str(enc_ang)
                        )
                        if sem_ok and typ_ok and ang_ok and is_fach_elig:
                            p += float(enc_cfg.get("uptake_boost_pp", 0.15))

                    p = _clip_float(p, 0.0, p_supp_max)

                # Marginale Anfrageneigung auf zulässigen Slots für Welt-I-Kalibrierung mitzählen
                if not blocked and is_fach_elig:
                    sum_p_by_typ[typ] += p
                    cnt_elig_by_typ[typ] += 1

                # Welt-invariante Angebots- & Zeitausnahme-Ziehung pro (Student, Fachsemester, Angebot)
                u_supp = _keyed_uniform(sem_seed, fachsem, f"supp_use:{ang_id}")
                u_exc = _keyed_uniform(sem_seed, fachsem, f"supp_exc:{ang_id}")
                nutzt_support = (u_supp < p) or force_this_offer

                if nutzt_support and not blocked:
                    kost = angebot.get("kosten_h", 30) * kosten_faktor
                    if ignore_time_cap_step or verfuegbare_zeit - support_zeit_kosten - kost >= 0 or u_exc < p_zeit_ausnahme:
                        teilgenommene_angebote.append(ang_id)
                        support_zeit_kosten += kost
                        studi.support_teilnahmen.append({"semester_id": akt_sem_id, "angebot_id": ang_id})
                        if force_this_offer:
                            forced_typ_assigned = True

            # --- Motivation/Integration Boost durch Support ---
            mult_eff = (
                mult * crowding_eff_factor
                if (crowding_eff_factor < 1.0 and fachsem > crowding_after_t0)
                else mult
            )
            for ang_id in teilgenommene_angebote:
                ang = support_by_id.get(ang_id, {})
                if ang.get("typ") == "ueberfachlich":
                    studi.motivation = min(1.0, studi.motivation + boost_uebf_mot * mult_eff)
                    studi.soziale_integration = min(1.0, studi.soziale_integration + boost_uebf_soz * mult_eff)
                elif ang.get("typ") == "psychosozial":
                    studi.motivation = min(1.0, studi.motivation + boost_psych_mot * mult_eff)
                    studi.soziale_integration = min(1.0, studi.soziale_integration + boost_psych_soz * mult_eff)

            # --- Probabilistischer Modulabwurf (Keyed Common Random Numbers pro Kandidatenmodul) ---
            sem_modules_dropped = 0
            geplanter_workload = sum(modul_data[m]["workload_h"] for m in geplante_module)
            ueberschuss = geplanter_workload + support_zeit_kosten - verfuegbare_zeit - studi.hidden_zeit_puffer
            if ueberschuss > 0 and len(geplante_module) > 1:
                tracker_overload_hits += 1
                geplante_module.sort(key=lambda m: (modul_data[m]["schwierigkeit"], m))
            while ueberschuss > 0 and len(geplante_module) > 1:
                cand_mod = geplante_module[-1]
                p_drop_mod = _clip_float(ueberschuss / (ueberschuss + drop_sig_const), 0.0, 0.99)
                if _keyed_uniform(sem_seed, fachsem, f"mod_drop:{cand_mod}") < p_drop_mod:
                    dropped = geplante_module.pop()
                    geplanter_workload -= modul_data[dropped]["workload_h"]
                    ueberschuss = geplanter_workload + support_zeit_kosten - verfuegbare_zeit - studi.hidden_zeit_puffer
                    tracker_modules_dropped += 1
                    studi.stat_modules_dropped += 1
                    sem_modules_dropped += 1
                else:
                    break

            # Berechne verbleibenden Overload & semesterweise Zeitbudget-Telemetrie (AP 17.1, 0 RNG-Ziehungen)
            total_workload = geplanter_workload + support_zeit_kosten
            overload = max(0, total_workload - verfuegbare_zeit)
            overload_penalty_raw = (overload / 100.0) * overload_penalty_factor
            overload_penalty = float(min(overload_cap, overload_penalty_raw)) if overload_cap is not None else overload_penalty_raw
            studi.stat_support_hours_total += float(support_zeit_kosten)
            if overload > 0:
                studi.stat_overload_semesters += 1
                if float(overload) > studi.stat_max_overload_h:
                    studi.stat_max_overload_h = float(overload)
            studi.einschreibungen[-1]["modules_dropped_sem"] = int(sem_modules_dropped)
            studi.einschreibungen[-1]["support_hours_sem"] = round(float(support_zeit_kosten), 1)
            studi.einschreibungen[-1]["overload_h_sem"] = round(float(overload), 1)

            # --- Prüfungen ablegen ---
            durchgefallen_dieses_sem = 0
            sem_pruefungen = []
            teilgenommene_set = set(teilgenommene_angebote)
            for m_id in geplante_module:
                m_state = studi.modul_states[m_id]
                m_state.versuche += 1

                # Fachlicher Support Boost MIT deterministisch sortiertem Carry-over
                current_boost_sum = sum(support_zuord_dict.get((m_id, ang_id), 0.0) for ang_id in teilgenommene_angebote)
                carryover_ids = sorted(bisherige_fach_supports - teilgenommene_set)
                carryover_boost_sum = sum(support_zuord_dict.get((m_id, ang_id), 0.0) for ang_id in carryover_ids)
                boost_sum = current_boost_sum + carryover_boost_sum * carryover_faktor
                raw_boost = boost_sum * gew_supp_boost * mult_eff if boost_sum > 0.0 else 0.0
                boost = _clip_float(raw_boost, 0.0, supp_deckel)

                # Deterministisches Prüfungsrauschen
                e_noise = get_exam_noise(sem_seed, m_id, m_state.versuche, cfg)

                note, bestanden, note_cf = simuliere_pruefung(
                    schwierigkeit=modul_data[m_id]["schwierigkeit"],
                    erwartete_note=studi.erwartete_note,
                    motivation=studi.motivation,
                    soz_int=studi.soziale_integration,
                    fachlicher_boost=boost,
                    versuch=m_state.versuche,
                    overload_penalty=overload_penalty,
                    exam_noise=e_noise,
                    cfg=cfg
                )

                p_rec = PruefungsErgebnis(
                    semester_id=akt_sem_id, modul_id=m_id, versuch=m_state.versuche,
                    note=note, bestanden=bestanden, note_counterfactual=note_cf, support_genutzt=(boost > 0),
                    hidden_motivation=studi.motivation,
                    hidden_soziale_integration=studi.soziale_integration,
                    hidden_erwartete_note=studi.erwartete_note,
                    hidden_overload=overload,
                    hidden_zeit_puffer=studi.hidden_zeit_puffer,
                    hidden_penalty_capped=(overload_cap is not None and overload_penalty_raw > overload_cap),
                    hidden_support_capped=(raw_boost > supp_deckel)
                )
                studi.pruefungen.append(p_rec)

                if bestanden:
                    m_state.status = "bestanden"
                    m_state.note = note
                    sem_pruefungen.append(p_rec)
                else:
                    durchgefallen_dieses_sem += 1
                    if m_state.versuche >= max_versuche:
                        m_state.status = "gescheitert"
                        # DGP V5.1: Endgültiges Nichtbestehen (3. Fehlversuch) führt auch bei BA und Wahlpflicht zur Exmatrikulation
                        studi.exmatrikuliert = True

            # --- Super-Klausur Motivationsboost & Dynamische Fähigkeiten ---
            for p_erg in sem_pruefungen:
                grade_diff = studi.erwartete_note - p_erg.note
                if grade_diff >= super_diff_thresh:
                    super_boost = super_boost_base + super_boost_slope * (grade_diff - super_diff_thresh)
                    studi.motivation = min(1.0, studi.motivation + super_boost)

            # --- Dynamisches Update der erwarteten Note (Fähigkeiten-Gewinn) ---
            if sem_pruefungen:
                sem_gpa = sum(p.note for p in sem_pruefungen) / len(sem_pruefungen)
                if sem_gpa < studi.erwartete_note:
                    studi.erwartete_note = round(glaett_alt * studi.erwartete_note + glaett_neu * sem_gpa, 2)

            # --- Motivation/Integration nach Semesterergebnis ---
            if durchgefallen_dieses_sem > 0:
                studi.motivation = max(0.05, studi.motivation - mot_pen_fail * durchgefallen_dieses_sem)
            elif len(geplante_module) > 0:
                studi.motivation = min(1.0, studi.motivation + mot_bon_pass)

            # AP 11.8: Optionale schwache Noten-Rückkopplung auf soziale Integration (Default 0.0 = inaktiv)
            if soz_pen_fail != 0.0 or soz_bon_pass != 0.0:
                if durchgefallen_dieses_sem > 0:
                    studi.soziale_integration = _clip_float(
                        studi.soziale_integration - soz_pen_fail * durchgefallen_dieses_sem,
                        0.05,
                        1.0,
                    )
                elif len(geplante_module) > 0:
                    studi.soziale_integration = _clip_float(
                        studi.soziale_integration + soz_bon_pass,
                        0.05,
                        1.0,
                    )

            # Soziale Integration Drift (welt-invariant per Fachsemester)
            studi.soziale_integration = _clip_float(
                studi.soziale_integration + _keyed_std_normal(sem_seed, fachsem, "social_drift") * soz_drift_std,
                0.05,
                1.0,
            )

            # --- Abschluss / Dropout ---
            cp_bestanden = studi.cp_bestanden(modul_cp_map)
            if (
                not studi.exmatrikuliert
                and cp_bestanden >= sg_info["cp_gesamt"]
                and studi.alle_pflicht_bestanden(sg_pflicht_cache[studi.studiengang_id])
            ):
                ba_module = sg_ba_cache[studi.studiengang_id]
                if not ba_module or studi.modul_states[ba_module[0]].status == "bestanden":
                    studi.abschluss_erreicht = True

            if not studi.abschluss_erreicht and not studi.exmatrikuliert:
                cp_soll = (fachsem / sg_info["regelstudienzeit"]) * sg_info["cp_gesamt"]
                cp_rueckstand = max(0.0, cp_soll - cp_bestanden)
                p_drop = berechne_dropout(studi.motivation, studi.soziale_integration, cp_rueckstand, durchgefallen_dieses_sem, fachsem, overload_penalty, cfg=cfg)
                if studi.anomalie_typ == "sehr_lang":
                    p_drop *= sehr_lang_drop_faktor
                elif studi.anomalie_typ == "fruehabbruch" and fachsem <= 2:
                    p_drop = _clip_float(p_drop * frueh_drop_faktor, 0.0, max_p_drop)
                # Optionaler direkter Z-Effekt für IV-Stresstest "Verletzte Exklusionsrestriktion" (AP 10.5)
                if z_encourage == 1 and isinstance(enc_cfg, dict) and enc_cfg.get("direct_dropout_delta_pp"):
                    enc_sem_d = enc_cfg.get("target_fachsem", None)
                    if enc_sem_d is None or (
                        fachsem in enc_sem_d if isinstance(enc_sem_d, (list, tuple, set)) else fachsem == int(enc_sem_d)
                    ):
                        p_drop = _clip_float(p_drop + float(enc_cfg["direct_dropout_delta_pp"]), 0.0, max_p_drop)
                if _keyed_uniform(sem_seed, fachsem, "sem_dropout") < p_drop:
                    studi.abgebrochen = True

            # Carry-over fachlicher Supports für nächstes Semester merken
            for ang_id in teilgenommene_angebote:
                if support_by_id.get(ang_id, {}).get("typ") == "fachlich":
                    bisherige_fach_supports.add(ang_id)

            fachsem += 1
            chron_sem_idx += 1

    stammdaten["_last_tracker_stats"] = {
        "overload_hits": int(tracker_overload_hits),
        "modules_dropped": int(tracker_modules_dropped),
        "empirical_marginal_attempt_rates": {
            t_k: round(sum_p_by_typ[t_k] / max(1, cnt_elig_by_typ[t_k]), 6)
            for t_k in ("fachlich", "ueberfachlich", "psychosozial")
        },
    }
    print(f"\n[V5 TRACKER] Zeitbudget-Analyse abgeschlossen:")
    print(f"[V5 TRACKER] In {tracker_overload_hits} Semestern wurde die Workload-Schranke gesprengt.")
    print(f"[V5 TRACKER] Insgesamt wurden {tracker_modules_dropped} Modulpruefungen wegen Ueberlast/Zeitbudget zurueck in die Warteschlange geworfen.")

    return studierende
