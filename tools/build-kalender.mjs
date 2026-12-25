// Branchenkalender: Messen, Bilanztermine, Gesetze und Fristen der Versicherungsbranche.
// Eingabe:  daten/termine.json (eine Zeile je Termin, jede mit Quelle)
// Ausgabe:  kalender/index.html, kalender/termine.ics (alle) und kalender/<art>.ics (zum Abonnieren im eigenen Kalender)
// Aufruf:   node tools/build-kalender.mjs (läuft auch am Ende von build-start.mjs und damit täglich per GitHub Action)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { kopf, fuss, esc, datum, SITE } from './seite.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const { termine, stand } = JSON.parse(readFileSync(ROOT + 'daten/termine.json', 'utf8'));
const HEUTE = process.env.HEUTE || new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Berlin' });
const ARTEN = { messe: 'Messen und Kongresse', zahlen: 'Zahlen der Versicherer', gesetz: 'Neue Gesetze', frist: 'Fristen der Aufsicht', kunden: 'Stichtage für Kunden' };
const EINZELN = { messe: 'Messe / Kongress', zahlen: 'Zahlen', gesetz: 'Gesetz', frist: 'Frist', kunden: 'Stichtag' };
const TAG = /^\d{4}-\d{2}-\d{2}$/;
for (const t of termine) {
  if (!ARTEN[t.art]) throw new Error(`termine.json: ${t.titel}: art „${t.art}“ unbekannt`);
  if (!TAG.test(t.ab) || (t.bis && (!TAG.test(t.bis) || t.bis < t.ab))) throw new Error(`termine.json: ${t.titel}: Datum prüfen`);
  if (!/^https:/.test(t.url || '')) throw new Error(`termine.json: ${t.titel}: Quelle fehlt`);
}
const L = [...termine].sort((a, b) => a.ab.localeCompare(b.ab) || a.titel.localeCompare(b.titel, 'de'));
const ende = t => t.bis || t.ab;
const kommend = L.filter(t => ende(t) >= HEUTE), vorbei = L.filter(t => ende(t) < HEUTE).reverse();
const d = (iso, o) => new Date(iso + 'T12:00:00Z').toLocaleDateString('de-DE', { timeZone: 'UTC', ...o });
const slug = s => s.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const wann = t => t.bis ? `${d(t.ab, { weekday: 'short' })} bis ${d(t.bis, { weekday: 'short' })}` : d(t.ab, { weekday: 'long' });
const tage = t => !t.bis ? d(t.ab, { day: 'numeric' }) + '.' : t.ab.slice(0, 7) === t.bis.slice(0, 7) ? `${+t.ab.slice(8)}.–${+t.bis.slice(8)}.` : `${+t.ab.slice(8)}.–${+t.bis.slice(8)}.${+t.bis.slice(5, 7)}.`;

const zeile = t => `<li class="kd-t" data-art="${t.art}"><div class="kd-d"><b>${tage(t)}</b><span>${wann(t)}</span></div><div><p class="kd-a kd-${t.art}">${EINZELN[t.art]}</p><h3>${esc(t.titel)}</h3>${t.ort ? `<p>${esc(t.ort)}</p>` : ''}${t.text ? `<p>${esc(t.text)}</p>` : ''}<p class="meta">Quelle: <a href="${esc(t.url)}" rel="noopener">${esc(t.quelle)}</a></p></div></li>`;
const monate = T => [...new Set(T.map(t => t.ab.slice(0, 7)))].map(m => `<section class="kd-m"><h2>${datum(m)}</h2><ul class="kd-l">${T.filter(t => t.ab.startsWith(m)).map(zeile).join('\n')}</ul></section>`).join('\n');

// ---------- Kalenderdateien (iCalendar, RFC 5545) ----------
const icsText = s => s.replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\n/g, '\\n');
const falten = z => { const out = []; let s = '', n = 0; for (const c of z) { const b = Buffer.byteLength(c); if (n + b > 73) { out.push(s); s = ' '; n = 1; } s += c; n += b; } return [...out, s].join('\r\n'); };
const plus1 = iso => new Date(Date.parse(iso) + 864e5).toISOString().slice(0, 10);
const kompakt = iso => iso.replace(/-/g, '');
const ics = (name, T) => ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Versicherungs News Kompakt//Branchenkalender//DE', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', `X-WR-CALNAME:${icsText(name)}`, 'REFRESH-INTERVAL;VALUE=DURATION:P1D', 'X-PUBLISHED-TTL:P1D',
  ...T.flatMap(t => ['BEGIN:VEVENT', `UID:${t.ab.slice(0, 4)}-${slug(t.titel)}@versicherungs-news-kompakt.de`, `DTSTAMP:${kompakt(stand)}T000000Z`, `DTSTART;VALUE=DATE:${kompakt(t.ab)}`, `DTEND;VALUE=DATE:${kompakt(plus1(ende(t)))}`,
    `SUMMARY:${icsText(t.titel)}`, ...(t.ort ? [`LOCATION:${icsText(t.ort)}`] : []), `DESCRIPTION:${icsText(`${t.text ? t.text + '\n' : ''}Quelle: ${t.quelle}, ${t.url}\nBranchenkalender: ${SITE}/kalender/`)}`, 'TRANSP:TRANSPARENT', 'END:VEVENT']),
  'END:VCALENDAR'].map(falten).join('\r\n') + '\r\n';
