SSP = (63, "S4.2")
# Algorithme décisionnel du SSP S4.2 (anurie, pollakiurie, oligurie, polyurie) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin sépare d'abord le globe de l'anurie vraie, puis cherche l'obstacle, l'acidocétose, le SHU et la glomérulonéphrite rapidement progressive.", "entree": "q_rau"},
 {"id": "E2", "n": "É2", "titre": "Classer le trouble de la diurèse", "but": "Le médecin sépare l'oligurie, la polyurie osmotique, la polyurie aqueuse et la pollakiurie sans polyurie.", "entree": "q_oligurie"},
 {"id": "E3A", "n": "É3A", "titre": "Oligurie ou insuffisance rénale aiguë", "but": "Le médecin classe l'insuffisance rénale en nécrose tubulaire, néphrite interstitielle ou cause fonctionnelle.", "entree": "q_nta"},
 {"id": "E3B", "n": "É3B", "titre": "Polyurie osmotique ou calcique", "but": "Le médecin identifie le glucose ou le calcium qui empêche le rein de concentrer.", "entree": "q_diabete"},
 {"id": "E3C", "n": "É3C", "titre": "Polyurie aqueuse", "but": "Le médecin oppose le diabète insipide à la polydipsie primaire par la natrémie et la copeptine.", "entree": "q_di"},
 {"id": "E3D", "n": "É3D", "titre": "Pollakiurie sans polyurie", "but": "Le médecin cherche une infection, un obstacle prostatique ou une vessie hyperactive.", "entree": "q_cystite"},
]

PASSAGES = {
 "E1>E2": "Aucune urgence ne se dessine : le médecin classe maintenant le trouble de la diurèse.",
 "E2>E3A": "La diurèse baisse ou la créatinine monte : le médecin classe l'insuffisance rénale.",
 "E2>E3B": "La polyurie s'accompagne de glucose ou de calcium : le médecin identifie le soluté en cause.",
 "E2>E3C": "La polyurie ne contient ni glucose ni calcium en excès : le médecin explore une polyurie aqueuse.",
 "E2>E3D": "Le patient urine souvent sans uriner plus : le médecin cherche une cause vésicale ou prostatique.",
}

