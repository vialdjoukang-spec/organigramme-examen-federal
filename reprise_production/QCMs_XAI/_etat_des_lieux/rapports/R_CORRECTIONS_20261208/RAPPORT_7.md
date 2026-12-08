# Rapport 7 — lot correctif après RE3_CONTRE_AUDIT_INDEPENDANT.md (sha256 96febe5d…, commit 74f9c900)
Auteur : Leona — 08.12.2026 (Zurich). Pas de contre-audit dans ce lot (rôle de l'auditeur indépendant).

## Fichiers
Sauvegardes `avant_corrections_20261208h_*` (= état du lot 6). Scripts rejouables depuis ces sauvegardes, idempotents : `lot7_common.py`, `lot7_G_refs.py`, `lot7_G_r1.py`, `lot7_G.py`, `lot7_F.py`, `lot7_listes.py`. Ne pas les relancer sur une sortie du lot 7. `correct`, format, ids, ordre, `ssp`, `sequence`, `media` inchangés, sauf FT9-067 et GT9-045 (clé réorientée, voir M3).
| Fichier | avant (= lot 6) | après |
|---|---|---|
| G/tour9/vague01_qcm.json | dcc627af… | 7817d0e5… |
| G/tour9/vague02_qcm.json | 076f80f6… | ea3c4921… |
| G/tour9/vague03_qcm.json | 0c8a2aa7… | 1912850b… |
| G/tour9/vague04_qcm.json | f94e6e9b… | 475729d6… |
| G/tour9/vague05_qcm.json | 52ea5579… | c9dfdb1e… |
| F/tour9/qcm.json | d509a9dc… | 8493f273… |
| _referentiels/longmenu_listes.json | 18c96e00… | 8281a510… |

## Priorité 1 — doses (échec critique)
- **Les 7 cités** : FT9-005 (métronidazole 3 × 250 mg/j 5–7 j, ou tinidazole 2 g en dose unique ; antigène de contrôle à 2–3 semaines), FT9-031 (cyanocobalamine 1 000 µg IM un jour sur deux jusqu'à l'amélioration de l'hémogramme, puis 1 000 µg par mois), FT9-038 (phosphate élémentaire 500 mg ×2/j titré tous les 3–4 jours, calcitriol 0,25 µg 1–2 ×/j ; vitamine D 100 000 UI/2 semaines ×2 mois puis 2 000 UI/j), FT9-074 (ramipril 1,25 mg/j au départ pour un DFG de 20–50, doublé toutes les 2–3 semaines, 5 mg/j au plus : AIPS Triatec 08/2026), FT9-079 (sulfate ferreux 200 mg = 65 mg de fer, 1 cp/j, un jour sur deux si intolérance ; BSG 2021), GT9-005 (ATRA 45 mg/m²/j en 2 prises ; fibrinogène > 1,0–1,5 g/l, plaquettes > 30–50 G/l, INR < 1,5 ; l'ancien « entre 1,0 et 1,5 g/l » est corrigé), GT9-095 (aspirine 150–300 mg puis 75–100 mg/j ; prasugrel 60 mg puis 10 mg/j, 5 mg si < 60 kg ; patiente de 74 ans et 66 kg = 10 mg/j).
- **Recherche exhaustive (F9 + G9, tous les items de traitement, urgence ou iatrogénie)** : doses ajoutées en plus des 7 : FT9-029 (thiamine 200 mg ×3/j IV avant le glucose), FT9-049 (sulfate ferreux), GT9-052 (dapagliflozine/empagliflozine 10 mg/j, spironolactone 25 mg/j, ramipril 1,25 mg/j ou sacubitril/valsartan 49/51 mg ×2/j, bisoprolol 1,25 mg/j), GT9-079 (0,5 ml IM, 2–6 mois d'intervalle), GT9-008 (cétirizine 10 → 40 mg/j), GT9-060 (propranolol 60–80 mg/4 h, hydrocortisone 300 mg puis 100 mg/8 h, PTU ou méthimazole, iodure 5 gouttes/6 h), GT9-066 (amoxicilline-clavulanate 2,2 g/8 h + clindamycine 600 mg/6 h), GT9-037 (albumine 8 g par litre d'ascite évacué). Dernier balayage automatique : plus aucun item de traitement sans dose dans F9 et G9.
- **Non traités, jugés sans objet** : FT9-082 (vaccins, schéma renvoyé au plan suisse), FT9-059 (plasmaphérèse, geste), GT9-023 (oxygénothérapie sans débit chiffré), GT9-040 (PPC, réglage), FT9-032, 039, 040 (questions de diagnostic). À juger.

## M1 — R1 de G9 au critère large
59 R1 réécrits (notion amont : définition, classification ou différentiel, sans la clé ni sa paraphrase) : GT9-001, 003, 004, 006, 008, 009, 010, 012, 013, 014, 015, 018, 019, 021, 022, 023, 025, 028, 029, 030, 031, 032, 034, 035, 037, 038, 039, 041, 042, 046, 047, 048, 049, 052, 053, 056, 058, 060, 061, 062, 068, 069, 073, 074, 075, 077, 078, 079, 081, 082, 084, 085, 086, 087, 092, 093, 095, 097, 098. Les 17 cités + 5 partiels sont inclus. Chaque R1 porte une référence réelle (auteurs, revue, volume, pages).

## M2 — R2 « Conduite suisse » de G9
Les 25 R2 listés par l'auditeur (GT9-001 à 020 ; 053, 067, 088, 092, 099) deviennent des notions de fond avec référence réelle. R2 ajoutés après extension du détecteur (m10) : GT9-026, 027, 028, 035, 043, 057, 072, 075, 093, qui restituaient la clé ou sa conduite. GT9-003 retitré. GT9-013 : R1 « Prurit chronique : définition », R2 « critères de Hanifin et Rajka » (survol corrigé). GT9-020 : R2 « Évaluation de l'intensité du prurit » (survol corrigé). GT9-031 : R2 source = EASL 2009 et Bergasa 2005 ; la source « Signe de Courvoisier » est remplacée par Fitzgerald 2009 en correction. Il reste 2 R2 intitulés « Conduite » (GT9-072 réécrit, GT9-078 : prise en charge d'un effet indésirable, non la clé).

## M3 — doublons fonctionnels (angle de la clé changé, tour 9 seulement)
- **FT9-090** (vs FT10-065) : phimosis de l'enfant de 9 ans, première intention = dermocorticoïde local ×2/j (clé D), distracteurs : circoncision, décalottage forcé, antibiotiques, abstention.
- **FT9-095** (vs FT7-015) : dissection de type A avec tamponnade, clé E = bloc opératoire immédiat, sans drainage du péricarde.
- **FT9-067** (vs FT8-022) : menu long, clé « Glomérulonéphrite aiguë post-streptococcique » (ancienne : syndrome néphrotique) ; 4 termes ajoutés à la liste des diagnostics.
- **FT9-038** (vs FT14-054) : ostéomalacie hypophosphatémique après carboxymaltose ferrique (clé B). **Écart** : ssp F221 (carences nutritionnelles) ne colle que de loin.
- **FT9-064** (vs ST22-024) : mécanisme de l'hypoalbuminémie du brûlé (clé A), `calcul` vidé ; ssp F223 (albuminémie) conservé.
- **GT9-045** (vs ST2-013) : l'image réelle (CC BY 3.0) interdit de changer le diagnostic ; menu long « examens » : « Dosage du complément C4 » pour écarter un déficit en C1-inhibiteur ; voisins : tryptase, IgE spécifiques pour les aliments, anticorps antinucléaires, CRP, IgE totales ; 4 termes ajoutés à la liste des examens.
- Autres tours non touchés.

## Mineurs
- m1 : URL mediX → https://www.medix.ch/wissen/guidelines/vitamin-b12-mangel/ (FT9-033, GT9-054, FT9-031).
- m2 : GT9-071, la cible « 4,5–5,0 » n'est plus attribuée à l'ESC 2022 (retirée, « haut de la norme ») ; contrôle de la kaliémie toutes les 1–2 h ajouté. GT8-080 hors périmètre, non touché.
- m3 : FT9-079, BSG 2021 (endoscopie après 50 ans ou signes d'alarme ; aucune recommandation SSG).
- m4 : FT9-037, texte de la 2e année (recommandations 2012 : 600 UI/j années 2–3 ; amendement 2016 : 600 UI dès 2 ans pour les groupes à risque, l'enfant de 18 mois en est) ; R1 StatPearls ALP ; 2 sources R1 complètes ; « smarter medicine » retiré du R1.
- m5 : FT9-033 R1 mentionne la vitamine B12.
- m6 : GT9-031 R2, FT9-008 R1, FT9-037 R1 : références complètes (LAGH art. 21 al. 1 let. a et b, art. 6).
- m7 (partiel) : sources de rappel < 40 caractères : 353 → 236 ; les R1 et R2 réécrits ont des références complètes ; 6 abréviations certaines développées (ERC 2025, IMWG 2014, CPP art. 253, GINA 2024, KDIGO 2024). **Reste** 236 sources courtes sur 152 items (RMS, mediX, HUG, AIPS, OFSP), à développer item par item.
- m8 : 100 items F9 et 1 item G9 : renvois « Référentiel interne » et « extrait : …txt » retirés des sources de correction. Conséquence : la caractéristique n° 63 (source suisse) n'était tenue que par ce renvoi ; elle est retirée de `caracteristiques` pour 34 items F9 sans source suisse ; 2 erreurs G9 préexistantes (GT9-012, 085) disparaissent aussi.
- m9 : R1 neutralisés (FT9-051, 061, 021, 091 ; GT9-042, 006, 041, 049, 093 par la réécriture).
- m10 : détecteur étendu à R1 et R2, sur G9 et F9 (`/tmp/l6/det2.py`) : restent 8 alertes de simple recouvrement de mots, jugées sans fuite (GT9-003 R2, 020 R1, 051 R2, 052 R2, 064 R2, 093 R2, 100 R2, FT9-024 R1).
- m11 : GT9-027, « dose de couverture de stress ».
- m12 : surveillance seulement, aucun changement.
- Hors RE3 : FT9-002 (différentiels réécrits ; BLOQUANT contre FT10-035), FT9-031 (réponse sans la dose, la dose reste dans l'explication ; BLOQUANT contre GT9-054 sinon).

## Contrôles (08.12.2026, Zurich)
- Anti-clone avec et sans G/tour11 : 0 BLOQUANT sur les 6 fichiers (`anti_clone_lot7_20261208i.json`). Deux BLOQUANT apparus en cours de lot (FT9-002 vs FT10-035, FT9-031 vs GT9-054) sont levés (noeud 0,20 et 0,18). Doublons du M3 : FT9-038 vs FT14-054 0,374 ; FT9-090 vs FT10-065 0,209 ; FT9-095 vs FT7-015 0,254 ; FT9-064/ST22-024, FT9-067/FT8-022 et GT9-045/ST2-013 ne figurent plus parmi les 5 voisins les plus proches.
- `controles.py` en diff avec les sauvegardes : aucune erreur nouvelle ; 3 erreurs de moins (GT9-012, GT9-085, FT9-090 « déclare 68 »). `verifier_items` : 0 hit. Cohérence (pourquoi_pas, plus_fausse, K′, listes de menus longs, noeud, crochets des sources) : 0 écart.
- Lettres de clé inchangées : G9 A14 B15 C16 D14 E11 ; F9 A15 B14 C15 D15 E14. Ratio clé / 2e plus long ≤ 1,15 (max 1,11). Clé strictement la plus longue : v01 1/11, v02 0/11, v03 2/11, v04 2/14, v05 2/11, F9 10/64 (avant 7).

## Résiduels et écarts
- Références : 53 sur 73 confrontées à Crossref (revue, volume, première page) ; 20 de mémoire (liste dans `sources/EXTRAITS.md`) ; aucun texte intégral relu sauf AIPS Triatec, BSG 2021, mediX B12, Ta et al.
- Doses retenues d'après pages et synthèses (RMS 2011, EFNS, ELN, ESC, ATA, EAACI, EASL, EAU) : à recouper au texte intégral.
- GT9-052 : sacubitril/valsartan 49/51 mg d'après l'information professionnelle, non relue.
- FT9-038 : réorientation, ssp lâche. GT9-045 : l'item devient une question d'examen.
- `_referentiels/longmenu_listes.json` modifié (+8 termes, sauvegarde `longmenu_listes.avant_corrections_20261208h.json`) ; le fichier n'est pas dans la branche avant ce push.
- Anti-clone A_RELIRE (≥ 0,40, noeud < 0,30) restent nombreux (non bloquants).
