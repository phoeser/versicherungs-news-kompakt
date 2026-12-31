// Korrekturweg: Formular „Fehler melden oder neue Bedingungen einreichen“ (öffnet eine fertige E-Mail, speichert nichts) und Korrekturprotokoll.
// Eingabe:  daten/avb.json, daten/avb/korrekturen.json
// Ausgabe:  avb/korrektur/index.html
// Aufruf:   node tools/build-korrektur.mjs (läuft auch am Ende von build-avb.mjs)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { kopf, fuss, esc, datum, SITE } from './seite.mjs';
import { klarFrage } from './klauseln.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const daten = lies('daten/avb.json'), K = lies('daten/avb/korrekturen.json');
const T = Object.fromEntries(daten.sparten.flatMap(s => s.tarife.map(t => [t.id, { s, t }])));
for (const id of [...K.korrekturen.map(k => k.tarif), ...Object.keys(K.bestaetigt)]) if (!T[id]) throw new Error(`korrekturen.json: Tarif ${id} unbekannt`);
const D = daten.sparten.map(s => [s.name, s.kriterien.map(k => klarFrage(k)), s.tarife.map(t => [t.id, `${t.anbieter} ${t.tarif}`]).sort((a, b) => a[1].localeCompare(b[1], 'de'))]);
const L = [...K.korrekturen].sort((a, b) => b.datum.localeCompare(a.datum));
const best = Object.entries(K.bestaetigt).sort((a, b) => b[1].localeCompare(a[1]));
mkdirSync(ROOT + 'avb/korrektur', { recursive: true });
writeFileSync(ROOT + 'avb/korrektur/index.html', kopf('Fehler melden oder neue Bedingungen einreichen – AVB-Check – Versicherungs News Kompakt', 'Für Versicherer, Vermittler und Leser: falsche Angabe im AVB-Check melden, neue Bedingungen oder fehlende Tarife einreichen. So prüfen wir Hinweise.', 2, `<link rel="canonical" href="${SITE}/avb/korrektur/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Korrektur</p><p class="kicker">Für Versicherer, Vermittler und Leser</p><h1>Fehler melden oder neue Bedingungen einreichen</h1>
<p class="lead">Wir lesen die Bedingungen sorgfältig, aber nicht fehlerfrei. Wenn eine Angabe nicht stimmt oder eine neue Fassung gilt, sagen Sie es uns bitte. Am schnellsten geht es mit der Fundstelle im Bedingungswerk.</p></section>
<form class="scard" id="ko" novalidate>
<div class="bt-felder">
<label>Worum geht es?<select id="ko-a"><option>Eine Angabe ist falsch</option><option>Es gibt neue Bedingungen</option><option>Ein Tarif fehlt</option><option>Wir haben alle Angaben gegengelesen</option></select></label>
<label>Ich schreibe als<select id="ko-r"><option>Versicherer</option><option>Vermittler oder Makler</option><option>Leser</option></select></label>
<label>Sparte<select id="ko-s"></select></label>
<label data-t>Tarif<select id="ko-t"></select></label>
<label data-f hidden>Name des Tarifs<input id="ko-n" autocomplete="off" placeholder="Versicherer und Tarif"></label>
<label data-k>Welche Angabe?<select id="ko-k"></select></label>
<label data-w>Was steht in den Bedingungen?<input id="ko-w" autocomplete="off" placeholder="z. B. ja, bis 5.000 €"></label>
<label data-w>Fundstelle<input id="ko-f" autocomplete="off" placeholder="z. B. Ziffer 2.4 oder Seite 12"></label>
<label>Link zum Dokument<input id="ko-l" type="url" autocomplete="off" placeholder="https://"></label>
</div>
<p><label for="ko-x"><b>Anmerkung (freiwillig)</b></label><br><textarea id="ko-x" rows="4"></textarea></p>
<p class="bt-aktion"><a class="btn primary" id="ko-m" href="mailto:kontakt@versicherungs-news-kompakt.de">E-Mail mit diesen Angaben öffnen</a> <button type="button" class="btn" id="ko-c">Text kopieren</button> <span class="meta" id="ko-o" role="status"></span></p>
<p class="meta">Das Formular sendet und speichert nichts. Es öffnet eine fertige Nachricht in Ihrem Mailprogramm, die Sie vor dem Senden lesen und ändern können. PDF-Dateien hängen Sie dort an. Ohne Mailprogramm: Text kopieren und an <b>kontakt@versicherungs-news-kompakt.de</b> schicken.</p>
</form>
<noscript><p>Ohne JavaScript schreiben Sie bitte direkt an <a href="mailto:kontakt@versicherungs-news-kompakt.de">kontakt@versicherungs-news-kompakt.de</a>. Hilfreich sind Tarif, Kriterium, richtiger Wert, Fundstelle und Link zum Dokument.</p></noscript>
<h2 id="ablauf">So gehen wir mit Hinweisen um</h2>
<ul>
<li><b>Der Bedingungstext entscheidet.</b> Wir ändern eine Angabe, wenn sie sich mit einer Fundstelle belegen lässt. Das gilt für Versicherer genauso wie für Leser.</li>
<li><b>Gleiche Regeln für alle.</b> Eine Rückmeldung verbessert keinen Score von sich aus. Für Bewertungen nehmen wir kein Geld.</li>
<li><b>Korrekturen sind sichtbar.</b> Jeder berichtigte Wert steht unten im Protokoll, mit altem und neuem Stand. Namen und E-Mail-Adressen veröffentlichen wir nicht.</li>
<li><b>Neue Fassungen</b> erscheinen im <a href="../aenderungen/">Änderungsmelder</a>, mit dem Vergleich zur alten Fassung.</li>
<li><b>Etwas Geduld bitte.</b> Die Seite ist ein privates Hobbyprojekt. Wir antworten so schnell, wie es geht.</li>
</ul>
<h2 id="pruefvermerk">Was der Prüfvermerk auf den Tarifseiten bedeutet</h2>
<p>Auf jeder Tarifseite steht, wann wir die Bedingungen gelesen haben und welche Fassung das war. Wo der Versicherer den Abruf zulässt, vergleichen wir das Dokument außerdem jede Woche automatisch mit der bekannten Fassung. Liest ein Versicherer alle Angaben zu einem Tarif gegen, steht auch das mit Datum dort. Es bedeutet: Die Werte stimmen. Ein Lob für den Tarif ist es nicht.</p>
<h2 id="protokoll">Korrekturprotokoll</h2>
${L.length ? `<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Tarif</th><th scope="col">Angabe</th><th scope="col">Vorher</th><th scope="col">Jetzt</th><th scope="col">Hinweis von</th></tr></thead><tbody>
${L.map(k => { const { s, t } = T[k.tarif], kr = s.kriterien.find(x => x.id === k.kriterium); return `<tr><th scope="row"><a href="../tarif/${t.id}/">${esc(`${t.anbieter} ${t.tarif}`)}</a><span>${datum(k.datum)}</span></th><td data-l="Angabe">${esc(kr ? klarFrage(kr) : k.kriterium)}</td><td data-l="Vorher">${esc(k.vorher)}</td><td data-l="Jetzt"><b>${esc(k.nachher)}</b></td><td data-l="Hinweis von">${esc(k.von)}</td></tr>`; }).join('\n')}
</tbody></table></div>` : '<p>Das Protokoll startet am 31. Dezember 2026. Bisher ist kein Hinweis eingegangen, der zu einer Korrektur geführt hat.</p>'}
${best.length ? `<h2>Von Versicherern gegengelesen</h2><ul>${best.map(([id, d]) => `<li><a href="../tarif/${id}/">${esc(`${T[id].t.anbieter} ${T[id].t.tarif}`)}</a>, ${datum(d)}</li>`).join('')}</ul>` : ''}
</main>
${fuss(2)}<script>
(()=>{const D=${JSON.stringify(D).replace(/</g, '\\u003c')},$=i=>document.getElementById('ko-'+i),O=(v,t)=>{const o=document.createElement('option');o.value=v;o.textContent=t;return o;},zeig=(s,a)=>document.querySelectorAll('#ko ['+s+']').forEach(e=>e.hidden=!a);
D.forEach((d,i)=>$('s').appendChild(O(i,d[0])));
const fuell=()=>{const d=D[$('s').value];$('t').replaceChildren(...d[2].map(t=>O(t[0],t[1])));$('k').replaceChildren(O('','Bitte wählen'),...d[1].map(k=>O(k,k)));};
const text=()=>{const a=$('a').selectedIndex,L=['Anliegen: '+$('a').value,'Ich schreibe als: '+$('r').value,'Sparte: '+D[$('s').value][0]];
if(a===2)L.push('Tarif: '+$('n').value);else L.push('Tarif: '+($('t').selectedOptions[0]||{}).textContent,'Seite: ${SITE}/avb/tarif/'+$('t').value+'/');
if(a===0)L.push('Angabe: '+$('k').value,'Laut Bedingungen: '+$('w').value,'Fundstelle: '+$('f').value);
L.push('Dokument: '+$('l').value);if($('x').value.trim())L.push('','Anmerkung: '+$('x').value.trim());return L.join('\\n');};
const betreff=()=>'AVB-Check: '+$('a').value+' ('+($('a').selectedIndex===2?$('n').value||D[$('s').value][0]:($('t').selectedOptions[0]||{}).textContent)+')';
const neu=()=>{const a=$('a').selectedIndex;zeig('data-t',a!==2);zeig('data-f',a===2);zeig('data-k',a===0);zeig('data-w',a===0);$('m').href='mailto:kontakt@versicherungs-news-kompakt.de?subject='+encodeURIComponent(betreff())+'&body='+encodeURIComponent(text());$('o').textContent='';};
const P=new URLSearchParams(location.search),w=P.get('t'),i=w?D.findIndex(d=>d[2].some(t=>t[0]===w)):-1;if(i>=0)$('s').value=i;fuell();if(i>=0)$('t').value=w;
$('s').addEventListener('change',fuell);document.getElementById('ko').addEventListener('input',neu);document.getElementById('ko').addEventListener('change',neu);document.getElementById('ko').addEventListener('submit',e=>e.preventDefault());neu();
$('c').addEventListener('click',()=>{const t=betreff()+'\\n\\n'+text(),ok=()=>{$('o').textContent='Kopiert.';};navigator.clipboard?navigator.clipboard.writeText(t).then(ok,()=>{$('o').textContent='Kopieren hat nicht geklappt.';}):($('o').textContent='Kopieren geht in diesem Browser nicht.');});})();
</script>
</body></html>
`);
console.log(`Korrekturweg: ${L.length} Korrekturen, ${best.length} Tarife gegengelesen.`);
