# Lot 4, phase B (08.12.2026) : F/tour9/qcm.json — 30 items anti-clone (clé et fond inchangés), noeud et media.type aux valeurs
# du schéma, second rappel (minItems 2) dérivé du texte déjà validé de l'item. Repart de F/tour9/avant_corrections_20261208e_qcm.json.
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot4_lib import R, S
SAUV, DST = "F/tour9/avant_corrections_20261208e_qcm.json", "F/tour9/qcm.json"
T = {}  # réécritures anti-clone : id -> fonction
def item(f): T["FT9-" + f.__name__[1:]] = f; return f
def V(i, v, q=None, cible=None, discr=None, o=None):
    i["vignette"] = v
    if q: i["question"] = q
    if cible: i["differentiels"]["cible"] = cible; i["differentiels"]["cible_nom"] = cible
    if discr is not None: i["differentiels"]["discrimines"] = discr
    for k, t in (o or {}).items(): S(i, "options." + k, t)
    if o and i["format"] == "A" and i["correct"] in o:
        c = i["correction"]; m = re.match(r"^[A-E]\s*[.—:-]+\s*", c["reponse"]); c["reponse"] = (m.group(0) if m else "") + o[i["correct"]]

def L(i, extra=None, discr=None):
    if extra: i["correction"]["reponse"] = i["long_menu"]["reponse_attendue"] + " — " + extra
    if discr is not None: i["differentiels"]["discrimines"] = discr
DIS = {"FT9-003": ["maladie inflammatoire chronique de l'intestin", "carence en fer isolée", "dysthyroïdie", "tumeur carcinoïde", "syndrome inflammatoire biologique", "saignement hémorroïdaire seul"],
 "FT9-100": ["pseudo-polyarthrite rhizomélique isolée", "ischémie rétinienne embolique", "céphalée primaire", "infarctus cérébral constitué", "infection méningée"],
 "FT9-006": ["diabète auto-immun insulinoprive", "décompensation hyperosmolaire", "cétose acidosique", "thyrotoxicose", "défaut de vasopressine"],
 "FT9-085": ["cible d'hématocrite trop haute", "anticoagulant sans thrombose", "report de la cytoréduction"],
 "FT9-067": ["effet vasodilatateur des dihydropyridines", "hépatopathie alcoolique", "défaillance cardiaque", "maladie rénale chronique", "œdème lymphatique"],
 "FT9-032": ["hépatopathie chronique", "hypofonctionnement thyroïdien", "hémopathie maligne aiguë", "entéropathie au gluten", "atteinte nerveuse périphérique isolée"],
 "FT9-029": ["hypoglycémie post-prandiale", "infarctus cérébral", "encéphalite infectieuse", "toxidrome sérotoninergique", "surdosage opioïde"],
 "FT9-089": ["minéralocorticoïde seul", "corticoïde fluoré", "sérum salé hypertonique", "attente du dépistage"]}
REP = {"FT9-003": "endoscopie totale jusqu'au caecum, sans refaire le test de selles",
 "FT9-100": "vascularite granulomateuse des grosses artères (maladie de Horton)",
 "FT9-006": "diabète non insulinoprive, sans cétose et avec un état de conscience normal",
 "FT9-032": "macrocytose majeure, neutrophiles hypersegmentés et hémolyse intramédullaire",
 "FT9-029": "encéphalopathie carentielle en vitamine B1, à traiter avant l'IRM",
 "FT9-067": "protéinurie de rang néphrotique, hypoalbuminémie et hyperlipidémie"}

@item
def _003(i): V(i, "Une femme de 61 ans, comptable à Martigny, reçoit le résultat de son test immunologique de sang occulte, fait dans le cadre du dépistage organisé du cancer colorectal en Valais : il est positif, alors que celui d'il y a deux ans est resté négatif. Elle consulte son médecin de famille, persuadée que ses hémorroïdes expliquent le résultat ; depuis un mois, son transit est plus irrégulier et elle remarque quelques traces rouges à l'essuyage. À l'examen, l'abdomen est souple et indolore ; l'anuscopie montre des hémorroïdes internes de stade II, sans saignement ce jour. L'hémoglobine est à 131 g/l, le VGM à 86 fl. Elle propose de refaire le test dans quelques mois.",
    q="Quelle investigation de la liste faut-il organiser maintenant ?", cible="Endoscopie colique complète après un test de sang occulte positif")
@item
def _100(i): V(i, "Une femme de 76 ans, retraitée à Vevey, est vue par son médecin de famille pour des maux de tête du côté droit, présents depuis trois semaines et plus marqués la nuit ; elle peine aussi à lever les bras pour se coiffer le matin. Hier soir, elle a perdu la vue de l'œil droit pendant quelques minutes, puis tout est rentré dans l'ordre. À l'examen, la pression artérielle est à 142/80 mmHg ; le trajet temporal droit est induré, sensible et à peine battant, contrairement au côté gauche. La vitesse de sédimentation atteint 82 mm/h.",
    q="Quelle affection de la liste explique l'ensemble du tableau ?", cible="Vascularite des grosses artères à expression temporale et visuelle (Horton)")
@item
def _099(i): V(i, "Un homme de 66 ans, chauffeur de car retraité à Aigle, consulte son médecin de famille pour une « boule » remarquée au-dessus de la clavicule gauche en se rasant. Depuis trois mois, il se sent vite rassasié, a des brûlures sous le sternum après les repas et a perdu 7 kg. Il a fumé vingt paquets-années. À l'examen, la masse sus-claviculaire gauche mesure 2,5 cm ; elle est dure, indolore et adhère aux plans profonds ; il n'y a ni fièvre, ni toux, ni plaie du bras gauche. L'hémoglobine est à 110 g/l, le VGM à 78 fl.",
    q="Quel examen faut-il prévoir en premier pour trouver le cancer primitif ?", cible="Adénopathie sus-claviculaire gauche révélant une néoplasie digestive haute",
    o={"A": "Coloscopie complète avec prélèvements, motivée par l'anémie ferriprive", "B": "Échographie du cou centrée sur la thyroïde, avec ponction du lobe gauche",
       "C": "Endoscopie haute avec prélèvements, puis scanner du thorax et de l'abdomen", "D": "Tomographie par émission de positons d'emblée, pour repérer toutes les lésions",
       "E": "Cliché thoracique de face et de profil, à répéter dans six semaines"})
