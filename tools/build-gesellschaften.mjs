// Baut die Seiten der Einzelgesellschaften aus daten/gesellschaften.json:
//   versicherer/gesellschaften/index.html      alle Gesellschaften mit Suche und Filtern
//   versicherer/gesellschaft/<id>/index.html   eine Seite je Gesellschaft
//   versicherer/sparten/<key>/index.html       Kennzahlenvergleich je Sparte
// Wird von tools/build-versicherer.mjs aufgerufen (nach dem Leeren von versicherer/).
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { esc, de, datum, SITE, kopf, fuss, SORT_JS } from './seite.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const db = JSON.parse(readFileSync(join(root, 'daten/gesellschaften.json'), 'utf8'));
const GDV = JSON.parse(readFileSync(join(root, 'daten/gdv.json'), 'utf8'));
const GDV_SPARTE = s => s.typ === 'leben' ? 'leben' : s.typ === 'kranken' ? 'kranken' : s.typ === 'schaden_unfall' ? 'sach'
  : /^kfz/.test(s.zweig || '') ? 'kfz' : s.zweig === 'rechtsschutz' ? 'rechtsschutz'
  : ['haftpflicht', 'unfall', 'wohngebaeude', 'hausrat', 'feuer', 'sonstige_sach', 'feuer_sach', 'unfall_kranken'].includes(s.zweig) ? 'sach' : null;
const vertriebswege = s => {
  const k = GDV_SPARTE(s); if (!k) return '';
  const V = GDV.vertriebswege, sp = V.sparten[k], a = sp[V.jahr], b = sp[V.vorjahr];
  const pz = x => `${x.toLocaleString('de-DE', { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %`;
  return `<h2 id="vertrieb">Vertriebswege im Markt</h2>
<p class="vmute">Anteile am Neugeschäft ${V.jahr} in der Sparte ${esc(sp.name)}, alle Versicherer zusammen. Werte je Gesellschaft veröffentlicht der GDV nicht.</p>
<div class="scard">${V.wege.map((w, i) => `<div class="bar vbar">${esc(V.wege_text[w])}<i><em style="width:${a[i]}%"></em></i><span class="vw">${pz(a[i])} <small class="vmute">(${V.vorjahr}: ${pz(b[i])})</small></span></div>`).join('\n')}
<p class="meta vnote">Quelle: <a href="${esc(GDV.quelle.url)}">${esc(GDV.quelle.titel)}</a>.</p></div>`;
};
const gruppen = JSON.parse(readFileSync(join(root, 'daten/versicherer.json'), 'utf8')).versicherer;
const GR = Object.fromEntries(gruppen.map(g => [g.id, g]));
const T = db.typen, Z = db.zweige, D = db.definitionen, M = db.markt, Q = db.quellen;
const J = '2025', VJ = '2024';
const stand = datum(db.stand);
const OFFEN = '<span class="offen">offen</span>';

// ---------- Formatierung ----------
const mio = v => v == null ? null : v >= 1000 ? `${de(v / 1000, 2)} Mrd. €` : v >= 1 ? `${de(v, 1)} Mio. €` : `${de(v * 1000, 0)} Tsd. €`;
const proz = v => v == null ? null : `${de(v, 1)} %`;
const plus = v => v == null ? null : `${v > 0 ? '+' : ''}${de(v, 1)} %`;
const stk = v => v == null ? null : v >= 1e6 ? `${de(v / 1e6, 2)} Mio.` : de(v, 0);
const tsd = v => v == null ? null : v >= 1000 ? `${de(v / 1000, 2)} Mio.` : `${de(v, 0)} Tsd.`;
const eur = v => v == null ? null : `${de(v, 0)} €`;
const pp = v => v == null ? null : `${de(v, 2)}`;

// ---------- Zeitreihe 2021–2025 ----------
const ZR_J = ['2021', '2022', '2023', '2024', '2025'];
const ZR_ZEILEN = {
  alle: [['verd_bbe', 'Verdiente Brutto-Beiträge', mio], ['kapitalanlagen', 'Kapitalanlagen', mio], ['nettoverzinsung', 'Nettoverzinsung', proz]],
  schaden_unfall: [['combined_ratio_brutto', 'Combined Ratio brutto', proz], ['schadenquote_brutto', 'Schadenquote brutto', proz], ['kostenquote_brutto', 'Kostenquote brutto', proz]],
  leben: [['stornoquote', 'Stornoquote', proz], ['abschlusskostenquote', 'Abschlusskostenquote', proz], ['verwaltungskostenquote', 'Verwaltungskostenquote', proz], ['neugeschaeft_vs', 'Neugeschäft (Versicherungssumme)', mio], ['bestand_vs', 'Bestand (Versicherungssumme)', mio]],
  kranken: [['versicherte_personen', 'Versicherte Personen', stk], ['leistungsquote', 'Leistungsquote', proz], ['abschlusskostenquote', 'Abschlusskostenquote', proz], ['verwaltungskostenquote', 'Verwaltungskostenquote', proz]],
  pensionskasse: [['bilanzsumme', 'Bilanzsumme', mio], ['anwaerter', 'Anwärter', stk], ['rentner', 'Rentner', stk]],
};
ZR_ZEILEN.pensionsfonds = ZR_ZEILEN.pensionskasse;
// Zweite Grafik je Art: [Schlüssel, Bezeichnung, besser]
const ZR_LINIE = { schaden_unfall: ['combined_ratio_brutto', 'Combined Ratio brutto', 'tief'], leben: ['stornoquote', 'Stornoquote', 'tief'], kranken: ['versicherte_personen', 'Versicherte Personen'], pensionskasse: ['bilanzsumme', 'Bilanzsumme'], pensionsfonds: ['bilanzsumme', 'Bilanzsumme'] };
const kurzZahl = v => v >= 1e6 ? `${de(v / 1e6, 1)} Mio.` : v >= 1000 ? de(v / 1000, 1) + ' Mrd.' : de(v, v >= 100 ? 0 : 1);

// Säulen: eine Reihe, keine Legende, Werte am ersten und letzten Balken, Tooltip über <title>
function saeulen(werte, titel, fmt) {
  const W = 320, H = 150, L = 8, R = 8, T = 22, B = 24, n = ZR_J.length, bw = 30, gap = (W - L - R - n * bw) / (n - 1);
  const max = Math.max(...werte.filter(v => v != null)) || 1;
  const y = v => T + (H - T - B) * (1 - v / max);
  const idx = werte.map((v, i) => v != null ? i : -1).filter(i => i >= 0), erst = idx[0], letzt = idx[idx.length - 1];
  const bars = werte.map((v, i) => {
    const x = L + i * (bw + gap), lbl = `<text class="zr-ax" x="${x + bw / 2}" y="${H - 6}" text-anchor="middle">${ZR_J[i]}</text>`;
    if (v == null) return lbl + `<text class="zr-ax" x="${x + bw / 2}" y="${H - B - 4}" text-anchor="middle">–</text>`;
    const top = y(v), h = Math.max(H - B - top, 1), r = Math.min(4, h);
    return `<g class="zr-hit"><title>${ZR_J[i]}: ${esc(fmt(v))}</title><rect x="${x - gap / 2}" y="${T - 4}" width="${bw + gap}" height="${H - B - T + 4}" fill="transparent"/>`
      + `<path class="zr-bar" d="M${x},${H - B}V${top + r}Q${x},${top} ${x + r},${top}H${x + bw - r}Q${x + bw},${top} ${x + bw},${top + r}V${H - B}Z"/></g>`
      + ((i === erst || i === letzt) ? `<text class="zr-val" x="${x + bw / 2}" y="${top - 6}" text-anchor="middle">${esc(kurzZahl(v))}</text>` : '') + lbl;
  }).join('');
  return `<figure class="zr-fig"><figcaption>${esc(titel)}</figcaption><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(titel)}: ${werte.map((v, i) => `${ZR_J[i]} ${v == null ? 'keine Angabe' : fmt(v)}`).join(', ')}"><line class="zr-base" x1="${L}" x2="${W - R}" y1="${H - B}" y2="${H - B}"/>${bars}</svg></figure>`;
}

