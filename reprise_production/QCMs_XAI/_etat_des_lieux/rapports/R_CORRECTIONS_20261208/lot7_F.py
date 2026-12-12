# Lot 7 - F/tour9 (RE3) : M4 doses, M3 (5 doublons réorientés), mineurs m1/m3/m4/m5/m6/m8/m9.
# Rejouer depuis QCMs_XAI : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot7_F.py
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot7_common import *
SAUV = "F/tour9/avant_corrections_20261208h_qcm.json"; DST = "F/tour9/qcm.json"

def opt(i, L): return [o for o in i["options"] if o["lettre"] == L][0]["texte"]

# ---------------------------------------------------------------- M4 : doses
def f005(i):
    S(i, "correction.reponse", "C — " + opt(i, "C") + " ; posologie de l'adulte : métronidazole 250 mg per os trois fois par jour pendant 5 à 7 jours, ou tinidazole 2 g per os en dose unique")
    R(i, "correction.pourquoi_juste", "Le traitement usuel en Suisse est le métronidazole ou le tinidazole.",
      "Le traitement de l'adulte est un nitro-imidazolé : métronidazole 250 mg per os trois fois par jour pendant 5 à 7 jours (première ligne décrite par la Revue Médicale Suisse), ou tinidazole 2 g per os en dose unique.")
    S(i, "correction.conduite_suisse", "En Suisse, la Revue Médicale Suisse décrit comme première ligne le métronidazole 250 mg trois fois par jour pendant 5 à 7 jours ; le tinidazole 2 g en dose unique est l'alternative en une prise. L'éradication se contrôle par un test antigénique ou un examen des selles deux à trois semaines après la fin du traitement.")
    add_src(i, ref("Chappuis F, Gétaz L, Parasitoses digestives d'ici et d'ailleurs, Rev Med Suisse 2011;7:200-202 — Giardia : « métronidazole (Flagyl 3 x 250 mg/jour pendant 5-7 jours) » ; contrôle par antigène « deux ou trois semaines après la fin du traitement » — https://www.revmed.ch/revue-medicale-suisse/2011/revue-medicale-suisse-279/parasitoses-digestives-d-ici-et-d-ailleurs"),
             ref("Médecins Sans Frontières, Guide clinique et thérapeutique, chapitre Protozooses intestinales (diarrhées parasitaires) — giardiase : « tinidazole PO dose unique, adulte : 2 g » — https://medicalguidelines.msf.org/fr/viewport/CG/francais/protozooses-intestinales-diarrhees-parasitaires-16689771.html"))
def f029(i):
    R(i, "correction.reponse", "à traiter avant l'IRM", "à traiter avant l'IRM, par thiamine IV : 200 mg trois fois par jour au minimum, avant tout apport glucosé")
    R(i, "correction.pourquoi_juste", "ne doivent pas retarder la thiamine IV à haute dose, avant tout glucose.",
      "ne doivent pas retarder la thiamine IV à haute dose : 200 mg trois fois par jour au minimum (EFNS 2010), jusqu'à 500 mg trois fois par jour dans les schémas britanniques, avant tout glucose et jusqu'à l'arrêt de l'amélioration clinique.")
    add_src(i, ref("Galvin R et al., EFNS guidelines for diagnosis, therapy and prevention of Wernicke encephalopathy, Eur J Neurol 2010;17:1408-1418 — thiamine 200 mg IV trois fois par jour, avant tout glucose — https://doi.org/10.1111/j.1468-1331.2010.03153.x"),
             ref("Thomson AD, Cook CC, Touquet R, Henry JA, The Royal College of Physicians report on alcohol: guidelines for managing Wernicke's encephalopathy in the Accident and Emergency Department, Alcohol Alcohol 2002;37:513-521 — 500 mg IV trois fois par jour pendant 2 à 3 jours"))
def f031(i):
    S(i, "correction.reponse", "A — Carence en cobalamine d'apport ; cyanocobalamine intramusculaire en premier, en recharge puis en entretien mensuel (posologie dans l'explication)")
    R(i, "correction.pourquoi_juste", "En présence de signes neurologiques, on débute par une recharge intramusculaire, puis un relais oral à forte dose et un apport à vie sont possibles ; la voie orale d'emblée se réserve aux carences sans atteinte neurologique.",
      "En présence de signes neurologiques et d'une anémie macrocytaire, mediX (05/2023) prescrit la cyanocobalamine en ampoules de 1 mg (1 000 µg) par voie intramusculaire, une injection un jour sur deux jusqu'à l'amélioration de l'hémogramme, puis une injection par mois ; un relais oral à forte dose et un apport à vie restent possibles, mais la voie orale d'emblée se réserve aux carences sans atteinte neurologique.")
    S(i, "correction.conduite_suisse", "En Suisse, mediX (révision 05/2023) recommande, devant une anémie macrocytaire avec atteinte neurologique, 1 000 µg de cyanocobalamine par voie intramusculaire tous les 2 jours jusqu'à l'amélioration de l'hémogramme, puis 1 000 µg par mois ; en cas d'atteinte neurologique, la voie parentérale est préférée. Chez le végan, une supplémentation orale à vie est nécessaire.")
    add_src(i, ref("mediX schweiz, Guideline « Vitamin B12-Mangel » (révision 05/2023) — « Bei makrozytärer Anämie mit neurologischen Schäden : 1’000 µg Cyanocobalamin alle 2 Tage bis zur Besserung des Blutbildes, dann Erhaltungstherapie: 1’000 µg monatlich » ; « bei neurologischen Symptomen deshalb eher parenteral behandeln » — " + MEDIX_NEW))
def f002(i):
    d = i["differentiels"]
    d["cible"] = d["cible_nom"] = "Interprétation d'une éosinophilie et d'une coproparasitologie négative au retour des tropiques"
    d["discrimines"] = ["Giardiase symptomatique du voyageur", "Corticothérapie sans dépistage préalable", "Pic de l'éosinophilie selon la phase"]
    d["aspect"] = "valeur d'une coproparasitologie négative devant une éosinophilie tropicale"
    d["facteur_discriminant"] = "Coproparasitologie négative après un séjour tropical avec éosinophilie : elle n'écarte pas une helminthiase tissulaire ; la giardiase n'élève pas les éosinophiles."
