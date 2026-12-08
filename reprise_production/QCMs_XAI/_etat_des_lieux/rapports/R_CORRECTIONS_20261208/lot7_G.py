# Lot 7 - G/tour9 (08.12.2026, après RE3) : doses (P1), M1 (R1 au critère large), M2 (R2 sourcés), M3 (GT9-045), mineurs.
# Rejouer depuis QCMs_XAI : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot7_G.py   (rejeu depuis les sauvegardes ...h_*)
from lot7_common import *
from lot7_G_r1 import R1, R2
import lot7_G_refs as X
VAGUES = ["01", "02", "03", "04", "05"]

# ---------------------------------------------------------------- P1 : doses
def g005(i):
    S(i, "correction.reponse", "E — ATRA sans attendre (45 mg/m² par jour par voie orale, en deux prises), avec plaquettes et fibrinogène transfusés")
    R(i, "correction.pourquoi_juste", "l'acide tout-trans-rétinoïque (ATRA) est débuté sans attendre",
      "l'acide tout-trans-rétinoïque (ATRA, 45 mg/m² par jour par voie orale en deux prises) est débuté sans attendre")
    R(i, "correction.pourquoi_juste", "pour maintenir le fibrinogène entre 1,0 et 1,5 g/l et les plaquettes entre 30 et 50 G/l.",
      "pour maintenir le fibrinogène au-dessus de 1,0 à 1,5 g/l, les plaquettes au-dessus de 30 à 50 G/l et l'INR sous 1,5 (ELN 2019).")
    R(i, "correction.conduite_suisse", "l'ATRA est débuté en centre d'hématologie", "l'ATRA (45 mg/m² par jour) est débuté en centre d'hématologie")
    R(i, "correction.lecture_examen", "ATRA immédiat et transfusions.", "ATRA immédiat (45 mg/m² par jour) et transfusions (fibrinogène, plaquettes).")
def g095(i):
    S(i, "correction.reponse", "B. Aspirine et prasugrel, pendant douze mois : aspirine 150 à 300 mg per os en charge, puis 75 à 100 mg par jour ; prasugrel 60 mg en charge, puis 10 mg par jour.")
    R(i, "correction.pourquoi_juste", "Les HUG rappellent que l'ESC 2023 donne une préférence au prasugrel (classe IIa).",
      "Les HUG rappellent que l'ESC 2023 donne une préférence au prasugrel (classe IIa). Doses (ESC 2023, information professionnelle Efient) : aspirine 150 à 300 mg per os en charge, puis 75 à 100 mg par jour ; prasugrel 60 mg en charge, puis 10 mg par jour, réduit à 5 mg par jour sous 60 kg ou dès 75 ans. Cette patiente a 74 ans et pèse 66 kg : 10 mg par jour conviennent.")
    R(i, "correction.conduite_suisse", "(prasugrel de préférence, ou ticagrelor)", "(prasugrel 10 mg par jour de préférence, ou ticagrelor 90 mg deux fois par jour)")
    R(i, "correction.lecture_examen", "aspirine + prasugrel (ou ticagrelor) douze mois", "aspirine 75-100 mg + prasugrel 10 mg par jour (ou ticagrelor 90 mg deux fois par jour) douze mois")
    add_src(i, ref("Byrne RA et al., 2023 ESC Guidelines for the management of acute coronary syndromes, Eur Heart J 2023;44:3720-3826 — aspirine 150-300 mg per os (ou 75-250 mg IV) en charge puis 75-100 mg par jour ; prasugrel 60 mg en charge puis 10 mg par jour ; ticagrelor 180 mg puis 90 mg deux fois par jour"),
              ref("European Medicines Agency, Efient (prasugrel), résumé des caractéristiques du produit — 60 mg en dose de charge puis 10 mg par jour ; 5 mg par jour si poids < 60 kg ; âge ≥ 75 ans : usage non recommandé, 5 mg par jour si traitement jugé nécessaire — https://www.ema.europa.eu/en/medicines/human/EPAR/efient"))
