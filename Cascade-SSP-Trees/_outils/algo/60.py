SSP = (60, "S3.9")
# Algorithme décisionnel du SSP S3.9 (rectorragie, méléna ; sang, mucus ou pus dans les selles) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin stabilise d'abord, cherche l'ischémie mésentérique, élimine une hémorragie haute et reconnaît l'hémorragie diverticulaire massive.", "entree": "q_infarctus"},
 {"id": "E2", "n": "É2", "titre": "Classer le saignement", "but": "Le médecin sépare l'enfant, la colite, la cause anale et le saignement colique sans contexte.", "entree": "q_enfant"},
 {"id": "E3A", "n": "É3A", "titre": "Saignement de l'enfant", "but": "Le médecin cherche l'entérocolite du prématuré, l'invagination et le diverticule de Meckel.", "entree": "q_ecn"},
 {"id": "E3B", "n": "É3B", "titre": "Colite : glaires, pus ou diarrhée sanglante", "but": "Le médecin distingue la colite ischémique, la colite infectieuse et la rectocolite hémorragique.", "entree": "q_ischemique"},
 {"id": "E3C", "n": "É3C", "titre": "Cause anale ou rectale basse", "but": "Le médecin reconnaît la fissure, l'ulcère solitaire et les hémorroïdes, sous réserve de l'âge.", "entree": "q_fissure"},
 {"id": "E3D", "n": "É3D", "titre": "Saignement colique sans contexte", "but": "Le médecin cherche une complication de polypectomie, un cancer ou des angiodysplasies.", "entree": "q_polypectomie"},
]

PASSAGES = {
 "E1>E2": "Le patient est stable et la source haute est écartée : le médecin classe maintenant le saignement.",
 "E2>E3A": "Le patient est un enfant : le médecin cherche une cause pédiatrique urgente.",
 "E2>E3B": "Les selles contiennent des glaires, du pus ou une diarrhée sanglante : le médecin cherche une colite.",
 "E2>E3C": "Le sang est rouge vif avec une plainte anale : le médecin cherche une cause anale.",
 "E2>E3D": "Le saignement n'a ni contexte anal ni colite : le médecin cherche une lésion colique.",
 "E3C>E3D": "La cause anale ne se confirme pas ou l'âge impose la prudence : le médecin cherche une lésion colique.",
 "E3B>E3D": "Aucune colite ne se confirme : le médecin cherche une lésion colique.",
}

