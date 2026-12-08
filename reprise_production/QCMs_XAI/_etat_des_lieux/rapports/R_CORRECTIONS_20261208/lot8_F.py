# Lot 8 - F/tour9 (RE4) : C2 FT9-028, M2 FT9-002/065/093, doses de l'inventaire, mineurs mi5/mi6/mi8/mi10/mi13.
# Rejouer depuis QCMs_XAI : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot8_F.py
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot8_common import *
SAUV = "F/tour9/avant_corrections_20261208j_qcm.json"; DST = "F/tour9/qcm.json"

def f002(i):
    R(i, "correction.pourquoi_pas.a", "traité empiriquement par ivermectine, sous peine", "traité empiriquement par ivermectine (200 µg/kg per os une fois par jour pendant deux jours), sous peine")
    R(i, "correction.conduite_suisse", "Strongyloides se traite par ivermectine, pas par une corticothérapie isolée.",
      "Strongyloides se traite par ivermectine, 200 µg/kg per os une fois par jour pendant deux jours, pas par une corticothérapie isolée ; non commercialisée en Suisse, l'ivermectine s'obtient auprès des pharmacies internationales ou de la pharmacie de la Policlinique médicale universitaire (RMS 2015).")
    drop_src(i, "[Revue Médicale Suisse, strongyloïdose et corticothérapie")
    src(i, "cdc_strongy", "cochrane_strongy")
    r = i["rappels"][0]; r["sources"] = [s for s in r["sources"] if not s.startswith("Revue Médicale Suisse, strongyloïdose et corticothérapie")] + ["CDC, Clinical care of Strongyloides — https://www.cdc.gov/strongyloides/hcp/clinical-care/index.html"]

def f004(i):
    R(i, "correction.pourquoi_juste", "la transplantation de microbiote fécal, précédée d'un traitement antibiotique, est",
      "la transplantation de microbiote fécal, précédée d'un traitement antibiotique standard (vancomycine 125 mg per os quatre fois par jour ou fidaxomicine 200 mg deux fois par jour, pendant 10 jours), est")
    src(i, "escmid")

def f015(i):
    R(i, "correction.conduite_suisse", "calcium, vitamine D, prévention des chutes", "calcium (500 à 1000 mg/j si l'apport alimentaire est insuffisant) et vitamine D (800 à 1000 UI/j), prévention des chutes")
    src(i, "svgo")
def f026(i):
    R(i, "correction.pourquoi_juste", "le calcium, la vitamine D et un traitement spécifique", "le calcium (500 à 1000 mg/j si nécessaire) et la vitamine D (800 à 1000 UI/j ; SVGO 2020), et un traitement spécifique")
    src(i, "svgo")
def f017(i): src(i, "svgo")
def f023(i):
    R(i, "correction.pourquoi_juste", "Le dénosumab est utilisable,", "Le dénosumab (60 mg en injection sous-cutanée tous les 6 mois) est utilisable,")
    src(i, "prolia")

def f028(i):  # C2
    R(i, "correction.reponse", "Thiamine IV avant le glucose,", "Thiamine IV avant le glucose (200 mg trois fois par jour),")
    R(i, "correction.pourquoi_juste", "La thiamine IV précède tout apport glucosé.",
      "La thiamine IV précède tout apport glucosé : 200 mg trois fois par jour, en injection lente (EFNS 2010 ; l'information professionnelle suisse de Benerva mentionne jusqu'à 200 mg par jour).")
    R(i, "correction.pourquoi_juste", "par NaCl 0,9 % additionné de KCl (", "par NaCl 0,9 % additionné de KCl, 40 mmol/l au plus et 10 mmol/h au plus par voie périphérique (")
    R(i, "correction.conduite_suisse", "thiamine parentérale avant tout glucose, réhydratation par NaCl 0,9 % avec KCl,",
      "thiamine parentérale (200 mg IV trois fois par jour) avant tout glucose, réhydratation par NaCl 0,9 % avec KCl (40 mmol/l et 10 mmol/h au plus),")
    R(i, "correction.lecture_examen", "thiamine IV avant le glucose, réhydratation par NaCl 0,9 % + KCl ;", "thiamine 200 mg IV trois fois par jour avant le glucose, NaCl 0,9 % + KCl (≤ 40 mmol/l, ≤ 10 mmol/h) ;")
    src(i, "efns", "benerva", "kcl", "rcog")

