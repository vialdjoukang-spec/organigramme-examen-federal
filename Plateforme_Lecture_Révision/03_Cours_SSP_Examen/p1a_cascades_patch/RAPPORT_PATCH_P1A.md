# RAPPORT PATCH P1.A — Cascades ABEMC vers `0` écart (`c1-p1a-cascades`)

**Date** : 2026-12-07 · **Couloir exclusif** : `_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1a_cascades_patch/`  
**Garantie zéro-régression** : Lecture seule stricte sur `1_Master_EFMH_Situations_Starting_Point`, aucun `git commit` / `git push`, `0` écriture hors couloir.

---

## 1. Synthèse chiffrée avant / après (`11` SSP chirurgicaux)

- **Avant patch** (moteur exact `concordance_cascade_fiches.py` en lecture seule sur `M`) : **`25` écarts totaux** sur les `11` SSP (`1` `URGENCE` critique §0.2, `10` `CHIFFRE`, `14` `ALGO` dont `4` chiffres et `10` `source_dossier` non audité, `0` `CIM`, `0` `SOURCE`).
- **Après patch** (`verifier_patch_p1a.py`, `EXIT 0`) : **`0` écart** sur les **`11 / 11` SSP** (`0 URGENCE / 0 CIM / 0 CHIFFRE / 0 ALGO / 0 SOURCE`).
- **Liens directs Cours SSP** : `11 / 11` algorithmes patchés équipés de liens cliquables `../../cours-ssp/lecteur.html#<CODE>/<DX.n>` sur `→ À lire dans le SSP : DX.n` et pied de modale `Source : fiche ...`, validés **`node --check` `EXIT 0`** (`11/11`).
- **Batch de recompilation globale (`recompiler_algos_audites.py --dry-run`)** : **`136` SSP éligibles** identifiés en temps réel sur `M` (`68` algorithmes à recompiler depuis `json_*_audité_*`, `136` algorithmes sans liens directs `lecteur.html#`).

---

## 2. Tableau avant / après exact des `11` SSP corrigés

| SSP | Code | Nœud / Cible | Avant (cascade / algo) | Après (aligné mot pour mot sur fiche auditée) | Écarts Avant `(U/Ci/Ch/Al/So)` | Écarts Après `(U/Ci/Ch/Al/So)` |
|---|---|---|---|---|---|---|
| **SSP_144** *(CRITIQUE §0.2)* | `F1.15` | `intox` / `DX.3` (`urgence` + `faits_fiche_auditee.urgence_fiche`) | `urgent` | **`immédiat`** (`DX.3.json` : `meta.urgence = "immédiat"`) | `1/0/0/0/0` (`1`) | **`0/0/0/0/0` (`0`)** |
| **SSP_066** | `S4.5` | `choc` / `DX.15` (`mecanisme.cascade`) + `source_dossier` | `20 à 30 %` + `json_S4.5_à_Auditer` | **`20 à 30 pour cent`** (`DX.15.json` verbatim) + `json_S4.5_audité_1X_neon` | `0/0/1/1/0` (`2`) | **`0/0/0/0/0` (`0`)** |
| **SSP_075** | `S4.14` | `acido` / `DX.13` (`mecanisme.declencheur`) + `algo` | `10 mmol/L` + `json_S4.14_à_Auditer` | **`dix millimoles par litre`** (`DX.13.json` verbatim) + `json_S4.14_audité_1X_neon` | `0/0/1/2/0` (`3`) | **`0/0/0/0/0` (`0`)** |
| **SSP_077** | `S4.16` | `avulsion` / `DX.5` (`mecanisme.declencheur`) + `algo` | `300 %` + `json_S4.16_à_Auditer` | **`300 pour cent`** (`DX.5.json` verbatim) + `json_S4.16_audité_1X_neon` | `0/0/1/2/0` (`3`) | **`0/0/0/0/0` (`0`)** |
| **SSP_082** | `S5.3` | `ischemie` / `DX.11` (`mecanisme.consequence_cible`) + `algo` | `Au-delà de 4 à 6 heures` + `_à_Auditer` | **`Au-delà de six heures`** (`DX.11.json` verbatim) + `json_S5.3_audité_1X_neon` | `0/0/1/1/0` (`2`) | **`0/0/0/0/0` (`0`)** |
| **SSP_084** | `S5.5` | `tri` (`Phase_A`), `ischemie` (`DX.11`), `pidc` (`DX.10`) + `algo` | `après 6 heures` (×2), `plus de 8 semaines` + `_à_Auditer` | **`en quelques heures`** (`Phase_A`), **`après six heures`** (`DX.11`), **`plus de huit semaines`** (`DX.10`) + `json_S5.5_audité_1X_neon` | `0/0/3/1/0` (`4`) | **`0/0/0/0/0` (`0`)** |
| **SSP_090** | `S6.5` | `atresie` / `DX.10` (`court`) + `algo` | `avant 60 jours` + `_à_Auditer` | **`avant J45 à J60`** (`DX.10.json` verbatim) + `json_S6.5_audité_1X_neon` | `0/0/1/1/0` (`2`) | **`0/0/0/0/0` (`0`)** |
| **SSP_094** | `S6.9` | `urticaire` / `DX.1` (`court` + `consequence_cible`) + `algo` | `en moins de 24 heures` (×2) + `_à_Auditer` | **`en moins de vingt-quatre heures`** (`DX.1.json` verbatim) + `json_S6.9_audité_1X_neon` | `0/0/1/1/0` (`2`) | **`0/0/0/0/0` (`0`)** |
| **SSP_098** | `S7.4` | `aura` / `DX.7` (`court`) + `algo` | `en 5 à 20 minutes` + `_à_Auditer` | **`en cinq à vingt minutes`** (`DX.7.json` verbatim) + `json_S7.4_audité_1X_neon` | `0/0/1/1/0` (`2`) | **`0/0/0/0/0` (`0`)** |
| **SSP_104** | `S7.10` | `sevrage` / `DX.5` (`mecanisme.declencheur`) + `algo` | `L'inhibition GABA-A chronique...` (concaténé avec `lignes:[0,1,2,3]` → faux positif `3 L`) + `_à_Auditer` | **`La levée brutale de l'inhibition GABA-A chronique survient.`** + `json_S7.10_audité_1X_neon` | `0/0/0/2/0` (`2`) | **`0/0/0/0/0` (`0`)** |
| **SSP_173** | `F2.25` | `q:q_hellp` (`algorithme.html`) + `source_dossier` | `après 20 semaines` + `json_F2.25_à_Auditer` | **`après 20 SA`** (fiches auditées `F2.25` verbatim) + `json_F2.25_audité_1X_neon` | `0/0/0/2/0` (`2`) | **`0/0/0/0/0` (`0`)** |
| **TOTAL** | **`11` SSP** | **44 fichiers générés (`patched_trees/`)** | **`25` écarts** | **`0` écart + liens `lecteur.html#` OK** | **`1/0/10/14/0` (`25`)** | **`0/0/0/0/0` (`0`)** |

