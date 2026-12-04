SSP = (83, "S5.4")
# Algorithme décisionnel du SSP S5.4 (myalgies) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord la fasciite nécrosante, la rhabdomyolyse, le syndrome malin ou sérotoninergique et la maladie de Horton.", "entree": "q_fasciite"},
 {"id": "E2", "n": "É2", "titre": "Classer les myalgies selon leur contexte", "but": "Le médecin sépare les myalgies fébriles, les myalgies avec faiblesse ou CK élevées, les douleurs d'effort et les douleurs chroniques diffuses, car chaque profil ouvre son propre étage.", "entree": "q_fievre"},
 {"id": "E3A", "n": "É3A", "titre": "Myalgies fébriles : infection profonde ou virose", "but": "Le médecin cherche une pyomyosite, une endocardite ou une parasitose avant de retenir une virose.", "entree": "q_focale"},
 {"id": "E3B", "n": "É3B", "titre": "Faiblesse ou CK élevées : muscle malade", "but": "Le médecin cherche une myosite, une toxicité des statines ou une hypothyroïdie.", "entree": "q_proximale"},
 {"id": "E3C", "n": "É3C", "titre": "Douleur liée à l'effort", "but": "Le médecin sépare la claudication artérielle des courbatures.", "entree": "q_claud"},
 {"id": "E3D", "n": "É3D", "titre": "Douleurs chroniques sans faiblesse", "but": "Le médecin cherche une pseudopolyarthrite avant de retenir une fibromyalgie.", "entree": "q_ppr"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe maintenant les myalgies selon leur contexte.",
 "E2>E3A": "Les myalgies sont fébriles : le médecin cherche une infection profonde avant une virose.",
 "E2>E3B": "Une faiblesse ou des CK élevées signent une atteinte du muscle : le médecin en cherche la cause.",
 "E2>E3C": "La douleur suit l'effort : le médecin sépare l'artère du muscle surmené.",
 "E2>E3D": "Les douleurs sont chroniques sans faiblesse ni fièvre : le médecin cherche une inflammation avant une fibromyalgie.",
}

