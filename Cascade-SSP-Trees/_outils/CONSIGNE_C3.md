# Consigne C3 — réaligner des cascades sur des fiches relivrées par Orcha_2

La fiche auditée fait foi. Orcha_2 a relivré des fiches (messages de 15:14, 15:26 et 15:35 dans `$C/Cowork - Claude Code - coordination.md`, à lire EN ENTIER, sans y écrire). Ta cascade (squelette) et ton algorithme doivent en redevenir la traduction exacte : mêmes urgences, codes, doses, seuils, durées et conduites, mot pour mot sur les chiffres. Sources suisses exclusivement.

Mêmes réglages, mêmes commandes et mêmes interdits que `/home/claude/atelier/CONSIGNE_C1.md` (lis-la), avec `C=$CASCADE_MASTER/_coordination_audit_cascades`.

## Par SSP
1. `python3 porte_skills.py charger <n>` (bloquant) : lis les 6 skills.
2. Relis les fiches relivrées du SSP : Phase_A et chaque DX.k cité dans les messages. Utilise `json.load` et une recherche ciblée.
3. **Vérifie chaque nœud, et pas seulement ceux que la concordance signale.** L'extracteur de passation d'Orcha_2 prenait parfois la section de diagnostic différentiel ou de drapeaux rouges à la place de la conduite aiguë.
   - Pour chaque nœud, confronte `geste` et `court` à la section « Prise en charge aiguë », « conduite » ou « initiale » de la fiche, jamais à « Diagnostic différentiel » ni à « drapeaux rouges ».
   - Corrige tout ce qui ne vient pas de la bonne section.
4. Applique chaque point du message d'Orcha_2 qui concerne ce SSP. Par exemple, en 023 : obstruction complète dans les 6 h, idéalement 2 h, et incomplète en moins de 24 h ; glucagon non recommandé en routine, qui ne retarde jamais l'endoscopie. En 029, DX.15 passe en immédiat.
5. Aligne l'algorithme `algo/<n>.py` sur la cascade, puis mets à jour `vigilance/<n>.md`.
6. `python3 reconstruire_un.py <n>` doit afficher VERT. Lance ensuite la concordance sans numéro et vérifie **0 écart** pour ton SSP.

## Pour un SSP nouveau (passation)
Applique `/home/claude/atelier/CONSIGNE_C2.md`.

Pour **040**, seules 14 fiches sur 16 sont livrées. Crée quand même les deux nœuds DX.4 et DX.13, avec la mention « (à confirmer : fiche non auditée) » dans leur libellé.
- Ne leur mets ni chiffre ni `lignes`.
- Garde leur urgence telle que Phase_A la donne.
- Si le garde-fou les bloque, signale-le dans ton rapport sans contourner.

## Rapport (6 lignes au plus)
Par SSP : ce qui a été corrigé, la concordance obtenue, et tes désaccords éventuels avec une fiche.
