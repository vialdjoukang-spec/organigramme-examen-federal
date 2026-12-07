# Rapport P3 Paraclinique — 175 Explorations & Syndromes Biologiques Suisses (`#19`)

**Date de génération (UTC)** : `2026-12-07T23:47:04Z`  
**Producteur** : `c1-p3-paraclinique` (script reproductible 0-token `audit_et_build_p3_paraclinique.py`)  
**Sanctuarisation `/obsession`** : Lecture seule stricte sur `Jeux_45_Spec` (0 fichier modifié hors couloir P3) ; 0 doublon de `visees_bilan.json`.

---

## 1. Synthèse chiffrée exacte

| Indicateur | Valeur exacte | Détail |
|---|---:|---|
| Fichiers `explorations/*.json` audités | **175** | `1` index (`liste.json`, 174 entrées) + `174` fichiers d'explorations |
| Explorations déjà remplies dans `explorations/*.json` | **0 / 174** | Squelettes `À REMPLIR` dans `conception/donnees/paraclinique/explorations/` |
| Explorations déjà sourcées dans `SORTIES_DONNEES_FIABLES/paraclinique/` | **132 / 174** (75.9 %) | Réinjectées automatiquement par pont conservateur dans les 4 onglets `#19` |
| Explorations complétées par socle P3 (sans match SDF) | **42 / 174** | Échelles cliniques, tests fonctionnels & dynamiques |
| Couverture des 4 onglets symétriques `#19` Axe 2.A/C | **174 / 174 (100 %)** | + métadonnées `liste.json` = **175/175** |
| Familles `biologie/analyses/*.json` auditées | **15 / 15** | **304** fiches individuelles d'analyses (`id`, `nom`, `prelevement`, `organes` remplis ; valeurs SI à compléter) |
| Syndromes biologiques suisses (`#19` Axe 2.B) livrés | **45** | Couvrant **15 / 15 familles (100 %)** et reliant **187 / 304** analyses uniques via `analysesRef` (0 duplication) |
| Réutilisation de `visees_bilan.json` | **6 / 6 IDs exacts** | `diagnostique`, `retentissement`, `etiologique`, `complications`, `therapeutique`, `sortie` (**0 doublon**) |
| Couverture des 248 SSP PROFILES (union P3) | **173 / 248 (69.8 %)** | Explorations : 132 SSP · Syndromes bio : 102 SSP |

---

## 2. Répartition des 174 explorations par catégorie modale

| Catégorie | Nombre d'explorations |
|---|---:|
| `clinique_echelle` | 26 |
| `endoscopie` | 42 |
| `fonctionnel` | 77 |
| `test_dynamique` | 29 |

---

## 3. Couverture des 15 familles `biologie/analyses/*.json` par les 45 syndromes biologiques suisses

| Fichier source (`Jeux_45_Spec`) | Analyses sources | Syndromes P3 rattachés |
|---|---:|---:|
| `01_hematologie.json` | 31 | 6 |
| `02_hemostase.json` | 18 | 5 |
| `03_electrolytes_rein_acide-base.json` | 22 | 6 |
| `04_foie_pancreas_digestif.json` | 29 | 5 |
| `05_cardiaque_vasculaire_lipides.json` | 14 | 4 |
| `06_diabete_thyroide_phosphocalcique.json` | 20 | 5 |
| `07_inflammation_infection_microbiologie.json` | 24 | 2 |
| `08_immunologie_autoimmunite_allergie.json` | 35 | 3 |
| `09_marqueurs_tumoraux.json` | 10 | 1 |
| `10_toxicologie_dosages_medicamenteux.json` | 20 | 1 |
| `11_urines.json` | 14 | 1 |
| `12_genetique.json` | 10 | 1 |
| `13_microbiologie_prelevements_locaux.json` | 15 | 1 |
| `14_lcr_liquides_de_ponction.json` | 16 | 2 |
| `15_surrenales_gonades_hypophyse_neuroendocrine.json` | 26 | 2 |

---

## 4. État des référentiels transversaux `Jeux_45_Spec` (lecture seule)

- `visees_bilan.json` : `REMPLI` (`6` visées canoniques réutilisées sans doublon).
- `techniques_discriminants.json` : `REMPLI — à auditer` (`6` familles d'imagerie/endoscopie).
- `smarter_medicine.json` : `AMORCÉ — à compléter liste par liste sur smartermedicine.ch` (`5` recommandations amorcées ; enrichi dans les 45 syndromes biologiques P3 avec recommandations suisses SSMI/SSED/SSG/SSH/SSN/SSOM/SSAI/OFSP).
- `biologie/prelevements.json`, `criteres.json`, `calculs.json` : `À REMPLIR` (squelettes prêts).
- `SORTIES_DONNEES_FIABLES/paraclinique/` : `61` fichiers d'organes, `578` examens fiables (`Imagerie`: 229, `Biologie`: 169, `Exploration fonctionnelle`: 99, `Anatomopathologie / biopsie`: 48, `Endoscopie`: 33).

---

## 5. Procédure d'import sans perte vers `Jeux_45_Spec` (fusion conservatrice)

> [!IMPORTANT]
> Aucune écriture n'a été effectuée dans `Jeux_45_Spec`. L'import ci-dessous doit être déclenché uniquement sur décision explicite de l'utilisateur / après sauvegarde Git de son working tree `Jeux_45_Spec`.

1. **Syndromes biologiques suisses** :
   - Copier `syndromes_biologiques_suisses.json` dans `Jeux_45_Spec/conception/donnees/paraclinique/biologie/syndromes_biologiques_suisses.json` (nouveau fichier additif, zéro écrasement).
   - Dans chaque fichier `biologie/analyses/01_*.json` .. `15_*.json`, peupler le champ `syndromesParacliniques[]` de chaque analyse référencée en ajoutant l'`id` du syndrome correspondant **uniquement si absent** (union idempotente, zéro écrasement des autres champs).
2. **174 explorations fonctionnelles & techniques (`explorations/*.json`)** :
   - Appliquer une fusion conservatrice depuis `index_fenetres_175_explorations.json` : pour chaque fichier `explorations/<id>.json`, ne remplir que les clés `null` ou `[]` (`fonction`, `traces`, `seuils`, `interpretation`, `diagnostics`) et ajouter le bloc additif `onglets_symetriques_19` + `visees_bilan_refs` sans jamais écraser un champ déjà non nul.
3. **Branchement `SCHEMA_FENETRES_CLINIQUES.json` (`lecteur.html` / Comité 3)** :
   - Charger `index_fenetres_175_explorations.json` pour les fenêtres de modalité `#19` Axe 2.A/C (4 onglets symétriques) et `syndromes_biologiques_suisses.json` (`vue_tableau_fenetre_19`) pour `#19` Axe 2.B (onglet 3 Biologie).
   - Conserver le pointeur unique `paraclinique_visees_ref: "Jeux_45_Spec/conception/donnees/paraclinique/visees_bilan.json"`.

---

## 6. Livrables validés dans `04_Paraclinique/p3_explorations_syndromes/`

1. `audit_et_build_p3_paraclinique.py`
2. `audit_175_explorations.json`
3. `syndromes_biologiques_suisses.json`
4. `index_fenetres_175_explorations.json`
5. `RAPPORT_P3_PARACLINIQUE.md`
