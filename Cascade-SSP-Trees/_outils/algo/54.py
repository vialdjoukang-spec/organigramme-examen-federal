SSP = (54, "S3.3")
# Algorithme décisionnel du SSP S3.3 (masse abdominale) : questions oui/non, étages communicants, sorties de contrôle.
# Cibles : "q:<id>" (question), "dx:<id>" (fiche diagnostic du SSP), "imp:<id>" (impasse : conduite par défaut).
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin écarte d'abord la rupture aortique, la rupture splénique, l'étranglement herniaire et l'invagination du nourrisson, qui tuent ou nécrosent l'intestin en quelques heures.", "entree": "q_rupture"},
 {"id": "E2", "n": "É2", "titre": "Classer la masse selon sa topographie et son plan", "but": "Le médecin range la masse dans un des quatre profils (battante ou pariétale, sous un rebord costal, du flanc, digestive profonde), car la topographie et le plan désignent l'organe d'origine.", "entree": "q_paroi"},
 {"id": "E3A", "n": "É3A", "titre": "Masse battante ou pariétale : aorte ou hernie", "but": "Le médecin distingue un anévrisme de l'aorte abdominale d'une hernie réductible par l'expansion systolique et la réduction en décubitus.", "entree": "q_aaa"},
 {"id": "E3B", "n": "É3B", "titre": "Masse sous un rebord costal : ganglions, rate ou foie", "but": "Le médecin cherche d'abord un lymphome derrière les symptômes B, puis distingue la rate du foie.", "entree": "q_lymphome"},
 {"id": "E3C", "n": "É3C", "titre": "Masse du flanc : rein tumoral ou polykystique", "but": "Le médecin cherche un cancer du rein avant de retenir une polykystose.", "entree": "q_rein"},
 {"id": "E3D", "n": "É3D", "titre": "Masse digestive profonde : appendice, côlon, estomac ou fécalome", "but": "Le médecin cherche le plastron et le cancer colique avant la tumeur stromale et le fécalome.", "entree": "q_plastron"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe maintenant la masse selon sa topographie et son plan.",
 "E2>E3A": "La masse est battante ou suit la paroi : le médecin tranche entre l'aorte et une hernie.",
 "E2>E3B": "La masse descend à l'inspiration sous un rebord costal ou s'accompagne d'adénopathies : le médecin cherche un lymphome, puis la rate ou le foie.",
 "E2>E3C": "La masse occupe un flanc avec un contact lombaire : le médecin cherche une cause rénale.",
 "E2>E3D": "La masse reste profonde, ni pariétale, ni costale, ni lombaire : le médecin cherche une cause digestive.",
}

