SSP = (101, "S7.7")
# Algorithme décisionnel du SSP S7.7 (troubles cognitifs) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord l'encéphalite, l'encéphalopathie métabolique, l'état de mal non convulsif et le delirium, qui menacent la vie ou le cerveau en quelques heures.", "entree": "q_encephalite"},
 {"id": "E2", "n": "É2", "titre": "Classer le trouble cognitif selon sa vitesse et son retentissement", "but": "Le médecin sépare le trouble subaigu, la plainte sans perte d'autonomie et le déclin chronique, puis le déclin amnésique du déclin non amnésique ; il interroge toujours un proche.", "entree": "q_subaigu"},
 {"id": "E3A", "n": "É3A", "titre": "Trouble installé en heures ou en semaines", "but": "Le médecin cherche une encéphalite auto-immune, une neurosyphilis ou un ictus amnésique.", "entree": "q_autoimmune"},
 {"id": "E3B", "n": "É3B", "titre": "Plainte cognitive avec autonomie conservée", "but": "Le médecin cherche une cause curable : médicament, dépression, apnées ou TDAH.", "entree": "q_iatro"},
 {"id": "E3C", "n": "É3C", "titre": "Déclin chronique amnésique", "but": "Le médecin sépare l'atteinte vasculaire de la maladie d'Alzheimer.", "entree": "q_vasc"},
 {"id": "E3D", "n": "É3D", "titre": "Déclin chronique non amnésique", "but": "Le médecin cherche une démence à corps de Lewy ou une dégénérescence fronto-temporale.", "entree": "q_lewy"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe le trouble selon sa vitesse d'installation et son retentissement.",
 "E2>E3A": "Le trouble s'est installé en quelques heures ou semaines : le médecin cherche une cause inflammatoire, infectieuse ou un ictus amnésique.",
 "E2>E3B": "Le patient reste autonome : le médecin cherche une cause curable ou fonctionnelle.",
 "E2>E3C": "Le déclin chronique commence par la mémoire : le médecin sépare cause vasculaire et maladie d'Alzheimer.",
 "E2>E3D": "Le déclin chronique touche d'abord le comportement, la vigilance ou la motricité : le médecin cherche une démence non amnésique.",
}