def f031(i):
    R(i, "correction.conduite_suisse", "Chez le végan, une supplémentation orale à vie est nécessaire.",
      "Chez le végan, la supplémentation orale se poursuit à vie : après la recharge, mediX propose 1 000 µg/j per os pendant 8 semaines, puis 1 000 µg par semaine jusqu'à la 52e semaine ; en prophylaxie, une faible dose suffit (par exemple 1 goutte de B12 Ankermann deux fois par jour, soit environ 5 µg/j).")

def f039(i):
    R(i, "correction.pourquoi_juste", "se traite d'abord par gluconate de calcium IV, puis cholécalciférol et calcium oral.",
      "se traite d'abord par gluconate de calcium IV (10 à 20 ml de gluconate de calcium à 10 % dans 50 à 100 ml de glucose 5 %, en 10 minutes, sous ECG), puis par cholécalciférol (100 000 UI toutes les deux semaines pendant deux mois, puis 2 000 UI/j) et calcium oral (500 à 1000 mg/j).")
    R(i, "correction.conduite_suisse", "avec un apport calcique et une substitution en vitamine D,", "avec un apport calcique et une substitution en vitamine D aux doses ci-dessus,")
    src(i, "sfe_hypoca", "rms_vitd", "svgo")

def f043(i):
    R(i, "correction.conduite_suisse", "selon les schémas recommandés (OMS / pratique ophtalmologique)", "selon le schéma de l'OMS (200 000 UI per os immédiatement, le lendemain et au moins deux semaines plus tard)")
    src(i, "who_vita")

def f049(i):  # mi5 : produit suisse cité
    R(i, "correction.conduite_suisse", "Le traitement est un apport de fer, et le traitement de la cause.",
      "Le traitement est un apport de fer, par exemple sulfate ferreux [Tardyferon] (80 mg de fer(II) par comprimé retard), 1 comprimé le matin, et le traitement de la cause.")
    src(i, "tardyferon")

def f051(i):
    R(i, "correction.pourquoi_juste", "est la première mesure, avant tout médicament symptomatique.",
      "est la première mesure, avant tout médicament symptomatique : fer oral, un comprimé de sulfate ferreux par jour (ou un jour sur deux si mal toléré ; BSG 2021), ou fer IV, carboxymaltose ferrique [Ferinject] 1000 mg en une perfusion (dose unique de 20 mg/kg au plus), si la voie orale échoue ou si la ferritine reste ≤ 100 µg/l (AASM 2024).")
    src(i, "bsg", "ferinject")

def f065(i):  # M2
    R(i, "correction.pourquoi_juste", "La renutrition commence à environ 40 à 60 kJ/kg/j, avec thiamine avant l'apport glucidique, phosphate et potassium, puis augmente progressivement.",
      "La renutrition commence à 10 kcal/kg/j au plus (environ 40 kJ/kg/j ; 5 kcal/kg/j dans les cas extrêmes), avec, avant et pendant les 10 premiers jours, thiamine 200 à 300 mg/j per os, et une supplémentation en potassium (2 à 4 mmol/kg/j), en phosphate (0,3 à 0,6 mmol/kg/j) et en magnésium (0,2 mmol/kg/j IV ou 0,4 mmol/kg/j per os), puis augmente progressivement (NICE CG32).")
    R(i, "correction.pourquoi_pas.b", "la renutrition commence à environ 40 à 60 kJ/kg/j, avec thiamine avant l'apport glucidique, phosphate et potassium, puis augmente progressivement.",
      "la renutrition commence à 10 kcal/kg/j au plus (environ 40 kJ/kg/j), avec d'emblée thiamine (200 à 300 mg/j per os), potassium (2 à 4 mmol/kg/j) et phosphate (0,3 à 0,6 mmol/kg/j), puis augmente progressivement.")
    R(i, "correction.pourquoi_pas.c", "on commence bas (environ 40 à 60 kJ/kg/j).", "on commence à 10 kcal/kg/j au plus (environ 40 kJ/kg/j), soit environ quatre fois moins que 145 kJ/kg/j.")
    R(i, "correction.lecture_examen", "démarrer bas, thiamine et phosphate.", "démarrer à 10 kcal/kg/j au plus, thiamine 200 à 300 mg/j, potassium, phosphate et magnésium d'emblée.")
    drop_src(i, "[NICE CG32, Nutrition support for adults — critères"); src(i, "nice_cg32")

