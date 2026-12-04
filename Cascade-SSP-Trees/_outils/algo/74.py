SSP = (74, "S4.13")
# Algorithme décisionnel du SSP S4.13 (écoulement urétral) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin élimine d'abord la rupture traumatique de l'urètre, la gonococcie disséminée et l'abcès péri-urétral.", "entree": "q_trauma"},
 {"id": "E2", "n": "É2", "titre": "Classer l'écoulement selon son contexte", "but": "Le médecin sépare l'urétrite compliquée, la lésion visible, l'urétrite qui persiste après traitement et l'urétrite simple, car chaque profil ouvre son propre étage.", "entree": "q_complique"},
 {"id": "E3A", "n": "É3A", "titre": "Urétrite compliquée : prostate ou épididyme", "but": "Le médecin cherche l'organe que l'infection a gagné.", "entree": "q_prostate"},
 {"id": "E3B", "n": "É3B", "titre": "Urétrite simple : gonocoque ou chlamydia", "but": "Le médecin oriente le germe par l'aspect de l'écoulement et le délai après le rapport, puis prélève avant de traiter.", "entree": "q_purulent"},
 {"id": "E3C", "n": "É3C", "titre": "Urétrite persistante : germe résistant ou cause non infectieuse", "but": "Le médecin cherche un germe que le premier traitement ne couvre pas, puis une cause prostatique ou irritative.", "entree": "q_mg"},
 {"id": "E3D", "n": "É3D", "titre": "Lésion visible du méat ou du gland", "but": "Le médecin cherche un cancer, une infection virale ou une inflammation du prépuce.", "entree": "q_masse"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin classe maintenant l'écoulement selon son contexte.",
 "E2>E3A": "L'urétrite s'accompagne de fièvre ou de douleur profonde : le médecin cherche l'organe atteint.",
 "E2>E3B": "L'urétrite est simple et non traitée : le médecin oriente le germe et prélève avant de traiter.",
 "E2>E3C": "L'urétrite persiste malgré un traitement bien conduit : le médecin cherche un germe non couvert ou une cause non infectieuse.",
 "E2>E3D": "Une lésion est visible ou palpable : le médecin l'identifie avant de traiter l'écoulement.",
}

