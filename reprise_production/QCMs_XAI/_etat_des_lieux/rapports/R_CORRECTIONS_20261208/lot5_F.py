# Lot 5 (08.12.2026) : F/tour9 — C3–C8 (doses), M3 (10 réorientations), m3 (noeud), m4 (marques), puis M4 (lot5_rappels.py).
# Repart de F/tour9/avant_corrections_20261208f_qcm.json ; idempotent. Lancer depuis QCMs_XAI.
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot4_lib import R, S, run

REF = "[Référentiel interne de préparation EFMH, tranche F (constatations cliniques et paracliniques, PROFILES 2023) — F/tour9/_sources/referentiel/ — extrait : F/tour9/_sources/extraits/%s.txt]"
CFIST = "[CFIST/OFSP, Prophylaxie VIH post-exposition, recommandation du 07.11.2025 — « L'objectif est d'administrer la première dose dans les quatre heures » ; « au-delà de 48 heures, la PEP VIH devient superflue » ; « La durée recommandée de la PEP VIH est de 30 jours » ; premier choix « Dolutégravir 50 mg 1x/j, emtricitabine 200 mg/ténofovir disoproxil (fumarate) 245 mg 1x/j » ; « Recommandée en cas de viol » — https://www.bag.admin.ch/dam/fr/sd-web/vmvqeIX1sCun/Art.%2012b%20let.%20c_Prophylaxie%20VIH%20post-exposition_Recommandation%20de%20la%20CFIST%20du%2007.11.2025.pdf]"
ELLA = "[Information professionnelle de l'ulipristal acétate [ellaOne 30 mg], texte AIPS lu sur arzneimittelinfo.ch — « Comprimé pelliculé de 30 mg d'ulipristal acétate » ; « Le traitement consiste à prendre un comprimé par voie orale le plus tôt possible, et au plus tard 120 heures (5 jours) après un rapport sexuel non protégé » ; en cas de vomissement dans les 3 heures, reprendre un comprimé — https://arzneimittelinfo.ch/fr/ellaone-30-mg-comprime-pellicule-228619/information-professionnelle]"
LAVI = "[Loi fédérale sur l'aide aux victimes d'infractions (LAVI, RS 312.5) — soutien gratuit et confidentiel, indépendant du dépôt d'une plainte]"
CAH = "[Speiser PW et al., Congenital Adrenal Hyperplasia Due to Steroid 21-Hydroxylase Deficiency: An Endocrine Society Clinical Practice Guideline, J Clin Endocrinol Metab 2018;103:4043-88 (PMC6456929) — tableau 2, entretien chez l'enfant en croissance : hydrocortisone 10–15 mg/m²/j en 3 prises, fludrocortisone 0,05–0,2 mg/j en 1 ou 2 prises, chlorure de sodium 1–2 g/j (17–34 mEq/j) chez le nourrisson, réparti dans les repas ; tableau 4, dose de stress parentérale initiale d'hydrocortisone 25 mg chez le nourrisson, puis « one-quarter of the initial parenteral HC dose » toutes les 6 heures ; déconseille la dexaméthasone et les glucocorticoïdes puissants à longue durée d'action chez l'enfant en croissance]"
DEPNN = "[Dépistage néonatal suisse (Universitäts-Kinderspital Zürich) — 17-OH-progestérone]"
SVGO = "[Ferrari S et al., SVGO/ASCO, Recommandations 2020 pour le traitement de l'ostéoporose, Swiss Med Wkly 2020;150:w20352 — risque imminent : fracture vertébrale clinique ou de hanche de faible énergie de moins de 2 ans, « irrespective of their BMD level (since more than 50% of fragility fractures occur in subjects with BMD levels ≥−2.5 T-score) » ; « In patients at imminent / very high risk with a vertebral fracture, teriparatide for 18–24 months is recommended […] followed by an anti-resorptive » ; romosozumab pendant 1 an également en première ligne — https://doi.org/10.4414/smw.2020.20352]"
FORSTEO = "[Information professionnelle du tériparatide [Forsteo], texte AIPS lu sur arzneimittelinfo.ch — « La dose recommandée est de 20 microgrammes par jour, administrés au moyen d'une injection sous-cutanée journalière » ; « une durée de traitement maximale de 24 mois est recommandée » ; « Après la fin du traitement par le tériparatide, d'autres traitements contre l'ostéoporose peuvent être appliqués »]"
ISHAM = "[Agarwal R et al., ISHAM-ABPA working group, Revised clinical practice guidelines for allergic bronchopulmonary aspergillosis, Eur Respir J 2024;63:2400061 (PMC10991853) — « We recommend a low-to-moderate dose (0.5 mg·kg−1·day−1 for 2–4 weeks, tapered and completed over 4 months) of oral prednisolone […] or oral itraconazole […] for 4 months as the initial therapy » ; « We do not recommend using biological agents as first-line therapy for acute ABPA » ; réponse : « Symptomatic improvement by at least 50% […] after 8 weeks; and Major radiological improvement […] or decline in serum total IgE by at least 20% after 8 weeks » ; corticoïdes inhalés à forte dose seuls insuffisants]"
N2O = "[Paris A, Lake L, Joseph A et al., Nitrous oxide-induced subacute combined degeneration of the cord: diagnosis and treatment, Pract Neurol 2023;23:222-8 (PMC10313972) — « serum B12 concentrations are often within the reference range » ; acide méthylmalonique préféré à l'homocystéine ; traitement : « alternate daily intramuscular injections of 1 mg hydroxocobalamin without delay, continued for at least 2 weeks » et arrêt du protoxyde d'azote]"
KONAK = "[Information professionnelle de la phytoménadione [Konakion MM paediatric], mise à jour 01/2022, texte AIPS lu sur arzneimittelinfo.ch — prévention : « 2 mg par voie orale » ; traitement : « Dose initiale 1 mg par voie i.v.; doses ultérieures en fonction des besoins, selon le tableau clinique et les valeurs de la coagulation » ; « peut devoir être associé à un traitement d'efficacité plus immédiate, telle la transfusion de sang total ou de facteurs de coagulation »]"
SSP_VK = "[Société Suisse de Pédiatrie et Société Suisse de Néonatologie, Recommandations pour l'alimentation des nouveau-nés sains durant les premiers jours de vie, Paediatrica 2011;22(1) — « Une dose de 2 mg de Konakion MM par voie orale est recommandée à l'âge de 4 heures, de 4 jours et de 4 semaines »]"
BSH = "[Roper D et al., Laboratory diagnosis of G6PD deficiency. A British Society for Haematology Guideline, Br J Haematol 2020;189:24-38 — activité faussement normale pendant et après une hémolyse aiguë (réticulocytes riches en enzyme) ; nouveau dosage à distance, environ 3 mois après l'épisode]"
ONKOH = "[Onkopedia (DGHO/SGH-SSH), Hämolytische Anämien — démarche diagnostique]"
ESCMID = "[van Prehn J et al., European Society of Clinical Microbiology and Infectious Diseases: 2021 update on the treatment guidance document for Clostridioides difficile infection in adults, Clin Microbiol Infect 2021;27 Suppl 2:S1-S21 — premier épisode : fidaxomicine 200 mg deux fois par jour pendant 10 jours en premier choix, vancomycine orale 125 mg quatre fois par jour pendant 10 jours en alternative, métronidazole seulement si aucun des deux n'est disponible ; arrêter l'antibiotique déclencheur dès que possible ; pas de test de guérison]"
KDIGO22 = "[KDIGO 2022 Clinical Practice Guideline for Diabetes Management in CKD, Kidney Int 2022;102(5S):S1-S127 — iSGLT2 si DFGe ≥ 20 ml/min/1,73 m², poursuivi sous 20 jusqu'à la dialyse s'il est toléré ; baisse réversible du DFGe à l'introduction, qui ne justifie pas l'arrêt ; suspendre l'iSGLT2 lors d'un jeûne prolongé, d'une chirurgie ou d'une maladie aiguë grave ; finérénone (ARM non stéroïdien) associée à l'IEC ou à l'ARA2 à dose maximale si ACR ≥ 3 mg/mmol, DFGe ≥ 25 et kaliémie normale]"
IMWG = "[Rajkumar SV et al., International Myeloma Working Group updated criteria for the diagnosis of multiple myeloma, Lancet Oncol 2014;15:e538-48 — myélome : plasmocytes clonaux médullaires ≥ 10 % et au moins un événement définissant le myélome : CRAB (hypercalcémie > 0,25 mmol/l au-dessus de la normale ou > 2,75 mmol/l…) ou biomarqueur (plasmocytose ≥ 60 %, rapport chaîne impliquée/non impliquée ≥ 100 avec chaîne impliquée ≥ 100 mg/l, plus d'une lésion focale à l'IRM) ; scanner corps entier à faible dose, TEP-CT ou IRM pour l'atteinte osseuse]"
KDIGO24 = "[KDIGO 2024 Clinical Practice Guideline for CKD — évaluation de la protéinurie, RAC et RPC]"
MEDIX_B12 = "[mediX, guideline Anämie / Vitamin-B12-Mangel — « Vitarubin® 1 000 µg […] 1. Woche: Tag 1, 3 und 5 […] dann wöchentlich für einen Monat, anschliessend alle (1–)3 Monate »]".replace("Vitarubin®", "[Vitarubin]")
ONKOPV = "[Onkopedia (DGHO/SGH-SSH), Polycythaemia Vera (PV) — « niedrig dosierter Acetylsalizylsäure (ASS). Die übliche Dosis beträgt 100 mg/Tag » ; risque élevé (âge > 60 ans ou thrombose) : cytoréduction ; hématocrite < 45 % — https://www.onkopedia.com/de/onkopedia/guidelines/polycythaemia-vera-pv]"
BREVI = "[Information professionnelle de l'esmolol [Brevibloc], texte AIPS lu sur arzneimittelinfo.ch — « Als Sättigungsdosis gibt man 500 µg/kg/min über 1 Minute, gefolgt von einer Erhaltungsdosis von 50 – 100 µg/kg/min. Die Infusionsrate kann, wenn notwendig, stufenweise (25 – 50 µg/kg alle 5 Minuten) bis zu 300 µg/kg/min hochtitriert werden » — https://arzneimittelinfo.ch/brevibloc-219938/fachinformation]"
ESC24 = "[Mazzolai L et al., 2024 ESC Guidelines for the management of peripheral arterial and aortic diseases, Eur Heart J 2024;45:3538-700 — « Intravenous BBs (e.g. labetalol or esmolol) are recommended as first-line agents » ; « Titrate to heart rate ≤60 b.p.m. » ; vasodilatateur IV ensuite si la systolique reste ≥ 120 mmHg]"
TAMS = "[Information professionnelle de la tamsulosine [Tamsulosine T Spirig HC], texte AIPS lu sur arzneimittelinfo.ch — « 1 comprimé retard contient: 400 µg de chlorhydrate de tamsulosine » ; « Avaler 1 comprimé retard par jour » — https://arzneimittelinfo.ch/fr/tamsulosine-t-spirig-hc-227828/information-professionnelle]"

