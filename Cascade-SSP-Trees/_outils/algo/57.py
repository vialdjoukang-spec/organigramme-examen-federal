SSP = (57, "S3.6")
# Algorithme décisionnel du SSP S3.6 (hématémèse) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin réanime avant d'explorer et cherche d'abord la rupture de varices, la fistule aortique et la perforation œsophagienne.", "entree": "q_varices"},
 {"id": "E2", "n": "É2", "titre": "Classer l'hématémèse", "but": "Le médecin confirme l'origine digestive, puis sépare le saignement gastro-duodénal, le saignement œsophagien, le saignement de contexte particulier et le saignement indolore.", "entree": "q_vraie"},
 {"id": "E3A", "n": "É3A", "titre": "Saignement gastro-duodénal", "but": "Le médecin lit l'endoscopie pour distinguer l'ulcère creusant des érosions superficielles.", "entree": "q_ulcere"},
 {"id": "E3B", "n": "É3B", "titre": "Saignement œsophagien", "but": "Le médecin distingue l'œsophagite peptique sévère de l'œsophagite infectieuse ou médicamenteuse.", "entree": "q_oesophagite"},
 {"id": "E3C", "n": "É3C", "titre": "Saignement de contexte particulier", "but": "Le médecin relie le saignement à un geste hépatique, à des vomissements ou à une chirurgie bariatrique.", "entree": "q_hemobilie"},
 {"id": "E3D", "n": "É3D", "titre": "Saignement indolore sans contexte", "but": "Le médecin cherche une lésion vasculaire ou tumorale, que seule l'endoscopie révèle.", "entree": "q_dieulafoy"},
]

PASSAGES = {
 "E1>E2": "Aucune cause de saignement foudroyant ne se dessine : le médecin confirme l'origine digestive et classe le saignement.",
 "E2>E3A": "Une douleur épigastrique ou un médicament gastrotoxique accompagnent le saignement : le médecin lit l'endoscopie gastro-duodénale.",
 "E2>E3B": "La plainte est œsophagienne : le médecin cherche une œsophagite peptique ou infectieuse.",
 "E2>E3C": "Le saignement suit un geste, une chirurgie ou des vomissements : le médecin relie la cause au contexte.",
 "E2>E3D": "Le saignement survient sans douleur ni contexte : le médecin cherche une lésion vasculaire ou tumorale.",
 "E3A>E3D": "L'endoscopie ne montre aucune lésion peptique : le médecin cherche une lésion vasculaire ou tumorale.",
 "E3B>E3A": "L'œsophage n'explique pas le saignement : le médecin cherche une lésion gastro-duodénale.",
 "E3C>E3D": "Le contexte n'explique pas le saignement : le médecin cherche une lésion vasculaire ou tumorale.",
}

