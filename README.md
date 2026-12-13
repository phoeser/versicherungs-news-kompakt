# Versicherungs News Kompakt

Website zum Podcast von Paul Höser: Montag bis Freitag die Nachrichten der Versicherungswirtschaft, jede Meldung mit Quelle.

## Versicherer-Datenbank

- `daten/versicherer.json` ist die einzige Datenquelle: ein Eintrag je Versicherungsgruppe mit Sitz, Rechtsform, Leitung, Sparten, Marken, Kennzahlen (Beträge in Mio. Euro, immer mit Jahr), Verlauf, Quellen und offenen Punkten. Die Datei ist unter https://versicherungs-news-kompakt.de/daten/versicherer.json abrufbar und kann später von einem MCP-Server gelesen werden.
- Eigene Styles in `versicherer.css` (ergänzt `style.css`, die nicht angefasst wird).
- `node tools/build-versicherer.mjs` erzeugt daraus `versicherer/index.html` (Übersicht mit Suche, Filtern, Ranking) und je Versicherer `versicherer/<id>/index.html`. Nach jeder Änderung an der JSON-Datei neu ausführen und die erzeugten Seiten mit committen.
- Regel: keine Zahl ohne Quelle. Was nicht belegt ist, bleibt `null` und steht unter `offen`.
