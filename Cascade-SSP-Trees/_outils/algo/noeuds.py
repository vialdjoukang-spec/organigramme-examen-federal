"""noeuds.py <num> : liste les fiches-nœuds compilées d'un SSP (id, DX, urgence, label, court) à cibler en dx:<id>."""
import json, os, pathlib, re, sys
n = int(sys.argv[1])
for var in ("CASCADE_MASTER", "CASCADE_TREES"):
    r = os.environ.get(var)
    if not r: continue
    for f in pathlib.Path(r).rglob("*_arbre_decisionnel.json"):
        m = re.search(r"/0*(\d+)_SSP_[^/]+/", str(f))
        if m and int(m.group(1)) == n:
            d = json.loads(f.read_text(encoding="utf-8"))
            print(f"SSP {n} · code {d['ssp']['code']} · {d['ssp']['titre']}\nRègle d'or : {d['ssp'].get('regle_or','')}")
            for e in d["etages"]:
                for x in e["noeuds"]:
                    if x.get("dx"): print(f"  dx:{x['id']:<16} {'/'.join(x['dx']):<14} {x['urgence']:<12} {x['label']} :: {x['court']}")
            sys.exit(0)
sys.exit(f"SSP {n} : JSON compilé introuvable")