Q = {
 # É1
 "q_trauma": {"e": "E1", "q": "Du sang s'écoule-t-il du méat après un traumatisme du bassin ou du périnée ?",
   "pourquoi": "Une rupture de l'urètre s'aggrave si une sonde est poussée à l'aveugle ; elle impose un drainage sus-pubien et une urétrographie.",
   "comment": "Le médecin interroge sur une chute à califourchon ou une fracture du bassin, inspecte le méat et le périnée et s'interdit tout sondage urétral.",
   "oui": "dx:trauma", "non": "q_igd", "lo": "urétrorragie", "ln": "pas de traumatisme"},
 "q_igd": {"e": "E1", "q": "Le patient a-t-il de la fièvre avec des douleurs articulaires, une ténosynovite ou des pustules hémorragiques sur la peau ?",
   "pourquoi": "Le gonocoque peut passer dans le sang et ensemencer les articulations, la peau et parfois l'endocarde.",
   "comment": "Le médecin examine les poignets, les chevilles et les extrémités, prélève hémocultures et PCR urétrale, pharyngée et anale et ponctionne une articulation gonflée.",
   "oui": "dx:igd", "non": "q_abces", "lo": "forme disséminée", "ln": "pas de dissémination"},
 "q_abces": {"e": "E1", "q": "Une tuméfaction périnéale ou pénienne douloureuse et fébrile accompagne-t-elle l'urétrite ?",
   "pourquoi": "Une infection qui traverse la paroi de l'urètre forme un abcès qui peut fuser vers le périnée et créer une fistule.",
   "comment": "Le médecin palpe la face ventrale du pénis et le périnée, mesure la température et demande une échographie.",
   "oui": "dx:abces", "non": "q_complique", "lo": "abcès", "ln": "pas de tuméfaction"},
 # É2
 "q_complique": {"e": "E2", "q": "L'écoulement s'accompagne-t-il de fièvre, de douleur périnéale ou de douleur scrotale ?",
   "pourquoi": "Une urétrite qui remonte vers la prostate ou l'épididyme change d'antibiotique et de durée de traitement.",
   "comment": "Le médecin mesure la température, palpe les bourses et fait un toucher rectal doux ; une douleur scrotale brutale, avec testicule ascensionné, impose d'abord un avis urologique urgent pour torsion, dans les 6 heures.",
   "oui": "q_prostate", "non": "q_lesion", "lo": "compliquée", "ln": "urétrite isolée"},
 "q_lesion": {"e": "E2", "q": "Une lésion est-elle visible ou palpable au méat, au gland, sous le prépuce ou le long de l'urètre ?",
   "pourquoi": "Une lésion visible oriente vers une infection virale, une inflammation locale ou un cancer, et non vers une urétrite bactérienne simple.",
   "comment": "Le médecin décalotte le gland, écarte les lèvres du méat et palpe l'urètre sur toute sa longueur.",
   "oui": "q_masse", "non": "q_persist", "lo": "lésion", "ln": "méat normal"},
 "q_persist": {"e": "E2", "q": "L'urétrite persiste-t-elle après un traitement bien conduit, sans nouvelle exposition ?",
   "pourquoi": "Une urétrite persistante oriente vers un germe que le premier traitement ne couvre pas ou vers une cause non infectieuse.",
   "comment": "Le médecin vérifie le traitement reçu, son observance et l'absence de nouveau partenaire non traité.",
   "oui": "q_mg", "non": "q_purulent", "lo": "persistante", "ln": "premier épisode"},
 # É3A
 "q_prostate": {"e": "E3A", "q": "Le patient a-t-il de la fièvre, une dysurie et une prostate très douloureuse au toucher rectal ?",
   "pourquoi": "Une prostatite aiguë peut évoluer vers le sepsis ou l'abcès et exige un traitement prolongé.",
   "comment": "Le médecin fait un toucher rectal doux sans massage, prélève une urine et des hémocultures et mesure le résidu post-mictionnel.",
   "oui": "dx:prostatite", "non": "q_scrotum", "lo": "prostatite", "ln": "prostate normale"},
 "q_scrotum": {"e": "E3A", "q": "L'urétrite s'accompagne-t-elle d'une douleur scrotale progressive, centrée sur l'épididyme ?",
   "pourquoi": "Le germe remonte le canal déférent jusqu'à l'épididyme ; une torsion doit pourtant être exclue d'abord.",
   "comment": "Le médecin palpe l'épididyme, recherche le réflexe crémastérien et demande un Doppler si le début est brutal.",
   "oui": "dx:orchiepid", "non": "imp:complique", "lo": "épididymite", "ln": "aucun profil"},
 # É3B
 "q_purulent": {"e": "E3B", "q": "L'écoulement est-il franchement purulent et abondant, apparu 2 à 5 jours après le rapport ?",
   "pourquoi": "Le gonocoque provoque une urétrite bruyante après une incubation courte.",
   "comment": "Le médecin prélève une PCR et une culture avec antibiogramme avant la première dose, puis traite aussi le chlamydia.",
   "oui": "dx:gono", "non": "q_clair", "lo": "purulent", "ln": "discret"},
 "q_clair": {"e": "E3B", "q": "L'écoulement est-il clair ou discret, apparu 1 à 3 semaines après le rapport ?",
   "pourquoi": "Chlamydia trachomatis provoque une urétrite discrète après une incubation plus longue, souvent asymptomatique chez la partenaire.",
   "comment": "Le médecin demande une PCR sur le premier jet d'urine et dépiste le VIH et la syphilis.",
   "oui": "dx:chlamydia", "non": "imp:uretrite", "lo": "chlamydia", "ln": "aucun profil"},
 # É3C
 "q_mg": {"e": "E3C", "q": "La PCR Mycoplasma genitalium est-elle positive ?",
   "pourquoi": "Mycoplasma genitalium résiste souvent aux macrolides et persiste après la doxycycline.",
   "comment": "Le médecin demande une PCR avec recherche de mutation de résistance aux macrolides.",
   "oui": "dx:mg", "non": "q_tricho", "lo": "M. genitalium", "ln": "PCR négative"},
 "q_tricho": {"e": "E3C", "q": "La PCR Trichomonas vaginalis est-elle positive, ou la partenaire présente-t-elle une vaginite à Trichomonas ?",
   "pourquoi": "Trichomonas vaginalis échappe à la doxycycline et à la ceftriaxone et se transmet dans le couple.",
   "comment": "Le médecin demande une PCR Trichomonas et interroge sur les symptômes de la partenaire.",
   "oui": "dx:trichomonas", "non": "q_prostatorrhee", "lo": "Trichomonas", "ln": "PCR négative"},
 "q_prostatorrhee": {"e": "E3C", "q": "Une goutte blanchâtre apparaît-elle en fin de miction ou à la défécation chez un homme qui a des douleurs pelviennes chroniques ?",
   "pourquoi": "Une prostate congestive libère son liquide dans l'urètre lors des efforts, ce qui imite une urétrite.",
   "comment": "Le médecin interroge sur les douleurs périnéales depuis plusieurs mois et fait un examen d'urine avant et après massage prostatique.",
   "oui": "dx:prostatorrhee", "non": "q_irritant", "lo": "prostatorrhée", "ln": "pas de goutte terminale"},
 "q_irritant": {"e": "E3C", "q": "Le patient a-t-il utilisé un spermicide, un antiseptique ou subi un sondage récent, avec des PCR négatives ?",
   "pourquoi": "Une agression chimique ou mécanique de la muqueuse urétrale provoque un écoulement stérile.",
   "comment": "Le médecin recherche le produit en cause, vérifie que toutes les PCR sont négatives et demande l'arrêt de l'irritant.",
   "oui": "dx:irritative", "non": "imp:persist", "lo": "irritant", "ln": "aucun profil"},
 # É3D
 "q_masse": {"e": "E3D", "q": "Une masse indurée de l'urètre s'accompagne-t-elle d'un écoulement sanglant ou d'une fistule ?",
   "pourquoi": "Un carcinome de l'urètre se présente comme une urétrite chronique qui saigne ; seule la biopsie le confirme.",
   "comment": "Le médecin palpe l'urètre sur toute sa longueur et adresse le patient à l'urologue pour une urétroscopie avec biopsie.",
   "oui": "dx:carcinome", "non": "q_vesicules", "lo": "masse urétrale", "ln": "pas de masse"},
 "q_vesicules": {"e": "E3D", "q": "Des vésicules ou des érosions douloureuses entourent-elles le méat ?",
   "pourquoi": "Le virus herpès simplex donne une urétrite très douloureuse avec des vésicules groupées.",
   "comment": "Le médecin inspecte le méat et le gland et prélève une PCR HSV sur une vésicule.",
   "oui": "dx:herpes", "non": "q_vegetations", "lo": "herpès", "ln": "pas de vésicule"},
 "q_vegetations": {"e": "E3D", "q": "Des végétations verruqueuses se trouvent-elles dans le méat ?",
   "pourquoi": "Le papillomavirus forme des condylomes qui irritent le méat et provoquent un écoulement ou un jet dévié.",
   "comment": "Le médecin écarte les lèvres du méat et examine le gland et le périnée à la recherche d'autres lésions.",
   "oui": "dx:condylomes", "non": "q_prepuce", "lo": "condylomes", "ln": "pas de végétation"},
 "q_prepuce": {"e": "E3D", "q": "L'exsudat se trouve-t-il sous le prépuce, alors que le méat reste sec ?",
   "pourquoi": "Une inflammation du gland et du prépuce produit un exsudat qui imite un écoulement urétral.",
   "comment": "Le médecin décalotte le gland, essuie l'exsudat et vérifie que le méat ne coule pas ; il cherche un diabète.",
   "oui": "dx:balanite", "non": "imp:uretrite", "lo": "balanoposthite", "ln": "aucun profil"},
}

