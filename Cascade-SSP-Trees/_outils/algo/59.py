SSP = (59, "S3.8")
# Algorithme décisionnel du SSP S3.8 (diarrhée) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin évalue d'abord la déshydratation et le sepsis, puis cherche le SHU et la colite à Clostridioides difficile.", "entree": "q_nourrisson"},
 {"id": "E2", "n": "É2", "titre": "Classer la diarrhée", "but": "Le médecin sépare la diarrhée aiguë de la diarrhée chronique, puis la diarrhée inflammatoire, la malabsorption et la diarrhée sans signe d'alarme.", "entree": "q_aigue"},
 {"id": "E3A", "n": "É3A", "titre": "Diarrhée aiguë", "but": "Le médecin cherche un médicament ou un parasite avant de retenir une gastro-entérite bénigne.", "entree": "q_medic"},
 {"id": "E3B", "n": "É3B", "titre": "Diarrhée chronique inflammatoire ou nocturne", "but": "Le médecin cherche une MICI ou une tumeur endocrine, qui imposent l'endoscopie ou le dosage hormonal.", "entree": "q_mici"},
 {"id": "E3C", "n": "É3C", "titre": "Malabsorption", "but": "Le médecin distingue l'atteinte de la muqueuse, le manque d'enzymes pancréatiques et l'intolérance aux sucres.", "entree": "q_coeliaque"},
 {"id": "E3D", "n": "É3D", "titre": "Diarrhée chronique sans signe d'alarme", "but": "Le médecin cherche une colite microscopique avant de retenir un intestin irritable.", "entree": "q_colmicro"},
]

PASSAGES = {
 "E1>E2": "Le patient n'est ni déshydraté gravement ni septique : le médecin classe maintenant la diarrhée.",
 "E2>E3A": "La diarrhée dure depuis moins de 2 semaines : le médecin cherche sa cause.",
 "E2>E3B": "La diarrhée chronique est sanglante, nocturne ou inflammatoire : le médecin cherche une cause organique.",
 "E2>E3C": "Les selles sont grasses ou liées à certains aliments : le médecin cherche une malabsorption.",
 "E2>E3D": "La diarrhée chronique n'a aucun signe d'alarme : le médecin cherche une colite microscopique ou un intestin irritable.",
 "E3B>E3C": "Aucune cause inflammatoire ou endocrine ne se confirme : le médecin cherche une malabsorption.",
 "E3C>E3D": "Aucune malabsorption ne se confirme : le médecin cherche une colite microscopique ou un intestin irritable.",
}

