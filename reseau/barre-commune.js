/* barre-commune.js — barre de navigation commune à toutes les plateformes de Vial.
   Une page s'y branche par une seule ligne, en tête de <body> :
   <script src="https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/barre-commune.js" defer></script>
   Les onglets viennent de registre.json (même dossier) ; la liste ci-dessous sert de secours hors ligne. */
(function () {
  const ICI = (document.currentScript && document.currentScript.src) || "";
  const BASE = ICI.slice(0, ICI.lastIndexOf("/") + 1);
  const SECOURS = [
    ["pentade", "Sciences fondamentales (Pentade)", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/plans/pentade.html"],
    ["pharmacologie", "Pharmacologie systémique", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/pharmaco-reseau/"],
    ["ssp", "Cours SSP · Examen", "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cours-ssp/index.html"],
    ["qcm", "Espace QCMs", "https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/qcm.html"],
    ["paraclinique", "Paraclinique", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/paraclinique/"],
    ["transversal", "Sciences transversales", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/transversal-site/"],
    ["jeu45", "Jeu 45 Spec", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/arene45/"]
  ].map(([id, onglet, page]) => ({ id, onglet, page }));
  // Cache collectif SHA-256 (optimo-cache.js) + mémoire de progression unique (progression.js) : chargés partout avec la barre.
  if (!window.VialOptimo && !document.querySelector('script[src*="reseau/optimo-cache.js"]')) { const so = document.createElement("script"); so.src = BASE + "optimo-cache.js"; so.defer = true; document.head.appendChild(so); }
  if (!window.VialProg && !document.querySelector('script[src*="reseau/progression.js"]')) { const sp = document.createElement("script"); sp.src = BASE + "progression.js"; sp.defer = true; document.head.appendChild(sp); }
  const THEMES_LIST = ["Léman","Cervin","Lavaux","Engadine","Jura","Tessin","Aar","Glacier","Bourgeon","Ardoise","Lavande","Corail","Safran","Pinède","Grenat","Brume","Ocre","Lagune","Prune","Tilleul"];
  const css = `#barre-vial{position:sticky;top:0;z-index:9999;background:rgba(255,255,255,.97);backdrop-filter:blur(8px);border-bottom:2px solid #b2c7dc;box-shadow:0 4px 14px rgba(11,18,32,.09);font-family:"Atkinson Hyperlegible Next","Atkinson Hyperlegible",system-ui,sans-serif}
#barre-vial .rang{max-width:1260px;margin:0 auto;display:grid;grid-template-columns:repeat(8,minmax(102px,1fr)) auto;gap:6px;padding:6px 12px;overflow-x:auto;scrollbar-width:thin;align-items:stretch}
#barre-vial a{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:44px;padding:5px 7px;text-align:center;border-radius:10px;border:1.5px solid #b5c9de;background:#fff;color:#0b1220;text-decoration:none;font-size:12.5px;font-weight:800;line-height:1.15;transition:transform .12s,box-shadow .12s,border-color .12s}
#barre-vial a .ico{font-size:16px;line-height:1;flex:none}#barre-vial a small{display:block;font-size:10.5px;font-weight:700;opacity:.85}
#barre-vial a:hover{transform:translateY(-1px);box-shadow:0 4px 12px rgba(11,18,32,.15);border-color:var(--c,#1f5fa8);background:#f4f9ff}
#barre-vial a.ici{background:var(--c,#1f5fa8);border-color:var(--c,#1f5fa8);color:#fff;box-shadow:inset 0 -3px 0 rgba(0,0,0,.24)}
#barre-vial a.accueil{background:#e4f0fd;border-color:#93bae2;color:#0b1220}
#barre-vial .cel{position:relative;display:grid}
#barre-vial a.prog{position:absolute;top:-4px;right:-4px;min-height:0;width:26px;height:26px;padding:0;border-radius:50%;background:conic-gradient(#1f5fa8 calc(var(--p,0)*1%),#cddceb 0);border:2px solid #fff;box-shadow:0 2px 6px rgba(11,18,32,.3);font-size:11px}
#barre-vial a.prog span{display:grid;place-items:center;width:18px;height:18px;border-radius:50%;background:#fff}
#barre-vial a.prog:hover{transform:scale(1.08)}
#barre-vial .th-wrap{display:flex;align-items:center}
#barre-vial select.th-sel{font:700 11.5px "Atkinson Hyperlegible Next",system-ui,sans-serif;padding:5px 7px;border-radius:9px;border:1.5px solid #8da9c7;background:#fff;color:#0b1220;cursor:pointer;max-width:112px}
#barre-vial select.th-sel:hover{border-color:#1f5fa8;background:#f4f9ff}
@media (max-width:860px){#barre-vial .rang{grid-template-columns:repeat(8,104px) auto}}
@media print{#barre-vial{display:none}}`;
  function actif(p) {
    const u = location.href;
    if (p.id === "ssp") return /organigramme-examen-federal|Cascade-SSP-Trees|cascades\//.test(u) && !/reseau\/(index|progres)/.test(u);
    return u.startsWith(p.page.replace(/index\.html$/, "")) || (p.id === "pentade" && /moteur\/anatomie/.test(u));
  }
  function poser(liste) {
    if (document.getElementById("barre-vial")) return;
    if (!document.querySelector('link[href*="Hyperlegible+Next"]')) { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:ital,wght@0,400;0,600;0,700;0,800;1,400&family=Atkinson+Hyperlegible+Mono:wght@500;600&display=swap"; document.head.appendChild(l); }
    // Police unique de la plateforme (ordre de Vial, 5.12.2026) : Atkinson Hyperlegible Next pour le texte ET les titres (lisibilité pour de gros volumes).
    if (!document.getElementById("titres-vial")) { const t = document.createElement("style"); t.id = "titres-vial"; t.textContent = 'body :is(h1,h2,h3,h4):not(#barre-vial *),body :is(h1,h2,h3,h4):not(#barre-vial *) *{font-family:"Atkinson Hyperlegible Next","Atkinson Hyperlegible",system-ui,sans-serif!important;font-style:normal!important}'; document.head.appendChild(t); }
    const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
    const nav = document.createElement("nav"); nav.id = "barre-vial"; nav.setAttribute("aria-label", "Plateformes de révision");
    const ICO = {ssp: "🩺", pentade: "🧬", paraclinique: "🔬", pharmacologie: "💊", transversal: "⚖️", jeu45: "🎮"};
    const curTh = (function () { try { return localStorage.getItem("vial_theme") || "Léman"; } catch (_) { return "Léman"; } })();
    nav.innerHTML = `<div class="rang"><div class="cel"><a class="accueil" href="${BASE}index.html" title="Lanceur de toutes les plateformes"><span class="ico">🏠</span>Lanceur</a><a class="prog" id="barre-prog" href="${BASE}progres.html" title="Ma progression : lecture, scores QCM et conseils personnalisés" aria-label="Ma progression"><span>📈</span></a></div>` +
      liste.map(p => `<a href="${p.page}" class="${actif(p) ? "ici" : ""}" style="--c:${p.couleur || "#1f5fa8"}" title="${(p.titre || p.onglet).replace(/"/g, "&quot;")}"><span class="ico">${p.icone || ICO[p.id] || "•"}</span><span>${p.onglet.replace(/\s*\((.+)\)/, "<small>$1</small>")}</span></a>`).join("") +
      `<div class="th-wrap"><select class="th-sel" id="barre-theme" title="20 thèmes suisses de Claude (contraste >= 7:1)">${THEMES_LIST.map(n => `<option value="${n}"${n === curTh ? " selected" : ""}>${n}</option>`).join("")}</select></div></div>`;
    document.body.prepend(nav);
    const thSel = document.getElementById("barre-theme");
    if (thSel) {
      thSel.onchange = () => {
        try { localStorage.setItem("vial_theme", thSel.value); } catch (_) {}
        dispatchEvent(new CustomEvent("vialtheme:change", { detail: thSel.value }));
      };
    }
    // La pastille « Ma progression » montre en anneau la part des SSP entamés (sur 248).
    const anneau = () => { const P = window.VialProg, a = document.getElementById("barre-prog"); if (!P || !a) return; const e = P.etat(), n = Object.keys(e.ssp).length; a.style.setProperty("--p", Math.round(n / 248 * 100)); a.title = "Ma progression : " + n + " SSP entamés sur 248 ; lecture, scores QCM et conseils personnalisés"; };
    anneau(); addEventListener("vialprog:pret", anneau); addEventListener("vialprog:change", anneau);
  }
  const go = () => {
    // Rendu synchrone instantané (0 ms CLS) depuis le cache localStorage ou SECOURS
    let cachedList = null;
    try { const raw = localStorage.getItem("vial-registre-cache-v1"); if (raw) cachedList = JSON.parse(raw); } catch (_) {}
    poser(Array.isArray(cachedList) && cachedList.length ? cachedList : SECOURS);
    const loadReg = () => (window.VialOptimo ? window.VialOptimo.fetchJSON(BASE + "registre.json") : fetch(BASE + "registre.json").then(r => r.json()));
    loadReg().then(j => {
      if (j && Array.isArray(j.plateformes)) {
        try { localStorage.setItem("vial-registre-cache-v1", JSON.stringify(j.plateformes)); } catch (_) {}
      }
    }).catch(() => {});
  };
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", go) : go();
})();
