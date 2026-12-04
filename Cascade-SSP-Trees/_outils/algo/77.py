SSP = (77, "S4.16")
# Algorithme décisionnel du SSP S4.16 (prolapsus utérin, relâchement du plancher pelvien) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence", "but": "Le médecin élimine d'abord l'éviscération, la procidence étranglée, le rein obstrué et le pessaire négligé.", "entree": "q_evisc"},
 {"id": "E2", "n": "É2", "titre": "Classer la masse vaginale", "but": "Le médecin sépare la masse qui mime un prolapsus, le prolapsus de la femme jeune, le prolapsus antérieur ou apical et le prolapsus postérieur, car chaque profil ouvre son propre étage.", "entree": "q_mime"},
 {"id": "E3A", "n": "É3A", "titre": "Masse qui mime un prolapsus", "but": "Le médecin cherche une tumeur, un prolapsus rectal, un prolapsus urétral ou un diverticule.", "entree": "q_tumeur"},
 {"id": "E3B", "n": "É3B", "titre": "Prolapsus antérieur ou apical", "but": "Le médecin identifie la vessie, le col allongé ou l'utérus entier qui descend.", "entree": "q_cysto"},
 {"id": "E3C", "n": "É3C", "titre": "Prolapsus postérieur ou du dôme", "but": "Le médecin distingue l'entérocèle du dôme après hystérectomie et la rectocèle.", "entree": "q_dome"},
 {"id": "E3D", "n": "É3D", "titre": "Prolapsus précoce : cause du relâchement", "but": "Le médecin cherche une avulsion du releveur ou une maladie du tissu conjonctif.", "entree": "q_avulsion"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence ne se dessine : le médecin vérifie maintenant qu'il s'agit d'un vrai prolapsus et en précise le compartiment.",
 "E2>E3A": "La masse ne provient pas des parois vaginales : le médecin cherche ce qui mime le prolapsus.",
 "E2>E3B": "La paroi antérieure ou le col descendent : le médecin identifie l'organe prolabé.",
 "E2>E3C": "La paroi postérieure ou le dôme descendent : le médecin distingue le rectum de l'intestin grêle.",
 "E2>E3D": "Le prolapsus survient tôt : le médecin cherche une cause anatomique ou constitutionnelle.",
 "E3D>E3B": "Aucune cause de relâchement précoce ne se confirme : le médecin identifie l'organe prolabé.",
 "E3B>E3C": "Le compartiment antérieur n'explique pas la masse : le médecin examine le compartiment postérieur.",
}

