SSP = (66, "S4.5")
# Algorithme décisionnel du SSP S4.5 (troubles menstruels, dysménorrhée, symptômes prémenstruels) : questions oui/non, étages communicants, sorties de contrôle.
ETAGES = [
 {"id": "E1", "n": "É1", "titre": "Écarter une urgence vitale", "but": "Le médecin dose d'abord la bêta-hCG, puis traite le choc hémorragique ou toxique.", "entree": "q_hcg"},
 {"id": "E2", "n": "É2", "titre": "Classer le trouble menstruel", "but": "Le médecin sépare la douleur aiguë ou fébrile, le saignement anormal, le trouble du rythme et la douleur ou les symptômes cycliques.", "entree": "q_aigue"},
 {"id": "E3A", "n": "É3A", "titre": "Douleur pelvienne aiguë ou fébrile", "but": "Le médecin cherche une salpingite ou une complication de fibrome.", "entree": "q_mip"},
 {"id": "E3B", "n": "É3B", "titre": "Saignement trop abondant ou hors des règles", "but": "Le médecin classe le saignement selon PALM-COEIN, en commençant par le cancer de l'endomètre.", "entree": "q_endometre"},
 {"id": "E3C", "n": "É3C", "titre": "Cycles irréguliers ou absents", "but": "Le médecin distingue la dysovulation des aménorrhées hormonales.", "entree": "q_anovul"},
 {"id": "E3D", "n": "É3D", "titre": "Douleur ou symptômes cycliques", "but": "Le médecin pense à l'endométriose avant de retenir une dysménorrhée primaire ou un trouble prémenstruel.", "entree": "q_endometriose"},
]

PASSAGES = {
 "E1>E2": "La bêta-hCG est négative et la patiente est stable : le médecin classe le trouble menstruel.",
 "E2>E3A": "Une douleur aiguë ou une fièvre dominent : le médecin cherche une infection ou une complication de fibrome.",
 "E2>E3B": "Le saignement est trop abondant ou survient hors des règles : le médecin le classe selon PALM-COEIN.",
 "E2>E3C": "Les cycles sont irréguliers ou absents : le médecin cherche une dysovulation ou une cause hormonale.",
 "E2>E3D": "La plainte est une douleur ou des symptômes liés au cycle : le médecin cherche une endométriose.",
 "E3B>E3C": "Aucune lésion n'explique le saignement : le médecin cherche une dysovulation.",
}

