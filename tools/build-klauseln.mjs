// Klausel-Finder und Score-Siegel aus dem AVB-Check.
// Eingabe:  daten/avb.json (von build-avb.mjs), daten/avb/klausel-fragen.json (Fragen, von Hand geschrieben)
// Ausgabe:  avb/klauseln/ (Übersicht mit Suche), avb/klauseln/<sparte>/<slug>/ (eine Seite je Frage),
//           avb/siegel/ (Einbett-Code) und avb/siegel/<tarif>.svg (Siegel je Tarif mit Klasse)
// Aufruf:   node tools/build-klauseln.mjs (läuft auch automatisch am Ende von build-avb.mjs)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { kopf, fuss, esc, SITE } from './seite.mjs';
import { ladeKlauseln, wertText } from './klauseln.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const schreib = (p, s) => { mkdirSync(ROOT + p.replace(/[^/]+$/, ''), { recursive: true }); writeFileSync(ROOT + p, s); };
const daten = JSON.parse(readFileSync(ROOT + 'daten/avb.json', 'utf8'));
const STAND = daten.kennzahlen.stand.split('-').reverse().join('.');
const KL_CSS = { Top: 'k5', Stark: 'k4', Gut: 'k3', Solide: 'k2', Basis: 'k1' };
const badge = b => b.klasse ? `<span class="avb-kl ${KL_CSS[b.klasse]}">${esc(b.klasse)}</span>` : '<span class="avb-kl k0" title="Noch nicht alle Kriterien erfasst">vorläufig</span>';
const ld = o => `<script type="application/ld+json">${JSON.stringify(o).replace(/</g, '\\u003c')}</script>\n`;

const K = ladeKlauseln(daten);

// ---------- Eine Seite je Frage ----------
const tabelle = (x, zeilen) => `<div class="vtab-wrap"><table class="vtab gtab"><thead><tr><th scope="col">Tarif</th><th scope="col">Regelung</th><th scope="col">Fundstelle</th><th scope="col" class="num" title="VNK-Bedingungsscore des ganzen Tarifs">Score</th><th scope="col">Klasse</th></tr></thead><tbody>
${zeilen.map(({ t, e }) => `<tr><th scope="row"><a href="../../../tarif/${t.id}/">${esc(t.anbieter)} ${esc(t.tarif)}</a><span>Bedingungen Stand ${esc(t.quelle.stand)}</span></th><td data-l="Regelung"><b>${esc(wertText(x.k, e))}</b>${e.pruefen ? ' <span title="Zweitprüfung offen">⚑</span>' : ''}${e.hinweis ? `<br><span class="vmute">${esc(e.hinweis)}</span>` : ''}</td><td data-l="Fundstelle" class="vmute">${esc(e.fundstelle || '–')}</td><td class="num" data-l="Score">${t.bewertung.score ?? '–'}</td><td data-l="Klasse">${badge(t.bewertung)}</td></tr>`).join('\n')}
</tbody></table></div>`;