Q = {
 # É1
 "q_varices": {"e": "E1", "q": "Le patient a-t-il une cirrhose connue, ou présente-t-il une ascite, un ictère ou des angiomes stellaires ?",
   "pourquoi": "Toute hématémèse chez un cirrhotique se traite comme une rupture de varices, la cause la plus mortelle.",
   "comment": "Le médecin calcule l'index de choc, cherche les stigmates de cirrhose, débute un vasoactif et la ceftriaxone et demande une endoscopie dans les 12 heures.",
   "oui": "dx:varices", "non": "q_fistule", "lo": "cirrhose", "ln": "foie sain"},
 "q_fistule": {"e": "E1", "q": "Le patient porte-t-il une prothèse aortique ou a-t-il été opéré de l'aorte ?",
   "pourquoi": "Un saignement sentinelle annonce l'érosion de la prothèse dans le duodénum, suivie d'une hémorragie foudroyante.",
   "comment": "Le médecin interroge sur la chirurgie vasculaire et demande un angio-scanner immédiat.",
   "oui": "dx:fistule", "non": "q_boerhaave", "lo": "prothèse aortique", "ln": "aorte native"},
 "q_boerhaave": {"e": "E1", "q": "Une douleur thoracique transfixiante est-elle apparue après des vomissements violents ?",
   "pourquoi": "La rupture de l'œsophage déverse le contenu gastrique dans le médiastin et provoque une médiastinite.",
   "comment": "Le médecin palpe un emphysème sous-cutané du cou, mais ne l'exclut pas en son absence, car la triade de Mackler manque souvent au début ; il demande un scanner avec contraste hydrosoluble et adresse immédiatement au chirurgien thoracique, car la réparation doit intervenir dans les 24 heures suivant la rupture.",
   "oui": "dx:boerhaave", "non": "q_vraie", "lo": "douleur transfixiante", "ln": "pas de douleur thoracique"},
 # É2
 "q_vraie": {"e": "E2", "q": "Le sang est-il rejeté par un vomissement, sans toux ni écoulement nasal postérieur ?",
   "pourquoi": "Un sang dégluti depuis le nez ou craché par la toux imite une hématémèse.",
   "comment": "Le médecin fait décrire le rejet, examine les fosses nasales et le pharynx et observe l'aspect spumeux du sang.",
   "oui": "q_peptique", "non": "dx:fausse", "lo": "vomi", "ln": "toux ou nez"},
 "q_peptique": {"e": "E2", "q": "Le patient a-t-il une douleur épigastrique, un reflux, une odynophagie, ou prend-il un AINS ou de l'aspirine ?",
   "pourquoi": "Ces éléments orientent vers une lésion peptique ou œsophagienne, la cause la plus fréquente.",
   "comment": "Le médecin interroge sur la douleur, le reflux et les médicaments, puis demande une endoscopie dans les 24 heures.",
   "oui": "q_oeso", "non": "q_contexte", "lo": "contexte peptique", "ln": "pas de contexte"},
 "q_oeso": {"e": "E2", "q": "La plainte est-elle œsophagienne : pyrosis, odynophagie ou dysphagie ?",
   "pourquoi": "Une plainte œsophagienne situe la lésion au-dessus du cardia, alors qu'une douleur épigastrique la situe dans l'estomac ou le duodénum.",
   "comment": "Le médecin fait localiser la douleur et préciser si elle survient à la déglutition ou en position couchée.",
   "oui": "q_oesophagite", "non": "q_ulcere", "lo": "œsophagienne", "ln": "épigastrique"},
 "q_contexte": {"e": "E2", "q": "Le saignement suit-il un geste sur le foie, des vomissements répétés ou une chirurgie bariatrique ?",
   "pourquoi": "Un contexte particulier désigne directement le mécanisme du saignement.",
   "comment": "Le médecin reprend la chronologie des gestes, des chirurgies et des vomissements.",
   "oui": "q_hemobilie", "non": "q_dieulafoy", "lo": "contexte", "ln": "aucun contexte"},
 # É3A
 "q_ulcere": {"e": "E3A", "q": "L'endoscopie montre-t-elle un ulcère creusant, gastrique ou duodénal ?",
   "pourquoi": "Un ulcère dû aux AINS ou à Helicobacter pylori érode une artère de la paroi.",
   "comment": "Le médecin débute un IPP intraveineux et lit le compte rendu de l'endoscopie, qui classe le risque de récidive selon Forrest.",
   "oui": "dx:ulcere", "non": "q_erosive", "lo": "ulcère", "ln": "pas d'ulcère"},
 "q_erosive": {"e": "E3A", "q": "L'endoscopie montre-t-elle des érosions multiples sans cratère, après AINS ou alcool ?",
   "pourquoi": "Les érosions superficielles saignent peu et guérissent à l'arrêt du facteur sous IPP.",
   "comment": "Le médecin lit l'endoscopie, relit les médicaments et interroge sur l'alcool.",
   "oui": "dx:erosive", "non": "q_dieulafoy", "lo": "érosions", "ln": "muqueuse gastrique saine"},
 # É3B
 "q_oesophagite": {"e": "E3B", "q": "L'endoscopie montre-t-elle des ulcérations confluentes du bas œsophage, de grade Los Angeles C ou D ?",
   "pourquoi": "Un reflux acide sévère ulcère la muqueuse œsophagienne jusqu'au saignement.",
   "comment": "Le médecin lit la classification de Los Angeles et interroge sur le pyrosis.",
   "oui": "dx:oesophagite", "non": "q_infectieuse", "lo": "œsophagite sévère", "ln": "œsophage peptique sain"},
 "q_infectieuse": {"e": "E3B", "q": "Le patient immunodéprimé a-t-il mal en avalant, ou a-t-il avalé un comprimé sans eau ?",
   "pourquoi": "Candida, herpès, cytomégalovirus ou un comprimé bloqué ulcèrent l'œsophage.",
   "comment": "Le médecin interroge sur l'immunodépression et la prise des comprimés et fait biopsier les ulcères œsophagiens.",
   "oui": "dx:infectieuse", "non": "q_ulcere", "lo": "odynophagie", "ln": "profil absent"},
 # É3C
 "q_hemobilie": {"e": "E3C", "q": "Le saignement s'accompagne-t-il d'une douleur de l'hypochondre droit ou d'un ictère après un geste hépatique ?",
   "pourquoi": "Une fistule entre une artère et les voies biliaires ou pancréatiques saigne par la papille.",
   "comment": "Le médecin reprend la date de la biopsie ou du drainage hépatique et demande un angio-scanner.",
   "oui": "dx:hemobilie", "non": "q_mallory", "lo": "geste hépatique", "ln": "aucun geste"},
 "q_mallory": {"e": "E3C", "q": "Des vomissements répétés sans sang ont-ils précédé l'hématémèse ?",
   "pourquoi": "Les efforts de vomissement déchirent la muqueuse du cardia de façon longitudinale.",
   "comment": "Le médecin fait préciser la chronologie et interroge sur l'alcool ; l'endoscopie confirme la fissure.",
   "oui": "dx:mallory", "non": "q_anastomose", "lo": "vomissements d'abord", "ln": "sang d'emblée"},
 "q_anastomose": {"e": "E3C", "q": "Le patient a-t-il eu un bypass gastrique ?",
   "pourquoi": "Un ulcère marginal se forme sur l'anse jéjunale au contact de l'acide gastrique.",
   "comment": "Le médecin interroge sur la chirurgie, le tabac et les AINS et demande une endoscopie.",
   "oui": "dx:anastomose", "non": "q_dieulafoy", "lo": "bypass", "ln": "pas de bypass"},
 # É3D
 "q_dieulafoy": {"e": "E3D", "q": "L'hématémèse est-elle massive, sans aucune douleur préalable ?",
   "pourquoi": "Une artère sous-muqueuse anormalement large, souvent sous le cardia, saigne brutalement sans ulcère.",
   "comment": "Le médecin réanime et fait chercher à l'endoscopie un petit vaisseau saillant sur une muqueuse saine.",
   "oui": "dx:dieulafoy", "non": "q_cancer", "lo": "massive et indolore", "ln": "saignement modéré"},
 "q_cancer": {"e": "E3D", "q": "Le patient a-t-il maigri, a-t-il une satiété précoce ou une anémie ferriprive ?",
   "pourquoi": "Un adénocarcinome ou un lymphome gastrique saigne de façon chronique et donne des signes généraux.",
   "comment": "Le médecin pèse le patient, dose l'hémoglobine et la ferritine et fait réaliser des biopsies multiples.",
   "oui": "dx:cancer", "non": "q_portale", "lo": "signes généraux", "ln": "pas de signe"},
 "q_portale": {"e": "E3D", "q": "Le patient a-t-il une hypertension portale et une muqueuse fundique en mosaïque sans lésion focale ?",
   "pourquoi": "La congestion portale dilate les capillaires de la muqueuse gastrique, qui saigne en nappe.",
   "comment": "Le médecin cherche une splénomégalie et lit l'endoscopie.",
   "oui": "dx:portale", "non": "q_gave", "lo": "gastropathie portale", "ln": "pas d'HTP"},
 "q_gave": {"e": "E3D", "q": "Une personne âgée présente-t-elle une anémie ferriprive qui récidive ?",
   "pourquoi": "Des angiodysplasies ou un estomac pastèque saignent à bas bruit et entretiennent l'anémie.",
   "comment": "Le médecin dose la ferritine et fait rechercher à l'endoscopie des lésions vasculaires traitées par plasma argon.",
   "oui": "dx:gave", "non": "imp:indolore", "lo": "anémie récidivante", "ln": "pas d'anémie"},
}

