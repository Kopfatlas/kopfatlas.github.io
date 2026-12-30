#!/usr/bin/env python3
"""Baut die statische Website von KopfAtlas aus data/site.json.

PDFs liegen unter  pdf/<slug>/<sprache>.pdf   (z. B. pdf/schlaf/de.pdf)
Aufruf:            python3 tools/build.py
Erzeugt:           index.html, <sprache>/index.html, <sprache>/<slug>/index.html,
                   Seitenbilder seiten/<slug>/<sprache>-<n>.webp und QR-Codes qr/<sprache>/<slug>.svg/.png
"""
import hashlib, html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
BASE = D["base_url"].rstrip("/")
LANGS = D["languages"]
L = {l["code"]: l for l in LANGS}
UI = D["ui"]
SHEETS = D["sheets"]
PALETTE = ["#F2B200", "#F07F2D", "#CC4A2E", "#BE3A72", "#6A4BA6", "#262F6E"]
e = html.escape

ICONS = {
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/><path d="M17 3.5v3M15.5 5h3"/>',
    "line": '<path d="M3 17l4-6 4 3 4-8 6 9"/><circle cx="7" cy="11" r="1.4"/><circle cx="15" cy="6" r="1.4"/>',
    "spiral": '<path d="M12.5 12.5a1 1 0 1 1-1-1 2.5 2.5 0 0 1 2.5 2.5 4 4 0 0 1-4 4 5.5 5.5 0 0 1-5.5-5.5A7 7 0 0 1 11.5 5.5a8.5 8.5 0 0 1 8.5 8.5"/>',
    "anchor": '<circle cx="12" cy="5" r="2"/><path d="M12 7v14M8.5 10.5h7M4.5 13.5a7.5 7.5 0 0 0 15 0"/><path d="M3 15l1.5-1.5L6 15M18 15l1.5-1.5L21 15"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/><path d="M3 8.5a9 9 0 0 1 2.5-4.5M21 8.5A9 9 0 0 0 18.5 4"/>',
    "pulse": '<path d="M3 12h4l2-5 4 10 2-5h6"/>',
    "palette": '<path d="M12 3a9 9 0 1 0 0 18c1.2 0 1.8-.9 1.4-1.9-.4-1 .2-2.1 1.3-2.1H17a4 4 0 0 0 4-4c0-5-4-10-9-10z"/><circle cx="7.5" cy="11" r="1.2"/><circle cx="10" cy="7" r="1.2"/><circle cx="15" cy="7.5" r="1.2"/>',
    "gauge": '<path d="M4.5 17a8 8 0 1 1 15 0"/><path d="M12 16l4.5-5"/><circle cx="12" cy="16.5" r="1.6"/><path d="M7.5 9.5l1 1M12 6v1.4M16.5 9.5l-1 1"/>',
    "sprout": '<path d="M6.5 15h11l-1.4 6H7.9z"/><path d="M12 15V8"/><path d="M12 10.5C12 7 9.5 4.8 5.5 4.8c0 3.7 2.6 5.7 6.5 5.7zM12 8c0-3 2.2-5 6-5 0 3.3-2.3 5-6 5z"/>',
    "tasse": '<path d="M4 9.5h12.5v4.2a5.3 5.3 0 0 1-5.3 5.3H9.3A5.3 5.3 0 0 1 4 13.700z"/><path d="M16.500 11h1.800a2.500 2.500 0 0 1 0 5H16"/><path d="M4 21.500h13"/><path d="M8 6.500c-1-1.300 1-2.200 0-3.700M12.300 6.500c-1-1.300 1-2.200 0-3.700"/>',
    "schrank": '<rect x="3.5" y="5.5" width="17" height="14" rx="1.2"/><path d="M12 5.5v14M5 5.5L12 3l7 2.5M10 11.6v1.8M14 11.6v1.8M6 19.5v2M18 19.5v2"/>',
    "treppe": '<path d="M3 20.5h4.5v-4H12v-4h4.5v-4H21"/><path d="M4 12.5L17 3.5"/><path d="M6 11.1v3.4M11 7.7v3.3M16 4.3v2.7"/>',
    "mosaik": '<rect x="3.5" y="3.5" width="7.4" height="7.4" rx="1.6"/><rect x="13.4" y="3.5" width="7.1" height="7.1" rx="1.6"/><rect x="3.5" y="13.4" width="7.1" height="7.1" rx="1.6"/><path d="M15 13.6l5.6 1.2-1 5.8-6-1.2z" fill="currentColor"/>',
    "wheel": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.6"/><path d="M12 3v6.4M12 14.6V21M3 12h6.4M14.6 12H21M5.6 5.6l4.5 4.5M13.9 13.9l4.5 4.5M18.4 5.6l-4.5 4.5M10.1 13.9l-4.5 4.5"/>',
    "wave": '<path d="M2.5 15.5c3.5 0 4.5-8 9-8s5.5 8 10 8"/><path d="M3 19.5c2 0 2-1.2 4.5-1.2s2.5 1.2 4.5 1.2 2-1.2 4.5-1.2 2.5 1.2 4.5 1.2"/><circle cx="11.5" cy="4" r="1.5"/>',
    "breath": '<circle cx="12" cy="12" r="2.5"/><path d="M12 4a8 8 0 1 1-8 8"/><path d="M4 8.5V12h3.5"/>',
}
UI_ICONS = {
    "view": '<path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v7H7z"/>',
    "download": '<path d="M12 3v12M7 10l5 5 5-5M4 20h16"/>',
    "share": '<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/>',
    "globe": '<path d="M5 8l6 6M4 14l6-6 2-3M2 5h12M7 2h1M22 22l-5-10-5 10M14 18h6"/>',
    "arrow": '<path d="M9 5l7 7-7 7"/>',
    "off": '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M12 6.5v7M9 11l3 3 3-3M10.5 18.5h3"/>', "ok": '<path d="M4.5 12.5l5 5L20 7"/>',
    "lupe": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21M10.5 7.8v5.4M7.8 10.5h5.4"/>',
    "zu": '<path d="M6 6l12 12M18 6L6 18"/>', "minus": '<path d="M5 12h14"/>', "plus": '<path d="M5 12h14M12 5v14"/>',
    "back": '<path d="M15 5l-7 7 7 7"/>',
}


def svg(path, sw=1.8):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>')


LOGO = (ROOT / 'assets/favicon.svg').read_text().replace(' xmlns="http://www.w3.org/2000/svg"', ' aria-hidden="true"')


def has_pdf(slug, lang):
    return (ROOT / "pdf" / slug / f"{lang}.pdf").exists()


# Kurzer Stempel, damit Handys nach einem Update nicht altes Aussehen zeigen
VERSION = hashlib.sha1((ROOT / 'assets/style.css').read_bytes() + (ROOT / 'assets/app.js').read_bytes()).hexdigest()[:8]


def stempel(*dateien):
    return hashlib.sha1(b"".join((ROOT / f).read_bytes() for f in dateien)).hexdigest()[:8]


