# Lot 2, vague04 : 12 items anti-clone (GT9-062, -063, -065, -069, -070, -071, -072, -073, -075, -076, -077, -078).
# Repart de la sauvegarde. Fond et clés inchangés (reformulations, contexte, chiffres cosmétiques, voisins LM, sub dans la correction hors sources/crédit).
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from lot2_lib import mod, run

def g062(i): mod(i, media_type="frottis",
 sub=[("l'information professionnelle de Riamet", "l'information professionnelle suisse de l'artéméther-luméfantrine"), ("Riamet", "l'artéméther-luméfantrine")],
 v="Un homme de 34 ans, mécanicien, né au Cameroun et vivant à Genève depuis dix ans, est adressé par son médecin de famille aux urgences des HUG pour une fièvre à 39,1 °C, des frissons et des céphalées évoluant depuis deux jours ; il est rentré dix jours plus tôt d'une visite à sa famille à Douala, sans chimioprophylaxie. À l'examen, il est lucide, s'alimente et boit, sans vomissement ; la pression artérielle est à 118/74 mmHg. L'hémoglobine est à 134 g/l, les plaquettes à 104 G/l, la créatinine à 92 µmol/l, la glycémie à 5,2 mmol/l, la bilirubine à 19 µmol/l. Le test rapide est positif pour P. falciparum et la parasitémie atteint 0,8 %. L'image montre le frottis mince.",
 q="Quelles affirmations sur la prise en charge prioritaire de ce patient sont correctes à ce stade ?",
 o={"a": "On peut traiter ce patient par voie orale, à domicile, avec des contrôles rapprochés.",
    "b": "Chaque prise d'artéméther-luméfantrine doit être accompagnée de lipides, par exemple du lait ou un repas gras.",
    "c": "Le schéma recommandé reste celui de trois jours, soit six prises d'artéméther-luméfantrine.",
    "d": "À elle seule, une parasitémie de 0,8 % suffit pour imposer l'artésunate par voie veineuse."},
 diff={"cible": "fièvre tropicale importée", "cible_nom": "accès palustre à Plasmodium falciparum sans signe de gravité chez un voyageur de retour d'une visite à ses proches", "discrimines": ["paludisme grave", "arbovirose", "salmonellose systémique"]})

def g063(i): mod(i,
 v="Un homme de 56 ans, serrurier, consulte son médecin de famille à Fribourg pour un visage rouge depuis trois ans, surtout au niveau du nez et des joues. La rougeur augmente après un plat épicé, un verre de vin ou une exposition au soleil et s'accompagne de brûlures et de bouffées de chaleur. Depuis quelques mois, des papules et des pustules récidivent malgré une crème hydratante, sans prurit. Il n'a jamais eu d'acné et ne prend aucun médicament. À l'examen, il est apyrétique, sans lésion des paumes ni des plantes, sans ganglion ni signe pulmonaire ; le frottement de la peau ne déclenche aucune plaque. L'image montre le visage.",
 q="Quel est le diagnostic le plus probable à ce stade ?",
 lm=["Érysipèle", "Sarcoïdose", "Syphilis secondaire", "Mastocytose systémique", "Urticaire chronique spontanée"],
 pj={"Érysipèle": "Il donne une plaque rouge, chaude et douloureuse, à bordure nette, avec fièvre ; ici il n'y a ni fièvre ni évolution aiguë, mais trois ans d'érythème avec pustules.",
     "Sarcoïdose": "Elle donne des nodules infiltrés, souvent avec une atteinte pulmonaire ou ganglionnaire, absente ici ; elle ne produit pas de pustules sur un érythème déclenché par l'alcool et le soleil.",
     "Syphilis secondaire": "Elle donne une éruption maculo-papuleuse diffuse, souvent palmo-plantaire, avec adénopathies ; rien de tel ici, et les pustules centro-faciales évoluent depuis trois ans.",
     "Mastocytose systémique": "Les flushs s'associent à un prurit, à des plaques urticariennes au frottement et à des signes systémiques, absents ici.",
     "Urticaire chronique spontanée": "Elle donne des plaques prurigineuses fugaces, durant moins de 24 heures, sans pustules ; ici les lésions sont persistantes, sans prurit."},
 diff={"cible": "dermatose inflammatoire chronique du visage", "cible_nom": "érythème centro-facial papulopustuleux avec début de rhinophyma", "discrimines": ["Érysipèle", "Sarcoïdose", "Syphilis secondaire", "Mastocytose systémique", "Urticaire chronique spontanée"]})

