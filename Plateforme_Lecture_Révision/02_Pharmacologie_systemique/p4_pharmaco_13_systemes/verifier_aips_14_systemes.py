# -*- coding: utf-8 -*-
"""
verifier_aips_14_systemes.py
Contrôle automatisé bloquant des 14 systèmes de pharmacologie systémique (Priorité P4).
Vérifie :
  1. Validité JSON et présence des 4 fichiers par système (13 systèmes) + 2 fichiers unifiés (14 systèmes).
  2. 100 % des molécules croisées avec aips_corpus_index.json (ou marquées explicitement "À vérifier (AIPS)" avec motif).
  3. Zéro source étrangère isolée (ESC, ERS, GINA, GOLD, AHA, ACC, NICE, HAS) dans les stratégies des 14 systèmes.
  4. Glossaire complet couvrant les sigles majeurs utilisés.
  5. Zéro balise italique (<i>, <em>, font-style:italic) dans les données et le patch JS.
  6. Présence des notes pour les décisions Vial (HTA -> Artères systémiques, TSV -> Fonctionnel, spironolactone ICFEr).
Retourne EXIT 0 si 100 % conforme, EXIT 1 sinon.
"""

import json
import os
import re
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AIPS_INDEX_PATH = r"c:\Users\viald\OneDrive\Documents\02_Projets_IA_et_Code\Jeux_45_Spec\data\references\aips_corpus_index.json"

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

RE_SOURCE_ETRANGERE = re.compile(r"\b(ESC|ERS|GINA|GOLD|AHA|ACC|NICE|HAS)\b")
RE_ITALIQUE = re.compile(r"<(?:em|i)\b|font-style\s*:\s*italic", re.IGNORECASE)


