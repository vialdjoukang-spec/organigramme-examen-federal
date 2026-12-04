# Plateforme de lecture et de révision — état des lieux au 4 décembre 2026

> Ce document décrit, pour la postérité, la plateforme qui prépare Vial à l'examen fédéral suisse de médecine humaine : ce qui existe, où cela se trouve, comment cela se fabrique et ce qui reste à faire. Il est rédigé par Orcha_1 (Claude, Cowork). Signature : AAI (Anthropic AI).

**Porte d'entrée :** https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/index.html — le fichier `index.html` de ce dossier y conduit directement.

## 0. Le dossier unifié : tous les JSON, plateforme par plateforme
Chaque sous-dossier de ce dossier correspond à un onglet, dans l'ordre de la barre ; son `INDEX.md` ouvre chaque dossier de données sur GitHub et son `INDEX.json` liste chaque fichier (chemin, taille, empreinte, lien direct). Les fichiers restent dans leur dépôt d'origine ; `plateforme_index.py` régénère les index et saute les plateformes inchangées.

| Sous-dossier | JSON indexés |
|---|---|
| [01_Sciences_fondamentales_Pentade](01_Sciences_fondamentales_Pentade/INDEX.md) | 607 |
| [02_Pharmacologie_systemique](02_Pharmacologie_systemique/INDEX.md) | 49 |
| [03_Cours_SSP_Examen](03_Cours_SSP_Examen/INDEX.md) — fiches, cascades et Clinical Skills | 1 998 |
| [04_Paraclinique](04_Paraclinique/INDEX.md) | 1 843 |
| [05_Sciences_transversales](05_Sciences_transversales/INDEX.md) | 704 |
| [06_Jeu_45_Spec](06_Jeu_45_Spec/INDEX.md) | 4 973 |
| [07_Espace_QCMs](07_Espace_QCMs/INDEX.md) — Anthropic, Gemini, xAI | 1 123 |

## 0 bis. Ce qui manque à chaque plateforme pour être opérationnelle (4 décembre 2026, 22 h)
Une plateforme est **opérationnelle** quand sa page s'ouvre en ligne, que son contenu est complet pour le périmètre de l'examen, qu'il est audité sur sources suisses et qu'un dépôt de JSON la met à jour seul.

| Plateforme | En ligne | Ce qui manque |
|---|---|---|
| 🧬 Pentade | plan seulement | Le jeu n'existe pas encore ; les lots `1_Tetrade_Fondation` attendent un moteur de rendu. |
| 💊 Pharmacologie | squelette (1 350 nœuds) | Environ 1 180 nœuds restent « à produire » ; chaque nom et chaque dose doivent être vérifiés dans l'AIPS. |
| 🩺 Cours SSP | 71 cours audités (`/cours-ssp/`, 1 235 fichiers) · cascades · Clinical Skills · organigramme | Audit du SSP 013 et des SSP 147–248 (Orcha_2), puis leurs cascades ; lien cascade → page de cours ; Clinical Skills : contre-audit médical (voir plus bas). |
| 📝 Espace QCMs | oui (Anthropic 113, Gemini 1 525, xAI 3 392) | Contre-audit des items Gemini et xAI « en attente » ; Anthropic : 113 items seulement (le dossier PC `1-QCMs_Anthropic AI` est vide). |
| 🔬 Paraclinique | oui | Vérifier la couverture des 248 SSP et l'alimentation automatique de la Biologie. |
| ⚖️ Transversal | oui | 228 leçons auditées sur 456. |
| 🎮 Jeu 45 Spec | oui | Jauge à 53 % ; arènes manquantes. |

