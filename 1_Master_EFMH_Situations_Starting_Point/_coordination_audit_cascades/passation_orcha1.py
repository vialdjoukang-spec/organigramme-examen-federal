#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Passation Orcha_2 → Orcha_1 (0 token, lecture seule des fiches) : pour chaque SSP entièrement audité
SANS cascade, écrit un squelette pré-rempli au format `obsidian-arrow-cascade/1` (celui de Cowork)
et une fiche de passation Markdown, tirés UNIQUEMENT des fiches auditées (la fiche fait foi).

Orcha_1 rédige ensuite court / si / geste / mécanisme sous sa porte des skills, puis passe
concordance_cascade_fiches.py (0 écart exigé) avant publication.

  python passation_orcha1.py <racine_master>
Sortie : _coordination_audit_cascades/passation/SSP_NNN_<CODE>.squelette.json + .md + INDEX.md
"""
import json, re, sys
from pathlib import Path

R = Path(sys.argv[1])
OUT = R / "_coordination_audit_cascades" / "passation"
OUT.mkdir(parents=True, exist_ok=True)
URG = {"immediate": "immédiat", "immédiat": "immédiat", "urgent": "urgent", "semi-urgent": "semi-urgent",
       "semi_urgent": "semi-urgent", "chronique": "chronique"}
RANG = {"immédiat": 0, "urgent": 1, "semi-urgent": 2, "chronique": 3}


def k_dx(p):
    m = re.match(r"DX\.(\d+)", p.stem)
    return int(m.group(1)) if m else 0


def section(o, *mots):
    for s in o.get("sections", []):
        if any(m in str(s.get("titre", "")).lower() for m in mots):
            return s
    return None


def tableau(o, mot):
    for t in o.get("tableaux_cliniques", []):
        if mot in str(t.get("titre", "")).lower():
            return t
    return None


def court(txt, n=260):
    txt = re.sub(r"\s+", " ", str(txt)).strip()
    return txt if len(txt) <= n else txt[:n].rsplit(" ", 1)[0] + " …"


def faits(o):
    f = {"cim": o.get("meta", {}).get("cim", ""), "urgence_fiche": o.get("meta", {}).get("urgence", "")}
    s = section(o, "drapeau", "alarme", "signes de gravité")
    if s:
        f["drapeaux_rouges"] = [court(x, 220) for x in s.get("points_cles", [])][:4]
    s = next((x for x in o.get("sections", []) if any(m in str(x.get("titre", "")).lower() for m in ("diagnostic positif", "critères diagnostiques", "critères de diagnostic", "diagnostic"))
              and not any(m in str(x.get("titre", "")).lower() for m in ("différentiel", "drapeau", "alarme", "gravité"))), None)
    if s:
        f["diagnostic"] = [court(x, 220) for x in s.get("points_cles", [])][:3]
    s = (section(o, "prise en charge aigu", "prise en charge urgente", "conduite", "traitement aigu", "prise en charge initiale")
         or next((x for x in o.get("sections", []) if ("aigu" in str(x.get("titre", "")).lower() or "urgence" in str(x.get("titre", "")).lower())
                  and not any(m in str(x.get("titre", "")).lower() for m in ("différentiel", "diagnostic", "drapeau", "alarme"))), None)
         or next((x for x in o.get("sections", []) if str(x.get("point", "")).strip().startswith("10")), None))
    if s:
        f["conduite_aigue"] = [court(x, 220) for x in s.get("points_cles", [])][:4]
    t = tableau(o, "protocole")
    if t:
        f["protocole_lignes"] = [court(" | ".join(map(str, l)), 300) for l in t.get("lignes", [])][:4]
    f["pkpd"] = [court(f"{p.get('molecule') or p.get('titre')} — {p.get('posologie_suisse', '')}", 200) for p in o.get("fiches_pkpd", [])][:5]
    srcs = [s if isinstance(s, dict) else {"titre": str(s)} for s in o.get("sources_suisses", [])]
    f["sources_suisses"] = [court(f"{s.get('organisation', '')} : {s.get('titre', '')}", 160) for s in srcs
                            if str(s.get("palier", "")).strip()[:1] in ("1", "2", "3") or re.search(r"suisse|swiss|OFSP|Compendium|AIPS|SSI|SSMI|SG|SS[A-Z]", str(s), re.I)][:4]
    return f


def un(ssp_dir, fd):
    m = re.match(r"(\d+)_SSP_([^_]+)", ssp_dir.name)
    num, code = int(m.group(1)), m.group(2)
    fiches = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in fd.glob("*.json")}
    pa = fiches.get("Phase_A", {})
    titre = re.sub(r"\s*[—-]\s*Vue d.ensemble.*$", "", pa.get("meta", {}).get("titre", "")) or ssp_dir.name
    circuit = pa.get("meta", {}).get("circuit", "")
    dx = sorted([p for p in fd.glob("DX.*.json")], key=k_dx)
    noeuds_r, noeuds_p = [], []
    for p in dx:
        o = fiches[p.stem]; mt = o.get("meta", {})
        u = URG.get(str(mt.get("urgence", "")).lower(), str(mt.get("urgence", "")))
        nd = {"id": f"dx{k_dx(p)}", "type": "rouge" if u in ("immédiat", "urgent") else "profil",
              "label": mt.get("titre", p.stem), "dx": [p.stem], "urgence": u, "famille": "À RÉDIGER (Orcha_1)",
              "court": "À RÉDIGER", "si": "À RÉDIGER", "geste": "À RÉDIGER",
              "mecanisme": {"declencheur": "À RÉDIGER", "cascade": "À RÉDIGER", "consequence_cible": "À RÉDIGER"},
              "src": p.stem, "faits_fiche_auditee": faits(o)}
        (noeuds_r if nd["type"] == "rouge" else noeuds_p).append(nd)
    noeuds_r.sort(key=lambda n: RANG.get(n["urgence"], 9))
    rel = str(fd.relative_to(R.parent)).replace("\\", "/")
    sq = {"schema": "obsidian-arrow-cascade/1",
          "ssp": {"num": num, "code": code, "titre": titre, "circuit": circuit, "source_dossier": rel,
                  "regle_or": "À RÉDIGER (Orcha_1) à partir de Phase_A", "passation": "Orcha_2 → Orcha_1, faits tirés des fiches auditées (la fiche fait foi)"},
          "etages": [
              {"n": 0, "titre": "Point de départ", "question": f"Le patient consulte pour : {titre}.",
               "noeuds": [{"id": "dep", "type": "depart", "label": f"{code} · {titre}", "src": "Phase_A",
                           "faits_fiche_auditee": faits(pa) if pa else {}}]},
              {"n": 1, "titre": "Premier geste", "question": "Une urgence vitale est-elle présente ?",
               "noeuds": [{"id": "tri", "type": "tri", "label": "À RÉDIGER", "src": "Phase_A"}]},
              {"n": 2, "titre": "Drapeaux rouges (du plus grave au moins grave)", "noeuds": noeuds_r},
              {"n": 3, "titre": "Profils", "noeuds": noeuds_p}],
          "liens": []}
    base = OUT / f"SSP_{num:03d}_{code}"
    Path(f"{base}.squelette.json").write_text(json.dumps(sq, ensure_ascii=False, indent=1), encoding="utf-8")
    L = [f"# Passation SSP_{num:03d} {code} — {titre}", "",
         f"- Fiches auditées (VERT SHA-256) : `{rel}`",
         f"- Circuit : {circuit} · {len(dx)} DX · {len(noeuds_r)} drapeaux rouges (immédiat/urgent) · {len(noeuds_p)} profils",
         "- La fiche fait foi : reprendre chiffres, urgences et conduites mot pour mot ; sources suisses seulement ; `concordance_cascade_fiches.py` à 0 écart avant publication.", "",
         "| DX | Entité | CIM | Urgence | Type proposé |", "|---|---|---|---|---|"]
    for nd in noeuds_r + noeuds_p:
        L.append(f"| {nd['src']} | {nd['label']} | {nd['faits_fiche_auditee'].get('cim', '')} | {nd['urgence']} | {nd['type']} |")
    for nd in noeuds_r:
        f = nd["faits_fiche_auditee"]
        L += ["", f"## {nd['src']} — {nd['label']} ({nd['urgence']})"]
        for k in ("drapeaux_rouges", "conduite_aigue", "protocole_lignes"):
            for x in f.get(k, []):
                L.append(f"- {k.replace('_', ' ')} : {x}")
    Path(f"{base}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return num, code, titre, len(dx), len(noeuds_r)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    faits_ssp = []
    for ssp_dir in sorted(list(R.glob("*/*_SSP_*")) + list(R.glob("*/*/*_SSP_*")), key=lambda p: int(re.match(r"(\d+)", p.name).group(1)) if re.match(r"(\d+)", p.name) else 0):
        if not ssp_dir.is_dir() or not re.match(r"\d+_SSP_", ssp_dir.name):
            continue
        if any(ssp_dir.glob("arbre_decisionnel_*")):
            continue
        fa = [x for x in ssp_dir.glob("json_*") if "audit" in x.name.lower() and "Auditer" not in x.name]
        reste = [x for x in ssp_dir.glob("json_*Auditer") if any(x.glob("*.json"))]
        if not fa or reste:
            continue  # SSP pas entièrement audité : pas de passation
        faits_ssp.append(un(ssp_dir, fa[0]))
    L = ["# Passation Orcha_2 → Orcha_1 : SSP audités sans cascade", "",
         "Chaque SSP a un squelette pré-rempli au format `obsidian-arrow-cascade/1` (`*.squelette.json`) et une fiche lisible (`*.md`).",
         "Champs « À RÉDIGER » : à écrire par Orcha_1 sous sa porte des skills ; `faits_fiche_auditee` : vérité à reprendre telle quelle.", "",
         "| SSP | Code | Titre | DX | Drapeaux rouges |", "|---|---|---|---|---|"]
    L += [f"| {n:03d} | {c} | {t} | {d} | {r} |" for n, c, t, d, r in faits_ssp]
    (OUT / "INDEX.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(faits_ssp)} SSP en passation -> {OUT}")


if __name__ == "__main__":
    main()