def g065(i): mod(i,
 v="Une femme de 71 ans, retraitée, consulte son médecin de famille à Sion pour des démangeaisons du cuir chevelu et de la nuque depuis trois semaines. Deux après-midi par semaine, elle garde ses petits-enfants de 6 et 9 ans, dont l'école a signalé des poux. À l'examen, de nombreuses lentes sont collées à moins d'un centimètre de la racine des cheveux, avec quelques lésions de grattage de la nuque et une adénopathie occipitale ; le peignage humide au peigne fin ramène plusieurs poux vivants. Son mari, qui vit avec elle, ne se gratte pas. L'image montre le cuir chevelu.",
 q="Quelle est la prise en charge la plus appropriée à ce stade ?",
 o={"A": "Ivermectine en crème à 1 % sur le cuir chevelu, répétée à J8, avec peignage des proches", "B": "Shampooing à la perméthrine 1 % à J1 et J8, avec traitement préventif du mari",
    "C": "Ivermectine orale 0,4 mg/kg à J0 et J8, avec traitement préventif de tout l'entourage", "D": "Diméticone 4 % à J1 et J8, avec le même traitement préventif d'emblée pour le mari et les deux petits-enfants",
    "E": "Diméticone 4 % à J1 et J8 ; les proches sont dépistés et traités seulement si des poux vivants sont vus"},
 rep="Diméticone 4 % à J1 et J8 ; les proches sont dépistés et traités seulement si des poux vivants sont vus.",
 diff={"cible": "infestation parasitaire du cuir chevelu", "cible_nom": "poux de tête avec prurit de la nuque chez une grand-mère", "discrimines": ["dermatite séborrhéique", "gale", "pityriasis du cuir chevelu"]})

def g069(i): mod(i,
 sub=[("pH 7,14", "pH 7,09"), ("bicarbonates à 9 mmol/l", "bicarbonates à 6 mmol/l"), ("5,8 mmol/l", "6,4 mmol/l"), ("11,2 mmol/l", "12,6 mmol/l"), ("1,4 mmol/l", "1,6 mmol/l"), ("chez un patient sous", "chez une patiente sous"), ("Le patient ne boit pas", "La patiente ne boit pas"), ("une fois le patient stable", "une fois la patiente stable")],
 v="Une femme de 49 ans, enseignante, est adressée par son médecin de famille aux urgences du CHUV, à Lausanne, après deux jours de vomissements, de douleurs épigastriques et de soif intense ; depuis une grippe, elle ne mange presque plus et a perdu 3 kg. Elle est suivie pour un diabète de type 2 traité par metformine et empagliflozine 10 mg, ne consomme pas d'alcool et revient d'une semaine de randonnée en montagne. Mariée, mère de deux adolescents, elle enseigne le français dans un gymnase et prépare ses cours chaque soir ; son mari, ingénieur, a insisté pour l'amener. À l'examen, la respiration est ample et rapide, la pression artérielle à 108/68 mmHg. Le bilan sanguin montre une glycémie à 12,6 mmol/l, un pH à 7,09, des bicarbonates à 6 mmol/l, un trou anionique à 29 mmol/l, du β-hydroxybutyrate à 6,4 mmol/l, un lactate à 1,6 mmol/l et une créatinine à 96 µmol/l.",
 q="Quel est le diagnostic le plus probable à ce stade ?",
 o={"A": "Cétoacidose euglycémique induite par l'empagliflozine", "B": "Intoxication à la metformine avec hyperlactatémie majeure", "C": "Cétose de famine simple après l'arrêt de l'alimentation",
    "D": "Décompensation hyperosmolaire débutante du diabète", "E": "Cétoacidose alcoolique après arrêt brutal de la boisson"},
 rep="Cétoacidose euglycémique induite par l'empagliflozine.",
 diff={"cible": "complication métabolique des gliflozines", "cible_nom": "cétose profonde sous empagliflozine, glycémie modérée, patiente à jeun", "discrimines": ["toxicité lactique de la metformine", "jeûne prolongé", "décompensation hyperosmolaire"]})

