// Jahresauswertung „Beste Bedingungen 2027“: eine Seite über alle Sparten, dazu je Platzierung eine Grafik zum Einbetten.
// Eingabe:  daten/avb/auswertung-<jahr>.json (eingefroren mit tools/auswertung-einfrieren.mjs), daten/avb.json
// Ausgabe:  avb/beste-bedingungen-<jahr>/index.html und <tarif-id>.svg
// Aufruf:   node tools/build-auswertung.mjs (läuft auch am Ende von build-avb.mjs)
import { readFileSync, writeFileSync, mkdirSync, readdirSync, existsSync } from 'node:fs';
import { kopf, fuss, esc, datum, SITE } from './seite.mjs';
import { klarFrage } from './klauseln.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const schreib = (p, s) => { mkdirSync(ROOT + p.replace(/[^/]+$/, ''), { recursive: true }); writeFileSync(ROOT + p, s); };
const daten = lies('daten/avb.json');
const HEUTE = Object.fromEntries(daten.sparten.flatMap(s => s.tarife.map(t => [t.id, t])));
const KL = { Top: 'k5', Stark: 'k4', Gut: 'k3', Solide: 'k2', Basis: 'k1' };
const name = t => `${t.anbieter} ${t.tarif}`;
const kuerze = (s, n) => s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s;
const WP = { phv: 'privathaftpflicht', hausrat: 'hausrat', wohngebaeude: 'wohngebaeude', unfall: 'unfall', rechtsschutz: 'rechtsschutz', kfz: 'kfz', sterbegeld: 'sterbegeld', risikoleben: 'risikoleben', bu: 'berufsunfaehigkeit', zahn: 'zahnzusatz', stationaer: 'krankenhauszusatz', ambulant: 'ambulante-zusatzversicherung', kranken: 'krankenvollversicherung', reise: 'auslandsreisekranken' };