// Linie Gesellschaft (Akzent) und optional Markt (grau), Endbeschriftung + kleine Legende
function linien(eig, markt, titel, fmt, name) {
  const W = 320, H = 150, L = 8, R = 62, T = 14, B = 24, n = ZR_J.length;
  const alle = [...eig, ...(markt || [])].filter(v => v != null);
  if (alle.length < 2) return '';
  let lo = Math.min(...alle), hi = Math.max(...alle); const pad = (hi - lo) * 0.12 || Math.abs(hi) * 0.05 || 1; lo -= pad; hi += pad;
  const x = i => L + i * (W - L - R) / (n - 1), y = v => T + (H - T - B) * (1 - (v - lo) / (hi - lo));
  const pfad = w => { let d = '', auf = false; w.forEach((v, i) => { if (v == null) { auf = false; return; } d += `${auf ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`; auf = true; }); return d; };
  const punkte = (w, k) => w.map((v, i) => v == null ? '' : `<g class="zr-hit"><title>${ZR_J[i]}, ${k}: ${esc(fmt(v))}</title><circle cx="${x(i)}" cy="${y(v)}" r="12" fill="transparent"/><circle class="${k === 'Markt' ? 'zr-pm' : 'zr-p'}" cx="${x(i)}" cy="${y(v)}" r="4"/></g>`).join('');
  const ende = (w, k, cls) => { const i = w.map((v, j) => v != null ? j : -1).filter(j => j >= 0).pop(); return i == null ? null : { y: y(w[i]), t: `<text class="${cls}" x="${x(i) + 8}" y="__Y__">${esc(kurzZahl(w[i]))}</text>`, k }; };
  const e1 = ende(eig, name, 'zr-val'), e2 = markt ? ende(markt, 'Markt', 'zr-valm') : null;
  if (e1 && e2 && Math.abs(e1.y - e2.y) < 14) { const m = (e1.y + e2.y) / 2, o = e1.y <= e2.y ? -1 : 1; e1.y = m + o * 7; e2.y = m - o * 7; }
  const lab = [e1, e2].filter(Boolean).map(e => e.t.replace('__Y__', (e.y + 4).toFixed(1))).join('');
  const achse = ZR_J.map((j, i) => `<text class="zr-ax" x="${x(i)}" y="${H - 6}" text-anchor="middle">${j}</text>`).join('');
  const leg = markt ? `<span class="zr-leg"><i class="zr-li"></i>${esc(name)} <i class="zr-lim"></i>Markt</span>` : '';
  return `<figure class="zr-fig"><figcaption>${esc(titel)}${leg}</figcaption><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(titel)}: ${eig.map((v, i) => `${ZR_J[i]} ${v == null ? 'keine Angabe' : fmt(v)}`).join(', ')}"><line class="zr-base" x1="${L}" x2="${W - R}" y1="${H - B}" y2="${H - B}"/>${achse}`
    + (markt ? `<path class="zr-lm" d="${pfad(markt)}"/>${punkte(markt, 'Markt')}` : '') + `<path class="zr-l" d="${pfad(eig)}"/>${punkte(eig, name)}${lab}</svg></figure>`;
}

function zeitreihe(g) {
  const zr = g.zeitreihe; if (!zr) return '';
  const mz = M.zeitreihe?.[g.typ] || {};
  const reihe = k => ZR_J.map(j => zr[j]?.[k] ?? null);
  const zeilen = [...ZR_ZEILEN.alle, ...(ZR_ZEILEN[g.typ] || [])].filter(([k]) => ZR_J.some(j => zr[j]?.[k] != null));
  const kurzname = g.name.length > 18 ? g.name.split(/\s+/)[0] : g.name;
  const li = ZR_LINIE[g.typ];
  const quote = li && /quote|ratio/.test(li[0]);
  const grafik = saeulen(reihe('verd_bbe'), 'Verdiente Brutto-Beiträge', mio)
    + (li ? linien(reihe(li[0]), quote ? ZR_J.map(j => mz[j]?.[li[0]] ?? null) : null, li[1], quote ? proz : (li[0] === 'bilanzsumme' ? mio : stk), kurzname) : '');
  const kopfz = ZR_J.map(j => `<th scope="col" class="num">${j}</th>`).join('');
  const rows = zeilen.map(([k, l, f]) => `<tr><th scope="row"${defn(k)}>${esc(l)}</th>${ZR_J.map(j => `<td class="num" data-l="${j}">${zr[j]?.[k] != null ? esc(f(zr[j][k])) : '–'}</td>`).join('')}</tr>`).join('');
  const zz = g.zeitreihe_zweige || {};
  const zwz = ZWEIG_REIHE.filter(z => zz[z]).map(z => `<tr><th scope="row"><a href="../../sparten/${SEITE_ZWEIG[z]}/">${esc(Z[z])}</a></th>${ZR_J.map(j => `<td class="num" data-l="${j}">${zz[z][j]?.cr != null ? esc(proz(zz[z][j].cr)) : '–'}</td>`).join('')}</tr>`).join('');
  const luecke = ZR_J.filter(j => !zr[j]);
  return `<h2 id="entwicklung">Entwicklung ${ZR_J[0]} bis ${ZR_J[4]}</h2>
<div class="zr-grid">${grafik}</div>
<div class="vtab-wrap"><table class="vtab gtab zr-tab"><thead><tr><th scope="col">Kennzahl</th>${kopfz}</tr></thead><tbody>${rows}</tbody></table></div>
${zwz ? `<h3>Combined Ratio je Sparte ${ZR_J[0]} bis ${ZR_J[4]}</h3><div class="vtab-wrap"><table class="vtab gtab zr-tab"><thead><tr><th scope="col">Sparte</th>${kopfz}</tr></thead><tbody>${zwz}</tbody></table></div>` : ''}
<p class="meta vnote">Quelle: BaFin-Erstversicherungsstatistik der Jahre ${ZR_J[0]} bis ${ZR_J[4]} (Tabellen 010 und Ausgewählte Kennzahlen), Werte ${ZR_J[4]} vorläufig.${luecke.length ? ` Für ${luecke.join(', ')} führt die BaFin-Statistik die Gesellschaft nicht unter diesem Namen (Gründung, Umbenennung oder Fusion).` : ''}${quote ? ' Grau: Durchschnitt aller Gesellschaften dieser Art laut BaFin.' : ''}</p>`;
}

