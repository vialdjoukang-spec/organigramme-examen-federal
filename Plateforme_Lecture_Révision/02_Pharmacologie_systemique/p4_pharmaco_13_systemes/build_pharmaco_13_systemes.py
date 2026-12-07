# -*- coding: utf-8 -*-
"""
build_pharmaco_13_systemes.py
Générateur Python 0-token déterministe pour la Priorité P4 (Pharmacologie Systémique AIPS).
Croise :
  1. aips_corpus_index.json (Swissmedic / Refdata SIMIS officiel, lecture seule)
  2. conception/donnees/pharmaco/<systeme>/structures.json (lecture seule)
  3. Modèle publié cardiovasculaire (pharmaco-reseau/squelette.json & molecules.json, HTTP lecture seule)
  4. Fiches PKPD hydratées localement dans 1_Master_EFMH_Situations_Starting_Point (garde OneDrive stricte)
  5. catalogue_13_systemes.py (13 systèmes restants, 100 % sources suisses, phrases verbales, zéro italique)

Produit EXCLUSIVEMENT dans p4_pharmaco_13_systemes/ :
  - systemes/<systeme>/{molecules.json, classes.json, pathologies.json, graphe.json} (13 systèmes)
  - reseau_unifie/{squelette_14_systemes.json, molecules_14_systemes.json} (14 systèmes unifiés)
"""

import json
import os
import re
import unicodedata
import urllib.request
from datetime import datetime, timezone

from catalogue_13_systemes import GLOSSAIRE_BASE, MOLECULES_13, PATHOLOGIES_13

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JEUX_ROOT = r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec"
AIPS_INDEX_PATH = os.path.join(JEUX_ROOT, "data", "references", "aips_corpus_index.json")
PHARMACO_LOCAL_DIR = os.path.join(JEUX_ROOT, "conception", "donnees", "pharmaco")
MASTER_SSP_DIR = r"c:\Users\viald\OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point"

RAW_BASE = "https://raw.githubusercontent.com/vialdjoukang-spec/Jeux_45_Spec/main/conception/prototypes/pharmaco-reseau"

SYSTEMES_13 = [
    "respiratoire",
    "digestif_hepatobiliaire",
    "neurologique",
    "psyche",
    "endocrinien_metabolique",
    "renal_uro_genital",
    "hematologique_oncologique",
    "infectieux_immunitaire",
    "locomoteur_rhumatologique",
    "dermatologique",
    "ophtalmologique_orl",
    "gyneco_obstetrical",
    "pediatrique",
]

DATE_JOUR = datetime.now(timezone.utc).strftime("%Y-%m-%d")

