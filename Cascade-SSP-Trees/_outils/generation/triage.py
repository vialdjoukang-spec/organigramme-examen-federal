import json,sys,pathlib,re
R=pathlib.Path(sys.argv[1]); a,b=int(sys.argv[2]),int(sys.argv[3])
SLOP=["Le tableau est tel que","En médecine interne et de premier recours en Suisse,","AIPS 00000"]
idx={}
for d in R.glob("*/*_SSP_*"):
    if d.is_dir(): idx[int(d.name.split("_")[0])]=d
for d in R.glob("*/*/*_SSP_*"): 
    if d.is_dir(): idx[int(d.name.split("_")[0])]=d
for d in R.glob("*/*/*/*_SSP_*"):
    if d.is_dir(): idx[int(d.name.split("_")[0])]=d
for n in range(a,b+1):
    d=idx.get(n)
    if not d: print(n,"ABSENT"); continue
    fds=sorted(x.name for x in d.glob("json_*")); arb=list(d.glob("arbre_decisionnel_*"))
    fd=d/fds[0] if fds else None
    circ="?";nd=0;slop=0;pa=0
    if fd:
        fs=list(fd.glob("*.json")); nd=sum(1 for f in fs if f.name.startswith("DX."))
        pa=(fd/"Phase_A.json").stat().st_size//1024 if (fd/"Phase_A.json").exists() else 0
        for f in fs:
            t=f.read_text(encoding="utf-8")
            slop+=sum(t.count(s) for s in SLOP)
            if f.name=="Phase_A.json":
                m=re.search(r'"circuit":\s*"([^"]+)"',t); circ=m.group(1) if m else "?"
    print(n,d.name,"|",",".join(fds),"| circ",circ,"| DX",nd,"| PA",pa,"Ko | slop",slop,"| arbre" if arb else "")
