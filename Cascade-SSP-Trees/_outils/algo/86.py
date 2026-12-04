SSP = (86, "S6.1")
# Algorithme décisionnel du SSP S6.1 (modifications des muqueuses buccales, génitales ou périanales) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord l'angio-œdème des voies aériennes, la nécrolyse épidermique, la gangrène de Fournier et la stomatite qui déshydrate l'enfant.", "entree": "q_angio"},
 {"id": "E2", "n": "É2", "titre": "Classer la lésion selon son aspect", "but": "Le médecin sépare la lésion unique indurée, les érosions ou vésicules multiples, les plaques blanches et les autres lésions, car chaque aspect ouvre son propre étage.", "entree": "q_unique"},
 {"id": "E3A", "n": "É3A", "titre": "Lésion unique indurée", "but": "Le médecin exclut la syphilis, puis biopsie toute lésion qui ne guérit pas.", "entree": "q_chancre"},
 {"id": "E3B", "n": "É3B", "titre": "Érosions, aphtes ou vésicules", "but": "Le médecin cherche une maladie bulleuse, une maladie de Behçet, un herpès ou une aphtose simple.", "entree": "q_nikolsky"},
 {"id": "E3C", "n": "É3C", "titre": "Plaques blanches", "but": "Le médecin sépare la candidose détachable du lichen fixé.", "entree": "q_detachable"},
 {"id": "E3D", "n": "É3D", "titre": "Tuméfaction, végétation ou rougeur", "but": "Le médecin cherche une lésion anale, des condylomes ou une irritation de contact.", "entree": "q_anal"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe maintenant la lésion selon son aspect.",
 "E2>E3A": "La lésion est unique et indurée : le médecin exclut une syphilis puis un cancer.",
 "E2>E3B": "Les lésions sont des érosions, des aphtes ou des vésicules : le médecin en cherche la cause.",
 "E2>E3C": "Les lésions sont des plaques blanches : le médecin teste si elles se détachent.",
 "E2>E3D": "La lésion est une tuméfaction, une végétation ou une rougeur : le médecin l'identifie.",
}

