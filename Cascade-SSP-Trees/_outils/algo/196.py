SSP = (196, "O3.2")
# Algorithme décisionnel du SSP O3.2 (déficit fonctionnel cognitif, sensoriel ou moteur).
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord l'AVC, le glaucome aigu et la compression médullaire, qui détruisent le cerveau, l'œil ou la moelle en quelques heures.", "entree": "q_avc"},
 {"id": "E2", "n": "É2", "titre": "Classer le déficit selon la fonction atteinte", "but": "Le médecin range le déficit dans la cognition, la vision, l'audition ou la motricité, car chaque fonction ouvre son propre étage.", "entree": "q_cognitif"},
 {"id": "E3A", "n": "É3A", "titre": "Déficit cognitif : aigu, curable ou dégénératif", "but": "Le médecin cherche un delirium et une dépression avant de distinguer les démences.", "entree": "q_delirium"},
 {"id": "E3B", "n": "É3B", "titre": "Déficit visuel : maculaire ou cristallinien", "but": "Le médecin sépare une DMLA humide, qui exige un traitement rapide, d'une cataracte.", "entree": "q_dmla"},
 {"id": "E3C", "n": "É3C", "titre": "Déficit auditif : brusque ou progressif", "but": "Le médecin repère une surdité brusque, qui exige un traitement dans les 72 heures, avant de retenir une presbyacousie.", "entree": "q_brusque"},
 {"id": "E3D", "n": "É3D", "titre": "Déficit moteur ou de la marche", "but": "Le médecin cherche une hydrocéphalie curable, une polyneuropathie ou une arthrose derrière le trouble de la marche.", "entree": "q_hpn"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin range maintenant le déficit selon la fonction atteinte.",
 "E2>E3A": "La cognition baisse : le médecin cherche d'abord une cause aiguë ou dépressive, puis une démence.",
 "E2>E3B": "La vision baisse : le médecin distingue une atteinte de la macula d'une opacité du cristallin.",
 "E2>E3C": "L'audition baisse : le médecin distingue une surdité brusque d'une surdité liée à l'âge.",
 "E2>E3D": "La marche ou la force se dégradent : le médecin cherche une cause centrale, nerveuse ou articulaire.",
}

