# RE6 — Contre-audit indépendant du lot 9 (F9 et G9)

Auditeur indépendant (Leona). Date : 8 décembre 2026. Branche `qcm-f15v05-g10v05-corrections-20261208`, PR 781, tête `0772b9ada6c290e5599f12fa5382a21303e31dc3`.
Rôle : j'audite, je ne corrige rien. Aucun fichier de QCM n'a été modifié.

## Verdict

**NON CONFORME à la fusion en l'état, mais proche : 0 critique, 5 majeurs, 10 mineurs.** Aucune dose fausse n'a été trouvée. Les deux items dont les doses ont été retirées (FT9-009, FT9-031) ne sont pas des traitements sans dose. Les dix doses M1 de RE5 sont exactes à la source. Cinq majeurs restent, tous courts à corriger :

- **M1 — FT9-049.** La clé (« fer oral un jour sur deux ») contredit la BSG 2021 que l'item cite lui-même : la BSG débute par **un comprimé par jour** et ne passe à un jour sur deux qu'en cas d'intolérance. La patiente « tolère bien les médicaments oraux ». FT9-051 et FT9-079 donnent le schéma quotidien : l'écart est interne au lot.
- **M2 — FT9-050.** Même schéma « un comprimé un jour sur deux ; BSG 2021 » en conduite : attribution fausse à la BSG (la source citée dit « un jour sur deux si mal toléré »).
- **M3 — GT9-060.** Option a (clé vraie) : « un bêtabloquant, comme le propranolol ». Le propranolol n'a aucune dose ; seule la dose d'un autre produit (bisoprolol 2,5 à 5 mg/j) figure. Règle de Vial : traitement nommé sans dose. Je le classe majeur parce que la dose d'un représentant de la classe est donnée et que la clé reste exacte ; **Vial peut le relever en critique** (propranolol de crise thyrotoxique : 60 à 80 mg toutes les 4 heures selon l'ATA 2016, à confirmer par le correcteur à la source).
- **M4 — GT9-012.** Capsaïcine crème à 0,025 % sans fréquence ni durée (la source S2k : trois fois par jour pendant 4 semaines). La lidocaïne a sa posologie. Dose incomplète dans l'explication et la conduite.
- **M5 — RAPPORT_9, « 0 marque détectée ».** Faux : le contrôle 75 a une liste de marques incomplète. Restent **Ankermann** (FT9-031), **Saroten** (GT9-074), **Zometa** (GT9-080) et **[Synacthen]** (GT9-027). L'affirmation du rapport n'est donc pas exacte.

Règle de classement (celle de RE3 à RE5). Critique : dose fausse, ou clé qui est une prescription sans aucune dose. Majeur : fuite systématique de la clé, médicament cité sans dose complète dans l'explication, doublon, attribution de source fausse, affirmation de rapport inexacte. Mineur : imprécision de source, de forme ou de nœud.

## Méthode (rejeu indépendant)

- **Intégrité.** Clone de la tête `0772b9ad`. Différentiel item par item contre les sauvegardes `avant_corrections_20261208k_*` (état du lot 8). Les contrôles ont été relancés sur l'arbre audité.
- **Doses.** Relecture dans les relevés locaux `sources/lot9/` (17 fichiers) et, pour les cas sans extrait, à la source en ligne (mediX B12, Pract Neurol 2023, BAG/EKSI PEP 2025, ISHAM-ABPA 2024, EAACI urticaire 2022, obsgyn-wiki, DGVS, Thieme ICP 2026).
- **Extraits.** Rejeu de `controle_doses_extraits_lot9.txt` : sortie identique à celle de l'auteur. Échantillon de plus de 25 doses parmi les 68 valeurs absentes et les 45 items sans extrait, vérifiées à la source.
- **Hors sujet.** Relecture de plus de 50 des 300 phrases, ciblée sur `reponse`, `pourquoi_juste` et `conduite_suisse`.
- **Contrôles** (artefacts : `Leona__Reprise_QCM/rejeu_independant/re9/`) : voir section « Contrôles ».

## CRITIQUES (0)

### 1. FT9-009 et FT9-031 : pas de traitement sans dose
- **FT9-009** : seul le R2 a changé. L'item porte sur la conséquence du statut BRAF V600 (« double inhibition BRAF et MEK »). Ni l'énoncé, ni les options, ni l'explication ne nomment un médicament : aucune dose n'existait, aucune n'a été perdue. Conforme.
- **FT9-031** : la clé reste une cyanocobalamine IM en recharge puis entretien mensuel. La dose n'a pas disparu : 1 000 µg IM un jour sur deux jusqu'à l'amélioration de l'hémogramme, puis 1 000 µg par mois, figure dans l'explication et la conduite (mediX 05/2023, vérifié sur la page mediX). Seule la formule de clé « posologie dans l'explication » est maladroite (mineur m6).

## MAJEURS (5)

