# Audit de qualité — banque QCM OpenAI (non intégrée)

**Objet** : `OneDrive\Documents\1_BANQUE_QCMs\4-QCMs_OpenAI\Banque_mixte_EFMH.json` (édition du 30.11.2026, 2 806 questions, 78 lots). Audit en lecture seule, le 4.12.2026 : contrôles mécaniques sur toute la banque (script `audit.py`, 0 token), puis relecture médicale de 8 questions tirées au hasard. Les réponses ne figurent pas ici.

## Verdict
**Non intégrable en l'état.** La couverture est large (248/248 SSP, G/S/F/O équilibrés) et le fond médical relu est juste, mais la forme ne ressemble pas à l'examen fédéral et la banque se déclare elle-même inachevée.

## Constats chiffrés
| Contrôle | Résultat | Lecture |
|---|---|---|
| Statut éditorial | 887 « conserver », 1 522 « réviser », 372 « remanié », 25 sans statut | 54 % des questions attendent une révision. |
| Provenance | 2 669 « sources à vérifier » (95 %), 31 « admis » | Presque aucun corrigé n'est rattaché à une source vérifiée. |
| Prétest | 2 781 « non prétesté » | Difficulté et pouvoir discriminant inconnus. |
| Formats | A 2 592 · K′ 142 · menu long 72 | K′ et menus longs sont très sous-représentés par rapport à l'examen. |
| Type A : nombre de propositions | 4 propositions : 1 935 · 3 : 594 · 5 : 63 | L'examen fédéral propose 5 réponses : 98 % des types A sont hors format. |
| Position de la bonne réponse | A 725 · B 698 · C 682 · D 481 · E 6 | Conséquence directe du point précédent. |
| Bonne réponse = la plus longue | 61 % | Indice exploitable sans connaissance (hasard attendu : 25 à 33 %). |
| Vignettes | médiane 37 mots ; signes vitaux ou biologie dans 12 % | Vignettes trop minces pour le niveau « premier jour d'assistanat ». |
| Énoncés de question dupliqués | 299 | Formulations génériques répétées (« Quelle démarche est la plus utile ? »). |
| Sources citées dans les lots | NICE 1 588 mentions, ESC 409, CDC 210 ; HUG 696, CHUV 258, OFSP/BAG 389 ; AIPS 2, Compendium 17 | Sources anglo-saxonnes majoritaires ; l'AIPS est quasi absente alors que la règle l'impose pour les doses. |

## Relecture médicale (8 questions au hasard)
- Le contenu médical des 8 questions est correct.
- **Distracteurs absurdes** : plusieurs propositions s'éliminent sans connaissance (exemples : Q_1011, Q_1552, Q_1452, Q_63). L'examen exige des distracteurs plausibles.
- **Corrigé qui s'appuie sur des données absentes de la vignette** : Q_773 (perte de poids chiffrée dans la correction seulement).
- **Dépendance à une image** : Q_116 renvoie à une photographie de fond d'œil ; il faut vérifier que le média est bien joint dans l'édition finale.
- Q_2546 (type A) n'a que 3 propositions.

## Ce qu'il faudrait pour l'intégrer
1. Passer chaque type A à 5 propositions plausibles et rééquilibrer la position de la bonne réponse (y compris E).
2. Enrichir les vignettes (âge, contexte suisse, signes vitaux, biologie avec unités SI) et supprimer les énoncés génériques dupliqués.
3. Rattacher chaque corrigé à une source suisse lue et datée (HUG, CHUV, sociétés suisses, OFSP) et chaque dose à l'AIPS.
4. Porter K′ et menus longs à une proportion proche de l'examen.
5. Faire un contre-audit indépendant, puis convertir au format de l'Espace QCMs (`reseau/construire_espace_qcm.py`).
