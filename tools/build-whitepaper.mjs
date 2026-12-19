// Whitepaper je Sparte aus der AVB-Datenbank: druckfertiges PDF (A4) plus Webseite zum Download.
//   node tools/build-whitepaper.mjs            -> alle Sparten mit mindestens MIN_KLASSE Tarifen mit Klasse
//   node tools/build-whitepaper.mjs phv kfz    -> nur diese Sparten
// Vorher: node tools/build-avb.mjs (liest daten/avb.json). Schreibt reports/<slug>/index.html, reports/<slug>/<datei>.pdf
// und die Übersicht reports/index.html. Das PDF entsteht mit Chromium über Playwright (lokal, nicht auf GitHub Pages).
// Danach node tools/build-versicherer.mjs (Sitemap).
import { readFileSync, writeFileSync, mkdirSync, existsSync, statSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { esc, de, SITE, ICON, kopf, fuss } from './seite.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const JAHR = 2027;                 // Jahrgang im Titel („Privathaftpflicht 2027 im Bedingungsvergleich“)
const MIN_KLASSE = 10;             // so viele Tarife mit Klasse braucht eine Sparte für ein eigenes Whitepaper
const D = JSON.parse(readFileSync(join(ROOT, 'daten/avb.json'), 'utf8'));
const MONATE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];
const standText = iso => { const [j, m, t] = iso.split('-'); return `${+t}. ${MONATE[+m - 1]} ${j}`; };
const monatText = iso => { const [j, m] = iso.split('-'); return `${MONATE[+m - 1]} ${j}`; };
const SLUG = { phv: 'privathaftpflicht', hausrat: 'hausrat', wohngebaeude: 'wohngebaeude', unfall: 'unfall', rechtsschutz: 'rechtsschutz', tierhalter: 'hundehalter-haftpflicht',
  kfz: 'kfz', sterbegeld: 'sterbegeld', risikoleben: 'risikoleben', bu: 'berufsunfaehigkeit', zahn: 'zahnzusatz', stationaer: 'krankenhauszusatz', ambulant: 'ambulante-zusatzversicherung',
  kranken: 'krankenvollversicherung', reise: 'auslandsreisekranken', pflege: 'pflegezusatz', tierop: 'hunde-op', ktg: 'krankentagegeld' };
const STUFE = { basis: 'Basis', komfort: 'Komfort', premium: 'Premium' };
const KL = ['Top', 'Stark', 'Gut', 'Solide', 'Basis'];
const KL_FARBE = { Top: '#5a2fd0', Stark: '#8f6bff', Gut: '#b9a3ff', Solide: '#d9ccff', Basis: '#e4e0ee' };
const mw = a => a.length ? a.reduce((p, q) => p + q, 0) / a.length : null;
const median = a => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const pz = (x, n) => n ? Math.round(100 * x / n) : 0;
const zahlText = (v, einheit) => v == null ? '–' : /^9{6,}$/.test(String(v)) ? 'unbegrenzt' : `${de(v, 1)}${einheit ? ' ' + einheit : ''}`;
const standKurz = x => { const m = String(x || '').match(/^(\d{4})-(\d{2})/); return m ? `${m[2]}/${m[1]}` : String(x || ''); };
const kurzFrage = f => f.replace(/\s*\(.*?\)\s*/g, ' ').replace(/\s+/g, ' ').trim();

