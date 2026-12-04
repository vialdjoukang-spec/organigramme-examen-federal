"""construire_algo.py <algo/NNN.py> [--toutes-versions]
Fiches compilées du SSP (<CODE>_arbre_decisionnel.json) + algorithme oui/non -> <CODE>_algorithme.html (carte symétrique D).
Cherche le JSON dans $CASCADE_MASTER (arbre_decisionnel_<CODE>/) puis dans $CASCADE_TREES (NNN_SSP_<CODE>/)."""
import json, os, pathlib, re, runpy, sys
ICI = pathlib.Path(__file__).resolve().parent
src = pathlib.Path(sys.argv[1]); algo = runpy.run_path(str(src))
num, code = algo["SSP"][0], algo["SSP"][1]
cands = []
DEFAUT = {"CASCADE_MASTER": str(pathlib.Path.home() / "mnt/OneDrive--Documents/1_Master_EFMH_Situations_Starting_Point")}
for var in ("CASCADE_MASTER", "CASCADE_TREES"):
    r = os.environ.get(var) or DEFAUT.get(var)
    if r and not pathlib.Path(r).exists(): r = None
    if r: cands += list(pathlib.Path(r).rglob(f"{code}_arbre_decisionnel.json"))
cands = [c for c in cands if re.search(rf"(^|/)0*{num}_SSP_{re.escape(code)}(/|$)|arbre_decisionnel_{re.escape(code)}$", str(c.parent))]
cands.sort(key=lambda c: ("_Aud" not in str(c), str(c)))   # dossier audité d'abord
if not cands: sys.exit(f"{num} {code} ROUGE : JSON compilé introuvable")
fiches = json.loads(cands[0].read_text(encoding="utf-8"))
dx = {n["id"]: n for e in fiches["etages"] for n in e["noeuds"] if n.get("dx")}
Q, ET = algo["Q"], algo["ETAGES"]
cibles = [t for q in Q.values() for t in (q["oui"], q["non"])] + [s["vers"] for v in algo.get("SORTIES", {}).values() for s in v]
err = []
for t in cibles:
    if t.startswith("dx:") and t[3:] not in dx: err.append("fiche absente " + t)
    elif t.startswith("imp:") and t[4:] not in algo.get("IMPASSES", {}): err.append("impasse absente " + t)
    elif not t.startswith(("dx:", "imp:")) and t not in Q: err.append("question absente " + t)
atteints = {t[3:] for t in cibles if t.startswith("dx:")}
err += [f"fiche non atteinte {i} ({dx[i]['label']})" for i in dx if i not in atteints]
ids_et = [e["id"] for e in ET]
err += [f"{q} : étage inconnu {v['e']}" for q, v in Q.items() if v["e"] not in ids_et]
err += [f"étage {e['id']} : entrée {e['entree']} absente" for e in ET if e["entree"] not in Q]
entrees = {e["entree"] for e in ET}
err += [f"question orpheline {q}" for q in Q if q not in cibles and q != ET[0]["entree"]]
for q, v in Q.items():
    for k in ("q", "pourquoi", "comment", "lo", "ln"):
        if not v.get(k): err.append(f"{q} : champ {k} vide")
    if not v["q"].rstrip().endswith("?"): err.append(f"{q} : la question ne finit pas par ?")
    for k in ("pourquoi", "comment"):
        if "?" in v.get(k, "") or "!" in v.get(k, ""): err.append(f"{q} : « ? » ou « ! » dans {k}")
for k in [k for k in algo.get("SORTIES", {}) if k not in dx]: err.append("sortie sur fiche absente " + k)
# accessibilité : chaque question est atteignable depuis la racine
vus, pile = set(), [ET[0]["entree"]]
while pile:
    x = pile.pop()
    if x in vus or x not in Q: continue
    vus.add(x); pile += [Q[x]["oui"], Q[x]["non"]]
err += [f"question inatteignable {q}" for q in Q if q not in vus]
# ---------- garde-fous médicaux (bloquants) ----------
RANG = {"immédiat": 0, "urgent": 1, "semi-urgent": 2, "chronique": 3}
def rang_texte(t):
    t = (t or "").lower()
    for mot, r in (("imm", 0), ("vital", 0), ("semi", 2), ("urg", 1), ("chron", 3)):
        if mot in t: return r
    return None
fd = None
src_dos = fiches["ssp"].get("source_dossier", "")
for var in ("CASCADE_MASTER",):
    base = os.environ.get(var) or DEFAUT.get(var)
    if base and src_dos:
        for cand in (pathlib.Path(base).parent / src_dos, pathlib.Path(base) / pathlib.Path(*pathlib.Path(src_dos).parts[1:])):
            if cand.exists(): fd = cand; break
