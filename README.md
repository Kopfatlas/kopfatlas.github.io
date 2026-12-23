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
- Offline: `sw.js` + `assets/app.js`. Eingerichtet wird es nur auf Knopfdruck. `sw.js` nie löschen, nur ändern, sonst bleiben auf Geräten alte Fassungen hängen.

## Karte und Logo (Dez 2026)

- `tools/bilder/karte.py` malt die Startseite: `karte-a.webp` (Handy), `karte-pc.webp` (PC) und `karte.jpg` (Vorschau beim Teilen): ruhige Karte, Insel in Kopfform, Weg, Ortsnadel. Bewusst wenig Einzelheiten.
- Logo = Globus mit gelbem Punkt: `assets/favicon.svg` (wird von `tools/build.py` auch in die Kopfzeile gesetzt). Helle Fassung für dunklen Grund: `assets/bilder/globus.svg` (Übersicht).
- Sprachknopf hat ein Übersetzungssymbol, damit er nicht mit dem Logo verwechselt wird.
