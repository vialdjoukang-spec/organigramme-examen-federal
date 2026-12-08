# Corrections du 08.12.2026 (Zurich) : FT9-052, FT9-057 (F/tour9/qcm.json), GT9-042 (G/tour9/vague03_qcm.json).
# Idempotent : repart toujours des sauvegardes avant_corrections_20261208_*.
import json
SRC = "_etat_des_lieux/rapports/R_CORRECTIONS_20261208/sources/"
AIPS = "[Swissmedic, information professionnelle Ferinject® (carboxymaltose ferrique), mise à jour 06/2025 — « dose unique maximale … 20 mg de fer/kg de poids corporel, sans toutefois dépasser 1000 mg de fer » ; perfusion > 500–1000 mg : durée minimale 15 minutes ; contre-indiqué au 1er trimestre ; poids d'avant la grossesse pour le calcul — lu via arzneimittelinfo.ch, extrait : " + SRC + "aips_ferinject.txt]"
SSGO77 = "[SSGO, avis d'experts n° 77 « Diagnostic et traitement de l'anémie ferriprive durant la grossesse et le post-partum » (Breymann, Honegger, Hösli, Surbek) — fer IV indiqué à partir du 2e trimestre en cas d'intolérance au fer oral ; « perfusion courte de 15 à 30 minutes à une posologie de 1000 mg (au maximum 20 mg/kg de poids corporel) » — extrait : " + SRC + "sggg77.txt]"
ONKO = "[Onkopedia (DGHO, OeGHO, SGH-SSH, SGMO), « Monoklonale Gammopathie unklarer Signifikanz (MGUS) », Stand September 2026, chap. 7 et tableau 5 — contrôle de tous à 6 mois ; sans facteur de risque (IgG, M-protéine < 15 g/l, rapport κ/λ normal) : « einmal jährlich oder keine regelmäßigen Kontrollen, sondern nur bei klinischer Symptomatik » ; ≥ 1 facteur : annuel — extrait : " + SRC + "onko_mgus.txt]"
RCOG = "[RCOG Green-top Guideline n° 43, Intrahepatic cholestasis of pregnancy (BJOG 2022) — acides biliaires 40–99 µmol/l : « Consider planned birth at 38–39 weeks' gestation » ; ≥ 100 µmol/l : 35–36 SA ; « Do not routinely offer ursodeoxycholic acid for the purpose of reducing adverse perinatal outcomes » [Grade A] — extrait : " + SRC + "rcog_icp_2022.txt]"
KSW = "[obsgyn-wiki, Kantonsspital Winterthur, « Schwangerschaftscholestase KSW » — AUDC (Ursofalk® 500 mg : 1000 mg matin et soir) ; acides biliaires ≥ 40 µmol/l : « Geburtseinleitung ab 37. SSW empfohlen » ; ≥ 100 µmol/l : discussion dès 34+0 SA — extrait : " + SRC + "ksw_cholestase.txt]"
LUKS_EXTRAIT = " — extrait : " + SRC + "luks_cholestase.txt]"

def opt(i, l, t):
    for o in i["options"]:
        if o["lettre"] == l: o["texte"] = t; return
    raise KeyError(l)

