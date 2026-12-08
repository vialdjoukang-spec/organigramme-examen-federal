# Lot 8 - G/tour9 (RE4) : C1 GT9-052, M2 GT9-014/023/068, M1 (R2 qui donnaient la clé), doses de l'inventaire, mineurs mi3/mi4/mi9/mi14.
# Rejouer depuis QCMs_XAI : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot8_G.py
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot8_common import *
from lot8_G_r2 import R2
VAGUES = ["01", "02", "03", "04", "05"]

def g052(i):  # C1 + mi4
    S(i, "correction.reponse", "D. iSGLT2, antagoniste des minéralocorticoïdes, IEC ou ARNI et bêtabloquant, à doses de départ puis titration (dapagliflozine [Forxiga] ou empagliflozine [Jardiance] 10 mg une fois par jour ; spironolactone 25 mg une fois par jour ; ramipril [Triatec] 1,25 mg une fois par jour ou, chez ce patient jamais traité par IEC ni sartan, sacubitril/valsartan [Entresto] 24/26 mg, soit Entresto 50 mg, deux fois par jour ; bisoprolol [Concor] 1,25 mg une fois par jour).")
    pj = i["correction"]["pourquoi_juste"]; k = pj.index("Doses de départ (ESC 2021")
    i["correction"]["pourquoi_juste"] = pj[:k] + ("Doses de départ (informations professionnelles suisses ; RCP de l'EMA) : dapagliflozine [Forxiga] ou empagliflozine [Jardiance] 10 mg une fois par jour ; "
        "spironolactone 25 mg une fois par jour ; ramipril [Triatec] 1,25 mg une fois par jour, doublé en 1 à 2 semaines selon la réponse ; ou sacubitril/valsartan [Entresto] : "
        "ce patient n'a jamais reçu d'IEC ni de sartan, la dose initiale est donc la demi-dose, 24/26 mg (Entresto 50 mg) deux fois par jour, doublée toutes les 2 à 4 semaines (3 à 4 semaines selon l'EMA) "
        "jusqu'à 97/103 mg (Entresto 200 mg) deux fois par jour ; 49/51 mg (Entresto 100 mg) n'est la dose initiale que chez le patient déjà sous IEC ou sartan, et l'IEC est arrêté 36 heures avant ; "
        "bisoprolol [Concor] 1,25 mg une fois par jour la première semaine, puis paliers jusqu'à 10 mg.")
    src(i, "entresto_ch", "entresto_ema", "forxiga", "jardiance", "qaialdo", "concor", "triatec")

def g014(i):  # M2
    R(i, "correction.pourquoi_juste", "par un bêtabloquant IV en premier,", "par un bêtabloquant IV en premier (esmolol [Brevibloc] : 500 µg/kg en 1 minute, puis 50 à 100 µg/kg/min, titré jusqu'à 300 µg/kg/min au plus),")
    R(i, "correction.pourquoi_pas.b", "avec un bêtabloquant IV comme labétalol ou esmolol.", "avec un bêtabloquant IV, par exemple esmolol [Brevibloc] 500 µg/kg en 1 minute, puis 50 à 100 µg/kg/min titrés.")
    R(i, "correction.lecture_examen", "bêtabloquant IV, FC ≤ 60/min", "bêtabloquant IV (esmolol titré), FC ≤ 60/min")
    src(i, "brevibloc")

def g023(i):  # M2
    R(i, "correction.reponse", "Position demi-assise, oxygène,", "Position demi-assise, oxygène (lunettes nasales 2 à 6 l/min, cible SpO2 94 à 98 %),")
    R(i, "correction.pourquoi_juste", "de surélever le thorax, d'oxygéner,", "de surélever le thorax, d'oxygéner (lunettes nasales 2 à 6 l/min ou masque simple 5 à 10 l/min, cible SpO2 94 à 98 %),")
    src(i, "bts")

def g068(i):  # M2
    R(i, "correction.pourquoi_juste", "l'oxygène normobare à haute concentration est ininterrompu", "l'oxygène normobare à haute concentration (masque à réserve à 15 l/min, cible SpO2 100 %) est ininterrompu")
    R(i, "correction.pourquoi_pas.c", "(masque à réserve)", "(masque à réserve à 15 l/min, cible SpO2 100 %)")
    R(i, "correction.conduite_suisse", "O2 au masque à réserve sans interruption", "O2 au masque à réserve à 15 l/min sans interruption")
    R(i, "correction.lecture_examen", "O2 à haute concentration sans interruption", "O2 au masque à réserve 15 l/min sans interruption")
    src(i, "bts")

