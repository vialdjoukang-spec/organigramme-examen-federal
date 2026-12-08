# -*- coding: utf-8 -*-
# G tour11 vague01 — corrections après contre-audit CA_G11V01 (08.12.2026) :
# remplacements GT11-002, 007, 015 ; corrections 004, 006, 008, 010, 012, 014, 018 ; marques retirées des libellés.
import build_g11_p1 as P1
from build_g11_p1 import add, AIPS
SSGO = "SSGO, Avis d'experts n° 90"
ESPEN23 = "Wunderle C, Gomes F, Schuetz P et al., ESPEN guideline on nutritional support for polymorbid medical inpatients, Clin Nutr 2023;42:1545-68"
JTA = "Japan Thyroid Association/Japan Endocrine Society, 2016 Guidelines for the management of thyroid storm, Endocr J 2016;63:1025-64"
LEGRO = "Legro RS et al., Letrozole versus Clomiphene for Infertility in the Polycystic Ovary Syndrome, N Engl J Med 2014;371:119-29"
KD24 = "KDIGO 2024 Clinical Practice Guideline for the Evaluation and Management of CKD, Kidney Int 2024;105(4S):S117-S314"
RMS_TBS = "Manguzzi E, Wainstein L, Desmeules J, Broers B, « Gestion de la douleur aiguë chez les patients sous traitements de substitution aux opioïdes », Rev Med Suisse 2018;14:1280-5"
EAACI = None

def D(i):
    for d in P1.ITEMS:
        if d['id'] == i: return d
    raise KeyError(i)

def sub(obj, old, new):
    if isinstance(obj, str): return obj.replace(old, new)
    if isinstance(obj, list): return [sub(x, old, new) for x in obj]
    if isinstance(obj, tuple): return tuple(sub(x, old, new) for x in obj)
    if isinstance(obj, dict): return {k: sub(v, old, new) for k, v in obj.items()}
    return obj

def subitem(i, old, new):
    d = D(i); n = sub(d, old, new)
    if n == d: raise ValueError(f"{i}: motif absent : {old[:50]}")
    d.clear(); d.update(n)

