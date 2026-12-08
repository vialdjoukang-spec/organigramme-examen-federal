import re
import build_f16_p1 as P1
import build_f16_p2  # noqa
REMPL = {"FT16-001","FT16-005","FT16-006","FT16-007","FT16-009","FT16-010","FT16-012","FT16-013","FT16-015","FT16-016","FT16-018","FT16-019"}
P1.ITEMS[:] = [d for d in P1.ITEMS if d['id'] not in REMPL]
import build_f16_p3  # noqa
REMPL2 = {"FT16-003","FT16-004","FT16-011","FT16-013"}   # contre-audit CA_F16V01 (08.12.2026)
P1.ITEMS[:] = [d for d in P1.ITEMS if d['id'] not in REMPL2]
import build_f16_p4  # noqa
import build_f16_p5  # noqa
import build_f16_p6  # noqa
# Aucune marque, y compris dans les libellés et noms de fichiers de sources (contre-audit 08.12.2026)
FIC = {"aips_konakion.txt":"aips_phytomenadione.txt","aips_konakion_ped.txt":"aips_phytomenadione_ped.txt",
       "aips_toxogonin.txt":"aips_obidoxime.txt","aips_marcoumar.txt":"aips_phenprocoumone.txt"}
for d in P1.ITEMS:
    d["src"] = [(a, b, FIC.get(c, c)) for a, b, c in d["src"]]
P1.ITEMS.sort(key=lambda d: d['id'])
ITEMS = P1.ITEMS; T = P1.T
