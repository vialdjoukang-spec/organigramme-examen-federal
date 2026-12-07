/* Snippet .aide-btn (? Mode d'emploi) pour jeux/transversal-site/index.html (P6 Transversal) */
(function () {
  "use strict";
  function initAideTransversal() {
    var main = document.querySelector("main");
    if (!main || document.getElementById("aideBtn")) return;

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "aide-btn";
    btn.id = "aideBtn";
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", "aideBox");
    btn.textContent = "? Mode d'emploi";

    var box = document.createElement("div");
    box.className = "aide-box";
    box.id = "aideBox";
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Mode d'emploi des Sciences transversales");
    box.innerHTML =
      "<b>Mode d'emploi — Sciences transversales (19 disciplines A → S, 456 fichiers)</b><br>" +
      "1. Choisissez une discipline dans le sommaire latéral (A Assurances sociales → S Urgences vitales).<br>" +
      "2. Cliquez sur une leçon pour ouvrir le cas clinique ou médico-légal suisse, les 9 parties et la décision finale.<br>" +
      "3. Passez aux défis pratiques (Cas-décision, QCM A/K', Simulation) pour valider vos réflexes suisses en moins de 90 s.<br>" +
      "4. Lien direct inter-plateformes : utilisez <code>#lecon=TRANS_A-S1-01</code>.";

    var h1 = main.querySelector("h1");
    if (h1 && h1.parentNode) {
      var head = document.createElement("div");
      head.className = "entete-aide";
      h1.parentNode.insertBefore(head, h1);
      head.appendChild(h1);
      head.appendChild(btn);
      head.parentNode.insertBefore(box, head.nextSibling);
    } else {
      main.insertBefore(box, main.firstChild);
      main.insertBefore(btn, box);
    }

    btn.addEventListener("click", function () {
      var ouvert = box.classList.toggle("open");
      btn.setAttribute("aria-expanded", ouvert ? "true" : "false");
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAideTransversal);
  } else {
    initAideTransversal();
  }
})();