Q = {
 # É1
 "q_encephalite": {"e": "E1", "q": "La confusion ou le trouble du comportement s'accompagnent-ils de fièvre ?",
   "pourquoi": "Une encéphalite herpétique détruit les lobes temporaux, et l'aciclovir précoce réduit la mortalité.",
   "comment": "Le médecin prend la température, cherche une raideur de nuque, fait une ponction lombaire avec PCR et débute l'aciclovir IV sans attendre.",
   "oui": "dx:encephalite", "non": "q_metab", "lo": "confusion fébrile", "ln": "apyrétique"},
 "q_metab": {"e": "E1", "q": "La glycémie, la natrémie, la calcémie ou l'ammoniémie sont-elles anormales chez un patient confus ou somnolent ?",
   "pourquoi": "Un trouble métabolique aigu perturbe tout le cortex et se corrige vite s'il est reconnu.",
   "comment": "Le médecin mesure la glycémie capillaire puis dose sodium, calcium, urée, ammoniémie et gaz du sang.",
   "oui": "dx:metabolique", "non": "q_emnc", "lo": "bilan anormal", "ln": "bilan normal"},
 "q_emnc": {"e": "E1", "q": "La confusion persiste-t-elle sans cause retrouvée, avec des clignements, des automatismes ou un antécédent d'épilepsie ?",
   "pourquoi": "Un état de mal non convulsif ne se voit qu'à l'EEG et lèse les neurones s'il dure.",
   "comment": "Le médecin observe les paupières et les mains, cherche des myoclonies discrètes et demande un EEG en urgence.",
   "oui": "dx:emnc", "non": "q_delirium", "lo": "suspicion d'état de mal", "ln": "pas de signe"},
 "q_delirium": {"e": "E1", "q": "Le patient présente-t-il une inattention apparue brutalement, qui fluctue au cours de la journée ?",
   "pourquoi": "Le delirium traduit une souffrance cérébrale aiguë, souvent déclenchée par une infection, un médicament ou un globe, et il augmente la mortalité.",
   "comment": "Le médecin applique la Confusion Assessment Method, fait réciter les mois à l'envers et cherche infection, globe, fécalome et nouveaux médicaments.",
   "oui": "dx:delirium", "non": "q_subaigu", "lo": "inattention fluctuante", "ln": "attention stable"},
 # É2
 "q_subaigu": {"e": "E2", "q": "Le trouble cognitif s'est-il installé en quelques heures ou en quelques semaines ?",
   "pourquoi": "Un déclin rapide oriente vers une cause inflammatoire, infectieuse ou transitoire, et non vers une démence dégénérative.",
   "comment": "Le médecin interroge un proche sur la date et la vitesse d'apparition.",
   "oui": "q_autoimmune", "non": "q_autonome", "lo": "subaigu", "ln": "lent"},
 "q_autonome": {"e": "E2", "q": "Le patient gère-t-il encore seul ses finances, ses médicaments et ses déplacements ?",
   "pourquoi": "L'autonomie dans les activités instrumentales sépare le trouble léger ou fonctionnel du trouble neurocognitif majeur.",
   "comment": "Le médecin évalue les activités instrumentales avec un proche et fait un MoCA.",
   "oui": "q_iatro", "non": "q_memoire", "lo": "autonome", "ln": "dépendant"},
 "q_memoire": {"e": "E2", "q": "Le déclin a-t-il commencé par des oublis des faits récents ?",
   "pourquoi": "Une atteinte hippocampique initiale oriente vers Alzheimer ou une cause vasculaire, une atteinte frontale ou visuo-spatiale vers d'autres démences.",
   "comment": "Le médecin fait raconter les premiers signes par un proche et teste le rappel différé.",
   "oui": "q_vasc", "non": "q_lewy", "lo": "début amnésique", "ln": "début non amnésique"},
 # É3A
 "q_autoimmune": {"e": "E3A", "q": "Le déclin en quelques semaines s'accompagne-t-il de crises, de troubles psychiatriques ou de myoclonies ?",
   "pourquoi": "Des anticorps contre les neurones ou un prion détruisent rapidement le cortex et le système limbique.",
   "comment": "Le médecin demande une IRM, un EEG et une ponction lombaire avec anticorps anti-neuronaux et protéine 14-3-3.",
   "oui": "dx:autoimmune", "non": "q_syphilis", "lo": "crises ou myoclonies", "ln": "pas de signe"},
 "q_syphilis": {"e": "E3A", "q": "Le patient a-t-il été exposé à un risque sexuel, avec dysarthrie, délire ou troubles pupillaires ?",
   "pourquoi": "La syphilis et le VIH atteignent le cerveau et se traitent.",
   "comment": "Le médecin demande les sérologies syphilis et VIH et examine les pupilles.",
   "oui": "dx:syphilis", "non": "q_ictus", "lo": "exposition", "ln": "pas d'exposition"},
 "q_ictus": {"e": "E3A", "q": "Le patient pose-t-il sans cesse les mêmes questions depuis quelques heures, sans autre signe neurologique ?",
   "pourquoi": "Une dysfonction transitoire des hippocampes bloque l'enregistrement des souvenirs pendant moins de 24 heures.",
   "comment": "Le médecin vérifie que l'identité est conservée et que l'examen neurologique est normal, puis revoit le patient après la crise.",
   "oui": "dx:ictus", "non": "imp:rapide", "lo": "amnésie pure", "ln": "aucun profil"},
 # É3B
 "q_iatro": {"e": "E3B", "q": "Le patient prend-il un anticholinergique ou un sédatif, ou la TSH ou la vitamine B12 sont-elles anormales ?",
   "pourquoi": "Les médicaments anticholinergiques et sédatifs, l'hypothyroïdie et la carence en B12 ralentissent la pensée de façon réversible.",
   "comment": "Le médecin revoit tous les médicaments et dose TSH, B12, calcium et hémogramme.",
   "oui": "dx:iatrogene", "non": "q_depression", "lo": "cause curable", "ln": "bilan normal"},
 "q_depression": {"e": "E3B", "q": "Le patient se plaint-il beaucoup de sa mémoire, avec tristesse, perte d'intérêt et un rappel qui s'améliore avec un indice ?",
   "pourquoi": "La dépression réduit l'attention et l'effort de récupération, mais l'encodage reste intact.",
   "comment": "Le médecin fait une échelle de dépression et teste le rappel libre puis indicé.",
   "oui": "dx:depression", "non": "q_saos", "lo": "humeur dépressive", "ln": "humeur normale"},
 "q_saos": {"e": "E3B", "q": "Le patient ronfle-t-il, fait-il des pauses respiratoires la nuit ou s'endort-il dans la journée ?",
   "pourquoi": "Les apnées fragmentent le sommeil et privent le cerveau d'oxygène, ce qui altère attention et mémoire.",
   "comment": "Le médecin interroge le conjoint, calcule le score d'Epworth et demande une polygraphie.",
   "oui": "dx:saos", "non": "q_tdah", "lo": "apnées", "ln": "sommeil normal"},
 "q_tdah": {"e": "E3B", "q": "Les troubles de l'attention existent-ils depuis l'enfance ?",
   "pourquoi": "Un TDAH est un trouble du développement, présent avant l'âge adulte, et non un déclin.",
   "comment": "Le médecin recherche des difficultés scolaires anciennes et fait remplir une échelle validée.",
   "oui": "dx:tdah", "non": "imp:chronique", "lo": "depuis l'enfance", "ln": "aucun profil"},
 # É3C
 "q_vasc": {"e": "E3C", "q": "Le déclin évolue-t-il par paliers, chez un patient vasculaire, avec des signes focaux ou des lésions vasculaires à l'imagerie ?",
   "pourquoi": "Des infarctus multiples ou une atteinte de la substance blanche altèrent la vitesse de pensée et les fonctions exécutives.",
   "comment": "Le médecin recherche HTA, diabète, AVC antérieur et signes focaux et demande une IRM cérébrale.",
   "oui": "dx:vasculaire", "non": "q_alz", "lo": "profil vasculaire", "ln": "pas de profil"},
 "q_alz": {"e": "E3C", "q": "Le déclin amnésique progresse-t-il lentement, alors que le patient minimise ses troubles ?",
   "pourquoi": "Les dépôts amyloïdes et tau débutent dans l'hippocampe et altèrent l'encodage et la conscience du trouble.",
   "comment": "Le médecin fait un MoCA, interroge un proche et demande une IRM cérébrale, puis des biomarqueurs en centre de la mémoire.",
   "oui": "dx:alzheimer", "non": "imp:chronique", "lo": "anosognosie", "ln": "aucun profil"},
 # É3D
 "q_lewy": {"e": "E3D", "q": "La cognition fluctue-t-elle avec des hallucinations visuelles et un parkinsonisme ?",
   "pourquoi": "Les corps de Lewy touchent le cortex et les noyaux gris, et ces patients réagissent gravement aux neuroleptiques.",
   "comment": "Le médecin recherche les fluctuations, les hallucinations, un trouble du sommeil paradoxal et un parkinsonisme.",
   "oui": "dx:lewy", "non": "q_dft", "lo": "triade de Lewy", "ln": "pas de triade"},
 "q_dft": {"e": "E3D", "q": "La personnalité a-t-elle changé avec désinhibition, apathie ou perte d'empathie ?",
   "pourquoi": "La dégénérescence des lobes frontaux et temporaux touche d'abord le comportement social.",
   "comment": "Le médecin interroge un proche sur le comportement et demande une IRM cérébrale.",
   "oui": "dx:dft", "non": "imp:chronique", "lo": "changement de personnalité", "ln": "aucun profil"},
}