def ft9_052(i):
    assert i["correct"] == "C"
    v = i["vignette"]; a = " La grossesse évolue normalement."; assert v.endswith(a)
    i["vignette"] = v[:-len(a)] + " Au status, la pression artérielle est à 108/66 mmHg et la fréquence cardiaque à 86/min. Le besoin en fer, calculé sur ses 62 kg d'avant la grossesse, est de 1,5 g." + a
    i["question"] = "Quel schéma de traitement de l'anémie est le plus approprié maintenant ?"
    opt(i, "A", "Transfusion de deux concentrés érythrocytaires, puis contrôle de l'hémoglobine à 24 h")
    opt(i, "B", "Fer oral 100 mg un jour sur deux, associé à de la vitamine C, avec contrôle à huit semaines")
    opt(i, "C", "Carboxymaltose ferrique, 1 g au plus par perfusion courte, le reste au moins une semaine après")
    opt(i, "D", "Carboxymaltose ferrique, la totalité de 1,5 g en une seule perfusion lente de 30 minutes")
    opt(i, "E", "Électrophorèse de l'hémoglobine, la substitution martiale étant différée au résultat")
    c = i["correction"]
    c["reponse"] = "C — Carboxymaltose ferrique, 1 g au plus par perfusion courte, le reste au moins une semaine après"
    c["pourquoi_juste"] = ("La pagophagie (envie de croquer de la glace) est un pica typique de la carence martiale, ici confirmée par une ferritine à 8 µg/l. "
        "Après intolérance à deux préparations orales, même en prise alternée, l'avis d'experts n° 77 de la SSGO indique le fer intraveineux à partir du deuxième trimestre : "
        "carboxymaltose ferrique en perfusion courte de 15 à 30 minutes, 1000 mg au maximum par dose, sans dépasser 20 mg/kg (ici 1240 mg pour 62 kg, donc 1000 mg). "
        "Selon l'information professionnelle Swissmedic, le besoin se calcule sur le poids d'avant la grossesse : 1500 mg selon le schéma simplifié pour une hémoglobine inférieure à 100 g/l et un poids de 35 à 70 kg. "
        "Au-delà de 1000 mg, la dose est fractionnée en deux perfusions séparées d'au moins une semaine : ici 1000 mg, puis 500 mg. L'hémoglobine se contrôle au plus tôt quatre semaines après la dernière perfusion, "
        "et la patiente reste surveillée 30 minutes après chaque perfusion.")
    c["pourquoi_pas"] = {
        "A": "Une hémoglobine à 97 g/l, bien tolérée, ne justifie pas de transfusion ; la SSGO recommande de l'éviter.",
        "B": "Le fer oral, y compris en prise alternée, a déjà échoué par intolérance.",
        "D": "Une dose unique de carboxymaltose ferrique ne doit pas dépasser 1000 mg ni 20 mg/kg ; un besoin de 1500 mg se fractionne en deux perfusions espacées d'au moins une semaine.",
        "E": "Une ferritine à 8 µg/l établit la carence ; différer la substitution n'a pas de justification."}
    c["piege"] = "Reprendre une troisième forme orale, ou administrer tout le besoin calculé en une seule perfusion."
    c["conduite_suisse"] = ("En Suisse, l'avis d'experts n° 77 de la SSGO indique le fer intraveineux dès le deuxième trimestre en cas d'intolérance au fer oral ; "
        "le carboxymaltose ferrique est contre-indiqué au premier trimestre et se dose sur le poids d'avant la grossesse.")
    c["sources"] = [SSGO77, AIPS, i["correction"]["sources"][2]]
    c["plus_fausse"] = "A — Un geste à risque, sans indication pour une anémie modérée et bien tolérée."
    c["lecture_examen"] = "Pica, ferritine à 8 µg/l, intolérance au fer oral à 22 SA, besoin de 1,5 g : carboxymaltose ferrique 1000 mg, puis 500 mg au moins une semaine après."
    i["differentiels"]["discrimines"] = ["transfusion", "fer oral alterné", "dose unique de 1500 mg"]
    i["differentiels"]["facteur_discriminant"] = "Dose unique plafonnée à 1000 mg et 20 mg/kg : un besoin supérieur se fractionne à une semaine d'intervalle."
    i["differentiels"]["noeud"] = "traitement"
    i["rappels"] = [
        {"terme": "Carboxymaltose ferrique", "survol": "Fer intraveineux autorisé aux 2e et 3e trimestres si le fer oral échoue ou n'est pas toléré ; contre-indiqué au 1er trimestre.",
         "fenetre": "Fer intraveineux autorisé aux 2e et 3e trimestres si le fer oral échoue ou n'est pas toléré ; contre-indiqué au 1er trimestre.", "sources": ["SSGO, avis d'experts n° 77", "Swissmedic, information professionnelle Ferinject® 06/2025"]},
        {"terme": "Dose de carboxymaltose ferrique", "survol": "1000 mg au maximum par dose et par semaine, sans dépasser 20 mg/kg en perfusion (au moins 15 min) ; besoin total selon Hb et poids d'avant la grossesse.",
         "fenetre": "1000 mg au maximum par dose et par semaine, sans dépasser 20 mg/kg en perfusion (au moins 15 min) ; besoin total selon Hb et poids d'avant la grossesse.", "sources": ["Swissmedic, information professionnelle Ferinject® 06/2025"]}]
    i["aVerifier"] = []

