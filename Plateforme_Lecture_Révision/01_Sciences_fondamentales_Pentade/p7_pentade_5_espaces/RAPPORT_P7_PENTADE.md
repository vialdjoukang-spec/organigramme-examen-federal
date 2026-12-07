# Rapport P7 — Application Opérationnelle Pentade (5 Espaces)

**Agent :** `c1-p7-pentade` (Comité 1 — Priorité P7)  
**Couloir livré :** `Plateforme_Lecture_Révision/01_Sciences_fondamentales_Pentade/p7_pentade_5_espaces/`  
**Statut :** **VERT — `tester_pentade_p7.py` EXIT 0 (38/38 contrôles PASS, `node --check` EXIT 0)**

---

## 1. Architecture des livrables

| Fichier | Rôle | Taille / Chiffres |
|---|---|---|
| `build_pentade_bundle.py` | Compilateur déterministe (0 token) depuis `Jeux_45_Spec` (lecture seule) | Génère `pentade-data.json` + `registre_pentade_ready.json` |
| `pentade_site/index.html` | Interface autonome 5 espaces (Charte Réseau Claude/Vial, `Atkinson Hyperlegible Next`, 0 SVG, 0 italique) | Intègre `barre-commune.js`, `progression.js`, `ponts.js`, `.aide-btn` / `.aide-box`, `<model-viewer>` |
| `pentade_site/pentade-app.js` | Moteur UI + 18 courbes physiologiques `<canvas>` (équations `fenetres.js`) + mode Pratique `VialProg.score` | `node --check` EXIT 0 |
| `pentade_site/pentade-data.json` | Données consolidées des 5 espaces | **657 887 octets**, **14 systèmes**, **124 organes**, **18 courbes**, **12 lentilles**, **82 items Pratique**, **210 termes glossaire** |
| `registre_pentade_ready.json` | Patch prêt à appliquer dans `reseau/registre.json` lors de la mise en ligne | Passe `pentade` de `jeux/plans/pentade.html` vers `jeux/pentade/` |
| `tester_pentade_p7.py` | Suite de tests automatisés bloquants | **38/38 PASS — EXIT 0** |

---

## 2. Les 5 Espaces de la Pentade

1. **1. Anatomie** : 14 systèmes → 124 organes ordonnés de haut en bas avec renvois `LIENS` explicites sans doublon d'organe partagé (`Circulation pulmonaire`, `Pharynx`, `Thymus`, `Larynx`), 6 volets (`Macroscopie · Microscopie · Vascularisation · Innervation · Rapports et projections · Embryologie et variantes`) et visualiseur 3D `<model-viewer>` (`corps.glb` BodyParts3D + repères cliniques et radio-anatomie).
2. **2. Physiologie** : 5 volets du simple au complexe + atelier de **18 courbes physiologiques calculées sur `<canvas>` HTML5** reprenant les équations de `fenetres.js` (`odc, hh, alveolaire, gazometrie, spiro, wiggers, pv, starling, ecg, pa, hemodyn, starling_cap, do2, bernoulli, ips, voies_centrales, compliance, vq`) en unités suisses (`kPa` pour les gaz, `mmHg` pour la PA, préréglage altitude La Chaux-de-Fonds `1000 m` / `90 kPa`).
3. **3. Sémiologie** : Temps d'examen IPPA, signes typiques vs **atypiques en rouge** (`#c42b2b`), infobulles 4 rubriques (`Définition · Pourquoi · Confusion possible · À retenir`), lecteur audio pour les sons d'auscultation (`sons.json`).
4. **4. Physiopathologie** : Dépliage progressif vers les **4 paliers** (`Très fréquentes · Fréquentes · Urgences · Pièges (rares)`) → pathologies rédigées avec bilan par visée et prise en charge suisse.
5. **5. Pharmacologie** : 5e pilier de la Pentade — **29 classes thérapeutiques** couvrant les 14 systèmes, cibles moléculaires, grille **VIT-DIT-CAFé**, spécialités suisses **AIPS Swissmedic** et pont direct `#ouvrir=<id>` vers `https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/pharmaco-reseau/`.

### Fonctions transverses & Charte Réseau
- **12 lentilles cliniques** (`PED, GER, GYN, CHI, PSY, URG, ONC, IMG, PAT, REA, VOY, PHA`) issues de `conception/outils/transversales.py`.
- **Onglets Théorie / Pratique** : 82 questions de rappel actif (physiopathologie, signes atypiques, pharmacologie suisse) enregistrant les scores dans `VialProg.score("pentade", ...)` + suivi temps de lecture `VialProg.lu("pentade", ...)`.
- **Double recherche insensible aux accents** : `Mode Organe` (filtre des 124 organes) et `Mode Notion-Pathologie` (plein texte sur les 5 espaces + glossaire).
- **Verrous visuels respectés** : `Atkinson Hyperlegible Next` partout, titres noirs gras droits, **0 `<svg>`**, **0 `<i>`/`<em>`/`font-style: italic`**, connecteurs orthogonaux en bus (jamais de Bézier), cases rectangulaires `<= 45` car., bouton **`↺`** (clic = repli sélectif, double-clic = repli global), bouton **`? Mode d'emploi`** (`.aide-btn` + `.aide-box`).

---

## 3. Procédure de publication dans `Jeux_45_Spec/jeux/pentade/`

Lorsque l'orchestrateur validera la publication sur GitHub Pages :
1. Copier le dossier `pentade_site/` (`index.html`, `pentade-app.js`, `pentade-data.json`) vers `Jeux_45_Spec/jeux/pentade/`.
2. Appliquer l'entrée `entree_mise_a_jour` de `registre_pentade_ready.json` dans `organigramme-examen-federal/reseau/registre.json` (et mettre à jour `SECOURS` dans `barre-commune.js` pour pointer `pentade` vers `https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/pentade/`).
3. Vérifier en local (`python tester_pentade_p7.py`) puis publier dans les dépôts dédiés.
