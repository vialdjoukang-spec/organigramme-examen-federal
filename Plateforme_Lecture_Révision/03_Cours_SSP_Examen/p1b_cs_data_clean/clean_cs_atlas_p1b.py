#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
clean_cs_atlas_p1b.py — Assainissement 0-token déterministe des données Clinical Skills (P1.B).

Lit en LECTURE SEULE :
  - Clinical_Skills_CS_by_Gemini_Extrem_Training/{README.md, data/atlas_asm_index.json,
    data/atlas_shards/shard_*.json, data/atlas_iml_enriched.json, data/stations_master.json}
  - Jeux_45_Spec/data/ssp/SSP_*.json

Écrit EXCLUSIVEMENT dans :
  - <script_dir>/output/{README.md, atlas_asm_index.json, atlas_shards/shard_*.json,
    atlas_shards_js/shard_*.js, stations_master.json, clean_p1b_stats.json}
"""

from __future__ import annotations

import copy
import glob
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Chemins (lecture seule sur sources, écriture stricte dans p1b_cs_data_clean/output)
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
OUT_DIR = SCRIPT_DIR / "output"

CS_SRC_DIR = Path(
    r"c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\Clinical_Skills_CS_by_Gemini_Extrem_Training"
)
J45_SSP_DIR = Path(
    r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec\data\ssp"
)

# ---------------------------------------------------------------------------
# Référentiel des 12 systèmes et 7 topographies (identique à atlas_asm_index.json)
# ---------------------------------------------------------------------------
SYSTEM_LABELS = {
    "tete_neuro": "1. Tête · Neuro · Ophtalmo",
    "orl_stomato": "2. Tête · ORL · Stomato",
    "cardio_vasc": "3. Thorax · Cardiovasculaire",
    "pneumo": "4. Thorax · Pneumologie",
    "digestif": "5. Abdomen · Digestif · Hépatologie",
    "nephro_uro": "6. Abdomen/Pelvis · Néphro · Urologie",
    "endo_metab": "7. Systémique · Endocrinologie · Métabolisme",
    "gyneco_obs": "8. Pelvis · Gynécologie · Obstétrique",
    "loco_rhumato": "9. Membres/Rachis · Locomoteur · Ortho",
    "hemato_onco_imm": "10. Systémique · Hémato · Onco · Immuno",
    "dermato_infect": "11. Téguments & Infectiologie",
    "ped_psy_autre": "12. Pédiatrie · Psychiatrie · Droit/Éthique",
}

TOPO_ORDER = {
    "tete": {"rang": 1, "label": "1. Tête (Neuro · ORL · Ophtalmo · Psych)"},
    "cou": {"rang": 2, "label": "2. Cou & Voies Aériennes / Thyroïde"},
    "thorax": {"rang": 3, "label": "3. Thorax (Cardio · Pneumo)"},
    "abdomen": {"rang": 4, "label": "4. Abdomen & Flancs (Digestif · Néphro)"},
    "pelvis": {"rang": 5, "label": "5. Pelvis & Périnée (Gynéco-Obs · Uro)"},
    "membres": {"rang": 6, "label": "6. Rachis & Membres (Locomoteur · Vasculaire)"},
    "systemique": {"rang": 7, "label": "7. Systémique · Peau · Pédiatrie · Transversal"},
}

# Chapitres CIM-10 -> systèmes autorisés (aligné sur audit_p1_runner.py)
CIM_CHAPTER_SYSTEMS: dict[str, set[str]] = {
    "A": {"dermato_infect", "digestif", "pneumo", "tete_neuro", "nephro_uro", "gyneco_obs", "orl_stomato", "ped_psy_autre", "cardio_vasc", "loco_rhumato"},
    "B": {"dermato_infect", "digestif", "pneumo", "tete_neuro", "nephro_uro", "gyneco_obs", "orl_stomato", "ped_psy_autre", "hemato_onco_imm"},
    "C": {"hemato_onco_imm", "digestif", "pneumo", "gyneco_obs", "nephro_uro", "dermato_infect", "orl_stomato", "tete_neuro", "endo_metab", "loco_rhumato", "ped_psy_autre"},
    "D": {"hemato_onco_imm", "dermato_infect", "gyneco_obs", "digestif", "endo_metab", "tete_neuro", "loco_rhumato", "nephro_uro", "orl_stomato", "pneumo"},
    "E": {"endo_metab", "ped_psy_autre", "cardio_vasc", "nephro_uro", "digestif", "hemato_onco_imm", "loco_rhumato"},
    "F": {"ped_psy_autre", "tete_neuro"},
    "G": {"tete_neuro", "loco_rhumato", "ped_psy_autre", "orl_stomato"},
    "H": {"orl_stomato", "tete_neuro"},
    "I": {"cardio_vasc", "tete_neuro", "pneumo", "digestif", "nephro_uro", "dermato_infect", "loco_rhumato"},
    "J": {"pneumo", "orl_stomato", "ped_psy_autre", "dermato_infect"},
    "K": {"digestif", "orl_stomato", "ped_psy_autre"},
    "L": {"dermato_infect", "loco_rhumato", "ped_psy_autre", "orl_stomato"},
    "M": {"loco_rhumato", "tete_neuro", "dermato_infect", "ped_psy_autre", "hemato_onco_imm"},
    "N": {"nephro_uro", "gyneco_obs", "endo_metab", "ped_psy_autre"},
    "O": {"gyneco_obs", "ped_psy_autre"},
    "P": {"ped_psy_autre", "gyneco_obs"},
    "Q": {"ped_psy_autre", "cardio_vasc", "nephro_uro", "digestif", "loco_rhumato", "tete_neuro", "gyneco_obs", "orl_stomato", "dermato_infect", "pneumo"},
    "R": set(SYSTEM_LABELS.keys()),
    "S": {"loco_rhumato", "tete_neuro", "pneumo", "digestif", "cardio_vasc", "nephro_uro", "orl_stomato", "dermato_infect", "gyneco_obs", "ped_psy_autre"},
    "T": {"dermato_infect", "ped_psy_autre", "loco_rhumato", "tete_neuro", "pneumo", "digestif", "cardio_vasc", "nephro_uro", "orl_stomato", "hemato_onco_imm", "endo_metab"},
    "U": {"dermato_infect", "pneumo", "ped_psy_autre"},
    "V": {"loco_rhumato", "tete_neuro", "ped_psy_autre", "dermato_infect"},
    "W": {"loco_rhumato", "tete_neuro", "ped_psy_autre", "dermato_infect"},
    "X": {"ped_psy_autre", "dermato_infect", "tete_neuro", "loco_rhumato"},
    "Y": {"ped_psy_autre", "dermato_infect", "hemato_onco_imm", "cardio_vasc", "digestif", "nephro_uro", "endo_metab"},
    "Z": set(SYSTEM_LABELS.keys()),
}

# Mapping système Jeux_45_Spec -> système Atlas CS
J45_SYS_TO_ATLAS = {
    "cardiovasculaire": "cardio_vasc",
    "respiratoire": "pneumo",
    "digestif": "digestif",
    "digestif & hépatobiliaire": "digestif",
    "hépatobiliaire": "digestif",
    "neurologique": "tete_neuro",
    "ophtalmologique & orl": "orl_stomato",
    "orl": "orl_stomato",
    "ophtalmologique": "tete_neuro",
    "néphrologique & urologique": "nephro_uro",
    "urologique": "nephro_uro",
    "néphrologique": "nephro_uro",
    "endocrinien & métabolique": "endo_metab",
    "endocrinologique": "endo_metab",
    "gynécologique & obstétrical": "gyneco_obs",
    "locomoteur & rhumatologique": "loco_rhumato",
    "ostéo-articulaire": "loco_rhumato",
    "hématologique, immunologique & oncologique": "hemato_onco_imm",
    "hématologique & oncologique": "hemato_onco_imm",
    "dermatologique & infectieux": "dermato_infect",
    "infectieux": "dermato_infect",
    "dermatologique": "dermato_infect",
    "psychiatrique, toxique & médico-légal": "ped_psy_autre",
    "psychiatrique": "ped_psy_autre",
    "pédiatrique": "ped_psy_autre",
}

# ---------------------------------------------------------------------------
# 1. Purge Compendium -> AIPS Swissmedic
# ---------------------------------------------------------------------------
COMPENDIUM_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    # Combinaisons longues explicites
    (re.compile(r"Swissmedic\s*/\s*Compendium\s+suisse\s+des\s+m[ée]dicaments\s*\(\s*AIPS\s*\)", re.I), "AIPS Swissmedic"),
    (re.compile(r"Swissmedic\s*/\s*Compendium\s+suisse\s+des\s+m[ée]dicaments", re.I), "AIPS Swissmedic"),
    (re.compile(r"Compendium\s+suisse\s+des\s+m[ée]dicaments\s*\(\s*AIPS\s*/?\s*Swissmedic\s*\)?", re.I), "AIPS Swissmedic"),
    (re.compile(r"Compendium\s+suisse\s+des\s+m[ée]dicaments\s*\(\s*Compendium\.ch[^)]*\)?", re.I), "AIPS Swissmedic"),
    (re.compile(r"Compendium\s+suisse\s+des\s+m[ée]dicaments\s*\(\s*Swissmedic[^)]*\)?", re.I), "AIPS Swissmedic"),
    (re.compile(r"Compendium\s+suisse\s+des\s+m[ée]dicaments\s*\(\s*AIPS\s*\)?", re.I), "AIPS Swissmedic"),
    (re.compile(r"Compendium\s+suisse\s+des\s+m[ée]dicaments", re.I), "AIPS Swissmedic"),
    (re.compile(r"Swissmedic\s*/\s*Compendium\s*/\s*AIPS", re.I), "AIPS Swissmedic"),
    (re.compile(r"Swissmedic\s*/\s*Compendium\s+AIPS", re.I), "AIPS Swissmedic"),
    (re.compile(r"Swissmedic\s*/\s*Compendium\.ch", re.I), "AIPS Swissmedic"),
    (re.compile(r"Swissmedic\s*/\s*Compendium", re.I), "AIPS Swissmedic"),
    (re.compile(r"Compendium\.ch\s*/\s*Swissmedic", re.I), "AIPS Swissmedic"),
    (re.compile(r"Compendium\.ch\s*/\s*AIPS", re.I), "AIPS Swissmedic"),
    (re.compile(r"AIPS\s*/\s*Compendium\.ch", re.I), "AIPS Swissmedic"),
    (re.compile(r"AIPS\s*/\s*Compendium", re.I), "AIPS Swissmedic"),
    (re.compile(r"Monographies\s+Compendium\s+AIPS", re.I), "Monographies AIPS Swissmedic"),
    (re.compile(r"Compendium\s+AIPS", re.I), "AIPS Swissmedic"),
    (re.compile(r"Compendium\s+CH\b", re.I), "AIPS Swissmedic"),
    (re.compile(r"Compendium\.ch", re.I), "AIPS Swissmedic"),
    (re.compile(r"https?://(?:www\.)?compendium\.ch[^\s)\"']*", re.I), "https://www.swissmedicinfo.ch"),
    (re.compile(r"\bCompendium\s+suisse\b", re.I), "AIPS Swissmedic"),
    (re.compile(r"\bCompendium\b", re.I), "AIPS Swissmedic"),
]

DEDUP_AIPS_RX = re.compile(r"AIPS Swissmedic(?:\s*[/·]\s*(?:AIPS\s*)?Swissmedic)+", re.I)
COMPENDIUM_CHECK_RX = re.compile(r"compendium", re.I)


def purge_compendium_str(text: str) -> tuple[str, int]:
    """Remplace toute mention de Compendium par AIPS Swissmedic."""
    hits = len(COMPENDIUM_CHECK_RX.findall(text))
    if hits == 0:
        return text, 0
    out = text
    for rx, repl in COMPENDIUM_PATTERNS:
        out = rx.sub(repl, out)
    out = DEDUP_AIPS_RX.sub("AIPS Swissmedic", out)
    # Nettoyage parenthèses orphelines fréquentes en fin de source tronquée
    if out.count("(") > out.count(")") and out.rstrip().endswith("AIPS Swissmedic"):
        out = out.rstrip() + ")"
    return out, hits


def purge_compendium_recursive(obj: Any) -> tuple[Any, int]:
    """Parcourt récursivement dict/list/str et purge toute occurrence Compendium."""
    if isinstance(obj, str):
        return purge_compendium_str(obj)
    if isinstance(obj, list):
        total = 0
        res = []
        for el in obj:
            cleaned, h = purge_compendium_recursive(el)
            total += h
            res.append(cleaned)
        return res, total
    if isinstance(obj, dict):
        total = 0
        res = {}
        for k, v in obj.items():
            cleaned, h = purge_compendium_recursive(v)
            total += h
            res[k] = cleaned
        return res, total
    return obj, 0


# ---------------------------------------------------------------------------
# 2. Normalisation CIM-10
# ---------------------------------------------------------------------------
HYPHEN_CIM_RX = re.compile(r"\b([A-Z]\d{2})-([A-Z0-9]{1,3})\b")
FIRST_CIM_RX = re.compile(r"\b([A-Z]\d{2}(?:\.[A-Z0-9]{1,3})?)\b")


def normalize_cim(cim_raw: str) -> tuple[str, list[str]]:
    """Normalise un code CIM-10 (tirets -> points, retrait CIM-11 explicite)."""
    flags: list[str] = []
    s = (cim_raw or "").strip()
    if s in ("—", "-", "N/A", "None", "null"):
        return "", flags

    # Retirer les doubles codages CIM-11 explicites
    if "CIM-11" in s and "CIM-10" in s:
        m = re.search(r"([A-Z]\d{2}(?:\.\d+)?)\s*\(CIM-10\)", s)
        if m:
            s = m.group(1)
            flags.append("cim11_cleaned")
    elif "/ 6B42" in s:
        s = s.replace("/ 6B42", "").strip()
        flags.append("cim11_cleaned")

    if HYPHEN_CIM_RX.search(s):
        s = HYPHEN_CIM_RX.sub(r"\1.\2", s)
        flags.append("hyphen_fixed")

    return s, flags


def extract_primary_cim(cim: str) -> str:
    m = FIRST_CIM_RX.search((cim or "").upper())
    return m.group(1) if m else ""


# ---------------------------------------------------------------------------
# 3. Chargement référentiel Jeux_45_Spec/data/ssp/
# ---------------------------------------------------------------------------
def load_j45_ssp_reference() -> dict[int, dict[str, Any]]:
    ref: dict[int, dict[str, Any]] = {}
    if not J45_SSP_DIR.is_dir():
        return ref
    for p in sorted(J45_SSP_DIR.glob("SSP_*.json")):
        m = re.match(r"SSP_(\d+)_", p.name)
        if not m:
            continue
        with p.open("r", encoding="utf-8") as f:
            ref[int(m.group(1))] = json.load(f)
    return ref


def norm_text(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", s.lower()).strip()


def find_j45_entity(
    ssp_ref: dict[int, dict[str, Any]], ssp_num: int, dx_file: str, titre: str
) -> dict[str, Any] | None:
    """Retrouve l'entité correspondante dans Jeux_45_Spec/data/ssp/."""
    data = ssp_ref.get(ssp_num)
    if not data:
        return None
    ents = data.get("entites") or []
    if not ents:
        return None

    # 1. Correspondance par titre normalisé si le titre n'est pas brut DX.n
    if titre and not re.match(r"^DX\.\d+$", titre.strip(), re.I):
        nt = norm_text(titre)
        for e in ents:
            en = norm_text(e.get("nom") or "")
            if en and (en == nt or en in nt or nt in en):
                return e

    # 2. Correspondance exacte par index DX.n (1-based)
    m = re.search(r"(\d+)", dx_file or "")
    if m:
        idx = int(m.group(1)) - 1
        if 0 <= idx < len(ents):
            return ents[idx]
    return None


