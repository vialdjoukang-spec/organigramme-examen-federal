# Contre-audit indépendant V2 — F tour 15, vague 05 (FT15-081 à 100), après corrections

Contre-auditeur : sous-agent indépendant de Leona, lecture seule · 2026-12-08, 12:01 (heure de Zurich)
Version auditée : `F/tour15/vague05_qcm.json`, sha256 `eee5c5ff7c410e2eb523c01114aa6a88ca0159c3e6eb1d8e08e4ecc4f9f98800`
Version précédente (V1) : sha256 `062e8faa…36f3` = `avant_corrections_v05.json` → identique à la version que j'ai auditée en V1.
Rapport rédacteur : `R1_F15V05/RAPPORT.md`, sha256 `145d2df80660afb571b96eadf62586874af6678754bb195a947f8c10462f91b8` = `.sha256` → conforme.
Contre-audit V1 : `CA_F15V05/CONTRE_AUDIT.md`, sha256 `f7f1cf83…da7e`.
Rejeux effectués sur une copie dans `/tmp`. Aucun fichier du kit n'a été modifié.

## VERDICT GLOBAL : VALIDÉ AVEC RÉSERVES

Les 2 écarts critiques (091, 095) et les 4 écarts majeurs (082, 093, 097, 098) sont corrigés. Aucune clé ni lettre n'a changé. Les contrôles mécaniques sont verts (0 erreur). Il reste 3 réserves mineures, non bloquantes (section 4). Elles ne justifient pas un nouveau cycle de correction avant le verdict du hub.

## 1. Diff avec la version auditée

| Contrôle | Résultat |
|---|---|
| sha256 de la vague corrigée | `eee5c5ff…9800` = attendu → **OUI** |
| Clés (`correct`), lettres d'options, signes K′, menus longs | **identiques** sur les 20 items |
| Texte de l'option-clé | modifié sur 091 (retrait du diurétique) et 097 (ajout des doses) : retouches demandées, lettre inchangée (E, A) |
| Items modifiés dans le contenu | 081, 082, 083, 084, 085, 086, 088, 089, 090, 091, 092, 093, 095, 096, 097, 098 (16 items) |
| Items modifiés seulement dans `caracteristiques` | 087, 094, 099, 100 |
| Modifications non déclarées | aucune |
| Diff avec l'archive d'origine du kit | seul `F/tour15/vague05_qcm.json` modifié ; vagues 01–04 et tours publiés intacts ; rien de supprimé |

## 2. Corrections critiques et majeures