for (const x of K) {
  const url = `${SITE}/${x.pfad}`;
  const andere = K.filter(y => y.sparte === x.sparte && y !== x);
  const faq = { '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: [{ '@type': 'Question', name: x.frage, acceptedAnswer: { '@type': 'Answer', text: `${x.antwort} ${x.erklaerung}` } }] };
  const liste = x.k.typ === 'janein'
    ? `<h2>${x.ja.length === 1 ? 'Dieser Tarif leistet' : `Diese ${x.ja.length} Tarife leisten`}</h2>
${x.ja.length ? tabelle(x, x.ja) : '<p>Unter den erfassten Tarifen ist keiner mit dieser Leistung.</p>'}
${x.nein.length ? `<details class="scard"><summary><b>Nicht enthalten oder nicht eindeutig geregelt: ${x.nein.length} ${x.nein.length === 1 ? 'Tarif' : 'Tarife'}</b></summary><p class="meta">Was die Bedingungen nicht eindeutig regeln, zählt im AVB-Check als nicht versichert. Manche Anbieter bieten die Leistung über einen Zusatzbaustein an, das steht dann im Hinweis.</p>
${tabelle(x, x.nein)}</details>` : ''}`
    : `<h2>Alle ${x.mit.length} Tarife im Vergleich</h2>
${tabelle(x, x.mit)}`;
  schreib(`${x.pfad}index.html`, kopf(`${x.frage} – Versicherungs News Kompakt`, x.antwort, 4, `<link rel="canonical" href="${url}">\n${ld(faq)}`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../../../">Start</a> › <a href="../../../">AVB-Check</a> › <a href="../../#${x.sparte}">Klausel-Finder</a> › ${esc(x.kurz)}</p>
<p class="kicker">Klausel-Finder · ${esc(x.sp.name)}</p>
<h1>${esc(x.frage)}</h1>
</section>
<p class="lead avb-kurz"><b>Kurz gesagt:</b> ${esc(x.antwort)}</p>
<p>${esc(x.erklaerung)}</p>
<p class="meta">Datenstand ${STAND}. Die Reihenfolge sagt nichts über den Preis. Ein Tarif mit dieser Leistung kann an anderer Stelle schwächer sein, deshalb steht der Score des ganzen Tarifs daneben.</p>
${liste}
${x.offen ? `<p class="meta">Bei ${x.offen} weiteren ${x.offen === 1 ? 'Tarif' : 'Tarifen'} ist diese Regelung noch nicht erfasst.</p>` : ''}
<h2>Weiter vergleichen</h2>
<p><a href="../../../${x.sparte}/">Alle ${x.sp.tarife.length} Tarife der Sparte ${esc(x.sp.name)}</a> · <a href="../../../${x.sparte}/vergleich/">Tarife nebeneinander vergleichen</a></p>
${andere.length ? `<ul>${andere.map(y => `<li><a href="../../${y.sparte}/${y.slug}/">${esc(y.frage)}</a></li>`).join('\n')}</ul>` : ''}
<p class="meta vfoot">${esc(daten.hinweis)} Es sind nicht alle Tarife am Markt erfasst. Quelle je Tarif auf der Tarifseite, Daten offen als <a href="../../../datenbank/">JSON und per MCP-Server</a>.</p>
</main>
${fuss(4)}</body></html>
`);
}

// ---------- Übersicht mit Suche ----------
{
  const gruppen = daten.sparten.map(s => ({ s, L: K.filter(x => x.sparte === s.id) })).filter(g => g.L.length);
  const liste = { '@context': 'https://schema.org', '@type': 'ItemList', name: 'Klausel-Finder', numberOfItems: K.length, itemListElement: K.map((x, i) => ({ '@type': 'ListItem', position: i + 1, name: x.frage, url: `${SITE}/${x.pfad}` })) };
  schreib('avb/klauseln/index.html', kopf('Klausel-Finder: Welche Versicherung zahlt was? – Versicherungs News Kompakt', `${K.length} konkrete Leistungsfragen aus ${gruppen.length} Sparten, beantwortet aus den Versicherungsbedingungen: welcher Tarif zahlt, bis zu welcher Höhe und wo es steht.`, 2, `<link rel="canonical" href="${SITE}/avb/klauseln/">\n${ld(liste)}`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Klausel-Finder</p>
<p class="kicker">AVB-Check · Klausel-Finder</p>
<h1>Welche Versicherung zahlt was?</h1>
<p class="lead">${K.length} konkrete Fragen, beantwortet aus den Versicherungsbedingungen von ${daten.kennzahlen.tarife} Tarifen. Jede Antwort nennt die Tarife, die Höhe und die Fundstelle im Bedingungswerk.</p>
<div class="vsuche"><input id="kf" type="search" placeholder="Zum Beispiel Fahrrad, Demenz oder Marder" aria-label="Fragen durchsuchen"></div>
<p class="meta" id="kf-leer" hidden>Keine Frage passt. Alle Kriterien stehen auf den <a href="../">Seiten der Sparten</a>.</p>
</section>
${gruppen.map(g => `<section class="kf-g" id="${g.s.id}"><h2>${esc(g.s.name)}</h2>
<div class="vsp-grid">${g.L.map(x => `<a class="scard vsp" href="${x.sparte}/${x.slug}/"><h3>${esc(x.frage)}</h3><p class="meta">${esc(x.zahl)}</p></a>`).join('\n')}</div></section>`).join('\n')}
<p class="meta vfoot">${esc(daten.hinweis)} Datenstand ${STAND}.</p>
</main>
${fuss(2)}<script>
(()=>{const q=document.getElementById('kf'),G=[...document.querySelectorAll('.kf-g')],L=document.getElementById('kf-leer');
q.addEventListener('input',()=>{const w=q.value.toLowerCase().split(/\\s+/).filter(Boolean);let n=0;for(const g of G){const s=g.querySelector('h2').textContent.toLowerCase();let m=0;for(const a of g.querySelectorAll('a.vsp')){const t=s+' '+a.textContent.toLowerCase(),ok=w.every(x=>t.includes(x));a.hidden=!ok;a.style.display=ok?'':'none';if(ok)m++;}g.hidden=!m;n+=m;}L.hidden=n>0;});})();
</script>
</body></html>
`);
}

// ---------- Score-Siegel ----------
const kuerze = (s, n) => s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s;
const FARBE = { Top: '#5fd39b', Stark: '#8fd3a8', Gut: '#c9b8ff', Solide: '#e2c26b', Basis: '#c4bfd2' };
const siegelSvg = (s, t) => {
  const b = t.bewertung, u = 2 * Math.PI * 30, titel = `${t.anbieter} ${t.tarif}: VNK-Bedingungsscore ${b.score} von 100, Klasse ${b.klasse}`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="320" height="104" viewBox="0 0 320 104" role="img" aria-label="${esc(titel)}" font-family="Inter,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"><title>${esc(titel)}</title><rect x=".5" y=".5" width="319" height="103" rx="14" fill="#0c0a16" stroke="#3a3157"/><circle cx="50" cy="52" r="30" fill="none" stroke="#2a2440" stroke-width="7"/><circle cx="50" cy="52" r="30" fill="none" stroke="#8f6bff" stroke-width="7" stroke-linecap="round" stroke-dasharray="${(u * b.score / 100).toFixed(1)} ${u.toFixed(1)}" transform="rotate(-90 50 52)"/><text x="50" y="60" text-anchor="middle" font-size="23" font-weight="800" fill="#fff">${b.score}</text><text x="96" y="26" font-size="11.5" font-weight="700" fill="#c9b8ff">VNK-Bedingungsscore: <tspan fill="${FARBE[b.klasse]}">${b.klasse}</tspan></text><text x="96" y="46" font-size="14" font-weight="700" fill="#fff">${esc(kuerze(`${t.anbieter} ${t.tarif}`, 27))}</text><text x="96" y="63" font-size="11" fill="#cfc9e0">${esc(kuerze(`${s.name}, Rang ${t.rang} von ${t.rang_von}`, 38))}</text><text x="96" y="78" font-size="11" fill="#cfc9e0">Nur Bedingungen, Stand ${STAND}</text><text x="96" y="93" font-size="10.5" fill="#a79fc0">versicherungs-news-kompakt.de/avb</text></svg>
`;
};
{
  const mit = daten.sparten.flatMap(s => s.tarife.filter(t => t.bewertung.klasse).map(t => ({ s, t })));
  for (const { s, t } of mit) schreib(`avb/siegel/${t.id}.svg`, siegelSvg(s, t));
  const L = daten.sparten.map(s => [s.name, s.tarife.filter(t => t.bewertung.klasse).map(t => [t.id, `${t.anbieter} ${t.tarif}`, t.bewertung.score]).sort((a, b) => a[1].localeCompare(b[1], 'de'))]).filter(x => x[1].length);
  schreib('avb/siegel/index.html', kopf('Score-Siegel zum Einbetten – AVB-Check – Versicherungs News Kompakt', `Kostenloses Siegel mit dem VNK-Bedingungsscore für ${mit.length} Tarife: Tarif auswählen, Code kopieren, auf der eigenen Website einfügen.`, 2, `<link rel="canonical" href="${SITE}/avb/siegel/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Score-Siegel</p>
<p class="kicker">AVB-Check · Zum Einbetten</p>
<h1>Score-Siegel für Ihre Website</h1>
<p class="lead">Für Vermittler, Blogs und Redaktionen: Zeigen Sie den VNK-Bedingungsscore eines Tarifs direkt auf Ihrer Seite. Kostenlos, ohne Anmeldung und ohne Cookies. Ändert sich die Bewertung, aktualisiert sich das Siegel von selbst.</p>
</section>
<div class="scard" id="sg">
<p><label for="sg-s"><b>1. Sparte</b></label><br><select id="sg-s"></select></p>
<p><label for="sg-t"><b>2. Tarif</b></label><br><select id="sg-t"></select></p>
<p id="sg-v"></p>
<p><b>3. Code kopieren</b></p>
<pre class="code"><code id="sg-c"></code></pre>
<p><button type="button" class="btn primary" id="sg-k">Code kopieren</button> <span class="meta" id="sg-ok" role="status"></span></p>
</div>
<noscript><p>Die Auswahl braucht JavaScript. Die Siegel liegen unter ${SITE}/avb/siegel/ mit der Kennung des Tarifs, zum Beispiel <a href="${mit[0].t.id}.svg">${mit[0].t.id}.svg</a>.</p></noscript>
<h2 id="regeln">Spielregeln</h2>
<ul>
<li>Das Siegel bewertet nur die Versicherungsbedingungen, nicht Preis, Service oder Finanzstärke. Es ist kein Testsieger-Siegel und keine Empfehlung.</li>
<li>Bitte unverändert und mit Link auf die Tarifseite verwenden. Dort stehen Kriterien, Fundstellen und Stand, also alles, was Leser zum Nachprüfen brauchen.</li>
<li>Wer mit dem Siegel wirbt, etwa als Versicherer oder Vermittler, ist für die Zulässigkeit seiner Werbung selbst verantwortlich.</li>
<li>Bezahlte Partnerschaften bestehen nicht, und Bewertungen sind nicht käuflich.</li>
</ul>
<p class="meta vfoot">${esc(daten.hinweis)} <a href="../#methode">So bewerten wir</a></p>
</main>
${fuss(2)}<script>
(()=>{const L=${JSON.stringify(L).replace(/</g, '\\u003c')},B='${SITE}/avb/',$=i=>document.getElementById(i),S=$('sg-s'),T=$('sg-t'),O=(v,t)=>{const o=document.createElement('option');o.value=v;o.textContent=t;return o;},E=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
L.forEach((x,i)=>S.appendChild(O(i,x[0])));
const zeig=()=>{const t=L[S.value][1].find(t=>t[0]===T.value);$('sg-v').innerHTML='<img src="'+t[0]+'.svg" width="320" height="104" alt="">';$('sg-c').textContent='<a href="'+B+'tarif/'+t[0]+'/"><img src="'+B+'siegel/'+t[0]+'.svg" width="320" height="104" alt="VNK-Bedingungsscore '+E(t[1])+': '+t[2]+' von 100" loading="lazy"></a>';$('sg-ok').textContent='';};
const fuell=()=>{T.textContent='';L[S.value][1].forEach(t=>T.appendChild(O(t[0],t[1]+' ('+t[2]+')')));};
const w=new URLSearchParams(location.search).get('t'),i=w?L.findIndex(x=>x[1].some(t=>t[0]===w)):-1;if(i>=0)S.value=i;fuell();if(i>=0)T.value=w;zeig();
S.addEventListener('change',()=>{fuell();zeig();});T.addEventListener('change',zeig);
$('sg-k').addEventListener('click',()=>{const c=$('sg-c');const ok=()=>{$('sg-ok').textContent='Kopiert.';};const nein=()=>{const r=document.createRange();r.selectNodeContents(c);const s=getSelection();s.removeAllRanges();s.addRange(r);$('sg-ok').textContent='Bitte mit Strg+C kopieren.';};if(navigator.clipboard)navigator.clipboard.writeText(c.textContent).then(ok,nein);else nein();});})();
</script>
</body></html>
`);
  console.log(`Klausel-Finder: ${K.length} Fragen, Score-Siegel: ${mit.length}.`);
}
