SSP = (111, "S8.7")
# Algorithme décisionnel du SSP S8.7 (traumatismes crâniens et cérébraux) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence neurochirurgicale vitale", "but": "Le médecin mesure le Glasgow et les pupilles et recherche un engagement, un hématome qui grossit ou un cerveau ouvert, car ces lésions tuent en quelques heures.", "entree": "q_htic"},
 {"id": "E2", "n": "É2", "titre": "Classer le traumatisme selon le délai et l'imagerie", "but": "Le médecin sépare la plainte tardive, la lésion visible au scanner, la fracture et le traumatisme léger, car chaque profil a sa surveillance.", "entree": "q_tardif"},
 {"id": "E3A", "n": "É3A", "titre": "Lésion cérébrale visible au scanner", "but": "Le médecin distingue la contusion qui s'étend du sang sous-arachnoïdien, qui fait discuter un anévrisme.", "entree": "q_contusion"},
 {"id": "E3B", "n": "É3B", "titre": "Fracture du crâne et vaisseaux du cou", "but": "Le médecin recherche une fracture de la base ou de la voûte et une dissection des artères du cou.", "entree": "q_base"},
 {"id": "E3C", "n": "É3C", "titre": "Traumatisme léger sans lésion", "but": "Le médecin distingue la commotion du sportif, la plaie du scalp et le traumatisme léger qui permet le retour à domicile.", "entree": "q_sport"},
 {"id": "E3D", "n": "É3D", "titre": "Plainte tardive : hématome chronique ou syndrome persistant", "but": "Le médecin recherche un hématome qui se constitue lentement avant de retenir un syndrome post-commotionnel.", "entree": "q_hsdc"},
]

PASSAGES = {
 "E1>E2": "Le Glasgow, les pupilles et l'évolution ne montrent aucune menace immédiate : le médecin classe le traumatisme selon le délai et l'imagerie.",
 "E2>E3A": "Le scanner montre une lésion intracrânienne : le médecin précise sa nature et son évolution.",
 "E2>E3B": "Un signe de fracture apparaît : le médecin localise la fracture et pense aux artères du cou.",
 "E2>E3C": "Le traumatisme est léger et le scanner reste normal ou inutile : le médecin choisit la conduite adaptée.",
 "E2>E3D": "Les troubles sont apparus ou persistent des semaines après le choc : le médecin cherche un hématome chronique.",
}

