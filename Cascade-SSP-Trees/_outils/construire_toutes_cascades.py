#!/usr/bin/env python3
"""Reconstruit toutes les cascades du dossier Master (0 jeton).

Usage : python construire_toutes_cascades.py <racine_master>
Pour chaque arbre_decisionnel_<CODE>/<CODE>_squelette.json, lance construire_arbre.py
avec les fiches auditées voisines (json_<CODE>_audité_*) et produit <CODE>_arbre_decisionnel.json/.html.
"""
import pathlib, subprocess, sys

ICI = pathlib.Path(__file__).resolve().parent


def main(racine):
    ok = ko = 0
    for sq in sorted(pathlib.Path(racine).resolve().glob("*/**/arbre_decisionnel_*/*_squelette.json")):
        code = sq.name.replace("_squelette.json", "")
        fiches = next(iter(sorted(sq.parent.parent.glob("json_*_audit*"))), None) or next(iter(sorted(sq.parent.parent.glob("json_*"))), None)
        if not fiches:
            print(f"ROUGE {code} : dossier de fiches auditées introuvable"); ko += 1; continue
        r = subprocess.run([sys.executable, str(ICI / "construire_arbre.py"), sq.name, str(fiches), f"{code}_arbre_decisionnel"],
                           cwd=sq.parent, capture_output=True, text=True)
        print(f"{code} : {(r.stdout or r.stderr).strip()}")
        ok += r.returncode == 0; ko += r.returncode != 0
    print(f"Bilan : {ok} VERT, {ko} ROUGE")


if __name__ == "__main__":
    main(sys.argv[1])
