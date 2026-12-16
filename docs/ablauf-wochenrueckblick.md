# Ablauf: Podcastfolgen (Dienstag und Freitag) und Zahl der Woche

Seit 16.12.2026 erscheinen zwei Folgen pro Woche (Wunsch Paul): **dienstags und freitags um 6:30 Uhr**. Die Dienstagsfolge bringt die Meldungen seit der letzten Folge (Fr bis Mo, Schwerpunkt Personalien, Produkte & Tarife, Aufsicht), die Freitagsfolge ist der Wochenrückblick mit der „Zahl der Woche“. Keine Meldung doppelt. Paul gibt nur noch frei.

## Zeitplan (Zeiten Europe/Berlin)

| Wann | Was | Wer |
|---|---|---|
| Montag 15:30 | Meldungen Fr–Mo sammeln, Skript, Shownotes und LinkedIn-Post entwerfen, Paul zur Freigabe vorlegen | Claude (geplante Aufgabe) |
| Montag abends | Lesen, ändern oder freigeben; danach Produktion für Dienstag 6:30 | Paul / Claude |
| Donnerstag 15:30 | Meldungen Di–Do sammeln, Zahl der Woche erzeugen, Skript, Shownotes und LinkedIn-Post entwerfen, Paul zur Freigabe vorlegen | Claude (geplante Aufgabe) |
| Donnerstag abends | Lesen, ändern oder freigeben | Paul |
| nach Freigabe | Vertonen, MP3 ins Repo, bei Spotify für Freitag 6:30 einplanen, Folge auf der Website eintragen | Claude |
| Freitag 6:30 | Folge geht live; LinkedIn-Post veröffentlicht Paul selbst (oder gibt ihn ausdrücklich frei) | Spotify / Paul |

Ohne Freigabe geht nichts online.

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

- Länge: **nie unter 8 Minuten, Ziel 8 bis 10 Minuten.** Paul und Paula sprechen rund 180 Wörter pro Minute, das Skript braucht also **1.500 bis 1.800 Wörter** (Startfolgen: 1.150 Wörter = 6:24). Wörter vor der Vorlage zählen.
- Nach dem Zusammenbau Länge mit ffprobe prüfen. Unter 8:00 wird nicht eingeplant: Skript um eine Meldung oder mehr Einordnung ergänzen, nur die neuen Zeilen vertonen und neu zusammensetzen.
- Aufbau: Begrüßung mit Datum und drei Themen; Thema 1 bis 3 der Woche (je ca. 2 Min.); Zahl der Woche (ca. 1 Min.); Kurzmeldungen inkl. Deals & Bestände und Insurtech (immer mit einer Personalie); Ausblick auf die nächste Woche; Abschied mit Hinweis auf die Webseite.
- Abkürzungen ausschreiben, die die Stimme falsch liest (z. B. „W&W“ → „Wüstenrot und Württembergische“).

## 4. Produktion nach Freigabe

Stimmen, Bau der MP3 und der Weg nach Spotify stehen in der Projekt-Memory (podcast-produktion). Kurz: ElevenLabs mit den Stimmen von Paul und Paula, je Zeile eine Generierung, Zusammenbau per ffmpeg (−16 LUFS, MP3 192k), Upload ins Repo `audio/`, Spotify for Creators „Planen“ auf Freitag 6:30, Beschreibung im HTML-Modus mit allen Quellen.
