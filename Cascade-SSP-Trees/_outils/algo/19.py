SSP = (19, "S1.3")
# Algorithme décisionnel du SSP S1.3 (altération de la voix) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une obstruction laryngée", "but": "Le médecin élimine d'abord l'épiglottite, l'œdème laryngé, la paralysie laryngée bilatérale et le traumatisme laryngé, qui ferment la filière aérienne en minutes ou en heures.", "entree": "q_epig"},
 {"id": "E2", "n": "É2", "titre": "Classer la dysphonie", "but": "Le médecin sépare la dysphonie aiguë infectieuse, la dysphonie avec signe d'alarme, la lésion bénigne visible en laryngoscopie et la dysphonie sans lésion.", "entree": "q_aigu"},
 {"id": "E3A", "n": "É3A", "titre": "Dysphonie aiguë infectieuse", "but": "Le médecin distingue le faux-croup de l'enfant et la laryngite virale de l'adulte.", "entree": "q_croup"},
 {"id": "E3B", "n": "É3B", "titre": "Dysphonie avec signe d'alarme", "but": "Le médecin cherche un cancer du larynx, une paralysie récurrentielle ou une papillomatose.", "entree": "q_cancer"},
 {"id": "E3C", "n": "É3C", "titre": "Lésion bénigne ou inflammation chronique", "but": "Le médecin cherche des nodules, un polype, un œdème de Reinke, un granulome ou un reflux.", "entree": "q_nodule"},
 {"id": "E3D", "n": "É3D", "titre": "Dysphonie sans lésion organique", "but": "Le médecin cherche une dystonie laryngée, une presbyphonie ou une dysphonie dysfonctionnelle.", "entree": "q_spasmo"},
]

PASSAGES = {
 "E1>E2": "La filière aérienne est libre : le médecin classe la dysphonie selon sa durée, les signes d'alarme et la laryngoscopie.",
 "E2>E3A": "La dysphonie est récente, dans un contexte infectieux : le médecin distingue le faux-croup et la laryngite virale.",
 "E2>E3B": "Un tabagisme ou un signe d'alarme accompagne la dysphonie : le médecin cherche une tumeur ou une paralysie.",
 "E2>E3C": "La laryngoscopie montre une lésion bénigne ou une inflammation : le médecin précise laquelle.",
 "E2>E3D": "La laryngoscopie ne montre aucune lésion : le médecin cherche un trouble neurologique, lié à l'âge ou fonctionnel.",
 "E3A>E3B": "Ni faux-croup ni laryngite simple : le médecin cherche un signe d'alarme.",
 "E3B>E3C": "Aucune tumeur ni paralysie ne se confirme : le médecin examine les lésions bénignes.",
 "E3C>E3D": "Aucune lésion bénigne ne se confirme : le médecin cherche une cause sans lésion organique.",
}

