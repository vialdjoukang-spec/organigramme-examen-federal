SSP = (104, "S7.10")
# Algorithme décisionnel du SSP S7.10 (secousses musculaires, fasciculations, convulsions, crise épileptique, état de mal) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin déclenche d'abord le protocole d'état de mal, puis recherche une éclampsie, une infection du système nerveux, une hémorragie et une intoxication.", "entree": "q_eme"},
 {"id": "E2", "n": "É2", "titre": "Classer l'épisode à partir du témoin", "but": "Le médecin sépare les fasciculations, la crise provoquée, la crise épileptique non provoquée et l'épisode non épileptique.", "entree": "q_fasc"},
 {"id": "E3A", "n": "É3A", "titre": "Crise provoquée par un facteur aigu", "but": "Le médecin cherche un trouble métabolique, un sevrage alcoolique ou une fièvre chez l'enfant.", "entree": "q_metab"},
 {"id": "E3B", "n": "É3B", "titre": "Crise épileptique non provoquée", "but": "Le médecin classe l'épilepsie selon l'âge et le début focal ou généralisé.", "entree": "q_west"},
 {"id": "E3C", "n": "É3C", "titre": "Épisode non épileptique", "but": "Le médecin sépare la syncope convulsivante de la crise fonctionnelle.", "entree": "q_syncope"},
 {"id": "E3D", "n": "É3D", "titre": "Fasciculations", "but": "Le médecin sépare la maladie du motoneurone des fasciculations bénignes.", "entree": "q_sla"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe l'épisode à partir du récit du témoin.",
 "E2>E3A": "Un facteur aigu entoure la crise : le médecin cherche lequel.",
 "E2>E3B": "Le témoin décrit une crise épileptique sans facteur aigu : le médecin classe l'épilepsie.",
 "E2>E3C": "Le récit ne ressemble pas à une crise épileptique : le médecin cherche une syncope ou une crise fonctionnelle.",
 "E2>E3D": "Le patient décrit de petites contractions musculaires sans perte de connaissance : le médecin cherche une atteinte du motoneurone.",
}

