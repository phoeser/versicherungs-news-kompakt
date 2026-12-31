// Gemeinsame Bausteine für Lebenslagen, Begriffe und Marktstandard.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { esc, de } from './seite.mjs';
import { auswerten, ladeKlauseln, wertText, klarFrage } from './klauseln.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
export const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
export const schreib = (p, s) => { mkdirSync(ROOT + p.replace(/[^/]+$/, ''), { recursive: true }); writeFileSync(ROOT + p, s); };
export const ld = o => `<script type="application/ld+json">${JSON.stringify(o).replace(/</g, '\\u003c')}</script>\n`;
export const faqLd = F => ld({ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: F.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) });
export const daten = lies('daten/avb.json');
export const STAND = daten.kennzahlen.stand.split('-').reverse().join('.');
export const SP = Object.fromEntries(daten.sparten.map(s => [s.id, s]));
export const FINDER = Object.fromEntries(ladeKlauseln(daten).map(x => [`${x.sparte}/${x.kriterium}`, x]));
export const pct = (n, m) => m ? Math.round(100 * n / m) : 0;
export const punkteVon = (t, k) => t.bewertung.punkte[k.id];

export function klausel(pfad) {
  const [sid, kid] = pfad.split('/'), sp = SP[sid], k = sp?.kriterien.find(x => x.id === kid);
  if (!k) throw new Error(`${pfad} steht nicht im Katalog`);
  return { pfad, finder: FINDER[pfad]?.pfad, frage: klarFrage(k), ...auswerten(sp, k) };
}
// Wie verbreitet ist die Regelung? Ein Satzteil ohne Wertung einzelner Tarife.
export const verbreitung = x => {
  if (x.k.typ === 'janein') return x.ja.length === x.mit.length ? `in allen ${x.mit.length} Tarifen` : x.ja.length === 0 ? `in keinem von ${x.mit.length} Tarifen` : `in ${x.ja.length} von ${x.mit.length} Tarifen (${pct(x.ja.length, x.mit.length)}\u00a0%)`;
  const m = wertText(x.k, x.mit[x.mit.length >> 1].e), b = wertText(x.k, x.mit[0].e);
  return m === b ? `die Hälfte der Tarife oder mehr bietet den besten Wert: ${b}` : `in der Mitte des Feldes ${m}, am besten ${b}`;
};
export const tarifLink = (t, up) => `<a href="${up}avb/tarif/${t.id}/">${esc(t.anbieter)} ${esc(t.tarif)}</a>`;
// Bis zu n Tarife mit Klasse, je Anbieter nur einer, sortiert nach dem Score des ganzen Tarifs.
export function gute(L, n = 3) {
  const an = new Set(), r = [];
  for (const t of [...L].filter(t => !t.bewertung.vorlaeufig).sort((a, b) => b.bewertung.score - a.bewertung.score)) if (!an.has(t.anbieter)) { an.add(t.anbieter); r.push(t); if (r.length === n) break; }
  return r;
}
// Erfüllt der Tarif die Klausel gut? Ja/nein muss „ja“ sein, Zahlen und Stufen brauchen mindestens 80 von 100 Punkten.
export const stark = (t, k) => k.typ === 'janein' ? t.kriterien[k.id]?.wert === true : (punkteVon(t, k) ?? 0) >= 80;
export { esc, de, wertText, klarFrage };
