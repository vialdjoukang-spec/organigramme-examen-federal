#!/usr/bin/env python3
# Lot 10 (RE6) : corrige M1 à M5 et mineurs de RE6 sur F9 et G9. Usage (depuis QCMs_XAI) : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot10_corrections.py
# Sauvegarde avant_corrections_20261208l_* à côté de chaque fichier modifié (état 148cf8cf). Chaque remplacement exige exactement 1 occurrence.
import json, glob, os, shutil, sys
Q = os.getcwd()
FILES = ["F/tour9/qcm.json"] + sorted(glob.glob("G/tour9/vague0?_qcm.json"))
DATA = {f: json.load(open(f, encoding="utf-8")) for f in FILES}
IDX = {it["id"]: (f, it) for f in FILES for it in DATA[f]}
TOUCHED = set()
def get(i): TOUCHED.add(IDX[i][0]); return IDX[i][1]
def rep(i, path, old, new):
    it = get(i); parent = it
    for p in path[:-1]: parent = parent[p]
    k = path[-1]; s = parent[k]
    assert isinstance(s, str) and s.count(old) == 1, (i, path, s.count(old) if isinstance(s, str) else type(s), old[:60])
    parent[k] = s.replace(old, new)
C = "correction"
# ---------- M1 FT9-049 : clé = fer oral quotidien (BSG 2021) ----------
i = "FT9-049"; it = get(i)
e = [o for o in it["options"] if o["lettre"] == "E"][0]
assert e["texte"] == "7,5 % ; fer oral un jour sur deux, bilan gynécologique"
e["texte"] = "7,5 % ; fer oral quotidien, bilan gynécologique"
rep(i, [C, "reponse"], "E — 7,5 % ; fer oral un jour sur deux (sulfate ferreux 200 mg, soit 65 mg de fer élément), bilan gynécologique",
    "E — 7,5 % ; fer oral quotidien (sulfate ferreux 200 mg, soit 65 mg de fer élément, un comprimé par jour), bilan gynécologique")
rep(i, [C, "pourquoi_juste"], "à raison d'un comprimé de sulfate ferreux 200 mg (65 mg de fer élément) un jour sur deux (meilleure absorption grâce à une hepcidine plus basse ; la BSG 2021 débute par un comprimé quotidien et passe à un jour sur deux en cas d'intolérance), et la recherche gynécologique de la cause sont la conduite adaptée.",
    "à raison d'un comprimé de sulfate ferreux 200 mg (65 mg de fer élément) par jour, et la recherche gynécologique de la cause sont la conduite adaptée : la BSG 2021 recommande de débuter par un comprimé quotidien et ne réserve la prise un jour sur deux (absorption fractionnelle plus élevée) qu'à l'intolérance, ce qui n'est pas le cas de cette patiente, qui tolère bien les médicaments oraux.")
rep(i, [C, "conduite_suisse"], "un comprimé de sulfate ferreux 200 mg (65 mg de fer élément) un jour sur deux, et le traitement de la cause.",
    "un comprimé de sulfate ferreux 200 mg (65 mg de fer élément) par jour (un jour sur deux seulement en cas d'intolérance, BSG 2021), et le traitement de la cause.")
rep(i, [C, "lecture_examen"], "fer oral un jour sur deux et recherche de la cause", "fer oral quotidien et recherche de la cause")
rep(i, ["differentiels", "facteur_discriminant"], "fer oral un jour sur deux et recherche de la cause", "fer oral quotidien et recherche de la cause")
# ---------- M2 FT9-050 ----------
i = "FT9-050"
rep(i, [C, "conduite_suisse"], "un comprimé un jour sur deux ; BSG 2021)", "un comprimé par jour ; un jour sur deux seulement en cas d'intolérance, BSG 2021)")
r2 = get(i)["rappels"][1]; assert r2["terme"] == "Fer oral un jour sur deux"
assert r2["fenetre"].endswith("la tolérance digestive aussi.")
r2["fenetre"] += " La BSG 2021 débute néanmoins par un comprimé quotidien et réserve le jour sur deux à l'intolérance."
# ---------- FT9-051 (alignement + m2 : force du comprimé) ----------
rep("FT9-051", [C, "pourquoi_juste"], "fer oral, un comprimé de sulfate ferreux par jour (ou un jour sur deux si mal toléré ; BSG 2021)",
    "fer oral, un comprimé de sulfate ferreux 200 mg (65 mg de fer élément) par jour (ou un jour sur deux si mal toléré ; BSG 2021)")
# ---------- M3 GT9-060 : propranolol ----------
i = "GT9-060"
rep(i, [C, "pourquoi_juste"], "bêtabloquant, de préférence β1-sélectif, par exemple bisoprolol 2,5 à 5 mg/j per os.",
    "bêtabloquant : propranolol 60 à 80 mg per os toutes les 4 heures (De Leo, Lancet 2016 ; Elmenyar 2023), avec prudence en cas d'insuffisance cardiaque ou de bronchospasme, ou un β1-sélectif, par exemple bisoprolol 2,5 à 5 mg/j per os (JTA/JES 2016).")
rep(i, [C, "pourquoi_pas", "a"], "(propranolol, ou β1-sélectif comme le bisoprolol 2,5 à 5 mg/j per os selon JTA/JES 2016)",
    "(propranolol 60 à 80 mg per os toutes les 4 h, ou β1-sélectif comme le bisoprolol 2,5 à 5 mg/j per os selon JTA/JES 2016)")
