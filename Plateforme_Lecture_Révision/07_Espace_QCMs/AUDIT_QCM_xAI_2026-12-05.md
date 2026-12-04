# Audit de qualité — banque QCM xAI / Grok (intégrée à l'Espace QCMs)

**Objet** : `QCM_Espace_IA/xai_grok/` (39 fichiers, copie du PC `04_Banque_QCMs_IA/5-QCMs_X AI_Grok`, 3 400 questions uniques). Audit du 5.12.2026 : contrôles mécaniques sur toute la banque (`audit_banque_xai.py`, 0 token), puis relecture médicale de 9 questions tirées au hasard. Les réponses ne figurent pas ici.

## Verdict
**Banque de bonne qualité, conforme au format de l'examen, à garder.** Elle surpasse nettement la banque OpenAI. Quatre défauts restent à corriger : le motif des K′, la couverture inégale des SSP, les images manquantes et la référence au Compendium au lieu de l'AIPS.

## Constats chiffrés
| Contrôle | Résultat | Lecture |
|---|---|---|
| Questions | 3 650 lignes, 3 400 uniques (250 doublons d'identifiant, contenu identique) | Les fichiers `_b1`/`_b2` répètent des tours ; l'Espace QCMs les dédoublonne. |
| Formats | A 2 262 · K′ 558 · menu long 280 · séquence 300 | Tous les formats de l'examen sont présents. |
| Type A : propositions | 5 : 2 225 · 4 : 37 | 98 % au format de l'examen. |
| Position de la bonne réponse | A 467 · B 456 · C 445 · D 455 · E 439 | Répartition équilibrée. |
| Bonne réponse = la plus longue | 15 % | Aucun indice de longueur (hasard ≈ 20 %). |
| **K′ : nombre de propositions justes** | **2 justes dans 534 sur 558 (96 %)** | **Motif exploitable** : un candidat qui répond « 2 justes » gagne sans savoir. Il faut varier de 0 à 4. |
| Vignettes | médiane 76 mots ; signes vitaux ou biologie dans 56 % ; lieu suisse dans 53 % | Vignettes riches, ancrées en Suisse. |
| Corrections | toutes sourcées ; médiane ≈ 370 mots ; réponse et correction concordent (0 incohérence) | Très bon. |
| Sources citées | HUG 1 264, OFSP/BAG 992, Smarter Medicine 188, Swissmedic 142, CHUV 128, Tox Info 90 ; **Compendium 225, AIPS 4** ; ESC 201, NICE 132, OMS 225, AHA 65, ERC 50 | Sources suisses majoritaires ; les doses renvoient au Compendium au lieu de l'AIPS. |
| **Couverture** | **183 SSP sur 248** ; 1 à 66 questions par SSP ; G 100, S 200, F 1 300, O 1 800 | 65 SSP sans question ; G et S très sous-représentés. |
| Images | 247 vignettes renvoient à une image ; 204 ont leur média | **43 questions sans l'image dont elles dépendent.** |
| Séquences sans propositions | 8 | Inutilisables (écartées de l'Espace QCMs). |
| Énoncés génériques répétés | « Quelle est la conduite la plus appropriée ? » × 359… | Acceptable : l'examen emploie aussi ces formules. |
| Statut | « clés et sources revérifiées » 2 400 · « relues » 950 · « durci v12 » 50 ; aucune n'a été testée auprès de candidats | Difficulté réelle inconnue. |

## Relecture médicale (9 questions au hasard)
- **8 sur 9 justes et bien construites** : distracteurs plausibles, piège clinique réel (OT14-053, OT18-093, OT9-050, OT16-079, OT14-051, FT4-078, FT4-057), niveau « premier jour d'assistanat ».
- **OT15-008 (VRS en grossesse)** : la réponse correspond aux recommandations CFV/OFSP en vigueur (deux options proposées aux parents, vaccination maternelle Abrysvo® entre 32+0 et 36+0 SA, ou nirsévimab au nouveau-né). Elle est donc juste.
- **OT2-006 (LAGH, sexe fœtal avant 12 semaines dans une maladie liée à l'X)** : **à vérifier** dans le texte de la LAGH (art. 17) avant de garder la proposition a.

## Corrections à demander (5)
1. Varier le nombre de propositions justes en K′ (0 à 4) sur les 534 items à « 2 justes ».
2. Produire des questions pour les 65 SSP absents et renforcer G et S.
3. Joindre l'image des 43 questions qui en dépendent, ou les retirer.
4. Remplacer « Compendium » par l'AIPS Swissmedic pour toute posologie.
5. Compléter ou retirer les 8 séquences sans propositions ; vérifier OT2-006.
