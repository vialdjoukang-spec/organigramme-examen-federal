#!/usr/bin/env python3
"""Espace QCMs : normalise les banques Anthropic, Gemini et xAI en un format unique.

Sortie : reseau/qcm/<producteur>.json  {"producteur","sources":[...],"items":[...]}
Item : id, ssp, titre, format (A|Kprime|LongMenu|Sequence), vignette, biologie,
       question, options[{l,t}], bonne (lettre) | kprime[{t,vrai}] | longmenu{reponse,acceptes},
       explication (texte), sources[], statut, origine.
Usage : construire_espace_qcm.py --anthropic DIR... --gemini DIR... --xai DIR... [--sortie reseau/qcm]
Un dossier est lu récursivement (*.json contenant une clé "items").
V3 (rétro-compatible) : préserve `media` (fichier raster -> src relatif à qcm.html), `technique_complexification`
et `transversal`. Si un dossier --gemini est la racine gemini_antigravity, les sous-dossiers V3 certifiés
`unifie_v3/` (et `production_v3/` avec --inclure-production-v3) sont lus, items unitaires {"vignette":...} compris ;
les dossiers techniques `_*` (plan, harnais, audits) et `medias/` ne sont jamais lus comme banques.
"""
import argparse, glob, json, os, shutil, sys

V3_DIRS = ("unifie_v3", "production_v3")
MEDIA_EXT = (".jpg", ".jpeg", ".png", ".webp")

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
    # --- V3 : champs préservés (absents des banques historiques -> aucune modification de leurs items)
    tc = corr.get("technique_complexification") or it.get("technique_complexification")
    if tc: q["technique_complexification"] = txt(tc)
    tr = it.get("transversal")
    if isinstance(tr, dict) and tr.get("discipline"):
        q["transversal"] = {k: tr.get(k) for k in ("discipline", "discipline_nom", "notion_id", "integration", "specialite") if tr.get(k)}
    m = media_v3(it.get("media")) if V3_COURANT[0] else None
    if m: q["media"] = m
    return q

MEDIAS_A_COPIER = []
V3_COURANT = [False]  # médias préservés pour les seuls items V3 (les banques historiques restent octet pour octet identiques)

def media_v3(md):
    """Média raster réel uniquement (jamais de placeholder a_completer, jamais CSV/SVG)."""
    if not isinstance(md, dict) or md.get("a_completer"): return None
    fic = md.get("fichier") or md.get("src") or md.get("chemin")
    if not fic or not str(fic).lower().endswith(MEDIA_EXT): return None
    fic = str(fic).replace("\\", "/")
    base = os.path.basename(fic)
    t = base[:1].upper() if base[:1].upper() in "GFSO" else ""
    src = "qcm/medias/" + (t + "/" if t else "") + base
    MEDIAS_A_COPIER.append((fic, src))
    return {"src": src, "type": md.get("type") or "", "consigne": md.get("consigne_neutre") or "",
            "legende": md.get("legende_post_validation") or md.get("legende") or "",
            "source": md.get("source") or "", "licence": md.get("licence") or ""}

def fichiers_banque(d, avec_production):
    """Fichiers JSON d'un dossier banque. Racine gemini_antigravity : ignore `_*` et `medias`, ajoute les dossiers V3."""
    if os.path.isdir(os.path.join(d, "cahier")) and os.path.isdir(os.path.join(d, "_plan_exponentiel")) or \
            any(os.path.isdir(os.path.join(d, v)) for v in V3_DIRS):
        out = []
        for e in sorted(os.listdir(d)):
            p = os.path.join(d, e)
            if not os.path.isdir(p) or e.startswith("_") or e == "medias": continue
            if e == "production_v3" and not avec_production: continue
            out += sorted(glob.glob(os.path.join(p, "**", "*.json"), recursive=True))
        return out
    return sorted(glob.glob(os.path.join(d, "**", "*.json"), recursive=True))

def est_v3(chemin):
    parts = chemin.replace("\\", "/").split("/")
    return any(v in parts for v in V3_DIRS)

def lire(dossiers, avec_production=False):
    items, sources = [], []
    for d in dossiers:
        n0 = len(items)
        for f in fichiers_banque(d, avec_production):
            try: data = json.load(open(f, encoding="utf-8"))
            except Exception: continue
            if isinstance(data, list): lot = data
            elif isinstance(data, dict) and isinstance(data.get("items"), list): lot = data["items"]
            elif isinstance(data, dict) and "vignette" in data and est_v3(f): lot = [data]
            else: continue
            for it in lot:
                if isinstance(it, dict):
                    n_med = len(MEDIAS_A_COPIER)
                    V3_COURANT[0] = est_v3(f)
                    q = norm(it, os.path.relpath(f, d))
                    if q:
                        items.append(q)
                        if est_v3(f) and "production_v3" in f.replace("\\", "/").split("/"):
                            q["statut"] = q["statut"] or "contre-audit en attente"
                    for k in range(n_med, len(MEDIAS_A_COPIER)):
                        fic, src = MEDIAS_A_COPIER[k]
                        MEDIAS_A_COPIER[k] = (fic, src, os.path.dirname(f), d)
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
    ap.add_argument("--inclure-production-v3", action="store_true", help="lit aussi production_v3/ (items non certifiés, statut « contre-audit en attente »)")
    ap.add_argument("--copier-medias", action="store_true", help="copie les médias V3 référencés vers <sortie>/medias/<T>/")
    a = ap.parse_args()
    os.makedirs(a.sortie, exist_ok=True)
    noms = {"anthropic": "Anthropic · Claude", "gemini": "Google · Gemini", "xai": "xAI · Grok"}
    bilan = {}
    for p in noms:
        items, sources = lire(getattr(a, p), a.inclure_production_v3)
        json.dump({"producteur": noms[p], "sources": sources, "items": items},
                  open(os.path.join(a.sortie, p + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        bilan[p] = {"items": len(items), "formats": {f: sum(q["format"] == f for q in items) for f in ("A", "Kprime", "LongMenu", "Sequence")}, "sources": sources}
    json.dump(bilan, open(os.path.join(a.sortie, "bilan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.copier_medias:
        n_cop = 0
        for x in MEDIAS_A_COPIER:
            if len(x) != 4: continue
            fic, src, dir_item, racine = x
            cands = [os.path.normpath(os.path.join(b, fic)) for b in (dir_item, racine, os.path.dirname(racine.rstrip("/\\")))]
            p = next((c for c in cands if os.path.isfile(c)), None)
            if not p: continue
            dest = os.path.join(a.sortie, *src.split("/")[1:])
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if not os.path.isfile(dest) or os.path.getsize(dest) != os.path.getsize(p):
                shutil.copy2(p, dest); n_cop += 1
        print(f"medias copies : {n_cop}", file=sys.stderr)
    print(json.dumps(bilan, ensure_ascii=False))

if __name__ == "__main__": main()