def g052(i):
    S(i, "correction.reponse", "D. iSGLT2, antagoniste des minéralocorticoïdes, IEC ou ARNI et bêtabloquant, à doses de départ puis titration (dapagliflozine ou empagliflozine 10 mg par jour, spironolactone 25 mg par jour, ramipril 1,25 mg par jour ou sacubitril/valsartan 49/51 mg deux fois par jour, bisoprolol 1,25 mg par jour).")
    R(i, "correction.pourquoi_juste", "La pression, la kaliémie et le DFGe permettent l'introduction, avec des contrôles de la kaliémie et de la créatinine.",
      "La pression, la kaliémie et le DFGe permettent l'introduction, avec des contrôles de la kaliémie et de la créatinine. Doses de départ (ESC 2021, tableau des doses fondées sur les preuves ; information professionnelle suisse du ramipril) : dapagliflozine 10 mg par jour ou empagliflozine 10 mg par jour ; spironolactone 25 mg par jour ; ramipril 1,25 mg par jour, doublé toutes les une à deux semaines selon la tolérance, ou sacubitril/valsartan 49/51 mg deux fois par jour (24/26 mg si pression basse ou DFGe < 30 ml/min) ; bisoprolol 1,25 mg par jour, titré toutes les deux semaines.")
    add_src(i, ref("McDonagh TA et al., 2021 ESC Guidelines for the diagnosis and treatment of acute and chronic heart failure, Eur Heart J 2021;42:3599-3726 — quatre classes de traitement de l'insuffisance cardiaque à fraction d'éjection réduite et doses de départ"))
def g079(i):
    S(i, "correction.reponse", "B. Administrer la deuxième dose selon le schéma prévu (0,5 ml par voie intramusculaire, deux à six mois après la première).")
    R(i, "correction.pourquoi_juste", "prévoit 2 doses à 0 et 2 mois dès 65 ans.",
      "prévoit 2 doses de 0,5 ml par voie intramusculaire à 0 et 2 mois dès 65 ans (intervalle admis de 2 à 6 mois).")
def g008(i):
    R(i, "correction.pourquoi_juste", "dont la dose peut être augmentée jusqu'à quatre fois.",
      "dont la dose peut être augmentée jusqu'à quatre fois (par exemple cétirizine 10 mg par jour, jusqu'à 40 mg par jour, EAACI 2022).")
    R(i, "correction.lecture_examen", "antihistaminique jusqu'à quatre fois la dose.", "antihistaminique jusqu'à quatre fois la dose (cétirizine jusqu'à 40 mg par jour).")
    add_src(i, ref(X.ZUBERBIER + " — antihistaminique H1 de deuxième génération, dose pouvant être augmentée jusqu'à quatre fois"))
def g060(i):
    R(i, "correction.pourquoi_juste", "pour la fièvre, le paracétamol, l'aspirine étant à éviter.",
      "pour la fièvre, le paracétamol, l'aspirine étant à éviter. Doses de référence (ATA 2016) : propranolol 60 à 80 mg per os toutes les 4 heures ; hydrocortisone 300 mg IV en charge, puis 100 mg toutes les 8 heures ; propylthiouracile 500 à 1000 mg en charge, puis 250 mg toutes les 4 heures, ou méthimazole 60 à 80 mg par jour ; solution saturée d'iodure de potassium, 5 gouttes toutes les 6 heures, au moins une heure après le thionamide.")
    add_src(i, ref("Ross DS et al., 2016 American Thyroid Association Guidelines for Diagnosis and Management of Hyperthyroidism and Other Causes of Thyrotoxicosis, Thyroid 2016;26:1343-1421 — traitement de la crise thyrotoxique : bêtabloquant, thionamide, iode, glucocorticoïde, doses"))
def g066(i):
    R(i, "correction.pourquoi_juste", "avec une antibiothérapie IV empirique par amoxicilline-clavulanate et clindamycine ;",
      "avec une antibiothérapie IV empirique par amoxicilline-clavulanate 2,2 g toutes les 8 heures et clindamycine 600 mg toutes les 6 heures (ou 900 mg toutes les 8 heures) ;")
    R(i, "correction.lecture_examen", "amoxicilline-clavulanate + clindamycine IV.", "amoxicilline-clavulanate 2,2 g toutes les 8 h + clindamycine 600 mg toutes les 6 h IV.")
def g037(i):
    R(i, "correction.pourquoi_juste", "s'accompagnent d'albumine IV (d).", "s'accompagnent d'albumine IV (d), à raison de 8 g par litre d'ascite évacué (EASL 2018, au-delà de 5 litres).")
    add_src(i, ref(X.EASL2018 + " — ponction évacuatrice de plus de 5 litres : albumine 8 g par litre d'ascite retiré"))

