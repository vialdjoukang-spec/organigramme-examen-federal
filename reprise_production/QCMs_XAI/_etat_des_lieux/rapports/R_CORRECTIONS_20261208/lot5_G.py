# Lot 5 (08.12.2026, après RE_CONTRE_AUDIT_INDEPENDANT.md sha256 4ebf8c1d…) : G/tour9.
# C1 (GT9-024), C2 (GT9-027), M1 (GT9-024 réorienté), M2 (GT9-071 réorienté), M5 (GT9-081),
# m1 (GT9-073), m2 (GT9-069), m4 (marques dans les sources), m5 (craniopharyngiome, S02), m6 (GT9-066).
# Repart des sauvegardes avant_corrections_20261208f_* ; idempotent. Lancer depuis QCMs_XAI.
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot4_lib import R, S, run

NICE234 = "[NICE NG234, Spinal metastases and metastatic spinal cord compression (2023) — 1.8.1 « Offer 16 mg of oral dexamethasone (or equivalent parenteral dose) as soon as possible » ; « continue 16 mg of oral dexamethasone (or equivalent parenteral dose) daily for people awaiting surgery or radiotherapy » ; « After surgery or at the start of radiotherapy, reduce the dose gradually until stopped » ; 1.9.1 « Consider using a validated spinal stability scoring system […] (for example, the Spinal Instability Neoplastic Score) » ; 1.10.4 « Offer urgent radiotherapy […] to people with MSCC that is not suitable for spinal surgery » ; 1.11.3 « Offer surgical intervention intended to halt or reverse neurological decline as soon as possible after the onset of neurological symptoms or signs indicating MSCC » ; 1.11.7 « surgical decompression of the spinal cord », « surgical stabilisation of the spine » ; 1.11.9 « Offer external spinal support […] if […] surgery is not suitable for them » — https://www.nice.org.uk/guidance/ng234/chapter/recommendations]"
HUGCM = "[HUG, Soins palliatifs, aide-mémoire destiné aux soignants, « Urgences : compression médullaire » — « il faut instaurer sans délai un traitement corticostéroïde: 8 à 16mg de dexaméthasone/24h PO/SC/IV » ; IRM de toute la colonne, « traitement chirurgical +/- radiothérapie +/- vertébroplastie » — https://www.hug.ch/soins-palliatifs-aide-memoire-destine-aux-soignants/urgences-compression-medullaire]"
PATCHELL = "[Patchell RA et al., Direct decompressive surgical resection in the treatment of spinal cord compression caused by metastatic cancer: a randomised trial, Lancet 2005;366:643-8 — chirurgie de décompression suivie de radiothérapie supérieure à la radiothérapie seule pour conserver la marche ; non rouvert in extenso]"
ERC = None  # conservé depuis l'item
SOTALOL = "[Information professionnelle du sotalol [Sotalol-Mepha 80/160], texte AIPS lu sur arzneimittelinfo.ch — « Il est nécessaire de réduire la dose dans l'insuffisance rénale, car le sotalol est éliminé essentiellement par les reins » ; « Si la clairance de la créatinine diminue au niveau de 30 à 60 ml/min, on recommande de réduire la posologie de moitié; lorsque le niveau est de 10 à 30 ml/min, il est recommandé de réduire la posologie à un quart » ; « Quelques cas de «torsades de pointes» (arythmie ventriculaire) ont été observés chez des patients en hypokaliémie, et chez ceux qui étaient déjà sous traitement par des substances connues pour déclencher ce type d'arythmie » ; « Il semblerait que le risque de «torsade de pointes» soit plus élevé chez les femmes » — https://arzneimittelinfo.ch/fr/sotalol-mepha-80-160-226266/information-professionnelle]"
NG243 = "[NICE NG243, Adrenal insufficiency: identification and management (2024) — après la dose initiale, « give 200 mg intravenous hydrocortisone over 24 hours or 50 mg intramuscular or intravenous hydrocortisone 4 times a day. Seek endocrinology specialist advice » — https://www.nice.org.uk/guidance/ng243/chapter/Recommendations]"
DUCOR_Q = " — « Lors d'une suspicion d'IS aiguë, le traitement par hydrocortisone 100 mg IV doit être administré dans les meilleurs délais sans attendre la confirmation biologique »"
MINIRIN = "[Information professionnelle de la desmopressine injectable [Minirin solution injectable], texte AIPS lu sur arzneimittelinfo.ch — « Diabète insipide d'origine centrale, polyurie, polydipsie après hypophysectomie ou intervention chirurgicale sur l'hypophyse » ; « le médecin déterminera la dose optimale individuellement en fonction de la quantité d'urine et de l'osmolalité urinaire » ; « Si des signes de rétention d'eau/d'hyponatrémie apparaissent, le traitement doit être interrompu et la dose doit être ajustée » ; « Adultes: 1 à 4 µg de desmopressine acétate (0,25 à 1,0 ml) 1 à 2 fois par jour » — https://arzneimittelinfo.ch/fr/minirin-solution-injectable-225149/information-professionnelle]"
MULLER = "[Müller HL, Merchant TE, Warmuth-Metz M, Martinez-Barbera JP, Puget S, Craniopharyngioma, Nat Rev Dis Primers 2019;5:75 — lésion suprasellaire souvent kystique et calcifiée, déficits antéhypophysaires et déficit en AVP fréquents ; traitement d'abord chirurgical, radiothérapie des résidus ; non rouvert in extenso]"
VALTREX = "[Information professionnelle du valaciclovir [Valtrex], mise à jour 12/2025, texte AIPS lu sur arzneimittelinfo.ch — indication : « traitement du zona (entreprendre le traitement aussi rapidement que possible, au plus tard dans les 72 heures) » ; « Traitement du zona (y compris ophtalmique): 1000 mg de [Valtrex] 3 fois par jour pendant 7 jours » ; clairance de la créatinine 30 à 49 ml/minute : « 1000 mg 2 fois par jour » — https://arzneimittelinfo.ch/fr/valtrex-226011/information-professionnelle]"
AASM = "[Winkelman JW et al., Treatment of restless legs syndrome and periodic limb movement disorder: an American Academy of Sleep Medicine clinical practice guideline, J Clin Sleep Med 2025;21(1):137-152 (version 2024) — « the AASM recommends the use of IV ferric carboxymaltose over no IV ferric carboxymaltose in patients with ferritin < 100 ng/ml or transferrin saturation < 20% (Strong recommendation, moderate certainty of evidence) » ; « the AASM recommends the use of pregabalin over no pregabalin (Strong recommendation, moderate certainty of evidence) » ; fer oral ou IV si ferritine < 75 ng/ml, « IV iron only if serum ferritin is between 75 ng/ml and 100 ng/ml » — https://aasm.org/wp-content/uploads/2024/03/Treatment-of-RLS-and-PLMD-CPG.pdf]"
KITABCHI = "[Kitabchi AE et al., Hyperglycemic Crises in Adult Patients with Diabetes, Diabetes Care 2009;32:1335-43 (référence de la RPC23a vaudoise) — insuline retardée tant que K+ < 3,3 mmol/l, potassium substitué d'abord ; non rouvert in extenso, cité par la RPC]"

