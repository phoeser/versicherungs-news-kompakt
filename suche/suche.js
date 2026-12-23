// Suchmaschine der Website, läuft komplett im Browser (Modul, auch in Node testbar: tools/test-suche.mjs).
// Datenquelle: daten/suche/kern.json (Titel, Stichwörter) und daten/suche/text-*.json (Volltexte), gebaut von tools/build-suche.mjs.

// Vereinheitlicht Schreibweisen: klein, ä = ae = a, ß = ss. „Nürnberger“, „Nuernberger“ und „Nurnberger“ werden gleich.
export const norm = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f\u00ad]/g, '').replace(/ß/g, 'ss').replace(/([aou])e/g, '$1');
const WORT = /[a-z0-9]/;
const STOPP = new Set('der die das den dem des ein eine einen einem einer und oder in im am an auf bei beim fur mit von vom zu zum zur ist sind wer wie was wo welche welcher welches es ich mein meine hat habe gibt nach uber aus als auch'.split(' '));

// Gleichbedeutende Suchwörter (normalisiert). Links das Getippte, rechts, was zusätzlich gesucht wird.
const SYN = Object.fromEntries(Object.entries({
  bu: ['berufsunfähig'], phv: ['privathaftpflicht'], pkv: ['krankenvollversicherung', 'private krankenversicherung'], gf: ['grundfähigkeit'], ktg: ['krankentagegeld'],
  auto: ['kfz'], autoversicherung: ['kfz'], pkw: ['kfz'], fahrzeug: ['kfz'], rad: ['fahrrad'], ebike: ['e-bike', 'fahrrad'], pedelec: ['e-bike', 'fahrrad'],
  hund: ['hundehalter', 'hunde-op'], hundeversicherung: ['hundehalter', 'hunde-op'], brille: ['sehhilfe'], sehhilfe: ['brille'], zahnzusatz: ['zahnersatz'], zahnarzt: ['zahnzusatz', 'zahnbehandlung'],
  haus: ['wohngebäude'], gebäudeversicherung: ['wohngebäude'], krankenhaus: ['stationär'], heilpraktiker: ['naturheil'], reisekranken: ['auslandsreise'], auslandskrankenversicherung: ['auslandsreise'],
  hochwasser: ['überschwemmung', 'elementar'], elementarschaden: ['elementar'], anwalt: ['rechtsschutz'], beerdigung: ['sterbegeld', 'bestattung'], todesfall: ['risikoleben', 'sterbegeld'],
  schadenkostenquote: ['combined ratio'], beschwerdequote: ['beschwerde'], solvenz: ['solvenzquote', 'sfcr'], chef: ['vorstand', 'ceo'], vorstandschef: ['ceo', 'vorstandsvorsitz'], ceo: ['vorstandschef', 'vorstandsvorsitz'],
  ki: ['künstliche intelligenz'], maklerin: ['makler'], vermittler: ['makler', 'vertreter'], hacker: ['cyber'], hackerangriff: ['cyber'], glasbruch: ['glas'], generationenberatung: ['pflege', 'sterbegeld'],
}).map(([k, v]) => [norm(k), v.map(norm)]));

// Zerlegt die Eingabe in Begriffe; je Begriff mehrere erlaubte Formen mit Gewicht.
export function begriffe(eingabe) {
  let w = norm(eingabe).split(/[^a-z0-9+&§%]+/).filter(x => /[a-z0-9]/.test(x));
  const rest = w.filter(x => !STOPP.has(x) && (x.length > 1 || /\d/.test(x)));
  if (rest.length) w = rest;
  return [...new Set(w)].slice(0, 8).map(t => {
    const f = new Map([[t, 1]]);
    const dazu = (x, g) => { if (x.length > 1 && !f.has(x)) f.set(x, g); };
    const v = t.match(/^(.{3,}?)s?versicherung(en)?$/);
    if (v) dazu(v[1], .8);
    if (t.length > 5) { const s = t.replace(/(ern|en|er|es|n|e|s)$/, ''); if (s.length > 3) dazu(s, .8); }
    for (const x of [...(SYN[t] || []), ...(v && SYN[v[1]] || [])]) dazu(x, .6);
    return { t, formen: [...f] };
  });
}

