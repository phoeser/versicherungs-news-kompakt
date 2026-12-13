# MCP-Server: Versicherer-Datenbank

Remote-MCP-Server (nur lesend) für die Versicherer-Datenbank von Versicherungs News Kompakt.
Läuft als Cloudflare Worker, liest `https://versicherungs-news-kompakt.de/daten/versicherer.json`
(10 Minuten Cache) und spricht MCP über Streamable HTTP unter `/mcp` (zustandslos, ohne Login).

## Werkzeuge

| Werkzeug | Zweck |
| --- | --- |
| `vnk_versicherer_suche` | Suche nach Name, Marke, Sitz; Filter Sparte und Rechtsform |
| `vnk_versicherer` | Vollständiger Steckbrief (auch über Marken, z. B. „DKV“ → ERGO) |
| `vnk_ranking` | Rangliste nach Beiträgen, gesamt oder je Sparte |
| `vnk_vergleich` | 2–6 Versicherer nebeneinander |
| `vnk_markt` | BaFin-Marktzahlen, Datenstand, Sparten |
| `vnk_zitierregeln` | Wie die Zahlen korrekt zitiert werden |

## Testen

```
node test.mjs                       # gegen die Live-Daten
node test.mjs http://localhost:8765/daten/versicherer.json   # gegen lokale Daten
```

## Deploy (einmalig)

1. `npx wrangler login` (Cloudflare-Konto, in dem die Zone versicherungs-news-kompakt.de liegt)
2. In `wrangler.toml` die Zeile `routes = …` einkommentieren
3. `npx wrangler deploy`
4. Prüfen: `https://mcp.versicherungs-news-kompakt.de/` zeigt die Server-Info, Endpunkt ist `/mcp`
