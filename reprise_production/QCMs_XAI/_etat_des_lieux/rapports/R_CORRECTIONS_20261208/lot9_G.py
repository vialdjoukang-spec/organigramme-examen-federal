# Lot 9 - G/tour9 (RE5) : M1 (doses absentes + relecture), marques (règle 67), 5 anciennes erreurs, R2, mineurs mi3, mi5-mi7, mi15.
# Rejouer depuis QCMs_XAI : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot9_G.py
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot9_common import *
VAGUES = ["01", "02", "03", "04", "05"]
SPEC = {}
def spec(n):
    def d(f): SPEC[n] = f; return f
    return d

@spec("098")  # M1 : azithromycine, dose
def g098(i):
    R(i, "correction.conduite_suisse", "azithromycine 2 à 5 jours en cas de forme compliquée ou d'immunosuppression ;",
      "azithromycine pendant 2 à 5 jours en cas de forme compliquée ou d'immunosuppression (enfant : 10 mg/kg le premier jour, puis 5 mg/kg par jour les jours 2 à 5 ; adulte : 500 mg, puis 250 mg par jour) ;")
    src(i, "rolain")

@spec("012")  # M1 : capsaïcine et anesthésique local
def g012(i):
    R(i, "correction.pourquoi_juste", "le traitement est local (capsaïcine, anesthésiques locaux).",
      "le traitement est local : capsaïcine en crème à 0,025 % (concentration bien tolérée par la plupart des patients ; le patch à 8 % est réservé au prurit neuropathique), ou lidocaïne topique 1 à 3 fois par jour pendant 4 semaines au plus pour une zone localisée (10 % de la surface corporelle au plus).")
    R(i, "correction.conduite_suisse", "le médecin de famille propose un traitement local et une physiothérapie ;",
      "le médecin de famille propose un traitement local (capsaïcine 0,025 % ou lidocaïne topique 1 à 3 fois par jour pendant 4 semaines au plus) et une physiothérapie ;")
    src(i, "s2k_prurit")

@spec("018")  # M1 : octréotide
def g018(i):
    R(i, "correction.conduite_suisse", "les analogues de la somatostatine contrôlent la diarrhée avant la chirurgie.",
      "les analogues de la somatostatine contrôlent la diarrhée avant la chirurgie (octréotide 0,05 mg par voie sous-cutanée 1 à 2 fois par jour au début, augmentée selon la tolérance jusqu'à 0,2 mg trois fois par jour au plus).")
    src(i, "sandostatin")

@spec("056")
def g056(i):
    R(i, "correction.conduite_suisse", "(bêtabloquant moins lipophile, comme le bisoprolol, selon l'indication)", "(bêtabloquant moins lipophile, selon l'indication)")

@spec("078")
def g078(i):
    R(i, "correction.conduite_suisse", "associer un IEC ou un sartan plutôt que de remonter la dose",
      "associer un IEC (ramipril 2,5 mg une fois par jour à l'instauration) plutôt que de remonter la dose")
    src(i, "triatec_hta")

@spec("063")
def g063(i):
    R(i, "correction.conduite_suisse", "trois principes actifs sont autorisés (métronidazole, ivermectine crème 1 %, doxycycline) ;",
      "un traitement topique ou oral autorisé par la liste des spécialités est choisi avec le dermatologue ;")
    set_rappel(i, 1, rap("Traitement", "Éviter les déclencheurs ; traitement topique ou oral des papulo-pustules, choisi avec le dermatologue.",
        "Éviter les déclencheurs ; les papulo-pustules relèvent d'un traitement topique ou oral choisi avec le dermatologue parmi les spécialités autorisées en Suisse.", None))

@spec("013")
def g013(i):
    R(i, "correction.conduite_suisse", "traite par dermocorticoïde puissant, émollients", "traite par un traitement local, des émollients")

@spec("066")
def g066(i):
    R(i, "correction.conduite_suisse", "immunoglobulines IV discutées en cas de danger vital.", "traitements adjuvants discutés avec l'infectiologue en cas de danger vital.")

@spec("092")
def g092(i):
    R(i, "correction.conduite_suisse", "bêtabloquant et anticoagulation selon le risque ;", "contrôle de la fréquence et anticoagulation décidés avec le cardiologue selon le risque ;")

@spec("060")  # règle 67 (aspirine, Néo-Mercazole) + mi5
def g060(i):
    R(i, "correction.pourquoi_juste", "Doses (JTA/JES 2016) :", "Doses (JTA/JES 2016 ; schémas japonais, qui ne sont pas ceux de l'ATA) :")

@spec("095")  # règle 67 + mi3
def g095(i):
    R(i, "correction.pourquoi_juste", "informations professionnelles suisses d'Efient et de Brilique", "informations professionnelles suisses du prasugrel et du ticagrélor")

@spec("081")  # règle 24 + marque
def g081(i):
    R(i, "question", "Concernant la vaccination contre le zona chez ce patient, quelles affirmations sont correctes ?", "Quelles affirmations sur la vaccination contre le zona chez ce patient sont correctes ?")
    src(i, "valtrex")

@spec("090")
def g090(i):
    for o in i["options"]: o.pop("vrai", None)
