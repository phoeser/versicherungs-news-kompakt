// AVB-Check: rechnet den VNK-Bedingungsscore je Tarif und baut die Rubrikseiten.
// Eingabe:  daten/avb/kriterien-<sparte>.json (Katalog), daten/avb/tarife-<sparte>.json (Erfassung)
// Ausgabe:  daten/avb.json (für Website-Suche und MCP-Server), avb/ (Seiten)
// Aufruf:   node tools/build-avb.mjs
import { readFileSync, writeFileSync, mkdirSync, readdirSync, rmSync, existsSync } from 'node:fs';
import { kopf, fuss, esc, de, datum, SITE, SORT_JS } from './seite.mjs';
import { klauselFragen, wertText as wertK, auswerten } from './klauseln.mjs';
import { punkte, ladeAenderungen } from './fassungen.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const lies = p => JSON.parse(readFileSync(ROOT + p, 'utf8'));
const schreib = (p, s) => { mkdirSync(ROOT + p.replace(/[^/]+$/, ''), { recursive: true }); writeFileSync(ROOT + p, s); };

const GES = Object.fromEntries(lies('daten/gesellschaften.json').gesellschaften.map(g => [g.id, g]));
const REIHE = ['phv', 'hausrat', 'wohngebaeude', 'unfall', 'rechtsschutz', 'tierhalter', 'kfz', 'sterbegeld', 'risikoleben', 'bu', 'zahn', 'stationaer', 'ambulant', 'kranken', 'reise', 'pflege', 'tierop', 'ktg', 'fahrrad', 'gf', 'reiseruecktritt', 'pferdehalter', 'katzenop', 'tierkranken', 'hug', 'bauherren', 'photovoltaik', 'cyber', 'dd', 'rente', 'bhv', 'gewinhalt', 'cybergewerbe']; // Anzeigereihenfolge
const SPARTEN = readdirSync(ROOT + 'daten/avb').filter(f => /^kriterien-.+\.json$/.test(f)).map(f => f.slice(10, -5))
  .sort((a, b) => (REIHE.indexOf(a) + 1 || 99) - (REIHE.indexOf(b) + 1 || 99) || a.localeCompare(b));
const ABDECKUNG_MIN = 0.9; // ab diesem Anteil erfasster Gewichte gibt es eine Klasse
const STUFE = { basis: 'Basis-Tarif', komfort: 'Mittlerer Tarif', premium: 'Top-Tarif des Anbieters' };

// ---------- Bewertung ----------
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