def f049(i):
    R(i, "correction.reponse", "fer oral un jour sur deux", "fer oral un jour sur deux (sulfate ferreux 200 mg, soit 65 mg de fer élément)")
    R(i, "correction.pourquoi_juste", "idéalement un jour sur deux (meilleure absorption grâce à une hepcidine plus basse)",
      "à raison d'un comprimé de sulfate ferreux 200 mg (65 mg de fer élément) un jour sur deux (meilleure absorption grâce à une hepcidine plus basse ; la BSG 2021 débute par un comprimé quotidien et passe à un jour sur deux en cas d'intolérance)")
    add_src(i, ref("Snook J et al., British Society of Gastroenterology guidelines for the management of iron deficiency anaemia in adults, Gut 2021;70:2030-2051 — « one tablet per day of ferrous sulphate… if not tolerated, one tablet every other day » ; sulfate ferreux 200 mg = 65 mg de fer élément — https://doi.org/10.1136/gutjnl-2021-325210"))
def f074(i):
    R(i, "correction.reponse", "titré, avec créatinine et potassium à deux semaines", "titré, avec créatinine et potassium à deux semaines (ramipril : 1,25 mg/j au départ pour ce DFG, doublé toutes les 2 à 3 semaines selon la tolérance, jusqu'à 5 mg/j au plus)")
    R(i, "correction.pourquoi_juste", "titré à la dose maximale tolérée, est",
      "titré par paliers (par exemple ramipril 1,25 mg/j, doublé toutes les 2 à 3 semaines selon la tolérance, sans dépasser 5 mg/j pour une clairance de 20 à 50 ml/min/1,73 m², d'après l'information professionnelle suisse), est")
    R(i, "correction.conduite_suisse", "placent l'IEC ou le sartan en tête dans la maladie rénale chronique albuminurique.",
      "placent l'IEC ou le sartan en tête dans la maladie rénale chronique albuminurique ; l'information professionnelle suisse du ramipril (Triatec) prévoit, pour une clairance de la créatinine de 20 à 50 ml/min/1,73 m², une dose initiale de 1,25 mg par jour et une dose maximale de 5 mg par jour.")
    add_src(i, ref("Information professionnelle Triatec (ramipril), Swissmedic / AIPS, mise à jour 08/2026 — « clairance de la créatinine comprise entre 20 et 50 ml/min/1,73 m² : la dose initiale devra être de 1,25 mg par jour et la dose maximale de 5 mg par jour » ; néphropathie : « doubler la dose en l'espace de 2 à 3 semaines » — https://arzneimittelinfo.ch/fr/triatec-226141/information-professionnelle"))
def f079(i):
    R(i, "correction.reponse", "Substitution martiale, gastroscopie", "Substitution martiale (sulfate ferreux 200 mg, soit 65 mg de fer élément, un comprimé par jour à jeun), gastroscopie")
    R(i, "correction.pourquoi_juste", "La conduite est de corriger le fer et d'en chercher la cause :",
      "La conduite est de corriger le fer et d'en chercher la cause. Le fer se donne par voie orale : un comprimé de sulfate ferreux 200 mg (65 mg de fer élément) par jour à jeun, un jour sur deux en cas d'intolérance, avec contrôle de l'hémoglobine dans les 4 semaines et poursuite environ 3 mois après sa normalisation (BSG 2021). Pour la cause :")
    S(i, "correction.conduite_suisse", "La BSG (2021) retient l'endoscopie directe chez la femme non ménopausée au-delà de 50 ans, ou en présence de symptômes d'alarme ; la patiente a 51 ans et des selles molles. Aucune recommandation de la SSG n'a été relue pour cet item.")