def page(lang, title, body, depth, desc="", extra="", bild="karte", pfad="", kopf="", fuss="", blatt="", hinweis=False, stand=""):
    """depth = Anzahl Ordnerebenen unter der Wurzel (für relative Pfade). kopf = Vollbreite über dem Inhalt, fuss = Leiste ganz unten."""
    up = "../" * depth
    l = L.get(lang, L["de"])
    ui = UI.get(lang, UI["de"])
    bar = "".join(f'<i style="background:{c}"></i>' for c in PALETTE)
    ziel = lambda c: f"{up}{c}/" + (f"{blatt}/" if blatt and not (blatt.endswith("/text") and not lesen_da(blatt[:-5], c)) else f"{blatt[:-5]}/" if blatt else "")   # andere Sprache: gleiches Blatt
    menue = "".join(f'<a href="{ziel(x["code"])}" lang="{x["code"]}" dir="{x["dir"]}"{" aria-current=page" if x["code"] == lang else ""}>{e(x["name"])}</a>' for x in LANGS)
    # Kleiner Hinweis neben dem Sprachknopf: app.js zeigt ihn nur, wenn das Gerät eine andere Sprache hat als die Seite
    tipp = "".join(f'<a class="tipp" lang="{x["code"]}" href="{ziel(x["code"])}" aria-label="{e(UI[x["code"]]["read_in"])}" hidden>{e(x["name"])}</a>' for x in LANGS if x["code"] != lang) if hinweis else ""
    lang_link = f'<div class="spr">{tipp}<details><summary class="pill" aria-label="{e(ui["other_lang"])}">{svg(UI_ICONS["globe"])}<span>{e(l["name"])}</span></summary><nav>{menue}</nav></details></div>'
    d = e(desc or ui["intro"])
    return f"""<!doctype html>
<html lang="{lang}" dir="{l['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{d}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{d}"><meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/{pfad}"><meta property="og:image" content="{BASE}/assets/bilder/{bild}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="628">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F2B200">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}assets/style.css?v={VERSION}">
</head>
<body>
<div class="bar">{bar}</div>
<header class="top wrap"><a class="brand" href="{up}{lang}/">{LOGO}{e(D['brand'])}</a>{lang_link}</header>
<main>
{kopf}
<div class="wrap">
{body}
</div>
</main>
{hilfe(ui)}
<footer class="wrap"><div>{e(ui['free'])}</div><div class="stand"><span>{e(ui['stand'])}: <bdi>{e(stand or D['stand'])}</bdi></span> <a class="fehler" href="{up}impressum/">{e(ui['fehler'])}</a></div><nav><a href="{up}fachleute/"><b>{e(ui['pro'])}</b></a><a href="{up}impressum/">{e(ui['imprint'])}</a><a href="{up}datenschutz/">{e(ui['privacy'])}</a></nav></footer>
{fuss}
<div class="toast" role="status" aria-live="polite"></div>
<script src="{up}assets/app.js?v={VERSION}" defer></script>{extra}
</body>
</html>
"""


def nummern(ui):
    """Krisennummern. Vor Änderungen immer bei den Anbietern prüfen (zuletzt 23.12.2026)."""
    N = [("112", "112", ui["h_112"]), ("116123", "116 123", ui["h_ts"]), ("116117", "116 117", ui["h_med"])] + ([ui["h_mehr"]] if ui["h_mehr"] else [])
    if ui["h_mehr"]:
        N.insert(1, N.pop())   # Hilfe in der eigenen Sprache gleich nach dem Notruf
    return "".join(f'<a href="tel:{n}"{" class=rot" if n == "112" else " class=weit" if len(n) > 6 else ""}><b dir="ltr">{e(z)}</b><span>{e(x)}</span></a>' for n, z, x in N)


def hilfe(ui):
    """Krisennummern auf jeder Seite"""
    return f'<aside class="hilfe"><div class="wrap"><h2>{e(ui["h_t"])}<small>{e(ui["h_wo"])}</small></h2><div>{nummern(ui)}</div></div></aside>'


def write(rel, content):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def tile(s, lang, href, ui, up, faul=True):
    soon = not has_pdf(s["slug"], lang)
    badge = f'<em class="badge">{e(ui["soon"])}</em>' if soon else ""
    return (f'<a class="t{" soon" if soon else ""}" href="{href}"><span><img src="{up}assets/bilder/{s["slug"]}-k.webp" alt="" width="960" height="672"{" loading=lazy" if faul else ""}></span>'
            f'<h3>{e(s["title"][lang])}</h3><p>{e(s["desc"][lang])}</p>{badge}</a>')


def build_lang(lang, start=False):
    """start=True: dieselbe Übersicht als Startseite unter der Hauptadresse"""
    up, hier = ("", f"{lang}/") if start else ("../", "")
    ui = UI[lang]
    # verfügbare zuerst
    order = sorted(SHEETS, key=lambda s: not has_pdf(s["slug"], lang))
    tiles = "".join(tile(s, lang, f'{hier}{s["slug"]}/', ui, up, i > 3) for i, s in enumerate(order))
    url = f"{BASE}/{lang}/"
    kopf = (f'<div class="kopf"><div class="wrap"><img src="{up}assets/bilder/kopf-atlas.webp" alt="" width="553" height="640"><h1>{e(ui["title"])}</h1><p>{e(ui["lead"])}</p></div></div>')
    mit = "".join(f'<a class="t" href="{hier}{k}/"><span><img src="{up}assets/bilder/{k}-k.webp" alt="" width="960" height="672"></span><h3>{e(t["t"])}</h3><p>{e(t["lead"])}</p></a>' for k, t in (("wegweiser", WEG["texte"][lang]), ("ueben", UEBEN[lang]), ("quiz", QUIZ["texte"][lang])))
    body = (f'<div class="mach">{mit}</div><div class="g">{tiles}</div>'
            f'<a class="prolink" href="{up}fachleute/">{svg(UI_ICONS["download"], 2)}<span><b>{e(ui["pro"])}</b>{e(ui["pro_sub"])}</span></a>'
            f'<button class="pill sv" type="button" data-share="{url}" data-title="{e(D["brand"])} – {e(ui["title"])}" data-copied="{e(ui["copied"])}">{svg(UI_ICONS["share"], 2)}{e(ui["share_all"])}</button>'
            f'<p class="note">{e(ui["note"])}</p>')
    s = page(lang, f'{D["brand"]} – {ui["title"]}', body, 0 if start else 1, pfad=f"{lang}/", kopf=kopf, hinweis=True)
    write("index.html" if start else f"{lang}/index.html", s.replace("</title>", f'</title>\n<link rel="canonical" href="{url}">', 1) if start else s)


QUELLEN = json.loads((ROOT / 'data' / 'quellen.json').read_text(encoding='utf-8')) if (ROOT / 'data' / 'quellen.json').exists() else {}


HANDY = '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M9.5 7h5M9.5 10.500h5M9.500 14h3"/>'
KANTE = '<svg class="kante" viewBox="0 0 400 24" preserveAspectRatio="none" aria-hidden="true"><path d="M0 25V13C38 4 70 3 112 9c46 7 78 11 124 5 44-6 70-13 104-10 26 2 42 7 60 11v10z"/></svg>'
ZIEHEN = ('<svg viewBox="0 0 48 48" stroke-width="2.6" aria-hidden="true"><g class="l"><circle cx="17" cy="31" r="5"/><path d="M11 37l-5 5M6 36v6h6"/></g>'
          '<g class="r"><circle cx="31" cy="17" r="5"/><path d="M37 11l5-5M36 6h6v6"/></g></svg>')
MAUS = '<svg viewBox="0 0 48 48" stroke-width="2.6" aria-hidden="true"><rect x="13" y="4" width="22" height="40" rx="11"/><path class="rad" d="M24 12v7"/></svg>'


def kopfbild(bild, titel, text, zurueck, ziel, up, knoepfe=""):
    """Großes Kopfbild mit Zurück-Knopf und Titel (Blätter und Zusatzseiten)"""
    return (f'<div class="ban"><img src="{up}assets/bilder/{bild}.webp" alt="" width="1600" height="660">'
            f'<a class="zur" href="{ziel}"><span class="pf" style="display:flex">{svg(UI_ICONS["back"], 2.4)}</span>{e(zurueck)}</a>{KANTE}'
            f'<div class="wrap"><div><h1>{e(titel)}</h1><p>{e(text)}</p></div>{knoepfe}</div></div>')


# ---- Üben: begleitete Übungen von den Blättern (assets/ueben.js). Slug „ueben“ und die Anker #atmen #muskeln #anker #sinne nie ändern.
UEBEN = json.loads((ROOT / "data/ueben.json").read_text(encoding="utf-8"))
UEBUNG = {"atmen": ("stress", 4, "bilder/gefuehlskurve-k.webp"), "muskeln": ("stress", 5, "ueben/muskeln.webp"),
          "anker": ("achtsamkeit", 3, "bilder/achtsamkeit-k.webp"), "sinne": ("skills", 3, "bilder/skills-k.webp")}