**Clinical Skills** (copié du PC le 4.12, 167 fichiers, journaux exclus car ils contenaient des chemins personnels) : 5 onglets, 0 erreur console, 0 ressource cassée. Défauts relevés : les fiches Atlas citent « Compendium CH » comme source (règle : AIPS Swissmedic seulement) ; le compteur annonce 3 823 pathologies et le README 3 731 ; des fiches Atlas associent un SSP et un code CIM sans rapport (ex. SSP 204 « Promotion d'un mode de vie sain » ↔ I21.9).
**Arène QCM 2027** (`qcm-arene-2027`, 102 527 items) : ses questions sont produites par gabarit, sans vignette clinique ; elle n'entre pas dans l'Espace QCMs.

## 1. Le but
La plateforme réunit en un seul réseau tout ce que Vial lit et révise : les cours SSP et leurs cascades décisionnelles, les sciences fondamentales, la paraclinique, la pharmacologie, les sciences transversales et le jeu des 45 spécialités. Chaque page porte la même barre de navigation, si bien qu'on passe d'une plateforme à l'autre sans chercher.

## 2. L'architecture
- **Deux dépôts GitHub** portent le contenu : `organigramme-examen-federal` (SSP, cascades, application d'organisation, réseau) et `Jeux_45_Spec` (Pentade, Paraclinique, Biologie, Pharmacologie, Sciences transversales, Arena 45).
- **GitHub Pages** publie chaque dépôt : `vialdjoukang-spec.github.io/organigramme-examen-federal/` et `vialdjoukang-spec.github.io/Jeux_45_Spec/`. Les workflows `pages.yml` et `site.yml` choisissent ce qui est publié.
- **La barre commune** (`reseau/barre-commune.js`) se pose sur une page par une seule ligne de script. Elle lit ses onglets dans **le registre** (`reseau/registre.json`). Pour ajouter, renommer ou déplacer un onglet, on modifie le registre seulement.
- **Les données restent en place** dans leur dépôt : la barre relie les pages, elle ne copie aucun contenu. La base de pharmacologie (pipeline Gemini, export AIPS de Swissmedic) est conservée telle quelle.

## 2 bis. Ponts entre plateformes (4 décembre 2026)
- **Le but :** depuis un diagnostic ou un SSP lu n'importe où, le lecteur saute au cours, à la cascade, aux QCM, à la pharmacologie, à la paraclinique, à la biologie, à l'atlas Clinical Skills ou à la leçon transversale qui en parlent.
- **L'index :** `reseau/construire_ponts.py` (0 token) écrit `reseau/ponts.json`. Il relie 248 SSP et 1462 diagnostics (nom sans accent ni casse, code CIM quand la fiche le donne). Un diagnostic n'entre que s'il relie au moins deux plateformes, et une URL n'entre que si sa page existe dans le site construit (`--http` vérifie en plus chaque page en ligne). Le script saute tout seul quand ses sources n'ont pas changé.
- **La pastille :** `reseau/ponts.js` se branche par une ligne, après la barre commune. Il repère les noms (correspondance la plus longue d'abord) et les codes SSP, les souligne en pointillé et ouvre au survol (ou au toucher) la pastille « Aller à ». Sur les pages de QCM, il ne marque que la correction (`data-zone`), pour ne jamais souffler la réponse.
- **Pages branchées :** toutes les cascades (injection au déploiement dans `pages.yml`), `reseau/qcm.html` (lien vers la cascade du SSP de la question ; hash `#gemini&q=mot` ou `#xai&ssp=S4.16`), Pentade, Paraclinique, Biologie, Sciences transversales (`#lecon=<id>`), plan Pharmacologie et corrections de l'Arène 45. Le réseau `pharmaco-reseau` reste à brancher par son agent (il lit déjà `#ouvrir=<id>`).
- **Relancer :** `python3 reseau/construire_ponts.py --jeux <clone propre de Jeux_45_Spec>`, puis `python3 reseau/tester_ponts.py --http 120` après le déploiement.

## 2 ter. Progression unifiée (5 décembre 2026)
Une seule mémoire de progression sert toutes les plateformes, sans serveur : les deux sites GitHub Pages partagent l'origine `vialdjoukang-spec.github.io`, donc le même IndexedDB et le même localStorage.
- **Module** : `reseau/progression.js`, chargé partout par `barre-commune.js` (une ligne suffit ailleurs). Stockage IndexedDB `vialprog` + miroir localStorage `vialprog-etat`, horodaté Europe/Zurich. Le préfixe n'est pas `orga-` : l'export, l'import et la restauration de l'organigramme n'y touchent jamais.
- **API** : `VialProg.lu(plateforme, id, ssp, secondes)`, `VialProg.score(source, id, ssp, juste)`, `VialProg.etat()`, plus `section`, `cascade`, `exporter`, `importer`, `conseils`, `plan14`.
- **Enregistré automatiquement** : temps de lecture réel par page (onglet visible et activité dans les 5 dernières minutes) ; parties vues dans le lecteur de cours (≥ 3 s dans la bande de lecture) ; réponses de l'Espace QCMs, des vignettes des cours et de l'arène 45 ; cascades menées jusqu'à une conclusion (vue A ou carte jouée).
- **Organigramme** : `progression.js` est chargé en tête de `app_v2.html` ; à son ouverture, chaque journée où un cours audité a été lu ≥ 5 min devient une séance « Cours CK » accomplie (`vp-<SSP>-<date>`), ce qui alimente « SSP couverts » ; le plan de 14 jours s'ajoute en séances non accomplies. Rien n'est écrit si `orga-ef` n'existe pas encore ; une séance supprimée n'est jamais recréée. Un bloc « Conseils du jour » s'affiche sous les indicateurs.
- **Tableau de bord** : `reseau/progres.html` (couverture G/S/F/O et grille des 248 SSP, lecture sur 14 jours, scores par SSP et producteur, SSP faibles, conseils R1–R7, plan de 14 jours, export/import). Accès : pastille 📈 de la tuile Lanceur dans la barre commune et bouton « Ma progression » du lanceur.
- **Encarts** : jauge par carte du lanceur, barre de progression du SSP dans le lecteur, score cumulé par SSP dans l'Espace QCMs, conseils du jour dans l'organigramme.
- **Index léger** : `reseau/construire_index_progression.py` produit `progression-index.json` (248 SSP : titres, cascades, QCM par producteur, fichiers de cours) au déploiement.
- **Contrôle** : `python3 reseau/tester_progression.py [--base /tmp/site]` (lecture → QCM → cascade → arène 45 → tableau de bord → conseil → cours → organigramme ; captures 1440 et 390 px).
- **Limites** : la mémoire vit dans un seul navigateur (exporter chaque semaine) ; les QCM Anthropic n'ont pas de code SSP exploitable ; la banque ChatGPT, Clinical Skills et les pages de Jeux_45_Spec autres que l'arène n'enregistrent que le temps de lecture.

## 3. Les six plateformes
| Onglet | Adresse publiée | Dépôt et données | État |
|---|---|---|---|
| SSP | `organigramme-examen-federal/cascades/` (+ application `/`, banque QCM `/banque-qcm/`) | fiches auditées `1_Master_EFMH_Situations_Starting_Point/**/json_*audité*/`, cascades `Cascade-SSP-Trees/` | en ligne |
| Sciences fondamentales (Pentade) | `Jeux_45_Spec/jeux/plans/pentade.html` | `projets/lots/1_Tetrade_Fondation/`, `conception/donnees/tetrade/` | plan publié, jeu en construction |
| Paraclinique | `Jeux_45_Spec/jeux/paraclinique/` (+ Biologie `/jeux/biologie-site/`) | `projets/lots/2_Paraclinique/` | en ligne |
| Pharmacologie | `Jeux_45_Spec/jeux/plans/pharmacologie.html` | `pipeline_pharmaco_gemini/`, `conception/donnees/pharmaco/` | plan publié, pages en construction |
| Sciences transversales | `Jeux_45_Spec/jeux/transversal-site/` | `conception/donnees/tetrade/transversales/lecons/` (228 leçons auditées) | en ligne |
| Jeu 45 Spec | `Jeux_45_Spec/jeux/arene45/` | `projets/lots/4_Jeux_45_Spec/`, `content/arenes/` | en ligne |

## 4. Les cascades SSP : comment elles se fabriquent
- **La fiche auditée fait foi.** Orcha_2 (Claude Code) audite les fiches de chaque SSP ; Orcha_1 traduit ces fiches, mot pour mot sur les chiffres, en une cascade et un algorithme. Les sources sont suisses exclusivement.
- **Chaîne :** fiches auditées → squelette (`passation_orcha1.py`) → cascade et algorithme ABEMC (`algo/reconstruire_un.py`) → contrôle bloquant `concordance_cascade_fiches.py` (toujours sans numéro, 0 écart exigé) → publication (`publier_cascades.py`) sur le PC, dans `Cascade-SSP-Trees/` et sur Pages.
- **ABEMC** (Algorithme Binaire Étagé en Moyeu et Couloirs) : l'étage É1 écarte les urgences vitales, le moyeu É2 oriente, quatre quadrants É3 tranchent ; chaque question se répond par oui ou non, et chaque conclusion renvoie au cours (« → À lire dans le SSP : DX.n »).
- **Survol sémiologique :** 359 termes (purpura, stridor, vitropression…) se définissent au survol, à partir de `algo/semio.json`, nourri en partie par la base sémiologique de la Pentade. L'impression garde la couleur et ajoute le glossaire des termes de la carte.
- **Gardes-fous :** une porte de skills médicaux bloque toute écriture sans chargement préalable ; aucune urgence ne peut être sous-classée par rapport à sa fiche ; un filtre retire des cascades toute source non suisse.
- **Chiffres au 4 décembre 2026 :** 67 SSP audités ont leur cascade (001–012, 014–034, 040–063, 137–146), 1 280 nœuds, **0 écart**. Restent à faire dès la fin de leur audit : 013, 035–039, 064–136, 147–248.

## 5. La coordination entre les deux orchestrateurs
- Orcha_1 et Orcha_2 sont des collaborateurs : aucun ne dirige l'autre. Chacun écrit seulement dans sa zone.
- Le canal unique est `_coordination_audit_cascades/Cowork - Claude Code - coordination.md`. Un message tient en 4 lignes de 280 signes au plus : `garde_messages.py` bloque au-delà et `ecrire_message.py` refuse d'écrire plus. L'historique est archivé dans `_archives_coordination/`.
- Le rapport des corrections tient en une page de quatre champs : `RAPPORT_CORRECTIONS_CASCADES.md`.

## 6. La synchronisation PC ⇄ nuage ⇄ GitHub
- Le PC (`OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point`) reste la source des fiches. `sync_cloud.py` n'envoie que les fichiers modifiés ; le nuage lance alors la concordance en 9 secondes, contre plus de 180 sur le PC.
- Le dossier `1_Master_EFMH_Situations_Starting_Point/` de ce dépôt en est le miroir de nom identique (`miroir_github.py`) ; `CHEMIN_GITHUB.md`, sur le PC, en donne l'adresse.

## 7. Ce qui reste à faire
1. Construire les cascades des SSP au fil de l'audit (183 SSP).
2. Publier les vraies pages de la Pentade et de la Pharmacologie à la place de leurs plans.
3. Harmoniser les doses d'urgence qui se contredisent entre fiches (thiamine, glucose, naloxone, correction de la natrémie) sur une source suisse unique.
4. Remplacer les sources non suisses encore présentes dans certaines fiches.
5. Trancher les renvois entre SSP (S-018) : garder le renvoi ou donner à chaque SSP sa propre fiche.

## 8. Ajouter une page au réseau
1. Insérer en tête de `<body>` : `<script src="https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/barre-commune.js" defer></script>`.
2. Pour un nouvel onglet, ajouter une entrée dans `reseau/registre.json` (id, onglet, titre, page, dépôt, données, état).
3. Vérifier que le workflow Pages du dépôt publie bien la page.
4. Pour les ponts, ajouter après la barre : `<script src="https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/ponts.js" defer></script>` (avec `data-zone="#correction"` sur une page de questions).
