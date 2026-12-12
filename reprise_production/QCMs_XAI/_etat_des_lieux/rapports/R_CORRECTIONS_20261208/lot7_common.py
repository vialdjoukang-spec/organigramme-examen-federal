# Lot 7 (08.12.2026, après RE3) : outils communs. Rejeu depuis les sauvegardes avant_corrections_20261208h_*.
import re, json, sys, os, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot4_lib import R, S, run
from lot6_common import rap, set_rappel, finaliser_sources, interne

MEDIX_OLD = "https://www.medix.ch/wissen/guidelines/kurzversion/blutkrankheiten/vitamin-b12-mangel/"
MEDIX_NEW = "https://www.medix.ch/wissen/guidelines/vitamin-b12-mangel/"

def ref(txt):  # source de correction au format [ ... ]
    return "[" + txt + "]"

def purge_internes(it):
    """m8 : retire les renvois à des dossiers absents (référentiel interne, extraits) des sources de correction."""
    out = []
    for s in it["correction"]["sources"]:
        if s.startswith("[Référentiel interne"):
            continue
        s2 = re.sub(r" — extrait : [^\]]*?\.txt\]$", "]", s)
        s2 = re.sub(r" — [A-Z]/tour\d+/_sources/[^\]]*\]$", "]", s2)
        out.append(s2)
    assert out, it["id"]
    it["correction"]["sources"] = out

def url_medix(it):
    it["correction"]["sources"] = [s.replace(MEDIX_OLD, MEDIX_NEW) for s in it["correction"]["sources"]]

def add_src(it, *refs):
    for r in refs:
        if r not in it["correction"]["sources"]: it["correction"]["sources"].append(r)

def sp(it, path, new):  # remplace une valeur sans exiger l'ancien texte
    S(it, path, new)

def fix63(it):
    """Caractéristique n° 63 (source suisse) : ne la déclarer que si une source de correction est réellement suisse (le renvoi interne qui la satisfaisait a été retiré)."""
    sys.path.insert(0, "_outils")
    import controle_75 as C
    ok = any(re.search(C.SUISSE, s) for s in it["correction"]["sources"])
    car = it.get("caracteristiques")
    if car and 63 in car and not ok:
        it["caracteristiques"] = [n for n in car if n != 63]

# m7 (partiel) : sources de rappel courtes dont la référence complète est certaine (correspondance exacte seulement).
COURTES = {
    "ERC 2025": "Soar J et al., European Resuscitation Council Guidelines 2025: Adult advanced life support, Resuscitation 2025;215:110769",
    "IMWG 2014": "Rajkumar SV et al., International Myeloma Working Group updated criteria for the diagnosis of multiple myeloma, Lancet Oncol 2014;15:e538-e548",
    "CPP art. 253": "Code de procédure pénale suisse (CPP, RS 312.0), art. 253 : examen du cadavre ordonné par le ministère public — https://www.fedlex.admin.ch/eli/cc/2010/267/fr",
    "CPP art. 253 al. 4": "Code de procédure pénale suisse (CPP, RS 312.0), art. 253 al. 4 : examen du cadavre — https://www.fedlex.admin.ch/eli/cc/2010/267/fr",
    "GINA 2024": "Global Initiative for Asthma, Global Strategy for Asthma Management and Prevention, mise à jour 2024 — https://ginasthma.org",
    "KDIGO 2024": "KDIGO 2024 Clinical Practice Guideline for the Evaluation and Management of Chronic Kidney Disease, Kidney Int 2024;105(4S):S117-S314",
}
def normaliser_courtes(it):
    for r in it["rappels"]:
        r["sources"] = [COURTES.get(s, s) for s in r["sources"]]