UEBEN_QR = {"atmen": "atmen", "pmr": "muskeln", "anker": "anker", "sinne": "sinne"}   # gedruckte QR-Codes neben den Übungen: /<sprache>/ueben/<pfad> -> Übung. Pfade nie ändern, höchstens ergänzen!
UEBEN_ZU = {"stress": ["atmen", "muskeln"], "achtsamkeit": ["anker", "sinne"], "skills": ["sinne", "atmen"], "trauma": ["sinne"]}   # auf diesen Blattseiten verlinkt


def titel_von(slug, lang):
    return next(s["title"][lang] for s in SHEETS if s["slug"] == slug)


def build_ueben(lang):
    ui, T = UI[lang], UEBEN[lang]; up = "../../"
    liste = "".join(f'<a href="#{k}"><img src="{up}assets/{b}" alt="" width="960" height="672"><h2>{e(T[k]["t"])}</h2><p>{e(T[k]["u"])}</p></a>' for k, (_, _, b) in UEBUNG.items())
    vom = {k: T["blatt"].format(b=titel_von(s, lang), n=n) for k, (s, n, _) in UEBUNG.items()}
    fuss = (f'<section id="u" hidden><div class="kz"><button class="up" id="uzu" type="button"><span class="pf" style="display:flex">{svg(UI_ICONS["back"], 2.4)}</span>{e(T["back"])}</button>'
            f'<button class="up" id="uto" type="button" aria-pressed="true">{e(T["ton"][0])}</button></div><div id="ui"></div>'
            f'<div id="ul" hidden><div id="uwo"><h2 aria-live="polite"></h2><p></p><div id="uz" aria-hidden="true"></div></div><div id="ub"></div><div id="uf"></div></div></section>')
    v = stempel("assets/ueben.js", "assets/ueben.css")
    da = sorted((ROOT / "assets/ueben/stimme" / lang).glob("*.mp3")); st = hashlib.sha1(b"".join(x.read_bytes() for x in da)).hexdigest()[:8] if da else ""   # Aufnahmen je Sprache, sonst nur Töne
    extra = f'<script>window.KA_UEBEN={json.dumps({**T, "vom": vom, "stimme": st}, ensure_ascii=False)}</script><script src="{up}assets/ueben.js?v={v}" defer></script>'
    s = page(lang, f'{T["t"]} – {D["brand"]}', f'<div class="uel">{liste}</div><p class="note">{e(ui["note"])}</p>', 2, T["lead"], extra, bild="ueben", pfad=f"{lang}/ueben/",
             kopf=kopfbild("ueben-w", T["t"], T["lead"], ui["back"], "../", up), fuss=fuss, blatt="ueben", hinweis=True)
    write(f"{lang}/ueben/index.html", s.replace("</head>", f'<link rel="stylesheet" href="{up}assets/ueben.css?v={v}">\n</head>', 1).replace("<body>", '<body style="--c:#1D5E72">', 1))


def build_ueben_links(lang, rtl):
    """Kurze feste Adressen für die QR-Codes auf Papier. Leiten sofort zur Übung weiter."""
    for pfad, k in UEBEN_QR.items():
        t = f'{UEBEN[lang][k]["t"]} – {D["brand"]}'; z = f"../#{k}"
        write(f"{lang}/ueben/{pfad}/index.html", f"""<!doctype html>
<html lang="{lang}" dir="{rtl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t)}</title>
<script>location.replace("{z}")</script>
<meta http-equiv="refresh" content="0; url={z}">
<link rel="canonical" href="{BASE}/{lang}/ueben/">
<meta name="robots" content="noindex">
</head>
<body><p><a href="{z}">{e(t)}</a></p></body>
</html>
""")


# ---- Quiz „Mythos oder Fakt?“ (assets/quiz.js). Eine Frage erscheint nur, wenn es das Blatt gibt.
QUIZ = json.loads((ROOT / "data/quiz.json").read_text(encoding="utf-8"))


def build_quiz(lang):
    ui, T = UI[lang], QUIZ["texte"][lang]; up = "../../"; da = {s["slug"] for s in SHEETS}
    fragen = [{"s": T["q"][k][0], "e": T["q"][k][1], "f": f["fakt"], "b": f["blatt"], "t": titel_von(f["blatt"], lang), "q": f["quelle"], "u": f["ueben"]} for k, f in QUIZ["fragen"].items() if f["blatt"] in da]
    ohne = "".join(f'<li><b>{e(q["s"])}</b> {e(T["af"] if q["f"] else T["am"])} {e(q["e"])}</li>' for q in fragen)
    v = stempel("assets/quiz.js", "assets/quiz.css")
    extra = f'<script>window.KA_QUIZ={json.dumps({"t": {k: x for k, x in T.items() if k != "q"}, "q": fragen}, ensure_ascii=False)}</script><script src="{up}assets/quiz.js?v={v}" defer></script>'
    s = page(lang, f'{T["t"]} – {D["brand"]}', f'<div class="qz"><noscript><ul>{ohne}</ul></noscript></div><p class="note">{e(ui["note"])}</p>', 2, T["lead"], extra, bild="quiz", pfad=f"{lang}/quiz/",
             kopf=kopfbild("quiz-w" + ("-rtl" if lang == "ar" else ""), T["t"], T["lead"], ui["back"], "../", up), blatt="quiz", hinweis=True)
    write(f"{lang}/quiz/index.html", s.replace("</head>", f'<link rel="stylesheet" href="{up}assets/quiz.css?v={v}">\n</head>', 1).replace("<body>", '<body style="--c:#4A3585">', 1))


# ---- Wegweiser für Patientinnen und Patienten (assets/wegweiser.js). Kein Test: ordnet nur zu, was jemand antippt.
WEG = json.loads((ROOT / "data/wegweiser.json").read_text(encoding="utf-8"))


def build_wegweiser(lang):
    ui, T = UI[lang], WEG["texte"][lang]; up = "../../"
    ziele = {k: {"b": [b for b in z["blatt"] if any(s["slug"] == b[0] for s in SHEETS) and has_pdf(b[0], lang)], "u": z["ueben"]} for k, z in WEG["ziele"].items()}
    ziele = {k: z for k, z in ziele.items() if z["b"]}
    haken = svg(UI_ICONS["ok"], 3)
    opt = "".join(f'<button type="button" data-o="{k}" aria-pressed="false"><img src="{up}assets/bilder/{ziele[k]["b"][0][0]}-k.webp" alt="" width="960" height="672"{" loading=lazy" if i > 5 else ""}><span>{e(t)}</span>{haken}</button>' for i, (k, t) in enumerate((k, t) for k, t in T["o"].items() if k in ziele))
    opt += f'<button type="button" class="kr" data-o="krise" aria-pressed="false"><i>112</i><span>{e(T["o"]["krise"])}</span>{haken}</button>'
    akku = lambda n: "<i>" + "".join(f'<b{" class=an" if j <= n else ""}></b>' for j in range(3)) + "</i>"
    kraft = "".join(f'<button type="button" data-k="{i}" aria-pressed="false">{akku(i)}{e(t)}</button>' for i, t in enumerate(T["k"]))
    body = (f'<div class="wg"><section id="w1"><h2 tabindex="-1">{e(T["f1"])}</h2><p class="wh">{e(T["f1h"])}</p><div class="wo">{opt}</div></section>'
            f'<section id="wkr" class="wkrise" hidden><h2 tabindex="-1">{e(T["kt"])}</h2><p>{e(T["kp"])}</p><div>{nummern(ui)}</div></section>'
            f'<section id="w2" hidden><h2>{e(T["f2"])}</h2><p class="wh"></p><div class="wk">{kraft}</div></section><button class="wz" type="button" hidden>{e(T["zeig"])}</button>'
            f'<section id="w3" hidden><h2 tabindex="-1">{e(T["erg"])}</h2><p class="wh">{e(T["hin"])}</p><div class="we"></div><div id="wu"><h2>{e(T["ueb"])}</h2><div class="quer mehr" style="margin-top:12px"></div></div><button class="pill sv" type="button" data-neu="1">{e(T["neu"])}</button></section></div>'
            f'<p class="note">{e(ui["note"])}</p>')
    D_ = {"z": ziele, "s": {b[0]: titel_von(b[0], lang) for z in ziele.values() for b in z["b"]}, "u": {k: [UEBEN[lang][k]["t"], b] for k, (_, _, b) in UEBUNG.items()}, "t": {k: T[k] for k in ("w1", "w2", "w3", "auf")}, "pfeil": svg(UI_ICONS["lupe"], 2.2)}
    v = stempel("assets/wegweiser.js", "assets/wegweiser.css")
    extra = f'<script>window.KA_WEG={json.dumps(D_, ensure_ascii=False)}</script><script src="{up}assets/wegweiser.js?v={v}" defer></script>'
    s = page(lang, f'{T["t"]} – {D["brand"]}', body, 2, T["lead"], extra, bild="wegweiser", pfad=f"{lang}/wegweiser/",
             kopf=kopfbild("wegweiser-w" + ("-rtl" if lang == "ar" else ""), T["t"], T["lead"], ui["back"], "../", up), blatt="wegweiser", hinweis=True)
    write(f"{lang}/wegweiser/index.html", s.replace("</head>", f'<link rel="stylesheet" href="{up}assets/wegweiser.css?v={v}">\n</head>', 1).replace("<body>", '<body style="--c:#2C6A35">', 1))


