SSP = (199, "O3.5")
# Algorithme décisionnel du SSP O3.5 (escarres).
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord la fasciite nécrosante, le sepsis et l'hémorragie, qui tuent en quelques heures, avant de regarder la plaie elle-même.", "entree": "q_fasciite"},
 {"id": "E2", "n": "É2", "titre": "Classer la lésion : mécanisme et profondeur", "but": "Le médecin vérifie d'abord que la pression explique la plaie, puis juge si la peau est ouverte et jusqu'où, car chaque profil ouvre son propre étage.", "entree": "q_mecanisme"},
 {"id": "E3A", "n": "É3A", "titre": "Plaie profonde ou chronique compliquée", "but": "Le médecin cherche une atteinte osseuse ou une transformation maligne dans une plaie profonde ou ancienne.", "entree": "q_stade4"},
 {"id": "E3B", "n": "É3B", "titre": "Ulcère d'un autre mécanisme", "but": "Le médecin sépare un ulcère ischémique, inflammatoire ou neuropathique d'une escarre, car le traitement diffère radicalement.", "entree": "q_arteriel"},
 {"id": "E3C", "n": "É3C", "titre": "Lésion sur peau intacte", "but": "Le médecin distingue une lésion profonde cachée, une marque de dispositif, un stade 1 et une dermite d'incontinence.", "entree": "q_dtpi"},
 {"id": "E3D", "n": "É3D", "titre": "Escarre ouverte superficielle ou intermédiaire", "but": "Le médecin classe la plaie ouverte en stade 2 ou 3 pour adapter les pansements et la décharge.", "entree": "q_stade3"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin vérifie maintenant le mécanisme de la plaie et sa profondeur.",
 "E2>E3A": "La plaie atteint les plans profonds ou dure depuis des mois : le médecin cherche une ostéite ou un cancer.",
 "E2>E3B": "La plaie ne siège pas sur un appui typique ou résiste à la décharge : le médecin cherche un autre mécanisme.",
 "E2>E3C": "La peau reste intacte : le médecin distingue une lésion profonde cachée d'une atteinte superficielle.",
 "E2>E3D": "La peau est ouverte sans atteindre les plans profonds : le médecin détermine le stade.",
}