def opts_A(i, d):
    for k, t in d.items(): S(i, "options." + k, t)
def opts_K(i, lst):
    i["options"] = [{"lettre": l, "texte": t, "vrai": v} for l, (t, v) in zip("abcd", lst)]
    i["correct"] = ["+" if v else "-" for _, v in lst]
def setc(i, **kw): i["correction"].update(kw)
def setd(i, **kw):
    i["differentiels"].update(kw)
    if "cible" in kw and "cible_nom" not in kw: i["differentiels"]["cible_nom"] = kw["cible"]
def addsrc(i, *ss):
    for s in ss:
        if s not in i["correction"]["sources"]: i["correction"]["sources"].append(s)

# ---------------- C3, C4, C7, C8 : doses ----------------
def f033(i):
    setc(i, reponse="D — Vitamine B12 intramusculaire de recharge, puis entretien par injections ou forte dose orale : cyanocobalamine 1000 µg IM aux jours 1, 3 et 5, puis une fois par semaine pendant un mois, puis toutes les 1 à 3 mois, à vie après gastrectomie totale.")
    R(i, "correction.conduite_suisse", "comporte une substitution à vie en B12, le plus souvent parentérale,", "comporte une substitution à vie en B12, le plus souvent parentérale (mediX : 1000 µg IM aux jours 1, 3 et 5, puis chaque semaine pendant un mois, puis toutes les 1 à 3 mois),")
    addsrc(i, MEDIX_B12)
def f085(i):
    setc(i, reponse="D — Phlébotomies jusqu'à un hématocrite sous 45 %, acide acétylsalicylique 100 mg par jour et hydroxycarbamide : hématocrite visé sous 45 %, et l'âge au-delà de 60 ans impose la cytoréduction.")
    R(i, "correction.conduite_suisse", "En Suisse, la polyglobulie de Vaquez est suivie en hématologie ;", "En Suisse, la polyglobulie de Vaquez est suivie en hématologie ; acide acétylsalicylique 100 mg/j (Onkopedia) ;")
    addsrc(i, ONKOPV)
def f095(i):
    R(i, "correction.conduite_suisse", "En Suisse, la dissection de type A", "Esmolol IV : 500 µg/kg en 1 minute, puis 50 à 100 µg/kg/min, augmenté par paliers jusqu'à 300 µg/kg/min au plus (information professionnelle suisse) ; le labétalol IV est l'autre bêtabloquant cité par l'ESC. Fréquence visée ≤ 60/min, puis vasodilatateur IV si la systolique reste ≥ 120 mmHg. En Suisse, la dissection de type A")
    addsrc(i, BREVI, ESC24)
def f097(i):
    setc(i, reponse="B — Sondage urétral immédiat, alpha-bloquant (tamsulosine 400 µg une fois par jour) et essai de retrait de la sonde à 2-3 jours.")
    R(i, "correction.conduite_suisse", "En Suisse, une rétention aiguë d'urine se sonde aux urgences,", "En Suisse, une rétention aiguë d'urine se sonde aux urgences ; tamsulosine 400 µg une fois par jour (information professionnelle suisse) avant l'essai de retrait de la sonde, antihistaminique arrêté ;")
    addsrc(i, TAMS)

# ---------------- M3 + C5 + C6 : réorientations ----------------
def f092(i):
    S(i, "vignette", "Une femme de 27 ans se présente aux urgences de l'HFR, à Fribourg, trente heures après avoir été violée par un inconnu, avec pénétration vaginale sans préservatif. Elle est stable sur le plan circulatoire. Avec son accord, l'équipe de médecine légale a déjà fait le constat et les prélèvements ; elle a été informée de l'aide LAVI et ne sait pas encore si elle portera plainte. Elle n'utilise aucune contraception, ses dernières règles datent de douze jours et le test urinaire de grossesse est négatif. Les sérologies de départ (VIH, hépatites, syphilis) viennent d'être prélevées. À l'examen, la pression artérielle est à 118/72 mmHg ; elle est anxieuse mais cohérente.")
    S(i, "question", "Quelle prescription est la plus appropriée maintenant ?")
    opts_A(i, {"A": "Lévonorgestrel 1,5 mg en dose unique et PEP VIH de trois jours, prolongée seulement si l'agresseur est identifié",
               "B": "Ulipristal 30 mg en dose unique et PEP VIH (dolutégravir, ténofovir-emtricitabine) pendant 30 jours",
               "C": "Ulipristal 30 mg en dose unique ; PEP VIH seulement s'il est prouvé que l'agresseur est séropositif",
               "D": "Aucune contraception d'urgence, trop tardive après 24 heures ; PEP VIH pendant 30 jours",
               "E": "Ulipristal 30 mg et PEP VIH pendant 30 jours, commencée seulement au retour des sérologies de départ"})
    setc(i, reponse="B — Ulipristal 30 mg en dose unique et PEP VIH (dolutégravir 50 mg une fois par jour, ténofovir disoproxil 245 mg/emtricitabine 200 mg une fois par jour) pendant 30 jours, commencée tout de suite.",
         pourquoi_juste="À trente heures d'un viol avec pénétration vaginale, on se trouve encore dans les délais des deux prophylaxies. Contraception d'urgence : l'ulipristal 30 mg se prend en un comprimé le plus tôt possible, au plus tard 120 heures après le rapport (information professionnelle suisse). PEP VIH : la CFIST la recommande en cas de viol, idéalement dans les quatre heures et au plus tard à 48 heures ; premier choix dolutégravir 50 mg une fois par jour avec emtricitabine 200 mg/ténofovir disoproxil 245 mg une fois par jour, pendant 30 jours. Les sérologies de départ sont prélevées, mais leurs résultats ne doivent pas retarder la première dose.",
         pourquoi_pas={"A": "La PEP VIH dure 30 jours ; trois jours ne protègent pas, et le statut de l'agresseur est le plus souvent inconnu.",
                       "C": "La CFIST recommande la PEP en cas de viol sans attendre de connaître le statut de l'agresseur.",
                       "D": "L'ulipristal reste utilisable jusqu'à 120 heures après le rapport : à trente heures, la contraception d'urgence est indiquée.",
                       "E": "Attendre les sérologies de départ fait perdre un temps précieux ; la première dose se donne dès que possible, au plus tard à 48 heures."},
         mecanisme="L'ulipristal, modulateur des récepteurs de la progestérone, retarde ou bloque l'ovulation. La PEP associe trois antirétroviraux qui empêchent l'infection de s'établir si elle est commencée tôt.",
         piege="Confondre la durée de la PEP (30 jours selon la CFIST 2025) avec un traitement de quelques jours, ou la subordonner au statut de l'agresseur.",
         conduite_suisse="En Suisse : PEP selon la recommandation CFIST du 07.11.2025 (premier choix dolutégravir avec ténofovir disoproxil/emtricitabine, 30 jours), contrôle clinique et sérologique selon ce document ; contraception d'urgence ; soutien LAVI gratuit, indépendant du dépôt d'une plainte.",
         sources=[CFIST, ELLA, LAVI, REF % "FT9-092"],
         plus_fausse="C — Subordonner la PEP au statut de l'agresseur, presque toujours inconnu, priverait la patiente d'une prophylaxie recommandée en cas de viol.",
         lecture_examen="Viol à H30, constat fait : ulipristal 30 mg et PEP VIH de 30 jours, commencée sans attendre les sérologies.")
    setd(i, cible="prophylaxies après un viol : contraception d'urgence et PEP VIH", discrimines=["PEP de trois jours", "PEP conditionnée au statut de l'agresseur", "contraception d'urgence jugée trop tardive"],
         aspect="délais et posologies des prophylaxies", noeud="traitement", facteur_discriminant="Ulipristal jusqu'à 120 heures ; PEP VIH dans les 48 heures, pendant 30 jours.")
    i["redaction"].update(red_flag="Viol avec pénétration non protégée datant de trente heures.", erreur_grave="Ne pas débuter la PEP ou la limiter à quelques jours.")
    i["classe_options"] = "traitement"
    i["rappels"] = [
        {"terme": "Délais de la PEP VIH", "survol": "Première dose idéalement dans les quatre heures ; au-delà de 48 heures, la PEP devient superflue.", "fenetre": "La CFIST vise une première dose dans les quatre heures suivant l'exposition ; au-delà de 48 heures, la PEP VIH devient superflue. Elle est recommandée en cas de viol.", "sources": ["CFIST 2025"]},
        {"terme": "Ulipristal et vomissements", "survol": "Un comprimé de 30 mg au plus tard 120 heures après le rapport ; reprendre un comprimé si vomissement dans les 3 heures.", "fenetre": "L'information professionnelle de l'ulipristal prévoit un comprimé de 30 mg le plus tôt possible, au plus tard 120 heures après le rapport non protégé, et un nouveau comprimé en cas de vomissement dans les trois heures.", "sources": ["AIPS ulipristal"]}]

