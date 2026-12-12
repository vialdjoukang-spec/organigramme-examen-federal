# Inventaire des mentions de traitement — F9 et G9 (lot 8)

Source : `inventaire_traitements_lot8.csv` (une ligne par mention : item, champ, rôle, terme, dose présente, statut, justification, source de l'item, phrase). Généré par `inventaire_lot8_scan.py` puis `inventaire_lot8_classer.py`, sur les fichiers après le lot 8.

- Mentions relevées : 1926 sur 200 items ; D (dose dans la mention) : 487 ; D* (dose donnée ailleurs dans l'item) : 212 ; X (hors prescription, justifié) : 1227 ; défaut résiduel : 0.

## Justifications X et D*

- X — distracteur ou option rejetée : 499
- X — mécanisme ou piège, pas de prescription : 239
- D* — dose donnée ailleurs dans l’item : 191
- X — valeur ou examen biologique : 173
- X — hors du sujet de la question (diagnostic, antécédent ou classe citée) : 90
- X — abstention, arrêt ou contre-indication : 76
- X — geste ou procédure, sans posologie : 49
- X — médicament cité comme cause, facteur de risque, antécédent ou examen, pas comme prescription : 48
- X — question diagnostique : traitement cité en complément, hors du sujet de la question : 44
- D* — posologie donnée ailleurs dans l’item (synonyme ou classe déjà dosée) : 21
- X — option discutée, conditionnelle ou écartée dans le texte, sans prescription : 9

## Mentions corrigées au lot 8 (posologie ajoutée, extrait dans EXTRAITS.md, section Lot 8)

FT9-002, 004, 015, 023, 026, 028, 030, 031, 039, 042, 043, 049, 051, 065, 071, 073, 082, 086, 093, 100 ; GT9-005, 008, 009, 014, 023, 041, 045, 047, 050, 052, 058, 059, 060, 068, 079, 080, 081, 095.

## Limite

La colonne « source_item_citant_le_terme » ne trouve pas toujours le terme dans les références (marque, langue, DCI). Les doses des lots antérieurs non reprises au lot 8 gardent leurs extraits des sections précédentes d'EXTRAITS.md ; celles qui n'en ont pas sont listées au contre-audit (BRIEF, A10).
