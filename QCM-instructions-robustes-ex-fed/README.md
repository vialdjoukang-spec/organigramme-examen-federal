# QCM-instructions-robustes-ex-fed

Pack JSON autonome regroupant l'intégralité des directives, règles médicales suisses, cahier des charges (75 caractéristiques), catalogue de skills et pipeline de validation 0-token utilisés pour produire et auditer les QCMs de l'**Examen Fédéral de Médecine Humaine Suisse (EFMH CK/CS)**.

## Contenu du dossier

1. `01_manifeste_et_directive_maitre_qcm_v2.json` — Verrous absolus (100 % abonnement / 0 API payante, lecture seule sources), texte intégral de `DIRECTIVE_MAITRE_QCM_V2.md` (Sections 1 à 4, dont **Section 4 : Calibration Difficile Type Examen Fédéral IML/FMH**), métadonnées du plan maître 20'000 QCMs sur 2'816 DD, et inventaire des PDFs de référence.
2. `02_cahier_des_charges_75_caracteristiques.json` — Cahier des charges complet, sommaire des 75 caractéristiques, spécification des 4 formats (`Type A`, `Kprime`, `LongMenu`, `Sequence`), règles d'étanchéité/anti-indices, et un exemple réel validé VERT V2 Section 4 (`Question_1003`).
3. `03_skills_deploys_et_catalogue_1026.json` — Inventaire complet des 46 skills déployés (descriptions + scripts Python), groupes et métadonnées du catalogue maître de 1'026 skills, et bilan ROI 0-token.
4. `04_pipeline_validation_0token_et_audit_adversarial.json` — Chaîne complète de production et contrôle : 4 scripts 0-token, patch chirurgical (`patch_substring.py`), protocole d'audit médical adversarial indépendant, génération de shards 20k et captures QA jalons.