# ---------- GT11-002 (remplacement : choix du relais après hypoglycémie sous sulfonylurée, MRC G4) ----------
add(id="GT11-002", ssp="G1", rub="G1", fmt="A", setting="cabinet", classe="traitement",
 vignette="Un homme de 81 ans est revu au cabinet de son médecin de famille dix jours après un passage aux urgences : réveillé à 4 heures trempé de sueur et confus, il avait une glycémie capillaire à 2,4 mmol/l sous gliclazide à libération modifiée 90 mg/j, qui a été suspendu. Il vit avec son épouse, marche une heure par jour et reste autonome. Il a une hypertension traitée par amlodipine 5 mg/j et une maladie rénale chronique. Status : poids 74 kg, PA 134/78 mmHg, examen sans particularité. Depuis l'arrêt, glycémies à jeun de 9 à 11 mmol/l, sans nouvel épisode nocturne. HbA1c 8,4 %, DFGe 26 ml/min/1,73 m², potassium 4,6 mmol/l.",
 question="Quel traitement assure le contrôle glycémique avec le moindre risque d'hypoglycémie ?",
 options=["Metformine 500 mg deux fois par jour, au milieu des repas",
          "Linagliptine 5 mg une fois par jour, sans adaptation rénale",
          "Empagliflozine 10 mg une fois par jour, comme seul hypoglycémiant",
          "Gliclazide à libération modifiée réduit à 30 mg le matin",
          "Glibenclamide 1,75 mg le matin, avec une collation au coucher"],
 key="B",
 pj="Après une hypoglycémie nocturne sévère sous sulfonylurée, avec un DFGe à 26 ml/min/1,73 m², il faut un hypoglycémiant sans risque propre d'hypoglycémie et utilisable en insuffisance rénale sévère. L'AIPS de la linagliptine prévoit 5 mg une fois par jour, sans adaptation de dose en cas d'insuffisance rénale. La metformine est contre-indiquée sous 30 ml/min, l'effet glycémique de l'empagliflozine disparaît probablement sous 30 ml/min/1,73 m², et les sulfonylurées sont contre-indiquées en insuffisance rénale sévère.",
 pp={"A":"Contre-indiquée lorsque le DFGe est inférieur à 30 ml/min/1,73 m², en raison du risque d'acidose lactique.",
     "C":"Sous 30 ml/min/1,73 m², son effet hypoglycémiant est probablement nul ; son intérêt serait ici néphroprotecteur, non glycémique.",
     "D":"Une dose réduite reste une sulfonylurée, contre-indiquée en insuffisance rénale sévère, chez un patient qui vient de faire une hypoglycémie sévère.",
     "E":"Le glibenclamide, à demi-vie longue et à métabolites actifs, expose encore davantage aux hypoglycémies prolongées ; la collation ne supprime pas ce risque."},
 mec="Les inhibiteurs de la DPP-4 renforcent la sécrétion d'insuline de façon glucose-dépendante : seuls, ils provoquent peu d'hypoglycémies, à la différence des sulfonylurées, dont l'effet persiste quelle que soit la glycémie et se prolonge en insuffisance rénale.",
 piege="Reprendre une sulfonylurée à dose réduite, ou prescrire la metformine sans tenir compte du DFGe.",
 cs="En Suisse : linagliptine 5 mg/j (prise en charge par l'assurance obligatoire), autosurveillance glycémique pendant l'adaptation, HbA1c à trois mois avec une cible individualisée ; suivi néphrologique de la maladie rénale chronique G4.",
 src=[(AIPS+"linagliptine 5 mg, posologie","Die empfohlene Dosis beträgt 5 mg einmal täglich.","aips_linagliptine.txt"),
      (AIPS+"linagliptine 5 mg, insuffisance rénale","Bei Patienten mit eingeschränkter Nierenfunktion ist keine Dosisanpassung erforderlich.","aips_linagliptine.txt"),
      (AIPS+"metformine, contre-indications","Schwere Niereninsuffizienz (Kreatinin-Clearance < 30 ml/min, resp. eGFR < 30 ml/min/1.73 m","aips_metformine.txt"),
      (AIPS+"empagliflozine, insuffisance rénale","vermindert und bleibt bei Patienten mit einer eGFR < 30 ml/min/1,73 m2 wahrscheinlich aus.","aips_empagliflozine.txt"),
      (AIPS+"gliclazide à libération modifiée, contre-indications","Schwere Leber- oder Niereninsuffizienz: in diesen Fällen wird eine Insulintherapie empfohlen.","aips_gliclazide.txt")],
 plus_fausse="E — Le glibenclamide est la sulfonylurée la plus exposée aux hypoglycémies prolongées en insuffisance rénale.",
 lecture="81 ans, hypoglycémie sévère sous gliclazide, DFGe 26, HbA1c 8,4 % : linagliptine 5 mg/j sans adaptation.",
 diff={"cible":"choix de l'antidiabétique oral après une hypoglycémie sous sulfonylurée en MRC G4","cible_nom":"diabète","discrimines":["acidose lactique sous metformine","perte d'effet des gliflozines en insuffisance rénale","hypoglycémie prolongée sous glibenclamide"],"aspect":"relais par inhibiteur de la DPP-4 sans adaptation rénale","noeud":"traitement"},
 red={"red_flag":"Hypoglycémie sévère nocturne chez une personne âgée sous sulfonylurée.","sauts":2,"erreur_grave":"Reprendre une sulfonylurée ou prescrire la metformine sous 30 ml/min."},
 rappels=[("Inhibiteurs de la DPP-4","Linagliptine 5 mg/j.","Pas d'adaptation à la fonction rénale.","AIPS linagliptine"),
          ("Metformine et DFGe","Contre-indiquée sous 30 ml/min/1,73 m².","Risque d'acidose lactique.","AIPS metformine")])

