# Lot 9 (08.12.2026, après RE5) : bibliothèque commune. Rejeu depuis les sauvegardes « avant_corrections_20261208k_* » (= état final du lot 8).
# Sources archivées dans sources/lot9/ (lot9_fetch.py) ; chaque citation ci-dessous est littérale (vérifiée par lot9_extraits.py).
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lot8_common import *      # R, S, run, ref, SRC, src, drop_src, purge_internes, finaliser_sources, fix63, normaliser_courtes, add_src, rap, set_rappel
AI = "https://arzneimittelinfo.ch"
SRC.update({
 "tb_ligue": ref("Ligue pulmonaire suisse, Tuberculosis in Switzerland : guidance for healthcare professionals, version 1.2021, tableau 7-1 (doses quotidiennes de l'adulte, mg/kg) — isoniazide 5 (4–6), rifampicine 10 (8–12), pyrazinamide 25 (20–30), éthambutol 15 (15–20) ; « Pyridoxine (vitamin B6) is given with isoniazid to all persons at risk of neuropathy » ; édition allemande 2024 : « Allen Personen wird Pyridoxin (Vitamin B6) zusammen mit Isoniazid verabreicht » — https://www.tbinfo.ch ; https://www.lungenliga.ch/sites/default/files/documents/hb_tb_de_241014.pdf"),
 "isoniaz": ref("Information professionnelle suisse d'Isoniaz-TB (isoniazide) — « Zur Vermeidung unerwünschter neurologischer Wirkungen sollten täglich 10–20 mg Pyridoxin (Vitamin B6) verabreicht werden » (la même notice cite aussi 50–75 mg/jour pour prévenir paresthésies et polynévrite) ; isoniazide 5 (4–6) mg/kg/jour, 300 mg au plus — " + AI + "/isoniaz-tb-223934/fachinformation"),
 "medix_b12": ref("mediX schweiz, Guideline « Vitamin B12-Mangel » (révision 05/2023) — « Bei makrozytärer Anämie mit neurologischen Schäden : 1’000 µg Cyanocobalamin alle 2 Tage bis zur Besserung des Blutbildes, dann Erhaltungstherapie: 1’000 µg monatlich » ; « 1’000 μg/d für 8 Wochen, dann in Woche 9–52 1’000 μg/ Woche » — https://www.medix.ch/wissen/guidelines/vitamin-b12-mangel/"),
 "scorbut": ref("Gandhi M et al., Scurvy: Rediscovering a Forgotten Disease, Diseases 2023;11(2):78 — « usually treated with 300 to 1000 mg/day for one month » ; « 1000 mg of intravenous ascorbic acid daily for 3 days, followed by ... 250 to 500 mg twice daily for 1 month » — https://doi.org/10.3390/diseases11020078"),
 "rachitisme": ref("Baroncelli GI et al., Diagnosis, treatment, and management of rickets: a position statement from the Bone and Mineral Metabolism Group of the Italian Society of Pediatric Endocrinology and Diabetology, Front Endocrinol 2024;15:1383681, tableau 4 — au-delà de 12 mois : 3000-6000 UI par jour pendant 3 mois, entretien 600 UI/j ; « A daily calcium intake of at least 500 mg should be ensured » — https://doi.org/10.3389/fendo.2024.1383681"),
 "rolain": ref("Rolain JM, Maurin M, Raoult D et al., Recommendations for treatment of human infections caused by Bartonella species, Antimicrob Agents Chemother 2004;48:1921-1933, tableau 6 — lymphadénopathie étendue : adulte azithromycine 500 mg per os le jour 1 puis 250 mg les jours 2 à 5 ; enfant 10 mg/kg le jour 1 puis 5 mg/kg les jours 2 à 5 — https://doi.org/10.1128/AAC.48.6.1921-1933.2004"),
 "s2k_prurit": ref("Weisshaar E et al., European S2k Guideline on Chronic Pruritus, Acta Derm Venereol 2025;105:adv44220 — « 0.025% capsaicin is well tolerated by most patients » ; lidocaïne topique « 1‒3 times daily for up to 4 weeks » pour les formes localisées (≤ 10 % de la surface corporelle) ; capsaïcine 8 % en patch pour le prurit neuropathique — https://doi.org/10.2340/actadv.v105.44220"),
 "sandostatin": ref("Information professionnelle suisse de Sandostatin (octréotide), tumeurs du système endocrinien gastro-entéro-pancréatique (VIPome) — « Beginnen mit 0.05 mg s.c. 1-2×/d » ; augmentation progressive possible jusqu'à 3×0.2 mg/d — " + AI + "/sandostatin-219905/fachinformation"),
 "jakavi": ref("Information professionnelle suisse de Jakavi (ruxolitinib), myélofibrose — plaquettes 50 000–100 000/mm³ : dose initiale « max 2 × 10 mg pro die » (100 000–200 000 : 2 × 15 mg ; > 200 000 : 2 × 20 mg) — " + AI + "/it/jakavi-233239/informazione-professionale"),
 "monofer": ref("Information professionnelle suisse de MonoFer (dérisomaltose ferrique) — flacon de 10 ml = 1000 mg de fer ; « Die Gesamtdosis pro Woche sollte 20 mg Eisen/kg Körpergewicht nicht übersteigen » — " + AI + "/monofer-223011/fachinformation"),
 "prolastin": ref("Information professionnelle suisse de Prolastin (alpha-1-antitrypsine humaine) — « eine einmal wöchentliche Dosis von 60 mg Alpha-1-Proteinaseinhibitor/kg Körpergewicht » — " + AI + "/prolastin-218823/fachinformation"),
 "merck_niacine": ref("Manuel Merck, Niacin deficiency — « Nicotinamide is given in doses of 250 to 500 mg orally daily. » — https://www.merckmanuals.com/professional/nutritional-disorders/vitamin-deficiency-dependency-and-toxicity/niacin-deficiency"),
 "merck_zinc": ref("Manuel Merck, Zinc deficiency — « elemental zinc 1 to 3 mg/kg orally once a day until symptoms and signs resolve » ; acrodermatite entéropathique : « Elemental zinc 1 to 3 mg/kg once a day orally usually results in complete remission » — https://www.merckmanuals.com/professional/nutritional-disorders/mineral-deficiency-and-toxicity/zinc-deficiency"),
 "konakion9": ref("Information professionnelle suisse de Konakion MM (phytoménadione) — « La voie d'administration (orale ou i.v.), la dose, l'intervalle posologique et la durée du traitement sont fonction de la gravité de l'hypoprothrombinémie et de la réponse du patient » — https://arzneimittelinfo.ch/fr/konakion-mm-225497/information-professionnelle"),
 "actilyse": ref("Information professionnelle suisse d'Actilyse (altéplase), embolie pulmonaire massive, ≥ 65 kg — « 10 mg als intravenöser Bolus über 1-2 Minuten, unmittelbar gefolgt von 90 mg als intravenöse Infusion über 2 Stunden » — " + AI + "/actilyse-219866/fachinformation"),
 "valtrex": ref("Information professionnelle suisse de Valtrex (valaciclovir), zona — « 3x täglich 1'000 mg Valtrex während 7 Tagen » ; clairance 30-49 ml/min : 2x täglich 1'000 mg — " + AI + "/valtrex-220363/fachinformation"),
 "temesta": ref("Information professionnelle suisse de Temesta Expidet / injection (lorazépam) — « posologie habituelle: 2 mg–4 mg » ; ampoule de 1 ml à 4 mg — https://fr.readkong.com/page/temesta-expidet-injection-pfizer-1301601"),
 "ssc_o2": ref("Société suisse pour l'étude de la céphalée (SSC), Recommandations thérapeutiques, révision 2021 — céphalée en grappes : « O2 100% en inhalation … masque 10-12 l/min pendant 10-15 minutes » — https://www.pepra.ch/application/files/9716/9652/0717/SSC_Recommandations_therapeutiques_Revision_2021.pdf"),
})