const GEAENDERT = ladeAenderungen().reduce((M, a) => ((M[a.id] ??= []).push(a), M), {});
// Prüfvermerk: wann gelesen, ob die wöchentliche Dokumenten-Wache das Dokument abrufen kann, ob der Versicherer gegengelesen hat.
const WACHE = existsSync(ROOT + 'daten/avb/wache.json') ? lies('daten/avb/wache.json') : { dokumente: {} };
const DOK = Object.values(WACHE.dokumente).reduce((M, d) => { for (const id of d.tarife) if (d.hash) M[id] = d; return M; }, {});
const KORR = lies('daten/avb/korrekturen.json');
const pruefvermerk = t => {
  const d = DOK[t.id], k = KORR.korrekturen.filter(x => x.tarif === t.id).sort((a, b) => b.datum.localeCompare(a.datum));
  const wache = !d ? 'Dieses Dokument können wir nicht automatisch überwachen. Neue Fassungen bemerken wir hier nur von Hand oder durch Hinweise.'
    : `<span data-wache>${d.geaendert ? `Der Versicherer hat das Dokument geändert (bemerkt am ${datum(d.geaendert)}). Die Auswertung folgt am Monatsanfang.` : `Wöchentliche Kontrolle: Dokument unverändert, zuletzt am ${datum(WACHE.geprueft)}.`}</span>`;
  return `<div class="scard avb-pv" id="pruefvermerk" data-tarif="${t.id}" data-score="${t.bewertung.score ?? ''}" data-stand="${esc(t.quelle.stand)}"><h2>Prüfvermerk</h2>
<ul><li>Bedingungen gelesen am ${datum(t.quelle.abgerufen)}, Fassung ${datum(t.quelle.stand)}.</li><li>${wache}</li>${KORR.bestaetigt[t.id] ? `<li>Vom Versicherer gegengelesen am ${datum(KORR.bestaetigt[t.id])}.</li>` : ''}${k.length ? `<li>Zuletzt korrigiert am ${datum(k[0].datum)}, siehe <a href="../../korrektur/#protokoll">Protokoll</a>.</li>` : ''}</ul>
<p class="bt-aktion"><a class="btn" href="../../vergleich/?t=${t.id}">Mit anderen Tarifen vergleichen</a> <button type="button" class="btn" data-merken aria-pressed="false" hidden>☆ Tarif merken</button> <a class="btn" href="../../korrektur/?t=${t.id}">Fehler melden</a></p></div>
`;
};
const tarifSeite = (sp, kat, t, tarife = [], alle = []) => {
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
  // Antwort zuerst (für Suchmaschinen und KI-Assistenten): ein Satz, der die Frage „Wie gut sind die Bedingungen?“ beantwortet.
  const gr = kat.gruppen.filter(x => b.gruppen[x.id] != null).sort((x, y) => b.gruppen[y.id] - b.gruppen[x.id]);
  // Eigener Text je Tarif: wo er besser oder schwächer ist als die meisten anderen Tarife der Sparte (für Leser, Suchmaschinen und KI-Assistenten).
  const anteil = (id, fn) => { const L = tarife.filter(x => x.bewertung.punkte[id] != null); return L.length ? L.filter(x => fn(x.bewertung.punkte[id])).length / L.length : 1; };
  const stark = kat.kriterien.filter(k => b.punkte[k.id] === 100 && anteil(k.id, p => p === 100) <= 0.5)
    .sort((x, y) => anteil(x.id, p => p === 100) - anteil(y.id, p => p === 100) || y.gewicht - x.gewicht).slice(0, 5);
  const luecken = kat.kriterien.filter(k => b.punkte[k.id] != null && b.punkte[k.id] <= 25 && anteil(k.id, p => p > 25) >= 0.5)
    .sort((x, y) => anteil(y.id, p => p > 25) - anteil(x.id, p => p > 25) || y.gewicht - x.gewicht).slice(0, 5);
  const pct = x => `${Math.round(x * 100)} %`;
  const profil = tarife.length >= 5 && (stark.length || luecken.length) ? `<h2 id="profil">Stärken und Lücken im Marktvergleich</h2>
<p class="meta">Verglichen mit den ${tarife.length} ${esc(kat.name)}-Tarifen im AVB-Check.</p>
<div class="avb-weiter">${stark.length ? `<div><h3>Besser als die meisten</h3><ul>${stark.map(k => `<li>${esc(k.frage)}: <b>${esc(wertText(k, t.kriterien[k.id]))}</b> <span class="vmute">(volle Punkte haben nur ${pct(anteil(k.id, p => p === 100))} der Tarife)</span></li>`).join('')}</ul></div>` : ''}${luecken.length ? `<div><h3>Schwächer als die meisten</h3><ul>${luecken.map(k => `<li>${esc(k.frage)}: <b>${esc(wertText(k, t.kriterien[k.id]))}</b> <span class="vmute">(${pct(anteil(k.id, p => p > 25))} der Tarife regeln das besser)</span></li>`).join('')}</ul></div>` : ''}</div>
` : '';
  const kurz = b.score == null ? `Für ${titel} sind noch nicht genug Kriterien erfasst, um einen Score zu berechnen.`
    : `${titel} erreicht im VNK-Bedingungsscore ${b.score} von 100 Punkten${b.klasse ? ` (Klasse ${b.klasse})` : ' (vorläufig)'} und liegt damit auf Rang ${t.rang} von ${t.rang_von} bewerteten ${kat.name}-Tarifen.`
      + (gr.length > 1 ? ` Am stärksten: ${gr[0].name} (${b.gruppen[gr[0].id]} Punkte), am schwächsten: ${gr[gr.length - 1].name} (${b.gruppen[gr[gr.length - 1].id]} Punkte).` : '')
      + ` Grundlage: ${t.quelle.dokument}, Stand ${t.quelle.stand}.`;
  const ld = { '@context': 'https://schema.org', '@type': 'FinancialProduct', name: titel, category: `${kat.name}versicherung`, url: `${SITE}/avb/tarif/${t.id}/`,
    provider: { '@type': 'Organization', name: g?.name || t.anbieter, ...(g ? { url: `${SITE}/versicherer/gesellschaft/${g.id}/` } : {}) },
    ...(b.score != null ? { review: { '@type': 'Review', name: `AVB-Check ${titel}`, reviewBody: kurz, datePublished: t.quelle.abgerufen,
      author: { '@type': 'Organization', name: 'Versicherungs News Kompakt', url: `${SITE}/` },
      reviewRating: { '@type': 'Rating', ratingValue: b.score, bestRating: 100, worstRating: 0, ...(b.klasse ? { ratingExplanation: `Klasse ${b.klasse}` } : {}) } } } : {}) };
  // Verwandte Seiten: Nachbarn in der Rangliste, weitere Tarife des Anbieters (alle Sparten), Fragen aus dem Klausel-Finder.
  const nachbarn = tarife.filter(x => x.id !== t.id && Math.abs(x.rang - t.rang) <= 3);
  const gleicherAnbieter = alle.filter(x => x.id !== t.id && x.anbieter === t.anbieter).slice(0, 12);
  const fragen = klauselFragen().filter(f => f.sparte === sp).slice(0, 6);
  const tl = x => `<li><a href="../${x.id}/">${esc(x.anbieter)} ${esc(x.tarif)}</a> <span class="vmute">· ${x.sparteName && x.sparte !== sp ? esc(x.sparteName) + ' · ' : ''}${x.bewertung.score ?? '–'}${x.bewertung.klasse ? ' · ' + esc(x.bewertung.klasse) : ''}</span></li>`;
  const verwandt = (nachbarn.length || gleicherAnbieter.length || fragen.length) ? `<h2 id="weiter">Weiter vergleichen</h2>
<div class="avb-weiter">${nachbarn.length ? `<div><h3>Ähnlich platziert (${esc(kat.name)})</h3><ul>${nachbarn.map(tl).join('')}</ul></div>` : ''}${gleicherAnbieter.length ? `<div><h3>Weitere Tarife von ${esc(t.anbieter)}</h3><ul>${gleicherAnbieter.map(tl).join('')}</ul></div>` : ''}${fragen.length ? `<div><h3>Häufige Fragen: ${esc(kat.name)}</h3><ul>${fragen.map(f => `<li><a href="../../klauseln/${sp}/${f.slug}/">${esc(f.frage)}</a></li>`).join('')}</ul></div>` : ''}</div>
<p class="meta"><a href="../../${sp}/">Alle ${t.rang_von} ${esc(kat.name)}-Tarife in der Rangliste →</a></p>` : '';
  // Tarifstufen desselben Anbieters in dieser Sparte: wo sie sich unterscheiden (eigener Text je Seite, beantwortet „Basis oder Premium?“).
  const W = (k, x) => { const e = x.kriterien[k.id]; return e && (e.wert != null || e.entfaellt) ? wertK(k, e) : 'noch offen'; };
  const stufen = tarife.filter(x => x.id !== t.id && x.anbieter === t.anbieter).sort((x, y) => (y.bewertung.score ?? 0) - (x.bewertung.score ?? 0));
  const diff = (o, besser) => kat.kriterien.filter(k => { const a = b.punkte[k.id], c = o.bewertung.punkte[k.id]; return a != null && c != null && (besser ? a > c : a < c); })
    .sort((x, y) => y.gewicht - x.gewicht).slice(0, 6);
  const stufenHtml = stufen.length ? `<h2 id="stufen">${esc(t.tarif)} im Vergleich zu den anderen Tarifen von ${esc(t.anbieter)}</h2>
${stufen.map(o => { const plus = diff(o, true), minus = diff(o, false);
    const name = `<a href="../${o.id}/">${esc(o.anbieter)} ${esc(o.tarif)}</a> <span class="vmute">(${o.bewertung.score ?? '–'} Punkte${o.bewertung.klasse ? ', ' + esc(o.bewertung.klasse) : ''})</span>`;
    if (!plus.length && !minus.length) return `<p>${name}: in allen erfassten Kriterien gleich geregelt.</p>`;
    const L = (ks, x, y) => ks.map(k => `${esc(k.frage)} <span class="vmute">(${esc(W(k, x))} statt ${esc(W(k, y))})</span>`).join('; ');
    return `<p>${name}${minus.length ? `<br>Dort besser geregelt: ${L(minus, o, t)}.` : ''}${plus.length ? `<br>Hier besser geregelt: ${L(plus, t, o)}.` : ''}</p>`; }).join('\n')}
` : '';
  // Häufige Fragen zu genau diesem Tarif, beantwortet aus den erfassten Bedingungen (sichtbar und als FAQPage).
  const tfaq = [];
  if (b.score != null) tfaq.push([`Wie gut sind die Bedingungen von ${titel}?`, kurz]);
  for (const f of klauselFragen().filter(f => f.sparte === sp)) {
    const k = kat.kriterien.find(k => k.id === f.kriterium), e = t.kriterien[f.kriterium];
    if (!k || !e || (e.wert == null && !e.entfaellt)) continue;
    let markt = '';
    try { const r = auswerten({ tarife }, k); markt = k.typ === 'janein' ? ` Zum Vergleich: ${r.ja.length} von ${r.mit.length} erfassten ${kat.name}-Tarifen enthalten diese Leistung.` : ` Spanne im Markt: ${r.zahl}.`; } catch { }
    tfaq.push([`${f.kurz}: Was gilt bei ${t.anbieter} ${t.tarif}?`, `${k.frage}: ${wertK(k, e)}${e.hinweis ? ` (${e.hinweis})` : ''}.${e.fundstelle ? ` Fundstelle: ${e.fundstelle}.` : ''}${markt}`]);
    if (tfaq.length >= 7) break;
  }
  if (luecken.length) tfaq.push([`Wo ist ${titel} schwächer als andere Tarife?`, `Im Vergleich mit ${tarife.length} ${kat.name}-Tarifen: ${luecken.map(k => `${k.frage}: ${wertK(k, t.kriterien[k.id])}`).join('; ')}.`]);
  const tfaqHtml = tfaq.length > 1 ? `<h2 id="fragen">Häufige Fragen zu ${esc(titel)}</h2>\n${tfaq.map(([q, a]) => `<details class="scard"><summary><b>${esc(q)}</b></summary><p>${esc(a)}</p></details>`).join('\n')}\n` : '';
  const tfaqLd = tfaq.length > 1 ? `<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: tfaq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) })}</script>\n` : '';
  const sTitel = `${titel}: Bedingungen im Check${b.score != null ? ` (${b.score}/100${b.klasse ? ', ' + b.klasse : ''})` : ''}`;
  return kopf(`${sTitel} – Versicherungs News Kompakt`, b.score == null ? besch : `${titel}: ${b.score} von 100 Punkten im VNK-Bedingungsscore${b.klasse ? ` (${b.klasse})` : ' (vorläufig)'}, Rang ${t.rang} von ${t.rang_von} ${kat.name}-Tarifen. Stärken, Schwächen und alle ${kat.kriterien.length} Kriterien mit Fundstelle in den AVB.`, 3, `<link rel="canonical" href="${SITE}/avb/tarif/${t.id}/">\n<script type="application/ld+json">${JSON.stringify(ld)}</script>\n${tfaqLd}`, 'avb') + `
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
<p class="lead avb-kurz"><b>Kurz gesagt:</b> ${esc(kurz)}</p>
<div class="scard vkurz"><h2>Auf einen Blick</h2>
${kat.gruppen.map(gr => `<p class="avb-zeile"><span>${esc(gr.name)}</span>${bar(b.gruppen[gr.id], gr.name)}<b>${b.gruppen[gr.id] ?? 'offen'}</b></p>`).join('\n')}
${b.mindest_verfehlt.length ? `<p><b>Mindeststandard verfehlt:</b> ${esc(b.mindest_verfehlt.join(', '))}. Die Klasse ist deshalb höchstens „Solide“.</p>` : ''}
<p class="meta">Versicherer: ${g ? `<a href="../../../versicherer/gesellschaft/${g.id}/">${esc(g.name)}</a>` : esc(t.anbieter)}${kennz.length ? ` · ${esc(kennz.join(' · '))} (nicht Teil des Scores)` : ''}</p>
${t.hinweis ? `<p class="meta">${esc(t.hinweis)}</p>` : ''}
</div>
${pruefvermerk(t)}${(GEAENDERT[t.id] || []).slice(0, 1).map(a => `<p class="note"><b>Neue Fassung:</b> Gegenüber der Fassung ${datum(a.alt.stand)} ${a.punkte.length === 1 ? 'hat sich eine Regelung' : `haben sich ${a.punkte.length} Regelungen`} geändert. <a href="../../aenderungen/#${a.id}-${a.neu.stand}">Vorher und jetzt vergleichen →</a></p>\n`).join('')}${profil}${stufenHtml}${tfaqHtml}<h2>Alle Kriterien</h2>
<p class="meta">${esc(BETA)}</p>
${gruppenHtml}
${verwandt}
<p class="meta vfoot">Quelle: <a href="${esc(t.quelle.url)}" rel="nofollow">${esc(t.quelle.dokument)}</a>, Bedingungsstand ${esc(t.quelle.stand)}, abgerufen ${esc(t.quelle.abgerufen)}. Fundstellen beziehen sich auf dieses Dokument. ${esc(HINWEIS)} <a href="../../#methode">Methode</a>${b.klasse ? ` · <a href="../../siegel/?t=${t.id}">Score-Siegel für die eigene Website</a>` : ''}</p>
</main>
${fuss(3)}<script src="../../tarif.js" defer></script>
</body></html>
`;
};