# ---------------------------------------------------------------- M3 : réorientation de l'angle de la clé (items du tour 9 seulement)
def f090(i):
    i.update({"setting": "cabinet",
      "vignette": "Un garçon de 9 ans, non circoncis, est amené par sa mère au cabinet de pédiatrie de Delémont : le prépuce ne se rétracte pas du tout et se gonfle comme un ballon à chaque miction ; il a eu deux épisodes de rougeur du gland dans l'année. Le jet est correct, sans fièvre ni douleur. À l'examen, l'ouverture du prépuce est étroite et élastique, sans plaque blanchâtre, le gland ne peut pas être découvert et aucune inflammation n'est présente aujourd'hui. La bandelette urinaire est normale.",
      "question": "Quelle prise en charge de première intention faut-il proposer ?",
      "options": [
        {"lettre": "A", "texte": "Circoncision programmée sous anesthésie générale, comme premier traitement"},
        {"lettre": "B", "texte": "Décalottage forcé sous anesthésie locale, pour rompre les adhérences du prépuce"},
        {"lettre": "C", "texte": "Antibiothérapie orale prolongée, avec toilette quotidienne à l'eau savonneuse"},
        {"lettre": "D", "texte": "Dermocorticoïde local deux fois par jour durant des semaines, avec rétraction douce"},
        {"lettre": "E", "texte": "Abstention jusqu'à l'adolescence, car la rétraction se fera spontanément"}],
      "correct": "D", "classe_options": "conduite",
      "correction": {
        "reponse": "D — Dermocorticoïde local deux fois par jour durant des semaines, avec rétraction douce : bétaméthasone 0,05 à 0,1 %, deux fois par jour pendant 4 à 8 semaines",
        "pourquoi_juste": "Un prépuce qui ne se rétracte pas à 9 ans, avec ballonnement à la miction et balanites récidivantes, est un phimosis symptomatique, donc pathologique, et non l'adhérence physiologique de la petite enfance. Le traitement de première intention est un dermocorticoïde appliqué sur l'anneau étroit avec une rétraction douce : bétaméthasone 0,05 à 0,1 % en crème, deux fois par jour pendant 4 à 8 semaines, qui lève le phimosis chez la majorité des garçons (plus de 80 % dans les séries citées par l'EAU) et évite l'opération. La circoncision est réservée à l'échec, aux récidives sévères ou au lichen scléreux.",
        "pourquoi_pas": {
          "A": "La circoncision n'est pas un premier geste : le dermocorticoïde réussit le plus souvent et conserve le prépuce ; elle reste l'option de l'échec ou du lichen scléreux.",
          "B": "Le décalottage forcé déchire la muqueuse, laisse des cicatrices fibreuses et peut provoquer un paraphimosis ; il est à proscrire.",
          "C": "Il n'y a ni infection active ni fièvre ; l'antibiotique ne traite pas l'étroitesse de l'anneau et expose à des résistances.",
          "E": "Attendre ne convient plus à 9 ans avec des symptômes : la rétraction spontanée est la règle chez le petit enfant, pas lorsque des balanites récidivent et que le prépuce se distend à la miction."},
        "mecanisme": "Le corticoïde local amincit l'anneau fibreux en réduisant l'inflammation et le collagène, ce qui lui rend de l'élasticité ; la rétraction douce et progressive entretient le gain.",
        "piege": "Forcer la rétraction ou opérer d'emblée, alors qu'un traitement local réussit le plus souvent.",
        "conduite_suisse": "Aucune recommandation suisse spécifique n'a été relue pour cet item ; la conduite retenue est celle de l'EAU : dermocorticoïde de première intention, avis de chirurgie pédiatrique en cas d'échec après 4 à 8 semaines, de lichen scléreux ou de balanites récidivantes.",
        "sources": [
          "[European Association of Urology, EAU Guidelines on Paediatric Urology, chapitre « Phimosis and other abnormalities of the penile skin » : corticoïdes topiques 0,05-0,1 % deux fois par jour pendant 4 à 8 semaines — https://uroweb.org/guidelines/paediatric-urology/chapter/phimosis-and-other-abnormalities-of-the-penile-skin]",
          "[Moreno G, Corbalán J, Peñaloza B, Pantoja T, Topical corticosteroids for treating phimosis in boys, Cochrane Database Syst Rev 2014;(9):CD008973 — https://doi.org/10.1002/14651858.CD008973.pub2]"],
        "plus_fausse": "B — Le décalottage forcé crée des cicatrices et peut déclencher un paraphimosis.",
        "lecture_examen": "Prépuce serré à 9 ans, ballonnement à la miction, balanites : phimosis symptomatique ; dermocorticoïde 4 à 8 semaines avant toute circoncision."},
      "differentiels": {"cible": "Phimosis symptomatique de l'enfant : dermocorticoïde local de première intention", "cible_nom": "Phimosis symptomatique de l'enfant : dermocorticoïde local de première intention",
        "discrimines": ["circoncision d'emblée", "décalottage forcé", "antibiothérapie", "abstention"], "aspect": "phimosis serré avec balanites récidivantes chez un garçon de 9 ans", "noeud": "traitement",
        "facteur_discriminant": "Phimosis symptomatique sans lichen scléreux : dermocorticoïde 4 à 8 semaines avec rétraction douce, circoncision seulement après échec."},
      "redaction": {"red_flag": "Prépuce qui se gonfle à la miction et balanites récidivantes à 9 ans.", "sauts": 2, "erreur_grave": "Forcer la rétraction ou opérer d'emblée, sans essai de dermocorticoïde."},
      "rappels": [
        rap("Phimosis physiologique", "Le prépuce devient rétractable avec l'âge ; les adhérences disparaissent spontanément chez la plupart des garçons.",
            "À la naissance, le prépuce est adhérent au gland ; il devient progressivement rétractable avec l'âge, et le phimosis physiologique régresse spontanément chez la grande majorité des garçons avant l'adolescence.",
            ["Øster J, Further fate of the foreskin : incidence of preputial adhesions, phimosis, and smegma among Danish schoolboys, Arch Dis Child 1968;43:200-203"]),
        rap("Lichen scléreux génital", "Plaque blanchâtre, atrophique et sclérosante du prépuce et du gland ; cause de phimosis cicatriciel.",
            "Le lichen scléreux du gland et du prépuce donne des plaques blanchâtres, atrophiques et sclérosantes ; il est une cause de phimosis cicatriciel chez le garçon plus âgé et l'adulte, et il récidive après un traitement local seul.",
            ["Fistarol SK, Itin PH, Diagnosis and treatment of lichen sclerosus : an update, Am J Clin Dermatol 2013;14:27-47"])]})

