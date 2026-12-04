# Contrôle cahier des charges — 600 QCM

- Conformes : **0** / 600
- Non conformes : **600**

## Erreurs par type (nombre d'items touchés)

| Règle | Items |
|---|---:|
| SCHEMA: redaction absent | 600 |
| CORRECTION: sources au format [Société/auteur, année, document] | 600 |
| CARAC: ≥ 5 entiers 1-71 uniques (72-75 jamais déclarées) | 600 |
| SCHEMA: qualite (statut, difficulte_cible, niveau) | 600 |
| SCHEMA: format ∉ A|Kprime|LongMenu|Sequence | 600 |
| CORRECTION: conduite_suisse manquant | 600 |
| CORRECTION: aucune source suisse | 600 |
| RAPPELS: 2 à 5 requis | 600 |
| SCHEMA: ancien schéma (reponse_correcte / caracteristiques_75 / reponses_kprime) | 600 |
| SCHEMA: polarite | 600 |
| CORRECTION: mecanisme manquant | 600 |
| CORRECTION: piege < 30 car. | 600 |
| SCHEMA: id hors motif ^([GSFO][0-9]{2}-[0-9]{3}|[GSFO]T[23]-[0-9]{3})$ | 600 |
| CORRECTION: pourquoi_juste manquant | 600 |
| CORRECTION: pourquoi_juste < 30 car. | 600 |
| SCHEMA: ssp_titre_fr | 600 |
| SCHEMA: differentiels.cible / noeud | 600 |
| SCHEMA: ssp compact absent (ex. S205) | 600 |
| CORRECTION: piege manquant | 600 |
| INTERDIT: identifiant d'item ou code de SSP visible | 76 |
| INTERDIT: mot de production dans le texte visible | 16 |
| UNIVERSELLE: n° 24 non respectée | 8 |
| UNIVERSELLE: n° 12 non respectée | 4 |
| UNIVERSELLE: n° 67 non respectée | 1 |

## Contrôles de banque

- BANQUE: caractéristiques 1-71 non incarnées et vérifiées : [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71]
- BANQUE: formats présents ['Menu Long', 'Type A', "Type K'"] (A, Kprime, LongMenu requis)
- BANQUE: < 2 nombres d'options différents en Type A
- BANQUE: < 3 nombres de « + » différents en K′
- BANQUE: aucune grandeur présentée en 2 unités (n° 29)
