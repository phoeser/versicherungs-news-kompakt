// Vertriebshilfen für Berater: druckfertige Gesprächshilfen je Sparte und der Kunden-Check.
// Eingabe:  daten/avb.json (von build-avb.mjs), daten/avb/berater.json (Bedarfsfragen je Sparte)
// Ausgabe:  avb/berater/ (Übersicht), avb/berater/<sparte>/ (Gesprächshilfe), avb/berater/check/ (Kunden-Check), avb/berater/berater.js
// Aufruf:   node tools/build-berater.mjs (läuft auch automatisch am Ende von build-avb.mjs)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { kopf, fuss, esc, de, SITE } from './seite.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const schreib = (p, s) => { mkdirSync(ROOT + p.replace(/[^/]+$/, ''), { recursive: true }); writeFileSync(ROOT + p, s); };

const daten = lies('daten/avb.json');
const FRAGEN = lies('daten/avb/berater.json').sparten;
const KL_CSS = { Top: 'k5', Stark: 'k4', Gut: 'k3', Solide: 'k2', Basis: 'k1' };
const ERFUELLT = 80; // ab so vielen Punkten gilt ein Kriterium als „gut geregelt“
const datumDe = iso => new Date(iso + 'T12:00:00Z').toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' });
const STAND = daten.kennzahlen.stand;
const PFLICHT = 'Nur zur Unterstützung im Beratungsgespräch. Der VNK-Bedingungsscore bewertet allein die Versicherungsbedingungen, nicht Preis, Service oder Finanzstärke. Er ersetzt weder die Bedarfsermittlung noch die Beratungsdokumentation (§ 61 VVG). Maßgeblich sind die Originalbedingungen des Versicherers; jede Regelung ist mit Fundstelle auf der Tarifseite verlinkt.';
const druckKnopf = `<button type="button" class="btn primary bt-druck" onclick="window.print()">Drucken oder als PDF speichern</button>`;

// Anteil der bewerteten Tarife (mit Klasse), die ein Kriterium gut regeln
function quote(tarife, k) {
  const mit = tarife.filter(t => t.bewertung.punkte[k.id] != null && !t.kriterien[k.id]?.entfaellt);
  if (!mit.length) return null;
  return { n: mit.length, p: Math.round(100 * mit.filter(t => t.bewertung.punkte[k.id] >= ERFUELLT).length / mit.length) };
}
const pz = q => q ? `${q.p} %` : '–';

function auswertung(s) {
  const fertig = s.tarife.filter(t => !t.bewertung.vorlaeufig && t.bewertung.score != null);
  const basis = fertig.filter(t => t.stufe === 'basis'), premium = fertig.filter(t => t.stufe === 'premium');
  const krit = s.kriterien.map(k => ({ k, alle: quote(fertig, k), basis: quote(basis, k), premium: quote(premium, k) }));
  const wichtig = [...krit].filter(x => !x.k.id.startsWith('transparenz')).sort((a, b) => b.k.gewicht - a.k.gewicht || (a.alle?.p ?? 100) - (b.alle?.p ?? 100)).slice(0, 10);
  // Basis-Fallen: in Basis-Tarifen selten gut geregelt, in Top-Tarifen der Anbieter meist schon
  const fallen = krit.filter(x => x.basis && x.premium && x.basis.n >= 3 && x.premium.n >= 3 && x.basis.p <= 50 && x.premium.p - x.basis.p >= 30)
    .sort((a, b) => b.k.gewicht - a.k.gewicht || (b.premium.p - b.basis.p) - (a.premium.p - a.basis.p)).slice(0, 6);
  // Seltene Stärken: nur wenige Tarife regeln es gut – gutes Verkaufsargument, wenn der eigene Tarif es hat
  const selten = krit.filter(x => x.alle && x.alle.n >= 6 && x.alle.p > 0 && x.alle.p <= 35 && x.k.gewicht >= 2 && !x.k.id.startsWith('transparenz'))
    .sort((a, b) => b.k.gewicht - a.k.gewicht || a.alle.p - b.alle.p).slice(0, 5);
  const top = fertig.slice().sort((a, b) => b.bewertung.score - a.bewertung.score);
  return { fertig, basis, premium, krit, wichtig, fallen, selten, top: top.slice(0, 5), topBasis: top.filter(t => t.stufe === 'basis').slice(0, 5) };
}