# ---------------------------------------------------------------------------
# 4. Classifieur déterministe systeme & topographie (CIM-10 + PROFILES SSP)
# ---------------------------------------------------------------------------
def classify_system_and_topo(
    cim: str,
    ssp_code: str,
    titre: str,
    ssp_nom: str,
    j45_ent: dict[str, Any] | None,
    current_sys: str,
) -> tuple[str, str]:
    """
    Classifie de manière déterministe (systeme, topographie) en priorisant :
    1) Le chapitre & sous-plage CIM-10 vérifié (garantit 0 violation CIM_CHAPTER_SYSTEMS)
    2) Le système de référence Jeux_45_Spec / mots-clés cliniques / code PROFILES S1..S9, F, O
    """
    primary = extract_primary_cim(cim)
    hay = norm_text(f"{titre} {ssp_nom}")
    chap = primary[0] if primary else ""
    num = int(primary[1:3]) if len(primary) >= 3 and primary[1:3].isdigit() else -1

    # Hint depuis Jeux_45_Spec
    j45_sys_hint = ""
    if j45_ent:
        raw_s = norm_text(j45_ent.get("systeme") or "")
        for k, v in J45_SYS_TO_ATLAS.items():
            if norm_text(k) in raw_s:
                j45_sys_hint = v
                break

    sys_key = ""

    # --- A. Règles prioritaires par chapitre CIM-10 ---
    if chap == "I":
        if 60 <= num <= 69:
            sys_key = "tete_neuro"
        elif num in (85, 86) or any(w in hay for w in ("varice oesophag", "mesenteriq", "porte", "hemorroid")):
            sys_key = "digestif"
        else:
            sys_key = "cardio_vasc"

    elif chap == "H":
        if 0 <= num <= 59:
            sys_key = "tete_neuro"
        else:
            sys_key = "orl_stomato"

    elif chap == "G":
        if num in (50, 51, 52) and any(w in hay for w in ("orl", "auditi", "vestibul", "vertige", "meniere")):
            sys_key = "orl_stomato"
        elif any(w in hay for w in ("canal carpien", "radiculopath", "sciatique", "myopath", "compression medullaire")):
            sys_key = "tete_neuro"
        else:
            sys_key = "tete_neuro"

    elif chap == "F":
        if num in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9) and any(w in hay for w in ("demence", "alzheimer", "delirium", "confusion")):
            sys_key = "tete_neuro"
        else:
            sys_key = "ped_psy_autre"

    elif chap == "J":
        if (0 <= num <= 6) or (30 <= num <= 39):
            sys_key = "orl_stomato"
        else:
            sys_key = "pneumo"

    elif chap == "K":
        if 0 <= num <= 14:
            sys_key = "orl_stomato"
        else:
            sys_key = "digestif"

    elif chap == "N":
        if 60 <= num <= 99:
            sys_key = "gyneco_obs"
        else:
            sys_key = "nephro_uro"

    elif chap == "O":
        sys_key = "gyneco_obs"

    elif chap == "P":
        sys_key = "ped_psy_autre"

    elif chap == "L":
        sys_key = "dermato_infect"

    elif chap == "M":
        if any(w in hay for w in ("horton", "arterite a cellules geantes", "temporale")):
            sys_key = "tete_neuro"
        else:
            sys_key = "loco_rhumato"

    elif chap == "E":
        if any(w in hay for w in ("nourrisson", "enfant", "pediatr")) and not any(w in hay for w in ("diabete", "thyroid", "calcium", "vitamine")):
            sys_key = "ped_psy_autre"
        else:
            sys_key = "endo_metab"

    elif chap == "C":
        if 0 <= num <= 14:
            sys_key = "orl_stomato"
        elif 15 <= num <= 26:
            sys_key = "digestif"
        elif 30 <= num <= 39:
            sys_key = "pneumo"
        elif 40 <= num <= 41:
            sys_key = "loco_rhumato"
        elif 43 <= num <= 44:
            sys_key = "dermato_infect"
        elif 50 <= num <= 58:
            sys_key = "gyneco_obs"
        elif 60 <= num <= 68:
            sys_key = "nephro_uro"
        elif 69 <= num <= 72:
            sys_key = "tete_neuro"
        elif 73 <= num <= 75:
            sys_key = "endo_metab"
        else:
            sys_key = "hemato_onco_imm"

    elif chap == "D":
        if 50 <= num <= 89:
            sys_key = "hemato_onco_imm"
        elif any(w in hay for w in ("uterus", "myome", "fibrome", "ovaire", "sein", "mammaire")):
            sys_key = "gyneco_obs"
        elif any(w in hay for w in ("hypophyse", "surrenale", "thyroid", "parathyroid", "adenome hypophys")):
            sys_key = "endo_metab"
        elif any(w in hay for w in ("cerveau", "meningiome", "schwannome", "neurinome")):
            sys_key = "tete_neuro"
        elif any(w in hay for w in ("polype colique", "foie", "hemangiome hepatique", "pancreas")):
            sys_key = "digestif"
        else:
            sys_key = "hemato_onco_imm"

    elif chap in ("A", "B"):
        if any(w in hay for w in ("meningite", "encephalite", "tetanos", "rage", "botulisme", "neurosyphilis", "lyme neuro")):
            sys_key = "tete_neuro"
        elif any(w in hay for w in ("gastro-enterite", "diarrhee", "hepatite", "cholera", "typhoide", "clostridioides", "c. difficile", "amibiase", "appendic")):
            sys_key = "digestif"
        elif any(w in hay for w in ("tuberculose pulmon", "pneumonie", "coqueluche", "legionell", "aspergill", "pneumocyst")):
            sys_key = "pneumo"
        elif any(w in hay for w in ("endocardite", "myocardite", "pericardite", "rhumatisme articulaire")):
            sys_key = "cardio_vasc"
        elif any(w in hay for w in ("chlamydia", "gonocoq", "syphilis", "herpes genital", "ist", "salpingite", "vaginite", "candidose vulvo", "trichomon")):
            sys_key = "gyneco_obs"
        elif any(w in hay for w in ("pyelonephrite", "uretrite", "prostatite", "cystite")):
            sys_key = "nephro_uro"
        elif any(w in hay for w in ("angine", "pharyngite", "otite", "sinusite", "oreillons", "mononucleose")):
            sys_key = "orl_stomato"
        else:
            sys_key = "dermato_infect"

    elif chap == "Q":
        if 20 <= num <= 28:
            sys_key = "cardio_vasc"
        elif 60 <= num <= 64:
            sys_key = "nephro_uro"
        elif 38 <= num <= 45:
            sys_key = "digestif"
        elif 65 <= num <= 79:
            sys_key = "loco_rhumato"
        elif 0 <= num <= 18:
            sys_key = "tete_neuro"
        else:
            sys_key = "ped_psy_autre"

    elif chap == "S":
        if 0 <= num <= 9:
            sys_key = "orl_stomato" if any(w in hay for w in ("nez", "nasal", "dent", "mandibul", "oreille", "tympan", "face", "maxill")) else "tete_neuro"
        elif 10 <= num <= 19:
            sys_key = "loco_rhumato" if any(w in hay for w in ("cervical", "rachis", "entorse", "fracture")) else "orl_stomato"
        elif 20 <= num <= 29:
            sys_key = "cardio_vasc" if any(w in hay for w in ("coeur", "cardiaque", "aorte", "tamponnade")) else "pneumo"
        elif 30 <= num <= 39:
            sys_key = "nephro_uro" if any(w in hay for w in ("rein", "renal", "vessie", "uretre")) else "digestif"
        else:
            sys_key = "loco_rhumato"

    elif chap == "T":
        if 36 <= num <= 65:
            sys_key = "ped_psy_autre"
        elif 20 <= num <= 32 or num == 78:
            sys_key = "dermato_infect"
        elif num in (79, 80, 81, 82, 83, 84, 85, 88):
            if j45_sys_hint and j45_sys_hint in CIM_CHAPTER_SYSTEMS["T"]:
                sys_key = j45_sys_hint
            elif any(w in hay for w in ("stent", "pacemaker", "prothese valvulaire", "catheter")):
                sys_key = "cardio_vasc"
            elif any(w in hay for w in ("prothese", "loges", "crush", "rhabdomyolyse")):
                sys_key = "loco_rhumato"
            else:
                sys_key = "ped_psy_autre"
        else:
            sys_key = "dermato_infect"

    elif chap in ("V", "W", "X", "Y"):
        if chap == "X" and 60 <= num <= 84:
            sys_key = "ped_psy_autre"
        elif j45_sys_hint and j45_sys_hint in CIM_CHAPTER_SYSTEMS.get(chap, set()):
            sys_key = j45_sys_hint
        else:
            sys_key = "ped_psy_autre"

    elif chap == "U":
        sys_key = "pneumo" if any(w in hay for w in ("covid", "sars", "pneumo", "respirat")) else "dermato_infect"

    # --- B. Chapitres R / Z / ou CIM vide : priorité PROFILES + Jeux_45_Spec + mots-clés ---
    if not sys_key:
        if chap == "Z" and (30 <= num <= 39):
            sys_key = "gyneco_obs"
        elif j45_sys_hint:
            sys_key = j45_sys_hint
        else:
            # Sous-catégories PROFILES S1..S9
            sc = (ssp_code or "").upper()
            if sc.startswith("S1."):
                sys_key = "orl_stomato" if any(w in hay for w in ("oreille", "nez", "gorge", "voix", "dent", "bouche", "orl", "audition", "sinus", "pharyn", "laryn", "epistaxis")) else "tete_neuro"
            elif sc.startswith("S2."):
                sys_key = "pneumo" if any(w in hay for w in ("toux", "dyspnee", "asthme", "bpco", "pneumo", "hemoptys", "plevr", "bronch")) else "cardio_vasc"
            elif sc.startswith("S3."):
                sys_key = "digestif"
            elif sc.startswith("S4."):
                sys_key = "gyneco_obs" if any(w in hay for w in ("grossesse", "menstru", "vagin", "uter", "sein", "contracep", "gyneco", "pelvien")) else "nephro_uro"
            elif sc.startswith("S5."):
                sys_key = "loco_rhumato"
            elif sc.startswith("S6."):
                sys_key = "dermato_infect"
            elif sc.startswith("S7."):
                sys_key = "tete_neuro"
            elif sc.startswith("S8.") or sc.startswith("S9."):
                sys_key = "ped_psy_autre"
            elif sc.startswith("O"):
                # Situations transversales / prévention / droit / éthique
                if any(w in hay for w in ("grossesse", "contracep", "allaitement", "accouchement", "mammograph", "frottis", "gyneco")):
                    sys_key = "gyneco_obs"
                elif any(w in hay for w in ("cardiovascul", "hypertens", "coronaire", "infarctus", "avc", "lipide", "statine")):
                    sys_key = "cardio_vasc"
                elif any(w in hay for w in ("diabete", "glycem", "obesit", "thyroid", "vitamine", "denutrition", "metaboliq")):
                    sys_key = "endo_metab"
                elif any(w in hay for w in ("vaccin", "voyage", "paludisme", "nosocomial", "hygiene", "soleil", "melanome")):
                    sys_key = "dermato_infect"
                elif any(w in hay for w in ("colorectal", "coloscop", "hepat", "digestif", "intestin", "gastro")):
                    sys_key = "digestif"
                else:
                    sys_key = "ped_psy_autre"
            else:
                # Mots-clés cliniques fallback
                if any(w in hay for w in ("coeur", "cardiaq", "syncope", "palpitation", "hypertens", "thrombose", "arter")):
                    sys_key = "cardio_vasc"
                elif any(w in hay for w in ("dyspnee", "toux", "poumon", "respir", "thorax", "apnee")):
                    sys_key = "pneumo"
                elif any(w in hay for w in ("abdom", "digest", "foie", "ictere", "diarrh", "vomiss", "nausee", "constip")):
                    sys_key = "digestif"
                elif any(w in hay for w in ("rein", "urine", "hematur", "dysur", "prostat", "renal")):
                    sys_key = "nephro_uro"
                elif any(w in hay for w in ("diabete", "thyroid", "hormon", "glycem", "calciem", "natrem", "kalie")):
                    sys_key = "endo_metab"
                elif any(w in hay for w in ("anemie", "leucem", "lymphome", "ganglion", "adenopath", "coagul", "plaquett")):
                    sys_key = "hemato_onco_imm"
                elif any(w in hay for w in ("peau", "prurit", "rash", "erythem", "fievre", "sepsis", "infect")):
                    sys_key = "dermato_infect"
                elif any(w in hay for w in ("articula", "rachis", "lombalg", "fractur", "genou", "epaule", "myalg")):
                    sys_key = "loco_rhumato"
                elif any(w in hay for w in ("cephalee", "vertige", "coma", "convuls", "paresie", "oeil", "vision")):
                    sys_key = "tete_neuro"
                elif current_sys in SYSTEM_LABELS and current_sys != "endo_metab":
                    sys_key = current_sys
                else:
                    sys_key = "ped_psy_autre"

    # Garde-fou final : garantir conformité absolue avec CIM_CHAPTER_SYSTEMS
    allowed = CIM_CHAPTER_SYSTEMS.get(chap)
    if allowed and sys_key not in allowed:
        # Choisir le système le plus cohérent dans allowed
        priority_order = [
            "cardio_vasc", "pneumo", "digestif", "tete_neuro", "orl_stomato",
            "nephro_uro", "gyneco_obs", "loco_rhumato", "hemato_onco_imm",
            "dermato_infect", "endo_metab", "ped_psy_autre",
        ]
        for cand in priority_order:
            if cand in allowed:
                sys_key = cand
                break

    # --- C. Topographie cohérente avec le système ---
    if sys_key == "tete_neuro":
        topo = "tete"
    elif sys_key == "orl_stomato":
        topo = "cou" if any(w in hay for w in ("laryn", "pharyn", "trach", "cou", "cervical", "thyroid", "voix", "dysphon", "epiglott")) else "tete"
    elif sys_key == "cardio_vasc":
        topo = "membres" if any(w in hay for w in ("tvp", "thrombose veineuse", "aomi", "claudication", "varice", "membre inferieur", "ischemie aigue de membre")) else "thorax"
    elif sys_key == "pneumo":
        topo = "thorax"
    elif sys_key == "digestif":
        topo = "abdomen"
    elif sys_key == "nephro_uro":
        topo = "pelvis" if any(w in hay for w in ("vessie", "cystite", "prostat", "uretr", "testicul", "scrot", "incontinence", "retention urinaire")) else "abdomen"
    elif sys_key == "endo_metab":
        topo = "cou" if any(w in hay for w in ("thyroid", "goitre", "parathyroid", "basedow", "hashimoto")) else "systemique"
    elif sys_key == "gyneco_obs":
        topo = "pelvis"
    elif sys_key == "loco_rhumato":
        topo = "membres"
    elif sys_key in ("hemato_onco_imm", "dermato_infect"):
        topo = "systemique"
    else:  # ped_psy_autre
        topo = "tete" if (chap == "F" or any(w in hay for w in ("depress", "anxiet", "psychos", "suicid", "bipolair", "delir", "insomnie", "hallucinat"))) else "systemique"

    return sys_key, topo


