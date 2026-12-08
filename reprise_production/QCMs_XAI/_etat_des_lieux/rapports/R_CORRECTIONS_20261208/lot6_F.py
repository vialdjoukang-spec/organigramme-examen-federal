# Lot 6 - F/tour9 : M1 (B12 FT9-033), M2 (FT9-007), M3 (FT9-037), M4 (R1 qui nomment la clé), M6 (sources/R2), mineurs FT9-091/092/093/097.
# Rejouer depuis QCMs_XAI : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot6_F.py
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot4_lib import R, S, run
from lot6_common import rap, set_rappel, finaliser_sources
SAUV = "F/tour9/avant_corrections_20261208g_qcm.json"; DST = "F/tour9/qcm.json"

MEDIX = ("[mediX schweiz, Guideline « Vitamin B12-Mangel » (révision 05/2023) — « Bei makrozytärer Anämie mit neurologischen Schäden : "
 "1’000 µg Cyanocobalamin alle 2 Tage bis zur Besserung des Blutbildes, dann Erhaltungstherapie: 1’000 µg monatlich » ; hydroxocobalamine "
 "[Vitarubin Depot] : « In akuten Fällen 2–3-mal wöchentlich 1’000µg, dann wöchentlich für einen Monat, anschliessend alle 2–3 Monate » ; "
 "après gastrectomie, la voie orale reste possible, jusqu'à 2’000 µg — https://www.medix.ch/wissen/guidelines/kurzversion/blutkrankheiten/vitamin-b12-mangel/]")

