# Bibliothèque du lot 2 (08.12.2026) : applique des réécritures ciblées à des items de G/tour9, depuis des sauvegardes.
import json, re, os
def _sub(x, pairs):
    if isinstance(x, str):
        for a, b in pairs: x = x.replace(a, b)
        return x
    if isinstance(x, list): return [_sub(y, pairs) for y in x]
    if isinstance(x, dict): return {k: (v if k in ("sources", "credit", "credit_url") else _sub(v, pairs)) for k, v in x.items()}
    return x
def mod(i, v=None, q=None, o=None, lm=None, rep=None, pj=None, cor=None, diff=None, red=None, sub=None, kp=None, media_type=None, car_sans=None, car_avec=None):
    """v vignette ; q question ; o {lettre: texte} ; lm voisins ; rep texte de la réponse ; pj remplace pourquoi_pas ;
    cor champs de correction ; diff champs differentiels ; red champs redaction ; sub [(ancien, nouveau)] appliqué à la correction ;
    kp {lettre: texte} pour Kprime (énoncés a-d)"""
    c = i["correction"]
    if sub: i["correction"] = c = _sub(c, sub); i["redaction"] = _sub(i["redaction"], sub)
    if v is not None: i["vignette"] = v
    if q is not None: i["question"] = q
    if o:
        for opt in i["options"]:
            if opt["lettre"] in o: opt["texte"] = o[opt["lettre"]]
    if lm is not None: i["long_menu"]["voisins"] = list(lm)
    if rep is not None:
        m = re.match(r"^[A-E]\s*[.—:-]+\s*", c["reponse"]); c["reponse"] = (m.group(0) if m else "") + rep
    if pj is not None: c["pourquoi_pas"] = pj
    if cor: c.update(cor)
    if diff: i["differentiels"].update(diff)
    if red: i["redaction"].update(red)
    if media_type: i["media"]["type"] = media_type
    if car_sans: i["caracteristiques"] = [x for x in i["caracteristiques"] if x not in car_sans]
    if car_avec: i["caracteristiques"] = sorted(set(i["caracteristiques"]) | set(car_avec))
    return i
def run(spec, sauv, dst_path, ids_fns):
    d = json.load(open(sauv, encoding="utf-8")); n = 0
    for it in d:
        if it["id"] in ids_fns: ids_fns[it["id"]](it); n += 1
    assert n == len(ids_fns), (n, len(ids_fns))
    open(dst_path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    return n
