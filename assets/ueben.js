// KopfAtlas Üben: vier begleitete Übungen (Atmen, Muskeln, Atem-Anker, 5-4-3-2-1). Es wird nichts gespeichert und nichts gesendet.
// Texte: data/ueben.json -> window.KA_UEBEN. Adresse: …/ueben/#atmen, #muskeln, #anker, #sinne
(function () {
  'use strict';
  var T = window.KA_UEBEN, $ = function (s) { return document.querySelector(s); }, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
  var RTL = document.documentElement.dir === 'rtl', LANG = document.documentElement.lang, B = new URL('ueben/', document.currentScript.src).href;
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var fuell = function (s, o) { return s.replace(/\{(\w)\}/g, function (_, k) { return o[k]; }); };
  // Lage der Körperbereiche auf koerper.svg: Mitte x, y und Breite in %, Höhe/Breite
  var ORT = [[[18.6, 72.6, 27, 1], [81.4, 72.6, 27, 1]], [[17, 60, 25, 1.9], [83, 60, 25, 1.9]], [[29, 47.5, 32, 1], [71, 47.5, 32, 1]], [[50, 25, 76, .86]], [[50, 66, 52, .9]], [[50, 87, 54, 1.05]]];
  var A = { atmen: { bg: '#FBE3A6', fg: '#1B2A5A' }, muskeln: { bg: '#DCEFE8', fg: '#1F4A35' }, anker: { bg: '#EAD8B4', fg: '#3B2A18' }, sinne: { bg: '#2C7F97', fg: '#fff' } };
  var akt = null, W = {}, raf = 0, ton = true, ac = null, wach = null, alt = document.title;

  // ---- Stimme: fertige Aufnahmen aus assets/ueben/stimme/<sprache>/ (Texte: data/stimme.json, erzeugt mit tools/stimme). Gibt es keine, laufen nur die Töne.
  var ST = T.stimme, va = ST ? new Audio() : null, vName = '', vVoll = false; if (va) { va.preload = 'auto'; va.onended = function () { vVoll = true; }; }
  var vUrl = function (n) { return B + 'stimme/' + LANG + '/' + n + '.mp3?v=' + ST; };
  function sprich(n) { if (!va || W.ansage !== 'stimme' || n === vName) return; vName = n; vVoll = false; va.muted = !ton; va.src = vUrl(n); va.play().catch(function () { }); }
  function schweig(aus) { if (!va || !vName) return; if (aus) va.pause(); else if (!vVoll) va.play().catch(function () { }); }
  function klang(f, d, v) {
    if (!ton || !ac) return;
    [[1, 1], [2.01, .35], [2.99, .12]].forEach(function (p) { var o = ac.createOscillator(), n = ac.createGain(), t = ac.currentTime; o.frequency.value = f * p[0]; n.gain.setValueAtTime(0, t); n.gain.linearRampToValueAtTime(v * p[1], t + .02); n.gain.exponentialRampToValueAtTime(.0001, t + d / p[0]); o.connect(n).connect(ac.destination); o.start(); o.stop(t + d); });
  }
  var uhr = function (s) { return Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0'); };
  function sag(h, p, z) { var a = $('#uwo h2'); if (a.textContent !== h) a.textContent = h; $('#uwo p').textContent = p || ''; $('#uz').textContent = z || ''; }

  // ---- Auswahl und Start
  function wahl() {
    var m = function (n) { return fuell(T.min, { n: n }); };
    return {
      atmen: [['dauer', T.dauer, [[60, m(1)], [180, m(3)], [300, m(5)], [600, m(10)]], 180], ['tempo', T.tempo, [['4-6', T.atmen.t46], ['3-5', T.atmen.t35]], '4-6'], ['tempo', T.atmen.geuebt, [['5-7', T.atmen.t57], ['6-9', T.atmen.t69]], null, T.atmen.laenger]],
      muskeln: [['bereiche', T.bereiche, [['kurz', T.muskeln.kurz], ['lang', T.muskeln.lang]], 'kurz']].concat(ST ? [['ansage', T.ansage, [['stimme', T.muskeln.stimme], ['toene', T.muskeln.toene]], 'stimme']] : []),
      anker: [['dauer', T.dauer, [[60, m(1)], [300, m(5)], [600, m(10)]], 300]], sinne: []
    }[akt];
  }
  function info(id) {
    var x = T[id], w; stopp(); akt = id; w = wahl(); W = {}; w.forEach(function (o) { if (o[3] !== null) W[o[0]] = o[3]; });
    var u = $('#u'); u.hidden = false; u.style.setProperty('--bg', A[id].bg); u.style.setProperty('--fg', A[id].fg); document.documentElement.style.overflow = 'hidden'; document.title = x.t + ' – KopfAtlas';
    $('#ul').hidden = true; var n = $('#ui'); n.hidden = false; u.scrollTop = 0;
    n.innerHTML = '<h2 tabindex="-1">' + esc(x.t) + '</h2><ul>' + x.x.concat(id === 'muskeln' ? [T.muskeln.toni] : []).map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' +
      w.map(function (o) { return '<div><b>' + esc(o[1]) + '</b><div class="uw">' + o[2].map(function (q) { return '<button class="up" type="button" data-w="' + o[0] + '" data-v="' + q[0] + '" aria-pressed="' + (q[0] === o[3]) + '">' + esc(q[1]) + '</button>'; }).join('') + '</div>' + (o[4] ? '<small>' + esc(o[4]) + '</small>' : '') + '</div>'; }).join('') +
      '<div class="uh">' + esc(x.hin) + '</div>' + (id === 'atmen' || id === 'muskeln' ? '<div class="uh">' + esc(T.panik) + '</div>' : '') +
      '<button class="ulos" type="button">' + esc(T.los) + '</button><small>' + esc(T.vom[id]) + '</small>';
    n.firstChild.focus({ preventScroll: true });
  }
  $('#ui').onclick = function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.w) { var v = b.dataset.v; W[b.dataset.w] = /^\d+$/.test(v) ? +v : v; Array.prototype.forEach.call(document.querySelectorAll('#ui [data-w=' + b.dataset.w + ']'), function (c) { c.setAttribute('aria-pressed', c === b); }); return; }
    if (b.dataset.ende) { heim(); return; }
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); ac.resume(); } catch (f) { }
    start(); if (akt === 'muskeln') sprich('an');   // erster Satz direkt im Tippen, sonst sperren iPhones den Ton
  };
  function weg() { stopp(); akt = null; $('#u').hidden = true; document.documentElement.style.overflow = ''; document.title = alt; }
  var vonHier = false;
  function heim() { if (vonHier) { vonHier = false; history.back(); } else { history.replaceState(null, '', location.pathname + location.search); weg(); } }
  $('#uzu').onclick = function () { if ($('#ul').hidden) heim(); else info(akt); };
  $('#uto').onclick = function () { ton = !ton; this.textContent = T.ton[ton ? 0 : 1]; this.setAttribute('aria-pressed', ton); if (va) va.muted = !ton; };
  addEventListener('keydown', function (e) { if (e.key === 'Escape' && akt) $('#uzu').click(); });
  function stopp() { cancelAnimationFrame(raf); raf = 0; if (va) { va.pause(); vName = ''; } if (wach) { wach.release().catch(function () { }); wach = null; } }
  function fertig(extra) {
    stopp(); klang(528, 3.5, .16); $('#ul').hidden = true; var n = $('#ui'); n.hidden = false; $('#u').scrollTop = 0;
    n.innerHTML = '<img src="' + B + 'froh.webp" alt="" width="280" height="260"><h2 tabindex="-1">' + esc(T.fertig) + '</h2><p>' + esc(extra || T.f1) + '</p><div class="uh">' + esc(T.f2) + '</div><button class="ulos" type="button">' + esc(T.noch) + '</button><button class="up" type="button" data-ende="1">' + esc(T.andere) + '</button>';
    n.children[1].focus({ preventScroll: true });
  }
  // Gemeinsame Uhr mit Pause: bild(t) läuft je Einzelbild, t = vergangene Sekunden
  function lauf(gesamt, bild, ende) {
    var vor = performance.now(), t = 0, p = false, r = document.createElement('span'), b = document.createElement('button'); r.className = 'ur'; b.className = 'up'; b.type = 'button'; b.id = 'upa'; b.textContent = T.pause[0]; $('#uf').append(r, b);
    b.onclick = function () { p = !p; b.textContent = T.pause[p ? 1 : 0]; schweig(p); };
    (function f(j) { var d = Math.max(0, (j - vor) / 1000); vor = j; if (!p) t += d; if (t >= gesamt) { ende(); return; } r.textContent = fuell(T.rest, { t: uhr(Math.ceil(gesamt - t)) }); bild(t); raf = requestAnimationFrame(f); })(vor);
  }
  function start() {
    stopp(); $('#ui').hidden = true; $('#ul').hidden = false; $('#ub').innerHTML = ''; $('#ub').style.background = ''; $('#uf').innerHTML = ''; sag(''); $('#u').scrollTop = 0;
    if (navigator.wakeLock) navigator.wakeLock.request('screen').then(function (w) { if (raf || (akt === 'sinne' && !$('#ul').hidden)) wach = w; else w.release(); }).catch(function () { });
    ({ atmen: atmen, muskeln: muskeln, anker: anker, sinne: sinne })[akt]();
  }

  function atmen() {
    var z = W.tempo.split('-').map(Number), ein = z[0], aus = z[1], G = ein + aus, D = Math.ceil(W.dauer / G) * G, cv = document.createElement('canvas'), c = cv.getContext('2d'), fig = new Image(), phase = -1; fig.src = B + 'ruhig.webp'; $('#ub').append(cv);
    var h = function (t) { var q = ((t % G) + G) % G; return q < ein ? (1 - Math.cos(Math.PI * q / ein)) / 2 : (1 + Math.cos(Math.PI * (q - ein) / aus)) / 2; };
    lauf(D, function (t) {
      var w = cv.clientWidth, H = cv.clientHeight, r = Math.min(2, devicePixelRatio || 1), x, g; if (cv.width !== Math.round(w * r) || cv.height !== Math.round(H * r)) { cv.width = Math.round(w * r); cv.height = Math.round(H * r); }
      c.setTransform(r, 0, 0, r, 0, 0); c.clearRect(0, 0, w, H);
      var o = Math.min(120, H * .42), sp = Math.max(38, w / 15), dr = RTL ? -1 : 1, x0 = w * (RTL ? .58 : .42), y = function (v) { return H * .86 - (H * .86 - o) * v; }, at = function (x) { return y(still ? h(t) : h(t + dr * (x - x0) / sp)); };   // Arabisch: Welle läuft von rechts nach links
      c.beginPath(); c.moveTo(0, H); for (x = 0; x <= w + 6; x += 6) c.lineTo(x, at(x)); c.lineTo(w, H); c.closePath(); g = c.createLinearGradient(0, o, 0, H); g.addColorStop(0, '#5cc3b8'); g.addColorStop(.55, '#1f8a9b'); g.addColorStop(1, '#1c3f7c'); c.fillStyle = g; c.fill();
      c.beginPath(); for (x = -6; x <= w + 6; x += 6) c.lineTo(x, at(x)); c.lineWidth = 9; c.strokeStyle = '#fff'; c.stroke(); c.lineWidth = 5; c.strokeStyle = '#1B2A5A'; c.stroke();
      var n = 132, k = still ? 0 : Math.atan((at(x0 + 14) - at(x0 - 14)) / 28) * .5; c.save(); c.translate(x0, y(h(t))); c.rotate(k); if (fig.complete && fig.naturalWidth) c.drawImage(fig, -n / 2, -n * .70, n, n * .93); c.restore();
      var q = t % G, e = q < ein; if (+e !== phase) { phase = +e; klang(e ? 396 : 297, 1.6, .09); } sag(e ? T.atmen.ein : T.atmen.aus, e ? T.atmen.einp : T.atmen.ausp, String(Math.floor(e ? q : q - ein) + 1));
    }, function () { fertig(); });
  }

  // Jeder Bereich zweimal, wie auf dem Blatt Stress, Seite 5: 5 Sekunden anspannen, 30 Sekunden loslassen
  function muskeln() {
    var M = T.muskeln, S = [[20, M.an, M.anp, -1, 0, 'an']];
    (W.bereiche === 'kurz' ? [0, 2, 3] : [0, 1, 2, 3, 4, 5]).forEach(function (n) {
      var b = M.b[n], p = fuell(M.spannp, { x: b[1] });
      S.push([11, fuell(M.gleich, { x: b[0] }), b[1] + '.', n, 0, n + '-gleich'], [5, M.spann, p, n, 1, n + '-spann'], [30, M.lass, M.lassp, n, 2, n + '-los'], [5, M.noch, p, n, 1, n + '-noch'], [30, M.lass, M.lassp, n, 2, n + '-ruhe']);
    });
    S.push([20, M.zur, M.zurp, -1, 0, 'zur']);
    if (va && W.ansage === 'stimme') S.forEach(function (s) { fetch(vUrl(s[5])).catch(function () { }); });   // vorladen, damit nichts stockt
    $('#ub').innerHTML = '<div class="uk"><img src="' + B + 'koerper.svg" alt="" width="140" height="300"><span></span></div>';
    var k = $('.uk'), letzt = -1, G = S.reduce(function (a, s) { return a + s[0]; }, 0);
    lauf(G, function (t) {
      var i = 0, a = 0; while (t >= a + S[i][0]) a += S[i++][0]; var s = S[i];
      if (i !== letzt) { letzt = i; k.classList.toggle('lo', s[4] !== 1); k.lastChild.innerHTML = s[3] < 0 ? '' : ORT[s[3]].map(function (m) { return '<i style="left:' + m[0] + '%;top:' + m[1] + '%;width:' + m[2] + '%;aspect-ratio:1/' + m[3] + '"></i>'; }).join(''); if (s[4] === 1) klang(587, 1.4, .16); if (s[4] === 2) klang(262, 3, .18); sprich(s[5]); }
      sag(s[1], s[2], String(Math.ceil(a + s[0] - t)));
    }, function () { fertig(); });
  }

  function anker() {
    var K = T.anker, n = 0, to = 0; $('#ub').innerHTML = '<div class="us"></div>'; sag(K.run, K.runp); klang(432, 2.6, .16);
    var b = document.createElement('button'); b.className = 'up'; b.type = 'button'; b.style.cssText = 'background:#F2B200;min-height:58px;flex:1 1 100%;max-width:440px'; b.textContent = K.knopf; $('#uf').append(b);
    lauf(W.dauer, function () { }, function () { fertig(n ? fuell(K.endn, { n: n }) : K.end0); });
    b.onclick = function () {
      n++; var F = ['#6d8a72', '#b5714f', '#5c6570', '#a88f6a', '#7d8f98'], s = document.createElement('span'), a = n * 2.4, r = 9 + Math.sqrt(n) * 7.5; s.className = 'ust';
      s.style.cssText = '--d:' + (30 + n * 17 % 22) + 'px;--r:' + (n * 47 % 70 - 35) + 'deg;--f:' + F[n % 5] + ';left:' + (50 + Math.cos(a) * Math.min(42, r)) + '%;top:' + (50 + Math.sin(a) * Math.min(38, r)) + '%'; $('.us').append(s); klang(620, .8, .07);
      sag(K.bem, K.bemp); clearTimeout(to); to = setTimeout(function () { if (akt === 'anker' && !$('#ul').hidden) sag(K.run, K.runp); }, 4200);
    };
  }

  function sinne() {
    var N = T.sinne, i = 0, w = document.createElement('button'); $('#ub').style.background = 'url(' + B + 'see.webp) center/cover';
    w.className = 'up'; w.type = 'button'; w.style.minWidth = '180px'; w.textContent = N.weiter; $('#uf').append(w); w.onclick = function () { if (++i < 5) zeig(); else fertig(N.end); };
    function zeig() {
      var n = 5 - i, da = 0, hier = i, h = ''; sag(N.s[i][0], N.s[i][1]); for (var k = 1; k <= n; k++) h += '<button type="button" aria-pressed="false">' + k + '</button>'; $('#ub').innerHTML = '<div class="upk">' + h + '</div>';
      $('.upk').onclick = function (e) { var b = e.target.closest('button'); if (!b || b.classList.contains('an')) return; b.classList.add('an'); b.setAttribute('aria-pressed', 'true'); klang(380 + da * 50, .9, .08); if (++da === n) setTimeout(function () { if (i !== hier || $('#ul').hidden || !b.isConnected) return; w.click(); }, 700); };
    }
    zeig();
  }

  function adresse() { var h = location.hash.slice(1); if (A[h]) { if (akt !== h) info(h); } else if (akt) weg(); }
  document.addEventListener('click', function (e) { var a = e.target.closest('.uel a'); if (a) vonHier = true; });
  addEventListener('hashchange', adresse); adresse();
})();
