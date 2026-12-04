SSP = (125, "S9.9")
# Algorithme décisionnel du SSP S9.9 (altération de l'état mental, confusion, delirium) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin mesure glycémie, constantes et saturation, puis élimine les cinq causes qui tuent ou détruisent le cerveau en quelques heures.", "entree": "q_gly"},
 {"id": "E2", "n": "É2", "titre": "Chercher la cause curable du delirium", "but": "Le médecin applique PINCHME dans l'ordre de fréquence : infection et rétention, puis médicament ou sevrage, puis défaillance d'organe ou trouble ionique.", "entree": "q_inf"},
 {"id": "E3A", "n": "É3A", "titre": "Infection ou rétention", "but": "Le médecin cherche le foyer infectieux ou l'obstacle qui agite la personne âgée.", "entree": "q_infect"},
 {"id": "E3B", "n": "É3B", "titre": "Défaillance d'organe ou trouble ionique", "but": "Le médecin cherche l'organe qui n'épure plus ou l'ion qui dérive.", "entree": "q_hypercap"},
 {"id": "E3C", "n": "É3C", "titre": "Médicament ou sevrage", "but": "Le médecin distingue l'excès d'un médicament confusiogène du manque d'alcool ou de benzodiazépine.", "entree": "q_sevrage"},
 {"id": "E3D", "n": "É3D", "titre": "Trouble cognitif atypique ou ancien", "but": "Le médecin cherche une encéphalopathie rare, un ictus amnésique ou une démence qui décompense.", "entree": "q_myoclonies"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin cherche maintenant la cause curable du delirium.",
 "E2>E3A": "Un foyer infectieux ou un inconfort se dessine : le médecin cherche l'infection ou la rétention.",
 "E2>E3C": "Un médicament ou une substance a changé : le médecin cherche un excès ou un sevrage.",
 "E2>E3B": "Le terrain expose à une défaillance d'organe ou à un trouble ionique : le médecin cherche laquelle.",
 "E2>E3D": "Aucune cause PINCHME ne se dessine : le médecin cherche une cause cognitive atypique.",
 "E3A>E2": "Ni infection ni rétention ne se confirment : le médecin revient au moyeu.",
 "E3C>E2": "Aucun médicament ni sevrage ne se confirme : le médecin revient au moyeu.",
 "E3B>E3D": "Aucune défaillance ni trouble ionique ne se confirment : le médecin cherche une cause cognitive atypique.",
}

