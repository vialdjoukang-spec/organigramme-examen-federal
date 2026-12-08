#!/usr/bin/env python3
"""
generer_fenetres_enrichies_248.py — Chantier 2 (EFMH Suisse)
Génère les 248 shards cliniques enrichis (#17–#20, schéma efmh-fenetres-ssp-v2)
dans reseau/cours/fenetres_ssp/<CODE>.json couvrant les 4 223 fiches (Phase_A + DX.n)
des 248 SSP (G, S, F, O).

VERROUS BLOQUANTS :
  1. ZERO-QCM-PEEK : interdiction absolue d'accéder à tout chemin contenant 'qcm'
     ou 'pratique'. Tout JSON chargé exécute immédiatement :
     d.pop("vignettes_qcm", None); d.pop("qcm", None); d.pop("items", None)
  2. LECTURE SEULE STRICTE sur 1_Master_EFMH_Situations_Starting_Point.
  3. ÉCRITURE EXCLUSIVE dans reseau/cours/fenetres_ssp/<CODE>.json (JSON compact).
"""

from __future__ import annotations

import collections
import concurrent.futures
import glob
import json
import os
import pathlib
import re
import sys
import time
import unicodedata
from typing import Any, Dict, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# CHEMINS & GARDE-FOU ZERO-QCM-PEEK
# ---------------------------------------------------------------------------
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
WORKTREE_ROOT = SCRIPT_DIR.parent.parent  # _worktree_frontend_optimo
MASTER_SSP_ROOT = pathlib.Path(
    r"c:\Users\viald\OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point"
)

SYNDROMES_BIO_PATH = (
    WORKTREE_ROOT
    / "Plateforme_Lecture_Révision"
    / "04_Paraclinique"
    / "p3_explorations_syndromes"
    / "syndromes_biologiques_suisses.json"
)
EXPLORATIONS_175_PATH = (
    WORKTREE_ROOT
    / "Plateforme_Lecture_Révision"
    / "04_Paraclinique"
    / "p3_explorations_syndromes"
    / "index_fenetres_175_explorations.json"
)
LECONS_TRANSVERSALES_DIR = (
    WORKTREE_ROOT
    / "Plateforme_Lecture_Révision"
    / "05_Sciences_transversales"
    / "p6_transversal_228"
    / "sorties_p6"
    / "lecons"
)
IMAGERIE_INDEX_PATH = SCRIPT_DIR / "imagerie_ssp_index.json"
OUTPUT_DIR = SCRIPT_DIR / "fenetres_ssp"

FORBIDDEN_PATH_TOKENS = ("qcm", "pratique")


def assert_non_qcm_path(path: pathlib.Path | str) -> None:
    low = str(path).lower().replace("\\", "/")
    for tok in FORBIDDEN_PATH_TOKENS:
        if tok in low:
            raise RuntimeError(f"ZERO-QCM-PEEK VIOLATION: chemin interdit détecté: {path}")


def safe_load_json(path: pathlib.Path | str) -> Any:
    assert_non_qcm_path(path)
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    if isinstance(d, dict):
        d.pop("vignettes_qcm", None)
        d.pop("qcm", None)
        d.pop("items", None)
    return d


# ---------------------------------------------------------------------------
# NORMALISATION TEXTUELLE & UTILITAIRES
# ---------------------------------------------------------------------------
STOPWORDS_FR = {
    "de", "du", "des", "la", "le", "les", "un", "une", "et", "ou", "en", "au", "aux",
    "par", "pour", "avec", "sans", "dans", "sur", "chez", "sous", "entre", "vers",
    "est", "sont", "etre", "avoir", "qui", "que", "quoi", "dont", "plus", "moins",
    "tres", "tout", "tous", "toute", "toutes", "autre", "autres", "comme", "ainsi",
    "lors", "apres", "avant", "selon", "mais", "donc", "car", "ni", "si", "se", "sa",
    "son", "ses", "leur", "leurs", "ce", "cet", "cette", "ces", "a", "d", "l", "n",
    "s", "c", "j", "m", "t", "y", "ne", "pas", "non", "oui", "cas", "type", "forme",
    "prise", "charge", "suisse", "examen", "clinique", "patient", "patiente", "syndrome",
    "maladie", "trouble", "douleur", "aigue", "aigu", "chronique", "bilan", "diagnostic",
}


def strip_accents(text: str) -> str:
    s = unicodedata.normalize("NFD", str(text or ""))
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")


def norm_text(text: str) -> str:
    s = strip_accents(text).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def tokenize(text: str) -> Set[str]:
    toks = norm_text(text).split()
    return {t for t in toks if len(t) >= 3 and t not in STOPWORDS_FR}


