# Contre-audit V3 (contrôle ciblé des corrections M1 à M4) — G tour 10 vague 05 (GT10-081 à GT10-100)

Date : 2026-12-08 12:22 (Europe/Zurich). Contre-auditeur : exécutant indépendant en lecture seule (Leona). Rejeux sur une copie hors kit (`/tmp/ca3/kit`). Seul écrit dans le kit : ce fichier et son `.sha256`. Rapports précédents inchangés : `CONTRE_AUDIT.md` (sha256 `7a7f5ea8…aab0`), `CONTRE_AUDIT_V2.md` (sha256 `b7e1718e…8b8c`).

## Verdict : VALIDÉ AVEC RÉSERVES
M1, M2, M3 et M4 sont appliqués et exacts. Le diff ne montre **aucune modification non déclarée** ; aucune clé, aucune lettre de réponse, aucun signe K′ ni aucun texte de vignette, de question ou d'option n'a changé. Les 20 seconds rappels sont médicalement exacts et retrouvés dans `src/`. Il reste 2 réserves mineures de forme, non bloquantes (R1 : 085, phrase sans verbe, reprise du 1er rappel ; R2 : 085, 2e rappel qui redouble le 1er), et la réserve de composition déjà connue (0 menu long).

## 1. Empreintes
| Fichier | sha256 | Résultat |
|---|---|---|
| `G/tour10/vague05_qcm.json` | `02f46e30552571469b8132851aefb094ff72b3fb1a5a5b9324c340f89ed984b0` | = attendu, VÉRIFIÉ |
| `R2_G10V05/avant_corrections_v2_v05.json` (base du diff) | `3df0a88833e1d43af5b032f7aba5ad7bcb1a76bb2c651f3eaf949bcab033c5b5` | = version auditée en V2, VÉRIFIÉ |
| `R2_G10V05/RAPPORT.md` (re-signé) | `157f4a231f5b5ad7e114f97c5cf128c219cfb204eb4fce08dc1567383fdd13ad` | concorde avec `RAPPORT.md.sha256` |

20 ids, GT10-081 à GT10-100, sans doublon ; aucun de ces ids n'apparaît dans une autre vague du kit.

## 2. Diff avant/après (comparaison champ par champ, 20 items)
| Champ modifié | Items | Déclaré ? |
|---|---|---|
| `rappels[1]` ajouté (objet `terme`, `survol`, `fenetre`, `sources`) | les 20 | oui (M2) |
| `correction/conduite_suisse` | 091 (M3), 096 (M1) | oui |
| `correction/pourquoi_juste` | 096 (M1) | oui |
| `rappels[0]/fenetre` | 096 (M1) | oui |

- Aucun autre champ ne diffère : `correct`, options, affirmations, vignette, question, `caracteristiques`, `differentiels`, autres champs de `correction` : identiques.
- Clés et K′ : 16 QCM A et 4 K′ (−+−−, +−++, +−−+, −++−), inchangés.
- Modification non déclarée : **aucune**. Correction déclarée absente du diff : **aucune**.
- Mise en forme : sérialisation JSON `indent=2` conservée, ordre des clés inchangé.

## 3. M1 — GT10-096 (attribution des directives suisses)
Texte après correction, identique dans `pourquoi_juste`, `conduite_suisse` et `rappels[0]/fenetre` : « Lucerne 2022 : 34+0 à 36+6 ; Winterthur 2026 : discussion dès 34+0, forme sévère 35–36 ».
- Lucerne (`luks_cholestase.txt`) : « Bei Gallensäuren über 100 µmol/l ggf. Einleitung bereits zwischen 34+0 - 36+6 SSW ». Conforme.
- Winterthur (`ksw_cholestase.txt`) : « Bei Gallensäuren ≥100 µmol/l soll die Geburtseinleitung individuell ab 34+0 SSW mit der Patientin besprochen werden » et « Bei schwerer ICP: Entbindung 35.-36. SSW empfohlen und zu diskutieren ». Conforme.
- La mention « dans la fourchette suisse de 34+0 à 36+6 semaines (Luzerner… ; Winterthur…) » a disparu. Clé A (35-36 semaines) inchangée.
- **M1 : résolu.** Remarque de style seulement : enchaînement de deux-points (« directives suisses : Lucerne 2022 : 34+0… ») et ellipse de « semaines » après 35–36 ; lisible, sans erreur de fond.

