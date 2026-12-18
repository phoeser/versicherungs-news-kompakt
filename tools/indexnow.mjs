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
const urls = arg[0] === 'alle' ? alle : arg.length ? arg.map(p => SITE + p) : alle.filter(u => /\/(meldungen|folgen)\//.test(u) || u === SITE + '/').concat(SITE + '/llms.txt');
for (let i = 0; i < urls.length; i += 10000) {
  const r = await fetch('https://api.indexnow.org/indexnow', { method: 'POST', headers: { 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify({ host: HOST, key: KEY, keyLocation: SITE + '/' + KEY + '.txt', urlList: urls.slice(i, i + 10000) }) });
  console.log('IndexNow', r.status, urls.slice(i, i + 10000).length, 'Adressen');
}
