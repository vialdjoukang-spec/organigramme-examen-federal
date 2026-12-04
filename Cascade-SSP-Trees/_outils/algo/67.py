SSP = (67, "S4.6")
# Algorithme décisionnel du SSP S4.6 (masse pelvienne) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin dose d'abord la bêta-hCG, cherche la torsion et l'hémorragie, puis vide la vessie pour écarter un faux aspect de masse.", "entree": "q_hcg"},
 {"id": "E2", "n": "É2", "titre": "Classer la masse pelvienne", "but": "Le médecin sépare la masse fébrile, la masse après la ménopause, la masse utérine ou tubaire et la masse ovarienne de la femme jeune.", "entree": "q_fievre"},
 {"id": "E3A", "n": "É3A", "titre": "Masse pelvienne fébrile", "but": "Le médecin cherche un abcès tubo-ovarien, appendiculaire ou sigmoïdien.", "entree": "q_abces"},
 {"id": "E3B", "n": "É3B", "titre": "Masse après la ménopause", "but": "Le médecin considère toute masse évolutive comme maligne jusqu'à preuve du contraire.", "entree": "q_ovaire"},
 {"id": "E3C", "n": "É3C", "titre": "Masse utérine ou tubaire", "but": "Le médecin distingue les fibromes de l'hydrosalpinx.", "entree": "q_fibrome"},
 {"id": "E3D", "n": "É3D", "titre": "Masse ovarienne de la femme non ménopausée", "but": "Le médecin cherche un tératome ou un endométriome avant de retenir un kyste fonctionnel.", "entree": "q_dermoide"},
]

PASSAGES = {
 "E1>E2": "La bêta-hCG est négative, la vessie est vide et aucune urgence ne se dessine : le médecin classe la masse.",
 "E2>E3A": "La patiente a de la fièvre : le médecin cherche un abcès.",
 "E2>E3B": "La patiente est ménopausée : le médecin cherche un cancer.",
 "E2>E3C": "La masse fait corps avec l'utérus ou la trompe : le médecin précise sa nature.",
 "E2>E3D": "La masse est ovarienne chez une femme non ménopausée : le médecin précise sa nature.",
 "E3C>E3D": "La masse n'est ni utérine ni tubaire : le médecin l'explore comme une masse ovarienne.",
}

