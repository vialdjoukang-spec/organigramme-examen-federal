/* progression.js — mémoire de progression UNIQUE de toutes les plateformes de Vial.
   Une ligne suffit pour brancher une page : <script src="https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/progression.js" defer></script>
   (barre-commune.js la charge déjà partout). Les deux sites GitHub Pages partagent l'origine vialdjoukang-spec.github.io :
   une seule mémoire sert donc l'organigramme, les cours, les QCM, les cascades et Jeux_45_Spec, sans serveur.
   Stockage : IndexedDB « vialprog » (magasin « etat ») + miroir localStorage « vialprog-etat » (lecture synchrone, repli).
   Le préfixe n'est PAS « orga- » : l'export, l'import et la restauration de l'organigramme n'y touchent donc jamais.
   API : VialProg.lu(plateforme, id, ssp, secondes) · VialProg.score(source, id, ssp, juste) · VialProg.etat()
         VialProg.section(ssp, fichier, section, total) · VialProg.cascade(ssp, diagnostic, reponses)
         VialProg.exporter() · VialProg.importer(objet) · VialProg.index() · VialProg.conseils(index, etat, orga)
         VialProg.planifier(liste) · VialProg.code(ssp) · VialProg.jour() · événement window « vialprog:change ».
   Aucune donnée ne quitte le navigateur. Signature : AAI (Anthropic AI) */
