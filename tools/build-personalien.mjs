// Personal-Radar: Wer startet wann wo? Wechsel in Vorständen und Führung der Versicherungsbranche.
// Eingabe:  daten/personalien.json (eine Zeile je Person), daten/meldungen.json (Rubrik „Leute“ als Ergänzung), daten/versicherer.json
// Ausgabe:  personalien/index.html, personalien/feed.xml
// Aufruf:   node tools/build-personalien.mjs (läuft auch am Ende von build-start.mjs und damit täglich per GitHub Action)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { kopf, fuss, esc, datum, SITE } from './seite.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const HEUTE = process.env.HEUTE || new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Berlin' });
const HAUS = Object.fromEntries(lies('daten/versicherer.json').versicherer.map(v => [v.id, v.kurz]));
export const ARTEN = { neu: 'Neu im Amt', aufstieg: 'Aufstieg', geht: 'Geht' };
export const wechsel = lies('daten/personalien.json').wechsel;
for (const w of wechsel) {
  if (!ARTEN[w.art]) throw new Error(`personalien.json: ${w.name}: art „${w.art}“ unbekannt`);
  if (w.haus && !HAUS[w.haus]) throw new Error(`personalien.json: ${w.name}: haus „${w.haus}“ unbekannt`);
  if (w.ab && !/^\d{4}-\d{2}(-\d{2})?$/.test(w.ab)) throw new Error(`personalien.json: ${w.name}: ab „${w.ab}“ ist kein Datum`);
}
const { meldungen } = lies('daten/meldungen.json');
const bekannt = new Set(wechsel.map(w => w.url));
const nachname = w => w.name.split(' ').at(-1);
// Meldungen der Rubrik „Leute“, zu denen noch keine Zeile in personalien.json steht
const rest = meldungen.filter(m => m.rubrik === 'koepfe' && !bekannt.has(m.url) && !wechsel.some(w => m.titel.includes(nachname(w)))).sort((a, b) => b.datum.localeCompare(a.datum));

const ende = ab => ab.length === 7 ? `${ab}-31` : ab;
const nachName = (a, b) => a.firma.localeCompare(b.firma, 'de') || a.name.localeCompare(b.name, 'de');
const kommend = wechsel.filter(w => w.ab && ende(w.ab) >= HEUTE).sort((a, b) => ende(a.ab).localeCompare(ende(b.ab)) || nachName(a, b));
const vorbei = wechsel.filter(w => w.ab && ende(w.ab) < HEUTE).sort((a, b) => b.ab.localeCompare(a.ab) || nachName(a, b));
const ohne = wechsel.filter(w => !w.ab);
const gruppen = L => [...new Set(L.map(w => w.ab))].map(ab => [ab, L.filter(w => w.ab === ab)]);

const karte = (w, up) => `<article class="scard pr-k" data-art="${w.art}" data-haus="${w.haus ? esc(HAUS[w.haus].toLowerCase()) : ''}"><p class="pr-art pr-${w.art}">${ARTEN[w.art]}</p><h3>${esc(w.name)}</h3><p class="pr-f">${w.haus ? `<a href="${up}versicherer/${w.haus}/">${esc(w.firma)}</a>` : esc(w.firma)}</p><p>${esc(w.neu)}</p>${w.alt ? `<p class="meta">Bisher: ${esc(w.alt)}</p>` : ''}${w.hinweis ? `<p class="meta">Hinweis: ${esc(w.hinweis)}</p>` : ''}<p class="meta">Gemeldet am ${datum(w.gemeldet)}, <a href="${esc(w.url)}" rel="noopener">${esc(w.quelle)}</a></p></article>`;
const block = L => gruppen(L).map(([ab, W]) => `<section class="pr-g"><h3 class="pr-d">${ab.length === 7 ? '' : 'zum '}${datum(ab)} <small>${W.length} Wechsel</small></h3><div class="vsp-grid">${W.map(w => karte(w, '../')).join('\n')}</div></section>`).join('\n');

// Wechsel eines Konzerns für dessen Steckbrief (build-versicherer.mjs)
export const wechselVon = haus => {
  const L = wechsel.filter(w => w.haus === haus).sort((a, b) => (b.ab || b.gemeldet).localeCompare(a.ab || a.gemeldet)).slice(0, 8);
  return L.length ? `<h2>Personalwechsel</h2><ul>${L.map(w => `<li><b>${esc(w.name)}</b> (${esc(w.firma)}): ${esc(w.neu)}${w.ab ? `, ${datum(w.ab)}` : ''}. <a href="${esc(w.url)}" rel="noopener">${esc(w.quelle)}</a></li>`).join('')}</ul><p class="meta"><a href="../../personalien/">Alle Wechsel im Personal-Radar</a></p>` : '';
};

