#!/usr/bin/env python3
"""construire_ponts.py — index de correspondance inter-plateformes (0 token, relançable).

Produit reseau/ponts.json : pour chaque SSP (code PROFILES et numéro 001–248) et chaque diagnostic
(nom normalisé sans accent ni casse, code CIM si présent), la liste des URL publiées où il apparaît :
cascade, cours SSP, Clinical Skills (atlas), QCM (qcm.html#producteur&q=…), paraclinique, biologie,
pharmacologie, transversal. reseau/ponts.js lit ce fichier et pose la pastille « Aller à » au survol.

Règles :
- Une URL n'entre que si sa page existe dans le site construit (fichier source copié par pages.yml ou
  site.yml) ; l'option --http vérifie en plus chaque page en ligne (HTTP 200) et retire les autres.
- Un diagnostic n'entre que s'il relie au moins deux plateformes (sinon la pastille ne sert à rien).
- Saut automatique : l'empreinte (arbres git des sources + modifications locales + ce script) est
  comparée à celle de ponts.json ; rien ne change → rien n'est réécrit.

Usage : python3 reseau/construire_ponts.py [--jeux ../Jeux_45_Spec] [--force] [--http]
Lecture seule sur 1_Master_EFMH_Situations_Starting_Point (fiches auditées) et sur Jeux_45_Spec.
Signature : AAI (Anthropic AI)
"""
import argparse, glob, hashlib, json, os, re, subprocess, sys, unicodedata, urllib.request
from collections import Counter, defaultdict

ORG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = "https://vialdjoukang-spec.github.io/organigramme-examen-federal/"
J = "https://vialdjoukang-spec.github.io/Jeux_45_Spec/"
SORTIE = os.path.join(ORG, "reseau", "ponts.json")
CS = "Clinical_Skills_CS_by_Gemini_Extrem_Training"
MASTER = "1_Master_EFMH_Situations_Starting_Point"
PROTOS = ("moteur", "arene45", "commun", "veille", "paraclinique", "biologie-site", "transversal-site", "pharmaco-reseau")
PROD = {"anthropic": "Anthropic", "gemini": "Gemini", "xai": "xAI"}
MAX_PAR_PLATEFORME = 3
# Termes trop génériques pour porter une pastille seuls.
VIDES = {"normal", "normale", "diagnostic", "traitement", "examen", "autre", "autres", "aucun", "fracture", "tumeur",
         "infection", "douleur", "fievre", "toux", "masse", "kyste", "lesion", "trauma", "choc", "sepsis aigu"}


def norm(s):
    """Même règle que ponts.js : sans accent, minuscule, tout séparateur → une espace."""
    s = unicodedata.normalize("NFD", str(s or "")).replace("’", "'")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^0-9a-zœæß]+", " ", s).strip()


def variantes(nom):
    """Nom complet, nom sans parenthèse, partie avant « — », « : », « / » ou « , »."""
    out = {norm(nom)}
    base = re.sub(r"\s*\([^)]*\)", "", str(nom)).strip()
    out.add(norm(base))
    for sep in (" — ", " – ", " : ", ": ", " / ", ", "):
        if sep in base:
            tete = norm(base.split(sep)[0])
            if len(tete.split()) >= 2:  # « Aphasie — … » ne fait pas d'« aphasie » un alias
                out.add(tete)
    return {v for v in out if len(v) >= 5 and v not in VIDES}