# ---------- m4 : marques dans les sources et les sources des rappels ----------
MARQ = [("Riamet", "de l'artéméther-luméfantrine"), ("Jardiance", "de l'empagliflozine"), ("Ferinject", "du carboxymaltose ferrique"), ("Shingrix", "du vaccin sous-unitaire adjuvanté contre le zona")]
RAPP = {"AIPS Shingrix 2026": "AIPS vaccin adjuvanté contre le zona 2026", "AIPS Riamet": "AIPS artéméther-luméfantrine", "AIPS Jardiance 2025": "AIPS empagliflozine 2025"}
def debrand(i):
    c = i["correction"]; out = []
    for s in c["sources"]:
        for m, dci in MARQ:
            if dci: s = re.sub(r"Information professionnelle %s®? \(" % m, "Information professionnelle %s [%s] (" % (dci, m), s)
            s = re.sub(r"(?<!\[)%s®?(?!\])" % m, "[%s]" % m, s)
        out.append(s)
    c["sources"] = out
    for r in i.get("rappels", []):
        r["sources"] = [RAPP.get(x, x) for x in r["sources"]]

# ---------- vague02 ----------
def g024(i):
    S(i, "vignette", "Une femme de 58 ans, suivie pour un cancer du sein à récepteurs hormonaux positifs avec une métastase vertébrale unique en T10, sous hormonothérapie, est admise aux urgences de l'Hôpital cantonal de Frauenfeld pour une faiblesse des jambes apparue il y a 18 heures ; elle marche encore avec un appui. La douleur dorsale, mécanique, s'aggrave en position assise et résiste à la morphine. À l'examen, la force des membres inférieurs est cotée à 4/5, avec un niveau sensitif en T10 et des réflexes vifs. Elle a reçu 16 mg de dexaméthasone IV à l'arrivée. L'IRM de tout le rachis montre un tassement pathologique de T10 avec recul du mur postérieur, une cyphose locale et une compression épidurale de la moelle sur ce seul étage ; le score SINS est à 13. Le bilan d'extension ne trouve aucune autre localisation ; elle était autonome et active jusqu'à la semaine dernière.")
    S(i, "question", "Quelle prise en charge de cette compression est la plus appropriée maintenant ?")
    for k, t in {"A": "Décompression et stabilisation chirurgicales en urgence, puis radiothérapie, dexaméthasone poursuivie",
                 "B": "Radiothérapie de 8 Gy en fraction unique dans les 24 heures, sans avis chirurgical préalable",
                 "C": "Dexaméthasone 16 mg/j seule et nouvelle évaluation neurologique dans une semaine",
                 "D": "Vertébroplastie percutanée isolée pour consolider la vertèbre tassée, sans décompression",
                 "E": "Corset thoraco-lombaire et radiothérapie fractionnée sur plusieurs séances, la chirurgie étant réservée à l'échec"}.items(): S(i, "options." + k, t)
    c = i["correction"]
    c["reponse"] = "A. Décompression et stabilisation chirurgicales en urgence, puis radiothérapie ; dexaméthasone 16 mg/j poursuivie jusqu'à la chirurgie, puis diminuée progressivement."
    c["pourquoi_juste"] = "Compression médullaire métastatique sur un seul étage, avec un déficit récent (18 heures), une marche conservée, des signes d'instabilité (tassement avec recul du mur postérieur, cyphose, douleur mécanique, SINS 13) et un bon pronostic global : NICE NG234 recommande dans ce cas une intervention chirurgicale aussi tôt que possible après l'apparition du déficit, par décompression de la moelle et stabilisation du rachis, la radiothérapie venant ensuite. L'essai de Patchell (Lancet 2005) a montré que la décompression suivie de radiothérapie conserve mieux la marche que la radiothérapie seule. La dexaméthasone (16 mg dès que possible, puis 16 mg/j en attendant la chirurgie ; 8 à 16 mg/24 h selon l'aide-mémoire HUG) est diminuée progressivement après l'intervention."
    c["pourquoi_pas"] = {
        "B": "NICE NG234 réserve la radiothérapie seule aux compressions qui ne relèvent pas de la chirurgie ; elle ne corrige ni l'instabilité ni le recul du mur postérieur.",
        "C": "Les corticoïdes ne sont qu'un traitement d'attente ; différer d'une semaine laisse s'installer un déficit souvent définitif.",
        "D": "La vertébroplastie isolée ne décomprime pas la moelle et ne traite pas une compression épidurale avec recul du mur postérieur.",
        "E": "NICE NG234 propose un corset quand la chirurgie ne convient pas ; ici, la patiente est opérable et son déficit est récent."}
    c["mecanisme"] = "Le tassement pathologique et l'épidurite tumorale compriment la moelle ; l'instabilité mécanique entretient la douleur et l'aggravation du déficit, que seule la stabilisation corrige."
    c["piege"] = "Se contenter des corticoïdes ou de la radiothérapie chez une patiente opérable, sans tenir compte de l'instabilité rachidienne."
    c["conduite_suisse"] = "En Suisse, la décision est prise sans délai avec la chirurgie du rachis, la radio-oncologie et l'oncologie ; dexaméthasone 8 à 16 mg/24 h dès la suspicion (aide-mémoire HUG) ; chirurgie suivie de radiothérapie. Aucune recommandation suisse plus détaillée n'a été relue : NICE NG234 sert de cadre."
    c["sources"] = [NICE234, HUGCM, PATCHELL]
    c["plus_fausse"] = "C : se contenter des corticoïdes et réévaluer dans une semaine laisse le déficit devenir définitif."
    c["lecture_examen"] = "Compression sur un seul étage, déficit récent, instabilité (SINS 13) et bon pronostic : chirurgie de décompression et de stabilisation, puis radiothérapie."
    d = i["differentiels"]
    d.update(cible="compression médullaire métastatique instable", cible_nom="Compression médullaire métastatique instable chez une patiente opérable",
             discrimines=["compression inopérable relevant de la radiothérapie seule", "tassement métastatique sans compression épidurale"],
             aspect="déficit récent, marche conservée, tassement avec recul du mur, SINS 13, bon pronostic", noeud="traitement")
    i["redaction"].update(red_flag="Faiblesse récente des jambes et douleur mécanique sur métastase vertébrale.", erreur_grave="Retarder la chirurgie chez une patiente opérable avec un rachis instable.")
    i["rappels"] = [
        {"terme": "Score SINS", "survol": "Score d'instabilité rachidienne néoplasique : localisation, douleur mécanique, type de lésion, alignement, tassement, atteinte postérolatérale.",
         "fenetre": "Le score SINS additionne six éléments (localisation, douleur mécanique, type de lésion osseuse, alignement, tassement du corps vertébral, atteinte des éléments postérolatéraux). NICE NG234 conseille un score validé de ce type, avec l'examen clinique, pour guider le traitement.", "sources": ["NICE NG234, 1.9.1"]},
        {"terme": "Dexaméthasone et compression médullaire", "survol": "16 mg dès que possible, puis 16 mg/j en attendant le traitement ; glycémie et IPP pendant la corticothérapie.",
         "fenetre": "NICE NG234 : 16 mg de dexaméthasone dès que possible, puis 16 mg/j jusqu'à la chirurgie ou au début de la radiothérapie, puis diminution progressive ; surveiller la glycémie et associer un inhibiteur de la pompe à protons.", "sources": ["NICE NG234, 1.8.1 et 1.8.8"]}]

