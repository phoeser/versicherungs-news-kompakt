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

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const de = (n, d = 1) => n.toLocaleString('de-DE', { minimumFractionDigits: 0, maximumFractionDigits: d });
const geld = m => m == null ? null : m >= 1000 ? `${(m / 1000).toLocaleString("de-DE", { minimumFractionDigits: 1, maximumFractionDigits: 2 })} Mrd. €` : `${de(m, 1)} Mio. €`;
const anzahl = n => n == null ? null : n >= 1e6 ? `${de(n / 1e6, 2)} Mio.` : de(n, 0);
const pct = p => p == null ? null : `${p > 0 ? '+' : ''}${de(p, 1)} %`;
const datum = iso => /^\d{4}-\d{2}-\d{2}$/.test(iso) ? new Date(iso + 'T12:00:00Z').toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' }) : esc(iso);
const stand = datum(db.stand);

// Ranking: nur Einträge mit Gesamtbeiträgen für dasselbe Jahr
const RJ = 2025;
const rang = db.versicherer.filter(v => v.kennzahlen.beitraege != null && v.kennzahlen.jahr === RJ)
  .sort((a, b) => b.kennzahlen.beitraege - a.kennzahlen.beitraege);
const sortiert = [...db.versicherer].sort((a, b) => (b.kennzahlen.beitraege ?? -1) - (a.kennzahlen.beitraege ?? -1) || a.name.localeCompare(b.name, 'de'));

const kopf = (titel, beschreibung, tiefe, extra = '') => {
  const up = '../'.repeat(tiefe);
  return `<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(titel)}</title>
<meta name="description" content="${esc(beschreibung)}">
<link rel="stylesheet" href="${up}style.css">
${extra}</head>
<body>
<div class="util band"><div class="in"><span>Versicherer-Datenbank · Stand ${stand}</span><span><a href="${up}">Nachrichten</a> · <a href="${up}versicherer/">Versicherer</a> · <a href="${up}impressum/">Impressum</a></span></div></div>
<header class="mast band"><div class="in"><div><b><a href="${up}" style="text-decoration:none">Versicherungs News <span>Kompakt</span></a></b><p>Die Versicherer-Datenbank: jede Gruppe mit Steckbrief, jede Zahl mit Quelle.</p></div></div></header>
`;
};
const fuss = tiefe => {
  const up = '../'.repeat(tiefe);
  return `<footer class="band"><div class="in">
<div><h4>Versicherungs News Kompakt</h4><p style="margin:0;opacity:.85">Täglich die Nachrichten der Versicherungswirtschaft, kurz eingeordnet und mit Quelle. Ein Projekt von Paul Höser.</p></div>
<div><h4>Die Datenbank</h4><ul><li><a href="${up}versicherer/">Alle Versicherer</a></li><li><a href="${up}daten/versicherer.json">Rohdaten als JSON</a></li></ul></div>
<div><h4>Rechtliches</h4><ul><li><a href="${up}impressum/">Impressum</a></li><li><a href="${up}datenschutz/">Datenschutz</a></li><li><a href="${up}">Zur Startseite</a></li></ul></div>
</div></footer>
`;
};

// ---------- Übersicht ----------
const maxB = rang[0]?.kennzahlen.beitraege || 1;
const rangHtml = rang.map((v, i) => `<div class="bar vbar"><a href="${esc(v.id)}/">${esc(v.kurz)}</a><i class="${i < 3 ? 'hl' : ''}" style="width:${(v.kennzahlen.beitraege / maxB * 100).toFixed(1)}%"></i><em>${(v.kennzahlen.beitraege / 1000).toLocaleString("de-DE", { minimumFractionDigits: 1, maximumFractionDigits: 1 })}</em></div>`).join('\n');

