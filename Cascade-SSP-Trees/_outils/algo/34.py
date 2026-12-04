SSP = (34, "S1.18")
# Algorithme décisionnel du SSP S1.18 (ronflement) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin protège d'abord les voies aériennes, car un bruit respiratoire aigu peut annoncer une asphyxie.", "entree": "q_stertor"},
 {"id": "E2", "n": "É2", "titre": "Classer le ronflement", "but": "Le médecin cherche un signe focal, puis des apnées, puis un obstacle anatomique, car chacun ouvre son propre étage.", "entree": "q_focal"},
 {"id": "E3A", "n": "É3A", "titre": "Signe focal ORL ou endocrinien", "but": "Le médecin cherche une tumeur, une acromégalie ou une hypothyroïdie qui rétrécissent le pharynx.", "entree": "q_tumeur"},
 {"id": "E3B", "n": "É3B", "titre": "Ronflement avec apnées ou somnolence", "but": "Le médecin mesure le risque routier, l'hypoventilation et la sévérité des apnées.", "entree": "q_volant"},
 {"id": "E3C", "n": "É3C", "titre": "Obstacle anatomique", "but": "Le médecin cherche une obstruction nasale ou une mandibule reculée qui rétrécissent les voies aériennes.", "entree": "q_nez"},
 {"id": "E3D", "n": "É3D", "titre": "Ronflement simple", "but": "Le médecin cherche un facteur favorisant avant de retenir un ronflement primaire bénin.", "entree": "q_iatro"},
]

PASSAGES = {
 "E1>E2": "Les voies aériennes sont sûres : le médecin classe maintenant le ronflement.",
 "E2>E3A": "Un signe focal accompagne le ronflement : le médecin cherche une cause ORL ou endocrinienne.",
 "E2>E3B": "Le ronflement s'accompagne d'apnées ou de somnolence : le médecin mesure le risque et la sévérité.",
 "E2>E3C": "Un obstacle anatomique se dessine : le médecin précise s'il est nasal ou mandibulaire.",
 "E2>E3D": "Le ronflement est isolé : le médecin cherche un facteur favorisant.",
 "E3A>E3B": "Aucune cause focale ne se confirme : le médecin recherche des apnées.",
 "E3C>E3D": "Aucun obstacle ne se confirme : le médecin cherche un facteur favorisant.",
}