# ---------------------------------------------------------------- mineurs
def g054(i): url_medix(i)
def g027(i):
    R(i, "correction.pourquoi_juste", "schéma de crise ou de stress (et non la substitution d'entretien)", "dose de couverture de stress (et non la substitution d'entretien)")
    R(i, "correction.conduite_suisse", "schéma de crise ou de stress, 100 mg IV puis 200 mg/24 h", "dose de couverture de stress, 100 mg IV puis 200 mg/24 h")
def g071(i):
    R(i, "correction.pourquoi_juste", "l'ESC 2022 vise une kaliémie de 4,5 à 5,0 mmol/l en cas de torsades acquises.",
      "l'ESC 2022 recommande de corriger l'hypokaliémie en cas de torsades acquises, en visant le haut de la norme.")
    R(i, "correction.pourquoi_juste", "débit maximal de 10 mmol/h", "débit maximal de 10 mmol/h, avec un contrôle de la kaliémie toutes les 1 à 2 heures pendant la correction")
    R(i, "correction.conduite_suisse", ", kaliémie visée entre 4,5 et 5,0 mmol/l ;", ", kaliémie contrôlée toutes les 1 à 2 heures et amenée vers le haut de la norme ;")
    R(i, "correction.lecture_examen", "cible 4,5–5,0 mmol/l.", "kaliémie contrôlée toutes les 1 à 2 h, cible : haut de la norme.")
    R(i, "correction.sources.3", "correction du potassium vers 4,5–5,0 mmol/l ; texte intégral non rouvert, recommandation relue par synthèse secondaire",
      "correction de l'hypokaliémie ; texte intégral non rouvert, recommandation relue par synthèse secondaire")
def g031(i):
    i["rappels"][1]["sources"] = [X.EASL_CHOL, X.BERGASA]
    add_src(i, ref(X.FITZGERALD + " — signe de Courvoisier : vésicule palpable et indolore chez un patient ictérique, évocatrice d'une obstruction maligne"))
    i["correction"]["sources"] = [s for s in i["correction"]["sources"] if not s.startswith("[Signe de Courvoisier :")]
    add_src(i, ref(X.EASL_CHOL + " — imagerie des voies biliaires (échographie d'abord) devant une cholestase"))

