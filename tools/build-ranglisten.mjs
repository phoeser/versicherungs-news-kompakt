// Ranglisten: je Kennzahl eine Seite unter versicherer/ranglisten/<slug>/ plus daten/ranglisten.json
// Nur Gesellschaften mit Wert, geschäftstätig unter Bundesaufsicht und über einer Mindestgröße, damit Kleinstanbieter das Bild nicht verzerren.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { esc, de, datum, SITE, kopf, fuss, SORT_JS } from './seite.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const db = JSON.parse(readFileSync(join(root, 'daten/gesellschaften.json'), 'utf8'));
const GR = Object.fromEntries(JSON.parse(readFileSync(join(root, 'daten/versicherer.json'), 'utf8')).versicherer.map(g => [g.id, g]));
const J = '2025', VJ = '2024';
const Q = db.quellen;

const proz = v => `${de(v, 1)} %`;
const plus = v => `${v > 0 ? '+' : ''}${de(v, 1)} %`;
const mio = v => v >= 1000 ? `${de(v / 1000, 2)} Mrd. €` : `${de(v, 1)} Mio. €`;
const je = v => de(v, 2);

// art: 'typ' (Gesamtgeschäft), 'zweig' (Sparte S/U), 'solvenz', 'beschwerden'
export const RANGLISTEN = [
  { slug: 'kfz-haftpflicht-combined-ratio', thema: 'Schaden/Unfall', titel: 'Kfz-Haftpflicht: Combined Ratio', zweig: 'kfz_haftpflicht', kz: 'combined_ratio_brutto', label: 'Combined Ratio brutto', f: proz, besser: 'tief', min: 50, text: 'Schäden plus Kosten in Prozent der Beiträge. Unter 100 % verdient der Versicherer in der Sparte Geld, darüber legt er drauf.' },
  { slug: 'kfz-kasko-combined-ratio', thema: 'Schaden/Unfall', titel: 'Kfz-Kasko: Combined Ratio', zweig: 'kfz_sonstige', kz: 'combined_ratio_brutto', label: 'Combined Ratio brutto', f: proz, besser: 'tief', min: 50, text: 'Voll- und Teilkasko (sonstige Kraftfahrtversicherung). Unter 100 % ist die Sparte profitabel.' },
  { slug: 'wohngebaeude-combined-ratio', thema: 'Schaden/Unfall', titel: 'Wohngebäude: Combined Ratio', zweig: 'wohngebaeude', kz: 'combined_ratio_brutto', label: 'Combined Ratio brutto', f: proz, besser: 'tief', min: 30, text: 'Die Sparte mit den größten Ausschlägen durch Unwetter. Unter 100 % ist sie profitabel.' },
  { slug: 'hausrat-combined-ratio', thema: 'Schaden/Unfall', titel: 'Hausrat: Combined Ratio', zweig: 'hausrat', kz: 'combined_ratio_brutto', label: 'Combined Ratio brutto', f: proz, besser: 'tief', min: 20, text: 'Schäden plus Kosten in Prozent der Beiträge in der Hausratversicherung.' },
  { slug: 'haftpflicht-combined-ratio', thema: 'Schaden/Unfall', titel: 'Allgemeine Haftpflicht: Combined Ratio', zweig: 'haftpflicht', kz: 'combined_ratio_brutto', label: 'Combined Ratio brutto', f: proz, besser: 'tief', min: 30, text: 'Privat-, Berufs- und Betriebshaftpflicht zusammen.' },
  { slug: 'unfall-combined-ratio', thema: 'Schaden/Unfall', titel: 'Unfallversicherung: Combined Ratio', zweig: 'unfall', kz: 'combined_ratio_brutto', label: 'Combined Ratio brutto', f: proz, besser: 'tief', min: 20, text: 'Allgemeine Unfallversicherung, traditionell eine sehr profitable Sparte.' },
  { slug: 'rechtsschutz-combined-ratio', thema: 'Schaden/Unfall', titel: 'Rechtsschutz: Combined Ratio', zweig: 'rechtsschutz', kz: 'combined_ratio_brutto', label: 'Combined Ratio brutto', f: proz, besser: 'tief', min: 20, text: 'Schäden plus Kosten in Prozent der Beiträge in der Rechtsschutzversicherung.' },
  { slug: 'schaden-unfall-combined-ratio', thema: 'Schaden/Unfall', titel: 'Schaden/Unfall gesamt: Combined Ratio', typ: 'schaden_unfall', kz: 'combined_ratio_brutto', label: 'Combined Ratio brutto', f: proz, besser: 'tief', min: 100, text: 'Das gesamte selbst abgeschlossene Geschäft eines Schaden- und Unfallversicherers.' },
  { slug: 'schaden-unfall-wachstum', thema: 'Schaden/Unfall', titel: 'Schaden/Unfall: Beitragswachstum', typ: 'schaden_unfall', kz: 'wachstum_verd_bbe', label: 'Wachstum zum Vorjahr', f: plus, besser: 'hoch', min: 100, text: 'Veränderung der verdienten Brutto-Beiträge zum Vorjahr. Hohe Werte können auch aus Bestandsübertragungen stammen.' },
  { slug: 'schaden-unfall-solvenzquote', thema: 'Schaden/Unfall', titel: 'Schaden/Unfall: Solvenzquote', typ: 'schaden_unfall', kz: 'solvenzquote', label: 'Solvenzquote (SFCR)', f: proz, besser: 'hoch', min: 50, text: 'Anrechnungsfähige Eigenmittel in Prozent der Solvenzkapitalanforderung nach Solvency II. Über 100 % erfüllt die Aufsichtsanforderung.' },
  { slug: 'leben-solvenzquote', thema: 'Leben', titel: 'Lebensversicherer: Solvenzquote', typ: 'leben', kz: 'solvenzquote', label: 'Solvenzquote (SFCR)', f: proz, besser: 'hoch', min: 50, text: 'Eigenmittel in Prozent der Solvenzkapitalanforderung, mit Volatilitätsanpassung und gegebenenfalls Übergangsmaßnahmen, wie veröffentlicht.' },
  { slug: 'leben-nettoverzinsung', thema: 'Leben', titel: 'Lebensversicherer: Nettoverzinsung', typ: 'leben', kz: 'nettoverzinsung', label: 'Nettoverzinsung', f: proz, besser: 'hoch', min: 50, text: 'Was die Kapitalanlagen im Jahr netto abgeworfen haben, einschließlich Gewinnen und Verlusten aus Verkäufen.' },
  { slug: 'leben-verwaltungskostenquote', thema: 'Leben', titel: 'Lebensversicherer: Verwaltungskostenquote', typ: 'leben', kz: 'verwaltungskostenquote', label: 'Verwaltungskostenquote', f: proz, besser: 'tief', min: 50, text: 'Verwaltungskosten in Prozent der Beiträge.' },
  { slug: 'leben-abschlusskostenquote', thema: 'Leben', titel: 'Lebensversicherer: Abschlusskostenquote', typ: 'leben', kz: 'abschlusskostenquote', label: 'Abschlusskostenquote', f: proz, besser: 'tief', min: 50, text: 'Abschlusskosten in Prozent der Beitragssumme des Neugeschäfts.' },
  { slug: 'leben-stornoquote', thema: 'Leben', titel: 'Lebensversicherer: Stornoquote', typ: 'leben', kz: 'stornoquote', label: 'Stornoquote', f: proz, besser: 'tief', min: 50, text: 'Anteil der vorzeitig beendeten Verträge am Bestand.' },
  { slug: 'leben-wachstum', thema: 'Leben', titel: 'Lebensversicherer: Beitragswachstum', typ: 'leben', kz: 'wachstum_verd_bbe', label: 'Wachstum zum Vorjahr', f: plus, besser: 'hoch', min: 50, text: 'Veränderung der verdienten Brutto-Beiträge zum Vorjahr.' },
  { slug: 'kranken-solvenzquote', thema: 'Kranken', titel: 'Private Krankenversicherer: Solvenzquote', typ: 'kranken', kz: 'solvenzquote', label: 'Solvenzquote (SFCR)', f: proz, besser: 'hoch', min: 30, text: 'Eigenmittel in Prozent der Solvenzkapitalanforderung nach Solvency II.' },
  { slug: 'kranken-verwaltungskostenquote', thema: 'Kranken', titel: 'Private Krankenversicherer: Verwaltungskostenquote', typ: 'kranken', kz: 'verwaltungskostenquote', label: 'Verwaltungskostenquote', f: proz, besser: 'tief', min: 30, text: 'Verwaltungskosten in Prozent der Beiträge.' },
  { slug: 'kranken-abschlusskostenquote', thema: 'Kranken', titel: 'Private Krankenversicherer: Abschlusskostenquote', typ: 'kranken', kz: 'abschlusskostenquote', label: 'Abschlusskostenquote', f: proz, besser: 'tief', min: 30, text: 'Abschlusskosten in Prozent der Beiträge.' },
  { slug: 'kranken-nettoverzinsung', thema: 'Kranken', titel: 'Private Krankenversicherer: Nettoverzinsung', typ: 'kranken', kz: 'nettoverzinsung', label: 'Nettoverzinsung', f: proz, besser: 'hoch', min: 30, text: 'Was die Kapitalanlagen im Jahr netto abgeworfen haben.' },
  { slug: 'kranken-wachstum', thema: 'Kranken', titel: 'Private Krankenversicherer: Beitragswachstum', typ: 'kranken', kz: 'wachstum_verd_bbe', label: 'Wachstum zum Vorjahr', f: plus, besser: 'hoch', min: 30, text: 'Veränderung der verdienten Brutto-Beiträge zum Vorjahr.' },
  ...[['Kfz', 'kfz'], ['Allgemeine Haftpflicht', 'haftpflicht'], ['Wohngebäude', 'wohngebaeude'], ['Hausrat', 'hausrat'], ['Unfall', 'unfall'], ['Rechtsschutz', 'rechtsschutz'], ['Leben', 'leben'], ['Kranken', 'kranken']].map(([sp, s]) => (
    { slug: `beschwerden-${s}`, thema: 'Beschwerden', titel: `Beschwerden bei der BaFin: ${sp}`, beschwerden: sp, kz: 'je_100000', label: 'Beschwerden je 100.000 Verträge', f: je, besser: 'tief', minBestand: 100000, text: `Bei der BaFin eingegangene Beschwerden in der Sparte ${sp} je 100.000 Verträge im Bestand. Nur Gesellschaften mit mindestens 100.000 Verträgen.` })),
];