Q = {
 # É1
 "q_eme": {"e": "E1", "q": "La convulsion dure-t-elle plus de cinq minutes, ou les crises se répètent-elles sans reprise de conscience ?",
   "pourquoi": "Au-delà de cinq minutes, une crise ne s'arrête plus seule et lèse les neurones.",
   "comment": "Le médecin chronomètre, protège la tête, mesure la glycémie, donne une benzodiazépine et déclenche le protocole d'état de mal ; il appelle le 144.",
   "oui": "dx:eme", "non": "q_eclampsie", "lo": "crise prolongée", "ln": "crise brève"},
 "q_eclampsie": {"e": "E1", "q": "La patiente est-elle enceinte de plus de 20 semaines ou en post-partum ?",
   "pourquoi": "L'éclampsie menace la mère et l'enfant, et le sulfate de magnésium prévient la récidive.",
   "comment": "Le médecin mesure la pression, fait une bandelette urinaire et donne le sulfate de magnésium.",
   "oui": "dx:eclampsie", "non": "q_meningo", "lo": "grossesse", "ln": "non concerné"},
 "q_meningo": {"e": "E1", "q": "La crise survient-elle avec de la fièvre et un trouble de conscience prolongé, un début focal ou une durée inhabituelle ?",
   "pourquoi": "Une méningo-encéphalite provoque des crises et tue sans antibiotique ni antiviral précoce.",
   "comment": "Le médecin cherche une raideur de nuque et un purpura, prélève des hémocultures et débute antibiotique et aciclovir avant la ponction lombaire si elle tarde.",
   "oui": "dx:meningo", "non": "q_hic", "lo": "crise fébrile atypique", "ln": "pas de fièvre"},
 "q_hic": {"e": "E1", "q": "Une première crise s'accompagne-t-elle d'une céphalée intense ou d'un déficit qui persiste ?",
   "pourquoi": "Une hémorragie ou une thrombose veineuse irritent le cortex et peuvent s'aggraver en quelques heures.",
   "comment": "Le médecin recherche un déficit focal et un œdème papillaire et demande une imagerie cérébrale en urgence.",
   "oui": "dx:hic", "non": "q_toxique", "lo": "céphalée ou déficit", "ln": "examen normal"},
 "q_toxique": {"e": "E1", "q": "La crise survient-elle dans un contexte d'intoxication ou avec un QRS élargi à l'ECG ?",
   "pourquoi": "Les antidépresseurs tricycliques, le tramadol ou le bupropion abaissent le seuil épileptogène et menacent aussi le cœur.",
   "comment": "Le médecin enregistre un ECG, recherche les produits disponibles, appelle Tox Info Suisse (145) et donne du bicarbonate de sodium devant un QRS large sous tricyclique.",
   "oui": "dx:toxique", "non": "q_fasc", "lo": "toxique", "ln": "pas de toxique"},
 # É2
 "q_fasc": {"e": "E2", "q": "Le patient décrit-il de petites contractions sous la peau, sans perte de connaissance ?",
   "pourquoi": "Une fasciculation est la décharge d'une unité motrice et n'a rien d'une crise épileptique.",
   "comment": "Le médecin observe les muscles au repos et teste la force et les réflexes.",
   "oui": "q_sla", "non": "q_provoq", "lo": "fasciculations", "ln": "épisode de convulsion"},
 "q_provoq": {"e": "E2", "q": "La crise est-elle survenue dans un contexte aigu : trouble métabolique, arrêt de l'alcool ou fièvre chez un jeune enfant ?",
   "pourquoi": "Une crise provoquée se traite par la correction de la cause et ne signe pas une épilepsie.",
   "comment": "Le médecin mesure la glycémie, dose sodium et calcium, interroge sur l'alcool et prend la température.",
   "oui": "q_metab", "non": "q_vraie", "lo": "crise provoquée", "ln": "pas de facteur"},
 "q_vraie": {"e": "E2", "q": "Le témoin décrit-il un début brutal, les yeux ouverts, des secousses rythmiques et une confusion après la crise ?",
   "pourquoi": "Le récit du témoin est l'outil le plus discriminant entre crise épileptique, syncope et crise fonctionnelle.",
   "comment": "Le médecin interroge le témoin sur les yeux, la couleur, la durée et l'état au réveil, et cherche une morsure latérale de langue.",
   "oui": "q_west", "non": "q_syncope", "lo": "crise épileptique", "ln": "récit atypique"},
 # É3A
 "q_metab": {"e": "E3A", "q": "La glycémie, la natrémie ou la calcémie sont-elles anormales ?",
   "pourquoi": "Un trouble ionique ou glucidique dérègle l'excitabilité des neurones.",
   "comment": "Le médecin dose glucose, sodium, calcium et magnésium et corrige le trouble.",
   "oui": "dx:metabolique", "non": "q_sevrage", "lo": "bilan anormal", "ln": "bilan normal"},
 "q_sevrage": {"e": "E3A", "q": "La crise survient-elle dans les jours qui suivent l'arrêt brutal d'une consommation importante d'alcool ?",
   "pourquoi": "L'arrêt de l'alcool lève une inhibition chronique et rend le cerveau hyperexcitable.",
   "comment": "Le médecin interroge sur la dernière prise, recherche tremblement et sueurs, donne la thiamine et une benzodiazépine.",
   "oui": "dx:sevrage", "non": "q_febrile", "lo": "sevrage", "ln": "pas d'alcool"},
 "q_febrile": {"e": "E3A", "q": "Un enfant de 6 mois à 5 ans fébrile a-t-il fait une crise généralisée brève avec récupération complète ?",
   "pourquoi": "La fièvre abaisse le seuil épileptogène du cerveau immature, et la crise simple a un bon pronostic.",
   "comment": "Le médecin vérifie les cinq critères de la crise simple, cherche le foyer de fièvre et rassure les parents.",
   "oui": "dx:febrile", "non": "imp:crise", "lo": "crise fébrile simple", "ln": "aucun profil"},
 # É3B
 "q_west": {"e": "E3B", "q": "Un nourrisson présente-t-il des spasmes en salves avec un arrêt ou une régression du développement ?",
   "pourquoi": "Une encéphalopathie épileptique du nourrisson détruit le développement si elle n'est pas traitée vite.",
   "comment": "Le médecin filme les spasmes, évalue le développement et demande un EEG en urgence.",
   "oui": "dx:west", "non": "q_focale", "lo": "spasmes", "ln": "pas de spasmes"},
 "q_focale": {"e": "E3B", "q": "La crise a-t-elle un début focal, ou s'agit-il d'une première crise chez un adulte ?",
   "pourquoi": "Une crise focale ou tardive révèle souvent une lésion cérébrale.",
   "comment": "Le médecin fait décrire les premières secondes de la crise et demande une IRM et un EEG.",
   "oui": "dx:focale", "non": "q_gen", "lo": "début focal", "ln": "début généralisé"},
 "q_gen": {"e": "E3B", "q": "Un sujet jeune a-t-il des crises généralisées, des secousses matinales ou des absences ?",
   "pourquoi": "Une prédisposition génétique donne des crises généralisées d'emblée, souvent favorisées par le manque de sommeil.",
   "comment": "Le médecin recherche des myoclonies au réveil et des absences, et demande un EEG.",
   "oui": "dx:generalisee", "non": "imp:crise", "lo": "épilepsie généralisée", "ln": "aucun profil"},
 # É3C
 "q_syncope": {"e": "E3C", "q": "Quelques secousses brèves ont-elles suivi une perte de connaissance avec pâleur, après des prodromes, avec un réveil rapide ?",
   "pourquoi": "L'hypoperfusion cérébrale libère de brèves secousses, sans confusion durable au réveil.",
   "comment": "Le médecin fait décrire les prodromes et la couleur, mesure la pression couché-debout et enregistre un ECG.",
   "oui": "dx:syncope", "non": "q_cpne", "lo": "syncope", "ln": "pas de syncope"},
 "q_cpne": {"e": "E3C", "q": "Les crises sont-elles longues, les yeux fermés, avec des mouvements asynchrones ou ondulants ?",
   "pourquoi": "Une crise fonctionnelle a des signes positifs qui la distinguent de l'épilepsie.",
   "comment": "Le médecin demande une vidéo des crises et un EEG-vidéo pour confirmer le diagnostic.",
   "oui": "dx:cpne", "non": "imp:crise", "lo": "signes fonctionnels", "ln": "aucun profil"},
 # É3D
 "q_sla": {"e": "E3D", "q": "Les fasciculations s'accompagnent-elles de faiblesse, d'amyotrophie ou de réflexes vifs ?",
   "pourquoi": "L'association de signes périphériques et centraux signe une maladie du motoneurone.",
   "comment": "Le médecin teste la force, cherche une amyotrophie et une langue qui fascicule et demande un ENMG.",
   "oui": "dx:sla", "non": "q_benignes", "lo": "déficit associé", "ln": "examen normal"},
 "q_benignes": {"e": "E3D", "q": "Les fasciculations sont-elles isolées, sans faiblesse ni amyotrophie, chez un patient fatigué, stressé ou grand consommateur de caféine ?",
   "pourquoi": "Une hyperexcitabilité nerveuse bénigne donne des fasciculations sans perte de motoneurones.",
   "comment": "Le médecin vérifie l'examen neurologique normal et rassure le patient.",
   "oui": "dx:benignes", "non": "imp:crise", "lo": "fasciculations isolées", "ln": "aucun profil"},
}