IMPASSES = {
 "uretrite": {"titre": "Le germe reste indéterminé", "texte": "Le médecin prélève les PCR gonocoque, chlamydia, M. genitalium et Trichomonas, traite le gonocoque et le chlamydia ensemble et traite aussi les partenaires."},
 "complique": {"titre": "L'organe atteint reste indéterminé", "texte": "Le médecin demande une échographie scrotale et prostatique et adresse le patient à l'urologue."},
 "persist": {"titre": "L'urétrite persistante reste inexpliquée", "texte": "Le médecin adresse le patient à l'urologue pour une urétroscopie et refait les prélèvements après une abstinence de quelques semaines."},
 "torsion": {"titre": "Une torsion doit être exclue", "texte": "Le médecin demande un avis urologique urgent, car une torsion peut coexister avec une urétrite."},
}

SORTIES = {
 "orchiepid": [{"q": "La douleur scrotale a-t-elle débuté brutalement, avec un testicule ascensionné ?", "vers": "imp:torsion", "pourquoi": "Le médecin exclut une torsion avant de retenir l'épididymite."}],
 "gono": [{"q": "Des arthralgies, une ténosynovite ou des pustules apparaissent-elles ?", "vers": "q_igd", "pourquoi": "Le gonocoque peut se disséminer."}],
 "chlamydia": [{"q": "L'urétrite persiste-t-elle après la doxycycline ?", "vers": "q_mg", "pourquoi": "Le médecin recherche M. genitalium et Trichomonas."}],
 "balanite": [{"q": "La lésion persiste-t-elle, s'indure-t-elle ou saigne-t-elle ?", "vers": "q_masse", "pourquoi": "Une lésion chronique du gland ou du méat fait rechercher un cancer."}],
 "irritative": [{"q": "L'écoulement persiste-t-il après l'arrêt de l'irritant ?", "vers": "imp:persist", "pourquoi": "Le médecin reprend l'exploration urologique."}],
}