# ---------------------------------------------------------------- M3 : GT9-045 réorienté (l'image réelle est conservée)
def g045(i):
    i["question"] = "Quel examen de la liste faut-il demander en premier pour écarter un déficit en C1-inhibiteur, héréditaire ou acquis ?"
    voisins = ["Tryptase sérique", "IgE spécifiques pour les aliments", "Anticorps antinucléaires", "CRP", "Dosage des IgE totales"]
    i["correct"] = "Dosage du complément C4"
    i["long_menu"] = {"consigne": "Saisissez les premières lettres puis choisissez un terme dans la liste.", "liste": "examens",
                      "reponse_attendue": "Dosage du complément C4", "acceptes": ["Dosage du complément C4"], "voisins": voisins}
    c = i["correction"]
    c["reponse"] = "Dosage du complément C4"
    c["pourquoi_juste"] = ("Gonflement labial indolore, sans urticaire ni prurit, sans réponse à la desloratadine ni à 40 mg de prednisone, chez un homme de 58 ans sous ramipril : le tableau est celui d'un angio-œdème bradykinique, probablement lié à l'IEC, "
        "mais un déficit en C1-inhibiteur, héréditaire ou acquis, donne la même présentation et ne se traite pas de la même façon. Le dosage du complément C4 est le test de dépistage : il est bas dans le déficit en C1-inhibiteur et normal dans l'angio-œdème induit par les IEC (WAO/EAACI 2021). "
        "Le taux et la fonction du C1-inhibiteur complètent le bilan si le C4 est bas. La revue de Muller et Harr (HUG, Rev Med Suisse 2016) rappelle que les IEC sont la première cause médicamenteuse d'angio-œdème bradykinique, même des mois ou des années après le début du traitement.")
    c["pourquoi_pas"] = {
        "Tryptase sérique": "Elle se dose après une réaction anaphylactique ou devant une suspicion de mastocytose ; ici, rien n'évoque une libération mastocytaire : ni urticaire, ni prurit, et aucune réponse aux antihistaminiques.",
        "IgE spécifiques pour les aliments": "Aucun aliment nouveau, aucune réaction immédiate : un mécanisme allergique alimentaire n'est pas en cause, et ces IgE n'écartent pas un déficit en C1-inhibiteur.",
        "Anticorps antinucléaires": "Ils servent à explorer une maladie auto-immune systémique ; ils ne constituent pas le test de dépistage d'un déficit en C1-inhibiteur.",
        "CRP": "Elle mesure l'inflammation ; elle est normale dans l'angio-œdème bradykinique et n'oriente pas vers un déficit en C1-inhibiteur.",
        "Dosage des IgE totales": "Elles sont élevées dans l'atopie ; ce dosage ne renseigne ni sur la voie de la bradykinine ni sur le C1-inhibiteur."}
    c["mecanisme"] = ("Le C1-inhibiteur freine la voie du contact, qui produit la bradykinine ; quand il manque, la bradykinine s'accumule et le C4 est consommé, d'où un C4 bas. "
        "Sous IEC, la bradykinine s'accumule par défaut de dégradation, sans consommation du C4, qui reste normal.")
    c["piege"] = "Attribuer l'œdème à l'IEC sans dosage du C4 et manquer un déficit en C1-inhibiteur, ou demander la tryptase ou des IgE comme pour une allergie."
    c["conduite_suisse"] = ("Aux urgences suisses : surveillance des voies aériennes, arrêt de l'IEC et éviction de la classe à vie (Rev Med Suisse 2020), C4 en première intention puis C1-inhibiteur (taux et fonction) si le C4 est bas, "
        "avis d'immuno-allergologie ; icatibant ou concentré de C1-inhibiteur si l'atteinte est sévère ; un sartan ne se discute qu'avec prudence.")
    c["plus_fausse"] = "Tryptase sérique : c'est le voisin le plus trompeur, car il évoque une allergie ; mais l'absence d'urticaire et l'échec des antihistaminiques l'écartent."
    c["lecture_examen"] = "Angio-œdème labial isolé sous IEC, résistant aux antihistaminiques et aux corticoïdes : C4 pour écarter un déficit en C1-inhibiteur."
    add_src(i, ref(X.MAURER + " — dépistage du déficit en C1-inhibiteur : C4, taux et fonction du C1-inhibiteur — https://doi.org/10.1111/all.15214"))
    i["differentiels"].update({"cible": "déficit en C1-inhibiteur", "cible_nom": "dosage du complément C4 devant un angio-œdème labial isolé, sous ramipril",
                               "discrimines": voisins, "noeud": "examen"})
    i["redaction"]["erreur_grave"] = "Attribuer l'angio-œdème à l'IEC sans dépister un déficit en C1-inhibiteur, ou le traiter comme une allergie histaminique."
    i["rappels"][1] = {"terme": "Voie de la bradykinine", "survol": "La bradykinine, dégradée par l'enzyme de conversion, augmente la perméabilité vasculaire par le récepteur B2.",
        "fenetre": "La bradykinine est produite par le système de contact et dégradée par l'enzyme de conversion ; elle augmente la perméabilité vasculaire par le récepteur B2, ce qui provoque un œdème sans urticaire ni prurit.",
        "sources": ["RMS 2016 (Muller, Harr)", X.MAURER]}

SPEC = {"005": g005, "095": g095, "052": g052, "079": g079, "008": g008, "060": g060, "066": g066, "037": g037,
        "054": g054, "027": g027, "071": g071, "031": g031, "045": g045}

def fn_for(num):
    def fn(it):
        if num in SPEC: SPEC[num](it)
        if num in R1: set_rappel(it, 0, rap(*R1[num]))
        if num in R2: set_rappel(it, 1, rap(*R2[num]))
        purge_internes(it)
        finaliser_sources(it)
        fix63(it); normaliser_courtes(it)
    return fn

if __name__ == "__main__":
    tot = 0
    for v in VAGUES:
        sauv = f"G/tour9/avant_corrections_20261208h_vague{v}_qcm.json"; dst = f"G/tour9/vague{v}_qcm.json"
        d = json.load(open(sauv, encoding="utf-8"))
        fns = {x["id"]: fn_for(x["id"][-3:]) for x in d}
        tot += run(sauv, dst, fns)
    print("G9 traités :", tot)