// ---------- Auswertung einer Sparte ----------
function auswerten(s) {
  const T = s.tarife, G = T.filter(t => !t.bewertung.vorlaeufig);
  const anbieter = [...new Set(T.map(t => t.anbieter))];
  const scores = G.map(t => t.bewertung.score);
  const klassen = KL.map(k => ({ klasse: k, n: G.filter(t => t.bewertung.klasse === k).length }));
  const stufen = Object.keys(STUFE).map(st => { const L = G.filter(t => t.stufe === st); return { stufe: st, n: L.length, avg: L.length ? Math.round(mw(L.map(t => t.bewertung.score))) : null }; }).filter(x => x.n);
  const gruppen = s.gruppen.map(g => { const v = G.map(t => t.bewertung.gruppen[g.id]).filter(x => x != null); return { ...g, avg: v.length ? Math.round(mw(v)) : null, min: Math.min(...v), max: Math.max(...v) }; });
  // je Kriterium: Anteil volle Punkte / keine Punkte unter den Tarifen mit Klasse
  const kriterien = s.kriterien.map(k => {
    const P = G.map(t => t.bewertung.punkte[k.id]).filter(p => p != null);
    const voll = P.filter(p => p === 100).length, null0 = P.filter(p => p === 0).length;
    let detail = '';
    if (k.typ === 'zahl') {
      const W = G.map(t => t.kriterien[k.id]).filter(e => e && typeof e.wert === 'number' && !e.entfaellt).map(e => e.wert);
      if (W.length) detail = `Median ${zahlText(median(W), k.einheit)}, Spanne ${zahlText(Math.min(...W), k.einheit)} bis ${zahlText(Math.max(...W), k.einheit)}`;
    } else if (k.typ === 'stufen') {
      const c = {}; for (const t of G) { const w = t.kriterien[k.id]?.wert; if (w != null) c[w] = (c[w] || 0) + 1; }
      detail = (k.stufen || []).filter(x => c[x.wert]).map(x => `${x.text || x.wert}: ${c[x.wert]}`).join(' · ');
    }
    const mindest = k.mindest ? G.filter(t => t.bewertung.mindest_verfehlt.includes(k.mindest.text)).length : null;
    return { ...k, n: P.length, voll, keine: null0, anteil: pz(voll, P.length), anteil0: pz(null0, P.length), detail, mindest_verfehlt: mindest };
  });
  const p = k => k.anteil / 100;
  const trenner = kriterien.filter(k => k.gruppe !== 'transparenz' && k.n >= 5).map(k => ({ ...k, kraft: k.gewicht * p(k) * (1 - p(k)) }))
    .sort((a, b) => b.kraft - a.kraft).slice(0, 8);
  const standard = kriterien.filter(k => k.gruppe !== 'transparenz' && k.anteil >= 85).sort((a, b) => b.gewicht - a.gewicht || b.anteil - a.anteil);
  const selten = kriterien.filter(k => k.gruppe !== 'transparenz' && k.anteil > 0 && k.anteil <= 25).sort((a, b) => b.gewicht - a.gewicht);
  const fehlt = kriterien.filter(k => k.gruppe !== 'transparenz' && k.anteil === 0 && k.n >= 5);
  // Spitzentarif je Anbieter
  const proAnbieter = anbieter.map(a => { const L = G.filter(t => t.anbieter === a).sort((x, y) => y.bewertung.score - x.bewertung.score); return L.length ? { anbieter: a, top: L[0], tief: L.at(-1), n: L.length } : null; })
    .filter(Boolean).sort((a, b) => b.top.bewertung.score - a.top.bewertung.score);
  const spannen = proAnbieter.filter(x => x.n >= 2).map(x => ({ ...x, abstand: x.top.bewertung.score - x.tief.bewertung.score })).sort((a, b) => b.abstand - a.abstand);
  const mindestFehl = G.filter(t => t.bewertung.mindest_verfehlt.length);
  const regelungen = T.reduce((n, t) => n + Object.values(t.kriterien).filter(e => e.wert != null && !e.entfaellt).length, 0);
  const staende = T.map(t => t.quelle?.stand).filter(Boolean);
  const stand = T.map(t => t.quelle?.abgerufen).filter(Boolean).sort().at(-1) || D.stand;
  return { s, T, G, anbieter, scores, avg: Math.round(mw(scores)), med: Math.round(median(scores)), klassen, stufen, gruppen, kriterien, trenner, standard, selten, fehlt, proAnbieter, spannen, mindestFehl, regelungen, staende, stand };
}

// Kernaussagen, automatisch aus den Zahlen formuliert
function kernaussagen(a) {
  const { s, G, klassen, stufen } = a, L = [];
  const top = G[0], topN = klassen[0].n + klassen[1].n;
  L.push(`${G.length} von ${a.T.length} erfassten ${s.name}-Tarifen sind vollständig bewertet. Der durchschnittliche VNK-Bedingungsscore liegt bei ${a.avg} von 100 Punkten, der Median bei ${a.med}.`);
  L.push(`Platz 1 belegt ${top.anbieter} ${top.tarif} mit ${top.bewertung.score} Punkten. ${topN} ${topN === 1 ? 'Tarif' : 'Tarife'} (${pz(topN, G.length)} %) ${topN === 1 ? 'erreicht' : 'erreichen'} die Klasse „Top“ oder „Stark“, ${klassen[4].n + klassen[3].n} ${klassen[4].n + klassen[3].n === 1 ? 'liegt' : 'liegen'} bei „Solide“ oder „Basis“.`);
  const b = stufen.find(x => x.stufe === 'basis'), pr = stufen.find(x => x.stufe === 'premium');
  if (b && pr) L.push(`${pr.avg - b.avg >= 10 ? 'Die Tarifstufe macht einen großen Unterschied' : 'Die Tarifstufe macht nur einen kleinen Unterschied'}: Einstiegstarife kommen im Schnitt auf ${b.avg} Punkte, Premiumtarife auf ${pr.avg}. ${a.spannen[0] ? `Den größten Abstand im selben Haus hat ${a.spannen[0].anbieter} mit ${a.spannen[0].abstand} Punkten.` : ''}`);
  const t1 = a.trenner[0], t2 = a.trenner[1];
  if (t1) L.push(`Am stärksten trennen sich die Tarife bei „${kurzFrage(t1.frage)}“ (nur ${t1.anteil} % mit voller Punktzahl)${t2 ? ` und „${kurzFrage(t2.frage)}“ (${t2.anteil} %)` : ''}.`);
  if (a.standard.length) L.push(`Marktstandard geworden: ${a.standard.slice(0, 3).map(k => `„${kurzFrage(k.frage)}“ (${k.anteil} %)`).join(', ')}.`);
  if (a.mindestFehl.length) L.push(`${a.mindestFehl.length} ${a.mindestFehl.length === 1 ? 'Tarif verfehlt' : 'Tarife verfehlen'} mindestens einen Mindeststandard und ${a.mindestFehl.length === 1 ? 'ist' : 'sind'} deshalb höchstens „Solide“.`);
  return L;
}

