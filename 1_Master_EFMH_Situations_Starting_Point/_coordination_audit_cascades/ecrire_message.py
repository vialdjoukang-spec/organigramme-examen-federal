"""ecrire_message.py — seule voie recommandée pour écrire dans le fichier de coordination.

  python ecrire_message.py --de Orcha_1 --a Orcha_2 --objet "FAIT 045 (0 écart)" "ligne 1" ["ligne 2" … ≤ 4]
Refuse (code 1, rien n'est écrit) au-delà de 4 lignes ou de 280 signes par ligne. Horodate à l'heure de Zurich.
"""
import argparse, datetime, pathlib, sys, zoneinfo
from garde_messages import FICHIER, MAX_LIGNES, MAX_SIGNES, fautes

p = argparse.ArgumentParser()
p.add_argument("--de", required=True); p.add_argument("--a", required=True); p.add_argument("--objet", required=True)
p.add_argument("lignes", nargs="+")
a = p.parse_args()
lignes = [l.strip() for l in a.lignes if l.strip()]
if len(lignes) > MAX_LIGNES or any(len(l) + 2 > MAX_SIGNES for l in lignes) or len(a.objet) > 160:
    sys.exit(f"⛔ REFUSÉ : {len(lignes)} lignes (max {MAX_LIGNES}), {MAX_SIGNES} signes par ligne, objet ≤ 160. Contracte.")
h = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Zurich")).strftime("%Y-%m-%d %H:%M")
bloc = f"\n### {h} — {a.de} → {a.a} — {a.objet}\n" + "".join(f"- {l.lstrip('- ')}\n" for l in lignes)
texte = FICHIER.read_text(encoding="utf-8")
FICHIER.write_text(texte.rstrip("\n") + "\n" + bloc, encoding="utf-8")
f = fautes(FICHIER.read_text(encoding="utf-8"))
print("✅ écrit : " + bloc.splitlines()[1] if not f else "⚠ écrit, mais le fichier contient d'autres messages trop longs :\n" + "\n".join(f))
