SSP = (109, "S8.5")
# Algorithme décisionnel du SSP S8.5 (noyade et submersion) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin vérifie d'abord le pouls, la respiration, la moelle, l'accident de plongée et le choc, car ces situations tuent en quelques minutes.", "entree": "q_pouls"},
 {"id": "E2", "n": "É2", "titre": "Classer la victime selon l'atteinte dominante", "but": "Le médecin range la victime selon le cerveau, le poumon ou la cause de la submersion, car chaque atteinte ouvre son étage.", "entree": "q_coma"},
 {"id": "E3A", "n": "É3A", "titre": "Atteinte respiratoire aiguë : grade de l'œdème", "but": "Le médecin gradue l'atteinte pulmonaire, car le grade décide de la ventilation et du lieu de soins.", "entree": "q_sdra"},
 {"id": "E3B", "n": "É3B", "titre": "Cause de la submersion : pourquoi la victime a coulé", "but": "Le médecin recherche l'événement qui a fait couler la victime, car il peut récidiver et tuer hors de l'eau.", "entree": "q_qtlong"},
 {"id": "E3C", "n": "É3C", "titre": "Cerveau et température", "but": "Le médecin distingue un coma anoxique d'une hypothermie qui ralentit la conscience.", "entree": "q_encephalo"},
 {"id": "E3D", "n": "É3D", "titre": "Submersion brève : surveillance et complications retardées", "but": "Le médecin repère l'infection qui apparaît après coup, puis classe la submersion bénigne.", "entree": "q_retard"},
]

PASSAGES = {
 "E1>E2": "La victime respire, a un pouls et ne montre ni lésion médullaire ni accident de plongée : le médecin cherche l'atteinte dominante.",
 "E2>E3A": "Des signes respiratoires dominent : le médecin gradue l'œdème pulmonaire.",
 "E2>E3B": "La victime a perdu connaissance sans lutter : le médecin cherche la cause qui l'a fait couler.",
 "E2>E3C": "La conscience ou la température restent anormales : le médecin distingue l'anoxie cérébrale de l'hypothermie.",
 "E2>E3D": "La submersion est brève et sans signe grave : le médecin recherche une complication retardée.",
}

