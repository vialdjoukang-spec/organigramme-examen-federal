# Étape 1 (08.12.2026) : réécriture de 7 items de G/tour9/vague03 bloqués par l'anti-clone.
# Idempotent : repart de G/tour9/avant_corrections_20261208b_vague03.json. Fond médical inchangé.
import json, re, sys
SRC = "G/tour9/avant_corrections_20261208b_vague03.json"; DST = "G/tour9/vague03_qcm.json"

def opts(i, **kw):
    for o in i["options"]:
        if o["lettre"] in kw: o["texte"] = kw[o["lettre"]]
def rep(i, texte):
    m = re.match(r"^[A-E]\s*[.—:-]+\s*", i["correction"]["reponse"]); i["correction"]["reponse"] = (m.group(0) if m else "") + texte

def gt9_044(i):
    i["vignette"] = ("Une femme de 34 ans, employée de commerce, porteuse d'un diabète de type 1 traité par pompe, est adressée par son médecin de famille aux urgences de l'Hôpital fribourgeois avec des vomissements, des douleurs épigastriques et une soif intense depuis 24 heures ; le cathéter de sa pompe s'est décroché deux jours plus tôt sans qu'elle s'en aperçoive. Elle est consciente, les muqueuses sont sèches, la pression artérielle est à 104/62 mmHg et la fréquence à 112/min. La glycémie est à 31 mmol/l, le pH veineux à 7,08, les bicarbonates à 7 mmol/l, la cétonémie à 6,2 mmol/l, la natrémie à 133 mmol/l et la créatininémie à 98 µmol/l. La kaliémie est à 2,9 mmol/l. Une première perfusion de Ringer lactate est en cours ; l'ECG montre un aplatissement des ondes T.")
    i["question"] = "Quelle condition faut-il remplir en premier avant de démarrer l'insuline intraveineuse ?"
    opts(i, A="Une kaliémie remontée à 3,3 mmol/l ou plus sous potassium intraveineux",
         B="Une glycémie redescendue sous 14 mmol/l par la seule hydratation",
         C="Un pH veineux revenu au-dessus de 7,30 après perfusion de bicarbonate",
         D="Une natrémie ramenée dans la norme après six heures de remplissage",
         E="Une cétonémie inférieure à 3 mmol/l sur deux dosages successifs")
    c = i["correction"]; rep(i, "Une kaliémie remontée à 3,3 mmol/l ou plus sous potassium intraveineux.")
    c["pourquoi_juste"] = ("Glycémie à 31 mmol/l, pH à 7,08, bicarbonates à 7 mmol/l et cétonémie à 6,2 mmol/l : c'est une acidocétose sévère. La kaliémie à 2,9 mmol/l est sous le seuil de 3,3 mmol/l, alors que l'insuline fait entrer le potassium dans les cellules et aggraverait l'hypokaliémie, avec risque d'arythmie. "
        "La RPC vaudoise (Programme cantonal Diabète, 2016) prévoit pour une kaliémie < 3,3 mmol/l une substitution IV par voie centrale de 10 à 30 mmol/h, le Ringer lactate étant préféré ; les critères de Kitabchi (Diabetes Care 2009), sur lesquels elle s'appuie, demandent de différer l'insuline tant que la kaliémie reste sous 3,3 mmol/l.")
    c["pourquoi_pas"] = {"B": "L'insuline n'attend pas une baisse de la glycémie : c'est elle qui corrige la cétose, et la seule hydratation ne suffit pas.",
        "C": "Le pH ne conditionne pas le début de l'insuline, et la RPC vaudoise déconseille le bicarbonate (risque d'hypokaliémie), à discuter seulement si le pH est < 7,0 ; ici il est à 7,08.",
        "D": "La natrémie se corrige avec le remplissage ; elle ne conditionne pas le début de l'insuline.",
        "E": "La cétonémie est un critère de suivi et de sortie d'acidocétose, pas un prérequis : l'insuline sert justement à la faire baisser."}
    c["piege"] = "Lancer le protocole d'insuline par habitude avant d'avoir comparé la kaliémie au seuil de 3,3 mmol/l."
    c["plus_fausse"] = "B : attendre une glycémie plus basse retarderait l'insuline et prolongerait la cétose sans protéger de l'hypokaliémie."
    c["lecture_examen"] = "Acidocétose avec K+ 2,9 mmol/l : potassium IV d'abord, insuline seulement une fois K+ ≥ 3,3 mmol/l."
    d = i["differentiels"]; d["cible_nom"] = "prérequis potassique avant l'insuline dans une acidocétose sévère"
    d["discrimines"] = ["seuil de glycémie", "seuil de pH", "natrémie corrigée"]; d["aspect"] = "acidocétose sévère sous pompe, kaliémie sous 3,3 mmol/l avant insuline"
    i["redaction"]["red_flag"] = "Kaliémie à 2,9 mmol/l avant toute insuline."
    i["redaction"]["erreur_grave"] = "Lancer l'insuline avant que la kaliémie ait atteint 3,3 mmol/l et provoquer une hypokaliémie menaçante."