def f089(i):
    S(i, "vignette", "À l'Hôpital du Valais, à Sion, une nouveau-née a présenté au sixième jour, avec des organes génitaux atypiques (clitoris hypertrophié, grandes lèvres en partie soudées), une crise de perte de sel : sodium 124 mmol/l, potassium 6,4 mmol/l, glycémie 2,4 mmol/l. Après les prélèvements, elle a reçu du NaCl 0,9 %, du glucose et de l'hydrocortisone IV, 25 mg puis le quart de cette dose toutes les 6 heures. La 17-OH-progestérone est très élevée et le caryotype est 46,XX ; l'échographie montre un utérus. Au douzième jour, à l'examen, elle est tonique et tète bien ; la natrémie et la kaliémie sont normales ; elle pèse 3,2 kg pour une surface corporelle de 0,21 m². La sortie est prévue.")
    S(i, "question", "Quel traitement d'entretien est le plus approprié pour sa sortie ?")
    opts_A(i, {"A": "Dexaméthasone orale une fois par jour, plus puissante et plus simple à donner à cet âge",
               "B": "Hydrocortisone orale 10 à 15 mg/m²/j en trois prises, sans minéralocorticoïde ni sel",
               "C": "Fludrocortisone 0,1 mg/j et chlorure de sodium, sans glucocorticoïde d'entretien",
               "D": "Hydrocortisone orale 30 mg/m²/j en trois prises, fludrocortisone et chlorure de sodium oral",
               "E": "Hydrocortisone orale 10 à 15 mg/m²/j en trois prises, fludrocortisone et chlorure de sodium"})
    setc(i, reponse="E — Hydrocortisone orale 10 à 15 mg/m²/j en trois prises, fludrocortisone 0,05 à 0,2 mg/j et chlorure de sodium 1 à 2 g/j réparti dans les repas.",
         pourquoi_juste="Hyperplasie congénitale des surrénales par déficit en 21-hydroxylase, forme avec perte de sel. Chez l'enfant en croissance, l'Endocrine Society recommande l'hydrocortisone, 10 à 15 mg/m²/j en trois prises, la fludrocortisone, 0,05 à 0,2 mg/j, et chez le nourrisson un supplément de chlorure de sodium de 1 à 2 g/j (17 à 34 mEq/j), réparti dans les repas. Pour 0,21 m², cela donne environ 2 à 3 mg d'hydrocortisone par jour. Les parents apprennent les doses de stress à donner en cas de maladie.",
         pourquoi_pas={"A": "L'Endocrine Society déconseille la dexaméthasone et les glucocorticoïdes puissants à longue durée d'action chez l'enfant en croissance (freinage statural).",
                       "B": "Dans la forme avec perte de sel, l'hydrocortisone seule ne suffit pas : il faut la fludrocortisone et, chez le nourrisson, du sel.",
                       "C": "Le déficit en cortisol persiste : sans glucocorticoïde, la crise surrénalienne et l'hyperandrogénie reprennent.",
                       "D": "30 mg/m²/j dépasse largement la dose d'entretien ; une surdose de glucocorticoïdes freine la croissance."},
         mecanisme="Le déficit en 21-hydroxylase bloque la synthèse du cortisol et de l'aldostérone ; l'ACTH stimule les surrénales et les précurseurs sont déviés vers les androgènes, d'où la virilisation et la perte de sel.",
         piege="Calquer l'entretien sur les doses de crise, ou oublier le minéralocorticoïde et le sel chez le nourrisson.",
         conduite_suisse="En Suisse, le dépistage néonatal (laboratoire de l'Hôpital pédiatrique universitaire de Zurich) inclut la 17-OH-progestérone ; le suivi relève de l'endocrinologie pédiatrique, avec carte d'urgence et consignes de doses de stress remises aux parents.",
         sources=[CAH, DEPNN, REF % "FT9-089"],
         plus_fausse="C — Sans glucocorticoïde d'entretien, le déficit en cortisol expose à une nouvelle crise surrénalienne.",
         lecture_examen="Hyperplasie congénitale des surrénales avec perte de sel stabilisée : hydrocortisone 10–15 mg/m²/j en trois prises, fludrocortisone et sel.")
    setd(i, cible="hyperplasie congénitale des surrénales avec perte de sel : traitement d'entretien du nourrisson", discrimines=["dexaméthasone chez l'enfant en croissance", "hydrocortisone sans minéralocorticoïde", "dose d'entretien excessive"],
         aspect="posologie d'entretien à la sortie", noeud="traitement", facteur_discriminant="Hydrocortisone 10–15 mg/m²/j en trois prises, fludrocortisone 0,05–0,2 mg/j, NaCl 1–2 g/j chez le nourrisson.")
    i["redaction"].update(red_flag="Forme avec perte de sel chez une nourrissonne.", erreur_grave="Rentrer à domicile sans minéralocorticoïde ni consignes de doses de stress.")
    i["classe_options"] = "traitement"
    i["rappels"] = [
        {"terme": "Dose de stress chez le nourrisson", "survol": "Hydrocortisone parentérale 25 mg au départ, puis le quart de cette dose toutes les 6 heures.", "fenetre": "L'Endocrine Society propose chez le nourrisson et le jeune enfant une dose de stress initiale de 25 mg d'hydrocortisone par voie parentérale, puis le quart de cette dose toutes les 6 heures.", "sources": ["Endocrine Society 2018, tableau 4"]},
        {"terme": "Surdosage en glucocorticoïdes", "survol": "Au-delà de 20 mg/m²/j chez le nourrisson, la taille finale diminue.", "fenetre": "L'Endocrine Society rappelle qu'une hydrocortisone supérieure à 20 mg/m²/j chez le nourrisson réduit la taille ; on vise la plus petite dose qui contrôle les androgènes.", "sources": ["Endocrine Society 2018"]}]

def f015(i):
    S(i, "vignette", "Une femme de 68 ans, ménopausée à 50 ans, consulte son médecin de famille à Nyon. Il y a trois mois, en soulevant une caisse de pommes, elle a ressenti une douleur dorsale brutale : la radiographie a montré un tassement récent de L1, sans traumatisme notable. À l'absorptiométrie biphotonique, le T-score le plus bas est à -1,8, au col fémoral. À l'examen, elle a perdu 2 cm de taille et la palpation de L1 reste sensible. La calcémie, la créatinine, la PTH, l'électrophorèse des protéines et la 25-OH-vitamine D (62 nmol/l) sont normales. Elle ne prend aucun traitement osseux.")
    S(i, "question", "Quelle prise en charge osseuse est la plus appropriée maintenant ?")
    opts_A(i, {"A": "Pas de traitement spécifique, la densitométrie ne montrant qu'une masse osseuse basse",
               "B": "Tériparatide 20 µg/j sous-cutané pendant 18 à 24 mois, puis un traitement antirésorbeur",
               "C": "Calcium et vitamine D seuls, avec une nouvelle densitométrie dans deux ans",
               "D": "Calcul du FRAX suisse d'abord, et traitement seulement si le seuil d'intervention est franchi",
               "E": "Tériparatide 20 µg/j sous-cutané pendant 24 mois, sans traitement antirésorbeur ensuite"})
    setc(i, reponse="B — Tériparatide 20 µg/j sous-cutané pendant 18 à 24 mois, puis un traitement antirésorbeur : la fracture vertébrale clinique récente signe un risque imminent, quel que soit le T-score.",
         pourquoi_juste="Une fracture vertébrale clinique de faible énergie de moins de deux ans définit, selon la SVGO 2020, un risque fracturaire imminent, quel que soit le T-score : plus de la moitié des fractures de fragilité surviennent avec un T-score supérieur à -2,5. Chez ces patientes, la SVGO recommande le tériparatide pendant 18 à 24 mois, suivi d'un antirésorbeur (le romosozumab pendant un an est l'autre option de première ligne). Dose : 20 µg par jour en injection sous-cutanée, durée maximale 24 mois (information professionnelle suisse).",
         pourquoi_pas={"A": "Le T-score ne compte plus : la fracture vertébrale de fragilité suffit à poser l'indication.",
                       "C": "Calcium et vitamine D accompagnent le traitement, mais ne réduisent pas assez le risque après une fracture vertébrale.",
                       "D": "Le FRAX sert à décider en l'absence de fracture récente ; ici, le risque imminent impose de traiter sans attendre de seuil.",
                       "E": "Sans antirésorbeur après le tériparatide, le gain de densité se perd ; la SVGO prévoit ce relais."},
         mecanisme="Le tériparatide, administré une fois par jour, stimule davantage les ostéoblastes que les ostéoclastes et augmente la masse osseuse ; un antirésorbeur conserve ensuite ce gain.",
         piege="Se fier au T-score de -1,8 et à l'étiquette « ostéopénie » alors qu'une fracture vertébrale de fragilité vient de survenir.",
         conduite_suisse="En Suisse, la SVGO 2020 guide le choix ; avant de prescrire le tériparatide ou le romosozumab, vérifier la limitation de la liste des spécialités (remboursement soumis à conditions) ; calcium, vitamine D, prévention des chutes et activité physique dans tous les cas.",
         sources=[SVGO, FORSTEO, REF % "FT9-015"],
         plus_fausse="A — Renoncer à traiter après une fracture vertébrale de fragilité expose à une cascade de nouvelles fractures.",
         lecture_examen="Fracture vertébrale de fragilité récente et T-score -1,8 : risque imminent ; ostéoanabolique (tériparatide) puis antirésorbeur.")
    setd(i, cible="risque fracturaire imminent après une fracture vertébrale de fragilité, malgré un T-score > -2,5", discrimines=["abstention sur T-score d'ostéopénie", "attente du FRAX", "arrêt sans relais antirésorbeur"],
         aspect="traitement après fracture vertébrale récente", noeud="traitement", facteur_discriminant="Fracture vertébrale clinique < 2 ans : risque imminent quel que soit le T-score ; tériparatide 18–24 mois puis antirésorbeur.")
    i["redaction"].update(red_flag="Tassement vertébral récent sur un effort banal.", erreur_grave="Ne pas traiter parce que le T-score n'atteint pas -2,5.")
    i["classe_options"] = "traitement"
    i["rappels"] = [
        {"terme": "Risque imminent selon la SVGO", "survol": "Fracture vertébrale clinique ou de hanche de faible énergie survenue depuis moins de deux ans.", "fenetre": "La SVGO 2020 classe à risque imminent les patients avec une fracture vertébrale clinique ou de la hanche de faible énergie de moins de deux ans, indépendamment de la densité osseuse.", "sources": ["SVGO 2020"]},
        {"terme": "Durée maximale du tériparatide", "survol": "24 mois au plus, sans répétition du cycle.", "fenetre": "L'information professionnelle suisse limite le tériparatide à 24 mois et précise que ce traitement de 24 mois ne doit pas être répété.", "sources": ["AIPS tériparatide"]}]

