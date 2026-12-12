# Rapport 8 — lot correctif après RE4_CONTRE_AUDIT_INDEPENDANT.md (sha256 68650b47…, commit c025312e)

Date : 08.12.2026, 21 h (Zurich). Auteur : Leona. Périmètre : G/tour9 vague01–05 et F/tour9 (200 items) ; 79 items modifiés (F9 : 28 ; G9 : 51). Sauvegardes `avant_corrections_20261208j_*` = état du lot 7 (sha identiques au distant c025312e). Chemins relatifs à `_etat_des_lieux/rapports/R_CORRECTIONS_20261208/`. Scripts rejouables depuis ces sauvegardes : `lot8_common.py`, `lot8_F.py`, `lot8_G.py`, `lot8_G_r2.py` ; extraits : `lot8_extraits.py` ; inventaire : `inventaire_lot8_scan.py`, `inventaire_lot8_classer.py` ; détecteur R2 : `detecteur_r2_lot8.py`.

## Critiques
- **C1 GT9-052** : patient jamais traité par IEC ni sartan, donc sacubitril/valsartan 24/26 mg (dosage de 50 mg) deux fois par jour, doublé toutes les 2 à 4 semaines jusqu'à 97/103 mg (dosage de 200 mg) deux fois par jour ; 49/51 mg réservé au patient déjà sous IEC/ARA ; IEC arrêté 36 h avant. Extraits : IP suisse d'Entresto (l.117-118 : « Initialdosis von 50 mg zweimal täglich … nicht mit einem ACE-Hemmer oder … ARB behandelt »), RCP EMA, Forxiga, Jardiance, Qaialdo (spironolactone 25 mg), Concor (1,25 mg), Triatec (1,25 mg) ; torasémide 10 mg (mediX) pour le diurétique.
- **C2 FT9-028** : thiamine 200 mg trois fois par jour IV avant tout glucide (EFNS 2010 ; RMS 2017 ; Benerva : jusqu'à 200 mg/j) ; KCl dilué au plus 40 mmol/l et 10 mmol/h par voie périphérique (IP KCl Sintetica).

## Majeurs
- **M2 doses** : FT9-002 (ivermectine 200 µg/kg/j 2 jours, RMS 2015 et CDC ; la fausse source « RMS strongyloïdose et corticothérapie » remplacée par CDC et Cochrane) ; GT9-014 (esmolol 500 µg/kg en 1 min puis 50-100 µg/kg/min, titré ≤ 300) ; FT9-065 (NICE CG32 : 10 kcal/kg/j, thiamine 200-300 mg/j, K, P, Mg) ; FT9-093 (paracétamol 1 g IV ≤ 4×/j, morphine titrée, pantoprazole 40 mg IV/j, amoxicilline-clavulanate ou ceftriaxone + métronidazole, WSES) ; GT9-023 (lunettes 2-6 l/min ou masque 5-10 l/min, cible 94-98 %) ; GT9-068 (masque à réserve 15 l/min, cible SpO2 100 %).
- **Inventaire exhaustif** (`inventaire_traitements_lot8.csv`, résumé `.md`) : 1926 mentions de traitement dans les 200 items ; D 487, D* 212 (dose ailleurs dans l'item), X 1227 (justification par ligne : distracteur, mécanisme/piège, biologie, abstention, geste, cause/antécédent, question diagnostique) ; 0 défaut résiduel. Doses ajoutées au fil de l'inventaire : FT9-004, 015, 023, 026, 030, 031, 039, 042, 043, 049, 051, 071, 073, 082, 086, 100 ; GT9-005, 008, 009, 041, 045, 047, 050, 058, 059, 060, 079, 080, 081, 095.
- **Extraits** : section « Lot 8 » de `sources/EXTRAITS.md`, 63 entrées relues automatiquement dans les fichiers locaux (`sources/lot8/`), avec numéro de ligne ; 0 échec. Elle remplace les lignes ATA 2016 (GT9-060) et ESC 2021 (GT9-052) des sections précédentes.
- **M1 R2** : 40 R2 de G9 réécrits (notions de fond sans geste ni décision, référence complète), dont GT9-031, 048 et 066 ; 15 d'entre eux réécrits une seconde fois après relecture (recoupement avec R1 ou option tranchée : 030, 032, 037, 044, 048, 058, 060, 061, 070, 073, 085, 086, 095, 096, 097, 100). Détecteur lexical sur les 200 R2 (`detecteur_r2_lot8.csv`) puis relecture : 5 fuites de plus corrigées en G9 (005, 047, 051, 072, 075, 089) et 4 en F9 (006, 026, 052, 067). Références vérifiées sur PubMed ou Crossref (sauf textes légaux, NICE, CDC, OMS).

## Mineurs
- mi1 GT9-005 : non appliqué ; l'ELN 2019 dit « above 100-150 mg/dL » (1,0-1,5 g/l), texte actuel conforme ; source Sanz remplacée par l'extrait ELN.
- mi2 GT9-060 : doses ATA 2016 (non accessible) remplacées par JTA/JES 2016 (MMI 60 mg/j, PTU 600 mg/j, hydrocortisone 100 mg IV/8 h, KI ≈ 200 mg/j, bisoprolol 2,5-5 mg/j), carbimazole 15-20 mg 3×/j (FMS 2021) ; source Ross supprimée ; Elmenyar corrigé (titre, revue, DOI).
- mi3 GT9-095 : IP suisses d'Efient et de Brilique ajoutées. mi4 GT9-052 : traité avec C1. mi5 FT9-049 : Tardyferon 80 mg, 1 comprimé le matin. mi6 FT9-090 : vignette corrigée. mi8 FT9-038 : option B et réponse précisées (FGF23). mi9 GT9-073 : DOI erroné remplacé par l'URL. mi10 FT9-008, FT9-075 : sources suisses et caractéristique 63. mi13 FT9-082 : schémas et antibiotique de réserve dosés. mi14 GT9-027 : « selon la dose ».
- mi7 (GT9-045/ST2-013) : noté, hors périmètre. mi11 : items F9 sans source suisse (63 non déclarée), inchangé sauf FT9-008/075. mi12 : normalisation partielle des sources courtes. mi15 : 38 médias absents, non corrigeable ici.

## Écarts
- Règle universelle 67 (`controle_75`) : marques de la liste MARQUES retirées des textes notés (Concor, Keppra, Dafalgan, Pantozol, Epipen), maintenues dans les sources ; les autres restent au format DCI [Marque].
- Sans extrait primaire verbatim : aspirine 150-300 mg puis 75-100 mg/j (GT9-095, ESC 2023 non accessible) ; cétirizine 10 mg comme dose standard (GT9-008, l'AWMF donne le facteur « bis zu vierfacher »).
- FT9-042 : la caractéristique 63 reste non déclarée (source OMS, pas de source suisse).
- Les doses des lots ≤ 7 non retouchées gardent leurs extraits des sections précédentes ; la colonne de correspondance terme-source de l'inventaire est indicative.

## Contrôles (08.12.2026, Zurich)
- Anti-clone avec et sans G/tour11 : 0 BLOQUANT sur les 6 fichiers (`anti_clone_lot8_20261208j.json`) ; A_RELIRE : F9 41, v01 6, v02 10, v03 6, v04 14, v05 4.
- `controles.py` en diff avec les sauvegardes j : aucune erreur nouvelle (v03 56/56, F9 389/389 ; autres identiques) ; FT9-038 ratio 1,013.
- Cohérence (pourquoi_pas, plus_fausse, K′, menus longs) : 0 écart. Clés (`correct`) inchangées ; options inchangées sauf FT9-038 B ; seuls champs hors correction/rappels modifiés : FT9-008, FT9-075 (63), FT9-038 (option B), FT9-090 (vignette).
- R1 ≠ R2 (terme) : 0 identique ; R2 sans source : 0. Listes de menus longs inchangées (sha 8281a5107676).