def g070(i): mod(i,
 sub=[("18 400 U/l", "22 600 U/l")],
 v="Une femme de 27 ans, suivie par son médecin de famille pour une schizophrénie, est hospitalisée dans un service de psychiatrie pour une décompensation agitée ; elle reçoit quatre injections intramusculaires de 5 mg d'halopéridol en 24 heures, puis la dose orale est augmentée. Quarante-huit heures plus tard, elle est confuse, en sueurs, avec une rigidité généralisée en tuyau de plomb. À l'examen, la température est à 40,1 °C, la fréquence cardiaque à 132/min, la pression artérielle oscille entre 172/98 et 120/72 mmHg. Les CK sont à 22 600 U/l, les leucocytes à 15,5 G/l, la créatinine à 141 µmol/l. La nuque est souple et aucun foyer infectieux n'est retrouvé.",
 q="Quelle est la mesure prioritaire à ce stade ?",
 o={"A": "Olanzapine par voie intramusculaire, paracétamol IV et glace appliquée sur le corps entier de la patiente", "B": "Cyproheptadine administrée par sonde nasogastrique, avec un refroidissement externe",
    "C": "Bipéridène IV, avec poursuite de l'halopéridol oral à plus faible dose", "D": "Interrompre l'halopéridol, perfuser des solutés et placer la patiente sous surveillance continue",
    "E": "Ponction lombaire puis antibiotiques IV, sans interrompre l'halopéridol"},
 rep="Interrompre l'halopéridol, perfuser des solutés et placer la patiente sous surveillance continue.",
 diff={"cible": "réaction dysautonomique à un antipsychotique", "cible_nom": "syndrome malin avec rigidité, hyperthermie et rhabdomyolyse après montée rapide d'halopéridol", "discrimines": ["syndrome sérotoninergique", "méningo-encéphalite", "catatonie maligne"]})

def g071(i): mod(i,
 v="Un homme de 44 ans, sous méthadone 140 mg/j, consommateur de cocaïne et traité depuis quatre jours par clarithromycine, prescrite par son médecin de famille pour une pneumonie, fait deux brèves pertes de connaissance dans la salle d'attente des urgences des HUG, à Genève, où il consulte pour une aggravation de sa toux et de sa fièvre. Sur le moniteur, les épisodes cessent seuls en 20 à 30 secondes ; entre eux, il est conscient, la pression artérielle est à 116/72 mmHg et le QTc atteint 590 ms. La kaliémie est à 3,1 mmol/l et la magnésémie à 0,62 mmol/l. Il vit seul, travaille sur un chantier et dit avoir oublié de boire depuis deux jours. L'image montre l'ECG enregistré pendant un épisode.",
 q="Quel est le traitement immédiat le plus approprié à ce stade ?",
 o={"A": "Sulfate de magnésium (8 mmol) en perfusion de dix minutes, puis correction de l'hypokaliémie", "B": "Amiodarone 300 mg IV en 20 minutes, accompagnée d'une correction de la kaliémie",
    "C": "Injection de naloxone 0,4 mg IV et interruption brutale de tout traitement par méthadone en cours", "D": "Métoprolol 5 mg IV, en maintenant la méthadone à la dose de 140 mg/j sans modification",
    "E": "Choc électrique synchronisé à 150 J sous sédation, puis surveillance au scope"},
 rep="Sulfate de magnésium (8 mmol) en perfusion de dix minutes, puis correction de l'hypokaliémie.",
 diff={"cible": "cardiotoxicité médicamenteuse", "cible_nom": "tachycardie ventriculaire polymorphe sur QT long acquis (méthadone, macrolide, cocaïne)", "discrimines": ["tachycardie ventriculaire sur cardiopathie ischémique", "surdosage d'opioïdes", "QT long congénital"]})

