# Rapport 6 — lot correctif après RE2_CONTRE_AUDIT_INDEPENDANT.md (sha256 f362b191…)
Auteur : Leona — 08.12.2026 (Zurich). Pas de contre-audit dans ce lot (rôle de l'auditeur indépendant).

## Fichiers
Sauvegardes `avant_corrections_20261208g_*` (= dépôt avant lot, sha identiques au lot 5). Scripts rejouables depuis les sauvegardes, idempotents : `lot6_common.py`, `lot6_G.py`, `lot6_F.py`. `correct`, format, ids et ordre inchangés partout.
| Fichier | avant (= lot 5) | après |
|---|---|---|
| G/tour9/vague01_qcm.json | 6456457f… | dcc627af… |
| G/tour9/vague02_qcm.json | 617c22a3… | 076f80f6… |
| G/tour9/vague03_qcm.json | d3686a1d… | 0c8a2aa7… |
| G/tour9/vague04_qcm.json | d8c190f9… | f94e6e9b… |
| G/tour9/vague05_qcm.json | 95f116a4… | 52ea5579… |
| F/tour9/qcm.json | 32976b80… | d509a9dc… |

## Majeurs
- **M1 B12 (FT9-033, GT9-054)** : le schéma « jours 1, 3, 5, puis hebdomadaire, puis 1–3 mois » est celui d'une version antérieure de mediX ; la version 05/2023 distingue : cyanocobalamine avec atteinte neurologique = 1000 µg IM tous les 2 jours jusqu'à l'amélioration de l'hémogramme, puis 1000 µg par mois ; hydroxocobalamine [Vitarubin Depot] = 1000 µg 2 à 3 fois par semaine, puis hebdomadaire 1 mois, puis tous les 2 à 3 mois ; voie orale possible après gastrectomie (jusqu'à 2000 µg). FT9-033 : réponse, conduite suisse, source. GT9-054 : option E, réponse, pourquoi_juste, source ; l'option D est allongée pour garder le ratio ≤ 1,15 (1,03) ; R2 « Substitution » (qui dévoilait le schéma) remplacé par « Réponse au traitement ».
- **M2 FT9-007 R2** : avis SSGO n° 50 = dépistage tous les 3 ans de 21 à 70 ans, cytologie de 21 à 29 ans, cytologie ou test HPV de première intention de 30 à 70 ans ; mention que le HPV primaire n'était pas couvert par l'assurance de base.
- **M3 FT9-037** : « OFSP/CFA : 400 UI pendant trois ans » supprimé. Texte : 400 UI/j la première année ; dès 2 ans, 600 UI/j pour les seuls groupes à risque (Paediatric Amendment 2016) ; les recommandations 2012 (600 UI/j en 2e et 3e années) sont signalées comme remplacées. R2 réécrit, source 2016 ajoutée à la correction.
- **M4 R1 qui nomment la clé** : 50 R1 réécrits dans F/tour9 (les 14 listés par l'auditeur : 003, 018, 019, 021, 025, 029, 100 ; 005, 012, 020, 031, 037, 038, 042, 046, 047, 048, 050, 053, 061, 075, plus ceux trouvés : 006, 007, 009, 024, 027, 028, 030, 032, 033, 036, 039, 040, 041, 043, 051, 052, 054, 057, 063, 064, 066, 067, 070, 072, 085, 086, 087, 091 ; FT9-092 : délai ajouté). 27 R1 réécrits dans G/tour9 (GT9-005, 006, 007, 013, 016, 017, 020, 026, 027, 028, 033, 035, 036, 039, 040, 042, 045, 052, 057, 063, 064, 075, 090, 092, 094, 095, 100). Règle : le R1 est une notion amont (définition, différentiel, bilan de base) qui ne nomme ni la clé ni son mécanisme. Détecteur de fuite (recouvrement lexical R1/clé) : 0 alerte sauf FT9-024 (le terme « FRAX » figure dans la clé et dans l'énoncé).
- **M5 GT9-071** : vignette complétée (magnésium 8 mmol donné, épisodes arrêtés depuis 10 min) ; nouvelle clé : arrêt du sotalol et du thiazide, puis chlorure de potassium dilué (20 mmol dans 500 ml de NaCl 0,9 %, 10 mmol/h au plus) sous scope (HUG : jamais en bolus, 40 mmol/l et 10 mmol/h au plus en voie périphérique ; 5–10 mmol/h pour K⁺ 2,5–3,0 ; ESC 2022 : K⁺ 4,5–5,0). Distracteurs : amiodarone + potassium oral, bolus de potassium concentré (plus_fausse), métoprolol, choc synchronisé. Anti-clone : voisin le plus proche GT8-080 0,323 (avant 0,535), noeud 0,125.
- **M6 sources des rappels** : 0 code interne restant dans les 400 rappels des 6 fichiers (avant : F9 71 R1 et 23 R2, G9 3 R1 et 1 R2 portant « Référentiel F… », « Pratique… » ou « pratique suisse »). R2 : référence réelle propre à la notion (23 F9 + 1 G9 remplacées, 5 R2 F9 réécrits). R1 non réécrits : références de l'item (mappage au niveau de l'item, non notion par notion). FT9-079 R2 aligné sur la BSG 2021 (<15 réserves absentes ; <30 réserves basses ; 45 µg/l spécificité 0,92 ; >150 carence peu probable). Références réelles ajoutées à la correction de FT9-005, 009, 040, 041, 042, 046 (qui n'avaient que le référentiel interne).
- **Relecture des 100 R2 de F/tour9** (tous relus, pas l'échantillon) : défauts de fond retrouvés = ceux de l'audit (FT9-007, 037, 079, 091, 093) ; aucun autre défaut médical trouvé. FT9-093 : R2 remplacé (lipasémie, critère de Banks 2013) car il dévoilait le critère scanner/radiographie.

## Mineurs
FT9-097 : « hors AMM » signalé (l'AIPS vise les symptômes de l'HBP ; EAU : alpha-bloquant avant l'ablation de sonde). GT9-027 : hydrocortisone étiquetée schéma de crise/stress (NG243 §1.4.7, 1.7.1), relais d'entretien ; « tétracosactide [Synacthen] » ; R1 devenu « Craniopharyngiome » (l'ancien donnait l'ordre de substitution = clé). FT9-091 : type II de l'OMS complété. FT9-092 : R1 avec « dès que possible, au mieux dans les 4 h ; bénéfice décroissant » (le seuil de 48 h reste dans la correction). FT9-093 : voir M4.

## Contrôles (08.12.2026, Zurich)
- Anti-clone avec et sans G/tour11 : 0 BLOQUANT sur les 6 fichiers (`anti_clone_lot6_20261208h.json`).
- `controles.py` diff avec les sauvegardes : seules variations = ratio de GT9-054 (1,03) et GT9-071 (1,06) ; aucune erreur nouvelle. Clé strictement la plus longue : v03 2/11, v04 2/14, F9 7/64.
- Cohérence (pourquoi_pas, plus_fausse, K′, listes LM, noeud, crochets des sources) : 0 écart ; schéma des rappels valide (4 champs, sources non vides).

## Résiduels
- **G9 : R1 restant proches de la clé (non réécrits, jugement de lecture)** : une quarantaine de cartes « concept » de G9 reprennent la notion de la clé sans la nommer au sens strict (ex. GT9-001, 004, 009, 015, 018, 021–025, 029, 031, 034, 041, 043, 044, 049, 053, 055, 056, 058, 059, 065, 067, 069, 070, 073, 074, 076, 078, 080, 086, 093, 096, 098, 099). Lot dédié recommandé : refonte des R1 de G9.
- G9 R2 « Conduite suisse… » : une vingtaine reformulent la clé (non traités ; M4 ne vise que R1).
- Sources R1 non réécrits : mappage par item (par ex. FT9-008 R1 → LAGH ; FT9-069 R1 → EAU vessie) ; à relire notion par notion.
- Sources courtes non codées mais non bibliographiques restent dans quelques rappels (« OMS », « WSES », « KDIGO », « IMWG »).
- Sources non rouvertes : ESC 2022 (torsades : K⁺ 4,5–5,0, relu par synthèse secondaire), ESCMID 2021, KDIGO 2022, IMWG 2014, BSH 2020, Patchell, Müller 2019, AIPS metformine ; HUG potassium : document de 2011 ; Stoffel 2017, Zell 2005, Banks 2013, Cooper 2008, Hirschmann 1999, Hegyi 2004, Vlahakos 2003, Tefferi 2023, Sessa 2023 cités d'après les titres et les résumés, texte intégral non relu.
- F9 : 92 items gardent le « Référentiel interne » comme source de correction à côté de références réelles (hors rappels).
- Anti-clone F9 encore ≥ 0,48 (A_RELIRE, noeud < 0,30) : FT9-004, 006, 015, 016, 033, 034, 038, 045, 064, 067, 071, 090, 095.
