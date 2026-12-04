import json,sys,pathlib,re
R=pathlib.Path(sys.argv[1])
CAT=json.loads((R/'CATALOGUE_SCHEMAS_CORPUS_248_SSPs.json').read_text(encoding='utf-8'))['by_ssp']
def dossier(n):
    for d in R.glob(f"*/**/{n}_SSP_*"):
        if d.is_dir() and d.name.split("_")[0]==str(n): return d
def cut(s,n): s=re.sub(r"\s+"," ",str(s)); return s if len(s)<=n else s[:n]+"…"
for n in map(int,sys.argv[2:]):
    d=dossier(n); fd=sorted(d.glob("json_*"))
    fd=[x for x in fd if "audit" in x.name.lower() and "à_Auditer" not in x.name] or fd
    fd=fd[0]
    print(f"##### SSP {n} « {CAT.get(f'SSP_{n:03d}',{}).get('titre')} » · dossier {d.relative_to(R.parent)} · fiches {fd.name}")
    pa=fd/"Phase_A.json"
    if pa.exists():
        p=json.loads(pa.read_text(encoding="utf-8")); m=p["meta"]
        print(f"PA {m.get('code_profiles')} · {m.get('nom_ssp')} · {m.get('circuit')}")
        for i,s in enumerate(p["sections"],1):
            if i in (4,10): print(f" §{i} {cut(s['titre'],70)} :: "+" / ".join(cut(x,110) for x in s.get('points_cles',[])[:3]))
        for t in p["tableaux_cliniques"]:
            if "ifférenti" in t["titre"] or "lgorithme" in t["titre"] or "Matrice" in t["titre"]:
                print(" T "+cut(t["titre"],60)+" :: "+" | ".join(cut(r[0],40) for r in t["lignes"]))
    try: print("NOM", json.loads((fd/"DX.1.json").read_text(encoding="utf-8"))["meta"].get("nom_ssp"))
    except Exception: pass
    def k(f): return int(f.stem.split(".")[1])
    for f in sorted(fd.glob("DX.*.json"),key=k):
        o=json.loads(f.read_text(encoding="utf-8")); m=o["meta"]; s=o["sections"]
        print(f"{f.stem} {cut(m.get('titre') or m.get('nom_dx') or m.get('nom') or f.stem,90)} · {m.get('cim')} · {m.get('urgence')}")
        for i in (2,3):
            if i<len(s): print(f"  s{i+1}: "+" / ".join(cut(x,105) for x in s[i].get('points_cles',[])[:2 if i==2 else 1]))
        t=next((t for t in o["tableaux_cliniques"] if "rotocole" in t.get("titre","")),None)
        if t:
            for j,r in enumerate(t["lignes"][:4]): print(f"  L{j} {cut(r[0],38)} :: {cut(r[1],75)}")
