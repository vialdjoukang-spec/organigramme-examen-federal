# RE4 — Contre-audit indépendant du lot 7 (F9 et G9)

Auditeur indépendant (Leona). Date : 8 décembre 2026. Branche `qcm-f15v05-g10v05-corrections-20261208`, PR 781, tête `f3f07c5a4e1d568bf140a10b3a2bf84296624bc9`.
Rôle : j'audite, je ne corrige rien. Aucun fichier de QCM n'a été modifié.

## Verdict

**NON CONFORME — lot 7 non publiable en l'état.** 2 critiques, 2 majeurs, 15 mineurs.

Le lot 7 corrige l'essentiel de ce que RE3 avait relevé (voir « Suivi de RE3 »). Mais une dose de départ est fausse pour le patient décrit (C1), une prescription clé est restée sans dose (C2), et la fuite de la clé par les R2 de G9 n'est corrigée que sur la liste nominative de RE3 : au moins 29 autres R2 restituent encore la clé (M1).

Règle de classement. Critique : dose fausse, ou clé qui est une prescription sans aucune dose. Majeur : fuite systématique de la clé, ou médicament cité sans dose dans l'explication. Mineur : imprécision de source, de forme ou de nœud.

## Méthode (rejeu indépendant)

- Intégrité : les six fichiers de QCM de la boîte sont identiques (sha256) à ceux de la tête `f3f07c5a` récupérés à distance. F9 `8493f2731dda`, v01 `7817d0e579fc`, v02 `ea3c492160df`, v03 `1912850b1529`, v04 `475729d6b54c`, v05 `c9dfdb1e16ab`.
- Différentiel item par item contre les sauvegardes `…20261208h_*` : 179 items sur 200 modifiés. `correct`, formats, ids, ordre, `ssp`, `sequence`, `media` inchangés, sauf FT9-067 et GT9-045 (clé réorientée, annoncé). FT9-090, FT9-038, FT9-064, FT9-095 : vignette, question et options réécrites, lettre de la clé conservée. Équilibre des lettres inchangé (F9 A15 B14 C15 D15 E14 ; G9 A14 B15 C16 D14 E11 sur le format A).
- Contrôles automatiques rejoués (`rejeu_independant/re7/`) : `anti_clone` 0 BLOQUANT sur les 6 fichiers (F9 41 à relire, G9 40 à relire, plus fort score 0,599 avec nœud 0,263) ; `verifier_items` 0 alerte ; `controle_75` 0 erreur nouvelle (les « déclare N » restantes sont préexistantes) ; ratio clé / 2e option la plus longue ≤ 1,15 partout ; clé strictement la plus longue 17,8 % (F9) et 12,9 % (G9), sous 25 % ; clés K′ équilibrées (nombre de V par item 1 à 3).
- Doses : lecture des 15 items contre sources primaires ou officielles : Triatec (AIPS, texte conservé dans `sources/lot7/`), mediX B12 05/2023 (texte conservé), BSG 2021 (texte conservé), RCP EMA Entresto (PDF) et information professionnelle suisse Entresto 09/2025 (miroir arzneimittelinfo.ch), Ta et al. IMJ 2026 (PMC13547894), ELN 2019 (via revues citant Sanz 2019), Efient (RCP EMA, via la source citée).
- Références : 30 DOI cités testés sur Crossref ; 34 références de rappels G9 tirées au hasard (graine 7) comparées à Crossref (recherche bibliographique).
- Fuites de clé : détecteur de recouvrement lexical sur tous les R1 et R2 de G9 et F9, puis lecture des 59 R2 inchangés de G9 et d'une quinzaine de R2 réécrits.
- Balayage exhaustif des traitements sans dose : 200 items, champs clé, `reponse`, `pourquoi_juste`, `conduite_suisse`, `lecture_examen`, avec lexique de plus de 150 molécules ; revue manuelle des 30 items signalés.

## CRITIQUES (2)

