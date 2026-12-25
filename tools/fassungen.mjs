// Alte Fassungen erfasster Bedingungswerke (daten/avb/fassungen.json) und der Vergleich mit der jeweils nächsten Fassung.
// Aufruf, BEVOR ein Tarif nach einer neuen Fassung neu erfasst wird:
//   node tools/fassungen.mjs sichern <tarif-id> [<tarif-id> …]
// Das legt den heutigen Stand als alte Fassung ab. Danach die neuen Werte in daten/avb/tarife-<sparte>.json eintragen.
// Nur für echte neue Fassungen benutzen, nicht für Korrekturen eigener Lesefehler.
import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { wertText } from './klauseln.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const PFAD = 'daten/avb/fassungen.json';
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));

// Punkte je Kriterium (0 bis 100), dieselbe Regel für Score und Fassungsvergleich.
export function punkte(k, e) {
  if (!e) return null;
  if (e.entfaellt) return 0;
  const w = e.wert;
  if (w == null) return null;
  if (k.typ === 'janein') return w === true ? 100 : 0;
  if (k.typ === 'stufen') { const s = k.stufen.find(s => s.wert === w); if (!s) throw new Error(`${k.id}: unbekannte Stufe ${w}`); return s.punkte; }
  if (k.typ === 'zahl') {
    if (typeof w !== 'number') throw new Error(`${k.id}: Zahl erwartet, ${w}`);
    const s = k.weniger_besser ? k.schwellen.find(s => w <= s.bis) : k.schwellen.find(s => w >= s.ab);
    return s ? s.punkte : 0;
  }
  throw new Error(`${k.id}: unbekannter Typ ${k.typ}`);
}

const alleTarife = () => readdirSync(ROOT + 'daten/avb').filter(f => /^tarife-.+\.json$/.test(f))
  .flatMap(f => { const sparte = f.slice(7, -5); return lies(`daten/avb/${f}`).tarife.map(t => ({ ...t, sparte })); });

// Unterschiede zweier Fassungen. Ein Kriterium zählt nur, wenn es in beiden Fassungen erfasst ist:
// „noch offen“ in der alten Fassung ist eine Lücke bei uns und keine Änderung des Versicherers.
function unterschiede(kat, alt, neu, ohne = []) {
  return kat.kriterien.filter(k => k.gruppe !== 'transparenz' && !ohne.includes(k.id)).flatMap(k => {
    const a = alt[k.id], n = neu[k.id];
    if (!a || !n || a.wert == null || n.wert == null || a.entfaellt || n.entfaellt || a.wert === n.wert) return [];
    const p = punkte(k, a), q = punkte(k, n);
    const mehr = p !== q ? q > p : k.typ === 'zahl' ? (k.weniger_besser ? n.wert < a.wert : n.wert > a.wert) : null;
    return [{ kriterium: k.id, frage: k.frage, alt: wertText(k, a), alt_hinweis: a.hinweis, alt_fundstelle: a.fundstelle,
      neu: wertText(k, n), neu_hinweis: n.hinweis, neu_fundstelle: n.fundstelle, richtung: mehr == null ? 'anders' : mehr ? 'besser' : 'schlechter' }];
  });
}

// Alle belegten Änderungen, neueste zuerst.
export function ladeAenderungen() {
  if (!existsSync(ROOT + PFAD)) return [];
  const T = Object.fromEntries(alleTarife().map(t => [t.id, t])), kat = {};
  return Object.entries(lies(PFAD).fassungen).flatMap(([id, L]) => {
    const t = T[id];
    if (!t) throw new Error(`fassungen.json: Tarif ${id} gibt es nicht`);
    const K = kat[t.sparte] ??= lies(`daten/avb/kriterien-${t.sparte}.json`);
    return L.map((f, i) => {
      const danach = L[i + 1] || t;
      return { id, tarif: t, sparte: t.sparte, sparte_name: K.name, alt: f.quelle, neu: danach.quelle, entdeckt: f.entdeckt, hinweis: f.hinweis, punkte: unterschiede(K, f.kriterien, danach.kriterien, f.ohne) };
    });
  }).filter(a => a.punkte.length).sort((a, b) => b.entdeckt.localeCompare(a.entdeckt) || b.neu.stand.localeCompare(a.neu.stand) || a.tarif.anbieter.localeCompare(b.tarif.anbieter));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [befehl, ...ids] = process.argv.slice(2);
  if (befehl !== 'sichern' || !ids.length) { console.error('Aufruf: node tools/fassungen.mjs sichern <tarif-id> …'); process.exit(1); }
  const F = lies(PFAD), T = Object.fromEntries(alleTarife().map(t => [t.id, t]));
  for (const id of ids) {
    const t = T[id];
    if (!t) throw new Error(`Tarif ${id} gibt es nicht`);
    const L = F.fassungen[id] ??= [];
    if (L.at(-1)?.quelle.stand === t.quelle.stand) { console.log(`${id}: Fassung ${t.quelle.stand} liegt schon vor.`); continue; }
    L.push({ entdeckt: new Date().toISOString().slice(0, 10), quelle: t.quelle, kriterien: t.kriterien });
    console.log(`${id}: Fassung ${t.quelle.stand} gesichert.`);
  }
  writeFileSync(ROOT + PFAD, JSON.stringify(F, null, 1) + '\n');
}
