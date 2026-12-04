# Rapport — base sémiologique des algorithmes (semio.json)

Date : 2026-12-04. Corpus : 169 fichiers `*_algorithme.html` (bloc `const D`), 10 209 textes extraits (q[*].q, dx[*].label, impasses titre/texte, étages titre/but).

## Chiffres

- Termes définis : **359** (Pentade réutilisée : 125 ; rédigés : 234).
- Variantes à reconnaître : 811 (aucune partagée entre deux termes).
- Couverture : **169/169** algorithmes portent au moins un terme ; médiane 13 termes par algorithme (min 2, max 36).
- Termes présents dans ≥ 10 algorithmes : 61 ; dans un seul : 86.
- Définitions Pentade corrigées : **12**.

## Définitions Pentade corrigées

| Terme | Ancienne définition Pentade | Défaut corrigé |
|---|---|---|
| marbrures | Des plaques violacées en réseau marbrent les genoux. | limitait le signe aux genoux (point de départ habituel seulement) et ne disait pas qu'il signe l'hypoperfusion |
| bradycardie | Le pouls bat à moins de 50/min. | seuil fixe « < 50/min » sans source ; le seuil varie selon l'âge et la référence |
| syncope | Le patient perd connaissance au début de l'épisode. | « perd connaissance au début de l'épisode » ne définit pas la syncope (hypoperfusion cérébrale globale, récupération spontanée complète) |
| bradypnée | La FR descend sous 10 par minute. | seuil « FR < 10 » sans source ; la normale dépend de l'âge |
| dysphagie | Le patient sent les aliments s'arrêter derrière le sternum. | réduisait la dysphagie à sa forme œsophagienne rétrosternale, en oubliant la forme oropharyngée |
| nystagmus | Les yeux battent de façon rythmique, souvent vers le côté de la lésion. | « bat souvent vers le côté de la lésion » est faux pour le nystagmus vestibulaire périphérique, qui bat du côté opposé |
| diplopie | Le patient voit double à cause d'une paralysie oculomotrice. | attribuait toute diplopie à une paralysie oculomotrice ; la diplopie monoculaire a une cause oculaire |
| exophtalmie | Les globes sont saillants et le blanc de l'œil apparaît au-dessus de l'iris. | décrivait la rétraction palpébrale (sclère visible au-dessus de l'iris) au lieu de la protrusion du globe |
| hypotonie | Le tonus musculaire est diminué du côté de la lésion cérébelleuse. | limitait l'hypotonie au côté d'une lésion cérébelleuse |
| agitation psychomotrice | Le patient ne tient pas en place, élève la voix, menace ou frappe. | « menace ou frappe » décrit l'agressivité, pas l'agitation |
| aménorrhée | Les règles s'arrêtent depuis plus de trois mois. | ne couvrait que l'aménorrhée secondaire, avec un délai chiffré sans source |
| cachexie | L'IMC est inférieur à 18,5 avec fonte musculaire. | « IMC < 18,5 » définit l'insuffisance pondérale, pas la cachexie (fonte musculaire liée à une maladie chronique) |

## Règles appliquées

- Une à deux phrases verbales, ≤ 40 mots (contrôle automatique), geste de reconnaissance quand il existe.
- Aucun seuil chiffré : les seuils de la Pentade (fréquences, mmHg, délais) ont été retirés faute de source suisse lue ; seules restent les bornes intrinsèques d'une échelle (Glasgow 3 à 15).
- Noms de maladies exclus ; sigles cliniques retenus (SpO2, QRS, QT, ST, PR, GCS, ABCDE, NEWS2, HINTS, IAH, VEMS/CVF, DLCO, PEEP, IMC, etc.).
- Variantes filtrées contre les faux positifs (contextes relus) : exclus « globe » seul (globe oculaire), « anorexie » seule (anorexie mentale), « constrictive » seule (péricardite constrictive), « sa », « st », « pr » seuls ; « contracture » limitée à l'abdomen.

## Consigne pour l'affichage

- Reconnaître les variantes en minuscules, bornées (pas de lettre ni de tiret autour), **la plus longue d'abord** : « claudication de la mâchoire » avant « claudication », « cyanose centrale » avant « cyanose », « toux aboyante » avant « toux », « hypotension orthostatique » avant « hypotension ».
- Sigles courts (cam, bav, iah, gcs…) : bornage strict obligatoire.

## Termes les plus fréquents

fièvre (112), œdème (60), confusion (58), hypotension artérielle (54), dyspnée (53), amaigrissement (44), vomissement (42), tachycardie (41), toux (41), somnolence (29), stridor (27), diarrhée (27), asthénie (25), dysphagie (24), syncope (22), adénopathie (20), palpitations (20), ictère (19), agitation psychomotrice (19), bradycardie (18), prurit (17), état de choc (17), crépitants (17), paresthésies (17), tuméfaction (17)
