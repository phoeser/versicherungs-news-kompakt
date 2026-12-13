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

const SITE = 'https://versicherungs-news-kompakt.de';
const ICON = 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Crect width=%2232%22 height=%2232%22 rx=%227%22 fill=%22%230c0a16%22/%3E%3Cpath d=%22M8 9.5a2.5 2.5 0 0 1 2.5-2.5h11a2.5 2.5 0 0 1 2.5 2.5v9a2.5 2.5 0 0 1-2.5 2.5H15l-4.6 3.8V21a2.4 2.4 0 0 1-2.4-2.5z%22 fill=%22none%22 stroke=%22%238f6bff%22 stroke-width=%222.3%22 stroke-linejoin=%22round%22/%3E%3Cpath d=%22M12 12.4h8M12 16.2h5%22 stroke=%22%23c38bff%22 stroke-width=%222.1%22 stroke-linecap=%22round%22/%3E%3Ccircle cx=%2224.4%22 cy=%2224.2%22 r=%222.7%22 fill=%22%238f6bff%22 stroke=%22%230c0a16%22 stroke-width=%221.4%22/%3E%3C/svg%3E';
const kopf = (titel, beschreibung, tiefe, extra = '') => {
  const up = '../'.repeat(tiefe);
  return `<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(titel)}</title><meta name="description" content="${esc(beschreibung)}"><meta name="theme-color" content="#0c0a16">
<meta property="og:type" content="website"><meta property="og:site_name" content="Versicherungs News Kompakt"><meta property="og:title" content="${esc(titel)}"><meta property="og:description" content="${esc(beschreibung)}"><meta property="og:image" content="${SITE}/img/cover.png">
<link rel="icon" href="${ICON}">
<link rel="stylesheet" href="${up}style.css"><link rel="stylesheet" href="${up}versicherer.css"><script>try{var t=localStorage.getItem('vnk-theme');if(t)document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>
${extra}</head><body>
<header class="top"><div class="wrap"><a class="brand" href="${up}"><img src="${ICON}" alt=""><span>Versicherungs News <b>Kompakt</b></span></a>
<nav class="links"><a href="${up}#meldungen">Nachrichten</a><a href="${up}#folgen">Folgen</a><a href="${up}versicherer/" aria-current="page">Versicherer</a><a href="${up}#weitere-podcasts" class=hide-s>Weitere Podcasts</a></nav>
<button class="theme" onclick="vnkTheme()" aria-label="Hell/Dunkel umschalten" title="Hell/Dunkel"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button></div></header>
`;
};
const fuss = tiefe => {
  const up = '../'.repeat(tiefe);
  return `<footer><div class="wrap"><div class="cols">
<div><a class="brand" href="${up}" style="margin-bottom:10px"><span>Versicherungs News <b>Kompakt</b></span></a><p style="margin:8px 0 0;max-width:38ch">Die Nachrichten der Versicherungswirtschaft, Montag bis Freitag als Podcast und Portal. Jede Meldung mit Quelle.</p></div>
<div><h4>Entdecken</h4><ul><li><a href="${up}#meldungen">Nachrichten</a></li><li><a href="${up}#folgen">Folgen</a></li><li><a href="${up}versicherer/">Versicherer-Datenbank</a></li><li><a href="${up}daten/versicherer.json">Rohdaten als JSON</a></li></ul></div>
<div><h4>Rechtliches</h4><ul><li><a href="${up}impressum/">Impressum</a></li><li><a href="${up}datenschutz/">Datenschutz</a></li></ul></div>
</div><div class="copy">© 2026 Paul Höser · Versicherungs News Kompakt</div></div></footer>
<script>function vnkTheme(){var r=document.documentElement,n=(r.getAttribute('data-theme')||'dark')==='light'?'dark':'light';r.setAttribute('data-theme',n);try{localStorage.setItem('vnk-theme',n)}catch(e){}}</script>
`;
};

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
console.log(`${db.versicherer.length} Steckbriefe und Übersicht geschrieben.`);