# ---- R1 : notion amont qui ne nomme ni la clé ni son mécanisme (terme, survol, fenetre, sources|None)
R1 = {
"003": ("Facteurs de risque du cancer colorectal", "Âge > 50 ans, antécédent familial, maladie inflammatoire de l'intestin, polypes, tabac, alcool, viandes transformées.",
  "Le risque de cancer colorectal augmente avec l'âge (surtout après 50 ans), un antécédent familial, une maladie inflammatoire chronique de l'intestin, des polypes antérieurs, le tabac, l'alcool et une alimentation riche en viandes transformées.", ["Ligue suisse contre le cancer, Cancer colorectal : facteurs de risque (krebsliga.ch)"]),
"005": ("Diarrhée graisseuse après un voyage", "Selles molles, graisseuses, flatulences et ballonnements persistant après un séjour en zone d'endémie.",
  "Une diarrhée persistante avec ballonnements, flatulences et selles graisseuses, après un voyage ou la consommation d'eau non traitée, évoque une cause parasitaire digestive ; l'examen parasitologique des selles, répété, en est le premier temps.", ["CDC, Yellow Book 2024 : Travelers' diarrhea"]),
"006": ("HbA1c", "Reflète la glycémie moyenne des deux à trois derniers mois ; faussée par une anémie hémolytique ou une hémoglobinopathie.",
  "L'hémoglobine glyquée reflète la glycémie moyenne des deux à trois derniers mois ; elle peut être faussement basse en cas d'anémie hémolytique, de saignement récent ou de transfusion, et faussement modifiée par une hémoglobinopathie.", None),
"007": ("Cytologie cervicale : système de Bethesda", "Les anomalies vont de ASC-US et LSIL à HSIL, cellules glandulaires atypiques et carcinome.",
  "La cytologie cervicale se rapporte au système de Bethesda : ASC-US, ASC-H, LSIL (lésion de bas grade), HSIL (lésion de haut grade), cellules glandulaires atypiques et carcinome ; le résultat conditionne le délai et la nature de l'investigation.", None),
"009": ("Mélanome avancé", "Résécable ou non ; le traitement dépend du stade et du profil moléculaire de la tumeur.",
  "Un mélanome non résécable ou métastatique se traite par un traitement systémique choisi selon le stade, l'état général et le profil moléculaire de la tumeur ; la décision se prend en réunion multidisciplinaire d'oncologie.", None),
"012": ("Classification KDIGO de la maladie rénale", "DFG en six stades (G1 à G5) et albuminurie en trois catégories (A1 à A3).",
  "La maladie rénale chronique se classe selon le DFG estimé (G1 ≥ 90 à G5 < 15 ml/min/1,73 m²) et la catégorie d'albuminurie (A1 à A3 d'après le rapport albumine/créatinine) ; le pronostic et les adaptations thérapeutiques en dépendent.", None),
"018": ("Ostéoporose secondaire : fréquence", "Une cause secondaire se retrouve chez une part importante des patients, surtout chez l'homme.",
  "Une cause secondaire, maladie ou médicament, est trouvée chez une part importante des patients ostéoporotiques, surtout chez l'homme ; elle se cherche avant de débuter un traitement osseux.", None),
"019": ("Ostéoporose iatrogène", "Glucocorticoïdes pris plus de trois mois, inhibiteurs de l'aromatase, privation androgénique, inhibiteurs de la pompe à protons.",
  "Les glucocorticoïdes pris plus de trois mois, les inhibiteurs de l'aromatase, la privation androgénique, certains antiépileptiques et les inhibiteurs de la pompe à protons abaissent la densité osseuse ; l'anamnèse médicamenteuse précède le bilan biologique.", None),
"020": ("Symptômes d'un déficit androgénique", "Baisse de libido, dysfonction érectile, fatigue et perte de masse musculaire : évocateurs mais peu spécifiques.",
  "La baisse de libido, la dysfonction érectile, la fatigue et la perte de masse musculaire sont évocatrices mais peu spécifiques ; le diagnostic repose sur les symptômes et sur un dosage biologique.", None),
"021": ("Diarrhée chronique : démarche", "On distingue diarrhée aqueuse, graisseuse et inflammatoire ; bilan de première ligne ciblé.",
  "Une diarrhée chronique (plus de quatre semaines) se classe en aqueuse, graisseuse ou inflammatoire ; le bilan de première ligne comprend hémogramme, CRP, ferritine, coproculture, calprotectine fécale et, selon le contexte, des sérologies.", None),
"024": ("FRAX", "Outil qui estime le risque absolu de fracture ostéoporotique majeure et de fracture de hanche à dix ans.",
  "Le FRAX calcule le risque absolu de fracture ostéoporotique majeure et de fracture de hanche à dix ans à partir de l'âge, du sexe, de l'IMC, de facteurs de risque cliniques et, facultativement, de la densité osseuse du col fémoral.", None),
"025": ("Aménorrhée secondaire", "Absence de règles depuis plus de trois mois chez une femme réglée : exclure d'abord une grossesse.",
  "Une aménorrhée secondaire de plus de trois mois impose d'écarter une grossesse, puis de doser TSH, prolactine, FSH et œstradiol ; une carence œstrogénique prolongée fragilise l'os.", None),
"027": ("Confusion aiguë chez un patient dénutri", "Chercher d'abord une cause réversible : métabolique, infectieuse, médicamenteuse, carentielle.",
  "Une confusion aiguë chez une personne alcoolique ou dénutrie impose un bilan rapide (glycémie, natrémie, calcémie, fonctions rénale et hépatique, imagerie cérébrale selon le contexte) et la recherche d'une cause toxique ou carentielle.", None),
"028": ("Syndrome de renutrition", "Après un jeûne prolongé, la reprise alimentaire fait chuter phosphate, potassium et magnésium.",
  "Après un jeûne prolongé, la reprise de l'alimentation ou la perfusion de glucose peut provoquer un syndrome de renutrition (hypophosphatémie, hypokaliémie, hypomagnésémie, décompensation cardiaque) ; la réalimentation est progressive et surveillée.", ["Da Silva JSV et al., ASPEN consensus recommendations for refeeding syndrome, Nutr Clin Pract 2020;35:178–95"]),
"029": ("Vomissements persistants et réserves vitaminiques", "Un jeûne ou des vomissements prolongés épuisent en quelques semaines les réserves de vitamines hydrosolubles.",
  "Des vomissements persistants ou un jeûne de plusieurs semaines épuisent en quelques semaines les réserves de vitamines hydrosolubles, bien plus vite que celles des vitamines liposolubles.", None),
"030": ("Œdèmes et dyspnée chez la personne alcoolique dénutrie", "Origine cardiaque, hépatique, rénale ou carentielle : l'examen clinique et le bilan orientent.",
  "Chez une personne alcoolique dénutrie, des œdèmes et une dyspnée relèvent d'une cardiomyopathie, d'une cirrhose, d'une atteinte rénale ou d'une cause carentielle ; l'examen clinique, l'échocardiographie et le bilan biologique orientent.", None),
"031": ("Régime végétalien strict", "Exclut tous les produits animaux ; suivi biologique et supplémentation ciblée nécessaires.",
  "Un régime végétalien strict exclut toute source animale ; un suivi biologique régulier et une supplémentation ciblée des nutriments mal couverts sont recommandés, en particulier chez la femme enceinte et l'enfant.", None),
"032": ("Anémie macrocytaire", "VGM > 100 fl ; causes carentielles, médicamenteuses, alcool, hypothyroïdie, hépatopathie, myélodysplasie.",
  "Une anémie macrocytaire (VGM > 100 fl) se distingue en mégaloblastique (carences vitaminiques, médicaments antimétabolites) et non mégaloblastique (alcool, hypothyroïdie, hépatopathie, myélodysplasie) ; le frottis recherche des neutrophiles hypersegmentés.", None),
"033": ("Gastrectomie totale", "Malabsorption exposant à des carences multiples ; suivi nutritionnel et biologique régulier.",
  "Après une gastrectomie totale, la malabsorption expose à des carences multiples (fer, calcium, vitamine D, folates) et à un syndrome de dumping ; un suivi nutritionnel et biologique régulier est nécessaire.", None),
"036": ("Consultation préconceptionnelle", "Médicaments, vaccins, poids, tabac, alcool et maladies chroniques sont revus avant la grossesse.",
  "La consultation préconceptionnelle revoit les médicaments tératogènes, les vaccinations, le poids, le tabac, l'alcool, les maladies chroniques et les apports nutritionnels, avant que la grossesse ne débute.", None),
"037": ("Phosphatases alcalines", "Augmentées dans les atteintes osseuses, hépatiques et biliaires ; élevées physiologiquement chez l'enfant.",
  "Les phosphatases alcalines augmentent dans les maladies osseuses à renouvellement élevé, les atteintes hépatobiliaires et pendant la croissance ; une élévation isolée avec gamma-GT normale oriente vers l'os.", None),
"038": ("Douleurs osseuses diffuses de l'adulte", "Diagnostic différentiel : ostéoporose fracturaire, myélome, métastases, atteintes inflammatoires.",
  "Des douleurs osseuses diffuses et une faiblesse proximale chez l'adulte imposent d'écarter une atteinte néoplasique, inflammatoire ou métabolique par une anamnèse ciblée, la calcémie, la phosphatémie, les phosphatases alcalines et l'électrophorèse des protéines.", None),
"039": ("Hypocalcémie : lecture de la PTH", "PTH basse : insuffisance parathyroïdienne ; PTH élevée : réponse à une cause extra-parathyroïdienne.",
  "Devant une hypocalcémie, la PTH oriente : basse ou inappropriée, elle indique une insuffisance parathyroïdienne ; élevée, elle traduit une réponse parathyroïdienne à une cause extra-parathyroïdienne, à rechercher par un bilan rénal, phosphoré et vitaminique.", None),
"040": ("Hyperkératose folliculaire et purpura périfolliculaire", "Papules folliculaires avec poils en tire-bouchon ; diagnostic différentiel : vascularite, trouble de l'hémostase.",
  "Des papules folliculaires hyperkératosiques avec poils en tire-bouchon et purpura périfolliculaire, surtout aux membres inférieurs, imposent d'écarter une vascularite et un trouble de l'hémostase (plaquettes, TP, TCA), puis de rechercher une cause carentielle par l'anamnèse alimentaire.", None),
"041": ("Sécheresse oculaire", "Déficit lacrymal ou évaporation excessive ; âge, médicaments, maladies auto-immunes, carences.",
  "Une sécheresse oculaire relève d'un déficit lacrymal ou d'une évaporation excessive ; ses causes sont l'âge, les médicaments, les maladies auto-immunes (syndrome de Sjögren), le port de lentilles et des carences nutritionnelles.", ["Salmon JF, Kanski's Clinical Ophthalmology, 9th ed., Elsevier, 2020"]),
"042": ("Pinguécula et ptérygion", "Lésions conjonctivales dégénératives liées aux UV, fréquentes et le plus souvent bénignes.",
  "La pinguécula est un dépôt jaunâtre de la conjonctive bulbaire, le ptérygion un tissu fibrovasculaire qui empiète sur la cornée ; tous deux sont liés aux UV et se distinguent d'autres lésions conjonctivales par l'examen à la lampe à fente.", ["Salmon JF, Kanski's Clinical Ophthalmology, 9th ed., Elsevier, 2020"]),
"043": ("Malnutrition aiguë sévère de l'enfant", "Infections répétées et carences en micronutriments ; prise en charge selon un protocole standardisé.",
  "La malnutrition aiguë sévère de l'enfant s'accompagne d'infections répétées et de carences en micronutriments ; la prise en charge suit un protocole standardisé de l'OMS (traitement nutritionnel, traitement des infections, correction des carences).", ["OMS, Guideline: updates on the management of severe acute malnutrition in infants and children (2013)"]),
"046": ("Photodermatose", "Éruption limitée aux zones exposées : causes médicamenteuses, métaboliques, auto-immunes.",
  "Une éruption des zones photoexposées (visage, décolleté, dos des mains) peut être photoallergique ou phototoxique d'origine médicamenteuse, auto-immune (lupus) ou métabolique ; l'anamnèse médicamenteuse, l'alimentation, l'alcool et un bilan sanguin orientent.", None),
"047": ("Neuropathie périphérique médicamenteuse", "Isoniazide, nitrofurantoïne, métronidazole prolongé, linézolide, chimiothérapies : à rechercher à l'anamnèse.",
  "Plusieurs médicaments neurotoxiques (isoniazide, nitrofurantoïne, métronidazole au long cours, linézolide, chimiothérapies, amiodarone) provoquent des neuropathies périphériques sensitives ; l'anamnèse médicamenteuse précède le bilan carentiel.", None),
"048": ("Diarrhée chronique du nourrisson", "Infectieuse, allergique, cœliaque, mucoviscidose ou malabsorption : bilan selon l'âge de début.",
  "Chez le nourrisson, une diarrhée chronique avec retard de croissance fait rechercher une cause infectieuse, une allergie aux protéines du lait, une maladie cœliaque, une mucoviscidose ou une malabsorption ; le bilan de première ligne comprend coproculture, calprotectine, test de la sueur et sérologies.", None),
"050": ("Signes unguéaux", "Les ongles reflètent des maladies systémiques : hippocratisme, lignes de Beau, leuconychie, onycholyse.",
  "Les anomalies unguéales (hippocratisme digital, lignes de Beau, leuconychie, onycholyse, ongles cassants) reflètent des maladies systémiques ou nutritionnelles ; l'inspection des ongles fait partie de l'examen physique de base.", None),
"051": ("Syndrome des jambes sans repos", "Besoin impérieux de bouger les jambes, aggravé au repos et le soir ; diagnostic clinique.",
  "Le syndrome des jambes sans repos associe un besoin impérieux de bouger les jambes, aggravé au repos, soulagé par le mouvement et prédominant le soir ou la nuit ; le diagnostic est clinique et le bilan comprend la créatinine et la ferritine.", None),
"052": ("Anémie de la grossesse", "Hémoglobine < 110 g/l aux 1er et 3e trimestres, < 105 g/l au 2e.",
  "En grossesse, l'anémie se définit par une hémoglobine < 110 g/l aux premier et troisième trimestres et < 105 g/l au deuxième ; la ferritine confirme la carence martiale, et le traitement de première ligne est le fer oral, à dose réduite.", None),
"053": ("Érythrocytose relative", "Déshydratation, diurétiques et tabagisme élèvent l'hématocrite sans accroître la masse globulaire.",
  "Une érythrocytose relative (déshydratation, diurétiques, tabagisme) élève l'hématocrite sans augmentation de la masse globulaire ; l'anamnèse, le tabac et l'oxymétrie précèdent les examens hématologiques spécialisés.", None),
"054": ("Oxymétrie de pouls", "Mesure l'absorption lumineuse à deux longueurs d'onde ; ne distingue pas toutes les formes d'hémoglobine.",
  "L'oxymètre de pouls mesure l'absorption lumineuse à deux longueurs d'onde ; il ne distingue pas toutes les formes d'hémoglobine et peut donner des valeurs faussement rassurantes dans certaines situations.", None),
"057": ("Critères CRAB", "Hypercalcémie, insuffisance rénale, anémie, lésions osseuses lytiques : atteintes d'organe du myélome.",
  "Les critères CRAB (hypercalcémie, insuffisance rénale, anémie, lésions osseuses lytiques) définissent l'atteinte d'organe attribuable à un myélome ; leur absence est un préalable au diagnostic d'une gammapathie de signification indéterminée.", None),
"061": ("Poussée de lupus", "Fièvre, arthrite, éruption, sérite et atteinte rénale ; l'activité se juge sur la clinique, la protéinurie et le sédiment.",
  "Une poussée de lupus se juge sur la clinique (fièvre, arthrite, éruption, sérite), la fonction rénale, la protéinurie et le sédiment urinaire, ainsi que sur des marqueurs biologiques ; une atteinte rénale impose un avis néphrologique rapide.", None),
"063": ("Hypoalbuminémie", "Baisse de synthèse (hépatique, dénutrition, inflammation) ou perte (urinaire, digestive, cutanée).",
  "Une hypoalbuminémie résulte d'une baisse de synthèse (insuffisance hépatique, dénutrition, inflammation) ou d'une perte (urinaire, digestive, cutanée) ; l'atteinte hépatique et la protéinurie sont d'abord exclues.", None),
"064": ("Surface brûlée", "Règle des neuf de Wallace chez l'adulte ; seuls les 2e et 3e degrés comptent.",
  "La surface brûlée se calcule chez l'adulte par la règle des neuf de Wallace (tête 9 %, chaque bras 9 %, chaque membre inférieur 18 %, tronc 36 %) ; seules les brûlures du deuxième et du troisième degré sont comptées.", None),
"066": ("Rapport albumine/créatinine urinaire", "Dosé sur échantillon, de préférence la première miction du matin, et confirmé à distance.",
  "Le rapport albumine/créatinine urinaire se mesure sur un échantillon, idéalement la première miction du matin ; une valeur anormale se confirme par deux dosages sur trois mois avant de parler de persistance.", None),
"067": ("Œdèmes bilatéraux", "Cardiaques, rénaux, hépatiques, veineux, lymphatiques ou médicamenteux ; bilan orienté.",
  "Des œdèmes bilatéraux relèvent d'une cause cardiaque, rénale, hépatique, veineuse, lymphatique ou médicamenteuse ; le dosage de la protéinurie, de l'albuminémie, du NT-proBNP et le bilan hépatique orientent le diagnostic.", None),
"070": ("Protéinurie à la bandelette", "Détecte surtout l'albumine ; faux positifs en urines concentrées ou alcalines.",
  "La bandelette détecte surtout l'albumine ; elle donne des faux positifs en cas d'urines très concentrées ou alcalines et des faux négatifs pour les protéines non albuminiques ; une positivité se confirme par un dosage quantitatif.", None),
"072": ("Protéinurie isolée de l'adolescent", "Fréquente et le plus souvent bénigne ; hématurie ou hypertension orientent vers une néphropathie.",
  "Chez l'adolescent, une protéinurie isolée sans hématurie ni hypertension est le plus souvent bénigne ; une protéinurie persistante, une hématurie ou une hypertension orientent vers une néphropathie et justifient un avis spécialisé.", None),
"075": ("Néphrotoxicité médicamenteuse", "AINS, aminosides, produits de contraste, lithium, cisplatine, ténofovir, inhibiteurs de la pompe à protons.",
  "Plusieurs médicaments (AINS, aminosides, produits de contraste, lithium, cisplatine, ténofovir, inhibiteurs de la pompe à protons) altèrent le rein par toxicité tubulaire, interstitielle ou hémodynamique ; l'anamnèse médicamenteuse guide le bilan.", None),
"085": ("Complications thrombotiques de la polyglobulie", "Thromboses artérielles et veineuses, prurit aquagénique, érythromélalgie, splénomégalie.",
  "La polyglobulie primitive expose à des thromboses artérielles et veineuses, parfois en des sites inhabituels, et provoque un prurit aquagénique, une érythromélalgie et une splénomégalie ; l'âge de plus de 60 ans et les antécédents thrombotiques en modulent le risque.", None),
"086": ("Hyperleucocytose avec myélémie", "Formes immatures de la lignée granuleuse, basophilie, splénomégalie : syndrome myéloprolifératif.",
  "Une hyperleucocytose avec myélémie (formes immatures de la lignée granuleuse), basophilie, thrombocytose et splénomégalie oriente vers un syndrome myéloprolifératif ; le bilan comprend frottis, génétique moléculaire et ponction de moelle.", None),
"087": ("Érythromyélémie", "Précurseurs granuleux et érythroïdes circulants : moelle infiltrée, fibrosée ou très stimulée.",
  "Une érythromyélémie (précurseurs granuleux et érythroblastes circulants) témoigne d'une moelle infiltrée, fibrosée ou fortement stimulée ; elle impose un bilan hématologique comprenant la génétique moléculaire et, au besoin, une biopsie ostéomédullaire.", None),
"091": ("Secret professionnel", "Il se lève par le consentement, l'autorité compétente ou une disposition légale (art. 321 CP).",
  "Le secret professionnel du médecin (art. 321 CP) ne se lève que par le consentement de la personne concernée, l'autorisation de l'autorité supérieure ou de surveillance, ou une disposition légale ou un droit d'aviser prévu par la loi.", ["Code pénal suisse, art. 321 (RS 311.0)"]),
"100": ("Céphalée après 50 ans", "Début récent, localisation temporale, claudication de la mâchoire, troubles visuels : signes d'alarme.",
  "Une céphalée récente après 50 ans, surtout temporale, avec hypersensibilité du cuir chevelu, claudication de la mâchoire ou troubles visuels, impose un bilan inflammatoire immédiat (VS, CRP) et la recherche d'une urgence ophtalmologique.", None),
}
# FT9-092 : R1 complété (délai de la PEP)
R1_092 = rap("Schéma et délai de la PEP VIH", "Dolutégravir avec ténofovir disoproxil/emtricitabine, une fois par jour pendant 30 jours ; première dose dès que possible, au mieux dans les 4 heures.",
  "Selon la CFIST 2025, la PEP VIH de premier choix associe dolutégravir 50 mg et emtricitabine 200 mg/ténofovir disoproxil 245 mg une fois par jour pendant 30 jours ; la première dose se donne dès que possible, au mieux dans les quatre heures, car le bénéfice décroît avec le délai.", ["CFIST/OFSP, Prophylaxie VIH post-exposition, recommandation du 07.11.2025"])

