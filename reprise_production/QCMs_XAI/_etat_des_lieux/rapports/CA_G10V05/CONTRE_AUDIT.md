# Contre-audit indépendant — G tour 10 vague 05 (GT10-081 à GT10-100)

Date : 2026-12-08 11:57 (Europe/Zurich). Contre-auditeur : exécutant indépendant en lecture seule (Leona), distinct du rédacteur. Aucune modification du kit : les rejeux ont tourné sur une copie hors kit (`/workspace/Leona__CA_G10V05/kit`). Seul écrit dans le kit : ce dossier.

## Verdict global : VALIDÉ AVEC RÉSERVES
0 écart bloquant, 4 réserves majeures (GT10-090, GT10-096, GT10-099, GT10-100), 1 réserve de composition (0 menu long), 7 réserves mineures. Aucune clé fausse trouvée. Intégrité : CONFORME. La vague ne doit pas être publiée avant le correctif des 4 majeures (correctifs de texte et de citation, aucune clé à changer).

## 1. Intégrité (rejouée, rien repris du rapport)
| Contrôle | Résultat |
|---|---|
| sha256 de `G/tour10/vague05_qcm.json` | `d54b75bd5d08b405ce24b7fcdb21e6d9ffccb07015a84c6a3dea1c6d3ad5c288` = attendu, VÉRIFIÉ |
| sha256 de `RAPPORT.md` | `b7ccc628d0ca56f26fcc24ff81e6a92997bcee836d3b932ae5f602a4e47a3266` = fichier `.sha256`, conforme |
| sha256 des 20 items (JSON canonique `sort_keys`, `ensure_ascii=False`) | 20/20 identiques à `V5_rapport.json` |
| 20 ids, GT10-081 à 100, sans doublon | OK. Aucun de ces ids ailleurs dans la banque canonique (6 400) ni dans les 560 items de vagues non publiées |
| Diff contre l'archive de reprise (sha `1e25d478…c575`, CRC fichier par fichier) | Seuls ajouts propres à cette vague : `G/tour10/vague05_qcm.json` (absent de l'archive), `rapports/R2_G10V05/` et `vagues/redacteur_G10/V5_avant*` (déclaré, photo `V5_avant` = `[]`). `F/tour15/vague05_qcm.json` et `rapports/R1_F15V05/` relèvent de l'autre rédacteur. Aucun QCM existant modifié |
| `verifier_items` (import direct) | 0 occurrence : conforme au rapport |
| `anti_clone.py` rejoué | rc 0, BLOQUANT 0, A_RELIRE 3, OK 17 : identique au rapport, scores voisin par voisin identiques |
| Lettres des 16 type A | A3 B3 C3 D4 E3 ; suite CEDAEBCDEDBAADCB (ni cycle ni BDACE) : conforme |
| Longueurs | Clé jamais strictement la plus longue (0/16 ; égalité en 096 et 100) ; ratio clé/plus long distracteur max 1,000 ; ratio clé/moyenne des distracteurs 0,90 à 1,19, centré sur 1,0 : pas de biais de longueur |
| K′ (4 items) | Justes 1/3/2/2 ; chaque position a–d juste 2/4 ; jamais ++++ ni ---- |
| Vignettes | 70 à 98 mots (min 70 en 088) ; `pourquoi_pas` complet pour toutes les options fausses ; 20/20 cibles présentes dans `couverture_G.json` |
| Citations entre « » (140 segments) | 137 retrouvés mot pour mot dans `src/` (texte brut, HTML, PDF). 3 sans correspondance locale : titre AHA 2023 (intitulé), passage ESC 2021 coupé par la mise en colonnes du PDF (début et fin retrouvés), titre Swissmedic Kapruvia (vérifié en ligne : n° 68653, 16.08.2022). Aucune citation inventée |
| Chiffres de `controles` | Tous rejoués et exacts. Formats : 16 A, 4 K′, 0 menu long, 0 séquence, 0 média (exact) |