@item
def _085(i): V(i, "Agriculteur à Weinfelden, un homme de 64 ans se plaint auprès de son médecin de famille de maux de tête et d'un prurit déclenché par l'eau chaude. Hypertendu traité, ancien fumeur sevré depuis dix ans, il n'a aucun antécédent thrombotique. À l'examen, le teint est rouge, la rate non palpable et l'oxymétrie à 97 %. Les analyses révèlent 186 g/l d'hémoglobine, 55 % d'hématocrite, 640 G/l de plaquettes, une érythropoïétine effondrée et la variante JAK2 V617F.",
    cible="Néoplasie myéloproliférative érythrocytaire à haut risque par l'âge : saignées, antiagrégant, cytoréducteur",
    o={"A": "Phlébotomies jusqu'à un hématocrite sous 50 % et acide acétylsalicylique à faible dose, sans cytoréducteur", "B": "Hydroxycarbamide seul, car les phlébotomies sont inutiles en cas de thrombocytose",
       "C": "Phlébotomies jusqu'à un hématocrite sous 45 % et anticoagulant oral direct (apixaban)", "D": "Phlébotomies jusqu'à un hématocrite sous 45 %, acide acétylsalicylique à faible dose et hydroxycarbamide",
       "E": "Phlébotomies jusqu'à un hématocrite sous 45 % et acide acétylsalicylique, cytoréducteur reporté à 70 ans"})
@item
def _006(i): V(i, "Un homme de 53 ans, peintre en bâtiment à Romont, consulte son médecin de famille : depuis deux mois, il boit beaucoup, se lève la nuit pour uriner et a maigri de 5 kg sans régime. Il est traité pour une hypertension ; son IMC est de 28 kg/m². À l'examen, il est bien orienté, la muqueuse buccale est un peu sèche, la pression artérielle à 138/86 mmHg. Une glycémie plasmatique veineuse prélevée vers 11 heures, après le petit-déjeuner, est à 13,4 mmol/l ; l'HbA1c est à 9,1 % (76 mmol/mol), le sodium à 133 mmol/l, les bicarbonates à 25 mmol/l et les corps cétoniques capillaires à 0,3 mmol/l.",
    q="Quel intitulé diagnostique de la liste correspond à ce tableau ?", cible="Diabète non insulinoprive révélé par un syndrome polyuro-polydipsique et une glycémie au hasard élevée")
@item
def _089(i): V(i, "À la maternité de l'Hôpital du Valais, à Sion, une nouveau-née de six jours a des organes génitaux ambigus : clitoris hypertrophié, grandes lèvres en partie soudées, aucune gonade palpable. Depuis la veille, elle vomit après chaque tétée et a perdu 11 % de son poids de naissance. À l'examen, elle est hypotonique, les muqueuses sont sèches. Le sodium est à 124 mmol/l, le potassium à 6,4 mmol/l, la glycémie à 2,4 mmol/l ; le dépistage néonatal n'a pas encore rendu son résultat.",
    cible="Crise de perte de sel d'une hyperplasie surrénalienne congénitale",
    o={"A": "Doser la 17-OHP, puis sérum physiologique, glucose et fludrocortisone per os", "B": "Bolus de NaCl hypertonique à 3 %, glucose 10 % et hydrocortisone IV à dose de stress",
       "C": "Glucose 10 %, calcium IV et résine échangeuse, traitement hormonal après le dépistage", "D": "Doser la 17-OHP, puis sérum physiologique, glucose et dexaméthasone IV",
       "E": "Prélever cortisol et 17-OHP, puis sérum physiologique, glucose et hydrocortisone IV"})

@item
def _007(i): V(i, "Une femme de 33 ans, sans enfant, reçoit de sa gynécologue lausannoise le compte rendu de son dépistage du col : cytologie de haut grade (HSIL) et papillomavirus oncogène de type 31, donc ni 16 ni 18. Elle ne se plaint de rien. À l'examen au spéculum, le col paraît normal. Elle projette une grossesse dans l'année et préférerait un simple contrôle dans douze mois.",
    q="Quelle démarche faut-il proposer maintenant ?", cible="Frottis de haut grade : examen du col sous loupe et prélèvements ciblés",
    discr=["surveillance annuelle combinée", "tri par génotype 16/18", "excision d'emblée", "cytologie répétée"],
    o={"A": "Examen colposcopique avec prélèvements ciblés, planifié dans les prochaines semaines", "B": "Nouveau dépistage combiné HPV et cytologie dans un an, colposcopie s'il est anormal",
       "C": "Colposcopie réservée au cas où le typage viral retrouverait un HPV 16 ou 18", "D": "Excision du col à l'anse électrique d'emblée, sans examen préalable",
       "E": "Cytologie de contrôle à six mois, colposcopie seulement si le haut grade persiste"})
@item
def _067(i): V(i, "Un homme de 44 ans, magasinier à Bulle, consulte son médecin de famille parce que ses jambes et ses paupières gonflent depuis quelques semaines ; il a pris 6 kg. Sous amlodipine depuis trois mois, il boit environ quatre verres de vin chaque jour et s'essouffle un peu en montant les escaliers. À l'examen, les œdèmes sont blancs, mous et prennent le godet jusqu'aux genoux ; la pression artérielle est à 132/84 mmHg. L'albuminémie est à 22 g/l, le cholestérol total à 9,2 mmol/l, le rapport albumine/créatinine urinaire à 420 mg/mmol et la créatinine à 88 µmol/l.",
    q="Quelle entité de la liste explique l'ensemble des anomalies ?", cible="Fuite glomérulaire massive de protéines avec hypoalbuminémie et dyslipidémie")
