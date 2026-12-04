"""verifier_tous.py : rebâtit chaque algo/<n>.py avec le gabarit final, puis contrôle structure (boucles, étages, É1) et compte."""
import pathlib, runpy, subprocess, sys, os
ICI = pathlib.Path(__file__).parent
rouges, notes = [], []
fichiers = sorted((f for f in ICI.glob("*.py") if f.stem.isdigit()), key=lambda f: int(f.stem))
for f in fichiers:
    a = runpy.run_path(str(f)); Q, E = a["Q"], a["ETAGES"]
    # boucle : un chemin oui/non qui revient sur une question déjà vue
    def boucle(x, pile):
        if x not in Q: return None
        if x in pile: return pile[pile.index(x):] + [x]
        for t in (Q[x]["oui"], Q[x]["non"]):
            r = boucle(t, pile + [x])
            if r: return r
    b = boucle(E[0]["entree"], [])
    n3 = len(E) - 2
    e1 = sum(1 for q in Q.values() if q["e"] == E[0]["id"])
    if b: rouges.append(f"{f.stem} BOUCLE {' → '.join(b)}")
    if n3 not in (2, 4) and not (n3 == 5): notes.append(f"{f.stem} : {n3} étages de profil")
    if e1 > 5: notes.append(f"{f.stem} : É1 à {e1} questions")
    r = subprocess.run([sys.executable, str(ICI / "construire_algo.py"), str(f)], capture_output=True, text=True)
    if r.returncode: rouges.append(r.stdout + r.stderr)
print(f"{len(fichiers)} algorithmes · {len(rouges)} ROUGE"); print(*rouges, sep="\n"); print("Notes :", *notes, sep="\n  ")
