# Rapport — F tour16 vague01 (FT16-001 à 020)

- Fichier : `F/tour16/vague01_qcm.json` — sha256 `ed0c744937bca3f131429f47b889f90315f9c951cf533ed553e37e506146df0a` (v4, corrigée après CONTRE_AUDIT_V3 ; v3 `3601fabd…` sauvegardée dans `sauvegarde_20261208_1800/` ; v2 `1ad81765…` sauvegardée dans `sauvegarde_20261208_1735/` ; v1 dans `sauvegarde_20261208_1705/`) (v2, corrigée après contre-audit ; v1 `54cccc7d…0037` sauvegardée dans `sauvegarde_20261208_1705/`)
- Rédigé le 08.12.2026, 16:52 ; corrigé le 08.12.2026, 17:22, 17:42 puis 18:02 (heure de Zurich). Contre-audit v1 : `CA_F16V01/CONTRE_AUDIT.md` (bloquant). v4 non contre-auditée (contre-audit v3 : VALIDÉ AVEC RÉSERVES, 7 mineurs). Non publiée ; poussée sur la branche `qcm-g11v01-f16v01-20261208` (PR normale vers `reprise-production-20261207`, sans fusion).
- Construction : `build_f16_p1.py`, `build_f16_p2.py`, puis remplacements `build_f16_p3.py` (anti-clone v1 : 12 BLOQUANT) et `build_f16_p4.py` (contre-audit) ; agrégateur `items_f16.py` ; assembleur `/workspace/Leona__Reprise_QCM/outils/assembler.py`.

## Corrections après CONTRE_AUDIT_V3 (08.12.2026, 18:02) — verdict « VALIDÉ AVEC RÉSERVES », 7 mineurs, sha 7801e311…

Sauvegarde préalable : `sauvegarde_20261208_1800/`. Construction : `build_f16_p6.py` (importé par `items_f16.py`). G11 validé par le contre-audit v3, non modifié.

| id | écart | correction |
|---|---|---|
| FT16-009 | m-F1 seuil « DFGe < 45 » attribué à l'AIPS | seuil supprimé : « éviter le potassium à libération prolongée, dont l'AIPS cite l'insuffisance rénale parmi les contre-indications, sans seuil chiffré de DFGe ; à DFGe 50, dose prudente et surveillance rapprochée ». |
| FT16-009 | m-F2 deux seuils de kaliémie (5,0 et 4,5) | un seul seuil : « arrêt du potassium si la kaliémie atteint 5,0 mmol/l (limite supérieure de la normale selon l'AIPS : 3,5–5 mmol/l) », citation AIPS ajoutée ; « en 2 à 4 prises » retiré (l'AIPS ne l'exige qu'au-delà de 30 mmol/j). |
| FT16-009 | lecture_examen « insuffisance rénale » | « Acétazolamide, fonction rénale modérément réduite (DFGe 50), acidose hyperchlorémique avec hypokaliémie : arrêter l'acétazolamide. » |
| FT16-003 | m-F3 Table 30 absente ; « seuil ≥ 2 » attribué au tableau 30 | diaporama officiel ESC 2024 ajouté (`sources/esc2024_af_diaporama.txt`, copie SlideShare du diaporama officiel) ; 2 citations : « Oral anticoagulation is recommended in patients with atrial flutter at elevated thromboembolic risk… » et « A CHA2DS2-VA score of 2 or more is recommended as an indicator of elevated thromboembolic risk… ». PJ : « elle est à risque thromboembolique élevé : l'ESC 2024 recommande l'anticoagulation orale dans le flutter à risque thromboembolique élevé (diaporama officiel, tableau 30, classe I B) ; pour la fibrillation atriale, un CHA₂DS₂-VA ≥ 2 définit ce risque (§ 6) ». |
| FT16-013 | m-F4 lecture_examen PA 224/122 | « PA 204/112 ». |
| FT16-013 | m-F5 source 2015 dépassée | Hemphill 2015 retiré des sources ; Greenberg 2022 (Stroke 2022, doi:10.1161/STR.0000000000000407) ajouté via le diaporama AHA Clinical Update (`sources/aha_ich_2022_greenberg.txt`, 3 citations : CT ou IRM rapide, classe 1 ; baisse de la PAS à 140 mmHg, plage 130–150, 2b ; forme volumineuse ou sévère, 2b). Conduite : « cible de PAS 140 mmHg (plage 130–150), sans descendre sous 130 mmHg … classe cette baisse en 2b pour une hémorragie légère à modérée … ; ici GCS 5, forme sévère, où la sécurité et l'efficacité d'une baisse intensive ne sont pas bien établies ». |
| FT16-017 | m-F6 « DFGe > 90 » faux | « DFGe ≈ 88 ml/min/1,73 m² (CKD-EPI 2021) » (recalculé : 87,7). |

