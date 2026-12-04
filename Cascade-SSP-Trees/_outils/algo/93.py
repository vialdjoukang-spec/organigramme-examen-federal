SSP = (93, "S6.8")
# Algorithme décisionnel du SSP S6.8 (plaintes concernant les ongles) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence", "but": "Le médecin élimine d'abord l'endocardite, l'ischémie digitale et le phlegmon des gaines, qui tuent ou font perdre le doigt.", "entree": "q_endo"},
 {"id": "E2", "n": "É2", "titre": "Classer l'atteinte unguéale", "but": "Le médecin sépare la pigmentation, la lésion locale d'un seul ongle, le changement de forme de tous les ongles et l'altération de la tablette.", "entree": "q_pigment"},
 {"id": "E3A", "n": "É3A", "titre": "Ongle pigmenté", "but": "Le médecin exclut d'abord un mélanome, puis un hématome, avant de conclure à une mélanonychie bénigne.", "entree": "q_hutchinson"},
 {"id": "E3B", "n": "É3B", "titre": "Lésion locale d'un seul doigt", "but": "Le médecin cherche un carcinome, puis une cause mécanique ou inflammatoire du repli.", "entree": "q_cec"},
 {"id": "E3C", "n": "É3C", "titre": "Tablette altérée", "but": "Le médecin distingue le lichen, le psoriasis, la mycose et l'onycholyse.", "entree": "q_lichen"},
 {"id": "E3D", "n": "É3D", "titre": "Forme de tous les ongles modifiée", "but": "Le médecin lit dans la forme des ongles une maladie générale, pulmonaire, cardiaque ou carentielle.", "entree": "q_baguette"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence ne se dessine : le médecin classe l'atteinte unguéale.",
 "E2>E3A": "L'ongle porte une bande ou une tache pigmentée : le médecin exclut d'abord un mélanome.",
 "E2>E3B": "Un seul doigt porte une lésion locale : le médecin exclut d'abord un carcinome.",
 "E2>E3C": "La tablette est altérée sans changement global de forme : le médecin cherche une dermatose ou une mycose.",
 "E2>E3D": "Tous les ongles changent de forme : le médecin cherche une maladie générale.",
 "E3B>E3C": "Aucune lésion locale ne se confirme : le médecin examine la tablette elle-même.",
}