def charger(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def git_empreinte(depot, chemins):
    h = hashlib.sha256()
    for c in chemins:
        r = subprocess.run(["git", "-C", depot, "rev-parse", "HEAD:" + c], capture_output=True, text=True)
        h.update((c + "=" + r.stdout.strip() + "\n").encode())
    r = subprocess.run(["git", "-C", depot, "status", "--porcelain", "--", *chemins], capture_output=True, text=True)
    h.update(r.stdout.encode())
    return h.hexdigest()


def code_qcm(s):
    """F202 → F2.2 ; S416 → S4.16 ; G9 → G9 ; « SSP S2.1 » → S2.1."""
    s = str(s or "").replace("SSP", "").strip().upper()
    m = re.fullmatch(r"([GSFO])(\d)\.(\d{1,2})", s)
    if m:
        return f"{m[1]}{m[2]}.{int(m[3])}"
    m = re.fullmatch(r"([SFO])(\d)(\d{2})", s)
    if m:
        return f"{m[1]}{m[2]}.{int(m[3])}"
    m = re.fullmatch(r"G(\d{1,2})", s)
    return f"G{int(m[1])}" if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jeux", default=os.path.join(os.path.dirname(ORG), "Jeux_45_Spec"))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--http", action="store_true", help="vérifie aussi chaque page en ligne (HTTP 200)")
    a = ap.parse_args()
    JX = os.path.abspath(a.jeux)
    if not os.path.isdir(JX):
        sys.exit(f"Jeux_45_Spec introuvable : {JX}")

    script_sha = hashlib.sha256(open(__file__, "rb").read()).hexdigest()
    emp = hashlib.sha256((script_sha + git_empreinte(ORG, ["Cascade-SSP-Trees", MASTER, "Claude", CS + "/data", "reseau/qcm", "app_v2.html",
                                                            "outils/receptacle.py", ".github/workflows/pages.yml"]) +
                          git_empreinte(JX, ["conception/prototypes", "conception/html/tetrade.html", ".github/workflows/site.yml",
                                             "conception/outils/transversal"]) + str(a.http)).encode()).hexdigest()
    if not a.force and os.path.exists(SORTIE):
        try:
            if charger(SORTIE)["_meta"]["empreinte"] == emp:
                print("ponts.json à jour (empreinte inchangée) : rien à faire.")
                return
        except Exception:
            pass

    os.chdir(ORG)
    sys.path.insert(0, os.path.join(ORG, "outils"))
    from receptacle import plage

    # ---------- Existence des pages dans le site construit ----------
    prets = open("Claude/_reference/prets.txt", encoding="utf-8").read().strip()
    verdicts = {int(f.split("LOT_")[1][:3]): charger(f).get("verdict", "")
                for f in glob.glob("Claude/LOT_[0-9][0-9][0-9]/audits/contre_audit.audit.json")}
    lots_ok = (set(plage(prets)) | {n for n, v in verdicts.items() if v == "ACCEPTE"}) if prets else {n for n, v in verdicts.items() if v == "ACCEPTE"}
    lots_ok = {n for n in lots_ok if verdicts.get(n, "ACCEPTE") == "ACCEPTE"}

    def fichier_source(url):
        u = url.split("#")[0].split("?")[0]
        if u.endswith("/"):
            u += "index.html"
        if u.startswith(O):
            p = u[len(O):]
            if p.startswith("cascades/"):
                q = p[len("cascades/"):]
                return None if q.startswith(("_outils", "_pilotes")) else os.path.join(ORG, "Cascade-SSP-Trees", q)
            if p.startswith("reseau/"):
                return os.path.join(ORG, p)
            if p == "clinical-skills/app/index.html":
                return os.path.join(ORG, CS, "app/index.html")
            m = re.match(r"Claude/LOT_(\d{3})/", p)
            if m:
                return os.path.join(ORG, p) if int(m[1]) in lots_ok else None
            return None
        if u.startswith(J + "jeux/"):
            p = u[len(J + "jeux/"):]
            if p == "plans/pentade.html":
                return os.path.join(JX, "conception/html/tetrade.html")
            if p.split("/")[0] in PROTOS:
                return os.path.join(JX, "conception/prototypes", p)
        return None

    def existe(url):
        f = fichier_source(url)
        return bool(f) and os.path.isfile(f)

    # ---------- SSP (référentiel des 248) ----------
    s = open("app_v2.html", encoding="utf-8").read()
    i = s.find("const SSP=[")
    liste = json.loads(s[i + 10:s.find("]];", i) + 2])
    SSP = {}
    for n, (code, titre, _) in enumerate(liste, 1):
        SSP[code] = {"num": f"{n:03d}", "titre": titre, "alias": set(), "liens": defaultdict(list)}
    num2code = {v["num"]: k for k, v in SSP.items()}

    # ---------- Diagnostics : collecte puis fusion ----------
    occ = []  # (nom, cim, plateforme, lien|None, ssp|None)
    parent = {}

    def trouve(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    taille = Counter()

    def unir(x, y):
        rx, ry = trouve(x), trouve(y)
        if rx == ry:
            return
        if taille[rx] + taille[ry] > 12:  # garde-fou : pas de grappe géante par transitivité
            return
        parent[ry] = rx
        taille[rx] += taille[ry]

    def ajouter(nom, plateforme, lien=None, cim=None, ssp=None):
        vs = variantes(nom)
        if not vs:
            return
        occ.append((nom, cim, plateforme, lien, ssp, vs))
        for v in vs:
            if v not in parent:
                parent[v] = v
                taille[v] = 1
        tete = norm(nom) if norm(nom) in vs else sorted(vs)[0]
        for v in vs:
            unir(tete, v)
        if cim and re.fullmatch(r"[A-Z]\d{2}\.\d+", cim.strip()):
            c = "cim:" + cim.strip()
            parent.setdefault(c, c)
            taille.setdefault(c, 0)
            unir(tete, c)

    # Fiches auditées (lecture seule) : num SSP → dossier json, DX → (titre, cim)
    maitre = {}
    for d in glob.glob(f"{MASTER}/**/json_*", recursive=True):
        if not os.path.isdir(d):
            continue
        m = re.match(r"(\d+)_SSP_", os.path.basename(os.path.dirname(d)))
        if m:
            maitre.setdefault(f"{int(m[1]):03d}", d)
    fiche = {}
    for num, d in maitre.items():
        for f in glob.glob(os.path.join(d, "DX.*.json")):
            try:
                mt = charger(f).get("meta", {})
            except Exception:
                continue
            fiche[(num, os.path.basename(f)[:-5])] = (mt.get("titre", ""), str(mt.get("cim", "") or "").split()[0] if mt.get("cim") else "")

    # Cascades
    for f in sorted(glob.glob("Cascade-SSP-Trees/[1-4]_*/**/*_arbre_decisionnel.json", recursive=True)):
        d = charger(f)
        sp = d["ssp"]
        code = sp["code"]
        num = f"{int(sp['num']):03d}"
        if code not in SSP:
            continue
        rel = os.path.relpath(f, "Cascade-SSP-Trees").replace(os.sep, "/")
        algo = O + "cascades/" + rel.replace("_arbre_decisionnel.json", "_algorithme.html")
        carte = O + "cascades/" + rel.replace(".json", ".html")
        if existe(algo):
            SSP[code]["liens"]["cascade"].append({"u": algo, "t": f"Algorithme {code}"})
        if existe(carte):
            SSP[code]["liens"]["cascade"].append({"u": carte, "t": f"Carte des diagnostics {code}"})
        SSP[code]["alias"].add(sp.get("titre", ""))
        lien = algo if existe(algo) else (carte if existe(carte) else None)
        for e in d["etages"]:
            for n in e["noeuds"]:
                if n["type"] in ("depart", "tri"):
                    continue
                cim = None
                for ref in n.get("dx") or []:
                    m = re.match(r"(?:SSP_(\d{3})/)?(DX\.\d+)", ref)
                    if m:
                        t = fiche.get((m[1] or num, m[2]))
                        if t:
                            cim = cim or t[1]
                            ajouter(t[0], "cascade", lien and {"u": lien, "t": f"Cascade {code}"}, t[1], code)
                ajouter(n["label"], "cascade", lien and {"u": lien, "t": f"Cascade {code}"}, cim, code)

    # Fiches auditées sans cascade : le diagnostic existe (alias, CIM) mais n'apporte pas de lien.
    for (num, dx), (titre, cim) in fiche.items():
        ajouter(titre, "fiche", None, cim, num2code.get(num))

    # Cours publiés (réceptacle) : Phase A = cours du SSP ; Phase B = cours du diagnostic.
    for lot in sorted(lots_ok):
        dossier = f"Claude/LOT_{lot:03d}"
        code = num2code.get(f"{lot:03d}")
        for f in sorted(glob.glob(f"{dossier}/LOT_{lot:03d}_Phase_*.html")):
            url = O + f.replace(os.sep, "/")
            if not existe(url):
                continue
            base = os.path.basename(f)
            if "_Phase_A" in base and code:
                SSP[code]["liens"]["cours"].append({"u": url, "t": f"Cours {code} · vue d'ensemble"})
                continue
            txt = open(f, encoding="utf-8", errors="ignore").read(300000)
            m = re.search(r">\s*DX\.\d+\s*[—–-]\s*([^<]{3,160})<", txt)
            nom = m[1].strip() if m else ""
            if nom and not nom.startswith("LOT_"):
                ajouter(nom, "cours", {"u": url, "t": f"Cours {code or lot}"}, None, code)

    # Clinical Skills : atlas filtré par système
    cs_url = O + "clinical-skills/app/index.html"
    if existe(cs_url):
        sys_ssp = defaultdict(Counter)
        for f in sorted(glob.glob(f"{CS}/data/atlas_shards/*.json")):
            d = charger(f)
            for it in d.get("items", []):
                u = f"{cs_url}?view=atlas&sys={it['systeme']}"
                code = num2code.get(f"{int(it.get('ssp_num') or 0):03d}")
                ajouter(it.get("titre", ""), "cs", {"u": u, "t": f"Atlas CS · {d.get('label', it['systeme'])}"}, it.get("cim"), code)
                if code:
                    sys_ssp[code][(it["systeme"], d.get("label", it["systeme"]))] += 1
        for code, c in sys_ssp.items():
            (sy, lab), _ = c.most_common(1)[0]
            SSP[code]["liens"]["cs"].append({"u": f"{cs_url}?view=atlas&sys={sy}", "t": f"Atlas CS · {lab}"})

    # Biologie (site) : #patho=id
    jb = J + "jeux/biologie-site/index.html"
    if existe(jb):
        for p in charger(os.path.join(JX, "conception/prototypes/biologie-site/donnees/pathologies.json")):
            ajouter(p["nom"], "biologie", {"u": f"{jb}#patho={p['id']}", "t": "Biologie · bilan"})

    # Paraclinique : #onglet=…&ouvrir=chaîne des ancêtres (ouvre le chemin jusqu'à la case)
    jp = J + "jeux/paraclinique/index.html"
    if existe(jp):
        for ong, types in (("imagerie", {"Pathologie"}), ("explorations", {"Diagnostic", "Diagnostic · Psyché", "Tracé pathologique"})):
            d = charger(os.path.join(JX, f"conception/prototypes/paraclinique/donnees/reseau_{ong}.json"))
            par = {n["id"]: n for n in d["noeuds"]}
            for n in d["noeuds"]:
                if n.get("type") not in types:
                    continue
                ch, x, vus = [], n, set()
                while x and x.get("de") and x["id"] not in vus:
                    vus.add(x["id"])
                    x = par.get(x["de"][0])
                    if x:
                        ch.append(x["id"])
                if not ch:
                    continue
                ajouter(n["texte"], "paraclinique", {"u": f"{jp}#onglet={ong}&ouvrir={','.join(reversed(ch))}", "t": f"Paraclinique · {ong}"})

    # Pharmacologie (squelette publié ; lecture seule) : #ouvrir=id
    jf = J + "jeux/pharmaco-reseau/index.html"
    sq = os.path.join(JX, "conception/prototypes/pharmaco-reseau/squelette.json")
    if existe(jf) and os.path.isfile(sq):
        for n in charger(sq).get("nodes", []):
            if n.get("niveau") == "pathologie":
                ajouter(n["text"], "pharmaco", {"u": f"{jf}#ouvrir={n['id']}", "t": "Pharmacologie"})

    # ---------- Grappes de diagnostics ----------
    grappes = defaultdict(lambda: {"noms": Counter(), "cim": set(), "ssp": set(), "liens": defaultdict(list), "alias": set()})
    for nom, cim, pf, lien, ssp, vs in occ:
        g = grappes[trouve(sorted(vs)[0])]
        g["noms"][nom.strip()] += 3 if pf in ("cascade", "fiche", "cours") else 1
        g["alias"] |= vs
        if cim:
            g["cim"].update(re.findall(r"[A-Z]\d{2}(?:\.\d+)?", cim))
        if ssp:
            g["ssp"].add(ssp)
        if lien and lien["u"] not in {x["u"] for x in g["liens"][pf]}:
            g["liens"][pf].append(lien)

    # Nom générique ← formes précisées : « Hyperkaliémie » reçoit les cascades, cours et atlas
    # d'« Hyperkaliémie sévère… » (sens unique : la forme précisée garde ses seuls liens).
    gl = list(grappes.values())
    prefixes = defaultdict(set)
    for i, g in enumerate(gl):
        for v in g["alias"]:
            m = v.split()
            for k in (1, 2):
                if len(m) > k:
                    prefixes[" ".join(m[:k])].add(i)
    for i, g in enumerate(gl):
        for v in sorted(g["alias"]):
            if len(v.split()) > 2 or len(v) < 8 or v in VIDES:
                continue
            for j in sorted(prefixes.get(v, ())):
                if j == i:
                    continue
                for pf in ("cascade", "cours", "cs"):
                    for l in gl[j]["liens"][pf]:
                        if len(g["liens"][pf]) < MAX_PAR_PLATEFORME and l["u"] not in {x["u"] for x in g["liens"][pf]}:
                            g["liens"][pf].append(l)
                g["ssp"] |= gl[j]["ssp"]

    # Transversal : leçon dont le titre contient le nom (≥ 6 caractères)
    jt = J + "jeux/transversal-site/index.html"
    lecons = []
    if existe(jt):
        lecons = [(norm(l["titre"]), l["id"], l["titre"]) for l in charger(os.path.join(JX, "conception/prototypes/transversal-site/lecons.json")) if l.get("id")]

    def charger_parties(f):
        """Items de reseau/qcm/<p>.json, parties comprises quand le fichier est découpé (xai)."""
        d = charger(f); L = list(d.get("items", []))
        for nom in d.get("parties") or []: L += charger(os.path.join(os.path.dirname(f), nom)).get("items", [])
        return L
    # QCM : comptes par producteur, même filtre que qcm.html (minuscules, accents conservés)
    banques = {}
    for p in PROD:
        f = f"reseau/qcm/{p}.json"
        if os.path.exists(f):
            banques[p] = [(code_qcm(q.get("ssp")), (str(q.get("ssp", "")) + " " + str(q.get("titre", "")) + " " + str(q.get("vignette", "")) + " " + str(q.get("question", ""))).lower())
                          for q in charger_parties(f)]
    qcm_url = O + "reseau/qcm.html"
    for code, v in SSP.items():
        for p, L in banques.items():
            n = sum(1 for c, _ in L if c == code)
            if n:
                v["liens"]["qcm"].append({"u": f"{qcm_url}#{p}&ssp={code}", "t": f"QCM {PROD[p]} · {n}"})

    dx = {}
    alias = {}
    for g in grappes.values():
        if not any(g["liens"].values()):
            continue
        nom = sorted(g["noms"].items(), key=lambda kv: (-kv[1], len(kv[0])))[0][0]
        cle = norm(re.sub(r"\s*\([^)]*\)", "", nom)) or norm(nom)
        if lecons:
            for ln, lid, lt in lecons:
                if any(len(v) >= 8 and len(v.split()) >= 2 and re.search(r"\b" + re.escape(v) + r"\b", ln) for v in g["alias"]):
                    if len(g["liens"]["transversal"]) < MAX_PAR_PLATEFORME:
                        g["liens"]["transversal"].append({"u": f"{jt}#lecon={lid}", "t": f"Transversal · {lt[:60]}"})
        q = nom.lower()
        q = re.sub(r"\s*\([^)]*\)", "", q).strip()
        for p, L in banques.items():
            n = sum(1 for _, t in L if q in t)
            if n and len(q) >= 5:
                g["liens"]["qcm"].append({"u": f"{qcm_url}#{p}&q={urllib.request.quote(q)}", "t": f"QCM {PROD[p]} · {n}"})
        plateformes = {k for k, v in g["liens"].items() if v}
        if len(plateformes) < 2:
            continue
        while cle in dx:
            cle += "_"
        dx[cle] = {"nom": nom, "cim": sorted(g["cim"]), "ssp": sorted(g["ssp"], key=lambda c: SSP[c]["num"]),
                   "liens": {k: v[:MAX_PAR_PLATEFORME] for k, v in g["liens"].items() if v}}
        for v in g["alias"]:
            alias.setdefault(v, "d:" + cle)

    ssp_out = {}
    for code, v in SSP.items():
        liens = {k: x for k, x in v["liens"].items() if x}
        if not liens:
            continue
        ssp_out[code] = {"num": v["num"], "titre": v["titre"], "liens": liens}
        for t in {v["titre"]} | v["alias"]:
            for x in variantes(t):
                if len(x) >= 6:
                    alias.setdefault(x, "s:" + code)

    # ---------- Vérification HTTP facultative ----------
    morts = []
    if a.http:
        pages = sorted({l["u"].split("#")[0].split("?")[0] for e in list(dx.values()) + list(ssp_out.values()) for L in e["liens"].values() for l in L})
        ok = {}
        for u in pages:
            try:
                r = urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=20)
                ok[u] = r.status == 200
            except Exception:
                ok[u] = False
        morts = [u for u, v in ok.items() if not v]
        for e in list(dx.values()) + list(ssp_out.values()):
            for k in list(e["liens"]):
                e["liens"][k] = [l for l in e["liens"][k] if ok.get(l["u"].split("#")[0].split("?")[0])]
                if not e["liens"][k]:
                    del e["liens"][k]

    compte = Counter()
    for e in list(dx.values()) + list(ssp_out.values()):
        for k, L in e["liens"].items():
            compte[k] += len(L)
    res = {"_meta": {"quoi": "Index des ponts entre plateformes (reseau/construire_ponts.py, 0 token)",
                     "empreinte": emp, "ssp": len(ssp_out), "diagnostics": len(dx), "alias": len(alias),
                     "liens_par_plateforme": dict(sorted(compte.items())), "pages_mortes_retirees": morts,
                     "regles": "URL retenue seulement si la page existe dans le site construit ; diagnostic retenu s'il relie au moins deux plateformes.",
                     "signature": "AAI (Anthropic AI)"},
           "ssp": ssp_out, "dx": dx, "alias": dict(sorted(alias.items()))}
    with open(SORTIE, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
    print(f"ponts.json : {len(ssp_out)} SSP, {len(dx)} diagnostics, {len(alias)} alias, {os.path.getsize(SORTIE) // 1024} Ko")
    print("Liens par plateforme :", dict(sorted(compte.items())))
    if morts:
        print("Pages mortes retirées :", len(morts))


if __name__ == "__main__":
    main()
