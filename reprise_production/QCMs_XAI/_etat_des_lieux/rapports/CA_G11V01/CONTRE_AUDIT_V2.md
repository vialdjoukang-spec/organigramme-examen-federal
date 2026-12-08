# Contre-audit ciblé v2 — G/tour11/vague01 (GT11-001 à GT11-020)

Contre-auditeur : Leona (indépendante, non auteur). Date : 2026-12-08, 17:32 (Europe/Zurich).
Fichier audité : `G/tour11/vague01_qcm.json`, sha256 `0002a205c59ca32d8a7bc14b548409ff97bc432899a67a3c1da59fc869274c21`.
Aucun item modifié, rien poussé.

## Verdict : **VALIDÉ AVEC RÉSERVES** — 0 critique, 3 majeurs à corriger avant publication

Les 2 critiques et les 3 majeurs de la v1 sont levés. Trois nouveaux écarts majeurs apparaissent dans la v2 (GT11-014, GT11-007, GT11-004). Corrections courtes, sans refonte.

## Contrôles rejoués (sorties dans `rejeu_independant/v2/`)
- `verifier_items` : 0 erreur. `controle_75` : 0 erreur de règle ; seule erreur de schéma : motif d'id `GT*` (connu, hors périmètre).
- Assembleur de l'auteur, sans `--write` : seules erreurs « id déjà dans la banque » (attendu).
- `anti_clone.py` : 0 BLOQUANT, 2 A_RELIRE (GT11-014 : GT7-004 0,409 ; GT11-016 : FT8-071 0,482, nœud faible, arbitrage déjà consigné). Fichier : `ac3_G_tour_vague01_qcm.json`.
- Banque lue à 17:31 : G/tour9 vague01 `2b4deb76e52861c2`, vague02 `7872149930b72bc7`, vague03 `d3686a1d3ac83027`, vague04 `d8c190f9af402c34`, vague05 `68ec1247b6deb870` (vague02–05 modifiées à 17:30 par rapport à ma lecture de 17:24) ; F/tour9 `da6bca674b25d351`. L'anti-clone a été relancé après ce changement.

## Levée des écarts v1
| Écart v1 | Statut v2 |
|---|---|
| C1 GT11-004 doses absentes | **Levé** : thiamazole 60 mg/j ou PTU 600 mg/j, iodure ≈ 200 mg/j ≥ 1 h après, landiolol 1 µg/kg/min, esmolol 1 mg/kg puis ≤ 150 µg/kg/min, bisoprolol 2,5–5 mg/j, hydrocortisone 100 mg/8 h : tous retrouvés verbatim dans JTA/JES 2016 (`jta_storm_2016.txt`) ; carbimazole 20–60 mg/j conforme à l'AIPS. |
| C2 GT11-008 dose du létrozole | **Levé** : 2,5 mg/j, 5 j dès J3, paliers jusqu'à 7,5 mg/j, ≤ 5 cycles (Legro 2014, vérifié). |
| M1 GT11-002 / GT9-019 | **Levé** : nouveau nœud (relais après hypoglycémie sous sulfonylurée, DFGe 26) ; score 0,334. |
| M2 GT11-007 / GT8-041 | **Levé** : voisin le plus proche 0,365 (ST21-010) ; GT8-041 n'apparaît plus. |
| M3 GT11-015 / GT10-098 | **Levé** : format K′ conservé mais contenu ESPEN 2023 ; voisin le plus proche 0,259. |
| m1 GT11-006, m3 GT11-012, m4 GT11-015, m5 GT11-018 | **Levés** (0,01 mg/kg EAACI ; KDIGO 2024 3.3.1.1 ; ESPEN 2023 ; auteurs et numéro RMS). |
| m2 GT11-010 | **Ouvert** (voir m-G4). |
| m6 GT11-014 | Cadre varié ; A_RELIRE résiduel 0,409, acceptable. |
| m7 GT11-016 / FT8-071 | Arbitrage maintenu (pyélonéphrite contre cystite). |

## Écarts nouveaux

### MAJEURS
**M-G1 — GT11-014 (narcolepsie) : l'interaction du pitolisant avec la contraception hormonale n'est pas traitée.**
La patiente prend une pilule œstroprogestative. L'AIPS du pitolisant (`aips_pitolisant.txt`) dit : « Pitolisant kann die Wirksamkeit von hormonellen Kontrazeptiva reduzieren. Daher muss eine alternative Verhütungsmethode angewendet werden » et, pour les contraceptifs oraux, « die Kombination … sollte vermieden … werden », pendant le traitement et 21 jours après. L'item attribue cette interaction au seul modafinil (pp[B]) et la correction dit seulement « à discuter ». Un candidat qui connaît l'AIPS peut contester la clé, qui prescrit le pitolisant sans changer la contraception.
*Correction proposée* : (a) remplacer dans la vignette la pilule par un stérilet au cuivre (le plus simple, la clé reste valable) ; ou (b) compléter la clé : « Pitolisant 9 mg/j la 1re semaine, puis 18 mg, au maximum 36 mg/j, avec une contraception non hormonale » et la conduite : « contraception non hormonale pendant le traitement et 21 jours après (AIPS) ». Dans les deux cas, ajouter la citation AIPS ci-dessus aux sources.

