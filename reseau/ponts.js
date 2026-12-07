/* ponts.js — ponts entre plateformes : au survol d'un diagnostic ou d'un SSP, une pastille « Aller à » s'ouvre
   (Cours · Cascade · QCM · Pharmaco · Paraclinique · Biologie · Clinical Skills · Transversal).
   Une page s'y branche par une seule ligne, après la barre commune :
   <script src="https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/ponts.js" defer></script>
   Options (attributs du <script>) : data-zone="#sel" limite le repérage à cette zone (ex. la correction d'un QCM).
   Données : ponts.json (même dossier), produit par construire_ponts.py (0 token). Correspondance la plus longue d'abord,
   sans accent ni casse, une seule marque par terme et par bloc. API : window.PONTS (pret, ssp, dx, code, liens).
   Signature : AAI (Anthropic AI) */
(function () {
  if (window.__pontsVial) return; window.__pontsVial = true;
  const SC = document.currentScript, ICI = (SC && SC.src) || "", BASE = ICI.slice(0, ICI.lastIndexOf("/") + 1);
  const ZONE = (SC && SC.dataset.zone) || "body";
  const GROUPES = [["cours", "Cours", "📘"], ["cascade", "Cascade", "🧭"], ["qcm", "QCM", "📝"], ["pharmaco", "Pharmaco", "💊"],
    ["paraclinique", "Paraclinique", "🔬"], ["biologie", "Biologie", "🧪"], ["cs", "Clinical Skills", "🩺"], ["transversal", "Transversal", "⚖️"]];
  const EXCLUS = "script,style,noscript,textarea,input,select,option,button,a,code,svg,canvas,math,#barre-vial,.pv-pop,.pv-t,[data-ponts-non],[contenteditable]";
  const BLOC = "p,li,td,th,dd,dt,h1,h2,h3,h4,h5,h6,pre,summary,figcaption,blockquote,section,article,div";
  const css = `.pv-t{text-decoration:underline dotted #1f5fa8 1.5px;text-underline-offset:3px;cursor:help;border-radius:3px}
.pv-t[data-pv^="s:"]{text-decoration-color:#8fa7bf}
.pv-t:hover,.pv-t:focus,.pv-t.pv-on{background:#e6f1fb;outline:none}
.pv-pop{position:absolute;z-index:10050;max-width:min(420px,94vw);background:#fff;color:#1d2733;border:1px solid #b9d4ec;border-radius:12px;box-shadow:0 10px 28px rgba(29,58,85,.18);padding:10px 12px 11px;font:13.5px/1.45 "Atkinson Hyperlegible Next","Atkinson Hyperlegible",system-ui,sans-serif;text-align:left;font-weight:400;letter-spacing:0;text-transform:none;white-space:normal}
.pv-pop .pv-tete{font-weight:700;font-size:14px;color:#163e6b;margin:0 0 2px}.pv-pop .pv-sous{color:#5b6b7c;font-size:12px;margin:0 0 7px}
.pv-pop .pv-aller{font-size:11.5px;font-weight:700;color:#5b6b7c;text-transform:uppercase;letter-spacing:.04em;margin:0 0 5px}
.pv-pop .pv-g{display:flex;gap:8px;align-items:flex-start;padding:5px 0;border-top:1px solid #eef3f8}
.pv-pop .pv-g:first-of-type{border-top:0}.pv-pop .pv-ic{width:22px;flex:none;font-size:16px;line-height:22px;text-align:center}
.pv-pop .pv-l{display:flex;flex-wrap:wrap;gap:5px}.pv-pop .pv-n{font-weight:700;color:#1d3a55;min-width:92px;line-height:22px}
.pv-pop a{display:inline-block;padding:2px 9px;border:1px solid #d6e3ee;border-radius:999px;background:#f4faff;color:#14507a;text-decoration:none;font-size:12.5px;line-height:17px}
.pv-pop a:hover,.pv-pop a:focus{background:#1f5fa8;border-color:#1f5fa8;color:#fff;outline:none}
@media (max-width:520px){.pv-pop .pv-g{flex-wrap:wrap}.pv-pop .pv-n{min-width:0}}
@media print{.pv-pop{display:none}.pv-t{text-decoration:none}}`;

  const sansAccent = c => c.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const estMot = c => /[0-9a-zœæß]/.test(c);
  // Normalise caractère par caractère (même longueur que le texte) : les positions trouvées restent valables.
  const normTexte = t => { let o = ""; for (const ch of t) { const n = sansAccent(ch === "’" ? "'" : ch); const c = n[0] || " "; o += estMot(c) ? c : " "; if (ch.length === 2) o += " "; } return o; };
  const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const code = s => { s = String(s || "").replace(/SSP/i, "").trim().toUpperCase(); let m;
    if ((m = s.match(/^([GSFO])(\d)\.(\d{1,2})$/))) return `${m[1]}${m[2]}.${+m[3]}`;
    if ((m = s.match(/^([SFO])(\d)(\d{2})$/))) return `${m[1]}${m[2]}.${+m[3]}`;
    if ((m = s.match(/^G(\d{1,2})$/))) return `G${+m[1]}`; return null; };

  let D = null, TRIE = null;
  function trie(alias) { const r = {}; for (const [a, k] of Object.entries(alias)) { let n = r; for (const c of a) n = n[c] || (n[c] = {}); n.$ = k; } return r; }
  function chercher(nt) {
    const out = []; let i = 0;
    while (i < nt.length) {
      if (nt[i] === " " || (i > 0 && nt[i - 1] !== " ")) { i++; continue; }
      let n = TRIE, j = i, fin = -1, cle = null;
      while (j <= nt.length) {
        if (n.$ && (j === nt.length || nt[j] === " ")) { fin = j; cle = n.$; }
        if (j === nt.length) break;
        let c = nt[j];
        if (c === " " && nt[j - 1] === " ") { j++; continue; }
        n = n[c]; if (!n) break; j++;
      }
      if (cle) { out.push([i, fin, cle]); i = fin; } else i++;
    }
    return out;
  }
  // Codes SSP écrits en clair (G1, S2.5, F1.12, O7.26)
  const RE_CODE = /\b([GSFO]\d{1,2}(?:\.\d{1,2})?)\b/g;

  function marquer(racine) {
    if (!D) return;
    const w = document.createTreeWalker(racine, NodeFilter.SHOW_TEXT, { acceptNode: t => {
      if (!t.nodeValue || t.nodeValue.trim().length < 2) return NodeFilter.FILTER_REJECT;
      const p = t.parentElement; if (!p || p.closest(EXCLUS)) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT; } });
    const L = []; while (w.nextNode()) L.push(w.currentNode);
    for (const t of L) {
      const txt = t.nodeValue, nt = normTexte(txt), M = chercher(nt);
      let m; RE_CODE.lastIndex = 0;
      while ((m = RE_CODE.exec(txt))) { const c = code(m[1]); if (c && D.ssp[c] && !M.some(x => m.index < x[1] && m.index + m[0].length > x[0])) M.push([m.index, m.index + m[0].length, "s:" + c]); }
      if (!M.length) continue;
      M.sort((a, b) => a[0] - b[0]);
      const bloc = t.parentElement.closest(BLOC) || t.parentElement, deja = bloc.__pv || (bloc.__pv = new Set());
      const frag = document.createDocumentFragment(); let k = 0, pose = 0;
      for (const [a, b, cle] of M) {
        if (deja.has(cle) || !cible(cle)) continue; deja.add(cle);
        frag.append(txt.slice(k, a));
        const s = document.createElement("span"); s.className = "pv-t"; s.tabIndex = 0; s.dataset.pv = cle; s.textContent = txt.slice(a, b);
        s.setAttribute("role", "button"); s.setAttribute("aria-haspopup", "dialog");
        frag.append(s); k = b; pose++;
      }
      if (!pose) continue;
      frag.append(txt.slice(k)); t.replaceWith(frag);
    }
  }
  function cible(cle) { const e = cle[0] === "s" ? D.ssp[cle.slice(2)] : D.dx[cle.slice(2)]; return e && liens(e).length ? e : null; }
  const ici = () => location.href.split("#")[0].split("?")[0].replace(/index\.html$/, "");
  function liens(e) {
    const h = ici(), out = [];
    for (const [g] of GROUPES) for (const l of (e.liens[g] || [])) {
      const sansH = l.u.split("#")[0].split("?")[0].replace(/index\.html$/, "");
      if (sansH === h && (!l.u.includes("#") || l.u.split("#")[1] === location.hash.slice(1)) && !l.u.includes("?")) continue;
      out.push([g, l]);
    }
    return out;
  }

  let POP = null, TERME = null, minut = 0;
  function fermer() { if (POP) POP.remove(); POP = null; if (TERME) TERME.classList.remove("pv-on"); TERME = null; }
  function ouvrir(s) {
    if (TERME === s) return; fermer();
    const cle = s.dataset.pv, e = cible(cle); if (!e) return;
    const L = liens(e), par = {}; L.forEach(([g, l]) => (par[g] = par[g] || []).push(l));
    const ssp = cle[0] === "s", sous = ssp ? `SSP ${esc(e.num)} · ${esc(cle.slice(2))}` :
      [e.cim && e.cim.length ? "CIM " + e.cim.slice(0, 3).join(", ") : "", e.ssp && e.ssp.length ? "SSP " + e.ssp.slice(0, 6).join(" · ") : ""].filter(Boolean).join(" — ");
    POP = document.createElement("div"); POP.className = "pv-pop"; POP.setAttribute("role", "dialog"); POP.setAttribute("aria-label", "Aller à");
    POP.innerHTML = `<div class="pv-tete">${esc(ssp ? e.titre : e.nom)}</div>${sous ? `<div class="pv-sous">${sous}</div>` : ""}<div class="pv-aller">Aller à</div>` +
      GROUPES.filter(([g]) => par[g]).map(([g, nom, ic]) => `<div class="pv-g"><span class="pv-ic" aria-hidden="true">${ic}</span><span class="pv-n">${nom}</span><span class="pv-l">${
        par[g].map(l => `<a href="${esc(l.u)}" title="${esc(l.t)}">${esc(court(g, l.t))}</a>`).join("")}</span></div>`).join("");
    document.body.appendChild(POP); TERME = s; s.classList.add("pv-on");
    const r = s.getBoundingClientRect(), pw = POP.offsetWidth, ph = POP.offsetHeight;
    let x = r.left + window.scrollX, y = r.bottom + window.scrollY + 6;
    x = Math.max(window.scrollX + 8, Math.min(x, window.scrollX + document.documentElement.clientWidth - pw - 8));
    if (r.bottom + ph + 12 > window.innerHeight && r.top > ph + 12) y = r.top + window.scrollY - ph - 6;
    POP.style.left = x + "px"; POP.style.top = y + "px";
    if (!matchMedia("(hover: none)").matches) { POP.addEventListener("mouseenter", () => clearTimeout(minut)); POP.addEventListener("mouseleave", plusTard); }
  }
  const court = (g, t) => g === "cascade" || g === "cours" ? t.replace(/^(Cascade|Cours|Algorithme)\s*/, "").replace(/^Carte des diagnostics\s*/, "Carte ") :
    g === "qcm" ? t.replace(/^QCM\s*/, "") : t.replace(/^(Paraclinique|Atlas CS|Biologie|Transversal|Pharmacologie)\s*·?\s*/, "") || t;
  const plusTard = () => { clearTimeout(minut); minut = setTimeout(fermer, 280); };

  function brancher() {
    // Souris : le survol suffit et le clic garde son rôle d'origine (ex. ouvrir une case de cascade).
    // Tactile : le premier toucher ouvre la pastille, le second laisse passer le clic d'origine.
    const tactile = matchMedia("(hover: none)").matches;
    if (!tactile) {
      document.addEventListener("mouseover", ev => { const s = ev.target.closest && ev.target.closest(".pv-t"); if (s) { clearTimeout(minut); ouvrir(s); } });
      document.addEventListener("mouseout", ev => { const s = ev.target.closest && ev.target.closest(".pv-t"); if (s) plusTard(); });
      document.addEventListener("focusin", ev => { const s = ev.target.closest && ev.target.closest(".pv-t"); if (s) ouvrir(s); });
    }
    document.addEventListener("click", ev => { const s = ev.target.closest && ev.target.closest(".pv-t");
      if (s && tactile && TERME !== s) { ev.preventDefault(); ev.stopPropagation(); ouvrir(s); return; }
      if (POP && !POP.contains(ev.target) && !s) fermer(); }, true);
    document.addEventListener("keydown", ev => { if (ev.key === "Escape") fermer(); if (ev.key === "Enter" && ev.target.classList && ev.target.classList.contains("pv-t")) ouvrir(ev.target); });
    window.addEventListener("scroll", () => { if (POP && TERME && !TERME.isConnected) fermer(); }, { passive: true });
  }

  // Zone : tout le corps, ou seulement les éléments qui répondent à data-zone (même recréés plus tard).
  const dans = n => ZONE === "body" ? [n] : (n.closest && n.closest(ZONE) ? [n] : [...(n.querySelectorAll ? n.querySelectorAll(ZONE) : [])]);
  function veiller() {
    let file = new Set(), t = 0;
    const z = document.body, mo = new MutationObserver(ms => {
      for (const m of ms) for (const n of m.addedNodes) {
        const el = n.nodeType === 1 ? n : n.parentElement;
        if (el && !el.closest(".pv-pop,#barre-vial") && !(el.classList && el.classList.contains("pv-t"))) file.add(el);
      }
      if (file.size) { clearTimeout(t); t = setTimeout(() => { const L = [...file].filter(n => n.isConnected); file = new Set(); mo.disconnect();
        L.forEach(n => dans(n).forEach(marquer)); mo.observe(z, { childList: true, subtree: true }); }, 250); } });
    mo.observe(z, { childList: true, subtree: true });
  }

  let resoudre; const pret = new Promise(r => (resoudre = r));
  window.PONTS = { pret, code, ssp: c => D && D.ssp[code(c) || c], dx: k => D && D.dx[k], liens: e => (e ? liens(e) : []), marquer: n => marquer(n) };

  function marquerDiffere(racines) {
    const queue = [];
    const rIC = window.requestIdleCallback || (fn => setTimeout(() => fn({ timeRemaining: () => 6 }), 16));
    let running = false;
    function pump() {
      if (running) return;
      running = true;
      rIC(deadline => {
        running = false;
        while (queue.length && deadline.timeRemaining() > 1.5) {
          const el = queue.shift();
          if (el && el.isConnected) marquer(el);
        }
        if (queue.length) pump();
      }, { timeout: 250 });
    }
    if (typeof IntersectionObserver !== "undefined") {
      const io = new IntersectionObserver(entries => {
        for (const e of entries) {
          if (e.isIntersecting) { io.unobserve(e.target); queue.push(e.target); }
        }
        if (queue.length) pump();
      }, { rootMargin: "200px 0px" });
      racines.forEach(r => {
        const blocs = r.querySelectorAll("section,article,.c,.card,.qcm,li");
        if (blocs.length > 4) blocs.forEach(b => io.observe(b));
        else { queue.push(r); pump(); }
      });
    } else {
      racines.forEach(r => queue.push(r));
      pump();
    }
  }

  function go() {
    if (!document.querySelector('link[href*="Hyperlegible+Next"]')) { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:wght@400;700&display=swap"; document.head.appendChild(l); }
    const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
    const loadPonts = () => (window.VialOptimo ? window.VialOptimo.fetchJSON(BASE + "ponts.json") : fetch(BASE + "ponts.json").then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }));
    loadPonts().then(j => {
      const rIC = window.requestIdleCallback || (fn => setTimeout(fn, 1));
      rIC(() => {
        D = j; TRIE = trie(j.alias); brancher(); resoudre(D); window.dispatchEvent(new CustomEvent("ponts:pret"));
        marquerDiffere(dans(document.body)); veiller();
      }, { timeout: 300 });
    }).catch(e => console.info("ponts.js : index indisponible (" + e.message + ")"));
  }
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", go) : go();
})();