// Güte eines Treffers an Position i: 3 ganzes Wort, 2 Wortanfang, 1 im Wort, 0 zählt nicht (kurze Wörter nur am Wortanfang).
const guete = (s, i, form) => {
  const vor = i > 0 && WORT.test(s[i - 1]), e = i + form.length, nach = e < s.length && WORT.test(s[e]);
  if (form.length < 3) return vor || nach ? 0 : 3;
  if (form.length === 3) return vor ? 0 : nach ? 2 : 3;
  return vor ? 1 : nach ? 2 : 3;
};
const besteGuete = (s, b) => {
  let g = 0;
  for (const [form, gew] of b.formen) for (let i = s.indexOf(form); i >= 0 && g < 3 * gew; i = s.indexOf(form, i + 1)) g = Math.max(g, guete(s, i, form) * gew);
  return g;
};

export class Suche {
  constructor(kern) {
    this.arten = kern.arten; this.teile = kern.teile;
    this.D = kern.docs.map((d, i) => ({ ...d, i, nt: norm(d.t), nq: norm(d.q || ''), nd: norm(d.d || '') }));
    this.T = [];
  }
  // Volltext-Teil einhängen
  text(teil) {
    const start = new Uint32Array(teil.s.length), post = Array.from({ length: teil.s.length }, () => []);
    let gross = '';
    const ns = teil.s.map(norm);
    ns.forEach((s, i) => { start[i] = gross.length; gross += s + '\n'; });
    const zeilen = new Map(teil.d);
    for (const [d, zs] of teil.d) for (const z of zs) for (const s of z) if (post[s][post[s].length - 1] !== d) post[s].push(d);
    this.T.push({ s: teil.s, ns, start, gross, post, zeilen });
  }
  // Je Begriff: Güte je Textbaustein
  bausteine(T, b) {
    const g = new Float32Array(T.s.length), treffer = [];
    for (const [form, gew] of b.formen) {
      for (let p = T.gross.indexOf(form); p >= 0;) {
        let lo = 0, hi = T.start.length - 1;
        while (lo < hi) { const m = (lo + hi + 1) >> 1; if (T.start[m] <= p) lo = m; else hi = m - 1; }
        const q = guete(T.ns[lo], p - T.start[lo], form) * gew;
        if (q > g[lo]) { if (!g[lo]) treffer.push(lo); g[lo] = q; }
        p = T.gross.indexOf(form, q >= 2 * gew ? T.start[lo] + T.ns[lo].length : p + 1);
      }
    }
    return { g, treffer };
  }
  suche(eingabe) {
    const bs = begriffe(eingabe);
    if (!bs.length) return { begriffe: bs, treffer: [], alle: true };
    const ganz = bs.map(b => b.t).join(' ');
    const maske = new Uint16Array(this.D.length), punkte = new Float32Array(this.D.length);
    const G = this.T.map(T => bs.map(b => this.bausteine(T, b)));
    bs.forEach((b, bi) => {
      const text = new Map(); // Dokument -> [beste Güte, Anzahl]
      this.T.forEach((T, ti) => { const { g, treffer } = G[ti][bi]; for (const s of treffer) for (const d of T.post[s]) { const x = text.get(d); if (x) { x[0] = Math.max(x[0], g[s]); x[1]++; } else text.set(d, [g[s], 1]); } });
      for (const d of this.D) {
        const t = besteGuete(d.nt, b), q = d.nq ? besteGuete(d.nq, b) : 0, k = d.nd ? besteGuete(d.nd, b) : 0, x = text.get(d.i);
        if (!t && !q && !k && !x) continue;
        maske[d.i] |= 1 << bi;
        punkte[d.i] += Math.max(t * 5, q * 3.5) + k + (x ? x[0] + Math.min(Math.log2(x[1]), 3) : 0);
      }
    });
    const voll = (1 << bs.length) - 1, zahl = m => { let n = 0; for (; m; m &= m - 1) n++; return n; };
    let kand = this.D.filter(d => maske[d.i] === voll), alle = true;
    if (!kand.length && bs.length > 1) {
      const max = Math.max(...maske.map(zahl));
      kand = max ? this.D.filter(d => zahl(maske[d.i]) === max) : []; alle = false;
    }
    const treffer = kand.map(d => {
      let p = punkte[d.i] + (d.p || 0);
      const nt = d.nt.replace(/[^a-z0-9+&]+/g, ' ').trim();
      if (nt === ganz) p += 25; else if (nt.startsWith(ganz)) p += 8;
      // beste Zeile: enthält möglichst viele Begriffe auf einmal
      let zeile = null, zn = 0, zb = 0;
      const imTitel = bs.map(b => besteGuete(d.nt, b) > 0);
      for (let ti = 0; ti < this.T.length; ti++) {
        const zs = this.T[ti].zeilen.get(d.i); if (!zs) continue;
        for (const z of zs) {
          let n = 0, sum = 0, neu = 0;
          for (let bi = 0; bi < bs.length; bi++) { let m = 0; for (const s of z) m = Math.max(m, G[ti][bi].g[s]); if (m) { n++; sum += m; if (!imTitel[bi]) neu++; } }
          if (n > zn) zn = n;
          const wert = neu * 100 + n * 10 + sum; // Ausschnitt: zuerst, was der Titel noch nicht zeigt
          if (n && wert > zb) { zb = wert; zeile = [ti, z]; }
        }
      }
      if (zn > 1) p += 4 * (zn - 1);
      return { d, p, zeile, imTitel: imTitel.every(Boolean) };
    });
    treffer.sort((a, b) => b.p - a.p || (b.d.g || 0) - (a.d.g || 0) || a.d.t.localeCompare(b.d.t, 'de'));
    return { begriffe: bs, treffer, alle };
  }
  zeilenText(z) { return z ? z[1].map(s => this.T[z[0]].s[s]) : null; }
  ersteZeile(d) { for (const T of this.T) { const z = T.zeilen.get(d.i); if (z) return z[0].map(s => T.s[s]).join(' · '); } return ''; }
  // Tippfehler: ersetzt Begriffe ohne jeden Treffer durch das ähnlichste Wort im Bestand.
  korrektur(eingabe) {
    if (!this.vok) {
      this.vok = new Map();
      const rein = (s, n) => { for (const m of s.matchAll(/[\p{L}\d]{4,}/gu)) { const k = norm(m[0]); const v = this.vok.get(k); if (v) v.n += n; else this.vok.set(k, { w: m[0], n }); } };
      for (const d of this.D) { rein(d.t, 5); rein(d.q || '', 5); }
      for (const T of this.T) for (const s of T.s) rein(s, 1);
    }
    let neu = false;
    const raus = eingabe.trim().split(/\s+/).map(w => {
      const n = norm(w); if (n.length < 4 || this.D.some(d => d.nt.includes(n) || d.nq.includes(n)) || this.T.some(T => T.gross.includes(n))) return w;
      const max = n.length < 6 ? 1 : 2; let best = null, bd = max + 1;
      for (const [k, v] of this.vok) {
        if (Math.abs(k.length - n.length) > max) continue;
        const x = abstand(n, k, max); if (x < bd || (x === bd && best && v.n > best.n)) { bd = x; best = v; }
      }
      if (best && bd <= max) { neu = true; return best.w; } return w;
    });
    return neu ? raus.join(' ') : null;
  }
}

