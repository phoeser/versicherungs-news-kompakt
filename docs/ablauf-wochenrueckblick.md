# Ablauf: Podcastfolgen (Montag bis Freitag) und Zahl der Woche

Seit 18.12.2026 (Wunsch Paul) erscheint wieder **an jedem Werktag um 6:30 Uhr** eine Folge, die Meldungen dazu stehen täglich auf der Website. Keine Feiertagspause. Schwerpunkte: Mo Wochenstart/Personalien, Di Produkte & Tarife, Mi Marketing & Marke, Do Aufsicht & Regeln, Fr Wochenrückblick mit „Zahl der Woche“, Deals & Bestände, Insurtech. Die wichtigsten Meldungen des Tages haben Vorrang vor dem Schwerpunkt. Keine Meldung doppelt (der Freitagsrückblick darf Wichtiges knapp wieder aufgreifen). Seit 18.12.2026 Dauerfreigabe (Paul): Folgen und Meldungen gehen ohne Vorab-Freigabe live, Paul bekommt danach eine kurze Meldung und meldet sich, wenn etwas nicht passt. Deshalb gilt der Faktencheck streng.

## Zeitplan (Zeiten Europe/Berlin)

| Wann | Was | Wer |
|---|---|---|
| Sonntag bis Donnerstag 15:30 | Meldungen seit der letzten Folge sammeln und prüfen, Skript, Shownotes und LinkedIn-Entwurf für den nächsten Morgen schreiben (donnerstags mit Zahl der Woche) | Claude (geplante Aufgabe) |
| direkt danach | Vertonen, MP3 ins Repo, bei Spotify für den nächsten Tag 6:30 einplanen, Folge und Meldungen auf der Website eintragen | Claude, danach kurze Meldung an Paul |
| nach dem Einplanen | LinkedIn-Entwurf (inkl. Link zur Folge) per Make-Szenario 10375442 „VNK – LinkedIn-Entwurf in den Redaktionsplan“ in Pauls Redaktionsplan legen: inputs `datum` (JJJJ-MM-TT), `uhrzeit` "07:00", `titel`, `text`, optional `bild_url`, `notiz`. Status „Entwurf“, es wird nichts automatisch gepostet. | Claude |
| Montag bis Freitag 6:30 | Folge geht live; LinkedIn: Paul setzt den Entwurf im Redaktionsplan auf „Freigegeben“, dann postet sein Autopost-Szenario (7/13/19 Uhr) | Spotify / Paul |

Paul meldet sich, wenn etwas nicht passt; Korrekturen dann sofort (Audio tauschen, Meldung ändern).

## 1. Meldungen der Woche

- Quellen (Konzept): Versicherungsmonitor (nur frei sichtbare Teaser), VWheute, VersicherungsJournal, Cash-Online, AssCompact, procontra, Pressebereiche der Versicherer, BaFin, GDV, Presseportal. versicherungsbote.de blockiert Abrufe.
- Rubriken: Leute, Versicherer & Bilanzen, Rückversicherer, Makler & Vertrieb, Marketing & Marke, Produkte & Tarife, Aufsicht & Regeln, Deals & Bestände, Insurtech, Cyber & Schaden.
- Jede Meldung: eigener Text, Datum, Link zur Quelle. Jede Zahl im Skript muss auf der verlinkten Seite stehen; was nur ein Medium berichtet, als Bericht kennzeichnen („laut Versicherungsmonitor“).

## 2. Zahl der Woche

```
python3 tools/zahl-der-woche.py --liste          # alle Kandidaten ansehen
python3 tools/zahl-der-woche.py --kw 2026-W52    # nächstes noch nicht genutztes Thema
python3 tools/zahl-der-woche.py --kw 2026-W52 --thema solvenz-hoechste
```

Schreibt `daten/zahl-der-woche.json` (Archiv). Jeder Eintrag hat Zahl, Überschrift, Erklärung, zwei Podcast-Sätze, einen LinkedIn-Entwurf und die Quelle mit Jahr. Neue Themen kommen als Funktion in `THEMEN` dazu; Kandidaten mit Ausreißern (Bestandsübertragungen, Kleinstgesellschaften) werden dort ausgefiltert.

## 3. Skript