# ---------- GT11-007 (remplacement : THM demandé 13 ans après la ménopause, risque CV très élevé) ----------
add(id="GT11-007", ssp="G7", rub="G7", fmt="Kprime", setting="cabinet", classe="affirmations",
 vignette="Une femme de 63 ans consulte au cabinet de sa gynécologue pour des bouffées de chaleur qui persistent depuis sa ménopause, survenue à 50 ans : six à huit par jour, avec des sueurs nocturnes qui la réveillent. Elle a une hypertension traitée par amlodipine 5 mg/j et a cessé de fumer à 58 ans ; LDL-cholestérol 4,3 mmol/l, sans traitement. Elle a lu qu'un traitement hormonal « protège le cœur » et souhaite en commencer un aussi pour cette raison. Elle n'a pas d'antécédent de cancer du sein ni de thrombose. Status : PA 146/88 mmHg, IMC 28 kg/m². Mammographie de l'an dernier normale. Risque cardiovasculaire à 10 ans selon SCORE2 : très élevé.",
 question="Concernant un traitement hormonal de la ménopause (THM) chez cette patiente, indiquez pour chaque affirmation si elle est exacte (+) ou inexacte (−).",
 kopts=[("Si un THM est instauré, sa durée doit d'emblée être limitée à cinq ans.",False),
        ("Débuter un THM à 63 ans, 13 ans après la ménopause, expose davantage à la maladie coronarienne, à la TEV et à l'AVC qu'un début avant 60 ans.",True),
        ("Un THM est indiqué ici pour réduire son risque cardiovasculaire.",False),
        ("Avec un risque cardiovasculaire à 10 ans très élevé, une consultation cardiologique doit précéder tout THM.",True)],
 pj="Troubles vasomoteurs persistants, mais hors de la « fenêtre d'intervention » (moins de 60 ans ou moins de 10 ans après la ménopause). Selon la SSGO, débuter un THM après 60 ans ou plus de 10 à 20 ans après la ménopause augmente le risque coronarien, de TEV et d'AVC ; le THM n'est pas indiqué en prévention cardiovasculaire ; un risque SCORE2 élevé ou très élevé impose une consultation cardiologique avant le THM ; la durée n'a pas à être limitée arbitrairement.",
 pp={"a":"Inexact : la SSGO juge inutile et non pertinent de limiter arbitrairement la durée ; le THM est réévalué chaque année.",
     "b":"Exact : le risque de base plus élevé rend le bénéfice/risque moins favorable après 60 ans ou plus de 10 ans après la ménopause.",
     "c":"Inexact : le THM n'est indiqué ni en prévention primaire ni en prévention secondaire des maladies cardiovasculaires.",
     "d":"Exact : en cas de risque élevé ou très élevé à 10 ans (SCORE2), l'avis cardiologique précède l'instauration."},
 mec="Les œstrogènes ont un effet favorable sur une paroi artérielle encore saine, mais peuvent déstabiliser des plaques déjà constituées : débuté tard, le THM perd son bénéfice coronarien et garde ses risques thrombotiques.",
 piege="Prescrire un THM pour « protéger le cœur », ou fixer d'emblée une durée maximale arbitraire.",
 cs="Information détaillée sur les bénéfices et les risques ; consultation cardiologique avant toute décision ; prise en charge de la pression artérielle et du LDL-cholestérol ; options non hormonales des troubles vasomoteurs selon l'avis d'experts SSGO n° 51 ; réévaluation annuelle si un THM est finalement retenu.",
 src=[(SSGO,"Les femmes qui débutent un THM après 60 ans ou plus de 10 à 20 ans après la ménopause ont un risque plus élevé de maladie coronarienne, de TEV et d'AVC","sggg90_mht.txt"),
      (SSGO,"Le THM n'est pas indiqué pour la prévention primaire ou secondaire des maladies cardiovasculaires.","sggg90_mht.txt"),
      (SSGO,"En cas de risque élevé ou très élevé de maladie cardiovasculaire à 10 ans, une consultation cardiologique doit précéder l'instauration d'un THM.","sggg90_mht.txt"),
      (SSGO,"Il n'est pas nécessaire ni pertinent de limiter arbitrairement la durée d'utilisation d'un THM.","sggg90_mht.txt")],
 plus_fausse="c — Le THM n'a aucune indication en prévention cardiovasculaire.",
 lecture="63 ans, ménopause à 50 ans, SCORE2 très élevé, demande un THM « pour le cœur » : hors fenêtre, avis cardiologique d'abord.",
 diff={"cible":"THM demandé hors fenêtre d'intervention chez une femme à risque cardiovasculaire très élevé","cible_nom":"Ménopause/périménopause","discrimines":["prévention cardiovasculaire hormonale","limitation arbitraire de durée","fenêtre d'intervention thérapeutique"],"aspect":"bénéfice/risque d'un THM débuté tardivement","noeud":"prevention"},
 red={"red_flag":"Risque cardiovasculaire à 10 ans très élevé chez une femme qui demande un THM.","sauts":2,"erreur_grave":"Instaurer un THM en prévention cardiovasculaire sans avis cardiologique."},
 rappels=[("Fenêtre d'intervention","Moins de 60 ans ou moins de 10 ans après la ménopause.","Bénéfices supérieurs aux risques.","SSGO n° 90"),
          ("SCORE2","Risque cardiovasculaire à 10 ans.","Élevé ou très élevé : avis cardiologique avant THM.","SSGO n° 90")])