// Editierabstand mit Vertauschung benachbarter Buchstaben, bricht über max ab.
function abstand(a, b, max) {
  let v2, v1 = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const v = [i]; let min = i;
    for (let j = 1; j <= b.length; j++) {
      let x = Math.min(v1[j] + 1, v[j - 1] + 1, v1[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) x = Math.min(x, v2[j - 2] + 1);
      v.push(x); if (x < min) min = x;
    }
    if (min > max) return max + 1; v2 = v1; v1 = v;
  }
  return v1[b.length];
}

// Fundstellen im Originaltext: Liste [von, bis]
export function stellen(text, bs) {
  let n = '', pos = [], offen = false;
  for (let i = 0; i < text.length; i++) {
    const roh = text[i].toLowerCase().normalize('NFD').replace(/[\u0300-\u036f\u00ad]/g, '').replace(/ß/g, 'ss');
    for (const c of roh) { if (c === 'e' && offen) { offen = false; continue; } n += c; pos.push(i); offen = 'aou'.includes(c); }
  }
  const r = [];
  for (const b of bs) for (const [form] of b.formen) for (let i = n.indexOf(form); i >= 0; i = n.indexOf(form, i + form.length)) if (guete(n, i, form)) {
    let bis = pos[i + form.length - 1] + 1; if (/[aouAOU]/.test(text[bis - 1]) && text[bis] === 'e') bis++;
    r.push([pos[i], bis]);
  }
  r.sort((a, b) => a[0] - b[0]);
  const z = []; for (const x of r) { const l = z[z.length - 1]; if (l && x[0] <= l[1]) l[1] = Math.max(l[1], x[1]); else z.push([...x]); }
  return z;
}
