// Schadenfall-Check: Alltagsfälle mit der Frage „Wer zahlt?“, beantwortet aus dem AVB-Check.
// Eingabe:  daten/avb.json (von build-avb.mjs), daten/avb/schadenfaelle.json (Fälle, von Hand geschrieben)
// Ausgabe:  schadenfall/ (Übersicht mit Suche und „Meine Tarife“), schadenfall/<slug>/ (eine Seite je Fall),
//           schadenfall/schadenfall.js, daten/schadenfall.json (Antworten je Tarif für die Übersicht)
// Aufruf:   node tools/build-schadenfall.mjs (läuft auch automatisch am Ende von build-avb.mjs)
import { readFileSync, writeFileSync, mkdirSync, rmSync, copyFileSync } from 'node:fs';
import { kopf, fuss, esc, SITE } from './seite.mjs';
import { auswerten, ladeKlauseln, wertText } from './klauseln.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const schreib = (p, s) => { mkdirSync(ROOT + p.replace(/[^/]+$/, ''), { recursive: true }); writeFileSync(ROOT + p, s); };
const ld = o => `<script type="application/ld+json">${JSON.stringify(o).replace(/</g, '\\u003c')}</script>\n`;
const inline = o => JSON.stringify(o).replace(/</g, '\\u003c');

const daten = lies('daten/avb.json');
const { gruppen, faelle } = lies('daten/avb/schadenfaelle.json');
const STAND = daten.kennzahlen.stand.split('-').reverse().join('.');
const KL_CSS = { Top: 'k5', Stark: 'k4', Gut: 'k3', Solide: 'k2', Basis: 'k1' };
const FINDER = Object.fromEntries(ladeKlauseln(daten).map(x => [`${x.sparte}/${x.kriterium}`, x.pfad]));

// ja = im Tarif enthalten, zusatz = nur gegen Aufpreis bzw. als Baustein, nein = nicht enthalten, wert = Zahl oder Stufe, offen = nicht erfasst
const ZUSATZ = /baustein|\boption(al)?\b|einschließbar|versicherbar|zubuchbar|beantragt|(wenn|soweit|sofern|falls) .*vereinbart|besonderer vereinbarung|auf wunsch|gegen (mehr|zusatz)?beitrag|separaten|einschluss|nur als |nur mit (?!vollkasko)/i;
const status = (k, e) => !e || (e.wert == null && !e.entfaellt) ? 'offen'
  : e.entfaellt ? 'nein'
  : k.typ === 'janein' ? (e.wert ? 'ja' : ZUSATZ.test(e.hinweis || '') ? 'zusatz' : 'nein')
  : e.wert === 0 && !k.weniger_besser || e.wert === 'nein' ? 'nein' : 'wert';
const TEXT = { ja: 'ja', zusatz: 'nur als Zusatz', nein: 'nein', offen: 'nicht erfasst' };
const text = (k, e) => { const s = status(k, e); return s === 'wert' ? wertText(k, e) : TEXT[s]; };

const F = faelle.map(f => {
  const krit = f.kriterien.map(p => {
    const [sid, kid] = p.split('/');
    const sp = daten.sparten.find(s => s.id === sid), k = sp?.kriterien.find(x => x.id === kid);
    if (!k) throw new Error(`schadenfaelle.json: ${f.slug}: ${p} steht nicht im Katalog`);
    return { sid, finder: FINDER[p], ...auswerten(sp, k) };
  });
  if (!gruppen[f.gruppe]) throw new Error(`schadenfaelle.json: ${f.slug}: Gruppe ${f.gruppe} fehlt`);
  const sparten = [...new Set(krit.map(x => x.sid))].map(id => ({ sp: daten.sparten.find(s => s.id === id), K: krit.filter(x => x.sid === id) }));
  return { ...f, krit, sparten, pfad: `schadenfall/${f.slug}/` };
});
if (new Set(F.map(f => f.slug)).size !== F.length) throw new Error('schadenfaelle.json: slug doppelt');

