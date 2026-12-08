# RAPPORT 4 — corrections après le contre-audit indépendant (08.12.2026)

Référence : `CA_CORRECTIONS_20261208/CONTRE_AUDIT_INDEPENDANT.md` (sha256 0900e749…, verdict BLOQUANT sur le lot 3). Contre-audit non réalisé par l'auteur.

## Phase A — lot 3 et réserves (script rejouable `lot4_phaseA.py` + `lot4_lib.py`, depuis les sauvegardes `avant_corrections_20261208d_*`)

| Constat | Item | Correction |
|---|---|---|
| C1 | GT9-062 | Poids 72 kg ajouté ; dose : artéméther-luméfantrine 20/120 mg, 4 cp par prise (≥ 35 kg) avec repas gras, **10 prises** à 0, 8, 24, 36, 48, 60, 72, 84, 96 et 108 h (40 cp ; Swiss TPH 01.09.2026, tableau II, relu dans le PDF). L'AIPS Riamet prévoit 6 prises en 3 jours (0–60 h, 24 cp) : écart expliqué dans la correction ; la clé (c faux) reste juste. Citations ajoutées aux deux sources. |
| C2 | GT9-073 | Poids 82 kg ; carboxymaltose ferrique 1000 mg IV en une perfusion (dose unique ≤ 20 mg/kg, ≤ 1000 mg ; AIPS, extraits dans `sources/EXTRAITS.md`) ; prégabaline 75 mg le soir puis titration (150–450 mg/j), hors étiquette en Suisse (Kwatra 2018, tableau 2 ; restless-legs.ch). Aucune source suisse avec dose trouvée : réserve. |
| M1 | GT9-035 | pourquoi_pas A (texte du contre-audit) et B réalignés sur les options actuelles. |
| M2 | GT9-063, GT9-077 | plus_fausse → Mastocytose systémique ; → Hémorragie intracérébrale (voisins existants). Piège de 063 réaligné. |
| M3 | GT9-025 | Clé : « Défaut de sécrétion de l'hormone antidiurétique par une lésion de la région sellaire » (la formule proposée « Déficit central en arginine-vasopressine… » recopiait GT6-049 : 0,608 BLOQUANT) ; C : « Potomanie psychogène avec polyurie hypotonique de dilution » (« natrémie basse » retiré). Ratio 1,024 ; anti-clone 0,440. |
| M4 | GT9-044 | Clé raccourcie (« …sous potassium IV ») : vague03 3/14 (méthode du contre-audit, séquences A incluses). |
| m1 | 069, 071, 072, 073, 075, 078 | Remplissage biographique remplacé par une donnée clinique non décisive (poids et HbA1c ; T° et SpO2 ; à jeun ; poids et lisinopril ; SpO2 de la veille ; atorvastatine). |
| m2 | GT9-069 | Conduite chiffrée selon le protocole HUG 2024 (EDKA sous iSGLT2, p. 9) : G5 % 100–1000 ml/h, insuline 0,1 U/kg bolus + 0,1 U/kg/h, K+ 20–30 mmol/h si < 3,3, pas de bicarbonate si pH ≥ 6,9, cible cétonémie < 0,6 ; « de mémoire » supprimé ; non-reprise de l'iSGLT2 (contre-indication définitive selon HUG ; l'ancienne phrase « reprise une fois stable » contredisait ce protocole). Source ajoutée. |
| m2 | GT9-070 | Lorazépam 2–4 mg IV (ou 0,05 mg/kg) en dose initiale si agitation (AIPS Temesta Injection) ; source ajoutée. |
| m3 | 019, 069, 072 | « Le glimépiride » ; « réalimentée » (phrase réécrite) ; « plâtre cruro-pédieux ». |
| m4 | 054, 063/065, 069, 071, 076 (+ 043, 074, 081) | Marques remplacées par la DCI hors sources (Vitarubin, Soolantra, Hedrin, Paranix, Jardiance, Kétalgine, Imigran ; en plus Dantrolen/Agilus, Lyrica — règle 67 de 074 désormais conforme —, Shingrix). |
| m5 | GT9-078, GT9-063 | Clé sans écho de la vignette ; C sans « hypoalbuminémie » ; vignette 063 en near-miss (signes positifs au lieu d'exclusions une à une). |
| m6 | GT9-021, GT9-075 | Ambulance du 144 au lieu de la Rega ; « mort non naturelle (accident, effet tardif de la chute) » dans la clé, la réponse et le pourquoi_juste. |
| m8 | FT15-087, -092, -096 | noeud « conduite » → « abstention » (clé = surveillance ou report du traitement). |

Non traités (hors demande) : m2 sources des pourquoi_pas de 011, 045, 049, 063, 077 et phrase vaudoise de 057 ; m6 GT9-057 ; m7 fenetre = survol ; GT9-066 contient le mot « agent » (préexistant).

### Contrôles (rejoués après écriture)
- verifier_items : 0 partout. controle_75 : aucune erreur nouvelle (diff sauvegarde d → état) ; 2 erreurs disparues (GT9-074 règle 67) ; 3 erreurs de schéma disparues (FT15 noeud).
- Ratio ≤ 1,15 partout (séquences A incluses). Clé strictement la plus longue : v01 1/14, v02 1/14, v03 3/14, v04 1/14, v05 2/14, F15V05 3/14.
- Anti-clone, avec et sans G/tour11 : aucun BLOQUANT ; maxima v01 0,474, v02 0,468, v03 0,470, v04 0,474, v05 0,439, F15V05 0,478. Détail : `anti_clone_lot4A_20261208d.json`.
- Clés pourquoi_pas = lettres non-clés (A) ou voisins (LM) ; plus_fausse désigne une option existante : conforme sur G/tour9.
- Items modifiés (diff de sha par item) : exactement ceux listés ci-dessus.

## Phase B — F/tour9/qcm.json (script rejouable `lot4_phaseB.py` + `lot4_lib.py`, depuis `F/tour9/avant_corrections_20261208e_qcm.json`, sha256 18da737c…)

| Volet | Correction |
|---|---|
| Anti-clone | 30 BLOQUANT → 0. 31 items réécrits (les 30 + FT9-027, voisin interne de FT9-029) : 001, 003, 004, 006, 007, 008, 009, 010, 015, 027, 029, 032, 033, 036, 038, 039, 058, 064, 067, 071, 079, 085, 089, 090, 092, 093, 095, 097, 098, 099, 100. Leviers : vignette reformulée (mêmes données décisives), question, cible/cible_nom, `discrimines` paraphrasés, options reformulées, `reponse` complétée d'une justification ; LM 003, 006, 067 : 2/2/1 voisins remplacés par d'autres entrées de `longmenu_listes.json`, pourquoi_pas réécrits. Clé (`correct`, `reponse_attendue`) et fond inchangés. |
| noeud | 45 valeurs hors liste : conduite → traitement 11, urgence 9, examen 5, prevention 4, abstention 3, ethique_droit 1 ; examen discriminant → examen 7 ; valeur → examen 5. |
| media.type | 8 hors liste : 005, 035 frottis ; 037, 058 radiographie ; 040, 042, 097 photo_clinique ; 096 ct. |
| rappels | Prémisse corrigée : les 98 rappels étaient déjà au format objet ; le défaut réel était `minItems 2` (1 seul rappel). Ajout d'un 2e rappel dérivé de l'item : terme = cible_nom, survol = lecture_examen, fenetre = 1re phrase de pourquoi_juste, sources = celles du 1er rappel. |

### Contrôles (rejoués après écriture)
- verifier_items : 0. controle_75 : 0 erreur de schéma (avant : rappels ×98, noeud ×45, media ×8) ; aucune erreur nouvelle (diff sauvegarde e → état) ; avertissements règle 2 : 21 → 19.
- Ratio ≤ 1,15 partout ; clé strictement la plus longue 10/64 → 7/64.
- Anti-clone avec et sans G/tour11 : 0 BLOQUANT (52 A_RELIRE, 48 OK). 22 items A_RELIRE ont un score ≥ 0,48 avec noeud < 0,30 (max FT9-001 0,608) : non bloquants selon l'outil, à juger. Détail : `anti_clone_lot4B_20261208e.json`.
- `correct`, format, `reponse_attendue` inchangés (100/100) ; voisins LM dans la liste ; clés pourquoi_pas = non-clés ; plus_fausse valide ; séquence 079/080 cohérente (même patiente, mêmes valeurs).
- Items modifiés (sha par item) : 98/100 (rappels).
