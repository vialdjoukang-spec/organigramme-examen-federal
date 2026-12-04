#!/usr/bin/env python3
"""miroir_github.py — tient à jour, dans le dépôt GitHub, le dossier de nom IDENTIQUE au Master du PC
(décision de Vial, 2026-12-04 17:58) : 1_Master_EFMH_Situations_Starting_Point/ à la racine de main.

Contenu : fiches auditées (json_*audité*), cascades et algorithmes (arbre_decisionnel_*), dossier
_coordination_audit_cascades/ (sans revue_medicale/ ni __pycache__/). Copie seulement les fichiers dont le
sha256 diffère (cache haché) ; ne supprime rien ; commit + push seulement s'il y a un changement.
  python3 miroir_github.py
"""
import hashlib, os, pathlib, shutil, subprocess, sys

SRC = pathlib.Path("/home/claude/atelier/c1/1_Master_EFMH_Situations_Starting_Point")
DEPOT = pathlib.Path("/home/claude/organigramme-examen-federal")
DST = DEPOT / SRC.name
ATTRIB = ("\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
          "Claude-Session: https://claude.ai/code/session_01JErHPoo83awmGymvs49zEQ")

def retenu(r: str) -> bool:
    if "__pycache__" in r or "/revue_medicale/" in r or r.startswith("_coordination_audit_cascades/revue_medicale"):
        return False
    if r.startswith("_coordination_audit_cascades/"):
        return True
    parts = r.split("/")
    return any(p.startswith("arbre_decisionnel_") or (p.startswith("json_") and "audité" in p) for p in parts[:-1])

sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
neufs = changes = 0
for f in SRC.rglob("*"):
    if not f.is_file():
        continue
    r = f.relative_to(SRC).as_posix()
    if not retenu(r):
        continue
    d = DST / r
    if d.exists() and d.stat().st_size == f.stat().st_size and sha(d) == sha(f):
        continue
    neufs += not d.exists(); changes += d.exists()
    d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, d)
# Dossiers SSP disparus de la source (renommés _Aud… sur le PC) : retirés du miroir.
import re as _re
for d in list(DST.glob("*/*_SSP_*")) + list(DST.glob("*/*/*_SSP_*")):
    if d.is_dir() and _re.match(r"\d+_SSP_", d.name) and not (SRC / d.relative_to(DST)).exists():
        subprocess.run(["git", "rm", "-rq", str(d.relative_to(DEPOT))], cwd=DEPOT); print(f"miroir : retiré {d.name}")
print(f"miroir : {neufs} neufs, {changes} changés -> {DST.relative_to(DEPOT)}/")
run = lambda *c: subprocess.run(c, cwd=DEPOT, capture_output=True, text=True)
run("git", "add", "-A", SRC.name)
if run("git", "diff", "--cached", "--quiet").returncode == 0:
    print("git : rien de neuf"); sys.exit(0)
run("git", "commit", "-q", "-m", f"Miroir du Master : {neufs} neufs, {changes} changés" + ATTRIB)
run("git", "pull", "-q", "--rebase", "origin", "main")
r = run("git", "push", "-q", "origin", "main")
tete = run("git", "rev-parse", "--short", "HEAD").stdout.strip()
dist = run("git", "ls-remote", "origin", "refs/heads/main").stdout[:8]
print(f"git : {tete} " + ("poussé" if tete == dist else "⛔ NON poussé : " + r.stderr[-300:]))
