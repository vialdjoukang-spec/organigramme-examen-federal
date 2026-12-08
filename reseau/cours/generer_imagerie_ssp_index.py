#!/usr/bin/env python3
"""
generer_imagerie_ssp_index.py (v2) — Pont Comités 3 <-> 4 (Chantier 2 : Imagerie & Lésions Réalistes Exhaustives)

Génère `reseau/cours/imagerie_ssp_index.json` (v2 rétro-compatible) à partir de :
  1. `Plateforme_Lecture_Révision/04_Paraclinique/imagerie_comite4/inventaire_cliches_sans_doublon.json` (907 clichés historiques préservés)
  2. `Plateforme_Lecture_Révision/04_Paraclinique/imagerie_comite4/acquisition_chantier2_cache.json` (acquisitions Open-Access HTTP 200 #18 & #19)
  3. `reseau/cours/besoins_generation_ia_lesions.json` + `reseau/cours/media_clinique_fenetres/<id>.png` (clichés photoréalistes IA pour anomalies physiques rares, passe V2.1)
  4. `imagerie_GROK/harnais/manifest/*.json` (repères annotés via `git cat-file --batch`)
  5. `Jeux_45_Spec/conception/donnees/paraclinique/imagerie/cas/...` (lecture seule, ZERO-QCM-PEEK)

Verrous bloquants :
  - 0 URL cassée `git:HEAD:` dans la sortie JSON
  - 0 `.svg`, schéma, plot ou CSV dans `lesions_ippa[]` (#18)
  - 100 % rétro-compatible : conserve `lesions_ippa[]` et `paires_imagerie[]`, et ajoute `medias_paracliniques_v2[]` par SSP
  - ZERO-QCM-PEEK
"""

from __future__ import annotations

import collections
import datetime
import json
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
CACHE_C2_PATH = COMITE4_DIR / "acquisition_chantier2_cache.json"
MATRICE_PATH = COMITE4_DIR / "matrice_couverture_248_ssp.json"
IA_BESOINS_PATH = SCRIPT_DIR / "besoins_generation_ia_lesions.json"
IA_MEDIA_DIR = SCRIPT_DIR / "media_clinique_fenetres"
OUTPUT_PATH = SCRIPT_DIR / "imagerie_ssp_index.json"

JEUX45_CANDIDATES = [
    pathlib.Path(r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec"),
    WORKTREE_ROOT.parent / "Jeux_45_Spec",
]

RAW_ORG_BASE = "https://raw.githubusercontent.com/vialdjoukang-spec/organigramme-examen-federal/main/"
RAW_J45_BASE = "https://raw.githubusercontent.com/vialdjoukang-spec/Jeux_45_Spec/main/"

RE_MANOEUVRES_LESION = re.compile(
    r"(fond d['’]?oeil|fond d['’]?œil|ophtalmoscop|retine|rétine|papille|macula|"
    r"otoscop|tympan|conduit auditif|laryngoscop|speculum|spéculum|colposcop|rectoscop|"
    r"trousseau|fluoresceine|fluorescéine|lampe à fente|hypopion)",
    re.IGNORECASE,
)

# Filtre bloquant anti-SVG / anti-schéma sur #18
RE_FORBIDDEN_18 = re.compile(
    r"(\.svg\b|schema|schematic|diagram|plot\.svg|chart\.svg|\.csv\b|tewl_bouffee|hypopharynx-schema)",
    re.IGNORECASE,
)

DIRECT_IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".gif")

DOMAINE_19_LABELS = {
    "medecine_nucleaire_tep": "Imagerie par Positons / Médecine Nucléaire",
    "anapath_biopsie_frottis": "Anatomopathologie, Biopsies, Frottis & Cristaux",
    "endoscopie": "Endoscopie & Explorations Directes",
    "fonctionnel_traces": "Explorations Fonctionnelles & Tracés (ECG, EFR, EEG, Audio, CTG)",
    "imagerie_classique": "Radiologie & Imagerie en Coupes (RX, CT, IRM, US)",
}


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
        idx += size + 1
        try:
            obj = json.loads(body)
        except Exception:
            continue
        mid = str(obj.get("id") or "").strip()
        if mid:
            manifests[mid] = obj
    return manifests


