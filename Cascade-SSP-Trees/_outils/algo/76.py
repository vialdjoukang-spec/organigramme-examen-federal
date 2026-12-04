SSP = (76, "S4.15")
# Algorithme décisionnel du SSP S4.15 (rétention urinaire) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Après avoir confirmé le globe, le médecin élimine l'abcès prostatique, le caillotage, l'atteinte médullaire et le paraphimosis.", "entree": "q_abces"},
 {"id": "E2", "n": "É2", "titre": "Classer la rétention selon son contexte", "but": "Le médecin sépare la rétention déclenchée, la rétention prostatique, l'obstacle de l'urètre et la rétention de la femme, car chaque contexte ouvre son propre étage.", "entree": "q_declencheur"},
 {"id": "E3A", "n": "É3A", "titre": "Rétention déclenchée : médicament, opération ou fécalome", "but": "Le médecin identifie le facteur réversible qui a fait basculer la vessie.", "entree": "q_med"},
 {"id": "E3B", "n": "É3B", "titre": "Prostate augmentée : adénome ou cancer", "but": "Le médecin juge la consistance de la prostate au toucher rectal.", "entree": "q_souple"},
 {"id": "E3C", "n": "É3C", "titre": "Prostate normale : obstacle urétral ou vessie faible", "but": "Le médecin cherche un calcul, une sténose, un col fermé ou un détrusor qui ne se contracte plus.", "entree": "q_coupure"},
 {"id": "E3D", "n": "É3D", "titre": "Rétention de la femme : prolapsus ou sphincter", "but": "Le médecin cherche un prolapsus qui coude l'urètre, puis un trouble du sphincter chez la femme jeune.", "entree": "q_prolapsus"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence vitale ne se dessine : le médecin cherche maintenant le contexte de la rétention.",
 "E2>E3A": "Un facteur déclenchant récent existe : le médecin l'identifie pour le corriger.",
 "E2>E3B": "La prostate est augmentée : le médecin sépare l'adénome du cancer.",
 "E2>E3C": "La prostate n'est pas augmentée : le médecin cherche un obstacle urétral ou une vessie faible.",
 "E2>E3D": "La patiente est une femme : le médecin cherche un prolapsus ou un trouble du sphincter.",
 "E3B>E3C": "La prostate n'explique pas la rétention : le médecin cherche un autre obstacle.",
 "E3D>E3C": "Ni prolapsus ni profil de Fowler : le médecin cherche une vessie hypoactive.",
}

