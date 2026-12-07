#!/usr/bin/env python3
"""
generer_imagerie_ssp_index.py — Pont Comités 3 <-> 4 (Imagerie Clinique & Radiologique Comparée)
Génère `reseau/cours/imagerie_ssp_index.json` à partir de :
  - `Plateforme_Lecture_Révision/04_Paraclinique/imagerie_comite4/inventaire_cliches_sans_doublon.json` (833 clichés uniques)
  - `Plateforme_Lecture_Révision/04_Paraclinique/imagerie_comite4/matrice_couverture_248_ssp.json` (220 SSP couverts)
  - `imagerie_GROK/harnais/manifest/*.json` (via `git --no-optional-locks --no-lazy-fetch cat-file --batch`)
  - `Jeux_45_Spec/conception/donnees/paraclinique/imagerie/cas/pneumonie_lobaire_moyenne.json` (lecture seule)

Verrous :
  - 0 URL cassée `git:HEAD:...` dans la sortie JSON
  - 0 écriture hors `reseau/cours/imagerie_ssp_index.json`
  - 100 % prêt pour le navigateur (`fenetres-cliniques.js`)
"""

from __future__ import annotations

import collections
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys
import unicodedata
import urllib.parse
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
WORKTREE_ROOT = SCRIPT_DIR.parent.parent  # _worktree_frontend_optimo
COMITE4_DIR = WORKTREE_ROOT / "Plateforme_Lecture_Révision" / "04_Paraclinique" / "imagerie_comite4"
INVENTAIRE_PATH = COMITE4_DIR / "inventaire_cliches_sans_doublon.json"
MATRICE_PATH = COMITE4_DIR / "matrice_couverture_248_ssp.json"
OUTPUT_PATH = SCRIPT_DIR / "imagerie_ssp_index.json"

JEUX45_CANDIDATES = [
    pathlib.Path(r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec"),
    WORKTREE_ROOT.parent / "Jeux_45_Spec",
]

RAW_ORG_BASE = "https://raw.githubusercontent.com/vialdjoukang-spec/organigramme-examen-federal/main/"
RAW_J45_BASE = "https://raw.githubusercontent.com/vialdjoukang-spec/Jeux_45_Spec/main/"

RE_MANOEUVRES_LESION = re.compile(
    r"(fond d['’]?oeil|fond d['’]?œil|ophtalmoscop|retine|rétine|papille|macula|"
    r"otoscop|tympan|conduit auditif|laryngoscop|speculum|spéculum|colposcop|rectoscop)",
    re.IGNORECASE,
)

DIRECT_IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".gif")


