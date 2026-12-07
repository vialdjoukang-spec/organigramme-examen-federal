# RAPPORT P1 — Comité 1 (`c1-audit-p1`)
**Date d'exécution** : 2026-12-07 · **Référence Git (`_worktree_frontend_optimo`)** : `0d958170` · **Méthode** : Audit Python 0-token (`audit_p1_runner.py`), lecture seule stricte hors couloir `audit_p1_comite1/`.

---

## 0. Synthèse chiffrée des 3 axes P1

| Axe | Périmètre scanné | Constat exact | Action immédiate vers conformité |
|---|---|---|---|
| **P1.A · Cascades ABEMC** | `131` SSP audités avec cascade (`2 415` nœuds, `49 705` chiffres) + `170` algorithmes dans Git `HEAD` | **`78` écarts actuels** sur `64` SSP (`67` SSP à `0` écart) : **`63` `ALGO`** (bâtis sur `json_*_à_Auditer`), **`1` `URGENCE`** critique (`SSP_144` sous-classée), **`10` `CHIFFRE`** + **`4` `ALGO` chiffres** sur `10` SSP (`0` `CIM`, `0` `SOURCE`). Dans Git `HEAD`, `102/170` algorithmes pointent encore vers `_à_Auditer`. | 1) Corriger d'urgence `SSP_144` + aligner les `10` SSP chiffrés ; 2) Reconstruire en lot déterministe les `63` algorithmes (+ `8` SSP « À reconstruire maintenant ») ; 3) Exiger `0` écart via `concordance_cascade_fiches.py` avant publication. |
| **P1.B · Clinical Skills (`A→S→M`)** | `3 823` fiches Atlas (`12` shards + `atlas_asm_index.json` + `app/index.html` + `README.md` + `stations_master.json`) | **Compteur** : vrai total = **`3 823`** (Git & disque) ; `README.md` obsolète à **`3 731`** (`3` occurrences, écart `-92`) ; `app/index.html:693` hardcodé `3 823+`. **Compendium CH** : `3` hits dans `app/index.html` (L573, L610, L877), **`3 734` hits** dans `atlas_shards` (`2 420` items), `232` hits dans `stations_master.json` local. **Questions `#17`** : `24/3 823` (`0,63 %`) enrichis avec questions exactes `« … ? »` vs **`3 812` en prose passive**. **Anomalies SSP↔CIM/Système** : **`1 049` items** signalés (`196` CIM manquants, `65` titres bruts `DX.n`, `56` typos tiret `T50-9`, `11` SSP `O` avec CIM aigu dont `SSP 204 ↔ I21.9`, et `>650` erreurs de classification `systeme` concentrées sur `endo_metab`). | 1) Patcher `app/index.html` (`selectAtlasDiag` en vrai **`A → S → M` + Triplet `#17` + Synthèse des syndromes** ; purge `Compendium CH` → `AIPS Swissmedic` ; compteur dynamique) ; 2) Nettoyer les `12` shards + `README.md` + `cs_bundle.js` ; 3) Re-mapper les `65` titres `DX.n`, `56` typos tiret et le classifieur `systeme` ; 4) Zéro régression sur les onglets verrouillés `1–4` (`Station numéro_XXX`). |
| **P1.C · Boutons d'aide `?`** | `16` espaces (`9` dans `organigramme-examen-federal` + `7` dans `Jeux_45_Spec` vérifiés en ligne `HTTP 200`) | **`1 / 16` présent** (`reseau/cours/index.html`, modèle canonique `.aide-btn` + `.aide-box`). **`15 / 16` absents** (`8` sur `organigramme-examen-federal`, `7` sur `Jeux_45_Spec`). Note : clone local `Jeux_45_Spec` est au commit `f89a8f61` (sans dossier `jeux/`). | Injecter les `15` snippets prêts à poser (`.aide-btn` + `.aide-box` + toggle JS autonome, police `Atkinson Hyperlegible Next`, zéro régression `/obsession`) ; synchroniser le clone `Jeux_45_Spec` avant pose sur ses `7` pages. |

---

## 1. Axe P1.A — Cascades ABEMC (`p1a_cascades_ecarts.json`)

### 1.1. État exact de la concordance (vs 74 écarts historiques)
Le fichier `concordance.json` du Master (généré le 07.12.2026 à 16:37) couvre **`131` SSP audités** disposant d'une cascade (`67` à `0` écart, `64` avec écarts) pour **`78` écarts totaux** (augmentation de `+4` par rapport aux `74` historiques au fil de l'arrivée de nouveaux SSP audités non encore recompilés en algorithme) :