def g060(i):  # mi2 : doses vérifiables
    pj = i["correction"]["pourquoi_juste"]; k = pj.index("Doses de référence (ATA 2016)")
    i["correction"]["pourquoi_juste"] = pj[:k] + ("Doses (JTA/JES 2016) : méthimazole 60 mg/j per os ou propylthiouracile 600 mg/j ; en Suisse, où le méthimazole n'est pas disponible, carbimazole [Néo-Mercazole] 15 à 20 mg trois fois par jour (FMS 2021) ; "
        "hydrocortisone 300 mg/j, soit 100 mg IV toutes les 8 heures (ou dexaméthasone 8 mg/j) ; iodure de potassium environ 200 mg/j, au moins une heure après le thionamide ; "
        "bêtabloquant, de préférence β1-sélectif, par exemple bisoprolol 2,5 à 5 mg/j per os.")
    R(i, "correction.pourquoi_pas.a", "le bêtabloquant (propranolol) contrôle", "le bêtabloquant (propranolol, ou β1-sélectif comme le bisoprolol 2,5 à 5 mg/j per os selon JTA/JES 2016) contrôle")
    R(i, "correction.conduite_suisse", "le carbimazole est repris à forte dose,", "le carbimazole est repris à forte dose (15 à 20 mg trois fois par jour ; l'information professionnelle suisse indique 20 à 60 mg/j en 2 à 3 prises),")
    drop_src(i, "[Ross DS et al., 2016 American Thyroid Association")
    i["correction"]["sources"] = [ref("Elmenyar E et al., Data analysis and systematic scoping review on the pathogenesis and modalities of treatment of thyroid storm complicated with myocardial involvement and shock, Diagnostics 2023;13:3028 — iodure inorganique « Given 1 h after ATD » ; propranolol « oral or NGT 60–80 mg » — https://doi.org/10.3390/diagnostics13193028")
                                  if s.startswith("[Elmenyar E et al., Thyroid storm") else s for s in i["correction"]["sources"]]
    src(i, "jta", "neomerc")

def g005(i):
    i["correction"]["sources"] = [SRC["eln"] if s.startswith("[Sanz MA et al., Management of acute promyelocytic") else s for s in i["correction"]["sources"]]

def g008(i):
    R(i, "correction.pourquoi_juste", "(par exemple cétirizine 10 mg par jour, jusqu'à 40 mg par jour, EAACI 2022)", "(par exemple cétirizine 10 mg par jour, jusqu'à 40 mg par jour ; EAACI 2022, adaptation AWMF 2022)")
    R(i, "correction.conduite_suisse", "pour l'omalizumab,", "pour l'omalizumab [Xolair] (300 mg en injection sous-cutanée toutes les quatre semaines),")
    src(i, "awmf_urt", "xolair")

def g009(i):
    R(i, "correction.pourquoi_juste", "Le calcium protège le myocarde et l'insuline fait entrer le potassium dans les cellules, mais de façon transitoire ;",
      "Le calcium (gluconate de calcium 10 %, 30 ml IV en 10 minutes) protège le myocarde et l'insuline (10 unités d'insuline rapide avec 25 g de glucose IV) fait entrer le potassium dans les cellules, mais de façon transitoire ;")
    src(i, "ukka")

def g047(i):
    R(i, "correction.pourquoi_juste", "Le traitement commence par les antiperspirants à base de sels d'aluminium, puis l'ionophorèse et la toxine botulique ;",
      "Le traitement commence par les antiperspirants à base de sels d'aluminium (chlorure d'aluminium hexahydraté, 10 à 12 % au départ), puis l'ionophorèse et la toxine botulique A (environ 100 U par paume) ;")
    R(i, "correction.conduite_suisse", "prescrit un antiperspirant au chlorure d'aluminium", "prescrit un antiperspirant au chlorure d'aluminium hexahydraté (10 à 12 % au départ)")
    src(i, "solish")

def g059(i):
    R(i, "correction.pourquoi_juste", "une corticothérapie systémique de 1 à 1,5 mg/kg/j est le traitement de choix.", "une corticothérapie systémique de 1 à 1,5 mg/kg/j (prednisone ou équivalent) est le traitement de choix.")
    R(i, "correction.pourquoi_juste", "comme le lévétiracétam.", "comme le lévétiracétam [Keppra], 500 mg deux fois par jour au départ.")
    src(i, "keppra")

def g080(i):
    R(i, "correction.conduite_suisse", "réhydratation IV par NaCl 0,9 % sous surveillance", "réhydratation IV par NaCl 0,9 % (4 à 6 l par 24 heures selon la tolérance cardiaque) sous surveillance")
    src(i, "sfe_hyperca")

def g081(i):
    R(i, "correction.conduite_suisse", "par le vaccin sous-unitaire adjuvanté en deux doses (0 et 2 mois)", "par le vaccin sous-unitaire adjuvanté [Shingrix] en deux doses de 0,5 ml IM (0 et 2 mois)")
    src(i, "shingrix")

def g095(i):  # mi3
    R(i, "correction.pourquoi_juste", "Doses (ESC 2023, information professionnelle Efient)", "Doses (ESC 2023 ; informations professionnelles suisses d'Efient et de Brilique)")
    src(i, "efient_ch", "brilique")

