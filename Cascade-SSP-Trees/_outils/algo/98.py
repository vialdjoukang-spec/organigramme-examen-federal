SSP = (98, "S7.4")
# Algorithme décisionnel du SSP S7.4 (troubles de la parole ou du langage) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin sécurise d'abord les voies aériennes, mesure la glycémie, active le code AVC devant un trouble brutal, puis écarte l'encéphalite herpétique et la crise myasthénique.", "entree": "q_epiglotte"},
 {"id": "E2", "n": "É2", "titre": "Classer le trouble de la communication", "but": "Le médecin isole l'enfant, sépare l'aphasie (trouble du langage) des troubles de la parole et de la voix, puis date l'aphasie.", "entree": "q_enfant"},
 {"id": "E3A", "n": "É3A", "titre": "Aphasie récente ou épisodique", "but": "Le médecin cherche une tumeur puis une aura migraineuse.", "entree": "q_tumeur"},
 {"id": "E3B", "n": "É3B", "titre": "Aphasie ancienne ou lentement progressive", "but": "Le médecin sépare la séquelle d'AVC de l'aphasie primaire progressive.", "entree": "q_sequelle"},
 {"id": "E3C", "n": "É3C", "titre": "Trouble de la parole ou de la voix", "but": "Le médecin sépare la dysphonie laryngée, la dysarthrie neurologique et l'aphonie fonctionnelle.", "entree": "q_dysphonie"},
 {"id": "E3D", "n": "É3D", "titre": "Trouble du langage de l'enfant", "but": "Le médecin sépare le retard de langage du bégaiement.", "entree": "q_retard"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe le trouble de la communication.",
 "E2>E3A": "L'aphasie est récente ou épisodique : le médecin cherche une tumeur ou une aura.",
 "E2>E3B": "L'aphasie est ancienne ou évolue sur des années : le médecin cherche une séquelle ou une dégénérescence.",
 "E2>E3C": "Le langage est intact mais la parole ou la voix sont altérées : le médecin cherche une cause laryngée, neurologique ou fonctionnelle.",
 "E2>E3D": "Le patient est un enfant : le médecin évalue l'acquisition du langage et la fluence.",
}