def clean_str(val: Any, max_len: int = 380) -> str:
    if val is None:
        return ""
    if isinstance(val, list):
        s = " ; ".join(clean_str(x, max_len) for x in val if x)
    elif isinstance(val, dict):
        s = " — ".join(f"{k}: {clean_str(v, 140)}" for k, v in val.items() if v)
    else:
        s = str(val)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        cut = s[: max_len - 1].rsplit(" ", 1)[0]
        return (cut if len(cut) > max_len // 2 else s[: max_len - 1]) + "…"
    return s


def first_sentences(text: str, n: int = 2, max_len: int = 320) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if not s:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", s)
    joined = " ".join(parts[:n]).strip()
    return clean_str(joined, max_len)


def split_sentences(text: str) -> List[str]:
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if not s:
        return []
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", s) if len(p.strip()) >= 12]


def extract_canonical_code(dir_path: pathlib.Path) -> str:
    parent = dir_path.parent.name
    m = re.search(r"SSP_([GSFO]\d+(?:[._-]\d+)?)", parent, re.IGNORECASE)
    if m:
        return m.group(1).upper().replace("-", ".").replace("_", ".")
    return parent


def is_svg_url(url: str) -> bool:
    u = str(url or "").lower().strip()
    return ".svg" in u or u.startswith("data:image/svg")


# ---------------------------------------------------------------------------
# CLASSIFICATION DES DOMAINES CLINIQUES (CIM-10 + MOTS-CLÉS)
# ---------------------------------------------------------------------------
DOMAIN_KEYWORDS: Dict[str, List[str]] = {
    "cardio": [
        "cardiaque", "coronarien", "infarctus", "angor", "arythmie", "fibrillation",
        "tachycardie", "bradycardie", "syncope", "hypertension", "insuffisance cardiaque",
        "valvulopathie", "endocardite", "pericardite", "myocardite", "aorte", "dissection",
        "thrombose", "embolie pulmonaire", "arteriopathie", "ischemique", "ecg", "troponine",
    ],
    "pneumo": [
        "pulmonaire", "pneumonie", "asthme", "bpco", "dyspnee", "toux", "hemoptysie",
        "pneumothorax", "epanchement pleural", "pleuresie", "bronchite", "bronchiolite",
        "sarcoidose", "fibrose", "apnee", "sommeil", "hypoxemie", "spirometrie", "efr",
    ],
    "neuro": [
        "neurologique", "avc", "ait", "epilepsie", "convulsion", "cephalee", "migraine",
        "meningite", "encephalite", "parkinson", "alzheimer", "demence", "sclerose en plaques",
        "neuropathie", "guillain", "myasthenie", "vertige", "ataxie", "paralysie", "coma",
        "confusion", "delirium", "lcr", "ponction lombaire", "eeg", "enmg", "hemorragie meningee",
    ],
    "gastro": [
        "abdominal", "gastrique", "ulcere", "reflux", "rgo", "oesophage", "hepatite",
        "cirrhose", "ascite", "ictere", "pancreatite", "cholecystite", "angiocholite",
        "appendicite", "diverticulite", "occlusion", "diarrhee", "constipation", "crohn",
        "colite", "celiaque", "hemorragie digestive", "melena", "hematemese", "rectorragie",
    ],
    "nephro_uro": [
        "renal", "rein", "nephropathie", "glomerulonephrite", "insuffisance renale",
        "creatinine", "proteinurie", "hematurie", "pyelonephrite", "cystite", "lithiase",
        "colique nephretique", "prostate", "testicule", "torsion", "retention urinaire",
        "incontinence", "hyponatremie", "hyperkaliemie", "acidose", "alcalose",
    ],
    "hemato_onco": [
        "anemie", "thrombopenie", "neutropenie", "leucemie", "lymphome", "myelome",
        "coagulation", "civd", "hemophilie", "purpura", "adenopathie", "splenomegalie",
        "cancer", "carcinome", "tumeur", "metastase", "melanome", "sarcome", "neoplasie",
        "chimiotherapie", "aplasie", "neutropenie febrile", "frottis", "moelle",
    ],
    "infectio": [
        "infection", "sepsis", "choc septique", "fievre", "bacteriemie", "vih", "sida",
        "tuberculose", "paludisme", "malaria", "lyme", "borreliose", "syphilis", "ist",
        "herpes", "zona", "grippe", "covid", "endocardite", "meningite", "cellulite",
        "erysipele", "fasciite", "abces", "vaccination", "antibiotique",
    ],
    "endo_metab": [
        "diabete", "acidocetose", "hypoglycemie", "thyroide", "hyperthyroidie",
        "hypothyroidie", "basedow", "cushing", "addison", "surrenale", "pheochromocytome",
        "hypophyse", "hypercalcemie", "hypocalcemie", "osteoporose", "goutte",
        "dyslipidemie", "obesite", "denutrition", "vitamin", "ferritine",
    ],
    "rhumato_ortho": [
        "arthrite", "polyarthrite", "spondyloarthrite", "arthrose", "lombalgie",
        "sciatique", "rachis", "fracture", "entorse", "luxation", "tendinite", "epaule",
        "genou", "hanche", "cheville", "poignet", "goutte", "chondrocalcinose", "lupus",
        "vascularite", "myosite", "sclerodermie", "fibromyalgie", "synovial",
    ],
    "dermato": [
        "peau", "cutane", "eruption", "exantheme", "prurit", "urticaire", "eczema",
        "psoriasis", "melanome", "carcinome basocellulaire", "ulcere veineux", "escarre",
        "bulle", "pemphigoide", "lyell", "stevens", "dress", "alopecie", "ongle",
        "acne", "rosacee", "gale", "mycose", "teigne", "erytheme", "purpura",
    ],
    "psy": [
        "depression", "suicidaire", "suicide", "anxiete", "panique", "psychose",
        "schizophrenie", "bipolaire", "manie", "addiction", "alcool", "sevrage",
        "opioides", "anorexie", "boulimie", "insomnie", "stress post traumatique",
        "somatoforme", "personnalite", "pafa", "plafa",
    ],
    "obgyn": [
        "grossesse", "enceinte", "obstetrique", "accouchement", "post partum",
        "preeclampsie", "eclampsie", "geu", "ectopique", "metrorragie", "amenorrhee",
        "dysmenorrhee", "endometriose", "ovaire", "uterus", "col uterin", "sein",
        "mammographie", "contraception", "menopause", "fausse couche", "placenta",
    ],
    "pediatrie": [
        "enfant", "nourrisson", "nouveau ne", "pediatrique", "adolescent", "croissance",
        "puberte", "bronchiolite", "laryngite", "kawasaki", "invagination", "pylore",
        "maltraitance", "vaccination", "convulsion febrile", "otite", "angine",
    ],
    "ophtalmo": [
        "oeil", "oculaire", "vision", "cecite", "diplopie", "glaucome", "cataracte",
        "uveite", "conjonctivite", "keratite", "retine", "decollement", "dmla",
        "papille", "fond d oeil", "strabisme", "anisocorie", "ptosis", "horner",
    ],
    "orl": [
        "oreille", "otite", "surdite", "acouphene", "vertige", "sinusite", "rhinite",
        "epistaxis", "angine", "pharyngite", "laryngite", "dysphonie", "dysphagie",
        "thyroide", "glande salivaire", "parotide", "tympan", "cholesteatome",
    ],
    "trauma_tox": [
        "traumatisme", "polytraumatisme", "brulure", "noyade", "hypothermie",
        "hyperthermie", "intoxication", "surdosage", "envenimation", "anaphylaxie",
        "morsure", "plaie", "hemorragie", "choc", "arret cardiaque", "reanimation",
    ],
}

CIM_DOMAIN_MAP = {
    "A": "infectio", "B": "infectio",
    "C": "hemato_onco", "D": "hemato_onco",
    "E": "endo_metab",
    "F": "psy",
    "G": "neuro",
    "H": "ophtalmo",  # refined by H00-H59 vs H60-H95
    "I": "cardio",
    "J": "pneumo",
    "K": "gastro",
    "L": "dermato",
    "M": "rhumato_ortho",
    "N": "nephro_uro",
    "O": "obgyn",
    "P": "pediatrie", "Q": "pediatrie",
    "S": "trauma_tox", "T": "trauma_tox",
}


def detect_domains(meta: Dict[str, Any], full_norm: str, code: str) -> List[str]:
    scores: Dict[str, int] = collections.Counter()
    cim = str(meta.get("cim") or "").upper().strip()
    if cim:
        c0 = cim[0]
        if c0 == "H":
            m = re.match(r"H(\d{2})", cim)
            if m and int(m.group(1)) >= 60:
                scores["orl"] += 5
            else:
                scores["ophtalmo"] += 5
        elif c0 == "I" and re.match(r"I6[0-9]", cim):
            scores["neuro"] += 5
            scores["cardio"] += 2
        elif c0 == "N" and re.match(r"N[789]\d", cim):
            scores["obgyn"] += 5
        elif c0 in CIM_DOMAIN_MAP:
            scores[CIM_DOMAIN_MAP[c0]] += 5

    # Code PROFILES prefix hints
    if code.startswith("S1."):
        scores["orl"] += 2
        scores["ophtalmo"] += 2
    elif code.startswith("S2."):
        scores["cardio"] += 2
        scores["pneumo"] += 2
    elif code.startswith("S3."):
        scores["gastro"] += 3
    elif code.startswith("S4."):
        scores["nephro_uro"] += 2
        scores["obgyn"] += 2
    elif code.startswith("S5."):
        scores["rhumato_ortho"] += 3
    elif code.startswith("S6."):
        scores["dermato"] += 3
    elif code.startswith("S7."):
        scores["neuro"] += 3
    elif code.startswith("S8."):
        scores["trauma_tox"] += 3

    for dom, kws in DOMAIN_KEYWORDS.items():
        for kw in kws:
            if kw in full_norm:
                scores[dom] += 2 if " " in kw else 1

    ranked = [d for d, sc in scores.most_common(3) if sc >= 2]
    return ranked if ranked else ["medecine_interne"]


# ---------------------------------------------------------------------------
# CHARGEMENT DES 4 BASES AUTORISÉES (NON-QCM)
# ---------------------------------------------------------------------------
def load_syndromes_bio() -> List[Dict[str, Any]]:
    data = safe_load_json(SYNDROMES_BIO_PATH)
    syns = data.get("syndromes", [])
    for s in syns:
        s["_ssp_set"] = {str(x).upper() for x in (s.get("ssp_rattaches") or [])}
        blob = " ".join([
            str(s.get("syndrome") or ""),
            str(s.get("famille_biologie") or ""),
            " ".join(s.get("diagnostics_associes") or []),
            " ".join(s.get("parametres_constitutifs") or []),
        ])
        s["_tokens"] = tokenize(blob)
    return syns


def load_explorations_175() -> List[Dict[str, Any]]:
    data = safe_load_json(EXPLORATIONS_175_PATH)
    exps = data.get("explorations", [])
    for e in exps:
        e["_ssp_set"] = {str(x).upper() for x in (e.get("ssp_rattaches") or [])}
        ong = e.get("onglets_symetriques_19") or {}
        blob = " ".join([
            str(e.get("nom") or ""),
            str(e.get("id") or ""),
            str(e.get("categorie_modalite") or ""),
            str(ong.get("onglet_1_indication_hierarchie") or ""),
            str(ong.get("onglet_4_anomalies_courbes_syndromes") or ""),
        ])
        e["_tokens"] = tokenize(blob)
    return exps


DISCIPLINE_FREQ_DEFAULT = {
    "A": "frequent",   # Assurances sociales (LAMal/LAA/AI)
    "B": "frequent",   # Biostatistique & EBM
    "C": "frequent",   # Communication clinique (SPIKES, Calgary-Cambridge)
    "D": "rare_haut_rendement",  # Digitalisation / DEP (LDEP)
    "E": "rare_haut_rendement",  # DEI / Migration / Genre
    "F": "frequent",   # Droit médical suisse (321 CP, CC, PAFA/PLAFA, LCR)
    "G": "rare_haut_rendement",  # Épidémiologie / Dépistage
    "H": "frequent",   # Éthique biomédicale & Fin de vie (ASSM)
    "I": "rare_haut_rendement",  # Génétique médicale & LAGH
    "J": "frequent",   # Hygiène hospitalière (Swissnoso)
    "K": "rare_haut_rendement",  # Médecine du travail (LTr/SUVA/OProMa)
    "L": "rare_haut_rendement",  # Médecine légale & Forensique (LAVI)
    "M": "rare_haut_rendement",  # Médecine palliative
    "N": "frequent",   # Médecine sociale & Prévention (LEp/OFSP/PEV)
    "O": "frequent",   # Pharmacologie, Toxicologie & Sécurité (ElViS/Tox 145)
    "P": "frequent",   # Qualité, Sécurité & Gestion de l'erreur (CIRS)
    "Q": "frequent",   # Radioprotection (ORaP) & Smarter Medicine
    "R": "rare_haut_rendement",  # Santé planétaire
    "S": "frequent",   # Urgences vitales & Triage (144 / REGA)
}

DISCIPLINE_DOMAIN_AFFINITY: Dict[str, Set[str]] = {
    "A": {"rhumato_ortho", "psy", "cardio", "neuro", "hemato_onco", "trauma_tox", "medecine_interne"},
    "B": {"cardio", "pneumo", "hemato_onco", "endo_metab", "infectio", "medecine_interne"},
    "C": {"psy", "hemato_onco", "pediatrie", "obgyn", "neuro", "medecine_interne"},
    "D": {"medecine_interne", "cardio", "endo_metab", "psy"},
    "E": {"cardio", "obgyn", "psy", "infectio", "pediatrie", "endo_metab"},
    "F": {"psy", "neuro", "trauma_tox", "pediatrie", "obgyn", "ophtalmo"},
    "G": {"hemato_onco", "cardio", "infectio", "gastro", "obgyn"},
    "H": {"hemato_onco", "neuro", "psy", "obgyn", "pediatrie", "cardio"},
    "I": {"hemato_onco", "pediatrie", "obgyn", "cardio", "neuro", "endo_metab"},
    "J": {"infectio", "pneumo", "gastro", "nephro_uro", "dermato", "hemato_onco"},
    "K": {"rhumato_ortho", "pneumo", "dermato", "orl", "trauma_tox", "psy"},
    "L": {"trauma_tox", "pediatrie", "obgyn", "psy", "neuro"},
    "M": {"hemato_onco", "neuro", "pneumo", "cardio", "nephro_uro"},
    "N": {"infectio", "pediatrie", "pneumo", "cardio", "obgyn", "gastro"},
    "O": {"trauma_tox", "cardio", "nephro_uro", "gastro", "psy", "endo_metab", "infectio"},
    "P": {"trauma_tox", "cardio", "gastro", "obgyn", "rhumato_ortho", "medecine_interne"},
    "Q": {"pneumo", "rhumato_ortho", "trauma_tox", "gastro", "neuro", "obgyn", "pediatrie"},
    "R": {"pneumo", "cardio", "infectio", "dermato", "nephro_uro", "trauma_tox"},
    "S": {"trauma_tox", "cardio", "pneumo", "neuro", "obgyn", "pediatrie", "infectio"},
}


def extract_partie_text(partie_val: Any, max_len: int = 240) -> str:
    if isinstance(partie_val, str):
        return clean_str(partie_val, max_len)
    if isinstance(partie_val, list):
        return clean_str(" ; ".join(clean_str(x, 120) for x in partie_val[:3]), max_len)
    if isinstance(partie_val, dict):
        for k in ("texte", "resume", "contenu", "points", "regles", "items", "cles"):
            if k in partie_val and partie_val[k]:
                return extract_partie_text(partie_val[k], max_len)
        return clean_str(next(iter(partie_val.values()), ""), max_len)
    return ""


def load_lecons_transversales() -> List[Dict[str, Any]]:
    lecons: List[Dict[str, Any]] = []
    for p in sorted(LECONS_TRANSVERSALES_DIR.glob("*/*.json")):
        if p.name.startswith("_"):
            continue
        d = safe_load_json(p)
        lettre = str(d.get("lettre") or p.parent.name).upper()[:1]
        meta = d.get("_meta") or {}
        disc_label = str(meta.get("discipline") or lettre)
        parties = d.get("parties") or {}
        bulle = d.get("bulle") or {}
        cadre = extract_partie_text(parties.get("1. Cadre"), 200)
        pratique_ch = extract_partie_text(parties.get("8. Pratique suisse"), 220)
        piege = extract_partie_text(parties.get("7. Pièges et confusions"), 200)
        decision = clean_str(d.get("decisionFinale") or bulle.get("def") or cadre, 220)

        # Extract Swiss legal/ref citation if present
        legal_matches = re.findall(
            r"\b(?:LAMal|LAA|LAI|OPAS|LDEP|LCR|LTr|LEp|LAGH|ORaP|LAVI|LPMA|LPMéd|LPTh|"
            r"PAFA|PLAFA|ASSM|OFSP|PEV|SUVA|OProMa|Swissnoso|Smarter Medicine|CIRS|REGA|144|"
            r"Tox Info Suisse|145|ElViS|SPIKES|Art\.\s*\d+\s*(?:CP|CC|CO|LAMal|LAA|LCR)?)\b",
            f"{d.get('titre','')} {cadre} {pratique_ch} {decision}",
        )
        base_legale = ", ".join(dict.fromkeys(legal_matches[:5])) or f"Référentiel EFMH — {disc_label}"

        liens_ssp = {str(x).upper() for x in (d.get("liensSSP") or [])}
        blob = " ".join([
            str(d.get("titre") or ""),
            str(bulle.get("def") or ""),
            cadre,
            pratique_ch,
        ])
        lecons.append({
            "id": str(d.get("id") or p.stem),
            "code_discipline": lettre,
            "discipline": disc_label,
            "titre": clean_str(d.get("titre") or p.stem, 140),
            "application_clinique_ch": pratique_ch or decision or clean_str(bulle.get("def"), 220),
            "base_legale_ou_ref_ch": clean_str(base_legale, 140),
            "piege_examen": piege or clean_str(bulle.get("pourquoi"), 180),
            "liens_ssp": liens_ssp,
            "_tokens": tokenize(blob),
        })
    return lecons


def load_imagerie_index() -> Dict[str, Any]:
    if not IMAGERIE_INDEX_PATH.exists():
        return {}
    data = safe_load_json(IMAGERIE_INDEX_PATH)
    return data.get("ssp", {})


# ---------------------------------------------------------------------------
# EXTRACTION SECTIONS & TABLEAUX D'UNE FICHE MASTER
# ---------------------------------------------------------------------------
def get_section_by_point(fiche: Dict[str, Any], point: int) -> Dict[str, Any]:
    secs = fiche.get("sections") or []
    for s in secs:
        if isinstance(s, dict) and s.get("point") == point:
            return s
    if 1 <= point <= len(secs) and isinstance(secs[point - 1], dict):
        return secs[point - 1]
    return {}


def section_text(sec: Dict[str, Any]) -> str:
    parts: List[str] = []
    for p in sec.get("paragraphes") or []:
        if isinstance(p, str):
            parts.append(p)
        elif isinstance(p, dict):
            parts.append(str(p.get("texte") or p.get("contenu") or ""))
    for pc in sec.get("points_cles") or []:
        if isinstance(pc, str):
            parts.append(pc)
    return " ".join(parts)


def section_points(sec: Dict[str, Any]) -> List[str]:
    out: List[str] = []
    for pc in sec.get("points_cles") or []:
        if isinstance(pc, str) and pc.strip():
            out.append(clean_str(pc, 260))
    return out


def classify_tableaux(fiche: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
    buckets: Dict[str, List[Dict[str, Any]]] = {
        "t17": [], "t18": [], "f1_pharma": [], "f2_nonpharma": [],
        "f3_explo": [], "redflags_dd": [], "terrains": [], "autres": [],
    }
    for t in fiche.get("tableaux_cliniques") or []:
        if not isinstance(t, dict):
            continue
        tit = norm_text(t.get("titre") or "")
        cols = norm_text(" ".join(str(c) for c in (t.get("colonnes") or [])))
        if "#17" in (t.get("titre") or "").lower() or ("anamn" in tit and ("question" in tit or "question" in cols)):
            buckets["t17"].append(t)
        elif "#18" in (t.get("titre") or "").lower() or "ippa" in tit or ("inspection" in cols and "palpation" in cols):
            buckets["t18"].append(t)
        elif "non pharmacologique" in tit or "psychotherap" in tit or "cadre lamal" in cols:
            buckets["f2_nonpharma"].append(t)
        elif "protocole therapeutique" in tit or "1re ligne" in cols or "posologie" in cols:
            buckets["f1_pharma"].append(t)
        elif "interpretation" in tit or "exploration" in tit or ("examen" in cols and "signe cle" in cols):
            buckets["f3_explo"].append(t)
        elif "drapeaux rouges" in tit or "diagnostic differentiel" in tit or "drapeau rouge" in cols:
            buckets["redflags_dd"].append(t)
        elif "terrain" in tit or "adaptation" in tit or "terrain" in cols:
            buckets["terrains"].append(t)
        else:
            buckets["autres"].append(t)
    return buckets


# ---------------------------------------------------------------------------
# FENÊTRE #17 — ANAMNÈSE, FORMES TYPIQUES / ATYPIQUES & SYNDROMES
# ---------------------------------------------------------------------------
TERRAIN_TEMPLATES_BY_DOMAIN: Dict[str, List[Tuple[str, str, str, str, str]]] = {
    "cardio": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Présentation pauci-symptomatique ou équivalent angineux (dyspnée isolée, confusion aiguë, chute inexpliquée, asthénie brutale sans douleur thoracique typique) dans {titre}.",
         "Attribuer la symptomatologie à l'âge ou à une infection respiratoire et retarder l'ECG / la troponine hs.",
         "ECG 12 dérivations immédiat (< 10 min) + cinétique de troponine hs (H0/H1) + constantes orthostatiques.",
         "Neuropathie autonome liée à l'âge, diminution de la perception nociceptive viscérale et réserve myocardique réduite."),
        ("Immunodépression / diabète / corticothérapie",
         "Ischémie ou décompensation silencieuse chez le patient diabétique (dyspnée, sueurs froides, nausées, décompensation glycémique isolée) ; masquage de la fièvre en cas d'endocardite/péricardite sous corticoïdes.",
         "Exclure un syndrome coronarien ou une infection valvulaire devant l'absence de douleur thoracique ou de fièvre franche.",
         "ECG systématique devant toute dyspnée/malaise inexpliqué du diabétique ; hémocultures répétées avant antibiothérapie si matériel valvulaire.",
         "Neuropathie végétative diabétique altérant les fibres afférentes cardiaques et immunosuppression atténuant la réponse inflammatoire."),
        ("Grossesse / post-partum",
         "Majoration physiologique du débit cardiaque (+30–50 %) démasquant une cardiopathie sous-jacente, risque spécifique de dissection coronarienne spontanée (SCAD), embolie pulmonaire et cardiomyopathie du péri-partum.",
         "Confondre dyspnée/œdèmes pathologiques avec les modifications physiologiques de la grossesse.",
         "SpO2, ECG, NT-proBNP/BNP, échocardiographie transthoracique (non irradiante) et avis cardio-obstétrical.",
         "Hypervolémie gestationnelle, état prothrombotique physiologique et fragilité pariétale artérielle hormonale."),
        ("Formes frustes / femmes / variantes rares haut rendement EFMH",
         "Chez la femme et dans les formes frustes de {titre} : symptômes végétatifs prédominants (épigastralgie, nausées, douleur interscapulaire, fatigue aiguë) ou présentation paroxystique intercritique normale.",
         "Sous-estimer le risque cardiovasculaire féminin ou rassurer à tort sur un examen intercritique normal.",
         "Recours précoce au Holter-ECG, à l'échocardiographie ou au score clinique validé sans banaliser les symptômes atypiques.",
         "Différences microvasculaires coronariennes, modulation autonome et caractère intermittent des troubles du rythme/ischémie."),
    ],
    "pneumo": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Tableau atypique de {titre} dominé par une confusion aiguë, des chutes, une anorexie ou une polypnée isolée, souvent sans fièvre élevée ni toux productive franche.",
         "Retarder le diagnostic respiratoire et sous-estimer la gravité (score CRB-65 d'emblée élevé par l'âge et la confusion).",
         "Mesure systématique de la FR sur 60 s (>= 22/min) et de la SpO2 ; radiographie thoracique à seuil bas.",
         "Diminution du réflexe tussigène, immunosénescence et fragilité cognitive décompensée par l'hypoxémie."),
        ("Pédiatrie / nourrisson & enfant",
         "Signes de lutte respiratoire rapides (battement des ailes du nez, tirage intercostal/sous-costal, geignement expiratoire, difficultés alimentaires) pouvant précéder la désaturation dans {titre}.",
         "Se fier uniquement à l'auscultation ou attendre une cyanose tardive avant d'hospitaliser.",
         "Évaluation du travail respiratoire (score de gravité pédiatrique), SpO2, hydratation et tolérance des boissons.",
         "Voies aériennes de petit calibre (résistance inversement proportionnelle à r^4) et fatigabilité diaphragmatique rapide."),
        ("Grossesse / post-partum",
         "Alcalose respiratoire physiologique (PaCO2 normale ~30–32 mmHg) : une normocapnie apparente traduit déjà un épuisement respiratoire ; risque majeur d'embolie pulmonaire et de pneumopathie sévère.",
         "Interpréter une PaCO2 à 40 mmHg comme rassurante chez une femme enceinte dyspnéique.",
         "Gazométrie artérielle interprétée selon les normes gravidiques, SpO2 cible >= 95 % pour l'oxygénation fœtale.",
         "Stimulation progestéronique des centres respiratoires et diminution de la capacité résiduelle fonctionnelle."),
        ("Immunodépression / diabète / corticothérapie",
         "Présentation subaiguë ou insidieuse de {titre} avec hypoxémie disproportionnée par rapport à l'auscultation (germes opportunistes : Pneumocystis, Aspergillus, mycobactéries, CMV).",
         "Se contenter d'une radiographie thoracique normale pour exclure une infection opportuniste.",
         "CT thoracique haute résolution + recherche microbiologique ciblée (LBA, PCR, galactomannane, bêta-D-glucane).",
         "Déficit de l'immunité cellulaire/humorale limitant la condensation alvéolaire classique mais favorisant l'atteinte interstitielle diffuse."),
    ],
    "neuro": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Décompensation cognitive aiguë (delirium hypoactif), chutes répétées ou déficit focal fruste dans {titre}, souvent intriqué avec une polymédication (anticoagulants, psychotropes).",
         "Attribuer un hématome sous-dural chronique, un AVC ou un état de mal non convulsif à une démence préexistante.",
         "Comparaison stricte à l'état basal via l'entourage, imagerie cérébrale à seuil bas sous anticoagulants, glycémie capillaire immédiate.",
         "Atrophie cortico-sous-corticale (fragilité des veines ponts) et vulnérabilité synaptique aux agressions métaboliques/vasculaires."),
        ("Pédiatrie / nourrisson & enfant",
         "Signes non spécifiques chez le nourrisson (hypotonie, irritabilité, refus du biberon, bombement de la fontanelle, crises focales subtiles) dans {titre}.",
         "Attendre une raideur de nuque franche (souvent absente avant 18 mois) pour évoquer une méningite ou une HTIC.",
         "Mesure du périmètre crânien, palpation de la fontanelle, examen neurologique adapté à l'âge et ponction lombaire/imagerie selon urgence.",
         "Sutures crâniennes ouvertes et immaturité myélinique modifiant l'expression des syndromes méningés et pyramidaux."),
        ("Grossesse / post-partum",
         "Penser systématiquement aux urgences neuro-obstétricales mimant ou compliquant {titre} : éclampsie/PRES, thrombose veineuse cérébrale (post-partum), syndrome de vasoconstriction cérébrale réversible.",
         "Traiter une céphalée nouvelle du 3e trimestre ou du post-partum comme une migraine banale sans TA ni protéinurie.",
         "Mesure TA + protéinurie immédiate, IRM cérébrale avec séquences veineuses (sans gadolinium si grossesse).",
         "Hypercoagulabilité du péri-partum et dysfonction endothéliale cérébrale hypertensive."),
        ("Formes frustes / variantes rares haut rendement EFMH",
         "Formes trompeuses de {titre} : AVC de la fosse postérieure (vertige isolé, diplopie, ataxie), état de mal épileptique non convulsif ou syndrome de Guillain-Barré débutant par des rachialgies.",
         "Rassurer devant un score FAST normal (qui manque les AVC vertébro-basilaires) ou un CT cérébral précoce normal.",
         "Examen HINTS (si vertige aigu continu), NIHSS complet incluant champ visuel/ataxie, IRM de diffusion (DWI).",
         "Territoire vertébro-basilaire et fibres nerveuses périphériques échappant aux dépistages moteurs corticaux simples."),
    ],
    "gastro": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Abdomen faussement rassurant dans {titre} : douleur sourde, défense abdominale atténuée, apyrexie fréquente malgré une perforation, une ischémie mésentérique ou une angiocholite grave.",
         "Exclure une urgence chirurgicale abdominale devant une paroi souple et une leucocytose modérée.",
         "Lactates artériels, CRP, bilan hépatique/lipase et CT abdomino-pelvien injecté précoce.",
         "Fonte musculaire pariétale, neuropathie viscérale liée à l'âge et émoussement de la réponse fébrile."),
        ("Grossesse / post-partum",
         "Déplacement anatomique des viscères (appendice ascensionné en hypochondre droit au 3e trimestre) et pathologies spécifiques (HELLP, stéatose aiguë gravidique, cholestase gravidique) dans {titre}.",
         "Écarter une appendicite sur une douleur haute ou confondre un HELLP avec une gastro-entérite.",
         "Échographie abdominale en 1re intention, IRM sans gadolinium si doute ; ASAT/ALAT, plaquettes, hémolyse, acides biliaires.",
         "Compression utérine modifiant les repères topographiques péritonéaux et souffrance microangiopathique hépatique."),
        ("Immunodépression / diabète / corticothérapie",
         "Corticothérapie et diabète masquent la fièvre et la contracture péritonéale dans {titre} ; risque d'infections opportunistes digestives (CMV, Clostridioides difficile, neutropénie fébrile/typhlite).",
         "Sous-estimer une perforation digestive couverte ou une colite grave chez le patient sous stéroïdes/chimiothérapie.",
         "CT abdominal précoce, coprocultures/toxine C. difficile, hémocultures et avis chirurgical rapide.",
         "Inhibition de la cascade inflammatoire péritonéale par les glucocorticoïdes et neuropathie viscérale diabétique."),
        ("Formes frustes / variantes rares haut rendement EFMH",
         "Douleur abdominale disproportionnée par rapport à un examen physique pauvre (ischémie mésentérique aiguë), ou présentation extra-digestive (acidocétose diabétique, porphyrie, infarctus inférieur) mimant {titre}.",
         "Se limiter au tube digestif sans réaliser ECG, glycémie/cétonémie et lactates devant une douleur abdominale aiguë atypique.",
         "Triade systématique : ECG + glycémie capillaire + lactates, et angio-CT si discordance douleur/palpation.",
         "Douleur viscérale ischémique précoce précédant la nécrose transmurale et projections métamériques thoraco-abdominales."),
    ],
    "infectio": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Sepsis ou infection focale de {titre} sans fièvre (normothermie voire hypothermie < 36 °C), révélé par une confusion, une chute, une incontinence nouvelle ou une tachycardie isolée.",
         "Attendre une température > 38,5 °C pour prélever des hémocultures et débuter l'antibiothérapie.",
         "Calcul du qSOFA/NEWS2, lactates, hémocultures (2 paires) et recherche systématique d'un foyer urinaire/pulmonaire/cutané.",
         "Altération de la thermorégulation hypothalamique et réponse pyrogène atténuée chez le sujet âgé."),
        ("Immunodépression / neutropénie / corticothérapie",
         "Évolution fulminante de {titre} avec signes locaux inflammatoires absents (pas de pus ni d'infiltrat franc en neutropénie) ; spectre élargi incluant Pseudomonas, champignons et réactivations virales.",
         "Retarder l'antibiothérapie IV large spectre au-delà de 60 minutes en attendant la documentation microbiologique.",
         "Hémocultures périphériques + sur cathéter, NFS urgente (PNN < 0,5 G/L = urgence absolue), antibiothérapie IV probabiliste immédiate (SSI CH).",
         "Absence de polynucléaires neutrophiles empêchant la formation d'un foyer inflammatoire classique tout en laissant proliférer le pathogène."),
        ("Grossesse / post-partum",
         "Risque materno-fœtal spécifique dans {titre} (listériose, chorioamniotite, pyélonéphrite gravidique, endométrite post-partum) et contre-indication de certaines classes antibiotiques (tétracyclines, fluoroquinolones).",
         "Prescrire un antibiotique tératogène ou banaliser une fièvre nue du 3e trimestre (listériose).",
         "Hémocultures systématiques devant toute fièvre inexpliquée chez la femme enceinte ; choix thérapeutique compatible grossesse (Swissmedic / SSI).",
         "Tolérance immunitaire gravidique (immunité cellulaire modulée) et passage transplacentaire de certains pathogènes/médicaments."),
        ("Formes frustes / voyageur / variantes rares haut rendement EFMH",
         "Toujours exclure un paludisme à P. falciparum devant toute fièvre au retour de zone endémique, ou une infection subaiguë (endocardite, tuberculose, Lyme, VIH primo-infection) derrière {titre}.",
         "Omettre l'anamnèse de voyage, de morsure de tique ou d'exposition sexuelle/parentérale.",
         "Frottis/goutte épaisse + TDR paludisme en urgence si retour de zone endémique ; sérologies ciblées et déclaration obligatoire OFSP (LEp) si applicable.",
         "Périodes d'incubation variables et tropisme systémique mimant un syndrome grippal banal."),
    ],
    "default": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Présentation atypique et multifactorielle de {titre} : symptômes cardinaux atténués, décompensation fonctionnelle (confusion, chute, perte d'autonomie) et interactions liées à la polymédication.",
         "Imputer les nouveaux symptômes au vieillissement normal ou à une comorbidité chronique sans réévaluation diagnostique.",
         "Évaluation gériatrique ciblée, révision des médicaments (critères STOPP/START, fonction rénale DFGe) et comparaison à l'état basal.",
         "Diminution des réserves physiologiques multi-organes et modification de la perception symptomatique."),
        ("Pédiatrie / enfant & adolescent",
         "Expression clinique dépendante de l'âge dans {titre} (signes généraux non spécifiques chez le jeune enfant, retentissement sur la croissance, le sommeil ou la scolarité).",
         "Appliquer des normes vitales ou des posologies adultes sans adaptation au poids (mg/kg) ni courbe de croissance.",
         "Constantes vitales rapportées à l'âge, courbes pondéro-staturales (SSP pédiatrique) et recherche d'un retentissement développemental.",
         "Maturation physiologique progressive et plasticité des réponses systémiques pédiatriques."),
        ("Grossesse / post-partum",
         "Modifications physiologiques gravidiques pouvant masquer ou aggraver {titre} ; toute décision paraclinique (irradiation ORaP) et thérapeutique (Swissmedic) doit intégrer le couple mère-fœtus.",
         "Retarder un examen diagnostique indispensable par crainte excessive d'irradiation, ou prescrire un traitement contre-indiqué.",
         "Privilégier échographie/IRM sans gadolinium si équivalent, vérifier la compatibilité médicamenteuse (Swissmedic/SAPP) et coordination obstétricale.",
         "Adaptations hémodynamiques, endocriniennes et immunologiques propres à la grossesse et au post-partum."),
        ("Immunodépression / diabète / corticothérapie",
         "Évolution plus rapide ou pauci-symptomatique de {titre} sous immunosuppresseurs, biothérapies, corticoïdes ou diabète déséquilibré, avec risque accru de complications sévères.",
         "Se rassurer sur l'absence de fièvre ou sur une biologie inflammatoire modeste.",
         "Seuil d'investigation abaissé, bilan de retentissement précoce et avis spécialisé rapide en cas d'aggravation.",
         "Atténuation des mécanismes de défense immunitaire et de la signalisation inflammatoire/nociceptive."),
        ("Formes frustes / subcliniques / variantes rares haut rendement EFMH",
         "Formes débutantes, intermittentes ou pauci-symptomatiques de {titre} où un seul signe d'appel isolé ou une anomalie paraclinique fortuite oriente le diagnostic.",
         "Clore prématurément le diagnostic différentiel sur un tableau incomplet sans réévaluation programmée (safety-netting).",
         "Hiérarchisation probabiliste des hypothèses, critère discriminant de 1re intention et consignes claires de reconsultation.",
         "Spectre clinique continu entre atteinte infraclinique et forme complète selon la cinétique physiopathologique."),
    ],
}


