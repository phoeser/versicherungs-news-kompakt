// Baut die Versicherer-Datenbank aus daten/versicherer.json:
//   versicherer/index.html        Übersicht mit Suche, Filtern und Ranking
//   versicherer/<id>/index.html   ein Steckbrief je Versicherer
// Aufruf im Repo-Ordner: node tools/build-versicherer.mjs
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const db = JSON.parse(readFileSync(join(root, 'daten/versicherer.json'), 'utf8'));
const SP = db.sparten, RF = db.rechtsformen;

import { esc, de, geld, anzahl, pct, datum, SITE, ICON, kopf, fuss, SORT_JS } from './seite.mjs';
import { schreiben as ranglistenSchreiben } from './build-ranglisten.mjs';
import { schreiben as vergleichSchreiben, SUCHFELD } from './build-vergleich.mjs';
import { schreiben as downloadsSchreiben } from './build-downloads.mjs';
import { wechselVon } from './build-personalien.mjs';
import { schreiben as gesellschaftenSchreiben, gruppenTabelle, marktZahlen, gruppenSumme, gesellschaftenListe, gesellschaftenStatistik } from './build-gesellschaften.mjs';
const stand = datum(db.stand);

// Ranking: Summe der deutschen Erstversicherungsgesellschaften laut BaFin, für alle Gruppen nach derselben Methode
const RJ = 2025;
const BS = Object.fromEntries(db.versicherer.map(v => [v.id, gruppenSumme(v.id)]));
const rang = db.versicherer.filter(v => BS[v.id]).sort((a, b) => BS[b.id].b - BS[a.id].b);
const sortiert = [...db.versicherer].sort((a, b) => (BS[b.id]?.b ?? -1) - (BS[a.id]?.b ?? -1) || a.name.localeCompare(b.name, 'de'));