Q = {
 # É1
 "q_epig": {"e": "E1", "q": "Une fièvre élevée s'accompagne-t-elle d'une odynophagie intense, d'un bavage et d'une voix étouffée ?",
   "pourquoi": "L'épiglotte enflammée peut obstruer la filière de façon brutale ; l'abaisse-langue et la sédation peuvent déclencher l'arrêt.",
   "comment": "Le médecin observe le patient assis sans l'allonger, n'utilise jamais d'abaisse-langue et alerte l'anesthésiste et l'ORL.",
   "oui": "dx:dx11", "non": "q_oedeme", "lo": "épiglottite", "ln": "pas de bavage fébrile"},
 "q_oedeme": {"e": "E1", "q": "La langue, les lèvres ou la gorge gonflent-elles après une exposition ou sous IEC, avec voix modifiée ou dysphagie salivaire ?",
   "pourquoi": "L'œdème laryngé ferme la filière en minutes ; l'adrénaline 0,3 à 0,5 mg IM traite l'anaphylaxie, l'icatibant 30 mg SC le mécanisme bradykinique.",
   "comment": "Le médecin inspecte la bouche sans instrument, écoute la voix et la respiration et demande l'exposition et les médicaments.",
   "oui": "dx:dx13", "non": "q_bilat", "lo": "œdème laryngé", "ln": "pas d'œdème"},
 "q_bilat": {"e": "E1", "q": "Un stridor inspiratoire avec une voix presque normale est-il apparu après une thyroïdectomie, une intubation ou dans une maladie neurologique ?",
   "pourquoi": "Deux cordes vocales paralysées en position paramédiane laissent une glotte étroite qu'une infection peut fermer.",
   "comment": "Le médecin interroge sur la chirurgie cervicale, cherche un hématome et dose le calcium ionisé, puis fait voir les cordes en fibroscopie.",
   "oui": "dx:dx14", "non": "q_trauma", "lo": "paralysie bilatérale", "ln": "pas de stridor"},
 "q_trauma": {"e": "E1", "q": "L'enrouement suit-il une inhalation de fumées, une brûlure de la face ou un choc sur le cou ?",
   "pourquoi": "L'œdème de brûlure progresse pendant les premières heures, et une fracture laryngée peut décompenser brutalement.",
   "comment": "Le médecin cherche des suies dans la bouche, des poils brûlés, un emphysème sous-cutané et une hémoptysie, puis appelle l'anesthésiste.",
   "oui": "dx:dx15", "non": "q_aigu", "lo": "traumatisme laryngé", "ln": "aucun traumatisme"},
 # É2
 "q_aigu": {"e": "E2", "q": "La dysphonie est-elle apparue depuis quelques jours au cours d'une infection respiratoire ?",
   "pourquoi": "Une dysphonie récente et fébrile est le plus souvent virale ; au-delà de deux à trois semaines, elle impose une laryngoscopie.",
   "comment": "Le médecin date le début de la dysphonie et cherche rhume, toux et fièvre.",
   "oui": "q_croup", "non": "q_alarme", "lo": "aiguë infectieuse", "ln": "durable"},
 "q_alarme": {"e": "E2", "q": "Le patient fume-t-il, ou la dysphonie s'accompagne-t-elle d'une voix soufflée, de fausses routes, d'une otalgie, d'une hémoptysie ou d'une adénopathie cervicale ?",
   "pourquoi": "Ces signes orientent vers une tumeur ou une paralysie récurrentielle, qui imposent une nasofibroscopie rapide.",
   "comment": "Le médecin interroge sur le tabac et l'alcool, palpe le cou et demande si les liquides font tousser.",
   "oui": "q_cancer", "non": "q_lesion", "lo": "signe d'alarme", "ln": "aucun signe"},
 "q_lesion": {"e": "E2", "q": "La laryngoscopie montre-t-elle une lésion des cordes vocales ou une inflammation de la région postérieure du larynx ?",
   "pourquoi": "Une lésion visible désigne une cause organique ; un larynx normal oriente vers une cause neurologique ou fonctionnelle.",
   "comment": "Le médecin adresse en ORL pour nasofibroscopie, complétée au besoin par vidéostroboscopie.",
   "oui": "q_nodule", "non": "q_spasmo", "lo": "lésion visible", "ln": "larynx normal"},
 # É3A
 "q_croup": {"e": "E3A", "q": "Un jeune enfant enrhumé a-t-il une toux aboyante, une voix rauque et un stridor, surtout la nuit ?",
   "pourquoi": "L'œdème sous-glottique viral rétrécit la partie la plus étroite des voies aériennes de l'enfant.",
   "comment": "Le médecin écoute la toux et le stridor au repos, observe le tirage et laisse l'enfant dans les bras de ses parents.",
   "oui": "dx:dx12", "non": "q_lva", "lo": "faux-croup", "ln": "pas de toux aboyante"},
 "q_lva": {"e": "E3A", "q": "L'adulte enrhumé a-t-il la voix rauque depuis quelques jours, sans stridor ni dyspnée ?",
   "pourquoi": "La laryngite virale guérit spontanément et ne justifie aucun antibiotique.",
   "comment": "Le médecin vérifie l'absence de stridor, de bavage et de fièvre élevée et prescrit le repos vocal.",
   "oui": "dx:dx1", "non": "q_alarme", "lo": "laryngite virale", "ln": "autre tableau"},
 # É3B
 "q_cancer": {"e": "E3B", "q": "Un fumeur a-t-il une dysphonie permanente depuis plus de trois semaines, avec ou sans otalgie, dysphagie ou adénopathie ?",
   "pourquoi": "Toute dysphonie permanente de plus de trois semaines chez un fumeur impose une nasofibroscopie pour exclure un carcinome du larynx.",
   "comment": "Le médecin palpe les aires ganglionnaires et adresse sans délai en ORL pour nasofibroscopie et biopsie ; un stridor impose d'abord la sécurisation des voies aériennes par désobstruction laser ou trachéotomie.",
   "oui": "dx:dx6", "non": "q_recur", "lo": "cancer suspect", "ln": "pas de facteur"},
 "q_recur": {"e": "E3B", "q": "La voix est-elle soufflée avec des fausses routes aux liquides, après une chirurgie cervicale ou thoracique ou chez un fumeur ?",
   "pourquoi": "Une corde vocale paralysée ne ferme plus la glotte ; une paralysie gauche peut révéler un cancer bronchique.",
   "comment": "Le médecin fait boire un peu d'eau, écoute la voix et demande la laryngoscopie et le scanner de la base du crâne au médiastin.",
   "oui": "dx:dx5", "non": "q_papillo", "lo": "paralysie récurrentielle", "ln": "déglutition normale"},
 "q_papillo": {"e": "E3B", "q": "Un enfant ou un jeune adulte a-t-il une voix de plus en plus rauque, parfois avec une gêne respiratoire ?",
   "pourquoi": "Les papillomes à HPV récidivent sur les cordes vocales et peuvent obstruer la filière.",
   "comment": "Le médecin écoute la respiration à la recherche d'un stridor et adresse en ORL pour laryngoscopie.",
   "oui": "dx:dx10", "non": "q_lesion", "lo": "papillomatose", "ln": "pas d'aggravation"},
 # É3C
 "q_nodule": {"e": "E3C", "q": "La laryngoscopie montre-t-elle des nodules, un polype ou un œdème des cordes vocales chez un grand utilisateur de la voix ou un fumeur ?",
   "pourquoi": "Le forçage vocal et le tabac épaississent le bord libre des cordes, qui ne se ferment plus complètement.",
   "comment": "Le médecin fait réaliser une vidéostroboscopie pour vérifier l'onde muqueuse et la mobilité cordale.",
   "oui": "dx:dx3", "non": "q_granulome", "lo": "lésion bénigne", "ln": "cordes libres"},
 "q_granulome": {"e": "E3C", "q": "Un bourgeon postérieur sur l'aryténoïde apparaît-il après une intubation ou chez un patient qui se racle souvent la gorge ?",
   "pourquoi": "La sonde, le raclement ou le reflux lèsent le périchondre de l'apophyse vocale, qui cicatrise en granulome.",
   "comment": "Le médecin interroge sur une intubation récente, le raclement et le reflux, et fait préciser la localisation en laryngoscopie.",
   "oui": "dx:dx8", "non": "q_rlp", "lo": "granulome", "ln": "pas de bourgeon"},
 "q_rlp": {"e": "E3C", "q": "Un enrouement matinal s'accompagne-t-il de raclement, de globus, de toux chronique et d'une rougeur postérieure du larynx ?",
   "pourquoi": "L'acide et la pepsine qui remontent enflamment la muqueuse laryngée postérieure.",
   "comment": "Le médecin interroge sur les symptômes de reflux et la sensation de boule sans blocage alimentaire.",
   "oui": "dx:dx4", "non": "q_spasmo", "lo": "reflux laryngé", "ln": "pas de reflux"},
 # É3D
 "q_spasmo": {"e": "E3D", "q": "La voix est-elle étranglée ou hachée par à-coups, et s'améliore-t-elle en chantant ou en riant ?",
   "pourquoi": "Une dystonie focale laryngée provoque des spasmes pendant la parole, alors que le chant et le rire utilisent d'autres circuits.",
   "comment": "Le médecin fait lire un texte, chanter et rire, et cherche d'autres signes neurologiques.",
   "oui": "dx:dx9", "non": "q_presby", "lo": "dysphonie spasmodique", "ln": "voix régulière"},
 "q_presby": {"e": "E3D", "q": "Un patient âgé a-t-il une voix faible, voilée et tremblante, avec des cordes vocales arquées mais mobiles ?",
   "pourquoi": "L'atrophie du muscle vocal liée à l'âge empêche la fermeture complète de la glotte.",
   "comment": "Le médecin fait vérifier la mobilité des cordes en laryngoscopie et cherche des signes de Parkinson et une presbyacousie.",
   "oui": "dx:dx7", "non": "q_mtd", "lo": "presbyphonie", "ln": "patient jeune"},
 "q_mtd": {"e": "E3D", "q": "La voix est-elle serrée et fatigable, aggravée en fin de journée chez un grand utilisateur de la voix, avec un larynx normal ?",
   "pourquoi": "Une tension excessive des muscles laryngés altère la voix sans lésion ; la logopédie corrige le geste vocal.",
   "comment": "Le médecin palpe la tension cervicale et interroge sur l'usage vocal professionnel et le stress.",
   "oui": "dx:dx2", "non": "imp:voix", "lo": "dysphonie dysfonctionnelle", "ln": "aucun profil"},
}

