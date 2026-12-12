# Lot 9 (RE5, M2) : extraits verbatim. Pour chaque dose, UNE expression par valeur : l'extrait cite la ligne qui porte la dose
# (et non les trois premières lignes contenant le nombre). Entrées de RE5 corrigées + doses ajoutées au lot 9 + altéplase, lorazépam, valaciclovir, O2 (GT9-076).
# Sortie : section « ## Lot 9 (RE5) » de sources/EXTRAITS.md (relancer remplace la section). Contrôle automatique : controle_doses_extraits.py
import re, os, sys
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "sources")
# (items, dose, fichier, [expressions : la première ligne qui correspond à chacune est citée])
SPEC = [
# --- entrées du lot 8 corrigées (17 entrées de RE5) ---
("FT9-028 GT9-071", "KCl ≤ 40 mmol/l en périphérie, ≤ 10 mmol/h", "lot8/kcl_sintetica_fi_ch.txt", [r"Serum K \+ >2,5 mmol/l: 40 mmol/l", r"Serum K \+ >2,5 mmol/l: 10 mmol/Stunde"]),
("FT9-065 FT9-028", "renutrition : 10 kcal/kg/j, 5 kcal/kg/j, thiamine 200-300 mg, K, P, Mg", "lot8/nice_cg32.txt", [r"maximum of 10 kcal/kg/day", r"only 5 kcal/kg/day", r"oral thiamin 200 to 300 mg daily", r"supplements of potassium \(likely requirement 2 to 4"]),
("GT9-014", "esmolol 500 µg/kg en 1 min, 50-100 µg/kg/min, ≤ 300 µg/kg/min", "lot8/brevibloc_fi_ch.txt", [r"gefolgt von einer Erhaltungsdosis von 50 – 100", r"stufenweise \(25 – 50 µg/kg alle 5 Minuten\) bis zu 300 µg/kg/min"]),
("GT9-023 GT9-068", "O2 : lunettes 2-6 l/min, masque simple 5-10 l/min ; masque à réserve 15 l/min ; cible 94-98 % ; 100 % (CO)", "lot8/bts_oxygen_2017_pmc5531304.txt", [r"nasal cannulae at 2–6 L/min \(preferably\)", r"target saturation of 94–98%", r"reservoir mask at 15 L/min.{0,40}100%|Aim at 100% saturation"]),
("GT9-095", "prasugrel 60 mg puis 10 mg ; ≥ 75 ans 5 mg (EMA)", "lot8/efient_rcp_ema_fr.txt", [r"dose de charge unique de 60 mg puis poursuivi par une dose de 10 mg", r"MULTI:Patients de poids < 60 kg", r"MULTI:Patients ≥ 75 ans"]),
("GT9-095", "prasugrel 60 mg puis 10 mg (information professionnelle suisse, archivée au lot 9)", "lot9/efient_fi_ch.txt", [r"Aufsättigungsdosis von 60 mg Prasugrel gegeben, anschliessend 10 mg"]),
("GT9-095", "ticagrélor 180 mg puis 90 mg 2×/j", "lot8/brilique_ip_ch.txt", [r"dose initiale de 180 mg \(2 comprimés à 90 mg\) puis poursuivi avec une dose de 90 mg"]),
("FT9-093", "pantoprazole 40 mg IV 1×/j", "lot8/pantozol_fi_ch.txt", [r"Durchstechflasche \(40 mg Pantoprazol\) intravenös"]),
("GT9-066", "clindamycine 600 mg/6 h ou 900 mg/8 h", "lot8/rms_chargui_2014.txt", [r"dosée à 600 mg toutes les six heures", r"^\s+900 mg toutes les huit heures"]),
("GT9-060", "JTA/JES : MMI 60 mg/j, PTU 600 mg/j ; hydrocortisone 300 mg/j ; KI ~200 mg/j ; bisoprolol 2,5-5 mg/j", "lot8/jta_jes_storm_2016.txt", [r"60 mg/day", r"recommended dose of hydrocortisone is 300 mg/day", r"dexamethasone \(8 mg/day\)", r"2\.5–5 mg/day", r"200 mg"]),
("GT9-060", "propranolol 60-80 mg per os ; iode 1 h après le thionamide (Elmenyar 2023)", "lot8/elmenyar_2023_mdpi.txt", [r"Propranolol: 1\. oral or NGT 60–80 mg", r"Given 1 h after ATD"]),
("GT9-009 GT9-058", "insuline 10 unités + glucose 25 g ; salbutamol nébulisé 10-20 mg (UKKA 2023)", "lot8/ukka_hyperk_2023.txt", [r"insulin-glucose \(10 units soluble insulin in 25g glucose\)", r"nebulised salbutamol 10-20 mg is used as adjuvant therapy for severe", r"30 ?ml"]),
("GT9-008", "antihistaminique jusqu'à 4× la dose (AWMF) ; omalizumab 300 mg/4 sem", "lot8/awmf_urtikaria_2022.txt", [r"(?i)vierfache", r"300 mg alle vier Wochen"]),
("GT9-080 FT9-058", "NaCl 0,9 % 4-6 l/24 h ; acide zolédronique 4 mg en 15 min ; plus lentement et réduire si insuffisance rénale (SfE hypercalcémie)", "lot8/sfe_hyperca_2016_pmc5314807.txt", [r"Intravenous 0\.9% saline 4–6 L in 24 h", r"Zoledronic acid 4 mg over 15 min", r"Give more slowly and consider dose reduction in renal impairment"]),
("FT9-089", "hydrocortisone 10-15 mg/m²/j ; fludrocortisone 0,05-0,2 mg/j ; NaCl 1-2 g/j", "lot8/endo_hcs_2018_pmc6456929.txt", [r"10–15 mg/m 2", r"0\.05–0\.2 mg", r"1–2 g/d"]),
("GT9-079", "paracétamol per os 500-1000 mg par prise, 4 g/j au plus", "lot8/dafalgan_cp_ip_ch.txt", [r"500 à 1'000 mg"]),
("GT9-047", "chlorure d'aluminium 10-12 % ; toxine botulique ~100 U/paume (CAHS)", "lot8/solish_2007_cahs.txt", [r"initial concentration of 10% to 12% AC", r"100 U"]),
# --- doses ajoutées ou précisées au lot 9 ---
("FT9-047", "isoniazide 5, rifampicine 10, pyrazinamide 25, éthambutol 15 mg/kg/j (Ligue pulmonaire, tableau 7-1)", "lot9/lungenliga_tb_2021_en.txt", [r"Recommended \(World Health Organization\) dosages for four first-line drugs", r"Daily dose \(range\) in mg per kg", r"^\s*Isoniazid\s+5 \(4", r"^\s*Rifampicin\s+10 \(8", r"^\s*Pyrazinamide\s+25 \(20", r"^\s*Ethambutol\s+15 \(15"]),
("FT9-047", "pyridoxine 10-20 mg/j (information professionnelle suisse d'Isoniaz-TB)", "lot9/isoniaz_tb_fi_ch.txt", [r"täglich 10–20 mg Pyridoxin", r"50–75 mg/Tag"]),
("FT9-047", "pyridoxine avec l'isoniazide (manuel 2024, à tous)", "lot9/lungenliga_tb_2024_de.txt", [r"wird Pyridoxin \(Vitamin B6\) zusammen mit Isonia"]),
("FT9-032 FT9-033 FT9-034", "cyanocobalamine 1000 µg tous les 2 jours puis 1000 µg/mois ; 1000 µg/j 8 semaines puis 1000 µg/semaine (mediX 2023)", "lot7/medix_b12_2023-05.txt", [r"1’000 µg Cyanocobalamin alle 2 Tage bis zur Besserung des Blutbildes, dann Erhaltungstherapie: 1’000 µg monatlich", r"1’000 μg/d für 8 Wochen, dann in Woche 9–52 1’000 μg/ Woche"]),
("FT9-040", "vitamine C 300-1000 mg/j ; 1000 mg IV 3 jours puis 250-500 mg 2×/j (Gandhi 2023)", "lot9/pmc_scurvy_gandhi_2023.txt", [r"usually treated with 300 to 1000 mg/day for one month", r"1000 mg of intravenous ascorbic acid daily for 3 days"]),
("FT9-037", "vitamine D 3000-6000 UI/j 3 mois, entretien 600 UI/j ; calcium ≥ 500 mg/j (Baroncelli 2024)", "lot9/pmc_rickets_baroncelli_2024.txt", [r"Daily dose for 3 months, IU", r"> 12 months to 12 years 3000-6000", r"A daily calcium intake of at least 500 mg should be ensured"]),
("GT9-098", "azithromycine : adulte 500 mg puis 250 mg ; enfant 10 mg/kg puis 5 mg/kg, jours 2-5 (Rolain 2004)", "lot9/rolain_2004_aac_table6.txt", [r"azithromycin at 500 mg p\.o\. on the first day and 250 mg p\.o\. on days 2 to 5", r"azithromycin at 10 mg/kg p\.o\. on day 1 and 5 mg/kg p\.o\. on days 2 to 5"]),
("GT9-012", "capsaïcine 0,025 % ; lidocaïne topique 1-3×/j jusqu'à 4 semaines, ≤ 10 % de la surface ; patch 8 % (S2k 2025)", "lot9/pmc_s2k_pruritus_2025.txt", [r"0\.025% capsaicin is well tolerated by most patients", r"1‒3 times daily for up to 4 weeks", r"High dose capsaicin treatment \(8% patch\)"]),
("GT9-018", "octréotide 0,05 mg SC 1-2×/j, jusqu'à 3 × 0,2 mg/j (Sandostatin)", "lot9/sandostatin_fi_ch.txt", [r"Beginnen mit 0\.05 mg s\.c\. 1-2×/d", r"3×0\.2 mg/d gesteigert"]),
("FT9-087", "ruxolitinib : plaquettes 50-100 G/l, max 2 × 10 mg/j (Jakavi)", "lot9/jakavi_ip_ch.txt", [r"50 000/mm 3 –100 000/mm 3 max 2 × 10 mg pro die"]),
("FT9-038", "dérisomaltose ferrique : 1000-2000 mg ; ≤ 20 mg/kg/semaine (MonoFer)", "lot9/monofer_fi_ch.txt", [r"^\s*≥10 1000 mg \(10 ml MonoFer\) 1500 mg", r"^\s*<10 1500 mg \(15 ml MonoFer\) 2000 mg", r"Die Gesamtdosis pro Woche sollte 20 mg Eisen/kg"]),
("FT9-010", "alpha-1-antitrypsine 60 mg/kg/semaine (Prolastin)", "lot9/prolastin_fi_ch.txt", [r"einmal wöchentliche Dosis von 60 mg Alpha-1-Proteinaseinhibitor/kg"]),
("FT9-046", "nicotinamide 250-500 mg/j (Merck)", "lot9/merck_niacine_zinc.txt", [r"250 to 500 mg orally daily"]),
("FT9-048", "zinc élément 1-3 mg/kg/j (Merck)", "lot9/merck_niacine_zinc.txt", [r"elemental zinc 1 to 3 mg/kg orally once a day", r"Elemental zinc 1 to 3 mg/kg once a day orally"]),
("FT9-044", "vitamine K : voie, dose, durée selon l'hypoprothrombinémie (Konakion)", "lot8/konakion_ip_ch.txt", [r"sont fonction de la gravité de l'hypoprothrombinémie et de la réponse du patient"]),
("FT9-049 FT9-050 FT9-051", "sulfate ferreux 200 mg = 65 mg de fer ; un comprimé par jour, un jour sur deux si intolérance (BSG 2021)", "lot7/bsg2021_pmc8515119.txt", [r"one tablet per day", r"MULTI:Ferrous sulfate Tablet 200 mg 65 mg", r"Alternate day dosing leads to a significantly increased"]),
("GT9-061", "altéplase 10 mg en bolus de 1-2 min puis 90 mg en 2 h (≥ 65 kg), 100 mg au total", "lot9/actilyse_fi_ch.txt", [r"^\s*10 mg als intravenöser Bolus über 1-2 Minuten", r"^\s*90 mg als intravenöse Infusion über 2 Stunden bis die maximale Gesamtdosis von 100 mg"]),
("GT9-070", "lorazépam 2-4 mg, ou 0,05 mg/kg (Temesta)", "lot9/temesta_inj_readkong.txt", [r"posologie habituelle: 2 mg–4 mg", r"0,05 mg par kg de poids corporel par voie i\.v\. ou 2–4 mg"]),
("GT9-081", "valaciclovir 1000 mg 3×/j 7 jours ; 30-49 ml/min : 2×/j (Valtrex)", "lot9/valtrex_fi_ch.txt", [r"3x täglich 1'000 mg Valtrex während 7 Tagen", r"30-49 ml/Minute 2x täglich 1'000 mg"]),
("GT9-076", "O2 100 % au masque, 10-12 l/min, 10-15 minutes (SSC 2021)", "lot9/ssc_cephalees_2021.txt", [r"O2 100% en inhalation", r"Sumatriptan s\.c\. s\.c\. +6mg", r"Zolmitriptan spray nasal +5mg", r"Vérapamil +240-720mg"]),
("FT9-073 GT9-078 GT9-052", "ramipril 2,5 mg (HTA) ; 1,25 mg (IC, ou clairance 20-50) ; 5 mg au plus (Triatec)", "lot7/triatec_aips_2026-08.txt", [r"2,5 mg", r"1,25 mg", r"5 mg"]),
]
import lot8_extraits as L8
_fichiers9 = {x[2] for x in SPEC}
SPEC8_RESTE = [(i, d, f, [rx]) for (i, d, f, rx) in L8.SPEC if f not in _fichiers9]
def extrait(fichier, rx, n=1):
    p = os.path.normpath(os.path.join(S, fichier))
    if not os.path.exists(p): return None, "fichier absent"
    out = []
    if rx.startswith("MULTI:"):
        L = [re.sub(r"\s+", " ", x.replace("\u00a0", " ")).strip() for x in open(p, encoding="utf-8", errors="ignore")]
        pat = rx[6:]
        for a in range(len(L)):
            w = " ".join(L[a:a+6])
            if w.startswith(pat): return [f"l.{a+1}-{a+6} : « {w} »"], "ok"
        return [], "motif absent"
    for ln, l in enumerate(open(p, encoding="utf-8", errors="ignore"), 1):
        l = re.sub(r"\s+", " ", l.replace("\u00a0", " ").replace("\u202f", " ")).rstrip()
        m = re.search(rx, l)
        if m:
            a = max(0, m.start() - 140); out.append(f"l.{ln} : « {l[a:m.end()+160].strip()} »")
            if len(out) >= n: break
    return out, ("ok" if out else "motif absent")