def seiten(slug, lang):
    """[(n, breite, höhe)] der vorhandenen Seitenbilder"""
    return SEITEN.get(slug, {}).get(lang, {}).get("s", [])


def lesen_da(slug, lang):
    return (ROOT / "data/lesen" / slug / f"{lang}.html").exists() and has_pdf(slug, lang)


QR_SPIEL = '<path d="M7 4.5l12 7.500-12 7.500z"/>'


def build_lesen(s, lang):
    """Handy-Ansicht /<sprache>/<slug>/text/: ganzes Blatt als Text. Die Textstücke in data/lesen/ erzeugt quellen/tools/lesen/ aus den Blättern, nie von Hand ändern."""
    ui, slug, up = UI[lang], s["slug"], "../../../"; title = s["title"][lang]
    if not lesen_da(slug, lang):
        return
    t = (ROOT / "data/lesen" / slug / f"{lang}.html").read_text(encoding="utf-8"); S = {str(n): (b, h, v) for n, b, h, v in seiten(slug, lang)}
    pdf = f"{up}pdf/{slug}/{lang}.pdf"

    def bild(m):
        n, x, y, w, h, B, H, p = m.groups(); x, y, w, h, B, H, p = (float(v) for v in (x, y, w, h, B, H, p))
        return (f'<span class="bi" style="width:{p:g}%;aspect-ratio:{w:g}/{h:g}"><img src="{up}seiten/{slug}/{lang}-{n}.webp?v={S[n][2]}" alt="" loading=lazy width="{S[n][0]}" height="{S[n][1]}" '
                f'style="width:{100 * B / w:.3f}%;left:{-100 * x / w:.3f}%;top:{-100 * y / h:.3f}%"></span>')
    t = re.sub(r"@@BILD\|(\d+)\|([\d.]+)\|([\d.]+)\|([\d.]+)\|([\d.]+)\|([\d.]+)\|([\d.]+)\|([\d.]+)@@", bild, t)
    t = re.sub(r"@@SEITE\|(\d+)@@", lambda m: f'<small>{e(ui["page"].format(n=m[1], m=len(S)))}</small>' if len(S) > 1 else "", t)
    t = re.sub(r"@@AUS\|(\d+)@@", lambda m: f'<div class="au"><p>{e(ui["txt_aus"])}</p><a class="pill" href="../#seite-{m[1]}">{svg(UI_ICONS["lupe"], 2)}{e(ui["txt_seite"])}</a><a class="pill" href="{pdf}" target="_blank" rel="noopener">{svg(UI_ICONS["view"], 2)}{e(ui["print"])}</a></div>', t)
    # Hilfenummern antippbar und nie umbrechen
    def tel(m): return f'<a class="tel" dir="ltr" href="tel:{m[0].replace(" ", "")}">{m[0]}</a>'   # Hilfenummern überall antippbar, nur im sichtbaren Text, nie in Platzhaltern oder Tags
    t = "".join(x if x[:1] == "<" or x[:2] == "@@" else re.sub(r"(?<![\d,.–-])(?:112|116 1(?:17|23)|0800 111 0 (?:111|222)|030 44[03] (?:308 454|509 821))(?![\d,.]\d|\d)", tel, x) for x in re.split(r"(<[^>]+>|@@[^@]+@@)", t))
    t = re.sub(r"@@UEB\|(\w+)@@", lambda m: f'<p><a class="pill ub" href="../../ueben/#{UEBEN_QR[m[1]]}">{svg(QR_SPIEL, 2.2)}{e(UEBEN[lang]["link"])}</a></p>', t)
    t = t.replace("@@WICHTIG@@", e(ui["txt_wichtig"])).replace("@@BSP@@", e(ui["txt_bsp"]))
    assert "@@" not in t, (slug, lang)
    kap = re.findall(r'<section class="ls" id="s(\d+)">.*?<h2>(.*?)</h2>', t, re.S)
    inhalt = f'<nav><b>{e(ui["txt_inhalt"])}</b><ol>' + "".join(f'<li><a href="#s{n}"><i>{n}</i>{re.sub("<[^>]+>", "", h)}</a></li>' for n, h in kap) + "</ol></nav>" if len(kap) > 1 else ""
    quellen = (f'<details class="sources"><summary>{e(ui["sources"])}</summary><ol dir="ltr">' + "".join(f'<li>{e(r)}</li>' for r in QUELLEN[slug]) + "</ol></details>") if QUELLEN.get(slug) else ""
    url = f"{BASE}/{lang}/{slug}/text/"
    fuss = (f'<div class="act"><div class="wrap"><a class="b p" href="../">{svg(UI_ICONS["lupe"], 2.2)}{e(ui["txt_blatt"])}</a><a class="b ic" href="{pdf}" target="_blank" rel="noopener">{svg(UI_ICONS["view"], 2)}<span>{e(ui["print"])}</span></a>'
            f'<button class="b ic" type="button" data-share="{url}" data-title="{e(title)} – {e(D["brand"])}" data-copied="{e(ui["copied"])}">{svg(UI_ICONS["share"], 2)}<span>{e(ui["share"])}</span></button></div></div>')
    kb = f"{slug}-w-rtl" if lang == "ar" and (ROOT / "assets/bilder" / f"{slug}-w-rtl.webp").exists() else f"{slug}-w"
    v = stempel("assets/lesen.css"); st = f"assets/lesen/{slug}.css"; hat = (ROOT / st).exists()   # eigene Bildwelt des Blatts (Farben, Schriften, Bewegungen)
    extra = f'\n<script src="{up}assets/lesen.js?v={stempel("assets/lesen.js")}" defer></script>' if hat else ""
    o = page(lang, f'{title} – {D["brand"]}', f'<div class="lt">{inhalt}{t}{quellen}<p class="note">{e(ui["note"])}</p></div>', 3, s["desc"][lang], extra, bild=slug, pfad=f"{lang}/{slug}/text/",
             kopf=kopfbild(kb, title, s["desc"][lang], ui["txt_blatt"], "../", up), fuss=fuss, blatt=f"{slug}/text", hinweis=True, stand=s["stand"])
    write(f"{lang}/{slug}/text/index.html", o.replace("</head>", f'<link rel="stylesheet" href="{up}assets/lesen.css?v={v}">\n' + (f'<link rel="stylesheet" href="{up}{st}?v={stempel(st)}">\n' if hat else "") + "</head>", 1).replace("<body>", f'<body style="--c:{s["band"]}"' + (f' data-stil="{slug}"' if hat else "") + ">", 1))


