// Versicherungs News Kompakt – Remote-MCP-Server (nur lesend)
// Liest die öffentliche Versicherer-Datenbank (daten/versicherer.json) und stellt sie
// über MCP (Streamable HTTP, zustandslos, JSON-Antworten) unter /mcp bereit.

const SERVER = { name: 'versicherungs-news-kompakt', title: 'Versicherungs News Kompakt', version: '2.8.1' };
const PROTOCOLS = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05'];
const SITE = 'https://versicherungs-news-kompakt.de';
const CACHE_MS = 10 * 60 * 1000;

const INSTRUCTIONS = `Versicherer-Datenbank von Versicherungs News Kompakt (versicherungs-news-kompakt.de): Steckbriefe der Versicherungsgruppen in Deutschland mit Sitz, Rechtsform, Leitung, Sparten, Marken, Beitragseinnahmen, Wachstum, Kunden, Mitarbeitenden und Ergebnis. Jede Zahl hat ein Geschäftsjahr und eine Quelle. Beträge in Mio. Euro. Für Überblicke vnk_versicherer_suche oder vnk_ranking, für Details vnk_versicherer, für Gegenüberstellungen vnk_vergleich, für Marktzahlen (BaFin) vnk_markt. Fehlende Werte sind null und stehen unter "offen": nicht schätzen, sondern als offen benennen. Dazu die Kennzahlen aller rund 540 Einzelgesellschaften (Versicherer, Pensionskassen, Pensionsfonds) aus der BaFin-Erstversicherungsstatistik und der BaFin-Beschwerdestatistik: Beiträge, Wachstum, Combined Ratio, Schaden- und Kostenquoten, Abschluss- und Verwaltungskostenquoten, Storno, Verzinsung, Verträge und Durchschnittsbeitrag je Sparte (Kfz-Haftpflicht, Kasko, Haftpflicht, Unfall, Wohngebäude, Hausrat, Rechtsschutz u. a.), Beschwerden je 100.000 Verträge. Einzelgesellschaften: vnk_gesellschaft_suche und vnk_gesellschaft; Vergleiche innerhalb einer Sparte: vnk_spartenvergleich und vnk_kennzahl_ranking; Marktwerte: vnk_marktwerte; Beschwerden: vnk_beschwerden; Konzernstruktur: vnk_gruppe_gesellschaften; Definitionen: vnk_kennzahlen_definitionen; fertige Ranglisten (Combined Ratio je Sparte, Solvenz, Kosten, Beschwerden): vnk_rangliste; Entwicklung 2021 bis 2025: vnk_zeitreihe. Vergleiche nur innerhalb derselben Art bzw. Sparte ziehen. Neu: AVB-Check mit dem VNK-Bedingungsscore (0–100) je Tarif, aus den Versicherungsbedingungen ausgelesen, jede Regelung mit Fundstelle: vnk_avb_sparten (Überblick, Methode), vnk_avb_kriterien, vnk_avb_tarif, vnk_avb_suche (Tarife nach Leistungsmerkmalen filtern), vnk_avb_vergleich, vnk_avb_rangliste, vnk_avb_anbieter (Anbieter-Score: AVB-Stärke je Versicherer über alle Sparten). Vor dem Zitieren vnk_zitierregeln beachten.`;

let cache = { at: 0, data: null };
let gcache = { at: 0, data: null };
let rcache = { at: 0, data: null };
async function loadRL(env) {
  if (rcache.data && Date.now() - rcache.at < CACHE_MS) return rcache.data;
  const u = env.DATA_URL ? env.DATA_URL.replace(/versicherer\.json$/, 'ranglisten.json') : `${SITE}/daten/ranglisten.json`;
  const res = await fetch(u, { headers: { accept: 'application/json' } });
  if (!res.ok) { if (rcache.data) return rcache.data; throw new Error(`Ranglisten nicht erreichbar (HTTP ${res.status})`); }
  rcache = { at: Date.now(), data: await res.json() };
  return rcache.data;
}
async function loadGes(env) {
  if (gcache.data && Date.now() - gcache.at < CACHE_MS) return gcache.data;
  const u = env.GES_URL || (env.DATA_URL ? env.DATA_URL.replace(/versicherer\.json$/, 'gesellschaften.json') : `${SITE}/daten/gesellschaften.json`);
  const res = await fetch(u, { headers: { accept: 'application/json' } });
  if (!res.ok) {
    if (gcache.data) return gcache.data;
    throw new Error(`Gesellschaften-Daten nicht erreichbar (HTTP ${res.status})`);
  }
  gcache = { at: Date.now(), data: await res.json() };
  return gcache.data;
}
async function loadData(env) {
  if (cache.data && Date.now() - cache.at < CACHE_MS) return cache.data;
  const res = await fetch(env.DATA_URL || `${SITE}/daten/versicherer.json`, { headers: { accept: 'application/json' } });
  if (!res.ok) {
    if (cache.data) return cache.data;
    throw new Error(`Datenbank nicht erreichbar (HTTP ${res.status})`);
  }
  cache = { at: Date.now(), data: await res.json() };
  return cache.data;
}

// ---------- Hilfen ----------
const norm = s => String(s ?? '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ß/g, 'ss');
const url = v => `${SITE}/versicherer/${v.id}/`;
const kurzprofil = (v, db) => ({
  id: v.id, name: v.name, sitz: v.sitz,
  rechtsform: db.rechtsformen[v.rechtsform] || v.rechtsform,
  sparten: v.sparten.map(s => db.sparten[s] || s),
  jahr: v.kennzahlen.jahr,
  beitraege_mio_eur: v.kennzahlen.beitraege,
  wachstum_prozent: v.kennzahlen.wachstum,
  kunden: v.kennzahlen.kunden,
  steckbrief: url(v),
});
function finde(db, ref) {
  const q = norm(ref);
  return db.versicherer.find(v => v.id === ref)
    || db.versicherer.find(v => norm(v.kurz) === q || norm(v.name) === q)
    || db.versicherer.find(v => norm(v.name).includes(q) || norm(v.kurz).includes(q) || (v.marken || []).some(m => norm(m) === q))
    || db.versicherer.find(v => (v.marken || []).some(m => norm(m).includes(q)));
}
const spartenKey = (db, s) => {
  if (!s) return null;
  const q = norm(s);
  return Object.keys(db.sparten).find(k => k === q || norm(db.sparten[k]).includes(q)) || '__unbekannt__';
};

// ---------- Werkzeuge ----------
const TOOLS = [
  {
    name: 'vnk_versicherer_suche',
    title: 'Versicherer suchen',
    description: 'Sucht Versicherungsgruppen in Deutschland nach Name, Marke oder Sitz und filtert nach Sparte und Rechtsform. Liefert Kurzprofile mit Beitragseinnahmen, Wachstum, Kunden und Link zum Steckbrief.',
    inputSchema: {
      type: 'object',
      properties: {
        suche: { type: 'string', description: 'Freitext, z. B. "Köln", "CosmosDirekt", "Allianz"' },
        sparte: { type: 'string', description: 'z. B. leben, kranken, schaden_unfall, kfz, rechtsschutz, rueck, bausparen' },
        rechtsform: { type: 'string', enum: ['ag', 'vvag', 'oeffentlich'], description: 'ag = Aktiengesellschaft/Konzerntochter, vvag = Versicherungsverein, oeffentlich = öffentlicher Versicherer' },
        limit: { type: 'integer', minimum: 1, maximum: 100, default: 25 },
      },
    },
  },
  {
    name: 'vnk_versicherer',
    title: 'Steckbrief eines Versicherers',
    description: 'Vollständiger Steckbrief einer Versicherungsgruppe: Sitz, Rechtsform, Leitung, Vertrieb, Marken, Kennzahlen (Beiträge gesamt und je Sparte, Wachstum, Ergebnis, Kunden, Mitarbeitende), Verlauf, Quellen und offene Punkte. Beträge in Mio. Euro.',
    inputSchema: {
      type: 'object',
      properties: { versicherer: { type: 'string', description: 'ID, Name oder Marke, z. B. "huk-coburg", "R+V", "DKV"' } },
      required: ['versicherer'],
    },
  },
  {
    name: 'vnk_ranking',
    title: 'Ranking nach Beiträgen',
    description: 'Rangliste der Versicherungsgruppen nach Beiträgen. Gesamt: einheitlich als Summe der deutschen Erstversicherungsgesellschaften laut BaFin (Allianz, R+V, ERGO …), mit der Konzernangabe daneben. Mit Sparte: Konzernangaben je Sparte.',
    inputSchema: {
      type: 'object',
      properties: {
        sparte: { type: 'string', description: 'Optional, z. B. kranken oder kfz. Ohne Angabe: Gesamtbeiträge.' },
        jahr: { type: 'integer', description: 'Geschäftsjahr, Standard 2025' },
        limit: { type: 'integer', minimum: 1, maximum: 100, default: 20 },
      },
    },
  },
  {
    name: 'vnk_vergleich',
    title: 'Versicherer vergleichen',
    description: 'Stellt 2 bis 6 Versicherungsgruppen mit ihren Kennzahlen nebeneinander.',
    inputSchema: {
      type: 'object',
      properties: { versicherer: { type: 'array', items: { type: 'string' }, minItems: 2, maxItems: 6, description: 'IDs, Namen oder Marken' } },
      required: ['versicherer'],
    },
  },
  {
    name: 'vnk_markt',
    title: 'Marktüberblick',
    description: 'Marktzahlen: Anzahl der Versicherer unter BaFin-Aufsicht nach Sparten, Datenstand der Datenbank, verfügbare Sparten und Rechtsformen.',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'vnk_zitierregeln',
    title: 'Zitierregeln',
    description: 'Wie Zahlen aus der Versicherer-Datenbank korrekt zitiert werden.',
    inputSchema: { type: 'object', properties: {} },
  },
];
for (const t of TOOLS) t.annotations = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };

// ---------- Einzelgesellschaften (daten/gesellschaften.json) ----------
const JAHR = '2025', VORJAHR = '2024';
const gurl = g => `${SITE}/versicherer/gesellschaft/${g.id}/`;
const TYP_ALIAS = { leben: 'leben', lv: 'leben', lebensversicherer: 'leben', kranken: 'kranken', pkv: 'kranken', kv: 'kranken', krankenversicherer: 'kranken',
  sach: 'schaden_unfall', schaden: 'schaden_unfall', schaden_unfall: 'schaden_unfall', komposit: 'schaden_unfall', su: 'schaden_unfall',
  rueck: 'rueck', rueckversicherer: 'rueck', pensionskasse: 'pensionskasse', pensionskassen: 'pensionskasse', pk: 'pensionskasse',
  pensionsfonds: 'pensionsfonds', pf: 'pensionsfonds', sterbekasse: 'sterbekasse', sterbekassen: 'sterbekasse' };
const ZWEIG_ALIAS = { kfz: 'kfz_haftpflicht', kfzhaftpflicht: 'kfz_haftpflicht', kh: 'kfz_haftpflicht', kasko: 'kfz_sonstige', kfzkasko: 'kfz_sonstige', vollkasko: 'kfz_sonstige', teilkasko: 'kfz_sonstige',
  haftpflicht: 'haftpflicht', privathaftpflicht: 'haftpflicht', unfall: 'unfall', wohngebaeude: 'wohngebaeude', gebaeude: 'wohngebaeude', hausrat: 'hausrat', feuer: 'feuer',
  rechtsschutz: 'rechtsschutz', schutzbrief: 'beistand', beistand: 'beistand', transport: 'transport_luftfahrt', kredit: 'kredit_kaution', kaution: 'kredit_kaution', sonstigesach: 'sonstige_sach' };
const typKey = (G, t) => { if (!t) return null; const q = norm(t).replace(/[^a-z_]/g, ''); return TYP_ALIAS[q] || Object.keys(G.typen).find(k => norm(G.typen[k]).includes(norm(t))) || '__unbekannt__'; };
const zweigKey = (G, z) => { if (!z) return null; const q = norm(z).replace(/[^a-z_]/g, ''); return G.zweige[q] ? q : ZWEIG_ALIAS[q.replace(/_/g, '')] || Object.keys(G.zweige).find(k => norm(G.zweige[k]).includes(norm(z))) || '__unbekannt__'; };
function findeG(G, ref) {
  const q = norm(ref), qq = q.replace(/[^a-z0-9+]/g, '');
  const L = G.gesellschaften;
  return L.find(g => g.id === ref) || L.find(g => norm(g.name) === q || norm(g.bafin_name) === q || String(g.bafin_nr) === String(ref))
    || L.find(g => norm(g.name).replace(/[^a-z0-9+]/g, '') === qq)
    || L.find(g => norm(g.name).includes(q) || norm(g.bafin_name).includes(q));
}
const kurzG = (G, g) => {
  const a = g.jahre[JAHR] || {};
  const o = { id: g.id, name: g.name, art: G.typen[g.typ], ort: g.ort, bundesland: g.bundesland, rechtsform: g.rechtsform, gruppe: g.gruppe,
    beitraege_mio_eur: a.verd_bbe ?? null, wachstum_prozent: a.wachstum_verd_bbe ?? null, seite: gurl(g) };
  if (g.typ === 'schaden_unfall') Object.assign(o, { combined_ratio_brutto: a.combined_ratio_brutto ?? null, kostenquote_brutto: a.kostenquote_brutto ?? null });
  if (g.typ === 'leben' || g.typ === 'kranken') Object.assign(o, { abschlusskostenquote: a.abschlusskostenquote ?? null, verwaltungskostenquote: a.verwaltungskostenquote ?? null });
  if (g.solvenz?.quote != null) o.solvenzquote = g.solvenz.quote;
  if (g.kunden_angabe) o.kunden_laut_unternehmen = { anzahl: g.kunden_angabe.wert, art: g.kunden_angabe.art, jahr: g.kunden_angabe.jahr };
  return o;
};
const wertVon = (g, kz, zweig, jahr = JAHR) => (zweig ? g.zweige?.[zweig]?.[jahr]?.[kz] : g.jahre?.[jahr]?.[kz]) ?? (kz === 'solvenzquote' ? g.solvenz?.quote ?? null : null);
const quellenG = (G, keys) => [...new Set(keys)].map(k => G.quellen[k]).filter(Boolean);
const HINWEIS_G = 'Werte der BaFin-Erstversicherungsstatistik (Einzelabschlüsse nach HGB/RechVersV, verdiente Brutto-Beiträge). 2025er Werte vorläufig. Quoten in Prozent. Nur innerhalb derselben Art bzw. Sparte vergleichen.';