@item
def _015(i): V(i, "Une femme de 62 ans, ménopausée à 50 ans, consulte son médecin de famille à Nyon avec le résultat de son absorptiométrie biphotonique : le T-score le plus bas est à -1,8, au col fémoral. Elle ne s'est jamais rien cassé. Sa mère s'est fracturé la hanche à 75 ans ; elle-même pèse peu (IMC 19 kg/m²) et fume dix cigarettes par jour. À l'examen, la taille est stable et le rachis n'est pas douloureux ; la 25-OH-vitamine D est à 52 nmol/l. Elle redoute « une ostéoporose ».",
    q="Comment lire ce résultat, et quelle suite lui donner ?", cible="Masse osseuse basse (T-score entre -1 et -2,5) : décision guidée par le risque fracturaire",
    discr=["ostéoporose à la DXA", "densité normale", "seuil de -2,5 attendu", "anti-RANKL préventif"],
    o={"A": "Ostéoporose à la densitométrie ; bisphosphonate per os et calcium", "B": "Masse osseuse basse sans ostéoporose ; décision de traiter selon le FRAX suisse",
       "C": "Masse osseuse basse ; contrôle annuel, traitement seulement à un T-score de -2,5", "D": "Densité normale pour l'âge ; nouvelle densitométrie dans dix ans",
       "E": "Masse osseuse basse ; dénosumab tous les six mois en prévention"})
@item
def _090(i): V(i, "Un homme de 26 ans, non circoncis, consulte aux urgences de l'Hôpital de Nyon : depuis un rapport sexuel il y a six heures, il n'arrive plus à recouvrir le gland, le prépuce étant resté retroussé. À l'examen, le gland est gonflé, sensible mais rose, et un anneau préputial serré l'étrangle en arrière de la couronne. La miction est normale, la température à 36,9 °C.",
    q="Quelle prise en charge est la plus adaptée ?", cible="Prépuce rétracté et incarcéré : réduction manuelle sous bloc", discr=["posthectomie urgente", "attentisme", "débridement dorsal"],
    o={"A": "Posthectomie en urgence au bloc, comme premier traitement", "B": "Froid local et anti-inflammatoire, nouvel examen dans 24 heures",
       "C": "Sonde urinaire, en reportant la réduction au lendemain en consultation", "D": "Réduction manuelle sous anesthésie pénienne, urologue si elle échoue",
       "E": "Débridement dorsal du prépuce sous anesthésie locale, d'emblée"})
@item
def _001(i): V(i, "Une femme de 34 ans, asthmatique depuis l'enfance et suivie en pneumologie à l'Hôpital fribourgeois, reçoit un corticoïde inhalé à dose moyenne associé à un bronchodilatateur bêta-2 de longue durée. Depuis l'automne, les crises se rapprochent et elle expectore des moules bronchiques brun foncé. À l'examen, on entend des sibilants diffus, sans fièvre. Le bilan montre 1,6 G/l d'éosinophiles, des IgE totales à 2100 kUI/l, une CRP à 7 mg/l, une ferritine normale et des IgE spécifiques contre Aspergillus fumigatus positives.",
    q="Quels énoncés sur cette hyperéosinophilie et sur l'hypothèse diagnostique sont exacts ?", cible="Hyperéosinophilie d'une aspergillose bronchopulmonaire allergique sur asthme",
    discr=["polynucléose neutrophile", "IgE normales", "surinfection banale"],
    o={"a": "Retenir une aspergillose bronchopulmonaire allergique suppose une sensibilisation prouvée à Aspergillus (IgE spécifiques ou prick-test).",
       "b": "Chez une asthmatique, des dilatations des bronches proximales au scanner thoracique plaident pour une aspergillose bronchopulmonaire allergique.",
       "c": "Un taux d'éosinophiles sanguins sous 0,5 G/l exclut cette aspergillose chez une asthmatique sensibilisée.",
       "d": "Mesurer l'IgE totale à intervalles réguliers est inutile pour suivre la réponse au traitement de cette aspergillose."})
@item
def _004(i): V(i, "Une femme de 72 ans, hospitalisée dans le service de médecine de l'Hôpital neuchâtelois, à La Chaux-de-Fonds, pour une pneumonie traitée par amoxicilline et acide clavulanique, a eu quelques jours de diarrhée, terminée depuis cinq jours ; ses selles sont de nouveau moulées, une fois par jour. Une recherche de Clostridioides difficile par PCR, faite à la fin de l'épisode, arrive avec retard : elle est positive. À l'examen, elle est apyrétique et l'abdomen est souple ; les leucocytes sont à 8,4 G/l.",
    q="Quels énoncés sur ce résultat et sur la suite à donner sont exacts ?", cible="Colonisation intestinale toxinogène sans selles liquides : abstention thérapeutique",
    discr=["traitement du portage", "PCR de contrôle", "méconnaître une diarrhée réelle"],
    o={"a": "Sans diarrhée persistante, une PCR positive traduit le plus souvent un simple portage, qui ne se traite pas.",
       "b": "Il faut une PCR de contrôle négative pour lever les mesures de contact chez cette patiente.",
       "c": "Dix jours de vancomycine orale s'imposent chez elle pour éviter une rechute, vu son âge.",
       "d": "On ne recherche C. difficile que dans des selles non moulées, lors d'une diarrhée cliniquement significative."})

@item
def _009(i): V(i, "Un homme de 61 ans, pris en charge à l'Hôpital universitaire de Bâle, a un mélanome de la peau disséminé aux poumons et au foie, sans lésion encéphalique. Il reste pleinement actif (ECOG 0) ; à l'examen, l'état général est conservé, et les LDH valent 1,5 fois la norme supérieure. Le séquençage tumoral révèle une mutation BRAF V600E. La réunion de concertation oncologique doit choisir le premier traitement systémique.",
    q="Quelle conséquence principale ce résultat moléculaire a-t-il ?", cible="Altération BRAF activatrice : option de double inhibition ciblée",
    discr=["prédiction de réponse aux anti-PD-1", "inhibiteur de BRAF isolé", "origine constitutionnelle", "exclusion de l'immunothérapie"],
    o={"A": "Il annonce une bonne réponse aux anti-PD-1, à réserver alors aux tumeurs mutées", "B": "Il donne accès à une double inhibition BRAF et MEK, en alternative à l'immunothérapie",
       "C": "Il autorise un inhibiteur de BRAF seul, préféré à la double inhibition BRAF-MEK", "D": "Il oblige à chercher une mutation constitutionnelle, la V600E étant surtout héréditaire",
       "E": "Il interdit l'immunothérapie combinée, réservée aux mélanomes sans mutation BRAF"})