def build_sheet(s, lang):
    ui = UI[lang]
    slug = s["slug"]
    title = s["title"][lang]
    ok = has_pdf(slug, lang)
    pdf = f"../../pdf/{slug}/{lang}.pdf"
    fname = f'{D["brand"]}_{s["file"]}_{L[lang]["file"]}.pdf'
    url = f"{BASE}/{lang}/{slug}/"
    S = seiten(slug, lang)
    nr = lambda n: ui["page"].format(n=n, m=len(S))
    # Arabisch: gespiegeltes Kopfbild, falls vorhanden (<slug>-w-rtl.webp), sonst verdeckt der Zurück-Knopf das Motiv
    kb = f"{slug}-w-rtl" if lang == "ar" and (ROOT / "assets/bilder" / f"{slug}-w-rtl.webp").exists() else f"{slug}-w"
    kopf = kopfbild(kb, title, s["desc"][lang], ui["back"], "../", "../../", "@@")
    knoepfe = (f'<button class="b p lesen" type="button">{svg(UI_ICONS["lupe"], 2.2)}{e(ui["read"])}</button>'
               f'<a class="b" href="{pdf}" target="_blank" rel="noopener">{svg(UI_ICONS["view"], 2)}{e(ui["print"])}</a>'
               f'<button class="b" type="button" data-share="{url}" data-title="{e(title)} – {e(D["brand"])}" data-copied="{e(ui["copied"])}">{svg(UI_ICONS["share"], 2)}{e(ui["share"])}</button>')
    kopf = kopf.replace("@@", f'<div class="akt">{knoepfe}</div>' if ok else "")   # breite Bildschirme: Knöpfe oben statt Leiste unten
    if ok:
        lu = f'<span class="lu">{svg(UI_ICONS["lupe"], 2.2)}<b class="fi">{e(ui["tap"])}</b><b class="ma">{e(ui["click"])}</b></span>'
        kopf += f'<div class="car n{len(S)}">' + "".join(
            f'<a class="s{" q" if b > h else ""}" href="{pdf}" aria-label="{e(nr(n))}"><img src="../../seiten/{slug}/{lang}-{n}.webp?v={v}" alt="{e(nr(n))}" width="{b}" height="{h}" draggable="false"{" loading=lazy" if n > 2 else ""}>{lu}</a>'
            for n, b, h, v in S) + '</div><div class="pkt">' + ("".join(f'<i{" class=on" if n == 1 else ""}></i>' for n, *_ in S) if len(S) > 1 else "") + "</div>"
        fuss = (f'<div class="act"><div class="wrap">{knoepfe}</div></div>'
                f'<div class="v" tabindex="-1" role="dialog" aria-modal="true" aria-label="{e(title)}" hidden><img alt="" draggable="false">'
                f'<div class="vo"><button class="vx" type="button" dir="auto">{svg(UI_ICONS["zu"], 2.2)}{e(ui["close"])}</button><span class="vz" dir="auto"></span></div>'
                f'<div class="vu"><span>' + (f'<button class="vl" type="button" aria-label="{e(ui["next" if L[lang]["dir"] == "rtl" else "prev"])}">{svg(UI_ICONS["back"], 2.4)}</button><button class="vr" type="button" aria-label="{e(ui["prev" if L[lang]["dir"] == "rtl" else "next"])}">{svg(UI_ICONS["arrow"], 2.4)}</button>') +
                f'</span>' + (f'<a class="vt" href="text/" dir="auto">{svg(HANDY, 2)}{e(ui["txt"])}</a>' if lesen_da(slug, lang) else "") + f'<span><button class="vm" type="button" aria-label="{e(ui["smaller"])}">{svg(UI_ICONS["minus"], 2.4)}</button><button class="vp" type="button" aria-label="{e(ui["bigger"])}">{svg(UI_ICONS["plus"], 2.4)}</button></span></div>'
                f'<div class="hi" dir="auto"><div class="fi">{ZIEHEN}{e(ui["pinch"])}</div><div class="ma">{MAUS}{e(ui["wheel"])}</div></div></div>')
        d = " ".join(f'data-{k}="{e(ui["off_" + k])}"' for k in ("save", "busy", "done", "ok", "removed", "fail"))
        text = f'<a class="pill txt" href="text/" data-css="../../assets/lesen.css?v={stempel("assets/lesen.css")}">{svg(HANDY, 2)}{e(ui["txt"])}</a>' if lesen_da(slug, lang) else ""
        speichern = f'<div class="reihe">{text}<a class="pill sv" href="{pdf}" download="{e(fname)}">{svg(UI_ICONS["download"], 2)}{e(ui["save"])}</a><div class="off" data-slug="{slug}" {d} hidden><button class="pill offs" type="button">{svg(UI_ICONS["off"], 2)}{svg(UI_ICONS["ok"], 2.6)}<span></span></button><button class="offw" type="button" hidden>{e(ui["off_remove"])}</button></div></div>'
    else:
        kopf += f'<div class="empty">{e(ui["soon"])}</div>'
        fuss = speichern = ""
    chips = "".join(
        f'<a class="chip{" on" if l["code"] == lang else ""}{"" if has_pdf(slug, l["code"]) else " off"}" '
        f'href="../../{l["code"]}/{slug}/" lang="{l["code"]}" dir="{l["dir"]}">{e(l["name"])}</a>'
        for l in sorted(LANGS, key=lambda l: l["code"] != lang))
    ueb = "".join(f'<a class="t" href="../ueben/#{k}"><span><img src="../../assets/{UEBUNG[k][2]}" alt="" width="960" height="672" loading=lazy></span><h3>{e(UEBEN[lang][k]["t"])}</h3></a>' for k in UEBEN_ZU.get(slug, []))
    ueb = f'<h2>{e(UEBEN[lang]["link"])}</h2><div class="quer mehr ueb">{ueb}</div>' if ueb else ""
    others = "".join(tile(o, lang, f'../{o["slug"]}/', ui, "../../") for o in SHEETS if o is not s)
    body = (f'{speichern}{ueb}<h2>{e(ui["other_lang"])}</h2><div class="quer">{chips}</div>'
            f'<h2>{e(ui["more"])}</h2><div class="quer mehr">{others}</div>'
            + (f'<details class="sources"><summary>{e(ui["sources"])}</summary><ol dir="ltr">'
               + "".join(f'<li>{e(r)}</li>' for r in QUELLEN.get(slug, [])) + '</ol></details>' if QUELLEN.get(slug) else '')
            + f'<p class="note">{e(ui["note"])}</p>')
    write(f"{lang}/{slug}/index.html", page(lang, f'{title} – {D["brand"]}', body, 2, s["desc"][lang], bild=slug, pfad=f"{lang}/{slug}/", kopf=kopf, fuss=fuss, blatt=slug, hinweis=True, stand=s["stand"]).replace("<body>", f'<body style="--c:{s["band"]}">'))


# Frühere Zettel, die in einem anderen aufgegangen sind. Nie löschen: gedruckte QR-Codes zeigen noch auf den alten Slug.
WEITERLEITUNG = {"panik": "angst"}


def build_redirects():
    for alt, neu in WEITERLEITUNG.items():
        s = next(x for x in SHEETS if x["slug"] == neu)
        for l in LANGS:
            c = l["code"]; ziel = f"../{neu}/"
            write(f"{c}/{alt}/index.html", f"""<!doctype html>
<html lang="{c}" dir="{l['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(s['title'][c])} – {e(D['brand'])}</title>
<meta http-equiv="refresh" content="0; url={ziel}">
<link rel="canonical" href="{BASE}/{c}/{neu}/">
<meta name="robots" content="noindex">
</head>
<body><p><a href="{ziel}">{e(s['title'][c])} – {e(D['brand'])}</a></p></body>
</html>
""")
        # alte Direktlinks auf das PDF: Kopie des neuen Zettels
        for l in LANGS:
            q, z = ROOT / "pdf" / neu / f"{l['code']}.pdf", ROOT / "pdf" / alt / f"{l['code']}.pdf"
            if q.exists() and (not z.exists() or z.read_bytes() != q.read_bytes()):
                shutil.copyfile(q, z)


SEITEN = {}