Q = {
 # É1
 "q_pouls": {"e": "E1", "q": "La victime est-elle inconsciente et sans pouls central ?",
   "pourquoi": "L'arrêt de la noyade est d'abord hypoxique : sans oxygène, le cœur s'arrête, et la réanimation commence par l'apport d'air.",
   "comment": "Le médecin palpe le pouls carotidien pendant dix secondes, appelle le 144 et débute la RCP par cinq insufflations.",
   "oui": "dx:acr", "non": "q_respire", "lo": "arrêt cardiaque", "ln": "pouls présent"},
 "q_respire": {"e": "E1", "q": "La victime a-t-elle un pouls mais ne respire-t-elle pas ?",
   "pourquoi": "Une apnée avec pouls conservé précède de peu l'arrêt cardiaque, et la ventilation seule peut l'éviter.",
   "comment": "Le médecin libère les voies aériennes, observe le thorax et ventile au masque avec oxygène.",
   "oui": "dx:apnee", "non": "q_plongeon", "lo": "apnée", "ln": "respire"},
 "q_plongeon": {"e": "E1", "q": "Une faiblesse des membres, une hypotension ou une bradycardie suit-elle un plongeon en eau peu profonde ?",
   "pourquoi": "Le choc de la tête contre le fond fracture le rachis cervical, et la lésion médullaire provoque un choc neurogène.",
   "comment": "Le médecin sort la victime de l'eau en bloc, immobilise le rachis et teste la force des quatre membres.",
   "oui": "dx:cervical", "non": "q_plongee", "lo": "lésion médullaire", "ln": "pas de plongeon"},
 "q_plongee": {"e": "E1", "q": "Un signe neurologique ou thoracique apparaît-il dans les minutes qui suivent une remontée de plongée en bouteille ?",
   "pourquoi": "L'air comprimé qui se dilate à la remontée déchire les alvéoles et envoie des bulles dans les artères du cerveau.",
   "comment": "Le médecin interroge sur le profil de plongée, donne de l'oxygène pur et organise le transfert vers un caisson hyperbare.",
   "oui": "dx:plongee", "non": "q_choc", "lo": "accident de plongée", "ln": "pas de plongée"},
 "q_choc": {"e": "E1", "q": "La victime crache-t-elle une spume rosée abondante, avec des crépitants diffus et une hypotension ?",
   "pourquoi": "L'eau inhalée détruit le surfactant et inonde les alvéoles, et l'hypoxie sévère s'accompagne d'un choc.",
   "comment": "Le médecin ausculte, mesure la saturation et la pression, donne de l'oxygène à haut débit et prépare une ventilation avec PEEP.",
   "oui": "dx:oapgrave", "non": "q_coma", "lo": "grade 4", "ln": "pas de choc"},
 # É2
 "q_coma": {"e": "E2", "q": "La victime reste-t-elle inconsciente, confuse ou froide après la sortie de l'eau ?",
   "pourquoi": "Une conscience altérée traduit l'anoxie cérébrale ou l'hypothermie, qui changent la réanimation.",
   "comment": "Le médecin évalue le score de Glasgow et mesure la température centrale.",
   "oui": "q_encephalo", "non": "q_poumon", "lo": "conscience altérée", "ln": "consciente"},
 "q_poumon": {"e": "E2", "q": "La victime tousse-t-elle, présente-t-elle des crépitants ou une saturation basse ?",
   "pourquoi": "L'eau inhalée lèse les alvéoles, et l'intensité de l'atteinte fixe le grade de la noyade.",
   "comment": "Le médecin ausculte les deux champs, mesure la saturation et la fréquence respiratoire.",
   "oui": "q_sdra", "non": "q_cause", "lo": "atteinte respiratoire", "ln": "poumons libres"},
 "q_cause": {"e": "E2", "q": "La victime a-t-elle perdu connaissance dans l'eau sans lutter ni appeler ?",
   "pourquoi": "Un malaise silencieux dans l'eau révèle une cause médicale de la submersion, qui doit être trouvée.",
   "comment": "Le médecin interroge les témoins sur le début de l'accident et sur ce que faisait la victime.",
   "oui": "q_qtlong", "non": "q_retard", "lo": "malaise silencieux", "ln": "accident simple"},
 # É3A
 "q_sdra": {"e": "E3A", "q": "L'hypoxémie persiste-t-elle sous ventilation avec PEEP, avec des opacités bilatérales à la radiographie ?",
   "pourquoi": "La perte du surfactant et l'inflammation alvéolaire créent un SDRA, qui exige une ventilation protectrice.",
   "comment": "Le médecin mesure les gaz du sang sous PEEP et demande une radiographie du thorax.",
   "oui": "dx:sdra", "non": "q_oapmodere", "lo": "SDRA", "ln": "oxygénation correcte"},
 "q_oapmodere": {"e": "E3A", "q": "La victime présente-t-elle une toux spumeuse et des crépitants diffus, avec une pression normale ?",
   "pourquoi": "L'œdème pulmonaire sans choc correspond au grade 3 et demande une oxygénation sous surveillance.",
   "comment": "Le médecin ausculte, mesure la pression et la saturation et hospitalise la victime sous oxygène.",
   "oui": "dx:oapmodere", "non": "imp:poumon", "lo": "grade 3", "ln": "aucun profil"},
 # É3B
 "q_qtlong": {"e": "E3B", "q": "Un bon nageur a-t-il coulé brusquement sans lutte, ou a-t-il des syncopes à l'effort ou une mort subite dans sa famille ?",
   "pourquoi": "L'eau froide et la nage déclenchent une arythmie chez un porteur de QT long, qui coule sans se débattre.",
   "comment": "Le médecin enregistre un ECG et mesure le QT corrigé, puis interroge sur la famille.",
   "oui": "dx:qtlong", "non": "q_comitiale", "lo": "arythmie suspecte", "ln": "pas d'arythmie"},
 "q_comitiale": {"e": "E3B", "q": "La victime présente-t-elle une morsure latérale de la langue ou une confusion prolongée ?",
   "pourquoi": "Une crise épileptique dans l'eau fait perdre le contrôle des voies aériennes, et la confusion post-critique dure.",
   "comment": "Le médecin inspecte la langue, recherche une épilepsie connue et demande un avis neurologique.",
   "oui": "dx:comitiale", "non": "q_blackout", "lo": "crise comitiale", "ln": "pas de crise"},
 "q_blackout": {"e": "E3B", "q": "La perte de connaissance est-elle survenue pendant une apnée volontaire précédée d'une hyperventilation ?",
   "pourquoi": "L'hyperventilation abaisse le CO2 et retarde l'envie de respirer, si bien que l'oxygène s'épuise avant l'alarme.",
   "comment": "Le médecin interroge sur l'apnée, sa durée et les respirations rapides qui l'ont précédée.",
   "oui": "dx:blackout", "non": "q_hydrocution", "lo": "syncope d'apnée", "ln": "pas d'apnée"},
 "q_hydrocution": {"e": "E3B", "q": "La perte de connaissance est-elle survenue à l'entrée dans l'eau froide, après le soleil, un repas ou de l'alcool ?",
   "pourquoi": "Le contraste thermique brutal déclenche un réflexe vagal et une syncope dès l'immersion.",
   "comment": "Le médecin interroge sur la température de l'eau, l'exposition au soleil, le repas et l'alcool.",
   "oui": "dx:hydrocution", "non": "imp:cause", "lo": "hydrocution", "ln": "aucune cause"},
 # É3C
 "q_encephalo": {"e": "E3C", "q": "La victime reste-t-elle dans le coma après une submersion prolongée, alors que l'oxygénation est restaurée ?",
   "pourquoi": "L'anoxie prolongée tue les neurones, et le cerveau gonfle dans les heures qui suivent.",
   "comment": "Le médecin évalue le Glasgow et les pupilles, maintient une oxygénation et une température contrôlées et diffère le pronostic.",
   "oui": "dx:encephalo", "non": "q_hypothermie", "lo": "coma anoxique", "ln": "conscience revient"},
 "q_hypothermie": {"e": "E3C", "q": "La victime est-elle froide, frissonnante ou confuse après l'immersion ?",
   "pourquoi": "L'eau refroidit le corps bien plus vite que l'air, et un cœur froid fait une arythmie à la moindre manipulation brusque.",
   "comment": "Le médecin mesure la température centrale, classe l'hypothermie selon les stades suisses, manipule la victime à l'horizontale et la réchauffe.",
   "oui": "dx:hypothermie", "non": "imp:cerveau", "lo": "hypothermie", "ln": "aucun profil"},
 # É3D
 "q_retard": {"e": "E3D", "q": "Une fièvre et une toux sont-elles apparues un à trois jours après la submersion ?",
   "pourquoi": "L'eau inhalée apporte des germes et des particules qui infectent le poumon après un intervalle libre.",
   "comment": "Le médecin ausculte, prend la température et demande une radiographie du thorax et une CRP.",
   "oui": "dx:pneumopathie", "non": "q_benigne", "lo": "infection retardée", "ln": "pas de fièvre"},
 "q_benigne": {"e": "E3D", "q": "La submersion a-t-elle été brève, avec une toux immédiate et sans perte de connaissance ?",
   "pourquoi": "Sans inhalation importante, le poumon reste sain, mais un œdème peut encore apparaître dans les heures suivantes.",
   "comment": "Le médecin ausculte, mesure la saturation et surveille la victime quelques heures.",
   "oui": "dx:benigne", "non": "imp:breve", "lo": "grades 1 et 2", "ln": "aucun profil"},
}

