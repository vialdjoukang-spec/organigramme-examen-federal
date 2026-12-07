#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_p1_runner.py — Script Python 0-token du Comité 1 (c1-audit-p1)
Audit chirurgical & préparation des correctifs P1 :
  - Axe P1.A : Cascades ABEMC (concordance Cascades <-> Fiches auditées)
  - Axe P1.B : Clinical Skills (Atlas A->S->M, #17 questions « … ? », anomalies SSP<->CIM, Compendium CH, 3823 vs 3731)
  - Axe P1.C : Boutons d'aide '?' concis sur tous les espaces (organigramme-examen-federal + Jeux_45_Spec)

LECTURE SEULE STRICTE sur tous les dépôts sources.
ÉCRITURE EXCLUSIVE dans le répertoire du script (audit_p1_comite1/).
"""
import json
import re
import subprocess
import sys
import urllib.request
import urllib.error
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

OUT_DIR = Path(__file__).resolve().parent
WT_ROOT = Path(r"c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\_worktree_frontend_optimo")
LOCAL_ROOT = Path(r"c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral")
MASTER_ROOT = Path(r"c:\Users\viald\OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point")
JEUX_ROOT = Path(r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec")

NOW_ISO = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


import time


def safe_read_text(p: Path, fallback: str = "", retries: int = 3) -> str:
    if not p.exists():
        return fallback
    for i in range(retries):
        try:
            return p.read_text(encoding="utf-8", errors="replace")
        except PermissionError:
            time.sleep(0.35 * (i + 1))
        except Exception:
            break
    return fallback


def git_show(repo: Path, spec: str) -> str:
    res = subprocess.run(
        ["git", "-C", str(repo), "show", spec],
        capture_output=True,
        check=False,
    )
    if res.returncode != 0:
        return ""
    return res.stdout.decode("utf-8", errors="replace")


def git_rev_parse(repo: Path, ref: str = "HEAD") -> str:
    res = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", ref],
        capture_output=True,
        check=False,
    )
    return res.stdout.decode("utf-8", errors="replace").strip()


def fetch_url_text(url: str, timeout: int = 8):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "AuditP1Comite1/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        return None, str(e)


# ==============================================================================
# AXE P1.A — CASCADES ABEMC (CONCORDANCE CASCADES <-> FICHES AUDITEES)
# ==============================================================================
def run_p1a():
    coord_dir = MASTER_ROOT / "_coordination_audit_cascades"
    conc_path = coord_dir / "concordance" / "concordance.json"
    etat_path = coord_dir / "etat_cascades.json"
    rapport_path = coord_dir / "RAPPORT_CORRECTIONS_CASCADES.md"
    etat_md_path = coord_dir / "ETAT_CASCADES_POUR_AUDIT.md"

    conc_txt = safe_read_text(conc_path)
    conc_data = json.loads(conc_txt) if conc_txt.strip() else []
    etat_txt = safe_read_text(etat_path)
    etat_data = json.loads(etat_txt) if etat_txt.strip() else {}

    # Manifeste publié dans Git HEAD (Cascade-SSP-Trees/MANIFEST.json)
    manifest_raw = git_show(WT_ROOT, "HEAD:Cascade-SSP-Trees/MANIFEST.json")
    manifest_git = json.loads(manifest_raw) if manifest_raw.strip() else {}

    type_counts = Counter()
    subtype_counts = Counter()
    ssp_with_ecarts = []
    ssp_zero_ecart = []

    total_noeuds = 0
    total_chiffres = 0
    total_ecarts = 0

    for entry in sorted(conc_data, key=lambda x: x.get("num", 0)):
        num = entry.get("num")
        code = entry.get("code", "")
        titre = entry.get("titre", "")
        n_noeuds = entry.get("noeuds_verifies", 0)
        n_chiffres = entry.get("chiffres_verifies", 0)
        ecarts = entry.get("ecarts", [])
        total_noeuds += n_noeuds
        total_chiffres += n_chiffres
        total_ecarts += len(ecarts)

        if not ecarts:
            ssp_zero_ecart.append(f"{num:03d}")
            continue

        categories = set()
        details = []
        for ec in ecarts:
            etype, noeud, fiche, detail = ec[0], ec[1], ec[2], ec[3]
            type_counts[etype] += 1
            if etype == "ALGO" and "bâti sur des fiches NON auditées" in detail:
                sub = "ALGO_REBUILD_FROM_AUDITED"
                categories.add("RECONSTRUCTION_DETERMINISTE_ALGO")
            elif etype == "ALGO":
                sub = "ALGO_CHIFFRE_OU_CIM_HORS_FICHE"
                categories.add("ALIGNEMENT_CHIFFRES_ALGO_CASCADE")
            elif etype == "CHIFFRE":
                sub = "CASCADE_CHIFFRE_HORS_FICHE"
                categories.add("ALIGNEMENT_CHIFFRES_ALGO_CASCADE")
            elif etype == "URGENCE":
                sub = "CASCADE_URGENCE_MISMATCH"
                categories.add("ALIGNEMENT_URGENCE_SUR_FICHE")
            elif etype == "CIM":
                sub = "CASCADE_CIM_HORS_FICHE"
                categories.add("ALIGNEMENT_CIM_SUR_FICHE")
            elif etype == "SOURCE":
                sub = "SOURCE_NON_SUISSE"
                categories.add("HARMONISATION_SOURCES_SUISSES")
            else:
                sub = f"AUTRE_{etype}"
                categories.add("AUTRE")
            subtype_counts[sub] += 1
            details.append({
                "type": etype,
                "sous_type": sub,
                "noeud": noeud,
                "fiche": fiche,
                "detail": detail,
            })

        # Action corrective déterministe
        actions = []
        if "RECONSTRUCTION_DETERMINISTE_ALGO" in categories:
            actions.append(f"Reconstruire {code}_algorithme.html + {code}_arbre_decisionnel.json depuis json_{code}_audité_* (reconstruire_un.py {num})")
        if "ALIGNEMENT_CHIFFRES_ALGO_CASCADE" in categories:
            actions.append(f"Aligner les valeurs chiffrées/seuils des nœuds cascade sur les fiches auditées ({', '.join(sorted({d['fiche'] for d in details if d['type']=='CHIFFRE'}))})")
        if "ALIGNEMENT_URGENCE_SUR_FICHE" in categories:
            actions.append("Aligner meta.urgence du nœud cascade sur la fiche auditée faisant foi (sans jamais sous-classer une urgence)")
        actions.append(f"Valider 0 écart via concordance_cascade_fiches.py puis publier dans Cascade-SSP-Trees/")

        ssp_with_ecarts.append({
            "ssp_num": num,
            "ssp_id": f"SSP_{num:03d}",
            "code": code,
            "titre": titre,
            "noeuds_verifies": n_noeuds,
            "chiffres_verifies": n_chiffres,
            "nb_ecarts": len(ecarts),
            "categories": sorted(categories),
            "ecarts": details,
            "plan_action": actions,
        })

    # Parsing ETAT_CASCADES_POUR_AUDIT.md pour métadonnées complémentaires
    etat_md_txt = safe_read_text(etat_md_path) or git_show(WT_ROOT, "HEAD:Cascade-SSP-Trees/_coordination_audit/ETAT_CASCADES_POUR_AUDIT.md")
    a_reconstruire_match = re.search(r"À reconstruire maintenant[^\n]*\|\s*([^|\n]+)\|", etat_md_txt)
    a_reconstruire_list = [x.strip() for x in a_reconstruire_match.group(1).split(",")] if a_reconstruire_match else []
    gabarit_match = re.search(r"Gabarit caché[^\n]*\|\s*([^|\n]+)\|", etat_md_txt)
    gabarit_list = [x.strip() for x in gabarit_match.group(1).split(",")] if gabarit_match else []

    # Comparaison avec git HEAD Cascade-SSP-Trees
    git_cascades_files = subprocess.run(
        ["git", "-C", str(WT_ROOT), "ls-tree", "-r", "--name-only", "HEAD", "Cascade-SSP-Trees/"],
        capture_output=True, text=True, check=False
    ).stdout.splitlines()
    git_algo_html = [f for f in git_cascades_files if f.endswith("_algorithme.html")]
    git_arbre_json = [f for f in git_cascades_files if f.endswith("_arbre_decisionnel.json")]

    # Vérifier combien d'algorithmes publiés dans Git HEAD référencent encore "_à_Auditer" (1 seul git grep)
    git_algo_non_audite = []
    grep_res = subprocess.run(
        ["git", "-C", str(WT_ROOT), "grep", "-n", "source_dossier", "HEAD", "--", "Cascade-SSP-Trees/"],
        capture_output=True, check=False
    ).stdout.decode("utf-8", errors="replace")
    for line in grep_res.splitlines():
        if "_algorithme.html:" not in line:
            continue
        m_file = re.match(r"^HEAD:([^:]+):(\d+):(.*)$", line)
        if not m_file:
            continue
        f_git, _, rest = m_file.group(1), m_file.group(2), m_file.group(3)
        m_sd = re.search(r'"source_dossier"\s*:\s*"([^"]+)"', rest)
        if m_sd and ("Auditer" in m_sd.group(1) or "audit" not in m_sd.group(1).lower()):
            git_algo_non_audite.append({"fichier_git": f_git, "source_dossier": m_sd.group(1)})

    # B3 / B4 harmonisation inter-fiches (hors reconstruction déterministe)
    harmonisation_medicale_orcha2_vial = {
        "doses_contradictoires_B3": [
            "Thiamine (SSP 138 : 200–500 mg)",
            "Glucose / renutrition (SSP 137 : 5 / 10 / 10–20 kcal/kg/j)",
            "Naloxone",
            "Correction natrémie (SSP 138 : 8 vs 8–10 mmol/L)",
            "Amiodarone (SSP 050 : 20–60 vs 10–20 min)",
            "Magnésium",
        ],
        "sources_etrangeres_a_remplacer_par_suisse": ["040", "043", "050", "053", "054", "055", "141", "143"],
        "gabarits_caches_signales": gabarit_list,
        "decisions_vial_B4": [
            "S-018 : renvois inter-SSP vs fiche DX propre par SSP",
            "Urgence SSP 040 DX.4 (différée ?) et DX.13 (immédiate)",
            "SSP 145 : 13 fiches quasi identiques à SSP 012 (dédoublonnage)",
            "4 fiches manquantes (Kawasaki, brûlure chimique, torsion d'annexe, salpingite)",
        ],
    }

    p1a = {
        "generated_at": NOW_ISO,
        "wt_head_commit": git_rev_parse(WT_ROOT),
        "sources_inspectees": {
            "concordance_json": str(conc_path),
            "etat_cascades_json": str(etat_path),
            "etat_cascades_md": str(etat_md_path),
            "rapport_corrections_md": str(rapport_path),
            "git_cascade_tree": "HEAD:Cascade-SSP-Trees/",
        },
        "resume_chiffre": {
            "ssp_audites_avec_cascade_dans_concordance": len(conc_data),
            "ssp_a_zero_ecart": len(ssp_zero_ecart),
            "ssp_avec_ecarts": len(ssp_with_ecarts),
            "total_noeuds_verifies": total_noeuds,
            "total_chiffres_verifies": total_chiffres,
            "total_ecarts_actuels": total_ecarts,
            "repartition_par_type": dict(type_counts),
            "repartition_par_sous_type": dict(subtype_counts),
            "ssp_a_reconstruire_maintenant_etat_md": a_reconstruire_list,
            "git_head_cascade_stats": {
                "total_algorithme_html_publies": len(git_algo_html),
                "total_arbre_json_publies": len(git_arbre_json),
                "algorithmes_git_head_encore_sur_non_audite": len(git_algo_non_audite),
            },
        },
        "diagnostic_distinction": {
            "part_deterministe_reconstructible_immediatement": {
                "nb_ecarts": subtype_counts["ALGO_REBUILD_FROM_AUDITED"],
                "nb_ssp": sum(1 for s in ssp_with_ecarts if "RECONSTRUCTION_DETERMINISTE_ALGO" in s["categories"]),
                "explication": "Algorithmes ABEMC compilés antérieurement sur json_*_à_Auditer alors que les fiches json_*_audité_* existent désormais dans le Master. Une passe déterministe (passation_orcha1.py + algo/reconstruire_un.py + rafraichir_faits.py) résout mécaniquement ces écarts.",
            },
            "part_alignement_chirurgical_noeuds_chiffres_urgences": {
                "nb_ecarts": subtype_counts["CASCADE_CHIFFRE_HORS_FICHE"] + subtype_counts["ALGO_CHIFFRE_OU_CIM_HORS_FICHE"] + subtype_counts["CASCADE_URGENCE_MISMATCH"],
                "ssp_concernes": [
                    {"ssp_id": s["ssp_id"], "code": s["code"], "ecarts": [e for e in s["ecarts"] if e["sous_type"] != "ALGO_REBUILD_FROM_AUDITED"]}
                    for s in ssp_with_ecarts
                    if any(e["sous_type"] != "ALGO_REBUILD_FROM_AUDITED" for e in s["ecarts"])
                ],
                "explication": "Valeurs chiffrées ou niveaux d'urgence dans le JSON/HTML cascade qui divergent de la fiche auditée faisant foi (ex. SSP 144 urgence, SSP 066 20–30%, SSP 075 10 mmol/L, SSP 077 300%, SSP 082 4–6h, SSP 084 6h/8 sem, SSP 090, SSP 094, SSP 098, SSP 104, SSP 173).",
            },
            "part_harmonisation_medicale_inter_fiches_orcha2_vial": harmonisation_medicale_orcha2_vial,
        },
        "ssp_avec_ecarts_detail": ssp_with_ecarts,
        "git_head_algorithmes_sur_non_audite": git_algo_non_audite[:100],
        "plan_correction_vers_zero_ecart": [
            {
                "etape": 1,
                "action": "Corriger l'écart URGENCE isolé sur SSP_144 (F1.15) et les 10 SSP avec écarts CHIFFRE/ALGO-chiffre (066, 075, 077, 082, 084, 090, 094, 098, 104, 173) en alignant chaque nœud sur la fiche auditée faisant foi.",
                "cible": "Cascade-SSP-Trees/ + Master arbre_decisionnel_*",
            },
            {
                "etape": 2,
                "action": "Reconstruire par lot déterministe les 62 algorithmes ABEMC encore marqués 'json_*_à_Auditer' (SSP 039, 064–111, 147–193) + les 8 SSP listés 'À reconstruire maintenant' (001, 002, 047, 048, 050, 052, 053, 111) via passation_orcha1.py + algo/reconstruire_un.py.",
                "cible": "Algorithmes ABEMC & arbres JSON",
            },
            {
                "etape": 3,
                "action": "Exécuter le contrôle bloquant `python concordance_cascade_fiches.py <MASTER>` (sans argument N) et exiger 0 écart global (0 URGENCE / 0 CIM / 0 CHIFFRE / 0 ALGO / 0 SOURCE) avant publication via publier_cascades.py.",
                "cible": "Gate 0-écart bloquant",
            },
            {
                "etape": 4,
                "action": "Traiter en parallèle avec Orcha_2 + Vial les arbitrages médicaux B3/B4 (doses d'urgence, sources étrangères, gabarits 039/133/248, doublon 145/012) sans bloquer la mise à 0 écart technique des cascades déjà auditées.",
                "cible": "Coordination Orcha_2 / Vial",
            },
        ],
    }

    (OUT_DIR / "p1a_cascades_ecarts.json").write_text(
        json.dumps(p1a, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return p1a


# ==============================================================================
# AXE P1.B — CLINICAL SKILLS (A->S->M, #17, CIM-10 ANOMALIES, COMPENDIUM, 3823/3731)
# ==============================================================================
# Table de correspondance chapitre CIM-10 -> systèmes attendus dans Atlas CS
CIM_CHAPTER_SYSTEMS = {
    "A": {"dermato_infect", "digestif", "pneumo", "tete_neuro", "nephro_uro", "gyneco_obs", "orl_stomato", "ped_psy_autre", "cardio_vasc", "loco_rhumato"},
    "B": {"dermato_infect", "digestif", "pneumo", "tete_neuro", "nephro_uro", "gyneco_obs", "orl_stomato", "ped_psy_autre", "hemato_onco_imm"},
    "C": {"hemato_onco_imm", "digestif", "pneumo", "gyneco_obs", "nephro_uro", "dermato_infect", "orl_stomato", "tete_neuro", "endo_metab", "loco_rhumato", "ped_psy_autre"},
    "D": {"hemato_onco_imm", "dermato_infect", "gyneco_obs", "digestif", "endo_metab", "tete_neuro", "loco_rhumato", "nephro_uro", "orl_stomato", "pneumo"},
    "E": {"endo_metab", "ped_psy_autre", "cardio_vasc", "nephro_uro", "digestif", "hemato_onco_imm", "loco_rhumato"},
    "F": {"ped_psy_autre", "tete_neuro"},
    "G": {"tete_neuro", "loco_rhumato", "ped_psy_autre", "orl_stomato"},
    "H": {"orl_stomato", "tete_neuro"},
    "I": {"cardio_vasc", "tete_neuro", "pneumo", "digestif", "nephro_uro", "dermato_infect", "loco_rhumato"},
    "J": {"pneumo", "orl_stomato", "ped_psy_autre", "dermato_infect"},
    "K": {"digestif", "orl_stomato", "ped_psy_autre"},
    "L": {"dermato_infect", "loco_rhumato", "ped_psy_autre", "orl_stomato"},
    "M": {"loco_rhumato", "tete_neuro", "dermato_infect", "ped_psy_autre", "hemato_onco_imm"},
    "N": {"nephro_uro", "gyneco_obs", "endo_metab", "ped_psy_autre"},
    "O": {"gyneco_obs", "ped_psy_autre"},
    "P": {"ped_psy_autre", "gyneco_obs"},
    "Q": {"ped_psy_autre", "cardio_vasc", "nephro_uro", "digestif", "loco_rhumato", "tete_neuro", "gyneco_obs", "orl_stomato", "dermato_infect", "pneumo"},
    "R": {"cardio_vasc", "pneumo", "digestif", "tete_neuro", "nephro_uro", "gyneco_obs", "dermato_infect", "loco_rhumato", "endo_metab", "hemato_onco_imm", "orl_stomato", "ped_psy_autre"},
    "S": {"loco_rhumato", "tete_neuro", "pneumo", "digestif", "cardio_vasc", "nephro_uro", "orl_stomato", "dermato_infect", "gyneco_obs", "ped_psy_autre"},
    "T": {"dermato_infect", "ped_psy_autre", "loco_rhumato", "tete_neuro", "pneumo", "digestif", "cardio_vasc", "nephro_uro", "orl_stomato", "hemato_onco_imm", "endo_metab"},
    "U": {"dermato_infect", "pneumo"},
    "V": {"ped_psy_autre", "loco_rhumato"},
    "W": {"ped_psy_autre", "loco_rhumato"},
    "X": {"ped_psy_autre", "tete_neuro"},
    "Y": {"ped_psy_autre", "dermato_infect", "hemato_onco_imm"},
    "Z": {"ped_psy_autre", "gyneco_obs", "cardio_vasc", "endo_metab", "hemato_onco_imm", "pneumo", "digestif", "nephro_uro", "dermato_infect", "loco_rhumato", "tete_neuro", "orl_stomato"},
}

# Mots-clés attendus dans titre/ssp_nom pour les codes CIM-10 suspects fréquents (fallback)
CIM_KEYWORD_CHECKS = {
    "I21": ("infarct", "sca", "coronar", "stemi", "nstemi", "myocard", "angor", "ischém", "ischem", "cardiaq", "thorac"),
    "I26": ("embol", "pulmon", "thromb", "tvp", "vein"),
    "I50": ("insuffisance cardiaq", "oap", "oedème aigu", "dyspn", "cardiaq", "ic "),
    "I63": ("avc", "accident vascul", "ischém", "cérébr", "cerebr", "ait", "hémipl", "aphas"),
    "I71": ("aort", "anévris", "anevris", "dissect"),
    "J18": ("pneumon", "pneumopath", "infect", "pulmon", "toux", "bronch"),
    "K35": ("appendic", "fosse iliaque", "abdom"),
    "N17": ("rénal", "renal", "ira", "néphr", "nephr", "créat", "anur", "oligur"),
    "N39": ("urin", "cystit", "pyélon", "pyelon", "infect", "incontin"),
    "O00": ("extra-ut", "geu", "ectop", "grossess", "tubair"),
    "F32": ("dépress", "depress", "humeur", "suicid", "trist", "psych"),
    "G00": ("méning", "mening", "lcr", "nuque"),
    "E10": ("diab", "acidocét", "acidocet", "glycém", "glycem", "insul"),
    "E11": ("diab", "glycém", "glycem", "métabol", "metabol", "mode de vie", "obés", "obes"),
}

CIM_VALID_RE = re.compile(r"^[A-TV-Z]\d{2}(?:\.\d{1,2})?$")


def run_p1b():
    cs_wt_index = WT_ROOT / "Clinical_Skills_CS_by_Gemini_Extrem_Training" / "app" / "index.html"
    cs_local_data = LOCAL_ROOT / "Clinical_Skills_CS_by_Gemini_Extrem_Training" / "data"

    html_txt = cs_wt_index.read_text(encoding="utf-8") if cs_wt_index.exists() else ""
    readme_txt = git_show(WT_ROOT, "HEAD:Clinical_Skills_CS_by_Gemini_Extrem_Training/README.md")
    atlas_idx_git_raw = git_show(WT_ROOT, "HEAD:Clinical_Skills_CS_by_Gemini_Extrem_Training/data/atlas_asm_index.json")
    atlas_idx_git = json.loads(atlas_idx_git_raw) if atlas_idx_git_raw.strip() else {}

    atlas_idx_disk_path = cs_local_data / "atlas_asm_index.json"
    atlas_idx_disk = json.loads(atlas_idx_disk_path.read_text(encoding="utf-8")) if atlas_idx_disk_path.exists() else {}

    enr_git_raw = git_show(WT_ROOT, "HEAD:Clinical_Skills_CS_by_Gemini_Extrem_Training/data/atlas_iml_enriched.json")
    enr_git = json.loads(enr_git_raw) if enr_git_raw.strip() else {}
    enr_map = enr_git.get("enriched", {})

    # 1. Compteur 3823 vs 3731
    items_git = atlas_idx_git.get("items", [])
    items_disk = atlas_idx_disk.get("items", [])

    # Charger tous les shards depuis Git HEAD
    shard_names = [
        "cardio_vasc", "dermato_infect", "digestif", "endo_metab",
        "gyneco_obs", "hemato_onco_imm", "loco_rhumato", "nephro_uro",
        "orl_stomato", "ped_psy_autre", "pneumo", "tete_neuro"
    ]
    shard_items = {}
    shard_counts = {}
    compendium_occurrences = {
        "app_index_html": [],
        "readme_md": [],
        "atlas_shards": {"total_hits": 0, "items_affectes": 0, "par_shard": {}, "exemples": []},
        "atlas_iml_enriched": 0,
        "socle_vial_suisse": 0,
        "stations_master_local": 0,
    }

    # Compendium dans app/index.html
    for idx_l, line in enumerate(html_txt.splitlines(), 1):
        if re.search(r"compendium", line, re.I):
            compendium_occurrences["app_index_html"].append({"ligne": idx_l, "extrait": line.strip()[:180]})
    for idx_l, line in enumerate(readme_txt.splitlines(), 1):
        if re.search(r"compendium", line, re.I):
            compendium_occurrences["readme_md"].append({"ligne": idx_l, "extrait": line.strip()[:180]})

    # Compendium dans socle_vial_suisse et atlas_iml_enriched
    socle_raw = git_show(WT_ROOT, "HEAD:Clinical_Skills_CS_by_Gemini_Extrem_Training/data/socle_vial_suisse.json")
    compendium_occurrences["socle_vial_suisse"] = len(re.findall(r"compendium", socle_raw, re.I))
    compendium_occurrences["atlas_iml_enriched"] = len(re.findall(r"compendium", enr_git_raw, re.I))
    st_master_path = cs_local_data / "stations_master.json"
    if st_master_path.exists():
        st_raw = st_master_path.read_text(encoding="utf-8", errors="replace")
        compendium_occurrences["stations_master_local"] = len(re.findall(r"compendium", st_raw, re.I))

    # Analyse des 12 shards : questions_cibles, Compendium CH, longueur, présence de « … ? »
    stats_questions = {
        "total_items_shards": 0,
        "avec_enrichissement_iml_questions_exactes": 0,
        "avec_guillemets_question_patient_natifs": 0,
        "avec_point_interrogation_natif": 0,
        "prose_passive_sans_question_directe": 0,
        "exemples_prose_passive": [],
        "exemples_enrichis_iml": [],
    }

    for sh in shard_names:
        raw = git_show(WT_ROOT, f"HEAD:Clinical_Skills_CS_by_Gemini_Extrem_Training/data/atlas_shards/shard_{sh}.json")
        if not raw.strip():
            continue
        d = json.loads(raw)
        sh_list = d.get("items", [])
        shard_counts[sh] = len(sh_list)
        sh_comp_hits = 0
        for it in sh_list:
            uid = it.get("id")
            shard_items[uid] = it
            stats_questions["total_items_shards"] += 1

            # Compendium check
            it_str = json.dumps(it, ensure_ascii=False)
            c_hits = len(re.findall(r"compendium", it_str, re.I))
            if c_hits > 0:
                sh_comp_hits += c_hits
                compendium_occurrences["atlas_shards"]["total_hits"] += c_hits
                compendium_occurrences["atlas_shards"]["items_affectes"] += 1
                if len(compendium_occurrences["atlas_shards"]["exemples"]) < 8:
                    compendium_occurrences["atlas_shards"]["exemples"].append({
                        "id": uid, "titre": it.get("titre"), "sources_suisses": it.get("sources_suisses", [])
                    })

            # Questions patient #17 check
            enr = enr_map.get(uid)
            if enr and enr.get("questions_cibles_exactes"):
                stats_questions["avec_enrichissement_iml_questions_exactes"] += 1
                if len(stats_questions["exemples_enrichis_iml"]) < 5:
                    stats_questions["exemples_enrichis_iml"].append({
                        "id": uid, "titre": it.get("titre"), "questions": enr["questions_cibles_exactes"][:2]
                    })
            qc = str(it.get("A", {}).get("questions_cibles", "") or "")
            if "«" in qc and "?" in qc:
                stats_questions["avec_guillemets_question_patient_natifs"] += 1
            elif "?" in qc:
                stats_questions["avec_point_interrogation_natif"] += 1
            else:
                stats_questions["prose_passive_sans_question_directe"] += 1
                if len(stats_questions["exemples_prose_passive"]) < 8:
                    stats_questions["exemples_prose_passive"].append({
                        "id": uid, "titre": it.get("titre"), "ssp": it.get("ssp_code"), "questions_cibles": qc[:180]
                    })
        compendium_occurrences["atlas_shards"]["par_shard"][sh] = sh_comp_hits

    # 2. Occurrences de 3 823 / 3 731 dans HTML & README & manifest
    counter_occurrences = []
    for label, txt in [("app/index.html", html_txt), ("README.md", readme_txt)]:
        for idx_l, line in enumerate(txt.splitlines(), 1):
            if re.search(r"3[\s\u00a0\u202f]?823|3[\s\u00a0\u202f]?731", line):
                counter_occurrences.append({"fichier": label, "ligne": idx_l, "extrait": line.strip()[:160]})

    # 3. Détection exhaustive des anomalies SSP <-> CIM-10 (raffinée)
    cim_counter = Counter()
    anomalies_cim = []
    anomalies_by_type = Counter()
    focus_ssp_204 = []
    bare_dx_titles = []

    cim_to_ssps = defaultdict(set)
    cim_to_titles = defaultdict(set)
    for it in items_git:
        cim = str(it.get("cim") or "").strip()
        if cim:
            cim_counter[cim] += 1
            cim_to_ssps[cim].add(it.get("ssp", ""))
            cim_to_titles[cim].add(it.get("titre", ""))

    for it in items_git:
        uid = it.get("id", "")
        ssp_raw = str(it.get("ssp", "") or "")
        m_ssp = re.match(r"SSP\s*(\d+)\s*·\s*([GSFO][\d.]+)", ssp_raw)
        ssp_num = int(m_ssp.group(1)) if m_ssp else shard_items.get(uid, {}).get("ssp_num")
        ssp_code = m_ssp.group(2) if m_ssp else shard_items.get(uid, {}).get("ssp_code", ssp_raw)
        ssp_nom = str(it.get("ssp_nom", "") or "")
        titre = str(it.get("titre", "") or "").strip()
        cim = str(it.get("cim") or "").strip()
        sys_key = str(it.get("systeme", "") or "")
        hay = f"{titre} {ssp_nom}".lower()

        if ssp_num == 204:
            focus_ssp_204.append({"id": uid, "ssp": ssp_raw, "ssp_nom": ssp_nom, "titre": titre, "cim": cim, "systeme": sys_key})

        reasons = []

        # Règle 0 : Titre brut "DX.n" (extraction cassée)
        if re.match(r"^DX\.\d+$", titre):
            reasons.append("TITRE_BRUT_DX_SANS_INTITULE")
            bare_dx_titles.append({"id": uid, "ssp": ssp_raw, "titre": titre, "cim": cim})

        # Règle 1 : CIM manquant, typo tiret (T50-9), ou invalide
        if not cim or cim in ("—", "-", "N/A", "?", "inconnu"):
            reasons.append("CIM_MANQUANT")
        else:
            # Extraire le premier code CIM même dans une plage "F32.2–F32.3" ou "T36–T50 / X60–X64"
            if re.match(r"^[A-TV-Z]\d{2}-\d{1,2}$", cim):
                reasons.append(f"CIM_TYPO_TIRET({cim})")
                first_cim = cim.replace("-", ".")
            else:
                first_cim = re.split(r"[\s,;/–-]+", cim)[0].strip()
                if not CIM_VALID_RE.match(first_cim):
                    reasons.append(f"CIM_FORMAT_INVALIDE({cim})")
                    first_cim = ""

            if first_cim:
                chap = first_cim[0]
                prefix3 = first_cim[:3]

                # Règle 2 : Chapitre CIM-10 incompatible avec le système Atlas
                allowed_sys = CIM_CHAPTER_SYSTEMS.get(chap)
                if allowed_sys and sys_key and sys_key not in allowed_sys:
                    reasons.append(f"CHAPITRE_CIM_{chap}_VS_SYSTEME_{sys_key}")

                # Règle 3 : Code CIM spécifique haute-spécificité sans mot-clé cohérent dans titre/SSP
                if prefix3 in CIM_KEYWORD_CHECKS:
                    kws = CIM_KEYWORD_CHECKS[prefix3]
                    if not any(kw in hay for kw in kws):
                        reasons.append(f"MISMATCH_SEMANTIQUE_{first_cim}_VS_TITRE_SSP")

                # Règle 4 : SSP catégorie O (prévention, mode de vie, administratif) avec code somatique aigu
                if ssp_code.startswith("O") and prefix3 in ("I21", "I26", "I63", "I71", "K35", "J18", "N17", "O00", "G00"):
                    if f"MISMATCH_SEMANTIQUE_{first_cim}_VS_TITRE_SSP" not in reasons:
                        reasons.append(f"SSP_O_AVEC_CIM_AIGU_{first_cim}")

        if reasons:
            for r in reasons:
                base_r = r.split("(")[0]
                anomalies_by_type[base_r] += 1
            anomalies_cim.append({
                "id": uid,
                "ssp_num": ssp_num,
                "ssp_code": ssp_code,
                "ssp_nom": ssp_nom,
                "titre": titre,
                "systeme": sys_key,
                "cim": cim,
                "raisons": reasons,
            })

    # Top 20 codes CIM les plus fréquents (pour détecter les fallbacks massifs)
    top_cim_codes = [
        {"cim": c, "occurrences": n, "nb_ssp_distincts": len(cim_to_ssps[c]), "exemples_titres": sorted(cim_to_titles[c])[:5]}
        for c, n in cim_counter.most_common(25)
    ]

    # Vérification conformité zéro-spoiler ECOS dans app/index.html
    spoiler_checks = {
        "station_numero_xxx_present": bool(re.search(r"Station numéro_", html_txt)),
        "unlockedStations_gate_present": bool(re.search(r"unlockedStations", html_txt)),
        "solution_gate_button_present": bool(re.search(r"Terminer l'exercice|Débloquer", html_txt, re.I)),
        "atlas_tab_is_separate_reference_view": 'data-view="atlas"' in html_txt,
    }

    # Spécification chirurgicale du patch A->S->M + #17
    spec_patch_asm = {
        "constat_actuel_app_index_html": {
            "fonction_clic_maladie": "selectAtlasDiag(uid) (lignes 830-923 de app/index.html)",
            "structure_actuelle": "Affiche une carte résumé (atlasSummaryCard) + un graphe Obsidian 3 colonnes A/S/M (obsidianCanvas). Mais : (1) 99.4% des fiches (sans atlas_iml_enriched) affichent it.A.questions_cibles en prose brute sans vraies questions « … ? » ; (2) absence de bloc 'Synthèse des syndromes cliniques' entre A+S et M (#17) ; (3) pas de distinction visuelle claire entre signes cliquables mécanistiques, questions exactes au patient et justification clinique ; (4) fallback 'Compendium CH' en dur ligne 610 et ligne 877 ; (5) compteur hardcodé '3 823+' ligne 693 vs 3 731 réel.",
            "couverture_enrichie_actuelle": f"{stats_questions['avec_enrichissement_iml_questions_exactes']} / {stats_questions['total_items_shards']} pathologies ({round(100*stats_questions['avec_enrichissement_iml_questions_exactes']/max(1,stats_questions['total_items_shards']), 2)}%)",
        },
        "specification_patch_ui_et_donnees": {
            "1_clic_maladie_layout_ASM_clarifie": [
                "En-tête Pathologie : Titre noir gras Atkinson Hyperlegible Next, badge SSP + lien direct vers Cours audité & Cascade, code CIM-10 vérifié, niveau d'urgence.",
                "Barre de progression A → S → M cliquable (3 étapes numérotées + bandeau de transition 'Synthèse des syndromes cliniques' obligatoire avant M).",
                "Colonne A (Anamnèse ciblée · 00:00–04:30) : Triplet #17 obligatoire par item : [Signe cliquable -> modale mécanisme + RV + piège] + [Question exacte au patient en bulle verbatim « … ? »] + [Justification clinique / DD testé], suivi des Red Flags vitaux en questions fermées courtes.",
                "Bandeau charnière (Fin A + S) : 'Synthèse des syndromes cliniques' (signes positifs + négatifs pertinents regroupés en syndromes nommés reliant les hypothèses hiérarchisées).",
                "Colonne S (Status & Geste verbalisé · 04:30–08:30) : Onglets/blocs IPPA + manœuvres spéciales + script verbatim 'Dire au patient' + média technique IML (PNG/GIF).",
                "Colonne M (Management & Annonce IML · 08:30–13:00) : Hypothèse & DD, Bilan 1re intention/Gold standard, Prise en charge suisse (doses AIPS Swissmedic exclusivement), Annonce verbatim IML.",
            ],
            "2_correctifs_immediats_app_index_html": [
                "Lignes 573 et 610 : remplacer 'pièges Compendium CH' par 'pièges AIPS Swissmedic'.",
                "Ligne 693 : remplacer '3 823+ diagnostics' par un texte dynamique sans chiffre hardcodé (le total réel est 3 823 dans atlas_asm_index.json ; mettre à jour README.md de 3 731 -> 3 823).",
                "Ligne 877 : remplacer fallback 'Référentiel PROFILES / Compendium CH' par 'Référentiel PROFILES / AIPS Swissmedic'.",
                "Ajouter un générateur/normalisateur dans selectAtlasDiag() qui formate chaque entrée de A en triplet #17 (questions « … ? » mises en valeur visuellement) et affiche le bloc Synthèse des syndromes cliniques.",
            ],
            "3_nettoyage_donnees_shards_et_readme": [
                "Remplacer toutes les mentions 'Compendium CH' / 'Compendium' dans atlas_shards/*.json (3 734 occurrences sur 2 420 items), atlas_shards_js/*.js, atlas_iml_enriched.json, socle_vial_suisse.json par 'AIPS Swissmedic' (avec vérification AIPS pour toute posologie).",
                "Corriger les 65 titres bruts 'DX.n', les typos de tiret CIM (ex. T50-9 -> T50.9), les 196 CIM manquants et les associations SSP <-> CIM-10 erronées (ex. SSP 204 ↔ I21.9) en re-mappant depuis les fiches auditées Master.",
                "Aligner README.md (3 occurrences '3 731' -> '3 823'), atlas_asm_index.json (3 823) et app/index.html sur le compteur unique 3 823.",
                "Reconstruire cs_bundle.js après nettoyage des shards afin que le mode file:// et le mode GitHub Pages soient 100 % synchrones.",
            ],
            "4_garantie_zero_spoiler_ECOS": "Aucune modification des vues verrouillées (Onglets 1, 3, 4 : Station numéro_XXX + Solution Gate). Le bouton d'aide '?' ajouté en en-tête explique explicitement la séparation entre les onglets d'entraînement aveugle (1–4) et l'Atlas de révision A→S→M (onglet 5).",
        },
    }

    p1b = {
        "generated_at": NOW_ISO,
        "wt_head_commit": git_rev_parse(WT_ROOT),
        "compteur_3823_vs_3731": {
            "git_head_atlas_index_total_diagnostics": atlas_idx_git.get("total_diagnostics"),
            "git_head_atlas_index_len_items": len(items_git),
            "git_head_somme_12_shards": sum(shard_counts.values()),
            "local_disk_atlas_index_total_diagnostics": atlas_idx_disk.get("total_diagnostics"),
            "local_disk_atlas_index_len_items": len(items_disk),
            "repartition_par_shard_git_head": shard_counts,
            "occurrences_hardcodees_3823_ou_3731": counter_occurrences,
            "diagnostic": f"Le total réel dans atlas_asm_index.json (Git HEAD et disque) et la somme des 12 shards est exactement {len(items_git)} pathologies (total_diagnostics={atlas_idx_git.get('total_diagnostics')}). C'est README.md qui affiche encore l'ancien compteur obsolète '3 731' (3 occurrences, écart de {len(items_git)-3731} pathologies), tandis que app/index.html ligne 693 hardcode '3 823+' au lieu de lire dynamiquement ATLAS_INDEX.total_diagnostics.",
        },
        "compendium_ch_audit": compendium_occurrences,
        "anamnese_questions_patient_17_audit": stats_questions,
        "anomalies_ssp_cim_resume": {
            "total_items_scannes": len(items_git),
            "total_anomalies_detectees": len(anomalies_cim),
            "titres_bruts_DX_sans_intitule": len(bare_dx_titles),
            "repartition_par_raison": dict(anomalies_by_type),
            "focus_ssp_204": focus_ssp_204,
            "top_25_codes_cim_frequents": top_cim_codes,
        },
        "anomalies_ssp_cim_detail": anomalies_cim,
        "conformite_zero_spoiler_ecos": spoiler_checks,
        "specification_patch_asm": spec_patch_asm,
    }

    (OUT_DIR / "p1b_clinical_skills_asm_audit.json").write_text(
        json.dumps(p1b, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return p1b


# ==============================================================================
# AXE P1.C — BOUTON D'AIDE '?' CONCIS SUR CHAQUE ESPACE
# ==============================================================================
CANONICAL_CSS = """.aide-btn{font:700 13px "Atkinson Hyperlegible Next",system-ui,sans-serif;padding:5px 11px;border-radius:999px;border:1.5px solid #b9cde0;background:#fff;color:#12304f;cursor:pointer}
.aide-btn:hover{border-color:#1a62d6;background:#eaf2ff}
.aide-box{display:none;background:#fff;border:1.5px solid #b9cde0;border-left:4px solid #1a62d6;border-radius:12px;padding:11px 15px;margin:8px 0 14px;font-size:13.5px;color:#1d2733;font-family:"Atkinson Hyperlegible Next",system-ui,sans-serif}
.aide-box.open{display:block}.aide-box ul{margin:4px 0 0;padding-left:18px}.aide-box li{margin:3px 0}"""

CANONICAL_JS = """(function(){var btn=document.getElementById("aideBtn"),box=document.getElementById("aideBox");if(btn&&box){btn.addEventListener("click",function(){var o=box.classList.toggle("open");btn.setAttribute("aria-expanded",String(o));});}})();"""


def detect_help_button(html_text: str):
    if not html_text:
        return False, "Fichier introuvable ou non chargé"
    has_aide_btn = bool(re.search(r'class=["\'][^"\']*aide-btn|id=["\']aideBtn', html_text, re.I))
    has_mode_emploi = bool(re.search(r"\?\s*Mode d['’]emploi|aide-box", html_text, re.I))
    has_other_help = bool(re.search(r"id=['\"]btnAide|aria-label=['\"][^'\"]*aide", html_text, re.I))
    if has_aide_btn and has_mode_emploi:
        return True, "Présent (modèle canonique .aide-btn + .aide-box)"
    if has_aide_btn or has_other_help:
        return True, "Présent (variante détectée)"
    return False, "Absent"


def make_aide_snippet(bullets):
    li_html = "\n    ".join(f"<li>{b}</li>" for b in bullets)
    html_block = (
        '<button type="button" class="aide-btn" id="aideBtn" aria-expanded="false">? Mode d\'emploi</button>\n'
        '<div class="aide-box" id="aideBox">\n'
        '  <b>Comment utiliser cet espace :</b>\n'
        '  <ul>\n'
        f'    {li_html}\n'
        '  </ul>\n'
        '</div>'
    )
    return {
        "css": CANONICAL_CSS,
        "html": html_block,
        "js": CANONICAL_JS,
    }


def run_p1c():
    # Définition exhaustive des espaces des 2 dépôts
    espaces_spec = [
        # --- Dépôt 1 : organigramme-examen-federal ---
        {
            "espace": "Lanceur Réseau (Porte d'entrée)",
            "depot": "organigramme-examen-federal",
            "url_publiee": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/index.html",
            "fichier_source": "reseau/index.html",
            "source_mode": "wt_file",
            "bullets": [
                "<b>Choisissez une plateforme</b> parmi les 7 espaces de révision (Pentade, Pharmacologie, Cours SSP, Espace QCMs, Paraclinique, Transversal, Jeu 45 Spec) avec leur jauge d'avancement.",
                "<b>Suivez les veilles officielles</b> (examen fédéral EFMH et MEBEKO) et ouvrez <b>Ma progression</b> pour consulter votre plan sur 14 jours.",
                "La <b>barre commune</b> en haut de chaque page permet de basculer d'une plateforme à l'autre sans perdre votre progression."
            ],
        },
        {
            "espace": "Cours SSP · Examen (Index des 248 SSP)",
            "depot": "organigramme-examen-federal",
            "url_publiee": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cours-ssp/index.html",
            "fichier_source": "reseau/cours/index.html",
            "source_mode": "wt_file",
            "bullets": [
                "<b>Cours audité</b> ouvre la vue d'ensemble (Phase A) puis chaque diagnostic différentiel en 14 points, avec sources suisses, fiches médicaments PK/PD et vignettes QCM.",
                "<b>Cascade</b> ouvre l'arbre de raisonnement clinique pas à pas (oui/non) menant directement au diagnostic.",
                "Filtrez par mot-clé, code PROFILES (ex. <code>S4.1</code>) ou statut, et survolez les diagnostics pour utiliser les ponts « Aller à » vers QCM, Paraclinique et Pharmacologie."
            ],
        },
        {
            "espace": "Cours SSP · Lecteur de cours audité",
            "depot": "organigramme-examen-federal",
            "url_publiee": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cours-ssp/lecteur.html",
            "fichier_source": "reseau/cours/lecteur.html",
            "source_mode": "wt_file",
            "bullets": [
                "Sélectionnez <b>Phase A</b> (vue d'ensemble) ou un <b>diagnostic différentiel (DX)</b> dans la colonne de gauche ; le plan en tuiles à droite permet de sauter directement à une section.",
                "Ajustez la taille du texte (<b>A− / A+</b>), survolez les termes soulignés pour ouvrir les définitions ou les ponts <b>« Aller à »</b>, et imprimez en couleur si besoin.",
                "Votre lecture est enregistrée automatiquement section par section dans <b>Ma progression</b> et alimente l'Organigramme."
            ],
        },
        {
            "espace": "Espace QCMs (Anthropic · Gemini · xAI)",
            "depot": "organigramme-examen-federal",
            "url_publiee": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/qcm.html",
            "fichier_source": "reseau/qcm.html",
            "source_mode": "wt_file",
            "bullets": [
                "Filtrez par <b>producteur</b> (Anthropic, Gemini, xAI), catégorie <b>G/S/F/O</b>, code SSP ou mot-clé pour lancer une série ciblée.",
                "Répondez avant d'afficher la correction : les ponts <b>« Aller à »</b> (cours, cascade, pharmaco) n'apparaissent qu'après validation pour ne jamais souffler la réponse.",
                "Chaque score est sauvegardé par SSP dans <b>Ma progression</b> et identifie automatiquement vos SSP faibles à retravailler."
            ],
        },
        {
            "espace": "Tableau de bord Progression Unifiée",
            "depot": "organigramme-examen-federal",
            "url_publiee": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/progres.html",
            "fichier_source": "reseau/progres.html",
            "source_mode": "wt_file",
            "bullets": [
                "Consultez votre couverture des <b>248 SSP</b> (G/S/F/O), votre temps de lecture sur 14 jours et vos scores QCM cumulés par SSP et par producteur.",
                "Suivez les <b>conseils personnalisés</b> et le <b>plan 14 jours</b> générés automatiquement selon vos SSP non couverts ou faibles.",
                "La mémoire vit localement dans ce navigateur : utilisez <b>Exporter / Importer</b> chaque semaine pour sauvegarder votre progression."
            ],
        },
        {
            "espace": "Organigramme 248 SSP (app_v2.html)",
            "depot": "organigramme-examen-federal",
            "url_publiee": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/app_v2.html",
            "fichier_source": "app_v2.html",
            "source_mode": "wt_file",
            "bullets": [
                "Planifiez vos révisions sur les <b>248 SSP</b> avec la vue <b>14 jours</b>, vos séances accomplies et les conseils du jour synchronisés depuis vos lectures.",
                "Cliquez sur un SSP pour ouvrir son cours audité, sa cascade décisionnelle ou marquer une séance comme terminée.",
                "Utilisez la sauvegarde/exportation JSON pour archiver votre planning et le restaurer sur un autre appareil."
            ],
        },
        {
            "espace": "Cascades Décisionnelles ABEMC (Index)",
            "depot": "organigramme-examen-federal",
            "url_publiee": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cascades/index.html",
            "fichier_source": "Cascade-SSP-Trees/index.html",
            "source_mode": "wt_git",
            "bullets": [
                "Cherchez un SSP par code ou symptôme pour ouvrir son <b>algorithme binaire ABEMC</b> : l'étage É1 écarte les urgences vitales, le moyeu É2 oriente, et les quadrants É3 tranchent par oui/non.",
                "Survolez les termes sémiologiques soulignés pour afficher leur définition immédiate ; cliquez sur une conclusion pour ouvrir la fiche <b>DX</b> correspondante.",
                "L'impression conserve les couleurs et ajoute automatiquement le glossaire des termes sémiologiques de la carte."
            ],
        },
        {
            "espace": "Clinical Skills (CS · ECOS — 5 onglets)",
            "depot": "organigramme-examen-federal",
            "url_publiee": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/clinical-skills/app/index.html",
            "fichier_source": "Clinical_Skills_CS_by_Gemini_Extrem_Training/app/index.html",
            "source_mode": "wt_file",
            "bullets": [
                "Les onglets <b>1 à 4</b> (Coach, Socle, Épreuves Blanches, Simulateur 2:00+13:00) fonctionnent en mode <b>zéro-spoiler IML</b> : le diagnostic et la grille restent verrouillés jusqu'au bouton « Terminer &amp; Débloquer ».",
                "L'onglet <b>5 · Atlas 3D A→S→M</b> sert à la révision libre : cliquez sur une maladie pour parcourir <b>A</b> (questions exactes au patient « … ? »), <b>S</b> (status &amp; geste verbalisé) et <b>M</b> (management suisse AIPS).",
                "Filtrez par système, topographie 3D ou badge <b>TOP STAT CH</b>, et marquez les pathologies maîtrisées pour suivre votre avancement."
            ],
        },
        {
            "espace": "Banque QCM ChatGPT (A, K′, menus longs)",
            "depot": "organigramme-examen-federal",
            "url_publiee": "https://vialdjoukang-spec.github.io/organigramme-examen-federal/banque-qcm/index.html",
            "fichier_source": "QCMs_A_K'_Menus_Long_Chatgpt/index.html",
            "source_mode": "wt_git",
            "bullets": [
                "Entraînez-vous sur les formats officiels de l'EFMH suisse : questions à choix simple (<b>Type A</b>), vraies/fausses multiples (<b>Type K′</b>) et <b>menus longs</b>.",
                "Sélectionnez un thème ou lancez un examen blanc chronométré, puis validez pour lire les justifications détaillées.",
                "Revenez à tout moment vers l'Espace QCMs ou les Cours SSP via la barre commune en haut de l'écran."
            ],
        },
        # --- Dépôt 2 : Jeux_45_Spec ---
        {
            "espace": "Sciences fondamentales (Pentade — Plan)",
            "depot": "Jeux_45_Spec",
            "url_publiee": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/plans/pentade.html",
            "fichier_source": "jeux/plans/pentade.html",
            "local_fallback": "conception/html/tetrade.html",
            "source_mode": "jeux_live_and_local",
            "bullets": [
                "Explorez l'architecture des <b>5 disciplines fondamentales</b> : anatomie, physiologie, sémiologie, physiopathologie et pharmacologie.",
                "Cliquez sur un module ou un lot pour consulter son état d'avancement et les concepts clés reliés aux 248 SSP.",
                "Survolez les termes médicaux soulignés pour sauter vers les cours SSP, la pharmacologie ou la paraclinique."
            ],
        },
        {
            "espace": "Pharmacologie systémique (Réseau AIPS)",
            "depot": "Jeux_45_Spec",
            "url_publiee": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/pharmaco-reseau/",
            "fichier_source": "jeux/pharmaco-reseau/index.html",
            "local_fallback": "conception/prototypes/pharmaco-reseau/index.html",
            "source_mode": "jeux_live_and_local",
            "bullets": [
                "Naviguez dans le réseau interactif par <b>pathologie, classe thérapeutique ou molécule</b> pour afficher mécanisme d'action, indications et posologies vérifiées <b>AIPS Swissmedic</b>.",
                "Utilisez la recherche pour ouvrir directement une molécule ou un système (cardiovasculaire complet ; autres systèmes en déploiement progressif).",
                "Cliquez sur les liens croisés pour basculer vers le cours SSP ou la cascade décisionnelle associée."
            ],
        },
        {
            "espace": "Pharmacologie systémique (Plan de conception)",
            "depot": "Jeux_45_Spec",
            "url_publiee": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/plans/pharmacologie.html",
            "fichier_source": "jeux/plans/pharmacologie.html",
            "local_fallback": "conception/html/pharmacologie.html",
            "source_mode": "jeux_live_and_local",
            "bullets": [
                "Consultez la cartographie des <b>14 systèmes pharmacologiques</b> et la couverture de vérification sur l'export officiel <b>AIPS Swissmedic</b>.",
                "Ouvrez le <b>Réseau Pharmacologie</b> pour réviser les classes et molécules déjà publiées.",
                "Utilisez les ponts « Aller à » pour relier chaque classe médicamenteuse aux diagnostics différentiels des cours SSP."
            ],
        },
        {
            "espace": "Paraclinique (Choisir, lire, interpréter)",
            "depot": "Jeux_45_Spec",
            "url_publiee": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/paraclinique/",
            "fichier_source": "jeux/paraclinique/index.html",
            "local_fallback": "conception/html/paraclinique.html",
            "source_mode": "jeux_live_and_local",
            "bullets": [
                "Choisissez un organe ou un examen pour réviser les <b>indications de 1re intention, le Gold standard</b> et les critères d'interprétation normal vs pathologique.",
                "Basculez entre <b>Imagerie, Explorations fonctionnelles et Biologie</b> selon le bilan à prescrire.",
                "Les ponts « Aller à » vous ramènent directement vers le cours SSP et la cascade où l'examen tranche le diagnostic."
            ],
        },
        {
            "espace": "Biologie clinique (Valeurs SI & syndromes)",
            "depot": "Jeux_45_Spec",
            "url_publiee": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/biologie-site/",
            "fichier_source": "jeux/biologie-site/index.html",
            "local_fallback": "conception/html/paraclinique.html",
            "source_mode": "jeux_live_and_local",
            "bullets": [
                "Recherchez une <b>analyse biologique</b> ou un <b>syndrome biologique</b> pour consulter les normes suisses en unités SI et les seuils d'alerte.",
                "Comparez les profils étiologiques et les pièges pré-analytiques avant de prescrire un bilan de 2e intention.",
                "Utilisez les liens croisés pour ouvrir les diagnostics différentiels et les cascades SSP correspondants."
            ],
        },
        {
            "espace": "Sciences transversales (Leçons & pratique)",
            "depot": "Jeux_45_Spec",
            "url_publiee": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/transversal-site/",
            "fichier_source": "jeux/transversal-site/index.html",
            "local_fallback": "projets/3_Transversal_Discip/chantier.html",
            "source_mode": "jeux_live_and_local",
            "bullets": [
                "Parcourez les leçons auditées de <b>droit médical suisse (LAMal, LAA, LAI, PAFA), éthique, santé publique et médecine légale</b>.",
                "Filtrez par thème ou ouvrez une leçon directe (<code>#lecon=…</code>) pour réviser les règles exigées à l'EFMH.",
                "Combinez ces repères avec les stations <b>Clinical Skills</b> pour sécuriser vos annonces et obligations légales."
            ],
        },
        {
            "espace": "Jeu 45 Spec (MedSuisse Arena 45)",
            "depot": "Jeux_45_Spec",
            "url_publiee": "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/arene45/",
            "fichier_source": "jeux/arene45/index.html",
            "local_fallback": "00_existant/jeu_45_specialites_suisse.html",
            "source_mode": "jeux_live_and_local",
            "bullets": [
                "Sélectionnez une des <b>45 spécialités médicales</b> pour enchaîner des cas rapides et tester vos réflexes diagnostiques et thérapeutiques.",
                "Validez chaque réponse pour consulter la correction et les ponts <b>« Aller à »</b> vers les fiches de cours SSP correspondantes.",
                "Vos résultats alimentent automatiquement votre tableau de bord <b>Ma progression</b>."
            ],
        },
    ]

    matrice = []
    stats = Counter()
    jeux_head = git_rev_parse(JEUX_ROOT)

    for sp in espaces_spec:
        html_content = ""
        source_checked = ""
        http_status = None

        if sp["source_mode"] == "wt_file":
            p = WT_ROOT / sp["fichier_source"]
            if p.exists():
                html_content = p.read_text(encoding="utf-8", errors="replace")
                source_checked = str(p)
            else:
                html_content = git_show(WT_ROOT, f"HEAD:{sp['fichier_source']}")
                source_checked = f"git HEAD:{sp['fichier_source']}"
        elif sp["source_mode"] == "wt_git":
            html_content = git_show(WT_ROOT, f"HEAD:{sp['fichier_source']}")
            source_checked = f"git HEAD:{sp['fichier_source']}"
        elif sp["source_mode"] == "jeux_live_and_local":
            # 1) Essayer fichier local dans Jeux_45_Spec
            p_exact = JEUX_ROOT / sp["fichier_source"]
            if p_exact.exists():
                html_content = p_exact.read_text(encoding="utf-8", errors="replace")
                source_checked = str(p_exact)
            else:
                # 2) Vérifier la page publiée en ligne (lecture seule HTTP) car le clone local Jeux_45_Spec est en retard (commit f89a8f61)
                status, body = fetch_url_text(sp["url_publiee"], timeout=8)
                http_status = status
                if status == 200 and body:
                    html_content = body
                    source_checked = f"LIVE GitHub Pages ({sp['url_publiee']}) [note: clone local Jeux_45_Spec au commit {jeux_head[:8]} ne contient pas jeux/]"
                else:
                    p_fb = JEUX_ROOT / sp.get("local_fallback", "")
                    if p_fb.exists():
                        html_content = p_fb.read_text(encoding="utf-8", errors="replace")
                        source_checked = f"Fallback local {p_fb} (HTTP live={status})"
                    else:
                        source_checked = f"Absent localement (clone {jeux_head[:8]}) et HTTP live={status}"

        present, detail = detect_help_button(html_content)
        stats["present" if present else "absent"] += 1
        stats[f"{sp['depot']}_{'present' if present else 'absent'}"] += 1

        # Repérer le point d'insertion optimal dans le HTML si absent
        insertion_hint = "Déjà en place (modèle canonique)" if present else "Insérer le bouton .aide-btn dans l'en-tête principal (barre titre/top) et .aide-box juste en dessous ; ajouter CSS dans <style> et script toggle avant </body>."
        if not present and html_content:
            if "<header" in html_content.lower():
                insertion_hint = "Insérer <button class=\"aide-btn\" id=\"aideBtn\"> dans <header> (à droite du titre) et <div class=\"aide-box\" id=\"aideBox\"> juste après </header>."
            elif "<h1" in html_content.lower():
                insertion_hint = "Envelopper <h1> et <button class=\"aide-btn\" id=\"aideBtn\"> dans un conteneur flex .top, et placer <div class=\"aide-box\" id=\"aideBox\"> immédiatement après."

        matrice.append({
            "espace": sp["espace"],
            "depot": sp["depot"],
            "url_publiee": sp["url_publiee"],
            "fichier_source": sp["fichier_source"],
            "source_verifiee": source_checked,
            "http_status_live": http_status,
            "bouton_aide_present": "oui" if present else "non",
            "detail_detection": detail,
            "point_insertion_recommande": insertion_hint,
            "texte_aide_concis_3_puces": sp["bullets"],
            "snippet_pret_a_injecter": None if present else make_aide_snippet(sp["bullets"]),
        })

    p1c = {
        "generated_at": NOW_ISO,
        "wt_head_commit": git_rev_parse(WT_ROOT),
        "jeux_local_head_commit": jeux_head,
        "modele_canonique": {
            "source": "reseau/cours/index.html (lignes 12-15, 41-50, 60)",
            "css": CANONICAL_CSS,
            "js": CANONICAL_JS,
        },
        "resume_chiffre": {
            "total_espaces_scannes": len(matrice),
            "espaces_avec_bouton_aide": stats["present"],
            "espaces_sans_bouton_aide": stats["absent"],
            "par_depot": {
                "organigramme-examen-federal": {
                    "presents": stats["organigramme-examen-federal_present"],
                    "absents": stats["organigramme-examen-federal_absent"],
                },
                "Jeux_45_Spec": {
                    "presents": stats["Jeux_45_Spec_present"],
                    "absents": stats["Jeux_45_Spec_absent"],
                },
            },
        },
        "matrice_espaces": matrice,
    }

    (OUT_DIR / "p1c_boutons_aide_espaces.json").write_text(
        json.dumps(p1c, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return p1c


def main():
    print("[1/3] Exécution Axe P1.A — Cascades ABEMC...")
    p1a = run_p1a()
    r1 = p1a["resume_chiffre"]
    print(f"  -> {r1['ssp_audites_avec_cascade_dans_concordance']} SSP audités · {r1['total_ecarts_actuels']} écarts ({r1['repartition_par_type']}) · {r1['ssp_avec_ecarts']} SSP concernés")

    print("[2/3] Exécution Axe P1.B — Clinical Skills A->S->M...")
    p1b = run_p1b()
    c1b = p1b["compteur_3823_vs_3731"]
    q1b = p1b["anamnese_questions_patient_17_audit"]
    a1b = p1b["anomalies_ssp_cim_resume"]
    print(f"  -> Index Git: {c1b['git_head_atlas_index_len_items']} | Disque: {c1b['local_disk_atlas_index_len_items']} | Compendium shards: {p1b['compendium_ch_audit']['atlas_shards']['total_hits']} hits ({p1b['compendium_ch_audit']['atlas_shards']['items_affectes']} items)")
    print(f"  -> Questions #17: {q1b['avec_enrichissement_iml_questions_exactes']} enrichis, {q1b['avec_guillemets_question_patient_natifs']} natifs «?», {q1b['prose_passive_sans_question_directe']} prose passive")
    print(f"  -> Anomalies SSP<->CIM: {a1b['total_anomalies_detectees']} / {a1b['total_items_scannes']} ({a1b['repartition_par_raison']})")

    print("[3/3] Exécution Axe P1.C — Boutons d'aide '?'...")
    p1c = run_p1c()
    r1c = p1c["resume_chiffre"]
    print(f"  -> {r1c['total_espaces_scannes']} espaces scannés : {r1c['espaces_avec_bouton_aide']} avec '?' | {r1c['espaces_sans_bouton_aide']} sans '?'")
    print("OK — 3 JSON générés dans", OUT_DIR)


if __name__ == "__main__":
    main()
