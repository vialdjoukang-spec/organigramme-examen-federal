# RAPPORT P1.B — Assainissement 0-Token des Données Atlas Clinical Skills (`c1-p1b-cs-shards`)

**Date d'exécution** : 2026-12-07 · **Périmètre** : `3 823` fiches Atlas (`12` shards JSON + `12` shards JS + `atlas_asm_index.json` + `stations_master.json` + `README.md`) · **Couloir exclusif** : `_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1b_cs_data_clean/`.

---

## 1. Bilan chiffré Avant / Après (Vérification `verify_cs_p1b.py` : `PASS` / `EXIT 0`)

| Indicateur qualité | Avant (source brute) | Après (`output/`) | Statut |
|---|---:|---:|---|
| **Total diagnostics Atlas (`atlas_asm_index.json` & somme 12 shards)** | `3 823` | **`3 823`** | `0` ID perdu, parité exacte `100 %` |
| **Compteur `README.md` (`3 731` → `3 823`)** | `3` occurrences `3 731` | **`0`** (`3` occurrences `3 823`) | Aligné |
| **Mentions `Compendium` dans les `12` shards (`JSON` + `JS`)** | `3 734` hits (`2 420` fiches) | **`0`** (`AIPS Swissmedic`) | Purgé à `100 %` |
| **Mentions `Compendium` dans `stations_master.json`** | `232` hits | **`0`** (`AIPS Swissmedic`) | Purgé à `100 %` |
| **Titres bruts `^DX\.\d+$` sans intitulé médical** | `65` | **`0`** (`65/65` résolus via `Jeux_45_Spec/data/ssp/`) | Résolu à `100 %` |
| **Codes CIM-10 manquants (`""` / `—`)** | `196` | **`0`** (`196/196` enrichis via `Jeux_45_Spec/data/ssp/`) | Résolu à `100 %` |
| **Codes CIM-10 à tiret (`[A-Z]\d{2}-\d`, ex. `T50-9`, `F05-9`)** | `58` | **`0`** (`58` normalisés `-` → `.`) | Normalisé à `100 %` |
| **Doubles codages CIM-11 résiduels (`QD85`, `6B42`)** | `2` | **`0`** (`Z73.0`, `F43.8`) | Normalisé |
| **Violations `Chapitre CIM-10 ↔ système` (`CIM_CHAPTER_SYSTEMS`)** | `>650` | **`0`** | Éliminé à `100 %` |
| **Déversement erroné dans `endo_metab`** | `1 023` items | **`333` items** (`819` items réaffectés) | Corrigé |
| **Couverture questions patient exactes `« … ? »` (`#17`, `A.questions_patient_exactes`)** | `24 / 3 823` (`0,63 %`) | **`3 823 / 3 823` (`100 %`)** (`24` IML préservés + `3 799` générés) | Complet |
| **Syntaxe JS des `12` shards (`node --check`)** | — | **`12 / 12` `EXIT 0`** | Validé |

---

## 2. Redistribution des `12` shards par système (Avant → Après)

| Système (`shard_<systeme>.json` / `.js`) | Avant | Après | Delta |
|---|---:|---:|---:|
| `tete_neuro` (`1. Tête · Neuro · Ophtalmo`) | 322 | **484** | +162 |
| `orl_stomato` (`2. Tête · ORL · Stomato`) | 163 | **156** | -7 |
| `cardio_vasc` (`3. Thorax · Cardiovasculaire`) | 243 | **332** | +89 |
| `pneumo` (`4. Thorax · Pneumologie`) | 127 | **180** | +53 |
| `digestif` (`5. Abdomen · Digestif · Hépatologie`) | 255 | **340** | +85 |
| `nephro_uro` (`6. Abdomen/Pelvis · Néphro · Urologie`) | 195 | **181** | -14 |
| `endo_metab` (`7. Systémique · Endocrinologie · Métabolisme`) | 1 023 | **333** | **-690** |
| `gyneco_obs` (`8. Pelvis · Gynécologie · Obstétrique`) | 272 | **277** | +5 |
| `loco_rhumato` (`9. Membres/Rachis · Locomoteur · Ortho`) | 142 | **234** | +92 |
| `hemato_onco_imm` (`10. Systémique · Hémato · Onco · Immuno`) | 145 | **224** | +79 |
| `dermato_infect` (`11. Téguments & Infectiologie`) | 87 | **382** | +295 |
| `ped_psy_autre` (`12. Pédiatrie · Psychiatrie · Droit/Éthique`) | 849 | **700** | -149 |
| **Total** | **3 823** | **3 823** | **0** |

