SSP = (95, "S7.1")
# Algorithme décisionnel du SSP S7.1 (troubles de l'équilibre, chutes) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord la syncope cardiaque, l'AVC de la fosse postérieure, l'hématome sous-dural, l'encéphalopathie de Wernicke et la fracture, qui tuent ou rendent grabataire.", "entree": "q_cardiaque"},
 {"id": "E2", "n": "É2", "titre": "Classer la chute selon son mécanisme", "but": "Le médecin sépare le malaise transitoire de l'instabilité permanente, puis l'ataxie cérébelleuse de l'ataxie sensorielle et de la marche du sujet âgé.", "entree": "q_malaise"},
 {"id": "E3A", "n": "É3A", "titre": "Malaise ou vertige transitoire", "but": "Le médecin cherche une baisse de pression au lever, un réflexe vagal ou un vertige positionnel.", "entree": "q_ortho"},
 {"id": "E3B", "n": "É3B", "titre": "Ataxie cérébelleuse", "but": "Le médecin cherche une cérébellite chez l'enfant, puis une atteinte cérébelleuse chez l'adulte.", "entree": "q_cerebellite"},
 {"id": "E3C", "n": "É3C", "titre": "Ataxie sensorielle", "but": "Le médecin sépare la perte de la proprioception de la perte des deux vestibules.", "entree": "q_proprio"},
 {"id": "E3D", "n": "É3D", "titre": "Marche du sujet âgé et chutes répétées", "but": "Le médecin cherche une hydrocéphalie ou un Parkinson avant de conclure à des chutes multifactorielles.", "entree": "q_hpn"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe la chute selon son mécanisme.",
 "E2>E3A": "La chute suit un malaise ou un vertige bref : le médecin cherche une cause hémodynamique ou vestibulaire.",
 "E2>E3B": "L'instabilité persiste les yeux ouverts : le médecin cherche une atteinte du cervelet.",
 "E2>E3C": "L'instabilité s'aggrave les yeux fermés : le médecin cherche une perte sensorielle.",
 "E2>E3D": "Le patient âgé chute à répétition sans ataxie franche : le médecin cherche une cause neurologique puis les facteurs de chute.",
}

