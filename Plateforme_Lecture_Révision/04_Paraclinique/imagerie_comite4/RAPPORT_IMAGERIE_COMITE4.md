# RAPPORT IMAGERIE — COMITÉ 4 (Zéro Doublon, 248 SSP PROFILES)

> Généré automatiquement par `indexer_imagerie_248_ssp.py` le **2026-12-07 16:02 UTC** (lecture seule Git `HEAD` + disques locaux, 0 régénération de l'existant).

## 1. Comptages Vérifiés par Corpus Source (Audit Exhaustif)

| Corpus source | Entrées images brutes | Exclues (UI / icônes / captures) | Clichés médicaux retenus | Détail |
|---|---:|---:|---:|---|
| **Claude (`Claude/LOT_001..111`, Git HEAD)** | 370 | 40 | **330** | 26 icônes `.svg` (`_icones/`) + 14 captures UI (`_progression/`) exclues |
| **imagerie_GROK (`imagerie_GROK/`, Git HEAD)** | 477 | 12 | **465** | 324 `patho` + 141 `normal` (`12` captures UI `progression/` exclues) |
| **Jeux_45_Spec (`paraclinique/imagerie/cas/`)** | 1 | 0 | **1** | 1 cas réel annoté (`pneumonie_lobaire_moyenne.json` + `rx.jpg` + `reperes[]`), `_modele.json` exclu |
| **05_Images_et_Clichés (Disque local)** | 180 | 0 | **180** | 74 `A_Catalogue_Clinique` + 106 `B_Catalogue_Imagerie` + 0 `normal_reference_bank` |
| **TOTAL BRUT MÉDICAL** | **1028** | **52** | **976** | Avant déduplication inter-corpus |

## 2. Déduplication Zéro-Doublon & Profil de la Banque Unifiée

- **Clichés médicaux bruts indexés** : **976**
- **Doublons éliminés et fusionnés** : **143** (`meme_blob_hash`: 112, `meme_url_source`: 31)
- **Base unifiée sans doublon (`inventaire_cliches_sans_doublon.json`)** : **833 clichés uniques**
- **Clichés avec repères / annotations interactives (`reperes_disponibles = true`)** : **85** (10.2%)
- **Clichés rattachés à au moins 1 SSP PROFILES** : **674** (80.9%)

### Répartition par modalité & par type de comparaison (`#18` / `#19`)

| Modalité | Effectif unique |
|---|---:|
| `RX` | 234 |
| `CT` | 155 |
| `Photo_Clinique_Lesion` | 130 |
| `ECG/Fonctionnel` | 107 |
| `Histologie` | 83 |
| `IRM` | 77 |
| `US` | 31 |
| `Endoscopie` | 16 |

| Type de comparaison | Effectif unique |
|---|---:|
| `pathologique_brut` | 633 |
| `normal_sain` | 115 |
| `pathologique_annote` | 85 |

| Corpus canonique retenu après fusion | Effectif unique |
|---|---:|
| `imagerie_GROK` | 387 |
| `Claude_LOT` | 265 |
| `05_Images_et_Clichés_B_Imagerie` | 106 |
| `05_Images_et_Clichés_A_Clinique` | 74 |
| `Jeux_45_Spec` | 1 |

## 3. Matrice de Couverture des 248 SSP PROFILES (`matrice_couverture_248_ssp.json`)

- **SSP couverts par au moins 1 cliché existant réutilisable** : **220 / 248** (**88.7%** des 248 SSP ; **89.1%** des 247 SSP à enjeu visuel/imagerie).
- **Volet `#18` (Photographies de lésions IPPA)** : **84 / 248 SSP** applicables, dont **38** déjà couverts (**45.2%**).

| Statut global SSP | Nombre de SSP | % des 248 SSP | Signification opérationnelle |
|---|---:|---:|---|
| `COMPLET_COMPARE` | 146 | 58.9% | Imagerie pathologique + comparatif normal présent (+ lésion IPPA si applicable) |
| `PARTIEL_SANS_NORMAL` | 43 | 17.3% | Imagerie pathologique réutilisable présente, mais cliché normal comparatif manquant (`#19`) |
| `PARTIEL_PATHO_OU_LESION` | 31 | 12.5% | Couverture partielle (lésion clinique seule, ou normal seul, ou lésion IPPA manquante malgré imagerie) |
| `MANQUANT` | 27 | 10.9% | Aucun cliché existant rattaché malgré besoin imagerie/lésion |
| `NON_PRIORITAIRE_VISUEL` | 1 | 0.4% | SSP psycho-social / préventif / sans besoin visuel prioritaire |

## 4. Plan d'Acquisition Priorisé (Uniquement les Clichés Réellement Manquants)

> **Règle Zéro-Doublon** : Ne jamais régénérer ni retélécharger les clichés listés dans `inventaire_cliches_sans_doublon.json`. Réutiliser directement les paires `imagerie_GROK`, les clichés `Claude/LOT_*`, `Jeux_45_Spec` et `05_Images_et_Clichés`.

### Priorité P0 — Clichés normaux comparatifs (`#19`) manquants pour SSP ayant déjà un cliché pathologique (152 SSP concernés)

| SSP | Titre | Clichés normaux comparatifs à acquérir (extrait) |
|---|---|---|
| `001` (`G1`) | Sudation anormale | Cliché normal comparatif US (paire pour CL-0253 — Endocardite infectieuse) ; Cliché normal comparatif US (paire pour CL-0572 — Endocarditis ultrasound) |
| `002` (`G2`) | Tuméfaction, masse, adénopathies | Cliché normal comparatif IRM (paire pour CL-0584 — BrainToxoplasmosis MRI 11 23) ; Cliché normal comparatif Histologie (paire pour CL-0585 — CMV encephalitis owl eye inclusions HE stain) |
| `003` (`G3`) | Soif excessive, polydipsie | Cliché normal comparatif IRM (paire pour CL-0601 — Hypophyse MRT sag) ; Cliché normal comparatif Histologie (paire pour CL-0605 — Pitting Edema2008) |
| `004` (`G4`) | Fatigue, asthénie | Cliché normal comparatif RX (paire pour CL-0191 — Hypothyroïdie congénitale : ectopie et agénésie) ; Cliché normal comparatif US (paire pour CL-0255 — Insuffisance cardiaque et cardiomyopathies) |
| `005` (`G5`) | Sensation de malaise général | Cliché normal comparatif US (paire pour CL-0253 — Endocardite infectieuse) ; Cliché normal comparatif Histologie (paire pour CL-0614 — Iron-deficiency Anemia, Peripheral Blood Smear (4422704616)) |
| `006` (`G6`) | Fièvre, frissons, hyperthermie | Cliché normal comparatif CT (paire pour CL-0068 — Thrombose veineuse cérébrale) ; Cliché normal comparatif US (paire pour CL-0195 — Artérite à cellules géantes) |
| `007` (`G7`) | Bouffées vasomotrices, flush | Cliché normal comparatif CT (paire pour CL-0311 — Phéochromocytome) ; Cliché normal comparatif Histologie (paire pour CL-0619 — Severe Pneumonia Caused by Legionella pneumophila Serogroup 11, Italy) |
| `008` (`G8`) | Hypothermie | Cliché normal comparatif IRM (paire pour CL-0159 — Encéphalopathie de Gayet-Wernicke) ; Cliché normal comparatif RX (paire pour CL-0191 — Hypothyroïdie congénitale : ectopie et agénésie) |
| `009` (`G9`) | Prurit | Cliché normal comparatif ECG/Fonctionnel (paire pour CL-0049 — Fibrose et cirrhose compensée) ; Cliché normal comparatif ECG/Fonctionnel (paire pour CL-0062 — Eczéma de contact allergique) |
| `010` (`G10`) | Douleur, tous types | Cliché normal comparatif US (paire pour CL-0195 — Artérite à cellules géantes) ; Cliché normal comparatif IRM (paire pour CL-0205 — Abcès épidural) |
| `011` (`G11`) | Troubles du sommeil : insomnie, hypersomnie, parasomnies | Cliché normal comparatif IRM (paire pour CL-0161 — Épilepsie pharmacorésistante : sclérose hippocampique) ; Cliché normal comparatif CT (paire pour CL-0637 — Nevus araneus 01) |
| `012` (`G12`) | Œdème, diffus ou localisé | Cliché normal comparatif US (paire pour CL-0255 — Insuffisance cardiaque et cardiomyopathies) ; Cliché normal comparatif US (paire pour CL-0367 — Insuffisance veineuse superficielle) |
| `014` (`G14`) | Mort subite ou inattendue | Cliché normal comparatif US (paire pour CL-0255 — Insuffisance cardiaque et cardiomyopathies) |
| `015` (`G15`) | Prise de poids, obésité | Cliché normal comparatif ECG/Fonctionnel (paire pour CL-0037 — Insuffisance cardiaque à fraction d'éjection réduite ou préservée) ; Cliché normal comparatif ECG/Fonctionnel (paire pour CL-0049 — Fibrose et cirrhose compensée) |
| `016` (`G16`) | Perte de poids, perte d'appétit | Cliché normal comparatif US (paire pour CL-0195 — Artérite à cellules géantes) ; Cliché normal comparatif US (paire pour CL-0253 — Endocardite infectieuse) |
| `017` (`S1.1`) | Diplopie, ptosis, mouvements oculaires anormaux | Cliché normal comparatif IRM (paire pour CL-0158 — Sclérose en plaques) ; Cliché normal comparatif IRM (paire pour CL-0159 — Encéphalopathie de Gayet-Wernicke) |
| `018` (`S1.2`) | Baisse de l'acuité visuelle : aiguë, progressive, transitoire, partielle | Cliché normal comparatif IRM (paire pour CL-0169 — Névrite optique) ; Cliché normal comparatif US (paire pour CL-0195 — Artérite à cellules géantes) |
| `020` (`S1.4`) | Asymétrie faciale, déformation | Cliché normal comparatif CT (paire pour CL-0369 — Dermohypodermite et fasciite nécrosante) ; Cliché normal comparatif CT (paire pour CL-0479 — Cellulite / Abcès odontogène jugal ou sous-mandibulaire) |
| `021` (`S1.5`) | Épistaxis | Cliché normal comparatif RX (paire pour CL-0674 — Gray854) ; Cliché normal comparatif RX (paire pour CL-0675 — Gray855) |
| `022` (`S1.6`) | Blépharospasme | Cliché normal comparatif RX (paire pour CL-0689 — Cornea (28759950030)) ; Cliché normal comparatif RX (paire pour CL-0690 — Dry eyeKell) |
| `023` (`S1.7`) | Difficulté à déglutir, fausse route | Cliché normal comparatif IRM (paire pour CL-0481 — Diverticule de Zenker (diverticule pharyngo-œsophagien)) ; Cliché normal comparatif IRM (paire pour CL-0482 — Diverticule de Zenker (diverticule pharyngo-œsophagien)) |
| `024` (`S1.8`) | Otorrhée | Cliché normal comparatif CT (paire pour CL-0174 — Cholestéatome) ; Cliché normal comparatif CT (paire pour CL-0725 — CT image of right temporal bone fracture, case 1, 27) |
| `025` (`S1.9`) | Sécheresse, douleur, masse buccale ou pharyngée, lésions orales | Cliché normal comparatif RX (paire pour CL-0190 — Kyste du tractus thyréoglosse et kyste branchial) ; Cliché normal comparatif IRM (paire pour CL-0595 — Strep throat2010) |
| `026` (`S1.10`) | Otalgie | Cliché normal comparatif RX (paire pour CL-0666 — Bellspalsy) ; Cliché normal comparatif RX (paire pour CL-0734 — Otitis externa) |
| `027` (`S1.11`) | Douleur faciale, mandibulaire ou dentaire, trismus | Cliché normal comparatif US (paire pour CL-0195 — Artérite à cellules géantes) ; Cliché normal comparatif CT (paire pour CL-0778 — Left Maxillary Sinusitis on CT Slice) |
| ... | *127 autres SSP* | Voir `matrice_couverture_248_ssp.json` |

### Priorité P1 — SSP en statut `MANQUANT` (0 cliché existant, 27 SSP)

| SSP | Titre | Imagerie prioritaire manquante (`#19`) | Lésion clinique IPPA (`#18`) |
|---|---|---|---|
| `036` (`S1.20`) | Strabisme | Pseudostrabisme (épicanthus du nourrisson) [CT], Strabisme concomitant essentiel de l'enfant (ésotropie accommodative ou congénitale) [IRM] | Pseudostrabisme (épicanthus du nourrisson), Strabisme concomitant essentiel de l'enfant (ésotropie accommodative ou congénitale) |
| `057` (`S3.6`) | Hématémèse | Gastrite ou duodénite érosive hémorragique aiguë [US], Ulcère gastro-duodénal hémorragique (AINS ou Helicobacter pylori) [US] | Non applicable |
| `063` (`S4.2`) | Anurie, pollakiurie, oligurie, polyurie | Cystite aiguë simple (pollakiurie infectieuse) [US], Hyperplasie bénigne de la prostate (HBP) avec pollakiurie et nycturie [CT] | Non applicable |
| `087` (`S6.2`) | Ecchymose, hématome, purpura | Ecchymoses et hématomes iatrogènes sous anticoagulants ou antiagrégants [US], Ecchymoses traumatiques bénignes / purpura sénile de Bateman [Endoscopie] | Ecchymoses et hématomes iatrogènes sous anticoagulants ou antiagrégants, Ecchymoses traumatiques bénignes / purpura sénile de Bateman |
| `094` (`S6.9`) | Érythème cutané (localisé ou diffus) et/ou muqueux | Exanthème maculo-papuleux viral ou médicamenteux bénin [CT], Intertrigo candidosique ou dermatophytique des grands plis [RX] | Exanthème maculo-papuleux viral ou médicamenteux bénin, Intertrigo candidosique ou dermatophytique des grands plis |
| `113` (`S8.9`) | Lacération, plaie ouverte ou fermée, hémorragie | Lacération contuse et plaie délabrante des tissus mous [US], Plaie cutanée franche superficielle (coupure simple) [US] | Lacération contuse et plaie délabrante des tissus mous, Plaie cutanée franche superficielle (coupure simple) |
| `119` (`S9.3`) | Modification du comportement | Trouble du spectre de l'autisme (TSA) / changement comportemental de l'enfant [CT], Trouble neurocognitif majeur (maladie d'Alzheimer / démence fronto-temporale / corps de Lewy) [IRM] | Non applicable |
| `123` (`S9.7`) | Peur irrationnelle, crainte de la maladie | Agoraphobie (avec ou sans trouble panique) [ECG/Fonctionnel], Anxiété liée à la maladie (hypocondrie / trouble de préoccupation somatique) [CT] | Non applicable |
| `153` (`F2.5`) | Numération leucocytaire anormale | Infection bactérienne aiguë avec hyperleucocytose à neutrophiles [CT], Infection virale aiguë (lymphocytose ou leucopénie transitoire) [RX] | Non applicable |
| `157` (`F2.9`) | Glycémie et marqueurs de l'homéostasie glucidique anormaux | Diabète de type 2 [ECG/Fonctionnel], Hypoglycémie iatrogène modérée (insuline / sulfonylurée) [ECG/Fonctionnel] | Non applicable |
| `161` (`F2.13`) | Bilan lipidique anormal | Dyslipidémie mixte du syndrome métabolique / diabète de type 2 [ECG/Fonctionnel], Hypercholestérolémie polygénique primaire [ECG/Fonctionnel] | Non applicable |
| `165` (`F2.17`) | Incompatibilité de groupe sanguin | Allo-immunisation materno-fœtale RhD (prévention et dépistage) [CT], Incompatibilité ABO mère-nouveau-né [CT] | Non applicable |
| `174` (`O1.1`) | Poids de naissance anormal, prématurité | Macrosomie fœtale (LGA / poids > 4000 g ou > 90e percentile) [CT], Prématurité tardive (34 0/7 – 36 6/7 SA) [CT] | Non applicable |
| `176` (`O1.3`) | Dépistage pré- et post-conceptionnel des maladies génétiques et malformations | Conseil préconceptionnel et prévention des anomalies du tube neural (acide folique) [ECG/Fonctionnel], Dépistage prénatal non invasif (DPNI / ADN fœtal libre circulant) [CT] | Non applicable |
| `178` (`O1.5`) | Problèmes liés à l'accouchement | Dystocie de rotation / variété occipito-postérieure persistante [CT], Stagnation de la dilatation cervicale (dystocie dynamique) [CT] | Dystocie de rotation / variété occipito-postérieure persistante, Stagnation de la dilatation cervicale (dystocie dynamique) |
| `181` (`O1.8`) | Demande d'interruption de grossesse | Interruption volontaire de grossesse (IVG) chirurgicale par aspiration (<= 12 SA) [CT], Interruption volontaire de grossesse (IVG) médicamenteuse précoce (<= 7–9 SA) [IRM] | Non applicable |
| `182` (`O1.9`) | Suspicion de grossesse, grossesse non planifiée | Contraception d'urgence (post-coïtale) après rapport non protégé [ECG/Fonctionnel], Grossesse intra-utérine évolutive normale (planifiée ou non) [CT] | Non applicable |
| `184` (`O2.2`) | Troubles du comportement de l'enfant et de l'adolescent | Crises de colère / opposition physiologiques du jeune enfant (« terrible twos ») [CT], Trouble du déficit de l'attention avec ou sans hyperactivité (TDAH) [ECG/Fonctionnel] | Non applicable |
| `185` (`O2.3`) | Maltraitance et négligence de l'enfant | Maltraitance physique non accidentelle (lésions cutanées, ecchymoses suspectes) [CT], Maltraitance psychologique et exposition aux violences conjugales [ECG/Fonctionnel] | Non applicable |
| `186` (`O2.4`) | Vaccination de l'enfant | Rappels vaccinaux de l'enfant et de l'adolescent (dTpa-IPV, HPV, HBV, ROR/Varicelle) [US], Réaction vaccinale locale ou fébrile bénigne post-vaccinale [ECG/Fonctionnel] | Non applicable |
| `189` (`O2.7`) | Problèmes fœtaux durant la grossesse | Diminution des mouvements actifs fœtaux (MAF) [CT], Retard de croissance intra-utérin (RCIU) diagnostiqué in utero [US] | Non applicable |
| `204` (`O4.3`) | Promotion d'un mode de vie sain | Alimentation déséquilibrée et excès pondéral [ECG/Fonctionnel], Sédentarité et insuffisance d'activité physique [ECG/Fonctionnel] | Non applicable |
| `209` (`O5.1`) | Épuisement des proches aidants | Syndrome d'épuisement du proche aidant (fardeau chronique / caregiver burden) [ECG/Fonctionnel], Trouble du sommeil chronique de l'aidant (hypervigilance nocturne) [CT] | Non applicable |
| `210` (`O5.2`) | Réorientation des objectifs de soins, décisions de fin de vie | Décision de non-réanimation (DNR / NTBR) et limitation des soins invasifs (USI / intubation) [ECG/Fonctionnel], Rédaction et mise à jour des directives anticipées (Code civil suisse art. 370) [ECG/Fonctionnel] | Non applicable |
| `219` (`O6.6`) | Vie familiale : divorce, monoparentalité, famille recomposée | Détresse psychologique et somatisations de l'enfant face au divorce parental [CT], Trouble de l'adaptation lié à une séparation ou un divorce [ECG/Fonctionnel] | Non applicable |
| `233` (`O7.11`) | Refus de traitement | Refus d'hospitalisation ou sortie contre avis médical [CT], Refus de dépistage ou d'examen complémentaire invasif [CT] | Non applicable |
| `241` (`O7.19`) | Demande d'information sur la thérapie génique | Cadre éthique et légal suisse : thérapie somatique vs modification germinale [ECG/Fonctionnel], Thérapie génique dans les maladies hématologiques (hémophilie, drépanocytose) [IRM] | Non applicable |

### Priorité P2 — Photographies de lésions d'examen physique (`#18` IPPA) manquantes (46 SSP applicables sans photo clinique)

| SSP | Titre | Motifs d'applicabilité | Exemples de lésions cliniques à acquérir |
|---|---|---|---|
| `007` (`G7`) | Bouffées vasomotrices, flush | Catalogue clinique A: Dermatologique(2) | Bouffées vasomotrices de la ménopause (climatère), Flushing induit par l'alcool (déficit en ALDH2 / effet antabuse) |
| `009` (`G9`) | Prurit | Catalogue clinique A: Dermatologique(7), Sémiologie visuelle (dermato) | Dermatite atopique, Urticaire aiguë idiopathique ou allergique |
| `019` (`S1.3`) | Altération de la voix : enrouement, aphonie, dysphonie | Section PROFILES S1 (Tête, Cou, ORL, Ophtalmologie), Sémiologie visuelle (orl_ophtalmo) | Dysphonie dysfonctionnelle (forçage vocal / dysphonie par tension musculaire), Laryngite aiguë virale catarrhale |
| `034` (`S1.18`) | Ronflement | Section PROFILES S1 (Tête, Cou, ORL, Ophtalmologie) | Hypertrophie adéno-amygdalienne de l'enfant (SAOS pédiatrique), Ronflement primaire bénin (ronchopathie simple) |
| `036` (`S1.20`) | Strabisme | Section PROFILES S1 (Tête, Cou, ORL, Ophtalmologie), Sémiologie visuelle (neuro_visible) | Pseudostrabisme (épicanthus du nourrisson), Strabisme concomitant essentiel de l'enfant (ésotropie accommodative ou congénitale) |
| `038` (`S1.22`) | Tuméfaction palpébrale | Catalogue clinique A: Dermatologique(1), Section PROFILES S1 (Tête, Cou, ORL, Ophtalmologie) | Blépharite allergique ou dermatite de contact palpébrale, Chalazion (inflammation granulomateuse d'une glande de Meibomius) |
| `039` (`S1.23`) | Troubles visuels : photophobie, phosphènes, myodésopsies, diplopie, dyschromatopsie, vision floue | Section PROFILES S1 (Tête, Cou, ORL, Ophtalmologie), Sémiologie visuelle (orl_ophtalmo) | Amétropie non corrigée (myopie, hypermétropie, astigmatisme, presbytie), Aura migraineuse visuelle (scotome scintillant / phosphènes) |
| `047` (`S2.8`) | Pyrosis | Sémiologie visuelle (dermato) | Reflux gastro-œsophagien (RGO) non érosif, Œsophagite érosive par reflux |
| `054` (`S3.3`) | Masse abdominale | Sémiologie visuelle (dermato) | Fécalome sigmoïdien palpable, Hernie abdominale pariétale réductible (ombilicale, inguinale, éventration) |
| `055` (`S3.4`) | Trouble du transit, incontinence anale | Sémiologie visuelle (genito_visible) | Fausse diarrhée du constipé sur fécalome rectal avec incontinence par regorgement, Incontinence fécale passive ou par impériosité liée à une lésion sphinctérienne obstétricale (OASIS) |
| `056` (`S3.5`) | Prurit anal, douleur anale, procidence | Catalogue clinique A: Dermatologique(2), Sémiologie visuelle (dermato) | Fissure anale aiguë ou chronique, Maladie hémorroïdaire interne (prolapsus hémorroïdaire grades I à IV) |
| `067` (`S4.6`) | Masse pelvienne | Sémiologie visuelle (dermato) | Kyste ovarien fonctionnel (folliculaire ou du corps jaune), Léiomyomes utérins (fibromes utérins) |
| `070` (`S4.9`) | Douleur, tuméfaction ou masse scrotale | Sémiologie visuelle (dermato), Sémiologie visuelle (genito_visible) | Hydrocèle vaginale bénigne, Orchi-épididymite aiguë infectieuse |
| `071` (`S4.10`) | Plaintes et dysfonctions sexuelles | Catalogue clinique A: Dermatologique(1) | Dysfonction érectile (DE) organique vasculaire / métabolique, Dysfonction érectile psychogène |
| `074` (`S4.13`) | Écoulement urétral | Sémiologie visuelle (orl_ophtalmo) | Urétrite gonococcique (Neisseria gonorrhoeae), Urétrite à Chlamydia trachomatis (sérovars D-K) |
| `079` (`S4.18`) | Leucorrhées | Catalogue clinique A: Dermatologique(1), Sémiologie visuelle (orl_ophtalmo) | Cervicite muco-purulente à Chlamydia trachomatis ou Neisseria gonorrhoeae, Leucorrhée physiologique |
| `080` (`S5.1`) | Posture anormale, déformations rachidiennes | Sémiologie visuelle (neuro_visible) | Attitude scoliotique (scoliose fonctionnelle non structurale), Hypercyphose ostéoporotique du sujet âgé |
| `084` (`S5.5`) | Douleur, brûlure, crampe, engourdissement des extrémités | Sémiologie visuelle (dermato), Sémiologie visuelle (vasculaire) | Insuffisance veineuse chronique (jambes lourdes et crampes nocturnes), Polyneuropathie diabétique distale symétrique |
| `087` (`S6.2`) | Ecchymose, hématome, purpura | Section PROFILES S6 (Peau & Phanères), Sémiologie visuelle (dermato) | Ecchymoses et hématomes iatrogènes sous anticoagulants ou antiagrégants, Ecchymoses traumatiques bénignes / purpura sénile de Bateman |
| `089` (`S6.4`) | Plaie infectée, retard de cicatrisation, ulcère cutané | Catalogue clinique A: Dermatologique(3), Section PROFILES S6 (Peau & Phanères) | Escarre (ulcère de pression), Infection de plaie post-opératoire ou traumatique simple (suppuration superficielle) |
| `090` (`S6.5`) | Ictère | Section PROFILES S6 (Peau & Phanères), Sémiologie visuelle (dermato) | Ictère physiologique / au lait maternel du nouveau-né, Lithiase de la voie biliaire principale (cholédocholithiase) |
| `094` (`S6.9`) | Érythème cutané (localisé ou diffus) et/ou muqueux | Catalogue clinique A: Dermatologique(6), Section PROFILES S6 (Peau & Phanères) | Exanthème maculo-papuleux viral ou médicamenteux bénin, Intertrigo candidosique ou dermatophytique des grands plis |
| `096` (`S7.2`) | Troubles de la marche | Section PROFILES S7 (Appareil locomoteur / Rhumatologie / Orthopédie), Sémiologie visuelle (neuro_visible) | Claudication artérielle ou neurogène à la marche, Marche antalgique sur coxarthrose ou gonarthrose |
| `097` (`S7.3`) | Mouvements anormaux, tremblement, tic, incoordination | Section PROFILES S7 (Appareil locomoteur / Rhumatologie / Orthopédie), Sémiologie visuelle (neuro_visible) | Tremblement essentiel, Tremblement parkinsonien (de repos) |
| `099` (`S7.5`) | Étourdissement, vertige | Section PROFILES S7 (Appareil locomoteur / Rhumatologie / Orthopédie) | Anxiété / attaque de panique (hyperventilation), Migraine vestibulaire |
| `100` (`S7.6`) | Céphalée | Section PROFILES S7 (Appareil locomoteur / Rhumatologie / Orthopédie) | Céphalée cervicogénique / sinusite aiguë, Céphalée de tension épisodique ou chronique |
| `101` (`S7.7`) | Troubles cognitifs : concentration, mémoire, compréhension | Section PROFILES S7 (Appareil locomoteur / Rhumatologie / Orthopédie) | Démence vasculaire / trouble neurocognitif vasculaire, Dépression du sujet âgé (« pseudo-démence dépressive ») / burn-out |
| `102` (`S7.8`) | Parésie, paralysie | Section PROFILES S7 (Appareil locomoteur / Rhumatologie / Orthopédie), Sémiologie visuelle (neuro_visible) | Hémiparésie séquellaire post-AVC, Paralysie faciale périphérique idiopathique (paralysie de Bell) |
| `103` (`S7.9`) | Troubles sensitifs : hyper/hypoesthésie, paresthésies, hyper/hypoalgésie | Section PROFILES S7 (Appareil locomoteur / Rhumatologie / Orthopédie) | Paresthésies canalaires (canal carpien, nerf ulnaire, méralgie paresthésique), Paresthésies d'hyperventilation / hypocalcémie / alcalose respiratoire |
| `107` (`S8.3`) | Contusion, lésion des tissus mous | Sémiologie visuelle (dermato) | Contusion musculaire simple (béquille / choc direct), Contusion thoracique pariétale (sans fracture costale déplacée) |
| ... | *16 autres SSP* | Voir `matrice_couverture_248_ssp.json` | — |

## 5. Livrables Produits (Couloir Exclusif Comité 4)

- `indexer_imagerie_248_ssp.py` — Script déterministe reproductible (0-token).
- `inventaire_cliches_sans_doublon.json` — Inventaire unifié et dédupliqué de tous les clichés existants.
- `matrice_couverture_248_ssp.json` — Matrice exhaustive des 248 SSP (`001` à `248`, volets `#19` et `#18`).
- `RAPPORT_IMAGERIE_COMITE4.md` — Présente synthèse chiffrée.
