# -*- coding: utf-8 -*-
# F tour16 vague01 — corrections après CONTRE_AUDIT_V3 (08.12.2026) : 7 mineurs
# FT16-009 (×3), FT16-003, FT16-013 (×2), FT16-017.
import build_f16_p1 as P1
from build_f16_p4 import D, sub, subitem

ESC24S = "Diaporama officiel ESC 2024 — 2024 ESC Guidelines for the management of atrial fibrillation, Van Gelder IC et al., Eur Heart J 2024;45:3314-414, doi:10.1093/eurheartj/ehae176, recommandations pour la prévention des thromboembolies dans le flutter atrial"
AHA22 = "Greenberg SM et al., 2022 Guideline for the Management of Patients With Spontaneous Intracerebral Hemorrhage, Stroke 2022;53:e282-e361, doi:10.1161/STR.0000000000000407 (diaporama AHA Clinical Update)"

# ---- FT16-009 (m-F1, m-F2, lecture) ----
d = D("FT16-009")
d["cs"] = ("Arrêt de l'acétazolamide ; chlorure de potassium per os 30 mmol/j (bas de la dose préventive de l'AIPS, 30–50 mmol/j, prévue pour les diurétiques et la digitalisation, "
           "et non la dose corrective de 70–100 mmol/j, vu le DFGe à 50 ml/min), sous réserve d'une diurèse conservée ; kaliémie et créatinine contrôlées à 12 heures puis à 24 heures, "
           "avec arrêt du potassium si la kaliémie atteint 5,0 mmol/l (limite supérieure de la normale selon l'AIPS : 3,5–5 mmol/l) ; "
           "éviter le potassium à libération prolongée, dont l'AIPS cite l'insuffisance rénale parmi les contre-indications, sans seuil chiffré de DFGe ; à DFGe 50, dose prudente et surveillance rapprochée ; "
           "gazométrie et électrolytes ; avis ophtalmologique pour adapter le traitement hypotenseur (collyres, chirurgie anticipée).")
subitem("FT16-009", "Acétazolamide, insuffisance rénale, acidose hyperchlorémique avec hypokaliémie",
        "Acétazolamide, fonction rénale modérément réduite (DFGe 50), acidose hyperchlorémique avec hypokaliémie")
d["src"] = d["src"] + [
 ("Swissmedic, information professionnelle (AIPS) — chlorure de potassium 10 mmol, concentrations plasmatiques",
  "Bei gesunden Erwachsenen liegt die Kaliumkonzentration im Plasma im Bereich 3,5–5 mmol/Liter.", "aips_kcl.txt")]

# ---- FT16-003 (m-F3) ----
subitem("FT16-003", "l'ESC 2024 retient ce score pour décider de l'anticoagulation (seuil ≥ 2, § 6 et tableau 30 du flutter) : anticoagulation orale au long cours.",
        "elle est à risque thromboembolique élevé : l'ESC 2024 recommande l'anticoagulation orale dans le flutter à risque thromboembolique élevé (diaporama officiel, tableau 30, classe I B) ; pour la fibrillation atriale, un CHA₂DS₂-VA ≥ 2 définit ce risque (§ 6). Anticoagulation orale au long cours.")
d = D("FT16-003")
d["src"] = d["src"] + [
 (ESC24S, "Oral anticoagulation is recommended in patients with atrial flutter at elevated thromboembolic risk to prevent ischaemic stroke and thromboembolism.", "esc2024_af_diaporama.txt"),
 ("Diaporama officiel ESC 2024 — 2024 ESC Guidelines for the management of atrial fibrillation, Van Gelder IC et al., Eur Heart J 2024;45:3314-414, doi:10.1093/eurheartj/ehae176, recommandations sur le risque thromboembolique de la fibrillation atriale",
  "A CHA2DS2-VA score of 2 or more is recommended as an indicator of elevated thromboembolic risk for decisions on initiating oral anticoagulation.", "esc2024_af_diaporama.txt")]

# ---- FT16-013 (m-F4, m-F5) ----
subitem("FT16-013", "tétraparésie, PA 224/122, naloxone inefficace", "tétraparésie, PA 204/112, naloxone inefficace")
d = D("FT16-013")
d["cs"] = ("Protection des voies aériennes (intubation), scanner cérébral natif immédiat, admission aux soins intensifs ou en unité neurovasculaire ; "
           "cible de PAS 140 mmHg (plage 130–150), sans descendre sous 130 mmHg, par voie intraveineuse et titrée : l'AHA/ASA 2022 (Greenberg) classe cette baisse en 2b pour une hémorragie légère à modérée avec PAS 150–220 mmHg ; "
           "ici GCS 5, forme sévère, où la sécurité et l'efficacité d'une baisse intensive ne sont pas bien établies ; "
           "avis neurochirurgical en cas d'hydrocéphalie ; information précoce de la famille sur un pronostic réservé.")
d["src"] = [s for s in d["src"] if s[2] != "hemphill_ich_2015.txt"] + [
 (AHA22, "Obtain rapid CT or MRI to confirm the diagnosis of spontaneous ICH", "aha_ich_2022_greenberg.txt"),
 (AHA22, "In ICH of mild to moderate severity presenting with SBP between 150 and 220 mmHg, acute lowering of SBP to a target of 140 mmHg with the goal of maintaining in the range of 130 to 150 mmHg is safe and may be reasonable. (2b)", "aha_ich_2022_greenberg.txt"),
 (AHA22, "If presenting with large or severe ICH or those requiring surgical decompression, the safety and efficacy of intensive BP lowering are not well established. (2b)", "aha_ich_2022_greenberg.txt")]
d["pp"]["D"] = d["pp"]["D"].replace(" La cible est de 140 mmHg de PAS, mais seulement après l'imagerie.", "")

# ---- FT16-017 (m-F6) ----
subitem("FT16-017", "créatinine 58 µmol/l (DFGe > 90 ml/min/1,73 m²)", "créatinine 58 µmol/l (DFGe ≈ 88 ml/min/1,73 m², CKD-EPI 2021)")
