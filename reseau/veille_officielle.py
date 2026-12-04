#!/usr/bin/env python3
"""veille_officielle.py — veilles de Vial fondées UNIQUEMENT sur les sources officielles (OFSP / MEBEKO).

  python3 reseau/veille_officielle.py [--sortie reseau/veilles.json] [--avant URL_ou_fichier]
Lit chaque page officielle, en extrait les phrases qui portent une date, une année, un délai, un émolument
ou une pièce à fournir, et écrit veilles.json. Avec --avant, compare aux empreintes précédentes et écrit
« change=true|false » dans $GITHUB_OUTPUT (pour ouvrir une issue, donc un courriel à Vial).
"""
import hashlib, html, json, os, re, sys, time, urllib.request

VEILLES = [
 {"id": "examen", "icone": "📅", "titre": "Examen fédéral de médecine humaine — dates et délais",
  "sources": ["https://www.bag.admin.ch/fr/examen-federal-en-medecine-humaine",
              "https://www.bag.admin.ch/fr/inscription-a-lexamen-federal"]},
 {"id": "mebeko", "icone": "🗂️", "titre": "MEBEKO — diplôme étranger enregistré : admission à l'examen fédéral pour obtenir le diplôme fédéral",
  "cas": "Diplôme étranger déjà enregistré par la MEBEKO. L'enregistrement ne permet pas de s'inscrire : il faut une décision d'admission directe de la MEBEKO (36 mois d'activité clinique en Suisse à 100 % : examen entier ; 60 mois : QCM seul), demandée au plus tard 6 à 8 semaines avant le délai d'inscription du 31 mars.",
  "garder": r"(examen fédéral|admission|diplôme fédéral|possibilit|mesures de compensation|émolument|frais|francs|CHF|délai|inscri|dossier|documents? à fournir|formulaire)",
  "exclure": r"(demandes d.enregistrement reçues|confirmations de réception|support par e-mail|médecine dentaire|vétérinaire|pharmacie|chiropratique|linguistique|britanniques|duplicata|reconnaissance indirecte|plusieurs diplômes|inscription d.une langue|langue officielle|aucune inscription de langue|autre langue|niveau B2|PROFILES|Pour en savoir davantage)",
  "sources": ["https://www.bag.admin.ch/fr/deposer-une-demande-de-reconnaissance-dun-diplome-de-profession-medicale-delivre-dans-un-etat-tiers-hors-de-lueaele",
              "https://www.bag.admin.ch/fr/examen-federal-en-medecine-humaine",
              "https://www.bag.admin.ch/fr/inscription-a-lexamen-federal"]},
]
MOTS = re.compile(r"(\b20[2-3]\d\b|délai|inscri|émolument|frais|CHF|francs|dossier|document|formulaire|attestation|copie|examen|mesures de compensation|procédure|possibilit|condition)", re.I)

def texte(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 veille-Vial"})
    h = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
    h = re.sub(r"(?is)<(script|style|nav|footer|header)[^>]*>.*?</\1>", " ", h)
    titre = html.unescape(re.search(r"(?is)<title>(.*?)</title>", h).group(1).strip()) if re.search(r"(?is)<title>", h) else url
    liens = [(html.unescape(re.sub(r"<[^>]+>", "", t)).strip(), u) for u, t in re.findall(r'(?is)<a[^>]+href="([^"]+\.pdf[^"]*)"[^>]*>(.*?)</a>', h)]
    h2 = re.sub(r"(?is)</?(strong|b|em|i|span|a|abbr|sup|sub|small)\b[^>]*>", "", h)
    t = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", h2))
    lignes = [re.sub(r"\s+", " ", l).strip() for l in t.split("\n")]
    coupe = next((k for k, l in enumerate(lignes) if l.startswith("Obtention du diplôme fédéral en médecine dentaire")), None)
    fin = next((k for k, l in enumerate(lignes) if l.startswith("Autorisation d’exercer la profession")), None)
    if coupe is not None and fin is not None and fin > coupe: lignes = lignes[:coupe] + lignes[fin:]
    return titre, [l for l in lignes if 25 <= len(l) <= 400 and not re.match(r"^PDF\s*[\d.,]+\s*[kKM]B", l)], liens

def main():
    a = sys.argv; out = a[a.index("--sortie") + 1] if "--sortie" in a else "reseau/veilles.json"
    avant = {}
    if "--avant" in a:
        src = a[a.index("--avant") + 1]
        try:
            raw = urllib.request.urlopen(src, timeout=30).read() if src.startswith("http") else open(src, "rb").read()
            avant = {s["url"]: s["empreinte"] for v in json.loads(raw)["veilles"] for s in v["sources"]}
        except Exception as e:
            print("pas d'état précédent :", e)
    res, change = [], []
    for v in VEILLES:
        sources = []
        for u in v["sources"]:
            try:
                titre, lignes, liens = texte(u)
            except Exception as e:
                sources.append({"url": u, "titre": u, "erreur": str(e)[:120], "extraits": [], "documents": [], "empreinte": avant.get(u, "")}); continue
            vus, ex = set(), []
            for l in lignes:
                if v.get("garder") and not re.search(v["garder"], l, re.I): continue
                if v.get("exclure") and re.search(v["exclure"], l, re.I): continue
                if MOTS.search(l) and l not in vus:
                    vus.add(l); ex.append(l)
            emp = hashlib.sha256("\n".join(ex).encode()).hexdigest()[:16]
            if avant and avant.get(u) not in (None, emp):
                change.append(u)
            docs = [{"titre": re.sub(r"\s*PDF\s*[\d.,]+\s*[kKM]B.*$", "", t).strip() or "Document PDF", "url": d if d.startswith("http") else "https://www.bag.admin.ch" + d} for t, d in liens][:12]
            sources.append({"url": u, "titre": titre, "extraits": ex[:40], "documents": docs, "empreinte": emp})
        res.append({**{k: v[k] for k in ("id", "icone", "titre") }, "cas": v.get("cas", ""), "sources": sources})
    d = {"verifie_le": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "regle": "Seules les sources officielles (OFSP, MEBEKO) font foi.",
         "veilles": res, "changements": change}
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(f"{out} : {sum(len(s['extraits']) for v in res for s in v['sources'])} extraits ; changements : {change or 'aucun'}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"change={'true' if change else 'false'}\n"); f.write("pages=" + " ".join(change) + "\n")

if __name__ == "__main__":
    main()