---

## 3. Livrables présents dans `p1a_cascades_patch/`

1. [patch_cascades_p1a.py](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1a_cascades_patch/patch_cascades_p1a.py) — Script Python 0-token générant les `44` fichiers corrigés dans `patched_trees/` (4 fichiers par SSP : `*_arbre_decisionnel.json`, `*_squelette.json`, `*_arbre_decisionnel.html`, `*_algorithme.html`) + `patch_manifest.json` avec hachages SHA-256 avant/après.
2. [recompiler_algos_audites.py](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1a_cascades_patch/recompiler_algos_audites.py) — Batch déterministe (`--dry-run` par défaut) pour recompiler les `68` algorithmes bâtis sur `json_*_à_Auditer` dès disponibilité de `json_*_audité_*` et injecter les liens directs `../../cours-ssp/lecteur.html#<CODE>/<DX.n>` sur l'ensemble des `136` algorithmes audités.
3. [verifier_patch_p1a.py](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1a_cascades_patch/verifier_patch_p1a.py) — Porte de validation (`EXIT 0`) exécutant en mémoire le moteur exact de `concordance_cascade_fiches.py` sans écrire dans `M`, produisant [verification_p1a_results.json](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1a_cascades_patch/verification_p1a_results.json).
4. [patch_manifest.json](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1a_cascades_patch/patch_manifest.json) — Journal SHA-256 avant/après des `44` fichiers patchés.

---

## 4. Commande atomique de publication vers `Cascade-SSP-Trees/` (PowerShell 5.1)

À exécuter par l'orchestrateur lors de la fenêtre de publication validée (après désactivation éventuelle du sparse-checkout sur `Cascade-SSP-Trees/`) :

```powershell
$patchDir = "c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\_worktree_frontend_optimo\Plateforme_Lecture_Révision\03_Cours_SSP_Examen\p1a_cascades_patch"
$targetTrees = "c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\_worktree_frontend_optimo\Cascade-SSP-Trees"

# 1. Re-vérifier la porte bloquante (EXIT 0 exigé avant toute copie)
python "$patchDir\verifier_patch_p1a.py"; if ($LASTEXITCODE -ne 0) { throw "Verification P1.A echouee" }

# 2. Recompiler le lot des 68 algorithmes audités + liens directs lecteur.html# vers Cascade-SSP-Trees/
python "$patchDir\recompiler_algos_audites.py" --out-dir "$targetTrees"; if ($LASTEXITCODE -ne 0) { throw "Recompilation batch echouee" }

# 3. Appliquer atomiquement les 11 SSP chirurgicaux (prioritaires sur le lot générique)
Copy-Item -Path "$patchDir\patched_trees\*" -Destination "$targetTrees" -Recurse -Force

# 4. Vérifier le statut Git du worktree (sans commit ni push automatique)
git --no-optional-locks --no-lazy-fetch -C "c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\_worktree_frontend_optimo" status --short Cascade-SSP-Trees
```
