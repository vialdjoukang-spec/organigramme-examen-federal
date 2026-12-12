# Rapport R2 — G tour10 vague05 (rédacteur 2, Leona)

Date : 2026-12-08 11:47 (Zurich, CET). Autorisation propriétaire : pt722u. Activation du kit : OK (banque 6400 ; G 800, S 2300, F 1400, O 1900 ; 0 doublon).

## Livrable
- Fichier : `G/tour10/vague05_qcm.json` — 20 QCM (16 A, 4 K′, 0 menu long), médias nuls.
- sha256 (après corrections V2 du contre-audit, 2026-12-08 12:17 Zurich) : `02f46e30552571469b8132851aefb094ff72b3fb1a5a5b9324c340f89ed984b0`
- sha256 après les corrections V1 (copie `avant_corrections_v2_v05.json`) : `3df0a88833e1d43af5b032f7aba5ad7bcb1a76bb2c651f3eaf949bcab033c5b5`
- sha256 de la version auditée (copie `avant_corrections_v05.json`) : `d54b75bd5d08b405ce24b7fcdb21e6d9ffccb07015a84c6a3dea1c6d3ad5c288`
- Annexes : `V5_rapport.json` (sha des items), `anti_clone_V5.json`, `src/` (extraits de sources), `travail/` (générateur et contrôles).

## Items
| id | fmt | SSP | cible | thème | clé |
|---|---|---|---|---|---|
| GT10-081 | A | G7 | carcinome médullaire de la thyroïde | bilan préopératoire, NEM 2A probable (ATA 2015) | C |
| GT10-082 | K′ | G3 | syndrome de Sjögren | score ACR/EULAR 2016 | −+−− |
| GT10-083 | A | G5 | hypocalcémie/hypercalcémie | HHF : clairances Ca/Cr et génétique avant chirurgie (ESE 2022) | E |
| GT10-084 | A | G14 | Mort subite inattendue du nourrisson | couchage sûr après MSIN dans la fratrie (HUG 2024, AVASAD) | D |
| GT10-085 | A | G15 | syndrome des ovaires polykystiques | diagnostic chez l'adolescente sans échographie ni AMH (Teede 2023) | A |
| GT10-086 | A | G4 | polymyalgia rheumatica | décroissance de la prednisone (DACH 2025, EULAR/ACR 2015) | E |
| GT10-087 | A | G9 | eczéma de contact | patch-tests, coiffeuse | B |
| GT10-088 | A | G6 | Fièvre d'origine indéterminée | TEP-CT au 18F-FDG après bilan non conclusif (RMS 2021) | C |
| GT10-089 | K′ | G14 | hémorragie intracrânienne | HSA anévrismale : < 24 h, nimodipine, euvolémie, pas de phénytoïne (AHA 2023) | +−++ |
| GT10-090 | A | G12 | Insuffisance cardiaque décompensée | furosémide IV 1-2 × dose orale, natriurèse à 2 h (ESC 2021, AIPS) | D |
| GT10-091 | A | G7 | Anaphylaxie | sortie : 2 auto-injecteurs 0,3 mg, plan écrit, allergologue (AIPS, EAACI 2021) | E |
| GT10-092 | A | G1 | acromégalie | IGF-1 (Giustina 2023) | D |
| GT10-093 | K′ | G7 | céphalée en grappe | O2 100 % 10-12 l/min, prednisone courte, vérapamil sous ECG (SKG 2026) | +−−+ |
| GT10-094 | A | G4 | grossesse | carboxymaltose ferrique IV après échec du fer oral | B |
| GT10-095 | A | G2 | adénite abcédée/phlegmon | échographie Doppler de l'adénophlegmon de l'enfant (Kispi 2021, SPILF 2024) | A |
| GT10-096 | A | G9 | cholestase intrahépatique gravidique | forme sévère ≥ 100 µmol/l : naissance à 35-36 SA (RCOG 2022, LUKS, KSW) | A |
| GT10-097 | A | G13 | Homicide/intervention de tiers | lividités incompatibles avec la position : corps déplacé (HVS 2017) | D |
| GT10-098 | A | G16 | BPCO/IC sévère | suppléments oraux et réadaptation (ESPEN 2023, RMS 2023, Cochrane) | C |
| GT10-099 | K′ | G6 | fièvre méditerranéenne familiale | colchicine insuffisante (EULAR/PReS 2024) | −++− |
| GT10-100 | A | G9 | IRC | prurit urémique : difélikéfaline (AIPS Kapruvia, Lanot 2024) | B |

