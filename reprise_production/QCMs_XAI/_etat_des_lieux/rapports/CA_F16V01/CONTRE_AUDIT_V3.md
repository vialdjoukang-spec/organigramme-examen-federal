# Contre-audit ciblé v3 — F/tour16/vague01 (FT16-001 à FT16-020)

Contre-auditeur : Leona (indépendante, non auteur). Date : 2026-12-08, 17:58 (Europe/Zurich).
Fichier audité : `F/tour16/vague01_qcm.json`, sha256 `3601fabd86d57f5514be9bfe56c3c4f60e510bd37f371974009e0c08990c34d5`.
Dépôt : branche `qcm-g11v01-f16v01-20261208`, commit `0d79f98b` (17:44:57). Aucun item modifié, rien poussé.

## Verdict : **VALIDÉ AVEC RÉSERVES** — 0 critique, 0 majeur, 7 mineurs (dont 3 dans FT16-009)

Le majeur FT16-009 est levé pour l'essentiel, mais la conduite introduit deux seuils sans source. FT16-003 et FT16-013 sont levés sur le fond, avec des réserves de sourçage.

## Concordance dépôt / box
| Fichier | Dépôt (0d79f98b) | Box |
|---|---|---|
| F/tour16/vague01_qcm.json | 3601fabd86d57f55… | 3601fabd86d57f55… identique |
| CA_F16V01/CONTRE_AUDIT.md et V2, R_F16V01 (brief, rapport, scripts) | — | tous identiques |
La pointe de la branche sur le dépôt est bien `0d79f98b`.

## Contrôles rejoués (sorties dans `rejeu_independant/v3/`)
- `verifier_items` : 0 erreur. `controle_75` : 0 erreur de règle (avertissement « jsonschema absent » seul).
- Assembleur de l'auteur, sans `--write` : 20 « id déjà dans la banque » (attendu) ; ratio clé/distracteur max 1,13 (FT16-003).
- Citations verbatim : 82 citations, 4 échecs, tous des titres bibliographiques de FT16-014 entre « » (faux positifs déjà connus).
- Marques et villes : 0. FT16-010 : « Zurich » retiré du libellé de la source MQZH.
- `anti_clone.py` : 0 BLOQUANT, 9 A_RELIRE, max 0,489 (FT16-004 / OT2-039, nœud 0,09).
- Banque lue entre 17:49 et 17:58 : F/tour9 `6f6048327af99e64` (17:46) ; G/tour9 vague01 `6456457f9cd4e2f9`, vague02 `617c22a35b11a4d2`, vague03 `d3686a1d3ac83027`, vague04 `d8c190f9af402c34`, vague05 `95f116a40c3239d4` (modifiées à 17:56–17:57). Même réserve que pour G : l'empreinte d'index (`c3296061aab4`, « HIT ») n'a pas changé malgré ces modifications.

## Items prioritaires

**FT16-009 (acétazolamide, hypokaliémie) — majeur LEVÉ pour l'essentiel ; 2 mineurs nouveaux.**
- Vignette : créatinine 98 µmol/l. CKD-EPI 2021 recalculé (femme, 81 ans) : **50,0 ml/min/1,73 m²**. Exact. « Diurèse conservée » ajoutée.
- Conduite : KCl per os 30 mmol/j, présenté comme « bas de la dose préventive de l'AIPS (30–50 mmol/j) », non la dose corrective. La provenance est désormais exacte : `aips_kcl.txt` l. 99. Contrôles à 12 h puis 24 h.
- **m-F1 — seuil « pas de potassium retard si le DFGe est inférieur à 45 ml/min »** : absent de l'AIPS, qui cite « Niereninsuffizienz » sans seuil. Le seuil est présenté comme s'il venait de l'AIPS. *Correction* : supprimer « 45 ml/min » et écrire : « l'AIPS contre-indique ce KCl retard en cas d'insuffisance rénale, sans seuil chiffré ; à DFGe 50, dose prudente et surveillance rapprochée », ou citer un protocole hospitalier suisse qui fixe ce seuil.
- **m-F2 — deux seuils de kaliémie dans la même conduite** : « sous réserve d'une … kaliémie < 5,0 mmol/l » puis « arrêt du potassium si la kaliémie dépasse 4,5 mmol/l ». Aucun des deux n'est sourcé, et ils se contredisent. *Correction* : garder un seul seuil, par exemple « arrêt si K⁺ ≥ 5,0 mmol/l (limite supérieure de la normale) », ou citer la source du seuil retenu.
- Aussi : `lecture_examen` dit encore « Acétazolamide, insuffisance rénale », alors que la PJ dit « fonction rénale modérément réduite ». *Correction* : aligner sur la PJ.
- « en 2 à 4 prises » : l'AIPS le prévoit si la dose **dépasse** 30 mmol/j ; à 30 mmol/j exactement, c'est facultatif. Sans conséquence.

