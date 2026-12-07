# Rapport P4 — Pharmacologie Systémique AIPS (14 systèmes) et Pont `#ouvrir=<id>`

## 1. Synthèse exécutive

L'ensemble des **13 systèmes pharmacologiques restants** a été produit de manière déterministe (0 token) par `build_pharmaco_13_systemes.py` puis fusionné avec le système `cardiovasculaire` publié pour former un réseau unifié couvrant les **14 systèmes** de la plateforme `02_Pharmacologie_systemique`.

- **Pathologies unifiées (14 systèmes)** : **56** (`12` cardiovasculaires + `44` sur les 13 nouveaux systèmes)
- **Classes fonctionnelles (14 systèmes)** : **147** (`67` cardiovasculaires + `80` sur les 13 nouveaux systèmes), doublées par la classification biochimique par cible moléculaire
- **Molécules uniques (14 systèmes)** : **122** (`52` cardiovasculaires + `70` nouvelles molécules uniques)
- **Couverture AIPS Swissmedic (`aips_corpus_index.json`, 5 735 autorisations / 9 179 documents)** : **120 / 122** marquées `Vérifié AIPS` (dont **70 / 70** sur les 13 nouveaux systèmes) et **2 / 122** marquées explicitement `À vérifier (AIPS)` avec motif (`colchicine` et `digoxine`, héritées du cardiovasculaire)
- **Graphe JSON Canvas unifié (`squelette_14_systemes.json`)** : **2 267 nœuds** et **2 266 arêtes**
- **Glossaire intégré** : **55 termes** définis en phrases verbales sans italique
- **Sources stratégiques** : **100 % suisses** (HUG, CHUV, Insel, USZ, USB, sociétés savantes suisses SSC, SSP, SSG, SASL, SSN, SSS, SSPP, SSTB, SSAD, SSAM, SSPPEA, SSED, ASCO/SVGO, SSI, SSU, SSH, SSOM, SSAI, SSR, SSDV, SSO, SSORL, SSGO, Pédiatrie Suisse, OFSP, SwissPedDose) ; **0** source étrangère isolée (`ESC`, `ERS`, `GINA`, `GOLD`, `AHA`, `ACC`, `NICE`, `HAS`)

## 2. Bilan chiffré par système

| Système | Pathologies | Classes fonctionnelles | Molécules mobilisées | Vérifié AIPS | À vérifier (AIPS) |
|---|---:|---:|---:|---:|---:|
| `cardiovasculaire` (fusionné + suissifié) | 12 | 67 | 52 | 50 | 2 |
| `respiratoire` | 4 | 11 | 7 | 7 | 0 |
| `digestif_hepatobiliaire` | 3 | 5 | 6 | 6 | 0 |
| `neurologique` | 5 | 7 | 7 | 7 | 0 |
| `psyche` | 6 | 9 | 7 | 7 | 0 |
| `endocrinien_metabolique` | 4 | 7 | 7 | 7 | 0 |
| `renal_uro_genital` | 3 | 5 | 6 | 6 | 0 |
| `hematologique_oncologique` | 2 | 5 | 5 | 5 | 0 |
| `infectieux_immunitaire` | 2 | 5 | 5 | 5 | 0 |
| `locomoteur_rhumatologique` | 3 | 6 | 6 | 6 | 0 |
| `dermatologique` | 3 | 5 | 5 | 5 | 0 |
| `ophtalmologique_orl` | 3 | 5 | 5 | 5 | 0 |
| `gyneco_obstetrical` | 3 | 5 | 5 | 5 | 0 |
| `pediatrique` | 3 | 5 | 6 | 6 | 0 |
| **Total unifié dédoublonné (14 systèmes)** | **56** | **147** | **122** | **120** | **2** |

## 3. Notes pour les décisions Vial intégrées dans `reseau_unifie/`

1. **Hypertension artérielle (`r_thorax__aorte_thoracique__fonctionnel__hta`)** : porte `note_decision_vial` et `proposition_rattachement: "Artères systémiques"`.
2. **Tachycardie supraventriculaire (`r_thorax__coeur_tissu_de_conduction__congenital__tsv`)** : porte `note_decision_vial` et `proposition_famille: "Fonctionnel"`.
3. **Spironolactone dans l'ICFEr (`spironolactone` + nœud `ic_fer`)** : porte `note_decision_vial` précisant l'initiation à 25 mg 1×/j (titrable à 50 mg/j) sous contrôle de la kaliémie (<= 5,0 mmol/l) et du DFG (>= 30 ml/min).
4. **Stratégies cardiovasculaires 100 % suisses** : chaque mention isolée d'une recommandation européenne (`ESC` / `ERS`) a été remplacée par la recommandation suisse correspondante (`SSC`, `SSH`, `SSA`, `GSLA`, `SSP`, `HUG`, `CHUV`).

## 4. Livrables produits dans `p4_pharmaco_13_systemes/`

1. `catalogue_13_systemes.py` et `build_pharmaco_13_systemes.py` : générateur Python 0-token reproductible.
2. `systemes/<systeme>/{molecules.json, classes.json, pathologies.json, graphe.json}` : 52 fichiers JSON générés pour les 13 systèmes restants.
3. `reseau_unifie/{squelette_14_systemes.json, molecules_14_systemes.json}` : fusion complète des 14 systèmes prête pour `pharmaco-reseau/index.html`.
4. `patch_pharmaco_reseau_ponts.js` : branchement de `barre-commune.js`, `ponts.js`, routage dynamique `#ouvrir=<id>` / `#patho=<slug>` / `#fiche=<dci>` (`hashchange` + chargement différé) et bouton canonique `? Mode d'emploi` (`.aide-btn` / `#aideBox`, `Atkinson Hyperlegible Next`, zéro italique).
5. `verifier_aips_14_systemes.py` : vérificateur automatisé bloquant des 14 systèmes.

## 5. Preuves de validation technique

- `python build_pharmaco_13_systemes.py` : **EXIT 0** (`56 pathologies, 122 molécules, 120 Vérifié AIPS, 2 À vérifier AIPS`).
- `node --check patch_pharmaco_reseau_ponts.js` : **EXIT 0**.
- `python verifier_aips_14_systemes.py` : **EXIT 0** (`0` erreur bloquante, `0` source étrangère isolée, `0` italique, `100 %` des molécules croisées AIPS ou marquées avec motif).
- Fiches PKPD hydratées dans `1_Master_EFMH_Situations_Starting_Point` : `0` fichier hydraté sur disque (aucun téléchargement OneDrive déclenché grâce au filtre `st_file_attributes & 0x00441000 == 0`).