def f095(i):
    i.update({
      "vignette": "Un homme de 61 ans, hypertendu, est amené aux urgences de l'Hôpital cantonal de Saint-Gall pour une douleur thoracique soudaine, en coup de poignard, irradiant dans le dos depuis trois heures. À l'examen, le pouls radial gauche est à peine perçu ; la pression artérielle est à 168/90 mmHg à droite et à 98/60 mmHg à gauche ; un souffle diastolique est audible au foyer aortique. L'ECG ne montre pas de sus-décalage de ST. L'échocardiographie au lit montre une racine aortique dilatée, un flap intimal dans l'aorte ascendante et un épanchement péricardique de 15 mm avec collapsus de l'oreillette droite ; l'angio-CT confirme une dissection de l'aorte ascendante. Le patient devient agité, la pression tombe à 85/50 mmHg et la fréquence monte à 118/min.",
      "question": "Quelle conduite immédiate est la plus appropriée ?",
      "options": [
        {"lettre": "A", "texte": "Péricardiocentèse à l'aiguille immédiate, avec chirurgie différée après stabilisation"},
        {"lettre": "B", "texte": "Remplissage massif et noradrénaline, avec chirurgie dans les quarante-huit heures"},
        {"lettre": "C", "texte": "Bêtabloquant IV pour une fréquence sous 60/min, avec surveillance en soins intensifs"},
        {"lettre": "D", "texte": "Endoprothèse thoracique en urgence, pour fermer la porte d'entrée de la dissection"},
        {"lettre": "E", "texte": "Bloc opératoire immédiat pour remplacer l'aorte ascendante, sans drainage du péricarde"}],
      "correct": "E", "classe_options": "conduite",
      "correction": {
        "reponse": "E — Bloc opératoire immédiat pour remplacer l'aorte ascendante, sans drainage du péricarde",
        "pourquoi_juste": "Une dissection de l'aorte ascendante (type A), compliquée d'un hémopéricarde avec tamponnade et d'une hypotension, est une urgence chirurgicale absolue : sans opération, la mortalité est de l'ordre de 1 % par heure au début. Le seul traitement qui sauve est le remplacement chirurgical de l'aorte ascendante. La péricardiocentèse est déconseillée, car décomprimer le péricarde peut rouvrir la brèche et précipiter la rupture ; un drainage limité et contrôlé n'est envisagé que si l'arrêt circulatoire est imminent avant l'arrivée au bloc. Un bêtabloquant est dangereux en cas de collapsus, et l'endoprothèse thoracique ne traite pas l'aorte ascendante.",
        "pourquoi_pas": {
          "A": "Évacuer le péricarde rétablit transitoirement la pression, mais peut rouvrir la brèche et aggraver l'hémorragie ; elle n'est pas un traitement de la dissection.",
          "B": "Un remplissage massif élève la pression dans le faux chenal et favorise la rupture ; attendre quarante-huit heures est incompatible avec la mortalité horaire d'une dissection de type A.",
          "C": "Le bêtabloquant est le traitement anti-impulsionnel de la dissection stable ; ici, la pression est effondrée et il aggraverait le bas débit.",
          "D": "L'endoprothèse (TEVAR) vise l'aorte descendante ; elle ne remplace pas l'aorte ascendante, siège de la porte d'entrée et de la tamponnade."},
        "mecanisme": "Le saignement du faux chenal dans le péricarde comprime les cavités droites et réduit le remplissage ; la chirurgie ferme la brèche et remplace le segment atteint, ce que ni le drainage ni le traitement médical ne font.",
        "piege": "Drainer le péricarde à l'aiguille ou temporiser sous traitement médical, alors que seule la chirurgie immédiate sauve.",
        "conduite_suisse": "Aucune recommandation suisse spécifique n'a été relue pour cet item ; la conduite retenue est celle de l'ACC/AHA 2022 et de l'ESC 2024 : chirurgie immédiate d'une dissection de type A, dans un centre de chirurgie cardiaque, après transfert sans délai.",
        "sources": [
          "[Isselbacher EM et al., 2022 ACC/AHA Guideline for the Diagnosis and Management of Aortic Disease, Circulation 2022;146:e334-e482 — dissection de type A : intervention chirurgicale immédiate — https://doi.org/10.1161/CIR.0000000000001106]",
          "[Mazzolai L et al., 2024 ESC Guidelines for the management of peripheral arterial and aortic diseases, Eur Heart J 2024;45:3538-3700]",
          "[Hirst AE Jr, Johns VJ Jr, Kime SW Jr, Dissecting aneurysm of the aorta : a review of 505 cases, Medicine (Baltimore) 1958;37:217-279 — mortalité précoce d'environ 1 % par heure]"],
        "plus_fausse": "A — Le drainage à l'aiguille peut précipiter la rupture et ne traite pas la dissection.",
        "lecture_examen": "Dissection de l'aorte ascendante avec tamponnade et hypotension : bloc immédiat, pas de bêtabloquant, pas de drainage du péricarde."},
      "differentiels": {"cible": "Dissection de type A avec tamponnade : chirurgie immédiate sans péricardiocentèse", "cible_nom": "Dissection de type A avec tamponnade : chirurgie immédiate sans péricardiocentèse",
        "discrimines": ["péricardiocentèse d'emblée", "remplissage massif et chirurgie différée", "bêtabloquant seul", "endoprothèse thoracique"], "aspect": "complication hémodynamique : hémopéricarde et hypotension", "noeud": "urgence",
        "facteur_discriminant": "Type A avec tamponnade et hypotension : seul le bloc immédiat sauve ; le drainage à l'aiguille et le bêtabloquant sont dangereux."},
      "redaction": {"red_flag": "Dissection de l'aorte ascendante avec épanchement péricardique et pression à 85/50 mmHg.", "sauts": 2, "erreur_grave": "Drainer le péricarde ou temporiser sous traitement médical, au lieu d'opérer sans délai."},
      "rappels": [
        rap("Pouls et pressions asymétriques", "Une différence de pression systolique de plus de 20 mmHg entre les deux bras, ou un pouls manquant, évoque une atteinte de l'aorte ou de ses branches.",
            "Un pouls radial à peine perçu et une différence de pression de plus de 20 mmHg entre les deux bras sont des signes d'atteinte de l'aorte ou de ses branches ; l'asymétrie se recherche systématiquement devant une douleur thoracique transfixiante.",
            ["Mazzolai L et al., 2024 ESC Guidelines for the management of peripheral arterial and aortic diseases, Eur Heart J 2024;45:3538-3700"]),
        rap("Tamponnade péricardique", "Hypotension, turgescence jugulaire et bruits du cœur assourdis ; l'échocardiographie montre un collapsus des cavités droites.",
            "La tamponnade associe hypotension, turgescence jugulaire et bruits du cœur assourdis ; l'échocardiographie montre l'épanchement avec collapsus de l'oreillette ou du ventricule droit en diastole, et un pouls paradoxal.",
            ["Adler Y et al., 2015 ESC Guidelines for the diagnosis and management of pericardial diseases, Eur Heart J 2015;36:2921-2964"])]})