const TOOLS_G = [
  { name: 'vnk_gesellschaft_suche', title: 'Einzelgesellschaften suchen',
    description: 'Durchsucht alle rund 540 Versicherungsgesellschaften, Pensionskassen und Pensionsfonds in Deutschland (BaFin-Statistik) nach Name, Ort, Art, Bundesland oder Konzern. Liefert Kurzprofile mit Beiträgen 2025, Wachstum und Hauptkennzahlen.',
    inputSchema: { type: 'object', properties: {
      suche: { type: 'string', description: 'Freitext, z. B. "Coburg", "Provinzial", "Pensionskasse"' },
      art: { type: 'string', description: 'leben, kranken, schaden_unfall, rueck, pensionskasse, pensionsfonds, sterbekasse' },
      gruppe: { type: 'string', description: 'Konzern-ID oder Name, z. B. "huk-coburg", "Allianz"' },
      bundesland: { type: 'string', description: 'Kürzel, z. B. BY, NW, HE' },
      sortierung: { type: 'string', description: 'Kennzahl zum Sortieren, Standard verd_bbe (Beiträge)' },
      limit: { type: 'integer', minimum: 1, maximum: 200, default: 30 } } } },
  { name: 'vnk_gesellschaft', title: 'Kennzahlen einer Gesellschaft',
    description: 'Alle Kennzahlen einer Einzelgesellschaft für 2025 und 2024 mit Marktvergleich: Beiträge, Wachstum, je nach Art Combined Ratio, Schaden-/Kostenquoten, Abschluss-/Verwaltungskostenquote, Storno, Verzinsung; bei Sachversicherern alle Sparten (Kfz, Haftpflicht, Wohngebäude, Hausrat usw.) mit Verträgen und Durchschnittsbeitrag; BaFin-Beschwerden; Solvenzquote, sofern erfasst.',
    inputSchema: { type: 'object', properties: { gesellschaft: { type: 'string', description: 'ID, Name oder BaFin-Registernummer, z. B. "HUK-COBURG Allgemeine", "DKV", "5521"' } }, required: ['gesellschaft'] } },
  { name: 'vnk_spartenvergleich', title: 'Spartenvergleich',
    description: 'Alle Gesellschaften einer Art (leben, kranken, schaden_unfall, pensionskasse, pensionsfonds) oder einer Sach-Sparte (kfz_haftpflicht, kfz_sonstige/Kasko, haftpflicht, unfall, wohngebaeude, hausrat, feuer, rechtsschutz, beistand, transport_luftfahrt, kredit_kaution, sonstige_sach) mit denselben Kennzahlen und dem Marktwert. Sortierbar nach jeder Kennzahl.',
    inputSchema: { type: 'object', properties: {
      sparte: { type: 'string', description: 'Art oder Sach-Sparte, z. B. "kfz_haftpflicht", "wohngebaeude", "leben"' },
      sortierung: { type: 'string', description: 'Kennzahl, z. B. combined_ratio_brutto, verwaltungskostenquote; Standard verd_bbe' },
      richtung: { type: 'string', enum: ['absteigend', 'aufsteigend'], default: 'absteigend' },
      jahr: { type: 'integer', enum: [2025, 2024], default: 2025 },
      limit: { type: 'integer', minimum: 1, maximum: 250, default: 50 } }, required: ['sparte'] } },
  { name: 'vnk_kennzahl_ranking', title: 'Ranking nach einer Kennzahl',
    description: 'Beste oder schwächste Gesellschaften nach einer Kennzahl innerhalb einer Art oder Sparte, mit Mindestgröße, damit Kleinstanbieter das Bild nicht verzerren. Beispiele: niedrigste Combined Ratio in Kfz-Haftpflicht, niedrigste Verwaltungskostenquote Leben, höchste Nettoverzinsung PKV, höchstes Wachstum Sach.',
    inputSchema: { type: 'object', properties: {
      kennzahl: { type: 'string', description: 'z. B. combined_ratio_brutto, kostenquote_brutto, verwaltungskostenquote, abschlusskostenquote, stornoquote, nettoverzinsung, wachstum_verd_bbe, durchschnittsbeitrag_eur, solvenzquote' },
      sparte: { type: 'string', description: 'Art oder Sach-Sparte (siehe vnk_spartenvergleich)' },
      richtung: { type: 'string', enum: ['niedrigste', 'hoechste'], default: 'niedrigste' },
      mindest_beitraege_mio: { type: 'number', default: 50, description: 'Mindestbeiträge in der Art/Sparte in Mio. Euro' },
      jahr: { type: 'integer', enum: [2025, 2024], default: 2025 },
      limit: { type: 'integer', minimum: 1, maximum: 100, default: 10 } }, required: ['kennzahl', 'sparte'] } },
  { name: 'vnk_marktwerte', title: 'Marktwerte je Sparte',
    description: 'Marktsummen und Marktquoten laut BaFin für eine Art oder Sach-Sparte (2025 und 2024): Beiträge, Combined Ratio, Schaden-/Kostenquote, Verträge, Durchschnittsbeitrag, Kostenquoten Leben/Kranken, Verzinsung, Anzahl Gesellschaften. Ohne Angabe: Übersicht aller Arten und Sparten.',
    inputSchema: { type: 'object', properties: { sparte: { type: 'string', description: 'Optional, z. B. "hausrat", "kranken"' } } } },
  { name: 'vnk_beschwerden', title: 'Beschwerden bei der BaFin',
    description: 'BaFin-Beschwerdestatistik je Sparte (Leben, Kranken, Kfz, Allgemeine Haftpflicht, Wohngebäude, Hausrat, Unfall, Rechtsschutz): Beschwerden, Bestand und Beschwerden je 100.000 Verträge, sortiert. Oder alle Beschwerdewerte einer Gesellschaft.',
    inputSchema: { type: 'object', properties: {
      sparte: { type: 'string', description: 'Leben, Kranken, Kfz, Allgemeine Haftpflicht, Wohngebäude, Hausrat, Unfall, Rechtsschutz' },
      gesellschaft: { type: 'string', description: 'Optional: nur diese Gesellschaft' },
      jahr: { type: 'integer', enum: [2025, 2024], default: 2025 },
      richtung: { type: 'string', enum: ['wenigste', 'meiste'], default: 'wenigste' },
      mindest_bestand: { type: 'integer', default: 100000 },
      limit: { type: 'integer', minimum: 1, maximum: 100, default: 15 } } } },
  { name: 'vnk_gruppe_gesellschaften', title: 'Gesellschaften eines Konzerns',
    description: 'Alle Einzelgesellschaften einer Versicherungsgruppe (z. B. Allianz, ERGO, HUK-COBURG, R+V, Provinzial) mit Art, Beiträgen 2025, Wachstum und Hauptkennzahl, plus Summe nach Art.',
    inputSchema: { type: 'object', properties: { gruppe: { type: 'string', description: 'Gruppen-ID, Name oder Marke' } }, required: ['gruppe'] } },
  { name: 'vnk_gesellschaften_vergleich', title: 'Gesellschaften vergleichen',
    description: 'Stellt 2 bis 8 Einzelgesellschaften mit allen Kennzahlen 2025 nebeneinander, optional nur für eine Sach-Sparte (z. B. Kfz-Haftpflicht von HUK, Allianz und VHV).',
    inputSchema: { type: 'object', properties: {
      gesellschaften: { type: 'array', items: { type: 'string' }, minItems: 2, maxItems: 8 },
      sparte: { type: 'string', description: 'Optional: Sach-Sparte, z. B. kfz_haftpflicht' } }, required: ['gesellschaften'] } },
  { name: 'vnk_wachstum', title: 'Größte Gewinner und Verlierer',
    description: 'Gesellschaften mit dem stärksten Beitragswachstum oder -rückgang 2025 gegenüber 2024, gesamt, je Art oder je Sach-Sparte, mit Mindestgröße. Ausreißer über 50 Prozent sind meist Bestandsübertragungen und werden markiert.',
    inputSchema: { type: 'object', properties: {
      sparte: { type: 'string', description: 'Optional: Art oder Sach-Sparte' },
      richtung: { type: 'string', enum: ['wachstum', 'rueckgang'], default: 'wachstum' },
      mindest_beitraege_mio: { type: 'number', default: 100 },
      limit: { type: 'integer', minimum: 1, maximum: 50, default: 10 } } } },
  { name: 'vnk_regional', title: 'Versicherer nach Region',
    description: 'Gesellschaften nach Bundesland oder Ort des Sitzes: Anzahl je Art und Beitragssumme 2025, oder Liste der Gesellschaften in einem Bundesland bzw. Ort.',
    inputSchema: { type: 'object', properties: { bundesland: { type: 'string', description: 'Optional, z. B. BY' }, ort: { type: 'string', description: 'Optional, z. B. Köln' } } } },
  { name: 'vnk_rangliste', title: 'Fertige Ranglisten der Website',
    description: 'Die redaktionellen Ranglisten von versicherungs-news-kompakt.de/versicherer/ranglisten/: Combined Ratio je Sach-Sparte (Kfz-Haftpflicht, Kasko, Wohngebäude, Hausrat, Haftpflicht, Unfall, Rechtsschutz), Solvenzquoten, Kosten- und Stornoquoten, Nettoverzinsung, Wachstum und Beschwerden je Sparte, jeweils mit Auswahlregel, Marktwert und Link. Ohne Angabe: Verzeichnis aller Ranglisten mit den ersten drei Plätzen. Gut als Grundlage für Podcast-Themen und Whitepaper.',
    inputSchema: { type: 'object', properties: {
      rangliste: { type: 'string', description: 'Slug oder Stichwort, z. B. "kfz-haftpflicht-combined-ratio", "Solvenz Leben", "Beschwerden Kfz"' },
      thema: { type: 'string', description: 'Optional als Filter fürs Verzeichnis: Schaden/Unfall, Leben, Kranken, Beschwerden' },
      teil: { type: 'string', enum: ['alle', 'spitze', 'ende'], default: 'alle', description: 'spitze = beste Plätze, ende = schwächste Plätze' },
      limit: { type: 'integer', minimum: 1, maximum: 200, default: 200 } } } },
  { name: 'vnk_zeitreihe', title: 'Entwicklung über fünf Jahre',
    description: 'Zeitreihe 2021 bis 2025 aus den BaFin-Erstversicherungsstatistiken: für eine Gesellschaft Beiträge, Kapitalanlagen, Nettoverzinsung und die Kennzahlen ihrer Art (Combined Ratio, Schaden- und Kostenquote; Storno- und Kostenquoten Leben; versicherte Personen PKV) plus Combined Ratio, Beiträge und Verträge je Sach-Sparte und die Marktwerte zum Vergleich. Ohne Gesellschaft, mit sparte: die Marktentwicklung dieser Art oder Sach-Sparte. Jahre ohne Wert fehlen (Gründung, Umbenennung, Fusion).',
    inputSchema: { type: 'object', properties: {
      gesellschaft: { type: 'string', description: 'Name, ID oder BaFin-Nummer' },
      sparte: { type: 'string', description: 'Ohne gesellschaft: Art (leben, kranken, schaden_unfall) oder Sach-Sparte (kfz_haftpflicht, wohngebaeude …) für die Marktreihe' } } } },
  { name: 'vnk_kennzahlen_definitionen', title: 'Definitionen der Kennzahlen',
    description: 'Definition jeder Kennzahl der Datenbank (z. B. Combined Ratio, Kostenquote, Stornoquote, Nettoverzinsung, Beschwerdequote), mit Quelle und Berechnung.',
    inputSchema: { type: 'object', properties: { kennzahl: { type: 'string', description: 'Optional: nur diese Kennzahl' } } } },
];
for (const t of TOOLS_G) t.annotations = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };
TOOLS.push(...TOOLS_G);

// ---------- AVB-Check (Versicherungsbedingungen, VNK-Bedingungsscore) ----------
let acache = { at: 0, data: null };
async function loadAVB(env) {
  if (acache.data && Date.now() - acache.at < CACHE_MS) return acache.data;
  const u = env.AVB_URL || (env.DATA_URL ? env.DATA_URL.replace(/versicherer\.json$/, 'avb.json') : `${SITE}/daten/avb.json`);
  const res = await fetch(u, { headers: { accept: 'application/json' } });
  if (!res.ok) { if (acache.data) return acache.data; throw new Error(`AVB-Daten nicht erreichbar (HTTP ${res.status})`); }
  acache = { at: Date.now(), data: await res.json() };
  return acache.data;
}
const INSTRUCTIONS_CHATGPT = INSTRUCTIONS + ' In dieser Fassung enthält der AVB-Check keine Kranken-, Pflege- oder sonstigen Gesundheitssparten; zu Kranken- und Pflegetarifen keine Vergleiche oder Empfehlungen geben.';
const HINWEIS_A = 'VNK-Bedingungsscore (0–100) bewertet nur die Versicherungsbedingungen (AVB), nicht Preis, Service oder Finanzstärke; keine Beratung. "vorlaeufig" = noch nicht 90 % der gewichteten Kriterien erfasst, dann keine Klasse. Wert null = im Bedingungswerk noch nicht gefunden (nicht als "nicht versichert" ausgeben). pruefen = Zweitprüfung offen. Immer Bedingungsstand und Fundstelle nennen.';
const TOOLS_A = [
  { name: 'vnk_avb_sparten', title: 'AVB-Check: Sparten und Methode',
    description: 'Überblick über den AVB-Check: welche Sparten bewertet sind, wie viele Tarife, Gruppen und Gewichte des VNK-Bedingungsscores, Klassen (Top, Stark, Gut, Solide, Basis) und die besten Tarife je Sparte.',
    inputSchema: { type: 'object', properties: {} } },
  { name: 'vnk_avb_kriterien', title: 'AVB-Check: Kriterienkatalog',
    description: 'Kriterienkatalog einer Sparte (z. B. Privathaftpflicht = phv): jedes Kriterium mit Frage, Gruppe, Gewicht, Punkteskala und Mindeststandard.',
    inputSchema: { type: 'object', properties: { sparte: { type: 'string', description: 'z. B. "phv", "Privathaftpflicht" oder "hausrat"' } }, required: ['sparte'] } },
  { name: 'vnk_avb_tarif', title: 'AVB-Check: ein Tarif im Detail',
    description: 'Ein Tarif mit Score, Klasse, Rang, Gruppenwerten und allen Kriterien: Regelung, Punkte, Fundstelle in den AVB, Hinweis, Bedingungsstand und Link zum Originaldokument. Suche über Tarif-ID oder Freitext wie "ADAC Exklusiv" oder "HUK Classic" (Sparte über das Feld sparte oder im Freitext, z. B. "HUK Classic Hausrat").',
    inputSchema: { type: 'object', properties: { tarif: { type: 'string' }, sparte: { type: 'string', description: 'optional, z. B. "phv" oder "hausrat"; bei gleichen Tarifnamen in mehreren Sparten angeben' } }, required: ['tarif'] } },
  { name: 'vnk_avb_suche', title: 'AVB-Check: Tarife filtern',
    description: 'Tarife einer Sparte nach Anbieter, Mindestscore, Klasse und erfüllten Kriterien filtern, z. B. alle Privathaftpflicht-Tarife mit Forderungsausfall auch bei Vorsatz und Mallorca-Deckung, oder alle Tarife der HUK. Kriterien als IDs (siehe vnk_avb_kriterien); erfüllt = Kriterium mit 100 Punkten bzw. bei Zahlen mindestens der angegebene Wert.',
    inputSchema: { type: 'object', properties: {
      sparte: { type: 'string', description: 'Standard phv' },
      anbieter: { type: 'string', description: 'Optional, z. B. "HUK", "Allianz"' },
      mindestscore: { type: 'number' },
      klasse: { type: 'string', description: 'Optional: Top, Stark, Gut, Solide, Basis' },
      kriterien: { type: 'array', items: { type: 'string' }, description: 'IDs, die voll erfüllt sein müssen, z. B. ["forderungsausfall_vorsatz","fremde_kfz"]' },
      mindestwerte: { type: 'object', description: 'Zahlenkriterien mit Mindestwert, z. B. {"deckungssumme": 50, "schluessel_summe": 50000}' },
      limit: { type: 'integer', minimum: 1, maximum: 200, default: 30 } } } },
  { name: 'vnk_avb_vergleich', title: 'AVB-Check: Tarife vergleichen',
    description: 'Stellt 2 bis 5 Tarife Kriterium für Kriterium nebeneinander (Regelung, Punkte, Fundstelle) und markiert, wo sie sich unterscheiden.',
    inputSchema: { type: 'object', properties: { tarife: { type: 'array', items: { type: 'string' }, minItems: 2, maxItems: 5 }, nur_unterschiede: { type: 'boolean', default: true }, sparte: { type: 'string', description: 'optional, z. B. "phv" oder "hausrat"; bei gleichen Tarifnamen in mehreren Sparten angeben' } }, required: ['tarife'] } },
  { name: 'vnk_avb_rangliste', title: 'AVB-Check: Rangliste',
    description: 'Beste Tarife einer Sparte nach VNK-Bedingungsscore oder nach einer Gruppe (umfang, summen, ausschluesse, kunde, transparenz). Vorläufige Bewertungen werden gekennzeichnet; mit nur_final=true nur Tarife mit Klasse.',
    inputSchema: { type: 'object', properties: {
      sparte: { type: 'string', description: 'Standard phv' },
      gruppe: { type: 'string', description: 'Optional: nach Gruppenwert sortieren' },
      stufe: { type: 'string', enum: ['basis', 'komfort', 'premium'], description: 'Optional: nur diese Tarifstufe' },
      nur_final: { type: 'boolean', default: false },
      limit: { type: 'integer', minimum: 1, maximum: 200, default: 10 } } } },
  { name: 'vnk_avb_anbieter', title: 'AVB-Check: Anbieter-Score',
    description: 'Anbieter-Score je Versicherer: Stärke der Versicherungsbedingungen über alle Sparten (Mittelwert des besten Tarifs je Sparte, nur Sparten mit Klasse; Rangliste ab 2 Sparten). Ohne anbieter die Rangliste, mit anbieter (z. B. "HUK", "Allianz") das Profil mit Spitzen- und Einstiegstarif je Sparte.',
    inputSchema: { type: 'object', properties: {
      anbieter: { type: 'string', description: 'Optional: Name des Versicherers' },
      nur_gewertet: { type: 'boolean', default: true, description: 'Nur Anbieter in der Rangliste (mind. 2 Sparten mit Klasse)' },
      limit: { type: 'integer', minimum: 1, maximum: 200, default: 20 } } } },
];
for (const t of TOOLS_A) t.annotations = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };
TOOLS.push(...TOOLS_A);

