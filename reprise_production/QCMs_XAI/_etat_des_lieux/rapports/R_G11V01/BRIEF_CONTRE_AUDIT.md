# Brief de contre-audit — G tour11 vague01

À réaliser par un auditeur distinct de l'auteur. Fichier : G/tour11/vague01_qcm.json (sha256 4281d1a5e96cee8244983a2e316fea1981dbe115fc5e477221c09c4f1fc8fc2b). Rapport : RAPPORT.md (et son .sha256).

1. Fond médical et doses complètes de chaque item, contre les copies dans sources/ (citations verbatim).
2. Clé unique et défendable ; distracteurs plausibles et faux pour une raison énoncée (pourquoi_pas).
3. Les 5 A_RELIRE (002, 007, 014, 015, 016) : jugement de doublon pédagogique, en particulier 002/GT9-019 et 015/GT10-098.
4. Les points de doute listés dans le rapport (006 plafond adrénaline, 010 transfusion, sources WebFetch et miroir AIPS).
5. Français, absence de marques et de noms de villes, cadres de soins, rappels (2 par item), noeud.
6. Relancer : assembler (sans --write), verifier_items, controle75_rejeu, anti_clone.py --out.
Ne rien publier ni pousser.

## Contre-audit ciblé v2 (08.12.2026, 17:22, heure de Zurich)

Fichier v2 : G/tour11/vague01_qcm.json, sha256 0002a205c59ca32d8a7bc14b548409ff97bc432899a67a3c1da59fc869274c21. Rapport : RAPPORT.md, sha256 08438bd0b1c709a0cc2123da8ddd001afdda24f66fc58878949524ce643a0d81 (section « Corrections après contre-audit »). Le point 3 ci-dessus est remplacé par la liste suivante.

Items à contre-auditer en entier (nouveaux) : GT11-002 (relais linagliptine, MRC G4), GT11-007 (THM hors fenêtre, K′ −+−+), GT11-015 (ESPEN 2023, K′ −−+−).
Items à vérifier sur le point corrigé : GT11-004 (doses JTA de crise), GT11-008 (létrozole, Legro 2014), GT11-006 (poids 50 kg, 0,5 mg), GT11-010 (pp B), GT11-012 (KDIGO 2024, clé « au moins 0,8 g/kg/j »), GT11-014 (profil), GT11-018 (auteurs RMS).
Contrôles transversaux : absence de marque et de fabricant (libellés, citations, noms de fichiers) ; arbitrage GT11-016 / FT8-071 (0,482) ; anti-clone contre la banque à jour (G/tour9 bouge encore).
Ne rien publier ni pousser.

## Contre-audit ciblé v3 (08.12.2026, 18:10, heure de Zurich)

Fichier v3 : sha256 f0a58f5d517a2eb1445c5a2e2c37484a559a70f5712060f3924d4829d644f661. Rapport : RAPPORT.md, sha256 41cb79fb802df057ef157026dc472c0d54796762c4610a12e172c08189a1084b (section « Corrections après CONTRE_AUDIT_V2 »). À revérifier : GT11-014, GT11-007, GT11-004 (majeurs), GT11-002, 008, 010, 012, 015. Contrôles transversaux : absence de marque, citations verbatim, anti-clone contre la banque à jour. Ne rien merger.
