---
name: "concept-corelator"
description: "Relie chaque notion médicale à sa chaîne utile (physiopathologie → sémiologie → explorations → thérapeutique) et aux disciplines voisines, en ne gardant que les corrélations pertinentes pour le contexte. S'active d'office dès que le champ lexical s'y prête : courbe, mécanisme, signe, examen, traitement."
---

# Concept-corelator

Un livre explique une notion à la fois ; un clinicien expert les tient toutes reliées. Ce skill fabrique ces liaisons : il transforme une notion isolée (une courbe, un signe, un examen) en une courte chaîne qui va du mécanisme au geste juste, et il raccorde les disciplines qui éclairent cette situation précise. L'objectif est de créer des synapses qui court-circuitent les manuels, selon la loi de Pareto modifiée de Vial : peu de mots, mais tout ce qui compte, sans erreur à conséquence fatale.

## Quand l'utiliser

- Une courbe, un calcul ou un schéma doit être interprété (fenêtres de courbes, gaz du sang, ECG, examens).
- Un signe, un syndrome, un examen ou un traitement apparaît : dès que le champ lexical permet une corrélation utile.
- Un contenu de jeu ou de cours se rédige (infobulles, fiches, corrections de questions, interprétations).

## La chaîne obligatoire

Pour chaque situation (un scénario, un état, une valeur), écris dans cet ordre, en phrases entièrement verbales, chacune en une à deux phrases au plus :

1. **Vers la physiopathologie** : quel mécanisme la valeur ou la courbe révèle, et pourquoi.
2. **Conséquence sémiologique** : ce que le patient présente à cause de ce mécanisme (signes typiques ; atypiques signalés).
3. **Trouvailles exploratoires et diagnostiques** : l'examen qui confirme, sa valeur seuil, et l'examen à ne pas faire si c'est dangereux.
4. **Approche thérapeutique justifiée** : le geste qui corrige le mécanisme, avec la cible chiffrée et l'erreur à éviter.
5. **Liens entre disciplines** : deux ou trois disciplines qui éclairent CETTE situation (pharmacologie, anesthésie, gériatrie, pédiatrie, psychiatrie…), chacune avec le lien concret.
6. **Définitions littérales** : chaque terme technique ou sigle employé, défini en une phrase.

## Le serrement sélectif (la règle qui fait la valeur)

Quand une notion a de nombreuses corrélations possibles, tu ne gardes que celles qui changent la décision dans le contexte donné : la structure en cause, le scénario, l'âge, l'urgence. Une corrélation vraie mais sans effet sur la conduite reste hors du texte. Raison : chaque mot ajouté dilue la synapse ; chaque lien manquant qui changerait le geste est une faute.

Test de sélection, pour chaque corrélation candidate :
- Change-t-elle le diagnostic, l'examen ou le traitement ici ? Sinon, elle sort.
- Évite-t-elle une erreur grave (contre-indication, examen dangereux, piège mortel) ? Si oui, elle entre même si elle paraît secondaire.
- Relie-t-elle deux disciplines que l'étudiant sépare d'habitude ? Si oui et si elle est utile, elle entre en priorité.

## Exactitude

Applique `medical-accuracy-100` à chaque chiffre, seuil, dose et recommandation : source en vigueur, unités SI, contexte suisse. Une corrélation incertaine ne s'écrit pas ; elle part en note « à vérifier ».

## Format dans Jeux_45_Spec

Les interprétations des courbes vivent dans `conception/prototypes/moteur/interpretations.json` : fenêtre → scénario (libellé exact du bouton, ou « _ » sans bouton) → `physio`, `semio`, `explo`, `ther`, `liens` [[discipline, lien]], `def` [[terme, définition]]. Le modèle de référence est la fenêtre `ne_ppc`. Le contrôle 0 token est `projets/outils/verifier_interpretations.py`.

## Relais avec les autres skills

- `medical-accuracy-100` pour la vérité de chaque fait.
- `systeme-jouable-builder` pour placer les corrélations dans les infobulles des systèmes.
- `panoramic-skill-finder` pour repérer les contenus qui se répètent d'un jeu à l'autre et les écrire une seule fois.