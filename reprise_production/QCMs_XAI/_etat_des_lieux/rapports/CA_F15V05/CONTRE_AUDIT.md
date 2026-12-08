# Contre-audit indépendant — F tour 15, vague 05 (FT15-081 à FT15-100)

Contre-auditeur : sous-agent indépendant de Leona, lecture seule · Date : 2026-12-08, 11:52 (heure de Zurich)
Périmètre audité : `F/tour15/vague05_qcm.json` · Rapport rédacteur : `rapports/R1_F15V05/RAPPORT.md`
Méthode : skills `contre-audit-integrite-agent`, `conseil-pentagone` (relecture de fond), `strong-self-audit-every-20qcms`, `regles-production-qcm-efmh`, protocole deux rédacteurs. Rejeu sur une copie en `/tmp` : aucun fichier du kit n'a été modifié.

## VERDICT GLOBAL : BLOQUANT

Aucune clé n'est fausse et l'intégrité mécanique est conforme. Le blocage tient à **2 écarts CRITIQUES de dose** (091, 095) et **4 écarts MAJEURS** (082, 093, 097, 098). Tous se corrigent par retouche de texte, sans changer ni la clé ni la lettre. Après correction : relancer le contre-audit sur ces 6 items et rejouer les contrôles mécaniques (ratios de longueur, autodésignation).
Items : 14 VALIDÉ ou VALIDÉ AVEC RÉSERVES mineures · 4 VALIDÉ AVEC RÉSERVES majeures · 2 BLOQUANT.

## 1. Intégrité (rejouée, sans confiance)

