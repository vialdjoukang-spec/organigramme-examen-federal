SSP = (197, "O3.3")
# Algorithme décisionnel du SSP O3.3 (malnutrition et sarcopénie).
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord l'hypoglycémie, l'encéphalopathie de Wernicke, le syndrome de renutrition, la rhabdomyolyse et l'insuffisance surrénalienne, qui tuent le sujet dénutri en quelques heures.", "entree": "q_hypo"},
 {"id": "E2", "n": "É2", "titre": "Classer la plainte : muscle, catabolisme, mécanique ou anorexie", "but": "Le médecin décide si le problème touche le muscle, la dépense, la prise alimentaire ou l'appétit, car chaque profil ouvre son propre étage.", "entree": "q_force"},
 {"id": "E3A", "n": "É3A", "titre": "Perte de force musculaire", "but": "Le médecin cherche un médicament ou une obésité avant de retenir une sarcopénie primaire.", "entree": "q_cortico"},
 {"id": "E3B", "n": "É3B", "titre": "Amaigrissement malgré un appétit conservé", "but": "Le médecin cherche un hypermétabolisme ou une malabsorption.", "entree": "q_thyro"},
 {"id": "E3C", "n": "É3C", "titre": "Difficulté mécanique à manger", "but": "Le médecin cherche une inhalation, une dysphagie ou un problème buccal qui limite l'alimentation.", "entree": "q_inhal"},
 {"id": "E3D", "n": "É3D", "titre": "Perte d'appétit et dénutrition", "but": "Le médecin cherche une maladie organique avant de retenir une dénutrition liée à l'âge et à l'isolement.", "entree": "q_cachexie"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe maintenant la plainte selon le muscle, la dépense, la prise alimentaire ou l'appétit.",
 "E2>E3A": "La force baisse alors que le poids tient : le médecin cherche la cause de la perte musculaire.",
 "E2>E3B": "Le patient maigrit alors qu'il mange : le médecin cherche une dépense excessive ou une perte digestive.",
 "E2>E3C": "Le patient a du mal à mâcher ou à avaler : le médecin cherche l'obstacle mécanique.",
 "E2>E3D": "Le patient mange moins et maigrit : le médecin cherche une maladie organique derrière la perte d'appétit.",
 "E3C>E3D": "Aucun obstacle mécanique ne se confirme : le médecin cherche une cause organique de la perte d'appétit.",
 "E3B>E3D": "Ni hypermétabolisme ni malabsorption ne se confirment : le médecin cherche une néoplasie ou une inflammation.",
}