Q = {
 # É1
 "q_infarctus": {"e": "E1", "q": "Le patient a-t-il une douleur abdominale atroce, disproportionnée par rapport à l'examen, avec une fibrillation auriculaire ou une athérosclérose ?",
   "pourquoi": "Une embolie ou une thrombose mésentérique nécrose l'intestin ; le saignement n'arrive que plusieurs heures plus tard.",
   "comment": "Le médecin palpe un ventre souple malgré la douleur, enregistre un ECG, dose les lactates et demande un angio-scanner.",
   "oui": "dx:infarctus", "non": "q_ugd", "lo": "douleur disproportionnée", "ln": "douleur proportionnée"},
 "q_ugd": {"e": "E1", "q": "Le patient émet-il un méléna, ou une rectorragie massive avec une urée élevée ?",
   "pourquoi": "Un sang noir ou une urée élevée signe une source haute, souvent un ulcère, qui impose d'abord l'endoscopie haute.",
   "comment": "Le médecin réalise un toucher rectal, calcule l'index de choc, dose l'urée, recherche une cirrhose et demande une OGD, dans les 12 heures si une origine variqueuse est suspectée.",
   "oui": "dx:ugd", "non": "q_diverticule", "lo": "source haute", "ln": "sang rouge"},
 "q_diverticule": {"e": "E1", "q": "Une personne âgée présente-t-elle une rectorragie abondante et indolore avec retentissement hémodynamique ?",
   "pourquoi": "Une artère qui longe un diverticule se rompt et saigne abondamment sans douleur.",
   "comment": "Le médecin calcule l'index de choc, pose deux voies veineuses et demande un angio-scanner.",
   "oui": "dx:diverticule", "non": "q_enfant", "lo": "abondante et indolore", "ln": "saignement modéré",
   "derogation": "Le médecin écarte d'abord une source haute, car environ quinze pour cent des rectorragies avec choc proviennent d'une hémorragie digestive haute à transit accéléré ; l'OGD précède alors la recherche d'un diverticule."},
 # É2
 "q_enfant": {"e": "E2", "q": "Le patient est-il un nouveau-né, un nourrisson ou un enfant ?",
   "pourquoi": "Les causes de saignement digestif bas de l'enfant diffèrent de celles de l'adulte et sont souvent urgentes.",
   "comment": "Le médecin précise l'âge, la prématurité et le comportement de l'enfant.",
   "oui": "q_ecn", "non": "q_glaires", "lo": "enfant", "ln": "adulte"},
 "q_glaires": {"e": "E2", "q": "Les selles contiennent-elles des glaires, du pus, ou s'agit-il d'une diarrhée sanglante ?",
   "pourquoi": "Un mélange de sang, de glaires et de diarrhée signe une inflammation de la muqueuse colique.",
   "comment": "Le médecin fait décrire les selles et leur fréquence et interroge sur le ténesme.",
   "oui": "q_ischemique", "non": "q_anal", "lo": "colite", "ln": "selles moulées"},
 "q_anal": {"e": "E2", "q": "Le sang rouge vif apparaît-il sur le papier ou à la fin des selles, avec une douleur ou une protrusion anale ?",
   "pourquoi": "Un sang rouge vif séparé des selles oriente vers une cause anale ou rectale basse.",
   "comment": "Le médecin inspecte la marge, réalise un toucher rectal et une anuscopie.",
   "oui": "q_fissure", "non": "q_polypectomie", "lo": "sang anal", "ln": "sang mêlé"},
 # É3A
 "q_ecn": {"e": "E3A", "q": "Le nouveau-né prématuré a-t-il un ventre ballonné avec du sang dans les selles ?",
   "pourquoi": "L'entérocolite nécrosante détruit la paroi intestinale du prématuré et peut perforer.",
   "comment": "Le médecin arrête l'alimentation, palpe le ventre et demande une radiographie à la recherche d'une pneumatose.",
   "oui": "dx:ecn", "non": "q_invag", "lo": "prématuré ballonné", "ln": "profil absent"},
 "q_invag": {"e": "E3A", "q": "Le nourrisson fait-il des crises de pleurs avec pâleur, puis émet-il des selles en gelée de groseille ?",
   "pourquoi": "Une anse qui pénètre dans la suivante étrangle sa vascularisation.",
   "comment": "Le médecin palpe un boudin abdominal et demande une échographie en urgence.",
   "oui": "dx:invagination", "non": "q_meckel", "lo": "crises de pleurs", "ln": "enfant calme"},
 "q_meckel": {"e": "E3A", "q": "L'enfant présente-t-il une rectorragie abondante et indolore ?",
   "pourquoi": "Une muqueuse gastrique ectopique dans le diverticule de Meckel sécrète de l'acide et ulcère l'iléon.",
   "comment": "Le médecin dose l'hémoglobine et demande une scintigraphie au pertechnétate.",
   "oui": "dx:meckel", "non": "imp:enfant", "lo": "abondante et indolore", "ln": "profil absent"},
 # É3B
 "q_ischemique": {"e": "E3B", "q": "Une personne âgée a-t-elle eu une douleur abdominale brutale suivie d'une diarrhée sanglante ?",
   "pourquoi": "Une baisse de débit dans le territoire colique provoque une ischémie de la muqueuse, souvent à gauche.",
   "comment": "Le médecin cherche des facteurs vasculaires, dose les lactates et demande un scanner puis une coloscopie.",
   "oui": "dx:ischemique", "non": "q_infect", "lo": "douleur puis sang", "ln": "profil absent"},
 "q_infect": {"e": "E3B", "q": "L'épisode glairo-sanglant est-il aigu et fébrile, après un voyage, un repas suspect ou des rapports anaux ?",
   "pourquoi": "Une bactérie invasive ou une IST rectale enflamme la muqueuse et donne une colite aiguë.",
   "comment": "Le médecin prélève une coproculture et des écouvillons rectaux pour PCR et interroge sur les expositions.",
   "oui": "dx:infect", "non": "q_rch", "lo": "infection probable", "ln": "pas d'exposition"},
 "q_rch": {"e": "E3B", "q": "Les selles glairo-sanglantes avec ténesme durent-elles depuis plusieurs semaines ?",
   "pourquoi": "La rectocolite hémorragique enflamme le rectum de façon continue et remonte vers le côlon.",
   "comment": "Le médecin dose la calprotectine, exclut une infection et demande une coloscopie avec biopsies.",
   "oui": "dx:rch", "non": "q_polypectomie", "lo": "colite chronique", "ln": "profil absent"},
 # É3C
 "q_fissure": {"e": "E3C", "q": "La défécation déclenche-t-elle une douleur anale intense avec un peu de sang rouge ?",
   "pourquoi": "La fissure déchire l'anoderme et provoque un spasme douloureux du sphincter.",
   "comment": "Le médecin déplisse la marge et cherche une ulcération médiane postérieure.",
   "oui": "dx:fissure", "non": "q_usr", "lo": "douleur fissuraire", "ln": "indolore"},
 "q_usr": {"e": "E3C", "q": "Le patient fait-il des efforts expulsifs intenses avec émission de sang et de mucus ?",
   "pourquoi": "Les efforts répétés font prolaber la paroi antérieure du rectum, qui s'ulcère.",
   "comment": "Le médecin interroge sur les efforts de poussée et adresse pour rectoscopie avec biopsie.",
   "oui": "dx:usr", "non": "q_hemorroides", "lo": "efforts expulsifs", "ln": "défécation facile"},
 "q_hemorroides": {"e": "E3C", "q": "Le patient de moins de 50 ans, sans anémie, sans perte de poids ni antécédent familial de cancer colorectal, voit-il du sang rouge vif sur le papier, sans douleur ?",
   "pourquoi": "Les hémorroïdes internes saignent sans douleur ; après 50 ans, ce diagnostic ne se pose qu'après coloscopie.",
   "comment": "Le médecin réalise une anuscopie, dose l'hémoglobine et vérifie l'absence de changement du transit.",
   "oui": "dx:hemorroides", "non": "q_cancer", "lo": "hémorroïdes", "ln": "âge ou anémie"},
 # É3D
 "q_polypectomie": {"e": "E3D", "q": "Le patient a-t-il eu une polypectomie dans les 14 jours précédents ?",
   "pourquoi": "La chute de l'escarre après polypectomie peut faire saigner l'artère sous-jacente.",
   "comment": "Le médecin reprend la date et le compte rendu de la coloscopie et fait refaire l'endoscopie.",
   "oui": "dx:polypectomie", "non": "q_cancer", "lo": "polypectomie récente", "ln": "aucune"},
 "q_cancer": {"e": "E3D", "q": "Le patient a-t-il plus de 50 ans, une anémie ferriprive, un changement récent du transit, une perte de poids ou un antécédent familial de cancer colorectal au premier degré ?",
   "pourquoi": "Un cancer colorectal ou un polype saigne à bas bruit et modifie le transit.",
   "comment": "Le médecin dose l'hémoglobine et la ferritine, réalise un toucher rectal et demande une coloscopie.",
   "oui": "dx:cancer", "non": "q_angiodys", "lo": "alarme", "ln": "aucune alarme"},
 "q_angiodys": {"e": "E3D", "q": "Une personne âgée présente-t-elle une anémie ferriprive qui récidive malgré une coloscopie sans tumeur ?",
   "pourquoi": "Des angiodysplasies du côlon droit saignent par intermittence.",
   "comment": "Le médecin fait relire la coloscopie et demande un traitement des lésions par plasma argon.",
   "oui": "dx:angiodys", "non": "imp:colique", "lo": "anémie récidivante", "ln": "pas d'anémie"},
}

