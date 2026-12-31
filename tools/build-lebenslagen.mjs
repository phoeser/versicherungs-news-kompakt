// Wegweiser nach Lebenslage.
// Eingabe:  daten/lebenslagen.json (Texte, von Hand geschrieben), daten/avb.json (Zahlen und Tarife)
// Ausgabe:  lebenslagen/index.html, lebenslagen/<slug>/index.html
import { rmSync } from 'node:fs';
import { kopf, fuss, SITE } from './seite.mjs';
import { daten, STAND, SP, esc, klausel, verbreitung, tarifLink, gute, stark, lies, schreib, faqLd } from './bausteine-avb.mjs';

const { lebenslagen: L } = lies('daten/lebenslagen.json');
rmSync(new URL('../lebenslagen', import.meta.url).pathname, { recursive: true, force: true });
const frage = x => x.finder ? `<a href="../../${x.finder}">${esc(x.frage)}</a>` : esc(x.frage);

const sparte = ([sid, warum, ids], i) => {
  const sp = SP[sid], K = ids.map(id => klausel(`${sid}/${id}`));
  const alle = sp.tarife.filter(t => !t.bewertung.vorlaeufig), treffer = alle.filter(t => K.every(x => stark(t, x.k))), G = gute(treffer);
  return `<section class="scard ll-s"><h3>${i + 1}. <a href="../../avb/${sid}/">${esc(sp.name)}</a></h3><p>${esc(warum)}</p>
<ul>${K.map(x => `<li>${frage(x)}: ${verbreitung(x)}</li>`).join('')}</ul>
${G.length ? `<p><b>${treffer.length === 1 ? 'Ein Tarif ist' : `${treffer.length} von ${alle.length} Tarifen sind`} bei allen ${K.length} Punkten stark</b>${treffer.length === G.length ? ':' : ', zum Beispiel'} ${G.map(t => `${tarifLink(t, '../../')} (Score ${t.bewertung.score})`).join(', ')}.</p>`
    : alle.length ? `<p>Kein erfasster Tarif ist bei allen ${K.length} Punkten stark. Entscheiden Sie, welcher Punkt für Sie am wichtigsten ist.</p>` : ''}</section>`;
};

for (const l of L) {
  const url = `${SITE}/lebenslagen/${l.slug}/`, W = l.wichtig.map(([p, warum]) => ({ warum, ...klausel(p) }));
  schreib(`lebenslagen/${l.slug}/index.html`, kopf(`${l.frage} – Versicherungs News Kompakt`, l.antwort, 2, `<link rel="canonical" href="${url}">\n${faqLd([[l.frage, l.antwort]])}`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Lebenslagen</a> › ${esc(l.kurz)}</p><p class="kicker">Wegweiser nach Lebenslage</p><h1>${esc(l.frage)}</h1></section>
<p class="lead avb-kurz"><b>Kurz gesagt:</b> ${esc(l.antwort)}</p>
${l.text.map(t => `<p>${esc(t)}</p>`).join('\n')}
<h2>Drei Klauseln, auf die es ankommt</h2>
<div class="ll-w">${W.map(x => `<div class="scard"><p class="kicker">${esc(x.sp.name)}</p><h3>${frage(x)}</h3><p>${esc(x.warum)}</p><p class="meta">${x.k.typ === 'janein' ? 'Enthalten' : 'Im Markt'}: ${verbreitung(x)}</p></div>`).join('\n')}</div>
<h2>Welche Versicherung zuerst?</h2>
${l.sparten.map(sparte).join('\n')}
<h2>Das ist jetzt zu tun</h2>
<ol class="sf-schritte">${l.schritte.map(s => `<li>${esc(s)}</li>`).join('')}</ol>
<h2>Weiterlesen</h2>
<p>${l.quellen.map(([n, u]) => `<a href="${esc(u)}"${u.startsWith('http') ? ' rel="noopener"' : ''}>${esc(n)}</a>`).join(' · ')} · <a href="../../avb/begriffe/">Klauseln einfach erklärt</a></p>
<div class="chips">${L.filter(x => x !== l).map(x => `<a class="chip" href="../${x.slug}/">${esc(x.kurz)}</a>`).join(' ')}</div>
<p class="meta vfoot">Zahlen und Tarife aus dem AVB-Check, Datenstand ${STAND}. „Stark“ heißt: Leistung enthalten oder mindestens 80 von 100 Punkten bei der Regelung. Es sind nicht alle Tarife am Markt erfasst, Preise fließen nicht ein. Der Wegweiser gibt eine erste Orientierung und ersetzt keine Beratung.</p>
</main>
${fuss(2)}</body></html>
`);
}
schreib('lebenslagen/index.html', kopf('Welche Versicherung brauche ich wann? Wegweiser nach Lebenslage – Versicherungs News Kompakt', 'Zusammenziehen, Kind, Hauskauf, Haustier, Berufsstart oder Ruhestand: welche Versicherungen dann zählen und auf welche drei Klauseln es ankommt.', 1, `<link rel="canonical" href="${SITE}/lebenslagen/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../">Start</a> › Lebenslagen</p><p class="kicker">Wegweiser nach Lebenslage</p><h1>Was ändert sich gerade bei Ihnen?</h1>
<p class="lead">Wählen Sie Ihre Situation. Sie sehen, welche Versicherungen dann zählen, auf welche drei Klauseln es ankommt und was als Nächstes zu tun ist.</p></section>
<div class="vsp-grid">${L.map(l => `<a class="scard" href="${l.slug}/"><h2>${esc(l.titel)}</h2><p>${esc(l.antwort)}</p><p class="meta">${l.sparten.map(s => esc(SP[s[0]].name)).join(' · ')}</p></a>`).join('\n')}</div>
<p class="meta vfoot">${esc(daten.hinweis)}</p>
</main>
${fuss(1)}</body></html>
`);
console.log(`Lebenslagen: ${L.length} Seiten.`);
