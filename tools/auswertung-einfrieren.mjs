// Friert die Jahresauswertung „Beste Bedingungen“ ein: Plätze 1 bis 3 je Sparte zum Stichtag.
// Eingabe:  daten/avb.json (vorher node tools/build-avb.mjs)
// Ausgabe:  daten/avb/auswertung-<jahr>.json (wird danach nicht mehr automatisch verändert)
// Aufruf:   node tools/auswertung-einfrieren.mjs 2027 2026-12-31 [--ueberschreiben]
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { wertText } from './klauseln.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const [jahr, stichtag] = process.argv.slice(2);
if (!/^\d{4}$/.test(jahr || '') || !/^\d{4}-\d{2}-\d{2}$/.test(stichtag || '')) throw new Error('Aufruf: node tools/auswertung-einfrieren.mjs <jahr> <stichtag>');
const ziel = `${ROOT}daten/avb/auswertung-${jahr}.json`;
if (existsSync(ziel) && !process.argv.includes('--ueberschreiben')) throw new Error('Diese Auswertung ist schon eingefroren. Nur mit --ueberschreiben neu erzeugen.');
const daten = JSON.parse(readFileSync(ROOT + 'daten/avb.json', 'utf8'));
const MIN_TARIFE = 10, MIN_SCORE = 65;

const sparten = daten.sparten.map(s => {
  const T = s.tarife.filter(t => t.bewertung.klasse);
  const platz = t => 1 + T.filter(x => x.bewertung.score > t.bewertung.score).length; // gleicher Score = gleicher Platz
  const selten = k => { const L = T.filter(t => t.bewertung.punkte[k.id] != null); return L.length ? L.filter(t => t.bewertung.punkte[k.id] === 100).length / L.length : 1; };
  const eintrag = t => ({ id: t.id, anbieter: t.anbieter, tarif: t.tarif, produkt: t.produkt, score: t.bewertung.score, klasse: t.bewertung.klasse, stand: t.quelle.stand, zweitpruefung_offen: t.bewertung.zweitpruefung_offen });
  const plaetze = T.map(t => ({ platz: platz(t), t })).filter(x => x.platz <= 3 && x.t.bewertung.score >= MIN_SCORE).sort((a, b) => a.platz - b.platz || a.t.anbieter.localeCompare(b.t.anbieter, 'de'))
    .map(({ platz, t }) => ({ platz, ...eintrag(t), vorn: s.kriterien.filter(k => k.gruppe !== 'transparenz' && t.bewertung.punkte[k.id] === 100 && selten(k) <= 0.5).sort((a, b) => b.gewicht * (1 - selten(b)) - a.gewicht * (1 - selten(a))).slice(0, 3)
      .map(k => ({ frage: k.frage, wert: wertText(k, t.kriterien[k.id]), anteil: Math.round(selten(k) * 100) })) }));
  const basis = T.filter(t => t.stufe === 'basis'), top = Math.max(...basis.map(t => t.bewertung.score));
  const w = T.map(t => t.bewertung.score).sort((a, b) => a - b);
  return { id: s.id, name: s.name, tarife: T.length, anbieter: new Set(T.map(t => t.anbieter)).size, median: w.length ? w[Math.floor((w.length - 1) / 2)] : null, plaetze, einstieg_tarife: basis.length, einstieg: basis.length >= 3 ? basis.filter(t => t.bewertung.score === top).map(eintrag) : [] };
});
const dabei = sparten.filter(s => s.tarife >= MIN_TARIFE && s.plaetze.length);
writeFileSync(ziel, JSON.stringify({ jahr: Number(jahr), stichtag, datenstand: daten.kennzahlen.stand, min_tarife: MIN_TARIFE, min_score: MIN_SCORE, korrekturen: [], sparten: dabei, nicht_dabei: sparten.filter(s => !dabei.includes(s)).map(s => ({ id: s.id, name: s.name, tarife: s.tarife })) }, null, 1) + '\n');
console.log(`Eingefroren: ${dabei.length} Sparten, ${dabei.reduce((n, s) => n + s.plaetze.length, 0)} Plätze.`);
