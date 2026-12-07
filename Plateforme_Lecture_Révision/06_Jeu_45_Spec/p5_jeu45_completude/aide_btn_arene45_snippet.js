/* Snippet P5 — Contrôleur accessible du bouton .aide-btn (? Mode d'emploi) pour jeux/arene45/index.html */
(function () {
  'use strict';
  function initAideArene45() {
    var btn = document.getElementById('aideBtn');
    var panneau = document.getElementById('aidePanneau');
    if (!btn || !panneau) {
      return;
    }
    var setOpen = function (open) {
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      panneau.hidden = !open;
    };
    btn.addEventListener('click', function () {
      var isOpen = btn.getAttribute('aria-expanded') === 'true';
      setOpen(!isOpen);
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && btn.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        btn.focus();
      }
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAideArene45);
  } else {
    initAideArene45();
  }
})();