const zeile = v => {
  const k = v.kennzahlen;
  return `<tr data-id="${esc(v.id)}" data-sp="${esc(v.sparten.join(' '))}" data-rf="${esc(v.rechtsform)}" data-b="${k.beitraege ?? ''}" data-w="${k.wachstum ?? ''}" data-k="${k.kunden ?? ''}" data-q="${esc([v.name, v.kurz, v.sitz, ...(v.marken || [])].join(' ').toLowerCase())}">
<th scope="row"><a href="${esc(v.id)}/">${esc(v.name)}</a><span>${esc(v.sitz)} · ${esc(RF[v.rechtsform])}</span></th>
<td class="num">${k.beitraege != null ? `${geld(k.beitraege)}${k.jahr !== RJ ? ` <small>(${k.jahr})</small>` : ''}` : '<span class="offen">offen</span>'}</td>
<td class="num">${pct(k.wachstum) ?? '<span class="offen">offen</span>'}</td>
<td class="num">${anzahl(k.kunden) ?? '<span class="offen">offen</span>'}</td>
<td class="tags">${v.sparten.map(s => `<span>${esc(SP[s])}</span>`).join('')}</td>
</tr>`;
};

const m = db.markt.aufsicht_bafin;
const uebersicht = kopf('Versicherer-Datenbank: Steckbriefe der Versicherer in Deutschland – Versicherungs News Kompakt',
  'Steckbriefe der großen Versicherungsgruppen in Deutschland: Sparten, Beitragseinnahmen, Wachstum, Kunden und Mitarbeitende, jede Zahl mit Quelle.', 1) + `
<main>
<section class="band"><div class="in vdb-head">
<div>
<span class="kick">Datenbank · Stand ${stand}</span>
<h1>Versicherer in Deutschland: Wer wie groß ist und womit er wächst</h1>
<p class="sum">Für jede Versicherungsgruppe ein Steckbrief mit Sparten, Beitragseinnahmen, Wachstum, Kunden, Mitarbeitenden und Ergebnis. Jede Zahl hat ein Jahr und eine Quelle. Was wir noch nicht belegen konnten, steht als „offen“ da und wird nachgetragen.</p>
</div>
<div class="box vdb-markt">
<h3>${m.gesamt} Unternehmen unter BaFin-Aufsicht</h3>
<ul class="vfacts">
<li><b>${m.schaden_unfall}</b> Schaden- und Unfallversicherer</li>
<li><b>${m.leben}</b> Lebensversicherer</li>
<li><b>${m.kranken}</b> private Krankenversicherer</li>
<li><b>${m.pensionskassen + m.pensionsfonds}</b> Pensionskassen und -fonds</li>
</ul>
<p class="meta">Stand ${db.markt.jahr}. Quelle: <a href="${esc(db.markt.quelle.url)}">${esc(db.markt.quelle.titel)}</a></p>
</div>
</div></section>

<section class="band vdb-rang"><div class="in">
<h2>Beitragseinnahmen ${RJ} in Mrd. Euro</h2>
<p class="meta">Nur Gruppen, für die ein belegter Gesamtwert ${RJ} vorliegt. Die Gruppen melden unterschiedlich abgegrenzt (mit oder ohne Rückversicherung und Ausland), siehe Hinweis im jeweiligen Steckbrief. Allianz, Generali und ERGO fehlen hier noch, weil ihr Deutschland-Wert für ${RJ} noch geprüft wird.</p>
<div class="bars">
${rangHtml}
</div>
</div></section>

<section class="sec band" id="liste"><div class="in">
<div class="tools vdb-tools">
<h2>Alle Steckbriefe <small id="anz">(${db.versicherer.length})</small></h2>
<div class="vdb-filter">
<input id="q" type="search" placeholder="Suchen, z. B. Köln oder CosmosDirekt" aria-label="Versicherer durchsuchen">
<select id="sp" aria-label="Sparte"><option value="">Alle Sparten</option>${Object.entries(SP).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select>
<select id="rf" aria-label="Rechtsform"><option value="">Alle Rechtsformen</option>${Object.entries(RF).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select>
</div>
</div>
<div class="vtab-wrap">
<table class="vtab">
<thead><tr><th scope="col">Versicherer</th><th scope="col" class="num"><button type="button" data-s="b">Beiträge</button></th><th scope="col" class="num"><button type="button" data-s="w">Wachstum</button></th><th scope="col" class="num"><button type="button" data-s="k">Kunden</button></th><th scope="col">Sparten</th></tr></thead>
<tbody id="tb">
${sortiert.map(zeile).join('\n')}
</tbody>
</table>
</div>
<p class="empty" id="leer" hidden>Kein Versicherer passt zu diesen Filtern.</p>
<p class="meta">Beiträge und Wachstum beziehen sich auf ${RJ}, sonst steht das Jahr dahinter. Die Rohdaten gibt es als <a href="../daten/versicherer.json">JSON-Datei</a>, damit sie sich auch maschinell abfragen lassen.</p>
</div></section>
</main>
${fuss(1)}<script>
const $=id=>document.getElementById(id),rows=[...document.querySelectorAll('#tb tr')];
let key='b',dir=-1;
function run(){
 const q=$('q').value.trim().toLowerCase(),sp=$('sp').value,rf=$('rf').value;let n=0;
 rows.sort((a,b)=>{const x=a.dataset[key],y=b.dataset[key];if(x===''&&y==='')return 0;if(x==='')return 1;if(y==='')return -1;return (x-y)*dir;}).forEach(r=>{
  const ok=(!q||r.dataset.q.includes(q))&&(!sp||r.dataset.sp.split(' ').includes(sp))&&(!rf||r.dataset.rf===rf);
  r.hidden=!ok;if(ok)n++;$('tb').appendChild(r);});
 $('anz').textContent='('+n+')';$('leer').hidden=n>0;
 document.querySelectorAll('thead button').forEach(b=>b.closest('th').setAttribute('aria-sort',b.dataset.s===key?(dir<0?'descending':'ascending'):'none'));
}
['q','sp','rf'].forEach(id=>$(id).addEventListener('input',run));
document.querySelectorAll('thead button').forEach(b=>b.addEventListener('click',()=>{if(key===b.dataset.s)dir=-dir;else{key=b.dataset.s;dir=-1;}run();}));
run();
</script>
</body>
</html>
`;