Q = {
 # É1
 "q_endo": {"e": "E1", "q": "Des hémorragies en flammèche proximales s'accompagnent-elles de fièvre ou d'un souffle cardiaque ?",
   "pourquoi": "Des micro-emboles septiques venus d'une valve infectée se logent sous l'ongle, et l'endocardite tue sans traitement.",
   "comment": "Le médecin ausculte le cœur, cherche d'autres signes emboliques, prélève trois paires d'hémocultures et demande une échocardiographie ; un AVC embolique d'endocardite contre-indique la thrombolyse.",
   "oui": "dx:endocardite", "non": "q_ischemie", "lo": "flammèches fébriles", "ln": "pas de fièvre"},
 "q_ischemie": {"e": "E1", "q": "Un doigt est-il froid, pâle ou noir, alors que les pouls du poignet sont conservés ?",
   "pourquoi": "Une occlusion des petites artères digitales par embole, vascularite ou thrombose menace le doigt en quelques heures.",
   "comment": "Le médecin palpe les pouls radial et ulnaire, teste le remplissage capillaire et recherche une cardiopathie emboligène, un geste artériel récent ou un SAPL.",
   "oui": "dx:ischemie", "non": "q_kanavel", "lo": "doigt ischémique", "ln": "doigt perfusé"},
 "q_kanavel": {"e": "E1", "q": "Le doigt présente-t-il une collection purulente pulsatile, ou est-il gonflé, en crochet et douloureux à l'extension passive et sur le trajet de la gaine ?",
   "pourquoi": "Le pus sous pression dans la gaine des fléchisseurs nécrose le tendon, et l'antibiotique seul ne suffit pas.",
   "comment": "Le médecin recherche les quatre signes de Kanavel et adresse le patient au chirurgien de la main pour un lavage immédiat ; il fait drainer tout panaris collecté, car l'antibiotique seul favorise la nécrose tendineuse.",
   "oui": "dx:phlegmon", "non": "q_pigment", "lo": "collection ou Kanavel", "ln": "doigt indemne"},
 # É2
 "q_pigment": {"e": "E2", "q": "L'ongle présente-t-il une bande ou une tache brune, noire ou rouge-noir ?",
   "pourquoi": "Une pigmentation unguéale peut révéler un mélanome, qu'aucun autre signe ne trahit à ce stade.",
   "comment": "Le médecin examine l'ongle au dermatoscope et mesure la largeur de la bande.",
   "oui": "q_hutchinson", "non": "q_local", "lo": "pigmentation", "ln": "pas de pigment"},
 "q_local": {"e": "E2", "q": "La plainte touche-t-elle un seul doigt avec une lésion du repli, du bord ou du lit de l'ongle ?",
   "pourquoi": "Une lésion unidactylienne relève d'une cause locale, mécanique, infectieuse ou tumorale.",
   "comment": "Le médecin compare tous les ongles et palpe les replis.",
   "oui": "q_cec", "non": "q_forme", "lo": "un seul doigt", "ln": "plusieurs ongles"},
 "q_forme": {"e": "E2", "q": "Tous les ongles changent-ils de forme (bombés, en cuillère ou striés en travers) ?",
   "pourquoi": "Une modification de forme sur tous les doigts trahit une maladie générale et non une atteinte locale.",
   "comment": "Le médecin regarde les doigts de profil et compare mains et pieds.",
   "oui": "q_baguette", "non": "q_lichen", "lo": "forme globale", "ln": "tablette seule"},
 # É3A
 "q_hutchinson": {"e": "E3A", "q": "La bande est-elle unique, large de plus de 3 mm, polychrome, élargie vers la base ou débordant sur la peau du repli ?",
   "pourquoi": "Le signe de Hutchinson et l'élargissement traduisent une prolifération mélanocytaire maligne de la matrice.",
   "comment": "Le médecin mesure la bande, regarde le repli au dermatoscope et adresse pour une biopsie matricielle.",
   "oui": "dx:melanome", "non": "q_trauma", "lo": "bande suspecte", "ln": "bande régulière"},
 "q_trauma": {"e": "E3A", "q": "La tache rouge-noir est-elle apparue après un traumatisme et avance-t-elle avec la pousse de l'ongle ?",
   "pourquoi": "Le sang sous l'ongle migre avec la tablette, alors qu'un pigment matriciel reste fixe.",
   "comment": "Le médecin marque la limite proximale et la revoit après quelques semaines ; il trépane un hématome récent et douloureux.",
   "oui": "dx:hematome", "non": "q_bandes", "lo": "hématome", "ln": "pas de traumatisme"},
 "q_bandes": {"e": "E3A", "q": "Les bandes sont-elles multiples, fines et régulières chez un sujet à peau foncée ?",
   "pourquoi": "Une activation mélanocytaire ethnique touche souvent plusieurs ongles de façon symétrique et bénigne.",
   "comment": "Le médecin compte les ongles atteints, photographie les bandes et organise une surveillance.",
   "oui": "dx:naevus", "non": "imp:pigment", "lo": "bandes multiples", "ln": "aucun profil"},
 # É3B
 "q_cec": {"e": "E3B", "q": "Une lésion verruqueuse ou une onycholyse d'un seul doigt résiste-t-elle aux traitements depuis des mois ?",
   "pourquoi": "Le carcinome épidermoïde sous-unguéal, souvent lié au HPV, imite une verrue ou une mycose.",
   "comment": "Le médecin adresse pour une biopsie profonde du lit unguéal.",
   "oui": "dx:cec", "non": "q_incarne", "lo": "lésion résistante", "ln": "lésion récente"},
 "q_incarne": {"e": "E3B", "q": "Le bord latéral de l'ongle du gros orteil s'enfonce-t-il dans un bourrelet rouge et douloureux ?",
   "pourquoi": "Un ongle coupé trop court ou une chaussure serrée enfonce le bord dans la peau, qui s'enflamme et bourgeonne.",
   "comment": "Le médecin examine le gros orteil, recherche un bourgeon et propose soins conservateurs puis phénolisation.",
   "oui": "dx:incarne", "non": "q_paro", "lo": "bord enfoncé", "ln": "bord libre"},
 "q_paro": {"e": "E3B", "q": "Le repli proximal est-il gonflé et sans cuticule chez une personne qui a souvent les mains mouillées ?",
   "pourquoi": "L'humidité répétée détruit la cuticule et entretient une inflammation chronique du repli.",
   "comment": "Le médecin interroge sur la profession et examine la cuticule de chaque doigt.",
   "oui": "dx:paronychie", "non": "q_lichen", "lo": "repli gonflé", "ln": "repli normal"},
 # É3C
 "q_lichen": {"e": "E3C", "q": "Les ongles s'amincissent-ils avec des stries longitudinales ou une soudure du repli au lit de l'ongle (ptérygion) ?",
   "pourquoi": "Le lichen plan détruit la matrice et laisse une perte définitive de l'ongle s'il n'est pas traité vite.",
   "comment": "Le médecin regarde les ongles de profil et examine la bouche et la peau à la recherche d'un lichen.",
   "oui": "dx:lichen", "non": "q_psoriasis", "lo": "amincissement", "ln": "ongle épais"},
 "q_psoriasis": {"e": "E3C", "q": "Les ongles présentent-ils des dépressions ponctuées ou des taches saumonées, avec un psoriasis cutané ou articulaire ?",
   "pourquoi": "Le psoriasis atteint la matrice et le lit de l'ongle et accompagne souvent une arthrite.",
   "comment": "Le médecin cherche des plaques sur les coudes, le cuir chevelu et le pli interfessier, et interroge sur les douleurs articulaires.",
   "oui": "dx:psoriasis", "non": "q_mycose", "lo": "dépressions ponctuées", "ln": "pas de psoriasis"},
 "q_mycose": {"e": "E3C", "q": "L'ongle est-il épaissi, jaunâtre, avec une hyperkératose qui s'effrite sous la tablette ?",
   "pourquoi": "Un dermatophyte envahit le lit de l'ongle par le bord libre et l'épaissit.",
   "comment": "Le médecin prélève des débris sous-unguéaux pour examen direct et culture avant tout traitement.",
   "oui": "dx:mycose", "non": "q_onycholyse", "lo": "ongle épaissi", "ln": "ongle fin"},
 "q_onycholyse": {"e": "E3C", "q": "La tablette se décolle-t-elle du lit à partir du bord libre ?",
   "pourquoi": "Un décollement distal traduit un traumatisme, une hyperthyroïdie ou une photosensibilisation médicamenteuse.",
   "comment": "Le médecin dose la TSH, revoit les médicaments photosensibilisants et interroge sur les gestes répétés.",
   "oui": "dx:onycholyse", "non": "imp:tablette", "lo": "décollement distal", "ln": "aucun profil"},
 # É3D
 "q_baguette": {"e": "E3D", "q": "Les doigts sont-ils en baguette de tambour, avec un angle de l'ongle effacé ?",
   "pourquoi": "Une hypoxie chronique ou un cancer pulmonaire stimulent la prolifération des tissus de la pulpe.",
   "comment": "Le médecin recherche le signe de Schamroth et demande une imagerie thoracique chez un fumeur.",
   "oui": "dx:hippocratisme", "non": "q_cuillere", "lo": "baguette de tambour", "ln": "angle normal"},
 "q_cuillere": {"e": "E3D", "q": "Les ongles sont-ils en cuillère, ou présentent-ils des sillons transversaux sur plusieurs doigts ?",
   "pourquoi": "La carence en fer amincit l'ongle, et un stress systémique arrête la pousse de tous les ongles au même moment.",
   "comment": "Le médecin dose la ferritine, cherche un saignement digestif occulte après 50 ans et date l'événement à partir de la distance du sillon à la cuticule.",
   "oui": "dx:koilonychie", "non": "imp:tablette", "lo": "cuillère ou sillons", "ln": "aucun profil"},
}

