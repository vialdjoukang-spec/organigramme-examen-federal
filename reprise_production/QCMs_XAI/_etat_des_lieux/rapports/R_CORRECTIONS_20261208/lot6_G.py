# Lot 6 - G/tour9 : M1 (B12 GT9-054), M4 (R1 qui nomment la clé), M5 (GT9-071, dose de potassium et nouvel angle), M6 (sources), mineur GT9-027.
# Rejouer depuis QCMs_XAI : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot6_G.py
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot4_lib import R, S, run
from lot6_common import rap, set_rappel, finaliser_sources
VAGUES = ["01", "02", "03", "04", "05"]
ESC22 = "Zeppenfeld K et al., 2022 ESC Guidelines for the management of patients with ventricular arrhythmias and the prevention of sudden cardiac death, Eur Heart J 2022;43:3997–4126"
R1 = {
"005": ("Translocation t(15;17)", "Fusion PML-RARA qui définit la leucémie promyélocytaire ; recherche par FISH ou RT-PCR en urgence.",
  "La translocation t(15;17) crée la fusion PML-RARA, qui définit la leucémie promyélocytaire ; elle se recherche en urgence par FISH ou RT-PCR, sur frottis ou sur sang.", None),
"006": ("Adénopathies hilaires bilatérales", "Image radiologique classique de la sarcoïdose ; le diagnostic exige la preuve histologique de granulomes non caséeux.",
  "Des adénopathies hilaires bilatérales symétriques sont l'image radiologique classique de la sarcoïdose ; le diagnostic repose sur des granulomes épithélioïdes sans nécrose caséeuse à l'histologie et sur l'exclusion d'autres granulomatoses (tuberculose, lymphome).",
  ["Crouser ED et al., Diagnosis and detection of sarcoidosis : an official ATS clinical practice guideline, Am J Respir Crit Care Med 2020;201:e26–e51"]),
"007": ("Saturation de la transferrine", "Premier examen devant une surcharge en fer suspectée, avec la ferritine ; élevée au-delà de 45 % chez la femme et de 50 % chez l'homme.",
  "La saturation de la transferrine est, avec la ferritine, le premier examen devant une suspicion de surcharge en fer ; elle est jugée élevée au-delà de 45 % chez la femme et de 50 % chez l'homme.", None),
"013": ("Cycle prurit-grattage", "Le grattage entretient le prurit et épaissit la peau (lichénification).",
  "Le grattage chronique épaissit l'épiderme et accentue le quadrillage cutané (lichénification) ; la lésion devient plus prurigineuse, d'où un cercle vicieux prurit-grattage, favorisé par l'atopie et le stress.", None),
"016": ("Constat de décès", "Signes certains de mort : lividités, rigidité, putréfaction, ou arrêt des signes vitaux documenté.",
  "Le médecin constate la mort à l'aide de signes certains (lividités, rigidité cadavérique, putréfaction) ou après l'absence documentée de signes vitaux ; il l'atteste dans un certificat de décès.", None),
"017": ("Obésité syndromique", "Début précoce, hypotonie néonatale, retard de développement, dysmorphie, hyperphagie : cause génétique à évoquer.",
  "Une obésité à début précoce (avant 5 ans) associée à une hypotonie néonatale, un retard de développement, une dysmorphie ou une hyperphagie fait évoquer une cause génétique syndromique plutôt qu'une obésité commune, et justifie un avis de génétique médicale.", None),
"020": ("Prurit du sujet âgé", "Fréquent et multifactoriel : lésion cutanée primaire d'abord, cause systémique ensuite.",
  "Le prurit chronique du sujet âgé est fréquent et multifactoriel ; on distingue un prurit sur peau lésée d'un prurit sur peau saine, et on complète par un bilan de base (TSH, glycémie, fonctions rénale et hépatique, hémogramme) si aucune cause cutanée ne l'explique.", None),
"026": ("Polyurie hypotonique", "Diurèse > 3 l/24 h avec urine hypotonique : déficit en AVP, résistance rénale ou polydipsie primaire.",
  "Une polyurie hypotonique (osmolalité urinaire < 300 mOsm/kg) fait distinguer un déficit en arginine-vasopressine, une résistance rénale à celle-ci et une polydipsie primaire ; la natrémie et l'osmolalité plasmatique orientent.",
  ["Christ-Crain M et al., Diabetes insipidus, Nat Rev Dis Primers 2019;5:54"]),
"027": ("Craniopharyngiome", "Tumeur suprasellaire souvent kystique et calcifiée ; déficits antéhypophysaires et déficit en AVP fréquents.",
  "Le craniopharyngiome est une tumeur suprasellaire souvent kystique et calcifiée, qui comprime le chiasma et l'hypophyse ; il provoque des déficits antéhypophysaires et un déficit en AVP, et son traitement est d'abord chirurgical.",
  ["Müller HL et al., Craniopharyngioma, Nat Rev Dis Primers 2019;5:75"]),
"028": ("Muguet buccal étendu de l'adulte", "Signe d'immunodépression ou de cause locale (corticoïdes, antibiotiques, diabète) : rechercher la cause.",
  "Un muguet buccal étendu ou récidivant chez l'adulte n'est pas banal : on recherche une cause locale ou systémique (corticoïdes, antibiotiques, diabète, immunodépression acquise).",
  ["Pappas PG et al., Clinical practice guideline for the management of candidiasis : 2016 update, Clin Infect Dis 2016;62:e1–e50"]),
"033": ("Perte de poids involontaire", "Plus de 5 % en six mois : anamnèse, examen et bilan de base avant toute imagerie ciblée.",
  "Une perte de poids involontaire de plus de 5 % en six mois est significative ; l'évaluation débute par l'anamnèse, l'examen, la recherche d'une cause psychique, médicamenteuse ou digestive et un bilan de base, avant toute imagerie ciblée.",
  ["Gaddey HL, Holder K, Unintentional weight loss in older adults, Am Fam Physician 2014;89:718–22"]),
"035": ("Mort subite inattendue", "Le plus souvent cardiaque ; seule une autopsie ou des éléments médicaux documentés l'établissent.",
  "Une mort subite inattendue est le plus souvent d'origine cardiaque, mais seule une autopsie ou des éléments médicaux documentés permettent de l'établir ; sans identité connue ni médecin traitant, la cause reste inconnue.", None),
"036": ("Prurit généralisé sans lésion primaire", "Un prurit chronique sur peau saine impose un bilan de base à la recherche d'une cause systémique.",
  "Un prurit chronique sans lésion cutanée primaire fait rechercher une cause systémique : bilan de base (hémogramme, glycémie, fonctions rénale et hépatique, TSH, ferritine) et revue des médicaments.",
  ["Weisshaar E et al., European S2k guideline on chronic pruritus, Acta Derm Venereol 2019;99:469–506"]),
"039": ("Parasomnies du sommeil lent", "Épisodes du sommeil lent profond (N3), dans le premier tiers de la nuit, avec amnésie.",
  "Les parasomnies du sommeil lent profond (N3) surviennent dans le premier tiers de la nuit, avec peu ou pas de réactivité, une réorientation retardée et une amnésie de l'épisode ; la privation de sommeil et la fièvre les favorisent.", None),
"040": ("Syndrome d'apnées obstructives du sommeil : définition", "IAH ≥ 5/h avec symptômes ; sévère dès 30/h.",
  "Le syndrome d'apnées obstructives du sommeil se définit par un indice d'apnées-hypopnées d'au moins 5 par heure avec symptômes ; il est sévère à partir de 30 par heure ; l'obésité, le sexe masculin et l'âge en sont des facteurs de risque.",
  ["American Academy of Sleep Medicine, International Classification of Sleep Disorders, 3rd ed. (2014)"]),
"042": ("Acides biliaires sériques", "Leur taux fonde le diagnostic de cholestase en grossesse et stratifie le risque fœtal.",
  "Le dosage des acides biliaires sériques fonde le diagnostic de cholestase en grossesse et en stratifie le risque fœtal : le risque de complications périnatales augmente surtout à partir de 100 µmol/l.",
  ["RCOG Green-top Guideline n° 43, Intrahepatic cholestasis of pregnancy (2022)"]),
"045": ("Œdème profond sans urticaire", "Œdème sous-cutané ou sous-muqueux sans prurit : plusieurs mécanismes possibles.",
  "Un œdème sous-cutané ou sous-muqueux sans urticaire ni prurit peut relever de plusieurs mécanismes ; la réponse aux antihistaminiques, les médicaments en cours et les antécédents familiaux orientent.", None),
"052": ("Insuffisance cardiaque à fraction d'éjection réduite", "FEVG ≤ 40 % : phénotype où les traitements de fond réduisent la mortalité.",
  "On parle d'insuffisance cardiaque à fraction d'éjection réduite quand la FEVG est ≤ 40 % ; c'est le phénotype pour lequel les traitements de fond ont démontré une réduction de la mortalité, le diurétique de l'anse ne servant qu'à contrôler la congestion.",
  ["McDonagh TA et al., 2021 ESC Guidelines for the diagnosis and treatment of acute and chronic heart failure, Eur Heart J 2021;42:3599–726"]),
"057": ("Indices de mort non naturelle", "Plaie, ecchymoses, scène ou position inhabituelles : la cause naturelle n'est pas établie.",
  "Des lésions inexpliquées, ou une scène ou une position incompatibles avec la cause apparente, font suspecter une mort non naturelle ; l'absence de cause naturelle documentée suffit à la suspecter.", None),
"063": ("Érythème centrofacial", "Causes inflammatoires, auto-immunes, de contact, médicamenteuses ou photosensibles à distinguer.",
  "Un érythème centrofacial persistant relève de causes inflammatoires, auto-immunes (lupus), de contact, médicamenteuses ou photosensibles ; la présence de comédons, d'une atteinte oculaire ou de signes systémiques oriente le diagnostic.", None),
"064": ("Éruption papulosquameuse aiguë", "Pityriasis rosé, syphilis secondaire, éruption médicamenteuse, dermatophytie : à distinguer.",
  "Une éruption papulosquameuse aiguë du tronc impose d'écarter un pityriasis rosé, une syphilis secondaire, une réaction médicamenteuse et une dermatophytie ; l'anamnèse infectieuse récente oriente le diagnostic.", None),
"075": ("Conséquences tardives d'un traumatisme", "Hématome sous-dural chronique, embolie pulmonaire, pneumonie d'alitement : complications différées.",
  "Un traumatisme, même ancien de plusieurs semaines, peut entraîner un décès par complication différée (hématome sous-dural chronique, embolie pulmonaire, pneumonie d'alitement) ; le lien de causalité se discute avec l'anamnèse et, au besoin, l'autopsie.", None),
"090": ("Don d'organes après le décès", "Consentement de la personne ou de ses proches ; constat du décès par un médecin indépendant de l'équipe de transplantation.",
  "Le prélèvement d'organes suppose le consentement de la personne décédée ou, à défaut, de ses proches, et un constat du décès selon des critères neurologiques ou circulatoires par un médecin indépendant de l'équipe de transplantation.",
  ["Loi fédérale sur la transplantation d'organes, de tissus et de cellules (RS 810.21)"]),
"092": ("Fibrillation auriculaire inaugurale", "Bilan de base et recherche d'une cause réversible ou favorisante.",
  "Devant une fibrillation auriculaire inaugurale, le bilan de base comprend un ECG, une échocardiographie, un ionogramme, la fonction rénale et la glycémie, pour chercher une cause réversible ou favorisante (alcool, dysthyroïdie, hypertension, apnées).",
  ["Van Gelder IC et al., 2024 ESC Guidelines for the management of atrial fibrillation, Eur Heart J 2024;45:3314–414"]),
"094": ("Score GRACE", "Estime le risque de décès hospitalier et à six mois dans un syndrome coronarien aigu.",
  "Le score GRACE estime le risque de décès hospitalier et à six mois d'un syndrome coronarien aigu à partir de l'âge, de la fréquence cardiaque, de la pression artérielle, de la créatinine, du stade Killip, de l'arrêt cardiaque, du sus-décalage ST et des troponines.",
  ["Byrne RA et al., 2023 ESC Guidelines for the management of acute coronary syndromes, Eur Heart J 2023;44:3720–826"]),
"095": ("Double antiagrégation après syndrome coronarien aigu", "Aspirine associée à un inhibiteur du récepteur P2Y12 ; molécule et durée selon les risques ischémique et hémorragique.",
  "Après un syndrome coronarien aigu, on associe à l'aspirine un inhibiteur du récepteur P2Y12 ; le choix de la molécule et la durée de la double antiagrégation dépendent du risque ischémique, du risque hémorragique et de la stratégie de revascularisation.",
  ["Byrne RA et al., 2023 ESC Guidelines for the management of acute coronary syndromes, Eur Heart J 2023;44:3720–826"]),
"100": ("Signes évocateurs de tuberculose pulmonaire", "Toux de plus de trois semaines, hémoptysie, sueurs nocturnes, amaigrissement, contact connu.",
  "Une toux de plus de trois semaines, une hémoptysie, des sueurs nocturnes, un amaigrissement ou un contact connu avec un malade contagieux font évoquer une tuberculose pulmonaire ; la radiographie du thorax et la recherche de mycobactéries dans les expectorations précèdent toute décision.", None),
}
MEDIX = ("[mediX schweiz, Guideline « Vitamin B12-Mangel » (révision 05/2023) — « Gleichzeitige Bestimmung von B12 und Folsäure » ; « Bei makrozytärer Anämie mit neurologischen Schäden : "
 "1’000 µg Cyanocobalamin alle 2 Tage bis zur Besserung des Blutbildes, dann Erhaltungstherapie: 1’000 µg monatlich » ; « Mangelbedingte Hb-Werte steigen innert zwei Wochen an » ; "
 "« Makrozytose und MMS-/Homocysteinerhöhung normalisieren sich innert 3 Monaten » ; anticorps anti-facteur intrinsèque si < 150 pmol/l ou signes neurologiques — "
 "https://www.medix.ch/wissen/guidelines/kurzversion/blutkrankheiten/vitamin-b12-mangel/]")
