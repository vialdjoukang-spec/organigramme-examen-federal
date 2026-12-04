#!/usr/bin/env python3
"""tester_progression.py — scénario de bout en bout de la progression unifiée (Playwright, 0 token).

Usage :
  local    : python3 reseau/tester_progression.py --base /tmp/site
             (/tmp/site/organigramme-examen-federal et /tmp/site/Jeux_45_Spec/jeux = sites construits ; les URL publiées y sont servies)
  en ligne : python3 reseau/tester_progression.py
Scénario : organigramme (état initial) → lecture d'un cours audité (horloge simulée, parties vues) → vignette du cours →
QCM Gemini filtrés → cascade jusqu'à une conclusion → arène 45 (autre dépôt, même origine) → tableau de bord →
conseil R1 → clic vers le bon cours → plan 14 jours → organigramme (séances synchronisées, « Conseils du jour »).
Contrôles : aucune erreur console, données persistées entre les deux sites. Captures 1440 et 390 px.
Signature : AAI (Anthropic AI)
"""
import argparse, json, os, sys
from playwright.sync_api import sync_playwright

PUB = "https://vialdjoukang-spec.github.io/"
O, J = PUB + "organigramme-examen-federal/", PUB + "Jeux_45_Spec/jeux/"
SSP = "G1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--captures", default="/mnt/user-data/outputs/images")
    a = ap.parse_args()
    os.makedirs(a.captures, exist_ok=True)
    suf = "_local" if a.base else ""
    ok, erreurs, faits = True, [], []

    def verif(cond, msg):
        nonlocal ok
        faits.append(("✅" if cond else "❌") + " " + msg)
        ok = ok and bool(cond)

    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="fr-CH", timezone_id="Europe/Zurich")
        if a.base:
            def servir(r):
                u = r.request.url.split("#")[0].split("?")[0]
                if u.startswith(PUB):
                    f = os.path.join(a.base, u[len(PUB):])
                    if f.endswith("/"):
                        f += "index.html"
                    return r.fulfill(path=f) if os.path.isfile(f) else r.fulfill(status=404, body="absent")
                if "fonts.g" in u:
                    return r.continue_()
                return r.abort()
            ctx.route("**/*", servir)

        def page(url, nom):
            pg = ctx.new_page()
            pg.on("console", lambda m: m.type == "error" and erreurs.append(f"{nom} : {m.text[:160]}"))
            pg.on("pageerror", lambda e: erreurs.append(f"{nom} (JS) : {str(e)[:160]}"))
            pg.goto(url, wait_until="load")
            return pg

        # 0. organigramme : état initial (orga-ef créé par l'application au premier enregistrement)
        pg = page(O, "organigramme")
        pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ if(!localStorage.getItem('orga-ef')) localStorage.setItem('orga-ef', JSON.stringify({seances:{},params:{exam:'2027-08-03',obj:120,pass:1,disp:{gilt:0,fs:100}},exi:{}})) }")
        n0 = pg.evaluate("()=>Object.keys(JSON.parse(localStorage.getItem('orga-ef')).seances).length")
        pg.close()

        # 1. lecture du cours audité (horloge simulée : 6 minutes d'activité)
        pg = ctx.new_page()
        pg.on("console", lambda m: m.type == "error" and erreurs.append(f"lecteur : {m.text[:160]}"))
        pg.on("pageerror", lambda e: erreurs.append(f"lecteur (JS) : {str(e)[:160]}"))
        pg.clock.install()
        pg.goto(O + f"cours-ssp/lecteur.html#{SSP}/DX.3", wait_until="load")
        pg.wait_for_selector("#art section")
        n_sec = pg.locator("#art section[id]").count()
        for i in range(n_sec):
            pg.evaluate(f"()=>document.querySelectorAll('#art section[id]')[{i}].scrollIntoView({{block:'center'}})")
            pg.mouse.move(400 + i, 400)
            pg.clock.run_for(4000)
        for _ in range(12):
            pg.mouse.move(500, 300); pg.mouse.wheel(0, 1)
            pg.clock.run_for(25000)
        v = pg.locator("#art .qcm .opt").first
        if v.count():
            v.click()
        pg.evaluate("()=>VialProg.vider()")
        e = pg.evaluate("()=>VialProg.etat()")
        F = e["ssp"].get(SSP, {}).get("c", {}).get("DX.3", {})
        verif(F.get("s", 0) >= 300, f"lecture du cours {SSP}/DX.3 enregistrée : {F.get('s', 0)} s")
        verif(len(F.get("vu", {})) >= n_sec - 2, f"parties vues : {len(F.get('vu', {}))} / {n_sec}")
        verif(pg.locator("#nav .prg").count() == 1, "barre de progression du SSP présente dans le lecteur")
        pg.screenshot(path=f"{a.captures}/progres_lecteur_1440{suf}.png")
        pg.close()

        # 2. Espace QCMs filtré sur le SSP : 6 réponses (5 fausses, 1 juste) → score < 60 %
        pg = page(O + f"reseau/qcm.html#gemini&ssp={SSP}", "qcm")
        pg.wait_for_selector(".opt")
        for i in range(6):
            bonne = pg.evaluate("()=>ETAT.liste[ETAT.i].bonne")
            lettres = pg.evaluate("()=>[...document.querySelectorAll('.opt')].map(o=>o.dataset.l)")
            if lettres:  # type A : la première juste, les suivantes fausses ; K′ et menu long sans réponse = faux
                choix = bonne if i == 0 else next(l for l in lettres if l != bonne)
                pg.click(f'.opt[data-l="{choix}"]')
            pg.click("#valider"); pg.wait_for_timeout(150)
            pg.click("#suiv"); pg.wait_for_timeout(150)
        pg.wait_for_timeout(400)
        verif(pg.locator("#cumul h2").count() == 1, "score cumulé par SSP affiché dans l'Espace QCMs : " + (pg.locator("#cumul h2").first.text_content() or ""))
        pg.screenshot(path=f"{a.captures}/progres_qcm_1440{suf}.png")
        pg.close()

        # 3. cascade parcourue jusqu'à une conclusion
        pg = page(O + f"cascades/1_G_Symptomes_Generaux/001_SSP_G1/G1_algorithme.html", "cascade")
        pg.wait_for_timeout(800)
        pg.click("#bJouer"); pg.wait_for_timeout(400)
        for _ in range(40):
            if (pg.locator("#dEtat").text_content() or "").startswith("Conclusion"):
                break
            bt = pg.locator("#carte .qd.cour .jb button")
            if not bt.count():
                break
            bt.nth(0).click(); pg.wait_for_timeout(200)
        pg.wait_for_timeout(300)
        cas = pg.evaluate(f"()=>(VialProg.etat().ssp['{SSP}']||{{}}).cas")
        verif(cas and cas.get("n", 0) >= 1, f"cascade menée jusqu'à une conclusion : {cas and list(cas.get('dx', {}).keys())[:1]}")
        pg.close()

        # 4. arène 45 (dépôt Jeux_45_Spec, même origine) : une réponse
        pg = page(J + "arene45/index.html", "arene45")
        pg.wait_for_timeout(1500)
        avant = pg.evaluate("()=>window.VialProg?Object.values(VialProg.etat().jours).reduce((a,j)=>a+j.s,0):-1")
        verif(avant >= 300, f"la mémoire écrite sur l'organigramme est lue depuis Jeux_45_Spec : {avant} s de lecture visibles")
        try:
            if not pg.locator("#go").count():
                pg.locator("#nav a").first.click(); pg.wait_for_timeout(800)
            pg.click("#go"); pg.wait_for_timeout(600)
            pg.locator(".opt").first.click()
            if pg.locator(".opt .vf button").count():
                for i in range(pg.locator(".opt").count()):
                    pg.locator(".opt").nth(i).locator(".vf button").first.click()
            pg.click("#val"); pg.wait_for_timeout(300)
            n45 = pg.evaluate("()=>Object.keys(VialProg.etat().items).filter(k=>k.startsWith('arene45:')).length")
            verif(n45 >= 1, f"réponse de l'arène 45 enregistrée dans la mémoire commune ({n45})")
        except Exception as x:
            verif(False, f"arène 45 : {x}")
        pg.close()

        # 5. tableau de bord → conseil R1 → clic vers le bon cours
        pg = page(O + "reseau/progres.html", "progres")
        pg.wait_for_selector(".con .r", timeout=15000)
        r1 = pg.locator(".con", has=pg.locator(".r", has_text="R1")).first
        verif(r1.count() == 1, "conseil R1 affiché : " + (r1.locator(".t").text_content() if r1.count() else "absent"))
        verif(pg.locator("#scores table").count() == 1, "tableau des scores par SSP et producteur")
        verif(pg.locator(".grille a").count() == 248, f"grille de couverture : {pg.locator('.grille a').count()} SSP")
        lien = r1.locator(".liens a").first.get_attribute("href")
        verif(f"cours-ssp/lecteur.html#{SSP}/DX." in lien, f"le premier lien du conseil vise un DD du cours audité : {lien.replace(PUB, '')}")
        lienq = r1.locator(".liens a", has_text="QCM").first.get_attribute("href")
        verif(f"reseau/qcm.html#gemini&ssp={SSP}" in lienq, f"le conseil vise les QCM Gemini filtrés : {lienq.replace(PUB, '')}")
        pg.screenshot(path=f"{a.captures}/progres_1440{suf}.png", full_page=True)
        pg.click("#ajout"); pg.wait_for_timeout(300)
        nplan = pg.evaluate("()=>VialProg.etat().orga.plan.length")
        verif(nplan > 0, f"plan de 14 jours mis en attente pour l'organigramme : {nplan} séances")
        r1.locator(".liens a").first.click()
        pg.wait_for_selector("#art section", timeout=15000)
        verif(pg.url.endswith(lien.split("#", 1)[1]) or "#" + lien.split("#", 1)[1] in pg.url, f"le clic ouvre le cours : {pg.url.replace(PUB, '')}")
        verif(lien.split("#", 1)[1].split("/")[1].replace("DX.", "") in (pg.locator(".ent .sur").text_content() or ""), "l'en-tête du cours correspond au DD conseillé")
        pg.close()

        # 6. organigramme : séances synchronisées + « Conseils du jour »
        pg = page(O, "organigramme")
        pg.wait_for_selector("#vp-conseils li", timeout=15000)
        S = pg.evaluate("()=>JSON.parse(localStorage.getItem('orga-ef')).seances")
        auto = [k for k, x in S.items() if k.startswith("vp-" + SSP) and x["done"] and x["act"] == "Cours CK"]
        plan = [k for k in S if k.startswith("vp-plan-")]
        verif(auto, f"séance « Cours CK » accomplie créée pour {SSP} : {auto[:1]} ({S[auto[0]]['dur'] if auto else 0} min)")
        verif(len(plan) == nplan, f"plan ajouté au calendrier : {len(plan)} séances")
        verif(len(S) == n0 + len(auto) + len(plan), "aucune séance existante perdue")
        kp = pg.locator("#kpis .kpi b").first.text_content()
        verif(kp and kp.strip().startswith("1"), f"l'indicateur « SSP couverts » de l'organigramme suit : {kp}")
        pg.screenshot(path=f"{a.captures}/progres_organigramme_1440{suf}.png")
        pg.reload(); pg.wait_for_timeout(1500)
        S2 = pg.evaluate("()=>JSON.parse(localStorage.getItem('orga-ef')).seances")
        verif(len(S2) == len(S), "rechargement : aucune séance en double")
        pg.close()

        # 7. lanceur : jauges
        pg = page(O + "reseau/index.html", "lanceur")
        pg.wait_for_selector(".jauge .bar", timeout=15000); pg.wait_for_timeout(500)
        verif(pg.locator(".jauge .bar").count() >= 7, f"jauges du lanceur : {pg.locator('.jauge .bar').count()}")
        verif(pg.locator("#barre-prog").count() == 1, "pastille « Ma progression » dans la tuile Lanceur de la barre commune")
        pg.screenshot(path=f"{a.captures}/progres_lanceur_1440{suf}.png")
        pg.close()

        # 8. captures mobiles 390 px avec la même mémoire
        etat = ctx.storage_state()
        m = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, storage_state=etat, locale="fr-CH", timezone_id="Europe/Zurich")
        if a.base:
            m.route("**/*", servir)
        for nom, url, sel in [("progres", O + "reseau/progres.html", ".con"), ("lecteur", O + f"cours-ssp/lecteur.html#{SSP}/DX.3", "#nav .prg"), ("lanceur", O + "reseau/index.html", ".jauge .bar")]:
            q = m.new_page()
            q.on("pageerror", lambda e, n=nom: erreurs.append(f"{n} 390 (JS) : {str(e)[:160]}"))
            q.goto(url); q.wait_for_selector(sel, timeout=15000); q.wait_for_timeout(500)
            q.screenshot(path=f"{a.captures}/progres_{nom}_390{suf}.png", full_page=(nom == "progres"))
            q.close()
        b.close()

    filtre = [x for x in erreurs if "fonts.g" not in x and "ERR_FAILED" not in x]
    verif(not filtre, f"aucune erreur console ({len(filtre)})")
    print("\n".join(faits))
    if filtre:
        print("\n".join(filtre[:20]))
    print("VERT" if ok else "ROUGE")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