def g025(i): debrand(i)
def g027(i):
    R(i, "vignette", "l'IRM montre un macroadénome de 28 mm avec extension suprasellaire et compression chiasmatique", "l'IRM montre une lésion suprasellaire kystique et calcifiée de 28 mm, évocatrice d'un craniopharyngiome, qui comprime le chiasma")
    c = i["correction"]
    R(i, "correction.pourquoi_pas.E", "d'un macroadénome compressif", "d'un craniopharyngiome compressif")
    c["reponse"] = "D. Hydrocortisone d'abord (100 mg IV, puis 200 mg/24 h IV ou 50 mg toutes les 6 heures jusqu'à l'intervention), puis desmopressine (1 à 4 µg IV, 1 à 2 fois par jour, selon la diurèse, l'osmolalité urinaire et la natrémie), et filière de prise en charge de la lésion."
    c["pourquoi_juste"] = c["pourquoi_juste"].replace("La lésion de 28 mm avec compression chiasmatique relève", "Posologies : hydrocortisone 100 mg IV sans attendre (Ducor 2022), puis 200 mg/24 h IV ou 50 mg IV toutes les 6 heures (NICE NG243) ; desmopressine 1 à 4 µg IV 1 à 2 fois par jour chez l'adulte, dose réglée sur la diurèse et l'osmolalité urinaire, interrompue en cas d'hyponatrémie (information professionnelle suisse). Le craniopharyngiome de 28 mm qui comprime le chiasma relève")
    assert "Posologies" in c["pourquoi_juste"]
    c["conduite_suisse"] = "Hydrocortisone 100 mg IV puis 200 mg/24 h (Ducor, Rev Med Suisse 2022 ; NICE NG243), avant toute autre hormone ; desmopressine 1 à 4 µg IV 1 à 2 fois par jour selon l'information professionnelle suisse, sous surveillance de la diurèse et de la natrémie (Atila et al., Hôpital universitaire de Bâle, 2024) ; discussion neurochirurgicale rapide. Aucune source SGED/SSED spécifique au déficit en AVP n'a été trouvée ni relue. Majoration de la polyurie par l'hydrocortisone : notion physiopathologique classique, appui pédiatrique non suisse (Puri 2011)."
    c["sources"] = [s[:-1] + DUCOR_Q + "]" if s.startswith("[Ducor") and DUCOR_Q not in s else s for s in c["sources"]]
    for s in (NG243, MINIRIN, MULLER):
        if s not in c["sources"]: c["sources"].append(s)
    i["differentiels"]["cible_nom"] = "craniopharyngiome avec déficit corticotrope et déficit en AVP"
    debrand(i)
