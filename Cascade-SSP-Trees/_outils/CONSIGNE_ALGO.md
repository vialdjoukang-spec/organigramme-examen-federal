# Consigne — algorithme décisionnel binaire étagé (carte « moyeu et couloirs »)

Vial a validé ce modèle. Le pilote est `algo/99.py` (SSP S7.5, vertiges) : **lis-le en entier avant ton premier SSP**, c'est la référence de forme, de ton et de profondeur.

Exporte dans CHAQUE commande bash :
```
export CASCADE_MASTER=/home/claude/atelier/master CASCADE_OUTILS=/home/claude/atelier/outils CASCADE_TREES=/home/claude/organigramme-examen-federal/Cascade-SSP-Trees
```

## Boucle par SSP
1. `python3 /home/claude/atelier/outils/generation/digest.py $CASCADE_MASTER <n>` : lis surtout Phase_A §4 et §10 (conduite décisionnelle) et les drapeaux rouges s4 de chaque DX.
2. `python3 /home/claude/atelier/outils/algo/noeuds.py <n>` : liste des fiches-nœuds à cibler (`dx:<id>`). Si le SSP n'a pas encore de nœuds compilés, écris d'abord `generation/dsl/<n>.py` selon `/home/claude/atelier/CONSIGNE_AGENTS.md`, compile-le (VERT) et vérifie la couverture (VERT).
3. Écris `/home/claude/atelier/outils/algo/<n>.py` : `SSP = (<n>, "<code>")`, puis `ETAGES`, `PASSAGES`, `Q`, `IMPASSES`, `SORTIES` au format EXACT de `99.py`.
4. `python3 /home/claude/atelier/outils/algo/construire_algo.py /home/claude/atelier/outils/algo/<n>.py` doit afficher VERT.

## Architecture (bloquant)
- **É1 · Écarter une urgence vitale** : une question fermée par urgence immédiate du SSP, ordonnée du plus létal au moins létal. Le « oui » mène à la fiche, le « non » descend.
- **É2 · moyeu de tri** : 2 à 4 questions qui classent le patient selon l'axe discriminant du SSP (profil temporel, terrain, mécanisme, localisation…). Chaque sortie ouvre un étage É3.
- **É3A… : 2 ou 4 étages de profil** (jamais 3 ni 5, pour la symétrie 2 × 2 ; un 5e étage d'exclusion est toléré s'il est indispensable). Dans chaque étage, 2 à 5 questions ordonnées de la plus grave à la plus bénigne.
- **Chaque question est fermée, à réponse oui ou non, et vérifiable au chevet** (interrogatoire, examen, test simple). Une question contient un seul critère discriminant (plusieurs signes équivalents peuvent s'énumérer par « ou »).
- Une sous-question (« oui » vers une autre question du même étage) est permise quand un test confirme le premier critère (ex. bêta-hCG après la clinique).
- **Toutes les fiches-nœuds sont atteintes** par un « oui » ou un « non ». Aucune question orpheline, aucune boucle.
- `PASSAGES` : une phrase par changement d'étage (« E1>E2 », « E2>E3A »…) qui dit ce que la réponse a établi et ce que le médecin cherche ensuite.
- `IMPASSES` : la conduite par défaut quand aucun profil ne se confirme (au moins une par SSP).
- `SORTIES` : pour les diagnostics bénins ou fonctionnels qui peuvent masquer une cause grave, une question de contrôle dont le « oui » renvoie vers la question qui rattrape la cause grave.

## Règles de contenu (bloquant)
- `q` : une question complète qui finit par « ? ». `pourquoi` : le mécanisme ou l'enjeu qui justifie la question. `comment` : le geste ou le test qui y répond au chevet. `lo` / `ln` : 1 à 4 mots qui résument la réponse.
- Phrases entièrement verbales, en français, sans « ! » ni « ? » hors de `q`. Aucune phrase nominale.
- Les critères, seuils et durées viennent des fiches (digest) ou d'une règle clinique classique et sûre. N'invente aucune dose. En cas de doute sur un seuil, formule le critère sans chiffre.
- Urgences suisses : 144.

## Fin
Ne touche qu'à tes fichiers `algo/<n>.py` (et `generation/dsl/<n>.py` si tu dois écrire des nœuds manquants). Pas de git. Si tu manques de contexte, arrête-toi après un SSP VERT. Rapport final, 8 lignes au plus : SSP VERT, SSP sautés et pourquoi, critères que tu as dû formuler sans chiffre faute de source.