Q = {
 # É1
 "q_rupture": {"e": "E1", "q": "La masse est-elle battante et douloureuse, avec une hypotension, une syncope ou une douleur lombaire brutale ?",
   "pourquoi": "Un anévrisme aortique fissuré ou rompu saigne dans le rétropéritoine : l'hématome se tamponne d'abord, puis l'hémorragie reprend et tue en quelques minutes.",
   "comment": "Le médecin mesure la pression, palpe une masse pulsatile et expansive au-dessus de l'ombilic et les pouls fémoraux, puis réalise une échographie POCUS de l'aorte.",
   "oui": "dx:dx12", "non": "q_rate", "lo": "rupture suspecte", "ln": "aorte non suspecte"},
 "q_rate": {"e": "E1", "q": "Une douleur de l'hypocondre gauche avec hypotension ou tachycardie suit-elle un traumatisme abdominal, ou survient-elle sur une splénomégalie connue ou une mononucléose ?",
   "pourquoi": "Une rate augmentée de volume se rompt au moindre choc, parfois en deux temps, et l'hémopéritoine provoque un choc hémorragique.",
   "comment": "Le médecin cherche le traumatisme, la mononucléose ou la splénomégalie connue, mesure la pression et le pouls et réalise une eFAST.",
   "oui": "dx:dx14", "non": "q_etranglee", "lo": "rupture splénique", "ln": "rate non suspecte"},
 "q_etranglee": {"e": "E1", "q": "Une hernie est-elle devenue irréductible, tendue et douloureuse, avec des vomissements ou un arrêt des gaz ?",
   "pourquoi": "La striction au collet coupe le retour veineux puis l'apport artériel, et l'anse se nécrose en quelques heures, surtout au-delà de 4 à 6 heures.",
   "comment": "Le médecin palpe les orifices inguinaux, cruraux et ombilicaux, précise l'heure du début de l'irréductibilité et recherche une défense, un érythème et des signes d'occlusion.",
   "oui": "dx:dx11", "non": "q_invagination", "lo": "étranglement", "ln": "pas d'étranglement"},
 "q_invagination": {"e": "E1", "q": "Un nourrisson présente-t-il des accès de pleurs paroxystiques avec pâleur, des vomissements, une rectorragie ou un boudin palpable ?",
   "pourquoi": "Un segment d'intestin engagé dans le segment d'aval comprime son mésentère et s'ischémie si la réduction tarde ; une forme léthargique imite une méningite.",
   "comment": "Le médecin interroge les parents sur les accès de pleurs, palpe l'abdomen à la recherche du boudin et demande une échographie en urgence ; chez l'adulte, la réponse est non.",
   "oui": "dx:dx15", "non": "q_paroi", "lo": "invagination", "ln": "non concerné"},
 # É2
 "q_paroi": {"e": "E2", "q": "La masse est-elle battante, ou pariétale, apparaissant debout ou à la toux et persistant à la contraction abdominale ?",
   "pourquoi": "Une masse battante et expansive désigne l'aorte, et une masse qui suit la paroi désigne une hernie : les deux relèvent d'une conduite propre, sans bilan digestif.",
   "comment": "Le médecin palpe la masse couché puis debout, fait tousser le patient et lui demande de soulever la tête pour contracter les grands droits.",
   "oui": "q_aaa", "non": "q_hypo", "lo": "battante ou pariétale", "ln": "masse profonde"},
 "q_hypo": {"e": "E2", "q": "La masse siège-t-elle sous un rebord costal et descend-elle à l'inspiration, ou des adénopathies ou des symptômes B l'accompagnent-ils ?",
   "pourquoi": "Une masse qui suit la respiration vient du foie ou de la rate, et des adénopathies avec symptômes B orientent vers une hémopathie.",
   "comment": "Le médecin palpe sous les rebords costaux pendant l'inspiration profonde, percute la matité et examine toutes les aires ganglionnaires.",
   "oui": "q_lymphome", "non": "q_flanc", "lo": "costale ou ganglionnaire", "ln": "ni costale ni ganglionnaire"},
 "q_flanc": {"e": "E2", "q": "La masse occupe-t-elle un flanc, avec un contact lombaire ou un ballottement ?",
   "pourquoi": "Une masse rétropéritonéale du flanc vient le plus souvent du rein, ce qui oriente vers l'hématurie et l'imagerie rénale.",
   "comment": "Le médecin place une main sous la fosse lombaire et l'autre sur le flanc, puis donne de petites impulsions pour percevoir le ballottement rénal.",
   "oui": "q_rein", "non": "q_plastron", "lo": "masse du flanc", "ln": "masse digestive"},
 # É3A
 "q_aaa": {"e": "E3A", "q": "Une masse battante et expansive se palpe-t-elle au-dessus de l'ombilic, surtout chez un homme de plus de 60 ans ou fumeur ?",
   "pourquoi": "Un anévrisme se dilate en silence, et le risque de rupture croît avec le diamètre et la vitesse de croissance.",
   "comment": "Le médecin pose ses deux mains de part et d'autre de la masse et vérifie qu'elles s'écartent à chaque systole, puis demande une échographie de l'aorte.",
   "oui": "dx:dx7", "non": "q_hernie", "lo": "anévrisme", "ln": "pas d'expansion"},
 "q_hernie": {"e": "E3A", "q": "La tuméfaction apparaît-elle debout ou à la toux et se réduit-elle couché, sans douleur vive ?",
   "pourquoi": "Une hernie réductible garde un collet large ; son diagnostic reste clinique et ne demande aucune imagerie quand elle est évidente.",
   "comment": "Le médecin palpe l'orifice pendant la toux, réduit doucement la tuméfaction en décubitus et vérifie l'absence de douleur, de dureté et d'érythème.",
   "oui": "dx:dx1", "non": "imp:pseudo", "lo": "hernie réductible", "ln": "pas de hernie"},
 # É3B
 "q_lymphome": {"e": "E3B", "q": "Des symptômes B (fièvre > 38 °C, sueurs nocturnes, perte de poids > 10 % en 6 mois) ou des adénopathies persistant depuis plus de 4 semaines accompagnent-ils la masse ?",
   "pourquoi": "Des cytokines libérées par une prolifération lymphoïde provoquent les symptômes B, et un ganglion qui persiste impose une biopsie-exérèse avant tout corticoïde.",
   "comment": "Le médecin quantifie la fièvre, les sueurs et la perte de poids, palpe les aires ganglionnaires, dont la région sus-claviculaire, et demande une formule sanguine avec frottis.",
   "oui": "dx:dx8", "non": "q_splen", "lo": "symptômes B", "ln": "pas de symptômes B"},
 "q_splen": {"e": "E3B", "q": "La masse siège-t-elle dans l'hypocondre gauche, déborde-t-elle le rebord costal et descend-elle à l'inspiration vers la fosse iliaque droite ?",
   "pourquoi": "La rate grossit vers le bas et en dedans ; son volume oriente vers une hémopathie, une infection ou une hypertension portale.",
   "comment": "Le médecin palpe depuis la fosse iliaque droite vers l'hypocondre gauche pendant l'inspiration, puis l'échographie mesure le grand axe, au-delà de 13 cm.",
   "oui": "dx:dx4", "non": "q_foie", "lo": "splénomégalie", "ln": "pas la rate"},
 "q_foie": {"e": "E3B", "q": "La masse prolonge-t-elle le bord inférieur du foie dans l'hypocondre droit, avec une matité continue jusqu'au thorax ?",
   "pourquoi": "Une hépatomégalie traduit une surcharge, une congestion, une fibrose ou une infiltration, que l'échographie et la biologie trient.",
   "comment": "Le médecin mesure la flèche hépatique par la percussion, palpe le bord inférieur et recherche une ascite, un ictère ou un reflux hépato-jugulaire.",
   "oui": "dx:dx5", "non": "imp:pseudo", "lo": "hépatomégalie", "ln": "pas le foie"},
 # É3C
 "q_rein": {"e": "E3C", "q": "Une masse unilatérale du flanc s'accompagne-t-elle d'une hématurie macroscopique ou d'une douleur du flanc ?",
   "pourquoi": "Une hématurie macroscopique avec douleur du flanc oriente vers un cancer du rein, qui saigne dans la voie excrétrice ou le rétropéritoine.",
   "comment": "Le médecin recherche l'hématurie à l'œil et à la bandelette, palpe les deux flancs et demande une échographie puis un scanner rénal.",
   "oui": "dx:dx9", "non": "q_pkrad", "lo": "masse rénale suspecte", "ln": "pas d'hématurie"},
 "q_pkrad": {"e": "E3C", "q": "Les deux flancs sont-ils occupés par des reins augmentés de volume, chez un patient hypertendu ou avec un parent atteint de polykystose ?",
   "pourquoi": "Une polykystose autosomique dominante grossit les deux reins et se transmet à la moitié des enfants d'un parent atteint.",
   "comment": "Le médecin palpe les deux flancs, mesure la pression et demande une échographie rénale, qui compte les kystes selon l'âge.",
   "oui": "dx:dx6", "non": "imp:pseudo", "lo": "deux gros reins", "ln": "pas de polykystose"},
 # É3D
 "q_plastron": {"e": "E3D", "q": "Une fièvre et une masse douloureuse de la fosse iliaque droite suivent-elles quelques jours de douleur ?",
   "pourquoi": "Une appendicite évoluée s'entoure de l'épiploon et des anses en un plastron, où un abcès peut se former et se rompre en péritonite.",
   "comment": "Le médecin prend la température, palpe la fosse iliaque droite, demande la CRP et une échographie ou un scanner.",
   "oui": "dx:dx13", "non": "q_colon", "lo": "masse fébrile", "ln": "pas de fièvre"},
 "q_colon": {"e": "E3D", "q": "Une masse dure du cadre colique s'accompagne-t-elle d'une anémie, de rectorragies ou d'une modification récente du transit ?",
   "pourquoi": "Un cancer colique saigne à bas bruit et rétrécit la lumière ; une masse dure avec anémie justifie une coloscopie dans un délai de 2 à 4 semaines.",
   "comment": "Le médecin palpe le cadre colique, fait un toucher rectal, demande l'hémoglobine et la ferritine, puis organise la coloscopie.",
   "oui": "dx:dx3", "non": "q_gist", "lo": "masse colique suspecte", "ln": "pas de signe colique"},
 "q_gist": {"e": "E3D", "q": "Une masse épigastrique ou péri-ombilicale s'accompagne-t-elle d'une hémorragie digestive ou d'une anémie inexpliquée ?",
   "pourquoi": "Une tumeur stromale de l'estomac ou du grêle grossit hors de la lumière, s'ulcère et saigne, parfois sans autre symptôme.",
   "comment": "Le médecin recherche un méléna ou une hématémèse, demande l'hémoglobine, puis une endoscopie haute et une écho-endoscopie.",
   "oui": "dx:dx10", "non": "q_fecalome", "lo": "masse qui saigne", "ln": "pas de saignement"},
 "q_fecalome": {"e": "E3D", "q": "La masse de la fosse iliaque gauche est-elle malléable, chez un sujet âgé constipé, avec un fécalome au toucher rectal ?",
   "pourquoi": "Des selles desséchées forment une masse qui garde l'empreinte du doigt, distend le côlon et comprime souvent le col vésical.",
   "comment": "Le médecin fait un toucher rectal, réalise un Bladder-scan pour un globe associé et dose la créatinine et les électrolytes.",
   "oui": "dx:dx2", "non": "imp:pseudo", "lo": "fécalome", "ln": "pas de fécalome"},
}

