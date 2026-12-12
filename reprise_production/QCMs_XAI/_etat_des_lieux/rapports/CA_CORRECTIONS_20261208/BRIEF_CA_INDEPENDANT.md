# BRIEF — contre-audit indépendant des corrections du 08.12.2026 (périmètre complet : lots 1, 2 et 3 ; re-contre-audit du lot 4, phase A)

Destinataire : un contre-auditeur qui n'est **pas** l'auteur des corrections (ni Leona, ni l'agent qui a rédigé les items). Règle : `_skills/contre-audit-integrite-agent`. L'auteur n'a pas réalisé ce contre-audit ; le contre-audit antérieur (`CONTRE_AUDIT.md`, VALIDÉ AVEC RÉSERVES) avait été fait par le même exécutant : il ne vaut pas validation indépendante.

Racine : `reprise_production/QCMs_XAI`. Branche : `qcm-f15v05-g10v05-corrections-20261208` (PR n° 781 vers `reprise-production-20261207`). Pas de merge, pas de modification de `main`.

## A. Périmètre à contre-auditer

### A1. Corrections de la PR 781 (état du premier lot)
| Fichier | sha256 avant | sha256 à la publication du lot 1 |
|---|---|---|
| F/tour9/qcm.json | 9e824283d4e07ef48d1efaa915962ff32e89d2f5af83ddbef18d2d3759af41b4 | 18da737c574fc49999e024e25e1f9c39b36b7685fcad578e78906f4d39616d8d |
| G/tour9/vague03_qcm.json | b1f38d0c925e83d158c610f40c41ecf823da279888c75814c95a027280f9e8dd | de470ee2418c47f94ffbd7a2634227f93c579c5f2859695eee9ddc8dd05e678d |
| G/tour10/vague05_qcm.json (GT10-085, contrôles seuls) | — | d3aa4a07d1fef2f167551379081a7a62f864dad638a34951009f9c855debb112 (inchangé) |

Items : FT9-052 (dose de fer IV, critique), FT9-057 (suivi MGUS), GT9-042 (cholestase gravidique), GT10-085 (rappels retouchés par le hub). Sauvegardes : `F/tour9/avant_corrections_20261208_qcm.json`, `G/tour9/avant_corrections_20261208_vague03.json`. Sources locales : `_etat_des_lieux/rapports/R_CORRECTIONS_20261208/sources/` (extraits `EXTRAITS.md`).

### A2. Nouveau lot : 7 items anti-clone de G/tour9/vague03 (étape 1)
Sauvegarde : `G/tour9/avant_corrections_20261208b_vague03.json` (sha de470ee2…e678d). État après étape 1 : `G/tour9/avant_migration_rappels_20261208_vague03_qcm.json` (sha 9920a6547ba482ba464cafa0846a2fd893fcf3f06635c883455085e3bad77a0f). Script : `R_CORRECTIONS_20261208/patch_g9v03_anticlone.py` (rejouable depuis la sauvegarde).

| Item | anti-clone avant (voisin) | après (voisin) | sha item avant | sha item après étape 1 |
|---|---|---|---|---|
| GT9-044 | 0.580 (G03-002) | 0.431 (G03-002) | 0ad0d5f01be3d805a39c8ba2cf847760738b97fef987d074a02da7f762c92016 | 5fe7adf0d0712d295bfde9beb53f75afab842d3abd22037ef3b37967e50010eb |
| GT9-045 | 0.637 (ST2-013) | 0.469 (ST2-013) | a7ccb716f69bc2f6213be8754aea190e34b4ebd35427599ffebe0d0dbbcb0f5d | 37c76461006a0aa91aae97b7191da9f184b8ddce11988f84414200ed7fca34eb |
| GT9-049 | 0.695 (ST12-001) | 0.369 (ST12-001) | b6b649700ec48c3a207fa12d0d31f001f3c2890a79922c331c44975f88008143 | a7bbdca037263cc701be7235d5d361d9a39b9e0bdd5085939c9bf72ea863b985 |
| GT9-050 | 0.496 (GT5-074) | 0.305 (FT2-052) | 831e794882f50542b26a121a29fdce904bd6f85c96440d47210de1fc047bfd33 | 196c344e06349419be5d32c6edbb13850c9c3c77f5c73ea696bb8abec990c26f |
| GT9-054 | 0.520 (FT4-074) | 0.436 (FT9-031) | 22a683d378b392662e2586d26418b89fe8480c6d507452b610758073f12bb456 | e1e90049ac3380005d935ea4f53af22f0b150ce531e5af4a066ea921062463f6 |
| GT9-055 | 0.532 (G07-001) | 0.382 (G07-001) | fa531af8a17fd630bb23d10ae00256e453b5436fea265144c5fc9b8c356f1844 | f2f195e9fee50ef05f889ac2b169a2249fe5d888595ab2f6db3fbf8bfff04842 |
| GT9-057 | 0.606 (GT8-020) | 0.387 (GT9-035) | 9d5da6819c63d09594bb0a13c85ceced5fd923f794cbedfe33c203a48c3e262f | c126fcac97492225672cd1ce6009dba4a88869fb6c30f991be423c9339f9ecbe |

(sha item = sha256 de `json.dumps(item, sort_keys=True, ensure_ascii=False)`, comme `ca_rejeu.py`.) Rapports : `R_CORRECTIONS_20261208/anti_clone_g9v03_avant_20261208b.json` et `..._apres_20261208b.json`.

Changements déclarés : vignette, question, options, correction, `differentiels`, `redaction` ; le fond médical (diagnostic ou conduite correcte, lettre de la clé) est censé rester identique. Contexte changé : GT9-054 étiologie (metformine/IPP → bypass gastrique), GT9-057 lieu (La Brenaz, Genève → Hôtel de police, Lausanne ; le détenu devient un homme interpellé), patients et voisins de menu long pour GT9-045/049/055, options de GT9-050. Aucune erreur médicale n'a été trouvée par l'auteur ; ce point reste à vérifier.

### A3. Migration des rappels G/tour9 (étape 2)
Format liste `[terme, survol, [sources]]` → objet `{terme, survol, fenetre, sources}`, `fenetre` = copie exacte de `survol`. Script `migration_rappels_g9.py`, sauvegardes `G/tour9/avant_migration_rappels_20261208_vague02 à 05_qcm.json`.

| Fichier (sha256 après migration ; état actuel : voir A4) | sha256 avant migration |
|---|---|
| G/tour9/vague01_qcm.json : 83f13400907c2207803458bb990a4bd6bed1caab3d754bbd0a9ff5c1f4996953 | inchangé (déjà au format objet) |
| G/tour9/vague02_qcm.json : e8c85555596e73954ad351e4c1aac12602e771a87b9a577a0c573e6082bb3b65 | 39583d6f632828851d85e82956b6eb25ffc07b718e612951daadaf7c47379ce6 |
| G/tour9/vague03_qcm.json : e5da68256ca8151e9b12e89a134aa5d80d42effbd4f6340f93f8c0ef370d3193 | 9920a6547ba482ba464cafa0846a2fd893fcf3f06635c883455085e3bad77a0f |
| G/tour9/vague04_qcm.json : 57db7eea1fd69ec677535c391832b6245d641a75b3da914c393bf4ab5ff42941 | 098616b105d3dcbaf00baac21886411709b869425d57c5c9eec4785a5888b627 |
| G/tour9/vague05_qcm.json : 116289758efd32e3cc692a704a6a9fb830026023edc6fc0e0f3b6dabe53bdc5d | a7d7df6f60ad4cc803331e16c5864bdb9ca770de07e940fd12143bccff55b370 |

### A4. Lot 3 : 30 items G/tour9 encore ≥ 0,48 à l'anti-clone (vague01 : 7, vague02 : 9, vague03 : 1, vague04 : 12, vague05 : 1)
Demande du propriétaire (autonomie accordée, message pt723u) : corriger sur le même modèle, ne changer ni le fond ni la clé sauf erreur médicale sourcée, corriger au passage les erreurs `controle_75` de caractéristiques déclarées **des seuls items modifiés**, ne pas toucher aux autres items. Scripts rejouables : `R_CORRECTIONS_20261208/lot2_lib.py`, `lot2_v01.py` … `lot2_v05.py` (repartent des sauvegardes ci-dessous). Rapport : `R_CORRECTIONS_20261208/RAPPORT_3.md` ; chiffres anti-clone : `R_CORRECTIONS_20261208/anti_clone_g9_lot2_avant_apres_20261208c.json`.

| Fichier | sha256 avant (sauvegarde) | sha256 après |
|---|---|---|
| G/tour9/vague01_qcm.json | 83f13400907c2207803458bb990a4bd6bed1caab3d754bbd0a9ff5c1f4996953 (`avant_corrections_20261208c_vague01_qcm.json`) | c7997abbffa3d6536b6d2e12e1b1e65fcfc5a371f3c7664fcf2aeb68719d22be |
| G/tour9/vague02_qcm.json | e8c85555596e73954ad351e4c1aac12602e771a87b9a577a0c573e6082bb3b65 (`avant_corrections_20261208c_vague02_qcm.json`) | e97c3b52bc420ad9c18e9f32a821e6bc429cb441cc53bcae41ff2b020664e8c7 |
| G/tour9/vague03_qcm.json | e5da68256ca8151e9b12e89a134aa5d80d42effbd4f6340f93f8c0ef370d3193 (`avant_corrections_20261208c_vague03_qcm.json`) | 4992998c23d474826d0567be04aa3bf47f472b8a36ec81dae4d382ed03fdb991 |
| G/tour9/vague04_qcm.json | 57db7eea1fd69ec677535c391832b6245d641a75b3da914c393bf4ab5ff42941 (`avant_corrections_20261208c_vague04_qcm.json`) | 1cb3d88e7b817ea9990420247f46a9f42135238bb186c490f32dc749a623ff4b |
| G/tour9/vague05_qcm.json | 116289758efd32e3cc692a704a6a9fb830026023edc6fc0e0f3b6dabe53bdc5d (`avant_corrections_20261208c_vague05_qcm.json`) | 5979f45aa319bfa16e2b31e8bbc9d387335fafb1b0119602bfefcd7458efc0c2 |

`G/tour9/vague01_qcm.json` n'était ni sur la base ni sur la branche : ajouté à la branche (même tour que vague02-05, signature V1c_OK) ; réserve : G/tour9 n'est pas dans la banque publiée (6 300 items) et `G/tour9/media/` est absent du kit.

| Item | vague | avant | après (tour11 présent) | après sans tour11 | sha item avant | sha item après |
|---|---|---|---|---|---|---|
| GT9-001 | vague01 | 0.554 (FT10-052) | 0.320 (FT10-052) | 0.320 | 539b1625d27451382d4af229fa453ce7f4c4077496e9c855671e2ed2916aa7fb | 689ddc2c7ce7a8440fd7450b0378a5778e411ec8e3a4bf0a44e3e5d56e63ebf7 |
| GT9-003 | vague01 | 0.583 (FT14-053) | 0.467 (FT14-053) | 0.467 | 6aafa3f606e490854ab794bdc6b79e45b0bad6574e0c4d5ca7beed9ebef2c40d | 9a861ce7dd817669fa41fd48fc00efac0a90c30155cdef9fd90d1c7f3b62eea8 |
| GT9-007 | vague01 | 0.589 (FT14-003) | 0.410 (FT14-003) | 0.410 | 024038a56c420f10e82179c59c5210ad1337f5b2a14b614fc2ed490a114531b1 | f0cab668e0d080ae8aa580ec931cb9a22cfaa6cc9963d873c67d935269ccb004 |
| GT9-009 | vague01 | 0.593 (ST22-007) | 0.469 (FT10-086) | 0.469 | 59ceaf45a6e2ffb9c6937725b1b471e8e8be719d2022d070ed2e83e391980d98 | 38a42cda3f4c58e58dba683098c27b574809187255fab07fee4eddf89692d7d6 |
| GT9-011 | vague01 | 0.678 (OT2-028) | 0.455 (OT2-028) | 0.455 | edb4843587f9639f37b69e25f6f5e7b2382ee505d1a8f8690bebdb9920c03bdf | 132fc3a191166e2af3fe25f314b0689cc6980214fcc1c067a85dc2175b8da4bf |
| GT9-016 | vague01 | 0.540 (GT7-052) | 0.404 (GT2-100) | 0.404 | 187c4f443a648c00958907d3ff1c014de31b5f045c0c79a00aa507a7d957617f | 5c8e79eb015d3a70d0b9ebf0bfaa626f702df3ece45e5473fb6b01fd92822a84 |
| GT9-019 | vague01 | 0.638 (GT11-002) | 0.418 (GT11-002) | 0.343 | 39a83fa0c61792f9767b5493d898f831085df0038553b5cf151e998d6ed39e9a | 3fd8cc4b15e0ea3786eed960cf7e5a365c0f8f7ffed908d7e4c8ddc88a4cf9b1 |
| GT9-021 | vague02 | 0.491 (G08-001) | 0.404 (G08-001) | 0.404 | 1d22fe1b58427d4166afae091c0ffad27f9242bee3e01025f7c22ca946fb7c3c | c324814f19f6146354af982a44f1c23879089c013b653f211651235038e1acaf |
| GT9-022 | vague02 | 0.557 (GT8-045) | 0.463 (GT8-045) | 0.463 | 8cf7fc466821a43a9af28a2efd557df1ab8bde32bda3adbe69991ff1b7852c92 | 5145d481ca9d86039f6d1a0e7a060bc36a5a98d70a61f6fe17fc1d7253a073d2 |
| GT9-025 | vague02 | 0.680 (GT6-047) | 0.448 (GT6-049) | 0.448 | 5ac694bf97302dda74f4948b6d1bdc1f00f885bf6af0cddf67d3581beb4ec62d | 5faa8bee7b2496eda26c298f06ba632241b8edfbf9864a110d31ffd91b9d1e17 |
| GT9-029 | vague02 | 0.521 (GT8-036) | 0.445 (GT8-036) | 0.445 | f09ffb5cc3ffbdc20dd58b27ac27083d6b285eddca98cccb61881ef3a19405c9 | ba38cb2aa70264217603a301df4da2c8c74dee99537b1426a7758fb838c406a2 |
| GT9-030 | vague02 | 0.580 (GT6-012) | 0.466 (GT2-070) | 0.466 | 8f16b3f2332373a5e035d7b4feeb6d35f314456628315e97cb19af1ca4323b87 | 1100e71f34a06a40c9a0a100b47d3363734dc879876aa6b7fa6367c8c303009e |
| GT9-031 | vague02 | 0.542 (GT7-019) | 0.468 (FT3-087) | 0.468 | 6ec107d07bc82518bc28bd0f1c274243a33faa3a8a631bbab3e3ac1ef639d50d | f8419777109130ae189424e6a17b841f3a860c1789d4ab2c686d98e2eabc7232 |
| GT9-035 | vague02 | 0.634 (GT7-053) | 0.439 (GT7-053) | 0.439 | 79e816723d8668b6d39fb5e381580c01642055cd18dbac7f6048d359cd18cd48 | 1a128c0fc8f62fcf6861aa059efbbf71c868da86bc963cd1ff6ca29e32714bd4 |
| GT9-038 | vague02 | 0.534 (GT2-026) | 0.457 (GT2-026) | 0.457 | e964f3802d0ebef7cf344cf27036a8014525d67942f7a12257513faecdf79b59 | 3f675bb127d0cc645c6c7530a7ad12a3b3e7c3c78e333108d8cc86b2af5e7a3e |
| GT9-040 | vague02 | 0.485 (GT3-046) | 0.457 (GT3-046) | 0.457 | d325f19111de06c0193bc14e15bfa9f17ee3e21221df5ef81d1cca69e155cb5a | 40390b589b10da7d0d8917583a1409d77d48bf0658973e52fe9277c142b30343 |
| GT9-058 | vague03 | 0.504 (ST22-007) | 0.446 (ST22-007) | 0.446 | 2b2d8d6ae067816527aecb7a7cf01c6b86b873290a73a6c077c505bc7ab1dc40 | bb5b095bb0d94c1c48a2de0d0f2ea0ebbd431a0d804b93bf436ec08700657cfa |
| GT9-062 | vague04 | 0.504 (O25-002) | 0.429 (O25-002) | 0.429 | 89a4248baaa81f4eedd4f728f0f3510b92183ba59831b11417bf032609f61b2c | a50c020091011ba8f5010b27d95096f23e590a8e436f462b24f5ed4aace6a326 |
| GT9-063 | vague04 | 0.671 (ST16-039) | 0.260 (ST16-039) | 0.260 | 129aa716c36b832a63a1cd804967dc242c41ccd02827cd7a7c3cc0cfaacbe189 | 8149fed89419c6c87f8d52991c3a9f6c3f035e0a975ba1c25940870e36741189 |
| GT9-065 | vague04 | 0.503 (GT5-037) | 0.436 (GT5-037) | 0.436 | 1751b456cb0a227d2bea377551e8041fccc544cf6f28974b71bab4e23bd885b8 | b57abfca414ed6b64897da3bc97eee7e6169e5418b8a6cad1188e631f76b477a |
| GT9-069 | vague04 | 0.708 (FT13-040) | 0.425 (FT11-066) | 0.425 | 864e37c6f72bd3968e987bb3cd30406effd7fcc835fb4427aea64d497780b441 | 7ffd480ad395c6f5d7123c96ae94e3f385bbc15d7203b08ed159cbe31a9563e6 |
| GT9-070 | vague04 | 0.666 (GT8-010) | 0.434 (GT8-010) | 0.434 | fdf74dedbf4041e51009e5146b5f6094ae48cd7e8c0e10209ce60dc198bfd64a | 8074b38cef2fc7d11ad6c6bf519d11ba0146690f937a7e023ca32ec60ea37c51 |
| GT9-071 | vague04 | 0.535 (GT8-080) | 0.461 (GT8-080) | 0.461 | da4e129236d1f74abffc2ab39cf57a31dd2212d2db4d657026895a4d240c3e4d | 6a7d8d5e086f6bd44ee70c7e3452fd41b8b0ac113aca0b6ecd781366f0d97a2a |
| GT9-072 | vague04 | 0.601 (ST22-048) | 0.474 (ST22-048) | 0.474 | 5a3f40506cfd282b9fc27d231b0d319faea3e270788e3613ff59735ea8e480f3 | 97bc11c1e04525296d038a331e39139651945d5f3480d444130b035e22aa4060 |
| GT9-073 | vague04 | 0.697 (GT8-023) | 0.462 (GT8-023) | 0.462 | ae3fa323740bb3eccfcd5545a0c23b05482e425620763e046c99bc79c97ddae9 | 5f9d377fa18441533a988802b596a872eccd72716cb934b9946cae5ecd6d6ced |
| GT9-075 | vague04 | 0.650 (G13-001) | 0.533 (GT11-006) | 0.392 | 65cba612999b4af72568384f82596974c073a525875304c15ab26279cf06e814 | 630b686040789fab5abbdd172a8b85ab3a8fdd01e08d8b5943cfcfd46a6ab986 |
| GT9-076 | vague04 | 0.569 (GT8-076) | 0.374 (GT11-018) | 0.365 | 3e439ced010c6ef60b29322c4931289781ea3d426effc40f5090117eeef4b540 | 93a47a137d04fdce84db131bf333ce6978bf74eb4cf0c5f80a1ad34abd9a981b |
| GT9-077 | vague04 | 0.650 (ST17-099) | 0.435 (ST17-099) | 0.435 | 0b567219fbb533cd6edb40f5cb3914313f38c7fa2df804fd8f7914b8c0534290 | e7a4fafe1c92304949e1fda54214517bfd5cbd015af662757f9dc551721a44fc |
| GT9-078 | vague04 | 0.741 (F06-002) | 0.411 (FT14-084) | 0.411 | c464a0bbe4ffb2056758c2262a0b42bf86e40e7f7c94fb47aa9f60d4992809d3 | f5d37a88681d801cde191e5b8ab4d1778c43b456aca22542864200f27a8abba9 |
| GT9-089 | vague05 | 0.482 (GT9-035) | 0.439 (GT8-007) | 0.439 | 9ea68d5297c618d93254519bc4eca5489896380d1e7a303bc3247e6ded942ae3 | d6dfd24dd79ea5a7601431e060ee5bd9c055431b4a667a5ee798b445ec6612b6 |

Scores : premier voisin, seuil BLOQUANT ≥ 0,48. « Tour11 présent » inclut `G/tour11/vague01_qcm.json` (créé à 16:06, modifié à 16:15 par un autre agent, non produit par l'auteur).

Points de vigilance propres au lot 3 (à juger par le contre-auditeur) :
- Clés reformulées (même lettre, même contenu) : GT9-001, -007, -009, -016, -019, -021, -025 (« déficit en AVP d'origine centrale (anciennement DI central) »), -029, -030, -035, -040, -058, -062, -065, -069 (« cétoacidose euglycémique »), -070, -071, -072, -073, -075 (« mort violente, conséquence tardive de la chute, signalée au Ministère public via le 117 » ; la correction parle de « mort extraordinaire » et de « mort violente au sens médico-légal »), -076, -078 (la clé ne nomme plus l'amlodipine : « effet indésirable de l'inhibiteur calcique prescrit pour l'hypertension, après la hausse de dose »).
- Chiffres cosmétiques répercutés dans la correction (hors sources) : GT9-007 ferritine 1 850 µg/l ; GT9-016 8,4 kg ; GT9-019 DFG 41, gliclazide 90 mg, 2,6 mmol/l ; GT9-031 PAL 385 U/l, bilirubine 72 µmol/l ; GT9-069 pH 7,09, bicarbonates 6, BHB 6,4, glycémie 12,6, lactate 1,6 ; GT9-070 CK 22 600 U/l ; GT9-073 ferritine 48 µg/l ; GT9-078 NT-proBNP 74 ng/l. Vérifier qu'aucun seuil clinique cité par la correction n'est franchi autrement.
- Menus longs : nouveaux voisins et nouveaux `pourquoi_pas` **non sourcés** pour GT9-011 (Cushing, hyperphagie boulimique, insulinome, dépression), GT9-063 (érysipèle, sarcoïdose, syphilis secondaire, mastocytose systémique, urticaire chronique spontanée) et GT9-077 (phéochromocytome, intoxication au CO, méningococcie invasive, AIT, hémorragie intracérébrale) ; listes `longmenu_listes.json` non modifiées.
- Séquences : GT9-S01 (003, 004, 005 : même homme de 41 ans, leucocytes 2,1 G/l) et GT9-S02 (025, 026, 027 : même homme de 44 ans, polyurie 9 l/j ≈ 400 ml/h, natrémie 148 → 149 → 150) ; GT9-003 et GT9-025 sont les étapes 1.
- Caractéristique 63 retirée de GT9-029 et GT9-058 (aucune source suisse ; `sources` non modifiables). GT9-062 : marque remplacée par la DCI (règle 67). GT9-089 : `redaction.bruit` ajouté. Schéma : `media.type` GT9-062 → `frottis`, GT9-077 → `ct`, `noeud` GT9-075 → `ethique_droit`.
- Patients dont le sexe ou le contexte change (voir diff par item) : accords faits dans la correction pour GT9-069 ; le contre-auditeur vérifie les autres pronoms.
- Images : GT9-062 (frottis), GT9-063 (rosacée), GT9-065 (lentes), GT9-071 (ECG), GT9-077 (CT) gardent leur fichier média ; les vignettes réécrites décrivent le même signe, mais le dossier `G/tour9/media/` est absent du kit : contrôle visuel impossible sans lui.
- Problème tiers : `G/tour11/vague01_qcm.json` (hors périmètre, non modifié) imite GT9-075 (GT11-006 : 0,533, BLOQUANT), GT9-019 (GT11-002 : 0,418), et à 16:11 GT9-043 (GT11-018 : 0,493) et GT9-059 (GT11-019 : 0,679).

### A5. Lot 4, phase A (re-contre-audit après `CONTRE_AUDIT_INDEPENDANT.md`, sha256 0900e749…, BLOQUANT sur le lot 3)
Script rejouable : `R_CORRECTIONS_20261208/lot4_phaseA.py` (+ `lot4_lib.py`), depuis `G/tour9/avant_corrections_20261208d_vague0{1..5}_qcm.json` et `F/tour15/avant_corrections_20261208d_vague05_qcm.json`. Détail et chiffres de l'auteur : `R_CORRECTIONS_20261208/RAPPORT_4.md`.
- Items modifiés (21) : GT9-019 ; GT9-021, -025, -035 ; GT9-043, -044, -054 ; GT9-062, -063, -065, -069, -070, -071, -072, -073, -074, -075, -076, -077, -078 ; GT9-081 ; FT15-087, -092, -096 (noeud seul).
- Points de vigilance :
  - C1 GT9-062 : la demande annonçait « 6 prises à 0–60 h selon Swiss TPH » ; le PDF Swiss TPH du 01.09.2026 (tableau II) donne 10 prises (0 … 108 h, 4 cp ≥ 35 kg, 40 cp) et l'AIPS Riamet 6 prises en 3 jours. L'auteur a écrit 10 prises (schéma suisse) et mentionné les 6 de l'AIPS ; vérifier.
  - C2 GT9-073 : dose de prégabaline (75 mg le soir, hors étiquette) tirée d'une revue (Cureus 2018) et non d'une source suisse : juger l'acceptabilité.
  - GT9-069 : conduite chiffrée et « ne pas reprendre l'iSGLT2 » d'après le protocole HUG 2024 (page 9, graphique lu en image) ; vérifier l'absence de contradiction avec l'AIPS de l'empagliflozine.
  - GT9-025 : la clé proposée par le contre-audit (« Déficit central en arginine-vasopressine… ») recopiait GT6-049 (0,608, BLOQUANT) ; clé retenue : « Défaut de sécrétion de l'hormone antidiurétique par une lésion de la région sellaire » ; C « Potomanie psychogène avec polyurie hypotonique de dilution ». Vérifier la cohérence de la séquence GT9-S02.
  - FT15 : « abstention » choisi (clé = surveillance ou report du traitement) plutôt que « traitement »/« examen » ; sha de F15V05 recalculé.
  - Marques retirées au-delà de la liste (043, 074, 081) ; m1 : une donnée clinique non décisive par item.
- Non traités (hors demande) : sources des pourquoi_pas de 011, 045, 049, 063, 077 ; phrase vaudoise et cadre de GT9-057 ; fenetre = survol.

### A6. Lot 4, phase B (F/tour9/qcm.json)
Script rejouable : `R_CORRECTIONS_20261208/lot4_phaseB.py` (+ `lot4_lib.py`), depuis `F/tour9/avant_corrections_20261208e_qcm.json` (sha256 18da737c…). Détail : `RAPPORT_4.md`, section Phase B.
- 31 items réécrits pour l'anti-clone (30 BLOQUANT + FT9-027) ; 45 noeud et 8 media.type remis aux valeurs du schéma ; 98 items reçoivent un 2e rappel.
- Points de vigilance :
  - Rappels : la demande parlait de « migration au format objet » ; ils l'étaient déjà, le défaut était `minItems 2`. Le 2e rappel est dérivé de l'item (cible_nom / lecture_examen / 1re phrase de pourquoi_juste / sources du 1er rappel) : juger sa valeur pédagogique.
  - Choix de noeud par item (conduite → traitement, urgence, examen, prevention, abstention, ethique_droit) et de media.type : vérifier la pertinence.
  - LM FT9-003 (TSH, 5-HIAA urinaire), FT9-006 (hyperthyroïdie, diabète insipide central), FT9-067 (lymphœdème) : nouveaux voisins et pourquoi_pas.
  - FT9-003 : patiente (femme ménopausée de 61 ans, VGM 86) ; pourquoi_pas « Ferritine » accordé ; relire les autres accords.
  - FT9-085 : « aspirine » remplacée par « acide acétylsalicylique » (règle 67).
  - 22 items A_RELIRE à score ≥ 0,48 (noeud < 0,30), max FT9-001 0,608.

### A7. Lot 5 (après `RE_CONTRE_AUDIT_INDEPENDANT.md`, sha256 4ebf8c1d…)
- Périmètre : G/tour9 vague01–05 (25 items) et F/tour9 (100 items : 10 réorientés, 4 doses ajoutées, 1 voisin changé, 4 noeuds, 98 rappels 2 réécrits). Sauvegardes `avant_corrections_20261208f_*` à côté de chaque fichier. Scripts rejouables : `R_CORRECTIONS_20261208/lot5_G.py`, `lot5_F.py`, `lot5_rappels.py`, `lot5_voisins.py` ; détail dans `RAPPORT_5.md`.
- Doses ajoutées : GT9-024 (dexaméthasone 16 mg/j, NICE NG234), GT9-027 (HC 100 mg IV puis 200 mg/24 h ; desmopressine 1–4 µg IV), GT9-081 (valaciclovir 1000 mg 3×/j 7 j), FT9-033 (B12 1000 µg IM), FT9-085 (AAS 100 mg/j), FT9-089 (HC 10–15 mg/m²/j, fludrocortisone), FT9-092 (ulipristal 30 mg), FT9-095 (esmolol 500 µg/kg puis 50–300 µg/kg/min), FT9-097 (tamsulosine 400 µg/j).
- Points de vigilance : PEP 30 jours (CFIST 2025, l'ancien texte disait 28) ; GT9-069 (12,6 mmol/l, insuline différée si K⁺ < 3,3, iSGLT2 nuancé) ; GT9-073 (AASM 2024) ; FT9-004 motif +--+ conservé ; FT9-015 et FT9-004 : noeud `traitement` (suit le nouveau contenu, pas la valeur m3 proposée) ; tériparatide et fidaxomicine soumis à limitation LS.
- Voisins de banque hors branche (FT11-016, FT11-098, FT7-083, GT8-080, OT13-062 : noeud corrigé) : fichiers présents seulement sur la box, non poussés.

### A8. Lot 6 (après `RE2_CONTRE_AUDIT_INDEPENDANT.md`, sha256 f362b191…)
- Périmètre : G/tour9 vague01–05 et F/tour9 (6 fichiers). Sauvegardes `avant_corrections_20261208g_*` (= état du lot 5). Scripts rejouables depuis ces sauvegardes : `R_CORRECTIONS_20261208/lot6_common.py`, `lot6_G.py`, `lot6_F.py` ; détail dans `RAPPORT_6.md` ; extraits des sources dans `sources/EXTRAITS.md` (section lot 6).
- **Items à contre-auditer (contenu médical changé)** : FT9-033 (schéma B12), GT9-054 (schéma B12, option E, option D allongée, R2), FT9-007 (R2), FT9-037 (texte vitamine D, R2, source 2016), FT9-079 (R2), FT9-091 (R2), FT9-092 (R1), FT9-093 (R2), FT9-097 (hors AMM), GT9-027 (schéma de crise, option C, R1), GT9-071 (vignette, 5 options, correction entière, noeud inchangé).
- **Rappels 1 réécrits, F/tour9 (50)** : FT9-003, 005, 006, 007, 009, 012, 018, 019, 020, 021, 024, 025, 027, 028, 029, 030, 031, 032, 033, 036, 037, 038, 039, 040, 041, 042, 043, 046, 047, 048, 050, 051, 052, 053, 054, 057, 061, 063, 064, 066, 067, 070, 072, 075, 085, 086, 087, 091, 092, 100.
- **Rappels 1 réécrits, G/tour9 (27)** : GT9-005, 006, 007, 013, 016, 017, 020, 026, 027, 028, 033, 035, 036, 039, 040, 042, 045, 052, 057, 063, 064, 075, 090, 092, 094, 095, 100.
- **Rappels 2** : 5 réécrits dans F/tour9 (FT9-007, 037, 079, 091, 093) ; GT9-054 R2 remplacé ; sources remplacées pour tous les R2 portant un code interne (FT9-002, 005, 008, 009, 010, 014, 028, 031, 034, 038–044, 046, 048, 050, 055, 056, 080, 087, 090, 100).
- **Sources** : plus aucun code interne (« Référentiel F… », « Pratique … ») dans les 400 rappels ; les R1 non réécrits reçoivent les références réelles de l'item (mappage par item). Références réelles ajoutées à la correction de FT9-005, 009, 040, 041, 042, 046.
- Points de vigilance : B12 selon mediX 05/2023 (cyanocobalamine ≠ hydroxocobalamine) ; GT9-071 : potassium dilué, 10 mmol/h au plus en voie périphérique (HUG, document de 2011), cible 4,5–5,0 mmol/l (ESC 2022, relue par synthèse secondaire), voisin le plus proche GT8-080 à 0,323 ; FT9-037 : amendement 2016 (600 UI dès 2 ans pour les groupes à risque seulement) ; FT9-097 hors AMM ; G9 : la plupart des autres R1 restent des cartes « concept » proches de la clé (voir `RAPPORT_6.md`, résiduels).
- Note : le texte de A5, point GT9-054 (schéma jours 1, 3, 5), est remplacé par le schéma 05/2023 ci-dessus.

### A9. Lot 7 (après `RE3_CONTRE_AUDIT_INDEPENDANT.md`, sha256 96febe5d…, commit 74f9c900)
- Périmètre : G/tour9 vague01–05 et F/tour9 (6 fichiers) et `_referentiels/longmenu_listes.json` (+8 termes). Sauvegardes `avant_corrections_20261208h_*` (= état du lot 6). Scripts rejouables depuis ces sauvegardes : `R_CORRECTIONS_20261208/lot7_common.py`, `lot7_G_refs.py`, `lot7_G_r1.py`, `lot7_G.py`, `lot7_F.py`, `lot7_listes.py` ; détail dans `RAPPORT_7.md` ; extraits et références dans `sources/EXTRAITS.md` (section lot 7) ; sources locales (texte extrait) dans `sources/lot7/`.
- **Items à contre-auditer — doses ajoutées (priorité 1)** : FT9-005, 029, 031, 038, 049, 074, 079 ; GT9-005, 008, 037, 052, 060, 066, 079, 095.
- **Items à contre-auditer — clé réorientée (M3)** : FT9-038, 064, 067 (menu long : nouvelle clé), 090, 095 ; GT9-045 (menu long « examens », image conservée, nouvelle clé). Aussi FT9-002 (différentiels réécrits, anti-clone) et FT9-031 (réponse sans dose, dose dans l'explication).
- **Items à contre-auditer — autre contenu médical changé** : FT9-033 (URL), FT9-037 (2e année, R1, R2, source « smarter medicine » retirée), FT9-008 (R1, références LAGH), FT9-051, 061, 021, 091 (R1 neutralisés), GT9-054 (URL), GT9-027 (« dose de couverture de stress »), GT9-071 (cible potassium, contrôle toutes les 1–2 h), GT9-031 (R2 et source).
- **R1 réécrits G/tour9 (59)** : GT9-001, 003, 004, 006, 008, 009, 010, 012, 013, 014, 015, 018, 019, 021, 022, 023, 025, 028, 029, 030, 031, 032, 034, 035, 037, 038, 039, 041, 042, 046, 047, 048, 049, 052, 053, 056, 058, 060, 061, 062, 068, 069, 073, 074, 075, 077, 078, 079, 081, 082, 084, 085, 086, 087, 092, 093, 095, 097, 098.
- **R2 réécrits G/tour9 (35)** : GT9-001 à 020, 026, 027, 028, 035, 043, 053, 057, 067, 072, 075, 088, 092, 093, 099, plus GT9-045 (R2 « Voie de la bradykinine ») ; GT9-031 : source du R2 corrigée.
- **Sources** : 100 items F9 et 1 item G9 sans renvoi « Référentiel interne » ni « extrait : …txt » ; caractéristique n° 63 retirée pour 34 items F9 sans source suisse ; 236 sources de rappel courtes restent (353 avant) ; 6 abréviations développées.
- Points de vigilance : GT9-005 (INR < 1,5, fibrinogène « au-dessus de ») ; GT9-095 (prasugrel 10 mg à 74 ans et 66 kg) ; GT9-052 (sacubitril/valsartan 49/51 mg) ; FT9-038 (ssp F221 lâche) ; GT9-045 (question d'examen) ; références de mémoire (liste dans `sources/EXTRAITS.md`) ; listes de menus longs modifiées.

### A10. Lot 8 (après `RE4_CONTRE_AUDIT_INDEPENDANT.md`, sha256 68650b47…, commit c025312e)
- Périmètre : G/tour9 vague01–05 et F/tour9. Sauvegardes `avant_corrections_20261208j_*` (= état du lot 7). Scripts rejouables : `R_CORRECTIONS_20261208/lot8_common.py`, `lot8_F.py`, `lot8_G.py`, `lot8_G_r2.py` ; détail dans `RAPPORT_8.md` ; extraits verbatim dans `R_CORRECTIONS_20261208/sources/EXTRAITS.md` (section Lot 8, générée par `lot8_extraits.py`) ; sources locales dans `R_CORRECTIONS_20261208/sources/lot8/` ; inventaire `inventaire_traitements_lot8.csv`.
- **Priorité 1 — critiques** : GT9-052 (sacubitril/valsartan 24/26 mg 2×/j chez le patient naïf, titration, autres classes) ; FT9-028 (thiamine 200 mg ×3/j IV, KCl ≤ 40 mmol/l et ≤ 10 mmol/h).
- **Priorité 1 — doses ajoutées** : FT9-002, 004, 015, 023, 026, 030, 031, 039, 042, 043, 049, 051, 065, 071, 073, 082, 086, 093, 100 ; GT9-005, 008, 009, 014, 023, 041, 045, 047, 050, 058, 059, 060, 068, 079, 080, 081, 095.
- **Priorité 2 — R2 réécrits (45)** : GT9-005, 024, 030, 031, 032, 034, 037, 044, 046, 047, 048, 051, 058, 059, 060, 061, 062, 065, 066, 068, 070, 072, 073, 075, 076, 078, 080, 082, 083, 084, 085, 086, 087, 089, 090, 094, 095, 096, 097, 100 ; FT9-006, 026, 052, 067, 071 (sources).
- **Priorité 3 — autres** : FT9-038 (option B), FT9-090 (vignette), FT9-008 et FT9-075 (63), GT9-027 (« la dose »), GT9-073 (URL) ; marques retirées des textes notés (règle 67) : GT9-041, 052, 059, FT9-093.
- Points de vigilance : classement X de l'inventaire (1227 mentions) ; doses sans extrait primaire (aspirine GT9-095, cétirizine 10 mg GT9-008) ; GT9-060 (JTA/JES au lieu d'ATA) ; mi1 non appliqué (GT9-005).

### A11. Lot 9 (après `RE5_CONTRE_AUDIT_INDEPENDANT.md`, sha256 dd7cd60b…, commit 39d50264)
- Périmètre : G/tour9 vague01, 03, 04, 05 et F/tour9 modifiés (vague02 inchangée). Sauvegardes `avant_corrections_20261208k_*` (= état du lot 8). Scripts rejouables : `R_CORRECTIONS_20261208/lot9_common.py`, `lot9_F.py`, `lot9_G.py`, `lot9_extraits.py`, `lot9_fetch.py` ; détail dans `RAPPORT_9.md` ; sources locales `sources/lot9/` ; extraits `sources/EXTRAITS.md` (section Lot 9).
- **M1, doses ajoutées avec source verbatim** : FT9-047 (antituberculeux mg/kg ; pyridoxine 10–20 mg, notice contradictoire 50–75 mg dite), FT9-032, 040, 037, 038, 087 ; GT9-098, 060, 012, 018. Autres : FT9-034, 044, 046, 048, 058, 010, 029, 067, 024 ; GT9-078, 052, 014, 061, 056, 063, 013, 066, 092.
- **M1, relecture** : `revue_manuelle_hors_sujet_lot9.csv` (300 phrases distinctes, 434 mentions X de champs de prescription) ; `inventaire_traitements_lot9.csv`. À contre-auditer : les 41 « D* confirmé » (la dose du même médicament figure-t-elle vraiment ailleurs dans l'item ?) et les 5 « limites ».
- **M2** : `controle_doses_extraits.py` et sa sortie `controle_doses_extraits_lot9.txt` : 68 valeurs absentes de l'extrait et 45 items sans extrait local restent listés (non résolus).
- **M3** : FT9-049 et FT9-050 : sulfate ferreux 200 mg (65 mg de fer) un jour sur deux ; source Tardyferon retirée de FT9-049.
- **Marques** : 13 retirées des textes notés (règle 67) ; `controle_75` étendu (copie `controle_75_lot9.py`). Erreurs anciennes : règle 67 GT9-060, 094, 095 ; règle 24 GT9-081 ; « vrai » en Type A GT9-090, 091.
- **R2** : GT9-068, GT9-062 (fuites de sens) ; FT9-015, 086, GT9-093 (R2 qui redisaient la clé) ; FT9-009, 031 (sans dose).
- **Mineurs** : voir `RAPPORT_9.md` ; non corrigés : mi3 (en partie), mi4, mi12, mi17.
- Points de vigilance : GT9-003 (limite), items à conduite sans dose dans le champ (GT9-037, 043, 054, 059, 073 ; FT9-035, 045, 033, 079) ; aspirine GT9-095 et cétirizine GT9-008 sans extrait local.

### A12. Lot 10 (après `RE6_CONTRE_AUDIT_INDEPENDANT.md`, sha256 746530b3…, point de départ `148cf8cf`)
- Périmètre : F/tour9/qcm.json et G/tour9 vague01, 02, 03, 04 modifiés (vague05 inchangée). Sauvegardes `avant_corrections_20261208l_*` (= état `148cf8cf`). Scripts rejouables : `R_CORRECTIONS_20261208/lot10_corrections.py`, `fabriquer_controle_75_lot10.py`, `balayage_marques_lot10.py`, `ajouter_extraits_lot10.py` ; détail dans `RAPPORT_10.md` ; sources locales `sources/lot10/` ; extraits `sources/EXTRAITS.md` (section Lot 10).
- **Items à contre-auditer (12)** : FT9-031, FT9-047, FT9-049, FT9-050, FT9-051, FT9-079 (inchangé, vérifier l'alignement), GT9-008, GT9-012, GT9-027, GT9-060, GT9-074, GT9-080.
- **M1/M2** : FT9-049 (clé = fer oral quotidien, option E réécrite), FT9-050 (conduite quotidienne ; rappel 2), FT9-051 (200 mg = 65 mg), FT9-079 : BSG 2021 (l. 150, 522, 442–447 de `sources/lot7/bsg2021_pmc8515119.txt`).
- **M3** : GT9-060, propranolol 60–80 mg toutes les 4 h (De Leo, Lancet 2016, tableau 4 ; Elmenyar 2023). L'ATA 2016 en texte intégral n'a pas été relue.
- **M4** : GT9-012, capsaïcine 0,025 % 3 fois par jour pendant 4 semaines (S2k tableau 9 : prurit aquagénique ; Wallengren 1991 : notalgie).
- **M5** : marques retirées (FT9-031 Ankermann, GT9-074 Saroten, GT9-080 Zometa, GT9-027 [Synacthen]) ; détecteur `controle_75_lot10.py` et second balayage `balayage_marques_lot10.py`.
- **Mineurs** : FT9-047 (50–75 mg dite ; 100 mg curatif, CDC), FT9-051, GT9-008 (hors AMM), FT9-031 (dose dans la clé). Non corrigés : m4 (avertissements préexistants, jsonschema absent), m5 (extraits : 67 valeurs absentes, 43 items sans extrait).
- Points de vigilance : le « 3 fois par jour pendant 4 semaines » de GT9-012 ne vient pas d'une recommandation propre à la notalgie ; propranolol sans texte ATA ; GT9-031 « 1 mg » = 1 000 µg.

## B. Points à vérifier (rejeu indépendant, sans reprendre les chiffres de l'auteur)

1. **Intégrité** : sha256 des fichiers ci-dessus ; diff item par item entre sauvegarde et état final : seuls les items déclarés changent ; ids, ordre, lettre de clé (`correct`), `ssp`, `caracteristiques`, `sequence`, `media` inchangés ; pour la migration, tout sauf `rappels` identique et pour chaque rappel `terme`, `survol`, `sources` identiques.
2. **Anti-clone** : `python3 _outils/essaim/anti_clone.py <fichier> --out <rapport.json> --quiet` sur G/tour9/vague03 ; les 7 items doivent être < 0,48 (niveau A_RELIRE possible pour GT9-044, -045, -054) ; chercher aussi de nouvelles collisions avec les autres vagues et les banques voisines (G10V05, F15V05).
3. **Contrôles** : `verifier_items` (0 hit), `controle_75` (comparer les erreurs avec les sauvegardes : aucune erreur nouvelle ; les erreurs de schéma `rappels` doivent avoir disparu), ratio clé / 2e plus long distracteur ≤ 1,15, clé strictement la plus longue ≤ 25 %, réponses de menu long présentes dans `_referentiels/longmenu_listes.json`, clés de `pourquoi_pas` = lettres non clés (menu long : = voisins), vignette ≥ 40 mots, aucun nom de marque, termes suisses, mention « agent » absente.
4. **Fond médical des 7 items (relire contre les sources)** :
   - GT9-044 : insuline IV différée tant que K+ < 3,3 mmol/l, KCl IV 10–30 mmol/h (RPC23a Vaud 2016, Kitabchi 2009) ; bicarbonate déconseillé si pH ≥ 7,0 ; la vignette (pH 7,08, bicarbonates 7 mmol/l, K+ 2,9) justifie bien « sévère » et K+ < 3,3.
   - GT9-045 : angio-œdème bradykinique sous IEC, sans urticaire, résistant aux antihistaminiques et aux corticoïdes (Muller & Harr, Rev Med Suisse 2016) ; les 5 voisins sont bien exclus par la vignette.
   - GT9-049 : polymyalgia rheumatica, critères EULAR/ACR (mediX PMR) ; nouveaux voisins (polyarthrite rhumatoïde, vascularite, arthrose, lymphome non hodgkinien, endocardite infectieuse) : plausibles mais non sourcés, à juger ; vérifier que la vignette exclut l'artérite à cellules géantes sans la proposer.
   - GT9-050 : séquence GT9-S03 (050-051-052) toujours cohérente (même patient, mêmes antécédents, infarctus ancien, valeurs reprises) ; la radiographie `media_d93b85ad.jpg` correspond à « cardiomégalie et surcharge » ; remplacement d'« aspirine » par « acide acétylsalicylique » (règle marques).
   - GT9-054 : carence en B12 ; schéma jours 1, 3, 5, puis hebdomadaire 1 mois, puis tous les 1–3 mois (mediX Vitamin B12-Mangel, màj 01/2019 : « bariatrische Operation » = patient à risque) ; la clé indique la cyanocobalamine (Vitarubin superconc. selon mediX) ; vérifier la cohérence avec le frottis `media_dc59d0a8.jpg`.
   - GT9-055 : 5-HIAA urinaire pour syndrome carcinoïde (CHUV, Rev Med Suisse 2012) ; chromogranine A sous IPP non interprétable ; gastrinémie sous IPP.
   - GT9-057 : CPP art. 253 (annonce de mort suspecte, ministère public, corps en l'état) ; contexte désormais vaudois (conduite_suisse : levée de corps par le ministère public, CURML) ; vérifier l'exactitude de cette phrase vaudoise, écrite sans source dédiée.
5. **Images** : GT9-045 (`media_b1aaf82c.jpg`, œdème labial, homme à peau noire : la vignette décrit un homme originaire du Cameroun), GT9-050 et GT9-054 : l'image correspond à la vignette et ne contredit pas la nouvelle version.
6. **Migration** : `fenetre` = `survol` est une copie sans texte nouveau ; juger si c'est acceptable pour le schéma (valeur sémantique de la fenêtre) et si le rendu des fenêtres de l'examen n'est pas dégradé.
7. **JOURNAL** : lignes du 08.12.2026 15:50 et 16:18 (Zurich) cohérentes avec les sha ; rapports `R_CORRECTIONS_20261208/RAPPORT_2.md` et `RAPPORT_3.md`.
8. **Lot 3** : rejeu `python3 _outils/essaim/anti_clone.py G/tour9/vagueNN_qcm.json --out … --quiet` pour NN = 01 … 05 (les 30 items < 0,48 hors voisins de `G/tour11`) ; diff item par item avec `avant_corrections_20261208c_*` (seuls les 30 items changent ; `correct`, motif Kprime, réponse de menu long, `sources`, `credit`, `credit_url`, `ssp`, `sequence`, `media.fichier` identiques) ; `verifier_items` 0 hit ; `controle_75` : aucune erreur déclarée sur les 30 items, aucune erreur nouvelle sur les 70 autres ; ratio clé / 2e plus long ≤ 1,15 ; clé strictement la plus longue ≤ 25 % (vague01 1/11, vague02 0/11, vague04 1/14 ; vague03 3/11 et vague05 2/11 inchangés, déjà présents) ; relecture médicale des 30 items, en particulier les points de vigilance de A4.

9. **Lot 4, phase A** : diff item par item avec les sauvegardes `…20261208d_*` (seuls les 21+3 items de A5 changent ; `correct` inchangé partout) ; relire chaque constat C1, C2, M1–M4, m1–m6, m8 du contre-audit et dire s'il est levé ; rejouer anti-clone (avec et sans `G/tour11`), `verifier_items`, `controle_75` (diff avec les sauvegardes), ratio, clé la plus longue (séquences A incluses, comme dans `rejeu_independant/ctrl.py`), voisins de menu long, `plus_fausse` désignant une option existante, doses contre les sources citées.

10. **Lot 4, phase B** : diff item par item avec `F/tour9/avant_corrections_20261208e_qcm.json` (`correct`, format, `reponse_attendue` inchangés) ; fond des 31 items réécrits contre la sauvegarde (aucune donnée décisive perdue ou changée) ; anti-clone avec et sans `G/tour11` ; `verifier_items` ; `controle_75` (0 erreur de schéma, rien de nouveau) ; ratio et clé la plus longue ; voisins LM ; pourquoi_pas et plus_fausse ; séquence FT9-079/080 ; qualité des 98 rappels dérivés.

11. **Lot 5** : diff item par item avec les sauvegardes `…20261208f_*` (`correct` et format inchangés) ; doses contre les sources citées (`sources/EXTRAITS.md`, section lot 5) ; anti-clone avec et sans `G/tour11` (GT9-024 et GT9-071 < 0,48 ; 0 BLOQUANT) ; les 10 réorientés F/tour9 n'ont plus de vrai doublon pédagogique ; aucun rappel 2 ne dévoile la clé ; `verifier_items` 0 ; `controle_75` rien de nouveau ; ratio, clé la plus longue, pourquoi_pas, plus_fausse, enum `noeud`.

12. **Lot 6** : diff item par item avec les sauvegardes `…20261208g_*` (`correct`, format, ids inchangés ; seuls les items de A8 changent) ; B12 contre mediX 05/2023 (FT9-033, GT9-054) ; FT9-007 R2 contre SSGO n° 50 ; FT9-037 contre l'amendement 2016 ; lecture des 77 R1 réécrits et des 6 R2 réécrits : aucun ne doit nommer la clé ni son mécanisme (juger aussi le caractère « notion amont » : utile sans dévoiler) ; GT9-071 : dose et débit du potassium contre HUG, cible ESC 2022, cohérence vignette/options, plus_fausse = C, voisin GT8-080 ; sources des 400 rappels : aucune interne, références plausibles et pertinentes (signaler les mappages d'item inadaptés) ; anti-clone avec et sans `G/tour11` ; `controles.py` (diff avec sauvegardes), ratio, clé la plus longue, pourquoi_pas, plus_fausse, enum `noeud` ; signaler les R1 de G9 non réécrits qui dévoilent encore la clé (liste dans `RAPPORT_6.md`, résiduels).

13. **Lot 7** : diff item par item avec les sauvegardes `…20261208h_*` (`correct`, format, ids, `ssp`, `sequence`, `media` inchangés, sauf FT9-067 et GT9-045 : menu long, nouvelle clé) ; chaque dose de A9 contre ses sources (`sources/EXTRAITS.md`, section lot 7 ; `sources/lot7/`) ; reprendre la recherche des traitements sans posologie dans F9 et G9 (clé, pourquoi_juste, conduite_suisse, lecture_examen) ; lecture des 59 R1 et des 35 R2 de G9 : aucun ne doit nommer ni paraphraser la clé (critère large), références plausibles et réelles (Crossref : 53 sur 73 confirmées) ; les 6 réorientations (FT9-038, 064, 067, 090, 095, GT9-045) : plus de doublon fonctionnel avec FT10-065, FT7-015, FT8-022, FT14-054, ST22-024, ST2-013, et cohérence vignette/question/options/ssp ; anti-clone avec et sans `G/tour11` (0 BLOQUANT attendu) ; `controle_75` en diff (rien de nouveau) ; ratio, clé la plus longue, lettres de clé ; listes de menus longs.

14. **Lot 8** : diff avec `…20261208j_*` ; chaque dose de A10 contre `R_CORRECTIONS_20261208/sources/EXTRAITS.md` (section Lot 8) et le fichier local cité ; échantillon des lignes X de `inventaire_traitements_lot8.csv` (justification acceptable ou non) ; relire les 45 R2 (aucun ne nomme ni ne paraphrase la clé, ni ne tranche une option) ; anti-clone avec et sans `G/tour11` ; `controle_75` en diff.

15. **Lot 9** : diff avec `…20261208k_*` (`correct`, format, ids, `ssp`, `sequence`, `media` inchangés) ; chaque dose de A11 contre `sources/EXTRAITS.md` (section Lot 9) et le fichier local cité ; rejouer `controle_doses_extraits.py` et vérifier que les valeurs « retrouvées » le sont bien dans la source, pas seulement dans l'extrait ; reprendre les 41 « D* confirmé » et les 5 « limites » de `revue_manuelle_hors_sujet_lot9.csv` ; relire FT9-049/050 (une seule valeur de fer) ; relancer `controle_75` (règles 24 et 67) et chercher d'autres marques dans les textes notés.
16. **Lot 10** : diff item par item avec `…20261208l_*` (seuls les 12 items de A12 changent ; `correct`, format, ids, `ssp`, `sequence`, `media` inchangés) ; chaque dose de A12 contre `sources/EXTRAITS.md` (section Lot 10) et le fichier local cité (ouvrir `sources/lot10/`) ; rejouer `balayage_marques_lot10.py` ET le détecteur `controle_75_lot10.py`, puis chercher à la main d'autres marques (liste élargie, mots entre crochets) dans F9 et G9 ; vérifier que FT9-049 est cohérent (option E, réponse, explication, conduite, lecture d'examen) et que FT9-050, 051, 079 donnent le même schéma ; juger le schéma capsaïcine de GT9-012 et la dose du propranolol (GT9-060) à la source ; anti-clone avec et sans `G/tour11`, `verifier_items`, `controle_75` (diff avec les sauvegardes), ratio, clé la plus longue, lettres.

## C. Réserves déjà connues (ne pas les compter comme nouvelles)
- Anti-clone : les 30 items de A4 sont corrigés (tour11 exclu) ; hors périmètre, aucun autre item de G/tour9 n'est ≥ 0,48 au 08.12.2026 16:16 (tour11 présent ou non), mais le résultat dépend des fichiers voisins et doit être relancé avant publication. 26 items du lot 3 sont à A_RELIRE (0,40–0,48).
- `controle_75` : nombreuses erreurs de caractéristiques déclarées sur les autres items de G/tour9 (non modifiés), présentes avant ces corrections ; erreurs de schéma `noeud` (GT9-085, -087, -090, -091) sur vague05 non corrigées.
- F/tour9 : 150 renvois vers `_sources/extraits/*.txt` (dossier absent) ; l'archive zip de la branche contient encore l'ancien chemin `F/tour9/G/tour9` ; redondance conceptuelle GT10-094 / FT9-052 / OT13-007.
- Seules les sources lues sont des pages publiques ; textes intégraux AIPS, SSGO, LUKS, KSW, RCOG, Onkopedia conservés en local uniquement.

## D. Livrable attendu
Un fichier signé `CONTRE_AUDIT_INDEPENDANT.md` dans ce dossier (pour le re-contre-audit du lot 4 : `RE_CONTRE_AUDIT_INDEPENDANT.md` ; pour le lot 5 : `RE2_CONTRE_AUDIT_INDEPENDANT.md` ; sans écraser les précédents) : verdict (CONFORME / CONFORME AVEC RÉSERVES / NON CONFORME), un tableau écart par écart avec la méthode de rejeu, le nom de l'auditeur et son indépendance vis-à-vis de l'auteur, le sha256 du fichier. Ne pas modifier les fichiers audités : toute correction passe par un nouveau lot.
