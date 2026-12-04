SSP = (99, "S7.5")
# Algorithme décisionnel du SSP S7.5 (vertiges) : questions oui/non, étages communicants, sorties de contrôle.
# Cibles : "q:<id>" (question), "dx:<id>" (fiche diagnostic du SSP), "imp:<id>" (impasse : conduite par défaut).
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord les quatre causes qui tuent ou détruisent l'oreille en quelques heures, avant toute autre question.", "entree": "q_co"},
 {"id": "E2", "n": "É2", "titre": "Classer le vertige selon son profil temporel", "but": "Le médecin range le vertige dans un des quatre profils (continu, déclenché, spontané, chronique), car chaque profil ouvre son propre étage.", "entree": "q_continu"},
 {"id": "E3A", "n": "É3A", "titre": "Vertige aigu continu : périphérique ou central", "but": "Le médecin tranche entre une névrite et un AVC de la fosse postérieure par le HINTS et la station assise.", "entree": "q_hints"},
 {"id": "E3B", "n": "É3B", "titre": "Épisodes déclenchés : quel déclencheur", "but": "Le médecin identifie le déclencheur qui reproduit la crise, car il désigne directement le mécanisme.", "entree": "q_position"},
 {"id": "E3C", "n": "É3C", "titre": "Épisodes spontanés : oreille, migraine ou anxiété", "but": "Le médecin cherche une signature auditive, migraineuse ou respiratoire de la crise.", "entree": "q_meniere"},
 {"id": "E3D", "n": "É3D", "titre": "Instabilité chronique : cause lente ou fonctionnelle", "but": "Le médecin cherche une tumeur, un médicament ou un vertige fonctionnel derrière une instabilité qui dure.", "entree": "q_audition"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe maintenant le vertige selon son profil temporel.",
 "E2>E3A": "Le vertige est continu : le médecin doit trancher entre une atteinte du nerf et un AVC de la fosse postérieure.",
 "E2>E3B": "Un déclencheur reproduit chaque crise : le médecin cherche lequel.",
 "E2>E3C": "Les crises surviennent sans déclencheur : le médecin cherche une signature auditive, migraineuse ou anxieuse.",
 "E2>E3D": "Le patient décrit une instabilité qui dure : le médecin cherche une cause lente, un médicament ou un vertige fonctionnel.",
 "E3B>E3C": "Aucun déclencheur ne se confirme à l'examen : le médecin traite les crises comme spontanées.",
}