def build_question_from_sign(signe: str, titre: str) -> str:
    s = clean_str(signe, 110).rstrip(".?:; ")
    low = norm_text(s)
    if any(k in low for k in ("douleur", "algie", "cephalee", "brulure", "crampe")):
        return f"« Pouvez-vous me décrire précisément cette douleur ({s.lower()}), comment elle a commencé, ce qui la déclenche ou la soulage ? »"
    if any(k in low for k in ("fievre", "frisson", "sueur", "temperature")):
        return f"« Avez-vous mesuré votre température ou ressenti des frissons ou des sueurs inhabituelles ({s.lower()}) ? »"
    if any(k in low for k in ("dyspnee", "essoufflement", "toux", "hemoptysie", "expectoration")):
        return f"« Avez-vous remarqué un essoufflement, une toux ou des sécrétions inhabituelles en lien avec {s.lower()} ? »"
    if any(k in low for k in ("poids", "appetit", "fatigue", "asthenie", "sommeil")):
        return f"« Avez-vous constaté une modification récente concernant {s.lower()}, et depuis combien de temps ? »"
    if any(k in low for k in ("medicament", "traitement", "toxique", "alcool", "tabac", "allergie", "voyage", "antecedent")):
        return f"« Prenez-vous actuellement des médicaments ou avez-vous un contexte particulier concernant {s.lower()} ? »"
    return f"« Avez-vous remarqué ou ressenti des signes évoquant {s.lower()}, et comment évoluent-ils depuis leur apparition ? »"


