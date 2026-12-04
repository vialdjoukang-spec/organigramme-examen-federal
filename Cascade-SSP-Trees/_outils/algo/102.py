SSP = (102, "S7.8")
# Algorithme décisionnel du SSP S7.8 (parésie, paralysie) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord l'AVC, la compression médullaire, le Guillain-Barré et le botulisme, qui détruisent le cerveau, la moelle ou la respiration en quelques heures.", "entree": "q_avc"},
 {"id": "E2", "n": "É2", "titre": "Situer le déficit moteur", "but": "Le médecin sépare la faiblesse diffuse, le déficit central, le déficit périphérique aigu et le déficit radiculaire ou tronculaire lent.", "entree": "q_diffus"},
 {"id": "E3A", "n": "É3A", "titre": "Faiblesse diffuse, fluctuante ou progressive", "but": "Le médecin cherche une atteinte de la jonction neuromusculaire, un trouble du potassium ou une maladie du motoneurone.", "entree": "q_myasth"},
 {"id": "E3B", "n": "É3B", "titre": "Déficit central non brutal", "but": "Le médecin cherche une poussée de SEP, une séquelle d'AVC ou un déficit fonctionnel.", "entree": "q_sep"},
 {"id": "E3C", "n": "É3C", "titre": "Déficit périphérique aigu d'un territoire", "but": "Le médecin reconnaît la paralysie faciale périphérique et la paralysie radiale compressive.", "entree": "q_bell"},
 {"id": "E3D", "n": "É3D", "titre": "Déficit radiculaire ou tronculaire", "but": "Le médecin repère le déficit radiculaire sévère qui impose l'IRM, puis la compression nerveuse chronique.", "entree": "q_radiculo"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin situe le déficit moteur.",
 "E2>E3A": "La faiblesse est diffuse, fluctuante ou progressive : le médecin cherche une cause neuromusculaire ou métabolique.",
 "E2>E3B": "Le déficit est central sans début brutal : le médecin cherche une SEP, une séquelle ou un trouble fonctionnel.",
 "E2>E3C": "Un seul territoire périphérique est atteint depuis peu : le médecin reconnaît la paralysie faciale ou radiale.",
 "E2>E3D": "Le déficit suit une racine ou un nerf et s'installe lentement : le médecin cherche une hernie ou une compression.",
 "E3C>E3D": "Ni la face ni le nerf radial ne sont en cause : le médecin cherche une racine ou un autre tronc nerveux.",
}

