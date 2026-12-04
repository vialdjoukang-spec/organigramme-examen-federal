#!/usr/bin/env python3
"""Espace QCMs : normalise les banques Anthropic, Gemini et xAI en un format unique.

Sortie : reseau/qcm/<producteur>.json  {"producteur","sources":[...],"items":[...]}
Item : id, ssp, titre, format (A|Kprime|LongMenu|Sequence), vignette, biologie,
       question, options[{l,t}], bonne (lettre) | kprime[{t,vrai}] | longmenu{reponse,acceptes},
       explication (texte), sources[], statut, origine.
Usage : construire_espace_qcm.py --anthropic DIR... --gemini DIR... --xai DIR... [--sortie reseau/qcm]
Un dossier est lu récursivement (*.json contenant une clé "items").
"""
import argparse, glob, json, os, sys

def txt(x):
    if x is None: return ""
    if isinstance(x, str): return x
    if isinstance(x, list): return "\n".join(txt(v) for v in x if v)
    if isinstance(x, dict): return "\n".join(f"{k.replace('_',' ').capitalize()} : {txt(v)}" for k, v in x.items() if v)
    return str(x)

def fmt(f):
    f = str(f or "").lower()
    if "k" in f: return "Kprime"
    if "menu" in f or f.startswith("long"): return "LongMenu"
    if "seq" in f: return "Sequence"
    return "A"

def lettre(i): return "ABCDEFGHIJ"[i]

def norm(it, origine):
    f = fmt(it.get("format"))
    vague = origine.split(os.sep)[0] if os.sep in origine else ""
    q = {"id": it.get("id"), "ssp": it.get("ssp") or it.get("ssp_code") or (vague[:1] + " · " + vague if vague[:1] in "GSFO" and vague else ""),
         "titre": it.get("ssp_titre_fr") or it.get("ssp_titre") or "",
         "format": f, "vignette": txt(it.get("vignette")), "question": txt(it.get("question")),
         "biologie": it.get("biologie") or it.get("donnees_paracliniques") or None,
         "origine": origine}
    opts = it.get("options") or []
    corr = it.get("correction") if isinstance(it.get("correction"), dict) else {}
    if f == "Kprime":
        kp = it.get("kprime") or []
        if kp: q["kprime"] = [{"t": k.get("affirmation") or k.get("texte"), "vrai": bool(k.get("vrai"))} for k in kp]
        elif opts and isinstance(opts[0], dict) and "vrai" in opts[0]:
            q["kprime"] = [{"t": o.get("texte"), "vrai": bool(o.get("vrai"))} for o in opts]
        else:
            rc = it.get("reponse_correcte")
            if isinstance(rc, list) and len(rc) == len(opts):
                q["kprime"] = [{"t": o if isinstance(o, str) else o.get("texte"), "vrai": str(v).lower() in ("true", "vrai", "+", "1")} for o, v in zip(opts, rc)]
            else: return None
    elif f == "LongMenu":
        lm = it.get("longmenu") or it.get("long_menu") or {}
        rep = lm.get("reponse") or lm.get("reponse_attendue") or it.get("correct") or it.get("reponse_correcte")
        if not rep: return None
        q["longmenu"] = {"consigne": lm.get("consigne", ""), "reponse": rep,
                         "acceptes": lm.get("synonymes") or lm.get("acceptes") or []}
    else:
        if not opts: return None
        q["options"] = [{"l": (o.get("lettre") or lettre(i)).upper(), "t": o.get("texte")} if isinstance(o, dict)
                        else {"l": lettre(i), "t": o} for i, o in enumerate(opts)]
        b = it.get("reponse") or it.get("correct") or it.get("reponse_correcte")
        if isinstance(b, list): b = b[0] if b else None
        if not b: return None
        q["bonne"] = str(b).strip()[:1].upper()
    expl = it.get("explication") or corr.get("synthese_concise") or corr.get("synthese_clinique") or ""
    plus = {k: corr.get(k) for k in ("facteur_discriminant", "pourquoi_juste", "pourquoi_pas", "piege", "conduite_suisse",
                                      "analyse_options", "piege_et_perle") if corr.get(k)}
    for k in ("distracteurs", "piege", "a_retenir"):
        if it.get(k): plus[k] = it[k]
    q["explication"] = txt(expl)
    q["details"] = txt(plus)
    src = it.get("sources") or corr.get("sources") or corr.get("reference_suisse") or []
    q["sources"] = [txt(s) for s in (src if isinstance(src, list) else [src])][:8]
    qual = it.get("qualite") or it.get("_audit") or {}
    q["statut"] = (qual.get("statut") if isinstance(qual, dict) else "") or ""
    return q

def lire(dossiers):
    items, sources = [], []
    for d in dossiers:
        n0 = len(items)
        for f in sorted(glob.glob(os.path.join(d, "**", "*.json"), recursive=True)):
            try: data = json.load(open(f, encoding="utf-8"))
            except Exception: continue
            if isinstance(data, list): lot = data
            elif isinstance(data, dict) and isinstance(data.get("items"), list): lot = data["items"]
            else: continue
            for it in lot:
                if isinstance(it, dict):
                    q = norm(it, os.path.relpath(f, d))
                    if q: items.append(q)
        sources.append({"dossier": os.path.basename(d.rstrip("/")), "items": len(items) - n0})
    vus, uniques = set(), []
    for q in items:
        cle = (q["id"], q["question"][:80])
        if cle not in vus: vus.add(cle); uniques.append(q)
    return uniques, sources

def main():
    ap = argparse.ArgumentParser()
    for p in ("anthropic", "gemini", "xai"): ap.add_argument("--" + p, nargs="*", default=[])
    ap.add_argument("--sortie", default=os.path.join(os.path.dirname(__file__), "qcm"))
    a = ap.parse_args()
    os.makedirs(a.sortie, exist_ok=True)
    noms = {"anthropic": "Anthropic · Claude", "gemini": "Google · Gemini", "xai": "xAI · Grok"}
    bilan = {}
    for p in noms:
        items, sources = lire(getattr(a, p))
        json.dump({"producteur": noms[p], "sources": sources, "items": items},
                  open(os.path.join(a.sortie, p + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        bilan[p] = {"items": len(items), "formats": {f: sum(q["format"] == f for q in items) for f in ("A", "Kprime", "LongMenu", "Sequence")}, "sources": sources}
    json.dump(bilan, open(os.path.join(a.sortie, "bilan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(bilan, ensure_ascii=False))

if __name__ == "__main__": main()