Q = {
 # É1
 "q_hcg": {"e": "E1", "q": "La bêta-hCG est-elle positive ?",
   "pourquoi": "Une grossesse explique une augmentation de volume pelvien, mais une grossesse extra-utérine peut saigner massivement.",
   "comment": "Le médecin réalise un test urinaire, puis un dosage sanguin et une échographie endovaginale.",
   "oui": "q_geu", "non": "q_torsion", "lo": "positive", "ln": "négative"},
 "q_geu": {"e": "E1", "q": "L'utérus est-il vide à l'échographie chez une patiente douloureuse ?",
   "pourquoi": "Un utérus vide avec une bêta-hCG positive et une douleur fait craindre une grossesse extra-utérine rompue.",
   "comment": "Le médecin cherche un sac intra-utérin, un hémopéritoine et une masse annexielle, calcule l'index de choc, vérifie le groupe Rhésus et appelle le gynécologue ; un pseudo-sac sans vésicule vitelline ne doit jamais rassurer.",
   "oui": "dx:geu", "non": "dx:grossesse", "lo": "utérus vide", "ln": "sac intra-utérin"},
 "q_torsion": {"e": "E1", "q": "Une douleur pelvienne brutale avec nausées ou vomissements survient-elle sur une masse ovarienne ?",
   "pourquoi": "L'annexe qui tourne sur son pédicule perd sa vascularisation ; un Doppler normal n'exclut pas la torsion.",
   "comment": "Le médecin palpe une masse latérale sensible et demande une échographie puis une cœlioscopie de détorsion.",
   "oui": "dx:torsion", "non": "q_corpsjaune", "lo": "douleur brutale", "ln": "douleur progressive"},
 "q_corpsjaune": {"e": "E1", "q": "La douleur brutale s'accompagne-t-elle d'un épanchement dans le Douglas, avec une bêta-hCG négative ?",
   "pourquoi": "Un kyste du corps jaune peut se rompre en deuxième partie de cycle et saigner dans le péritoine.",
   "comment": "Le médecin date le cycle, cherche un hémopéritoine à l'échographie et suit l'hémoglobine.",
   "oui": "dx:corpsjaune", "non": "q_globe", "lo": "hémopéritoine", "ln": "pas d'épanchement"},
 "q_globe": {"e": "E1", "q": "La matité médiane et convexe disparaît-elle après le sondage vésical ?",
   "pourquoi": "Une vessie distendue imite une masse pelvienne ; le sondage tranche et soulage.",
   "comment": "Le médecin percute l'hypogastre, mesure le volume vésical au BladderScan et pose une sonde.",
   "oui": "dx:globe", "non": "q_fievre", "lo": "globe", "ln": "masse persistante"},
 # É2
 "q_fievre": {"e": "E2", "q": "La patiente a-t-elle de la fièvre ?",
   "pourquoi": "Une masse pelvienne fébrile est un abcès jusqu'à preuve du contraire.",
   "comment": "Le médecin mesure la température et dose la CRP et les leucocytes.",
   "oui": "q_abces", "non": "q_menopause", "lo": "fébrile", "ln": "apyrétique"},
 "q_menopause": {"e": "E2", "q": "La patiente est-elle ménopausée ?",
   "pourquoi": "Après la ménopause, l'ovaire ne produit plus de kyste fonctionnel : une masse évolutive est maligne jusqu'à preuve du contraire.",
   "comment": "Le médecin date les dernières règles.",
   "oui": "q_ovaire", "non": "q_uterine", "lo": "ménopausée", "ln": "non ménopausée"},
 "q_uterine": {"e": "E2", "q": "La masse fait-elle corps avec l'utérus ou suit-elle le trajet de la trompe ?",
   "pourquoi": "L'organe porteur oriente vers un fibrome, une lésion tubaire ou une lésion ovarienne.",
   "comment": "Le médecin réalise un toucher vaginal combiné au palper abdominal, puis une échographie endovaginale.",
   "oui": "q_fibrome", "non": "q_dermoide", "lo": "utérine ou tubaire", "ln": "ovarienne"},
 # É3A
 "q_abces": {"e": "E3A", "q": "La masse annexielle fébrile s'accompagne-t-elle d'une douleur à la mobilisation du col ?",
   "pourquoi": "Une salpingite peut évoluer vers un abcès tubo-ovarien qui menace de se rompre.",
   "comment": "Le médecin réalise un toucher vaginal, demande une échographie et débute une antibiothérapie intraveineuse.",
   "oui": "dx:abces", "non": "q_appendice", "lo": "abcès annexiel", "ln": "col indolore"},
 "q_appendice": {"e": "E3A", "q": "La masse fébrile s'accompagne-t-elle d'un ténesme ou d'une douleur de la fosse iliaque droite ?",
   "pourquoi": "Une appendicite pelvienne perforée forme un abcès dans le cul-de-sac de Douglas.",
   "comment": "Le médecin réalise un toucher rectal douloureux à droite et demande un scanner.",
   "oui": "dx:appendice", "non": "q_sigmoide", "lo": "Douglas douloureux", "ln": "profil absent"},
 "q_sigmoide": {"e": "E3A", "q": "La masse siège-t-elle en fosse iliaque gauche chez une patiente qui a une diverticulose ou des troubles du transit ?",
   "pourquoi": "Une diverticulite ou un cancer sigmoïdien forment une masse inflammatoire ; seule la coloscopie exclut le cancer.",
   "comment": "Le médecin palpe la fosse iliaque gauche, demande un scanner puis une coloscopie à distance.",
   "oui": "dx:sigmoide", "non": "imp:fievre", "lo": "masse sigmoïdienne", "ln": "profil absent"},
 # É3B
 "q_ovaire": {"e": "E3B", "q": "La masse ovarienne s'accompagne-t-elle d'une ascite, ou présente-t-elle des végétations ou des cloisons épaisses ?",
   "pourquoi": "Un cancer épithélial de l'ovaire dissémine dans le péritoine et produit une ascite.",
   "comment": "Le médecin cherche une matité des flancs, dose le CA-125 et adresse en oncologie gynécologique.",
   "oui": "dx:ovaire", "non": "q_sarcome", "lo": "masse suspecte", "ln": "masse simple"},
 "q_sarcome": {"e": "E3B", "q": "Un fibrome connu grossit-il après la ménopause ?",
   "pourquoi": "Un fibrome régresse après la ménopause ; une croissance fait suspecter un léiomyosarcome.",
   "comment": "Le médecin compare les échographies successives et demande une IRM pelvienne.",
   "oui": "dx:sarcome", "non": "imp:menopause", "lo": "fibrome qui grossit", "ln": "fibrome stable"},
 # É3C
 "q_fibrome": {"e": "E3C", "q": "L'utérus est-il augmenté de volume et bosselé ?",
   "pourquoi": "Des fibromes déforment l'utérus et peuvent donner des règles abondantes et une pesanteur.",
   "comment": "Le médecin palpe l'utérus et demande une échographie pelvienne.",
   "oui": "dx:fibrome", "non": "q_hydrosalpinx", "lo": "utérus bosselé", "ln": "utérus normal"},
 "q_hydrosalpinx": {"e": "E3C", "q": "L'échographie montre-t-elle une masse liquidienne tubulaire séparée de l'ovaire ?",
   "pourquoi": "Une trompe obstruée après infection se remplit de liquide.",
   "comment": "Le médecin demande une échographie endovaginale qui distingue la trompe de l'ovaire.",
   "oui": "dx:hydrosalpinx", "non": "q_dermoide", "lo": "masse tubulaire", "ln": "masse non tubaire"},
 # É3D
 "q_dermoide": {"e": "E3D", "q": "La masse ovarienne contient-elle de la graisse ou des calcifications à l'imagerie ?",
   "pourquoi": "Un tératome mature contient des tissus des trois feuillets ; il s'opère pour éviter la torsion.",
   "comment": "Le médecin demande une échographie, puis une IRM qui confirme la graisse.",
   "oui": "dx:dermoide", "non": "q_endometriome", "lo": "graisse", "ln": "pas de graisse"},
 "q_endometriome": {"e": "E3D", "q": "Le kyste persistant a-t-il un contenu homogène en verre dépoli chez une patiente dysménorrhéique ?",
   "pourquoi": "Un implant d'endométriose dans l'ovaire saigne à chaque cycle et forme un kyste chocolat.",
   "comment": "Le médecin interroge sur la dysménorrhée et la dyspareunie et compare deux échographies à quelques cycles d'intervalle.",
   "oui": "dx:endometriome", "non": "q_kyste", "lo": "kyste chocolat", "ln": "profil absent"},
 "q_kyste": {"e": "E3D", "q": "Le kyste est-il simple, uniloculaire et anéchogène chez une femme jeune ?",
   "pourquoi": "Un kyste fonctionnel naît d'un follicule ou d'un corps jaune et régresse en quelques cycles.",
   "comment": "Le médecin demande une échographie de contrôle après deux à trois cycles.",
   "oui": "dx:kyste", "non": "imp:ovaire", "lo": "kyste simple", "ln": "kyste complexe"},
}