## 4. M3 — GT10-091 (après l'injection)
- `conduite_suisse` : « appel du 144 après chaque injection » → « après chaque injection, consulter immédiatement un médecin ou se rendre à l'hôpital (information professionnelle suisse) ».
- AIPS suisse des auto-injecteurs (`aips_epipen.txt`) : « Nach einer Injektion von Epipen/Epipen Junior sollte sofort ein Arzt konsultiert oder ein nahegelegenes Spital aufgesucht werden » ; plus loin : « nach jeder Anwendung … Den Notarzt zu rufen ». Le numéro 144 ne figure pas dans l'AIPS, et il n'apparaît plus dans la vague (0 occurrence).
- Le 2e rappel de 091 cite les deux passages de l'AIPS, reliés par « ou » : fidèle.
- **M3 : résolu.**

## 5. M4 — rapport du rédacteur (noms de marque)
La ligne « tous » de la section V1 est barrée et renvoyée à la section « Corrections V2 », qui donne la situation exacte : aucun nom de marque dans les options, les affirmations, les vignettes ni les questions ; noms restants dans les sources, les rappels et `conduite_suisse`. Décompte rejoué, avant → après : Nimotop 6 → 6, Kapruvia 7 → 7, Ursofalk 1 → 1 ; aucune occurrence dans les vignettes, questions ou options. **M4 : résolu.**

## 6. M2 — les 20 seconds rappels
Structure : chaque 2e rappel est un objet à 4 clés (`terme`, `survol`, `fenetre`, `sources`), conforme au schéma (`required` respecté, pas de propriété supplémentaire). 20/20 items ont 2 rappels.

