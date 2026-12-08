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
