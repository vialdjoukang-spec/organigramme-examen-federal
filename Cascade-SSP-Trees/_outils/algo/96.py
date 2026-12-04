SSP = (96, "S7.2")
# Algorithme décisionnel du SSP S7.2 (troubles de la marche) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord la compression médullaire, le Guillain-Barré, l'arthrite septique de l'enfant et le syndrome akinéto-rigide malin, qui paralysent ou tuent en quelques heures.", "entree": "q_compression"},
 {"id": "E2", "n": "É2", "titre": "Rattacher la marche à son mécanisme", "but": "Le médecin observe la marche et sépare la douleur, le déficit focal, la marche raide ou titubante et la marche lente à petits pas.", "entree": "q_douleur"},
 {"id": "E3A", "n": "É3A", "titre": "Marche limitée par la douleur", "but": "Le médecin cherche une boiterie de l'enfant, une claudication ou une arthrose.", "entree": "q_enfant"},
 {"id": "E3B", "n": "É3B", "titre": "Déficit moteur focal", "but": "Le médecin situe la lésion par le pied tombant et le moyen fessier.", "entree": "q_steppage"},
 {"id": "E3C", "n": "É3C", "titre": "Marche raide ou titubante", "but": "Le médecin sépare la myélopathie, la spasticité et l'atteinte du cervelet.", "entree": "q_mains"},
 {"id": "E3D", "n": "É3D", "titre": "Marche lente, à petits pas ou incohérente", "but": "Le médecin cherche une hydrocéphalie, un Parkinson ou un trouble fonctionnel.", "entree": "q_apraxie"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin rattache la marche à son mécanisme.",
 "E2>E3A": "La douleur limite la marche : le médecin cherche une cause ostéo-articulaire ou vasculaire.",
 "E2>E3B": "Un déficit moteur focal modifie la marche : le médecin situe la lésion.",
 "E2>E3C": "La marche est raide ou titubante : le médecin cherche une atteinte médullaire, cérébrale ou cérébelleuse.",
 "E2>E3D": "La marche est lente, à petits pas ou incohérente : le médecin cherche une hydrocéphalie, un Parkinson ou un trouble fonctionnel.",
}