Q = {
 # É1
 "q_fasciite": {"e": "E1", "q": "La douleur musculaire est-elle disproportionnée par rapport à l'aspect de la peau, avec hypoesthésie, crépitation ou état septique ?",
   "pourquoi": "Une infection nécrosante progresse le long des fascias en quelques heures et ne guérit que par débridement chirurgical.",
   "comment": "Le médecin délimite la zone, mesure pression, fréquence et température, dose lactates et CK et appelle le chirurgien et le 144.",
   "oui": "dx:fasciite", "non": "q_rhabdo", "lo": "fasciite", "ln": "douleur proportionnée"},
 "q_rhabdo": {"e": "E1", "q": "Les myalgies s'accompagnent-elles d'urines foncées après un effort intense, un écrasement, une immobilisation ou un toxique ?",
   "pourquoi": "La destruction musculaire libère myoglobine et potassium, qui menacent le rein et le cœur.",
   "comment": "Le médecin fait une bandelette (sang positif sans hématies), dose CK, potassium et créatinine, enregistre un ECG et cherche une loge tendue et douloureuse à l'étirement passif, qui imposerait une décompression chirurgicale immédiate.",
   "oui": "dx:rhabdo", "non": "q_smn", "lo": "rhabdomyolyse", "ln": "urines claires"},
 "q_smn": {"e": "E1", "q": "Sous psychotrope, le patient a-t-il une fièvre avec rigidité, clonus ou confusion ?",
   "pourquoi": "Un antipsychotique ou un excès de sérotonine provoquent une hyperthermie avec rigidité ou hyperactivité neuromusculaire potentiellement mortelle.",
   "comment": "Le médecin relit le traitement, recherche rigidité, clonus et hyperréflexie, arrête le médicament et refroidit le patient.",
   "oui": "dx:smn", "non": "q_horton", "lo": "toxicité psychotrope", "ln": "pas de psychotrope"},
 "q_horton": {"e": "E1", "q": "Après 50 ans, les douleurs s'accompagnent-elles d'une céphalée récente, d'une claudication de la mâchoire ou de troubles visuels ?",
   "pourquoi": "Une artérite à cellules géantes peut boucher l'artère ophtalmique et rendre aveugle en quelques heures.",
   "comment": "Le médecin palpe les artères temporales, dose CRP et VS et débute la corticothérapie sans attendre la biopsie.",
   "oui": "dx:horton", "non": "q_fievre", "lo": "Horton", "ln": "pas de signe céphalique"},
 # É2
 "q_fievre": {"e": "E2", "q": "Les myalgies s'accompagnent-elles de fièvre ?",
   "pourquoi": "Une fièvre oriente vers une infection, qui peut être banale ou profonde.",
   "comment": "Le médecin mesure la température et fait dater la fièvre.",
   "oui": "q_focale", "non": "q_faiblesse", "lo": "fébrile", "ln": "apyrétique"},
 "q_faiblesse": {"e": "E2", "q": "Le patient a-t-il une faiblesse musculaire objective ou des CK élevées ?",
   "pourquoi": "Une faiblesse ou des CK élevées prouvent une atteinte du muscle lui-même.",
   "comment": "Le médecin teste la force proximale (se lever d'une chaise, lever les bras) et dose les CK.",
   "oui": "q_proximale", "non": "q_effort", "lo": "muscle atteint", "ln": "force et CK normales"},
 "q_effort": {"e": "E2", "q": "La douleur apparaît-elle à l'effort ou après un effort ?",
   "pourquoi": "Une douleur liée à l'effort relève d'un défaut d'apport artériel ou d'un surmenage musculaire.",
   "comment": "Le médecin demande à quel moment la douleur apparaît et combien de temps elle dure.",
   "oui": "q_claud", "non": "q_ppr", "lo": "liée à l'effort", "ln": "sans lien"},
 # É3A
 "q_focale": {"e": "E3A", "q": "La douleur fébrile est-elle localisée à un muscle induré, chez un immunodéprimé ou un diabétique ?",
   "pourquoi": "Un abcès intramusculaire à staphylocoque se forme surtout sur un terrain fragile et doit être drainé.",
   "comment": "Le médecin palpe le muscle et demande une échographie ou une IRM et des hémocultures.",
   "oui": "dx:pyomyosite", "non": "q_souffle", "lo": "abcès musculaire", "ln": "douleur diffuse"},
 "q_souffle": {"e": "E3A", "q": "La fièvre dure-t-elle depuis plus d'une semaine, avec un souffle cardiaque, une valvulopathie ou une injection de drogue ?",
   "pourquoi": "Une endocardite peut se présenter par des myalgies et une fièvre prolongée ; les emboles septiques passent inaperçus.",
   "comment": "Le médecin ausculte le cœur, cherche des signes cutanés et prélève trois paires d'hémocultures avant tout antibiotique.",
   "oui": "dx:endocardite", "non": "q_viande", "lo": "endocardite possible", "ln": "pas de souffle"},
 "q_viande": {"e": "E3A", "q": "Les myalgies s'accompagnent-elles d'un œdème du visage et d'une éosinophilie après une viande de porc ou de sanglier mal cuite ?",
   "pourquoi": "Des larves de Trichinella migrent dans les muscles et déclenchent une réaction éosinophile.",
   "comment": "Le médecin interroge sur les repas récents et les convives, demande formule sanguine, CK et sérologie.",
   "oui": "dx:trichinellose", "non": "q_epidemie", "lo": "trichinellose", "ln": "pas d'exposition"},
 "q_epidemie": {"e": "E3A", "q": "Les myalgies diffuses sont-elles récentes, avec des signes respiratoires ou digestifs, en période d'épidémie ?",
   "pourquoi": "Les virus respiratoires provoquent des myalgies par libération de cytokines, sans lésion musculaire.",
   "comment": "Le médecin cherche une toux, un contage et vérifie que la fièvre ne dépasse pas quelques jours.",
   "oui": "dx:virale", "non": "imp:myalgies", "lo": "virose", "ln": "aucun profil"},
 # É3B
 "q_proximale": {"e": "E3B", "q": "La faiblesse prédomine-t-elle aux racines des membres, avec une éruption violacée des paupières ou des papules sur les articulations des doigts ?",
   "pourquoi": "Une myopathie inflammatoire détruit les fibres musculaires et peut révéler un cancer ou atteindre le poumon.",
   "comment": "Le médecin teste la force proximale, examine la peau, dose les CK et demande anticorps, EMG et IRM musculaire.",
   "oui": "dx:myosite", "non": "q_statine", "lo": "myosite", "ln": "pas de signe cutané"},
 "q_statine": {"e": "E3B", "q": "Le patient prend-il une statine, avec des CK au-delà de 5 fois la normale ou des douleurs invalidantes ?",
   "pourquoi": "Les statines perturbent le métabolisme du muscle et provoquent des myalgies, parfois une nécrose musculaire.",
   "comment": "Le médecin relit le traitement et les interactions, dose les CK et arrête la statine si le seuil est dépassé.",
   "oui": "dx:statine", "non": "q_tsh", "lo": "toxicité statine", "ln": "pas de statine"},
 "q_tsh": {"e": "E3B", "q": "Les myalgies s'accompagnent-elles de réflexes lents, de frilosité ou d'une TSH élevée ?",
   "pourquoi": "L'hypothyroïdie ralentit le métabolisme musculaire et élève les CK, ce qui imite une myosite.",
   "comment": "Le médecin teste les réflexes achilléens et dose la TSH et la vitamine D.",
   "oui": "dx:hypothyro", "non": "imp:myalgies", "lo": "hypothyroïdie", "ln": "aucun profil"},
 # É3C
 "q_claud": {"e": "E3C", "q": "Une douleur du mollet apparaît-elle à la marche et cède-t-elle en quelques minutes à l'arrêt, avec des pouls faibles ?",
   "pourquoi": "Une artère rétrécie ne fournit plus assez de sang au muscle qui travaille.",
   "comment": "Le médecin palpe les pouls du pied et mesure l'index de pression systolique cheville-bras.",
   "oui": "dx:aomi", "non": "q_doms", "lo": "claudication", "ln": "pouls normaux"},
 "q_doms": {"e": "E3C", "q": "La douleur est-elle apparue 12 à 48 heures après un effort inhabituel, surtout en descente ou en freinage ?",
   "pourquoi": "Les contractions excentriques créent des microlésions musculaires qui guérissent en quelques jours.",
   "comment": "Le médecin fait décrire l'effort, vérifie que les urines restent claires et que la force est normale.",
   "oui": "dx:doms", "non": "imp:myalgies", "lo": "courbatures", "ln": "aucun profil"},
 # É3D
 "q_ppr": {"e": "E3D", "q": "Après 50 ans, des douleurs des épaules et des hanches s'accompagnent-elles d'une raideur matinale et d'une CRP élevée ?",
   "pourquoi": "Une inflammation des bourses et des gaines des ceintures provoque raideur et douleur, très sensibles à la prednisone.",
   "comment": "Le médecin teste l'élévation des bras, dose CRP et VS et vérifie l'absence de signes de Horton.",
   "oui": "dx:ppr", "non": "q_fibro", "lo": "pseudopolyarthrite", "ln": "CRP normale"},
 "q_fibro": {"e": "E3D", "q": "Les douleurs diffuses durent-elles depuis plus de trois mois, avec fatigue et sommeil non réparateur, alors que le bilan est normal ?",
   "pourquoi": "Une sensibilisation centrale de la douleur explique la fibromyalgie, diagnostic posé après un bilan normal.",
   "comment": "Le médecin vérifie que CRP, CK et TSH sont normales et évalue l'extension de la douleur et le sommeil.",
   "oui": "dx:fibromyalgie", "non": "imp:myalgies", "lo": "fibromyalgie", "ln": "aucun profil"},
}