V02 = {"GT9-024": g024, "GT9-025": g025, "GT9-027": g027}

# ---------- vague04 ----------
def g062(i): debrand(i)
def g066(i):
    R(i, "correction.sources.0", "clindamycine « même si l'agent pathogène est résistant à cette molécule », car elle", "clindamycine même en cas de résistance du germe à cette molécule (paraphrase), car elle")
def g069(i):
    R(i, "correction.piege", "« seulement » à 11 mmol/l", "« seulement » à 12,6 mmol/l")
    R(i, "correction.conduite_suisse", "potassium IV 20 à 30 mmol/h si la kaliémie est < 3,3 mmol/l ;", "potassium IV 20 à 30 mmol/h et insuline différée tant que la kaliémie est < 3,3 mmol/l ;")
    R(i, "correction.conduite_suisse", "Ce protocole interdit de reprendre l'iSGLT2 (contre-indication définitive).", "Non-reprise de l'iSGLT2 selon le protocole HUG 2024 (« contre-indication définitive ») ; l'information professionnelle suisse, moins stricte, impose la prudence chez les patients aux antécédents d'acidocétose.")
    if KITABCHI not in i["correction"]["sources"]: i["correction"]["sources"].append(KITABCHI)
    debrand(i)
def g071(i):
    S(i, "vignette", "Une femme de 72 ans et de 60 kg, traitée par sotalol 80 mg deux fois par jour pour une fibrillation auriculaire paroxystique et par hydrochlorothiazide pour une hypertension, est amenée par le 144 aux urgences de l'Hôpital du Valais, à Sion, après trois jours de diarrhée aqueuse. Dans le box, elle fait deux brèves pertes de connaissance ; sur le moniteur, les épisodes cessent seuls en 20 à 30 secondes. Entre eux, elle est consciente, la pression artérielle est à 112/70 mmHg, la fréquence à 52/min en rythme sinusal et le QTc atteint 590 ms. La kaliémie est à 3,0 mmol/l, la magnésémie à 0,60 mmol/l et la créatinine à 168 µmol/l (85 µmol/l il y a trois mois). L'image montre l'ECG enregistré pendant un épisode.")
    S(i, "options.C", "Doublement de la dose de sotalol à 160 mg deux fois par jour, pour prévenir les récidives")
    S(i, "options.D", "Métoprolol 5 mg IV lent, en poursuivant le sotalol à 80 mg deux fois par jour sans modification")
    c = i["correction"]
    c["pourquoi_juste"] = "Tachycardie ventriculaire polymorphe autour de la ligne de base sur un QTc à 590 ms : ce sont des torsades de pointes. Elles sont favorisées par le sotalol, antiarythmique de classe III éliminé surtout par le rein, qui s'accumule ici (créatinine doublée par la diarrhée, clairance estimée vers 25 ml/min, alors que l'information professionnelle demande de réduire la dose au quart entre 10 et 30 ml/min), par l'hypokaliémie et l'hypomagnésémie (diarrhée, thiazide) et par la bradycardie. L'ERC 2025 recommande le magnésium, 8 mmol IV en 10 minutes, renouvelable une fois, qui supprime les torsades même si la magnésémie est normale ; on corrige ensuite le potassium et on arrête le sotalol et le thiazide."
    c["pourquoi_pas"]["B"] = "L'amiodarone, antiarythmique de classe III, allonge elle-même le QT et s'ajouterait à l'effet du sotalol accumulé."
    c["pourquoi_pas"]["C"] = "Augmenter le sotalol, qui allonge le QT et s'accumule en insuffisance rénale, aggraverait la cause même des torsades."
    c["pourquoi_pas"]["D"] = "Un second bêtabloquant ne traite pas une torsade sur QT long acquis et accentue la bradycardie qui l'entretient ; le sotalol doit au contraire être interrompu."
    c["mecanisme"] = "Le sotalol allonge la repolarisation ventriculaire de façon dose-dépendante ; éliminé par le rein, il s'accumule quand la fonction rénale chute. L'hypokaliémie, l'hypomagnésémie et la bradycardie favorisent les post-dépolarisations précoces qui déclenchent la torsade."
    c["piege"] = "Traiter comme une TV monomorphe par amiodarone, ou poursuivre le sotalol parce qu'il protège de la fibrillation auriculaire."
    c["conduite_suisse"] = "Aux urgences suisses : monitorage continu, défibrillateur prêt, magnésium IV, potassium visé dans les valeurs hautes ; arrêt du sotalol et du thiazide, réhydratation et suivi de la créatinine ; avis cardiologique pour la suite du traitement de la fibrillation auriculaire."
    c["sources"] = [c["sources"][0], SOTALOL]
    assert c["sources"][0].startswith("[ERC Guidelines 2025")
    c["plus_fausse"] = "C : augmenter le sotalol aggraverait la cause même des torsades."
    c["lecture_examen"] = "Torsades autolimitées sur QTc 590 ms sous sotalol accumulé, avec hypokaliémie et hypomagnésémie : magnésium IV d'abord."
    i["differentiels"].update(cible="torsades de pointes médicamenteuses", cible_nom="torsades de pointes sous sotalol accumulé par une insuffisance rénale aiguë",
                              discrimines=["tachycardie ventriculaire monomorphe sur cicatrice d'infarctus", "syncope par bradycardie isolée", "QT long congénital"],
                              aspect="torsades autolimitées, QTc 590 ms, sotalol, diarrhée, thiazide, créatinine doublée")
    i["redaction"].update(erreur_grave="Donner de l'amiodarone, augmenter le sotalol ou laisser la patiente sans monitorage.")
    i["rappels"] = [
        {"terme": "Sotalol et fonction rénale", "survol": "Élimination surtout rénale : dose réduite de moitié entre 30 et 60 ml/min, au quart entre 10 et 30 ml/min.",
         "fenetre": "Le sotalol est éliminé essentiellement par les reins : l'information professionnelle suisse demande de réduire la posologie de moitié pour une clairance de 30 à 60 ml/min, au quart de 10 à 30 ml/min, et de renoncer au traitement en dessous de 10 ml/min.", "sources": ["AIPS sotalol"]},
        {"terme": "Facteurs de torsade", "survol": "QT long, bradycardie, hypokaliémie, hypomagnésémie, sexe féminin et association de médicaments qui allongent le QT.",
         "fenetre": "L'information professionnelle du sotalol signale des torsades chez des patients hypokaliémiques ou recevant d'autres médicaments qui en déclenchent, et un risque qui semble plus élevé chez les femmes ; diarrhée, vomissements et diurétiques favorisent la déplétion potassique.", "sources": ["AIPS sotalol"]}]
