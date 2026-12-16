// AVB-Check: rechnet den VNK-Bedingungsscore je Tarif und baut die Rubrikseiten.
// Eingabe:  daten/avb/kriterien-<sparte>.json (Katalog), daten/avb/tarife-<sparte>.json (Erfassung)
// Ausgabe:  daten/avb.json (für Website-Suche und MCP-Server), avb/ (Seiten)
// Aufruf:   node tools/build-avb.mjs
import { readFileSync, writeFileSync, mkdirSync, readdirSync, rmSync, existsSync } from 'node:fs';
import { kopf, fuss, esc, de, SITE, SORT_JS } from './seite.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const schreib = (p, s) => { mkdirSync(ROOT + p.replace(/[^/]+$/, ''), { recursive: true }); writeFileSync(ROOT + p, s); };

const GES = Object.fromEntries(lies('daten/gesellschaften.json').gesellschaften.map(g => [g.id, g]));
const REIHE = ['phv', 'hausrat', 'wohngebaeude', 'unfall', 'rechtsschutz', 'tierhalter', 'kfz', 'sterbegeld', 'risikoleben', 'bu', 'zahn', 'stationaer', 'kranken']; // Anzeigereihenfolge
const SPARTEN = readdirSync(ROOT + 'daten/avb').filter(f => /^kriterien-.+\.json$/.test(f)).map(f => f.slice(10, -5))
  .sort((a, b) => (REIHE.indexOf(a) + 1 || 99) - (REIHE.indexOf(b) + 1 || 99) || a.localeCompare(b));
const ABDECKUNG_MIN = 0.9; // ab diesem Anteil erfasster Gewichte gibt es eine Klasse
const STUFE = { basis: 'Basis-Tarif', komfort: 'Mittlerer Tarif', premium: 'Top-Tarif des Anbieters' };

// ---------- Bewertung ----------
function punkte(k, e) {
  if (!e) return null;
  if (e.entfaellt) return 0;
  const w = e.wert;
  if (w == null) return null;
  if (k.typ === 'janein') return w === true ? 100 : 0;
  if (k.typ === 'stufen') { const s = k.stufen.find(s => s.wert === w); if (!s) throw new Error(`${k.id}: unbekannte Stufe ${w}`); return s.punkte; }
  if (k.typ === 'zahl') {
    if (typeof w !== 'number') throw new Error(`${k.id}: Zahl erwartet, ${w}`);
    const s = k.weniger_besser ? k.schwellen.find(s => w <= s.bis) : k.schwellen.find(s => w >= s.ab);
    return s ? s.punkte : 0;
  }
  throw new Error(`${k.id}: unbekannter Typ ${k.typ}`);
}
const mindestOk = (k, e) => {
  if (!k.mindest || !e || e.wert == null) return null;
  if (e.entfaellt) return false;
  return 'ab' in k.mindest ? e.wert >= k.mindest.ab : 'bis' in k.mindest ? e.wert <= k.mindest.bis : e.wert === k.mindest.wert;
};
const klasseVon = (kat, score) => kat.klassen.find(c => score >= c.ab).name;

function bewerte(kat, t) {
  const gruppen = {}; let anteilSum = 0, total = 0, abdeckung = 0;
  const details = {};
  for (const g of kat.gruppen) {
    const ks = kat.kriterien.filter(k => k.gruppe === g.id);
    // Kriterien mit "annahme": true (Annahmegrenzen wie Höchstsumme/Eintrittsalter stehen meist nicht in den AVB)
    // zählen in den Score, wenn erfasst, senken aber die Abdeckung nicht, wenn sie fehlen.
    const G = ks.reduce((s, k) => s + (k.annahme && punkte(k, t.kriterien[k.id]) == null ? 0 : k.gewicht), 0) || 1;
    let gs = 0, ge = 0;
    for (const k of ks) {
      const p = punkte(k, t.kriterien[k.id]);
      details[k.id] = p;
      if (p == null) continue;
      gs += k.gewicht * p; ge += k.gewicht;
    }
    abdeckung += g.anteil * ge / G;
    if (ge) { gruppen[g.id] = Math.round(gs / ge); total += g.anteil * gs / ge; anteilSum += g.anteil; }
    else gruppen[g.id] = null;
  }
  const score = anteilSum ? Math.round(total / anteilSum) : null;
  abdeckung = abdeckung / kat.gruppen.reduce((s, g) => s + g.anteil, 0);
  const verfehlt = kat.kriterien.filter(k => mindestOk(k, t.kriterien[k.id]) === false).map(k => k.mindest.text);
  let klasse = null;
  if (score != null && abdeckung >= ABDECKUNG_MIN) {
    klasse = klasseVon(kat, score);
    if (verfehlt.length && score >= 65) klasse = 'Solide';
  }
  const pruefen = Object.values(t.kriterien).filter(e => e.pruefen).length;
  const offen = kat.kriterien.filter(k => details[k.id] == null).map(k => k.id);
  return { score, klasse, vorlaeufig: klasse == null, abdeckung: Math.round(abdeckung * 100), gruppen, punkte: details, mindest_verfehlt: verfehlt, offen, zweitpruefung_offen: pruefen };
}

