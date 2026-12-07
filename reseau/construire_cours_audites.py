#!/usr/bin/env python3
"""Publie les cours SSP audités (fiches JSON de 1_Master…/<SSP>/json_*audité*/) en lecture rapide.

Usage : construire_cours_audites.py <dossier_Master> <sortie> [ponts.json]
Produit :
  - <sortie>/data/<code>/{Phase_A,DX.n}.json (fiches auditées)
  - <sortie>/manifeste.json (rétro-compatible, 0 code null, avec sha SHA-256 par fiche)
  - <sortie>/CATALOG_248.json (248 SSP complets avec statuts VERT / ORANGE / ROUGE par SSP et par DD,
    barre grêle évolutive, liens cascades et empreinte Merkle SHA-256)
  - copie reseau/cours/{index,lecteur,individuel}.html
  - génère ../reseau/hashes.json (empreintes SHA-256 pour VialOptimo IndexedDB cache)
  - met à jour les compteurs réels dans ../reseau/registre.json (copie publiée)
Lecture seule des fiches (zone d'Orcha_2).
"""
from __future__ import annotations

import csv
import glob
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys
import time

master, sortie = sys.argv[1], sys.argv[2]
ici = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(sortie, "data"), exist_ok=True)

RE_SSP_DIR = re.compile(r"^(\d+)_SSP_([GSFO]\d+(?:\.\d+)?)(?:_.*)?$", re.IGNORECASE)
RE_DX = re.compile(r"^DX\.(\d+)", re.IGNORECASE)

ponts = {}
ponts_path = sys.argv[3] if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else os.path.join(ici, "ponts.json")
try:
    ponts = json.load(open(ponts_path, encoding="utf-8")).get("ssp", {})
except Exception:
    ponts = {}


def cle(n: str) -> tuple[int, int, str]:
    if n.startswith("Phase_A"):
        return (0, 0, n)
    m = RE_DX.match(n)
    return (1, int(m.group(1)), n) if m else (2, 999, n)


def norm_code(raw: str | None) -> str:
    if not raw:
        return ""
    s = str(raw).strip().upper()
    s = re.sub(r"^SSP[\s_-]*", "", s)
    m = re.match(r"^([GSFO])(\d+)\.(\d+)$", s)
    if m:
        return f"{m.group(1)}{int(m.group(2))}.{int(m.group(3))}"
    m = re.match(r"^G(\d+)$", s)
    if m:
        return f"G{int(m.group(1))}"
    return s if s and s[0] in "GSFO" else ""


def sha12_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:12]


def sha12_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:12]


# Lire le CSV de progression pour connaître le statut initial ROUGE / ORANGE / VERT
csv_status: dict[int, str] = {}
csv_path = os.path.join(master, "_outils_reprise", "audit_efmh_248_ssp_progression.csv")
if os.path.exists(csv_path):
    try:
        with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f, delimiter=";"):
                ns = (row.get("SSP_Num") or row.get("num") or "").strip()
                if not ns.isdigit():
                    continue
                st = (row.get("Priorite") or row.get("Statut_Initial") or row.get("Statut") or "").upper()
                csv_status[int(ns)] = "ROUGE" if "ROUGE" in st else ("VERT" if "VERT" in st else "ORANGE")
    except Exception:
        pass

# Socle CATALOG_248.json du dépôt (généré depuis M local et poussé par shepherd) :
# permet à GitHub Pages (CI) d'afficher les 4 223 DD complets (VERT / ORANGE / ROUGE)
# même si les dossiers locaux json_*_à_Auditer ne sont pas versionnés dans Git.
repo_catalog_by_code: dict[str, dict] = {}
repo_cat_path = os.path.join(
    os.path.dirname(ici), "Plateforme_Lecture_Révision", "03_Cours_SSP_Examen", "CATALOG_248.json"
)
if os.path.exists(repo_cat_path):
    try:
        rc = json.load(open(repo_cat_path, encoding="utf-8"))
        for s in rc.get("ssp", []):
            cc = norm_code(s.get("code"))
            if cc:
                repo_catalog_by_code[cc] = s
                ni = s.get("num_int") or (int(s["num"]) if str(s.get("num", "")).isdigit() else 0)
                if ni and ni not in csv_status and s.get("statut_initial"):
                    csv_status[ni] = s["statut_initial"]
    except Exception:
        pass

