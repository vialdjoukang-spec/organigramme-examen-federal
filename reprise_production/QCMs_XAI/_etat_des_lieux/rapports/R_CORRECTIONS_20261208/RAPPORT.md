# Rapport de corrections — 08.12.2026 (heure de Zurich)
Auteur : Leona (exécutant). Script : `patch_corrections.py` (idempotent, repart des sauvegardes). Sources relues : `sources/`.

| Id | Fichier | Avant → après (clé) | Source relue |
|---|---|---|---|
| FT9-052 (CRITIQUE) | F/tour9/qcm.json | « Carboxymaltose ferrique en perfusion, possible à partir du 2e trimestre » (sans dose) → « Carboxymaltose ferrique, 1 g au plus par perfusion courte, le reste au moins une semaine après » ; vignette : besoin 1,5 g calculé sur 62 kg d'avant la grossesse ; D (EPO) → near-miss « 1,5 g en une seule perfusion » | SSGO avis n° 77 ; AIPS Ferinject 06/2025 (tableau 2, dose unique ≤ 1000 mg et ≤ 20 mg/kg, intervalle ≥ 1 semaine, CI 1er trimestre) |
| FT9-057 | F/tour9/qcm.json | « 6 mois puis tous les 2 à 3 ans » → « Électrophorèse et chaînes légères à six mois, puis annuelles ou sur symptômes » | Onkopedia MGUS, Stand September 2026, tableau 5 |
| GT9-042 | G/tour9/vague03_qcm.json | « AUDC, contrôle des acides biliaires, déclenchement dès 37+0 SA » → « Prurit traité par AUDC, dosage répété des acides biliaires, naissance à 37–39 SA » ; UDCA présenté pour le prurit seulement ; marque Ursofalk retirée du contenu | LUKS 2022 ; KSW ; RCOG GTG 43 (2022) |
| GT10-085 | G/tour10/vague05_qcm.json | aucun changement ; contrôles rejoués après retouche hub des rappels | Teede 2023 (rappels vérifiés) |

Retouches annexes : questions et vignettes ajustées pour les caractéristiques déclarées (n° 3, 18, 19, 68), `noeud` « conduite » → enum (traitement, examen), `aVerifier` soldés, 2 rappels par item F.
Contrôles rejoués : verifier_items 0 ; controle_75 aucune erreur nouvelle (FT9 : −9 erreurs ; GT9-042 : −4) ; ratios ≤ 1,033 ; anti-clone max 0,472 (< 0,48). Deux versions intermédiaires étaient BLOQUANT (FT9-052 0,514 vs GT10-094 ; GT9-042 0,496 vs GT2-093) : reformulées.
Sauvegardes : F/tour9/avant_corrections_20261208_qcm.json, G/tour9/avant_corrections_20261208_vague03.json.
Rapport machine : rapport.json (sha256 6d8dbcf18a6ff34054fa0bd0b88feea8dad3d3869a2651f794f9f53b0090de54).