// ---------- Anzeige ----------
const wertText = (k, e) => {
  if (!e) return '–';
  if (e.entfaellt) return 'entfällt';
  const w = e.wert;
  if (w == null) return 'noch offen';
  if (k.typ === 'janein') return w ? 'ja' : 'nein';
  if (k.typ === 'stufen') return k.stufen.find(s => s.wert === w)?.text || w;
  if (k.einheit === 'Jahre') return w >= 99 ? 'unbegrenzt' : `${de(w, 1)} ${w === 1 ? 'Jahr' : 'Jahre'}`;
  if (k.einheit === '€') return w >= 1e6 ? `${de(w / 1e6, 1)} Mio. €` : `${de(w, 0)} €`;
  return `${de(w, 1)} ${k.einheit}`;
};
const KL_CSS = { Top: 'k5', Stark: 'k4', Gut: 'k3', Solide: 'k2', Basis: 'k1' };
const badge = b => b.klasse ? `<span class="avb-kl ${KL_CSS[b.klasse]}">${esc(b.klasse)}</span>` : `<span class="avb-kl k0" title="Noch nicht alle Kriterien erfasst">vorläufig</span>`;
const bar = (p, label) => `<span class="avb-bar" role="img" aria-label="${esc(label)}: ${p ?? 'offen'} von 100"><i style="width:${p ?? 0}%"></i></span>`;
const HINWEIS = 'Der VNK-Bedingungsscore bewertet nur die Versicherungsbedingungen, nicht Preis, Service oder Finanzstärke. Er ersetzt keine individuelle Beratung. Maßgeblich sind allein die Originalbedingungen des Versicherers.';
const BETA = 'Beta: Die Rubrik startet mit den ersten Tarifen. Tarife mit Klasse stehen vor den vorläufig bewerteten; deren Score zählt nur die schon erfassten Kriterien und kann sich noch ändern. Werte mit dem Zeichen ⚑ warten noch auf die Zweitprüfung, „noch offen“ heißt: im Bedingungswerk noch nicht gefunden.';