Q = {
 # É1
 "q_fasciite": {"e": "E1", "q": "La rougeur s'étend-elle en quelques heures, avec une douleur disproportionnée, une crépitation ou des bulles hémorragiques ?",
   "pourquoi": "Une infection nécrosante progresse le long des fascias plus vite que la peau ne le montre ; seul le débridement chirurgical précoce sauve le patient.",
   "comment": "Le médecin délimite la rougeur au stylo, palpe à la recherche d'une crépitation, dose les lactates et appelle le chirurgien en urgence.",
   "oui": "dx:fasciite", "non": "q_sepsis", "lo": "nécrose extensive", "ln": "pas d'extension"},
 "q_sepsis": {"e": "E1", "q": "Le patient présente-t-il une fièvre ou une hypothermie avec hypotension, confusion ou lactates élevés ?",
   "pourquoi": "Une escarre infectée ensemence le sang ; le sepsis exige le traitement de la première heure.",
   "comment": "Le médecin mesure pression, fréquence et conscience, dose les lactates, prélève les hémocultures et débute l'antibiothérapie IV.",
   "oui": "dx:sepsis", "non": "q_hemorragie", "lo": "sepsis", "ln": "stable"},
 "q_hemorragie": {"e": "E1", "q": "La plaie saigne-t-elle activement, avec une chute de l'hémoglobine ou une instabilité ?",
   "pourquoi": "Un bourgeon fragile ou une artère érodée peuvent saigner abondamment, surtout sous anticoagulant.",
   "comment": "Le médecin comprime la plaie, mesure la pression et l'hémoglobine, revoit les anticoagulants et organise l'hémostase.",
   "oui": "dx:hemorragie", "non": "q_mecanisme", "lo": "saignement actif", "ln": "pas de saignement"},
 # É2
 "q_mecanisme": {"e": "E2", "q": "La plaie siège-t-elle au pied ou à la jambe hors d'un appui typique, ou s'aggrave-t-elle malgré une décharge correcte ?",
   "pourquoi": "Une plaie qui ne répond pas à la pression relève souvent d'une ischémie, d'une neuropathie ou d'une inflammation.",
   "comment": "Le médecin repère le siège exact, demande si la décharge est réellement appliquée et palpe les pouls.",
   "oui": "q_arteriel", "non": "q_ouverte", "lo": "autre mécanisme", "ln": "pression en cause"},
 "q_ouverte": {"e": "E2", "q": "La peau est-elle ouverte ?",
   "pourquoi": "Une peau intacte et une peau ouverte relèvent de stades et de soins différents.",
   "comment": "Le médecin inspecte la lésion après nettoyage, sous bon éclairage.",
   "oui": "q_profonde", "non": "q_dtpi", "lo": "peau ouverte", "ln": "peau intacte"},
 "q_profonde": {"e": "E2", "q": "La plaie atteint-elle l'os, le tendon ou le muscle, ou dure-t-elle depuis plusieurs mois ?",
   "pourquoi": "Une plaie profonde ou ancienne expose à l'ostéite et, rarement, au cancer ; elle demande un bilan propre.",
   "comment": "Le médecin explore la plaie avec une sonde stérile et date son apparition.",
   "oui": "q_stade4", "non": "q_stade3", "lo": "profonde ou ancienne", "ln": "plan superficiel"},
 # É3A
 "q_stade4": {"e": "E3A", "q": "L'os, le tendon ou le muscle sont-ils visibles ou palpables au fond de la plaie ?",
   "pourquoi": "Une perte tissulaire totale définit le stade 4 et expose l'os à l'infection.",
   "comment": "Le médecin explore la plaie avec une sonde stérile et cherche un contact osseux.",
   "oui": "q_osteo", "non": "q_marjolin", "lo": "plans profonds", "ln": "pas d'exposition"},
 "q_osteo": {"e": "E3A", "q": "Le contact osseux s'accompagne-t-il de fièvre, d'une CRP élevée ou d'un écoulement persistant ?",
   "pourquoi": "Une infection de l'os sous-jacent empêche la cicatrisation et demande une antibiothérapie prolongée guidée par la biopsie.",
   "comment": "Le médecin dose la CRP, demande une IRM et une biopsie osseuse pour culture.",
   "oui": "dx:osteomyelite", "non": "dx:stade4", "lo": "ostéite", "ln": "os sain"},
 "q_marjolin": {"e": "E3A", "q": "La plaie ancienne présente-t-elle un bourgeon exubérant, des bords surélevés ou une résistance à des soins bien conduits ?",
   "pourquoi": "Une plaie chronique peut dégénérer en carcinome épidermoïde, qui donne des métastases.",
   "comment": "Le médecin réalise des biopsies multiples des bords et du fond.",
   "oui": "dx:marjolin", "non": "imp:chronique", "lo": "aspect atypique", "ln": "aspect banal"},
 # É3B
 "q_arteriel": {"e": "E3B", "q": "Le pied est-il froid, avec des pouls absents ou une nécrose sèche du talon ou des orteils ?",
   "pourquoi": "Une ischémie critique empêche toute cicatrisation ; le débridement sans revascularisation aggrave la nécrose.",
   "comment": "Le médecin palpe les pouls, mesure l'index de pression systolique et adresse en angiologie avant tout débridement.",
   "oui": "dx:arteriel", "non": "q_pyoderma", "lo": "ischémie", "ln": "pouls présents"},
 "q_pyoderma": {"e": "E3B", "q": "L'ulcère s'aggrave-t-il après chaque parage, avec des bords violacés et décollés ?",
   "pourquoi": "Une inflammation neutrophilique s'aggrave au moindre traumatisme ; le débridement est interdit.",
   "comment": "Le médecin recherche une maladie inflammatoire de l'intestin ou une hémopathie et adresse en dermatologie pour biopsie.",
   "oui": "dx:pyoderma", "non": "q_mpp", "lo": "pathergie", "ln": "aucune pathergie"},
 "q_mpp": {"e": "E3B", "q": "Un diabétique présente-t-il un ulcère indolore sous une tête métatarsienne ?",
   "pourquoi": "Une neuropathie supprime la douleur et laisse l'appui détruire la peau.",
   "comment": "Le médecin teste la sensibilité au monofilament, recherche un contact osseux et organise la décharge du pied.",
   "oui": "dx:mpp", "non": "imp:atypique", "lo": "neuropathique", "ln": "sensibilité normale"},
 # É3C
 "q_dtpi": {"e": "E3C", "q": "La peau intacte montre-t-elle une zone violacée, marron ou une phlyctène sanglante sur un appui ?",
   "pourquoi": "Une ischémie profonde du muscle apparaît d'abord sous une peau intacte et peut s'ouvrir en quelques jours.",
   "comment": "Le médecin palpe la zone, compare sa température et sa consistance et met en décharge absolue immédiate.",
   "oui": "dx:dtpi", "non": "q_dispositif", "lo": "zone violacée", "ln": "pas de violacé"},
 "q_dispositif": {"e": "E3C", "q": "La lésion reproduit-elle la forme d'une sonde, d'un masque, d'un plâtre ou d'un autre dispositif ?",
   "pourquoi": "Un dispositif rigide comprime la peau en continu, souvent là où le tissu est mince.",
   "comment": "Le médecin inspecte la peau sous chaque dispositif, repositionne et rembourre le matériel.",
   "oui": "dx:dispositif", "non": "q_stade1", "lo": "forme du dispositif", "ln": "aucun dispositif"},
 "q_stade1": {"e": "E3C", "q": "L'érythème sur une saillie osseuse persiste-t-il sous la pression du doigt ?",
   "pourquoi": "Un érythème qui ne blanchit pas montre que la microcirculation souffre déjà sous la peau intacte.",
   "comment": "Le médecin appuie avec le doigt ou une lame transparente et observe si la rougeur disparaît.",
   "oui": "dx:stade1", "non": "q_dai", "lo": "ne blanchit pas", "ln": "blanchit"},
 "q_dai": {"e": "E3C", "q": "La rougeur siège-t-elle dans la zone de contact des urines ou des selles, avec des bords irréguliers ?",
   "pourquoi": "L'humidité et les enzymes des selles détruisent l'épiderme sans pression ; la cause et le traitement diffèrent de l'escarre.",
   "comment": "Le médecin regarde la forme et le siège de la rougeur et met en place une protection cutanée et une gestion de l'incontinence.",
   "oui": "dx:dai", "non": "imp:peau", "lo": "macération", "ln": "zone sèche"},
 # É3D
 "q_stade3": {"e": "E3D", "q": "La plaie atteint-elle la graisse sous-cutanée, sans os ni tendon visible ?",
   "pourquoi": "Une perte tissulaire jusqu'à l'hypoderme définit le stade 3 et demande un pansement adapté à la cavité.",
   "comment": "Le médecin mesure la profondeur avec une sonde stérile et cherche un décollement.",
   "oui": "dx:stade3", "non": "q_stade2", "lo": "hypoderme atteint", "ln": "plaie superficielle"},
 "q_stade2": {"e": "E3D", "q": "La plaie se limite-t-elle à une phlyctène séreuse ou à une désépidermisation rose ?",
   "pourquoi": "Une perte limitée à l'épiderme et au derme définit le stade 2, qui cicatrise sous décharge et pansement humide.",
   "comment": "Le médecin regarde le fond de la plaie, qui reste rose et humide, sans graisse visible.",
   "oui": "dx:stade2", "non": "imp:peau", "lo": "superficielle", "ln": "aspect inclassé"},
}

