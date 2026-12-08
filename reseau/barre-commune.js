/* barre-commune.js — barre de navigation commune à toutes les plateformes de Vial.
   Une page s'y branche par une seule ligne, en tête de <body> :
   <script src="https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/barre-commune.js" defer></script>
   Les onglets viennent de registre.json (même dossier) ; la liste ci-dessous sert de secours hors ligne.
   NB : « Pentade » pointe vers la plateforme live jeux/pentade/ (5 espaces + Corps 3D). */
(function () {
  const SCRIPT = document.currentScript;
  const COMPACTE = !!(SCRIPT && SCRIPT.getAttribute("data-compacte") === "1");
  const ICI = (document.currentScript && document.currentScript.src) || "";
  const BASE = ICI.slice(0, ICI.lastIndexOf("/") + 1);
  const SECOURS = [
    ["pentade", "Sciences fondamentales (Pentade)", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/pentade/", "#7a32a8"],
    ["pharmacologie", "Pharmacologie systémique", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/pharmaco-reseau/", "#c23b22"],
    ["ssp", "Cours SSP · Examen", "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cours-ssp/index.html", "#1357be"],
    ["qcm", "Espace QCMs", "https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/qcm.html", "#0b7285"],
    ["paraclinique", "Paraclinique", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/paraclinique/", "#0c7c59"],
    ["transversal", "Sciences transversales", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/transversal-site/", "#9c5708"],
    ["jeu45", "Jeu 45 Spec", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/arene45/", "#4c3bcf"]
  ].map(([id, onglet, page, couleur]) => ({ id, onglet, page, couleur }));
  // Mémoire de progression unique (progression.js) : chargée partout avec la barre.
  if (!window.VialProg && !document.querySelector('script[src*="reseau/progression.js"]')) { const sp = document.createElement("script"); sp.src = BASE + "progression.js"; sp.defer = true; document.head.appendChild(sp); }
  const css = `#barre-vial{position:sticky;top:0;z-index:9999;background:rgba(255,255,255,.97);backdrop-filter:blur(8px);border-bottom:2px solid #96b0c8;box-shadow:0 3px 12px rgba(12,34,60,.11);font-family:"Atkinson Hyperlegible Next","Atkinson Hyperlegible",system-ui,sans-serif}
#barre-vial .rang{max-width:1380px;margin:0 auto;display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:6px;padding:6px 10px;overflow-x:visible}
#barre-vial a{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;min-height:58px;min-width:0;padding:5px 5px;text-align:center;overflow-wrap:anywhere;border-radius:12px;border:1.5px solid #9cb4ca;border-color:color-mix(in srgb,var(--c,#1357be) 42%,#8ea7bf);border-top:3.5px solid var(--c,#1357be);background:#fff;color:#081829;text-decoration:none;font-size:12.5px;font-weight:700;line-height:1.15;transition:transform .12s,box-shadow .12s,border-color .12s,background .12s}
#barre-vial a .ico{width:30px;height:30px;display:grid;place-items:center;border-radius:10px;font-size:18px;line-height:1;flex:none;background:#edf4fb;background:color-mix(in srgb,var(--c,#1357be) 13%,#f4f8fc);border:1.5px solid #b5c9dc;border-color:color-mix(in srgb,var(--c,#1357be) 34%,#b2c7db)}
#barre-vial a small{display:block;font-size:10.5px;font-weight:700;color:#243b52;opacity:.92;margin-top:1px}
#barre-vial a:hover{transform:translateY(-1px);box-shadow:0 4px 12px rgba(14,38,66,.16);border-color:var(--c,#1357be);background:color-mix(in srgb,var(--c,#1357be) 7%,#fff)}
#barre-vial a.ici{background:var(--c,#1357be);border-color:var(--c,#1357be);color:#fff;box-shadow:0 4px 12px rgba(12,34,60,.22),inset 0 -3px 0 rgba(0,0,0,.22)}
#barre-vial a.ici .ico{background:rgba(255,255,255,.22);border-color:rgba(255,255,255,.55)}
#barre-vial a.ici small{color:#eef6ff;opacity:1}
#barre-vial a.accueil{--c:#164678;background:#e9f2fc;border-color:#7ea6cf;color:#08203c}
#barre-vial a.accueil .ico{background:#d7e8fb;border-color:#8cb3da}
#barre-vial .cel{position:relative;display:grid}
#barre-vial a.prog{position:absolute;top:-5px;right:-5px;min-height:0;width:30px;height:30px;padding:0;border-radius:50%;background:conic-gradient(#1357be calc(var(--p,0)*1%),#c2d4e6 0);border:2px solid #fff;box-shadow:0 2px 6px rgba(14,38,66,.28);font-size:14px}
#barre-vial a.prog span{display:grid;place-items:center;width:22px;height:22px;border-radius:50%;background:#fff}
#barre-vial a.prog:hover{transform:scale(1.08)}
/* Défilement horizontal uniquement sur très petit mobile ; dès 780 px les 8 onglets tiennent ensemble, sans ascenseur. */
@media (max-width:779px){#barre-vial .rang{grid-template-columns:repeat(8,104px);overflow-x:auto;scrollbar-width:thin}#barre-vial a{font-size:13px}}
@media print{#barre-vial{display:none}}
#barre-vial .rangc{display:none}
#barre-vial.compacte .rangc{display:flex;flex-wrap:nowrap;align-items:center;gap:4px;height:36px;padding:3px 8px;overflow-x:auto;scrollbar-width:none;box-sizing:border-box}
#barre-vial.compacte .rangc a{flex:none;flex-direction:row;min-height:0;height:28px;padding:0 10px;border-radius:14px;border-width:1px;border-top-width:3px;font-size:12.5px;white-space:nowrap}
#barre-vial.compacte .rangc button{flex:none;margin-left:auto;height:28px;min-width:34px;border-radius:14px;border:1px solid #9cb4ca;background:#fff;color:#081829;font-size:14px;font-weight:700;cursor:pointer}
#barre-vial.compacte:not(.deplie) .rang{display:none}`;
  function actif(p) {
    const u = location.href;
    if (p.id === "ssp") return /organigramme-examen-federal|Cascade-SSP-Trees|cascades\//.test(u) && !/reseau\/(index|progres|qcm)/.test(u);
    return u.startsWith(p.page.replace(/index\.html$/, "")) || (p.id === "pentade" && /moteur\/anatomie/.test(u));
  }
  function poser(liste) {
    if (document.getElementById("barre-vial")) return;
    if (!document.querySelector('link[href*="Hyperlegible+Next"]')) { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:ital,wght@0,400;0,600;0,700;0,800;1,400&family=Atkinson+Hyperlegible+Mono:wght@500;600;700&display=swap"; document.head.appendChild(l); }
    // Police unique de la plateforme (ordre de Vial, 5.12.2026) : Atkinson Hyperlegible Next pour le texte ET les titres (lisibilité pour de gros volumes).
    if (!document.getElementById("titres-vial")) { const t = document.createElement("style"); t.id = "titres-vial"; t.textContent = 'body :is(h1,h2,h3,h4):not(#barre-vial *),body :is(h1,h2,h3,h4):not(#barre-vial *) *{font-family:"Atkinson Hyperlegible Next","Atkinson Hyperlegible",system-ui,sans-serif!important;font-style:normal!important}'; document.head.appendChild(t); }
    const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
    const nav = document.createElement("nav"); nav.id = "barre-vial"; nav.setAttribute("aria-label", "Plateformes de révision");
    const ICO = {ssp: "🩺", pentade: "🧬", paraclinique: "🔬", pharmacologie: "💊", transversal: "⚖️", jeu45: "🎮", qcm: "📝"};
    nav.innerHTML = `<div class="rang"><div class="cel"><a class="accueil" href="${BASE}index.html" title="Lanceur de toutes les plateformes"><span class="ico">🏠</span>Lanceur</a><a class="prog" id="barre-prog" href="${BASE}progres.html" title="Ma progression : lecture, scores QCM et conseils personnalisés" aria-label="Ma progression"><span>📈</span></a></div>` +
      liste.map(p => `<a href="${p.page}" class="${actif(p) ? "ici" : ""}" style="--c:${p.couleur || "#1357be"}" title="${(p.titre || p.onglet).replace(/"/g, "&quot;")}"><span class="ico">${p.icone || ICO[p.id] || "•"}</span><span>${p.onglet.replace(/\s*\((.+)\)/, "<small>$1</small>")}</span></a>`).join("") + `</div>`;
    if (COMPACTE) {
      nav.classList.add("compacte");
      const rc = document.createElement("div"); rc.className = "rangc";
      const mk = (href, txt, c, ici) => { const a = document.createElement("a"); a.href = href; a.textContent = txt; a.style.setProperty("--c", c); if (ici) a.className = "ici"; return a; };
      rc.appendChild(mk(BASE + "index.html", "Lanceur", "#164678", false));
      liste.forEach(p => rc.appendChild(mk(p.page, p.onglet.replace(/\s*\(.+\)/, ""), p.couleur || "#1357be", actif(p))));
      const bt = document.createElement("button"); bt.type = "button"; bt.textContent = "▾"; bt.setAttribute("aria-label", "Déplier la barre complète"); bt.setAttribute("aria-expanded", "false");
      bt.addEventListener("click", () => { const o = nav.classList.toggle("deplie"); bt.textContent = o ? "▴" : "▾"; bt.setAttribute("aria-expanded", String(o)); });
      rc.appendChild(bt); nav.prepend(rc);
    }
    document.body.prepend(nav);
    // Publie la hauteur réelle de la barre (--barre-h) pour que les pages calent leurs éléments sticky / hauteurs de vue dessous.
    const publierH = () => { const h = Math.ceil(nav.getBoundingClientRect().height); if (h > 0) document.documentElement.style.setProperty("--barre-h", h + "px"); };
    publierH();
    if (window.ResizeObserver) new ResizeObserver(publierH).observe(nav);
    addEventListener("resize", publierH);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(publierH);
    // La pastille « Ma progression » montre en anneau la part des SSP entamés (sur 248).
    const anneau = () => { const P = window.VialProg, a = document.getElementById("barre-prog"); if (!P || !a) return; const e = P.etat(), n = Object.keys(e.ssp).length; a.style.setProperty("--p", Math.round(n / 248 * 100)); a.title = "Ma progression : " + n + " SSP entamés sur 248 ; lecture, scores QCM et conseils personnalisés"; };
    anneau(); addEventListener("vialprog:pret", anneau); addEventListener("vialprog:change", anneau);
  }
  const go = () => fetch(BASE + "registre.json").then(r => r.json()).then(j => poser(j.plateformes)).catch(() => poser(SECOURS));
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", go) : go();
})();