def f071(i):
    S(i, "correction.conduite_suisse", "En Suisse, la ligne directrice de la Société suisse de gynécologie et d'obstétrique (SSGO, Swiss Med Wkly 2020) pour la cystite simple de la femme non enceinte : nitrofurantoïne 100 mg deux fois par jour pendant cinq jours ou fosfomycine 3 g en dose unique, sans uroculture.")
    drop_src(i, "[SSI/SSInf, Guidelines Infections urinaires (2022)"); src(i, "ssgo_iu")
    for r in i["rappels"]:
        r["sources"] = ["Betschart C et al., SSGO guideline on acute and recurrent urinary tract infections in women, Swiss Med Wkly 2020;150:w20236" if s in ("SSI/SSInf, Guidelines Infections urinaires (2022)", "SSI 2022") else s for s in r["sources"]]

def f073(i):
    R(i, "correction.pourquoi_juste", "avec un IEC ou un sartan pour la pression et la protéinurie.",
      "avec un IEC ou un sartan pour la pression et la protéinurie (par exemple ramipril [Triatec] 2,5 mg une fois par jour au départ, 1,25 mg si la clairance est entre 20 et 50 ml/min, puis titration).")
    src(i, "triatec_hta")

def f075(i):  # mi10
    i["correction"]["sources"] = [s.replace("[Suva, maladies professionnelles", "[Suva (Caisse nationale suisse d'assurance en cas d'accidents), maladies professionnelles") for s in i["correction"]["sources"]]
def f008(i):  # mi10
    i["correction"]["sources"] = [s.replace("[Loi fédérale sur l'analyse génétique humaine (LAGH), art. 21", "[Loi fédérale suisse sur l'analyse génétique humaine (LAGH, RS 810.12), art. 21", 1) for s in i["correction"]["sources"]]

def f082(i):  # mi13 + doses
    R(i, "correction.conduite_suisse", "le Hib n'y est pas officiellement recommandé chez l'adulte (CHUV, prévention des infections après splénectomie, révision 09.09.2024).",
      "schémas : PCV, 1 dose ; MCV-ACWY, 2 doses à 1-2 mois d'intervalle, rappel tous les 5 ans ; 4CMenB, 2 doses à 2 mois d'intervalle (1 mois au minimum), rappel après 5 ans ; le Hib n'y est pas officiellement recommandé chez l'adulte (CHUV, prévention des infections après splénectomie, révision du 22.07.2026).")
    R(i, "correction.conduite_suisse", "S'y ajoutent un antibiotique de réserve", "S'y ajoutent un antibiotique de réserve (amoxicilline/acide clavulanique 2000 mg dès la fièvre, puis 1000 mg deux fois par jour ; moxifloxacine 400 mg une fois par jour en cas d'allergie)")
    i["correction"]["sources"] = [s for s in i["correction"]["sources"] if not s.startswith("[CHUV, Prévention des infections après splénectomie (révision du 09.09.2024") and not s.startswith("[OFSP/CFV, Plan de vaccination suisse 2026 — tableau 5")]
    src(i, "plan26", "chuv26")
    r = i["rappels"][0]
    if r["terme"] == "Antibiotique de réserve":
        set_rappel(i, 0, rap("Antibiotique de réserve", "Après splénectomie, amoxicilline/acide clavulanique 2000 mg dès la fièvre, puis 1000 mg deux fois par jour, et consultation urgente.",
            "Après une splénectomie, le patient garde un antibiotique de réserve, amoxicilline/acide clavulanique 2000 mg (2 comprimés) à prendre dès une fièvre, puis 1000 mg deux fois par jour (moxifloxacine 400 mg une fois par jour en cas d'allergie), avant de consulter en urgence.",
            ["CHUV, Prévention des infections après splénectomie, chirurgie viscérale, révision du 22.07.2026"]))