const tarifLi = t => `<li><a href="../../tarif/${t.id}/">${esc(`${t.anbieter} ${t.tarif}`)}</a> <span class="vmute">${esc(t.produkt)}</span> <b>${t.bewertung.score}</b> <span class="avb-kl ${KL_CSS[t.bewertung.klasse]}">${esc(t.bewertung.klasse)}</span></li>`;

const gespraechSeite = (s, a) => {
  const K = Object.fromEntries(s.kriterien.map(k => [k.id, k]));
  const Q = Object.fromEntries(a.krit.map(x => [x.k.id, x]));
  const fragen = (FRAGEN[s.id] || []).map((f, i) => `<li class="bt-frage"><p><b>${esc(f.frage)}</b></p><p class="vmute">${esc(f.warum)}</p>
<ul class="bt-krit">${f.kriterien.map(id => `<li>${esc(K[id].frage)}${K[id].mindest ? ' <span class="bt-mind">Mindeststandard</span>' : ''} <span class="vmute">· gut geregelt in ${pz(Q[id].alle)} der Tarife</span></li>`).join('')}</ul></li>`).join('\n');
  const zeile = x => `<tr><th scope="row">${esc(x.k.frage)}${x.k.mindest ? ` <span class="bt-mind" title="${esc(x.k.mindest.text)}">Mindeststandard</span>` : ''}</th><td class="num" data-l="Gewicht">${x.k.gewicht}</td><td class="num" data-l="Basis-Tarife">${pz(x.basis)}</td><td class="num" data-l="Top-Tarife">${pz(x.premium)}</td><td class="num" data-l="Alle">${pz(x.alle)}</td></tr>`;
  const A = daten.auffaellig;
  const klausel = (e, art) => `<li><b>${esc(e.frage)}</b>: ${art === 'stark' ? 'nur bei' : 'fehlt nur bei'} ${e.tarife.map(t => `<a href="../../tarif/${t.id}/">${esc(`${t.anbieter} ${t.tarif}`)}</a>`).join(', ')} <span class="vmute">(von ${e.von} Tarifen)</span></li>`;
  const auff = [...A.staerken.filter(e => e.sparte === s.id).slice(0, 3).map(e => klausel(e, 'stark')), ...A.ausreisser.filter(e => e.sparte === s.id).slice(0, 3).map(e => klausel(e, 'fehlt'))];
  const titel = `Gesprächshilfe ${s.name}`;
  return kopf(`${titel} für Berater – AVB-Check – Versicherungs News Kompakt`, `${titel}: Bedarfsfragen, die wichtigsten Bedingungs-Kriterien, typische Lücken in Basis-Tarifen und die stärksten Tarife aus dem AVB-Check. Druckfertig für das Kundengespräch.`, 3, `<link rel="canonical" href="${SITE}/avb/berater/${s.id}/">\n`, 'avb') + `
<main class="wrap bt">
<section class="vhero">
<p class="meta crumbs"><a href="../../../">Start</a> › <a href="../../">AVB-Check</a> › <a href="../">Vertriebshilfen</a> › ${esc(s.name)}</p>
<p class="kicker">Vertriebshilfe · Gesprächshilfe · Stand ${esc(datumDe(STAND))}</p>
<h1>${esc(titel)}</h1>
<p class="lead">Auf einer Seite: was Sie den Kunden fragen, worauf es in den Bedingungen ankommt und welche Tarife im AVB-Check vorne liegen. Grundlage: ${a.fertig.length} bewertete ${esc(s.name)}-Tarife.</p>
<p class="bt-aktion">${druckKnopf} <a class="btn" href="../check/?sp=${s.id}">Kunden-Check: Bestand gegen Angebot</a> <a class="btn" href="../../${s.id}/">Alle Tarife</a></p>
</section>
<section class="bt-block"><h2>1. Fragen an den Kunden</h2>
<p class="meta">Jede Frage führt zu den Kriterien, die für die Tarifwahl zählen. „Gut geregelt“ heißt: mindestens ${ERFUELLT} von 100 Punkten im AVB-Check.</p>
<ol class="bt-fragen">${fragen}</ol></section>
<section class="bt-block"><h2>2. Darauf kommt es in den Bedingungen an</h2>
<p class="meta">Die zehn Kriterien mit dem höchsten Gewicht im Score. Die Spalten zeigen, wie viele Tarife das Kriterium gut regeln: Basis-Tarife (günstigste Stufe eines Anbieters), Top-Tarife (beste Stufe) und alle bewerteten Tarife.</p>
<div class="vtab-wrap"><table class="vtab bt-tab"><thead><tr><th scope="col">Kriterium</th><th scope="col" class="num">Gewicht</th><th scope="col" class="num">Basis-Tarife</th><th scope="col" class="num">Top-Tarife</th><th scope="col" class="num">Alle</th></tr></thead><tbody>
${a.wichtig.map(zeile).join('\n')}
</tbody></table></div></section>
${a.fallen.length ? `<section class="bt-block"><h2>3. Vorsicht beim günstigsten Tarif</h2>
<p class="meta">Diese Punkte fehlen in Basis-Tarifen häufig, in den Top-Tarifen der Anbieter sind sie meist enthalten. Wenn der Kunde den günstigsten Tarif möchte, diese Punkte ansprechen und dokumentieren.</p>
<ul class="bt-liste">${a.fallen.map(x => `<li><b>${esc(x.k.frage)}</b> <span class="vmute">· gut geregelt in ${x.basis.p} % der Basis-Tarife, aber ${x.premium.p} % der Top-Tarife</span></li>`).join('\n')}</ul></section>` : ''}
${a.selten.length ? `<section class="bt-block"><h2>${a.fallen.length ? 4 : 3}. Seltene Stärken</h2>
<p class="meta">Nur wenige Tarife regeln diese Punkte gut. Hat der angebotene Tarif sie, ist das ein starkes Argument.</p>
<ul class="bt-liste">${a.selten.map(x => `<li><b>${esc(x.k.frage)}</b> <span class="vmute">· nur in ${x.alle.p} % der Tarife gut geregelt</span></li>`).join('\n')}</ul></section>` : ''}
<section class="bt-block bt-zwei"><div><h2>Stärkste Tarife</h2><ol class="bt-top">${a.top.map(tarifLi).join('\n')}</ol></div>
${a.topBasis.length ? `<div><h2>Stärkste Einstiegstarife</h2><ol class="bt-top">${a.topBasis.map(tarifLi).join('\n')}</ol></div>` : ''}</section>
${auff.length ? `<section class="bt-block"><h2>Auffällige Klauseln</h2><ul class="bt-liste">${auff.join('\n')}</ul></section>` : ''}
<p class="meta vfoot bt-pflicht">${esc(PFLICHT)} Quelle: AVB-Check von Versicherungs News Kompakt, ${SITE.replace('https://', '')}/avb/${s.id}/, Stand ${esc(datumDe(STAND))}.</p>
</main>
${fuss(3)}</body></html>
`;
};

