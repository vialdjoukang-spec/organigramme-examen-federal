# Rapport — G tour11 vague01 (GT11-001 à 020)

- Fichier : `G/tour11/vague01_qcm.json` — sha256 `f0a58f5d517a2eb1445c5a2e2c37484a559a70f5712060f3924d4829d644f661` (v3, corrigée après CONTRE_AUDIT_V2 ; v2 `0002a205…` sauvegardée dans `sauvegarde_20261208_1735/` ; v1 dans `sauvegarde_20261208_1705/`) (v2, corrigée après contre-audit ; v1 `4281d1a5…fc2b` sauvegardée dans `sauvegarde_20261208_1705/`)
- Rédigé le 08.12.2026, 16:25 ; corrigé le 08.12.2026, 17:22 puis 18:10 (heure de Zurich). Contre-audit v1 : `CA_G11V01/CONTRE_AUDIT.md` (bloquant). v3 non contre-auditée (contre-audit v2 : VALIDÉ AVEC RÉSERVES). Non publiée ; poussée sur la branche `qcm-g11v01-f16v01-20261208` (PR normale vers `reprise-production-20261207`, sans fusion).
- Construction : `build_g11_p1.py`, `build_g11_p2.py`, puis remplacements `build_g11_p3.py` (anti-clone v1) et `build_g11_p4.py` (anti-clone v2), puis `build_g11_p5.py` (contre-audit) ; agrégateur `items_g11.py` ; assembleur `/workspace/Leona__Reprise_QCM/outils/assembler.py`.

## Corrections après CONTRE_AUDIT_V2 (08.12.2026, 18:10) — verdict « VALIDÉ AVEC RÉSERVES », sha 351e99ea…

Sauvegarde préalable : `sauvegarde_20261208_1735/`. Construction : `build_g11_p6.py` (importé par `items_g11.py`). Aucun majeur ne subsiste ; les mineurs sont tous traités.

| id | écart | correction |
|---|---|---|
| GT11-014 | majeur : interaction pitolisant–contraception hormonale | contraception œstroprogestative remplacée par un stérilet au cuivre (méthode non hormonale) ; clause « réduit l'efficacité de la contraception hormonale » retirée du distracteur modafinil ; conduite : contraception non hormonale pendant le traitement et 21 jours après ; 2 citations AIPS (fiabilité de la contraception, 21 jours). |
| GT11-007 | majeur : profil non « très élevé » | fumeuse de 63 ans (15 cigarettes/j), PA 168/94, cholestérol total 7,0 et HDL 1,1 mmol/l, sans diabète. SCORE2 (coefficients de la correction Eur Heart J, doi:10.1093/eurheartj/ehab761 ; femme, région à bas risque) : somme linéaire 1,876 ; non calibré 13,74 % ; recalibré 11,75 % ≈ 11,8 % ≥ 10 % → très élevé (50–69 ans). Calcul dans le pj et la vignette (11,8 %) ; sevrage tabagique ajouté. Seuils cités : `sources/score2_rdrr_riskscorescvd.txt`. Réserve : les coefficients ne figurent pas verbatim dans les sources copiées (copie tokenisée du paquet R) ; le calcul a été refait à part et reproduit 11,75 %. |
| GT11-004 | majeur : argument du thiamazole | « thiamazole préféré quand l'atteinte est modérée » retiré. Nouveau fondement : JTA/JES 2016 (« ATDs, either MMI or PTU, should be administered ») ; bilirubine ≥ 3 mg/dl (51 µmol/l ; ici 52) = mauvais pronostic et diagnostic différentiel de l'atteinte hépatique ; AIPS du carbimazole : prudence si insuffisance hépatique légère à modérée, contre-indication si sévère (4 citations ajoutées). |
| GT11-002 | m-G1 | « prise en charge par l'assurance obligatoire » supprimé. |
| GT11-008 | m-G2 | AIPS du létrozole (indication cancer du sein seule ; contre-indiqué pendant la grossesse) cité : `sources/aips_letrozole.txt`. |
| GT11-010 | m-G4 | pp B et conduite : transfusion « différée ou prudente », sans affirmation de viscosité non sourcée. |
| GT11-012, GT11-015 | m-G3 | « prise en charge LAMal » et « remboursés sous conditions » supprimés. |