mkdirSync(ROOT + 'kalender', { recursive: true });
writeFileSync(ROOT + 'kalender/termine.ics', ics('Versicherungsbranche: alle Termine', L));
for (const [a, n] of Object.entries(ARTEN)) writeFileSync(ROOT + `kalender/${a}.ics`, ics(`Versicherungsbranche: ${n}`, L.filter(t => t.art === a)));

// ---------- Seite ----------
const jahre = [...new Set(L.map(t => t.ab.slice(0, 4)))].join('/');
const ld = { '@context': 'https://schema.org', '@graph': kommend.filter(t => t.art === 'messe').map(t => ({ '@type': 'BusinessEvent', name: t.titel, startDate: t.ab, endDate: ende(t), eventStatus: 'https://schema.org/EventScheduled', location: { '@type': 'Place', name: t.ort, address: t.ort }, url: t.url })) };
const host = SITE.replace('https://', '');
writeFileSync(ROOT + 'kalender/index.html', kopf(`Branchenkalender Versicherung ${jahre}: Messen, Zahlen, Fristen – Versicherungs News Kompakt`, `${L.length} Termine der Versicherungsbranche ${jahre}: Messen und Kongresse, Bilanztermine, neue Gesetze und Fristen der BaFin. Jeder Termin mit Quelle, kostenlos zum Abonnieren im eigenen Kalender.`, 1,
  `<link rel="canonical" href="${SITE}/kalender/">\n<link rel="alternate" type="text/calendar" title="Branchenkalender" href="${SITE}/kalender/termine.ics">\n<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>\n`, '') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../">Start</a> › Branchenkalender</p><p class="kicker">Branchenkalender Versicherung</p><h1>Was steht ${jahre} in der Branche an?</h1>
<p class="lead">${L.length} Termine: Messen und Kongresse, Zahlen der Versicherer, neue Gesetze und wichtige Fristen. Jeder Termin mit Quelle.</p>
<p class="pr-filter" role="group" aria-label="Art des Termins"><button type="button" class="chip" data-a="" aria-pressed="true">Alle ${L.length}</button>${Object.entries(ARTEN).map(([a, n]) => `<button type="button" class="chip" data-a="${a}" aria-pressed="false">${n} ${L.filter(t => t.art === a).length}</button>`).join('')}</p>
<div class="scard kd-abo"><h2>In den eigenen Kalender übernehmen</h2><p>Mit dem Abo stehen alle Termine in Outlook, Apple Kalender oder Google Kalender. Neue und verschobene Termine kommen von selbst dazu. Wer oben eine Art auswählt, abonniert nur diese.</p>
<p class="bt-aktion"><a class="btn primary" id="kd-abo" href="webcal://${host}/kalender/termine.ics">Kalender abonnieren</a> <a class="btn" id="kd-datei" href="termine.ics" download>Als Datei laden</a></p>
<p class="meta">Für Google Kalender: „Weitere Kalender“, dann „Per URL“ und diese Adresse einfügen: <span id="kd-url">${SITE}/kalender/termine.ics</span></p></div>
</section>
<div id="kd-kommend">${monate(kommend)}</div>
${vorbei.length ? `<details class="scard"><summary><b>Vergangene Termine (${vorbei.length})</b></summary><ul class="kd-l">${vorbei.map(t => zeile(t).replace('<div class="kd-d"><b>', `<div class="kd-d"><b>${d(t.ab, { month: 'short' })} `)).join('\n')}</ul></details>` : ''}
<h2>Gut zu wissen</h2>
<p>Alle Angaben haben wir am ${datum(stand)} geprüft. Unternehmen und Veranstalter können Termine verschieben, verbindlich ist deshalb die verlinkte Quelle. Die Liste ist nicht vollständig. Fehlt ein Termin, schreiben Sie uns über das <a href="../impressum/">Impressum</a>. Die Daten gibt es auch als <a href="../daten/termine.json">JSON</a>.</p>
</main>
${fuss(1)}<script>
(()=>{const B=[...document.querySelectorAll('.pr-filter button')],K=[...document.querySelectorAll('.kd-t')];
B.forEach(b=>b.addEventListener('click',()=>{const a=b.dataset.a,f=(a||'termine')+'.ics';B.forEach(x=>x.setAttribute('aria-pressed',x===b));K.forEach(k=>k.style.display=!a||k.dataset.art===a?'':'none');
document.querySelectorAll('.kd-m').forEach(s=>s.hidden=![...s.querySelectorAll('.kd-t')].some(k=>k.style.display!=='none'));
document.getElementById('kd-abo').href='webcal://${host}/kalender/'+f;document.getElementById('kd-datei').href=f;document.getElementById('kd-url').textContent='${SITE}/kalender/'+f;}));})();
</script>
</body></html>
`);
console.log(`Branchenkalender: ${L.length} Termine (${kommend.length} kommend).`);