get(i)[C]["sources"].append("[De Leo S, Lee SY, Braverman LE, Hyperthyroidism, Lancet 2016;388:906-918, tableau 4 « Treatment of thyrotoxic storm » — « Propranolol 60–80 mg every 4 h, orally (it can also be given intravenously) » ; « in patients with heart failure or contraindication to β blockers, such as asthma or bronchospasm, strict monitoring and extreme caution is recommended » — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5014602/ ; le texte intégral de l'ATA 2016 (Ross, Thyroid 2016;26:1343) n'a pas pu être relu]")
# ---------- M4 GT9-012 : capsaïcine ----------
i = "GT9-012"
rep(i, [C, "pourquoi_juste"], "capsaïcine en crème à 0,025 % (concentration bien tolérée",
    "capsaïcine en crème à 0,025 %, 3 fois par jour pendant 4 semaines (Wallengren 1991 : 5 fois par jour la première semaine, puis 3 fois par jour ; ligne directrice S2k : 3 fois par jour pendant 4 semaines ; concentration bien tolérée")
rep(i, [C, "conduite_suisse"], "(capsaïcine 0,025 % ou lidocaïne topique 1 à 3 fois par jour pendant 4 semaines au plus)",
    "(capsaïcine 0,025 % 3 fois par jour pendant 4 semaines, ou lidocaïne topique 1 à 3 fois par jour pendant 4 semaines au plus)")
get(i)[C]["sources"].append("[Wallengren J, Treatment of notalgia paresthetica with topical capsaicin, J Am Acad Dermatol 1991 (PMID 2007679) — « Capsaicin cream 0.025% (Zostrix…) was applied five times daily for 1 week and then three times daily for 3 to 6 weeks » — https://www.sciencedirect.com/science/article/pii/S0190962208806093]")
get(i)[C]["sources"].append("[Weisshaar E et al., European S2k Guideline on Chronic Pruritus, Acta Derm Venereol 2025;105:adv44220, tableau 9 (prurit aquagénique, cas cliniques) — « Topical capsaicin 0.025%‒1% thrice/day for 4 weeks » : la fréquence et la durée viennent de ce tableau et de Wallengren 1991, non d'une recommandation propre à la notalgie]")
# ---------- M5 marques ----------
rep("FT9-031", [C, "conduite_suisse"], "en prophylaxie, une faible dose suffit (par exemple 1 goutte de B12 Ankermann deux fois par jour, soit environ 5 µg/j).",
    "en prophylaxie, une faible dose suffit (mediX : 1 goutte, soit 2,631 µg, deux fois par jour d'une solution orale de vitamine B12 à 50 µg/ml, 19 gouttes par ml).")
rep("GT9-074", [C, "pourquoi_pas", "A"], "L'information de Saroten contre-indique l'amitriptyline en cas de bloc cardiaque",
    "L'information professionnelle suisse de l'amitriptyline contre-indique celle-ci en cas de bloc cardiaque")
rep("GT9-080", [C, "pourquoi_juste"], "L'information professionnelle de Zometa demande", "L'information professionnelle suisse de l'acide zolédronique demande")
it = get("GT9-027"); c_ = [o for o in it["options"] if o["lettre"] == "C"][0]
assert c_["texte"].count(" [Synacthen]") == 1
c_["texte"] = c_["texte"].replace(" [Synacthen]", "")
# ---------- m1 FT9-047 ----------
i = "FT9-047"
rep(i, [C, "pourquoi_juste"], "La prévention par pyridoxine (vitamine B6), 10 à 20 mg par jour, est donnée avec l'isoniazide.",
    "La prévention par pyridoxine (vitamine B6) est donnée avec l'isoniazide : 10 à 20 mg par jour selon la notice suisse de l'isoniazide, qui cite aussi 50 à 75 mg par jour contre paresthésies et polynévrite, et 25 à 50 mg par jour selon le CDC ; devant une neuropathie déjà installée, comme ici, des experts recommandent 100 mg par jour (CDC).")
rep(i, [C, "conduite_suisse"], "pyridoxine, 10 à 20 mg par jour (à tous les patients", "pyridoxine, 10 à 20 mg par jour en prévention (la notice suisse cite aussi 50 à 75 mg par jour ; à tous les patients")
rep(i, [C, "conduite_suisse"], "d'alcool ou de VIH).", "d'alcool ou de VIH). Pour une neuropathie déjà installée, des experts recommandent 100 mg par jour (CDC).")
get(i)[C]["sources"].append("[CDC, Treatment for Drug-Susceptible Tuberculosis Disease, note d du tableau des schémas (page consultée le 12.12.2026) — « Pyridoxine (vitamin B6), 25–50 mg/day, is given with INH to all persons at risk of neuropathy… For patients with peripheral neuropathy, experts recommend increasing pyridoxine dose to 100 mg/day » — https://www.cdc.gov/tb/hcp/treatment/tuberculosis-disease.html]")
# ---------- m3 GT9-008 : cétirizine hors AMM ----------
i = "GT9-008"
rep(i, [C, "pourquoi_juste"], "jusqu'à 40 mg par jour ; EAACI 2022, adaptation AWMF 2022)", "jusqu'à 40 mg par jour : emploi hors AMM, dont la patiente doit être informée ; EAACI 2022, adaptation AWMF 2022)")
rep(i, [C, "lecture_examen"], "(cétirizine jusqu'à 40 mg par jour)", "(cétirizine jusqu'à 40 mg par jour, hors AMM)")
# ---------- écriture ----------
for f in sorted(TOUCHED):
    d, b = os.path.split(f); bak = os.path.join(d, "avant_corrections_20261208l_" + b)
    if os.path.exists(bak):
        assert open(bak, "rb").read() == open(f, "rb").read(), "sauvegarde l existante différente de l'état 148cf8cf : " + bak
    else:
        shutil.copy2(f, bak)
    open(f, "w", encoding="utf-8").write(json.dumps(DATA[f], indent=1, ensure_ascii=False) + "\n")
print("modifiés :", sorted(TOUCHED))
