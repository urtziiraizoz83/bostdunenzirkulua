// Cambia de modalidad (Diatónico / Dominantes secundarias / etc.)
// mostrando la figura correspondiente. Todo pasa en el cliente, sin recargar.
(function () {
  "use strict";

  function activate(modality) {
    var tabs = document.querySelectorAll("[data-modality]");
    var figs = document.querySelectorAll("[data-figure]");
    var label = document.querySelector("[data-current-label]");
    var activeLabel = "";

    tabs.forEach(function (t) {
      var on = t.getAttribute("data-modality") === modality;
      t.classList.toggle("is-active", on);
      t.setAttribute("aria-selected", on ? "true" : "false");
      if (on) activeLabel = t.textContent.trim();
    });
    figs.forEach(function (f) {
      f.hidden = f.getAttribute("data-figure") !== modality;
    });
    if (label && activeLabel) label.textContent = activeLabel;
    if (history.replaceState) {
      history.replaceState(null, "", "#" + modality);
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    // Solo actúa en las páginas de tonalidad (las que tienen figuras).
    if (!document.querySelector("[data-figure]")) return;

    document.querySelectorAll("[data-modality]").forEach(function (tab) {
      tab.addEventListener("click", function () {
        activate(tab.getAttribute("data-modality"));
      });
    });

    // Modalidad inicial: la del hash de la URL o la primera pestaña.
    var initial = (location.hash || "").replace("#", "");
    var valid = document.querySelector('[data-modality="' + initial + '"]');
    var first = document.querySelector("[data-modality]");
    activate(valid ? initial : (first ? first.getAttribute("data-modality") : ""));
  });
})();
