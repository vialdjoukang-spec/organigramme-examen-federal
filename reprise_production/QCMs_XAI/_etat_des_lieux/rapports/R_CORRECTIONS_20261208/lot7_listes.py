# Lot 7 : ajoute à _referentiels/longmenu_listes.json les termes des menus déroulants de FT9-067 et GT9-045 (ajout seul, ordre alphabétique conservé).
# Rejouer depuis QCMs_XAI : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/lot7_listes.py (rejeu depuis ...avant_corrections_20261208h.json)
import json, unicodedata
SAUV = "_referentiels/longmenu_listes.avant_corrections_20261208h.json"; DST = "_referentiels/longmenu_listes.json"
AJOUT = {"diagnostics": ["Glomérulonéphrite aiguë post-streptococcique", "Glomérulonéphrite membrano-proliférative", "Lithiase urinaire", "Néphropathie à IgA"],
         "examens": ["Anticorps antinucléaires", "Dosage des IgE totales", "Dosage du complément C4", "IgE spécifiques pour les aliments"]}
def cle(s): return unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
L = json.load(open(SAUV, encoding="utf-8"))
for k, v in AJOUT.items():
    assert not set(v) & set(L[k]), k
    L[k] = sorted(L[k] + v, key=cle)
open(DST, "w", encoding="utf-8").write(json.dumps(L, ensure_ascii=False, indent=1) + "\n")
print({k: len(v) for k, v in L.items()})