// Kennzahlen je Typ: [Schlüssel, Bezeichnung, Formatierer, besser = 'hoch'|'tief'|null]
const KZ = {
  schaden_unfall: [
    ['verd_bbe', 'Verdiente Brutto-Beiträge', mio], ['verd_nbe', 'Verdiente Netto-Beiträge', mio],
    ['combined_ratio_brutto', 'Combined Ratio brutto', proz, 'tief'], ['combined_ratio_netto', 'Combined Ratio netto', proz, 'tief'],
    ['schadenquote_brutto', 'Schadenquote brutto', proz, 'tief'], ['schadenquote_netto', 'Schadenquote netto', proz, 'tief'],
    ['kostenquote_brutto', 'Kostenquote brutto', proz, 'tief'], ['kostenquote_netto', 'Kostenquote netto', proz, 'tief'],
    ['schadenrueckstellungsquote_brutto', 'Schadenrückstellungsquote brutto', proz],
    ['vt_ergebnis_vor_schwr', 'Vt. Nettoergebnis vor Schwankungsrückstellung', proz, 'hoch'], ['vt_ergebnis_nach_schwr', 'Vt. Nettoergebnis nach Schwankungsrückstellung', proz, 'hoch'],
    ['kapitalanlagen', 'Kapitalanlagen', mio], ['lfd_verzinsung', 'Laufende Verzinsung', proz, 'hoch'], ['nettoverzinsung', 'Nettoverzinsung', proz, 'hoch'],
    ['jahresergebnis_quote', 'Jahresergebnis in % der Netto-Beiträge', proz, 'hoch'],
  ],
  leben: [
    ['verd_bbe', 'Verdiente Brutto-Beiträge', mio], ['neugeschaeft_vs', 'Neugeschäft (Versicherungssumme)', mio], ['bestand_vs', 'Bestand (Versicherungssumme)', mio],
    ['stornoquote', 'Stornoquote', proz, 'tief'], ['abschlusskostenquote', 'Abschlusskostenquote', proz, 'tief'], ['verwaltungskostenquote', 'Verwaltungskostenquote', proz, 'tief'],
    ['kapitalanlagen', 'Kapitalanlagen', mio], ['lfd_verzinsung', 'Laufende Verzinsung', proz, 'hoch'], ['nettoverzinsung', 'Nettoverzinsung', proz, 'hoch'],
    ['rfb_zufuehrungsquote', 'Zuführung zur RfB in % der Beiträge', proz, 'hoch'], ['jahresergebnis_quote', 'Jahresergebnis in % der Beiträge', proz],
  ],
  kranken: [
    ['verd_bbe', 'Verdiente Brutto-Beiträge', mio], ['versicherte_personen', 'Versicherte Personen', stk],
    ['leistungsquote', 'Leistungsquote (Aufwand für Versicherungsfälle)', proz], ['abschlusskostenquote', 'Abschlusskostenquote', proz, 'tief'],
    ['verwaltungskostenquote', 'Verwaltungskostenquote', proz, 'tief'], ['bre_erfolgsabhaengig', 'Erfolgsabhängige Beitragsrückerstattung', proz],
    ['bre_erfolgsunabhaengig', 'Erfolgsunabhängige Beitragsrückerstattung', proz], ['rfb_entnahmequote', 'Beiträge aus der RfB', proz],
    ['kapitalanlagen', 'Kapitalanlagen', mio], ['lfd_verzinsung', 'Laufende Verzinsung', proz, 'hoch'], ['nettoverzinsung', 'Nettoverzinsung', proz, 'hoch'],
    ['jahresergebnis_quote', 'Jahresergebnis in % der Beiträge', proz],
  ],
  pensionskasse: [
    ['bilanzsumme', 'Bilanzsumme', mio], ['verd_bbe', 'Verdiente Brutto-Beiträge', mio], ['anwaerter', 'Anwärter', stk], ['rentner', 'Rentner', stk],
    ['kapitalanlagen', 'Kapitalanlagen', mio], ['lfd_verzinsung', 'Laufende Verzinsung', proz, 'hoch'], ['nettoverzinsung', 'Nettoverzinsung', proz, 'hoch'],
    ['abschlusskostenquote', 'Abschlusskostenquote', proz, 'tief'], ['verwaltungskostenquote', 'Verwaltungskostenquote', proz, 'tief'], ['ueberschuss_quote', 'Überschuss in % der Beiträge', proz],
  ],
  pensionsfonds: [
    ['bilanzsumme', 'Bilanzsumme', mio], ['verd_bbe', 'Verdiente Brutto-Beiträge', mio], ['anwaerter', 'Anwärter', stk], ['rentner', 'Rentner', stk],
    ['kapitalanlagen', 'Kapitalanlagen', mio], ['nettoverzinsung', 'Nettoverzinsung', proz, 'hoch'],
    ['kapitalanlagen_arbeitnehmer', 'Kapitalanlagen für Rechnung und Risiko der Arbeitnehmer', mio], ['nettoverzinsung_arbeitnehmer', 'Nettoverzinsung dieser Anlagen', proz, 'hoch'],
    ['abschlusskostenquote', 'Abschlusskostenquote', proz, 'tief'], ['verwaltungskostenquote', 'Verwaltungskostenquote', proz, 'tief'], ['jahresergebnis_quote', 'Jahresergebnis in % der Beiträge', proz],
  ],
};
const KZ_ZWEIG = [
  ['verd_bbe', 'Verdiente Brutto-Beiträge', mio], ['vertraege_tsd', 'Verträge', tsd], ['durchschnittsbeitrag_eur', 'Ø-Beitrag je Vertrag', eur],
  ['combined_ratio_brutto', 'Combined Ratio brutto', proz, 'tief'], ['schadenquote_brutto', 'Schadenquote brutto', proz, 'tief'], ['kostenquote_brutto', 'Kostenquote brutto', proz, 'tief'],
  ['nettoergebnis', 'Nettoergebnis (Saldo nach Rückversicherung)', proz, 'hoch'], ['vt_ergebnis_nach_schwr', 'Vt. Ergebnis nach Schwankungsrückstellung', proz, 'hoch'],
  ['schadenrueckstellungsquote_brutto', 'Schadenrückstellungsquote', proz], ['schwankungsrueckstellungsquote', 'Schwankungsrückstellungsquote', proz],
];
const ZWEIG_REIHE = ['kfz_haftpflicht', 'kfz_sonstige', 'haftpflicht', 'unfall', 'wohngebaeude', 'hausrat', 'feuer', 'sonstige_sach', 'rechtsschutz', 'beistand', 'transport_luftfahrt', 'kredit_kaution', 'kranken_su', 'sonstige', 'feuer_sach', 'unfall_kranken'];
const SPARTEN_SEITEN = [
  { key: 'schaden-unfall', typ: 'schaden_unfall', titel: 'Schaden- und Unfallversicherer', kurz: 'Schaden/Unfall gesamt' },
  ...ZWEIG_REIHE.map(z => ({ key: z.replace(/_/g, '-'), zweig: z, titel: Z[z], kurz: Z[z] })),
  { key: 'leben', typ: 'leben', titel: 'Lebensversicherer', kurz: 'Leben' },
  { key: 'kranken', typ: 'kranken', titel: 'Private Krankenversicherer', kurz: 'Kranken' },
  { key: 'pensionskassen', typ: 'pensionskasse', titel: 'Pensionskassen', kurz: 'Pensionskassen' },
  { key: 'pensionsfonds', typ: 'pensionsfonds', titel: 'Pensionsfonds', kurz: 'Pensionsfonds' },
];
const SEITE_ZWEIG = Object.fromEntries(SPARTEN_SEITEN.filter(s => s.zweig).map(s => [s.zweig, s.key]));
const SEITE_TYP = Object.fromEntries(SPARTEN_SEITEN.filter(s => s.typ).map(s => [s.typ, s.key]));

const KURZ = { solvenzquote: 'Solvenz­quote', verd_bbe: 'Beiträge', verd_nbe: 'Netto-Beiträge', vertraege_tsd: 'Verträge', durchschnittsbeitrag_eur: 'Ø-Beitrag', combined_ratio_brutto: 'CR brutto', combined_ratio_netto: 'CR netto',
  schadenquote_brutto: 'Schaden­quote', schadenquote_netto: 'Schaden­quote netto', kostenquote_brutto: 'Kosten­quote', kostenquote_netto: 'Kosten­quote netto', nettoergebnis: 'Netto­ergebnis',
  vt_ergebnis_nach_schwr: 'Vt. Ergebnis n. SchwR', vt_ergebnis_vor_schwr: 'Vt. Ergebnis v. SchwR', schadenrueckstellungsquote_brutto: 'Rück­stellungs­quote', schwankungsrueckstellungsquote: 'Schwank.-Rückst.',
  kapitalanlagen: 'Kapital­anlagen', lfd_verzinsung: 'Lfd. Verz.', nettoverzinsung: 'Netto­verz.', jahresergebnis_quote: 'Ergebnis­quote', neugeschaeft_vs: 'Neu­geschäft (Vers.-Summe)', bestand_vs: 'Bestand (Vers.-Summe)',
  stornoquote: 'Storno', abschlusskostenquote: 'Abschluss­kosten', verwaltungskostenquote: 'Verwaltungs­kosten', rfb_zufuehrungsquote: 'RfB-Zuführung', versicherte_personen: 'Versicherte',
  leistungsquote: 'Leistungs­quote', bre_erfolgsabhaengig: 'BRE erfolgsabh.', bre_erfolgsunabhaengig: 'BRE erfolgsunabh.', rfb_entnahmequote: 'Aus RfB', bilanzsumme: 'Bilanz­summe',
  anwaerter: 'Anwärter', rentner: 'Rentner', ueberschuss_quote: 'Über­schuss', kapitalanlagen_arbeitnehmer: 'KA Arbeit­nehmer', nettoverzinsung_arbeitnehmer: 'Netto­verz. AN' };
const quelle = k => Q[k] ? `<li><a href="${esc(Q[k].url)}">${esc(Q[k].titel)}</a><span>${datum(Q[k].datum)}${Q[k].hinweis ? ` · ${esc(Q[k].hinweis)}` : ''}</span></li>` : '';
const defn = k => D[k] ? ` title="${esc(D[k])}"` : '';
const zelle = (v, f, label) => `<td class="num" data-l="${esc(label)}"${v == null ? ' data-v=""' : ` data-v="${v}"`}>${v == null ? '–' : esc(f(v))}</td>`;
const kachel = (label, wert, notiz) => `<li><b>${wert ? esc(wert) : OFFEN}</b><span>${esc(label)}</span>${notiz ? `<small>${esc(notiz)}</small>` : ''}</li>`;
const vergleich = (v, m, besser) => {
  if (v == null || m == null || !besser) return '';
  const gut = besser === 'tief' ? v < m : v > m;
  return gut ? ' vgut' : ' vschlecht';
};

