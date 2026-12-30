"""Spickzettel und Gruppenstunden als A4-PDF (Vorderseite Spickzettel, Rückseite Gruppenstunde), nur Deutsch.
Texte: data/fachleute.json. Ergebnis: pdf/fachleute/<slug>.pdf
    pip install playwright    ·    CHROME_PATH=/usr/bin/google-chrome python3 tools/spickzettel/spickzettel.py [slug …]
Danach python3 tools/build.py (Webseiten unter /fachleute/<slug>/ und Schriftprüfung)."""
import json, os, sys, html, colorsys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; D = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8')); F = json.loads((ROOT / 'data/fachleute.json').read_text(encoding='utf-8'))
e = lambda s: html.escape(str(s), quote=False)
A = ROOT.as_uri() + '/assets/'
SH = {s['slug']: s for s in D['sheets']}


def mix(hexa, p):   # p Anteil der Farbe auf Weiß
    r = [int(hexa[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02X%02X%02X' % tuple(round(255 - (255 - v) * p) for v in r)


ICON = dict(ja='<path d="M4.5 12.5l5 5L20 7"/>', acht='<path d="M12 3.5L22 20.5H2z"/><path d="M12 10v5M12 17.8v.01"/>', haus='<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-6h4v6"/>',
            welt='<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>', grp='<circle cx="8" cy="8" r="3.4"/><circle cx="17" cy="9" r="2.6"/><path d="M2 20c0-4 3-6.5 6-6.5s6 2.500 6 6.500M15 14c3.500-.5 7 1.500 7 5.500"/>',
            box='<path d="M4 8h16v12H4zM3 4h18v4H3zM10 12h4"/>', frage='<path d="M5 4h14v11h-7l-5 5v-5H5z"/><path d="M12 11.800v.01M10.200 7.600c.4-1.300 3.700-1.300 3.700.500 0 1.100-1.900 1-1.900 2.200" stroke-width="1.700"/>', weiter='<path d="M5 12h14M13 6l6 6-6 6"/>', ziel='<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.500"/><path d="M12 12v.01"/>')
ic = lambda n, w=2: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{ICON[n]}</svg>'
CSS = '''
@page{size:210mm 297mm;margin:0}*{box-sizing:border-box}body{margin:0;font:400 13.6px/1.4 "Atkinson Hyperlegible";color:#1D1B2F;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.p{position:relative;width:794px;height:1123px;overflow:hidden;background:#fff;page-break-after:always;display:flex;flex-direction:column;padding:19px 0 0}
h1,h2,h3{font-family:"Bricolage Grotesque";margin:0;line-height:1.12;letter-spacing:-.01em}ul{margin:0;padding:0;list-style:none}p{margin:0}svg{flex:none}
.k{position:relative;margin:0 19px;border-radius:22px;overflow:hidden;background:var(--c);color:#fff;min-height:142px;display:flex;align-items:center;flex:none}
.k img{position:absolute;right:0;top:0;height:100%;width:47%;object-fit:cover;object-position:var(--op,50% 45%)}.k .rand{position:absolute;left:52.500%;top:-1px;height:calc(100% + 2px);width:44px;fill:var(--c);stroke:none}
.k div{position:relative;width:54%;padding:14px 0 15px 27px}.k small{display:block;font:700 11.500px/1 "Atkinson Hyperlegible";letter-spacing:.09em;opacity:.95;margin-bottom:6px}.k h1{font-size:38px;font-weight:800}.k p{font-size:14px;line-height:1.34;margin-top:6px}
.k.g{min-height:124px}.k.g h1{font-size:32px}
.i{font-size:var(--f,14.6px);flex:1;display:flex;flex-direction:column;padding:0 38px;min-height:0}.i>*{flex:none}
h2{font-size:1.36em;font-weight:800;color:var(--c);display:flex;align-items:center;gap:8px}h2 svg{width:19px;height:19px}
.r{display:grid;gap:16px}.z{grid-template-columns:1fr 268px;margin-top:14px}
.zt li{position:relative;padding:0 0 11px 66px;min-height:36px}.zt li:not(:last-child)::before{content:"";position:absolute;left:25px;top:24px;bottom:-3px;width:3px;background:var(--t2)}
.zt i{position:absolute;left:0;top:0;width:53px;height:25px;border-radius:99px;background:var(--c);color:#fff;font:700 13px/25px "Bricolage Grotesque";text-align:center}.zt b{font:700 1.1em/1.25 "Bricolage Grotesque";display:block;margin-bottom:1px;padding-top:2px}
.kt{border-radius:16px;background:var(--t);padding:12px 15px 13px}.kt h2{font-size:1.18em;margin-bottom:6px}.kt.rot{background:#FCEBE6}.kt.rot h2{color:#A8321C}
.kt li{position:relative;padding-left:14px;margin-bottom:4px;line-height:1.34}.kt li:last-child{margin:0}.kt li::before{content:"";position:absolute;left:0;top:7.500px;width:6px;height:6px;border-radius:50%;background:var(--c)}.kt.rot li::before{background:#C8452C}
.ho{margin-top:14px}.ho h2{margin-bottom:8px}.ho div{display:grid;grid-template-columns:1fr 1.18fr;gap:0 16px;align-items:center;padding:5px 0;border-top:1.500px solid var(--t2)}.ho div:last-child{border-bottom:1.500px solid var(--t2)}
.ho q{quotes:none;font-weight:700;line-height:1.32}.ho p{position:relative;padding-left:24px;line-height:1.34}.ho p svg{position:absolute;left:0;top:1px;width:16px;height:16px;color:var(--c)}
.li{display:flex;flex-direction:column}.sa{margin:auto 0;padding:8px 10px 4px 0;font:800 1.55em/1.2 "Bricolage Grotesque";color:var(--c);text-wrap:balance}
.zw{grid-template-columns:1fr 1fr;margin-top:13px}
.be{margin-top:auto;display:grid;grid-template-columns:1fr 84px;gap:18px;align-items:end;padding-top:10px}.be h2{font-size:1.07em;margin-bottom:3px}.be li{font-size:.89em;line-height:1.36;margin-bottom:3px;color:#2f2c45}.be li em{font-style:normal;color:#5a5770}
.qr{text-align:center;font-size:10.500px;line-height:1.2}.qr svg,.qr img{width:78px;height:78px;display:block;margin:0 auto 3px}
footer{flex:none;display:flex;justify-content:space-between;gap:20px;margin:8px 38px 25px;padding-top:6px;border-top:1.500px solid #ddd8cf;font-size:11px;color:#55526a}
.mg{grid-template-columns:150px 1fr 1.18fr;margin-top:12px;gap:12px}.mg .kt{padding:9px 14px 10px;line-height:1.34;font-size:.97em}.mg h2{margin-bottom:3px;font-size:1.12em}
.bar{display:flex;gap:3px;margin:13px 0 3px;height:40px}.bar span{display:flex;flex-direction:column;justify-content:center;align-items:center;border-radius:9px;background:var(--t2);font:700 11.500px/1.1 "Bricolage Grotesque";text-align:center;overflow:hidden;color:#1D1B2F}.bar span:nth-child(even){background:var(--c);color:#fff}.bar b{font-size:15px;font-weight:800}
.sk{display:flex;justify-content:space-between;font-size:11px;color:#55526a;margin-bottom:9px}
.ab li{display:grid;grid-template-columns:30px 60px 1fr;gap:0 11px;padding:6px 0 7px;border-top:1.500px solid var(--t2)}.ab li:first-child{border:0;padding-top:3px}.ab i{width:28px;height:28px;border-radius:50%;background:var(--c);color:#fff;font:800 15px/28px "Bricolage Grotesque";text-align:center}.ab u{text-decoration:none;font-weight:700;padding-top:4px;white-space:nowrap}.ab b{font:700 1.13em/1.2 "Bricolage Grotesque";display:block;padding-top:4px;margin-bottom:1px}
.no{flex:1 1 0!important;min-height:0;margin-top:12px;display:flex;flex-direction:column;overflow:hidden}.no h2{font-size:1.05em;color:#55526a}.no div{flex:1;background:repeating-linear-gradient(#fff 0 25px,#b9b4c4 25px 26px)}
.we{margin-top:12px;font-weight:400}.we b{color:var(--c)}
'''
RAND = '<svg class="rand" viewBox="0 0 44 168" preserveAspectRatio="none"><path d="M0 0h30c12 28-14 48-6 78 7 27 20 44 6 90H0z"/></svg>'


def seiten(slug):
    s, x, g, al = SH[slug], F['spick'][slug], F['spick'][slug].get('gruppe'), F['allgemein']; c = s['band']; bild = f'{A}bilder/{slug}-w.webp'
    li = lambda L: ''.join(f'<li>{e(a)}</li>' for a in L); t = e(s['title']['de'])
    kopf = lambda k, h, p, z='': f'<header class="k{z}"><img src="{bild}">{RAND}<div><small>{k}</small><h1{" style='font-size:32px'" if len(h) > 18 and not z else ""}>{h}</h1><p>{p}</p></div></header>'
    fuss = lambda n: f'<footer><span>{e(D["brand"])} · kopfatlas.github.io/fachleute/{slug}</span><span>Für Fachpersonen. Ersetzt keine eigene Einschätzung. · Seite {n} von {2 if g else 1}</span></footer>'
    v = (f'<section class="p">{kopf("SPICKZETTEL FÜR BEHANDELNDE", t, e(x["wozu"]))}<div class="i"><div class="r z"><div class="li"><h2 style="margin-bottom:10px">{e(x.get("zeit", "In 10 Minuten"))}</h2><ul class="zt">'
         + ''.join(f'<li><i>{a}</i><b>{e(b)}</b>{e(w)}</li>' for a, b, w in x['zehn']) + f'</ul><p class="sa">„{e(x["satz"])}“</p></div><div style="display:grid;gap:11px;align-content:start"><div class="kt"><h2>{ic("ja", 2.6)}Passt gut bei</h2><ul>{li(x["passt"])}</ul></div>'
         f'<div class="kt rot"><h2>{ic("acht")}Vorsicht</h2><ul>{li(x["vorsicht"])}</ul></div></div></div>'
         f'<div class="ho"><h2>{ic("frage")}Das kommt oft vor</h2>' + ''.join(f'<div><q>{e(a)}</q><p>{ic("weiter", 2.4)}{e(b)}</p></div>' for a, b in x['hoert']) + '</div>'
         f'<div class="r zw"><div class="kt"><h2>{ic("haus")}Bis zum nächsten Mal</h2>{e(x["bis"])}</div><div class="kt"><h2>{ic("welt")}Sprache und Kultur</h2>{e(x["kultur"])}</div></div>'
         f'<div class="be"><div><h2>Was ist belegt?</h2><ul>' + ''.join(f'<li>{e(a)} <em>{e(q)}</em></li>' for a, q, _ in x['belegt']) + f'</ul></div><div class="qr"><img src="{ROOT.as_uri()}/qr/de/{slug}.svg">Blatt öffnen</div></div></div>{fuss(1)}</section>')
    A_ = g['ablauf'] if g else []; lang = [int(a.split('–')[1]) - int(a.split('–')[0]) for a, *_ in A_]
    r = '' if not g else (f'<section class="p">{kopf(f"GRUPPENSTUNDE · 50 MIN. · {t.upper()}", e(g["titel"]), e(g["ziel"]), " g")}<div class="i"><div class="r mg"><div class="kt"><h2>{ic("grp")}Gruppe</h2>{e(g["groesse"])}</div><div class="kt"><h2>{ic("box")}Material</h2>{e(" · ".join(g["material"]))}</div><div class="kt"><h2>{ic("frage")}Zu Beginn sagen</h2>{e(" ".join(al["regeln"]))}</div></div>'
         f'<div class="bar">' + ''.join(f'<span style="flex:{n}"><b>{i}</b>{e(b) if n >= 7 and len(b) <= n * 1.45 else ""}</span>' for i, (n, (_, b, _)) in enumerate(zip(lang, A_), 1)) + '</div><div class="sk"><span>0 Min.</span><span>50 Min.</span></div><ul class="ab">'
         + ''.join(f'<li><i>{i}</i><u>{a}</u><div><b>{e(b)}</b>{e(w)}</div></li>' for i, (a, b, w) in enumerate(A_, 1)) + '</ul>'
         f'<div class="r zw"><div class="kt"><h2>{ic("frage")}Fragen für die Runde</h2><ul>{li(g["fragen"])}</ul></div><div class="kt rot"><h2>{ic("acht")}Worauf achten</h2><ul>{li(g["achten"])}</ul></div></div>'
         f'<p class="we"><b>So geht es weiter:</b> {e(re.sub("^Folgestunde: ", "", g["weiter"]))}</p>'
         f'<div class="no"><h2>Notizen</h2><div></div></div></div>{fuss(2)}</section>')
    return f'<!doctype html><html lang="de"><meta charset="utf-8"><title>{D["brand"]}: Spickzettel {t}</title><link rel="stylesheet" href="{A}style.css"><style>{CSS}:root{{--c:{c};--t:{mix(c, .09)};--t2:{mix(c, .22)}}}</style><body style="display:block;min-height:0">{v}{r}</body></html>'


FUELLEN = '''()=>document.querySelectorAll('.p').forEach(p=>{const i=p.querySelector('.i'), f=p.querySelector('footer'), n=p.querySelector('.no'), q=p.querySelector('.be');   // größte Schrift, die auf die Seite passt
 for(let s=14.8;s>=13.2;s-=.1){i.style.setProperty('--f',s+'px'); const u=f.getBoundingClientRect().top-8, k=[...i.children].filter(x=>x!==n), b=Math.max(...k.map(x=>x.getBoundingClientRect().bottom)), l=q?q.getBoundingClientRect().top-q.previousElementSibling.getBoundingClientRect().bottom:u-b; if(b<=u+.5&&l>=4){p.dataset.f=s.toFixed(1); if(n)n.style.visibility=l<64?'hidden':''; break}}})'''
PRUEF = '''()=>[...document.querySelectorAll('.p')].map(p=>{const f=p.querySelector('footer').getBoundingClientRect().top, i=p.querySelector('.i'), k=[...i.children].filter(x=>!x.matches('.no')), b=Math.max(...k.map(x=>x.getBoundingClientRect().bottom));
 const o=[...p.querySelectorAll('*')].filter(x=>x.scrollWidth>x.clientWidth+2&&getComputedStyle(x).overflow!='visible'&&!x.matches('.no,.no *,.p,.k')).map(x=>x.className||x.tagName); const n=p.querySelector('.no'); const q=p.querySelector('.be'), v=q&&q.previousElementSibling; return [Math.round(f-b)-8, q?Math.round(q.getBoundingClientRect().top-v.getBoundingClientRect().bottom):Math.round(n.clientHeight), o.join(), p.dataset.f||'PASST NICHT']})'''


def main():
    from playwright.sync_api import sync_playwright
    Z = ROOT / 'pdf/fachleute'; Z.mkdir(parents=True, exist_ok=True); W = sys.argv[1:] or list(F['spick']); tmp = Path('/tmp/spickzettel'); tmp.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_PATH', '/usr/bin/google-chrome')); g = b.new_page(viewport=dict(width=794, height=1123))
        for s in W:
            h = tmp / f'{s}.html'; h.write_text(seiten(s), encoding='utf-8'); g.goto(h.as_uri()); g.evaluate('document.fonts.ready'); g.wait_for_timeout(120); g.evaluate(FUELLEN)
            P = g.evaluate(PRUEF); print(f'{s:16} frei vorne {P[0]} · hinten {P[1] if len(P) > 1 else "keine Gruppenstunde"}'); g.pdf(path=str(Z / f'{s}.pdf'), prefer_css_page_size=True, print_background=True)
        b.close()


if __name__ == '__main__':
    main()
