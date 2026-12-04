#!/usr/bin/env python3
"""recevoir_sync.py <sync.tar.gz> — côté nuage : intègre l'envoi de sync_cloud.py dans le Master miroir,
puis lance la concordance (sans numéro, ≈ 9 s) et liste les écarts.

Fiches, passation, scripts et coordination : toujours remplacés (le PC fait foi).
Fichiers arbre_decisionnel_* : écrits seulement s'ils manquent (le nuage les produit ; il fait foi pour eux).
Code de sortie : 0 = 0 écart ; 1 = écarts listés.
"""
import pathlib, re, subprocess, sys, tarfile

MASTER = pathlib.Path("/home/claude/atelier/c1/1_Master_EFMH_Situations_Starting_Point")
C = MASTER / "_coordination_audit_cascades"
neufs = remplaces = gardes = 0
with tarfile.open(sys.argv[1]) as tar:
    for m in tar.getmembers():
        if not m.isfile() or m.name.startswith("/") or ".." in pathlib.PurePosixPath(m.name).parts:
            continue
        cible = MASTER / m.name
        if "/arbre_decisionnel_" in m.name and cible.exists():
            gardes += 1; continue
        cible.parent.mkdir(parents=True, exist_ok=True)
        existe = cible.exists(); cible.write_bytes(tar.extractfile(m).read())
        remplaces += existe; neufs += not existe
# Dossier renommé sur le PC (suffixe _Aud…) : l'ancien nom du miroir est périmé -> mis de côté, jamais effacé.
import shutil, time
obs = pathlib.Path("/home/claude/atelier/_obsolete") / time.strftime("%Y%m%d_%H%M%S"); deplaces = 0
for aud in list(MASTER.glob("*/*_SSP_*_Aud*")) + list(MASTER.glob("*/*/*_SSP_*_Aud*")):
    vieux = aud.with_name(aud.name.split("_Aud")[0])
    if vieux.is_dir():
        obs.mkdir(parents=True, exist_ok=True); shutil.move(str(vieux), str(obs / vieux.name)); deplaces += 1
print(f"sync : {neufs} neufs, {remplaces} remplacés, {gardes} arbres du nuage gardés, {deplaces} anciens dossiers mis de côté")
r = subprocess.run([sys.executable, str(C / "concordance_cascade_fiches.py"), str(MASTER)],
                   capture_output=True, text=True, cwd=C)
print((r.stdout.strip().splitlines() or [r.stderr[-400:]])[-1].split(" -> ")[0])
ec = [l for l in (C / "concordance/CONCORDANCE.md").read_text(encoding="utf-8").splitlines()
      if re.match(r"^\| \d{3} ", l) and not l.rstrip().endswith("0 / 0 / 0 / 0 / 0 |")]
print("\n".join(ec) if ec else "0 écart sur toutes les lignes.")
sys.exit(1 if ec else 0)