# 1. Scanner les dossiers SSP dans master pour obtenir les cours audités ET l'état des DD à auditer
ssps: dict[str, dict] = {}
catalog_by_code: dict[str, dict] = {}

for root, dirs, _files in os.walk(master):
    dirs[:] = [d for d in dirs if not d.startswith("_") and not d.startswith(".")]
    bname = os.path.basename(root)
    m_dir = RE_SSP_DIR.match(bname)
    if not m_dir:
        continue
    num_int = int(m_dir.group(1))
    if not (1 <= num_int <= 248):
        continue
    num_str = str(num_int).zfill(3)
    code_dir = norm_code(m_dir.group(2))
    statut_init = csv_status.get(num_int, "ORANGE")

    # Ne pas descendre dans d'autres dossiers SSP
    dirs[:] = [d for d in dirs if not RE_SSP_DIR.match(d)]

    dd_map: dict[str, dict] = {}
    audited_files_to_copy: dict[str, str] = {}
    nom_ssp = ""
    circuit_ssp = ""
    code_ssp = code_dir

    for r2, _d2, files2 in os.walk(root):
        low_r2 = r2.lower()
        is_to_audit = ("à_auditer" in low_r2) or ("a_auditer" in low_r2)
        is_audited_dir = ("json_" in low_r2 and "audit" in low_r2 and not is_to_audit)
        for fname in files2:
            if not fname.endswith(".json"):
                continue
            if not fname.startswith(("Phase_A", "DX.")):
                continue
            if "arbre_decisionnel" in fname.lower() or fname.upper().startswith("NOTIONS"):
                continue
            clean_id = fname.replace("_audité_Neon1", "").replace("_audité", "").replace(".json", "")
            if not (clean_id == "Phase_A" or RE_DX.match(clean_id)):
                continue
            fp = os.path.join(r2, fname)
            # Privilégier strictement les fichiers audités (VERT) sur les bruts (à_auditer)
            if clean_id in dd_map and dd_map[clean_id]["statut"] == "VERT" and not is_audited_dir:
                continue
            try:
                raw_bytes = open(fp, "rb").read()
                j = json.loads(raw_bytes.decode("utf-8"))
            except Exception:
                continue
            m = j.get("meta", {}) if isinstance(j, dict) else {}
            if not isinstance(m, dict):
                m = {}
            c_meta = norm_code(m.get("code_profiles"))
            if c_meta and not code_ssp:
                code_ssp = c_meta
            if m.get("nom_francais") and (clean_id == "Phase_A" or not nom_ssp):
                nom_ssp = str(m["nom_francais"]).strip()
            if m.get("circuit") and not circuit_ssp:
                circuit_ssp = str(m["circuit"]).strip()

            rel_repo = os.path.relpath(fp, master).replace("\\", "/")
            rel_repo = f"1_Master_EFMH_Situations_Starting_Point/{rel_repo}"
            statut_dd = "VERT" if is_audited_dir else ("ROUGE" if statut_init == "ROUGE" else "ORANGE")
            dd_map[clean_id] = {
                "id": clean_id,
                "titre": str(m.get("titre") or clean_id).strip(),
                "cim": str(m.get("cim") or "").strip(),
                "urgence": str(m.get("urgence") or "").strip(),
                "sections": len(j.get("sections", [])) if isinstance(j, dict) else 0,
                "qcm": len(j.get("vignettes_qcm", [])) if isinstance(j, dict) else 0,
                "statut": statut_dd,
                "sha": sha12_bytes(raw_bytes),
                "rel_repo": rel_repo,
            }
            if is_audited_dir:
                audited_files_to_copy[clean_id] = fp

    if not code_ssp:
        continue

    # Copier les fiches auditées dans <sortie>/data/<code_ssp>/<clean_id>.json
    if audited_files_to_copy:
        cible = os.path.join(sortie, "data", code_ssp)
        os.makedirs(cible, exist_ok=True)
        for cid, src_fp in audited_files_to_copy.items():
            dst_fp = os.path.join(cible, f"{cid}.json")
            shutil.copy2(src_fp, dst_fp)

    p = ponts.get(code_ssp, {})
    if not nom_ssp and p.get("titre"):
        nom_ssp = str(p["titre"]).strip()
    cascades = p.get("liens", {}).get("cascade") or []

    dd_sorted = [dd_map[k] for k in sorted(dd_map.keys(), key=cle)]
    audited_items = [
        {
            "id": x["id"],
            "titre": x["titre"],
            "cim": x["cim"],
            "urgence": x["urgence"],
            "sections": x["sections"],
            "qcm": x["qcm"],
            "sha": x["sha"],
        }
        for x in dd_sorted
        if x["statut"] == "VERT"
    ]

    # Fusionner si un même SSP avait deux dossiers (ex. ancien + _Aud_Neon1)
    prev = catalog_by_code.get(code_ssp)
    if prev:
        merged_dd = {x["id"]: x for x in prev["dd"]}
        for x in dd_sorted:
            if x["id"] not in merged_dd or x["statut"] == "VERT":
                merged_dd[x["id"]] = x
        dd_sorted = [merged_dd[k] for k in sorted(merged_dd.keys(), key=cle)]
        audited_items = [
            {
                "id": x["id"],
                "titre": x["titre"],
                "cim": x["cim"],
                "urgence": x["urgence"],
                "sections": x["sections"],
                "qcm": x["qcm"],
                "sha": x["sha"],
            }
            for x in dd_sorted
            if x["statut"] == "VERT"
        ]
        nom_ssp = nom_ssp or prev["nom"]
        circuit_ssp = circuit_ssp or prev["circuit"]

    nb_total = len(dd_sorted)
    nb_verts = sum(1 for x in dd_sorted if x["statut"] == "VERT")
    nb_rouge = sum(1 for x in dd_sorted if x["statut"] == "ROUGE")
    if nb_total > 0 and nb_verts == nb_total:
        st_actuel = "VERT"
    elif nb_rouge > 0:
        st_actuel = "ROUGE"
    else:
        st_actuel = "ORANGE"

    ssps[code_ssp] = {
        "code": code_ssp,
        "num": num_str,
        "nom": nom_ssp or f"SSP {num_int} ({code_ssp})",
        "circuit": circuit_ssp,
        "dossier": bname,
        "statut_actuel": st_actuel,
        "nb_dd_total": nb_total,
        "nb_dd_verts": nb_verts,
        "fichiers": audited_items,
        "cascade": cascades,
    }
    catalog_by_code[code_ssp] = {
        "num": num_str,
        "num_int": num_int,
        "code": code_ssp,
        "famille": code_ssp[0],
        "nom": nom_ssp or f"SSP {num_int} ({code_ssp})",
        "circuit": circuit_ssp,
        "statut_initial": statut_init,
        "statut_actuel": st_actuel,
        "nb_dd_total": nb_total,
        "nb_dd_verts": nb_verts,
        "cascade": cascades,
        "dd": dd_sorted,
    }

