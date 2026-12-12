# Lot 6 (08.12.2026, après RE2) : outils communs. Sources de rappel : références réelles uniquement.
import re, json
INT = re.compile(r"Référentiel|référentiel|Pratique |F\d\.\d+|/ pratique|pratique (suisse|néphro|hépato|pneumo|neuro)|référentiels de médecine du trafic|pratique des centres", re.I)
def interne(s): return bool(INT.search(s))
def court(s):
    s = s.strip()
    if s.startswith("[") and s.endswith("]"): s = s[1:-1]
    s = s.split(" — ")[0].strip()
    if len(s) > 150:
        c = s.rfind(",", 0, 150); s = s[:c if c > 60 else 150].rstrip(" ,;")
    return s
def defaut(it):
    r = [court(s) for s in it["correction"]["sources"] if not interne(s)]
    assert r, it["id"]
    return r[:2]
def rap(terme, survol, fenetre, sources=None):
    return {"terme": terme, "survol": survol, "fenetre": fenetre, "sources": sources}
def set_rappel(it, k, new):
    old = it["rappels"][k]
    src = new.get("sources")
    if src is None:
        src = [s for s in old["sources"] if not interne(s)] or defaut(it)
    it["rappels"][k] = {"terme": new["terme"], "survol": new["survol"], "fenetre": new["fenetre"], "sources": src}
def finaliser_sources(it):
    # remplace les sources internes restantes des deux rappels par des références réelles de l'item
    for r in it["rappels"]:
        if any(interne(s) for s in r["sources"]):
            r["sources"] = [s for s in r["sources"] if not interne(s)] or defaut(it)
