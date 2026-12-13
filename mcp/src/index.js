// Versicherungs News Kompakt – Remote-MCP-Server (nur lesend)
// Liest die öffentliche Versicherer-Datenbank (daten/versicherer.json) und stellt sie
// über MCP (Streamable HTTP, zustandslos, JSON-Antworten) unter /mcp bereit.

const SERVER = { name: 'versicherungs-news-kompakt', title: 'Versicherungs News Kompakt', version: '1.0.0' };
const PROTOCOLS = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05'];
const SITE = 'https://versicherungs-news-kompakt.de';
const CACHE_MS = 10 * 60 * 1000;

const INSTRUCTIONS = `Versicherer-Datenbank von Versicherungs News Kompakt (versicherungs-news-kompakt.de): Steckbriefe der Versicherungsgruppen in Deutschland mit Sitz, Rechtsform, Leitung, Sparten, Marken, Beitragseinnahmen, Wachstum, Kunden, Mitarbeitenden und Ergebnis. Jede Zahl hat ein Geschäftsjahr und eine Quelle. Beträge in Mio. Euro. Für Überblicke vnk_versicherer_suche oder vnk_ranking, für Details vnk_versicherer, für Gegenüberstellungen vnk_vergleich, für Marktzahlen (BaFin) vnk_markt. Fehlende Werte sind null und stehen unter "offen": nicht schätzen, sondern als offen benennen. Vor dem Zitieren vnk_zitierregeln beachten.`;

let cache = { at: 0, data: null };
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
    description: 'Rangliste der Versicherungsgruppen nach Beitragseinnahmen eines Geschäftsjahres, gesamt oder in einer Sparte. Gruppen ohne belegten Wert werden separat genannt.',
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
for (const t of TOOLS) t.annotations = { readOnlyHint: true, openWorldHint: false };

async function callTool(name, args, env) {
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
      const wert = v => (v.kennzahlen.jahr !== jahr ? null : sp ? v.kennzahlen.sparten?.[sp] ?? null : v.kennzahlen.beitraege);
      const mit = db.versicherer.filter(v => wert(v) != null).sort((a, b) => wert(b) - wert(a));
      const limit = Math.min(Math.max(args.limit || 20, 1), 100);
      return {
        stand: db.stand, einheit: db.einheit, jahr, sparte: sp ? db.sparten[sp] || args.sparte : 'gesamt',
        hinweis: 'Die Gruppen grenzen unterschiedlich ab (mit/ohne Rückversicherung und Ausland; ERGO und HDI melden Versicherungsumsatz nach IFRS 17). Hinweise im Steckbrief beachten.',
        rangliste: mit.slice(0, limit).map((v, i) => ({ platz: i + 1, id: v.id, name: v.name, wert_mio_eur: wert(v), wachstum_prozent: sp ? null : v.kennzahlen.wachstum, steckbrief: url(v) })),
        ohne_belegten_wert: db.versicherer.filter(v => wert(v) == null).map(v => v.name),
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
      return { stand: db.stand, markt: db.markt, anzahl_steckbriefe: db.versicherer.length, sparten: db.sparten, rechtsformen: db.rechtsformen, datenbank: `${SITE}/versicherer/`, rohdaten: `${SITE}/daten/versicherer.json` };
    case 'vnk_zitierregeln':
      return {
        regeln: [
          'Immer Geschäftsjahr und Quelle nennen, z. B. "laut Pressemitteilung der HUK-COBURG vom 24.3.2026, Geschäftsjahr 2025".',
          'Als Fundstelle "Versicherungs News Kompakt, Versicherer-Datenbank" mit Link auf den Steckbrief angeben.',
          'Beträge sind in Mio. Euro gespeichert; in Texten als Mrd. bzw. Mio. Euro ausschreiben.',
          'Werte mit null sind nicht belegt: als "offen" bzw. "nicht veröffentlicht" benennen, nie schätzen.',
          'Hinweise zur Abgrenzung (mit/ohne Rückversicherung, Ausland, IFRS-Versicherungsumsatz statt Bruttobeiträge) beim Vergleich erwähnen.',
          'Daten sind Information, keine Versicherungs- oder Anlageberatung.',
        ],
        stand: (await loadData(env)).stand,
      };
    default:
      throw Object.assign(new Error(`Unbekanntes Werkzeug: ${name}`), { code: -32602 });
  }
}

// ---------- JSON-RPC / MCP ----------
const ok = (id, result) => ({ jsonrpc: '2.0', id, result });
const err = (id, code, message) => ({ jsonrpc: '2.0', id, error: { code, message } });

async function handle(msg, env) {
  if (!msg || msg.jsonrpc !== '2.0' || typeof msg.method !== 'string') return err(msg?.id ?? null, -32600, 'Invalid Request');
  const { id, method, params = {} } = msg;
  const isNotification = id === undefined;
  try {
    switch (method) {
      case 'initialize': {
        const v = PROTOCOLS.includes(params.protocolVersion) ? params.protocolVersion : PROTOCOLS[0];
        return ok(id, { protocolVersion: v, capabilities: { tools: { listChanged: false } }, serverInfo: SERVER, instructions: INSTRUCTIONS });
      }
      case 'ping': return ok(id, {});
      case 'tools/list': return ok(id, { tools: TOOLS });
      case 'tools/call': {
        if (!TOOLS.some(t => t.name === params.name)) return err(id, -32602, `Unbekanntes Werkzeug: ${params.name}`);
        try {
          const data = await callTool(params.name, params.arguments || {}, env);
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
  async fetch(request, env = {}) {
    const { pathname } = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (pathname === '/' && request.method === 'GET') {
      return json({ name: SERVER.title, beschreibung: 'Remote-MCP-Server der Versicherer-Datenbank (nur lesend).', mcp: new URL('/mcp', request.url).href, website: SITE });
    }
    if (pathname !== '/mcp') return json({ error: 'Not found' }, 404);
    if (request.method === 'GET' || request.method === 'DELETE') return new Response(null, { status: 405, headers: { allow: 'POST, OPTIONS', ...CORS } });
    if (request.method !== 'POST') return json({ error: 'Method not allowed' }, 405);
    let body;
    try { body = await request.json(); } catch { return json(err(null, -32700, 'Parse error'), 400); }
    if (Array.isArray(body)) {
      const out = (await Promise.all(body.map(m => handle(m, env)))).filter(Boolean);
      return out.length ? json(out) : new Response(null, { status: 202, headers: CORS });
    }
    const res = await handle(body, env);
    return res ? json(res) : new Response(null, { status: 202, headers: CORS });
  },
};