Contrôles (08.12.2026, 18:10, banque à jour) : assembleur 0 erreur (citations verbatim comprises, ratio ≤ 1,15 : GT11-014 1,05 ; lettres BDEACCADBECA ; K′ +++−, −+−+, +−−+, −−+−) ; verifier_items 0 signalement ; controle_75 0 erreur de règle (avertissement « jsonschema absent » seul) ; scan des marques : 0 ; anti-clone : 0 BLOQUANT, 2 A_RELIRE (GT11-014 / GT7-004 0,423 ; GT11-016 / FT8-071 0,494, nœud 0,14 donc non bloquant, arbitrage inchangé). Rapport `anti_clone_G11V01.json`.

## Corrections après contre-audit CA_G11V01 (08.12.2026, 17:22)

Sauvegarde préalable : `sauvegarde_20261208_1705/` (JSON v1, build p1–p4, items_g11, rapport, brief).

Items modifiés (à contre-auditer de façon ciblée) :

| id | écart | correction |
|---|---|---|
| GT11-002 | M1 doublon GT9-019 | remplacé : homme de 81 ans, 74 kg, après hypoglycémie sévère sous gliclazide, DFGe 26 ; clé linagliptine 5 mg/j sans adaptation rénale ; distracteurs metformine (CI < 30), empagliflozine (effet glycémique nul < 30), gliclazide réduit, glibenclamide. Sources AIPS linagliptine, metformine, empagliflozine, gliclazide. GT9-019 : 0,334 (nœud 0,07). |
| GT11-007 | M2 doublon GT8-041 | remplacé : femme de 63 ans, 13 ans après la ménopause, SCORE2 très élevé, demande un THM « pour le cœur » ; K′ −+−+ (durée non limitée arbitrairement, risque accru après 60 ans, pas d'indication cardiovasculaire, avis cardiologique). SSGO n° 90 (4 citations). Plus proche : ST21-010 0,365. |
| GT11-015 | M3 recoupement GT10-098, m4 | remplacé : femme de 86 ans, 50 kg, isolée, édentée, pneumonie ; cible « isolement social/précarité/troubles dentaires » ; K′ −−+− sur les cibles ESPEN 2023 (27 kcal/kg/j ≈ 1350 kcal/j ; protéines 1,2–1,5 g/kg/j ; 0,8 seulement si DFGe < 30 ; support < 48 h, EFFORT −35 % de mortalité). Plus proche : FT16-017 0,259. |
| GT11-004 | C1 doses de crise | conduite : thiamazole 60 mg/j ou PTU 600 mg/j, iodure ≈ 200 mg/j ≥ 1 h après, landiolol 1 µg/kg/min (1–10), esmolol 1 mg/kg en 30 s puis ≤ 150 µg/kg/min, bisoprolol 2,5–5 mg/j, hydrocortisone 100 mg/8 h ; 5 citations JTA 2016 ajoutées. |
| GT11-008 | C2 dose du létrozole | clé « Létrozole 2,5 mg/j cinq jours dès le 3e jour du cycle » ; paliers de 2,5 mg jusqu'à 7,5 mg/j dans l'explication et la conduite ; source Legro, NEJM 2014 (PMC4175743, 2 citations). |
| GT11-006 | m1 plafond d'adrénaline | poids 50 kg ajouté ; « 0,01 mg/kg IM, soit 0,5 mg » (plafond remplacé par le calcul) ; citation EAACI « 0.01 mg/kg in healthcare settings ». |
| GT11-010 | m2 transfusion | pp B nuancé : transfusion différée ou prudente après la plasmaphérèse. |
| GT11-012 | m3 KDIGO 2024 | sources KDIGO 2024 (rec. 3.3.1.1, PP 3.3.1.1, PP 3.3.1.5 fragilité) ; clé « au moins 0,8 g/kg/j » (≈ 49 g/j pour 61 kg) ; rappels mis à jour. |
| GT11-014 | m6 profil | étudiante de 24 ans → serveuse de 31 ans (motif et contexte changés). |
| GT11-018 | m5 référence | auteurs ajoutés : Manguzzi E, Wainstein L, Desmeules J, Broers B, Rev Med Suisse 2018;14:1280-5. |
| tous | marques dans les libellés | fabricants retirés (Mepha, Novartis, MSD, Bioprojet, Dalita, Novo Nordisk) ; fichiers de sources à nom de marque copiés sous un nom générique (aips_carbimazole, aips_pitolisant, aips_acide_zoledronique). Scan final : 0 marque ni fabricant dans le JSON. |

Arbitrage m7 (GT11-016 / FT8-071, 0,482, nœud 0,14) : gardé. FT8-071 = cystite simple récidivante (fosfomycine sans culture) ; GT11-016 = infection urinaire fébrile compliquée (cultures + ciprofloxacine). Score porté par le vocabulaire urinaire commun ; clé, nœud et décision différents.

Contrôles v2 (08.12.2026, 17:20, banque à jour : G/tour9 du 16:44, F/tour9 du 16:59) :
- Assembleur : 0 erreur (citations verbatim y compris les 17 nouvelles, ratio clé ≤ 1,15, lettres, K′).
- verifier_items : 0 signalement (corrigé : GT11-015 a, longueur).
- controle_75 (rejeu) : 0 erreur de règle ; seul l'avertissement « jsonschema absent ».
- Anti-clone : 0 BLOQUANT, 2 A_RELIRE (016/FT8-071 0,482 ; 014/GT7-004 0,409), 18 OK. Rapport : `anti_clone_G11V01.json` (écrasé par la v2).

## Items

| id | ssp | format | clé | cible | nœud | discipline |
|---|---|---|---|---|---|---|
| GT11-001 | G11 | LongMenu | Actimétrie | trouble du rythme circadien | examen | médecine du sommeil |
| GT11-002 | G1 | A | B | diabète (relais par linagliptine en MRC G4) | traitement | endocrinologie |
| GT11-003 | G3 | LongMenu | Parathormone | hypercalcémie maligne | examen | endocrinologie/oncologie |
| GT11-004 | G6 | K′ | +++− | crise thyrotoxique | urgence | endocrinologie/urgences |
| GT11-005 | G3 | A | D | syndrome de Sjögren | examen | rhumatologie |
| GT11-006 | G5 | A | E | réaction post-vaccinale | abstention | pédiatrie/vaccinologie |
| GT11-007 | G7 | K′ | −+−+ | ménopause/périménopause (THM hors fenêtre, SCORE2 très élevé) | prevention | gynécologie |
| GT11-008 | G15 | A | A | SOPK | traitement | gynécologie/endocrinologie |
| GT11-009 | G1 | LongMenu | Hyperhidrose primaire | hyperhidrose primaire focale | diagnostic | dermatologie |
| GT11-010 | G4 | A | C | néoplasie occulte (Waldenström, hyperviscosité) | urgence | hématologie |
| GT11-011 | G14 | K′ | +−−+ | rupture d'anévrisme/dissection | prevention | médecine vasculaire |
| GT11-012 | G16 | A | C | insuffisance rénale chronique | traitement | néphrologie/nutrition |
| GT11-013 | G11 | LongMenu | Apnées centrales du sommeil | insomnie secondaire | diagnostic | cardiologie/sommeil |
| GT11-014 | G11 | A | A | narcolepsie avec cataplexie | traitement | médecine du sommeil |
| GT11-015 | G16 | K′ | −−+− | isolement social/précarité/troubles dentaires (cibles ESPEN 2023) | traitement | gériatrie/nutrition |
| GT11-016 | G6 | A | D | infections urinaires | traitement | infectiologie |
| GT11-017 | G15 | A | B | sevrage tabagique | traitement | addictologie |
| GT11-018 | G10 | A | E | douleurs nociceptives somatiques (méthadone) | traitement | antalgie/addictologie |
| GT11-019 | G16 | A | C | médicaments (donépézil) | iatrogenie | gériatrie |
| GT11-020 | G15 | A | A | obésité primaire multifactorielle | traitement | endocrinologie |

Répartition : A 12, K′ 4, long menu 4. Lettres A : BDEACCADBECA (A3 B2 C3 D2 E2), sans triplet ni cycle. K′ : positions vraies [2,2,2,2] (motifs +++−, −+−+, +−−+, −−+−), aucun ++++/−−−−. Clé strictement la plus longue : 1/12 (GT11-014, 1,05) ; ratio clé/plus long distracteur ≤ 1,15 partout. Hématologie : 1 item.

## Contrôles v1 (08.12.2026, après mise à jour de G/tour9 à 15:56 ; historique)

- Assembleur : 0 erreur (citations verbatim, cible_nom, nœud, 2 rappels, villes/établissements, marques, listes long menu, ids).
- verifier_items : 0 signalement (corrigés : GT11-007 c « jamais », GT11-011 c « faute de »).
- controle_75 (rejeu) : 0 erreur de règle (règle 24 corrigée sur GT11-004 et 011 ; ouverture âge-sexe-lieu complétée sur GT11-009). Seul reste l'avertissement « jsonschema absent ».
- Anti-clone (banque 6400 + 580 non publiés, G/tour9 à jour) : 0 BLOQUANT, 5 A_RELIRE, 15 OK ; maximum 0,476 (GT11-016 / FT8-071). Rapport : `anti_clone_G11V01.json`.
- Historique : v1 = 7 BLOQUANT (001, 006, 009, 010, 013, 018, 019 remplacés) ; v2 = 1 BLOQUANT (006 vs G13-001) + 2 quasi-doublons cliniques (010 vs GT8-074, 018 vs GT10-093), remplacés. Les signalements du parent (006 vs GT9-075 0,533 ; 019 vs GT9-059 0,679 ; 018 vs GT9-043 0,493) portaient sur ces versions intermédiaires ; versions finales : 006 0,123, 018 0,348, 019 0,302, aucun GT9 parmi leurs 5 voisins.

Relecture des A_RELIRE :
- GT11-002 / GT9-019 (0,418) : même geste (arrêt du gliclazide), déclencheur différent (DFGe 27 vs hypoglycémies nocturnes). Gardé ; à juger par le contre-audit.
- GT11-007 / GT8-041 (0,459) : THM ; K′ sur les règles de prescription vs choix du traitement en A. Gardé.
- GT11-014 / GT10-047 (0,422) : narcolepsie ; clé pitolisant avec titration vs modafinil. Gardé.
- GT11-015 / GT10-098 (0,415) : nutrition en BPCO ; une affirmation recoupe la clé de GT10-098 (suppléments fractionnés). Gardé, recoupement partiel signalé.
- GT11-016 / FT8-071 (0,476) : cystite simple (fosfomycine) vs infection compliquée (cultures + ciprofloxacine). Gardé.

## Sources principales (copies dans sources/)

AIPS Swissmedic (via le miroir arzneimittelinfo.ch) : gliclazide, carbimazole/propylthiouracile, propranolol, pitolisant, varénicline, sémaglutide, prégabaline, hydrocortisone, empagliflozine (non retenue), donépézil, vaccin VPH nonavalent, paracétamol. Suisse : SSGO avis d'experts n° 90 (THM), Rev Med Suisse 2018 (douleur et substitution), SSC/SKG 2026 (céphalées), Onkopedia Waldenström, Caduceus Express 2017, SSI (infections urinaires). International : Endocrine Society 2016, JTA 2016, ESC 2024 (aorte), ESC 2021 (IC), KDIGO 2012, ESPEN, Teede 2023 (SOPK), ACR/EULAR 2016 (Sjögren), AASM 2018 (actimétrie), Hornberger 2004, EAACI 2021, JLE (prurit).

## Doutes et limites

- couverture_G.json date du 06.12 : cibles choisies sur une couverture périmée ; l'anti-clone sert de garde-fou.
- Lues via WebFetch (copie sauvegardée) : AASM 2018, Endocrine Society 2016, SSI. Les AIPS ont été lues sur un miroir et non sur swissmedicinfo.ch.
- GT11-010 : « la transfusion augmente la viscosité » (pp B) reste non cité (Onkopedia muet), formulation nuancée.
- GT11-007 : « SCORE2 très élevé » est donné dans la vignette, sans calcul détaillé.
- GT11-008 : schéma de létrozole tiré de l'essai de Legro (NEJM 2014), non d'une recommandation suisse (hors indication en Suisse).
- Lues via WebFetch (copie sauvegardée) : Legro 2014. KDIGO 2024 téléchargé (PDF) et converti.
- v1 : points 006 (plafond), 018 (auteurs) résolus.
