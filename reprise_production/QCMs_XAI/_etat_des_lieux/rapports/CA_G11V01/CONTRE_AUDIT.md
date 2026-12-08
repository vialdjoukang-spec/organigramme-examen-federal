# Contre-audit indépendant — G/tour11/vague01 (GT11-001 à GT11-020)

- **Contre-auditeur** : Leona (contre-audit indépendant, non-auteur des items). Aucun item modifié, rien poussé.
- **Objet** : `G/tour11/vague01_qcm.json`, sha256 `4281d1a5e96cee8244983a2e316fea1981dbe115fc5e477221c09c4f1fc8fc2b` (inchangé pendant l'audit).
- **Entrées lues** : `R_G11V01/BRIEF_CONTRE_AUDIT.md`, `R_G11V01/RAPPORT.md` (sha256 440fa333…641b0, conforme à son `.sha256`), copies `R_G11V01/sources/`.
- **Banque** : instantanés 16:52 et 16:57 (heure de Zurich, CET) dans `rejeu_independant/banque*.txt`. F/tour9/qcm.json a changé entre les deux (f5a80f8a… → 71e9a1f2…), et l'anti-clone a été rejoué sur la banque à jour.
- **Date** : 08.12.2026, heure de Zurich (CET).

## Verdict : **BLOQUANT**

Deux écarts CRITIQUES (doses absentes pour des traitements de la clé) et trois doublons pédagogiques MAJEURS. Les contrôles mécaniques sont propres.

## Contrôles rejoués (scripts et sorties dans `rejeu_independant/`)

| Contrôle | Résultat |
|---|---|
| controle_75 + jsonschema | 0 écart hors erreurs connues du kit (motif d'id GT*) |
| controle_autodesignation | 0 |
| Ratio de longueur (type A) | max ≤ 1,10 ; clé strictement la plus longue 1/12 |
| pp/pf, long menu, vignette ≥ 40 mots, 2 rappels, nœud | conformes |
| Assembleur de l'auteur (sans --write) | ERREURS 0 |
| Lettres | A3 B2 C3 D2 E2 ; positions K′ 2/4 chacune |
| Marques dans le texte | 0. Dans `sources` : uniquement des fabricants (Mepha, Novartis, MSD, Bioprojet, Dalita, Novo Nordisk) |
| Anti-clone (banque à jour) | 0 BLOQUANT. À relire : 016/FT8-071 0,482 ; 007/GT8-041 0,450 ; 002/GT9-019 0,442 ; 014/GT10-047 0,443 ; 015/GT10-098 0,415 |

## Écarts

### CRITIQUES

**C1 — GT11-004 (crise thyrotoxique) : doses absentes pour deux traitements de la clé.**
- L'énoncé a (β1-bloquant, vrai) ne donne aucune dose.
- L'énoncé c (iode inorganique, vrai) ne donne aucune dose.
- L'antithyroïdien n'a qu'une fourchette AIPS « en dehors de la crise ».

*Correction* : compléter la correction ou la conduite avec les doses de la source déjà copiée (`jta_storm_2016.txt`, lignes 494, 611 et 1028–1034) :
- landiolol 1 µg/kg/min IV (1–10), ou esmolol 1 mg/kg en 30 s puis ≤ 150 µg/kg/min, ou bisoprolol 2,5–5 mg/j ;
- iodure de potassium ≈ 200 mg/j, ≥ 1 h après l'antithyroïdien ;
- thiamazole 60 mg/j (ou PTU 600 mg/j) pendant la crise.

Citer verbatim.

**C2 — GT11-008 (SOPK) : la clé « létrozole » n'a aucune dose, ni dans l'option ni dans la correction.**

*Correction* : ajouter « létrozole 2,5 mg/j pendant 5 jours dès J2–J3, puis paliers de 2,5 mg jusqu'à 7,5 mg/j si anovulation, sous monitorage échographique ». Il faut une source vérifiée et copiée (version longue Teede 2023 ou revue suisse). Le fichier `pcos_teede_2023.txt` ne contient pas cette dose. L'usage hors indication est déjà signalé.

### MAJEURS

**M1 — GT11-002 doublonne GT9-019.** Les deux items ont :
- le même tableau : sujet âgé, sueurs nocturnes vers 3 h, cauchemars, céphalées au réveil, faibles apports le soir, glycémie à 3 h d'environ 2,6–2,9 mmol/l, HbA1c d'environ 6 % ;
- la même compétence : arrêt du gliclazide ;
- le même distracteur : une autre sulfonylurée.

Score 0,442 : sous le seuil, mais le doublon pédagogique est net.

*Correction* : réorienter l'item vers une compétence distincte. Par exemple, le choix du relais à DFGe 27 : linagliptine 5 mg/j sans adaptation (AIPS) contre metformine contre-indiquée sous 30 ml/min. Ou bien une interaction qui potentialise la sulfonylurée. Rejouer ensuite l'anti-clone.

**M2 — GT11-007 reprend presque à l'identique le profil de GT8-041.** Les deux vignettes ont :
- une femme de 51–52 ans avec un utérus, un IMC de 31 et une mammographie normale il y a 6 mois ;
- une mère ayant fait une embolie pulmonaire après une prothèse de hanche ;
- le même message : œstradiol transdermique et progestérone micronisée.

*Correction* : changer le profil (par exemple 63 ans et plus de 10 ans après la ménopause, migraine avec aura, ou insuffisance ovarienne prématurée) et l'enjeu des énoncés K′.

**M3 — GT11-015 doublonne GT10-098.** Les énoncés b, c et d reprennent les options C, B et E de GT10-098 (petites prises fréquentes de suppléments, association à l'exercice, pas de formule spécifique). Seul le format change.

*Correction* : réécrire au moins deux énoncés sur des compétences absentes de GT10-098, à partir de la source déjà copiée `espen2023_polymorbid.txt` : cibles énergétiques et protéiques chiffrées, ou interaction avec l'insuffisance cardiaque (restriction hydrique et sodée).

### MINEURS

- **m1 — GT11-006** : le plafond d'adrénaline de 0,5 mg n'est pas cité verbatim (`eaaci2021.txt` ne parle que d'un « 0.5 mg device »). C'est médicalement juste. *Correction* : citer le plafond d'une source explicite (tableau EAACI, ou recommandation suisse SSAI/aha!), ou écrire « 0,01 mg/kg (0,5 mg chez l'adulte et l'adolescent de plus de 50 kg environ) ».
- **m2 — GT11-010** : « la transfusion augmente la viscosité » n'est pas sourcé. C'est exact. *Correction* : ajouter une citation (Onkopedia, ou revue IWWM sur l'hyperviscosité) ou nuancer : « transfusion différée ou prudente avant la plasmaphérèse ».
- **m3 — GT11-012** : la source est KDIGO 2012, alors que KDIGO 2024 existe (même cible de 0,8 g/kg/j ; cibles plus hautes possibles chez la personne âgée fragile). *Correction* : citer KDIGO 2024 (recommandation 3.3.1.1 et points pratiques sur la fragilité).
- **m4 — GT11-015** : la source principale est ESPEN 2006. *Correction* : ajouter ESPEN 2023 (polymorbidité) ou la déclaration ERS 2014 (Schols).
- **m5 — GT11-018** : la Rev Med Suisse est citée sans auteur ni numéro. *Correction* : compléter la référence.
- **m6 — GT11-014** : le cadre est proche de GT10-047 (24 ans, retour avec le compte rendu du centre du sommeil, narcolepsie de type 1 ; 0,443), mais la clé est distincte (pitolisant). *Correction* : varier le cadre (âge, profession, motif de consultation).
- **m7 — GT11-016** contre FT8-071 (0,482 sous le niveau BLOQUANT, car le nœud est faible) : pyélonéphrite contre cystite, compétences distinctes. Pas de correction obligatoire. Consigner l'arbitrage.

## Points du brief, statut

- 002/GT9-019 : M1.
- 015/GT10-098 : M3.
- 006 : m1.
- 010 : m2.
- 018 : m5.
- Les AIPS lues sur arzneimittelinfo.ch concordent avec les doses citées (gliclazide, zolédronate, pitolisant, varénicline, sémaglutide, donépézil, paracétamol).

## Items sans écart

001, 003, 005, 009, 011, 013, 016 (sauf m7), 017, 019, 020 : clés et doses exactes et sourcées, distracteurs faux sans indice.

## Condition de levée

Corriger C1 et C2, puis traiter M1 à M3 (réorientation et rejeu de l'anti-clone sur la banque à jour). Ensuite, un contre-audit ciblé suffit.
