# Lot 4, phase A (08.12.2026) : corrections du contre-audit indépendant (C1, C2, M1-M4, m1-m6, m8).
# Repart des sauvegardes avant_corrections_20261208d_* ; idempotent. Lancer depuis QCMs_XAI.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot4_lib import R, S, run
SRC_HUG = "[HUG, Guide médical de prise en charge du diabète en milieu intra-hospitalier, référentiel HUG_000001131 v1.0, approuvé le 14.05.2024, p. 9 « Prise en charge de l'acidocétose euglycémique (sous iSGLT2) » — « Glucose 5% 100-1000 mL/h selon l'état d'hydratation » ; « 0.1 U/kgBW en bolus IV + 0.1 U/kgBW/h IV continu » ; « Réévaluer les cétones capillaires toutes les 2 heures. Cible: <0.6 mmol/L » ; « Si K+ <3.3 mmol/L: donner 20-30 mEq/h jusqu'à K+ ≥3,3 mmol/L » ; « pH ≥6.9 : pas de supplémentation » ; « NE PAS REPRENDRE le traitement par inhibiteur du SGLT2 (contre-indication définitive) » — https://www.hug.ch/vdoc/HUG_000001131.pdf]"
SRC_TEMESTA = "[Information professionnelle Temesta®/- Expidet®/- Injection (Pfizer AG), Compendium suisse des médicaments, rubrique Posologie, texte lu sur le miroir readkong — « En psychiatrie. Dans des états anxieux aigus avec ou sans excitation psychomotrice (et dépendant de sa cause, de son importance, ainsi que du poids corporel du patient), administrer comme dose initiale 0,05 mg par kg de poids corporel par voie i.v. ou 2–4 mg » — https://fr.readkong.com/page/temesta-expidet-injection-pfizer-1301601]"
SRC_FERINJECT = "[Information professionnelle Ferinject® (Vifor), rubrique Posologie, texte AIPS — « La dose unique maximale autorisée est de 20 mg de fer/kg de poids corporel, sans toutefois dépasser 1000 mg de fer » ; « La dose cumulée maximale recommandée de Ferinject est de 1000 mg de fer (20 ml de Ferinject) par semaine » ; « Ferinject doit toujours être dilué dans une solution de chlorure de sodium stérile à 0,9 % » — extraits cités dans _etat_des_lieux/rapports/R_CORRECTIONS_20261208/sources/EXTRAITS.md]"
SRC_PGB = "[Kwatra V et al., Differential Diagnosis and Treatment of Restless Legs Syndrome: A Literature Review, Cureus 2018;10(9):e3297, Table 2 « Recommended dosage of α2δ calcium channel ligands » — « Pregabalin | 75 mg | 150 – 450 mg » ; « Gabapentin | 300 mg | 900 – 1200 mg » — https://doi.org/10.7759/cureus.3297 ; statut suisse : Restless Legs Selbsthilfegruppe Schweiz — gabapentine et prégabaline « ne sont pas autorisées en Suisse pour le SJSR (« off label ») » ; « Le dosage doit être augmenté lentement » — https://www.restless-legs.ch/home-fran%C3%A7ais/traitement/traitement-symptomatique/]"

# ---------- vague01 ----------
def g019(i): R(i, "correction.pourquoi_pas.D", "La glimépiride reste", "Le glimépiride reste")
V01 = {"GT9-019": g019}

# ---------- vague02 ----------
def g021(i): R(i, "vignette", "est héliporté par la Rega aux urgences", "est amené par une ambulance du 144 aux urgences")
def g025(i):
    S(i, "options.B", "Défaut de sécrétion de l'hormone antidiurétique par une lésion de la région sellaire")
    S(i, "options.C", "Potomanie psychogène avec polyurie hypotonique de dilution")
    S(i, "correction.reponse", "B. Défaut de sécrétion de l'hormone antidiurétique par une lésion de la région sellaire (déficit central en arginine-vasopressine).")
def g035(i):
    S(i, "correction.pourquoi_pas.A", "Cocher « indéterminée » est juste, mais ne suffit pas : une mort indéterminée doit être annoncée à la police ou au ministère public (SGRM 2023).")
    S(i, "correction.pourquoi_pas.B", "Accorder l'incinération revient à traiter le décès comme naturel, ce qui est impossible ici ; une crémation précoce détruit en outre des éléments d'investigation.")