Q = {
 # É1
 "q_avc": {"e": "E1", "q": "Un déficit est-il apparu brutalement, avec asymétrie du visage, faiblesse d'un bras, trouble de la parole, perte brutale de la vision ou trouble brutal de l'équilibre ?",
   "pourquoi": "Une zone de pénombre ischémique reste récupérable pendant quelques heures ; la thrombolyse et la thrombectomie la sauvent.",
   "comment": "Le médecin applique le score FAST complété par l'équilibre et la vision (BE-FAST), mesure la glycémie capillaire pour écarter une hypoglycémie, note l'heure du début ou de la dernière fois vu normal et alerte le 144.",
   "oui": "dx:avc", "non": "q_glaucome", "lo": "FAST positif", "ln": "début non brutal"},
 "q_glaucome": {"e": "E1", "q": "Un œil devient-il rouge et très douloureux, avec baisse visuelle, halos et pupille en semi-mydriase ?",
   "pourquoi": "Un blocage de l'angle iridocornéen fait monter la pression oculaire et détruit le nerf optique en quelques heures.",
   "comment": "Le médecin examine la pupille, palpe le globe à travers la paupière et adresse en ophtalmologie en urgence après acétazolamide.",
   "oui": "dx:glaucome", "non": "q_compression", "lo": "œil rouge dur", "ln": "œil calme"},
 "q_compression": {"e": "E1", "q": "Une rachialgie s'accompagne-t-elle d'une faiblesse des jambes, d'une rétention urinaire ou d'une anesthésie en selle ?",
   "pourquoi": "Une compression de la moelle ou de la queue de cheval provoque une ischémie ; la paraplégie et l'incontinence deviennent définitives sans décompression rapide.",
   "comment": "Le médecin teste la force et la sensibilité périnéale, mesure le résidu post-mictionnel et demande une IRM en urgence.",
   "oui": "dx:compression", "non": "q_cognitif", "lo": "signes médullaires", "ln": "pas de signe"},
 # É2
 "q_cognitif": {"e": "E2", "q": "Le déficit touche-t-il surtout la mémoire, l'attention ou l'orientation ?",
   "pourquoi": "Un déficit cognitif ouvre un diagnostic différentiel propre, qui va du delirium à la démence.",
   "comment": "Le médecin réalise un test cognitif bref et recueille l'avis d'un proche.",
   "oui": "q_delirium", "non": "q_visuel", "lo": "cognition", "ln": "autre fonction"},
 "q_visuel": {"e": "E2", "q": "Le déficit touche-t-il surtout la vision ?",
   "pourquoi": "Une baisse visuelle relève de l'œil et peut exiger un traitement rapide.",
   "comment": "Le médecin mesure l'acuité visuelle de chaque œil avec correction.",
   "oui": "q_dmla", "non": "q_auditif", "lo": "vision", "ln": "vision intacte"},
 "q_auditif": {"e": "E2", "q": "Le déficit touche-t-il surtout l'audition ?",
   "pourquoi": "Une baisse auditive isole le sujet ; sa vitesse d'installation décide de l'urgence.",
   "comment": "Le médecin teste l'audition au diapason (Weber, Rinne) et examine les conduits auditifs.",
   "oui": "q_brusque", "non": "q_hpn", "lo": "audition", "ln": "motricité"},
 # É3A
 "q_delirium": {"e": "E3A", "q": "Le trouble a-t-il débuté en quelques heures ou quelques jours, avec fluctuations et inattention ?",
   "pourquoi": "Une maladie somatique aiguë ou un médicament perturbent les neurotransmetteurs ; le delirium tue s'il n'est pas reconnu.",
   "comment": "Le médecin applique la CAM, recherche une infection, une rétention, un médicament anticholinergique ou un trouble métabolique.",
   "oui": "dx:delirium", "non": "q_pseudo", "lo": "début aigu", "ln": "début progressif"},
 "q_pseudo": {"e": "E3A", "q": "Le déclin a-t-il débuté en moins de six mois, après un deuil, avec tristesse et plainte mnésique insistante ?",
   "pourquoi": "Une dépression altère l'attention et l'effort mental ; le patient se plaint plus de sa mémoire qu'il n'en perd réellement.",
   "comment": "Le médecin explore l'humeur avec une échelle de dépression gériatrique et observe les réponses « je ne sais pas ».",
   "oui": "dx:pseudo", "non": "q_lewy", "lo": "profil dépressif", "ln": "humeur stable"},
 "q_lewy": {"e": "E3A", "q": "Le patient présente-t-il des fluctuations de vigilance, des hallucinations visuelles détaillées ou un parkinsonisme ?",
   "pourquoi": "Les corps de Lewy touchent le tronc cérébral et le cortex ; les neuroleptiques peuvent provoquer une réaction grave.",
   "comment": "Le médecin interroge les proches sur les hallucinations et les troubles du sommeil paradoxal et cherche une rigidité et une bradykinésie.",
   "oui": "dx:lewy", "non": "q_vasc", "lo": "profil Lewy", "ln": "pas de Lewy"},
 "q_vasc": {"e": "E3A", "q": "Le déclin s'aggrave-t-il par paliers, avec des signes focaux ou des facteurs de risque vasculaire ?",
   "pourquoi": "Des lacunes et des lésions de la substance blanche déconnectent les circuits frontaux ; chaque infarctus ajoute une marche.",
   "comment": "Le médecin cherche des signes neurologiques focaux, relit les facteurs de risque et demande une imagerie cérébrale.",
   "oui": "dx:vasculaire", "non": "q_alz", "lo": "paliers", "ln": "déclin continu"},
 "q_alz": {"e": "E3A", "q": "Le patient oublie-t-il les faits récents de façon progressive, répète-t-il ses questions et se désoriente-t-il ?",
   "pourquoi": "La maladie d'Alzheimer touche d'abord l'hippocampe, siège de la mémoire des faits récents.",
   "comment": "Le médecin teste le rappel différé, dose la TSH et la vitamine B12 et demande une imagerie cérébrale.",
   "oui": "dx:alzheimer", "non": "imp:cognitif", "lo": "oublis récents", "ln": "profil atypique"},
 # É3B
 "q_dmla": {"e": "E3B", "q": "Le patient voit-il les lignes droites déformées ou une tache centrale apparue rapidement ?",
   "pourquoi": "Des néovaisseaux sous la macula fuient et saignent ; les anti-VEGF préservent la vision s'ils débutent tôt.",
   "comment": "Le médecin présente la grille d'Amsler œil par œil et adresse en ophtalmologie en urgence relative.",
   "oui": "dx:dmla", "non": "q_cataracte", "lo": "métamorphopsies", "ln": "pas de déformation"},
 "q_cataracte": {"e": "E3B", "q": "La vision baisse-t-elle progressivement, sans douleur, avec éblouissement et voile ?",
   "pourquoi": "Les protéines du cristallin s'agrègent et diffusent la lumière ; la chirurgie rend la vision.",
   "comment": "Le médecin observe la lueur pupillaire et adresse en ophtalmologie pour examen à la lampe à fente.",
   "oui": "dx:cataracte", "non": "imp:vision", "lo": "voile progressif", "ln": "autre profil"},
 # É3C
 "q_brusque": {"e": "E3C", "q": "Une oreille a-t-elle perdu l'audition brusquement, souvent au réveil, avec acouphène ?",
   "pourquoi": "La cochlée dépend d'une artère terminale ; une corticothérapie précoce améliore la récupération.",
   "comment": "Le médecin vérifie au diapason une surdité de perception, élimine un bouchon et adresse en ORL pour débuter la prednisone dans les 72 heures.",
   "oui": "dx:surdite_brusque", "non": "q_presby", "lo": "surdité brusque", "ln": "installation lente"},
 "q_presby": {"e": "E3C", "q": "La surdité est-elle bilatérale et progressive, avec un patient qui entend sans comprendre, surtout dans le bruit ?",
   "pourquoi": "Les cellules ciliées des fréquences aiguës dégénèrent avec l'âge ; les consonnes disparaissent et la parole devient floue.",
   "comment": "Le médecin demande un audiogramme et propose un appareillage auditif.",
   "oui": "dx:presbyacousie", "non": "imp:audition", "lo": "presbyacousie", "ln": "profil atypique"},
 # É3D
 "q_hpn": {"e": "E3D", "q": "Le patient marche-t-il à petits pas collés au sol, avec une incontinence urinaire et un ralentissement cognitif ?",
   "pourquoi": "Des ventricules dilatés étirent les fibres frontales ; la ponction lombaire évacuatrice peut améliorer la marche.",
   "comment": "Le médecin observe la marche et le demi-tour, demande une imagerie cérébrale et adresse en neurologie pour un test de soustraction.",
   "oui": "dx:hpn", "non": "q_neuro", "lo": "triade HPN", "ln": "marche différente"},
 "q_neuro": {"e": "E3D", "q": "Le patient ressent-il des paresthésies symétriques en chaussettes, avec réflexes achilléens abolis ?",
   "pourquoi": "Le diabète ou une carence en B12 font dégénérer les fibres nerveuses les plus longues, en commençant par les pieds.",
   "comment": "Le médecin teste la sensibilité au monofilament et au diapason, cherche les réflexes et dose glycémie, HbA1c et vitamine B12.",
   "oui": "dx:neuropathie", "non": "q_arthrose", "lo": "neuropathie", "ln": "sensibilité normale"},
 "q_arthrose": {"e": "E3D", "q": "Une douleur de hanche ou de genou s'aggrave-t-elle à la marche et se calme-t-elle au repos ?",
   "pourquoi": "Le cartilage détruit met l'os à nu ; la douleur mécanique limite le périmètre de marche.",
   "comment": "Le médecin mobilise les articulations, cherche une limitation de rotation de hanche et demande des radiographies en charge.",
   "oui": "dx:arthrose", "non": "imp:moteur", "lo": "douleur mécanique", "ln": "pas de douleur"},
}

