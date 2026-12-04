/* barre-commune.js — barre de navigation commune à toutes les plateformes de Vial.
   Une page s'y branche par une seule ligne, en tête de <body> :
   <script src="https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/barre-commune.js" defer></script>
   Les onglets viennent de registre.json (même dossier) ; la liste ci-dessous sert de secours hors ligne. */
(function () {
  const ICI = (document.currentScript && document.currentScript.src) || "";
  const BASE = ICI.slice(0, ICI.lastIndexOf("/") + 1);
  const SECOURS = [
    ["ssp", "SSP", "https://vialdjoukang-spec.github.io/organigramme-examen-federal/cascades/index.html"],
    ["pentade", "Sciences fondamentales (Pentade)", "https://github.com/vialdjoukang-spec/Jeux_45_Spec/blob/main/conception/html/tetrade.html"],
    ["paraclinique", "Paraclinique", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/paraclinique/"],
    ["pharmacologie", "Pharmacologie", "https://github.com/vialdjoukang-spec/Jeux_45_Spec/blob/main/conception/html/pharmacologie.html"],
    ["transversal", "Sciences transversales", "https://github.com/vialdjoukang-spec/Jeux_45_Spec/tree/main/projets/lots/3_Transversal_Discip"],
    ["jeu45", "Jeu 45 Spec", "https://vialdjoukang-spec.github.io/Jeux_45_Spec/jeux/arene45/"]
  ].map(([id, onglet, page]) => ({ id, onglet, page }));
  const css = `#barre-vial{position:sticky;top:0;z-index:9999;display:flex;justify-content:center;gap:4px;flex-wrap:wrap;padding:6px 10px;background:#eaf4fb;border-bottom:1px solid #c9dceb;font:600 12.5px/1.2 "Atkinson Hyperlegible",system-ui,sans-serif}
#barre-vial a{color:#1d3a55;text-decoration:none;padding:5px 11px;border-radius:999px;border:1px solid transparent}
#barre-vial a:hover{background:#fff;border-color:#c9dceb}
#barre-vial a.ici{background:#1f5fa8;color:#fff}
#barre-vial .accueil{font-weight:700;color:#7a5210}
@media print{#barre-vial{display:none}}`;
  function actif(p) {
    const u = location.href;
    if (p.id === "ssp") return /organigramme-examen-federal|Cascade-SSP-Trees|cascades\//.test(u) && !/reseau\/index/.test(u);
    return u.startsWith(p.page.replace(/index\.html$/, "")) || (p.id === "pentade" && /moteur\/anatomie/.test(u));
  }
  function poser(liste) {
    if (document.getElementById("barre-vial")) return;
    const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
    const nav = document.createElement("nav"); nav.id = "barre-vial"; nav.setAttribute("aria-label", "Plateformes de révision");
    nav.innerHTML = `<a class="accueil" href="${BASE}index.html" title="Lanceur de toutes les plateformes">⌂ Lanceur</a>` +
      liste.map(p => `<a href="${p.page}" class="${actif(p) ? "ici" : ""}" title="${(p.titre || p.onglet).replace(/"/g, "&quot;")}">${p.onglet}</a>`).join("");
    document.body.prepend(nav);
  }
  const go = () => fetch(BASE + "registre.json").then(r => r.json()).then(j => poser(j.plateformes)).catch(() => poser(SECOURS));
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", go) : go();
})();
