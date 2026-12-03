// Sonido y transiciones de VHS Market.
// Música: usa static/audio/musica.mp3 si existe; si no, un loop synthwave sintetizado en el navegador.
(function () {
  "use strict";
  var KEY = "vhs_audio", st = {};
  try { st = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
  if (typeof st.v !== "number") st.v = 0.35;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (id) { return document.getElementById(id); };
  var bgm = $("bgm"), bm = $("snd-m"), bf = $("snd-f"), vol = $("snd-v"), wipe = $("wipe");
  var ac, mg, tm, stp = 0, fileFailed = false, synthOn = false, lastSave = 0, lastT = null;

  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }
  function A() {
    if (!ac) {
      var C = window.AudioContext || window.webkitAudioContext;
      if (!C) return null;
      ac = new C(); mg = ac.createGain(); mg.gain.value = st.v * 2; mg.connect(ac.destination);
    }
    if (ac.state === "suspended") ac.resume();
    return ac;
  }
  function ui() {
    if (bm) bm.setAttribute("aria-pressed", !!st.m);
    if (bf) bf.setAttribute("aria-pressed", !!st.f);
    if (vol) vol.value = st.v;
  }

  // ---- efectos ----
  function tone(f, d, type, g) {
    if (!st.f || !ac) return;
    var o = ac.createOscillator(), e = ac.createGain(), t = ac.currentTime;
    o.type = type || "triangle"; o.frequency.value = f;
    e.gain.setValueAtTime(g || 0.05, t); e.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(e); e.connect(mg); o.start(); o.stop(t + d);
  }
  function sweep() {
    if (!st.f || !ac) return;
    var o = ac.createOscillator(), e = ac.createGain(), t = ac.currentTime;
    o.type = "sine"; o.frequency.setValueAtTime(200, t); o.frequency.exponentialRampToValueAtTime(900, t + 0.5);
    e.gain.setValueAtTime(0.05, t); e.gain.exponentialRampToValueAtTime(0.0001, t + 0.55);
    o.connect(e); e.connect(mg); o.start(); o.stop(t + 0.6);
  }

  // ---- música sintetizada (respaldo si no hay mp3) ----
  function mf(m) { return 440 * Math.pow(2, (m - 69) / 12); }
  function stepSynth() {
    if (!ac) return;
    var t = ac.currentTime, r = [45, 41, 48, 43][Math.floor(stp / 16) % 4], n = r + 12 + [0, 12, 7, 12][stp % 4];
    var o = ac.createOscillator(), f = ac.createBiquadFilter(), e = ac.createGain();
    o.type = "sawtooth"; o.frequency.value = mf(n); f.type = "lowpass"; f.frequency.value = 900;
    e.gain.setValueAtTime(0.022, t); e.gain.exponentialRampToValueAtTime(0.0001, t + 0.28);
    o.connect(f); f.connect(e); e.connect(mg); o.start(t); o.stop(t + 0.3);
    if (stp % 16 === 0) {
      [r + 12, r + 19].forEach(function (m) {
        var p = ac.createOscillator(), g = ac.createGain();
        p.type = "sine"; p.frequency.value = mf(m);
        g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(0.025, t + 1.2); g.gain.linearRampToValueAtTime(0.0001, t + 4.8);
        p.connect(g); g.connect(mg); p.start(t); p.stop(t + 5);
      });
    }
    stp++;
  }
  function startSynth() { if (synthOn || !A()) return; synthOn = true; stepSynth(); tm = setInterval(stepSynth, 300); }

  // ---- música (mp3 o sintetizada) ----
  function startMusic() {
    if (!bgm || fileFailed) { startSynth(); return; }
    bgm.volume = st.v;
    if (st.t > 0 && !bgm._pos) { bgm._pos = true; try { bgm.currentTime = st.t; } catch (e) {} }
    var p = bgm.play();
    if (p && p.catch) p.catch(function () { /* bloqueado: se reintenta en el primer gesto */ });
  }
  function stopMusic() {
    if (bgm) bgm.pause();
    clearInterval(tm); synthOn = false;
  }
  if (bgm) {
    bgm.addEventListener("error", function () { fileFailed = true; if (st.m) startSynth(); });
    bgm.addEventListener("timeupdate", function () {
      var n = Date.now();
      if (n - lastSave > 1000) { st.t = bgm.currentTime; save(); lastSave = n; }
    });
  }
  window.addEventListener("pagehide", function () { if (bgm && !bgm.paused) { st.t = bgm.currentTime; save(); } });

  // ---- controles ----
  if (bm) bm.onclick = function () { st.m = !st.m; save(); ui(); if (st.m) { A(); startMusic(); } else stopMusic(); };
  if (bf) bf.onclick = function () { st.f = !st.f; save(); ui(); if (st.f) { A(); tone(660, 0.1); } };
  if (vol) vol.oninput = function () { st.v = +vol.value; save(); if (bgm) bgm.volume = st.v; if (mg) mg.gain.value = st.v * 2; };
  ui();

  // Los navegadores exigen un gesto para reproducir: se reintenta en la primera interacción de cada página
  function gesto() {
    if (st.f || (st.m && (fileFailed || !bgm))) A();
    else if (ac && ac.state === "suspended") ac.resume();
    if (st.m) {
      if (bgm && !fileFailed && bgm.paused) startMusic();
      else if ((fileFailed || !bgm) && !synthOn) startSynth();
    }
  }
  ["pointerdown", "keydown"].forEach(function (ev) { document.addEventListener(ev, gesto, { passive: true }); });
  if (st.m) startMusic();

  // ---- sonidos al pasar el mouse ----
  var SEL = ".cinta,.btn-vhs,.btn-contorno,.barra .nav-link,.page-link";
  document.addEventListener("mouseover", function (e) {
    var t = e.target.closest && e.target.closest(SEL);
    if (t && t !== lastT) { lastT = t; tone(t.matches(".btn-vhs,.btn-contorno") ? 880 : 660, 0.06); }
  });
  document.addEventListener("mouseout", function () { lastT = null; });
  document.addEventListener("click", function (e) { if (e.target.closest && e.target.closest(".btn-vhs")) tone(520, 0.12, "square", 0.03); });

  // ---- barrido de luz al cambiar de página ----
  document.addEventListener("click", function (e) {
    if (reduce || !wipe || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a || a.target || a.hasAttribute("download")) return;
    var u; try { u = new URL(a.href, location.href); } catch (x) { return; }
    if (u.origin !== location.origin || (u.pathname === location.pathname && u.search === location.search)) return;
    if (u.pathname.indexOf("/static/") === 0 || u.pathname.indexOf("/media/") === 0) return;
    e.preventDefault(); wipe.classList.add("go"); sweep();
    setTimeout(function () { location.href = u.href; }, 300);
  });
  window.addEventListener("pageshow", function () { if (wipe) wipe.classList.remove("go"); });
})();