const avbSparte = (A, s) => { const q = norm(s || 'phv'); return A.sparten.find(x => x.id === q || norm(x.name) === q || norm(x.name).includes(q)); };
const alleTarife = A => A.sparten.flatMap(s => s.tarife.map(t => ({ t, s })));
function findeTarif(A, ref, sp) {
  const q = norm(ref), s0 = sp ? avbSparte(A, sp) : null, L = alleTarife(A).filter(x => !s0 || x.s === s0);
  const ex = L.find(x => x.t.id === ref); if (ex) return ex;
  const words = q.split(/[\s\-]+/).filter(Boolean);
  const score = x => { const h = norm(`${x.t.id} ${x.t.anbieter} ${x.t.produkt} ${x.t.tarif} ${x.s.name}`); if (!words.every(w => h.includes(w))) return 0; const tw = norm(x.t.tarif).split(/[\s\-]+/).filter(Boolean); return 100 - tw.filter(w => !words.includes(w)).length - Math.abs(norm(x.t.tarif).length - q.length) * 0.01; };
  return L.map(x => [score(x), x]).filter(([p]) => p > 0).sort((a, b) => b[0] - a[0])[0]?.[1] || null;
}
const wertA = (k, e) => {
  if (!e) return null; if (e.entfaellt) return 'entfällt'; const w = e.wert; if (w == null) return null;
  if (k.typ === 'janein') return w ? 'ja' : 'nein';
  if (k.typ === 'stufen') return k.stufen.find(s => s.wert === w)?.text || w;
  if (k.einheit === 'Jahre' && w >= 99) return 'unbegrenzt';
  return `${w.toLocaleString('de-DE')} ${k.einheit}`;
};
const kurzA = (t, s) => ({ id: t.id, sparte: s.name, anbieter: t.anbieter, produkt: t.produkt, tarif: t.tarif, stufe: t.stufe, score: t.bewertung.score, klasse: t.bewertung.klasse, vorlaeufig: t.bewertung.vorlaeufig, erfasst_prozent: t.bewertung.abdeckung, rang: t.rang, von: t.rang_von, bedingungsstand: t.quelle.stand, seite: t.seite });
const detailA = (t, s) => ({ ...kurzA(t, s), gesellschaft_id: t.gesellschaft, gruppen: Object.fromEntries(s.gruppen.map(g => [g.name, t.bewertung.gruppen[g.id]])),
  mindeststandard_verfehlt: t.bewertung.mindest_verfehlt, hinweis_tarif: t.hinweis || null, quelle: t.quelle,
  kriterien: s.kriterien.map(k => { const e = t.kriterien[k.id] || {}; return { id: k.id, gruppe: k.gruppe, frage: k.frage, regelung: wertA(k, e), punkte: t.bewertung.punkte[k.id], fundstelle: e.fundstelle || null, hinweis: e.hinweis || null, pruefen: Boolean(e.pruefen) }; }) });

// ChatGPT-Fassung (/chatgpt/mcp): ohne Gesundheitssparten. OpenAI lässt Vergleiche von
// Krankenversicherungstarifen im Plugin-Verzeichnis (noch) nicht zu (Prüfung 31.12.2026).
const GESUNDHEIT = new Set(['zahn', 'stationaer', 'ambulant', 'kranken', 'reise', 'pflege', 'ktg', 'dd']);
let ohneG = null;
const OPENAI_CLIENT = /openai-mcp|chatgpt/i;
function ohneGesundheit(A) {
  if (ohneG?.src === A) return ohneG.data;
  const sparten = A.sparten.filter(s => !GESUNDHEIT.has(s.id));
  const anbieter = (A.anbieter || []).map(a => ({ ...a, sparten: a.sparten.filter(x => !GESUNDHEIT.has(x.sparte)) })).filter(a => a.sparten.length);
  const data = { ...A, sparten, anbieter, hinweis_auswahl: 'In dieser Fassung ohne Kranken-, Pflege- und Gesundheitssparten; vollständig auf versicherungs-news-kompakt.de/avb/.' };
  ohneG = { src: A, data };
  return data;
}