def gt9_045(i):
    i["vignette"] = ("Un homme de 58 ans, chauffeur de taxi originaire du Cameroun, est amené aux urgences de l'Hôpital neuchâtelois pour un gonflement indolore des deux lèvres, découvert au réveil et qui augmente depuis huit heures. "
        "Il n'a ni démangeaison, ni éruption, ni nouvel aliment, ni nouveau médicament, ni piqûre d'insecte. Son médecin de famille lui a fait prendre de la desloratadine et 40 mg de prednisone il y a trois heures, sans amélioration. "
        "Il est traité depuis dix-huit mois par ramipril pour une hypertension et par atorvastatine. À l'examen, la pression artérielle est à 146/90 mmHg, la SpO2 à 99 %, la voix est normale, sans stridor, et la langue est épargnée. L'image montre l'état actuel.")
    i["question"] = "Quel est le diagnostic le plus probable à ce stade ?"
    v = ["Angio-œdème histaminique", "Anaphylaxie", "Dermatite de contact", "Mastocytose systémique", "Cellulite"]
    i["long_menu"]["voisins"] = v
    c = i["correction"]
    c["pourquoi_juste"] = ("Gonflement indolore des deux lèvres, sans urticaire ni prurit, chez un patient sous ramipril depuis dix-huit mois, sans réponse à la desloratadine ni à 40 mg de prednisone : c'est un angio-œdème bradykinique lié à l'IEC. "
        "La revue de Muller et Harr (HUG, Rev Med Suisse 2016) rappelle que l'origine bradykinique est évoquée quand l'angio-œdème est isolé, sans urticaire, et qu'il ne répond pas aux corticostéroïdes, aux antihistaminiques ni à l'adrénaline ; les IEC, qui freinent la dégradation de la bradykinine, sont la première cause médicamenteuse, même des mois ou des années après le début du traitement.")
    c["pourquoi_pas"] = {
        "Angio-œdème histaminique": "Il s'accompagne le plus souvent d'une urticaire ou d'un prurit et cède aux antihistaminiques et aux corticoïdes ; ici, aucune réponse à la desloratadine ni à la prednisone.",
        "Anaphylaxie": "Elle associe une atteinte cutanéomuqueuse à une atteinte respiratoire ou circulatoire après un déclencheur ; ici, la voix, la SpO2 et la tension sont normales et aucun déclencheur n'est retrouvé.",
        "Dermatite de contact": "Elle donne un érythème prurigineux ou vésiculeux après contact avec une substance ; ici, la peau est normale et rien ne démange.",
        "Mastocytose systémique": "Elle provoque des poussées prurigineuses ou des bouffées vasomotrices avec tryptase élevée, pas un œdème labial isolé et progressif résistant aux antihistaminiques.",
        "Cellulite": "Elle est rouge, chaude et douloureuse, souvent fébrile, avec une porte d'entrée ; ici, l'œdème est ferme, indolore, bilatéral et sans rougeur."}
    c["piege"] = "Rassurer parce que l'IEC est pris depuis longtemps sans problème ; l'angio-œdème peut survenir à tout moment du traitement."
    c["plus_fausse"] = "Angio-œdème histaminique : c'est le voisin le plus trompeur, mais l'absence d'urticaire et l'échec de la desloratadine et des corticoïdes l'écartent."
    c["lecture_examen"] = "Lèvres gonflées sans urticaire, sous IEC, sans réponse aux antihistaminiques ni aux corticoïdes : angio-œdème bradykinique."
    d = i["differentiels"]; d["cible"] = "angio-œdème acquis"; d["cible_nom"] = "gonflement labial isolé, résistant aux antihistaminiques et aux corticoïdes, sous ramipril"
    d["discrimines"] = list(v); d["aspect"] = "œdème labial indolore, sans urticaire, sous IEC depuis dix-huit mois"