Q = {
 # É1
 "q_hcg": {"e": "E1", "q": "La bêta-hCG est-elle positive chez une patiente qui saigne ?",
   "pourquoi": "Un saignement avec grossesse impose d'exclure d'abord une grossesse extra-utérine, puis une fausse couche ou une môle.",
   "comment": "Le médecin réalise un test urinaire immédiat, puis un dosage sanguin et une échographie endovaginale.",
   "oui": "q_mole", "non": "q_cataclysme", "lo": "positive", "ln": "négative"},
 "q_mole": {"e": "E1", "q": "La bêta-hCG est-elle très élevée pour le terme, avec un utérus trop gros ?",
   "pourquoi": "Une prolifération trophoblastique anormale produit beaucoup d'hCG et distend l'utérus.",
   "comment": "Le médecin mesure la hauteur utérine, compare l'hCG au terme et demande une échographie qui montre un aspect en flocons de neige.",
   "oui": "dx:mole", "non": "dx:fcs", "lo": "hCG excessive", "ln": "hCG attendue"},
 "q_cataclysme": {"e": "E1", "q": "La patiente perd-elle beaucoup de sang, avec tachycardie, hypotension ou malaise ?",
   "pourquoi": "Une hémorragie utérine massive conduit au choc ; le déchocage précède toute recherche de cause.",
   "comment": "Le médecin calcule l'index de choc, pose deux voies veineuses, dose hémoglobine et coagulation et donne l'acide tranexamique.",
   "oui": "dx:cataclysme", "non": "q_choc", "lo": "choc hémorragique", "ln": "stable"},
 "q_choc": {"e": "E1", "q": "La patiente qui porte un tampon a-t-elle de la fièvre, un érythème diffus et une hypotension ?",
   "pourquoi": "Une toxine staphylococcique diffuse depuis le tampon et provoque un choc toxique.",
   "comment": "Le médecin retire le tampon, prend la pression, prélève des hémocultures et débute l'antibiothérapie avec clindamycine.",
   "oui": "dx:choc", "non": "q_aigue", "lo": "choc toxique", "ln": "aucun signe"},
 # É2
 "q_aigue": {"e": "E2", "q": "Une douleur pelvienne aiguë ou une fièvre accompagnent-elles le trouble menstruel ?",
   "pourquoi": "Une douleur aiguë ou une fièvre orientent vers une infection ou une complication mécanique.",
   "comment": "Le médecin prend la température et palpe l'abdomen et le pelvis.",
   "oui": "q_mip", "non": "q_abondant", "lo": "aiguë", "ln": "pas de douleur aiguë"},
 "q_abondant": {"e": "E2", "q": "Les règles sont-elles trop abondantes, ou la patiente saigne-t-elle entre les règles, après les rapports ou après la ménopause ?",
   "pourquoi": "Un saignement anormal relève de la classification PALM-COEIN, qui sépare causes structurelles et non structurelles.",
   "comment": "Le médecin fait préciser le nombre de protections, les caillots et le moment du saignement.",
   "oui": "q_endometre", "non": "q_rythme", "lo": "saignement anormal", "ln": "saignement normal"},
 "q_rythme": {"e": "E2", "q": "Les cycles sont-ils irréguliers, espacés ou absents ?",
   "pourquoi": "Un trouble du rythme traduit une ovulation absente ou un frein hormonal.",
   "comment": "Le médecin fait tenir un calendrier des cycles et date les dernières règles.",
   "oui": "q_anovul", "non": "q_endometriose", "lo": "rythme anormal", "ln": "cycles réguliers"},
 # É3A
 "q_mip": {"e": "E3A", "q": "La douleur pelvienne fébrile s'accompagne-t-elle d'une douleur à la mobilisation du col ?",
   "pourquoi": "Une infection ascendante des trompes provoque une douleur pelvienne et menace la fertilité.",
   "comment": "Le médecin réalise un toucher vaginal, prélève pour chlamydia et gonocoque et débute la trithérapie ceftriaxone, doxycycline et métronidazole.",
   "oui": "dx:mip", "non": "q_torsion", "lo": "salpingite", "ln": "col indolore"},
 "q_torsion": {"e": "E3A", "q": "Une douleur brutale survient-elle chez une patiente qui a un fibrome pédiculé connu ?",
   "pourquoi": "Un fibrome pédiculé peut tourner sur son pédicule ou se nécroser.",
   "comment": "Le médecin palpe une masse sensible et demande une échographie pelvienne avec Doppler.",
   "oui": "dx:torsion", "non": "imp:aigu", "lo": "fibrome douloureux", "ln": "aucun fibrome"},
 # É3B
 "q_endometre": {"e": "E3B", "q": "La patiente saigne-t-elle après la ménopause ?",
   "pourquoi": "Toute métrorragie post-ménopausique fait craindre un cancer de l'endomètre.",
   "comment": "Le médecin demande une échographie endovaginale pour mesurer l'endomètre, puis une biopsie.",
   "oui": "dx:endometre", "non": "q_vwf", "lo": "post-ménopause", "ln": "non ménopausée"},
 "q_vwf": {"e": "E3B", "q": "Les règles sont-elles abondantes depuis les premières règles, avec des saignements des gencives ou des ecchymoses ?",
   "pourquoi": "Un déficit en facteur de von Willebrand empêche les plaquettes d'adhérer et provoque des ménorragies dès la puberté.",
   "comment": "Le médecin applique un questionnaire hémorragique et demande un bilan d'hémostase avec facteur de von Willebrand.",
   "oui": "dx:vwf", "non": "q_polype", "lo": "saignement constitutionnel", "ln": "aucun"},
 "q_polype": {"e": "E3B", "q": "La patiente saigne-t-elle entre les règles ou après les rapports ?",
   "pourquoi": "Un polype endométrial ou cervical saigne au contact ou de façon intermittente.",
   "comment": "Le médecin examine le col au spéculum, vérifie le frottis et demande une échographie endovaginale.",
   "oui": "dx:polype", "non": "q_fibrome", "lo": "intermenstruel", "ln": "règles seules"},
 "q_fibrome": {"e": "E3B", "q": "Les règles abondantes s'accompagnent-elles d'un utérus augmenté de volume ?",
   "pourquoi": "Un fibrome sous-muqueux augmente la surface de l'endomètre et gêne sa contraction.",
   "comment": "Le médecin palpe l'utérus et demande une échographie pelvienne et une hémoglobine.",
   "oui": "dx:fibrome", "non": "q_anovul", "lo": "utérus gros", "ln": "utérus normal"},
 # É3C
 "q_anovul": {"e": "E3C", "q": "Les cycles sont-ils irréguliers et abondants, chez une adolescente ou après 40 ans ?",
   "pourquoi": "Sans ovulation, l'endomètre stimulé par les œstrogènes seuls s'épaissit puis saigne de façon désordonnée.",
   "comment": "Le médecin fait tenir un calendrier, dose la TSH et la prolactine et demande une échographie après 45 ans.",
   "oui": "dx:anovul", "non": "q_amen", "lo": "dysovulation", "ln": "profil absent"},
 "q_amen": {"e": "E3C", "q": "Les règles ont-elles disparu depuis plus de 3 mois avec une bêta-hCG négative ?",
   "pourquoi": "Une aménorrhée secondaire relève d'un frein hypothalamique, d'une hyperprolactinémie, d'une hypothyroïdie ou d'une nécrose hypophysaire.",
   "comment": "Le médecin dose prolactine et TSH, interroge sur le poids, le sport, l'alimentation et une hémorragie de l'accouchement.",
   "oui": "dx:amenorrhee", "non": "imp:rythme", "lo": "aménorrhée", "ln": "règles présentes"},
 # É3D
 "q_endometriose": {"e": "E3D", "q": "La douleur des règles résiste-t-elle aux AINS, ou s'accompagne-t-elle d'une dyspareunie profonde ?",
   "pourquoi": "Des implants d'endomètre hors de l'utérus saignent à chaque cycle et provoquent inflammation et adhérences.",
   "comment": "Le médecin interroge sur la dyspareunie et la dyschésie, réalise un toucher vaginal et demande une échographie endovaginale spécialisée.",
   "oui": "dx:endometriose", "non": "q_dysmeno", "lo": "résistance aux AINS", "ln": "réponse aux AINS"},
 "q_dysmeno": {"e": "E3D", "q": "La douleur des règles existe-t-elle depuis l'adolescence et cède-t-elle aux AINS ?",
   "pourquoi": "Les prostaglandines libérées par l'endomètre font contracter l'utérus sans aucune lésion.",
   "comment": "Le médecin date le début des douleurs et vérifie l'efficacité d'un AINS pris dès le premier jour.",
   "oui": "dx:dysmeno", "non": "q_tdpm", "lo": "dysménorrhée primaire", "ln": "profil absent"},
 "q_tdpm": {"e": "E3D", "q": "Les symptômes surviennent-ils dans la phase lutéale et disparaissent-ils complètement après les règles ?",
   "pourquoi": "Une sensibilité anormale aux variations hormonales du cycle provoque des symptômes limités à la phase lutéale.",
   "comment": "Le médecin fait tenir un journal quotidien des symptômes sur deux cycles et vérifie l'intervalle libre.",
   "oui": "dx:tdpm", "non": "imp:cyclique", "lo": "intervalle libre", "ln": "symptômes continus"},
}

