# RAPPORT 9 — lot 9 après RE5_CONTRE_AUDIT_INDEPENDANT (NON CONFORME : 0 critique, 3 majeurs, 18 mineurs)

Branche `qcm-f15v05-g10v05-corrections-20261208`, PR 781. Sauvegardes `avant_corrections_20261208k_*` (= état du lot 8). Scripts rejouables : `lot9_common.py`, `lot9_fetch.py`, `lot9_F.py`, `lot9_G.py`, `lot9_extraits.py`, `controle_doses_extraits.py`, `revue_manuelle_lot9.py`. Sources : `sources/lot9/`. Extraits : `sources/EXTRAITS.md`, section « Lot 9 (RE5) ». Aucun contre-audit fait.

## M1 — doses absentes (dose et source verbatim)
- FT9-047 : isoniazide 5, rifampicine 10, pyrazinamide 25, éthambutol 15 mg/kg/j (Ligue pulmonaire, tableau 7-1) ; pyridoxine 10–20 mg/j (information professionnelle d'Isoniaz-TB). Cette notice donne aussi 50–75 mg/j dans un autre paragraphe : l'item et l'extrait citent les deux. Le manuel 2021 réserve la pyridoxine aux patients à risque, l'édition 2024 la donne à tous : l'item le dit.
- FT9-032 : cyanocobalamine 1000 µg tous les 2 jours puis 1000 µg/mois (mediX 2023). FT9-040 : vitamine C 300–1000 mg/j (Gandhi 2023). FT9-037 : vitamine D 3000–6000 UI/j 3 mois, entretien 600 UI/j, calcium ≥ 500 mg/j (Baroncelli 2024). FT9-038 : dérisomaltose fer (Monofer, information professionnelle). FT9-087 : ruxolitinib, maximum 2 × 10 mg avec plaquettes à 90 G/l (Jakavi, information professionnelle).
- GT9-098 : azithromycine adulte 500 mg puis 250 mg, enfant 10 puis 5 mg/kg jours 2–5 (Rolain 2004). GT9-012 : capsaïcine 0,025 % + lidocaïne (S2k prurit). GT9-018 : octréotide (Sandostatin, information professionnelle). GT9-060 : schéma japonais (pas ATA) nommé comme tel ; hydrocortisone 300 mg/j, dexaméthasone 8 mg/j (JTA/JES).
- Relecture manuelle des mentions classées X dans un champ de prescription : 434 mentions, 300 phrases distinctes, `revue_manuelle_hors_sujet_lot9.csv` (verdict, justification). Résultat : 254 justifiées, 41 D* confirmées (dose du même médicament ailleurs dans l'item), 5 limites à contre-auditer. 50 libellés corrigés dans `inventaire_traitements_lot9.csv` (mi16) ; colonne source nettoyée (143 textes de remplacement retirés). Je ne déclare pas « 0 défaut » : la relecture est de ma main, sans second lecteur ; le contrôle indépendant porte sur ces 300 lignes (brief A11).
- Autres doses posées ou ramenées à une valeur sourcée : FT9-034, 044 (reformulée selon la notice : dose selon la gravité), 046 (nicotinamide 250–500 mg), 048 (zinc 1–3 mg/kg), 058, 010 (Prolastin 60 mg/kg/semaine), 029, 067, 024 ; GT9-078 (ramipril 2,5 mg/j), 052, 014, 061.

## M2 — extraits
- 17 entrées EXTRAITS reprises avec la ligne qui porte la dose ; ajouts altéplase (GT9-061, Actilyse), lorazépam (GT9-070, Temesta), valaciclovir (GT9-081, Valtrex), O2 (GT9-076, SSC 2021).
- Contrôle automatique `controle_doses_extraits.py`, sortie `controle_doses_extraits_lot9.txt` : 112 items avec dose, 67 avec extrait, 45 sans extrait local ; 151 valeurs retrouvées à l'identique (nombre et unité adjacents), 28 au 2e niveau (unité dans l'en-tête de tableau), **68 absentes** et **45 items sans extrait** : listés dans la sortie, non résolus (source non locale ou ligne à relever). Ce contrôle ne remplace pas la relecture de la source.

## M3 — FT9-049 (et 050)
Une seule valeur : sulfate ferreux 200 mg (65 mg de fer élément) un jour sur deux (BSG 2021, l. 150 et 445 de la copie locale). Clé, conduite suisse, dose élémentaire et FT9-050 alignés ; source Tardyferon 80 mg/j retirée de FT9-049.

## Marques et règle 67
13 marques retirées des textes notés (Triatec, Entresto, Forxiga, Jardiance, Brevibloc, Vitarubin Depot, Tardyferon, Ferinject, Zyloric, Xolair, Firazyr, Néo-Mercazole, Shingrix, Benerva, Actilyse, Efient, Brilique) et conservées dans les sources. `_outils/controle_75.py` étendu (copie : `controle_75_lot9.py`, sauvegarde `controle_75.py.avant_lot9`) : 0 marque détectée dans les textes notés. Anciennes erreurs : règle 67 GT9-060, 094, 095 ; règle 24 GT9-081 (question reformulée) ; « champ vrai » en Type A GT9-090 et 091 (retiré).

## R2
GT9-068 (attribution BTS 2017) et GT9-062 (sans parasitémie > 10 %) : fuites de sens retirées. FT9-015 (mécanisme du tériparatide), FT9-086 (BCR-ABL1) et GT9-093 (présentation atypique du SCA) : R2 qui ne redisent plus la clé. FT9-009 et 031 : R2 sans dose (pas de source ESMO locale).

## Mineurs (numérotation RE5)
- Corrigés : mi1 (marques), mi2 (5 erreurs anciennes), mi5 (GT9-060 : « schémas japonais, qui ne sont pas ceux de l'ATA »), mi6 (GT9-052 : « actuellement sans IEC ni sartan », comprimé 24/26 mg, torasémide), mi7 (GT9-014 : unité unifiée « 500 µg/kg en 1 minute », usage hors indication dit), mi8 (FT9-028 et 030 : Benerva = dose de départ, EFNS/RMS = Wernicke), mi9 (FT9-065 : NICE « sauf valeurs élevées »), mi10 (FT9-073 : ramipril 2,5 mg HTA, 1,25 mg néphropathie, maximum 5 mg), mi11 (GT9-068, GT9-062), mi15 (GT9-068 : BTS 2017 citée), mi16 (inventaire).
- Sans action, RE5 les juge acceptables : mi13, mi14, mi18.
- **Non corrigés** : mi3 en partie (ligne ESC 2023 de l'aspirine non archivée, source non locale ; GT9-095 déclare l'absence d'extrait), mi4 (cétirizine 10 mg : information professionnelle suisse non récupérée), mi12 (références R2 sans volume ni page), mi17 (module `jsonschema` absent ; positions K′ vraies : d à 43 % sur 200 items, c et d à 41 % en F9, sous le plancher de 45 %, options inchangées).

## Contrôles
- `controle_75` : 0 nouvelle erreur par rapport aux sauvegardes k, 0 erreur de règle 67 ou 24 ; erreurs restantes = « déclare N échoue » sur caractéristiques non touchées (F9 321 contre 339, G9 v01 37 contre 41, v02 36, v03 39 contre 44, v04 25 contre 27, v05 65 contre 76). `verifier_items` 0. Cohérence (`coh.py`) : aucune anomalie. Anti-clone (`anti_clone_lot9_avec_tour11.json`, `anti_clone_lot9_sans_tour11.json`) : 0 BLOQUANT avec et sans tour11, 81 A_RELIRE sur 200 items (inchangé entre les deux variantes).
- sha256 : F9 3a25a90e1d53 ; v01 915478f4aeae ; v02 d8a416c99b58 (inchangé) ; v03 6e8db139abcb ; v04 6fb1b88ed89b ; v05 75c18bef2d45.

## Réserves restantes
GT9-003 (cas limite), GT9-037/043/054/059/073, FT9-035/045/033/079 : conduite sans dose dans le champ, dose ailleurs dans l'item ou justification textuelle (voir CSV). Aspirine GT9-095 (150–300 puis 75–100 mg) et cétirizine GT9-008 : pas d'extrait primaire local.
