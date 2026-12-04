# Consigne — révision des algorithmes ABEMC sous la porte des skills (vague 2)

Les 125 algorithmes existants ont été écrits SANS les skills médicaux. Ta tâche est de réviser ta plage en appliquant ces skills, jusqu'au VERT de `construire_algo.py` (sans `--provisoire`).

Exporte dans CHAQUE commande bash :
```
export CASCADE_MASTER=/home/claude/atelier/master CASCADE_OUTILS=/home/claude/atelier/outils CASCADE_TREES=/home/claude/organigramme-examen-federal/Cascade-SSP-Trees
cd /home/claude/atelier/outils/algo
```
Lis d'abord `/home/claude/atelier/CONSIGNE_ALGO.md` (règles de forme et de contenu), puis le modèle validé `99.py` et sa vigilance `vigilance/99.md`.

## Par lot de 5 SSP
1. `python3 porte_skills.py charger <n1> <n2> <n3> <n4> <n5>` : lis EN ENTIER les 6 skills affichés et applique-les. C'est bloquant : sans ce chargement AVANT ta modification, la construction refuse.
2. Pour chaque SSP du lot :
   - `python3 construire_algo.py <n>.py` : note les défauts médicaux signalés (ordre du danger, urgence sous-estimée, urgence atteinte par défaut).
   - `python3 ../generation/digest.py $CASCADE_MASTER <n>` (Phase_A §4 et §10, drapeaux s4) et `python3 noeuds.py <n>`.
   - Remplis `vigilance/<n>.md` avec un contenu réel (aucune rubrique « (à remplir) ») : statut des fiches, chaque urgence immédiate `dx:<id>`, les DD pièges, les seuils sans source, une règle concrète par skill.
   - Révise `<n>.py` : corrige l'ordre du danger (réordonne les questions ; une clé `"derogation": "<raison clinique>"` n'est permise que si le geste moins grave doit vraiment précéder, par exemple une glycémie capillaire), toute urgence sous-estimée, toute question piège, tout seuil faux. Vérifie chaque urgence et chaque DD contre Phase_A §4 et §10.
   - `python3 construire_algo.py <n>.py` doit afficher **VERT**.
3. Passe au lot suivant.

## Interdits
Ne touche qu'aux fichiers de ta plage : `<n>.py`, `vigilance/<n>.md` et `.porte/<n>.*`. Pas de git, pas d'autre fichier, pas de `--provisoire`. N'écris aucune dose absente des fiches.

## Fin
Si ton contexte s'épuise, arrête-toi après un SSP VERT. Rapport de 5 lignes au plus : SSP VERT, rang de reprise, SSP bloqués et pourquoi, corrections médicales notables.