IMPASSES = {
 "voix": {"titre": "La dysphonie reste inexpliquée", "texte": "Le médecin adresse en phoniatrie pour vidéostroboscopie et, si le larynx reste normal, demande un avis neurologique."},
}

SORTIES = {
 "dx12": [{"q": "L'enfant bave-t-il, paraît-il toxique, sans toux aboyante ?", "vers": "q_epig", "pourquoi": "Le bavage, l'état toxique et l'absence de toux aboyante orientent immédiatement vers une épiglottite."}],
 "dx1": [{"q": "La dysphonie dure-t-elle plus de deux à trois semaines ?", "vers": "q_alarme", "pourquoi": "La persistance de la dysphonie impose une laryngoscopie ORL, surtout chez un fumeur."}],
 "dx4": [{"q": "Une dysphagie vraie, un amaigrissement ou un tabagisme accompagnent-ils l'enrouement ?", "vers": "q_cancer", "pourquoi": "Ces signes imposent d'éliminer un carcinome pharyngo-laryngé avant d'incriminer le reflux."}],
 "dx2": [{"q": "La dysphonie persiste-t-elle malgré le repos vocal ?", "vers": "q_cancer", "pourquoi": "Une dysphonie permanente non améliorée par le repos vocal exclut une simple fatigue fonctionnelle."}],
 "dx3": [{"q": "La lésion est-elle ulcérée, leucoplasique ou la corde vocale est-elle immobile ?", "vers": "q_cancer", "pourquoi": "Ces aspects constituent des drapeaux rouges de cancer laryngé."}],
}