def gt9_049(i):
    i["vignette"] = ("Un homme de 69 ans, ancien agriculteur, consulte son médecin de famille à Moutier pour une asthénie marquée depuis cinq semaines, avec des douleurs bilatérales des ceintures scapulaire et pelvienne et une raideur matinale de 75 minutes qui l'empêche d'enfiler sa chemise. Il n'a ni céphalée, ni douleur à la mastication, ni trouble visuel ; à l'examen, les pouls temporaux sont perçus des deux côtés, la force musculaire est conservée et il n'y a pas de gonflement des poignets ni des mains. La CRP est à 38 mg/l, la VS à 52 mm/h, la calcémie, la TSH et les CK sont normales, le facteur rhumatoïde et les anti-CCP sont négatifs. Il est apyrétique, sans amaigrissement, sans sueurs nocturnes et sans souffle cardiaque ; il est traité pour une hypertension et un reflux.")
    i["question"] = "Quel est le diagnostic le plus probable à ce stade ?"
    v = ["Polyarthrite rhumatoïde", "Vascularite", "Arthrose", "Lymphome non hodgkinien", "Endocardite infectieuse"]
    i["long_menu"]["voisins"] = v
    c = i["correction"]
    c["pourquoi_juste"] = ("Homme de plus de 50 ans, douleurs bilatérales des épaules et des hanches, dérouillage matinal de 75 minutes, CRP et VS élevées, facteur rhumatoïde et anti-CCP négatifs : les critères EULAR/ACR repris par mediX sont réunis pour une polymyalgia rheumatica (pseudopolyarthrite rhizomélique). "
        "L'absence de céphalée, de claudication de la mâchoire et de trouble visuel, avec des pouls temporaux conservés, n'évoque pas d'artérite à cellules géantes associée, qu'il faut cependant continuer à rechercher. La fatigue intense est fréquente dans cette maladie.")
    c["pourquoi_pas"] = {
        "Polyarthrite rhumatoïde": "Il n'y a pas de synovite des poignets ni des mains, et le facteur rhumatoïde comme les anti-CCP sont négatifs.",
        "Vascularite": "Une vascularite systémique s'accompagne d'une atteinte d'organe (peau, nerfs, rein) ou de fièvre ; ici, les douleurs sont limitées aux ceintures.",
        "Arthrose": "Elle ne provoque ni raideur matinale de plus de 45 minutes ni syndrome inflammatoire biologique.",
        "Lymphome non hodgkinien": "Il peut simuler une polymyalgia rheumatica, mais s'accompagne le plus souvent de fièvre, de sueurs nocturnes, d'adénopathies ou d'un amaigrissement, absents ici.",
        "Endocardite infectieuse": "Elle donne de la fièvre, un souffle et des signes d'embolie ; ici, le patient est apyrétique, sans souffle ni lésion cutanée."}
    c["plus_fausse"] = "Arthrose : attribuer les douleurs à l'âge laisse passer un syndrome inflammatoire curable par la prednisone."
    c["lecture_examen"] = "Après 50 ans, ceintures douloureuses, dérouillage long, CRP et VS élevées, FR négatif : polymyalgia rheumatica."
    d = i["differentiels"]; d["cible"] = "rhumatisme inflammatoire des ceintures"; d["cible_nom"] = "pseudopolyarthrite rhizomélique révélée par une fatigue"
    d["discrimines"] = list(v); d["aspect"] = "fatigue avec douleurs des ceintures, dérouillage de 75 minutes et syndrome inflammatoire"