def ft9_057(i):
    assert i["correct"] == "D"
    opt(i, "A", "Électrophorèse annuelle à vie, sans contrôle intermédiaire au sixième mois")
    opt(i, "D", "Électrophorèse et chaînes légères à six mois, puis annuelles ou sur symptômes")
    c = i["correction"]
    c["reponse"] = "D — Électrophorèse et chaînes légères à six mois, puis annuelles ou sur symptômes"
    c["pourquoi_juste"] = ("Pic IgG inférieur à 15 g/l, rapport des chaînes légères normal et plasmocytose inférieure à 10 % sans atteinte d'organe : c'est une MGUS sans facteur de risque. "
        "La ligne directrice Onkopedia (DGHO, OeGHO, SGH-SSH, SGMO ; état septembre 2026), reprenant l'EMN 2014 et l'IMWG 2010, prévoit pour tous un contrôle à six mois, "
        "puis, en l'absence de facteur de risque et si le pic est stable, un contrôle annuel ou aucun contrôle régulier, avec réévaluation dès l'apparition de symptômes. "
        "Onkopedia ne reprend pas l'espacement à deux ou trois ans proposé par l'IMWG en 2010.")
    c["pourquoi_pas"]["A"] = "Onkopedia prévoit, pour toute MGUS nouvellement diagnostiquée, un contrôle à six mois avant d'espacer le suivi."
    c["mecanisme"] = "Une MGUS est un clone plasmocytaire limité ; une MGUS à chaînes lourdes progresse vers un myélome ou un lymphome à raison d'environ 1 à 1,5 % par an."
    c["pourquoi_pas"]["E"] = "Le risque de progression persiste, d'environ 1 à 1,5 % par an, et le contrôle à six mois est requis pour tous."
    c["conduite_suisse"] = ("En Suisse, la ligne directrice Onkopedia (coéditée par la SGH-SSH) fait référence : suivi au cabinet, contrôle à six mois, puis annuel ou sur symptômes ; "
        "la lecture tient compte de l'espérance de vie (pas de contrôle régulier si elle est inférieure à cinq ans).")
    c["sources"] = [ONKO, "[IMWG, Kyle RA et al., Monitoring of MGUS and smoldering myeloma (Leukemia 2010) — origine des intervalles, mis à jour par l'EMN 2014]", c["sources"][1], c["sources"][2]]
    c["lecture_examen"] = "IgG 12 g/l, rapport normal, plasmocytes 6 % : MGUS sans facteur de risque ; contrôle à 6 mois puis annuel ou sur symptômes."
    i["differentiels"]["discrimines"] = ["myélome indolent", "suivi sans contrôle à six mois", "arrêt du suivi"]
    i["differentiels"]["facteur_discriminant"] = "Aucun des trois facteurs de risque (non-IgG, pic ≥ 15 g/l, rapport anormal) : contrôle à six mois, puis annuel ou sur symptômes."
    i["rappels"] = [
        {"terme": "chaînes légères libres", "survol": "Un rapport kappa/lambda anormal augmente le risque de progression d'une MGUS.",
         "fenetre": "Un rapport kappa/lambda anormal augmente le risque de progression d'une MGUS.", "sources": ["IMWG", "Onkopedia MGUS 2026"]},
        {"terme": "Suivi d'une MGUS", "survol": "Contrôle de tous à six mois ; sans facteur de risque, annuel ou seulement sur symptômes ; avec au moins un facteur, annuel.",
         "fenetre": "Contrôle de tous à six mois ; sans facteur de risque, annuel ou seulement sur symptômes ; avec au moins un facteur, annuel.", "sources": ["Onkopedia MGUS 2026"]}]
    i["differentiels"]["noeud"] = "examen"
    i["question"] = "Quel rythme de suivi est le plus approprié à ce stade ?"
    v = i["vignette"]; a = " Il est asymptomatique."; assert v.endswith(a)
    i["vignette"] = v[:-len(a)] + " Il est asymptomatique et l'examen clinique est sans particularité."
    i["aVerifier"] = []

