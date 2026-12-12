# Contre-audit V2 (relecture des corrections) — G tour 10 vague 05 (GT10-081 à GT10-100)

Date : 2026-12-08 12:14 (Europe/Zurich). Contre-auditeur : exécutant indépendant en lecture seule (Leona). Rejeux sur une copie hors kit (`/tmp/ca2/kit`). Seul écrit dans le kit : ce fichier et son `.sha256`. Premier contre-audit : `CONTRE_AUDIT.md` (sha256 `7a7f5ea8…aab0`), inchangé.

## Verdict : VALIDÉ AVEC RÉSERVES
Les 4 écarts majeurs (090, 096, 099, 100) sont corrigés. Aucune clé, aucune lettre de réponse ni aucun signe K′ n'a changé. Il reste 4 réserves mineures (M1 à M4) et 1 réserve de composition (menu long). Aucune n'est bloquante : ce sont des retouches de texte, sans changement de clé.

## 1. Empreintes et intégrité
| Contrôle | Résultat |
|---|---|
| sha256 de `G/tour10/vague05_qcm.json` | `3df0a88833e1d43af5b032f7aba5ad7bcb1a76bb2c651f3eaf949bcab033c5b5` = attendu, VÉRIFIÉ |
| `avant_corrections_v05.json` | `d54b75bd…c288` = version auditée en V1 : la base du diff est bonne |
| `RAPPORT.md` re-signé | `0e4ababc…e13a` = fichier `.sha256`, conforme |
| sha des 20 items dans `V5_rapport.json` | 20/20 identiques au fichier corrigé |
| Ids GT10-081 à 100 | uniques dans la banque et dans les autres vagues |
| Diff contre l'archive de reprise | Aucun QCM existant modifié. `F/tour15/vague05_qcm.json` relève de l'autre rédacteur. `_etat_des_lieux/JOURNAL.md` (12:03) ne contient qu'une ligne F tour 15, antérieure au fichier G (12:08) |

## 2. Diff avant / après
- **Clés** : les 16 lettres de type A et les 4 motifs K′ sont identiques (`correct` et `correction.reponse`). Le texte de l'option clé ne change qu'en **090** (option D, complétée par le schéma « mg/j en 2 bolus »), correction majeure déclarée. Lettres : A3 B3 C3 D4 E3, suite CEDAEBCDEDBAADCB inchangée. Clé jamais strictement la plus longue (0/16) ; ratio clé/plus long distracteur ≤ 1,000.
- **Champs modifiés, par item** (nombre de champs) : 081 : 2 · 082 : 2 · 083 : 2 · 084 : 2 · 085 : 6 · 086 : 9 · 087 : 4 · 088 : 2 · 089 : 4 · 090 : 8 · 091 : 8 · 092 : 5 · 094 : 1 · 095 : 7 · 096 : 8 · 097 : 2 · 098 : 7 · 099 : 18 · 100 : 6.
- **Modifications transversales, toutes déclarées** :
  - `caracteristiques` recalculées sur les 20 items : 110 caractéristiques retirées, toutes non vérifiées par `controle_75.CHK`, aucune caractéristique vérifiée retirée, aucune ajoutée. Correct.
  - `differentiels.noeud` aligné sur l'énumération du schéma pour 18 items (094 et 100 valaient déjà « traitement »). Les valeurs sont plausibles. 096 passe de « terme de la naissance selon la sévérité » à « traitement » et 097 de « interprétation des lividités » à « examen » : perte de précision, sans effet sur le fond.
- **Options modifiées** : 085 E (nouvelle proposition fausse) ; 090 D (clé, schéma) ; 099 b, c et d (reformulation et nouvelle affirmation fausse).
- **Questions modifiées** : 089, 093, 099 (règle 24, « amorce vague ») : les 3 passent maintenant le contrôle ; elles restent génériques (« Quelles affirmations sur… »), acceptables.
- **Déclaration inexacte du rédacteur** : « noms de marque remplacés par les DCI (règle 67) ». Aucun nom de marque n'a été retiré. Décompte avant → après : Nimotop (089) 6 → 6, Kapruvia (100) 6 → 7, Ursofalk (096) 0 → 1. Les occurrences sont dans les sources, les rappels et `conduite_suisse`, jamais dans la vignette ni les options. Le contrôle `controle_75` règle 67 ne relève rien sur la vague (sa liste ne contient ni Kapruvia ni Nimotop). Écart de rapport, sans effet sur le fond : à corriger dans le rapport, pas dans les items.