| id | 2e rappel (terme) | Source vérifiée dans `src/` | Jugement |
|---|---|---|---|
| 081 | Piège du bilan préopératoire | ATA 2015 : « If hereditary MTC is evident, PHEOs and HPTH should be excluded » ; imagerie systémique « in all patients with a serum Ctn level greater than 500 pg/mL » ; « Neither FDG-PET/CT nor F-DOPA-PET/CT is recommended » | exact |
| 082 | Anticorps anti-SSB (La) isolés | ACR/EULAR 2016 : « anti-SSB/(La) in the absence of anti-SSA(Ro) is no longer considered a criteria item » ; 3 points pour anti-SSA ; sarcoïdose parmi les exclusions | exact |
| 083 | HPT primaire contre HHF | ESE 2022 : « Genetic testing is recommended for all patients with suspected FHH, but negative genetic testing does not exclude FHH » ; « PTH levels >2-fold above upper limit of normal are suggestive of PHPT ». « Une parathyroïdectomie n'améliore pas l'HHF » : repris du `pourquoi_juste` déjà validé, non cité littéralement dans l'extrait ESE ; médicalement juste | exact |
| 084 | Positions à éviter | AVASAD 2015 : « Ne le couchez pas sur le ventre ni sur le côté », « entre 18 et 20°C », siège auto ; HUG 2024 : ventre « lorsqu'il est éveillé et en votre présence » | exact |
| 085 | Seuils des cycles irréguliers | Teede 2023, rec. 1.1.1 : « 1 to <3 years post menarche: <21 or >45 days », « 3 years … <21 or >35 days or <8 cycles per year », « 1 year post menarche >90 days for any 1 cycle » ; 1.1.4 : « increased risk », « 8 years post menarche » | exact sur le fond ; **forme : R1 et R2** |
| 086 | Rechute sous décroissance | DACH 2025 : « increased at least to the pre-relapse dose and then gradually reduced again within 4–8 weeks » ; « tapering over 4–12 months (depending on whether a glucocorticoid sparing agent is used) » ; « tapered off within one year if no relapse occurs » ; IL-6 si rechute ; EULAR/ACR 2015 | exact |
| 087 | Pièges des tests | Inselspital : tests épicutanés = allergie de contact (type IV) ; matériaux du patient testés ; lecture à 48 h et 72 h ; JLE : prick-tests pour l'urticaire de contact | exact |
| 088 | Pièges de la FOI | RMS 2021 : « Éviter un traitement antibiotique empirique » ; rendement 26 à 75 % ; remboursé en Suisse après bilan non conclusif ; biopsie orientée | exact |
| 089 | Ce qu'il ne faut pas faire | AHA 2023 : « Phenytoin use is associated with excess morbidity and should be avoided » ; « maintain euvolemia » ; « prophylactic hemodynamic augmentation and hypervolemia should not be performed » ; « preferably within 24 hours » | exact |
| 090 | Modalités d'administration | AIPS furosémide injectable 03/2025 : 20–40 mg, « in Abständen von 2 Stunden die Dosis um jeweils 20 mg gesteigert », « 1–2x täglich », « Maximaldosis … 1'500 mg/Tag », « Dauerinfusion gegenüber wiederholten Bolusinjektionen bevorzugt » ; ESC 2021 : « Daily single bolus administrations are discouraged » | exact |
| 091 | Après l'injection | AIPS auto-injecteurs 09/2025 : médecin ou hôpital ; « Den Notarzt zu rufen » ; seconde dose « 5-15 Minuten » ; « je zwei Fertiginjektoren » | exact (voir §4) |
| 092 | Place de la GH et de l'IRM | Pituitary 2024 : « Random GH … is not required for diagnosis » ; « For patients with equivocal results, IGF-I measurements … repeated using the same validated assay, and OGTT might additionally be useful ». « L'IRM hypophysaire vient après la confirmation biologique » : reprend l'option B ; le consensus demande l'IRM « at diagnosis » sans fixer cet ordre ; usage clinique courant, non contradictoire | exact |
| 093 | Traitement de la crise | SKG 2026 : « Inhalation von 100% O2 Maske 10-12 l/min während 10-15 Minuten Sumatriptan s.c. 6mg Nasenspray 20mg » ; « Prednisonstoss p.o. mind. 1mg/kg KG initial für 2-5 Tage, dann individuell abdosieren » ; « Verapamil 240-720mg (EKG-Kontrolle) » | exact |
| 094 | Options orales inefficaces | SGGG avis n° 77 : 2 prises/j sans hausse plus marquée de l'Hb ; vitamine C sans effet significatif ; multivitamines sous-dosées ; échec = hausse < 10 g/l en 14 jours ; éviter la transfusion de sang hétérologue | exact |
| 095 | Quand l'imagerie est utile | SPILF 2024 : « Imagerie non recommandée sauf si aggravation malgré une antibiothérapie adaptée depuis 48 à 72 heures. Si imagerie nécessaire, échographie » ; Kispi 2021 : parentéral si « schlechter AZ … Phlegmone, grosser Lymphknotendurchmesser (>3cm) » ; AP-HM : hospitalisation de l'adénophlegmon, drainage si échec, TDM « masses très volumineuses et étendues » | exact (l'« hospitalisation » vient de l'AP-HM ; Kispi parle de voie parentérale) |
| 096 | Acide ursodésoxycholique | RCOG 2022 : « Do not routinely offer ursodeoxycholic acid for the purpose of reducing adverse perinatal outcomes … [Grade A] » ; Lucerne : « Ursodeoxycholsäure (off-Label Use) … 500 mg 2x2 Tabletten tgl. … Kein signifikanter Einfluss auf das fetale outcome » ; Winterthur : « 1000mg morgens und abends » | exact ; « hors indication. » final un peu sec (style) |
| 097 | Mort suspecte et annonce | Hôpital du Valais 2017 : « Par mort suspecte (art. 253 du Code de procédure pénale suisse), on entend tout décès dont les circonstances ne permettent pas d'exclure l'intervention d'un tiers ou d'un fait extérieur » ; annonce par le 117 ; « lividités cadavériques incompatibles avec la position du corps » | exact |
| 098 | Pièges nutritionnels | ESPEN 2006 : « no additional advantage of disease specific low carbohydrate, high fat ONS compared to standard high protein or high energy ONS » ; « Frequent small amounts … to avoid postprandial dyspnoea and satiety » ; association à l'exercice ; RMS 2023 : « Enrichissement calorique et protéinique, fractionnement, collations » | exact |
| 099 | Pendant une crise | EULAR/PReS 2024, R11 : « the usual dose of colchicine should be continued » ; « the colchicine dose should not be increased » ; AINS ; « Urinalysis should be checked at least yearly and more often for patients with poorly controlled disease » | exact |
| 100 | Sévérité du prurit et mesures générales | Lanot 2024 : « Pa-MRC léger (WI-NRS ≤ 3), seules les mesures générales » ; « modéré à sévère (WI-NRS ≥ 4) … en plus des mesures générales » ; émollients, dialyse, PTH cible KDIGO, carence martiale ; « épreuve thérapeutique avec un antihistaminique oral non sédatif » | exact |