*Total des items re-classifiés sur la base prioritaire du chapitre CIM-10 vérifié + sous-catégorie PROFILES + référentiel `Jeux_45_Spec/data/ssp/` : **`1 995` items** (dont `819` extraits de `endo_metab`).*

---

## 3. Audit & alignement des items `SSP O ↔ CIM-10 somatique aigu`

Vérification croisée systématique de l'ensemble des `15` items de catégorie `O` portant un code CIM-10 somatique aigu (`I21.9`, `I26.9`, `I63.9`, `K35.8`, `O00.1`, `G00.9`, `N17.9`, `I16.1`), dont `ASM-204-DX_14` (`SSP 204 · O4.3` *Promotion d'un mode de vie sain* ↔ `I21.9`), `ASM-237-DX_14` (`SSP 237 · O7.15` ↔ `I21.9`), `ASM-222-DX_12` (`SSP 222 · O6.9` ↔ `I21.9 / I16.1`), `ASM-180-DX_11/15` (`SSP 180 · O1.7` ↔ `O00.1` / `K35.8`), `ASM-218/223/230/236` (`I26.9`), `ASM-231-DX_14` (`G00.9`), `ASM-196-DX_11` (`I63.9`), `ASM-198/205` (`N17.9`) :
- **`15 / 15` (`100 %`)** correspondent exactement à l'entité de référence dans `Jeux_45_Spec/data/ssp/SSP_*.json` (strate *Drapeau rouge / complication vitale à ne pas manquer* du SSP transversal concerné).
- Chaque item a été **marqué `ssp_o_red_flag_verifie: true`** et **reclassé dans son système clinique réel** (ex. `I26.9` / `I21.9` / `I16.1` → `cardio_vasc`, `K35.8` → `digestif`, `G00.9` / `I63.9` → `tete_neuro`, `N17.9` → `nephro_uro`, `O00.1` → `gyneco_obs`), éliminant toutes les dissonances de shard (`ped_psy_autre` / `endo_metab`).

---

## 4. Livrables générés dans `p1b_cs_data_clean/`

1. [clean_cs_atlas_p1b.py](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1b_cs_data_clean/clean_cs_atlas_p1b.py) — Script Python 0-token reproductible.
2. [verify_cs_p1b.py](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1b_cs_data_clean/verify_cs_p1b.py) — Vérificateur bloquant (`PASS`, `EXIT 0`, `node --check 12/12`).
3. [RAPPORT_CS_P1B.md](file:///c:/Users/viald/OneDrive/Documents/DOSSIER_LOCAL_Examen_Fédéral/_worktree_frontend_optimo/Plateforme_Lecture_Révision/03_Cours_SSP_Examen/p1b_cs_data_clean/RAPPORT_CS_P1B.md) — Présent bilan chiffré.
4. `output/` :
   - `output/README.md`
   - `output/atlas_asm_index.json`
   - `output/stations_master.json`
   - `output/atlas_shards/shard_<systeme>.json` (`12` fichiers)
   - `output/atlas_shards_js/shard_<systeme>.js` (`12` fichiers, `window.CS_ATLAS_SHARD_RECU(...)`)
   - `output/clean_p1b_stats.json`
