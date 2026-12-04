SSP = (45, "S2.6")
# Algorithme décisionnel du SSP S2.6 (toux, expectorations, hémoptysie) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin mesure la SpO2 et la fréquence respiratoire et élimine d'abord l'obstruction des voies aériennes, l'hémoptysie massive, l'œdème aigu du poumon et l'exacerbation sévère de BPCO.", "entree": "q_ce"},
 {"id": "E2", "n": "É2", "titre": "Classer la toux : drapeaux rouges, durée, caractère", "but": "Le médecin cherche d'abord les drapeaux rouges, puis range la toux en aiguë, chronique productive ou chronique sèche, car chaque profil ouvre son propre étage.", "entree": "q_alarme"},
 {"id": "E3A", "n": "É3A", "titre": "Toux avec hémoptysie ou altération de l'état général", "but": "Le médecin cherche une tuberculose, qu'il isole d'emblée, puis un cancer bronchique.", "entree": "q_tb"},
 {"id": "E3B", "n": "É3B", "titre": "Toux aiguë de moins de 3 semaines", "but": "Le médecin écarte une pneumonie, puis cherche une cause virale des voies aériennes supérieures ou des bronches.", "entree": "q_pneumonie"},
 {"id": "E3C", "n": "É3C", "titre": "Toux chronique productive", "but": "Le médecin sépare la bronchite chronique du fumeur et les bronchectasies.", "entree": "q_bpco"},
 {"id": "E3D", "n": "É3D", "titre": "Toux chronique sèche", "but": "Le médecin cherche une coqueluche, une fibrose, un asthme, un IEC ou une cause nasale.", "entree": "q_coqueluche"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin cherche les drapeaux rouges, puis classe la toux selon sa durée et son caractère.",
 "E2>E3A": "Une hémoptysie, une perte de poids ou des sueurs nocturnes accompagnent la toux : le médecin cherche une tuberculose, puis un cancer bronchique.",
 "E3A>E2": "Ni la tuberculose ni le cancer ne se dessinent : le médecin classe maintenant la toux selon sa durée.",
 "E2>E3B": "La toux dure depuis moins de trois semaines : le médecin écarte une pneumonie, puis cherche une cause virale.",
 "E2>E3C": "La toux dure et produit des expectorations presque chaque jour : le médecin cherche une bronchite chronique ou des bronchectasies.",
 "E2>E3D": "La toux dure et reste sèche : le médecin cherche une coqueluche, une fibrose, un asthme, un IEC ou une cause nasale.",
}

DEROG = "L'obstruction des voies aériennes par un corps étranger tue en minutes et l'ABCDE place les voies aériennes en premier : le médecin l'écarte avant cette urgence, même si la fiche DX.15 la classe urgente."