// ---------- Seite je Gesellschaft ----------
const seite = g => {
  const a = g.jahre[J] || {}, b = g.jahre[VJ] || {};
  const m = (M[g.typ] || {})[J] || {};
  const gr = g.gruppe && GR[g.gruppe];
  const kz = KZ[g.typ] || [['verd_bbe', 'Verdiente Brutto-Beiträge', mio]];
  const tiles = [];
  tiles.push(kachel(`Verdiente Brutto-Beiträge ${J}`, mio(a.verd_bbe), b.verd_bbe != null ? `Vorjahr ${mio(b.verd_bbe)}` : null));
  tiles.push(kachel('Veränderung zum Vorjahr', plus(a.wachstum_verd_bbe), null));
  if (g.typ === 'schaden_unfall') {
    tiles.push(kachel('Combined Ratio brutto', proz(a.combined_ratio_brutto), m.combined_ratio_brutto != null ? `Markt ${proz(m.combined_ratio_brutto)}` : null));
    tiles.push(kachel('Kostenquote brutto', proz(a.kostenquote_brutto), m.kostenquote_brutto != null ? `Markt ${proz(m.kostenquote_brutto)}` : null));
  } else if (g.typ === 'leben') {
    tiles.push(kachel('Abschlusskostenquote', proz(a.abschlusskostenquote), m.abschlusskostenquote != null ? `Markt ${proz(m.abschlusskostenquote)}` : null));
    tiles.push(kachel('Verwaltungskostenquote', proz(a.verwaltungskostenquote), m.verwaltungskostenquote != null ? `Markt ${proz(m.verwaltungskostenquote)}` : null));
  } else if (g.typ === 'kranken') {
    tiles.push(kachel('Versicherte Personen', stk(a.versicherte_personen), null));
    tiles.push(kachel('Verwaltungskostenquote', proz(a.verwaltungskostenquote), m.verwaltungskostenquote != null ? `Markt ${proz(m.verwaltungskostenquote)}` : null));
  } else if (g.typ === 'pensionskasse' || g.typ === 'pensionsfonds') {
    tiles.push(kachel('Bilanzsumme', mio(a.bilanzsumme), null));
    tiles.push(kachel('Versorgungsberechtigte', stk((a.anwaerter || 0) + (a.rentner || 0) || null), a.rentner != null ? `davon ${stk(a.rentner)} Rentner` : null));
  }
  const ka = g.kunden_angabe;
  tiles.push(kachel(ka ? `${ka.art} laut Unternehmen` : 'Kunden laut Unternehmen', ka ? stk(ka.wert) : null, ka ? `Stand ${ka.jahr}, Quelle unten` : 'nicht veröffentlicht oder noch nicht erfasst'));
  const sv = g.solvenz;
  tiles.push(kachel('Solvenzquote (SFCR)', sv?.quote != null ? `${de(sv.quote, sv.quote % 1 ? 1 : 0)} %` : null, sv?.quote != null ? `Stichtag 31.12.${sv.jahr}${sv.quote_ohne_va != null ? `, ohne VA ${de(sv.quote_ohne_va, sv.quote_ohne_va % 1 ? 1 : 0)} %` : ''}${sv.quote_ohne_massnahmen != null ? `, ohne VA und Übergangsmaßnahmen ${de(sv.quote_ohne_massnahmen, sv.quote_ohne_massnahmen % 1 ? 1 : 0)} %` : ''}` : 'wird aus dem SFCR nachgetragen'));

  const kzRows = kz.filter(([k]) => a[k] != null || b[k] != null).map(([k, l, f, besser]) =>
    `<tr><th scope="row"${defn(k)}>${esc(l)}</th><td class="num${vergleich(a[k], m[k], besser)}">${a[k] != null ? esc(f(a[k])) : '–'}</td><td class="num">${b[k] != null ? esc(f(b[k])) : '–'}</td><td class="num vmute">${m[k] != null ? esc(f(m[k])) : '–'}</td></tr>`).join('');

  const zw = ZWEIG_REIHE.filter(z => g.zweige[z]?.[J] && !['feuer_sach', 'unfall_kranken'].includes(z));
  const zwRows = zw.map(z => {
    const w = g.zweige[z][J], mw = M.zweige?.[z]?.[J] || {};
    return `<tr><th scope="row"><a href="../../sparten/${SEITE_ZWEIG[z]}/">${esc(Z[z])}</a></th>${zelle(w.verd_bbe, mio, 'Beiträge')}${zelle(w.vertraege_tsd, tsd, 'Verträge')}${zelle(w.durchschnittsbeitrag_eur, eur, 'Ø-Beitrag')}<td class="num${vergleich(w.combined_ratio_brutto, mw.combined_ratio_brutto, 'tief')}" data-l="Combined Ratio">${w.combined_ratio_brutto != null ? esc(proz(w.combined_ratio_brutto)) : '–'}</td>${zelle(w.schadenquote_brutto, proz, 'Schadenquote')}${zelle(w.kostenquote_brutto, proz, 'Kostenquote')}<td class="num vmute" data-l="Markt CR">${mw.combined_ratio_brutto != null ? esc(proz(mw.combined_ratio_brutto)) : '–'}</td></tr>`;
  }).join('');

  const bs = Object.entries(g.beschwerden || {});
  const bsRows = bs.map(([sp, w]) => {
    const x = w[J] || {}, y = w[VJ] || {};
    return `<tr><th scope="row">${esc(sp)}</th>${zelle(x.beschwerden, v => de(v, 0), `Beschwerden ${J}`)}${zelle(x.bestand, stk, 'Bestand')}${zelle(x.je_100000, pp, 'je 100.000')}${zelle(y.je_100000, pp, `je 100.000 (${VJ})`)}</tr>`;
  }).join('');

  const satz = [
    `${g.name} ist ${g.typ === 'pensionskasse' ? 'eine' : g.typ === 'sterbekasse' ? 'eine' : 'ein'} ${T[g.typ]}${g.ort ? ` mit Sitz in ${g.ort}` : ''}${gr ? ` und gehört zur Gruppe <a href="../../${gr.id}/">${esc(gr.name)}</a>` : ''}.`,
    a.verd_bbe != null ? `${J} verdiente ${g.typ === 'pensionskasse' || g.typ === 'sterbekasse' ? 'sie' : 'die Gesellschaft'} ${esc(mio(a.verd_bbe))} Brutto-Beiträge${a.wachstum_verd_bbe != null ? `, ${esc(plus(a.wachstum_verd_bbe))} gegenüber ${VJ}` : ''}.` : '',
    g.typ === 'schaden_unfall' && a.combined_ratio_brutto != null ? `Die Combined Ratio brutto lag bei ${esc(proz(a.combined_ratio_brutto))} (Markt ${esc(proz(m.combined_ratio_brutto))}).` : '',
    !g.geschaeftstaetig ? 'Laut BaFin hatte die Gesellschaft Ende 2025 keine Geschäftstätigkeit.' : '',
  ].filter(Boolean).join(' ');

  const ld = { '@context': 'https://schema.org', '@type': 'Organization', name: g.name, alternateName: g.bafin_name, address: { '@type': 'PostalAddress', addressLocality: g.ort, addressCountry: 'DE' } };
  if (gr) ld.parentOrganization = { '@type': 'Organization', name: gr.name, url: `${SITE}/versicherer/${gr.id}/` };
  const desc = `${g.name} (${T[g.typ]}, ${g.ort}): Beiträge, Wachstum${g.typ === 'schaden_unfall' ? ', Combined Ratio je Sparte' : ''}, Kostenquoten, Beschwerden und Solvenzquote – mit Quellen.`;
  const quellen = [...new Set(g.quellen)].map(quelle).join('') + (sv?.quelle ? `<li><a href="${esc(sv.quelle.url)}">${esc(sv.quelle.titel)}</a><span>${datum(sv.quelle.datum || '')}</span></li>` : '') + (g.kunden_angabe ? `<li><a href="${esc(g.kunden_angabe.quelle.url)}">${esc(g.kunden_angabe.quelle.titel)}</a><span>${datum(g.kunden_angabe.quelle.datum || '')}</span></li>` : '');

  return kopf(`${g.name}: ${({ schaden_unfall: 'Combined Ratio, Beiträge, Beschwerden', leben: 'Solvenzquote, Kosten, Verzinsung', kranken: 'Beiträge, Kosten, Versicherte', pensionskasse: 'Kennzahlen', pensionsfonds: 'Kennzahlen', rueck: 'Beiträge', sterbekasse: 'Kennzahlen' })[g.typ] || 'Kennzahlen'} ${J} – Versicherungs News Kompakt`, desc, 3,
    `<link rel="canonical" href="${SITE}/versicherer/gesellschaft/${g.id}/">\n<script type="application/ld+json">${JSON.stringify(ld)}</script>\n`) + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../../">Start</a> › <a href="../../">Versicherer</a> › <a href="../../gesellschaften/">Gesellschaften</a> › ${esc(g.name)}</p>
<p class="kicker">${esc(T[g.typ])}${a.rang_in_sparte ? ` · Rang ${a.rang_in_sparte} in der BaFin-Statistik ${J}` : ''}</p>
<h1>${esc(g.name)}</h1>
<p class="lead">${satz}</p>
<ul class="stats vstats">
${tiles.join('\n')}
</ul>
${g.offen.filter(o => !o.startsWith('Solvenzquote')).map(o => `<p class="note">${esc(o)}</p>`).join('')}
${['leben', 'kranken', 'schaden_unfall'].includes(g.typ) ? `<p class="meta"><a href="../../vergleich/?a=${g.id}">Mit einem anderen Versicherer vergleichen ›</a></p>` : ''}
</section>

<div class="vsb-grid">
<div>
${kzRows ? `<h2>Kennzahlen ${J} im Vergleich</h2>
<div class="vtab-wrap"><table class="vtab gtab gk"><thead><tr><th scope="col">Kennzahl</th><th scope="col" class="num">${J}</th><th scope="col" class="num">${VJ}</th><th scope="col" class="num">Markt ${J}</th></tr></thead><tbody>${kzRows}</tbody></table></div>
<p class="meta vnote">Markt = alle ${esc(T[g.typ])} laut BaFin. <span class="vgut">Grün</span> = günstiger als der Markt, <span class="vschlecht">Rot</span> = ungünstiger (nur bei Kennzahlen mit klarer Richtung). Fahren Sie über eine Kennzahl für die Definition. ${SEITE_TYP[g.typ] ? `<a href="../../sparten/${SEITE_TYP[g.typ]}/">Alle ${esc(T[g.typ])} vergleichen</a>` : ''}</p>` : ''}
${zeitreihe(g)}
${zwRows ? `<h2>Sparten ${J}: Beiträge, Verträge und Combined Ratio</h2>
<div class="vtab-wrap"><table class="vtab gtab"><thead><tr><th scope="col">Sparte</th><th scope="col" class="num">Beiträge</th><th scope="col" class="num">Verträge</th><th scope="col" class="num">Ø-Beitrag</th><th scope="col" class="num">Combined Ratio</th><th scope="col" class="num">Schadenquote</th><th scope="col" class="num">Kostenquote</th><th scope="col" class="num">Markt CR</th></tr></thead><tbody>${zwRows}</tbody></table></div>
<p class="meta vnote">Selbst abgeschlossenes Geschäft, Quoten in Prozent der verdienten Brutto-Beiträge. Die BaFin weist Sparten erst ab einer Mindestgröße aus.</p>` : ''}
${bsRows ? `<h2>Beschwerden bei der BaFin</h2>
<div class="vtab-wrap"><table class="vtab gtab"><thead><tr><th scope="col">Sparte</th><th scope="col" class="num">Beschwerden ${J}</th><th scope="col" class="num">Bestand</th><th scope="col" class="num">je 100.000</th><th scope="col" class="num">je 100.000 (${VJ})</th></tr></thead><tbody>${bsRows}</tbody></table></div>
<p class="meta vnote">Von der BaFin abschließend bearbeitete Beschwerden; ob sie begründet waren, sagt die Statistik nicht. Bestand zum Ende des Vorjahres, nur bei mehr als 10 Mio. Euro Beiträgen in der Sparte.</p>` : ''}
${!sv ? `<h2>Solvenzquote</h2><p class="vmute">Die Solvenzquote (Bedeckung der Solvenzkapitalanforderung nach Solvency II) tragen wir aus dem Bericht über Solvabilität und Finanzlage (SFCR) der Gesellschaft nach.</p>` : `<h2>Solvenzquote</h2><p>${esc(de(sv.quote, 1))} % im Geschäftsjahr ${esc(sv.jahr)}${sv.quote_ohne_va != null ? `, ohne Volatilitätsanpassung ${esc(de(sv.quote_ohne_va, 1))} %` : ''}${sv.quote_ohne_massnahmen != null ? `, ohne Volatilitätsanpassung und Übergangsmaßnahmen ${esc(de(sv.quote_ohne_massnahmen, 1))} %` : ''}${sv.eigenmittel != null ? `. Anrechnungsfähige Eigenmittel ${esc(mio(sv.eigenmittel))}, SCR ${esc(mio(sv.scr))}` : ''}.</p>`}
</div>
<aside class="card vprofil">
<h3>Profil</h3>
<dl class="facts">
<dt>Name in der BaFin-Statistik</dt><dd>${esc(g.bafin_name)}</dd>
<dt>Art</dt><dd>${esc(T[g.typ])}</dd>
<dt>Sitz</dt><dd>${esc(g.ort)}${g.bundesland ? ` (${esc(g.bundesland)})` : ''}</dd>
<dt>Rechtsform</dt><dd>${esc(g.rechtsform)}</dd>
<dt>Aufsicht</dt><dd>${esc(g.aufsicht)}</dd>
${g.bafin_nr ? `<dt>BaFin-Registernummer</dt><dd>${g.bafin_nr}</dd>` : ''}
<dt>Gruppe</dt><dd>${gr ? `<a href="../../${gr.id}/">${esc(gr.name)}</a>` : '<span class="vmute">keine Zuordnung</span>'}</dd>
</dl>
<h3>Quellen</h3>
<ul class="quellen vq">${quellen}</ul>
<p class="meta">Stand: ${stand}. <a href="../../../daten/gesellschaften.json">Rohdaten (JSON)</a></p>
</aside>
</div>
</main>
${fuss(3)}</body></html>
`;
};

// ---------- Liste aller Gesellschaften ----------
// Kunden-Näherung: die BaFin meldet keine Kundenzahlen. Kranken: versicherte Personen;
// Schaden/Unfall: Verträge der ausgewiesenen Sparten; Pensionskassen/-fonds: Anwärter + Rentner.
const SU_SUMME = [['kfz_haftpflicht'], ['kfz_sonstige'], ['haftpflicht'], ['feuer_sach', 'feuer', 'wohngebaeude', 'hausrat', 'sonstige_sach'], ['unfall_kranken', 'unfall', 'kranken_su'], ['rechtsschutz'], ['transport_luftfahrt'], ['kredit_kaution'], ['beistand'], ['sonstige']];
export const kunden = g => {
  const a = g.jahre[J] || {};
  if (g.typ === 'kranken') return a.versicherte_personen != null ? { n: a.versicherte_personen, art: 'Versicherte' } : null;
  if (g.typ === 'pensionskasse' || g.typ === 'pensionsfonds') return a.anwaerter != null || a.rentner != null ? { n: (a.anwaerter || 0) + (a.rentner || 0), art: 'Anwärter + Rentner' } : null;
  if (g.typ === 'schaden_unfall') {
    const v = z => g.zweige?.[z]?.[J]?.vertraege_tsd;
    let s = 0, n = 0;
    for (const [ges, ...teile] of SU_SUMME) {
      if (v(ges) != null) { s += v(ges); n++; } else for (const t of teile) if (v(t) != null) { s += v(t); n++; }
    }
    return n ? { n: Math.round(s * 1000), art: 'Verträge' } : null;
  }
  return null;
};
// Tabelle mit Filtern, auf der Gesellschaften-Seite und in der Versicherer-Übersicht genutzt.
// up = relativer Weg zu /versicherer/, p = Präfix für Element-IDs
export const gesellschaftenListe = (up = '../', p = '') => {
  const rows = db.gesellschaften.map(g => {
    const a = g.jahre[J] || {};
    const k = kunden(g);
    const q = [g.name, g.bafin_name, g.ort, GR[g.gruppe]?.name || ''].join(' ').toLowerCase();
    return `<tr data-t="${g.typ}" data-g="${g.gruppe || ''}" data-a="${g.geschaeftstaetig && g.aufsicht.startsWith('Bund') ? 1 : 0}" data-q="${esc(q)}" data-b="${a.verd_bbe ?? ''}" data-w="${a.wachstum_verd_bbe ?? ''}" data-k="${k?.n ?? ''}" data-ku="${g.kunden_angabe?.wert ?? ''}" data-cr="${a.combined_ratio_brutto ?? ''}" data-ak="${a.abschlusskostenquote ?? ''}" data-vk="${a.verwaltungskostenquote ?? ''}" data-nv="${a.nettoverzinsung ?? ''}" data-sq="${g.solvenz?.quote ?? ''}">
<th scope="row"><a href="${up}gesellschaft/${g.id}/">${esc(g.name)}</a><span>${esc(T[g.typ])} · ${esc(g.ort)}${GR[g.gruppe] ? ` · ${esc(GR[g.gruppe].kurz)}` : ''}${g.geschaeftstaetig ? '' : ' · nicht mehr geschäftstätig'}${g.aufsicht.startsWith('Land') ? ' · Landesaufsicht' : ''}</span></th>${zelle(a.verd_bbe, mio, `Beiträge ${J}`)}${zelle(a.wachstum_verd_bbe, plus, 'Wachstum')}<td class="num" data-l="${k ? esc(k.art) : 'Verträge/Versicherte'}">${k ? `${esc(stk(k.n))}<small> ${esc(k.art)}</small>` : '–'}</td><td class="num" data-l="Kunden laut Unternehmen">${g.kunden_angabe ? `${esc(stk(g.kunden_angabe.wert))}<small> ${esc(g.kunden_angabe.jahr)}</small>` : '–'}</td><td class="num c-cr" data-l="Combined Ratio">${a.combined_ratio_brutto != null ? esc(proz(a.combined_ratio_brutto)) : '–'}</td><td class="num c-ak" data-l="Abschlusskostenquote">${a.abschlusskostenquote != null ? esc(proz(a.abschlusskostenquote)) : '–'}</td><td class="num c-vk" data-l="Verwaltungskostenquote">${a.verwaltungskostenquote != null ? esc(proz(a.verwaltungskostenquote)) : '–'}</td><td class="num c-nv" data-l="Nettoverzinsung">${a.nettoverzinsung != null ? esc(proz(a.nettoverzinsung)) : '–'}</td><td class="num c-sq" data-l="Solvenzquote">${g.solvenz?.quote != null ? esc(proz(g.solvenz.quote)) : '–'}</td></tr>`;
  }).join('\n');
  const html = `<div class="sfilter">
<input id="${p}q" type="search" placeholder="Suchen, z. B. Coburg, Allianz oder Pensionskasse" aria-label="Gesellschaften durchsuchen">
<select id="${p}t" aria-label="Art"><option value="">Alle Arten</option>${Object.entries(T).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}</select>
<select id="${p}g" aria-label="Gruppe"><option value="">Alle Gruppen</option>${gruppen.slice().sort((x, y) => x.kurz.localeCompare(y.kurz, 'de')).map(x => `<option value="${x.id}">${esc(x.kurz)}</option>`).join('')}</select>
<label class="vcheck"><input type="checkbox" id="${p}a"> nur geschäftstätig unter BaFin-Aufsicht</label>
</div>
<p class="meta"><span id="${p}anz"></span></p>
<div class="vtab-wrap"><table class="vtab gtab gl">
<thead><tr><th scope="col">Gesellschaft</th><th scope="col" class="num"><button type="button" data-s="b" aria-label="Beiträge ${J}">Beiträge ${J}</button></th><th scope="col" class="num"><button type="button" data-s="w" aria-label="Wachstum zum Vorjahr">Wachstum</button></th><th scope="col" class="num" title="Die BaFin meldet keine Kundenzahlen. Kranken: versicherte Personen; Schaden/Unfall: Verträge der von der BaFin ausgewiesenen Sparten; Pensionskassen und -fonds: Anwärter und Rentner. Für Lebensversicherer liegt kein Wert vor."><button type="button" data-s="k" aria-label="Verträge bzw. Versicherte">Verträge / Versicherte</button></th><th scope="col" class="num" title="Kundenzahl, wie das Unternehmen sie selbst veröffentlicht (Geschäftsbericht oder Pressemitteilung), mit Quelle auf der Seite der Gesellschaft. Leer, wo es keine Angabe gibt."><button type="button" data-s="ku">Kunden</button></th><th scope="col" class="num c-cr" title="${esc(D.combined_ratio_brutto || '')}"><button type="button" data-s="cr" aria-label="Combined Ratio brutto ${J}">Combined Ratio</button></th><th scope="col" class="num c-ak" title="${esc(D.abschlusskostenquote || '')}"><button type="button" data-s="ak" aria-label="Abschlusskostenquote ${J}">Abschluss&shy;kosten</button></th><th scope="col" class="num c-vk" title="${esc(D.verwaltungskostenquote || '')}"><button type="button" data-s="vk" aria-label="Verwaltungskostenquote ${J}">Verwaltungs&shy;kosten</button></th><th scope="col" class="num c-nv" title="${esc(D.nettoverzinsung || '')}"><button type="button" data-s="nv" aria-label="Nettoverzinsung ${J}">Netto&shy;verzinsung</button></th><th scope="col" class="num c-sq" title="Solvenzquote laut SFCR-Bericht der Gesellschaft"><button type="button" data-s="sq" aria-label="Solvenzquote">Solvenz&shy;quote</button></th></tr></thead>
<tbody id="${p}tb">
${rows}
</tbody></table></div>
<p class="meta" id="${p}leer" hidden>Keine Gesellschaft passt zu diesen Filtern.</p>
<p class="meta vfoot">Beiträge: verdiente Brutto-Beiträge des Gesamtgeschäfts laut BaFin, Wachstum zum Vorjahr. Combined Ratio (nur Schaden/Unfall), Abschluss- und Verwaltungskostenquote (Leben, Kranken, Pensionskassen und -fonds) und Nettoverzinsung laut BaFin-Statistik ${J}, Solvenzquote aus dem SFCR-Bericht. Wählen Sie eine Art, blendet die Tabelle Spalten aus, die für diese Art nicht gelten; Klick auf einen Spaltenkopf sortiert. Die BaFin meldet keine Kundenzahlen; als Näherung stehen bei Krankenversicherern die versicherten Personen, bei Schaden-/Unfallversicherern die Verträge der ausgewiesenen Sparten (kleine Sparten fehlen, eine Person kann mehrere Verträge haben), bei Pensionskassen und -fonds Anwärter und Rentner. Für Lebensversicherer weist die Statistik keine vergleichbare Zahl aus. Kunden: Zahl, die die Gesellschaft selbst veröffentlicht, mit Quelle und Jahr auf ihrer Seite; leer, wo es keine Angabe gibt (wir schätzen nicht). Vergleiche innerhalb einer Sparte: <a href="${up}sparten/">Spartenvergleiche</a>.</p>`;
  const js = `(()=>{const $=id=>document.getElementById('${p}'+id),rows=[...document.querySelectorAll('#${p}tb tr')],tab=$('tb').closest('table');let key='b',dir=-1;
function run(){const q=$('q').value.trim().toLowerCase(),t=$('t').value,g=$('g').value,a=$('a').checked;let n=0;
rows.sort((x,y)=>{const u=x.dataset[key],v=y.dataset[key];if(u===''&&v==='')return 0;if(u==='')return 1;if(v==='')return -1;return (u-v)*dir;}).forEach(r=>{const ok=(!q||r.dataset.q.includes(q))&&(!t||r.dataset.t===t)&&(!g||r.dataset.g===g)&&(!a||r.dataset.a==='1');r.hidden=!ok;if(ok)n++;$('tb').appendChild(r);});
tab.dataset.art=t;$('anz').textContent=n+' von '+rows.length+' Gesellschaften';$('leer').hidden=n>0;
tab.querySelectorAll('thead button').forEach(b=>b.closest('th').setAttribute('aria-sort',b.dataset.s===key?(dir<0?'descending':'ascending'):'none'));}
['q','t','g','a'].forEach(id=>$(id).addEventListener('input',run));
tab.querySelectorAll('thead button').forEach(b=>b.addEventListener('click',()=>{if(key===b.dataset.s)dir=-dir;else{key=b.dataset.s;dir=['cr','ak','vk'].includes(key)?1:-1;}run();}));
const p=new URLSearchParams(location.search);if(p.get('art'))$('t').value=p.get('art');if(p.get('gruppe'))$('g').value=p.get('gruppe');if(p.get('aktiv'))$('a').checked=true;run();})();`;
  return { html, js };
};
const liste = () => {
  const n = db.gesellschaften.length;
  const S = gesellschaftenStatistik();
  const anzahl = Object.entries(T).map(([t, l]) => `${S.z(t)} ${l}`).join(', ');
  const L = gesellschaftenListe('../', '');
  return kopf(`Alle ${n} Versicherungsunternehmen in Deutschland – Versicherungs News Kompakt`, `Alle ${n} Versicherer, Pensionskassen und Pensionsfonds unter Aufsicht in Deutschland mit Beiträgen ${J}, Kennzahlen und Beschwerden.`, 2,
    `<link rel="canonical" href="${SITE}/versicherer/gesellschaften/">\n`) + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Versicherer</a> › Gesellschaften</p>
<p class="kicker">Gesellschaften · Stand ${stand}</p>
<h1>Alle <span class="g">${n} Versicherungsunternehmen</span> in Deutschland</h1>
<p class="lead">Jede Gesellschaft der BaFin-Erstversicherungsstatistik, dazu die dort geführten öffentlichen Versicherer unter Landesaufsicht. Für jede gibt es eine eigene Seite mit Beiträgen, Kosten- und Schadenquoten, Sparten und Beschwerden.</p>
<p class="meta vsrc">Geschäftstätig unter BaFin-Aufsicht Ende ${J}: ${S.aktivBund} Versicherer, davon ${esc(anzahl)}. Dazu kommen ${S.land} Unternehmen unter Landesaufsicht und ${S.inaktiv}, die kein Neugeschäft mehr zeichnen. Quelle: <a href="${esc(Q.st2025.url)}">${esc(Q.st2025.titel)}</a></p>
</section>
${L.html}
</main>
${fuss(2)}<script>
${L.js}
</script>
${SORT_JS}
</body></html>
`;
};