def f038(i):
    i.update({
      "vignette": "Une femme de 51 ans, enseignante à Neuchâtel, se plaint depuis huit mois de douleurs osseuses diffuses et de difficultés à monter les escaliers. Pour des règles très abondantes, elle a reçu en deux ans quatre perfusions de carboxymaltose ferrique, la dernière il y a quatre mois ; l'hémoglobine est remontée à 128 g/l. À l'examen, la pression des côtes et du bassin est douloureuse et la marche dandinante. Le bilan montre des phosphatases alcalines à 240 U/l, une calcémie à 2,28 mmol/l, une phosphatémie à 0,41 mmol/l, une PTH à la limite supérieure, une 25-OH-vitamine D à 68 nmol/l, une créatinine normale et une réabsorption tubulaire du phosphate abaissée ; le cliché du bassin montre des fissures corticales symétriques des branches ischio-pubiennes.",
      "question": "Quel diagnostic faut-il retenir ?",
      "options": [
        {"lettre": "A", "texte": "Ostéoporose post-ménopausique, à confirmer par une ostéodensitométrie"},
        {"lettre": "B", "texte": "Ostéomalacie par déficit en phosphate, induite par le carboxymaltose ferrique"},
        {"lettre": "C", "texte": "Ostéomalacie carentielle par manque d'apport ou de synthèse de vitamine D"},
        {"lettre": "D", "texte": "Ostéomalacie oncogénique, par une tumeur mésenchymateuse sécrétant du FGF23"},
        {"lettre": "E", "texte": "Hyperparathyroïdie primitive avec résorption osseuse sous-périostée marquée"}],
      "correct": "B", "classe_options": "diagnostic",
      "correction": {
        "reponse": "B — Ostéomalacie par déficit en phosphate, induite par le carboxymaltose ferrique",
        "pourquoi_juste": "Douleurs osseuses, faiblesse proximale, démarche dandinante, phosphatases alcalines élevées, stries de Looser et phosphatémie effondrée avec perte rénale de phosphate, alors que la calcémie, la PTH et la 25-hydroxyvitamine D sont normales, après des perfusions répétées de carboxymaltose ferrique : c'est une ostéomalacie hypophosphatémique iatrogène. Le carboxymaltose ferrique augmente le FGF23, qui bloque la réabsorption tubulaire du phosphate ; l'hypophosphatémie prolongée empêche la minéralisation de l'os. On arrête le carboxymaltose, on choisit au besoin un autre fer intraveineux moins exposé à cet effet (dérisomaltose), on supplémente le phosphate par voie orale (phosphate élémentaire 500 mg deux fois par jour, titré tous les 3 à 4 jours selon la phosphatémie, à distance du calcium), avec du calcitriol 0,25 µg une à deux fois par jour dans les formes modérées à sévères, et on suit la phosphatémie.",
        "pourquoi_pas": {
          "A": "Une ostéoporose ne donne ni stries de Looser, ni phosphatases alcalines élevées, ni hypophosphatémie profonde.",
          "C": "La carence en vitamine D se traite par cholécalciférol (par exemple 100 000 UI par voie orale toutes les deux semaines pendant deux mois, puis 2 000 UI/j, avec 1 000 mg de calcium élémentaire par jour), mais ici la 25-OH-vitamine D est à 68 nmol/l et la calcémie normale : elle n'explique pas le tableau.",
          "D": "Une tumeur sécrétant du FGF23 donne le même profil biologique, mais le contexte de perfusions répétées de carboxymaltose et la chronologie rendent la cause iatrogène bien plus probable ; on la recherche si l'hypophosphatémie persiste après l'arrêt.",
          "E": "L'hyperparathyroïdie primitive donne une hypercalcémie et une PTH élevée, pas une hypophosphatémie avec calcémie et PTH normales."},
        "mecanisme": "Le carboxymaltose ferrique élève le FGF23, qui diminue la réabsorption rénale du phosphate (phosphaturie) et la synthèse de calcitriol ; le défaut de phosphate bloque la minéralisation de l'ostéoïde.",
        "piege": "Prendre toute ostéomalacie pour une carence en vitamine D et prescrire de la vitamine D seule, sans repérer la cause médicamenteuse.",
        "conduite_suisse": "En Suisse, l'information professionnelle du carboxymaltose ferrique (Ferinject) signale l'hypophosphatémie, y compris symptomatique avec ostéomalacie, et demande de surveiller la phosphatémie chez les patients exposés à des perfusions répétées à forte dose.",
        "sources": [
          "[Ta B, Baddock S, Ludington J, Sheu A, Hypophosphataemia following iron infusion: a narrative review of an increasingly recognised complication, Intern Med J (en ligne) — phosphate élémentaire 500 mg deux fois par jour, titré tous les 3-4 jours ; calcitriol 0,25 µg une à deux fois par jour dans les formes modérées à sévères ; appui non suisse — https://doi.org/10.1111/imj.70576]",
          "[Schaefer B et al., Hypophosphatemia after intravenous iron therapy: comprehensive review of clinical findings and recommendations for management, Bone 2022;154:116202 — https://doi.org/10.1016/j.bone.2021.116202]",
          "[Wolf M et al., Effects of iron isomaltoside vs ferric carboxymaltose on hypophosphatemia in iron-deficiency anemia : two randomized clinical trials, JAMA 2020;323:432-443]",
          "[Schaefer B et al., Hypophosphataemia after treatment of iron deficiency with intravenous ferric carboxymaltose or iron isomaltoside : a systematic review and meta-analysis, Br J Clin Pharmacol 2021;87:2256-2273]",
          "[Information professionnelle du carboxymaltose ferrique [Ferinject] (Vifor), AIPS — hypophosphatémie, ostéomalacie, surveillance de la phosphatémie — https://www.swissmedicinfo.ch]",
          "[Minisola S et al., Osteomalacia and vitamin D status : a clinical update 2020, JBMR Plus 2021;5:e10447 — 50 000 UI de vitamine D par semaine pendant 8 à 12 semaines, calcium élémentaire 1 000 mg/j — https://pmc.ncbi.nlm.nih.gov/articles/PMC7839817/]",
          "[Revue Médicale Suisse, Vitamine D : actualité et recommandations, 2011;7(319) — « 100 000 UI de vitamine D3 toutes les deux semaines durant deux mois suivie de 2000 UI par jour » — https://www.revmed.ch/revue-medicale-suisse/2011/revue-medicale-suisse-319/vitamine-d-actualite-et-recommandations]"],
        "plus_fausse": "C — Donner de la vitamine D et du calcium sans corriger le phosphate laisserait l'ostéomalacie évoluer.",
        "lecture_examen": "Ostéomalacie avec hypophosphatémie, vitamine D et PTH normales, après carboxymaltose ferrique répété : ostéomalacie hypophosphatémique iatrogène."},
      "differentiels": {"cible": "Ostéomalacie hypophosphatémique induite par le fer intraveineux", "cible_nom": "Ostéomalacie hypophosphatémique induite par le fer intraveineux",
        "discrimines": ["perte osseuse de la ménopause", "carence en vitamine D", "phosphaturie tumorale", "adénome parathyroïdien"], "aspect": "hypophosphatémie par FGF23 après carboxymaltose ferrique répété", "noeud": "iatrogenie",
        "facteur_discriminant": "Phosphatémie très basse avec perte rénale de phosphate, calcium, PTH et vitamine D normaux, après carboxymaltose ferrique répété : cause iatrogène."},
      "redaction": {"red_flag": "Phosphatémie à 0,41 mmol/l après quatre perfusions de carboxymaltose ferrique.", "sauts": 2, "erreur_grave": "Prescrire de la vitamine D seule et poursuivre le fer intraveineux responsable."},
      "rappels": [
        i["rappels"][0],
        rap("Régulation rénale du phosphate", "Le phosphate est réabsorbé dans le tube proximal ; la PTH et le FGF23 en freinent la réabsorption.",
            "Le phosphate est réabsorbé dans le tube proximal par des cotransporteurs sodium-phosphate ; la PTH et le FGF23 diminuent cette réabsorption, d'où une perte rénale de phosphate qui se mesure par la réabsorption tubulaire du phosphate.",
            ["Bergwitz C, Jüppner H, Regulation of phosphate homeostasis by PTH, vitamin D, and FGF23, Annu Rev Med 2010;61:91-104"])]})

