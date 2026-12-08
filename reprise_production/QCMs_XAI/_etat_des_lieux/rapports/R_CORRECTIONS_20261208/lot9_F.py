# Lot 9 - F/tour9 (RE5) : M1 (doses absentes + relecture), M3 (FT9-049), marques (règle 67), R2, mineurs mi8-mi10.
# Rejouer depuis QCMs_XAI : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot9_F.py
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot9_common import *
SAUV = "F/tour9/avant_corrections_20261208k_qcm.json"; DST = "F/tour9/qcm.json"
SPEC = {}
def spec(n):
    def d(f): SPEC[n] = f; return f
    return d

@spec("047")  # M1 : antituberculeux et pyridoxine
def f047(i):
    R(i, "correction.pourquoi_juste", "La prévention par pyridoxine est recommandée chez les patients à risque.",
      "La prévention par pyridoxine (vitamine B6), 10 à 20 mg par jour, est donnée avec l'isoniazide.")
    R(i, "correction.pourquoi_juste", "La phase intensive à quatre antituberculeux dure deux mois, suivie de quatre mois d'isoniazide et de rifampicine.",
      "La phase intensive à quatre antituberculeux dure deux mois, suivie de quatre mois d'isoniazide et de rifampicine ; doses quotidiennes de l'adulte : isoniazide 5 mg/kg, rifampicine 10 mg/kg, pyrazinamide 25 mg/kg, éthambutol 15 mg/kg.")
    R(i, "correction.conduite_suisse", "l'isoniazide s'accompagne d'une prévention par pyridoxine en cas de dénutrition, de grossesse, de diabète, d'alcool ou de VIH.",
      "doses quotidiennes de l'adulte : isoniazide 5 mg/kg, rifampicine 10 mg/kg, pyrazinamide 25 mg/kg, éthambutol 15 mg/kg ; l'isoniazide s'accompagne de pyridoxine, 10 à 20 mg par jour (à tous les patients selon le manuel 2024, au minimum en cas de dénutrition, de grossesse, de diabète, d'alcool ou de VIH).")
    src(i, "tb_ligue", "isoniaz")

@spec("032")
def f032(i):
    R(i, "correction.conduite_suisse", "est une substitution en B12, souvent parentérale au début, parfois orale à forte dose ensuite,",
      "est une substitution en B12, souvent parentérale au début (avec atteinte neurologique, comme ici : cyanocobalamine 1000 µg par voie intramusculaire tous les 2 jours jusqu'à l'amélioration de l'hémogramme, puis 1000 µg par mois ; mediX 2023), parfois orale à forte dose ensuite (1000 µg par jour pendant 8 semaines, puis 1000 µg par semaine ; mediX 2023),")
    src(i, "medix_b12")

@spec("040")
def f040(i):
    R(i, "correction.conduite_suisse", "Le traitement est une substitution en vitamine C et la correction du régime,",
      "Le traitement est une substitution en vitamine C (300 à 1000 mg par jour pendant un mois ; par voie intraveineuse, 1000 mg par jour pendant 3 jours, puis 250 à 500 mg deux fois par jour) et la correction du régime,")
    src(i, "scorbut")

@spec("037")
def f037(i):
    R(i, "correction.conduite_suisse", "Un rachitisme constitué se traite par une substitution adaptée en vitamine D avec apport calcique, et un bilan des causes.",
      "Un rachitisme constitué se traite, au-delà de 12 mois, par 3000 à 6000 UI de vitamine D par jour pendant 3 mois, avec un apport calcique d'au moins 500 mg par jour, puis 600 UI par jour en entretien, et un bilan des causes (Baroncelli 2024).")
    src(i, "rachitisme")

@spec("038")
def f038(i):
    R(i, "correction.pourquoi_juste", "un autre fer intraveineux moins exposé à cet effet (dérisomaltose),",
      "un autre fer intraveineux moins exposé à cet effet (dérisomaltose ferrique : dose cumulative selon l'hémoglobine et le poids, de 1000 à 2000 mg, sans dépasser 20 mg de fer/kg par semaine),")
    R(i, "correction.conduite_suisse", "du carboxymaltose ferrique (Ferinject) signale", "du carboxymaltose ferrique signale")
    src(i, "monofer")

@spec("087")
def f087(i):
    R(i, "correction.conduite_suisse", "guide le traitement par ruxolitinib ou l'allogreffe.",
      "guide le traitement par ruxolitinib (avec 90 G/l de plaquettes, soit entre 50 et 100 G/l : dose initiale de 10 mg deux fois par jour au plus, selon l'information professionnelle suisse) ou l'allogreffe.")
    src(i, "jakavi")