const aktiv = g => g.geschaeftstaetig && g.aufsicht.startsWith('Bund');
const eintraege = r => {
  const L = [];
  for (const g of db.gesellschaften) {
    if (!aktiv(g)) continue;
    let w, groesse, vj = null;
    if (r.beschwerden) {
      const b = g.beschwerden?.[r.beschwerden]; if (!b?.[J] || b[J].bestand < r.minBestand || b[J].je_100000 == null) continue;
      w = b[J].je_100000; groesse = { bestand: b[J].bestand, beschwerden: b[J].beschwerden }; vj = b[VJ]?.je_100000 ?? null;
    } else if (r.zweig) {
      if (g.typ !== 'schaden_unfall') continue;
      const z = g.zweige?.[r.zweig]?.[J]; if (!z || z[r.kz] == null || (z.verd_bbe ?? 0) < r.min) continue;
      w = z[r.kz]; groesse = { beitraege: z.verd_bbe }; vj = g.zweige[r.zweig]?.[VJ]?.[r.kz] ?? null;
    } else {
      if (g.typ !== r.typ) continue;
      const a = g.jahre?.[J]; if (!a || (a.verd_bbe ?? 0) < r.min) continue;
      w = r.kz === 'solvenzquote' ? g.solvenz?.quote : a[r.kz]; if (w == null) continue;
      groesse = { beitraege: a.verd_bbe }; vj = r.kz === 'solvenzquote' ? null : g.jahre?.[VJ]?.[r.kz] ?? null;
    }
    if (r.kz === 'wachstum_verd_bbe' && Math.abs(w) > 40) { (r.aus ||= []).push(g.name); continue; }
    if (/combined_ratio/.test(r.kz) && w <= 0) { (r.aus ||= []).push(g.name); continue; }
    L.push({ id: g.id, name: g.name, gruppe: g.gruppe || null, wert: w, vorjahr: vj, ...groesse });
  }
  L.sort((a, b) => r.besser === 'tief' ? a.wert - b.wert : b.wert - a.wert);
  return L.map((e, i) => ({ platz: i + 1, ...e }));
};
const marktwert = r => r.beschwerden ? null : r.zweig ? db.markt.zweige?.[r.zweig]?.[J]?.[r.kz] ?? null : r.kz === 'solvenzquote' ? null : db.markt[r.typ]?.[J]?.[r.kz] ?? null;

