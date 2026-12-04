"""rafraichir_faits.py <n> : recalcule `faits_fiche_auditee` des nœuds DX du squelette avec l'extracteur CORRIGÉ d'Orcha_2
(passation_orcha1.py, lu sans rien écrire dans passation/) et affiche, nœud par nœud, l'ancienne et la nouvelle conduite aiguë."""
import json, os, pathlib, sys, types
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from filtre_sources import purger
M = pathlib.Path(os.environ["CASCADE_MASTER"]); C = M / "_coordination_audit_cascades"
po = types.ModuleType("po"); sys_argv = sys.argv; sys.argv = ["x", str(M)]
exec(compile((C / "passation_orcha1.py").read_text(encoding="utf-8").replace('if __name__ == "__main__":', "if False:"), "po", "exec"), po.__dict__)
sys.argv = sys_argv
n = int(sys.argv[1])
sq = next((p for g in (f"*/{n}_SSP_*_Aud*/arbre*/*_squelette.json", f"*/*/{n}_SSP_*_Aud*/arbre*/*_squelette.json", f"*/{n}_SSP_*/arbre*/*_squelette.json", f"*/*/{n}_SSP_*/arbre*/*_squelette.json") for p in M.glob(g)))
d = json.loads(sq.read_text(encoding="utf-8")); fd = M.parent / d["ssp"]["source_dossier"]
for e in d["etages"]:
    for x in e["noeuds"]:
        if not x.get("dx") or "/" in x["dx"][0] or x["dx"][0].startswith("Phase_A"): continue
        f = fd / f"{x['dx'][0]}.json"
        if not f.exists(): continue
        nouv = po.faits(json.loads(f.read_text(encoding="utf-8")))
        for r in purger(nouv):  # sources suisses exclusivement (Vial) : le reste est signalé
            print(f"  ⚠ {x['id']} ({x['dx'][0]}) cite encore une source étrangère {r}")
        anc = (x.get("faits_fiche_auditee") or {}).get("conduite_aigue")
        if anc != nouv.get("conduite_aigue"):
            print(f"\n=== {x['id']} ({x['dx'][0]}) — CONDUITE À REVÉRIFIER\n  geste actuel : {x.get('geste','')}\n  ancienne conduite extraite : {anc}\n  conduite correcte : {nouv.get('conduite_aigue')}")
        x["faits_fiche_auditee"] = nouv
sq.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"\n{sq.name} : faits rafraîchis.")