# SSP sans cours audité (ou absents de master) : garantis dans manifeste et CATALOG_248 via ponts.json
for raw_code, p in ponts.items():
    code_c = norm_code(raw_code)
    if not code_c:
        continue
    num_s = str(p.get("num", "")).zfill(3) if str(p.get("num", "")).isdigit() else ""
    num_i = int(num_s) if num_s.isdigit() else 0
    if code_c not in ssps:
        ssps[code_c] = {
            "code": code_c,
            "num": num_s,
            "nom": str(p.get("titre", "")).strip(),
            "statut_actuel": csv_status.get(num_i, "ORANGE"),
            "nb_dd_total": 0,
            "nb_dd_verts": 0,
            "fichiers": [],
            "cascade": p.get("liens", {}).get("cascade") or [],
        }
    if code_c not in catalog_by_code:
        catalog_by_code[code_c] = {
            "num": num_s,
            "num_int": num_i,
            "code": code_c,
            "famille": code_c[0],
            "nom": str(p.get("titre", "")).strip(),
            "circuit": "",
            "statut_initial": csv_status.get(num_i, "ORANGE"),
            "statut_actuel": csv_status.get(num_i, "ORANGE"),
            "nb_dd_total": 0,
            "nb_dd_verts": 0,
            "cascade": p.get("liens", {}).get("cascade") or [],
            "dd": [],
        }

