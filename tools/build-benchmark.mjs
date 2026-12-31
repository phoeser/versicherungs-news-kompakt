// Benchmark je Versicherer und Merkliste (beide laufen im Browser, dieselben Kurzdaten).
// Eingabe:  daten/avb.json, daten/avb-aenderungen.json (von build-aenderungen.mjs)
// Ausgabe:  avb/benchmark/index.html, merkliste/index.html, avb/tarife-kompakt.json, avb/merkliste.js, avb/benchmark.js,
//           avb/tarif/<id>/feed.xml (RSS je Tarif, damit die Merkliste ohne Newsletter und ohne Konto meldet)
import { copyFileSync } from 'node:fs';
import { kopf, fuss, SITE } from './seite.mjs';
import { daten, STAND, esc, stark, wertText, klarFrage, pct, lies, schreib } from './bausteine-avb.mjs';
import { median, rohscore, hebel, weg } from './bewertung.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const anbieterId = Object.fromEntries(daten.anbieter.flatMap(a => a.sparten.flatMap(s => [s.spitze, s.einstieg]).filter(Boolean).map(t => [t.id, a.id])));
const nameZuId = Object.fromEntries(daten.sparten.flatMap(s => s.tarife).filter(t => anbieterId[t.id]).map(t => [t.anbieter, anbieterId[t.id]]));

const sparten = {}, tarife = [];
for (const sp of daten.sparten) {
  const voll = sp.tarife.filter(t => !t.bewertung.vorlaeufig);
  // Welche Regelungen erfüllen wie viele Tarife? Für „fehlt hier, haben x %“.
  const anteil = Object.fromEntries(sp.kriterien.map(k => { const m = sp.tarife.filter(t => t.bewertung.punkte[k.id] != null); return [k.id, pct(m.filter(t => stark(t, k)).length, m.length)]; }));
  const ix = Object.fromEntries(sp.kriterien.map((k, i) => [k.id, i]));
  sparten[sp.id] = { n: sp.name, t: sp.tarife.length, v: voll.length, m: voll.length ? Math.round(median(voll.map(t => t.bewertung.score))) : null, b: voll.length ? Math.max(...voll.map(t => t.bewertung.score)) : null,
    g: sp.gruppen.map(g => { const w = voll.map(t => t.bewertung.gruppen[g.id]).filter(x => x != null); return [g.name, w.length ? Math.round(median(w)) : null]; }),
    k: sp.kriterien.map(k => [klarFrage(k), anteil[k.id]]) };
  for (const t of sp.tarife) {
    const b = t.bewertung, roh = rohscore(sp, b.punkte);
    if (b.score != null && Math.round(roh) !== b.score) throw new Error(`Benchmark: ${t.id} hat ${b.score}, nachgerechnet ${roh}`);
    if (!nameZuId[t.anbieter]) throw new Error(`Benchmark: Anbieter ${t.anbieter} ohne Kennung`);
    const x = { i: t.id, a: nameZuId[t.anbieter], n: `${t.anbieter} ${t.tarif}`, s: sp.id, p: b.score, k: b.klasse, r: t.rang, st: t.quelle.stand };
    if (!b.vorlaeufig) {
      const w = weg(sp, t), H = hebel(sp, t);
      x.g = sp.gruppen.map(g => b.gruppen[g.id]);
      if (w) { x.z = [w.ziel, w.ab, w.reicht ? 1 : 0]; x.w = w.schritte.map(id => [ix[id], wertText(sp.kriterien[ix[id]], t.kriterien[id])]); x.mv = b.mindest_verfehlt; }
      // Schwächen, die im Markt die wenigsten haben: verbreitete Leistungen, die hier fehlen
      x.l = H.filter(({ k }) => !stark(t, k) && anteil[k.id] >= 60).sort((a, b) => anteil[b.k.id] - anteil[a.k.id]).slice(0, 6).map(({ k }) => [ix[k.id], wertText(k, t.kriterien[k.id])]);
      x.h = sp.kriterien.filter(k => stark(t, k) && anteil[k.id] < 40).sort((a, b) => anteil[a.id] - anteil[b.id]).slice(0, 6).map(k => [ix[k.id], wertText(k, t.kriterien[k.id])]);
    }
    tarife.push(x);
  }
}
schreib('avb/tarife-kompakt.json', JSON.stringify({ stand: daten.kennzahlen.stand, sparten, tarife }));

