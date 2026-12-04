#!/usr/bin/env python3
"""Corrections déterministes (0 jeton) d'un SSP audité, écrites en place dans les 3 copies.

Usage : python corriger_ssp_zero_token.py <racine_Documents> <num> [<num> ...] [--sec]
--sec : simulation, rien n'est écrit.
Copies synchronisées : Master/json_*_audité_*, SSPs_rédigé_json_copie/<dossier>, 1_Claude AI/SSP_NNN/source_json.
Refuse d'écrire si les copies divergent avant correction (risque d'écraser un travail plus récent).
"""
import hashlib, json, os, re, sys, pathlib

REGLES = [
    (re.compile(r"\((?:ex|Ex)\. "), "(par exemple "),
    (re.compile(r"\bex\. "), "par exemple "),
    (re.compile(r"\bart\. (\d)"), r"article \1"),
    (re.compile(r"\bvit\. ([A-K])\b"), r"vitamine \1"),
    (re.compile(r"\bEnv\. "), "Environ "),
    (re.compile(r"\bPsychotherapeutique"), "Psychothérapeutique"),
    (re.compile(r"\bTherapeutique"), "Thérapeutique"),
    (re.compile(r"\bInterpretation\b"), "Interprétation"),
    (re.compile(r"\bDifferentiel"), "Différentiel"),
    # passe-partout du lot de novembre : paracétamol plaqué sur une conduite sans douleur
    (re.compile(r", soulager un éventuel inconfort algique ou post-procédural par du paracétamol 1 g par voie orale si besoin \(maximum 3 à 4 g par jour\) et "), " et "),
]


def corriger(o, compte):
    if isinstance(o, str):
        for rx, rep in REGLES:
            o, n = rx.subn(rep, o)
            compte[rx.pattern[:40]] = compte.get(rx.pattern[:40], 0) + n
        return o
    if isinstance(o, list):
        return [corriger(x, compte) for x in o]
    if isinstance(o, dict):
        return {k: corriger(v, compte) for k, v in o.items()}
    return o


def ecrire(p, b):
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_bytes(b)
    os.replace(tmp, p)
    if hashlib.sha256(p.read_bytes()).hexdigest() != hashlib.sha256(b).hexdigest():
        raise RuntimeError(f"SHA différent après écriture : {p}")


def main(racine, nums, sec):
    R = pathlib.Path(racine)
    master = R / "1_Master_EFMH_Situations_Starting_Point"
    rev = R / "01_Révision_Examen_Fédéral_CK_CS"
    copie = rev / "01_Partie_Théorique_CK/01_Cours_SSP_Raisonnement/JSON_sources/SSPs_rédigé_json_copie"
    atelier = rev / "03_Atelier_IA_Production/1_Claude AI"
    for num in nums:
        dm = next(d for d in master.glob(f"*/{num}_SSP_*") if d.name.split("_")[0] == str(num))
        dc = next(d for d in copie.iterdir() if d.name.startswith(f"{num:03d}_"))
        ds = atelier / f"SSP_{num:03d}" / "source_json"
        total, ecrits = {}, 0
        for f in sorted(dm.glob("json_*/*.json")):
            cibles = [f, dc / f.name, ds / f.name]
            presentes = [c for c in cibles if c.exists()]
            empreintes = {hashlib.sha256(c.read_bytes()).hexdigest() for c in presentes}
            if len(empreintes) > 1:
                # on compare le contenu JSON (l'indentation peut différer)
                contenus = {json.dumps(json.loads(c.read_text(encoding="utf-8")), sort_keys=True) for c in presentes}
                if len(contenus) > 1:
                    print(f"  DIVERGENCE {num:03d}/{f.name} : copies différentes, fiche non touchée")
                    continue
            o = json.loads(f.read_text(encoding="utf-8"))
            compte = {}
            o2 = corriger(o, compte)
            if o2 == o:
                continue
            for k, v in compte.items():
                total[k] = total.get(k, 0) + v
            b = (json.dumps(o2, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
            if not sec:
                for c in presentes:
                    ecrire(c, b)
            ecrits += 1
        print(f"SSP {num:03d} · {ecrits} fiches corrigées · " + ", ".join(f"{k}={v}" for k, v in total.items() if v))


if __name__ == "__main__":
    a = sys.argv[1:]
    sec = "--sec" in a
    a = [x for x in a if x != "--sec"]
    main(a[0], [int(x) for x in a[1:]], sec)