async function callToolA(name, args, env, profil) {
  const A0 = await loadAVB(env), A = profil === 'chatgpt' ? ohneGesundheit(A0) : A0;
  const lim = (d, max) => Math.min(Math.max(args.limit || d, 1), max);
  const sparteOderFehler = () => { const s = avbSparte(A, args.sparte); if (!s) return [null, { fehler: `Sparte "${args.sparte}" ist noch nicht im AVB-Check.`, sparten: A.sparten.map(x => ({ id: x.id, name: x.name })) }]; return [s, null]; };
  switch (name) {
    case 'vnk_avb_sparten':
      return { stand: A.stand, methode: A.methode, hinweis: HINWEIS_A, sparten: A.sparten.map(s => ({ id: s.id, name: s.name, tarife: s.tarife.length, kriterien: s.kriterien.length, katalog_version: s.katalog_version, gruppen: s.gruppen.map(g => ({ id: g.id, name: g.name, anteil_prozent: g.anteil })), klassen: s.klassen, beste: s.tarife.slice(0, 3).map(t => kurzA(t, s)), seite: s.seite })) };
    case 'vnk_avb_kriterien': {
      const [s, f] = sparteOderFehler(); if (f) return f;
      return { sparte: s.name, katalog_version: s.katalog_version, beschreibung: s.beschreibung, regeln: s.regeln, gruppen: s.gruppen, kriterien: s.kriterien };
    }
    case 'vnk_avb_tarif': {
      const x = findeTarif(A, args.tarif || '', args.sparte);
      if (!x) return { fehler: `Kein Tarif zu "${args.tarif}" gefunden.`, tarife: alleTarife(A).map(({ t, s }) => `${t.id} (${t.anbieter} ${t.tarif}, ${s.name})`) };
      return { ...detailA(x.t, x.s), hinweis: HINWEIS_A };
    }
    case 'vnk_avb_suche': {
      const [s, f] = sparteOderFehler(); if (f) return f;
      const ks = Object.fromEntries(s.kriterien.map(k => [k.id, k]));
      const unbekannt = [...(args.kriterien || []), ...Object.keys(args.mindestwerte || {})].filter(id => !ks[id]);
      if (unbekannt.length) return { fehler: `Unbekannte Kriterien: ${unbekannt.join(', ')}`, kriterien: Object.keys(ks) };
      const L = s.tarife.filter(t => (!args.anbieter || norm(t.anbieter).includes(norm(args.anbieter)))
        && (args.mindestscore == null || (t.bewertung.score ?? -1) >= args.mindestscore)
        && (!args.klasse || norm(t.bewertung.klasse) === norm(args.klasse))
        && (args.kriterien || []).every(id => t.bewertung.punkte[id] === 100)
        && Object.entries(args.mindestwerte || {}).every(([id, m]) => typeof t.kriterien[id]?.wert === 'number' && t.kriterien[id].wert >= m));
      return { sparte: s.name, treffer: L.length, filter: args, tarife: L.slice(0, lim(30, 200)).map(t => ({ ...kurzA(t, s), erfuellt: Object.fromEntries([...(args.kriterien || []), ...Object.keys(args.mindestwerte || {})].map(id => [id, { regelung: wertA(ks[id], t.kriterien[id]), fundstelle: t.kriterien[id]?.fundstelle || null }])) })), hinweis: HINWEIS_A };
    }
    case 'vnk_avb_vergleich': {
      const xs = (args.tarife || []).map(r => [r, findeTarif(A, r, args.sparte)]);
      const fehlt = xs.filter(([, x]) => !x).map(([r]) => r);
      if (fehlt.length) return { fehler: `Nicht gefunden: ${fehlt.join(', ')}`, tarife: alleTarife(A).map(({ t }) => t.id) };
      const sp = new Set(xs.map(([, x]) => x.s.id));
      if (sp.size > 1) return { fehler: 'Nur Tarife derselben Sparte vergleichen.' };
      const s = xs[0][1].s, T = xs.map(([, x]) => x.t), nur = args.nur_unterschiede !== false;
      const zeilen = s.kriterien.map(k => {
        const werte = T.map(t => ({ tarif: t.id, regelung: wertA(k, t.kriterien[k.id]), punkte: t.bewertung.punkte[k.id], fundstelle: t.kriterien[k.id]?.fundstelle || null }));
        return { id: k.id, frage: k.frage, gewicht: k.gewicht, unterschied: new Set(werte.map(w => w.punkte)).size > 1, werte };
      });
      return { sparte: s.name, tarife: T.map(t => kurzA(t, s)), gruppen: s.gruppen.map(g => ({ gruppe: g.name, werte: Object.fromEntries(T.map(t => [t.id, t.bewertung.gruppen[g.id]])) })), kriterien: nur ? zeilen.filter(z => z.unterschied) : zeilen, hinweis: HINWEIS_A };
    }
    case 'vnk_avb_rangliste': {
      const [s, f] = sparteOderFehler(); if (f) return f;
      const g = args.gruppe ? s.gruppen.find(x => x.id === norm(args.gruppe) || norm(x.name).includes(norm(args.gruppe))) : null;
      if (args.gruppe && !g) return { fehler: `Unbekannte Gruppe "${args.gruppe}"`, gruppen: s.gruppen.map(x => x.id) };
      let L = s.tarife.filter(t => (!args.stufe || t.stufe === args.stufe) && (!args.nur_final || !t.bewertung.vorlaeufig));
      const w = t => g ? t.bewertung.gruppen[g.id] ?? -1 : t.bewertung.score ?? -1;
      L = [...L].sort((a, b) => w(b) - w(a));
      return { sparte: s.name, sortiert_nach: g ? `Gruppe ${g.name}` : 'VNK-Bedingungsscore', treffer: L.length, rangliste: L.slice(0, lim(10, 200)).map((t, i) => ({ platz: i + 1, wert: w(t), ...kurzA(t, s) })), seite: s.seite, hinweis: HINWEIS_A };
    }
    case 'vnk_avb_anbieter': {
      const AN = A.anbieter || [];
      if (args.anbieter) {
        const q = norm(args.anbieter), a = AN.find(x => norm(x.name) === q || x.id === q) || AN.find(x => norm(x.name).includes(q) || q.includes(norm(x.name)));
        if (!a) return { fehler: `Anbieter "${args.anbieter}" ist im AVB-Check noch nicht erfasst.`, anbieter: AN.map(x => x.name) };
        return { ...a, methode: A.anbieter_methode, seite: `${SITE}/avb/anbieter/#${a.id}`, hinweis: HINWEIS_A };
      }
      const L = AN.filter(x => args.nur_gewertet === false || x.gewertet);
      return { methode: A.anbieter_methode, treffer: L.length, rangliste: L.slice(0, lim(20, 200)).map(a => ({ rang: a.rang, anbieter: a.name, score: a.score, klasse: a.klasse, einstieg_score: a.einstieg_score, sparten_gewertet: a.sparten_gewertet, tarife: a.tarife, spitzentarife: a.sparten.filter(x => x.spitze).map(x => ({ sparte: x.name, tarif: x.spitze.tarif, score: x.spitze.score, vorlaeufig: x.vorlaeufig })) })), seite: `${SITE}/avb/anbieter/`, hinweis: HINWEIS_A };
    }
    default:
      throw Object.assign(new Error(`Unbekanntes Werkzeug: ${name}`), { code: -32602 });
  }
}

function spartenAuswahl(G, sparte) {
  const t = typKey(G, sparte);
  if (t && t !== '__unbekannt__') return { typ: t, zweig: null, label: G.typen[t] };
  const z = zweigKey(G, sparte);
  if (z && z !== '__unbekannt__') return { typ: 'schaden_unfall', zweig: z, label: G.zweige[z] };
  return null;
}
const marktVon = (G, sel, jahr = JAHR) => sel.zweig ? G.markt.zweige?.[sel.zweig]?.[jahr] ?? null : G.markt[sel.typ]?.[jahr] ?? null;
const unbekannteSparte = (G, s) => ({ fehler: `Unbekannte Art oder Sparte "${s}".`, arten: G.typen, sparten: G.zweige });