def f064(i):
    i.update({
      "vignette": "Un homme de 35 ans pesant 80 kg arrive au centre des grands brûlés du CHUV, à Lausanne, une heure après l'incendie de son appartement ; les brûlures du deuxième degré profond et du troisième degré couvrent environ 40 % de sa surface corporelle. À l'examen, il est conscient, la pression artérielle est à 112/70 mmHg et la fréquence à 118/min. L'albuminémie, à 36 g/l à l'admission, est à 24 g/l quatre heures après l'accident, et des œdèmes se constituent. Il n'a aucun antécédent hépatique ou rénal, et sa bandelette urinaire ne montre pas de protéinurie.",
      "question": "Quel mécanisme explique principalement cette baisse précoce de l'albuminémie ?",
      "options": [
        {"lettre": "A", "texte": "Une fuite d'albumine vers l'interstitium, par hyperperméabilité capillaire des premières heures"},
        {"lettre": "B", "texte": "Une chute de la synthèse hépatique d'albumine, provoquée par la réponse inflammatoire aiguë de la brûlure"},
        {"lettre": "C", "texte": "Une dénutrition protéino-énergétique installée de longue date, avant la brûlure"},
        {"lettre": "D", "texte": "Une perte urinaire d'albumine par une atteinte glomérulaire aiguë, secondaire au traumatisme"},
        {"lettre": "E", "texte": "Une simple dilution par les perfusions de départ, sans aucun passage de protéines dans les tissus"}],
      "correct": "A", "classe_options": "mecanisme", "calcul": None,
      "correction": {
        "reponse": "A — Une fuite d'albumine vers l'interstitium, par hyperperméabilité capillaire des premières heures",
        "pourquoi_juste": "Une brûlure étendue libère des médiateurs inflammatoires qui augmentent la perméabilité capillaire dans la zone brûlée et à distance : l'eau et les protéines, albumine comprise, passent dans l'interstitium. Cette fuite est maximale dans les 8 à 12 premières heures et explique la chute rapide de l'albuminémie, l'hypovolémie et les œdèmes. La baisse de synthèse hépatique (la réponse de phase aiguë favorise d'autres protéines) n'intervient que sur plusieurs jours, la bandelette est négative et aucune cause de dénutrition n'est décrite. Cette fuite fonde le choix initial de cristalloïdes dans la réanimation du brûlé.",
        "pourquoi_pas": {
          "B": "La synthèse hépatique diminue en quelques jours ; elle n'abaisse pas l'albumine de 12 g/l en quatre heures.",
          "C": "Une dénutrition antérieure aurait donné une albuminémie basse dès l'admission ; elle était à 36 g/l.",
          "D": "La bandelette urinaire ne montre pas de protéinurie et aucune atteinte rénale n'est décrite.",
          "E": "Les perfusions ajoutent une dilution modeste, mais ne suffisent pas à expliquer une chute de cette ampleur avec œdèmes ; la fuite capillaire en est la cause principale."},
        "mecanisme": "Les cytokines et les médiateurs vasoactifs de la brûlure ouvrent les jonctions endothéliales ; l'albumine, normalement retenue dans le plasma, rejoint l'interstitium, avec l'eau, et abaisse la pression oncotique.",
        "piege": "Attribuer la baisse à une dénutrition ou à un défaut de synthèse et compenser tôt par de l'albumine, qui fuirait elle aussi.",
        "conduite_suisse": "Aucune recommandation suisse spécifique n'a été relue pour cet item ; la conduite des centres de grands brûlés suit les recommandations de l'American Burn Association : cristalloïdes dans la phase initiale, place de l'albumine discutée après 8 à 12 heures.",
        "sources": [
          "[Demling RH, The burn edema process : current concepts, J Burn Care Rehabil 2005;26:207-227]",
          "[Pham TN, Cancio LC, Gibran NS, American Burn Association practice guidelines : burn shock resuscitation, J Burn Care Res 2008;29:257-266]"],
        "plus_fausse": "C — Une dénutrition préalable aurait déjà abaissé l'albuminémie à l'admission.",
        "lecture_examen": "Brûlure étendue, albumine qui passe de 36 à 24 g/l en quatre heures avec œdèmes, sans protéinurie : fuite capillaire, pas dénutrition ni défaut de synthèse."},
      "differentiels": {"cible": "Hypoalbuminémie de fuite capillaire du brûlé étendu", "cible_nom": "Hypoalbuminémie de fuite capillaire du brûlé étendu",
        "discrimines": ["défaut de synthèse hépatique", "dénutrition antérieure", "perte urinaire", "dilution isolée"], "aspect": "albuminémie qui chute en quatre heures chez un brûlé à 40 %", "noeud": "mecanisme",
        "facteur_discriminant": "Albumine de 36 à 24 g/l en quatre heures avec œdèmes, sans protéinurie : hyperperméabilité capillaire, maximale dans les premières heures."},
      "redaction": {"red_flag": "Albuminémie de 36 à 24 g/l en quatre heures chez un brûlé à 40 %.", "sauts": 2, "erreur_grave": "Attribuer la baisse précoce à une dénutrition ou à un défaut de synthèse."},
      "rappels": [
        rap("Surface brûlée", "Chez l'adulte, la règle des 9 de Wallace estime la surface ; les brûlures du premier degré ne comptent pas.",
            "Chez l'adulte, la règle des 9 de Wallace attribue 9 % à la tête, à chaque membre supérieur et à chaque face du tronc par moitié, et 18 % à chaque membre inférieur ; seules les brûlures du deuxième et du troisième degré entrent dans le calcul.",
            ["Pham TN, Cancio LC, Gibran NS, American Burn Association practice guidelines : burn shock resuscitation, J Burn Care Res 2008;29:257-266"]),
        rap("Albumine plasmatique", "Protéine de synthèse hépatique qui assure l'essentiel de la pression oncotique ; demi-vie d'environ 20 jours.",
            "L'albumine est synthétisée par le foie, assure l'essentiel de la pression oncotique du plasma et a une demi-vie d'environ vingt jours ; une chute en quelques heures évoque une redistribution plutôt qu'un défaut de production.",
            ["Levitt DG, Levitt MD, Human serum albumin homeostasis : a new look at the roles of synthesis, catabolism, renal and gastrointestinal excretion, and the clinical value of serum albumin measurements, Int J Gen Med 2016;9:229-255"])]})

