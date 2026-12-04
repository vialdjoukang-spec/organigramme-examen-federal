"""porte_skills.py — porte BLOQUANTE : aucun algorithme ni nœud de SSP ne se construit sans les skills médicaux chargés AVANT l'écriture.

  python3 porte_skills.py charger <n>      affiche le texte intégral des skills requis, enregistre leur empreinte et l'heure,
                                           puis imprime le gabarit du fichier de vigilance vigilance/<n>.md à remplir.
  python3 porte_skills.py etat [<n>]       dit ce qui manque.
Les constructeurs (construire_algo.py, compile.py) appellent verifier(n, fichier) et refusent si :
  - un skill requis est introuvable, ou a changé depuis le chargement (il faut le relire) ;
  - le chargement est postérieur à la dernière écriture du fichier produit (skills lus après coup) ;
  - vigilance/<n>.md manque, ou ne couvre pas chaque urgence immédiate du SSP et chaque skill requis.
Un produit déjà validé garde son empreinte : une simple reconstruction (fiches mises à jour par l'audit) passe sans nouveau chargement.
"""
import hashlib, json, os, pathlib, re, sys, time
ICI = pathlib.Path(__file__).resolve().parent
PORTE, VIGIL = ICI / ".porte", ICI / "vigilance"
REQUIS = ["skills-are-oxygen-vital", "medical-accuracy-100", "switzerland-medical-professor",
          "ultra-competent-fast-doctor", "concept-corelator", "always-twice-check-before-delivery"]
RUBRIQUES = ["## Statut des fiches", "## Urgences vitales", "## Diagnostics différentiels pièges", "## Seuils sans source", "## Skills appliqués"]

def dossiers_skills():
    d = [os.environ.get("SKILLS_DIR")] if os.environ.get("SKILLS_DIR") else []
    home = pathlib.Path.home()
    d += [str(p) for p in (home / ".claude/skills").glob("**/") if p.is_dir()][:400]   # version vivante d'abord
    d += [str(ICI / "skills_requis"), str(ICI.parent / "skills_requis")]                 # copie embarquée ensuite
    return [pathlib.Path(x) for x in d if x and pathlib.Path(x).exists()]

def trouver(nom):
    for base in dossiers_skills():
        f = base / nom / "SKILL.md"
        if f.exists(): return f
    return None

def empreintes():
    out, manquants = {}, []
    for s in REQUIS:
        f = trouver(s)
        if not f: manquants.append(s); continue
        out[s] = hashlib.sha256(f.read_bytes()).hexdigest()
    return out, manquants

def sha_fichier(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def charger(*ns):
    """Charge les skills une fois pour un lot de SSP : chaque SSP reçoit sa propre empreinte de chargement."""
    PORTE.mkdir(exist_ok=True); VIGIL.mkdir(exist_ok=True)
    n = ns[0]
    emp, manq = empreintes()
    if manq: sys.exit(f"BLOQUÉ : skills introuvables {manq}. Installe-les (SKILLS_DIR ou {ICI/'skills_requis'}) avant tout travail.")
    for s in REQUIS:
        print(f"\n{'=' * 20} SKILL {s} {'=' * 20}\n" + trouver(s).read_text(encoding="utf-8"))
    for n in ns:
        (PORTE / f"{n}.charge.json").write_text(json.dumps({"ssp": n, "heure": time.time(), "skills": emp}, indent=1), encoding="utf-8")
        v = VIGIL / f"{n}.md"
        if not v.exists():
            v.write_text(f"# Vigilance SSP {n}\n\n" + "\n\n".join(r + "\n- (à remplir)" for r in RUBRIQUES) + "\n", encoding="utf-8")
    print(f"\nCHARGÉ · SSP {', '.join(map(str, ns))} · {len(emp)} skills · remplis vigilance/<n>.md de chaque SSP AVANT d'écrire ou de modifier son algorithme :")
    print("  Statut des fiches : auditées ou non, gabarit caché ou non, et ce que cela impose comme prudence.")
    print("  Urgences vitales : chaque nœud immédiat (son id dx:…), le critère qui le fait suspecter, sa place dans l'algorithme.")
    print("  Diagnostics différentiels pièges : les confusions dangereuses du SSP et la question qui les sépare.")
    print("  Seuils sans source : chaque chiffre absent des fiches, avec la règle classique invoquée ou « formulé sans chiffre ».")
    print("  Skills appliqués : pour chacun des 6 skills, une règle concrète appliquée à ce SSP (une ligne par skill, nom du skill en tête).")

def verifier(n, produit, urgences_immediates=()):
    """Retourne une liste d'erreurs bloquantes (vide = porte ouverte)."""
    err = []
    PORTE.mkdir(exist_ok=True)
    valide = PORTE / f"{n}.valide.json"
    sha = sha_fichier(produit)
    if valide.exists() and json.loads(valide.read_text(encoding="utf-8")).get(pathlib.Path(produit).name) == sha:
        return []                                     # produit déjà validé, inchangé : reconstruction libre
    emp, manq = empreintes()
    if manq: return [f"skills introuvables : {manq}"]
    ch = PORTE / f"{n}.charge.json"
    if not ch.exists(): return [f"skills jamais chargés pour le SSP {n} : lance d'abord « porte_skills.py charger {n} »"]
    c = json.loads(ch.read_text(encoding="utf-8"))
    chang = [s for s in REQUIS if c["skills"].get(s) != emp.get(s)]
    if chang: err.append(f"skills modifiés depuis le chargement, à relire : {chang}")
    if c["heure"] > pathlib.Path(produit).stat().st_mtime: err.append("les skills ont été chargés APRÈS l'écriture du fichier : recharge-les, puis réécris ou relis le fichier")
    v = VIGIL / f"{n}.md"
    if not v.exists(): err.append(f"fichier de vigilance absent : {v}")
    else:
        t = v.read_text(encoding="utf-8")
        if "(à remplir)" in t: err.append("vigilance : des rubriques restent « (à remplir) »")
        for r in RUBRIQUES:
            if r not in t: err.append(f"vigilance : rubrique manquante « {r} »")
        bloc_u = t.split("## Urgences vitales", 1)[-1].split("\n## ", 1)[0]
        for u in urgences_immediates:
            if u not in bloc_u: err.append(f"vigilance : l'urgence immédiate {u} n'est pas traitée dans « Urgences vitales »")
        bloc_s = t.split("## Skills appliqués", 1)[-1]
        for s in REQUIS:
            ligne = next((l for l in bloc_s.splitlines() if s in l), "")
            if len(ligne) < len(s) + 40: err.append(f"vigilance : aucune règle concrète du skill {s}")
    if not err:
        d = json.loads(valide.read_text(encoding="utf-8")) if valide.exists() else {}
        d[pathlib.Path(produit).name] = sha; valide.write_text(json.dumps(d, indent=1), encoding="utf-8")
    return err

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "charger": charger(*map(int, sys.argv[2:]))
    elif len(sys.argv) >= 2 and sys.argv[1] == "etat":
        emp, manq = empreintes()
        print(f"Skills requis : {len(REQUIS) - len(manq)}/{len(REQUIS)} en place" + (f" · MANQUANTS {manq}" if manq else ""))
        for s in REQUIS: print(f"  {s:<36} {trouver(s) or 'INTROUVABLE'}")
    else: print(__doc__)
