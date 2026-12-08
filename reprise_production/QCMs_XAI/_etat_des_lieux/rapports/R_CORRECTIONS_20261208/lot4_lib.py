# Bibliothèque du lot 4 (08.12.2026, après le contre-audit indépendant) : remplacements ciblés et vérifiés.
# R() exige que l'ancien texte soit présent (rejeu sûr) ; S() fixe une valeur.
import json
def _get(i, path):
    o = i; ks = path.split(".")
    for k in ks[:-1]: o = _step(o, k)
    return o, ks[-1]
def _step(o, k):
    if isinstance(o, list):
        if k.isdigit(): return o[int(k)]
        return [x for x in o if x.get("lettre") == k][0]
    return o[k]
def R(i, path, old, new):
    o, k = _get(i, path)
    if isinstance(o, list) and not k.isdigit():
        t = [x for x in o if x.get("lettre") == k][0]; assert old in t["texte"], (i["id"], path, old); t["texte"] = t["texte"].replace(old, new); return
    if isinstance(o, list): k = int(k)
    assert old in o[k], (i["id"], path, old); o[k] = o[k].replace(old, new)
def S(i, path, val):
    o, k = _get(i, path)
    if isinstance(o, list) and not k.isdigit(): [x for x in o if x.get("lettre") == k][0]["texte"] = val; return
    if isinstance(o, list): k = int(k)
    o[k] = val
def run(sauv, dst, fns):
    d = json.load(open(sauv, encoding="utf-8")); n = 0
    for it in d:
        if it["id"] in fns: fns[it["id"]](it); n += 1
    assert n == len(fns), (n, sorted(fns))
    open(dst, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    return n
