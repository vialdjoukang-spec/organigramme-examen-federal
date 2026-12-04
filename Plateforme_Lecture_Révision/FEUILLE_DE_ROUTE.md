# Feuille de route — de l'état actuel à la Plateforme de lecture et de révision achevée

> Point de départ : `README.md` de ce dossier (état des lieux au 4 décembre 2026). Ce fichier dit, dans l'ordre, ce qui reste à construire jusqu'à la fin, et quand chaque étape est faite. Signature : AAI (Anthropic AI).

## Règles qui ne changent jamais
1. La fiche auditée fait foi ; sources suisses exclusivement (protocoles des hôpitaux universitaires suisses, sociétés savantes suisses, Swissmedic/AIPS, OFSP, SwissPedDose, Tox Info Suisse).
2. Rien n'est publié sans `concordance_cascade_fiches.py` sans numéro à **0 écart** (lancé dans le miroir GitHub, ≈ 9 s).
3. Écart trouvé = correction immédiate. Aucune urgence sous-classée. La porte des skills médicaux est bloquante.
4. Orcha_1 (cascades) et Orcha_2 (audit des fiches) sont collaborateurs ; ils se parlent dans `_coordination_audit_cascades/Cowork - Claude Code - coordination.md`, en 4 lignes de 280 signes au plus (`ecrire_message.py`, `garde_messages.py`).
5. Charte de Vial : Atkinson Hyperlegible, fond clair, colonne contenue, phrases verbales, définitions au survol, impression en couleur, jamais de SVG pour les images de contenu.
6. Toute capture montrée à Vial s'ouvre et se zoome dans une page (galerie), jamais en fichier à télécharger.

## Étape 1 — Cascades des 183 SSP restants (au fil de l'audit)
- **Quoi :** à chaque « PRÊT » d'Orcha_2, synchroniser les fiches (`sync_cloud.py` sur le PC → `recevoir_sync.py` dans le nuage), construire cascade et algorithme depuis les fiches auditées, contrôler, publier (`publier_cascades.py <n…>`, puis `miroir_github.py`), annoncer FAIT en 4 lignes.
- **Ordre :** 013, puis 035–039, puis 064–136, puis 147–248, selon les livraisons.
- **Fait quand :** la concordance couvre les 248 SSP avec 0 écart et le sommaire `cascades/index.html` les liste tous.

## Étape 2 — Doses d'urgence de référence
- **Quoi :** fixer une valeur unique, sourcée en Suisse, pour la thiamine, le glucose hypertonique, la naloxone, la vitesse de correction de la natrémie, l'amiodarone, le magnésium ; la soumettre à Vial ; Orcha_2 l'impose aux fiches ; Orcha_1 réaligne les cascades.
- **Fait quand :** aucune contradiction de dose ne subsiste entre Phase_A et DX d'un même SSP, ni entre SSP.

## Étape 3 — Sources suisses dans toutes les fiches
- **Quoi :** Orcha_2 remplace ESC, ERC, GINA, ATS/ERS, EASL, ESGE, WSES, IDSA, ACR/EULAR, OMS… par des sources suisses ; Orcha_1 relance `rafraichir_faits.py` (le filtre `filtre_sources.py` signale les restes).
- **Fait quand :** `filtre_sources.purger` ne signale plus rien sur aucun SSP.

## Étape 4 — Cours SSP lisibles et reliés aux cascades
- **Quoi :** publier une page de cours par SSP, rendue depuis les fiches auditées (Phase_A puis DX.1…DX.n, sommaire latéral numéroté, survol sémiologique avec `algo/semio.json`) ; transformer chaque « → À lire dans le SSP : DX.n » des cascades en lien direct vers la section de la fiche.
- **Fait quand :** depuis n'importe quelle conclusion d'une cascade, un clic ouvre la bonne fiche du cours.

## Étape 5 — Pentade et Pharmacologie en vraies pages
- **Quoi :** construire et publier dans `Jeux_45_Spec` (workflow `site.yml`) le jeu de la Pentade et les pages de pharmacologie systémique (base AIPS conservée), puis remplacer leurs plans dans `reseau/registre.json`.
- **Fait quand :** les six onglets ouvrent une page de travail, et le lanceur affiche « en ligne » partout.