const svg = (A, s, p) => {
  const titel = `Beste Bedingungen ${A.jahr}, ${s.name}: Platz ${p.platz} für ${name(p)}, ${p.score} von 100 Punkten`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="380" height="150" viewBox="0 0 380 150" role="img" aria-label="${esc(titel)}" font-family="Inter,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"><title>${esc(titel)}</title><rect x=".5" y=".5" width="379" height="149" rx="14" fill="#0c0a16" stroke="#8f6bff"/><rect x="1" y="1" width="86" height="148" rx="13.5" fill="#8f6bff"/><rect x="60" y="1" width="27" height="148" fill="#8f6bff"/><text x="44" y="50" text-anchor="middle" font-size="13" font-weight="700" fill="#0c0a16">Platz</text><text x="44" y="98" text-anchor="middle" font-size="52" font-weight="800" fill="#0c0a16">${p.platz}</text><text x="102" y="30" font-size="16.5" font-weight="800" fill="#fff">Beste Bedingungen ${A.jahr}</text><text x="102" y="50" font-size="12.5" font-weight="700" fill="#c9b8ff">${esc(kuerze(s.name, 38))}</text><text x="102" y="75" font-size="13" font-weight="700" fill="#fff">${esc(kuerze(name(p), 30))}</text><text x="102" y="94" font-size="11.5" fill="#cfc9e0">${p.score} von 100 Punkten, ${s.tarife} Tarife bewertet</text><text x="102" y="111" font-size="11.5" fill="#cfc9e0">Nur Bedingungen, Stand ${esc(new Date(A.stichtag + 'T12:00:00Z').toLocaleDateString('de-DE'))}</text><text x="102" y="134" font-size="10.5" fill="#a79fc0">versicherungs-news-kompakt.de/avb</text></svg>
`;
};

const seite = A => {
  const pfad = `avb/beste-bedingungen-${A.jahr}/`, url = `${SITE}/${pfad}`;
  const tarife = A.sparten.reduce((n, s) => n + s.tarife, 0);
  const alle = A.sparten.flatMap(s => s.plaetze.map(p => ({ s, p })));
  const zaehl = [...alle.reduce((M, { s, p }) => M.set(p.anbieter, (M.get(p.anbieter) || new Set()).add(s.name)), new Map())].map(([a, S]) => [a, S.size]).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], 'de'));
  const grenze = zaehl[Math.min(4, zaehl.length - 1)][1];
  const jetzt = p => { const t = HEUTE[p.id]; return t && t.bewertung.score !== p.score ? `<span>heute ${t.bewertung.score}</span>` : ''; };
  const link = p => HEUTE[p.id] ? `<a href="../tarif/${p.id}/">${esc(name(p))}</a>` : esc(name(p));
  const block = s => {
    const eins = s.plaetze.filter(p => p.platz === 1);
    return `<section class="bb-s" id="${s.id}"><h2>${esc(s.name)}</h2>
<p>${eins.length === 1 ? `<b>${esc(name(eins[0]))}</b> hat die besten Bedingungen: ${eins[0].score} von 100 Punkten.` : `<b>${eins.map(p => esc(name(p))).join('</b> und <b>')}</b> teilen sich Platz 1 mit ${eins[0].score} von 100 Punkten.`} Verglichen wurden ${s.tarife} vollständig bewertete Tarife von ${s.anbieter} Anbietern, der mittlere Tarif liegt bei ${s.median} Punkten.</p>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col" class="num">Platz</th><th scope="col">Tarif</th><th scope="col" class="num">Punkte</th><th scope="col">Klasse</th><th scope="col">Was ihn von den meisten abhebt</th></tr></thead><tbody>
${s.plaetze.map(p => `<tr><td class="num" data-l="Platz"><b>${p.platz}</b></td><th scope="row">${link(p)}<span>${esc(p.produkt)}</span></th><td class="num" data-l="Punkte"><b>${p.score}</b>${jetzt(p)}</td><td data-l="Klasse"><span class="avb-kl ${KL[p.klasse]}">${esc(p.klasse)}</span></td><td data-l="Hebt ihn ab" class="bb-v">${p.vorn.length ? `<ul>${p.vorn.map(v => `<li>${esc(klarFrage(v.frage))}${v.wert === 'ja' ? '' : `: ${esc(v.wert)}`} <span class="vmute">(volle Punkte nur bei ${v.anteil} % der Tarife)</span></li>`).join('')}</ul>` : 'Durchgehend gute Regelungen ohne einzelne Ausnahme-Klausel.'}</td></tr>`).join('\n')}
</tbody></table></div>
<p class="meta">${s.einstieg.length ? `Bester Einstiegstarif: ${s.einstieg.map(link).join(' und ')} mit ${s.einstieg[0].score} Punkten (unter ${s.einstieg_tarife} Basis-Tarifen). ` : ''}<a href="../${s.id}/">Ganze Rangliste ${esc(s.name)}</a>${WP[s.id] && existsSync(ROOT + `reports/${WP[s.id]}-${A.jahr}/index.html`) ? ` · <a href="../../reports/${WP[s.id]}-${A.jahr}/">Whitepaper als PDF</a>` : ''}</p></section>`;
  };
  const besch = `Welche Tarife haben ${A.jahr} die besten Versicherungsbedingungen? Plätze 1 bis 3 in ${A.sparten.length} Sparten aus ${tarife} bewerteten Tarifen, mit Begründung und offener Methode.`;
  const ld = { '@context': 'https://schema.org', '@type': 'Article', headline: `Beste Bedingungen ${A.jahr}`, description: besch, url, datePublished: A.stichtag, dateModified: A.korrekturen.at(-1)?.datum || A.stichtag, author: { '@type': 'Person', name: 'Paul Höser' }, publisher: { '@type': 'Organization', name: 'Versicherungs News Kompakt', url: SITE + '/' } };
  schreib(`${pfad}index.html`, kopf(`Beste Bedingungen ${A.jahr}: die stärksten Tarife je Sparte – Versicherungs News Kompakt`, besch, 2, `<link rel="canonical" href="${url}">\n<script type="application/ld+json">${JSON.stringify(ld)}</script>\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Beste Bedingungen ${A.jahr}</p><p class="kicker">Jahresauswertung · Stand ${datum(A.stichtag)}</p><h1>Beste Bedingungen ${A.jahr}</h1>
<p class="lead">Welche Tarife leisten laut Kleingedrucktem am meisten? Wir haben ${tarife} Tarife aus ${A.sparten.length} Sparten nach festen Kriterien bewertet. Hier stehen die ersten drei Plätze je Sparte und der Grund dafür.</p>
<ul class="stats vstats"><li><b>${A.sparten.length}</b><span>Sparten</span></li><li><b>${tarife}</b><span>Tarife vollständig bewertet</span></li><li><b>${zaehl.length}</b><span>Anbieter auf Platz 1 bis 3</span></li></ul></section>
<div class="scard"><p><b>Nur die Bedingungen zählen.</b> Preis, Service und Finanzstärke sind nicht Teil der Wertung. Ein erster Platz heißt: Unter den Tarifen, die wir erfasst haben, ist hier am meisten versichert. Es ist nicht der gesamte Markt und keine Kaufempfehlung.</p></div>
<h2>Direkt zur Sparte</h2>
<p class="bb-nav">${A.sparten.map(s => `<a class="chip" href="#${s.id}">${esc(s.name)}</a>`).join(' ')}</p>
<h2>Diese Anbieter stehen am häufigsten vorn</h2>
<p>${zaehl.filter(z => z[1] >= Math.max(2, grenze)).map(([a, n]) => `${esc(a)} (${n} Sparten)`).join(', ')}. Gezählt sind Sparten mit mindestens einem Tarif auf Platz 1 bis 3. Wer mehr Sparten anbietet, hat dafür auch mehr Chancen. Den Vergleich über alle Sparten zeigt der <a href="../anbieter/">Anbieter-Score</a>.</p>
${A.sparten.map(block).join('\n')}
<h2 id="methode">So ist die Auswertung entstanden</h2>
<ul>
<li>Jeder Tarif wird an rund 25 bis 40 Kriterien gemessen. Zu jeder Regelung stehen Wert und Fundstelle auf der Tarifseite. Gewichte und Klassen sind <a href="../#methode">offen beschrieben</a>.</li>
<li>Dabei sind Sparten mit mindestens ${A.min_tarife} vollständig bewerteten Tarifen. Vorläufig bewertete Tarife zählen nicht. Auf die Plätze 1 bis 3 kommt nur, wer mindestens ${A.min_score} Punkte hat.</li>
<li>Bei gleicher Punktzahl teilen sich Tarife einen Platz, der nächste Platz entfällt dann.</li>
<li>Die Auswertung ist zum ${datum(A.stichtag)} eingefroren. Ändert ein Versicherer danach seine Bedingungen, ändert sich der laufende Score auf der Tarifseite, nicht aber dieser Stand. Weicht der heutige Score ab, steht er klein daneben.</li>
<li>Einzelne Werte warten noch auf eine zweite Prüfung. Sie sind auf den Tarifseiten mit ⚑ markiert. Stellt sich ein Wert als falsch heraus, korrigieren wir die Auswertung und schreiben es hier dazu.</li>
<li>Niemand bezahlt für eine Platzierung, und niemand kann sie kaufen.</li>
</ul>
${A.korrekturen.length ? `<h3>Korrekturen</h3><ul>${A.korrekturen.map(k => `<li>${datum(k.datum)}: ${esc(k.text)}</li>`).join('')}</ul>` : ''}
<p>Noch nicht dabei, weil erst zu wenige Tarife vollständig bewertet sind: ${A.nicht_dabei.map(s => esc(s.name)).join(', ')}.</p>
<h2 id="grafik">Grafik für platzierte Tarife</h2>
<p>Versicherer, Vermittler und Redaktionen können die Platzierung kostenlos zeigen. Tarif wählen, Code kopieren, einfügen.</p>
<div class="scard" id="bg"><p><label for="bg-t"><b>Tarif</b></label><br><select id="bg-t">${A.sparten.map(s => `<optgroup label="${esc(s.name)}">${s.plaetze.map(p => `<option value="${p.id}" data-s="${s.id}">Platz ${p.platz}: ${esc(name(p))}</option>`).join('')}</optgroup>`).join('')}</select></p><p><img id="bg-v" src="${alle[0].p.id}.svg" width="380" height="150" alt="Vorschau der Grafik"></p><pre class="code"><code id="bg-c"></code></pre><p><button type="button" class="btn primary" id="bg-k">Code kopieren</button> <span class="meta" id="bg-ok" role="status"></span></p></div>
<ul><li>Bitte unverändert und mit dem Link auf diese Auswertung verwenden, damit Leser Stand und Methode nachsehen können.</li><li>Die Grafik ist kein Testsieger-Siegel und keine Empfehlung. Sie sagt nur etwas über die Bedingungen.</li><li>Wer damit wirbt, ist für die Zulässigkeit seiner Werbung selbst verantwortlich.</li></ul>
<p>Etwas stimmt nicht? <a href="../korrektur/">Fehler melden oder neue Bedingungen einreichen</a>. Zitieren mit: Versicherungs News Kompakt, Beste Bedingungen ${A.jahr}, Stand ${datum(A.stichtag)}.</p>
<p class="meta vfoot">${esc(daten.hinweis)}</p>
</main>
${fuss(2)}<script>
(()=>{const $=i=>document.getElementById(i),T=$('bg-t'),B='${url}',E=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
const zeig=()=>{const o=T.selectedOptions[0];$('bg-v').src=o.value+'.svg';$('bg-c').textContent='<a href="'+B+'#'+o.dataset.s+'"><img src="'+B+o.value+'.svg" width="380" height="150" alt="Beste Bedingungen ${A.jahr}, '+E(o.parentNode.label)+', '+E(o.textContent)+'" loading="lazy"></a>';$('bg-ok').textContent='';};
const w=new URLSearchParams(location.search).get('t');if(w&&[...T.options].some(o=>o.value===w))T.value=w;T.addEventListener('change',zeig);zeig();
$('bg-k').addEventListener('click',()=>{const f=()=>{const r=document.createRange();r.selectNodeContents($('bg-c'));const s=getSelection();s.removeAllRanges();s.addRange(r);$('bg-ok').textContent='Bitte mit Strg+C kopieren.';};navigator.clipboard?navigator.clipboard.writeText($('bg-c').textContent).then(()=>{$('bg-ok').textContent='Kopiert.';},f):f();});})();
</script>
</body></html>
`);
  for (const { s, p } of alle) schreib(`${pfad}${p.id}.svg`, svg(A, s, p));
  console.log(`Beste Bedingungen ${A.jahr}: ${A.sparten.length} Sparten, ${alle.length} Plätze.`);
};
for (const f of readdirSync(ROOT + 'daten/avb').filter(f => /^auswertung-\d{4}\.json$/.test(f))) seite(lies('daten/avb/' + f));