def seitenbilder():
    """Jede PDF-Seite als scharfes Bild (zum Wischen und Zoomen). Nur geänderte PDFs werden neu gerechnet (seiten/stand.json)."""
    import cv2, numpy as np, pymupdf
    ziel = ROOT / "seiten"; ziel.mkdir(exist_ok=True); st = ziel / "stand.json"
    alt = json.loads(st.read_text()) if st.exists() else {}
    for s in SHEETS:
        for l in LANGS:
            slug, c = s["slug"], l["code"]; pdf = ROOT / "pdf" / slug / f"{c}.pdf"
            if not pdf.exists():
                continue
            h = hashlib.sha1(pdf.read_bytes()).hexdigest()[:10]; a = alt.get(slug, {}).get(c)
            if not a or a["h"] != h or not all((ziel / slug / f"{c}-{n}.webp").exists() for n, *_ in a["s"]):
                (ziel / slug).mkdir(exist_ok=True); a = {"h": h, "s": []}
                for f in (ziel / slug).glob(f"{c}-*.webp"):
                    f.unlink()
                with tempfile.TemporaryDirectory() as td:   # poppler, zeigt Verläufe wie im Druck
                    quer = pymupdf.open(str(pdf))[0].rect; b = 2000 if quer.width > quer.height else 1440
                    subprocess.run(["pdftoppm", "-png", "-scale-to-x", str(b), "-scale-to-y", "-1", str(pdf), f"{td}/s"], check=True)
                    for n, f in enumerate(sorted(Path(td).glob("s*.png")), 1):
                        im = cv2.imread(str(f)); cv2.imwrite(str(ziel / slug / f"{c}-{n}.webp"), im, [cv2.IMWRITE_WEBP_QUALITY, 76]); a["s"].append([n, im.shape[1], im.shape[0], h[:6]])
                print("  Seitenbilder:", slug, c, len(a["s"]))
            SEITEN.setdefault(slug, {})[c] = a
    st.write_text(json.dumps(SEITEN, indent=0), encoding="utf-8")


def qrcodes():
    try:
        import qrcode
        import qrcode.image.svg
    except ImportError:
        print("! Python-Paket qrcode fehlt (pip install qrcode) – QR-Codes übersprungen")
        return
    for s in SHEETS:
        for l in LANGS:
            url = f'{BASE}/{l["code"]}/{s["slug"]}/'
            out = ROOT / "qr" / l["code"]
            out.mkdir(parents=True, exist_ok=True)
            qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2, box_size=20)
            qr.add_data(url)
            qr.make(fit=True)
            qr.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(out / f'{s["slug"]}.svg')
            qr.make_image(fill_color="#1D1B2F", back_color="white").save(out / f'{s["slug"]}.png')
    for l in LANGS:   # kleine Codes direkt neben den Übungen; ohne Schrägstrich am Ende, damit sie klein bleiben (29 x 29 Kästchen)
        for pfad in UEBEN_QR:
            qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2, box_size=20); qr.add_data(f'{BASE}/{l["code"]}/ueben/{pfad}'); qr.make(fit=True); assert qr.version == 3, (pfad, qr.version)
            qr.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(ROOT / "qr" / l["code"] / f"ueben-{pfad}.svg")


QR_ICON = '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3h-3zM20 14v.01M14 20h.01M17 20h4v-3"/>'


QR_BILD = svg(QR_ICON).replace('<svg ', '<svg width="32" height="32" ')


# ---- Spickzettel, Gruppenstunden und Wegweiser für Behandelnde: nur Deutsch, /fachleute/<slug>/ und /fachleute/wegweiser/. Texte: data/fachleute.json, A4-PDF: tools/spickzettel/
FACH = json.loads((ROOT / "data/fachleute.json").read_text(encoding="utf-8"))
FI = {"ja": UI_ICONS["ok"], "acht": '<path d="M12 3.5L22 20.5H2z"/><path d="M12 10v5M12 17.8v.01"/>', "haus": '<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-6h4v6"/>', "welt": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
      "frage": '<path d="M5 4h14v11h-7l-5 5v-5H5z"/>', "weiter": '<path d="M5 12h14M13 6l6 6-6 6"/>', "box": '<path d="M4 8h16v12H4zM3 4h18v4H3zM10 12h4"/>', "zettel": '<path d="M7 4H5v17h14V4h-2M8 2.5h8v4H8zM8.5 11.5h7M8.5 15.5h5"/>'}


def fach_seite(rel, titel, body, kopf, farbe, beschr, bild, fuss="", js=""):
    """Seite unter /fachleute/ mit eigenem Aussehen (assets/fach.css)"""
    v = stempel("assets/fach.css", "assets/fach.js"); up = "../../"
    s = page("de", f'{titel} – {D["brand"]}', body, 2, beschr, js.replace("@@V", v), bild=bild, pfad=rel, kopf=kopf, fuss=fuss)
    write(f"{rel}index.html", s.replace("</head>", f'<link rel="stylesheet" href="{up}assets/fach.css?v={v}">\n</head>', 1).replace("<body>", f'<body style="--c:{farbe}">', 1))