// ---------- Grafiken (SVG) ----------
function balken(zeilen, { max = 100, breite = 520, farbe = '#6a3fe0', einheit = '' } = {}) {
  const h = 26, lab = 150, w = breite - lab - 60;
  return `<svg viewBox="0 0 ${breite} ${zeilen.length * h + 4}" width="100%" role="img" aria-label="Balkendiagramm">${zeilen.map((z, i) => {
    const y = i * h + 2, bw = Math.max(2, w * (z.wert || 0) / max);
    return `<text x="0" y="${y + 17}" font-size="12.5" fill="#16112a">${esc(z.name)}</text><rect x="${lab}" y="${y + 4}" width="${w}" height="16" rx="4" fill="#efeafb"/><rect x="${lab}" y="${y + 4}" width="${bw}" height="16" rx="4" fill="${z.farbe || farbe}"/><text x="${lab + bw + 6}" y="${y + 17}" font-size="12.5" font-weight="700" fill="#16112a">${z.text ?? z.wert + einheit}</text>`;
  }).join('')}</svg>`;
}
function verteilung(scores) {
  // Histogramm in 5er-Schritten von 40 bis 100
  const von = Math.min(40, Math.floor(Math.min(...scores) / 5) * 5), B = [];
  for (let x = von; x < 100; x += 5) B.push({ x, n: scores.filter(s => s >= x && (x === 95 ? s <= 100 : s < x + 5)).length });
  const mx = Math.max(...B.map(b => b.n)), W = 520, H = 150, bw = W / B.length;
  const farbe = x => x >= 90 ? KL_FARBE.Top : x >= 80 ? KL_FARBE.Stark : x >= 65 ? KL_FARBE.Gut : x >= 50 ? KL_FARBE.Solide : KL_FARBE.Basis;
  return `<svg viewBox="0 0 ${W} ${H + 22}" width="100%" role="img" aria-label="Verteilung der Scores">${B.map((b, i) => {
    const bh = mx ? (H - 16) * b.n / mx : 0;
    return `<rect x="${i * bw + 3}" y="${H - bh}" width="${bw - 6}" height="${bh}" rx="3" fill="${farbe(b.x)}"/>${b.n ? `<text x="${i * bw + bw / 2}" y="${H - bh - 4}" font-size="11" text-anchor="middle" font-weight="700" fill="#16112a">${b.n}</text>` : ''}<text x="${i * bw + bw / 2}" y="${H + 15}" font-size="10.5" text-anchor="middle" fill="#5c5478">${b.x}</text>`;
  }).join('')}</svg>`;
}

// ---------- Druckfassung (PDF) ----------
const KL_CHIP = k => k ? `<span class="kl" style="background:${KL_FARBE[k]}${k === 'Top' || k === 'Stark' ? ';color:#fff' : ''}">${k}</span>` : '<span class="kl vl">vorläufig</span>';
const titelVon = s => `${s.name} ${JAHR} im Bedingungsvergleich`;

