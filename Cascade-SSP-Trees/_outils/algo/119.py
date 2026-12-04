SSP = (119, "S9.3")
# Algorithme décisionnel du SSP S9.3 (modification du comportement) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence neurologique ou psychiatrique", "but": "Le médecin écarte d'abord un AVC, une confusion, une catatonie, une manie et une psychose aiguë, car elles mettent en danger le patient ou l'entourage.", "entree": "q_avc"},
 {"id": "E2", "n": "É2", "titre": "Classer le changement selon le terrain et la cause probable", "but": "Le médecin sépare le sujet âgé ou malade du foie, le changement lié à un produit, le jeune au tableau atypique et le trouble de l'humeur ou du développement.", "entree": "q_age"},
 {"id": "E3A", "n": "É3A", "titre": "Sujet âgé ou malade chronique", "but": "Le médecin recherche une infection cachée, une encéphalopathie hépatique puis un trouble neurocognitif.", "entree": "q_infection"},
 {"id": "E3B", "n": "É3B", "titre": "Médicament ou substance", "but": "Le médecin distingue l'effet d'un médicament de la consommation de substances.", "entree": "q_medicament"},
 {"id": "E3C", "n": "É3C", "titre": "Jeune au tableau atypique ou psychotique", "but": "Le médecin recherche une cause neurologique avant de retenir une schizophrénie débutante.", "entree": "q_lesion"},
 {"id": "E3D", "n": "É3D", "titre": "Humeur et développement", "but": "Le médecin recherche une hypomanie, une dépression ou un autisme.", "entree": "q_bipolaire"},
]

PASSAGES = {
 "E1>E2": "La vigilance est claire, le début progressif et le danger contrôlé : le médecin classe le changement selon le terrain.",
 "E2>E3A": "Le patient est âgé ou malade du foie : le médecin cherche une cause somatique avant une démence.",
 "E2>E3B": "Un produit précède le changement : le médecin précise lequel.",
 "E2>E3C": "Le patient jeune présente un tableau atypique : le médecin cherche une lésion avant une psychose.",
 "E2>E3D": "Aucun terrain particulier ni produit ne se dégage : le médecin cherche un trouble de l'humeur ou du développement.",
}