Q = {
 # É1
 "q_nourrisson": {"e": "E1", "q": "Le nourrisson est-il léthargique, avec des yeux creux, un pli cutané persistant ou une perte de poids importante ?",
   "pourquoi": "Le nourrisson déshydraté garde une pression normale jusqu'à une décompensation brutale.",
   "comment": "Le médecin pèse l'enfant, mesure le temps de recoloration, cherche une fontanelle déprimée et évalue la vigilance.",
   "oui": "dx:nourrisson", "non": "q_neutro", "lo": "déshydratation sévère", "ln": "enfant hydraté ou adulte"},
 "q_neutro": {"e": "E1", "q": "Le patient sous chimiothérapie ou immunothérapie anticancéreuse a-t-il de la fièvre, des douleurs abdominales ou au moins sept selles par jour de plus que d'habitude ?",
   "pourquoi": "Une entérocolite neutropénique ou une colite immuno-induite progresse vite et relève de l'oncologie urgente.",
   "comment": "Le médecin dose les neutrophiles, mesure la température et appelle l'oncologue ; une neutropénie fébrile impose l'antibiothérapie intraveineuse dans la première heure.",
   "oui": "dx:neutro", "non": "q_shu", "lo": "traitement oncologique", "ln": "aucun"},
 "q_shu": {"e": "E1", "q": "Après une diarrhée sanglante, le patient devient-il pâle, urine-t-il peu ou présente-t-il des pétéchies ?",
   "pourquoi": "La toxine Shiga lèse l'endothélium des capillaires rénaux et provoque anémie hémolytique, thrombopénie et insuffisance rénale.",
   "comment": "Le médecin dose hémoglobine, plaquettes, créatinine et LDH, cherche des schizocytes, évite les antibiotiques et ne remplit qu'en l'absence d'anurie, d'œdème pulmonaire ou d'HTA sévère, sous bilan entrées-sorties et poids biquotidien.",
   "oui": "dx:shu", "non": "q_cdiff", "lo": "triade du SHU", "ln": "aucun signe"},
 "q_cdiff": {"e": "E1", "q": "La diarrhée survient-elle pendant ou après un antibiotique, ou à l'hôpital, avec fièvre, douleur abdominale, leucocytose ou créatinine en hausse ?",
   "pourquoi": "Les antibiotiques détruisent la flore et laissent proliférer Clostridioides difficile, dont la colite peut devenir fulminante ; la fièvre, la leucocytose et l'atteinte rénale en signent la gravité.",
   "comment": "Le médecin relit les traitements des trois derniers mois, recherche la toxine dans les selles et dose leucocytes et créatinine.",
   "oui": "dx:cdiff", "non": "q_invasive", "lo": "antibiotique récent", "ln": "aucun antibiotique"},
 "q_invasive": {"e": "E1", "q": "La diarrhée fébrile et sanglante s'accompagne-t-elle d'une hypotension ou d'une tachycardie ?",
   "pourquoi": "Une bactérie invasive franchit la muqueuse colique et peut provoquer un choc septique.",
   "comment": "Le médecin prend la pression et le pouls, prélève des hémocultures et une coproculture et débute l'antibiotique ; il ne donne jamais de lopéramide.",
   "oui": "dx:invasive", "non": "q_aigue", "lo": "sepsis", "ln": "hémodynamique stable"},
 # É2
 "q_aigue": {"e": "E2", "q": "La diarrhée dure-t-elle depuis moins de 2 semaines ?",
   "pourquoi": "Une diarrhée aiguë est le plus souvent infectieuse ou médicamenteuse ; une diarrhée chronique demande un bilan organique.",
   "comment": "Le médecin date le début des selles liquides et leur fréquence.",
   "oui": "q_medic", "non": "q_inflam", "lo": "aiguë", "ln": "chronique"},
 "q_inflam": {"e": "E2", "q": "La diarrhée chronique est-elle sanglante, nocturne ou accompagnée d'une calprotectine fécale élevée ?",
   "pourquoi": "Une diarrhée qui réveille ou saigne trahit une cause organique et non fonctionnelle.",
   "comment": "Le médecin interroge sur les selles nocturnes et le sang, dose la CRP et la calprotectine fécale.",
   "oui": "q_mici", "non": "q_malabs", "lo": "signe organique", "ln": "aucun"},
 "q_malabs": {"e": "E2", "q": "Les selles sont-elles grasses et volumineuses, ou la diarrhée suit-elle certains aliments ?",
   "pourquoi": "Une stéatorrhée ou une diarrhée liée aux aliments oriente vers une malabsorption.",
   "comment": "Le médecin interroge sur l'aspect des selles, l'amaigrissement et les aliments déclenchants.",
   "oui": "q_coeliaque", "non": "q_colmicro", "lo": "malabsorption", "ln": "selles aqueuses"},
 # É3A
 "q_medic": {"e": "E3A", "q": "Le patient prend-il de la colchicine, de la metformine, un laxatif ou un médicament introduit récemment ?",
   "pourquoi": "Une diarrhée sous colchicine annonce un surdosage ; la metformine est une cause fréquente.",
   "comment": "Le médecin relit la liste des médicaments, arrête la colchicine, interrompt temporairement metformine, diurétiques et bloqueurs du système rénine-angiotensine si le patient se déshydrate, et recherche la toxine de Clostridioides difficile après tout antibiotique.",
   "oui": "dx:medic", "non": "q_parasite", "lo": "médicament en cause", "ln": "aucun médicament"},
 "q_parasite": {"e": "E3A", "q": "La diarrhée persiste-t-elle depuis plus d'une semaine après un voyage ?",
   "pourquoi": "Giardia et les amibes provoquent une diarrhée qui dure au-delà d'une gastro-entérite virale.",
   "comment": "Le médecin interroge sur la destination et l'eau consommée, demande une recherche de parasites dans les selles et ne prescrit aucun corticoïde avant d'avoir exclu une amibiase.",
   "oui": "dx:parasite", "non": "q_gea", "lo": "retour de voyage", "ln": "pas de voyage", "derogation": "La revue des médicaments précède par dérogation : Phase_A §10 place la suspension des médicaments à risque juste après le triage vital, et une diarrhée sous colchicine annonce un surdosage grave."},
 "q_gea": {"e": "E3A", "q": "La diarrhée est-elle sans sang ni fièvre élevée, souvent avec des vomissements ou un entourage atteint ?",
   "pourquoi": "Une gastro-entérite virale ou toxinique guérit seule ; la réhydratation orale suffit.",
   "comment": "Le médecin évalue l'hydratation, interroge sur l'entourage et explique la réhydratation orale.",
   "oui": "dx:gea", "non": "imp:aigue", "lo": "bénigne", "ln": "profil atypique", "derogation": "La revue des médicaments précède par dérogation : Phase_A §10 place la suspension des médicaments à risque juste après le triage vital, et une diarrhée sous colchicine annonce un surdosage grave."},
 # É3B
 "q_mici": {"e": "E3B", "q": "La diarrhée est-elle sanglante ou nocturne, avec une calprotectine élevée ?",
   "pourquoi": "Une maladie de Crohn ou une rectocolite ulcère la muqueuse et élève la calprotectine.",
   "comment": "Le médecin dose la calprotectine et la CRP, exclut une infection par coproculture et demande une coloscopie avec biopsies.",
   "oui": "dx:mici", "non": "q_endocrine", "lo": "inflammation", "ln": "calprotectine normale"},
 "q_endocrine": {"e": "E3B", "q": "La diarrhée nocturne s'accompagne-t-elle de flush, de palpitations ou d'ulcères digestifs multiples ?",
   "pourquoi": "Une tumeur neuroendocrine sécrète des hormones qui font sécréter l'intestin même à jeun.",
   "comment": "Le médecin fait un test de jeûne, dose le 5-HIAA urinaire, la gastrine ou la calcitonine selon les signes.",
   "oui": "dx:endocrine", "non": "q_coeliaque", "lo": "signe hormonal", "ln": "aucun signe"},
 # É3C
 "q_coeliaque": {"e": "E3C", "q": "Les anticorps anti-transglutaminase IgA sont-ils positifs, dosés sous gluten ?",
   "pourquoi": "Le gluten déclenche une atrophie villositaire qui réduit l'absorption.",
   "comment": "Le médecin dose anti-transglutaminase IgA et IgA totales avant tout régime, puis fait confirmer par biopsie duodénale.",
   "oui": "dx:coeliaque", "non": "q_pancreas", "lo": "sérologie positive", "ln": "sérologie négative"},
 "q_pancreas": {"e": "E3C", "q": "Le patient a-t-il eu une pancréatite chronique ou une résection pancréatique ?",
   "pourquoi": "Sans enzymes pancréatiques, les graisses ne sont pas digérées et donnent une stéatorrhée.",
   "comment": "Le médecin interroge sur l'alcool et la chirurgie et dose l'élastase fécale.",
   "oui": "dx:pancreas", "non": "q_glucides", "lo": "pancréas atteint", "ln": "pancréas sain"},
 "q_glucides": {"e": "E3C", "q": "La diarrhée suit-elle la prise de laitages ou de fruits, et cède-t-elle à leur réduction ?",
   "pourquoi": "Un sucre mal absorbé attire l'eau dans le côlon et fermente, ce qui donne une diarrhée osmotique.",
   "comment": "Le médecin propose une éviction d'épreuve ou un test respiratoire à l'hydrogène.",
   "oui": "dx:glucides", "non": "q_colmicro", "lo": "lié aux aliments", "ln": "sans lien"},
 # É3D
 "q_colmicro": {"e": "E3D", "q": "Le patient âgé a-t-il une diarrhée aqueuse chronique avec une coloscopie macroscopiquement normale ?",
   "pourquoi": "Une colite microscopique ne se voit qu'au microscope et touche surtout le sujet âgé sous certains médicaments.",
   "comment": "Le médecin demande des biopsies étagées du côlon même si la muqueuse paraît normale.",
   "oui": "dx:colmicro", "non": "q_siid", "lo": "colite microscopique", "ln": "profil absent"},
 "q_siid": {"e": "E3D", "q": "La diarrhée survient-elle après les repas avec des douleurs soulagées par la défécation, sans signe d'alarme ?",
   "pourquoi": "Une hypersensibilité viscérale et une motricité accélérée définissent l'intestin irritable à diarrhée, après exclusion de la maladie cœliaque et des MICI.",
   "comment": "Le médecin vérifie les critères de Rome IV, la sérologie cœliaque et la calprotectine normales.",
   "oui": "dx:siid", "non": "imp:chronique", "lo": "critères de Rome", "ln": "critères absents"},
}