Q = {
 # É1
 "q_rau": {"e": "E1", "q": "La vessie contient-elle plus de 400 mL au BladderScan chez un patient qui n'urine plus et souffre ?",
   "pourquoi": "Un globe vésical donne une fausse anurie ; le sondage soulage et protège les reins.",
   "comment": "Le médecin palpe et percute l'hypogastre, mesure le volume vésical à l'échographie et pose une sonde.",
   "oui": "dx:rau", "non": "q_obstacle", "lo": "globe", "ln": "vessie vide"},
 "q_obstacle": {"e": "E1", "q": "L'échographie montre-t-elle une dilatation des cavités rénales chez un patient anurique ?",
   "pourquoi": "Un obstacle bilatéral ou sur rein unique bloque toute la filtration et impose une dérivation urgente.",
   "comment": "Le médecin réalise une échographie rénale, dose la kaliémie et appelle l'urologue.",
   "oui": "dx:obstacle", "non": "q_acido", "lo": "cavités dilatées", "ln": "cavités fines"},
 "q_acido": {"e": "E1", "q": "La polyurie a-t-elle laissé place à une déshydratation avec vomissements, respiration rapide et haleine cétonique ?",
   "pourquoi": "Une acidocétose diabétique commence par une polyurie osmotique, puis épuise la volémie.",
   "comment": "Le médecin mesure la glycémie, la cétonémie et un gaz veineux, dose la kaliémie et débute l'insuline IV avec le potassium.",
   "oui": "dx:acido", "non": "q_shu", "lo": "acidocétose", "ln": "pas de cétose"},
 "q_shu": {"e": "E1", "q": "L'insuffisance rénale s'accompagne-t-elle d'une anémie avec schizocytes et d'une thrombopénie ?",
   "pourquoi": "Une microangiopathie thrombotique obstrue les capillaires glomérulaires ; un déficit en ADAMTS13 doit être exclu.",
   "comment": "Le médecin demande formule sanguine, frottis, LDH, haptoglobine et ADAMTS13.",
   "oui": "dx:shu", "non": "q_gnrp", "lo": "microangiopathie", "ln": "lignées normales"},
 "q_gnrp": {"e": "E1", "q": "La créatinine monte-t-elle en quelques jours avec des hématies dysmorphiques ou des cylindres hématiques ?",
   "pourquoi": "Une glomérulonéphrite rapidement progressive détruit les glomérules en quelques semaines sans traitement.",
   "comment": "Le médecin lit le sédiment urinaire, dose ANCA, anti-MBG et complément, et adresse en néphrologie pour biopsie.",
   "oui": "dx:gnrp", "non": "q_oligurie", "lo": "sédiment actif", "ln": "sédiment calme"},
 # É2
 "q_oligurie": {"e": "E2", "q": "La diurèse est-elle inférieure à 0,5 mL/kg/h, ou la créatinine monte-t-elle ?",
   "pourquoi": "Ces critères définissent une insuffisance rénale aiguë, qui se classe en pré-rénale, rénale ou obstructive.",
   "comment": "Le médecin mesure la diurèse horaire et compare la créatinine à une valeur antérieure.",
   "oui": "q_nta", "non": "q_polyurie", "lo": "oligurie", "ln": "diurèse conservée"},
 "q_polyurie": {"e": "E2", "q": "La diurèse des 24 heures dépasse-t-elle 3 litres ?",
   "pourquoi": "Une polyurie vraie traduit une diurèse osmotique ou aqueuse, et non une simple pollakiurie.",
   "comment": "Le médecin fait recueillir les urines de 24 heures et tenir un calendrier mictionnel.",
   "oui": "q_solute", "non": "q_cystite", "lo": "polyurie", "ln": "pollakiurie"},
 "q_solute": {"e": "E2", "q": "La bandelette montre-t-elle du glucose, ou la calcémie est-elle élevée ?",
   "pourquoi": "Le glucose et le calcium empêchent le rein de concentrer et causent une polyurie osmotique ou calcique.",
   "comment": "Le médecin trempe une bandelette urinaire et dose glycémie, calcémie et kaliémie.",
   "oui": "q_diabete", "non": "q_di", "lo": "soluté", "ln": "urine diluée"},
 # É3A
 "q_nta": {"e": "E3A", "q": "L'oligurie persiste-t-elle malgré le remplissage, après un sepsis, un choc ou un produit néphrotoxique ?",
   "pourquoi": "Une ischémie ou un toxique tuent les cellules tubulaires, qui ne concentrent plus l'urine.",
   "comment": "Le médecin évalue la réponse au remplissage, mesure le sodium urinaire et cherche des cylindres granuleux.",
   "oui": "dx:nta", "non": "q_ntia", "lo": "nécrose tubulaire", "ln": "réponse au remplissage"},
 "q_ntia": {"e": "E3A", "q": "Une leucocyturie stérile est-elle apparue après un médicament nouveau, avec éruption ou éosinophilie ?",
   "pourquoi": "Une réaction immuno-allergique enflamme l'interstitium rénal.",
   "comment": "Le médecin relit les médicaments récents, demande un ECBU, une formule sanguine et arrête le médicament suspect.",
   "oui": "dx:ntia", "non": "q_prerenale", "lo": "leucocyturie stérile", "ln": "sédiment normal"},
 "q_prerenale": {"e": "E3A", "q": "Le patient déshydraté ou sous AINS et IEC a-t-il un sodium urinaire bas ?",
   "pourquoi": "Une baisse de perfusion rénale fait réabsorber le sodium ; le rein reste sain et récupère au remplissage.",
   "comment": "Le médecin évalue la volémie, mesure le sodium urinaire et suspend AINS, IEC et diurétiques.",
   "oui": "dx:prerenale", "non": "imp:ira", "lo": "fonctionnelle", "ln": "sodium urinaire élevé"},
 # É3B
 "q_diabete": {"e": "E3B", "q": "La bandelette montre-t-elle une glycosurie avec une glycémie élevée ?",
   "pourquoi": "Le glucose filtré au-delà du seuil rénal entraîne l'eau : c'est la diurèse osmotique du diabète.",
   "comment": "Le médecin mesure la glycémie et l'HbA1c et cherche une cétonurie.",
   "oui": "dx:diabete", "non": "q_hypercalc", "lo": "glycosurie", "ln": "pas de glucose"},
 "q_hypercalc": {"e": "E3B", "q": "La calcémie corrigée est-elle élevée ?",
   "pourquoi": "Le calcium bloque la réponse du tubule à l'hormone antidiurétique.",
   "comment": "Le médecin dose la calcémie avec l'albumine, la PTH et la kaliémie.",
   "oui": "dx:hypercalc", "non": "q_di", "lo": "calcium élevé", "ln": "calcium normal"},
 # É3C
 "q_di": {"e": "E3C", "q": "La natrémie est-elle élevée chez un patient qui urine beaucoup une urine diluée ?",
   "pourquoi": "Un manque d'hormone antidiurétique ou une résistance rénale fait perdre de l'eau libre, ce qui concentre le sang.",
   "comment": "Le médecin dose natrémie, osmolalité plasmatique et urinaire, puis la copeptine.",
   "oui": "dx:di", "non": "q_potomanie", "lo": "natrémie élevée", "ln": "natrémie normale ou basse"},
 "q_potomanie": {"e": "E3C", "q": "La polyurie est-elle surtout diurne, avec une natrémie normale-basse ?",
   "pourquoi": "Un apport d'eau excessif dilue le sang et freine l'hormone antidiurétique.",
   "comment": "Le médecin fait préciser le volume bu, interroge sur un trouble psychique et dose la copeptine stimulée si le doute persiste.",
   "oui": "dx:potomanie", "non": "imp:polyurie", "lo": "polydipsie", "ln": "profil absent"},
 # É3D
 "q_cystite": {"e": "E3D", "q": "La pollakiurie s'accompagne-t-elle de brûlures mictionnelles, sans fièvre ?",
   "pourquoi": "Une infection de la vessie irrite la muqueuse et provoque des besoins fréquents et douloureux.",
   "comment": "Le médecin trempe une bandelette à la recherche de leucocytes et de nitrites et prend la température.",
   "oui": "dx:cystite", "non": "q_hbp", "lo": "brûlures", "ln": "pas de brûlure"},
 "q_hbp": {"e": "E3D", "q": "L'homme âgé se lève-t-il la nuit pour uriner, avec un jet faible ou une poussée abdominale ?",
   "pourquoi": "Une prostate hypertrophiée rétrécit l'urètre et laisse un résidu qui raccourcit l'intervalle entre les mictions.",
   "comment": "Le médecin réalise un toucher rectal, mesure le résidu post-mictionnel et fait tenir un calendrier mictionnel.",
   "oui": "dx:hbp", "non": "q_hyperactive", "lo": "obstacle prostatique", "ln": "profil absent"},
 "q_hyperactive": {"e": "E3D", "q": "Le patient ressent-il des besoins urgents difficiles à retenir, sans infection ?",
   "pourquoi": "Des contractions involontaires du détrusor provoquent l'urgenturie.",
   "comment": "Le médecin vérifie que la bandelette est négative et fait tenir un calendrier mictionnel.",
   "oui": "dx:hyperactive", "non": "imp:pollak", "lo": "urgenturie", "ln": "aucune urgence"},
}

