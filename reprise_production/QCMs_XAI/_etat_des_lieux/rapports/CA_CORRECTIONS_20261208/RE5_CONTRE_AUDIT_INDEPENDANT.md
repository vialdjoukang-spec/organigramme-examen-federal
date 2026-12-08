# RE5 — Contre-audit indépendant du lot 8 (F9 et G9)

Auditeur indépendant (Leona). Date : 8 décembre 2026. Branche `qcm-f15v05-g10v05-corrections-20261208`, PR 781, tête `77567dc50719789bee943555060baa6905cebabb`.
Rôle : j'audite, je ne corrige rien. Aucun fichier de QCM n'a été modifié.

## Verdict

**NON CONFORME à la fusion en l'état, avec un net progrès : 0 critique, 3 majeurs, 18 mineurs.** Les deux critiques de RE4 (C1 GT9-052, C2 FT9-028) sont levées sur le fond, vérifiées à la source primaire. Les six doses de M2 sont exactes. Trois majeurs restent, tous courts à corriger :

- **M1** : le rapport 8 annonce « 0 défaut résiduel », or dix items nomment encore un traitement sans posologie, rangé en « X » par l'inventaire.
- **M2** : la promesse « chaque dose garde un extrait mot pour mot » n'est pas tenue pour 17 des 63 entrées d'EXTRAITS (la ligne probante manque, bien que la source la contienne).
- **M3** : FT9-049 se contredit sur la posologie du fer.

Règle de classement (celle de RE3 et RE4). Critique : dose fausse, ou clé qui est une prescription sans aucune dose. Majeur : fuite systématique de la clé, ou médicament cité sans dose dans l'explication. Mineur : imprécision de source, de forme ou de nœud. Si Vial applique sa règle la plus stricte (« toute dose manquante est un échec critique »), M1 devient critique.

## Méthode (rejeu indépendant)

- **Intégrité.** Les six fichiers de QCM de la boîte sont identiques (sha256) à ceux de la tête `77567dc5` (F9 `f261dbaaf93d`, v01 `e2ba6a7a9115`, v03 `0991d709cb3c`, vérifiés). Différentiel item par item contre les sauvegardes `…20261208j_*` : 79 items modifiés, comme annoncé. `correct`, ids et ordre inchangés ; options inchangées sauf FT9-038 B ; hors correction et rappels, seuls FT9-008 et 075 (caractéristique 63), FT9-038 (option B) et FT9-090 (vignette) bougent.
- **Doses.** Relecture, dans les textes locaux de `sources/lot8/` (relevés du 08.12.2026), des items prioritaires et de tous les autres items à dose ajoutée (tableau plus bas).
- **Extraits.** Parseur indépendant de la section « Lot 8 » d'EXTRAITS.md : 63 entrées, 145 lignes. Chaque ligne se retrouve verbatim dans son fichier (0 échec, comme annoncé). Test de fond ensuite : les nombres de la description de chaque entrée figurent-ils dans les lignes citées ? Non pour 17 entrées (M2).
- **Inventaire.** 1 926 mentions (D 487, D\* 212, X 1 227). Tirage uniforme de 60 lignes X (graine 8122026) ; tirage stratifié de 45 lignes X parmi les 212 lignes des champs prescriptifs (`reponse`, `pourquoi_juste`, `conduite_suisse`, `lecture_examen`) classées hors sujet, diagnostic, cause, abstention ou geste (graine 77) ; balayage indépendant des 200 items (lexique de plus de 250 molécules et classes, dose cherchée à 140 caractères du terme).
- **R2.** Les 45 R2 réécrits (40 en G9, 5 en F9) lus en entier ; recouvrement lexical R2/clé sur les 200 items ; 45 références vérifiées sur Crossref (volume et page).
- **Contrôles automatiques** (artefacts dans `rejeu_independant/re8/` sur la boîte) : `anti_clone` 0 BLOQUANT sur les six fichiers (avec G/tour11 et les 600 items des vagues non publiées) ; A_RELIRE F9 41, v01 6, v02 10, v03 6, v04 14, v05 4 (identique au rapport 8) ; `verifier_items` 0 alerte ; `controle_75` 0 erreur nouvelle contre les sauvegardes j ; ratio clé/2e ≤ 1,15 partout ; clé strictement la plus longue : G9 9/70, F9 13/73 (≤ 25 %) ; lettres A–E G9 14/15/16/14/11, F9 15/14/15/15/14 ; K′ aucun ++++ ni ---- ; `pourquoi_pas` : clés = lettres non justes, 0 écart ; listes de menus longs inchangées ; vignettes ≥ 40 mots ; mot « agent » : 1 occurrence (GT9-043, « agent halogéné », légitime).

