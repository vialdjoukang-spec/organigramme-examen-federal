# Consigne — écriture des cascades SSP (agents)

Tout se passe dans le conteneur cloud, sans PC ni GitHub. Les variables d'environnement à exporter dans CHAQUE commande bash :

```
export CASCADE_MASTER=/home/claude/atelier/master CASCADE_OUTILS=/home/claude/atelier/outils
cd /home/claude/atelier/outils/generation
```

## Boucle par SSP (dans l'ordre de ta plage)
1. `python3 digest.py $CASCADE_MASTER <n>` : condensé du SSP (Phase_A §4/§10, différentiels, chaque DX avec CIM, urgence, physiopathologie s3, drapeaux s4, lignes de protocole L0–L3).
2. Écris `dsl/<n>.py` au format EXACT des modèles `dsl/97.py`, `dsl/98.py`, `dsl/99.py` (lis-en un en entier avant le premier SSP, puis plus jamais).
   - `SSP=(num, code, titre, regle_or)` ; `ETAGES=[(titre, question, [nœuds])]` ; `LIENS=[(de, vers, type[, label])]`.
   - Nœud depart/tri : `(id, type, label, famille, court, si, geste, src, declencheur, cascade, consequence)`.
   - Nœud rouge/profil : `(id, type, label, "DX.k" ou ["DX.k","DX.m"], urgence I|U|S|C, famille F1–F10, court, si, geste, src, declencheur, cascade, consequence, lignes)`. `lignes` = indices des lignes du tableau protocole à reprendre (ex. `[0,1,2,3]`), ou `None` si la fiche n'a pas de tableau « Protocole » (le digest ne montre alors aucune ligne L).
   - Étage 0 : départ ; étage 1 : tri (premier geste qui écarte l'urgence vitale) ; étage 2 : branche des urgences (nœuds `rouge`, DX immédiats/urgents) ; étages suivants : branches par mécanisme ou par contexte, du plus grave au plus bénin ; dernier étage éventuel : diagnostic d'exclusion. 3 à 6 nœuds par étage, 7 au maximum.
   - Liens : `dep→tri` suite ; `tri→@2` oui « dans tous les cas » ; `@k→@k+1` non avec une étiquette courte qui dit pourquoi on descend ; liens `transverse` entre diagnostics qui se confondent (étiquette = le discriminant) ; `retour` vers une urgence quand un signe y renvoie. Étiquettes de 1 à 4 mots.
3. `python3 compile.py dsl/<n>.py` doit afficher VERT. Puis `python3 couverture.py <n>` doit afficher VERT.

## Règles de contenu (bloquantes)
- **Chaque fiche DX.k du SSP figure dans au moins un nœud.** Un même DX peut regrouper deux fiches proches dans un nœud (`["DX.3","DX.4"]`), jamais en omettre une.
- Le contenu vient des fiches (digest) : aucune invention de dose, de seuil ou de chiffre absent des fiches. `src` cite la fiche (`DX.k`, `Phase_A §4`).
- Phrases entièrement verbales, claires, concises, en français (sujet + verbe conjugué), y compris `court`, `si`, `geste` et le mécanisme. Pas de phrase nominale.
- Aucun « ! » ni « ? » hors des champs `question` (qui finissent par « ? »). Aucun terme de chantier (LOT, Phase A/B, Partie, V0, Appel) hors `src`.
- `regle_or` : une phrase verbale qui dit ce que le médecin fait en priorité.
- Urgences suisses : 144 ; doses seulement telles qu'écrites dans les fiches.

## Fin
Ne touche à rien d'autre que `dsl/<n>.py` de ta plage (pas de git, pas d'autres dossiers). Si un SSP est NON monographique, transversal, ou si ses fiches manquent, saute-le et note-le. Rapport final, en 10 lignes au plus : SSP livrés VERT, SSP sautés avec la raison, fiches sans tableau Protocole (n, DX.k).