def f001(i):
    R(i, "vignette", "et des IgE spécifiques contre Aspergillus fumigatus positives.", "et des IgE spécifiques contre Aspergillus fumigatus positives. Le scanner thoracique montre des bronchiectasies centrales : le diagnostic d'aspergillose bronchopulmonaire allergique est retenu, et un traitement doit être décidé.")
    S(i, "question", "Quels énoncés sur le traitement et le suivi de cette aspergillose sont exacts ?")
    opts_K(i, [("La prednisolone orale à dose modérée (0,5 mg/kg/j pendant 2 à 4 semaines, diminuée sur 4 mois) est un traitement initial recommandé.", True),
               ("Une amélioration clinique d'au moins 50 % à 8 semaines, avec une baisse de l'IgE totale d'au moins 20 %, signe une réponse.", True),
               ("Les corticoïdes inhalés à forte dose suffisent seuls à traiter cette poussée aiguë de la maladie.", False),
               ("Un anticorps monoclonal (biothérapie) est recommandé en première ligne de cette poussée aiguë.", False)])
    setc(i, reponse="a et b vraies ; c et d fausses (+ + - -) : prednisolone 0,5 mg/kg/j puis décroissance sur 4 mois (ou itraconazole 4 mois) ; réponse jugée à 8 semaines sur la clinique et l'IgE totale ; ni corticoïdes inhalés seuls ni biothérapie en première ligne.",
         pourquoi_juste="Selon l'ISHAM 2024, le traitement initial d'une ABPA aiguë est la prednisolone orale à dose faible à modérée, 0,5 mg/kg/j pendant 2 à 4 semaines puis diminuée et arrêtée en 4 mois, ou l'itraconazole oral pendant 4 mois. La réponse s'évalue à 8 semaines : amélioration des symptômes d'au moins 50 %, avec nette amélioration radiologique ou baisse de l'IgE totale d'au moins 20 %. Les corticoïdes inhalés seuls sont insuffisants, et les biothérapies ne sont pas recommandées en première ligne.",
         pourquoi_pas={"a": "Juste : c'est le schéma de prednisolone recommandé par l'ISHAM 2024 ; l'itraconazole 4 mois est l'alternative.",
                       "b": "Juste : ce sont les critères de réponse de l'ISHAM 2024 à 8 semaines.",
                       "c": "Faux : les corticoïdes inhalés, même à forte dose, ne suffisent pas à traiter une poussée aiguë d'ABPA.",
                       "d": "Faux : l'ISHAM 2024 ne recommande pas les biothérapies en première ligne de l'ABPA aiguë."},
         mecanisme="Les glucocorticoïdes systémiques freinent la réaction d'hypersensibilité à Aspergillus ; l'itraconazole réduit la charge fongique qui l'entretient.",
         piege="Se contenter d'augmenter le traitement inhalé de l'asthme, ou juger la réponse sur la seule éosinophilie.",
         conduite_suisse="En Suisse, le traitement est conduit avec un pneumologue ; si l'itraconazole est choisi, la dose usuelle est de 400 mg/j en deux prises, sous contrôle des taux résiduels (ISHAM 2024).",
         plus_fausse="d — Proposer d'emblée une biothérapie expose à un coût élevé sans bénéfice démontré en première ligne.",
         lecture_examen="ABPA aiguë : prednisolone 0,5 mg/kg/j décroissante sur 4 mois ou itraconazole ; réponse à 8 semaines sur la clinique et l'IgE totale.")
    addsrc(i, ISHAM)
    i["correction"]["sources"] = [s for s in i["correction"]["sources"] if not s.startswith("[ISHAM-ABPA working group")]
    setd(i, cible="aspergillose bronchopulmonaire allergique : traitement initial et critères de réponse", discrimines=["corticoïdes inhalés seuls", "biothérapie en première ligne", "suivi par la seule éosinophilie"],
         aspect="traitement et suivi", noeud="traitement", facteur_discriminant="Prednisolone 0,5 mg/kg/j 2 à 4 semaines, arrêt en 4 mois ; réponse à 8 semaines : clinique ≥ 50 % et IgE totale -20 %.")
    i["redaction"].update(red_flag="Asthme qui s'aggrave avec IgE très élevées et bronchiectasies centrales.", erreur_grave="Laisser évoluer une ABPA non traitée vers des bronchiectasies et une fibrose.")
    i["rappels"] = [
        {"terme": "Itraconazole et dosage résiduel", "survol": "400 mg/j en deux prises, taux résiduel visé ≥ 0,5 mg/l.", "fenetre": "Dans l'ABPA, l'ISHAM 2024 propose l'itraconazole 400 mg/j en deux prises, avec un dosage du taux résiduel (≥ 0,5 mg/l) pour vérifier l'exposition.", "sources": ["ISHAM 2024"]},
        {"terme": "Surveillance de l'IgE totale", "survol": "Tous les 3 à 6 mois ; une hausse nette annonce une exacerbation.", "fenetre": "Après la phase initiale, l'ISHAM 2024 conseille de suivre l'IgE totale tous les 3 à 6 mois ; une remontée nette fait rechercher une exacerbation.", "sources": ["ISHAM 2024"]}]

def f035(i):
    S(i, "vignette", "Un homme de 23 ans consulte au cabinet à Bienne pour des troubles de la marche apparus en trois semaines et une sensation de marcher sur du coton. Depuis six mois, il inhale presque chaque soir le contenu de plusieurs dizaines de cartouches de protoxyde d'azote. À l'examen, la sensibilité vibratoire est abolie aux membres inférieurs, le signe de Romberg est positif et le signe de Babinski est présent des deux côtés. L'hémoglobine est à 128 g/l, le VGM à 102 fl ; le frottis est celui de l'image jointe. La vitamine B12 sérique est à 260 pmol/l (norme du laboratoire), l'acide méthylmalonique et l'homocystéine sont élevés ; l'IRM médullaire montre un hypersignal des cordons postérieurs cervicaux.")
    S(i, "question", "Quelle prise en charge est la plus appropriée ?")
    opts_A(i, {"A": "Arrêt du protoxyde d'azote seul, la vitamine B12 sérique étant dans les normes",
               "B": "Arrêt du protoxyde d'azote et hydroxocobalamine IM 1 mg un jour sur deux pendant au moins 2 semaines",
               "C": "Acide folique oral 5 mg par jour seul, en attendant un nouveau contrôle de la vitamine B12 sérique",
               "D": "Bolus de méthylprednisolone IV pour une myélite inflammatoire, après une ponction lombaire préalable",
               "E": "Arrêt du protoxyde d'azote et vitamine B12 orale 50 µg par jour pendant un mois, puis contrôle"})
    c = i["correction"]
    setc(i, reponse="B — Arrêt du protoxyde d'azote et hydroxocobalamine IM 1 mg un jour sur deux pendant au moins 2 semaines, sans attendre.",
         pourquoi_juste="Sclérose combinée de la moelle due au protoxyde d'azote : ce gaz oxyde le cobalt de la cobalamine et l'inactive, d'où une carence fonctionnelle alors que la B12 sérique est souvent normale ; l'acide méthylmalonique élevé (préféré à l'homocystéine) et l'hypersignal des cordons postérieurs confirment le tableau. Paris et al. (Pract Neurol 2023) recommandent l'arrêt du protoxyde d'azote et des injections IM de 1 mg d'hydroxocobalamine un jour sur deux, sans délai, pendant au moins deux semaines.",
         pourquoi_pas={"A": "La B12 sérique est souvent normale dans cette intoxication : l'arrêt seul laisse persister la carence fonctionnelle et le déficit neurologique.",
                       "C": "L'acide folique seul n'agit pas sur l'atteinte neurologique et peut masquer l'anémie pendant que la myélopathie progresse.",
                       "D": "L'IRM et le contexte orientent vers une carence fonctionnelle en B12, non vers une myélite inflammatoire.",
                       "E": "Une faible dose orale ne suffit pas devant une atteinte médullaire : la voie IM rapide est recommandée."},
         mecanisme="Le protoxyde d'azote oxyde l'ion cobalt de la méthylcobalamine, ce qui bloque la méthionine synthase ; la synthèse de myéline des cordons postérieurs et latéraux est altérée.",
         piege="Écarter la carence parce que la vitamine B12 sérique est normale.",
         conduite_suisse="En Suisse, la consommation récréative de protoxyde d'azote augmente chez les jeunes adultes ; traitement par hydroxocobalamine IM, avis neurologique et accompagnement addictologique pour l'arrêt.",
         sources=[N2O, c["sources"][1], REF % "FT9-035"],
         plus_fausse="A — Se fier à la B12 sérique normale laisse évoluer une myélopathie qui peut devenir définitive.",
         lecture_examen="Protoxyde d'azote, ataxie proprioceptive, B12 normale mais acide méthylmalonique élevé : hydroxocobalamine IM sans attendre.")
    setd(i, cible="sclérose combinée de la moelle par protoxyde d'azote, vitamine B12 sérique normale", discrimines=["arrêt du gaz sans substitution", "acide folique seul", "myélite inflammatoire"],
         aspect="traitement d'une carence fonctionnelle en B12", noeud="traitement", facteur_discriminant="B12 sérique souvent normale ; acide méthylmalonique élevé ; hydroxocobalamine 1 mg IM un jour sur deux ≥ 2 semaines.")
    i["redaction"].update(red_flag="Ataxie proprioceptive et signe de Babinski chez un jeune consommateur de protoxyde d'azote.", erreur_grave="Ne pas substituer parce que la B12 sérique est normale.")
    i["classe_options"] = "traitement"
    i["rappels"] = [
        {"terme": "Acide méthylmalonique", "survol": "Marqueur fonctionnel de la carence en B12, préféré à l'homocystéine dans l'intoxication au protoxyde d'azote.", "fenetre": "Dans l'intoxication au protoxyde d'azote, Paris et al. préfèrent l'acide méthylmalonique à l'homocystéine pour objectiver la carence fonctionnelle en B12.", "sources": ["Paris 2023"]},
        {"terme": "IRM des cordons postérieurs", "survol": "Hypersignal T2 des cordons postérieurs, surtout cervicaux, en « V inversé » sur les coupes axiales.", "fenetre": "La sclérose combinée de la moelle se traduit à l'IRM par un hypersignal T2 des cordons postérieurs, le plus souvent cervical, en forme de « V inversé » sur les coupes axiales.", "sources": ["Paris 2023"]}]

