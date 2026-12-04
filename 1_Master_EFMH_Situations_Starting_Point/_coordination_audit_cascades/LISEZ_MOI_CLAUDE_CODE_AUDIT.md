# À lire par Claude Code avant chaque SSP audité : cascades et algorithmes

Vial impose cette coordination : l'audit des fiches et les cascades décisionnelles avancent en parallèle, et aucun des deux ne doit casser l'autre.

## Ce qui existe déjà
- 125 SSP monographiques ont une cascade (`arbre_decisionnel_<CODE>/`) et un algorithme ABEMC (`<CODE>_algorithme.html`). La liste et l'état de chacun figurent dans `ETAT_CASCADES_POUR_AUDIT.md` et `etat_cascades.json`.
- La plupart reposent sur des fiches **non auditées**. Chaque page affiche alors un bandeau rouge « provisoire ».
- Plusieurs reposent sur des fiches à **gabarit caché** relevées par ton propre scan (039, 133, 248…). Leur contenu clinique vient en partie de règles classiques, pas des fiches.

## Ce que tu dois faire après la livraison auditée d'un SSP
1. Ne supprime jamais le dossier `arbre_decisionnel_<CODE>/`. Si tu renommes le dossier du SSP (suffixe `_Aud_Neon1`), garde ce sous-dossier à l'intérieur.
2. Relance `python "<_outils_cascade>\algo\etat_coordination.py" "<Master>"`. Le tableau signale alors le SSP « à reconstruire ».
3. Relance `python "<_outils_cascade>\generation\reconstruire_cache.py" "<Master>"`. Seules les cascades dont les fiches ont changé sont reconstruites.
4. Note le SSP dans `REPRISE_AUDIT_ETAT_COURANT.md` à la ligne « Cascades à reprendre ». L'algorithme du SSP sera revu sous la porte des skills, avec les fiches auditées.

## Ce que l'audit doit corriger dans les fiches (signalé par le travail des cascades)
Voir `SIGNALEMENTS_CASCADES.md` (S-004, S-005, S-013 à S-017). Points principaux :
- 248 : la ligne L1 des fiches propose le charbon activé pour tous les toxiques, y compris les caustiques et le CO.
- 133 : les fiches DX.8 à DX.17 sont creuses (gabarit).
- 136 à 139 : des fiches n'ont pas de tableau « Protocole ».
- 039 : la durée de l'aura diffère entre Phase_A et DX.3 (ICHD-3 : de 5 à 60 minutes par symptôme).

## Porte des skills (bloquante pour toute nouvelle écriture d'algorithme ou de nœud)
`porte_skills.py charger <n>` affiche les 6 skills médicaux requis et ouvre le fichier `vigilance/<n>.md`. Ensuite, `construire_algo.py` et `compile.py` refusent tout fichier écrit avant ce chargement ou dont la vigilance est incomplète. Ils refusent aussi toute urgence sous-estimée par rapport à sa fiche et tout étage qui place une fiche moins grave avant une fiche plus grave.