# Fusionner les DD non encore versionnés dans Git (ORANGE / ROUGE) depuis le socle CATALOG_248.json du dépôt
if repo_catalog_by_code:
    for code_c, base_s in repo_catalog_by_code.items():
        if code_c not in catalog_by_code:
            catalog_by_code[code_c] = dict(base_s)
            continue
        cur = catalog_by_code[code_c]
        merged = {d["id"]: d for d in base_s.get("dd", [])}
        for d in cur.get("dd", []):
            if d["id"] not in merged or d.get("statut") == "VERT":
                merged[d["id"]] = d
        dd_all = [merged[k] for k in sorted(merged.keys(), key=cle)]
        cur["dd"] = dd_all
        cur["nb_dd_total"] = len(dd_all)
        cur["nb_dd_verts"] = sum(1 for d in dd_all if d.get("statut") == "VERT")
        n_rouge = sum(1 for d in dd_all if d.get("statut") == "ROUGE")
        if cur["nb_dd_total"] > 0 and cur["nb_dd_verts"] == cur["nb_dd_total"]:
            cur["statut_actuel"] = "VERT"
        elif n_rouge > 0:
            cur["statut_actuel"] = "ROUGE"
        else:
            cur["statut_actuel"] = "ORANGE"
        if code_c in ssps:
            ssps[code_c]["nb_dd_total"] = cur["nb_dd_total"]
            ssps[code_c]["nb_dd_verts"] = cur["nb_dd_verts"]
            ssps[code_c]["statut_actuel"] = cur["statut_actuel"]

ordre = lambda c: ("GSFO".find(c[:1]), [int(x) for x in re.findall(r"\d+", c)])
liste = [ssps[c] for c in sorted(ssps, key=ordre)]
cat_liste = [catalog_by_code[c] for c in sorted(catalog_by_code, key=ordre)]

# Assertions bloquantes anti-crash JS
assert all(isinstance(s.get("code"), str) and s["code"] and s["code"][0] in "GSFO" for s in liste), "code null détecté dans manifeste!"
assert all(isinstance(s.get("code"), str) and s["code"] and s["code"][0] in "GSFO" for s in cat_liste), "code null détecté dans CATALOG_248!"

manif_raw = json.dumps(
    {"genere": True, "audites": sum(1 for s in liste if s["fichiers"]), "ssp": liste},
    ensure_ascii=False,
    separators=(",", ":"),
)
manif_sha = sha12_bytes(manif_raw.encode("utf-8"))
open(os.path.join(sortie, "manifeste.json"), "w", encoding="utf-8").write(manif_raw)