IMPASSES = {
 "chronique": {"titre": "La plaie profonde reste inclassée", "texte": "Le médecin réalise un débridement prudent, une biopsie et une imagerie, puis réévalue la plaie en consultation spécialisée."},
 "atypique": {"titre": "L'ulcère reste atypique", "texte": "Le médecin adresse le patient en dermatologie pour biopsie et recherche une vascularite, une infection ou une néoplasie."},
 "peau": {"titre": "La lésion reste difficile à classer", "texte": "Le médecin met la zone en décharge, photographie la lésion et la réévalue chaque jour."},
}

SORTIES = {
 "stade1": [{"q": "La zone devient-elle violacée ou indurée ?", "vers": "q_dtpi", "pourquoi": "Une évolution violacée signe une lésion profonde cachée."}],
 "dai": [{"q": "Un érythème qui ne blanchit pas apparaît-il sur une saillie osseuse ?", "vers": "q_stade1", "pourquoi": "Une escarre peut coexister avec une dermite d'incontinence."}],
 "stade2": [{"q": "La plaie s'aggrave-t-elle malgré la décharge ?", "vers": "q_mecanisme", "pourquoi": "Une plaie qui ne répond pas fait rechercher un autre mécanisme."}],
 "stade3": [{"q": "La sonde touche-t-elle l'os ?", "vers": "q_stade4", "pourquoi": "Un contact osseux fait passer au stade 4 et rechercher une ostéite."}],
 "mpp": [{"q": "Les pouls du pied sont-ils absents ?", "vers": "q_arteriel", "pourquoi": "Une ischémie associée change le traitement du pied diabétique."}],
}