// ---------- Spartenvergleich ----------
const sparte = s => {
  const spalten = s.zweig ? KZ_ZWEIG : ['schaden_unfall', 'leben', 'kranken'].includes(s.typ) ? [...KZ[s.typ], ['solvenzquote', 'Solvenzquote (SFCR)', proz, 'hoch']] : KZ[s.typ];
  const werte = g => s.zweig ? g.zweige[s.zweig]?.[J] : g.jahre[J] && { ...g.jahre[J], solvenzquote: g.solvenz?.quote ?? null };
  const ges = db.gesellschaften.filter(g => (s.zweig ? g.typ === 'schaden_unfall' : g.typ === s.typ) && werte(g) && (s.zweig || werte(g).rang_in_sparte))
    .sort((x, y) => (werte(y).verd_bbe ?? werte(y).bilanzsumme ?? -1) - (werte(x).verd_bbe ?? werte(x).bilanzsumme ?? -1));
  const m = s.zweig ? M.zweige?.[s.zweig]?.[J] || {} : M[s.typ]?.[J] || {};
  const mv = s.zweig ? M.zweige?.[s.zweig]?.[VJ] || {} : M[s.typ]?.[VJ] || {};
  const sortKey = s.typ === 'pensionskasse' || s.typ === 'pensionsfonds' ? 'bilanzsumme' : 'verd_bbe';
  const kopfzeile = `<tr><th scope="col">Gesellschaft</th>${spalten.map(([k, l]) => `<th scope="col" class="num"${defn(k)}><button type="button" data-s="${k}" aria-label="${esc(l)}">${KURZ[k] || esc(l)}</button></th>`).join('')}</tr>`;
  const marktzeile = `<tr class="vmarkt"><th scope="row">Markt ${J}<span>alle ${esc(s.zweig ? 'Schaden-/Unfallversicherer' : T[s.typ])}</span></th>${spalten.map(([k, l, f]) => `<td class="num" data-l="${esc(l)}">${m[k] != null ? esc(f(m[k])) : '–'}</td>`).join('')}</tr>`;
  const zeilen = ges.map(g => {
    const w = werte(g);
    return `<tr><th scope="row"><a href="../../gesellschaft/${g.id}/">${esc(g.name)}</a><span>${esc(g.ort)}${GR[g.gruppe] ? ` · ${esc(GR[g.gruppe].kurz)}` : ''}</span></th>${spalten.map(([k, l, f, besser]) => {
      const v = w[k];
      return `<td class="num${vergleich(v, m[k], besser)}" data-l="${esc(l)}" data-v="${v ?? ''}">${v != null ? esc(f(v)) : '–'}</td>`;
    }).join('')}</tr>`;
  }).join('\n');
  const tiles = s.zweig ? [
    kachel(`Beiträge ${J}`, mio(m.verd_bbe), mv.verd_bbe ? `Vorjahr ${mio(mv.verd_bbe)}` : null),
    kachel('Combined Ratio brutto', proz(m.combined_ratio_brutto), mv.combined_ratio_brutto != null ? `Vorjahr ${proz(mv.combined_ratio_brutto)}` : null),
    kachel('Verträge', tsd(m.vertraege_tsd), null),
    kachel('Ø-Beitrag je Vertrag', eur(m.durchschnittsbeitrag_eur), mv.durchschnittsbeitrag_eur ? `Vorjahr ${eur(mv.durchschnittsbeitrag_eur)}` : null),
  ] : s.typ === 'schaden_unfall' ? [
    kachel(`Beiträge ${J}`, mio(m.verd_bbe), mv.verd_bbe ? `Vorjahr ${mio(mv.verd_bbe)}` : null),
    kachel('Combined Ratio brutto', proz(m.combined_ratio_brutto), mv.combined_ratio_brutto != null ? `Vorjahr ${proz(mv.combined_ratio_brutto)}` : null),
    kachel('Schadenquote brutto', proz(m.schadenquote_brutto), null), kachel('Kostenquote brutto', proz(m.kostenquote_brutto), null),
  ] : s.typ === 'leben' ? [
    kachel(`Beiträge ${J}`, mio(m.verd_bbe), mv.verd_bbe ? `Vorjahr ${mio(mv.verd_bbe)}` : null), kachel('Stornoquote', proz(m.stornoquote), null),
    kachel('Abschlusskostenquote', proz(m.abschlusskostenquote), null), kachel('Verwaltungskostenquote', proz(m.verwaltungskostenquote), null),
  ] : s.typ === 'kranken' ? [
    kachel(`Beiträge ${J}`, mio(m.verd_bbe), mv.verd_bbe ? `Vorjahr ${mio(mv.verd_bbe)}` : null), kachel('Versicherte Personen', stk(m.versicherte_personen), null),
    kachel('Abschlusskostenquote', proz(m.abschlusskostenquote), null), kachel('Verwaltungskostenquote', proz(m.verwaltungskostenquote), null),
  ] : [
    kachel('Bilanzsumme', mio(m.bilanzsumme), null), kachel(`Beiträge ${J}`, mio(m.verd_bbe), null),
    kachel('Anwärter', stk(m.anwaerter), null), kachel('Nettoverzinsung', proz(m.nettoverzinsung), null),
  ];
  const titel = s.zweig ? `${s.titel}: alle Versicherer im Vergleich` : `${s.titel} im Vergleich`;
  return kopf(`${titel} ${J} – Versicherungs News Kompakt`, `${s.titel} ${J}: Beiträge${s.zweig || s.typ === 'schaden_unfall' ? ', Combined Ratio, Schaden- und Kostenquote' : ', Kostenquoten, Verzinsung'} aller ${ges.length} Gesellschaften laut BaFin.`, 3,
    `<link rel="canonical" href="${SITE}/versicherer/sparten/${s.key}/">\n`) + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../../">Start</a> › <a href="../../">Versicherer</a> › <a href="../">Spartenvergleiche</a> › ${esc(s.kurz)}</p>
<p class="kicker">Spartenvergleich · Geschäftsjahr ${J}</p>
<h1>${esc(titel)}</h1>
<p class="lead">${ges.length} Gesellschaften mit ihren Kennzahlen ${J} laut BaFin-Statistik. Sortieren Sie nach jeder Spalte. <span class="vgut">Grün</span> heißt günstiger als der Markt, <span class="vschlecht">Rot</span> ungünstiger.</p>
<ul class="stats vstats">${tiles.join('')}</ul>
</section>
<div class="vtab-wrap"><table class="vtab gtab gs" id="vt">
<thead>${kopfzeile}</thead>
<tbody>${marktzeile}</tbody>
<tbody id="tb">
${zeilen}
</tbody></table></div>
<p class="meta vfoot">${s.zweig ? 'Selbst abgeschlossenes Geschäft der Schaden- und Unfallversicherer. Quoten in Prozent der verdienten Brutto-Beiträge (Nettoergebnis: der Netto-Beiträge). Ø-Beitrag und Combined Ratio sind aus den BaFin-Werten berechnet.' : (s.typ === 'leben' ? 'Neugeschäft und Bestand sind Versicherungssummen, also die versicherten Leistungen der Verträge (bei Renten die zwölffache Jahresrente), keine Beiträge. Deshalb liegen sie weit über den Beiträgen eines Jahres. ' : '') + 'Quoten in Prozent der verdienten Beiträge, Definitionen beim Überfahren der Spaltenköpfe.'} Quelle: <a href="${esc(Q.st2025.url)}">${esc(Q.st2025.titel)}</a>. ${esc(Q.st2025.hinweis || '')}</p>
${vertriebswege(s)}
</main>
${fuss(3)}<script>
const rows=[...document.querySelectorAll('#tb tr')];let key='${s.zweig ? 'verd_bbe' : sortKey}',dir=-1;const idx=k=>[...document.querySelectorAll('#vt thead button')].findIndex(b=>b.dataset.s===k);
function run(){const i=idx(key);rows.sort((a,b)=>{const x=a.children[i+1].dataset.v,y=b.children[i+1].dataset.v;if(x===''&&y==='')return 0;if(x==='')return 1;if(y==='')return -1;return (x-y)*dir;}).forEach(r=>document.getElementById('tb').appendChild(r));
document.querySelectorAll('#vt thead button').forEach(b=>b.closest('th').setAttribute('aria-sort',b.dataset.s===key?(dir<0?'descending':'ascending'):'none'));}
document.querySelectorAll('#vt thead button').forEach(b=>b.addEventListener('click',()=>{if(key===b.dataset.s)dir=-dir;else{key=b.dataset.s;dir=-1;}run();}));run();
</script>
${SORT_JS}
</body></html>
`;
};

const spartenIndex = () => {
  const karte = s => {
    const m = s.zweig ? M.zweige?.[s.zweig]?.[J] || {} : M[s.typ]?.[J] || {};
    const info = s.zweig || s.typ === 'schaden_unfall' ? `Beiträge ${mio(m.verd_bbe)} · Combined Ratio ${proz(m.combined_ratio_brutto)}` : s.typ === 'leben' || s.typ === 'kranken' ? `Beiträge ${mio(m.verd_bbe)} · Verwaltungskosten ${proz(m.verwaltungskostenquote)}` : `Bilanzsumme ${mio(m.bilanzsumme)}`;
    return `<a class="card vsp" href="${s.key}/"><h3>${esc(s.titel)}</h3><p class="meta">${esc(info)}</p></a>`;
  };
  const sach = SPARTEN_SEITEN.filter(s => s.zweig || s.typ === 'schaden_unfall');
  const rest = SPARTEN_SEITEN.filter(s => s.typ && s.typ !== 'schaden_unfall');
  return kopf(`Spartenvergleiche ${J}: Versicherer nach Kennzahlen – Versicherungs News Kompakt`, `Versicherer je Sparte vergleichen: Kfz, Haftpflicht, Wohngebäude, Hausrat, Rechtsschutz, Leben, Kranken – mit Combined Ratio, Kostenquoten und Verträgen laut BaFin.`, 2,
    `<link rel="canonical" href="${SITE}/versicherer/sparten/">\n`) + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Versicherer</a> › Spartenvergleiche</p>
<p class="kicker">Spartenvergleiche · Geschäftsjahr ${J}</p>
<h1>Versicherer <span class="g">je Sparte</span> vergleichen</h1>
<p class="lead">Vergleichbar wird es erst innerhalb derselben Sparte. Hier stehen alle Gesellschaften einer Sparte mit denselben Kennzahlen nebeneinander, dazu der Marktwert.</p>
</section>
<div class="sec-head"><div><p class="kicker">Sach, Haftpflicht, Kfz, Unfall</p><h2>Schaden- und Unfallversicherung</h2></div></div>
<div class="vsp-grid">${sach.map(karte).join('')}</div>
<div class="sec-head"><div><p class="kicker">Personenversicherung und Altersvorsorge</p><h2>Leben, Kranken, Pensionskassen, Pensionsfonds</h2></div></div>
<div class="vsp-grid">${rest.map(karte).join('')}</div>
</main>
${fuss(2)}</body></html>
`;
};