@item
def _010(i): V(i, "Un homme de 42 ans, qui n'a jamais fumé, consulte son médecin de famille à Porrentruy pour un souffle court à l'effort. Après bronchodilatateur, le rapport VEMS/CVF reste à 0,58 ; le scanner thoracique montre de l'emphysème. L'ALAT est à 92 U/l, soit deux fois la norme, et il boit peu. À l'examen, l'expiration est prolongée, sans hippocratisme digital. Une bronchite traitée il y a dix jours laisse une CRP à 35 mg/l.",
    q="Quels énoncés sur le déficit en alpha-1-antitrypsine sont exacts ?", cible="Déficit en inhibiteur de protéase : emphysème précoce et hépatopathie",
    discr=["hépatopathie alcoolique", "BPCO tabagique du sujet âgé", "transaminases normales rassurantes"],
    o={"a": "Un taux sérique normal d'alpha-1-antitrypsine mesuré pendant une inflammation exclut le déficit chez cet homme.",
       "b": "Toute personne atteinte de BPCO devrait avoir, une fois, un dosage de l'alpha-1-antitrypsine, quel que soit son âge.",
       "c": "Chez le sujet PiZZ, le foie souffre d'un défaut d'inhibition de l'élastase, et non de l'accumulation de la protéine mal repliée.",
       "d": "Comme l'emphysème centrolobulaire du fumeur, celui du déficit en alpha-1-antitrypsine domine aux sommets."})
@item
def _027(i): V(i, "Un homme de 55 ans, alcoolodépendant connu, est conduit aux urgences de l'Hôpital du Valais, à Sion : il est confus, ses yeux battent horizontalement et il marche en titubant. Il n'a presque rien avalé depuis une semaine. À l'examen, il est désorienté mais sans déficit moteur ; la glycémie capillaire est à 5,6 mmol/l, l'alcoolémie à 9 mmol/l et la magnésémie à 0,58 mmol/l. L'infirmière vient de préparer une perfusion glucosée.",
    q="Quelle prescription faut-il faire en premier ?", cible="Encéphalopathie carentielle de Gayet-Wernicke : vitamine B1 parentérale avant le sucre",
    discr=["vitamine B1 orale", "glucosé en premier", "dose IV unique", "privation de glucose"],
    o={"A": "Vitamine B1 100 mg per os une fois par jour, avec la perfusion glucosée", "B": "Glucosé IV d'abord, puis vitamine B1 IV à forte dose une fois le dosage connu",
       "C": "Vitamine B1 IV à forte dose trois fois par jour, commencée avant le glucosé", "D": "Vitamine B1 100 mg IV une seule fois, puis relais per os dès le lendemain",
       "E": "Vitamine B1 IV à forte dose, avec arrêt de tout apport glucosé pendant 48 heures"})
@item
def _032(i): V(i, "Une femme de 68 ans consulte son médecin de famille à Yverdon-les-Bains parce qu'elle se sent épuisée et marche de façon maladroite. À l'examen, elle est pâle et légèrement subictérique. L'hémoglobine est à 78 g/l, le VGM à 124 fl, les plaquettes à 112 G/l, et le frottis montre des neutrophiles hypersegmentés. Les LDH atteignent 1450 U/l, la bilirubine non conjuguée est élevée, l'haptoglobine effondrée et les réticulocytes bas. Transaminases et albumine sont normales, la TSH à 6,2 mU/l ; les dosages de cobalamine et de folates sont en cours.",
    q="Quel diagnostic de la liste faut-il inscrire ?", cible="Anémie mégaloblastique avec hémolyse intramédullaire par manque de cobalamine")
@item
def _033(i): V(i, "Un homme de 58 ans, à qui l'on a retiré tout l'estomac il y a trois ans pour un adénocarcinome, consulte son médecin de famille à Sierre. Se sentant bien, il a cessé de lui-même ses injections de cobalamine il y a deux ans. Il est fatigué et ressent des fourmillements dans les doigts. À l'examen, les conjonctives sont pâles, les réflexes sont présents. L'hémoglobine est à 94 g/l, le VGM à 112 fl, la vitamine B12 basse et la ferritine à 35 µg/l.",
    q="Quelle prise en charge est la plus indiquée ?", cible="Déficit en cobalamine après exérèse gastrique totale : recharge puis entretien",
    discr=["multivitamine standard", "injection mensuelle sans recharge", "dose sublinguale faible", "voie orale sans recharge"],
    o={"A": "Vitamine B12 intramusculaire de recharge, puis simple multivitamine orale chaque jour", "B": "Vitamine B12 intramusculaire une fois par mois d'emblée, sans recharge initiale",
       "C": "Vitamine B12 sublinguale 50 µg par jour, en entretien prolongé", "D": "Vitamine B12 intramusculaire de recharge, puis entretien par injections ou forte dose orale",
       "E": "Vitamine B12 orale 1000 µg par jour au long cours, sans dose intramusculaire initiale"})