| Écart V1 | Constat V2 | Verdict |
|---|---|---|
| **C1 · 091** diurétique sans dose dans la clé | Option E = « Interrompre ou changer le dasatinib et prescrire la prednisolone 10–20 mg/j » ; le diurétique est retiré de la clé ; il ne reste mentionné que dans `pourquoi_juste` et `conduite_suisse`, comme « sans molécule ni posologie ». Phrase non sourcée supprimée. | **Corrigé** |
| **C2 · 095** nilotinib 300 mg 2×/j en 2e ligne | « nilotinib 400 mg 2×/j en cas de résistance à l'imatinib selon l'AIPS Tasigna ». Vérifié : ODDB (reprise de l'AIPS) : « Resistenz oder Intoleranz unter Vorbehandlung mit Imatinib … Die empfohlene Dosis von Tasigna beträgt 400 mg zweimal täglich ». Dasatinib 100 mg/j cité d'après Onkopedia (DASISION) : exact. | **Corrigé** |
| **M1 · 098** LDL « contrôlé » | LDL-C 1,3 mmol/l ; `pourquoi_juste` : risque très élevé (DFGe 45–59 + microalbuminurie = atteinte d'organe sévère), cible < 1,4 mmol/l atteinte ; extrait UZH § 3.1.2 ajouté et retrouvé mot pour mot. `pourquoi_pas` A attribue la non-recommandation à la guideline UZH. | **Corrigé** |
| **M2 · 082** citation détournée | Citation du schéma dégressif retirée ; 2 extraits AIPS Vancocin ajoutés : « 125 mg alle 6 Stunden für die Dauer von 10 Tagen » et « mehrfachen Rezidiven … 125 mg viermal täglich über 10 Tage ». Vérifiés sur swissmedicinfo-pro et arzneimittelinfo.ch (n° 47074, Stand 03/2026) via l'extrait du moteur de recherche ; le site AIPS lui-même répond en JavaScript. | **Corrigé** |
| **M3 · 093** pilule œstroprogestative + cancer du sein | Remplacée par « tamoxifène (hormonothérapie adjuvante d'un cancer du sein) » ; phrase redondante supprimée ; Wells : « cancer en cours de traitement ». Clé (répéter l'écho-doppler à 5–7 j) inchangée. | **Corrigé** |
| **M4 · 097** doses absentes de la clé | Option A = « Vancomycine 500 mg 4×/j par voie orale et rectale, métronidazole 500 mg IV/8 h, avis chirurgical » ; distracteurs B–E à 88–100 car. (clé 96) ; citation SMW 2026 complétée avec « metronidazole 500 mg every 8 hours ». Conforme au texte source (oral 500 mg 4×/j, rectal 500 mg/6 h, métronidazole IV 500 mg/8 h). | **Corrigé** |

## 3. Corrections mineures (V1 n° 1 à 10)

1. `caracteristiques` : 7 listes distinctes ; chaque numéro déclaré est vérifié par `controle_75` → **fait**. Réserve de méthode au § 5.
2. 088 : « aspirine » → « acide acétylsalicylique » (3 endroits) ; règle n° 67 respectée → **fait**.
3. 092 : rapport des chaînes légères libres 1,2 ajouté → **fait**.
4. 090/099 : fuite supprimée (vignette 090, distracteur C remplacé) ; chapitres Onkopedia 6.1.1.1 et 6.1.1.2 vérifiés (éligibles / non éligibles à l'autogreffe) → **fait**.
5. 083 : « ciprofloxacine de 7 jours pour une cystite » → **fait**.
6. Unités : 081 240 mg/mmol (2,1 g/g × 113,1 = 237,6) ; 084 880 mg/mmol (7,8 × 113,1 = 882) → **fait, conversions justes**.
7. Distracteurs auto-désignants : 082-B, 082-D, 085-D, 093-C, 093-E reformulés. **096-D** : « compte tenu du taux d'IgM » → « à visée préventive », qui reste auto-désignant (voir § 4).
8. 086 : 2 extraits ajoutés, contigus dans le manuel TB 2021 (« … sensibilité moindre pour » + « les épanchements pleuraux et péricardiques … ») → **fait**.
9. 089 : « cyanose visible » ; le `pourquoi_pas` précise que la SaO2 ne change pas → **fait**.
10. 084 : mention « de mémoire » ajoutée ; `pourquoi_pas` cirrhose reformulé → **fait** (formulation à alléger, § 4).

## 4. Écarts restants (mineurs, non bloquants) et corrections proposées (non appliquées)

1. **FT15-096, option D** : « Rituximab en monothérapie d'emblée, à visée préventive » signale encore le distracteur. Proposition : « Rituximab en monothérapie d'emblée, quel que soit le taux d'IgM » (ou « Rituximab en monothérapie d'emblée, avec surveillance mensuelle de l'IgM »).
2. **FT15-097, option C** : « … et réévaluer à 48 heures » est un ajout de temporisation dans un tableau fulminant (choc, iléus). Il ne rend pas l'option défendable, mais il alourdit un distracteur déjà absurde. Proposition : « Maintenir le traitement actuel en ajoutant du lopéramide 2 mg 3×/j », et compenser la longueur des autres distracteurs.
3. **FT15-084, `conduite_suisse`** : « (pratique courante, indiquée de mémoire : non étayée par une source du corpus) » est une note de processus visible dans la correction. Proposition : « tout syndrome néphrotique de l'adulte justifie un avis néphrologique ».

## 5. Contrôles mécaniques rejoués (copie /tmp)

| Contrôle | Résultat |
|---|---|
| Assembleur (sans `--write`) | 0 erreur ; lettres A3 B3 C3 D3 E2 ; clé strictement la plus longue 3/14 (082, 092, 095) ; K′ positions vraies 2/2/2/2 |
| `verifier_items` | 0 occurrence |
| `controle_75` complet (cohérence, règles universelles, caractéristiques déclarées) | **0 erreur** (83 avant) ; schéma : `jsonschema` absent, validation minimale seulement |
| Ratios clé/plus long distracteur | max 1,095 (092) ≤ 1,15 |
| Anti-clone | 0 BLOQUANT, 6 RELIRE (082 0,478 · 097 0,472 · 087 0,464 · 092 0,461 · 098 0,420 · 088 0,401), 14 OK : identique au rapport rédacteur. 082 est à 0,002 du seuil bloquant 0,48 : à surveiller, pas de clone (clé différente de FT7-050) |
| Citations | 61 citations : 59 exactes au caractère près ; 2 (082, 097) exactes après recollement d'une coupure de mot en fin de ligne |
| Ids | 20, uniques, 0 collision avec la banque canonique (6 400) ni avec les vagues |

**Normalisation de l'assembleur (recollement des mots coupés) : légitime, avec une réserve de portée.**
- Les 2 citations concernées sont coupées par un trait d'union de césure U+2010 en fin de ligne : « po‐\n tential » (082) et « metronida‐\n zole » (097). Le recollement restitue le mot réel ; le contenu cité est inchangé.
- Réserve : la règle `U+2010` suivi d'espaces quelconques touche aussi des tirets **séparateurs** sur la même ligne (81 cas dans les sources, p. ex. « HUG ‐ 2023 » dans `hug_tvp_2023.txt`, en-têtes de tableaux du SMW). Elle pourrait donc valider une citation qui aurait omis un tiret séparateur. Aucune citation de cette vague n'est dans ce cas.
- Proposition (outil, hors vague) : limiter le recollement à `U+2010[ \t]*\n\s*` (fin de ligne seulement).

## 6. Règle n° 2 (âge-sexe-lieu) : 18 avertissements sur 20

- Cause unique : le contrôle cherche dans la vignette un mot de **lieu de soins** (cabinet, urgences, hôpital, service…). Les vignettes nomment une ville (Neuchâtel, Berne, Bienne…) ou rien. Âge et sexe sont présents dans les 18.
- Le champ `setting` de chaque item indique cabinet ou hôpital, mais ce n'est qu'une métadonnée : la vignette, elle, ne nomme pas le lieu de soins.
- La n° 2 n'est **pas** une règle universelle de `controle_75` (liste : 7, 11, 12, 23, 24, 50, 51, 52, 64, 67, 69) : c'est un avertissement. Elle n'est plus déclarée dans `caracteristiques`.
- Précédent dans la banque : la règle n° 2 n'est pas remplie pour 10 % des items F publiés (144/1 400), 19 % G, 55 % S, 27 % O.
- **Décision : non bloquant.** Une ville suisse situe l'item autant qu'un lieu de soins. Si le hub veut l'uniformité, ajouter le lieu au fil de l'eau dans les vagues suivantes (« consulte son médecin de famille à Neuchâtel », « est hospitalisée à Lausanne »), sans rouvrir cette vague.

## 7. Points hors vague (inchangés, pour le hub)
- FT9-057 (publié) : clé de suivi tous les 2 à 3 ans contre Onkopedia 2023 (annuel ou aucun contrôle régulier). À faire vérifier.
- Concentration thématique : 9 items sur 20 en hématologie ; plafond proposé au tour 16 : ≤ 3 par famille de thème, ≤ 5 par discipline.

## 8. Signature
Contre-auditeur indépendant (lecture seule), 2026-12-08 12:01 (Zurich).
Vague : `eee5c5ff7c410e2eb523c01114aa6a88ca0159c3e6eb1d8e08e4ecc4f9f98800` · Rapport rédacteur : `145d2df80660afb571b96eadf62586874af6678754bb195a947f8c10462f91b8`
Verdict : **VALIDÉ AVEC RÉSERVES** (3 mineures : 096-D, 097-C, 084 note « de mémoire »). Le verdict `V5_OK`/`V5_KO` reste à écrire par le hub.