Q = {
 # É1
 "q_htic": {"e": "E1", "q": "Le Glasgow est-il de 8 ou moins, avec une pupille dilatée d'un seul côté ou une triade de Cushing (bradycardie, hypertension, respiration irrégulière) ?",
   "pourquoi": "Une masse qui comprime le cerveau pousse le lobe temporal contre le nerf oculomoteur, et l'engagement suit de près.",
   "comment": "Le médecin mesure le Glasgow et les pupilles, intube en protégeant l'axe cervical, appelle le 144 et le neurochirurgien.",
   "oui": "dx:htic", "non": "q_hed", "lo": "engagement", "ln": "pupilles symétriques"},
 "q_hed": {"e": "E1", "q": "Le patient se dégrade-t-il après un intervalle lucide ?",
   "pourquoi": "L'artère méningée moyenne déchirée remplit l'espace extradural en quelques heures, après une période où le patient paraît bien.",
   "comment": "Le médecin répète le Glasgow et les pupilles, demande un scanner sans délai et appelle le neurochirurgien pour une craniotomie.",
   "oui": "dx:hed", "non": "q_hsda", "lo": "intervalle libre", "ln": "pas d'aggravation"},
 "q_hsda": {"e": "E1", "q": "Le scanner montre-t-il un croissant hyperdense qui franchit les sutures, chez un patient somnolent, comateux ou anticoagulé ?",
   "pourquoi": "Des veines ponts déchirées saignent sous la dure-mère, et l'anticoagulant fait grossir l'hématome.",
   "comment": "Le médecin documente l'anticoagulant, l'antagonise sans délai et demande l'avis du neurochirurgien.",
   "oui": "dx:hsda", "non": "q_lad", "lo": "hématome sous-dural", "ln": "pas de croissant"},
 "q_lad": {"e": "E1", "q": "Le patient est-il dans un coma profond dès le choc, sans intervalle libre, alors que le scanner montre peu de lésions ?",
   "pourquoi": "L'accélération et la décélération cisaillent les axones dans tout le cerveau, et le scanner les voit mal.",
   "comment": "Le médecin intube, maintient l'oxygénation et la pression, puis demande une IRM pour confirmer les lésions.",
   "oui": "dx:lad", "non": "q_embarrure", "lo": "lésions axonales", "ln": "pas de coma d'emblée"},
 "q_embarrure": {"e": "E1", "q": "Du liquide cérébrospinal ou du tissu cérébral sort-il par une plaie du scalp ?",
   "pourquoi": "Une plaie qui ouvre la dure-mère laisse entrer les germes vers le cerveau.",
   "comment": "Le médecin couvre la plaie d'un pansement stérile sans la sonder, débute l'antibiotique et appelle le neurochirurgien.",
   "oui": "dx:embarrure", "non": "q_tardif", "lo": "crâne ouvert", "ln": "crâne fermé"},
 # É2
 "q_tardif": {"e": "E2", "q": "Les troubles sont-ils apparus ou persistent-ils plusieurs semaines après le choc ?",
   "pourquoi": "Un trouble tardif oriente vers un hématome qui se forme lentement ou vers un syndrome qui persiste.",
   "comment": "Le médecin date le choc et l'apparition de chaque trouble.",
   "oui": "q_hsdc", "non": "q_lesion", "lo": "plainte tardive", "ln": "plainte récente"},
 "q_lesion": {"e": "E2", "q": "Le scanner, demandé selon les critères de risque, montre-t-il une lésion du cerveau ?",
   "pourquoi": "Une lésion visible impose une surveillance hospitalière et un contrôle, car elle peut s'étendre.",
   "comment": "Le médecin applique les critères de risque du traumatisme crânien léger et lit le scanner cérébral.",
   "oui": "q_contusion", "non": "q_fracture", "lo": "lésion visible", "ln": "cerveau normal"},
 "q_fracture": {"e": "E2", "q": "Le patient présente-t-il des yeux en raton laveur, un signe de Battle, un écoulement clair du nez ou un trait de fracture ?",
   "pourquoi": "Une fracture du crâne expose à une fuite de liquide, à une méningite et à un hématome extradural.",
   "comment": "Le médecin inspecte les orbites et la mastoïde, recherche un écoulement clair et lit la fenêtre osseuse du scanner.",
   "oui": "q_base", "non": "q_sport", "lo": "fracture", "ln": "pas de fracture"},
 # É3A
 "q_contusion": {"e": "E3A", "q": "Le scanner montre-t-il une contusion frontale ou temporale ?",
   "pourquoi": "Le cerveau frappe les reliefs osseux de la base, et la contusion saigne encore dans les heures suivantes.",
   "comment": "Le médecin hospitalise le patient, répète le Glasgow et demande un scanner de contrôle.",
   "oui": "dx:contusion", "non": "q_hsat", "lo": "contusion", "ln": "pas de contusion"},
 "q_hsat": {"e": "E3A", "q": "Le scanner montre-t-il du sang dans les sillons de la convexité ?",
   "pourquoi": "Un saignement des sillons après un choc est traumatique, mais un sang dans les citernes de la base fait chercher un anévrisme rompu.",
   "comment": "Le médecin situe le sang au scanner et demande un angioscanner s'il occupe les citernes de la base.",
   "oui": "dx:hsat", "non": "imp:scanner", "lo": "HSA traumatique", "ln": "aucun profil"},
 # É3B
 "q_base": {"e": "E3B", "q": "Le patient présente-t-il des yeux en raton laveur, un signe de Battle ou une rhinorrhée claire ?",
   "pourquoi": "Une fracture de la base ouvre les méninges vers les sinus ou l'oreille, et le liquide qui fuit expose à la méningite.",
   "comment": "Le médecin inspecte les orbites et la mastoïde, teste l'écoulement à la recherche de bêta-2-transferrine et demande un scanner de la base.",
   "oui": "dx:base", "non": "q_voute", "lo": "base du crâne", "ln": "base intacte"},
 "q_voute": {"e": "E3B", "q": "Le scanner montre-t-il un trait de fracture de la voûte ?",
   "pourquoi": "Un trait qui croise l'artère méningée moyenne ou un sinus veineux peut faire saigner un hématome extradural.",
   "comment": "Le médecin lit le trajet du trait sur la fenêtre osseuse et surveille le patient à l'hôpital.",
   "oui": "dx:voute", "non": "q_dissection", "lo": "voûte", "ln": "voûte intacte"},
 "q_dissection": {"e": "E3B", "q": "Le patient remplit-il un critère de risque de Denver : fracture de la base ou du rachis cervical, signe neurologique inexpliqué ou syndrome de Horner ?",
   "pourquoi": "L'étirement du cou déchire la paroi de la carotide ou de la vertébrale, et l'AVC survient parfois des heures plus tard.",
   "comment": "Le médecin recherche ces critères et demande un angioscanner cervical.",
   "oui": "dx:dissection", "non": "imp:fracture", "lo": "haut risque vasculaire", "ln": "aucun profil"},
 # É3C
 "q_sport": {"e": "E3C", "q": "Un sportif est-il sonné, confus ou ralenti après un choc pendant le jeu ?",
   "pourquoi": "Un deuxième choc sur un cerveau commotionné peut provoquer un gonflement cérébral grave.",
   "comment": "Le médecin retire le sportif du terrain, applique un outil d'évaluation de la commotion et planifie une reprise par paliers.",
   "oui": "dx:sport", "non": "q_scalp", "lo": "commotion sportive", "ln": "hors sport"},
 "q_scalp": {"e": "E3C", "q": "Une plaie ou un hématome du scalp saigne-t-il abondamment ?",
   "pourquoi": "Le scalp est très vascularisé, et une plaie peut faire perdre beaucoup de sang.",
   "comment": "Le médecin comprime la plaie, palpe l'os sous-jacent à la recherche d'un enfoncement et suture.",
   "oui": "dx:scalp", "non": "q_tccl", "lo": "plaie du scalp", "ln": "scalp intact"},
 "q_tccl": {"e": "E3C", "q": "Le Glasgow est-il de 15, sans aucun critère de risque ni anticoagulant ?",
   "pourquoi": "Sans critère de risque, une lésion qui demande la chirurgie devient très improbable.",
   "comment": "Le médecin vérifie les critères de risque, remet des consignes écrites et confie le patient à un proche.",
   "oui": "dx:tccl", "non": "imp:leger", "lo": "TCC léger", "ln": "critère présent"},
 # É3D
 "q_hsdc": {"e": "E3D", "q": "Un sujet âgé présente-t-il une confusion, des céphalées ou un déficit qui progressent quelques semaines après une chute mineure ?",
   "pourquoi": "L'atrophie cérébrale étire les veines ponts, qui saignent lentement après un choc minime, et l'hématome grossit en silence.",
   "comment": "Le médecin recherche un anticoagulant ou un antiagrégant, examine la force et la parole et demande un scanner cérébral.",
   "oui": "dx:hsdc", "non": "q_postcommotion", "lo": "hématome chronique", "ln": "pas de déficit"},
 "q_postcommotion": {"e": "E3D", "q": "Des céphalées, des vertiges et des troubles de la concentration persistent-ils des semaines après une commotion ?",
   "pourquoi": "Le cerveau commotionné récupère lentement, et l'anxiété ou le sommeil perturbé entretiennent les symptômes.",
   "comment": "Le médecin vérifie l'examen neurologique, recherche une dépression ou une anxiété et planifie une reprise progressive.",
   "oui": "dx:postcommotion", "non": "imp:tardif", "lo": "post-commotionnel", "ln": "aucun profil"},
}