def f067(i):
    i.update({
      "vignette": "Un homme de 24 ans, étudiant à Fribourg, consulte son médecin de famille parce que ses urines sont devenues brun-rouge depuis trois jours et que ses paupières gonflent le matin. Il a eu une angine il y a trois semaines. Il n'a ni fièvre ni douleur lombaire. À l'examen, la pression artérielle est à 158/96 mmHg et les chevilles sont à peine gonflées. La bandelette urinaire montre une hématurie abondante et une protéinurie à deux croix ; le sédiment contient des hématies déformées et des cylindres hématiques. La créatinine est à 142 µmol/l (88 µmol/l il y a un an), l'albuminémie à 36 g/l, le complément C3 est bas, le C4 normal, et l'antistreptolysine O est élevée.",
      "question": "Quelle entité de la liste explique l'ensemble des anomalies ?",
      "correct": "Glomérulonéphrite aiguë post-streptococcique",
      "correction": {
        "reponse": "Glomérulonéphrite aiguë post-streptococcique — syndrome néphritique aigu, avec hypocomplémentémie C3 et ASLO élevée trois semaines après une angine",
        "pourquoi_juste": "Urines brun-rouge, œdème des paupières, hypertension, hématurie avec hématies déformées et cylindres hématiques, protéinurie modeste et créatinine en hausse définissent un syndrome néphritique aigu. Le délai de trois semaines après une angine, un C3 bas avec C4 normal et une ASLO élevée désignent la glomérulonéphrite post-streptococcique. L'albuminémie est conservée et la protéinurie reste modérée : ce n'est pas un syndrome néphrotique. Le C3 se normalise en six à huit semaines.",
        "pourquoi_pas": {
          "Néphropathie à IgA": "Elle donne aussi une hématurie macroscopique après une infection des voies aériennes, mais en un à deux jours, avec un complément normal.",
          "Glomérulonéphrite membrano-proliférative": "Elle associe aussi un C3 bas, mais l'hypocomplémentémie persiste au-delà de huit semaines et la protéinurie est souvent néphrotique ; le contexte streptococcique manque.",
          "Syndrome néphrotique": "Il réalise une protéinurie massive avec hypoalbuminémie et œdèmes blancs et mous, sans hématurie inflammatoire ; ici, l'albuminémie est normale.",
          "Lithiase urinaire": "Elle provoque une colique néphrétique avec hématurie à globules réguliers, sans cylindres hématiques, hypertension ni hypocomplémentémie.",
          "Pyélonéphrite aiguë": "Elle donne fièvre, douleur lombaire et leucocyturie bactérienne, sans cylindres hématiques ni C3 bas."},
        "mecanisme": "Des complexes immuns formés après l'infection streptococcique se déposent dans les glomérules et activent le complément par la voie alterne, ce qui consomme le C3 et provoque une inflammation endocapillaire avec hématurie, rétention de sel et hypertension.",
        "piege": "Confondre l'œdème et la protéinurie avec un syndrome néphrotique, alors que l'hématurie à globules déformés signe l'atteinte néphritique.",
        "conduite_suisse": "Aucune recommandation suisse spécifique n'a été relue pour cet item ; la conduite retenue est celle de la KDIGO 2021 : traitement de soutien (restriction sodée, diurétique, antihypertenseur), contrôle de la créatinine et du C3, avis néphrologique si la fonction rénale se dégrade.",
        "sources": [
          "[KDIGO Glomerular Diseases Work Group, KDIGO 2021 Clinical Practice Guideline for the Management of Glomerular Diseases, Kidney Int 2021;100(4S):S1-S276]",
          "[Rodriguez-Iturbe B, Haas M, Post-streptococcal glomerulonephritis, in : Ferretti JJ, Stevens DL, Fischetti VA (éd.), Streptococcus pyogenes : Basic Biology to Clinical Manifestations, University of Oklahoma Health Sciences Center, 2016 — https://www.ncbi.nlm.nih.gov/books/NBK333429/]"],
        "plus_fausse": "Syndrome néphrotique : la protéinurie et l'œdème rappellent un syndrome néphrotique, mais l'albuminémie est normale et l'hématurie inflammatoire signe l'atteinte néphritique.",
        "lecture_examen": "Hématurie à globules déformés, cylindres hématiques, hypertension, C3 bas trois semaines après une angine, albuminémie normale : glomérulonéphrite post-streptococcique."},
      "differentiels": {"cible": "syndrome néphritique aigu post-infectieux", "cible_nom": "syndrome néphritique aigu avec C3 bas trois semaines après une angine",
        "discrimines": ["Néphropathie à IgA", "Glomérulonéphrite membrano-proliférative", "Syndrome néphrotique", "Lithiase urinaire", "Pyélonéphrite aiguë"], "aspect": "hématurie à globules déformés, hypertension et C3 bas après une angine", "noeud": "diagnostic",
        "facteur_discriminant": "Cylindres hématiques et C3 bas trois semaines après une angine, albuminémie conservée : glomérulonéphrite post-streptococcique, non néphrotique."},
      "redaction": {"red_flag": "Urines brun-rouge avec hypertension et créatinine en hausse trois semaines après une angine.", "sauts": 2, "erreur_grave": "Retenir un syndrome néphrotique sur l'œdème et la protéinurie, sans lire le sédiment."},
      "rappels": [
        rap("Sédiment urinaire", "Des hématies déformées (acanthocytes) et des cylindres hématiques indiquent une origine glomérulaire de l'hématurie.",
            "Des hématies déformées (acanthocytes) et des cylindres hématiques indiquent une origine glomérulaire de l'hématurie ; une hématurie à globules réguliers oriente vers les voies urinaires.",
            ["KDIGO Glomerular Diseases Work Group, KDIGO 2021 Clinical Practice Guideline for the Management of Glomerular Diseases, Kidney Int 2021;100(4S):S1-S276"]),
        rap("Complément sérique C3 et C4", "Un C3 bas avec C4 normal oriente vers une activation de la voie alterne ; la normalisation en 6 à 8 semaines est attendue dans les formes post-infectieuses.",
            "Un C3 bas avec un C4 normal oriente vers une activation de la voie alterne du complément ; dans les glomérulonéphrites post-infectieuses, le C3 se normalise en six à huit semaines, ce qui sépare ces formes des atteintes à hypocomplémentémie persistante.",
            ["Rodriguez-Iturbe B, Haas M, Post-streptococcal glomerulonephritis, in : Streptococcus pyogenes : Basic Biology to Clinical Manifestations, University of Oklahoma Health Sciences Center, 2016"])]})
    lm = i["long_menu"]; lm["reponse_attendue"] = "Glomérulonéphrite aiguë post-streptococcique"; lm["acceptes"] = ["Glomérulonéphrite aiguë post-streptococcique"]
    lm["voisins"] = ["Néphropathie à IgA", "Glomérulonéphrite membrano-proliférative", "Syndrome néphrotique", "Lithiase urinaire", "Pyélonéphrite aiguë"]