@item
def _036(i): V(i, "Une femme de 28 ans, qui projette une grossesse dans les mois à venir, consulte son médecin de famille à Bulle. Ni elle ni sa famille n'ont eu d'anomalie de fermeture du tube neural ; elle ne prend aucun antiépileptique, n'a pas de diabète et son IMC est de 27 kg/m². À l'examen, la pression artérielle est à 118/72 mmHg. Elle consomme des légumes tous les jours et demande si un supplément est utile.",
    q="Quel conseil est le plus juste ?", cible="Prévention des défauts de fermeture du tube neural par la vitamine B9 avant la conception",
    discr=["début au test positif", "dose de 4 mg réservée au haut risque", "arrêt précoce", "alimentation seule"],
    o={"A": "Vitamine B9 0,4 mg/j à partir du test de grossesse positif, jusqu'à 12 semaines", "B": "Vitamine B9 4 mg/j au moins un mois avant de concevoir, jusqu'à 12 semaines",
       "C": "Vitamine B9 0,4 mg/j trois mois avant de concevoir, stoppée au test positif", "D": "Vitamine B9 0,4 mg/j au moins un mois avant de concevoir, jusqu'à 12 semaines",
       "E": "Alimentation suffisante en folates avec cinq portions de légumes par jour"})

@item
def _038(i): V(i, "Une femme de 52 ans, originaire du Sri Lanka, établie à Saint-Gall et employée de nuit, a mal aux os un peu partout, peine à se relever d'une chaise et marche en se dandinant. Après une densitométrie (T-score lombaire à -2,7), on lui a proposé un bisphosphonate. À l'examen, la pression des côtes et du bassin est douloureuse. Le bilan montre des phosphatases alcalines à 260 U/l, une calcémie à 2,12 mmol/l, une phosphatémie à 0,62 mmol/l, une PTH élevée, une 25-OH-vitamine D à 22 nmol/l et une créatinine normale ; le cliché du bassin montre des fissures corticales symétriques des branches ischio-pubiennes.",
    q="Quel diagnostic retenir, et quel traitement lui associer ?", cible="Défaut de minéralisation osseuse par manque de vitamine D, avec stries de Looser",
    discr=["perte osseuse de la ménopause", "Paget multifocal", "phosphaturie tumorale", "adénome parathyroïdien"],
    o={"A": "Ostéoporose de la ménopause ; bisphosphonate per os et calcium", "B": "Ostéomalacie par manque de vitamine D ; cholécalciférol en charge et calcium",
       "C": "Maladie osseuse de Paget à plusieurs sites ; zolédronate en une perfusion", "D": "Ostéomalacie d'origine tumorale ; recherche d'une tumeur productrice de FGF23",
       "E": "Hyperparathyroïdie primitive ; échographie et scintigraphie du cou"})
@item
def _039(i): V(i, "Un homme de 44 ans, qui vit cloîtré chez lui et ne sort presque jamais au soleil, est amené aux urgences de l'Hôpital du Jura, à Porrentruy, pour des crampes et des fourmillements autour de la bouche. À l'examen, la percussion de la joue fait contracter la commissure labiale (signe de Chvostek). La calcémie corrigée est à 1,72 mmol/l, la phosphatémie à 0,62 mmol/l, la PTH à 18 pmol/l (norme 1,6 à 6,9), la 25-OH-vitamine D à 8 nmol/l, la magnésémie à 0,78 mmol/l et la créatinine à 74 µmol/l ; le QTc mesure 480 ms.",
    q="Quelle est la cause la plus probable de cette hypocalcémie ?", cible="Hypocalcémie carentielle avec parathormone réactionnelle élevée",
    discr=["résistance à la parathormone", "déficit en magnésium", "destruction auto-immune des parathyroïdes", "néphropathie chronique"],
    o={"A": "Une pseudo-hypoparathyroïdie, les reins résistant à la parathormone", "B": "Un déficit en magnésium, qui freine la sécrétion de parathormone",
       "C": "Un manque de vitamine D, avec hyperparathyroïdie réactionnelle", "D": "Une hypoparathyroïdie auto-immune, sans sécrétion de parathormone",
       "E": "Une insuffisance rénale chronique, avec défaut de 1-alpha-hydroxylation"})
@item
def _058(i): V(i, "Un homme de 69 ans, hospitalisé à l'Hôpital cantonal de Saint-Gall, souffre du bas du dos depuis deux mois. À l'examen, la percussion des épineuses lombaires est douloureuse, sans déficit neurologique. L'hémoglobine est à 86 g/l et la calcémie corrigée à 3,1 mmol/l. L'image jointe montre le cliché de profil du crâne.",
    q="Quel examen confirme le plus directement le diagnostic suggéré ?", cible="Plasmocytome multiple : lacunes crâniennes, anémie et hypercalcémie",
    discr=["métastases de la prostate", "hyperparathyroïdie", "imagerie isotopique"],
    o={"A": "Scintigraphie osseuse du squelette entier au technétium, avec clichés ciblés", "B": "Immunofixation et électrophorèse du sérum, avec chaînes légères libres",
       "C": "PSA sanguin, puis biopsies de la prostate sous échographie s'il est élevé", "D": "Parathormone et PTHrP, puis scintigraphie des glandes parathyroïdes",
       "E": "Ponction-biopsie d'une lacune crânienne guidée par le scanner"})
@item
def _064(i): V(i, "Un homme de 35 ans pesant 80 kg arrive au centre des grands brûlés du CHUV, à Lausanne, une heure après l'incendie de son appartement ; les brûlures du deuxième degré profond et du troisième degré couvrent environ 40 % de sa surface corporelle. À l'examen, il est conscient, la pression artérielle est à 112/70 mmHg et la fréquence cardiaque à 118/min. Quatre heures après l'accident, l'albuminémie a déjà chuté à 24 g/l et des œdèmes se constituent. L'équipe calcule les apports selon Parkland (4 ml/kg par % de surface brûlée).",
    q="Quels apports faut-il prévoir durant les huit premières heures après la brûlure ?", cible="Réanimation liquidienne du brûlé étendu selon Parkland : moitié du volume en 8 heures",
    discr=["volume de 24 heures en 8 heures", "colloïdes précoces", "restriction hydrique"],
    o={"A": "Cristalloïde balancé (Ringer lactate) : 6400 ml, débit guidé par une diurèse de 0,5 ml/kg/h", "B": "Cristalloïde balancé (Ringer lactate) : 12 800 ml, débit guidé par une diurèse de 0,5 ml/kg/h",
       "C": "Albumine à 20 % dès la première heure, pour ramener l'albuminémie à 30 g/l", "D": "Sérum physiologique, 3200 ml, adaptés à la pression veineuse centrale",
       "E": "Restriction des apports et furosémide, pour freiner les œdèmes"})
