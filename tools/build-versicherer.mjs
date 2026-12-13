// Baut die Versicherer-Datenbank aus daten/versicherer.json:
//   versicherer/index.html        Übersicht mit Suche, Filtern und Ranking
//   versicherer/<id>/index.html   ein Steckbrief je Versicherer
// Aufruf im Repo-Ordner: node tools/build-versicherer.mjs
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const db = JSON.parse(readFileSync(join(root, 'daten/versicherer.json'), 'utf8'));
const SP = db.sparten, RF = db.rechtsformen;

import { esc, de, geld, anzahl, pct, datum, SITE, ICON, kopf, fuss } from './seite.mjs';
import { schreiben as gesellschaftenSchreiben, gruppenTabelle, marktZahlen } from './build-gesellschaften.mjs';
const stand = datum(db.stand);

// Ranking: nur Einträge mit Gesamtbeiträgen für dasselbe Jahr
const RJ = 2025;
const rang = db.versicherer.filter(v => v.kennzahlen.beitraege != null && v.kennzahlen.jahr === RJ)
  .sort((a, b) => b.kennzahlen.beitraege - a.kennzahlen.beitraege);
const sortiert = [...db.versicherer].sort((a, b) => (b.kennzahlen.beitraege ?? -1) - (a.kennzahlen.beitraege ?? -1) || a.name.localeCompare(b.name, 'de'));