def build_fenetre_17(
    fiche: Dict[str, Any],
    tables: Dict[str, List[Dict[str, Any]]],
    domains: List[str],
) -> Dict[str, Any]:
    meta = fiche.get("meta") or {}
    titre = clean_str(meta.get("titre") or meta.get("nom_francais") or "Situation clinique", 140)
    sec2 = get_section_by_point(fiche, 2)
    sec3 = get_section_by_point(fiche, 3)
    sec4 = get_section_by_point(fiche, 4)
    sec6 = get_section_by_point(fiche, 6)
    sec7 = get_section_by_point(fiche, 7)
    sec8 = get_section_by_point(fiche, 8)
    sec14 = get_section_by_point(fiche, 14)

    triplets: List[Dict[str, Any]] = []
    seen_signs: Set[str] = set()

    # 1. Extraire 100 % des lignes de la table #17 si présente
    for t in tables["t17"]:
        for idx, row in enumerate(t.get("lignes") or [], start=1):
            if not isinstance(row, list) or len(row) < 2:
                continue
            signe = clean_str(row[0], 140)
            q_pat = clean_str(row[1], 260)
            if q_pat and not q_pat.startswith("«"):
                q_pat = f"« {q_pat.strip('\" ')} »"
            meca = clean_str(row[2], 240) if len(row) > 2 else ""
            justif = clean_str(row[3], 240) if len(row) > 3 else ""
            k = norm_text(signe)
            if not k or k in seen_signs:
                continue
            seen_signs.add(k)
            triplets.append({
                "id": f"q17-{len(triplets)+1}",
                "categorie": "drapeau_rouge" if any(w in norm_text(justif) for w in ("urgence", "drapeau", "vital", "choc")) else "plainte_actuelle",
                "signe": signe,
                "question_patient": q_pat or build_question_from_sign(signe, titre),
                "mecanisme": meca or first_sentences(section_text(sec3), 1, 200),
                "justification": justif or f"Oriente l'évaluation clinique de {titre}.",
                "valeur_semiologique": "Signe structurant issu du référentiel clinique de la fiche.",
                "piege": "",
                "presentation": "typique",
            })

    # 2. Enrichir via infobulles_why (sections 1, 3, 4, 6)
    for w in fiche.get("infobulles_why") or []:
        if not isinstance(w, dict):
            continue
        sec_num = w.get("section")
        if sec_num not in (None, 1, 3, 4, 5, 6, 7):
            continue
        terme = clean_str(w.get("terme") or "", 100)
        expli = clean_str(w.get("explication") or "", 180)
        ctx = clean_str(w.get("contexte") or "", 130)
        k = norm_text(terme)
        if not k or k in seen_signs or len(triplets) >= 8:
            continue
        seen_signs.add(k)
        triplets.append({
            "id": f"q17-{len(triplets)+1}",
            "categorie": "drapeau_rouge" if sec_num == 6 else ("contexte_fdr" if sec_num == 2 else "anamnese_systemes"),
            "signe": terme,
            "question_patient": build_question_from_sign(terme, titre),
            "mecanisme": expli,
            "justification": ctx or f"Explore « {terme} » ({titre}).",
            "valeur_semiologique": "Mécanisme physiopathologique clé.",
            "piege": "",
            "presentation": "atypique" if any(x in norm_text(expli) for x in ("atypique", "fruste", "silencieu", "piege")) else "typique",
        })

    # 3. Compléter depuis Section 4 (points_cles) si < 5 triplets
    for pc in section_points(sec4):
        if len(triplets) >= 6:
            break
        short_sign = clean_str(pc.split(":")[0] if ":" in pc else pc, 90)
        k = norm_text(short_sign)
        if not k or k in seen_signs:
            continue
        seen_signs.add(k)
        triplets.append({
            "id": f"q17-{len(triplets)+1}",
            "categorie": "plainte_actuelle",
            "signe": short_sign,
            "question_patient": build_question_from_sign(short_sign, titre),
            "mecanisme": first_sentences(section_text(sec3), 1, 160),
            "justification": clean_str(pc, 180),
            "valeur_semiologique": "Anamnèse structurée (Section 4).",
            "piege": "",
            "presentation": "typique",
        })

    # Formes typiques (extraites de Section 4 + Section 7)
    formes_typiques: List[Dict[str, Any]] = []
    p4 = section_points(sec4)
    p7 = section_points(sec7)
    s4_intro = first_sentences(section_text(sec4), 2, 260)
    if s4_intro:
        formes_typiques.append({
            "titre": f"Présentation typique — {titre}",
            "presentation": s4_intro,
            "signes_cles": (p4[:3] + p7[:2])[:4],
        })
    s7_intro = first_sentences(section_text(sec7), 2, 240)
    if s7_intro and s7_intro != s4_intro:
        formes_typiques.append({
            "titre": "Critères positifs d'orientation diagnostique",
            "presentation": s7_intro,
            "signes_cles": p7[:3],
        })

    # Variantes atypiques & terrains (extraites de table terrains + Section 14 pièges + templates domaine-spécifiques)
    variantes: List[Dict[str, Any]] = []
    seen_terrains: Set[str] = set()

    for t in tables["terrains"]:
        for row in (t.get("lignes") or [])[:5]:
            if not isinstance(row, list) or len(row) < 2:
                continue
            terr = clean_str(row[0], 90)
            kt = norm_text(terr)
            if not kt or kt in seen_terrains:
                continue
            seen_terrains.add(kt)
            variantes.append({
                "terrain": terr,
                "presentation_atypique": clean_str(row[1], 220),
                "piege_raisonnement": clean_str(row[2], 200) if len(row) > 2 else f"Ne pas appliquer une conduite standard sans adaptation chez ce terrain ({terr}).",
                "element_discriminant": clean_str(row[3], 200) if len(row) > 3 else "Adaptation clinique et posologique spécifique documentée dans la fiche.",
                "mecanisme": f"Particularité physiopathologique et pharmacocinétique propre au terrain ({terr}) dans {titre}.",
            })

    # Piège EFMH issu de Section 14 (toujours ultra-spécifique à la fiche !)
    p14 = section_points(sec14)
    if p14:
        variantes.append({
            "terrain": "Piège clinique / variante haut rendement EFMH",
            "presentation_atypique": p14[0],
            "piege_raisonnement": p14[1] if len(p14) > 1 else first_sentences(section_text(sec14), 1, 220),
            "element_discriminant": p7[0] if p7 else first_sentences(section_text(sec7), 1, 200),
            "mecanisme": first_sentences(section_text(sec3), 1, 200),
        })

    # Terrains spécifiques au domaine clinique
    prim_dom = domains[0] if domains else "default"
    tpl_list = TERRAIN_TEMPLATES_BY_DOMAIN.get(prim_dom, TERRAIN_TEMPLATES_BY_DOMAIN["default"])
    for terr, pres, piege, disc, meca in tpl_list:
        kt = norm_text(terr.split("/")[0])
        if any(kt in st for st in seen_terrains):
            continue
        seen_terrains.add(kt)
        variantes.append({
            "terrain": terr,
            "presentation_atypique": pres.format(titre=titre),
            "piege_raisonnement": piege.format(titre=titre),
            "element_discriminant": disc.format(titre=titre),
            "mecanisme": meca.format(titre=titre),
        })
        if len(variantes) >= 5:
            break

    # Red flags vitaux (table redflags_dd + Section 6)
    red_flags: List[Dict[str, Any]] = []
    seen_rf: Set[str] = set()
    for t in tables["redflags_dd"]:
        for row in (t.get("lignes") or [])[:6]:
            if not isinstance(row, list) or len(row) < 2:
                continue
            signe = clean_str(row[0] if "drapeau" in norm_text((t.get("colonnes") or [""])[0]) else row[1], 140)
            k = norm_text(signe)
            if not k or k in seen_rf:
                continue
            seen_rf.add(k)
            diag = clean_str(row[2] if len(row) > 2 else row[0], 180)
            cond = clean_str(row[3] if len(row) > 3 else "Évaluation urgente ABCDE et orientation immédiate.", 200)
            red_flags.append({
                "signe": signe,
                "question_patient": build_question_from_sign(signe, titre),
                "justification": f"Exclure en priorité : {diag}",
                "conduite_immediate": cond,
            })

    for pc in section_points(sec6):
        if len(red_flags) >= 6:
            break
        short = clean_str(pc.split(":")[0] if ":" in pc else pc, 120)
        k = norm_text(short)
        if not k or k in seen_rf:
            continue
        seen_rf.add(k)
        red_flags.append({
            "signe": short,
            "question_patient": build_question_from_sign(short, titre),
            "justification": pc,
            "conduite_immediate": "Évaluation immédiate ABCDE, constantes vitales et escalade urgente si instabilité.",
        })

    # Synthèse des syndromes (Sections 4, 7, 8)
    dd_hyps: List[Dict[str, Any]] = [
        {
            "rang": 1,
            "diagnostic": titre,
            "probabilite": "Hypothèse principale",
            "argument_cle": p7[0] if p7 else first_sentences(section_text(sec7), 1, 180),
        }
    ]
    for idx, pc8 in enumerate(section_points(sec8)[:3], start=2):
        diag_name = clean_str(pc8.split(":")[0] if ":" in pc8 else pc8, 90)
        dd_hyps.append({
            "rang": idx,
            "diagnostic": diag_name,
            "probabilite": "Diagnostic différentiel clé",
            "argument_cle": pc8,
        })

    synthese = [{
        "nom_syndrome": f"Synthèse syndromique — {titre}",
        "signes_positifs": (p4[:3] + p7[:2])[:4] or [first_sentences(section_text(sec4), 1, 200)],
        "signes_negatifs_pertinents": [
            f"Absence de signe de détresse vitale immédiate ({red_flags[0]['signe']})" if red_flags else "Absence de drapeau rouge vital à l'anamnèse",
            f"Absence d'argument prioritaire pour {dd_hyps[1]['diagnostic']}" if len(dd_hyps) > 1 else "Exclusion des diagnostics différentiels urgents",
        ],
        "hypotheses_hierarchisees": dd_hyps,
        "note_transition_paraclinique": f"Cette synthèse syndromique ({meta.get('cim') or 'EFMH'}) guide la hiérarchisation raisonnée des examens complémentaires (Fenêtre #19).",
    }]

    return {
        "cadre_plainte": f"OPQRST / SOCRATES adapté à « {titre} » ({meta.get('code_profiles') or ''})",
        "triplets_questions": triplets,
        "formes_typiques": formes_typiques,
        "variantes_atypiques_terrains": variantes,
        "red_flags_vitaux": red_flags,
        "synthese_syndromes_anamnese": synthese,
    }


# ---------------------------------------------------------------------------
# FENÊTRE #18 — EXAMEN PHYSIQUE IPPA (5 ONGLETS SYMÉTRIQUES + SIGNES VISUELS)
# ---------------------------------------------------------------------------
IPPA_KEYS = [
    ("inspection", "1. Inspection"),
    ("palpation", "2. Palpation"),
    ("percussion", "3. Percussion"),
    ("auscultation", "4. Auscultation"),
    ("manoeuvres_speciales", "5. Manœuvres spéciales"),
]

RE_IPPA_PATTERNS = {
    "inspection": re.compile(
        r"\b(inspect|constante|spo2|fr\b|fc\b|ta\b|temperature|fievre|cyanose|ictere|paleur|"
        r"erytheme|rash|eruption|purpura|petechi|vesicule|bulle|papule|plaque|ulcere|oedeme|"
        r"marbrure|tirage|asymetrie|attitude|marche|posture|conjunctiv|sclere|pupille|ptosis|"
        r"exophtalmie|goitre|hippocratisme|varice|cicatrice|hematome|ecchymose|lesion|cutane)\b",
        re.IGNORECASE,
    ),
    "palpation": re.compile(
        r"\b(palp|pouls|adenopathie|ganglion|hepatomegalie|splenomegalie|masse|defense|"
        r"contracture|sensibilite|douleur provoquee|godet|temperature locale|fluctuation|"
        r"vibrations vocales|choc de pointe|thyroide|mollet|articulation|synovite|epanchement|"
        r"fontanelle|tonus|force musculaire|sensibilite tactile)\b",
        re.IGNORECASE,
    ),
    "percussion": re.compile(
        r"\b(percuss|matite|tympanisme|sonorite|fleche hepatique|giordano|loge renale|"
        r"submatite|hypersonorite|ascite|globe vesical)\b",
        re.IGNORECASE,
    ),
    "auscultation": re.compile(
        r"\b(auscult|murmure vesiculaire|rale|crepitant|sibilant|ronchi|souffle|b1|b2|b3|b4|"
        r"frottement|pericardique|pleural|bruits? hydro|bruits? cardiaques?|galop|wheezing|"
        r"stridor|carotide|artere renale)\b",
        re.IGNORECASE,
    ),
    "manoeuvres_speciales": re.compile(
        r"\b(manoeuvre|lasegue|murphy|mcburney|blumberg|rovsing|psoas|kernig|brudzinski|"
        r"romberg|dix.?hallpike|hints|phalen|tinel|lachman|mcmurray|neer|hawkins|jobe|"
        r"otoscop|fond d.?oeil|ophtalmoscop|speculum|toucher rectal|toucher vaginal|glasgow|"
        r"nihss|mmse|moca|score|reflexe|babinski|barree|mingazzini|test de|signe de)\b",
        re.IGNORECASE,
    ),
}

VISUAL_SIGN_CATEGORIES = [
    ("cutane_muqueux", re.compile(r"\b(erytheme|purpura|petechi|vesicule|bulle|papule|plaque|pustule|ulcere|livedo|ictere|cyanose|paleur|marbrure|angio.?oedeme|urticaire|psoriasis|eczema|melanome|necrose|escarre|cellulite|erysipele|aphte|candidose|angine|leucoplasie|xanthome|vitiligo|alopecie|hippocratisme|osler|janeway|gottron)\b", re.I)),
    ("oculaire_fo", re.compile(r"\b(conjunctiv|sclere|uveite|hypopion|keratite|oedeme papillaire|fond d.?oeil|retinopathie|anisocorie|ptosis|exophtalmie|strabisme|horner|hemorragie sous.?conjonctivale|arc corneen|kayser)\b", re.I)),
    ("orl_buccal", re.compile(r"\b(tympan|otoscop|otite|cholesteatome|amygdale|pharynx|gorge|epistaxis|parotide|goitre)\b", re.I)),
    ("osteo_vasculaire", re.compile(r"\b(arthrite|tophus|deformation|heberden|bouchard|scoliose|gibbosite|varice|dermite ocre|asymetrie.*mollet|ischemie.*membre|charcot|oedeme.*pelerine|caput medusae|angiome stellaire|gynecomastie)\b", re.I)),
    ("neurologique", re.compile(r"\b(paralysie faciale|charles bell|hemiparesie|asymetrie faciale|tremblement|fasciculation|amyotrophie|marche|ataxie)\b", re.I)),
]