IMPASSES = {
 "indolore": {"titre": "Aucune cause ne se confirme", "texte": "Le médecin fait répéter l'endoscopie haute dans de bonnes conditions, puis demande une coloscopie et un angio-scanner si le saignement continue."},
}

SORTIES = {
 "erosive": [{"q": "Le saignement récidive-t-il sous IPP ?", "vers": "q_ulcere", "pourquoi": "Une récidive fait rechercher un ulcère méconnu."}],
 "mallory": [{"q": "Une douleur thoracique ou un emphysème du cou apparaissent-ils ?", "vers": "q_boerhaave", "pourquoi": "Une déchirure peut être transmurale."}],
 "portale": [{"q": "L'hématémèse devient-elle abondante ?", "vers": "q_varices", "pourquoi": "Chez le cirrhotique, une hématémèse abondante se traite comme une rupture de varices."}],
 "ulcere": [{"q": "L'ulcère est-il gastrique, ou le patient maigrit-il ?", "vers": "q_cancer", "pourquoi": "Un ulcère gastrique impose des biopsies pour exclure un cancer."}],
 "fausse": [{"q": "Le sang est-il noir ou le patient a-t-il un méléna ?", "vers": "q_peptique", "pourquoi": "Un sang digéré signe une origine digestive."}],
}
