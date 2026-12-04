SSP = (128, "S9.12")
# Algorithme décisionnel du SSP S9.12 (automutilation et comportements autoagressifs, y compris suicide) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin traite d'abord la lésion ou l'intoxication qui menace la vie, du geste le plus rapidement mortel au plus insidieux.", "entree": "q_pendaison"},
 {"id": "E2", "n": "É2", "titre": "Classer le comportement autoagressif", "but": "Le médecin établit s'il y a eu un geste, s'il se répète, ou si le risque reste caché dans des idées ou des conduites.", "entree": "q_geste"},
 {"id": "E3A", "n": "É3A", "titre": "Geste suicidaire isolé", "but": "Le médecin précise le moyen et le contexte du geste pour organiser la surveillance et la réévaluation.", "entree": "q_imv"},
 {"id": "E3B", "n": "É3B", "titre": "Gestes répétés", "but": "Le médecin distingue le comportement suicidaire du trouble borderline des automutilations qui soulagent une tension.", "entree": "q_border"},
 {"id": "E3C", "n": "É3C", "titre": "Idées suicidaires sans geste", "but": "Le médecin mesure le plan, le désespoir et le terrain pour décider entre hospitalisation et suivi rapproché.", "entree": "q_plan"},
 {"id": "E3D", "n": "É3D", "titre": "Risque suicidaire caché", "but": "Le médecin cherche une exposition au suicide ou des conduites à risque qui masquent une intention de mourir.", "entree": "q_contagion"},
]

PASSAGES = {
 "E1>E2": "Aucune lésion ni intoxication ne menace la vie : le médecin évalue maintenant le risque, l'urgence et la dangerosité.",
 "E2>E3A": "Le patient a commis un geste unique : le médecin précise le moyen et le contexte.",
 "E2>E3B": "Les gestes se répètent : le médecin cherche leur fonction.",
 "E2>E3C": "Le patient exprime des idées de mort sans geste : le médecin mesure le plan et le terrain.",
 "E2>E3D": "Ni geste ni idée exprimée : le médecin cherche un risque caché.",
}