| # | Item | Problème | Source | Correction attendue |
|---|---|---|---|---|
| C1 | GT9-052 | `reponse`, `pourquoi_juste` : « sacubitril/valsartan 49/51 mg deux fois par jour (24/26 mg si pression basse ou DFGe < 30) ». Le patient (74 ans, FEVG 30 %) prend aspirine, atorvastatine et amlodipine : il n'a jamais reçu d'IEC ni de sartan. Pour ce patient, les deux textes officiels demandent la demi-dose de départ. RCP EMA : « starting dose of 24 mg/26 mg twice daily » chez les patients sans IEC/ARA ou à faible dose ; réduction aussi si DFGe 30-60. Information professionnelle suisse Entresto (09/2025) : dose initiale 100 mg (= 49/51) deux fois par jour, mais **50 mg (= 24/26) deux fois par jour chez les patients non traités par IEC/ARA**, à envisager si faible dose antérieure ; demi-dose si DFGe < 30. L'exception « pression basse » n'est pas dans la fiche suisse. Le rapport écrit « d'après l'information professionnelle » mais aucun extrait n'est conservé (le dossier `sources/lot7/` ne contient que Triatec, BSG, mediX) : la fiche n'a pas été relue. | arzneimittelinfo.ch (Entresto, Fachinformation 09/2025) ; EMA Entresto RCP, rubrique 4.2 | Dose de départ **24/26 mg (Entresto 50 mg en Suisse) deux fois par jour**, doublée toutes les 3-4 semaines, ou ramipril 1,25 mg/j (déjà exact). Citer la fiche suisse lue. Écrire « 49/51 mg » seulement pour un patient déjà sous IEC/ARA à dose moyenne ou forte. |
| C2 | FT9-028 | La clé est une prescription : « Thiamine IV avant le glucose, natrémie corrigée de 8 mmol/l au plus… ». Aucune dose dans l'item : ni thiamine (EFNS : 200 mg IV trois fois par jour au minimum), ni KCl ajouté au NaCl 0,9 %. Dose absente dans la clé = échec critique selon la règle de Vial. Ce balayage manquait à RE2 et RE3. | EFNS 2010 (déjà cité dans FT9-029) ; source suisse à relire pour le KCl | Ajouter à `reponse`, `pourquoi_juste`, `lecture_examen` : thiamine 200 mg IV trois fois par jour (ou schéma suisse relu), avant tout glucose ; KCl en concentration et débit sûrs (≤ 40 mmol/l, ≤ 10 mmol/h en périphérique). |

## MAJEURS (2)