const tarifSeite = (sp, kat, t) => {
  const b = t.bewertung, g = GES[t.gesellschaft];
  const titel = `${t.anbieter} ${t.produkt} ${t.tarif}`;
  const besch = `${titel}: VNK-Bedingungsscore ${b.score ?? 'offen'}${b.klasse ? ` (${b.klasse})` : ' (vorläufig)'}. Alle ${kat.kriterien.length} Kriterien mit Fundstelle in den AVB.`;
  const gruppenHtml = kat.gruppen.map(gr => {
    const zeilen = kat.kriterien.filter(k => k.gruppe === gr.id).map(k => {
      const e = t.kriterien[k.id], p = b.punkte[k.id];
      return `<tr><th scope="row">${esc(k.frage)}${k.mindest ? ' <span class="vmute" title="Mindeststandard">(Mindeststandard)</span>' : ''}</th><td data-l="Regelung"><b>${esc(wertText(k, e))}</b>${e?.pruefen ? ' <span title="Zweitprüfung offen">⚑</span>' : ''}${e?.hinweis ? `<br><span class="vmute">${esc(e.hinweis)}</span>` : ''}</td><td class="num" data-l="Punkte">${p ?? '–'}</td><td data-l="Fundstelle" class="vmute">${esc(e?.fundstelle || (k.gruppe === 'transparenz' ? 'eigene Einschätzung' : '–'))}</td></tr>`;
    }).join('\n');
    return `<h3 class="avb-gh">${esc(gr.name)} <span class="vmute">· Anteil ${gr.anteil} % · ${b.gruppen[gr.id] ?? 'offen'} Punkte</span></h3>
<div class="vtab-wrap"><table class="vtab avb-krit"><thead><tr><th scope="col">Kriterium</th><th scope="col">Regelung</th><th scope="col" class="num">Punkte</th><th scope="col">Fundstelle</th></tr></thead><tbody>
${zeilen}
</tbody></table></div>`;
  }).join('\n');
  const kennz = g ? [g.solvenz?.quote != null ? `Solvenzquote ${de(g.solvenz.quote, 0)} % (${g.solvenz.jahr ?? ''})` : null,
    g.beschwerden?.quote != null ? `Beschwerden je 100.000 Verträge: ${de(g.beschwerden.quote, 2)}` : null].filter(Boolean) : [];
  return kopf(`${titel} – AVB-Check – Versicherungs News Kompakt`, besch, 3, `<link rel="canonical" href="${SITE}/avb/tarif/${t.id}/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../../">Start</a> › <a href="../../">AVB-Check</a> › <a href="../../${sp}/">${esc(kat.name)}</a> › ${esc(t.tarif)}</p>
<p class="kicker">AVB-Check · ${esc(kat.name)} · ${esc(STUFE[t.stufe] || '')}</p>
<h1>${esc(titel)}</h1>
<ul class="stats vstats">
<li><b>${b.score ?? '–'}</b><span>VNK-Bedingungsscore von 100</span></li>
<li><b>${badge(b)}</b><span>Klasse${b.vorlaeufig ? ' (erst ab 90 % erfasster Kriterien)' : ''}</span></li>
<li><b>${t.rang ?? '–'}</b><span>Rang unter ${t.rang_von} Tarifen</span></li>
<li><b>${b.abdeckung} %</b><span>der Kriterien erfasst</span></li>
</ul>
</section>
<div class="scard vkurz"><h2>Auf einen Blick</h2>
${kat.gruppen.map(gr => `<p class="avb-zeile"><span>${esc(gr.name)}</span>${bar(b.gruppen[gr.id], gr.name)}<b>${b.gruppen[gr.id] ?? 'offen'}</b></p>`).join('\n')}
${b.mindest_verfehlt.length ? `<p><b>Mindeststandard verfehlt:</b> ${esc(b.mindest_verfehlt.join(', '))}. Die Klasse ist deshalb höchstens „Solide“.</p>` : ''}
<p class="meta">Versicherer: ${g ? `<a href="../../../versicherer/gesellschaft/${g.id}/">${esc(g.name)}</a>` : esc(t.anbieter)}${kennz.length ? ` · ${esc(kennz.join(' · '))} (nicht Teil des Scores)` : ''}</p>
${t.hinweis ? `<p class="meta">${esc(t.hinweis)}</p>` : ''}
</div>
<h2>Alle Kriterien</h2>
<p class="meta">${esc(BETA)}</p>
${gruppenHtml}
<p class="meta vfoot">Quelle: <a href="${esc(t.quelle.url)}" rel="nofollow">${esc(t.quelle.dokument)}</a>, Bedingungsstand ${esc(t.quelle.stand)}, abgerufen ${esc(t.quelle.abgerufen)}. Fundstellen beziehen sich auf dieses Dokument. ${esc(HINWEIS)} <a href="../../#methode">Methode</a></p>
</main>
${fuss(3)}</body></html>
`;
};

const spartenSeite = (sp, kat, tarife) => {
  const zeilen = tarife.map(t => {
    const b = t.bewertung;
    return `<tr data-id="${t.id}" data-r="${t.rang}" data-s="${b.score ?? -1}" data-a="${b.abdeckung}" data-w="0"><td class="avb-cb" data-l="Vergleich"><input type="checkbox" data-korb value="${t.id}" aria-label="${esc(t.anbieter)} ${esc(t.tarif)} zum Vergleich hinzufügen"></td><td class="num" data-l="Rang">${t.rang}</td><th scope="row"><a href="../tarif/${t.id}/">${esc(t.anbieter)} ${esc(t.tarif)}</a><span>${esc(t.produkt)}</span></th><td class="num wahl" data-l="Ihre Auswahl" hidden></td><td class="num" data-l="Score"><b>${b.score ?? '–'}</b></td><td data-l="Klasse">${badge(b)}</td>${kat.gruppen.map(g => `<td class="num vmute" data-l="${esc(g.name)}">${b.gruppen[g.id] ?? '–'}</td>`).join('')}<td class="num vmute" data-l="erfasst">${b.abdeckung} %</td></tr>`;
  }).join('\n');
  const krit = kat.kriterien.map(k => `<tr><th scope="row">${esc(k.frage)}</th><td data-l="Gruppe">${esc(kat.gruppen.find(g => g.id === k.gruppe).name)}</td><td class="num" data-l="Gewicht">${k.gewicht}</td><td data-l="Mindeststandard">${k.mindest ? esc(k.mindest.text) : '–'}</td></tr>`).join('\n');
  return kopf(`${kat.name}: Bedingungen im Vergleich – AVB-Check – Versicherungs News Kompakt`, `${kat.name}-Tarife nach ihren Versicherungsbedingungen bewertet: ${tarife.length} Tarife, ${kat.kriterien.length} Kriterien, jede Regelung mit Fundstelle.`, 2, `<link rel="canonical" href="${SITE}/avb/${sp}/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › ${esc(kat.name)}</p>
<p class="kicker">AVB-Check · Beta</p>
<h1>${esc(kat.name)}: Bedingungen im Vergleich</h1>
<p class="lead">${esc(kat.beschreibung)}</p>
<ul class="stats vstats"><li><b>${tarife.length}</b><span>Tarife bewertet</span></li><li><b>${kat.kriterien.length}</b><span>Kriterien je Tarif</span></li><li><b>${new Set(tarife.map(t => t.anbieter)).size}</b><span>Anbieter</span></li></ul>
</section>
<p class="meta">${esc(BETA)}</p>
<div data-avb="${sp}" data-base="../../">
<details class="scard avb-filter" id="avb-filter"><summary><b>Was ist mir wichtig?</b> Rangliste nach Ihren Punkten sortieren</summary>
<p class="meta avb-finfo"></p><div class="avb-fl"><p class="meta">Kriterien werden geladen …</p></div><p><button type="button" class="btn-ghost">Auswahl zurücksetzen</button></p></details>
<p class="meta">Tipp: Haken Sie bis zu vier Tarife an und vergleichen Sie sie Punkt für Punkt nebeneinander.</p>
<div class="vtab-wrap"><table class="vtab gtab rl"><thead><tr><th scope="col" class="avb-cb"><span class="sr">Vergleich</span>✓</th><th scope="col" class="num"><button type="button" data-s="r">Rang</button></th><th scope="col">Tarif</th><th scope="col" class="num" id="th-wahl" hidden><button type="button" data-s="w">Ihre Auswahl</button></th><th scope="col" class="num"><button type="button" data-s="s">Score</button></th><th scope="col">Klasse</th>${kat.gruppen.map(g => `<th scope="col" class="num" title="${esc(g.name)}">${esc(g.kurz || g.name)}</th>`).join('')}<th scope="col" class="num"><button type="button" data-s="a" aria-label="Anteil erfasster Kriterien">erfasst</button></th></tr></thead>
<tbody id="tb">
${zeilen}
</tbody></table></div>
<div class="avb-korb" id="avb-korb" hidden><span><b>0</b> von 4 Tarifen im Vergleich</span><a class="btn" href="vergleich/">Jetzt vergleichen</a><button type="button" class="btn-ghost">Leeren</button></div>
</div>
<h2 id="kriterien">Die ${kat.kriterien.length} Kriterien</h2>
<p class="meta">Katalog ${esc(kat.version)}. ${kat.regeln.map(esc).join(' ')}</p>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Kriterium</th><th scope="col">Gruppe</th><th scope="col" class="num">Gewicht</th><th scope="col">Mindeststandard</th></tr></thead><tbody>
${krit}
</tbody></table></div>
<p class="meta vfoot">${esc(HINWEIS)} Daten als <a href="../../daten/avb.json">JSON</a> und über den MCP-Server (Werkzeuge vnk_avb_*).</p>
</main>
${fuss(2)}<script>
(()=>{const tb=document.getElementById('tb'),rows=[...tb.rows],tab=tb.closest('table');let key='r',dir=1;
function run(){rows.sort((x,y)=>(x.dataset[key]-y.dataset[key])*dir).forEach(r=>tb.appendChild(r));tab.querySelectorAll('thead button').forEach(b=>b.closest('th').setAttribute('aria-sort',b.dataset.s===key?(dir<0?'descending':'ascending'):'none'));}
tab.querySelectorAll('thead button').forEach(b=>b.addEventListener('click',()=>{if(key===b.dataset.s)dir=-dir;else{key=b.dataset.s;dir=key==='r'?1:-1;}run();}));
tb.addEventListener('avbsort',e=>{key=e.detail;dir=key==='r'?1:-1;run();});run();})();
</script>
<script src="../avb.js" defer></script>
${SORT_JS}
</body></html>
`;
};

const vergleichSeite = (sp, kat) => kopf(`${kat.name}: Tarife vergleichen – AVB-Check – Versicherungs News Kompakt`, `Bis zu vier ${kat.name}-Tarife Punkt für Punkt nach ihren Versicherungsbedingungen vergleichen, mit Fundstellen.`, 3, `<link rel="canonical" href="${SITE}/avb/${sp}/vergleich/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../../">Start</a> › <a href="../../">AVB-Check</a> › <a href="../">${esc(kat.name)}</a> › Vergleich</p>
<p class="kicker">AVB-Check · Beta</p>
<h1>${esc(kat.name)}: Tarife vergleichen</h1>
<p class="lead">Wählen Sie bis zu vier Tarife. Grün heißt: Regelung nahe der besten im Markt, rot: deutlich schwächer oder nicht versichert.</p>
</section>
<div data-avb="${sp}" data-base="../../../">
<div class="scard avb-wahl" id="avb-wahl"></div>
<p><label><input type="checkbox" id="avb-diff"> Nur Unterschiede zeigen</label></p>
<div id="avb-vergleich"><p class="meta">Vergleich wird geladen …</p></div>
</div>
<noscript><p>Für den Vergleich wird JavaScript benötigt. Alle Werte stehen auch auf den einzelnen Tarifseiten.</p></noscript>
<p class="meta vfoot">${esc(HINWEIS)} <a href="../../#methode">Methode</a></p>
</main>
${fuss(3)}<script src="../../avb.js" defer></script>
</body></html>
`;

const startSeite = (daten) => {
  const kat0 = daten.sparten[0];
  return kopf('AVB-Check: Versicherungsbedingungen im Vergleich – Versicherungs News Kompakt', 'Der AVB-Check bewertet die Versicherungsbedingungen aller Tarife mit dem VNK-Bedingungsscore: feste Kriterien, jede Regelung mit Fundstelle, offene Methode.', 1, `<link rel="canonical" href="${SITE}/avb/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../">Start</a> › AVB-Check</p>
<p class="kicker">Neue Rubrik · Beta</p>
<h1>AVB-Check: Was steht wirklich in den Bedingungen?</h1>
<p class="lead">Wir lesen die Allgemeinen Versicherungsbedingungen (AVB) der Tarife und bewerten sie nach festen Kriterien. Ergebnis ist der VNK-Bedingungsscore von 0 bis 100 mit einer Klasse. Jede Regelung steht mit Fundstelle und Link zum Originaldokument.</p>
</section>
<div class="vsp-grid">
${daten.sparten.map(s => `<a class="scard" href="${s.id}/"><h2>${esc(s.name)}</h2><p>${s.tarife.length} Tarife · ${s.kriterien.length} Kriterien</p><p class="meta">Bester Score: ${s.tarife[0]?.bewertung.score ?? '–'} (${esc(s.tarife[0] ? `${s.tarife[0].anbieter} ${s.tarife[0].tarif}` : '–')})</p></a>`).join('\n')}
<a class="scard" href="anbieter/"><h2>Anbieter-Score</h2><p>Welcher Versicherer hat über alle Sparten die stärksten Bedingungen?</p><p class="meta">Platz 1: ${esc(daten.anbieter?.[0] ? `${daten.anbieter[0].name} (${daten.anbieter[0].score})` : '–')}</p></a>
<div class="scard"><h2>Als Nächstes</h2><p>Neu: Zahnzusatz (21 Tarife) und Krankenhauszusatz. Weitere Krankenhaus-Tarife; danach ambulante Zusatzversicherung und Krankenvollversicherung.</p></div>
</div>
<h2 id="methode">So bewerten wir</h2>
<p>Jede Sparte hat einen Katalog von rund 30 bis 40 Kriterien in fünf Gruppen. Jedes Kriterium bekommt 0 bis 100 Punkte, gemessen an der besten Regelung im Markt; Referenz für den Marktstandard sind die GDV-Musterbedingungen. Was die Bedingungen nicht eindeutig regeln, gilt als nicht versichert.</p>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Gruppe</th><th scope="col" class="num">Anteil am Score</th></tr></thead><tbody>
${kat0.gruppen.map(g => `<tr><th scope="row">${esc(g.name)}</th><td class="num" data-l="Anteil">${g.anteil} %</td></tr>`).join('\n')}
</tbody></table></div>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Klasse</th><th scope="col">Score</th></tr></thead><tbody>
${kat0.klassen.map((c, i, a) => `<tr><th scope="row"><span class="avb-kl ${KL_CSS[c.name]}">${esc(c.name)}</span></th><td data-l="Score">${i === 0 ? `ab ${c.ab}` : i === a.length - 1 ? `unter ${a[i - 1].ab}` : `${c.ab} bis ${a[i - 1].ab - 1}`}</td></tr>`).join('\n')}
</tbody></table></div>
<p>Erfüllt ein Tarif einen Mindeststandard seiner Sparte nicht (in der Privathaftpflicht etwa mindestens 10 Mio. € Deckungssumme und eine Forderungsausfalldeckung, in der Hausrat ein zumindest teilweiser Verzicht auf Kürzung bei grober Fahrlässigkeit), ist die Klasse höchstens „Solide“. Eine Klasse gibt es erst, wenn mindestens 90 % der gewichteten Kriterien erfasst sind; vorher heißt die Bewertung „vorläufig“. Annahmegrenzen wie Höchstsumme oder höchstes Eintrittsalter stehen meist nicht in den Bedingungen, sondern in den Annahmerichtlinien: Sie zählen in den Score, wenn sie bekannt sind, verhindern aber keine Klasse, wenn sie fehlen.</p>
<p>Wir veröffentlichen keine Bedingungstexte, nur unsere Auswertung, kurze Fundstellen und den Link zum Dokument des Versicherers. Preise, Service und Finanzstärke fließen nicht ein; Solvenz- und Beschwerdequote stehen getrennt daneben. Fehler gefunden? Bitte über das <a href="../impressum/">Impressum</a> melden, Korrekturen erscheinen mit Datum.</p>
<p class="meta vfoot">${esc(HINWEIS)} Alle Daten als <a href="../daten/avb.json">JSON</a>, Kriterien und Gewichte offen im <a href="https://github.com/phoeser/versicherungs-news-kompakt/tree/main/daten/avb">Repository</a>.</p>
</main>
${fuss(1)}</body></html>
`;
};

// ---------- Anbieter-Score (AVB-Stärke je Versicherer) ----------
const ALIAS = { 'die Bayerische': 'Die Bayerische', 'Gothaer': 'BarmeniaGothaer', 'Haftpflichtkasse': 'Die Haftpflichtkasse' };
const anbName = a => ALIAS[a] || a;
const slug = s => s.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss').replace(/\+/g, 'und').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const MIN_SPARTEN = 2; // Rangliste erst ab so vielen Sparten mit Klasse
function anbieterScores(daten) {
  const M = new Map();
  for (const s of daten.sparten) for (const t of s.tarife) {
    const n = anbName(t.anbieter);
    if (!M.has(n)) M.set(n, { name: n, sp: new Map() });
    const e = M.get(n).sp; if (!e.has(s.id)) e.set(s.id, { sparte: s.id, name: s.name, tarife: [] });
    e.get(s.id).tarife.push(t);
  }
  const kl = daten.sparten[0].klassen;
  const L = [...M.values()].map(a => {
    const sparten = [...a.sp.values()].map(x => {
      const fin = x.tarife.filter(t => !t.bewertung.vorlaeufig && t.bewertung.score != null);
      const basis = fin.length ? fin : x.tarife.filter(t => t.bewertung.score != null);
      const best = [...basis].sort((p, q) => q.bewertung.score - p.bewertung.score)[0];
      const low = [...basis].sort((p, q) => p.bewertung.score - q.bewertung.score)[0];
      return { sparte: x.sparte, name: x.name, tarife: x.tarife.length, vorlaeufig: !fin.length, spitze: best ? { id: best.id, tarif: best.tarif, score: best.bewertung.score, klasse: best.bewertung.klasse, rang: best.rang, von: best.rang_von, seite: best.seite } : null, einstieg: low ? { id: low.id, tarif: low.tarif, score: low.bewertung.score } : null };
    });
    const fin = sparten.filter(x => !x.vorlaeufig && x.spitze);
    const mw = arr => arr.length ? Math.round(arr.reduce((p, q) => p + q, 0) / arr.length) : null;
    const score = mw(fin.map(x => x.spitze.score));
    const einstieg = mw(fin.map(x => x.einstieg.score));
    const gewertet = fin.length >= MIN_SPARTEN;
    return { id: slug(a.name), name: a.name, score, klasse: score != null && gewertet ? kl.find(c => score >= c.ab).name : null, einstieg_score: einstieg, gewertet, sparten_gewertet: fin.length, sparten_gesamt: sparten.length, tarife: sparten.reduce((p, q) => p + q.tarife, 0), sparten };
  }).sort((a, b) => (b.gewertet - a.gewertet) || (b.score ?? -1) - (a.score ?? -1) || b.sparten_gewertet - a.sparten_gewertet || a.name.localeCompare(b.name));
  let r = 0; for (const a of L) a.rang = a.gewertet ? ++r : null;
  return L;
}
const ANB_METHODE = `Der Anbieter-Score fasst die Bedingungsstärke eines Versicherers über alle Sparten zusammen: je Sparte zählt der beste Tarif des Anbieters (sein Spitzentarif), daraus bilden wir den Mittelwert. In die Rangliste kommen Anbieter mit mindestens ${MIN_SPARTEN} Sparten, in denen ein Tarif eine Klasse hat; vorläufig bewertete Sparten zählen nicht. Der Einstiegswert ist der Mittelwert der jeweils günstigsten Tarifstufe und zeigt, wie gut schon die Grunddeckung ist.`;
const anbieterSeite = (daten) => {
  const sp = daten.sparten;
  const zelle = (a, s) => { const x = a.sparten.find(y => y.sparte === s.id); return x?.spitze ? `<a href="../tarif/${x.spitze.id}/" title="${esc(x.spitze.tarif)}${x.vorlaeufig ? ' (vorläufig)' : ''}">${x.vorlaeufig ? '(' + x.spitze.score + ')' : x.spitze.score}</a>` : '–'; };
  const zeile = a => `<tr id="${a.id}"><td class="num" data-l="Rang">${a.rang ?? '–'}</td><th scope="row">${esc(a.name)}<span>${a.tarife} Tarife in ${a.sparten_gesamt} Sparten</span></th><td class="num" data-l="Anbieter-Score"><b>${a.score ?? '–'}</b></td><td data-l="Klasse">${a.klasse ? `<span class="avb-kl ${KL_CSS[a.klasse]}">${esc(a.klasse)}</span>` : `<span class="avb-kl k0">${a.score == null ? 'vorläufig' : 'zu wenig Sparten'}</span>`}</td><td class="num vmute" data-l="Einstieg">${a.einstieg_score ?? '–'}</td>${sp.map(s => `<td class="num vmute" data-l="${esc(s.name)}">${zelle(a, s)}</td>`).join('')}</tr>`;
  const G = daten.anbieter.filter(a => a.gewertet), R = daten.anbieter.filter(a => !a.gewertet);
  const tab = (L) => `<div class="vtab-wrap"><table class="vtab gtab rl"><thead><tr><th scope="col" class="num">Rang</th><th scope="col">Anbieter</th><th scope="col" class="num">Score</th><th scope="col">Klasse</th><th scope="col" class="num" title="Mittelwert der günstigsten Tarifstufen">Einstieg</th>${sp.map(s => `<th scope="col" class="num" title="${esc(s.name)}: Score des besten Tarifs">${esc(s.name.split(/[ -]/)[0])}</th>`).join('')}</tr></thead><tbody>
${L.map(zeile).join('\n')}
</tbody></table></div>`;
  return kopf('Anbieter-Score: Wer hat die stärksten Versicherungsbedingungen? – AVB-Check', 'Rangliste der Versicherer nach der Stärke ihrer Versicherungsbedingungen über alle Sparten: Mittelwert der besten Tarife je Sparte, aus dem VNK-Bedingungsscore.', 2, `<link rel="canonical" href="${SITE}/avb/anbieter/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Anbieter-Score</p>
<p class="kicker">AVB-Check · Beta</p>
<h1>Anbieter-Score: Wer hat die stärksten Bedingungen?</h1>
<p class="lead">${esc(ANB_METHODE)}</p>
<ul class="stats vstats"><li><b>${G.length}</b><span>Anbieter in der Rangliste</span></li><li><b>${daten.anbieter.length}</b><span>Anbieter erfasst</span></li><li><b>${sp.length}</b><span>Sparten</span></li></ul>
</section>
${tab(G)}
<p class="meta">Zahlen je Sparte: Score des besten Tarifs, verlinkt auf seine Bewertung; in Klammern = vorläufig, zählt nicht mit.</p>
<h2>Noch nicht in der Rangliste</h2>
<p class="meta">Diese Anbieter haben erst in weniger als ${MIN_SPARTEN} Sparten einen Tarif mit Klasse. Ihr Wert ist nur ein Zwischenstand.</p>
${tab(R)}
<p class="meta vfoot">${esc(HINWEIS)} Daten als <a href="../../daten/avb.json">JSON</a> (Feld „anbieter“).</p>
</main>
${fuss(2)}</body></html>
`;
};

// ---------- Lauf ----------
const daten = { titel: 'AVB-Check – VNK-Bedingungsscore', stand: null, hinweis: HINWEIS, methode: `${SITE}/avb/#methode`, sparten: [] };
if (existsSync(ROOT + 'avb')) rmSync(ROOT + 'avb', { recursive: true });
for (const sp of SPARTEN) {
  const kat = lies(`daten/avb/kriterien-${sp}.json`);
  const T = lies(`daten/avb/tarife-${sp}.json`);
  const ids = new Set(kat.kriterien.map(k => k.id));
  const tarife = T.tarife.map(t => {
    for (const id of ids) if (!(id in t.kriterien)) throw new Error(`${t.id}: Kriterium ${id} fehlt`);
    for (const [id, e] of Object.entries(t.kriterien)) {
      if (!ids.has(id)) throw new Error(`${t.id}: unbekanntes Kriterium ${id}`);
      if (e.wert != null && !e.entfaellt && !e.fundstelle && !e.hinweis && kat.kriterien.find(k => k.id === id).gruppe !== 'transparenz') throw new Error(`${t.id}/${id}: Wert ohne Fundstelle oder Hinweis`);
    }
    if (!GES[t.gesellschaft]) throw new Error(`${t.id}: Gesellschaft ${t.gesellschaft} unbekannt`);
    return { ...t, bewertung: bewerte(kat, t) };
  }).sort((a, b) => (a.bewertung.vorlaeufig - b.bewertung.vorlaeufig) || (b.bewertung.score ?? -1) - (a.bewertung.score ?? -1)); // Tarife mit Klasse zuerst, vorläufige danach
  tarife.forEach((t, i) => { t.rang = i + 1; t.rang_von = tarife.length; t.seite = `${SITE}/avb/tarif/${t.id}/`; });
  daten.stand = [daten.stand, T.stand].filter(Boolean).sort().at(-1);
  daten.sparten.push({ id: sp, name: kat.name, katalog_version: kat.version, beschreibung: kat.beschreibung, gruppen: kat.gruppen, klassen: kat.klassen, regeln: kat.regeln, kriterien: kat.kriterien, seite: `${SITE}/avb/${sp}/`, tarife });
  schreib(`avb/${sp}/index.html`, spartenSeite(sp, kat, tarife));
  schreib(`avb/${sp}/vergleich/index.html`, vergleichSeite(sp, kat));
  for (const t of tarife) schreib(`avb/tarif/${t.id}/index.html`, tarifSeite(sp, kat, t));
  console.log(`${kat.name}: ${tarife.length} Tarife`, tarife.map(t => `${t.id}=${t.bewertung.score}${t.bewertung.klasse ? '/' + t.bewertung.klasse : ''} (${t.bewertung.abdeckung}%)`).join(', '));
}
daten.anbieter = anbieterScores(daten);
daten.anbieter_methode = ANB_METHODE;
schreib('avb/anbieter/index.html', anbieterSeite(daten));
schreib('avb/index.html', startSeite(daten));
console.log('Anbieter-Score:', daten.anbieter.filter(a => a.gewertet).map(a => `${a.rang}. ${a.name} ${a.score}/${a.klasse} (${a.sparten_gewertet})`).join(', '));
schreib('avb/avb.js', readFileSync(ROOT + 'tools/avb-client.js', 'utf8'));
schreib('daten/avb.json', JSON.stringify(daten));