@item
def _071(i): V(i, "Une femme de 29 ans consulte son médecin de famille à Nyon pour des brûlures mictionnelles, des envies pressantes et fréquentes et des urines troubles depuis la veille. À l'examen, elle est apyrétique, la fosse lombaire est indolore et la pression artérielle normale ; le test de grossesse est négatif. La bandelette urinaire révèle des nitrites, des leucocytes et une croix de protéines, sans sang. Il s'agit de son premier épisode cette année.",
    q="Quelle conduite est la plus juste ?", cible="Protéinurie passagère au cours d'une cystite simple : recontrôle après guérison",
    discr=["quantification pendant l'infection", "fluoroquinolone", "culture systématique"],
    o={"A": "Fosfomycine 3 g en une prise, puis nouvelle bandelette une fois l'infection guérie", "B": "Fosfomycine 3 g en une prise, avec un RAC sur la même miction pour chiffrer la protéinurie",
       "C": "Ciprofloxacine pendant trois jours, puis RAC de confirmation la semaine suivante", "D": "Uroculture d'abord, antibiotique seulement au vu de l'antibiogramme",
       "E": "Amoxicilline-acide clavulanique sept jours et échographie de l'appareil urinaire"})
@item
def _079(i): V(i, "Une femme de 51 ans, domiciliée à Moutier, consulte son médecin de famille parce qu'elle est fatiguée. Elle a des règles très abondantes depuis un an et des selles parfois plus molles ; aucune coloscopie n'a jamais été faite. À l'examen, la rate n'est pas palpable. L'hémoglobine est à 92 g/l, le VGM à 68 fl, la ferritine à 7 µg/l, les plaquettes à 720 G/l, les leucocytes normaux et la CRP à 4 mg/l.",
    cible="Thrombocytose secondaire à une carence martiale : bilan digestif et gynécologique",
    discr=["mutation JAK2 recherchée d'emblée", "endoscopie retardée", "fer sans enquête étiologique"],
    o={"A": "Fer de substitution, endoscopies haute et basse, bilan gynécologique", "B": "Fer de substitution et échographie endovaginale, endoscopie si persistance",
       "C": "Fer par voie veineuse, puis contrôle des plaquettes et de la ferritine à trois mois", "D": "Fer de substitution et coloscopie, gastroscopie seulement si celle-ci est normale",
       "E": "Recherche des mutations JAK2 V617F et CALR, puis fer selon le résultat"})

@item
def _008(i): V(i, "Une femme de 38 ans, domiciliée à Bienne, vient d'être opérée d'un cancer du sein triple négatif ; le bilan d'extension est négatif et une chimiothérapie adjuvante est programmée. Sa sœur a eu un cancer de l'ovaire à 44 ans ; leur mère, 70 ans, va bien. À l'examen, la cicatrice est propre, sans adénopathie axillaire. Mère de deux filles de 12 et 15 ans, elle se demande si elle porte une prédisposition héréditaire et ce que cela signifierait pour elles.",
    q="Quelle démarche est la plus appropriée ?", cible="Cancer du sein triple négatif jeune et cancer ovarien familial : consultation d'oncogénétique avant analyse",
    discr=["test avant conseil", "abstention de test", "test présymptomatique des mineures", "surveillance radiologique seule"],
    o={"A": "Prescrire d'emblée un panel de gènes et ne voir le généticien qu'une fois le résultat rendu", "B": "Ne pas tester, une seule parente du premier degré étant atteinte",
       "C": "Proposer à ses deux filles le même test présymptomatique pendant la consultation", "D": "Orienter vers une consultation d'oncogénétique pour un conseil, puis analyser la patiente",
       "E": "S'en tenir à une IRM mammaire annuelle, le test ne changeant rien à son traitement"})
@item
def _092(i): V(i, "Une femme de 27 ans, accompagnée d'une amie, se présente aux urgences de l'HFR, à Fribourg, sept heures après avoir été violée par un inconnu, avec pénétration vaginale sans préservatif. À l'examen, elle est stable sur le plan circulatoire, très anxieuse, et porte encore ses vêtements. Elle n'utilise aucune contraception et ne sait pas si elle portera plainte.",
    q="Que faut-il lui proposer dans les premières heures ?", cible="Viol récent : constat consenti, contraception d'urgence et prophylaxie antirétrovirale",
    discr=["prophylaxie subordonnée au statut de l'agresseur", "lévonorgestrel préféré", "signalement imposé", "examen différé"],
    o={"A": "Constat médico-légal avec son accord, contraception d'urgence, PEP VIH selon le statut de l'agresseur", "B": "Constat médico-légal avec son accord, contraception d'urgence et prophylaxie post-exposition VIH",
       "C": "Lévonorgestrel 1,5 mg plutôt qu'ulipristal, plus efficace à sept heures", "D": "Signalement à la police par le médecin, sans le consentement de la patiente",
       "E": "Examen reporté à la consultation LAVI du lendemain, après une douche"})
@item
def _093(i): V(i, "Un homme de 47 ans est admis aux urgences du Centre hospitalier de Bienne pour une douleur épigastrique d'installation brutale il y a trois heures, qui s'est étendue à tout l'abdomen. Il prend de l'ibuprofène depuis deux semaines pour un lumbago. À l'examen, la température est à 37,8 °C, la fréquence cardiaque à 112/min, la pression artérielle à 118/72 mmHg ; le ventre est dur comme du bois, avec une défense diffuse que la palpation douce ne lève pas. La lipasémie est à 70 U/l.",
    q="Quelle conduite est la plus juste ?", cible="Ventre de bois sous AINS : perforation probable, scanner et chirurgien",
    discr=["cliché debout", "antalgie retardée", "laparotomie à l'aveugle"],
    o={"A": "Cliché d'abdomen sans préparation debout d'abord, scanner si l'air libre manque", "B": "Antalgiques retardés jusqu'à l'avis chirurgical, pour ne pas masquer les signes",
       "C": "IPP par voie veineuse et sonde gastrique, chirurgien appelé si aggravation à 6 h", "D": "Laparotomie exploratrice immédiate, sans aucune imagerie",
       "E": "Voie veineuse, antalgie, scanner abdominal injecté et appel immédiat du chirurgien"})
