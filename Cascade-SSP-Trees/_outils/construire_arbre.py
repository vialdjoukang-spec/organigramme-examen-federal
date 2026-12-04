#!/usr/bin/env python3
"""Construit l'arbre décisionnel d'un SSP : squelette JSON + fiches auditées -> JSON complet -> HTML.

Usage : python construire_arbre.py <squelette.json> <dossier_fiches_auditées> <sortie_sans_extension>
Coût : 0 jeton. Les lignes thérapeutiques sont copiées telles quelles depuis le tableau
« Protocole Thérapeutique » de chaque fiche DX (aucune réécriture, aucune invention).
"""
import json, re, sys, pathlib, hashlib

ICI = pathlib.Path(__file__).resolve().parent
SLOP_TAB = ["Traitement initial ciblé de", "Posologie adaptée au poids et à la fonction"]
INTERDITS = re.compile(r"\b(LOT|Phase [AB]|Partie \d|V0|Appel)\b")


def protocole(fiche: dict):
    # seul un vrai protocole thérapeutique est repris ; un tableau gabarit (slop) est écarté
    for t in fiche.get("tableaux_cliniques", []):
        titre = t.get("titre", "")
        if "rotocole" in titre or "Fenêtre 1" in titre:
            brut = json.dumps(t, ensure_ascii=False)
            if any(m in brut for m in SLOP_TAB):
                return None
            return t
    return None


def fiche_de(src: pathlib.Path, dx: str) -> pathlib.Path:
    """DX.k dans le dossier du SSP, ou renvoi inter-SSP « SSP_NNN/DX.k » vers la fiche auditée d'un autre SSP."""
    m = re.match(r"SSP_0*(\d+)/(.+)$", dx)
    if not m:
        return src / f"{dx}.json"
    n, nom = m.group(1), m.group(2)
    for racine in list(src.parents)[:4]:
        for d in list(racine.glob(f"*/{n}_SSP_*")) + list(racine.glob(f"*/*/{n}_SSP_*")):
            if d.name.split("_")[0] == n:
                for j in sorted(d.glob("json_*")):
                    if "audit" in j.name.lower() and "à_Auditer" not in j.name and (j / f"{nom}.json").exists():
                        return j / f"{nom}.json"
    return src / f"{dx.replace('/', '_')}.json"


def construire(sq_path, src_dir, sortie):
    sq = json.loads(pathlib.Path(sq_path).read_text(encoding="utf-8"))
    src = pathlib.Path(src_dir)
    erreurs, ids = [], set()
    for e in sq["etages"]:
        for nd in e["noeuds"]:
            if nd["id"] in ids:
                erreurs.append(f"id en double : {nd['id']}")
            ids.add(nd["id"])
            if "mecanisme" not in nd:
                erreurs.append(f"{nd['id']} : chaîne déclencheur → mécanisme → conséquence absente")
            meca = nd.get("mecanisme", {})
            for champ, v in [("court", nd.get("court", "")), ("si", nd.get("si", "")), ("geste", nd.get("geste", ""))] + [(f"mecanisme.{k}", meca.get(k, "")) for k in ("declencheur", "cascade", "consequence_cible")]:
                if "!" in v or "?" in v:
                    erreurs.append(f"{nd['id']}.{champ} contient ! ou ?")
                if INTERDITS.search(v):
                    erreurs.append(f"{nd['id']}.{champ} contient un terme de chantier")
            if nd.get("dx") and "lignes" in nd:
                rows, cols, titre, fich = [], None, None, []
                for dx in nd["dx"]:
                    f = fiche_de(src, dx)
                    if not f.exists():
                        erreurs.append(f"{nd['id']} : fichier absent {f.name}")
                        continue
                    t = protocole(json.loads(f.read_text(encoding="utf-8")))
                    if not t:
                        print(f"  info {nd['id']} : aucun protocole exploitable dans {f.name} (absent ou gabarit)")
                        continue
                    cols = cols or t["colonnes"]
                    titre = titre or f"Protocole thérapeutique de la fiche {dx}"   # titre neutre : aucune source non suisse reprise dans la cascade
                    fich.append(f.name)
                    rows += [t["lignes"][i] for i in nd["lignes"] if i < len(t["lignes"])]
                if rows:
                    nd["traitement"] = {"titre": titre, "colonnes": cols, "lignes": rows, "fichier": " + ".join(fich)}
    groupes = {f"@{e['n']}" for e in sq["etages"]}
    for L in sq["liens"]:
        for bout in (L["de"], L["vers"]):
            if bout not in ids and bout not in groupes:
                erreurs.append(f"lien vers inconnu : {bout}")
    ns = [e["n"] for e in sq["etages"]]
    if ns != list(range(len(ns))):
        erreurs.append(f"étages non consécutifs : {ns}")
    if erreurs:
        print("ROUGE\n- " + "\n- ".join(erreurs))
        sys.exit(1)

    sortie = str(sortie)
    sj, sh = pathlib.Path(sortie + ".json"), pathlib.Path(sortie + ".html")
    j = json.dumps(sq, ensure_ascii=False, indent=1)
    sj.write_text(j, encoding="utf-8")
    gabarit = (ICI / "_gabarit_cascade.html").read_text(encoding="utf-8")
    html = gabarit.replace("/*__DATA__*/", j.replace("</", "<\\/")).replace("__TITRE__", f"Arbre décisionnel {sq['ssp']['code']}")
    sh.write_text(html, encoding="utf-8")
    ko = len(html.encode()) / 1024
    print(f"VERT · {len(ids)} nœuds · {len(sq['liens'])} liens · HTML {ko:.0f} Ko · sha256 {hashlib.sha256(html.encode()).hexdigest()[:12]}")


if __name__ == "__main__":
    construire(*sys.argv[1:4])