def gt9_050(i):
    i["vignette"] = ("Un homme de 74 ans, ancien mécanicien, consulte son médecin de famille à Winterthour : son essoufflement s'aggrave depuis trois semaines, il s'arrête après un étage, dort avec trois oreillers et ses chevilles gonflent le soir. "
        "Il a fait un infarctus il y a six ans et prend de l'acide acétylsalicylique, de l'atorvastatine et de l'amlodipine. À l'examen, la pression artérielle est à 148/88 mmHg, la fréquence à 96/min et la SpO2 à 93 % ; il y a des crépitants aux deux bases et des œdèmes qui prennent le godet jusqu'à mi-jambe. "
        "Il ne fume plus depuis dix ans. La radiographie du thorax faite au cabinet est présentée.")
    i["question"] = "Quel diagnostic retenez-vous en premier ?"
    opts(i, A="Pneumonie atypique bilatérale d'évolution subaiguë", B="Pneumopathie interstitielle fibrosante chronique", C="Lymphangite carcinomateuse d'origine pulmonaire", D="Syndrome de détresse respiratoire aiguë infectieux", E="Insuffisance cardiaque gauche après infarctus ancien")
    c = i["correction"]; rep(i, "Insuffisance cardiaque gauche après infarctus ancien.")
    c["pourquoi_juste"] = ("Dyspnée d'effort progressive, orthopnée, œdèmes des membres inférieurs prenant le godet et crépitants bilatéraux, chez un homme aux antécédents d'infarctus : le tableau clinique est celui d'une insuffisance cardiaque gauche. "
        "La radiographie montre une cardiomégalie et des opacités interstitielles et alvéolaires bilatérales péri-hilaires, signes de surcharge. La guideline mediX demande ensuite de confirmer par le NT-proBNP et l'échocardiographie.")
    c["pourquoi_pas"]["B"] = "Une fibrose donne un tableau lentement progressif, des crépitants « velcro » et ni orthopnée ni œdèmes ; la cardiomégalie n'en relève pas."
    c["pourquoi_pas"]["A"] = "Pas de fièvre ni de toux productive ; les opacités sont bilatérales et symétriques, avec cardiomégalie et œdèmes périphériques."
    c["lecture_examen"] = "Orthopnée, œdèmes, crépitants, cardiomégalie et surcharge après infarctus : insuffisance cardiaque gauche."
    d = i["differentiels"]; d["cible_nom"] = "insuffisance cardiaque gauche chez un coronarien connu"; d["discrimines"] = ["pneumonie atypique", "pneumopathie interstitielle fibrosante", "lymphangite carcinomateuse"]
    d["aspect"] = "dyspnée d'effort, orthopnée et œdèmes avec cardiomégalie et surcharge radiologique chez un coronarien"