def g073(i):  # mi9
    i["correction"]["sources"] = [s.replace("DOI 10.53738/REVMED.2026.22.961.48644", "https://www.revmed.ch/revue-medicale-suisse/2026/revue-medicale-suisse-961/syndrome-des-jambes-sans-repos-une-prise-en-charge-insuffisante") for s in i["correction"]["sources"]]

def g027(i):  # mi14
    c = i["correction"]
    for k in ("pourquoi_juste", "conduite_suisse", "reponse", "lecture_examen"):
        if isinstance(c.get(k), str): c[k] = c[k].replace("selon le dose de couverture", "selon la dose de couverture")

SPEC = {"052": g052, "014": g014, "023": g023, "068": g068, "060": g060, "005": g005, "008": g008, "009": g009, "047": g047, "059": g059,
        "080": g080, "081": g081, "095": g095, "073": g073, "027": g027}

# Inventaire des doses (lot 8) : mentions thérapeutiques recommandées encore sans posologie.
def g041(i):
    R(i, "correction.conduite_suisse", "Le patient garde deux auto-injecteurs d'adrénaline ;", "Le patient garde deux auto-injecteurs d'adrénaline [Epipen] (0,3 mg IM) ;")
    src(i, "epipen")
def g045(i):
    R(i, "correction.conduite_suisse", "icatibant ou concentré de C1-inhibiteur si l'atteinte est sévère ;", "si l'atteinte est sévère, icatibant [Firazyr] 30 mg SC, répétable après 6 heures (le concentré de C1-inhibiteur relève de l'avis spécialisé) ;")
    src(i, "firazyr")
def g050(i):
    R(i, "correction.conduite_suisse", "un diurétique de l'anse soulage la congestion d'emblée.", "un diurétique de l'anse soulage la congestion d'emblée (torasémide 10 mg le matin s'il n'en prenait pas, mediX).")
    src(i, "medix_ic")
def g052b(i):
    R(i, "correction.pourquoi_juste", "avec un diurétique de l'anse selon les besoins ;", "avec un diurétique de l'anse selon les besoins (torasémide 10 mg le matin au départ, mediX) ;")
    src(i, "medix_ic")
def g058(i):
    R(i, "correction.pourquoi_juste", "(insuline-glucose, salbutamol)", "(10 unités d'insuline rapide dans 25 g de glucose IV ; salbutamol nébulisé 10 à 20 mg)")
    R(i, "correction.conduite_suisse", "reçoit le calcium IV, l'insuline-glucose", "reçoit le calcium IV, l'insuline-glucose (10 unités d'insuline rapide dans 25 g de glucose)")
    R(i, "correction.conduite_suisse", "et le salbutamol,", "et le salbutamol nébulisé (10 à 20 mg),")
    src(i, "ukka_salb")
def g060b(i):
    R(i, "correction.pourquoi_juste", "pour la fièvre, le paracétamol, l'aspirine étant à éviter.", "pour la fièvre, le paracétamol (1 g IV jusqu'à quatre fois par jour, 4 g par jour au plus), l'aspirine étant à éviter.")
    src(i, "dafalgan")
def g079(i):
    R(i, "correction.conduite_suisse", "paracétamol au besoin ;", "paracétamol au besoin (500 à 1000 mg par prise, toutes les 4 à 8 heures, 4 g par jour au plus) ;")
    src(i, "dafalgan_cp")
_SPEC2 = {"041": g041, "045": g045, "050": g050, "052": g052b, "058": g058, "060": g060b, "079": g079}
for _k, _f in _SPEC2.items():
    if _k in SPEC:
        _a = SPEC[_k]; SPEC[_k] = (lambda a, b: (lambda it: (a(it), b(it))))(_a, _f)
    else: SPEC[_k] = _f

# Caractéristique universelle 67 (controle_75) : pas de nom de marque de la liste MARQUES dans les textes notés ; la marque reste dans la source.
import re as _re
def sans_marques67(it):
    pat = _re.compile(r" ?\[(Concor|Keppra|Dafalgan|Pantozol|Epipen)\]")
    c = it["correction"]
    for k, v in list(c.items()):
        if isinstance(v, str): c[k] = pat.sub("", v)
        elif k == "pourquoi_pas": c[k] = {a: pat.sub("", b) for a, b in v.items()}
    for o in it.get("options", []): o["texte"] = pat.sub("", o["texte"])

def fn_for(num):
    def fn(it):
        if num in SPEC: SPEC[num](it)
        if num in R2: set_rappel(it, 1, rap(*R2[num]))
        sans_marques67(it); purge_internes(it); finaliser_sources(it)
        fix63(it); normaliser_courtes(it)
    return fn

if __name__ == "__main__":
    tot = 0
    for v in VAGUES:
        sauv = f"G/tour9/avant_corrections_20261208j_vague{v}_qcm.json"; dst = f"G/tour9/vague{v}_qcm.json"
        d = json.load(open(sauv, encoding="utf-8"))
        tot += run(sauv, dst, {x["id"]: fn_for(x["id"][-3:]) for x in d})
    print("G9 traités :", tot)
