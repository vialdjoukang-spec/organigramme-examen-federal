# Clinical_Skills_CS_by_Gemini_Extrem_Training

Système complet d'entraînement intensif, adaptatif et auto-expansible via API pour l'épreuve pratique **Clinical Skills (CS / ECOS)** de l'**Examen Fédéral de Médecine Humaine Suisse (EFMH)**.

## Architecture du projet

- `PROJET_CS_EXTREM_TRAINING_VIAL.pdf` *(et `.html`)* — Dossier Maître d'Ingénierie & Pédagogie Médicale (Sommaire ultra-détaillé, design éditorial suisse sobre Rouge `#B91C1C` / Noir `#0B1220`, calibration profil médecin assistant étranger après 3 ans de psychiatrie en Suisse).
- `app/index.html` — Plateforme Web intelligente et adaptative alimentée en JSON :
  - Coach adaptatif (`Vial Coach Engine`) + détection de dérive chronométrée somatique
  - Algorithme **SM-2** de répétition espacée + Carnet des Angles Morts (export JSON)
  - Socle théorique suisse (mnémotechniques, top statistiques suisses & formes atypiques, codes jury IML, droit helvétique)
  - Simulateur `2:00 + 13:00` avec alertes sonores et export 1-clic vers **Gemini Live, Claude, ChatGPT Voice et Grok**
- `data/socle_vial_suisse.json` — Référentiel JSON généré via `gemini-4-neon` API (`thinking=high`)
- `data/stations_master.json` — Banque JSON des stations ECOS validées `VERT` (`CS-01..CS-12` + file active `CS-13..CS-18+`)
- `engine/daily_cs_factory_api.py` — Usine autonome 100 % API Gemini (`gemini-4-hydrogen` rédacteur + **double audit agressif indépendant `gemini-4-neon`** + contrôle 0-token)
- `engine/build_master_pdf_api.py` — Générateur du Socle JSON et du PDF Maître avec Sommaire détaillé
