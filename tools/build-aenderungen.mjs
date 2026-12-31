// Änderungsmelder: zeigt je Tarif, was sich zwischen zwei Fassungen der Bedingungen geändert hat.
// Eingabe:  daten/avb/fassungen.json (alte Fassungen), daten/avb/tarife-*.json (heutige Fassung), daten/avb/wache.json (Dokumenten-Wache)
// Ausgabe:  avb/aenderungen/index.html, avb/aenderungen/feed.xml, daten/avb-aenderungen.json
// Aufruf:   node tools/build-aenderungen.mjs (läuft auch am Ende von build-avb.mjs)
import { readFileSync, writeFileSync, mkdirSync, existsSync, readdirSync } from 'node:fs';
import { kopf, fuss, esc, datum, SITE } from './seite.mjs';
import { ladeAenderungen } from './fassungen.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const L = ladeAenderungen();
const wache = existsSync(ROOT + 'daten/avb/wache.json') ? lies('daten/avb/wache.json') : null;
const T = Object.fromEntries(readdirSync(ROOT + 'daten/avb').filter(f => /^tarife-.+\.json$/.test(f)).flatMap(f => lies(`daten/avb/${f}`).tarife).map(t => [t.id, t]));
const name = t => `${t.anbieter} ${t.tarif}`;
const RICHTUNG = { besser: ['▲', 'besser für Kunden'], schlechter: ['▼', 'schlechter für Kunden'], anders: ['●', 'anders geregelt'] };
const n = (z, eins, viele) => `${z} ${z === 1 ? eins : viele}`;
const summe = P => ['besser', 'schlechter', 'anders'].map(r => [P.filter(p => p.richtung === r).length, r]).filter(x => x[0])
  .map(([z, r]) => `${z} ${RICHTUNG[r][1]}`).join(', ');
const wertZelle = (w, h, f) => `<b>${esc(w)}</b>${h ? `<br><span class="vmute">${esc(h)}</span>` : ''}${f ? `<br><span class="vmute ae-f">${esc(f)}</span>` : ''}`;

const block = a => `<section class="ae-b" id="${a.id}-${a.neu.stand}">
<h2><a href="../tarif/${a.id}/">${esc(name(a.tarif))}</a></h2>
<p>${esc(a.sparte_name)}. Alte Fassung: ${datum(a.alt.stand)}, neue Fassung: ${datum(a.neu.stand)}. <b>${n(a.punkte.length, 'Regelung', 'Regelungen')} geändert:</b> ${esc(summe(a.punkte))}.</p>
<div class="vtab-wrap"><table class="vtab ae-tab"><thead><tr><th scope="col">Regelung</th><th scope="col">Vorher</th><th scope="col">Jetzt</th><th scope="col">Wirkung</th></tr></thead><tbody>
${a.punkte.map(p => `<tr><th scope="row">${esc(p.frage)}</th><td data-l="Vorher">${wertZelle(p.alt, p.alt_hinweis, p.alt_fundstelle)}</td><td data-l="Jetzt">${wertZelle(p.neu, p.neu_hinweis, p.neu_fundstelle)}</td><td data-l="Wirkung"><span class="ae-r ae-${p.richtung}"><span aria-hidden="true">${RICHTUNG[p.richtung][0]}</span> ${RICHTUNG[p.richtung][1]}</span></td></tr>`).join('\n')}
</tbody></table></div>
<p class="meta">Dokumente: <a href="${esc(a.alt.url)}" rel="nofollow">alte Fassung</a>, <a href="${esc(a.neu.url)}" rel="nofollow">neue Fassung</a>. Verglichen am ${datum(a.entdeckt)}.${a.hinweis ? ` ${esc(a.hinweis)}` : ''}</p>
</section>`;

const dok = wache ? Object.entries(wache.dokumente) : [];
const offen = dok.filter(([, d]) => d.geaendert).sort((a, b) => b[1].geaendert.localeCompare(a[1].geaendert));
const ueberwacht = dok.filter(([, d]) => d.hash).length;
const tarifeUeberwacht = new Set(dok.filter(([, d]) => d.hash).flatMap(([, d]) => d.tarife)).size;
const wacheHtml = `<h2 id="wache">Was gerade geprüft wird</h2>
${ueberwacht ? `<p>Wir rufen ${ueberwacht} Bedingungswerke zu ${tarifeUeberwacht} Tarifen einmal pro Woche ab und vergleichen den Text mit der Fassung, die wir überwachen. Am Anfang jedes Monats lesen wir die geänderten Dokumente und zeigen hier die Unterschiede. Letzter Durchlauf: ${datum(wache.geprueft)}.</p>` : ''}
${offen.length ? `<p>Bei diesen Dokumenten hat sich der Text geändert. Ob davon eine bewertete Regelung betroffen ist, steht erst nach der Auswertung fest. Die machen wir jeweils am Monatsanfang:</p>
<ul>${offen.map(([u, d]) => `<li>${d.tarife.map(id => T[id]).filter(Boolean).slice(0, 4).map(t => `<a href="../tarif/${t.id}/">${esc(name(t))}</a>`).join(', ')}${d.tarife.length > 4 ? ` und ${d.tarife.length - 4} weitere` : ''}: <a href="${esc(u)}" rel="nofollow">Dokument</a>, bemerkt am ${datum(d.geaendert)}</li>`).join('\n')}</ul>` : ueberwacht ? '<p>Zurzeit wartet kein geändertes Dokument auf die Auswertung.</p>' : '<p>Die wöchentliche Prüfung der Dokumente startet gerade.</p>'}`;