if fd is None: err.append(f"fiches sources introuvables ({src_dos}) : contrôle d'urgence impossible")
# 1. un nœud ne doit jamais être moins urgent que sa fiche
if fd:
    for i, n in dx.items():
        for d_ in n.get("dx", []):
            sys.path.insert(0, str(ICI.parent)); from construire_arbre import fiche_de
            f = fiche_de(fd, d_)   # gère les renvois inter-SSP « SSP_NNN/DX.k »
            if f.exists():
                try: u = rang_texte(json.loads(f.read_text(encoding="utf-8")).get("meta", {}).get("urgence"))
                except Exception: u = None
                if u is not None and RANG.get(n.get("urgence"), 9) > u:
                    err.append(f"urgence sous-estimée : nœud {i} ({n.get('urgence')}) alors que la fiche {d_} est plus urgente")
# 2. ordre du danger dans chaque étage : un « oui » vers une fiche moins grave ne précède pas un « oui » vers une fiche plus grave
for e in ET:
    vu = []
    for qid in [q for q in Q if Q[q]["e"] == e["id"]]:
        t = Q[qid]["oui"]
        if not t.startswith("dx:"): continue
        r = RANG.get(dx[t[3:]].get("urgence"), 9)
        pire = [x for x in vu if x[1] > r]
        if pire and not Q[qid].get("derogation"):
            err.append(f"ordre du danger : {qid} ({dx[t[3:]]['label']}, {dx[t[3:]].get('urgence')}) vient après {pire[0][0]} moins grave ; réordonne ou justifie par une clé « derogation »")
        vu.append((qid, r))
# 3. chaque urgence immédiate est reconnue positivement : par un « oui », ou par le « non » d'une question où l'on n'entre que par un « oui »
for i, n in dx.items():
    meres = [k for k, q in Q.items() if q["non"] == f"dx:{i}"]
    if n.get("urgence") == "immédiat" and f"dx:{i}" not in [q["oui"] for q in Q.values()] and not any(any(q["oui"] == m for q in Q.values()) for m in meres):
        err.append(f"urgence immédiate {i} atteinte seulement par un « non » : il faut une question positive qui la reconnaisse")
# 4. porte des skills (chargés avant l'écriture, vigilance remplie)
sys.path.insert(0, str(ICI)); import porte_skills
PROVISOIRE = "--provisoire" in sys.argv
if PROVISOIRE:   # réservé aux algorithmes écrits avant la porte (registre .porte/heritage.json), jamais à un contenu nouveau
    import hashlib
    her = json.loads((ICI / ".porte" / "heritage.json").read_text(encoding="utf-8"))
    if her.get(str(num)) != hashlib.sha256(src.read_bytes()).hexdigest():
        sys.exit(f"{num} {code} ROUGE : --provisoire refusé, ce fichier n'est pas l'algorithme hérité d'avant la porte des skills")
    defauts, err = err, []
elif not err:   # la porte n'enregistre une validation que si le contenu est déjà sain
    err += [f"PORTE SKILLS : {x}" for x in porte_skills.verifier(num, str(src.resolve()), [f"dx:{i}" for i, n in dx.items() if n.get("urgence") == "immédiat"])]
if err: sys.exit(f"{num} {code} ROUGE\n  " + "\n  ".join(err))
audite = "audit" in src_dos.lower() and "à_Auditer" not in src_dos
data = {"ssp": fiches["ssp"], "etages": ET, "passages": algo.get("PASSAGES", {}), "q": Q, "impasses": algo.get("IMPASSES", {}), "sorties": algo.get("SORTIES", {}), "dx": dx,
        "versions": None if "--toutes-versions" in sys.argv else ["D"],
        "alerte": " ".join(x for x in [
            "ALGORITHME PROVISOIRE : écrit avant la porte des skills médicaux, il attend sa révision." if PROVISOIRE else "",
            ("Contrôles médicaux non satisfaits : " + " · ".join(defauts[:3]) + (f" (+{len(defauts) - 3})" if len(defauts) > 3 else "") + ".") if PROVISOIRE and defauts else "",
            "" if audite else "Fiches de ce SSP non encore auditées : questions, seuils et traitements restent provisoires."] if x)}
# Termes sémiologiques définis au survol : seuls ceux présents dans ce SSP sont embarqués (base commune semio.json).
_sem = ICI / "semio.json"
if _sem.exists():
    import re as _re
    _base = json.loads(_sem.read_text(encoding="utf-8")); _txt = json.dumps({k: data[k] for k in ("q", "dx", "impasses", "etages")}, ensure_ascii=False).lower()
    _pres = lambda f: _re.search(r"(?<![\w])" + _re.escape(f.lower()) + r"(?![\w])", _txt)
    data["semio"] = {t: {"def": v["def"], "variantes": v.get("variantes", [])} for t, v in _base.items() if any(_pres(f) for f in [t, *v.get("variantes", [])] if f)}
html = (ICI / "gabarit_algo.html").read_text(encoding="utf-8").replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")).replace("__TITRE__", f"Algorithme {code}")
out = cands[0].parent / f"{code}_algorithme.html"; out.write_text(html, encoding="utf-8")
print(f"{num} {code} {'PROVISOIRE' if PROVISOIRE else 'VERT'} · {len(Q)} questions · {len(dx)} fiches atteintes · {len(ET)} étages · {out}")