**M1 — R2 de G9 : la clé est encore restituée ou paraphrasée pour au moins 29 items.**
Le lot 7 a réécrit les 25 R2 de RE3 et 9 ajouts (m10) : ceux-là sont conformes. Mais 59 R2 de G9 sont restés tels quels depuis le lot 6, et RAPPORT_7 écrit que le détecteur étendu ne laisse que « 8 alertes sans fuite ». La lecture montre le contraire. Exemples, R2 « Traitement » de GT9-066 : « Débridement large dans les heures + amoxicilline-clavulanate IV et clindamycine IV… OHB = complément IIb », qui est mot pour mot les affirmations b, c et a ; GT9-061 « Thrombolyse systémique en première ligne ; embolectomie si contre-indication » (affirmation b) ; GT9-047 « Paliers » (affirmations c et d) ; GT9-097 « 15 compressions pour 2 insufflations » (clé) ; GT9-083 « imagerie des surrénales » (clé) ; GT9-087 « signaler sans être délié du secret » (affirmation b) ; GT9-085 (affirmations a et b) ; GT9-082 (clé : interprète communautaire) ; GT9-086 (clé : mesures de base).
Liste des items concernés : 
- Inchangés (27) : GT9-024, 030, 032, 034, 037, 044, 046, 047, 059, 060, 061, 062, 065, 066, 068, 070, 076, 080, 082, 083, 084, 085, 086, 087, 090, 096, 097.
- Réécrits au lot 7 mais qui fuient encore (2) : GT9-031 R2 (« L'imagerie des voies, échographie d'abord… précède tout traitement symptomatique » = la clé), GT9-048 R2 (« FC < 45/min… réchauffement hospitalier… ECMO » = affirmation c).
- Fuites partielles à reprendre avec : GT9-073, 078, 094, 095, 100.
Les R1 de G9 sont conformes : lus sur 13 items à recouvrement, définitions et classifications sans la clé (le M1 de RE3 est corrigé). Sources de ces R2 : abréviations nues (« ESC 2023 », « KDIGO / SSN », « HUG 2024 », « SRC 2025 », « OFSP », « FMS 2016 »), non vérifiables.
Correction attendue : transformer ces R2 en notion de fond (définition, classification, physiopathologie, seuil de lecture) sans geste ni décision, avec référence complète ; étendre le détecteur au sens (comparaison avec chaque affirmation V d'un K′ et avec la `reponse`), pas au seul recouvrement de mots.

**M2 — Doses encore absentes pour des médicaments ou traitements cités (6 items).**
- FT9-002 : l'ivermectine figure dans `pourquoi_juste`, `conduite_suisse`, `pourquoi_pas` a (« traité empiriquement par ivermectine ») sans dose (200 µg/kg/j, 1 à 2 jours selon schéma suisse à relire). La seconde source n'est pas une référence (« Revue Médicale Suisse, strongyloïdose et corticothérapie : dépistage sérologique ou ivermectine empirique avant immunosuppression », sans auteur, année ni lien). Non citée parmi les « sans objet ».
- GT9-014 : « bêtabloquant IV en premier », fréquence ≤ 60/min, sans agent ni dose (esmolol, labétalol).
- FT9-065 : thiamine, phosphate et potassium « dès le début de la renutrition » sans dose ; seule l'énergie est chiffrée (40-60 kJ/kg/j).
- FT9-093 : « antalgie sans délai », IPP IV et antibiotiques sans agent ni dose (clé E : « Voie veineuse, antalgie… »).
- GT9-023 : oxygène sans débit (déclaré « sans objet » par RAPPORT_7, « à juger »). Je juge qu'un débit ou une cible de SpO2 est exigible.
- GT9-068 : oxygène « à haute concentration sans interruption » sans débit ni FiO2 (10-15 l/min au masque à réserve).
Les cinq items restants jugés « sans objet » par RAPPORT_7 (FT9-032, 039, 040 : diagnostics ; FT9-059 : plasmaphérèse ; GT9-040 : PPC) sont acceptés. FT9-082 (schéma vaccinal renvoyé au plan suisse) : mineur, voir plus bas.
Correction attendue : une dose, un débit ou un schéma chiffré dans la `reponse` ou le `pourquoi_juste`, avec la source relue.

## Les 15 doses ajoutées : verdict item par item

| Item | Dose | Verdict |
|---|---|---|
| FT9-005 | métronidazole 250 mg ×3/j 5-7 j ou tinidazole 2 g unique | Exact. RMS 2011 (Chappuis) et guide MSF cités ; contrôle antigénique à 2-3 semaines. |
| FT9-029 | thiamine 200 mg IV ×3/j au minimum, jusqu'à 500 mg ×3/j (schémas britanniques) | Exact (EFNS 2010 ; DOI vérifié). |
| FT9-031 | cyanocobalamine 1 000 µg IM un jour sur deux, puis 1 000 µg/mois | Exact, identique au texte mediX 05/2023 conservé (atteinte neurologique). |
| FT9-038 | phosphate élémentaire 500 mg ×2/j titré tous les 3-4 j ; calcitriol 0,25 µg 1-2×/j | Exact, mot pour mot avec Ta et al., IMJ 2026 (PMC13547894). |
| FT9-049 | sulfate ferreux 200 mg (65 mg de fer) un jour sur deux | Exact (BSG 2021, texte conservé). Source britannique ; produits suisses non cités (mineur). |
| FT9-074 | ramipril 1,25 mg/j, doublé toutes les 2-3 semaines, maximum 5 mg/j pour clairance 20-50 | Exact, identique à l'AIPS Triatec conservé (rubrique insuffisance rénale). Patient à DFG 43 : bonne tranche. |
| FT9-079 | sulfate ferreux 200 mg/j, contrôle à 4 semaines, 3 mois après normalisation | Exact (BSG 2021). |
| GT9-005 | ATRA 45 mg/m²/j en deux prises ; seuils transfusionnels | ATRA exact. Seuil fibrinogène « 1,0 à 1,5 g/l » attribué à l'ELN 2019 : l'ELN donne > 1,5 g/l (mineur mi1). Plaquettes 30-50 G/l et INR < 1,5 exacts. |
| GT9-008 | cétirizine 10 mg/j, jusqu'à 40 mg/j | Exact (EAACI 2022 : jusqu'à quatre fois la dose ; hors étiquette au-delà de la dose usuelle, non précisé : mineur). |
| GT9-037 | albumine 8 g par litre d'ascite évacué, au-delà de 5 l | Exact (EASL 2018). |
| **GT9-052** | quadrithérapie, doses de départ | **Critique C1** (sacubitril/valsartan). Dapagliflozine/empagliflozine 10 mg, spironolactone 25 mg, bisoprolol 1,25 mg, ramipril 1,25 mg (doublé tous les 1-2 semaines, conforme à l'AIPS en insuffisance cardiaque) : exacts. |
| GT9-060 | propranolol 60-80 mg/4 h, hydrocortisone 300 mg puis 100 mg/8 h, PTU 500-1000 mg puis 250 mg/4 h ou méthimazole 60-80 mg/j, KI 5 gouttes/6 h ≥ 1 h après | Exact (ATA 2016). Molécule suisse, carbimazole, « repris à forte dose » sans dose ni équivalence (mineur mi2). |
| GT9-066 | amoxicilline-clavulanate 2,2 g/8 h, clindamycine 600 mg/6 h (ou 900 mg/8 h) IV | Exact (RMS 2014 : DOI vérifié). |
| GT9-079 | vaccin zona 0,5 ml IM, 2 doses à 2-6 mois | Exact (information professionnelle suisse, plan de vaccination 2025). |
| GT9-095 | aspirine 150-300 mg puis 75-100 mg/j ; prasugrel 60 mg puis 10 mg/j ; 74 ans, 66 kg | Exact : 10 mg convient (5 mg si âge ≥ 75 ans ou < 60 kg). La source de la dose est le RCP EMA, non l'information professionnelle suisse, malgré le texte (mineur mi3). |

## Les six items réorientés

- **Doublons de RE3 (M3) : levés.** Aucun des six n'a encore de jumeau fonctionnel. `anti_clone` ne les classe plus avec FT10-065, FT7-015, FT8-022, FT14-054, ST22-024, ST2-013 parmi les cinq voisins (scores 0,13 à 0,51, aucun nœud ≥ 0,30). Lecture des paires : FT9-064 (mécanisme de la baisse précoce d'albumine, brûlé) ≠ ST22-024 (débit de Ringer, Parkland) ; FT9-067 (glomérulonéphrite post-streptococcique) ≠ FT8-022 (syndrome néphrotique) ; FT9-095 (dissection de type A avec tamponnade, pas de péricardiocentèse) ≠ FT7-015 (traitement médical) et ≠ G10-004 (chirurgie + esmolol, score 0,514 mais nœud 0,146).
- **FT9-038** : clinique cohérente (phosphatémie 0,41, calcémie, PTH, 25-OH-D normales, Looser, perte rénale de phosphate, quatre perfusions de carboxymaltose ferrique). Clé B défendable contre D (ostéomalacie oncogénique) par l'antécédent. Pas de doublon avec FT10-099 et FT13-060 (ostéomalacie carentielle) ni FT14-054. Réserve (mi8) : B est la seule option reprenant les mots « carboxymaltose ferrique » de la vignette.
- **FT9-090** : phimosis de l'enfant, bétaméthasone 0,05-0,1 % deux fois par jour 4 à 8 semaines (EAU, Cochrane 2014 vérifié) : exact, dose présente. Réserve (mi6) : amorce « se gonfle comme un ballon à chaque miction » et notion (dermocorticoïde) déjà présentes dans FT12-051 (K′), sans être un doublon de clé.
- **FT9-064** : `calcul` vidé, cohérent (aucun calcul demandé). **FT9-067** : liste « diagnostics » à jour, voisins plausibles, `plus_fausse` cohérente.
- **GT9-045** : question sur le C4 pour écarter un déficit en C1-inhibiteur ; clé exacte (C4 bas en cas de déficit, normal sous IEC : WAO/EAACI 2021, DOI vérifié) ; voisins plausibles ; `plus_fausse` « Tryptase sérique » bien dans les voisins. Scénario clinique voisin de ST2-013 mais nœud différent (mi7).
- **Image de GT9-045 : non vérifiable.** `media_b1aaf82c.jpg` est absent de la boîte et du dépôt (404 à la tête) ; il en va de même des 38 médias de F9 et G9 (chemins `G/tour9/media/…`, `F/tour9/_medias/…`). Seule la fiche décrit l'image (« œdème des deux lèvres, homme à peau noire », CC BY 3.0). Je n'ai pas pu confronter l'image à la vignette.