@item
def _095(i): V(i, "Un homme de 66 ans, hypertendu, est amené aux urgences de l'Hôpital cantonal de Saint-Gall pour une douleur thoracique soudaine, en coup de poignard, qui file entre les omoplates. À l'examen, le pouls radial gauche est à peine perçu ; la pression artérielle est à 182/96 mmHg à droite et à 122/68 mmHg à gauche, la fréquence à 102/min ; il est conscient et l'abdomen est souple. L'ECG montre une hypertrophie ventriculaire gauche, sans sus-décalage de ST.",
    q="Quelle conduite immédiate est la plus juste ?", cible="Déchirure pariétale de l'aorte thoracique : freinage cardiaque puis angioscanner",
    discr=["traitement antithrombotique coronarien", "vasodilatateur avant freinage", "D-dimères préalables"],
    o={"A": "Héparine et double antiagrégation plaquettaire, comme pour un syndrome coronarien", "B": "Nitroprussiate IV pour une systolique sous 120 mmHg, en premier geste",
       "C": "D-dimères d'abord, l'angio-CT n'étant demandé que s'ils sont positifs", "D": "Coronarographie en urgence, pour exclure une occlusion coronaire masquée",
       "E": "Bêtabloquant IV pour une fréquence sous 60/min et angio-CT de l'aorte immédiat"})
@item
def _097(i): V(i, "Un homme de 82 ans est conduit aux urgences de l'Hôpital d'Yverdon-les-Bains : il n'a pas pu uriner depuis douze heures et souffre de plus en plus du bas-ventre. Trois jours plus tôt, il a commencé un antihistaminique de première génération contre des démangeaisons. Il a depuis longtemps des difficultés mictionnelles attribuées à sa prostate, sans chirurgie urologique. À l'examen, l'abdomen a l'aspect de l'image jointe ; la créatinine est à 128 µmol/l.",
    q="Quelle conduite est la plus juste ?", cible="Rétention aiguë d'urine médicamenteuse sur hypertrophie prostatique : sondage urétral",
    discr=["alpha-bloquant isolé", "cathéter sus-pubien d'emblée", "vidange plafonnée"],
    o={"A": "Alpha-bloquant seul et nouvel examen le lendemain, sans sonde entre-temps", "B": "Sondage urétral immédiat, alpha-bloquant et essai de retrait de la sonde à 2-3 jours",
       "C": "Cathéter sus-pubien d'emblée, la prostate gênant le passage par l'urètre", "D": "Sondage avec vidange plafonnée à 500 ml, la suite étant reportée de 24 heures",
       "E": "Furosémide IV, pour une insuffisance rénale aiguë d'allure fonctionnelle"})
@item
def _098(i): V(i, "Un homme de 29 ans consulte son médecin de famille à Nyon : il y a trois semaines, il a senti en se palpant une zone dure dans son testicule droit. À l'examen, la masse est ferme, indolore, opaque à la lumière et intratesticulaire ; l'épididyme est souple et les régions inguinales sont libres. Il n'a ni fièvre, ni brûlure à la miction, ni écoulement, et voudrait attendre la fin de la saison de football.",
    q="Quelle conduite est la plus juste ?", cible="Nodule intratesticulaire dur du sujet jeune : échographie, marqueurs et voie inguinale",
    discr=["biopsie par voie scrotale", "antibiothérapie d'épreuve", "abord scrotal"],
    o={"A": "Ponction-biopsie du testicule par voie scrotale, pour préciser la nature de la masse", "B": "Antibiotique trois semaines pour une orchi-épididymite, imagerie en cas d'échec",
       "C": "Ablation du testicule par voie scrotale, plus simple et moins invasive pour lui", "D": "Scanner thoraco-abdominal d'abord, l'échographie du scrotum étant facultative",
       "E": "Échographie scrotale, dosage d'AFP, hCG et LDH, puis orchidectomie inguinale si tumeur"})

def _vois(i, old, new, pp):
    v = i["long_menu"]["voisins"]; v[v.index(old)] = new
    c = i["correction"]["pourquoi_pas"]; c[new] = pp; del c[old]
def _f006(i):
    _vois(i, "Syndrome de Cushing", "Hyperthyroïdie", "L'amaigrissement y fait penser, mais elle n'explique ni une glycémie à 13,4 mmol/l ni une HbA1c à 9,1 % ; aucun signe thyroïdien n'est décrit.")
    _vois(i, "Hyperglycémie", "Diabète insipide central", "La polyurie et la soif y font penser, mais la glycémie à 13,4 mmol/l et l'HbA1c à 9,1 % expliquent une polyurie osmotique ; le diabète insipide garde une glycémie normale.")
def _f067(i): _vois(i, "Hypothyroïdie", "Lymphœdème", "Il est ferme, prend peu le godet et ne s'accompagne ni d'hypoalbuminémie ni d'albuminurie massive.")
def _f003b(i):
    _vois(i, "Anticorps anti-transglutaminase IgA avec IgA totales", "TSH", "Un trouble thyroïdien peut modifier le transit, mais il n'explique pas un test de sang occulte positif ; la coloscopie reste l'examen à organiser.")
    _vois(i, "Biopsie duodénale", "Acide 5-hydroxy-indolacétique urinaire", "Il cherche une tumeur carcinoïde devant une diarrhée avec bouffées vasomotrices, absentes ici ; il ne répond pas à un test de sang occulte positif.")