Q = {
 # É1
 "q_ce": {"e": "E1", "q": "Une suffocation brutale a-t-elle précédé la toux, ou la toux est-elle devenue inefficace avec aphonie ou cyanose ?",
   "pourquoi": "Un corps étranger qui obstrue le larynx ou la trachée tue en minutes, et un syndrome de pénétration impose la bronchoscopie même si la radiographie est normale.",
   "comment": "Le médecin fait raconter le début (repas, jeu, suffocation), écoute un stridor ou un sibilant unilatéral, et alterne 5 tapes dans le dos et 5 compressions abdominales si la toux est inefficace.",
   "oui": "dx:dx15", "non": "q_hemo", "lo": "pénétration ou obstruction", "ln": "pas de pénétration"},
 "q_hemo": {"e": "E1", "q": "Le patient crache-t-il du sang en grande quantité, plus de 200 mL par 24 heures, ou avec désaturation, confusion ou instabilité hémodynamique ?",
   "pourquoi": "Le sang inonde les bronches et asphyxie le patient bien avant de l'exsanguiner.",
   "comment": "Le médecin estime le volume craché, mesure la SpO2 et la pression, distingue le sang rouge vif et aéré d'une hématémèse, et couche le patient sur le côté qui saigne.",
   "oui": "dx:dx11", "non": "q_oap", "lo": "hémoptysie massive", "ln": "pas de saignement grave", "derogation": DEROG},
 "q_oap": {"e": "E1", "q": "Le patient présente-t-il une orthopnée avec des crépitants bilatéraux et une expectoration mousseuse rosée ?",
   "pourquoi": "Une pression capillaire élevée inonde les alvéoles ; la mousse rosée traduit un œdème pulmonaire et non une infection.",
   "comment": "Le médecin assoit le patient, ausculte les deux bases, mesure la pression et enregistre l'ECG dans les 10 minutes.",
   "oui": "dx:dx14", "non": "q_bpcosev", "lo": "œdème pulmonaire", "ln": "pas d'œdème", "derogation": DEROG},
 "q_bpcosev": {"e": "E1", "q": "Le patient BPCO connu présente-t-il une somnolence, un astérixis, une respiration paradoxale ou une SpO2 inférieure à 88 % ?",
   "pourquoi": "L'épuisement des muscles respiratoires laisse le CO2 s'accumuler, et l'acidose respiratoire mène au coma.",
   "comment": "Le médecin observe la vigilance et le thorax, cherche un astérixis, mesure la SpO2 et fait une gazométrie.",
   "oui": "dx:dx13", "non": "q_alarme", "lo": "exacerbation sévère", "ln": "pas d'épuisement", "derogation": DEROG},
 # É2
 "q_alarme": {"e": "E2", "q": "La toux s'accompagne-t-elle d'une hémoptysie, d'une perte de poids involontaire ou de sueurs nocturnes ?",
   "pourquoi": "Ces drapeaux rouges orientent vers une tuberculose ou un cancer bronchique, qu'il faut prouver avant de retenir une cause bénigne.",
   "comment": "Le médecin pèse le patient, chiffre la perte de poids et le tabagisme, et fait préciser la quantité et la répétition du sang.",
   "oui": "q_tb", "non": "q_aigue", "lo": "drapeau rouge", "ln": "aucun drapeau rouge"},
 "q_aigue": {"e": "E2", "q": "La toux dure-t-elle depuis moins de 3 semaines ?",
   "pourquoi": "Une toux aiguë relève surtout d'une infection respiratoire qui guérit seule, alors qu'une toux qui dure appelle une autre démarche.",
   "comment": "Le médecin fait dater le début de la toux et le rhume éventuel qui l'a précédée.",
   "oui": "q_pneumonie", "non": "q_productive", "lo": "toux aiguë", "ln": "toux qui dure"},
 "q_productive": {"e": "E2", "q": "La toux qui dure produit-elle des expectorations presque chaque jour ?",
   "pourquoi": "Une toux productive chronique traduit une hypersécrétion bronchique, alors qu'une toux sèche oriente vers les voies aériennes supérieures, l'asthme, un médicament ou le parenchyme.",
   "comment": "Le médecin fait décrire l'aspect, la quantité et l'horaire des expectorations, puis demande une radiographie et une spirométrie, examens de base de toute toux chronique.",
   "oui": "q_bpco", "non": "q_coqueluche", "lo": "productive", "ln": "sèche"},
 # É3A
 "q_tb": {"e": "E3A", "q": "La toux dure-t-elle depuis plus de trois semaines avec fébricule, sueurs nocturnes ou amaigrissement, chez un patient exposé à un contage, né dans un pays de forte endémie ou immunodéprimé ?",
   "pourquoi": "La caverne tuberculeuse rend le patient contagieux ; l'isolement doit précéder la radiographie.",
   "comment": "Le médecin fait porter un masque chirurgical au patient, met un masque FFP2, demande une radiographie et trois expectorations matinales pour microscopie, PCR GeneXpert et culture.",
   "oui": "dx:dx12", "non": "q_cancer", "lo": "tuberculose possible", "ln": "pas de contexte"},
 "q_cancer": {"e": "E3A", "q": "Le patient fume-t-il ou a-t-il fumé, avec une toux nouvelle ou modifiée, un hippocratisme digital ou une adénopathie sus-claviculaire ?",
   "pourquoi": "Une tumeur bronchique érode la muqueuse et saigne ; un fumeur qui crache du sang ou maigrit doit avoir un scanner, même si la radiographie paraît normale.",
   "comment": "Le médecin chiffre le tabagisme, recherche une exposition à l'amiante, palpe les creux sus-claviculaires et demande un scanner thoracique, que toute hémoptysie impose chez un fumeur de plus de 40 ans.",
   "oui": "dx:dx9", "non": "q_aigue", "lo": "fumeur à risque", "ln": "pas de profil tumoral"},
 # É3B
 "q_pneumonie": {"e": "E3B", "q": "Le patient présente-t-il une fièvre avec tachypnée, crépitants en foyer, matité, souffle tubaire ou SpO2 inférieure à 92 % ?",
   "pourquoi": "Une condensation alvéolaire change la conduite : elle impose l'antibiotique et un tri de gravité par le CRB-65.",
   "comment": "Le médecin prend les constantes, ausculte en comparant les deux côtés, calcule le CRB-65 et demande une radiographie et une CRP si un signe de pneumonie apparaît.",
   "oui": "dx:dx6", "non": "q_rhino", "lo": "signes de pneumonie", "ln": "pas de foyer"},
 "q_rhino": {"e": "E3B", "q": "Le patient présente-t-il une rhinorrhée, une obstruction nasale ou une sensation d'écoulement dans la gorge ?",
   "pourquoi": "L'inflammation nasale fait couler des sécrétions sur le larynx et entretient la toux, sans besoin d'antibiotique.",
   "comment": "Le médecin examine les fosses nasales et la paroi pharyngée postérieure, où il voit le mucus qui s'écoule.",
   "oui": "dx:dx2", "non": "q_bronchite", "lo": "signes nasaux", "ln": "nez libre"},
 "q_bronchite": {"e": "E3B", "q": "L'auscultation est-elle sans foyer, avec des constantes normales et une toux apparue au décours d'un rhume ?",
   "pourquoi": "La bronchite aiguë virale se diagnostique cliniquement ; une toux aiguë sans signe de pneumonie ni drapeau rouge ne nécessite aucun examen.",
   "comment": "Le médecin vérifie la température, la fréquence respiratoire et la SpO2, et ausculte les deux champs.",
   "oui": "dx:dx1", "non": "imp:aigue", "lo": "bronchite virale", "ln": "aucun profil"},
 # É3C
 "q_bpco": {"e": "E3C", "q": "Le patient fumeur ou exposé crache-t-il au moins 3 mois par an depuis deux années consécutives ?",
   "pourquoi": "L'hypersécrétion chronique du fumeur définit la bronchite chronique ; la spirométrie dit si une obstruction fixe s'y ajoute.",
   "comment": "Le médecin chiffre le tabagisme et demande une spirométrie après bronchodilatateur.",
   "oui": "dx:dx3", "non": "q_dilatation", "lo": "bronchite chronique", "ln": "pas de critère"},
 "q_dilatation": {"e": "E3C", "q": "Le patient crache-t-il chaque jour une bronchorrhée abondante, avec des infections bronchiques répétées ou des crépitants grossiers fixes ?",
   "pourquoi": "Des bronches dilatées retiennent le mucus et s'infectent ; une bronchorrhée de plus de 30 mL par jour oriente vers des bronchectasies.",
   "comment": "Le médecin fait estimer le volume quotidien des expectorations, envoie une culture et demande un scanner haute résolution.",
   "oui": "dx:dx7", "non": "imp:productive", "lo": "bronchorrhée", "ln": "aucun profil"},
 # É3D
 "q_coqueluche": {"e": "E3D", "q": "La toux évolue-t-elle par quintes, avec reprise inspiratoire bruyante ou vomissements après les quintes, ou après un contact avec un cas ?",
   "pourquoi": "La toxine pertussique entretient une toux de plusieurs semaines ; le diagnostic protège surtout les nourrissons.",
   "comment": "Le médecin fait décrire une quinte, recherche un contact et demande une PCR nasopharyngée pendant les trois premières semaines.",
   "oui": "dx:dx8", "non": "q_fpi", "lo": "quintes", "ln": "pas de quintes"},
 "q_fpi": {"e": "E3D", "q": "Le patient s'essouffle-t-il à l'effort, avec des crépitants secs « velcro » aux bases ou un hippocratisme digital ?",
   "pourquoi": "La fibrose rigidifie le poumon et altère la diffusion ; les crépitants velcro la signalent avant la radiographie.",
   "comment": "Le médecin ausculte les bases en fin d'inspiration, examine les doigts, mesure la SpO2 au test de marche et demande un CT haute résolution.",
   "oui": "dx:dx10", "non": "q_asthme", "lo": "crépitants velcro", "ln": "auscultation normale"},
 "q_asthme": {"e": "E3D", "q": "La toux sèche survient-elle surtout la nuit ou après l'effort, déclenchée par le froid, les odeurs ou le rire, chez un patient atopique ?",
   "pourquoi": "L'hyperréactivité bronchique abaisse le seuil de la toux ; une obstruction variable confirme l'asthme.",
   "comment": "Le médecin demande une spirométrie avec test de réversibilité, où une hausse du VEMS d'au moins 12 pour cent et 200 mL confirme l'obstruction variable.",
   "oui": "dx:dx4", "non": "q_iec", "lo": "profil asthmatique", "ln": "pas de profil"},
 "q_iec": {"e": "E3D", "q": "Le patient prend-il un inhibiteur de l'enzyme de conversion ?",
   "pourquoi": "L'IEC accumule la bradykinine dans les voies aériennes ; son arrêt précède tout autre examen.",
   "comment": "Le médecin relit la liste des médicaments, y compris les associations fixes.",
   "oui": "dx:dx5", "non": "q_stvas", "lo": "sous IEC", "ln": "pas d'IEC"},
 "q_stvas": {"e": "E3D", "q": "Le patient se racle-t-il la gorge, sent-il un écoulement postérieur ou présente-t-il une rhinorrhée ou une obstruction nasale chronique ?",
   "pourquoi": "Le syndrome de toux des voies aériennes supérieures compte, avec l'asthme et le reflux, parmi les causes les plus fréquentes de toux chronique.",
   "comment": "Le médecin examine le nez et le pharynx, puis juge la réponse au traitement nasal en 2 à 4 semaines.",
   "oui": "dx:dx2", "non": "imp:seche", "lo": "jetage postérieur", "ln": "aucun profil"},
}

