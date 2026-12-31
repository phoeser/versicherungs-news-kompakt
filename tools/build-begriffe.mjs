// Klauseln in einfacher Sprache.
// Eingabe:  daten/avb/begriffe.json (Texte, von Hand geschrieben), daten/avb.json (Zahlen und Tarife)
// Ausgabe:  avb/begriffe/index.html, avb/begriffe/<slug>/index.html
import { kopf, fuss, SITE } from './seite.mjs';
import { daten, STAND, esc, klausel, verbreitung, tarifLink, gute, stark, wertText, lies, schreib, faqLd, ld } from './bausteine-avb.mjs';

const { begriffe: B } = lies('daten/avb/begriffe.json');
const zeile = x => {
  const G = gute(x.sp.tarife.filter(t => stark(t, x.k)));
  return `<tr><th scope="row"><a href="../../${x.sp.id}/">${esc(x.sp.name)}</a><span>${esc(x.frage)}</span></th><td data-l="Im Markt">${esc(verbreitung(x))}</td><td data-l="Gute Beispiele">${G.length ? G.map(t => `${tarifLink(t, '../../../')}${x.k.typ === 'janein' ? '' : `: ${esc(wertText(x.k, t.kriterien[x.k.id]))}`}`).join('<br>') : '–'}</td><td data-l="Alle Tarife">${x.finder ? `<a href="../../../${x.finder}">Klausel-Finder</a>` : x.sp.tarife.length >= 8 ? `<a href="../../marktstandard/#${x.sp.id}">Marktstandard</a>` : `<a href="../../${x.sp.id}/">Alle Tarife</a>`}</td></tr>`;
};
for (const [i, b] of B.entries()) {
  const url = `${SITE}/avb/begriffe/${b.slug}/`, X = b.kriterien.map(klausel), v = B[(i + B.length - 1) % B.length], n = B[(i + 1) % B.length];
  schreib(`avb/begriffe/${b.slug}/index.html`, kopf(`${b.frage} – Versicherungs News Kompakt`, b.kurz, 3, `<link rel="canonical" href="${url}">\n${faqLd([[b.frage, b.kurz]])}${ld({ '@context': 'https://schema.org', '@type': 'DefinedTerm', name: b.name, description: b.kurz, url, inDefinedTermSet: `${SITE}/avb/begriffe/` })}`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../../">Start</a> › <a href="../../">AVB-Check</a> › <a href="../">Einfach erklärt</a> › ${esc(b.name)}</p><p class="kicker">Klauseln einfach erklärt</p><h1>${esc(b.frage)}</h1></section>
<p class="lead avb-kurz"><b>Kurz gesagt:</b> ${esc(b.kurz)}</p>
${b.text.map(t => `<p>${esc(t)}</p>`).join('\n')}
<div class="scard bg-b"><h2>Ein Beispiel</h2><p>${esc(b.beispiel)}</p></div>
<h2>Darauf sollten Sie achten</h2>
<ul>${b.achten.map(a => `<li>${esc(a)}</li>`).join('')}</ul>
<h2>So regeln es die Tarife</h2>
<div class="vtab-wrap"><table class="vtab gtab"><thead><tr><th scope="col">Sparte und Regelung</th><th scope="col">Im Markt</th><th scope="col">Gute Beispiele</th><th scope="col">Alle Tarife</th></tr></thead><tbody>
${X.map(zeile).join('\n')}
</tbody></table></div>
<p class="meta">Die Beispiele sind Tarife, die bei dieser Regelung stark sind, sortiert nach dem Score des ganzen Tarifs. Je Anbieter nennen wir einen.</p>
${b.recht.length ? `<p>Im Gesetz nachlesen: ${b.recht.map(([n, u]) => `<a href="${esc(u)}" rel="noopener">${esc(n)}</a>`).join(' · ')}</p>` : ''}
<nav class="pager" aria-label="Weitere Begriffe"><a href="../${v.slug}/"><small>Zurück</small>${esc(v.name)}</a><a class="nx" href="../${n.slug}/"><small>Weiter</small>${esc(n.name)}</a></nav>
<p class="meta vfoot">Datenstand ${STAND}. Das Beispiel ist erfunden und vereinfacht. ${esc(daten.hinweis)}</p>
</main>
${fuss(3)}</body></html>
`);
}
schreib('avb/begriffe/index.html', kopf('Versicherungsklauseln einfach erklärt – Versicherungs News Kompakt', `${B.length} wichtige Klauseln in einfacher Sprache: Was heißt grobe Fahrlässigkeit, Unterversicherung oder Gliedertaxe? Mit Beispiel und Tarifen, die es gut regeln.`, 2, `<link rel="canonical" href="${SITE}/avb/begriffe/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Einfach erklärt</p><p class="kicker">Klauseln einfach erklärt</p><h1>Was steht da eigentlich im Vertrag?</h1>
<p class="lead">${B.length} Begriffe, die über Geld oder kein Geld entscheiden. Jeder mit einem Beispiel aus dem Alltag und mit Tarifen, die es gut regeln.</p></section>
<div class="vsp-grid">${B.map(b => `<a class="scard" href="${b.slug}/"><h2>${esc(b.name)}</h2><p>${esc(b.kurz)}</p></a>`).join('\n')}</div>
<p>Sie suchen eine bestimmte Leistung? Dann hilft der <a href="../klauseln/">Klausel-Finder</a>.</p>
</main>
${fuss(2)}</body></html>
`);
console.log(`Begriffe: ${B.length} Seiten.`);
