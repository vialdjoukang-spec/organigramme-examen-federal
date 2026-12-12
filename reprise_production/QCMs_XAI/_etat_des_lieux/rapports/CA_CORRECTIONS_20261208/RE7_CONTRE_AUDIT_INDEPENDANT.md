# RE7 — Contre-audit indépendant court du lot 10 (F9 et G9)

Auditeur indépendant (Leona). Date : 12 décembre 2026. Branche `qcm-f15v05-g10v05-corrections-20261208`, PR 781, tête `fbba86b5b0d50b7e84ae4bd620c84d226b6e8b31` (8 commits depuis RE6 `148cf8cf`).
Rôle : j'audite, je ne corrige rien. Aucun fichier de QCM n'a été modifié.

## Verdict

**CONFORME AVEC RÉSERVES : 0 critique, 0 majeur, 6 mineurs.** Les cinq majeurs de RE6 (M1 à M5) sont levés sur le fond et vérifiés aux sources. Les réserves sont mineures : une affirmation inexacte du RAPPORT_10 sur FT9-031, un survol de rappel qui présente encore le fer un jour sur deux comme supérieur, deux chiffres de contrôle non reproduits, et la traçabilité des extraits non résolue.

Règle de classement (celle de RE3 à RE6). Critique : dose fausse, ou clé qui est une prescription sans aucune dose. Majeur : fuite systématique de la clé, médicament cité sans dose dans l'explication, doublon, attribution de source fausse. Mineur : imprécision de source, de forme, de nœud ou de rapport.

## Intégrité

- Les sauvegardes `avant_corrections_20261208l_*` (F9, G9 v01–v04) sont identiques octet pour octet à `148cf8cf` ; G9 v05 est inchangée.
- Diff item par item : **11 items modifiés** (FT9-031, 047, 049, 050, 051 ; GT9-008, 012, 027, 060, 074, 080) et FT9-079 inchangé, soit les 12 items de A12. Aucun autre item ne change. `correct`, format, id, `ssp`, `sequence` et `media` sont inchangés.
- sha256 des six fichiers de QCM, clone de la boîte et clone distant neuf de `fbba86b5` : identiques (F9 `4f4e745a9306…`, v01 `c645ed4ea2fc…`, v02 `453e9c34ebcb…`, v03 `3a032b70d158…`, v04 `76f36ba8daec…`, v05 `75c18bef2d45…`).

## 1. Fer : FT9-049, 050, 051, 079 et la BSG 2021

Extraits BSG vérifiés mot pour mot dans `sources/lot7/bsg2021_pmc8515119.txt` : l. 150 (« one tablet per day… If not tolerated, a reduced dose of one tablet every other day »), l. 522 (« one ferrous sulfate 200 mg tablet a day »), l. 442-447 (200 mg = 65 mg), l. 152 (contrôle à 4 semaines, 3 mois après normalisation).

| Item | État après lot 10 | Verdict |
|---|---|---|
| FT9-049 | Option E, réponse, explication, conduite, lecture d'examen et facteur discriminant disent tous « un comprimé par jour » ; le jour sur deux est réservé à l'intolérance, absente ici. | **M1 levé** |
| FT9-050 | Conduite : un comprimé par jour, jour sur deux seulement si intolérance (BSG 2021). La fenêtre du rappel 2 ajoute la même précision. | **M2 levé**, réserve mineure m2 |
| FT9-051 | « un comprimé de sulfate ferreux 200 mg (65 mg de fer élément) par jour (ou un jour sur deux si mal toléré) ». | Conforme |
| FT9-079 | Inchangé : « un comprimé par jour à jeun, un jour sur deux en cas d'intolérance ». | Conforme, aligné |

## 2. GT9-060 : propranolol

- Dose ajoutée : **60 à 80 mg per os toutes les 4 heures**, dans l'explication et le motif a, avec « prudence en cas d'insuffisance cardiaque ou de bronchospasme ».
- De Leo, Lancet 2016, tableau 4 : relu en ligne (PMC5014602), mot pour mot : « Propranolol 60–80 mg every 4 h, orally » et « in patients with heart failure or contraindication to β blockers, such as asthma or bronchospasm, strict monitoring and extreme caution is recommended ». La prudence est fidèle.
- Elmenyar 2023 (fichier local, l. 704) : « Propranolol: 1. oral or NGT 60–80 mg » ; il donne la dose, pas l'intervalle. L'intervalle vient de De Leo seul (m3, sans conséquence).
- Sourçage honnête : la source de l'item et EXTRAITS disent que le texte intégral de l'ATA 2016 n'a pas pu être relu. Je n'ai pas pu le lire non plus. La dose est donc soutenue par une revue (De Leo), pas par la recommandation ATA elle-même. **M3 levé** : le propranolol n'est plus un traitement sans dose.

## 3. GT9-012 : capsaïcine