# ---------- GT11-015 (remplacement : dénutrition par isolement et état dentaire, cibles ESPEN 2023) ----------
add(id="GT11-015", ssp="G16", rub="G16", fmt="Kprime", setting="hopital", classe="affirmations",
 vignette="Une femme de 86 ans, veuve depuis un an et vivant seule, est hospitalisée dans le service de médecine interne pour une pneumonie. Depuis la perte de deux dents et une prothèse devenue instable, elle se nourrit surtout de pain trempé et de café au lait ; elle sort peu et a perdu 7 kg en quatre mois. Status : poids 50 kg, taille 1,58 m, IMC 20 kg/m², fonte musculaire, dentition incomplète, pas d'œdème. Dépistage NRS 2002 : 4 points. Albumine 30 g/l, CRP 88 mg/l, DFGe 58 ml/min/1,73 m², potassium et phosphate normaux. Il n'existe pas de calorimétrie indirecte dans l'établissement.",
 question="Concernant le support nutritionnel de cette patiente, indiquez pour chaque affirmation si elle est exacte (+) ou inexacte (−).",
 kopts=[("Son âge impose de limiter les protéines à 0,8 g/kg/j.",False),
        ("Le support nutritionnel peut attendre la guérison de la pneumonie.",False),
        ("Une cible d'environ 27 kcal/kg/j, soit environ 1350 kcal/j, est appropriée.",True),
        ("Avec un IMC de 20 kg/m², un suivi du poids suffit, sans support nutritionnel.",False)],
 pj="Dénutrition par isolement social et troubles dentaires (perte de 12 % du poids en quatre mois, NRS 2002 à 4), révélée par une pneumonie. ESPEN 2023 : en l'absence de calorimétrie, la dépense énergétique totale du patient polymorbide de 65 ans ou plus s'estime à environ 27 kcal/kg/j (ici environ 1350 kcal/j) ; protéines 1,2 à 1,5 g/kg/j (60 à 75 g/j) ; 0,8 g/kg/j seulement si le DFGe est inférieur à 30 sans suppléance ; support individualisé débuté dans les 48 heures.",
 pp={"a":"Inexact : 1,2 à 1,5 g/kg/j (60 à 75 g/j) ; la limite de 0,8 g/kg/j vaut pour un DFGe < 30 ml/min/1,73 m² sans suppléance rénale.",
     "b":"Inexact : un support précoce (moins de 48 heures après l'admission) est recommandé ; dans EFFORT, la mortalité à 30 jours a baissé de 35 %.",
     "c":"Exact : 27 kcal/kg de poids actuel par jour, soit environ 1350 kcal/j pour 50 kg.",
     "d":"Inexact : l'IMC ne suffit pas ; la perte de poids et le dépistage positif imposent un support nutritionnel individualisé."},
 mec="L'apport insuffisant (mastication difficile, isolement) et l'inflammation de la pneumonie accroissent le catabolisme protéique et la fonte musculaire, d'où le besoin protéique accru du sujet âgé hospitalisé.",
 piege="Se rassurer sur un IMC normal, ou restreindre les protéines chez une personne âgée sans insuffisance rénale sévère.",
 cs="En Suisse : conseil diététique dès l'admission, texture adaptée, suppléments nutritifs oraux (remboursés sous conditions), avis de médecine dentaire, puis organisation du retour à domicile (repas livrés, aide à domicile) et suivi du poids.",
 src=[(ESPEN23,"In the absence of IC, TEE for polymorbid older patients (aged ≥65 years) can be estimated at approximately 27 kcal/kg actual body weight/day.","espen2023_polymorbid.txt"),
      (ESPEN23,"Polymorbid medical inpatients requiring nutritional support shall receive 1.2–1.5 g protein/kg of body weight per day","espen2023_polymorbid.txt"),
      (ESPEN23,"who are not on kidney replacement therapy, a low amount of protein of 0.8 g protein/kg body weight/day should be targeted.","espen2023_polymorbid.txt"),
      (ESPEN23,"Early nutritional support (i.e. provided in less than 48 h post hospital admission) compared to later nutritional support shall be performed in polymorbid medical inpatients","espen2023_polymorbid.txt"),
      (ESPEN23,"By 30 days, patients in the IG experienced 21% less adverse clinical outcomes and 35% lower mortality","espen2023_polymorbid.txt")],
 plus_fausse="a — La restriction protéique ne concerne que le DFGe < 30 ml/min/1,73 m².",
 lecture="86 ans, isolée, édentée, −7 kg, NRS 4, pneumonie : 27 kcal/kg/j, 1,2–1,5 g/kg/j de protéines, dans les 48 h.",
 diff={"cible":"cibles énergétiques et protéiques ESPEN 2023 chez une personne âgée isolée et édentée","cible_nom":"isolement social/précarité/troubles dentaires","discrimines":["restriction protéique liée à l'âge","report du support nutritionnel","IMC faussement rassurant"],"aspect":"chiffrage du support nutritionnel hospitalier","noeud":"traitement"},
 red={"red_flag":"Perte de poids de plus de 10 % chez une personne âgée vivant seule.","sauts":2,"erreur_grave":"Différer le support ou restreindre les protéines sans indication rénale."},
 rappels=[("Besoins énergétiques du polymorbide âgé","Environ 27 kcal/kg/j sans calorimétrie.","30 kcal/kg/j, atteints lentement, si maigreur sévère.","ESPEN 2023"),
          ("Besoins protéiques","1,2 à 1,5 g/kg/j.","0,8 g/kg/j si DFGe < 30 sans suppléance.","ESPEN 2023")])

