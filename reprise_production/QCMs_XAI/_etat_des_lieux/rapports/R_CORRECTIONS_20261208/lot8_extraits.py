# Lot 8 : extraits verbatim des sources primaires, relus dans les fichiers locaux de sources/ (échec bruyant si absent).
# Sortie : section « Lot 8 » ajoutée à sources/EXTRAITS.md (une seule fois ; relancer remplace la section).
import re, os, sys
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "sources")
SPEC = [  # (items, dose dans l'item, fichier, regex)
("GT9-052", "sacubitril/valsartan 24/26 mg (Entresto 50 mg) 2×/j sans IEC/sartan préalable ; titration", "lot8/entresto_fi_ch.txt", r"Initialdosis von 50 mg zweimal täglich|alle 2 - 4 Wochen"),
("GT9-052", "Entresto : IEC arrêté 36 h avant", "lot8/entresto_fi_ch.txt", r"36 Stunden"),
("GT9-052", "Entresto (EMA) : 24/26 mg chez le patient naïf", "lot8/entresto_rcp_ema_fr.txt", r"24 mg/26 mg"),
("GT9-052", "dapagliflozine [Forxiga] 10 mg 1×/j", "lot8/forxiga_ip_ch.txt", r"insuffisance cardiaque est de 10 mg une fois par jour"),
("GT9-052", "empagliflozine [Jardiance] 10 mg 1×/j", "lot8/jardiance_ip_ch.txt", r"La dose recommandée est de 10 mg une fois par jour"),
("GT9-052", "spironolactone 25 mg 1×/j", "lot8/qaialdo_rcp_ema_fr.txt", r"25 mg une fois par jour"),
("GT9-052", "bisoprolol [Concor] 1,25 mg 1×/j, titration", "lot8/concor_ip_ch.txt", r"1\.25 mg"),
("GT9-052 FT9-073", "ramipril [Triatec] 1,25 mg (IC) ; 2,5 mg (HTA) ; clairance 20-50 : 1,25 mg", "lot7/triatec_aips_2026-08.txt", r"1,25 mg"),
("GT9-050 GT9-052", "torasémide 10 mg le matin si pas de diurétique (mediX)", "lot8/medix_ic.txt", r"Torasemid 10 mg"),
("FT9-028 FT9-029", "thiamine 200 mg ×3/j IV avant les glucides (EFNS)", "lot8/efns_wernicke_2010_abstract.txt", r"200 mg thrice"),
("FT9-027 FT9-028 FT9-029", "thiamine 200-500 mg IV 3×/j (RMS 2017)", "lot8/rms_thiamine_2017.txt", r"entre 200 et 500 mg"),
("FT9-028 FT9-030", "thiamine parentérale jusqu'à 200 mg/j (Benerva)", "lot8/benerva_fi_ch.txt", r"bis 200 mg täglich"),
("FT9-028 GT9-071", "KCl ≤ 40 mmol/l en périphérie, ≤ 10 mmol/h", "lot8/kcl_sintetica_fi_ch.txt", r"(?i)40 mmol|10 mmol"),
("FT9-065 FT9-028", "renutrition 10 kcal/kg/j (5 si très haut risque), thiamine 200-300 mg, K/P/Mg", "lot8/nice_cg32.txt", r"10 kcal|5 kcal|200.300 ?mg|potassium.{0,80}phosphate"),
("FT9-002", "ivermectine 200 µg/kg/j, 2 jours (RMS 2015)", "lot8/rms_merz_2015.txt", r"(?i)ivermectine.{0,120}(µg|mcg|microg)"),
("FT9-002", "ivermectine (CDC)", "lot8/cdc_strongyloides.txt", r"(?i)ivermectin.{0,80}(µg|mcg)/kg"),
("FT9-004", "vancomycine 125 mg ×4/j 10 j ; fidaxomicine 200 mg ×2/j ; FMT après 2e récidive", "lot8/escmid_cdi_2021.txt", r"125 mg|200 mg|FMT after SoC"),
("FT9-015 FT9-017 FT9-026 FT9-039", "calcium 500-1000 mg/j ; vitamine D 800-1000 UI/j (SVGO)", "lot8/svgo_2020.txt", r"800.1000 IU"),
("FT9-039", "cholécalciférol 100 000 UI/2 semaines ×4 puis 2000 UI/j (RMS 2011)", "lot8/rms_vitd_2011.txt", r"100 000 UI"),
("FT9-039", "gluconate de calcium IV (SfE hypocalcémie)", "lot8/sfe_hypoca_2016_pmc5314808.txt", r"10–20.mL 10% calcium"),
("GT9-080", "NaCl 0,9 % 4-6 l/24 h ; zolédronate 4 mg (SfE hypercalcémie)", "lot8/sfe_hyperca_2016_pmc5314807.txt", r"4–6 L in 24 h|oledron"),
("FT9-023", "dénosumab 60 mg SC tous les 6 mois", "lot8/prolia_fi_ch.txt", r"60 mg"),
("FT9-031", "B12 végane : mediX", "lot7/medix_b12_2023-05.txt", r"(?i)1000 ?µg|Tropfen"),
("FT9-043 FT9-042", "vitamine A 200 000 UI J1, J2, J14 ; femme en âge de procréer ≤ 10 000 UI/j ou ≤ 25 000 UI/sem", "lot8/who_vita_1997.txt", r"200 000 IU|10 000 IU"),
("FT9-049", "Tardyferon 80 mg, 1 cp le matin", "lot8/tardyferon_ip_ch.txt", r"(?i)1 comprimé retard 1 x par jour"),
("FT9-051", "fer oral, un comprimé par jour (BSG)", "lot7/bsg2021_pmc8515119.txt", r"one tablet per day"),
("FT9-051 FT9-052", "Ferinject ≤ 20 mg/kg, ≤ 1000 mg par perfusion", "aips_ferinject.txt", r"20 mg de fer"),
("FT9-071", "nitrofurantoïne 2×100 mg/j 5 j ; fosfomycine 3 g dose unique (SSGO)", "lot8/ssgo_iu_smw.txt", r"2 × 100 mg|1 × 3 g"),
("FT9-082", "vaccinations de l'asplénique (Plan de vaccination 2026)", "lot8/plan_vaccination_ch_2026_fr.txt", r"(?i)asplén"),
("FT9-082", "CHUV splénectomie : antibiotique de réserve", "lot8/chuv_splenectomie_2026.txt", r"(?i)amoxicilline"),
("FT9-086", "imatinib 400 mg/j", "lot8/glivec_ip_ch.txt", r"400 mg"),
("FT9-086", "allopurinol [Zyloric] 300-600 mg/j", "lot8/zyloric_fi_ch.txt", r"(?i)300.{0,20}mg"),
("FT9-093", "paracétamol 1 g IV ≤ 4×/j", "lot8/dafalgan_iv_fi_ch.txt", r"1 g"),
("FT9-093", "morphine IV titrée", "lot8/morphine_sintetica_fi_ch.txt", r"(?i)\d+(,\d+)? ?mg"),
("FT9-093", "pantoprazole [Pantozol] 40 mg IV/j", "lot8/pantozol_fi_ch.txt", r"40 mg"),
("FT9-093", "amox/clav, ceftriaxone + métronidazole (WSES)", "lot8/wses_ppu_2020_pmc6947898.txt", r"(?i)amoxicillin|ceftriaxone|metronidazole"),
("FT9-005", "métronidazole 3×250 mg/j 5-7 j ; tinidazole 2 g", "lot8/rms_chappuis_2011.txt", r"3 x 250 mg"),
("FT9-005", "tinidazole 2 g (MSF)", "lot8/msf_protozooses.txt", r"tinidazole PO dose unique|Adulte : 2 g"),
("GT9-005", "fibrinogène > 100-150 mg/dl, plaquettes > 30-50 G/l, INR < 1,5 (ELN)", "lot8/eln_apl_2019.txt", r"100-150 mg/dL|30.{0,10}50|INR"),
("GT9-008", "antihistaminique jusqu'à 4× la dose ; omalizumab 300 mg/4 sem (AWMF)", "lot8/awmf_urtikaria_2022.txt", r"(?i)vierfache|300 mg alle vier Wochen"),
("GT9-008", "omalizumab [Xolair] 300 mg SC/4 semaines", "lot8/xolair_fi_ch.txt", r"300 mg"),
("GT9-009 GT9-058", "gluconate de calcium 10 % 30 ml ; 10 U insuline + 25 g glucose ; salbutamol 10-20 mg", "lot8/ukka_hyperk_2023.txt", r"(?i)30 ?ml|10 units|25 ?g|salbutamol 10-20 mg"),
("GT9-014", "esmolol 500 µg/kg en 1 min puis 50-300 µg/kg/min", "lot8/brevibloc_fi_ch.txt", r"(?i)500 (µg|microgrammes|mcg)"),
("GT9-023 GT9-068", "O2 : lunettes 2-6 l/min, masque 5-10 l/min, cible 94-98 % ; masque à réserve 15 l/min (BTS)", "lot8/bts_oxygen_2017_pmc5531304.txt", r"(?i)2.6 ?l/min|5.10 ?l/min|15 ?l/min|94.98"),
("GT9-037", "albumine 8 g/l d'ascite évacuée (EASL 2018)", "lot8/easl_decomp_2018.txt", r"8 g/L"),
("GT9-037", "albumine (RMS 2012)", "lot8/rms_godat_2012.txt", r"8 g"),
("GT9-041", "adrénaline 0,3 mg IM (Epipen)", "lot8/epipen_ip_ch.txt", r"La dose habituelle est de 0,3 mg"),
("GT9-045", "icatibant 30 mg SC, 2e dose après 6 h", "lot8/firazyr_ip_ch.txt", r"injection unique de Firazyr 30 mg|6 heures plus tard"),
("GT9-047", "chlorure d'aluminium 10-12 % ; toxine botulique ~100 U/paume (CAHS)", "lot8/solish_2007_cahs.txt", r"(?i)10.{0,3}12 ?%|100 U"),
("GT9-059", "lévétiracétam [Keppra] 500 mg 2×/j", "lot8/keppra_fi_ch.txt", r"500 mg"),
("GT9-059", "corticothérapie 1-1,5 mg/kg/j (RMS 2016)", "lot8/rms_dress_2016.txt", r"1-1,5 mg"),
("GT9-060", "MMI 60 mg/j, PTU 600 mg/j ; hydrocortisone 300 mg/j ; KI ~200 mg/j ; bisoprolol 2,5-5 mg/j (JTA/JES)", "lot8/jta_jes_storm_2016.txt", r"60 mg/day|300 mg/day|2\.5.5 mg/day|200 mg"),
("GT9-060", "carbimazole [Néo-Mercazole] (IP suisse)", "lot8/neomercazole_fi_ch.txt", r"(?i)\d+ ?(à|-) ?\d+ mg"),
("GT9-060", "iode 1 h après le thionamide ; propranolol 60-80 mg (Elmenyar)", "lot8/elmenyar_2023_mdpi.txt", r"Given 1 h after ATD|60–80 mg"),
("GT9-060 GT9-093", "paracétamol 1 g IV ≤ 4×/j", "lot8/dafalgan_iv_fi_ch.txt", r"4 g"),
("GT9-079", "paracétamol per os 500-1000 mg par prise, 4 g/j au plus", "lot8/dafalgan_cp_ip_ch.txt", r"500 à 1'000 mg|Respecter un intervalle"),
("GT9-081 GT9-079", "Shingrix 2 doses de 0,5 ml IM (0 et 2 mois)", "lot8/shingrix_ip_ch.txt", r"0,5 ml"),
("GT9-066", "clindamycine 600 mg/6 h ou 900 mg/8 h", "lot8/rms_chargui_2014.txt", r"600 mg toutes les six heures"),
("GT9-095", "prasugrel 60 mg puis 10 mg ; ≥ 75 ans 5 mg (EMA Efient)", "lot8/efient_rcp_ema_fr.txt", r"5 mg|60 mg"),
("GT9-095", "ticagrélor 180 mg puis 90 mg 2×/j", "lot8/brilique_ip_ch.txt", r"180 mg|90 mg"),
("FT9-100", "prednisone 40-60 mg/j ; méthylprednisolone 0,25-1 g IV ≤ 3 j (EULAR 2018)", "lot8/eular_lvv_2018.txt", r"40–60 mg/day prednisone|0\.25–1 g intravenous"),
("FT9-089", "hydrocortisone 10-15 mg/m²/j ; fludrocortisone 0,05-0,2 mg/j ; NaCl 1-2 g/j (Endocrine Society)", "lot8/endo_hcs_2018_pmc6456929.txt", r"10–15 mg/m2|0\.05–0\.2 mg|1–2 g/d"),
("FT9-044 FT9-045", "vitamine K (Konakion)", "lot8/konakion_paed_ip_ch.txt", r"(?i)2 mg"),
]
def extrait(fichier, rx, n=3):
    p = os.path.normpath(os.path.join(S, fichier))
    if not os.path.exists(p): return None, "fichier absent"
    out = []
    for ln, l in enumerate(open(p, encoding="utf-8", errors="ignore"), 1):
        m = re.search(rx, l)
        if m:
            a = max(0, m.start() - 140); out.append(f"l.{ln} : « {l[a:m.end()+160].strip()} »")
            if len(out) >= n: break
    return out, ("ok" if out else "motif absent")