V02 = {"GT9-021": g021, "GT9-025": g025, "GT9-035": g035}

# ---------- vague03 ----------
def g043(i): R(i, "correction.conduite_suisse", "le dantrolène (Dantrolen® ou Agilus®)", "le dantrolène")
def g044(i):
    S(i, "options.A", "Une kaliémie remontée à 3,3 mmol/l ou plus sous potassium IV")
    S(i, "correction.reponse", "A. Une kaliémie remontée à 3,3 mmol/l ou plus sous potassium IV.")
def g054(i):
    R(i, "correction.conduite_suisse", "(p. ex. Vitarubin®)", "(cyanocobalamine)")
    for k in ("survol", "fenetre"): R(i, f"rappels.1.{k}", "Vitarubin® 1 000 µg", "Cyanocobalamine 1 000 µg")
V03 = {"GT9-043": g043, "GT9-044": g044, "GT9-054": g054}

# ---------- vague04 ----------
def g062(i):
    R(i, "vignette", "sans chimioprophylaxie. À l'examen", "sans chimioprophylaxie ; il pèse 72 kg. À l'examen")
    i["correction"]["pourquoi_juste"] += " Posologie à partir de 35 kg : artéméther-luméfantrine 20/120 mg, 4 comprimés par prise, chacune avec un repas gras ou du lait. L'information professionnelle suisse prévoit 6 prises en 3 jours (0, 8, 24, 36, 48 et 60 h, soit 24 comprimés) ; Swiss TPH 2026 y ajoute 4 prises à 72, 84, 96 et 108 h, soit 10 prises en 5 jours (40 comprimés), schéma à retenir."
    R(i, "correction.conduite_suisse", "traitement oral ambulatoire du paludisme non compliqué,", "traitement oral ambulatoire du paludisme non compliqué par artéméther-luméfantrine 20/120 mg, 4 comprimés par prise avec un repas gras, à 0, 8, 24, 36, 48, 60, 72, 84, 96 et 108 h (10 prises, 40 comprimés),")
    for k in ("survol", "fenetre"):
        S(i, f"rappels.1.{k}", "4 comprimés à 20/120 mg par prise dès 35 kg, avec aliment gras ou lait ; 10 prises sur 5 jours en Suisse (0, 8, 24, 36, 48, 60, 72, 84, 96, 108 h), contre 6 prises sur 3 jours dans l'information professionnelle.")
    s = i["correction"]["sources"]
    R(i, "correction.sources.0", "« Hyperparasitaemia ≥2% » ;", "« Hyperparasitaemia ≥2% » ; tableau II : « 2 doses/day for 5 days », « 0, 8, 24, 36, 48, 60, 72, 84, 96, 108 h », « RIAMET (1 tabl. = 20/120 mg) », « ≥35 kg: 4 tabl./dose [total 40 tabl.] » ;")
    R(i, "correction.sources.1", "« ils doivent prendre", "« Un cycle thérapeutique de trois jours comportant en tout 6 doses est en principe recommandé » ; « ils doivent prendre")
def g063(i):
    R(i, "vignette", "À l'examen, il est apyrétique, sans lésion des paumes ni des plantes, sans ganglion ni signe pulmonaire ; le frottement de la peau ne déclenche aucune plaque.",
      "À l'examen, il est apyrétique ; l'érythème centro-facial porte des télangiectasies, des papules et des pustules sans comédons, et le nez paraît épaissi.")
    R(i, "correction.pourquoi_pas.Sarcoïdose", "atteinte pulmonaire ou ganglionnaire, absente ici", "atteinte pulmonaire ou ganglionnaire que rien n'évoque ici")
    R(i, "correction.pourquoi_pas.Syphilis secondaire", "rien de tel ici, et les pustules centro-faciales évoluent depuis trois ans", "elle ne dure pas trois ans, alors qu'ici les pustules centro-faciales récidivent depuis des mois sur un érythème ancien")
    S(i, "correction.pourquoi_pas.Mastocytose systémique", "Ses flushs s'accompagnent d'un prurit, de lésions urticariennes et de signes systémiques ; ici, il n'y a pas de prurit, et elle ne donne pas de papulopustules centro-faciales.")
    S(i, "correction.plus_fausse", "Mastocytose systémique : les flushs trompent, mais l'absence de prurit et les papulopustules centro-faciales l'écartent.")
    R(i, "correction.piege", "ou chercher une tumeur neuroendocrine devant un flush sans diarrhée", "ou explorer une mastocytose devant des flushs sans prurit")
