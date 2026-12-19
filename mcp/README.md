# MCP-Server: Versicherer-Datenbank

Remote-MCP-Server (nur lesend) für die Versicherer-Datenbank von Versicherungs News Kompakt.
Läuft als Cloudflare Worker, liest `https://versicherungs-news-kompakt.de/daten/versicherer.json`
(Konzerne) und `daten/gesellschaften.json` (alle rund 540 Einzelgesellschaften, BaFin-Kennzahlen), jeweils 10 Minuten Cache, und spricht MCP über Streamable HTTP unter `/mcp` (zustandslos, ohne Login).

## Werkzeuge

| Werkzeug | Zweck |
| --- | --- |
| `vnk_versicherer_suche` | Suche nach Name, Marke, Sitz; Filter Sparte und Rechtsform |
| `vnk_versicherer` | Vollständiger Steckbrief (auch über Marken, z. B. „DKV“ → ERGO) |
| `vnk_ranking` | Rangliste nach Beiträgen, gesamt oder je Sparte |
| `vnk_vergleich` | 2–6 Versicherer nebeneinander |
| `vnk_markt` | BaFin-Marktzahlen, Datenstand, Sparten |
| `vnk_zitierregeln` | Wie die Zahlen korrekt zitiert werden |
| `vnk_gesellschaft_suche` | Alle Einzelgesellschaften nach Name, Ort, Art, Bundesland, Konzern |
| `vnk_gesellschaft` | Alle Kennzahlen einer Gesellschaft 2025/2024 mit Marktvergleich, Sparten, Beschwerden, Solvenz |
| `vnk_spartenvergleich` | Alle Anbieter einer Art oder Sach-Sparte (Kfz, Kasko, Haftpflicht, Wohngebäude …) mit Marktwert |
| `vnk_kennzahl_ranking` | Beste/schwächste nach einer Kennzahl, mit Mindestgröße |
| `vnk_marktwerte` | Marktsummen und -quoten je Art und Sparte |
| `vnk_beschwerden` | BaFin-Beschwerden je 100.000 Verträge je Sparte oder Gesellschaft |
| `vnk_gruppe_gesellschaften` | Einzelgesellschaften eines Konzerns |
| `vnk_gesellschaften_vergleich` | 2–8 Gesellschaften nebeneinander, optional je Sparte |
| `vnk_wachstum` | Stärkstes Wachstum bzw. stärkster Rückgang |
| `vnk_regional` | Gesellschaften nach Bundesland bzw. Ort |
| `vnk_kennzahlen_definitionen` | Definitionen aller Kennzahlen |
| `vnk_rangliste` | Fertige Ranglisten der Website (Combined Ratio je Sparte, Solvenz, Kosten, Wachstum, Beschwerden), Verzeichnis oder ganze Liste |
| `vnk_zeitreihe` | Entwicklung 2021 bis 2025 je Gesellschaft (Beiträge, Kennzahlen, Combined Ratio je Sach-Sparte) oder für den Markt einer Sparte |

## Testen

```
node test.mjs                       # gegen die Live-Daten
node test.mjs http://localhost:8765/daten/versicherer.json   # gegen lokale Daten
```

## Deploy

Der Worker `versicherungs-news-kompakt-mcp` läuft seit 13.12.2026 im Cloudflare-Konto, Domain `mcp.versicherungs-news-kompakt.de`.

- Per Kommandozeile: `npx wrangler login`, dann `npx wrangler deploy`.
- Ohne Kommandozeile: Cloudflare-Dashboard › Workers & Pages › versicherungs-news-kompakt-mcp › Edit code, Inhalt von `src/index.js` einfügen, Deploy.
- Prüfen: `https://mcp.versicherungs-news-kompakt.de/` zeigt die Server-Info, Endpunkt ist `/mcp`.

Neue Daten brauchen keinen neuen Deploy: Der Worker liest die JSON-Dateien von der Website.

## ChatGPT-App (OpenAI-Plugin-Verzeichnis)

- Alle Werkzeuge tragen `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`, `openWorldHint: false` (Pflicht für die Prüfung durch OpenAI).
- Domain-Nachweis: Den Token aus dem OpenAI-Portal im Cloudflare-Dashboard unter Worker › Settings › Variables and Secrets als Text-Variable `OPENAI_APPS_CHALLENGE` speichern. Der Worker liefert ihn dann als Klartext unter `https://mcp.versicherungs-news-kompakt.de/.well-known/openai-apps-challenge`.
- Paket und Einreichungstexte liegen im Plugin-Repo unter `chatgpt/`.

## Zählung (seit 2.7.1, für den Wochenbericht)

- Ohne Cookies und ohne IP: Der Worker zählt nur Tagessummen in der D1-Datenbank `vnk-statistik` (Binding-Name `STATS`, Tabelle `zaehler`: `tag`, `art`, `schluessel`, `anzahl`). Fehlt das Binding, läuft alles wie vorher, nur ohne Zählung.
- `art = seite`: Seitenaufrufe je Pfad. Die Website schickt sie per `navigator.sendBeacon` an `POST /z` (Skript in `tools/seite.mjs`, steht in jeder Seite; nicht bei „Do Not Track“, Bots oder fremden Hosts).
- `art = quelle`: verweisende Domain (nur fremde Domains, z. B. `google.com`, `chatgpt.com`, `linkedin.com`).
- `art = mcp_tool`: Werkzeugaufrufe je Werkzeug; `art = mcp_client`: Verbindungen je Programm (`clientInfo.name` aus `initialize`).
- Einrichtung (einmalig): Cloudflare › Storage & Databases › D1 › Create `vnk-statistik`; Worker › Settings › Bindings › Add › D1 database, Variable `STATS`. Die Tabelle legt der Worker selbst an.
- Abfragen: siehe `docs/wochenbericht.md`.
