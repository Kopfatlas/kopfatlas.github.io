/* Handy-Ansicht: kleine Bewegungen beim Lesen. Speichert nichts, sendet nichts. Ohne Skript und mit „Bewegung reduzieren“ bleibt alles lesbar. */
(function () {
  var L = document.querySelector('.lt'), stil = document.body.dataset.stil; if (!L || !('IntersectionObserver' in window)) return;
  var ruhig = matchMedia('(prefers-reduced-motion:reduce)').matches, NS = 'http://www.w3.org/2000/svg', rtl = document.documentElement.dir === 'rtl';
  function alle(s, r) { return Array.prototype.slice.call((r || L).querySelectorAll(s)); }
  function el(t, k, r) { var e = document.createElement(t); if (k) e.className = k; if (r) r.appendChild(e); return e; }
  function svg(t, a, r) { var e = document.createElementNS(NS, t); for (var k in a) e.setAttribute(k, a[k]); if (r) r.appendChild(e); return e; }
  document.documentElement.classList.add('js');
  var io = new IntersectionObserver(function (E) { E.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('da'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -14% 0px' });
  alle('.kt,.dl>li,.zt>li,.st>li').forEach(function (x) { io.observe(x); });

  // ---- Linie aus Punkten: glätten, Längen messen, Stelle finden
  function weich(P, n) {
    var o = [], Q = [[2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1]]].concat(P), z = P.length; Q.push([2 * P[z - 1][0] - P[z - 2][0], 2 * P[z - 1][1] - P[z - 2][1]]);
    for (var i = 1; i < Q.length - 2; i++) for (var k = 0; k < n; k++) { var t = k / n, f = function (j) { var a = Q[i - 1][j], b = Q[i][j], c = Q[i + 1][j], d = Q[i + 2][j]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t); }; o.push([f(0), f(1)]); }
    o.push(P[z - 1]); return o;
  }
  function gleich(P, d) {      // Punkte im gleichen Abstand d
    var o = [P[0]], r = 0; for (var i = 1; i < P.length; i++) { var a = P[i - 1], b = P[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); while (r + l >= d && l > 0) { var t = (d - r) / l; a = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; o.push(a); l = Math.hypot(b[0] - a[0], b[1] - a[1]); r = 0; } r += l; } return o;
  }
  var D = 3.4;                 // Abstand der Punkte = Abstand der Drall-Striche
  function garnstueck(ziel, P, a, b, w) {   // Wollfaden P[a..b]: Rand, Farbe, Drall, Licht wie auf dem Blatt gemalt
    a = Math.max(0, a); b = Math.min(P.length - 1, b); if (b <= a) return; var d = '', h = '', g = '', e = w * .46;
    for (var i = a; i <= b; i++) {
      var p = P[i], q = P[Math.min(i + 1, P.length - 1)], v = P[Math.max(i - 1, 0)], tx = q[0] - v[0], ty = q[1] - v[1], l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l; var nx = -ty, ny = tx, s = nx * -.5 + ny * -.85 > 0 ? 1 : -1;
      d += (d ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1); g += (g ? 'L' : 'M') + (p[0] + nx * s * w * .2).toFixed(1) + ' ' + (p[1] + ny * s * w * .2).toFixed(1);
      if (i > a) h += 'M' + (p[0] - nx * e - tx * e * .8).toFixed(1) + ' ' + (p[1] - ny * e - ty * e * .8).toFixed(1) + 'L' + (p[0] + nx * e + tx * e * .8).toFixed(1) + ' ' + (p[1] + ny * e + ty * e * .8).toFixed(1);
    }
    var G = svg('g', { fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, ziel);
    svg('path', { d: d, stroke: '#4F1B0E', 'stroke-width': w + 1.5 }, G); svg('path', { d: d, stroke: '#B8472A', 'stroke-width': w }, G); svg('path', { d: g, stroke: '#E59A74', 'stroke-width': w * .3, opacity: .8 }, G); svg('path', { d: h, stroke: '#5E2011', 'stroke-width': w * .19, opacity: .75, 'stroke-linecap': 'butt' }, G);
  }

  // ---- Grübeln: Das Knäuel rollt mit und zieht den roten Faden durch das Blatt
  function faden() {
    var S = svg('svg', { class: 'faden', 'aria-hidden': 'true' }), schatten = svg('g', { fill: 'none', stroke: '#5a3a1a', 'stroke-opacity': .2, 'stroke-width': 5, transform: 'translate(1.5 3)' }, S), W = svg('g', {}, S), K = el('div', 'knaeuel'), P, bis = 0, akt = 0, ziel = 0, laeuft = 0, zeit = 0, St = 18;
    K.setAttribute('aria-hidden', 'true'); el('i', '', K); L.insertBefore(S, L.firstChild); L.appendChild(K);
    function plan() {
      var o = L.getBoundingClientRect(), B = o.width, H = L.offsetHeight, rand = Math.min(8, (innerWidth - B) / 2 - 8), x = [-rand, B + rand], s = rtl ? 0 : 1, y = -10, f = s ? 1 : -1;
      var kopf = document.querySelector('.ban .wrap').getBoundingClientRect(), k0 = kopf.top - o.top, w0 = Math.min(76, B * .2), Q = [[x[s] - f * w0, k0 - 4], [x[s] - f * w0 * .5, k0 + 20], [x[s] - f * 9, k0 + 52], [x[s], k0 + 84], [x[s], y]];   // kommt unter dem großen Knäuel im Kopfbild hervor
      function runter(z) { while (y + 46 < z) { y += 38; Q.push([x[s] + 2.2 * Math.sin(y * .031), y]); } }
      function quer(z, schl) {   // unter einer Überschrift oder im Zwischenraum auf die andere Seite
        runter(z - 34); var d = s ? -1 : 1, a = x[s], b = x[1 - s], n = Math.max(5, Math.round((B - 40) / 52)); Q.push([a, z - 26], [a + d * 5, z - 9], [a + d * 24, z]);
        for (var i = 1; i < n; i++) { var u = a + (b - a) * i / n; if (schl && i === schl) Q.push([u - d * 12, z - 1], [u + d * 2, z - 9], [u + d * 15, z - 25], [u + d * 2, z - 37], [u - d * 12, z - 26], [u - d * 3, z - 7], [u + d * 16, z]); else Q.push([u, z + 2.6 * Math.sin(i * 1.9 + z)]); }
        Q.push([b - d * 24, z + 1], [b - d * 5, z + 9], [b, z + 27]); y = z + 27; s = 1 - s;
      }
      var k = 0; alle('.ls').forEach(function (A) {
        alle('h2,h3', A).forEach(function (h) {
          if (h.parentNode !== A) return; var r = h.getBoundingClientRect(), t = r.top - o.top, u = r.bottom - o.top;
          if (h.tagName === 'H2') quer(u + 17, 0); else if (t - 30 > y + 60) quer(t - 30, 2 + k++ % 4);
        });
      });
      var E = alle('.sources')[0], ende = E ? E.getBoundingClientRect().top - o.top - 34 : H - 60; runter(ende - 30); var d = s ? -1 : 1, a = x[s]; Q.push([a, ende - 26], [a + d * 5, ende - 9], [a + d * 24, ende]); for (var i = 1; i < 4; i++) Q.push([a + d * (24 + i * B * .14), ende + 2.4 * Math.sin(i * 2)]);
      P = gleich(weich(Q, 10), D); P.mitte = B / 2; S.setAttribute('width', B); S.setAttribute('height', H); P.oben = o.top + scrollY;
      // zu jeder Höhe die Stelle auf dem Faden
      P.hoehe = []; var m = 0; for (var j = 0; j < P.length; j++) { m = Math.max(m, P[j][1]); P.hoehe.push(m); }
    }
    function stelle(y) { var a = 0, b = P.length - 1; while (a < b) { var m = (a + b) >> 1; if (P.hoehe[m] < y) a = m + 1; else b = m; } return a; }
    function male(n) { n = Math.min(n, P.length - 1); while (bis < n && (n - bis >= St || n === P.length - 1)) { var e = Math.min(bis + St, n), d = ''; for (var i = bis; i <= e; i++) d += (d ? 'L' : 'M') + P[i][0].toFixed(1) + ' ' + P[i][1].toFixed(1); svg('path', { d: d }, schatten); garnstueck(W, P, bis, e, 4.2); bis = e; } rest(n); }
    var R = null; function rest(n) { if (R) R.remove(); R = svg('g', {}, W); if (n > bis) garnstueck(R, P, bis, n, 4.2); }
    function ball() {
      var i = Math.min(P.length - 1, Math.max(0, Math.round(akt))), u = i / (P.length - 1), g = u > .985 ? Math.max(0, (1 - u) / .015) * .5 : 1 - .5 * u;
      var a = P[Math.max(0, i - 5)], b = P[Math.min(P.length - 1, i + 5)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n = 7 * g * (P[i][0] > P.mitte ? 1 : -1) * (b[1] - a[1]) / l;   // der Faden läuft außen am Knäuel ab
      K.style.transform = 'translate(' + (P[i][0] - n).toFixed(1) + 'px,' + (P[i][1] - (b[1] - a[1] > 4 ? 0 : 8 * g)).toFixed(1) + 'px) scale(' + g.toFixed(3) + ')'; K.firstChild.style.rotate = (akt * D / (16 * Math.max(g, .4)) * 57.3 * .7 % 360).toFixed(1) + 'deg';
    }
    function will() { ziel = Math.max(ziel, stelle(scrollY + innerHeight * .56 - P.oben)); if (scrollY + innerHeight > document.documentElement.scrollHeight - 260) ziel = P.length - 1; if (ziel - akt > 700) akt = ziel - 700; if (!laeuft) { laeuft = 1; zeit = 0; requestAnimationFrame(schritt); } }
    function schritt(t) { var dt = zeit ? Math.min(50, t - zeit) : 16; zeit = t; akt += Math.min((ziel - akt) * (1 - Math.exp(-dt / 210)), 2.2 * dt); if (ziel - akt < .6) akt = ziel; male(Math.floor(akt)); ball(); if (akt < ziel) requestAnimationFrame(schritt); else laeuft = 0; }
    function neu() { var h = P && P[Math.min(P.length - 1, Math.round(akt))][1]; plan(); W.textContent = ''; schatten.textContent = ''; R = null; bis = 0; if (h != null) { akt = ziel = stelle(h); male(akt); ball(); } if (ruhig) { K.remove(); male(P.length - 1); } else will(); }
    neu(); var w = 0, alt = L.offsetHeight + '/' + L.offsetWidth; new ResizeObserver(function () { var n = L.offsetHeight + '/' + L.offsetWidth; if (n === alt) return; alt = n; clearTimeout(w); w = setTimeout(neu, 160); }).observe(L);
    if (!ruhig) addEventListener('scroll', will, { passive: true });
  }

  // ---- Grübeln: Schleife mit umlaufendem Knäuel, Faden an den fünf Fragen
  function schleife(B) {
    var S = svg('svg', { 'aria-hidden': 'true' }); B.insertBefore(S, B.firstChild); var K = ruhig ? null : el('div', 'umlauf', B), P, li = alle('li', B), hier = 0, t0 = 0, w = 0;
    function mal() {
      var o = B.getBoundingClientRect(), Y = li.map(function (l) { return l.getBoundingClientRect().top - o.top + 24; }), a = 28, b = o.width - 15, u = o.height - 46, z = 12, Q = [], i; if (rtl) { a = o.width - 28; b = 15; } var d = b > a ? 1 : -1, y1 = Y[0] + 24;
      for (i = 0; i < 10; i++) Q.push([a + 1.6 * Math.sin(i * 1.4), y1 + (u - 34 - y1) * i / 9]); Q.push([a + d * 9, u - 9], [a + d * 34, u]); for (i = 1; i < 6; i++) Q.push([a + (b - a) * i / 6, u + 2 * Math.sin(i * 2)]); Q.push([b - d * 30, u], [b - d * 7, u - 10]);
      for (i = 0; i < 10; i++) Q.push([b + 1.8 * Math.sin(i * 1.7), u - 40 - (u - 40 - z - 30) * i / 9]); Q.push([b - d * 8, z + 8], [b - d * 32, z]); for (i = 1; i < 5; i++) Q.push([b + (a - b) * i / 5.6, z + 2 * Math.sin(i * 2.3)]); Q.push([a + d * 9, z + 6], [a + d * 1, z + 22]);
      P = gleich(weich(Q, 12), D); S.textContent = ''; var G = svg('g', { fill: 'none', stroke: '#5a3a1a', 'stroke-opacity': .16, 'stroke-width': 5, transform: 'translate(1.5 3)' }, S); svg('path', { d: 'M' + P.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join('L') }, G); garnstueck(S, P, 0, P.length - 1, 4);
      var e = P[P.length - 1]; garnstueck(S, gleich(weich([[e[0] - 10, e[1] - 9], [e[0] - 5, e[1] - 3], [e[0], e[1] + 4], [e[0] + 6, e[1] - 3], [e[0] + 12, e[1] - 8]], 8), D), 0, 99, 3.6); P.li = Y;
    }
    mal(); new ResizeObserver(function () { clearTimeout(w); w = setTimeout(mal, 120); }).observe(B); if (!K) return;
    function lauf(t) { if (!hier) return; var u = ((t - t0) / 11000) % 1, i = Math.floor(u * (P.length - 1)), p = P[i]; K.style.transform = 'translate(' + p[0].toFixed(1) + 'px,' + (p[1] - 2).toFixed(1) + 'px) rotate(' + (i * 14 % 360) + 'deg)'; var n = -1; if (i < P.length * .45) P.li.forEach(function (y, k) { if (p[1] > y - 26) n = k; }); li.forEach(function (l, k) { l.classList.toggle('an', k === n && p[1] < P.li[k] + 74); }); requestAnimationFrame(lauf); }
    new IntersectionObserver(function (E) { var a = hier; hier = E[0].isIntersecting; if (hier && !a) { t0 = t0 || performance.now(); requestAnimationFrame(lauf); } }).observe(B);
  }
  function leiter(U) {
    var S = svg('svg', { 'aria-hidden': 'true' }, U), w = 0;
    function mal() {
      var o = U.getBoundingClientRect(), x = rtl ? o.width - 31 : 31, Y = alle('li', U).map(function (l) { return l.getBoundingClientRect().top - o.top + 28; }), Q = [], i; if (rtl) S.style.width = '100%';
      for (i = 0; i < 26; i++) Q.push([x + (1.5 + 9.5 * i / 25) * Math.cos(i * .72 - 1.2), Y[0] + (1.5 + 9.5 * i / 25) * Math.sin(i * .72 - 1.2)]);
      for (i = 1; i < Y.length; i++) { var a = Y[i - 1] + 16, b = Y[i], n = Math.max(2, Math.round((b - 16 - a) / 26)); for (var k = 1; k <= n; k++) Q.push([x + 1.8 * Math.sin(k * 1.8 + i), a + (b - 16 - a) * k / n]); Q.push([x + 8, b - 3], [x + 1, b + 7], [x - 8, b - 3], [x - 1, b - 12], [x + 2, b + 3], [x, b + 14]); }
      var e = Q[Q.length - 1]; Q.push([x + 2, e[1] + 14], [x + 9, e[1] + 24]); S.textContent = ''; garnstueck(S, gleich(weich(Q, 8), D), 0, 99999, 4);
    }
    mal(); new ResizeObserver(function () { clearTimeout(w); w = setTimeout(mal, 120); }).observe(U);
  }

  // ---- Schlaf: Beim Scrollen durch die Abendroutine wird es Nacht, am Ende geht im Haus das Licht aus. Auf Seite 2 geht die Sonne auf.
  function himmel(B) {
    var R = el('div', 'szr'), Z = el('div', 'sz', R); R.setAttribute('aria-hidden', 'true'); B.insertBefore(R, B.firstChild);
    var T = [0, 1, 2, 3].map(function (n) { return el('i', 'h h' + n, Z); }), so = el('i', 'sonne', Z), mo = el('i', 'mond', Z), la = el('div', 'land', Z), ta = el('i', 'lt1', la), na = el('i', 'ln', la), fe = el('b', 'fenster', la), zz = el('span', 'zz', la), li = alle('.zt>li', B), offen = 0;
    zz.innerHTML = '<b>z</b><b>z</b><b>z</b>'; for (var i = 0; i < 9; i++) { var s = el('i', 'st4', T[3]); s.style.cssText = 'left:' + (7 + i * 37 % 88) + '%;top:' + (5 + i * 23 % 47) + '%;--d:' + (2.2 + i * .47 % 2.4) + 's'; }
    var z = function (a, b, x) { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
    function stand() {
      offen = 0; var b = B.getBoundingClientRect(); if (b.bottom < -50 || b.top > innerHeight + 50) return; var H = Z.offsetHeight, W = Z.offsetWidth, m = innerHeight * .56, p = 0, Y = li.map(function (l) { var r = l.getBoundingClientRect(); return r.top; });
      if (Y[0] < m) { p = li.length - 1; for (var i = 0; i < Y.length - 1; i++) if (Y[i + 1] >= m) { p = i + (m - Y[i]) / (Y[i + 1] - Y[i]); break; } if (Y[Y.length - 1] < m) p += Math.min(1, (m - Y[Y.length - 1]) / (li[li.length - 1].offsetHeight + innerHeight * .16)); } else p = -Math.min(1, (Y[0] - m) / m);
      T[1].style.opacity = z(.25, 1.2, p); T[2].style.opacity = z(1.35, 2.3, p); T[3].style.opacity = z(2.45, 3.6, p); na.style.opacity = z(1.5, 3.2, p); la.style.filter = 'brightness(' + (1 - .1 * z(.5, 1.6, p)).toFixed(2) + ')';
      var u = z(.15, 2.2, p), v = z(2.3, 4.2, p), lh = la.offsetHeight; so.style.transform = 'translate(' + (W * (.85 - .15 * u)).toFixed(1) + 'px,' + (47 + (H - 74 - lh * .40 - 47) * u).toFixed(1) + 'px) scale(' + (.82 + .62 * u).toFixed(3) + ')'; so.style.opacity = 1 - z(2.15, 2.45, p);
      mo.style.transform = 'translate(' + (W * (.22 + .58 * v)).toFixed(1) + 'px,' + (H - 74 - lh * .5 - (H - 74 - lh * .5 - H * .13) * Math.sin(v * 1.5708)).toFixed(1) + 'px) scale(.8)'; mo.style.opacity = z(2.3, 2.7, p);
      var aus = p > 4.86; fe.classList.toggle('an', p > 1.7 && !aus); B.classList.toggle('schlaeft', aus);
    }
    function will() { if (!offen) { offen = 1; requestAnimationFrame(stand); } } stand(); addEventListener('scroll', will, { passive: true }); addEventListener('resize', will);
  }
  function aufgang(A) {
    var Z = el('div', 'auf'), s = el('i', '', Z), offen = 0; Z.setAttribute('aria-hidden', 'true'); A.insertBefore(Z, A.firstChild); if (ruhig) return;
    function stand() { offen = 0; var r = A.getBoundingClientRect(); if (r.top > innerHeight || r.top < -700) return; var u = Math.max(0, Math.min(1, (innerHeight * .97 - r.top) / (innerHeight * .42))); s.style.transform = 'translate(0,' + (120 * (1 - u)).toFixed(1) + 'px)'; }
    function will() { if (!offen) { offen = 1; requestAnimationFrame(stand); } } stand(); addEventListener('scroll', will, { passive: true });
  }
  function sterne(N) { for (var i = 0; i < 11; i++) { var s = el('i', 'st4', N); s.setAttribute('aria-hidden', 'true'); s.style.cssText = 'left:' + (i < 7 ? 52 + i * 17 % 45 : 5 + i * 37 % 90) + '%;top:' + (i < 7 ? 12 + i * 23 % 84 : i % 2 ? 'calc(100% - 22px)' : 'calc(100% - 13px)') + (i < 7 ? 'px' : '') + ';--d:' + (2 + i * .53 % 2.6) + 's'; } }

  function los() {
    if (stil === 'schlaf') { alle('.himmel').forEach(himmel); aufgang(document.getElementById('s2')); alle('.nacht').forEach(function (n) { if (n.classList.contains('kt')) sterne(n); }); return; }
    if (stil === 'gruebeln') { alle('.schleife').forEach(schleife); alle('.leiter').forEach(leiter); faden(); }
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(los); else los();
})();
