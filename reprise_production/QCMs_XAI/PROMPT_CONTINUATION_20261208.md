# PROMPT DE CONTINUATION — QCM examen fédéral (Leona, 08.12.2026 18:24 Europe/Zurich)

## ⚠️ VIGILANCE EXTRÊME — À LIRE AVANT TOUTE ACTION
La session précédente a pu **avancer dans les corrections après la rédaction de ce prompt**, avant d'atteindre la limite d'utilisation. **Ne présume rien. Vérifie l'état réel avant d'écrire quoi que ce soit.**
1. `git fetch` ; lis le dernier commit des branches `qcm-f15v05-g10v05-corrections-20261208` (PR 781, head connu 6b27389d) et `qcm-g11v01-f16v01-20261208` (PR 783, head connu 4e497c23). **Si les heads diffèrent, c'est qu'il y a eu du travail postérieur** : lis les commits, `_etat_des_lieux/JOURNAL.md` et `CA_CORRECTIONS_20261208/BRIEF_CA_INDEPENDANT.md` (cherche la section A8).
2. Compare les SHA-256 des fichiers sur la box, sur la branche et dans les rapports. **En cas de discordance, la branche distante fait foi.** Ne réécris jamais une correction qui est déjà présente.
3. Cherche les sauvegardes `avant_corrections_20261208*` : leur présence indique une correction commencée.
4. Ne refais rien deux fois. N'écrase rien. En cas de doute, lis encore avant d'écrire.

## Contexte
- Kit : `/workspace/Leona__Reprise_QCM/organigramme-examen-federal`, racine `reprise_production/QCMs_XAI`. Dépôt `vialdjoukang-spec/organigramme-examen-federal`, branche de base `reprise-production-20261207`.
- Compteur : **QCM = 6 480, dont 80 non publiés** (G11V01, F16V01). Tout message important commence par « (QCM = N) ».
- Skills dans `_skills/` (règles EFMH, distracteurs, ciblage, auto-audit toutes les 20 questions, contre-audit).
- Contrôles obligatoires :
  - assembleur, verifier_items et controle_75 ;
  - anti_clone : similarité < 0,48 ;
  - ratio clé / deuxième option la plus longue ≤ 1,15 ;
  - équilibre des lettres et des K′ ;
  - la clé est l'option strictement la plus longue dans ≤ 25 % des items.

## Chemins GitHub exacts
- Dépôt : https://github.com/vialdjoukang-spec/organigramme-examen-federal
- Branche de base : https://github.com/vialdjoukang-spec/organigramme-examen-federal/tree/reprise-production-20261207 (3c8a6714)
- PR 781 (corrections G9/F9, F15V05, G10V05) : https://github.com/vialdjoukang-spec/organigramme-examen-federal/pull/781 — branche https://github.com/vialdjoukang-spec/organigramme-examen-federal/tree/qcm-f15v05-g10v05-corrections-20261208
- PR 783 (vagues G11V01 et F16V01) : https://github.com/vialdjoukang-spec/organigramme-examen-federal/pull/783 — branche https://github.com/vialdjoukang-spec/organigramme-examen-federal/tree/qcm-g11v01-f16v01-20261208 (head 52be6216 après l'ajout de ce prompt ; le dernier commit QCM est 4e497c23)
- Ce prompt : https://github.com/vialdjoukang-spec/organigramme-examen-federal/blob/qcm-g11v01-f16v01-20261208/reprise_production/QCMs_XAI/PROMPT_CONTINUATION_20261208.md
- Racine du kit : https://github.com/vialdjoukang-spec/organigramme-examen-federal/tree/qcm-f15v05-g10v05-corrections-20261208/reprise_production/QCMs_XAI
- Journal : reprise_production/QCMs_XAI/_etat_des_lieux/JOURNAL.md
- Contre-audits : reprise_production/QCMs_XAI/CA_CORRECTIONS_20261208/ (dernier : RE2_CONTRE_AUDIT_INDEPENDANT.md, f362b191…)
- Rapports : reprise_production/QCMs_XAI/R_CORRECTIONS_20261208/RAPPORT_2…5.md ; R_G11V01/, R_F16V01/, CA_G11V01/, CA_F16V01/

## Ce qui est fait (état au 08.12.2026 18:29)
**PR 781 (ouverte, non fusionnée, head 6b27389d)**
- Fichiers et sha :
  - F15V05 : 2c771e2e… (noeud corrigé par abstention) ;
  - G10V05 : d3aa4a07… ;
  - F/tour9/qcm.json : 32976b80… ;
  - G/tour9, vagues 01 à 05 : 6456457f…, 617c22a3…, d3686a1d…, d8c190f9…, 95f116a4….
- Doses ajoutées : GT9-024, 027, 081 ; FT9-033, 052 (carboxymaltose ferrique, 1 g au maximum par perfusion courte), 085, 089, 092, 095, 097.
- Contenu corrigé :
  - FT9-057 : suivi MGUS annuel ou sur symptômes (Onkopedia 09/2026) ;
  - GT9-042 : UDCA réservé au prurit, naissance à 37–39 SA ;
  - GT9-062 : artéméther-luméfantrine validé (Swiss TPH 2026).