1. **Part 100 % déterministe — Reconstruction d'algorithmes (`63` écarts sur `63` SSP)** :
   - Sous-type `ALGO_REBUILD_FROM_AUDITED` : l'algorithme `*_algorithme.html` porte encore un `source_dossier` de type `json_<CODE>_à_Auditer` alors que `json_<CODE>_audité_*` est désormais livré dans le Master (`SSP 039`, `064–111`, `147–193`).
   - S'y ajoutent `8` SSP signalés « À reconstruire maintenant » dans `ETAT_CASCADES_POUR_AUDIT.md` (`001, 002, 047, 048, 050, 052, 053, 114`) dont les fiches ont été modifiées après compilation.
   - Dans Git `HEAD` (`Cascade-SSP-Trees/`), **`102` algorithmes sur `170` publiés** référencent encore un dossier non audité.

2. **Part chirurgicale — Alignement nœuds cascade ↔ fiches auditées (`15` écarts sur `11` SSP)** :
   - **CRITIQUE — `1` écart `URGENCE` (sous-classement interdit par §0.2)** :
     - **`SSP_144` (`F1.15`)**, nœud `intox` / `DX.3` : cascade `« urgent »` ≠ fiche auditée `« immédiat »` → **à rehausser en `immédiat` en priorité absolue**.
   - **`10` écarts `CHIFFRE` (JSON cascade) + `4` écarts `ALGO` chiffres (HTML algorithme)** sur `10` SSP :
     - `SSP_066` (`S4.5`, nœud `choc` / `DX.15`) : `« 20–30 % »` absent de la fiche.
     - `SSP_075` (`S4.14`, nœud `acido` / `DX.13` + `algorithme`) : `« 10 mmol/L »` absent (2 écarts).
     - `SSP_077` (`S4.16`, nœud `avulsion` / `DX.5` + `algorithme`) : `« 300 % »` absent (2 écarts).
     - `SSP_082` (`S5.3`, nœud `ischemie` / `DX.11`) : `« 4–6 heures »` absent.
     - `SSP_084` (`S5.5`, `tri`/`Phase_A`, `ischemie`/`DX.11`, `pidc`/`DX.10`) : `« 6 heures »` (×2) et `« 8 semaines »` absents (3 écarts).
     - `SSP_090` (`S6.5`, nœud `atresie` / `DX.10`) : `« 60 jours »` absent.
     - `SSP_094` (`S6.9`, nœud `urticaire` / `DX.1`) : `« 24 heures »` absent.
     - `SSP_098` (`S7.4`, nœud `aura` / `DX.7`) : `« 5–20 minutes »` absent.
     - `SSP_104` (`S7.10`, `algorithme`) : `« 3 L »` absent des fiches auditées.
     - `SSP_173` (`F2.25`, `algorithme`) : chiffre absent des fiches auditées.

3. **Part harmonisation médicale inter-fiches (Orcha_2 + décisions Vial — B3/B4, hors blocage technique)** :
   - Doses contradictoires inter-SSP : thiamine (`SSP 138`), renutrition/glucose (`SSP 137`), naloxone, correction natrémie (`SSP 138`), amiodarone (`SSP 050`), magnésium.
   - Sources étrangères à purger dans les fiches sources : `040, 043, 050, 053–055, 141, 143`.
   - Gabarits cachés (`039, 133, 248`), doublon `145 / 012`, renvois `S-018`, urgences `040 DX.4/DX.13`.

### 1.2. Plan d'exécution P1.A vers `0` écart
1. **Patcher `SSP_144` (`urgent` → `immédiat`)** et aligner les valeurs chiffrées des `10` SSP ci-dessus sur leurs fiches auditées faisant foi.
2. **Exécuter la passe déterministe** (`passation_orcha1.py` + `algo/reconstruire_un.py` + `rafraichir_faits.py`) sur les `63` SSP `ALGO_REBUILD_FROM_AUDITED` et les `8` SSP « À reconstruire maintenant ».
3. **Passer la porte bloquante** `python concordance_cascade_fiches.py <MASTER>` (sans argument `N`, exigence `0 / 0 / 0 / 0 / 0`), puis publier vers `Cascade-SSP-Trees/`.

---

## 2. Axe P1.B — Clinical Skills (`p1b_clinical_skills_asm_audit.json`)

### 2.1. Compteur `3 823` vs `3 731` (divergence résolue)
- **Vérité des données** : `atlas_asm_index.json` (Git `HEAD` ET disque local) ainsi que la somme des `12` shards (`atlas_shards/shard_*.json`) contiennent exactement **`3 823` pathologies**.
- **Cause de la divergence** : `README.md` (lignes 13, 16, 28) mentionne encore l'ancien chiffre **`3 731`** (`-92` pathologies), tandis que `app/index.html` ligne 693 affiche une chaîne hardcodée `3 823+ diagnostics`.
- **Correctif** : aligner `README.md` sur `3 823` et supprimer tout chiffre hardcodé dans `app/index.html` (lecture dynamique `ATLAS_INDEX.total_diagnostics`).

