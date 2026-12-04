# Consigne commune — correction de la banque QCM xAI (copie `QCM_Espace_IA/xai_grok_corrige/`)

Destinataire : Vial, médecin qui prépare l'examen fédéral suisse (EFMH, référentiel PROFILES 2023), niveau « premier jour d'assistanat ».
Dossier de travail : `/home/claude/organigramme-examen-federal/QCM_Espace_IA/xai_grok_corrige/`. Original intouchable : `../xai_grok/`.

## Règles médicales (bloquantes)
1. Charge les skills `anthropic-skills:medical-accuracy-100` et `anthropic-skills:all-swiss-sources-digger` avant d'écrire.
2. Sources suisses d'abord, lues et datées : HUG (Planète Santé, protocoles), CHUV, Inselspital, USZ, USB, sociétés savantes suisses (SSC, SSMI/SGAIM, SSP, SSGO/gynécologie suisse, SSPédiatrie…), OFSP/BAG, Smarter Medicine, Tox Info Suisse, SwissPedDose. Recommandation européenne seulement en complément explicite.
3. **Doses : AIPS Swissmedic uniquement**, jamais « Compendium ». Export officiel lisible hors ligne : `/home/claude/organigramme-examen-federal/Claude/_harnais/donnees/AipsDownload_20261008.zip` (XML SmPC Refdata ; index `aips_corpus_index.json` dans le même dossier ; outil `/home/claude/Jeux_45_Spec/pipeline_pharmaco_gemini/aips/indexer_aips.py`). Si la fiche AIPS n'est pas lisible : n'écris aucun chiffre de dose, formule la proposition sans dose.
4. Ne fabrique jamais une référence ; une source citée doit exister. Format de `correction.sources` : liste de chaînes « [Organisme, année, titre] URL ».
5. Phrases verbales, claires, françaises (fr-CH : « nonante » non, garder le français standard ; unités SI : mmol/l, µmol/l, g/l, kPa pour les gaz, mmHg pour la PA).

## Schéma d'un item (copie exacte des clés de `_plan/exemplaires.json`)
- `id`, `categorie` (G/S/F/O), `ssp` (ex. `S416`), `ssp_titre_fr`, `ssp_titre_en`, `format` (`A` | `Kprime` | `LongMenu`), `sequence` (null), `polarite`, `setting`, `vignette` (≥ 60 mots, patient suisse, contexte de soins, signes vitaux ou biologie utiles), `question`, `classe_options`, `options`, `correct`, `long_menu`, `correction`, `differentiels`, `media` (null), `biologie` (liste `{parametre,valeur,unite,norme,qualitatif}` ou null), `calcul`, `score_eclate`, `redaction`, `qualite` (`{"statut":"rédigé par Claude, à contre-auditer","niveau":"premier jour d'assistanat","redige_par":"Claude Opus 5.5"}`), `rappels`, `caracteristiques`.
- **Type A** : 5 options `{lettre:"A".."E", texte}` ; `correct` = la lettre ; distracteurs plausibles, de longueur comparable (la bonne réponse ne doit PAS être la plus longue) ; `correction.pourquoi_pas` = un objet avec chaque lettre fausse.
- **K′** : 4 options `{lettre:"a".."d", texte, vrai:true|false}` ; `correct` = liste `["+","-",…]` ; `correction.pourquoi_pas` = une entrée par lettre, qui commence par « Vrai : » ou « Faux : ».
- **Menu long** : `options` = [] ; `correct` = la réponse ; `long_menu` = `{consigne, liste:"diagnostics"|"examens"|"traitements", reponse_attendue, acceptes:[synonymes], voisins:[pièges plausibles]}`.
- `correction` = `{reponse, pourquoi_juste, pourquoi_pas, mecanisme, piege, conduite_suisse, sources, plus_fausse, lecture_examen}` tous remplis. `reponse` commence par la lettre juste (A) ou donne les clés (K′) ou la réponse (menu long).

## Contrôle obligatoire avant de rendre
`python3 -I _plan/valider.py <ton_fichier.json> [--plan-production _plan/plan_production.json | --plan-kprime _plan/plan_kprime_lotN.json]` doit afficher **0 défaut**. Puis relis toi-même chaque item comme un contre-auditeur (exactitude médicale, une seule réponse défendable, aucun indice) : skill `anthropic-skills:always-twice-check-before-delivery`.

## Interdits
Ne touche à aucun autre fichier que le tien ; ne modifie pas `../xai_grok/` ; ne fais pas de commit (l'orchestrateur fusionne) ; aucune donnée personnelle.