def load_jeux45_case(rel_json_path: str) -> Optional[Dict[str, Any]]:
    # Verrou ZERO-QCM-PEEK
    if "qcm" in rel_json_path.lower():
        return None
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
    """Retourne (url_http_ou_rel, local_ref). Garantit 0 URL `git:HEAD:`."""
    raw = str(cliche.get("chemin_ou_url") or "").strip()
    source_url = str(cliche.get("source_url") or "").strip()

    if raw.startswith("media_clinique_fenetres/"):
        return raw, raw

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
    explicit = str(cliche.get("onglet_ippa") or "").strip().lower()
    if explicit in {"inspection", "palpation", "percussion", "auscultation", "manoeuvres_speciales"}:
        return explicit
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


def classify_domaine_19(cliche: Dict[str, Any]) -> str:
    explicit = str(cliche.get("domaine_19") or "").strip()
    if explicit in DOMAINE_19_LABELS:
        return explicit
    mod = str(cliche.get("modalite") or "").strip()
    if mod in {"Medecine_Nucleaire_TEP", "TEP", "Scintigraphie"}:
        return "medecine_nucleaire_tep"
    if mod in {"Anapath_Microscopie", "Histologie", "Microscopie"}:
        return "anapath_biopsie_frottis"
    if mod == "Endoscopie":
        return "endoscopie"
    if mod in {"ECG/Fonctionnel", "ECG", "EFR", "EEG", "Audiogramme", "CTG"}:
        return "fonctionnel_traces"
    return "imagerie_classique"


def is_forbidden_lesion_18(entry: Dict[str, Any]) -> bool:
    blob = " ".join(
        [
            str(entry.get("url") or ""),
            str(entry.get("source_url") or ""),
            str(entry.get("local_ref") or ""),
            str(entry.get("titre") or ""),
        ]
    )
    return bool(RE_FORBIDDEN_18.search(blob))