IMPASSES = {
 "poumon": {"titre": "Aucun grade ne se confirme", "texte": "Le médecin garde la victime sous oxygène et surveillance, répète la saturation et l'auscultation et demande une radiographie du thorax."},
 "cause": {"titre": "Aucune cause de submersion ne se confirme", "texte": "Le médecin enregistre un ECG, dose la glycémie et l'alcoolémie et recherche une intoxication ou un traumatisme."},
 "cerveau": {"titre": "La conscience reste altérée sans cause claire", "texte": "Le médecin dose la glycémie, recherche une intoxication et demande un scanner cérébral."},
 "breve": {"titre": "Le profil de la submersion reste flou", "texte": "Le médecin surveille la victime plusieurs heures avec saturation et auscultation répétées avant tout retour à domicile."},
}

SORTIES = {
 "benigne": [{"q": "Une toux, une dyspnée ou une baisse de saturation apparaissent-elles pendant la surveillance ?", "vers": "q_poumon", "pourquoi": "Un œdème pulmonaire peut apparaître après quelques heures : le médecin regrade la victime."}],
 "hydrocution": [{"q": "La victime a-t-elle déjà fait une syncope à l'effort ?", "vers": "q_qtlong", "pourquoi": "Une syncope à l'effort fait rechercher une arythmie héréditaire."}],
 "blackout": [{"q": "La syncope est-elle survenue sans hyperventilation préalable ?", "vers": "q_qtlong", "pourquoi": "Sans hyperventilation, une arythmie doit être écartée."}],
 "hypothermie": [{"q": "Le pouls central devient-il imperceptible ?", "vers": "q_pouls", "pourquoi": "Un cœur froid fait une fibrillation ventriculaire, et la réanimation se poursuit jusqu'au réchauffement."}],
}