## CRITIQUES (0)

Aucune dose fausse, aucune clé-prescription sans dose.

### Suivi de C1 et C2 (RE4) : levés

**C1 GT9-052 (sacubitril/valsartan 24/26 mg).** Corrigé. L'information professionnelle suisse d'Entresto (`entresto_fi_ch.txt` l.117-118) donne 50 mg deux fois par jour (comprimé 24/26 mg) au patient non traité par IEC ni sartan, doublé toutes les 2 à 4 semaines jusqu'à 200 mg deux fois par jour (97/103 mg). L'item dit la même chose (3 à 4 semaines selon l'EMA, ce que le RCP confirme), réserve 49/51 mg au patient déjà sous IEC ou sartan et arrête l'IEC 36 heures avant. Autres doses : Forxiga et Jardiance 10 mg ; Concor 1,25 mg (IP l.111) ; Triatec 1,25 mg en insuffisance cardiaque (IP) ; spironolactone 25 mg (Qaialdo, RCP EMA « instauré à une dose de 25 mg », NYHA III-IV, K ≤ 5,0 ; ici NYHA III, K 4,6, DFGe 52 : compatible). Réserves en mineur (mi6).

**C2 FT9-028 (thiamine et KCl).** Corrigé. Thiamine 200 mg trois fois par jour IV avant tout glucide : EFNS 2010 (« before any carbohydrate, 200 mg thrice », l.28) et RMS 2017 (200 à 500 mg trois fois par jour, l.201). KCl : au plus 40 mmol/l en périphérie et 10 mmol/h ; la kaliémie du patient étant de 2,9 mmol/l (> 2,5), l'IP Sintetica (l.111-113) donne bien 40 mmol/l. Réserves en mineur (mi8) et en M2 (la ligne 10 mmol/h manque dans EXTRAITS).

## MAJEURS (3)

### M1 — Traitements nommés sans posologie, rangés en « X » ; « 0 défaut résiduel » est inexact

RAPPORT_8 : « 0 défaut résiduel ». Mon balayage indépendant et l'échantillon stratifié montrent dix items où un traitement recommandé reste sans dose :

| Item | Traitement sans dose | Où |
|---|---|---|
| FT9-047 | schéma antituberculeux HRZE (durées seules) ; prévention par pyridoxine « en cas de dénutrition, grossesse… » | `pourquoi_juste`, `conduite_suisse` |
| FT9-032 | « substitution en B12, souvent parentérale au début, parfois orale à forte dose » (Biermer) | `conduite_suisse` |
| FT9-040 | « substitution en vitamine C » (scorbut) | `conduite_suisse` |
| FT9-037 | rachitisme constitué : « substitution adaptée en vitamine D avec apport calcique » (seule la prophylaxie 400 UI/j est dosée) | `conduite_suisse` |
| GT9-098 | azithromycine « 2 à 5 jours » (durée sans dose) | `conduite_suisse` |
| GT9-060 | propranolol, nommé dans l'option juste, sans dose (la dose figurée est celle du bisoprolol ; Elmenyar donne 60-80 mg, absent de l'item) | option a, `pourquoi_pas` |
| GT9-012 | capsaïcine, anesthésiques locaux | `pourquoi_juste` |
| GT9-018 | analogues de la somatostatine | `conduite_suisse` |
| FT9-087 | ruxolitinib | `conduite_suisse` |
| FT9-038 | « autre fer IV moins exposé (dérisomaltose) » | `pourquoi_juste` |

