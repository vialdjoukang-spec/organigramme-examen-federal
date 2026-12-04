SSP = (90, "S6.5")
# Algorithme décisionnel du SSP S6.5 (ictère) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord l'angiocholite grave, l'insuffisance hépatique aiguë, l'hémolyse massive et le Budd-Chiari, qui tuent en quelques heures.", "entree": "q_angio"},
 {"id": "E2", "n": "É2", "titre": "Classer l'ictère selon l'âge, la bilirubine et les voies biliaires", "but": "Le médecin isole le nouveau-né, puis sépare l'ictère à bilirubine libre, l'ictère obstructif et l'ictère hépatocellulaire.", "entree": "q_nne"},
 {"id": "E3A", "n": "É3A", "titre": "Ictère du nouveau-né et du nourrisson", "but": "Le médecin repère l'atrésie des voies biliaires, qui ne tolère aucun retard, avant de conclure à un ictère physiologique.", "entree": "q_atresie"},
 {"id": "E3B", "n": "É3B", "titre": "Ictère à bilirubine libre", "but": "Le médecin sépare l'hémolyse du syndrome de Gilbert.", "entree": "q_aha"},
 {"id": "E3C", "n": "É3C", "titre": "Ictère obstructif à voies biliaires dilatées", "but": "Le médecin distingue le calcul de la tumeur.", "entree": "q_colique"},
 {"id": "E3D", "n": "É3D", "titre": "Ictère hépatocellulaire ou cholestase sans dilatation", "but": "Le médecin cherche une infection, un toxique, une cirrhose, un virus ou une cholangite chronique.", "entree": "q_weil"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe l'ictère selon l'âge, la bilirubine et l'état des voies biliaires.",
 "E2>E3A": "L'ictère touche un nouveau-né ou un nourrisson : le médecin cherche d'abord une cholestase.",
 "E2>E3B": "La bilirubine libre domine : le médecin cherche une hémolyse avant de conclure à un Gilbert.",
 "E2>E3C": "Les voies biliaires sont dilatées : le médecin cherche l'obstacle.",
 "E2>E3D": "Les voies biliaires sont fines : le médecin cherche une atteinte du foie lui-même.",
}