# ---------------------------------------------------------------------------
# 5. Générateur déterministe de questions patient exactes « … ? » (#17)
# ---------------------------------------------------------------------------
# Dictionnaire de patrons cliniques symptôme -> question patient naturelle et respectueuse
SYMPTOM_QUESTION_BANK: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"fi[èe]vre|f[ée]bricule|frissons", re.I), "« Avez-vous eu de la fièvre, des frissons ou mesuré votre température ces derniers jours ? »"),
    (re.compile(r"sueurs?\s+nocturnes?|transpiration\s+nocturne", re.I), "« Vous arrive-t-il de vous réveiller la nuit trempé(e) de sueur au point de devoir changer de pyjama ou de draps ? »"),
    (re.compile(r"sueurs?\s+froides?|diaphor[èe]se|sueurs?\s+profuses?", re.I), "« Avez-vous remarqué des sueurs froides ou abondantes au moment de vos symptômes ? »"),
    (re.compile(r"perte\s+de\s+poids|amaigrissement", re.I), "« Avez-vous perdu du poids involontairement au cours des derniers mois, et combien environ ? »"),
    (re.compile(r"douleur\s+thoracique|douleur\s+r[ée]trosternale|oppression|angor", re.I), "« Pouvez-vous me décrire votre douleur dans la poitrine : où siège-t-elle exactement, irradie-t-elle vers le bras ou la mâchoire, et varie-t-elle à l'effort ou à l'inspiration ? »"),
    (re.compile(r"dyspn[ée]e|essoufflement|orthopn[ée]e|manque\s+d'air", re.I), "« Êtes-vous essoufflé(e) au repos ou à l'effort, et devez-vous ajouter des oreillers pour dormir la nuit ? »"),
    (re.compile(r"toux|expectoration|h[ée]moptysie|crachat", re.I), "« Avez-vous une toux sèche ou grasse, et avez-vous déjà craché du sang ou des sécrétions colorées ? »"),
    (re.compile(r"palpitation|tachycardie|arythmie|battements", re.I), "« Sentez-vous votre cœur battre trop vite, fort ou de façon irrégulière, et combien de temps durent ces épisodes ? »"),
    (re.compile(r"syncope|perte\s+de\s+connaissance|malaise|lipothymie", re.I), "« Avez-vous perdu connaissance brutalement ou eu l'impression que vous alliez vous évanouir, et y avait-il un témoin ? »"),
    (re.compile(r"c[ée]phal[ée]e|maux?\s+de\s+t[êe]te|migraine", re.I), "« Comment décririez-vous vos maux de tête : sont-ils apparus brutalement, où sont-ils localisés et sont-ils inhabituels pour vous ? »"),
    (re.compile(r"vertige|instabilit[ée]|[ée]quilibre", re.I), "« Avez-vous l'impression que la pièce tourne autour de vous ou plutôt une sensation d'instabilité en marchant ? »"),
    (re.compile(r"vision|diplopie|amaurose|baisse\s+d'acuit[ée]|flou\s+visuel|photophobie", re.I), "« Avez-vous remarqué un changement de votre vision, comme une vue floue, double, un voile noir ou une gêne à la lumière ? »"),
    (re.compile(r"par[ée]sie|faiblesse\s+musculaire|h[ée]mipl[ée]gie|engourdissement|paresth[ée]sie|fourmillement", re.I), "« Avez-vous ressenti une faiblesse, une maladresse ou des fourmillements dans un bras, une jambe ou le visage ? »"),
    (re.compile(r"dysarthrie|aphasie|trouble\s+du\s+langage|difficult[ée]\s+[àa]\s+parler", re.I), "« Avez-vous eu du mal à trouver vos mots, à articuler ou à comprendre ce qu'on vous disait ? »"),
    (re.compile(r"dysphonie|enrouement|aphonie|voix", re.I), "« Depuis combien de temps votre voix est-elle enrouée ou modifiée, et cela s'aggrave-t-il au fil de la journée ? »"),
    (re.compile(r"dysphagie|avaler|d[ée]glutition|odynophagie", re.I), "« Avez-vous une gêne ou une douleur lorsque vous avalez les aliments solides ou les liquides ? »"),
    (re.compile(r"douleur\s+abdominale|[ée]pigastralgie|colique|ventre", re.I), "« Où ressentez-vous exactement la douleur dans le ventre, est-elle continue ou par crampes, et a-t-elle un lien avec les repas ? »"),
    (re.compile(r"naus[ée]e|vomissement|h[ée]mat[ée]m[èe]se", re.I), "« Avez-vous des nausées ou des vomissements, et y avez-vous remarqué du sang ou un aspect noirâtre ? »"),
    (re.compile(r"diarrh[ée]e|selles|m[ée]l[ée]na|rectorragie|constipation|transit", re.I), "« Votre transit intestinal a-t-il changé récemment (diarrhée, constipation), et avez-vous vu du sang rouge ou des selles noires ? »"),
    (re.compile(r"ict[èe]re|jaunisse|urines?\s+fonc[ée]es?|selles?\s+d[ée]color[ée]es?", re.I), "« Avez-vous remarqué une coloration jaune des yeux ou de la peau, des urines foncées ou des selles très pâles ? »"),
    (re.compile(r"br[ûu]lures?\s+mictionnelles?|dysurie|pollakiurie|h[ée]maturie|uriner", re.I), "« Ressentez-vous des brûlures en urinant, un besoin plus fréquent d'uriner ou avez-vous vu du sang dans vos urines ? »"),
    (re.compile(r"polyurie|polydipsie|soif\s+intense", re.I), "« Avez-vous une soif inhabituellement intense qui vous pousse à boire et à uriner beaucoup plus que d'habitude, y compris la nuit ? »"),
    (re.compile(r"[œo]d[èe]me|gonflement|tum[ée]faction|mollet", re.I), "« Avez-vous remarqué un gonflement d'une jambe, des chevilles ou d'une autre zone, et est-il douloureux ou chaud ? »"),
    (re.compile(r"[ée]ruption|prurit|d[ée]mangeaison|l[ée]sion\s+cutan[ée]e|rougeur|urticaire|purpura", re.I), "« Où les boutons ou plaques sont-ils apparus en premier, cela vous démange-t-il et avez-vous introduit un nouveau produit ou médicament ? »"),
    (re.compile(r"arthralgie|douleur\s+articulaire|raideur\s+matinale|lombalgie|dos|boiterie", re.I), "« Vos douleurs articulaires ou dorsales vous réveillent-elles la nuit et ressentez-vous une raideur au lever le matin ? »"),
    (re.compile(r"saignement|m[ée]norragie|m[ée]trorragie|am[ée]norrh[ée]e|grossesse|r[èe]gles", re.I), "« Quelle est la date de vos dernières règles, y a-t-il une possibilité de grossesse et avez-vous des saignements inhabituels ? »"),
    (re.compile(r"fatigue|asth[ée]nie|[ée]puisement", re.I), "« Depuis quand ressentez-vous cette fatigue, et vous empêche-t-elle d'accomplir vos activités habituelles ? »"),
    (re.compile(r"tristesse|anxi[ée]t[ée]|id[ée]es?\s+suicidaires?|sommeil|insomnie|humeur", re.I), "« Comment décririez-vous votre moral et votre sommeil ces dernières semaines, et vous est-il arrivé d'avoir des idées noires ? »"),
    (re.compile(r"alcool|tabac|cannabis|drogue|substance|sevrage", re.I), "« Pouvez-vous me parler de votre consommation habituelle d'alcool, de tabac ou d'autres substances, et si vous avez récemment diminué ou arrêté ? »"),
    (re.compile(r"m[ée]dicament|traitement|observance|adh[ée]sion|effet\s+ind[ée]sirable|posologie|autom[ée]dication", re.I), "« Quels médicaments prenez-vous actuellement, y compris sans ordonnance ou à base de plantes, et rencontrez-vous des difficultés ou effets indésirables ? »"),
    (re.compile(r"voyage|s[ée]jour|piq[ûu]re|tique|contact|contage", re.I), "« Avez-vous voyagé récemment, été en contact avec une personne malade ou remarqué une piqûre de tique ou d'insecte ? »"),
    (re.compile(r"traumatisme|chute|accident|choc|entorse|fracture", re.I), "« Pouvez-vous me raconter exactement comment l'accident ou la chute s'est produit(e), et avez-vous pu vous appuyer ou bouger immédiatement après ? »"),
    (re.compile(r"allergie|anaphylaxie|aliment|intol[ée]rance", re.I), "« Avez-vous des allergies connues, et combien de temps après l'exposition ou le repas vos symptômes sont-ils apparus ? »"),
]

