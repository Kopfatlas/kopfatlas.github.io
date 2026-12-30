# KopfAtlas

Kostenlose Infoblätter (PDF) in mehreren Sprachen – https://kopfatlas.github.io

## Neue oder aktualisierte Blätter

1. PDF ablegen unter `pdf/<slug>/<sprache>.pdf` (z. B. `pdf/schlaf/en.pdf`). Bei Updates **gleichen Namen behalten** – die QR-Codes bleiben gültig.
2. Neues Blatt? Eintrag in `data/site.json` unter `sheets` ergänzen.
3. `python3 tools/build.py` ausführen (erzeugt Seiten, Seitenbilder, QR-Codes).

Sprachen: de en pl es tr ar ro ru uk · QR-Codes: `qr/<sprache>/<slug>.svg|png`
Schriften: Bricolage Grotesque, Atkinson Hyperlegible (SIL OFL 1.1, lokal in `assets/fonts`).

## QR-Übersicht (A4, je Sprache)

- `python3 tools/qr_blatt/qr_blatt.py` erzeugt `pdf/qr-uebersicht/<sprache>.pdf`: ein A4-Blatt mit den QR-Codes aller Blätter aus `data/site.json` plus Hinweis auf die anderen Sprachen. Verlinkt auf der Seite „Für Behandelnde“.
- **Nach jedem neuen Blatt erneut ausführen**, danach `python3 tools/build.py`.
- Texte je Sprache stehen oben im Skript (`T`). Schriften liegen in `tools/qr_blatt/fonts` (statische Schnitte, OFL).
- Das Skript prüft Überlauf, Schriften (keine Type-3/Überlappungen) – QR-Codes danach z. B. mit pyzbar prüfen.

## Neue Website (Dez 2026)

- `seiten/`: Seitenbilder zum Wischen und Zoomen, entstehen in `build.py` aus den PDFs (nur geänderte, Pakete: `pip install pymupdf opencv-python-headless`).
- `assets/bilder/`: je Blatt `<slug>-k.webp` (Kachel), `<slug>-w.webp` (Kopfbild), `<slug>.jpg` (Vorschau beim Teilen). Neuer Zettel: diese drei Bilder anlegen und in `data/site.json` `band` (Farbe des Kopfes) eintragen. Malskripte in `tools/bilder/` (Archiv).
- Optional `<slug>-w-rtl.webp`: gespiegeltes Kopfbild für die arabische Seite, wenn das Hauptmotiv rechts liegt.
- Offline: `sw.js` + `assets/app.js`. Eingerichtet wird es nur auf Knopfdruck. `sw.js` nie löschen, nur ändern, sonst bleiben auf Geräten alte Fassungen hängen.

## Symbol und Sprachen (Dez 2026)

- Symbol = Kopf-Atlas in zwei Fassungen. Gemalt: `assets/bilder/kopf-atlas.webp` (Übersicht), dazu `karte.jpg` (Vorschau beim Teilen), beide aus `tools/bilder/karte.py`. Einfach: `assets/favicon.svg` (Kopfzeile, Browser-Symbol, klein neben dem QR-Code der Blätter).
- Die Hauptadresse zeigt direkt die deutsche Übersicht, keine Sprachauswahl vorab.
- Sprachknopf = Klappmenü, führt zum gleichen Blatt in der anderen Sprache. Weicht die Gerätesprache ab, zeigt `app.js` daneben einen kleinen gelben Hinweis (`.tipp`). Nichts wird gespeichert oder automatisch umgeleitet.

## Krisennummern, Stand, Rückmeldung (unten auf jeder Seite)

- Texte und Nummern: `data/site.json` (`h_*`) und `hilfe()` in `tools/build.py`. Zuletzt bei den Anbietern geprüft: 23.12.2026. **Mindestens alle 6 Monate prüfen**, auch die Nummern auf den Blättern Skills und Grübeln (die Helpline Ukraine wurde z. B. zum 1.7.2026 eingestellt).
- `stand` je Blatt und allgemein in `data/site.json` bei inhaltlichen Änderungen anpassen.
- Adresse für „Fehler gefunden?“: `assets/app.js` (Klasse `.fehler`), dazu Impressum und Datenschutz.

## Besucherzähler (noch aus)

- Einschalten: in `data/site.json` bei `zaehler` den GoatCounter-Code eintragen (der Teil vor `.goatcounter.com`), dann `python3 tools/build.py`. Leer lassen = aus.
- Gezählt wird nur `/besuch`, einmal je Besuch. Nie Blatt oder Sprache mitsenden: Das könnte etwas über die Gesundheit verraten.
- Der Datenschutztext (`data/datenschutz_zaehler.html`) erscheint automatisch, sobald der Zähler an ist.
