// Alttarif-Check: hält der alte Vertrag mit den heutigen Tarifen mit?
// Eingabe:  daten/avb/alttarif.json (Fragen), daten/avb.json (heutige Tarife), daten/avb/fassungen.json (alte Fassungen als Beispiel)
// Ausgabe:  alttarif-check/index.html und je Sparte alttarif-check/<slug>/index.html
// Aufruf:   node tools/build-alttarif.mjs (läuft auch am Ende von build-avb.mjs)
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { kopf, fuss, esc, datum, SITE } from './seite.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const daten = lies('daten/avb.json'), { sparten } = lies('daten/avb/alttarif.json'), { fassungen } = lies('daten/avb/fassungen.json');
const NEINJA = [['nein', false], ['ja', true]];

// Stufe eines Werts: 0 = schwächste Antwort. null = nicht erfasst.
const stufe = (k, opt, e) => {
  if (!e || e.wert == null || e.entfaellt) return null;
  if (k.typ !== 'zahl') { const i = opt.findIndex(o => o[1] === e.wert); return i < 0 ? null : i; }
  let r = null;
  opt.forEach((o, i) => { if (k.weniger_besser ? e.wert <= o[1] : e.wert >= o[1]) r = i; });
  return r;
};
const seiten = Object.entries(sparten).map(([id, a]) => {
  const sp = daten.sparten.find(s => s.id === id);
  const T = sp.tarife.filter(t => !t.bewertung.vorlaeufig && t.bewertung.score != null).sort((x, y) => y.bewertung.score - x.bewertung.score);
  const F = a.fragen.map(f => {
    const k = sp.kriterien.find(x => x.id === f.k);
    if (!k) throw new Error(`alttarif.json: ${id}/${f.k} fehlt im Katalog`);
    const opt = f.opt || NEINJA;
    if (k.typ === 'stufen' && opt.some(o => !k.stufen.some(s => s.wert === o[1]))) throw new Error(`alttarif.json: ${id}/${f.k}: Stufe unbekannt`);
    const w = T.map(t => stufe(k, opt, t.kriterien[f.k])), da = w.filter(x => x != null).sort((x, y) => x - y);
    const mitte = da[Math.floor((da.length - 1) / 2)];
    return { ...f, k, id: f.k, opt, w, mitte, n: da.length, mind: da.filter(x => x >= mitte).length, wichtig: !!k.mindest };
  });
  const alt = Object.entries(fassungen).flatMap(([tid, L]) => { const t = sp.tarife.find(x => x.id === tid); return t ? L.map(v => ({ name: `${t.anbieter} ${t.tarif}, Bedingungen von ${String(v.quelle.stand).slice(0, 4)}`, w: F.map(f => stufe(f.k, f.opt, v.kriterien[f.id])) })) : []; });
  return { id, a, sp, T, F, alt };
});

rmSync(ROOT + 'alttarif-check', { recursive: true, force: true });
const schreib = (p, s) => { mkdirSync(ROOT + p.replace(/[^/]+$/, ''), { recursive: true }); writeFileSync(ROOT + p, s); };
const WARNUNG = `<h2>Bevor Sie etwas ändern</h2>
<ul><li><b>Nie zuerst kündigen.</b> Erst wenn der neue Vertrag schriftlich bestätigt ist, sollte der alte enden. Sonst entsteht eine Lücke.</li>
<li><b>Fragen Sie zuerst Ihren Versicherer.</b> Oft lässt sich der alte Vertrag auf die aktuellen Bedingungen umstellen.</li>
<li><b>Alte Verträge können Vorteile haben,</b> zum Beispiel einen niedrigen Beitrag oder Zusagen, die es heute nicht mehr gibt. Bei Vorschäden oder Vorerkrankungen kann ein Wechsel schwierig sein.</li>
<li><b>Nur Bedingungen, kein Preis.</b> Der Check vergleicht ausgewählte Leistungen. Er ersetzt keine Beratung.</li></ul>`;