IMPASSES = {
 "myalgies": {"titre": "Aucun profil ne se confirme", "texte": "Le médecin dose CRP, CK, TSH, créatinine et calcium, relit les médicaments et revoit le patient."},
}

SORTIES = {
 "ppr": [{"q": "Une céphalée, une claudication de la mâchoire ou un trouble visuel apparaissent-ils ?", "vers": "q_horton", "pourquoi": "La maladie de Horton accompagne souvent la pseudopolyarthrite."}],
 "virale": [{"q": "La fièvre persiste-t-elle plus d'une semaine, ou un souffle apparaît-il ?", "vers": "q_souffle", "pourquoi": "Une endocardite peut se cacher derrière une virose apparente."}],
 "fibromyalgie": [{"q": "Une faiblesse ou des CK élevées apparaissent-elles ?", "vers": "q_faiblesse", "pourquoi": "Une atteinte musculaire réelle exclut la fibromyalgie."}],
 "doms": [{"q": "Les urines deviennent-elles foncées ?", "vers": "q_rhabdo", "pourquoi": "Un effort intense peut provoquer une rhabdomyolyse."}],
 "statine": [{"q": "Les CK restent-elles élevées plusieurs semaines après l'arrêt de la statine ?", "vers": "q_proximale", "pourquoi": "Une myopathie nécrosante auto-immune peut suivre une statine."}],
}