Q = {
 # É1
 "q_epiglotte": {"e": "E1", "q": "La voix est-elle étouffée, avec bavage, difficulté à avaler et position assise penchée en avant ?",
   "pourquoi": "Un œdème de l'épiglotte ou du larynx peut fermer les voies aériennes en quelques minutes.",
   "comment": "Le médecin laisse le patient assis, n'examine pas la gorge à l'abaisse-langue et organise la sécurisation des voies aériennes au bloc.",
   "oui": "dx:epiglottite", "non": "q_hypogly", "lo": "obstruction haute", "ln": "voies libres"},
 "q_hypogly": {"e": "E1", "q": "La glycémie capillaire est-elle basse ?",
   "pourquoi": "Une hypoglycémie imite un AVC et se corrige en quelques minutes.",
   "comment": "Le médecin mesure la glycémie capillaire avant toute autre démarche, donne du glucose si elle est basse et hospitalise le patient sous sulfamide, car l'hypoglycémie récidive.",
   "oui": "dx:hypogly", "non": "q_brutal", "lo": "glycémie basse", "ln": "glycémie normale"},
 "q_brutal": {"e": "E1", "q": "L'aphasie ou la dysarthrie sont-elles apparues brutalement, en quelques secondes ?",
   "pourquoi": "Une occlusion artérielle donne un déficit d'emblée maximal, et chaque minute de retard détruit des neurones.",
   "comment": "Le médecin note l'heure du dernier moment vu normal, calcule le score NIHSS et appelle le 144.",
   "oui": "q_persiste", "non": "q_encephalite", "lo": "début brutal", "ln": "début progressif"},
 "q_persiste": {"e": "E1", "q": "Le trouble persiste-t-il au moment de l'examen ?",
   "pourquoi": "Un déficit persistant relève de la thrombolyse ou de la thrombectomie, un déficit régressif d'un bilan vasculaire urgent.",
   "comment": "Le médecin réexamine le langage et la parole et transmet l'heure de début à la filière AVC.",
   "oui": "dx:avc", "non": "dx:ait", "lo": "persistant", "ln": "régressif"},
 "q_encephalite": {"e": "E1", "q": "L'aphasie s'est-elle installée en quelques jours avec de la fièvre, une confusion ou une crise ?",
   "pourquoi": "Le virus herpès détruit le lobe temporal, et l'aciclovir précoce réduit la mortalité et les séquelles.",
   "comment": "Le médecin prend la température, fait une ponction lombaire avec PCR HSV et débute l'aciclovir IV sans attendre.",
   "oui": "dx:encephalite", "non": "q_myasth", "lo": "aphasie fébrile", "ln": "pas de fièvre"},
 "q_myasth": {"e": "E1", "q": "La voix est-elle nasonnée et s'épuise-t-elle, avec trouble de déglutition ou essoufflement couché ?",
   "pourquoi": "La crise myasthénique touche les muscles bulbaires et respiratoires et peut imposer la ventilation.",
   "comment": "Le médecin fait compter à voix haute, mesure la capacité vitale et teste la déglutition d'eau.",
   "oui": "dx:myasthenie", "non": "q_enfant", "lo": "atteinte bulbaire", "ln": "pas d'épuisement"},
 # É2
 "q_enfant": {"e": "E2", "q": "Le patient est-il un enfant en cours d'acquisition du langage ?",
   "pourquoi": "Chez l'enfant, le trouble relève le plus souvent d'un retard de développement ou de la fluence, et l'audition doit être vérifiée.",
   "comment": "Le médecin note l'âge et les étapes du langage dans le carnet de santé.",
   "oui": "q_retard", "non": "q_aphasie", "lo": "enfant", "ln": "adulte"},
 "q_aphasie": {"e": "E2", "q": "Le patient cherche-t-il ses mots, emploie-t-il des mots erronés ou comprend-il mal ce qu'on lui dit ?",
   "pourquoi": "Une aphasie traduit une atteinte des aires du langage, alors qu'une dysarthrie ou une dysphonie touchent l'exécution.",
   "comment": "Le médecin fait nommer des objets, répéter une phrase et exécuter un ordre simple.",
   "oui": "q_recent", "non": "q_dysphonie", "lo": "aphasie", "ln": "langage intact"},
 "q_recent": {"e": "E2", "q": "L'aphasie est-elle apparue en quelques semaines ou survient-elle par épisodes ?",
   "pourquoi": "Une aphasie récente oriente vers une lésion qui grossit ou un phénomène transitoire, une aphasie ancienne vers une séquelle ou une dégénérescence.",
   "comment": "Le médecin interroge un proche sur la date de début et l'évolution.",
   "oui": "q_tumeur", "non": "q_sequelle", "lo": "récente", "ln": "ancienne"},
 # É3A
 "q_tumeur": {"e": "E3A", "q": "Le manque du mot progresse-t-il sur quelques semaines, avec céphalées, crises ou changement de comportement ?",
   "pourquoi": "Une tumeur cérébrale comprime progressivement les aires du langage.",
   "comment": "Le médecin cherche un œdème papillaire et un déficit associé et demande une IRM cérébrale.",
   "oui": "dx:tumeur", "non": "q_aura", "lo": "progression", "ln": "épisodes"},
 "q_aura": {"e": "E3A", "q": "La dysphasie s'installe-t-elle progressivement en 5 à 20 minutes, puis cède-t-elle avant une céphalée ?",
   "pourquoi": "La dépression corticale envahissante progresse lentement sur le cortex, ce qui distingue l'aura de l'AIT brutal.",
   "comment": "Le médecin fait décrire la marche des symptômes, recherche des auras visuelles et une histoire de migraine.",
   "oui": "dx:aura", "non": "imp:aphasie", "lo": "aura", "ln": "aucun profil"},
 # É3B
 "q_sequelle": {"e": "E3B", "q": "L'aphasie est-elle apparue après un AVC connu et reste-t-elle stable ?",
   "pourquoi": "Une lésion vasculaire ancienne laisse une aphasie fixe que la rééducation peut améliorer.",
   "comment": "Le médecin consulte les imageries antérieures et adresse le patient en logopédie.",
   "oui": "dx:sequelle", "non": "q_app", "lo": "post-AVC", "ln": "pas d'AVC"},
 "q_app": {"e": "E3B", "q": "Le trouble du langage s'aggrave-t-il lentement sur des années, alors que l'autonomie reste conservée ?",
   "pourquoi": "Une dégénérescence focale atteint d'abord le réseau du langage avant les autres fonctions.",
   "comment": "Le médecin fait un bilan neuropsychologique et demande une IRM cérébrale.",
   "oui": "dx:app", "non": "imp:aphasie", "lo": "aphasie progressive", "ln": "aucun profil"},
 # É3C
 "q_dysphonie": {"e": "E3C", "q": "Une voix rauque persiste-t-elle depuis plus de trois semaines ?",
   "pourquoi": "Un cancer du larynx se révèle souvent par une dysphonie persistante.",
   "comment": "Le médecin recherche tabac, alcool, chirurgie thyroïdienne ou thoracique récente et adresse le patient en ORL pour une laryngoscopie.",
   "oui": "dx:dysphonie", "non": "q_dysarth", "lo": "dysphonie persistante", "ln": "pas de dysphonie"},
 "q_dysarth": {"e": "E3C", "q": "L'articulation est-elle lente, faible, nasonnée ou imprécise, avec d'autres signes neurologiques ?",
   "pourquoi": "Une dysarthrie traduit une atteinte de la commande motrice : noyaux gris, jonction neuromusculaire ou motoneurone.",
   "comment": "Le médecin fait répéter « pa-ta-ka », observe la langue au repos et recherche fasciculations, bradykinésie et fatigabilité.",
   "oui": "dx:dysarthrie", "non": "q_aphonie", "lo": "dysarthrie", "ln": "articulation normale"},
 "q_aphonie": {"e": "E3C", "q": "L'aphonie est-elle apparue brutalement dans un contexte de stress, alors que la toux reste sonore ?",
   "pourquoi": "Une toux sonore prouve que les cordes vocales se ferment, ce qui oriente vers une aphonie fonctionnelle.",
   "comment": "Le médecin fait tousser le patient et l'adresse en ORL et en logopédie.",
   "oui": "dx:fonctionnel", "non": "imp:parole", "lo": "toux sonore", "ln": "aucun profil"},
 # É3D
 "q_retard": {"e": "E3D", "q": "L'enfant dit-il peu de mots à 2 ans, ou sa parole reste-t-elle incompréhensible à 3 ans ?",
   "pourquoi": "Un retard de langage peut révéler une surdité, un trouble du spectre autistique ou un trouble développemental.",
   "comment": "Le médecin demande un audiogramme, observe l'interaction sociale et adresse l'enfant en logopédie.",
   "oui": "dx:retard", "non": "q_begai", "lo": "retard", "ln": "langage acquis"},
 "q_begai": {"e": "E3D", "q": "L'enfant répète-t-il des syllabes ou se bloque-t-il au début des mots depuis plusieurs mois ?",
   "pourquoi": "Un bégaiement qui persiste au-delà de la phase développementale nécessite une prise en charge précoce.",
   "comment": "Le médecin note la durée, la gêne de l'enfant et l'histoire familiale et adresse en logopédie.",
   "oui": "dx:begaiement", "non": "imp:parole", "lo": "bégaiement", "ln": "aucun profil"},
}