// Kurzantwort je Sparte aus dem ersten Kriterium, zum Beispiel „72 von 92 Tarifen zahlen“
const kurz = ({ sp, K }) => {
  const x = K[0];
  if (x.k.typ === 'stufen') return `${sp.name}: je nach Tarif verschieden`;
  if (x.k.typ === 'zahl') return `${sp.name}: je nach Tarif ${x.zahl}`;
  const n = x.ja.length, m = x.mit.length;
  return `${sp.name}: ${n === m ? `alle ${m} Tarife zahlen` : n === 0 ? `keiner von ${m} Tarifen zahlt` : `${n} von ${m} Tarifen ${n === 1 ? 'zahlt' : 'zahlen'}`}`;
};
const satz = f => {
  const [a] = f.sparten, x = a.K[0], n = x.ja?.length, m = x.mit.length;
  if (f.antwort) {
    const W = { anzahl: m, ja: n, top: x.mit.filter(y => y.e.wert === x.mit[0].e.wert).length, min: wertText(x.k, x.mit.at(-1).e), max: wertText(x.k, x.mit[0].e) };
    return f.antwort.replace(/\{(\w+)\}/g, (z, p) => { if (W[p] == null) throw new Error(`schadenfaelle.json: ${f.slug}: Platzhalter ${z} unbekannt`); return W[p]; });
  }
  if (x.k.typ !== 'janein') throw new Error(`schadenfaelle.json: ${f.slug}: Die Hauptfrage ist ein Zahlenwert, bitte eine eigene „antwort“ schreiben`);
  const erst = n === 0 ? `Im Grundtarif zahlt das keiner der ${m} geprüften Tarife der Sparte ${a.sp.name}.`
    : n === m ? `Alle ${m} geprüften Tarife der Sparte ${a.sp.name} sehen dafür eine Leistung vor.`
    : `${n} von ${m} geprüften Tarifen der Sparte ${a.sp.name} ${n === 1 ? 'sieht' : 'sehen'} dafür eine Leistung vor.`;
  return erst + (f.sparten.length > 1 ? ` Auch wichtig: ${f.sparten.slice(1).map(s => s.sp.name).join(' und ')}.` : '');
};

// Tarife, die den Fall am besten regeln: Mittel der Punkte über die Kriterien dieses Falls, dann Gesamtscore
const beste = ({ sp, K }) => sp.tarife.filter(t => t.bewertung.klasse).map(t => {
  const P = K.map(x => t.bewertung.punkte[x.k.id]).filter(p => p != null);
  return { t, p: P.length === K.length ? P.reduce((a, b) => a + b, 0) / P.length : -1, erste: status(K[0].k, t.kriterien[K[0].k.id]) };
}).filter(x => x.p >= 0 && ['ja', 'wert'].includes(x.erste)).sort((a, b) => b.p - a.p || b.t.bewertung.score - a.t.bewertung.score);

const wahlDaten = f => Object.fromEntries(f.sparten.map(({ sp, K }) => [sp.id, {
  name: sp.name, fragen: K.map(x => x.k.frage),
  tarife: sp.tarife.map(t => [t.id, `${t.anbieter} ${t.tarif}`, t.quelle.stand, K.map(x => { const e = t.kriterien[x.k.id]; return [status(x.k, e), text(x.k, e), e?.fundstelle || '', e?.hinweis || '']; })]).sort((a, b) => a[1].localeCompare(b[1], 'de')),
}]));
const ALT = 'Verglichen wird mit den Bedingungen, die im AVB-Check erfasst sind. Ihr Vertrag kann ältere Bedingungen oder eigene Bausteine haben. Verbindlich sind Ihr Versicherungsschein und Ihre Bedingungen.';