IMPASSES = {
 "pigment": {"titre": "La pigmentation reste inexpliquée", "texte": "Le médecin photographie l'ongle, le revoit après trois mois et adresse au dermatologue toute bande unique qui change."},
 "tablette": {"titre": "Aucune cause unguéale ne se confirme", "texte": "Le médecin fait un prélèvement mycologique, dose TSH et ferritine et adresse au dermatologue pour une biopsie si l'atteinte persiste."},
}

SORTIES = {
 "hematome": [{"q": "La tache reste-t-elle fixe malgré la pousse de l'ongle ?", "vers": "q_hutchinson", "pourquoi": "Un pigment qui ne migre pas n'est pas du sang et impose d'exclure un mélanome."}],
 "naevus": [{"q": "Une bande unique s'élargit-elle ou change-t-elle de couleur ?", "vers": "q_hutchinson", "pourquoi": "Une évolution récente impose la biopsie matricielle."}],
 "mycose": [{"q": "Le prélèvement est-il négatif sur un seul doigt qui ne guérit pas ?", "vers": "q_cec", "pourquoi": "Un carcinome sous-unguéal peut imiter une mycose."}],
 "paronychie": [{"q": "Le doigt devient-il chaud, gonflé et douloureux le long de la gaine ?", "vers": "q_kanavel", "pourquoi": "Une infection qui gagne la gaine impose le chirurgien."}],
 "onycholyse": [{"q": "Un seul doigt reste-t-il atteint avec une lésion verruqueuse qui résiste ?", "vers": "q_cec", "pourquoi": "Une onycholyse unidactylienne rebelle impose d'exclure un carcinome épidermoïde."}],
}