Q = {
 # É1
 "q_avc": {"e": "E1", "q": "Un déficit moteur focal est-il apparu brutalement il y a moins de 24 heures ?",
   "pourquoi": "Un déficit brutal relève du code AVC, car la thrombolyse et la thrombectomie dépendent de l'heure de début.",
   "comment": "Le médecin note l'heure du dernier moment vu normal, mesure la glycémie, calcule le NIHSS et appelle le 144.",
   "oui": "q_todd", "non": "q_moelle", "lo": "déficit brutal", "ln": "pas de déficit brutal"},
 "q_todd": {"e": "E1", "q": "Le déficit brutal est-il survenu sans crise épileptique témoignée juste avant, ou persiste-t-il sans régresser ?",
   "pourquoi": "Une paralysie post-critique traduit l'épuisement du cortex après la crise, mais un AVC peut aussi provoquer une crise.",
   "comment": "Le médecin interroge le témoin et réexamine le déficit ; au moindre doute, il maintient la filière AVC avec imagerie.",
   "oui": "dx:avc", "non": "dx:todd", "lo": "AVC à traiter", "ln": "post-critique régressif"},
 "q_moelle": {"e": "E1", "q": "Une faiblesse des deux jambes s'accompagne-t-elle d'un niveau sensitif sur le tronc ou d'une rétention urinaire ?",
   "pourquoi": "Une moelle comprimée perd ses fonctions de façon définitive si la décompression tarde.",
   "comment": "Le médecin cherche le niveau sensitif, palpe le globe vésical, teste la sensibilité périnéale et demande une IRM en urgence.",
   "oui": "dx:moelle", "non": "q_gbs", "lo": "niveau sensitif", "ln": "pas de niveau"},
 "q_gbs": {"e": "E1", "q": "Une faiblesse monte-t-elle des pieds vers le tronc en quelques jours, avec des réflexes abolis, après une infection ?",
   "pourquoi": "Une démyélinisation auto-immune peut gagner le diaphragme et la déglutition.",
   "comment": "Le médecin teste les réflexes et mesure la capacité vitale à répétition ; il transfère en soins intensifs si elle baisse.",
   "oui": "dx:gbs", "non": "q_botulisme", "lo": "paralysie ascendante", "ln": "réflexes présents"},
 "q_botulisme": {"e": "E1", "q": "Une paralysie descend-elle depuis les yeux, avec diplopie, pupilles dilatées et trouble de déglutition, sans fièvre ?",
   "pourquoi": "La toxine botulique bloque la libération d'acétylcholine et paralyse les muscles du haut vers le bas, jusqu'au diaphragme.",
   "comment": "Le médecin recherche une conserve maison ou une injection de drogue, mesure la capacité vitale et demande l'antitoxine.",
   "oui": "dx:botulisme", "non": "q_diffus", "lo": "paralysie descendante", "ln": "pas de signe bulbaire"},
 # É2
 "q_diffus": {"e": "E2", "q": "La faiblesse touche-t-elle les deux côtés ou plusieurs territoires, de façon fluctuante ou progressive ?",
   "pourquoi": "Une faiblesse diffuse oriente vers le muscle, la jonction, le motoneurone ou un trouble ionique, et non vers une lésion focale.",
   "comment": "Le médecin teste la force des quatre membres, du cou et de la face et note les variations au cours de la journée.",
   "oui": "q_myasth", "non": "q_central", "lo": "faiblesse diffuse", "ln": "déficit focal"},
 "q_central": {"e": "E2", "q": "Le déficit touche-t-il un hémicorps, avec des réflexes vifs ou un signe de Babinski ?",
   "pourquoi": "Un syndrome pyramidal signe une lésion du cerveau ou de la moelle, et non d'un nerf.",
   "comment": "Le médecin compare les réflexes des deux côtés et recherche un signe de Babinski.",
   "oui": "q_sep", "non": "q_aigu", "lo": "syndrome pyramidal", "ln": "atteinte périphérique"},
 "q_aigu": {"e": "E2", "q": "Le déficit d'un seul territoire nerveux est-il apparu en quelques heures ?",
   "pourquoi": "Un déficit tronculaire aigu évoque une inflammation ou une compression récente, un déficit lent une compression chronique ou une racine.",
   "comment": "Le médecin date le début et cherche une position prolongée ou une infection récente.",
   "oui": "q_bell", "non": "q_radiculo", "lo": "aigu", "ln": "progressif"},
 # É3A
 "q_myasth": {"e": "E3A", "q": "La faiblesse s'aggrave-t-elle à l'effort et le soir, avec un ptosis ou une diplopie ?",
   "pourquoi": "Des anticorps bloquent les récepteurs de l'acétylcholine, et la transmission s'épuise avec la répétition.",
   "comment": "Le médecin fait regarder vers le haut une minute, applique le test du glaçon sur le ptosis et dose les anticorps anti-récepteurs.",
   "oui": "dx:myasthenie", "non": "q_perio", "lo": "fatigabilité", "ln": "pas de fatigabilité"},
 "q_perio": {"e": "E3A", "q": "Une paralysie flasque des quatre membres est-elle apparue au réveil, avec un potassium bas ?",
   "pourquoi": "Un transfert brutal du potassium dans les cellules rend les muscles inexcitables.",
   "comment": "Le médecin dose la kaliémie, enregistre un ECG et recherche une thyréotoxicose.",
   "oui": "dx:periodique", "non": "q_sla", "lo": "hypokaliémie", "ln": "potassium normal"},
 "q_sla": {"e": "E3A", "q": "La faiblesse progresse-t-elle avec amyotrophie, fasciculations et réflexes vifs ?",
   "pourquoi": "La dégénérescence des motoneurones centraux et périphériques associe signes pyramidaux et amyotrophie.",
   "comment": "Le médecin observe la langue et les muscles au repos et demande un ENMG.",
   "oui": "dx:sla", "non": "imp:diffus", "lo": "signes mixtes", "ln": "aucun profil"},
 # É3B
 "q_sep": {"e": "E3B", "q": "Un adulte jeune présente-t-il un déficit central installé en quelques jours ?",
   "pourquoi": "Une plaque inflammatoire démyélinise une voie motrice en quelques jours.",
   "comment": "Le médecin recherche des épisodes neurologiques antérieurs et demande une IRM cérébrale et médullaire.",
   "oui": "dx:sep", "non": "q_hoover", "lo": "subaigu", "ln": "pas de profil"},
 "q_hoover": {"e": "E3B", "q": "Le déficit varie-t-il selon l'attention, avec un signe de Hoover positif ?",
   "pourquoi": "Un trouble fonctionnel se reconnaît à des signes positifs d'incohérence, et non par simple exclusion.",
   "comment": "Le médecin demande de fléchir la hanche saine et sent l'extension involontaire de la hanche faible.",
   "oui": "dx:fonctionnel", "non": "q_postavc", "lo": "Hoover positif", "ln": "Hoover négatif"},
 "q_postavc": {"e": "E3B", "q": "L'hémiparésie date-t-elle d'un AVC connu et reste-t-elle stable ?",
   "pourquoi": "Une séquelle stable relève de la rééducation et de la prévention secondaire.",
   "comment": "Le médecin consulte les comptes rendus antérieurs et vérifie que rien n'a changé.",
   "oui": "dx:postavc", "non": "imp:central", "lo": "séquelle", "ln": "aucun profil"},
 # É3C
 "q_bell": {"e": "E3C", "q": "La paralysie touche-t-elle toute une moitié du visage, front compris ?",
   "pourquoi": "Une atteinte du nerf facial paralyse le front, alors qu'une lésion centrale l'épargne.",
   "comment": "Le médecin fait plisser le front et fermer les yeux, examine l'oreille et recherche une vésicule.",
   "oui": "dx:bell", "non": "q_radial", "lo": "front atteint", "ln": "face épargnée"},
 "q_radial": {"e": "E3C", "q": "La main tombe-t-elle au réveil, après un appui prolongé sur le bras ?",
   "pourquoi": "La compression du nerf radial contre l'humérus bloque l'extension du poignet et des doigts.",
   "comment": "Le médecin teste l'extension du poignet et des doigts et la sensibilité du dos de la main.",
   "oui": "dx:radial", "non": "q_radiculo", "lo": "main tombante", "ln": "pas de main tombante"},
 # É3D
 "q_radiculo": {"e": "E3D", "q": "Une sciatique ou une névralgie cervico-brachiale s'accompagne-t-elle d'un déficit de force de 3 sur 5 ou moins ?",
   "pourquoi": "Une hernie discale qui comprime une racine au point de la paralyser doit être décomprimée vite.",
   "comment": "Le médecin cote la force par myotome, teste les réflexes et demande une IRM et un avis neurochirurgical.",
   "oui": "dx:radiculo", "non": "q_ulnaire", "lo": "déficit radiculaire", "ln": "pas de déficit radiculaire"},
 "q_ulnaire": {"e": "E3D", "q": "La faiblesse de la main ou le pied tombant s'accompagnent-ils de troubles sensitifs limités au territoire d'un nerf ?",
   "pourquoi": "Une compression chronique au coude ou au col de la fibula lèse un nerf dans un territoire précis.",
   "comment": "Le médecin cartographie la sensibilité, cherche un signe de Tinel et demande un ENMG.",
   "oui": "dx:ulnaire", "non": "imp:diffus", "lo": "territoire tronculaire", "ln": "aucun profil"},
}