// ---------- Bausteine für die Gruppen-Seiten ----------
export const gesellschaftenDerGruppe = id => db.gesellschaften.filter(g => g.gruppe === id);
export const gruppenTabelle = (id, tiefe = 2) => {
  const list = gesellschaftenDerGruppe(id);
  if (!list.length) return '';
  const up = '../'.repeat(tiefe - 1);
  return `<h2>Gesellschaften der Gruppe</h2>
<div class="vtab-wrap"><table class="vtab gtab"><thead><tr><th scope="col">Gesellschaft</th><th scope="col" class="num">Beiträge ${J}</th><th scope="col" class="num">Veränderung</th><th scope="col" class="num">Kennzahl</th></tr></thead><tbody>
${list.map(g => {
    const a = g.jahre[J] || {};
    const kz = g.typ === 'schaden_unfall' && a.combined_ratio_brutto != null ? `CR ${proz(a.combined_ratio_brutto)}` : (g.typ === 'leben' || g.typ === 'kranken') && a.verwaltungskostenquote != null ? `VKQ ${proz(a.verwaltungskostenquote)}` : '–';
    return `<tr><th scope="row"><a href="${up}gesellschaft/${g.id}/">${esc(g.name)}</a><span>${esc(T[g.typ])}</span></th>${zelle(a.verd_bbe, mio, 'Beiträge')}${zelle(a.wachstum_verd_bbe, plus, 'Veränderung')}<td class="num" data-l="Kennzahl">${esc(kz)}</td></tr>`;
  }).join('\n')}
</tbody></table></div>
<p class="meta vnote">Einzelgesellschaften laut BaFin-Statistik ${J} (verdiente Brutto-Beiträge, ohne Konsolidierung; Holding- und Rückversicherungsgesellschaften enthalten konzerninternes Geschäft). CR = Combined Ratio brutto, VKQ = Verwaltungskostenquote.</p>`;
};
export const marktZahlen = () => ({ anzahl: M.anzahl, jahr: J, gesamt: db.gesellschaften.length });