const in14 = new Date(Date.parse(HEUTE) + 14 * 864e5).toISOString().slice(0, 10);
const bald = kommend.filter(w => ende(w.ab) <= in14).length;
const ld = { '@context': 'https://schema.org', '@type': 'CollectionPage', name: 'Personal-Radar der Versicherungsbranche', url: `${SITE}/personalien/`, inLanguage: 'de-DE', dateModified: wechsel.map(w => w.gemeldet).sort().at(-1) };
mkdirSync(ROOT + 'personalien', { recursive: true });
writeFileSync(ROOT + 'personalien/index.html', kopf('Personal-Radar: Wechsel in der Versicherungsbranche – Versicherungs News Kompakt', `${wechsel.length} Personalwechsel bei Versicherern, Maklern und Verbänden, sortiert nach dem Tag des Wechsels. Wer kommt, wer aufsteigt, wer geht, jede Angabe mit Quelle.`, 1,
  `<link rel="canonical" href="${SITE}/personalien/">\n<link rel="alternate" type="application/rss+xml" title="Personal-Radar" href="${SITE}/personalien/feed.xml">\n<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>\n`, '') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../">Start</a> › Personal-Radar</p><p class="kicker">Personal-Radar</p><h1>Wer startet wann wo?</h1>
<p class="lead">Wechsel in Vorständen und Führungsteams der Versicherungsbranche, sortiert nach dem Tag, an dem sie wirksam werden.${bald > 1 ? ` In den nächsten 14 Tagen stehen ${bald} Wechsel an.` : ''}</p>
<div class="vsuche"><input id="pr-q" type="search" placeholder="Name oder Unternehmen" aria-label="Personalwechsel durchsuchen"></div>
<p class="pr-filter" role="group" aria-label="Art des Wechsels"><button type="button" class="chip" data-a="" aria-pressed="true">Alle ${wechsel.length}</button>${Object.entries(ARTEN).map(([a, t]) => `<button type="button" class="chip" data-a="${a}" aria-pressed="false">${t} ${wechsel.filter(w => w.art === a).length}</button>`).join('')}</p>
<p class="meta" id="pr-leer" hidden>Kein Wechsel passt zu dieser Auswahl.</p>
</section>
${kommend.length ? `<div class="pr-t"><h2>Demnächst</h2>\n${block(kommend)}</div>` : ''}
${vorbei.length ? `<div class="pr-t"><h2>Bereits wirksam</h2>\n${block(vorbei)}</div>` : ''}
${ohne.length ? `<div class="pr-t"><h2>Noch ohne Datum</h2>\n<div class="vsp-grid">${ohne.map(w => karte(w, '../')).join('\n')}</div></div>` : ''}
${rest.length ? `<h2>Weitere Meldungen über Menschen der Branche</h2><ul>${rest.slice(0, 30).map(m => `<li>${datum(m.datum)}: ${esc(m.titel)} (<a href="${esc(m.url)}" rel="noopener">${esc(m.quelle)}</a>)</li>`).join('\n')}</ul>` : ''}
<h2>So entsteht der Radar</h2>
<p>Grundlage sind Mitteilungen der Unternehmen und Berichte der Fachpresse. Erfasst werden nur berufliche Angaben. Die Liste ist nicht vollständig. Fehlt ein Wechsel oder stimmt etwas nicht, schreiben Sie uns über das <a href="../impressum/">Impressum</a>. Neue Einträge gibt es auch als <a href="feed.xml">RSS-Feed</a> und die Daten als <a href="../daten/personalien.json">JSON</a>.</p>
</main>
${fuss(1)}<script>
(()=>{const q=document.getElementById('pr-q'),B=[...document.querySelectorAll('.pr-filter button')],K=[...document.querySelectorAll('.pr-k')],L=document.getElementById('pr-leer');let art='';
const los=()=>{const w=q.value.toLowerCase().split(/\\s+/).filter(Boolean);let n=0;for(const k of K){const t=k.textContent.toLowerCase()+k.dataset.haus,ok=(!art||k.dataset.art===art)&&w.every(x=>t.includes(x));k.style.display=ok?'':'none';n+=ok;}
for(const s of document.querySelectorAll('.pr-g,.pr-t'))s.hidden=![...s.querySelectorAll('.pr-k')].some(k=>k.style.display!=='none');L.hidden=n>0;};
q.addEventListener('input',los);B.forEach(b=>b.addEventListener('click',()=>{art=b.dataset.a;B.forEach(x=>x.setAttribute('aria-pressed',x===b));los();}));})();
</script>
</body></html>
`);
const zeit = d => new Date(d + 'T06:30:00+01:00').toUTCString();
const slug = s => s.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss').replace(/[^a-z0-9]+/g, '-');
writeFileSync(ROOT + 'personalien/feed.xml', `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>Personal-Radar der Versicherungsbranche</title><link>${SITE}/personalien/</link><description>Wechsel in Vorständen und Führungsteams, jede Angabe mit Quelle.</description><language>de-DE</language><atom:link href="${SITE}/personalien/feed.xml" rel="self" type="application/rss+xml"/>
${[...wechsel].sort((a, b) => b.gemeldet.localeCompare(a.gemeldet)).slice(0, 60).map(w => `<item><title>${esc(`${w.name}: ${w.firma}, ${w.neu}`)}</title><link>${SITE}/personalien/</link><guid isPermaLink="false">vnk-person-${w.gemeldet}-${slug(w.name)}</guid><pubDate>${zeit(w.gemeldet)}</pubDate><description>${esc(`${ARTEN[w.art]}${w.ab ? `, wirksam ${w.ab.split('-').reverse().join('.')}` : ''}.${w.alt ? ` Bisher: ${w.alt}.` : ''} Quelle: ${w.quelle}, ${w.url}`)}</description></item>`).join('\n')}
</channel></rss>
`);
console.log(`Personal-Radar: ${wechsel.length} Wechsel (${kommend.length} demnächst), ${rest.length} weitere Meldungen.`);