IMPASSES = {
 "aigu": {"titre": "La douleur aiguë reste inexpliquée", "texte": "Le médecin demande une échographie pelvienne en urgence et un avis gynécologique."},
 "rythme": {"titre": "Aucune cause ne se confirme", "texte": "Le médecin fait tenir un calendrier des cycles sur trois mois et dose FSH, LH, prolactine, TSH et androgènes."},
 "cyclique": {"titre": "Aucun profil cyclique ne se confirme", "texte": "Le médecin cherche un trouble de l'humeur ou anxieux continu et demande une échographie pelvienne."},
}

SORTIES = {
 "dysmeno": [{"q": "La douleur résiste-t-elle aux AINS ou apparaît-il une dyspareunie ?", "vers": "q_endometriose", "pourquoi": "Le médecin pense à l'endométriose avant de retenir une dysménorrhée primaire."}],
 "anovul": [{"q": "La patiente a-t-elle plus de 45 ans, une obésité ou un saignement persistant ?", "vers": "q_endometre", "pourquoi": "Ces facteurs imposent une biopsie de l'endomètre."}],
 "fibrome": [{"q": "Une douleur brutale apparaît-elle ?", "vers": "q_torsion", "pourquoi": "Un fibrome peut tourner ou se nécroser."}],
 "tdpm": [{"q": "Les symptômes persistent-ils après les règles ?", "vers": "imp:cyclique", "pourquoi": "Des symptômes continus orientent vers un trouble de l'humeur."}],
}