def g073(i):
    c = i["correction"]
    R(i, "correction.conduite_suisse", "autorisé quand le fer oral est inefficace ou mal toléré)", "autorisé en Suisse pour une carence martiale quand le fer oral est inefficace ou mal toléré : avec une ferritine à 48 µg/l sans anémie, son emploi dans le syndrome des jambes sans repos reste hors indication, mais il est fortement recommandé par l'AASM 2024 si la ferritine est < 100 ng/ml)")
    R(i, "correction.pourquoi_juste", "La Revue Médicale Suisse (Pedrazzini, Unisanté, 2026) recommande", "L'AASM (recommandation 2024) recommande fortement le carboxymaltose ferrique IV si la ferritine est < 100 ng/ml et la prégabaline ; la Revue Médicale Suisse (Pedrazzini, Unisanté, 2026) recommande")
    if AASM not in c["sources"]: c["sources"].insert(0, AASM)
    debrand(i)
def g079(i):
    R(i, "vignette", " contre le zona (Shingrix).", " contre le zona.")
    R(i, "correction.pourquoi_juste", "réactogénicité attendue de Shingrix", "réactogénicité attendue de ce vaccin")
    R(i, "correction.lecture_examen", "après Shingrix", "après le vaccin adjuvanté contre le zona")
    R(i, "differentiels.cible_nom", "de Shingrix", "du vaccin sous-unitaire adjuvanté contre le zona")
    R(i, "rappels.0.terme", "de Shingrix", "du vaccin adjuvanté contre le zona")
    debrand(i)
