# Wochenbericht (jeden Montag)

Seit 19.12.2026 (Wunsch Paul): jeden Montag ein kurzer Bericht über die Vorwoche (Mo–So) mit Zugriffen, Hörerzahlen und dem Stand der LinkedIn-Posts. Erstellt von einer geplanten Aufgabe, Ergebnis als Nachricht an Paul im Projekt plus Zeile im Archiv `/mnt/project-files/wochenbericht/wochenbericht.json` (Projektordner, nicht im öffentlichen Repo).

## Quellen

| Kennzahl | Woher | Wie |
|---|---|---|
| Seitenaufrufe, Top-Seiten, Herkunft | D1-Datenbank `vnk-statistik` (Zählung im MCP-Worker, ohne Cookies) | Cloudflare-Dashboard › D1 › vnk-statistik › Console, Abfragen unten |
| Aufrufe der offenen Datenbank (MCP) | dieselbe Tabelle, `art = mcp_tool` / `mcp_client` | dito |
| Podcast: Wiedergaben, Hörer, Follower, je Folge | Spotify for Creators › Analytics (Chrome, Paul ist eingeloggt) | Zeitraum „Letzte 7 Tage“, Zahlen je Folge abschreiben |
| LinkedIn-Posts | Redaktionsplan (Google Sheet), Zeilen mit Notiz `vnk` | Make-Szenario „VNK – LinkedIn-Entwurf in den Redaktionsplan“ legt sie an; Status Entwurf/Freigegeben/Veröffentlicht |
| Was erschienen ist | `daten/folgen.json`, `daten/meldungen.json` | Folgen und Meldungen der Vorwoche zählen |

## Abfragen (D1-Console)

Zeitraum anpassen (Montag bis Sonntag der Vorwoche, Datum in UTC):

```sql
-- Summen je Art
SELECT art, SUM(anzahl) AS summe FROM zaehler WHERE tag BETWEEN '2026-12-21' AND '2026-12-27' GROUP BY art;
-- Seitenaufrufe je Tag
SELECT tag, SUM(anzahl) FROM zaehler WHERE art='seite' AND tag BETWEEN '2026-12-21' AND '2026-12-27' GROUP BY tag ORDER BY tag;
-- Top 15 Seiten
SELECT schluessel, SUM(anzahl) AS n FROM zaehler WHERE art='seite' AND tag BETWEEN '2026-12-21' AND '2026-12-27' GROUP BY schluessel ORDER BY n DESC LIMIT 15;
-- Herkunft
SELECT schluessel, SUM(anzahl) AS n FROM zaehler WHERE art='quelle' AND tag BETWEEN '2026-12-21' AND '2026-12-27' GROUP BY schluessel ORDER BY n DESC LIMIT 10;
-- MCP: Werkzeuge und Programme
SELECT art, schluessel, SUM(anzahl) AS n FROM zaehler WHERE art IN ('mcp_tool','mcp_client') AND tag BETWEEN '2026-12-21' AND '2026-12-27' GROUP BY art, schluessel ORDER BY art, n DESC;
```

Bereiche zusammenfassen: Startseite `/`, Folgen `/folgen/…`, Meldungen `/meldungen/…`, AVB-Check `/avb/…`, Versicherer-Datenbank `/versicherer/…`.

## Aufbau des Berichts

1. Drei Sätze vorweg: Was lief gut, was fällt auf, eine Empfehlung.
2. Website: Seitenaufrufe gesamt und Vergleich zur Vorwoche, Top-5-Seiten, Top-Herkunft, Anteil AVB-Check und Versicherer-Datenbank.
3. Podcast: Wiedergaben und Hörer der Woche, Follower gesamt, beste Folge.
4. Offene Datenbank: MCP-Aufrufe gesamt, Top-Werkzeuge, Programme (ChatGPT, Claude …).
5. Veröffentlicht: Folgen, Meldungen, LinkedIn-Posts (freigegeben/veröffentlicht/noch Entwurf).

Regeln: nur gemessene Zahlen, nichts schätzen; fehlt eine Quelle (z. B. Chrome nicht verbunden), das offen sagen. Die erste Woche hat noch keinen Vergleichswert. Jede Woche eine Zeile in `/mnt/project-files/wochenbericht/wochenbericht.json` anhängen (nicht ins Repo, das ist öffentlich) (KW, Zeitraum, Kennzahlen), damit Vergleiche möglich sind.
