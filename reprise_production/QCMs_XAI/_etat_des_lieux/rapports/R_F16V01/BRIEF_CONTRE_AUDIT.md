# Brief de contre-audit — F tour16 vague01

À réaliser par un auditeur distinct de l'auteur. Fichier : F/tour16/vague01_qcm.json (sha256 54cccc7d2af055d92da11fcb85ae8a4c9895e435312dcc030240a942ce740037). Rapport : RAPPORT.md (et son .sha256).

1. Fond médical et doses complètes de chaque item, contre les copies dans sources/ (citations verbatim).
2. Clé unique et défendable ; distracteurs plausibles et faux pour une raison énoncée (pourquoi_pas) ; K′ sans affirmation ambiguë.
3. Les 13 A_RELIRE, en priorité 011/OT4-027, 004/OT2-025, 013/FT5-099 : jugement de doublon pédagogique.
4. Points de doute du rapport : 011 dose de plasma (AIPS adulte), 006 « risque élevé » G2A3, 003 seuil d'anticoagulation du flutter, 013 source EyeWiki seule, sources WebFetch et miroir AIPS.
5. Français, absence de marques et de noms de villes, cadres de soins, rappels (2 par item), nœud.
6. Relancer : assembler (sans --write), verifier_items, controle75_rejeu, anti_clone.py --out.
Ne rien publier ni pousser.

## Contre-audit ciblé v2 (08.12.2026, 17:22, heure de Zurich)

Fichier v2 : F/tour16/vague01_qcm.json, sha256 1ad81765f209bfdebb5134bea8057e14d37afa3a2cd9b19707e7dc393c707c97. Rapport : RAPPORT.md, sha256 bfbb7d40aebcc07a034788736d56ded44aa4524e94a2fdf066faa58259c74c8d (section « Corrections après contre-audit »). Les points 3 et 4 ci-dessus sont remplacés par la liste suivante.

Items à contre-auditer en entier (nouveaux ou réécrits) : FT16-003 (flutter, apixaban au long cours), FT16-004 (ondes T V1–V4 après 16 ans), FT16-011 (carence en vitamine K et cholestase), FT16-013 (myosis serré, hémorragie protubérantielle).
Items à vérifier sur le point corrigé : FT16-001 (bicarbonate 8,4 %, poids, déficit de base), FT16-002 (céfazoline 2 g/8 h, clairance 36 ml/min), FT16-009 (KCl 30–50 mmol/j), FT16-006 (légende KDIGO), FT16-017 (K/P/Mg chiffrés, 38 kg), FT16-016 (sevrage), FT16-019 (atropine, odeur d'ail), FT16-020 (citation sans marque).
Contrôles transversaux : absence de marque (citations, noms de fichiers) ; arbitrages FT16-002 / FT6-069 (0,437) et FT16-004 / OT2-039 (0,48, décision inverse voulue) ; sources secondaires signalées (OpiCalc pour ESC 2024, manuel OP) ; anti-clone contre la banque à jour (F/tour9 bouge encore).
Ne rien publier ni pousser.

## Contre-audit ciblé v3 (08.12.2026, 18:10, heure de Zurich)

Fichier v3 : sha256 3601fabd86d57f5514be9bfe56c3c4f60e510bd37f371974009e0c08990c34d5. Rapport : RAPPORT.md, sha256 c364de894ed65e6a3240f1235459db40bbcc59ab568616b5ef6f5a777927af2c (section « Corrections après CONTRE_AUDIT_V2 »). À revérifier : FT16-009 (majeur), FT16-003, 013, 017, 002, 020. Contrôles transversaux : absence de marque, citations verbatim, anti-clone contre la banque à jour. Ne rien merger.

## Contre-audit ciblé v4 (08.12.2026, 18:02, heure de Zurich)

Fichier v4 : sha256 ed0c744937bca3f131429f47b889f90315f9c951cf533ed553e37e506146df0a. Rapport : RAPPORT.md, sha256 c84b126fd93d1f1273d0293db3f9ec51fceeb4689e33f27cae5690925668d237 (section « Corrections après CONTRE_AUDIT_V3 »). À revérifier : les 7 mineurs du CONTRE_AUDIT_V3 (FT16-009 ×3, FT16-003, FT16-013 ×2, FT16-017). Contrôles transversaux : citations verbatim, marques, anti-clone contre la banque à jour. Ne rien merger.