def g054(i):
    S(i, "options.E", "Cyanocobalamine 1 000 µg IM tous les 2 jours jusqu'à l'amélioration de l'hémogramme, puis 1 000 µg par mois")
    S(i, "correction.reponse", "E. Cyanocobalamine 1 000 µg IM tous les 2 jours jusqu'à l'amélioration de l'hémogramme, puis 1 000 µg par mois.")
    R(i, "correction.pourquoi_juste", "La guideline mediX prévoit la vitamine B12 1 000 µg IM ou SC aux jours 1, 3 et 5, puis chaque semaine pendant un mois, puis tous les 1 à 3 mois ; l'hémoglobine remonte en deux semaines.",
      "Avec une atteinte neurologique, la guideline mediX (05/2023) prévoit la cyanocobalamine 1 000 µg IM tous les 2 jours jusqu'à l'amélioration de l'hémogramme, puis 1 000 µg par mois en entretien ; l'hémoglobine remonte en deux semaines.")
    S(i, "options.D", "Myélogramme d'emblée avant toute substitution, pour exclure un syndrome myélodysplasique ou une leucémie")
    S(i, "correction.sources.0", MEDIX)
    S(i, "rappels.1", {"terme": "Réponse au traitement", "survol": "L'hémoglobine remonte en deux semaines ; la macrocytose et l'acide méthylmalonique se normalisent en trois mois.",
      "fenetre": "Après substitution en vitamine B12, l'hémoglobine remonte en deux semaines, la macrocytose et l'élévation de l'acide méthylmalonique ou de l'homocystéine se normalisent en trois mois ; une réponse insuffisante fait chercher une cause associée.",
      "sources": ["mediX schweiz, Guideline « Vitamin B12-Mangel » (révision 05/2023)"]})
