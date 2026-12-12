# Lot 5 : normalisation du champ differentiels.noeud des voisins hors enum (« conduite », texte libre).
# NB : anti_clone.py n'utilise pas ce champ (score nœud = cible, clé, écartés, bio) ; correction de schéma seulement.
# Remplacement textuel ciblé (une seule ligne par item) pour ne pas re-sérialiser les fichiers d'autres lots.
import json, re
V = {"F/tour11/qcm.json": {"FT11-016": ("conduite", "abstention"), "FT11-098": ("conduite", "urgence")},
     "F/tour7/qcm.json": {"FT7-083": ("affirmations", "traitement")},
     "G/tour8/qcm.json": {"GT8-080": ("décision", "urgence")},
     "O/tour13/qcm.json": {"OT13-062": ("Agression récente, stable, hésite à porter plainte", "ethique_droit")}}
for f, m in V.items():
    b = f.replace("qcm.json", "avant_corrections_20261208f_qcm.json")
    s = open(b, encoding="utf-8").read()
    for i, (old, new) in m.items():
        a = s.index('"id": "%s"' % i); e = s.find('"id": "', a + 10); e = len(s) if e < 0 else e
        seg = s[a:e]; pat = '"noeud": %s' % json.dumps(old, ensure_ascii=False)
        assert seg.count(pat) == 1, (f, i, seg.count(pat))
        s = s[:a] + seg.replace(pat, '"noeud": "%s"' % new) + s[e:]
    json.loads(s); open(f, "w", encoding="utf-8").write(s); print(f, list(m))