// Links in den Klausel-Finder (build-klauseln.mjs), z. B. „Welche Hausratversicherung zahlt bei Phishing?“
const klauselLinks = sp => { const L = klauselFragen().filter(f => f.sparte === sp); return L.length ? `<h2 id="klauseln">Welcher Tarif zahlt was?</h2>\n<ul>${L.map(f => `<li><a href="../klauseln/${sp}/${f.slug}/">${esc(f.frage)}</a></li>`).join('\n')}</ul>\n` : ''; };

const spartenSeite = (sp, kat, tarife) => {
  const zeilen = tarife.map(t => {
    const b = t.bewertung;
    return `<tr data-id="${t.id}" data-r="${t.rang}" data-s="${b.score ?? -1}" data-a="${b.abdeckung}" data-w="0"><td class="avb-cb" data-l="Vergleich"><input type="checkbox" data-korb value="${t.id}" aria-label="${esc(t.anbieter)} ${esc(t.tarif)} zum Vergleich hinzufügen"></td><td class="num" data-l="Rang">${t.rang}</td><th scope="row"><a href="../tarif/${t.id}/">${esc(t.anbieter)} ${esc(t.tarif)}</a><span>${esc(t.produkt)}</span></th><td class="num wahl" data-l="Ihre Auswahl" hidden></td><td class="num" data-l="Score"><b>${b.score ?? '–'}</b></td><td data-l="Klasse">${badge(b)}</td>${kat.gruppen.map(g => `<td class="num vmute" data-l="${esc(g.name)}">${b.gruppen[g.id] ?? '–'}</td>`).join('')}<td class="num vmute" data-l="erfasst">${b.abdeckung} %</td></tr>`;
  }).join('\n');
  const krit = kat.kriterien.map(k => `<tr><th scope="row">${esc(k.frage)}</th><td data-l="Gruppe">${esc(kat.gruppen.find(g => g.id === k.gruppe).name)}</td><td class="num" data-l="Gewicht">${k.gewicht}</td><td data-l="Mindeststandard">${k.mindest ? esc(k.mindest.text) : '–'}</td></tr>`).join('\n');
  // Häufige Fragen je Sparte: sichtbar auf der Seite und als FAQPage für Suchmaschinen und KI-Assistenten.
  const besten = tarife.filter(t => t.bewertung.score != null && !t.bewertung.vorlaeufig).sort((x, y) => y.bewertung.score - x.bewertung.score).slice(0, 3);
  const nKl = tarife.filter(t => t.bewertung.klasse).length;
  const faq = [
    besten.length ? [`Welche ${kat.name}versicherung hat die besten Bedingungen?`, `Im AVB-Check liegen vorn: ${besten.map(t => `${t.anbieter} ${t.tarif} (${t.bewertung.score} von 100${t.bewertung.klasse ? `, ${t.bewertung.klasse}` : ''})`).join(', ')}. Bewertet sind ${tarife.length} Tarife von ${new Set(tarife.map(t => t.anbieter)).size} Anbietern, davon ${nKl} vollständig mit Klasse. Der Score bewertet nur die Bedingungen, nicht den Preis.`] : null,
    [`Wie bewertet der AVB-Check ${kat.name}-Tarife?`, `Jeder Tarif wird an ${kat.kriterien.length} Kriterien gemessen, jeweils mit 0 bis 100 Punkten im Vergleich zur besten Regelung im Markt. Die Gruppen zählen so: ${kat.gruppen.map(g => `${g.name} ${g.anteil} %`).join(', ')}. Klassen: ${kat.klassen.map(k => `${k.name} ab ${k.ab}`).join(', ')}. Wer einen Mindeststandard verfehlt, kommt höchstens auf „Solide“.`],
    [`Woher stammen die Angaben?`, `Aus den aktuellen Versicherungsbedingungen (AVB) und Produktinformationen der Versicherer. Zu jeder Regelung stehen Fundstelle, Bedingungsstand und Abrufdatum auf der Tarifseite. Die Daten sind offen als JSON und über den MCP-Server abrufbar.`],
  ].filter(Boolean);
  const faqLd = `<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) })}</script>\n`;
  const faqHtml = `<h2 id="fragen">Häufige Fragen</h2>\n${faq.map(([q, a]) => `<details class="scard"><summary><b>${esc(q)}</b></summary><p>${esc(a)}</p></details>`).join('\n')}\n`;
  const anb = new Set(tarife.map(t => t.anbieter)).size, heute = new Date(), jahr = heute.getFullYear() + (heute.getMonth() >= 10 ? 1 : 0); // ab November gilt das Folgejahr (wie die Whitepaper)
  const spBesch = `Welche ${kat.name} hat die besten Bedingungen? ${tarife.length} Tarife von ${anb} Anbietern im Vergleich nach ${kat.kriterien.length} Kriterien${besten[0] ? `, vorn: ${besten[0].anbieter} ${besten[0].tarif} (${besten[0].bewertung.score}/100)` : ''}. Jede Regelung mit Fundstelle in den AVB.`;
  return kopf(`${kat.name} Vergleich ${jahr}: ${tarife.length} Tarife nach Bedingungen bewertet – Versicherungs News Kompakt`, spBesch, 2, `<link rel="canonical" href="${SITE}/avb/${sp}/">\n${faqLd}`, 'avb') + `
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
${klauselLinks(sp)}${faqHtml}${tarife.length >= 8 ? `<p>Was ist in dieser Sparte üblich, was selten? Das zeigt der <a href="../marktstandard/#${sp}">Marktstandard ${esc(kat.name)}</a>.</p>\n` : ''}<h2 id="kriterien">Die ${kat.kriterien.length} Kriterien</h2>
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

const vergleichSeite = (sp, kat) => kopf(`${kat.name}: Tarife vergleichen – AVB-Check – Versicherungs News Kompakt`, `Bis zu vier ${kat.name}-Tarife Punkt für Punkt nach ihren Versicherungsbedingungen vergleichen, mit Fundstellen und als PDF.`, 3, `<link rel="canonical" href="${SITE}/avb/${sp}/vergleich/">\n`, 'avb') + `
<main class="wrap bt">
<section class="vhero">
<p class="meta crumbs"><a href="../../../">Start</a> › <a href="../../">AVB-Check</a> › <a href="../">${esc(kat.name)}</a> › Vergleich</p>
<p class="kicker">AVB-Check · Direktvergleich</p>
<h1>${esc(kat.name)}: Tarife vergleichen</h1>
<p class="lead bt-nodruck">Wählen Sie bis zu vier Tarife. Jede Zeile zeigt die Regelung und die Fundstelle in den Bedingungen. Den fertigen Vergleich können Sie als PDF sichern, zum Beispiel für die eigenen Unterlagen oder eine Beratungsdokumentation.</p>
</section>
<div data-avb="${sp}" data-base="../../../">
<div class="scard avb-wahl bt-nodruck" id="avb-wahl"></div>
<div class="avb-vw bt-nodruck"><label><input type="checkbox" id="avb-diff"> Nur Unterschiede zeigen</label><label class="avb-vn">Vorgang oder Name (nur für das PDF)<input id="avb-vorgang" autocomplete="off" placeholder="z. B. Beratung Familie Muster"></label><button type="button" class="btn primary" id="avb-druck">Als PDF speichern oder drucken</button></div>
<p class="meta bt-nodruck">Im Druckfenster als Ziel „Als PDF speichern“ wählen. Der eingetragene Name bleibt in Ihrem Browser.</p>
<div id="avb-vergleich"><p class="meta">Vergleich wird geladen …</p></div>
</div>
<noscript><p>Für den Vergleich wird JavaScript benötigt. Alle Werte stehen auch auf den einzelnen Tarifseiten.</p></noscript>
<p class="bt-nodruck">Alten Vertrag gegen ein neues Angebot stellen? Dafür gibt es den <a href="../../berater/check/?sp=${sp}">Kunden-Check</a>.</p>
<p class="meta vfoot">Grün: Regelung nahe der besten im Markt, gelb: mittel, rot: deutlich schwächer oder nicht versichert. ${esc(HINWEIS)} <a class="bt-nodruck" href="../../#methode">Methode</a></p>
</main>
${fuss(3)}<script src="../../avb.js" defer></script>
</body></html>
`;

// Einstieg in den Direktvergleich: Sparte und Tarife wählen, dann weiter zur Vergleichsseite der Sparte.
const vergleichStart = daten => {
  const D = daten.sparten.map(s => [s.id, s.name, s.tarife.map(t => [t.id, `${t.anbieter} ${t.tarif}`]).sort((a, b) => a[1].localeCompare(b[1], 'de'))]);
  return kopf('Versicherungstarife direkt vergleichen, mit Fundstellen und als PDF – Versicherungs News Kompakt', `Zwei bis vier Tarife nebeneinander: jede Regelung aus den Versicherungsbedingungen mit Fundstelle, als PDF speicherbar. ${daten.kennzahlen.tarife} Tarife aus ${daten.sparten.length} Sparten, kostenlos.`, 2, `<link rel="canonical" href="${SITE}/avb/vergleich/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Direktvergleich</p><p class="kicker">Kostenlos und ohne Anmeldung</p><h1>Tarife direkt vergleichen</h1>
<p class="lead">Wählen Sie eine Sparte und zwei bis drei Tarife. Sie sehen jede Regelung nebeneinander, mit Fundstelle in den Bedingungen, und können den Vergleich als PDF speichern.</p></section>
<form class="scard" id="dv"><div class="bt-felder"><label>Sparte<select id="dv-s"></select></label><label>Tarif 1<select class="dv-t"></select></label><label>Tarif 2<select class="dv-t"></select></label><label>Tarif 3 (freiwillig)<select class="dv-t"></select></label></div>
<p class="bt-aktion"><button type="submit" class="btn primary">Vergleichen</button> <span class="meta" id="dv-o" role="status"></span></p></form>
<noscript><p>Die Auswahl braucht JavaScript. Alle Werte stehen auch auf den <a href="../">Seiten der Sparten</a>.</p></noscript>
<h2>Das steht im PDF</h2>
<ul><li>Alle Kriterien der Sparte mit der Regelung jedes Tarifs, auf Wunsch nur die Unterschiede.</li><li>Zu jeder Regelung die Fundstelle, zum Beispiel Ziffer oder Seite im Bedingungswerk.</li><li>Die verwendeten Dokumente mit Fassung und dem Tag, an dem wir sie gelesen haben.</li><li>Datum des Ausdrucks und ein freies Feld für Vorgang oder Name.</li></ul>
<p>Der Vergleich zeigt nur Bedingungen, keine Preise. Er ersetzt keine Beratung und keine eigene Prüfung der Originaldokumente.</p>
<h2>Weitere Vergleiche</h2>
<ul><li><a href="../berater/check/">Kunden-Check</a>: bestehender Tarif gegen bis zu zwei Angebote.</li><li><a href="../../alttarif-check/">Alttarif-Check</a>: alter Vertrag gegen heutige Tarife, ohne den Tarifnamen zu kennen.</li><li><a href="../beste-bedingungen-2027/">Beste Bedingungen 2027</a>: die ersten drei Plätze je Sparte.</li></ul>
<p class="meta vfoot">${esc(HINWEIS)}</p>
</main>
${fuss(2)}<script>
(()=>{const D=${JSON.stringify(D).replace(/</g, '\\u003c')},S=document.getElementById('dv-s'),T=[...document.querySelectorAll('.dv-t')],o=document.getElementById('dv-o'),O=(v,t)=>{const e=document.createElement('option');e.value=v;e.textContent=t;return e;};
D.forEach((d,i)=>S.appendChild(O(i,d[1])));const fuell=()=>T.forEach(t=>t.replaceChildren(O('','Bitte wählen'),...D[S.value][2].map(x=>O(x[0],x[1]))));
const w=new URLSearchParams(location.search).get('t'),i=w?D.findIndex(d=>d[2].some(t=>t[0]===w)):-1;if(i>=0)S.value=i;fuell();if(i>=0)T[0].value=w;S.addEventListener('change',fuell);
document.getElementById('dv').addEventListener('submit',e=>{e.preventDefault();const L=[...new Set(T.map(t=>t.value).filter(Boolean))];if(L.length<2){o.textContent='Bitte mindestens zwei verschiedene Tarife wählen.';return;}location.href='../'+D[S.value][0]+'/vergleich/?t='+L.join(',');});})();
</script>
</body></html>
`;
};

const startSeite = (daten) => {
  const kat0 = daten.sparten[0];
  return kopf('AVB-Check: Versicherungsbedingungen im Vergleich – Versicherungs News Kompakt', 'Der AVB-Check bewertet die Versicherungsbedingungen aller Tarife mit dem VNK-Bedingungsscore: feste Kriterien, jede Regelung mit Fundstelle, offene Methode.', 1, `<link rel="canonical" href="${SITE}/avb/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../">Start</a> › AVB-Check</p>
<p class="kicker">Deutschlands erste offene AVB-Datenbank · kostenlos</p>
<h1>AVB-Check: Was steht wirklich in den Bedingungen?</h1>
<p class="lead">Wir lesen die Allgemeinen Versicherungsbedingungen (AVB) der Tarife und bewerten sie nach festen Kriterien. Ergebnis ist der VNK-Bedingungsscore von 0 bis 100 mit einer Klasse. Jede Regelung steht mit Fundstelle und Link zum Originaldokument. Alles ist kostenlos und offen: als Website, per API und über unseren MCP-Server.</p>
</section>
<div class="vsp-grid">
${daten.sparten.map(s => `<a class="scard" href="${s.id}/"><h2>${esc(s.name)}</h2><p>${s.tarife.length} Tarife · ${s.kriterien.length} Kriterien</p><p class="meta">Top 3: ${s.tarife.slice(0, 3).map(t => esc(`${t.anbieter} ${t.tarif} (${t.bewertung.score})`)).join(' · ')}</p></a>`).join('\n')}
<a class="scard" href="vergleich/"><h2>Direktvergleich als PDF</h2><p>Zwei bis vier Tarife Punkt für Punkt nebeneinander, jede Regelung mit Fundstelle.</p></a>
<a class="scard" href="beste-bedingungen-2027/"><h2>Beste Bedingungen 2027</h2><p>Die ersten drei Plätze je Sparte und was die Tarife von den meisten abhebt.</p></a>
<a class="scard" href="begriffe/"><h2>Klauseln einfach erklärt</h2><p>Was heißt grobe Fahrlässigkeit, Unterversicherung oder Gliedertaxe? Mit Beispiel und Tarifen, die es gut regeln.</p></a>
<a class="scard" href="../lebenslagen/"><h2>Wegweiser nach Lebenslage</h2><p>Kind, Hauskauf oder Berufsstart: welche Sparten dann zählen und auf welche drei Klauseln es ankommt.</p></a>
<a class="scard" href="marktstandard/"><h2>Marktstandard</h2><p>Was hat fast jeder Tarif, was ist selten? Der Anteil der Tarife je Leistung, für jede Sparte ausgezählt.</p></a>
<a class="scard" href="../merkliste/"><h2>Merkliste</h2><p>Tarife merken und sehen, ob sich die Bedingungen geändert haben. Ohne Konto, auf Wunsch per RSS.</p></a>
<a class="scard" href="benchmark/"><h2>Benchmark für Versicherer</h2><p>Wo steht jeder Tarif gegenüber dem Markt, und welche Regelungen fehlen bis zur nächsten Klasse?</p></a>
<a class="scard" href="klauseln/"><h2>Klausel-Finder</h2><p>Wer zahlt Fahrraddiebstahl, Marderschäden oder Schäden bei Demenz? ${klauselFragen().length} konkrete Fragen, beantwortet aus den Bedingungen.</p></a>
<a class="scard" href="../alttarif-check/"><h2>Alttarif-Check</h2><p>Ist der Vertrag von 2015 noch gut? Einige Fragen beantworten und mit heutigen Tarifen vergleichen.</p></a>
<a class="scard" href="einbauen/"><h2>Vergleich zum Einbauen</h2><p>Unsere Ranglisten kostenlos auf der eigenen Website zeigen, zum Beispiel als Makler.</p></a>
<a class="scard" href="../schadenfall/"><h2>Schadenfall-Check</h2><p>Fahrrad weg, Schlüssel verloren, Keller überflutet: welche Versicherung zahlt, was Ihr Tarif dazu sagt und was jetzt zu tun ist.</p></a>
<a class="scard" href="aenderungen/"><h2>Änderungsmelder</h2><p>Welcher Versicherer hat seine Bedingungen geändert? Alte und neue Fassung nebeneinander, Regelung für Regelung.</p></a>
<a class="scard" href="anbieter/"><h2>Anbieter-Score</h2><p>Welcher Versicherer hat über alle Sparten die stärksten Bedingungen?</p><p class="meta">Platz 1: ${esc(daten.anbieter?.[0] ? `${daten.anbieter[0].name} (${daten.anbieter[0].score})` : '–')}</p></a>
<a class="scard" href="../reports/"><h2>Whitepaper zum Download</h2><p>Je Sparte der Bedingungsvergleich als PDF: Rangliste, Marktstandard je Kriterium und Checkliste für die Beratung.</p></a>
<a class="scard" href="report/"><h2>AVB-Report</h2><p>Sieger je Sparte, auffällige Klauseln, Basis gegen Premium und die stärksten Anbieter, monatlich aktualisiert.</p></a>
<a class="scard" href="berater/"><h2>Vertriebshilfen</h2><p>Für Beraterinnen und Berater: Gesprächshilfe je Sparte und Kunden-Check (Bestand gegen Angebot), druckfertig als PDF.</p></a>
<a class="scard" href="siegel/"><h2>Score-Siegel</h2><p>Den Bedingungsscore eines Tarifs auf der eigenen Website zeigen: Tarif wählen, Code kopieren, fertig.</p></a>
<a class="scard" href="datenbank/"><h2>Offene Datenbank</h2><p>Alle Daten frei als JSON-Schnittstelle und über den MCP-Server für KI-Assistenten, Lizenz CC BY 4.0.</p><p class="meta">${de(daten.kennzahlen.tarife)} Tarife · ${de(daten.kennzahlen.erfasste_regelungen)} Regelungen</p></a>
<div class="scard"><h2>Als Nächstes</h2><p>Neu: Kranken-Sparten (Zahnzusatz, Krankenhaus, ambulant, Vollversicherung). Als Nächstes weitere Tarife in allen Kranken-Sparten.</p></div>
</div>
<p class="meta"><a href="datenbank/#top20">Ranglisten: Top 20 je Sparte</a></p>
<h2 id="methode">So bewerten wir</h2>
<p>Jede Sparte hat einen Katalog von rund 30 bis 40 Kriterien in fünf Gruppen. Jedes Kriterium bekommt 0 bis 100 Punkte, gemessen an der besten Regelung im Markt; Referenz für den Marktstandard sind die GDV-Musterbedingungen. Was die Bedingungen nicht eindeutig regeln, gilt als nicht versichert.</p>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Gruppe</th><th scope="col" class="num">Anteil am Score</th></tr></thead><tbody>
${kat0.gruppen.map(g => `<tr><th scope="row">${esc(g.name)}</th><td class="num" data-l="Anteil">${g.anteil} %</td></tr>`).join('\n')}
</tbody></table></div>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Klasse</th><th scope="col">Score</th></tr></thead><tbody>
${kat0.klassen.map((c, i, a) => `<tr><th scope="row"><span class="avb-kl ${KL_CSS[c.name]}">${esc(c.name)}</span></th><td data-l="Score">${i === 0 ? `ab ${c.ab}` : i === a.length - 1 ? `unter ${a[i - 1].ab}` : `${c.ab} bis ${a[i - 1].ab - 1}`}</td></tr>`).join('\n')}
</tbody></table></div>
<p>Erfüllt ein Tarif einen Mindeststandard seiner Sparte nicht (in der Privathaftpflicht etwa mindestens 10 Mio. € Deckungssumme und eine Forderungsausfalldeckung, in der Hausrat ein zumindest teilweiser Verzicht auf Kürzung bei grober Fahrlässigkeit), ist die Klasse höchstens „Solide“. Eine Klasse gibt es erst, wenn mindestens 90 % der gewichteten Kriterien erfasst sind; vorher heißt die Bewertung „vorläufig“. Annahmegrenzen wie Höchstsumme oder höchstes Eintrittsalter stehen meist nicht in den Bedingungen, sondern in den Annahmerichtlinien: Sie zählen in den Score, wenn sie bekannt sind, verhindern aber keine Klasse, wenn sie fehlen.</p>
<p>Wir veröffentlichen keine Bedingungstexte, nur unsere Auswertung, kurze Fundstellen und den Link zum Dokument des Versicherers. Preise, Service und Finanzstärke fließen nicht ein; Solvenz- und Beschwerdequote stehen getrennt daneben. Fehler gefunden? Bitte <a href="korrektur/">hier melden</a>, Korrekturen erscheinen mit Datum im Protokoll.</p>
<p class="meta vfoot">${esc(HINWEIS)} Alle Daten als <a href="../daten/avb.json">JSON</a> (<a href="datenbank/#api">Doku</a>), Kriterien und Gewichte offen im <a href="https://github.com/phoeser/versicherungs-news-kompakt/tree/main/daten/avb">Repository</a>.</p>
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
  const zeile = a => `<tr id="${a.id}"><td class="num" data-l="Rang">${a.rang ?? '–'}</td><th scope="row">${esc(a.name)}<span>${a.tarife} Tarife in ${a.sparten_gesamt} Sparten · <a href="../benchmark/?v=${a.id}">Benchmark</a></span></th><td class="num" data-l="Anbieter-Score"><b>${a.score ?? '–'}</b></td><td data-l="Klasse">${a.klasse ? `<span class="avb-kl ${KL_CSS[a.klasse]}">${esc(a.klasse)}</span>` : `<span class="avb-kl k0">${a.score == null ? 'vorläufig' : 'zu wenig Sparten'}</span>`}</td><td class="num vmute" data-l="Einstieg">${a.einstieg_score ?? '–'}</td>${sp.map(s => `<td class="num vmute" data-l="${esc(s.name)}">${zelle(a, s)}</td>`).join('')}</tr>`;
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

// ---------- Offene AVB-Datenbank (Projektseite mit API- und MCP-Doku) ----------
const TOP_N = 20; // Länge der Ranglisten auf der Datenbank-Seite
const MCP_URL = 'https://mcp.versicherungs-news-kompakt.de/mcp';
const MCP_TOOLS = [
  ['vnk_avb_sparten', 'Überblick: Sparten, Tarifzahl, Gewichte, Klassen und beste Tarife je Sparte'],
  ['vnk_avb_kriterien', 'Kriterienkatalog einer Sparte mit Gruppen, Gewichten und Punkteregeln'],
  ['vnk_avb_tarif', 'Ein Tarif mit Score, Klasse, Rang und jeder Regelung samt Fundstelle'],
  ['vnk_avb_suche', 'Tarife nach Anbieter, Mindestscore, Klasse und erfüllten Kriterien filtern'],
  ['vnk_avb_vergleich', 'Zwei bis vier Tarife Kriterium für Kriterium nebeneinander'],
  ['vnk_avb_rangliste', 'Rangliste einer Sparte, auch nach Gruppe oder Tarifstufe'],
  ['vnk_avb_anbieter', 'Anbieter-Score: Bedingungsstärke je Versicherer über alle Sparten'],
];
function kennzahlen(daten) {
  const T = daten.sparten.flatMap(s => s.tarife);
  let werte = 0, fund = 0;
  for (const t of T) for (const e of Object.values(t.kriterien)) if (e && (e.wert != null || e.entfaellt)) { werte++; if (e.fundstelle) fund++; }
  return {
    tarife: T.length,
    tarife_mit_klasse: T.filter(t => !t.bewertung.vorlaeufig).length,
    gesellschaften: new Set(T.map(t => t.gesellschaft).filter(Boolean)).size,
    anbieter: daten.anbieter.length,
    sparten: daten.sparten.length,
    kriterien: daten.sparten.reduce((p, s) => p + s.kriterien.length, 0),
    erfasste_regelungen: werte,
    regelungen_mit_fundstelle: fund,
    stand: daten.stand,
  };
}
const LIZENZ = { name: 'CC BY 4.0', url: 'https://creativecommons.org/licenses/by/4.0/deed.de', namensnennung: 'Quelle: AVB-Check von Versicherungs News Kompakt (versicherungs-news-kompakt.de/avb/)' };
const datensatz = (daten) => { const k = daten.kennzahlen; return { '@context': 'https://schema.org', '@type': 'Dataset', name: 'Offene AVB-Datenbank: Versicherungsbedingungen mit VNK-Bedingungsscore', alternateName: 'AVB-Check',
  description: `Auswertung der Versicherungsbedingungen (AVB) von ${k.tarife} Tarifen aus ${k.sparten} Sparten in Deutschland: ${k.erfasste_regelungen} erfasste Regelungen nach ${k.kriterien} Kriterien, mit Fundstelle, Bedingungsstand, Punkten und Bedingungsscore von 0 bis 100.`,
  url: `${SITE}/avb/datenbank/`, inLanguage: 'de', isAccessibleForFree: true, license: LIZENZ.url, dateModified: k.stand, spatialCoverage: 'Deutschland',
  keywords: ['Versicherungsbedingungen', 'AVB', 'Versicherungsvergleich', ...daten.sparten.map(s => s.name)],
  creator: { '@type': 'Organization', name: 'Versicherungs News Kompakt', url: `${SITE}/` },
  distribution: [{ '@type': 'DataDownload', encodingFormat: 'application/json', contentUrl: `${SITE}/daten/avb.json` }] }; };
const datenbankSeite = (daten) => {
  const k = daten.kennzahlen, n = x => de(x);
  const t0 = daten.sparten[0].tarife[0];
  const beispiel = JSON.stringify({ id: t0.id, anbieter: t0.anbieter, tarif: t0.tarif, gesellschaft: t0.gesellschaft, stufe: t0.stufe, bewertung: { score: t0.bewertung.score, klasse: t0.bewertung.klasse, vorlaeufig: t0.bewertung.vorlaeufig, abdeckung: t0.bewertung.abdeckung }, rang: t0.rang, rang_von: t0.rang_von, seite: t0.seite, kriterien: { [Object.keys(t0.kriterien)[0]]: Object.values(t0.kriterien)[0] } }, null, 2);
  const js = `const r = await fetch('${SITE}/daten/avb.json');
const db = await r.json();
const phv = db.sparten.find(s => s.id === 'phv');
console.log(phv.tarife.slice(0, 5).map(t => \`\${t.rang}. \${t.anbieter} \${t.tarif}: \${t.bewertung.score}\`));`;
  return kopf('Die offene AVB-Datenbank: Versicherungsbedingungen mit Score, frei per API und MCP – AVB-Check', `Erste offene Datenbank für Versicherungsbedingungen in Deutschland mit Bedingungsscore: ${n(k.tarife)} Tarife, ${k.sparten} Sparten, jede Regelung mit Fundstelle. Frei abrufbar als JSON und über einen MCP-Server.`, 2, `<link rel="canonical" href="${SITE}/avb/datenbank/">\n<script type="application/ld+json">${JSON.stringify(datensatz(daten))}</script>\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Offene Datenbank</p>
<p class="kicker">AVB-Check · Offene Daten · Beta</p>
<h1>Die offene AVB-Datenbank</h1>
<p class="lead">Versicherungsbedingungen entscheiden im Schadenfall, aber kaum jemand liest sie. Wir lesen sie, bewerten jede Regelung nach offenen Kriterien und stellen das Ergebnis frei zur Verfügung: als Website, als JSON-Schnittstelle und über einen MCP-Server für KI-Assistenten. Nach unserer Recherche ist das die erste offene AVB-Datenbank mit Bedingungsscore in Deutschland.</p>
<ul class="stats vstats">
<li><b>${n(k.tarife)}</b><span>Tarife bewertet</span></li>
<li><b>${n(k.gesellschaften)}</b><span>Versicherungsgesellschaften</span></li>
<li><b>${k.sparten}</b><span>Sparten</span></li>
<li><b>${n(k.kriterien)}</b><span>Kriterien</span></li>
<li><b>${n(k.erfasste_regelungen)}</b><span>erfasste Regelungen</span></li>
<li><b>${n(k.tarife_mit_klasse)}</b><span>Tarife mit Klasse</span></li>
</ul>
<p class="meta">Stand ${esc((k.stand || '–').split('-').reverse().join('.'))}. Die Zahlen werden bei jeder Aktualisierung automatisch neu berechnet.</p>
</section>

<h2>Was drin ist</h2>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Sparte</th><th scope="col" class="num">Tarife</th><th scope="col" class="num">mit Klasse</th><th scope="col" class="num">Kriterien</th><th scope="col">Bester Tarif</th><th scope="col">Rangliste</th></tr></thead><tbody>
${daten.sparten.map(s => `<tr><th scope="row"><a href="../${s.id}/">${esc(s.name)}</a></th><td class="num" data-l="Tarife">${s.tarife.length}</td><td class="num" data-l="mit Klasse">${s.tarife.filter(t => !t.bewertung.vorlaeufig).length}</td><td class="num" data-l="Kriterien">${s.kriterien.length}</td><td data-l="Bester Tarif">${s.tarife[0] ? `<a href="../tarif/${s.tarife[0].id}/">${esc(s.tarife[0].anbieter + ' ' + s.tarife[0].tarif)}</a> (${s.tarife[0].bewertung.score})` : '–'}</td><td data-l="Rangliste"><a href="#top-${s.id}">Top ${Math.min(TOP_N, s.tarife.length)}</a></td></tr>`).join('\n')}
</tbody></table></div>
<p>Jeder Tarifeintrag enthält für jedes Kriterium die Regelung, die Punkte, die Fundstelle in den Bedingungen (Paragraf oder Ziffer), den Bedingungsstand und den Link zum Originaldokument des Versicherers. ${n(k.regelungen_mit_fundstelle)} der ${n(k.erfasste_regelungen)} erfassten Regelungen haben eine wörtliche Fundstelle, der Rest einen Hinweis, woher der Wert stammt. Wir bewerten nur aktuelle Tarife im Neugeschäft. Preise, Service und Finanzstärke zählen nicht in den Score.</p>

<p class="meta">Zusammenfassung mit auffälligen Klauseln: <a href="../report/">AVB-Report</a>. Als PDF: <a href="../../reports/">Whitepaper zum Download</a>.</p>
<h2 id="top20">Ranglisten: Top 20 je Sparte</h2>
<p>Die besten Tarife jeder Sparte nach VNK-Bedingungsscore. Zuerst stehen Tarife mit Klasse; vorläufig bewertete Tarife (unter 90 % der Kriterien erfasst) folgen danach und sind markiert. Die vollständige Liste mit Filtern steht jeweils auf der Seite der Sparte.</p>
${daten.sparten.map((s, i) => `<details class="vtop"${i === 0 ? ' open' : ''} id="top-${s.id}"><summary><b>${esc(s.name)}</b> <span class="meta">Top ${Math.min(TOP_N, s.tarife.length)} von ${s.tarife.length}</span></summary>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col" class="num">Rang</th><th scope="col">Tarif</th><th scope="col" class="num">Score</th><th scope="col">Klasse</th></tr></thead><tbody>
${s.tarife.slice(0, TOP_N).map(t => `<tr><td class="num" data-l="Rang">${t.rang}</td><th scope="row"><a href="../tarif/${t.id}/">${esc(t.anbieter + ' ' + t.tarif)}</a></th><td class="num" data-l="Score"><b>${t.bewertung.score ?? '–'}</b></td><td data-l="Klasse">${t.bewertung.klasse ? `<span class="avb-kl ${KL_CSS[t.bewertung.klasse]}">${esc(t.bewertung.klasse)}</span>` : '<span class="avb-kl k0">vorläufig</span>'}</td></tr>`).join('\n')}
</tbody></table></div>
<p class="meta"><a href="../${s.id}/">Alle ${s.tarife.length} Tarife der Sparte ${esc(s.name)}</a> · <a href="../${s.id}/vergleich/">Tarife vergleichen</a></p>
</details>`).join('\n')}

<h2 id="methode">Methode in Kürze</h2>
<p>Jede Sparte hat einen festen Kriterienkatalog in fünf Gruppen: Deckungsumfang, Summen und Grenzen, Ausschlüsse, Kundenfreundlichkeit und Transparenz. Jedes Kriterium bekommt 0 bis 100 Punkte, gemessen an der besten Regelung im Markt; Referenz für den Marktstandard sind die GDV-Musterbedingungen. Was die Bedingungen nicht eindeutig regeln, gilt als nicht versichert. Daraus entsteht der VNK-Bedingungsscore von 0 bis 100 mit den Klassen Top, Stark, Gut, Solide und Basis. Eine Klasse gibt es erst, wenn mindestens 90 % der gewichteten Kriterien erfasst sind. Die ausführliche Methode steht auf der <a href="../#methode">AVB-Check-Startseite</a>, die Kataloge mit allen Gewichten liegen offen im <a href="https://github.com/phoeser/versicherungs-news-kompakt/tree/main/daten/avb">Repository</a>.</p>

<h2 id="api">Offene Schnittstelle (JSON)</h2>
<p>Die gesamte Datenbank ist eine einzige JSON-Datei, ohne Anmeldung und ohne Schlüssel abrufbar:</p>
<pre class="code"><code>GET ${SITE}/daten/avb.json</code></pre>
<p>Die Datei wird von GitHub Pages ausgeliefert und darf auch direkt aus dem Browser anderer Websites geladen werden (CORS offen). Aufbau:</p>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Feld</th><th scope="col">Inhalt</th></tr></thead><tbody>
<tr><th scope="row"><code>stand</code></th><td data-l="Inhalt">Datum der jüngsten Erfassung</td></tr>
<tr><th scope="row"><code>kennzahlen</code></th><td data-l="Inhalt">Zähler wie auf dieser Seite (Tarife, Gesellschaften, Sparten, Kriterien, erfasste Regelungen)</td></tr>
<tr><th scope="row"><code>lizenz</code></th><td data-l="Inhalt">Lizenz und gewünschte Quellenangabe</td></tr>
<tr><th scope="row"><code>sparten[]</code></th><td data-l="Inhalt">je Sparte <code>id</code>, <code>name</code>, <code>katalog_version</code>, <code>gruppen</code> (mit Anteil am Score), <code>klassen</code>, <code>regeln</code>, <code>kriterien</code> (Katalog) und <code>tarife</code></td></tr>
<tr><th scope="row"><code>sparten[].tarife[]</code></th><td data-l="Inhalt"><code>id</code>, <code>anbieter</code>, <code>tarif</code>, <code>gesellschaft</code>, <code>stufe</code>, <code>bewertung</code> (score, klasse, vorlaeufig, abdeckung, Gruppenwerte), <code>rang</code>, <code>rang_von</code>, <code>seite</code>, <code>quelle</code> (Dokument, Stand, Link) und <code>kriterien</code></td></tr>
<tr><th scope="row"><code>…kriterien.&lt;id&gt;</code></th><td data-l="Inhalt"><code>wert</code> (Zahl, ja/nein oder Stufe; <code>null</code> = noch nicht erfasst), <code>fundstelle</code>, <code>hinweis</code>, bei Bedarf <code>entfaellt</code></td></tr>
<tr><th scope="row"><code>anbieter[]</code></th><td data-l="Inhalt">Anbieter-Score je Versicherer: <code>rang</code>, <code>score</code>, <code>klasse</code>, <code>einstieg_score</code>, <code>sparten</code> mit Spitzen- und Einstiegstarif</td></tr>
</tbody></table></div>
<p>Beispiel für einen Tarifeintrag (gekürzt):</p>
<pre class="code"><code>${esc(beispiel)}</code></pre>
<p>Beispiel in JavaScript:</p>
<pre class="code"><code>${esc(js)}</code></pre>

<h2 id="mcp">MCP-Server für KI-Assistenten</h2>
<p>Über das Model Context Protocol (MCP) können KI-Assistenten wie Claude die Datenbank direkt abfragen, etwa „Welche Hausrat-Tarife ersetzen Fahrraddiebstahl rund um die Uhr?“ oder „Vergleiche HUK Classic und ADAC Exklusiv in der Privathaftpflicht“. Der Server ist öffentlich, nur lesend und braucht keine Anmeldung.</p>
<pre class="code"><code>${MCP_URL}</code></pre>
<ul>
<li><b>Claude.ai und Claude Desktop:</b> Einstellungen › Konnektoren › Eigenen Konnektor hinzufügen › URL oben eintragen.</li>
<li><b>Claude Code:</b> <code>/plugin marketplace add phoeser/versicherungs-news-kompakt-plugin</code>, danach <code>/plugin install versicherungs-news-kompakt@versicherungs-news-kompakt</code>.</li>
<li><b>Gemini CLI:</b> <code>gemini extensions install https://github.com/phoeser/versicherungs-news-kompakt-plugin</code></li>
<li><b>Andere MCP-Clients:</b> Streamable-HTTP-Transport mit der URL oben.</li>
</ul>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Werkzeug</th><th scope="col">Wofür</th></tr></thead><tbody>
${MCP_TOOLS.map(([a, b]) => `<tr><th scope="row"><code>${a}</code></th><td data-l="Wofür">${esc(b)}</td></tr>`).join('\n')}
</tbody></table></div>
<p class="meta">Derselbe Server liefert auch die Versicherer-Datenbank (Kennzahlen, Solvenz, Beschwerden, Ranglisten). Plugin und Doku: <a href="https://github.com/phoeser/versicherungs-news-kompakt-plugin">GitHub</a>. Verzeichniseintrag: <a href="https://glama.ai/mcp/connectors/de.versicherungs-news-kompakt/versicherer-datenbank">Glama</a>.</p>

<h2 id="lizenz">Lizenz und Quellenangabe</h2>
<p>Unsere Auswertungen (Scores, Klassen, Ranglisten, erfasste Werte und Kriterienkataloge) stehen unter der Lizenz <a href="${LIZENZ.url}">${LIZENZ.name}</a>. Sie dürfen sie für eigene Vergleiche, Artikel, Studien, Apps und Beratungstools nutzen, auch gewerblich, wenn Sie die Quelle nennen:</p>
<pre class="code"><code>${esc(LIZENZ.namensnennung)}</code></pre>
<p>Die Bedingungstexte selbst gehören den Versicherern. Wir veröffentlichen sie nicht, sondern verlinken das Originaldokument und zitieren nur kurze Fundstellen. Die Daten sind Information und keine Versicherungsberatung; maßgeblich ist immer das Bedingungswerk des Versicherers in der vereinbarten Fassung.</p>

<h2>Mitmachen und Fehler melden</h2>
<p>Die Datenbank wächst laufend, Sparte für Sparte. Sie haben eine Regelung gefunden, die wir falsch erfasst haben, oder kennen aktuelle Bedingungen eines Tarifs, der noch fehlt? Schreiben Sie uns über das <a href="../../impressum/">Impressum</a>. Korrekturen erscheinen mit Datum, die Änderungen sind im <a href="https://github.com/phoeser/versicherungs-news-kompakt/commits/main/daten/avb">Repository</a> nachvollziehbar.</p>
<p class="meta vfoot">${esc(HINWEIS)}</p>
</main>
${fuss(2)}</body></html>
`;
};

// ---------- AVB-Report (automatisch aus den Daten) ----------
const MIN_AUFF = 8; // mindestens so viele Tarife mit Klasse und Wert, damit eine Klausel als auffällig gilt
function auffaellig(daten) {
  const staerken = [], ausreisser = [];
  for (const s of daten.sparten) {
    const T = s.tarife.filter(t => !t.bewertung.vorlaeufig);
    for (const k of s.kriterien) {
      if (k.typ !== 'janein' || k.gruppe === 'transparenz') continue;
      const mit = T.filter(t => t.kriterien[k.id] && t.kriterien[k.id].wert != null && !t.kriterien[k.id].entfaellt);
      if (mit.length < MIN_AUFF) continue;
      const ja = mit.filter(t => t.kriterien[k.id].wert === true), nein = mit.filter(t => t.kriterien[k.id].wert === false);
      const eintrag = (L) => ({ sparte: s.id, sparte_name: s.name, kriterium: k.id, frage: k.frage, gewicht: k.gewicht, von: mit.length, tarife: L.map(t => ({ id: t.id, anbieter: t.anbieter, tarif: t.tarif, score: t.bewertung.score, fundstelle: t.kriterien[k.id].fundstelle || null, hinweis: t.kriterien[k.id].hinweis || null, seite: t.seite })) });
      if (ja.length >= 1 && ja.length <= 2) staerken.push({ ...eintrag(ja), anzahl: ja.length });
      if (nein.length >= 1 && nein.length <= 2 && ja.length >= MIN_AUFF - 2) ausreisser.push({ ...eintrag(nein), anzahl: nein.length });
    }
  }
  const sort = (a, b) => b.gewicht - a.gewicht || b.von - a.von;
  return { min_tarife: MIN_AUFF, staerken: staerken.sort(sort), ausreisser: ausreisser.sort(sort) };
}
function spannen(daten) {
  const L = [];
  for (const s of daten.sparten) {
    const by = new Map();
    for (const t of s.tarife) { if (t.bewertung.vorlaeufig) continue; if (!by.has(t.anbieter)) by.set(t.anbieter, []); by.get(t.anbieter).push(t); }
    for (const [a, T] of by) {
      if (T.length < 2) continue;
      T.sort((p, q) => p.bewertung.score - q.bewertung.score);
      const lo = T[0], hi = T.at(-1);
      L.push({ sparte: s.name, anbieter: a, basis: lo, top: hi, abstand: hi.bewertung.score - lo.bewertung.score });
    }
  }
  return L.sort((a, b) => b.abstand - a.abstand);
}
const MONATE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];
const reportSeite = (daten) => {
  const k = daten.kennzahlen, n = x => de(x), A = daten.auffaellig;
  const [jj, mm] = (k.stand || '2026-12').split('-');
  const monat = `${MONATE[+mm - 1]} ${jj}`;
  const mw = arr => arr.length ? Math.round(arr.reduce((p, q) => p + q, 0) / arr.length) : null;
  const spRows = daten.sparten.map(s => { const T = s.tarife.filter(t => !t.bewertung.vorlaeufig); return { s, T, avg: mw(T.map(t => t.bewertung.score)) }; });
  const fertig = spRows.filter(r => r.T.length >= 3).sort((a, b) => b.avg - a.avg);
  const offen = spRows.filter(r => r.T.length < 3);
  const tl = t => `<a href="../tarif/${t.id}/">${esc(t.anbieter + ' ' + t.tarif)}</a> (${t.score ?? t.bewertung?.score})`;
  const kl = (x) => `<li><b>${esc(x.sparte_name)}:</b> ${esc(x.frage)} – ${x.tarife.map(t => `<a href="../tarif/${t.id}/">${esc(t.anbieter + ' ' + t.tarif)}</a>${t.fundstelle ? ` (${esc(t.fundstelle)})` : ''}${t.hinweis ? `: ${esc(t.hinweis)}` : ''}`).join('; ')} <span class="meta">${x.anzahl} von ${x.von} Tarifen mit Klasse</span></li>`;
  const sp = spannen(daten).slice(0, 8);
  const anb = daten.anbieter.filter(a => a.gewertet).slice(0, 10);
  return kopf(`AVB-Report ${monat}: Versicherungsbedingungen im Marktvergleich – AVB-Check`, `Der monatliche AVB-Report: ${n(k.tarife)} Tarife in ${k.sparten} Sparten, Sieger je Sparte, auffällige Klauseln, Basis gegen Premium und die stärksten Anbieter.`, 2, `<link rel="canonical" href="${SITE}/avb/report/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › AVB-Report</p>
<p class="kicker">AVB-Report · ${esc(monat)}</p>
<h1>AVB-Report ${esc(monat)}</h1>
<p class="lead">Was steht in den Bedingungen der Versicherer, und wo liegen die Unterschiede? Der Report fasst die offene AVB-Datenbank zusammen. Alle Zahlen entstehen automatisch aus den erfassten Regelungen, jede mit Fundstelle im Bedingungswerk.</p>
<ul class="stats vstats"><li><b>${n(k.tarife)}</b><span>Tarife</span></li><li><b>${n(k.gesellschaften)}</b><span>Gesellschaften</span></li><li><b>${k.sparten}</b><span>Sparten</span></li><li><b>${n(k.tarife_mit_klasse)}</b><span>mit Klasse</span></li><li><b>${n(k.erfasste_regelungen)}</b><span>Regelungen</span></li></ul>
<p class="meta">Datenstand ${esc((k.stand || '').split('-').reverse().join('.'))}</p>
</section>

<h2>Die Sieger je Sparte</h2>
<p>Sparten mit mindestens drei vollständig bewerteten Tarifen, sortiert nach dem durchschnittlichen Score.</p>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Sparte</th><th scope="col" class="num">Tarife mit Klasse</th><th scope="col" class="num">Ø Score</th><th scope="col">Platz 1</th><th scope="col">Platz 2</th><th scope="col">Platz 3</th></tr></thead><tbody>
${fertig.map(r => `<tr><th scope="row"><a href="../${r.s.id}/">${esc(r.s.name)}</a></th><td class="num" data-l="Tarife mit Klasse">${r.T.length} von ${r.s.tarife.length}</td><td class="num" data-l="Ø Score">${r.avg}</td>${[0, 1, 2].map(i => `<td data-l="Platz ${i + 1}">${r.T[i] ? tl(r.T[i]) : '–'}</td>`).join('')}</tr>`).join('\n')}
</tbody></table></div>
${offen.length ? `<p class="meta">Noch zu wenige vollständig bewertete Tarife: ${offen.map(r => `${esc(r.s.name)} (${r.T.length} von ${r.s.tarife.length})`).join(', ')}.</p>` : ''}

<h2 id="klauseln">Auffällige Klauseln</h2>
<h3>Seltene Stärken</h3>
<p>Leistungen, die nur ein oder zwei von mindestens ${A.min_tarife} vollständig bewerteten Tarifen einer Sparte bieten.</p>
<ul class="vq">${A.staerken.slice(0, 12).map(kl).join('\n')}</ul>
<h3>Ausreißer nach unten</h3>
<p>Regelungen, die fast alle Tarife einer Sparte bieten, nur ein oder zwei nicht.</p>
<ul class="vq">${A.ausreisser.slice(0, 15).map(kl).join('\n')}</ul>

<h2 id="stufen">Basis oder Premium: der Unterschied im selben Haus</h2>
<p>Der größte Unterschied liegt oft nicht zwischen den Versicherern, sondern zwischen den Tarifstufen eines Versicherers.</p>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Anbieter</th><th scope="col">Sparte</th><th scope="col">Einstiegstarif</th><th scope="col">Top-Tarif</th><th scope="col" class="num">Abstand</th></tr></thead><tbody>
${sp.map(x => `<tr><th scope="row">${esc(x.anbieter)}</th><td data-l="Sparte">${esc(x.sparte)}</td><td data-l="Einstieg">${tl(x.basis)}</td><td data-l="Top">${tl(x.top)}</td><td class="num" data-l="Abstand"><b>${x.abstand}</b></td></tr>`).join('\n')}
</tbody></table></div>

<h2>Die stärksten Anbieter</h2>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col" class="num">Rang</th><th scope="col">Anbieter</th><th scope="col" class="num">Score</th><th scope="col">Klasse</th><th scope="col" class="num">Sparten</th></tr></thead><tbody>
${anb.map(a => `<tr><td class="num" data-l="Rang">${a.rang}</td><th scope="row"><a href="../anbieter/#${a.id}">${esc(a.name)}</a></th><td class="num" data-l="Score"><b>${a.score}</b></td><td data-l="Klasse"><span class="avb-kl ${KL_CSS[a.klasse]}">${esc(a.klasse)}</span></td><td class="num" data-l="Sparten">${a.sparten_gewertet}</td></tr>`).join('\n')}
</tbody></table></div>
<p class="meta">Anbieter mit nur zwei gewerteten Sparten können durch wenige starke Tarife weit oben stehen. Methode: <a href="../anbieter/">Anbieter-Score</a>.</p>

<h2>Daten und Methode</h2>
<p>Alle Werte stammen aus der <a href="../datenbank/">offenen AVB-Datenbank</a> (JSON und MCP-Server, Lizenz CC BY 4.0). Zitieren mit: ${esc(LIZENZ.namensnennung)}. Methode und Gewichte: <a href="../#methode">AVB-Check</a>.</p>
<p class="meta vfoot">${esc(HINWEIS)}</p>
</main>
${fuss(2)}</body></html>
`;
};

// ---------- Lauf ----------
const daten = { titel: 'AVB-Check – VNK-Bedingungsscore', stand: null, hinweis: HINWEIS, methode: `${SITE}/avb/#methode`, sparten: [] };
if (existsSync(ROOT + 'avb')) rmSync(ROOT + 'avb', { recursive: true });
const TARIFSEITEN = [];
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
    if (t.gesellschaft !== null && !GES[t.gesellschaft]) throw new Error(`${t.id}: Gesellschaft ${t.gesellschaft} unbekannt`);
    return { ...t, bewertung: bewerte(kat, t) };
  }).sort((a, b) => (a.bewertung.vorlaeufig - b.bewertung.vorlaeufig) || (b.bewertung.score ?? -1) - (a.bewertung.score ?? -1)); // Tarife mit Klasse zuerst, vorläufige danach
  tarife.forEach((t, i) => { t.rang = i + 1; t.rang_von = tarife.length; t.seite = `${SITE}/avb/tarif/${t.id}/`; });
  daten.stand = [daten.stand, T.stand].filter(Boolean).sort().at(-1);
  daten.sparten.push({ id: sp, name: kat.name, katalog_version: kat.version, beschreibung: kat.beschreibung, gruppen: kat.gruppen, klassen: kat.klassen, regeln: kat.regeln, kriterien: kat.kriterien, seite: `${SITE}/avb/${sp}/`, tarife });
  schreib(`avb/${sp}/index.html`, spartenSeite(sp, kat, tarife));
  schreib(`avb/${sp}/vergleich/index.html`, vergleichSeite(sp, kat));
  for (const t of tarife) TARIFSEITEN.push([sp, kat, t, tarife]); // geschrieben nach der Schleife, damit Querverweise über alle Sparten gehen
  console.log(`${kat.name}: ${tarife.length} Tarife`, tarife.map(t => `${t.id}=${t.bewertung.score}${t.bewertung.klasse ? '/' + t.bewertung.klasse : ''} (${t.bewertung.abdeckung}%)`).join(', '));
}
{ const alle = TARIFSEITEN.map(x => ({ ...x[2], sparteName: x[1].name }));
  for (const [sp, kat, t, tarife] of TARIFSEITEN) schreib(`avb/tarif/${t.id}/index.html`, tarifSeite(sp, kat, t, tarife, alle)); }