Q = {
 # É1
 "q_hypo": {"e": "E1", "q": "La glycémie capillaire est-elle basse chez un patient dénutri confus, somnolent ou en sueurs ?",
   "pourquoi": "Le dénutri n'a plus de glycogène ni de substrat pour fabriquer du glucose ; le coma hypoglycémique lèse le cerveau de façon définitive.",
   "comment": "Le médecin mesure la glycémie capillaire, injecte la thiamine IV puis le glucose IV, et surveille la glycémie de près.",
   "oui": "dx:hypoglycemie", "non": "q_wernicke", "lo": "hypoglycémie", "ln": "glycémie normale"},
 "q_wernicke": {"e": "E1", "q": "Le patient dénutri ou buveur présente-t-il une confusion, une paralysie du regard ou une ataxie ?",
   "pourquoi": "Un manque de thiamine épuise l'énergie des neurones du thalamus et des corps mamillaires ; la triade complète manque souvent, un seul signe suffit donc, et le glucose sans thiamine aggrave la lésion.",
   "comment": "Le médecin cherche un nystagmus et une ophtalmoplégie, teste la marche et injecte la thiamine IV à forte dose avant tout glucose.",
   "oui": "dx:wernicke", "non": "q_refeeding", "lo": "triade partielle", "ln": "examen normal"},
 "q_refeeding": {"e": "E1", "q": "Le patient renourri depuis quelques jours présente-t-il une tachycardie, des œdèmes, une faiblesse ou une confusion ?",
   "pourquoi": "Le pic d'insuline fait entrer phosphate, potassium et magnésium dans les cellules ; leur chute provoque une défaillance cardiaque et respiratoire.",
   "comment": "Le médecin dose phosphate, potassium et magnésium chaque jour, enregistre un ECG et freine l'apport calorique.",
   "oui": "dx:refeeding", "non": "q_rhabdo", "lo": "renutrition à risque", "ln": "pas de renutrition"},
 "q_rhabdo": {"e": "E1", "q": "Le patient est-il resté au sol plusieurs heures après une chute ?",
   "pourquoi": "La compression prolongée nécrose le muscle, qui libère potassium et myoglobine ; le cœur et le rein sont menacés.",
   "comment": "Le médecin enregistre un ECG, dose CK, potassium et créatinine et regarde la couleur des urines.",
   "oui": "dx:rhabdo", "non": "q_addison", "lo": "station au sol", "ln": "pas de chute longue"},
 "q_addison": {"e": "E1", "q": "L'amaigrissement s'accompagne-t-il d'une hypotension, de vomissements, d'une hyponatrémie ou d'une peau anormalement brune ?",
   "pourquoi": "Un manque de cortisol et d'aldostérone fait perdre le sel et effondre la pression ; une infection peut déclencher une crise mortelle.",
   "comment": "Le médecin mesure la pression couché puis debout, examine les plis et les muqueuses, dose natrémie, kaliémie et cortisol, et injecte l'hydrocortisone IV en cas de choc.",
   "oui": "dx:addison", "non": "q_force", "lo": "profil surrénalien", "ln": "pas de signe"},
 # É2
 "q_force": {"e": "E2", "q": "La plainte principale est-elle une perte de force musculaire, avec un poids à peu près conservé ?",
   "pourquoi": "Une sarcopénie peut exister sans amaigrissement ; elle relève d'un bilan musculaire propre.",
   "comment": "Le médecin mesure la force de préhension au dynamomètre et chronomètre le lever de chaise répété.",
   "oui": "q_cortico", "non": "q_appetit", "lo": "force basse", "ln": "poids qui baisse"},
 "q_appetit": {"e": "E2", "q": "Le patient maigrit-il alors qu'il mange autant qu'avant ?",
   "pourquoi": "Un amaigrissement malgré des apports conservés traduit une dépense excessive ou une perte digestive.",
   "comment": "Le médecin fait raconter les repas d'une journée et compare le poids actuel au poids habituel.",
   "oui": "q_thyro", "non": "q_mecanique", "lo": "appétit conservé", "ln": "apports réduits"},
 "q_mecanique": {"e": "E2", "q": "Le patient a-t-il du mal à mâcher ou à avaler ?",
   "pourquoi": "Un obstacle mécanique réduit les apports même quand l'appétit reste bon.",
   "comment": "Le médecin interroge sur la mastication, la toux pendant les repas et la durée des repas, puis inspecte la bouche.",
   "oui": "q_inhal", "non": "q_cachexie", "lo": "obstacle", "ln": "appétit réduit"},
 # É3A
 "q_cortico": {"e": "E3A", "q": "Le patient prend-il des corticoïdes depuis longtemps, avec une faiblesse proximale indolore ?",
   "pourquoi": "Les glucocorticoïdes bloquent la synthèse des protéines musculaires et activent leur destruction, surtout aux cuisses.",
   "comment": "Le médecin relit le traitement, teste la force des cuisses et dose les CK, qui restent normales.",
   "oui": "dx:cortisonique", "non": "q_obese", "lo": "corticothérapie", "ln": "pas de corticoïdes"},
 "q_obese": {"e": "E3A", "q": "Le patient obèse a-t-il une faiblesse, des chutes répétées ou du mal à se relever du sol ?",
   "pourquoi": "La graisse infiltre le muscle et entretient une inflammation qui le détruit ; l'obésité masque la perte musculaire.",
   "comment": "Le médecin mesure l'IMC, la force de préhension et la vitesse de marche, et recherche les chutes.",
   "oui": "dx:obesite_sarco", "non": "q_sarco", "lo": "obèse et faible", "ln": "poids normal"},
 "q_sarco": {"e": "E3A", "q": "La force et la masse musculaires baissent-elles sans autre cause trouvée au bilan ?",
   "pourquoi": "Le vieillissement réduit la réponse anabolique aux protéines et la masse des fibres rapides ; ce diagnostic se pose après exclusion.",
   "comment": "Le médecin écarte une hyperthyroïdie, une carence en vitamine D et une myosite, puis confirme la baisse de force et de performance physique.",
   "oui": "dx:sarcopenie", "non": "imp:muscle", "lo": "sarcopénie", "ln": "cause suspecte"},
 # É3B
 "q_thyro": {"e": "E3B", "q": "Le patient âgé présente-t-il une apathie, une tachycardie ou une fibrillation auriculaire récente ?",
   "pourquoi": "Un excès d'hormones thyroïdiennes accélère le catabolisme ; chez le sujet âgé, l'agitation manque et l'apathie domine.",
   "comment": "Le médecin prend le pouls, enregistre un ECG et dose la TSH et la T4 libre.",
   "oui": "dx:hyperthyroidie", "non": "q_malabs", "lo": "hypermétabolisme", "ln": "pouls normal"},
 "q_malabs": {"e": "E3B", "q": "Le patient a-t-il des selles graisseuses, abondantes ou une diarrhée chronique ?",
   "pourquoi": "Une atrophie villositaire ou une insuffisance pancréatique empêchent l'absorption des nutriments malgré les repas.",
   "comment": "Le médecin fait décrire les selles, dose l'élastase fécale, les anticorps anti-transglutaminase et les vitamines, et exclut un cancer colorectal devant un saignement.",
   "oui": "dx:malabsorption", "non": "q_cachexie", "lo": "malabsorption", "ln": "selles normales"},
 # É3C
 "q_inhal": {"e": "E3C", "q": "Le patient qui avale mal présente-t-il une fièvre, une toux grasse ou une dyspnée ?",
   "pourquoi": "Les aliments et la flore buccale passent dans les bronches déclives ; la pneumopathie peut évoluer vers le choc septique.",
   "comment": "Le médecin ausculte les bases, mesure la saturation et demande une radiographie du thorax.",
   "oui": "dx:inhalation", "non": "q_dysph", "lo": "infection", "ln": "pas de fièvre"},
 "q_dysph": {"e": "E3C", "q": "Le patient tousse-t-il pendant les repas ou garde-t-il une voix mouillée après avoir bu ?",
   "pourquoi": "Une coordination défaillante des nerfs crâniens laisse passer les aliments dans le larynx.",
   "comment": "Le médecin fait boire une petite quantité d'eau, observe la toux et la voix, puis adresse en logopédie pour un bilan de déglutition.",
   "oui": "dx:dysphagie", "non": "q_bouche", "lo": "fausses routes", "ln": "déglutition sûre"},
 "q_bouche": {"e": "E3C", "q": "Le patient a-t-il une prothèse instable, des dents douloureuses ou une bouche sèche sous médicament anticholinergique ?",
   "pourquoi": "Une mastication faible ou une salive rare empêchent de manger viande et fibres.",
   "comment": "Le médecin inspecte la bouche et la prothèse, relit les médicaments anticholinergiques et adresse au dentiste.",
   "oui": "dx:buccal", "non": "q_cachexie", "lo": "bouche en cause", "ln": "bouche saine"},
 # É3D
 "q_cachexie": {"e": "E3D", "q": "La perte de poids involontaire s'accompagne-t-elle de fièvre, de sueurs, d'une CRP élevée ou d'un signe d'alarme digestif ?",
   "pourquoi": "Les cytokines d'un cancer ou d'une inflammation chronique détruisent le muscle et coupent l'appétit.",
   "comment": "Le médecin examine les aires ganglionnaires et l'abdomen, dose CRP, hémogramme et albumine et demande les dépistages adaptés.",
   "oui": "dx:cachexie", "non": "q_primaire", "lo": "signe organique", "ln": "bilan normal"},
 "q_primaire": {"e": "E3D", "q": "Le patient vit-il seul, avec des difficultés financières, un deuil ou une perte d'autonomie pour faire les courses ?",
   "pourquoi": "L'isolement et l'anorexie du vieillissement réduisent les apports ; ce diagnostic se retient seulement après un bilan organique normal.",
   "comment": "Le médecin explore la situation sociale, l'humeur et l'autonomie, puis organise une aide aux repas.",
   "oui": "dx:primaire", "non": "imp:anorexie", "lo": "isolement", "ln": "cause non trouvée"},
}