Q = {
 # É1
 "q_co": {"e": "E1", "q": "Plusieurs personnes du même lieu souffrent-elles en même temps de vertiges, de céphalées ou de nausées ?",
   "pourquoi": "Des cas groupés trahissent un toxique d'ambiance, et l'oxymètre de pouls ne voit pas la carboxyhémoglobine.",
   "comment": "Le médecin interroge sur le chauffage, le lieu et l'entourage, puis mesure la carboxyhémoglobine par gaz du sang ou CO-oxymètre.",
   "oui": "dx:co", "non": "q_geu", "lo": "cas groupés", "ln": "cas isolé"},
 "q_geu": {"e": "E1", "q": "La patiente est-elle en âge de procréer, avec une lipothymie, une douleur pelvienne ou un retard de règles ?",
   "pourquoi": "Une hémorragie interne se présente parfois d'abord comme un simple étourdissement chez la femme jeune, qui compense longtemps.",
   "comment": "Le médecin demande la date des dernières règles et palpe l'abdomen ; chez un homme ou hors âge de procréer, la réponse est non.",
   "oui": "q_hcg", "non": "q_oreille", "lo": "femme à risque", "ln": "non concerné"},
 "q_hcg": {"e": "E1", "q": "La bêta-hCG est-elle positive ?",
   "pourquoi": "Une bêta-hCG positive avec douleur pelvienne et malaise impose de considérer une grossesse extra-utérine rompue.",
   "comment": "Le médecin fait un test urinaire immédiat, puis un dosage sanguin et une échographie endovaginale.",
   "oui": "dx:geu", "non": "q_oreille", "lo": "positive", "ln": "négative"},
 "q_oreille": {"e": "E1", "q": "Le vertige accompagne-t-il une otite fébrile avec une baisse brutale de l'audition ?",
   "pourquoi": "Une infection qui franchit la fenêtre ronde détruit l'oreille interne en quelques heures et peut gagner les méninges.",
   "comment": "Le médecin examine le tympan à l'otoscope, prend la température et teste l'audition au diapason (Weber, Rinne).",
   "oui": "dx:labyrinthite", "non": "q_continu", "lo": "otite + surdité", "ln": "pas d'otite"},
 # É2
 "q_continu": {"e": "E2", "q": "Le vertige est-il continu depuis plusieurs heures, avec nausées, intolérance au mouvement et nystagmus spontané ?",
   "pourquoi": "Un syndrome vestibulaire aigu continu oppose deux causes, la névrite et l'AVC de la fosse postérieure, et lui seul justifie le HINTS.",
   "comment": "Le médecin observe les yeux en position primaire, avec et sans fixation, et demande depuis combien d'heures le vertige dure sans interruption.",
   "oui": "q_hints", "non": "q_episodes", "lo": "continu", "ln": "non continu"},
 "q_episodes": {"e": "E2", "q": "Le vertige survient-il par épisodes, avec un retour à la normale entre les crises ?",
   "pourquoi": "La répétition des crises et leur durée orientent vers l'oreille interne, la migraine ou la circulation, et non vers une cause lente.",
   "comment": "Le médecin fait décrire la dernière crise : début, durée, fin, et état entre les crises.",
   "oui": "q_declenche", "non": "q_audition", "lo": "par épisodes", "ln": "instabilité durable"},
 "q_declenche": {"e": "E2", "q": "Un geste ou une situation précise déclenche-t-il chaque épisode ?",
   "pourquoi": "Un déclencheur reproductible désigne un mécanisme : la position de la tête, le lever, le bruit ou la pression.",
   "comment": "Le médecin demande ce que faisait le patient au début de chaque crise et cherche un geste commun.",
   "oui": "q_position", "non": "q_meniere", "lo": "déclenché", "ln": "spontané"},
 # É3A
 "q_hints": {"e": "E3A", "q": "Le HINTS est-il central : test d'impulsion céphalique normal, nystagmus qui change de sens ou skew deviation ?",
   "pourquoi": "Chez un patient qui a le vertige, un test d'impulsion normal inquiète : le nerf est sain, donc la lésion est centrale. Le HINTS fait mieux que l'IRM précoce.",
   "comment": "Le médecin tourne brusquement la tête de 15° pendant que le patient fixe son nez ; une saccade de rattrapage signe un nerf atteint. Il observe le nystagmus dans les deux regards latéraux, puis cherche un décalage vertical à l'occlusion alternée.",
   "oui": "q_cervical", "non": "q_ataxie", "lo": "HINTS central", "ln": "HINTS périphérique"},
 "q_ataxie": {"e": "E3A", "q": "Le patient est-il incapable de tenir assis sans appui, ou présente-t-il une surdité nouvelle du même côté ?",
   "pourquoi": "Une ataxie de grade 3 ou une surdité nouvelle (HINTS plus) signent une atteinte centrale malgré un HINTS rassurant.",
   "comment": "Le médecin fait asseoir le patient bras croisés, sans appui, puis teste l'audition au diapason.",
   "oui": "q_cervical", "non": "dx:nevrite", "lo": "ataxie ou surdité", "ln": "tient assis, entend"},
 "q_cervical": {"e": "E3A", "q": "Une douleur de nuque ou une céphalée postérieure récente a-t-elle précédé le vertige, après un mouvement cervical ou une manipulation ?",
   "pourquoi": "Chez l'adulte jeune, la dissection vertébrale cause une part des AVC du tronc ; elle change l'imagerie et le traitement.",
   "comment": "Le médecin recherche un mouvement brusque du cou, une manipulation, un sport de contact ou une douleur unilatérale de nuque dans les jours précédents.",
   "oui": "dx:dissection", "non": "dx:avc", "lo": "cervicalgie", "ln": "pas de cervicalgie"},
 # É3B
 "q_position": {"e": "E3B", "q": "Chaque épisode dure-t-il moins d'une minute et apparaît-il en se couchant, en se tournant au lit ou en levant la tête ?",
   "pourquoi": "Des otoconies déplacées dans un canal produisent un vertige bref et positionnel, après une latence de quelques secondes.",
   "comment": "Le médecin réalise la manœuvre de Dix-Hallpike : un nystagmus torsionnel après une latence, qui s'épuise en moins d'une minute, confirme le canal postérieur.",
   "oui": "dx:vppb", "non": "q_lever", "lo": "positionnel bref", "ln": "autre déclencheur"},
 "q_lever": {"e": "E3B", "q": "L'épisode survient-il en se levant, sous forme de tête vide ou de voile noir, sans sensation de rotation ?",
   "pourquoi": "Une hypoperfusion cérébrale transitoire donne une tête vide et non une rotation ; elle oriente vers la volémie, l'anémie ou un médicament.",
   "comment": "Le médecin mesure la pression couché, puis après 1 et 3 minutes debout, et dose l'hémoglobine.",
   "oui": "dx:orthostatique", "non": "q_bruit", "lo": "au lever", "ln": "pas au lever"},
 "q_bruit": {"e": "E3B", "q": "Un bruit fort, la toux, l'effort de poussée ou un changement de pression déclenchent-ils le vertige ?",
   "pourquoi": "Une troisième fenêtre ouverte dans le labyrinthe transmet le son et la pression au vestibule.",
   "comment": "Le médecin fait souffler le patient nez pincé (Valsalva) et cherche un nystagmus ; il demande un scanner des rochers.",
   "oui": "dx:fistule", "non": "q_meniere", "lo": "bruit ou pression", "ln": "aucun déclencheur confirmé"},
 # É3C
 "q_meniere": {"e": "E3C", "q": "Les crises durent-elles de 20 minutes à 12 heures, avec oreille pleine, acouphène et baisse d'audition fluctuante du même côté ?",
   "pourquoi": "Un excès d'endolymphe donne des crises de quelques heures avec une signature auditive unilatérale.",
   "comment": "Le médecin fait préciser la durée des crises et demande un audiogramme, qui montre une surdité de perception sur les graves.",
   "oui": "dx:meniere", "non": "q_migraine", "lo": "signature auditive", "ln": "pas de signe auditif"},
 "q_migraine": {"e": "E3C", "q": "Le patient a-t-il des antécédents de migraine, et les crises s'accompagnent-elles de céphalée, de photophobie ou d'aura ?",
   "pourquoi": "Les voies trigéminales communiquent avec les noyaux vestibulaires ; la migraine vestibulaire est la cause la plus fréquente de vertiges épisodiques spontanés.",
   "comment": "Le médecin recherche une migraine connue, une photophobie, une phonophobie ou une aura pendant au moins la moitié des crises.",
   "oui": "dx:migraine", "non": "q_panique", "lo": "migraine", "ln": "pas de migraine"},
 "q_panique": {"e": "E3C", "q": "Les crises surgissent-elles avec palpitations, souffle court, fourmillements autour de la bouche et peur de mourir ?",
   "pourquoi": "L'hyperventilation provoque une hypocapnie qui contracte les artérioles cérébrales ; ce diagnostic ne se pose qu'après exclusion d'une cause organique.",
   "comment": "Le médecin fait décrire la respiration pendant la crise et vérifie que l'étage É1 et l'ECG sont normaux.",
   "oui": "dx:panique", "non": "imp:spontane", "lo": "panique", "ln": "aucun profil"},
 # É3D
 "q_audition": {"e": "E3D", "q": "Une surdité unilatérale progressive avec acouphène accompagne-t-elle l'instabilité ?",
   "pourquoi": "Une tumeur du nerf VIII grossit lentement : le cerveau compense le déséquilibre, mais l'audition baisse.",
   "comment": "Le médecin teste l'audition au diapason et demande un audiogramme, puis une IRM des conduits auditifs si l'asymétrie se confirme.",
   "oui": "dx:schwannome", "non": "q_med", "lo": "surdité progressive", "ln": "audition symétrique"},
 "q_med": {"e": "E3D", "q": "Un médicament a-t-il été introduit ou augmenté récemment, ou une diplopie et une ataxie sont-elles apparues ?",
   "pourquoi": "Les antiépileptiques, le lithium, les psychotropes et les antihypertenseurs donnent instabilité et somnolence, parfois une intoxication.",
   "comment": "Le médecin relit la liste des médicaments, dose les taux sériques et la natrémie, et cherche un nystagmus.",
   "oui": "dx:iatrogene", "non": "q_pppd", "lo": "médicament en cause", "ln": "aucun médicament"},
 "q_pppd": {"e": "E3D", "q": "L'instabilité dure-t-elle presque chaque jour depuis plus de trois mois, aggravée debout, en mouvement et devant des écrans ou des foules ?",
   "pourquoi": "Après un vertige aigu, une vigilance posturale excessive peut entretenir l'instabilité ; c'est un diagnostic positif, sur des critères précis.",
   "comment": "Le médecin vérifie les trois critères (durée, aggravation posturale, aggravation visuelle) et un examen neurologique normal.",
   "oui": "dx:pppd", "non": "imp:chronique", "lo": "critères PPPD", "ln": "critères absents"},
}