**FT16-003 (flutter) — LEVÉ sur le fond ; réserve de sourçage (mineur m-F3).**
La référence est désormais la source primaire : Van Gelder IC et al., Eur Heart J 2024;45:3314-414, doi:10.1093/eurheartj/ehae176 ; le nom « OpiCalc » a disparu. La copie `esc2024_af_vangelder.txt` contient bien « clinicians and patients should use the CHA 2 DS 2 -VA score to assist in decisions on OAC therapy » et « OAC are recommended in those with a CHA 2 DS 2 -VA score of 2 or more » (§ 6, fibrillation atriale). En revanche, la § 9.14 et la Recommendation Table 30 (flutter) n'y figurent pas : la copie est tronquée. Le contenu de la Table 30 est confirmé par le diaporama officiel ESC 2024 : « Oral anticoagulation is recommended in patients with atrial flutter at elevated thromboembolic risk… », classe I, niveau B. La PJ dit « seuil ≥ 2, § 6 et tableau 30 du flutter » : le tableau 30 ne chiffre pas de seuil, il parle de « risque élevé ». Le score de la patiente est 2 (âge 65–74 ans = 1, diabète = 1).
*Correction proposée* : ajouter à `sources/` une copie du diaporama officiel ESC 2024 ou de la Table 30, et citer sa phrase ; reformuler la PJ : « l'ESC 2024 recommande l'anticoagulation orale dans le flutter à risque thromboembolique élevé (Table 30, I B) ; pour la fibrillation atriale, un CHA₂DS₂-VA ≥ 2 définit ce risque (§ 6) ».

**FT16-013 (hémorragie protubérantielle) — LEVÉ sur le fond ; 2 mineurs.**
- Guideline ajoutée : Hemphill, Stroke 2015;46:2032-60. Citations retrouvées dans `hemphill_ich_2015.txt` : « Rapid neuroimaging with CT or MRI is recommended… (Class I; Level of Evidence A) » ; « … SBP between 150 and 220 mm Hg … acute lowering of SBP to 140 mm Hg is safe (Class I; Level of Evidence A) ».
- PA de la vignette : 224/122 → 204/112 mmHg, dans la plage 150–220 de la recommandation. Cohérent.
- **m-F4 — `lecture_examen` non mise à jour** : « … tétraparésie, PA 224/122, naloxone inefficace … ». *Correction* : remplacer par « PA 204/112 ».
- **m-F5 — source dépassée et copie tierce** : la guideline AHA/ASA 2022 (Greenberg, Stroke 2022, doi:10.1161/STR.0000000000000407) remplace celle de 2015 et reclasse cette baisse tensionnelle en 2b (B-R), pour une hémorragie légère à modérée ; elle déconseille une PAS < 130 mmHg. La copie locale est une transcription tierce (studyres.com). Ici GCS 5 : forme sévère, hors du champ « légère à modérée ». *Correction* : citer la guideline 2022 et écrire « cible de PAS 140 mmHg (plage 130–150), sans descendre sous 130 », ou nuancer : « selon l'AHA 2015 ; l'AHA 2022 la reclasse en 2b ». La clé (scanner) n'est pas touchée.

## Autres items modifiés (brief v3)
- **FT16-017** : créatinine 58 µmol/l ajoutée, « (DFGe > 90 ml/min/1,73 m²) ». **Mineur m-F6** : CKD-EPI 2021 recalculé (femme, 82 ans) = **87,7** ; CKD-EPI 2009 = 82,7 ; Cockcroft-Gault ≈ 40 ml/min (38 kg). Aucune formule ne donne > 90. *Correction* : écrire « DFGe ≈ 88 ml/min/1,73 m² (CKD-EPI 2021) » ou « fonction rénale conservée ». Le reste (potassium « selon la kaliémie et la fonction rénale ») est correct.
- **FT16-002** : « avec bactériémie » ajouté, ce qui justifie 6 g/j de céfazoline (AIPS : 4–6 g/j dans les infections graves comme la septicémie) ; « clairance estimée à 36 ml/min (dénutrition) ». Levé.
- **FT16-020** : pp[A] « l'AIPS, référence suisse, prévoit 10 mg IV dès un INR ≥ 9 ». Levé.
- **FT16-010** : ville retirée du libellé de source. Sans effet sur le contenu.

## Synthèse des écarts
| id | gravité | écart | correction |
|---|---|---|---|
| FT16-009 | mineur | seuil DFGe < 45 non sourcé, attribué à l'AIPS | supprimer le seuil ou citer un protocole |
| FT16-009 | mineur | seuils K⁺ 5,0 et 4,5 contradictoires | un seul seuil |
| FT16-009 | mineur | lecture_examen « insuffisance rénale » | aligner sur la PJ |
| FT16-003 | mineur | Table 30 non présente dans la copie ; « seuil ≥ 2 » attribué au tableau 30 | copie du diaporama ESC 2024 ; reformuler |
| FT16-013 | mineur | lecture_examen PA 224/122 | PA 204/112 |
| FT16-013 | mineur | AHA 2015 remplacée par AHA 2022 ; copie tierce | citer 2022, nuancer |
| FT16-017 | mineur | « DFGe > 90 » faux (≈ 88) | corriger le chiffre |

## Condition de levée
Corriger les mineurs ci-dessus (surtout FT16-009 et FT16-017), relancer les contrôles : la vague peut passer en **VALIDÉ**.