Q = {
 # É1
 "q_gly": {"e": "E1", "q": "La glycémie capillaire est-elle basse ?",
   "pourquoi": "La neuroglycopénie provoque confusion, agressivité ou déficit focal et détruit les neurones si elle dure.",
   "comment": "Le médecin mesure la glycémie capillaire chez tout patient confus et administre le glucose immédiatement, avec la thiamine chez l'alcoolique.",
   "oui": "dx:hypogly", "non": "q_focal", "lo": "glycémie basse", "ln": "glycémie normale"},
 "q_focal": {"e": "E1", "q": "Un déficit focal brutal accompagne-t-il la confusion : hémiparésie, aphasie, asymétrie faciale ou trouble du champ visuel ?",
   "pourquoi": "Un AVC ischémique ou hémorragique peut se présenter par une confusion ; chaque minute compte pour la reperfusion.",
   "comment": "Le médecin réalise un examen neurologique ciblé, date le début des symptômes et alerte le 144 pour l'imagerie.",
   "oui": "dx:avc", "non": "q_men", "lo": "déficit focal", "ln": "pas de déficit"},
 "q_men": {"e": "E1", "q": "La confusion est-elle fébrile, avec céphalée, raideur de nuque, purpura ou crise convulsive ?",
   "pourquoi": "Une méningite bactérienne ou une encéphalite herpétique tue ou laisse des séquelles si le traitement attend l'imagerie.",
   "comment": "Le médecin cherche la raideur de nuque et un purpura, prélève des hémocultures et débute antibiotiques et aciclovir sans délai.",
   "oui": "dx:meningite", "non": "q_chute", "lo": "fièvre méningée", "ln": "pas de signe méningé"},
 "q_chute": {"e": "E1", "q": "Le patient a-t-il chuté ou heurté sa tête ces derniers jours, sous anticoagulant ou avec un alcoolisme chronique ?",
   "pourquoi": "Sous anticoagulant, un hématome intracrânien grossit lentement et se révèle par une confusion.",
   "comment": "Le médecin recherche une plaie du cuir chevelu, relit le traitement et demande un scanner cérébral et l'antagonisation.",
   "oui": "dx:hematome", "non": "q_tox", "lo": "chute sous anticoagulant", "ln": "pas de chute"},
 "q_tox": {"e": "E1", "q": "Le patient présente-t-il un myosis avec respiration lente, ou une mydriase avec QRS élargi ?",
   "pourquoi": "Un toxidrome opioïde ou tricyclique menace la respiration ou le rythme et appelle un antidote ou un traitement spécifique.",
   "comment": "Le médecin examine les pupilles, compte la respiration, enregistre un ECG et recherche les boîtes vides.",
   "oui": "dx:intox", "non": "q_inf", "lo": "toxidrome", "ln": "pas de toxidrome"},
 # É2
 "q_inf": {"e": "E2", "q": "Le patient présente-t-il de la fièvre, une toux, des brûlures urinaires, une plaie ou une agitation avec douleur abdominale basse ?",
   "pourquoi": "Chez la personne âgée, l'infection et l'inconfort viscéral causent la plus grande part des delirium.",
   "comment": "Le médecin prend la température, ausculte, inspecte la peau, palpe l'hypogastre et demande sédiment urinaire et CRP.",
   "oui": "q_infect", "non": "q_meds", "lo": "foyer ou inconfort", "ln": "aucun"},
 "q_meds": {"e": "E2", "q": "Un médicament ou une substance a-t-il été introduit, augmenté ou arrêté brusquement ces derniers jours, y compris l'alcool ?",
   "pourquoi": "La iatrogénie et le sevrage forment la deuxième grande cause de delirium et se corrigent à la source.",
   "comment": "Le médecin compare la liste des médicaments actuelle à la précédente et interroge l'entourage sur l'alcool et les somnifères.",
   "oui": "q_sevrage", "non": "q_organ", "lo": "changement", "ln": "aucun changement"},
 "q_organ": {"e": "E2", "q": "Le patient a-t-il une BPCO, une cirrhose, une insuffisance rénale, un thiazide ou des signes de déshydratation ?",
   "pourquoi": "Une défaillance d'organe ou un trouble ionique intoxique le cerveau quand l'épuration ou l'équilibre se rompt.",
   "comment": "Le médecin relit les antécédents, cherche un astérixis et un pli cutané, puis demande ionogramme, calcémie, fonction rénale et hépatique.",
   "oui": "q_hypercap", "non": "q_myoclonies", "lo": "terrain à risque", "ln": "aucun terrain"},
 # É3A
 "q_infect": {"e": "E3A", "q": "Un foyer infectieux se confirme-t-il : pneumonie, infection urinaire ou cutanée ?",
   "pourquoi": "L'infection libère des cytokines qui perturbent la neurotransmission chez un cerveau âgé fragile.",
   "comment": "Le médecin ausculte, examine la peau et les points de pression, et demande radiographie, sédiment et hémocultures.",
   "oui": "dx:infection", "non": "q_globe", "lo": "foyer trouvé", "ln": "aucun foyer"},
 "q_globe": {"e": "E3A", "q": "Un globe vésical ou un fécalome se palpe-t-il ?",
   "pourquoi": "La distension douloureuse de la vessie ou du rectum agite la personne âgée qui ne sait pas l'exprimer.",
   "comment": "Le médecin palpe l'hypogastre, mesure le résidu par échographie vésicale et réalise un toucher rectal.",
   "oui": "dx:retention", "non": "q_meds", "lo": "globe ou fécalome", "ln": "rien"},
 # É3C
 "q_sevrage": {"e": "E3C", "q": "Le patient tremble-t-il et transpire-t-il entre le premier et le troisième jour d'une hospitalisation ou d'un arrêt d'alcool ou de benzodiazépine ?",
   "pourquoi": "L'arrêt brutal d'un dépresseur libère une hyperactivité adrénergique qui évolue vers le delirium tremens.",
   "comment": "Le médecin interroge sur la consommation, cote le sevrage, administre la thiamine et traite par benzodiazépine selon le score.",
   "oui": "dx:sevrage", "non": "q_iatro", "lo": "signes de sevrage", "ln": "pas de sevrage"},
 "q_iatro": {"e": "E3C", "q": "La confusion a-t-elle suivi l'introduction d'un anticholinergique, d'une benzodiazépine ou d'un opiacé ?",
   "pourquoi": "Ces médicaments dépriment l'acétylcholine ou la vigilance, et le cerveau âgé y réagit par un delirium.",
   "comment": "Le médecin relie la date du médicament au début de la confusion et déprescrit selon les critères STOPP.",
   "oui": "dx:iatrogene", "non": "q_organ", "lo": "médicament en cause", "ln": "aucun médicament"},
 # É3B
 "q_hypercap": {"e": "E3B", "q": "Le patient BPCO est-il somnolent avec un astérixis ou des céphalées matinales ?",
   "pourquoi": "Le CO2 retenu dilate les vaisseaux cérébraux et déprime la vigilance ; trop d'oxygène l'aggrave.",
   "comment": "Le médecin demande une gazométrie artérielle et titre l'oxygène vers une saturation cible modérée.",
   "oui": "dx:hypercapnie", "non": "q_hepat", "lo": "BPCO somnolent", "ln": "pas de BPCO"},
 "q_hepat": {"e": "E3B", "q": "Le patient cirrhotique ou insuffisant rénal présente-t-il un astérixis ?",
   "pourquoi": "L'ammoniaque ou les toxines urémiques que le foie ou le rein n'épurent plus intoxiquent le cerveau.",
   "comment": "Le médecin cherche le flapping bras tendus et demande ammoniémie, urée et créatinine, puis recherche le facteur déclenchant.",
   "oui": "dx:hepatique", "non": "q_ions", "lo": "astérixis", "ln": "pas d'astérixis"},
 "q_ions": {"e": "E3B", "q": "Le patient sous thiazide ou déshydraté présente-t-il un sodium bas ou un calcium élevé ?",
   "pourquoi": "Une hyponatrémie fait gonfler les neurones et une hypercalcémie déprime leur excitabilité.",
   "comment": "Le médecin demande ionogramme et calcémie corrigée et évalue l'état d'hydratation.",
   "oui": "dx:metabolique", "non": "q_myoclonies", "lo": "ion anormal", "ln": "ions normaux"},
 # É3D
 "q_myoclonies": {"e": "E3D", "q": "Le déclin cognitif progresse-t-il sur des semaines avec des myoclonies, malgré un bilan infectieux négatif ?",
   "pourquoi": "Une encéphalopathie auto-immune ou prionique progresse en quelques semaines et laisse des secousses musculaires.",
   "comment": "Le médecin cherche les myoclonies, demande IRM, EEG, ponction lombaire et anticorps antithyroïdiens.",
   "oui": "dx:sreat", "non": "q_aget", "lo": "subaigu avec myoclonies", "ln": "pas de myoclonie"},
 "q_aget": {"e": "E3D", "q": "Le patient pose-t-il sans cesse les mêmes questions, sans retenir les réponses, en gardant son identité et sans autre déficit ?",
   "pourquoi": "Une amnésie antérograde pure et brutale signe l'ictus amnésique, qui régresse en moins de 24 heures.",
   "comment": "Le médecin vérifie que le patient connaît son nom, que l'examen neurologique reste normal, et surveille la régression.",
   "oui": "dx:aget", "non": "q_demence", "lo": "amnésie pure", "ln": "autre tableau"},
 "q_demence": {"e": "E3D", "q": "Le patient connu pour une démence s'agite-t-il surtout en fin de journée ?",
   "pourquoi": "Le cerveau dément perd ses repères quand la lumière baisse, ce qui donne le syndrome crépusculaire.",
   "comment": "Le médecin interroge les soignants sur l'horaire des troubles, rétablit les repères et n'accepte ce diagnostic qu'après exclusion d'une cause somatique.",
   "oui": "dx:demence", "non": "imp:delirium", "lo": "agitation vespérale", "ln": "pas de démence"},
}