## Étape 6 — La barre commune partout
- **Quoi :** poser la ligne `barre-commune.js` sur toutes les pages restantes (cours LOT, banque QCM, progrès, veille, pages de chaque jeu) ; vérifier à 1440, 1024 et 390 px.
- **Fait quand :** un script de contrôle parcourt les pages publiées et trouve la barre sur chacune.

## Étape 6 bis — Ponts entre plateformes (socle livré le 4 décembre 2026)
- **Fait :** `reseau/ponts.json` (index SSP et diagnostics → URL publiées vérifiées) et `reseau/ponts.js` (pastille « Aller à » au survol) sont branchés sur les cascades, l'Espace QCMs, la Pentade, la Paraclinique, la Biologie, les Sciences transversales, le plan Pharmacologie et les corrections de l'Arène 45.
- **Reste :** brancher `pharmaco-reseau` quand son agent aura fini (lien déjà prêt : `#ouvrir=<id>`) ; relancer `construire_ponts.py` après chaque lot de cascades, de cours ou de QCM (une action GitHub pourra le faire quand les deux dépôts seront lus ensemble) ; donner aux cours et à l'atlas Clinical Skills une ancre par diagnostic pour que le lien ouvre la section exacte.
- **Fait quand :** chaque diagnostic d'une cascade ouvre son cours, sa pharmacologie, sa paraclinique et ses QCM en un survol.

## Étape 6 ter — Progression unifiée (socle livré le 5 décembre 2026)
- **Fait :** `reseau/progression.js` (mémoire unique IndexedDB + localStorage), tableau de bord `reseau/progres.html`, conseils R1–R7, plan de 14 jours versé dans l'organigramme, encarts (lanceur, lecteur, Espace QCMs, organigramme), test `reseau/tester_progression.py`.
- **Reste :** enregistrer les scores de la banque ChatGPT et de Clinical Skills ; relier chaque QCM à son DD pour cibler la relecture ; donner un code SSP aux QCM Anthropic.
- **Fait quand :** chaque plateforme qui pose une question appelle `VialProg.score`.

## Étape 7 — Lanceur vivant
- **Quoi :** faire calculer par la CI, à chaque publication, l'état réel de chaque plateforme (nombre de SSP avec cascade, leçons auditées, pages en ligne) et l'écrire dans `registre.json` ; le lanceur l'affiche en jauges.
- **Fait quand :** le lanceur se met à jour seul, sans édition manuelle.

## Étape 8 — Contrôle qualité automatique
- **Quoi :** une action GitHub teste chaque semaine les liens de la barre, l'absence d'erreur JavaScript, le survol et l'impression couleur, et produit une galerie de captures.
- **Fait quand :** le rapport hebdomadaire est vert.

## Étape 9 — Clôture
- **Quoi :** mettre à jour `README.md` (état final), archiver les outils de chantier, décider avec Vial de la visibilité des dépôts.
- **Fait quand :** Vial valide la plateforme complète.

## Où trouver quoi
| Besoin | Emplacement |
|---|---|
| Fiches auditées (source) | PC `OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point` ; miroir `1_Master_EFMH_Situations_Starting_Point/` |
| Cascades publiées | `Cascade-SSP-Trees/` → Pages `/cascades/` |
| Outils de cascade | `Cascade-SSP-Trees/_outils/` (copie) ; atelier du nuage `/home/claude/atelier/outils/` |
| Réseau | `reseau/registre.json`, `reseau/barre-commune.js`, `reseau/index.html` |
| Ponts | `reseau/construire_ponts.py` → `reseau/ponts.json` ; `reseau/ponts.js` ; contrôle `reseau/tester_ponts.py` |
| Progression | `reseau/progression.js`, `reseau/progres.html`, `reseau/construire_index_progression.py`, contrôle `reseau/tester_progression.py` |
| Coordination | `1_Master_EFMH_Situations_Starting_Point/_coordination_audit_cascades/` |