def g065(i):
    R(i, "correction.pourquoi_pas.A", "L'ivermectine crème (Soolantra) a", "L'ivermectine en crème a")
    R(i, "correction.conduite_suisse", "diméticone 4 % (Hedrin® Xpress gel, Paranix® Sensitive)", "diméticone 4 % (gel ou lotion)")
def g069(i):
    R(i, "vignette", "Mariée, mère de deux adolescents, elle enseigne le français dans un gymnase et prépare ses cours chaque soir ; son mari, ingénieur, a insisté pour l'amener.",
      "Elle pèse 64 kg ; sa dernière HbA1c, il y a trois mois, était à 7,4 %.")
    R(i, "correction.pourquoi_juste", "L'information professionnelle de Jardiance", "L'information professionnelle suisse de l'empagliflozine")
    S(i, "correction.conduite_suisse", "Aux urgences suisses (protocole HUG 2024 de l'acidocétose euglycémique sous iSGLT2) : arrêt de l'empagliflozine ; glucose 5 % IV, 100 à 1000 ml/h selon l'hydratation ; insuline IV 0,1 U/kg en bolus puis 0,1 U/kg/h (environ 6 U puis 6 U/h pour 64 kg), jusqu'à une cétonémie < 0,6 mmol/l ; potassium IV 20 à 30 mmol/h si la kaliémie est < 3,3 mmol/l ; pas de bicarbonate tant que le pH reste ≥ 6,9. Ce protocole interdit de reprendre l'iSGLT2 (contre-indication définitive).")
    i["correction"]["sources"].append(SRC_HUG)
def g070(i):
    R(i, "correction.pourquoi_juste", "les benzodiazépines sont justifiées en cas d'agitation.", "les benzodiazépines sont justifiées en cas d'agitation (lorazépam 2 à 4 mg IV, ou 0,05 mg/kg, en dose initiale selon l'information professionnelle suisse).")
    R(i, "correction.conduite_suisse", "benzodiazépines si agitation", "lorazépam 2 à 4 mg IV (ou 0,05 mg/kg) si agitation")
    for k in ("survol", "fenetre"): R(i, f"rappels.1.{k}", "benzodiazépines si agitation", "lorazépam 2 à 4 mg IV si agitation")
    i["correction"]["sources"].append(SRC_TEMESTA)
def g071(i):
    R(i, "vignette", "Il vit seul, travaille sur un chantier et dit avoir oublié de boire depuis deux jours.", "La température est à 38,6 °C et la saturation à 94 % à l'air ambiant.")
    R(i, "correction.pourquoi_pas.B", "l'information de Kétalgine la cite", "l'information professionnelle suisse de la méthadone la cite")
def g072(i):
    R(i, "vignette", "une botte plâtrée haute, de la cuisse aux orteils,", "un plâtre cruro-pédieux")
    R(i, "vignette", "Il vit en colocation avec deux camarades, travaille de nuit au fournil depuis la rentrée et n'a jamais été hospitalisé ; sa mère, prévenue par téléphone, arrive de Lausanne en train.", "Il n'a aucun antécédent et n'a rien mangé depuis midi.")
def g073(i):
    R(i, "vignette", "Marié, père de deux enfants adultes, il a repris l'atelier de son père et passe ses journées debout à poncer des poutres ; sa femme se plaint de ses déplacements nocturnes dans la maison.", "Il pèse 82 kg et prend du lisinopril pour une hypertension bien contrôlée.")
    i["correction"]["pourquoi_juste"] += " Posologie : carboxymaltose ferrique 1000 mg IV en une perfusion diluée dans du NaCl 0,9 % (dose unique maximale 20 mg/kg sans dépasser 1000 mg, selon l'information professionnelle suisse) ; prégabaline 75 mg le soir au départ (hors étiquette en Suisse), augmentée lentement selon la tolérance (150 à 450 mg/j), pendant la décroissance très progressive du pramipexole."
    R(i, "correction.conduite_suisse", "fer IV (carboxymaltose ferrique, autorisé", "fer IV (carboxymaltose ferrique 1000 mg en une perfusion, dose unique ≤ 20 mg/kg ; autorisé")
    R(i, "correction.conduite_suisse", "introduction d'un gabapentinoïde", "introduction d'un gabapentinoïde (prégabaline 75 mg le soir, hors étiquette, puis titration lente)")
    i["correction"]["sources"] += [SRC_FERINJECT, SRC_PGB]