Fiabilité du classement « X ». Tirage uniforme de 60 lignes : 2 vraies omissions (FT9-047 pyridoxine, FT9-038 dérisomaltose), soit 3,3 % (IC 95 % de Wilson 0,9 à 11,4 %), et 4 libellés inexacts sans effet sur les doses (FT9-028 « glucose : valeur biologique », FT9-030 « sans attendre : abstention », FT9-038 « fer : valeur biologique », FT9-054 « substitution : geste »). Tirage stratifié de 45 lignes dans les champs prescriptifs rangés hors sujet : 7 omissions (FT9-032, 037, 040, 047, 010 substitution de l'AAT, GT9-056 bisoprolol, GT9-063 doxycycline et ivermectine crème), soit 15,6 % (IC 95 % 7,8 à 28,8 %). Le classement tient pour les distracteurs, les mécanismes, les biologies et les abstentions ; il ne tient pas pour la strate « traitement cité en complément ». La cause : les remplacements en bloc par identifiant d'item (listes OVR et XI de `inventaire_lot8_classer.py`).

À faire : une dose pour chacune des dix lignes (ou une formulation sans traitement, par exemple « traitement selon l'information professionnelle ») ; rejouer l'inventaire sans les listes OVR et XI.

### M2 — EXTRAITS : 17 entrées sur 63 ne portent pas la ligne probante

Le rapport promet « chaque dose garde un extrait mot pour mot de sa source ». Les lignes citées existent bien (0 échec), mais l'outil a retenu les trois premières lignes qui contiennent le nombre, pas celle qui prouve. Pour 17 entrées, un nombre de la dose manque dans les lignes citées. La source locale contient la valeur dans chaque cas (vérifié ligne par ligne) :

| Entrée | Absent des lignes citées | Où se trouve la preuve |
|---|---|---|
| FT9-028 KCl | 10 mmol/h | `kcl_sintetica_fi_ch.txt` l.111-113 |
| FT9-065 NICE | thiamine 200-300 mg, 10 kcal/kg/j | `nice_cg32.txt` l.145, 148 |
| GT9-014 esmolol | 300 µg/kg/min | `brevibloc_fi_ch.txt` l.115, 118 |
| GT9-023 et GT9-068, O2 | 2-6 et 5-10 l/min ; cible 100 % et masque 15 l/min dans l'intoxication au CO | BTS l.140, 389 (E6) |
| GT9-095 | prasugrel 60 et 10 mg ; ticagrélor 180 mg (les lignes citées sont des titres de comprimés) | `efient_rcp_ema_fr.txt` l.68, 80-84 ; `brilique_ip_ch.txt` l.113 |
| FT9-093 pantoprazole | dose i.v. (lignes citées : composition des comprimés) | `pantozol_fi_ch.txt` l.152 |
| GT9-066 clindamycine | 900 mg/8 h (ligne coupée à « (ou ») | `rms_chargui_2014.txt` l.173-174 |
| GT9-060 JTA/JES | bisoprolol 5 mg | l.723 |
| GT9-009 et GT9-058 | salbutamol 10-20 mg, glucose 25 g | `ukka_hyperk_2023.txt` l.523 |
| FT9-089, GT9-080, GT9-079, GT9-008, GT9-047, FT9-049 | un nombre de la description seul | présent dans la source |

Quatre doses d'items du périmètre n'ont **aucun** extrait nulle part dans EXTRAITS.md : GT9-061 altéplase 10 mg puis 90 mg sur 2 h ; GT9-070 lorazépam 2 à 4 mg ; GT9-081 valaciclovir 1 000 mg trois fois par jour 7 jours ; GT9-076 oxygène 10-12 l/min. Ces valeurs sont exactes à mon sens, mais le rapport ne les déclare pas. L'inventaire précise lui-même que 143 mentions « D » (61 items) n'ont, dans l'item, aucune source qui nomme le terme, et que la colonne est « indicative ».

À faire : pour chacune des 17 entrées, citer la ligne qui porte la dose (numéro de ligne) ; extraire les quatre doses ci-dessus.

### M3 — FT9-049 : posologie du fer contradictoire

La clé est « fer oral un jour sur deux ». `pourquoi_juste` : « sulfate ferreux 200 mg (65 mg de fer élément) un jour sur deux ». `conduite_suisse` (ajouté au lot 8, mi5 du rapport) : « Tardyferon (80 mg de fer(II)), 1 comprimé le matin ». Le lecteur lit d'abord un jour sur deux, puis chaque jour, avec deux sels et deux doses élémentaires (65 mg, 80 mg). La BSG 2021 débute par un comprimé quotidien et passe à un jour sur deux en cas d'intolérance : l'item doit choisir et le dire (par exemple « Tardyferon 80 mg, un jour sur deux, pour une meilleure absorption »), avec une seule dose élémentaire.

## MINEURS (18)

**mi1 — Marques : règle 67 contre « DCI [Marque] » (priorité 7). Je tranche pour la règle 67.**
- Textes de la boîte. `controle_75.py` règle 67 (`not R(MARQUES, all_text(it))`), rangée parmi les règles UNIVERSELLES : « erreur si violée par n'importe quel item ». Aucun fichier de `_skills/` ne contient de règle « DCI [Marque] » (recherche de marque, DCI, nom commercial, spécialité : seul `swiss-omni-specialist` demande de vérifier les noms de spécialités, ce qui concerne la vérification, pas la rédaction). Les `_skills/` et `controle_75.py` portent la même date de copie (07.12 10:49) et ne sont pas suivis par git : aucune date de commit pour les départager.
- Chronologie des documents. Le premier contre-audit (RE) demande « remplacer par la DCI … garder les marques seulement dans les citations verbatim, entre crochets ». RAPPORT_5 (08.12 18:03) en tire la pratique « DCI + [Marque] » pour quatre items. BRIEF_CA_INDEPENDANT, le document le plus récent (08.12 21:02), écrit : « marques retirées des textes notés (règle 67) : GT9-041, 052, 059, FT9-093 » et le remplacement d'« aspirine » par « acide acétylsalicylique ». Le texte le plus récent applique donc la règle 67 ; « DCI [Marque] » n'est qu'une pratique de rapport, jamais écrite comme règle.
- Constat. Le lot 8 a retiré cinq marques de la liste MARQUES (Concor, Keppra, Dafalgan, Pantozol, Epipen) mais en laisse treize hors liste, que l'outil ne teste pas : Triatec (FT9-073, GT9-052), Brevibloc (GT9-014), Forxiga, Jardiance et Entresto (GT9-052), Vitarubin Depot (FT9-033), Tardyferon (FT9-049), Ferinject (FT9-051), Zyloric (FT9-086), Xolair (GT9-008), Firazyr (GT9-045), Néo-Mercazole (GT9-060), Shingrix (GT9-081). Le critère « dans la liste ou non » est arbitraire.
- Décision. La règle 67 fait foi. Retirer ces treize marques des textes notés (les garder dans `sources`) ; pour Entresto, écrire « comprimé dosé à 24/26 mg », pas « Entresto 50 mg ». Si Vial préfère « DCI [Marque] », il doit l'écrire comme règle et la faire entrer dans `controle_75`.

**mi2 — Erreurs universelles encore présentes, non mentionnées.** `controle_75` : « universelle 67 » sur GT9-060, GT9-094 et GT9-095 (« aspirine » ; GT9-095 est un item du lot 8), « universelle 24 » sur GT9-081, « champ vrai interdit en Type A » sur GT9-090 et GT9-091. Toutes antérieures au lot 8 (0 erreur nouvelle, comme annoncé), mais le rapport ne dit pas qu'elles subsistent.

**mi3 — GT9-095, aspirine et prasugrel (priorité 8).** Aspirine 150-300 mg en charge puis 75-100 mg : exacte (ESC 2023), sans extrait primaire, déclaré. Acceptable sous réserve de citer l'IP suisse d'une aspirine cardio ou la ligne ESC 2023. L'IP suisse d'Efient est citée (« 60 mg puis 10 mg, 5 mg sous 60 kg, ≥ 75 ans déconseillé ») avec son URL, mais seul le RCP EMA a été relevé dans `sources/lot8/`. J'ai ouvert la page suisse : elle confirme les doses (« Aufsättigungsdosis von 60 mg … anschliessend 10 mg », « ≥ 75 Jahre … nicht empfohlen »). La citation est donc exacte mais non archivée : à relever.

**mi4 — GT9-008, cétirizine.** 10 mg puis jusqu'à 40 mg : exacte (AWMF « bis zu vierfacher Dosis »). La dose standard de 10 mg n'a pas d'extrait ; un IP suisse de cétirizine la fournirait. Omalizumab 300 mg toutes les 4 semaines : extrait Xolair présent. Acceptable.

**mi5 — Sources de remplacement (priorité 8).** JTA/JES 2016 (GT9-060) à la place de l'ATA : acceptable, car l'item l'écrit (« Doses (JTA/JES 2016) ») et car les doses sont lues textuellement (méthimazole 60 mg/j, PTU 600 mg/j, hydrocortisone 300 mg/j, KI environ 200 mg/j, dexaméthasone 8 mg/j, bisoprolol). Les schémas japonais ne sont pas les schémas ATA ; la correction ne le dit pas, il faut l'ajouter en une phrase. Carbimazole 15-20 mg trois fois par jour (FMS 2021) cohérent avec l'IP suisse (20 à 60 mg/j en 2 à 3 prises). Le rapport écrit « hydrocortisone 100 mg IV/8 h » : c'est 300 mg/j dans l'item, sans contradiction. IP suisses et AWMF : acceptables. RCP EMA (Qaialdo, Efient) : acceptables si l'étiquette est exacte ; Qaialdo n'est pas un produit suisse.

**mi6 — GT9-052, réserves.** (a) « Ce patient n'a jamais reçu d'IEC ni de sartan » : la vignette ne le dit pas (elle liste acide acétylsalicylique, atorvastatine, amlodipine). L'IP suisse conditionne la demi-dose à l'absence de traitement par IEC ou sartan à l'initiation : écrire « actuellement sans IEC ni sartan ». (b) Torasémide 10 mg (mediX) vaut pour un patient sans diurétique ; ici il est sous furosémide, sans équivalence donnée. (c) Les extraits Entresto EMA ne portent que des titres (M2).

**mi7 — GT9-014, esmolol.** Doses exactes (IP Brevibloc : 500 µg/kg en 1 minute, puis 50-100 µg/kg/min, jusqu'à 300 µg/kg/min). Elles viennent de l'indication périopératoire ; l'usage dans la dissection est hors indication, non dit. `sources` écrit « 500 µg/kg/min pendant 1 minute » (unité de l'IP allemand) alors que le texte écrit « 500 µg/kg en 1 minute » : unifier.

**mi8 — FT9-028 et FT9-030.** Benerva (« bis zu 200 mg täglich ») est citée à côté de 600 mg/j sans réconciliation : deux phrases suffisent (Benerva = dose de départ générique ; EFNS et RMS = Wernicke). FT9-030 (béribéri) reprend « jusqu'à 200 mg/j » : correct pour Benerva.

**mi9 — FT9-065 (NICE CG32).** Doses exactes (10 kcal/kg/j, 5 si cas extrême, thiamine 200-300 mg/j, K 2-4, P 0,3-0,6, Mg 0,2 IV ou 0,4 per os en mmol/kg/j). NICE ajoute que les suppléments se donnent « sauf valeurs élevées avant la renutrition » : à reprendre.

**mi10 — FT9-073.** Ramipril 2,5 mg au départ (indication HTA de l'IP) ; en néphropathie l'IP donne 1,25 mg, maximum 5 mg. À préciser selon l'indication.

**mi11 — R2 résiduels (priorité 6).** Sur les 45 R2 réécrits : aucune fuite lexicale (recouvrement maximal 0,40). Fuites de sens : **GT9-068** (le R2 « le taux de carboxyhémoglobine reflète mal la gravité » donne la valeur de l'option b) ; **GT9-062** (le R2 « parasitémie > 10 % » contredit le seuil suisse de 2 % de l'item et laisse deviner l'option d). R2 non réécrits qui redisent la clé : **FT9-015** (tériparatide « 24 mois au plus »), **FT9-086** (objectif de réponse moléculaire majeure), **GT9-093** (siège et degré de la sténose) ; limite : **GT9-003** (seuil de 20 % de blastes). GT9-031, 048 et 066 : propres, références réelles.

**mi12 — Références des R2 (priorité 6).** 45 références vérifiées : 30 retrouvées à l'identique (volume, page) ; 10 sans volume ni page (OMS, CDC, NICE, KDIGO, OAC, loi sur la transplantation) : à contrôler à l'URL ; 5 références réelles que Crossref ne place pas en tête (ESC endocardite 2023, Fourth Universal Definition 2019, ESC insuffisance cardiaque 2021, ESC embolie pulmonaire 2019, Berlin et Fowkes 1983) : les premiers résultats sont des errata ou des commentaires, comme noté dans RE4. Aucune référence fictive.

**mi13 — FT9-008 et FT9-075 (priorité 9).** Caractéristique 63 ajoutée. Les sources étaient déjà suisses (LAGH sur fedlex, Suva) ; le lot a ajouté le mot « suisse » à leur titre pour que l'expression régulière SUISSE du contrôle les reconnaisse. Acceptable, car les deux sources sont suisses (RS 810.12 pour la LAGH : exact) ; mieux vaudrait ajouter « fedlex » et « Suva » à l'expression.

**mi14 — FT9-038 et FT9-090 (priorité 9).** FT9-038 : l'option B (« d'origine médicamenteuse, par excès de FGF23 ») est plus juste que « par déficit en phosphate » ; l'option D (« tumeur sécrétant du FGF23 ») partage « FGF23 », et seul le contexte (perfusions de carboxymaltose) départage : acceptable ; ratio 1,013, la clé est strictement la plus longue d'un caractère. FT9-090 : « bombe brièvement au début de chaque miction » remplace « se gonfle comme un ballon » ; sans effet sur la clé ; la dose de bétaméthasone (0,05-0,1 %, deux fois par jour, 4 à 8 semaines) reste dans l'item.

**mi15 — GT9-068, attribution.** `pourquoi_juste` attribue à la RMS (Schaub 2009) « masque à réserve à 15 l/min, cible SpO2 100 % » ; ces valeurs viennent de la BTS 2017 (E6 : « aim at an oxygen saturation of 100 % and use a reservoir mask at 15 L/min »). Citer la BTS pour elles.

**mi16 — Inventaire : libellés et colonne de source.** Plusieurs justifications sont inexactes sans effet sur la dose (M1). La colonne « source citant le terme » contient un texte de remplacement pour 143 mentions D (61 items).

**mi17 — Contrôles limités.** Module `jsonschema` absent de la boîte : validation de schéma minimale. 38 médias absents du dépôt : images non contrôlables (réserve déjà dite en RE4). Positions K′ vraies : d à 43 % sur les 200 items, c et d à 41 % en F9, sous le plancher de 45 % de la règle (options inchangées, antérieur au lot).

**mi18 — Mineurs de RE4.** mi1 (GT9-005 seuils ELN) : exact (100-150 mg/dl). mi2 : voir mi5. mi3 : voir mi3 ci-dessus. mi5 : voir M3. mi6, mi8, mi9, mi10, mi13, mi14 : appliqués et conformes (FT9-082 : amoxicilline/acide clavulanique 2 000 mg puis 1 000 mg deux fois par jour, moxifloxacine 400 mg, lignes CHUV l.114-116). mi7, mi11, mi12, mi15 : inchangés, déclarés.

## Doses ajoutées : verdict par dose (priorités 1 à 4)

| Item | Dose du lot 8 | Source lue | Verdict |
|---|---|---|---|
| GT9-052 | sacubitril/valsartan 24/26 mg ×2/j, doublé toutes les 2-4 sem. ; Forxiga, Jardiance 10 mg ; spironolactone 25 mg ; ramipril 1,25 mg ; bisoprolol 1,25 mg | IP Entresto, Forxiga, Jardiance, Concor, Triatec ; RCP Qaialdo | exactes (mi6) |
| FT9-028 | thiamine 200 mg ×3/j IV ; KCl ≤ 40 mmol/l, ≤ 10 mmol/h | EFNS l.28 ; RMS l.201 ; Sintetica l.111-113 | exactes (mi8) |
| FT9-002 | ivermectine 200 µg/kg/j × 2 jours | RMS 2015 l.205-206 ; CDC l.7, 12 | exacte |
| GT9-014 | esmolol 500 µg/kg en 1 min, 50-100 µg/kg/min, ≤ 300 | IP Brevibloc l.111-118 | exacte (mi7) |
| FT9-065 | NICE CG32 | l.145-149 | exacte (mi9) |
| FT9-093 | paracétamol 1 g i.v. ≤ 4×/j, intervalle ≥ 4 h, ≤ 4 g/j ; morphine 2,5 mg/5 min ; pantoprazole 40 mg i.v./j ; amox/clav 1,2 g/6 h ; ceftriaxone 2 g/24 h + métronidazole 500 mg/6 h | Dafalgan i.v. l.97 ; Sintetica l.107 ; Pantozol l.152 ; WSES l.361 | exactes (extraits : M2) |
| GT9-023 | O2 2-6 l/min ou masque 5-10 l/min, SpO2 94-98 % | BTS l.97, 140 | exacte |
| GT9-068 | masque à réserve 15 l/min, cible 100 % (CO) | BTS l.389 | exacte (mi15) |
| FT9-004 | vancomycine 125 mg ×4/j, fidaxomicine 200 mg ×2/j, 10 j | ESCMID l.658-694 | exactes |
| FT9-015, 026, 039 | calcium 500-1 000 mg/j ; vitamine D 800-1 000 UI/j ; 100 000 UI/2 sem ×4 puis 2 000 UI/j ; gluconate de Ca 10-20 ml dans 50-100 ml de glucose 5 % en 10 min | SVGO ; RMS 2011 l.213 ; SfE | exactes |
| FT9-023 | dénosumab 60 mg/6 mois | Prolia l.98 | exacte |
| FT9-042, 043 | vitamine A 200 000 UI J1, J2, J14 ; femme ≤ 10 000 UI/j ou ≤ 25 000 UI/sem | OMS 1997 | exactes |
| FT9-051, 071, 086, 100 | fer 1 cp/j ; Ferinject 1 000 mg ≤ 20 mg/kg ; nitrofurantoïne 2×100 mg, fosfomycine 3 g ; imatinib 400 mg, allopurinol 300-600 mg (Zyloric l.93) ; prednisone 40-60 mg, MP 0,25-1 g | BSG ; AIPS ; SSGO ; Glivec ; EULAR | exactes |
| FT9-073 | ramipril 2,5 mg ; 1,25 mg si DFG 20-50 | Triatec | exacte (mi10) |
| FT9-082 | amox/clav 2 000 mg puis 1 000 mg 2×/j ; moxifloxacine 400 mg | CHUV l.114-116 | exactes |
| GT9-005, 008, 009, 041, 045, 047, 050, 058, 059, 079, 080, 081 | ATRA 45 mg/m²/j ; cétirizine ; Ca gluconate 30 ml, insuline 10 U + glucose 25 g ; adrénaline 0,3 mg ; icatibant 30 mg ; chlorure d'aluminium, toxine botulique ; torasémide 10 mg ; CaCl₂ 10 ml, salbutamol 10-20 mg ; prednisone 1-1,5 mg/kg, lévétiracétam 500 mg ×2 ; paracétamol 500-1 000 mg ; NaCl 4-6 l/24 h, zolédronate 4 mg ; Shingrix 2 doses | sources locales | exactes (torasémide : mi6) |
| GT9-060 | méthimazole 60, PTU 600, hydrocortisone 300 mg/j, KI 200 mg/j, bisoprolol 2,5-5 mg | JTA/JES l.325, 422, 433, 723 | exactes ; propranolol sans dose (M1) |
| GT9-095 | prasugrel 60 puis 10 mg, ≥ 75 ans 5 mg ; ticagrélor 180 puis 90 mg ×2 ; aspirine 150-300 puis 75-100 mg | EMA l.68-84 ; Brilique l.113 | exactes ; aspirine sans extrait (mi3) |

## Balayage indépendant des doses absentes (priorité 5)

471 couples item-terme (clé, réponse, `pourquoi_juste`, `conduite_suisse`, `lecture_examen`, rappels) ; 182 sans dose à 140 caractères ; 27 dans la clé ou la réponse, tous des diagnostics, mécanismes, examens ou classes : aucune clé-prescription sans dose (FT9-027 « forte dose » est dosé dans `pourquoi_juste`, FT9-033 dans `conduite_suisse`, FT9-082 est dosé). Les vrais résidus sont ceux de M1.

## Limites

Références vérifiées par Crossref et par les textes locaux, pas par PubMed. Images non contrôlables. Les extraits ont été relus dans les fichiers locaux (relevés du 08.12.2026), non ré-ouverts à l'URL, sauf Efient (ouvert) et les cinq références ESC et Berlin connues. Aucune dose de la clé n'a été prise d'un modèle.

## Suivi de RE4

C1 levé, C2 levé, M1 (fuites R2) corrigé sur 45 R2 réécrits (reste mi11), M2 (six doses) corrigé et exact. Nouveaux : M1 (dix résidus sans dose), M2 (extraits), M3 (FT9-049).