Q = {
 # É1
 "q_evisc": {"e": "E1", "q": "Une anse intestinale est-elle visible au vagin, surtout après une hystérectomie ?",
   "pourquoi": "Une rupture du dôme vaginal laisse sortir l'intestin, qui s'ischémie et se contamine.",
   "comment": "Le médecin couvre l'anse d'une compresse humide stérile sans tenter de la réintégrer, place la patiente couchée, évalue l'état hémodynamique et appelle le chirurgien ou le 144.",
   "oui": "dx:evisceration", "non": "q_incarc", "lo": "éviscération", "ln": "pas d'anse"},
 "q_incarc": {"e": "E1", "q": "Le prolapsus extériorisé est-il irréductible, œdémateux, ulcéré ou violacé ?",
   "pourquoi": "Un prolapsus incarcéré s'œdématie, s'ulcère puis se nécrose si la congestion n'est pas levée.",
   "comment": "Le médecin couche la patiente jambes surélevées, applique des compresses froides ou du sucre et réduit doucement.",
   "oui": "dx:incarceration", "non": "q_rein", "lo": "incarcéré", "ln": "réductible"},
 "q_rein": {"e": "E1", "q": "Un prolapsus de stade IV s'accompagne-t-il d'une créatinine élevée ou d'une baisse de la diurèse ?",
   "pourquoi": "La descente de la vessie coude les uretères et obstrue les deux reins.",
   "comment": "Le médecin dose la créatinine, réduit le prolapsus et demande une échographie rénale.",
   "oui": "dx:hydronephrose", "non": "q_pessaire", "lo": "rein obstrué", "ln": "fonction rénale normale"},
 "q_pessaire": {"e": "E1", "q": "Une porteuse de pessaire présente-t-elle des pertes fétides, un saignement ou un pessaire qui ne se retire plus ?",
   "pourquoi": "Un pessaire oublié s'incruste dans la muqueuse et peut créer une fistule vers la vessie ou le rectum.",
   "comment": "Le médecin retire le pessaire, examine la muqueuse au spéculum et cherche une fistule.",
   "oui": "dx:pessaire", "non": "q_mime", "lo": "pessaire négligé", "ln": "pas de pessaire"},
 # É2
 "q_mime": {"e": "E2", "q": "La masse provient-elle d'ailleurs que des parois vaginales ou du col, comme le méat, l'anus ou une masse charnue ?",
   "pourquoi": "Une tumeur, un prolapsus rectal ou un prolapsus urétral imitent un prolapsus génital mais relèvent d'autres traitements.",
   "comment": "Le médecin examine la patiente en poussée, identifie l'orifice d'où sort la masse et cherche le col.",
   "oui": "q_tumeur", "non": "q_jeune", "lo": "autre origine", "ln": "paroi vaginale"},
 "q_jeune": {"e": "E2", "q": "Le prolapsus survient-il chez une femme jeune, nullipare ou peu après un accouchement ?",
   "pourquoi": "Un prolapsus précoce fait rechercher une lésion du muscle releveur ou une fragilité du tissu conjonctif.",
   "comment": "Le médecin fait préciser l'âge d'apparition, le nombre et le déroulement des accouchements.",
   "oui": "q_avulsion", "non": "q_ante", "lo": "précoce", "ln": "âge habituel"},
 "q_ante": {"e": "E2", "q": "La paroi antérieure ou le col descendent-ils en poussée ?",
   "pourquoi": "Le compartiment antérieur et apical contient la vessie et l'utérus, le compartiment postérieur le rectum et le grêle.",
   "comment": "Le médecin écarte la paroi postérieure avec une valve et observe la paroi antérieure et le col en poussée, puis l'inverse.",
   "oui": "q_cysto", "non": "q_dome", "lo": "antérieur ou apical", "ln": "postérieur"},
 # É3A
 "q_tumeur": {"e": "E3A", "q": "La masse est-elle charnue, friable ou saignante, ou entourée d'un col dilaté ?",
   "pourquoi": "Un myome accouché par le col ou un cancer du col ou du vagin imitent un prolapsus.",
   "comment": "Le médecin examine au spéculum, cherche le pédicule et biopsie toute lésion suspecte.",
   "oui": "dx:tumeur", "non": "q_rectum", "lo": "masse tumorale", "ln": "muqueuse lisse"},
 "q_rectum": {"e": "E3A", "q": "La masse sort-elle de l'anus avec des plis circulaires concentriques ?",
   "pourquoi": "Un prolapsus rectal complet extériorise toute la paroi du rectum et se confond parfois avec un prolapsus génital.",
   "comment": "Le médecin examine l'anus en poussée accroupie et distingue les plis concentriques du rectum des plis radiaires des hémorroïdes.",
   "oui": "dx:rectum", "non": "q_meat", "lo": "prolapsus rectal", "ln": "anus normal"},
 "q_meat": {"e": "E3A", "q": "Une masse rouge et circulaire est-elle centrée sur le méat urétral, chez une fillette ou une femme âgée ?",
   "pourquoi": "La muqueuse urétrale peut s'éverser par le méat lorsque les œstrogènes manquent.",
   "comment": "Le médecin repère le méat au centre de la masse et vérifie que la paroi vaginale reste en place.",
   "oui": "dx:caroncule", "non": "q_divert", "lo": "prolapsus urétral", "ln": "méat normal"},
 "q_divert": {"e": "E3A", "q": "Une masse antérieure sous l'urètre est-elle douloureuse, avec des gouttes retardataires ou du pus à la pression ?",
   "pourquoi": "Un diverticule de l'urètre retient l'urine et s'infecte, ce qui imite une cystocèle.",
   "comment": "Le médecin presse la masse et observe le méat, puis demande une IRM pelvienne.",
   "oui": "dx:diverticule", "non": "imp:masse", "lo": "diverticule", "ln": "aucun profil"},
 # É3B
 "q_cysto": {"e": "E3B", "q": "La paroi antérieure bombe-t-elle avec une dysurie, un jet faible ou un résidu ?",
   "pourquoi": "La vessie descend avec la paroi antérieure et coude l'urètre, ce qui gêne la vidange.",
   "comment": "Le médecin observe la paroi antérieure en poussée, mesure le résidu et réduit la cystocèle pour voir si la miction s'améliore.",
   "oui": "dx:cystocele", "non": "q_collong", "lo": "cystocèle", "ln": "paroi antérieure en place"},
 "q_collong": {"e": "E3B", "q": "Le col descend-il alors que le fond utérin reste haut au toucher bimanuel ?",
   "pourquoi": "Un col hypertrophié et allongé imite une hystérocèle mais se traite par amputation du col.",
   "comment": "Le médecin mesure la longueur de l'utérus à l'hystéromètre et palpe le fond utérin.",
   "oui": "dx:col", "non": "q_hyst", "lo": "col allongé", "ln": "col normal"},
 "q_hyst": {"e": "E3B", "q": "Le col et le fond utérin descendent-ils ensemble en poussée ?",
   "pourquoi": "La défaillance des ligaments utéro-sacrés laisse descendre tout l'utérus.",
   "comment": "Le médecin classe la descente du col selon le POP-Q en poussée maximale.",
   "oui": "dx:hysterocele", "non": "q_dome", "lo": "hystérocèle", "ln": "utérus en place"},
 # É3C
 "q_dome": {"e": "E3C", "q": "Après une hystérectomie, le fond du vagin descend-il en poussée ?",
   "pourquoi": "Sans utérus, l'intestin grêle peut pousser le dôme vaginal vers l'extérieur.",
   "comment": "Le médecin examine le dôme en poussée et sépare au toucher combiné l'entérocèle de la rectocèle.",
   "oui": "dx:enterocele", "non": "q_recto", "lo": "entérocèle", "ln": "dôme en place"},
 "q_recto": {"e": "E3C", "q": "La paroi postérieure bombe-t-elle avec une difficulté à évacuer les selles, que la patiente aide en appuyant dans le vagin ?",
   "pourquoi": "Le rectum fait hernie dans le vagin et piège les selles lors de la poussée.",
   "comment": "Le médecin fait un toucher rectal en poussée qui sent la poche rectale antérieure.",
   "oui": "dx:rectocele", "non": "imp:masse", "lo": "rectocèle", "ln": "aucun profil"},
 # É3D
 "q_avulsion": {"e": "E3D", "q": "Le prolapsus est-il apparu après un accouchement difficile, avec un défect palpable du muscle releveur ?",
   "pourquoi": "Un arrachement du releveur de l'anus de son insertion pubienne élargit le hiatus urogénital.",
   "comment": "Le médecin palpe le releveur de chaque côté pendant une contraction et demande une échographie périnéale 3D.",
   "oui": "dx:avulsion", "non": "q_conjonctif", "lo": "avulsion", "ln": "releveur intact"},
 "q_conjonctif": {"e": "E3D", "q": "Une femme jeune nullipare présente-t-elle une hyperlaxité articulaire, des vergetures ou des hernies ?",
   "pourquoi": "Un collagène anormal fragilise tous les tissus de soutien du pelvis.",
   "comment": "Le médecin calcule le score de Beighton, cherche des antécédents familiaux et écoute le cœur.",
   "oui": "dx:conjonctif", "non": "q_cysto", "lo": "hyperlaxité", "ln": "tissus normaux"},
}

