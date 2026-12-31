// Marktstandard: Wie viel Prozent der erfassten Tarife eine Leistung bieten, je Sparte und Kriterium.
// Eingabe:  daten/avb.json     Ausgabe: avb/marktstandard/index.html, daten/marktstandard.json
import { kopf, fuss, SITE } from './seite.mjs';
import { daten, STAND, SP, FINDER, esc, klausel, pct, schreib, wertText, ld } from './bausteine-avb.mjs';

const MIN = 8; // darunter sagt ein Prozentwert zu wenig aus
const S = daten.sparten.filter(s => s.tarife.length >= MIN).map(s => ({ s, K: s.kriterien.filter(k => !k.id.startsWith('transparenz_') && s.tarife.filter(t => t.kriterien[k.id]?.wert != null).length >= MIN).map(k => klausel(`${s.id}/${k.id}`)).filter(x => x.mit.length >= MIN) }));
const stufe = p => p >= 75 ? ['Standard', 'ms-s'] : p >= 40 ? ['verbreitet', 'ms-v'] : p > 0 ? ['selten', 'ms-r'] : ['bietet keiner', 'ms-r'];
const jn = K => K.filter(x => x.k.typ === 'janein').map(x => ({ ...x, p: pct(x.ja.length, x.mit.length) })).sort((a, b) => b.p - a.p);
const zahl = K => K.filter(x => x.k.typ !== 'janein');
const mitte = x => wertText(x.k, x.mit[x.mit.length >> 1].e);
const name = x => FINDER[x.pfad] ? `<a href="../../${x.finder}">${esc(x.frage)}</a>` : esc(x.frage);
const block = ({ s, K }) => {
  const J = jn(K), Z = zahl(K);
  return `<details class="scard ms" id="${s.id}"><summary><h2>${esc(s.name)}</h2><span class="meta">${s.tarife.length} Tarife · ${J.filter(x => x.p >= 75).length} Leistungen sind Standard, ${J.filter(x => x.p < 40).length} sind selten</span></summary>
<div class="vtab-wrap"><table class="vtab gtab"><thead><tr><th scope="col">Leistung</th><th scope="col">Anteil der Tarife</th><th scope="col">Einordnung</th></tr></thead><tbody>
${J.map(x => `<tr><th scope="row">${name(x)}</th><td data-l="Anteil"><span class="ms-b" aria-hidden="true"><i style="width:${x.p}%"></i></span><b>${x.p}\u00a0%</b> <span class="vmute ms-n">(${x.ja.length} von ${x.mit.length})</span></td><td data-l="Einordnung"><span class="ms-m ${stufe(x.p)[1]}">${stufe(x.p)[0]}</span></td></tr>`).join('\n')}
</tbody></table></div>
${Z.length ? `<h3>Grenzen und Beträge</h3>
<div class="vtab-wrap"><table class="vtab gtab"><thead><tr><th scope="col">Regelung</th><th scope="col">Mitte des Feldes</th><th scope="col">Bester Wert</th></tr></thead><tbody>
${Z.map(x => `<tr><th scope="row">${name(x)}</th><td data-l="Mitte"><b>${esc(mitte(x))}</b></td><td data-l="Bester Wert">${esc(wertText(x.k, x.mit[0].e))}</td></tr>`).join('\n')}
</tbody></table></div>` : ''}
<p><a href="../${s.id}/">Alle Tarife: ${esc(s.name)}</a> · <a href="../${s.id}/vergleich/">Tarife vergleichen</a></p></details>`;
};
const alleJ = S.flatMap(({ s, K }) => jn(K).map(x => ({ ...x, s })));
const std = alleJ.filter(x => x.p >= 75).length, selten = alleJ.filter(x => x.p < 40).length;
const url = `${SITE}/avb/marktstandard/`;
schreib('avb/marktstandard/index.html', kopf('Marktstandard: Was Versicherungen heute üblicherweise leisten – Versicherungs News Kompakt', `Welche Leistung ist Standard, welche selten? Anteil der Tarife je Klausel in ${S.length} Sparten, ausgezählt aus den Versicherungsbedingungen.`, 2, `<link rel="canonical" href="${url}">\n${ld({ '@context': 'https://schema.org', '@type': 'Dataset', name: 'Marktstandard in Versicherungsbedingungen', description: `Anteil der Tarife je Leistung in ${S.length} Versicherungssparten.`, url, license: 'https://creativecommons.org/licenses/by/4.0/', creator: { '@type': 'Organization', name: 'Versicherungs News Kompakt', url: SITE + '/' }, distribution: { '@type': 'DataDownload', encodingFormat: 'application/json', contentUrl: `${SITE}/daten/marktstandard.json` } })}`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Marktstandard</p><p class="kicker">AVB-Check · Marktstandard</p>
<h1>Was ist heute Standard, was ist selten?</h1>
<p class="lead">Ist diese Leistung etwas Besonderes oder hat sie fast jeder? Wir haben ausgezählt, wie viele Tarife eine Leistung in ihren Bedingungen haben. In ${S.length} Sparten sind ${std} Leistungen Standard, ${selten} sind selten.</p></section>
<div class="scard"><p><b>So lesen Sie die Tabellen.</b> Standard heißt: Mindestens 75 Prozent der erfassten Tarife haben die Leistung. Fehlt sie in Ihrem Vertrag, lohnt ein Vergleich. Verbreitet sind Leistungen ab 40 Prozent, darunter nennen wir sie selten.</p>
<p class="meta">Gezählt sind die von uns erfassten Tarife, nicht alle am Markt und nicht die verkauften Verträge. Viele Anbieter sind mit mehreren Tarifstufen dabei. Leistungen, die nur als Zusatzbaustein erhältlich sind, zählen als nicht enthalten.</p></div>
<p class="ms-nav">${S.map(({ s }) => `<a class="chip" href="#${s.id}">${esc(s.name)}</a>`).join(' ')}</p>
${S.map(block).join('\n')}
<p class="meta vfoot">Datenstand ${STAND}. Sparten mit weniger als ${MIN} erfassten Tarifen fehlen, weil Prozentwerte dort wenig aussagen. Zahlen als <a href="../../daten/marktstandard.json">JSON</a>, Lizenz CC BY 4.0. ${esc(daten.hinweis)}</p>
</main>
${fuss(2)}<script>(()=>{const auf=()=>{const e=document.getElementById(location.hash.slice(1));if(e&&e.tagName==='DETAILS'){e.open=true;e.scrollIntoView();}};addEventListener('hashchange',auf);auf();})();</script>
</body></html>
`);
schreib('daten/marktstandard.json', JSON.stringify({ titel: 'Marktstandard in Versicherungsbedingungen', seite: url, lizenz: 'CC BY 4.0', stand: daten.kennzahlen.stand,
  sparten: S.map(({ s, K }) => ({ id: s.id, name: s.name, tarife: s.tarife.length, leistungen: K.map(x => x.k.typ === 'janein' ? { id: x.k.id, frage: x.frage, ja: x.ja.length, von: x.mit.length, prozent: pct(x.ja.length, x.mit.length) } : { id: x.k.id, frage: x.frage, mitte: mitte(x), bester: wertText(x.k, x.mit[0].e), von: x.mit.length }) })) }));
console.log(`Marktstandard: ${S.length} Sparten, ${std} Standard, ${selten} selten.`);
