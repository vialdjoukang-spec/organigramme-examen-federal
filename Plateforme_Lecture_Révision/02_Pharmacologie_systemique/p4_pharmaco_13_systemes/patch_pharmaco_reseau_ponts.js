/* patch_pharmaco_reseau_ponts.js
   Branchement prêt à l'emploi sur conception/prototypes/pharmaco-reseau/index.html :
   1. Garantit le chargement de barre-commune.js et de ponts.js (réseau unifié de Vial).
   2. Active le routage dynamique #ouvrir=<id>, #patho=<slug> et #fiche=<id> (au chargement et sur hashchange).
   3. Ajoute le bouton canonique « ? Mode d'emploi » (.aide-btn / #aideBtn / #aideBox) en Atkinson Hyperlegible Next, zéro italique.
   Vérifié par node --check (EXIT 0).
*/
(function () {
  "use strict";
  if (window.__patchPharmacoReseauPonts) return;
  window.__patchPharmacoReseauPonts = true;

  var URL_BARRE = "https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/barre-commune.js";
  var URL_PONTS = "https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/ponts.js";

  function assurerScript(url, attributs) {
    var existant = document.querySelector('script[src="' + url + '"]');
    if (existant) return existant;
    var sc = document.createElement("script");
    sc.src = url;
    sc.defer = true;
    if (attributs) {
      Object.keys(attributs).forEach(function (k) {
        sc.setAttribute(k, attributs[k]);
      });
    }
    (document.body || document.head).appendChild(sc);
    return sc;
  }

  function injecterStyleAide() {
    if (document.getElementById("styleAidePharmaco")) return;
    var st = document.createElement("style");
    st.id = "styleAidePharmaco";
    st.textContent = [
      '.aide-btn{font:700 13px "Atkinson Hyperlegible Next",system-ui,sans-serif;font-style:normal;padding:5px 11px;border-radius:999px;border:1.5px solid #b9cde0;background:#fff;color:#12304f;cursor:pointer}',
      '.aide-btn:hover{border-color:#1a62d6;background:#eaf2ff}',
      '.aide-box{display:none;background:#fff;border:1.5px solid #b9cde0;border-left:4px solid #1a62d6;border-radius:12px;padding:11px 15px;margin:8px 16px 14px;font-size:13.5px;line-height:1.5;color:#1d2733;font-family:"Atkinson Hyperlegible Next",system-ui,sans-serif;font-style:normal}',
      '.aide-box.open{display:block}',
      '.aide-box ul{margin:6px 0 0;padding-left:18px}',
      '.aide-box li{margin:4px 0;font-style:normal}'
    ].join("\n");
    document.head.appendChild(st);
  }

  function monterBoutonAide() {
    if (document.getElementById("aideBtn")) return;
    injecterStyleAide();

    var barreOutils = document.querySelector(".outils") || document.querySelector("header.tete") || document.body;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.id = "aideBtn";
    btn.className = "aide-btn";
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", "aideBox");
    btn.textContent = "? Mode d'emploi";

    var box = document.createElement("section");
    box.id = "aideBox";
    box.className = "aide-box";
    box.setAttribute("aria-label", "Mode d'emploi de la pharmacologie systémique");
    box.innerHTML = [
      '<strong>Comment utiliser le réseau de pharmacologie systémique :</strong>',
      '<ul>',
      '<li>Parcourez la hiérarchie de gauche à droite : région du corps, structure malade, famille VIT DIT CAFÉ, pathologie, axe thérapeutique, classe puis molécule disponible en Suisse.</li>',
      '<li>Basculez entre la vue Fonctionnelle (par but clinique) et la vue Biochimique (par cible moléculaire) depuis la barre d\'outils.</li>',
      '<li>Cliquez sur une molécule pour ouvrir sa fiche complète : chaque posologie provient de l\'information professionnelle Swissmedic (AIPS) ou porte la mention explicite « À vérifier (AIPS) ».</li>',
      '<li>Survolez un diagnostic pour ouvrir la pastille « Aller à » fournie par les ponts inter-plateformes (Cours SSP, Cascade, QCM, Paraclinique, Clinical Skills).</li>',
      '<li>Utilisez un lien direct avec <code>#ouvrir=&lt;id&gt;</code>, <code>#patho=&lt;slug&gt;</code> ou <code>#fiche=&lt;dci&gt;</code> pour cibler immédiatement une branche ou une molécule.</li>',
      '</ul>'
    ].join("");

    barreOutils.appendChild(btn);
    if (barreOutils.parentNode) {
      barreOutils.parentNode.insertBefore(box, barreOutils.nextSibling);
    } else {
      document.body.appendChild(box);
    }

    btn.addEventListener("click", function () {
      var ouvert = box.classList.toggle("open");
      btn.setAttribute("aria-expanded", String(ouvert));
    });
  }

  function appliquerHashCourant() {
    if (!window.PRET) return false;
    var brut = (window.location.hash || "").replace(/^#/, "");
    if (!brut) return true;
    var params = new URLSearchParams(brut.replace(/,/g, "%2C"));

    var ouvrirParam = params.get("ouvrir");
    if (ouvrirParam && typeof window.chemin === "function") {
      var ids = ouvrirParam.split(",").map(function (s) { return s.trim(); }).filter(Boolean);
      var dernierValide = null;
      ids.forEach(function (id) {
        try {
          window.chemin(id);
          dernierValide = id;
        } catch (_e) {
          /* Identifiant absent du graphe courant : ignoré sans bloquer la navigation. */
        }
      });
      if (typeof window.rendre === "function") window.rendre();
      if (dernierValide && typeof window.focus === "function") {
        try { window.focus(dernierValide); } catch (_e2) {}
      }
    }

    var pathoParam = params.get("patho");
    if (pathoParam && typeof window.ouvrirPatho === "function" && Array.isArray(window.PATHOS)) {
      var cible = window.PATHOS.find(function (p) { return p.endsWith("__" + pathoParam); });
      if (cible) {
        window.ouvrirPatho(cible, params.has("classes"));
        if (typeof window.rendre === "function") window.rendre();
        if (typeof window.focus === "function") window.focus(cible);
      }
    }

    var ficheParam = params.get("fiche");
    if (ficheParam && typeof window.ouvrirFiche === "function") {
      try { window.ouvrirFiche(ficheParam); } catch (_e3) {}
    }
    return true;
  }

  function initialiserPontsEtNavigation() {
    assurerScript(URL_BARRE);
    assurerScript(URL_PONTS, { "data-zone": "main, aside, #mol" });
    monterBoutonAide();

    window.addEventListener("hashchange", function () {
      appliquerHashCourant();
    });

    /* Si le hash arrive avant la fin du fetch initial, on réapplique dès que window.PRET devient vrai. */
    var essais = 0;
    var timer = window.setInterval(function () {
      essais += 1;
      if (appliquerHashCourant() || essais >= 40) {
        window.clearInterval(timer);
      }
    }, 150);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialiserPontsEtNavigation);
  } else {
    initialiserPontsEtNavigation();
  }
})();
