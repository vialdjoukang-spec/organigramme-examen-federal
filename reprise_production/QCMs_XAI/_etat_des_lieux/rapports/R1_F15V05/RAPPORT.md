# R1 — F tour15 vague05 (Rédacteur 1)

Date : 2026-12-08, 11:45 (heure de Zurich), corrigé le 12:02 (heure de Zurich, voir § 6 et § 7) · Fichier : `F/tour15/vague05_qcm.json` · 20 QCM (14 A, 4 K′, 2 LM)
sha256 = `88ff166c559b55a25ef317c566d97d6a4a540bf6e475a87d19d75987633234d2` (version après corrections V2 ; version V2 auditée : `eee5c5ff…8800`)

## 1. Items
| id | SSP | Format | Clé | Cible (couverture_F) | Thème |
|---|---|---|---|---|---|
| FT15-081 | F2.2 | A | B | amylose | Amylose AL cardiaque et rénale sur MGUS |
| FT15-082 | F2.8 | A | C | difficile positive… | 2e récidive C. difficile : vancomycine 125 mg 4×/j 10 j puis TMF |
| FT15-083 | F2.8 | K′ | +-+- | (4) Toxine/PCR C | Algorithme GDH → toxines, PCR seule = portage possible |
| FT15-084 | F2.13 | LM | Syndrome néphrotique | syndrome néphrotique | Fausse « HF » révélant un syndrome néphrotique |
| FT15-085 | F2.24 | A | A | rang néphrotique > 3,5 g/j | MGRS : biopsie rénale |
| FT15-086 | F2.18 | K′ | ++-+ | tuberculose | Pleurésie tuberculeuse |
| FT15-087 | F2.10 | A | D | LSIL | LSIL et grossesse : réévaluation 6–8 sem. post-partum |
| FT15-088 | F2.22 | K′ | --+- | Hb > 165 g/l | Seuils OMS femme, cible Ht < 45 % |
| FT15-089 | F1.10 | K′ | -+-+ | shunt cardiaque droite-gauche | Eisenmenger périopératoire |
| FT15-090 | F2.23 | A | E | (2) Myélome multiple | SLiM > 60 % plasmocytes → traiter |
| FT15-091 | F2.18 | A | E | Protéines plèvre/sérum > 0,5 | Épanchement sous dasatinib : arrêt/changement, diurétique, prednisolone 10–20 mg/j |
| FT15-092 | F2.23 | A | C | (1) MGUS | Espérance de vie < 5 ans : pas de suivi régulier |
| FT15-093 | F1.16 | A | A | TVP | Doppler négatif : contrôle à 5–7 j |
| FT15-094 | F1.8 | LM | Test VIH de 4e génération | infections chroniques | Amaigrissement, maladies indicatrices du VIH |
| FT15-095 | F2.10 | A | D | BCR-ABL | LMC : BCR::ABL1 > 1 % à 12 mois = échec |
| FT15-096 | F2.23 | A | C | (3) Maladie de Waldenström | Forme asymptomatique : abstention surveillée |
| FT15-097 | F2.4 | A | A | mégacôlon toxique | Colite fulminante : vancomycine orale + rectale, métronidazole IV, avis chirurgical |
| FT15-098 | F2.13 | A | B | IRC | Pas de fibrate si DFGe < 60 |
| FT15-099 | F2.4 | A | D | Lésions ostéolytiques… | Scanner corps entier faible dose |
| FT15-100 | F1.16 | A | B | érysipèle | Céfazoline 2 g IV/8 h, 5 j |

Lettres A : B C A D E E C A D C A B D B → A3 B3 C3 D3 E2 ; aucun cycle ni triplet. Clé strictement la plus longue : 3/14. Ratio clé/plus long distracteur ≤ 1,15. K′ : chaque position vraie dans 2/4 items. LM : termes de `longmenu_listes.json`.