Q = {
 # É1
 "q_abces": {"e": "E1", "q": "La rétention s'accompagne-t-elle de fièvre, de frissons et d'une prostate très douloureuse ou fluctuante ?",
   "pourquoi": "Une prostatite abcédée peut évoluer vers le choc septique ; une sonde urétrale risque de disséminer l'infection.",
   "comment": "Le médecin confirme le globe au BladderScan pour écarter une anurie à vessie vide, fait un toucher rectal doux, prélève hémocultures et urine et préfère un cathéter sus-pubien.",
   "oui": "dx:abces", "non": "q_caillots", "lo": "prostate infectée", "ln": "apyrétique"},
 "q_caillots": {"e": "E1", "q": "La rétention douloureuse suit-elle une hématurie avec caillots ?",
   "pourquoi": "Des caillots bouchent le col vésical et la vessie se distend en continuant à saigner.",
   "comment": "Le médecin pose une sonde rigide à trois voies, décaillote à la seringue et lance un lavage continu ; il vérifie l'hémoglobine et l'anticoagulation.",
   "oui": "dx:tamponnade", "non": "q_neuro", "lo": "caillotage", "ln": "urines claires"},
 "q_neuro": {"e": "E1", "q": "La rétention s'accompagne-t-elle d'un déficit sensitif ou moteur des jambes, ou d'une anesthésie en selle ?",
   "pourquoi": "Une atteinte de la moelle ou des racines sacrées paralyse la vessie ; il faut exclure d'abord une compression qui s'opère.",
   "comment": "Le médecin teste force, sensibilité, réflexes et tonus anal et demande une IRM médullaire en urgence.",
   "oui": "dx:myelite", "non": "q_paraph", "lo": "déficit", "ln": "examen normal"},
 "q_paraph": {"e": "E1", "q": "Le prépuce rétracté étrangle-t-il un gland œdématié ?",
   "pourquoi": "L'anneau prépucial comprime le gland et l'urètre, ce qui bloque la miction et menace la vascularisation du gland.",
   "comment": "Le médecin inspecte le gland et réduit le paraphimosis sous bloc pénien avant de drainer la vessie.",
   "oui": "dx:paraphimosis", "non": "q_declencheur", "lo": "paraphimosis", "ln": "prépuce libre"},
 # É2
 "q_declencheur": {"e": "E2", "q": "Un médicament, une opération, un accouchement ou une constipation ont-ils précédé la rétention de quelques jours ?",
   "pourquoi": "Un facteur aigu fait basculer une vessie fragile ; sa correction suffit souvent à rétablir la miction.",
   "comment": "Le médecin relit la liste des médicaments et interroge sur une intervention, un accouchement ou les selles récentes.",
   "oui": "q_med", "non": "q_homme", "lo": "déclencheur", "ln": "aucun déclencheur"},
 "q_homme": {"e": "E2", "q": "Le patient est-il un homme ?",
   "pourquoi": "Chez l'homme, la prostate et l'urètre long dominent les causes d'obstacle ; chez la femme, le prolapsus et les troubles fonctionnels dominent.",
   "comment": "Le médecin oriente l'examen vers le toucher rectal chez l'homme et l'examen gynécologique chez la femme.",
   "oui": "q_prostate", "non": "q_prolapsus", "lo": "homme", "ln": "femme"},
 "q_prostate": {"e": "E2", "q": "La prostate est-elle augmentée de volume au toucher rectal ?",
   "pourquoi": "Une prostate volumineuse comprime l'urètre et explique la plupart des rétentions de l'homme âgé.",
   "comment": "Le médecin fait le toucher rectal après avoir vidé la vessie et apprécie le volume, la consistance et les limites de la prostate.",
   "oui": "q_souple", "non": "q_coupure", "lo": "prostate augmentée", "ln": "prostate normale"},
 # É3A
 "q_med": {"e": "E3A", "q": "Un anticholinergique, un opioïde, un décongestionnant ou un antidépresseur tricyclique a-t-il été introduit récemment ?",
   "pourquoi": "Ces médicaments relâchent le détrusor ou contractent le col vésical, surtout chez l'homme qui a une prostate augmentée.",
   "comment": "Le médecin relit l'ordonnance et l'automédication, draine la vessie et arrête le médicament en cause.",
   "oui": "dx:iatrogene", "non": "q_postop", "lo": "médicament", "ln": "aucun médicament"},
 "q_postop": {"e": "E3A", "q": "La rétention suit-elle une rachianesthésie, une chirurgie ou un accouchement ?",
   "pourquoi": "L'anesthésie, la douleur et la distension per-opératoire inhibent temporairement le détrusor.",
   "comment": "Le médecin mesure le volume au BladderScan et pose une sonde aller-retour si le volume dépasse le seuil du protocole local.",
   "oui": "dx:postop", "non": "q_fecalome", "lo": "postopératoire", "ln": "pas d'intervention"},
 "q_fecalome": {"e": "E3A", "q": "Le toucher rectal montre-t-il un fécalome chez une personne âgée constipée ?",
   "pourquoi": "Une masse fécale dans le rectum comprime le col vésical et l'urètre.",
   "comment": "Le médecin fait le toucher rectal, évacue le fécalome et contrôle le résidu après évacuation.",
   "oui": "dx:fecalome", "non": "imp:retention", "lo": "fécalome", "ln": "rectum vide"},
 # É3B
 "q_souple": {"e": "E3B", "q": "La prostate est-elle souple et régulière, chez un homme qui avait un jet faible et des mictions fréquentes depuis des mois ?",
   "pourquoi": "Un adénome prostatique rétrécit progressivement l'urètre jusqu'à la décompensation aiguë.",
   "comment": "Le médecin draine la vessie, débute un alpha-bloquant et planifie un essai sans sonde.",
   "oui": "dx:hbp", "non": "q_pierreuse", "lo": "adénome", "ln": "prostate non adénomateuse"},
 "q_pierreuse": {"e": "E3B", "q": "La prostate est-elle dure, pierreuse, irrégulière ou mal limitée ?",
   "pourquoi": "Un cancer de la prostate localement avancé peut comprimer l'urètre et provoquer une rétention.",
   "comment": "Le médecin décrit la consistance au toucher rectal, dose le PSA après drainage et adresse le patient à l'urologue.",
   "oui": "dx:cancerprost", "non": "q_coupure", "lo": "prostate suspecte", "ln": "prostate souple"},
 # É3C
 "q_coupure": {"e": "E3C", "q": "Le jet s'est-il interrompu brutalement avec une douleur au méat ou au bout du pénis ?",
   "pourquoi": "Un calcul ou un corps étranger bloqué dans l'urètre interdit tout sondage forcé.",
   "comment": "Le médecin palpe l'urètre, demande une radiographie ou un scanner et préfère un cathéter sus-pubien.",
   "oui": "dx:calcul", "non": "q_butee", "lo": "calcul enclavé", "ln": "pas d'arrêt brutal"},
 "q_butee": {"e": "E3C", "q": "La sonde bute-t-elle dans l'urètre chez un patient qui avait un jet faible ancien, une urétrite ou un sondage antérieur ?",
   "pourquoi": "Une sténose cicatricielle rétrécit l'urètre ; forcer la sonde crée une fausse route.",
   "comment": "Le médecin arrête la tentative à la butée, pose un cathéter sus-pubien et demande une urétrographie.",
   "oui": "dx:stenose", "non": "q_col", "lo": "sténose", "ln": "urètre libre"},
 "q_col": {"e": "E3C", "q": "Un homme jeune a-t-il une dysurie ancienne avec un urètre libre et une prostate normale ?",
   "pourquoi": "Un col vésical qui ne s'ouvre pas pendant la miction gêne l'écoulement sans obstacle anatomique.",
   "comment": "Le médecin mesure la débitmétrie et le résidu et demande un bilan urodynamique.",
   "oui": "dx:col", "non": "q_hypoactif", "lo": "col vésical", "ln": "pas de dysurie"},
 "q_hypoactif": {"e": "E3C", "q": "Un résidu élevé et indolore existe-t-il chez un diabétique ancien, sans obstacle retrouvé ?",
   "pourquoi": "La neuropathie diabétique émousse la sensation de besoin et affaiblit la contraction du détrusor.",
   "comment": "Le médecin mesure le résidu à plusieurs reprises, demande un bilan urodynamique et enseigne les auto-sondages.",
   "oui": "dx:hypoactif", "non": "imp:retention", "lo": "détrusor faible", "ln": "aucun profil"},
 # É3D
 "q_prolapsus": {"e": "E3D", "q": "Un prolapsus génital de stade III ou IV est-il visible, ou un utérus gravide rétrofléchi s'enclave-t-il dans le pelvis ?",
   "pourquoi": "Une cystocèle importante coude l'urètre et empêche la vessie de se vider.",
   "comment": "Le médecin dose la bêta-hCG chez la femme en âge de procréer, examine la patiente en poussée, réduit le prolapsus et contrôle le résidu après la réduction.",
   "oui": "dx:prolapsus", "non": "q_fowler", "lo": "prolapsus", "ln": "pas de prolapsus"},
 "q_fowler": {"e": "E3D", "q": "Une femme jeune a-t-elle une rétention indolore sans cause neurologique ni prolapsus ?",
   "pourquoi": "Un sphincter urétral qui ne se relâche pas empêche la miction malgré une vessie normale.",
   "comment": "Le médecin vérifie l'examen neurologique et adresse la patiente pour un bilan urodynamique avec électromyographie du sphincter.",
   "oui": "dx:fowler", "non": "q_hypoactif", "lo": "Fowler", "ln": "autre profil"},
}