## 3. Vérification des correctifs
**Majeurs (V1)**
- **090 — corrigé.** Option D : « Furosémide IV 40–80 mg/j en 2 bolus (1–2× la dose orale quotidienne), natriurèse à 2 h » (86 caractères, plus courte que A). AIPS du furosémide injectable (03/2025), citée mot pour mot : dose initiale 20–40 mg, +20 mg toutes les 2 h, « 1–2x täglich », maximum IV 1 500 mg/j, perfusion continue préférée aux bolus répétés. Conforme.
- **096 — corrigé, avec une imprécision restante (M1).** PP D dit maintenant : l'AUDC « peut atténuer le prurit, mais ne réduit pas les complications périnatales (RCOG 2022, grade A) ni la mort fœtale ». Les directives suisses de Lucerne (v. 06.05.2022) et de Winterthur (v2.0, 09/2026) sont ajoutées ; citations vérifiées dans `src/`. Fenêtre de la clé : voir §4.
- **099 — corrigé.** Source EULAR/PReS 2024 (Ann Rheum Dis 2025). L'affirmation b est conforme à R3 (« au plus une fois par semaine », 3 mg/j maximum chez l'adulte). Nouvelle affirmation d : « Sous colchicine à 1 mg/j chez un patient observant, on passe d'emblée à un inhibiteur de l'IL-1 sans augmenter d'abord la colchicine » : **fausse**, conforme à R3 puis R4 (« additional treatments » seulement si réponse insuffisante à la dose maximale tolérée). Affirmation c : la citation « colchicine should be continued if the diagnosis has been confirmed with the detection of biallelic pathogenic and/or likely pathogenic variants » est retrouvée mot pour mot dans `src/fmf_eular_pres_2024.txt`. « 6 mois » supprimé ; la définition 2024 de la résistance (≥ 1 crise/mois sur 3 mois ou CRP/SAA élevée) est reprise, ainsi que l'analyse d'urines annuelle.
- **100 — corrigé.** Dose tirée de l'AIPS Kapruvia (05/2024) : 0,5 µg/kg de poids sec, 0,01 ml/kg, bolus IV en fin de séance, 3 fois par semaine ; calcul 70 kg → 35 µg = 0,7 ml exact. Lanot et al. 2024 rétabli.

