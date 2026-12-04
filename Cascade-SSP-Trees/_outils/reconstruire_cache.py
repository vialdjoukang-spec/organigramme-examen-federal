#!/usr/bin/env python3
"""Reconstruit les cascades dont une entrée a changé, et saute les autres (cache haché sha256, 0 jeton).

Usage : python reconstruire_cache.py <racine_master> [--etat] [--tout]
Entrées d'une cascade : son squelette, les fiches JSON de son SSP, construire_arbre.py et _gabarit_cascade.html.
Registre : _outils_cascade/generation/.cache_cascades.json. Un échec (ROUGE) n'est jamais mis en cache.
"""
import hashlib, json, pathlib, subprocess, sys
ICI = pathlib.Path(__file__).resolve().parent
OUT = ICI.parent
REG = ICI / ".cache_cascades.json"

def h(chemins):
    hh = hashlib.sha256()
    for p in sorted(chemins):
        hh.update(p.name.encode()); hh.update(p.read_bytes())
    return hh.hexdigest()

def main(racine, etat=False, tout=False):
    reg = json.loads(REG.read_text()) if REG.exists() else {}
    if etat:
        for k, v in sorted(reg.items()): print(k, v["sha"][:12], "sauts", v.get("sauts", 0))
        return
    outils = [OUT / "construire_arbre.py", OUT / "_gabarit_cascade.html"]
    fait = saute = ko = 0
    R = pathlib.Path(racine).resolve()
    for sq in sorted(list(R.glob("*/*/arbre_decisionnel_*/*_squelette.json")) + list(R.glob("*/*/*/arbre_decisionnel_*/*_squelette.json"))):
        code = sq.name.replace("_squelette.json", "")
        d = json.loads(sq.read_text(encoding="utf-8"))
        # suit l'audit : prend le dossier de fiches courant (audité d'abord), même si le SSP a été renommé
        cands = sorted(sq.parent.parent.glob("json_*")); aud = [x for x in cands if "audit" in x.name.lower() and "à_Auditer" not in x.name]
        fd = (aud or cands or [R.parent / d["ssp"]["source_dossier"]])[0]
        rel = str(fd.relative_to(R.parent)).replace("\\", "/")
        if rel != d["ssp"]["source_dossier"]:
            d["ssp"]["source_dossier"] = rel; sq.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        fiches = list(fd.glob("*.json")) if fd.exists() else []
        sha = h([sq, *fiches, *outils])
        html = sq.parent / f"{code}_arbre_decisionnel.html"
        e = reg.get(code, {})
        if not tout and e.get("sha") == sha and html.exists():
            e["sauts"] = e.get("sauts", 0) + 1; saute += 1; continue
        r = subprocess.run([sys.executable, str(OUT / "construire_arbre.py"), sq.name, str(fd), f"{code}_arbre_decisionnel"],
                           cwd=sq.parent, capture_output=True, text=True)
        print(code, (r.stdout or r.stderr).strip()[:120])
        if r.returncode == 0: reg[code] = {"sha": sha, "sauts": e.get("sauts", 0)}; fait += 1; REG.write_text(json.dumps(reg, indent=1))
        else: ko += 1
    REG.write_text(json.dumps(reg, indent=1))
    print(f"Bilan : {fait} reconstruites, {saute} sautées (inchangées), {ko} ROUGE")

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], "--etat" in a, "--tout" in a)
