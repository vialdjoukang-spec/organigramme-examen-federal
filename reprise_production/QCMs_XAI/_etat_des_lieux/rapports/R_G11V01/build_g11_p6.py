# -*- coding: utf-8 -*-
# G tour11 vague01 — corrections après CONTRE_AUDIT_V2 (08.12.2026) :
# majeurs GT11-014, 007, 004 ; mineurs GT11-002, 008, 010, 012, 015.
import build_g11_p1 as P1
from build_g11_p5 import D, sub, subitem

# ---- GT11-014 : stérilet au cuivre (plus d'interaction avec une contraception hormonale) ----
subitem("GT11-014", "Elle prend une contraception œstroprogestative et souhaite éviter",
        "Elle porte un stérilet au cuivre et souhaite éviter")
subitem("GT11-014", " ; il réduit aussi l'efficacité de la contraception hormonale.", ".")
subitem("GT11-014", "interaction du pitolisant avec la contraception hormonale à discuter (AIPS).",
        "contraception non hormonale pendant le traitement et jusqu'à 21 jours après (AIPS : le pitolisant peut réduire l'efficacité des contraceptifs hormonaux) ; le stérilet au cuivre répond à cette exigence.")
subitem("GT11-014", "puis jusqu'à 36 mg/j au maximum.",
        "puis jusqu'à 36 mg/j au maximum. Le stérilet au cuivre est une méthode non hormonale : il n'est pas concerné par la réduction d'efficacité des contraceptifs hormonaux décrite par l'AIPS.")
D("GT11-014")["src"] += [
 ("Swissmedic, information professionnelle (AIPS) — pitolisant, contraception", "Pitolisant kann die Wirksamkeit von hormonellen Kontrazeptiva reduzieren.", "aips_pitolisant.txt"),
 ("Swissmedic, information professionnelle (AIPS) — pitolisant, contraception", "mindestens bis zu 21 Tagen nach der Behandlung eine zuverlässige Verhütungsmethode anwenden", "aips_pitolisant.txt")]

# ---- GT11-007 : profil à risque très élevé, calcul SCORE2 vérifiable ----
subitem("GT11-007", "et a cessé de fumer à 58 ans ; LDL-cholestérol 4,3 mmol/l, sans traitement.",
        "et fume 15 cigarettes par jour. Cholestérol total 7,0 mmol/l, HDL-cholestérol 1,1 mmol/l, sans traitement.")
subitem("GT11-007", "PA 146/88 mmHg", "PA 168/94 mmHg")
subitem("GT11-007", "Risque cardiovasculaire à 10 ans selon SCORE2 : très élevé.",
        "Risque cardiovasculaire à 10 ans selon SCORE2 (région à bas risque, dont la Suisse) : 11,8 %.")
d = D("GT11-007")
d["pj"] = d["pj"].rstrip() + (" Calcul SCORE2 (femme de 63 ans, fumeuse, PAS 168 mmHg, cholestérol total 7,0 et HDL 1,1 mmol/l, sans diabète) : "
   "somme linéaire pondérée 1,876 ; risque non calibré 13,7 % ; recalibré pour la région à bas risque 11,8 %. "
   "Entre 50 et 69 ans, un risque ≥ 10 % est « très élevé » : l'avis cardiologique précède donc tout THM.")
d["cs"] = d["cs"].replace("prise en charge de la pression artérielle et du LDL-cholestérol", "sevrage tabagique, prise en charge de la pression artérielle et du cholestérol")
d["src"].append(("ESC, SCORE2 (Eur Heart J 2021, coefficients de la correction ehab761), seuils d'âge 50–69 ans repris par le paquet R RiskScorescvd", "50 - 69 years | <5% | 5 to <10% | =>10%", "score2_rdrr_riskscorescvd.txt"))

# ---- GT11-004 : argument du thiamazole d'après les sources ----
subitem("GT11-004", "L'atteinte hépatique n'empêche pas l'antithyroïdien : le thiamazole est la molécule préférée quand l'atteinte est modérée.",
        "L'atteinte hépatique ne doit pas retarder l'antithyroïdien (thiamazole ou propylthiouracile, JTA/JES 2016) : une bilirubine ≥ 3 mg/dl (51 µmol/l ; ici 52 µmol/l) signe un mauvais pronostic et impose de chercher la cause de l'atteinte hépatique. L'AIPS du carbimazole demande de la prudence en insuffisance hépatique légère à modérée et le contre-indique si elle est sévère.")
d = D("GT11-004")
d["pp"]["d"] = ("Faux : la JTA/JES 2016 recommande d'administrer l'antithyroïdien (thiamazole ou propylthiouracile) sans attendre ; la bilirubine ≥ 3 mg/dl (51 µmol/l) signe un mauvais pronostic "
                "et impose de chercher la cause de l'atteinte hépatique ; l'AIPS du carbimazole demande de la prudence si l'insuffisance hépatique est légère à modérée.")
d["cs"] = d["cs"].rstrip().rstrip(".") + " ; bilan hépatique répété et recherche de la cause de l'atteinte hépatique (prudence avec le carbimazole ; contre-indication si insuffisance hépatique sévère)."
JTA = "Japan Thyroid Association/Japan Endocrine Society, 2016 Guidelines for the management of thyroid storm, Endocr J 2016;63:1025-64"
d["src"] += [
 (JTA, "ATDs, either MMI or PTU, should be administered", "jta_storm_2016.txt"),
 (JTA, "The nationwide surveys showed that patient prognosis is worse when total bilirubin levels are ≥ 3.0 mg/dL.", "jta_storm_2016.txt"),
 ("Swissmedic, information professionnelle (AIPS) — carbimazole 5 mg, mises en garde", "Carbimazol bei Patienten mit leichter bis mässiger Leberinsuffizienz (Child Pugh A und B) nur mit Vorsicht", "aips_carbimazole.txt"),
 ("Swissmedic, information professionnelle (AIPS) — carbimazole 5 mg, contre-indications", "Schwere Leberinsuffizienz.", "aips_carbimazole.txt")]

# ---- mineurs ----
subitem("GT11-002", " (prise en charge par l'assurance obligatoire)", "")
subitem("GT11-012", " (prise en charge LAMal sur prescription)", "")
subitem("GT11-015", " (remboursés sous conditions)", "")
subitem("GT11-010", "Une transfusion augmente encore la viscosité ; si elle est indispensable, elle est différée ou réalisée prudemment après la plasmaphérèse.",
        "Une transfusion est à différer ou à réaliser avec prudence ; elle ne remplace pas la plasmaphérèse.")
subitem("GT11-010", "transfusion différée ;", "transfusion différée ou prudente ;")
subitem("GT11-008", "Son usage est hors indication en Suisse, ce qui impose d'informer la patiente.",
        "Son usage est hors indication en Suisse (l'AIPS du létrozole ne mentionne que le cancer du sein de la femme ménopausée et contre-indique le médicament pendant la grossesse), ce qui impose d'informer la patiente.")
D("GT11-008")["src"] += [
 ("Swissmedic, information professionnelle (AIPS) — létrozole 2,5 mg, indications", "Adjuvante Behandlung von postmenopausalen Frauen mit frühem Mammakarzinom", "aips_letrozole.txt"),
 ("Swissmedic, information professionnelle (AIPS) — létrozole 2,5 mg, grossesse", "während Schwangerschaft und Stillzeit kontraindiziert", "aips_letrozole.txt")]