DEFAULT_POSITION_BY_DOMAIN = {
    "cardio": "Patient en décubitus dorsal à 30–45° (puis décubitus latéral gauche pour l'apex), constantes bilatérales.",
    "pneumo": "Patient assis torse dégagé (respect de la pudeur), mesure SpO2 et FR sur 60 secondes.",
    "neuro": "Patient assis puis debout/marche si toléré, examen comparatif bilatéral crânio-caudal.",
    "gastro": "Patient en décubitus dorsal, genoux légèrement fléchis, bras le long du corps, abdomen relâché.",
    "rhumato_ortho": "Examen comparatif bilatéral en charge puis en décharge, articulation dégagée.",
    "dermato": "Examen cutanéo-muqueux complet sous lumière blanche rasante (cuir chevelu, ongles, muqueuses).",
    "orl": "Patient assis face à l'examinateur, éclairage frontal/otoscope et abaisse-langue.",
    "ophtalmo": "Patient assis, acuité visuelle corrigée, examen pupillaire, lampe à fente / fond d'œil.",
    "obgyn": "Respect strict de l'intimité (chaperon si indiqué), constantes hémodynamiques, examen abdominal puis gynécologique ciblé.",
}


def map_ippa_row_key(label: str) -> str:
    low = norm_text(label)
    if "inspect" in low:
        return "inspection"
    if "palp" in low:
        return "palpation"
    if "percuss" in low:
        return "percussion"
    if "auscult" in low:
        return "auscultation"
    return "manoeuvres_speciales"


def build_fenetre_18(
    fiche: Dict[str, Any],
    tables: Dict[str, List[Dict[str, Any]]],
    domains: List[str],
    img_ssp: Dict[str, Any],
) -> Dict[str, Any]:
    sec5 = get_section_by_point(fiche, 5)
    sec7 = get_section_by_point(fiche, 7)
    sec8 = get_section_by_point(fiche, 8)
    prim_dom = domains[0] if domains else "medecine_interne"
    default_pos = DEFAULT_POSITION_BY_DOMAIN.get(
        prim_dom,
        "Patient installé confortablement dans le respect de la pudeur, constantes vitales mesurées d'emblée (TA, FC, FR, SpO2, T°).",
    )

    onglets: Dict[str, Dict[str, Any]] = {}
    for key, label in IPPA_KEYS:
        onglets[key] = {
            "titre_onglet": label,
            "non_discriminant": False,
            "position_patient": default_pos,
            "geste_semiologique": "",
            "signes_positifs_negatifs": [],
            "galerie_lesions": [],
        }

    # 1. Extraire intégralement la table #18 si présente
    for t in tables["t18"]:
        for row in t.get("lignes") or []:
            if not isinstance(row, list) or len(row) < 2:
                continue
            k = map_ippa_row_key(str(row[0]))
            pos_geste = clean_str(row[1], 220)
            anomalies = clean_str(row[2], 260) if len(row) > 2 else ""
            piege = clean_str(row[3], 220) if len(row) > 3 else ""
            if pos_geste:
                onglets[k]["position_patient"] = pos_geste
                onglets[k]["geste_semiologique"] = pos_geste
            if anomalies:
                onglets[k]["signes_positifs_negatifs"].append({
                    "type": "positif",
                    "signe": anomalies,
                    "critere_quantitatif": "",
                    "mecanisme_ou_dd": piege,
                    "piege": piege,
                })

    # 2. Extraire les phrases/points clés de Section 5 + Sections 7/8 et router dans les 5 onglets
    sec5_items = section_points(sec5) + split_sentences(section_text(sec5))[:8]
    sec78_items = section_points(sec7)[:3] + section_points(sec8)[:2]
    all_exam_items = sec5_items + sec78_items

    for sent in all_exam_items:
        snorm = strip_accents(sent)
        matched_keys = [k for k, rx in RE_IPPA_PATTERNS.items() if rx.search(snorm)]
        if not matched_keys:
            matched_keys = ["inspection"]
        is_neg = bool(re.search(r"\b(absence|sans|negatif|normal|elimine|exclut)\b", snorm, re.I))
        for k in matched_keys[:2]:
            existing = {norm_text(x["signe"]) for x in onglets[k]["signes_positifs_negatifs"]}
            cs = clean_str(sent, 240)
            if norm_text(cs) not in existing and len(onglets[k]["signes_positifs_negatifs"]) < 6:
                onglets[k]["signes_positifs_negatifs"].append({
                    "type": "negatif" if is_neg else "positif",
                    "signe": cs,
                    "critere_quantitatif": "",
                    "mecanisme_ou_dd": "Orientation clinique / exclusion de diagnostic différentiel (Sections 5/7/8)." if is_neg else "Signe clinique clé documenté dans la fiche.",
                    "piege": "",
                })

    # 3. Identifier les signes visuels clés à illustrer (pour couplage imagerie v2)
    signes_visuels_cles: List[Dict[str, Any]] = []
    seen_vis: Set[str] = set()
    exam_blob = " ".join(all_exam_items)
    for cat, rx in VISUAL_SIGN_CATEGORIES:
        for m in rx.finditer(strip_accents(exam_blob)):
            term = m.group(0).strip()
            kt = norm_text(term)
            if kt in seen_vis:
                continue
            seen_vis.add(kt)
            ong_target = "manoeuvres_speciales" if cat in ("oculaire_fo", "orl_buccal") and any(w in kt for w in ("fond", "otoscop", "tympan", "papillaire", "retino")) else "inspection"
            signes_visuels_cles.append({
                "onglet_ippa": ong_target,
                "signe": term,
                "categorie_visuelle": cat,
                "description_semiologique": f"Signe observable ({cat.replace('_', ' ')}) recherché à l'examen physique.",
            })
            if len(signes_visuels_cles) >= 8:
                break

    # 4. Coupler les clichés réels de imagerie_ssp_index.json (lesions_ippa[], 0 SVG !)
    seen_urls: Set[str] = set()
    for les in img_ssp.get("lesions_ippa") or []:
        if not isinstance(les, dict):
            continue
        url = str(les.get("url") or les.get("local_ref") or "").strip()
        if not url or is_svg_url(url) or url in seen_urls:
            continue
        seen_urls.add(url)
        ong_k = map_ippa_row_key(str(les.get("onglet_ippa") or les.get("onglet") or "inspection"))
        onglets[ong_k]["galerie_lesions"].append({
            "url": url,
            "titre_signe": clean_str(les.get("titre_signe") or les.get("titre") or "Lésion clinique", 140),
            "description_semiologique": clean_str(les.get("description_semiologique") or ", ".join(les.get("diagnostics") or []), 220),
            "variantes_phototypes_stades": clean_str(les.get("variantes_phototypes_stades") or "", 160),
            "diagnostic_differentiel_visuel": clean_str(les.get("diagnostic_differentiel_visuel") or "", 180),
            "credit_licence": clean_str(f"{les.get('auteur') or ''} ({les.get('licence') or 'Open-Access'})".strip(), 120),
            "source_type": str(les.get("source_type") or "open_access"),
        })

    # 5. Ne JAMAIS griser à tort un onglet documenté (signes ou galerie_lesions)
    non_disc_by_dom = {
        "psy": {"percussion", "auscultation"},
        "dermato": {"percussion", "auscultation"},
        "ophtalmo": {"percussion", "auscultation"},
        "orl": {"percussion"},
    }
    for key, _ in IPPA_KEYS:
        ong = onglets[key]
        if ong["signes_positifs_negatifs"] or ong["galerie_lesions"]:
            ong["non_discriminant"] = False
        elif key in non_disc_by_dom.get(prim_dom, set()):
            ong["non_discriminant"] = True
            ong["motif_non_discriminant"] = f"Temps {ong['titre_onglet']} habituellement non discriminant dans ce domaine, sauf suspicion de comorbidité cardio-pulmonaire ou abdominale."
        else:
            ong["non_discriminant"] = False
            ong["signes_positifs_negatifs"].append({
                "type": "negatif",
                "signe": f"Examen orienté ({ong['titre_onglet']}) normal en l'absence de complication locale ou systémique.",
                "critere_quantitatif": "",
                "mecanisme_ou_dd": "Permet d'exclure une atteinte organique associée ou une complication.",
                "piege": "",
            })

    return {
        "resume_synthetique": first_sentences(section_text(sec5), 2, 260) or "Status clinique structuré selon la séquence IPPA + manœuvres spéciales.",
        "onglets": onglets,
        "signes_visuels_cles": signes_visuels_cles,
    }


# ---------------------------------------------------------------------------
# FENÊTRE #19 — EXPLORATIONS PARACLINIQUES (PAR BUT + 6 DOMAINES DE MODALITÉS)
# ---------------------------------------------------------------------------
LCR_PONCTIONS_KB = [
    {
        "key": "lcr",
        "domains": {"neuro", "infectio"},
        "kws": ("meningit", "encephalit", "ponction lombaire", "lcr", "hemorragie meningee", "guillain", "sclerose en plaques", "bandes oligoclonales"),
        "item": {
            "fluide": "Liquide céphalo-rachidien (LCR — ponction lombaire)",
            "profils": [
                "Bactérien : > 1000 éléments/µL (PNN > 80 %), hypoglycorachie (rapport LCR/sang < 0,4), protéinorachie > 1,0 g/L, lactates > 3,5 mmol/L.",
                "Viral : 10–500 éléments/µL (lymphocytes), glycorachie normale (> 0,5), protéinorachie normale ou modérée (< 1,0 g/L).",
                "Dissociation albumino-cytologique (GBS) : protéinorachie élevée (> 0,45 g/L) avec cellularité normale (< 5/µL).",
            ],
            "criteres_cles": ["Glycémie veineuse concomitante obligatoire", "Culture + Gram + PCR multiplex méningo-encéphalite", "Spectrophotométrie xanthochromie si suspicion HSA"],
            "valeurs_ref_ch": "Cellules < 5/µL ; Protéines 0,15–0,45 g/L ; Glucose > 50–60 % glycémie ; Lactates < 2,1 mmol/L ; Pression d'ouverture 10–20 cmH2O.",
            "pieges": ["Ne jamais retarder l'antibiothérapie IV si suspicion de méningite bactérienne ou nécessité de CT préalable (signes focaux, GCS < 12, immunodépression, crises)."],
        },
    },
    {
        "key": "pleural",
        "domains": {"pneumo", "cardio", "hemato_onco"},
        "kws": ("pleural", "pleuresie", "empyeme", "epanchement pleural", "light", "thoracentese"),
        "item": {
            "fluide": "Liquide pleural (ponction pleurale — critères de Light)",
            "profils": [
                "Exsudat (>= 1 critère de Light : prot pl/sér > 0,5 ; LDH pl/sér > 0,6 ; LDH pl > 2/3 LSN sérique) : infection, néoplasie, EP, connectivite.",
                "Transsudat (aucun critère de Light) : insuffisance cardiaque, cirrhose (hydrothorax), syndrome néphrotique.",
                "Empyème / parapneumonique compliqué : pH < 7,20, glucose < 2,2 mmol/L, LDH > 1000 U/L ou pus franc -> drainage thoracique.",
            ],
            "criteres_cles": ["Mesure concomitante protéines + LDH sériques", "pH pleural sur seringue gazométrique héparinée", "Cytologie + microbiologie (flacons hémocultures)"],
            "valeurs_ref_ch": "pH normal ~7,60 ; Seuil drainage empyème pH < 7,20 ; Gradient albumine sérum-plèvre > 12 g/L si diurétiques (faux exsudat).",
            "pieges": ["Sous diurétiques, un transsudat cardiaque peut être faussement classé exsudat par Light : vérifier le gradient d'albumine (> 12 g/L)."],
        },
    },
    {
        "key": "ascite",
        "domains": {"gastro"},
        "kws": ("ascite", "cirrhose", "saag", "peritonite bacterienne", "paracentese", "hypertension portale"),
        "item": {
            "fluide": "Liquide d'ascite (paracentèse — gradient SAAG)",
            "profils": [
                "SAAG >= 11 g/L (hypertension portale) : cirrhose (prot < 25 g/L), insuffisance cardiaque droite / Budd-Chiari (prot >= 25 g/L).",
                "SAAG < 11 g/L (sans HTP) : carcinose péritonéale, tuberculose péritonéale, pancréatite, syndrome néphrotique.",
                "Péritonite bactérienne spontanée (PBS) : PNN >= 250/µL (0,25 G/L) -> antibiothérapie IV immédiate (ceftriaxone) + albumine IV.",
            ],
            "criteres_cles": ["Numération PNN immédiate + ensemencement au lit du malade en flacons d'hémocultures", "Albumine + protéines totales sériques et ascitiques"],
            "valeurs_ref_ch": "Seuil PBS : PNN >= 250/µL ; Seuil HTP : SAAG >= 11 g/L ; Prévention HRS : albumine 1,5 g/kg J1 puis 1 g/kg J3.",
            "pieges": ["Ne pas attendre le résultat des cultures (souvent négatives) pour traiter une PBS dès PNN >= 250/µL."],
        },
    },
    {
        "key": "synovial",
        "domains": {"rhumato_ortho"},
        "kws": ("arthrite", "monoarthrite", "goutte", "chondrocalcinose", "synovial", "ponction articulaire", "cristaux", "septique"),
        "item": {
            "fluide": "Liquide synovial (ponction articulaire + microscopie polarisée)",
            "profils": [
                "Mécanique : < 2 000 GB/µL (< 25 % PNN), clair, visqueux (arthrose, traumatisme).",
                "Inflammatoire : 2 000–50 000 GB/µL (PR, spondyloarthrite, microcristallin).",
                "Septique : > 50 000 GB/µL (> 90 % PNN), purulent — urgence médico-chirurgicale absolue.",
            ],
            "criteres_cles": ["Cristaux d'urate monosodique (MSU) : aiguilles fortement biréfringentes négatives (goutte)", "Cristaux de pyrophosphate (CPPD) : rhomboïdes faiblement biréfringents positifs (chondrocalcinose)", "Gram + culture avant toute antibiothérapie"],
            "valeurs_ref_ch": "Normal < 200 GB/µL ; Seuil inflammatoire >= 2 000/µL ; Seuil septique suspect >= 50 000/µL (sans exclure si < 50 000).",
            "pieges": ["La présence de cristaux (MSU/CPPD) n'exclut JAMAIS une arthrite septique concomitante : toujours envoyer Gram et culture !"],
        },
    },
    {
        "key": "pericardique",
        "domains": {"cardio"},
        "kws": ("pericardite", "tamponnade", "epanchement pericardique", "pericardiocentese"),
        "item": {
            "fluide": "Liquide péricardique (péricardiocentèse écho-guidée)",
            "profils": [
                "Indiqué en urgence devant une tamponnade (collapsus VD/OD en échocardiographie, pouls paradoxal > 10 mmHg) ou suspicion purulente/néoplasique.",
            ],
            "criteres_cles": ["Cytologie, Gram, cultures bactériennes et mycobactériennes (PCR BK + ADA), biochimie"],
            "valeurs_ref_ch": "Volume physiologique < 50 mL ; tamponnade dépend surtout de la vitesse de constitution.",
            "pieges": ["Un épanchement chronique volumineux peut être bien toléré, tandis qu'un hémopéricarde aigu de 150 mL provoque une tamponnade létale."],
        },
    },
]