IMPASSES = {
 "rapide": {"titre": "Le déclin rapide reste inexpliqué", "texte": "Le médecin demande une IRM cérébrale, un EEG et une ponction lombaire et hospitalise le patient en neurologie ; il exclut un hématome sous-dural chez tout patient âgé ou anticoagulé."},
 "chronique": {"titre": "Aucune cause de trouble cognitif ne se confirme", "texte": "Le médecin adresse le patient en centre de la mémoire pour un bilan neuropsychologique et une imagerie."},
}

SORTIES = {
 "depression": [{"q": "Le rappel ne s'améliore-t-il pas avec l'indice, ou les troubles persistent-ils malgré le traitement de la dépression ?", "vers": "q_alz", "pourquoi": "Une dépression peut inaugurer une maladie d'Alzheimer."}],
 "alzheimer": [{"q": "La cognition fluctue-t-elle avec des hallucinations visuelles ?", "vers": "q_lewy", "pourquoi": "Une démence à corps de Lewy contre-indique les neuroleptiques."}],
 "iatrogene": [{"q": "Les troubles persistent-ils après l'arrêt du médicament ou la correction du bilan ?", "vers": "q_memoire", "pourquoi": "Le médecin recherche alors une maladie neurodégénérative."}],
 "ictus": [{"q": "L'épisode dure-t-il plus de 24 heures ou se répète-t-il ?", "vers": "q_emnc", "pourquoi": "Une épilepsie amnésique ou un AVC peuvent imiter un ictus amnésique."}],
 "vasculaire": [{"q": "Le patient s'aggrave-t-il brutalement avec une inattention fluctuante ?", "vers": "q_delirium", "pourquoi": "Un delirium sur démence révèle souvent une infection ou un médicament."}],
}