def g027(i):
    S(i, "options.C", "Desmopressine d'abord, puis hydrocortisone après un test au tétracosactide [Synacthen] de confirmation.")
    R(i, "correction.reponse", "Hydrocortisone d'abord (100 mg IV, puis 200 mg/24 h IV ou 50 mg toutes les 6 heures jusqu'à l'intervention)",
      "Hydrocortisone d'abord, selon le schéma de crise surrénalienne (100 mg IV, puis 200 mg/24 h IV ou 50 mg toutes les 6 heures jusqu'à l'intervention)")
    R(i, "correction.pourquoi_juste", "Posologies : hydrocortisone 100 mg IV sans attendre (Ducor 2022), puis 200 mg/24 h IV ou 50 mg IV toutes les 6 heures (NICE NG243) ;",
      "Posologies : hydrocortisone, selon le schéma de crise ou de stress (et non la substitution d'entretien), 100 mg IV sans attendre (Ducor 2022), puis 200 mg/24 h IV ou 50 mg IV toutes les 6 heures (NICE NG243, §1.4.7 et 1.7.1) ;")
    R(i, "correction.conduite_suisse", "Hydrocortisone 100 mg IV puis 200 mg/24 h (Ducor, Rev Med Suisse 2022 ; NICE NG243), avant toute autre hormone ;",
      "Hydrocortisone selon le schéma de crise ou de stress, 100 mg IV puis 200 mg/24 h (Ducor, Rev Med Suisse 2022 ; NICE NG243), avant toute autre hormone ; relais ensuite par une substitution d'entretien à dose physiologique ;")