export function ranglistenDaten() {
  return RANGLISTEN.map(r => ({ slug: r.slug, thema: r.thema, titel: r.titel, kennzahl: r.kz, bezeichnung: r.label, besser: r.besser === 'tief' ? 'niedrig' : 'hoch',
    jahr: Number(J), erlaeuterung: r.text, auswahl: r.beschwerden ? `geschäftstätig unter Bundesaufsicht, mindestens ${de(r.minBestand, 0)} Verträge` : `geschäftstätig unter Bundesaufsicht, Beiträge mindestens ${r.min} Mio. €${r.zweig ? ' in der Sparte' : ''}`,
    ausgeblendet: (eintraege(r), [...new Set(r.aus || [])]), ausgeblendet_grund: r.kz === 'wachstum_verd_bbe' ? 'Veränderung über ±40 %, meist durch Bestandsübertragungen oder Sondereffekte' : /combined_ratio/.test(r.kz) ? 'Combined Ratio nicht positiv (Sondereffekte, etwa Auflösung von Rückstellungen im Abwicklungsbestand)' : null,
    markt: marktwert(r), seite: `${SITE}/versicherer/ranglisten/${r.slug}/`, rangliste: eintraege(r) }));
}

const quelleHtml = r => r.kz === 'solvenzquote' ? 'Solvenzquoten aus den SFCR-Berichten der Gesellschaften (Link je Gesellschaft auf ihrer Seite); Beiträge laut BaFin.'
  : r.beschwerden ? `Quelle: <a href="${esc(Q[`bs${J}`]?.url || Q.st2025.url)}">${esc(Q[`bs${J}`]?.titel || 'BaFin-Beschwerdestatistik')}</a>.`
  : `Quelle: <a href="${esc(Q.st2025.url)}">${esc(Q.st2025.titel)}</a>.`;