def g072(i): mod(i,
 v="Un homme de 22 ans, apprenti boulanger, est gardé en observation à la policlinique de l'Hôpital de Morges, six heures après la pose d'une botte plâtrée haute, de la cuisse aux orteils, pour une fracture fermée du tibia droit survenue lors d'une chute à vélo, dans l'attente d'une opération. Depuis, une douleur de plus en plus intolérable, cotée 9/10 malgré 10 mg de morphine IV, s'accroît quand on étire passivement les orteils, avec des picotements entre le gros orteil et le suivant. Il vit en colocation avec deux camarades, travaille de nuit au fournil depuis la rentrée et n'a jamais été hospitalisé ; sa mère, prévenue par téléphone, arrive de Lausanne en train. À l'examen, les orteils sont chauds, le Doppler détecte le pouls pédieux et la pression artérielle est à 128/76 mmHg.",
 q="Quelle est la conduite la plus appropriée à ce stade ?",
 o={"A": "Dose supplémentaire de morphine, jambe surélevée au-dessus du cœur et réévaluation clinique dans 2 heures", "B": "Angio-CT du membre inférieur droit en urgence, avant d'intervenir de quelque façon sur le plâtre posé",
    "C": "IRM de la jambe pour confirmer l'œdème musculaire, puis avis orthopédique en fonction du résultat", "D": "Plâtre fendu sur toute sa longueur, jambe surélevée et nouvelle évaluation clinique dans 4 heures",
    "E": "Retirer entièrement le plâtre, laisser le membre à plat et faire mesurer les pressions par l'orthopédiste"},
 rep="Retirer entièrement le plâtre, laisser le membre à plat et faire mesurer les pressions par l'orthopédiste.",
 diff={"cible": "ischémie musculaire par hyperpression de compartiment", "cible_nom": "hyperpression de la loge antérieure de jambe sous contention plâtrée", "discrimines": ["ischémie artérielle aiguë du membre", "phlébothrombose", "douleur fracturaire simple"]})

def g073(i): mod(i,
 sub=[("42 µg/l", "48 µg/l")],
 v="Un homme de 63 ans, menuisier, consulte son médecin de famille à Delémont parce que ses impatiences des jambes, traitées depuis trois ans par 0,25 mg de pramipexole chaque soir (syndrome des jambes sans repos), s'aggravent : depuis six mois, elles commencent dès 15 heures, ont gagné les bras et ne lui laissent que quatre heures de sommeil. Marié, père de deux enfants adultes, il a repris l'atelier de son père et passe ses journées debout à poncer des poutres ; sa femme se plaint de ses déplacements nocturnes dans la maison. Une cure de fer oral, arrêtée après trois mois pour des brûlures d'estomac, n'a rien changé. L'examen neurologique ne révèle rien d'anormal. Le bilan biologique donne : hémoglobine 133 g/l, ferritine 48 µg/l, créatinine dans la norme. Aucun antidépresseur ni antihistaminique n'est pris.",
 q="Quelle est la prise en charge la plus appropriée à ce stade ?",
 o={"A": "Passer le pramipexole à 0,5 mg en avançant la prise de la soirée à 14 heures", "B": "Associer du clonazépam le soir, en laissant la posologie du pramipexole strictement inchangée",
    "C": "Fer par voie IV (carboxymaltose ferrique), puis relais graduel par un gabapentinoïde", "D": "Reprendre le fer par voie orale pendant trois mois, sans changer le pramipexole",
    "E": "Remplacer le pramipexole par du ropinirole, à dose équivalente et pris le soir"},
 rep="Fer par voie IV (carboxymaltose ferrique), puis relais graduel par un gabapentinoïde.",
 diff={"cible": "impatiences nocturnes devenues sévères sous traitement", "cible_nom": "phénomène d'amplification symptomatique sous pramipexole, avec ferritine basse", "discrimines": ["douleurs musculaires nocturnes", "atteinte nerveuse périphérique", "agitation motrice médicamenteuse"], "aspect": "symptômes plus précoces étendus aux bras sous pramipexole, ferritine 48 µg/l"})