def norm_key(text: str) -> str:
    s = unicodedata.normalize("NFD", str(text or "").lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def encode_git_path(rel_path: str) -> str:
    return urllib.parse.quote(rel_path.lstrip("/"), safe="/-_.~()")


def find_jeux45_root() -> Optional[pathlib.Path]:
    for cand in JEUX45_CANDIDATES:
        if cand.exists():
            return cand
    return None


def load_grok_manifests() -> Dict[str, Dict[str, Any]]:
    """Charge tous les manifestes JSON de `imagerie_GROK/harnais/manifest/` sans réseau."""
    ls_cmd = [
        "git",
        "--no-optional-locks",
        "--no-lazy-fetch",
        "-C",
        str(WORKTREE_ROOT),
        "ls-tree",
        "-r",
        "--name-only",
        "HEAD",
        "imagerie_GROK/harnais/manifest",
    ]
    ls_res = subprocess.run(ls_cmd, capture_output=True, text=True, encoding="utf-8")
    if ls_res.returncode != 0:
        return {}

    json_paths = [
        line.strip()
        for line in ls_res.stdout.splitlines()
        if line.strip().endswith(".json") and not line.strip().endswith("SCHEMA.json")
    ]
    if not json_paths:
        return {}

    batch_cmd = [
        "git",
        "--no-optional-locks",
        "--no-lazy-fetch",
        "-C",
        str(WORKTREE_ROOT),
        "cat-file",
        "--batch",
    ]
    payload = ("\n".join(f"HEAD:{p}" for p in json_paths) + "\n").encode("utf-8")
    res = subprocess.run(batch_cmd, input=payload, capture_output=True)
    if res.returncode != 0:
        return {}

    data = res.stdout
    manifests: Dict[str, Dict[str, Any]] = {}
    idx = 0
    total_len = len(data)
    for _ in json_paths:
        if idx >= total_len:
            break
        nl = data.find(b"\n", idx)
        if nl == -1:
            break
        header = data[idx:nl].decode("utf-8", errors="replace")
        idx = nl + 1
        if header.endswith("missing"):
            continue
        parts = header.split()
        size = int(parts[-1])
        body = data[idx : idx + size].decode("utf-8", errors="replace")
        idx += size + 1  # trailing newline
        try:
            obj = json.loads(body)
        except Exception:
            continue
        mid = str(obj.get("id") or "").strip()
        if mid:
            manifests[mid] = obj
    return manifests


def load_jeux45_case(rel_json_path: str) -> Optional[Dict[str, Any]]:
    root = find_jeux45_root()
    if not root:
        return None
    target = root / rel_json_path
    if not target.exists():
        return None
    try:
        return json.loads(target.read_text(encoding="utf-8"))
    except Exception:
        return None


def convert_grok_arrows_to_reperes(arrows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    reperes: List[Dict[str, Any]] = []
    for idx, arr in enumerate(arrows or [], start=1):
        contour = arr.get("contour") or []
        tip = arr.get("tip") or []

        if isinstance(contour, list) and len(contour) >= 2:
            xs = [float(pt[0]) for pt in contour if isinstance(pt, (list, tuple)) and len(pt) >= 2]
            ys = [float(pt[1]) for pt in contour if isinstance(pt, (list, tuple)) and len(pt) >= 2]
        else:
            xs, ys = [], []

        if xs and ys:
            min_x, max_x = max(0.0, min(xs)), min(1.0, max(xs))
            min_y, max_y = max(0.0, min(ys)), min(1.0, max(ys))
            x_pct = round(((min_x + max_x) / 2.0) * 100.0, 1)
            y_pct = round(((min_y + max_y) / 2.0) * 100.0, 1)
            w_pct = round(max(10.0, min(75.0, (max_x - min_x) * 100.0)), 1)
            h_pct = round(max(10.0, min(75.0, (max_y - min_y) * 100.0)), 1)
            forme = "rect" if len(contour) <= 5 else "ellipse"
        elif isinstance(tip, (list, tuple)) and len(tip) >= 2:
            x_pct = round(max(0.0, min(1.0, float(tip[0]))) * 100.0, 1)
            y_pct = round(max(0.0, min(1.0, float(tip[1]))) * 100.0, 1)
            w_pct = 14.0
            h_pct = 14.0
            forme = "ellipse"
        else:
            x_pct, y_pct, w_pct, h_pct, forme = 50.0, 50.0, 22.0, 22.0, "ellipse"

        label = str(arr.get("label") or f"Repère {idx}").strip()
        definition = str(arr.get("definition") or "").strip()
        definition = re.sub(r"\s*Définition non relue\.?\s*$", "", definition, flags=re.IGNORECASE).strip()
        if definition and len(definition) > 220:
            definition = definition[:217].rstrip() + "…"
        texte = f"{label} — {definition}" if definition and norm_key(definition) != norm_key(label) else label

        reperes.append(
            {
                "n": idx,
                "x_pct": x_pct,
                "y_pct": y_pct,
                "w_pct": w_pct,
                "h_pct": h_pct,
                "forme": forme,
                "texte": texte,
            }
        )
    return reperes


def convert_jeux45_reperes(raw_reperes: List[Dict[str, Any]], ref_w: float = 3000.0, ref_h: float = 2500.0) -> List[Dict[str, Any]]:
    reperes: List[Dict[str, Any]] = []
    for idx, rep in enumerate(raw_reperes or [], start=1):
        x = float(rep.get("x", ref_w / 2.0))
        y = float(rep.get("y", ref_h / 2.0))
        rx = float(rep.get("rx", 180.0))
        ry = float(rep.get("ry", 180.0))
        x_pct = round(max(0.0, min(100.0, (x / ref_w) * 100.0)), 1)
        y_pct = round(max(0.0, min(100.0, (y / ref_h) * 100.0)), 1)
        w_pct = round(max(8.0, min(75.0, ((rx * 2.0) / ref_w) * 100.0)), 1)
        h_pct = round(max(8.0, min(75.0, ((ry * 2.0) / ref_h) * 100.0)), 1)
        reperes.append(
            {
                "n": int(rep.get("n", idx)),
                "x_pct": x_pct,
                "y_pct": y_pct,
                "w_pct": w_pct,
                "h_pct": h_pct,
                "forme": str(rep.get("forme") or "ellipse"),
                "texte": str(rep.get("texte") or f"Repère {idx}").strip(),
            }
        )
    return reperes


def build_lecture_guidee(manifest: Optional[Dict[str, Any]], reperes: List[Dict[str, Any]], modalite: str) -> List[str]:
    steps: List[str] = []
    if manifest:
        pm = str(manifest.get("pair_match") or "").strip()
        if pm:
            steps.append(pm[:260] + ("…" if len(pm) > 260 else ""))
        pnote = str((manifest.get("patho") or {}).get("note") or "").strip()
        if pnote and norm_key(pnote) not in norm_key(pm):
            steps.append(pnote[:240] + ("…" if len(pnote) > 240 else ""))
    if reperes:
        labels = "; ".join(r["texte"].split(" — ")[0] for r in reperes[:3])
        steps.append(f"Vérifier sur le cliché pathologique : {labels}.")
    if not steps:
        steps = [
            f"Comparer systématiquement le cliché {modalite} pathologique au cliché normal de référence (symétrie, densité/signal, contours).",
            "Corréler l'anomalie principale à l'anamnèse et au status avant toute décision thérapeutique.",
        ]
    return steps[:3]


def resolve_cliche_url(cliche: Dict[str, Any], j45_cache: Dict[str, Optional[Dict[str, Any]]]) -> Tuple[str, str]:
    """Retourne (url_http, local_ref). Garantit 0 URL `git:HEAD:`."""
    raw = str(cliche.get("chemin_ou_url") or "").strip()
    source_url = str(cliche.get("source_url") or "").strip()

    if raw.startswith("git:HEAD:imagerie_GROK/"):
        rel = raw[len("git:HEAD:") :]
        return RAW_ORG_BASE + encode_git_path(rel), ""

    if raw.startswith("git:HEAD:Claude/"):
        rel = raw[len("git:HEAD:") :]
        return RAW_ORG_BASE + encode_git_path(rel), ""

    if raw.startswith("conception/donnees/"):
        j45 = j45_cache.get(raw)
        if j45 is None and raw not in j45_cache:
            j45 = load_jeux45_case(raw)
            j45_cache[raw] = j45
        brut = (j45 or {}).get("clicheBrut") or {}
        fichier = str(brut.get("fichier_ou_url") or brut.get("src") or "").strip()
        if fichier.startswith(("http://", "https://")):
            return fichier, ""
        if fichier:
            parent_dir = raw.rsplit("/", 1)[0]
            rel_img = f"{parent_dir}/{fichier.lstrip('/')}"
            return RAW_J45_BASE + encode_git_path(rel_img), ""
        return "", raw

    if raw.startswith("05_Images_et_Clichés/"):
        if source_url.startswith(("http://", "https://")) and source_url.lower().split("?")[0].endswith(DIRECT_IMG_EXT):
            return source_url, raw
        return "", raw

    if raw.startswith(("http://", "https://")):
        return raw, ""

    return "", raw


def format_source_label(cliche: Dict[str, Any], manifest_side: Optional[Dict[str, Any]] = None) -> str:
    corpus = str(cliche.get("source_corpus") or "Comité 4").strip()
    lic = str(cliche.get("licence") or (manifest_side or {}).get("license") or "").strip()
    author = str(cliche.get("auteur") or (manifest_side or {}).get("author") or "").strip()
    parts = [p for p in (corpus, author, lic) if p]
    return " · ".join(parts)


def classify_temps_ippa(cliche: Dict[str, Any]) -> str:
    blob = " ".join(
        [
            str(cliche.get("titre") or ""),
            str(cliche.get("region") or ""),
            " ".join(cliche.get("diagnostics_rattaches") or []),
        ]
    )
    if RE_MANOEUVRES_LESION.search(blob):
        return "manoeuvres_speciales"
    return "inspection"


def main() -> int:
    inv = json.loads(INVENTAIRE_PATH.read_text(encoding="utf-8"))
    mat = json.loads(MATRICE_PATH.read_text(encoding="utf-8"))
    cliches: List[Dict[str, Any]] = inv.get("cliches", [])

    grok_manifests = load_grok_manifests()
    j45_cache: Dict[str, Optional[Dict[str, Any]]] = {}

    # 1. Résoudre chaque cliché unique (833)
    resolved_by_id: Dict[str, Dict[str, Any]] = {}
    normals_by_pair: Dict[str, Dict[str, Any]] = {}
    normals_by_mod_reg: Dict[Tuple[str, str], List[Dict[str, Any]]] = collections.defaultdict(list)
    normals_by_mod: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)

    for c in cliches:
        cid = str(c["id"])
        url, local_ref = resolve_cliche_url(c, j45_cache)
        pair_id = str(c.get("pair_id") or "").strip()
        manifest = grok_manifests.get(pair_id) if pair_id else None
        is_normal = c.get("type_comparaison") == "normal_sain"
        side = (manifest.get("normal") if is_normal else manifest.get("patho")) if manifest else None

        reperes: List[Dict[str, Any]] = []
        lecture_guidee: List[str] = []
        if not is_normal:
            if manifest and (manifest.get("patho") or {}).get("arrows"):
                reperes = convert_grok_arrows_to_reperes(manifest["patho"]["arrows"])
                lecture_guidee = build_lecture_guidee(manifest, reperes, str(c.get("modalite") or "imagerie"))
            elif str(c.get("chemin_ou_url") or "").startswith("conception/donnees/"):
                j45 = j45_cache.get(str(c["chemin_ou_url"]))
                if j45 and (j45.get("clicheAnnote") or {}).get("reperes"):
                    reperes = convert_jeux45_reperes(j45["clicheAnnote"]["reperes"])
                    lecture_guidee = [
                        "1. Comparer la transparence des champs pulmonaires et la silhouette cardiaque au cliché normal à gauche.",
                        "2. Localiser l'opacité alvéolaire du champ moyen droit et le signe de la silhouette sur le bord droit du cœur.",
                        "3. Vérifier l'intégrité des culs-de-sac costodiaphragmatiques (absence d'épanchement pleural).",
                    ]

        entry = {
            "id": cid,
            "pair_id": pair_id,
            "modalite": str(c.get("modalite") or "Imagerie"),
            "type_comparaison": str(c.get("type_comparaison") or "pathologique_brut"),
            "url": url,
            "local_ref": local_ref,
            "titre": str(c.get("titre") or cid).strip(),
            "diagnostics": [str(x).strip() for x in (c.get("diagnostics_rattaches") or []) if str(x).strip()],
            "licence": str(c.get("licence") or (side or {}).get("license") or "").strip(),
            "auteur": str(c.get("auteur") or (side or {}).get("author") or "").strip(),
            "source_url": str(c.get("source_url") or "").strip(),
            "source": format_source_label(c, side),
            "region": str(c.get("region") or "").strip(),
            "ssp_rattaches": [str(s).strip() for s in (c.get("ssp_rattaches") or []) if str(s).strip()],
            "reperes": reperes,
            "lecture_guidee": lecture_guidee,
            "normal_legende": str((side or {}).get("note") or (side or {}).get("caption_source") or "").strip()[:220]
            if is_normal
            else "",
        }
        resolved_by_id[cid] = entry

        if is_normal:
            if pair_id and pair_id not in normals_by_pair:
                normals_by_pair[pair_id] = entry
            mod_k = entry["modalite"]
            reg_k = norm_key(entry["region"])
            if reg_k:
                normals_by_mod_reg[(mod_k, reg_k)].append(entry)
            normals_by_mod[mod_k].append(entry)

    # Trier les pools normaux pour privilégier les URLs HTTP valides
    for pool in list(normals_by_mod_reg.values()) + list(normals_by_mod.values()):
        pool.sort(key=lambda x: (0 if x["url"] else 1, x["id"]))

    def pick_normal_for(patho_entry: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], str]:
        pid = patho_entry["pair_id"]
        if pid and pid in normals_by_pair:
            return normals_by_pair[pid], "exact_pair_id"
        mod = patho_entry["modalite"]
        reg_k = norm_key(patho_entry["region"])
        if reg_k and (mod, reg_k) in normals_by_mod_reg:
            return normals_by_mod_reg[(mod, reg_k)][0], "modalite_region"
        if reg_k:
            # Correspondance partielle sur la région (ex: Thorax, Abdomen, Cerveau)
            reg_tokens = {w for w in reg_k.split() if len(w) >= 4}
            for (m_k, r_k), cand_list in normals_by_mod_reg.items():
                if m_k == mod and reg_tokens & set(r_k.split()):
                    return cand_list[0], "modalite_region"
        if mod in normals_by_mod and normals_by_mod[mod]:
            return normals_by_mod[mod][0], "modalite_ref"
        return None, "reference_generique"

    # 2. Indexer par code SSP
    cliches_par_ssp: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)
    for entry in resolved_by_id.values():
        for code in entry["ssp_rattaches"]:
            cliches_par_ssp[code].append(entry)

    ssp_titres = {s["code"]: s.get("titre", "") for s in mat.get("ssp_248", [])}

    def ssp_sort_key(code: str) -> Tuple[int, List[int]]:
        prefix_order = "GSFO".find(code[:1])
        nums = [int(x) for x in re.findall(r"\d+", code)]
        return (prefix_order if prefix_order >= 0 else 9, nums)

    ssp_output: Dict[str, Dict[str, Any]] = {}
    total_lesions_links = 0
    total_paires_links = 0
    total_paires_annotees = 0
    unique_cliches_exposed = set()

    RAD_MODALITIES = {"RX", "CT", "IRM", "US", "Endoscopie"}

    for code in sorted(cliches_par_ssp.keys(), key=ssp_sort_key):
        entries = cliches_par_ssp[code]
        lesions_ippa: List[Dict[str, Any]] = []
        paires_imagerie: List[Dict[str, Any]] = []

        # A) Lésions cliniques IPPA (#18)
        photo_entries = [e for e in entries if e["modalite"] == "Photo_Clinique_Lesion"]
        photo_entries.sort(
            key=lambda x: (
                0 if x["type_comparaison"] != "normal_sain" else 1,
                0 if x["url"] else 1,
                x["id"],
            )
        )
        for e in photo_entries:
            unique_cliches_exposed.add(e["id"])
            lesions_ippa.append(
                {
                    "id": e["id"],
                    "url": e["url"],
                    "local_ref": e["local_ref"],
                    "titre": e["titre"],
                    "diagnostics": e["diagnostics"],
                    "licence": e["licence"],
                    "auteur": e["auteur"],
                    "source_url": e["source_url"],
                    "source": e["source"],
                    "temps_ippa": classify_temps_ippa(e),
                }
            )

        # B) Paires comparatives Imagerie & Paraclinique (#19)
        non_photo = [e for e in entries if e["modalite"] != "Photo_Clinique_Lesion"]
        patho_entries = [e for e in non_photo if e["type_comparaison"] != "normal_sain"]
        normal_only_entries = [e for e in non_photo if e["type_comparaison"] == "normal_sain"]

        for e in patho_entries:
            norm_e, pair_mode = pick_normal_for(e)
            unique_cliches_exposed.add(e["id"])
            if norm_e:
                unique_cliches_exposed.add(norm_e["id"])
                normal_obj = {
                    "id": norm_e["id"],
                    "url": norm_e["url"],
                    "local_ref": norm_e["local_ref"],
                    "titre": norm_e["titre"],
                    "legende": norm_e["normal_legende"]
                    or f"Référence anatomique normale ({norm_e['modalite']}{' · ' + norm_e['region'] if norm_e['region'] else ''}).",
                    "source": norm_e["source"],
                }
            else:
                normal_obj = {
                    "id": "",
                    "url": "",
                    "local_ref": "",
                    "titre": f"Référence normale {e['modalite']} ({e['region'] or 'anatomie saine'})",
                    "legende": "Référence anatomique normale à comparer point par point avant toute conclusion.",
                    "source": "Banque normale Comité 4",
                }

            pair_obj = {
                "id": e["id"],
                "pair_id": e["pair_id"],
                "modalite": e["modalite"],
                "type_pair": pair_mode,
                "normal": normal_obj,
                "patho": {
                    "id": e["id"],
                    "url": e["url"],
                    "local_ref": e["local_ref"],
                    "titre": e["titre"],
                    "diagnostics": e["diagnostics"],
                    "source": e["source"],
                    "auteur": e["auteur"],
                    "source_url": e["source_url"],
                    "licence": e["licence"],
                },
                "reperes": e["reperes"],
                "lecture_guidee": e["lecture_guidee"]
                or build_lecture_guidee(None, e["reperes"], e["modalite"]),
            }
            paires_imagerie.append(pair_obj)
            if e["reperes"]:
                total_paires_annotees += 1

        # Si un SSP n'a que des clichés normaux (rare), on expose quand même la référence normale
        if not paires_imagerie and normal_only_entries:
            for n_e in normal_only_entries:
                unique_cliches_exposed.add(n_e["id"])
                paires_imagerie.append(
                    {
                        "id": n_e["id"],
                        "pair_id": n_e["pair_id"],
                        "modalite": n_e["modalite"],
                        "type_pair": "normal_reference_only",
                        "normal": {
                            "id": n_e["id"],
                            "url": n_e["url"],
                            "local_ref": n_e["local_ref"],
                            "titre": n_e["titre"],
                            "legende": n_e["normal_legende"] or "Cliché normal de référence.",
                            "source": n_e["source"],
                        },
                        "patho": {
                            "id": "",
                            "url": "",
                            "local_ref": "",
                            "titre": f"Cliché pathologique en attente ({n_e['modalite']})",
                            "diagnostics": n_e["diagnostics"],
                            "source": "Banque Comité 4",
                            "licence": "",
                        },
                        "reperes": [],
                        "lecture_guidee": [
                            "Observer la morphologie normale de référence pour mémoriser les repères anatomiques attendus."
                        ],
                    }
                )

        # Tri intelligent des paires d'imagerie :
        # 1. annotées avec URL HTTP, 2. exact_pair_id avec URL HTTP, 3. modalités radiologiques avec URL HTTP, etc.
        paires_imagerie.sort(
            key=lambda p: (
                0 if (p["reperes"] and p["patho"]["url"]) else 1,
                0 if (p["type_pair"] == "exact_pair_id" and p["normal"]["url"] and p["patho"]["url"]) else 1,
                0 if p["patho"]["url"] else 1,
                0 if p["modalite"] in RAD_MODALITIES else 1,
                0 if p["normal"]["url"] else 1,
                p["id"],
            )
        )

        total_lesions_links += len(lesions_ippa)
        total_paires_links += len(paires_imagerie)
        ssp_output[code] = {
            "titre": ssp_titres.get(code, ""),
            "lesions_ippa": lesions_ippa,
            "paires_imagerie": paires_imagerie,
        }

    # Calcul des statistiques exactes sur les 833 clichés uniques
    n_cliches_avec_url_http = sum(1 for e in resolved_by_id.values() if e["url"].startswith("https://"))
    n_cliches_local_ref = sum(1 for e in resolved_by_id.values() if not e["url"] and e["local_ref"])
    n_cliches_avec_reperes = sum(1 for e in resolved_by_id.values() if e["reperes"])
    n_reperes_total_uniques = sum(len(e["reperes"]) for e in resolved_by_id.values())

    output_doc = {
        "_meta": {
            "version": "1.0.0",
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "pont": "Comite 3 (fenetres-cliniques.js) <-> Comite 4 (inventaire_cliches_sans_doublon.json)",
            "total_cliches_uniques": len(resolved_by_id),
            "cliches_url_http_valide": n_cliches_avec_url_http,
            "cliches_local_ref_seule": n_cliches_local_ref,
            "cliches_avec_reperes_extraits": n_cliches_avec_reperes,
            "reperes_uniques_extraits": n_reperes_total_uniques,
            "total_ssp_couverts": len(ssp_output),
            "liens_lesions_ippa": total_lesions_links,
            "liens_paires_imagerie": total_paires_links,
            "liens_paires_annotees": total_paires_annotees,
        },
        "ssp": ssp_output,
    }

    serialized = json.dumps(output_doc, ensure_ascii=False, separators=(",", ":"))
    if "git:HEAD:" in serialized:
        raise RuntimeError("ERREUR BLOQUANTE : chaîne `git:HEAD:` détectée dans imagerie_ssp_index.json !")

    OUTPUT_PATH.write_text(serialized, encoding="utf-8")
    size_kb = OUTPUT_PATH.stat().st_size / 1024.0
    print(
        f"[OK] {OUTPUT_PATH.name} généré ({size_kb:.1f} Ko) : "
        f"{len(ssp_output)} SSP couverts, {len(resolved_by_id)} clichés uniques "
        f"({n_cliches_avec_url_http} HTTP raw + {n_cliches_local_ref} local_ref), "
        f"{n_cliches_avec_reperes} clichés annotés ({n_reperes_total_uniques} repères extraits), "
        f"{total_lesions_links} liens lésions #18, {total_paires_links} liens paires #19 "
        f"(dont {total_paires_annotees} annotées), 0 git:HEAD:."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