IMPASSES = {
 "enfant": {"titre": "Aucune cause pédiatrique ne se confirme", "texte": "Le médecin adresse l'enfant en gastro-entérologie pédiatrique et cherche une fissure ou une allergie aux protéines du lait."},
 "colique": {"titre": "Aucune cause ne se confirme", "texte": "Le médecin demande une coloscopie complète, puis une endoscopie haute et une vidéocapsule si le saignement récidive."},
}

SORTIES = {
 "hemorroides": [{"q": "Le saignement persiste-t-il malgré le traitement, ou une anémie apparaît-elle ?", "vers": "q_cancer", "pourquoi": "Un saignement persistant impose une coloscopie."}],
 "fissure": [{"q": "La fissure est-elle latérale ou multiple ?", "vers": "q_infect", "pourquoi": "Une fissure atypique fait chercher une IST ou une maladie de Crohn."}],
 "infect": [{"q": "La colite persiste-t-elle au-delà de 4 semaines malgré des prélèvements négatifs ?", "vers": "q_rch", "pourquoi": "Une colite qui dure fait évoquer une rectocolite hémorragique."}],
 "rch": [{"q": "Les prélèvements infectieux n'ont-ils pas été faits ?", "vers": "q_infect", "pourquoi": "Le médecin exclut une infection avant de retenir une rectocolite."}],
}
