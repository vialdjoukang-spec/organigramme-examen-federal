# Rapport 5 — lot correctif après RE_CONTRE_AUDIT_INDEPENDANT.md (sha256 4ebf8c1d…)
Auteur : Leona — 08.12.2026 (Zurich). Pas de contre-audit dans ce lot (rôle de l'auditeur indépendant).

## Fichiers
| Fichier | sauvegarde (= dépôt avant lot) | après |
|---|---|---|
| G/tour9/vague01_qcm.json | 2b4deb76… | 6456457f… |
| G/tour9/vague02_qcm.json | ead4ddae… | 617c22a3… |
| G/tour9/vague03_qcm.json | ff5151a8… | d3686a1d… |
| G/tour9/vague04_qcm.json | 8e7f384d… | d8c190f9… |
| G/tour9/vague05_qcm.json | 9952006a… | 95f116a4… |
| F/tour9/qcm.json | da6bca67… | 32976b80… |
Sauvegardes : `avant_corrections_20261208f_*` à côté de chaque fichier. Scripts rejouables depuis les sauvegardes (idempotents) : `lot5_G.py`, `lot5_F.py`, `lot5_rappels.py`, `lot5_voisins.py`. `correct` et format inchangés partout.

## G/tour9
| Item | Correction |
|---|---|
| GT9-024 | Compression médullaire instable : chirurgie puis RT ; dexaméthasone 16 mg/j (NICE NG234, HUG, Patchell) ; anti-clone 0,351 |
| GT9-027 | Craniopharyngiome : HC 100 mg IV puis 200 mg/24 h (Ducor 2022, NG243) ; desmopressine 1–4 µg IV 1–2×/j (AIPS Minirin) ; Müller 2019 |
| GT9-038 | Énoncé b « glucosé 5 % seul » (faux) ; source NaCl NG243 ; plus_fausse d |
| GT9-002 | Cible « endocardite subaiguë sur valve native après soin dentaire » (BLOQUANT dérive vs GT3-033 levé) |
| GT9-066 | Paraphrase sortie de la citation |
| GT9-069 | Valeur 12,6 ; « insuline différée si K⁺ < 3,3 » ; iSGLT2 nuancé (HUG, AIPS) ; Kitabchi |
| GT9-071 | Torsades sous sotalol (144, Sion, K⁺ 3,0, Mg 0,60, créat 168) ; AIPS sotalol ; anti-clone 0,404 |
| GT9-073 | AASM 2024 ; fer IV hors AMM signalé |
| GT9-081 | Valaciclovir 1000 mg 3×/j 7 j, ≤ 72 h, adaptation rénale (AIPS Valtrex) |
| GT9-085 | pourquoi_pas b ajouté (S3 Juste) ; noeud traitement |
| GT9-087, -090, -091 | noeud ethique_droit, ethique_droit, abstention |
| Marques | DCI + [Marque] (GT9-062/069/073/079) ; « X® » → « [X] » dans les sources |

## F/tour9
- Doses : FT9-033 (B12 1000 µg IM j1, 3, 5, puis hebdo, puis 1–3 mois, mediX) ; FT9-085 (AAS 100 mg/j, Onkopedia) ; FT9-095 (esmolol 500 µg/kg en 1 min puis 50–300 µg/kg/min, AIPS Brevibloc, ESC 2024) ; FT9-097 (tamsulosine 400 µg/j, AIPS).
- Doublons réécrits (angle/cible distincts) : FT9-092 (viol à 60 h : ulipristal 30 mg, pas de PEP > 48 h, PEP 30 j CFIST 2025), FT9-089 (HCS entretien : HC 10–15 mg/m²/j, fludrocortisone, NaCl, ES 2018), FT9-015 (risque imminent : tériparatide 20 µg/j 18–24 mois puis antirésorbeur, SVGO 2020), FT9-001 (ABPA, ISHAM 2024), FT9-035 (N₂O : hydroxocobalamine 1 mg IM 1 j/2 ≥ 2 sem), FT9-045 (vitamine K, nourrisson allaité, 2 mg PO), FT9-078 (G6PD faussement normale, BSH 2020), FT9-004 (1re récidive CDI après vancomycine, motif +--+), FT9-011 (KDIGO 2022, iSGLT2), FT9-076 (SLiM, IMWG 2014).
- FT9-100 : voisin Migraine → Polyarthrite rhumatoïde (BLOQUANT 0,481 vs ST18-067 levé). noeud : FT9-012, -016, -022, -049 → diagnostic.
- Rappels 2 : 98 réécrits (90 par `lot5_rappels.py`, 10 avec les réorientations ; FT9-052 et -057 inclus : clé dévoilée). Contrôle : aucune clé dévoilée, aucun terme en double.
- Sources : `sources/EXTRAITS.md` (section lot 5) ; textes intégraux hors dépôt (box).

## Contrôles (banque à jour, 08.12.2026 18:00 Zurich)
- Anti-clone avec et sans G/tour11 : 0 BLOQUANT sur les 6 fichiers (`anti_clone_lot5_20261208f.json`).
- `controle_75` (diff avec sauvegardes) : aucune erreur nouvelle ; erreurs en moins : v02 −2, v05 −5 (4 noeud + K′ 085), F9 −12.
- `verifier_items` 0 ; cohérence pourquoi_pas, plus_fausse, signes K′, listes LM, enum noeud, crochets des sources : 0 écart.
- Ratio clé ≤ 1,15 partout ; clé strictement la plus longue : v01 1/11, v02 0/11, v03 2/11, v04 1/14, v05 2/11, F9 7/64.

## Écarts au re-contre-audit
- PEP : 30 jours (CFIST 2025), non 28 (ancien texte).
- Le champ `differentiels.noeud` n'est pas lu par l'anti-clone : les noeuds voisins ne biaisent pas le score ; corrigés pour le schéma seulement.
- FT9-004, FT9-015 : noeud `traitement` (suit le nouveau contenu), non la valeur m3 proposée.

## Résiduels
- F9 encore ≥ 0,48 (A_RELIRE, noeud < 0,30) : FT9-004 0,596 (vs FT15-082, 2e récidive CDI, fichier d'un autre agent), -034 0,559, -064 0,539, -015 0,518, -067 0,512, -038 0,510, -016 0,508, -006 0,495, -033 0,494, -095 0,485, -045 0,484, -071 0,483, -090 0,483.
- Voisins corrigés hors branche (box seulement, non poussés) : FT11-016 abstention, FT11-098 urgence, FT7-083 traitement, GT8-080 urgence, OT13-062 ethique_droit.
- Rappels 1 nommant encore la clé : FT9-018, -019, -037 (non traités, hors demande).
- Sources non relues aujourd'hui : ESCMID 2021, KDIGO 2022, IMWG 2014, BSH 2020, Patchell, Müller, mediX B12.
- Tériparatide et fidaxomicine : limitation LS (notée dans conduite_suisse).