def f045(i):
    S(i, "vignette", "Un garçon de 6 semaines est amené aux urgences pédiatriques de l'Hôpital du Valais, à Sion, pour des vomissements, une somnolence inhabituelle et un saignement prolongé au point d'une prise de sang. Né à domicile à terme, il est nourri exclusivement au sein ; les parents ont refusé les doses de vitamine K proposées. À l'examen, la fontanelle est bombée et il est hypotonique. L'INR est à 6,2, le temps de céphaline activée est allongé, les plaquettes sont à 410 G/l et le fibrinogène est normal. Le scanner cérébral montre un hématome sous-dural.")
    S(i, "question", "Quel traitement faut-il administrer en premier ?")
    opts_A(i, {"A": "Vitamine K orale 2 mg, puis nouvelle dose à quatre semaines selon le schéma de prévention",
               "B": "Plasma frais congelé seul, la vitamine K agissant trop lentement pour être utile ici",
               "C": "Transfusion de plaquettes et cryoprécipité pour une coagulopathie de consommation",
               "D": "Vitamine K 1 mg IV, associée à un concentré de facteurs ou à du plasma vu l'hémorragie",
               "E": "Vitamine K 1 mg IM, puis contrôle de l'INR dans 24 heures avant toute autre mesure"})
    setc(i, reponse="D — Vitamine K 1 mg IV, associée à un concentré de facteurs ou à du plasma, vu l'hémorragie intracrânienne.",
         pourquoi_juste="Maladie hémorragique tardive du nouveau-né par carence en vitamine K : allaitement exclusif (lait pauvre en vitamine K) et prophylaxie refusée. L'INR très allongé avec plaquettes et fibrinogène normaux traduit un déficit des facteurs vitamine K-dépendants. L'information professionnelle suisse prévoit en traitement une dose initiale de 1 mg IV, à compléter selon la clinique et la coagulation, et précise qu'un traitement d'action plus immédiate (sang total ou facteurs de coagulation) peut devoir y être associé : c'est le cas devant un hématome sous-dural.",
         pourquoi_pas={"A": "La dose orale de prévention n'est pas un traitement : elle agit trop lentement devant une hémorragie intracrânienne.",
                       "B": "Le plasma corrige vite, mais sans vitamine K le déficit se reconstitue ; les deux sont associés.",
                       "C": "Plaquettes et fibrinogène normaux : il n'y a pas de coagulopathie de consommation.",
                       "E": "La voie IM est à éviter chez un nourrisson qui saigne, et attendre 24 heures est trop long devant un hématome sous-dural."},
         mecanisme="La vitamine K permet la gamma-carboxylation hépatique des facteurs II, VII, IX et X ; le lait maternel en contient peu et la flore intestinale du nourrisson en produit peu.",
         piege="Donner la dose orale de prévention à un nourrisson qui saigne, ou attendre l'INR de contrôle.",
         conduite_suisse="En Suisse, la prévention recommandée est de 2 mg de vitamine K par voie orale à 4 heures, 4 jours et 4 semaines ; en cas de refus, les parents doivent être informés du risque d'hémorragie tardive. Le traitement d'une hémorragie se fait en milieu pédiatrique hospitalier avec l'hématologie.",
         sources=[KONAK, SSP_VK, REF % "FT9-045"],
         plus_fausse="A — Une dose orale de prévention laisserait progresser l'hématome sous-dural.",
         lecture_examen="Nourrisson allaité sans prophylaxie, INR allongé, hématome sous-dural : vitamine K 1 mg IV et facteurs de coagulation.")
    setd(i, cible="maladie hémorragique tardive du nouveau-né par carence en vitamine K", discrimines=["dose orale de prévention", "coagulopathie de consommation", "plasma sans vitamine K"],
         aspect="traitement d'une hémorragie par carence en vitamine K", noeud="urgence", facteur_discriminant="Allaitement exclusif sans prophylaxie ; INR allongé, plaquettes et fibrinogène normaux ; vitamine K 1 mg IV et facteurs.")
    i["redaction"].update(red_flag="Fontanelle bombée et saignement chez un nourrisson allaité sans vitamine K.", erreur_grave="Retarder la correction de la coagulation devant un hématome sous-dural.")
    i["setting"] = "urgences"
    i["rappels"] = [
        {"terme": "Schéma suisse « 4-4-4 »", "survol": "Vitamine K 2 mg par voie orale à 4 heures, 4 jours et 4 semaines de vie.", "fenetre": "La Société Suisse de Pédiatrie recommande 2 mg de vitamine K par voie orale à l'âge de 4 heures, de 4 jours et de 4 semaines.", "sources": ["SSP 2011"]},
        {"terme": "Prophylaxie parentérale", "survol": "Si la voie orale n'est pas possible : 1 mg IM ou IV à la naissance.", "fenetre": "Selon l'information professionnelle suisse, un nouveau-né qui ne peut recevoir la vitamine K par voie orale reçoit 1 mg IM ou IV à la naissance ou peu après.", "sources": ["AIPS phytoménadione"]}]

def f078(i):
    S(i, "vignette", "Une femme de 41 ans revient en consultation à l'Hôpital de Rennaz dix jours après une hospitalisation pour une hémolyse intravasculaire aiguë (urines porto, haptoglobine effondrée, LDH très élevée) survenue sous primaquine, prescrite au retour d'un voyage pour un paludisme à Plasmodium vivax. Le Coombs direct était négatif et le frottis montrait des hématies « mordues ». L'activité de la G6PD, mesurée au troisième jour de l'hémolyse, alors que les réticulocytes étaient à 240 G/l, était dans les normes. Aujourd'hui, l'hémoglobine remonte à 104 g/l et les réticulocytes restent élevés.")
    S(i, "question", "Comment interpréter ce dosage de G6PD, et quelle est la suite la plus appropriée à présent ?")
    opts_A(i, {"A": "Déficit exclu : rechercher une autre cause par cytométrie en flux des CD55 et CD59",
               "B": "Résultat faussement rassurant : nouveau dosage environ trois mois après l'hémolyse",
               "C": "Déficit exclu : la primaquine pourra être reprise à pleine dose pour terminer la cure",
               "D": "Résultat fiable : électrophorèse de l'hémoglobine en première intention",
               "E": "Résultat douteux : nouveau dosage la semaine prochaine, pendant la réticulocytose"})
    setc(i, reponse="B — Résultat faussement rassurant : les réticulocytes, riches en G6PD, faussent le dosage ; nouveau dosage environ trois mois après l'hémolyse.",
         pourquoi_juste="Hémolyse aiguë sous primaquine, Coombs négatif, hématies mordues : tableau typique d'un déficit en G6PD. Pendant et juste après la crise, les hématies les plus déficitaires ont été détruites et les réticulocytes, riches en enzyme, élèvent l'activité mesurée : un résultat normal ne l'exclut pas. Le British Society for Haematology recommande de répéter le dosage à distance, environ trois mois après l'épisode.",
         pourquoi_pas={"A": "Le contexte (primaquine, Coombs négatif, hématies mordues) oriente vers un déficit en G6PD, pas vers une HPN.",
                       "C": "Reprendre la primaquine sur un dosage faussé exposerait à une nouvelle hémolyse grave.",
                       "D": "Le dosage n'est pas fiable pendant la réticulocytose ; l'électrophorèse ne répond pas à la question.",
                       "E": "Tant que la réticulocytose persiste, le dosage reste faussement élevé."},
         mecanisme="La primaquine produit un stress oxydant ; sans G6PD, les hématies ne régénèrent pas le glutathion réduit, l'hémoglobine précipite (corps de Heinz) et les hématies sont détruites.",
         piege="Conclure qu'il n'y a pas de déficit en G6PD sur un dosage fait pendant l'hémolyse.",
         conduite_suisse="En Suisse, avant toute primaquine ou tafénoquine, l'activité de la G6PD est dosée ; après une hémolyse, la cure antirechute est discutée avec l'infectiologie et le dosage est répété à distance.",
         sources=[BSH, ONKOH, REF % "FT9-078"],
         plus_fausse="C — Reprendre la primaquine sur un dosage faussement normal exposerait à une nouvelle hémolyse.",
         lecture_examen="Hémolyse sous primaquine, Coombs négatif, G6PD normale pendant la crise : résultat faussement rassurant, dosage à refaire vers trois mois.")
    setd(i, cible="déficit en G6PD masqué par la réticulocytose après une hémolyse", discrimines=["déficit exclu à tort", "HPN", "hémoglobinopathie"],
         aspect="interprétation d'un dosage enzymatique", noeud="examen", facteur_discriminant="Dosage normal pendant l'hémolyse : faux négatif ; répéter environ trois mois après.")
    i["redaction"].update(red_flag="Hémolyse intravasculaire sous primaquine.", erreur_grave="Reprendre la primaquine sur un dosage faussement normal.")
    i["setting"] = "hopital"; i["classe_options"] = "examen"
    i["rappels"] = [
        {"terme": "Hématies mordues", "survol": "Hématies « mordues » (bite cells) et corps de Heinz : hémolyse oxydative.", "fenetre": "Sur le frottis, les hématies « mordues » et, à la coloration supravitale, les corps de Heinz signent une hémolyse oxydative, typique du déficit en G6PD.", "sources": ["BSH 2020"]},
        {"terme": "Dosage avant primaquine", "survol": "Activité de la G6PD à vérifier avant de prescrire primaquine ou tafénoquine.", "fenetre": "Avant une 8-aminoquinoléine (primaquine, tafénoquine), l'activité de la G6PD doit être connue, car ces molécules déclenchent une hémolyse chez les déficitaires.", "sources": ["BSH 2020"]}]