(function () {
  if (window.VialProg) return;
  const LS = "vialprog-etat", IDB = "vialprog", ICI = (document.currentScript && document.currentScript.src) || "";
  const BASE = ICI ? ICI.slice(0, ICI.lastIndexOf("/") + 1) : "https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/";
  const ORIG = BASE.replace(/reseau\/$/, "");
  const TZ = "Europe/Zurich";
  const PLAT = { pentade: "Sciences fondamentales", pharmacologie: "Pharmacologie", ssp: "Cours SSP · cascades", qcm: "Espace QCMs", paraclinique: "Paraclinique", transversal: "Transversales", jeu45: "Jeu 45 Spec", autre: "Autres pages" };
  const SOURCES = { anthropic: "Anthropic", gemini: "Gemini", xai: "xAI", cours: "Vignettes des cours", arene45: "Arène 45 Spec", chatgpt: "Banque ChatGPT" };

  /* ---------- dates (Europe/Zurich) ---------- */
  const fJ = new Intl.DateTimeFormat("fr-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit" });
  const fH = new Intl.DateTimeFormat("fr-CH", { timeZone: TZ, hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
  const jour = (d) => fJ.format(d || new Date());
  const minuteZ = (d) => { const [h, m] = fH.format(d || new Date()).split(":").map(Number); return h * 60 + m; };
  const maintenant = () => { const d = new Date(), j = jour(d), h = fH.format(d); return j + " " + h + " (heure de Zurich)"; };

  /* ---------- codes SSP (même règle que l'Espace QCMs) ---------- */
  function code(s) {
    s = String(s || "").replace(/SSP/i, "").trim().toUpperCase(); let m;
    if ((m = s.match(/^([GSFO])(\d)\.(\d{1,2})\b/))) return m[1] + m[2] + "." + (+m[3]);
    if ((m = s.match(/^([SFO])(\d)(\d{2})\b/))) return m[1] + m[2] + "." + (+m[3]);
    if ((m = s.match(/^G(\d{1,2})\b/))) return "G" + (+m[1]);
    return null;
  }

  /* ---------- état ---------- */
  const vide = () => ({ format: "vialprog", v: 1, rev: 0, cree: maintenant(), maj: "", jours: {}, pages: {}, ssp: {}, qcm: {}, items: {}, orga: { faits: {}, plan: [] } });
  function normaliser(e) {
    const b = vide(); if (!e || typeof e !== "object" || e.format !== "vialprog") return b;
    for (const k of Object.keys(b)) if (e[k] == null) e[k] = b[k];
    e.orga.faits = e.orga.faits || {}; e.orga.plan = e.orga.plan || []; return e;
  }
  function lireLS() { try { const t = localStorage.getItem(LS); return t ? normaliser(JSON.parse(t)) : null; } catch (e) { return null; } }
  let MEM = lireLS() || vide();
  let db = null;
  const ouvrir = () => db || (db = new Promise((ok, ko) => {
    if (!window.indexedDB) return ko(new Error("IndexedDB absent"));
    const q = indexedDB.open(IDB, 1); q.onupgradeneeded = () => q.result.createObjectStore("etat"); q.onsuccess = () => ok(q.result); q.onerror = () => ko(q.error);
  }));
  const idbLire = () => ouvrir().then(d => new Promise((ok) => { const r = d.transaction("etat").objectStore("etat").get("principal"); r.onsuccess = () => ok(r.result || null); r.onerror = () => ok(null); })).catch(() => null);
  let tIdb = null;
  const idbEcrire = (e) => { clearTimeout(tIdb); tIdb = setTimeout(() => ouvrir().then(d => d.transaction("etat", "readwrite").objectStore("etat").put(e, "principal")).catch(() => {}), 300); };
  function ecrire(e, propager) {
    e.maj = maintenant(); MEM = e;
    try { localStorage.setItem(LS, JSON.stringify(e)); } catch (x) { /* plein ou bloqué : IndexedDB garde la copie */ }
    idbEcrire(e);
    if (propager !== false) window.dispatchEvent(new CustomEvent("vialprog:change", { detail: e }));
  }
  /* Chaque mutation relit le miroir (sûr entre onglets), applique le changement, puis réécrit. */
  function muter(fn) { const e = lireLS() || MEM; fn(e); e.rev = (e.rev || 0) + 1; ecrire(e); return e; }
  const pret = idbLire().then(r => {
    r = r && normaliser(r);
    if (r && r.rev > (MEM.rev || 0)) { ecrire(r); }            // le miroir a été effacé (Safari) : IndexedDB le restaure
    else if (MEM.rev) idbEcrire(MEM);
    window.dispatchEvent(new CustomEvent("vialprog:pret", { detail: MEM })); return MEM;
  });
  window.addEventListener("storage", (ev) => { if (ev.key === LS) { const e = lireLS(); if (e) { MEM = e; window.dispatchEvent(new CustomEvent("vialprog:change", { detail: e })); } } });

  const ssp0 = (e, c) => e.ssp[c] || (e.ssp[c] = { s: 0, c: {}, j: {}, h: {}, cas: null, d: "" });
  function elaguer(o, max, champ) { const k = Object.keys(o); if (k.length <= max) return; k.sort((a, b) => (o[a][champ] || "") < (o[b][champ] || "") ? -1 : 1).slice(0, k.length - max).forEach(x => delete o[x]); }

  /* ---------- API d'enregistrement ---------- */
  function lu(plateforme, id, ssp, secondes, titre) {
    secondes = Math.round(+secondes || 0); if (secondes <= 0) return;
    const c = code(ssp), d = jour(), t = new Date();
    muter(e => {
      const J = e.jours[d] || (e.jours[d] = { s: 0, p: {} }); J.s += secondes; J.p[plateforme] = (J.p[plateforme] || 0) + secondes;
      const P = e.pages[id] || (e.pages[id] = { p: plateforme, s: 0, d: "" }); P.s += secondes; P.d = d; if (titre) P.t = String(titre).slice(0, 120); if (c) P.ssp = c;
      elaguer(e.pages, 600, "d");
      if (c) {
        const S = ssp0(e, c); S.s += secondes; S.d = d;
        const m = String(id).match(/#?([GSFO][\d.]+)\/(Phase_A|DX\.\d+)/);
        if (plateforme === "ssp" && m) {
          const F = S.c[m[2]] || (S.c[m[2]] = { s: 0, vu: {}, n: 0, d: "" }); F.s += secondes; F.d = d;
          S.j[d] = (S.j[d] || 0) + secondes; if (S.h[d] == null) S.h[d] = Math.max(0, minuteZ(t) - Math.round(secondes / 60));
        }
      }
    });
  }
  function section(ssp, fichier, sec, total) {
    const c = code(ssp); if (!c || !fichier) return;
    muter(e => { const S = ssp0(e, c), F = S.c[fichier] || (S.c[fichier] = { s: 0, vu: {}, n: 0, d: "" }); F.vu[sec] = 1; if (total) F.n = total; F.d = jour(); S.d = F.d; });
  }
  function score(source, id, ssp, juste) {
    const c = code(ssp) || "_", d = jour(), k = source + ":" + id;
    muter(e => {
      const Q = (e.qcm[c] || (e.qcm[c] = {})), X = Q[source] || (Q[source] = { n: 0, ok: 0, d: "" }); X.n++; if (juste) X.ok++; X.d = d;
      const I = e.items[k] || (e.items[k] = { n: 0, ok: 0, ssp: c }); I.n++; if (juste) I.ok++; I.j = juste ? 1 : 0; I.d = d;
      elaguer(e.items, 8000, "d");
      if (c !== "_") ssp0(e, c).d = d;
    });
  }
  function cascade(ssp, dx, reponses) {
    const c = code(ssp); if (!c) return;
    muter(e => { const S = ssp0(e, c), K = S.cas || (S.cas = { n: 0, dx: {}, d: "" }); K.n++; K.d = jour(); S.d = K.d; if (dx) K.dx[String(dx).slice(0, 80)] = (K.dx[String(dx).slice(0, 80)] || 0) + 1; K.r = reponses || 0; });
  }
  function planifier(liste) { muter(e => { const ids = new Set(e.orga.plan.map(x => x.id)); liste.forEach(x => { if (!ids.has(x.id)) e.orga.plan.push(x); }); }); }

  /* ---------- export / import (fusion sans perte : maxima et unions) ---------- */
  function exporter() {
    const e = lireLS() || MEM, blob = new Blob([JSON.stringify({ format: "vialprog-export", version: 1, exporte: maintenant(), etat: e }, null, 1)], { type: "application/json" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "ma-progression-" + jour() + ".json"; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }
  function importer(obj) {
    const src = normaliser(obj && obj.etat ? obj.etat : obj);
    if (!src.rev && !Object.keys(src.jours).length) throw new Error("Ce fichier ne contient pas de progression.");
    const mx = (a, b) => Math.max(a || 0, b || 0), dmax = (a, b) => ((a || "") > (b || "") ? a : b) || "";
    return muter(e => {
      for (const [d, J] of Object.entries(src.jours)) { const X = e.jours[d] || (e.jours[d] = { s: 0, p: {} }); X.s = mx(X.s, J.s); for (const p in J.p) X.p[p] = mx(X.p[p], J.p[p]); }
      for (const [k, P] of Object.entries(src.pages)) { const X = e.pages[k] || (e.pages[k] = { ...P, s: 0 }); X.s = mx(X.s, P.s); X.d = dmax(X.d, P.d); }
      for (const [c, S] of Object.entries(src.ssp)) {
        const X = ssp0(e, c); X.s = mx(X.s, S.s); X.d = dmax(X.d, S.d);
        for (const [f, F] of Object.entries(S.c || {})) { const Y = X.c[f] || (X.c[f] = { s: 0, vu: {}, n: 0, d: "" }); Y.s = mx(Y.s, F.s); Y.n = mx(Y.n, F.n); Y.d = dmax(Y.d, F.d); Object.assign(Y.vu, F.vu); }
        for (const d in S.j || {}) X.j[d] = mx(X.j[d], S.j[d]); for (const d in S.h || {}) if (X.h[d] == null) X.h[d] = S.h[d];
        if (S.cas) { const K = X.cas || (X.cas = { n: 0, dx: {}, d: "" }); K.n = mx(K.n, S.cas.n); K.d = dmax(K.d, S.cas.d); for (const x in S.cas.dx) K.dx[x] = mx(K.dx[x], S.cas.dx[x]); }
      }
      for (const [c, Q] of Object.entries(src.qcm)) { const X = e.qcm[c] || (e.qcm[c] = {}); for (const s in Q) { const Y = X[s] || (X[s] = { n: 0, ok: 0, d: "" }); if ((Q[s].n || 0) > Y.n) { Y.n = Q[s].n; Y.ok = Q[s].ok; } Y.d = dmax(Y.d, Q[s].d); } }
      for (const [k, I] of Object.entries(src.items)) { const X = e.items[k]; if (!X || (I.n || 0) > X.n) e.items[k] = I; }
      Object.assign(e.orga.faits, src.orga.faits); const ids = new Set(e.orga.plan.map(x => x.id)); src.orga.plan.forEach(x => ids.has(x.id) || e.orga.plan.push(x));
    });
  }

  /* ---------- index léger des 248 SSP (construire_index_progression.py) ---------- */
  let IDX = null;
  const index = () => IDX || (IDX = fetch(BASE + "progression-index.json").then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(j => j.ssp).catch(() => ({})));
  const lienCours = (c, f) => ORIG + "cours-ssp/lecteur.html#" + c + (f ? "/" + f : "");
  const lienQcm = (p, c) => ORIG + "reseau/qcm.html#" + p + "&ssp=" + c;
  const PROGRES = BASE + "progres.html";

  /* ---------- mesures dérivées (partagées par le tableau de bord, le lanceur, le lecteur et l'organigramme) ---------- */
  function lireOrga() { try { const v = JSON.parse(localStorage.getItem("orga-ef") || "null"); return v && typeof v === "object" ? v : null; } catch (e) { return null; } }
  function fichierPct(F, total) { const n = F ? Object.keys(F.vu || {}).length : 0, t = (F && F.n) || total || 0; return t ? Math.min(1, n / t) : 0; }
  /* Règle de couverture : un SSP est « couvert » si la vue d'ensemble (Phase A) a ≥ 50 % de ses parties vues,
     ou si le cours audité a été lu ≥ 15 min au total, ou si l'organigramme porte une séance « Cours CK » accomplie. */
  function statutSSP(c, e, I, orgaCK) {
    const S = e.ssp[c], ix = I[c] || { d: [] };
    const coursSec = S ? Object.values(S.c).reduce((a, F) => a + (F.s || 0), 0) : 0;
    const pA = S && S.c.Phase_A ? fichierPct(S.c.Phase_A, (ix.d.find(x => x[0] === "Phase_A") || [])[2]) : 0;
    const Q = e.qcm[c] || {}; let n = 0, ok = 0; for (const s in Q) { n += Q[s].n; ok += Q[s].ok; }
    const lus = ix.d.filter(([f, , t]) => S && fichierPct(S.c[f], t) >= 0.8).length;
    const couvert = pA >= 0.5 || coursSec >= 900 || !!(orgaCK && orgaCK.has(c));
    const entame = couvert || !!S || n > 0;
    return { c, couvert, entame, coursSec, pA, n, ok, taux: n ? ok / n : null, lus, fichiers: ix.d.length, sec: S ? S.s : 0, d: S ? S.d : "", cas: S && S.cas };
  }
  function orgaCK(orga) { const s = new Set(); if (orga && orga.seances) Object.values(orga.seances).forEach(x => { if (x && x.done && x.act === "Cours CK") s.add(x.ssp); }); return s; }
  const ecartJours = (d) => d ? Math.round((new Date(jour() + "T12:00:00") - new Date(d + "T12:00:00")) / 864e5) : 9999;

  /* ---------- CONSEILS PERSONNALISÉS (0 token, règles explicites) ----------
     R1  taux < 60 % sur ≥ 5 réponses → relire les 2 DD les moins lus du cours audité, puis refaire 10 QCM du producteur le mieux fourni, puis la cascade.
     R2  taux 60–79 % sur ≥ 5 réponses → parcourir la cascade jusqu'à un diagnostic, puis 5 QCM.
     R3  fichier de cours entamé (< 80 % des parties vues) et laissé depuis ≥ 1 jour → le terminer.
     R4  cours lu ≥ 10 min sans aucun QCM → se tester par 10 QCM.
     R5  révision espacée : dernier contact 7, 14 ou 30 jours (± 1) avant aujourd'hui → réviser.
     R6  famille G/S/F/O la moins couverte → ouvrir le premier SSP non entamé qui possède un cours audité.
     R7  moyenne de lecture sur 7 jours < objectif quotidien de l'organigramme (120 min par défaut) → ajuster le rythme. */
  function conseils(I, e, orga) {
    e = e || lireLS() || MEM; I = I || {}; const ck = orgaCK(orga), out = [];
    const codes = Object.keys(I).length ? Object.keys(I) : Object.keys(e.ssp);
    const st = codes.map(c => statutSSP(c, e, I, ck)), nom = c => (I[c] && I[c].n) || c;
    const pct = x => Math.round(x * 100) + " %";
    const ddMoinsLus = (c, k) => { const S = e.ssp[c] || { c: {} }; return ((I[c] && I[c].d) || []).filter(x => x[0] !== "Phase_A").map(x => [x, fichierPct(S.c[x[0]], x[2]), (S.c[x[0]] || {}).s || 0]).sort((a, b) => a[1] - b[1] || a[2] - b[2]).slice(0, k).map(x => x[0]); };
    const meilleurProd = (c, sauf) => { const q = (I[c] && I[c].q) || {}; const L = Object.entries(q).sort((a, b) => b[1] - a[1]); return (L.find(([p]) => p !== sauf) || L[0] || ["gemini", 0]); };
    const pire = (c) => { const Q = e.qcm[c] || {}; let w = null; for (const s in Q) if (["anthropic", "gemini", "xai"].includes(s) && Q[s].n >= 3 && (!w || Q[s].ok / Q[s].n < Q[w].ok / Q[w].n)) w = s; return w; };
    const cascadeL = (c) => I[c] && I[c].c ? [{ t: "🧭 Cascade " + c, u: I[c].c }] : [];
    for (const s of st) {
      if (s.taux == null || s.n < 5) continue;
      if (s.taux < 0.6) {
        const dd = ddMoinsLus(s.c, 2), w = pire(s.c), [p, nq] = meilleurProd(s.c); const prod = w && ((I[s.c] || {}).q || {})[w] ? w : p;
        out.push({ r: "R1", prio: 200 - s.taux * 100, ssp: s.c, titre: `${s.c} · ${nom(s.c)} : score ${pct(s.taux)}`,
          texte: `Votre taux de réussite atteint ${pct(s.taux)} sur ${s.n} réponses ; sous 60 %, la règle vous fait relire ${dd.length ? dd.map(x => x[0].replace("DX.", "DD ")).join(" et ") + ", que vous avez le moins lus," : "la vue d'ensemble"} puis refaire 10 QCM ${SOURCES[prod] || prod} filtrés sur ${s.c}${nq ? ` (${(I[s.c].q || {})[prod] || nq} disponibles)` : ""}.`,
          liens: [...(dd.length ? dd.map(x => ({ t: "📘 " + x[0].replace("DX.", "DD ") + " · " + x[1], u: lienCours(s.c, x[0]) })) : [{ t: "📘 Vue d'ensemble", u: lienCours(s.c, "Phase_A") }]), { t: "📝 10 QCM " + (SOURCES[prod] || prod), u: lienQcm(prod, s.c) }, ...cascadeL(s.c)] });
      } else if (s.taux < 0.8) {
        const [p] = meilleurProd(s.c);
        out.push({ r: "R2", prio: 60 - s.taux * 10, ssp: s.c, titre: `${s.c} · ${nom(s.c)} : score ${pct(s.taux)} à consolider`,
          texte: `Votre taux atteint ${pct(s.taux)} sur ${s.n} réponses ; entre 60 et 79 %, la règle vous fait parcourir la cascade jusqu'à un diagnostic, puis répondre à 5 QCM ${SOURCES[p] || p}.`,
          liens: [...cascadeL(s.c), { t: "📝 5 QCM " + (SOURCES[p] || p), u: lienQcm(p, s.c) }] });
      }
    }
    for (const [c, S] of Object.entries(e.ssp)) for (const [f, F] of Object.entries(S.c || {})) {
      const t = ((I[c] && I[c].d) || []).find(x => x[0] === f), p = fichierPct(F, t && t[2]);
      if (p > 0 && p < 0.8 && ecartJours(F.d) >= 1) out.push({ r: "R3", prio: 80 + p * 10, ssp: c, titre: `${c} · ${f === "Phase_A" ? "vue d'ensemble" : f.replace("DX.", "DD ")} à terminer`,
        texte: `Vous avez vu ${pct(p)} des parties de ce fichier ${t ? "(« " + t[1] + " »)" : ""}, puis vous l'avez laissé il y a ${ecartJours(F.d)} jour(s) ; la règle vous fait le terminer tant que le début reste frais.`,
        liens: [{ t: "📘 Reprendre " + (f === "Phase_A" ? "la vue d'ensemble" : f.replace("DX.", "DD ")), u: lienCours(c, f) }] });
    }
    for (const s of st) if (s.coursSec >= 600 && !s.n) { const [p, nq] = meilleurProd(s.c); if (nq) out.push({ r: "R4", prio: 70, ssp: s.c, titre: `${s.c} · ${nom(s.c)} : lu sans QCM`,
      texte: `Vous avez lu ce cours pendant ${Math.round(s.coursSec / 60)} min sans vous tester ; la règle vous fait répondre à 10 QCM ${SOURCES[p] || p}, car le rappel actif fixe mieux que la relecture.`,
      liens: [{ t: "📝 10 QCM " + (SOURCES[p] || p), u: lienQcm(p, s.c) }, ...cascadeL(s.c)] }); }
    for (const s of st) { const g = ecartJours(s.d); if (s.entame && [7, 14, 30].some(x => Math.abs(g - x) <= 1)) out.push({ r: "R5", prio: 40, ssp: s.c, titre: `${s.c} · ${nom(s.c)} : révision espacée (J+${g})`,
      texte: `Votre dernier contact avec ce SSP date de ${g} jours ; la règle des révisions espacées (J+7, J+14, J+30) vous le fait revoir aujourd'hui, par la cascade puis quelques QCM.`,
      liens: [...cascadeL(s.c), { t: "📘 Vue d'ensemble", u: lienCours(s.c, "Phase_A") }, { t: "📝 QCM", u: lienQcm(meilleurProd(s.c)[0], s.c) }] }); }
    const fam = {}; for (const s of st) { const f = s.c[0], F = fam[f] || (fam[f] = { t: 0, c: 0 }); F.t++; if (s.couvert) F.c++; }
    const fF = Object.entries(fam).sort((a, b) => a[1].c / a[1].t - b[1].c / b[1].t)[0];
    if (fF) { const cand = st.find(s => s.c[0] === fF[0] && !s.entame && I[s.c] && I[s.c].d.length); if (cand) out.push({ r: "R6", prio: 30, ssp: cand.c, titre: `Famille ${fF[0]} la moins couverte (${fF[1].c}/${fF[1].t})`,
      texte: `La famille ${fF[0]} reste la moins couverte ; la règle vous fait ouvrir ${cand.c} · ${nom(cand.c)}, premier SSP non entamé de cette famille qui possède un cours audité.`,
      liens: [{ t: "📘 " + cand.c + " · vue d'ensemble", u: lienCours(cand.c, "Phase_A") }, ...cascadeL(cand.c)] }); }
    const obj = (orga && orga.params && +orga.params.obj) || 120; let m7 = 0; for (let i = 0; i < 7; i++) { const d = jour(new Date(Date.now() - i * 864e5)); m7 += ((e.jours[d] || {}).s || 0) / 60; } m7 /= 7;
    if (m7 < obj) out.push({ r: "R7", prio: 20, ssp: "", titre: `Rythme : ${Math.round(m7)} min par jour sur 7 jours`,
      texte: `Votre moyenne de lecture enregistrée atteint ${Math.round(m7)} min par jour, alors que l'objectif de l'organigramme vaut ${obj} min ; la règle vous propose d'ajouter le plan de 14 jours au calendrier.`,
      liens: [{ t: "📈 Ma progression", u: PROGRES }, { t: "🗓️ Organigramme", u: ORIG }] });
    const vus = new Set(); return out.sort((a, b) => b.prio - a.prio).filter(x => { const k = x.r + x.ssp + x.titre; if (vus.has(k)) return false; vus.add(k); return true; });
  }

  /* ---------- plan de lecture sur 14 jours (2 séances par jour : une nouveauté, une consolidation) ---------- */
  function plan14(I, e, orga) {
    e = e || lireLS() || MEM; const ck = orgaCK(orga), st = Object.keys(I).map(c => statutSSP(c, e, I, ck));
    const faibles = st.filter(s => s.taux != null && s.n >= 5 && s.taux < 0.8).sort((a, b) => a.taux - b.taux).map(s => s.c);
    const espaces = st.filter(s => s.entame && !faibles.includes(s.c)).sort((a, b) => (a.d || "") < (b.d || "") ? -1 : 1).map(s => s.c);
    const fam = {}; st.forEach(s => { const F = fam[s.c[0]] || (fam[s.c[0]] = { t: 0, c: 0 }); F.t++; if (s.couvert) F.c++; });
    const nouveaux = st.filter(s => !s.couvert && I[s.c].d.length).sort((a, b) => (fam[a.c[0]].c / fam[a.c[0]].t) - (fam[b.c[0]].c / fam[b.c[0]].t) || (I[a.c].num < I[b.c].num ? -1 : 1)).map(s => s.c);
    const conso = [...faibles, ...espaces], P = [];
    for (let i = 0; i < 14; i++) {
      const d = jour(new Date(Date.now() + i * 864e5)), n = nouveaux[i], r = conso[i % Math.max(1, conso.length)];
      if (n) P.push({ id: "vp-plan-" + d + "-" + n.replace(/\W/g, "_"), date: d, ssp: n, dur: 45, act: "Cours CK", pourquoi: "SSP non couvert, famille " + n[0] + " prioritaire" });
      if (r && conso.length) P.push({ id: "vp-plan-" + d + "-r-" + r.replace(/\W/g, "_"), date: d, ssp: r, dur: 30, act: "Révision", pourquoi: faibles.includes(r) ? "score QCM < 80 %" : "révision espacée" });
    }
    return P;
  }

  /* ---------- synchronisation avec l'organigramme (app_v2) ----------
     Exécutée de façon synchrone AVANT le script de l'organigramme (progression.js est chargé en tête de app_v2) :
     - une lecture du cours audité d'un SSP ≥ 5 min dans la journée crée la séance « Cours CK » accomplie de ce jour
       (identifiant stable vp-<SSP>-<date>, durée = temps réel arrondi à 5 min) : la couverture « SSP couverts » suit ;
     - les séances du plan de 14 jours s'ajoutent, non accomplies ;
     - une séance supprimée par Vial n'est jamais recréée (registre orga.faits) ;
     - rien n'est écrit si « orga-ef » n'existe pas encore (la copie de secours de l'organigramme reste prioritaire). */
  function syncOrganigramme() {
    let raw; try { raw = localStorage.getItem("orga-ef"); } catch (x) { return 0; }
    if (!raw) return 0; let S; try { S = JSON.parse(raw); } catch (x) { return 0; }
    if (!S || typeof S !== "object") return 0; S.seances = S.seances && typeof S.seances === "object" ? S.seances : {};
    const e = lireLS() || MEM; let n = 0; const faits = e.orga.faits, now = new Date().toISOString();
    const fin = (d) => Object.values(S.seances).filter(x => x && x.date === d).reduce((m, x) => Math.max(m, (x.start || 0) + (x.dur || 0)), 0);
    for (const [c, X] of Object.entries(e.ssp)) for (const [d, sec] of Object.entries(X.j || {})) {
      if (sec < 300) continue; const id = "vp-" + c.replace(/\W/g, "_") + "-" + d, dur = Math.max(5, Math.round(sec / 300) * 5);
      if (S.seances[id]) { if (S.seances[id].dur < dur && faits[id] !== -1) { S.seances[id].dur = dur; S.seances[id].maj = now; faits[id] = dur; n++; } continue; }
      if (faits[id]) continue;
      const st = Math.min(Math.max(360, X.h && X.h[d] != null ? X.h[d] : 1080), 1380 - dur);
      S.seances[id] = { date: d, start: st, dur, ssp: c, act: "Cours CK", done: true, score: 0, qcm: null, note: "Lecture du cours audité enregistrée automatiquement (Ma progression).", maj: now };
      faits[id] = dur; n++;
    }
    for (const p of e.orga.plan) {
      if (faits[p.id] || S.seances[p.id]) continue;
      const st = Math.min(Math.max(480, fin(p.date)), 1380 - p.dur);
      S.seances[p.id] = { date: p.date, start: st, dur: p.dur, ssp: p.ssp, act: p.act, done: false, score: 0, qcm: null, note: "Plan de 14 jours (Ma progression) : " + (p.pourquoi || ""), maj: now };
      faits[p.id] = p.dur; n++;
    }
    if (!n) return 0;
    try { localStorage.setItem("orga-ef", JSON.stringify(S)); } catch (x) { return 0; }
    e.orga.sync = maintenant(); e.rev++; ecrire(e, false); return n;
  }

  /* ---------- détection de la page ---------- */
  const U = location.href;
  function plateforme(u) {
    if (/\/reseau\/progres\.html/.test(u)) return "progres";
    if (/\/reseau\/(index\.html)?(#|\?|$)/.test(u)) return "lanceur";
    if (/\/reseau\/qcm\.html|\/banque-qcm\//.test(u)) return "qcm";
    if (/\/cours-ssp\/|\/reseau\/cours\/|\/cascades\/|Cascade-SSP-Trees|\/clinical-skills\//.test(u)) return "ssp";
    if (/organigramme-examen-federal\/(index\.html|app_v2\.html)?(#|\?|$)/.test(u)) return "organigramme";
    if (/\/jeux\/plans\/pentade|\/moteur\/anatomie|\/jeux\/moteur\//.test(u)) return "pentade";
    if (/pharmaco-reseau|\/plans\/pharmacologie/.test(u)) return "pharmacologie";
    if (/\/paraclinique\/|biologie-site/.test(u)) return "paraclinique";
    if (/transversal-site/.test(u)) return "transversal";
    if (/\/arene45\//.test(u)) return "jeu45";
    return "autre";
  }
  const PL = plateforme(U), LECTEUR = /\/cours-ssp\/lecteur\.html|\/reseau\/cours\/lecteur\.html/.test(U), CASCADE = /\/cascades\/|Cascade-SSP-Trees/.test(U);
  const NON_LECTURE = new Set(["progres", "lanceur", "organigramme"]);
  if (PL === "organigramme") { try { const n = syncOrganigramme(); if (n) console.info("[VialProg] " + n + " séance(s) ajoutée(s) à l'organigramme."); } catch (x) {} }

  /* ---------- clé et SSP de la page courante ---------- */
  function cle() {
    const h = decodeURIComponent(location.hash.slice(1));
    if (LECTEUR) { const [c, f] = h.split("/"); return { id: "cours#" + (code(c) || c) + "/" + (f || "Phase_A"), ssp: code(c) }; }
    if (CASCADE) { const m = location.pathname.match(/_SSP_([GSFO][\d.]+)\//); return { id: location.pathname.replace(/^.*\/cascades\//, "cascades/"), ssp: m && code(m[1]) }; }
    if (PL === "qcm") { const m = h.match(/ssp=([^&]+)/); return { id: location.pathname.replace(/^.*organigramme-examen-federal\//, ""), ssp: m && code(m[1]) }; }
    return { id: location.pathname.replace(/^\/[^/]+\//, "") + (location.search || ""), ssp: null };
  }

  /* ---------- temps de lecture réel : onglet visible + activité dans les 5 dernières minutes ---------- */
  let K = cle(), acc = 0, actif = Date.now();
  const bouge = () => { actif = Date.now(); };
  ["pointermove", "keydown", "wheel", "scroll", "touchstart", "click"].forEach(t => addEventListener(t, bouge, { passive: true, capture: true }));
  function vider() { if (acc >= 1 && !NON_LECTURE.has(PL)) lu(PL, K.id, K.ssp, acc, document.title); acc = 0; }
  setInterval(() => { if (document.visibilityState === "visible" && Date.now() - actif < 300000) { acc++; if (acc >= 15) vider(); } }, 1000);
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") vider(); });
  addEventListener("pagehide", vider);
  addEventListener("hashchange", () => { vider(); K = cle(); });

  /* ---------- lecteur de cours : parties vues (IntersectionObserver, ≥ 3 s dans la bande de lecture) ---------- */
  function brancherLecteur() {
    const art = document.getElementById("art"); if (!art) return;
    const minuteurs = new Map();
    const io = new IntersectionObserver(E => E.forEach(en => {
      const s = en.target;
      if (en.isIntersecting) { if (!minuteurs.has(s)) minuteurs.set(s, setTimeout(() => { const k = cle(), f = k.id.split("/")[1]; section(k.ssp, f, s.id, art.querySelectorAll("section[id]").length); }, 3000)); }
      else { clearTimeout(minuteurs.get(s)); minuteurs.delete(s); }
    }), { rootMargin: "-30% 0px -45% 0px" });
    new MutationObserver(() => { io.disconnect(); minuteurs.forEach(clearTimeout); minuteurs.clear(); art.querySelectorAll("section[id]").forEach(x => io.observe(x)); }).observe(art, { childList: true });
    art.querySelectorAll("section[id]").forEach(x => io.observe(x));
    // vignettes QCM du cours : la première réponse compte (le lecteur colore la bonne en .ok, la fausse en .ko)
    art.addEventListener("click", ev => {
      const o = ev.target.closest(".qcm .opt"); if (!o) return; const z = o.closest(".qcm"); if (z.dataset.vp) return; z.dataset.vp = 1;
      setTimeout(() => { const k = cle(); score("cours", k.id.replace("cours#", "") + "/v" + z.dataset.q, k.ssp, o.classList.contains("ok")); }, 0);
    });
  }

  /* ---------- cascades : parcours mené jusqu'à une conclusion (sans modifier les pages de cascade) ---------- */
  function brancherCascade() {
    // Vue A (dialogue) : .issue « Conclusion de l'algorithme » ; vue D (carte jouée) : #dEtat « Conclusion : <diagnostic>. »
    let reponses = 0, dernier = "";
    const lire = () => {
      const d = document.getElementById("dEtat"), m = d && (d.textContent || "").match(/^Conclusion\s*:\s*(.+?)\.\s/);
      if (m) return m[1].trim();
      const x = [...document.querySelectorAll(".issue")].reverse().find(n => n.offsetParent && /Conclusion/i.test(n.textContent)), h = x && x.querySelector("h3");
      return h ? h.textContent.trim() : "";
    };
    document.addEventListener("click", ev => {
      if (!ev.isTrusted) return;
      if (ev.target.closest("#bJouer,.reprendre")) { reponses = 0; dernier = ""; return; }
      if (!ev.target.closest(".jb button,.btn.oui,.btn.non,.boutons .btn:not([data-ce])")) return;
      reponses++;
      setTimeout(() => { const dx = lire(); if (dx && dx !== dernier) { dernier = dx; cascade(cle().ssp, dx, reponses); } }, 120);
    }, true);
  }

  /* ---------- organigramme : bloc « Conseils du jour » sous les indicateurs ---------- */
  function encartOrganigramme() {
    const k = document.getElementById("kpis"); if (!k || document.getElementById("vp-conseils")) return;
    const st = document.createElement("style");
    st.textContent = `#vp-conseils{margin-top:12px;background:#fff;border:1px solid #cfe0ee;border-left:6px solid #1f5fa8;border-radius:14px;padding:12px 16px;font-family:"Atkinson Hyperlegible Next","Atkinson Hyperlegible",system-ui,sans-serif}
#vp-conseils h2{margin:0 0 6px;font:800 16px "Atkinson Hyperlegible Next",sans-serif;color:#0b1220;font-style:normal;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
#vp-conseils h2 a{margin-left:auto;font-size:13px;color:#1f5fa8}#vp-conseils ol{margin:0;padding-left:20px}#vp-conseils li{margin:6px 0;font-size:14px;color:#1d2733}
#vp-conseils li b{color:#0b1220}#vp-conseils .l{display:flex;gap:8px;flex-wrap:wrap;margin-top:3px}#vp-conseils .l a{font-size:12.5px;font-weight:700;color:#1f4f86;background:#eaf2fb;border-radius:99px;padding:2px 10px;text-decoration:none}
#vp-conseils .r{font:700 11px "Atkinson Hyperlegible Mono",monospace;color:#fff;background:#1d3a55;border-radius:6px;padding:1px 6px;margin-right:6px}`;
    document.head.appendChild(st);
    const z = document.createElement("section"); z.id = "vp-conseils"; z.setAttribute("aria-label", "Conseils du jour");
    z.innerHTML = `<h2>💡 Conseils du jour<a href="${PROGRES}">Ma progression →</a></h2><p style="margin:0;font-size:13.5px">Le calcul des conseils se fait dans votre navigateur…</p>`;
    k.insertAdjacentElement("afterend", z);
    const peindre = () => index().then(I => {
      const C = conseils(I, lireLS() || MEM, lireOrga()).slice(0, 3), e = lireLS() || MEM;
      const plan = e.orga.sync ? `<p style="margin:6px 0 0;font-size:12.5px;color:#334">Dernière synchronisation des lectures : ${e.orga.sync}.</p>` : "";
      z.innerHTML = `<h2>💡 Conseils du jour<a href="${PROGRES}">Ma progression →</a></h2>` + (C.length ? `<ol>${C.map(c => `<li><span class="r" title="Règle ${c.r} : voir Ma progression">${c.r}</span><b>${esc(c.titre)}</b><br>${esc(c.texte)}<div class="l">${c.liens.map(l => `<a href="${l.u}">${esc(l.t)}</a>`).join("")}</div></li>`).join("")}</ol>` : `<p style="margin:0;font-size:14px">Aucun conseil ne s'impose encore : lisez un cours audité ou répondez à quelques QCM, et les règles se déclencheront.</p>`) + plan;
    });
    peindre(); addEventListener("vialprog:change", () => { clearTimeout(z._t); z._t = setTimeout(peindre, 800); });
  }
  const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  window.VialProg = { lu, score, section, cascade, etat: () => JSON.parse(JSON.stringify(lireLS() || MEM)), exporter, importer, planifier, index, conseils, plan14, statutSSP, orgaCK, lireOrga, fichierPct,
    code, jour, ecartJours, pret, plateforme: PL, PLAT, SOURCES, ORIG, BASE, PROGRES, lienCours, lienQcm, syncOrganigramme, vider };

  const dom = () => { if (LECTEUR) brancherLecteur(); if (CASCADE) brancherCascade(); if (PL === "organigramme") encartOrganigramme(); };
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", dom) : dom();
})();