def f086(i):
    R(i, "correction.pourquoi_juste", "L'imatinib est donc le choix le plus sûr,", "L'imatinib, 400 mg par jour en phase chronique, est donc le choix le plus sûr,")
    R(i, "correction.pourquoi_juste", "Hydratation et allopurinol accompagnent l'hyperuricémie.", "Hydratation et allopurinol [Zyloric] (300 à 600 mg/j pour une hyperuricémie modérée, adaptés à la fonction rénale) accompagnent l'hyperuricémie.")
    src(i, "glivec", "zyloric")

def f090(i):  # mi6 : amorce distincte de FT12-051
    R(i, "vignette", "se gonfle comme un ballon à chaque miction", "bombe brièvement au début de chaque miction")

def f093(i):  # M2
    R(i, "correction.pourquoi_juste", "la conduite est voie veineuse, remplissage, antalgie sans délai, CT abdominal injecté (plus sensible que la radiographie pour un pneumopéritoine) et avis chirurgical immédiat ; IPP et antibiotiques s'y ajoutent.",
      "la conduite est voie veineuse, antalgie sans délai, CT abdominal injecté (plus sensible que la radiographie pour un pneumopéritoine) et avis chirurgical immédiat. Antalgie : paracétamol [Dafalgan] 1 g IV, jusqu'à 4 fois par jour à 4 heures d'intervalle au moins (4 g/j au plus), et morphine IV titrée, 2,5 mg toutes les 5 minutes jusqu'au contrôle de la douleur. S'y ajoutent un IPP, pantoprazole [Pantozol] 40 mg IV une fois par jour, et une antibiothérapie IV à large spectre, par exemple amoxicilline/acide clavulanique 1,2 g toutes les 6 heures, ou ceftriaxone 2 g toutes les 24 heures avec métronidazole 500 mg toutes les 6 heures (WSES 2020).")
    R(i, "correction.lecture_examen", "voie veineuse, antalgie, CT injecté, chirurgien tout de suite.", "voie veineuse, antalgie (paracétamol 1 g IV, morphine 2,5 mg IV titrée), CT injecté, chirurgien tout de suite.")
    src(i, "wses", "dafalgan", "morphine", "pantozol")

def f038(i):  # mi8 : retrait de l'indice lexical de l'option B
    old = "Ostéomalacie par déficit en phosphate, induite par le carboxymaltose ferrique"
    new = "Ostéomalacie hypophosphatémique d'origine médicamenteuse, par excès de FGF23"
    R(i, "options.B", old, new)
    if old in i["correction"]["reponse"]: R(i, "correction.reponse", old, new)

ADD63 = {"FT9-008", "FT9-075"}
SPEC = {"002": f002, "004": f004, "015": f015, "017": f017, "023": f023, "026": f026, "028": f028, "031": f031, "038": f038, "039": f039, "043": f043,
        "049": f049, "051": f051, "065": f065, "071": f071, "073": f073, "075": f075, "008": f008, "082": f082, "086": f086, "090": f090, "093": f093}

# Inventaire des doses (lot 8) : mentions thérapeutiques recommandées encore sans posologie.
def f030(i):
    R(i, "correction.pourquoi_juste", "la thiamine IV corrige rapidement l'hémodynamique", "la thiamine IV (jusqu'à 200 mg par jour en IV lente ou IM au début, information professionnelle de Benerva) corrige rapidement l'hémodynamique")
    R(i, "correction.conduite_suisse", "La thiamine parentérale fait partie", "La thiamine parentérale (jusqu'à 200 mg par jour au début) fait partie")
    src(i, "benerva_beri")
def f042(i):
    R(i, "correction.conduite_suisse", "Une tache de Bitot impose d'accélérer la substitution en vitamine A", "Une tache de Bitot impose d'accélérer la substitution en vitamine A (femme en âge de procréer sans atteinte cornéenne : 10 000 UI par jour au plus, ou 25 000 UI par semaine au plus, per os, OMS)")
    src(i, "who_vita_f")