IMPASSES = {
 "spontane": {"titre": "Aucun profil ne se confirme", "texte": "Le médecin fait tenir un journal des crises, enregistre un ECG et adresse le patient en ORL ou en neurologie, car un trouble du rythme peut aussi provoquer des étourdissements par épisodes."},
 "chronique": {"titre": "Aucune cause chronique ne se confirme", "texte": "Le médecin reprend l'examen neurologique complet et demande une IRM cérébrale si un signe focal apparaît."},
}

# Sorties de contrôle : après un diagnostic, une réponse « oui » renvoie vers une autre question.
SORTIES = {
 "vppb": [{"q": "Le nystagmus est-il vertical pur, sans latence ou non fatigable ?", "vers": "q_hints", "pourquoi": "Un nystagmus positionnel atypique peut venir du cervelet : le médecin repasse par le HINTS."}],
 "nevrite": [{"q": "Un nouveau déficit apparaît-il, ou l'état ne s'améliore-t-il pas en 48 heures ?", "vers": "q_cervical", "pourquoi": "Une évolution atypique fait reconsidérer un AVC ou une dissection, avec IRM de diffusion."}],
 "meniere": [{"q": "La surdité progresse-t-elle sans crises de vertige ?", "vers": "q_audition", "pourquoi": "Une surdité qui s'aggrave sans crises fait rechercher un schwannome."}],
 "migraine": [{"q": "Un déficit neurologique dure-t-il plus de 60 minutes ?", "vers": "q_hints", "pourquoi": "Une aura prolongée ou un déficit persistant imposent d'écarter un AVC."}],
 "panique": [{"q": "S'agit-il d'un premier épisode encore inexploré ?", "vers": "q_co", "pourquoi": "Le médecin exclut d'abord une cause organique (É1), puis une embolie ou un syndrome coronarien."}],
 "pppd": [{"q": "Le premier épisode aigu n'a-t-il jamais été diagnostiqué ?", "vers": "q_episodes", "pourquoi": "Le médecin recherche la cause initiale, souvent un VPPB ou une névrite, qui se traite aussi."}],
 "orthostatique": [{"q": "L'étourdissement survient-il à l'effort ou avec des palpitations ?", "vers": "imp:spontane", "pourquoi": "Une cause cardiaque (trouble du rythme, rétrécissement aortique) doit alors être recherchée."}],
}