for (const { id, a, sp, T, F, alt } of seiten) {
  const D = { fragen: F.map(f => ({ kurz: f.frage, opt: f.opt.map(o => o[0]), mitte: f.mitte, wichtig: f.wichtig })), tarife: T.map((t, i) => [t.id, t.anbieter, t.tarif, t.bewertung.score, t.bewertung.klasse, F.map(f => f.w[i])]), alt };
  schreib(`alttarif-check/${a.slug}/index.html`, kopf(`Alte ${a.name} prüfen: Ist der Vertrag noch gut? – Versicherungs News Kompakt`, `Kostenloser Alttarif-Check ${a.name}: ${F.length} Fragen zum alten Vertrag beantworten und mit ${T.length} heutigen Tarifen vergleichen. Ohne Anmeldung, die Antworten bleiben im Browser.`, 2, `<link rel="canonical" href="${SITE}/alttarif-check/${a.slug}/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Alttarif-Check</a> › ${esc(a.name)}</p><p class="kicker">Alttarif-Check · ${esc(a.name)}</p><h1>Ist Ihr alter Vertrag noch gut?</h1>
<p class="lead">Nehmen Sie Ihre Bedingungen zur Hand und beantworten Sie ${F.length} Fragen. Wir vergleichen den Vertrag mit ${T.length} heutigen Tarifen. Was Sie nicht finden, lassen Sie auf „weiß nicht“.</p></section>
${alt.length ? `<p class="at-bsp"><b>Zum Ausprobieren:</b> ${alt.map((v, i) => `<button type="button" class="chip" data-alt="${i}">${esc(v.name)}</button>`).join(' ')}</p>` : ''}
<form id="at-f">${F.map((f, i) => `<fieldset class="scard at-q"><legend>${i + 1}. ${esc(f.frage)}</legend><p class="meta">${esc(f.wo)}</p><div class="at-o">${f.opt.map((o, j) => `<label><input type="radio" name="q${i}" value="${j}"> ${esc(o[0])}</label>`).join('')}<label><input type="radio" name="q${i}" value="" checked> weiß nicht</label></div></fieldset>`).join('\n')}
<p class="bt-aktion"><button type="submit" class="btn primary">Vertrag prüfen</button> <button type="reset" class="btn">Zurücksetzen</button></p></form>
<p class="meta">Ihre Antworten bleiben in diesem Browserfenster. Wir speichern und übertragen sie nicht.</p>
<section id="at-r" class="scard sf-mein" tabindex="-1" aria-live="polite" hidden></section>
<h2>Das ist heute üblich</h2>
<p>So antworten die ${T.length} Tarife, die wir für ${esc(sp.name)} vollständig bewertet haben. „Üblich“ heißt: Mindestens die Hälfte der Tarife bietet das oder mehr.</p>
<ul class="at-t">${F.map(f => `<li><b>${esc(f.frage)}</b><span>${esc(f.opt[f.mitte][0])}${f.mitte ? ` <small>(${f.mind} von ${f.n} Tarifen${f.mitte < f.opt.length - 1 ? ', oder besser' : ''})</small>` : ` <small>(bei ${f.w.filter(x => x === 0).length} von ${f.n} Tarifen)</small>`}</span></li>`).join('')}</ul>
${a.extra ? `<p>${esc(a.extra)}</p>` : ''}
${WARNUNG}
<p><a class="btn" href="../../avb/${id}/">Alle Tarife ${esc(sp.name)} vergleichen</a> <a class="btn" href="../">Andere Sparte prüfen</a></p>
<p class="meta">Stand der Tarifdaten: ${datum(daten.kennzahlen.stand)}. Tarife mit vorläufiger Bewertung sind nicht dabei.</p>
</main>
${fuss(2)}<script id="at-d" type="application/json">${JSON.stringify(D).replace(/</g, '\\u003c')}</script>
<script src="../../tools/alttarif-client.js" defer></script>
</body></html>
`);
}
schreib('alttarif-check/index.html', kopf('Alttarif-Check: Ist Ihre alte Versicherung noch gut? – Versicherungs News Kompakt', 'Alten Versicherungsvertrag kostenlos prüfen: wenige Fragen beantworten und mit den Bedingungen heutiger Tarife vergleichen. Für Haftpflicht, Hausrat, Wohngebäude, Unfall, Rechtsschutz und Hund.', 1, `<link rel="canonical" href="${SITE}/alttarif-check/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../">Start</a> › Alttarif-Check</p><p class="kicker">Kostenlos und ohne Anmeldung</p><h1>Ist Ihr Vertrag von 2015 noch gut?</h1>
<p class="lead">Versicherungsbedingungen werden mit den Jahren oft besser, alte Verträge bleiben aber häufig stehen. Beantworten Sie einige Fragen zu Ihrem Vertrag und sehen Sie, wo er hinter heutigen Tarifen liegt und wo er mithält.</p></section>
<h2>Welchen Vertrag möchten Sie prüfen?</h2>
<div class="vsp-grid">${seiten.map(({ a, T, F }) => `<a class="scard" href="${a.slug}/"><h3>${esc(a.name)}</h3><p>${F.length} Fragen, verglichen mit ${T.length} heutigen Tarifen</p></a>`).join('')}</div>
<h2>So funktioniert der Check</h2>
<ul><li>Sie brauchen den Versicherungsschein und die Bedingungen. Zu jeder Frage steht, nach welchem Wort Sie suchen können.</li><li>Verglichen wird mit den Tarifen aus unserem <a href="../avb/">AVB-Check</a>, jede Angabe dort hat eine Fundstelle im Bedingungstext.</li><li>Ihre Antworten bleiben im Browser.</li></ul>
<p><b>Nicht geeignet</b> ist der Check für Lebens-, Renten-, Berufsunfähigkeits- und Krankenversicherungen. Dort hängen Beitrag und Annahme von Alter und Gesundheit ab, ein Wechsel kann viel kosten. Lassen Sie sich dafür immer beraten.</p>
${WARNUNG}
</main>
${fuss(1)}</body></html>
`);
console.log(`Alttarif-Check: ${seiten.length} Sparten, ${seiten.reduce((n, s) => n + s.F.length, 0)} Fragen.`);