Q = {
 # É1
 "q_angio": {"e": "E1", "q": "La langue, les lèvres ou la gorge gonflent-elles, avec une gêne respiratoire, une voix modifiée ou une difficulté à avaler ?",
   "pourquoi": "Un angio-œdème peut obstruer les voies aériennes en quelques minutes ; l'urticaire oriente vers l'histamine, son absence sous IEC vers la bradykinine.",
   "comment": "Le médecin évalue la respiration et la voix, cherche une urticaire, relit les médicaments et appelle le 144 ; il injecte de l'adrénaline si une anaphylaxie se dessine.",
   "oui": "dx:angioedeme", "non": "q_sjs", "lo": "angio-œdème", "ln": "voies aériennes libres"},
 "q_sjs": {"e": "E1", "q": "Des érosions touchent-elles plusieurs muqueuses, avec fièvre et décollement de la peau, après un médicament récent ?",
   "pourquoi": "Une nécrolyse épidermique détruit la peau et les muqueuses comme une brûlure étendue, avec une mortalité élevée.",
   "comment": "Le médecin cherche un signe de Nikolsky, mesure la surface décollée, arrête le médicament suspect et adresse en centre des brûlés ou en réanimation.",
   "oui": "dx:sjs", "non": "q_fournier", "lo": "nécrolyse", "ln": "peau intacte"},
 "q_fournier": {"e": "E1", "q": "Une douleur périnéale disproportionnée s'accompagne-t-elle de fièvre, de placards violacés ou de crépitation ?",
   "pourquoi": "Une fasciite nécrosante du périnée progresse en quelques heures et impose un débridement chirurgical urgent.",
   "comment": "Le médecin inspecte et palpe le périnée, mesure pression et température et appelle le chirurgien.",
   "oui": "dx:fournier", "non": "q_gingivo", "lo": "Fournier", "ln": "périnée sain"},
 "q_gingivo": {"e": "E1", "q": "Un enfant a-t-il une stomatite fébrile avec des gencives qui saignent, au point de refuser de boire ?",
   "pourquoi": "Une primo-infection herpétique buccale empêche de boire et déshydrate rapidement le jeune enfant.",
   "comment": "Le médecin évalue l'hydratation (diurèse, muqueuses, poids) et débute l'aciclovir et la réhydratation.",
   "oui": "dx:gingivo", "non": "q_unique", "lo": "stomatite sévère", "ln": "boit normalement"},
 # É2
 "q_unique": {"e": "E2", "q": "La lésion est-elle unique, indurée au toucher ou persistante depuis plusieurs semaines ?",
   "pourquoi": "Une lésion unique et indurée oriente vers un chancre syphilitique ou un cancer, qui exigent sérologie ou biopsie.",
   "comment": "Le médecin palpe la base de la lésion avec un gant et fait dater son apparition.",
   "oui": "q_chancre", "non": "q_erosif", "lo": "unique indurée", "ln": "souple ou multiple"},
 "q_erosif": {"e": "E2", "q": "Les lésions sont-elles des érosions, des aphtes ou des vésicules ?",
   "pourquoi": "Une perte de substance superficielle oriente vers un virus, une aphtose ou une maladie bulleuse.",
   "comment": "Le médecin décrit la forme, le fond et le pourtour des lésions et cherche des vésicules intactes.",
   "oui": "q_nikolsky", "non": "q_blanc", "lo": "érosions", "ln": "pas d'érosion"},
 "q_blanc": {"e": "E2", "q": "Les lésions sont-elles des plaques ou des dépôts blancs ?",
   "pourquoi": "Une lésion blanche relève d'un dépôt de levures ou d'un épaississement de l'épithélium.",
   "comment": "Le médecin gratte doucement la lésion avec un abaisse-langue.",
   "oui": "q_detachable", "non": "q_anal", "lo": "blanc", "ln": "autre aspect"},
 # É3A
 "q_chancre": {"e": "E3A", "q": "Un ulcère génital ou buccal unique, induré et indolore est-il apparu quelques semaines après un rapport à risque, avec un ganglion voisin ?",
   "pourquoi": "Le chancre syphilitique est indolore et guérit seul, alors que la maladie progresse ; tout ulcère génital impose la sérologie.",
   "comment": "Le médecin palpe le ganglion, demande sérologie syphilis (TPHA, VDRL) et VIH et une PCR sur la lésion.",
   "oui": "dx:syphilis", "non": "q_cancer", "lo": "chancre", "ln": "pas d'exposition"},
 "q_cancer": {"e": "E3A", "q": "La lésion indurée ne guérit-elle pas en 2 à 3 semaines, surtout chez un fumeur ou un buveur ?",
   "pourquoi": "Un carcinome épidermoïde se présente comme un ulcère ou une plaque qui ne cicatrise pas.",
   "comment": "Le médecin palpe la lésion et les ganglions cervicaux ou inguinaux et adresse le patient pour une biopsie.",
   "oui": "dx:cancer", "non": "imp:muqueuse", "lo": "lésion suspecte", "ln": "aucun profil"},
 # É3B
 "q_nikolsky": {"e": "E3B", "q": "Des érosions buccales chroniques s'étendent-elles et la muqueuse se décolle-t-elle au frottement ?",
   "pourquoi": "Des auto-anticorps détruisent la cohésion entre les cellules de l'épithélium, ce qui donne des bulles fragiles.",
   "comment": "Le médecin frotte la muqueuse saine voisine (signe de Nikolsky) et adresse le patient pour une biopsie avec immunofluorescence.",
   "oui": "dx:pemphigus", "non": "q_behcet", "lo": "pemphigus", "ln": "muqueuse cohésive"},
 "q_behcet": {"e": "E3B", "q": "Des aphtes buccaux et génitaux récidivent-ils, avec une uvéite, une thrombose ou des lésions cutanées ?",
   "pourquoi": "La maladie de Behçet est une vascularite qui touche les muqueuses, l'œil et les vaisseaux.",
   "comment": "Le médecin compte les récidives, examine les yeux et la peau et réalise le test pathergique.",
   "oui": "dx:behcet", "non": "q_vesicules", "lo": "Behçet", "ln": "aphtes buccaux seuls"},
 "q_vesicules": {"e": "E3B", "q": "Des vésicules groupées et douloureuses sur une base rouge précèdent-elles les érosions ?",
   "pourquoi": "Le virus herpès simplex donne des vésicules en bouquet qui récidivent au même endroit.",
   "comment": "Le médecin inspecte les lésions et prélève une PCR HSV sur une vésicule.",
   "oui": "dx:herpes", "non": "q_aphte", "lo": "herpès", "ln": "pas de vésicule"},
 "q_aphte": {"e": "E3B", "q": "Les lésions sont-elles des ulcérations rondes à fond jaune et halo rouge, sur la muqueuse mobile de la bouche ?",
   "pourquoi": "L'aphtose récidivante touche la muqueuse non kératinisée et guérit seule en une à deux semaines.",
   "comment": "Le médecin examine la bouche et demande un bilan carentiel (fer, B12, folates) si les aphtes sont géants ou fréquents.",
   "oui": "dx:aphte", "non": "imp:muqueuse", "lo": "aphtose", "ln": "aucun profil"},
 # É3C
 "q_detachable": {"e": "E3C", "q": "Les dépôts blancs se détachent-ils au grattage en laissant une muqueuse rouge ?",
   "pourquoi": "Candida forme des dépôts superficiels, favorisés par les corticoïdes inhalés, les antibiotiques, le diabète ou l'immunodépression.",
   "comment": "Le médecin gratte la lésion, cherche un facteur favorisant et fait un prélèvement mycologique si le doute persiste.",
   "oui": "dx:candidose", "non": "q_reseau", "lo": "candidose", "ln": "plaque fixée"},
 "q_reseau": {"e": "E3C", "q": "La lésion est-elle un réseau blanc fixé dans la bouche ou une plaque blanche scléreuse vulvaire ou du gland ?",
   "pourquoi": "Le lichen plan et le lichen scléreux épaississent l'épithélium et exposent au carcinome.",
   "comment": "Le médecin examine toutes les muqueuses et la peau et biopsie une zone indurée ou ulcérée.",
   "oui": "dx:lichen", "non": "imp:muqueuse", "lo": "lichen", "ln": "aucun profil"},
 # É3D
 "q_anal": {"e": "E3D", "q": "Une tuméfaction anale bleutée et douloureuse est-elle apparue brutalement, ou une fissure fait-elle mal à la défécation ?",
   "pourquoi": "Une thrombose hémorroïdaire externe se traite mieux par excision dans les 72 heures ; une fissure entretient un spasme du sphincter.",
   "comment": "Le médecin inspecte la marge anale en écartant doucement les plis, sans toucher rectal douloureux.",
   "oui": "dx:anal", "non": "q_vegetations", "lo": "lésion anale", "ln": "marge anale normale"},
 "q_vegetations": {"e": "E3D", "q": "Des végétations verruqueuses sont-elles présentes sur les organes génitaux ou autour de l'anus ?",
   "pourquoi": "Le papillomavirus forme des condylomes contagieux, qui imposent aussi un dépistage des autres IST.",
   "comment": "Le médecin examine les organes génitaux et la marge anale et propose le dépistage des IST.",
   "oui": "dx:condylomes", "non": "q_rougeur", "lo": "condylomes", "ln": "pas de végétation"},
 "q_rougeur": {"e": "E3D", "q": "Une rougeur génitale est-elle apparue après un savon, du latex, un spermicide ou un nouveau produit ?",
   "pourquoi": "Un irritant ou un allergène provoque une inflammation muqueuse qui disparaît après son éviction.",
   "comment": "Le médecin recherche le produit en cause et revoit le patient après l'éviction.",
   "oui": "dx:contact", "non": "imp:muqueuse", "lo": "contact", "ln": "aucun profil"},
}