Q = {
 # É1
 "q_avc": {"e": "E1", "q": "Le comportement a-t-il changé brutalement, en quelques minutes, ou avec une céphalée violente ?",
   "pourquoi": "Un AVC frontal ou une hémorragie méningée change le comportement sans déficit moteur évident.",
   "comment": "Le médecin note l'heure de début, réalise un examen neurologique et demande un scanner cérébral en urgence.",
   "oui": "dx:avc", "non": "q_delirium", "lo": "début brutal", "ln": "début progressif"},
 "q_delirium": {"e": "E1", "q": "L'attention est-elle troublée depuis peu, avec une confusion qui fluctue dans la journée ?",
   "pourquoi": "Le delirium traduit une agression du corps sur le cerveau, et sa cause doit être trouvée.",
   "comment": "Le médecin applique le CAM, mesure les signes vitaux et la glycémie et recherche une cause somatique ou médicamenteuse.",
   "oui": "dx:delirium", "non": "q_catatonie", "lo": "delirium", "ln": "attention stable"},
 "q_catatonie": {"e": "E1", "q": "Le patient reste-t-il immobile et muet, refuse-t-il de boire ou garde-t-il des postures figées ?",
   "pourquoi": "La catatonie conduit à la déshydratation, et sa forme maligne peut tuer.",
   "comment": "Le médecin recherche les signes de catatonie, mesure la température et les CK et réalise un test aux benzodiazépines.",
   "oui": "dx:catatonie", "non": "q_manie", "lo": "catatonie", "ln": "motricité normale"},
 "q_manie": {"e": "E1", "q": "Le patient ne dort plus, est-il euphorique ou irritable et se met-il en danger ?",
   "pourquoi": "La manie pousse à des actes dangereux et ruineux et épuise le patient.",
   "comment": "Le médecin évalue le sommeil, le discours et le danger et écarte une intoxication.",
   "oui": "dx:manie", "non": "q_psychose", "lo": "manie", "ln": "humeur stable"},
 "q_psychose": {"e": "E1", "q": "Le patient, la vigilance claire, entend-il des voix ou exprime-t-il des idées délirantes ?",
   "pourquoi": "Une psychose aiguë peut conduire à des actes dangereux, et la vigilance claire la distingue d'un delirium.",
   "comment": "Le médecin vérifie la vigilance, recherche les hallucinations et le délire et évalue le danger.",
   "oui": "dx:psychose", "non": "q_age", "lo": "psychose", "ln": "pas de délire"},
 # É2
 "q_age": {"e": "E2", "q": "Le patient est-il âgé, ou atteint d'une maladie chronique du foie ?",
   "pourquoi": "Chez le sujet âgé ou cirrhotique, une cause somatique change souvent le comportement.",
   "comment": "Le médecin note l'âge, les antécédents et l'état antérieur.",
   "oui": "q_infection", "non": "q_produit", "lo": "terrain fragile", "ln": "autre terrain"},
 "q_produit": {"e": "E2", "q": "Un médicament ou une substance précèdent-ils le changement ?",
   "pourquoi": "Les corticoïdes, certains antiépileptiques, les agonistes dopaminergiques et les drogues modifient le comportement.",
   "comment": "Le médecin relit les médicaments et interroge sur l'alcool, le cannabis et les stimulants.",
   "oui": "q_medicament", "non": "q_atypique", "lo": "produit", "ln": "aucun produit"},
 "q_atypique": {"e": "E2", "q": "Le patient jeune présente-t-il un repli, des idées bizarres, des mouvements anormaux ou un trouble qui résiste au traitement ?",
   "pourquoi": "Un tableau atypique chez le jeune fait rechercher une lésion du cerveau ou une psychose débutante.",
   "comment": "Le médecin interroge les proches sur l'évolution et réalise un examen neurologique.",
   "oui": "q_lesion", "non": "q_bipolaire", "lo": "tableau atypique", "ln": "tableau thymique"},
 # É3A
 "q_infection": {"e": "E3A", "q": "La bandelette urinaire, l'auscultation ou le toucher rectal révèlent-ils une infection ou un fécalome ?",
   "pourquoi": "Chez le sujet âgé, une infection ou un fécalome se manifestent souvent sans fièvre, par un changement de comportement.",
   "comment": "Le médecin examine les poumons et l'abdomen, recherche un globe vésical et fait une bandelette urinaire.",
   "oui": "dx:infection", "non": "q_hepatique", "lo": "cause somatique", "ln": "bilan négatif"},
 "q_hepatique": {"e": "E3A", "q": "Le patient cirrhotique présente-t-il un astérixis ou une inversion du sommeil ?",
   "pourquoi": "Le foie malade n'élimine plus l'ammoniac, qui perturbe le cerveau.",
   "comment": "Le médecin recherche l'astérixis bras tendus et un facteur déclenchant, et écarte un hématome sous-dural.",
   "oui": "dx:hepatique", "non": "q_demence", "lo": "encéphalopathie hépatique", "ln": "pas d'astérixis"},
 "q_demence": {"e": "E3A", "q": "Les proches décrivent-ils un changement progressif sur des mois avec une perte d'autonomie ?",
   "pourquoi": "Un trouble neurocognitif modifie le comportement lentement, et le patient l'ignore souvent.",
   "comment": "Le médecin interroge les proches, réalise un test cognitif et demande un bilan et une imagerie.",
   "oui": "dx:demence", "non": "imp:age", "lo": "trouble neurocognitif", "ln": "aucun profil"},
 # É3B
 "q_medicament": {"e": "E3B", "q": "Le changement a-t-il suivi un corticoïde, le lévétiracétam ou un agoniste dopaminergique ?",
   "pourquoi": "Ces médicaments agissent sur l'humeur, les impulsions ou l'axe du stress.",
   "comment": "Le médecin établit la chronologie et discute la réduction ou le remplacement du produit.",
   "oui": "dx:medicament", "non": "q_substances", "lo": "médicament", "ln": "aucun médicament"},
 "q_substances": {"e": "E3B", "q": "L'adolescent ou le jeune adulte a-t-il changé de fréquentations, abandonné l'école ou inversé son sommeil ?",
   "pourquoi": "Ces indices trahissent une consommation de substances qui dérègle la motivation.",
   "comment": "Le médecin interroge le jeune seul avec un outil de dépistage.",
   "oui": "dx:substances", "non": "imp:produit", "lo": "consommation", "ln": "aucun profil"},
 # É3C
 "q_lesion": {"e": "E3C", "q": "Le patient présente-t-il des mouvements anormaux, un signe neurologique ou un trouble qui résiste au traitement avant 45 ans ?",
   "pourquoi": "Une tumeur frontale, la maladie de Huntington ou de Wilson se révèlent par des troubles psychiques.",
   "comment": "Le médecin réalise un examen neurologique, recherche un anneau de Kayser-Fleischer et demande une IRM.",
   "oui": "dx:lesion", "non": "q_schizo", "lo": "cause neurologique", "ln": "examen normal"},
 "q_schizo": {"e": "E3C", "q": "Le jeune s'isole-t-il, néglige-t-il son hygiène et tient-il des propos étranges depuis des mois ?",
   "pourquoi": "Une phase prodromique précède souvent le premier épisode psychotique.",
   "comment": "Le médecin recherche des signes psychotiques atténués et une consommation de cannabis et adresse à un centre d'intervention précoce.",
   "oui": "dx:schizo", "non": "imp:jeune", "lo": "schizophrénie débutante", "ln": "aucun profil"},
 # É3D
 "q_bipolaire": {"e": "E3D", "q": "Le patient dort-il moins sans fatigue, avec une énergie et des idées qui débordent depuis quelques jours ?",
   "pourquoi": "L'hypomanie traduit un trouble bipolaire, et un antidépresseur peut la déclencher.",
   "comment": "Le médecin recherche des épisodes dépressifs antérieurs et un antidépresseur récent.",
   "oui": "dx:bipolaire", "non": "q_depression", "lo": "hypomanie", "ln": "sommeil normal"},
 "q_depression": {"e": "E3D", "q": "Le patient s'est-il retiré, irritable ou apathique, depuis au moins deux semaines ?",
   "pourquoi": "La dépression se présente souvent par un changement de comportement, surtout chez le jeune.",
   "comment": "Le médecin recherche les critères dépressifs et le risque suicidaire.",
   "oui": "dx:depression", "non": "q_tsa", "lo": "dépression", "ln": "humeur conservée"},
 "q_tsa": {"e": "E3D", "q": "L'enfant pointe-t-il peu, regarde-t-il peu et tolère-t-il mal les changements de routine ?",
   "pourquoi": "Le trouble du spectre de l'autisme modifie la communication et la flexibilité depuis la petite enfance.",
   "comment": "Le médecin applique un outil de dépistage et adresse à un centre spécialisé.",
   "oui": "dx:tsa", "non": "imp:humeur", "lo": "autisme", "ln": "aucun profil"},
}

