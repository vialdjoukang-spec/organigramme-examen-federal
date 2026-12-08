# Lot 9 (RE5, M2) : contrôle automatique « chaque valeur de dose (nombre + unité) d'un item figure littéralement dans son extrait ».
# Usage (depuis QCMs_XAI) : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/controle_doses_extraits.py > .../controle_doses_extraits_lot9.txt
# Valeurs de dose : nombre (ou intervalle) suivi d'une unité de dose (mg, µg, g, UI, ml, unités, kcal, kJ, mmol/h, mmol/kg, l/min, mg/kg, µg/kg/min…) dans reponse, pourquoi_juste,
# pourquoi_pas, conduite_suisse, lecture_examen et options. Les concentrations de laboratoire (/l, /dl) et la vignette sont exclues.
# Un item est « couvert » s'il a au moins un extrait dans la section « Lot 9 (RE5) » d'EXTRAITS.md ; sa valeur est « retrouvée » si nombre + unité figurent dans les extraits de l'item.
# Les valeurs non retrouvées sont soit corrigées (extrait ajouté), soit listées ici comme « absentes de l'extrait » avec leur contexte ; les items sans aucun extrait sont comptés à part.
import json, re, glob, os, sys
H = os.path.dirname(os.path.abspath(__file__)); Q = os.path.abspath(os.path.join(H, "..", "..", ".."))
NUM = r"\d+(?:[ \u202f\u00a0'’]\d{3})*(?:[.,]\d+)?"
UNITS = r"(?:µg|mcg|mg|g|UI|IU|ml|mL|unités|U|kcal|kJ|mmol|l)(?:/(?:kg|m²|m2|j|jour|h|heure|min|semaine|mois|prise|dose|mL|ml))*"
RX = re.compile(r"(?<![\w.,/])(" + NUM + r")(?:\s*(?:à|-|–|‒|—)\s*(" + NUM + r"))?\s*(" + UNITS + r")(?![\w²])(?!/(?:l|L|dl|dL)\b)")
def num(s): return s.replace("\u202f", "").replace("\u00a0", "").replace("'", "").replace("’", "").replace(" ", "").replace(",", ".")
def canon_unit(u):
    u = u.replace("mcg", "µg").replace("IU", "UI").replace("mL", "ml").replace("m2", "m²")
    return u
def tokens(text):
    out = []
    for m in RX.finditer(text):
        u = canon_unit(m.group(3))
        base = u.split("/")[0]
        if base == "l" and not u.startswith("l/min"): continue     # litres seuls : volumes, non doses
        if base == "mmol" and not re.search(r"/(h|kg)", u): continue  # mmol/l, mmol seuls : valeurs de laboratoire
        if base == "U" and u != "U": continue
        if base in ("g", "ml", "U") and not m.group(0).strip(): continue
        ctx = text[max(0, m.start() - 40): m.end() + 30]
        for g in (1, 2):
            if m.group(g): out.append((num(m.group(g)), u, ctx))
    return out
SYN = {"µg": r"(?:µg|μg|mcg|microg\w*)", "mg": r"mg", "g": r"(?:g|gr)(?![a-zµ])", "UI": r"(?:UI|IU|U\b)", "ml": r"m[lL]", "U": r"(?:U\b|units?|unités|Einheiten|E\b)", "kcal": r"kcal", "kJ": r"kJ", "mmol": r"mmol", "l": r"[lL]"}
def norm_ext(t):
    t = t.replace("\u202f", " ").replace("\u00a0", " ").replace("’", "'").replace("μ", "µ")
    t = re.sub(r"(?<![\d.,])(\d{1,3})[ '](?=\d{3}\b)", r"\1", t); t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    t = re.sub(r"m ?2\b", "m²", t); t = t.replace("⋅", "/")
    return t
def trouve(n, u, ext):
    base = u.split("/")[0]; rest = u[len(base):]
    syn = SYN.get(base, re.escape(base))
    REST = {"j": r"(?:j|jour|day|d|Tag)", "jour": r"(?:j|jour|day|d|Tag)", "h": r"(?:h|heure|hour|Stunde)", "min": r"(?:min|minute|Minuten?)", "semaine": r"(?:semaine|week|Woche)", "kg": r"kg", "m²": r"m²"}
    rest_rx = "".join(r"\s*/\s*" + REST.get(x, re.escape(x)) for x in rest.split("/") if x)
    pat = r"(?<![\d.])" + re.escape(n) + r"(?:\s*(?:[–\-‒]|à|to|bis)\s*\d+(?:\.\d+)?)?\s*" + syn + (rest_rx if rest_rx else "")
    if re.search(pat, ext, re.I): return True
    # intervalle dont la borne basse porte l'unité : « 2–6 L/min » : la borne haute suit un tiret
    pat2 = r"\d+(?:\.\d+)?\s*[–\-‒]\s*" + re.escape(n) + r"\s*" + syn + (rest_rx if rest_rx else "")
    return re.search(pat2, ext, re.I) is not None