def f004(i):
    S(i, "vignette", "Une femme de 72 ans est hospitalisée dans le service de médecine de l'Hôpital neuchâtelois, à La Chaux-de-Fonds, pour une pneumonie traitée depuis six jours par amoxicilline et acide clavulanique ; elle va mieux sur le plan respiratoire. Depuis deux jours, elle a cinq selles liquides par jour et des crampes abdominales. À l'examen, la température est à 37,9 °C et l'abdomen est sensible, sans défense. Les leucocytes sont à 13,2 G/l, la créatinine est stable à 88 µmol/l. La recherche de Clostridioides difficile est positive (antigène GDH et toxines A/B). C'est le premier épisode.")
    S(i, "question", "Quels énoncés sur le traitement de cet épisode sont exacts ?")
    opts_K(i, [("La fidaxomicine orale, 200 mg deux fois par jour pendant 10 jours, est un traitement de premier choix.", True),
               ("Le métronidazole oral reste le premier choix pour un premier épisode non sévère comme celui-ci.", False),
               ("La vancomycine intraveineuse est aussi efficace que la vancomycine orale sur cette colite.", False),
               ("L'amoxicilline-clavulanate doit être arrêté dès que possible, ou remplacé si la pneumonie l'exige.", True)])
    setc(i, reponse="a et d vraies ; b et c fausses (+ - - +) : fidaxomicine 200 mg deux fois par jour 10 jours (ou vancomycine orale 125 mg quatre fois par jour 10 jours) et arrêt de l'antibiotique déclencheur ; ni métronidazole en premier choix ni vancomycine IV.",
         pourquoi_juste="Premier épisode d'infection à C. difficile, non sévère (température < 38,5 °C, leucocytes < 15 G/l, créatinine stable). L'ESCMID 2021 recommande la fidaxomicine 200 mg deux fois par jour pendant 10 jours ; la vancomycine orale 125 mg quatre fois par jour pendant 10 jours est l'alternative ; le métronidazole n'est retenu que si aucune des deux n'est disponible. L'antibiotique déclencheur est arrêté dès que possible, et aucun test de guérison n'est demandé.",
         pourquoi_pas={"a": "Juste : l'ESCMID 2021 place la fidaxomicine en premier choix, car elle réduit les récidives.",
                       "b": "Faux : le métronidazole n'est plus recommandé qu'à défaut de fidaxomicine et de vancomycine orale.",
                       "c": "Faux : la vancomycine IV n'atteint pas la lumière colique ; seule la voie orale traite la colite.",
                       "d": "Juste : poursuivre l'antibiotique déclencheur augmente le risque d'échec et de récidive."},
         mecanisme="Les antibiotiques détruisent la flore de barrière du côlon ; C. difficile prolifère et ses toxines A et B lèsent la muqueuse.",
         piege="Prescrire du métronidazole par habitude, ou poursuivre l'amoxicilline-clavulanate sans réévaluer la pneumonie.",
         conduite_suisse="En Suisse : précautions de contact, hygiène des mains au savon ; fidaxomicine selon la limitation de la liste des spécialités, sinon vancomycine orale 125 mg quatre fois par jour pendant 10 jours ; pas de PCR de contrôle.",
         sources=[ESCMID, i["correction"]["sources"][1], REF % "FT9-004"],
         plus_fausse="b — Le métronidazole en premier choix expose à davantage d'échecs et de récidives.",
         lecture_examen="Premier épisode non sévère de C. difficile : fidaxomicine 10 jours (ou vancomycine orale), arrêt de l'antibiotique déclencheur.")
    setd(i, cible="premier épisode d'infection à Clostridioides difficile : choix du traitement", discrimines=["métronidazole en premier choix", "vancomycine IV", "poursuite de l'antibiotique déclencheur"],
         aspect="traitement d'une colite à C. difficile", noeud="traitement", facteur_discriminant="Fidaxomicine 200 mg deux fois par jour 10 jours ou vancomycine orale 125 mg quatre fois par jour 10 jours ; arrêt de l'antibiotique en cause.")
    i["redaction"].update(red_flag="Diarrhée aiguë sous antibiotique chez une patiente âgée hospitalisée.", erreur_grave="Laisser l'antibiotique déclencheur ou traiter par vancomycine IV.")
    i["rappels"] = [
        {"terme": "Critères de sévérité", "survol": "Fièvre > 38,5 °C, leucocytes > 15 G/l, hausse de la créatinine > 50 %.", "fenetre": "L'ESCMID 2021 qualifie un épisode de sévère s'il existe une fièvre > 38,5 °C, des leucocytes > 15 G/l ou une hausse de la créatinine de plus de 50 %.", "sources": ["ESCMID 2021"]},
        {"terme": "Test de guérison", "survol": "Inutile : la PCR peut rester positive des semaines après la guérison.", "fenetre": "Aucun test de guérison n'est recommandé : la PCR et les toxines peuvent rester positives après la disparition de la diarrhée.", "sources": ["ESCMID 2021"]}]

def f011(i):
    S(i, "vignette", "Une femme de 64 ans, diabétique de type 2 depuis douze ans, est suivie au cabinet à Vevey pour une maladie rénale diabétique : ratio albumine/créatinine urinaires à 42 mg/mmol, confirmé. Elle prend du périndopril à dose maximale et de la metformine 500 mg deux fois par jour. Il y a quatre semaines, on a ajouté de l'empagliflozine 10 mg par jour, alors que le débit de filtration estimé était à 48 ml/min/1,73 m². Il est aujourd'hui à 41 ml/min/1,73 m² ; la kaliémie est à 4,6 mmol/l, la pression artérielle à 132/80 mmHg à l'examen. Elle part bientôt en voyage et demande quoi faire si elle tombe malade.")
    S(i, "question", "Quelles affirmations sur son traitement néphroprotecteur sont exactes ?")
    opts_K(i, [("Une baisse modérée et précoce du DFGe après l'introduction d'un iSGLT2 est attendue et ne justifie pas, seule, son arrêt.", True),
               ("En cas de maladie aiguë avec déshydratation ou de jeûne prolongé, on suspend temporairement l'iSGLT2 et la metformine.", True),
               ("La finérénone est contre-indiquée chez elle, car elle ne peut pas être associée à un inhibiteur de l'enzyme de conversion.", False),
               ("Une fois introduit, l'iSGLT2 peut être poursuivi même si le DFGe descend sous 20, jusqu'au début de la dialyse.", True)])
    setc(i, reponse="a, b et d vraies ; c fausse (+ + - +) : baisse initiale du DFGe attendue sous iSGLT2, suspension des iSGLT2 et de la metformine en cas de maladie aiguë, iSGLT2 poursuivi jusqu'à la dialyse ; la finérénone s'associe à l'IEC.",
         pourquoi_juste="KDIGO 2022 : l'iSGLT2 est introduit si le DFGe est ≥ 20 ml/min/1,73 m² et peut être poursuivi sous ce seuil jusqu'à la dialyse s'il est toléré ; la baisse réversible du DFGe à l'introduction est hémodynamique et ne justifie pas l'arrêt. L'iSGLT2 se suspend lors d'un jeûne prolongé, d'une chirurgie ou d'une maladie aiguë ; la metformine aussi en cas de déshydratation (information professionnelle). La finérénone est recommandée en association avec l'IEC ou l'ARA2 à dose maximale si l'albuminurie persiste (ACR ≥ 3 mg/mmol), que le DFGe est ≥ 25 et la kaliémie normale.",
         pourquoi_pas={"a": "Juste : la baisse initiale traduit la baisse de l'hyperfiltration ; KDIGO conseille de ne pas arrêter l'iSGLT2 pour cette seule raison.",
                       "b": "Juste : ce sont les « règles des jours de maladie » : risque d'acidocétose avec l'iSGLT2 et d'acidose lactique avec la metformine.",
                       "c": "Faux : KDIGO 2022 recommande justement la finérénone en plus de l'IEC ou de l'ARA2 à dose maximale.",
                       "d": "Juste : KDIGO 2022 admet la poursuite de l'iSGLT2 sous 20 ml/min/1,73 m² jusqu'au début de la dialyse."},
         mecanisme="L'iSGLT2 restaure le rétrocontrôle tubulo-glomérulaire : la vasoconstriction de l'artériole afférente réduit l'hyperfiltration, d'où une baisse initiale du DFGe puis un ralentissement de son déclin.",
         piege="Arrêter l'iSGLT2 devant la baisse initiale du DFGe, ou croire que la finérénone exclut l'IEC.",
         conduite_suisse="En Suisse, les recommandations KDIGO sont suivies (HUG, mediX) ; on remet au patient des consignes écrites pour les jours de maladie ; la finérénone et les iSGLT2 sont prescrits selon les limitations de la liste des spécialités, avec contrôle de la kaliémie.",
         sources=[KDIGO22] + [s for s in i["correction"]["sources"] if s.startswith("[HUG") or "Glucophage" in s] + [REF % "FT9-011"],
         plus_fausse="c — Refuser la finérénone à cause de l'IEC priverait la patiente d'une néphroprotection recommandée en association.",
         lecture_examen="Néphropathie diabétique sous iSGLT2 : baisse initiale du DFGe attendue, règles des jours de maladie, poursuite jusqu'à la dialyse ; finérénone associée à l'IEC.")
    setd(i, cible="maladie rénale diabétique sous iSGLT2 : surveillance et règles des jours de maladie", discrimines=["arrêt de l'iSGLT2 sur la baisse initiale du DFGe", "finérénone jugée incompatible avec l'IEC", "arrêt de l'iSGLT2 sous 20"],
         aspect="conduite du traitement néphroprotecteur", noeud="traitement", facteur_discriminant="Baisse initiale du DFGe attendue ; suspension en cas de maladie aiguë ; iSGLT2 poursuivi jusqu'à la dialyse ; finérénone avec l'IEC.")
    i["redaction"].update(red_flag="Baisse du DFGe après l'ajout d'un iSGLT2.", erreur_grave="Arrêter un traitement néphroprotecteur sur une baisse attendue du DFGe.")
    i["rappels"] = [
        {"terme": "Classification KDIGO de l'albuminurie", "survol": "A1 < 3, A2 3 à 30, A3 > 30 mg/mmol (ACR).", "fenetre": "KDIGO classe l'albuminurie selon le ratio albumine/créatinine : A1 < 3 mg/mmol, A2 de 3 à 30 mg/mmol, A3 > 30 mg/mmol.", "sources": ["KDIGO 2024"]},
        {"terme": "Metformine et DFGe", "survol": "Entre 30 et 59 ml/min/1,73 m², 1000 mg/j au plus ; contre-indiquée sous 30.", "fenetre": "L'information professionnelle suisse limite la metformine à 1000 mg par jour en deux prises quand le DFGe est entre 30 et 59 ml/min/1,73 m² et la contre-indique sous 30.", "sources": ["AIPS metformine"]}]
    if KDIGO24 not in i["correction"]["sources"]: i["correction"]["sources"].insert(1, KDIGO24)