async function callToolG(name, args, env) {
  const G = await loadGes(env);
  const D = await loadData(env);
  const limit = (d, max) => Math.min(Math.max(args.limit || d, 1), max);
  switch (name) {
    case 'vnk_gesellschaft_suche': {
      const q = norm(args.suche);
      const t = typKey(G, args.art);
      let gr = null;
      if (args.gruppe) { const v = finde(D, args.gruppe); gr = v ? v.id : '__keine__'; }
      const sk = args.sortierung || 'verd_bbe';
      const list = G.gesellschaften.filter(g =>
        (!q || norm([g.name, g.bafin_name, g.ort, g.gruppe || ''].join(' ')).includes(q)) && (!t || g.typ === t) && (!gr || g.gruppe === gr)
        && (!args.bundesland || norm(g.bundesland) === norm(args.bundesland)))
        .sort((a, b) => (wertVon(b, sk) ?? -Infinity) - (wertVon(a, sk) ?? -Infinity));
      return { stand: G.stand, jahr: 2025, einheit: G.einheit, treffer: list.length, gesellschaften: list.slice(0, limit(30, 200)).map(g => kurzG(G, g)), hinweis: HINWEIS_G };
    }
    case 'vnk_gesellschaft': {
      const g = findeG(G, args.gesellschaft || '');
      if (!g) return { fehler: `Keine Gesellschaft zu "${args.gesellschaft}" gefunden. Tipp: vnk_gesellschaft_suche nutzen.` };
      const markt = { [JAHR]: G.markt[g.typ]?.[JAHR] ?? null };
      const zweige = Object.fromEntries(Object.entries(g.zweige || {}).map(([z, w]) => [G.zweige[z] || z, { ...w, markt_2025: G.markt.zweige?.[z]?.[JAHR] ?? null }]));
      return { stand: G.stand, einheit: G.einheit, seite: gurl(g), ...g, art: G.typen[g.typ], gruppe_name: g.gruppe ? (D.versicherer.find(v => v.id === g.gruppe)?.name ?? g.gruppe) : null,
        markt, zweige, quellen: quellenG(G, g.quellen).concat(g.solvenz?.quelle ? [g.solvenz.quelle] : [], g.kunden_angabe?.quelle ? [g.kunden_angabe.quelle] : []), hinweis: HINWEIS_G };
    }
    case 'vnk_spartenvergleich': {
      const sel = spartenAuswahl(G, args.sparte);
      if (!sel) return unbekannteSparte(G, args.sparte);
      const jahr = String(args.jahr || 2025);
      const sk = args.sortierung || 'verd_bbe', dir = args.richtung === 'aufsteigend' ? 1 : -1;
      const werte = g => sel.zweig ? g.zweige?.[sel.zweig]?.[jahr] : g.jahre?.[jahr];
      const list = G.gesellschaften.filter(g => g.typ === sel.typ && werte(g) && (sel.zweig || werte(g).rang_in_sparte))
        .sort((a, b) => { const x = werte(a)[sk] ?? wertVon(a, sk, null, jahr), y = werte(b)[sk] ?? wertVon(b, sk, null, jahr); if (x == null) return 1; if (y == null) return -1; return (x - y) * dir; });
      return { stand: G.stand, jahr: +jahr, sparte: sel.label, einheit: G.einheit, markt: marktVon(G, sel, jahr), anzahl: list.length, sortiert_nach: sk,
        gesellschaften: list.slice(0, limit(50, 250)).map(g => ({ id: g.id, name: g.name, gruppe: g.gruppe, ...werte(g), solvenzquote: g.solvenz?.quote ?? null, seite: gurl(g) })),
        seite: `${SITE}/versicherer/sparten/${(sel.zweig || { schaden_unfall: 'schaden-unfall', leben: 'leben', kranken: 'kranken', pensionskasse: 'pensionskassen', pensionsfonds: 'pensionsfonds' }[sel.typ] || '').replace(/_/g, '-')}/`,
        definitionen: Object.fromEntries(Object.entries(G.definitionen).filter(([k]) => k === sk)), hinweis: HINWEIS_G };
    }
    case 'vnk_kennzahl_ranking': {
      const sel = spartenAuswahl(G, args.sparte);
      if (!sel) return unbekannteSparte(G, args.sparte);
      const jahr = String(args.jahr || 2025), kz = args.kennzahl;
      const min = args.mindest_beitraege_mio ?? 50;
      const groesse = g => sel.zweig ? g.zweige?.[sel.zweig]?.[jahr]?.verd_bbe : (g.jahre?.[jahr]?.verd_bbe ?? g.jahre?.[jahr]?.bilanzsumme);
      const list = G.gesellschaften.filter(g => g.typ === sel.typ && (groesse(g) ?? 0) >= min && wertVon(g, kz, sel.zweig, jahr) != null)
        .sort((a, b) => (wertVon(a, kz, sel.zweig, jahr) - wertVon(b, kz, sel.zweig, jahr)) * (args.richtung === 'hoechste' ? -1 : 1));
      if (!list.length) return { fehler: `Keine Werte für "${kz}" in ${sel.label}. Verfügbare Kennzahlen: siehe vnk_kennzahlen_definitionen.` };
      const m = marktVon(G, sel, jahr);
      return { stand: G.stand, jahr: +jahr, sparte: sel.label, kennzahl: kz, definition: G.definitionen[kz] || null, richtung: args.richtung || 'niedrigste',
        mindest_beitraege_mio: min, marktwert: m?.[kz] ?? null, teilnehmer: list.length,
        rangliste: list.slice(0, limit(10, 100)).map((g, i) => ({ platz: i + 1, id: g.id, name: g.name, wert: wertVon(g, kz, sel.zweig, jahr), beitraege_mio_eur: groesse(g), seite: gurl(g) })), hinweis: HINWEIS_G };
    }
    case 'vnk_marktwerte': {
      if (!args.sparte) return { stand: G.stand, jahre: [2025, 2024], anzahl_gesellschaften: G.markt.anzahl, arten: Object.fromEntries(Object.keys(G.typen).filter(t => G.markt[t]).map(t => [G.typen[t], G.markt[t]])), sparten: Object.fromEntries(Object.entries(G.markt.zweige || {}).map(([z, w]) => [G.zweige[z] || z, w])), quellen: [G.quellen.st2025, G.quellen.st2024] };
      const sel = spartenAuswahl(G, args.sparte);
      if (!sel) return unbekannteSparte(G, args.sparte);
      return { stand: G.stand, sparte: sel.label, markt: sel.zweig ? G.markt.zweige?.[sel.zweig] : G.markt[sel.typ], anzahl_gesellschaften: sel.zweig ? G.gesellschaften.filter(g => g.zweige?.[sel.zweig]?.[JAHR]).length : G.markt.anzahl[sel.typ], quellen: [G.quellen.st2025, G.quellen.st2024] };
    }
    case 'vnk_beschwerden': {
      const jahr = String(args.jahr || 2025);
      if (args.gesellschaft) {
        const g = findeG(G, args.gesellschaft);
        if (!g) return { fehler: `Keine Gesellschaft zu "${args.gesellschaft}" gefunden.` };
        return { stand: G.stand, gesellschaft: g.name, seite: gurl(g), beschwerden: g.beschwerden, definition: G.definitionen.je_100000, quellen: quellenG(G, ['bs2025', 'bs2024']) };
      }
      const sparten = [...new Set(G.gesellschaften.flatMap(g => Object.keys(g.beschwerden || {})))];
      const sp = args.sparte ? sparten.find(s => norm(s) === norm(args.sparte)) || sparten.find(s => norm(s).includes(norm(args.sparte))) : null;
      if (!sp) return { fehler: args.sparte ? `Unbekannte Sparte "${args.sparte}".` : 'Bitte eine Sparte angeben.', sparten };
      const min = args.mindest_bestand ?? 100000;
      const list = G.gesellschaften.map(g => ({ g, w: g.beschwerden?.[sp]?.[jahr] })).filter(x => x.w && x.w.je_100000 != null && (x.w.bestand ?? 0) >= min)
        .sort((a, b) => (a.w.je_100000 - b.w.je_100000) * (args.richtung === 'meiste' ? -1 : 1));
      const sum = list.reduce((s, x) => ({ b: s.b + x.w.beschwerden, n: s.n + x.w.bestand }), { b: 0, n: 0 });
      return { stand: G.stand, jahr: +jahr, sparte: sp, mindest_bestand: min, teilnehmer: list.length,
        durchschnitt_teilnehmer_je_100000: sum.n ? Math.round(sum.b / sum.n * 1e7) / 100 : null,
        rangliste: list.slice(0, limit(15, 100)).map((x, i) => ({ platz: i + 1, id: x.g.id, name: x.g.name, ...x.w, seite: gurl(x.g) })),
        hinweis: 'Beschwerden, die die BaFin abschließend bearbeitet hat; ob sie begründet waren, sagt die Statistik nicht. Bestand vom Vorjahresende. Gesellschaften ohne Beschwerde fehlen in der Statistik.', quellen: quellenG(G, [`bs${jahr}`]) };
    }
    case 'vnk_gruppe_gesellschaften': {
      const v = finde(D, args.gruppe || '');
      if (!v) return { fehler: `Keine Gruppe zu "${args.gruppe}" gefunden.`, gruppen: D.versicherer.map(x => x.name) };
      const list = G.gesellschaften.filter(g => g.gruppe === v.id);
      const summe = {};
      for (const g of list) { const b = g.jahre[JAHR]?.verd_bbe; if (b != null) summe[G.typen[g.typ]] = Math.round(((summe[G.typen[g.typ]] || 0) + b) * 10) / 10; }
      return { stand: G.stand, gruppe: v.name, steckbrief: url(v), anzahl: list.length, beitraege_nach_art_mio_eur: summe,
        hinweis: 'Summen der Einzelgesellschaften ohne Konsolidierung; Holding- und Rückversicherungsgesellschaften enthalten konzerninternes Geschäft. Für den Konzernwert vnk_versicherer nutzen.',
        gesellschaften: list.map(g => kurzG(G, g)) };
    }
    case 'vnk_gesellschaften_vergleich': {
      const refs = Array.isArray(args.gesellschaften) ? args.gesellschaften.slice(0, 8) : [];
      const z = args.sparte ? zweigKey(G, args.sparte) : null;
      if (z === '__unbekannt__') return unbekannteSparte(G, args.sparte);
      const out = refs.map(r => {
        const g = findeG(G, r);
        if (!g) return { anfrage: r, fehler: 'nicht gefunden' };
        return { anfrage: r, id: g.id, name: g.name, art: G.typen[g.typ], ...(z ? { sparte: G.zweige[z], werte: g.zweige?.[z]?.[JAHR] ?? null } : { werte: g.jahre[JAHR] ?? null }), solvenzquote: g.solvenz?.quote ?? null, seite: gurl(g) };
      });
      const arten = new Set(out.filter(x => x.art).map(x => x.art));
      return { stand: G.stand, jahr: 2025, einheit: G.einheit, markt: z ? G.markt.zweige?.[z]?.[JAHR] : null, vergleich: out,
        hinweis: arten.size > 1 ? 'Achtung: Gesellschaften unterschiedlicher Art sind nur bei Beiträgen und Wachstum vergleichbar.' : HINWEIS_G };
    }
    case 'vnk_wachstum': {
      const sel = args.sparte ? spartenAuswahl(G, args.sparte) : null;
      if (args.sparte && !sel) return unbekannteSparte(G, args.sparte);
      const min = args.mindest_beitraege_mio ?? 100;
      const pair = g => sel?.zweig ? [g.zweige?.[sel.zweig]?.[JAHR]?.verd_bbe, g.zweige?.[sel.zweig]?.[VORJAHR]?.verd_bbe] : [g.jahre?.[JAHR]?.verd_bbe, g.jahre?.[VORJAHR]?.verd_bbe];
      const list = G.gesellschaften.filter(g => (!sel || g.typ === sel.typ)).map(g => { const [a, b] = pair(g); return { g, a, b, w: a != null && b ? Math.round((a / b - 1) * 1000) / 10 : null }; })
        .filter(x => x.w != null && x.a >= min).sort((x, y) => (y.w - x.w) * (args.richtung === 'rueckgang' ? -1 : 1));
      return { stand: G.stand, jahr: 2025, sparte: sel ? sel.label : 'alle Arten', mindest_beitraege_mio: min,
        liste: list.slice(0, limit(10, 50)).map((x, i) => ({ platz: i + 1, id: x.g.id, name: x.g.name, art: G.typen[x.g.typ], beitraege_2025: x.a, beitraege_2024: x.b, veraenderung_prozent: x.w, auffaellig: Math.abs(x.w) >= 50 ? 'vermutlich Bestandsübertragung, Fusion oder Neustart' : undefined, seite: gurl(x.g) })), hinweis: HINWEIS_G };
    }
    case 'vnk_regional': {
      if (args.bundesland || args.ort) {
        const list = G.gesellschaften.filter(g => (!args.bundesland || norm(g.bundesland) === norm(args.bundesland)) && (!args.ort || norm(g.ort).includes(norm(args.ort))));
        return { stand: G.stand, bundesland: args.bundesland || null, ort: args.ort || null, anzahl: list.length, gesellschaften: list.map(g => kurzG(G, g)) };
      }
      const r = {};
      for (const g of G.gesellschaften) {
        const k = g.bundesland || '?'; r[k] ??= { anzahl: 0, beitraege_mio_eur: 0, nach_art: {} };
        r[k].anzahl++; r[k].beitraege_mio_eur = Math.round((r[k].beitraege_mio_eur + (g.jahre[JAHR]?.verd_bbe || 0)) * 10) / 10;
        r[k].nach_art[G.typen[g.typ]] = (r[k].nach_art[G.typen[g.typ]] || 0) + 1;
      }
      return { stand: G.stand, jahr: 2025, nach_bundesland: Object.fromEntries(Object.entries(r).sort((a, b) => b[1].beitraege_mio_eur - a[1].beitraege_mio_eur)), hinweis: 'Sitz der Geschäftsleitung laut BaFin; Beiträge der Einzelgesellschaften inkl. Rückversicherer.' };
    }
    case 'vnk_rangliste': {
      const R = await loadRL(env);
      const kurz = r => ({ slug: r.slug, titel: r.titel, thema: r.thema, besser: r.besser, markt: r.markt, anzahl: r.rangliste.length, top3: r.rangliste.slice(0, 3).map(x => `${x.name} ${x.wert}`), seite: r.seite });
      if (!args.rangliste) {
        const t = args.thema ? norm(args.thema) : null;
        return { stand: R.stand, jahr: R.jahr, ranglisten: R.ranglisten.filter(r => !t || norm(r.thema).includes(t)).map(kurz), hinweis: 'Mit rangliste: "<slug>" die ganze Liste abrufen.' };
      }
      const q = norm(args.rangliste), w = q.split(/[^a-z0-9]+/).filter(Boolean);
      const r = R.ranglisten.find(x => x.slug === q) || R.ranglisten.map(x => ({ x, s: w.filter(t => norm(x.slug + ' ' + x.titel + ' ' + x.thema).includes(t)).length })).filter(o => o.s === w.length).sort((a, b) => a.x.slug.length - b.x.slug.length)[0]?.x;
      if (!r) return { fehler: `Keine Rangliste zu "${args.rangliste}".`, ranglisten: R.ranglisten.map(x => x.slug) };
      const n = Math.min(Math.max(args.limit || 200, 1), 200);
      const liste = args.teil === 'ende' ? r.rangliste.slice(-n).reverse() : r.rangliste.slice(0, n);
      return { ...r, rangliste: liste, teil: args.teil || 'alle', quelle: 'BaFin-Erstversicherungsstatistik bzw. BaFin-Beschwerdestatistik, Solvenzquoten aus den SFCR-Berichten der Gesellschaften. Quellen je Wert auf den Seiten der Gesellschaften.' };
    }
    case 'vnk_zeitreihe': {
      const MZ = G.markt.zeitreihe || {}, MZZ = G.markt.zeitreihe_zweige || {};
      const QZ = ['st2021', 'st2022', 'st2023', 'st2024', 'st2025'];
      const zwText = o => Object.fromEntries(Object.entries(o || {}).map(([z, w]) => [G.zweige[z] || z, Object.fromEntries(Object.entries(w).map(([j, v]) => [j, { beitraege_mio_eur: v.b ?? null, combined_ratio_brutto: v.cr ?? null, vertraege_tsd: v.n ?? null }]))]));
      if (!args.gesellschaft) {
        if (!args.sparte) return { fehler: 'Bitte gesellschaft oder sparte angeben.', arten: G.typen };
        const sel = spartenAuswahl(G, args.sparte);
        if (!sel) return unbekannteSparte(G, args.sparte);
        return { sparte: sel.label, markt: sel.zweig ? zwText({ [sel.zweig]: MZZ[sel.zweig] })[G.zweige[sel.zweig]] : MZ[sel.typ] ?? null, einheit: 'Mio. EUR; Quoten in Prozent', quellen: quellenG(G, QZ), hinweis: HINWEIS_G };
      }
      const g = findeG(G, args.gesellschaft);
      if (!g) return { fehler: `Keine Gesellschaft zu "${args.gesellschaft}" gefunden. Tipp: vnk_gesellschaft_suche nutzen.` };
      if (!g.zeitreihe) return { ...kurzG(G, g), fehler: 'Für diese Gesellschaft gibt es keine Zeitreihe (weniger als zwei Jahre in der BaFin-Statistik).' };
      const zr = g.zeitreihe, js = Object.keys(zr).sort(), a = zr[js[0]], b = zr[js[js.length - 1]];
      const entw = a.verd_bbe && b.verd_bbe ? { von: js[0], bis: js[js.length - 1], beitraege_veraenderung_prozent: Math.round((b.verd_bbe / a.verd_bbe - 1) * 1000) / 10 } : null;
      return { ...kurzG(G, g), zeitreihe: zr, entwicklung: entw, sparten: zwText(g.zeitreihe_zweige), markt: MZ[g.typ] ?? null, einheit: 'Mio. EUR; Quoten in Prozent', quellen: quellenG(G, QZ), hinweis: HINWEIS_G };
    }
    case 'vnk_kennzahlen_definitionen': {
      if (args.kennzahl) return { kennzahl: args.kennzahl, definition: G.definitionen[args.kennzahl] ?? null, alle: G.definitionen[args.kennzahl] ? undefined : Object.keys(G.definitionen) };
      return { definitionen: G.definitionen, quellen: G.quellen };
    }
  }
  return null;
}


