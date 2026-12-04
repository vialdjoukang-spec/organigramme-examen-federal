"""construire_algo.py <algo/NNN.py> [--toutes-versions]
Fiches compilées du SSP (<CODE>_arbre_decisionnel.json) + algorithme oui/non -> <CODE>_algorithme.html (carte symétrique D).
Cherche le JSON dans $CASCADE_MASTER (arbre_decisionnel_<CODE>/) puis dans $CASCADE_TREES (NNN_SSP_<CODE>/)."""
import json, os, pathlib, re, runpy, sys
ICI = pathlib.Path(__file__).resolve().parent
src = pathlib.Path(sys.argv[1]); algo = runpy.run_path(str(src))
num, code = algo["SSP"][0], algo["SSP"][1]
cands = []
DEFAUT = {"CASCADE_MASTER": str(pathlib.Path.home() / "mnt/OneDrive--Documents/1_Master_EFMH_Situations_Starting_Point")}
for var in ("CASCADE_MASTER", "CASCADE_TREES"):
    r = os.environ.get(var) or DEFAUT.get(var)
    if r and not pathlib.Path(r).exists(): r = None
    if r: cands += list(pathlib.Path(r).rglob(f"{code}_arbre_decisionnel.json"))
cands = [c for c in cands if re.search(rf"(^|/)0*{num}_SSP_{re.escape(code)}(/|$)|arbre_decisionnel_{re.escape(code)}$", str(c.parent))]
if not cands: sys.exit(f"{num} {code} ROUGE : JSON compilé introuvable")
fiches = json.loads(cands[0].read_text(encoding="utf-8"))
dx = {n["id"]: n for e in fiches["etages"] for n in e["noeuds"] if n.get("dx")}
Q, ET = algo["Q"], algo["ETAGES"]
cibles = [t for q in Q.values() for t in (q["oui"], q["non"])] + [s["vers"] for v in algo.get("SORTIES", {}).values() for s in v]
err = []
for t in cibles:
    if t.startswith("dx:") and t[3:] not in dx: err.append("fiche absente " + t)
    elif t.startswith("imp:") and t[4:] not in algo.get("IMPASSES", {}): err.append("impasse absente " + t)
    elif not t.startswith(("dx:", "imp:")) and t not in Q: err.append("question absente " + t)
atteints = {t[3:] for t in cibles if t.startswith("dx:")}
err += [f"fiche non atteinte {i} ({dx[i]['label']})" for i in dx if i not in atteints]
ids_et = [e["id"] for e in ET]
err += [f"{q} : étage inconnu {v['e']}" for q, v in Q.items() if v["e"] not in ids_et]
err += [f"étage {e['id']} : entrée {e['entree']} absente" for e in ET if e["entree"] not in Q]
entrees = {e["entree"] for e in ET}
err += [f"question orpheline {q}" for q in Q if q not in cibles and q != ET[0]["entree"]]
for q, v in Q.items():
    for k in ("q", "pourquoi", "comment", "lo", "ln"):
        if not v.get(k): err.append(f"{q} : champ {k} vide")
    if not v["q"].rstrip().endswith("?"): err.append(f"{q} : la question ne finit pas par ?")
    for k in ("pourquoi", "comment"):
        if "?" in v.get(k, "") or "!" in v.get(k, ""): err.append(f"{q} : « ? » ou « ! » dans {k}")
for k in [k for k in algo.get("SORTIES", {}) if k not in dx]: err.append("sortie sur fiche absente " + k)
# accessibilité : chaque question est atteignable depuis la racine
vus, pile = set(), [ET[0]["entree"]]
while pile:
    x = pile.pop()
    if x in vus or x not in Q: continue
    vus.add(x); pile += [Q[x]["oui"], Q[x]["non"]]
err += [f"question inatteignable {q}" for q in Q if q not in vus]
if err: sys.exit(f"{num} {code} ROUGE\n  " + "\n  ".join(err))
data = {"ssp": fiches["ssp"], "etages": ET, "passages": algo.get("PASSAGES", {}), "q": Q, "impasses": algo.get("IMPASSES", {}), "sorties": algo.get("SORTIES", {}), "dx": dx,
        "versions": None if "--toutes-versions" in sys.argv else ["D"]}
html = (ICI / "gabarit_algo.html").read_text(encoding="utf-8").replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")).replace("__TITRE__", f"Algorithme {code}")
out = cands[0].parent / f"{code}_algorithme.html"; out.write_text(html, encoding="utf-8")
print(f"{num} {code} VERT · {len(Q)} questions · {len(dx)} fiches atteintes · {len(ET)} étages · {out}")
