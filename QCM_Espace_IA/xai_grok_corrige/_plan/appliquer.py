#!/usr/bin/env python3
"""Applique les correctifs à la copie corrigée (0 token).
- _patch/kprime_lot*.json, _patch/images.json, _patch/aips.json, _patch/divers.json : listes d'items COMPLETS
  qui remplacent l'item de même id dans les fichiers de la copie (ordre : kprime, images, aips, divers).
- _patch/retirer.json : liste d'ids à retirer (avec motif).
- _nouveaux/*.json : nouveaux QCM, laissés en place (fichiers à part).
Usage : appliquer.py   (depuis le dossier xai_grok_corrige)
"""
import glob, json, os

ordre = sorted(glob.glob("_patch/kprime_lot*.json")) + [p for p in ("_patch/images.json", "_patch/aips.json", "_patch/divers.json") if os.path.exists(p)]
rempl = {}
for p in ordre:
    for x in json.load(open(p, encoding="utf-8")):
        rempl[x["id"]] = x
retirer = {r["id"] for r in json.load(open("_patch/retirer.json"))} if os.path.exists("_patch/retirer.json") else set()
n = r = 0
for f in sorted(glob.glob("*.json")):
    L = json.load(open(f, encoding="utf-8")); out = []
    for x in L:
        if x["id"] in retirer: r += 1; continue
        if x["id"] in rempl: x = rempl[x["id"]]; n += 1
        out.append(x)
    json.dump(out, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{n} items remplacés, {r} retirés, {len(rempl) - n} correctifs sans cible")
