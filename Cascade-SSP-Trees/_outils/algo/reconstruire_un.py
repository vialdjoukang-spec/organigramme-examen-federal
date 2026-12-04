"""reconstruire_un.py <n> : après correction d'un squelette et/ou de algo/<n>.py, reconstruit la cascade et l'algorithme d'un SSP audité.
Porte des skills BLOQUANTE sur le squelette comme sur l'algorithme. Prend toujours le dossier SSP audité (_Aud) et ses fiches auditées."""
import json, os, pathlib, subprocess, sys
ICI = pathlib.Path(__file__).resolve().parent; OUT = ICI.parent
sys.path.insert(0, str(ICI)); import porte_skills
n = int(sys.argv[1]); R = pathlib.Path(os.environ["CASCADE_MASTER"])
ds = sorted([d for d in list(R.glob(f"*/{n}_SSP_*")) + list(R.glob(f"*/*/{n}_SSP_*")) if d.is_dir() and d.name.split("_")[0] == str(n)], key=lambda d: "_Aud" not in d.name)
ssp = ds[0]; arb = next(ssp.glob("arbre_decisionnel_*")); code = arb.name.replace("arbre_decisionnel_", "")
fd = [x for x in sorted(ssp.glob("json_*")) if "audit" in x.name.lower() and "à_Auditer" not in x.name]
if not fd: sys.exit(f"{n} ROUGE : aucune fiche auditée dans {ssp}")
sq = arb / f"{code}_squelette.json"; d = json.loads(sq.read_text(encoding="utf-8"))
imm = [f"dx:{x['id']}" for e in d["etages"] for x in e["noeuds"] if x.get("urgence") == "immédiat"]
bloc = porte_skills.verifier(n, str(sq), imm)
if bloc: sys.exit(f"{n} {code} ROUGE · PORTE SKILLS (squelette)\n  " + "\n  ".join(bloc))
rel = str(fd[0].relative_to(R.parent)).replace("\\", "/")
if d["ssp"].get("source_dossier") != rel:
    d["ssp"]["source_dossier"] = rel; sq.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
r = subprocess.run([sys.executable, str(OUT / "construire_arbre.py"), sq.name, str(fd[0]), f"{code}_arbre_decisionnel"], cwd=arb, capture_output=True, text=True)
print("cascade :", (r.stdout or r.stderr).strip()[-200:])
if r.returncode: sys.exit(1)
r = subprocess.run([sys.executable, str(ICI / "construire_algo.py"), str(ICI / f"{n}.py")], capture_output=True, text=True)
print("algorithme :", (r.stdout or r.stderr).strip()[:600]); sys.exit(r.returncode)