IMPASSES = {
 "delirium": {"titre": "Aucune cause du delirium ne se confirme", "texte": "Le médecin applique les mesures non pharmacologiques, reprend PINCHME chaque jour, demande une imagerie cérébrale et un EEG, et n'utilise la sédation qu'en dernier recours."},
}

SORTIES = {
 "demence": [{"q": "L'attention fluctue-t-elle davantage que d'habitude depuis quelques jours ?", "vers": "q_inf", "pourquoi": "Un delirium sur démence a toujours une cause somatique à chercher."}],
 "aget": [{"q": "Un déficit focal apparaît-il, ou l'amnésie dure-t-elle plus de 24 heures ?", "vers": "q_focal", "pourquoi": "Un AVC ou une crise épileptique doit alors être recherché."}],
 "infection": [{"q": "Le patient présente-t-il une raideur de nuque, un purpura ou une crise convulsive ?", "vers": "q_men", "pourquoi": "Une méningite ou une encéphalite impose le traitement immédiat."}],
 "sevrage": [{"q": "Le patient a-t-il chuté ou présente-t-il une plaie du cuir chevelu ?", "vers": "q_chute", "pourquoi": "Un hématome intracrânien accompagne souvent l'alcoolisme."}],
 "iatrogene": [{"q": "Le patient présente-t-il un myosis avec respiration lente ?", "vers": "q_tox", "pourquoi": "Un surdosage en opiacé impose la naloxone."}],
}
