// Dokumenten-Wache: prüft, ob sich die erfassten Bedingungswerke (PDF) bei den Versicherern geändert haben.
// Verglichen wird der reine Text (pdftotext), damit neue Metadaten derselben Fassung keinen Alarm auslösen.
// Ausgabe:  daten/avb/wache.json. Ein geändertes Dokument bleibt markiert, bis der Tarif neu abgerufen wurde (quelle.abgerufen).
// Aufruf:   node tools/avb-wache.mjs   (läuft wöchentlich über .github/workflows/avb-wache.yml, braucht pdftotext)
import { readFileSync, writeFileSync, readdirSync, existsSync, mkdtempSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const PFAD = 'daten/avb/wache.json';
const HEUTE = new Date().toISOString().slice(0, 10);
const alt = existsSync(ROOT + PFAD) ? lies(PFAD).dokumente : {};
const tmp = mkdtempSync(join(tmpdir(), 'wache-'));

const DOK = new Map(); // Adresse -> { tarife, abgerufen }
for (const f of readdirSync(ROOT + 'daten/avb').filter(f => /^tarife-.+\.json$/.test(f))) for (const t of lies(`daten/avb/${f}`).tarife) {
  const d = DOK.get(t.quelle.url) || { tarife: [], abgerufen: '' };
  d.tarife.push(t.id); if (t.quelle.abgerufen > d.abgerufen) d.abgerufen = t.quelle.abgerufen;
  DOK.set(t.quelle.url, d);
}

async function fingerabdruck(url, nr) {
  const r = await fetch(url, { signal: AbortSignal.timeout(45000), redirect: 'follow', headers: { 'user-agent': 'Mozilla/5.0 (compatible; VNK-Dokumentenwache; +https://versicherungs-news-kompakt.de/avb/aenderungen/)', accept: 'application/pdf,*/*' } });
  if (r.status === 404 || r.status === 410) return { fehler: 'weg' };
  if (!r.ok) return { fehler: `HTTP ${r.status}` };
  const buf = Buffer.from(await r.arrayBuffer());
  if (buf.subarray(0, 1024).indexOf('%PDF') < 0) return { fehler: 'kein PDF' }; // Produktseiten ändern sich ständig und werden nicht überwacht
  const p = join(tmp, `${nr}.pdf`); writeFileSync(p, buf);
  let text = '';
  try { text = execFileSync('pdftotext', ['-enc', 'UTF-8', p, '-'], { maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'ignore'] }).toString().replace(/\s+/g, ''); } catch { /* unten */ }
  rmSync(p, { force: true });
  if (text.length < 500) return { fehler: 'kein Text lesbar' };
  return { hash: createHash('sha256').update(text).digest('hex').slice(0, 32) };
}

const neu = {}, urls = [...DOK.keys()].sort();
let i = 0;
await Promise.all(Array.from({ length: 6 }, async () => {
  while (i < urls.length) {
    const nr = i++, url = urls[nr], a = alt[url], d = DOK.get(url);
    let f; try { f = await fingerabdruck(url, nr); } catch (e) { f = { fehler: e.name === 'TimeoutError' ? 'Zeitüberschreitung' : 'nicht erreichbar' }; }
    const e = { tarife: d.tarife };
    const erledigt = a?.geaendert && d.abgerufen >= a.geaendert; // seit der Meldung neu gelesen
    if (f.fehler) {
      if (a?.hash) Object.assign(e, { hash: a.hash, seit: a.seit });
      if (a?.geaendert && !erledigt) e.geaendert = a.geaendert;
      e.fehler = f.fehler;
    } else if (!a?.hash || erledigt) Object.assign(e, { hash: f.hash, seit: HEUTE });
    else { Object.assign(e, { hash: a.hash, seit: a.seit }); if (f.hash !== a.hash) e.geaendert = a.geaendert || HEUTE; }
    neu[url] = e;
  }
}));
rmSync(tmp, { recursive: true, force: true });
const dokumente = Object.fromEntries(urls.map(u => [u, neu[u]]));
writeFileSync(ROOT + PFAD, JSON.stringify({ geprueft: HEUTE, dokumente }, null, 1) + '\n');
const D = Object.values(dokumente), z = {};
for (const e of D) if (e.fehler) z[e.fehler] = (z[e.fehler] || 0) + 1;
console.log(`Dokumenten-Wache: ${D.filter(e => e.hash).length} von ${D.length} Dokumenten überwacht, ${D.filter(e => e.geaendert).length} geändert. Ohne Ergebnis:`, z);
