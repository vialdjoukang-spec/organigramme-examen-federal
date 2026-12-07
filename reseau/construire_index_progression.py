#!/usr/bin/env python3
"""Index léger de la progression unifiée (0 token).
Usage : python3 reseau/construire_index_progression.py <ponts.json> <cours-ssp/manifeste.json> <sortie.json>
Produit, pour chacun des 248 SSP : titre, famille G/S/F/O, lien de cascade, nombre de QCM par producteur,
fichiers du cours audité (id, titre, sections). reseau/progression.js le lit pour calculer couverture et conseils
sans charger ponts.json (1,9 Mo). Aucune donnée personnelle : la progression reste dans le navigateur.
Signature : AAI (Anthropic AI)"""
import json, re, sys

ponts, manif, sortie = sys.argv[1:4]
P = json.load(open(ponts, encoding="utf-8"))["ssp"]
M = {s["code"]: s for s in json.load(open(manif, encoding="utf-8"))["ssp"]}
out = {}
for code, e in P.items():
    m = M.get(code, {})
    L = e.get("liens", {})
    q = {}
    for l in L.get("qcm", []):
        h = re.search(r"#(cours|anthropic|gemini|xai)&", l["u"])
        n = re.search(r"(\d[\d\s']*)\s*$", l["t"])
        if h and n:
            q[h.group(1)] = int(re.sub(r"\D", "", n.group(1)))
    casc = [c["u"] for c in L.get("cascade", []) if "algorithme" in c["u"]] or [c["u"] for c in L.get("cascade", [])]
    out[code] = {
        "n": m.get("nom") or e.get("titre", ""),
        "num": e.get("num", ""),
        "f": code[0],
        "c": casc[0] if casc else "",
        "q": q,
        "d": [[f["id"], f["titre"].split(" — ")[0], f.get("sections", 0)] for f in m.get("fichiers", [])],
    }
json.dump({"genere": "construire_index_progression.py", "ssp": out}, open(sortie, "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
print(f"index progression : {len(out)} SSP, {sum(1 for v in out.values() if v['d'])} avec cours audité, "
      f"{sum(1 for v in out.values() if v['q'])} avec QCM")
