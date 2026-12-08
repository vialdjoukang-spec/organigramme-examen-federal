# BRIEF — contre-audit indépendant des corrections du 08.12.2026

Destinataire : un contre-auditeur qui n'est **pas** l'auteur des corrections (ni Leona, ni l'agent qui a rédigé les items). Règle : `_skills/contre-audit-integrite-agent`. L'auteur n'a pas réalisé ce contre-audit ; le contre-audit antérieur (`CONTRE_AUDIT.md`, VALIDÉ AVEC RÉSERVES) avait été fait par le même exécutant : il ne vaut pas validation indépendante.

Racine : `reprise_production/QCMs_XAI`. Branche : `qcm-f15v05-g10v05-corrections-20261208` (PR n° 781 vers `reprise-production-20261207`). Pas de merge, pas de modification de `main`.

## A. Périmètre à contre-auditer

### A1. Corrections de la PR 781 (état du premier lot)
| Fichier | sha256 avant | sha256 à la publication du lot 1 |
|---|---|---|
| F/tour9/qcm.json | 9e824283d4e07ef48d1efaa915962ff32e89d2f5af83ddbef18d2d3759af41b4 | 18da737c574fc49999e024e25e1f9c39b36b7685fcad578e78906f4d39616d8d |
| G/tour9/vague03_qcm.json | b1f38d0c925e83d158c610f40c41ecf823da279888c75814c95a027280f9e8dd | de470ee2418c47f94ffbd7a2634227f93c579c5f2859695eee9ddc8dd05e678d |
| G/tour10/vague05_qcm.json (GT10-085, contrôles seuls) | — | d3aa4a07d1fef2f167551379081a7a62f864dad638a34951009f9c855debb112 (inchangé) |

Items : FT9-052 (dose de fer IV, critique), FT9-057 (suivi MGUS), GT9-042 (cholestase gravidique), GT10-085 (rappels retouchés par le hub). Sauvegardes : `F/tour9/avant_corrections_20261208_qcm.json`, `G/tour9/avant_corrections_20261208_vague03.json`. Sources locales : `_etat_des_lieux/rapports/R_CORRECTIONS_20261208/sources/` (extraits `EXTRAITS.md`).

### A2. Nouveau lot : 7 items anti-clone de G/tour9/vague03 (étape 1)
Sauvegarde : `G/tour9/avant_corrections_20261208b_vague03.json` (sha de470ee2…e678d). État après étape 1 : `G/tour9/avant_migration_rappels_20261208_vague03_qcm.json` (sha 9920a6547ba482ba464cafa0846a2fd893fcf3f06635c883455085e3bad77a0f). Script : `R_CORRECTIONS_20261208/patch_g9v03_anticlone.py` (rejouable depuis la sauvegarde).

| Item | anti-clone avant (voisin) | après (voisin) | sha item avant | sha item après étape 1 |
|---|---|---|---|---|
| GT9-044 | 0.580 (G03-002) | 0.431 (G03-002) | 0ad0d5f01be3d805a39c8ba2cf847760738b97fef987d074a02da7f762c92016 | 5fe7adf0d0712d295bfde9beb53f75afab842d3abd22037ef3b37967e50010eb |
| GT9-045 | 0.637 (ST2-013) | 0.469 (ST2-013) | a7ccb716f69bc2f6213be8754aea190e34b4ebd35427599ffebe0d0dbbcb0f5d | 37c76461006a0aa91aae97b7191da9f184b8ddce11988f84414200ed7fca34eb |
| GT9-049 | 0.695 (ST12-001) | 0.369 (ST12-001) | b6b649700ec48c3a207fa12d0d31f001f3c2890a79922c331c44975f88008143 | a7bbdca037263cc701be7235d5d361d9a39b9e0bdd5085939c9bf72ea863b985 |
| GT9-050 | 0.496 (GT5-074) | 0.305 (FT2-052) | 831e794882f50542b26a121a29fdce904bd6f85c96440d47210de1fc047bfd33 | 196c344e06349419be5d32c6edbb13850c9c3c77f5c73ea696bb8abec990c26f |
| GT9-054 | 0.520 (FT4-074) | 0.436 (FT9-031) | 22a683d378b392662e2586d26418b89fe8480c6d507452b610758073f12bb456 | e1e90049ac3380005d935ea4f53af22f0b150ce531e5af4a066ea921062463f6 |
| GT9-055 | 0.532 (G07-001) | 0.382 (G07-001) | fa531af8a17fd630bb23d10ae00256e453b5436fea265144c5fc9b8c356f1844 | f2f195e9fee50ef05f889ac2b169a2249fe5d888595ab2f6db3fbf8bfff04842 |
| GT9-057 | 0.606 (GT8-020) | 0.387 (GT9-035) | 9d5da6819c63d09594bb0a13c85ceced5fd923f794cbedfe33c203a48c3e262f | c126fcac97492225672cd1ce6009dba4a88869fb6c30f991be423c9339f9ecbe |

(sha item = sha256 de `json.dumps(item, sort_keys=True, ensure_ascii=False)`, comme `ca_rejeu.py`.) Rapports : `R_CORRECTIONS_20261208/anti_clone_g9v03_avant_20261208b.json` et `..._apres_20261208b.json`.

Changements déclarés : vignette, question, options, correction, `differentiels`, `redaction` ; le fond médical (diagnostic ou conduite correcte, lettre de la clé) est censé rester identique. Contexte changé : GT9-054 étiologie (metformine/IPP → bypass gastrique), GT9-057 lieu (La Brenaz, Genève → Hôtel de police, Lausanne ; le détenu devient un homme interpellé), patients et voisins de menu long pour GT9-045/049/055, options de GT9-050. Aucune erreur médicale n'a été trouvée par l'auteur ; ce point reste à vérifier.

### A3. Migration des rappels G/tour9 (étape 2)
Format liste `[terme, survol, [sources]]` → objet `{terme, survol, fenetre, sources}`, `fenetre` = copie exacte de `survol`. Script `migration_rappels_g9.py`, sauvegardes `G/tour9/avant_migration_rappels_20261208_vague02 à 05_qcm.json`.

| Fichier (sha256 final) | sha256 avant migration |
|---|---|
| G/tour9/vague01_qcm.json : 83f13400907c2207803458bb990a4bd6bed1caab3d754bbd0a9ff5c1f4996953 | inchangé (déjà au format objet) |
| G/tour9/vague02_qcm.json : e8c85555596e73954ad351e4c1aac12602e771a87b9a577a0c573e6082bb3b65 | 39583d6f632828851d85e82956b6eb25ffc07b718e612951daadaf7c47379ce6 |
| G/tour9/vague03_qcm.json : e5da68256ca8151e9b12e89a134aa5d80d42effbd4f6340f93f8c0ef370d3193 | 9920a6547ba482ba464cafa0846a2fd893fcf3f06635c883455085e3bad77a0f |
| G/tour9/vague04_qcm.json : 57db7eea1fd69ec677535c391832b6245d641a75b3da914c393bf4ab5ff42941 | 098616b105d3dcbaf00baac21886411709b869425d57c5c9eec4785a5888b627 |
| G/tour9/vague05_qcm.json : 116289758efd32e3cc692a704a6a9fb830026023edc6fc0e0f3b6dabe53bdc5d | a7d7df6f60ad4cc803331e16c5864bdb9ca770de07e940fd12143bccff55b370 |

## B. Points à vérifier (rejeu indépendant, sans reprendre les chiffres de l'auteur)

1. **Intégrité** : sha256 des fichiers ci-dessus ; diff item par item entre sauvegarde et état final : seuls les items déclarés changent ; ids, ordre, lettre de clé (`correct`), `ssp`, `caracteristiques`, `sequence`, `media` inchangés ; pour la migration, tout sauf `rappels` identique et pour chaque rappel `terme`, `survol`, `sources` identiques.
2. **Anti-clone** : `python3 _outils/essaim/anti_clone.py <fichier> --out <rapport.json> --quiet` sur G/tour9/vague03 ; les 7 items doivent être < 0,48 (niveau A_RELIRE possible pour GT9-044, -045, -054) ; chercher aussi de nouvelles collisions avec les autres vagues et les banques voisines (G10V05, F15V05).
3. **Contrôles** : `verifier_items` (0 hit), `controle_75` (comparer les erreurs avec les sauvegardes : aucune erreur nouvelle ; les erreurs de schéma `rappels` doivent avoir disparu), ratio clé / 2e plus long distracteur ≤ 1,15, clé strictement la plus longue ≤ 25 %, réponses de menu long présentes dans `_referentiels/longmenu_listes.json`, clés de `pourquoi_pas` = lettres non clés (menu long : = voisins), vignette ≥ 40 mots, aucun nom de marque, termes suisses, mention « agent » absente.
4. **Fond médical des 7 items (relire contre les sources)** :
   - GT9-044 : insuline IV différée tant que K+ < 3,3 mmol/l, KCl IV 10–30 mmol/h (RPC23a Vaud 2016, Kitabchi 2009) ; bicarbonate déconseillé si pH ≥ 7,0 ; la vignette (pH 7,08, bicarbonates 7 mmol/l, K+ 2,9) justifie bien « sévère » et K+ < 3,3.
   - GT9-045 : angio-œdème bradykinique sous IEC, sans urticaire, résistant aux antihistaminiques et aux corticoïdes (Muller & Harr, Rev Med Suisse 2016) ; les 5 voisins sont bien exclus par la vignette.
   - GT9-049 : polymyalgia rheumatica, critères EULAR/ACR (mediX PMR) ; nouveaux voisins (polyarthrite rhumatoïde, vascularite, arthrose, lymphome non hodgkinien, endocardite infectieuse) : plausibles mais non sourcés, à juger ; vérifier que la vignette exclut l'artérite à cellules géantes sans la proposer.
   - GT9-050 : séquence GT9-S03 (050-051-052) toujours cohérente (même patient, mêmes antécédents, infarctus ancien, valeurs reprises) ; la radiographie `media_d93b85ad.jpg` correspond à « cardiomégalie et surcharge » ; remplacement d'« aspirine » par « acide acétylsalicylique » (règle marques).
   - GT9-054 : carence en B12 ; schéma jours 1, 3, 5, puis hebdomadaire 1 mois, puis tous les 1–3 mois (mediX Vitamin B12-Mangel, màj 01/2019 : « bariatrische Operation » = patient à risque) ; la clé indique la cyanocobalamine (Vitarubin superconc. selon mediX) ; vérifier la cohérence avec le frottis `media_dc59d0a8.jpg`.
   - GT9-055 : 5-HIAA urinaire pour syndrome carcinoïde (CHUV, Rev Med Suisse 2012) ; chromogranine A sous IPP non interprétable ; gastrinémie sous IPP.
   - GT9-057 : CPP art. 253 (annonce de mort suspecte, ministère public, corps en l'état) ; contexte désormais vaudois (conduite_suisse : levée de corps par le ministère public, CURML) ; vérifier l'exactitude de cette phrase vaudoise, écrite sans source dédiée.
5. **Images** : GT9-045 (`media_b1aaf82c.jpg`, œdème labial, homme à peau noire : la vignette décrit un homme originaire du Cameroun), GT9-050 et GT9-054 : l'image correspond à la vignette et ne contredit pas la nouvelle version.
6. **Migration** : `fenetre` = `survol` est une copie sans texte nouveau ; juger si c'est acceptable pour le schéma (valeur sémantique de la fenêtre) et si le rendu des fenêtres de l'examen n'est pas dégradé.
7. **JOURNAL** : lignes du 08.12.2026 15:50 (Zurich) cohérentes avec les sha ; rapport `R_CORRECTIONS_20261208/RAPPORT_2.md`.

## C. Réserves déjà connues (ne pas les compter comme nouvelles)
- Hors périmètre, non corrigé : items G/tour9 encore ≥ 0,48 à l'anti-clone (vague01 : 7, vague02 : 9, vague04 : 12, vague05 : 1) ; GT9-058 0,504 et GT9-060 0,470 (vague03).
- `controle_75` : nombreuses erreurs de caractéristiques déclarées sur les autres items de G/tour9, présentes avant ces corrections.
- F/tour9 : 150 renvois vers `_sources/extraits/*.txt` (dossier absent) ; l'archive zip de la branche contient encore l'ancien chemin `F/tour9/G/tour9` ; redondance conceptuelle GT10-094 / FT9-052 / OT13-007.
- Seules les sources lues sont des pages publiques ; textes intégraux AIPS, SSGO, LUKS, KSW, RCOG, Onkopedia conservés en local uniquement.

## D. Livrable attendu
Un fichier signé `CONTRE_AUDIT_INDEPENDANT.md` dans ce dossier : verdict (CONFORME / CONFORME AVEC RÉSERVES / NON CONFORME), un tableau écart par écart avec la méthode de rejeu, le nom de l'auditeur et son indépendance vis-à-vis de l'auteur, le sha256 du fichier. Ne pas modifier les fichiers audités : toute correction passe par un nouveau lot.
