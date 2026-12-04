# Cascade-SSP-Trees

Ce dossier contient les arbres décisionnels (cascades) des SSP de l'examen fédéral. Chaque SSP a son dossier `NNN_SSP_CODE/`, rangé par groupe et par système.

- `index.html` liste toutes les cascades et ouvre chacune d'elles.
- `CODE_arbre_decisionnel.html` est la cascade interactive. Elle se lit seule, sans serveur.
- `CODE_squelette.json` est la source de la cascade. `CODE_arbre_decisionnel.json` contient les données compilées.
- `MANIFEST.json` donne l'empreinte sha256 de chaque fichier copié. Une nouvelle copie n'écrit que les fichiers changés.

La source de vérité reste le dossier Master sur le PC. La copie vers ce dépôt se fait avec le toolkit LightSpeed-SuperNova (`supernova.py pack` sur le PC, puis `unpack` dans le clone).