rmSync(ROOT + 'schadenfall', { recursive: true, force: true });
for (const f of F) {
  const url = `${SITE}/${f.pfad}`, antwort = satz(f);
  const faq = { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: [{ '@type': 'Question', name: f.titel, acceptedAnswer: { '@type': 'Answer', text: `${antwort} ${f.achtung}` } }] };
  const andere = F.filter(x => x.gruppe === f.gruppe && x !== f);
  schreib(`${f.pfad}index.html`, kopf(`${f.titel} – Versicherungs News Kompakt`, `${antwort} Mit Fundstellen, Schritten nach dem Schaden und Prüfung des eigenen Tarifs.`, 2, `<link rel="canonical" href="${url}">\n${ld(faq)}`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Schadenfall-Check</a> › ${esc(f.titel.split(/[:?]/)[0])}</p>
<p class="kicker">Schadenfall-Check · ${esc(gruppen[f.gruppe])}</p>
<h1>${esc(f.titel)}</h1>
<p class="lead">${esc(f.situation)}</p>
</section>
<p class="lead avb-kurz"><b>Kurz gesagt:</b> ${esc(antwort)}</p>
<p><b>Darauf kommt es an:</b> ${esc(f.achtung)}</p>
<section class="scard sf-mein" id="mein" hidden><h2>Zahlt mein Tarif?</h2>
<p class="meta">Tarif auswählen, die Antwort erscheint sofort. Ihre Auswahl bleibt nur in diesem Browser gespeichert.</p>
<div class="sf-wahl"></div><div class="sf-antwort" aria-live="polite"></div>
<p class="meta">${esc(ALT)}</p></section>
<h2>Das tun Sie jetzt</h2>
<ol class="sf-schritte">${f.schritte.map(s => `<li>${esc(s)}</li>`).join('')}</ol>
${f.sparten.map(({ sp, K }) => { const B = beste({ sp, K }).slice(0, 5); return `<h2>${esc(sp.name)}</h2>
<div class="vtab-wrap"><table class="vtab gtab"><thead><tr><th scope="col">Regelung</th><th scope="col">${sp.tarife.length} Tarife im Vergleich</th><th scope="col">Einzelheiten</th></tr></thead><tbody>
${K.map(x => `<tr><th scope="row">${esc(x.k.frage)}</th><td data-l="Vergleich"><b>${esc(x.zahl)}</b></td><td>${x.finder ? `<a href="../../${x.finder}">Alle Tarife mit Fundstelle</a>` : `<a href="../../avb/${sp.id}/">Zur Rangliste</a>`}</td></tr>`).join('\n')}
</tbody></table></div>
${B.length ? `<p><b>Für diesen Fall am stärksten geregelt:</b></p><ol class="bt-top">${B.map(({ t }) => `<li><a href="../../avb/tarif/${t.id}/">${esc(`${t.anbieter} ${t.tarif}`)}</a> <span class="vmute">Score des ganzen Tarifs</span> <b>${t.bewertung.score}</b> <span class="avb-kl ${KL_CSS[t.bewertung.klasse]}">${esc(t.bewertung.klasse)}</span></li>`).join('')}</ol>` : ''}`; }).join('\n')}
<h2>Ähnliche Fälle</h2>
<ul>${andere.map(x => `<li><a href="../${x.slug}/">${esc(x.titel)}</a></li>`).join('\n')}</ul>
<p class="meta vfoot">Allgemeine Information, keine Rechts- oder Versicherungsberatung. Der Vergleich zeigt nur, was in den Bedingungen steht, nicht den Preis. Was die Bedingungen nicht eindeutig regeln, zählt als nicht versichert. Es sind nicht alle Tarife am Markt erfasst. Datenstand ${STAND}. <a href="../../avb/#methode">So bewerten wir</a></p>
</main>
${fuss(2)}<script type="application/json" id="sf-daten">${inline(wahlDaten(f))}</script><script src="../schadenfall.js"></script>
</body></html>
`);
}

// ---------- Übersicht ----------
{
  const erste = [...new Set(F.flatMap(f => f.sparten.map(s => s.sp.id)))];
  const uebersicht = { faelle: Object.fromEntries(F.map(f => [f.slug, f.sparten.map(s => [s.sp.id, s.K[0].k.id])])),
    sparten: Object.fromEntries(daten.sparten.filter(s => erste.includes(s.id)).map(s => {
      const K = [...new Set(F.flatMap(f => f.sparten.filter(x => x.sp.id === s.id).map(x => x.K[0].k.id)))];
      return [s.id, { name: s.name, kriterien: K, tarife: s.tarife.map(t => [t.id, `${t.anbieter} ${t.tarif}`, K.map(id => { const k = s.kriterien.find(k => k.id === id), e = t.kriterien[id]; return [status(k, e), text(k, e)]; })]).sort((a, b) => a[1].localeCompare(b[1], 'de')) }];
    })) };
  schreib('daten/schadenfall.json', JSON.stringify(uebersicht) + '\n');
  const liste = { '@context': 'https://schema.org', '@type': 'ItemList', name: 'Schadenfall-Check', numberOfItems: F.length, itemListElement: F.map((f, i) => ({ '@type': 'ListItem', position: i + 1, name: f.titel, url: `${SITE}/${f.pfad}` })) };
  schreib('schadenfall/index.html', kopf('Schadenfall-Check: Welche Versicherung zahlt? – Versicherungs News Kompakt', `${F.length} Schadenfälle aus dem Alltag: welche Versicherung zuständig ist, wie viele Tarife zahlen und was jetzt zu tun ist. Mit Prüfung des eigenen Tarifs.`, 1, `<link rel="canonical" href="${SITE}/schadenfall/">\n${ld(liste)}`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../">Start</a> › Schadenfall-Check</p>
<p class="kicker">Schadenfall-Check</p>
<h1>Was ist passiert? Und wer zahlt?</h1>
<p class="lead">${F.length} Schadenfälle aus dem Alltag, beantwortet aus den Versicherungsbedingungen von ${daten.kennzahlen.tarife} Tarifen. Fall auswählen, eigenen Tarif prüfen und die nächsten Schritte lesen.</p>
<div class="vsuche"><input id="sf-q" type="search" placeholder="Zum Beispiel Fahrrad, Marder oder Schlüssel" aria-label="Schadenfälle durchsuchen"></div>
<p class="meta" id="sf-leer" hidden>Kein Fall passt. Vielleicht hilft die <a href="../suche/">Suche über die ganze Website</a>.</p>
</section>
<details class="scard" id="sf-alle" hidden><summary><b>Meine Tarife hinterlegen</b> und bei allen Fällen sofort sehen, ob sie zahlen</summary>
<p class="meta">Ihre Auswahl bleibt nur in diesem Browser gespeichert. ${esc(ALT)}</p>
<div class="sf-wahl bt-felder"></div><p><button type="button" class="btn" id="sf-weg">Auswahl löschen</button></p></details>
${Object.entries(gruppen).map(([id, name]) => `<section class="kf-g" id="${id}"><h2>${esc(name)}</h2>
<div class="vsp-grid">${F.filter(f => f.gruppe === id).map(f => `<a class="scard vsp" href="${f.slug}/" data-f="${f.slug}"><h3>${esc(f.titel)}</h3><p class="meta">${f.sparten.map(s => esc(kurz(s))).join('<br>')}</p></a>`).join('\n')}</div></section>`).join('\n')}
<p class="meta vfoot">Allgemeine Information, keine Rechts- oder Versicherungsberatung. Bei Notfällen zuerst die 112 oder 110 rufen. Datenstand ${STAND}. Mehr Leistungsfragen im <a href="../avb/klauseln/">Klausel-Finder</a>.</p>
</main>
${fuss(1)}<script src="schadenfall.js"></script>
</body></html>
`);
}
copyFileSync(ROOT + 'tools/schadenfall-client.js', ROOT + 'schadenfall/schadenfall.js');
console.log(`Schadenfall-Check: ${F.length} Fälle.`);