Bilan M2 : 20/20 exacts sur le fond. **M2 : résolu**, avec la réserve de forme R1/R2 sur 085.

## 7. Contrôles mécaniques rejoués (copie `/tmp/ca3/kit`)
| Contrôle | Résultat |
|---|---|
| `verifier_items` (via `controles_v5.py`) | 0 occurrence |
| `controle_75` (rejeu en mémoire) | **40 erreurs de schéma** = 20 « id ne correspond pas au motif » + 20 « credit/credit_url inattendus » ; 0 « rappels trop court » (20 en V2) ; 0 règle universelle ; 0 caractéristique déclarée non vérifiée ; 12 avertissements « ouverture âge-sexe-lieu incomplète » (inchangés) |
| Comparaison G tour 9 (publié) | vague 01 : 79 erreurs ; vague 02 : 148 ; vague 03 : 143, dont les mêmes « id » et « credit/credit_url ». Les 40 restantes de G10 V05 sont structurelles au kit et ne bloquent pas |
| `anti_clone.py` | rc 0 ; BLOQUANT 0, A_RELIRE 3 (094 ~ FT9-052 0,472 ; 096 ~ GT9-042 0,438 ; 097 ~ GT9-089 0,44), OK 17 : inchangé |

## 8. Écarts restants et correctifs proposés (non appliqués)
**Bloquant : aucun. Majeur : aucun.**

- **R1 — GT10-085, 2e rappel, `survol` (mineur, forme).** « … ; un cycle > 90 jours après la première année (Teede 2023). » : segment sans verbe, ambigu. La source dit « 1 year post menarche >90 days for any 1 cycle ». Correctif : « … ; tout cycle de plus de 90 jours à partir d'un an après la ménarche est irrégulier (Teede 2023). » Le même segment figure dans le 1er rappel (`fenetre`), antérieur à cette passe : à corriger dans les deux.
- **R2 — GT10-085, redondance (mineur, forme).** Le 2e rappel reprend mot pour mot la `fenetre` du 1er rappel (seuils des cycles irréguliers et « risque accru »). Il satisfait le schéma (2 rappels) mais n'apporte rien. Correctif facultatif : remplacer par un fait distinct et sourcé de Teede 2023, par exemple « Aménorrhée primaire à 15 ans ou plus de 3 ans après la thélarche = cycles irréguliers (Teede 2023, 1.1.1) ».
- **Composition — 0 menu long sur 20 (réserve déjà notée en V1 et V2).** Formats : 16 A + 4 K′. Compensation prévue au tour 11 (≥ 4).

Hors périmètre, inchangés : GT9-042 et FT9-052 attendent la décision du propriétaire.

## 9. Limites
Sources relues dans les copies locales de `R2_G10V05/src/` (TXT, HTML, PDF via `pdftotext`). Aucune écriture dans les QCM ni le kit ; aucun git, push, Drive ni message. Le verdict signé `V5_OK`/`V5_KO` revient au hub.