IMPASSES = {
 "aigue": {"titre": "La diarrhée aiguë reste atypique", "texte": "Le médecin demande une coproculture avec PCR multiplex et revoit le patient si la diarrhée dépasse 2 semaines."},
 "chronique": {"titre": "Aucune cause chronique ne se confirme", "texte": "Le médecin demande une coloscopie avec biopsies et une endoscopie haute avec biopsies duodénales."},
}

SORTIES = {
 "gea": [{"q": "Du sang ou une fièvre élevée apparaissent-ils ?", "vers": "q_invasive", "pourquoi": "Une diarrhée sanglante ou fébrile fait craindre une bactérie invasive et interdit le lopéramide."}],
 "siid": [{"q": "La diarrhée devient-elle nocturne ou sanglante, ou le patient maigrit-il ?", "vers": "q_mici", "pourquoi": "Un signe d'alarme exclut l'intestin irritable."}],
 "glucides": [{"q": "La diarrhée persiste-t-elle malgré l'éviction ?", "vers": "q_coeliaque", "pourquoi": "Une intolérance au lactose peut révéler une atrophie villositaire."}],
 "medic": [{"q": "Le patient a-t-il pris un antibiotique dans les trois derniers mois ?", "vers": "q_cdiff", "pourquoi": "Une diarrhée après antibiotique impose la recherche de Clostridioides difficile."}],
}