Q = {
 # É1
 "q_angio": {"e": "E1", "q": "L'ictère s'accompagne-t-il de fièvre et d'une douleur de l'hypochondre droit ?",
   "pourquoi": "La triade de Charcot signe une infection de la bile sous pression, qui passe vite dans le sang et provoque un choc septique.",
   "comment": "Le médecin palpe l'hypochondre droit, prend la température et la pression, prélève des hémocultures, débute l'antibiotique IV dans l'heure et organise le drainage biliaire.",
   "oui": "dx:angiocholite", "non": "q_fulminante", "lo": "triade de Charcot", "ln": "pas de triade"},
 "q_fulminante": {"e": "E1", "q": "L'ictère s'accompagne-t-il d'une confusion, d'un astérixis ou d'un TP inférieur à 50 % ?",
   "pourquoi": "Un foie qui ne synthétise plus les facteurs de coagulation ni ne détoxifie l'ammoniaque menace la vie et peut exiger une greffe.",
   "comment": "Le médecin cherche un astérixis bras tendus, teste l'orientation et dose TP ou INR, glycémie et ammoniémie.",
   "oui": "dx:fulminante", "non": "q_hemolyse", "lo": "encéphalopathie", "ln": "conscience normale"},
 "q_hemolyse": {"e": "E1", "q": "Les urines sont-elles rouges ou noires, avec une bandelette positive pour le sang mais sans hématies au microscope ?",
   "pourquoi": "Une hémolyse intravasculaire massive libère de l'hémoglobine qui bouche les tubules rénaux.",
   "comment": "Le médecin fait une bandelette urinaire, un sédiment, un hémogramme et un frottis, et recherche une fève, un médicament ou un paludisme.",
   "oui": "dx:hemolyse", "non": "q_budd", "lo": "hémoglobinurie", "ln": "urines claires"},
 "q_budd": {"e": "E1", "q": "Une hépatomégalie douloureuse s'accompagne-t-elle d'une ascite d'apparition brutale ?",
   "pourquoi": "Une thrombose des veines sus-hépatiques bloque la sortie du sang du foie et le nécrose.",
   "comment": "Le médecin palpe le foie, recherche une matité déclive et demande un Doppler hépatique en urgence.",
   "oui": "dx:budd", "non": "q_nne", "lo": "ascite brutale", "ln": "pas d'ascite"},
 # É2
 "q_nne": {"e": "E2", "q": "Le patient est-il un nouveau-né ou un nourrisson ?",
   "pourquoi": "L'ictère du nouveau-né obéit à une physiologie propre, et une cholestase à cet âge exige une chirurgie précoce.",
   "comment": "Le médecin note l'âge en jours, le mode d'alimentation et la couleur des selles et des urines.",
   "oui": "q_atresie", "non": "q_libre", "lo": "nouveau-né", "ln": "enfant ou adulte"},
 "q_libre": {"e": "E2", "q": "La bilirubine est-elle surtout libre, avec des urines claires et des enzymes hépatiques normales ?",
   "pourquoi": "Un excès de bilirubine libre vient d'une production accrue ou d'une conjugaison faible, et non du foie ou des voies biliaires.",
   "comment": "Le médecin dose la bilirubine totale et conjuguée, les transaminases, les PAL et les GGT.",
   "oui": "q_aha", "non": "q_dilat", "lo": "bilirubine libre", "ln": "bilirubine conjuguée"},
 "q_dilat": {"e": "E2", "q": "L'échographie montre-t-elle des voies biliaires dilatées ?",
   "pourquoi": "Une dilatation prouve un obstacle en aval, alors que des voies fines désignent une maladie du foie.",
   "comment": "Le médecin demande une échographie abdominale et mesure le calibre de la voie biliaire principale.",
   "oui": "q_colique", "non": "q_weil", "lo": "voies dilatées", "ln": "voies fines"},
 # É3A
 "q_atresie": {"e": "E3A", "q": "L'ictère persiste-t-il au-delà de 14 jours avec des selles décolorées ou des urines foncées ?",
   "pourquoi": "L'atrésie des voies biliaires détruit le foie, et l'intervention de Kasai réussit d'autant mieux qu'elle est précoce.",
   "comment": "Le médecin compare les selles à la carte colorimétrique et dose la bilirubine conjuguée.",
   "oui": "dx:atresie", "non": "q_physio", "lo": "cholestase", "ln": "selles colorées"},
 "q_physio": {"e": "E3A", "q": "L'ictère est-il apparu après 24 heures de vie chez un nouveau-né qui boit bien et prend du poids ?",
   "pourquoi": "Le nouveau-né détruit ses globules fœtaux et conjugue encore mal la bilirubine, ce qui donne un ictère transitoire.",
   "comment": "Le médecin mesure la bilirubine transcutanée et la reporte sur les courbes de photothérapie selon l'âge en heures.",
   "oui": "dx:neonatal", "non": "imp:neonatal", "lo": "ictère physiologique", "ln": "ictère précoce"},
 # É3B
 "q_aha": {"e": "E3B", "q": "L'hémogramme montre-t-il une anémie avec réticulocytes et LDH élevés et haptoglobine effondrée ?",
   "pourquoi": "La destruction des globules rouges libère LDH et bilirubine, consomme l'haptoglobine et stimule la moelle.",
   "comment": "Le médecin dose hémoglobine, réticulocytes, LDH, haptoglobine et fait un test de Coombs direct.",
   "oui": "dx:aha", "non": "q_gilbert", "lo": "hémolyse", "ln": "hémogramme normal"},
 "q_gilbert": {"e": "E3B", "q": "La bilirubine libre augmente-t-elle modérément au jeûne ou lors d'une infection, avec un bilan hépatique normal ?",
   "pourquoi": "Une baisse génétique de la glucuronyl-transférase limite la conjugaison sans aucune lésion du foie.",
   "comment": "Le médecin vérifie l'hémogramme, les transaminases et la répétition des épisodes, et rassure le patient.",
   "oui": "dx:gilbert", "non": "imp:libre", "lo": "jeûne", "ln": "aucun profil"},
 # É3C
 "q_colique": {"e": "E3C", "q": "L'ictère a-t-il suivi une douleur de colique hépatique ?",
   "pourquoi": "Un calcul migré dans la voie biliaire principale provoque une douleur puis un ictère fluctuant.",
   "comment": "Le médecin fait décrire la douleur et demande une bili-IRM ou une écho-endoscopie si l'échographie ne voit pas le calcul.",
   "oui": "dx:lithiase", "non": "q_nu", "lo": "colique", "ln": "ictère indolore"},
 "q_nu": {"e": "E3C", "q": "L'ictère est-il progressif et indolore, avec prurit, amaigrissement ou grosse vésicule palpable ?",
   "pourquoi": "Une tumeur de la tête du pancréas ou des voies biliaires comprime lentement le cholédoque et dilate la vésicule en amont.",
   "comment": "Le médecin palpe la vésicule (signe de Courvoisier), pèse le patient et demande un scanner pancréatique et le CA 19-9.",
   "oui": "dx:cancer", "non": "imp:obstructif", "lo": "ictère nu", "ln": "aucun profil"},
 # É3D
 "q_weil": {"e": "E3D", "q": "L'ictère est-il fébrile avec une insuffisance rénale après un contact avec l'eau douce ou les rongeurs ?",
   "pourquoi": "Les leptospires atteignent à la fois le foie, le rein et les vaisseaux, et l'antibiotique précoce réduit la mortalité.",
   "comment": "Le médecin interroge sur la baignade, le canoë ou le travail agricole et dose la créatinine et la PCR leptospire.",
   "oui": "dx:weil", "non": "q_dili", "lo": "exposition hydrique", "ln": "pas d'exposition"},
 "q_dili": {"e": "E3D", "q": "Le patient a-t-il pris du paracétamol en excès, de l'amoxicilline-clavulanate, un autre médicament récent ou une phytothérapie ?",
   "pourquoi": "Les médicaments et les plantes sont une cause fréquente d'hépatite, et l'arrêt du produit fait souvent guérir.",
   "comment": "Le médecin dresse la liste de tous les produits des trois derniers mois dose la paracétamolémie si une prise excessive est possible et débute la N-acétylcystéine sans attendre si la prise est massive ou d'horaire inconnu.",
   "oui": "dx:dili", "non": "q_cirrhose", "lo": "produit suspect", "ln": "aucun produit"},
 "q_cirrhose": {"e": "E3D", "q": "Le patient a-t-il une cirrhose connue ou des signes d'hépatopathie chronique (angiomes stellaires, ascite, érythrose palmaire) ?",
   "pourquoi": "Un ictère chez un cirrhotique signale une décompensation, souvent déclenchée par une infection, l'alcool ou une hémorragie.",
   "comment": "Le médecin recherche les stigmates d'hépatopathie, ponctionne l'ascite et calcule le score de Child-Pugh.",
   "oui": "dx:cirrhose", "non": "q_virale", "lo": "cirrhose", "ln": "foie antérieur sain"},
 "q_virale": {"e": "E3D", "q": "Les transaminases dépassent-elles 10 fois la normale ?",
   "pourquoi": "Une cytolyse massive oriente vers une hépatite aiguë, virale le plus souvent.",
   "comment": "Le médecin dose les transaminases et demande les sérologies de l'hépatite A, B et E.",
   "oui": "dx:virale", "non": "q_csp", "lo": "cytolyse massive", "ln": "cytolyse modérée"},
 "q_csp": {"e": "E3D", "q": "Une cholestase chronique s'accompagne-t-elle d'une MICI, de prurit ou d'anticorps antimitochondries ?",
   "pourquoi": "Une inflammation auto-immune détruit lentement les petits ou les grands canaux biliaires.",
   "comment": "Le médecin dose PAL et GGT, les anticorps antimitochondries et demande une bili-IRM.",
   "oui": "dx:csp", "non": "imp:hepatique", "lo": "cholangite chronique", "ln": "aucun profil"},
}

