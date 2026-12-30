// KopfAtlas Wegweiser „Was passt zu mir?“. Texte und Zuordnung: data/wegweiser.json. Die Auswahl bleibt auf der Seite, nichts wird gespeichert oder gesendet.
(function () {
  'use strict';
  var D = window.KA_WEG, $ = function (s) { return document.querySelector(s); }, W = $('.wg'), wahl = [];
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var O = Array.prototype.slice.call(document.querySelectorAll('.wo button'));
  function hin(el) { el.focus({ preventScroll: true }); var r = el.getBoundingClientRect(); scrollTo({ top: Math.max(0, scrollY + r.top - 18), behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); }
  function stand() {
    O.forEach(function (b) { var an = wahl.indexOf(b.dataset.o) >= 0; b.setAttribute('aria-pressed', an); b.disabled = !an && wahl.length >= 3 && b.dataset.o !== 'krise'; });
    $('#wkr').hidden = wahl.indexOf('krise') < 0; $('.wz').hidden = !wahl.length || !$('#wkr').hidden; $('#w3').hidden = true;
  }
  W.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.o) {
      var o = b.dataset.o, i = wahl.indexOf(o), leer = !wahl.length; if (i >= 0) wahl.splice(i, 1); else if (o === 'krise') wahl = ['krise']; else { wahl = wahl.filter(function (x) { return x !== 'krise'; }); wahl.push(o); }
      stand(); if (o === 'krise' && i < 0) hin($('#wkr h2')); else if (leer && wahl.length) $('.wz').scrollIntoView({ block: 'nearest' });
    } else if (b.classList.contains('wz')) zeig(); else if (b.dataset.neu) { wahl = []; stand(); hin($('#w1 h2')); }
  });
  function zeig() {
    var da = {}, h = '', ueb = [];
    wahl.forEach(function (w) { D.z[w].b.forEach(function (x) {
      var s = D.s[x[0]]; if (!s) return; if (da[x[0]]) return; da[x[0]] = 1;
      h += '<a href="../' + x[0] + '/#seite-' + x[1] + '"><img src="../../assets/bilder/' + x[0] + '-k.webp" alt="" width="960" height="672"><h3>' + esc(s) + '</h3><p>' + esc(D.t.w2) + '</p><b>' + D.pfeil + esc(D.t.auf) + '</b></a>';
    }); if (D.z[w].u && ueb.indexOf(D.z[w].u) < 0) ueb.push(D.z[w].u); });
    $('#w3 .we').innerHTML = h; $('#wu').hidden = !ueb.length;
    $('#wu .quer').innerHTML = ueb.map(function (u) { return '<a class="t" href="../ueben/#' + u + '"><span><img src="../../assets/' + D.u[u][1] + '" alt="" width="960" height="672"></span><h3>' + esc(D.u[u][0]) + '</h3></a>'; }).join('');
    $('#w3').hidden = false; hin($('#w3 h2'));
  }
  stand();
})();