## 2. Verdict par item
| id | Verdict | Remarque |
|---|---|---|
| 081 | VALIDÉ | ATA 2015 recommandations 21 à 23 conformes. Mineur : vérifier qu'aucune révision de l'ATA n'existe |
| 082 | VALIDÉ | Score 3 (anti-SSA) + 1 (Schirmer) = 4 ; anti-SSB isolé, UWS ≤ 0,1 et sarcoïdose exacts |
| 083 | VALIDÉ | HHF : rapport Ca/Cr < 0,01 et génétique CASR/GNA11/AP2S1 conformes à l'ESE 2022 |
| 084 | VALIDÉ | HUG 2024 + AVASAD 2015. 18-20 °C confirmé par le Carnet de santé de la Société suisse de pédiatrie 2024 (à ajouter comme source, facultatif) |
| 085 | VALIDÉ AVEC RÉSERVE (mineure) | Clé exacte (Teede 2023). Gabarit : A est la seule option « diagnostic retenu », B–E sont toutes « suspendu/reporté » |
| 086 | VALIDÉ AVEC RÉSERVE (mineure) | Clé exacte, confirmée par le texte DACH 2025 (« 10 mg/j en 4-8 semaines, puis ~1 mg toutes les 4 semaines »). Source remplacée depuis : EULAR 2025 (initiale 15-25 mg, non plus 12,5-25) |
| 087 | VALIDÉ AVEC RÉSERVE (mineure) | Clé sûre. PP D : les persulfates peuvent aussi donner une réaction immédiate IgE ; préciser « pour l'eczéma de contact (type IV) ». « Gants nitrile » non sourcé |
| 088 | VALIDÉ | RMS 2021 (HUG), remboursement vérifié dans la source |
| 089 | VALIDÉ AVEC RÉSERVE (mineure) | Clé exacte. AHA 2023 lue par la synthèse officielle seulement. Dose de la nimodipine uniquement dans PP c (complète : 60 mg/4 h, perfusion 5-14 j puis ~7 j, information suisse) |
| 090 | **RÉSERVE MAJEURE** | Voir M1 |
| 091 | VALIDÉ AVEC RÉSERVE (mineure) | Clé exacte, dose complète (2 × 0,3 mg). Dose tirée d'EAACI/EMA, pas de l'AIPS : ajouter l'information professionnelle suisse de l'auto-injecteur |
| 092 | VALIDÉ | IGF-1 > 1,3 × LSN. Nit : « consensus 2023 » dans le texte, citation « Pituitary 2024;27 » : harmoniser |
| 093 | VALIDÉ | SKG 2026 (12e édition) : O2 10-12 l/min, vérapamil 240-720 mg, prednisone ≥ 1 mg/kg 2-5 j, tous textuels |
| 094 | VALIDÉ | Dose complète (1000 mg, max 20 mg/kg, 15-30 min), SGGG n° 77. Voir (a) |
| 095 | VALIDÉ AVEC RÉSERVE (mineure) | Clé exacte. Le champ `conduite_suisse` porte une dose de la SPILF (France) sous l'étiquette « Suisse » : renommer ou retirer |
| 096 | **RÉSERVE MAJEURE** | Voir M3 |
| 097 | VALIDÉ | Hôpital du Valais 2017 : clé unique. Facultatif : une photo de lividités (notion visible) |
| 098 | VALIDÉ AVEC RÉSERVE (mineure) | Clé cohérente, mais ESPEN 2006 a 20 ans : chercher une source ≥ 2021 (la RMS 2022 « Nutrition clinique » déjà dans `src/` ne mentionne la BPCO qu'en passant, dans un tableau : « fractionnement, collations » ; elle peut servir d'appui suisse, pas de source principale) |
| 099 | **RÉSERVE MAJEURE** | Voir M2 |
| 100 | **RÉSERVE MAJEURE** | Voir M4 |

## 3. Écarts et correctifs chirurgicaux (non appliqués)
**BLOQUANT : aucun.**

**M1 — GT10-090, option D incomplète (posologie).** « Furosémide 40 à 80 mg IV » ne dit pas la fréquence ni le mode. L'ESC déconseille le bolus quotidien unique, et l'option B condamne justement le « bolus unique par jour » : une lecture naïve de D est contradictoire. Correctif : D = « Furosémide IV 40 à 80 mg par jour en deux bolus (1 à 2 fois la dose orale quotidienne), natriurèse à 2 heures » (≈ 95 caractères, ratio de longueur respecté). Aligner `pourquoi_juste` et `conduite_suisse` (« en bolus fractionnés ou perfusion continue »). Ajouter l'AIPS du furosémide : l'ESC est un appui, pas une source de dose.