IMPASSES = {
 "ira": {"titre": "L'insuffisance rénale reste inexpliquée", "texte": "Le médecin demande une échographie rénale, un sédiment urinaire et une protéinurie, et adresse en néphrologie."},
 "polyurie": {"titre": "La polyurie reste inexpliquée", "texte": "Le médecin dose la copeptine basale puis stimulée et cherche un traitement par lithium."},
 "pollak": {"titre": "Aucune cause de pollakiurie ne se confirme", "texte": "Le médecin fait réaliser un ECBU et une cytologie urinaire et adresse en urologie si une hématurie apparaît."},
}

SORTIES = {
 "hbp": [{"q": "Plus d'un tiers de la diurèse est-il émis la nuit ?", "vers": "q_polyurie", "pourquoi": "Une polyurie nocturne doit être exclue avant d'attribuer la nycturie à la prostate."}],
 "prerenale": [{"q": "La créatinine reste-t-elle élevée malgré le remplissage ?", "vers": "q_nta", "pourquoi": "Une insuffisance fonctionnelle prolongée peut évoluer vers la nécrose tubulaire."}],
 "cystite": [{"q": "Une fièvre ou une douleur lombaire apparaissent-elles ?", "vers": "q_obstacle", "pourquoi": "Une infection haute impose de chercher un obstacle."}],
 "potomanie": [{"q": "Le patient devient-il confus ?", "vers": "q_oligurie", "pourquoi": "Une hyponatrémie symptomatique impose un bilan rénal et électrolytique urgent."}],
}