# ---- R2 modifiés (contenu)
R2 = {
"007": rap("Rythme du dépistage du col", "Cytologie tous les 3 ans de 21 à 29 ans ; de 30 à 70 ans, cytologie ou test HPV de première intention tous les 3 ans.",
  "L'avis d'experts n° 50 de la SSGO recommande un dépistage tous les 3 ans de 21 à 70 ans : cytologie de 21 à 29 ans, puis cytologie ou test HPV de première intention de 30 à 70 ans ; l'avis relève que le test HPV de première intention n'était pas encore pris en charge par l'assurance de base.",
  ["SSGO/SGGG, avis d'experts n° 50, Prévention du cancer du col de l'utérus (actualité confirmée novembre 2025)"]),
"037": rap("Prophylaxie vitaminique D en Suisse", "400 UI/j la première année ; dès 2 ans, 600 UI/j pour les groupes à risque seulement.",
  "En Suisse, on donne 400 UI de vitamine D3 par jour la première année ; l'amendement pédiatrique de 2016 réserve la prescription systématique de 600 UI/j, dès le deuxième anniversaire, aux groupes à risque (les recommandations de 2012 la prévoyaient pour toutes les deuxième et troisième années).",
  ["Commission fédérale de l'alimentation / OSAV, Paediatric Amendment 2016 du rapport « Vitamin D deficiency » (OFSP, 2011)", "Paediatrica 2012;23(4):22–24"]),
"079": rap("Seuils de ferritine", "< 15 µg/l : réserves absentes ; < 30 µg/l : réserves basses ; > 150 µg/l : carence peu probable.",
  "La BSG 2021 indique qu'une ferritine < 15 µg/l signe des réserves absentes (spécificité de 0,99) et qu'une ferritine < 30 µg/l indique en général des réserves basses ; le seuil de 45 µg/l a une spécificité de 0,92, et une valeur > 150 µg/l rend une carence absolue peu probable, même en cas d'inflammation.",
  ["Snook J et al., British Society of Gastroenterology guidelines for the management of iron deficiency anaemia in adults, Gut 2021;70:2030–51"]),
"091": rap("Classification OMS", "I : clitoris et/ou prépuce ; II : clitoris et petites lèvres, avec ou sans grandes lèvres ; III : infibulation ; IV : autres lésions.",
  "L'OMS distingue quatre types de mutilations génitales féminines : I, ablation partielle ou totale du clitoris et/ou du prépuce ; II, ablation partielle ou totale du clitoris et des petites lèvres, avec ou sans excision des grandes lèvres ; III, rétrécissement de l'orifice vaginal par accolement des lèvres, avec ou sans excision du clitoris (infibulation) ; IV, toutes les autres interventions néfastes non médicales (piqûre, perforation, incision, scarification, cautérisation).",
  ["OMS, Éliminer les mutilations sexuelles féminines : déclaration interinstitutions (2008)"]),
"093": rap("Lipasémie", "Un taux supérieur à trois fois la limite haute soutient une pancréatite aiguë ; une élévation légère n'est pas spécifique.",
  "Le diagnostic de pancréatite aiguë exige, avec la douleur typique ou l'imagerie, une lipasémie supérieure à trois fois la limite supérieure de la norme ; une valeur normale ou peu élevée rend ce diagnostic peu probable.",
  ["Banks PA et al., Classification of acute pancreatitis 2012 : revision of the Atlanta classification, Gut 2013;62:102–11"]),
}
# ---- R2 : seule la source change (références réelles à la place des codes internes)
R2SRC = {
"002": ["CDC, Schistosomiasis : clinical testing and diagnosis (cdc.gov/schistosomiasis)"],
"005": ["CDC, Yellow Book 2024 : Travelers' diarrhea"],
"009": ["Haanen J et al., Management of toxicities from immunotherapy : ESMO Clinical Practice Guideline, Ann Oncol 2022;33:1217–38"],
"010": ["Miravitlles M et al., European Respiratory Society statement : diagnosis and treatment of pulmonary disease in α1-antitrypsin deficiency, Eur Respir J 2017;50:1700610"],
"014": ["Zell JA, Chang JC, Neoplastic fever : a neglected paraneoplastic syndrome, Support Care Cancer 2005;13:870–7"],
"008": ["Sessa C et al., Risk reduction and screening of cancer in hereditary breast-ovarian cancer syndromes : ESMO Clinical Practice Guideline, Ann Oncol 2023;34:33–47"],
"028": ["ACOG Practice Bulletin n° 189, Nausea and vomiting of pregnancy, Obstet Gynecol 2018;131:e15–e30"],
"031": ["Melina V, Craig W, Levin S, Position of the Academy of Nutrition and Dietetics : vegetarian diets, J Acad Nutr Diet 2016;116:1970–80"],
"034": ["Hofmann AF, Poley JR, Role of bile acid malabsorption in the pathogenesis of diarrhea and steatorrhea in patients with ileal resection, Gastroenterology 1972;62:918–34"],
"038": ["Information professionnelle du carboxymaltose ferrique [Ferinject] (AIPS), hypophosphatémie"],
"039": ["Cooper MS, Gittoes NJ, Diagnosis and management of hypocalcaemia, BMJ 2008;336:1298–302"],
"040": ["Hirschmann JV, Raugi GJ, Adult scurvy, J Am Acad Dermatol 1999;41:895–906"],
"041": ["Merck Manual Professional Edition, Vitamin Deficiency, Dependency, and Toxicity"],
"042": ["OMS, Xerophthalmia and night blindness for the assessment of clinical vitamin A deficiency in individuals and populations (2014)"],
"043": ["OMS, Guideline : vitamin A supplementation in pregnant women (2011)"],
"044": ["Tomaselli GF et al., 2020 ACC expert consensus decision pathway on management of bleeding in patients on oral anticoagulants, J Am Coll Cardiol 2020;76:594–622"],
"046": ["Merck Manual Professional Edition, Vitamin Deficiency, Dependency, and Toxicity"],
"048": ["Paller AS, Mancini AJ, Hurwitz Clinical Pediatric Dermatology, 5th ed., Elsevier, 2016"],
"050": ["Stoffel NU et al., Iron absorption from oral iron supplements given on consecutive versus alternate days and as single morning doses versus twice-daily split dosing in iron-depleted women, Lancet Haematol 2017;4:e524–33"],
"055": ["Onkopedia (DGHO/SGH-SSH), Erythrozytose"],
"056": ["Vlahakos DV et al., Post-transplant erythrocytosis, Kidney Int 2003;63:1187–94"],
"080": ["Sevastos N et al., Pseudohyperkalemia in serum : a new insight into an old phenomenon, Clin Med Res 2008;6:30–2"],
"087": ["Tefferi A, Primary myelofibrosis : 2023 update on diagnosis, risk-stratification, and management, Am J Hematol 2023;98:801–21"],
"090": ["Bragg BN, Kong EL, Paraphimosis, StatPearls, NCBI Bookshelf, 2023"],
"100": ["Miller A, Green M, Robinson D, Simple rule for calculating normal erythrocyte sedimentation rate, BMJ 1983;286:266"],
}
# ---- sources de correction : références réelles ajoutées aux 6 items qui n'avaient que le référentiel interne
SRC_CORR = {
"005": ["[CDC, DPDx : Giardiasis — cycle, formes diagnostiques, tableau clinique — https://www.cdc.gov/dpdx/giardiasis/]", "[CDC, Giardia : clinical care — options thérapeutiques (tinidazole, nitazoxanide, métronidazole) — https://www.cdc.gov/giardia/hcp/clinical-care/]"],
"009": ["[Michielin O et al., Cutaneous melanoma : ESMO Clinical Practice Guidelines for diagnosis, treatment and follow-up, Ann Oncol 2019;30:1884–901 — statut BRAF à déterminer ; association inhibiteur BRAF + inhibiteur MEK dans le mélanome BRAF V600 non résécable ou métastatique — https://www.annalsofoncology.org/article/S0923-7534(20)32563-1/fulltext]"],
"040": ["[Hirschmann JV, Raugi GJ, Adult scurvy, J Am Acad Dermatol 1999;41:895–906 — hyperkératose folliculaire, hémorragies périfolliculaires, gingivite, cicatrisation retardée ; amélioration rapide sous vitamine C — https://pubmed.ncbi.nlm.nih.gov/10570371/]"],
"041": ["[OMS, Xerophthalmia and night blindness for the assessment of clinical vitamin A deficiency in individuals and populations (2014) — cécité nocturne, premier signe fonctionnel ; stades de la xérophtalmie]"],
"042": ["[OMS, Xerophthalmia and night blindness for the assessment of clinical vitamin A deficiency in individuals and populations (2014) — tache de Bitot (X1B), classification de la xérophtalmie]"],
"046": ["[Hegyi J, Schwartz RA, Hegyi V, Pellagra : dermatitis, dementia, and diarrhea, Int J Dermatol 2004;43:1–5 — dermatite photodistribuée symétrique, diarrhée, troubles neuropsychiques — https://pubmed.ncbi.nlm.nih.gov/14693013/]"],
}
VIT_D_2016 = ("[Commission fédérale de l'alimentation / OSAV, Paediatric Amendment 2016 du rapport « Vitamin D deficiency : evidence, safety, and recommendations for the Swiss population » (OFSP, 2011) — « intake of 400 U of Vitamin D in the first year of life » ; « from 2nd birthday on, the fix prescription of 600 IU Vitamin D supplementation is recommended for risk groups only »]")