const punkteGesamt = L.reduce((s, a) => s + a.punkte.length, 0);
const titel = 'Geänderte Versicherungsbedingungen: alte und neue Fassung im Vergleich';
mkdirSync(ROOT + 'avb/aenderungen', { recursive: true });
writeFileSync(ROOT + 'avb/aenderungen/index.html', kopf(`${titel} – Versicherungs News Kompakt`, 'Der Änderungsmelder zeigt, welche Versicherer ihre Bedingungen geändert haben: Regelung für Regelung, vorher und jetzt, mit Fundstelle in beiden Fassungen.', 2,
  `<link rel="canonical" href="${SITE}/avb/aenderungen/">\n<link rel="alternate" type="application/rss+xml" title="Änderungsmelder" href="${SITE}/avb/aenderungen/feed.xml">\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Änderungsmelder</p><p class="kicker">Änderungsmelder</p><h1>Was hat sich in den Bedingungen geändert?</h1>
<p class="lead">Versicherer überarbeiten ihre Bedingungen, oft ohne große Ankündigung. Hier steht Regelung für Regelung, was vorher galt und was jetzt gilt, jeweils mit Fundstelle.</p>
<p>Bisher ausgewertet: ${n(L.length, 'neue Fassung', 'neue Fassungen')} mit ${n(punkteGesamt, 'geänderten Regelung', 'geänderten Regelungen')}.</p></section>
<div class="scard"><p><b>Gilt das auch für meinen Vertrag?</b> Meist nicht von selbst. Für einen laufenden Vertrag gelten in der Regel die Bedingungen, die bei Abschluss oder bei der letzten Umstellung vereinbart wurden. Welche Fassung das ist, steht im Versicherungsschein. Ist die neue Fassung besser, lohnt sich die Frage nach einer Umstellung.</p></div>
${L.map(block).join('\n')}
${wacheHtml}
<h2>So vergleichen wir</h2>
<p>Verglichen werden nur Regelungen, die wir in beiden Fassungen gelesen haben. Zwischen zwei Fassungen können weitere Fassungen liegen, die uns nicht vorliegen. Eigene Lesefehler korrigieren wir, ohne sie hier als Änderung zu zeigen. Maßgeblich ist immer das Originaldokument. Neue Einträge gibt es auch als <a href="feed.xml">RSS-Feed</a> und als <a href="../../daten/avb-aenderungen.json">JSON</a>.</p>
</main>
${fuss(2)}</body></html>
`);

const zeit = d => new Date(d + 'T06:30:00+01:00').toUTCString();
writeFileSync(ROOT + 'avb/aenderungen/feed.xml', `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>Änderungsmelder für Versicherungsbedingungen</title><link>${SITE}/avb/aenderungen/</link><description>Alte und neue Fassung von Versicherungsbedingungen im Vergleich.</description><language>de-DE</language><atom:link href="${SITE}/avb/aenderungen/feed.xml" rel="self" type="application/rss+xml"/>
${L.slice(0, 50).map(a => `<item><title>${esc(`${name(a.tarif)}: ${n(a.punkte.length, 'Regelung', 'Regelungen')} geändert`)}</title><link>${SITE}/avb/aenderungen/#${a.id}-${a.neu.stand}</link><guid isPermaLink="false">vnk-fassung-${a.id}-${a.neu.stand}</guid><pubDate>${zeit(a.entdeckt)}</pubDate><description>${esc(a.punkte.map(p => `${p.frage} Vorher: ${p.alt}. Jetzt: ${p.neu}.`).join(' '))}</description></item>`).join('\n')}
</channel></rss>
`);
writeFileSync(ROOT + 'daten/avb-aenderungen.json', JSON.stringify({ titel: 'Änderungsmelder für Versicherungsbedingungen', seite: `${SITE}/avb/aenderungen/`, lizenz: 'CC BY 4.0', geprueft: wache?.geprueft ?? null, wartend: [...new Set(offen.flatMap(([, d]) => d.tarife))],
  aenderungen: L.map(a => ({ tarif: a.id, name: name(a.tarif), sparte: a.sparte, alte_fassung: a.alt, neue_fassung: a.neu, entdeckt: a.entdeckt, punkte: a.punkte })) }));
console.log(`Änderungsmelder: ${L.length} Fassungen mit ${punkteGesamt} geänderten Regelungen, ${offen.length} Dokumente warten auf Auswertung.`);
