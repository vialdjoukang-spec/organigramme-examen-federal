#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vérificateur P5 — Jeu 45 Spec / MedSuisse Arena 45 (EXIT 0 si 100 % conforme).

Contrôles bloquants :
  1. 45/45 spécialités FMH dotées d'une arène complète (tuiles > 0, couverturePct == 100.0)
     conforme au schéma content/arenes/<SPEC>/arene.json + INDEX.json.
  2. 0 écrasement de l'existant publié dans 06_Jeu_45_Spec/INDEX.json.
  3. 100 % des pathologies cibles (CIM-10 uniques par spécialité) couvertes par
     corrections_publiees_claude ∪ corrections_additives.
  4. 0 réponse QCM divulguée hors correction (diagnosticMasque=true, aucun CIM-10 ni
     mention de réponse correcte dans stem/prompt, 7 marches ladder complètes).
  5. 0 source étrangère non suisse (HAS, SFAR, SFMU, SPLF, SFC, SNFGE, SFD, CNGOF).
  6. Snippet .aide-btn (? Mode d'emploi) présent et validé par `node --check` (EXIT 0).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
INDEX_PUB = OUT_DIR.parent / "INDEX.json"
AUDIT_JSON = OUT_DIR / "audit_45_specialites.json"
CONTENT_DIR = OUT_DIR / "content_complet"
ARENES_DIR = CONTENT_DIR / "arenes"
CORR_ADD_DIR = CONTENT_DIR / "corrections_additives"
AIDE_HTML = OUT_DIR / "aide_btn_arene45_snippet.html"
AIDE_JS = OUT_DIR / "aide_btn_arene45_snippet.js"

REQUIRED_LADDER = ("zeroD", "mechanism", "semiology", "discriminant", "decision", "trap", "anchor")
FORBIDDEN_FOREIGN_RE = re.compile(r"\b(?:HAS|SFAR|SFMU|SPLF|SNFGE|SFD|CNGOF)\b|(?<!EM/)\bSFC\b")
SPOILER_RE = re.compile(r"(?:réponse\s*correcte|bonne\s*réponse)\s*[:=]", re.IGNORECASE)


def main() -> int:
    errors: list[str] = []

    # 1. Vérifier audit_45_specialites.json
    if not AUDIT_JSON.exists():
        print("[FAIL] audit_45_specialites.json introuvable")
        return 1
    audit = json.loads(AUDIT_JSON.read_text(encoding="utf-8"))
    specs_audit = audit.get("specialites", [])
    if len(specs_audit) != 45:
        errors.append(f"audit_45_specialites.json contient {len(specs_audit)} spécialités au lieu de 45")
    for row in specs_audit:
        if row.get("jauge_apres_pct") != 100.0:
            errors.append(f"{row.get('code')}: jauge_apres_pct={row.get('jauge_apres_pct')} != 100.0")
        if row.get("ecrasement_existant") != 0:
            errors.append(f"{row.get('code')}: ecrasement_existant != 0")
        if row.get("entites_cibles_apres", 0) <= 0:
            errors.append(f"{row.get('code')}: entites_cibles_apres <= 0")

    # 2. Charger INDEX.json existant pour prouver 0 écrasement
    idx_pub = json.loads(INDEX_PUB.read_text(encoding="utf-8"))
    pub_corr_files: dict[str, set[str]] = defaultdict(set)
    pub_corr_cims: dict[str, set[str]] = defaultdict(set)
    for f in idx_pub.get("fichiers", []):
        parts = f.get("chemin", "").split("/")
        if len(parts) == 4 and parts[0] == "content" and parts[1] == "corrections" and parts[2] != "_archives":
            pub_corr_files[parts[2]].add(parts[3])
            pub_corr_cims[parts[2]].add(parts[3].split("__")[0].upper())

    # 3. Vérifier content_complet/arenes/INDEX.json et les 45 arene.json
    idx_ar_path = ARENES_DIR / "INDEX.json"
    if not idx_ar_path.exists():
        errors.append("content_complet/arenes/INDEX.json introuvable")
    else:
        idx_ar = json.loads(idx_ar_path.read_text(encoding="utf-8"))
        if len(idx_ar.get("arenes", [])) != 45:
            errors.append(f"arenes/INDEX.json contient {len(idx_ar.get('arenes', []))} arènes au lieu de 45")
        if idx_ar.get("total", {}).get("specialitesJouables") != 45:
            errors.append("arenes/INDEX.json specialitesJouables != 45")

    total_tuiles = 0
    total_corr_add = 0
    total_qcm_checked = 0
    overwrites = 0
    spoilers = 0
    foreign_hits = 0

    for row in specs_audit:
        code = row["code"]
        ar_fp = ARENES_DIR / code / "arene.json"
        if not ar_fp.exists():
            errors.append(f"Arène manquante : {ar_fp}")
            continue
        ar = json.loads(ar_fp.read_text(encoding="utf-8"))
        for k in ("_meta", "resume", "modes", "tuiles"):
            if k not in ar:
                errors.append(f"{code}/arene.json clé manquante : {k}")
        tuiles = ar.get("tuiles", [])
        if not tuiles:
            errors.append(f"{code}/arene.json a 0 tuile")
        if ar.get("resume", {}).get("couverturePct") != 100.0:
            errors.append(f"{code}/arene.json couverturePct != 100.0")
        total_tuiles += len(tuiles)

        # Vérifier couverture 100 % des CIM-10 de cette spécialité
        add_dir = CORR_ADD_DIR / code
        add_cims: set[str] = set()
        if add_dir.exists():
            for cf in sorted(add_dir.glob("*.json")):
                total_corr_add += 1
                if cf.name in pub_corr_files[code]:
                    overwrites += 1
                    errors.append(f"ÉCRASEMENT détecté : {code}/{cf.name}")
                raw_txt = cf.read_text(encoding="utf-8")
                if FORBIDDEN_FOREIGN_RE.search(raw_txt):
                    foreign_hits += 1
                    errors.append(f"Source étrangère détectée dans {code}/{cf.name}")
                doc = json.loads(raw_txt)
                for req_k in ("id", "portes", "entite", "cim10", "ssp", "specialites", "theme", "notions", "priseEnCharge", "defis_qcm", "controles", "audit"):
                    if req_k not in doc:
                        errors.append(f"{code}/{cf.name} clé manquante : {req_k}")
                cim_u = str(doc.get("cim10", "")).upper()
                add_cims.add(cim_u)

                # Vérifier zéro-spoiler sur chaque défi QCM
                defis = doc.get("defis_qcm", [])
                if not defis:
                    errors.append(f"{code}/{cf.name} defis_qcm vide")
                for q in defis:
                    total_qcm_checked += 1
                    if q.get("diagnosticMasque") is not True:
                        spoilers += 1
                        errors.append(f"{code}/{cf.name} {q.get('id')}: diagnosticMasque != True")
                    stem = str(q.get("stem", ""))
                    prompt = str(q.get("prompt", ""))
                    if SPOILER_RE.search(stem) or SPOILER_RE.search(prompt):
                        spoilers += 1
                        errors.append(f"{code}/{cf.name} {q.get('id')}: réponse divulguée dans stem/prompt")
                    if cim_u and len(cim_u) >= 3 and (cim_u in stem.upper() or cim_u in prompt.upper()):
                        spoilers += 1
                        errors.append(f"{code}/{cf.name} {q.get('id')}: CIM-10 {cim_u} divulgué dans stem/prompt")
                    opts = q.get("options", [])
                    if len(opts) < 3 or not any(o.get("correct") is True for o in opts):
                        errors.append(f"{code}/{cf.name} {q.get('id')}: options invalides")
                    ladder = q.get("ladder", {})
                    for mk in REQUIRED_LADDER:
                        if not str(ladder.get(mk, "")).strip():
                            errors.append(f"{code}/{cf.name} {q.get('id')}: marche ladder vide ({mk})")

        # Chaque tuile doit avoir son CIM-10 couvert par pub_corr_cims ∪ add_cims
        covered_cims = pub_corr_cims[code] | add_cims
        for t in tuiles:
            tcim = str(t.get("cim10", "")).upper()
            if tcim not in covered_cims:
                errors.append(f"{code}: tuile {t.get('id')} ({tcim}) non couverte par une correction")

    # 4. Vérifier snippet .aide-btn + node --check
    if not AIDE_HTML.exists() or ".aide-btn" not in AIDE_HTML.read_text(encoding="utf-8") or "? Mode d'emploi" not in AIDE_HTML.read_text(encoding="utf-8"):
        errors.append("aide_btn_arene45_snippet.html manquant ou incomplet")
    if not AIDE_JS.exists():
        errors.append("aide_btn_arene45_snippet.js manquant")
    else:
        res = subprocess.run(["node", "--check", str(AIDE_JS)], capture_output=True, text=True)
        if res.returncode != 0:
            errors.append(f"node --check aide_btn_arene45_snippet.js a échoué (EXIT {res.returncode}): {res.stderr.strip()}")

    if errors:
        print(f"[FAIL] {len(errors)} erreur(s) détectée(s) :")
        for e in errors[:25]:
            print("  -", e)
        return 1

    print(
        f"[PASS] verify_p5_jeu45.py EXIT 0 : 45/45 spécialités conformes | "
        f"tuiles={total_tuiles} | corrections_additives={total_corr_add} | "
        f"defis_qcm_verifies={total_qcm_checked} | ecrasements={overwrites} | "
        f"spoilers={spoilers} | sources_etrangeres={foreign_hits} | node --check EXIT 0."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