**M2 — GT10-099, source périmée.** EULAR 2016 remplacée par EULAR/PReS 2024 (Ozen S, Ann Rheum Dis 2025, doi 10.1016/j.ard.2025.01.028, R3 et R4). Le rédacteur l'avait signalée « non relue ». Je l'ai lue : la clé reste juste, mais :
- b : la mise à jour ne parle plus de « paliers de 0,5 mg/j » ; elle dit « augmentation graduelle, au plus une fois par semaine, maximum 3 mg/j chez l'adulte ». Reformuler : « Une augmentation progressive de la colchicine, au plus hebdomadaire, jusqu'à 3 mg/j au maximum chez l'adulte, est indiquée chez lui ».
- d (hémodialyse) vient de 2016 et n'est pas repris en 2024 : le remplacer par une fausse affirmation sourcée en 2024, par exemple « Sous colchicine à 1 mg/j chez un patient observant, l'étape suivante est un inhibiteur de l'IL-1 sans augmenter d'abord la colchicine » (faux selon R3 et R4). Si d est gardé, citer 2016 et signaler qu'il n'est pas repris.
- c : à confirmer sur l'algorithme de la figure 2024 avant de garder « poursuivre la colchicine avec le biologique » (R4 dit « traitements additionnels »).
- `conduite_suisse` : « résistance pendant au moins 6 mois » n'a pas de source. La mise à jour définit la résistance par ≥ 1 crise/mois sur 3 mois ou une CRP/SAA persistante, à la dose maximale tolérée.

**M3 — GT10-096, PP D inexact et sources suisses omises.**
- PP D affirme que l'AUDC « n'est pas recommandé » et « ne permet pas de prolonger la grossesse ». Le RCOG 2022 refuse seulement l'AUDC pour réduire les complications périnatales (grade A). Il écrit que l'AUDC peut réduire la naissance prématurée tardive, et que des patientes peuvent souhaiter le prendre. Les hôpitaux suisses le prescrivent (KSW, LUKS). Correctif : « L'acide ursodésoxycholique peut atténuer le prurit, mais ne réduit pas les complications périnatales (RCOG 2022, grade A) ni la mort fœtale ; il ne dispense pas de planifier la naissance à 35-36 semaines. » L'option D reste fausse.
- « Faute de recommandation suisse » est faux ici. Ajouter : obsgyn-wiki du Kantonsspital Winterthur, « Schwangerschaftscholestase KSW » (sévère, > 100 µmol/l : naissance 35-36 SSW ; UDCA haute dose encore recommandée malgré PITCHES), et obsgyn-wiki du Luzerner Kantonsspital (v. 06.05.2022, > 100 µmol/l : 34+0-36+6). La clé « 35-36 semaines » est cohérente avec les deux.

**M4 — GT10-100, dose non sourcée AIPS.** La dose est exacte, mais la règle impose l'AIPS pour toute dose. La source de la dose est le RCP de l'EMA. L'AIPS dit la même chose : Kapruvia, information professionnelle, arzneimittelinfo.ch (05/2024), « 0,5 µg/kg de poids sec, trois fois par semaine, injection IV en bolus ». Remplacer ou compléter l'EMA par l'AIPS, ajouter le SwissPAR du 14.09.2022. La source Lanot et al. 2024 (Néphrologie & Thérapeutique), citée dans le générateur `travail/items_part4.py`, a disparu de l'item final : la rétablir, car elle fonde « mesures générales, antihistaminique non sédatif, WI-NRS ≥ 4 ». Remboursement LS : « à vérifier » reste honnête.

**M5 — Composition de la vague : 0 menu long.** Cible du kit : 13-14 A, 3-4 K′, 2 menus longs. Réel : 16 A, 4 K′, 0 menu long. Sur le tour 10, les menus longs sont 5/100 (1, 1, 2, 1, 0) au lieu d'environ 10. Une seule vague sans menu long ne bloque rien, mais l'écart s'accumule. Je ne propose pas de convertir un item à la marge : les menus ne couvrent que 63 examens et 177 diagnostics, et aucune clé de la vague n'en est une. Correctif : consigner l'écart dans le JOURNAL et exiger ≥ 4 menus longs sur les deux premières vagues du tour 11.

**Mineurs.**
- 085 : remplacer l'option E (HGPO) par une affirmation positive fausse, par exemple « SOPK écarté : les cycles irréguliers de l'adolescence sont physiologiques ».
- 086 : source EULAR 2025 et DACH 2025 (Buttgereit F, Rheumatology 2026;65(2):keaf646, avec la Société suisse de rhumatologie). Initiale 15-25 mg.
- 087, 089, 091, 092, 095, 098 : voir le tableau.
- 091 : le nœud « anaphylaxie » compte déjà 7 items, c'est le plus saturé de la vague (anti-clone OK).

## 4. Points à trancher
**(a) GT10-094 contre FT9-052 : GARDER.** Score 0,472, sous le seuil bloquant de 0,48. Le nœud « fer IV au 2e trimestre » est partagé, mais les raisonnements diffèrent : échec du fer oral bien pris contre intolérance, critère SGGG (Hb < 10 g/l en 14 j) contre pica, quatre distracteurs sans rapport. Surtout, GT10-094 est la seule à porter la dose complète (1000 mg, max 20 mg/kg, 15-30 min). Signalement CRITIQUE sur l'existant : la clé de FT9-052 (tour F9, publié) est « Carboxymaltose ferrique en perfusion, possible à partir du deuxième trimestre », **sans dose**. Correctif à proposer au propriétaire (je ne touche à rien) : « Carboxymaltose ferrique IV 1000 mg (max 20 mg/kg) en 15 à 30 minutes, dès le 2e trimestre ». Si le Conseil préfère distance maximale : changer le nœud de GT10-094 vers le calcul de dose, mais ce n'est pas nécessaire.

