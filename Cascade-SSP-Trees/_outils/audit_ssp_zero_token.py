#!/usr/bin/env python3
"""Audit tolérance zéro, 0 jeton, des fiches JSON d'un ou plusieurs SSP du dossier Master.

Usage : python audit_ssp_zero_token.py <racine_master> <num> [<num> ...] [--json rapport.json]
Contrôles : structure (8 clés, 14 sections, quotas), interdits de rédaction, slop du 24 novembre,
phrases passe-partout répétées d'une fiche à l'autre, phrases nominales (validateur du moteur), poids.
"""
import json, re, sys, pathlib, collections, importlib.util

CLES = ["meta", "notions_couvertes", "sections", "tableaux_cliniques", "fiches_pkpd",
        "infobulles_why", "vignettes_qcm", "sources_suisses"]
SLOP = ["Le tableau est tel que", "En médecine interne et de premier recours en Suisse,", "AIPS 00000"]
PASSE_PARTOUT = [
    r"En l'absence d'urgence vitale, rassurer le patient, soulager les symptômes",
    r"Mesures hygiéno-diététiques structurées, traitement de fond ciblé à posologie minimale efficace",
    r"éviter toute antibiothérapie ou examen",
    r"Ce mécanisme physiopathologique \(\w+\) explique directement",
]
CHANTIER = re.compile(r"\b(LOT[_ ]?\d*|Phase [AB]|Partie \d+|V0|DX\.\d+|Appel \d+)\b")
ABBR = re.compile(r"\b(?:art|vit|ex|env|p\.ex)\.\s+", re.I)


def charger_moteur(racine):
    for p in [racine.parent / "01_Révision_Examen_Fédéral_CK_CS" / "03_Atelier_IA_Production" / "engine_ssp_v2_g4_api.py"]:
        if p.exists():
            spec = importlib.util.spec_from_file_location("eng", p)
            m = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(m)
                return m
            except Exception as e:  # le moteur reste optionnel
                print("moteur indisponible :", e)
    return None


def textes(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from textes(v)
    elif isinstance(o, list):
        for v in o:
            yield from textes(v)


def dossier_ssp(racine, num):
    for d in racine.glob(f"*/**/{num}_SSP_*"):
        if d.is_dir() and d.name.split("_")[0] == str(num):
            return d
    return None


def auditer(racine, num, eng):
    d = dossier_ssp(racine, num)
    if not d:
        return {"num": num, "erreur": "dossier introuvable"}
    fiches = sorted(d.glob("json_*/*.json"))
    res, phrases = {}, collections.Counter()
    for f in fiches:
        o = json.loads(f.read_text(encoding="utf-8"))
        pb = []
        ks = list(o.keys())
        if ks != CLES:
            pb.append(f"CLES {ks}")
        s = o.get("sections", [])
        if len(s) != 14:
            pb.append(f"SECTIONS {len(s)}")
        q = {"fiches_pkpd": (4, 6), "infobulles_why": (8, 12), "vignettes_qcm": (6, 10), "sources_suisses": (5, 6)}
        for k, (a, b) in q.items():
            n = len(o.get(k, []))
            if not a <= n <= b:
                pb.append(f"QUOTA {k}={n} hors [{a},{b}]")
        tabs = [t.get("titre", "") for t in o.get("tableaux_cliniques", [])]
        for motif, nom in [("rotocole", "Fenêtre protocole"), ("Non Pharmacologique", "Fenêtre non pharmacologique"), ("Interprétation", "Fenêtre interprétation")]:
            if not any(motif in t for t in tabs):
                pb.append(f"MANQUE {nom}")
        tout = "\n".join(textes(o))
        for m in SLOP:
            if m in tout:
                pb.append(f"SLOP « {m} »")
        for m in PASSE_PARTOUT:
            n = len(re.findall(m, tout))
            if n:
                pb.append(f"PASSE-PARTOUT x{n} « {m[:50]} »")
        sec_txt = "\n".join(textes(s))
        if re.search(r"[!?]", sec_txt):
            pb.append(f"PONCTUATION !/? x{len(re.findall(r'[!?]', sec_txt))} dans les sections")
        if ABBR.search(tout):
            pb.append(f"ABREVIATION A POINT x{len(ABBR.findall(tout))}")
        ch = sorted(set(CHANTIER.findall(tout)))
        if ch:
            pb.append(f"TERME CHANTIER {ch[:6]}")
        for w in o.get("infobulles_why", []):
            t = w.get("terme") or w.get("mot") or ""
            if t and not 2 <= len(t) <= 50:
                pb.append(f"WHY terme hors longueur : {t[:30]}")
        ko = len(tout.encode()) / 1024
        if not 60 <= ko <= 105:
            pb.append(f"CALIBRE {ko:.0f} Ko pur hors [60,105]")
        if eng:
            ok, errs = eng.validate_fiche_strict(o)
            pb += [f"MOTEUR {e[:140]}" for e in errs]
        for ph in re.split(r"(?<=[.;])\s+", tout):
            if len(ph) > 70:
                phrases[ph.strip()] += 1
        res[f.name] = {"ko_pur": round(ko, 1), "problemes": pb}
    rep = [p for p, n in phrases.items() if n >= 4]
    return {"num": num, "dossier": str(d.relative_to(racine)), "fiches": res,
            "phrases_repetees_>=4": rep[:40]}


if __name__ == "__main__":
    args = sys.argv[1:]
    sortie = None
    if "--json" in args:
        i = args.index("--json"); sortie = args[i + 1]; args = args[:i] + args[i + 2:]
    racine = pathlib.Path(args[0])
    eng = charger_moteur(racine)
    tous = [auditer(racine, int(n), eng) for n in args[1:]]
    for r in tous:
        f = r.get("fiches", {})
        nb = sum(1 for v in f.values() if v["problemes"])
        print(f"SSP {r['num']:03d} · {len(f)} fiches · {nb} avec défauts · {len(r.get('phrases_repetees_>=4', []))} phrases répétées")
        cpt = collections.Counter(p.split(" ")[0] + " " + p.split(" ")[1] if " " in p else p for v in f.values() for p in v["problemes"])
        for k, n in cpt.most_common(12):
            print(f"   {n:3d} × {k}")
    if sortie:
        pathlib.Path(sortie).write_text(json.dumps(tous, ensure_ascii=False, indent=1), encoding="utf-8")