### 2.2. Purge « Compendium CH » → « AIPS Swissmedic »
| Fichier / Corpus | Occurrences `Compendium` | Action P1 |
|---|---|---|
| `app/index.html` | **`3`** (lignes `573`, `610`, `877`) | Remplacer par `AIPS Swissmedic` (`swissmedicinfo.ch`). |
| `data/atlas_shards/shard_*.json` (+ `atlas_shards_js/*.js`) | **`3 734` hits** sur **`2 420` items** | Purge déterministe `Compendium CH` / `Compendium` → `AIPS Swissmedic` (+ régénération `cs_bundle.js`). |
| `data/stations_master.json` (disque local) | **`232` hits** | Purge déterministe + contrôle AIPS sur posologies. |
| `data/socle_vial_suisse.json` & `atlas_iml_enriched.json` | **`0`** | Déjà propres. |

### 2.3. Anomalies `SSP ↔ CIM-10` & qualité de l'Atlas (`1 049 / 3 823` items signalés)
- **`65` titres bruts `"DX.n"`** sans intitulé médical (ex. `DX.6`, `DX.14`, `DX.2`) → ré-extraire le vrai titre depuis les fiches Master.
- **`196` codes CIM-10 manquants** (`""` / `—`).
- **`56` typos de format tiret** (ex. `T50-9`, `F05-9`, `G45-4`, `J96-0`, `K72-9`) → normalisation auto `-` → `.`.
- **`11` SSP de catégorie `O` associés à un code CIM-10 somatique aigu** (dont **`ASM-204-DX_14` : `SSP 204 · O4.3` « Promotion d'un mode de vie sain » ↔ `I21.9`** « Accident ischémique aigu ou infarctus inaugural… », `SSP 237` ↔ `I21.9`, `SSP 222` ↔ `I21.9 / I16.1`, `SSP 236/223/218` ↔ `I26.9`).
- **Défaut majeur du classifieur `systeme`** : plus de `650` items sont mal rangés de système (ex. `ASM-204-DX_1` « Sédentarité » dans `orl_stomato`, `ASM-237-DX_14` « Thrombose de stent » dans `tete_neuro`, et `>380` items non endocriniens déversés dans `endo_metab`). Le correctif consiste à re-classifier `systeme` prioritairement à partir du chapitre CIM-10 vérifié + du code SSP Master.

### 2.4. Spécification chirurgicale du clic maladie `A → S → M` (`#17` + zéro-spoiler ECOS)
- **État actuel (`selectAtlasDiag`, `app/index.html:830–923`)** : seuls **`24 / 3 823` (`0,63 %`)** disposent de `questions_cibles_exactes` (`atlas_iml_enriched.json`), `3` fiches ont des guillemets `« … ? »` natifs, et **`3 812` fiches** affichent de la prose passive sans question directe au patient ni synthèse des syndromes.
- **Patch `A → S → M` prêt à implémenter** :
  1. **En-tête pathologie** : titre noir gras (`Atkinson Hyperlegible Next`), badges `SSP` (lien direct vers Cours audité & Cascade), `CIM-10` vérifié, `Urgence`.
  2. **Barre de progression `A → S → M`** avec bandeau charnière obligatoire **`Synthèse des syndromes cliniques`** entre `A+S` et `M`.
  3. **Colonne `A · Anamnèse ciblée` (`#17`)** : afficher le **Triplet obligatoire** par item : **[Signe cliquable → modale mécanistique concise]** + **[Bulle verbatim question exacte au patient `« … ? »`]** + **[Justification clinique / DD testé]**, puis Red Flags en questions fermées courtes. (Enrichissement progressif des shards + normalisateur de secours propre en UI).
  4. **Colonne `S · Status & Geste verbalisé`** : blocs IPPA + manœuvres spéciales + script `Dire au patient` + média IML (`PNG/GIF`).
  5. **Colonne `M · Management & Annonce IML`** : Hypothèse/DD, Bilan `1re intention / Gold standard`, Prise en charge suisse (**AIPS Swissmedic** exclusif), Annonce verbatim IML.
  6. **Garantie zéro-spoiler (`official-and-cs-conformity-checker`)** : vérifié `OK` sur `app/index.html` (`Station numéro_`, `unlockedStations`, Solution Gate présents). Les onglets `1–4` restent 100 % verrouillés et étanches par rapport à l'onglet `5` (Atlas de révision).

---

## 3. Axe P1.C — Bouton d'aide `?` concis sur tous les espaces (`p1c_boutons_aide_espaces.json`)

Modèle canonique retenu : `.aide-btn` (`? Mode d'emploi`) + `.aide-box` + toggle JS de `reseau/cours/index.html` (lignes 12–15, 41–50, 60).

| # | Espace | Dépôt | Fichier source | Bouton `?` | Action P1 |
|---|---|---|---|---|---|
| 1 | Lanceur Réseau | `organigramme-examen-federal` | `reseau/index.html` | **non** | Injecter snippet #1 |
| 2 | Cours SSP · Index 248 SSP | `organigramme-examen-federal` | `reseau/cours/index.html` | **oui** | Conserver (modèle canonique) |
| 3 | Cours SSP · Lecteur | `organigramme-examen-federal` | `reseau/cours/lecteur.html` | **non** | Injecter snippet #3 |
| 4 | Espace QCMs | `organigramme-examen-federal` | `reseau/qcm.html` | **non** | Injecter snippet #4 |
| 5 | Progression Unifiée | `organigramme-examen-federal` | `reseau/progres.html` | **non** | Injecter snippet #5 |
| 6 | Organigramme 248 SSP | `organigramme-examen-federal` | `app_v2.html` | **non** | Injecter snippet #6 |
| 7 | Cascades ABEMC (Index) | `organigramme-examen-federal` | `Cascade-SSP-Trees/index.html` | **non** | Injecter snippet #7 |
| 8 | Clinical Skills (5 onglets) | `organigramme-examen-federal` | `Clinical_Skills_.../app/index.html` | **non** | Injecter snippet #8 |
| 9 | Banque QCM ChatGPT | `organigramme-examen-federal` | `QCMs_A_K'_Menus_Long_Chatgpt/index.html` | **non** | Injecter snippet #9 |
| 10 | Sciences fondamentales (Pentade) | `Jeux_45_Spec` | `jeux/plans/pentade.html` *(HTTP 200)* | **non** | Injecter snippet #10 |
| 11 | Pharmacologie (Réseau AIPS) | `Jeux_45_Spec` | `jeux/pharmaco-reseau/index.html` *(HTTP 200)* | **non** | Injecter snippet #11 |
| 12 | Pharmacologie (Plan) | `Jeux_45_Spec` | `jeux/plans/pharmacologie.html` *(HTTP 200)* | **non** | Injecter snippet #12 |
| 13 | Paraclinique | `Jeux_45_Spec` | `jeux/paraclinique/index.html` *(HTTP 200)* | **non** | Injecter snippet #13 |
| 14 | Biologie clinique | `Jeux_45_Spec` | `jeux/biologie-site/index.html` *(HTTP 200)* | **non** | Injecter snippet #14 |
| 15 | Sciences transversales | `Jeux_45_Spec` | `jeux/transversal-site/index.html` *(HTTP 200)* | **non** | Injecter snippet #15 |
| 16 | Jeu 45 Spec (Arena 45) | `Jeux_45_Spec` | `jeux/arene45/index.html` *(HTTP 200)* | **non** | Injecter snippet #16 |

> **Point de vigilance dépôt `Jeux_45_Spec`** : le clone local `02_Projets_IA_et_Code\Jeux_45_Spec` est en retard (`commit f89a8f61`, sans le répertoire `jeux/`). Les `7` pages publiées ont été auditées en lecture seule via GitHub Pages (`HTTP 200`). Un `git pull --rebase` préalable sur `Jeux_45_Spec` sera nécessaire lors de la vague d'implémentation P1.

---

## 4. Livrables générés dans `audit_p1_comite1/`
1. [audit_p1_runner.py](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/audit_p1_comite1/audit_p1_runner.py) — Script reproductible 0-token.
2. [p1a_cascades_ecarts.json](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/audit_p1_comite1/p1a_cascades_ecarts.json) — Détail des `78` écarts (`64` SSP), distinction déterministe vs harmonisation B3/B4, plan vers `0` écart.
3. [p1b_clinical_skills_asm_audit.json](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/audit_p1_comite1/p1b_clinical_skills_asm_audit.json) — Audit complet `3 823/3 731`, `Compendium CH`, `1 049` anomalies SSP↔CIM/Système, couverture `#17`, spécification du patch `A→S→M`.
4. [p1c_boutons_aide_espaces.json](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/audit_p1_comite1/p1c_boutons_aide_espaces.json) — Matrice des `16` espaces et `15` snippets HTML/CSS/JS prêts à injecter.
5. [RAPPORT_P1_COMITE1.md](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/audit_p1_comite1/RAPPORT_P1_COMITE1.md) — Présent document de synthèse décisionnelle.