IMPASSES = {
 "age": {"titre": "Aucune cause ne se confirme chez le sujet âgé", "texte": "Le médecin complète le bilan sanguin, relit les médicaments et demande une imagerie cérébrale."},
 "produit": {"titre": "Le rôle du produit reste incertain", "texte": "Le médecin demande un dépistage toxicologique et revoit le patient après l'arrêt du produit suspect."},
 "jeune": {"titre": "Le tableau atypique reste inexpliqué", "texte": "Le médecin demande une IRM, un EEG et un bilan métabolique et adresse au psychiatre."},
 "humeur": {"titre": "Aucun trouble de l'humeur ni du développement ne se confirme", "texte": "Le médecin recherche un trouble de la personnalité ou un facteur de stress et propose un avis psychiatrique."},
}

SORTIES = {
 "depression": [{"q": "Le patient exprime-t-il des idées de mort ?", "vers": "imp:humeur", "pourquoi": "Le risque suicidaire impose une évaluation et une protection immédiates."}],
 "demence": [{"q": "Le changement s'est-il aggravé en quelques jours ?", "vers": "q_delirium", "pourquoi": "Un delirium se superpose souvent à une démence."}],
 "schizo": [{"q": "Le patient consomme-t-il du cannabis ou des stimulants ?", "vers": "q_substances", "pourquoi": "Une substance peut déclencher ou imiter une psychose."}],
 "bipolaire": [{"q": "Le patient se met-il en danger ou ne dort-il plus du tout ?", "vers": "q_manie", "pourquoi": "L'hypomanie peut évoluer vers une manie qui impose l'hospitalisation."}],
 "medicament": [{"q": "Le patient devient-il confus ou somnolent ?", "vers": "q_delirium", "pourquoi": "Un médicament peut provoquer un delirium."}],
}