**(b) Vague sans menu long : acceptable avec réserve.** Précision de fait : la vague précédente (G10 V04) avait 1 menu long, pas 2 (V03 en avait 2). Voir M5 : on compense au tour 11, sans dénaturer d'item.

**(c) Sources non suisses : acceptable seulement par exception, et ici pas partout.** La règle donne la priorité à l'OFSP, à Swissmedic AIPS, aux sociétés suisses et aux hôpitaux universitaires ; ESC et NICE sont un appui. Une source étrangère est admissible quand aucune recommandation suisse n'existe, avec la mention « faute de recommandation suisse » et une recherche suisse tracée.
- Acceptable (critères ou consensus internationaux, sans équivalent suisse trouvé) : 081, 082, 083, 085, 092.
- Refusé, source suisse existante : 096 (KSW, LUKS), 086 (DACH 2025 avec la SGR), 100 et 091 (AIPS pour la dose), 090 (ESC seule : ajouter AIPS ou protocole HUG/CHUV).
- Périmé : 099, 098.
- Non vérifié : 095 (rechercher un protocole pédiatrique suisse).
- Suisses et conformes : 084, 087 (Inselspital, partiel), 088, 089 (dose), 093, 094, 097.

**(d) GT9-042 (en réalité `G/tour9/vague03_qcm.json`, non publié : G publié jusqu'au tour 8) : clé NI FAUSSE NI PÉRIMÉE, mais fragile. À corriger avant publication.**
- Elle repose sur la directive suisse du Luzerner Kantonsspital (v. 06.05.2022 ; « gültig bis 31.12.2026 », échéance dans trois semaines) : AUDC 2 × 2 cp de 500 mg dès la suspicion, naissance dès 37+0 SA, 34+0-36+6 si > 100 µmol/l. Le KSW (Winterthur) dit : ≥ 40 µmol/l, déclenchement dès la 37e semaine ; modérée, 38e ; sévère, 35-36. La règle du kit (pratique suisse d'abord) soutient donc B.
- Le RCOG 2022 diverge : modérée (40-99), « envisager 38-39 SA » ; l'AUDC ne se prescrit pas pour réduire les complications périnatales (grade A). Le consensus DACH/AWMF donne 38+0 pour < 100 µmol/l. La France (CNGOF 2023) donne 37+0-39+6.
- B reste la seule option défendable parmi A à E : A (naissance dans 48 h) et E (34-36+6) sont trop précoces, C et D sont des erreurs de prise en charge. Le texte justifie déjà l'AUDC « pour soulager la mère » : c'est exact. Ce n'est donc pas un item faux.
- Fragilités : une seule source suisse, d'échéance proche ; « dès 37+0 » est plus précoce que le RCOG ; le message sur l'AUDC contredit GT10-096 tel qu'il est écrit (voir M3).
- Correctif proposé : (1) option B = « Acide ursodésoxycholique pour le prurit, contrôle des acides biliaires, naissance planifiée entre 37+0 et 39+0 SA », robuste aux trois lectures ; (2) `pourquoi_juste` : AUDC symptomatique, hors indication, sans effet démontré sur la mortalité périnatale (PITCHES, RCOG grade A) ; (3) sources : LUKS, KSW et RCOG 2022 ; (4) aligner `rappels` et `conduite_suisse` ; (5) harmoniser avec GT10-096. La posologie « Ursofalk 500 mg, 2 × 2 cp/j » est complète et exacte (LUKS).

## 5. Limites de ce contre-audit
- Les sources locales de `src/` sont relues par recoupement de citations, pas intégralement.
- AHA 2023 : synthèse officielle seulement, comme le rédacteur.
- AIPS non ouvert pour le furosémide et l'adrénaline (m. 090, 091).
- Vérifications en ligne faites : Swissmedic/AIPS Kapruvia ; EULAR/PReS FMF 2024 ; EULAR 2025 et DACH 2025 pour la PPR ; RCOG, KSW et LUKS pour la cholestase ; sources suisses sur la température de la chambre (084).
- Aucune écriture dans les QCM ni le kit ; aucun git, push, Drive ni message. Le verdict signé `V5_OK` ou `V5_KO` (conseil-pentagone) revient au hub.
