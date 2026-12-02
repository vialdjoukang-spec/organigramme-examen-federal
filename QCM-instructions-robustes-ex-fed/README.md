# QCM-instructions-robustes-ex-fed

Pack autonome de directives, référentiels structurés et prompt maître pour produire et auditer des QCMs difficiles, loyaux et rigoureusement sourcés pour l'**Examen Fédéral de Médecine Humaine Suisse (EFMH CK/CS)**.

> **Principe fondamental** : le fichier `.json` unitaire par question est l'unique forme de sortie de vérité ; l'interface HTML applicative reste légère et aisément transportable en étant alimentée dynamiquement par les index et shards JSON (`index_qcm.json`, `menus.json`, `shards/{G,S,F,O}.json`).

## Contenu du dossier

0. **`PROMPT_MAITRE_PRODUCTION_QCM_EFMH.md`** — **Prompt Maître complet et structuré** pour la production et l'audit adversarial de QCMs EFMH difficiles : référence explicite vers ce dépôt GitHub, verrous absolus, calibration Section 4 IML/FMH, **sourçage obligatoire bloquant dans chaque correction**, contrat JSON V2 strict et pipeline 0-token.
1. `01_manifeste_et_directive_maitre_qcm_v2.json` — Verrous absolus (choix API/abonnement exclusif à l'utilisateur, jamais décidé de façon autonome par l'IA ; lecture seule des sources ; JSON = source de vérité / HTML allégé ; **sourçage obligatoire bloquant**), texte intégral de la `Directive Maître QCM V2` (Sections 1 à 5) et métadonnées du plan maître 20'000 QCMs.
2. `02_cahier_des_charges_75_caracteristiques.json` — Cahier des charges complet (75 caractéristiques), spécification des 4 formats (`A`, `Kprime`, `LongMenu`, `Sequence`), règles d'étanchéité candidat et exemple complet validé `VERT` V2 Section 4 (`Question_1003`).
3. `03_skills_deploys_et_catalogue_1026.json` — Inventaire des 46 skills déployés (descriptions + scripts Python), groupes et métadonnées du catalogue maître de 1'026 skills, et bilan ROI 0-token.
4. `04_pipeline_validation_0token_et_audit_adversarial.json` — Chaîne de validation déterministe 0-token (4 scripts), patch chirurgical (`patch_substring.py`), protocole d'audit adversarial indépendant, construction des shards JSON 20k et captures QA par jalons.
5. `05_cartographie_ssps_et_differentiels.json` — **Cartographie structurelle pure des 248 SSPs PROFILES et de leurs 3'883 diagnostics différentiels** (`numero`, `id`, `code_profiles`, `tranche`, `nom_ssp`, `code_dx`, `titre`, `cim10`, `categorie_urgence`) — **strictement sans contenu didactique de cours**.
