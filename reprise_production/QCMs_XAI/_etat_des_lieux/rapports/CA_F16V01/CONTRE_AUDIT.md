# Contre-audit indépendant — F/tour16/vague01 (FT16-001 à FT16-020)

- **Contre-auditeur** : Leona (contre-audit indépendant, non-auteur des items). Aucun item modifié, rien poussé.
- **Objet** : `F/tour16/vague01_qcm.json`, sha256 `54cccc7d2af055d92da11fcb85ae8a4c9895e435312dcc030240a942ce740037` (inchangé pendant l'audit).
- **Entrées lues** : `R_F16V01/BRIEF_CONTRE_AUDIT.md`, `R_F16V01/RAPPORT.md` (sha256 97375754…4d108, conforme à son `.sha256`), copies `R_F16V01/sources/`.
- **Banque** : instantanés 16:52 et 16:57 (heure de Zurich, CET) dans `rejeu_independant/banque*.txt`. F/tour9/qcm.json a changé entre les deux (f5a80f8a… → 71e9a1f2…). L'anti-clone a été rejoué deux fois sur la banque à jour, avec un résultat identique.
- **Date** : 08.12.2026, heure de Zurich (CET).

## Verdict : **BLOQUANT**

- Un écart CRITIQUE : une dose absente dans la clé (FT16-001).
- Un BLOQUANT anti-clone sur la banque à jour (FT16-003).
- Cinq écarts MAJEURS.

## Contrôles rejoués (scripts et sorties dans `rejeu_independant/`)

| Contrôle | Résultat |
|---|---|
| controle_75 + jsonschema | 0 écart hors erreurs connues du kit (motif d'id FT*) |
| controle_autodesignation | 0 |
| Ratio de longueur (type A) | max 1,149 (FT16-003), ≤ 1,15 ; clé strictement la plus longue 1/13 |
| pp/pf, vignette ≥ 40 mots, 2 rappels, nœud | conformes |
| Assembleur de l'auteur (sans --write) | ERREURS 0 |
| Lettres | A3 B2 C2 D3 E3 ; positions K′ a 4/7, b 3/7, c 3/7, d 4/7 ; ni ++++ ni −−−− |
| Marques dans le texte | 0. Dans `sources` : « Toxogonin » (019) et « Konakion MM » (020), dans des citations verbatim |
| **Anti-clone (banque à jour, 2 rejeux)** | **FT16-003 BLOQUANT / F02-001 0,481 (nœud 0,30)**. À relire : 004/OT2-025 0,485 ; 011/OT4-027 0,485 ; 013/FT5-099 0,478 ; 002/FT6-069 0,455. Le premier passage, sur la banque de 16:52, donnait 003 à 0,475 et 013 à 0,496 : les scores bougent avec la banque. |

## Écarts

### CRITIQUE

**C1 — FT16-001 (acidose D-lactique) : dose absente pour le bicarbonate.** L'énoncé b (vrai) recommande du bicarbonate IV sans dose ; la conduite dit seulement « selon le pH ». La vignette ne donne pas non plus le poids.

*Correction* :
- ajouter le poids dans la vignette ;
- ajouter dans la correction : « bicarbonate de sodium 8,4 % (1 mmol/ml), environ 1 mmol/kg IV en 30–60 min, renouvelé selon la gazométrie (cible pH > 7,2) » ;
- source à copier : AIPS du bicarbonate de sodium 8,4 %.

### MAJEURS

**M1 — FT16-003 (flutter) : BLOQUANT outil face à F02-001, et clé incomplète sur l'anticoagulation.**
- Faux positif probable sur le fond (ablation du flutter contre prévention dans la FA), mais la règle du kit bloque.
- Après une cardioversion, l'anticoagulation d'au moins 4 semaines est due, quel que soit le score. La clé dit « discutée selon le risque », ce qui est flou pour un homme à CHA₂DS₂-VASc 2.

*Correction* :
- réécrire A : « Ablation de l'isthme cavo-tricuspide dès ce premier épisode ; apixaban 5 mg 2×/j au moins 4 semaines après la cardioversion, puis selon le CHA₂DS₂-VASc » ;
- source : ESC 2019 SVT (« Anticoagulation … should be similar to that for patients with AF ») et ESC 2024 FA pour l'anticoagulation après cardioversion ;
- raccourcir les distracteurs pour garder un ratio ≤ 1,15 ;
- diversifier la vignette (âge, comorbidités) puis rejouer l'anti-clone.

**M2 — FT16-011 doublonne OT4-027.** Même tableau (nourrisson de 6 semaines allaité, prophylaxie refusée, FC 168/min, fontanelle bombée) et même question (« mesure hémostatique »). La clé d'OT4-027 associe vitamine K IV et CCP ; celle de FT16-011 associe vitamine K IV et PFC. Les deux sont défendables, mais la banque est incohérente.

De plus, le PFC à 15 ml/kg est cité d'après l'AIPS adulte (surdosage d'AVK). La dose est médicalement juste chez le nourrisson (10–20 ml/kg), mais la source ne convient pas.

*Correction* :
- réorienter vers une compétence absente de la banque : maladie hémorragique tardive révélant une cholestase (atrésie des voies biliaires, bilirubine conjuguée), ou schéma de prophylaxie ;
- sinon, citer une source pédiatrique pour le PFC, ou aligner sur le CCP (25–50 UI/kg, avis de l'hématologue pédiatre).

**M3 — FT16-013 doublonne FT5-099, et EyeWiki est la seule source.** Même compétence (mydriase pharmacologique, test à la pilocarpine 1 %), score 0,478–0,496. Aucune source suisse.

*Correction* :
- réorienter, par exemple vers un syndrome de Horner (test à l'apraclonidine, imagerie carotidienne) ou une atteinte du III avec mydriase (angio-CT urgent) ;
- à défaut, ajouter l'AIPS de la scopolamine transdermique (mise en garde : mydriase après contact oculaire).

**M4 — FT16-004 doublonne OT2-025.** Même message (adaptations ECG de l'athlète asymptomatique : aptitude sans examen), score 0,485 ; le nœud faible évite seulement le BLOQUANT. Le contenu est exact (critères internationaux 2017).

*Correction* : réorienter vers une anomalie qui impose un bilan, par exemple des ondes T négatives de V1 à V4 chez un athlète non noir de 16 ans ou plus (échocardiographie et IRM). L'abstention est déjà couverte.

**M5 — FT16-002 et FT16-009 : traitement de relais non précisé.**
- 002 : la clé dit « changement d'antistaphylococcique » sans molécule ni dose.
- 009 : la clé dit « corriger la kaliémie » sans dose de KCl.

*Correction* :
- 002 : ajouter « céfazoline 2 g IV toutes les 8 h, adaptée au DFG », source SSI ou AIPS ;
- 009 : ajouter « KCl per os 20–40 mmol/j selon la kaliémie », source AIPS.

### MINEURS

- **m1 — FT16-006** : « risque élevé » n'est pas cité verbatim. C'est exact : G2A3 est en orange (« high risk ») dans la carte de risque KDIGO. *Correction* : citer la légende de la carte de risque KDIGO.
- **m2 — FT16-019** : l'odeur d'ail n'est pas sourcée (sémiologie classique), et la conduite ne donne pas de dose d'atropine. *Correction* : ajouter une source (Tox Info Suisse ou revue) et « atropine 2–5 mg IV toutes les 5–15 min jusqu'à l'atropinisation », d'après l'AIPS de l'obidoxime déjà copiée. La clé (obidoxime 250 mg IV puis 750 mg/24 h) est conforme à l'AIPS.
- **m3 — FT16-019 et FT16-020** : noms de marque dans des citations verbatim (« Toxogonin », « Konakion MM »). *Correction* : remplacer par [obidoxime] et [phytoménadione] entre crochets.
- **m4 — FT16-017** : la supplémentation en phosphate, potassium et magnésium n'est pas chiffrée. *Correction* : reprendre les doses de l'algorithme de Friedli 2018 (déjà copié).
- **m5 — FT16-016** : la conduite cite des substituts nicotiniques sans dose. *Correction* : ajouter un schéma, ou retirer la mention.
- **m6 — FT16-002 contre FT6-069** (0,455) : même entité, angle différent (conduite contre mécanisme) ; recouvrement partiel avec l'énoncé d de FT6-069. *Correction* : aucune obligatoire, consigner l'arbitrage.

## Points du brief, statut

- 011 : M2.
- 004 : M4.
- 013 : M3.
- 003 : M1.
- 006 : m1.
- 019 : m2.

Ont été vérifiés contre les AIPS : la vitamine K (1 mg IV chez le nourrisson ; 10 mg IV si l'INR ≥ 9 sous phenprocoumone), l'obidoxime, l'apixaban, l'acétazolamide et la règle « pas de prise au-delà d'un INR de 4,5 ». Également exacts : acide tranexamique contre-indiqué au-delà de 3 h et fibrinogène 3–4 g (Rossaint 2023) ; diagnostic de mort selon l'ASSM ; grades du syndrome hépatopulmonaire (ILTS/ERS) ; coma myxœdémateux.

## Items sans écart

005, 007, 008, 010, 012, 014, 015, 018, 020 (sauf m3) : exacts et sourcés, distracteurs faux sans indice.

## Condition de levée

Corriger C1, puis M1 à M5, et rejouer l'anti-clone sur la banque à jour (0 BLOQUANT exigé). Ensuite, un contre-audit ciblé suffit.