def g075(i): mod(i,
 v="Un homme de 82 ans, pensionnaire d'un établissement médico-social (EMS) de Martigny, glisse dans la douche et se casse le col du fémur ; il est opéré d'une prothèse à l'Hôpital du Valais, à Sion, puis reste en médecine interne pour un état confusionnel. Trois semaines plus tard, ce matin, une brusque détresse respiratoire l'emporte malgré la réanimation ; un angio-CT réalisé une heure auparavant avait objectivé une embolie pulmonaire bilatérale. À l'examen du corps, le médecin assistant de garde ne note aucune autre lésion. Le patient souffrait d'une démence modérée et d'une insuffisance cardiaque ; sa fille ne formule aucun reproche, et il faut remplir le certificat de décès. Veuf depuis dix ans, il aimait les parties de cartes au foyer, recevait chaque dimanche sa fille, venue de Genève, et participait aux ateliers de menuiserie de l'établissement.",
 q="Quelle est la démarche la plus appropriée à ce stade ?",
 o={"A": "Remplir un certificat de décès naturel, sans prévenir qui que ce soit d'autre", "B": "Certificat de décès naturel, avec une autopsie clinique proposée aux proches du défunt",
    "C": "Information du seul médecin cantonal, sans avis au Ministère public ni à la police", "D": "Retenir une mort violente, conséquence tardive de la chute, et la signaler au Ministère public via le 117",
    "E": "Alerte du Ministère public subordonnée à une mise en cause de l'établissement ou de son personnel par la famille"},
 rep="Retenir une mort violente, conséquence tardive de la chute, et la signaler au Ministère public via le 117.",
 diff={"cible": "chute avec complication tardive mortelle", "cible_nom": "décès à trois semaines d'une fracture du col fémoral, par embolie pulmonaire", "discrimines": ["décès attendu de cause cardiaque", "mort subite de cause indéterminée", "suite d'un geste médical"], "noeud": "ethique_droit"})

def g076(i): mod(i,
 v="Un homme de 45 ans, électricien, fumeur, porteur d'un stent coronaire posé il y a deux ans après un infarctus, consulte son médecin de famille à Lugano pour des crises nocturnes depuis trois semaines. Chaque nuit, vers 2 heures, une douleur atroce derrière l'œil droit dure 45 à 60 minutes, avec larmoiement, nez qui coule, rougeur et sueurs de l'hémiface droite et chute de la paupière du même côté ; il ne tient pas en place et marche dans l'appartement. Un épisode semblable est survenu au printemps d'il y a deux ans. À l'examen, le statut neurologique entre les crises est normal.",
 q="Quel traitement de crise est le plus approprié à ce stade ?",
 o={"A": "Inhalation d'oxygène pur à 10-12 l/min au masque à haute concentration, durant 10 à 15 minutes", "B": "Injection sous-cutanée de sumatriptan 6 mg dès l'apparition de la douleur",
    "C": "Vérapamil 240 mg/j de façon continue, avec ECG de contrôle avant chaque augmentation de la dose", "D": "Spray nasal de zolmitriptan 5 mg dès l'apparition de la douleur",
    "E": "Indométacine 50 mg trois fois par jour pendant une semaine"},
 rep="Inhalation d'oxygène pur à 10-12 l/min au masque à haute concentration, durant 10 à 15 minutes.",
 diff={"cible": "céphalalgie trigémino-autonomique à crises nocturnes", "cible_nom": "crises orbitaires strictement unilatérales avec dysautonomie chez un coronarien", "discrimines": ["hémicrânie paroxystique", "migraine", "névralgie du trijumeau"]})