## Autres points demandés

- **FT9-002** : différentiels réécrits et clé exacte (a F, b F, c V, d F). Anti-clone levé (nœud 0,20). Défauts : dose et source, voir M2.
- **FT9-031** : voir tableau des doses ; `reponse` sans dose, la dose reste dans l'explication, conforme au choix annoncé. Anti-clone levé (nœud 0,18).
- **Les 8 termes de `longmenu_listes.json`** : diagnostics +4 (GNAPS, glomérulonéphrite membrano-proliférative, lithiase urinaire, néphropathie à IgA), examens +4 (anticorps antinucléaires, IgE totales, complément C4, IgE spécifiques pour les aliments). Fichier distant = fichier de la boîte. Aucun doublon dans les listes, aucun terme retiré, tous les termes utilisés par les items LongMenu de F9 et G9 y figurent (contrôle `LM hors liste` : 0).
- **Caractéristique 63** : retirée de 36 items (34 F9, GT9-012, GT9-085). Rejeu : pour 33 d'entre eux il n'y a plus aucune source suisse, le retrait est honnête ; les 142 items qui la déclarent encore la satisfont tous. Trois retraits inutiles : FT9-008 (LAGH, loi fédérale), FT9-042, FT9-075 (Suva) ont une source suisse (mi10). Conséquence à connaître : 33 items (31 F9, 2 G9) n'ont plus de source suisse (mi11).
- **R1/R2, sources réelles** : 34 références de rappels G9 tirées au hasard (graine 7) : 25 retrouvées à l'identique sur Crossref ; 9 donnent un article voisin ou un erratum (Zuberbier 2022 ×2, Roche & Kobos 2004, Crouser 2020, Urban ARC-HBR 2019, Lott ERC 2021, Priori 2015, Neumann 2018, CPP art. 253) mais désignent des références réelles que je connais. Aucune référence fabriquée dans l'échantillon. Sur les 30 DOI des sources de correction : 29 résolus et conformes à l'intitulé ; 1 en 404 (GT9-073, mi9).