def g071(i):
    R(i, "vignette", "L'image montre l'ECG enregistré pendant un épisode.", "Un bolus de 8 mmol de sulfate de magnésium vient d'être administré : les épisodes ne se reproduisent plus depuis dix minutes. L'image montre l'ECG enregistré pendant un épisode.")
    S(i, "options.A", "Arrêt du sotalol et du thiazide, puis chlorure de potassium dilué (20 mmol dans 500 ml de NaCl 0,9 %, 10 mmol/h au plus) sous scope")
    S(i, "options.B", "Amiodarone 300 mg IV en 20 minutes, en poursuivant le sotalol et en corrigeant la kaliémie par du potassium oral, sous scope")
    S(i, "options.C", "Chlorure de potassium concentré, 40 mmol en bolus IV de dix minutes, pour relever la kaliémie sans délai, sotalol arrêté")
    S(i, "options.D", "Métoprolol 5 mg IV lent pour freiner l'adrénergie, en poursuivant le sotalol à 80 mg deux fois par jour et le thiazide")
    S(i, "options.E", "Choc électrique synchronisé à 150 J sous sédation, puis surveillance au scope, sans modification des médicaments en cours")
    c = i["correction"]
    c["reponse"] = "A. Arrêt du sotalol et du thiazide, puis chlorure de potassium dilué (20 mmol dans 500 ml de NaCl 0,9 %, 10 mmol/h au plus) sous scope."
    c["pourquoi_juste"] = ("Tachycardie ventriculaire polymorphe autour de la ligne de base sur un QTc à 590 ms : ce sont des torsades de pointes, favorisées par le sotalol, antiarythmique de classe III éliminé surtout par le rein, qui s'accumule ici "
      "(créatinine doublée par la diarrhée, clairance estimée vers 25 ml/min, alors que l'information professionnelle demande de réduire la dose au quart entre 10 et 30 ml/min), par l'hypokaliémie et l'hypomagnésémie (diarrhée, thiazide) et par la bradycardie. "
      "Le magnésium (8 mmol IV en 10 minutes, ERC 2025) vient de supprimer les épisodes, mais la cause persiste. Il faut arrêter le sotalol et le thiazide et relever le potassium : l'ESC 2022 vise une kaliémie de 4,5 à 5,0 mmol/l en cas de torsades acquises. "
      "Le potassium se donne dilué, jamais en bolus (arythmies malignes) : par voie périphérique, concentration maximale de 40 mmol/l et débit maximal de 10 mmol/h, par exemple 20 mmol dans 500 ml de NaCl 0,9 % (recommandations de la pharmacie des HUG, qui prévoient 5 à 10 mmol/h pour une kaliémie de 2,5 à 3,0 mmol/l), sous monitorage ; des débits plus élevés relèvent de la voie centrale monitorée.")
    c["pourquoi_pas"] = {
      "B": "L'amiodarone, antiarythmique de classe III, allonge elle-même le QT et s'ajouterait au sotalol accumulé ; une correction orale du potassium est trop lente devant une kaliémie à 3,0 mmol/l avec torsades.",
      "C": "Un bolus de potassium concentré expose à des arythmies malignes et à l'arrêt cardiaque : le potassium se perfuse dilué, à 10 mmol/h au plus par voie périphérique.",
      "D": "Un second bêtabloquant ne traite pas la cause et accentue la bradycardie qui entretient les torsades ; poursuivre le sotalol et le thiazide les expose à la récidive.",
      "E": "Les épisodes ont cessé chez une patiente consciente : il n'y a pas de rythme à cardioverter, et laisser les médicaments inchangés expose à la récidive. Une torsade soutenue sans pouls se défibrille, sans synchronisation."}
    c["piege"] = "Corriger le potassium par un bolus concentré, ou le laisser trop bas, ou poursuivre le sotalol parce qu'il protège de la fibrillation auriculaire."
    c["conduite_suisse"] = ("Aux urgences suisses : monitorage continu et défibrillateur prêt ; après le magnésium, arrêt du sotalol et du thiazide et chlorure de potassium dilué (recommandations de la pharmacie des HUG : jamais en bolus, au plus 40 mmol/l et 10 mmol/h par voie périphérique, par exemple 20 mmol dans 500 ml de NaCl 0,9 % ; "
      "voie centrale monitorée pour des débits plus élevés), kaliémie visée entre 4,5 et 5,0 mmol/l ; réhydratation et suivi de la créatinine ; avis cardiologique pour la suite du traitement de la fibrillation auriculaire.")
    c["plus_fausse"] = "C : un bolus de potassium concentré expose à une arythmie maligne, voire à l'arrêt cardiaque."
    c["lecture_examen"] = "Torsades arrêtées par le magnésium, hypokaliémie à 3,0 mmol/l sous sotalol accumulé : arrêter les médicaments en cause, potassium dilué (10 mmol/h au plus par voie périphérique), cible 4,5–5,0 mmol/l."
    c["sources"].append("[Pharmacie des HUG, Informations sur les médicaments — Recommandations d'utilisation : potassium (document du 06.05.2011) — « Ne pas injecter le potassium sous forme de bolus : arythmies malignes » ; voie périphérique : « concentration maximale de 40 mmol/L et un débit maximal de 10 mmol/h » ; « Ex : diluer 20 mmol (soit 20 ml de KCl non dilué) dans 500 ml de NaCl 0.9% » ; kaliémie de 2,5 à 3,0 mmol/l : « administrer le potassium dilué à un débit de 5 à 10 mmol/h » — http://pharmacie.hug-ge.ch/ — copie : _etat_des_lieux/rapports/R_CORRECTIONS_20261208/sources/EXTRAITS.md (lot 6)]")
    c["sources"].append("[" + ESC22 + " — torsades de pointes acquises : magnésium IV, arrêt des médicaments allongeant le QT, correction du potassium vers 4,5–5,0 mmol/l ; texte intégral non rouvert, recommandation relue par synthèse secondaire — https://doi.org/10.1093/eurheartj/ehac262]")
    i["differentiels"]["aspect"] = "torsades arrêtées par le magnésium, QTc 590 ms, sotalol, diarrhée, thiazide, créatinine doublée, kaliémie à 3,0 mmol/l"

SPEC = {"GT9-027": g027, "GT9-054": g054, "GT9-071": g071}
def fn_for(num):
    def fn(it):
        if it["id"] in SPEC: SPEC[it["id"]](it)
        if num in R1 and it["format"] != "Kprime": set_rappel(it, 0, rap(*R1[num]))
        finaliser_sources(it)
    return fn
if __name__ == "__main__":
    tot = 0
    for v in VAGUES:
        sauv = f"G/tour9/avant_corrections_20261208g_vague{v}_qcm.json"; dst = f"G/tour9/vague{v}_qcm.json"
        d = json.load(open(sauv, encoding="utf-8"))
        fns = {x["id"]: fn_for(x["id"][-3:]) for x in d}
        tot += run(sauv, dst, fns)
    print("G9 traités :", tot)
