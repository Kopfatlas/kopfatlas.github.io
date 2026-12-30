// KopfAtlas Quiz „Mythos oder Fakt?“. Fragen: data/quiz.json -> window.KA_QUIZ. Es wird nichts gespeichert und nichts gesendet.
(function () {
  'use strict';
  var D = window.KA_QUIZ, T = D.t, Q = D.q, N = Math.min(7, Q.length), W = document.querySelector('.qz'), B = new URL('ueben/', document.currentScript.src).href;
  var FARBEN = ['#EDE7F8', '#FCE9D2', '#DDF0E8', '#FBE3E6', '#DDEBF6', '#F7EFC9', '#E6EDD6'], runde = [], nr = 0, gut = 0, stand = [];
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var fuell = function (s, o) { return s.replace(/\{(\w)\}/g, function (_, k) { return o[k]; }); };
  var zufall = function (a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), x = a[i]; a[i] = a[j]; a[j] = x; } return a; };
  var svg = function (p, w) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' + (w || 3.4) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + p + '"/></svg>'; };
  // Grün mit Haken und Rot mit Kreuz heißen nur „richtig“ und „falsch“. Mythos (Sprechblase, lila) und Fakt (Lupe, gelb) haben eigene, neutrale Zeichen.
  var KREUZ = svg('M6 6l12 12M18 6L6 18'), HAKEN = svg('M4.5 12.5l5 5L20 7'), MYTHOS = svg('M5.5 4.5h13a2 2 0 0 1 2 2v7.500a2 2 0 0 1-2 2H12l-5 4v-4H5.500a2 2 0 0 1-2-2V6.500a2 2 0 0 1 2-2ZM8 10.200h.01M12 10.200h.01M16 10.200h.01', 2.2), FAKT = svg('M10.500 4a6.500 6.500 0 1 0 0 13a6.500 6.500 0 0 0 0-13ZM15.300 15.300L20.500 20.500', 2.6);

  function neu() {   // neue Fragen zuerst; in jeder Runde mindestens zwei Mythen und zwei Fakten
    var frisch = zufall(Q.filter(function (q) { return !q.z; })), P = frisch.concat(zufall(Q.filter(function (q) { return q.z; })));
    var f = P.filter(function (q) { return q.f; }), m = P.filter(function (q) { return !q.f; }), k = Math.max(2, Math.min(N - 2, P.slice(0, N).filter(function (q) { return q.f; }).length));
    runde = zufall(f.slice(0, k).concat(m.slice(0, N - k))); if (frisch.length <= N) Q.forEach(function (q) { q.z = 0; }); runde.forEach(function (q) { q.z = 1; });
    nr = 0; gut = 0; stand = []; frage(true);
  }
  function punkte() { return '<div class="qp" aria-hidden="true">' + runde.map(function (_, i) { return '<i class="' + (stand[i] === undefined ? (i === nr ? 'on' : '') : stand[i] ? 'ja' : 'nein') + '"></i>'; }).join('') + '</div>'; }
  function frage(still) {
    var q = runde[nr];
    W.innerHTML = punkte() + '<div class="qk" style="--qb:' + FARBEN[nr % 7] + '"><small>' + esc(fuell(T.nr, { n: nr + 1, m: N })) + '</small><h2 tabindex="-1">' + esc(q.s) + '</h2></div>' +
      '<div class="qa"><button type="button" class="m" data-a="0"><span>' + MYTHOS + '</span>' + esc(T.m) + '</button><button type="button" class="f" data-a="1"><span>' + FAKT + '</span>' + esc(T.f) + '</button></div><div class="qe" aria-live="polite" hidden></div>';
    if (!still) { W.querySelector('h2').focus({ preventScroll: true }); zeig(W); }
  }
  function zeig(el) { var r = el.getBoundingClientRect(); if (r.top < 0 || r.bottom > innerHeight) scrollTo({ top: Math.max(0, scrollY + r.top - 14), behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); }
  function antwort(a) {
    var q = runde[nr], ok = a === q.f, e = W.querySelector('.qe'); stand[nr] = ok; if (ok) gut++;
    W.querySelector('.qa').remove(); W.querySelector('.qp').outerHTML = punkte();
    e.innerHTML = '<div class="qr ' + (ok ? 'ja' : 'nein') + '"><span>' + (ok ? HAKEN : KREUZ) + '</span><b>' + esc(ok ? T.ok : T.ko) + '</b><img src="' + B + (ok ? 'jubel' : 'huch') + '.webp" alt="" width="280" height="260"></div>' +
      '<div class="ql ' + (q.f ? 'f' : 'm') + '">' + (q.f ? FAKT : MYTHOS) + '<b>' + esc(q.f ? T.af : T.am) + '</b></div><p>' + (ok ? '' : esc(T.trost) + ' ') + esc(q.e) + '</p><small>' + esc(T.quelle) + ': <bdi>' + esc(q.q) + '</bdi></small>' +
      '<div class="qw">' + (q.u ? '<a class="pill" href="../ueben/#' + q.u + '">' + esc(T.ueb) + '</a>' : '') + '<a class="pill" href="../' + q.b + '/">' + esc(fuell(T.mehr, { b: q.t })) + '</a></div><button class="qn" type="button">' + esc(T.weiter) + '</button>';
    e.hidden = false; zeig(W); W.querySelector('.qn').focus({ preventScroll: true });
  }
  function ende() {
    var a = gut / N; stand.length = N;
    W.innerHTML = punkte() + '<div class="qx"><img src="' + B + (a > .5 ? 'jubel' : 'froh') + '.webp" alt="" width="280" height="260"><h2 tabindex="-1">' + esc(fuell(T.erg, { n: gut, m: N })) + '</h2><p>' + esc(a > .8 ? T.e3 : a > .5 ? T.e2 : T.e1) + '</p><button class="qn" type="button" data-neu="1">' + esc(T.noch) + '</button></div>';
    W.querySelector('h2').focus({ preventScroll: true }); zeig(W);
  }
  W.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.a) antwort(b.dataset.a === '1'); else if (b.dataset.neu) neu(); else if (++nr < N) frage(); else ende();
  });
  neu();
})();