daten.anbieter = anbieterScores(daten);
daten.anbieter_methode = ANB_METHODE;
daten.kennzahlen = kennzahlen(daten);
daten.lizenz = LIZENZ;
daten.auffaellig = auffaellig(daten);
schreib('avb/report/index.html', reportSeite(daten));
schreib('avb/datenbank/index.html', datenbankSeite(daten));
schreib('avb/anbieter/index.html', anbieterSeite(daten));
schreib('avb/index.html', startSeite(daten));
console.log('Anbieter-Score:', daten.anbieter.filter(a => a.gewertet).map(a => `${a.rang}. ${a.name} ${a.score}/${a.klasse} (${a.sparten_gewertet})`).join(', '));
schreib('avb/vergleich/index.html', vergleichStart(daten));
schreib('avb/tarif.js', readFileSync(ROOT + 'tools/tarif-client.js', 'utf8'));
schreib('avb/avb.js', readFileSync(ROOT + 'tools/avb-client.js', 'utf8'));
schreib('daten/avb.json', JSON.stringify(daten));
await import('./build-berater.mjs'); // Vertriebshilfen für Berater aus daten/avb.json
await import('./build-klauseln.mjs'); // Klausel-Finder und Score-Siegel aus daten/avb.json
await import('./build-einbau.mjs'); // Ranglisten für fremde Websites
await import('./build-alttarif.mjs'); // Alttarif-Check aus daten/avb/alttarif.json
await import('./build-schadenfall.mjs'); // Schadenfall-Check aus daten/avb.json
await import('./build-auswertung.mjs'); // Beste Bedingungen <Jahr> aus daten/avb/auswertung-<jahr>.json
await import('./build-korrektur.mjs'); // Korrekturweg und Protokoll aus daten/avb/korrekturen.json
await import('./build-aenderungen.mjs'); // Änderungsmelder aus daten/avb/fassungen.json
await import('./build-marktstandard.mjs'); // Anteil der Tarife je Leistung
await import('./build-begriffe.mjs'); // Klauseln einfach erklärt aus daten/avb/begriffe.json
await import('./build-lebenslagen.mjs'); // Wegweiser aus daten/lebenslagen.json
await import('./build-benchmark.mjs'); // Benchmark je Versicherer, Merkliste und RSS je Tarif
