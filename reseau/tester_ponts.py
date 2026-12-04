#!/usr/bin/env python3
"""tester_ponts.py — contrôle des ponts entre plateformes (Playwright + HTTP), 0 token.

Usage :
  local  : python3 reseau/tester_ponts.py --base /tmp/srv --captures DOSSIER
           (/tmp/srv/organigramme-examen-federal et /tmp/srv/Jeux_45_Spec/jeux = sites construits ; les URL publiées y sont servies)
  en ligne : python3 reseau/tester_ponts.py --captures DOSSIER --http 120
Vérifie : aucune erreur console, des termes marqués, la pastille au survol, le hash de qcm.html ;
--http N : N liens tirés de ponts.json, chacun doit répondre HTTP 200.
Signature : AAI (Anthropic AI)
"""
import argparse, json, os, random, sys, urllib.request
from playwright.sync_api import sync_playwright

PUB = "https://vialdjoukang-spec.github.io/"
O, J = PUB + "organigramme-examen-federal/", PUB + "Jeux_45_Spec/jeux/"
PAGES = [
    ("cascade_G1_algo", O + "cascades/1_G_Symptomes_Generaux/001_SSP_G1/G1_algorithme.html", "body"),
    ("cascade_G1_carte", O + "cascades/1_G_Symptomes_Generaux/001_SSP_G1/G1_arbre_decisionnel.html", "body"),
    ("cascade_S2.5_algo", O + "cascades/2_S_Symptomes_par_Systemes/S2_Thorax_Coeur_Poumons_Seins/044_SSP_S2.5/S2.5_algorithme.html", "body"),
    ("qcm_ssp", O + "reseau/qcm.html#gemini&ssp=S2.5", "qcm"),
    ("qcm_q", O + "reseau/qcm.html#xai&q=embolie", "qcm"),
    ("transversal", J + "transversal-site/index.html", "body"),
    ("biologie", J + "biologie-site/index.html#patho=acidocetose-diabetique", "body"),
    ("pentade", J + "plans/pentade.html", "body"),
    ("paraclinique", J + "paraclinique/index.html", "body"),
    ("arene45", J + "arene45/index.html", "body"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", help="dossier local du site construit, servi à la place de https://vialdjoukang-spec.github.io")
    ap.add_argument("--captures", default="/mnt/user-data/outputs/images")
    ap.add_argument("--http", type=int, default=0)
    ap.add_argument("--pages", default="")
    a = ap.parse_args()
    os.makedirs(a.captures, exist_ok=True)
    pref = "ponts_local_" if a.base else "ponts_"
    bilan, echecs = [], 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for nom, url, mode in PAGES:
            if a.pages and nom not in a.pages.split(","):
                continue
            for larg in (1440, 390):
                ctx = b.new_context(viewport={"width": larg, "height": 900}, has_touch=larg < 500, is_mobile=larg < 500)
                if a.base:
                    def servir(r):
                        u = r.request.url.split("#")[0].split("?")[0]
                        if u.startswith(PUB):
                            f = os.path.join(a.base, u[len(PUB):])
                            if f.endswith("/"):
                                f += "index.html"
                            return r.fulfill(path=f) if os.path.isfile(f) else r.fulfill(status=404, body="absent")
                        if u.startswith("http://localhost") or u.startswith("data:"):
                            return r.continue_()
                        return r.abort()
                    ctx.route("**/*", servir)
                pg = ctx.new_page()
                err = []
                # En local, les ressources externes (polices) sont coupées : leur échec n'est pas une erreur de la page.
                pg.on("console", lambda m: m.type == "error" and not (a.base and "ERR_FAILED" in m.text) and err.append(m.text))
                pg.on("pageerror", lambda e: err.append("pageerror: " + str(e)))
                pg.goto(url, wait_until="load", timeout=90000)
                try:
                    pg.wait_for_function("window.PONTS && window.PONTS.pret", timeout=30000)
                    pg.evaluate("window.PONTS.pret")
                except Exception as e:
                    err.append("PONTS absent : " + str(e)[:120])
                pg.wait_for_timeout(1500)
                info = {}
                if mode == "qcm":
                    info["filtre"] = pg.evaluate("document.querySelector('.meta .pastille') && document.querySelector('.meta .pastille').textContent")
                    info["pont_ssp"] = pg.evaluate("(document.getElementById('ponts-ssp')||{}).textContent||''")
                    pg.evaluate("""() => { const o = document.querySelector('.opt'); if (o) o.click();
                      document.querySelectorAll('.kp .vf button[data-v=\"1\"]').forEach(b => b.click()); const lm = document.getElementById('lm'); if (lm) lm.value = 'x'; }""")
                    pg.click("#valider")
                    pg.wait_for_timeout(900)
                n = pg.evaluate("document.querySelectorAll('.pv-t').length")
                info["termes"] = n
                pop = ""
                vis = pg.locator(".pv-t:visible").count() if n else 0
                info["visibles"] = vis
                if vis:
                    t = pg.locator(".pv-t:visible").first
                    t.scroll_into_view_if_needed()
                    if larg < 500:
                        t.tap()
                    else:
                        t.hover()
                    pg.wait_for_timeout(500)
                    pop = pg.evaluate("(document.querySelector('.pv-pop')||{}).innerText||''")
                    info["pastille"] = pop.replace("\n", " | ")[:160]
                    info["police"] = pg.evaluate("document.querySelector('.pv-pop') && getComputedStyle(document.querySelector('.pv-pop')).fontFamily")
                cap = os.path.join(a.captures, f"{pref}{nom}_{larg}.png")
                pg.screenshot(path=cap)
                ok = not err and (n > 0 or nom in ("paraclinique", "arene45")) and (not vis or pop)
                echecs += not ok
                bilan.append({"page": nom, "largeur": larg, "ok": ok, "erreurs": err[:5], **info, "capture": cap})
                print(("✅" if ok else "❌"), nom, larg, json.dumps(info, ensure_ascii=False)[:300], err[:3])
                ctx.close()
        b.close()
    if a.http:
        d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ponts.json"), encoding="utf-8"))
        tous = sorted({l["u"] for e in list(d["dx"].values()) + list(d["ssp"].values()) for L in e["liens"].values() for l in L})
        random.seed(20261204)
        ech = random.sample(tous, min(a.http, len(tous)))
        morts = []
        for u in ech:
            try:
                st = urllib.request.urlopen(urllib.request.Request(u.split("#")[0], method="GET"), timeout=30).status
            except Exception as e:
                st = getattr(e, "code", str(e)[:60])
            if st != 200:
                morts.append((u, st))
        print(f"HTTP : {len(ech)} liens vérifiés sur {len(tous)} ; {len(morts)} mort(s)")
        for m in morts:
            print("  ❌", m)
        echecs += len(morts)
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    main()
