"""construire_pilote.py : fiches du SSP (JSON compilé) + algorithme oui/non -> HTML pilote à 3 versions."""
import json, pathlib, runpy, sys
ICI = pathlib.Path(__file__).parent
fiches = json.loads((ICI / "S7.5.json").read_text(encoding="utf-8"))
algo = runpy.run_path(str(ICI / "algo_S7.5.py"))
dx = {n["id"]: n for e in fiches["etages"] for n in e["noeuds"] if n.get("dx")}
# contrôle : toutes les cibles existent, chaque fiche DX est atteinte, aucune question orpheline
cibles = [t for q in algo["Q"].values() for t in (q["oui"], q["non"])] + [s["vers"] for v in algo["SORTIES"].values() for s in v]
err = []
for t in cibles:
    k, _, i = t.partition(":") if ":" in t else ("q", "", t)
    if (k == "dx" and i not in dx) or (k == "imp" and i not in algo["IMPASSES"]) or (k == "q" and t not in algo["Q"]): err.append("cible absente " + t)
atteints = {t[3:] for t in cibles if t.startswith("dx:")}
err += [f"fiche non atteinte {i} ({dx[i]['label']})" for i in dx if i not in atteints]
entrees = {e["entree"] for e in algo["ETAGES"]}
err += [f"question orpheline {q}" for q in algo["Q"] if q not in entrees and q not in cibles]
err += [f"question {q} : étage inconnu" for q, v in algo["Q"].items() if v["e"] not in {e["id"] for e in algo["ETAGES"]}]
for q, v in algo["Q"].items():
    if not v["q"].endswith("?"): err.append(f"{q} : la question ne finit pas par ?")
if err: sys.exit("ROUGE\n" + "\n".join(err))
data = {"ssp": fiches["ssp"], "etages": algo["ETAGES"], "passages": algo["PASSAGES"], "q": algo["Q"], "impasses": algo["IMPASSES"], "sorties": algo["SORTIES"], "dx": dx}
html = (ICI / "gabarit_pilote.html").read_text(encoding="utf-8").replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")).replace("__TITRE__", "Algorithme S7.5")
out = ICI / "S7.5_algorithme_pilote.html"; out.write_text(html, encoding="utf-8")
print(f"VERT · {len(algo['Q'])} questions · {len(dx)} fiches atteintes · {len(algo['ETAGES'])} étages · {out.name} {len(html)//1024} Ko")