IMPASSES = {
 "fievre": {"titre": "La masse fébrile reste inexpliquée", "texte": "Le médecin demande un scanner abdomino-pelvien et un avis chirurgical et gynécologique."},
 "menopause": {"titre": "La masse reste indéterminée", "texte": "Le médecin demande une IRM pelvienne et un CA-125 et adresse la patiente à un centre d'oncologie gynécologique."},
 "ovaire": {"titre": "La masse ovarienne reste indéterminée", "texte": "Le médecin classe la masse selon les critères IOTA par une échographie experte et demande une IRM si elle reste indéterminée."},
}

SORTIES = {
 "kyste": [{"q": "Le kyste persiste-t-il après trois cycles ou devient-il complexe ?", "vers": "q_dermoide", "pourquoi": "Un kyste fonctionnel régresse ; sa persistance impose de préciser sa nature."}],
 "fibrome": [{"q": "Le fibrome grossit-il après la ménopause ?", "vers": "q_sarcome", "pourquoi": "Une croissance après la ménopause fait suspecter un sarcome."}],
 "endometriome": [{"q": "La patiente est-elle ménopausée ou la masse change-t-elle d'aspect ?", "vers": "q_ovaire", "pourquoi": "Un endométriome peut se transformer en cancer de l'ovaire."}],
 "grossesse": [{"q": "La patiente a-t-elle une douleur ou des saignements ?", "vers": "q_torsion", "pourquoi": "Un kyste du corps jaune gravidique peut tourner pendant la grossesse."}],
}
