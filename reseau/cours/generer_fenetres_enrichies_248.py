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
import threading
import time
import unicodedata
from typing import Any, Dict, List, Optional, Set, Tuple

# Normaliseur verbal spaCy bloquant (100 % phrases verbales)
_VP_DIR = pathlib.Path(r"c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\.agents\skills\phrases-verbales-obligatoires\scripts")
if str(_VP_DIR) not in sys.path:
    sys.path.insert(0, str(_VP_DIR))
import verifier_phrases as _vp  # noqa: E402

_VP_NLP = _vp.charger_nlp()
_VP_LOCK = threading.Lock()
_VP_CACHE: Dict[str, str] = {}

PROSE_KEYS_FENETRES: Set[str] = {
    "question_patient", "justification", "conduite_immediate", "valeur_semiologique",
    "presentation_atypique", "piege_raisonnement", "element_discriminant", "mecanisme",
    "note_transition_paraclinique", "justification_smarter_medicine", "mesure",
    "action_escalade", "detail", "role", "demarche", "application",
    "trajectoire_favorable", "premier_controle", "indication", "legende",
    "toxicite_a_guetter", "signes_negatifs_pertinents",
}

MOLECULAR_SKIP_RE = re.compile(
    r"\b(recepteur\w*|neurone\w*|proteine\w*|enzyme\w*|gene\w*|cytokine\w*|kinase\w*|"
    r"canal|canaux|interleukine\w*|anticorps|isoforme\w*|peptide\w*|lymphocyte\w*|"
    r"mediat\w*|chromosom\w*|allele\w*|histolog\w*|muscarinique\w*|kisspeptine\w*|"
    r"voie de signalisation|transcription|phosphorylation|recepteurs)\b",
    re.I,
)


def _nettoyer_finale(txt: str) -> str:
    t = re.sub(r"\s+", " ", str(txt or "")).strip()
    t = t.replace(" ;.", ".").replace(" ,.", ".").replace("..", ".")
    if t and not t.endswith(_vp.FINALES):
        t = t.rstrip(":;,- ") + "."
    return t


def _preparer_candidat(txt: str) -> str:
    raw = re.sub(r"\s+", " ", str(txt or "")).strip()
    if not raw:
        return ""
    if raw.startswith("Exclure en priorité :"):
        corps = raw.split(":", 1)[1].strip().rstrip(".")
        raw = f"Le clinicien écarte en priorité cette hypothèse critique : {corps}."
    return _nettoyer_finale(raw)


def _envelopper_verbal(raw: str, cle: str) -> str:
    corps = raw.rstrip(".!?:;»\" ")
    corps = re.sub(r"\.\s+", " ; ", corps)
    corps = re.sub(r"[!?]+", " ; ", corps).strip(" ;")
    if len(corps) > 2 and corps[0].isupper() and not corps[:2].isupper() and not re.match(
        r"^(ABCDE|AIPS|AINS|AVK|BPCO|CH|CIM|CRP|CT|DEP|DFG|ECG|EEG|EFMH|HBPM|HDSS|HTIC|IMC|INR|IRM|LAA|LAMal|LCR|LDEP|NFS|OFSP|OPAS|ORaP|PCT|PL|PNN|SAPP|SI|SpO2|SSI|SSP|TA|TSH|USI|VIH)\b",
        corps,
    ):
        corps = corps[0].lower() + corps[1:]

    if cle == "question_patient":
        return f"« Pouvez-vous me préciser si vous présentez ce point clinique : {corps} ? »"

    pref_map = {
        "justification": "Ce critère aide le clinicien à orienter le diagnostic : ",
        "conduite_immediate": "Face à ce signe, l'équipe médicale doit appliquer la conduite suivante : ",
        "valeur_semiologique": "Ce signe possède une valeur sémiologique précise : ",
        "presentation_atypique": "Sur ce terrain clinique, la maladie peut se manifester ainsi : ",
        "piege_raisonnement": "Le clinicien doit éviter cette erreur de raisonnement fréquente : ",
        "element_discriminant": "Le médecin doit s'appuyer sur cet élément discriminant : ",
        "mecanisme": "Ce phénomène repose sur le mécanisme physiopathologique suivant : ",
        "mesure": "Le médecin doit mettre en place la mesure thérapeutique suivante : ",
        "action_escalade": "En cas d'aggravation, l'équipe doit déclencher cette escalade : ",
        "detail": "Le clinicien doit préciser ce point essentiel dans le dossier : ",
        "role": "Cet intervenant doit assurer la mission suivante : ",
        "demarche": "Le médecin doit appliquer cette démarche assurantielle suisse : ",
        "application": "Le clinicien doit respecter cette règle juridique suisse : ",
        "signes_negatifs_pertinents": "L'anamnèse confirme l'absence de ce signe critique : ",
    }
    pref = pref_map.get(cle, "Le médecin doit appliquer ce repère clinique : ")
    return _nettoyer_finale(pref + corps)