function druck(a) {
  const { s, G } = a, titel = titelVon(s), url = `${SITE}/avb/${s.id}/`;
  const kg = s.gruppen;
  const zeile = t => `<tr><td class="num">${t.rang}</td><td><b>${esc(t.anbieter)}</b> ${esc(t.tarif)}</td><td>${esc(STUFE[t.stufe] || t.stufe || '')}</td><td class="num"><b>${t.bewertung.score}</b></td><td>${KL_CHIP(t.bewertung.klasse)}</td>${kg.map(g => `<td class="num m">${t.bewertung.gruppen[g.id] ?? '–'}</td>`).join('')}<td class="m nw">${esc(standKurz(t.quelle?.stand))}</td></tr>`;
  const krit = g => a.kriterien.filter(k => k.gruppe === g.id).sort((x, y) => y.gewicht - x.gewicht);
  const kz = (k) => `<tr><td>${esc(k.frage)}${k.detail ? `<div class="m">${esc(k.detail)}</div>` : ''}</td><td class="num">${k.gewicht}</td><td class="num"><div class="mini"><i style="width:${k.anteil}%"></i></div>${k.anteil} %</td><td class="num">${k.anteil0} %</td></tr>`;
  const mindestTexte = a.kriterien.filter(k => k.mindest).map(k => k.mindest.text).join('; ') || 'keine definiert';
  const check = a.kriterien.filter(k => k.gruppe !== 'transparenz').sort((x, y) => y.gewicht - x.gewicht || x.anteil - y.anteil).slice(0, 12);
  return `<!doctype html><html lang="de"><head><meta charset="utf-8"><title>${esc(titel)}</title>
<style>
@page{size:A4;margin:16mm 15mm 18mm}
@page cover{margin:0}
*{box-sizing:border-box}
body{font:10pt/1.5 Inter,system-ui,sans-serif;color:#16112a;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.cover{page:cover;height:297mm;width:210mm;background:#0c0a16;color:#f1eefa;padding:22mm 20mm;display:flex;flex-direction:column;position:relative;overflow:hidden}
.cover::before{content:"";position:absolute;inset:0;background:radial-gradient(420px 300px at 10% 0,rgba(143,107,255,.18),transparent 70%),radial-gradient(520px 380px at 95% 15%,rgba(195,139,255,.18),transparent 70%)}
.cover>*{position:relative}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:12pt}.brand img{width:30px;height:30px;border-radius:7px}
.g{background:linear-gradient(90deg,#8f6bff,#c38bff);-webkit-background-clip:text;background-clip:text;color:transparent}
.cover .kick{margin-top:60mm;font-size:10pt;letter-spacing:.16em;text-transform:uppercase;color:#c38bff;font-weight:700}
.cover h1{font-family:'Inter Display',Inter,sans-serif;font-size:40pt;line-height:1.04;margin:6mm 0 6mm;letter-spacing:-.02em}
.cover .sub{font-size:13pt;color:#aca5c8;max-width:140mm}
.cover .nums{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm;margin-top:auto}
.cover .nums div{border:1px solid #30285a;border-radius:4mm;padding:4mm;background:rgba(24,19,46,.7)}
.cover .nums b{display:block;font-size:22pt;line-height:1.1}.cover .nums span{font-size:9pt;color:#aca5c8}
.cover .fuss{margin-top:8mm;font-size:8.5pt;color:#aca5c8;display:flex;justify-content:space-between}
h2{font-family:'Inter Display',Inter,sans-serif;font-size:19pt;letter-spacing:-.01em;margin:0 0 3mm;line-height:1.15;color:#0c0a16}
h2 .nr{color:#6a3fe0;margin-right:3mm}
h3{font-size:11.5pt;margin:6mm 0 2mm;break-after:avoid}
section{break-before:page}
section.weiter{break-before:auto;margin-top:9mm}
p{margin:0 0 2.5mm}
.lead{font-size:11pt;color:#3a3355}
.m{color:#5c5478;font-size:8.5pt}
table{width:100%;border-collapse:collapse;font-size:8.8pt;margin:2mm 0 4mm}
th{text-align:left;font-size:8pt;text-transform:uppercase;letter-spacing:.04em;color:#5c5478;border-bottom:1.5px solid #16112a;padding:1.6mm 1.5mm}
td{border-bottom:1px solid #e8e2f6;padding:1.4mm 1.5mm;vertical-align:top}
tr{break-inside:avoid}
thead{display:table-header-group}
.num{text-align:right;white-space:nowrap}.nw{white-space:nowrap}
.kl{display:inline-block;padding:.2mm 2.2mm;border-radius:9px;font-size:7.8pt;font-weight:700}.kl.vl{border:1px dashed #aca5c8;color:#5c5478}
.box{background:#f5f1fd;border-left:3px solid #6a3fe0;border-radius:2mm;padding:4mm 5mm;margin:3mm 0 5mm}
.box ul{margin:0;padding-left:5mm}.box li{margin:0 0 2mm}
.zwei{display:grid;grid-template-columns:1fr 1fr;gap:8mm}
.mini{display:inline-block;width:16mm;height:2.2mm;background:#e8e2f6;border-radius:2mm;margin-right:2mm;vertical-align:middle;overflow:hidden}.mini i{display:block;height:100%;background:#6a3fe0}
.check li{list-style:none;margin:0 0 2.2mm;padding-left:7mm;position:relative}.check li::before{content:"";position:absolute;left:0;top:.6mm;width:3.6mm;height:3.6mm;border:1.4px solid #16112a;border-radius:1mm}
.check{padding:0}
a{color:#6a3fe0;text-decoration:none}
.quellen td{font-size:7.6pt;padding:1mm 1.2mm}
.hinweis{font-size:8.5pt;color:#5c5478;border-top:1px solid #e8e2f6;padding-top:3mm;margin-top:6mm}
</style></head><body>

<div class="cover">
<div class="brand"><img src="${ICON}" alt=""><span>Versicherungs News <b class="g">Kompakt</b> · AVB-Check</span></div>
<div class="kick">Whitepaper · Bedingungsvergleich ${JAHR}</div>
<h1>${esc(s.name)} ${JAHR}<br><span class="g">im Bedingungsvergleich</span></h1>
<p class="sub">${a.T.length} Tarife von ${a.anbieter.length} Anbietern, ${s.kriterien.length} Kriterien, jede Regelung mit Fundstelle im Bedingungswerk. Was im Markt Standard ist, wo sich die Tarife unterscheiden und worauf es bei der Auswahl ankommt.</p>
<div class="nums"><div><b class="g">${a.T.length}</b><span>Tarife</span></div><div><b class="g">${a.anbieter.length}</b><span>Anbieter</span></div><div><b class="g">${de(a.regelungen)}</b><span>Regelungen</span></div><div><b class="g">${a.avg}</b><span>Ø Score</span></div></div>
<div class="fuss"><span>Datenstand ${standText(a.stand)}</span><span>versicherungs-news-kompakt.de/avb/${s.id}/</span></div>
</div>

<section>
<h2><span class="nr">1</span>Das Wichtigste in Kürze</h2>
<div class="box"><ul>${kernaussagen(a).map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>
<h3>Die Top 10</h3>
<table><thead><tr><th class="num">Rang</th><th>Tarif</th><th>Stufe</th><th class="num">Score</th><th>Klasse</th></tr></thead><tbody>
${G.slice(0, 10).map(t => `<tr><td class="num">${t.rang}</td><td><b>${esc(t.anbieter)}</b> ${esc(t.tarif)}</td><td>${esc(STUFE[t.stufe] || '')}</td><td class="num"><b>${t.bewertung.score}</b></td><td>${KL_CHIP(t.bewertung.klasse)}</td></tr>`).join('')}
</tbody></table>
<p class="m">Der VNK-Bedingungsscore bewertet nur die Versicherungsbedingungen, nicht Preis, Service oder Finanzstärke. Vollständige Rangliste in Kapitel 4.</p>
</section>

<section>
<h2><span class="nr">2</span>So haben wir bewertet</h2>
<p class="lead">Wir lesen die Allgemeinen Versicherungsbedingungen (AVB) jedes Tarifs vollständig und erfassen ${s.kriterien.length} Kriterien. Jedes Kriterium erhält 0 bis 100 Punkte, gemessen an der besten Regelung im Markt. Referenz für den Marktstandard sind die Musterbedingungen des GDV.</p>
<div class="zwei"><div>
<h3>Gewichtung</h3>
<table><thead><tr><th>Gruppe</th><th class="num">Anteil</th><th class="num">Kriterien</th></tr></thead><tbody>
${kg.map(g => `<tr><td>${esc(g.name)}</td><td class="num">${g.anteil} %</td><td class="num">${a.kriterien.filter(k => k.gruppe === g.id).length}</td></tr>`).join('')}
</tbody></table></div><div>
<h3>Klassen</h3>
<table><thead><tr><th>Klasse</th><th>Score</th></tr></thead><tbody>
${s.klassen.map((k, i) => `<tr><td>${KL_CHIP(k.name)}</td><td>${i ? `${k.ab} bis ${s.klassen[i - 1].ab - 1}` : `ab ${k.ab}`}</td></tr>`).join('')}
</tbody></table></div></div>
<h3>Regeln</h3>
<ul>${s.regeln.map(r => `<li>${esc(r)}</li>`).join('')}
<li>Eine Klasse erhält nur ein Tarif, dessen Kriterien zu mindestens 90 % erfasst sind; sonst gilt die Bewertung als vorläufig.</li>
<li>Wer einen Mindeststandard verfehlt (${esc(mindestTexte)}), ist höchstens „Solide“.</li>
<li>Bewertet werden nur aktuelle Tarife im Neugeschäft. Jede Regelung ist mit Fundstelle, Bedingungsstand und Link zum Originaldokument belegt.</li></ul>
</section>

<section>
<h2><span class="nr">3</span>Der Markt in Zahlen</h2>
<div class="zwei"><div>
<h3>Verteilung der Scores</h3>${verteilung(a.scores)}
<p class="m">Anzahl Tarife mit Klasse je 5-Punkte-Spanne. Farbe = Klasse.</p>
</div><div>
<h3>Klassen</h3>${balken(a.klassen.map(k => ({ name: k.klasse, wert: k.n, farbe: KL_FARBE[k.klasse], text: `${k.n} (${pz(k.n, G.length)} %)` })), { max: Math.max(...a.klassen.map(k => k.n)), breite: 360 })}
</div></div>
<div class="zwei"><div>
<h3>Ø Score nach Tarifstufe</h3>${balken(a.stufen.map(x => ({ name: `${STUFE[x.stufe]} (${x.n})`, wert: x.avg })), { breite: 360 })}
</div><div>
<h3>Ø Punkte je Gruppe</h3>${balken(a.gruppen.map(g => ({ name: g.kurz || g.name, wert: g.avg })), { breite: 360 })}
</div></div>
<p class="m">Grundlage: ${G.length} Tarife mit Klasse. ${a.T.length - G.length ? `${a.T.length - G.length} weitere Tarife sind vorläufig bewertet und zählen in den Statistiken nicht mit.` : ''}</p>
${a.spannen.length ? `<h3>Basis oder Premium: der Abstand im selben Haus</h3>
<table><thead><tr><th>Anbieter</th><th>Einstieg</th><th class="num">Score</th><th>Spitze</th><th class="num">Score</th><th class="num">Abstand</th></tr></thead><tbody>
${a.spannen.slice(0, 10).map(x => `<tr><td><b>${esc(x.anbieter)}</b></td><td>${esc(x.tief.tarif)}</td><td class="num">${x.tief.bewertung.score}</td><td>${esc(x.top.tarif)}</td><td class="num">${x.top.bewertung.score}</td><td class="num"><b>${x.abstand}</b></td></tr>`).join('')}
</tbody></table>` : ''}
</section>

<section>
<h2><span class="nr">4</span>Die Rangliste</h2>
<p>Alle ${G.length} Tarife mit Klasse, sortiert nach Score. Spalten rechts: Punkte je Gruppe (${kg.map(g => `${g.kurz || g.name} ${g.anteil} %`).join(', ')}) und Stand der Bedingungen.</p>
<table><thead><tr><th class="num">#</th><th>Tarif</th><th>Stufe</th><th class="num">Score</th><th>Klasse</th>${kg.map(g => `<th class="num">${esc(g.kurz || g.name)}</th>`).join('')}<th>Stand</th></tr></thead><tbody>
${G.map(zeile).join('\n')}
</tbody></table>
${a.T.length > G.length ? `<h3>Vorläufig bewertet</h3><p class="m">Bei diesen Tarifen fehlen noch Angaben (weniger als 90 % der Kriterien erfasst). Der Score ist ein Zwischenstand.</p>
<table><tbody>${a.T.filter(t => t.bewertung.vorlaeufig).map(t => `<tr><td><b>${esc(t.anbieter)}</b> ${esc(t.tarif)}</td><td class="num">${t.bewertung.score ?? '–'}</td><td class="m">${t.bewertung.abdeckung} % erfasst</td></tr>`).join('')}</tbody></table>` : ''}
</section>

<section>
<h2><span class="nr">5</span>Wo sich die Tarife unterscheiden</h2>
<p class="lead">Diese Kriterien trennen die Tarife am stärksten: Sie sind hoch gewichtet und nur ein Teil des Markts bietet die beste Regelung.</p>
<table><thead><tr><th>Kriterium</th><th class="num">Gewicht</th><th class="num">volle Punkte</th><th class="num">0 Punkte</th></tr></thead><tbody>
${a.trenner.map(kz).join('')}
</tbody></table>
<div class="zwei"><div>
<h3>Längst Standard</h3>
${a.standard.length ? `<ul>${a.standard.slice(0, 8).map(k => `<li>${esc(kurzFrage(k.frage))} <span class="m">${k.anteil} %</span></li>`).join('')}</ul>` : '<p class="m">Kein Kriterium erreicht 85 % der Tarife.</p>'}
</div><div>
<h3>Selten zu finden</h3>
${a.selten.length ? `<ul>${a.selten.slice(0, 8).map(k => `<li>${esc(kurzFrage(k.frage))} <span class="m">${k.anteil} %</span></li>`).join('')}</ul>` : '<p class="m">Keine seltenen Leistungen unter 25 %.</p>'}
${a.fehlt.length ? `<p class="m">In keinem Tarif mit voller Punktzahl: ${a.fehlt.map(k => esc(kurzFrage(k.frage))).join('; ')}.</p>` : ''}
</div></div>
</section>

<section>
<h2><span class="nr">6</span>Alle Kriterien im Marktüberblick</h2>
<p>Anteil der ${G.length} Tarife mit Klasse, die bei einem Kriterium die volle Punktzahl (beste Regelung im Markt) bzw. 0 Punkte erhalten. Bei Beträgen und Dauern stehen Median und Spanne darunter.</p>
${kg.map(g => `<h3>${esc(g.name)} <span class="m">(${g.anteil} % des Scores)</span></h3>
<table><thead><tr><th>Kriterium</th><th class="num">Gewicht</th><th class="num">volle Punkte</th><th class="num">0 Punkte</th></tr></thead><tbody>${krit(g).map(kz).join('')}</tbody></table>`).join('\n')}
</section>

<section>
<h2><span class="nr">7</span>Checkliste für das Beratungsgespräch</h2>
<p class="lead">Die zwölf am höchsten gewichteten Punkte. Der Prozentwert zeigt, wie viele Tarife die beste Regelung bieten: Je niedriger er ist, desto genauer lohnt der Blick in die Bedingungen.</p>
<ul class="check">${check.map(k => `<li><b>${esc(k.frage)}</b> <span class="m">· beste Regelung in ${k.anteil} % der Tarife${k.mindest ? ` · Mindeststandard: ${esc(k.mindest.text)}` : ''}</span></li>`).join('')}</ul>
<h3>Die stärksten Anbieter</h3>
<p class="m">Je Anbieter der beste Tarif mit Klasse.</p>
<table><thead><tr><th class="num">#</th><th>Anbieter</th><th>Spitzentarif</th><th class="num">Score</th><th>Klasse</th><th class="num">Tarife</th></tr></thead><tbody>
${a.proAnbieter.slice(0, 15).map((x, i) => `<tr><td class="num">${i + 1}</td><td><b>${esc(x.anbieter)}</b></td><td>${esc(x.top.tarif)}</td><td class="num"><b>${x.top.bewertung.score}</b></td><td>${KL_CHIP(x.top.bewertung.klasse)}</td><td class="num">${x.n}</td></tr>`).join('')}
</tbody></table>
</section>

<section>
<h2><span class="nr">8</span>Quellen</h2>
<p>Für jeden Tarif das ausgewertete Bedingungswerk, sein Stand und das Abrufdatum. Volltexte veröffentlichen wir nicht, maßgeblich ist allein das Original des Versicherers. Alle Einzelwerte mit Fundstelle stehen auf der jeweiligen Tarifseite unter <a href="${url}">${url.replace('https://', '')}</a>.</p>
<table class="quellen"><thead><tr><th>Tarif</th><th>Dokument</th><th>Stand</th><th>Abruf</th></tr></thead><tbody>
${a.T.map(t => `<tr><td><b>${esc(t.anbieter)}</b> ${esc(t.tarif)}</td><td>${t.quelle?.url ? `<a href="${esc(t.quelle.url)}">${esc(t.quelle.dokument || 'Bedingungen')}</a>` : esc(t.quelle?.dokument || '')}</td><td class="nw">${esc(standKurz(t.quelle?.stand))}</td><td class="nw">${esc((t.quelle?.abgerufen || '').split('-').reverse().join('.'))}</td></tr>`).join('\n')}
</tbody></table>
<div class="hinweis"><p><b>Daten und Lizenz.</b> Alle Werte stammen aus der offenen AVB-Datenbank von Versicherungs News Kompakt (${a.T.length} Tarife dieser Sparte, ${de(D.kennzahlen.tarife)} Tarife in ${D.kennzahlen.sparten} Sparten). Abrufbar als Website (versicherungs-news-kompakt.de/avb/), als JSON und über den MCP-Server für KI-Assistenten. Lizenz ${esc(D.lizenz.name)}: ${esc(D.lizenz.namensnennung)}.</p>
<p><b>Hinweis.</b> ${esc(D.hinweis)} Datenstand ${standText(a.stand)}, Kriterienkatalog ${esc(s.katalog_version)}.</p>
<p>Herausgeber: Paul Höser · Versicherungs News Kompakt · versicherungs-news-kompakt.de · Impressum: versicherungs-news-kompakt.de/impressum/</p></div>
</section>
</body></html>`;
}