**Mineurs (V1)**
- 085 : option E remplacée par « Aucune endocrinopathie : simple immaturité de l'axe… », fausse et plausible (hyperandrogénie clinique et biologique). Résolu ; le gabarit « seule option affirmative » disparaît.
- 086 : DACH 2025 (avec la SGR) ajouté, citations vérifiées ; dose initiale 15–25 mg, 10 mg/j en 4–8 semaines, puis ~1 mg/4 semaines. Résolu.
- 087 : PP D distingue l'eczéma de contact (type IV) de l'urticaire de contact aux persulfates ; « gants nitrile » retiré. Résolu.
- 089 : posologie suisse de la nimodipine ajoutée dans `pourquoi_juste` (60 mg/4 h, perfusion 5–14 j, ~7 j), conforme à l'information suisse. Résolu.
- 091 : AIPS suisse des auto-injecteurs (09/2025) ajoutée : 0,3 mg IM, deux dispositifs, seconde dose 5–15 min. Résolu, sauf M3.
- 092 : « consensus international (Giustina et al., Pituitary 2024) ». Résolu.
- 095 : Kispi-Wiki Zürich 2021 ajouté (échographie obligatoire devant une fluctuation ; amoxicilline-acide clavulanique IV 50 mg/kg/8 h d'amoxicilline, max 6 g/j ; 14 kg → 700 mg/8 h = 2 100 mg/j, exact). Le champ n'est plus étiqueté « faute de recommandation suisse ». Résolu.
- 098 : ESPEN 2023 (patients polymorbides) et RMS 2023 ajoutés ; ESPEN 2006 et Cochrane gardés pour la BPCO. Résolu pour l'essentiel.

**Citations** : 43 nouvelles citations entre « » ; les 43 sont retrouvées mot pour mot dans `src/` (AIPS furosémide, AIPS auto-injecteurs, AIPS Kapruvia, Kispi, Lucerne, Winterthur, DACH 2025, ESPEN 2023, RMS 2023, EULAR/PReS 2024).

## 4. Fenêtre d'âge gestationnel de GT10-096 (≥ 100 µmol/l)
| Source | Terme indiqué |
|---|---|
| Clé A | « Naissance planifiée à 35-36 semaines » |
| RCOG 2022 | 35–36 semaines (grade A) |
| Lucerne 2022 | « ggf. Einleitung bereits zwischen 34+0 - 36+6 SSW » |
| Winterthur 2026 | « individuell ab 34+0 SSW » ; section planification : « Bei schwerer ICP: Entbindung 35.-36. SSW empfohlen und zu diskutieren » |

Conclusion : la clé 35-36 semaines est dans la fourchette suisse 34+0–36+6 et coïncide avec le « 35.-36. SSW » de Winterthur. Elle reste la seule option défendable (patiente à 34+2). Mais le texte attribue « 34+0 à 36+6 » aux deux directives (voir M1).

## 5. Contrôles mécaniques rejoués (copie `/tmp`)
| Contrôle | Résultat |
|---|---|
| `verifier_items` | 0 occurrence |
| `anti_clone.py` | rc 0 ; BLOQUANT 0, A_RELIRE 3 (094 ~ FT9-052 0,472 ; 096 ~ GT9-042 0,438 ; 097 ~ GT9-089 0,44), OK 17 : identique au fichier `anti_clone_V5_corrige.json` du rédacteur |
| `controle_75` (rejeu en mémoire) | Avant corrections : 197 erreurs. Après : **60 erreurs de schéma** = 20 « id ne correspond pas au motif » + 20 « credit/credit_url inattendus » + 20 « rappels trop court (minItems 2) ». 0 erreur de règle universelle, 0 caractéristique déclarée non vérifiée, 0 erreur de nœud. 12 avertissements « ouverture âge-sexe-lieu incomplète », inchangés |

**Les erreurs de schéma restantes sont-elles communes à tout le kit ?**
| Vague | id | credit | rappels | autres |
|---|---|---|---|---|
| G10 V05 corrigée | 20 | 20 | 20 (1 rappel/item, minItems 2) | — |
| G10 V04 | 20 | 20 | 20 (1 rappel/item) | nœud 19 |
| G10 V03 | 20 | 20 | 10 | nœud 7 |
| G10 V02 | 20 | 20 | 0 | — |
| G9 V03 (comparaison demandée) | 20 | 20 | 40 (2 rappels/item, mais sous forme de listes, pas d'objets) | caractéristiques déclarées non vérifiées 60 ; règle 67 : 3 |
| G8 (publié, 100 items) | 100 | 23 | 50 (50 items à 1 rappel) | nœud 50 ; setting 15 |

- **id (motif GT*)** et **credit/credit_url** : communs à toutes les vagues G, y compris G8 publié. Structurels, non corrigeables dans la vague.
- **rappels** : **pas identique** à G9 V03, contrairement à ce qu'écrit le rédacteur. En G9 V03, les rappels sont des listes au lieu d'objets ; en G10 V05, ce sont des objets mais il n'y en a qu'un par item (le schéma en exige 2). Ce défaut est propre au tour 10 (V04 et V05) ; G10 V02 est conforme. Il est corrigeable dans la vague, sans toucher aux fichiers partagés, en ajoutant un second rappel.
- **Bloquant ?** Non. Le schéma est en retard sur la nomenclature GT* et sur les champs `credit`, présents dans des tours publiés. Le rappel unique est un défaut de forme, déjà présent dans la moitié de G8 publié.

## 6. Écarts restants et correctifs proposés (non appliqués)
**Bloquant : aucun. Majeur : aucun.**

- **M1 — GT10-096, attribution inexacte (mineur).** `pourquoi_juste`, `conduite_suisse` et `rappels` attribuent « naissance entre 34+0 et 36+6 semaines » aux deux directives suisses. Lucerne le dit ; Winterthur dit « individuell ab 34+0 » et, pour la forme sévère, « Entbindung 35.-36. SSW empfohlen ». Correctif : « Lucerne 2022 : 34+0 à 36+6 ; Winterthur 2026 : discussion individuelle dès 34+0, forme sévère 35-36 semaines ». La clé ne change pas.
- **M2 — rappels uniques (mineur, forme).** Les 20 items n'ont qu'un rappel ; le schéma en exige 2. Correctif : ajouter un second rappel par item (par exemple un piège ou un seuil chiffré déjà présent dans la correction), sans modifier les clés. Même défaut en G10 V04.
- **M3 — GT10-091, « appel du 144 après chaque injection » (mineur).** Absent de l'AIPS des auto-injecteurs, qui dit seulement « consulter immédiatement un médecin ou se rendre à l'hôpital ». Correctif : remplacer par « consulter immédiatement un médecin ou se rendre à l'hôpital après l'injection », ou sourcer le 144.
- **M4 — rapport du rédacteur, déclaration « noms de marque remplacés par les DCI » (mineur, rapport seulement).** Fausse : voir §2. Corriger la ligne du rapport. Les noms de marque restants sont dans les sources et les rappels, pas dans les options.
- **M5 — composition : 0 menu long sur 20 (réserve déjà notée en V1).** Cible du kit : 2 par vague. À compenser au tour 11 (≥ 4 sur ses deux premières vagues).

Hors périmètre, inchangés : GT9-042 (clé fragile, directive de Lucerne valable jusqu'au 31.12.2026) et FT9-052 (clé sans dose, critique) attendent la décision du propriétaire.

## 7. Limites
Sources locales relues par recoupement de citations (43 nouvelles citations toutes retrouvées) ; AIPS lues dans les copies de `src/`. Aucune écriture dans les QCM ni le kit ; aucun git, push, Drive ni message. Le verdict signé `V5_OK`/`V5_KO` revient au hub.