IMPASSES = {
 "crise": {"titre": "L'épisode reste inexpliqué", "texte": "Le médecin demande un EEG, une IRM cérébrale et un ECG, et adresse le patient en neurologie ; il rappelle l'interdiction temporaire de conduire selon les règles suisses."},
 "cardiaque": {"titre": "Syncope suspecte de cause cardiaque", "texte": "Le médecin enregistre un ECG, un Holter et une échocardiographie et adresse le patient en cardiologie."},
}

SORTIES = {
 "syncope": [{"q": "La perte de connaissance est-elle survenue à l'effort, couché ou sans prodrome ?", "vers": "imp:cardiaque", "pourquoi": "Une syncope convulsivante peut révéler un trouble du rythme."}],
 "cpne": [{"q": "Le patient s'est-il mordu le bord de la langue ou blessé pendant la crise ?", "vers": "q_focale", "pourquoi": "Une épilepsie peut coexister avec des crises fonctionnelles."}],
 "febrile": [{"q": "La crise était-elle focale, prolongée ou suivie d'un trouble de conscience durable ?", "vers": "q_meningo", "pourquoi": "Une crise fébrile complexe impose d'exclure une méningo-encéphalite."}],
 "benignes": [{"q": "Une faiblesse ou une amyotrophie apparaissent-elles ?", "vers": "q_sla", "pourquoi": "Le médecin réexamine et demande un ENMG."}],
 "sevrage": [{"q": "La crise était-elle focale ou le patient a-t-il chuté sur la tête ?", "vers": "q_hic", "pourquoi": "Un hématome intracrânien est fréquent chez l'alcoolique qui chute."}],
}