def g077(i): mod(i, media_type="ct",
 v="Une femme de 51 ans, architecte, hypertendue et fumeuse, est amenée aux urgences des HUG, à Genève, pour une céphalée apparue d'un coup pendant une séance de gymnastique, à son maximum en quelques secondes, « la pire de sa vie », suivie de vomissements. Son père est mort subitement à 46 ans d'une « hémorragie cérébrale ». À l'examen, elle est orientée, GCS 15, avec une raideur de nuque, sans déficit focal ni fièvre ; la pression artérielle est à 181/101 mmHg. Un CT cérébral natif est réalisé deux heures après le début ; l'image en montre une coupe.",
 q="Quel est le diagnostic le plus probable à ce stade ?",
 lm=["Phéochromocytome", "Intoxication au monoxyde de carbone", "Méningococcie invasive", "Accident ischémique transitoire", "Hémorragie intracérébrale"],
 pj={"Phéochromocytome": "Il donne des crises de céphalées avec palpitations et sueurs, par accès répétés ; une première céphalée explosive avec raideur de nuque et sang dans les citernes n'en est pas un signe.",
     "Intoxication au monoxyde de carbone": "Elle donne une céphalée progressive, souvent chez plusieurs personnes exposées, sans début explosif ni sang au CT.",
     "Méningococcie invasive": "Elle associe fièvre, purpura et raideur d'installation moins brutale ; le CT ne montre pas de sang dans les citernes.",
     "Accident ischémique transitoire": "Il donne un déficit focal régressif sans céphalée explosive ni raideur de nuque, et le CT ne montre pas de sang.",
     "Hémorragie intracérébrale": "Elle forme un hématome dans le parenchyme, souvent avec un déficit focal ; ici le sang dessine les citernes de la base, sans hématome."},
 diff={"cible": "saignement méningé aigu", "cible_nom": "hémorragie sous-arachnoïdienne anévrismale", "discrimines": ["Phéochromocytome", "Intoxication au monoxyde de carbone", "Méningococcie invasive", "Accident ischémique transitoire", "Hémorragie intracérébrale"]})

def g078(i): mod(i,
 sub=[("L'information professionnelle suisse de Norvasc", "L'information professionnelle suisse de l'amlodipine"), ("Norvasc", "l'amlodipine"), ("NT-proBNP à 90 ng/l", "NT-proBNP à 74 ng/l")],
 v="Un homme de 69 ans, retraité, consulte son médecin de famille à Coire parce que ses chaussures le serrent depuis six semaines, surtout le soir : les deux chevilles gonflent et gardent l'empreinte du doigt. Il vit avec son épouse dans une maison de village, cultive son potager chaque après-midi et conduit encore sa voiture ; c'est sa voisine, ancienne aide-soignante, qui l'a poussé à prendre rendez-vous. Son hypertension est traitée par amlodipine, dont la dose est passée de 5 à 10 mg/j il y a deux mois. Il n'a ni souffle court, ni besoin de dormir surélevé, ni prise de poids, ni douleur aux mollets. À l'examen, le gonflement est symétrique, sans varices ni troubles trophiques. Le NT-proBNP est à 74 ng/l, l'albumine à 43 g/l, la créatinine et la TSH sont normales, la bandelette urinaire est dépourvue de protéines.",
 q="Quelle est la cause la plus probable de ces œdèmes à ce stade ?",
 o={"A": "Cardiopathie à fonction systolique conservée, avec rétention hydrosodée encore peu symptomatique", "B": "Phlébite profonde des deux mollets, d'apparition indolore et symétrique",
    "C": "Néphropathie glomérulaire avec fuite urinaire intermittente de protéines et hypoalbuminémie débutante", "D": "Stase veineuse chronique des membres inférieurs, sans varice visible",
    "E": "Effet indésirable de l'inhibiteur calcique prescrit pour l'hypertension, après la hausse de dose"},
 rep="Effet indésirable de l'inhibiteur calcique prescrit pour l'hypertension, après la hausse de dose.",
 diff={"cible": "effet indésirable d'un antihypertenseur", "cible_nom": "gonflement des chevilles après augmentation de la dose d'un inhibiteur calcique", "discrimines": ["décompensation cardiaque", "atteinte glomérulaire", "stase veineuse chronique"], "aspect": "œdèmes bilatéraux des chevilles quelques semaines après hausse de l'amlodipine, bilan normal"})

FIX = {"GT9-062": g062, "GT9-063": g063, "GT9-065": g065, "GT9-069": g069, "GT9-070": g070, "GT9-071": g071, "GT9-072": g072, "GT9-073": g073, "GT9-075": g075, "GT9-076": g076, "GT9-077": g077, "GT9-078": g078}
if __name__ == "__main__":
    print(run(None, "G/tour9/avant_corrections_20261208c_vague04_qcm.json", "G/tour9/vague04_qcm.json", FIX))
