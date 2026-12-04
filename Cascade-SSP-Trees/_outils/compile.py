"""compile.py <fichier.py> : DSL compact -> squelette obsidian-arrow-cascade/1, placé et construit (0 jeton)."""
import json,sys,pathlib,subprocess,re
FAM={"F1":"F1 · Neuro-anatomie et voies autonomes","F2":"F2 · Coagulation et thrombose","F3":"F3 · Néphron et équilibre hydro-électrolytique","F4":"F4 · Hémodynamique et circuits vasculaires","F5":"F5 · Immunité et inflammation","F6":"F6 · Axes endocriniens et thermorégulation","F7":"F7 · Synapses et cibles pharmacologiques","F8":"F8 · Ventilation et perfusion","F9":"F9 · Hépato-digestif et métabolisme","F10":"F10 · Oncogenèse et séquences critiques"}
URG={"I":"immédiat","U":"urgent","S":"semi-urgent","C":"chronique"}
import os
R=pathlib.Path(os.environ.get("CASCADE_MASTER") or pathlib.Path.home()/"mnt/OneDrive--Documents/1_Master_EFMH_Situations_Starting_Point")
O=pathlib.Path(os.environ.get("CASCADE_OUTILS") or pathlib.Path.home()/"mnt/OneDrive--Documents/01_Révision_Examen_Fédéral_CK_CS/03_Atelier_IA_Production/_outils_cascade")
ns={}; exec(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"),ns)
num,code,titre,regle=ns["SSP"]
d=next(x for x in list(R.glob(f"*/{num}_SSP_*"))+list(R.glob(f"*/*/{num}_SSP_*")) if x.name.split("_")[0]==str(num))
fd=sorted(d.glob("json_*")); fd=[x for x in fd if "audit" in x.name.lower() and "à_Auditer" not in x.name] or fd; fd=fd[0]
def node(t):
    if t[1] in("depart","tri","conduite"):
        i,ty,lab,fam,court,si,geste,src,dec,cas,cons=t; n={"id":i,"type":ty,"label":lab,"famille":FAM[fam],"court":court,"si":si,"geste":geste,"src":src}
    else:
        i,ty,lab,dx,u,fam,court,si,geste,src,dec,cas,cons,lig=t
        n={"id":i,"type":ty,"label":lab,"dx":dx if isinstance(dx,list) else [dx],"urgence":URG[u],"famille":FAM[fam],"court":court,"si":si,"geste":geste,"src":src}
        if lig is not None: n["lignes"]=lig
    n["mecanisme"]={"declencheur":dec,"cascade":cas,"consequence_cible":cons}; return n
sq={"schema":"obsidian-arrow-cascade/1","ssp":{"num":num,"code":code,"titre":titre,"circuit":"MONOGRAPHIQUE","source_dossier":str(fd.relative_to(R.parent)).replace("\\","/"),"regle_or":regle},
 "etages":[{"n":k,"titre":e[0],"question":e[1],"noeuds":[node(t) for t in e[2]]} for k,e in enumerate(ns["ETAGES"])],
 "liens":[]}
for l in ns["LIENS"]:
    a,b,ty,*lab=l; L={"de":a,"vers":b,"type":ty}
    if lab: L["label"]=lab[0]
    sq["liens"].append(L)
# porte BLOQUANTE des skills : la fiche-nœud ne se compile que si les skills médicaux ont été chargés avant son écriture
sys.path.insert(0,str(O/"algo")); import porte_skills
imm=[f"dx:{n['id']}" for e in sq["etages"] for n in e["noeuds"] if n.get("urgence")=="immédiat"]
bloc=porte_skills.verifier(num,str(pathlib.Path(sys.argv[1]).resolve()),imm)
if bloc: sys.exit(f"{num} {code} ROUGE · PORTE SKILLS\n  "+"\n  ".join(bloc))
out=d/f"arbre_decisionnel_{code}"; out.mkdir(exist_ok=True)
(out/f"{code}_squelette.json").write_text(json.dumps(sq,ensure_ascii=False,indent=1),encoding="utf-8")
r=subprocess.run([sys.executable,str(O/"construire_arbre.py"),f"{code}_squelette.json",str(fd),f"{code}_arbre_decisionnel"],cwd=out,capture_output=True,text=True)
print(num,code,(r.stdout or r.stderr).strip())