// ---------- Übersicht ----------
const zahl1 = m => (m / 1000).toLocaleString('de-DE', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const maxB = BS[rang[0]?.id]?.b || 1;
const balken = (label, wert, max, text) => `<div class="bar vbar">${label}<i><em style="width:${(wert / max * 100).toFixed(1)}%"></em></i><span class="vw">${text}</span></div>`;
const rangHtml = rang.map(v => balken(`<a href="${esc(v.id)}/">${esc(v.kurz)}</a>`, BS[v.id].b, maxB, zahl1(BS[v.id].b))).join('\n');
const OFFEN = '<span class="offen">offen</span>';

const zeile = v => {
  const k = v.kennzahlen, bs = BS[v.id];
  return `<tr data-id="${esc(v.id)}" data-sp="${esc(v.sparten.join(' '))}" data-rf="${esc(v.rechtsform)}" data-b="${bs?.b ?? ''}" data-w="${bs?.w ?? ''}" data-kb="${k.beitraege ?? ''}" data-k="${k.kunden ?? ''}" data-q="${esc([v.name, v.kurz, v.sitz, ...(v.marken || [])].join(' ').toLowerCase())}">
<th scope="row"><a href="${esc(v.id)}/">${esc(v.name)}</a><span>${esc(v.sitz)} · ${esc(RF[v.rechtsform])}</span></th>
<td class="num" data-l="Beiträge ${RJ} (BaFin)">${bs ? `${geld(bs.b)}` : OFFEN}</td>
<td class="num" data-l="Wachstum (BaFin)">${pct(bs?.w) ?? '–'}</td>
<td class="num" data-l="Konzernangabe">${k.beitraege != null ? `${geld(k.beitraege)}${k.jahr !== RJ ? ` <small>(${k.jahr})</small>` : ''}` : OFFEN}</td>
<td class="num" data-l="Kunden">${anzahl(k.kunden) ?? OFFEN}</td>
<td>${v.sparten.map(s => `<span class="chip">${esc(SP[s])}</span>`).join('')}</td>
</tr>`;
};

const m = db.markt.aufsicht_bafin;
const ST = gesellschaftenStatistik();
const ART_KACHELN = [['schaden_unfall', 'Schaden- und Unfallversicherer'], ['leben', 'Lebensversicherer'], ['kranken', 'private Krankenversicherer'], ['pensionskasse', 'Pensionskassen'], ['pensionsfonds', 'Pensionsfonds'], ['rueck', 'Rückversicherer'], ['sterbekasse', 'Sterbekassen']];
if (ART_KACHELN.reduce((s, [t]) => s + ST.z(t), 0) !== ST.aktivBund) throw new Error('Kacheln ergeben nicht die Gesamtzahl');
const GL = gesellschaftenListe('', 'x');
const uebersicht = kopf('Versicherer-Datenbank: Steckbriefe der Versicherer in Deutschland – Versicherungs News Kompakt',
  'Steckbriefe der großen Versicherungsgruppen in Deutschland: Sparten, Beitragseinnahmen, Wachstum, Kunden und Mitarbeitende, jede Zahl mit Quelle.', 1, `<link rel="canonical" href="${SITE}/versicherer/">\n<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@type': 'Dataset', name: 'Versicherer-Datenbank Deutschland', description: 'Kennzahlen aller Versicherungsunternehmen unter Aufsicht in Deutschland (BaFin-Erstversicherungsstatistik, BaFin-Beschwerdestatistik, Solvenzquoten aus den SFCR-Berichten) und Steckbriefe der Versicherungsgruppen, jede Zahl mit Quelle und Jahr.', url: `${SITE}/versicherer/`, inLanguage: 'de', isAccessibleForFree: true, creator: { '@type': 'Organization', name: 'Versicherungs News Kompakt', url: SITE }, temporalCoverage: '2021/2025', spatialCoverage: 'Deutschland', distribution: [...['versicherer', 'gesellschaften', 'ranglisten', 'sfcr'].map(n => ({ '@type': 'DataDownload', encodingFormat: 'application/json', contentUrl: `${SITE}/daten/${n}.json` })), ...['gesellschaften', 'sparten', 'ranglisten', 'beschwerden'].map(n => ({ '@type': 'DataDownload', encodingFormat: 'text/csv', contentUrl: `${SITE}/daten/${n}.csv` }))] })}</script>\n`) + `
<main class="wrap">
<section class="vhero">
<p class="kicker">Versicherer-Datenbank · Stand ${stand}</p>
<h1>Versicherer in Deutschland: <span class="g">wer wie groß ist</span> und womit er wächst</h1>
<p class="lead">Für jede Versicherungsgruppe ein Steckbrief mit Sparten, Beitragseinnahmen, Wachstum, Kunden, Mitarbeitenden und Ergebnis. Jede Zahl hat ein Jahr und eine Quelle. Was wir noch nicht belegen konnten, steht als „offen“ da und wird nachgetragen.</p>
${SUCHFELD('../')}
<ul class="stats">
<li><a class="vkachel vk-gesamt" href="gesellschaften/?aktiv=1"><b>${ST.aktivBund}</b><span>Versicherer, geschäftstätig unter BaFin-Aufsicht</span><small>alle in der Liste ›</small></a></li>
${ART_KACHELN.map(([t, name]) => `<li><a class="vkachel" href="gesellschaften/?art=${t}&amp;aktiv=1"><b>${ST.z(t)}</b><span>${name}</span><small>Liste ›</small></a></li>`).join('\n')}
</ul>
<p class="meta vsrc">${ART_KACHELN.map(([t]) => ST.z(t)).join(' + ')} = ${ST.aktivBund}. Gezählt sind alle Gesellschaften der BaFin-Erstversicherungsstatistik ${db.markt.jahr}, die unter Bundesaufsicht stehen und noch Geschäft zeichnen. Quelle: <a href="${esc(ST.quelle.url)}">${esc(ST.quelle.titel)}</a></p>
<details class="meta vsrc"><summary>Warum andere Quellen andere Zahlen nennen</summary>
<p>Der BaFin-Jahresbericht nennt ${m.gesamt} beaufsichtigte Unternehmen (<a href="${esc(db.markt.quelle.url)}">${esc(db.markt.quelle.titel)}</a>), weil er nur Schaden- und Unfall-, Lebens- und Krankenversicherer, Pensionskassen und Pensionsfonds zählt, ohne Rückversicherer und Sterbekassen, und einen anderen Stichtag hat. Insgesamt enthält unsere Datenbank ${ST.gesamt} Gesellschaften: Zu den ${ST.aktivBund} oben kommen ${ST.land} Unternehmen unter Landesaufsicht und ${ST.inaktiv} Gesellschaften, die kein Neugeschäft mehr zeichnen oder im Berichtsjahr aufgegangen sind.</p></details>
</section>

<div class="vsp-grid vstart">
<a class="card vsp" href="gesellschaften/"><p class="kicker">Neu</p><h3>Alle Gesellschaften</h3><p class="meta">Jede Versicherungsgesellschaft mit eigener Seite, auch solche unter Landesaufsicht oder in Abwicklung: Beiträge, Kosten- und Schadenquoten, Sparten, Beschwerden.</p></a>
<a class="card vsp" href="ranglisten/"><p class="kicker">Neu</p><h3>Ranglisten</h3><p class="meta">Combined Ratio je Sparte, Solvenzquoten, Kosten, Wachstum und Beschwerden: wer vorne liegt und wer hinten.</p></a>
<a class="card vsp" href="vergleich/"><p class="kicker">Neu</p><h3>Zwei Versicherer vergleichen</h3><p class="meta">Zwei Gesellschaften nebeneinander: Beiträge, Wachstum, Combined Ratio je Sparte, Kosten, Solvenzquote, Beschwerden.</p></a>
<a class="card vsp" href="sparten/"><p class="kicker">Neu</p><h3>Spartenvergleiche</h3><p class="meta">Kfz, Haftpflicht, Wohngebäude, Hausrat, Rechtsschutz, Leben, Kranken: alle Anbieter mit denselben Kennzahlen.</p></a>
<a class="card vsp" href="daten/"><p class="kicker">Download</p><h3>Rohdaten und MCP-Server</h3><p class="meta">Alle Werte als CSV für Excel und als JSON, dazu der MCP-Server für KI-Assistenten mit Konfigurationsdatei und Plugin.</p></a>
</div>

<div class="sec-head"><div><p class="kicker">Ranking</p><h2>Beiträge ${RJ} der deutschen Erstversicherer je Gruppe, in Mrd. Euro</h2></div></div>
<div class="scard">
${rangHtml}
<p class="meta vnote">Methode: Summe der verdienten Brutto-Beiträge ${RJ} aller deutschen Erstversicherungsgesellschaften der Gruppe laut BaFin-Erstversicherungsstatistik (Leben, Kranken, Schaden/Unfall). So rechnen wir alle Gruppen gleich. Das ist keine Konzernbilanz: Rückversicherer, Pensionskassen, Pensionsfonds, Sterbekassen und Auslandstöchter fehlen. Enthalten ist dagegen das Geschäft der Industrieversicherer über ausländische Niederlassungen (etwa Allianz Global SE, HDI Global, Zurich Insurance Europe). Die Zahl, die der Konzern selbst nennt, steht als „Konzernangabe“ in der Tabelle und im Steckbrief.</p>
</div>

<div class="sec-head" id="liste"><div><p class="kicker">Alle Steckbriefe</p><h2>Gruppen und Gesellschaften <small class="vanz" id="anz"></small></h2></div><a href="daten/">Rohdaten und Downloads</a></div>
<div class="vtabs" role="tablist"><button type="button" role="tab" id="tab-g" aria-controls="pan-g" aria-selected="true">${db.versicherer.length} Gruppen</button><button type="button" role="tab" id="tab-x" aria-controls="pan-x" aria-selected="false">${ST.gesamt} Gesellschaften</button></div>
<div id="pan-g" role="tabpanel" aria-labelledby="tab-g">
<div class="sfilter">
<input id="q" type="search" placeholder="Suchen, z. B. Köln oder CosmosDirekt" aria-label="Versicherer durchsuchen">
<select id="sp" aria-label="Sparte"><option value="">Alle Sparten</option>${Object.entries(SP).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select>
<select id="rf" aria-label="Rechtsform"><option value="">Alle Rechtsformen</option>${Object.entries(RF).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select>
</div>
<div class="vtab-wrap">
<table class="vtab" id="gtab">
<thead><tr><th scope="col">Versicherer</th><th scope="col" class="num"><button type="button" data-s="b">Beiträge ${RJ} (BaFin)</button></th><th scope="col" class="num"><button type="button" data-s="w">Wachstum</button></th><th scope="col" class="num"><button type="button" data-s="kb">Konzernangabe</button></th><th scope="col" class="num"><button type="button" data-s="k">Kunden</button></th><th scope="col">Sparten</th></tr></thead>
<tbody id="tb">
${sortiert.map(zeile).join('\n')}
</tbody>
</table>
</div>
<p class="meta" id="leer" hidden>Kein Versicherer passt zu diesen Filtern.</p>
<p class="meta vfoot">Beiträge ${RJ} (BaFin) und Wachstum: Summe der deutschen Erstversicherungsgesellschaften der Gruppe, für alle Gruppen gleich gerechnet. Konzernangabe: Beitragseinnahmen, wie sie die Gruppe selbst veröffentlicht (Abgrenzung je nach Konzern unterschiedlich, Jahr in Klammern, wenn nicht ${RJ}). Kunden: Angabe der Gruppe mit Quelle im Steckbrief.</p>
</div>
<div id="pan-x" role="tabpanel" aria-labelledby="tab-x" hidden>
${GL.html}
</div>
</main>
${fuss(1)}<script>
const $=id=>document.getElementById(id),rows=[...document.querySelectorAll('#tb tr')],gt=$('gtab');
let key='b',dir=-1;
function run(){
 const q=$('q').value.trim().toLowerCase(),sp=$('sp').value,rf=$('rf').value;let n=0;
 rows.sort((a,b)=>{const x=a.dataset[key],y=b.dataset[key];if(x===''&&y==='')return 0;if(x==='')return 1;if(y==='')return -1;return (x-y)*dir;}).forEach(r=>{
  const ok=(!q||r.dataset.q.includes(q))&&(!sp||r.dataset.sp.split(' ').includes(sp))&&(!rf||r.dataset.rf===rf);
  r.hidden=!ok;if(ok)n++;$('tb').appendChild(r);});
 $('anz').textContent=n<rows.length?'· '+n+' gefiltert':'';$('leer').hidden=n>0;
 gt.querySelectorAll('thead button').forEach(b=>b.closest('th').setAttribute('aria-sort',b.dataset.s===key?(dir<0?'descending':'ascending'):'none'));
}
['q','sp','rf'].forEach(id=>$(id).addEventListener('input',run));
gt.querySelectorAll('thead button').forEach(b=>b.addEventListener('click',()=>{if(key===b.dataset.s)dir=-dir;else{key=b.dataset.s;dir=-1;}run();}));
run();
function zeig(x){['g','x'].forEach(t=>{$('tab-'+t).setAttribute('aria-selected',t===x);$('pan-'+t).hidden=t!==x;});$('anz').hidden=x!=='g';}
$('tab-g').addEventListener('click',()=>{zeig('g');history.replaceState(null,'',location.pathname+'#liste');});
$('tab-x').addEventListener('click',()=>{zeig('x');history.replaceState(null,'',location.pathname+'#gesellschaften');});
if(location.hash==='#gesellschaften')zeig('x');
${GL.js}
</script>
${SORT_JS}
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
<p class="kicker">${esc(RF[v.rechtsform])}${platz >= 0 ? ` · Platz ${platz + 1} nach Beiträgen ${RJ} (BaFin, deutsche Erstversicherer)` : ''}</p>
<h1>${esc(v.name)}</h1>
<p class="lead">${esc(v.rechtsform_text)}. Sitz: ${esc(v.sitz)}.</p>
<ul class="stats vstats">
${BS[v.id] ? kachel(`Beiträge ${RJ} laut BaFin`, geld(BS[v.id].b), `Summe von ${BS[v.id].n} deutschen Erstversicherern der Gruppe${BS[v.id].w != null ? `, ${pct(BS[v.id].w)} zum Vorjahr` : ''}`) : ''}
${kachel(`Beitragseinnahmen ${k.jahr} (Konzernangabe)`, geld(k.beitraege), k.beitraege_vorjahr ? `Vorjahr ${geld(k.beitraege_vorjahr)}` : null)}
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
${wechselVon(v.id)}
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
const rl = ranglistenSchreiben(out);
vergleichSchreiben(out, rl);
downloadsSchreiben(out, stand);
console.log(`${db.versicherer.length} Steckbriefe, ${gs.gesellschaften} Gesellschaften, ${gs.sparten} Spartenvergleiche, ${rl.length} Ranglisten und Übersicht geschrieben.`);

// ---------- Startseite, Nachrichtenarchiv, Folgen, llms.txt ----------
await import('./build-start.mjs');

// ---------- Sitemap ----------
{
  const urls = [];
  const lauf = (dir, rel) => {
    for (const e of readdirSync(dir, { withFileTypes: true })) {
      if (e.isDirectory()) lauf(join(dir, e.name), `${rel}${e.name}/`);
      else if (e.name === 'index.html') urls.push(rel);
    }
  };
  lauf(out, 'versicherer/');
  if (existsSync(join(root, 'avb'))) lauf(join(root, 'avb'), 'avb/'); // vorher: node tools/build-avb.mjs
  for (const d of ['meldungen', 'folgen', 'reports', 'presse', 'schadenfall', 'personalien', 'kalender', 'alttarif-check', 'lebenslagen', 'merkliste', 'ueber']) if (existsSync(join(root, d))) lauf(join(root, d), `${d}/`); // aus build-start.mjs
  const basis = ['', 'impressum/', 'datenschutz/'];
  // lastmod je Bereich aus dem Datenstand der jeweiligen Quelle
  const lies = p => { try { return JSON.parse(readFileSync(join(root, p), 'utf8')); } catch { return null; } };
  const avbStand = lies('daten/avb.json')?.stand, gesStand = lies('daten/gesellschaften.json')?.stand;
  const meld = (lies('daten/meldungen.json')?.meldungen || []).map(m => m.datum).sort().pop();
  const folgenD = Object.fromEntries((lies('daten/folgen.json')?.folgen || []).map(f => [`folgen/${f.nr}-${f.slug}/`, f.datum]));
  const neu = [meld, ...Object.values(folgenD)].filter(Boolean).sort().pop();
  const lastmod = u => folgenD[u] || (u === '' || u === 'meldungen/' || u === 'folgen/' || u === 'personalien/' || u === 'kalender/' ? neu : u.startsWith('avb/') || u.startsWith('reports/') || u.startsWith('schadenfall/') || u.startsWith('alttarif-check/') || u.startsWith('lebenslagen/') || u.startsWith('merkliste/') ? avbStand : /gesellschaft|sparten|ranglisten/.test(u) ? gesStand : u.startsWith('versicherer/') ? db.stand : '2026-12-13') || db.stand;
  const prio = u => u === '' ? '1.0' : u === 'versicherer/' || u === 'avb/' || u === 'meldungen/' ? '0.9' : /ranglisten|sparten|^avb\/([a-z]+\/)?$|^folgen\//.test(u) ? '0.8' : '0.6';
  const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${[...basis, ...urls.sort()].map(u => `<url><loc>${SITE}/${u}</loc><lastmod>${lastmod(u)}</lastmod><priority>${prio(u)}</priority></url>`).join('\n')}\n</urlset>\n`;
  writeFileSync(join(root, 'sitemap.xml'), xml);
  console.log(`Sitemap: ${basis.length + urls.length} Adressen.`);
}
