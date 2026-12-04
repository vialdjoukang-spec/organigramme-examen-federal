# Génération des cascades 057 → 248

- `triage.py <racine_master> <de> <à>` : circuit, nombre de DX, slop du 24 novembre, cascade existante (0 jeton).
- `digest.py <racine_master> <num…>` : condensé d'un SSP (Phase_A §4 et §10, par DX : physiopathologie, drapeaux rouges, lignes du protocole) pour écrire le squelette.
- `dsl/<num>.py` : squelette compact écrit par Claude (étages, nœuds, liens) ; source de vérité éditoriale.
- `compile.py dsl/<num>.py` : DSL → `<CODE>_squelette.json` dans `arbre_decisionnel_<CODE>/`, puis `construire_arbre.py` (VERT/ROUGE, HTML).
- Reconstruction globale après audit des fiches : `construire_toutes_cascades.py` (inchangé).
- Le SSP 057 a été écrit directement en JSON (`57_S3.6_squelette.json`).
- `reconstruire_cache.py <racine_master>` : reconstruit seulement les cascades modifiées (registre sha256 `.cache_cascades.json`, preuve : 2e passage = 48 sautées).