# ---------- GT11-004 : doses de crise (C1) ----------
d = D("GT11-004")
d["cs"] = ("Soins intensifs ; thiamazole 60 mg/j ou propylthiouracile 600 mg/j (JTA ; en Suisse, carbimazole à la dose haute, AIPS 20–60 mg/j en 2–3 prises) ; "
           "iodure inorganique environ 200 mg/j, au moins 1 heure après l'antithyroïdien ; β1-bloquant : landiolol 1 µg/kg/min IV (1–10 µg/kg/min) ou esmolol 1 mg/kg IV en 30 secondes "
           "puis jusqu'à 150 µg/kg/min, ou bisoprolol 2,5–5 mg/j per os ; hydrocortisone 100 mg IV toutes les 8 heures ; refroidissement et traitement du déclencheur.")
d["src"] = [s if s[2] != "jta_storm_2016.txt" else (JTA, s[1], s[2]) for s in d["src"]] + [
    (JTA,"The recommended dose of oral MMI is 60 mg/day","jta_storm_2016.txt"),
    (JTA,"the recommended dose is approximately 200 mg/day","jta_storm_2016.txt"),
    (JTA,"Landiolol should be initially administered intravenously at a dose of 1 μg/kg/min","jta_storm_2016.txt"),
    (JTA,"Esmolol should be initially administered intravenously at a dose of 1 mg/kg for 30 seconds","jta_storm_2016.txt"),
    (JTA,"Bisoprolol should be administered orally at a dose of 2.5–5 mg/day.","jta_storm_2016.txt")]

# ---------- GT11-006 : poids et dose d'adrénaline sourcée (m1) ----------
subitem("GT11-006", "par voie intramusculaire dans le deltoïde, assise.", "par voie intramusculaire dans le deltoïde, assise ; elle pèse 50 kg.")
subitem("GT11-006", "adrénaline 0,01 mg/kg IM, au maximum 0,5 mg.", "adrénaline 1 mg/ml 0,01 mg/kg IM dans la face antérolatérale de la cuisse, soit 0,5 mg chez cette adolescente de 50 kg.")
d = D("GT11-006")
if not any("0.01 mg/kg in healthcare settings" in s[1] for s in d["src"]):
    d["src"].append(("Muraro A et al., EAACI guidelines: Anaphylaxis (2021 update), Allergy 2022;77:357-77","intramuscular adrenaline dose is 0.01 mg/kg in healthcare settings.","eaaci2021.txt"))