// ---------- RSS je Tarif ----------
const A = lies('daten/avb-aenderungen.json').aenderungen, T = new Map(tarife.map(t => [t.i, t]));
const zeit = d => new Date(d + 'T06:30:00+01:00').toUTCString();
for (const sp of daten.sparten) for (const t of sp.tarife) {
  const url = `${SITE}/avb/tarif/${t.id}/`, name = esc(`${t.anbieter} ${t.tarif}`);
  const items = A.filter(a => a.tarif === t.id).sort((a, b) => b.entdeckt.localeCompare(a.entdeckt)).map(a => `<item><title>${name}: ${a.punkte.length} ${a.punkte.length === 1 ? 'Regelung' : 'Regelungen'} geändert</title><link>${SITE}/avb/aenderungen/#${t.id}-${a.neue_fassung.stand}</link><guid isPermaLink="false">vnk-fassung-${t.id}-${a.neue_fassung.stand}</guid><pubDate>${zeit(a.entdeckt)}</pubDate><description>${esc(a.punkte.map(p => `${p.frage} Vorher: ${p.alt}. Jetzt: ${p.neu}.`).join(' '))}</description></item>`);
  const gelesen = /^\d{4}-\d{2}-\d{2}$/.test(t.quelle.abgerufen || '') ? t.quelle.abgerufen : null;
  if (!items.length) items.push(`<item><title>${name}: noch keine Änderung</title><link>${url}</link><guid isPermaLink="false">vnk-start-${t.id}</guid>${gelesen ? `<pubDate>${zeit(gelesen)}</pubDate>` : ''}<description>Wir haben die Fassung ${esc(t.quelle.stand)} ausgewertet. Sobald eine neue Fassung ausgewertet ist, steht sie hier.</description></item>`);
  schreib(`avb/tarif/${t.id}/feed.xml`, `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>${name} (${esc(sp.name)}): Änderungen der Bedingungen</title><link>${url}</link><description>Neue Fassungen der Versicherungsbedingungen dieses Tarifs, ausgewertet von Versicherungs News Kompakt.</description><language>de-DE</language><atom:link href="${url}feed.xml" rel="self" type="application/rss+xml"/>
${items.join('\n')}
</channel></rss>
`);
}