## Suivi de RE3

| RE3 | État |
|---|---|
| M1 R1 de G9 donnent la clé (17 items) | **Corrigé** : R1 lus, définitions et classifications sans la clé. |
| M2 R2 « Conduite suisse » de G9 (25 items) | **Corrigé** pour la liste, **non corrigé** pour ≥ 29 autres R2 : voir M1 ci-dessus. |
| M3 six doublons fonctionnels | **Levé** (lecture des paires, anti-clone). |
| M4 sept traitements sans dose | **Corrigé pour les 15 doses** sauf GT9-052 (C1). **Balayage complet** : C2 et M2 s'y ajoutent. |
| m2 GT9-071 cible K⁺ | **Corrigé** : « haut de la norme » ; KCl ≤ 40 mmol/l, ≤ 10 mmol/h, contrôle toutes les 1-2 h ; magnésium 8 mmol IV (ERC 2025). |
| m6 références complètes | **Corrigé** pour GT9-031 R2, FT9-008 R1, FT9-037 R1. |
| m7 sources de rappel courtes | **Partiel** : 353 → 236, comme annoncé. Les R2 de G9 de M1 en font partie. |
| m8 renvois « Référentiel interne » | **Corrigé** (retrait des renvois ; effet sur 63 ci-dessus). |
| m10 détecteur R1/R2 | **Insuffisant** : voir M1. |
| m1, m3 à m5, m9, m11, m12 | Non réexaminés un par un ; aucun écart nouveau constaté sur les items touchés. |