const checkSeite = () => kopf('Kunden-Check: Bestandstarif gegen Angebot – Vertriebshilfen – Versicherungs News Kompakt', 'Bestandstarif des Kunden gegen bis zu zwei Angebote vergleichen: was der Kunde nach den Versicherungsbedingungen dazugewinnt, was er verliert. Druckfertig als Kundenblatt.', 3, `<link rel="canonical" href="${SITE}/avb/berater/check/">\n`, 'avb') + `
<main class="wrap bt">
<section class="vhero bt-nodruck">
<p class="meta crumbs"><a href="../../../">Start</a> › <a href="../../">AVB-Check</a> › <a href="../">Vertriebshilfen</a> › Kunden-Check</p>
<p class="kicker">Vertriebshilfe · Kunden-Check</p>
<h1>Kunden-Check: Bestand gegen Angebot</h1>
<p class="lead">Wählen Sie den Tarif, den der Kunde heute hat, und bis zu zwei Angebote. Der Check zeigt, was der Kunde nach den Bedingungen dazugewinnt und wo der Bestand besser ist. Das Ergebnis lässt sich als Kundenblatt drucken oder als PDF speichern.</p>
</section>
<div data-berater data-base="../../../">
<div class="scard bt-wahl bt-nodruck" id="bt-wahl"><p class="meta">Daten werden geladen …</p></div>
<div id="bt-ergebnis"></div>
</div>
<noscript><p>Für den Kunden-Check wird JavaScript benötigt. Die Gesprächshilfen je Sparte funktionieren ohne.</p></noscript>
<p class="meta vfoot bt-pflicht">${esc(PFLICHT)} Namen von Kunde und Berater werden nur auf dem Ausdruck gezeigt und nirgends gespeichert oder übertragen.</p>
</main>
${fuss(3)}<script src="../berater.js" defer></script>
</body></html>
`;