// ---------- Webseite zum Download ----------
const groesse = p => { const b = statSync(p).size; return b > 1e6 ? `${(b / 1e6).toFixed(1).replace('.', ',')} MB` : `${Math.round(b / 1e3)} KB`; };
function webseite(a, slug, pdf, pdfPfad) {
  const { s, G } = a, titel = titelVon(s), url = `${SITE}/reports/${slug}/`;
  const beschr = `Kostenloses Whitepaper (PDF): ${a.T.length} ${s.name}-Tarife von ${a.anbieter.length} Anbietern im Bedingungsvergleich. Rangliste, Marktstandard je Kriterium, Checkliste für die Beratung.`;
  const ld = { '@context': 'https://schema.org', '@type': 'Report', name: titel, description: beschr, url, inLanguage: 'de', datePublished: a.stand, dateModified: a.stand,
    author: { '@type': 'Person', name: 'Paul Höser' }, publisher: { '@type': 'Organization', name: 'Versicherungs News Kompakt', url: SITE },
    license: D.lizenz.url, isBasedOn: `${SITE}/daten/avb.json`, encoding: { '@type': 'MediaObject', contentUrl: `${url}${pdf}`, encodingFormat: 'application/pdf' } };
  return kopf(`${titel} – Whitepaper zum Download`, beschr, 2, `<link rel="canonical" href="${url}">\n<script type="application/ld+json">${JSON.stringify(ld)}</script>\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Reports</a> › ${esc(s.name)}</p>
<p class="kicker">Whitepaper · kostenlos · PDF</p>
<h1>${esc(s.name)} ${JAHR} im Bedingungsvergleich</h1>
<p class="lead">${a.T.length} Tarife von ${a.anbieter.length} Anbietern, ${s.kriterien.length} Kriterien, ${de(a.regelungen)} ausgewertete Regelungen mit Fundstelle. Was im Markt Standard ist, wo sich die Tarife unterscheiden und eine Checkliste für das Beratungsgespräch.</p>
<p class="btns"><a class="btn primary" href="${pdf}" download>PDF herunterladen</a> <a class="btn" href="../../avb/${s.id}/">Interaktive Rangliste</a></p>
<p class="meta">${esc(pdf)} · ${groesse(pdfPfad)} · Datenstand ${standText(a.stand)} · Lizenz ${esc(D.lizenz.name)}</p>
</section>
<h2>Das Wichtigste in Kürze</h2>
<ul class="vq">${kernaussagen(a).map(x => `<li>${esc(x)}</li>`).join('\n')}</ul>
<h2>Die Top 10</h2>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col" class="num">Rang</th><th scope="col">Tarif</th><th scope="col" class="num">Score</th><th scope="col">Klasse</th></tr></thead><tbody>
${G.slice(0, 10).map(t => `<tr><td class="num" data-l="Rang">${t.rang}</td><th scope="row"><a href="../../avb/tarif/${t.id}/">${esc(t.anbieter + ' ' + t.tarif)}</a></th><td class="num" data-l="Score"><b>${t.bewertung.score}</b></td><td data-l="Klasse">${esc(t.bewertung.klasse)}</td></tr>`).join('\n')}
</tbody></table></div>
<h2>Inhalt des Whitepapers</h2>
<ol><li>Das Wichtigste in Kürze</li><li>So haben wir bewertet</li><li>Der Markt in Zahlen (Verteilung, Klassen, Basis gegen Premium)</li><li>Die Rangliste aller ${G.length} Tarife mit Klasse</li><li>Wo sich die Tarife unterscheiden</li><li>Alle ${s.kriterien.length} Kriterien im Marktüberblick</li><li>Checkliste für das Beratungsgespräch</li><li>Quellen</li></ol>
<p class="meta vfoot">${esc(D.hinweis)} Zitieren mit: ${esc(D.lizenz.namensnennung)}.</p>
</main>
${fuss(2)}</body></html>
`;
}

function uebersicht(liste) {
  const beschr = 'Kostenlose Whitepaper zum Download: Versicherungsbedingungen je Sparte im Vergleich, mit Rangliste, Marktstandard und Checkliste für die Beratung.';
  return kopf(`Reports und Whitepaper zum Download – Versicherungs News Kompakt`, beschr, 1, `<link rel="canonical" href="${SITE}/reports/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../">Start</a> › Reports</p>
<p class="kicker">Kostenlos · PDF · aus der offenen AVB-Datenbank</p>
<h1>Reports und Whitepaper</h1>
<p class="lead">Je Sparte ein Bedingungsvergleich zum Herunterladen: Rangliste, was im Markt Standard ist, wo sich die Tarife unterscheiden und eine Checkliste für das Beratungsgespräch. Erstellt automatisch aus dem <a href="../avb/">AVB-Check</a>.</p>
</section>
<div class="vsp-grid">
${liste.map(x => `<a class="scard" href="${x.slug}/"><h2>${esc(x.titel)}</h2><p>${x.tarife} Tarife · ${x.anbieter} Anbieter · Ø Score ${x.avg}</p><p class="meta">Platz 1: ${esc(x.erster)} · PDF ${x.groesse}</p></a>`).join('\n')}
</div>
<p class="meta">Monatlich aktualisiert: <a href="../avb/report/">AVB-Report</a>. ${esc(D.hinweis)}</p>
</main>
${fuss(1)}</body></html>
`;
}

// ---------- Lauf ----------
const require = createRequire(import.meta.url);
let chromium;
for (const m of ['playwright', process.env.PLAYWRIGHT_PFAD, '/opt/node-tools/node_modules/playwright'].filter(Boolean)) { try { ({ chromium } = require(m)); break; } catch {} }
if (!chromium) throw new Error('Playwright nicht gefunden (npm i -g playwright oder PLAYWRIGHT_PFAD setzen)');
const wahl = process.argv.slice(2);
const sparten = D.sparten.filter(s => wahl.length ? wahl.includes(s.id) : s.tarife.filter(t => !t.bewertung.vorlaeufig).length >= MIN_KLASSE);
const browser = await chromium.launch();
const seite = await browser.newPage();
for (const s of sparten) {
  const a = auswerten(s), slug = `${SLUG[s.id] || s.id}-${JAHR}`, dir = join(ROOT, 'reports', slug);
  mkdirSync(dir, { recursive: true });
  const pdf = `vnk-whitepaper-${slug}.pdf`;
  await seite.setContent(druck(a).replace(/(\d) %/g, '$1&nbsp;%'), { waitUntil: 'load' });
  await seite.pdf({ path: join(dir, pdf), format: 'A4', printBackground: true, preferCSSPageSize: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: `<div style="font:7.5pt Inter,sans-serif;color:#5c5478;width:100%;padding:0 15mm;display:flex;justify-content:space-between"><span>${esc(titelVon(s))} · Versicherungs News Kompakt</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`,
    tagged: true, outline: true });
  writeFileSync(join(dir, 'index.html'), webseite(a, slug, pdf, join(dir, pdf)));
  console.log(`${s.name}: ${pdf} (${groesse(join(dir, pdf))}), ${a.G.length} Tarife mit Klasse`);
}
await browser.close();
// Übersicht aus allen vorhandenen Whitepapern
const liste = [];
for (const s of D.sparten) {
  const slug = `${SLUG[s.id] || s.id}-${JAHR}`, pdf = join(ROOT, 'reports', slug, `vnk-whitepaper-${slug}.pdf`);
  if (!existsSync(pdf)) continue;
  const a = auswerten(s);
  liste.push({ slug, titel: titelVon(s), tarife: a.T.length, anbieter: a.anbieter.length, avg: a.avg, erster: `${a.G[0].anbieter} ${a.G[0].tarif} (${a.G[0].bewertung.score})`, groesse: groesse(pdf) });
}
writeFileSync(join(ROOT, 'reports', 'index.html'), uebersicht(liste));
console.log(`Übersicht: ${liste.length} Whitepaper.`);