**M-G2 — GT11-007 (THM) : « risque cardiovasculaire à 10 ans selon SCORE2 : très élevé » est peu plausible pour ce profil.**
Femme de 63 ans, ex-fumeuse (arrêt à 58 ans, donc non-fumeuse pour SCORE2), PAS 146, LDL 4,3 mmol/l, sans diabète, en région à bas risque (Suisse). Mon estimation d'ordre de grandeur est de 3 à 5 % à 10 ans, soit une catégorie bien inférieure à « très élevé » ; à vérifier avec le calculateur ESC, je n'ai pas recalculé au chiffre près. L'énoncé d (consultation cardiologique obligatoire) repose sur la catégorie « élevé ou très élevé » de l'avis SSGO n° 90 : si la catégorie est fausse, l'énoncé devient faux.
*Correction proposée* : rendre le profil cohérent avec la catégorie, par exemple ajouter un diabète de type 2 (HbA1c 7,4 %, metformine) et un tabagisme actif, puis recalculer SCORE2-Diabetes et écrire la valeur réelle (« risque élevé, 11 % ») ; ou garder le profil et remplacer l'énoncé d par « Un risque cardiovasculaire élevé ou très élevé impose une consultation cardiologique avant tout THM », sans donner de catégorie dans la vignette.

**M-G3 — GT11-004 (crise thyrotoxique) : l'affirmation « le thiamazole est la molécule préférée quand l'atteinte [hépatique] est modérée » n'est dans aucune source copiée.**
La JTA/JES 2016 dit « MMI or PTU » (recommandation 2) et demande un diagnostic différentiel de l'origine de l'atteinte hépatique ; l'ATA préfère le PTU. L'AIPS du carbimazole dit : prudence si insuffisance hépatique légère à modérée, contre-indication si sévère (`aips_carbimazole.txt`). La clé (énoncé d faux) reste juste ; c'est la justification qui dépasse les sources.
*Correction proposée* : remplacer la phrase par : « L'atteinte hépatique de la crise ne doit pas retarder l'antithyroïdien (JTA/JES 2016, recommandation 2 : thiamazole ou PTU). Une bilirubine ≥ 3 mg/dl (51 µmol/l) est un facteur de mauvais pronostic et impose un diagnostic différentiel de l'atteinte hépatique ; l'AIPS du carbimazole demande de la prudence en cas d'insuffisance hépatique légère à modérée et la contre-indique si elle est sévère. » Ajouter les deux citations.

### MINEURS
- **m-G1 — GT11-002** : « prise en charge par l'assurance obligatoire » (linagliptine) n'est pas sourcé. *Correction* : citer la liste des spécialités de l'OFSP ou supprimer.
- **m-G2 — GT11-008** : « usage hors indication en Suisse » repose sur Teede (« off-label in many countries »), pas sur un document suisse. *Correction* : citer l'AIPS du létrozole (indication cancer du sein) ou écrire « hors indication dans de nombreux pays, dont la Suisse (AIPS) ».
- **m-G3 — GT11-012, GT11-015** : « prise en charge LAMal du conseil diététique » et « suppléments remboursés sous conditions » non sourcés. *Correction* : citer l'OPAS (conseil diététique sur prescription) et la LiMA, ou retirer.
- **m-G4 — GT11-010** : « une transfusion augmente encore la viscosité » (pp[B]) reste sans citation (ancien m2). *Correction* : ajouter la référence Onkopedia sur la transfusion avant plasmaphérèse, ou écrire « transfusion différée ou prudente ».

## Items sans écart (doses, sources, distracteurs vérifiés)
GT11-006 (adrénaline 0,01 mg/kg = 0,5 mg pour 50 kg ; AIPS 15 min), GT11-008 (hors m-G2), GT11-010 (IgM > 50 g/l → plasmaphérèse avant rituximab, Onkopedia), GT11-012 (KDIGO 2024 : 0,8 g/kg/j, ≤ 1,3 ; 49 g/j pour 61 kg), GT11-015 (27 kcal/kg = 1350 kcal ; 1,2–1,5 g/kg ; 0,8 g/kg seulement si DFGe < 30 ; K′ −−+−), GT11-018 (méthadone 90 mg fractionnée 3 × 30 mg, RMS 2018 ; paracétamol ≤ 4 g/j), GT11-002 (hors m-G1 : linagliptine 5 mg sans adaptation rénale, metformine contre-indiquée < 30, empagliflozine inefficace < 30).
Items hors liste v2 de la vague (001, 003, 005, 009, 011, 013, 016, 017, 019, 020) : seuls les contrôles mécaniques ont été rejoués.

## Condition de levée
Corriger M-G1, M-G2 et M-G3, puis relancer `verifier_items`, `controle_75` et `anti_clone.py` : la vague peut alors passer en **VALIDÉ**. Les mineurs peuvent suivre dans le même passage.