const startSeite = (L) => kopf('Vertriebshilfen für Berater – AVB-Check – Versicherungs News Kompakt', 'Gesprächshilfen je Sparte und ein Kunden-Check (Bestand gegen Angebot) aus dem AVB-Check: druckfertig für das Kundengespräch im Vertrieb.', 2, `<link rel="canonical" href="${SITE}/avb/berater/">\n`, 'avb') + `
<main class="wrap bt">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Vertriebshilfen</p>
<p class="kicker">Für Beraterinnen und Berater · kostenlos</p>
<h1>Vertriebshilfen aus dem AVB-Check</h1>
<p class="lead">Zwei Werkzeuge für das Kundengespräch, gebaut aus ${de(daten.kennzahlen.tarife)} Tarifen und ${de(daten.kennzahlen.erfasste_regelungen)} erfassten Regelungen. Alles lässt sich drucken oder als PDF speichern und ist jeden Tag auf dem Stand der Datenbank.</p>
</section>
<div class="vsp-grid">
<a class="scard" href="check/"><h2>Kunden-Check</h2><p>Bestandstarif des Kunden gegen bis zu zwei Angebote: was er dazugewinnt, was er verliert, mit Fundstellen. Ergebnis als Kundenblatt mit Namen und Datum.</p><p class="meta">Ideal für Umdeckung und Jahresgespräch</p></a>
<div class="scard"><h2>So nutzen Sie die Hilfen</h2><p>Vor dem Termin die Gesprächshilfe der Sparte ausdrucken. Im Gespräch die Bedarfsfragen durchgehen. Danach im Kunden-Check Bestand und Angebot vergleichen und das Blatt dem Kunden mitgeben oder zur Beratungsdokumentation legen.</p></div>
</div>
<h2>Gesprächshilfen je Sparte</h2>
<p class="meta">Je Sparte eine Seite: Fragen an den Kunden, die zehn wichtigsten Bedingungs-Kriterien, typische Lücken im günstigsten Tarif, seltene Stärken und die stärksten Tarife.</p>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Sparte</th><th scope="col" class="num">Bewertete Tarife</th><th scope="col">Bester Tarif</th><th scope="col">Kunden-Check</th></tr></thead><tbody>
${L.map(({ s, a }) => `<tr><th scope="row"><a href="${s.id}/">Gesprächshilfe ${esc(s.name)}</a></th><td class="num" data-l="Tarife">${a.fertig.length}</td><td data-l="Bester Tarif">${a.top[0] ? `${esc(`${a.top[0].anbieter} ${a.top[0].tarif}`)} (${a.top[0].bewertung.score})` : '–'}</td><td data-l="Kunden-Check"><a href="check/?sp=${s.id}">vergleichen</a></td></tr>`).join('\n')}
</tbody></table></div>
<p class="meta vfoot bt-pflicht">${esc(PFLICHT)}</p>
</main>
${fuss(2)}</body></html>
`;

// ---------- Prüfen und schreiben ----------
const L = [];
for (const s of daten.sparten) {
  const ids = new Set(s.kriterien.map(k => k.id));
  for (const f of FRAGEN[s.id] || []) for (const id of f.kriterien) if (!ids.has(id)) throw new Error(`berater.json: ${s.id}/${id} gibt es nicht im Katalog`);
  if (!FRAGEN[s.id]) console.warn(`berater.json: keine Fragen für ${s.id}`);
  const a = auswertung(s);
  if (!a.fertig.length) continue; // Sparte ohne bewertete Tarife: noch keine Gesprächshilfe
  L.push({ s, a });
  schreib(`avb/berater/${s.id}/index.html`, gespraechSeite(s, a));
}
schreib('avb/berater/index.html', startSeite(L));
schreib('avb/berater/check/index.html', checkSeite());
schreib('avb/berater/berater.js', readFileSync(ROOT + 'tools/berater-client.js', 'utf8'));
console.log(`Vertriebshilfen: ${L.length} Gesprächshilfen + Kunden-Check`);
