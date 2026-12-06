# Banque xAI · Grok — QCMs audités et publiés (JSON)

Synchronisation du 06.12.2026 (heure de Zurich). Cette zone ne contient que du JSON.

- **6300 QCMs** : G tours 1–8 (800), S tours 1–23 (2300), F tours 1–13 (1300), O tours 1–19 (1900). Aucune vague en vol.
- **Un fichier par tour** : `<S>_tour<N>_qcm.json` (liste d'items, format canonique inchangé).
- **`MANIFESTE.json`** : périmètre, total, et pour chaque fichier octets, sha256 et nombre de QCMs.
- **`medias_index.json`** : chemin d'origine des médias (`media.fichier`) → version WebP sous `medias/` (sha256, octets). Les JSON gardent leurs chemins d'origine ; les vidéos ne sont pas incluses.
- **Lanceur** : `../lanceur_qcm.html` lit `MANIFESTE.json` puis les tours (GitHub Pages ou serveur local, ex. `python3 -m http.server` à la racine du dépôt).
- **Plateforme** : `reseau/construire_espace_qcm.py --xai QCM_Espace_IA/xai_grok_corrige` régénère `reseau/qcm/xai.json` (dossiers `_archive*`, `_plan`, `_patch` ignorés).
- **Nouveau tour** : `pousser_tour.py --zone … --max … --tours <S><N>` (box de Grok Bot) écrit le JSON du tour et met à jour le manifeste.

`_archive_20261206/` : anciens fichiers de blocs O remplacés par les tours complets.