- Clones ramenés sous 0,48 : 37 en G9 et 31 en F9.
- Sauvegardes : avant_corrections_20261208[b–f]_*, à côté des fichiers.
- Contre-audits successifs : CONTRE_AUDIT, puis INDEPENDANT, puis RE, puis RE2 (« CONFORME AVEC RÉSERVES », 0 critique, 6 majeurs).
- Lot correctif 6, en cours au moment de la rédaction : 6 majeurs et mineurs du RE2, voir « Interrompu en cours ». Section A8 du brief à vérifier.

**PR 783 (ouverte, non fusionnée)**
- G/tour11/vague01 : f0a58f5d…, CA v3 VALIDÉ.
- F/tour16/vague01 v4 : ed0c7449…. CA v3 VALIDÉ AVEC RÉSERVES ; les 7 mineurs sont corrigés en v4, sans nouveau contre-audit depuis.
- Critiques et majeurs levés :
  - doses dans la thyrotoxicose, letrozole, bicarbonate ;
  - doublons remplacés ;
  - GT11-014 (DIU au cuivre) et GT11-007 (SCORE2 à 11,8 %) ;
  - FT16-009 (fonction rénale et KCl) ;
  - FT16-003 (source ESC 2024) et FT16-013 (source AHA 2022).

**Sur la box seulement, sur aucune branche :** corrections de voisinage FT11-016, FT11-098, FT7-083, GT8-080, OT13-062.
**Routines :** les 7 sont en pause. LEO-3 (audit SSP_006) est arrêté, en attente de revue.

## Interrompu en cours (à finir d'abord)
**Lot correctif 6, PR 781.** Le RE2 a conclu « CONFORME AVEC RÉSERVES », 0 critique, 6 majeurs :
1. FT9-033 et GT9-054 : schéma B12 selon mediX 05/2023. Les jours 1-3-5 correspondent à l'hydroxocobalamine. La cyanocobalamine avec atteinte neurologique se donne à 1000 µg tous les 2 jours, puis 1000 µg par mois.
2. FT9-007 : rappel 2 à aligner sur l'avis SSGO n° 50.
3. FT9-037 : fausse attribution OFSP/CFA sur la vitamine D.
4. Rappels 1 qui nomment la clé : FT9-018, 019, 037, 038, 042, 046, 047, 048, 050, 003, 021, 025, 029, 100, et tout autre item trouvé à la recherche.
5. GT9-071 : dose de potassium absente ; angle de clé à distinguer de GT8-080.
6. Rappels 2 : remplacer les codes internes par de vraies sources (22 items) ; FT9-079 contredit sa source. Relire les 100 rappels 2.

Mineurs : FT9-097 (tamsulosine hors AMM), GT9-027 (contexte de l'hydrocortisone), rappels de FT9-091 à 093, doublons résiduels.

Ensuite, faire un contre-audit ciblé **indépendant**, par un autre agent que le correcteur, sur environ 30 items, puis appliquer les corrections et lancer un nouveau contre-audit jusqu'à « VALIDÉ ».

## Ensuite (structuré)
1. Contre-audit de F16V01 v4 (sha ed0c7449…), dont les 7 mineurs ont été corrigés après le CA v3.
2. Corrections de voisinage restées sur la box seulement (FT11-016, FT11-098, FT7-083, GT8-080, OT13-062) : les pousser par une PR normale.
3. Vagues suivantes : G tour11 vague02 et F tour16 vague02, par vagues de 20. Après chaque vague : arrêt, rapport signé SHA-256, contre-audit indépendant, puis vague suivante. Journaliser chaque vague dans JOURNAL.md.
4. Points ouverts non bloquants :
   - 150 références vers `F/tour9/_sources/extraits`, qui n'existe pas ;
   - zip du kit à régénérer ;
   - redondance du fer IV entre GT10-094, FT9-052 et OT13-007 ;
   - `G/tour9/media` absent.

## Règles inviolables
- Corriger de façon autonome, sans attendre le feu vert de Vial, puis contre-audit, puis rapport.
- Uniquement des PR normales vers la branche de reprise : pas de merge, pas de force push, jamais main, pas de suppression, pas de labels, d'issues ni de commentaires.
- Ne jamais lire `psychotherapie-personnelle-de-Vial/`, ni le dossier Drive 1sY8ed56jWj1su0imvX-dk6mVb_sGTFoB, ni aucun dossier patient.
- Ne jamais afficher GEMINI_API_KEY.
- Une dose manquante est un échec critique, à signaler immédiatement.
- Avant tout travail lourd : `python3 /cursor/stores/store-04bfb669-0c96-4bc8-8ffd-bbf19338ccf2/outils/bracelet/bracelet.py "<tâche>"`.
- Arrêt immédiat sur « stop » ou « pause ».
- Réponses courtes, en français soigné ; documents en couleur, police Atkinson Hyperlegible.
- gh n'est pas authentifié : pousser et ouvrir les PR par le connecteur GitHub.