- Länge: **nie unter 8 Minuten, Ziel 8 bis 10 Minuten.** Paul und Paula sprechen rund 125 Wörter pro Minute (gemessen 17.12.: 1.633 Wörter = 12:46), das Skript braucht also **1.050 bis 1.250 Wörter**. Wörter vor der Vorlage zählen.
- Nach dem Zusammenbau Länge mit ffprobe prüfen. Unter 8:00 wird nicht eingeplant: Skript um eine Meldung oder mehr Einordnung ergänzen, nur die neuen Zeilen vertonen und neu zusammensetzen.
- Aufbau: Begrüßung mit Datum und drei Themen; Thema 1 bis 3 der Woche (je ca. 2 Min.); Zahl der Woche (ca. 1 Min.); Kurzmeldungen inkl. Deals & Bestände und Insurtech (immer mit einer Personalie); Ausblick auf die nächste Woche; fester Abspann zum AVB-Check und KI-Hinweis (siehe unten); Abschied mit Hinweis auf die Webseite.
- Fester Abspann vor der Verabschiedung (seit 21.12.2026, Wunsch Paul; nie „größte“ sagen, das ist nicht belegt):
  - PAULA: Übrigens: Auf versicherungs-news-kompakt.de findet ihr den AVB-Check, nach unserer Recherche die erste offene AVB-Datenbank Deutschlands.
  - PAUL: Über 500 Tarife aus 20 Sparten, jede Regelung mit Fundstelle. Kostenlos, und euer KI-Assistent kann sie direkt abfragen.
- KI-Hinweis, gesprochen in jeder neuen Folge direkt vor der Verabschiedung (seit 22.12.2026, Apple-Podcasts-Regel 1.11, von Paul bestätigt):
  - PAULA: Unsere Stimmen sind mit KI erzeugt, die Quellen zu allen Meldungen findet ihr in den Shownotes.
- KI-Hinweis in jede Folgenbeschreibung (Spotify, HTML-Modus, als letzter Absatz; Beschreibung max. 4.000 Zeichen):
  - `<p>Hinweis: Dieser Podcast entsteht mit Unterstützung durch KI. Die Stimmen von Paul und Paula sind KI-generiert. Themenauswahl und redaktionelle Verantwortung: Paul Höser.</p>`
- Abkürzungen ausschreiben, die die Stimme falsch liest (z. B. „W&W“ → „Wüstenrot und Württembergische“).

## Website eintragen (seit 18.12.2026)

- Meldungen in `daten/meldungen.json` eintragen (Datum im Format 2026-12-21, wichtigste mit `"top": true`), Folge in `daten/folgen.json` (neue Nummer oben, `slug` z. B. `wochenstart-21-dezember`, Skript als `daten/skripte/folge-NN.txt` ablegen und unter `skript` verlinken).
- Jede Personalie der Folge zusätzlich in `daten/personalien.json` eintragen, eine Zeile je Person (Felder wie bei den vorhandenen Einträgen, `ab` = Startdatum, `url` = Quelle). Daraus entsteht der Personal-Radar unter `/personalien/`.
- Neue oder verschobene Branchentermine in `daten/termine.json` eintragen (eine Zeile je Termin mit Quelle, Feld `stand` anpassen). `build-start.mjs` baut daraus `/kalender/`. Die Liste hilft auch beim Ausblick der Folge.
- Danach `node tools/build-versicherer.mjs` (oder nur `node tools/build-start.mjs`) und die erzeugten Dateien committen. `index.html` nicht mehr von Hand bearbeiten.
- Nach dem Merge `node tools/indexnow.mjs` laufen lassen, damit Bing (und damit ChatGPT-Suche/Copilot) die neue Folge sofort kennt.

## 4. Produktion nach Freigabe

Stimmen, Bau der MP3 und der Weg nach Spotify stehen in der Projekt-Memory (podcast-produktion). Kurz: ElevenLabs mit den Stimmen von Paul und Paula, je Zeile eine Generierung, Zusammenbau per ffmpeg (−16 LUFS, MP3 192k), Upload ins Repo `audio/`, Spotify for Creators „Planen“ auf den nächsten Tag 6:30, Beschreibung im HTML-Modus mit allen Quellen.
