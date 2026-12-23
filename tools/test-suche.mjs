// Prüft die Volltextsuche mit typischen Anfragen. Aufruf: node tools/test-suche.mjs ["eigene Anfrage" …]
import { readFileSync, readdirSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
const w = new URL('../', import.meta.url), lies = p => readFileSync(new URL(p, w), 'utf8');
const tmp = join(mkdtempSync(join(tmpdir(), 'suche-')), 'suche.mjs'); writeFileSync(tmp, lies('tools/suche-client.js'));
const { Suche } = await import(pathToFileURL(tmp));
const M = new Suche(JSON.parse(lies('daten/suche/kern.json')));
for (const f of readdirSync(new URL('daten/suche/', w)).filter(f => f.startsWith('text-'))) M.text(JSON.parse(lies('daten/suche/' + f)));
const eigene = process.argv.slice(2);
if (eigene.length) for (const q of eigene) {
  const t0 = performance.now(), e = M.suche(q), ms = Math.round(performance.now() - t0), z = {};
  for (const x of e.treffer) (z[x.d.a] ??= []).push(x);
  console.log(`\n### ${q}: ${e.treffer.length} Treffer, ${ms} ms${e.alle ? '' : ' (Teiltreffer)'}${e.treffer.length && e.alle ? '' : ' Korrektur: ' + M.korrektur(q)}`);
  for (const [a, xs] of Object.entries(z)) console.log(` ${M.arten[a]} (${xs.length})\n` + xs.slice(0, 3).map(x => `   ${x.p.toFixed(1)} ${x.d.t} [${x.d.u}] ${(M.zeilenText(x.zeile) || []).join(' | ').slice(0, 130)}`).join('\n'));
} else {
  // [Anfrage, Adresse, die unter den ersten n Treffern ihrer Art stehen muss, n]
  const FAELLE = [
    ['HUK', 'versicherer/huk-coburg/', 1], ['huk coburg', 'versicherer/huk-coburg/', 1], ['Nuernberger', 'versicherer/nuernberger/', 1], ['nürnberger', 'versicherer/nuernberger/', 1],
    ['Debeka', 'versicherer/debeka/', 1], ['R+V', 'versicherer/r-und-v/', 1], ['Privathaftpflicht', 'avb/phv/', 2], ['BU', 'avb/bu/', 2], ['Autoversicherung', 'avb/kfz/', 3],
    ['geliehene Sachen', 'avb/klauseln/phv/geliehene-sachen/', 1], ['Trade Republic Versicherer', 'folgen/6-marketing-marke-23-dezember/', 3], ['Impressum', 'impressum/', 1],
  ];
  let f = 0;
  for (const [q, u, n] of FAELLE) {
    const e = M.suche(q), art = M.D.find(d => d.u === u)?.a, platz = e.treffer.filter(x => x.d.a === art).findIndex(x => x.d.u === u) + 1;
    const ok = platz && platz <= n; if (!ok) f++;
    console.log(ok ? 'ok    ' : 'FEHLER', q, '→', u, platz ? `Platz ${platz}` : 'nicht gefunden');
  }
  for (const [falsch, richtig] of [['Alianz', 'allianz'], ['Fahrrdadiebstahl', 'fahrraddiebstahl'], ['Debkea', 'debeka']]) {
    const k = M.korrektur(falsch), ok = k?.toLowerCase() === richtig; if (!ok) f++; console.log(ok ? 'ok    ' : 'FEHLER', 'Tippfehler', falsch, '→', k);
  }
  if (f) { console.error(`${f} Fehler`); process.exit(1); }
}