Q = {
 # É1
 "q_pendaison": {"e": "E1", "q": "Le patient présente-t-il un sillon cervical, des pétéchies, un stridor ou un coma après une pendaison ou une strangulation ?",
   "pourquoi": "La compression cervicale provoque anoxie cérébrale, œdème laryngé et lésion du rachis.",
   "comment": "Le médecin protège le rachis cervical, libère les voies aériennes, alerte le 144 et surveille l'œdème laryngé.",
   "oui": "dx:pendaison", "non": "q_plaie", "lo": "pendaison", "ln": "pas de pendaison"},
 "q_plaie": {"e": "E1", "q": "Le patient présente-t-il une hémorragie en jet ou une plaie pénétrante du cou ou du thorax ?",
   "pourquoi": "Une plaie artérielle ou pénétrante tue par hémorragie ou pneumothorax en quelques minutes.",
   "comment": "Le médecin comprime la plaie, pose un garrot sur un membre si nécessaire, alerte le 144 et organise la chirurgie.",
   "oui": "dx:plaie", "non": "q_chute", "lo": "plaie grave", "ln": "pas de plaie grave"},
 "q_chute": {"e": "E1", "q": "Le patient s'est-il jeté d'une hauteur ?",
   "pourquoi": "Une précipitation produit des lésions multiples, souvent masquées par l'état psychique.",
   "comment": "Le médecin applique la prise en charge du polytraumatisé et adresse en salle de déchoquage.",
   "oui": "dx:chute", "non": "q_tricy", "lo": "précipitation", "ln": "pas de chute"},
 "q_tricy": {"e": "E1", "q": "Le patient intoxiqué présente-t-il une mydriase, une tachycardie et un QRS d'au moins 100 ms ?",
   "pourquoi": "Les tricycliques bloquent les canaux sodiques cardiaques et provoquent arythmies et convulsions.",
   "comment": "Le médecin enregistre un ECG, mesure le QRS, scope le patient et administre le bicarbonate de sodium.",
   "oui": "dx:tricycliques", "non": "q_parac", "lo": "QRS large", "ln": "QRS fin"},
 "q_parac": {"e": "E1", "q": "La paracétamolémie mesurée à la quatrième heure dépasse-t-elle la ligne de traitement, ou l'heure d'ingestion reste-t-elle inconnue ?",
   "pourquoi": "Le NAPQI détruit le foie après saturation du glutathion, souvent sans symptôme les premières heures.",
   "comment": "Le médecin dose le paracétamol chez tout patient qui a avalé des médicaments et débute la N-acétylcystéine selon le nomogramme.",
   "oui": "dx:paracetamol", "non": "q_psychot", "lo": "au-dessus du seuil", "ln": "sous le seuil"},
 "q_psychot": {"e": "E1", "q": "Le patient s'est-il infligé une mutilation profonde sur l'ordre de voix ou d'une conviction délirante ?",
   "pourquoi": "Une psychose expose à des mutilations graves et à leur répétition.",
   "comment": "Le médecin organise le sauvetage chirurgical, explore les hallucinations et administre une sédation antipsychotique.",
   "oui": "dx:psychotique", "non": "q_geste", "lo": "mutilation délirante", "ln": "pas de délire"},
 # É2
 "q_geste": {"e": "E2", "q": "Le patient a-t-il commis récemment un geste volontaire contre lui-même ?",
   "pourquoi": "Un geste accompli change le niveau de risque et impose une surveillance et un suivi actif.",
   "comment": "Le médecin fait décrire le geste, le moyen, l'heure et ce que le patient attendait.",
   "oui": "q_repet", "non": "q_idees", "lo": "geste", "ln": "pas de geste"},
 "q_repet": {"e": "E2", "q": "Ce geste se répète-t-il depuis des semaines ou des mois ?",
   "pourquoi": "Des gestes répétés relèvent souvent d'une régulation émotionnelle, sans écarter le risque suicidaire.",
   "comment": "Le médecin compte les gestes antérieurs et examine les avant-bras et les cuisses.",
   "oui": "q_border", "non": "q_imv", "lo": "répété", "ln": "unique"},
 "q_idees": {"e": "E2", "q": "Le patient exprime-t-il des idées de mort ou de suicide ?",
   "pourquoi": "Des idées exprimées ouvrent l'évaluation du plan ; leur absence ne supprime pas un risque caché.",
   "comment": "Le médecin pose directement la question, ce qui n'augmente pas le risque.",
   "oui": "q_plan", "non": "q_contagion", "lo": "idées de mort", "ln": "aucune idée"},
 # É3A
 "q_imv": {"e": "E3A", "q": "Le geste a-t-il consisté à avaler des médicaments ?",
   "pourquoi": "Une ingestion volontaire, même d'apparence bénigne, peut cacher un paracétamol ou un toxique cardiaque.",
   "comment": "Le médecin dose le paracétamol, enregistre un ECG et appelle Tox Info Suisse au 145.",
   "oui": "dx:imv", "non": "q_alcool", "lo": "ingestion", "ln": "autre moyen"},
 "q_alcool": {"e": "E3A", "q": "Le geste a-t-il eu lieu sous l'effet de l'alcool ou de drogues ?",
   "pourquoi": "L'alcool supprime l'inhibition et précipite le passage à l'acte ; le risque se réévalue après le dégrisement.",
   "comment": "Le médecin mesure l'alcoolémie, garde le patient sous surveillance et réévalue le risque une fois sobre.",
   "oui": "dx:alcool", "non": "imp:geste", "lo": "sous alcool", "ln": "à jeun"},
 # É3B
 "q_border": {"e": "E3B", "q": "Les gestes suivent-ils des ruptures relationnelles, avec une humeur qui change d'heure en heure ?",
   "pourquoi": "L'instabilité émotionnelle et la peur de l'abandon déclenchent les gestes suicidaires du trouble borderline.",
   "comment": "Le médecin fait décrire les déclencheurs, l'humeur entre les crises et la relation aux proches.",
   "oui": "dx:borderline", "non": "q_scarif", "lo": "rupture déclenchante", "ln": "sans lien relationnel"},
 "q_scarif": {"e": "E3B", "q": "Le patient se coupe-t-il superficiellement pour soulager une tension, sans vouloir mourir ?",
   "pourquoi": "Les scarifications libèrent des endorphines qui interrompent la dissociation et apaisent la tension.",
   "comment": "Le médecin examine les cicatrices, demande l'intention et évalue tout de même le risque suicidaire.",
   "oui": "dx:scarifications", "non": "imp:geste", "lo": "soulagement", "ln": "autre fonction"},
 # É3C
 "q_plan": {"e": "E3C", "q": "Le patient exprime-t-il un plan suicidaire, avec un désespoir ou une humeur dépressive ?",
   "pourquoi": "Un plan chez un déprimé désespéré impose l'hospitalisation, sous placement à des fins d'assistance s'il refuse.",
   "comment": "Le médecin demande le plan, les moyens et la date, et recherche les critères de dépression.",
   "oui": "dx:depression", "non": "q_douleur", "lo": "plan", "ln": "pas de plan"},
 "q_douleur": {"e": "E3C", "q": "Le patient souffre-t-il d'une douleur chronique mal soulagée ou d'une maladie incurable, surtout s'il est âgé, isolé et de sexe masculin ?",
   "pourquoi": "La douleur sous-traitée et l'isolement augmentent fortement le risque suicidaire chez l'homme âgé.",
   "comment": "Le médecin évalue la douleur, l'isolement social et l'accès à une arme ou à des médicaments.",
   "oui": "dx:douleur", "non": "q_passif", "lo": "douleur ou maladie", "ln": "aucune"},
 "q_passif": {"e": "E3C", "q": "Les pensées de mort restent-elles passives, sans projet ni préparatifs ?",
   "pourquoi": "Une idéation passive relève d'un suivi ambulatoire rapproché, avec un plan de sécurité.",
   "comment": "Le médecin rédige avec le patient un plan de sécurité et fixe un rendez-vous proche.",
   "oui": "dx:ideation", "non": "imp:idees", "lo": "idées passives", "ln": "idées actives"},
 # É3D
 "q_contagion": {"e": "E3D", "q": "L'adolescent a-t-il été exposé au suicide d'un pair, à une sextorsion ou à un harcèlement en ligne ?",
   "pourquoi": "L'exposition au suicide et la honte du cyberharcèlement élèvent fortement le risque chez l'adolescent.",
   "comment": "Le médecin interroge l'adolescent seul sur les réseaux sociaux, les pairs et les menaces reçues.",
   "oui": "dx:contagion", "non": "q_equiv", "lo": "exposition", "ln": "pas d'exposition"},
 "q_equiv": {"e": "E3D", "q": "Le patient omet-il son insuline, multiplie-t-il les accidents ou pratique-t-il des jeux d'asphyxie ?",
   "pourquoi": "Des conduites à risque répétées peuvent cacher une intention suicidaire.",
   "comment": "Le médecin interroge sur l'observance, les accidents et les jeux dangereux, puis demande l'intention.",
   "oui": "dx:equivalents", "non": "imp:risque", "lo": "conduites à risque", "ln": "aucune"},
}