Q = {
 # É1
 "q_compression": {"e": "E1", "q": "Une faiblesse des deux jambes s'accompagne-t-elle d'un niveau sensitif sur le tronc ou d'une rétention urinaire ?",
   "pourquoi": "Une moelle comprimée perd ses fonctions de façon définitive si la décompression tarde.",
   "comment": "Le médecin cherche le niveau sensitif à la piqûre, palpe le globe vésical, teste le tonus anal et demande une IRM en urgence.",
   "oui": "dx:compression", "non": "q_gbs", "lo": "niveau sensitif", "ln": "pas de niveau"},
 "q_gbs": {"e": "E1", "q": "Une faiblesse monte-t-elle des pieds vers le tronc en quelques jours, avec des réflexes abolis ?",
   "pourquoi": "Une démyélinisation auto-immune des nerfs peut gagner les muscles respiratoires et la déglutition.",
   "comment": "Le médecin teste les réflexes, mesure la capacité vitale à répétition et recherche une infection récente.",
   "oui": "dx:gbs", "non": "q_septique", "lo": "paralysie ascendante", "ln": "réflexes présents"},
 "q_septique": {"e": "E1", "q": "Un enfant fébrile boite-t-il ou refuse-t-il de poser le pied ?",
   "pourquoi": "Le pus détruit le cartilage de croissance en quelques heures, et la hanche ne se voit pas gonfler.",
   "comment": "Le médecin mobilise doucement la hanche, dose CRP et leucocytes, demande une échographie et une ponction articulaire.",
   "oui": "dx:septique", "non": "q_akineto", "lo": "boiterie fébrile", "ln": "pas de fièvre"},
 "q_akineto": {"e": "E1", "q": "Un patient qui a interrompu sa lévodopa, ou qui reçoit un neuroleptique, devient-il rigide, immobile et fébrile ?",
   "pourquoi": "Le sevrage brutal en dopamine provoque une rigidité extrême, une hyperthermie et une rhabdomyolyse.",
   "comment": "Le médecin vérifie l'heure de la dernière prise, mesure la température et dose les CK, puis reprend aussitôt le traitement dopaminergique ou arrête le neuroleptique.",
   "oui": "dx:akineto", "non": "q_douleur", "lo": "rigidité fébrile", "ln": "pas de sevrage"},
 # É2
 "q_douleur": {"e": "E2", "q": "La marche est-elle limitée surtout par une douleur ?",
   "pourquoi": "Une boiterie antalgique raccourcit l'appui sur le membre douloureux et relève d'une cause ostéo-articulaire ou vasculaire.",
   "comment": "Le médecin observe la durée de l'appui de chaque côté et fait localiser la douleur.",
   "oui": "q_enfant", "non": "q_focal", "lo": "douleur", "ln": "pas de douleur"},
 "q_focal": {"e": "E2", "q": "Le patient a-t-il un pied qui tombe ou un bassin qui bascule à chaque pas ?",
   "pourquoi": "Un déficit d'un seul groupe musculaire désigne un nerf ou une racine précise.",
   "comment": "Le médecin fait marcher le patient sur les talons, observe le bassin en appui unipodal et teste la force segmentaire.",
   "oui": "q_steppage", "non": "q_raide", "lo": "déficit focal", "ln": "pas de déficit"},
 "q_raide": {"e": "E2", "q": "La marche est-elle raide (jambe en fauchage, jambes en ciseaux) ou titubante sur une base élargie ?",
   "pourquoi": "La spasticité trahit une lésion pyramidale, la titubation une atteinte du cervelet.",
   "comment": "Le médecin observe la marche, teste les réflexes et le tonus et fait le Romberg.",
   "oui": "q_mains", "non": "q_apraxie", "lo": "raide ou titubante", "ln": "lente ou incohérente"},
 # É3A
 "q_enfant": {"e": "E3A", "q": "Un enfant sans fièvre boite-t-il après une virose ou depuis plusieurs semaines ?",
   "pourquoi": "Une synovite transitoire suit souvent une virose, mais une boiterie prolongée cache un Perthes ou une épiphysiolyse.",
   "comment": "Le médecin examine la rotation interne de la hanche et demande une radiographie du bassin de face et de profil si la boiterie dure.",
   "oui": "dx:enfant", "non": "q_claud", "lo": "enfant apyrétique", "ln": "adulte"},
 "q_claud": {"e": "E3A", "q": "La douleur apparaît-elle à la marche et cède-t-elle à l'arrêt ou en se penchant en avant ?",
   "pourquoi": "Une artère sténosée ou un canal lombaire étroit ne suffisent plus quand les muscles travaillent.",
   "comment": "Le médecin palpe les pouls, mesure l'IPS et demande si la douleur cède debout ou seulement assis et penché.",
   "oui": "dx:claudication", "non": "q_arthrose", "lo": "claudication", "ln": "douleur articulaire"},
 "q_arthrose": {"e": "E3A", "q": "La douleur siège-t-elle sur une articulation portante, augmente-t-elle à l'effort et s'accompagne-t-elle d'une raideur matinale brève ?",
   "pourquoi": "L'usure du cartilage rend l'appui douloureux et raccourcit le pas.",
   "comment": "Le médecin mobilise la hanche et le genou, cherche une limitation et demande une radiographie en charge.",
   "oui": "dx:antalgique", "non": "imp:douleur", "lo": "douleur mécanique", "ln": "aucun profil"},
 # É3B
 "q_steppage": {"e": "E3B", "q": "Le patient lève-t-il exagérément le genou pour éviter d'accrocher un pied qui tombe ?",
   "pourquoi": "Un déficit des releveurs du pied vient du nerf fibulaire ou de la racine L5.",
   "comment": "Le médecin teste la dorsiflexion et le moyen fessier : un moyen fessier faible associé oriente vers L5.",
   "oui": "dx:steppage", "non": "q_trend", "lo": "pied tombant", "ln": "pied normal"},
 "q_trend": {"e": "E3B", "q": "Le bassin chute-t-il du côté sain quand le patient se tient sur une jambe ?",
   "pourquoi": "Un moyen fessier faible ne stabilise plus le bassin en appui unipodal.",
   "comment": "Le médecin fait tenir le patient sur chaque jambe et observe le bassin de dos.",
   "oui": "dx:trendelenburg", "non": "imp:deficit", "lo": "Trendelenburg", "ln": "aucun profil"},
 # É3C
 "q_mains": {"e": "E3C", "q": "Un patient âgé a-t-il une marche raide avec des mains maladroites et engourdies ?",
   "pourquoi": "Un canal cervical rétréci comprime la moelle et touche à la fois les mains et les jambes.",
   "comment": "Le médecin teste les réflexes des quatre membres, cherche un signe de Hoffmann et demande une IRM cervicale.",
   "oui": "dx:myelopathie", "non": "q_cereb", "lo": "mains atteintes", "ln": "mains normales"},
 "q_cereb": {"e": "E3C", "q": "La marche est-elle ébrieuse, sur une base élargie, sans aggravation les yeux fermés ?",
   "pourquoi": "Le cervelet coordonne la marche, et son atteinte ne se compense pas par la vue.",
   "comment": "Le médecin fait la marche en tandem, le Romberg et les épreuves doigt-nez.",
   "oui": "dx:cerebelleuse", "non": "q_spast", "lo": "ataxie cérébelleuse", "ln": "pas d'ataxie"},
 "q_spast": {"e": "E3C", "q": "La jambe fauche-t-elle en demi-cercle, ou les jambes se croisent-elles en ciseaux, avec des réflexes vifs ?",
   "pourquoi": "Une lésion pyramidale libère le tonus et raidit la jambe en extension.",
   "comment": "Le médecin recherche un signe de Babinski, un clonus et une hyperréflexie.",
   "oui": "dx:spastique", "non": "imp:raide", "lo": "spasticité", "ln": "aucun profil"},
 # É3D
 "q_apraxie": {"e": "E3D", "q": "La marche à pieds collés au sol s'accompagne-t-elle de troubles urinaires et cognitifs ?",
   "pourquoi": "L'hydrocéphalie à pression normale perturbe la commande frontale de la marche et se traite par dérivation.",
   "comment": "Le médecin chronomètre la marche, teste la cognition et demande une IRM cérébrale.",
   "oui": "dx:apraxique", "non": "q_park", "lo": "triade de Hakim", "ln": "pas de triade"},
 "q_park": {"e": "E3D", "q": "La marche à petits pas perd-elle le ballant des bras, avec lenteur et rigidité ?",
   "pourquoi": "Le manque de dopamine réduit l'amplitude et la vitesse des mouvements automatiques.",
   "comment": "Le médecin recherche une bradykinésie aux tapotements des doigts, une roue dentée et un tremblement de repos.",
   "oui": "dx:parkinson", "non": "q_fonct", "lo": "parkinsonisme", "ln": "pas de parkinsonisme"},
 "q_fonct": {"e": "E3D", "q": "La marche varie-t-elle selon l'attention, avec des signes positifs fonctionnels (signe de Hoover, marche en patineur) ?",
   "pourquoi": "Un trouble fonctionnel se reconnaît à des signes positifs et non par simple exclusion.",
   "comment": "Le médecin compare la marche observée et distraite et recherche le signe de Hoover.",
   "oui": "dx:fonctionnel", "non": "imp:raide", "lo": "signes positifs", "ln": "aucun profil"},
}

