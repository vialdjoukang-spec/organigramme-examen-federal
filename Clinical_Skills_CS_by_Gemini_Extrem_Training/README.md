# Clinical_Skills_CS_by_Gemini_Extrem_Training

Système complet d'entraînement intensif, adaptatif et auto-expansible via **100 % API Gemini** (`gemini-4-hydrogen` + `gemini-4-neon` + `gemini-2.5-flash-image`) pour l'épreuve pratique **Clinical Skills (CS / ECOS)** de l'**Examen Fédéral de Médecine Humaine Suisse (EFMH)**.

## Architecture du projet (5 onglets & usine autonome)

- `PROJET_CS_EXTREM_TRAINING_VIAL.pdf` *(et `.html`)* — Dossier Maître d'Ingénierie & Pédagogie Médicale (Sommaire ultra-détaillé Chapitres I–X, design éditorial suisse sobre Rouge `#B91C1C` / Noir `#0B1220`, calibré pour médecin assistant étranger après 3 ans de psychiatrie en Suisse).
- `app/index.html` — Plateforme Web intelligente et adaptative alimentée par JSON en **5 onglets** :
  1. **Coach Adaptatif & Stats (`Vial Coach Engine`)** + détection de dérive chronométrée somatique
  2. **Socle Théorique Suisse & Top Stats CH** (mnémotechniques, formes typiques/atypiques, codes jury IML, droit helvétique)
  3. **Tête → Pieds & Circuit SM-2** (filtrage par systèmes anatomiques, badges `TOP STAT CH`, répétition espacée + Carnet des Angles Morts)
  4. **Simulateur `2:00 + 13:00` & 4 IA** avec **Porte des Solutions (Solution Gate)** verrouillant la grille IML jusqu'à fin d'exercice / 13:00, alertes sonores et export vers **Gemini Live, Claude, ChatGPT Voice et Grok**
  5. **Atlas 3D (360°) & Cartes Mentales Obsidian `A → S → M`** — Modèle humain 3D pivotable & cliquable, barre de recherche sur **`3 731` diagnostics PROFILES/SSP**, tri par icônes (**Systèmes**, **Tête→Pieds**, **A–Z**), mots interactifs (survol + fenêtre + **« Marquer Connu »**), planches & GIFs de manœuvres Status + scripts verbaux IML
- `data/socle_vial_suisse.json` — Référentiel JSON généré via `gemini-4-neon` API (`thinking=high`)
- `data/stations_master.json` — Banque JSON des stations ECOS validées `CORRIGE_VERT` (`CS-01..CS-18`, avec `≥ 3` sources suisses datées)
- `data/atlas_asm_index.json` & `data/atlas_shards/shard_*.json` — Index léger (`3 731` diagnostics, `620 TOP STAT CH`) et `12` shards par systèmes clonés en lecture seule depuis les cours SSP livrés
- `data/status_media/` & `data/status_media_manifest.json` — **`10` planches PNG + `10` GIFs animés** de techniques d'examen physique générés par `gemini-2.5-flash-image` + Pillow
- `data/atlas_iml_enriched.json` — **`24` scripts verbaux IML `TOP STAT CH`** audités par `gemini-4-neon`
- `captures_cs/catalogue_captures_cs.html` & `manifest_captures_cs.json` — Catalogue HTML dynamique des **6 captures d'écran PNG** (`01..06`, incluant `06_atlas_3d_obsidian_asm.png`)
- `engine/daily_cs_factory_api.py` — Usine quotidienne 100 % API Gemini (`gemini-4-hydrogen` rédacteur + **double audit agressif indépendant `gemini-4-neon`**)
- `engine/build_atlas_asm_cs.py` — Extracteur 0-token A-S-M lecture seule depuis `SSPs_rédigé_json_copie/`
- `engine/enrich_atlas_asm_api.py` — Enrichisseur API Gemini Image (`PNG/GIF`) + scripts verbaux IML `Neon`
- `engine/generer_captures_cs.py` — Générateur Edge headless des 6 captures PNG + manifeste JSON
- `engine/build_master_pdf_api.py` — Compilateur du Socle Vial et du PDF Maître (`--render-only` disponible pour recompilation rapide sans réappel API)

## État global des chaînes parallèles 100 % API Gemini

- **Clinical Skills (`CS`)** : `18/18` stations `CORRIGE_VERT` + `3 731` cartes Atlas 3D `A-S-M`
- **SSPs (4 Agents parallèles)** : `231/248` SSPs disponibles & indexés (`3 948` fiches, SHA-256 Local + Drive) ; lot `174–177` en production API active
- **QCMs V2 (4 Agents parallèles)** : `788` items dans `index_qcm.json` (dont lot `Question_1393..1432` à `40/40 VERT` avec Section 4 IML + Section 5 Sourçage Bloquant + 4 contrôles 0-token)