Contrôles (08.12.2026, 18:02, banque à jour) : assembleur 0 erreur (citations verbatim comprises) ; ratio clé/distracteur max 1,13 (FT16-003) ; lettres DAECABCEDBADE ; K′ positions [4,3,3,4] ; verifier_items 0 signalement ; controle_75 0 erreur de règle (avertissement « jsonschema absent » seul) ; marques et villes 0 ; anti-clone 0 BLOQUANT, 9 A_RELIRE, max 0,489 (FT16-004 / OT2-039, nœud 0,09).

Réserves restantes : les copies du diaporama ESC 2024 (SlideShare) et du diaporama AHA (AHA Clinical Update, adapté de Greenberg 2022) sont des diaporamas, pas le texte intégral des recommandations ; la formulation 2b est celle du diaporama AHA. FT16-009 : le seuil d'arrêt K⁺ 5,0 est la limite supérieure de la normale de l'AIPS, pas une consigne d'arrêt explicite.

## Corrections après CONTRE_AUDIT_V2 (08.12.2026, 18:10) — verdict « VALIDÉ AVEC RÉSERVES », sha befbff73…

Sauvegarde préalable : `sauvegarde_20261208_1735/`. Construction : `build_f16_p5.py` (importé par `items_f16.py`). Aucun majeur ne subsiste ; réserves de source ci-dessous.

| id | écart | correction |
|---|---|---|
| FT16-009 | majeur : KCl chez une insuffisante rénale | créatinine 138 → 98 µmol/l (DFGe ≈ 50 ml/min/1,73 m², CKD-EPI 2021, diurèse conservée) ; « insuffisante rénale » retiré. Conduite : KCl per os 30 mmol/j en 2 à 4 prises (bas de la dose préventive AIPS 30–50 mmol/j, non la dose corrective de 70–100 mmol/j), kaliémie et créatinine à 12 h puis 24 h, arrêt si K⁺ > 4,5 ; pas de potassium retard si DFGe < 45 ou oligurie ; plus de contrôle à 24–48 h. Citations AIPS : dose préventive et contre-indication « Niereninsuffizienz ». |
| FT16-003 | source tierce | citation du site tiers remplacée par Van Gelder 2024 (doi:10.1093/eurheartj/ehae176) : `sources/esc2024_af_vangelder.txt` (2 citations : risque thromboembolique élevé dans le flutter ; usage du CHA₂DS₂-VA). |
| FT16-013 | cible tensionnelle, source | Hemphill, Stroke 2015 (doi:10.1161/STR.0000000000000069) : 2 citations (neuro-imagerie rapide, classe I A ; baisse de la PAS à 140 mmHg, classe I A). PA 224/122 → 204/112 mmHg pour rester dans la plage 150–220 de la recommandation ; conduite chiffrée « PAS à 140 mmHg » ; Jang, J Korean Med Sci 2011;26:100-7. |
| FT16-017 | m-F1 | créatinine 58 µmol/l ajoutée ; potassium « selon la kaliémie et la fonction rénale » (NICE). |
| FT16-002 | m-F2 | « clairance estimée à 36 ml/min (dénutrition) » au lieu d'insuffisance rénale ; bactériémie ajoutée (AIPS 4–6 g/j dans la septicémie). |
| FT16-020 | m-F4 | pp A : « l'AIPS, référence suisse, prévoit 10 mg IV dès un INR ≥ 9 ». |
| FT16-004 | m-F3 | arbitrage vs OT2-039 (0,489 ; nœud 0,09) : gardé ; thèmes cliniques distincts, score porté par le vocabulaire commun. |
| FT16-019, FT16-001 | m-F5, m-F6 | déjà conformes, sans changement. |