IMPASSES = {
 "cognitif": {"titre": "Le déclin cognitif reste inclassé", "texte": "Le médecin dose TSH, vitamine B12, calcium et glycémie, revoit les médicaments et adresse le patient en consultation mémoire."},
 "vision": {"titre": "La baisse visuelle reste inexpliquée", "texte": "Le médecin adresse le patient en ophtalmologie pour un fond d'œil et un champ visuel."},
 "audition": {"titre": "La baisse auditive reste atypique", "texte": "Le médecin demande un audiogramme et adresse en ORL ; une asymétrie fait demander une IRM des conduits auditifs."},
 "moteur": {"titre": "Le trouble de la marche reste inexpliqué", "texte": "Le médecin recherche un parkinsonisme, une myopathie ou une cause médicamenteuse et adresse le patient en gériatrie ou en neurologie."},
}

SORTIES = {
 "alzheimer": [{"q": "Le déclin s'accélère-t-il en quelques jours ou fluctue-t-il ?", "vers": "q_delirium", "pourquoi": "Un changement brutal chez un patient dément signe souvent un delirium surajouté."}],
 "presbyacousie": [{"q": "Une oreille a-t-elle perdu l'audition brusquement ?", "vers": "q_brusque", "pourquoi": "Une surdité brusque sur presbyacousie exige le même traitement urgent."}],
 "cataracte": [{"q": "Les lignes droites paraissent-elles déformées ?", "vers": "q_dmla", "pourquoi": "Une cataracte peut masquer une DMLA humide."}],
 "arthrose": [{"q": "Une faiblesse des jambes ou des troubles urinaires apparaissent-ils ?", "vers": "q_compression", "pourquoi": "Une faiblesse neurologique fait rechercher une compression médullaire."}],
 "neuropathie": [{"q": "La faiblesse remonte-t-elle vite ou des troubles sphinctériens apparaissent-ils ?", "vers": "q_compression", "pourquoi": "Une aggravation rapide fait rechercher une compression ou une polyradiculonévrite."}],
}