IMPASSES = {
 "scanner": {"titre": "La lésion visible reste inclassée", "texte": "Le médecin hospitalise le patient, répète le Glasgow et les pupilles et discute le scanner avec le neurochirurgien."},
 "fracture": {"titre": "La fracture reste douteuse", "texte": "Le médecin relit la fenêtre osseuse avec le radiologue et surveille le patient à l'hôpital."},
 "leger": {"titre": "Un critère de risque persiste", "texte": "Le médecin demande un scanner cérébral et garde le patient en observation."},
 "tardif": {"titre": "La plainte tardive reste inexpliquée", "texte": "Le médecin demande un scanner ou une IRM cérébrale et recherche une autre cause neurologique ou psychique."},
}

SORTIES = {
 "tccl": [{"q": "Le patient vomit-il de façon répétée, s'endort-il ou souffre-t-il d'une céphalée qui s'aggrave ?", "vers": "q_hed", "pourquoi": "Ces signes d'alarme font rechercher un hématome qui se constitue après le départ."}],
 "sport": [{"q": "Les symptômes persistent-ils plusieurs semaines ?", "vers": "q_postcommotion", "pourquoi": "Le médecin recherche un syndrome post-commotionnel et adapte la reprise."}],
 "postcommotion": [{"q": "Un déficit ou une confusion progressent-ils chez un sujet âgé ou anticoagulé ?", "vers": "q_hsdc", "pourquoi": "Un hématome sous-dural chronique peut imiter un syndrome post-commotionnel."}],
 "scalp": [{"q": "La palpation trouve-t-elle un enfoncement, ou du liquide clair sort-il de la plaie ?", "vers": "q_embarrure", "pourquoi": "Une embarrure ouverte se cache sous une plaie du scalp."}],
 "voute": [{"q": "Le Glasgow baisse-t-il ou une céphalée s'aggrave-t-elle ?", "vers": "q_hed", "pourquoi": "Une fracture de la voûte peut faire saigner l'artère méningée moyenne."}],
}
