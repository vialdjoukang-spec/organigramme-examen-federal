#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Concordance de vérité médicale entre une cascade (arbre_decisionnel_<CODE>/<CODE>_arbre_decisionnel.json)
et les fiches auditées du même SSP (json_<CODE>_audité_1X_neon/). 0 token, lecture seule.

Pour chaque nœud de la cascade qui renvoie à une fiche (champ src ou dx) :
  1. URGENCE  : l'urgence du nœud doit égaler meta.urgence de la fiche (rouge ⇒ fiche immediate/urgent).
  2. CIM      : tout code CIM cité dans le nœud doit être celui de la fiche (ou présent dans son texte).
  3. CHIFFRES : tout nombre suivi d'une unité clinique (mg, µg, g, UI, mmol/L, mL/kg, %, h, j, semaines, mmHg…)
                cité dans le nœud doit figurer dans le texte de la fiche source (même valeur, même unité).
  4. SOURCES  : toute source citée par la cascade doit être suisse (paliers 1–3 des fiches : AIPS, Compendium,
                Swissmedic, OFSP, sociétés suisses, SwissPedDose…), conformément à la règle « source suisse exclusive ».
Sortie : un rapport Markdown par SSP + un résumé JSON. Écart = la cascade doit être corrigée par Orcha_1
(la fiche auditée fait foi), sauf si Orcha_2 signale une erreur dans la fiche elle-même.

  python concordance_cascade_fiches.py <racine_master> [N ...]      (sans N : tous les SSP audités ayant une cascade)