// ---------- Schreiben ----------
export function schreiben(out) {
  const ids = new Set();
  mkdirSync(join(out, 'gesellschaften'), { recursive: true });
  writeFileSync(join(out, 'gesellschaften', 'index.html'), liste());
  for (const g of db.gesellschaften) {
    if (!/^[a-z0-9-]+$/.test(g.id) || ids.has(g.id)) throw new Error(`Ungültige oder doppelte id: ${g.id}`);
    ids.add(g.id);
    mkdirSync(join(out, 'gesellschaft', g.id), { recursive: true });
    writeFileSync(join(out, 'gesellschaft', g.id, 'index.html'), seite(g));
  }
  mkdirSync(join(out, 'sparten'), { recursive: true });
  writeFileSync(join(out, 'sparten', 'index.html'), spartenIndex());
  for (const s of SPARTEN_SEITEN) {
    mkdirSync(join(out, 'sparten', s.key), { recursive: true });
    writeFileSync(join(out, 'sparten', s.key, 'index.html'), sparte(s));
  }
  return { gesellschaften: db.gesellschaften.length, sparten: SPARTEN_SEITEN.length };
}

// Summe der deutschen Erstversicherungsgesellschaften einer Gruppe laut BaFin (Leben, Kranken, Schaden/Unfall;
// ohne Rückversicherer, Pensionskassen, Pensionsfonds und Sterbekassen; nicht konsolidiert).
export const ERST = ['leben', 'kranken', 'schaden_unfall'];
export const gruppenSumme = id => {
  const L = db.gesellschaften.filter(g => g.gruppe === id && ERST.includes(g.typ) && g.jahre[J]?.verd_bbe != null);
  if (!L.length) return null;
  const b = L.reduce((s, g) => s + g.jahre[J].verd_bbe, 0);
  const mitVj = L.filter(g => g.jahre[VJ]?.verd_bbe != null);
  const bv = mitVj.reduce((s, g) => s + g.jahre[VJ].verd_bbe, 0);
  const bj = mitVj.reduce((s, g) => s + g.jahre[J].verd_bbe, 0);
  let w = bv ? (bj / bv - 1) * 100 : null;
  if (w != null && Math.abs(w) > 40) w = null; // Bestandsübertragungen innerhalb der Gruppe verzerren den Vergleich
  return { b, w: w == null ? null : Math.round(w * 10) / 10, n: L.length, jahr: J };
};
export const gesellschaftenStatistik = () => {
  const aktivBund = db.gesellschaften.filter(g => g.geschaeftstaetig && g.aufsicht.startsWith('Bund'));
  const z = t => aktivBund.filter(g => g.typ === t).length;
  return { gesamt: db.gesellschaften.length, aktivBund: aktivBund.length, z, quelle: Q.st2025, land: db.gesellschaften.filter(g => g.aufsicht.startsWith('Land')).length,
    inaktiv: db.gesellschaften.filter(g => !g.geschaeftstaetig).length, rueck: db.gesellschaften.filter(g => g.typ === 'rueck').length, sterbe: db.gesellschaften.filter(g => g.typ === 'sterbekasse').length };
};