Q = {
 # É1
 "q_stertor": {"e": "E1", "q": "Le patient qui ronfle est-il inconscient ou impossible à réveiller ?",
   "pourquoi": "Chez le patient comateux, la langue tombe en arrière et obstrue le pharynx : le ronflement signale une asphyxie en cours.",
   "comment": "Le médecin vérifie le pouls carotidien en moins de 10 secondes pour ne pas confondre le stertor avec le gasping d'un arrêt cardiaque, calcule le score de Glasgow, réalise une subluxation de la mandibule, pose une canule, mesure la glycémie capillaire et intube si le GCS est ≤ 8 ; il appelle le 144 hors de l'hôpital.",
   "oui": "dx:stertor", "non": "q_hemat", "lo": "coma", "ln": "conscient"},
 "q_hemat": {"e": "E1", "q": "Le patient gêné pour respirer a-t-il le cou gonflé et tendu après une chirurgie cervicale récente, ou du sang et des caillots dans la bouche après une amygdalectomie ?",
   "pourquoi": "Un hématome sous la cicatrice comprime la trachée en quelques minutes ; après une amygdalectomie, les caillots obstruent l'oropharynx et le sang s'inhale.",
   "comment": "Le médecin retire le pansement, palpe la tension du cou et inspecte l'oropharynx. Devant un hématome cervical avec stridor, tirage, agitation ou étouffement, il rouvre immédiatement la cicatrice au lit sans attendre la désaturation. Après une amygdalectomie, il n'y a pas de plaie cervicale : il maintient le patient assis penché en avant ou en PLS pour cracher le sang, remplit, donne l'acide tranexamique IV et le conduit au bloc.",
   "oui": "dx:hemat", "non": "q_stridor", "lo": "hématome ou saignement", "ln": "cou souple, bouche propre"},
 "q_stridor": {"e": "E1", "q": "Le patient présente-t-il un bruit inspiratoire aigu avec tirage, voix étouffée ou hypersalivation ?",
   "pourquoi": "Un stridor signe un rétrécissement du larynx ou de la trachée, qui peut se fermer brutalement.",
   "comment": "Le médecin installe le patient assis, donne de l'oxygène, n'examine pas la gorge à l'abaisse-langue et appelle l'équipe des voies aériennes.",
   "oui": "dx:stridor", "non": "q_hypercap", "lo": "stridor", "ln": "pas de stridor"},
 "q_hypercap": {"e": "E1", "q": "Le patient obèse ou bronchitique est-il somnolent ou confus, avec un pH inférieur à 7,35 et une PaCO2 élevée ?",
   "pourquoi": "L'hypoventilation accumule le CO2, qui acidifie le sang et endort le patient jusqu'au coma.",
   "comment": "Le médecin évalue la vigilance, mesure la saturation et réalise un gaz du sang artériel.",
   "oui": "dx:hypercap", "non": "q_focal", "lo": "acidose hypercapnique", "ln": "gaz normal"},
 # É2
 "q_focal": {"e": "E2", "q": "Le patient présente-t-il une dysphonie, une dysphagie, une otalgie, une adénopathie ou une modification du visage ?",
   "pourquoi": "Un signe focal oriente vers une lésion qui rétrécit le pharynx et impose l'endoscopie avant tout enregistrement du sommeil.",
   "comment": "Le médecin interroge sur la voix et la déglutition, examine la bouche, le cou et les traits du visage.",
   "oui": "q_tumeur", "non": "q_apnee", "lo": "signe focal", "ln": "aucun signe"},
 "q_apnee": {"e": "E2", "q": "Le conjoint rapporte-t-il des pauses respiratoires, ou le patient se plaint-il de somnolence dans la journée ?",
   "pourquoi": "Des apnées ou une somnolence transforment un ronflement en trouble respiratoire du sommeil.",
   "comment": "Le médecin interroge le conjoint et calcule les scores d'Epworth et STOP-Bang.",
   "oui": "q_volant", "non": "q_obstacle", "lo": "apnées", "ln": "pas d'apnée"},
 "q_obstacle": {"e": "E2", "q": "Le patient respire-t-il mal par le nez, ou sa mandibule paraît-elle reculée ?",
   "pourquoi": "Un obstacle nasal ou une mandibule reculée rétrécissent les voies aériennes et entretiennent le ronflement.",
   "comment": "Le médecin teste la perméabilité de chaque narine et observe le profil du visage.",
   "oui": "q_nez", "non": "q_iatro", "lo": "obstacle", "ln": "voies libres"},
 # É3A
 "q_tumeur": {"e": "E3A", "q": "Un signe ORL persiste-t-il d'un seul côté, comme une dysphonie, une otalgie, une adénopathie ou un saignement ?",
   "pourquoi": "Une tumeur pharyngolaryngée donne des signes unilatéraux et persistants ; l'endoscopie précède toute polysomnographie.",
   "comment": "Le médecin demande si le ronflement est apparu récemment chez un dormeur jusque-là silencieux, palpe le cou, examine l'oropharynx et adresse en ORL pour une nasofibroscopie.",
   "oui": "dx:tumeur", "non": "q_acro", "lo": "signe unilatéral", "ln": "signe absent"},
 "q_acro": {"e": "E3A", "q": "Les traits du visage, la taille des mains ou la pointure ont-ils changé au fil des années ?",
   "pourquoi": "L'excès d'hormone de croissance épaissit la langue et les tissus du pharynx.",
   "comment": "Le médecin compare des photographies anciennes, examine la langue et les mains et dose l'IGF-1.",
   "oui": "dx:acro", "non": "q_hypothy", "lo": "dysmorphie", "ln": "aspect stable"},
 "q_hypothy": {"e": "E3A", "q": "Le patient est-il frileux, a-t-il pris du poids et sa voix s'est-elle épaissie ?",
   "pourquoi": "L'hypothyroïdie infiltre les tissus du pharynx et de la langue et favorise les apnées.",
   "comment": "Le médecin cherche une peau sèche et une bradycardie et dose la TSH et la T4 libre.",
   "oui": "dx:hypothy", "non": "q_volant", "lo": "signes thyroïdiens", "ln": "pas de signe"},
 # É3B
 "q_volant": {"e": "E3B", "q": "Le patient s'est-il déjà endormi ou a-t-il failli s'endormir au volant ?",
   "pourquoi": "La somnolence des apnées multiplie le risque d'accident de la route ; elle impose un arrêt de conduite.",
   "comment": "Le médecin interroge sur les accidents et les quasi-accidents, remet une consigne écrite d'arrêt de conduite, cherche des pauses ou un bloc nocturnes au Holter et accélère le bilan.",
   "oui": "dx:volant", "non": "q_soh", "lo": "endormissement au volant", "ln": "conduite sûre"},
 "q_soh": {"e": "E3B", "q": "Le patient a-t-il un IMC d'au moins 30 kg/m² avec une PaCO2 diurne supérieure à 45 mmHg, sans BPCO ?",
   "pourquoi": "Le syndrome obésité-hypoventilation associe une hypoventilation de jour aux apnées de nuit et aggrave le pronostic.",
   "comment": "Le médecin calcule l'IMC, mesure les bicarbonates et réalise un gaz du sang artériel, puis une spirométrie.",
   "oui": "dx:soh", "non": "q_enfant", "lo": "hypoventilation", "ln": "PaCO2 normale"},
 "q_enfant": {"e": "E3B", "q": "Le patient est-il un enfant avec de grosses amygdales ou des végétations ?",
   "pourquoi": "Chez l'enfant, l'hypertrophie adéno-amygdalienne cause la plupart des apnées et retentit sur la croissance et le comportement.",
   "comment": "Le médecin examine les amygdales, interroge sur la respiration buccale, l'énurésie et l'attention, et demande une polysomnographie.",
   "oui": "dx:enfant", "non": "q_saos", "lo": "enfant", "ln": "adulte"},
 "q_saos": {"e": "E3B", "q": "L'enregistrement du sommeil montre-t-il un IAH d'au moins 5 par heure avec symptômes, ou d'au moins 15 par heure ?",
   "pourquoi": "Ces seuils d'index d'apnées-hypopnées définissent le SAOS de l'adulte.",
   "comment": "Le médecin prescrit une polygraphie ventilatoire, ou une polysomnographie en cas de doute.",
   "oui": "dx:saos", "non": "imp:apnee", "lo": "IAH au seuil", "ln": "IAH sous le seuil"},
 # É3C
 "q_nez": {"e": "E3C", "q": "L'obstruction nasale est-elle chronique et objective à l'examen ?",
   "pourquoi": "Une déviation septale, des polypes ou une rhinite chronique obligent à respirer par la bouche et aggravent le ronflement.",
   "comment": "Le médecin examine les fosses nasales au spéculum et teste le flux de chaque narine.",
   "oui": "dx:nez", "non": "q_retro", "lo": "obstruction nasale", "ln": "nez perméable"},
 "q_retro": {"e": "E3C", "q": "La mandibule est-elle reculée par rapport au maxillaire ?",
   "pourquoi": "Une rétrognathie fait basculer la langue en arrière en décubitus dorsal.",
   "comment": "Le médecin observe le profil et l'articulé dentaire et demande au patient d'avancer la mâchoire.",
   "oui": "dx:retro", "non": "q_iatro", "lo": "rétrognathie", "ln": "mandibule normale"},
 # É3D
 "q_iatro": {"e": "E3D", "q": "Le patient prend-il le soir de l'alcool, une benzodiazépine ou un opioïde ?",
   "pourquoi": "Ces produits relâchent les muscles dilatateurs du pharynx et aggravent le ronflement.",
   "comment": "Le médecin interroge sur la consommation du soir et relit la liste des médicaments.",
   "oui": "dx:iatro", "non": "q_primaire", "lo": "dépresseur du soir", "ln": "aucun"},
 "q_primaire": {"e": "E3D", "q": "Le score d'Epworth est-il inférieur à 10, sans apnée rapportée ?",
   "pourquoi": "Un ronflement sans somnolence ni apnée reste bénin et relève d'abord des mesures hygiéno-diététiques et positionnelles.",
   "comment": "Le médecin calcule le score d'Epworth et conseille la perte de poids et le sommeil sur le côté.",
   "oui": "dx:primaire", "non": "imp:ronfle", "lo": "bénin", "ln": "somnolence"},
}

IMPASSES = {
 "apnee": {"titre": "Les apnées ne se confirment pas", "texte": "Le médecin demande une polysomnographie complète en laboratoire, car la polygraphie sous-estime parfois les événements."},
 "ronfle": {"titre": "Aucun profil ne se confirme", "texte": "Le médecin demande une polygraphie et adresse le patient en ORL pour un examen endoscopique."},
}

SORTIES = {
 "primaire": [{"q": "Le conjoint observe-t-il des pauses, ou la somnolence augmente-t-elle ?", "vers": "q_volant", "pourquoi": "Un ronflement qui s'accompagne d'apnées n'est plus simple."}],
 "nez": [{"q": "L'obstruction est-elle unilatérale avec saignement ?", "vers": "q_tumeur", "pourquoi": "Une obstruction unilatérale qui saigne impose d'écarter une tumeur."}],
 "iatro": [{"q": "Les apnées persistent-elles après l'arrêt du produit ?", "vers": "q_saos", "pourquoi": "Le médecin mesure alors l'IAH."}],
 "retro": [{"q": "Le conjoint rapporte-t-il des apnées ?", "vers": "q_saos", "pourquoi": "Une rétrognathie favorise le SAOS, qui se mesure."}],
}