def f033(i):
    R(i, "correction.reponse", "cyanocobalamine 1000 µg IM aux jours 1, 3 et 5, puis une fois par semaine pendant un mois, puis toutes les 1 à 3 mois, à vie après gastrectomie totale.",
      "avec signes neurologiques, mediX (05/2023) propose la cyanocobalamine 1000 µg IM tous les 2 jours jusqu'à l'amélioration de l'hémogramme, puis 1000 µg par mois ; la voie orale (1000 à 2000 µg/j) est une alternative d'entretien ; substitution à vie après gastrectomie totale.")
    R(i, "correction.conduite_suisse", "(mediX : 1000 µg IM aux jours 1, 3 et 5, puis chaque semaine pendant un mois, puis toutes les 1 à 3 mois)",
      "(mediX 05/2023 : avec signes neurologiques, cyanocobalamine 1000 µg IM tous les 2 jours jusqu'à l'amélioration de l'hémogramme, puis 1000 µg par mois ; avec l'hydroxocobalamine [Vitarubin Depot], 2 à 3 injections de 1000 µg par semaine, puis une par semaine pendant un mois, puis tous les 2 à 3 mois)")
    S(i, "correction.sources.3", MEDIX)
def f037(i):
    R(i, "correction.pourquoi_juste", "La prophylaxie recommandée en Suisse est de 400 UI/j la première année puis de 600 UI/j les deuxième et troisième années.",
      "En Suisse, la prophylaxie par vitamine D est de 400 UI/j la première année ; dès le deuxième anniversaire, l'amendement pédiatrique de 2016 la réserve aux groupes à risque, à 600 UI/j.")
    R(i, "correction.conduite_suisse", "la prophylaxie par vitamine D est de 400 UI/j durant la première année, puis de 600 UI/j durant les deuxième et troisième années (OFSP 2012, pédiatrie suisse).",
      "la prophylaxie par vitamine D est de 400 UI/j durant la première année ; dès le deuxième anniversaire, 600 UI/j sont recommandés aux seuls groupes à risque (Paediatric Amendment 2016, Commission fédérale de l'alimentation ; recommandations OFSP 2012 antérieures).")
    s = i["correction"]["sources"]
    k = [n for n, x in enumerate(s) if "OFSP / Commission fédérale de l'alimentation 2012" in x]; assert len(k) == 1
    s[k[0]] = s[k[0]].replace("OFSP / Commission fédérale de l'alimentation 2012, reprise par pédiatrie suisse", "OFSP / Commission fédérale de l'alimentation 2012, reprise par pédiatrie suisse (remplacée pour les 2e et 3e années par l'amendement 2016)")
    s.append(VIT_D_2016)