IMPASSES = {
 "aigue": {"titre": "Aucune cause aiguë ne se confirme", "texte": "Le médecin réévalue le patient si la toux dépasse trois semaines ou si une fièvre, une dyspnée ou une hémoptysie apparaissent ; une toux aiguë sans signe de pneumonie ni drapeau rouge ne nécessite aucun examen."},
 "productive": {"titre": "Aucune cause productive ne se confirme", "texte": "Le médecin complète par une radiographie, une spirométrie, une culture d'expectoration et un scanner thoracique, puis adresse le patient au pneumologue."},
 "seche": {"titre": "Aucune cause de toux sèche ne se confirme", "texte": "Le médecin recherche un reflux, vérifie la radiographie et la spirométrie et adresse le patient au pneumologue ; une toux chronique réfractaire relève d'une thérapie de contrôle de la toux par logopédie ou physiothérapie."},
 "cardiaque": {"titre": "Une cause coronaire reste à écarter", "texte": "Le médecin enregistre un ECG et dose la troponine, car une oppression constrictive qui ne cède pas sous bronchodilatateur peut traduire une ischémie myocardique."},
}

SORTIES = {
 "dx1": [
  {"q": "La fièvre dépasse-t-elle 38,5 °C plus de 3 jours, ou un foyer apparaît-il ?", "vers": "q_pneumonie", "pourquoi": "Une fièvre qui persiste oriente vers une pneumonie ou une grippe compliquée."},
  {"q": "La toux devient-elle quinteuse, avec reprise inspiratoire bruyante ou vomissements ?", "vers": "q_coqueluche", "pourquoi": "Des quintes avec reprise inspiratoire font évoquer la coqueluche et protéger les nourrissons de l'entourage."},
  {"q": "La toux dure-t-elle plus de 3 semaines ?", "vers": "q_alarme", "pourquoi": "Une toux qui dépasse trois semaines impose de chercher une autre cause, à commencer par les drapeaux rouges."}],
 "dx2": [{"q": "Une hémoptysie ou une perte de poids apparaissent-elles ?", "vers": "q_alarme", "pourquoi": "Ces signes sortent du cadre d'une cause nasale et imposent une autre démarche."}],
 "dx3": [
  {"q": "Une somnolence, un astérixis ou une SpO2 inférieure à 88 % apparaissent-ils ?", "vers": "q_bpcosev", "pourquoi": "Ces signes traduisent une exacerbation sévère avec hypercapnie."},
  {"q": "Le patient maigrit-il rapidement ?", "vers": "q_cancer", "pourquoi": "Une perte de poids rapide chez un patient BPCO impose un scanner thoracique à la recherche d'un cancer bronchique."},
  {"q": "Une bronchorrhée abondante ou des exacerbations infectieuses répétées persistent-elles ?", "vers": "q_dilatation", "pourquoi": "La BPCO et les bronchectasies coexistent souvent ; le scanner haute résolution les distingue."}],
 "dx4": [{"q": "Une oppression constrictive persiste-t-elle sous bronchodilatateur ?", "vers": "imp:cardiaque", "pourquoi": "Une oppression qui ne cède pas sous bronchodilatateur impose un ECG et une troponine."}],
 "dx5": [{"q": "La toux persiste-t-elle plusieurs semaines après l'arrêt de l'IEC ?", "vers": "q_stvas", "pourquoi": "Une toux persistante après l'arrêt de l'IEC impose de chercher une autre cause, comme un jetage postérieur, un asthme ou un reflux."}],
 "dx7": [{"q": "Le patient crache-t-il soudain du sang en abondance ?", "vers": "q_hemo", "pourquoi": "Une hémoptysie massive sur bronchectasies tue par asphyxie et impose le décubitus latéral du côté qui saigne."}],
}
