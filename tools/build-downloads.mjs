// Download-Seite versicherer/daten/ mit Rohdaten (JSON, CSV für Excel) und MCP-Server (Konfiguration, Plugin)
// Schreibt dazu daten/*.csv und daten/mcp-config.json. Wird von build-versicherer.mjs aufgerufen.
import { readFileSync, writeFileSync, mkdirSync, statSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { esc, SITE, kopf, fuss, datum } from './seite.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const lies = n => JSON.parse(readFileSync(join(root, 'daten', n), 'utf8'));
const MCP_URL = 'https://mcp.versicherungs-news-kompakt.de/mcp';
const PLUGIN = 'https://github.com/phoeser/versicherungs-news-kompakt-plugin';

// CSV für deutsches Excel: Semikolon, Dezimalkomma, UTF-8 mit BOM
const zelle = v => {
  if (v == null) return '';
  if (typeof v === 'number') return String(v).replace('.', ',');
  const s = String(v);
  return /[;"\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};
const csv = (kopfzeile, zeilen) => '﻿' + [kopfzeile, ...zeilen].map(z => z.map(zelle).join(';')).join('\r\n') + '\r\n';

function csvDateien() {
  const G = lies('gesellschaften.json'), R = lies('ranglisten.json');
  const J = ['2021', '2022', '2023', '2024', '2025'];
  const ges = csv(
    ['id', 'name', 'bafin_name', 'art', 'gruppe', 'ort', 'bundesland', 'rechtsform', 'aufsicht', 'geschaeftstaetig',
      ...J.map(j => `beitraege_mio_eur_${j}`), 'wachstum_2025_prozent', 'combined_ratio_brutto_2025', 'schadenquote_brutto_2025', 'kostenquote_brutto_2025',
      'abschlusskostenquote_2025', 'verwaltungskostenquote_2025', 'stornoquote_2025', 'nettoverzinsung_2025', 'kapitalanlagen_mio_eur_2025', 'versicherte_personen_2025',
      'solvenzquote', 'solvenz_jahr', 'solvenz_quelle', 'seite'],
    G.gesellschaften.map(g => {
      const a = g.jahre?.['2025'] || {}, zr = g.zeitreihe || {};
      return [g.id, g.name, g.bafin_name, G.typen[g.typ], g.gruppe, g.ort, g.bundesland, g.rechtsform, g.aufsicht, g.geschaeftstaetig ? 'ja' : 'nein',
        ...J.map(j => zr[j]?.verd_bbe ?? g.jahre?.[j]?.verd_bbe ?? null), a.wachstum_verd_bbe, a.combined_ratio_brutto, a.schadenquote_brutto, a.kostenquote_brutto,
        a.abschlusskostenquote, a.verwaltungskostenquote, a.stornoquote, a.nettoverzinsung, a.kapitalanlagen, a.versicherte_personen,
        g.solvenz?.quote, g.solvenz?.jahr, g.solvenz?.quelle?.url, `${SITE}/versicherer/gesellschaft/${g.id}/`];
    }));
  const zw = [];
  for (const g of G.gesellschaften) for (const [z, jahre] of Object.entries(g.zweige || {})) for (const [j, w] of Object.entries(jahre))
    zw.push([g.id, g.name, G.zweige[z], j, w.verd_bbe, w.vertraege_tsd, w.durchschnittsbeitrag_eur, w.combined_ratio_brutto, w.schadenquote_brutto, w.kostenquote_brutto]);
  const spa = csv(['id', 'name', 'sparte', 'jahr', 'beitraege_mio_eur', 'vertraege_tsd', 'durchschnittsbeitrag_eur', 'combined_ratio_brutto', 'schadenquote_brutto', 'kostenquote_brutto'], zw);
  const rl = [];
  for (const r of R.ranglisten) for (const e of r.rangliste) rl.push([r.slug, r.titel, r.bezeichnung, r.besser, e.platz, e.id, e.name, e.wert, e.vorjahr, e.beitraege, r.markt]);
  const ran = csv(['rangliste', 'titel', 'kennzahl', 'besser', 'platz', 'id', 'name', 'wert', 'vorjahr', 'beitraege_mio_eur', 'markt'], rl);
  const bs = [];
  for (const g of G.gesellschaften) for (const [sp, jahre] of Object.entries(g.beschwerden || {})) for (const [j, w] of Object.entries(jahre))
    bs.push([g.id, g.name, sp, j, w.beschwerden, w.bestand, w.je_100000]);
  const bes = csv(['id', 'name', 'sparte', 'jahr', 'beschwerden', 'bestand', 'je_100000_vertraege'], bs);
  return { 'gesellschaften.csv': ges, 'sparten.csv': spa, 'ranglisten.csv': ran, 'beschwerden.csv': bes };
}

const groesse = n => { const b = statSync(join(root, 'daten', n)).size; return b > 1e6 ? `${(b / 1e6).toFixed(1).replace('.', ',')} MB` : `${Math.max(1, Math.round(b / 1e3))} KB`; };

function seite(stand) {
  const datei = (n, titel, text) => `<li><a href="../../daten/${n}" download><b>${esc(titel)}</b></a> <span class="vmute">${n} · ${groesse(n)}</span><br><span class="meta">${esc(text)}</span></li>`;
  return kopf('Rohdaten und MCP-Server zum Herunterladen – Versicherer-Datenbank – Versicherungs News Kompakt',
    'Alle Daten der Versicherer-Datenbank als JSON und als CSV für Excel, dazu der MCP-Server für KI-Assistenten: Konfiguration und Plugin zum Herunterladen.', 2,
    `<link rel="canonical" href="${SITE}/versicherer/daten/">\n`) + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Versicherer</a> › Daten und Downloads</p>
<p class="kicker">Downloads · Stand ${esc(stand)}</p>
<h1>Rohdaten und <span class="g">MCP-Server</span> zum Herunterladen</h1>
<p class="lead">Alle Zahlen der Versicherer-Datenbank zum Weiterarbeiten: als CSV für Excel, als JSON für eigene Auswertungen und als MCP-Server, über den KI-Assistenten wie Claude direkt in der Datenbank nachschlagen.</p>
</section>

<h2>Tabellen für Excel (CSV)</h2>
<p class="vmute">Semikolon getrennt, Dezimalkomma, UTF-8. In Excel einfach per Doppelklick öffnen.</p>
<ul class="vdl">
${datei('gesellschaften.csv', 'Alle Gesellschaften', 'Eine Zeile je Gesellschaft: Art, Gruppe, Sitz, Beiträge 2021 bis 2025, Combined Ratio, Kosten-, Storno- und Verzinsungswerte 2025, Solvenzquote mit Quelle.')}
${datei('sparten.csv', 'Sach-Sparten je Gesellschaft', 'Kfz-Haftpflicht, Kasko, Haftpflicht, Unfall, Wohngebäude, Hausrat, Rechtsschutz u. a.: Beiträge, Verträge, Ø-Beitrag, Combined Ratio 2024 und 2025.')}
${datei('ranglisten.csv', 'Alle Ranglisten', 'Jede Rangliste mit Platz, Gesellschaft, Wert, Vorjahr und Marktwert.')}
${datei('beschwerden.csv', 'Beschwerden bei der BaFin', 'Beschwerden, Bestand und Beschwerden je 100.000 Verträge je Gesellschaft und Sparte.')}
</ul>

<h2>Rohdaten (JSON)</h2>
<p class="vmute">Vollständige Daten mit Quellenangabe zu jeder Zahl. Beträge in Mio. Euro, Quoten in Prozent.</p>
<ul class="vdl">
${datei('gesellschaften.json', 'Einzelgesellschaften', 'Alle rund 540 Gesellschaften mit Kennzahlen 2024 und 2025, Zeitreihe 2021 bis 2025, Sparten, Beschwerden, Solvenzquote, Quellen und Definitionen.')}
${datei('versicherer.json', 'Versicherungsgruppen', 'Steckbriefe der Konzerne: Sitz, Leitung, Marken, Beiträge, Kunden, Mitarbeitende, Ergebnis.')}
${datei('ranglisten.json', 'Ranglisten', 'Alle Ranglisten mit Auswahlregel, Marktwert und ausgeblendeten Ausreißern.')}
${datei('sfcr.json', 'Solvenzquoten', 'Solvenzquoten, Eigenmittel und SCR aus den SFCR-Berichten 2025, je Wert mit Link zum Bericht.')}
${datei('gdv.json', 'GDV-Marktdaten', 'Vertriebswege im Neugeschäft je Sparte laut GDV-Statistik.')}
</ul>

<h2 id="mcp">MCP-Server für KI-Assistenten</h2>
<p>Über das Model Context Protocol (MCP) fragen Claude und andere KI-Assistenten die Datenbank direkt ab, etwa „Welcher Kfz-Versicherer hatte 2025 die beste Combined Ratio?“ oder „Wie hat sich die Debeka seit 2021 entwickelt?“. Der Server ist kostenlos, braucht keine Anmeldung und liest nur.</p>
<div class="scard vmcp">
<p><b>Server-Adresse</b></p>
<p><code>${MCP_URL}</code></p>
<p class="meta">In Claude: Einstellungen › Konnektoren › Eigenen Konnektor hinzufügen, Adresse einfügen. In anderen Programmen als „Streamable HTTP“-Server eintragen.</p>
</div>
<ul class="vdl">
<li><a href="../../daten/mcp-config.json" download><b>Konfigurationsdatei</b></a> <span class="vmute">mcp-config.json · ${groesse('mcp-config.json')}</span><br><span class="meta">Für Programme, die MCP-Server aus einer JSON-Datei laden (z. B. Claude Code, Cursor, Gemini CLI): Inhalt in die eigene Konfiguration übernehmen.</span></li>
<li><a href="${PLUGIN}/archive/refs/heads/main.zip"><b>Plugin für Claude Code und Gemini CLI</b></a> <span class="vmute">ZIP von GitHub</span><br><span class="meta">Enthält die Anbindung an den Server, eine Anleitung für den Assistenten und fertige Befehle wie /gesellschaft, /sparte, /rangliste und /entwicklung. Quelltext und Installation: <a href="${PLUGIN}">${PLUGIN.replace('https://', '')}</a>.</span></li>
</ul>

<p class="meta vfoot">Nutzung frei mit Quellenangabe „Versicherungs News Kompakt, versicherungs-news-kompakt.de“ und der jeweils genannten Originalquelle (BaFin, GDV, Geschäfts- und SFCR-Berichte der Unternehmen). Die Daten sind Information, keine Versicherungsberatung.</p>
</main>
${fuss(2)}</body></html>
`;
}

export function schreiben(out, stand) {
  for (const [n, inhalt] of Object.entries(csvDateien())) writeFileSync(join(root, 'daten', n), inhalt);
  writeFileSync(join(root, 'daten', 'mcp-config.json'), JSON.stringify({ mcpServers: { 'versicherungs-news-kompakt': { type: 'http', url: MCP_URL } } }, null, 2) + '\n');
  mkdirSync(join(out, 'daten'), { recursive: true });
  writeFileSync(join(out, 'daten', 'index.html'), seite(stand));
}