const seite = (r, d) => {
  const L = d.rangliste, n = L.length, m = d.markt;
  const top = L.slice(0, 3).map(e => `${e.name} (${r.f(e.wert)})`).join(', ');
  const flop = L.slice(-3).reverse().map(e => `${e.name} (${r.f(e.wert)})`).join(', ');
  const zeilen = L.map(e => `<tr data-p="${e.platz}" data-w="${e.wert}" data-b="${e.beitraege ?? e.bestand ?? ''}"><td class="num" data-l="Platz">${e.platz}</td><th scope="row"><a href="../../gesellschaft/${e.id}/">${esc(e.name)}</a>${GR[e.gruppe] ? `<span>${esc(GR[e.gruppe].kurz)}</span>` : ''}</th><td class="num" data-l="${esc(r.label)}"><b>${esc(r.f(e.wert))}</b></td><td class="num vmute" data-l="Vorjahr">${e.vorjahr != null ? esc(r.f(e.vorjahr)) : '–'}</td><td class="num" data-l="${r.beschwerden ? 'Verträge' : 'Beiträge'}">${r.beschwerden ? esc(de(e.bestand, 0)) : esc(mio(e.beitraege))}</td></tr>`).join('\n');
  const besser = r.besser === 'tief' ? 'niedrigere' : 'höhere';
  const beschreibung = `${r.titel} ${J}: Rangliste aller ${n} Gesellschaften. Vorne: ${top}. Mit Quellen.`;
  const ld = { '@context': 'https://schema.org', '@type': 'ItemList', name: `${r.titel} ${J}`, numberOfItems: n,
    itemListElement: L.slice(0, 20).map(e => ({ '@type': 'ListItem', position: e.platz, name: e.name, url: `${SITE}/versicherer/gesellschaft/${e.id}/` })) };
  return kopf(`${r.titel} ${J} – Rangliste – Versicherungs News Kompakt`, beschreibung, 3,
    `<link rel="canonical" href="${SITE}/versicherer/ranglisten/${r.slug}/">\n<script type="application/ld+json">${JSON.stringify(ld)}</script>\n`) + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../../">Start</a> › <a href="../../">Versicherer</a> › <a href="../">Ranglisten</a> › ${esc(r.titel)}</p>
<p class="kicker">Rangliste ${J} · ${esc(r.thema)}</p>
<h1>${esc(r.titel)}</h1>
<p class="lead">${esc(r.text)} ${besser.charAt(0).toUpperCase() + besser.slice(1)} Werte stehen oben.</p>
<ul class="stats vstats">
<li><b>${n}</b><span>Gesellschaften in der Rangliste</span></li>
${m != null ? `<li><b>${esc(r.f(m))}</b><span>Marktwert ${J}</span></li>` : ''}
<li><b>${esc(r.f(L[0]?.wert ?? 0))}</b><span>Platz 1: ${esc(L[0]?.name || '–')}</span></li>
<li><b>${esc(r.f(L[n - 1]?.wert ?? 0))}</b><span>Letzter Platz: ${esc(L[n - 1]?.name || '–')}</span></li>
</ul>
</section>
<div class="scard vkurz"><h2>Auf einen Blick</h2><p><b>Vorne:</b> ${esc(top)}.</p><p><b>Hinten:</b> ${esc(flop)}.</p>${m != null ? `<p><b>Markt:</b> ${esc(r.f(m))} über alle Gesellschaften.</p>` : ''}</div>
<div class="vtab-wrap"><table class="vtab gtab rl">
<thead><tr><th scope="col" class="num"><button type="button" data-s="p">Platz</button></th><th scope="col">Gesellschaft</th><th scope="col" class="num"><button type="button" data-s="w">${esc(r.label)}</button></th><th scope="col" class="num">Vorjahr</th><th scope="col" class="num"><button type="button" data-s="b">${r.beschwerden ? 'Verträge' : `Beiträge ${J}`}</button></th></tr></thead>
<tbody id="tb">
${zeilen}
</tbody></table></div>
<p class="meta vfoot">Auswahl: ${esc(d.auswahl)}.${d.ausgeblendet.length ? ` Nicht in der Liste (${esc(d.ausgeblendet_grund)}): ${esc(d.ausgeblendet.join(', '))}.` : ''} ${quelleHtml(r)} Die Daten gibt es auch als <a href="../../../daten/ranglisten.json">JSON</a> und über den MCP-Server (Werkzeug vnk_rangliste).</p>
</main>
${fuss(3)}<script>
(()=>{const tb=document.getElementById('tb'),rows=[...tb.rows],tab=tb.closest('table');let key='p',dir=1;
function run(){rows.sort((x,y)=>(x.dataset[key]-y.dataset[key])*dir).forEach(r=>tb.appendChild(r));tab.querySelectorAll('thead button').forEach(b=>b.closest('th').setAttribute('aria-sort',b.dataset.s===key?(dir<0?'descending':'ascending'):'none'));}
tab.querySelectorAll('thead button').forEach(b=>b.addEventListener('click',()=>{if(key===b.dataset.s)dir=-dir;else{key=b.dataset.s;dir=key==='p'?1:-1;}run();}));run();})();
</script>
${SORT_JS}
</body></html>
`;
};

const index = D => {
  const themen = [...new Set(RANGLISTEN.map(r => r.thema))];
  return kopf(`Ranglisten der Versicherer ${J} – Versicherungs News Kompakt`, `${RANGLISTEN.length} Ranglisten der Versicherer in Deutschland: Combined Ratio je Sparte, Solvenzquoten, Kostenquoten, Wachstum und Beschwerden. Mit Quellen.`, 2,
    `<link rel="canonical" href="${SITE}/versicherer/ranglisten/">\n`) + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Versicherer</a> › Ranglisten</p>
<p class="kicker">Ranglisten ${J}</p>
<h1>Wer vorne liegt: <span class="g">${RANGLISTEN.length} Ranglisten</span> der Versicherer</h1>
<p class="lead">Combined Ratio je Sparte, Solvenzquoten, Kosten, Verzinsung, Wachstum und Beschwerden. Jede Liste zeigt alle Gesellschaften ab einer Mindestgröße, mit Vorjahr und Quelle.</p>
</section>
${themen.map(t => `<div class="sec-head"><div><p class="kicker">${esc(t)}</p></div></div>
<div class="vsp-grid">${D.filter(d => d.thema === t).map(d => `<a class="card vsp" href="${d.slug}/"><h3>${esc(d.titel)}</h3><p class="meta">Platz 1: ${esc(d.rangliste[0]?.name || '–')} (${esc(RANGLISTEN.find(r => r.slug === d.slug).f(d.rangliste[0]?.wert ?? 0))}) · ${d.rangliste.length} Gesellschaften</p></a>`).join('')}</div>`).join('\n')}
<p class="meta vfoot">Alle Ranglisten als <a href="../../daten/ranglisten.json">JSON</a>.</p>
</main>
${fuss(2)}</body></html>
`;
};

export function schreiben(out) {
  const D = ranglistenDaten();
  mkdirSync(join(out, 'ranglisten'), { recursive: true });
  writeFileSync(join(out, 'ranglisten', 'index.html'), index(D));
  for (const r of RANGLISTEN) {
    mkdirSync(join(out, 'ranglisten', r.slug), { recursive: true });
    writeFileSync(join(out, 'ranglisten', r.slug, 'index.html'), seite(r, D.find(d => d.slug === r.slug)));
  }
  writeFileSync(join(root, 'daten', 'ranglisten.json'), JSON.stringify({ titel: 'Ranglisten der Versicherer in Deutschland', stand: db.stand, jahr: Number(J), ranglisten: D }, null, 1));
  return D;
}