# ---------------------------------------------------------------- mineurs
def f033(i):
    url_medix(i)
    S(i, "rappels.0.fenetre", "Après une gastrectomie totale, la malabsorption expose à des carences multiples (vitamine B12, fer, calcium, vitamine D, folates) et à un syndrome de dumping ; un suivi nutritionnel et biologique régulier est nécessaire.")
def f037(i):
    R(i, "correction.pourquoi_juste", "En Suisse, la prophylaxie par vitamine D est de 400 UI/j la première année ; dès le deuxième anniversaire, l'amendement pédiatrique de 2016 la réserve aux groupes à risque, à 600 UI/j.",
      "En Suisse, la prophylaxie par vitamine D est de 400 UI/j la première année ; les recommandations de 2012 prévoyaient 600 UI/j pour les deuxième et troisième années, et l'amendement pédiatrique de 2016 ne maintient une prescription fixe de 600 UI/j que dès le deuxième anniversaire et pour les groupes à risque, ce qu'est cet enfant de 18 mois à peau foncée, allaité longtemps sans supplément.")
    R(i, "correction.conduite_suisse", "En Suisse, la prophylaxie par vitamine D est de 400 UI/j durant la première année ;",
      "En Suisse, la prophylaxie par vitamine D est de 400 UI/j durant la première année (pour la deuxième année, l'enfant de 18 mois relève des recommandations de 2012, 600 UI/j, et reste de toute façon un groupe à risque) ;")
    set_rappel(i, 0, rap("Phosphatases alcalines", i["rappels"][0]["survol"], i["rappels"][0]["fenetre"],
        ["Lowe D, Sanvictores T, Zubair M, John S, Alkaline Phosphatase, StatPearls, StatPearls Publishing, Treasure Island (FL), 2023"]))
    i["rappels"][1]["sources"] = ["l'Allemand D, Laimbacher J et al., Swiss recommendations on vitamin D prophylaxis in paediatrics, Paediatric Amendment 2016 du rapport de la Commission fédérale de l'alimentation « Vitamin D deficiency : evidence, safety, and recommendations for the Swiss population » (OFSP)",
                                  "Bischoff-Ferrari HA, Rizzoli R, Burckhardt P et al., Vitamin D deficiency : evidence, safety, and recommendations for the Swiss population, rapport d'experts de la Commission fédérale de l'alimentation, Berne, 2012"]
    i["correction"]["sources"] = [s for s in i["correction"]["sources"] if not s.startswith("[smarter medicine")]  # m4 : source hors sujet (adulte jeune sain)

def f008(i):
    i["rappels"][0]["sources"] = ["Loi fédérale sur l'analyse génétique humaine (LAGH, RS 810.12), art. 21 al. 1 let. b : analyse présymptomatique, conseil génétique avant et après l'analyse (non directif, temps de réflexion) — https://www.fedlex.admin.ch/eli/cc/2022/537/fr",
                                  "Loi fédérale sur l'analyse génétique humaine (LAGH, RS 810.12), art. 6 (information) et art. 21 al. 1 let. a : analyse diagnostique, conseil génétique avant et après l'analyse — https://www.fedlex.admin.ch/eli/cc/2022/537/fr"]
def f051(i): R(i, "rappels.0.fenetre", "; le diagnostic est clinique et le bilan comprend la créatinine et la ferritine.", " ; le diagnostic est clinique.")
def f061(i): R(i, "rappels.0.fenetre", ", ainsi que sur des marqueurs biologiques ;", " ;")
def f021(i): R(i, "rappels.0.fenetre", " et, selon le contexte, des sérologies.", ".")
def f091(i): R(i, "rappels.0.fenetre", ", ou une disposition légale ou un droit d'aviser prévu par la loi.", ", ou une disposition légale.")

SPEC = {"002": f002, "005": f005, "029": f029, "031": f031, "049": f049, "074": f074, "079": f079, "038": f038, "064": f064, "067": f067, "090": f090, "095": f095,
        "033": f033, "037": f037, "008": f008, "051": f051, "061": f061, "021": f021, "091": f091}

def fn_for(num):
    def fn(it):
        if num in SPEC: SPEC[num](it)
        purge_internes(it)
        finaliser_sources(it)
        fix63(it); normaliser_courtes(it)
    return fn

if __name__ == "__main__":
    d = json.load(open(SAUV, encoding="utf-8"))
    fns = {x["id"]: fn_for(x["id"][-3:]) for x in d}
    n = run(SAUV, DST, fns); print("F9 traités :", n)