async function callTool(name, args, env, profil) {
  if (TOOLS_G.some(t => t.name === name)) return callToolG(name, args, env);
  if (TOOLS_A.some(t => t.name === name)) return callToolA(name, args, env, profil);
  const db = await loadData(env);
  switch (name) {
    case 'vnk_versicherer_suche': {
      const q = norm(args.suche);
      const sp = spartenKey(db, args.sparte);
      let list = db.versicherer.filter(v =>
        (!q || norm([v.name, v.kurz, v.sitz, ...(v.marken || [])].join(' ')).includes(q)) &&
        (!sp || v.sparten.includes(sp) || v.kennzahlen.sparten?.[sp] != null) &&
        (!args.rechtsform || v.rechtsform === args.rechtsform));
      list.sort((a, b) => (b.kennzahlen.beitraege ?? -1) - (a.kennzahlen.beitraege ?? -1));
      const limit = Math.min(Math.max(args.limit || 25, 1), 100);
      return { stand: db.stand, einheit: db.einheit, treffer: list.length, versicherer: list.slice(0, limit).map(v => kurzprofil(v, db)) };
    }
    case 'vnk_versicherer': {
      const v = finde(db, args.versicherer || '');
      if (!v) return { fehler: `Kein Versicherer zu "${args.versicherer}" gefunden.`, verfuegbar: db.versicherer.map(x => x.name) };
      return {
        stand: db.stand, einheit: db.einheit, steckbrief: url(v),
        ...v,
        rechtsform: db.rechtsformen[v.rechtsform] || v.rechtsform,
        sparten: v.sparten.map(s => db.sparten[s] || s),
        kennzahlen: { ...v.kennzahlen, sparten: Object.fromEntries(Object.entries(v.kennzahlen.sparten || {}).map(([k, w]) => [db.sparten[k] || k, w])) },
      };
    }
    case 'vnk_ranking': {
      const jahr = args.jahr || 2025;
      const sp = spartenKey(db, args.sparte);
      const limit = Math.min(Math.max(args.limit || 20, 1), 100);
      if (sp) {
        const wert = v => (v.kennzahlen.jahr !== jahr ? null : v.kennzahlen.sparten?.[sp] ?? null);
        const mit = db.versicherer.filter(v => wert(v) != null).sort((a, b) => wert(b) - wert(a));
        return {
          stand: db.stand, einheit: db.einheit, jahr, sparte: db.sparten[sp] || args.sparte, methode: 'Angaben der Gruppen (Konzernangaben), unterschiedlich abgegrenzt.',
          rangliste: mit.slice(0, limit).map((v, i) => ({ platz: i + 1, id: v.id, name: v.name, wert_mio_eur: wert(v), steckbrief: url(v) })),
          ohne_belegten_wert: db.versicherer.filter(v => wert(v) == null).map(v => v.name),
          tipp: 'Für einen einheitlichen Vergleich je Sparte über alle Gesellschaften: vnk_kennzahl_ranking oder vnk_spartenvergleich.',
        };
      }
      // Gesamt: einheitliche Methode für alle Gruppen = Summe der deutschen Erstversicherungsgesellschaften laut BaFin
      const G = await loadGes(env);
      const VJ = String(jahr - 1), J = String(jahr);
      const summe = id => {
        const L = G.gesellschaften.filter(g => g.gruppe === id && ['leben', 'kranken', 'schaden_unfall'].includes(g.typ) && g.jahre?.[J]?.verd_bbe != null);
        if (!L.length) return null;
        const b = L.reduce((s, g) => s + g.jahre[J].verd_bbe, 0);
        const mv = L.filter(g => g.jahre?.[VJ]?.verd_bbe != null);
        const bv = mv.reduce((s, g) => s + g.jahre[VJ].verd_bbe, 0), bj = mv.reduce((s, g) => s + g.jahre[J].verd_bbe, 0);
        let w = bv ? (bj / bv - 1) * 100 : null;
        if (w != null && Math.abs(w) > 40) w = null;
        return { b: Math.round(b * 10) / 10, w: w == null ? null : Math.round(w * 10) / 10, n: L.length };
      };
      const S = Object.fromEntries(db.versicherer.map(v => [v.id, summe(v.id)]));
      const mit = db.versicherer.filter(v => S[v.id]).sort((a, b) => S[b.id].b - S[a.id].b);
      return {
        stand: db.stand, einheit: db.einheit, jahr, sparte: 'gesamt',
        methode: `Summe der verdienten Brutto-Beiträge ${jahr} aller deutschen Erstversicherungsgesellschaften (Leben, Kranken, Schaden/Unfall) der Gruppe laut BaFin-Erstversicherungsstatistik. Für alle Gruppen gleich gerechnet; keine Konzernbilanz: ohne Rückversicherer, Pensionskassen, Pensionsfonds, Sterbekassen und Auslandstöchter, aber mit dem Geschäft ausländischer Niederlassungen deutscher Industrieversicherer (z. B. Allianz Global SE, HDI Global, Zurich Insurance Europe). Wachstum nur über Gesellschaften mit Vorjahreswert; bei Bestandsübertragungen in der Gruppe (über 40 %) null.`,
        rangliste: mit.slice(0, limit).map((v, i) => ({ platz: i + 1, id: v.id, name: v.name, beitraege_bafin_mio_eur: S[v.id].b, wachstum_prozent: S[v.id].w, gesellschaften: S[v.id].n,
          konzernangabe_mio_eur: v.kennzahlen.beitraege ?? null, konzernangabe_jahr: v.kennzahlen.beitraege != null ? v.kennzahlen.jahr : null, steckbrief: url(v) })),
        ohne_bafin_wert: db.versicherer.filter(v => !S[v.id]).map(v => v.name),
        hinweis: 'Konzernangaben grenzen unterschiedlich ab (mit/ohne Rückversicherung und Ausland; ERGO und HDI melden Versicherungsumsatz nach IFRS 17). Für Rankings die BaFin-Summe nutzen, die Konzernangabe nur ergänzend nennen.',
      };
    }
    case 'vnk_vergleich': {
      const refs = Array.isArray(args.versicherer) ? args.versicherer.slice(0, 6) : [];
      const out = refs.map(r => {
        const v = finde(db, r);
        if (!v) return { anfrage: r, fehler: 'nicht gefunden' };
        const k = v.kennzahlen;
        return { anfrage: r, id: v.id, name: v.name, sitz: v.sitz, rechtsform: db.rechtsformen[v.rechtsform], leitung: v.leitung, jahr: k.jahr, beitraege_mio_eur: k.beitraege, wachstum_prozent: k.wachstum, kunden: k.kunden, mitarbeitende: k.mitarbeitende, ergebnis_mio_eur: k.ergebnis, ergebnis_art: k.ergebnis_art, beitraege_je_sparte: Object.fromEntries(Object.entries(k.sparten || {}).map(([s, w]) => [db.sparten[s] || s, w])), hinweis: k.beitraege_hinweis, quellen: v.quellen, steckbrief: url(v) };
      });
      return { stand: db.stand, einheit: db.einheit, vergleich: out };
    }
    case 'vnk_markt':
      return { stand: db.stand, markt: db.markt, anzahl_steckbriefe: db.versicherer.length, anzahl_gesellschaften: (await loadGes(env)).gesellschaften.length, gesellschaften_nach_art: (await loadGes(env)).markt.anzahl, sparten: db.sparten, rechtsformen: db.rechtsformen, datenbank: `${SITE}/versicherer/`, rohdaten: `${SITE}/daten/versicherer.json` };
    case 'vnk_zitierregeln':
      return {
        regeln: [
          'Immer Geschäftsjahr und Quelle nennen, z. B. "laut Pressemitteilung der HUK-COBURG vom 24.3.2026, Geschäftsjahr 2025".',
          'Als Fundstelle "Versicherungs News Kompakt, Versicherer-Datenbank" mit Link auf den Steckbrief angeben.',
          'Beträge sind in Mio. Euro gespeichert; in Texten als Mrd. bzw. Mio. Euro ausschreiben.',
          'Werte mit null sind nicht belegt: als "offen" bzw. "nicht veröffentlicht" benennen, nie schätzen.',
          'Hinweise zur Abgrenzung (mit/ohne Rückversicherung, Ausland, IFRS-Versicherungsumsatz statt Bruttobeiträge) beim Vergleich erwähnen.',
          'Kennzahlen der Einzelgesellschaften: Quelle "BaFin-Erstversicherungsstatistik 2025" bzw. "BaFin-Beschwerdestatistik" nennen; 2025er Werte sind vorläufig.',
          'Combined Ratio, Durchschnittsbeitrag und Beschwerden je 100.000 sind aus BaFin-Werten berechnet: so kennzeichnen.',
          'Quoten nur innerhalb derselben Art bzw. Sparte vergleichen (z. B. Kfz-Haftpflicht mit Kfz-Haftpflicht).',
          'Daten sind Information, keine Versicherungs- oder Anlageberatung.',
        ],
        stand: (await loadData(env)).stand,
      };
    default:
      throw Object.assign(new Error(`Unbekanntes Werkzeug: ${name}`), { code: -32602 });
  }
}