def gt9_054(i):
    i["vignette"] = ("Une femme de 69 ans, opérée d'un bypass gastrique il y a neuf ans, consulte son médecin de famille à Lausanne pour une fatigue croissante depuis trois mois, des fourmillements des pieds et une langue brûlante. "
        "Elle est pâle, la langue est lisse et rouge, la sensibilité vibratoire est diminuée aux deux chevilles, et elle ne prend aucun supplément vitaminique. "
        "L'hémoglobine est à 78 g/l, le VGM à 116 fl, les réticulocytes sont bas, les LDH à 980 U/l et la vitamine B12 à 85 pmol/l ; les folates et la ferritine sont normaux. À l'examen, la pression artérielle est à 128/74 mmHg et la fréquence à 88/min, sans dyspnée ni douleur thoracique. Le frottis est présenté.")
    i["question"] = "Quel traitement est prioritaire maintenant ?"
    opts(i, A="Acide folique 5 mg par jour per os en monothérapie, hémogramme de contrôle à un mois",
         B="Deux concentrés érythrocytaires en transfusion immédiate, avant toute autre mesure",
         C="Prednisone 1 mg/kg par jour, pour une anémie hémolytique auto-immune présumée",
         D="Myélogramme d'emblée avant toute substitution, pour exclure un syndrome myélodysplasique",
         E="Cyanocobalamine 1 000 µg IM aux jours 1, 3 et 5, puis une injection par semaine pendant un mois")
    c = i["correction"]; rep(i, "Cyanocobalamine 1 000 µg IM aux jours 1, 3 et 5, puis une injection par semaine pendant un mois.")
    c["pourquoi_juste"] = ("Anémie macrocytaire à 78 g/l avec VGM à 116 fl, réticulocytes bas, LDH élevées, neutrophiles hypersegmentés au frottis, glossite, paresthésies et pallesthésie diminuée, B12 à 85 pmol/l avec folates et ferritine normaux : c'est une anémie mégaloblastique par carence en vitamine B12, favorisée par le bypass gastrique, une maladie de Biermer restant à rechercher. "
        "La patiente est stable. La guideline mediX prévoit la vitamine B12 1 000 µg IM ou SC aux jours 1, 3 et 5, puis chaque semaine pendant un mois, puis tous les 1 à 3 mois ; l'hémoglobine remonte en deux semaines.")
    c["pourquoi_pas"] = {"A": "L'acide folique seul peut corriger en partie l'anémie et laisser progresser l'atteinte neurologique de la carence en B12 ; les folates sont d'ailleurs normaux.",
        "B": "La patiente est stable, sans douleur thoracique ni dyspnée ; la substitution corrige l'anémie en quelques semaines. La transfusion se réserve à une mauvaise tolérance.",
        "C": "Les réticulocytes sont bas et le frottis est mégaloblastique : une hémolyse auto-immune les élèverait ; les LDH élevées traduisent ici une érythropoïèse inefficace.",
        "D": "Les données orientent nettement vers une carence en B12 ; la ponction ne se discute qu'en l'absence de réponse à la substitution."}
    c["plus_fausse"] = "A : l'acide folique seul laisse progresser l'atteinte neurologique."
    c["lecture_examen"] = "Anémie macrocytaire, neutrophiles hypersegmentés, paresthésies, B12 effondrée après bypass : vitamine B12 par voie IM."
    c["conduite_suisse"] = ("En Suisse, le médecin de famille débute la vitamine B12 (p. ex. Vitarubin®) après avoir prélevé B12 et folates, recherche les anticorps anti-facteur intrinsèque (B12 < 150 pmol/l ou signes neurologiques) et, s'ils sont positifs, organise une gastroscopie unique.")
    d = i["differentiels"]; d["cible_nom"] = "anémie mégaloblastique par carence en B12 après bypass gastrique"; d["discrimines"] = ["anémie hémolytique auto-immune", "syndrome myélodysplasique", "carence en folates"]
    d["aspect"] = "fatigue, anémie macrocytaire à réticulocytes bas, neutrophiles hypersegmentés et signes neurologiques après chirurgie bariatrique"
    i["redaction"]["erreur_grave"] = "Donner de l'acide folique seul et laisser progresser l'atteinte neurologique."