| Contrôle | Résultat |
|---|---|
| sha256 du fichier de vague | `062e8faa…36f3` = attendu → **OUI** |
| sha256 de `RAPPORT.md` | `3e920dde…63fb23` = fichier `.sha256` → conforme |
| Diff avec l'archive d'origine | seul `F/tour15/vague05_qcm.json` modifié (`[]` d'origine, sha `4f53cda1…`, identique à `avant_vague05.txt`). Vagues 01–04 et tours publiés intacts. Nouveaux fichiers : dossier R1 (déclaré), cache anti-clone (déclaré), dossier R2/G10 (autre rédacteur, hors périmètre) |
| 20 ids, uniques | oui (FT15-081 à 100) ; 0 collision avec la banque canonique (6 400) ni avec les 660 ids de toutes les vagues |
| `verifier_items` | 0 occurrence (confirmé) |
| Anti-clone rejoué | 0 BLOQUANT, 6 RELIRE (082, 087, 088, 092, 097, 098), 14 OK : **identique au rapport** |
| Lettres A–E (14 items A) | A3 B3 C3 D3 E2 : conforme. Clé strictement la plus longue : 3/14 (092, 095, 097), soit 21 %. Ratio clé/plus long distracteur max 1,127 (097) : conforme |
| K′ (083, 086, 088, 089) | `vrai` cohérent avec `correct` ; positions a–d vraies 2/4 chacune ; jamais ++++ ni −−−− ; nombre de justes 2/3/1/2 |
| Menus longs (084, 094) | réponses et voisins présents dans `longmenu_listes.json` |
| Vignettes | 67 à 95 mots (≥ 40) ; aucun média (aucune image à valider) |
| Citations | **55/55 extraits retrouvés mot pour mot** dans les copies `sources/` du rédacteur. SSI 3010 (érysipèle) recontrôlé sur la page en ligne : conforme. AIPS Vancocin et Tasigna recontrôlés (voir 082 et 095) |
| `controle_75` (rejeu en mémoire) | « 0 erreur » du rapport **exact seulement pour la cohérence**. Le contrôle complet signale la règle universelle n° 67 sur 088 (« aspirine »). De plus, les 20 items portent une liste `caracteristiques` **identique** (19 numéros copiés-collés, y compris 18/19/42/49 inapplicables aux K′ et menus longs) : 83 vérifications de caractéristiques échouent (contre 47 pour 100 items du tour 14) |
| Affirmation du rapport « toutes les clés thérapeutiques ont leur dose complète (082, 091, 097, 100) » | **inexacte** pour 091 (diurétique sans dose) et incomplète pour 097 (voir ci-dessous) |

Limite : les copies `sources/` sont celles du rédacteur ; seules SSI 3010, AIPS Vancocin et AIPS Tasigna ont été recontrôlées à la source en ligne.

## 2. Écarts, avec correction chirurgicale proposée (non appliquée)

### CRITIQUES (bloquants)

**C1 · FT15-091 — dose manquante dans la clé.**
L'option E nomme « diurétique » sans molécule ni posologie. Onkopedia CML (nov. 2025) ne donne que « niedrigdosierte diuretische Therapie » : on ne peut ni citer une dose, ni en inventer une.
Correction :
- Option E : « Interrompre ou changer le dasatinib et prescrire la prednisolone 10–20 mg/j » (76 caractères, entre 74 et 85 : le ratio reste ≤ 1,15 et la clé ne devient pas la plus longue). Aligner `correction.reponse`.
- `pourquoi_juste` et `conduite_suisse` : retirer le diurétique de la conduite retenue, ou l'écrire « Onkopedia évoque aussi un diurétique à faible dose, sans molécule ni posologie ».
- Supprimer l'affirmation non sourcée « un épanchement sous dasatinib impose un changement de TKI plutôt qu'une simple réduction de dose ». La source cite l'interruption ou le changement, et par ailleurs une réduction de dose possible.

**C2 · FT15-095 — dose erronée dans la correction.**
`pourquoi_juste` écrit « nilotinib 300 mg 2×/j » comme 2e génération après échec de l'imatinib. 300 mg 2×/j est la dose de **première ligne**. Après résistance ou intolérance à l'imatinib, l'AIPS Tasigna donne **400 mg 2×/j** (vérifié sur l'AIPS, via ODDB). Dasatinib 100 mg/j : correct.
Correction : « nilotinib 400 mg 2×/j (AIPS Tasigna, résistance à l'imatinib) » et ajouter cette source à `sources`. Autre option : supprimer les exemples de doses.

### MAJEURS

**M1 · FT15-098 — prémisse fausse (LDL « contrôlé »).**
La vignette donne un LDL-C de 1,6 mmol/l, et `pourquoi_juste` écrit « dont le LDL est contrôlé ». Or la guideline UZH 2026 citée classe en **atteinte d'organe sévère** un DFGe 45–59 avec microalbuminurie (ACR 30–300 mg/g). Ce diabétique (DFGe 46, 80 mg/g) est donc à risque **très élevé** : cible LDL-C < 1,4 mmol/l et baisse ≥ 50 %. La même guideline demande d'ajouter l'ézétimibe si la cible n'est pas atteinte. La clé B (« poursuivre la statine ») devient contestable.
Correction : LDL-C **1,3 mmol/l** dans la vignette. Ajouter dans `pourquoi_juste` : « risque très élevé (DM avec DFGe 45–59 et microalbuminurie), cible LDL-C < 1,4 mmol/l atteinte ». Les options restent inchangées. Rappel pour `pourquoi_pas` A : l'AIPS du fénofibrate admet une dose réduite à DFGe 30–59 (à vérifier), alors que la guideline UZH ne recommande plus de fibrate dès DFGe < 60. Écrire donc « n'est pas recommandé par la guideline UZH » plutôt que « n'est plus recommandé » tout court.

**M2 · FT15-082 — dose juste, mais citation de dose détournée.**
Les extraits censés étayer « vancomycine 125 mg 4×/j » viennent de la note du schéma dégressif-pulsé (« 2 weeks 125 mg four times a day »), c'est-à-dire du **distracteur D**. Le Swiss Med Wkly 2026 ne donne pas la dose du traitement de 10 jours avant TMF.
Correction : remplacer cette citation par l'AIPS Vancocin 125 mg (Teva) : « 125 mg alle 6 Stunden für die Dauer von 10 Tagen » (vérifié). La dose de la clé est exacte (125 mg 4×/j pendant 10 jours).

**M3 · FT15-093 — incohérence clinique.**
Une femme de 47 ans, traitée pour un cancer du sein, prend une contraception œstroprogestative, ce qui est contre-indiqué (OMS-MEC catégorie 4).
Correction : remplacer « Elle prend une contraception œstroprogestative. » par « Elle prend du tamoxifène (hormonothérapie adjuvante d'un cancer du sein) ». Alors fusionner avec la phrase suivante : « Elle termine une hormonothérapie adjuvante par tamoxifène pour un cancer du sein ». Le score de Wells reste ≥ 2 (tuméfaction > 3 cm, œdème prenant le godet, cancer).

**M4 · FT15-097 — dose incomplète dans l'option-clé.**
L'option A écrit « Vancomycine orale et rectale 500 mg, métronidazole IV » : pas de fréquence, pas de dose de métronidazole. Les doses complètes figurent dans `pourquoi_juste` et `conduite_suisse` (sources SMW 2026 : 500 mg 4×/j, rectal 500 mg/6 h, métronidazole 500 mg/8 h). Les distracteurs B et C, eux, portent leur fréquence. La clé est donc incomplète et non parallèle.
Correction : option A : « Vancomycine 500 mg 4×/j par voie orale et rectale, métronidazole 500 mg IV/8 h, avis chirurgical » (96 caractères). Rallonger ensuite B, C, D, E à ≥ 84 caractères avec des near-miss parallèles (même fréquence ou dose) pour garder le ratio ≤ 1,15 ; la clé reste la plus longue pour 3 items sur 14 seulement si 091 n'en fait pas partie (voir C1). Citer l'extrait complet (métronidazole 500 mg/8 h) au lieu du fragment tronqué « …intravenous metronida ».

### MINEURS

1. **Toutes les vagues** — `caracteristiques` identique sur les 20 items. À recalculer item par item, en retirant les numéros non vérifiés (18, 19, 42, 49 pour K′ et menus longs, 2/3 si la vignette ne les remplit pas).
2. **FT15-088** — « aspirine » déclenche la règle n° 67 (noms commerciaux). Écrire « acide acétylsalicylique 100 mg/j » dans `pourquoi_juste` et `conduite_suisse`. Item proche de FT9-053 (A_RELIRE 0,40) : l'affirmation c (JAK2 + EPO) reprend la clé de FT9-053. Acceptable, car l'angle est différent (seuils selon le sexe).
3. **FT15-092** — le rapport des chaînes légères libres manque, alors que « faible risque » (pourquoi_pas A et E) l'exige. Ajouter « rapport kappa/lambda 1,2 ». L'option B (« 6 mois puis annuel ») est exactement le schéma standard du tableau 5 d'Onkopedia : la clé ne tient que par l'espérance de vie < 5 ans. C'est bien le point visé, mais c'est le distracteur le plus attractif.
4. **FT15-090 / FT15-099** — fuite croisée : `pourquoi_pas` C de 090 énonce la clé de 099 (scanner faible dose, schéma de Paris abandonné), et 090-C reprend le distracteur A de 099. Remplacer 090-C par un autre near-miss (p. ex. « IRM du corps entier avant toute décision »). Pour 090, l'option « traitement anti-myélome » ne nomme aucune molécule : pas de dose exigible, mais on peut ajouter dans `conduite_suisse` le schéma d'induction selon l'éligibilité à l'autogreffe, avec source.
5. **FT15-083** — « prostatite de son mari partagée par erreur » est maladroit. Remplacer par « après une cure de ciprofloxacine de 7 jours pour une cystite ».
6. **FT15-081 / FT15-084** — rapport protéines (ou albumine)/créatinine en g/g ; l'unité SI suisse est le mg/mmol (7,8 g/g ≈ 880 mg/mmol ; 2,1 g/g ≈ 240 mg/mmol).
7. **FT15-082 / 085 / 093 / 096** — distracteurs qui se désignent : 082-D « stratégie unique et définitive », 082-B « simple surveillance », 085-D « sans histologie rénale », 093-C et 093-E « sans autre examen » (E caricatural), 096-D « compte tenu du taux d'IgM ». Les reformuler en neutre (même longueur). Pas de blocage.
8. **FT15-086** — l'affirmation a (sensibilité moindre de la PCR dans les épanchements pleuraux) est sourcée par le manuel TB 2021 (« sensibilité moindre pour les épanchements pleuraux »), mais non citée : ajouter l'extrait. La déclaration au médecin cantonal « dès le début du traitement » suit le manuel ; le délai réglementaire de l'OFSP n'a pas été recontrôlé.
9. **FT15-089** — l'affirmation a (« cyanose moins marquée si l'hématocrite s'élevait encore ») est vraie pour la cyanose clinique, mais la SaO2 ne change pas. Préciser « cyanose visible ».
10. **FT15-084** — `conduite_suisse` (« tout syndrome néphrotique de l'adulte est adressé pour biopsie ») n'est pas sourcé : signaler « de mémoire ».
11. **Banque (hors vague)** — FT9-057 a pour clé « 6 mois puis tous les 2 à 3 ans si stable », alors qu'Onkopedia 2023 (tableau 5) donne « annuel ou aucun contrôle régulier ». À faire vérifier par le hub (contradiction possible entre sources, non imputable à R1).

## 3. Items un par un

| Id | Verdict | Remarque |
|---|---|---|
| 081 | VALIDÉ | Clé B exacte (amylose AL) ; mineur 6 |
| 082 | VALIDÉ AVEC RÉSERVES | M2 ; mineur 7. 2e récidive → vancomycine 125 mg 4×/j 10 j puis TMF : exact |
| 083 | VALIDÉ | + − + − exact ; mineur 5 |
| 084 | VALIDÉ | Syndrome néphrotique ; mineurs 6 et 10 |
| 085 | VALIDÉ | Biopsie rénale (MGRS) ; l'option E (biopsie de graisse) est le distracteur le plus attractif, sans rendre la clé ambiguë ; mineur 7 |
| 086 | VALIDÉ | + + − + exact ; mineur 8 |
| 087 | VALIDÉ | Conforme à l'EB 97 de la SGGG (réévaluation 6–8 sem. post-partum) |
| 088 | VALIDÉ AVEC RÉSERVES | − − + − exact (seuils OMS Hb > 160 g/l, Ht > 48 % chez la femme ; Ht < 45 % ; ASA 100 mg/j) ; mineur 2 |
| 089 | VALIDÉ | − + − + exact ; mineur 9 |
| 090 | VALIDÉ | SLiM > 60 % → traiter : exact ; mineur 4 |
| 091 | **BLOQUANT** | C1 |
| 092 | VALIDÉ AVEC RÉSERVES | Mineur 3 |
| 093 | VALIDÉ AVEC RÉSERVES | M3 ; clé (répéter l'écho-doppler à 5–7 j, algorithme HUG 2023) exacte ; mineur 7 |
| 094 | VALIDÉ | Test VIH 4e génération (OFSP, maladies indicatrices) |
| 095 | **BLOQUANT** | C2. Seuils ELN corrects (> 1 % à 12 mois = échec) |
| 096 | VALIDÉ | Waldenström asymptomatique → surveillance ; mineur 7 |
| 097 | VALIDÉ AVEC RÉSERVES | M4. Schéma conforme au SMW 2026 |
| 098 | VALIDÉ AVEC RÉSERVES | M1 |
| 099 | VALIDÉ | Scanner corps entier faible dose : exact ; mineur 4 |
| 100 | VALIDÉ | Céfazoline 2 g IV/8 h, 5 jours : doses complètes et conformes à SSI 3010 (recontrôlé en ligne) |

Fond : j'ai relu les 20 items contre leur source (et non un échantillon de 3), conformément à la règle « une clé fausse → audit des 20 » appliquée par prudence. **Aucune clé n'est fausse**, mais les écarts de dose et la prémisse de 098 imposent la correction.

## 4. Points soumis à arbitrage

**(a) Item 091, « diurétique à faible dose » sans molécule ni dose : écart de dose, non acceptable tel quel (CRITIQUE).**
La règle de production exige une dose complète pour toute clé thérapeutique, et la règle permanente du propriétaire traite une dose manquante comme une faute critique. La source n'en donne pas et l'on ne doit pas en inventer. Elle reste cependant correcte : la bonne réponse est « interrompre ou changer le TKI + prednisolone 10–20 mg/j ». La solution propre est de **retirer le diurétique de l'option-clé** (C1), et non d'ajouter une posologie non sourcée. Si le rédacteur tient à garder le diurétique, il doit citer une molécule et une dose lues dans l'AIPS (non fait ici).

**(b) Concentration thématique : acceptable avec réserve, non bloquant.**
- Les 6 items de gammapathie (081, 085, 090, 092, 096, 099) portent sur 6 nœuds décisionnels distincts : diagnostic d'amylose, MGRS, SLiM, suivi de MGUS, Waldenström, imagerie. Les scores anti-clone entre eux sont ≤ 0,32. Les 3 items C. difficile (082, 083, 097) portent sur 3 nœuds distincts : traitement de 2e récidive, interprétation diagnostique, colite fulminante.
- Mais le déséquilibre est réel : 30 % de la vague. La banque F publiée (1 400) compte 19 items de ce thème (1,4 %) et les vagues 01–04 du tour 15 en comptent 0. Avec 081, 085, 088, 090, 091, 092, 095, 096, 099, **9 items sur 20 (45 %) relèvent de l'hématologie**. Aucun plafond par thème n'existe dans le kit.
- Décision : garder les items, sans réécriture lourde, mais (i) corriger la fuite croisée 090 ↔ 099 (mineur 4) ; (ii) la vague 05 clôt le tour 15 : compenser au tour 16 en plafonnant à ≤ 3 items par famille de thème et ≤ 5 par discipline (hématologie) et par vague ; (iii) si le hub veut un tour plus équilibré, la substitution la moins coûteuse est 099 (nœud le plus redondant avec 090).

## 5. Signature

Contre-auditeur : sous-agent indépendant (lecture seule), 2026-12-08 11:52 (Zurich).
Fichier de vague audité : sha256 `062e8faa44d78e7aba15bba90a28e480d98031ab4e83bbff00e64ebcbede36f3`.
Rapport rédacteur : sha256 `3e920dde41e5673ea06755b562329ad3cf90565d7c146bbf6ac6928ccc63fb23`.
Verdict : **BLOQUANT** (V5_KO à écrire par le hub : C1, C2, M1–M4). Pas de `V5_OK` tant que les 6 items corrigés n'ont pas passé un nouveau contre-audit. Aucune écriture dans les QCM ni dans le kit, hors ce dossier.