def relache(n, u, ext):
    """2e niveau : le nombre et l'unité figurent tous deux dans l'extrait, sans être adjacents (cas d'un tableau dont l'unité est dans l'en-tête, ou « 60 mg Alpha-1-Proteinaseinhibitor/kg »)."""
    base = u.split("/")[0]; syn = SYN.get(base, re.escape(base))
    return re.search(r"(?<![\d.])" + re.escape(n) + r"(?![\d])", ext) is not None and re.search(r"(?<![a-zµ])" + syn + r"(?![a-zµ])", ext, re.I) is not None
def lire_extraits():
    t = open(os.path.join(H, "sources", "EXTRAITS.md"), encoding="utf-8").read()
    k = t.find("\n## Lot 9 (RE5)"); assert k >= 0, "section Lot 9 absente"
    sec = t[k:]; ext = {}; cur = None
    for l in sec.splitlines():
        m = re.match(r"- ((?:[FG]T9-\d+ ?)+) — ", l)
        if m: cur = m.group(1).split(); continue
        if cur and l.startswith("  - l."):
            for i in cur: ext.setdefault(i, []).append(l)
    return ext
CHAMPS = ["reponse", "pourquoi_juste", "conduite_suisse", "lecture_examen"]
def textes(it):
    c = it["correction"]; t = [c.get(k, "") for k in CHAMPS] + list(c.get("pourquoi_pas", {}).values()) + [o["texte"] for o in it["options"]]
    return " || ".join(x for x in t if x)
def main():
    ext = lire_extraits(); items = {}
    for f in sorted(glob.glob(os.path.join(Q, "G/tour9/vague0?_qcm.json"))) + [os.path.join(Q, "F/tour9/qcm.json")]:
        for it in json.load(open(f, encoding="utf-8")): items[it["id"]] = it
    ok = ko = ok2 = 0; lache = []; sans = []; couverts = 0; echecs = []
    for i, it in sorted(items.items()):
        tk = tokens(textes(it))
        seen = set(); tk = [x for x in tk if not ((x[0], x[1]) in seen or seen.add((x[0], x[1])))]
        if not tk: continue
        if i not in ext: sans.append((i, tk)); continue
        couverts += 1; e = norm_ext(" ".join(ext[i]))
        for n, u, ctx in tk:
            if trouve(n, u, e): ok += 1
            elif relache(n, u, e): ok2 += 1; lache.append((i, n, u))
            else: ko += 1; echecs.append((i, n, u, re.sub(r"\s+", " ", ctx)))
    print("# Contrôle automatique : valeurs de dose (nombre + unité) de l'item retrouvées littéralement dans ses extraits (EXTRAITS.md, section Lot 9)")
    print(f"items avec valeurs de dose : {couverts + len(sans)} | avec extrait : {couverts} | sans aucun extrait : {len(sans)}")
    print(f"valeurs retrouvées (nombre et unité adjacents) : {ok} | retrouvées en 2e niveau (nombre et unité dans l'extrait, non adjacents) : {ok2} | absentes de l'extrait : {ko}")
    print("\n## Valeurs absentes de l'extrait (item, valeur, contexte dans l'item)")
    for i, n, u, ctx in echecs: print(f"- {i} {n} {u} : …{ctx}…")
    print("\n## Retrouvées au 2e niveau seulement (nombre et unité non adjacents : unité dans l'en-tête d'un tableau, ou unité composée)")
    print(", ".join(f"{i} {n} {u}" for i, n, u in lache))
    print("\n## Items avec valeurs de dose et sans aucun extrait local (extraits à relever ou source non locale)")
    for i, tk in sans: print(f"- {i} : " + ", ".join(f"{n} {u}" for n, u, _ in tk[:12]) + (" …" if len(tk) > 12 else ""))
    return 1 if ko else 0
if __name__ == "__main__": sys.exit(main())
