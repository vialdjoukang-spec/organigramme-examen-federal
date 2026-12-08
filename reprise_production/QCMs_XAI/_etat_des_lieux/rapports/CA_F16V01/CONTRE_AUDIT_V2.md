# Contre-audit ciblé v2 — F/tour16/vague01 (FT16-001 à FT16-020)

Contre-auditeur : Leona (indépendante, non auteur). Date : 2026-12-08, 17:32 (Europe/Zurich).
Fichier audité : `F/tour16/vague01_qcm.json`, sha256 `1ad81765f209bfdebb5134bea8057e14d37afa3a2cd9b19707e7dc393c707c97`.
Aucun item modifié, rien poussé.

## Verdict : **VALIDÉ AVEC RÉSERVES** — 0 critique, 1 majeur (FT16-009) à corriger avant publication

Le critique et les cinq majeurs de la v1 sont levés, sauf FT16-009 (dose de KCl pour un DFG à 31), qui reste un majeur sous une forme nouvelle. Les priorités demandées : FT16-003 levé avec source primaire ; FT16-013 acceptable, source à renforcer.

## Contrôles rejoués (sorties dans `rejeu_independant/v2/`)
- `verifier_items` : 0 erreur. `controle_75` : 0 erreur de règle ; seule erreur de schéma : motif d'id `FT*` (connu).
- Assembleur de l'auteur, sans `--write` : seules erreurs « id déjà dans la banque » (attendu).
- Rapport longueur clé/distracteur, type A : maximum 1,129 (FT16-003), sous 1,15.
- `anti_clone.py` : 0 BLOQUANT, 9 A_RELIRE, max 0,48 (FT16-004/OT2-039, nœud faible). Fichier : `ac3_F_tour_vague01_qcm.json`.
- Banque lue à 17:31 : F/tour9/qcm.json `da6bca674b25d351` (inchangé depuis 16:59) ; G/tour9 vague01 `2b4deb76e52861c2`, vague02 `7872149930b72bc7`, vague03 `d3686a1d3ac83027`, vague04 `d8c190f9af402c34`, vague05 `68ec1247b6deb870` (modifiées à 17:30). L'anti-clone a été relancé après ce changement.

## Points prioritaires