Q = {
 # É1
 "q_cardiaque": {"e": "E1", "q": "La chute s'est-elle produite brutalement, sans prodrome, à l'effort ou en position couchée, avec une perte de connaissance ?",
   "pourquoi": "Un trouble du rythme ou un obstacle à l'éjection coupe brutalement la perfusion cérébrale et peut tuer à la récidive.",
   "comment": "Le médecin interroge le témoin, cherche une plaie du menton, ausculte le cœur et enregistre un ECG puis un monitoring.",
   "oui": "dx:cardiaque", "non": "q_avc", "lo": "syncope brutale", "ln": "pas de syncope"},
 "q_avc": {"e": "E1", "q": "Un vertige brutal avec vomissements et céphalée occipitale empêche-t-il le patient de tenir assis sans appui ?",
   "pourquoi": "Un AVC du cervelet peut gonfler et comprimer le tronc cérébral en quelques heures.",
   "comment": "Le médecin fait asseoir le patient sans appui, réalise le HINTS et cherche une dysmétrie, puis appelle le 144 pour la filière AVC.",
   "oui": "dx:avc", "non": "q_hsd", "lo": "ataxie brutale", "ln": "tient assis"},
 "q_hsd": {"e": "E1", "q": "Un patient âgé, alcoolique ou sous anticoagulant ou antiagrégant présente-t-il une confusion ou des chutes répétées après un choc à la tête, même minime ou oublié ?",
   "pourquoi": "Les veines ponts se rompent facilement chez l'âgé, et l'anticoagulant fait grossir l'hématome lentement.",
   "comment": "Le médecin vérifie les médicaments, cherche un déficit focal et demande un scanner cérébral sans injection.",
   "oui": "dx:hsd", "non": "q_wernicke", "lo": "terrain à risque confus", "ln": "pas de risque"},
 "q_wernicke": {"e": "E1", "q": "Une ataxie s'accompagne-t-elle de confusion ou de troubles des mouvements oculaires chez un patient alcoolique ou dénutri ?",
   "pourquoi": "Un manque de thiamine détruit les noyaux du tronc et laisse une amnésie définitive s'il n'est pas corrigé.",
   "comment": "Le médecin cherche un nystagmus ou une ophtalmoplégie et administre la thiamine IV avant tout glucose.",
   "oui": "dx:wernicke", "non": "q_fracture", "lo": "triade de Wernicke", "ln": "pas de triade"},
 "q_fracture": {"e": "E1", "q": "Le patient est-il incapable de prendre appui après la chute, avec un membre raccourci et tourné en dehors ?",
   "pourquoi": "Une fracture du col fémoral ou du bassin saigne, immobilise et augmente la mortalité si la chirurgie tarde.",
   "comment": "Le médecin compare la longueur et la rotation des membres, palpe le bassin, demande une radiographie et dose CK et créatinine si le patient est resté plus d'une heure au sol.",
   "oui": "dx:fracture", "non": "q_malaise", "lo": "appui impossible", "ln": "appui possible"},
 # É2
 "q_malaise": {"e": "E2", "q": "La chute a-t-elle suivi un malaise bref, un étourdissement ou un vertige rotatoire, avec un retour rapide à la normale ?",
   "pourquoi": "Un épisode transitoire oriente vers une cause hémodynamique ou vestibulaire, et non vers une atteinte permanente de l'équilibre.",
   "comment": "Le médecin fait raconter les secondes qui ont précédé la chute et l'état entre les épisodes.",
   "oui": "q_ortho", "non": "q_instab", "lo": "épisode bref", "ln": "trouble durable"},
 "q_instab": {"e": "E2", "q": "Le patient marche-t-il en permanence de façon titubante, sur une base élargie ?",
   "pourquoi": "Une ataxie traduit une atteinte du cervelet, de la proprioception ou des vestibules.",
   "comment": "Le médecin observe la marche, le demi-tour et la marche en tandem.",
   "oui": "q_romberg", "non": "q_hpn", "lo": "ataxie", "ln": "pas d'ataxie"},
 "q_romberg": {"e": "E2", "q": "L'instabilité s'aggrave-t-elle nettement quand le patient ferme les yeux, pieds joints ?",
   "pourquoi": "La vue compense une perte sensorielle mais pas une atteinte du cervelet : le Romberg sépare les deux mécanismes.",
   "comment": "Le médecin fait tenir le patient pieds joints, bras tendus, puis lui fait fermer les yeux en restant prêt à le retenir.",
   "oui": "q_proprio", "non": "q_cerebellite", "lo": "Romberg positif", "ln": "Romberg négatif"},
 # É3A
 "q_ortho": {"e": "E3A", "q": "L'étourdissement survient-il quelques secondes après le lever, avec une chute de la pression debout ?",
   "pourquoi": "Une baisse de la pression au lever prive le cerveau de sang, souvent à cause d'un médicament, d'une déshydratation ou d'une dysautonomie.",
   "comment": "Le médecin mesure la pression couché, puis après 1 et 3 minutes debout, et revoit les antihypertenseurs et les diurétiques.",
   "oui": "dx:orthostatique", "non": "q_vppb", "lo": "au lever", "ln": "pas au lever"},
 "q_vppb": {"e": "E3A", "q": "Un vertige rotatoire de moins d'une minute apparaît-il en se couchant, en se tournant au lit ou en levant la tête ?",
   "pourquoi": "Des otoconies déplacées dans un canal semi-circulaire provoquent un vertige bref et positionnel.",
   "comment": "Le médecin réalise la manœuvre de Dix-Hallpike et traite par la manœuvre d'Epley si le nystagmus est typique.",
   "oui": "dx:vppb", "non": "q_vagal", "lo": "vertige positionnel", "ln": "pas positionnel"},
 "q_vagal": {"e": "E3A", "q": "Le malaise a-t-il été précédé de sueurs, de nausées et d'une vision trouble, dans un contexte de douleur, de chaleur ou de station debout prolongée ?",
   "pourquoi": "Un réflexe vagal ralentit le cœur et dilate les vaisseaux, avec des prodromes qui protègent souvent de la chute brutale.",
   "comment": "Le médecin fait décrire le contexte et les prodromes et vérifie l'ECG.",
   "oui": "dx:vagal", "non": "imp:malaise", "lo": "prodromes vagaux", "ln": "aucun profil"},
 # É3B
 "q_cerebellite": {"e": "E3B", "q": "Un enfant présente-t-il une ataxie aiguë 5 à 15 jours après une varicelle ou une virose ?",
   "pourquoi": "Une réaction immune post-infectieuse enflamme le cervelet de façon transitoire.",
   "comment": "Le médecin vérifie la conscience et l'absence de signe focal, et demande une imagerie si l'évolution est atypique.",
   "oui": "dx:cerebellite", "non": "q_dysmetrie", "lo": "post-varicelle", "ln": "adulte ou pas de virose"},
 "q_dysmetrie": {"e": "E3B", "q": "La marche ébrieuse s'accompagne-t-elle d'une dysmétrie ou d'un tremblement intentionnel ?",
   "pourquoi": "Le cervelet coordonne la mesure du mouvement, et son atteinte se voit à l'épreuve doigt-nez.",
   "comment": "Le médecin fait les épreuves doigt-nez et talon-genou et recherche alcool, médicaments et une lésion à l'IRM.",
   "oui": "dx:cerebelleuse", "non": "imp:ataxie", "lo": "dysmétrie", "ln": "aucun profil"},
 # É3C
 "q_proprio": {"e": "E3C", "q": "Le patient a-t-il perdu la sensibilité vibratoire et la position des orteils, avec des réflexes achilléens abolis ?",
   "pourquoi": "Une atteinte des grosses fibres ou des cordons postérieurs prive le cerveau de l'information de position.",
   "comment": "Le médecin teste le diapason aux malléoles et le sens de position du gros orteil et dose glycémie et vitamine B12.",
   "oui": "dx:proprio", "non": "q_oscillo", "lo": "proprioception perdue", "ln": "sensibilité normale"},
 "q_oscillo": {"e": "E3C", "q": "Le patient voit-il le décor sautiller en marchant (oscillopsie), sans vertige rotatoire, après un traitement par aminoside ?",
   "pourquoi": "La perte des deux vestibules supprime la stabilisation du regard pendant le mouvement de la tête.",
   "comment": "Le médecin fait un test d'impulsion céphalique des deux côtés et recherche un traitement ototoxique.",
   "oui": "dx:bilateral", "non": "imp:ataxie", "lo": "oscillopsie", "ln": "aucun profil"},
 # É3D
 "q_hpn": {"e": "E3D", "q": "La marche à petits pas, comme collée au sol, s'accompagne-t-elle de troubles urinaires et cognitifs ?",
   "pourquoi": "L'hydrocéphalie étire les fibres qui commandent la marche, la vessie et l'attention, et elle se traite par dérivation.",
   "comment": "Le médecin chronomètre la marche, teste la cognition et demande une IRM cérébrale puis un test de soustraction de LCR.",
   "oui": "dx:hpn", "non": "q_parkinson", "lo": "triade de Hakim", "ln": "pas de triade"},
 "q_parkinson": {"e": "E3D", "q": "Le patient chute-t-il au demi-tour ou par blocage de la marche, avec lenteur et rigidité ?",
   "pourquoi": "Le manque de dopamine supprime les réflexes posturaux et provoque des blocages de la marche.",
   "comment": "Le médecin recherche une bradykinésie, une rigidité, un tremblement de repos et fait le test de la poussée.",
   "oui": "dx:parkinson", "non": "q_multi", "lo": "parkinsonisme", "ln": "pas de parkinsonisme"},
 "q_multi": {"e": "E3D", "q": "Le patient âgé cumule-t-il plusieurs facteurs de chute : médicaments sédatifs, mauvaise vue, faiblesse des jambes ou domicile inadapté ?",
   "pourquoi": "Chez l'âgé fragile, plusieurs déficits modestes s'additionnent et chaque facteur corrigé réduit le risque.",
   "comment": "Le médecin fait le Timed Up and Go, teste la force et la vue, revoit les médicaments et organise une évaluation du domicile.",
   "oui": "dx:multifacto", "non": "imp:ataxie", "lo": "facteurs multiples", "ln": "aucun facteur"},
}