// ---------- Steckbriefe ----------
const kachel = (label, wert, notiz) => `<div class="vk"><span>${esc(label)}</span><b>${wert ? esc(wert) : '<i class="offen">offen</i>'}</b>${notiz ? `<small>${esc(notiz)}</small>` : ''}</div>`;

const steckbrief = v => {
  const k = v.kennzahlen;
  const sp = Object.entries(k.sparten || {});
  const spMax = Math.max(1, ...sp.map(([, w]) => w));
  const platz = rang.findIndex(r => r.id === v.id);
  const ld = { '@context': 'https://schema.org', '@type': 'Organization', name: v.name, address: { '@type': 'PostalAddress', addressLocality: v.sitz, addressCountry: 'DE' } };
  if (k.mitarbeitende) ld.numberOfEmployees = { '@type': 'QuantitativeValue', value: k.mitarbeitende };
  const beschreibung = `${v.name} im Steckbrief: Sitz ${v.sitz}, Sparten ${v.sparten.map(s => SP[s]).join(', ')}${k.beitraege ? `, Beitragseinnahmen ${k.jahr} ${geld(k.beitraege)}` : ''}. Mit Quellen.`;
  return kopf(`${v.name}: Steckbrief mit Zahlen ${k.jahr} – Versicherungs News Kompakt`, beschreibung, 2,
    `<script type="application/ld+json">${JSON.stringify(ld)}</script>\n`) + `
<main>
<section class="band"><div class="in vsb">
<nav class="meta crumbs" aria-label="Pfad"><a href="../../">Start</a> › <a href="../">Versicherer</a> › ${esc(v.kurz)}</nav>
<span class="kick">${esc(RF[v.rechtsform])}${platz >= 0 ? ` · Platz ${platz + 1} in unserer Datenbank nach Beiträgen ${RJ}` : ''}</span>
<h1>${esc(v.name)}</h1>
<p class="sum">${esc(v.rechtsform_text)}. Sitz: ${esc(v.sitz)}.</p>

<div class="vks">
${kachel(`Beitragseinnahmen ${k.jahr}`, geld(k.beitraege), k.beitraege_vorjahr ? `Vorjahr ${geld(k.beitraege_vorjahr)}` : null)}
${kachel('Wachstum', pct(k.wachstum), k.wachstum != null ? 'zum Vorjahr' : null)}
${kachel('Kunden', anzahl(k.kunden), k.kunden_hinweis || null)}
${kachel('Mitarbeitende', anzahl(k.mitarbeitende), k.mitarbeitende_hinweis || null)}
${kachel('Ergebnis', geld(k.ergebnis), k.ergebnis_art || null)}
</div>
${k.beitraege_hinweis ? `<p class="meta vhin">${esc(k.beitraege_hinweis)}</p>` : ''}

<div class="grid vsb-grid">
<div>
<h2>Sparten und Beiträge ${k.jahr}</h2>
<div class="tags vtags">${v.sparten.map(s => `<span>${esc(SP[s])}</span>`).join('')}</div>
${sp.length ? `<div class="bars">${sp.sort((a, b) => b[1] - a[1]).map(([s, w]) => `<div class="bar vbar"><span>${esc(SP[s])}</span><i style="width:${(w / spMax * 100).toFixed(1)}%"></i><em>${geld(w)}</em></div>`).join('')}</div>${k.sparten_hinweis ? `<p class="meta">${esc(k.sparten_hinweis)}</p>` : ''}` : '<p class="meta">Beiträge je Sparte sind noch offen.</p>'}
${v.verlauf?.length > 1 ? `<h2>Entwicklung</h2><table class="vtab vverlauf"><thead><tr><th scope="col">Jahr</th><th scope="col" class="num">Beitragseinnahmen</th></tr></thead><tbody>${v.verlauf.map(r => `<tr><td>${r.jahr}</td><td class="num">${geld(r.beitraege)}</td></tr>`).join('')}</tbody></table>` : ''}
${v.offen?.length ? `<h2>Noch offen</h2><p>Diese Angaben tragen wir nach, sobald eine belastbare Quelle vorliegt: ${esc(v.offen.join(', '))}.</p>` : ''}
</div>
<aside class="box">
<h3>Profil</h3>
<dl class="vdl">
<dt>Sitz</dt><dd>${esc(v.sitz)}</dd>
<dt>Rechtsform</dt><dd>${esc(v.rechtsform_text)}</dd>
<dt>Leitung</dt><dd>${v.leitung ? esc(v.leitung) : '<i class="offen">offen</i>'}</dd>
<dt>Vertrieb</dt><dd>${esc(v.vertrieb || '')}</dd>
<dt>Marken und Gesellschaften</dt><dd>${esc((v.marken || []).join(', '))}</dd>
</dl>
<h3>Quellen</h3>
<ul class="vq">${v.quellen.map(q => `<li><a href="${esc(q.url)}">${esc(q.titel)}</a><span>${datum(q.datum)}</span></li>`).join('')}</ul>
<p class="meta">Steckbrief-Stand: ${stand}. Fehler gefunden? Schreiben Sie uns über das <a href="../../impressum/">Impressum</a>.</p>
</aside>
</div>
</div></section>
</main>
${fuss(2)}</body>
</html>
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
console.log(`${db.versicherer.length} Steckbriefe und Übersicht geschrieben.`);
