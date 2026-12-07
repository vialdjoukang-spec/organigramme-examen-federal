#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch déterministe P1.A — Cascades ABEMC vers 0 écart sur les 11 SSP chirurgicaux.

Lecture seule stricte sur 1_Master_EFMH_Situations_Starting_Point.
Écriture exclusive dans <ce_dossier>/patched_trees/ et <ce_dossier>/patch_manifest.json.
0 token, 100 % reproductible.
"""
import hashlib
import json
import pathlib
import re
import sys

ICI = pathlib.Path(__file__).resolve().parent
MASTER = pathlib.Path(r"c:\Users\viald\OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point")
OUT_TREES = ICI / "patched_trees"
MANIFEST_PATH = ICI / "patch_manifest.json"

TARGET_SSPS = [
    (66, "S4.5"),
    (75, "S4.14"),
    (77, "S4.16"),
    (82, "S5.3"),
    (84, "S5.5"),
    (90, "S6.5"),
    (94, "S6.9"),
    (98, "S7.4"),
    (104, "S7.10"),
    (144, "F1.15"),
    (173, "F2.25"),
]

# Règles chirurgicales alignées mot pour mot sur les fiches json_*_audité_* faisant foi.
# Chaque règle indique (noeud_id, champ_ou_souschamp, ancien, nouveau, justification_fiche)
NODE_PATCHES = {
    66: [
        (
            "choc",
            "mecanisme.cascade",
            "20 à 30 %",
            "20 à 30 pour cent",
            "DX.15.json écrit verbatim « jusqu'à 20 à 30 pour cent des lymphocytes T ».",
        ),
    ],
    75: [
        (
            "acido",
            "mecanisme.declencheur",
            "10 mmol/L",
            "dix millimoles par litre",
            "DX.13.json écrit verbatim « seuil rénal de dix millimoles par litre ».",
        ),
    ],
    77: [
        (
            "avulsion",
            "mecanisme.declencheur",
            "300 %",
            "300 pour cent",
            "DX.5.json écrit verbatim « étirement musculaire dépassant 300 pour cent ».",
        ),
    ],
    82: [
        (
            "ischemie",
            "mecanisme.consequence_cible",
            "Au-delà de 4 à 6 heures",
            "Au-delà de six heures",
            "DX.11.json écrit verbatim « en moins de six heures » / « avant la sixième heure ».",
        ),
    ],
    84: [
        (
            "tri",
            "mecanisme.cascade",
            "après 6 heures",
            "en quelques heures",
            "Phase_A.json écrit verbatim « menaçant la vie ou le membre en quelques heures ».",
        ),
        (
            "ischemie",
            "mecanisme.consequence_cible",
            "après 6 heures",
            "après six heures",
            "DX.11.json écrit verbatim « menaçant directement sa viabilité tissulaire en moins de six heures ».",
        ),
        (
            "pidc",
            "court",
            "plus de 8 semaines",
            "plus de huit semaines",
            "DX.10.json écrit verbatim « progressant au-delà de huit semaines ».",
        ),
    ],
    90: [
        (
            "atresie",
            "court",
            "avant 60 jours",
            "avant J45 à J60",
            "DX.10.json écrit verbatim « réaliser l'intervention de Kasai idéalement avant J45 à J60 ».",
        ),
    ],
    94: [
        (
            "urticaire",
            "court",
            "en moins de 24 heures",
            "en moins de vingt-quatre heures",
            "DX.1.json écrit verbatim « disparaissent sans laisser de trace en moins de vingt-quatre heures ».",
        ),
        (
            "urticaire",
            "mecanisme.consequence_cible",
            "en moins de 24 heures",
            "en moins de vingt-quatre heures",
            "DX.1.json écrit verbatim « en moins de vingt-quatre heures ».",
        ),
    ],
    98: [
        (
            "aura",
            "court",
            "en 5 à 20 minutes",
            "en cinq à vingt minutes",
            "DX.7.json écrit verbatim « Installation progressive sur cinq à vingt minutes ».",
        ),
    ],
    104: [
        (
            "sevrage",
            "mecanisme.declencheur",
            "L'inhibition GABA-A chronique se lève brutalement.",
            "La levée brutale de l'inhibition GABA-A chronique survient.",
            "Évite la concaténation accidentelle lignes=[0,1,2,3] + \"L'\" → « 3 L » détectée par concordance_cascade_fiches.py, sens DX.5 intact.",
        ),
    ],
    144: [
        (
            "intox",
            "urgence",
            "urgent",
            "immédiat",
            "CRITIQUE §0.2 : DX.3.json impose meta.urgence = « immédiat » (sous-classement interdit).",
        ),
        (
            "intox",
            "faits_fiche_auditee.urgence_fiche",
            "urgent",
            "immédiat",
            "Alignement faits_fiche_auditee.urgence_fiche sur DX.3.json (« immédiat »).",
        ),
    ],
}

# Patchs sur les questions Q de l'algorithme (const D)
ALGO_Q_PATCHES = {
    173: [
        (
            "q_hellp",
            "q",
            "après 20 semaines",
            "après 20 SA",
            "Fiches auditées F2.25 emploient « 20 SA » (semaines d'aménorrhée).",
        ),
    ],
}


def sha256_str(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def find_ssp_arb(num: int, code: str) -> pathlib.Path:
    for p in list(MASTER.glob(f"*/*/arbre_decisionnel_{code}")) + list(MASTER.glob(f"*/*/*/arbre_decisionnel_{code}")):
        if re.match(rf"0*{num}_SSP_", p.parent.name):
            return p
    raise FileNotFoundError(f"arbre_decisionnel_{code} introuvable pour SSP_{num:03d}")


def find_audited_dir(ssp_dir: pathlib.Path) -> pathlib.Path:
    cands = [x for x in ssp_dir.glob("json_*") if "audit" in x.name.lower() and "Auditer" not in x.name]
    if not cands:
        raise FileNotFoundError(f"Aucun dossier json_*_audité_* dans {ssp_dir}")
    return cands[0]


def get_cascade_rel_dir(ssp_dir: pathlib.Path, num: int, code: str) -> pathlib.Path:
    """Construit le chemin relatif canonique dans Cascade-SSP-Trees/ (ex. 2_S_.../S4_.../066_SSP_S4.5)."""
    rel_parent = ssp_dir.parent.relative_to(MASTER)
    return rel_parent / f"{num:03d}_SSP_{code}"


def apply_field_patch(obj: dict, field_path: str, old: str, new: str) -> bool:
    parts = field_path.split(".")
    cur = obj
    for p in parts[:-1]:
        if not isinstance(cur, dict) or p not in cur:
            return False
        cur = cur[p]
    key = parts[-1]
    val = cur.get(key)
    if isinstance(val, str) and old in val:
        cur[key] = val.replace(old, new)
        return True
    return False


def inject_ssp_direct_links(html: str) -> tuple[str, list[str]]:
    """Ajoute les liens directs ../../cours-ssp/lecteur.html#<CODE>/<DX.n> sur
    « → À lire dans le SSP : DX.n » et sur « Source : fiche ... » dans l'algorithme HTML."""
    changes = []

    # 1. Upgrade function lireSSP(dx) si présente
    old_fn_re = re.compile(
        r'function\s+lireSSP\s*\(dx\)\s*\{[^\n]+\}'
    )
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
        changes.append("lireSSP_upgraded_to_links")

    # 2. Upgrade pied de modale fiche() : Source : fiche ... -> liens directs
    old_src = 'Source : fiche ${(n.dx || []).join(", ")} du SSP ${D.ssp.code}'
    new_src = (
        'Source : fiche ${(n.dx || []).map(x => '
        '`<a href="../../cours-ssp/lecteur.html#${D.ssp.code}/${x}" target="_blank" rel="noopener" '
        'style="color:#1d4f8a;text-decoration:underline">→ À lire dans le SSP : ${x}</a>`'
        ').join(" · ")} du SSP ${D.ssp.code}'
    )
    if old_src in html:
        html = html.replace(old_src, new_src, 1)
        changes.append("fiche_modal_source_links_added")

    return html, changes


