import re
import build_g11_p1 as P1
import build_g11_p2  # noqa
REMPL = {"GT11-001","GT11-006","GT11-009","GT11-010","GT11-013","GT11-018","GT11-019"}
P1.ITEMS[:] = [d for d in P1.ITEMS if d['id'] not in REMPL]
import build_g11_p3  # noqa
REMPL2 = {"GT11-006","GT11-010","GT11-018"}
P1.ITEMS[:] = [d for d in P1.ITEMS if d['id'] not in REMPL2]
import build_g11_p4  # noqa
REMPL3 = {"GT11-002","GT11-007","GT11-015"}   # contre-audit CA_G11V01 (08.12.2026)
P1.ITEMS[:] = [d for d in P1.ITEMS if d['id'] not in REMPL3]
import build_g11_p5  # noqa
import build_g11_p6  # noqa
# Aucune marque ni nom de fabricant, y compris dans les libellés et fichiers de sources (contre-audit 08.12.2026)
FAB = re.compile(r"\s*\((?:Mepha Pharma|Mepha|Novartis|MSD|Bioprojet|Dalita|Novo Nordisk)\)")
FIC = {"aips_neomercazole.txt":"aips_carbimazole.txt","aips_wakix.txt":"aips_pitolisant.txt","aips_zometa.txt":"aips_acide_zoledronique.txt"}
for d in P1.ITEMS:
    d["src"] = [(FAB.sub("", a), b, FIC.get(c, c)) for a, b, c in d["src"]]
P1.ITEMS.sort(key=lambda d: d['id'])
ITEMS = P1.ITEMS; T = P1.T
