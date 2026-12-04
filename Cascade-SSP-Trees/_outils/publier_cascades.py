#!/usr/bin/env python3
"""publier_cascades.py — publication en une commande (0 jeton de raisonnement), cache haché.

  python3 publier_cascades.py 51 52        -> archive PC + copie Trees + sommaire + commit/push

1. Pour chaque SSP : dossier arbre_decisionnel_* du Master cloud ; refus si reconstruire_un.py n'est pas VERT.
2. Archive pour le PC (/mnt/user-data/outputs/sn/pub_<n…>.tar.gz) : supernova, avec manifeste sha256.
3. Copie dans Cascade-SSP-Trees (renommage court) : supernova ne réécrit que les fichiers changés.
4. Sommaire index.html : ajoute chaque SSP absent, à sa place numérique, étiqueté « fiches auditées ».
5. Commit + push seulement si git voit un changement (rien de neuf -> rien n'est fait).
Ensuite : device_commit_files de l'archive, puis sur le PC `bash publier_pc.sh pub_<n…>.tar.gz`.
"""
import glob, html, json, os, re, subprocess, sys

MASTER = "/home/claude/atelier/c1/1_Master_EFMH_Situations_Starting_Point"
OUTILS = "/home/claude/atelier/outils"
DEPOT = "/home/claude/organigramme-examen-federal"
TREES = f"{DEPOT}/Cascade-SSP-Trees"
SN = glob.glob("/home/claude/skills/lightspeed-supernova*/scripts/supernova.py")[0]
RENOM = r"^(.+?)/(\d+)_SSP_([A-Z]\d+(?:\.\d+)?)[^/]*/arbre_decisionnel_[^/]+/([^/]+)$=>{0}/{1:0>3}_SSP_{2}/{3}"
ATTRIB = ("\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
          "Claude-Session: https://claude.ai/code/session_01JErHPoo83awmGymvs49zEQ")


def sh(*c, **k):
    return subprocess.run(c, capture_output=True, text=True, **k)


def dossiers(n):
    d = [p for p in glob.glob(f"{MASTER}/*/**/{n}_SSP_*/arbre_decisionnel_*", recursive=True) if os.path.isdir(p)]
    if len(d) != 1:
        sys.exit(f"⛔ SSP {n} : {len(d)} dossier(s) arbre_decisionnel trouvé(s)")
    return d[0]


def sommaire():
    p = f"{TREES}/index.html"; H = open(p, encoding="utf-8").read(); ajouts = 0
    for f in sorted(glob.glob(f"{TREES}/*/**/[0-9][0-9][0-9]_SSP_*/*_arbre_decisionnel.json", recursive=True)):
        s = json.load(open(f, encoding="utf-8"))["ssp"]; num = s["num"]
        if f'<li value="{num}">' in H:
            continue
        d = os.path.relpath(os.path.dirname(f), TREES); c = s["code"]
        tag = '<span style="color:#23855a;font-size:11.5px">· fiches auditées</span>' if "_Aud" in s.get("source_dossier", "") else ""
        li = (f'<li value="{num}"><a href="{d}/{c}_algorithme.html"><b>{c}</b> · {html.escape(s["titre"])} {tag}</a>'
              f'<a class="c" href="{d}/{c}_arbre_decisionnel.html">carte des diagnostics</a></li>')
        suivants = [int(v) for v in re.findall(r'<li value="(\d+)">', H) if int(v) > num]
        if not suivants:
            sys.exit(f"⛔ sommaire : aucune place après {num}")
        k = H.index(f'<li value="{min(suivants)}">'); H = H[:k] + li + H[k:]; ajouts += 1
    open(p, "w", encoding="utf-8").write(H)
    return ajouts


def main(nums):
    nums = [str(int(n)) for n in nums]
    env = dict(os.environ, CASCADE_MASTER=MASTER, CASCADE_OUTILS=OUTILS)
    liste = []
    for n in nums:
        r = sh("python3", f"{OUTILS}/algo/reconstruire_un.py", n, cwd=OUTILS, env=env)
        if r.returncode or r.stdout.count("VERT") < 2 or "ROUGE" in r.stdout:
            sys.exit(f"⛔ SSP {n} non VERT :\n{r.stdout[-600:]}{r.stderr[-400:]}")
        d = dossiers(n)
        liste += [os.path.relpath(os.path.join(d, f), MASTER) for f in sorted(os.listdir(d))]
    open("/tmp/pub.txt", "w").write("\n".join(liste) + "\n")
    nom = "pub_" + ("_".join(n.zfill(3) for n in nums) if len(nums) <= 6 else f"{nums[0].zfill(3)}-{nums[-1].zfill(3)}_{len(nums)}ssp")
    os.makedirs("/mnt/user-data/outputs/sn", exist_ok=True)
    arch = f"/mnt/user-data/outputs/sn/{nom}.tar.gz"
    for extra, out in (([], arch), (["--rename", RENOM], f"/tmp/{nom}_t.tar.gz")):
        r = sh("python3", SN, "pack", "--src", MASTER, "--include", "*", "--from-list", "/tmp/pub.txt", *extra, "--out", out)
        if r.returncode:
            sys.exit(r.stderr)
    print(sh("python3", SN, "unpack", "--archive", f"/tmp/{nom}_t.tar.gz", "--dest", TREES).stdout.strip())
    print(f"sommaire : {sommaire()} SSP ajouté(s)")
    sh("git", "add", "-A", "Cascade-SSP-Trees", cwd=DEPOT)
    if sh("git", "diff", "--cached", "--quiet", cwd=DEPOT).returncode == 0:
        print("git : rien de neuf, aucun commit")
    else:
        msg = f"Cascades {', '.join(n.zfill(3) for n in nums) if len(nums) <= 6 else str(len(nums)) + ' SSP'} publiées (concordance 0 écart)" + ATTRIB
        sh("git", "commit", "-q", "-m", msg, cwd=DEPOT)
        sh("git", "pull", "-q", "--rebase", "origin", "main", cwd=DEPOT)
        r = sh("git", "push", "-q", "origin", "main", cwd=DEPOT)
        tete = sh("git", "rev-parse", "--short", "HEAD", cwd=DEPOT).stdout.strip()
        dist = sh("git", "ls-remote", "origin", "refs/heads/main", cwd=DEPOT).stdout[:8]
        print(f"git : {tete} {'poussé' if tete == dist else '⛔ NON poussé : ' + r.stderr[-300:]}")
    print(f"PC : device_commit_files {arch} -> C:\\Users\\viald\\Documents\\_supernova_transit\\{nom}.tar.gz ; "
          f"puis bash publier_pc.sh {nom}.tar.gz")


if __name__ == "__main__":
    main(sys.argv[1:]) if sys.argv[1:] else sys.exit(__doc__)