def load_ia_generated_lesions() -> List[Dict[str, Any]]:
    """Charge automatiquement les clichés photoréalistes générés par @coordinator dans media_clinique_fenetres/."""
    if not IA_BESOINS_PATH.exists() or not IA_MEDIA_DIR.exists():
        return []
    try:
        doc = json.loads(IA_BESOINS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []
    besoins = doc.get("besoins") or doc.get("cas") or []
    loaded: List[Dict[str, Any]] = []
    for item in besoins:
        cid = str(item.get("id") or "").strip()
        if not cid:
            continue
        # Chercher <id>.png, <id>.jpg ou <id>.webp
        img_file = None
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            cand = IA_MEDIA_DIR / f"{cid}{ext}"
            if cand.exists() and cand.stat().st_size > 2048:
                img_file = cand
                break
        if not img_file:
            continue
        rel_path = f"media_clinique_fenetres/{img_file.name}"
        loaded.append(
            {
                "id": f"IA-{cid}",
                "source_corpus": "Photorealiste_IA_Clinique_EFMH",
                "chemin_ou_url": rel_path,
                "source_url": "",
                "modalite": "Photo_Clinique_Lesion",
                "onglet_ippa": item.get("onglet_ippa", "inspection"),
                "type_comparaison": "pathologique_brut",
                "ssp_rattaches": item.get("ssp_codes") or [],
                "diagnostics_rattaches": [item.get("titre_signe", cid)] + (item.get("diagnostic_differentiel_visuel") or []),
                "titre": f"{item.get('titre_signe', cid)} — {item.get('description_semiologique', '')[:140]}".strip(" —"),
                "licence": "Usage pédagogique interne EFMH (génération photoréaliste clinique)",
                "auteur": "Synthèse clinique photoréaliste EFMH",
                "region": item.get("region", "Examen clinique"),
                "type_source": "photorealiste_ia_clinique",
            }
        )
    return loaded


def main() -> int:
    inv = json.loads(INVENTAIRE_PATH.read_text(encoding="utf-8"))
    mat = json.loads(MATRICE_PATH.read_text(encoding="utf-8"))
    cliches_hist: List[Dict[str, Any]] = inv.get("cliches", [])

    cliches_c2: List[Dict[str, Any]] = []
    if CACHE_C2_PATH.exists():
        cache_doc = json.loads(CACHE_C2_PATH.read_text(encoding="utf-8"))
        cliches_c2 = [
            c for c in (cache_doc.get("cliches") or [])
            if c.get("http_verified") and c.get("chemin_ou_url")
        ]

    cliches_ia = load_ia_generated_lesions()
    all_cliches = cliches_hist + cliches_c2 + cliches_ia

    grok_manifests = load_grok_manifests()
    j45_cache: Dict[str, Optional[Dict[str, Any]]] = {}

    resolved_by_id: Dict[str, Dict[str, Any]] = {}
    normals_by_pair: Dict[str, Dict[str, Any]] = {}
    normals_by_mod_reg: Dict[Tuple[str, str], List[Dict[str, Any]]] = collections.defaultdict(list)
    normals_by_mod: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)

    excluded_svg_18 = 0

    for c in all_cliches:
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
            "domaine_19": classify_domaine_19(c),
            "onglet_ippa": classify_temps_ippa(c),
            "type_comparaison": str(c.get("type_comparaison") or "pathologique_brut"),
            "type_source": str(c.get("type_source") or "photo_reelle_openaccess"),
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

        if entry["modalite"] == "Photo_Clinique_Lesion" and is_forbidden_lesion_18(entry):
            excluded_svg_18 += 1
            continue

        resolved_by_id[cid] = entry

        if is_normal:
            if pair_id and pair_id not in normals_by_pair:
                normals_by_pair[pair_id] = entry
            mod_k = entry["modalite"]
            reg_k = norm_key(entry["region"])
            if reg_k:
                normals_by_mod_reg[(mod_k, reg_k)].append(entry)
            normals_by_mod[mod_k].append(entry)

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
            reg_tokens = {w for w in reg_k.split() if len(w) >= 4}
            for (m_k, r_k), cand_list in normals_by_mod_reg.items():
                if m_k == mod and reg_tokens & set(r_k.split()):
                    return cand_list[0], "modalite_region"
        if mod in normals_by_mod and normals_by_mod[mod]:
            return normals_by_mod[mod][0], "modalite_ref"
        return None, "reference_generique"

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
    total_medias_v2_links = 0
    domaine_counts: collections.Counter = collections.Counter()
    ssp_with_18 = 0
    ssp_with_19 = 0

    RAD_MODALITIES = {"RX", "CT", "IRM", "US", "Endoscopie", "Medecine_Nucleaire_TEP"}

    for code in sorted(ssp_titres.keys(), key=ssp_sort_key):
        entries = cliches_par_ssp.get(code, [])
        lesions_ippa: List[Dict[str, Any]] = []
        paires_imagerie: List[Dict[str, Any]] = []
        medias_paracliniques_v2: List[Dict[str, Any]] = []

        # A) Lésions cliniques IPPA (#18) — 0 SVG garanti
        photo_entries = [e for e in entries if e["modalite"] == "Photo_Clinique_Lesion"]
        photo_entries.sort(
            key=lambda x: (
                0 if x["type_source"] == "photo_reelle_openaccess" else 1,
                0 if x["type_comparaison"] != "normal_sain" else 1,
                0 if x["url"] else 1,
                x["id"],
            )
        )
        seen_urls_18 = set()
        for e in photo_entries:
            if e["url"] and e["url"] in seen_urls_18:
                continue
            if e["url"]:
                seen_urls_18.add(e["url"])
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
                    "temps_ippa": e["onglet_ippa"],
                    "type_source": e["type_source"],
                }
            )

        # B) Paires comparatives Imagerie & Paraclinique (#19) + bloc medias_paracliniques_v2[]
        non_photo = [e for e in entries if e["modalite"] != "Photo_Clinique_Lesion"]
        patho_entries = [e for e in non_photo if e["type_comparaison"] != "normal_sain"]
        normal_only_entries = [e for e in non_photo if e["type_comparaison"] == "normal_sain"]

        seen_urls_19 = set()
        for e in patho_entries:
            if e["url"] and e["url"] in seen_urls_19:
                continue
            if e["url"]:
                seen_urls_19.add(e["url"])
            norm_e, pair_mode = pick_normal_for(e)
            if norm_e:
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
                    "legende": "Référence normale à comparer point par point avant toute conclusion.",
                    "source": "Banque normale Comité 4",
                }

            pair_obj = {
                "id": e["id"],
                "pair_id": e["pair_id"],
                "modalite": e["modalite"],
                "domaine_19": e["domaine_19"],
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

            # Alimenter medias_paracliniques_v2[] avec sous_modalite exacte pour fenetres-cliniques.js v2
            if e["url"] and e["domaine_19"] in {
                "medecine_nucleaire_tep",
                "anapath_biopsie_frottis",
                "endoscopie",
                "fonctionnel_traces",
            }:
                if e["domaine_19"] == "medecine_nucleaire_tep":
                    sous_mod = "positons"
                elif e["domaine_19"] == "endoscopie":
                    sous_mod = "endoscopie"
                elif e["domaine_19"] == "fonctionnel_traces":
                    sous_mod = "traces_fonctionnels"
                else:
                    # Distinguer sédiment urinaire / cristaux synoviaux vs anapath/frottis
                    blob_ana = norm_key(f"{e['titre']} {e['region']}")
                    if any(k in blob_ana for k in ("sediment", "urine", "cristau", "synovial", "cylindre")):
                        sous_mod = "sediment_cristaux"
                    else:
                        sous_mod = "anapath_frottis"
                diag_txt = " · ".join(e["diagnostics"][:2]) if e["diagnostics"] else e["titre"]
                medias_paracliniques_v2.append(
                    {
                        "id": e["id"],
                        "domaine": e["domaine_19"],
                        "sous_modalite": sous_mod,
                        "domaine_label": DOMAINE_19_LABELS[e["domaine_19"]],
                        "modalite": e["modalite"],
                        "region": e["region"],
                        "url": e["url"],
                        "titre": e["titre"],
                        "legende": e["titre"],
                        "description": diag_txt,
                        "diagnostics": e["diagnostics"],
                        "source": e["source"],
                        "credit_licence": e["source"] or e["licence"] or "Open-Access Comité 4",
                        "source_url": e["source_url"],
                        "licence": e["licence"],
                    }
                )
                domaine_counts[e["domaine_19"]] += 1

        if not paires_imagerie and normal_only_entries:
            for n_e in normal_only_entries:
                paires_imagerie.append(
                    {
                        "id": n_e["id"],
                        "pair_id": n_e["pair_id"],
                        "modalite": n_e["modalite"],
                        "domaine_19": n_e["domaine_19"],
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

        # Tri déterministe de medias_paracliniques_v2 par domaine puis id
        dom_order = {
            "medecine_nucleaire_tep": 0,
            "anapath_biopsie_frottis": 1,
            "endoscopie": 2,
            "fonctionnel_traces": 3,
        }
        medias_paracliniques_v2.sort(key=lambda m: (dom_order.get(m["domaine"], 9), m["id"]))

        if lesions_ippa:
            ssp_with_18 += 1
        if paires_imagerie or medias_paracliniques_v2:
            ssp_with_19 += 1

        total_lesions_links += len(lesions_ippa)
        total_paires_links += len(paires_imagerie)
        total_medias_v2_links += len(medias_paracliniques_v2)

        ssp_output[code] = {
            "titre": ssp_titres.get(code, ""),
            "lesions_ippa": lesions_ippa,
            "paires_imagerie": paires_imagerie,
            "medias_paracliniques_v2": medias_paracliniques_v2,
        }

    # Vérification stricte 0 SVG sur #18
    for code, block in ssp_output.items():
        for les in block["lesions_ippa"]:
            if ".svg" in str(les.get("url", "")).lower():
                raise RuntimeError(f"ERREUR BLOQUANTE : .svg détecté dans lesions_ippa de {code} ({les['id']})")

    n_cliches_avec_url_http = sum(1 for e in resolved_by_id.values() if e["url"].startswith(("https://", "media_clinique_fenetres/")))
    n_cliches_local_ref = sum(1 for e in resolved_by_id.values() if not e["url"] and e["local_ref"])
    n_cliches_avec_reperes = sum(1 for e in resolved_by_id.values() if e["reperes"])
    n_reperes_total_uniques = sum(len(e["reperes"]) for e in resolved_by_id.values())

    version_tag = "2.1.0" if cliches_ia else "2.0.0"

    output_doc = {
        "_meta": {
            "version": version_tag,
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "pont": "Chantier 2 : Comite 3 (fenetres-cliniques.js v2) <-> Comite 4 + Acquisition Realiste C2",
            "total_cliches_uniques": len(resolved_by_id),
            "cliches_historiques_comite4": len(cliches_hist),
            "cliches_chantier2_openaccess": len(cliches_c2),
            "cliches_photorealistes_ia_18": len(cliches_ia),
            "cliches_svg_schema_exclus_18": excluded_svg_18,
            "cliches_url_valide": n_cliches_avec_url_http,
            "cliches_local_ref_seule": n_cliches_local_ref,
            "cliches_avec_reperes_extraits": n_cliches_avec_reperes,
            "reperes_uniques_extraits": n_reperes_total_uniques,
            "total_ssp_couverts": len(ssp_output),
            "ssp_couverts_18_lesions": ssp_with_18,
            "ssp_couverts_19_paraclinique": ssp_with_19,
            "liens_lesions_ippa": total_lesions_links,
            "liens_paires_imagerie": total_paires_links,
            "liens_paires_annotees": total_paires_annotees,
            "liens_medias_paracliniques_v2": total_medias_v2_links,
            "repartition_medias_v2": dict(domaine_counts),
        },
        "ssp": ssp_output,
    }

    serialized = json.dumps(output_doc, ensure_ascii=False, separators=(",", ":"))
    if "git:HEAD:" in serialized:
        raise RuntimeError("ERREUR BLOQUANTE : chaîne `git:HEAD:` détectée dans imagerie_ssp_index.json !")

    OUTPUT_PATH.write_text(serialized, encoding="utf-8")
    size_kb = OUTPUT_PATH.stat().st_size / 1024.0
    print(
        f"[OK] {OUTPUT_PATH.name} v{version_tag} généré ({size_kb:.1f} Ko) :\n"
        f"  - SSP couverts : {len(ssp_output)}/248 (#18 lésions réelles = {ssp_with_18}/248, #19 paraclinique = {ssp_with_19}/248)\n"
        f"  - Clichés uniques : {len(resolved_by_id)} (C4={len(cliches_hist)}, C2-OA={len(cliches_c2)}, IA-18={len(cliches_ia)}, SVG/schémas exclus #18={excluded_svg_18})\n"
        f"  - Liens #18 lesions_ippa : {total_lesions_links} (0 SVG)\n"
        f"  - Liens #19 paires_imagerie : {total_paires_links} (dont {total_paires_annotees} annotées)\n"
        f"  - Liens #19 medias_paracliniques_v2 : {total_medias_v2_links} {dict(domaine_counts)}\n"
        f"  - 0 git:HEAD: garanti."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