## 2. Contrôles
- Assembleur (`assemble_v05.py`) : 0 erreur. Toutes les citations sources sont vérifiées mot pour mot dans `sources/`.
- Autodésignation (`controle_autodesignation.verifier_items`) : 0 occurrence.
- `controle_75` (schéma et cohérence, lancé en mémoire sans écrire de rapport) : 0 erreur. Avertissement : `jsonschema` est absent, donc seule la validation de schéma minimale a tourné.
- Anti-clone, passe finale : 0 BLOQUANT, 6 RELIRE, 14 OK (`anti_clone_v05_final.json`). J'ai relu les 6 RELIRE et aucun n'est un clone (clé et situation différentes) :
  - 082 ~ FT7-050 (portage sans traitement) ;
  - 087 ~ FT9-007 (HSIL hors grossesse) ;
  - 088 ~ FT9-053 (seuil masculin) ;
  - 092 ~ FT9-057 (rythme de suivi standard) ;
  - 098 ~ FT14-086 (syndrome métabolique) ;
  - 097 ~ 082 (même germe, nœuds distincts).
- Ids : uniques, sans collision avec la banque.
- Auto-audit : affirmation initiale « toutes les clés thérapeutiques ont leur dose complète » jugée inexacte par le contre-audit pour 091 et 097 ; corrigée, voir § 6.

## 3. Problèmes trouvés et corrigés
1. Anti-clone, 1re passe : 12 clones (8 BLOQUANT + relecture). Les items 081 à 085, 087 à 089, 091, 092, 096 et 098 ont été remplacés par de nouveaux nœuds.
2. Anti-clone, 2e passe : 3 clones sémantiques (082 ~ FT14-050 anti-D, 084 ~ FT13-096 polyglobulie secondaire, 096 ~ FT8-091 épanchement parapneumonique). Les trois ont été remplacés.
3. 5 clés étaient strictement les plus longues (limite 3). Les distracteurs ont été rallongés.
4. Autodésignation (085 E « sans autre geste ») : option reformulée.
5. Candidat abandonné : la néphropathie à cylindres, faute de dose de bortézomib dans la source.

## 4. Points à signaler / questions pour Vial
- **Grappe hématologique** : 081, 085, 090, 092, 096 et 099 touchent tous des gammapathies. C'est voulu (nœuds libres), mais faut-il diversifier davantage ?
- **Grappe C. difficile** : trois items (082, 083, 097), sur des nœuds distincts.
- **091** : la source indique un diurétique « à faible dose » sans molécule ni posologie. La prednisolone est dosée.
- **Sources** : les 20 items ne citent que des sources suisses ou co-éditées en Suisse : Onkopedia (avec SGMO et SSH), SSI/Swiss Med Wkly 2026, SGGG EB 97, UZH 2026, PAC CHUV, HUG, OFSP, Ligue pulmonaire. ERC, BTS et NICE ont été consultés, mais aucun item final ne les cite.
- **Coquille SSI** (`ssi_cdi_fr`) : « 4,5 mg » de pipéracilline-tazobactam au lieu de 4,5 g. Non utilisée.
- **Sans média** : aucun item n'a d'image.
- **Photo « avant »** : `vague20.py avant` n'a pas été lancé (il écrit hors R1). Le fichier `avant_vague05.txt` (fichier initial `[]`) en tient lieu.
- **Cache anti-clone** : `anti_clone.py` met à jour son cache dans `_outils/essaim/anti_clone_cache`. C'est son comportement normal, mais il écrit hors R1.

## 5. Ligne de journal proposée (non écrite) — version corrigée, remplace la précédente
`2026-12-08 12:03 (Zurich) | F tour15 vague05 | 20 QCM | sha256=88ff166c559b55a25ef317c566d97d6a4a540bf6e475a87d19d75987633234d2`

## 6. Corrections après contre-audit CA_F15V05 (BLOQUANT → corrigé, à re-contre-auditer)

Rapport du contre-audit : `rapports/CA_F15V05/CONTRE_AUDIT.md`, sha256 `f7f1cf83093c0fe38d8bb50fd3bc459e470848eb1082907f4a5270c1d2bfda7e`.
Aucune clé ni lettre de réponse modifiée (vérifié par comparaison avec `avant_corrections_v05.json`, sha256 `062e8faa…36f3`, copie de la version auditée).
Ordre de la vague avant (sha `062e8faa…36f3`) → après : sha256 `eee5c5ff7c410e2eb523c01114aa6a88ca0159c3e6eb1d8e08e4ecc4f9f98800`.