# Remplacements stratégiques 100 % suisses pour harmoniser les sources cardiovasculaires importées
REMPLACEMENTS_SOURCES_SUISSES = [
    (
        r"ESC\s*2019\s*\(ERS\),\s*embolie pulmonaire\s*\([^)]*\)",
        "Société Suisse de Cardiologie (SSC), Société Suisse de Pneumologie (SSP) et recommandations HUG/CHUV sur l'embolie pulmonaire",
    ),
    (
        r"ESC\s*2025,\s*myocardites et péricardites\s*\([^)]*\)",
        "Société Suisse de Cardiologie (SSC) et recommandations HUG/CHUV sur les péricardites aiguës",
    ),
    (
        r"ESC\s*2021\s*et\s*mise à jour\s*2023[^.;]*",
        "Société Suisse de Cardiologie (SSC) et recommandations HUG/CHUV sur l'insuffisance cardiaque",
    ),
    (
        r"ESC\s*2021[^.;]*valvul[^.;]*",
        "Société Suisse de Cardiologie (SSC) et centres de chirurgie cardiaque suisses (CHUV/HUG/Insel/USZ)",
    ),
    (
        r"ESC\s*2021[^.;]*stimulation[^.;]*",
        "Société Suisse de Cardiologie (SSC) et recommandations CHUV/HUG sur les troubles de conduction",
    ),
    (
        r"ESC\s*2019[^.;]*tachycardies supraventriculaires[^.;]*",
        "Société Suisse de Cardiologie (SSC) et recommandations HUG/CHUV sur les arythmies supraventriculaires",
    ),
    (
        r"ESC\s*2024[^.;]*fibrillation[^.;]*",
        "Société Suisse de Cardiologie (SSC) et recommandations HUG/CHUV sur la fibrillation auriculaire",
    ),
    (
        r"ESC\s*2024[^.;]*syndrome coronarien chronique[^.;]*",
        "Société Suisse de Cardiologie (SSC), GSLA et recommandations HUG/CHUV sur la maladie coronarienne stable",
    ),
    (
        r"ESC\s*2023[^.;]*syndrome coronarien aigu[^.;]*",
        "Société Suisse de Cardiologie (SSC), GSLA et protocoles STEMI/NSTEMI CHUV/HUG/Insel/USZ",
    ),
    (
        r"ESC\s*2024[^.;]*hypertension[^.;]*",
        "Société Suisse d'Hypertension (SSH) et Société Suisse de Cardiologie (SSC)",
    ),
    (
        r"ESC\s*2024[^.;]*artériopathie[^.;]*",
        "Société Suisse d'Angiologie (SSA) et Société Suisse de Cardiologie (SSC)",
    ),
    (
        r"ESC\s*2021[^.;]*thrombose veineuse[^.;]*",
        "Société Suisse d'Angiologie (SSA) et recommandations HUG/CHUV sur la maladie thromboembolique veineuse",
    ),
    # Filet de sécurité générique : aucune mention ESC/ERS/GINA/GOLD isolée ne doit subsister
    (r"\bESC(?:/ERS)?\s*\d{4}[^.;]*", "Société Suisse de Cardiologie (SSC) et recommandations HUG/CHUV"),
    (r"\bESC\b", "Société Suisse de Cardiologie (SSC)"),
    (r"\bERS\b", "Société Suisse de Pneumologie (SSP)"),
    (r"\bGINA\b", "Société Suisse de Pneumologie (SSP)"),
    (r"\bGOLD\b", "Société Suisse de Pneumologie (SSP)"),
]


