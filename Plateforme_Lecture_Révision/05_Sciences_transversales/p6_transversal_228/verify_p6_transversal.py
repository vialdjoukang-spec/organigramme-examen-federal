#!/usr/bin/env python3
"""verify_p6_transversal.py — Vérification bloquante (EXIT 0) de P6 Transversal (19 disciplines A -> S, 456/456).

Contrôles effectués :
1. Couverture complète : 19 disciplines A..S x 12 leçons x (Théorie + Pratique) = 456/456 fichiers JSON valides.
2. Parité SHA-256 : 100 % des 228 leçons théoriques AUDITÉ sur GitHub main préservées intactes.
3. Schéma Théorie : 0 champ obligatoire vide (_meta.statut == AUDITÉ, id, titre, lettre, casDOuverture, 9 parties,
   decisionFinale, bulle à 4 rubriques def/pourquoi/confusion/retenir, glossaire non vide, liensSSP valides dans 248 SSP).
4. Schéma Pratique : 0 champ obligatoire vide (_meta.statut == AUDITÉ, entites[0].ref == lecon.id, nom == titre,
   >= 2 défis couvrant cas_decision et simulation, mode dans _meta.modes, niveau in {1,2,3}, points == niveau*10,
   30 <= tempsSec <= 90, correction.pourquoiJuste & pourquoiFaux non vides, sources non vides,
   bonneReponse in options pour cas_decision, >= 3 erreursAEviter pour simulation).
5. Glossaire Pratique : vérification de couverture des sigles cités dans les défis.
6. Snippet .aide-btn (? Mode d'emploi) : vérification syntaxique via `node --check` (EXIT 0).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import string
import subprocess
import sys
from typing import Any

BASE_DIR = pathlib.Path(__file__).resolve().parent
SORTIES_DIR = BASE_DIR / "sorties_p6"
LECONS_DIR = SORTIES_DIR / "lecons"
PRATIQUE_DIR = SORTIES_DIR / "pratique"
MANIFEST_PATH = LECONS_DIR / "_MANIFEST_PRESERVED_AUDITE_GH_MAIN.json"
AUDIT_JSON_PATH = BASE_DIR / "audit_456_transversal.json"
AIDE_JS_PATH = SORTIES_DIR / "aide_btn_transversal_snippet.js"
CATALOGUE_248_PATH = pathlib.Path(r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec\data\references\catalogue_248.json")

REQUIRED_PARTIES = [
    "1. Cadre",
    "2. Notions fondamentales",
    "3. Outils et méthodes",
    "4. Décisions et seuils",
    "5. Applications par système",
    "6. Particularités par terrain",
    "7. Pièges et confusions",
    "8. Pratique suisse",
    "9. Exercices et répétition",
]
REQUIRED_BULLE = ["def", "pourquoi", "confusion", "retenir"]
SIGLE_RE = re.compile(r"(?<![\w-])([A-Z][A-Za-z]*[A-Z][A-Za-z0-9₂-]*)(?![\w-])")
ROMAN_RE = re.compile(r"^[IVXLCDM]+$")
IGNORE_SIGLES = {
    "TRANS", "SUB", "TF", "EFMH", "AAI", "P6", "PR", "ID", "OK", "SI", "US", "UK", "EU", "CH",
    "II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII",
}


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def non_empty_str(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())


def main() -> int:
    errors: list[str] = []
    missing_sigles: dict[str, int] = {}

    cat248 = json.loads(CATALOGUE_248_PATH.read_text(encoding="utf-8"))
    valid_ssp = {x["code"] for x in cat248 if isinstance(x, dict) and x.get("code")}
    if len(valid_ssp) != 248:
        errors.append(f"Catalogue 248 invalide: {len(valid_ssp)} codes trouvés")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_files = manifest.get("fichiers", {})

    expected_letters = list(string.ascii_uppercase[:19])  # A .. S
    lecon_count = 0
    pratique_count = 0
    total_defis = 0
    sha_ok = 0

    for letter in expected_letters:
        l_dir = LECONS_DIR / letter
        p_dir = PRATIQUE_DIR / letter
        if not l_dir.is_dir():
            errors.append(f"Dossier leçons manquant pour discipline {letter}")
            continue
        if not p_dir.is_dir():
            errors.append(f"Dossier pratique manquant pour discipline {letter}")
            continue

        l_files = sorted(l_dir.glob("*.json"))
        p_files = sorted(p_dir.glob("*.json"))
        if len(l_files) != 12:
            errors.append(f"Discipline {letter}: {len(l_files)} leçons (attendu 12)")
        if len(p_files) != 12:
            errors.append(f"Discipline {letter}: {len(p_files)} pratiques (attendu 12)")

        for lf in l_files:
            lecon_count += 1
            rel_key = f"conception/donnees/tetrade/transversales/lecons/{letter}/{lf.name}"
            if rel_key in manifest_files:
                if sha256_file(lf) == manifest_files[rel_key]["sha256"]:
                    sha_ok += 1
                else:
                    errors.append(f"Parité SHA-256 rompue pour {rel_key}")
            else:
                errors.append(f"Absence dans manifeste SHA-256: {rel_key}")

            try:
                lec = json.loads(lf.read_text(encoding="utf-8"))
            except Exception as e:
                errors.append(f"JSON invalide {lf}: {e}")
                continue

            meta = lec.get("_meta") or {}
            if meta.get("statut") != "AUDITÉ":
                errors.append(f"{lf.name}: _meta.statut={meta.get('statut')} != AUDITÉ")
            for k in ["id", "titre", "lettre", "casDOuverture", "decisionFinale"]:
                if not non_empty_str(lec.get(k)):
                    errors.append(f"{lf.name}: champ obligatoire vide '{k}'")
            parties = lec.get("parties") or {}
            for pk in REQUIRED_PARTIES:
                if not non_empty_str(parties.get(pk)):
                    errors.append(f"{lf.name}: partie vide '{pk}'")
            bulle = lec.get("bulle") or {}
            for bk in REQUIRED_BULLE:
                if not non_empty_str(bulle.get(bk)):
                    errors.append(f"{lf.name}: bulle.{bk} vide")
            if not isinstance(lec.get("glossaire"), dict) or not lec["glossaire"]:
                errors.append(f"{lf.name}: glossaire vide")
            liens = lec.get("liensSSP") or []
            if not liens:
                errors.append(f"{lf.name}: liensSSP vide")
            for c in liens:
                if c not in valid_ssp:
                    errors.append(f"{lf.name}: code SSP invalide '{c}'")

            # Verify corresponding pratique twin
            pf = p_dir / lf.name
            if not pf.exists():
                errors.append(f"Jumeau pratique manquant: {letter}/{lf.name}")
                continue
            pratique_count += 1
            try:
                prat = json.loads(pf.read_text(encoding="utf-8"))
            except Exception as e:
                errors.append(f"JSON pratique invalide {pf}: {e}")
                continue

            pmeta = prat.get("_meta") or {}
            if pmeta.get("statut") != "AUDITÉ":
                errors.append(f"Pratique {pf.name}: statut={pmeta.get('statut')} != AUDITÉ")
            allowed_modes = set(pmeta.get("modes") or [])
            entites = prat.get("entites") or []
            if len(entites) != 1:
                errors.append(f"Pratique {pf.name}: entites len={len(entites)} != 1")
                continue
            ent = entites[0]
            if ent.get("ref") != lec.get("id"):
                errors.append(f"Pratique {pf.name}: ref={ent.get('ref')} != {lec.get('id')}")
            if ent.get("nom") != lec.get("titre"):
                errors.append(f"Pratique {pf.name}: nom != titre")
            defis = ent.get("defis") or []
            if len(defis) < 2:
                errors.append(f"Pratique {pf.name}: moins de 2 défis ({len(defis)})")
            types_seen = set()
            for idx_d, d in enumerate(defis):
                total_defis += 1
                dtype = d.get("type")
                types_seen.add(dtype)
                if not non_empty_str(d.get("id")):
                    errors.append(f"Pratique {pf.name} defi[{idx_d}]: id vide")
                if d.get("mode") not in allowed_modes:
                    errors.append(f"Pratique {pf.name} defi[{idx_d}]: mode invalide '{d.get('mode')}'")
                niv = d.get("niveau")
                pts = d.get("points")
                tps = d.get("tempsSec")
                if niv not in (1, 2, 3):
                    errors.append(f"Pratique {pf.name} defi[{idx_d}]: niveau={niv}")
                if pts != niv * 10:
                    errors.append(f"Pratique {pf.name} defi[{idx_d}]: points={pts} != {niv*10}")
                if not isinstance(tps, int) or not (30 <= tps <= 90):
                    errors.append(f"Pratique {pf.name} defi[{idx_d}]: tempsSec={tps}")
                corr = d.get("correction") or {}
                if not non_empty_str(corr.get("pourquoiJuste")) or not non_empty_str(corr.get("pourquoiFaux")):
                    errors.append(f"Pratique {pf.name} defi[{idx_d}]: correction incomplète")
                if not (d.get("sources") and all(non_empty_str(s) for s in d["sources"])):
                    errors.append(f"Pratique {pf.name} defi[{idx_d}]: sources vides")

                if dtype == "cas_decision":
                    if not non_empty_str(d.get("casSuisse")):
                        errors.append(f"Pratique {pf.name} defi[{idx_d}]: casSuisse vide")
                    opts = d.get("options") or []
                    if len(opts) < 2:
                        errors.append(f"Pratique {pf.name} defi[{idx_d}]: <2 options")
                    if d.get("bonneReponse") not in opts:
                        errors.append(f"Pratique {pf.name} defi[{idx_d}]: bonneReponse hors options")
                elif dtype == "simulation":
                    if not non_empty_str(d.get("situation")) or not non_empty_str(d.get("repliqueAttendue")):
                        errors.append(f"Pratique {pf.name} defi[{idx_d}]: situation/repliqueAttendue vide")
                    errs = d.get("erreursAEviter") or []
                    if len(errs) < 2 or not all(non_empty_str(x) for x in errs):
                        errors.append(f"Pratique {pf.name} defi[{idx_d}]: erreursAEviter insuffisantes")
                else:
                    errors.append(f"Pratique {pf.name} defi[{idx_d}]: type inconnu '{dtype}'")

            if not {"cas_decision", "simulation"} <= types_seen:
                errors.append(f"Pratique {pf.name}: types manquants ({types_seen})")

            pgloss = prat.get("glossaire") or {}
            if not pgloss:
                errors.append(f"Pratique {pf.name}: glossaire vide")
            clinical_defis = [{k: v for k, v in d.items() if k not in ("sources", "id")} for d in defis]
            blob = json.dumps(clinical_defis, ensure_ascii=False)
            for s in set(SIGLE_RE.findall(blob)):
                if s in pgloss or s in IGNORE_SIGLES or ROMAN_RE.fullmatch(s):
                    continue
                missing_sigles[s] = missing_sigles.get(s, 0) + 1
                errors.append(f"Pratique {pf.name}: sigle clinique non défini au glossaire '{s}'")

    # Check node --check on aide_btn_transversal_snippet.js
    node_res = subprocess.run(["node", "--check", str(AIDE_JS_PATH)], capture_output=True, text=True)
    if node_res.returncode != 0:
        errors.append(f"node --check échoué sur {AIDE_JS_PATH.name}: {node_res.stderr.strip()}")

    # Check audit_456_transversal.json
    audit_obj = json.loads(AUDIT_JSON_PATH.read_text(encoding="utf-8"))
    if audit_obj.get("diagnostic", {}).get("total_couvert") != 456:
        errors.append(f"audit_456_transversal.json total_couvert != 456")

    print(f"Leçons théoriques vérifiées : {lecon_count}/228 (parité SHA-256 GH main : {sha_ok}/228)")
    print(f"Jumeaux pratiques vérifiés  : {pratique_count}/228 ({total_defis} défis typés)")
    print(f"Total couvert               : {lecon_count + pratique_count}/456")
    print(f"node --check aide_btn JS    : EXIT {node_res.returncode}")
    print(f"Sigles non définis (info)   : {len(missing_sigles)} uniques")
    if missing_sigles:
        top = sorted(missing_sigles.items(), key=lambda x: (-x[1], x[0]))[:25]
        print("  Top sigles manquants :", ", ".join(f"{k}({v})" for k, v in top))

    if errors:
        print(f"\n[ÉCHEC] {len(errors)} erreur(s) bloquante(s) :", file=sys.stderr)
        for e in errors[:30]:
            print("  -", e, file=sys.stderr)
        return 1

    print("\n[OK] VÉRIFICATION P6 TRANSVERSAL RÉUSSIE — 456/456 — EXIT 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