if __name__ == "__main__":
    lignes = ["", "## Lot 8 (RE4) — extraits verbatim relus dans les fichiers locaux", "Généré par `lot8_extraits.py` (fichier, numéro de ligne, texte exact ; contexte tronqué à environ 300 caractères). Remplace la ligne ATA 2016 de GT9-060 et la ligne ESC 2021 de GT9-052 ci-dessus, non vérifiables en texte intégral.", ""]
    ko = []
    for items, dose, f, rx in SPEC:
        ex, st = extrait(f, rx)
        fn = f.split("/")[-1] if not f.startswith("..") else "/tmp/l8/auto/" + f.split("/")[-1] + " (copie locale de la page citée)"
        if st != "ok": ko.append((items, dose, f, st)); lignes.append(f"- {items} — {dose} — {fn} : EXTRAIT NON RETROUVÉ ({st})"); continue
        lignes.append(f"- {items} — {dose} — `{fn}`")
        lignes += ["  - " + e for e in ex]
    lignes += ["", "Doses sans extrait primaire verbatim (signalées) : aspirine 150-300 mg puis 75-100 mg/j (GT9-095, ESC 2023 non accessible en texte intégral) ; cétirizine 10 mg comme dose standard (GT9-008 : l'AWMF donne le facteur « bis zu vierfacher », pas la dose de 10 mg)."]
    p = os.path.join(S, "EXTRAITS.md"); t = open(p, encoding="utf-8").read()
    k = t.find("\n## Lot 8 (RE4)")
    if k >= 0: t = t[:k]
    open(p, "w", encoding="utf-8").write(t.rstrip("\n") + "\n" + "\n".join(lignes) + "\n")
    print("spec :", len(SPEC), "| échecs :", len(ko))
    for x in ko: print("  KO", x)