def gt9_042(i):
    assert i["correct"] == "B"
    i["question"] = "Quelle prise en charge est prioritaire maintenant ?"
    assert "consulte à la maternité des HUG" in i["vignette"]
    i["vignette"] = i["vignette"].replace("consulte à la maternité des HUG", "consulte à la policlinique de la maternité des HUG")
    opt(i, "B", "Prurit traité par AUDC, dosage répété des acides biliaires, naissance à 37–39 SA")
    opt(i, "E", "Prurit traité par AUDC, puis déclenchement planifié entre 34+0 et 36+6 SA")
    c = i["correction"]
    c["reponse"] = "B. Prurit traité par AUDC (acide ursodésoxycholique), dosage répété des acides biliaires, naissance à 37–39 SA."
    c["pourquoi_juste"] = ("Le prurit palmo-plantaire nocturne du troisième trimestre, sans lésion primaire, avec des acides biliaires à 48 µmol/l, une ALAT élevée, une bilirubine et une échographie hépatique normales, fait une cholestase intrahépatique gravidique modérée (40–99 µmol/l). "
        "Les directives suisses (Luzerner Kantonsspital, Kantonsspital Winterthur) débutent l'acide ursodésoxycholique (AUDC) dès la suspicion pour soulager la mère, contrôlent les acides biliaires et planifient la naissance à partir de 37+0 SA ; "
        "le RCOG 2022 propose 38–39 SA pour ce taux. L'acide ursodésoxycholique n'améliore pas le pronostic périnatal (RCOG 2022, grade A) : il vise le prurit. "
        "Le déclenchement entre 34+0 et 36+6 SA est réservé aux acides biliaires ≥ 100 µmol/l, seuil au-delà duquel le risque de mort fœtale in utero augmente nettement.")
    c["pourquoi_pas"]["E"] = "Le déclenchement entre 34+0 et 36+6 SA concerne les acides biliaires ≥ 100 µmol/l ; à 48 µmol/l, il expose à une prématurité inutile."
    c["conduite_suisse"] = ("Dans les maternités suisses, l'AUDC (comprimés de 500 mg, 2 × 2 cp/j, soit 1000 mg matin et soir, hors indication officielle) est débuté dès la suspicion pour le prurit, "
        "avec contrôle des acides biliaires et des transaminases ; le terme est fixé selon la valeur maximale des acides biliaires (dès 37+0 SA si 40–99 µmol/l).")
    c["sources"] = [c["sources"][0][:-1] + LUKS_EXTRAIT, KSW, RCOG]
    c["lecture_examen"] = "Prurit palmo-plantaire nocturne à 33 SA + acides biliaires 48 µmol/l : AUDC pour le prurit, suivi, naissance à 37–39 SA."
    i["rappels"] = [
        ["Cholestase gravidique", "Prurit palmo-plantaire nocturne du 2e ou 3e trimestre, acides biliaires et/ou transaminases élevés, sans autre cause. L'AUDC, débuté dès la suspicion, soulage le prurit sans améliorer le pronostic périnatal.", ["obsgyn-wiki LUKS 2022", "RCOG 2022"]],
        ["Terme de l'accouchement", "Acides biliaires 40–99 µmol/l : naissance planifiée dès 37+0 SA (directives suisses) ou à 38–39 SA (RCOG) ; ≥ 100 µmol/l : discussion entre 34+0 et 36+6 SA.", ["obsgyn-wiki LUKS 2022", "obsgyn-wiki KSW", "RCOG 2022"]]]

def run(src, dst, fixes, indent):
    d = json.load(open(src, encoding="utf-8"))
    n = 0
    for it in d:
        if it["id"] in fixes: fixes[it["id"]](it); n += 1
    assert n == len(fixes), n
    open(dst, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=indent) + "\n")

run("F/tour9/avant_corrections_20261208_qcm.json", "F/tour9/qcm.json", {"FT9-052": ft9_052, "FT9-057": ft9_057}, 2)
run("G/tour9/avant_corrections_20261208_vague03.json", "G/tour9/vague03_qcm.json", {"GT9-042": gt9_042}, 1)
print("ok")