# ---------- GT11-008 : dose du létrozole (C2) ----------
d = D("GT11-008")
d["options"][0] = "Létrozole 2,5 mg/j cinq jours dès le 3e jour du cycle"
d["pj"] = d["pj"].replace("place le létrozole en premier traitement pharmacologique d'induction de l'ovulation",
    "place le létrozole en premier traitement pharmacologique d'induction de l'ovulation (2,5 mg/j pendant cinq jours dès le 3e jour du cycle, augmenté par paliers de 2,5 mg jusqu'à 7,5 mg/j en l'absence d'ovulation)")
d["cs"] = ("En Suisse, l'induction de l'ovulation est confiée à un gynécologue ou à un centre de médecine de la reproduction : létrozole 2,5 mg/j du 3e au 7e jour du cycle, "
           "augmenté de 2,5 mg par cycle jusqu'à 7,5 mg/j si pas d'ovulation (progestérone en milieu de phase lutéale), au plus cinq cycles ; usage hors indication, avec information de la patiente et monitorage échographique.")
d["src"] += [(LEGRO,"letrozole (2.5 mg daily) in a 1:1 ratio in permuted blocks of two, four, or six, beginning on cycle day 3 for 5 days","legro_letrozole_2014.txt"),
             (LEGRO,"the maximum daily dose of letrozole was 7.5 mg (three pills), both given for 5 days.","legro_letrozole_2014.txt")]
if "pp" in d and "A" in d["pp"]: pass

# ---------- GT11-010 : nuance transfusion (m2) ----------
d = D("GT11-010")
d["pp"]["B"] = "Une transfusion augmente encore la viscosité ; si elle est indispensable, elle est différée ou réalisée prudemment après la plasmaphérèse."

# ---------- GT11-012 : KDIGO 2024 (m3) ----------
d = D("GT11-012")
d["src"] = [(KD24,"We suggest maintaining a protein intake of 0.8 g/kg body weight/d in adults with CKD G3–G5 (2C).","kdigo2024.txt"),
            (KD24,"Avoid high protein intake (>1.3 g/kg body weight/d) in adults with CKD at risk of progression.","kdigo2024.txt"),
            (KD24,"In older adults with underlying conditions such as frailty and sarcopenia, consider higher protein","kdigo2024.txt")]
d["options"][2] = "Viser au moins 0,8 g/kg/j de protéines avec des apports énergétiques suffisants"
d["pj"] = ("Maladie rénale chronique G4 avec dénutrition (perte de 9 % du poids, albumine 31 g/l, fonte musculaire) entretenue par une restriction protéique excessive et non encadrée. "
           "KDIGO 2024 suggère de maintenir l'apport à 0,8 g/kg/j en MRC G3–G5 (recommandation 3.3.1.1), d'éviter plus de 1,3 g/kg/j, et d'envisager des cibles protéiques et caloriques plus élevées "
           "chez le sujet âgé fragile ou sarcopénique (point pratique 3.3.1.5). Il faut donc remonter les protéines à au moins 0,8 g/kg/j (environ 49 g/j pour 61 kg), sans dépasser 1,3 g/kg/j, et couvrir les besoins énergétiques.")
d["rappels"] = [("Apport protéique en MRC G3–G5","0,8 g/kg/j (KDIGO 2024, 3.3.1.1).","Éviter > 1,3 g/kg/j ; plus chez le sujet âgé fragile.","KDIGO 2024"),
                ("Dénutrition","Perte > 5 % en 6 mois ou IMC bas avec fonte musculaire.","Pronostic péjoratif en MRC.","KDIGO 2024")]

# ---------- GT11-014 : profil varié (m6) ----------
subitem("GT11-014", "Une étudiante de 24 ans", "Une femme de 31 ans, serveuse,")
subitem("GT11-014", "elle s'endort en cours", "elle s'endort pendant ses pauses et dans le bus")

# ---------- GT11-018 : référence RMS complète (m5) ----------
d = D("GT11-018")
d["src"] = [(RMS_TBS, s[1], s[2]) if s[2] == "rms_hio_2018.txt" else s for s in d["src"]]
