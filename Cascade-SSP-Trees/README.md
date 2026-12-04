# Cascade-SSP-Trees

Ce dossier contient les algorithmes décisionnels des 125 SSP monographiques de l'examen fédéral. `index.html` les ouvre tous.

- `CODE_algorithme.html` est l'algorithme binaire étagé en moyeu et couloirs (ABEMC). Chaque question est fermée (oui ou non). É1 écarte les urgences vitales, É2 trie le patient, puis les étages É3 précisent le profil. Le bouton « Jouer le cas » allume votre chemin. La carte se règle à 70, 75 ou 80 % de l'écran et s'imprime en A4 à l'italienne.
- `CODE_arbre_decisionnel.html` est l'ancienne carte des diagnostics. `CODE_squelette.json` et `CODE_arbre_decisionnel.json` portent le contenu des fiches.
- `_outils/` contient les sources : `algo/<n>.py` (questions), `dsl/<n>.py` (fiches-nœuds), `construire_algo.py`, `gabarit_algo.html`, `verifier_tous.py` et les consignes de rédaction.
- `_pilotes/` contient le pilote S7.5 avec les quatre versions comparées.
- `MANIFEST.json` donne l'empreinte sha256 de chaque fichier.

La source de vérité reste le dossier Master sur le PC. La copie passe par le toolkit LightSpeed-SuperNova. Les questions des algorithmes sont nouvelles et attendent une relecture médicale.
