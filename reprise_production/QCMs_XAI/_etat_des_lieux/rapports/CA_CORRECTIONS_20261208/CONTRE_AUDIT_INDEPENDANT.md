# CONTRE-AUDIT INDÉPENDANT — corrections du 08.12.2026 (PR 781 : lots 1, 2, 3, migration des rappels, F15V05, G10V05)

- Date : 08.12.2026, 16:31 (Europe/Zurich).
- Auditeur : sous-agent exécutant « contre-auditeur médical indépendant ». Il n'est ni l'auteur des corrections, ni le rédacteur des items, et n'a pas réalisé le contre-audit antérieur (CONTRE_AUDIT.md).
- Règles appliquées : `_skills/contre-audit-integrite-agent`, `regles-production-qcm-efmh`, `redaction-contenu-medical-source`.
- Objet audité : les fichiers présents sur la box. Le clone local est sur `reprise-production-20261207` (3c8a6714), et `QCMs_XAI/` y est non suivi. La branche `qcm-f15v05-g10v05-corrections-20261208` (0113ef88) est absente localement : la concordance entre ces fichiers et le head de la PR n'est **pas** vérifiée, faute d'accès à GitHub.
- Aucun item n'a été modifié. Scripts et sorties du rejeu : `rejeu_independant/`. Les anti-clones ont été rejoués avec et sans `G/tour11`, une racine filtrée par liens symboliques servant pour le rejeu sans tour11.

## Verdict

**BLOQUANT** pour le lot 3 (30 items de G/tour9), en raison de 2 écarts CRITIQUES (dose absente) et de 4 écarts MAJEURS.
- Lot 1 (FT9-052, FT9-057, GT9-042) : **VALIDÉ**.
- Migration des rappels : **VALIDÉ AVEC RÉSERVES**.
- Lot 2 (7 items de G/tour9/vague03) : **VALIDÉ AVEC RÉSERVES**.
- F15V05 et G10V05 : **VALIDÉ AVEC RÉSERVES**.
- Publication de G/tour9 : à suspendre jusqu'à un lot correctif qui traite C1–C2 et M1–M4, suivi d'un nouveau contre-audit.

## 1. Intégrité (rejouée)

- Les sha256 des 18 fichiers concordent avec le brief et avec le JOURNAL : F/tour9, G/tour9 vagues 01–05 et sauvegardes, G10V05 (d3aa4a07…b112), F15V05 (88ff166c…34d2).
- Diff item par item sur toutes les étapes : ids, ordre et nombre identiques. **Seuls les items déclarés changent** :
  - F/tour9 : 2 items ;
  - vague03, lot 1 : 1 item ;
  - vague03, lot 2 : 7 items ;
  - migration : 80 items, champ `rappels` seul ;
  - lot 3 : 7, 9, 1, 12 et 1 items.
  - La lettre ou le motif de la clé (`correct`) est identique partout.
  - `ssp`, `sequence`, `format`, `sources`, `credit`, `credit_url` et `media.fichier` sont identiques.
  - Changements déclarés : `media.type` (GT9-062, -077), voisins LM (GT9-011, -045, -049, -063, -077) et caractéristique 63 retirée (GT9-029, -058).
- Migration : 160 rappels. `terme`, `survol` et `sources` sont identiques et `fenetre` est égal à `survol` (0 écart). Les erreurs de schéma `rappels` passent de 40 à 0 sur chaque vague 02–05 (jsonschema installé dans un venv local).
- Les sha d'items du brief concordent (échantillon des 37 items).

## 2. Contrôles rejoués