IMPASSES = {
 "masse": {"titre": "La masse reste inexpliquée", "texte": "Le médecin adresse la patiente au gynécologue pour un examen en poussée sous bon éclairage et une imagerie pelvienne."},
}

SORTIES = {
 "cystocele": [{"q": "Le prolapsus est-il apparu chez une femme jeune ou peu après un accouchement difficile ?", "vers": "q_avulsion", "pourquoi": "Le médecin cherche une avulsion du releveur, qui expose à la récidive après chirurgie."}],
 "rectocele": [{"q": "Des plis concentriques sortent-ils de l'anus en poussée ?", "vers": "q_rectum", "pourquoi": "Un prolapsus rectal complet peut accompagner la rectocèle."}],
 "hysterocele": [{"q": "Le col est-il ulcéré ou saignant ?", "vers": "q_tumeur", "pourquoi": "Une lésion du col fait exclure un cancer par biopsie."}],
 "col": [{"q": "Le col est-il ulcéré ou saignant ?", "vers": "q_tumeur", "pourquoi": "Une lésion du col fait exclure un cancer par biopsie."}],
 "caroncule": [{"q": "La masse est-elle indurée ou saigne-t-elle au contact ?", "vers": "q_tumeur", "pourquoi": "Un carcinome de l'urètre peut imiter un prolapsus urétral."}],
}