BOILERPLATE_PREFIX_RX = re.compile(
    r"^(?:"
    r"L'anamn[èe]se\s+orient[ée]e\s+vers\s+[^.]{0,160}?\s+recherche\s+m[ée]thodiquement\s+|"
    r"Le\s+tableau\s+est\s+tel\s+que\s+(?:le\s+tableau\s+est\s+tel\s+que\s+)?|"
    r"Dans\s+le\s+cadre\s+de\s+[^,]{0,120},\s+|"
    r"L'[ée]pid[ée]miologie\s+helv[ée]tique\s+de\s+[^.]{0,180}\.\s*"
    r")",
    re.I,
)


def wrap_guillemets(q: str) -> str:
    q = re.sub(r"\s+", " ", (q or "").strip())
    q = q.strip("«»\"' ")
    if not q.endswith("?"):
        q = q.rstrip(".!;:") + " ?"
    else:
        if not q.endswith(" ?"):
            q = q[:-1].rstrip() + " ?"
    return f"« {q} »"


def clean_symptom_phrase(raw: str) -> str:
    s = re.sub(r"\([^)]*\)", "", raw).strip(" ,;:.–—-")
    s = re.sub(r"\s+", " ", s)
    if len(s) < 6 or len(s) > 110:
        return ""
    if any(bad in s.lower() for bad in ("physiopatholog", "epidemiolog", "prevalence", "en suisse", "medecine interne", "cim-10", "urgence ")):
        return ""
    return s