def f097(i):
    R(i, "correction.conduite_suisse", "tamsulosine 400 µg une fois par jour (information professionnelle suisse) avant l'essai de retrait de la sonde,",
      "tamsulosine 400 µg une fois par jour avant l'essai de retrait de la sonde (hors AMM : l'information professionnelle suisse vise les symptômes de l'hyperplasie bénigne de la prostate, mais l'EAU recommande l'alpha-bloquant avant l'ablation de la sonde),")
def f092(i): pass

def fn_for(num):
    def fn(it):
        if num == "033": f033(it)
        if num == "037": f037(it)
        if num == "097": f097(it)
        if num in SRC_CORR: it["correction"]["sources"] = it["correction"]["sources"] + SRC_CORR[num]
        if num in R1: set_rappel(it, 0, rap(*R1[num]))
        if num == "092": set_rappel(it, 0, R1_092)
        if num in R2: set_rappel(it, 1, R2[num])
        if num in R2SRC and num not in R2: it["rappels"][1]["sources"] = R2SRC[num]
        finaliser_sources(it)
    return fn

if __name__ == "__main__":
    d = json.load(open(SAUV, encoding="utf-8"))
    nums = [x["id"][-3:] for x in d]
    fns = {"FT9-" + n: fn_for(n) for n in nums}  # tous les items passent par finaliser_sources
    n = run(SAUV, DST, fns); print("F9 traités :", n)