def collecter_textes_prose(obj: Any, out_set: Set[str], cle_courante: str = "") -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in PROSE_KEYS_FENETRES:
                if isinstance(v, str) and v.strip():
                    c = _preparer_candidat(v)
                    for ph in _vp.phrases_de(c):
                        out_set.add(ph)
                elif isinstance(v, list):
                    for x in v:
                        if isinstance(x, str) and x.strip():
                            c = _preparer_candidat(x)
                            for ph in _vp.phrases_de(c):
                                out_set.add(ph)
                        else:
                            collecter_textes_prose(x, out_set, k)
                else:
                    collecter_textes_prose(v, out_set, k)
            else:
                collecter_textes_prose(v, out_set, k)
    elif isinstance(obj, list):
        for v in obj:
            if isinstance(v, str) and cle_courante in PROSE_KEYS_FENETRES and v.strip():
                c = _preparer_candidat(v)
                for ph in _vp.phrases_de(c):
                    out_set.add(ph)
            else:
                collecter_textes_prose(v, out_set, cle_courante)


def appliquer_prose_validee(obj: Any, phrase_ok: Dict[str, bool], cle_courante: str = "") -> Any:
    def fix_str(val: str, cle: str) -> str:
        c = _preparer_candidat(val)
        if not c:
            return ""
        phs = _vp.phrases_de(c)
        if phs and all(p.endswith(_vp.FINALES) and phrase_ok.get(p, False) for p in phs):
            return c
        return _envelopper_verbal(c, cle)

    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in PROSE_KEYS_FENETRES:
                if isinstance(v, str) and v.strip():
                    obj[k] = fix_str(v, k)
                elif isinstance(v, list):
                    obj[k] = [fix_str(x, k) if isinstance(x, str) and x.strip() else appliquer_prose_validee(x, phrase_ok, k) for x in v]
                else:
                    appliquer_prose_validee(v, phrase_ok, k)
            else:
                appliquer_prose_validee(v, phrase_ok, k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, str) and cle_courante in PROSE_KEYS_FENETRES and v.strip():
                obj[i] = fix_str(v, cle_courante)
            else:
                appliquer_prose_validee(v, phrase_ok, cle_courante)
    return obj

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
         "Chez la personne âgée, {titre} se manifeste souvent sans douleur thoracique typique par une dyspnée isolée, une confusion aiguë, une chute ou une fatigue brutale.",
         "Le clinicien évite d'attribuer ces symptômes au vieillissement et ne retarde jamais l'ECG ni la troponine hypersensible.",
         "Le médecin réalise un ECG 12 dérivations en moins de dix minutes, dose la troponine à H0 et H1 et mesure la pression orthostatique.",
         "La neuropathie autonome liée à l'âge diminue la perception douloureuse viscérale et réduit la réserve myocardique."),
        ("Immunodépression / diabète / corticothérapie",
         "Chez le patient diabétique ou sous corticoïdes, l'ischémie reste souvent silencieuse avec dyspnée, sueurs froides ou nausées, tandis que la fièvre d'une endocardite peut manquer.",
         "Le médecin n'exclut jamais un syndrome coronarien ni une infection valvulaire devant l'absence de douleur thoracique ou de fièvre franche.",
         "L'équipe réalise un ECG devant toute dyspnée inexpliquée du diabétique et prélève des hémocultures répétées avant tout antibiotique si le patient porte une prothèse.",
         "La neuropathie végétative diabétique altère les fibres afférentes cardiaques et l'immunosuppression atténue la réponse inflammatoire."),
        ("Grossesse / post-partum",
         "La hausse physiologique du débit cardiaque durant la grossesse démasque une cardiopathie sous-jacente et expose la patiente à une dissection coronarienne, une embolie pulmonaire ou une cardiomyopathie du péri-partum.",
         "Le médecin ne confond pas une dyspnée pathologique ou des œdèmes asymétriques avec les changements physiologiques de la grossesse.",
         "Le clinicien évalue la SpO2, l'ECG, le NT-proBNP ainsi que l'échocardiographie transthoracique non irradiante en lien avec l'obstétricien.",
         "L'hypervolémie gestationnelle, l'état prothrombotique et la fragilité hormonale de la paroi artérielle expliquent ces complications."),
        ("Formes frustes / femmes / variantes rares haut rendement EFMH",
         "Chez la femme et dans les formes frustes de {titre}, les signes végétatifs prédominent (épigastralgie, nausées, douleur dorsale, fatigue aiguë) et l'examen entre deux crises peut rester normal.",
         "Le médecin ne sous-estime jamais le risque cardiovasculaire féminin et ne se rassure pas sur un seul examen intercritique normal.",
         "Le clinicien recourt tôt au Holter-ECG, à l'échocardiographie ou à un score clinique validé pour objectiver le diagnostic.",
         "Les particularités microvasculaires coronariennes et le caractère intermittent des troubles du rythme expliquent cette présentation."),
    ],
    "pneumo": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Chez le patient âgé, {titre} se révèle souvent par une confusion aiguë, des chutes, une perte d'appétit ou une polypnée isolée sans fièvre élevée.",
         "Le médecin ne retarde pas le diagnostic respiratoire et calcule sans délai le score CRB-65 qui s'élève vite avec l'âge et la confusion.",
         "L'équipe compte la fréquence respiratoire sur une minute, mesure la SpO2 et demande facilement une radiographie thoracique.",
         "La baisse du réflexe de toux, l'immunosénescence et la fragilité cérébrale face à l'hypoxémie masquent les signes classiques."),
        ("Pédiatrie / nourrisson & enfant",
         "Chez le nourrisson et l'enfant, {titre} provoque rapidement des signes de lutte respiratoire (tirage, battement des ailes du nez, geignement, refus alimentaire) avant la désaturation.",
         "Le clinicien ne se fie pas uniquement à l'auscultation et n'attend jamais une cyanose tardive pour décider une hospitalisation.",
         "Le pédiatre évalue le travail respiratoire, la SpO2, l'état d'hydratation et la tolérance des boissons.",
         "Le faible calibre des voies aériennes enfantines élève fortement les résistances et entraîne une fatigue diaphragmatique rapide."),
        ("Grossesse / post-partum",
         "La femme enceinte présente physiologiquement une alcalose respiratoire avec une PaCO2 basse ; une PaCO2 normale révèle déjà un épuisement respiratoire dans {titre}.",
         "Le médecin n'interprète jamais une PaCO2 à 5,3 kPa comme rassurante chez une patiente enceinte qui s'essouffle.",
         "Le clinicien interprète la gazométrie selon les normes gravidiques et maintient une SpO2 d'au moins 95 % pour protéger le fœtus.",
         "La progestérone stimule les centres respiratoires tandis que l'utérus réduit la capacité résiduelle fonctionnelle."),
        ("Immunodépression / diabète / corticothérapie",
         "Chez le patient immunodéprimé, {titre} évolue parfois insidieusement avec une hypoxémie marquée malgré une auscultation pauvre et des germes opportunistes.",
         "Le médecin ne se contente pas d'une radiographie thoracique normale pour écarter une pneumocystose ou une infection opportuniste.",
         "Le clinicien prescrit un CT thoracique haute résolution et des prélèvements microbiologiques ciblés (LBA, PCR, antigènes fongiques).",
         "Le déficit immunitaire limite la condensation alvéolaire classique et favorise une atteinte interstitielle diffuse."),
    ],
    "neuro": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Chez le sujet âgé, {titre} se manifeste fréquemment par un état confusionnel hypoactif, des chutes répétées ou un déficit focal discret aggravé par la polymédication.",
         "Le médecin n'attribue pas un hématome sous-dural chronique, un AVC ou un état de mal non convulsif à une démence connue.",
         "Le clinicien compare toujours le patient à son état basal, contrôle la glycémie capillaire et prescrit facilement une imagerie cérébrale sous anticoagulants.",
         "L'atrophie cérébrale fragilise les veines ponts et accroît la vulnérabilité synaptique aux agressions vasculaires ou métaboliques."),
        ("Pédiatrie / nourrisson & enfant",
         "Chez le nourrisson, {titre} se traduit par une hypotonie, une irritabilité, un refus du biberon, un bombement de la fontanelle ou des crises discrètes.",
         "Le pédiatre n'attend jamais une raideur de nuque franche avant 18 mois pour évoquer une méningite ou une hypertension intracrânienne.",
         "Le médecin mesure le périmètre crânien, palpe la fontanelle et décide sans délai une ponction lombaire ou une imagerie selon la gravité.",
         "Les sutures crâniennes ouvertes et l'immaturité myélinique modifient l'expression des syndromes méningés et pyramidaux."),
        ("Grossesse / post-partum",
         "Durant la grossesse et le post-partum, le médecin recherche activement une éclampsie, un syndrome PRES, une thrombose veineuse cérébrale ou une vasoconstriction réversible derrière {titre}.",
         "Le clinicien ne traite jamais une céphalée nouvelle du troisième trimestre comme une migraine banale sans mesurer la pression artérielle et la protéinurie.",
         "L'équipe contrôle aussitôt la tension artérielle, la protéinurie et réalise une IRM cérébrale veineuse sans gadolinium.",
         "L'hypercoagulabilité du péri-partum et la dysfonction endothéliale hypertensive déclenchent ces urgences neuro-obstétricales."),
        ("Formes frustes / variantes rares haut rendement EFMH",
         "Certaines formes trompeuses de {titre} regroupent l'AVC vertébro-basilaire (vertige isolé, diplopie, ataxie), l'état de mal non convulsif et le syndrome de Guillain-Barré débutant.",
         "Le médecin ne se rassure pas devant un test FAST normal ni devant un CT cérébral très précoce sans anomalie.",
         "Le clinicien pratique l'examen HINTS en cas de vertige aigu continu, calcule un NIHSS complet et recourt à l'IRM de diffusion.",
         "La fosse postérieure et les nerfs périphériques échappent souvent aux dépistages moteurs corticaux simplifiés."),
    ],
    "gastro": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Chez le sujet âgé, {titre} peut rester trompeusement calme avec une douleur sourde, peu de défense abdominale et une température normale malgré une perforation ou une ischémie.",
         "Le médecin n'exclut jamais une urgence chirurgicale abdominale devant une paroi souple et une leucocytose modérée.",
         "Le clinicien dose les lactates artériels, la CRP, le bilan hépatique et la lipase puis demande rapidement un CT abdominal injecté.",
         "La fonte musculaire pariétale, la neuropathie viscérale et l'émoussement fébrile atténuent les signes péritonéaux."),
        ("Grossesse / post-partum",
         "Pendant la grossesse, l'utérus déplace les viscères vers le haut et des urgences propres comme le syndrome HELLP, la stéatose aiguë ou la cholestase peuvent mimer {titre}.",
         "Le médecin n'écarte pas une appendicite devant une douleur haute et ne confond pas un syndrome HELLP avec une gastro-entérite.",
         "Le clinicien prescrit une échographie abdominale en première intention, une IRM sans gadolinium si besoin et dose transaminases, plaquettes et acides biliaires.",
         "La compression utérine modifie les repères péritonéaux tandis que la microangiopathie gravidique menace le foie."),
        ("Immunodépression / diabète / corticothérapie",
         "Les corticoïdes et le diabète masquent souvent la fièvre et la contracture abdominale dans {titre}, tandis que les infections à CMV ou à Clostridioides difficile menacent ces patients.",
         "Le médecin ne sous-estime jamais une perforation digestive couverte ni une colite sévère chez un patient sous stéroïdes ou chimiothérapie.",
         "L'équipe réalise tôt un CT abdominal, des hémocultures, une recherche de toxine de C. difficile et sollicite un avis chirurgical.",
         "Les glucocorticoïdes inhibent l'inflammation péritonéale et la neuropathie diabétique réduit la douleur viscérale."),
        ("Formes frustes / variantes rares haut rendement EFMH",
         "Une douleur abdominale intense contrastant avec un examen physique pauvre évoque une ischémie mésentérique aiguë, tandis qu'une acidocétose ou un infarctus inférieur peut mimer {titre}.",
         "Le clinicien ne se limite pas au tube digestif et vérifie systématiquement l'ECG, la glycémie, la cétonémie et les lactates.",
         "Le médecin associe d'emblée ECG, glycémie capillaire et lactates, puis prescrit un angio-CT en cas de discordance clinique.",
         "La souffrance viscérale ischémique précède la nécrose transmurale et les projections nerveuses thoraco-abdominales prêtent à confusion."),
    ],
    "infectio": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Chez la personne âgée, un sepsis ou une infection liée à {titre} évolue souvent sans fièvre voire avec hypothermie, révélé par une confusion, une chute ou une tachycardie.",
         "Le médecin n'attend pas une température supérieure à 38,5 °C pour prélever des hémocultures et débuter l'antibiothérapie.",
         "L'équipe calcule les scores qSOFA et NEWS2, dose le lactate, prélève deux paires d'hémocultures et cherche un foyer urinaire, pulmonaire ou cutané.",
         "L'altération de la thermorégulation hypothalamique émousse la réponse fébrile chez le sujet âgé."),
        ("Immunodépression / neutropénie / corticothérapie",
         "Chez le patient neutropénique ou immunodéprimé, {titre} évolue de manière fulminante sans pus ni foyer radiologique franc avec un spectre élargi aux bacilles non fermentants et champignons.",
         "Le médecin ne retarde jamais l'antibiothérapie intraveineuse large spectre au-delà de soixante minutes en attendant les cultures.",
         "L'équipe prélève des hémocultures périphériques et sur cathéter, vérifie les neutrophiles en urgence et perfuse l'antibiothérapie probabiliste suisse.",
         "L'absence de polynucléaires neutrophiles empêche la formation d'un foyer inflammatoire visible tout en laissant proliférer le germe."),
        ("Grossesse / post-partum",
         "Chez la femme enceinte, {titre} impose d'écarter une listériose, une chorioamniotite ou une pyélonéphrite gravidique tout en évitant les antibiotiques tératogènes.",
         "Le clinicien ne prescrit pas de tétracyclines ni de fluoroquinolones et ne banalise jamais une fièvre isolée au troisième trimestre.",
         "Le médecin prélève systématiquement des hémocultures devant toute fièvre inexpliquée et choisit une molécule compatible sur Swissmedic et SSI.",
         "La modulation immunitaire gravidique et le passage transplacentaire exposent directement le fœtus à certains pathogènes et médicaments."),
        ("Formes frustes / voyageur / variantes rares haut rendement EFMH",
         "Devant toute fièvre au retour d'une zone endémique, le médecin exclut en urgence un paludisme à Plasmodium falciparum et recherche une infection subaiguë derrière {titre}.",
         "Le clinicien n'omet jamais l'anamnèse de voyage, de morsure de tique ni d'exposition sexuelle ou parentérale.",
         "L'équipe demande un frottis sanguin, une goutte épaisse et un test rapide paludisme en urgence ainsi que les sérologies et déclarations OFSP requises.",
         "Des incubations variables et un tropisme systémique permettent à ces infections de mimer un simple syndrome grippal."),
    ],
    "default": [
        ("Gériatrie / sujet âgé (>= 75 ans)",
         "Chez la personne âgée, {titre} adopte une présentation atypique où les symptômes cardinaux s'atténuent au profit d'une confusion, d'une chute ou d'une perte d'autonomie.",
         "Le clinicien n'impute jamais de nouveaux symptômes au vieillissement normal sans réévaluation diagnostique complète.",
         "Le médecin réalise une évaluation gériatrique ciblée, révise l'ordonnance selon STOPP/START, contrôle le DFG et compare le patient à son état basal.",
         "La diminution des réserves physiologiques multi-organes modifie l'expression clinique habituelle des maladies."),
        ("Pédiatrie / enfant & adolescent",
         "Chez l'enfant et l'adolescent, {titre} s'exprime différemment selon l'âge avec des signes généraux non spécifiques et un impact possible sur la croissance ou la scolarité.",
         "Le médecin n'applique jamais de normes vitales ni de posologies adultes sans les rapporter à l'âge et au poids en mg/kg.",
         "Le pédiatre rapporte les constantes vitales à l'âge, consulte les courbes de croissance suisses et recherche un retentissement développemental.",
         "La maturation physiologique progressive explique la variabilité des réponses cliniques en pédiatrie."),
        ("Grossesse / post-partum",
         "Durant la grossesse et le post-partum, les adaptations physiologiques peuvent masquer ou aggraver {titre} tout en imposant de protéger le couple mère-fœtus.",
         "Le médecin ne retarde pas un examen vital par crainte excessive d'irradiation et évite tout traitement contre-indiqué.",
         "Le clinicien privilégie l'échographie ou l'IRM sans gadolinium si elles équivalent, vérifie la compatibilité sur Swissmedic et SAPP et coordonne le suivi obstétrical.",
         "Les modifications hémodynamiques, endocriniennes et immunologiques gravidiques influencent autant la présentation que la pharmacocinétique."),
        ("Immunodépression / diabète / corticothérapie",
         "Sous immunosuppresseurs, biothérapies, corticoïdes ou diabète déséquilibré, {titre} évolue plus vite tout en restant pauci-symptomatique avec un risque élevé de complication.",
         "Le médecin ne se rassure jamais uniquement sur l'absence de fièvre ou sur une biologie inflammatoire modeste.",
         "Le clinicien abaisse son seuil d'investigation, réalise un bilan de retentissement précoce et sollicite rapidement un avis spécialisé.",
         "L'atténuation des défenses immunitaires et de la signalisation inflammatoire masque les signaux d'alerte classiques."),
        ("Formes frustes / subcliniques / variantes rares haut rendement EFMH",
         "Les formes débutantes ou intermittentes de {titre} peuvent se limiter à un signe isolé ou à une anomalie paraclinique fortuite.",
         "Le médecin ne clôt jamais prématurément le diagnostic différentiel sur un tableau incomplet sans organiser une réévaluation programmée.",
         "Le clinicien hiérarchise les hypothèses, choisit le critère discriminant de première intention et remet des consignes claires de reconsultation.",
         "Le spectre clinique continu entre atteinte infraclinique et forme complète dépend de la cinétique de la maladie."),
    ],
}