IMPASSES = {
 "retention": {"titre": "La cause de la rétention reste indéterminée", "texte": "Le médecin draine la vessie, mesure la diurèse et la créatinine et adresse le patient à l'urologue pour une cystoscopie et un bilan urodynamique."},
}

SORTIES = {
 "hbp": [{"q": "La prostate est-elle dure ou le PSA anormalement élevé ?", "vers": "q_pierreuse", "pourquoi": "Un cancer peut coexister avec l'adénome."},
         {"q": "Le patient devient-il fébrile ?", "vers": "q_abces", "pourquoi": "Une prostatite ou un abcès peuvent compliquer la rétention."}],
 "iatrogene": [{"q": "La rétention persiste-t-elle après l'arrêt du médicament ?", "vers": "q_homme", "pourquoi": "Le médicament n'a fait que démasquer un obstacle sous-jacent."}],
 "postop": [{"q": "La rétention persiste-t-elle ou un déficit des jambes apparaît-il ?", "vers": "q_neuro", "pourquoi": "Un hématome épidural peut suivre une rachianesthésie."}],
 "fowler": [{"q": "Un signe neurologique apparaît-il à l'examen ?", "vers": "q_neuro", "pourquoi": "Une sclérose en plaques ou une myélite doivent être exclues."}],
 "fecalome": [{"q": "La rétention persiste-t-elle après l'évacuation du fécalome ?", "vers": "q_homme", "pourquoi": "Le médecin cherche un obstacle associé."}],
}