V04 = {"GT9-062": g062, "GT9-079": g079, "GT9-066": g066, "GT9-069": g069, "GT9-071": g071, "GT9-073": g073}

# ---------- vague05 ----------
def g081(i):
    R(i, "correction.conduite_suisse", "En Suisse : traitement antiviral et antalgique de l'épisode ;", "En Suisse : valaciclovir 1000 mg trois fois par jour pendant 7 jours, débuté au plus tard 72 heures après l'éruption (1000 mg deux fois par jour si la clairance de la créatinine est de 30 à 49 ml/min), et antalgie par paliers de l'épisode ;")
    if VALTREX not in i["correction"]["sources"]: i["correction"]["sources"].append(VALTREX)
    debrand(i)
V05 = {"GT9-081": g081}


# ---- rejeu final : BLOQUANT apparus par dérive du corpus (GT9-002 ≈ GT3-033 ; GT9-038 ≈ GT2-026) ----
NG243_NACL = "[NICE NG243, Adrenal insufficiency (2024) — 1.7.3 « Give 1 litre of 0.9% sodium chloride intravenous infusion over 30 minutes to the person having an adrenal crisis » ; 1.7.4 « Ensure frequent monitoring of blood pressure, heart rate, electrolyte, and glucose status » — https://www.nice.org.uk/guidance/ng243/chapter/Recommendations]"
def g002(i):
    i["differentiels"].update(cible="endocardite subaiguë sur valve native après soin dentaire", cible_nom="endocardite infectieuse subaiguë sur valve native après extraction dentaire : documentation microbiologique avant antibiotique")
