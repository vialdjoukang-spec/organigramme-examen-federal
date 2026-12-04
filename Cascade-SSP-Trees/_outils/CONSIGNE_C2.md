# Consigne — chantier 2 : cascades et algorithmes des SSP audités livrés par Orcha_2 (passation)

**La fiche auditée fait foi.** La cascade et l'algorithme en sont la traduction exacte : mêmes diagnostics, mêmes urgences, mêmes codes CIM, mêmes doses, seuils, durées et conduites, **mot pour mot sur les chiffres**. Sources suisses exclusivement.

Exporte dans CHAQUE commande bash :
```
export CASCADE_MASTER=/home/claude/atelier/c1/1_Master_EFMH_Situations_Starting_Point CASCADE_OUTILS=/home/claude/atelier/outils
C=$CASCADE_MASTER/_coordination_audit_cascades
cd /home/claude/atelier/outils/algo
```
Lis d'abord EN ENTIER, sans y écrire :
- `$C/Cowork - Claude Code - coordination.md` ;
- `$C/passation/INDEX.md` ;
- `/home/claude/atelier/CONSIGNE_ALGO.md` (forme de l'algorithme) ;
- le modèle validé `99.py` et sa vigilance `vigilance/99.md`.

## Par SSP
1. `python3 porte_skills.py charger <n>` (bloquant) : lis en entier les 6 skills affichés.
2. Crée `arbre_decisionnel_<CODE>/` dans le dossier SSP audité, c'est-à-dire le parent du `source_dossier` du squelette. Copie-y `$C/passation/SSP_NNN_<CODE>.squelette.json` sous le nom `<CODE>_squelette.json`.
3. Remplis chaque champ « À RÉDIGER » : `regle_or`, `famille`, `court`, `si`, `geste`, `mecanisme` (declencheur, cascade, consequence_cible), le nœud `tri`, les `liens`.
   - `famille` prend l'une des valeurs exactes F1 à F10 de `generation/compile.py` (dictionnaire FAM).
   - Les liens suivent la convention des cascades existantes (voir `generation/dsl/99.py`) : `dep→tri` en suite, `tri→@2` en oui « dans tous les cas », `@k→@k+1` en non, des transverses entre diagnostics proches, des retours vers une urgence.
   - Ajoute `"lignes": [indices]` aux nœuds dont la fiche a un tableau Protocole. Choisis les lignes dans `faits_fiche_auditee`.
   - Garde `faits_fiche_auditee` dans le squelette pour la traçabilité.
   - **Chaque chiffre, dose, seuil, durée et code vient mot pour mot de `faits_fiche_auditee` ou de la fiche.** N'écris aucun chiffre absent de la fiche.
   - Écris en phrases entièrement verbales, sans « ! » ni « ? » hors des questions.
   - Les formes graves d'une entité moins urgente (convulsions, Na < 120…) vont dans le nœud `tri` comme urgences immédiates, sans changer l'urgence du nœud.
4. Écris `algo/<n>.py` selon `CONSIGNE_ALGO.md`. Les dx ciblés sont les `id` des nœuds du squelette. Remplis `vigilance/<n>.md` avec un contenu réel.
5. `python3 reconstruire_un.py <n>` doit afficher VERT (cascade et algorithme).
6. `python3 "$C/concordance_cascade_fiches.py" "$CASCADE_MASTER"` (sans numéro), puis lis ta section de `$C/concordance/CONCORDANCE.md`. **0 écart exigé.** Si le fichier paraît tronqué, relance la commande.
7. Si tu penses qu'une **fiche** se trompe, ne la modifie jamais : note-le dans ton rapport, avec la référence exacte.

## Interdits
- Ne touche qu'à tes SSP.
- N'écris ni dans les fiches `json_*`, ni dans `passation/`, ni dans le fichier de coordination.
- Pas de git. Pas de `--provisoire`.

## Fin
Si ton contexte s'épuise, arrête-toi après un SSP VERT à 0 écart et donne ton rang de reprise.

Rapport (8 lignes au plus), par SSP :
- VERT ou non ;
- le résultat de la concordance ;
- tes désaccords éventuels avec la fiche.
