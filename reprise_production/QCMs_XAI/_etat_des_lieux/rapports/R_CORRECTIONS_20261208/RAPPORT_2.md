# R_CORRECTIONS_20261208 — suite (08.12.2026)

Auteur : Leona (exécutant). Autorisation : propriétaire (message pt723u). Aucun contre-audit fait par l'auteur : voir CA_CORRECTIONS_20261208/BRIEF_CA_INDEPENDANT.md.

## 1. Items G/tour9/vague03 bloqués par l'anti-clone (seuil BLOQUANT ≥ 0,48)

| Item | avant | voisin | après | voisin | sha item avant | sha item après étape 1 |
|---|---|---|---|---|---|---|
| GT9-044 | 0.580 | G03-002 | 0.431 | G03-002 | 0ad0d5f01be3… | 5fe7adf0d071… |
| GT9-045 | 0.637 | ST2-013 | 0.469 | ST2-013 | a7ccb716f69b… | 37c76461006a… |
| GT9-049 | 0.695 | ST12-001 | 0.369 | ST12-001 | b6b649700ec4… | a7bbdca03726… |
| GT9-050 | 0.496 | GT5-074 | 0.305 | FT2-052 | 831e794882f5… | 196c344e0634… |
| GT9-054 | 0.520 | FT4-074 | 0.436 | FT9-031 | 22a683d378b3… | e1e90049ac33… |
| GT9-055 | 0.532 | G07-001 | 0.382 | G07-001 | fa531af8a17f… | f2f195e9fee5… |
| GT9-057 | 0.606 | GT8-020 | 0.387 | GT9-035 | 9d5da6819c63… | c126fcac9749… |

Méthode : vignette et angle de question réécrits, sauvegarde `G/tour9/avant_corrections_20261208b_vague03.json`, script rejouable `patch_g9v03_anticlone.py` (repart de la sauvegarde). Rapports anti-clone `anti_clone_g9v03_avant_20261208b.json` / `anti_clone_g9v03_apres_20261208b.json`.

Corrections médicales : aucune erreur médicale trouvée. Fond inchangé ; contexte modifié : GT9-054 étiologie metformine/IPP → bypass gastrique (chirurgie bariatrique = patient à risque selon mediX), GT9-057 prison de Genève → cellule de police de Lausanne, GT9-045/049/050/055 autres patients et voisins de menu long.

Contrôles relancés (verifier_items 0 occurrence ; controle_75 ; ratios ; listes de menus longs) : les 7 items n'ont plus d'erreur de caractéristique déclarée nouvelle ; rappels non conformes au schéma corrigés par l'étape 2.

## 2. Migration des rappels G/tour9

Format liste `[terme, survol, [sources]]` → objet `{terme, survol, fenetre, sources}` pour vague02-05 (80 items, 160 rappels). Réserve : `fenetre` est une copie de `survol` (aucun texte nouveau) ; à enrichir ultérieurement. Script `migration_rappels_g9.py` ; sauvegardes `avant_migration_rappels_20261208_vagueNN_qcm.json`.

## 3. Fichiers (sha256 après)

| Fichier | sha256 |
|---|---|
| G/tour9/vague01_qcm.json | 83f13400907c2207803458bb990a4bd6bed1caab3d754bbd0a9ff5c1f4996953 |
| G/tour9/vague02_qcm.json | e8c85555596e73954ad351e4c1aac12602e771a87b9a577a0c573e6082bb3b65 |
| G/tour9/vague03_qcm.json | e5da68256ca8151e9b12e89a134aa5d80d42effbd4f6340f93f8c0ef370d3193 |
| G/tour9/vague04_qcm.json | 57db7eea1fd69ec677535c391832b6245d641a75b3da914c393bf4ab5ff42941 |
| G/tour9/vague05_qcm.json | 116289758efd32e3cc692a704a6a9fb830026023edc6fc0e0f3b6dabe53bdc5d |

## 4. Problèmes constatés, non corrigés (hors périmètre)

- G/tour9 : items encore ≥ 0,48 à l'anti-clone (premier voisin) : vague01 7, vague02 9, vague04 12, vague05 1 ; vague03 : GT9-058 0,504 (A_RELIRE) et GT9-060 0,470.
- controle_75 : erreurs de caractéristiques déclarées (libellés de question, termes suisses, âge/sexe/lieu) sur les autres items de G/tour9 (mesure du 08.12.2026 : vague01 47, vague02 68, vague03 42 hors les 7 items corrigés, vague04 65, vague05 81 ; hors erreurs « connues » du schéma du kit).