def build_fachleute():
    li = lambda L_: "<ul>" + "".join(f"<li>{e(a)}</li>" for a in L_) + "</ul>"
    kt = lambda ic, h, inhalt, rot="": f'<div class="fk{rot}"><h3>{svg(FI[ic], 2.2)}{h}</h3>{inhalt}</div>'
    beleg = lambda B: '<ul class="fb">' + "".join(f'<li>{e(a)}<em>' + (f'<a href="{e(u)}" target="_blank" rel="noopener">{e(q)}</a>' if u else e(q)) + "</em></li>" for a, q, u in B) + "</ul>"
    for s in SHEETS:
        slug = s["slug"]; x = FACH["spick"].get(slug)
        if not x:
            continue
        g = x.get("gruppe"); t = s["title"]["de"]; pdf = f"../../pdf/fachleute/{slug}.pdf"; zeit = x.get("zeit", "In 10 Minuten"); dauer = [int(a.split("–")[1]) - int(a.split("–")[0]) for a, *_ in g["ablauf"]] if g else []
        body = (f'<div class="fa">' + (f'<nav class="fsp"><a href="#zehn">{zeit}</a><a href="#gruppe">Gruppenstunde</a></nav>' if g else '') +
                f'<h2 id="zehn">{zeit}</h2><ul class="fz">' + "".join(f"<li><i>{a}</i><b>{e(b)}</b>{e(w)}</li>" for a, b, w in x["zehn"]) + f'</ul><p class="fs">„{e(x["satz"])}“</p>'
                f'<div class="f2">{kt("ja", "Passt gut bei", li(x["passt"]))}{kt("acht", "Vorsicht", li(x["vorsicht"]), " rot")}</div>'
                '<h2>Das kommt oft vor</h2><div class="fh">' + "".join(f"<div><b>{e(a)}</b><p>{svg(FI['weiter'], 2.4)}{e(b)}</p></div>" for a, b in x["hoert"]) + "</div>"
                f'<div class="f2">{kt("haus", "Bis zum nächsten Mal", f"<p>{e(x['bis'])}</p>")}{kt("welt", "Sprache und Kultur", f"<p>{e(x['kultur'])}</p>")}</div>'
                f'<h2>Was ist belegt?</h2>{beleg(x["belegt"])}'
                + (f'<section class="fgr" id="gruppe"><small>Gruppenstunde · 50 Minuten</small><h2>{e(g["titel"])}</h2><p>{e(g["ziel"])}</p>'
                f'<div class="f2">{kt("box", "Gruppe und Material", f"<p>{e(g['groesse'])}</p>" + li(g["material"]))}{kt("frage", "Zu Beginn sagen", li(FACH["allgemein"]["regeln"]))}</div>'
                '<div class="fba" aria-hidden="true">' + "".join(f'<span style="flex:{n}">{i}</span>' for i, n in enumerate(dauer, 1)) + '</div><div class="fsk"><span>0 Min.</span><span>50 Min.</span></div><ul class="fg">'
                + "".join(f"<li><i>{i}</i><u>{a} Min.</u><b>{e(b)}</b>{e(w)}</li>" for i, (a, b, w) in enumerate(g["ablauf"], 1)) + "</ul>"
                f'<div class="f2">{kt("frage", "Fragen für die Runde", li(g["fragen"]))}{kt("acht", "Worauf achten", li(g["achten"]), " rot")}</div>'
                f'{kt("weiter", "So geht es weiter", "<p>" + e(re.sub("^Folgestunde: ", "", g["weiter"])) + "</p>")}</section>' if g else f'<div class="fk rot">{"<p>" + e(x["ohne"]) + "</p>"}</div>') + f'<p class="note">{e(FACH["allgemein"]["hinweis"])}</p></div>')
        url = f"{BASE}/fachleute/{slug}/"
        fuss = (f'<div class="act"><div class="wrap"><a class="b p" href="{pdf}" target="_blank" rel="noopener">{svg(UI_ICONS["view"], 2)}Drucken (A4)</a><a class="b" href="../../de/{slug}/">{svg(UI_ICONS["lupe"], 2)}Blatt</a>'
                f'<button class="b" type="button" data-share="{url}" data-title="Spickzettel {e(t)} – {e(D["brand"])}" data-copied="{e(UI["de"]["copied"])}">{svg(UI_ICONS["share"], 2)}{e(UI["de"]["share"])}</button></div></div>')
        fach_seite(f"fachleute/{slug}/", f"Spickzettel {t}", body, kopfbild(f"{slug}-w", t, x["wozu"], "Für Behandelnde", "../", "../../"), s["band"], f'Spickzettel{" und fertige Gruppenstunde" if g else ""} zum Blatt {t}, für Behandelnde.', slug, fuss)
    # Wegweiser
    W = FACH["weg"]; da = {s["slug"] for s in SHEETS}
    themen = {k: [n, [b for b in B if b[0] in da]] for k, (n, B) in W["themen"].items()}
    chip = lambda a, k, n: f'<button type="button" class="c" data-{a}="{k}" aria-pressed="false">{e(n)}</button>'
    body = (f'<div class="fa wf"><section><h2 tabindex="-1" id="f1">Worum geht es?</h2><p class="hi2">Bis zu drei Themen antippen.</p><div class="wch">{"".join(chip("t", k, v[0]) for k, v in themen.items())}</div></section>'
            f'<section><h2>In welchem Rahmen?</h2><div class="w3">' + "".join(f'<button type="button" data-r="{k}" aria-pressed="false">{e(v[0])}</button>' for k, v in W["rahmen"].items()) + "</div></section>"
            f'<section><h2>Etwas zu beachten?</h2><div class="wch">{"".join(chip("b", k, v[0]) for k, v in W["besonders"].items())}</div></section>'
            '<section><h2><label for="wsp">Sprache der Person</label></h2><select id="wsp">' + "".join(f'<option value="{l["code"]}">{e(l["name"])}</option>' for l in LANGS) + "</select></section>"
            f'<section id="erg" hidden aria-live="polite"><h2 tabindex="-1">Das passt</h2><div class="we2"></div><button class="pill sv" type="button" data-neu="1" style="margin-top:18px">Neu auswählen</button></section></div><p class="note">{e(FACH["allgemein"]["hinweis"])} Nichts wird gespeichert.</p>')
    dat = {"themen": themen, "mit": W["mit"], "eine": W["eine"], "besonders": {k: v[1] for k, v in W["besonders"].items()}, "krise": W["krise"], "ohne": [k for k, v in FACH["spick"].items() if "gruppe" not in v], "titel": {s["slug"]: s["title"]["de"] for s in SHEETS},
           "da": {s["slug"]: [l["code"] for l in LANGS if has_pdf(s["slug"], l["code"])] for s in SHEETS}, "text": {s["slug"]: [l["code"] for l in LANGS if lesen_da(s["slug"], l["code"])] for s in SHEETS}, "sp": {l["code"]: l["name"] for l in LANGS},
           "spick": {s["slug"]: s["slug"] if s["slug"] in FACH["spick"] else "gefuehle" for s in SHEETS if s["slug"] in FACH["spick"] or s["slug"].startswith("gefuehls")}, "i": {"a": svg(FI["acht"], 2.2), "w": svg(FI["weiter"], 2.4)}}
    fach_seite("fachleute/wegweiser/", "Wegweiser für Behandelnde", body, kopfbild("wegweiser-w", "Welches Blatt passt?", "Thema und Rahmen antippen, dann erscheinen Blatt, Seite und Spickzettel.", "Für Behandelnde", "../", "../../"), "#2C6A35",
               "Wegweiser für Behandelnde: Thema und Rahmen wählen, passendes Blatt mit Spickzettel und Gruppenstunde finden.", "wegweiser", js=f'<script>window.KA_FACH={json.dumps(dat, ensure_ascii=False)}</script><script src="../../assets/fach.js?v=@@V" defer></script>')


def build_pro():
    files = []
    for s in SHEETS:
        for l in LANGS:
            p = ROOT / "pdf" / s["slug"] / f'{l["code"]}.pdf'
            if p.exists():
                files.append({"s": s["slug"], "l": l["code"], "size": p.stat().st_size,
                              "path": f'pdf/{s["slug"]}/{l["code"]}.pdf',
                              "name": f'{D["brand"]}/{s["file"]}/{D["brand"]}_{s["file"]}_{l["file"]}.pdf'})
    for l in LANGS:
        p = ROOT / "pdf" / "qr-uebersicht" / f'{l["code"]}.pdf'
        if p.exists():
            files.append({"s": "qr-uebersicht", "l": l["code"], "size": p.stat().st_size,
                          "path": f'pdf/qr-uebersicht/{l["code"]}.pdf',
                          "name": f'{D["brand"]}/QR-Uebersicht/{D["brand"]}_QR-Uebersicht_{l["file"]}.pdf'})
    for s in SHEETS:
        p = ROOT / "pdf/fachleute" / f'{s["slug"]}.pdf'
        if p.exists() and s["slug"] in FACH["spick"]:
            files.append({"s": "spickzettel", "l": "de", "size": p.stat().st_size, "path": f'pdf/fachleute/{s["slug"]}.pdf', "name": f'{D["brand"]}/Spickzettel/{D["brand"]}_Spickzettel_{s["file"]}.pdf'})
    have_s = {f["s"] for f in files}; have_l = {f["l"] for f in files}
    sheets = "".join(
        f'<label class="opt" style="--c:{s["color"]}"><input type="checkbox" name="s" value="{s["slug"]}" checked>'
        f'<img src="../assets/bilder/{s["slug"]}-k.webp" alt="" width="960" height="672"><span>{e(s["title"]["de"])}</span></label>'
        for s in SHEETS if s["slug"] in have_s) + (
        '<label class="opt"><input type="checkbox" name="s" value="qr-uebersicht" checked>'
        f'{QR_BILD}<span>QR-Übersicht (A4)</span></label>' if "qr-uebersicht" in have_s else "") + (
        '<label class="opt"><input type="checkbox" name="s" value="spickzettel" checked>'
        f'{svg(FI["zettel"]).replace("<svg ", '<svg width="32" height="32" ')}<span>Spickzettel (Deutsch)</span></label>' if "spickzettel" in have_s else "")
    langs = "".join(
        f'<label class="opt"><input type="checkbox" name="l" value="{l["code"]}" checked>'
        f'<span lang="{l["code"]}" dir="{l["dir"]}">{e(l["name"])}</span></label>'
        for l in LANGS if l["code"] in have_l)
    qrlinks = "".join(
        f'<a class="chip" href="../pdf/qr-uebersicht/{l["code"]}.pdf" lang="{l["code"]}" dir="{l["dir"]}">{e(l["name"])}</a>'
        for l in LANGS if (ROOT / "pdf" / "qr-uebersicht" / f'{l["code"]}.pdf').exists())
    spick = "".join(f'<a class="t" href="{s["slug"]}/"><span><img src="../assets/bilder/{s["slug"]}-k.webp" alt="" width="960" height="672"{" loading=lazy" if i > 3 else ""}></span><h3>{e(s["title"]["de"])}</h3><p>{e("Gruppe: " + FACH["spick"][s["slug"]]["gruppe"]["titel"] if "gruppe" in FACH["spick"][s["slug"]] else "Nur einzeln, nicht in der Gruppe")}</p></a>'
                    for i, s in enumerate(s for s in SHEETS if s["slug"] in FACH["spick"]))
    AL = FACH["allgemein"]
    body = f"""<h1>Für Behandelnde</h1>
<p class="lead">Passendes Blatt finden, in 10 Minuten einführen, fertige Gruppenstunden nutzen, alles ausdrucken. Kostenlos, ohne Anmeldung.</p>
<div class="fa" style="--c:#1D1B2F">
<a class="fw" href="wegweiser/"><img src="../assets/bilder/wegweiser-k.webp" alt="" width="960" height="672"><span><b>Welches Blatt passt?</b>Thema und Rahmen antippen, zum Beispiel „Grübeln“ und „Gruppe“.</span></a>
<h2>Spickzettel und Gruppenstunden</h2>
<p>Zu jedem Blatt: Ablauf in 10 Minuten, typische Missverständnisse, wann es nicht passt, und eine fertige Stunde mit 50 Minuten. Als Seite fürs Handy und als A4 zum Ausdrucken.</p>
<div class="fo">{spick}</div>
<details><summary>Tipps für jede Gruppenstunde</summary><div><ul>{"".join(f"<li><b>{e(a)}:</b> {e(b)}</li>" for a, b in AL["tipps"])}</ul><ul class="fb">{"".join(f'<li>{e(a)}<em><a href="{e(u)}" target="_blank" rel="noopener">{e(q)}</a></em></li>' for a, q, u in AL["belegt"])}</ul><p class="note" style="margin:0">{e(AL["hinweis"])}</p></div></details>
</div>
<h2 id="zip" style="font-size:1.55rem;font-weight:800;margin-top:44px">Alles herunterladen</h2>
<p>Alle Infoblätter gebündelt als ZIP: zum Ausdrucken, für die Gruppe oder fürs Klinik-Laufwerk.</p>
<div class="chips" style="margin-bottom:8px">
<button type="button" class="chip" data-preset="all">Alles</button>
<button type="button" class="chip" data-preset="de">Nur Deutsch</button>
<button type="button" class="chip" data-preset="none">Auswahl leeren</button>
</div>
<h2>Blätter</h2><div class="opts">{sheets}</div>
<h2>Sprachen</h2><div class="opts">{langs}</div>
<div class="actions" style="margin-top:22px">
<button class="btn primary" type="button" id="zipbtn">{svg(UI_ICONS["download"])}<span>ZIP herunterladen</span></button>
<p class="note" id="sum" style="margin:0;text-align:center"></p>
</div>
<h2>QR-Übersicht zum Ausdrucken</h2>
<p>Ein A4-Blatt mit den QR-Codes aller Ratgeber – z.&nbsp;B. für das Wartezimmer oder als Beilage. Je Sprache ein Blatt:</p>
<div class="chips">{qrlinks}</div>
<h2>Link für Patient:innen</h2>
<p>Alle Blätter in allen Sprachen: <a href="../"><b>kopfatlas.github.io</b></a> – jedes Blatt hat auf Seite 1 einen QR-Code zur Online-Fassung.</p>
<p class="note">Die Übersetzungen wurden sorgfältig erstellt, aber nicht in jedem Fall muttersprachlich geprüft. Die Blätter ersetzen keine Behandlung.</p>"""
    data = json.dumps(files, ensure_ascii=False)
    extra = f"""<script src="../assets/fflate.min.js"></script>
<script>window.KK_FILES={data};window.KK_LANGFILE={json.dumps({l["code"]: l["file"] for l in LANGS})};</script>
<script src="../assets/bundle.js" defer></script>"""
    write("fachleute/index.html", page("de", f'Für Behandelnde – {D["brand"]}', f'<div class="text">{body}</div>', 1,
          "Wegweiser, Spickzettel, fertige Gruppenstunden und alle Infoblätter von KopfAtlas als ZIP.", extra).replace("</head>", f'<link rel="stylesheet" href="../assets/fach.css?v={stempel("assets/fach.css", "assets/fach.js")}">\n</head>', 1))