@spec("049")  # M3 : une seule valeur sourcée, la même dans la clé, le pourquoi et la conduite suisse
def f049(i):
    R(i, "correction.conduite_suisse", "Le traitement est un apport de fer, par exemple sulfate ferreux [Tardyferon] (80 mg de fer(II) par comprimé retard), 1 comprimé le matin, et le traitement de la cause.",
      "Le traitement est un apport de fer par voie orale, à la dose retenue dans la clé : un comprimé de sulfate ferreux 200 mg (65 mg de fer élément) un jour sur deux, et le traitement de la cause.")
    drop_src(i, "[Information professionnelle suisse de Tardyferon")

@spec("050")  # mi5 de RE5 / cohérence avec FT9-049
def f050(i):
    R(i, "correction.conduite_suisse", "substitution en fer et recherche de la cause,",
      "substitution en fer par voie orale (sulfate ferreux 200 mg, soit 65 mg de fer élément, un comprimé un jour sur deux ; BSG 2021) et recherche de la cause,")
    src(i, "bsg")

@spec("034")
def f034(i):
    R(i, "correction.conduite_suisse", "avec une substitution si besoin.",
      "avec une substitution adaptée aux dosages (carence en B12 : une injection intramusculaire initiale, puis 1000 µg par jour par voie orale pendant 8 semaines, puis 1000 µg par semaine ; mediX 2023).")
    src(i, "medix_b12")

@spec("044")
def f044(i):
    R(i, "correction.conduite_suisse", "est une pratique pédiatrique standard.", "est une pratique pédiatrique standard, selon un schéma fixé par la pédiatrie suisse.")
    R(i, "correction.conduite_suisse", "(orale, schéma en plusieurs prises) ", "")
    R(i, "correction.conduite_suisse", "on corrige la carence (voie orale ou parentérale selon l'urgence et l'absorption)",
      "on corrige la carence (voie orale ou parentérale selon l'urgence et l'absorption ; la dose, l'intervalle et la durée dépendent de la gravité de l'hypoprothrombinémie et de la réponse du patient, selon l'information professionnelle suisse)")
    src(i, "konakion9")

@spec("046")
def f046(i):
    R(i, "correction.conduite_suisse", "substitution en niacine (ou nicotinamide)", "substitution en niacine (ou nicotinamide, 250 à 500 mg par jour par voie orale)")
    src(i, "merck_niacine")

@spec("048")
def f048(i):
    R(i, "correction.conduite_suisse", "la substitution en zinc se font", "la substitution en zinc (zinc élément 1 à 3 mg/kg une fois par jour par voie orale) se font")
    R(i, "correction.conduite_suisse", "nécessite une supplémentation au long cours.", "nécessite une supplémentation en zinc au long cours (même dose, 1 à 3 mg/kg par jour).")
    src(i, "merck_zinc")

@spec("058")
def f058(i):
    R(i, "correction.conduite_suisse", "avec réhydratation et bisphosphonate adapté à la fonction rénale.",
      "avec réhydratation (NaCl 0,9 % 4 à 6 l en 24 heures, sous surveillance de la surcharge en cas d'insuffisance rénale) et bisphosphonate adapté à la fonction rénale (acide zolédronique 4 mg en 15 minutes, à donner plus lentement et à réduire si besoin en cas d'insuffisance rénale ; SFE 2016).")
    src(i, "sfe_hyperca")

@spec("029")
def f029(i):
    R(i, "correction.conduite_suisse", "comporte une supplémentation vitaminique à vie (RMS 2019).", "comporte, à vie, des dosages réguliers du fer, de la vitamine B12, des folates, de la vitamine D et de la PTH (RMS 2019).")

@spec("067")
def f067(i):
    R(i, "correction.conduite_suisse", "traitement de soutien (restriction sodée, diurétique, antihypertenseur),", "traitement de soutien (restriction sodée, contrôle de la pression artérielle et de l'œdème),")

@spec("024")
def f024(i):
    R(i, "correction.pourquoi_juste", "substitution nicotinique", "aide au sevrage tabagique")

@spec("010")
def f010(i):
    R(i, "correction.conduite_suisse", "Une substitution d'AAT se discute dans des centres de pneumologie, selon les critères en vigueur.",
      "Une substitution d'AAT se discute dans des centres de pneumologie (alpha-1-antitrypsine humaine, 60 mg/kg une fois par semaine en perfusion intraveineuse, selon l'information professionnelle suisse), selon les critères en vigueur.")
    src(i, "prolastin")

@spec("009")  # R2 : pas de dose publiée relue pour les corticoïdes → on retire la prescription, on garde le grade
def f009(i):
    set_rappel(i, 1, rap("Toxicités de l'immunothérapie", "Colite, hépatite, thyroïdite, hypophysite : la conduite dépend du grade et de l'organe atteint.",
        "Les inhibiteurs de points de contrôle immunitaire peuvent provoquer des atteintes auto-immunes (colite, hépatite, thyroïdite, hypophysite) ; la conduite dépend du grade et de l'organe atteint, et se décide avec l'oncologue.", None))