cat_core = json.dumps(cat_liste, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
cat_empreinte = hashlib.sha256(cat_core).hexdigest()[:16]
cat_obj = {
    "schema": "efmh-catalog-248-v2",
    "genere_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "empreinte": cat_empreinte,
    "stats": {
        "ssp_total": len(cat_liste),
        "ssp_audites": sum(1 for s in cat_liste if s["nb_dd_verts"] > 0),
        "ssp_clos_100": sum(1 for s in cat_liste if s["statut_actuel"] == "VERT"),
        "ssp_cascades": sum(1 for s in cat_liste if s["cascade"]),
        "fiches_total": sum(s["nb_dd_total"] for s in cat_liste),
        "fiches_vertes": sum(s["nb_dd_verts"] for s in cat_liste),
        "fiches_orange": sum(sum(1 for d in s["dd"] if d["statut"] == "ORANGE") for s in cat_liste),
        "fiches_rouge": sum(sum(1 for d in s["dd"] if d["statut"] == "ROUGE") for s in cat_liste),
    },
    "ssp": cat_liste,
}
cat_raw = json.dumps(cat_obj, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(sortie, "CATALOG_248.json"), "w", encoding="utf-8").write(cat_raw)

for p in ("index.html", "lecteur.html", "individuel.html"):
    src_html = os.path.join(ici, "cours", p)
    if os.path.exists(src_html):
        shutil.copy2(src_html, os.path.join(sortie, p))

n_aud = sum(1 for s in liste if s["fichiers"])
n_fic = sum(len(s["fichiers"]) for s in liste)
print(
    f"cours audités : {n_aud} SSP, {n_fic} fichiers ; {len(liste)} SSP au manifeste "
    f"(sha={manif_sha}, catalog={cat_empreinte})"
)

# Ponts : chaque SSP audité gagne le lien « Cours audité » en tête de ses cours (copie publiée seulement)
if len(sys.argv) > 3 and os.path.exists(sys.argv[3]):
    P = json.load(open(sys.argv[3], encoding="utf-8"))
    base = "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cours-ssp/lecteur.html#"
    for s in liste:
        if s["fichiers"] and s["code"] in P.get("ssp", {}):
            L = P["ssp"][s["code"]].setdefault("liens", {})
            L["cours"] = [{"u": base + s["code"], "t": f"Cours audité {s['code']}"}] + [
                c for c in L.get("cours", []) if "cours-ssp" not in c["u"]
            ]
    json.dump(P, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("ponts : liens « Cours audité » ajoutés")

# Mettre à jour automatiquement _site/reseau/registre.json et générer _site/reseau/hashes.json
reseau_pub = os.path.dirname(os.path.abspath(sys.argv[3])) if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(sortie)), "reseau")
reg_pub = os.path.join(reseau_pub, "registre.json")
if os.path.exists(reg_pub):
    try:
        reg = json.load(open(reg_pub, encoding="utf-8"))
        for pf in reg.get("plateformes", []):
            if pf.get("id") == "ssp":
                pf["etat"] = f"en ligne : {n_aud} cours audités ({n_fic} fiches), cascades, Clinical Skills"
                pa = pf.get("pages_associees", {})
                new_pa = {
                    f"Cours audités ({n_aud} SSP)": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cours-ssp/index.html",
                    "Cours SSP Rapide (100 % JSON)": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cours-ssp/individuel.html",
                }
                for k, v in pa.items():
                    if not k.startswith("Cours audités") and "individuel.html" not in v:
                        new_pa[k] = v
                pf["pages_associees"] = new_pa
        json.dump(reg, open(reg_pub, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception as e:
        print(f"WARN registre.json: {e}")

# Générer hashes.json (L1 SHA-256 manifeste pour VialOptimo)
if os.path.isdir(reseau_pub):
    hashes = {
        "genere_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "files": {
            "cours-ssp/manifeste.json": manif_sha,
            "cours-ssp/CATALOG_248.json": cat_empreinte,
        },
    }
    rel_candidates = [
        ("reseau/registre.json", os.path.join(reseau_pub, "registre.json")),
        ("reseau/ponts.json", os.path.join(reseau_pub, "ponts.json")),
        ("reseau/veilles.json", os.path.join(reseau_pub, "veilles.json")),
        ("reseau/qcm/anthropic.json", os.path.join(reseau_pub, "qcm", "anthropic.json")),
        ("reseau/qcm/gemini.json", os.path.join(reseau_pub, "qcm", "gemini.json")),
        ("reseau/qcm/xai.json", os.path.join(reseau_pub, "qcm", "xai.json")),
        ("reseau/qcm/bilan.json", os.path.join(reseau_pub, "qcm", "bilan.json")),
    ]
    for key, fpath in rel_candidates:
        if os.path.exists(fpath):
            hashes["files"][key] = sha12_file(fpath)
    json.dump(hashes, open(os.path.join(reseau_pub, "hashes.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"hashes.json généré ({len(hashes['files'])} entrées SHA-256)")