GENETIQUE_IMMUNO_KB = [
    ("hemato_onco", "Caryotype, FISH & séquençage NGS somatique/constitutionnel",
     "Classification OMS, stratification pronostique et thérapies ciblées (BCR-ABL, JAK2, FLT3, EGFR/ALK, BRCA1/2) en hémato-oncologie suisse.",
     "Anomalies clonales (translocations, mutations pilotes) ou prédisposition héréditaire (BRCA, Lynch).",
     "LAGH (Loi fédérale sur l'analyse génétique humaine) : consentement éclairé écrit obligatoire, conseil génétique pré- et post-test pour toute analyse constitutionnelle, droit de ne pas savoir."),
    ("rhumato_ortho", "Auto-anticorps ciblés & typage immunologique (AAN, anti-dsDNA, ENA, FR/anti-CCP, ANCA, HLA-B27)",
     "Confirmation des connectivites, polyarthrite rhumatoïde, vascularites à ANCA et spondyloarthrites (uniquement sur probabilité pré-test clinique — Smarter Medicine CH).",
     "Profil d'auto-anticorps spécifiques (anti-CCP haute Sp pour PR ; c-ANCA/PR3 et p-ANCA/MPO pour vascularites ; anti-dsDNA/Sm + C3/C4 bas pour lupus).",
     "Respect de la valeur prédictive positive (ne pas prescrire de panel AAN/HLA-B27 sans syndrome clinique évocateur) ; information LAGH pour les marqueurs génétiques HLA."),
    ("infectio", "PCR multiplex, sérologies ciblées & typage moléculaire de résistance",
     "Identification rapide des pathogènes difficiles à cultiver (virus neurotropes/respiratoires, Mycobactéries PCR GeneXpert + rifampicine, IST Chlamydia/Gonocoque, charge virale VIH/VHB/VHC).",
     "Détection directe d'acides nucléiques (sensibilité élevée précoce) et gènes de résistance (BLSE, carbapénémases, rpoB).",
     "Déclaration obligatoire OFSP (LEp) pour les agents pathogènes listés ; confidentialité renforcée et consentement explicite pour dépistage VIH."),
    ("pediatrie", "CGH-array, panel NGS pédiatrique & dépistage néonatal suisse (Guthrie)",
     "Bilan des malformations, retards globaux du développement, maladies métaboliques héréditaires et mucoviscidose (CFTR) en Suisse.",
     "Variant pathogène constitutionnel ou anomalie métabolique dépistée dès J4 de vie (10 maladies dans le programme suisse).",
     "LAGH art. 16 : protection stricte des mineurs incapables de discernement (analyse présymptomatique différée si aucun bénéfice thérapeutique pédiatrique)."),
    ("cardio", "Panel génétique cardiovasculaire & immunologie ciblée",
     "Cardiomyopathies héréditaires (CMH, DAVD), canalopathies (QT long, Brugada), hypercholestérolémie familiale (LDLR/APOB/PCSK9) et aortopathies (Marfan FBN1).",
     "Identification d'un variant pathogène permettant le dépistage en cascade des apparentés du 1er degré.",
     "LAGH : conseil génétique spécialisé multidisciplinaire obligatoire avant analyse présymptomatique familiale."),
    ("neuro", "Génétique neurodégénérative/neuromusculaire & auto-anticorps anti-neuronaux",
     "Encéphalites auto-immunes (anti-NMDA, anti-LGI1), myasthénie (anti-RACh, anti-MuSK), neuropathies dysimmunitaires (anti-gangliosides) ou maladies héréditaires (Huntington, CMT).",
     "Auto-anticorps sériques/LCR orientant vers une immunothérapie précoce ou confirmation moléculaire ciblée.",
     "LAGH : encadrement strict des tests présymptomatiques pour maladies incurables à révélation tardive (conseil génétique + délai de réflexion)."),
    ("endo_metab", "Auto-anticorps endocriniens & génétique des syndromes néoplasiques (NEM, MODY)",
     "Diabète de type 1 (anti-GAD, IA2, ZnT8), thyroïdites (anti-TPO, TRAK), maladie d'Addison (anti-21-hydroxylase), ou diabète monogénique MODY / NEM1-2 (RET).",
     "Confirmation auto-immune ou mutation germinale conditionnant la chirurgie prophylactique/suivi familial.",
     "LAGH : conseil génétique préalable obligatoire pour toute recherche germinale (RET, MEN1, VHL, SDHx)."),
]

ANAPATH_DOMAIN_KB = {
    "hemato_onco": ("Frottis sanguin / myélogramme & biopsie ganglionnaire ou tumorale (H&E + IHC)",
                    "Frottis sanguin périphérique (schizocytes, blastes/corps d'Auer, sphérocytes, drépanocytes) et histopathologie avec immunohistochimie (CD20, Ki-67, cellules de Reed-Sternberg).",
                    "Réaction leucémoïde, lymphadénite réactionnelle ou artefacts de prélèvement."),
    "gastro": ("Endoscopie digestive (OGD / coloscopie) avec biopsies étagées H&E",
               "Visualisation muqueuse directe (ulcère Forrest, varices, œsophagite/Barrett, polypes/CCR, RCH/Crohn) et histologie (Helicobacter pylori, atrophie villositaire Marsh, dysplasie).",
               "Colite infectieuse/ischémique vs MICI ; gastrite réactionnelle vs néoplasie."),
    "dermato": ("Biopsie cutanée (punch / exérèse) — H&E + Immunofluorescence directe (IFD)",
                "Histologie de la jonction dermo-épidermique (bulles sous-épidermiques vs intra-épidermiques, mélanome indice de Breslow, vascularite leucocytoclasique, dépôts IgG/C3 en IFD).",
                "Eczéma vs psoriasis vs lymphome cutané ; nævus atypique vs mélanome."),
    "nephro_uro": ("Ponction-biopsie rénale (PBR : MO + IF + ME) / cystoscopie",
                   "Glomérulonéphrite à croissants, dépôts mésangiaux d'IgA, amylose (rouge Congo biréfringence vert pomme) ou tumeur urothéliale en cystoscopie.",
                   "Néphropathie diabétique/hypertensive vs glomérulonéphrite primitive ou vascularite."),
    "pneumo": ("Bronchoscopie souple (LBA + biopsies bronchiques / EBUS-TBNA)",
               "Granulomes épithélioïdes non caséeux (sarcoïdose) vs nécrose caséeuse (tuberculose), cytologie maligne ou documentation infectieuse opportuniste (LBA).",
               "Carcinome bronchique vs tuberculose vs pneumopathie organisée."),
    "obgyn": ("Colposcopie / frottis cervico-utérin (Pap + HPV) & biopsie endométriale/mammaire",
              "Classification Bethesda (LSIL/HSIL), histologie endométriale (hyperplasie atypique/adénocarcinome) ou microbiopsie mammaire (récepteurs ER/PR, HER2, Ki-67).",
              "Lésion inflammatoire bénigne vs néoplasie intra-épithéliale ou invasive."),
    "rhumato_ortho": ("Biopsie ciblée (artère temporale, glandes salivaires, muscle, synoviale)",
                      "Artérite gigantocellulaire (infiltrat granulomateux + cellules géantes, fragmentation limitante élastique interne) ou myosite inflammatoire.",
                      "Atteinte segmentaire (faux négatif biopsique) imposant une longueur suffisante (> 1–1,5 cm pour l'artère temporale)."),
}


