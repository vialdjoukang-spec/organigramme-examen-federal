#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch déterministe P1.A — Recompilation des algorithmes ABEMC bâtis sur json_*_à_Auditer
dès qu'un SSP dispose de fiches auditées json_*_audité_* dans le Master.

Ajoute également les liens directs ../../cours-ssp/lecteur.html#<CODE>/<DX.n> sur
« → À lire dans le SSP : DX.n » et sur le pied de modale « Source : fiche ... ».

Sécurité :
  - Lecture seule stricte sur 1_Master_EFMH_Situations_Starting_Point.
  - Mode --dry-run par défaut (aucune écriture tant que --out-dir n'est pas fourni).

Usage :
  python recompiler_algos_audites.py --dry-run
  python recompiler_algos_audites.py --out-dir <dossier_cible_Cascade-SSP-Trees> [--ssp 39 64 ...]
"""
import argparse
import hashlib
import json
import pathlib
import re
import sys

MASTER = pathlib.Path(r"c:\Users\viald\OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point")


def inject_ssp_direct_links(html: str) -> str:
    old_fn_re = re.compile(r"function\s+lireSSP\s*\(dx\)\s*\{[^\n]+\}")
    new_fn = (
        'function lireSSP(dx) { return (dx || []).filter(x => /DX\\.\\d+/.test(x)).map(x => { '
        'const m = x.match(/^SSP_(\\d+)\\/(DX\\.\\d+)/); '
        'const href = m ? `../../cours-ssp/lecteur.html#SSP_${m[1]}/${m[2]}` : `../../cours-ssp/lecteur.html#${D.ssp.code}/${x}`; '
        'const lbl = m ? `→ À lire dans le SSP ${m[1]} : ${m[2]}` : `→ À lire dans le SSP : ${x}`; '
        'return `<a href="${href}" target="_blank" rel="noopener" onclick="event.stopPropagation()" style="color:#1d4f8a;text-decoration:underline">${lbl}</a>`; '
        '}).join(" · "); }'
    )
    if old_fn_re.search(html):
        html = old_fn_re.sub(lambda _: new_fn, html, count=1)

    old_src = 'Source : fiche ${(n.dx || []).join(", ")} du SSP ${D.ssp.code}'
    new_src = (
        'Source : fiche ${(n.dx || []).map(x => '
        '`<a href="../../cours-ssp/lecteur.html#${D.ssp.code}/${x}" target="_blank" rel="noopener" '
        'style="color:#1d4f8a;text-decoration:underline">→ À lire dans le SSP : ${x}</a>`'
        ').join(" · ")} du SSP ${D.ssp.code}'
    )
    if old_src in html:
        html = html.replace(old_src, new_src, 1)
    return html


def scan_eligible(only_nums: set[int] | None = None) -> list[dict]:
    items = []
    arbs = sorted(list(MASTER.glob("*/*/arbre_decisionnel_*")) + list(MASTER.glob("*/*/*/arbre_decisionnel_*")))
    for arb in arbs:
        m = re.match(r"(\d+)_SSP_", arb.parent.name)
        if not m:
            continue
        num = int(m.group(1))
        if only_nums and num not in only_nums:
            continue
        code = arb.name.replace("arbre_decisionnel_", "")
        ssp_dir = arb.parent
        audited = [x for x in ssp_dir.glob("json_*") if "audit" in x.name.lower() and "Auditer" not in x.name]
        if not audited:
            continue
        comp = arb / f"{code}_arbre_decisionnel.json"
        algo = arb / f"{code}_algorithme.html"
        if not comp.exists() or not algo.exists():
            continue

        algo_raw = algo.read_text(encoding="utf-8")
        md = re.search(r"const\s+D\s*=\s*(\{.*?\});?\s*\n", algo_raw, re.S)
        if not md:
            continue
        try:
            ad = json.loads(md.group(1))
        except Exception:
            continue
        sd = str(ad.get("ssp", {}).get("source_dossier", ""))
        needs_rebuild = ("Auditer" in sd) or (bool(sd) and "audit" not in sd.lower())
        needs_links = "../../cours-ssp/lecteur.html#" not in algo_raw
        if needs_rebuild or needs_links:
            items.append({
                "num": num,
                "code": code,
                "arb": arb,
                "ssp_dir": ssp_dir,
                "audited_dir": audited[0],
                "old_source_dossier": sd,
                "needs_rebuild": needs_rebuild,
                "needs_links": needs_links,
            })
    return items


def recompile_one(item: dict, out_root: pathlib.Path) -> dict:
    num, code = item["num"], item["code"]
    arb, ssp_dir, audited_dir = item["arb"], item["ssp_dir"], item["audited_dir"]
    audited_rel = "1_Master_EFMH_Situations_Starting_Point/" + audited_dir.relative_to(MASTER).as_posix()

    rel_parent = ssp_dir.parent.relative_to(MASTER)
    out_dir = out_root / rel_parent / f"{num:03d}_SSP_{code}"
    out_dir.mkdir(parents=True, exist_ok=True)

    comp_data = json.loads((arb / f"{code}_arbre_decisionnel.json").read_text(encoding="utf-8"))
    comp_data.setdefault("ssp", {})["source_dossier"] = audited_rel
    node_map = {nd["id"]: nd for et in comp_data.get("etages", []) for nd in et.get("noeuds", [])}

    algo_raw = (arb / f"{code}_algorithme.html").read_text(encoding="utf-8")
    md = re.search(r"(const\s+D\s*=\s*)(\{.*?\})(;?\s*\n)", algo_raw, re.S)
    ad = json.loads(md.group(2))
    ad.setdefault("ssp", {})["source_dossier"] = audited_rel
    if "non encore auditées" in str(ad.get("alerte", "")):
        ad["alerte"] = re.sub(
            r"\s*Fiches de ce SSP non encore auditées\s*:[^.]*\.",
            "",
            str(ad.get("alerte", "")),
        ).strip()
    for nid, nd in node_map.items():
        if nid in ad.get("dx", {}):
            ad["dx"][nid] = nd

    ad_str = json.dumps(ad, ensure_ascii=False).replace("</", "<\\/")
    algo_new = algo_raw[:md.start(2)] + ad_str + algo_raw[md.end(2):]
    algo_new = inject_ssp_direct_links(algo_new)

    out_algo = out_dir / f"{code}_algorithme.html"
    out_algo.write_text(algo_new, encoding="utf-8")
    out_comp = out_dir / f"{code}_arbre_decisionnel.json"
    out_comp.write_text(json.dumps(comp_data, ensure_ascii=False, indent=1), encoding="utf-8")

    return {
        "ssp_num": num,
        "code": code,
        "out_dir": str(out_dir),
        "sha256_algo": hashlib.sha256(algo_new.encode("utf-8")).hexdigest()[:16],
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Recompilation déterministe des algorithmes ABEMC sur fiches auditées.")
    ap.add_argument("--dry-run", action="store_true", help="Liste les SSP éligibles sans rien écrire.")
    ap.add_argument("--out-dir", type=str, default="", help="Dossier cible de sortie (ex. Cascade-SSP-Trees).")
    ap.add_argument("--ssp", type=int, nargs="*", default=[], help="Filtrer sur certains numéros de SSP.")
    args = ap.parse_args()

    only_nums = set(args.ssp) if args.ssp else None
    items = scan_eligible(only_nums)
    nb_rebuild = sum(1 for x in items if x["needs_rebuild"])
    nb_links = sum(1 for x in items if x["needs_links"])
    print(f"Éligibles : {len(items)} SSP ({nb_rebuild} à recompiler depuis json_*_audité_*, {nb_links} sans liens directs lecteur.html).")

    if args.dry_run or not args.out_dir:
        for it in items:
            flags = []
            if it["needs_rebuild"]:
                flags.append(f"REBUILD({it['old_source_dossier'].split('/')[-1]} -> {it['audited_dir'].name})")
            if it["needs_links"]:
                flags.append("ADD_LINKS")
            print(f"  SSP_{it['num']:03d} ({it['code']}) : {' + '.join(flags)}")
        if not args.out_dir and not args.dry_run:
            print("\n[INFO] Aucun --out-dir fourni : aucune écriture effectuée (sécurité par défaut).")
        return

    out_root = pathlib.Path(args.out_dir).resolve()
    if MASTER.resolve() in out_root.parents or out_root == MASTER.resolve():
        sys.exit("REFUSÉ : interdit d'écrire dans 1_Master_EFMH_Situations_Starting_Point.")

    done = [recompile_one(it, out_root) for it in items]
    print(f"\n[OK] {len(done)} SSP recompilés vers {out_root}.")


if __name__ == "__main__":
    main()
