// KopfAtlas Wegweiser für Behandelnde. Texte und Zuordnung: data/fachleute.json. Die Auswahl bleibt auf der Seite, nichts wird gespeichert oder gesendet.
(function () {
  'use strict';
  var D = window.KA_FACH, $ = function (s) { return document.querySelector(s); }, alle = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var T = [], B = [], R = '', E = $('#erg');
  function um(L, k) { var i = L.indexOf(k); if (i < 0) L.push(k); else L.splice(i, 1); }
  function stand() {
    alle('[data-t]').forEach(function (b) { var an = T.indexOf(b.dataset.t) >= 0; b.setAttribute('aria-pressed', an); b.disabled = !an && T.length >= 3; });
    alle('[data-b]').forEach(function (b) { b.setAttribute('aria-pressed', B.indexOf(b.dataset.b) >= 0); });
    alle('[data-r]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.r === R); });
    zeig();
  }
  // Rangfolge: bestes Blatt eines Themas zuerst; was zu mehreren Themen passt, rückt nach oben
  function liste() {
    var P = {};
    T.forEach(function (t) { D.themen[t][1].forEach(function (x, i) {
      var p = P[x[0]] || (P[x[0]] = { s: x[0], n: x[1], w: x[2], p: 0, i: 9, t: T.indexOf(t) }); p.p += [5, 2, 1][i]; if (i < p.i) { p.i = i; p.n = x[1]; p.w = x[2]; } }); });
    return Object.keys(P).map(function (k) { return P[k]; }).sort(function (a, b) { return b.p - a.p || a.t - b.t || a.i - b.i; }).slice(0, Math.max(3, T.length + 1));
  }
  function zeig() {
    if (!T.length || !R) { E.hidden = true; return; }
    var L = $('#wsp').value, kurz = B.indexOf('konz') >= 0 || B.indexOf('lesen') >= 0, h = '';
    if (B.indexOf('suizid') >= 0) h += '<div class="fkr"><h3>' + esc(D.krise.t) + '</h3><p>' + esc(D.krise.p) + '</p><a href="../../de/' + D.krise.b + '/">Blatt Krisenplan</a> · <a href="../' + D.krise.b + '/">Spickzettel</a></div>';
    h += liste().map(function (x, i) {
      var s = x.s, n = kurz ? D.eine[s] : x.n, da = D.da[s].indexOf(L) >= 0, l = da ? L : 'de', sp = D.spick[s], P = [];
      if (kurz) P.push([0, 'Nur eine Seite nehmen: Seite ' + n + '. Mit den Bildern anfangen, laut mitlesen.']);
      var ohne = D.ohne.indexOf(s) >= 0; if (R === 'gruppe' && ohne) P.push([1, 'Nicht in der Gruppe ausfüllen, immer einzeln.']);
      if (R === 'mit') P.push([0, 'Allein machbar? ' + D.mit[s]]);
      B.forEach(function (b) { var w = D.besonders[b] && D.besonders[b][s]; if (w) P.push([1, w]); });
      if (!da) P.push([1, 'Bisher nur auf Deutsch.' + (s === 'gefuehlsrad' ? ' Auf ' + D.sp[L] + ': Ratgeber Gefühle, Seite 2.' : s === 'gefuehlskurve' ? ' Auf ' + D.sp[L] + ': Ratgeber Gefühle, Seite 5.' : '')]);
      return '<article><div class="ko"><img src="../../assets/bilder/' + s + '-k.webp" alt="" width="960" height="672"><div>' + (i === 0 ? '<small>Zuerst</small>' : '') + '<h3>' + esc(D.titel[s]) + '</h3><p>Seite ' + n + ': ' + esc(x.w) + '</p></div></div>'
        + (P.length ? '<ul>' + P.map(function (p) { return '<li' + (p[0] ? ' class="a"' : '') + '>' + (p[0] ? D.i.a : D.i.w) + esc(p[1]) + '</li>'; }).join('') + '</ul>' : '')
        + '<nav><a href="../../' + l + '/' + s + '/#seite-' + n + '">Blatt öffnen' + (L !== 'de' && da ? '<br>(' + esc(D.sp[l]) + ')' : '') + '</a>'
        + (sp ? '<a href="../' + sp + '/#' + (R === 'gruppe' && !ohne ? 'gruppe' : 'zehn') + '">' + (R === 'gruppe' && !ohne ? 'Gruppenstunde' : 'Spickzettel') + '</a>' : '')
        + (D.text[s].indexOf(l) >= 0 ? '<a href="../../' + l + '/' + s + '/text/#s' + n + '">Handy-Ansicht</a>' : '')
        + '<a href="../../pdf/' + s + '/' + l + '.pdf" target="_blank" rel="noopener">Drucken</a></nav></article>';
    }).join('');
    $('#erg .we2').innerHTML = h; E.hidden = false;
  }
  $('.wf').addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b) return; var vorher = E.hidden;
    if (b.dataset.t) um(T, b.dataset.t); else if (b.dataset.b) um(B, b.dataset.b); else if (b.dataset.r) R = b.dataset.r; else if (b.dataset.neu) { T = []; B = []; R = ''; }
    stand();
    if (b.dataset.neu) { $('#f1').focus(); scrollTo({ top: 0 }); }
    else if (vorher && !E.hidden && b.dataset.r) $('.wf section:nth-of-type(3)').scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
  });
  $('#wsp').addEventListener('change', zeig);
  stand();
})();