def build_offline():
    """Zeigt sw.js, wenn ohne Internet eine nicht gespeicherte Seite geöffnet wird. Listet, was gespeichert ist."""
    T = {l["code"]: {"dir": l["dir"], "t": UI[l["code"]]["off_title"], "l": UI[l["code"]]["off_list"], "n": UI[l["code"]]["off_none"],
                     "s": {s["slug"]: s["title"][l["code"]] for s in SHEETS}} for l in LANGS}
    body = '<div class="text"><h1 id="ot">Keine Internetverbindung</h1><p class="lead" id="ol"></p><div class="langs" id="ob"></div></div>'
    extra = """<script>(async function(){var T=%s,p=(location.pathname.match(/\\/(..)\\//)||[])[1],R=new URL('../',document.querySelector('script[src*="app.js"]').src).href,B=[];
if('caches' in window)(await caches.keys()).forEach(function(k){var m=k.match(/^kk-blatt-(..)-(.+)$/);if(m&&T[m[1]]&&T[m[1]].s[m[2]])B.push(m)});
var n=(navigator.language||'').slice(0,2),l=T[p]?p:B[0]?B[0][1]:T[n]?n:'de';document.documentElement.lang=l;document.documentElement.dir=T[l].dir;document.title=T[l].t;
document.getElementById('ot').textContent=T[l].t;document.getElementById('ol').textContent=B.length?T[l].l:T[l].n;
B.forEach(function(m){var a=document.createElement('a');a.className='lang';a.lang=m[1];a.dir=T[m[1]].dir;a.href=R+m[1]+'/'+m[2]+'/';a.textContent=T[m[1]].s[m[2]];document.getElementById('ob').append(a)})})()</script>""" % json.dumps(T, ensure_ascii=False)
    s = page("de", f'Offline – {D["brand"]}', body, 1, extra=extra)
    # Die Seite erscheint unter beliebigen Adressen, deshalb feste Pfade
    write("offline/index.html", s.replace('="../', '="/').replace("<title>", '<meta name="robots" content="noindex"><title>', 1))


def legal_page(slug, title, inner):
    body = f'<div class="text legal"><h1>{e(title)}</h1>{inner}</div>'
    write(f"{slug}/index.html", page("de", f'{title} – {D["brand"]}', body, 1))



def type3_bereinigen():
    """Chrome bettet variable Schriften als Type-3-Schriften ein; Adobe Reader u. a. zeigen dann
    Punkte statt Buchstaben bzw. helle Löcher an überlappenden Konturen. Hier wird jede PDF in pdf/
    geprüft und bei Bedarf bereinigt (echte Schriften, Überlappungen entfernt). Danach Pflichtprüfung."""
    try:
        from type3fix import fix
        from pdf_schriften_pruefen import check
    except ImportError:
        sys.exit("FEHLER: pip install pikepdf fonttools skia-pathops – ohne Schriftprüfung wird nicht gebaut.")
    import tempfile
    for f in sorted((ROOT / "pdf").glob("*/*.pdf")):
        _, _, errs = check(str(f))
        if errs:
            tmp = Path(tempfile.mktemp(suffix=".pdf"))
            fix(str(f), str(tmp)); shutil.move(tmp, f)
            _, _, errs = check(str(f))
            print(f"Schriften bereinigt: {f.relative_to(ROOT)}")
            if errs:
                sys.exit(f"FEHLER: {f} hat weiter Schriftprobleme: {errs[:3]}")


def main():
    sys.path.insert(0, str(ROOT / "tools"))
    type3_bereinigen()
    seitenbilder()
    build_lang("de", start=True)
    build_redirects()
    for l in LANGS:
        build_lang(l["code"])
        build_ueben(l["code"]); build_ueben_links(l["code"], l["dir"]); build_quiz(l["code"]); build_wegweiser(l["code"])
        for s in SHEETS:
            build_sheet(s, l["code"]); build_lesen(s, l["code"])
    build_fachleute()
    build_pro()
    build_offline()
    for slug in ("impressum", "datenschutz"):
        src = ROOT / "data" / f"{slug}.html"
        if src.exists():
            legal_page(slug, "Impressum" if slug == "impressum" else "Datenschutz", src.read_text(encoding="utf-8"))
    qrcodes()
    n = sum(has_pdf(s["slug"], l["code"]) for s in SHEETS for l in LANGS)
    print(f"Fertig: {len(SHEETS)} Blätter × {len(LANGS)} Sprachen, {n} PDFs vorhanden.")


if __name__ == "__main__":
    main()
