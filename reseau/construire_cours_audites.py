#!/usr/bin/env python3
"""Publie les cours SSP audités (fiches JSON de 1_Master…/<SSP>/json_*audité*/) en lecture.

Usage : construire_cours_audites.py <dossier_Master> <sortie>   (sortie = _site/cours-ssp)
Produit : <sortie>/data/<code>/{Phase_A,DX.n}.json, <sortie>/manifeste.json,
          et copie reseau/cours/{index,lecteur}.html. Lecture seule des fiches (zone d'Orcha_2).
"""
import glob, json, os, re, shutil, sys

master, sortie = sys.argv[1], sys.argv[2]
ici = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(sortie, "data"), exist_ok=True)
ponts = {}
try: ponts = json.load(open(os.path.join(ici, "ponts.json"), encoding="utf-8")).get("ssp", {})
except Exception: pass

def cle(n):
    m = re.match(r"DX\.(\d+)", n)
    return (0, 0) if n.startswith("Phase_A") else (1, int(m.group(1)) if m else 999)

ssps = {}
for d in sorted(glob.glob(os.path.join(master, "**", "json_*audit*"), recursive=True)):
    dlow = os.path.basename(d).lower()
    if "à_auditer" in dlow or "a_auditer" in dlow:
        continue
    fichiers = sorted(
        (f for f in glob.glob(os.path.join(d, "*.json")) if os.path.basename(f).startswith(("Phase_A", "DX."))),
        key=lambda f: cle(os.path.basename(f)),
    )
    if not fichiers: continue
    parent_name = os.path.basename(os.path.dirname(d))
    pm = re.match(r"^(\d+)_SSP_([GSFO]\d+(?:\.\d+)?)", parent_name)
    fb_num = pm.group(1).zfill(3) if pm else ""
    fb_code = pm.group(2) if pm else None
    items, code, base = [], None, None
    for f in fichiers:
        try: j = json.load(open(f, encoding="utf-8"))
        except Exception: continue
        if not isinstance(j, dict): continue
        m = j.get("meta") if isinstance(j.get("meta"), dict) else {}
        c_here = m.get("code_profiles")
        if isinstance(c_here, str) and re.match(r"^[GSFO]\d", c_here.strip()):
            code = code or c_here.strip()
        nom = os.path.basename(f)[:-5]
        items.append({"id": nom, "titre": m.get("titre", nom), "cim": m.get("cim", ""), "urgence": m.get("urgence", ""),
                      "sections": len(j.get("sections", [])), "qcm": len(j.get("vignettes_qcm", []))})
        if (nom == "Phase_A" or base is None) and isinstance(c_here, str) and c_here.strip():
            base = {"code": c_here.strip(), "num": re.sub(r"\D", "", str(m.get("ssp", ""))).zfill(3) if re.sub(r"\D", "", str(m.get("ssp", ""))) else fb_num,
                    "nom": m.get("nom_francais", ""), "circuit": m.get("circuit", "")}
    code = code or fb_code
    if not code or not items: continue
    p = ponts.get(code, {})
    if base is None:
        base = {"code": code, "num": fb_num or str(p.get("num", "")).zfill(3), "nom": p.get("titre", ""), "circuit": ""}
    if not base.get("code"): base["code"] = code
    if not base.get("num") or base["num"] == "000": base["num"] = fb_num or str(p.get("num", "")).zfill(3)
    if not base.get("nom"): base["nom"] = p.get("titre", code)
    cible = os.path.join(sortie, "data", code)
    os.makedirs(cible, exist_ok=True)
    for f in fichiers: shutil.copy(f, cible)
    ssps[code] = dict(base, dossier=parent_name, fichiers=items,
                      cascade=(p.get("liens", {}).get("cascade") or []))
# SSP sans cours audité : gardés dans le manifeste pour la cascade seule
for code, p in ponts.items():
    if code not in ssps:
        ssps[code] = {"code": code, "num": p.get("num", ""), "nom": p.get("titre", ""), "fichiers": [],
                      "cascade": p.get("liens", {}).get("cascade") or []}
ordre = lambda c: ("GSFO".find(c[:1]), [int(x) for x in re.findall(r"\d+", c)])
liste = [ssps[c] for c in sorted(ssps, key=ordre)]
json.dump({"genere": True, "audites": sum(1 for s in liste if s["fichiers"]), "ssp": liste},
          open(os.path.join(sortie, "manifeste.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for p in ("index.html", "lecteur.html"):
    shutil.copy(os.path.join(ici, "cours", p), os.path.join(sortie, p))
print(f"cours audités : {sum(1 for s in liste if s['fichiers'])} SSP, {sum(len(s['fichiers']) for s in liste)} fichiers ; {len(liste)} SSP au manifeste")

# Ponts : chaque SSP audité gagne le lien « Cours audité » en tête de ses cours (copie publiée seulement)
if len(sys.argv) > 3 and os.path.exists(sys.argv[3]):
    P = json.load(open(sys.argv[3], encoding="utf-8"))
    base = "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cours-ssp/lecteur.html#"
    for s in liste:
        if s["fichiers"] and s["code"] in P.get("ssp", {}):
            L = P["ssp"][s["code"]].setdefault("liens", {})
            L["cours"] = [{"u": base + s["code"], "t": f"Cours audité {s['code']}"}] + [c for c in L.get("cours", []) if "cours-ssp" not in c["u"]]
    json.dump(P, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("ponts : liens « Cours audité » ajoutés")