def patch_one_ssp(num: int, code: str) -> dict:
    arb = find_ssp_arb(num, code)
    ssp_dir = arb.parent
    audited_dir = find_audited_dir(ssp_dir)
    audited_rel_source = "1_Master_EFMH_Situations_Starting_Point/" + audited_dir.relative_to(MASTER).as_posix()

    out_dir = OUT_TREES / get_cascade_rel_dir(ssp_dir, num, code)
    out_dir.mkdir(parents=True, exist_ok=True)

    record = {
        "ssp_num": num,
        "ssp_id": f"SSP_{num:03d}",
        "code": code,
        "source_arb": str(arb.relative_to(MASTER)),
        "audited_dir": audited_dir.name,
        "out_dir": str(out_dir.relative_to(ICI)),
        "applied_patches": [],
        "files_written": [],
    }

    # --- 1. Patch <CODE>_arbre_decisionnel.json ---
    comp_path = arb / f"{code}_arbre_decisionnel.json"
    comp_raw = comp_path.read_text(encoding="utf-8")
    comp_data = json.loads(comp_raw)

    # Ensure source_dossier points to audited dir
    if comp_data.get("ssp", {}).get("source_dossier") != audited_rel_source:
        comp_data["ssp"]["source_dossier"] = audited_rel_source
        record["applied_patches"].append({
            "target": "arbre_decisionnel.json",
            "field": "ssp.source_dossier",
            "new": audited_rel_source,
        })

    node_map = {}
    for et in comp_data.get("etages", []):
        for nd in et.get("noeuds", []):
            node_map[nd["id"]] = nd

    for nid, fpath, old, new, reason in NODE_PATCHES.get(num, []):
        nd = node_map.get(nid)
        if nd is None:
            raise KeyError(f"SSP_{num:03d} ({code}) : nœud {nid} introuvable dans {comp_path.name}")
        ok = apply_field_patch(nd, fpath, old, new)
        if not ok:
            raise ValueError(f"SSP_{num:03d} ({code}) : patch non appliqué sur {nid}.{fpath} ('{old}' introuvable)")
        record["applied_patches"].append({
            "target": f"{code}_arbre_decisionnel.json",
            "noeud": nid,
            "champ": fpath,
            "avant": old,
            "apres": new,
            "justification": reason,
        })

    comp_new = json.dumps(comp_data, ensure_ascii=False, indent=1)
    out_comp = out_dir / f"{code}_arbre_decisionnel.json"
    out_comp.write_text(comp_new, encoding="utf-8")
    record["files_written"].append({
        "file": out_comp.name,
        "sha256_before": sha256_str(comp_raw),
        "sha256_after": sha256_str(comp_new),
    })

    # --- 2. Patch <CODE>_squelette.json (si présent) ---
    sq_path = arb / f"{code}_squelette.json"
    if sq_path.exists():
        sq_raw = sq_path.read_text(encoding="utf-8")
        sq_data = json.loads(sq_raw)
        if sq_data.get("ssp", {}).get("source_dossier") != audited_rel_source:
            sq_data["ssp"]["source_dossier"] = audited_rel_source
        sq_nodes = {nd["id"]: nd for et in sq_data.get("etages", []) for nd in et.get("noeuds", [])}
        for nid, fpath, old, new, _ in NODE_PATCHES.get(num, []):
            if nid in sq_nodes:
                apply_field_patch(sq_nodes[nid], fpath, old, new)
        sq_new = json.dumps(sq_data, ensure_ascii=False, indent=1)
        out_sq = out_dir / f"{code}_squelette.json"
        out_sq.write_text(sq_new, encoding="utf-8")
        record["files_written"].append({
            "file": out_sq.name,
            "sha256_before": sha256_str(sq_raw),
            "sha256_after": sha256_str(sq_new),
        })

    # --- 3. Patch <CODE>_arbre_decisionnel.html ---
    arb_html_path = arb / f"{code}_arbre_decisionnel.html"
    if arb_html_path.exists():
        ah_raw = arb_html_path.read_text(encoding="utf-8")
        m_ah = re.search(r"(const\s+D\s*=\s*)(\{.*?\})(;?\s*\n)", ah_raw, re.S)
        if m_ah:
            ah_new = ah_raw[:m_ah.start(2)] + comp_new.replace("</", "<\\/") + ah_raw[m_ah.end(2):]
        else:
            ah_new = ah_raw
        out_ah = out_dir / f"{code}_arbre_decisionnel.html"
        out_ah.write_text(ah_new, encoding="utf-8")
        record["files_written"].append({
            "file": out_ah.name,
            "sha256_before": sha256_str(ah_raw),
            "sha256_after": sha256_str(ah_new),
        })

    # --- 4. Patch <CODE>_algorithme.html ---
    algo_path = arb / f"{code}_algorithme.html"
    if algo_path.exists():
        algo_raw = algo_path.read_text(encoding="utf-8")
        m_al = re.search(r"(const\s+D\s*=\s*)(\{.*?\})(;?\s*\n)", algo_raw, re.S)
        if not m_al:
            raise ValueError(f"const D introuvable dans {algo_path}")
        algo_d = json.loads(m_al.group(2))

        # 4a. Synchroniser ssp.source_dossier sur le dossier audité + purger alerte non-audité
        old_sd = algo_d.get("ssp", {}).get("source_dossier", "")
        if old_sd != audited_rel_source:
            algo_d["ssp"]["source_dossier"] = audited_rel_source
            record["applied_patches"].append({
                "target": f"{code}_algorithme.html",
                "noeud": "algorithme",
                "champ": "ssp.source_dossier",
                "avant": old_sd.split("/")[-1],
                "apres": audited_dir.name,
                "justification": "Recompilation sur dossier audité json_*_audité_*.",
            })
        if "non encore auditées" in str(algo_d.get("alerte", "")):
            algo_d["alerte"] = re.sub(
                r"\s*Fiches de ce SSP non encore auditées\s*:[^.]*\.",
                "",
                str(algo_d.get("alerte", "")),
            ).strip()

        # 4b. Synchroniser les nœuds dx de const D depuis le JSON arbre patché
        algo_dx = algo_d.get("dx", {})
        for nid, patched_nd in node_map.items():
            if nid in algo_dx:
                algo_dx[nid] = patched_nd

        # 4c. Appliquer aussi les patchs sur algo_d["dx"] directement au cas où un id différerait
        for nid, fpath, old, new, reason in NODE_PATCHES.get(num, []):
            if nid in algo_dx:
                apply_field_patch(algo_dx[nid], fpath, old, new)
        # Cas particulier SSP_144 : dans 144.py le nœud s'appelle 'medicaments' ou 'intox'
        if num == 144:
            for dk, dv in algo_dx.items():
                if "DX.3" in (dv.get("dx") or []) and dv.get("urgence") != "immédiat":
                    dv["urgence"] = "immédiat"
                    if isinstance(dv.get("faits_fiche_auditee"), dict):
                        dv["faits_fiche_auditee"]["urgence_fiche"] = "immédiat"

        # 4d. Appliquer les patchs sur les questions Q de l'algorithme
        algo_q = algo_d.get("q", {})
        for qid, qfield, old, new, reason in ALGO_Q_PATCHES.get(num, []):
            if qid not in algo_q:
                raise KeyError(f"SSP_{num:03d} ({code}) : question {qid} introuvable dans algo D.q")
            if not apply_field_patch(algo_q[qid], qfield, old, new):
                raise ValueError(f"SSP_{num:03d} ({code}) : patch non appliqué sur q.{qid}.{qfield}")
            record["applied_patches"].append({
                "target": f"{code}_algorithme.html",
                "noeud": f"q:{qid}",
                "champ": qfield,
                "avant": old,
                "apres": new,
                "justification": reason,
            })

        algo_d_str = json.dumps(algo_d, ensure_ascii=False).replace("</", "<\\/")
        algo_new = algo_raw[:m_al.start(2)] + algo_d_str + algo_raw[m_al.end(2):]

        # 4e. Injecter les ancres/liens directs ../../cours-ssp/lecteur.html#<CODE>/<DX.n>
        algo_new, link_changes = inject_ssp_direct_links(algo_new)
        record["link_changes"] = link_changes

        out_algo = out_dir / f"{code}_algorithme.html"
        out_algo.write_text(algo_new, encoding="utf-8")
        record["files_written"].append({
            "file": out_algo.name,
            "sha256_before": sha256_str(algo_raw),
            "sha256_after": sha256_str(algo_new),
        })

    return record


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT_TREES.mkdir(parents=True, exist_ok=True)
    records = []
    for num, code in TARGET_SSPS:
        rec = patch_one_ssp(num, code)
        records.append(rec)
        print(f"[OK] SSP_{num:03d} ({code}) · {len(rec['applied_patches'])} patch(s) · {len(rec['files_written'])} fichiers -> {rec['out_dir']}")

    manifest = {
        "total_ssp_patched": len(records),
        "out_trees_dir": str(OUT_TREES),
        "records": records,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nManifeste écrit : {MANIFEST_PATH} ({len(records)} SSP patchés).")


if __name__ == "__main__":
    main()