Réserves restantes (sources) :
1. FT16-003 : les recommandations 6 et 30 de l'ESC 2024 (seuil CHA₂DS₂-VA ≥ 2, classe I ; flutter classe I B) ne figurent pas verbatim dans la copie obtenue (texte de l'éditeur tronqué par l'outil de lecture) ; seules les phrases du § 3.6 et du § 6 sont citées. Le seuil reste exact selon les tables de recommandation, mais non cité verbatim.
2. FT16-013 : le texte AHA 2015 est la copie du manuscrit accepté (transcription tierce, studyres.com), pas le PDF de l'éditeur ; la recommandation sur la PAS (150–220 → 140 mmHg, classe I A) est confirmée par le résumé de Medscape du 29.05.2015, la phrase de neuro-imagerie n'a pas été recoupée ailleurs.
3. FT16-009 : l'AIPS du chlorure de potassium liste « Niereninsuffizienz » en contre-indication sans seuil ; le choix d'une dose préventive à DFGe ≈ 50, avec arrêt de sécurité, reste un jugement clinique documenté et à confirmer (la dose préventive de l'AIPS vise les diurétiques et la digitalisation).

Contrôles (08.12.2026, 18:10, banque à jour) : assembleur 0 erreur (citations verbatim ; ratio max 1,13 FT16-003 ; lettres DAECABCEDBADE ; K′ positions [4,3,3,4]) ; verifier_items 0 signalement ; controle_75 0 erreur de règle (avertissement « jsonschema absent » seul) ; scan des marques et villes : 0 ; anti-clone : 0 BLOQUANT, 9 A_RELIRE, maximum 0,489 (FT16-004 / OT2-039, nœud 0,09). Rapport `anti_clone_F16V01.json`.

## Corrections après contre-audit CA_F16V01 (08.12.2026, 17:22)

Sauvegarde préalable : `sauvegarde_20261208_1705/` (JSON v1, build p1–p3, items_f16, rapport, brief, copie du JOURNAL).

Items modifiés (à contre-auditer de façon ciblée) :

| id | écart | correction |
|---|---|---|
| FT16-001 | C1 dose de bicarbonate | poids 62 kg et déficit de base 13 mmol/l ajoutés ; affirmation b : bicarbonate 8,4 % ≈ 80 ml d'abord (moitié de 13 × 62 × 0,2 ≈ 160 mmol), puis selon la gazométrie ; 3 citations AIPS bicarbonate 8,4 %. |
| FT16-003 | M1 BLOQUANT F02-001 (0,481) | réécrit : femme de 71 ans, diabétique, 64 kg ; clé « ablation d'emblée, puis apixaban 5 mg matin et soir maintenu après l'ablation » ; CHA₂DS₂-VA 2 ; ESC 2019 (anticoagulation du flutter = FA), ESC 2024 (anticoagulation au long cours si score ≥ 2), AIPS apixaban (critères de réduction absents). F02-001 : 0,396 (nœud 0,16). |
| FT16-004 | M4 doublon OT2-025 | réécrit : handballeuse de 24 ans, ondes T négatives V1–V4 sans sus-décalage de J ; clé écho + IRM + effort + Holter 24 h (critères 2017, 3 citations). Plus proche : OT2-039 0,48 (nœud 0,09) : adolescent de 15 ans à motif juvénile, décision inverse ; contraste voulu, gardé. |
| FT16-011 | M2 doublon OT4-027, PFC adulte | réécrit : nourrisson de 5 semaines, 4,2 kg, saignement malgré deux doses orales, selles décolorées, bilirubine conjuguée ; clé vitamine K1 1 mg IV + échographie hépatobiliaire + hépatologie pédiatrique ; AIPS pédiatrique (prophylaxie orale insuffisante en cholestase ; 1 mg IV) ; Dani, Ital J Pediatr 2015 (3 citations). Plus de PFC. Plus proche : FT10-028 0,289. |
| FT16-013 | M3 doublon FT5-099, EyeWiki | nouvelle cible « myosis bilatéral serré » : hémorragie protubérantielle (coma, pupilles punctiformes, tétraparésie, naloxone inefficace) ; clé scanner natif urgent ; Jang et al. (PMC3012832) et AIPS naloxone. EyeWiki abandonné. Plus proche : FT6-018 0,173. |
| FT16-002 | M5 relais | poids 44 kg ; créatinine 78 µmol/l (clairance ≈ 36 ml/min) ; clé « relais par céfazoline 2 g IV toutes les 8 heures » ; AIPS céfazoline (4–6 g/j ; 35–54 ml/min : dose normale, intervalle ≥ 8 h). |
| FT16-009 | M5 KCl | KCl per os 30–50 mmol/j en 2–4 prises (dose corrective AIPS 70–100 mmol/j réduite, DFG 31), kaliémie à 24–48 h ; 2 citations AIPS KCl. |
| FT16-006 | m1 risque élevé | citation de la légende de la carte thermique KDIGO (« Orange: high risk ») ; explication complétée. |
| FT16-019 | m2, m3 | odeur d'ail sourcée (manuel professionnel, révision 2025) ; atropine 2–5 mg IV toutes les 5–15 min dans la conduite ; citation sans marque. |
| FT16-020 | m3 | citation AIPS sans marque (« 10 mg i.v. plus Prothrombin-Komplex 60 IU/kg KG i.v. »). |
| FT16-017 | m4 électrolytes | poids 38 kg ; K 2–4 mmol/kg/j (76–152), P 0,3–0,6 (11–23), Mg 0,2 IV (≈ 8) ou 0,4 per os ; 10 kcal/kg ≈ 380 kcal/j ; citation NICE CG32. |
| FT16-016 | m5 | « substituts nicotiniques » non dosés retirés (conseil structuré). |
| tous | marques | fichiers de sources renommés en génériques (aips_phytomenadione, aips_phytomenadione_ped, aips_obidoxime, aips_phenprocoumone) ; scan final : 0 marque ni fabricant dans le JSON. |

Arbitrage m6 (FT16-002 / FT6-069, 0,437, nœud 0,18) : gardé. Même diagnostic (acidose pyroglutamique) mais FT16-002 porte sur la conduite immédiate (arrêt du paracétamol et relais antistaphylococcique dosé), FT6-069 sur la reconnaissance ; clé et nœud différents.

Contrôles v2 (08.12.2026, 17:20, banque à jour : G/tour9 du 16:44, F/tour9 du 16:59) :
- Assembleur : 0 erreur (citations verbatim y compris les nouvelles, ratio clé ≤ 1,15 — maximum 1,13 —, lettres DAECABCEDBADE, K′ [4,3,3,4]/7).
- verifier_items : 0 signalement.
- controle_75 (rejeu) : 0 erreur de règle ; seul l'avertissement « jsonschema absent ».
- Anti-clone : 0 BLOQUANT, 9 A_RELIRE, 11 OK ; maximum 0,48 (FT16-004 / OT2-039, nœud 0,09). Passage intermédiaire : FT16-003 à 0,532 (nœud 0,299) contre F02-001, clé reformulée → 0,396. Rapport : `anti_clone_F16V01.json` (écrasé par la v2).

## Items

| id | ssp | format | clé | cible_nom | nœud | discipline |
|---|---|---|---|---|---|---|
| FT16-001 | F201 | K′ | −+−+ | D-Lactate (traitement de l'épisode) | traitement | gastro-entérologie |
| FT16-002 | F201 | A | D | Oxoproline (paracétamol + flucloxacilline) | iatrogenie | toxicologie/néphrologie |
| FT16-003 | F107 | A | A | flutter auriculaire (ablation + apixaban au long cours, CHA₂DS₂-VA 2) | traitement | cardiologie |
| FT16-004 | F107 | A | E | sportif (inversion des ondes T V1–V4 après 16 ans) | examen | médecine du sport/cardiologie |
| FT16-005 | F116 | K′ | +−+− | rupture kyste de Baker | diagnostic | angiologie |
| FT16-006 | F224 | A | C | sévère > 300 mg/g (classement G2A3) | diagnostic | néphrologie |
| FT16-007 | F209 | A | A | OU glycémie aléatoire ≥ 11,1 mmol/l + symptômes | diagnostic | endocrinologie |
| FT16-008 | F209 | A | B | Anémie hémolytique (HbA1c faussement basse) | diagnostic | endocrinologie/hématologie |
| FT16-009 | F201 | A | C | acétazolamide (acidose hyperchlorémique) | iatrogenie | gériatrie/néphrologie |
| FT16-010 | F225 | K′ | ++−− | Pseudo-thrombopénie à l'EDTA (sous héparine) | diagnostic | hématologie/laboratoire |
| FT16-011 | F203 | A | E | déficit sévère vit K (révélant une cholestase néonatale) | diagnostic | pédiatrie/hépatologie |
| FT16-012 | F203 | A | D | transfusion massive (TXA au-delà de 3 h) | abstention | traumatologie/anesthésie |
| FT16-013 | F112 | A | B | myosis bilatéral serré (hémorragie protubérantielle) | diagnostic | neurologie/urgences |
| FT16-014 | F112 | K′ | +−+− | mort cérébrale (directives ASSM) | ethique_droit | soins intensifs/médecine légale |
| FT16-015 | F110 | K′ | −−++ | shunt intrapulmonaire (sévérité du SHP, greffe) | pronostic | hépatologie/pneumologie |
| FT16-016 | F111 | A | A | (3) Dysphonie / aphonie (œdème de Reinke) | prevention | ORL |
| FT16-017 | F108 | K′ | −+−+ | dénutrition du sujet âgé (renutrition) | prevention | gériatrie/nutrition |
| FT16-018 | F115 | K′ | +−−+ | coma myxœdémateux | traitement | endocrinologie/soins intensifs |
| FT16-019 | F113 | A | D | (5) Odeur d'ail = organophosphorés / arsenic (obidoxime) | traitement | toxicologie |
| FT16-020 | F203 | A | E | surdosage AVK/AOD (INR ≥ 9 sans saignement) | iatrogenie | médecine interne |

Répartition : A 13, K′ 7. Lettres A : DAECABCEDBADE (A3 B2 C2 D3 E3), sans triplet ni cycle. K′ : positions vraies [4,3,3,4]/7, aucun ++++/−−−−. Clé strictement la plus longue : 2/13 (ratio maximal 1,13, FT16-003). Familles : F201 ×3, F203 ×3, autres ≤ 2. Disciplines : aucune > 3 ; hématologie au sens strict 2 (008 en partie, 010).

## Contrôles v1 (08.12.2026, 16:50 ; historique)

- Assembleur : 0 erreur (citations verbatim, cible_nom, nœud, 2 rappels, villes, marques, ids).
- verifier_items : 0 signalement (corrigés : 002 clé contenant « oxoproline », 014 d « obligatoire »).
- controle_75 (rejeu) : 0 erreur de règle (règle 50 corrigée sur 006 ; ouvertures âge-sexe-lieu complétées sur 001, 002, 009, 010, 013, 014, 015, 018, 019 ; « Claude Bernard-Horner » refusé comme mention de production, d'où le remplacement de 013). Seul reste l'avertissement « jsonschema absent ».
- Anti-clone : 0 BLOQUANT, 13 A_RELIRE, 7 OK ; maximum 0,494 (FT16-011 / OT4-027). Rapport : `anti_clone_F16V01.json`.
- Historique : v1 = 12 BLOQUANT (001, 005, 006, 007, 009, 010, 012, 013, 015, 016, 018, 019) contre FT6, FT13, FT14, FT15 et GT10 ; couverture_F du 06.12 périmée (FT15 avait déjà couvert plusieurs « trous »). Remplacés par changement de cible (007, 009, 013), d'angle (001, 006, 012, 015, 016, 019) ou de format (005, 010, 018).

Relecture des A_RELIRE (tous avec nœud < 0,32, donc recoupement surtout textuel ou sémantique) :
- 011 / OT4-027 (0,494) : nourrisson allaité, carence en vitamine K ; angle hémorragie intracrânienne + facteurs. Gardé, à juger.
- 004 / OT2-025 (0,489) : examen médico-sportif d'un footballeur ; ici bradycardie + BAV1 + voltage. Gardé.
- 013 / FT5-099 (0,481) : mydriase pharmacologique par collyre ; ici patch de scopolamine et test à la pilocarpine 1 %. Gardé, recoupement réel signalé.
- 003 (0,467), 005 (0,452), 002 (0,438), 006 (0,432), 015 (0,429), 012 (0,421), 020 (0,418), 014 (0,417), 008 (0,416), 017 (0,412) : thème voisin, clé ou angle différents. Gardés.

## Sources principales (copies dans sources/)

AIPS Swissmedic (miroir arzneimittelinfo.ch) : apixaban, acide acétylsalicylique 100 mg, acétazolamide, phytoménadione 10 mg/ml et pédiatrique, phenprocoumone, obidoxime. Suisse : ASSM (diagnostic de la mort), SGGG (non retenue après anti-clone), HUG (TVP), Onkopedia 2026 (thrombopénie), MQZH (pseudo-thrombopénie), gazette médicale 2023 (enrouement), Friedli 2018. International : ESC 2019 (TSV/flutter), critères ECG de l'athlète 2017, KDIGO 2012, ADA 2025, ETTG 2023, ILTS 2016, NICE CG32, consensus Society for Endocrinology (coma myxœdémateux), Kowlgi 2015 (D-lactate), Stewart 2024 (pyroglutamate), EyeWiki (anisocorie).

## Doutes et limites (v2)

- FT16-003 : la recommandation ESC 2024 citée est lue sur une reproduction (OpiCalc) ; le PDF ESC et la synthèse EHRA (escardio.org) ont renvoyé une page HTML ou un 403.
- FT16-013 : source de sémiologie = série de 281 cas (Jang et al.), pas de recommandation ; la conduite ne chiffre pas l'antihypertenseur (renvoi au protocole des hémorragies intracérébrales).
- FT16-019 : odeur d'ail sourcée par un manuel professionnel en ligne (extrait copié), non par une source suisse.
- FT16-009 : la réduction de la dose corrective de KCl (30–50 mmol/j) pour DFG 31 est un jugement clinique, non une phrase de l'AIPS.
- AIPS lues sur un miroir (arzneimittelinfo.ch), non sur swissmedicinfo.ch. Lues via WebFetch ou curl : Dani 2015, Jang 2011, manuel OP, OpiCalc.
- couverture_F.json date du 06.12 ; l'anti-clone a servi de garde-fou.
- v1 : points 011 (PFC adulte), 006 (risque élevé), 013 (EyeWiki), 019 (ail) résolus.
