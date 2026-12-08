# -*- coding: utf-8 -*-
# F tour16 vague01 — corrections après CONTRE_AUDIT_V2 (08.12.2026) :
# majeur FT16-009 ; sources FT16-003 (Van Gelder) et FT16-013 (Hemphill, cible tensionnelle) ; mineurs 002, 017, 020.
import build_f16_p1 as P1
from build_f16_p4 import D, sub, subitem

ESC24 = "Van Gelder IC et al., 2024 ESC Guidelines for the management of atrial fibrillation, Eur Heart J 2024;45:3314-414, doi:10.1093/eurheartj/ehae176"
AHA15 = "Hemphill JC 3rd et al., Guidelines for the Management of Spontaneous Intracerebral Hemorrhage, Stroke 2015;46:2032-60, doi:10.1161/STR.0000000000000069"
JANG = "Jang JH, Song YG, Kim YZ, Predictors of 30-day Mortality and 90-day Functional Recovery after Primary Pontine Hemorrhage, J Korean Med Sci 2011;26:100-7 (PMC3012832)"

# ---- FT16-009 : DFGe ≈ 50, dose AIPS, pas de contrôle à 24–48 h ----
subitem("FT16-009", "Créatinine 138 µmol/l (DFG estimé 31 ml/min/1,73 m²)",
        "Créatinine 98 µmol/l (DFG estimé 50 ml/min/1,73 m², CKD-EPI 2021), diurèse conservée")
subitem("FT16-009", "chez une patiente âgée en insuffisance rénale sous acétazolamide : effet attendu de l'inhibition de l'anhydrase carbonique, majoré par l'âge et la fonction rénale.",
        "chez une patiente âgée, à fonction rénale modérément réduite (DFGe 50 ml/min/1,73 m²), sous acétazolamide : effet attendu de l'inhibition de l'anhydrase carbonique, majoré par l'âge et la fonction rénale.")
subitem("FT16-009", "appelle à la prudence chez le sujet âgé insuffisant rénal", "appelle à la prudence chez le sujet âgé à fonction rénale altérée")
subitem("FT16-009", "la toxicité chez une insuffisante rénale", "la toxicité chez une patiente âgée à fonction rénale réduite")
subitem("FT16-009", "l'insuffisance rénale réduit l'élimination du médicament", "la réduction de la fonction rénale ralentit l'élimination du médicament")
d = D("FT16-009")
d["cs"] = ("Arrêt de l'acétazolamide ; chlorure de potassium per os 30 mmol/j en 2 à 4 prises (bas de la dose préventive de l'AIPS, 30–50 mmol/j, prévue pour les diurétiques et la digitalisation, "
           "et non la dose corrective de 70–100 mmol/j, vu le DFGe à 50 ml/min), sous réserve d'une diurèse conservée et d'une kaliémie < 5,0 mmol/l ; "
           "kaliémie et créatinine contrôlées à 12 heures puis à 24 heures, avec arrêt du potassium si la kaliémie dépasse 4,5 mmol/l ; "
           "pas de potassium retard si le DFGe est inférieur à 45 ml/min ou en cas d'oligurie (l'AIPS cite l'insuffisance rénale comme contre-indication) ; "
           "gazométrie et électrolytes ; avis ophtalmologique pour adapter le traitement hypotenseur (collyres, chirurgie anticipée).")
d["src"] = [s for s in d["src"] if not s[1].startswith("Wenn die tägliche Kaliummenge")] + [
 ("Swissmedic, information professionnelle (AIPS) — chlorure de potassium 10 mmol, posologie",
  "Als vorbeugende Therapie bei Digitalisierung und bei Saluretika-Behandlung werden 30–50 mmol Kalium pro Tag verabreicht.", "aips_kcl.txt"),
 ("Swissmedic, information professionnelle (AIPS) — chlorure de potassium 10 mmol, contre-indications",
  "Hyperkaliämie, Niereninsuffizienz, Oligurie.", "aips_kcl.txt")]

# ---- FT16-003 : Van Gelder en source primaire, plus de site tiers ----
d = D("FT16-003")
d["src"] = [s for s in d["src"] if s[2] != "esc2024_af_opicalc.txt"]
d["src"].insert(2, (ESC24, "Observational studies suggest that thromboembolic risk is elevated in AFL.", "esc2024_af_vangelder.txt"))
d["src"].insert(3, (ESC24, "clinicians and patients should use the CHA 2 DS 2 -VA score to assist in decisions on OAC therapy", "esc2024_af_vangelder.txt"))
subitem("FT16-003", "l'ESC 2024 recommande une anticoagulation orale au long cours.",
        "l'ESC 2024 retient ce score pour décider de l'anticoagulation (seuil ≥ 2, § 6 et tableau 30 du flutter) : anticoagulation orale au long cours.")

# ---- FT16-013 : Hemphill 2015, cible tensionnelle chiffrée ----
subitem("FT16-013", "PA 224/122 mmHg", "PA 204/112 mmHg")
d = D("FT16-013")
d["cs"] = ("Protection des voies aériennes (intubation), scanner cérébral natif immédiat, admission aux soins intensifs ou en unité neurovasculaire, "
           "baisse de la pression artérielle systolique à 140 mmHg par voie intraveineuse (PAS initiale 150–220 mmHg : cible sûre selon l'AHA 2015, classe I A) ; "
           "avis neurochirurgical en cas d'hydrocéphalie ; information précoce de la famille sur un pronostic réservé.")
d["src"] = [(JANG if s[0].startswith("Jang JH") else s[0], s[1], s[2]) for s in d["src"]] + [
 (AHA15, "Rapid neuroimaging with CT or MRI is recommended to distinguish ischemic stroke from ICH", "hemphill_ich_2015.txt"),
 (AHA15, "acute lowering of SBP to 140 mm Hg is safe (Class I; Level of Evidence A)", "hemphill_ich_2015.txt")]
d["pp"]["D"] = d["pp"]["D"].rstrip() + " La cible est de 140 mmHg de PAS, mais seulement après l'imagerie."

# ---- mineurs ----
subitem("FT16-017", "Bilan d'entrée : K⁺ 3,2 mmol/l", "Bilan d'entrée : créatinine 58 µmol/l (DFGe > 90 ml/min/1,73 m²), K⁺ 3,2 mmol/l")
subitem("FT16-017", "potassium 2 à 4 mmol/kg/j (76 à 152 mmol/j)", "potassium 2 à 4 mmol/kg/j (76 à 152 mmol/j ; NICE), selon la kaliémie et la fonction rénale")
subitem("FT16-002", "à Staphylococcus aureus sensible à la méticilline.", "à Staphylococcus aureus sensible à la méticilline, avec bactériémie.")
subitem("FT16-002", "chez une femme âgée, dénutrie et en insuffisance rénale,", "chez une femme âgée, dénutrie (clairance estimée à 36 ml/min),")
d = D("FT16-020")
d["pp"]["A"] = d["pp"]["A"].rstrip() + " L'AIPS, référence suisse, prévoit 10 mg IV dès un INR ≥ 9."

# libellé de source : institution sans ville
for _d in P1.ITEMS:
    _d["src"] = [(sub(a, "medizinische Qualitätskontrolle, Zurich)", "medizinische Qualitätskontrolle)"), b, c) for a, b, c in _d["src"]]