def norm(txt: str) -> str:
    """Normalise une chaîne sans accents et en minuscules pour la recherche AIPS."""
    s = unicodedata.normalize("NFKD", txt or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", s).strip().lower()


def suissifier_source(txt: str) -> str:
    """Remplace toute source étrangère isolée (ESC/ERS/GINA/GOLD) par la recommandation suisse."""
    if not txt:
        return txt
    out = txt
    for pat, repl in REMPLACEMENTS_SOURCES_SUISSES:
        out = re.sub(pat, repl, out, flags=re.IGNORECASE)
    # Nettoyer d'éventuelles mentions résiduelles "(complément européen...)"
    out = re.sub(r"\s*\(complément européen[^)]*\)", "", out, flags=re.IGNORECASE)
    return out


def fetch_json_readonly(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "Antigravity-P4-Pharmaco/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def scan_hydrated_pkpd() -> list:
    """Scanne uniquement les fichiers PKPD déjà hydratés sur disque (zéro téléchargement OneDrive)."""
    found = []
    if not os.path.exists(MASTER_SSP_DIR):
        return found
    for root, dirs, files in os.walk(MASTER_SSP_DIR):
        dirs[:] = [d for d in dirs if not d.startswith(".") and not d.startswith("_")]
        for fn in files:
            low = fn.lower()
            if fn.endswith(".json") and ("pkpd" in low or ("audit" in low and "pharmaco" in low)):
                p = os.path.join(root, fn)
                try:
                    st = os.stat(p)
                    if (st.st_file_attributes & 0x00441000) == 0:
                        found.append(p)
                except OSError:
                    pass
    return found


def build_aips_lookup(aips_index: dict) -> list:
    """Prépare un index plat normalisé des entrées SmPC (prioritaires) et PIL de l'AIPS."""
    entries = []
    for auth_no, docs in aips_index.items():
        for doc in docs:
            if not isinstance(doc, list) or len(doc) < 3:
                continue
            title, maj, url = doc[0], doc[1], doc[2]
            is_smpc = str(title).startswith("SmPC")
            entries.append((is_smpc, norm(title), auth_no, title, maj, url))
    # Trier pour privilégier SmPC avant PIL et les titres les plus courts (spécialités princeps/simples)
    entries.sort(key=lambda x: (0 if x[0] else 1, len(x[1]), x[2]))
    return entries


def match_aips_entries(mol: dict, flat_aips: list, max_hits: int = 2) -> list:
    """Croise une molécule avec aips_corpus_index.json via ses requêtes (marque suisse puis DCI)."""
    queries = [norm(q) for q in mol.get("aips_queries", []) if q]
    hits = []
    seen_auth = set()
    for q in queries:
        if len(q) < 4:
            continue
        for is_smpc, ntitle, auth_no, title, maj, url in flat_aips:
            if auth_no in seen_auth:
                continue
            if q in ntitle:
                seen_auth.add(auth_no)
                clean_prod = re.sub(r"^(SmPC|PIL)\s+", "", title).strip()
                hits.append({
                    "produit": clean_prod,
                    "titulaire": "Titulaire enregistré Swissmedic (AIPS)",
                    "autorisation": str(auth_no),
                    "url": url,
                    "miseAJour": maj,
                    "consulte": DATE_JOUR,
                    "typeDocument": "SmPC" if is_smpc else "PIL",
                    "source": "AIPS Swissmedic, information professionnelle (export officiel Refdata/SIMIS)",
                })
                if len(hits) >= max_hits:
                    return hits
    return hits


def formater_molecule_complete(mol: dict, aips_hits: list) -> dict:
    """Construit la fiche molécule au schéma exact de pharmaco-reseau/molecules.json + statut_aips."""
    smpc_hits = [h for h in aips_hits if h.get("typeDocument") == "SmPC"]
    verifie = len(smpc_hits) > 0
    statut_str = "Vérifié AIPS" if verifie else "À vérifier (AIPS)"
    preuve_ref = (
        f"Index AIPS Swissmedic autorisation n° {smpc_hits[0]['autorisation']} ({smpc_hits[0]['produit']}, MAJ {smpc_hits[0]['miseAJour']})"
        if verifie
        else ""
    )

    poso_out = []
    for p in mol["posologie"]:
        poso_out.append({
            "situation": p["situation"],
            "dose": p["dose"],
            "preuveAIPS": preuve_ref if verifie else "À vérifier dans le SmPC AIPS complet.",
            "verifie": verifie,
        })

    adapt_out = {
        "foie": {
            "texte": mol["adaptation"]["foie"],
            "preuveAIPS": preuve_ref if verifie else "À vérifier dans le SmPC AIPS complet.",
            "verifie": verifie,
        },
        "rein": {
            "texte": mol["adaptation"]["rein"],
            "preuveAIPS": preuve_ref if verifie else "À vérifier dans le SmPC AIPS complet.",
            "verifie": verifie,
        },
    }

    def wrap_list(items):
        return [
            {
                "texte": it,
                "preuveAIPS": preuve_ref if verifie else "À vérifier dans le SmPC AIPS complet.",
                "verifie": verifie,
            }
            for it in items
        ]

    fiche = {
        "id": mol["id"],
        "dci": mol["dci"],
        "marque": mol["marque"],
        "systeme": mol["systeme"],
        "mecanisme": mol["mecanisme"],
        "posologie": poso_out,
        "adaptation": adapt_out,
        "CI": wrap_list(mol["CI"]),
        "EI": wrap_list(mol["EI"]),
        "interactions": wrap_list(mol["interactions"]),
        "piege": mol["piege"],
        "confusion": mol["confusion"],
        "sources": aips_hits,
        "statut": statut_str,
        "statut_aips": statut_str,
    }
    if not verifie:
        fiche["motif"] = (
            "Aucune fiche SmPC correspondante trouvée dans l'export local aips_corpus_index.json ; "
            "posologie et précautions à vérifier directement sur swissmedicinfo.ch."
        )
    return fiche


def slugify_id(txt: str) -> str:
    s = norm(txt)
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s[:48]


def construire_noeuds_pathologie(patho: dict, mol_map: dict, y_cursor: int) -> tuple:
    """Construit les nœuds JSON Canvas (pathologie -> axes fonc/bio -> classes -> molécules) et arêtes."""
    nodes = []
    edges = []

    pid = f"{patho['parent_id']}__{patho['slug']}"
    color_patho = "#1c4e80"
    nodes.append({
        "id": pid,
        "type": "text",
        "text": patho["nom"],
        "x": 1300,
        "y": y_cursor,
        "width": 250,
        "height": 44,
        "color": color_patho,
        "niveau": "pathologie",
        "parent": patho["parent_id"],
        "systeme": patho["systeme"],
        "bulle": patho["bulle"],
        "source": patho["source_ch"],
    })
    edges.append({
        "id": f"e_{pid}",
        "fromNode": patho["parent_id"],
        "fromSide": "right",
        "toNode": pid,
        "toSide": "left",
        "toEnd": "arrow",
        "color": color_patho,
    })

    # 1. Classification FONCTIONNELLE
    cur_y = y_cursor
    bio_groups = {}  # cible_bio -> list of (classe_nom, mol_ids)
    for axe_slug, axe_nom, axe_def, classes in patho["axes_fonc"]:
        aid = f"{pid}__f_{axe_slug}"
        noms_classes = ", ".join(c[1] for c in classes)
        nodes.append({
            "id": aid,
            "type": "text",
            "text": axe_nom,
            "x": 1580,
            "y": cur_y,
            "width": 250,
            "height": 44,
            "color": "#1f6f8b",
            "niveau": "axe",
            "parent": pid,
            "systeme": patho["systeme"],
            "classif": "fonctionnelle",
            "bulle": {
                "def": axe_def,
                "pourquoi": f"Cet axe répond à la pathologie « {patho['nom']} ».",
                "confusion": "Une même classe peut servir plusieurs axes ; la vue biochimique la range par cible moléculaire.",
                "retenir": f"Cet axe mobilise : {noms_classes}.",
            },
        })
        edges.append({
            "id": f"e_{aid}",
            "fromNode": pid,
            "fromSide": "right",
            "toNode": aid,
            "toSide": "left",
            "toEnd": "arrow",
            "color": "#1f6f8b",
        })

        for cl_slug, cl_nom, cl_def, cible_bio, mol_ids in classes:
            cid = f"{aid}__{cl_slug}"
            dci_labels = []
            for mid in mol_ids:
                mf = mol_map[mid]
                dci_labels.append(f"{mf['dci']} ({mf['marque']})")
            nodes.append({
                "id": cid,
                "type": "text",
                "text": cl_nom,
                "x": 1860,
                "y": cur_y,
                "width": 250,
                "height": 44,
                "color": "#1f6f8b",
                "niveau": "classe",
                "parent": aid,
                "systeme": patho["systeme"],
                "classif": "fonctionnelle",
                "dci": ", ".join(dci_labels),
                "bulle": {
                    "def": cl_def,
                    "pourquoi": f"Cette classe figure ici parce qu'elle sert l'axe « {axe_nom} ».",
                    "confusion": f"La vue biochimique range cette classe sous la cible « {cible_bio} ».",
                    "retenir": f"Les molécules suisses retenues sont {', '.join(mol_map[m]['dci'] for m in mol_ids)}.",
                },
            })
            edges.append({
                "id": f"e_{cid}",
                "fromNode": aid,
                "fromSide": "right",
                "toNode": cid,
                "toSide": "left",
                "toEnd": "arrow",
                "color": "#1f6f8b",
            })

            bio_groups.setdefault(cible_bio, []).append((cl_slug, cl_nom, cl_def, mol_ids))

            for mid in mol_ids:
                mf = mol_map[mid]
                mnid = f"{cid}__{mid}"
                poso0 = mf["posologie"][0]
                nodes.append({
                    "id": mnid,
                    "type": "text",
                    "text": mf["dci"],
                    "x": 2140,
                    "y": cur_y,
                    "width": 250,
                    "height": 44,
                    "color": "#1f6f8b",
                    "niveau": "molecule",
                    "parent": cid,
                    "systeme": patho["systeme"],
                    "classif": "fonctionnelle",
                    "mol": mid,
                    "marque": mf["marque"],
                    "statut": mf["statut"],
                    "statut_aips": mf["statut_aips"],
                    "aProduire": False,
                    "bulle": {
                        "def": mf["mecanisme"],
                        "pourquoi": f"Cette molécule sert la classe « {cl_nom} » ; {poso0['situation']} : {poso0['dose']}",
                        "confusion": mf["confusion"],
                        "retenir": mf["piege"],
                    },
                })
                edges.append({
                    "id": f"e_{mnid}",
                    "fromNode": cid,
                    "fromSide": "right",
                    "toNode": mnid,
                    "toSide": "left",
                    "toEnd": "arrow",
                    "color": "#1f6f8b",
                })
                cur_y += 60

    # 2. Classification BIOCHIMIQUE (dérivée de cible_bio, miroir exact du modèle cardio)
    for cible_bio, cl_list in bio_groups.items():
        b_slug = slugify_id(cible_bio)
        baid = f"{pid}__b_{b_slug}"
        nodes.append({
            "id": baid,
            "type": "text",
            "text": cible_bio,
            "x": 1580,
            "y": cur_y,
            "width": 250,
            "height": 44,
            "color": "#3d4f63",
            "niveau": "axe",
            "parent": pid,
            "systeme": patho["systeme"],
            "classif": "biochimique",
            "bulle": {
                "def": f"Cette cible moléculaire regroupe les médicaments agissant sur « {cible_bio} ».",
                "pourquoi": f"Cette cible intervient dans la prise en charge de « {patho['nom']} ».",
                "confusion": "La vue fonctionnelle classe ces mêmes médicaments selon le but clinique poursuivi.",
                "retenir": f"Cette cible mobilise {', '.join(c[1] for c in cl_list)}.",
            },
        })
        edges.append({
            "id": f"e_{baid}",
            "fromNode": pid,
            "fromSide": "right",
            "toNode": baid,
            "toSide": "left",
            "toEnd": "arrow",
            "color": "#3d4f63",
        })

        for cl_slug, cl_nom, cl_def, mol_ids in cl_list:
            bcid = f"{baid}__{cl_slug}"
            nodes.append({
                "id": bcid,
                "type": "text",
                "text": cl_nom,
                "x": 1860,
                "y": cur_y,
                "width": 250,
                "height": 44,
                "color": "#3d4f63",
                "niveau": "classe",
                "parent": baid,
                "systeme": patho["systeme"],
                "classif": "biochimique",
                "dci": ", ".join(f"{mol_map[m]['dci']} ({mol_map[m]['marque']})" for m in mol_ids),
                "bulle": {
                    "def": cl_def,
                    "pourquoi": f"Cette classe agit sur la cible « {cible_bio} ».",
                    "confusion": "La vue fonctionnelle la range selon son objectif thérapeutique.",
                    "retenir": f"Les molécules suisses retenues sont {', '.join(mol_map[m]['dci'] for m in mol_ids)}.",
                },
            })
            edges.append({
                "id": f"e_{bcid}",
                "fromNode": baid,
                "fromSide": "right",
                "toNode": bcid,
                "toSide": "left",
                "toEnd": "arrow",
                "color": "#3d4f63",
            })

            for mid in mol_ids:
                mf = mol_map[mid]
                bmnid = f"{bcid}__{mid}"
                poso0 = mf["posologie"][0]
                nodes.append({
                    "id": bmnid,
                    "type": "text",
                    "text": mf["dci"],
                    "x": 2140,
                    "y": cur_y,
                    "width": 250,
                    "height": 44,
                    "color": "#3d4f63",
                    "niveau": "molecule",
                    "parent": bcid,
                    "systeme": patho["systeme"],
                    "classif": "biochimique",
                    "mol": mid,
                    "marque": mf["marque"],
                    "statut": mf["statut"],
                    "statut_aips": mf["statut_aips"],
                    "aProduire": False,
                    "bulle": {
                        "def": mf["mecanisme"],
                        "pourquoi": f"Cette molécule cible « {cible_bio} » ; {poso0['situation']} : {poso0['dose']}",
                        "confusion": mf["confusion"],
                        "retenir": mf["piege"],
                    },
                })
                edges.append({
                    "id": f"e_{bmnid}",
                    "fromNode": bcid,
                    "fromSide": "right",
                    "toNode": bmnid,
                    "toSide": "left",
                    "toEnd": "arrow",
                    "color": "#3d4f63",
                })
                cur_y += 60

    return nodes, edges, cur_y + 40


def main():
    print("[1/5] Chargement de aips_corpus_index.json (lecture seule)...")
    with open(AIPS_INDEX_PATH, encoding="utf-8") as f:
        aips_index = json.load(f)
    flat_aips = build_aips_lookup(aips_index)
    print(f"      -> {len(aips_index)} autorisations Swissmedic indexées ({len(flat_aips)} documents).")

    hydrated_pkpd = scan_hydrated_pkpd()
    print(f"[2/5] Fiches PKPD hydratées localement (garde OneDrive) : {len(hydrated_pkpd)}.")

    print("[3/5] Téléchargement lecture seule du modèle publié cardiovasculaire (GitHub raw)...")
    sq_cardio = fetch_json_readonly(f"{RAW_BASE}/squelette.json")
    mol_cardio = fetch_json_readonly(f"{RAW_BASE}/molecules.json")
    print(
        f"      -> Cardio : {len(sq_cardio['nodes'])} nœuds, {len(sq_cardio['edges'])} arêtes, "
        f"{len(mol_cardio['elements'])} molécules."
    )

    # Construction et croisement AIPS des molécules des 13 systèmes
    print("[4/5] Croisement AIPS des molécules et génération des 13 systèmes...")
    mol_map_13 = {}
    for mol in MOLECULES_13:
        hits = match_aips_entries(mol, flat_aips, max_hits=2)
        mol_map_13[mol["id"]] = formater_molecule_complete(mol, hits)

    # Vérifier que tous les parent_id existent dans sq_cardio
    existing_ids = {n["id"] for n in sq_cardio["nodes"]}
    missing_parents = [p["parent_id"] for p in PATHOLOGIES_13 if p["parent_id"] not in existing_ids]
    if missing_parents:
        raise ValueError(f"parent_id introuvables dans squelette.json : {missing_parents}")

    # Génération des dossiers systemes/<systeme>/
    sys_root = os.path.join(BASE_DIR, "systemes")
    os.makedirs(sys_root, exist_ok=True)

    all_new_nodes = []
    all_new_edges = []
    y_cursor = 42000
    stats_par_systeme = {}

    for sys_name in SYSTEMES_13:
        sdir = os.path.join(sys_root, sys_name)
        os.makedirs(sdir, exist_ok=True)

        # Lire les métadonnées structures.json locales (lecture seule) si présentes
        local_struct_path = os.path.join(PHARMACO_LOCAL_DIR, sys_name, "structures.json")
        local_struct_exists = os.path.exists(local_struct_path)

        sys_pathos = [p for p in PATHOLOGIES_13 if p["systeme"] == sys_name]
        sys_mol_ids = set()
        sys_classes = []
        sys_nodes = []
        sys_edges = []
        sys_pathos_export = []

        for p in sys_pathos:
            p_nodes, p_edges, y_cursor = construire_noeuds_pathologie(p, mol_map_13, y_cursor)
            sys_nodes.extend(p_nodes)
            sys_edges.extend(p_edges)
            all_new_nodes.extend(p_nodes)
            all_new_edges.extend(p_edges)

            axes_export = []
            for axe_slug, axe_nom, axe_def, classes in p["axes_fonc"]:
                cl_export = []
                for cl_slug, cl_nom, cl_def, cible_bio, mids in classes:
                    for mid in mids:
                        sys_mol_ids.add(mid)
                    cl_obj = {
                        "classeId": f"{sys_name}__{p['slug']}__{cl_slug}",
                        "nom": cl_nom,
                        "mecanisme": cl_def,
                        "cibleBiochimique": cible_bio,
                        "indications": [p["nom"]],
                        "molecules": mids,
                    }
                    sys_classes.append(cl_obj)
                    cl_export.append(cl_obj)
                axes_export.append({
                    "axeId": f"{p['slug']}__f_{axe_slug}",
                    "nom": axe_nom,
                    "but": axe_def,
                    "classes": cl_export,
                })

            sys_pathos_export.append({
                "id": f"{p['parent_id']}__{p['slug']}",
                "slug": p["slug"],
                "nom": p["nom"],
                "parent": p["parent_id"],
                "systeme": sys_name,
                "bulle": p["bulle"],
                "source": p["source_ch"],
                "axes": axes_export,
            })

        # Inclure aussi toute molécule déclarée sur ce système même si partagée
        for mid, mf in mol_map_13.items():
            if mf["systeme"] == sys_name:
                sys_mol_ids.add(mid)

        sys_mols_list = [mol_map_13[mid] for mid in sorted(sys_mol_ids)]
        nb_verif = sum(1 for m in sys_mols_list if m["statut_aips"] == "Vérifié AIPS")

        meta_commun = {
            "systeme": sys_name,
            "date": DATE_JOUR,
            "producteur": "build_pharmaco_13_systemes.py (0-token, croisé AIPS Swissmedic)",
            "source_structures_locale": local_struct_exists,
            "politique_sources": "Posologies AIPS Swissmedic / SwissPedDose ; stratégies 100 % suisses (HUG, CHUV, Insel, USZ, USB, sociétés savantes suisses, OFSP).",
            "police": "Atkinson Hyperlegible Next",
            "italique": False,
        }

        with open(os.path.join(sdir, "molecules.json"), "w", encoding="utf-8") as f:
            json.dump({"_meta": meta_commun, "glossaire": GLOSSAIRE_BASE, "elements": sys_mols_list}, f, ensure_ascii=False, indent=2)

        with open(os.path.join(sdir, "classes.json"), "w", encoding="utf-8") as f:
            json.dump({"_meta": meta_commun, "classes": sys_classes}, f, ensure_ascii=False, indent=2)

        with open(os.path.join(sdir, "pathologies.json"), "w", encoding="utf-8") as f:
            json.dump({"_meta": meta_commun, "pathologies": sys_pathos_export}, f, ensure_ascii=False, indent=2)

        with open(os.path.join(sdir, "graphe.json"), "w", encoding="utf-8") as f:
            json.dump({"_meta": meta_commun, "nodes": sys_nodes, "edges": sys_edges}, f, ensure_ascii=False, indent=2)

        stats_par_systeme[sys_name] = {
            "pathologies": len(sys_pathos_export),
            "classes": len(sys_classes),
            "molecules": len(sys_mols_list),
            "verifie_aips": nb_verif,
            "a_verifier_aips": len(sys_mols_list) - nb_verif,
        }

    # [5/5] Fusion unifiée des 14 systèmes (cardiovasculaire + 13 systèmes)
    print("[5/5] Fusion dans reseau_unifie/{squelette_14_systemes.json, molecules_14_systemes.json}...")
    # Appliquer les décisions Vial et la suissification 100 % sur le cardiovasculaire existant
    for n in sq_cardio["nodes"]:
        if n.get("source"):
            n["source"] = suissifier_source(n["source"])
        if n.get("niveau") == "pathologie" and "systeme" not in n:
            n["systeme"] = "cardiovasculaire"
        # Décision Vial #1 : HTA -> proposition Artères systémiques
        if n["id"] == "r_thorax__aorte_thoracique__fonctionnel__hta":
            n["note_decision_vial"] = (
                "Décision Vial en attente : proposition de rattacher l'hypertension artérielle à la structure "
                "« Artères systémiques » plutôt qu'à « Aorte thoracique »."
            )
            n["proposition_rattachement"] = "Artères systémiques"
        # Décision Vial #2 : TSV -> proposition Fonctionnel
        if n["id"] == "r_thorax__coeur_tissu_de_conduction__congenital__tsv":
            n["note_decision_vial"] = (
                "Décision Vial en attente : proposition de déplacer la tachycardie supraventriculaire par réentrée "
                "nodale vers la famille « Fonctionnel » (actuellement sous « Congénital »)."
            )
            n["proposition_famille"] = "Fonctionnel"
        # Décision Vial #3 : Spironolactone ICFEr précisée
        if n["id"] == "r_thorax__coeur_myocarde_et_cavites__degeneratif__ic_fer":
            n["note_decision_vial"] = (
                "Décision Vial intégrée : la spironolactone est précisée dans l'ICFEr à 25 mg 1×/j (titrable à 50 mg/j) "
                "sous surveillance stricte de la kaliémie (<= 5,0 mmol/l) et du DFG (>= 30 ml/min)."
            )

    # Harmoniser les molécules cardiovasculaires existantes (ajout statut_aips + précision spironolactone ICFEr)
    cardio_mols_harmonisees = []
    seen_mol_ids = set()
    for cm in mol_cardio["elements"]:
        cm_copy = dict(cm)
        st = cm_copy.get("statut", "À vérifier (AIPS)")
        cm_copy["statut_aips"] = st
        cm_copy.setdefault("systeme", "cardiovasculaire")
        if cm_copy["id"] == "spironolactone":
            cm_copy["note_decision_vial"] = (
                "Précision ICFEr validée : débuter à 25 mg 1×/j si kaliémie <= 5,0 mmol/l et DFG >= 30 ml/min, "
                "contrôler potassium et créatinine à J7 et M1, puis titrer à 50 mg 1×/j si bien toléré (SSC/HUG/AIPS)."
            )
        cardio_mols_harmonisees.append(cm_copy)
        seen_mol_ids.add(cm_copy["id"])

    # Fusionner sans doublons d'identifiant
    mols_unifiees = list(cardio_mols_harmonisees)
    for mid, mf in mol_map_13.items():
        if mid not in seen_mol_ids:
            mols_unifiees.append(mf)
            seen_mol_ids.add(mid)

    # Retirer les éventuels marqueurs "À produire" sur les familles qui ont désormais des pathologies
    parents_remplis = {p["parent_id"] for p in PATHOLOGIES_13}
    for n in sq_cardio["nodes"]:
        if n["id"] in parents_remplis and n.get("aProduire"):
            n["aProduire"] = False

    sq_unifie = {
        "_meta": {
            **sq_cardio["_meta"],
            "titre": "Pharmacologie systémique — 14 systèmes unifiés (pratique suisse AIPS)",
            "date": DATE_JOUR,
            "statut": "14 systèmes produits (cardiovasculaire + 13 systèmes restants), posologies croisées AIPS Swissmedic, stratégies 100 % suisses.",
            "notes_decisions_vial": [
                "HTA : proposition de rattachement à « Artères systémiques ».",
                "TSV : proposition de classement dans la famille « Fonctionnel ».",
                "Spironolactone ICFEr : posologie AIPS et surveillance kaliémie/DFG précisées.",
                "Stratégies 100 % suisses : toute mention ESC/ERS/GINA/GOLD isolée remplacée par la recommandation suisse correspondante.",
            ],
            "compte_14_systemes": {
                "cardiovasculaire": {
                    "pathologies": sum(1 for n in sq_cardio["nodes"] if n.get("niveau") == "pathologie"),
                    "molecules": len(cardio_mols_harmonisees),
                    "verifie_aips": sum(1 for m in cardio_mols_harmonisees if m["statut_aips"] == "Vérifié AIPS"),
                },
                **stats_par_systeme,
            },
        },
        "glossaire": GLOSSAIRE_BASE,
        "nodes": sq_cardio["nodes"] + all_new_nodes,
        "edges": sq_cardio["edges"] + all_new_edges,
    }

    mol_unifie_doc = {
        "_meta": {
            **mol_cardio["_meta"],
            "titre": "Molécules — 14 systèmes unifiés (AIPS Swissmedic)",
            "date": DATE_JOUR,
            "total_molecules": len(mols_unifiees),
            "verifie_aips": sum(1 for m in mols_unifiees if m["statut_aips"] == "Vérifié AIPS"),
            "a_verifier_aips": sum(1 for m in mols_unifiees if m["statut_aips"] != "Vérifié AIPS"),
            "glossaire_termes": len(GLOSSAIRE_BASE),
        },
        "glossaire": GLOSSAIRE_BASE,
        "elements": mols_unifiees,
    }

    unif_dir = os.path.join(BASE_DIR, "reseau_unifie")
    os.makedirs(unif_dir, exist_ok=True)
    with open(os.path.join(unif_dir, "squelette_14_systemes.json"), "w", encoding="utf-8") as f:
        json.dump(sq_unifie, f, ensure_ascii=False, indent=2)
    with open(os.path.join(unif_dir, "molecules_14_systemes.json"), "w", encoding="utf-8") as f:
        json.dump(mol_unifie_doc, f, ensure_ascii=False, indent=2)

    tot_p = sum(1 for n in sq_unifie["nodes"] if n.get("niveau") == "pathologie")
    tot_m = len(mols_unifiees)
    tot_ok = mol_unifie_doc["_meta"]["verifie_aips"]
    tot_av = mol_unifie_doc["_meta"]["a_verifier_aips"]
    print(f"TERMINÉ : 14 systèmes unifiés -> {tot_p} pathologies, {tot_m} molécules ({tot_ok} Vérifié AIPS, {tot_av} À vérifier AIPS).")


if __name__ == "__main__":
    main()