def build_fenetre_19(
    fiche: Dict[str, Any],
    tables: Dict[str, List[Dict[str, Any]]],
    domains: List[str],
    code: str,
    full_norm: str,
    fiche_tokens: Set[str],
    syndromes_bio: List[Dict[str, Any]],
    explorations_175: List[Dict[str, Any]],
    img_ssp: Dict[str, Any],
) -> Dict[str, Any]:
    meta = fiche.get("meta") or {}
    titre = clean_str(meta.get("titre") or meta.get("nom_francais") or "", 140)
    sec9 = get_section_by_point(fiche, 9)
    sec9_norm = norm_text(section_text(sec9))

    # --- AXE A : PAR BUT (Fenêtre 3 + Section 9) ---
    prem_int: List[Dict[str, Any]] = []
    gold_std: List[Dict[str, Any]] = []
    alt_2_3: List[Dict[str, Any]] = []
    retent: List[Dict[str, Any]] = []
    complic: List[Dict[str, Any]] = []

    for t in tables["f3_explo"]:
        for idx, row in enumerate(t.get("lignes") or []):
            if not isinstance(row, list) or len(row) < 2:
                continue
            ex_name = clean_str(row[0], 110)
            signe = clean_str(row[1], 180)
            seuil = clean_str(row[2], 180) if len(row) > 2 else ""
            orient = clean_str(row[3], 180) if len(row) > 3 else ""
            low_row = norm_text(f"{ex_name} {signe} {orient}")
            entry = {
                "examen": ex_name,
                "critere_recherche": signe,
                "seuil_ou_signe": seuil,
                "justification_smarter_medicine": orient,
            }
            if any(w in low_row for w in ("gold standard", "reference", "confirmation", "biopsie", "histolog", "coronarograph", "angio-ct", "irm")):
                gold_std.append(entry)
            elif any(w in low_row for w in ("retentissement", "gravite", "fonction renale", "lactate", "gazometr", "bilan hepatique")):
                retent.append({"examen": ex_name, "critere_recherche": signe, "seuil_ou_signe": seuil})
            elif any(w in low_row for w in ("complication", "perforation", "abces", "metastase", "epanchement")):
                complic.append({"examen": ex_name, "critere_recherche": signe, "seuil_ou_signe": seuil})
            elif idx >= 3 and len(prem_int) >= 2:
                alt_2_3.append({
                    "rang": "2e_intention",
                    "examen": ex_name,
                    "limitation_clinique": orient or "Recours si doute diagnostique ou contre-indication à la 1re intention.",
                    "critere_recherche": signe,
                })
            else:
                prem_int.append(entry)

    # Compléter depuis Section 9 points_cles si besoin
    for pc in section_points(sec9):
        low = norm_text(pc)
        ex_short = clean_str(pc.split(":")[0] if ":" in pc else pc, 95)
        if not prem_int or (len(prem_int) < 2 and any(w in low for w in ("1re intention", "premiere", "initial", "bilan", "ecg", "rx", "echo", "nfs", "crp"))):
            prem_int.append({
                "examen": ex_short,
                "critere_recherche": pc,
                "seuil_ou_signe": "",
                "justification_smarter_medicine": "Examen ciblé selon probabilité pré-test (Section 9).",
            })
        elif not gold_std and any(w in low for w in ("gold", "reference", "confirm", "irm", "ct", "biopsie", "endoscop")):
            gold_std.append({
                "examen": ex_short,
                "critere_recherche": pc,
                "seuil_ou_signe": "",
                "justification_smarter_medicine": "Examen de référence diagnostique.",
            })
        elif not retent and any(w in low for w in ("retentissement", "severite", "gravite", "fonction", "organe")):
            retent.append({"examen": ex_short, "critere_recherche": pc, "seuil_ou_signe": ""})
        elif not complic and any(w in low for w in ("complication", "extension", "bilan d extension")):
            complic.append({"examen": ex_short, "critere_recherche": pc, "seuil_ou_signe": ""})

    # --- AXE B : 6 DOMAINES DE MODALITÉS ---
    # 1. Biologie sanguine, gazométrie & urines / sédiment (45 syndromes SI suisses)
    scored_sb: List[Tuple[int, Dict[str, Any]]] = []
    for s in syndromes_bio:
        sc = 0
        if code in s["_ssp_set"]:
            sc += 8
        overlap = len(fiche_tokens & s["_tokens"])
        sc += overlap * 2
        if sc >= 4:
            scored_sb.append((sc, s))
    scored_sb.sort(key=lambda x: (-x[0], x[1]["id"]))
    top_sb = [s for _, s in scored_sb[:3]]

    syn_bio_out = []
    bio_si_list: List[Dict[str, str]] = []
    gazo_list: List[Dict[str, str]] = []
    urines_list: List[Dict[str, str]] = []
    for s in top_sb:
        seuils = s.get("seuils_decisionnels_ch") or {}
        if isinstance(seuils, dict):
            seuil_txt = " ; ".join(f"{k}: {clean_str(v, 70)}" for k, v in list(seuils.items())[:2])
        else:
            seuil_txt = clean_str(seuils, 150)
        syn_bio_out.append({
            "id": s["id"],
            "syndrome": s["syndrome"],
            "parametres_constitutifs": clean_str(s.get("parametres_constitutifs"), 160),
            "seuils_suisses_si": seuil_txt,
            "diagnostics_associes": clean_str((s.get("diagnostics_associes") or [])[:3], 150),
            "pieges": clean_str((s.get("pieges_preanalytiques_et_cliniques") or [])[:1], 150),
            "smarter_medicine_ch": clean_str(s.get("smarter_medicine_ch"), 140),
        })
        fam = str(s.get("famille_biologie") or "")
        if "acide-base" in fam or "gaz" in norm_text(s["syndrome"]):
            gazo_list.append({"parametre": s["syndrome"], "seuil_si_ch": seuil_txt})
        elif "urines" in fam or "urinaire" in norm_text(s["syndrome"]):
            urines_list.append({"parametre": s["syndrome"], "seuil_si_ch": seuil_txt})
        else:
            bio_si_list.append({"parametre": s["syndrome"], "seuil_si_ch": seuil_txt})

    if any(k in sec9_norm for k in ("gazometrie", "gdsa", "ph", "paco2", "lactate", "bicarbonate")) and not gazo_list:
        gazo_list.append({"parametre": "Gazométrie artérielle/veineuse (SI CH)", "seuil_si_ch": "pH 7,35–7,45 ; PaCO2 4,7–6,0 kPa ; HCO3- 22–26 mmol/L ; lactates < 2,0 mmol/L", "interpretation": "Évalue l'équilibre acido-basique, l'oxygénation et l'hypoperfusion tissulaire."})
    if any(k in sec9_norm for k in ("stix", "bandelette", "sediment", "uroculture", "proteinurie", "hematurie", "ecbu")) and not urines_list:
        urines_list.append({"parametre": "Bandelette & sédiment urinaire (SI CH)", "seuil_si_ch": "Leucocytes, nitrites, érythrocytes dysmorphiques/cylindres, rapport albumine/créatinine", "interpretation": "Oriente entre infection urinaire, atteinte glomérulaire ou tubulo-interstitielle."})

    # 2. LCR & Liquides de ponction / Épanchements
    lcr_items: List[Dict[str, Any]] = []
    for entry in LCR_PONCTIONS_KB:
        if any(k in full_norm for k in entry["kws"]):
            lcr_items.append(entry["item"])
    # Ajouter syndromes famille 14_lcr si rattachés au SSP
    for s in top_sb:
        if s.get("famille_biologie") == "14_lcr_liquides_de_ponction" and not lcr_items:
            lcr_items.append({
                "fluide": s["syndrome"],
                "profils": [clean_str(s.get("parametres_constitutifs"), 220)],
                "criteres_cles": [clean_str(s.get("seuils_decisionnels_ch"), 200)],
                "valeurs_ref_ch": "Unités SI suisses.",
                "pieges": [clean_str(s.get("pieges_preanalytiques_et_cliniques"), 180)],
            })

    # 3. Imagerie RX · CT · IRM · Écho/Doppler · Scintigraphie · TEP-Positons
    # Note: fenetres-cliniques.js v2 fusionne automatiquement paires_imagerie[] et medias_paracliniques_v2[]
    # depuis imagerie_ssp_index.json par code SSP -> inutile de dupliquer les gros objets sur chaque DX.n !
    paires_img_count = len(img_ssp.get("paires_imagerie") or [])
    medias_v2 = img_ssp.get("medias_paracliniques_v2") or []
    positons_media = [
        m for m in medias_v2
        if isinstance(m, dict)
        and (m.get("sous_modalite") or m.get("categorie")) in ("positons", "medecine_nucleaire_tep")
    ]

    img_recs: List[Dict[str, Any]] = []
    for mod, rx_mod, smart in [
        ("Radiographie standard (RX)", r"\b(radiographie|rx\b|cliche thorac|cliche standard)\b", "1re intention rapide, faible dose ORaP si indication validée."),
        ("Échographie / Écho-Doppler (US)", r"\b(echographie|echo.?doppler|ultrason|fast|ett|echocardiograph)\b", "Non irradiante (privilégiée en pédiatrie et grossesse) ; opérateur-dépendante."),
        ("Scanner (CT / Angio-CT)", r"\b(scanner|ct\b|tdm|tomodensitometr|angio.?ct)\b", "Justifier l'irradiation (ORaP) et vérifier le DFGe avant produit de contraste iodé."),
        ("IRM", r"\b(irm\b|imagerie par resonance)\b", "Gold standard tissus mous/neuro/ostéo-articulaire sans radiation ionisante ; vérifier contre-indications ferromagnétiques."),
        ("Scintigraphie / TEP-FDG / Médecine nucléaire", r"\b(tep|pet|scintigraphie|psma|dotatate|medecine nucleaire)\b", "Bilan d'extension oncologique, vascularite des gros vaisseaux, sarcoïdose, ou scintigraphie V/Q si CI à l'iode/grossesse."),
    ]:
        if re.search(rx_mod, sec9_norm, re.I):
            img_recs.append({
                "modalite": mod,
                "indication": f"Indiquée dans le bilan de {titre} (Section 9).",
                "signes_cles": first_sentences(section_text(sec9), 1, 200),
                "smarter_medicine_ch": smart,
            })

    # 4. Endoscopie, Anatomopathologie & Frottis
    endo_anapath_items: List[Dict[str, Any]] = []
    scored_endo: List[Tuple[int, Dict[str, Any]]] = []
    scored_fonc: List[Tuple[int, Dict[str, Any]]] = []
    for e in explorations_175:
        sc = (8 if code in e["_ssp_set"] else 0) + len(fiche_tokens & e["_tokens"]) * 2
        if sc < 4:
            continue
        if e.get("categorie_modalite") == "endoscopie":
            scored_endo.append((sc, e))
        else:
            scored_fonc.append((sc, e))

    scored_endo.sort(key=lambda x: (-x[0], x[1]["id"]))
    for _, e in scored_endo[:3]:
        ong = e.get("onglets_symetriques_19") or {}
        endo_anapath_items.append({
            "modalite": "Endoscopie",
            "titre": e["nom"],
            "signes_pathognomoniques": clean_str(ong.get("onglet_4_anomalies_courbes_syndromes"), 240),
            "diagnostic_differentiel": clean_str(ong.get("onglet_1_indication_hierarchie"), 200),
            "url_image": "",
            "legende": clean_str(ong.get("onglet_3_trace_aspect_normal_semiologie"), 180),
            "credit_licence": "",
        })

    # Enrichir anapath/frottis si domaine pertinent ou mention explicite en Section 9
    prim_dom = domains[0] if domains else ""
    if prim_dom in ANAPATH_DOMAIN_KB and (
        any(w in full_norm for w in ("biopsie", "histolog", "anapath", "frottis", "cytolog", "cancer", "lymphome", "leucemie", "anemie", "tumeur", "ulcere", "polype", "bulle", "glomerulonephrite"))
        or prim_dom in ("hemato_onco", "dermato")
    ):
        mod_a, sig_a, dd_a = ANAPATH_DOMAIN_KB[prim_dom]
        endo_anapath_items.append({
            "modalite": "Anatomopathologie / Frottis",
            "titre": mod_a,
            "signes_pathognomoniques": sig_a,
            "diagnostic_differentiel": dd_a,
            "url_image": "",
            "legende": f"Confirmation histopathologique/cytologique ciblée dans {titre}.",
            "credit_licence": "",
        })

    # Intégrer médias v2 anapath_frottis / endoscopie s'ils existent dans imagerie_ssp_index.json
    for m in medias_v2:
        cat_m = (m.get("sous_modalite") or m.get("categorie") or "") if isinstance(m, dict) else ""
        if isinstance(m, dict) and cat_m in ("anapath_frottis", "anapath_biopsie_frottis", "endoscopie", "sediment_cristaux"):
            url = str(m.get("url") or "").strip()
            if url and not is_svg_url(url):
                endo_anapath_items.append({
                    "modalite": cat_m,
                    "titre": clean_str(m.get("titre") or "Cliché paraclinique", 140),
                    "signes_pathognomoniques": clean_str(m.get("legende") or m.get("description") or "", 220),
                    "diagnostic_differentiel": "",
                    "url_image": url,
                    "legende": clean_str(m.get("legende") or "", 180),
                    "credit_licence": clean_str(m.get("credit_licence") or m.get("licence") or "Open-Access", 100),
                })

    # 5. Explorations Fonctionnelles & Tracés
    scored_fonc.sort(key=lambda x: (-x[0], x[1]["id"]))
    fonc_items: List[Dict[str, Any]] = []
    traces_v2 = [
        m for m in medias_v2
        if isinstance(m, dict)
        and (m.get("sous_modalite") or m.get("categorie")) in ("traces_fonctionnels", "fonctionnel_traces")
        and not is_svg_url(m.get("url", ""))
    ]
    for idx, (_, e) in enumerate(scored_fonc[:3]):
        ong = e.get("onglets_symetriques_19") or {}
        tr_media = traces_v2[idx] if idx < len(traces_v2) else {}
        fonc_items.append({
            "examen": e["nom"],
            "indications": clean_str(ong.get("onglet_1_indication_hierarchie"), 160),
            "lecture_pas_a_pas": [
                clean_str(ong.get("onglet_2_technologie_principe"), 140),
                clean_str(ong.get("onglet_3_trace_aspect_normal_semiologie"), 140),
            ],
            "anomalies_cles": [clean_str(ong.get("onglet_4_anomalies_courbes_syndromes"), 180)],
            "url_trace": str(tr_media.get("url") or ""),
            "legende": clean_str(tr_media.get("legende") or "", 140),
            "credit_licence": clean_str(tr_media.get("credit_licence") or "", 80),
        })

    # 6. Génétique, Biologie Moléculaire & Immunologie CH (LAGH)
    gen_items: List[Dict[str, Any]] = []
    for dom_k, tech, indic, res, lagh in GENETIQUE_IMMUNO_KB:
        if dom_k in domains or any(w in full_norm for w in ("genetique", "hereditaire", "familial", "caryotype", "ngs", "pcr", "auto-anticorps", "hla", "lagh", "mutation")):
            if dom_k in domains:
                gen_items.append({
                    "technique": tech,
                    "indication_ch": indic,
                    "resultat_cle": res,
                    "cadre_lagh": lagh,
                })
        if len(gen_items) >= 2:
            break

    return {
        "par_but": {
            "diagnostique": {
                "premiere_intention": prem_int[:4],
                "gold_standard": gold_std[:3],
                "alternatives_2e_3e_intention": alt_2_3[:3],
            },
            "retentissement": retent[:3],
            "complications": complic[:3],
        },
        "biologie_urines": {
            "pertinent": bool(syn_bio_out or bio_si_list or gazo_list or urines_list),
            "bio_si": bio_si_list[:4],
            "gazometrie": gazo_list[:2],
            "urines_sediment": urines_list[:2],
            "syndromes_biologiques": syn_bio_out,
        },
        "lcr_ponctions": {
            "pertinent": bool(lcr_items),
            "items": lcr_items[:2],
        },
        "imagerie_positons": {
            "pertinent": bool(paires_img_count or img_recs or positons_media),
            "nb_paires_index_ssp": paires_img_count,
            "positons_medecine_nucleaire": positons_media[:3],
            "modalites_recommandees": img_recs[:4],
        },
        "endoscopie_anapath_frottis": {
            "pertinent": bool(endo_anapath_items),
            "items": endo_anapath_items[:3],
        },
        "explorations_fonctionnelles_traces": {
            "pertinent": bool(fonc_items),
            "items": fonc_items[:3],
        },
        "genetique_immunologie_lagh": {
            "pertinent": bool(gen_items),
            "items": gen_items[:2],
        },
    }