// ---------- Zählung (ohne Cookies, ohne IP, nur Tagessummen) ----------
// D1-Datenbank als Binding STATS (Cloudflare › Worker › Bindings). Fehlt sie, wird nichts gezählt.
let tabelleDa = false;
const SAUBER = (t, n = 120) => String(t || '').replace(/[^\w\-./äöüÄÖÜß:@ ]/g, '').slice(0, n);
function zaehle(env, ctx, art, schluessel) {
  if (!env.STATS || !schluessel) return;
  const tag = new Date().toISOString().slice(0, 10);
  const job = (async () => {
    if (!tabelleDa) {
      await env.STATS.prepare('CREATE TABLE IF NOT EXISTS zaehler (tag TEXT NOT NULL, art TEXT NOT NULL, schluessel TEXT NOT NULL, anzahl INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (tag, art, schluessel))').run();
      tabelleDa = true;
    }
    await env.STATS.prepare('INSERT INTO zaehler (tag, art, schluessel, anzahl) VALUES (?1, ?2, ?3, 1) ON CONFLICT (tag, art, schluessel) DO UPDATE SET anzahl = anzahl + 1').bind(tag, art, schluessel).run();
  })().catch(() => {});
  if (ctx?.waitUntil) ctx.waitUntil(job);
}

// Seitenaufruf von der Website: {p: Pfad, r: Referrer}. Gespeichert werden nur Pfad und die Domain der verweisenden Seite.
async function seitenaufruf(request, env, ctx) {
  let d = {};
  try { d = JSON.parse(await request.text()); } catch {}
  const pfad = SAUBER(String(d.p || '').split(/[?#]/)[0], 160);
  if (!pfad.startsWith('/')) return;
  zaehle(env, ctx, 'seite', pfad);
  let quelle = '';
  try { quelle = new URL(d.r).hostname.replace(/^www\./, ''); } catch {}
  if (quelle && !quelle.endsWith('versicherungs-news-kompakt.de')) zaehle(env, ctx, 'quelle', SAUBER(quelle, 80));
}

// ---------- JSON-RPC / MCP ----------
const ok = (id, result) => ({ jsonrpc: '2.0', id, result });
const err = (id, code, message) => ({ jsonrpc: '2.0', id, error: { code, message } });

async function handle(msg, env, ctx, profil) {
  if (!msg || msg.jsonrpc !== '2.0' || typeof msg.method !== 'string') return err(msg?.id ?? null, -32600, 'Invalid Request');
  const { id, method, params = {} } = msg;
  const isNotification = id === undefined;
  try {
    switch (method) {
      case 'initialize': {
        zaehle(env, ctx, 'mcp_client', SAUBER((profil ? profil + ':' : '') + (params.clientInfo?.name || 'unbekannt'), 60));
        const v = PROTOCOLS.includes(params.protocolVersion) ? params.protocolVersion : PROTOCOLS[0];
        return ok(id, { protocolVersion: v, capabilities: { tools: { listChanged: false } }, serverInfo: SERVER, instructions: profil === 'chatgpt' ? INSTRUCTIONS_CHATGPT : INSTRUCTIONS });
      }
      case 'ping': return ok(id, {});
      case 'tools/list': return ok(id, { tools: TOOLS });
      case 'tools/call': {
        if (!TOOLS.some(t => t.name === params.name)) return err(id, -32602, `Unbekanntes Werkzeug: ${params.name}`);
        zaehle(env, ctx, 'mcp_tool', params.name);
        try {
          const data = await callTool(params.name, params.arguments || {}, env, profil);
          return ok(id, { content: [{ type: 'text', text: JSON.stringify(data, null, 2) }], structuredContent: data, isError: Boolean(data.fehler) });
        } catch (e) {
          return ok(id, { content: [{ type: 'text', text: `Fehler: ${e.message}` }], isError: true });
        }
      }
      case 'resources/list': return ok(id, { resources: [] });
      case 'prompts/list': return ok(id, { prompts: [] });
      default:
        if (isNotification || method.startsWith('notifications/')) return null;
        return err(id, -32601, `Method not found: ${method}`);
    }
  } catch (e) {
    return err(id ?? null, e.code || -32603, e.message);
  }
}

const CORS = {
  'access-control-allow-origin': '*',
  'access-control-allow-methods': 'POST, GET, OPTIONS',
  'access-control-allow-headers': 'content-type, accept, mcp-protocol-version, mcp-session-id, authorization',
  'access-control-expose-headers': 'mcp-session-id',
};
const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', ...CORS } });

export default {
  async fetch(request, env = {}, ctx) {
    const { pathname } = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (pathname === '/' && request.method === 'GET') {
      return json({ name: SERVER.title, beschreibung: 'Remote-MCP-Server der Versicherer-Datenbank (nur lesend).', mcp: new URL('/mcp', request.url).href, website: SITE });
    }
    // Domain-Nachweis für das OpenAI-Plugin-Verzeichnis (ChatGPT): Token als Klartext.
    // Wert in Cloudflare unter Settings › Variables als OPENAI_APPS_CHALLENGE hinterlegen.
    if (pathname === '/.well-known/openai-apps-challenge') {
      const t = (env.OPENAI_APPS_CHALLENGE || '').trim();
      return t ? new Response(t, { headers: { 'content-type': 'text/plain; charset=utf-8', ...CORS } }) : json({ error: 'Not found' }, 404);
    }
    if (pathname === '/z' && request.method === 'POST') {
      await seitenaufruf(request, env, ctx);
      return new Response(null, { status: 204, headers: CORS });
    }
    // ChatGPT-Fassung (ohne Gesundheitssparten im AVB-Check): über /chatgpt/mcp oder automatisch,
    // wenn der Client sich als ChatGPT/OpenAI meldet. Das Plugin-Verzeichnis erlaubt keinen Wechsel
    // der MCP-URL, deshalb erkennt /mcp ChatGPT an clientInfo "openai-mcp" (Sitzungs-ID mit Präfix
    // "chatgpt-") bzw. am User-Agent.
    if (pathname !== '/mcp' && pathname !== '/chatgpt/mcp') return json({ error: 'Not found' }, 404);
    const sid = request.headers.get('mcp-session-id') || '';
    let profil = pathname === '/chatgpt/mcp' || sid.startsWith('chatgpt-') || OPENAI_CLIENT.test(request.headers.get('user-agent') || '') ? 'chatgpt' : '';
    if (request.method === 'GET' || request.method === 'DELETE') return new Response(null, { status: 405, headers: { allow: 'POST, OPTIONS', ...CORS } });
    if (request.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
    let body;
    try { body = await request.json(); } catch { return json(err(null, -32700, 'Parse error'), 400); }
    if (Array.isArray(body)) {
      const out = (await Promise.all(body.map(m => handle(m, env, ctx, profil)))).filter(Boolean);
      return out.length ? json(out) : new Response(null, { status: 202, headers: CORS });
    }
    let extra = null;
    if (body?.method === 'initialize' && OPENAI_CLIENT.test(body.params?.clientInfo?.name || '')) {
      profil = 'chatgpt';
      extra = { 'mcp-session-id': `chatgpt-${crypto.randomUUID()}` };
    }
    const res = await handle(body, env, ctx, profil);
    if (!res) return new Response(null, { status: 202, headers: CORS });
    const r = json(res);
    if (extra) for (const [k, v] of Object.entries(extra)) r.headers.set(k, v);
    return r;
  },
};
