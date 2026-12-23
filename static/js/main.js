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
    // Cadencias y cifrados son comunes a todos los tonos: sin secciones del tono debajo.
    var tab = document.querySelector('[data-modality="' + modality + '"]');
    var shared = tab && tab.hasAttribute("data-shared");
    document.querySelectorAll("[data-extra]").forEach(function (s) { s.hidden = shared; });
    if (history.replaceState) {
      history.replaceState(null, "", "#" + modality);
    }
    current = modality;
    try { localStorage.setItem("modality", modality); } catch (e) {}
  }

  var current = "";
  // Al ir a otro tono (rueda, enarmónico, idioma) se conserva la pestaña elegida.
  document.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a[href^='/']") : null;
    if (!a || !current) return;
    a.setAttribute("href", a.getAttribute("href").split("#")[0] + "#" + current);
  }, true);

  document.addEventListener("DOMContentLoaded", function () {
    // Solo actúa en las páginas de tonalidad (las que tienen figuras).
    if (!document.querySelector("[data-figure]")) return;

    document.querySelectorAll("[data-modality]").forEach(function (tab) {
      tab.addEventListener("click", function () {
        activate(tab.getAttribute("data-modality"));
      });
    });

    // Modalidad inicial: la del hash, la última usada o la primera pestaña.
    var initial = (location.hash || "").replace("#", "");
    if (!document.querySelector('[data-modality="' + initial + '"]')) {
      try { initial = localStorage.getItem("modality") || ""; } catch (e) { initial = ""; }
    }
    var valid = document.querySelector('[data-modality="' + initial + '"]');
    var first = document.querySelector("[data-modality]");
    activate(valid ? initial : (first ? first.getAttribute("data-modality") : ""));

    // Carruseles (p. ej. Acordes: acordes1, acordes2, ...)
    document.querySelectorAll("[data-carousel]").forEach(function (car) {
      var frames = car.querySelectorAll(".frame");
      if (frames.length < 2) return;
      var cur = car.querySelector(".cur");
      var i = 0;
      function show(n) {
        i = (n + frames.length) % frames.length;
        frames.forEach(function (f, idx) { f.hidden = idx !== i; });
        if (cur) cur.textContent = String(i + 1);
      }
      var prev = car.querySelector(".prev");
      var next = car.querySelector(".next");
      if (prev) prev.addEventListener("click", function () { show(i - 1); });
      if (next) next.addEventListener("click", function () { show(i + 1); });
      show(0);
    });
  });
})();

// ------------------------------------------------------------------
// Acordes pulsables: cada imagen lleva un .json con la zona y las notas
// (MIDI) de cada acorde. El sonido se sintetiza con Web Audio: no hay
// archivos de audio que descargar.
// ------------------------------------------------------------------
(function () {
  "use strict";
  var ctx = null, master = null, voices = [];
  var ES = (document.documentElement.lang || "").indexOf("es") === 0;
  var LABEL = ES ? "Escuchar el acorde" : "Akordea entzun";

  function audio() {
    if (!ctx) {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      ctx = new AC();
      var comp = ctx.createDynamicsCompressor();
      comp.threshold.value = -14; comp.ratio.value = 4;
      master = ctx.createGain(); master.gain.value = 0.9;
      master.connect(comp); comp.connect(ctx.destination);
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

  // Timbre de piano sencillo: parciales con caída exponencial y filtro.
  function note(midi, t, vel) {
    var f = 440 * Math.pow(2, (midi - 69) / 12);
    var out = ctx.createGain();
    var filt = ctx.createBiquadFilter();
    filt.type = "lowpass";
    filt.frequency.setValueAtTime(Math.min(9000, f * 9), t);
    filt.frequency.exponentialRampToValueAtTime(Math.max(f * 2, 400), t + 1.6);
    filt.connect(out); out.connect(master);
    var decay = 0.35 + 1.1 * Math.max(0, Math.min(1, (84 - midi) / 48)); // graves suenan más
    out.gain.setValueAtTime(0.0001, t);
    out.gain.exponentialRampToValueAtTime(vel, t + 0.006);
    out.gain.setTargetAtTime(vel * 0.35, t + 0.006, 0.12);
    out.gain.setTargetAtTime(0.0001, t + 0.2, decay);
    var parts = [[1, 1], [2, 0.45], [3, 0.18], [4, 0.09], [5, 0.04]];
    var oscs = parts.map(function (p) {
      var o = ctx.createOscillator(), g = ctx.createGain();
      o.type = "sine";
      o.frequency.value = f * p[0] * (1 + (p[0] - 1) * 0.0008);
      g.gain.value = p[1];
      o.connect(g); g.connect(filt);
      o.start(t); o.stop(t + 4.5);
      return o;
    });
    voices.push({ gain: out, oscs: oscs });
  }

  function stopAll() {
    var t = ctx.currentTime;
    voices.forEach(function (v) {
      v.gain.gain.cancelScheduledValues(t);
      v.gain.gain.setTargetAtTime(0.0001, t, 0.03);
      v.oscs.forEach(function (o) { try { o.stop(t + 0.2); } catch (e) {} });
    });
    voices = [];
  }

  function play(midis) {
    if (!audio()) return;
    stopAll();
    var t = ctx.currentTime + 0.02;
    var vel = 0.32 / Math.sqrt(midis.length);
    midis.forEach(function (m, i) { note(m, t + i * 0.012, vel); }); // ligero arpegiado
  }

  function build(frame) {
    var url = frame.getAttribute("data-hot");
    var layer = frame.querySelector(".hotspots");
    if (!url || !layer || layer.childElementCount) return;
    fetch(url).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      if (!d || !d.c) return;
      d.c.forEach(function (c) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "hot";
        b.setAttribute("aria-label", LABEL);
        b.title = LABEL;
        b.style.left = c.x * 100 + "%";
        b.style.top = c.y * 100 + "%";
        b.style.width = c.w * 100 + "%";
        b.style.height = c.h * 100 + "%";
        b.addEventListener("click", function () {
          play(c.m);
          b.classList.remove("is-playing"); void b.offsetWidth; b.classList.add("is-playing");
        });
        layer.appendChild(b);
      });
      frame.classList.add("has-sound");
    }).catch(function () {});
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".frame[data-hot]").forEach(build);
  });
})();