def f076(i):
    S(i, "vignette", "Un homme de 67 ans, suivi au cabinet à Schaffhouse pour des douleurs lombaires, a un rapport protéines/créatinine urinaire à 190 mg/mmol, alors que le RAC n'est qu'à 5 mg/mmol. L'hémoglobine est à 126 g/l, la calcémie corrigée à 2,55 mmol/l (norme du laboratoire jusqu'à 2,60), la créatinine à 92 µmol/l. Les chaînes légères libres sériques kappa sont à 1250 mg/l et lambda à 8 mg/l. La ponction médullaire montre 18 % de plasmocytes clonaux kappa. Les radiographies standard du rachis ne montrent pas de lésion lytique.")
    S(i, "question", "Quelles affirmations sur ce bilan sont exactes ?")
    opts_K(i, [("Avec cette plasmocytose clonale, ce rapport kappa/lambda suffit à définir un myélome.", True),
               ("Une biopsie rénale est indispensable avant de retenir le diagnostic de myélome chez ce patient.", False),
               ("La calcémie à 2,55 mmol/l remplit ici le critère d'hypercalcémie du CRAB.", False),
               ("Une imagerie du squelette en coupes (scanner corps entier à faible dose, TEP-CT ou IRM) est indiquée.", True)])
    setc(i, reponse="a et d vraies ; b et c fausses (+ - - +) : rapport des chaînes légères ≥ 100 = biomarqueur définissant le myélome ; imagerie en coupes indiquée ; ni biopsie rénale indispensable ni hypercalcémie CRAB.",
         pourquoi_juste="La discordance entre protéinurie totale et RAC traduit une protéinurie de chaînes légères. Selon l'IMWG 2014, le myélome se définit par une plasmocytose médullaire clonale ≥ 10 % et au moins un événement définissant le myélome : une atteinte CRAB, ou un biomarqueur (plasmocytose ≥ 60 %, rapport chaîne impliquée/non impliquée ≥ 100 avec chaîne impliquée ≥ 100 mg/l, plus d'une lésion focale à l'IRM). Ici, 1250/8 ≈ 156 : le critère est rempli. Les radiographies standard ne suffisent pas : on recherche les lésions osseuses par scanner corps entier à faible dose, TEP-CT ou IRM.",
         pourquoi_pas={"a": "Juste : c'est l'un des trois biomarqueurs de l'IMWG 2014 qui définissent le myélome sans attendre l'atteinte d'organe.",
                       "b": "Faux : la créatinine est normale ; le diagnostic repose sur la moelle et les chaînes légères, pas sur une biopsie rénale.",
                       "c": "Faux : le critère CRAB exige une calcémie > 2,75 mmol/l ou > 0,25 mmol/l au-dessus de la normale.",
                       "d": "Juste : l'IMWG recommande l'imagerie en coupes, plus sensible que les radiographies standard."},
         mecanisme="Le clone plasmocytaire produit en excès une chaîne légère kappa libre, filtrée par le glomérule ; au-delà de la capacité de réabsorption tubulaire, elle passe dans l'urine sans albumine associée.",
         piege="Attendre une atteinte CRAB pour poser le diagnostic, ou se contenter de radiographies standard.",
         conduite_suisse="En Suisse, le bilan et le traitement relèvent de l'hématologie ; le dosage des chaînes légères libres et l'imagerie en coupes font partie du bilan initial (Onkopedia, IMWG).",
         sources=[IMWG, KDIGO24, REF % "FT9-076"],
         plus_fausse="c — Retenir l'hypercalcémie à 2,55 mmol/l fausserait la classification CRAB.",
         lecture_examen="Plasmocytes clonaux 18 % et rapport kappa/lambda ≈ 156 : myélome selon l'IMWG 2014, même sans CRAB ; imagerie en coupes.")
    setd(i, cible="myélome défini par un biomarqueur (rapport des chaînes légères ≥ 100) sans atteinte CRAB", discrimines=["attente d'une atteinte CRAB", "hypercalcémie mal classée", "biopsie rénale systématique"],
         aspect="critères diagnostiques IMWG", noeud="diagnostic", facteur_discriminant="Plasmocytes clonaux ≥ 10 % et rapport chaîne impliquée/non impliquée ≥ 100 (chaîne ≥ 100 mg/l) : myélome.")
    i["redaction"].update(red_flag="Protéinurie de chaînes légères et plasmocytose clonale.", erreur_grave="Classer le patient en myélome indolent et différer le traitement.")
    i["rappels"] = [
        {"terme": "Myélome indolent", "survol": "Composant monoclonal ≥ 30 g/l ou plasmocytes clonaux 10 à 60 %, sans événement définissant le myélome.", "fenetre": "L'IMWG 2014 définit le myélome indolent par un composant monoclonal sérique ≥ 30 g/l (ou urinaire ≥ 500 mg/24 h) ou une plasmocytose clonale de 10 à 60 %, sans atteinte CRAB ni biomarqueur.", "sources": ["IMWG 2014"]},
        {"terme": "Critère rénal du CRAB", "survol": "Clairance < 40 ml/min ou créatinine > 177 µmol/l.", "fenetre": "Dans les critères CRAB de l'IMWG 2014, l'atteinte rénale correspond à une clairance de la créatinine < 40 ml/min ou à une créatinine > 177 µmol/l.", "sources": ["IMWG 2014"]}]

# ---- v2 (après rejeu anti-clone : FT9-092 ≈ OT18-051, FT9-045 ≈ FT6-096, FT9-004 ≈ GT10-071) : angles distincts ----
def f092(i):
    S(i, "vignette", "Une femme de 27 ans se présente aux urgences de l'HFR, à Fribourg, soixante heures après avoir été violée par un inconnu, avec pénétration vaginale sans préservatif ; elle n'a pas osé venir plus tôt. Avec son accord, l'équipe de médecine légale fait le constat et les prélèvements ; elle a été informée de l'aide LAVI et ne sait pas encore si elle portera plainte. Elle n'utilise aucune contraception, ses dernières règles datent de douze jours et le test urinaire de grossesse est négatif. À l'examen, la pression artérielle est à 118/72 mmHg ; elle est anxieuse mais cohérente. Les sérologies de départ (VIH, hépatites, syphilis) sont prélevées.")
    S(i, "question", "Quelle prescription est la plus appropriée à ce stade ?")
    opts_A(i, {"A": "Lévonorgestrel 1,5 mg en dose unique et PEP VIH pendant 30 jours, débutée aujourd'hui",
               "B": "Ulipristal 30 mg en dose unique, sans PEP VIH à ce délai, avec sérologies de départ et de contrôle",
               "C": "PEP VIH pendant 30 jours seule, la contraception d'urgence étant devenue inutile à ce délai",
               "D": "Ulipristal 30 mg en dose unique et PEP VIH pendant 30 jours, débutée sans attendre les résultats sérologiques",
               "E": "Aucune prophylaxie médicamenteuse ; sérologies de contrôle à six semaines, sans autre mesure"})
    setc(i, reponse="B — Ulipristal 30 mg en dose unique ; pas de PEP VIH au-delà de 48 heures ; sérologies de départ et de contrôle.",
         pourquoi_juste="À soixante heures du viol, les délais des deux prophylaxies divergent. Contraception d'urgence : l'ulipristal 30 mg se prend en un comprimé le plus tôt possible, au plus tard 120 heures après le rapport (information professionnelle suisse) ; il reste donc indiqué. PEP VIH : la CFIST vise une première dose dans les quatre heures et précise qu'au-delà de 48 heures elle devient superflue ; elle n'est donc plus proposée. Le suivi sérologique permet de dépister une infection et de la traiter tôt.",
         pourquoi_pas={"A": "Au-delà de 48 heures, la PEP VIH est superflue selon la CFIST ; le lévonorgestrel, encore possible à 60 heures, est moins efficace que l'ulipristal.",
                       "C": "L'ulipristal reste utilisable jusqu'à 120 heures ; à l'inverse, la PEP n'est plus indiquée à 60 heures.",
                       "D": "Le schéma de PEP (dolutégravir, ténofovir-emtricitabine, 30 jours) est juste, mais il n'est plus indiqué au-delà de 48 heures.",
                       "E": "La contraception d'urgence reste efficace jusqu'à 120 heures ; y renoncer expose à une grossesse non désirée."},
         mecanisme="L'ulipristal retarde ou bloque l'ovulation tant qu'elle n'a pas eu lieu ; la PEP n'agit que si elle est donnée avant que l'infection ne s'établisse, dans les premières heures.",
         piege="Appliquer le même délai aux deux prophylaxies : 120 heures pour l'ulipristal, 48 heures pour la PEP VIH.",
         conduite_suisse="En Suisse : recommandation CFIST du 07.11.2025 (PEP dans les 48 heures, premier choix dolutégravir 50 mg et ténofovir disoproxil 245 mg/emtricitabine 200 mg une fois par jour pendant 30 jours) ; au-delà, suivi sérologique ; contraception d'urgence ; soutien LAVI gratuit, indépendant d'une plainte.",
         sources=[CFIST, ELLA, LAVI, REF % "FT9-092"],
         plus_fausse="E — Renoncer à toute prophylaxie expose à une grossesse alors que l'ulipristal reste efficace.",
         lecture_examen="Viol à H60 : ulipristal 30 mg (jusqu'à 120 heures), plus de PEP VIH (au-delà de 48 heures), suivi sérologique.")
    setd(i, cible="viol vu au-delà de 48 heures : contraception d'urgence encore utile, PEP VIH superflue", discrimines=["PEP au-delà de 48 heures", "contraception d'urgence jugée trop tardive", "abstention de toute prophylaxie"],
         aspect="délais des prophylaxies", noeud="traitement", facteur_discriminant="Ulipristal jusqu'à 120 heures ; PEP VIH superflue au-delà de 48 heures.")
    i["redaction"].update(red_flag="Viol avec pénétration non protégée datant de soixante heures.", erreur_grave="Renoncer à la contraception d'urgence encore efficace.")
    i["classe_options"] = "traitement"
    i["rappels"] = [
        {"terme": "Durée et schéma de la PEP VIH", "survol": "Dolutégravir avec ténofovir disoproxil/emtricitabine, une fois par jour pendant 30 jours.", "fenetre": "Selon la CFIST 2025, la PEP VIH de premier choix associe dolutégravir 50 mg et emtricitabine 200 mg/ténofovir disoproxil 245 mg une fois par jour, pendant 30 jours ; elle est recommandée en cas de viol vu dans les délais.", "sources": ["CFIST 2025"]},
        {"terme": "Ulipristal et vomissements", "survol": "Reprendre un comprimé en cas de vomissement dans les 3 heures.", "fenetre": "L'information professionnelle de l'ulipristal prévoit un nouveau comprimé de 30 mg en cas de vomissement dans les trois heures suivant la prise.", "sources": ["AIPS ulipristal"]}]