SECTION = "## Lot 9 (RE5) — extraits verbatim : une ligne par valeur de dose"
if __name__ == "__main__":
    lignes = ["", SECTION, "Généré par `lot9_extraits.py` (fichier, numéro de ligne, texte exact relevé ; contexte d'environ 300 caractères). Complète et corrige la section « Lot 8 » : chaque dose cite la ligne qui la porte. Contrôle : `controle_doses_extraits.py` (sortie : `controle_doses_extraits_lot9.txt`)."]
    ko = []
    for items, dose, f, rxs in SPEC + SPEC8_RESTE:
        n = 1 if (items, dose, f, rxs) in SPEC else 3
        lignes.append(f"- {items} — {dose} — `{f.split('/')[-1]}`")
        for rx in rxs:
            ex, st = extrait(f, rx, n)
            if st != "ok": ko.append((items, f, rx, st)); lignes.append(f"  - EXTRAIT NON RETROUVÉ ({st}) : {rx}"); continue
            lignes += ["  - " + e for e in ex]
    lignes += ["", "Doses sans extrait primaire verbatim (signalées) : aspirine 150-300 mg puis 75-100 mg/j (GT9-095, ESC 2023 non accessible en texte intégral) ; cétirizine 10 mg comme dose standard (GT9-008) ; hydrocortisone, KI et autres doses d'items hérités des lots 1 à 7 sans fichier local (voir controle_doses_extraits_lot9.txt, section « sans extrait »)."]
    p = os.path.join(S, "EXTRAITS.md"); t = open(p, encoding="utf-8").read()
    k = t.find("\n## Lot 9 (RE5)")
    if k >= 0: t = t[:k]
    open(p, "w", encoding="utf-8").write(t.rstrip("\n") + "\n" + "\n".join(lignes) + "\n")
    print("entrées :", len(SPEC), "+ reprises du lot 8 :", len(SPEC8_RESTE), "| expressions non retrouvées :", len(ko))
    for x in ko: print("  KO", x)