**FT16-003 (flutter) — levé, source primaire trouvée.** La clé (ablation de l'isthme cavo-tricuspide + apixaban 5 mg ×2, CHA₂DS₂-VA = 2) est exacte ; l'AIPS confirme 5 mg ×2 (aucun critère de réduction : 71 ans, 64 kg, créatinine 92 µmol/l). La citation « OpiCalc » est une reproduction. Texte primaire lu : Van Gelder IC et al., 2024 ESC Guidelines for the management of atrial fibrillation, Eur Heart J 2024;45:3314-414 (doi:10.1093/eurheartj/ehae176, page de l'éditeur ; §9.14 « AF-CARE in atrial flutter », Recommendation Table 30 : anticoagulation orale recommandée dans le flutter à risque thromboembolique élevé, classe I, niveau B ; CHA₂DS₂-VA ≥ 2 : anticoagulation recommandée, Table 10 pour les points : âge 65–74 ans = 1, diabète = 1). Le PDF et PMC étaient inaccessibles (403, recaptcha) : le §9.14 a été confirmé par le sommaire et un extrait de recherche, pas par la lecture du tableau complet. *Correction proposée* : remplacer la source « recommandations reproduites par OpiCalc » par la référence Eur Heart J ci-dessus avec la citation de la Recommendation Table 30 et la formule de la CHA₂DS₂-VA ; supprimer le nom du site.

**FT16-009 (acétazolamide, hypokaliémie) — MAJEUR.** La conduite écrit : « chlorure de potassium per os 30 à 50 mmol/j en 2 à 4 prises (dose corrective de l'AIPS, 70–100 mmol/j, réduite vu le DFG à 31 ml/min) ». Trois problèmes :
1. 30–50 mmol/j est la dose **préventive** de l'AIPS du KCl (`aips_kcl.txt`), pas une réduction de la dose corrective ; la réduction n'a aucune source.
2. Le même AIPS contre-indique ce KCl retard en cas d'**Niereninsuffizienz** (et d'oligurie, d'hyperkaliémie) sans seuil de DFG. Prescrire le KCl per os à une patiente à DFG 31 contredit la source citée.
3. Le contrôle de la kaliémie à 24–48 h est trop espacé pour une hypokaliémie à 3,1 mmol/l sous correction chez une insuffisante rénale âgée.
La clé C (arrêt de l'acétazolamide, correction de la kaliémie, autre hypotenseur oculaire) reste exacte et sans dose : l'écart est dans la conduite.
*Correction proposée* (au choix) : (a) rendre la vignette cohérente avec l'AIPS en portant la créatinine à ≈ 90–100 µmol/l (DFGe ≈ 50 ; à recalculer avec CKD-EPI) et en gardant 30–50 mmol/j, présenté comme dose préventive/d'entretien de l'AIPS ; (b) garder le DFG à 31 et réécrire la conduite : « correction prudente de l'hypokaliémie sous contrôle (kaliémie à 6–12 h puis à 24 h, créatinine) ; le KCl retard oral est contre-indiqué par l'AIPS en cas d'insuffisance rénale : choisir la voie et la dose selon un protocole hospitalier validé (HUG/CHUV) », avec la citation de la contre-indication ; ne donner une dose chiffrée que si ce protocole est cité. J'ai cherché un protocole suisse de repletion potassique pour la dose chiffrée sans le trouver dans les sources copiées : l'auteur doit le fournir.

**FT16-013 (hémorragie protubérantielle) — acceptable, réserve de sourçage (MINEUR).** Clinique exacte : coma brutal, myosis serré, ophtalmoplégie horizontale, tétraparésie, hyperthermie, hypertendu, naloxone inefficace (AIPS : 2–3 prises sans effet → autre cause). La source principale est une série de cas (Jang 2011, J Korean Med Sci, PMC3012832) qui ne fonde pas la conduite. *Correction proposée* : ajouter la recommandation de la guideline AHA/ASA 2015 sur l'hémorragie intracérébrale (Hemphill JC et al., Stroke 2015;46:2032-60 : « Rapid neuroimaging with CT or MRI is recommended to distinguish ischemic stroke from ICH », classe I, niveau A ; texte : PAS > 220 mmHg, céphalée sévère et coma suggèrent une hémorragie, neuro-imagerie obligatoire), ou la guideline ESO ; ajouter l'année et le titre complet de Jang. Dans la conduite, chiffrer la cible tensionnelle d'après la recommandation citée ou retirer « selon le protocole » (le cadre vague n'est pas une dose manquante de la clé, qui est un examen).

## Levée des écarts v1
| Écart v1 | Statut v2 |
|---|---|
| C1 FT16-001 dose du bicarbonate | **Levé** : poids 62 kg, 13 × 62 × 0,2 = 161 mmol, 1 ml = 1 mmol, moitié ≈ 80 ml (AIPS, vérifié). |
| M1 FT16-003 | **Levé** (anti-clone 0,396 vs F02-001 ; clé complète avec l'anticoagulation ; source primaire proposée). |
| M2 FT16-011 / OT4-027 | **Levé** : nouveau tableau (cholestase, INR 4,8, vitamine K 1 mg IV selon l'AIPS pédiatrique) ; voisin 0,289. |
| M3 FT16-013 / FT5-099 | **Levé** : item remplacé (0,173). |
| M4 FT16-004 / OT2-025 | **Levé** (nouvelle formulation). Voisin actuel OT2-039 à 0,48 : miroir volontaire (≥ 16 ans anormal / < 16 ans juvénile), voir m-F3. |
| M5 FT16-002 relais | **Levé** : céfazoline 2 g IV ×3/j. Clairance Cockcroft-Gault recalculée : (140 − 78) × 44 × 1,04 / 78 = 36 ml/min ; AIPS : 35–54 ml/min, dose normale, intervalle ≥ 8 h. |
| M5 FT16-009 | **Non levé** : voir ci-dessus. |
| m1 FT16-006, m2/m3 FT16-019 et 020, m4 FT16-017, m5 FT16-016 | **Levés** (légende KDIGO ; atropine 2–5 mg/5–15 min + obidoxime 250 mg puis 750 mg/24 h, AIPS ; marques supprimées ; doses NICE chiffrées ; mention de substituts nicotiniques retirée). |
| m6 FT16-002 / FT6-069 | Arbitrage maintenu (0,437, angle différent). |

## Écarts nouveaux
### MINEURS
- **m-F1 — FT16-017** : la conduite chiffre le potassium à 2–4 mmol/kg/j (76–152 mmol/j) sans fonction rénale dans la vignette (K⁺ 3,2 seulement). *Correction* : ajouter créatinine/DFGe (normal) et écrire « selon la kaliémie et la fonction rénale (NICE : besoin probable 2–4 mmol/kg/j) ».
- **m-F2 — FT16-002** : la PJ dit « en insuffisance rénale » alors que la créatinine est à 78 µmol/l (clairance 36 ml/min par faible masse musculaire) ; la citation AIPS « 4–6 g/jour » vise l'endocardite et la septicémie, non l'infection de prothèse. *Correction* : « clairance estimée à 36 ml/min (dénutrition) » ; citer une source sur l'infection de prothèse (recommandation suisse ou HUG/CHUV) pour 6 g/j.
- **m-F3 — FT16-004** : proximité avec OT2-039 (0,48), dont la clé est le motif juvénile, distracteur B ici. Le message est opposé et l'effet de repère possible. *Correction* : aucune obligatoire ; consigner l'arbitrage.
- **m-F4 — FT16-020** : INR 9,6 se situe dans la zone où l'AIPS (10 mg IV dès INR ≥ 9) et des recommandations internationales (voie orale, doses faibles) divergent. *Correction* : ajouter à pp[A] : « l'AIPS, référence suisse, prévoit 10 mg IV dès INR ≥ 9 ».
- **m-F5 — FT16-019** : l'obidoxime a un bénéfice débattu dans la littérature internationale, mais l'AIPS le prévoit explicitement. *Correction* : une phrase dans la PJ citant l'AIPS comme référence (déjà le cas) suffit.
- **m-F6 — FT16-001** : l'indication du bicarbonate à pH 7,26 est limite ; l'énoncé b dit « peut corriger » (source : Kowlgi 2015 « can be used ») : acceptable.

## Items sans écart (doses, sources, distracteurs vérifiés)
FT16-006 (G2A3, ACR 420 mg/g = 42 mg/mmol, case orange), FT16-011 (vitamine K 1 mg IV pour 4,2 kg ; échographie en première imagerie), FT16-016 (clé non pharmacologique ; sources RMS/medinfo), FT16-019 et FT16-020 (doses conformes à l'AIPS), FT16-004 (E : échographie, IRM, effort, Holter ≥ 24 h, Drezner 2017).
Items hors liste v2 de la vague (005, 007, 008, 010, 012, 014, 015, 018) : seuls les contrôles mécaniques ont été rejoués.

## Condition de levée
Corriger FT16-009 (option a ou b) ; renforcer les sources de FT16-003 et FT16-013 ; relancer `verifier_items`, `controle_75` et `anti_clone.py` : la vague peut alors passer en **VALIDÉ**.