# ---------------------------------------------------------------------------
# FENÊTRE #20 — PRISE EN CHARGE GLOBALE & 19 DISCIPLINES TRANSVERSALES (A→S)
# ---------------------------------------------------------------------------
def build_fenetre_20(
    fiche: Dict[str, Any],
    tables: Dict[str, List[Dict[str, Any]]],
    domains: List[str],
    code: str,
    fiche_tokens: Set[str],
    lecons_trans: List[Dict[str, Any]],
) -> Dict[str, Any]:
    meta = fiche.get("meta") or {}
    titre = clean_str(meta.get("titre") or meta.get("nom_francais") or "", 140)
    urgence = str(meta.get("urgence") or "semi-urgent").lower()
    sec6 = get_section_by_point(fiche, 6)
    sec10 = get_section_by_point(fiche, 10)
    sec11 = get_section_by_point(fiche, 11)
    sec12 = get_section_by_point(fiche, 12)
    sec13 = get_section_by_point(fiche, 13)

    # 1. Buts majeurs en tête + Filière
    buts_majeurs: List[Dict[str, Any]] = []
    for idx, pc in enumerate((section_points(sec10)[:2] + section_points(sec11)[:2])[:4], start=1):
        buts_majeurs.append({
            "priorite": idx,
            "objectif": clean_str(pc.split(":")[0] if ":" in pc else pc, 110),
            "detail": pc,
        })
    if not buts_majeurs:
        buts_majeurs.append({
            "priorite": 1,
            "objectif": f"Stabiliser et traiter la cause de {titre}",
            "detail": first_sentences(section_text(sec10), 2, 240),
        })

    hosp_crit = section_points(sec6)[:3] or ["Instabilité hémodynamique, respiratoire ou neurologique (ABCDE)", "Impossibilité de prise en charge ambulatoire sécurisée ou comorbidités sévères"]
    amb_crit = [
        "Patient stable sans drapeau rouge vital ni critère de gravité",
        "Compréhension des consignes de reconsultation (safety-netting) et suivi médecin de famille organisé",
    ]
    unite_cible = (
        "Urgences / Soins continus (IMC) ou USI selon gravité ABCDE"
        if any(w in urgence for w in ("immediat", "urgent", "vital"))
        else "Prise en charge ambulatoire (médecin de famille / spécialiste) ou hospitalisation si critère de gravité"
    )

    # 2. Mesures générales (séparées de la pharmacologie) + Pharma Suisse (Amb vs Hosp)
    mesures_generales: List[Dict[str, Any]] = []
    for t in tables["f2_nonpharma"]:
        for row in (t.get("lignes") or [])[:3]:
            if isinstance(row, list) and len(row) >= 2:
                mesures_generales.append({
                    "categorie": clean_str(row[0], 80),
                    "mesure": clean_str(row[1], 180),
                    "detail": clean_str(row[3] if len(row) > 3 else (row[2] if len(row) > 2 else ""), 180),
                })
    if not mesures_generales:
        mesures_generales.append({
            "categorie": "Mesures générales & éducation thérapeutique",
            "mesure": first_sentences(section_text(sec10), 1, 200) or "Information claire du patient, hygiène de vie ciblée et réévaluation programmée.",
            "detail": first_sentences(section_text(sec11), 1, 180),
        })

    pharma_amb: List[Dict[str, Any]] = []
    pharma_hosp: List[Dict[str, Any]] = []
    for pk in fiche.get("fiches_pkpd") or []:
        if not isinstance(pk, dict):
            continue
        poso = clean_str(pk.get("posologie_suisse") or pk.get("posologie") or "", 220)
        line = {
            "dci": clean_str(pk.get("molecule") or pk.get("dci") or "", 100),
            "specialite_ch": clean_str(pk.get("nom_commercial_suisse") or "", 80),
            "dose_posologie": poso,
            "voie": "IV / Hosp." if re.search(r"\b(iv|intraveineu|perfus|hospitalier)\b", poso, re.I) else "PO / Amb.",
            "duree": "",
            "adaptations_ch": clean_str(pk.get("adaptations_posologiques") or "", 180),
            "ref_aips": clean_str(pk.get("aips_numero") or "Compendium / Swissmedic", 80),
        }
        if not line["dci"]:
            continue
        if "IV" in line["voie"]:
            pharma_hosp.append(line)
        else:
            pharma_amb.append(line)

    # Compléter depuis Fenêtre 1 (protocole thérapeutique) si pkpd vide
    if not pharma_amb and not pharma_hosp:
        for t in tables["f1_pharma"]:
            for row in (t.get("lignes") or [])[:4]:
                if isinstance(row, list) and len(row) >= 2:
                    sit = clean_str(row[0], 90)
                    l1 = clean_str(row[1], 220)
                    entry = {
                        "dci": sit,
                        "specialite_ch": "",
                        "dose_posologie": l1,
                        "voie": "IV / Hosp." if re.search(r"\b(iv|hospital|usi|urgenc)\b", f"{sit} {l1}", re.I) else "PO / Amb.",
                        "duree": "",
                        "adaptations_ch": clean_str(row[2] if len(row) > 2 else "", 180),
                        "ref_aips": "Référentiel thérapeutique CH (Fenêtre 1)",
                    }
                    if "IV" in entry["voie"]:
                        pharma_hosp.append(entry)
                    else:
                        pharma_amb.append(entry)

    # 3. Non-Pharma OPAS + Croisement exhaustif 19 disciplines transversales (A→S)
    opas_list: List[Dict[str, Any]] = []
    for t in tables["f2_nonpharma"]:
        for row in (t.get("lignes") or [])[:4]:
            if isinstance(row, list) and len(row) >= 2:
                opas_list.append({
                    "article_opas": clean_str(row[1], 120),
                    "discipline": clean_str(row[0], 100),
                    "indication": clean_str(row[2] if len(row) > 2 else row[1], 180),
                })

    # Score les 228 leçons transversales (19 disciplines A->S) pour cette fiche
    dom_set = set(domains)
    best_by_letter: Dict[str, Tuple[int, Dict[str, Any]]] = {}
    direct_matches: List[Tuple[int, Dict[str, Any]]] = []
    for lec in lecons_trans:
        sc = 0
        is_direct = code in lec["liens_ssp"]
        if is_direct:
            sc += 15
        if dom_set & DISCIPLINE_DOMAIN_AFFINITY.get(lec["code_discipline"], set()):
            sc += 3
        overlap = len(fiche_tokens & lec["_tokens"])
        sc += overlap * 2
        if is_direct:
            direct_matches.append((sc, lec))
        prev = best_by_letter.get(lec["code_discipline"])
        if prev is None or sc > prev[0]:
            best_by_letter[lec["code_discipline"]] = (sc, lec)

    # Construire une sélection ciblée (6 à 8 angles couvrant fréquents + rares haut rendement EFMH)
    selected_lecons: List[Dict[str, Any]] = []
    seen_lids: Set[str] = set()
    # D'abord les liensSSP directs (max 4)
    direct_matches.sort(key=lambda x: (-x[0], x[1]["id"]))
    for _, lec in direct_matches[:4]:
        if lec["id"] not in seen_lids:
            seen_lids.add(lec["id"])
            selected_lecons.append(lec)
    # Ensuite compléter avec les meilleures disciplines complémentaires (A..S) jusqu'à 7 angles distincts
    ranked_letters = sorted(best_by_letter.values(), key=lambda x: (-x[0], x[1]["code_discipline"]))
    for sc, lec in ranked_letters:
        if len(selected_lecons) >= 7:
            break
        if lec["id"] not in seen_lids and sc >= 3:
            seen_lids.add(lec["id"])
            selected_lecons.append(lec)

    angles_trans: List[Dict[str, Any]] = []
    for lec in selected_lecons:
        freq = DISCIPLINE_FREQ_DEFAULT.get(lec["code_discipline"], "rare_haut_rendement")
        angles_trans.append({
            "code_discipline": lec["code_discipline"],
            "discipline": lec["discipline"],
            "frequence": freq,
            "titre_angle": lec["titre"],
            "application_clinique_ch": clean_str(lec["application_clinique_ch"], 165),
            "base_legale_ou_ref_ch": lec["base_legale_ou_ref_ch"],
            "piege_examen": clean_str(lec["piege_examen"], 150),
            "lecon_id": lec["id"],
        })
    angles_trans.sort(key=lambda x: (0 if x["frequence"] == "frequent" else 1, x["code_discipline"]))

    # 4. Surveillance & escalade (Sections 12 & 13)
    surv_clin = [
        {
            "parametre": clean_str(pc.split(":")[0] if ":" in pc else pc, 95),
            "frequence": "Selon gravité clinique et réponse initiale",
            "signe_alerte": pc,
        }
        for pc in section_points(sec13)[:3]
    ]
    surv_bio = [
        {
            "marqueur": clean_str(pc.split(":")[0] if ":" in pc else pc, 95),
            "cinetique_attendue": pc,
            "toxicite_a_guetter": "Surveillance tolérance thérapeutique et fonction rénale/hépatique selon traitement.",
        }
        for pc in section_points(sec12)[:2]
    ]
    escalade = [
        {
            "seuil_objectif": clean_str(pc, 140),
            "action_escalade": "Réévaluation médicale urgente, avis spécialisé / transfert IMC ou USI.",
        }
        for pc in section_points(sec6)[:2]
    ]

    # 5. Critères & Checklist de sortie CH
    checklist_ch = [
        {
            "id": "ch-1",
            "categorie": "Documentation & DEP (LDEP)",
            "item": "Lettre de sortie structurée + plan de médication remis au patient et transmis au médecin de famille (eMediplan / DEP).",
            "base_ch": "LDEP / LAMal",
            "detail": f"Diagnostic retenu ({meta.get('cim') or 'CIM-10'}), examens effectués, résultats en attente et rendez-vous de suivi.",
        },
        {
            "id": "ch-2",
            "categorie": "Ordonnance & Sécurité médicamenteuse",
            "item": "Ordonnance complète (posologie, durée, adaptations rénales/interactions) et vérification de la compréhension du patient.",
            "base_ch": "Swissmedic / Compendium CH",
            "detail": "Signaler explicitement les traitements arrêtés ou modifiés par rapport au traitement habituel.",
        },
        {
            "id": "ch-3",
            "categorie": "Assurances & Réseau CH",
            "item": "Certificat d'incapacité de travail (LAMal vs LAA si accident), prescription OPAS (physio/Spitex) et évaluation de l'aptitude à la conduite (LCR) si pertinent.",
            "base_ch": "LAMal / LAA / OPAS / LCR",
            "detail": "Vérifier l'autonomie à domicile et le réseau d'aide (Spitex, proches aidants, ligues de santé).",
        },
        {
            "id": "ch-4",
            "categorie": "Safety-netting",
            "item": "Consignes écrites et orales des signes d'alarme imposant une reconsultation urgente (144 si détresse vitale).",
            "base_ch": "Qualité & Sécurité CH",
            "detail": f"Vérification par teach-back des drapeaux rouges spécifiques à {titre}.",
        },
    ]

    return {
        "filiere_et_buts": {
            "buts_majeurs": buts_majeurs,
            "filiere_orientation": {
                "ambulatoire_criteres": amb_crit,
                "hospitalisation_criteres": hosp_crit,
                "unite_cible": unite_cible,
            },
        },
        "mesures_generales_et_pharma": {
            "mesures_generales": mesures_generales[:4],
            "pharmacologie_suisse": {
                "ambulatoire": pharma_amb[:5],
                "hospitalier": pharma_hosp[:5],
            },
        },
        "non_pharma_social_droit_ch": {
            "reeducation_therapies_opas": opas_list[:4],
            "aide_sociale_reseau": [
                {"acteur": "Médecin de famille & Spitex", "role": "Coordination du suivi ambulatoire, observance et maintien à domicile."},
                {"acteur": "Service social hospitalier / Ligues de santé CH", "role": "Soutien socio-administratif, réinsertion et accompagnement des proches aidants."},
            ],
            "assurances_sociales_ch": [
                {"regime": "LAMal / LAA / AI", "demarche": "Distinction maladie (LAMal) vs accident (LAA/SUVA) ; détection précoce AI si incapacité prolongée (> 30 jours)."},
            ],
            "droit_ethique_suisse": [
                {"base_legale": "Art. 321 CP & CC (consentement éclairé)", "application": "Secret médical, capacité de discernement, directives anticipées et représentation thérapeutique."},
            ],
            "angles_transversaux_19_disciplines": angles_trans,
        },
        "surveillance_et_escalade": {
            "surveillance_clinique": surv_clin,
            "surveillance_bio_paraclinique": surv_bio,
            "trajectoire_favorable": first_sentences(section_text(sec13), 1, 220) or "Amélioration clinique progressive sans signe d'alerte ni complication.",
            "seuils_escalade_usi": escalade,
        },
        "criteres_et_checklist_sortie_ch": {
            "criteres_objectifs_sortie": [
                "Stabilité hémodynamique et respiratoire durable (>= 24 h si hospitalisé)",
                "Tolérance orale satisfaisante et antalgie/traitement relais maîtrisé",
                "Plan de suivi ambulatoire et sécurité à domicile confirmés",
            ],
            "checklist_sortie_ch": checklist_ch,
            "signes_reconsultation_urgente": section_points(sec6)[:3] or ["Aggravation des symptômes, fièvre élevée persistante, dyspnée, malaise ou confusion"],
            "premier_controle": "Contrôle clinique chez le médecin de famille ou en consultation spécialisée selon délai adapté à la gravité (48–72 h si aigu, 1–4 semaines si subaigu/chronique).",
        },
    }


# ---------------------------------------------------------------------------
# PIPELINE PRINCIPAL (248 SSP / 4 223 FICHES)
# ---------------------------------------------------------------------------
def main() -> int:
    t0 = time.time()
    print("[Chantier 2] Chargement des 4 bases autorisées (NON-QCM)...")
    syndromes_bio = load_syndromes_bio()
    explorations_175 = load_explorations_175()
    lecons_trans = load_lecons_transversales()
    imagerie_idx = load_imagerie_index()
    print(
        f"  OK: {len(syndromes_bio)} syndromes SI | {len(explorations_175)} explorations | "
        f"{len(lecons_trans)} leçons transversales (19 disciplines) | {len(imagerie_idx)} SSP imagerie"
    )

    # Inventaire des 248 dossiers SSP Master (lecture seule stricte, 0 QCM)
    ssp_dirs: Dict[str, Tuple[pathlib.Path, List[pathlib.Path]]] = {}
    for root, dirs, files in os.walk(MASTER_SSP_ROOT):
        dirs[:] = [
            d for d in dirs
            if not d.startswith("_") and not any(tok in d.lower() for tok in FORBIDDEN_PATH_TOKENS)
        ]
        jfs = sorted(
            pathlib.Path(root) / f
            for f in files
            if f.endswith(".json")
            and ("Phase_A" in f or "DX" in f)
            and not any(tok in f.lower() for tok in FORBIDDEN_PATH_TOKENS)
        )
        if jfs:
            code = extract_canonical_code(pathlib.Path(root))
            ssp_dirs[code] = (pathlib.Path(root), jfs)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    total_ssp = 0
    total_fiches = 0
    total_bytes = 0
    stats = collections.Counter()

    def process_ssp(code: str) -> Tuple[str, int, int, collections.Counter]:
        _, fiche_paths = ssp_dirs[code]
        img_ssp = imagerie_idx.get(code, {})
        shard_fiches: Dict[str, Any] = {}
        ssp_num = ""
        ssp_titre = str(img_ssp.get("titre") or "")
        local_stats: collections.Counter = collections.Counter()

        for fp in fiche_paths:
            fiche = safe_load_json(fp)
            fiche_key = fp.stem  # Phase_A, DX.1, DX.2, ...
            meta = fiche.get("meta") or {}
            if not ssp_num and meta.get("ssp"):
                ssp_num = str(meta.get("ssp"))
            if not ssp_titre and meta.get("nom_francais"):
                ssp_titre = str(meta.get("nom_francais"))

            # Texte normalisé compact (titre + nom + points clés + résumés) pour scoring rapide
            pts_all = [
                " ".join(s.get("points_cles") or [])
                for s in (fiche.get("sections") or [])
                if isinstance(s, dict)
            ]
            full_text = " ".join([
                str(meta.get("titre") or ""),
                str(meta.get("nom_francais") or ""),
                " ".join(pts_all),
                first_sentences(section_text(get_section_by_point(fiche, 4)), 2, 300),
                first_sentences(section_text(get_section_by_point(fiche, 9)), 2, 300),
            ])
            full_norm = norm_text(full_text)
            fiche_tokens = tokenize(full_norm)
            domains = detect_domains(meta, full_norm, code)
            tables = classify_tableaux(fiche)

            f17 = build_fenetre_17(fiche, tables, domains)
            f18 = build_fenetre_18(fiche, tables, domains, img_ssp)
            f19 = build_fenetre_19(
                fiche, tables, domains, code, full_norm, fiche_tokens,
                syndromes_bio, explorations_175, img_ssp,
            )
            f20 = build_fenetre_20(fiche, tables, domains, code, fiche_tokens, lecons_trans)

            shard_fiches[fiche_key] = {
                "titre": clean_str(meta.get("titre") or fiche_key, 160),
                "cim": str(meta.get("cim") or ""),
                "urgence": str(meta.get("urgence") or ""),
                "domaines": domains,
                "anamnese_syndromes": f17,
                "examen_physique_ippa": f18,
                "explorations_paracliniques": f19,
                "prise_en_charge_globale": f20,
            }
            if f17["triplets_questions"]:
                local_stats["f17_triplets"] += 1
            if f17["variantes_atypiques_terrains"]:
                local_stats["f17_variantes"] += 1
            if any(o["galerie_lesions"] for o in f18["onglets"].values()):
                local_stats["f18_avec_photos"] += 1
            if f19["biologie_urines"]["syndromes_biologiques"]:
                local_stats["f19_synbio"] += 1
            if f19["explorations_fonctionnelles_traces"]["items"]:
                local_stats["f19_fonc"] += 1
            if f20["non_pharma_social_droit_ch"]["angles_transversaux_19_disciplines"]:
                local_stats["f20_trans"] += 1

        shard = {
            "schema": "efmh-fenetres-ssp-v2",
            "code": code,
            "ssp": ssp_num,
            "titre": ssp_titre,
            "nb_fiches": len(shard_fiches),
            "fiches": shard_fiches,
        }
        out_path = OUTPUT_DIR / f"{code}.json"
        payload = json.dumps(shard, ensure_ascii=False, separators=(",", ":"))
        out_path.write_text(payload, encoding="utf-8")
        return code, len(shard_fiches), len(payload.encode("utf-8")), local_stats

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for _, nf, nb, lstats in ex.map(process_ssp, sorted(ssp_dirs.keys())):
            total_ssp += 1
            total_fiches += nf
            total_bytes += nb
            stats.update(lstats)

    dt = time.time() - t0
    print(
        f"[DONE] {total_ssp} shards SSP générés ({total_fiches} fiches) en {dt:.2f}s | "
        f"Taille totale: {total_bytes / (1024*1024):.2f} Mo (moy {total_bytes / max(total_ssp,1) / 1024:.1f} Ko/SSP)"
    )
    print("  Couverture:", dict(stats))
    return 0


if __name__ == "__main__":
    sys.exit(main())