IMPASSES = {
 "neonatal": {"titre": "L'ictère du nouveau-né n'est pas physiologique", "texte": "Le médecin traite un ictère apparu avant 24 heures comme une hémolyse : il dose bilirubine, groupe sanguin et Coombs direct, et adresse l'enfant en néonatologie."},
 "libre": {"titre": "Aucune cause d'hyperbilirubinémie libre ne se confirme", "texte": "Le médecin répète le bilan à distance et recherche une résorption d'hématome ou une érythropoïèse inefficace."},
 "obstructif": {"titre": "L'obstacle reste inexpliqué", "texte": "Le médecin demande une bili-IRM ou une écho-endoscopie et recherche une pancréatite auto-immune à IgG4."},
 "hepatique": {"titre": "Aucune cause hépatocellulaire ne se confirme", "texte": "Le médecin complète par les autoanticorps de l'hépatite auto-immune, la céruloplasmine, la ferritine et adresse le patient en hépatologie pour une éventuelle biopsie."},
}

SORTIES = {
 "gilbert": [{"q": "L'hémoglobine baisse-t-elle ou les réticulocytes montent-ils ?", "vers": "q_aha", "pourquoi": "Une hémolyse se cache parfois derrière un Gilbert présumé."}],
 "virale": [{"q": "Le TP baisse-t-il ou une confusion apparaît-elle ?", "vers": "q_fulminante", "pourquoi": "Une hépatite virale peut évoluer vers une insuffisance hépatique aiguë."}],
 "lithiase": [{"q": "Une fièvre ou des frissons apparaissent-ils ?", "vers": "q_angio", "pourquoi": "Un calcul enclavé s'infecte et provoque une angiocholite."}],
 "neonatal": [{"q": "L'ictère dure-t-il plus de 14 jours ou les selles se décolorent-elles ?", "vers": "q_atresie", "pourquoi": "Le médecin dose alors la bilirubine conjuguée pour ne pas manquer une atrésie."}],
 "dili": [{"q": "Une confusion ou une baisse du TP apparaissent-elles ?", "vers": "q_fulminante", "pourquoi": "Une hépatite toxique peut devenir fulminante et impose la N-acétylcystéine."}],
}