def f100(i):
    R(i, "correction.pourquoi_juste", "la corticothérapie à forte dose est débutée le jour même,", "la corticothérapie à forte dose (prednisone 40 à 60 mg par jour ; en cas de signe visuel, méthylprednisolone 0,25 à 1 g IV jusqu'à 3 jours peut être envisagée, EULAR 2018) est débutée le jour même,")
    R(i, "correction.conduite_suisse", "justifie une corticothérapie immédiate", "justifie une corticothérapie immédiate (prednisone 40 à 60 mg par jour, ou méthylprednisolone 0,25 à 1 g IV jusqu'à 3 jours devant le signe visuel)")
    src(i, "eular_lvv")
for _k, _f in {"030": f030, "042": f042, "100": f100}.items():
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
        sans_marques67(it); purge_internes(it); finaliser_sources(it)
        if it["id"] in ADD63 and 63 not in it.get("caracteristiques", []): it["caracteristiques"] = sorted(it["caracteristiques"] + [63])
        fix63(it); normaliser_courtes(it)
    return fn


# M1 (détecteur R2 + relecture) : R2 de F9 qui tranchaient la clé.
from lot6_common import rap, set_rappel
R2F = {
"006": ("HbA1c : causes d'erreur", "Faussée par l'hémolyse, la carence martiale, la grossesse, certaines hémoglobinopathies et l'insuffisance rénale avancée.",
        "L'HbA1c reflète mal la glycémie lorsque la durée de vie des érythrocytes change : hémolyse, saignement, carence martiale ou sa correction, grossesse, certaines hémoglobinopathies, insuffisance rénale avancée.",
        ["American Diabetes Association Professional Practice Committee, 2. Diagnosis and classification of diabetes: Standards of Care in Diabetes—2024, Diabetes Care 2024;47(Suppl 1):S20-S42"]),
"026": ("Vitamine D : métabolisme", "Hydroxylation hépatique en 25-OH-vitamine D, puis rénale en calcitriol ; la 25-OH-D reflète les réserves.",
        "La vitamine D est hydroxylée dans le foie en 25-hydroxyvitamine D, forme circulante qui reflète les réserves, puis dans le rein en 1,25-dihydroxyvitamine D, forme active qui augmente l'absorption intestinale du calcium.",
        ["Holick MF, Vitamin D deficiency, N Engl J Med 2007;357:266-281"]),
"052": ("Ferritine : marqueur de la carence martiale", "Test le plus spécifique hors inflammation ; une inflammation peut la rendre faussement normale.",
        "La ferritine sérique est le test le plus spécifique de la carence martiale en l'absence d'inflammation ; si une valeur faussement normale est suspectée, la saturation de la transferrine aide.",
        ["Snook J et al., British Society of Gastroenterology guidelines for the management of iron deficiency anaemia in adults, Gut 2021;70:2030-2051 — « Serum ferritin (SF) is the most specific test for iron deficiency in the absence of inflammation » — https://doi.org/10.1136/gutjnl-2021-325210"]),
"067": ("Hématurie glomérulaire : marqueurs", "Hématies dysmorphiques, acanthocytes et cylindres hématiques au sédiment urinaire.",
        "Une hématurie d'origine glomérulaire se reconnaît au sédiment urinaire : hématies dysmorphiques, en particulier acanthocytes, et cylindres hématiques ; une protéinurie associée la renforce.",
        ["Kidney Disease: Improving Global Outcomes (KDIGO) Glomerular Diseases Work Group, KDIGO 2021 Clinical Practice Guideline for the Management of Glomerular Diseases, Kidney Int 2021;100(4S):S1-S276"]),
}
_fn_for_base = fn_for
def fn_for(num):
    base = _fn_for_base(num)
    def fn(it):
        if num in R2F: set_rappel(it, 1, rap(*R2F[num]))
        base(it)
    return fn

if __name__ == "__main__":
    d = json.load(open(SAUV, encoding="utf-8"))
    fns = {x["id"]: fn_for(x["id"][-3:]) for x in d}
    print("F9 traités :", run(SAUV, DST, fns))
