---
name: official-and-cs-conformity-checker
description: Blocking IML Berne CS conformity & zero-spoiler checker for all agents producing or rendering Clinical Skills stations and frontends.
---

# Official and CS Conformity Checker (BLOQUANT)

Ce skill est **BLOQUANT** pour tous les agents produisant, auditant, compilant ou affichant des stations **Clinical Skills (CS — EFMH Suisse / IML Berne)**. Aucune station ni aucune vue d'exercice ne doit être publiée si l'un des 4 contrôles ci-dessous échoue.

## 1. Règle d'Étiquetage Zéro-Spoiler (`Station numéro_xxx`)
- Dans **toutes** les vues d'exercice tant que la station est verrouillée (`!unlockedStations.has(st.id)`), l'interface et les listes de navigation (`3. Épreuves Blanches`, barre latérale et en-tête de `4. Simulateur`, recommandations du `1. Coach`) doivent **UNIQUEMENT** afficher :
  `Station numéro_XXX` (format zéro-rempli sur 3 chiffres minimum, ex. `Station numéro_001`).
- **INTERDICTION ABSOLUE** d'afficher avant la fin de l'exercice :
  - la discipline / spécialité (`specialite`, ex. Cardiologie, Gynécologie, Chirurgie, Psychiatrie, Pédiatrie, etc.),
  - le diagnostic / titre réel (`titre`),
  - le code ou titre SSP (`ssp_code`, `ssp_titre`),
  - un extrait clinique orienté ou le motif résumé (`getBlindMotif`).

## 2. Étanchéité de la Consigne Porte (`consigne_candidat`)
- `consigne_candidat.contexte`, `consigne_candidat.donnees_initiales` et `consigne_candidat.taches_exactes` ne doivent **JAMAIS** révéler :
  1. le diagnostic (`titre`) ni ses mots-clés pathognomoniques ;
  2. la spécialité ou discipline médicale (interdiction stricte des termes `cardiologie`, `chirurgicales`, `gynécologiques`, `obstétricales`, `psychiatriques`, `pédiatriques`, `neurologiques`, `neurochirurgie`, `pneumologie`, `urologiques`, `orthopédiques`, `traumatologie`, `ORL`, `ophtalmologie`, `endocrinologie`, `diabétologie`, `gériatrie`, `dermatologie`, `rhumatologie`, `hématologie`, `néphrologie`, `gastro-entérologie`, `hépatologie`, `infectiologie`, `oncologie`, etc.).
- Les lieux de soins dans `contexte` doivent rester **strictement neutres** :
  - `Service des urgences d'un hôpital cantonal`
  - `Cabinet médical de premier recours`
  - `Permanence médicale urbaine`
  - `Policlinique hospitalière générale`

## 3. Déblocage Strictement Différé (`Terminer l'exercice & Débloquer Solutions`)
- La **spécialité**, le **diagnostic (`titre`)**, le **code SSP**, la **grille IML**, la **synthèse suisse** et les **prompts complets (`Prompts 4 IA`)** contenant le script PS / status / grille ne doivent être visibles à l'écran **QU'À LA TOUTE FIN**, une fois que le candidat clique sur `Terminer l'exercice & Débloquer Solutions` (ou à l'expiration du chrono `13:00`).
- En mode verrouillé, l'onglet `Prompts 4 IA` ne doit afficher aucune donnée du patient standardisé, du status ou de la spécialité à l'écran (copie presse-papiers aveugle uniquement).

## 4. Contrôle Bloquant Obligatoire des Agents (`ROUGE` si fuite)
- Avant toute publication dans `data/stations_master.json`, `engine/engine_cs_4workers_api.py` exécute automatiquement :
  1. Le filtre déterministe 0-token `check_station_conformity(st, sid)` issu de `engine/audit_cs_conformity.py`.
  2. L'audit adversarial `gemini-4-neon` vérifiant l'absence totale de spoiler discipline ou diagnostic dans `consigne_candidat`.
- Tout build ou déploiement doit réussir :
  ```bash
  python engine/audit_cs_conformity.py --audit-only
  ```
  Un code de sortie non nul (`exit 1`) **bloque** la mise en ligne.
