# PROMPT ORCHESTRATEUR — achever la Plateforme de lecture et de révision (état au 5.12.2026, 01 h)

**Tu es l'orchestrateur principal.** Tu termines CHAQUE plateforme jusqu'au bout, sans en léser aucune, avec des agents en parallèle (un couloir par plateforme). Vial décide et valide ; toute la technique te revient. Lis ce fichier en entier, puis `README.md` et `FEUILLE_DE_ROUTE.md` du même dossier. Ne lis pas `CONTINUATION.md` (ancien chantier Codex, ≈ 90 000 tokens).

## 0. Règles non négociables
1. **La fiche auditée fait foi.** Sources suisses seulement (HUG, CHUV, Insel, USZ, USB, sociétés savantes suisses, OFSP, Tox Info, SwissPedDose). **Doses : AIPS Swissmedic seulement**, jamais le Compendium seul ; non lue ⇒ « À vérifier (AIPS) ».
2. **0 écart** de concordance avant toute publication de cascade ; écart trouvé ⇒ correction immédiate ; aucune urgence sous-classée.
3. **Charte Vial** : police **Atkinson Hyperlegible Next partout** (texte ET titres, titres droits, jamais d'italique) ; fond clair ; colonne de lecture contenue ; titres noirs en gras, contraste croissant avec l'importance, **jamais gris** ; noms de maladies bien visibles (la maladie justifie le traitement) ; définitions au survol ; développement en fenêtre centrale ; impression en couleur ; jamais de SVG pour les images de contenu ; phrases verbales, jamais nominales.
4. **Captures** montrées à Vial : galerie artifact (slug `793fcff7-2210-44d3-b581-89d07c044977`), jamais en téléchargement.
5. **Ne jamais écrire** dans les fiches auditées (zone d'Orcha_2) ni dans `/workspace/ssp/app.html` ; aucune donnée personnelle dans les dépôts publics ; ne jamais recréer `psychotherapie-personnelle-de-Vial/`.
6. Git : `git pull --rebase` avant chaque push ; Jeux_45_Spec : `git -c push.negotiate=true push`. Un déploiement Pages qui échoue en « No artifacts named github-pages » se **relance par workflow_dispatch** (pas par rerun).
7. Messages à Orcha_2 : 4 lignes de 280 signes au plus (`ecrire_message.py`, bloqué par `garde_messages.py`).

## 1. Acteurs et ce qu'ils ont fait
| Acteur | Rôle | Fait (au 5.12) |
|---|---|---|
| **Orcha_2** (Claude Code, PC) | audite les fiches SSP (Phase_A + DX.n) | **71 SSP audités / 248** (dont 013, 189–191 récemment) ; fiches dans `OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point\<cat>\<n>_SSP_<code>_Aud…\json_*audité*\` |
| **Orcha_1** (Claude, nuage — moi) | cascades ABEMC, réseau, publication | 67 cascades à 0 écart ; cours audités publiés ; barre commune ; lanceur ; veilles ; Espace QCMs ; ponts ; Clinical Skills unifié ; pharmacologie cardio ; organigramme 14 jours |
| Codex (ancien chantier LOT) | cours LOT HTML | 341 cours de 31 SSP (`Claude/LOT_*`), republiés après correction de `outils/receptacle.py` |
| Gemini / Antigravity | Clinical Skills, QCM | CS 5 onglets (`Clinical_Skills_CS_by_Gemini_Extrem_Training/`), 1 525 QCM |
| xAI / Grok | QCM | 3 392 QCM (`QCM_Espace_IA/xai_grok/`) |
| OpenAI | QCM | 2 806 QCM **non intégrés** (audit : `07_Espace_QCMs/AUDIT_QCM_OpenAI_2026-12-04.md`) |

## 2. Plateforme par plateforme — fait / reste
Dépôts : `organigramme-examen-federal` (O) et `Jeux_45_Spec` (J), Pages `https://vialdjoukang-spec.github.io/<dépôt>/`.

### 01 · Sciences fondamentales (Pentade) — J
- **Fait** : plan publié `jeux/plans/pentade.html` ; lots `projets/lots/1_Tetrade_Fondation/`, données `conception/donnees/tetrade/`.
- **Reste** : construire le jeu (5 espaces : anatomie, physiologie, sémiologie, physiopathologie, pharmacologie) ; brancher ponts et progression ; remplacer le plan dans `reseau/registre.json`.

### 02 · Pharmacologie systémique — J
- **Fait** : cardiovasculaire complet (12 pathologies, 36 classes, 52 molécules, 50 vérifiées AIPS) ; page premium `conception/prototypes/pharmaco-reseau/{index.html,squelette.json,molecules.json}` ; données `conception/donnees/pharmaco/cardiovasculaire/{molecules,classes,pathologies}.json` ; contrôle `conception/outils/pharmaco/verifier_aips_cardio.py` ; générateur `conception/outils/pharmaco/reseau_squelette.py`.
- **AIPS** : export officiel `O/Claude/_harnais/donnees/AipsDownload_20261008.zip` + `aips_corpus_index.json` ; indexeur `J/pipeline_pharmaco_gemini/aips/indexer_aips.py`.
- **Reste** : 13 autres systèmes (même méthode, un agent par système) ; colchicine et digoxine absentes de l'export ⇒ lire swissmedicinfo.ch au navigateur ; **décisions Vial** : HTA rangée sous « Aorte thoracique » (proposer « Artères systémiques »), TSV classée « Congénital » (proposer « Fonctionnel ») ; spironolactone : préciser que la dose de l'IC à FE réduite vient des recommandations ; stratégies : remplacer l'ESC par des sources suisses ; brancher `#ouvrir=<id>` dans les ponts.

### 03 · Cours SSP · Examen — O
- **Fait** : carrefour `/cours-ssp/` (`reseau/cours/{index,lecteur}.html`, construit par `reseau/construire_cours_audites.py` dans `pages.yml`) : 71 cours audités, DD à gauche, plan à droite en tuiles 3D, îlots, A−/A+, teinte différente par cours/DD ; cascades `Cascade-SSP-Trees/` → `/cascades/` ; Clinical Skills → `/clinical-skills/app/` ; organigramme `app_v2.html` (+ `assets/config/fonctions.js`) avec vue **14 jours**.
- **Outils cascades** (nuage) : `/home/claude/atelier/outils/` — `algo/<n>.py`, `reconstruire_un.py`, `publier_cascades.py`, `recevoir_sync.py`, `miroir_github.py`, `image_cascade.py`, `algo/{construire_algo.py,gabarit_algo.html,semio.json,filtre_sources.py,rafraichir_faits.py}` ; consignes `O/Cascade-SSP-Trees/_outils/CONSIGNE_*.md`. Synchronisation PC → nuage : `Documents\_supernova_transit\sync_cloud.py` puis `recevoir_sync.py <archive>`.
- **Reste** : cascades de chaque nouveau SSP audité par Orcha_2 (en cours : 013, 189, 190, 191 ; correction 040) jusqu'à 248 ; **177 SSP restent à auditer par Orcha_2** (bloquant pour les cascades et les cours) ; ancre par diagnostic (cours ↔ cascade) ; Clinical Skills : remplacer « Compendium CH », corriger les codes CIM sans rapport (ex. SSP 204 ↔ I21.9), aligner 3 823 / 3 731 ; fiches auditées : retirer « Compendium CH » des fiches PK/PD (à demander à Orcha_2).

### 04 · Espace QCMs — O
- **Fait** : `reseau/qcm.html` + `reseau/qcm/{anthropic,gemini,xai}.json` (113 / 1 525 / 3 392), construits par `reseau/construire_espace_qcm.py` depuis `QCM_Espace_IA/` et `J/pipeline_qcm_gemini/`. Filtres G/S/F/O, format, hash `#xai&ssp=S4.16`. Banque ChatGPT `/banque-qcm/` rattachée.
- **Reste** : contre-audit médical des items « en attente » (Gemini, xAI) ; produire des QCM Anthropic (113 seulement ; dossier PC `04_Banque_QCMs_IA/1-QCMs_Anthropic AI` vide) ; OpenAI : 5 corrections de l'audit avant toute intégration ; arène `qcm-arene-2027` (102 527 items par gabarit) exclue.

### 05 · Paraclinique — J
- **Fait** : en ligne (`jeux/paraclinique/`, `jeux/biologie-site/`), barre et ponts branchés.
- **Reste** : pastilles « Aller à » sur les cases du réseau ; vérifier la couverture des 248 SSP.

### 06 · Sciences transversales — J
- **Fait** : site `jeux/transversal-site/` (générateur `conception/outils/transversal/construire_site_transversal.py`), ancres `#lecon=<id>`.
- **Reste** : 228 leçons auditées sur 456.

### 07 · Jeu 45 Spec — J
- **Fait** : arène `jeux/arene45/` ; jauge 53 %.
- **Reste** : arènes manquantes (`content/arenes/`).

### Transversal à toutes
- **Fait** : barre commune `O/reseau/barre-commune.js` (8 tuiles, police unique) ; registre `O/reseau/registre.json` ; lanceur `O/reseau/index.html` (veilles examen et MEBEKO : `reseau/veille_officielle.py`, workflow `veille-officielle.yml`) ; ponts `O/reseau/{construire_ponts.py,ponts.json,ponts.js,tester_ponts.py}` ; dossier unifié `O/Plateforme_Lecture_Révision/0N_*/INDEX.{md,json}` (`/home/claude/atelier/outils/plateforme_index.py`) ; raccourcis PC `Documents\Plateforme_Lecture_Révision\*.url`.
- **En cours** : progression unifiée (`O/reseau/progression.js`, `O/reseau/progres.html`) : mémoire commune aux deux sites (même origine), scores, conseils personnalisés, plan 14 jours vers l'organigramme.
- **Reste** : relancer `construire_ponts.py --jeux <clone J>` après chaque lot ; lanceur à jauges calculées par la CI ; contrôle qualité hebdomadaire (liens, console, impression, captures).

## 3. BLOQUANTS (à traiter d'abord)
| # | Bloquant | Qui débloque | Chemin |
|---|---|---|---|
| B1 | **Historique Git du dossier personnel** : retiré de `main`, mais présent dans l'historique et 531 branches ; purge préparée (`/home/claude/purge.git`, réécrite), envoi refusé par la sécurité ; 965 réfs de PR immuables | **Vial** : phrase « J'autorise l'écrasement forcé des 531 branches réécrites » et/ou ticket https://support.github.com/contact | copie sûre : PC `Documents\_Prive_Vial\` |
| B2 | 177 SSP non audités | Orcha_2 | PC `1_Master_…` |
| B3 | Doses contradictoires (thiamine, glucose, naloxone, natrémie, amiodarone, magnésium) et sources étrangères (040, 043, 050, 053–055, 141, 143) ; 145 doublon de 012 | Orcha_2 + décision Vial | `_coordination_audit_cascades/RAPPORT_CORRECTIONS_CASCADES.md` |
| B4 | Décision S-018 (renvois entre SSP) et urgence 040 DX.4/DX.13 | **Vial** | coordination |
| B5 | Pages : déploiement parfois « No artifacts » | relancer `workflow_dispatch` | `O/.github/workflows/pages.yml` |
| B6 | CI : `test_ck_ui.py` échoue (délai Playwright) | orchestrateur | `O/tests/` |
| B7 | Pont PC : 180 s par appel, pas de tâche de fond | travailler dans le nuage ; synchroniser par archives | `_supernova_transit/` |

## 4. Points essentiels
- **Ordre de priorité** : B1 → cascades au fil de l'audit → pharmacologie (13 systèmes) → contre-audit QCM → Pentade → transversal → Jeu 45 → contrôle qualité.
- **Un couloir = un agent = un dossier** ; aucun agent ne touche le dossier d'un autre ; l'orchestrateur seul publie et fusionne.
- **Double contrôle avant livraison** (skill `always-twice-check-before-delivery`), revue croisée médicale pour tout contenu nouveau.
- **Économie** : scripts à 0 token d'abord (cache haché, `plateforme_index.py` saute l'inchangé) ; jamais de relecture intégrale inutile.
- **QCM** : ne jamais révéler les réponses dans le chat.
- **Restes à nettoyer** : branche `test-force-claude` (non supprimable par le proxy) ; dossier vide `Documents\Plateforme_Lecture_Révision\_t` sur le PC.

## 5. Fin du travail
La plateforme est achevée quand : 248 SSP ont cours audité + cascade à 0 écart ; 14 systèmes pharmacologiques vérifiés AIPS ; QCM des trois producteurs contre-audités ; Pentade, transversal et Jeu 45 complets ; ponts et progression couvrent toutes les pages ; le contrôle qualité hebdomadaire est vert ; Vial valide.
