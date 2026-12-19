# Versicherungs News Kompakt

Website zum Podcast von Paul Höser: montags bis freitags die Nachrichten der Versicherungswirtschaft, jede Meldung mit Quelle.

## Startseite, Nachrichten und Folgen

- Meldungen stehen in `daten/meldungen.json` (je Meldung `datum` JJJJ-MM-TT, `rubrik`, `titel`, `text`, `quelle`, `url`, optional `top: true` fürs Briefing), Folgen in `daten/folgen.json` (Nummer, `slug`, Datum, Dauer, Texte, Audio, Spotify-Link, optional `skript` = Pfad zum Transkript in `daten/skripte/`).
- `node tools/build-start.mjs` schreibt daraus `index.html`, das Archiv `meldungen/`, je Folge `folgen/<nr>-<slug>/` (mit Transkript) sowie `llms.txt` und `llms-full.txt`. Läuft auch automatisch am Ende von `build-versicherer.mjs`. **`index.html` nicht von Hand bearbeiten**, sonst ist die Änderung beim nächsten Lauf weg.
- Alles steht als fertiges HTML in der Seite (kein Nachladen per JavaScript), damit Suchmaschinen und KI-Crawler jede Meldung lesen.

## SEO und GEO (Auffindbarkeit in Suchmaschinen und KI-Assistenten)

- Jede erzeugte Seite bekommt über `tools/seite.mjs` Canonical, `og:url`, Twitter-Karte, Vorschaubild `img/og.jpg` (1200×630) und eine BreadcrumbList; Startseite mit WebSite, Organization, PodcastSeries und FAQPage, Folgen als PodcastEpisode mit Transkript, Tarife als FinancialProduct mit Bewertung, Sparten mit FAQPage.
- Tarifseiten beginnen mit einem „Kurz gesagt“-Satz (Score, Klasse, Rang, Stärken/Schwächen, Bedingungsstand), den KI-Assistenten wörtlich zitieren können.
- `llms.txt` / `llms-full.txt` (llmstxt.org): Kurzinfo für KI-Assistenten mit Links, Bestwerten je Sparte und den neuesten Meldungen. `robots.txt` lässt Such- und KI-Crawler ausdrücklich zu.
- Nach einem Merge neue Seiten melden: `node tools/indexnow.mjs` (Startseite, Archiv, Folgen) oder `node tools/indexnow.mjs alle`. Schlüsseldatei liegt im Hauptverzeichnis.

## Versicherer-Datenbank

- `daten/versicherer.json` ist die einzige Datenquelle: ein Eintrag je Versicherungsgruppe mit Sitz, Rechtsform, Leitung, Sparten, Marken, Kennzahlen (Beträge in Mio. Euro, immer mit Jahr), Verlauf, Quellen und offenen Punkten. Die Datei ist unter https://versicherungs-news-kompakt.de/daten/versicherer.json abrufbar und kann später von einem MCP-Server gelesen werden.
- Eigene Styles in `versicherer.css` (ergänzt `style.css`, die nicht angefasst wird).
- `node tools/build-versicherer.mjs` erzeugt daraus `versicherer/index.html` (Übersicht mit Suche, Filtern, Ranking) und je Versicherer `versicherer/<id>/index.html`. Nach jeder Änderung an der JSON-Datei neu ausführen und die erzeugten Seiten mit committen.
- Regel: keine Zahl ohne Quelle. Was nicht belegt ist, bleibt `null` und steht unter `offen`.

### Einzelgesellschaften (BaFin-Kennzahlen)

- `rohdaten/bafin/` enthält die Original-Excel-Dateien der BaFin (Erstversicherungsstatistik 2025 und 2024, Beschwerdestatistik 2025 und 2024, KH-Gemeinschaftsstatistik 2025).
- `python3 tools/import-bafin.py` liest sie (über `tools/bafin_lesen.py`) und schreibt `daten/gesellschaften.json`: alle rund 540 Gesellschaften mit Kennzahlen je Art und je Sach-Sparte, Marktwerten, Beschwerden und Definitionen. Konzernzuordnung, lesbare Namen und Abkürzungen stehen oben im Skript. Solvenzquoten kommen aus `daten/sfcr.json` (nur mit Quelle).
- `node tools/build-versicherer.mjs` baut danach auch `versicherer/gesellschaften/`, `versicherer/gesellschaft/<id>/` und `versicherer/sparten/<sparte>/` (über `tools/build-gesellschaften.mjs`).
- Solvenzquoten: je Gesellschaft eine Zeile in `rohdaten/sfcr/sfcr_2025.tsv` (id, Quote, Eigenmittel und SCR in TEUR, Link zum SFCR-PDF, Titel, Datum, Quote ohne VA). `python3 tools/build-sfcr.py` schreibt `daten/sfcr.json` und prüft Quote gegen Eigenmittel/SCR, danach `import-bafin.py` und `build-versicherer.mjs` laufen lassen.
- Neue BaFin-Jahrgänge: Dateien nach `rohdaten/bafin/` legen, `DATEIEN` in `tools/bafin_lesen.py` und `JAHRE` in `tools/import-bafin.py` anpassen.

## AVB-Check (Versicherungsbedingungen im Vergleich)

- Kriterienkatalog je Sparte: `daten/avb/kriterien-<sparte>.json` (Gruppen, Gewichte, Punkteskalen, Mindeststandards, Klassen)
- Erfassung je Tarif: `rohdaten/avb/<sparte>-erfassung.py` → `daten/avb/tarife-<sparte>.json` (Wert, Fundstelle, Hinweis; `pruefen` = Zweitprüfung offen; Wert `null` = noch nicht gefunden)
- Score und Seiten: `node tools/build-avb.mjs` → `daten/avb.json` und `avb/` (danach `node tools/build-versicherer.mjs` für Navigation und Sitemap)
- Keine AVB-Volltexte im Repo oder auf der Seite, nur Auswertung, Fundstelle und Link zum Original.
- Vertriebshilfen für Berater: `daten/avb/berater.json` (Bedarfsfragen je Sparte, verweisen auf Kriterien-IDs) → `node tools/build-berater.mjs` (läuft am Ende von `build-avb.mjs`) → `avb/berater/` (Gesprächshilfe je Sparte, druckfertig) und `avb/berater/check/` (Kunden-Check Bestand gegen Angebot, Code `tools/berater-client.js`). Druckansicht in `versicherer.css` (`@media print`).
- MCP-Werkzeuge: `vnk_avb_sparten`, `vnk_avb_kriterien`, `vnk_avb_tarif`, `vnk_avb_suche`, `vnk_avb_vergleich`, `vnk_avb_rangliste`

## Whitepaper zum Download (reports/)

- `node tools/build-whitepaper.mjs` erzeugt je Sparte mit mindestens 10 bewerteten Tarifen ein druckfertiges PDF (A4) „<Sparte> 2027 im Bedingungsvergleich“ plus Webseite `reports/<sparte>-2027/` und die Übersicht `reports/`. Nur einzelne Sparten: `node tools/build-whitepaper.mjs phv kfz`.
- Inhalt automatisch aus `daten/avb.json`: Kernaussagen, Methode, Marktzahlen mit Grafiken, Rangliste, trennende Kriterien, alle Kriterien mit Marktanteil, Beratungs-Checkliste, Quellen.
- Das PDF rendert Chromium über Playwright (lokal). Reihenfolge: `build-avb.mjs` → `build-whitepaper.mjs` → `build-versicherer.mjs` (Sitemap).
