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

## Wegweiser, Üben, Quiz (Dez 2026)

Drei Mitmach-Seiten in allen 9 Sprachen, Reihe oben auf der Startseite. Adressen nie ändern: `/<sprache>/wegweiser/`, `/<sprache>/ueben/` (Anker `#atmen #muskeln #anker #sinne`), `/<sprache>/quiz/`. Nichts davon speichert oder sendet etwas.

| Seite | Texte | Skript und Aussehen |
|---|---|---|
| Wegweiser „Was passt zu mir?“ | `data/wegweiser.json` (`ziele` = welches Blatt, Startseite, Ausfüllseite, Übung) | `assets/wegweiser.js`, `.css` |
| Üben | `data/ueben.json` | `assets/ueben.js`, `.css`, Bilder `assets/ueben/` |
| Quiz „Mythos oder Fakt?“ | `data/quiz.json` (`fragen` = Antwort, Blatt, Quelle, passende Übung) | `assets/quiz.js`, `.css` |

- Begriffe sind dieselben wie auf den Blättern. Wer ein Blatt ändert (z. B. Zeiten der Muskelübung), prüft auch `ueben.json` und `ueben.js`.
- Quizfragen und Wegweiser-Ziele zu einem Blatt, das es noch nicht gibt (z. B. `trauma`), erscheinen von selbst, sobald das Blatt in `site.json` steht.
- Der Wegweiser ist kein Test. „Ich möchte nicht mehr leben“ zeigt immer zuerst die Krisennummern, nie Blätter. So lassen.
- Die Stimme bei „Muskeln entspannen“ sind fertige Aufnahmen in `assets/ueben/stimme/<sprache>/` (Sprechtext: `data/stimme.json`, Pausen als `|1.6|`). Neu erzeugen: `tools/stimme/stimme.py` (läuft ohne Internet, prüft Länge und Verständlichkeit selbst). Sprachen ohne Aufnahmen laufen nur mit Tönen. Eigene Aufnahmen gehen genauso: gleiche Dateinamen als MP3 ablegen.
- Tempo beim Atmen: 4–6 ist Standard (wie auf dem Blatt), 3–5 leichter, 5–7 und 6–9 für Geübte. Am besten untersucht sind etwa 5 bis 7 Atemzüge pro Minute, länger ist nicht belegt besser. Deshalb steht dort „Länger ist nicht besser“.
- **Adressen für gedruckte QR-Codes nie ändern:** `/<sprache>/ueben/atmen`, `…/pmr`, `…/anker`, `…/sinne` (`UEBEN_QR` in `tools/build.py`).
- Direktlink auf eine Blattseite: `/<sprache>/<slug>/#seite-3` öffnet die große Ansicht auf Seite 3.
- Bilder mit der gelben Figur: `quellen/gefuehlskurve/web_extras.py`.

## Handy-Ansicht: Blatt als Text (Dez 2026)
- Jedes Blatt hat eine Textfassung zum Runterscrollen: `/<sprache>/<slug>/text/`. Knopf „Handy-Ansicht“ auf der Blattseite und unten in der großen Ansicht.
- Die Stücke `data/lesen/<slug>/<sprache>.html` werden **aus den Blättern erzeugt** (Repo `quellen`, `tools/lesen/`, README dort). Nie von Hand ändern. Nach jeder Textänderung an einem Blatt neu erzeugen.
- Fehlt eine Datei, erscheint der Knopf in dieser Sprache nicht. Aussehen: `assets/lesen.css`, Knopftexte: `txt…` in `ui` (alle 9 Sprachen).

## Für Behandelnde: Wegweiser, Spickzettel, Gruppenstunden (Dez 2026, nur Deutsch)
| Teil | Adresse | Quelle |
|---|---|---|
| Wegweiser „Welches Blatt passt?“ | `/fachleute/wegweiser/` | `weg` in `data/fachleute.json`, `assets/fach.js` |
| Spickzettel und 50-Minuten-Stunde je Blatt | `/fachleute/<slug>/` | `spick` in `data/fachleute.json` |
| dasselbe als A4 (vorne Spickzettel, hinten Stunde) | `pdf/fachleute/<slug>.pdf` | `python3 tools/spickzettel/spickzettel.py [slug …]`, danach `tools/build.py` |

- **Seitenzahlen:** Die Texte nennen Seiten der Blätter. Ändert sich ein Blatt, hier mitprüfen (auch `weg.themen` und `weg.eine`).
- **Neues Blatt:** Eintrag in `spick` und in `weg` (`themen`, `mit`, `eine`, `besonders`) ergänzen. Ohne Eintrag gibt es einfach keinen Spickzettel.
- Die Zeiten einer Stunde ergeben immer genau 50 Minuten, die des Spickzettels 10. Jede Zahl unter „Was ist belegt?“ vorher nachschlagen.
- **Blatt ohne Gruppenstunde** (Krisenplan): `gruppe` weglassen, dafür `ohne` (Hinweistext) und bei Bedarf `zeit` („In 30 Minuten“) eintragen. Der Wegweiser warnt dann bei „Gruppe“ von selbst.
- Das PDF-Skript sucht je Seite die größte Schrift, die passt (13,2 bis 14,8 px). Meldet es „PASST NICHT“: Text kürzen, nicht kleiner setzen.

- Hilfenummern im Text der Handy-Ansicht werden beim Bauen antippbar (`tel` in `build_lesen`). Neue Nummer? Dort ergänzen.

## Krisennummern, Stand, Rückmeldung (unten auf jeder Seite)

- Texte und Nummern: `data/site.json` (`h_*`) und `hilfe()` in `tools/build.py`. Zuletzt bei den Anbietern geprüft: 23.12.2026. **Mindestens alle 6 Monate prüfen**, auch die Nummern auf den Blättern Skills, Grübeln, Verhaltensaktivierung, Trauma und Krisenplan (die Helpline Ukraine wurde z. B. zum 1.7.2026 eingestellt).
- `stand` je Blatt und allgemein in `data/site.json` bei inhaltlichen Änderungen anpassen.
- Adresse für „Fehler gefunden?“: `assets/app.js` (Klasse `.fehler`), dazu Impressum und Datenschutz.