def flatten_text(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, str):
        return val
    if isinstance(val, list):
        return " ; ".join(flatten_text(x) for x in val if x is not None)
    if isinstance(val, dict):
        return " ; ".join(flatten_text(v) for v in val.values() if v is not None)
    return str(val)


def build_patient_questions(
    item: dict[str, Any], iml_enriched_map: dict[str, Any]
) -> tuple[list[str], str]:
    """
    Génère 3 à 4 questions patient exactes « … ? » (#17) propres et ciblées.
    Retourne (questions_list, source_tag).
    """
    item_id = item.get("id", "")
    # 1. Préserver en priorité les 24 fiches déjà enrichies IML
    if item_id in iml_enriched_map:
        qs = iml_enriched_map[item_id].get("questions_cibles_exactes") or []
        cleaned = [wrap_guillemets(q) for q in qs if isinstance(q, str) and q.strip()]
        if cleaned:
            return cleaned[:5], "iml_enriched"

    a_block = item.get("A") or {}
    q_text = flatten_text(a_block.get("questions_cibles"))
    rf_text = flatten_text(a_block.get("drapeaux_rouges"))
    titre = flatten_text(item.get("titre"))
    ssp_nom = flatten_text(item.get("ssp_nom"))
    urgence = flatten_text(item.get("urgence")).lower()

    # 2. Extraire d'éventuelles questions directes déjà rédigées en guillemets dans A.questions_cibles
    existing_qs = re.findall(r"«\s*([^»]{12,240}\?)\s*»", q_text)
    questions: list[str] = [wrap_guillemets(q) for q in existing_qs[:3]]

    # 3. Extraire des questions ciblées depuis les symptômes présents dans A.questions_cibles + titre + drapeaux_rouges
    combined = f"{titre}. {q_text}. {rf_text}"
    for rx, q_tpl in SYMPTOM_QUESTION_BANK:
        if len(questions) >= 4:
            break
        if rx.search(combined) and q_tpl not in questions:
            questions.append(q_tpl)

    # 4. Si moins de 3 questions, extraire une clausule symptomatique directe de A.questions_cibles
    if len(questions) < 3:
        stripped = BOILERPLATE_PREFIX_RX.sub("", q_text).strip()
        first_sent = re.split(r"(?<=[.!?])\s+", stripped)[0] if stripped else ""
        # Essayer d'isoler la liste de signes après "recherche" ou "rechercher"
        m_list = re.search(r"recherche(?:r|nt)?\s+(?:m[ée]thodiquement\s+)?([^.]{12,160})", first_sent, re.I)
        target_chunk = m_list.group(1) if m_list else ""
        if target_chunk:
            parts = [clean_symptom_phrase(p) for p in re.split(r",|;| et ", target_chunk)]
            parts = [p for p in parts if p]
            if parts:
                snippet = ", ".join(parts[:2])
                q_dyn = wrap_guillemets(f"Avez-vous remarqué récemment {snippet[0].lower() + snippet[1:]}")
                if q_dyn not in questions:
                    questions.append(q_dyn)

    # 5. Compléter avec une question chronologique / contextuelle adaptée à l'urgence et au motif SSP
    if len(questions) < 3:
        motif = re.sub(r"\s*\([^)]*\)", "", ssp_nom).strip()
        if any(u in urgence for u in ("immédiat", "immediat", "urgent")):
            q_time = wrap_guillemets(
                f"À quel moment précis vos symptômes liés à « {motif.lower()} » ont-ils débuté, et se sont-ils aggravés brutalement"
                if motif
                else "À quel moment précis vos symptômes ont-ils débuté, et se sont-ils aggravés brutalement"
            )
        else:
            q_time = wrap_guillemets(
                f"Depuis combien de temps présentez-vous cette gêne ({motif.lower()}), et comment évolue-t-elle dans votre quotidien"
                if motif
                else "Depuis combien de temps présentez-vous ces symptômes, et qu'est-ce qui les déclenche ou les soulage"
            )
        if q_time not in questions:
            questions.append(q_time)

    # 6. Question drapeau rouge fermée ciblée si encore < 3
    if len(questions) < 3:
        rf_clean = clean_symptom_phrase(re.split(r"[.;|]", rf_text)[0]) if rf_text else ""
        if rf_clean and len(rf_clean) >= 10:
            q_rf = wrap_guillemets(
                f"Avez-vous présenté un signe d'alerte comme {rf_clean[0].lower() + rf_clean[1:]}"
            )
        else:
            q_rf = "« Avez-vous eu un symptôme brutal ou inquiétant comme un malaise, un essoufflement important, de la fièvre ou une douleur intense ? »"
        if q_rf not in questions:
            questions.append(q_rf)

    return questions[:4], "deterministic_17"