def f045(i):
    S(i, "vignette", "Un garçon de 4 jours, né à terme dans une maison de naissance près de Sion et nourri exclusivement au sein, est vu en consultation à domicile par une sage-femme indépendante, qui appelle le pédiatre de garde. Il a reçu 2 mg de vitamine K par voie orale à l'âge de 4 heures. Les parents, qui se méfient des médicaments, demandent si d'autres doses sont vraiment nécessaires. Il boit bien et a repris du poids ; à l'examen fait le matin par la sage-femme, il est rose, tonique, sans ictère marqué ni saignement. Ils prévoient de l'allaiter exclusivement pendant six mois.")
    S(i, "question", "Quel schéma de prévention est le plus approprié ?")
    opts_A(i, {"A": "Aucune autre dose : la prise orale à 4 heures suffit chez un nouveau-né à terme en bonne santé",
               "B": "Vitamine K 2 mg aujourd'hui ; la troisième dose seulement s'il passe au lait maternisé",
               "C": "Vitamine K 2 mg par voie orale chaque semaine jusqu'à la fin de l'allaitement exclusif",
               "D": "Vitamine K 2 mg par voie orale aujourd'hui et une troisième dose de 2 mg à l'âge de 4 semaines",
               "E": "Pas de dose systématique ; vitamine K seulement si un saignement apparaît plus tard"})
    setc(i, reponse="D — Vitamine K 2 mg par voie orale aujourd'hui (4 jours) et à l'âge de 4 semaines, l'allaitement étant exclusif.",
         pourquoi_juste="En Suisse, la prévention de la maladie hémorragique du nouveau-né repose sur trois doses orales de 2 mg de vitamine K, à 4 heures, 4 jours et 4 semaines de vie (Société Suisse de Pédiatrie ; information professionnelle). Le lait maternel est pauvre en vitamine K : la troisième dose est indispensable chez l'enfant allaité ; elle ne peut être supprimée que chez le nourrisson nourri exclusivement au lait maternisé.",
         pourquoi_pas={"A": "Une seule dose orale ne protège pas de la forme tardive, qui touche surtout les enfants allaités.",
                       "C": "Le schéma suisse prévoit trois doses, pas une prise hebdomadaire.",
                       "B": "C'est l'inverse : la troisième dose peut être omise chez l'enfant nourri au lait maternisé, pas chez l'enfant allaité.",
                       "E": "La forme tardive se révèle souvent par une hémorragie intracrânienne : la prévention ne peut pas attendre un saignement."},
         mecanisme="La vitamine K passe mal le placenta, le lait maternel en contient peu et la flore intestinale du nouveau-né en produit peu : les facteurs II, VII, IX et X restent bas sans apport.",
         piege="Croire qu'une dose à la naissance suffit, ou inverser la règle de la troisième dose entre allaitement et lait maternisé.",
         conduite_suisse="En Suisse : 2 mg de vitamine K par voie orale à 4 heures, 4 jours et 4 semaines ; si la voie orale n'est pas possible ou si les doses suivantes ne peuvent être garanties, 1 mg IM à la naissance (information professionnelle). Un refus est documenté après information sur le risque d'hémorragie tardive.",
         sources=[SSP_VK, KONAK, REF % "FT9-045"],
         plus_fausse="E — Attendre un saignement expose à une hémorragie intracrânienne.",
         lecture_examen="Enfant allaité exclusivement : vitamine K 2 mg per os à 4 heures, 4 jours et 4 semaines.")
    setd(i, cible="prévention de la maladie hémorragique du nouveau-né chez l'enfant allaité", discrimines=["dose unique à la naissance", "troisième dose réservée au lait maternisé", "vitamine K seulement en cas de saignement"],
         aspect="schéma de prophylaxie", noeud="prevention", facteur_discriminant="2 mg per os à 4 heures, 4 jours et 4 semaines ; troisième dose indispensable si allaitement exclusif.")
    i["redaction"].update(red_flag="Allaitement exclusif et parents réticents à la vitamine K.", erreur_grave="Arrêter la prophylaxie après une seule dose chez un enfant allaité.")
    i["setting"] = "pediatrie_cabinet"; i["classe_options"] = "conduite"
    i["rappels"] = [
        {"terme": "Traitement d'une hémorragie par carence", "survol": "Vitamine K 1 mg IV d'emblée, associée si besoin à des facteurs de coagulation.", "fenetre": "En cas d'hémorragie par carence en vitamine K, l'information professionnelle prévoit 1 mg IV d'emblée, puis selon la coagulation, en associant si nécessaire du sang total ou des facteurs de coagulation.", "sources": ["AIPS phytoménadione"]},
        {"terme": "Prophylaxie parentérale", "survol": "Si la voie orale n'est pas possible : 1 mg IM ou IV à la naissance.", "fenetre": "Un nouveau-né qui ne peut recevoir la vitamine K par voie orale, ou dont les doses suivantes ne sont pas garanties, reçoit 1 mg IM à la naissance ou peu après.", "sources": ["AIPS phytoménadione"]}]

def f004(i):
    S(i, "vignette", "Une femme de 72 ans, suivie par son médecin de famille à La Chaux-de-Fonds, a eu il y a cinq semaines, pendant une hospitalisation pour pneumonie, un premier épisode d'infection à Clostridioides difficile, traité par vancomycine orale pendant 10 jours, avec guérison. Elle ne prend plus d'antibiotique. Depuis deux jours, la diarrhée a repris : quatre selles liquides par jour, avec des crampes. À l'examen, la température est à 37,6 °C et l'abdomen est souple. Les leucocytes sont à 10,8 G/l, la créatinine est stable ; l'antigène GDH et les toxines A/B sont positifs.")
    S(i, "question", "Quels énoncés sur la prise en charge de cette récidive sont exacts ?")
    opts_K(i, [("Pour cette première récidive après vancomycine, la fidaxomicine orale 200 mg deux fois par jour pendant 10 jours est recommandée.", True),
               ("Une cure de métronidazole oral est le traitement de choix d'une première récidive non sévère.", False),
               ("Une PCR de contrôle négative est nécessaire pour lever les précautions de contact après la guérison.", False),
               ("En cas de nouvelle récidive, une transplantation de microbiote fécal est recommandée après le traitement antibiotique.", True)])
    setc(i, reponse="a et d vraies ; b et c fausses (+ - - +) : fidaxomicine 200 mg deux fois par jour 10 jours pour une première récidive ; transplantation de microbiote fécal dès la deuxième récidive ; ni métronidazole ni PCR de contrôle.",
         pourquoi_juste="Première récidive (moins de huit semaines après un premier épisode traité par vancomycine), non sévère. L'ESCMID 2021 recommande alors la fidaxomicine 200 mg deux fois par jour pendant 10 jours (ou la vancomycine associée au bezlotoxumab) ; à partir d'une deuxième récidive, la transplantation de microbiote fécal, précédée d'un traitement antibiotique, est le traitement recommandé. Le métronidazole n'a plus sa place, et aucun test de guérison n'est demandé.",
         pourquoi_pas={"a": "Juste : après un premier épisode traité par vancomycine, la fidaxomicine est le traitement recommandé de la première récidive.",
                       "b": "Faux : le métronidazole est moins efficace et n'est plus recommandé pour les récidives.",
                       "c": "Faux : la PCR peut rester positive des semaines ; les précautions se lèvent sur la clinique, sans test de guérison.",
                       "d": "Juste : l'ESCMID recommande la transplantation de microbiote fécal à partir de la deuxième récidive."},
         mecanisme="La récidive vient de spores persistantes dans un microbiote encore appauvri ; la fidaxomicine épargne davantage la flore, et la transplantation de microbiote la restaure.",
         piege="Reprendre le même traitement ou le métronidazole, ou demander une PCR de contrôle.",
         conduite_suisse="En Suisse, la fidaxomicine est prescrite selon la limitation de la liste des spécialités ; la transplantation de microbiote fécal se fait dans des centres hospitaliers spécialisés ; hygiène des mains au savon et précautions de contact pendant la diarrhée.",
         sources=[ESCMID, [s for s in i["correction"]["sources"] if "sginf" in s or "SSI" in s][0], REF % "FT9-004"],
         plus_fausse="b — Le métronidazole expose à de nouveaux échecs et récidives.",
         lecture_examen="Première récidive de C. difficile après vancomycine : fidaxomicine 10 jours ; transplantation de microbiote dès la deuxième récidive.")
    setd(i, cible="récidive d'infection à Clostridioides difficile : traitement selon le rang de la récidive", discrimines=["métronidazole pour une récidive", "PCR de contrôle", "traitement identique au premier épisode"],
         aspect="traitement des récidives", noeud="traitement", facteur_discriminant="Première récidive : fidaxomicine 200 mg deux fois par jour 10 jours ; deuxième récidive : transplantation de microbiote fécal.")
    i["redaction"].update(red_flag="Reprise de diarrhée quelques semaines après une infection à C. difficile.", erreur_grave="Traiter une récidive par métronidazole ou laisser évoluer sans traitement.")
    i["setting"] = "cabinet"
    i["rappels"] = [
        {"terme": "Définition de la récidive", "survol": "Réapparition des symptômes dans les 8 semaines après un épisode guéri, avec test positif.", "fenetre": "L'ESCMID définit la récidive comme une réapparition de la diarrhée et un test positif dans les 8 semaines qui suivent un épisode traité et guéri.", "sources": ["ESCMID 2021"]},
        {"terme": "Critères de sévérité", "survol": "Fièvre > 38,5 °C, leucocytes > 15 G/l, hausse de la créatinine > 50 %.", "fenetre": "L'ESCMID 2021 qualifie un épisode de sévère s'il existe une fièvre > 38,5 °C, des leucocytes > 15 G/l ou une hausse de la créatinine de plus de 50 %.", "sources": ["ESCMID 2021"]}]


def f100(i):
    # ST18-067 (S/tour18, même diagnostic) : écarts différenciés pour sortir du seuil BLOQUANT apparu au rejeu
    lm = i["long_menu"]; lm["voisins"] = [("Polyarthrite rhumatoïde" if v == "Migraine" else v) for v in lm["voisins"]]
    pp = i["correction"]["pourquoi_pas"]
    if "Migraine" in pp:
        del pp["Migraine"]
        pp["Polyarthrite rhumatoïde"] = "Une polyarthrite rhumatoïde à début tardif peut raidir les épaules, mais elle n'explique ni la céphalée temporale, ni l'artère indurée, ni la perte visuelle transitoire."
    i["differentiels"]["discrimines"] = [("polyarthrite rhumatoïde du sujet âgé" if d == "céphalée primaire" else d) for d in i["differentiels"]["discrimines"]]

# ---------------- m3 : noeud ----------------
def nd(v):
    def f(i): i["differentiels"]["noeud"] = v
    return f
FNS = {"FT9-033": f033, "FT9-085": f085, "FT9-095": f095, "FT9-097": f097,
       "FT9-092": f092, "FT9-089": f089, "FT9-015": f015, "FT9-001": f001, "FT9-035": f035, "FT9-045": f045,
       "FT9-078": f078, "FT9-004": f004, "FT9-011": f011, "FT9-076": f076,
       "FT9-100": f100, "FT9-012": nd("diagnostic"), "FT9-016": nd("diagnostic"), "FT9-022": nd("diagnostic"), "FT9-049": nd("diagnostic")}

def marques(path):
    d = json.load(open(path, encoding="utf-8")); k = 0
    for it in d:
        for lst in [it["correction"]["sources"]] + [r["sources"] for r in it.get("rappels", [])]:
            for j, x in enumerate(lst):
                y = re.sub(r"(?<!\[)\b([A-Za-zÀ-ÿ][\w\-]*)®", r"[\1]", x)
                if y != x: lst[j] = y; k += 1
    open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); return k

if __name__ == "__main__":
    print(run("F/tour9/avant_corrections_20261208f_qcm.json", "F/tour9/qcm.json", FNS))
    print("marques", marques("F/tour9/qcm.json"))