IMPASSES = {
 "muqueuse": {"titre": "La lésion reste inexpliquée", "texte": "Le médecin biopsie toute lésion qui persiste plus de 2 à 3 semaines et dépiste syphilis et VIH."},
 "vih": {"titre": "Une immunodépression doit être recherchée", "texte": "Le médecin dépiste le VIH et le diabète devant une candidose récidivante sans cause évidente."},
}

SORTIES = {
 "aphte": [{"q": "Des aphtes génitaux, une uvéite ou une thrombose apparaissent-ils ?", "vers": "q_behcet", "pourquoi": "Une maladie de Behçet doit être recherchée."},
           {"q": "Un aphte persiste-t-il plus de 3 semaines ?", "vers": "q_cancer", "pourquoi": "Une ulcération qui ne guérit pas impose la biopsie."}],
 "lichen": [{"q": "Une zone devient-elle indurée, ulcérée ou bourgeonnante ?", "vers": "q_cancer", "pourquoi": "Le lichen expose au carcinome épidermoïde."}],
 "herpes": [{"q": "L'ulcère est-il unique, induré et indolore ?", "vers": "q_chancre", "pourquoi": "Le médecin exclut la syphilis devant tout ulcère génital."}],
 "contact": [{"q": "Une plaque fixe persiste-t-elle après l'éviction ?", "vers": "q_cancer", "pourquoi": "Une lésion qui persiste impose la biopsie."}],
 "condylomes": [{"q": "Une lésion devient-elle indurée ou ulcérée ?", "vers": "q_cancer", "pourquoi": "Une lésion à papillomavirus peut se transformer en carcinome."}],
 "candidose": [{"q": "La candidose récidive-t-elle sans facteur favorisant évident ?", "vers": "imp:vih", "pourquoi": "Une immunodépression doit être recherchée."}],
}
