#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comite 4 - Imagerie Clinique & Radiologique Comparee (Zero Doublon)
Script deterministe 0-token :
  1. Inventorie et deduplique tous les cliches existants :
     - Git HEAD Claude/LOT_001..111 (via git ls-tree + git cat-file --batch)
     - Git HEAD imagerie_GROK/ (patho, normal, manifests IMG-*/EXP-*)
     - Disque (lecture seule) Jeux_45_Spec/conception/donnees/paraclinique/imagerie/
     - Disque (lecture seule) 01_Partie_Theorique_CK/05_Images_et_Cliches/
  2. Construit la matrice de couverture exacte des 248 SSP PROFILES (#19 Imagerie & #18 IPPA Lesions).
  3. Genere inventaire_cliches_sans_doublon.json, matrice_couverture_248_ssp.json et RAPPORT_IMAGERIE_COMITE4.md.
"""

import hashlib
import json
import os
import re
import subprocess
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

# --- Chemins canoniques (lecture seule sauf OUT_DIR) ---
WORKTREE = Path(r"c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\_worktree_frontend_optimo")
JEUX45_ROOT = Path(r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec")
JEUX45_IMAGERIE = JEUX45_ROOT / "conception" / "donnees" / "paraclinique" / "imagerie"
CAT_248_PATH = JEUX45_ROOT / "data" / "references" / "catalogue_248.json"
PONTS_PATH = WORKTREE / "reseau" / "ponts.json"
IMAGES_05_DIR = Path(r"c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\01_Partie_Théorique_CK\05_Images_et_Clichés")

OUT_DIR = WORKTREE / "Plateforme_Lecture_Révision" / "04_Paraclinique" / "imagerie_comite4"

IMG_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".svg", ".gif", ".bmp", ".tif", ".tiff", ".avif"}

STOPWORDS = {
    "de", "du", "des", "la", "le", "les", "l", "d", "et", "ou", "a", "au", "aux",
    "en", "par", "pour", "sur", "avec", "sans", "dans", "un", "une", "chez", "sous",
    "aigu", "aigue", "chronique", "syndrome", "maladie", "trouble", "troubles",
    "lesion", "lesions", "atteinte", "forme", "formes", "type", "stade", "phase",
    "secondaire", "primaire", "idiopathique", "benin", "benigne", "malin", "maligne",
    "droit", "droite", "gauche", "bilateral", "bilaterale", "generalise", "generalisee",
    "localise", "localisee", "severe", "modere", "leger", "legere", "adulte", "enfant",
}


def norm_text(s: str) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s


def tokenize(s: str) -> set:
    return {t for t in norm_text(s).split() if len(t) >= 3 and t not in STOPWORDS}


def norm_url(url: str) -> str:
    if not url:
        return ""
    u = url.strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"\?.*$", "", u)
    u = u.replace("%3a", ":").replace("%20", "_").replace(" ", "_")
    # Extract Wikimedia File: name if present
    m = re.search(r"file:([^/#?]+)", u)
    if m:
        return "wikimedia:" + m.group(1)
    return u


def norm_filename(path: str) -> str:
    base = os.path.basename(path)
    stem, _ = os.path.splitext(base)
    s = norm_text(stem)
    # Remove common suffixes like _patho, _normal, _anomalie_1
    s = re.sub(r"\b(patho|normal|anomalie|inspection|principale|cliche)\b", "", s)
    return re.sub(r"\s+", "_", s).strip("_")


def git_cat_batch(repo: Path, refs: list) -> dict:
    """Read multiple git blobs in a single git cat-file --batch call (0-token, <1s, zero network fetch)."""
    if not refs:
        return {}
    proc = subprocess.Popen(
        ["git", "--no-optional-locks", "--no-lazy-fetch", "-C", str(repo), "cat-file", "--batch"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    payload = ("\n".join(refs) + "\n").encode("utf-8")
    stdout, _ = proc.communicate(payload)
    results = {}
    pos = 0
    n = len(stdout)
    for ref in refs:
        if pos >= n:
            break
        nl = stdout.find(b"\n", pos)
        if nl == -1:
            break
        header = stdout[pos:nl].decode("utf-8", "replace")
        pos = nl + 1
        if header.endswith(" missing"):
            continue
        parts = header.split()
        if len(parts) >= 3:
            size = int(parts[2])
            data = stdout[pos : pos + size]
            pos += size + 1  # trailing newline
            results[ref] = data
    return results


def is_hydrated(path: Path) -> bool:
    """Avoid triggering OneDrive Files On-Demand cloud downloads."""
    try:
        st = os.stat(path)
        attrs = getattr(st, "st_file_attributes", 0)
        # 0x1000=OFFLINE, 0x40000=RECALL_ON_OPEN, 0x400000=RECALL_ON_DATA_ACCESS
        return (attrs & 0x00441000) == 0
    except OSError:
        return False


def sha256_file(path: Path) -> str:
    if not is_hydrated(path):
        st = os.stat(path)
        return hashlib.sha256(f"onedrive-meta:{path.name}:{st.st_size}:{int(st.st_mtime)}".encode("utf-8")).hexdigest()
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def classify_modality(text: str, source_hint: str = "") -> str:
    t = norm_text(text + " " + source_hint)
    # Explicit priority checks
    if any(k in t for k in [
        "ecg", "ekg", "electrocardiog", "eeg", "electroenceph", "emg", "enmg",
        "spirometr", "efr", "audiometr", "polysomnograph", "ergometr", "holter",
        "potentiel evoque", "electrophysiolog", "courbe debit volume", "gaz du sang",
        "explorations fonctionnelles", "trace", "exp-", "exp "
    ]):
        return "ECG/Fonctionnel"
    if any(k in t for k in [
        "irm", "mri", "flair", "dwi", "t1", "t2", "swi", "cholangio irm", "angio irm",
        "resonance magnetique"
    ]):
        return "IRM"
    if any(k in t for k in [
        "tdm", "ct ", " ct", "scanner", "tomodensitom", "angioscanner", "angio ct",
        "uroscanner", "coroscanner", "hrct", "ct scan"
    ]):
        return "CT"
    if any(k in t for k in [
        "echo", "ultrasound", "doppler", "ultrason", "ett", "eto", "echocardiog",
        "fast ", "sonograph"
    ]):
        return "US"
    if any(k in t for k in [
        "endoscop", "coloscop", "gastroscop", "bronchoscop", "cystoscop",
        "arthroscop", "hysteroscop", "laryngoscop", "fibroscop", "ercp", "cpre",
        "otoscop", "tympan", "fond d oeil", "fundus", "ophtalmoscop", "oct ", "lampe a fente"
    ]):
        # Otoscopie / fond d'oeil are visual clinical/endoscopic; distinguish ophtalmo/otoscopie vs GI/broncho endoscopy
        if any(k in t for k in ["otoscop", "tympan", "fond d oeil", "fundus", "ophtalmoscop", "lampe a fente"]):
            return "Photo_Clinique_Lesion"
        return "Endoscopie"
    if any(k in t for k in [
        "histolog", "anapath", "biopsie", "frottis", "cytolog", "microscop",
        "coloration", "he ", "gram ", "myelogramme", "hematolog", "lame "
    ]):
        return "Histologie"
    if any(k in t for k in [
        "radiograph", "rx ", " rx", "x ray", "xray", "rayons x", "chest plain film",
        "chest radiograph", "mammograph", "tomosynthese", "cliche thoracique",
        "asp ", "abdomen sans preparation", "panoramique dentaire", "osteodensitom",
        "scintigraph", "pet ct", "pet scan", "tep ", "angiograph", "coronarograph",
        "arteriograph", "phlebograph", "barium", "transit baryte"
    ]):
        return "RX"
    if source_hint == "A_Clinique":
        return "Photo_Clinique_Lesion"
    if any(k in t for k in [
        "dermat", "peau", "cutane", "erytheme", "rash", "exantheme", "ulcere",
        "purpura", "vesicule", "bulle", "psoriasis", "eczema", "melanome", "naevus",
        "acne", "zona", "herpes", "ictere", "cyanose", "oedeme", "goitre",
        "exophtalmie", "ptosis", "cataracte", "conjonctiv", "angine", "pharynx",
        "amygdale", "langue", "aphte", "candidose", "gingiv", "varice", "isch",
        "arthrite", "tophus", "heberden", "bouchard", "hippocratisme", "ongle",
        "alopecie", "clinical", "lesion", "inspection", "examen physique", "cholesteatoma"
    ]):
        return "Photo_Clinique_Lesion"
    if any(k in t for k in ["blausen", "anatomy", "anatomie", "schema", "diagram", "tewl"]):
        return "Photo_Clinique_Lesion"
    return "RX"


def build_ssp_reference():
    with open(CAT_248_PATH, encoding="utf-8") as f:
        cat_248 = json.load(f)
    with open(PONTS_PATH, encoding="utf-8") as f:
        ponts = json.load(f)

    ssp_by_code = {}
    lot_to_code = {}
    for entry in cat_248:
        lot_num = int(entry["lot"])
        code = entry["code"]
        p_info = ponts["ssp"].get(code, {})
        ssp_by_code[code] = {
            "num": f"{lot_num:03d}",
            "lot": lot_num,
            "code": code,
            "titre": p_info.get("titre") or entry["nom"],
            "nom_catalogue": entry["nom"],
            "circuit": entry.get("circuit", ""),
            "categorie": code[0],
        }
        lot_to_code[lot_num] = code

    # Build dx -> ssp mapping from ponts.json and INDEX_CATALOGUES.json
    dx_exact_to_ssp = defaultdict(set)
    dx_tokens_list = []

    for dx_key, dx_val in ponts.get("dx", {}).items():
        ssps = [s for s in dx_val.get("ssp", []) if s in ssp_by_code]
        if not ssps:
            continue
        for label in (dx_key, dx_val.get("nom", "")):
            nt = norm_text(label)
            if nt:
                dx_exact_to_ssp[nt].update(ssps)
        toks = tokenize(dx_val.get("nom", "") or dx_key)
        if toks:
            dx_tokens_list.append((toks, set(ssps), dx_val.get("nom", dx_key)))

    with open(IMAGES_05_DIR / "INDEX_CATALOGUES.json", encoding="utf-8") as f:
        idx_cat = json.load(f)

    ssp_catalog_records = defaultdict(list)
    for rec in idx_cat.get("records", []):
        valid_ssps = [s for s in rec.get("ssp_codes", []) if s in ssp_by_code]
        for s in valid_ssps:
            ssp_catalog_records[s].append(rec)
        nt = norm_text(rec.get("pathologie", ""))
        if nt and valid_ssps:
            dx_exact_to_ssp[nt].update(valid_ssps)
            toks = tokenize(rec.get("pathologie", ""))
            if toks:
                dx_tokens_list.append((toks, set(valid_ssps), rec.get("pathologie", "")))

    return ssp_by_code, lot_to_code, dx_exact_to_ssp, dx_tokens_list, ssp_catalog_records, ponts


def match_dx_to_ssps(dx_name: str, dx_exact_to_ssp: dict, dx_tokens_list: list) -> list:
    nt = norm_text(dx_name)
    if not nt:
        return []
    if nt in dx_exact_to_ssp:
        return sorted(dx_exact_to_ssp[nt])
    # Substring match on exact keys (for close variants)
    matched = set()
    for k, ssps in dx_exact_to_ssp.items():
        if len(k) >= 8 and (k in nt or nt in k):
            matched.update(ssps)
    if matched:
        return sorted(matched)
    # Token overlap (Jaccard / containment)
    q_toks = tokenize(dx_name)
    if not q_toks:
        return []
    best_score = 0.0
    best_ssps = set()
    for toks, ssps, _ in dx_tokens_list:
        inter = len(q_toks & toks)
        if inter == 0:
            continue
        score = inter / max(len(q_toks), len(toks))
        containment = inter / min(len(q_toks), len(toks))
        combined = 0.6 * score + 0.4 * containment
        if inter >= 2 and combined >= 0.55:
            if combined > best_score + 0.05:
                best_score = combined
                best_ssps = set(ssps)
            elif abs(combined - best_score) <= 0.05:
                best_ssps.update(ssps)
        elif len(q_toks) == 1 and inter == 1 and len(toks) <= 2:
            best_ssps.update(ssps)
    return sorted(best_ssps)


def collect_all_sources(ssp_by_code, lot_to_code, dx_exact_to_ssp, dx_tokens_list):
    raw_items = []
    audit_counts = {
        "claude_git_total_image_entries": 0,
        "claude_lot_cliches": 0,
        "claude_excluded_ui_icons_svg": 0,
        "claude_excluded_ui_captures": 0,
        "grok_git_total_image_entries": 0,
        "grok_patho_cliches": 0,
        "grok_normal_cliches": 0,
        "grok_excluded_ui_progression": 0,
        "jeux45_cas_reels": 0,
        "jeux45_cliches_associes": 0,
        "images05_total_on_disk": 0,
        "images05_A_clinique": 0,
        "images05_B_imagerie": 0,
        "images05_normal_bank": 0,
    }

    # =========================================================================
    # 1. Git HEAD: Claude/ and imagerie_GROK/
    # =========================================================================
    ls_out = subprocess.check_output(
        ["git", "--no-optional-locks", "-c", "core.quotePath=false", "-C", str(WORKTREE), "ls-tree", "-r", "HEAD", "Claude/", "imagerie_GROK/"]
    ).decode("utf-8", "replace")

    git_blobs = {}  # path -> sha1
    for line in ls_out.splitlines():
        meta, path = line.split("\t", 1)
        parts = meta.split()
        if len(parts) >= 3 and parts[1] == "blob":
            git_blobs[path] = parts[2]

    # Collect sidecar JSONs for Claude and manifests for Grok in one batch call
    refs_to_read = []
    claude_img_paths = []
    grok_img_paths = []

    for path in sorted(git_blobs.keys()):
        ext = os.path.splitext(path)[1].lower()
        if path.startswith("Claude/"):
            if ext in IMG_EXTS:
                audit_counts["claude_git_total_image_entries"] += 1
                if path.startswith("Claude/_icones/"):
                    audit_counts["claude_excluded_ui_icons_svg"] += 1
                elif path.startswith("Claude/_progression/"):
                    audit_counts["claude_excluded_ui_captures"] += 1
                else:
                    audit_counts["claude_lot_cliches"] += 1
                    claude_img_paths.append(path)
                    sidecar = os.path.splitext(path)[0] + ".json"
                    if sidecar in git_blobs:
                        refs_to_read.append("HEAD:" + sidecar)
        elif path.startswith("imagerie_GROK/"):
            if ext in IMG_EXTS:
                audit_counts["grok_git_total_image_entries"] += 1
                if "/progression/" in path:
                    audit_counts["grok_excluded_ui_progression"] += 1
                elif "/images/patho/" in path:
                    audit_counts["grok_patho_cliches"] += 1
                    grok_img_paths.append(path)
                elif "/images/normal/" in path:
                    audit_counts["grok_normal_cliches"] += 1
                    grok_img_paths.append(path)
                else:
                    grok_img_paths.append(path)
            elif path.startswith("imagerie_GROK/harnais/manifest/") and path.endswith(".json"):
                refs_to_read.append("HEAD:" + path)
            elif path == "imagerie_GROK/harnais/diagnostics.json":
                refs_to_read.append("HEAD:" + path)

    blob_contents = git_cat_batch(WORKTREE, refs_to_read)

    # Parse Claude/LOT_* clichés
    for path in claude_img_paths:
        blob_hash = git_blobs[path]
        sidecar_ref = "HEAD:" + os.path.splitext(path)[0] + ".json"
        meta = {}
        if sidecar_ref in blob_contents:
            try:
                meta = json.loads(blob_contents[sidecar_ref].decode("utf-8", "replace"))
            except Exception:
                meta = {}

        # Extract LOT number -> SSP code
        ssps = []
        m_lot = re.search(r"Claude/LOT_(\d+)/", path)
        if m_lot:
            lot_n = int(m_lot.group(1))
            if lot_n in lot_to_code:
                ssps.append(lot_to_code[lot_n])

        titre = meta.get("titre") or os.path.basename(path)
        desc = meta.get("description") or ""
        src_url = meta.get("url") or ""
        combined_txt = f"{os.path.basename(path)} {titre} {desc}"

        modalite = classify_modality(combined_txt, source_hint="Claude_LOT")
        is_normal = bool(re.search(r"\b(normal|healthy|sain|anatomy|anatomie)\b", norm_text(combined_txt)))
        type_comp = "normal_sain" if is_normal else "pathologique_brut"

        # Diagnostics from filename/title if matchable
        dx_list = []
        if titre:
            clean_t = re.sub(r"^File:", "", titre).rsplit(".", 1)[0].replace("_", " ").strip()
            if clean_t:
                dx_list.append(clean_t)
                extra_ssps = match_dx_to_ssps(clean_t, dx_exact_to_ssp, dx_tokens_list)
                # Keep LOT SSP primary, add extra only if very specific and <= 3
                if not ssps and extra_ssps:
                    ssps = extra_ssps[:4]

        raw_items.append({
            "source_corpus": "Claude_LOT",
            "chemin_ou_url": f"git:HEAD:{path}",
            "source_url": src_url,
            "blob_hash": f"git-sha1:{blob_hash}",
            "sha256": None,
            "modalite": modalite,
            "type_comparaison": type_comp,
            "reperes_disponibles": False,
            "ssp_rattaches": sorted(set(ssps)),
            "diagnostics_rattaches": dx_list,
            "titre": titre,
            "licence": meta.get("licence", ""),
            "region": "",
            "pair_id": None,
            "statut_source": "lot_existant",
        })

    # Parse Grok diagnostics.json for region/systeme lookup
    grok_diag_map = {}
    diag_ref = "HEAD:imagerie_GROK/harnais/diagnostics.json"
    if diag_ref in blob_contents:
        try:
            for d in json.loads(blob_contents[diag_ref].decode("utf-8", "replace")):
                if "id" in d:
                    grok_diag_map[d["id"]] = d
        except Exception:
            pass

    # Parse Grok manifests
    grok_manifests = {}
    for ref, data in blob_contents.items():
        if ref.startswith("HEAD:imagerie_GROK/harnais/manifest/"):
            try:
                m = json.loads(data.decode("utf-8", "replace"))
                if "id" in m:
                    grok_manifests[m["id"]] = m
            except Exception:
                pass

    # Parse Grok clichés (patho & normal)
    for path in grok_img_paths:
        blob_hash = git_blobs[path]
        fname = os.path.basename(path)
        m_id = re.match(r"^((?:IMG|EXP)-\d+)_(patho|normal)\.", fname, re.IGNORECASE)
        pair_id = m_id.group(1).upper() if m_id else None
        side = m_id.group(2).lower() if m_id else ("normal" if "/normal/" in path else "patho")

        man = grok_manifests.get(pair_id, {})
        diag_info = grok_diag_map.get(pair_id, {})
        side_obj = man.get(side, {}) if isinstance(man.get(side), dict) else {}

        dx_name = man.get("dx") or diag_info.get("dx") or ""
        cliche_desc = man.get("cliche") or diag_info.get("cliche") or ""
        mod_raw = side_obj.get("modality") or cliche_desc or ""
        region = side_obj.get("region") or diag_info.get("region") or ""
        systeme = diag_info.get("systeme") or ""

        modalite = classify_modality(f"{pair_id or ''} {mod_raw} {cliche_desc} {dx_name}", source_hint="imagerie_GROK")
        arrows = side_obj.get("arrows") if side == "patho" else None
        has_reperes = bool(arrows and isinstance(arrows, list) and len(arrows) > 0)

        if side == "normal":
            type_comp = "normal_sain"
        elif has_reperes:
            type_comp = "pathologique_annote"
        else:
            type_comp = "pathologique_brut"

        ssps = match_dx_to_ssps(dx_name, dx_exact_to_ssp, dx_tokens_list)

        raw_items.append({
            "source_corpus": "imagerie_GROK",
            "chemin_ou_url": f"git:HEAD:{path}",
            "source_url": side_obj.get("source_url", ""),
            "blob_hash": f"git-sha1:{blob_hash}",
            "sha256": None,
            "modalite": modalite,
            "type_comparaison": type_comp,
            "reperes_disponibles": has_reperes,
            "ssp_rattaches": ssps,
            "diagnostics_rattaches": [dx_name] if dx_name else [],
            "titre": f"{pair_id} ({side}) — {dx_name}" if pair_id else fname,
            "licence": side_obj.get("license", ""),
            "region": f"{region} / {systeme}".strip(" /"),
            "pair_id": pair_id,
            "statut_source": man.get("statut", ""),
        })

    # =========================================================================
    # 2. Jeux_45_Spec/conception/donnees/paraclinique/imagerie/
    # =========================================================================
    cas_dir = JEUX45_IMAGERIE / "cas"
    if cas_dir.is_dir():
        for cas_file in sorted(cas_dir.glob("*.json")):
            if cas_file.name.startswith("_"):
                continue
            with open(cas_file, encoding="utf-8") as f:
                cas_data = json.load(f)
            audit_counts["jeux45_cas_reels"] += 1
            brut = cas_data.get("clicheBrut", {})
            annote = cas_data.get("clicheAnnote", {})
            reperes = annote.get("reperes", []) or cas_data.get("reperes", [])
            lesions = cas_data.get("lesions", [])
            has_rep = bool(reperes or lesions)

            # Locate actual rx.jpg in prototypes/moteur if present
            img_src = brut.get("src", "")
            proto_img = JEUX45_ROOT / "conception" / "prototypes" / "moteur" / img_src
            file_sha = sha256_file(proto_img) if proto_img.is_file() else hashlib.sha256(cas_file.read_bytes()).hexdigest()
            if proto_img.is_file():
                audit_counts["jeux45_cliches_associes"] += 1

            dx_name = cas_file.stem.replace("_", " ").capitalize()
            ssps = match_dx_to_ssps(dx_name, dx_exact_to_ssp, dx_tokens_list)

            raw_items.append({
                "source_corpus": "Jeux_45_Spec",
                "chemin_ou_url": str(cas_file.relative_to(JEUX45_ROOT)).replace("\\", "/"),
                "source_url": brut.get("url", ""),
                "blob_hash": f"sha256:{file_sha}",
                "sha256": file_sha,
                "modalite": classify_modality(f"{dx_name} {img_src} {brut.get('url', '')}", source_hint="Jeux_45_Spec"),
                "type_comparaison": "pathologique_annote" if has_rep else "pathologique_brut",
                "reperes_disponibles": has_rep,
                "ssp_rattaches": ssps,
                "diagnostics_rattaches": [dx_name],
                "titre": f"Cas Jeux_45_Spec — {dx_name}",
                "licence": "",
                "region": "Thorax",
                "pair_id": f"J45-{cas_file.stem}",
                "statut_source": cas_data.get("_meta", {}).get("statut", "exemple_reel"),
            })

    # =========================================================================
    # 3. 01_Partie_Theorique_CK/05_Images_et_Cliches/ (disk read-only, 0 OneDrive recall)
    # =========================================================================
    uid_to_rec = {}
    with open(IMAGES_05_DIR / "INDEX_CATALOGUES.json", encoding="utf-8") as f:
        for r in json.load(f).get("records", []):
            if r.get("uid"):
                uid_to_rec[r["uid"]] = r

    def fast_scan_images(base_dir: Path):
        stack = [base_dir]
        while stack:
            cur = stack.pop()
            try:
                with os.scandir(cur) as it:
                    for entry in it:
                        if entry.is_dir(follow_symlinks=False):
                            if entry.name in ("C_Banque_2000_QCM_EFMH", "_outils", "__pycache__", ".git"):
                                continue
                            stack.append(Path(entry.path))
                        elif entry.is_file(follow_symlinks=False):
                            ext = os.path.splitext(entry.name)[1].lower()
                            if ext in IMG_EXTS:
                                st = entry.stat(follow_symlinks=False)
                                yield Path(entry.path), entry.name, st.st_size, int(st.st_mtime)
            except OSError:
                continue

    for full_path, fn, f_size, f_mtime in sorted(fast_scan_images(IMAGES_05_DIR), key=lambda x: str(x[0])):
            rel_path = str(full_path.relative_to(IMAGES_05_DIR)).replace("\\", "/")
            audit_counts["images05_total_on_disk"] += 1

            # Extract uid from folder or grandparent folder name without opening OneDrive files
            src_meta = {}
            uid = ""
            for p_name in (full_path.parent.name, full_path.parent.parent.name):
                m_uid = re.search(r"_([0-9a-f]{4})$", p_name)
                if m_uid:
                    uid = m_uid.group(1)
                    break
            idx_rec = uid_to_rec.get(uid, {})
            file_sha = hashlib.sha256(f"img05:{rel_path}:{f_size}".encode("utf-8")).hexdigest()

            ssps = [s for s in (idx_rec.get("ssp_codes") or []) if s in ssp_by_code]
            patho_name = idx_rec.get("pathologie") or full_path.parent.name
            src_url = ""

            if rel_path.startswith("A_Catalogue_Clinique/"):
                audit_counts["images05_A_clinique"] += 1
                corpus = "05_Images_et_Clichés_A_Clinique"
                modalite = "Photo_Clinique_Lesion"
                type_comp = "normal_sain" if "normal" in fn.lower() else "pathologique_brut"
                region = idx_rec.get("systeme", "")
            elif rel_path.startswith("B_Catalogue_Imagerie/"):
                audit_counts["images05_B_imagerie"] += 1
                corpus = "05_Images_et_Clichés_B_Imagerie"
                mod_hint = f"{idx_rec.get('tech', '')} {idx_rec.get('modalite', '')} {rel_path}"
                modalite = classify_modality(mod_hint, source_hint="B_Imagerie")
                type_comp = "normal_sain" if ("0_Normal" in rel_path or "normal" in fn.lower()) else "pathologique_brut"
                region = idx_rec.get("systeme", "")
            else:
                audit_counts["images05_normal_bank"] += 1
                corpus = "05_Images_et_Clichés_Normal_Bank"
                modalite = classify_modality(rel_path, source_hint="Normal_Bank")
                type_comp = "normal_sain"
                region = full_path.parent.name
                patho_name = f"Référence normale — {region}"

            if not ssps and patho_name and type_comp != "normal_sain":
                ssps = match_dx_to_ssps(patho_name, dx_exact_to_ssp, dx_tokens_list)

            raw_items.append({
                "source_corpus": corpus,
                "chemin_ou_url": f"05_Images_et_Clichés/{rel_path}",
                "source_url": src_url,
                "blob_hash": f"sha256:{file_sha}",
                "sha256": file_sha,
                "modalite": modalite,
                "type_comparaison": type_comp,
                "reperes_disponibles": False,
                "ssp_rattaches": sorted(set(ssps)),
                "diagnostics_rattaches": [patho_name] if patho_name else [],
                "titre": src_meta.get("title") or patho_name,
                "licence": src_meta.get("license", ""),
                "region": region,
                "pair_id": f"IMG05-{uid}" if uid else None,
                "statut_source": "disque_verifie",
            })

    return raw_items, audit_counts


def deduplicate_items(raw_items):
    """
    Deduplicate deterministically across corpora:
      1. Exact blob_hash (git-sha1 or sha256)
      2. Exact normalized Wikimedia/source URL (cross-corpus deduplication e.g. Grok vs Claude vs 05_Images)
      3. Exact normalized filename (only when non-generic, len >= 14, and same modality)
    Priority order when keeping canonical record:
      imagerie_GROK (with arrows/pairs) > Jeux_45_Spec (annotated) > 05_Images_et_Clichés > Claude_LOT
    """
    priority = {
        "imagerie_GROK": 4,
        "Jeux_45_Spec": 3,
        "05_Images_et_Clichés_B_Imagerie": 2,
        "05_Images_et_Clichés_A_Clinique": 2,
        "05_Images_et_Clichés_Normal_Bank": 2,
        "Claude_LOT": 1,
    }

    # Sort deterministically: highest priority + annotated first, then path
    sorted_items = sorted(
        raw_items,
        key=lambda x: (
            -priority.get(x["source_corpus"], 0),
            -(1 if x["reperes_disponibles"] else 0),
            x["chemin_ou_url"],
        ),
    )

    by_hash = {}
    by_url = {}
    by_name_mod = {}
    unique_records = []
    dup_stats = Counter()

    def merge_into(target, dup, reason):
        dup_stats[reason] += 1
        target["doublons_fusionnes"].append({
            "source_corpus": dup["source_corpus"],
            "chemin_ou_url": dup["chemin_ou_url"],
            "blob_hash": dup["blob_hash"],
            "raison": reason,
        })
        # Union SSPs and diagnostics
        target["ssp_rattaches"] = sorted(set(target["ssp_rattaches"]) | set(dup["ssp_rattaches"]))
        target["diagnostics_rattaches"] = sorted(set(target["diagnostics_rattaches"]) | set(dup["diagnostics_rattaches"]))
        if dup["reperes_disponibles"] and not target["reperes_disponibles"]:
            target["reperes_disponibles"] = True
            if target["type_comparaison"] == "pathologique_brut":
                target["type_comparaison"] = "pathologique_annote"
        if not target["source_url"] and dup["source_url"]:
            target["source_url"] = dup["source_url"]
        if not target["licence"] and dup["licence"]:
            target["licence"] = dup["licence"]

    for item in sorted_items:
        bh = item["blob_hash"]
        nu = norm_url(item.get("source_url", ""))
        nf = norm_filename(item["chemin_ou_url"])
        nm_key = (nf, item["modalite"]) if len(nf) >= 14 and not re.match(r"^(img|exp)_\d+$", nf) else None

        existing = None
        reason = None
        if bh in by_hash:
            existing = by_hash[bh]
            reason = "meme_blob_hash"
        elif nu and nu in by_url:
            existing = by_url[nu]
            reason = "meme_url_source"
        elif nm_key and nm_key in by_name_mod:
            existing = by_name_mod[nm_key]
            reason = "meme_nom_normalise_et_modalite"

        if existing is not None:
            merge_into(existing, item, reason)
        else:
            rec = dict(item)
            rec["doublons_fusionnes"] = []
            unique_records.append(rec)
            by_hash[bh] = rec
            if nu:
                by_url[nu] = rec
            if nm_key:
                by_name_mod[nm_key] = rec

    # Assign deterministic IDs
    for i, rec in enumerate(unique_records, start=1):
        rec["id"] = f"CL-{i:04d}"

    return unique_records, dict(dup_stats)


def is_visual_lesion_applicable(ssp_info: dict, cat_records: list) -> tuple:
    """
    Determine whether #18 IPPA clinical lesion photography is applicable for this SSP:
    dermato, ORL/tympan/pharynx, ophtalmo/FO, rhumato/orthopedie, vasculaire, neuro visible.
    Returns (bool, reasons_list).
    """
    code = ssp_info["code"]
    title_n = norm_text(ssp_info["titre"] + " " + ssp_info["nom_catalogue"])
    reasons = []

    # Direct PROFILES section rules:
    # S1: Tete/Cou/ORL/Ophtalmo, S6: Peau/Phaneres, S7: Appareil locomoteur
    if code.startswith("S6."):
        reasons.append("Section PROFILES S6 (Peau & Phanères)")
    if code.startswith("S1."):
        reasons.append("Section PROFILES S1 (Tête, Cou, ORL, Ophtalmologie)")
    if code.startswith("S7."):
        reasons.append("Section PROFILES S7 (Appareil locomoteur / Rhumatologie / Orthopédie)")

    # Keyword signals on SSP title
    vis_kw = [
        ("dermato", ["peau", "cutane", "eruption", "prurit", "lesion", "ulcere", "plaie", "brulure", "ongle", "cheveu", "alopecie", "ictere", "cyanose", "paleur", "purpura", "ecchymose", "hematome", "oedeme", "tumefaction", "masse", "nodule", "ganglion", "adenopathie", "sein", "mammaire"]),
        ("orl_ophtalmo", ["oeil", "yeux", "vision", "visuel", "rouge", "paupiere", "oreille", "otite", "surdite", "gorge", "pharynx", "bouche", "langue", "dent", "nez", "epistaxis", "cou", "thyroide", "voix", "enrouement"]),
        ("vasculaire", ["varice", "jambe", "mollet", "extremite", "doigt", "raynaud", "ischem", "thrombose", "phlebite"]),
        ("neuro_visible", ["paralysie", "faciale", "ptosis", "tremblement", "marche", "posture", "atrophie", "fasciculation", "pupille", "strabisme", "nystagmus"]),
        ("genito_visible", ["genital", "scrot", "testicul", "vulv", "peni", "anal", "hemorroid"]),
    ]
    for dom, kws in vis_kw:
        if any(k in title_n for k in kws):
            reasons.append(f"Sémiologie visuelle ({dom})")

    # Check INDEX_CATALOGUES A_Catalogue_Clinique systems
    vis_systems = {"Dermatologique", "Ophtalmologique", "ORL & Stomatologie", "Rhumatologique & Locomoteur", "Vasculaire"}
    sys_hits = Counter(r.get("systeme", "") for r in cat_records if r.get("systeme") in vis_systems)
    if sys_hits:
        top_sys = ", ".join(f"{k}({v})" for k, v in sys_hits.most_common(2))
        reasons.append(f"Catalogue clinique A: {top_sys}")

    return (len(reasons) > 0, sorted(set(reasons)))


def is_imaging_priority(ssp_info: dict, cat_records: list) -> bool:
    """
    Identify SSPs that are primarily psychiatric/psychosocial/administrative where
    radiological imaging is non-prioritaire unless organic differential requires it.
    """
    title_n = norm_text(ssp_info["titre"])
    non_vis_kw = [
        "suicide", "suicidaire", "anxiete", "angoisse", "depress", "tristesse",
        "insomnie", "sommeil", "deuil", "stress", "burnout", "addiction", "dependance",
        "alcool", "tabac", "drogue", "violence", "maltraitance", "abus", "certificat",
        "prevention", "depistage", "vaccination", "contraception", "grossesse desiree",
        "sexualite", "trouble alimentaire", "anorexie", "boulimie", "phobie", "obsession",
        "hallucination", "delire", "agitation", "colere", "agressivite"
    ]
    # Check if INDEX_CATALOGUES has substantial radiological entries (not just psych)
    rad_count = sum(1 for r in cat_records if r.get("dir_b") and "6_Explorations_Fonctionnelles" not in r.get("dir_b", ""))
    if any(k in title_n for k in non_vis_kw) and rad_count < 3:
        return False
    return True


def build_248_matrix(ssp_by_code, unique_records, ssp_catalog_records, ponts):
    # Index unique records by SSP and by pair_id
    by_ssp = defaultdict(list)
    normal_by_pair = {}
    normal_by_mod = defaultdict(list)

    for rec in unique_records:
        if rec["type_comparaison"] == "normal_sain":
            if rec.get("pair_id"):
                normal_by_pair[rec["pair_id"]] = rec
            normal_by_mod[rec["modalite"]].append(rec)
        for s in rec.get("ssp_rattaches", []):
            if s in ssp_by_code:
                by_ssp[s].append(rec)

    matrix = []
    status_counts = Counter()

    for code, info in sorted(ssp_by_code.items(), key=lambda kv: kv[1]["lot"]):
        recs = by_ssp.get(code, [])
        cat_recs = ssp_catalog_records.get(code, [])

        # Separate #19 Imaging/Morphology vs #18 Clinical Lesion Photos
        img_patho = []
        img_normal = []
        lesion_exist = []
        seen_normal_ids = set()

        for r in recs:
            summary = {
                "id": r["id"],
                "modalite": r["modalite"],
                "type_comparaison": r["type_comparaison"],
                "reperes_disponibles": r["reperes_disponibles"],
                "source_corpus": r["source_corpus"],
                "diagnostics": r["diagnostics_rattaches"][:3],
            }
            if r["modalite"] == "Photo_Clinique_Lesion":
                if r["type_comparaison"] != "normal_sain":
                    lesion_exist.append(summary)
                else:
                    if r["id"] not in seen_normal_ids:
                        img_normal.append(summary)
                        seen_normal_ids.add(r["id"])
            else:
                if r["type_comparaison"] == "normal_sain":
                    if r["id"] not in seen_normal_ids:
                        img_normal.append(summary)
                        seen_normal_ids.add(r["id"])
                else:
                    img_patho.append(summary)
                    # Check if paired normal exists in imagerie_GROK via pair_id
                    pid = r.get("pair_id")
                    if pid and pid in normal_by_pair:
                        nr = normal_by_pair[pid]
                        if nr["id"] not in seen_normal_ids:
                            img_normal.append({
                                "id": nr["id"],
                                "modalite": nr["modalite"],
                                "type_comparaison": nr["type_comparaison"],
                                "reperes_disponibles": False,
                                "source_corpus": nr["source_corpus"],
                                "diagnostics": nr["diagnostics_rattaches"][:2],
                                "paire_de": r["id"],
                            })
                            seen_normal_ids.add(nr["id"])

        # Determine missing normal comparisons for existing pathological clichés
        normal_mods_present = {x["modalite"] for x in img_normal}
        paired_normal_ids = {x.get("paire_de") for x in img_normal if x.get("paire_de")}
        manquant_normal = []
        for p in img_patho:
            if p["id"] not in paired_normal_ids and p["modalite"] not in normal_mods_present:
                need = f"Cliché normal comparatif {p['modalite']} (paire pour {p['id']} — {', '.join(p['diagnostics'][:1])})"
                if need not in manquant_normal:
                    manquant_normal.append(need)

        # Determine missing pathological clichés from INDEX_CATALOGUES top TF/F pathologies not covered
        covered_dx_tokens = set()
        for p in img_patho:
            for d in p["diagnostics"]:
                covered_dx_tokens.update(tokenize(d))

        manquant_patho = []
        # Prioritize TF then F pathologies with imaging dir_b
        sorted_cat = sorted(
            cat_recs,
            key=lambda r: (0 if r.get("stratum") == "TF" else (1 if r.get("stratum") == "F" else 2), r.get("pathologie", "")),
        )
        for cr in sorted_cat:
            if len(manquant_patho) >= 5:
                break
            dir_b = cr.get("dir_b", "")
            if not dir_b:
                continue
            p_name = cr.get("pathologie", "")
            p_toks = tokenize(p_name)
            if p_toks and len(p_toks & covered_dx_tokens) >= min(2, len(p_toks)):
                continue
            mod_need = classify_modality(dir_b, source_hint="B_Imagerie")
            manquant_patho.append({
                "pathologie": p_name,
                "icd10": cr.get("icd10", ""),
                "stratum": cr.get("stratum", ""),
                "modalite_cible": mod_need,
            })

        # #18 IPPA Clinical Lesions
        lesion_app, lesion_reasons = is_visual_lesion_applicable(info, cat_recs)
        covered_lesion_tokens = set()
        for l in lesion_exist:
            for d in l["diagnostics"]:
                covered_lesion_tokens.update(tokenize(d))

        manquant_lesion = []
        if lesion_app:
            for cr in sorted_cat:
                if len(manquant_lesion) >= 4:
                    break
                if not cr.get("dir_a"):
                    continue
                p_name = cr.get("pathologie", "")
                p_toks = tokenize(p_name)
                if p_toks and len(p_toks & covered_lesion_tokens) >= min(2, len(p_toks)):
                    continue
                manquant_lesion.append({
                    "pathologie": p_name,
                    "icd10": cr.get("icd10", ""),
                    "stratum": cr.get("stratum", ""),
                })

        # Compute global status
        img_prio = is_imaging_priority(info, cat_recs)
        has_img_p = len(img_patho) > 0
        has_img_n = len(img_normal) > 0
        has_les = len(lesion_exist) > 0

        if not img_prio and not lesion_app and not has_img_p and not has_les:
            statut = "NON_PRIORITAIRE_VISUEL"
        elif has_img_p and has_img_n and (not lesion_app or has_les):
            statut = "COMPLET_COMPARE"
        elif has_img_p and not has_img_n:
            statut = "PARTIEL_SANS_NORMAL"
        elif has_img_p or has_les or has_img_n:
            statut = "PARTIEL_PATHO_OU_LESION"
        else:
            statut = "MANQUANT"

        status_counts[statut] += 1

        matrix.append({
            "num": info["num"],
            "code": code,
            "titre": info["titre"],
            "circuit": info["circuit"],
            "categorie": info["categorie"],
            "statut_global": statut,
            "imagerie_radiologique_morphologique": {
                "existant_reutilisable_pathologique": img_patho,
                "existant_reutilisable_normal_compare": img_normal,
                "manquant_normal_compare": manquant_normal,
                "manquant_pathologique": manquant_patho,
            },
            "photographies_lesions_examen_physique": {
                "applicable": lesion_app,
                "motifs_applicabilite": lesion_reasons,
                "existant_reutilisable_lesion": lesion_exist,
                "manquant_lesion_clinique": manquant_lesion,
            },
        })

    return matrix, dict(status_counts)


def generate_report(audit_counts, unique_records, dup_stats, matrix, status_counts):
    total_raw = sum([
        audit_counts["claude_lot_cliches"],
        audit_counts["grok_patho_cliches"],
        audit_counts["grok_normal_cliches"],
        audit_counts["jeux45_cas_reels"],
        audit_counts["images05_total_on_disk"],
    ])
    total_unique = len(unique_records)
    total_dups = sum(dup_stats.values())

    by_corpus = Counter(r["source_corpus"] for r in unique_records)
    by_mod = Counter(r["modalite"] for r in unique_records)
    by_type = Counter(r["type_comparaison"] for r in unique_records)
    with_reperes = sum(1 for r in unique_records if r["reperes_disponibles"])
    with_ssp = sum(1 for r in unique_records if r["ssp_rattaches"])

    covered_any = sum(
        1 for m in matrix
        if m["statut_global"] in ("COMPLET_COMPARE", "PARTIEL_SANS_NORMAL", "PARTIEL_PATHO_OU_LESION")
    )
    applicable_vis = sum(1 for m in matrix if m["statut_global"] != "NON_PRIORITAIRE_VISUEL")
    lesion_app_total = sum(1 for m in matrix if m["photographies_lesions_examen_physique"]["applicable"])
    lesion_cov_total = sum(
        1 for m in matrix
        if m["photographies_lesions_examen_physique"]["applicable"]
        and len(m["photographies_lesions_examen_physique"]["existant_reutilisable_lesion"]) > 0
    )

    # Prioritized missing lists
    p0_normals = [
        m for m in matrix
        if m["imagerie_radiologique_morphologique"]["manquant_normal_compare"]
    ]
    p1_manquants = [m for m in matrix if m["statut_global"] == "MANQUANT"]
    p2_lesions = [
        m for m in matrix
        if m["photographies_lesions_examen_physique"]["applicable"]
        and len(m["photographies_lesions_examen_physique"]["existant_reutilisable_lesion"]) == 0
    ]

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# RAPPORT IMAGERIE — COMITÉ 4 (Zéro Doublon, 248 SSP PROFILES)",
        "",
        f"> Généré automatiquement par `indexer_imagerie_248_ssp.py` le **{now_iso}** (lecture seule Git `HEAD` + disques locaux, 0 régénération de l'existant).",
        "",
        "## 1. Comptages Vérifiés par Corpus Source (Audit Exhaustif)",
        "",
        "| Corpus source | Entrées images brutes | Exclues (UI / icônes / captures) | Clichés médicaux retenus | Détail |",
        "|---|---:|---:|---:|---|",
        f"| **Claude (`Claude/LOT_001..111`, Git HEAD)** | {audit_counts['claude_git_total_image_entries']} | {audit_counts['claude_excluded_ui_icons_svg'] + audit_counts['claude_excluded_ui_captures']} | **{audit_counts['claude_lot_cliches']}** | {audit_counts['claude_excluded_ui_icons_svg']} icônes `.svg` (`_icones/`) + {audit_counts['claude_excluded_ui_captures']} captures UI (`_progression/`) exclues |",
        f"| **imagerie_GROK (`imagerie_GROK/`, Git HEAD)** | {audit_counts['grok_git_total_image_entries']} | {audit_counts['grok_excluded_ui_progression']} | **{audit_counts['grok_patho_cliches'] + audit_counts['grok_normal_cliches']}** | {audit_counts['grok_patho_cliches']} `patho` + {audit_counts['grok_normal_cliches']} `normal` (`{audit_counts['grok_excluded_ui_progression']}` captures UI `progression/` exclues) |",
        f"| **Jeux_45_Spec (`paraclinique/imagerie/cas/`)** | {audit_counts['jeux45_cas_reels']} | 0 | **{audit_counts['jeux45_cas_reels']}** | 1 cas réel annoté (`pneumonie_lobaire_moyenne.json` + `rx.jpg` + `reperes[]`), `_modele.json` exclu |",
        f"| **05_Images_et_Clichés (Disque local)** | {audit_counts['images05_total_on_disk']} | 0 | **{audit_counts['images05_total_on_disk']}** | {audit_counts['images05_A_clinique']} `A_Catalogue_Clinique` + {audit_counts['images05_B_imagerie']} `B_Catalogue_Imagerie` + {audit_counts['images05_normal_bank']} `normal_reference_bank` |",
        f"| **TOTAL BRUT MÉDICAL** | **{audit_counts['claude_git_total_image_entries'] + audit_counts['grok_git_total_image_entries'] + audit_counts['jeux45_cas_reels'] + audit_counts['images05_total_on_disk']}** | **{audit_counts['claude_excluded_ui_icons_svg'] + audit_counts['claude_excluded_ui_captures'] + audit_counts['grok_excluded_ui_progression']}** | **{total_raw}** | Avant déduplication inter-corpus |",
        "",
        "## 2. Déduplication Zéro-Doublon & Profil de la Banque Unifiée",
        "",
        f"- **Clichés médicaux bruts indexés** : **{total_raw}**",
        f"- **Doublons éliminés et fusionnés** : **{total_dups}** ({', '.join(f'`{k}`: {v}' for k, v in sorted(dup_stats.items())) if dup_stats else 'aucun'})",
        f"- **Base unifiée sans doublon (`inventaire_cliches_sans_doublon.json`)** : **{total_unique} clichés uniques**",
        f"- **Clichés avec repères / annotations interactives (`reperes_disponibles = true`)** : **{with_reperes}** ({100.0*with_reperes/max(1,total_unique):.1f}%)",
        f"- **Clichés rattachés à au moins 1 SSP PROFILES** : **{with_ssp}** ({100.0*with_ssp/max(1,total_unique):.1f}%)",
        "",
        "### Répartition par modalité & par type de comparaison (`#18` / `#19`)",
        "",
        "| Modalité | Effectif unique |",
        "|---|---:|",
    ]
    for mod, cnt in by_mod.most_common():
        lines.append(f"| `{mod}` | {cnt} |")

    lines += [
        "",
        "| Type de comparaison | Effectif unique |",
        "|---|---:|",
    ]
    for tp, cnt in by_type.most_common():
        lines.append(f"| `{tp}` | {cnt} |")

    lines += [
        "",
        "| Corpus canonique retenu après fusion | Effectif unique |",
        "|---|---:|",
    ]
    for cp, cnt in by_corpus.most_common():
        lines.append(f"| `{cp}` | {cnt} |")

    lines += [
        "",
        "## 3. Matrice de Couverture des 248 SSP PROFILES (`matrice_couverture_248_ssp.json`)",
        "",
        f"- **SSP couverts par au moins 1 cliché existant réutilisable** : **{covered_any} / 248** (**{100.0*covered_any/248:.1f}%** des 248 SSP ; **{100.0*covered_any/max(1,applicable_vis):.1f}%** des {applicable_vis} SSP à enjeu visuel/imagerie).",
        f"- **Volet `#18` (Photographies de lésions IPPA)** : **{lesion_app_total} / 248 SSP** applicables, dont **{lesion_cov_total}** déjà couverts (**{100.0*lesion_cov_total/max(1,lesion_app_total):.1f}%**).",
        "",
        "| Statut global SSP | Nombre de SSP | % des 248 SSP | Signification opérationnelle |",
        "|---|---:|---:|---|",
        f"| `COMPLET_COMPARE` | {status_counts.get('COMPLET_COMPARE', 0)} | {100.0*status_counts.get('COMPLET_COMPARE', 0)/248:.1f}% | Imagerie pathologique + comparatif normal présent (+ lésion IPPA si applicable) |",
        f"| `PARTIEL_SANS_NORMAL` | {status_counts.get('PARTIEL_SANS_NORMAL', 0)} | {100.0*status_counts.get('PARTIEL_SANS_NORMAL', 0)/248:.1f}% | Imagerie pathologique réutilisable présente, mais cliché normal comparatif manquant (`#19`) |",
        f"| `PARTIEL_PATHO_OU_LESION` | {status_counts.get('PARTIEL_PATHO_OU_LESION', 0)} | {100.0*status_counts.get('PARTIEL_PATHO_OU_LESION', 0)/248:.1f}% | Couverture partielle (lésion clinique seule, ou normal seul, ou lésion IPPA manquante malgré imagerie) |",
        f"| `MANQUANT` | {status_counts.get('MANQUANT', 0)} | {100.0*status_counts.get('MANQUANT', 0)/248:.1f}% | Aucun cliché existant rattaché malgré besoin imagerie/lésion |",
        f"| `NON_PRIORITAIRE_VISUEL` | {status_counts.get('NON_PRIORITAIRE_VISUEL', 0)} | {100.0*status_counts.get('NON_PRIORITAIRE_VISUEL', 0)/248:.1f}% | SSP psycho-social / préventif / sans besoin visuel prioritaire |",
        "",
        "## 4. Plan d'Acquisition Priorisé (Uniquement les Clichés Réellement Manquants)",
        "",
        "> **Règle Zéro-Doublon** : Ne jamais régénérer ni retélécharger les clichés listés dans `inventaire_cliches_sans_doublon.json`. Réutiliser directement les paires `imagerie_GROK`, les clichés `Claude/LOT_*`, `Jeux_45_Spec` et `05_Images_et_Clichés`.",
        "",
        f"### Priorité P0 — Clichés normaux comparatifs (`#19`) manquants pour SSP ayant déjà un cliché pathologique ({len(p0_normals)} SSP concernés)",
        "",
        "| SSP | Titre | Clichés normaux comparatifs à acquérir (extrait) |",
        "|---|---|---|",
    ]
    for m in p0_normals[:25]:
        needs = " ; ".join(m["imagerie_radiologique_morphologique"]["manquant_normal_compare"][:2])
        lines.append(f"| `{m['num']}` (`{m['code']}`) | {m['titre']} | {needs} |")
    if len(p0_normals) > 25:
        lines.append(f"| ... | *{len(p0_normals) - 25} autres SSP* | Voir `matrice_couverture_248_ssp.json` |")

    lines += [
        "",
        f"### Priorité P1 — SSP en statut `MANQUANT` (0 cliché existant, {len(p1_manquants)} SSP)",
        "",
        "| SSP | Titre | Imagerie prioritaire manquante (`#19`) | Lésion clinique IPPA (`#18`) |",
        "|---|---|---|---|",
    ]
    for m in p1_manquants[:40]:
        mp = ", ".join(f"{x['pathologie']} [{x['modalite_cible']}]" for x in m["imagerie_radiologique_morphologique"]["manquant_pathologique"][:2]) or "—"
        ml = ", ".join(x["pathologie"] for x in m["photographies_lesions_examen_physique"]["manquant_lesion_clinique"][:2]) if m["photographies_lesions_examen_physique"]["applicable"] else "Non applicable"
        lines.append(f"| `{m['num']}` (`{m['code']}`) | {m['titre']} | {mp} | {ml} |")
    if len(p1_manquants) > 40:
        lines.append(f"| ... | *{len(p1_manquants) - 40} autres SSP `MANQUANT`* | Voir `matrice_couverture_248_ssp.json` | — |")

    lines += [
        "",
        f"### Priorité P2 — Photographies de lésions d'examen physique (`#18` IPPA) manquantes ({len(p2_lesions)} SSP applicables sans photo clinique)",
        "",
        "| SSP | Titre | Motifs d'applicabilité | Exemples de lésions cliniques à acquérir |",
        "|---|---|---|---|",
    ]
    for m in p2_lesions[:30]:
        motifs = ", ".join(m["photographies_lesions_examen_physique"]["motifs_applicabilite"][:2])
        ex = ", ".join(x["pathologie"] for x in m["photographies_lesions_examen_physique"]["manquant_lesion_clinique"][:2]) or "À préciser selon status IPPA"
        lines.append(f"| `{m['num']}` (`{m['code']}`) | {m['titre']} | {motifs} | {ex} |")
    if len(p2_lesions) > 30:
        lines.append(f"| ... | *{len(p2_lesions) - 30} autres SSP* | Voir `matrice_couverture_248_ssp.json` | — |")

    lines += [
        "",
        "## 5. Livrables Produits (Couloir Exclusif Comité 4)",
        "",
        "- `indexer_imagerie_248_ssp.py` — Script déterministe reproductible (0-token).",
        "- `inventaire_cliches_sans_doublon.json` — Inventaire unifié et dédupliqué de tous les clichés existants.",
        "- `matrice_couverture_248_ssp.json` — Matrice exhaustive des 248 SSP (`001` à `248`, volets `#19` et `#18`).",
        "- `RAPPORT_IMAGERIE_COMITE4.md` — Présente synthèse chiffrée.",
        "",
    ]
    return "\n".join(lines)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ssp_by_code, lot_to_code, dx_exact_to_ssp, dx_tokens_list, ssp_catalog_records, ponts = build_ssp_reference()
    assert len(ssp_by_code) == 248, f"Attendu 248 SSP, obtenu {len(ssp_by_code)}"

    raw_items, audit_counts = collect_all_sources(ssp_by_code, lot_to_code, dx_exact_to_ssp, dx_tokens_list)
    unique_records, dup_stats = deduplicate_items(raw_items)
    matrix, status_counts = build_248_matrix(ssp_by_code, unique_records, ssp_catalog_records, ponts)
    assert len(matrix) == 248, f"Matrice doit contenir 248 SSP, obtenu {len(matrix)}"

    now_iso = datetime.now(timezone.utc).isoformat()

    inv_payload = {
        "_meta": {
            "generated_at": now_iso,
            "comite": "Comite 4 - Imagerie Clinique & Radiologique Comparee (Zero Doublon)",
            "audit_counts_bruts": audit_counts,
            "total_cliches_medicaux_bruts": len(raw_items),
            "total_doublons_elimines": sum(dup_stats.values()),
            "doublons_par_critere": dup_stats,
            "total_cliches_uniques": len(unique_records),
            "repartition_modalite": dict(Counter(r["modalite"] for r in unique_records)),
            "repartition_type_comparaison": dict(Counter(r["type_comparaison"] for r in unique_records)),
            "repartition_corpus": dict(Counter(r["source_corpus"] for r in unique_records)),
            "cliches_avec_reperes": sum(1 for r in unique_records if r["reperes_disponibles"]),
        },
        "cliches": unique_records,
    }

    mat_payload = {
        "_meta": {
            "generated_at": now_iso,
            "total_ssp": len(matrix),
            "repartition_statut_global": status_counts,
            "ssp_couverts_au_moins_un_cliche": sum(
                1 for m in matrix
                if m["statut_global"] in ("COMPLET_COMPARE", "PARTIEL_SANS_NORMAL", "PARTIEL_PATHO_OU_LESION")
            ),
            "ssp_lesions_ippa_applicables": sum(
                1 for m in matrix if m["photographies_lesions_examen_physique"]["applicable"]
            ),
            "ssp_lesions_ippa_couverts": sum(
                1 for m in matrix
                if m["photographies_lesions_examen_physique"]["applicable"]
                and len(m["photographies_lesions_examen_physique"]["existant_reutilisable_lesion"]) > 0
            ),
        },
        "ssp_248": matrix,
    }

    inv_path = OUT_DIR / "inventaire_cliches_sans_doublon.json"
    mat_path = OUT_DIR / "matrice_couverture_248_ssp.json"
    rep_path = OUT_DIR / "RAPPORT_IMAGERIE_COMITE4.md"

    with open(inv_path, "w", encoding="utf-8") as f:
        json.dump(inv_payload, f, ensure_ascii=False, indent=2)

    with open(mat_path, "w", encoding="utf-8") as f:
        json.dump(mat_payload, f, ensure_ascii=False, indent=2)

    report_md = generate_report(audit_counts, unique_records, dup_stats, matrix, status_counts)
    with open(rep_path, "w", encoding="utf-8") as f:
        f.write(report_md)

    print("EXIT 0 - Generation terminee.")
    print(json.dumps({
        "audit_counts": audit_counts,
        "total_brut_medical": len(raw_items),
        "total_unique": len(unique_records),
        "doublons_elimines": dup_stats,
        "statuts_248_ssp": status_counts,
        "ssp_couverts": mat_payload["_meta"]["ssp_couverts_au_moins_un_cliche"],
        "cliches_avec_reperes": inv_payload["_meta"]["cliches_avec_reperes"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