IMPASSES = {
 "malaise": {"titre": "Le malaise reste inexpliqué", "texte": "Le médecin enregistre un ECG et un Holter, dose glycémie et hémoglobine et adresse le patient en cardiologie si les épisodes se répètent."},
 "ataxie": {"titre": "Aucune cause d'instabilité ne se confirme", "texte": "Le médecin demande une IRM cérébrale et médullaire, un ENMG et une évaluation vestibulaire, puis adresse le patient en neurologie."},
}

SORTIES = {
 "vagal": [{"q": "Le malaise est-il survenu à l'effort, couché ou sans aucun prodrome ?", "vers": "q_cardiaque", "pourquoi": "Ces circonstances font suspecter une syncope cardiaque."}],
 "orthostatique": [{"q": "L'étourdissement survient-il aussi à l'effort ou avec des palpitations ?", "vers": "q_cardiaque", "pourquoi": "Une cause cardiaque doit alors être exclue."}],
 "multifacto": [{"q": "Le patient prend-il un anticoagulant et s'est-il cogné la tête ?", "vers": "q_hsd", "pourquoi": "Une chute répétée chez l'anticoagulé impose d'exclure un hématome sous-dural."}],
 "vppb": [{"q": "Le patient ne peut-il pas tenir assis, ou le nystagmus est-il vertical et non fatigable ?", "vers": "q_avc", "pourquoi": "Un nystagmus atypique fait suspecter une atteinte du cervelet."}],
 "cerebelleuse": [{"q": "Le patient boit-il ou est-il dénutri, avec confusion ou troubles oculomoteurs ?", "vers": "q_wernicke", "pourquoi": "La thiamine précède tout autre traitement."}],
}