MARQUES9 = "Triatec|Entresto|Forxiga|Jardiance|Brevibloc|Vitarubin Depot|Tardyferon|Ferinject|Zyloric|Xolair|Firazyr|Néo-Mercazole|Shingrix|Benerva|Actilyse|Efient|Brilique"
def sans_marques9(it):
    """Règle 67 : plus aucune marque dans les textes notés (la marque reste dans sources) ; « aspirine » devient « acide acétylsalicylique »."""
    pb = re.compile(r" ?\[(%s)\]" % MARQUES9)
    def f(s):
        s = pb.sub("", s)
        s = re.sub(r"\bAspirine\b", "Acide acétylsalicylique", s); s = re.sub(r"\baspirine\b", "acide acétylsalicylique", s)
        s = re.sub(r"(cide acétylsalicylique) seule\b", r"\1 seul", s)
        return s
    c = it["correction"]
    for k, v in list(c.items()):
        if k == "sources": continue
        if isinstance(v, str): c[k] = f(v)
        elif k == "pourquoi_pas": c[k] = {a: f(b) for a, b in v.items()}
    for o in it.get("options", []): o["texte"] = f(o["texte"])
    for r in it.get("rappels", []):
        r["survol"] = f(r["survol"]); r["fenetre"] = f(r["fenetre"])