def main() -> int:
    erreurs = []

    if not os.path.exists(AIPS_INDEX_PATH):
        print(f"ERREUR : aips_corpus_index.json introuvable : {AIPS_INDEX_PATH}")
        return 1

    with open(AIPS_INDEX_PATH, encoding="utf-8") as f:
        aips_index = json.load(f)

    # 1. Vérifier les 13 dossiers de systèmes
    for sys_name in SYSTEMES_13:
        sdir = os.path.join(BASE_DIR, "systemes", sys_name)
        for fn in ["molecules.json", "classes.json", "pathologies.json", "graphe.json"]:
            p = os.path.join(sdir, fn)
            if not os.path.exists(p):
                erreurs.append(f"Fichier manquant : systemes/{sys_name}/{fn}")
                continue
            try:
                with open(p, encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as e:
                erreurs.append(f"JSON invalide systemes/{sys_name}/{fn} : {e}")
                continue

            raw_txt = json.dumps(data, ensure_ascii=False)
            if RE_ITALIQUE.search(raw_txt):
                erreurs.append(f"Balise italique détectée dans systemes/{sys_name}/{fn}")

            if fn == "pathologies.json":
                for pat in data.get("pathologies", []):
                    src = pat.get("source", "")
                    if RE_SOURCE_ETRANGERE.search(src):
                        erreurs.append(f"Source étrangère isolée dans {sys_name}/{pat.get('slug')} : {src}")

            if fn == "molecules.json":
                for mol in data.get("elements", []):
                    st = mol.get("statut_aips")
                    if st not in ("Vérifié AIPS", "À vérifier (AIPS)"):
                        erreurs.append(f"statut_aips invalide pour {mol.get('id')} ({sys_name}) : {st}")
                    elif st == "Vérifié AIPS":
                        srcs = mol.get("sources", [])
                        if not srcs:
                            erreurs.append(f"Molécule vérifiée sans source AIPS : {mol.get('id')}")
                        else:
                            # Vérifier que l'autorisation existe réellement dans aips_corpus_index.json
                            auths = [str(s.get("autorisation", "")) for s in srcs]
                            if not any(a in aips_index for a in auths):
                                erreurs.append(f"Autorisation AIPS non trouvée dans l'index local pour {mol.get('id')} : {auths}")
                    else:
                        if not mol.get("motif"):
                            erreurs.append(f"Molécule 'À vérifier (AIPS)' sans motif : {mol.get('id')}")

    # 2. Vérifier reseau_unifie/
    sq_path = os.path.join(BASE_DIR, "reseau_unifie", "squelette_14_systemes.json")
    mol_path = os.path.join(BASE_DIR, "reseau_unifie", "molecules_14_systemes.json")
    for p in (sq_path, mol_path):
        if not os.path.exists(p):
            erreurs.append(f"Fichier unifié manquant : {p}")
    if erreurs:
        for e in erreurs:
            print("ERREUR:", e)
        return 1

    with open(sq_path, encoding="utf-8") as f:
        sq = json.load(f)
    with open(mol_path, encoding="utf-8") as f:
        mols_doc = json.load(f)

    # 3. Vérifier 0 source étrangère dans les 14 systèmes unifiés
    pathos_nodes = [n for n in sq["nodes"] if n.get("niveau") == "pathologie"]
    for pn in pathos_nodes:
        src = pn.get("source", "")
        if RE_SOURCE_ETRANGERE.search(src):
            erreurs.append(f"Source étrangère résiduelle dans squelette_14_systemes ({pn['id']}) : {src}")

    # 4. Vérifier les décisions Vial dans squelette_14_systemes.json et molecules_14_systemes.json
    nodes_by_id = {n["id"]: n for n in sq["nodes"]}
    hta = nodes_by_id.get("r_thorax__aorte_thoracique__fonctionnel__hta", {})
    tsv = nodes_by_id.get("r_thorax__coeur_tissu_de_conduction__congenital__tsv", {})
    icfer = nodes_by_id.get("r_thorax__coeur_myocarde_et_cavites__degeneratif__ic_fer", {})
    if hta.get("proposition_rattachement") != "Artères systémiques":
        erreurs.append("Note décision Vial manquante pour HTA -> Artères systémiques.")
    if tsv.get("proposition_famille") != "Fonctionnel":
        erreurs.append("Note décision Vial manquante pour TSV -> Fonctionnel.")
    if "spironolactone" not in (icfer.get("note_decision_vial", "").lower()):
        erreurs.append("Note décision Vial manquante pour spironolactone ICFEr.")

    # 5. Vérifier 100 % des molécules dans molecules_14_systemes.json
    mols_all = mols_doc.get("elements", [])
    nb_verif_total = 0
    nb_av_total = 0
    for m in mols_all:
        st = m.get("statut_aips")
        if st == "Vérifié AIPS":
            nb_verif_total += 1
            srcs = m.get("sources", [])
            if not srcs or not any("refdata.ch" in str(s.get("url", "")) or str(s.get("autorisation", "")) in aips_index for s in srcs):
                erreurs.append(f"Source AIPS manquante ou non Refdata pour {m.get('id')}")
        elif st == "À vérifier (AIPS)":
            nb_av_total += 1
            if not m.get("motif"):
                erreurs.append(f"Motif manquant pour molécule À vérifier (AIPS) : {m.get('id')}")
        else:
            erreurs.append(f"statut_aips absent ou invalide pour {m.get('id')} : {st}")

    # 6. Vérifier le glossaire
    gloss = mols_doc.get("glossaire", {})
    termes_requis = ["AIPS", "DCI", "DFG", "ClCr", "Child-Pugh", "ICFEr", "BPCO", "IPP", "ISRS", "AINS", "SwissPedDose", "OFSP", "VIT DIT CAFÉ"]
    for t in termes_requis:
        if t not in gloss or len(gloss[t]) < 20:
            erreurs.append(f"Terme manquant ou incomplet dans le glossaire : {t}")

    # 7. Vérifier patch_pharmaco_reseau_ponts.js (zéro italique, ponts.js, barre-commune.js, aide-btn, #ouvrir)
    patch_path = os.path.join(BASE_DIR, "patch_pharmaco_reseau_ponts.js")
    if not os.path.exists(patch_path):
        erreurs.append("patch_pharmaco_reseau_ponts.js manquant.")
    else:
        with open(patch_path, encoding="utf-8") as f:
            ptxt = f.read()
        for kw in ["ponts.js", "barre-commune.js", "aide-btn", "ouvrir", "Atkinson Hyperlegible Next"]:
            if kw not in ptxt:
                erreurs.append(f"Mot-clé manquant dans patch_pharmaco_reseau_ponts.js : {kw}")
        if RE_ITALIQUE.search(ptxt):
            erreurs.append("Italique détecté dans patch_pharmaco_reseau_ponts.js.")

    # Rapport synthétique
    print("=== VÉRIFICATION AIPS 14 SYSTÈMES (P4) ===")
    print(f"Pathologies unifiées : {len(pathos_nodes)}")
    print(f"Nœuds graphe unifié  : {len(sq['nodes'])} | Arêtes : {len(sq['edges'])}")
    print(f"Molécules unifiées   : {len(mols_all)} ({nb_verif_total} Vérifié AIPS | {nb_av_total} À vérifier AIPS)")
    print(f"Glossaire            : {len(gloss)} termes définis")
    print(f"Erreurs bloquantes   : {len(erreurs)}")

    if erreurs:
        for e in erreurs:
            print("  [ECHEC]", e)
        return 1

    print("STATUT GLOBAL : CONFORME (EXIT 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