IMPASSES = {
 "diffus": {"titre": "Le déficit reste inexpliqué", "texte": "Le médecin dose CK, kaliémie, TSH et demande un ENMG puis un avis neurologique."},
 "central": {"titre": "Le déficit central reste inexpliqué", "texte": "Le médecin demande une IRM cérébrale et médullaire et adresse le patient en neurologie."},
}

SORTIES = {
 "bell": [{"q": "Le front est-il épargné, ou un autre déficit apparaît-il ?", "vers": "q_avc", "pourquoi": "Une paralysie faciale centrale relève de la filière AVC."}],
 "todd": [{"q": "Le déficit persiste-t-il au-delà de quelques heures ?", "vers": "q_avc", "pourquoi": "Un déficit qui persiste impose l'imagerie pour exclure un AVC."}],
 "fonctionnel": [{"q": "Un niveau sensitif, une rétention ou des réflexes asymétriques apparaissent-ils ?", "vers": "q_moelle", "pourquoi": "Un signe objectif impose d'exclure une lésion organique."}],
 "radiculo": [{"q": "Une anesthésie en selle ou des troubles sphinctériens apparaissent-ils ?", "vers": "q_moelle", "pourquoi": "Un syndrome de la queue de cheval impose une décompression en urgence."}],
 "periodique": [{"q": "Le potassium est-il normal et les réflexes abolis ?", "vers": "q_gbs", "pourquoi": "Une paralysie flasque sans hypokaliémie fait rechercher un Guillain-Barré."}],
}