"""
import json, re, sys, unicodedata
from pathlib import Path

R = Path(sys.argv[1])
NUMS = {int(x) for x in sys.argv[2:]}
OUT = R / "_coordination_audit_cascades" / "concordance"
OUT.mkdir(parents=True, exist_ok=True)

UNITES = r"(?:mg/kg/j|mg/kg/h|mg/kg|mg/j|mg|µg/kg|µg|mcg|g/L|g/kg|g/j|g|UI/kg|UI|mmol/L|mmol/h|mmol|µmol/L|mL/kg/h|mL/kg|mL/h|mL|L/min|L|%|mmHg|cmH2O|bpm|/min|°C|SA|ans|mois|semaines|jours|j|heures|h|minutes|min|Ko|cm|mm)"
NUM_RE = re.compile(r"(?<![\w.,])(\d+(?:[.,]\d+)?(?:\s*(?:à|-|–)\s*\d+(?:[.,]\d+)?)?)\s*(" + UNITES + r")(?![\w/])")
CIM_RE = re.compile(r"\b([A-TV-Z]\d{2}(?:\.\d{1,2})?)\b")
SUISSE = re.compile(r"AIPS|Compendium|Swissmedic|OFSP|BAG|Swiss|suisse|SSMI|SSI\b|SGIM|SSORL|SSP\b|SSGO|SGGG|SwissPedDose|pediatrics\.ch|Smarter Medicine|SUVA|LAMal|OPAS|FMH|ISFM|USZ|CHUV|HUG|Insel|Tox Info|toxinfo|SSC|SGK|SSN|SwissNeoNet|EKIF|CFV|unisanté|Unisanté|Liste des spécialités|LiMA|SIWF", re.I)
URG = {"immediate": "immédiat", "immédiat": "immédiat", "urgent": "urgent", "semi-urgent": "semi-urgent",
       "semi_urgent": "semi-urgent", "chronique": "chronique", "non urgent": "chronique", "differe": "chronique", "différé": "chronique"}


def norm(s):
    s = unicodedata.normalize("NFC", str(s)).replace(" ", " ").replace("\xa0", " ")
    return re.sub(r"\s+", " ", s.replace(",", ".")).lower()


def textes(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from textes(v)
    elif isinstance(x, list):
        for v in x:
            yield from textes(v)
    elif isinstance(x, (str, int, float)):
        yield str(x)


def chiffres(s):
    out = set()
    for v, u in NUM_RE.findall(s):
        v = re.sub(r"\s*(?:à|-|–)\s*", "–", v.replace(",", "."))
        out.add((v, u))
    return out


def present(val, unite, corpus):
    bornes = val.split("–")
    variantes = {val.replace("–", " à "), val.replace("–", "-"), val.replace("–", "–"), val.replace("–", " - "), val.replace("–", " – ")}
    for v in variantes:
        if re.search(re.escape(norm(v)) + r"\s*" + re.escape(norm(unite)), corpus):
            return True
    # tolérance : chaque borne présente avec l'unité ailleurs dans la fiche
    return all(re.search(r"(?<![\d.])" + re.escape(b) + r"\s*(?:à|-|–)?\s*[\d.]*\s*" + re.escape(norm(unite)), corpus) for b in bornes)


def un_ssp(arb):
    code = arb.name.replace("arbre_decisionnel_", "")
    comp = arb / f"{code}_arbre_decisionnel.json"
    ssp_dir = arb.parent
    fd = [x for x in ssp_dir.glob("json_*") if "audit" in x.name.lower() and "Auditer" not in x.name]
    if not comp.exists() or not fd:
        return None
    fiches = {}
    for f in fd[0].glob("*.json"):
        try:
            o = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        fiches[f.stem] = (o, norm(" ".join(textes(o))))
    d = json.loads(comp.read_text(encoding="utf-8"))
    ecarts, n_noeuds, n_chiffres = [], 0, 0
    # Renvoi vers la fiche auditée d'un AUTRE SSP (zéro duplication) : src ou dx = "SSP_006/DX.20"
    for et in d.get("etages", []):
        for nd in et.get("noeuds", []):
            for r in [nd.get("src")] + list(nd.get("dx") or []):
                m2 = re.fullmatch(r"SSP_(\d{3})/(DX\.\d+|Phase_A)", str(r or "").strip())
                if m2 and r not in fiches:
                    cible = [x for x in list(R.glob(f"*/{int(m2.group(1))}_SSP_*/json_*")) + list(R.glob(f"*/*/{int(m2.group(1))}_SSP_*/json_*"))
                             if "audit" in x.name.lower() and "Auditer" not in x.name and (x / f"{m2.group(2)}.json").exists()]
                    if cible:
                        o2 = json.loads((cible[0] / f"{m2.group(2)}.json").read_text(encoding="utf-8"))
                        fiches[r] = (o2, norm(" ".join(textes(o2))))
                    else:
                        ecarts.append(("RENVOI", nd.get("id", "-"), r, "fiche cible absente ou non auditée"))
    for et in d.get("etages", []):
        for nd in et.get("noeuds", []):
            refs = [r for r in ([nd.get("src")] + list(nd.get("dx") or [])) if r]
            refs = [r for r in dict.fromkeys(refs) if r in fiches] or (["Phase_A"] if "Phase_A" in fiches and nd.get("type") in ("depart", "tri", "conduite") else [])
            if not refs:
                continue
            n_noeuds += 1
            corpus = " ".join(fiches[r][1] for r in refs)
            txt = " ".join(textes({k: v for k, v in nd.items() if k not in ("id", "type", "dx", "src", "lignes", "famille")}))
            # 1. urgence
            u_n = URG.get(str(nd.get("urgence", "")).lower())
            for r in refs:
                u_f = URG.get(str(fiches[r][0].get("meta", {}).get("urgence", "")).lower())
                if u_n and u_f and u_n != u_f and r.startswith("DX"):
                    ecarts.append(("URGENCE", nd["id"], r, f"cascade « {nd.get('urgence')} » ≠ fiche « {fiches[r][0]['meta'].get('urgence')} »"))
            # 2. CIM
            for c in set(CIM_RE.findall(re.sub(r"\bF\d{1,2}\s*·", " ", txt))):
                if not any(norm(c) in fiches[r][1] for r in refs):
                    ecarts.append(("CIM", nd["id"], "/".join(refs), f"code {c} absent de la fiche"))
            # 3. chiffres
            for v, u in chiffres(txt):
                n_chiffres += 1
                if not present(norm(v), u, corpus):
                    ecarts.append(("CHIFFRE", nd["id"], "/".join(refs), f"« {v} {u} » absent de la fiche"))
    # 3 bis. algorithme ABEMC (page lue par Vial) : chaque chiffre doit exister dans au moins une fiche du SSP
    algo = arb / f"{code}_algorithme.html"
    n_algo = 0
    if algo.exists():
        brut = algo.read_text(encoding="utf-8")
        tout = " ".join(c for _, c in fiches.values())
        m = re.search(r"const\s+D\s*=\s*(\{.*?\});?\s*\n", brut, re.S)
        donnees = {}
        if m:
            try:
                donnees = json.loads(m.group(1))
            except Exception:
                donnees = {}
        sd = str(donnees.get("ssp", {}).get("source_dossier", ""))
        if "Auditer" in sd or (sd and "audit" not in sd.lower()):
            ecarts.append(("ALGO", "algorithme", "-", f"algorithme bâti sur des fiches NON auditées ({sd.split('/')[-1]}) : à reconstruire depuis les fiches auditées"))
        h = re.sub(r"<script.*?</script>|<style.*?</style>|<button.*?</button>", " ", brut, flags=re.S)
        h = re.sub(r"<[^>]+>", " ", h) + " " + " ".join(textes(donnees))
        for v, u in chiffres(h):
            n_algo += 1
            if not present(norm(v), u, tout):
                ecarts.append(("ALGO", "algorithme", "toutes", f"« {v} {u} » absent des fiches auditées"))
        for c in set(CIM_RE.findall(re.sub(r"\bF\d{1,2}\s*·", " ", h))):
            if norm(c) not in tout:
                ecarts.append(("ALGO", "algorithme", "toutes", f"code {c} absent des fiches"))
    n_chiffres += n_algo
    # 4. sources de la cascade
    src_txt = " ".join(textes(d.get("sources", []))) + " " + " ".join(textes(d.get("ssp", {}).get("sources", [])))
    for s in [x.strip() for x in re.split(r"[;\n]", src_txt) if len(x.strip()) > 8]:
        if not SUISSE.search(s):
            ecarts.append(("SOURCE", "-", "-", f"source non suisse : {s[:90]}"))
    return {"num": d["ssp"].get("num"), "code": code, "titre": d["ssp"].get("titre"), "noeuds_verifies": n_noeuds,
            "chiffres_verifies": n_chiffres, "ecarts": ecarts}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    res = []
    for arb in sorted(list(R.glob("*/*/arbre_decisionnel_*")) + list(R.glob("*/*/*/arbre_decisionnel_*"))):
        m = re.match(r"(\d+)_SSP_", arb.parent.name)
        if not m or (NUMS and int(m.group(1)) not in NUMS):
            continue
        r = un_ssp(arb)
        if r:
            res.append(r)
    lignes = ["# Concordance cascade ↔ fiches auditées (vérité médicale)", "",
              "La fiche auditée fait foi. Chaque écart est à corriger dans la cascade par Orcha_1, sauf erreur de fiche signalée par Orcha_2.", "",
              "| SSP | Code | Nœuds vérifiés | Chiffres vérifiés | Écarts (URGENCE / CIM / CHIFFRE / ALGO / SOURCE) |", "|---|---|---|---|---|"]
    for r in sorted(res, key=lambda x: x["num"]):
        c = {k: sum(1 for e in r["ecarts"] if e[0] == k) for k in ("URGENCE", "CIM", "CHIFFRE", "ALGO", "SOURCE")}
        lignes.append(f"| {r['num']:03d} | {r['code']} | {r['noeuds_verifies']} | {r['chiffres_verifies']} | {c['URGENCE']} / {c['CIM']} / {c['CHIFFRE']} / {c['ALGO']} / {c['SOURCE']} |")
    for r in sorted(res, key=lambda x: x["num"]):
        if r["ecarts"]:
            lignes += ["", f"## SSP_{r['num']:03d} {r['code']} — {r['titre']}", "", "| Type | Nœud | Fiche | Détail |", "|---|---|---|---|"]
            lignes += [f"| {t} | {n} | {f} | {d} |" for t, n, f, d in r["ecarts"]]
    (OUT / "CONCORDANCE.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    (OUT / "concordance.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    tot = sum(len(r["ecarts"]) for r in res)
    print(f"{len(res)} SSP audités avec cascade · {sum(r['noeuds_verifies'] for r in res)} nœuds · {tot} écarts -> {OUT / 'CONCORDANCE.md'}")


if __name__ == "__main__":
    main()
