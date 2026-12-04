#!/usr/bin/env python3
"""Valide des QCM (fichier JSON = liste d'items, schéma « cahier » xAI). 0 token.
Usage : valider.py <fichier.json> [--plan-production plan_production.json] [--plan-kprime plan_kprime_lotN.json]
Sortie 0 = vert ; 1 = défauts listés.
"""
import json, re, sys, argparse

CHAMPS = ["reponse", "pourquoi_juste", "pourquoi_pas", "mecanisme", "piege", "conduite_suisse", "sources", "plus_fausse", "lecture_examen"]
VRAI = re.compile(r"^\s*(affirmation\s+)?(vraie?|juste|exacte|correcte)\b", re.I)
FAUX = re.compile(r"^\s*(affirmation\s+)?(faux|fausse|inexacte|incorrecte|distracteur)\b", re.I)

def lire(p):
    d = json.load(open(p, encoding="utf-8"))
    return d if isinstance(d, list) else d.get("items", [])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("f"); ap.add_argument("--plan-production"); ap.add_argument("--plan-kprime")
    a = ap.parse_args(); items = lire(a.f); E = []
    slots = {s["id"]: s for s in json.load(open(a.plan_production))["emplacements"]} if a.plan_production else {}
    pk = json.load(open(a.plan_kprime)) if a.plan_kprime else {}
    for x in items:
        i = x.get("id", "?"); c = x.get("correction") or {}; f = x.get("format")
        for k in ("id", "categorie", "ssp", "ssp_titre_fr", "format", "vignette", "question"):
            if not x.get(k): E.append(f"{i} : champ « {k} » vide")
        for k in CHAMPS:
            if k == "lecture_examen" and not str(i).startswith("XC-"): continue
            if not c.get(k): E.append(f"{i} : correction.{k} vide")
        if "compendium" in json.dumps(c.get("sources", ""), ensure_ascii=False).lower():
            E.append(f"{i} : source « Compendium » (exiger l'AIPS Swissmedic)")
        if len((x.get("vignette") or "").split()) < 40: E.append(f"{i} : vignette < 40 mots")
        pp = c.get("pourquoi_pas") or {}
        if f == "A":
            O = x.get("options") or []
            if len(O) != 5: E.append(f"{i} : type A sans 5 propositions")
            bon = str(x.get("correct", "")).strip()[:1]
            L = {o.get("lettre"): o.get("texte", "") for o in O}
            if bon not in L: E.append(f"{i} : lettre juste absente")
            elif len(L[bon]) == max(len(t) for t in L.values()) and sum(len(t) == len(L[bon]) for t in L.values()) == 1 and len(L[bon]) > 1.15 * sorted(len(t) for t in L.values())[-2]:
                E.append(f"{i} : la bonne réponse est nettement la plus longue (indice)")
            if set(pp) | {bon} != set(L): E.append(f"{i} : pourquoi_pas ne couvre pas tous les distracteurs")
            if not str(c.get("reponse", "")).strip().startswith(bon): E.append(f"{i} : correction.reponse ne commence pas par {bon}")
            if i in slots and slots[i].get("lettre_juste") != bon: E.append(f"{i} : lettre juste {bon} ≠ plan {slots[i].get('lettre_juste')}")
        elif f == "Kprime":
            O = x.get("options") or []
            if len(O) != 4: E.append(f"{i} : K′ sans 4 propositions")
            cles = ["+" if o.get("vrai") else "-" for o in O]
            if x.get("correct") != cles: E.append(f"{i} : « correct » {x.get('correct')} ≠ clés des propositions {cles}")
            for o in O:
                t = pp.get(o.get("lettre")) or ""
                if not t: E.append(f"{i} : K′ {o.get('lettre')} sans explication")
                elif o.get("vrai") and FAUX.match(t): E.append(f"{i} : CONTRADICTION K′ {o.get('lettre')} clé vraie, explication « fausse »")
                elif not o.get("vrai") and VRAI.match(t): E.append(f"{i} : CONTRADICTION K′ {o.get('lettre')} clé fausse, explication « vraie »")
                elif str(i).startswith("XC-") or i in pk:
                    if not (VRAI.match(t) or FAUX.match(t)): E.append(f"{i} : K′ {o.get('lettre')} explication sans « Vrai : »/« Faux : »")
            if i in slots and slots[i].get("cles") != cles: E.append(f"{i} : clés {cles} ≠ plan {slots[i].get('cles')}")
            if i in pk and pk[i]["nouvelles_cles"] != cles: E.append(f"{i} : clés {cles} ≠ plan K′ {pk[i]['nouvelles_cles']}")
        elif f == "LongMenu":
            lm = x.get("long_menu") or {}
            for k in ("consigne", "reponse_attendue", "acceptes"):
                if not lm.get(k): E.append(f"{i} : long_menu.{k} vide")
            if lm.get("reponse_attendue") and lm["reponse_attendue"].lower()[:20] not in str(c.get("reponse", "")).lower():
                E.append(f"{i} : réponse attendue absente de correction.reponse")
        if i in slots and slots[i]["format"] != f: E.append(f"{i} : format {f} ≠ plan {slots[i]['format']}")
    for i in pk:
        if i not in {x.get('id') for x in items} and a.plan_kprime and len(items) >= len(pk) // 2:
            pass
    print(f"{len(items)} items · {len(E)} défauts")
    for e in E[:200]: print(" -", e)
    sys.exit(1 if E else 0)

if __name__ == "__main__": main()