IMPASSES = {
 "pseudo": {"titre": "Aucune masse organique ne se confirme", "texte": "Le médecin élimine une pseudomasse : il vide la vessie par sondage, fait une βhCG chez la femme en âge de procréer et fait contracter l'abdomen, car l'aorte normale, le sigmoïde plein, le lobe de Riedel et la vessie pleine trompent la palpation ; il organise ensuite une échographie abdominale et une biologie de base, puis un scanner avec injection ou une IRM selon l'organe."},
}

# Sorties de contrôle : après un diagnostic, une réponse « oui » renvoie vers une autre question.
SORTIES = {
 "dx7": [{"q": "L'anévrisme devient-il douloureux, ou une hypotension ou une syncope surviennent-elles ?", "vers": "q_rupture", "pourquoi": "Un anévrisme qui devient symptomatique se fissure : le médecin le traite comme une rupture jusqu'à preuve du contraire."}],
 "dx1": [{"q": "La hernie devient-elle irréductible, tendue ou douloureuse ?", "vers": "q_etranglee", "pourquoi": "Un étranglement menace l'anse en quelques heures et contre-indique le taxis."}],
 "dx4": [{"q": "Une douleur brutale de l'hypocondre gauche survient-elle après un choc, même minime ?", "vers": "q_rate", "pourquoi": "Une rate augmentée de volume se rompt au moindre traumatisme, parfois en deux temps."}],
 "dx2": [{"q": "La masse persiste-t-elle après l'évacuation, ou une anémie ou une rectorragie apparaissent-elles ?", "vers": "q_colon", "pourquoi": "Un fécalome qui récidive ou une masse résiduelle imposent d'exclure une tumeur colique par l'endoscopie."}],
 "dx6": [{"q": "L'imagerie montre-t-elle une masse solide ou un kyste complexe, ou l'hématurie persiste-t-elle ?", "vers": "q_rein", "pourquoi": "Une masse solide dans un rein polykystique fait rechercher un carcinome rénal."}],
 "dx5": [{"q": "Des symptômes B ou des adénopathies accompagnent-ils l'hépatomégalie ?", "vers": "q_lymphome", "pourquoi": "Une infiltration lymphomateuse peut se révéler par un gros foie."}],
}