### Critiques
- **091 (C1)** : option E = « Interrompre ou changer le dasatinib et prescrire la prednisolone 10–20 mg/j » ; diurétique retiré de la clé, de `pourquoi_juste` et de `conduite_suisse` (mentionné comme source sans molécule ni dose) ; phrase non sourcée « plutôt qu'une simple réduction de dose » supprimée.
- **095 (C2)** : nilotinib 400 mg 2×/j (résistance à l'imatinib) ; source AIPS Tasigna ajoutée (texte lu sur ODDB, `sources/aips_tasigna_oddb.txt`) ; dose du dasatinib 100 mg/j citée d'après Onkopedia (DASISION).

### Majeurs
- **098 (M1)** : LDL-C 1,3 mmol/l ; `pourquoi_juste` : risque très élevé (DM + DFGe 45–59 + microalbuminurie), cible < 1,4 mmol/l atteinte ; source UZH § 3.1.2 ajoutée ; pourquoi_pas A : « n'est pas recommandé par la guideline UZH ».
- **082 (M2)** : citation détournée (schéma dégressif) retirée ; AIPS Vancocin ajouté (125 mg toutes les 6 h pendant 10 jours ; 125 mg 4×/j sur 10 jours en cas de récidives multiples), texte lu sur arzneimittelinfo.ch (`sources/arz_vancocin.txt`, miroir de l'AIPS, Stand 03/2026). Le site AIPS lui-même est une application JavaScript et n'a pas pu être lu directement.
- **093 (M3)** : contraception œstroprogestative remplacée par « tamoxifène (hormonothérapie adjuvante d'un cancer du sein) » ; phrase redondante supprimée ; Wells : « cancer en cours de traitement ».
- **097 (M4)** : option-clé = « Vancomycine 500 mg 4×/j par voie orale et rectale, métronidazole 500 mg IV/8 h, avis chirurgical » (96 car.) ; distracteurs B à E à 88–100 car. ; citation complète du SMW 2026 (métronidazole 500 mg toutes les 8 h) à la place du fragment tronqué ; `lecture_examen` complétée. L'assembleur normalise désormais les coupures de mots en fin de ligne (« metronida‐ zole ») pour vérifier cette citation.

### Mineurs
1. `caracteristiques` : recalculées item par item (7 listes distinctes au lieu d'une seule), en ne gardant que les numéros que `controle_75` vérifie pour l'item (13 à 17 numéros par item).
2. **088** : « aspirine » → « acide acétylsalicylique » (`pourquoi_juste`, `conduite_suisse`, rappels) ; règle universelle n° 67 respectée.
3. **092** : chaînes légères libres dans la norme (rapport 1,2) ajoutées à la vignette.
4. **090 / 099** : fuite supprimée — vignette 090 sans « scanner corps entier faible dose » ; distracteur C de 090 remplacé par « Nouvelle biopsie ostéomédullaire de contrôle avant toute décision » (pourquoi_pas réécrit) ; schéma d'induction selon l'éligibilité à l'autogreffe ajouté à `conduite_suisse` (renvoi aux chapitres Onkopedia 6.1.1.1 et 6.1.1.2).
5. **083** : « après une cure de ciprofloxacine de 7 jours pour une cystite ».
6. **081** : rapport albumine/créatinine urinaire 240 mg/mmol ; **084** : rapport protéines/créatinine 880 mg/mmol (vignette, pourquoi_juste, lecture).
7. Distracteurs auto-désignants reformulés : 082-B, 082-D, 085-D, 093-C, 093-E, 096-D.
8. **086** : source ajoutée pour l'affirmation a (« sensibilité moindre pour les épanchements pleuraux », manuel TB 2021, deux colonnes, deux extraits contigus).
9. **089** : « cyanose visible » (affirmation a et son pourquoi_pas : la SaO2 ne change pas).
10. **084** : `conduite_suisse` signale que la biopsie rénale est indiquée de mémoire, non étayée par une source du corpus ; pourquoi_pas « cirrhose » reformulé sans affirmation non sourcée.

### Contrôles rejoués après correction
- Assembleur : 0 erreur ; 55 citations plus les ajouts, toutes retrouvées mot pour mot. Lettres A3 B3 C3 D3 E2 ; clé strictement la plus longue 3/14 (082, 092, 095) ; ratio clé/plus long distracteur ≤ 1,095 ; K′ 2/2/2/2 ; vignettes ≥ 67 mots ; ids uniques, 0 collision.
- `verifier_items` : 0 occurrence.
- `controle_75` complet sur la vague (schéma, cohérence, règles universelles, caractéristiques déclarées), rejoué en mémoire : 0 erreur (contre 83 avant). Les erreurs de couverture globale 1–71 ne s'appliquent pas à une vague de 20. Avertissement non bloquant : n° 2 (âge-sexe-lieu) non rempli pour 18 vignettes sur 20, car elles situent le patient par une ville sans nom de lieu de soins ; je n'ai pas modifié ces vignettes, et le n° 2 n'est donc pas déclaré.
- Anti-clone : 0 BLOQUANT, 6 RELIRE, 14 OK (`anti_clone_v05_corrige.json`). Les plus hauts RELIRE : 082 ~ FT7-050 0,478 (même cible, décision différente), 097 ~ FT15-082 0,472 (même germe, nœuds distincts), 092 ~ FT9-057 0,461 (même cible MGUS, clé différente). Le seuil bloquant est 0,48.

### À noter, hors vague (non touché)
- **FT9-057** (banque publiée) : clé « 6 mois puis tous les 2 à 3 ans si stable », alors qu'Onkopedia 2023 (tableau 5) donne un contrôle annuel ou aucun contrôle régulier. À faire vérifier par le hub.
- Concentration thématique : 9 items sur 20 en hématologie ; le contre-audit recommande au tour 16 un plafond de 3 items par famille de thème et 5 par discipline et par vague (substitution la moins coûteuse : 099).
- Items 082 et 095 reposent désormais sur des textes AIPS lus via des miroirs (arzneimittelinfo.ch, ODDB) ; une relecture sur swissmedicinfo.ch reste souhaitable.

## 7. Corrections après contre-audit V2 (VALIDÉ AVEC RÉSERVES) — 3 réserves mineures

Contre-audit V2 : `rapports/CA_F15V05/CONTRE_AUDIT_V2.md`. Avant : vague sha256 `eee5c5ff7c410e2eb523c01114aa6a88ca0159c3e6eb1d8e08e4ecc4f9f98800` (copie `avant_corrections_v2_v05.json`). Après : sha256 `88ff166c559b55a25ef317c566d97d6a4a540bf6e475a87d19d75987633234d2`.

- **096 D** : « Rituximab en monothérapie d'emblée, à visée préventive » → « Rituximab en monothérapie d'emblée, quel que soit le taux d'IgM » (63 car.).
- **097 C** : « Maintenir le traitement actuel, ajouter du lopéramide 2 mg 3×/j et réévaluer à 48 heures » → « Maintenir le traitement actuel en ajoutant du lopéramide 2 mg 3×/j » (66 car.). Les autres distracteurs n'ont pas été rallongés : ratio clé/plus long distracteur = 0,96 (clé 96, plus long distracteur 100), et la clé n'est pas la plus longue.
- **084 conduite_suisse** : « … est adressé en néphrologie, en règle pour biopsie rénale (pratique courante, indiquée de mémoire : non étayée par une source du corpus). » → « … tout syndrome néphrotique de l'adulte justifie un avis néphrologique. »

Diff structurel avant/après : exactement 3 champs modifiés (084 `correction.conduite_suisse`, 096 `options[3].texte`, 097 `options[2].texte`). Aucune clé ni lettre modifiée.

Contrôles rejoués (12:02, heure de Zurich) :
- Assembleur : 0 erreur ; lettres A3 B3 C3 D3 E2 ; clé strictement la plus longue 3/14 (082, 092, 095) ; K′ 2/2/2/2 ; 20 ids uniques, 0 collision.
- `verifier_items` : 0 occurrence.
- `controle_75` complet (schéma minimal, cohérence, règles universelles, caractéristiques déclarées) : 0 erreur ; `jsonschema` toujours absent.
- Anti-clone : 0 BLOQUANT, 6 RELIRE, 14 OK (`anti_clone_v05_v2.json`). Le plus haut est désormais le couple interne 082 ~ 097 à 0,478 (même germe, nœuds et clés distincts ; seuil bloquant 0,48).
- Réserve d'outil du contre-audit V2 (recollement U+2010 limité aux fins de ligne) : non appliquée, elle toucherait un outil partagé hors R1 ; aucune citation de la vague n'est concernée.