def build_question_from_sign(signe: str, titre: str) -> str:
    s = clean_str(signe, 110).rstrip(".?:; ")
    low = norm_text(s)
    titre_court = clean_str(titre.split("—")[0].split("(")[0], 70).strip().lower() or "vos symptômes actuels"
    if any(k in low for k in ("diurne", "nocturne", "bilateral", "symetrique", "paume", "plante", "aisselle", "asymetrique", "unilateral")):
        return "« Ces symptômes surviennent-ils plutôt durant la journée ou également la nuit, et touchent-ils les deux côtés de façon symétrique ? »"
    if any(k in low for k in ("douleur", "algie", "cephalee", "brulure", "crampe")):
        return "« Pouvez-vous me décrire précisément cette douleur, son début, son intensité et ce qui la déclenche ou la soulage ? »"
    if any(k in low for k in ("fievre", "frisson", "sueur", "transpir", "temperature")):
        return "« Avez-vous mesuré votre température ou remarqué des frissons, des sueurs froides ou des sueurs nocturnes inhabituelles ? »"
    if any(k in low for k in ("dyspnee", "essoufflement", "toux", "hemoptysie", "expectoration", "orthopnee")):
        return "« Avez-vous remarqué un essoufflement, une toux nouvelle ou des expectorations inhabituelles ces derniers jours ? »"
    if any(k in low for k in ("poids", "appetit", "fatigue", "asthenie", "sommeil", "amaigrissement")):
        return "« Avez-vous constaté une perte de poids involontaire, une baisse d'appétit ou une fatigue inhabituelle récemment ? »"
    if any(k in low for k in ("palpitation", "syncope", "malaise", "vertige", "lipothymie", "choc", "hypotension")):
        return "« Avez-vous ressenti des palpitations, des étourdissements ou un malaise avec impression de perte de connaissance ? »"
    if any(k in low for k in ("saignement", "hemorragie", "hematurie", "melena", "hematemese", "rectorragie", "epistaxis")):
        return "« Avez-vous observé un saignement inhabituel, du sang dans les selles ou des urines foncées récemment ? »"
    if any(k in low for k in ("faiblesse", "paralysie", "paresthesie", "fourmillement", "confusion", "diplopie", "visuel", "aphasie", "convulsion")):
        return "« Avez-vous remarqué une faiblesse musculaire, des fourmillements, un trouble de la vision ou des difficultés à parler ? »"
    if any(k in low for k in ("nausee", "vomissement", "diarrhee", "constipation", "dysphagie", "ictere", "ballonnement")):
        return "« Avez-vous présenté des nausées, des vomissements, un changement du transit intestinal ou une gêne à la déglutition ? »"
    if any(k in low for k in ("eruption", "prurit", "demangeaison", "lesion", "ulcere", "oedeme", "gonflement", "rougeur", "cyanose")):
        return "« Avez-vous remarqué une éruption cutanée, des démangeaisons, une coloration anormale de la peau ou un gonflement ? »"
    if any(k in low for k in ("medicament", "traitement", "toxique", "alcool", "tabac", "allergie", "voyage", "antecedent", "familial", "famille")):
        return "« Prenez-vous actuellement des médicaments ou avez-vous un antécédent personnel, familial ou de voyage en lien avec vos symptômes ? »"
    return f"« Avez-vous remarqué d'autres manifestations inhabituelles liées à « {titre_court} », et comment évoluent-elles depuis leur apparition ? »"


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
        if not k or k in seen_signs or len(triplets) >= 8 or MOLECULAR_SKIP_RE.search(k):
            continue
        seen_signs.add(k)
        triplets.append({
            "id": f"q17-{len(triplets)+1}",
            "categorie": "drapeau_rouge" if sec_num == 6 else ("contexte_fdr" if sec_num == 2 else "anamnese_systemes"),
            "signe": terme,
            "question_patient": build_question_from_sign(terme, titre),
            "mecanisme": expli,
            "justification": ctx or f"Cette question explore « {terme} » dans le contexte de {titre}.",
            "valeur_semiologique": "Ce repère explique un mécanisme physiopathologique clé de la situation.",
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
            cond = clean_str(row[3] if len(row) > 3 else "L'équipe réalise une évaluation urgente ABCDE et organise une orientation immédiate.", 200)
            red_flags.append({
                "signe": signe,
                "question_patient": build_question_from_sign(signe, titre),
                "justification": f"Le clinicien écarte en priorité cette urgence ou ce diagnostic grave : {diag}.",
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
            "conduite_immediate": "L'équipe réalise une évaluation immédiate ABCDE, contrôle les constantes vitales et déclenche une escalade urgente si le patient devient instable.",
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
            f"Le patient ne rapporte aucun signe de détresse vitale immédiate ({red_flags[0]['signe']})." if red_flags else "L'anamnèse ne révèle aucun drapeau rouge vital immédiat.",
            f"Le tableau clinique n'apporte aucun argument prioritaire pour {dd_hyps[1]['diagnostic']}." if len(dd_hyps) > 1 else "L'anamnèse écarte les principaux diagnostics différentiels urgents.",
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
        return code, shard, local_stats

    shards_all: List[Tuple[str, Dict[str, Any]]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for code, shard, lstats in ex.map(process_ssp, sorted(ssp_dirs.keys())):
            shards_all.append((code, shard))
            total_ssp += 1
            total_fiches += shard["nb_fiches"]
            stats.update(lstats)

    print(f"  [Phase 1] {total_ssp} shards assemblés ({total_fiches} fiches) en {time.time()-t0:.1f}s. Validation verbale spaCy par lots...")
    uniq_phrases: Set[str] = set()
    for _, sh in shards_all:
        collecter_textes_prose(sh["fiches"], uniq_phrases)
    uniq_list = list(uniq_phrases)
    print(f"  [Phase 2] {len(uniq_list)} phrases uniques à analyser via spaCy nlp.pipe(batch_size=512)...")
    phrase_ok: Dict[str, bool] = {}
    for ph, doc in zip(uniq_list, _VP_NLP.pipe(uniq_list, batch_size=512)):
        phrase_ok[ph] = _vp.a_verbe_conjugue(doc)
    print(f"  [Phase 3] Normalisation verbale et écriture des {total_ssp} shards JSON...")
    for code, sh in shards_all:
        appliquer_prose_validee(sh["fiches"], phrase_ok)
        out_path = OUTPUT_DIR / f"{code}.json"
        payload = json.dumps(sh, ensure_ascii=False, separators=(",", ":"))
        out_path.write_text(payload, encoding="utf-8")
        total_bytes += len(payload.encode("utf-8"))

    dt = time.time() - t0
    print(
        f"[DONE] {total_ssp} shards SSP générés ({total_fiches} fiches) en {dt:.2f}s | "
        f"Taille totale: {total_bytes / (1024*1024):.2f} Mo (moy {total_bytes / max(total_ssp,1) / 1024:.1f} Ko/SSP)"
    )
    print("  Couverture:", dict(stats))
    return 0


if __name__ == "__main__":
    sys.exit(main())