IMPASSES = {
 "aphasie": {"titre": "L'aphasie reste inexpliquée", "texte": "Le médecin demande une IRM cérébrale et un EEG et adresse le patient en neurologie."},
 "parole": {"titre": "Le trouble de la parole reste inexpliqué", "texte": "Le médecin demande un examen ORL avec laryngoscopie et un audiogramme, puis un avis neurologique."},
}

SORTIES = {
 "aura": [{"q": "S'agit-il d'un premier épisode, ou le trouble dure-t-il plus d'une heure ?", "vers": "q_brutal", "pourquoi": "Le médecin exclut un AIT ou un AVC avant de conclure à une aura."}],
 "fonctionnel": [{"q": "Le patient a-t-il aussi du mal à avaler ou à respirer ?", "vers": "q_myasth", "pourquoi": "Une atteinte bulbaire impose d'exclure une myasthénie."}],
 "dysarthrie": [{"q": "La dysarthrie est-elle apparue brutalement ?", "vers": "q_brutal", "pourquoi": "Un début brutal relève de la filière AVC."}],
 "sequelle": [{"q": "L'aphasie s'aggrave-t-elle depuis quelques semaines ?", "vers": "q_tumeur", "pourquoi": "Une aggravation impose une nouvelle imagerie."}],
 "retard": [{"q": "L'enfant réagit-il mal aux bruits ou à son prénom ?", "vers": "imp:parole", "pourquoi": "Une surdité doit être exclue par un audiogramme."}],
}