// ---------- Seiten ----------
copyFileSync(ROOT + 'tools/merkliste-client.js', ROOT + 'avb/merkliste.js');
copyFileSync(ROOT + 'tools/benchmark-client.js', ROOT + 'avb/benchmark.js');
const anbieter = [...new Set(tarife.map(t => t.a))].map(id => [id, daten.anbieter.find(a => a.id === id).name, tarife.filter(t => t.a === id).length]).sort((a, b) => a[1].localeCompare(b[1], 'de'));
schreib('avb/benchmark/index.html', kopf('Benchmark: Bedingungen eines Versicherers im Marktvergleich – Versicherungs News Kompakt', 'Versicherer wählen und sehen, wo jeder Tarif gegenüber dem Markt steht und welche Regelungen bis zur nächsten Klasse fehlen.', 2, `<link rel="canonical" href="${SITE}/avb/benchmark/">\n`, 'avb') + `
<main class="wrap bt">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Benchmark</p><p class="kicker">Für Produktentwicklung und Vertrieb</p><h1 id="bm-t">Wo stehen die Tarife eines Versicherers?</h1>
<p class="lead bt-nodruck">Wählen Sie einen Versicherer. Sie sehen zu jedem Tarif den Abstand zum Markt, die Lücken und die Regelungen, die bis zur nächsten Klasse fehlen.</p></section>
<form class="scard bt-nodruck" id="bm-f"><div class="bt-felder"><label>Versicherer<select id="bm-a"><option value="">Bitte wählen</option>${anbieter.map(([id, n, z]) => `<option value="${id}">${esc(n)} (${z})</option>`).join('')}</select></label><label>Sparte<select id="bm-s"><option value="">Alle Sparten</option></select></label></div>
<p class="bt-aktion"><button type="button" class="btn" id="bm-p" hidden>Als PDF speichern oder drucken</button></p></form>
<div id="bm" data-base="../../" aria-live="polite"></div>
<noscript><p>Der Benchmark braucht JavaScript. Alle Werte stehen auch auf den <a href="../">Seiten der Sparten</a>.</p></noscript>
<h2>So rechnen wir</h2>
<ul><li>Die Mitte des Marktes ist der Median aller vollständig bewerteten Tarife der Sparte.</li><li>Für den Weg zur nächsten Klasse setzen wir einzelne Regelungen auf den besten Wert und rechnen den Score neu. Fehlende Mindeststandards kommen zuerst, dann die Regelungen mit der größten Wirkung.</li><li>Der Weg ist eine Rechnung und keine Empfehlung. Er sagt nichts über Kosten, Nachfrage oder Schadenverlauf.</li><li>Vorläufig bewertete Tarife haben noch keine Klasse und deshalb keinen Benchmark.</li></ul>
<p>Stimmt ein Wert nicht? Bitte <a href="../korrektur/">mit Fundstelle melden</a>. Wir prüfen und veröffentlichen die Korrektur mit Datum.</p>
<p class="meta vfoot">Datenstand ${STAND}. ${esc(daten.hinweis)}</p>
</main>
${fuss(2)}<script src="../benchmark.js" defer></script>
</body></html>
`);
schreib('merkliste/index.html', kopf('Merkliste: Tarife beobachten und Änderungen sehen – Versicherungs News Kompakt', 'Tarife merken und sehen, ob der Versicherer seine Bedingungen geändert hat. Ohne Konto und ohne Newsletter, auf Wunsch per RSS.', 1, `<link rel="canonical" href="${SITE}/merkliste/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../">Start</a> › Merkliste</p><p class="kicker">Ohne Konto, ohne Newsletter</p><h1>Ihre Merkliste</h1>
<p class="lead">Merken Sie sich Ihren Tarif oder die Tarife Ihrer Kunden. Hier sehen Sie, ob sich die Bedingungen oder unsere Bewertung seitdem geändert haben.</p></section>
<div class="scard" id="ml-neu"><label for="ml-q"><b>Tarif hinzufügen</b></label><input id="ml-q" type="search" list="ml-d" autocomplete="off" placeholder="Zum Beispiel HUK-COBURG Classic"><datalist id="ml-d"></datalist><p class="meta" id="ml-m" role="status"></p></div>
<div id="ml" data-base="../"></div>
<noscript><p>Die Merkliste braucht JavaScript, weil sie nur in Ihrem Browser gespeichert wird.</p></noscript>
<h2>Automatisch erfahren, wenn sich etwas ändert</h2>
<p>Zu jedem Tarif gibt es einen RSS-Feed. Mit einem Feedreader, zum Beispiel Feedly, Inoreader oder Thunderbird, bekommen Sie neue Fassungen von selbst angezeigt. Über die Datei für den Feedreader nehmen Sie alle gemerkten Tarife auf einmal auf.</p>
<h2>Was wird gespeichert?</h2>
<p>Die Liste liegt nur in diesem Browser. Wir sehen nicht, welche Tarife Sie sich merken. Löschen Sie die Browserdaten, ist auch die Liste weg. Mit dem Link zum Übertragen nehmen Sie sie auf ein anderes Gerät mit.</p>
<p class="meta vfoot">Wir kontrollieren die Dokumente wöchentlich und werten neue Fassungen am Monatsanfang aus. Für einen laufenden Vertrag gilt in der Regel die Fassung, die bei Abschluss vereinbart wurde. ${esc(daten.hinweis)}</p>
</main>
${fuss(1)}<script src="../avb/merkliste.js" defer></script>
</body></html>
`);
console.log(`Benchmark: ${tarife.filter(t => t.g).length} Tarife, ${anbieter.length} Anbieter; Merkliste mit ${tarife.length} RSS-Feeds.`);
