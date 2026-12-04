"""couverture.py <num…> : vérifie qu'un squelette compilé couvre chaque fiche DX.k de son SSP, sans « ! » ni « ? » ni terme de chantier."""
import json, os, pathlib, re, sys
R = pathlib.Path(os.environ["CASCADE_MASTER"])
ok = True
for n in map(int, sys.argv[1:]):
    d = next(x for x in list(R.glob(f"*/{n}_SSP_*")) + list(R.glob(f"*/*/{n}_SSP_*")) if x.name.split("_")[0] == str(n))
    fd = sorted(d.glob("json_*")); fd = [x for x in fd if "audit" in x.name.lower() and "à_Auditer" not in x.name] or fd; fd = fd[0]
    dx_fiches = {f.stem for f in fd.glob("DX.*.json")}
    sq = list(d.glob("arbre_decisionnel_*/*_squelette.json"))
    if not sq: print(f"{n} ROUGE : aucun squelette"); ok = False; continue
    s = json.loads(sq[0].read_text(encoding="utf-8"))
    dx_noeuds = {x for e in s["etages"] for nd in e["noeuds"] for x in (nd.get("dx") or [])}
    manque = sorted(dx_fiches - dx_noeuds, key=lambda x: int(x.split(".")[1]))
    txt = json.dumps(s, ensure_ascii=False)
    interdits = [c for c in ("!", "?") if c in re.sub(r'"question": "[^"]*"', "", txt)]
    chantier = re.findall(r"\b(LOT|Phase [AB]|Partie|V0|Appel)\b", re.sub(r'"(src|source_dossier)": "[^"]*"', "", txt))
    etat = "VERT" if not (manque or interdits or chantier) else "ROUGE"; ok &= etat == "VERT"
    print(f"{n} {etat} · {len(dx_fiches)} DX · manquent {manque or '—'} · interdits {interdits or '—'} · chantier {sorted(set(chantier)) or '—'}")
sys.exit(0 if ok else 1)
