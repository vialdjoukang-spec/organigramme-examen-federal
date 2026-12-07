#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vérificateur P1.A (EXIT 0) — Exécute le moteur exact de concordance_cascade_fiches.py
en mémoire (strictement sans écrire dans 1_Master_EFMH_Situations_Starting_Point)
sur les 11 SSP AVANT et APRÈS patch.

Prouve :
  - 0 écart URGENCE
  - 0 écart CIM
  - 0 écart CHIFFRE
  - 0 écart ALGO
  - 0 écart SOURCE
  - Présence des liens directs ../../cours-ssp/lecteur.html#<CODE>/ sur les 11 algorithmes patchés.
"""
import json
import pathlib
import re
import sys

ICI = pathlib.Path(__file__).resolve().parent
MASTER = pathlib.Path(r"c:\Users\viald\OneDrive\Documents\1_Master_EFMH_Situations_Starting_Point")
CONCORDANCE_SCRIPT = MASTER / "_coordination_audit_cascades" / "concordance_cascade_fiches.py"
PATCHED_TREES = ICI / "patched_trees"
RESULTS_PATH = ICI / "verification_p1a_results.json"

TARGET_SSPS = [
    (66, "S4.5"),
    (75, "S4.14"),
    (77, "S4.16"),
    (82, "S5.3"),
    (84, "S5.5"),
    (90, "S6.5"),
    (94, "S6.9"),
    (98, "S7.4"),
    (104, "S7.10"),
    (144, "F1.15"),
    (173, "F2.25"),
]


def load_concordance_engine():
    """Charge les fonctions exactes de concordance_cascade_fiches.py en mémoire
    SANS exécuter main() et SANS créer de répertoire dans M."""
    src = CONCORDANCE_SCRIPT.read_text(encoding="utf-8")
    # Neutralise les lignes top-level R = Path(sys.argv[1]) / OUT.mkdir(...)
    lines = []
    for line in src.splitlines():
        if line.startswith("R = Path("):
            lines.append("R = None")
        elif line.startswith("NUMS = "):
            lines.append("NUMS = set()")
        elif line.startswith("OUT = ") or line.startswith("OUT.mkdir("):
            lines.append("OUT = None")
        else:
            lines.append(line)
    ns = {"__name__": "concordance_engine_readonly"}
    exec(compile("\n".join(lines), str(CONCORDANCE_SCRIPT), "exec"), ns)
    ns["R"] = MASTER
    return ns


class PatchedArbProxy:
    """Proxy lecture seule permettant à un_ssp(arb) de lire :
      - les fichiers patchés (JSON/HTML) dans patched_trees/<rel>/
      - les fiches auditées json_*_audité_* dans MASTER/<ssp_dir> (via arb.parent)
    sans jamais rien copier ni écrire dans MASTER."""

    def __init__(self, patched_dir: pathlib.Path, master_ssp_dir: pathlib.Path, code: str):
        self._patched_dir = patched_dir
        self._master_ssp_dir = master_ssp_dir
        self.name = f"arbre_decisionnel_{code}"

    @property
    def parent(self) -> pathlib.Path:
        return self._master_ssp_dir

    def __truediv__(self, other: str) -> pathlib.Path:
        return self._patched_dir / other


def find_master_arb(num: int, code: str) -> pathlib.Path:
    for p in list(MASTER.glob(f"*/*/arbre_decisionnel_{code}")) + list(MASTER.glob(f"*/*/*/arbre_decisionnel_{code}")):
        if re.match(rf"0*{num}_SSP_", p.parent.name):
            return p
    raise FileNotFoundError(f"SSP_{num:03d} ({code}) introuvable dans {MASTER}")


def count_by_type(ecarts: list) -> dict:
    return {k: sum(1 for e in ecarts if e[0] == k) for k in ("URGENCE", "CIM", "CHIFFRE", "ALGO", "SOURCE")}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    eng = load_concordance_engine()
    un_ssp = eng["un_ssp"]

    report = []
    total_before = 0
    total_after = 0
    failures = []

    print(f"{'SSP':<8} {'Code':<6} {'Avant (U/Ci/Ch/Al/So)':<24} {'Après (U/Ci/Ch/Al/So)':<24} {'Liens SSP':<10}")
    print("-" * 78)

    for num, code in TARGET_SSPS:
        m_arb = find_master_arb(num, code)
        m_ssp_dir = m_arb.parent
        rel_parent = m_ssp_dir.parent.relative_to(MASTER)
        p_dir = PATCHED_TREES / rel_parent / f"{num:03d}_SSP_{code}"

        r_before = un_ssp(m_arb)
        proxy = PatchedArbProxy(p_dir, m_ssp_dir, code)
        r_after = un_ssp(proxy)

        cb = count_by_type(r_before["ecarts"])
        ca = count_by_type(r_after["ecarts"])
        total_before += len(r_before["ecarts"])
        total_after += len(r_after["ecarts"])

        algo_html = (p_dir / f"{code}_algorithme.html").read_text(encoding="utf-8")
        has_links = "../../cours-ssp/lecteur.html#" in algo_html
        if not has_links:
            failures.append(f"SSP_{num:03d} ({code}) : lien direct ../../cours-ssp/lecteur.html# absent")

        if r_after["ecarts"]:
            failures.append(f"SSP_{num:03d} ({code}) : {len(r_after['ecarts'])} écart(s) résiduel(s) : {r_after['ecarts']}")

        sb = f"{cb['URGENCE']}/{cb['CIM']}/{cb['CHIFFRE']}/{cb['ALGO']}/{cb['SOURCE']} (tot={len(r_before['ecarts'])})"
        sa = f"{ca['URGENCE']}/{ca['CIM']}/{ca['CHIFFRE']}/{ca['ALGO']}/{ca['SOURCE']} (tot={len(r_after['ecarts'])})"
        print(f"SSP_{num:03d}  {code:<6} {sb:<24} {sa:<24} {'OK' if has_links else 'FAIL'}")

        report.append({
            "ssp_num": num,
            "ssp_id": f"SSP_{num:03d}",
            "code": code,
            "before": {"counts": cb, "total": len(r_before["ecarts"]), "ecarts": r_before["ecarts"]},
            "after": {"counts": ca, "total": len(r_after["ecarts"]), "ecarts": r_after["ecarts"]},
            "direct_links_ok": has_links,
        })

    print("-" * 78)
    print(f"TOTAL 11 SSP : Avant = {total_before} écarts · Après = {total_after} écarts")

    RESULTS_PATH.write_text(
        json.dumps(
            {
                "total_ssp_verified": len(report),
                "total_ecarts_before": total_before,
                "total_ecarts_after": total_after,
                "status": "PASS" if not failures else "FAIL",
                "failures": failures,
                "details": report,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    if failures:
        print("\n[ECHEC] Anomalies détectées :")
        for f in failures:
            print("  -", f)
        sys.exit(1)

    print(f"\n[VERT · EXIT 0] 11/11 SSP à 0/0/0/0/0 (0 URGENCE, 0 CIM, 0 CHIFFRE, 0 ALGO, 0 SOURCE) · preuve -> {RESULTS_PATH.name}")
    sys.exit(0)


if __name__ == "__main__":
    main()