- Texte : « capsaïcine en crème à 0,025 %, 3 fois par jour pendant 4 semaines », avec entre parenthèses le schéma de Wallengren 1991 (5 fois par jour la première semaine, puis 3 fois par jour) et celui de la S2k (3 fois par jour pendant 4 semaines). Conduite : même schéma.
- Wallengren 1991 (aperçu en ligne) : « applied five times daily for 1 week and then three times daily for 3 to 6 weeks » : exact.
- S2k 2025, l. 451 : « Topical capsaicin 0.025%‒1% thrice/day for 4 weeks » : exact, mais la ligne est dans le **tableau 9 (prurit aquagénique)**, ce que la source de l'item dit honnêtement.
- **M4 levé.** Réserve de clarté (m4) : le schéma retenu (3 fois par jour d'emblée) ne suit pas celui de Wallengren, qui commence par 5 fois par jour ; l'écart est visible mais non commenté. Aucune erreur de dose.

## 4. Marques

- Retraits vérifiés dans les textes notés : Ankermann (FT9-031, remplacé par « 1 goutte, soit 2,631 µg, deux fois par jour d'une solution orale de vitamine B12 à 50 µg/ml, 19 gouttes par ml », conforme à mediX), Saroten (GT9-074 → « l'information professionnelle suisse de l'amitriptyline »), Zometa (GT9-080 → « l'acide zolédronique »), [Synacthen] (GT9-027, option C), Isoniaz-TB (FT9-047 : absent des textes notés). Aucun sens perdu, les doses sont intactes.
- Les noms restent dans les champs `sources` (FT9-047, GT9-074, GT9-080), comme le rapport l'annonce ; ce ne sont pas des textes notés.
- Contrôle indépendant : `balayage_marques_lot10.py` rejoué donne « 0 marque détectée ». J'ai ajouté ma propre liste d'environ 250 noms commerciaux, une recherche des crochets, ® et ™, et une revue des 593 mots capitalisés en milieu de phrase : **aucune marque** dans les textes notés de F9 et G9 (les crochets trouvés sont des listes JSON ou des renvois « [ses] », « […] »).
- `controle_75_lot10.py` : la règle 67 ne signale plus FT9-031, GT9-027, GT9-074, GT9-080 (erreurs disparues par rapport à `148cf8cf`), sans erreur nouvelle. **M5 levé.**

## 5. Mineurs de RE6

| Point | Constat |
|---|---|
| FT9-047 | Plage 50–75 mg/j de la notice signalée ; 25–50 mg/j et 100 mg/j si neuropathie (CDC) ajoutés. CDC relu en ligne : mot pour mot. La patiente a une neuropathie installée : la dose curative est bien celle qui la concerne. Corrigé. |
| GT9-008 | « cétirizine jusqu'à 40 mg par jour : emploi hors AMM, dont la patiente doit être informée ». AWMF S3 2022 : « bis zu vierfacher Standarddosierung (off-label) » et information du patient. Corrigé. |
| FT9-031 | Gouttes mediX : « 1 ml = 19 Tropfen = 50 µg, d. h. 1 Tropfen = 2,631 µg » : exact. Mais la clé dit toujours « (posologie dans l'explication) », alors que le RAPPORT_10 écrit que la dose figure maintenant dans la clé : **affirmation inexacte** (m1). La dose reste dans l'explication et la conduite : pas de traitement sans dose. |

## 6. Contrôles automatiques (rejeu)

- `verifier_items` : 0 alerte sur les six fichiers.
- `controle_75_lot10.py` contre les sauvegardes l : 0 erreur nouvelle ; erreurs disparues = règle 67 des quatre marques retirées. Erreurs restantes : F9 321, v01 37, v02 36, v03 39, v04 25, v05 65 (avertissements préexistants, dont « déclare N »).
- `anti_clone`, avec et sans G/tour11 : **0 BLOQUANT** ; A_RELIRE F9 40, v01 6, v02 10, v03 6, v04 14, v05 4 (80). Le rapport annonce F9 41 : l'écart porte sur FT9-033 (OK chez moi), item non modifié ; il vient sans doute d'une banque voisine différente sur la boîte de l'auteur (m5). Aucun des 12 items n'atteint 0,48 (maximum 0,465, FT9-031).
- Ratio clé / deuxième option la plus longue : maximum 1,091 en F9 et 1,108 en G9, aucun dépassement de 1,15.
- Clé strictement la plus longue : 13/73 en F9 (17,8 %) et 9/70 en G9 (12,9 %), sous 25 %. Le rapport annonce 10/64 et 7/58 : dénominateurs différents, sans effet sur la conclusion (m5).
- Lettres (type A) : F9 A15 B14 C15 D15 E14 ; G9 A14 B15 C16 D14 E11. K′ : F9 a8 b9 c7 d7 ; G9 a10 b10 c10 d9.
- `controle_doses_extraits.py` : sortie identique à celle de l'auteur (112 items avec dose, 69 avec extrait, 43 sans ; 67 valeurs absentes). Le script lit depuis la section Lot 9 jusqu'à la fin du fichier, donc il inclut la section Lot 10.

## Mineurs (6)

- m1 FT9-031 : clé encore « (posologie dans l'explication) » ; RAPPORT_10 affirme à tort le contraire.
- m2 FT9-050 : le survol du rappel 2 (« Meilleure absorption et moins d'effets digestifs qu'en prise quotidienne ») présente encore le jour sur deux comme supérieur ; seule la fenêtre est nuancée.
- m3 GT9-060 : Elmenyar 2023 cité avec De Leo pour « toutes les 4 h », alors qu'il ne donne que la dose ; ATA 2016 non relue (déclaré).
- m4 GT9-012 : schéma retenu différent de la phase initiale de Wallengren (5 fois par jour la première semaine), écart non commenté.
- m5 Chiffres de contrôle du rapport non reproduits (anti-clone F9 41 contre 40 ; clé la plus longue 10/64 et 7/58) ; EXTRAITS Lot 10 cite les lignes AWMF 1709 et 1718, alors que les phrases sont aux lignes 1666 et 1675 du fichier local (texte exact).
- m6 Traçabilité : 67 valeurs absentes de leur extrait et 43 items sans extrait local (m5 de RE6, déclaré non résolu).

## Décision

Aucun critique ni majeur. Les réserves m1, m2 et m5 sont des corrections de forme ou de rapport, sans effet sur les doses. Le lot peut être fusionné si Vial accepte ces réserves ; sinon, un correctif court suffit.