def g074(i):
    R(i, "correction.pourquoi_juste", "l'information professionnelle suisse de Lyrica", "l'information professionnelle suisse de la prégabaline")
    R(i, "correction.pourquoi_pas.D", "l'information de Lyrica", "l'information professionnelle de la prégabaline")
def g075(i):
    R(i, "vignette", " Veuf depuis dix ans, il aimait les parties de cartes au foyer, recevait chaque dimanche sa fille, venue de Genève, et participait aux ateliers de menuiserie de l'établissement.", " La veille, la saturation a été mesurée à 95 % à l'air ambiant.")
    S(i, "options.D", "Retenir une mort non naturelle (accident, effet tardif de la chute) et l'annoncer au Ministère public via le 117")
    S(i, "correction.reponse", "D. Retenir une mort non naturelle (accident, effet tardif de la chute) et l'annoncer au Ministère public via le 117.")
    R(i, "correction.pourquoi_juste", "c'est une mort violente au sens médico-légal, par conséquence tardive d'un accident", "c'est une mort non naturelle au sens médico-légal (accidentelle, conséquence tardive de la chute)")
def g076(i): R(i, "correction.pourquoi_pas.B", "l'information d'Imigran", "l'information professionnelle suisse du sumatriptan")
def g077(i): S(i, "correction.plus_fausse", "Hémorragie intracérébrale : le CT montre du sang dans les citernes de la base, sans hématome parenchymateux ni déficit focal.")
def g078(i):
    R(i, "vignette", "Il vit avec son épouse dans une maison de village, cultive son potager chaque après-midi et conduit encore sa voiture ; c'est sa voisine, ancienne aide-soignante, qui l'a poussé à prendre rendez-vous.", "Il prend aussi de l'atorvastatine 20 mg depuis cinq ans.")
    S(i, "options.E", "Effet indésirable vasodilatateur de l'inhibiteur calcique prescrit pour l'hypertension")
    S(i, "correction.reponse", "E. Effet indésirable vasodilatateur de l'inhibiteur calcique prescrit pour l'hypertension.")
    S(i, "options.C", "Néphropathie glomérulaire avec fuite intermittente de protéines dans les urines")
V04 = {"GT9-062": g062, "GT9-063": g063, "GT9-065": g065, "GT9-069": g069, "GT9-070": g070, "GT9-071": g071, "GT9-072": g072,
       "GT9-073": g073, "GT9-074": g074, "GT9-075": g075, "GT9-076": g076, "GT9-077": g077, "GT9-078": g078}

# ---------- vague05 ----------
def g081(i):
    R(i, "correction.pourquoi_juste", " (Shingrix®)", "")
    R(i, "correction.conduite_suisse", "par Shingrix® en deux doses", "par le vaccin sous-unitaire adjuvanté en deux doses")
    for k in ("survol", "fenetre"): R(i, f"rappels.0.{k}", "Shingrix® dès 65 ans", "Vaccin sous-unitaire adjuvanté dès 65 ans")
V05 = {"GT9-081": g081}

# ---------- F/tour15/vague05 : noeud hors liste ----------
def ab(i): assert i["differentiels"]["noeud"] == "conduite"; i["differentiels"]["noeud"] = "abstention"
F15 = {"FT15-087": ab, "FT15-092": ab, "FT15-096": ab}

if __name__ == "__main__":
    for n, F in (("01", V01), ("02", V02), ("03", V03), ("04", V04), ("05", V05)):
        print(n, run(f"G/tour9/avant_corrections_20261208d_vague{n}_qcm.json", f"G/tour9/vague{n}_qcm.json", F))
    print("F15", run("F/tour15/avant_corrections_20261208d_vague05_qcm.json", "F/tour15/vague05_qcm.json", F15))