## MINEURS (15)

mi1 GT9-005 : seuil de fibrinogène « 1,0 à 1,5 g/l » attribué à l'ELN 2019, qui retient > 1,5 g/l.
mi2 GT9-060 : carbimazole « repris à forte dose » sans dose ni équivalence avec le méthimazole (60-80 mg/j) ; doses ATA exprimées pour PTU et méthimazole.
mi3 GT9-095 : doses attribuées à « l'information professionnelle Efient », source réelle = RCP EMA ; fiche suisse non relue ; « 5 mg dès 75 ans » simplifie le RCP (non recommandé ≥ 75 ans, 5 mg si traitement jugé nécessaire).
mi4 GT9-052 : doses en notation européenne (49/51 mg) ; en Suisse, Entresto se prescrit en 50, 100, 200 mg.
mi5 FT9-049 : produits suisses du sulfate ferreux non cités ; la clé « un jour sur deux » est présentée comme première intention, la BSG commence par un comprimé quotidien (nuance écrite dans l'explication).
mi6 FT9-090 : amorce et notion partagées avec FT12-051.
mi7 GT9-045 : scénario voisin de ST2-013 (IEC, angio-œdème résistant) ; nœuds distincts.
mi8 FT9-038 : indice lexical sur l'option B.
mi9 GT9-073 : DOI 10.53738/REVMED.2026.22.961.48644 non résolu (404), l'URL de l'article répond (200).
mi10 FT9-008, FT9-042, FT9-075 : caractéristique 63 retirée alors qu'une source suisse existe.
mi11 33 items (31 F9, 2 G9) sans source suisse après retrait de 63 : à signaler au lecteur de la conduite suisse.
mi12 236 sources de rappel courtes restantes (RMS, mediX, HUG, AIPS, OFSP) sur 152 items.
mi13 FT9-082 : vaccins sans schéma ni doses (« sans objet » jugé par RAPPORT_7) ; un renvoi chiffré au plan suisse 2025 est préférable.
mi14 Faute de langue : GT9-027 « selon le dose de couverture de stress » (« la dose »).
mi15 Médias introuvables (38) : le dépôt ne contient pas les fichiers d'images référencés par F9 et G9.

## Hors périmètre et limites

Je n'ai relu ni les 20 références citées de mémoire par RAPPORT_7 (une par une), ni les 100 items de F9 pour la fuite de clé dans R1/R2 au-delà du détecteur (3 alertes lexicales lues : FT9-016, 017, 023, sans fuite). L'image de GT9-045 n'a pas pu être vue. Les « déclare N » de `controle_75` (préexistantes, 534 erreurs au total sur les 6 fichiers) ne sont pas réexaminées une à une ; je n'ai vérifié que l'absence d'erreur nouvelle. Aucune écriture, aucun commentaire, aucun label ; rien lu dans `psychotherapie-personnelle-de-Vial/`, ni dans le dossier Drive protégé, ni dans un dossier de patient.