IMPASSES = {
 "douleur": {"titre": "La douleur reste inexpliquée", "texte": "Le médecin demande une imagerie de l'articulation douloureuse et une CRP, et cherche une fracture de fatigue ou une tumeur osseuse."},
 "deficit": {"titre": "Le déficit reste mal situé", "texte": "Le médecin demande un ENMG et une IRM lombaire, puis adresse le patient en neurologie."},
 "raide": {"titre": "Aucun schéma de marche ne se confirme", "texte": "Le médecin demande une IRM cérébrale et médullaire et adresse le patient en neurologie ; il administre la thiamine en cas de confusion ou d'alcoolisme."},
}

SORTIES = {
 "enfant": [{"q": "L'enfant devient-il fébrile ou refuse-t-il tout appui ?", "vers": "q_septique", "pourquoi": "Une arthrite septique peut débuter comme une synovite."}],
 "antalgique": [{"q": "L'articulation devient-elle chaude, gonflée et fébrile ?", "vers": "q_septique", "pourquoi": "Une infection articulaire impose la ponction."}],
 "fonctionnel": [{"q": "Un niveau sensitif, des réflexes anormaux ou une rétention apparaissent-ils ?", "vers": "q_compression", "pourquoi": "Un signe objectif impose d'exclure une compression médullaire."}],
 "parkinson": [{"q": "Le patient a-t-il interrompu son traitement et devient-il fébrile et rigide ?", "vers": "q_akineto", "pourquoi": "Le sevrage dopaminergique peut devenir une urgence vitale."}],
 "steppage": [{"q": "La faiblesse devient-elle bilatérale et ascendante, avec réflexes abolis ?", "vers": "q_gbs", "pourquoi": "Un Guillain-Barré peut débuter par un pied tombant."}],
}