// ---------- Übersicht ----------
const zahl1 = m => (m / 1000).toLocaleString('de-DE', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const maxB = rang[0]?.kennzahlen.beitraege || 1;
const balken = (label, wert, max, text) => `<div class="bar vbar">${label}<i><em style="width:${(wert / max * 100).toFixed(1)}%"></em></i><span class="vw">${text}</span></div>`;
const rangHtml = rang.map(v => balken(`<a href="${esc(v.id)}/">${esc(v.kurz)}</a>`, v.kennzahlen.beitraege, maxB, zahl1(v.kennzahlen.beitraege))).join('\n');
const OFFEN = '<span class="offen">offen</span>';

const zeile = v => {
  const k = v.kennzahlen;
  return `<tr data-id="${esc(v.id)}" data-sp="${esc(v.sparten.join(' '))}" data-rf="${esc(v.rechtsform)}" data-b="${k.beitraege ?? ''}" data-w="${k.wachstum ?? ''}" data-k="${k.kunden ?? ''}" data-q="${esc([v.name, v.kurz, v.sitz, ...(v.marken || [])].join(' ').toLowerCase())}">
<th scope="row"><a href="${esc(v.id)}/">${esc(v.name)}</a><span>${esc(v.sitz)} · ${esc(RF[v.rechtsform])}</span></th>
<td class="num">${k.beitraege != null ? `${geld(k.beitraege)}${k.jahr !== RJ ? ` <small>(${k.jahr})</small>` : ''}` : OFFEN}</td>
<td class="num">${pct(k.wachstum) ?? OFFEN}</td>
<td class="num">${anzahl(k.kunden) ?? OFFEN}</td>
<td>${v.sparten.map(s => `<span class="chip">${esc(SP[s])}</span>`).join('')}</td>
</tr>`;
};

const m = db.markt.aufsicht_bafin;
const uebersicht = kopf('Versicherer-Datenbank: Steckbriefe der Versicherer in Deutschland – Versicherungs News Kompakt',
  'Steckbriefe der großen Versicherungsgruppen in Deutschland: Sparten, Beitragseinnahmen, Wachstum, Kunden und Mitarbeitende, jede Zahl mit Quelle.', 1, `<link rel="canonical" href="${SITE}/versicherer/">\n`) + `
<main class="wrap">
<section class="vhero">
<p class="kicker">Versicherer-Datenbank · Stand ${stand}</p>
<h1>Versicherer in Deutschland: <span class="g">wer wie groß ist</span> und womit er wächst</h1>
<p class="lead">Für jede Versicherungsgruppe ein Steckbrief mit Sparten, Beitragseinnahmen, Wachstum, Kunden, Mitarbeitenden und Ergebnis. Jede Zahl hat ein Jahr und eine Quelle. Was wir noch nicht belegen konnten, steht als „offen“ da und wird nachgetragen.</p>
<ul class="stats">
<li><b>${m.gesamt}</b><span>Unternehmen unter BaFin-Aufsicht</span></li>
<li><b>${m.schaden_unfall}</b><span>Schaden- und Unfallversicherer</span></li>
<li><b>${m.leben}</b><span>Lebensversicherer</span></li>
<li><b>${m.kranken}</b><span>private Krankenversicherer</span></li>
</ul>
<p class="meta vsrc">Dazu ${m.pensionskassen} Pensionskassen und ${m.pensionsfonds} Pensionsfonds, Stand ${db.markt.jahr}. Quelle: <a href="${esc(db.markt.quelle.url)}">${esc(db.markt.quelle.titel)}</a></p>
</section>

<div class="vsp-grid vstart">
<a class="card vsp" href="gesellschaften/"><p class="kicker">Neu</p><h3>Alle ${marktZahlen().gesamt} Gesellschaften</h3><p class="meta">Jede Versicherungsgesellschaft mit eigener Seite: Beiträge, Kosten- und Schadenquoten, Sparten, Beschwerden.</p></a>
<a class="card vsp" href="sparten/"><p class="kicker">Neu</p><h3>Spartenvergleiche</h3><p class="meta">Kfz, Haftpflicht, Wohngebäude, Hausrat, Rechtsschutz, Leben, Kranken: alle Anbieter mit denselben Kennzahlen.</p></a>
<a class="card vsp" href="../daten/gesellschaften.json"><p class="kicker">Daten</p><h3>Rohdaten und MCP-Server</h3><p class="meta">Alle Werte als JSON und für KI-Assistenten unter mcp.versicherungs-news-kompakt.de/mcp.</p></a>
</div>

<div class="sec-head"><div><p class="kicker">Ranking</p><h2>Beitragseinnahmen ${RJ} in Mrd. Euro</h2></div></div>
<div class="scard">
${rangHtml}
<p class="meta vnote">Nur Gruppen mit belegtem Gesamtwert ${RJ}. Die Gruppen grenzen unterschiedlich ab (mit oder ohne Rückversicherung und Ausland), siehe Hinweis im Steckbrief. Noch ohne belegten Gesamtwert: ${db.versicherer.filter(v => v.kennzahlen.beitraege == null).map(v => v.kurz).join(', ')}.</p>
</div>

<div class="sec-head" id="liste"><div><p class="kicker">Alle Steckbriefe</p><h2>${db.versicherer.length} Versicherungsgruppen <small class="vanz" id="anz"></small></h2></div><a href="../daten/versicherer.json">Rohdaten (JSON)</a></div>
<div class="sfilter">
<input id="q" type="search" placeholder="Suchen, z. B. Köln oder CosmosDirekt" aria-label="Versicherer durchsuchen">
<select id="sp" aria-label="Sparte"><option value="">Alle Sparten</option>${Object.entries(SP).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select>
<select id="rf" aria-label="Rechtsform"><option value="">Alle Rechtsformen</option>${Object.entries(RF).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select>
</div>
<div class="vtab-wrap">
<table class="vtab">
<thead><tr><th scope="col">Versicherer</th><th scope="col" class="num"><button type="button" data-s="b">Beiträge</button></th><th scope="col" class="num"><button type="button" data-s="w">Wachstum</button></th><th scope="col" class="num"><button type="button" data-s="k">Kunden</button></th><th scope="col">Sparten</th></tr></thead>
<tbody id="tb">
${sortiert.map(zeile).join('\n')}
</tbody>
</table>
</div>
<p class="meta" id="leer" hidden>Kein Versicherer passt zu diesen Filtern.</p>
<p class="meta vfoot">Beiträge und Wachstum beziehen sich auf ${RJ}, sonst steht das Jahr dahinter. Die Rohdaten gibt es als <a href="../daten/versicherer.json">JSON-Datei</a>, damit sie sich auch maschinell abfragen lassen.</p>
</main>
${fuss(1)}<script>
const $=id=>document.getElementById(id),rows=[...document.querySelectorAll('#tb tr')];
let key='b',dir=-1;
function run(){
 const q=$('q').value.trim().toLowerCase(),sp=$('sp').value,rf=$('rf').value;let n=0;
 rows.sort((a,b)=>{const x=a.dataset[key],y=b.dataset[key];if(x===''&&y==='')return 0;if(x==='')return 1;if(y==='')return -1;return (x-y)*dir;}).forEach(r=>{
  const ok=(!q||r.dataset.q.includes(q))&&(!sp||r.dataset.sp.split(' ').includes(sp))&&(!rf||r.dataset.rf===rf);
  r.hidden=!ok;if(ok)n++;$('tb').appendChild(r);});
 $('anz').textContent=n<rows.length?'· '+n+' gefiltert':'';$('leer').hidden=n>0;
 document.querySelectorAll('thead button').forEach(b=>b.closest('th').setAttribute('aria-sort',b.dataset.s===key?(dir<0?'descending':'ascending'):'none'));
}
['q','sp','rf'].forEach(id=>$(id).addEventListener('input',run));
document.querySelectorAll('thead button').forEach(b=>b.addEventListener('click',()=>{if(key===b.dataset.s)dir=-dir;else{key=b.dataset.s;dir=-1;}run();}));
run();
</script>
</body></html>
`;

// ---------- Steckbriefe ----------
const kachel = (label, wert, notiz) => `<li><b>${wert ? esc(wert) : OFFEN}</b><span>${esc(label)}</span>${notiz ? `<small>${esc(notiz)}</small>` : ''}</li>`;

const steckbrief = v => {
  const k = v.kennzahlen;
  const sp = Object.entries(k.sparten || {});
  const spMax = Math.max(1, ...sp.map(([, w]) => w));
  const platz = rang.findIndex(r => r.id === v.id);
  const ld = { '@context': 'https://schema.org', '@type': 'Organization', name: v.name, address: { '@type': 'PostalAddress', addressLocality: v.sitz, addressCountry: 'DE' } };
  if (k.mitarbeitende) ld.numberOfEmployees = { '@type': 'QuantitativeValue', value: k.mitarbeitende };
  const beschreibung = `${v.name} im Steckbrief: Sitz ${v.sitz}, Sparten ${v.sparten.map(s => SP[s]).join(', ')}${k.beitraege ? `, Beitragseinnahmen ${k.jahr} ${geld(k.beitraege)}` : ''}. Mit Quellen.`;
  return kopf(`${v.name}: Steckbrief mit Zahlen ${k.jahr} – Versicherungs News Kompakt`, beschreibung, 2,
    `<link rel="canonical" href="${SITE}/versicherer/${v.id}/">\n<script type="application/ld+json">${JSON.stringify(ld)}</script>\n`) + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Versicherer</a> › ${esc(v.kurz)}</p>
<p class="kicker">${esc(RF[v.rechtsform])}${platz >= 0 ? ` · Platz ${platz + 1} nach Beiträgen ${RJ}` : ''}</p>
<h1>${esc(v.name)}</h1>
<p class="lead">${esc(v.rechtsform_text)}. Sitz: ${esc(v.sitz)}.</p>
<ul class="stats vstats">
${kachel(`Beitragseinnahmen ${k.jahr}`, geld(k.beitraege), k.beitraege_vorjahr ? `Vorjahr ${geld(k.beitraege_vorjahr)}` : null)}
${kachel('Wachstum zum Vorjahr', pct(k.wachstum), null)}
${kachel('Kunden', anzahl(k.kunden), k.kunden_hinweis || (k.vertraege ? `${anzahl(k.vertraege)} Verträge` : null))}
${kachel('Mitarbeitende', anzahl(k.mitarbeitende), k.mitarbeitende_hinweis || null)}
${kachel('Ergebnis', geld(k.ergebnis), k.ergebnis_art || null)}
</ul>
${k.beitraege_hinweis ? `<p class="note">${esc(k.beitraege_hinweis)}</p>` : ''}
</section>

<div class="vsb-grid">
<div>
<h2>Sparten und Beiträge ${k.jahr}</h2>
<p>${v.sparten.map(s => `<span class="chip">${esc(SP[s])}</span>`).join('')}</p>
${sp.length ? `<div class="scard">${sp.sort((a, b) => b[1] - a[1]).map(([s, w]) => balken(`<span>${esc(SP[s])}</span>`, w, spMax, geld(w))).join('')}${k.sparten_hinweis ? `<p class="meta vnote">${esc(k.sparten_hinweis)}</p>` : ''}</div>` : '<p class="meta">Beiträge je Sparte sind noch offen.</p>'}
${v.verlauf?.length > 1 ? `<h2>Entwicklung</h2><table class="vtab vverlauf"><thead><tr><th scope="col">Jahr</th><th scope="col" class="num">Beitragseinnahmen</th></tr></thead><tbody>${v.verlauf.map(r => `<tr><td>${r.jahr}</td><td class="num">${geld(r.beitraege)}</td></tr>`).join('')}</tbody></table>` : ''}
${gruppenTabelle(v.id, 2)}
${v.offen?.length ? `<h2>Noch offen</h2><p class="vmute">Diese Angaben tragen wir nach, sobald eine belastbare Quelle vorliegt: ${esc(v.offen.join(', '))}.</p>` : ''}
</div>
<aside class="card vprofil">
<h3>Profil</h3>
<dl class="facts">
<dt>Sitz</dt><dd>${esc(v.sitz)}</dd>
<dt>Rechtsform</dt><dd>${esc(v.rechtsform_text)}</dd>
<dt>Leitung</dt><dd>${v.leitung ? esc(v.leitung) : OFFEN}</dd>
<dt>Vertrieb</dt><dd>${esc(v.vertrieb || '')}</dd>
<dt>Marken und Gesellschaften</dt><dd>${esc((v.marken || []).join(', '))}</dd>
</dl>
<h3>Quellen</h3>
<ul class="quellen vq">${v.quellen.map(q => `<li><a href="${esc(q.url)}">${esc(q.titel)}</a><span>${datum(q.datum)}</span></li>`).join('')}</ul>
<p class="meta">Steckbrief-Stand: ${stand}. Fehler gefunden? Schreiben Sie uns über das <a href="../../impressum/">Impressum</a>.</p>
</aside>
</div>
</main>
${fuss(2)}</body></html>
`;
};

// ---------- Schreiben ----------
const out = join(root, 'versicherer');
if (existsSync(out)) rmSync(out, { recursive: true });
mkdirSync(out, { recursive: true });
writeFileSync(join(out, 'index.html'), uebersicht);
for (const v of db.versicherer) {
  if (!/^[a-z0-9-]+$/.test(v.id)) throw new Error(`Ungültige id: ${v.id}`);
  mkdirSync(join(out, v.id), { recursive: true });
  writeFileSync(join(out, v.id, 'index.html'), steckbrief(v));
}
const gs = gesellschaftenSchreiben(out);
console.log(`${db.versicherer.length} Steckbriefe, ${gs.gesellschaften} Gesellschaften, ${gs.sparten} Spartenvergleiche und Übersicht geschrieben.`);