## Contrôles
- `verifier_items` : 0 occurrence.
- `controles_v5.py` : vignettes ≥ 40 mots (min 70) ; rapport clé/plus long distracteur ≤ 1,00 ; clé strictement la plus longue 0/16 ; lettres A3 B3 C3 D4 E3, séquence CEDAEBCDEDBAADCB (ni cycle ni BDACE) ; K′ 1 à 3 justes, chaque position juste 2/4 ; pourquoi_pas complet ; aucune incise autojustificative ni absolu repéré ; 20 cibles conformes à `couverture_G.json`.
- `anti_clone.py` : rc 0 — BLOQUANT 0, A_RELIRE 3, OK 17 (voir ci-dessous).
- Autoaudit : relecture de chaque clé contre la citation exacte en `src/` ; posologies complètes pour tout traitement clé (zolédronate sans objet ; prednisone 12,5-25 puis 10 mg/j en 4-8 sem puis −1 mg/4 sem ; furosémide 40-80 mg IV ; adrénaline 0,3 mg × 2 ; vérapamil 240-720 mg ; O2 10-12 l/min ; nimodipine 60 mg toutes les 4 h selon l'information suisse).

## Problèmes et corrections
- 1re passe anti-clone : 10 BLOQUANT (083, 084, 085, 086, 089, 090, 091, 093, 096, 097) et 2 A_RELIRE (088, 094) — banque saturée (~4 items par cible). 11 items réécrits sur d'autres cibles ou nœuds (détail dans `V5_rapport.json`).
- 2e passe : 097 (annonce 117) BLOQUANT ~GT9-075 → nœud déplacé vers l'interprétation des lividités ; 096 (début de dialyse) A_RELIRE ~FT8-017, clone conceptuel → remplacé par CIG sévère.
- Citations reformulées ou inexactes du 1er jet remplacées par des extraits textuels ; chiffre non sourcé supprimé ; voisin de menu long hors liste corrigé (sans objet ensuite).

## A_RELIRE restants (justification)
- 094 ~ FT9-052 (0,472) : même décision (fer IV pendant la grossesse), motif différent (réponse insuffisante contre intolérance). **Le plus proche du seuil : à trancher.**
- 096 ~ GT9-042 (0,438) : clé distincte (forme sévère).
- 097 ~ GT9-089 (0,44) : clé distincte (0,09).

## Signalements cliniques
- **Incohérence possible avec la banque** : GT9-042 (CIG à 48 µmol/l) a pour clé « acide ursodésoxycholique + déclenchement dès 37+0 SA » ; le RCOG 2022 propose 38-39 SA pour la forme modérée et déconseille l'AUDC pour améliorer le pronostic périnatal (grade A). Non modifié.
- Nimodipine : l'information professionnelle suisse prévoit la voie orale après 5-14 jours de perfusion, l'AHA 2023 une voie entérale précoce ; l'affirmation 089c reste vraie dans les deux cas.

## Questions au propriétaire
1. GT10-094 : garder (A_RELIRE 0,472) ou remplacer ?
2. GT9-042 : faire contre-auditer la clé au regard du RCOG 2022 ?
3. Vague sans menu long (0/20) : acceptable ?

## Doutes
Sources non suisses (ATA, ESC, ESE, Teede, EULAR/ACR, AHA, EAACI, RCOG, KDIGO non retenu, SPILF, AP-HM, EMA, Cochrane, ESPEN, JLE) faute de recommandation suisse ouverte ; AHA 2023 lue via sa synthèse officielle ; remboursement LS de Kapruvia non vérifié ; mise à jour EULAR de la FMF : relue (2024, voir corrections). Pour la FMF, un document de la Société suisse de rhumatologie sur la colchicine (rheuma-net.ch, 09/2025) a été signalé par la recherche mais n'est pas ouvrable (404) : non utilisé.

## Périmètre
Écrits : `G/tour10/vague05_qcm.json` et ce dossier. Avant la vague, `V5_avant/` et `V5_avant.sha` avaient été créés dans `_outils/essaim/vagues/redacteur_G10/` (prescription du kit). Aucun fichier F, état partagé, JOURNAL ni index touché ; aucun QCM existant modifié ; ni git, ni Drive, ni message.

## Ligne JOURNAL proposée
`2026-12-08 11:47 (Zurich) | G tour10 vague05 | 20 QCM | sha256=d54b75bd5d08b405ce24b7fcdb21e6d9ffccb07015a84c6a3dea1c6d3ad5c288`

## Corrections post contre-audit (2026-12-08 12:09 Zurich)
Rapport source : `../CA_G10V05/CONTRE_AUDIT.md` (sha256 7a7f5ea8…aab0), verdict « VALIDÉ AVEC RÉSERVES ». Sauvegarde avant : `avant_corrections_v05.json` (sha d54b75bd…c288). Aucune clé ni lettre de réponse modifiée (vérifié par comparaison item par item) ; seuls les champs ci-dessous ont changé ; GT9-042, FT9-052 et tout autre item existant non touchés ; pas d'item menu long ajouté.

| id | correction |
|---|---|
| 085 | option E remplacée (l'ancienne exigeait une HGPO, discutable) par « aucune endocrinopathie : immaturité de l'axe » ; pourquoi_pas E, plus_fausse et conduite_suisse alignés |
| 086 | source suisse ajoutée : recommandations DACH 2025 (Buttgereit et al., avec la Société suisse de rhumatologie) ; schéma 15-25 mg/j, 10 mg/j en 4-8 semaines, −1 mg/4 semaines ; pourquoi_pas D corrigé |
| 087 | pourquoi_pas : eczéma de contact (type IV) distingué de l'urticaire de contact aux persulfates ; conduite_suisse précisée |
| 089 | posologie suisse de la nimodipine ajoutée ; question reformulée (règle 24) |
| 090 | **majeur** : option D = furosémide IV 40–80 mg/j en 2 bolus (1–2 × la dose orale), natriurèse à 2 h ; explication alignée ; information professionnelle suisse du furosémide (03/2025) ajoutée ; clé D toujours plus courte que A (86 contre 103) |
| 091 | information professionnelle suisse des auto-injecteurs d'adrénaline (09/2025) pour dose, nombre de dispositifs et seconde dose ; mention « faute de recommandation suisse » retirée |
| 092 | pourquoi_juste : référence au consensus international citée correctement |
| 093 | question reformulée (règle 24) |
| 095 | Kispi-Wiki Zürich 2021 ajouté (échographie obligatoire devant une fluctuation ; amoxicilline-acide clavulanique 50 mg/kg/8 h, max 6 g/j, 7-10 jours, soit 700 mg/8 h ici) ; SPILF 2024 gardée ; mention « faute… » retirée |
| 096 | **majeur** : pourquoi_pas D corrigé (l'AUDC soulage le prurit mais ne réduit ni les complications périnatales ni la mort fœtale, RCOG grade A) ; mention « faute de recommandation suisse » retirée ; directives de Lucerne (v. 06.05.2022, valable jusqu'au 31.12.2026) et de Winterthur (v2.0, 09/2026) ajoutées. Remarque : la directive de Winterthur discute l'induction dès 34+0 pour ≥ 100 µmol/l (et non 35-36 SA) ; la clé reste dans la fourchette suisse 34+0 – 36+6 et la mention est dans l'explication |
| 098 | ESPEN 2023 (patients polymorbides) et Revue Médicale Suisse 2023 ajoutés ; ESPEN 2006 et Cochrane gardés pour la BPCO |
| 099 | **majeur** : source EULAR/PReS 2024 (Ann Rheum Dis 2025) ; b = augmentation au plus une fois par semaine, max 3 mg/j chez l'adulte ; d remplacée par une affirmation fausse sourcée 2024 (passer à l'IL-1 sans augmenter la colchicine) ; c confirmée (variants bialléliques, homozygote M694V) ; « 6 mois » supprimé, remplacé par la définition 2024 de la résistance (≥ 1 crise/mois sur 3 mois ou CRP/SAA élevée malgré la dose maximale tolérée) ; question reformulée. K′ −++− inchangé |
| 100 | **majeur** : dose tirée de l'information professionnelle suisse Kapruvia (05/2024 : 0,5 µg/kg de poids sec, 0,01 ml/kg, bolus IV en fin de séance, 3 fois/semaine) à la place de l'EMA ; Lanot et al. 2024 rétabli dans le texte (mesures générales, WI-NRS ≥ 4, 6 mois de traitement) |
| tous | `caracteristiques` recalculées (déclarées ∩ vérifiées par `controle_75.CHK`) ; `differentiels.noeud` aligné sur l'énumération du schéma ; ~~noms de marque remplacés par les DCI (règle 67)~~ **déclaration inexacte, corrigée en V2 : voir « Corrections V2 » ci-dessous** |

Contrôles rejoués sur le fichier final :
- assembleur `travail/gen_v5.py` (20 identifiants uniques triés), puis `recalc_caracs.py`, puis `normaliser_noeud.py` ; correctifs dans `travail/patch_corrections*.py`.
- `verifier_items` : 0 occurrence.
- `controles_v5.py` : vignettes ≥ 40 mots ; rapport clé/plus long distracteur ≤ 1,00 ; clé strictement la plus longue 0/16 ; lettres A3 B3 C3 D4 E3, séquence CEDAEBCDEDBAADCB (ni cycle ni BDACE) ; K′ −+−−, +−++, +−−+, −++−, chaque position juste 2/4 ; pourquoi_pas complet.
- `controle_75` (rejeu en mémoire, `travail/controle75_rejeu.py`, jsonschema installé dans /tmp/vj) : 0 erreur de règle et de cohérence ; 12 avertissements « ouverture âge-sexe-lieu incomplète » (081, 082, 085, 087, 088, 091-095, 099, 100), inchangés ; erreurs de schéma restantes = structurelles à tout le kit (identifiant GT*, champs `credit`, forme de `rappels`), identiques sur G/tour9/vague03 : non corrigeables sans toucher aux fichiers partagés.
- `anti_clone.py` (`anti_clone_V5_corrige.json`) : rc 0 ; BLOQUANT 0, A_RELIRE 3 (094 ~ FT9-052 0,472 ; 096 ~ GT9-042 0,438 ; 097 ~ GT9-089 0,44), OK 17. Deux dérives passagères (085, 093) corrigées par reformulation.
- Citations : 118 extraits entre « » des sources modifiées recherchés dans `src/` ; les 12 non retrouvés à la lettre sont des artefacts de mise en page (colonnes PDF, tirets) vérifiés à la main dans les mêmes fichiers.

Notes hors périmètre (non modifiés) :
- GT9-042 : clé ni fausse ni périmée mais fragile (directive de Lucerne valable jusqu'au 31.12.2026) ; décision du contre-audit : à contrôler par le propriétaire.
- FT9-052 : la clé n'a pas de dose (défaut critique). Proposition au propriétaire : « Carboxymaltose ferrique IV 1000 mg (max 20 mg/kg) en 15 à 30 minutes, dès le 2e trimestre ».
- Menus longs : 0/20 dans cette vague ; compensation prévue au tour 11 (au moins 4).
- GT10-094 gardé (décision du contre-audit).

## Ligne JOURNAL proposée (corrigée, non écrite)
`2026-12-08 12:09 (Zurich) | G tour10 vague05 | 20 QCM, corrigés après contre-audit | sha256=3df0a88833e1d43af5b032f7aba5ad7bcb1a76bb2c651f3eaf949bcab033c5b5`

## Corrections V2 (contre-audit V2, 2026-12-08 12:17 Zurich)
Rapport source : `../CA_G10V05/CONTRE_AUDIT_V2.md`, verdict « VALIDÉ AVEC RÉSERVES ». Sauvegarde avant : `avant_corrections_v2_v05.json` (sha `3df0a88833e1d43af5b032f7aba5ad7bcb1a76bb2c651f3eaf949bcab033c5b5`). Aucune clé, aucune lettre de réponse, aucun signe K′ ni aucun texte d'option ou d'affirmation modifié (comparaison item par item). Aucun autre item ni fichier touché.

| réserve | correction |
|---|---|
| M1 — 096 | attribution séparée dans `pourquoi_juste`, `conduite_suisse` et le 1er rappel : « Lucerne 2022 : 34+0 à 36+6 ; Winterthur 2026 : discussion dès 34+0, forme sévère 35–36 » ; ponctuation ajustée ; clé A (35-36 semaines) inchangée |
| M2 — 20 items | un 2e `rappel` (objet : terme, survol, fenetre, sources) ajouté à chacun des 20 items, tiré de faits déjà présents dans les sources de l'item (piège, seuil chiffré, option de rechange) ; chaque item a maintenant 2 rappels |
| M3 — 091 | « appel du 144 après chaque injection » remplacé par « après chaque injection, consulter immédiatement un médecin ou se rendre à l'hôpital (information professionnelle suisse) » (`conduite_suisse`) ; le 2e rappel de 091 cite aussi « Den Notarzt zu rufen » de l'AIPS ; le numéro 144 n'y figure pas, il n'est donc plus cité |
| M4 — rapport | la ligne « tous » de la section V1 affirmait à tort que les noms de marque avaient été remplacés par les DCI. Situation exacte : **aucun nom de marque dans les options, les affirmations, les vignettes ni les questions**. Les noms restants sont dans les sources, les rappels et `conduite_suisse` : Nimotop (089 : 4 dans les sources + 2 dans les rappels = 6), Kapruvia (100 : 4 sources + 2 rappels + 1 `conduite_suisse` = 7), Ursofalk (096 : 1 dans les sources, apparu avec la citation de Winterthur). Aucun n'a été retiré ; ce sont des titres ou extraits de documents cités. `controle_75` règle 67 ne les relève pas (sa liste ne contient ni Kapruvia ni Nimotop). Non modifié dans les items |
| nœud 096/097 | **non rétabli** : l'énumération du schéma pour `differentiels.noeud` est fermée (diagnostic, examen, traitement, urgence, mecanisme, prevention, pronostic, ethique_droit, iatrogenie, abstention) ; les libellés précis « terme de la naissance selon la sévérité » et « interprétation des lividités » n'y figurent pas. 096 reste « traitement », 097 « examen » |

Contrôles rejoués sur le fichier final :
- `verifier_items` : 0 occurrence.
- `controles_v5.py` : lettres A3 B3 C3 D4 E3, séquence CEDAEBCDEDBAADCB ; K′ −+−−, +−++, +−−+, −++−, chaque position juste 2/4 ; clé strictement la plus longue 0/16 ; rapport clé/plus long distracteur ≤ 1,00.
- `controle_75` (rejeu en mémoire, jsonschema dans /tmp/vj) : **40 erreurs de schéma** (20 « id ne correspond pas au motif GT* » + 20 « credit/credit_url inattendus »), contre 60 après V1 : les 20 erreurs « rappels trop court » ont disparu. 0 erreur de règle universelle, 0 caractéristique déclarée non vérifiée. 12 avertissements « ouverture âge-sexe-lieu incomplète », inchangés. Les 40 restantes sont structurelles au kit (identifiants GT*, champs `credit`).
- `anti_clone.py` (`anti_clone_V5_corrige_v2.json`) : rc 0 ; BLOQUANT 0, A_RELIRE 3 (094 ~ FT9-052 0,472 ; 096 ~ GT9-042 0,438 ; 097 ~ GT9-089 0,44), OK 17 : inchangé.
- Scripts : `travail/rappels_v2.py` (retouches appliquées directement au fichier de la vague ; le générateur `gen_v5.py` n'est pas à jour pour ces retouches ni pour les caractéristiques et nœuds recalculés).

Hors périmètre, inchangés : GT9-042, FT9-052 ; menus longs 0/20 (compensation au tour 11, ≥ 4).

## Ligne JOURNAL proposée (V2, non écrite)
`2026-12-08 12:17 (Zurich) | G tour10 vague05 | 20 QCM, corrections V2 après contre-audit V2 | sha256=02f46e30552571469b8132851aefb094ff72b3fb1a5a5b9324c340f89ed984b0`