M1 à M5 : voir le verdict. Corrections attendues : M1 — clé « un comprimé par jour » (ou changer l'énoncé en intolérance avérée) ; M2 — aligner FT9-050 sur la BSG ; M3 — ajouter la dose du propranolol ou retirer le nom ; M4 — « 3 fois par jour pendant 4 semaines » ; M5 — compléter la liste des marques, retirer les quatre marques, corriger le rapport.

## Priorité 2 : items à décider

| Item | Décision | Contrôle à la source |
|---|---|---|
| GT9-003 | Conforme | Item de diagnostic (leucémie aiguë myéloïde) : aucun traitement dans la clé, pas de dose attendue. |
| GT9-037 | Conforme | Albumine 8 g par litre d'ascite évacué au-delà de 5 l (EASL 2018) : exact. |
| GT9-043 | Conforme | Dantrolène 2,5 mg/kg IV en bolus : exact (SOP LUKS, ERC 2025). |
| GT9-054 | Conforme | Cyanocobalamine 1 000 µg IM tous les 2 jours puis 1 000 µg/mois : mediX 05/2023, exact. |
| GT9-059 | Conforme | Prednisone 1 à 1,5 mg/kg/j, lévétiracétam 500 mg 2 fois par jour : exact. |
| GT9-073 | Conforme | Carboxymaltose ferrique 1 000 mg (≤ 20 mg/kg), prégabaline 75 mg le soir, 150 à 450 mg/j : exact (AASM 2024, information professionnelle). |
| FT9-035 | Conforme | Hydroxocobalamine 1 mg IM un jour sur deux, au moins 2 semaines : Pract Neurol 2023 (PMC10313972), vérifié. |
| FT9-045 | Conforme | Vitamine K 2 mg per os à 4 h, 4 jours et 4 semaines : exact. |
| FT9-033 | Conforme | Cyanocobalamine 1 000 µg IM un jour sur deux puis 1 000 µg/mois : exact. |
| FT9-079 | Conforme | Sulfate ferreux 200 mg (65 mg de fer) par jour, un jour sur deux si intolérance : conforme à la BSG 2021. |

## Priorité 3 : les 10 doses M1 de RE5

| Item | Dose du texte | Verdict |
|---|---|---|
| FT9-047 | Pyridoxine 10 à 20 mg/j en prévention ; INH 5, RMP 10, PZA 25, EMB 15 mg/kg | Exact : la notice suisse d'Isoniaz-TB dit « täglich 10–20 mg » ; elle cite aussi 50–75 mg/j, ce que le texte de l'item ne signale pas. Les deux éditions de la Ligue pulmonaire (2021, 2024) concordent sur le principe (« à tous les patients à risque »). Mineur m1 : la patiente a déjà une neuropathie ; la dose curative n'est pas donnée. |
| FT9-032 | Cyanocobalamine 1 000 µg IM un jour sur deux puis 1 000 µg/mois | Exact (mediX 05/2023). |
| FT9-040 | Vitamine C 300 à 1 000 mg/j pendant un mois ; IV 1 000 mg/j 3 jours puis 250 à 500 mg 2 fois par jour | Cohérent avec Gandhi 2023 (source locale). |
| FT9-037 | Vitamine D 400 UI/j la première année ; traitement du rachitisme 3 000 à 6 000 UI/j pendant 3 mois | Exact (Baroncelli 2024, source locale). |
| FT9-038 | Dérisomaltose ferrique 1 000 à 2 000 mg, ≤ 20 mg/kg par semaine | Exact (Monofer, source locale). |
| FT9-087 | Ruxolitinib 10 mg 2 fois par jour au plus si plaquettes 50 à 100 G/l | Exact (Jakavi, tableau d'information professionnelle). |
| GT9-098 | Azithromycine : adulte 500 mg puis 250 mg/j ; enfant 10 puis 5 mg/kg/j, jours 2 à 5 | Exact (Rolain 2004, tableau 6). |
| GT9-060 | Hydrocortisone 300 mg/j, carbimazole 15–20 mg 3 fois par jour, KI 200 mg/j, bisoprolol 2,5–5 mg/j | Doses exactes ; **propranolol sans dose** : M3. |
| GT9-012 | Capsaïcine 0,025 %, lidocaïne 1 à 3 fois par jour, 4 semaines au plus | **Fréquence de la capsaïcine manquante** : M4. |
| GT9-018 | Octréotide 0,05 mg SC 1 à 2 fois par jour, jusqu'à 0,2 mg 3 fois par jour | Exact (Sandostatin, source locale). |

## Priorité 4 : extraits

Le contrôle de l'auteur se reproduit à l'identique (68 valeurs absentes, 45 items sans extrait). Plus de 25 doses de ces deux groupes ont été vérifiées à la source primaire ou en ligne, sans aucune erreur : mediX B12, Pract Neurol 2023, BAG/EKSI PEP 2025, ISHAM-ABPA 2024 (prednisolone 0,5 mg/kg/j 2 à 4 semaines, itraconazole 400 mg/j), EAACI urticaire 2022, dantrolène, octréotide, ruxolitinib, vitamine K, azithromycine, etc. **Risque classé faible** : la traçabilité manque (mineur m5), pas l'exactitude.
Remarque m3 : GT9-008, cétirizine « jusqu'à 40 mg/j ». La ligne EAACI 2022 autorise une dose multipliée par 4 et cite la cétirizine ; le NICE 2023 note l'absence d'essai au-delà de 20 mg. Acceptable, mais à qualifier de hors AMM.

## Priorité 5 : relecture « hors sujet »

Plus de 50 des 300 phrases relues, avec prédominance des champs de prescription : aucune dose ni posologie de traitement classée à tort hors sujet. Le tableau de l'auteur (254 justifiées, 41 D\*, 5 limites) est cohérent avec la relecture.

## Priorité 6 : FT9-049 et FT9-050 (fer un jour sur deux)

Snook et al., BSG 2021 (Gut 2021;70:2030) : « one tablet per day », un jour sur deux si mal toléré. La clé de FT9-049 retient pourtant l'alternance en première intention chez une patiente qui tolère les oraux, et le texte lui-même écrit que « la BSG 2021 débute par un comprimé quotidien ». Une clé qui contredit sa propre explication et sa source : **M1**. FT9-050 attribue l'alternance à la BSG 2021 : **M2**. Preuve interne : FT9-051 et FT9-079 donnent le quotidien.

## Priorité 7 : marques retirées

Aucun sens perdu : les retraits relevés (Ferinject en FT9-038, Xolair en GT9-008, etc.) laissent la DCI et la dose intactes ; le différentiel contre les sauvegardes k ne montre aucune dose perdue. Défaut : retraits incomplets (**M5**).

## Priorité 8 : R2 corrigés

| Item | Références du R2 | Résultat |
|---|---|---|
| GT9-068 | Weaver, N Engl J Med 2009;360:1217-1225 ; Schaub, Rev Med Suisse 2009 ; BTS 2017 | Weaver et BTS : Crossref exact (volume, pages). |
| GT9-062 | WHO, Severe malaria, Trop Med Int Health 2014;19 Suppl 1:7-131 ; Swiss TPH 2026 | Référence OMS classique, exacte ; non confirmée sur Crossref (pas de réponse exploitable). |
| FT9-015 | Ferrari et al., Swiss Med Wkly 2020;150:w20352 ; Neer, N Engl J Med 2001;344:1434-1441 | Crossref : exacts. |
| FT9-086 | Hochhaus, ELN 2020, Leukemia 2020;34:966 ; Glivec 400 mg/j ; Zyloric | Hochhaus : Crossref exact ; Glivec 400 mg/j en phase chronique : exact. |
| GT9-093 | Byrne, ESC 2023, Eur Heart J 2023;44:3720 ; Planchat, Rev Med Suisse 2024;20:1026 ; Niksic, Am J Case Rep 2025 | Crossref : exacts. |

Les cinq R2 sont conformes.

## Contrôles

- `controle_doses_extraits_lot9.py` : sortie identique à celle de l'auteur.
- `verifier_items` : 0 alerte. `controle_75` : 0 nouvelle erreur contre les sauvegardes k ; les mentions « déclare N » et « PF LM FT9-067 » préexistent (m4).
- `anti_clone` (avec et sans G/tour11) : 0 BLOQUANT, 81 A_RELIRE.
- Équilibre : rapport clé / deuxième plus longue ≤ 1,15 partout ; clé strictement la plus longue : 13/73 en F9 (17,8 %, sous 25 %) ; lettres A à E en F9 15/14/15/15/14, en G9 14/15/16/14/11 ; K′ F9 8/9/7/7, G9 10/10/10/9.
- **Double push_files** (commits `39713a73` et `d793e036`) : historique linéaire (`a1e333c9` → `d793e036` → `39713a73` → `436afe57` → `0772b9ad`), aucun commit de fusion ; chacun n'ajoute que 4 fichiers `sources/lot9/*.txt`, sans chevauchement. **Aucun effet sur l'arbre** des QCM ni sur les extraits.

## MINEURS (10)

- m1 FT9-047 : dose curative de la pyridoxine absente et plage 50–75 mg de la notice non signalée.
- m2 FT9-051 : force du comprimé de fer à vérifier.
- m3 GT9-008 : cétirizine 40 mg hors AMM, à le dire.
- m4 Avertissements préexistants de `controle_75` (« déclare N », PF LM FT9-067, mot « agent » GT9-043 = agent anesthésique, sans objet).
- m5 Extraits : 68 valeurs absentes et 45 items sans extrait local (traçabilité).
- m6 FT9-031 : « posologie dans l'explication » dans la clé ; dose Ankermann (~5 µg/j) non vérifiée.
- m7 à m10 : marques résiduelles — Ankermann (FT9-031), Saroten (GT9-074), Zometa (GT9-080), [Synacthen] (GT9-027).

## Décision

Corriger M1 à M5 (cinq courts correctifs, aucune dose à recalculer sauf le propranolol), relancer les contrôles, puis un dernier passage RE7 limité à ces items. Aucun critique : les doses du lot sont sûres.