@spec("031")
def f031(i):
    set_rappel(i, 1, rap("B12 pendant la grossesse végane", "La carence de la mère retarde le développement de l'enfant allaité ; le statut en B12 se contrôle.",
        "La carence en vitamine B12 d'une mère végane enceinte ou qui allaite peut entraîner un retard de développement chez l'enfant allaité ; le statut en B12 de la mère doit être contrôlé et corrigé.", None))

@spec("015")  # R2 qui redisait la clé (24 mois) → mécanisme du tériparatide
def f015(i):
    set_rappel(i, 1, rap("Mécanisme du tériparatide", "Fragment 1-34 de la parathormone : administré de façon intermittente, il stimule la formation osseuse (anabolisant).",
        "Le tériparatide est le fragment 1-34 de l'hormone parathyroïdienne ; administré de façon intermittente, il stimule la formation osseuse (effet anabolisant), à la différence des antirésorbeurs qui freinent la destruction osseuse.",
        ["Neer RM et al., Effect of parathyroid hormone (1-34) on fractures and bone mineral density in postmenopausal women with osteoporosis, N Engl J Med 2001;344:1434-1441"]))

@spec("086")  # R2 qui redisait la clé (réponse moléculaire majeure) → mécanisme BCR-ABL1
def f086(i):
    set_rappel(i, 1, rap("Chromosome Philadelphie et BCR-ABL1", "t(9;22) : la protéine de fusion BCR-ABL1 est une tyrosine kinase constitutivement active.",
        "Le chromosome Philadelphie résulte d'une translocation t(9;22) qui fusionne les gènes BCR et ABL1 ; la protéine de fusion BCR-ABL1 est une tyrosine kinase constitutivement active, moteur de la leucémie myéloïde chronique.",
        ["Hochhaus A et al., European LeukemiaNet 2020 recommendations for treating chronic myeloid leukemia, Leukemia 2020;34:966-984"]))

@spec("028")  # mi8
def f028(i):
    R(i, "correction.pourquoi_juste", "l'information professionnelle suisse de Benerva mentionne jusqu'à 200 mg par jour",
      "l'information professionnelle suisse de la thiamine mentionne jusqu'à 200 mg par jour, dose de départ générique et non celle de l'encéphalopathie de Wernicke")
@spec("030")  # mi8
def f030(i):
    R(i, "correction.pourquoi_juste", "information professionnelle de Benerva)", "information professionnelle suisse de la thiamine)")

@spec("065")  # mi9
def f065(i):
    R(i, "correction.pourquoi_juste", "(0,2 mmol/kg/j IV ou 0,4 mmol/kg/j per os), puis augmente progressivement (NICE CG32)",
      "(0,2 mmol/kg/j IV ou 0,4 mmol/kg/j per os), sauf si les valeurs plasmatiques sont élevées avant la renutrition (la phosphatémie est ici basse), puis augmente progressivement (NICE CG32)")

@spec("073")  # mi10
def f073(i):
    R(i, "correction.pourquoi_juste", "(par exemple ramipril [Triatec] 2,5 mg une fois par jour au départ, 1,25 mg si la clairance est entre 20 et 50 ml/min, puis titration)",
      "(par exemple ramipril : 2,5 mg une fois par jour au départ dans l'indication hypertension ; en néphropathie albuminurique, 1,25 mg par jour si la clairance est entre 20 et 50 ml/min, 5 mg par jour au plus, puis titration)")
@spec("074")
def f074(i):
    R(i, "correction.conduite_suisse", "du ramipril (Triatec) prévoit", "du ramipril prévoit")

@spec("056")  # relecture RE5 : R2 nommant un traitement (IEC, ARA2) sans dose → on décrit la réponse sans nommer de molécule
def f056(i):
    set_rappel(i, 1, rap("Érythrocytose après greffe rénale", "Fréquente la première année ; elle répond en général à un blocage du système rénine-angiotensine.",
        "Une érythrocytose survient chez une partie des greffés rénaux, surtout la première année ; elle répond en général à un blocage du système rénine-angiotensine, décidé avec le néphrologue.", None))

def fn_for(num):
    def fn(it):
        if num in SPEC: SPEC[num](it)
        sans_marques9(it); purge_internes(it); finaliser_sources(it); fix63(it); normaliser_courtes(it)
    return fn

if __name__ == "__main__":
    d = json.load(open(SAUV, encoding="utf-8"))
    fns = {x["id"]: fn_for(x["id"][-3:]) for x in d}
    print("F9 traités :", run(SAUV, DST, fns))