def gt9_055(i):
    i["vignette"] = ("Une femme de 56 ans, enseignante, consulte son médecin de famille à Locarno pour des rougeurs brutales du visage et du thorax, avec des sueurs, plusieurs fois par jour depuis cinq mois, parfois après un verre de vin rouge. "
        "Elle a des diarrhées aqueuses quatre à cinq fois par jour, des épisodes de gêne respiratoire sifflante et a perdu 5 kg. Elle prend de l'ésoméprazole depuis plusieurs années pour un reflux. "
        "À l'examen, la pression artérielle est à 122/74 mmHg et le foie est augmenté de volume, à bord irrégulier ; l'échographie abdominale montre plusieurs nodules hépatiques. La TSH est normale et la CRP à 3 mg/l.")
    i["question"] = "Quel dosage faut-il demander en premier pour confirmer le syndrome suspecté ?"
    opts(i, A="Métanéphrines urinaires fractionnées sur 24 heures", B="Tryptase sérique de base, mesurée hors crise",
         C="Acide 5-hydroxyindolacétique (5-HIAA) sur urines acidifiées de 24 heures",
         D="Chromogranine A sérique, sans interrompre le traitement antiacide", E="Gastrinémie à jeun, mesurée sous inhibiteur de la pompe à protons")
    c = i["correction"]; rep(i, "Acide 5-hydroxyindolacétique (5-HIAA) sur urines acidifiées de 24 heures.")
    c["pourquoi_juste"] = ("Flush avec sueurs, diarrhée aqueuse, sifflements et perte de poids, avec plusieurs nodules hépatiques : c'est un syndrome carcinoïde, qui suppose des métastases hépatiques d'une tumeur neuroendocrine, le plus souvent iléale. "
        "La revue du CHUV (Rev Med Suisse 2012) indique le dosage urinaire du 5-HIAA lorsqu'une tumeur jéjuno-iléale est suspectée ou devant un syndrome carcinoïde, après éviction de certains aliments et médicaments.")
    c["pourquoi_pas"] = {"A": "Les métanéphrines explorent un phéochromocytome, qui donne des crises hypertensives avec céphalées et palpitations ; la pression est normale.",
        "B": "La tryptase explore une maladie mastocytaire ; elle n'explique ni la diarrhée chronique ni les nodules hépatiques.",
        "D": "La chromogranine A est un marqueur utile, mais elle augmente sous IPP, et cette élévation persiste 2 à 3 semaines après l'arrêt ; sous ésoméprazole, elle est ininterprétable.",
        "E": "La gastrine explore un gastrinome, qui donne des ulcères réfractaires et une diarrhée, pas de flush ; elle est aussi élevée sous IPP."}
    c["plus_fausse"] = "D : une chromogranine A sous IPP donne un faux positif et égare la démarche."
    c["lecture_examen"] = "Flush + diarrhée + nodules hépatiques : 5-HIAA urinaire ; pas de chromogranine A sous IPP."
    d = i["differentiels"]; d["cible_nom"] = "flush et diarrhée sécrétoire sur métastases hépatiques d'une tumeur neuroendocrine"
    d["discrimines"] = ["mastocytose systémique", "phéochromocytome", "gastrinome"]; d["aspect"] = "flush avec sueurs, diarrhée et nodules hépatiques chez une patiente sous IPP"