| Contrôle | Résultat |
|---|---|
| verifier_items | 0 hit sur F/tour9, G/tour9 v01–v05, G10V05 et F15V05 |
| controle_75 | aucune erreur nouvelle ; 0 erreur déclarée sur les 40 items du périmètre ; 107 erreurs disparues |
| Schéma complet (jsonschema) | aucune erreur nouvelle ; restent les erreurs connues `id` (GT*) et `correction` (credit), et `noeud` (GT9-085, -087, -090, -091) ; **FT15-087, -092 et -096 ont `noeud = "conduite"` (hors enum, non signalé jusqu'ici)** |
| Anti-clone, seuil 0,48, sans tour11 | G/tour9 v01–v05 : 0 BLOQUANT (max 0,474) ; G10V05 : 0 (max 0,454) ; F15V05 : 0 (max 0,478, FT15-082/FT15-097, intra-vague) ; FT9-052 : 0,454 ; FT9-057 : 0,472 |
| Anti-clone, avec tour11 (état à 16:2x) | idem : GT9-075 vaut désormais 0,392 (GT11-006 ne le bloque plus) |
| Ratio clé/2e ≤ 1,15 | **GT9-025 : 1,173** (introduit par le lot 3 ; 1,03 avant) ; tous les autres ≤ 1,15 |
| Clé strictement la plus longue ≤ 25 % | **vague03 : 4/14 (29 %)**, introduit par le lot 2 (2/14 à l'origine ; GT9-044, -050, -054 ajoutés) ; v01 1/14, v02 1/14, v04 1/14, v05 2/14, F/tour9 13/73, G10V05 0/16, F15V05 3/14 |
| Menus longs | réponses et voisins présents dans `longmenu_listes.json` ; clés de `pourquoi_pas` = voisins |
| Équilibre | lettres A–E équilibrées ; K′ : chaque position juste 2/4 (v05 : d 1/4, inchangé) |
| media.type / noeud | GT9-062 → `frottis`, GT9-077 → `ct`, GT9-075 → `ethique_droit` : conformes à l'enum ; GT9-089 a `noeud = ethique_droit` (conforme) et `redaction.bruit` ajouté |

## 3. Fond médical

- **Lot 1, conforme aux sources relues localement** :
  - FT9-052 : AIPS Ferinject 06/2025, dose unique ≤ 1000 mg et ≤ 20 mg/kg, fractionnement à une semaine au moins, poids d'avant la grossesse ; SSGO n° 77.
  - FT9-057 : Onkopedia MGUS, état septembre 2026, tableau 5 (6 mois, puis annuel ou sur symptômes).
  - GT9-042 : LUKS ≥ 37+0 SA, KSW 1000 mg 2×/j, RCOG 2022 (40–99 → 38–39 SA ; AUDC sans bénéfice périnatal, grade A).
- **Lot 2** :
  - GT9-044 : K+ < 3,3 avant l'insuline, KCl 10–30 mmol/h.
  - GT9-045 : IEC, absence de réponse aux anti-H1 et aux corticoïdes ; image d'un homme à peau noire, cohérente avec la vignette.
  - GT9-049 : critères EULAR/ACR réunis ; ACG exclue sans être proposée ; prednisone 20 mg/j.
  - GT9-050 : séquence S03 cohérente (même patient, même ville, valeurs reprises en étapes 2 et 3).
  - GT9-054 : bypass gastrique, cohérent avec la carence en B12 et un frottis à neutrophiles hypersegmentés ; schéma mediX avec dose.
  - GT9-055 : 5-HIAA ; CgA et gastrine faussées sous IPP.
  - GT9-057 : art. 253 CPP ; levée de corps ordonnée par le MP et confiée au CURML dans le canton de Vaud, ce qui est exact sur le fond mais non sourcé ; T 27 °C, lividités fixées et rigidité concordent avec un décès de plus de 10 h, compatible avec « interpellé la veille ».
  - Aucune erreur de clé.
- **Lot 3** : relecture des 30 items. Aucune clé fausse. Les chiffres cosmétiques ne franchissent aucun seuil cité : ferritine 1 850 (> 300), DFG 41 (> 30), PAL 385, pH 7,09 / glycémie 12,6 (< 14), CK 22 600, ferritine 48 (< 75), NT-proBNP 74 (< 125).
- **Séquences** : S01 (003–005) et S02 (025–027) restent cohérentes (même homme de 44 ans, natrémie 148 → 149 → 150). Les pronoms sont corrects, sauf m3.
- **Voisins de menu long ajoutés sans source** (GT9-011, -063, -077) : leur contenu est médicalement exact (connaissance générale), mais non sourcé ; voir m2.
- **Caractéristique 63 retirée** de GT9-029 et GT9-058 : justifié, aucune source suisse n'est citée ; contrôle_75 est désormais propre sur ces items.
- **Images** : `G/tour9/media/` est absent du kit. Le contrôle visuel de GT9-001 (patient devenu un homme), -003, -007, -045, -050, -054, -062, -063, -065, -071 et -077 est impossible (réserve connue).

## 4. Écarts, par gravité, avec la correction proposée

### CRITIQUES (dose absente) — lot 3, défauts préexistants dans des items modifiés
- **C1 — GT9-062 (paludisme non compliqué)** : le traitement retenu (artéméther-luméfantrine sur 5 jours) n'a aucune dose.
  - Ajouter dans `pourquoi_juste` et `conduite_suisse` : « artéméther-luméfantrine 20/120 mg, 4 comprimés par prise pour un poids ≥ 35 kg, à 0, 8, 24, 36, 48, 60, 72, 84, 96 et 108 h (10 prises, 40 comprimés), avec un repas gras ».
  - Source : Swiss TPH/SSTTM, Malaria Treatment Recommendations, 1er septembre 2026, tableau II (relue en ligne par l'auditeur).
- **C2 — GT9-073 (augmentation dans le SJSR, ferritine 48 µg/l)** : la clé « fer IV (carboxymaltose ferrique) » et le relais par gabapentinoïde n'ont aucune dose.
  - Ajouter : « carboxymaltose ferrique 1000 mg IV en une perfusion (dose unique ≤ 20 mg/kg ; AIPS Ferinject) ».
  - Ajouter aussi la dose initiale du gabapentinoïde, prise dans la source citée (RMS 2026, Pedrazzini) ou dans l'AIPS.

### MAJEURS
- **M1 — GT9-035** : l'option A a été réécrite (« Cocher la mention "cause indéterminée"…, sans autre démarche »), mais `pourquoi_pas.A` est resté sur l'ancienne option (« incompatible avec une attestation de mort naturelle »).
  - Réécrire pp[A] : « Cocher "indéterminée" est juste, mais ne suffit pas : une mort indéterminée doit être annoncée à la police ou au ministère public (SGRM 2023). »
- **M2 — GT9-063 et GT9-077** : `plus_fausse` désigne un voisin qui n'existe plus.
  - GT9-063 : « Syndrome carcinoïde » est cité, et sa justification invoque l'« absence de diarrhée », qui a été retirée de la vignette.
  - GT9-077 : « Migraine » est cité.
  - Correction : aligner `plus_fausse` sur un voisin actuel (GT9-063 : Érysipèle ou Mastocytose systémique ; GT9-077 : Hémorragie intracérébrale).
- **M3 — GT9-025** : le ratio clé/2e vaut 1,173 (> 1,15) et la clé est la plus longue ; la parenthèse « (anciennement DI central) » désigne la réponse.
  - Clé proposée : « Déficit central en arginine-vasopressine sur lésion hypothalamo-hypophysaire ».
  - Ajuster C : « Polydipsie primaire psychogène avec polyurie hypotonique » ; retirer « et natrémie basse », qui contredit la vignette et caricature l'option.
- **M4 — G/tour9/vague03** : la clé est strictement la plus longue dans 4 items sur 14 (29 % > 25 %) depuis le lot 2.
  - Raccourcir la clé, ou allonger un distracteur parallèle, dans GT9-044, -050 ou -054 (une seule suffit pour revenir à 3/14 ≤ 25 %).

### MINEURS
- **m1 — bruit de remplissage anti-clone**, sans valeur clinique, contraire au « sans bruit textuel » (biographie, famille, loisirs) : GT9-069 (gymnase, mari ingénieur), -072 (colocation, mère en train), -073 (atelier, poutres), -075 (cartes, menuiserie), -078 (potager, voisine aide-soignante), -071 (« oublié de boire »). Remplacer par **une** donnée clinique non décisive (règle « 1 ou 2 données à hiérarchiser »).
- **m2 — sources** :
  - nouveaux `pourquoi_pas` non sourcés (GT9-011, -045, -049, -063, -077) et phrase vaudoise non sourcée (GT9-057) ;
  - GT9-069 : la conduite à tenir en cas d'acidocétose (« insuline IV avec glucose ») est sans dose et « de mémoire » ; GT9-070 : « benzodiazépines si agitation » est sans dose.
  - Correction : citer les sources (RPC23a Vaud déjà relue pour l'acidocétose ; FMS 2022 pour le syndrome malin des neuroleptiques) et ajouter une dose (par exemple, lorazépam selon l'AIPS).
- **m3 — langue** :
  - GT9-069 `conduite_suisse` : « réalimenté » → « réalimentée » ;
  - GT9-019 : « La glimépiride » → « Le glimépiride » ;
  - GT9-072 : « botte plâtrée haute, de la cuisse aux orteils » → « plâtre cruro-pédieux ».
- **m4 — marques hors sources** (règle 67) : Vitarubin® (GT9-054), Jardiance (GT9-069, dans le `pourquoi_juste` réécrit), Kétalgine (GT9-071), Imigran (GT9-076), Soolantra, Hedrin® et Paranix® (GT9-065, -063) → remplacer par la DCI, ou par « l'information professionnelle de <DCI> ».
- **m5 — indices de réponse** : GT9-078, la clé « …après la hausse de dose » reprend la vignette ; C « hypoalbuminémie débutante » contredit l'albumine à 43 g/l. GT9-063 : la vignette exclut chaque voisin un par un (paumes, ganglions, dermographisme). Reformuler en near-miss.
- **m6 — cohérence** :
  - GT9-021 : héliporté par la Rega vers Viège, qui n'a pas d'ECLS, alors que la clé est le transfert direct en centre ECLS ; écrire « amené par ambulance terrestre » ou retirer la Rega.
  - GT9-075 : « mort violente » → « mort non naturelle (accidentelle, conséquence tardive de la chute) », ce qui reprend la source valaisanne (« mort extraordinaire »).
  - GT9-057 : `setting = cabinet` → `centre_medico_legal` ou `prehospitalier` (préexistant).
- **m7 — migration** : `fenetre` est une copie de `survol`. C'est valide pour le schéma, mais n'apporte aucune valeur pédagogique (fenêtre redondante à l'examen). Enrichir `fenetre` par un lot dédié (2–3 phrases sourcées par rappel), sans bloquer.
- **m8 — F15V05** : `noeud = "conduite"` (FT15-087, -092, -096) est hors enum → `traitement` ou `examen` selon l'item.

### HORS PÉRIMÈTRE, signalé (préexistant)
- **F/tour9/qcm.json (déjà publié)** : **30 items BLOQUANTS** à l'anti-clone (jusqu'à 0,861 : FT9-003/FT11-036 ; FT9-100/ST19-047 0,831 ; FT9-099/FT10-069 0,777…), avec des voisins surtout en F tours 10–15. Les tours postérieurs semblent recopier F9 : il faut décider quel membre de chaque paire réécrire (de préférence le plus récent, non publié). F/tour9 garde aussi 98 rappels au format liste et 45 `noeud` hors enum : appliquer la même migration.

## 5. Conditions de levée du BLOQUANT
1. Un lot correctif traite C1, C2 et M1–M4, avec une sauvegarde, un script rejouable et le sha de chaque item.
2. Rejouer verifier_items (0), controle_75 (0 erreur nouvelle), le ratio ≤ 1,15, la clé la plus longue ≤ 25 % et l'anti-clone < 0,48 (avec et sans tour11).
3. Un nouveau contre-audit indépendant, limité aux items corrigés.
- Les écarts mineurs peuvent suivre dans le même lot, sans bloquer.
- Avant publication : vérifier que le head de la PR 781 contient exactement ces fichiers (sha ci-dessus) et fournir `G/tour9/media/` pour le contrôle visuel.

Signature : sha256 de ce fichier dans `CONTRE_AUDIT_INDEPENDANT.md.sha256`.