IMPASSES = {
 "geste": {"titre": "Le contexte du geste reste flou", "texte": "Le médecin garde le patient sous surveillance, réévalue le risque après stabilisation et organise un suivi actif avec contact dans les jours suivants."},
 "idees": {"titre": "Le niveau de risque reste incertain", "texte": "Le médecin ne laisse pas le patient seul et demande une évaluation psychiatrique le jour même."},
 "risque": {"titre": "Aucun risque caché ne se confirme", "texte": "Le médecin remet un plan de sécurité avec les numéros d'aide suisses (La Main Tendue 143, Pro Juventute 147 pour les jeunes, 144 en cas de danger) et revoit le patient rapidement."},
}

SORTIES = {
 "scarifications": [{"q": "Le patient exprime-t-il une intention de mourir ou un plan ?", "vers": "q_plan", "pourquoi": "Les automutilations augmentent le risque de suicide ultérieur."}],
 "ideation": [{"q": "Le patient a-t-il fait des préparatifs ou fixé une date ?", "vers": "q_plan", "pourquoi": "Un plan actif impose l'hospitalisation."}],
 "alcool": [{"q": "Les idées de mort persistent-elles après le dégrisement ?", "vers": "q_plan", "pourquoi": "Le risque réel se mesure une fois le patient sobre."}],
 "imv": [{"q": "L'ingestion comprenait-elle du paracétamol, ou la composition reste-t-elle inconnue ?", "vers": "q_parac", "pourquoi": "La paracétamolémie s'impose."}],
 "contagion": [{"q": "L'adolescent se coupe-t-il ou se blesse-t-il ?", "vers": "q_scarif", "pourquoi": "Des automutilations accompagnent souvent ce risque."}],
}