def gt9_057(i):
    i["vignette"] = ("Vers 6 h 30, le médecin de garde est appelé à l'Hôtel de police de Lausanne : un homme de 44 ans, interpellé la veille pour tapage nocturne et placé seul en cellule, ne réagit plus quand le policier de permanence l'appelle et ne respire pas. La température rectale est à 27 °C, la rigidité est installée et les lividités sont fixées. À son arrestation, l'alcoolémie était élevée ; il disait prendre un antidépresseur depuis un mois, sans antécédent cardiaque connu. Un policier rapporte des cris dans la cellule voisine vers 3 h. À l'examen externe, on note une ecchymose récente de l'avant-bras, des traces de vomissement séché sur l'oreiller, une bouteille d'eau vide et aucune plaie. Le chef de poste souhaite que le décès soit déclaré naturel, afin de libérer la cellule et d'avertir la famille.")
    i["question"] = "Quelle mesure le médecin doit-il prendre en premier ?"
    opts(i, A="Conclure à un arrêt cardiaque d'origine naturelle et en informer le chef de poste",
         B="Faire évacuer le corps vers la morgue hospitalière et avertir ensuite les proches",
         C="Classer la cause comme indéterminée, sans transmission à une autorité extérieure",
         D="Annoncer un décès suspect au ministère public et laisser le corps en l'état",
         E="Prélever du sang et de l'urine pour doser l'alcool, puis attribuer le décès à une intoxication")
    c = i["correction"]; rep(i, "Annoncer un décès suspect au ministère public et laisser le corps en l'état.")
    c["pourquoi_juste"] = ("Un homme de 44 ans, mort en cellule de police après une interpellation, avec une ecchymose récente, des cris signalés dans la nuit et un antidépresseur : rien ne permet d'affirmer une cause naturelle. L'article 253 du Code de procédure pénale prévoit que, si des indices laissent présumer que le décès n'est pas dû à une cause naturelle, "
        "le ministère public ordonne un premier examen du corps par un médecin légiste, puis, au besoin, des examens par un institut de médecine légale ou une autopsie ; les cantons désignent le personnel médical tenu d'annoncer ces morts suspectes aux autorités pénales. "
        "Le médecin annonce donc le décès, ne coche pas une mort naturelle et laisse le corps et la cellule en l'état.")
    c["pourquoi_pas"] = {"A": "Une cause cardiaque n'est qu'une hypothèse ; conclure à une mort naturelle fermerait la voie à l'enquête.",
        "B": "L'évacuation et la manipulation du corps détruisent des éléments utiles à l'examen médico-légal ; les proches ne décident pas de la suite.",
        "C": "Classer la cause comme indéterminée sans transmission ne remplace pas l'annonce aux autorités pénales, qui décident de l'examen du corps.",
        "E": "Un prélèvement isolé et une attribution hâtive à l'alcool anticipent la cause ; les prélèvements relèvent de l'examen médico-légal ordonné par le ministère public."}
    c["piege"] = "Déclarer le décès naturel comme le souhaite le chef de poste, pour libérer la cellule."
    c["plus_fausse"] = "A : certifier une mort naturelle ferme la voie à l'enquête médico-légale."
    c["lecture_examen"] = "Mort en cellule de police avec indices de violence : mort suspecte, annonce au ministère public, corps laissé en l'état."
    d = i["differentiels"]; d["cible"] = "décès suspect sous garde policière"; d["cible_nom"] = "annonce à l'autorité pénale d'un décès suspect survenu en cellule de police"
    d["discrimines"] = ["mort naturelle cardiaque", "cause indéterminée sans transmission", "intoxication alcoolique"]; d["aspect"] = "décès en cellule de police, ecchymose récente, cause inconnue"
    c["conduite_suisse"] = "Dans le canton de Vaud, la levée de corps est ordonnée par le ministère public et confiée au Centre universitaire romand de médecine légale ; le médecin de garde transmet ses constatations de l'examen externe et les éléments médicaux connus (antidépresseur, alcoolémie à l'arrestation) aux enquêteurs."
    i["redaction"]["red_flag"] = "Mort en cellule après interpellation, altercation signalée, ecchymose récente."
    i["redaction"]["erreur_grave"] = "Déclarer un décès naturel à la demande du chef de poste pour « libérer la cellule »."

FIX = {"GT9-044": gt9_044, "GT9-045": gt9_045, "GT9-049": gt9_049, "GT9-050": gt9_050, "GT9-054": gt9_054, "GT9-055": gt9_055, "GT9-057": gt9_057}
if __name__ == "__main__":
    d = json.load(open(SRC, encoding="utf-8")); n = 0
    for it in d:
        if it["id"] in FIX: FIX[it["id"]](it); n += 1
    assert n == len(FIX)
    open(DST, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); print("ok", n)