@spec("091")
def g091(i):
    for o in i["options"]: o.pop("vrai", None)

@spec("061")
def g061(i):
    R(i, "correction.pourquoi_juste", "prévu par l'information professionnelle d'Actilyse.", "prévu par l'information professionnelle suisse de l'altéplase.")
    R(i, "correction.pourquoi_pas.c", "l'information professionnelle d'Actilyse prévoit", "l'information professionnelle suisse de l'altéplase prévoit")
    src(i, "actilyse")

@spec("052")  # mi6 + marques
def g052(i):
    R(i, "correction.reponse", "chez ce patient jamais traité par IEC ni sartan, sacubitril/valsartan [Entresto] 24/26 mg, soit Entresto 50 mg, deux fois par jour",
      "chez ce patient actuellement sans IEC ni sartan, sacubitril/valsartan, comprimé dosé à 24/26 mg, deux fois par jour")
    R(i, "correction.pourquoi_juste", "ce patient n'a jamais reçu d'IEC ni de sartan, la dose initiale est donc la demi-dose, 24/26 mg (Entresto 50 mg) deux fois par jour",
      "ce patient n'est actuellement sous aucun IEC ni sartan (la vignette ne mentionne aucun des deux), la dose initiale est donc la demi-dose, un comprimé dosé à 24/26 mg deux fois par jour")
    R(i, "correction.pourquoi_juste", "jusqu'à 97/103 mg (Entresto 200 mg) deux fois par jour", "jusqu'à 97/103 mg deux fois par jour")
    R(i, "correction.pourquoi_juste", "49/51 mg (Entresto 100 mg) n'est", "49/51 mg n'est")
    R(i, "correction.pourquoi_juste", "(torasémide 10 mg le matin au départ, mediX)",
      "(le patient reste sous furosémide, à la dose qui contrôle la congestion ; torasémide 10 mg le matin est la dose de départ de mediX pour un patient sans diurétique, sans équivalence donnée pour un patient déjà sous furosémide)")

@spec("014")  # mi7
def g014(i):
    R(i, "correction.pourquoi_juste", "titré jusqu'à 300 µg/kg/min au plus),", "titré jusqu'à 300 µg/kg/min au plus ; ces doses viennent de l'indication périopératoire de l'information professionnelle, l'usage dans la dissection aortique étant hors indication),")
    i["correction"]["sources"] = [s.replace("500 µg/kg/min pendant 1 minute", "500 µg/kg en 1 minute") for s in i["correction"]["sources"]]

@spec("068")  # mi11 (R2 qui donnait l'option b) + mi15
def g068(i):
    set_rappel(i, 1, rap("Carboxyhémoglobine : valeurs habituelles", "Moins de 3 % chez le non-fumeur, jusqu'à environ 10 % chez le fumeur.",
        "La carboxyhémoglobine est normalement inférieure à 3 % chez le non-fumeur et peut atteindre environ 10 % chez le fumeur.", None))
    R(i, "correction.pourquoi_juste", "(masque à réserve à 15 l/min, cible SpO2 100 %)", "(masque à réserve à 15 l/min, cible SpO2 100 % ; BTS 2017)")

@spec("062")  # mi11 (R2 : parasitémie > 10 %, contraire au seuil suisse de 2 %)
def g062(i):
    set_rappel(i, 1, rap("Paludisme grave : critères de l'OMS", "Avec P. falciparum : coma, convulsions, détresse respiratoire, choc, acidose, hypoglycémie, anémie sévère, insuffisance rénale, ictère, hémorragie.",
        "Chez un patient porteur de P. falciparum, le paludisme est grave en présence d'un trouble de conscience, de convulsions répétées, d'une détresse respiratoire, d'un choc, d'une acidose, d'une hypoglycémie, d'une anémie sévère, d'une insuffisance rénale, d'un ictère ou d'une hémorragie ; le seuil de parasitémie est un critère distinct, que fixent les recommandations suisses.", None))

@spec("093")  # mi11 (R2 qui redisait la clé)
def g093(i):
    set_rappel(i, 1, rap("Syndrome coronarien aigu : présentations atypiques", "Chez la femme, la personne âgée et la personne diabétique : fatigue, dyspnée, gêne épigastrique, nausées, parfois sans douleur thoracique.",
        "Chez la femme, la personne âgée et la personne diabétique, le syndrome coronarien aigu se présente souvent sans douleur thoracique typique : fatigue, dyspnée, gêne épigastrique, nausées.",
        ["Byrne RA et al., 2023 ESC Guidelines for the management of acute coronary syndromes, Eur Heart J 2023;44:3720-3826"]))

def fn_for(num):
    def fn(it):
        if num in SPEC: SPEC[num](it)
        sans_marques9(it); purge_internes(it); finaliser_sources(it); fix63(it); normaliser_courtes(it)
    return fn

if __name__ == "__main__":
    tot = 0
    for v in VAGUES:
        sauv = f"G/tour9/avant_corrections_20261208k_vague{v}_qcm.json"; dst = f"G/tour9/vague{v}_qcm.json"
        d = json.load(open(sauv, encoding="utf-8"))
        tot += run(sauv, dst, {x["id"]: fn_for(x["id"][-3:]) for x in d})
    print("G9 traités :", tot)
