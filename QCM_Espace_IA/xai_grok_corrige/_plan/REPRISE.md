# Reprise — correction de la banque xAI (interrompue le 5.12.2026 vers 00 h 50 : limite hebdomadaire d'usage, reprise possible dès le 10.12 à 11 h)
- Copie de travail : ce dossier (3 400 items uniques, doublons retirés). Original intact : `../xai_grok/`.
- Règles : `_plan/CONSIGNE_COMMUNE.md` ; validateur `_plan/valider.py` ; fusion `_plan/appliquer.py`.
- Défaut 1 (K′) : plans `_plan/plan_kprime_lot{1..4}.json` (422 items, 645 bascules, distribution 0–4 uniforme). Fait partiellement : `_patch/kprime_lot1.json` (16 items), `_patch/kprime_lot3.json` (15 items) — à valider puis compléter.
- Défaut 2 (couverture ≥ 10 QCM/SSP) : 996 emplacements `_plan/production_{G,S1a,S1b,S2,S3,S4,S5S6,S7S8,S9}.json` → sorties `_nouveaux/<lot>.json` (rien de produit).
- Défauts 3 (43 images), 4 (121 corrections « Compendium » → AIPS), divers (37 types A à 4 propositions, 5 indices de longueur, 45 vignettes courtes, 8 séquences vides, OT2-079 mal typé) : à lancer APRÈS fusion des K′.
- Audit médical de 60 couples : sortie prévue `_plan/AUDIT_MEDICAL_COUPLES.md`.
