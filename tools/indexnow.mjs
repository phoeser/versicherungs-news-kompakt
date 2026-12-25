// Meldet neue oder geänderte Seiten per IndexNow an Bing, Yandex, Seznam und Naver
// (Bing speist auch die Websuche von ChatGPT und Copilot). Aufruf nach dem Merge:
//   node tools/indexnow.mjs                 -> Startseite, Archiv, Folgen, llms.txt
//   node tools/indexnow.mjs alle            -> alle Adressen aus sitemap.xml
//   node tools/indexnow.mjs /avb/phv/ ...   -> nur diese Pfade
import { readFileSync } from 'node:fs';
const KEY = '00fd81e571c640958747270f951c44b2';
const HOST = 'versicherungs-news-kompakt.de', SITE = 'https://' + HOST;
const arg = process.argv.slice(2);
const sitemap = readFileSync(new URL('../sitemap.xml', import.meta.url), 'utf8');
const alle = [...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map(m => m[1]);
// --geaendert <von> <bis>: nur Seiten, die sich zwischen zwei Commits geändert haben (für die GitHub-Action)
let geaendert = null;
if (arg[0] === '--geaendert') {
  const { execSync } = await import('node:child_process');
  const dateien = execSync(`git diff --name-only ${arg[1]} ${arg[2]}`, { encoding: 'utf8' }).split('\n').filter(Boolean);
  geaendert = [...new Set(dateien.filter(f => /(^|\/)index\.html$/.test(f) && !/^(tools|rohdaten|mcp|demo|einbau)\//.test(f)).map(f => SITE + '/' + f.replace(/index\.html$/, ''))
    .concat(dateien.filter(f => ['llms.txt', 'llms-full.txt', 'feed.xml'].includes(f)).map(f => SITE + '/' + f)))];
  if (!geaendert.length) { console.log('Keine geänderten Seiten.'); process.exit(0); }
}
const urls = geaendert ? geaendert : arg[0] === 'alle' ? alle : arg.length ? arg.map(p => SITE + p) : alle.filter(u => /\/(meldungen|folgen)\//.test(u) || u === SITE + '/').concat(SITE + '/llms.txt');
// Erst der gemeinsame Endpunkt, bei Ablehnung direkt Bing. Antworttext ausgeben, damit Fehler im Action-Log stehen.
let fehler = 0;
for (let i = 0; i < urls.length; i += 10000) {
  const teil = urls.slice(i, i + 10000);
  for (const ziel of ['https://api.indexnow.org/indexnow', 'https://www.bing.com/indexnow']) {
    const r = await fetch(ziel, { method: 'POST', headers: { 'Content-Type': 'application/json; charset=utf-8' },
      body: JSON.stringify({ host: HOST, key: KEY, keyLocation: SITE + '/' + KEY + '.txt', urlList: teil }) });
    const text = (await r.text()).slice(0, 300);
    console.log(ziel, r.status, teil.length, 'Adressen', text);
    if (r.ok) break;
    if (ziel.includes('bing')) fehler++;
  }
}
if (fehler) process.exit(1);