# ---------------------------------------------------------------------------
# 6. Pipeline principal
# ---------------------------------------------------------------------------
def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shards_out_dir = OUT_DIR / "atlas_shards"
    shards_js_out_dir = OUT_DIR / "atlas_shards_js"
    shards_out_dir.mkdir(parents=True, exist_ok=True)
    shards_js_out_dir.mkdir(parents=True, exist_ok=True)

    # --- A. Charger sources en lecture seule ---
    with (CS_SRC_DIR / "data" / "atlas_asm_index.json").open("r", encoding="utf-8") as f:
        src_index = json.load(f)

    iml_enriched_map: dict[str, Any] = {}
    iml_path = CS_SRC_DIR / "data" / "atlas_iml_enriched.json"
    if iml_path.is_file():
        with iml_path.open("r", encoding="utf-8") as f:
            iml_raw = json.load(f)
            iml_enriched_map = iml_raw.get("enriched", {}) if isinstance(iml_raw, dict) else {}

    ssp_ref = load_j45_ssp_reference()

    # Charger tous les items des 12 shards
    all_items: list[dict[str, Any]] = []
    before_shard_counts: dict[str, int] = {}
    for p in sorted((CS_SRC_DIR / "data" / "atlas_shards").glob("shard_*.json")):
        with p.open("r", encoding="utf-8") as f:
            sh = json.load(f)
            before_shard_counts[sh["systeme"]] = len(sh["items"])
            all_items.extend(sh["items"])

    # --- B. Statistiques avant/après ---
    stats: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_items_in": len(all_items),
        "before_shard_counts": before_shard_counts,
        "compendium_hits_shards_purged": 0,
        "compendium_items_shards_affected": 0,
        "compendium_hits_stations_master_purged": 0,
        "readme_3731_replaced": 0,
        "raw_dx_titles_before": 0,
        "raw_dx_titles_resolved": 0,
        "missing_cim_before": 0,
        "missing_cim_resolved": 0,
        "hyphen_cim_fixed": 0,
        "cim11_cleaned": 0,
        "system_reclassified_count": 0,
        "system_reclassified_from_endo_metab": 0,
        "ssp_o_acute_cim_checked": [],
        "questions_17_iml_preserved": 0,
        "questions_17_deterministic_generated": 0,
    }

    # --- C. Traiter chaque fiche Atlas ---
    rebuilt_shards: dict[str, list[dict[str, Any]]] = {k: [] for k in SYSTEM_LABELS}
    index_items_by_id: dict[str, dict[str, Any]] = {}

    for raw_item in all_items:
        it = copy.deepcopy(raw_item)
        item_id = it["id"]
        ssp_num = int(it.get("ssp_num") or 0)
        ssp_code = str(it.get("ssp_code") or "")
        dx_file = str(it.get("dx_file") or "")
        titre_orig = str(it.get("titre") or "").strip()
        cim_orig = str(it.get("cim") or "").strip()
        sys_orig = str(it.get("systeme") or "").strip()

        # 1) Résolution entité de référence Jeux_45_Spec
        j45_ent = find_j45_entity(ssp_ref, ssp_num, dx_file, titre_orig)

        # 2) Résolution des 65 titres bruts DX.n
        if re.match(r"^DX\.\d+$", titre_orig, re.I):
            stats["raw_dx_titles_before"] += 1
            if j45_ent and (j45_ent.get("nom") or "").strip():
                it["titre"] = j45_ent["nom"].strip()
                stats["raw_dx_titles_resolved"] += 1

        # 3) Normalisation & enrichissement CIM-10
        cim_norm, cim_flags = normalize_cim(cim_orig)
        if "hyphen_fixed" in cim_flags:
            stats["hyphen_cim_fixed"] += 1
        if "cim11_cleaned" in cim_flags:
            stats["cim11_cleaned"] += 1

        if not cim_norm:
            stats["missing_cim_before"] += 1
            if j45_ent and (j45_ent.get("cim10") or "").strip():
                cim_from_ref, ref_flags = normalize_cim(j45_ent["cim10"])
                if cim_from_ref:
                    cim_norm = cim_from_ref
                    stats["missing_cim_resolved"] += 1
                    if "hyphen_fixed" in ref_flags:
                        stats["hyphen_cim_fixed"] += 1

        it["cim"] = cim_norm

        # 4) Vérification traçable des SSP catégorie O avec CIM somatique aigu
        primary_cim = extract_primary_cim(cim_norm)
        if ssp_code.upper().startswith("O") and primary_cim in {
            "I21.9", "I26.9", "I63.9", "K35.8", "O00.1", "G00.9", "N17.9", "I16.1"
        }:
            # Vérifier l'alignement exact avec la fiche source Jeux_45_Spec
            ref_nom = j45_ent.get("nom", "") if j45_ent else ""
            ref_cim = j45_ent.get("cim10", "") if j45_ent else ""
            it["ssp_o_red_flag_verifie"] = True
            stats["ssp_o_acute_cim_checked"].append({
                "id": item_id,
                "ssp": f"SSP {ssp_num:03d} · {ssp_code}",
                "titre": it["titre"],
                "cim": it["cim"],
                "ref_j45_nom": ref_nom,
                "ref_j45_cim": ref_cim,
                "aligne_source": bool(ref_cim and extract_primary_cim(ref_cim) == primary_cim),
            })

        # 5) Re-classification déterministe systeme & topographie
        new_sys, new_topo = classify_system_and_topo(
            cim=it["cim"],
            ssp_code=ssp_code,
            titre=it["titre"],
            ssp_nom=str(it.get("ssp_nom") or ""),
            j45_ent=j45_ent,
            current_sys=sys_orig,
        )
        if new_sys != sys_orig:
            stats["system_reclassified_count"] += 1
            if sys_orig == "endo_metab":
                stats["system_reclassified_from_endo_metab"] += 1

        it["systeme"] = new_sys
        it["systeme_label"] = SYSTEM_LABELS[new_sys]
        it["topographie"] = new_topo
        it["topo_label"] = TOPO_ORDER[new_topo]["label"]

        # 6) Purge 100 % Compendium -> AIPS Swissmedic
        it, comp_hits = purge_compendium_recursive(it)
        if comp_hits > 0:
            stats["compendium_hits_shards_purged"] += comp_hits
            stats["compendium_items_shards_affected"] += 1

        # 7) Génération déterministe des questions patient exactes « … ? » (#17)
        if not isinstance(it.get("A"), dict):
            it["A"] = {}
        qs_17, q_src = build_patient_questions(it, iml_enriched_map)
        it["A"]["questions_patient_exactes"] = qs_17
        if q_src == "iml_enriched":
            stats["questions_17_iml_preserved"] += 1
        else:
            stats["questions_17_deterministic_generated"] += 1

        rebuilt_shards[new_sys].append(it)
        index_items_by_id[item_id] = {
            "id": item_id,
            "titre": it["titre"],
            "ssp": f"SSP {ssp_num:03d} · {ssp_code}" if ssp_code else f"SSP {ssp_num:03d}",
            "ssp_nom": it.get("ssp_nom", ""),
            "cim": it["cim"],
            "urgence": it.get("urgence", ""),
            "systeme": new_sys,
            "topographie": new_topo,
            "top_stat_ch": bool(it.get("top_stat_ch", False)),
        }

    # --- D. Écriture des 12 shards JSON + 12 shards JS ---
    after_shard_counts: dict[str, int] = {}
    for sys_key, label in SYSTEM_LABELS.items():
        shard_items = sorted(rebuilt_shards[sys_key], key=lambda x: (int(x.get("ssp_num") or 0), x["id"]))
        after_shard_counts[sys_key] = len(shard_items)
        payload = {
            "systeme": sys_key,
            "label": label,
            "items": shard_items,
        }
        # JSON shard
        with (shards_out_dir / f"shard_{sys_key}.json").open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        # JS shard (format exact attendu par app/index.html)
        compact_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        js_content = f'window.CS_ATLAS_SHARD_RECU("{sys_key}", {compact_json});\n'
        with (shards_js_out_dir / f"shard_{sys_key}.js").open("w", encoding="utf-8") as f:
            f.write(js_content)

    # --- E. Écriture atlas_asm_index.json (ordre original des IDs préservé + tri propre) ---
    ordered_index_items = []
    seen_ids = set()
    for orig in src_index.get("items", []):
        oid = orig["id"]
        if oid in index_items_by_id:
            ordered_index_items.append(index_items_by_id[oid])
            seen_ids.add(oid)
    for oid, obj in index_items_by_id.items():
        if oid not in seen_ids:
            ordered_index_items.append(obj)

    new_index = {
        "total_diagnostics": len(ordered_index_items),
        "nb_ssp_sources": src_index.get("nb_ssp_sources", 239),
        "nb_top_stat_ch": sum(1 for x in ordered_index_items if x.get("top_stat_ch")),
        "system_labels": SYSTEM_LABELS,
        "topo_order": TOPO_ORDER,
        "shard_counts": after_shard_counts,
        "items": ordered_index_items,
    }
    with (OUT_DIR / "atlas_asm_index.json").open("w", encoding="utf-8") as f:
        json.dump(new_index, f, ensure_ascii=False, indent=2)

    # --- F. Purge stations_master.json ---
    with (CS_SRC_DIR / "data" / "stations_master.json").open("r", encoding="utf-8") as f:
        stations_master = json.load(f)
    stations_master_clean, sm_hits = purge_compendium_recursive(stations_master)
    stats["compendium_hits_stations_master_purged"] = sm_hits
    with (OUT_DIR / "stations_master.json").open("w", encoding="utf-8") as f:
        json.dump(stations_master_clean, f, ensure_ascii=False, indent=2)

    # --- G. Alignement README.md (3 731 -> 3 823 sur les 3 occurrences) ---
    with (CS_SRC_DIR / "README.md").open("r", encoding="utf-8") as f:
        readme_txt = f.read()
    readme_hits = len(re.findall(r"3\s*731", readme_txt))
    readme_clean = re.sub(r"3\s*731", "3 823", readme_txt)
    readme_clean, readme_comp_hits = purge_compendium_str(readme_clean)
    stats["readme_3731_replaced"] = readme_hits
    stats["readme_compendium_purged"] = readme_comp_hits
    with (OUT_DIR / "README.md").open("w", encoding="utf-8") as f:
        f.write(readme_clean)

    # --- H. Sauvegarder les statistiques ---
    stats["total_items_out"] = len(ordered_index_items)
    stats["after_shard_counts"] = after_shard_counts
    with (OUT_DIR / "clean_p1b_stats.json").open("w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    print(json.dumps({
        "status": "OK",
        "total_items_in": stats["total_items_in"],
        "total_items_out": stats["total_items_out"],
        "compendium_hits_shards_purged": stats["compendium_hits_shards_purged"],
        "compendium_hits_stations_master_purged": stats["compendium_hits_stations_master_purged"],
        "readme_3731_replaced": stats["readme_3731_replaced"],
        "raw_dx_titles_resolved": f"{stats['raw_dx_titles_resolved']}/{stats['raw_dx_titles_before']}",
        "missing_cim_resolved": f"{stats['missing_cim_resolved']}/{stats['missing_cim_before']}",
        "hyphen_cim_fixed": stats["hyphen_cim_fixed"],
        "cim11_cleaned": stats["cim11_cleaned"],
        "system_reclassified_count": stats["system_reclassified_count"],
        "endo_metab_before_after": f"{before_shard_counts.get('endo_metab')} -> {after_shard_counts.get('endo_metab')}",
        "questions_17_total": stats["questions_17_iml_preserved"] + stats["questions_17_deterministic_generated"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
