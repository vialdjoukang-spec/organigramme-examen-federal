# Consigne C4 — corriger les nœuds dont la conduite venait d'une mauvaise section

L'extracteur de passation d'Orcha_2 prenait parfois la conduite aiguë dans le diagnostic différentiel ou dans les drapeaux rouges. Certains nœuds de nos cascades ont donc un `geste`, un `court` ou un `si` faux. La fiche auditée fait foi : chiffres mot pour mot, sources suisses.

Mêmes réglages, commandes et interdits que `/home/claude/atelier/CONSIGNE_C1.md` (lis-la).

## Par SSP
1. `python3 porte_skills.py charger <n>` (bloquant).
2. `python3 rafraichir_faits.py <n>` recalcule les faits avec l'extracteur corrigé et affiche chaque nœud à revérifier : son geste actuel, l'ancienne conduite et la conduite correcte.
3. Pour chaque nœud affiché, relis la section « Prise en charge aiguë », « conduite » ou « initiale » de la fiche. Réécris ensuite `geste`, `court` et `si` si nécessaire, en phrases verbales, avec les chiffres mot pour mot.
4. Aligne `algo/<n>.py` sur la cascade, puis mets à jour `vigilance/<n>.md`.
5. `python3 reconstruire_un.py <n>` doit être VERT. La concordance, lancée sans numéro, doit donner 0 écart pour ton SSP.

## Rapport (6 lignes au plus)
Pour chaque SSP : le nombre de nœuds corrigés, les plus importants nommés, et le résultat de la concordance.