@item
def _029(i): V(i, "Une femme de 38 ans, qui a subi un court-circuit gastrique il y a six semaines à l'Hôpital de l'Île, à Berne, revient aux urgences : depuis 24 heures, elle voit double et titube, après trois semaines de vomissements. Elle ne prend ses vitamines qu'irrégulièrement, avec de la sertraline et, à la demande, du tramadol. À l'examen, elle est par moments agitée mais orientée ; on note un nystagmus horizontal et une ataxie, la nuque est souple, les réflexes normaux et la température à 37,2 °C. La glycémie capillaire est à 4,1 mmol/l ; le scanner cérébral sans injection est normal et l'IRM ne sera faite que le lendemain.",
    q="Quel diagnostic de la liste faut-il retenir, pour le traiter sans délai ?", cible="Carence aiguë en thiamine après chirurgie de l'obésité (Gayet-Wernicke)")
RJ = {"FT9-001": " : sensibilisation aspergillaire requise et bronchectasies proximales évocatrices ; une éosinophilie basse n'exclut rien et l'IgE totale sert au suivi.",
 "FT9-004": " : portage sans diarrhée non traité, recherche réservée aux selles non moulées ; ni PCR de contrôle ni vancomycine préventive.",
 "FT9-008": " : le conseil génétique précède toute analyse, et les mineures ne sont pas testées.",
 "FT9-058": " : la protéine monoclonale signe le myélome devant lacunes, anémie et hypercalcémie.",
 "FT9-085": " : hématocrite visé sous 45 %, et l'âge au-delà de 60 ans impose la cytoréduction.",
 "FT9-092": " : prophylaxie antirétrovirale sans attendre le statut de l'agresseur ; constat et contraception avec son accord.",
 "FT9-006": " : deux critères concordants (HbA1c ≥ 6,5 % et glycémie aléatoire ≥ 11,1 mmol/l avec symptômes) suffisent, chez un adulte en surpoids, bicarbonates et cétonémie normaux.",
 "FT9-095": " : freiner la fréquence avant tout vasodilatateur, puis imager l'aorte."}
def _f003(i): R(i, "correction.pourquoi_pas.Ferritine", "(VGM 84 fl), mais une carence martiale chez un homme de 58 ans", "(VGM 86 fl), mais une carence martiale chez une femme ménopausée de 61 ans")
FIX = {"FT9-003": lambda i: (_f003(i), _f003b(i)), "FT9-006": _f006, "FT9-067": _f067,
 "FT9-007": lambda i: R(i, "options.B", "dans un an, colposcopie s'il est anormal", "dans un an, puis colposcopie s'il reste anormal"),
 "FT9-033": lambda i: R(i, "options.A", "multivitamine orale chaque jour", "multivitamine orale chaque jour, à vie"),
 "FT9-093": lambda i: R(i, "options.C", "chirurgien appelé si aggravation", "chirurgien appelé seulement si aggravation"),
 "FT9-098": lambda i: R(i, "options.A", "pour préciser la nature", "pour préciser d'abord la nature")}

NOEUD = {"conduite": {"FT9-004": "prevention", "FT9-007": "examen", "FT9-008": "examen", "FT9-024": "prevention", "FT9-027": "traitement", "FT9-028": "traitement",
    "FT9-033": "traitement", "FT9-036": "prevention", "FT9-043": "traitement", "FT9-045": "traitement", "FT9-051": "traitement", "FT9-059": "urgence", "FT9-064": "traitement",
    "FT9-068": "abstention", "FT9-069": "abstention", "FT9-071": "traitement", "FT9-074": "traitement", "FT9-077": "urgence", "FT9-079": "examen", "FT9-082": "prevention",
    "FT9-083": "abstention", "FT9-085": "traitement", "FT9-086": "traitement", "FT9-088": "examen", "FT9-089": "urgence", "FT9-090": "urgence", "FT9-091": "ethique_droit",
    "FT9-092": "urgence", "FT9-093": "urgence", "FT9-094": "urgence", "FT9-095": "urgence", "FT9-097": "urgence", "FT9-098": "examen"},
    "valeur": dict.fromkeys(["FT9-012", "FT9-015", "FT9-016", "FT9-022", "FT9-049"], "examen"),
    "examen discriminant": dict.fromkeys(["FT9-054", "FT9-058", "FT9-063", "FT9-072", "FT9-078", "FT9-084", "FT9-099"], "examen")}
MEDIA = {"FT9-005": "frottis", "FT9-035": "frottis", "FT9-037": "radiographie", "FT9-040": "photo_clinique", "FT9-042": "photo_clinique",
         "FT9-058": "radiographie", "FT9-096": "ct", "FT9-097": "photo_clinique"}

def rappel2(i):
    r = i.get("rappels") or []
    if len(r) >= 2: return 0
    c = i["correction"]; pj = c["pourquoi_juste"].split(". ")
    fen = pj[0].rstrip(".") + "."
    i["rappels"] = r + [{"terme": i["differentiels"]["cible_nom"], "survol": c["lecture_examen"], "fenetre": fen, "sources": list(r[0]["sources"])}]
    return 1

if __name__ == "__main__":
    d = json.load(open(SAUV, encoding="utf-8")); n = {"anti_clone": 0, "noeud": 0, "media": 0, "rappels": 0}
    for it in d:
        if it["id"] in T:
            T[it["id"]](it); n["anti_clone"] += 1
            L(it, REP.get(it["id"]), DIS.get(it["id"]))
            if it["id"] in RJ: it["correction"]["reponse"] = it["correction"]["reponse"].rstrip(".") + RJ[it["id"]]
            if it["id"] in FIX: FIX[it["id"]](it)
        nd = it["differentiels"].get("noeud")
        if nd in NOEUD: it["differentiels"]["noeud"] = NOEUD[nd][it["id"]]; n["noeud"] += 1
        if it["id"] in MEDIA: assert it["media"]["type"] in ("imagerie", "clinique"); it["media"]["type"] = MEDIA[it["id"]]; n["media"] += 1
        n["rappels"] += rappel2(it)
    open(DST, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); print(n)