IMPASSES = {
 "muscle": {"titre": "La faiblesse musculaire reste inexpliquée", "texte": "Le médecin dose CK, TSH et vitamine D et adresse le patient en neurologie pour exclure une myosite ou une myopathie."},
 "anorexie": {"titre": "La dénutrition reste inexpliquée", "texte": "Le médecin recherche une dépression, une démence ou un médicament anorexigène, répète le bilan organique et suit le poids chaque mois."},
}

SORTIES = {
 "primaire": [{"q": "Le poids continue-t-il de baisser malgré l'aide aux repas ?", "vers": "q_cachexie", "pourquoi": "Un échec de la renutrition fait rechercher une néoplasie ou une inflammation."}],
 "sarcopenie": [{"q": "Les CK sont-elles élevées ou des myalgies apparaissent-elles ?", "vers": "imp:muscle", "pourquoi": "Des CK élevées orientent vers une myosite ou une rhabdomyolyse."}],
 "buccal": [{"q": "Une ulcération de la bouche persiste-t-elle plus de deux semaines ?", "vers": "q_cachexie", "pourquoi": "Une ulcération persistante fait exclure un carcinome buccal."}],
 "dysphagie": [{"q": "Une fièvre ou une toux grasse apparaissent-elles ?", "vers": "q_inhal", "pourquoi": "Une dysphagie expose à la pneumopathie d'inhalation."}],
}