def g038(i):
    o = [x for x in i["options"] if x["lettre"] == "b"][0]
    o["texte"] = "Le remplissage se fait avec du glucosé à 5 % seul, qui corrige à la fois l'hypovolémie et l'hypoglycémie."
    R(i, "correction.pourquoi_juste", "Attendre le résultat du cortisol (b)", "Remplir avec du glucosé à 5 % seul (b)")
    R(i, "correction.pourquoi_juste", "sont des conduites contraires à cette recommandation.", "sont des conduites erronées : NICE NG243 prescrit 1 litre de NaCl 0,9 % en 30 minutes, avec surveillance de la glycémie et des électrolytes.")
    i["correction"]["pourquoi_pas"]["b"] = "Faux : le glucosé à 5 % seul est hypotonique et aggrave l'hyponatrémie ; NICE NG243 prescrit 1 litre de NaCl 0,9 % en 30 minutes, l'hypoglycémie étant corrigée à part par du glucose."
    i["correction"]["plus_fausse"] = "d : remplacer l'hydrocortisone par un vasopresseur priverait le patient du seul traitement de la crise."
    if NG243_NACL not in i["correction"]["sources"]: i["correction"]["sources"].append(NG243_NACL)

V01 = {"GT9-002": g002}
V02["GT9-038"] = g038

# ---- contrôle de cohérence du lot 5 : défauts antérieurs trouvés dans G/tour9/vague05 (hors liste de l'audit) ----
def g085(i):
    i["correction"]["pourquoi_pas"].setdefault("b", "Juste : chez une patiente hypothermique en salle de réveil, la S3-Leitlinie demande un réchauffement actif (« soll bis zum Erreichen der Normothermie eine Patientenwärmung erfolgen »), l'air pulsé étant la méthode usuelle, jusqu'à au moins 36 °C.")
    i["differentiels"]["noeud"] = "traitement"
def ndg(v):
    def f(i): i["differentiels"]["noeud"] = v
    return f
V05.update({"GT9-085": g085, "GT9-087": ndg("ethique_droit"), "GT9-090": ndg("ethique_droit"), "GT9-091": ndg("abstention")})

if __name__ == "__main__":
    B = "G/tour9/avant_corrections_20261208f_vague0%s_qcm.json"; D = "G/tour9/vague0%s_qcm.json"
    for n, fns in (("1", V01), ("2", V02), ("4", V04), ("5", V05)):
        print(n, run(B % n, D % n, fns))
    # m4 étendu : « Marque® » restant dans les sources (titres d'AIPS) -> « [Marque] » (DCI déjà dans le texte de l'item)
    for n in "12345":
        d = json.load(open(D % n, encoding="utf-8")); k = 0
        for it in d:
            for lst in [it["correction"]["sources"]] + [r["sources"] for r in it.get("rappels", [])]:
                for j, x in enumerate(lst):
                    y = re.sub(r"(?<!\[)\b([A-Za-zÀ-ÿ][\w\-]*)®", r"[\1]", x)
                    if y != x: lst[j] = y; k += 1
        open(D % n, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); print("marques", n, k)
