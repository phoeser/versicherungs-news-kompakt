// Gemeinsame Auswertung für den Klausel-Finder (build-klauseln.mjs, build-avb.mjs, build-start.mjs).
import { readFileSync } from 'node:fs';
import { de } from './seite.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
export const klauselFragen = () => JSON.parse(readFileSync(ROOT + 'daten/avb/klausel-fragen.json', 'utf8')).fragen;

// Platzhalterwerte der Erfassung (z. B. 999999999 oder „999 = ohne Grenze“ im Kriterientext) in Klartext übersetzen.
const OHNE_GRENZE = 999999;
function sonderwert(k, w) {
  if (w >= 999999999 || (w === OHNE_GRENZE && k.einheit === '€')) return 'unbegrenzt';
  if (w === 999 && /^(Tage|Monate|Jahre)$/.test(k.einheit) && !k.frage.includes('999 =')) return 'ohne feste Grenze';
  const m = [...k.frage.matchAll(/(\d+) = ([^;,)]+)/g)].find(m => Number(m[1]) === w);
  return m ? m[2].trim() : null;
}
export function wertText(k, e) {
  if (e.entfaellt) return 'entfällt';
  const w = e.wert;
  if (k.typ === 'janein') return w ? 'ja' : 'nein';
  if (k.typ === 'stufen') return k.stufen.find(s => s.wert === w)?.text || w;
  const s = sonderwert(k, w);
  if (s) return s;
  if (k.einheit === '€') return w >= 1e6 ? `${de(w / 1e6, 1)} Mio. €` : `${de(w, 0)} €`;
  if (k.einheit === 'Monate' && w === 1) return '1 Monat';
  if (k.einheit === 'Jahre') return w >= 99 ? 'unbegrenzt' : `${de(w, 1)} ${w === 1 ? 'Jahr' : 'Jahre'}`;
  return `${de(w, 1)} ${k.einheit || ''}`.trim();
}

// Wertet ein Kriterium über alle Tarife einer Sparte aus: sortierte Tarife, Antwortsatz und Kurzzahl.
export function auswerten(sp, k) {
  const alle = sp.tarife.map(t => ({ t, e: t.kriterien[k.id] }));
  const mit = alle.filter(x => x.e && x.e.wert != null && !x.e.entfaellt);
  const punkte = x => x.t.bewertung.punkte[k.id] ?? 0;
  const dir = k.weniger_besser ? 1 : -1;
  const wert = x => x.e.wert >= OHNE_GRENZE && sonderwert(k, x.e.wert) ? 1e12 : x.e.wert; // „unbegrenzt“ steht über jeder Summe
  // Bei gleicher Regelung: Tarife mit Klasse vor vorläufig bewerteten, dann nach Score.
  mit.sort((a, b) => (k.typ === 'zahl' ? dir * (wert(a) - wert(b)) : punkte(b) - punkte(a)) || a.t.bewertung.vorlaeufig - b.t.bewertung.vorlaeufig || (b.t.bewertung.score ?? 0) - (a.t.bewertung.score ?? 0));
  const r = { sp, k, mit, offen: alle.filter(x => !x.e || (x.e.wert == null && !x.e.entfaellt)).length };
  const namen = L => L.slice(0, 3).map(x => `${x.t.anbieter} ${x.t.tarif}`).join(', ');
  if (k.typ === 'janein') {
    r.ja = mit.filter(x => x.e.wert === true); r.nein = mit.filter(x => x.e.wert === false);
    const n = r.ja.length, m = mit.length;
    r.zahl = `${n} von ${m} Tarifen`;
    r.antwort = n === 0 ? `Keiner der ${m} erfassten Tarife enthält diese Leistung eindeutig in den Bedingungen.`
      : n === m ? `Alle ${m} erfassten Tarife enthalten diese Leistung. Unterschiede gibt es bei Höchstbeträgen und Bedingungen.`
      : `${n} von ${m} erfassten Tarifen ${n === 1 ? 'enthält' : 'enthalten'} diese Leistung. ${n <= 3 ? (n === 1 ? 'Das ist' : 'Das sind') : 'Darunter die Tarife mit den insgesamt stärksten Bedingungen:'} ${namen(r.ja)}.`;
  } else {
    const best = mit[0], mitte = mit[Math.floor(mit.length / 2)], letzt = mit.at(-1), W = x => wertText(k, x.e);
    const gleich = mit.filter(x => x.e.wert === best.e.wert);
    r.zahl = W(best) === W(letzt) ? `Alle Tarife: ${W(best)}` : `${W(letzt)} bis ${W(best)}`;
    r.antwort = W(best) === W(letzt) ? `Alle ${mit.length} erfassten Tarife haben denselben Wert: ${W(best)}.`
      : `Der beste Wert unter ${mit.length} erfassten Tarifen: ${W(best)} (${gleich.length <= 3 ? namen(gleich) : `${gleich.length} Tarife, zum Beispiel ${namen(gleich)}`}). In der Mitte des Feldes: ${W(mitte)}. Der schwächste Wert: ${W(letzt)}.`;
  }
  return r;
}

// Liefert je Frage des Klausel-Finders die Auswertung samt Pfad der Seite.
export function ladeKlauseln(daten) {
  const gesehen = new Set();
  return klauselFragen().map(f => {
    const sp = daten.sparten.find(s => s.id === f.sparte);
    const k = sp?.kriterien.find(k => k.id === f.kriterium);
    if (!k) throw new Error(`klausel-fragen.json: ${f.sparte}/${f.kriterium} steht nicht im Katalog`);
    const pfad = `avb/klauseln/${f.sparte}/${f.slug}/`;
    if (gesehen.has(pfad)) throw new Error(`klausel-fragen.json: ${pfad} doppelt`);
    gesehen.add(pfad);
    return { ...f, pfad, ...auswerten(sp, k) };
  });
}

// Kriterientext ohne technische Erläuterungen der Erfassung, z. B. „(999999999 = unbegrenzt)“.
export const klarFrage = k => (typeof k === 'string' ? k : k.frage).replace(/\s*\([^()]*=[^()]*\)/g, '').trim();
