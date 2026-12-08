# Lot 8 : détecteur de fuite R2 → clé (G9 + F9). Lexical, racines de 6 lettres, sans modèle.
# Score = part des racines « clé » (réponse + options vraies, hors racines de la vignette) retrouvées dans le R2 ; + similarité terme R1/R2.
import json, re, unicodedata, sys, csv
STOP = set("dans pour avec sans plus moins entre selon apres avant chez leur leurs cette cette sont etre fait faire doit peut tout tous toute toutes deux trois puis lors dont aussi elle elles ils quand comme mais encore".split())
def norm(t): return unicodedata.normalize("NFKD", str(t).lower()).encode("ascii", "ignore").decode()
def rac(t): return {w[:6] for w in re.findall(r"[a-z0-9]{4,}", norm(t)) if w not in STOP}
def items():
    for v in "01 02 03 04 05".split():
        yield from json.load(open(f"G/tour9/vague{v}_qcm.json", encoding="utf-8"))
    yield from json.load(open("F/tour9/qcm.json", encoding="utf-8"))
rows = []
for it in items():
    vign = rac(it.get("vignette", "")) | rac(it.get("question", "")) | rac(it.get("enonce", ""))
    c = it["correction"]; cle = rac(c.get("reponse", ""))
    for o in it.get("options", []):
        if o.get("vrai"): cle |= rac(o.get("texte", ""))
    cle -= vign
    r2 = it["rappels"][1]; r1 = it["rappels"][0]
    t2 = rac(r2["terme"] + " " + r2["survol"] + " " + r2["fenetre"])
    com = sorted(cle & t2)
    sc = len(com) / max(1, len(cle))
    st = len(rac(r1["terme"]) & rac(r2["terme"])) / max(1, len(rac(r2["terme"])))
    rows.append((it["id"], round(sc, 3), len(com), round(st, 2), r2["terme"], " ".join(com)))
rows.sort(key=lambda r: (-r[2], -r[1]))
out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/l8/detect_r2.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id", "score", "n_communs", "sim_terme_R1R2", "terme_R2", "racines_communes"]); w.writerows(rows)
print("items :", len(rows), "| n_communs ≥ 4 :", sum(r[2] >= 4 for r in rows), "| sim terme ≥ 0,5 :", sum(r[3] >= .5 for r in rows))
