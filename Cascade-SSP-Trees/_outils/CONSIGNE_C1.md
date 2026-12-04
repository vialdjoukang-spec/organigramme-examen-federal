# Consigne — chantier 1 : corriger les cascades des SSP audités d'après la revue médicale d'Orcha_2

Vial a fixé la règle : **la fiche auditée fait foi**. La cascade (squelette) et l'algorithme d'un SSP en sont la traduction exacte : mêmes diagnostics, mêmes urgences, mêmes codes CIM, mêmes doses, seuils, durées et conduites, **mot pour mot sur les chiffres**. Sources suisses exclusivement.

Exporte dans CHAQUE commande bash :
```
export CASCADE_MASTER=/home/claude/atelier/c1/1_Master_EFMH_Situations_Starting_Point CASCADE_OUTILS=/home/claude/atelier/outils
C=$CASCADE_MASTER/_coordination_audit_cascades
cd /home/claude/atelier/outils/algo
```
Lis d'abord EN ENTIER `$C/Cowork - Claude Code - coordination.md` (sans y écrire : l'orchestrateur répond), puis `$C/revue_medicale/REVUE_SSP_NNN.md` de chacun de tes SSP.

## Par SSP
1. `python3 porte_skills.py charger <n>` (bloquant) : lis en entier les 6 skills affichés.
2. Fichiers à corriger, et eux seuls :
   - le squelette `arbre_decisionnel_<CODE>/<CODE>_squelette.json` du dossier SSP **suffixé `_Aud_Neon1`** (n'ouvre pas l'ancien dossier sans suffixe) ;
   - l'algorithme `algo/<n>.py` ;
   - la vigilance `algo/vigilance/<n>.md`.
3. Corrige **tous** les écarts du rapport, **les graves d'abord**. Pour chacun, relis le passage de fiche cité : `json.load` du fichier `json_*_audité_1X_neon/DX.k.json` ou `Phase_A.json`, puis une recherche ciblée. Reprends les chiffres, doses et unités exactement comme la fiche les écrit. N'ajoute aucun chiffre absent de la fiche. Retire tout chiffre que la concordance déclare absent.
4. L'algorithme doit dire la même chose que la cascade : même ordre des gestes vitaux, mêmes urgences, mêmes chiffres.
5. Décisions d'Orcha_2 à appliquer :
   - **001** : Phase_A §10 a été corrigée. Pour le phéochromocytome, le scanner ou l'IRM se fait sans attendre après la confirmation biologique ; seuls la chirurgie et les gestes invasifs attendent l'alpha-blocage ; la biopsie est proscrite.
   - **003 DX.18 et 004 DX.23–24** : l'urgence du nœud DX reste celle de la fiche. Les formes graves (convulsions, Na < 120, K > 6,5) figurent dans le nœud `tri` comme urgences immédiates.
   - **060 DX.15** : retire « SURVI », qui est une structure française.
6. `python3 reconstruire_un.py <n>` doit afficher VERT pour la cascade et pour l'algorithme.
7. `python3 "$C/concordance_cascade_fiches.py" "$CASCADE_MASTER"` (toujours sans numéro), puis lis ta ligne et ta section dans `$C/concordance/CONCORDANCE.md`. **0 écart exigé.** Si le fichier paraît tronqué (un autre agent l'écrit au même moment), relance la commande.
8. Si tu penses que la **fiche** se trompe, ne la modifie jamais : note-le dans ton rapport, avec la référence exacte.

## Interdits
- Ne touche qu'à tes SSP.
- N'écris jamais dans une fiche `json_*`, ni dans le fichier de coordination.
- Pas de git.

## Rapport final (8 lignes au plus)
Donne, par SSP :
- les écarts corrigés sur le total, les graves nommés ;
- le résultat de concordance ;
- tes désaccords éventuels avec la fiche.
