// Baut die Volltextsuche: suche/index.html, suche/suche.js und den Suchindex daten/suche/*.json.
// Gelesen werden die fertigen HTML-Seiten, damit wirklich alles gefunden wird, was auf der Website steht.
// Aufruf: node tools/build-suche.mjs            (alles)
// Läuft nach jedem Push auf main automatisch (.github/workflows/suchindex.yml); den Index deshalb nicht in Pull Requests mitgeben.
import { readFileSync, writeFileSync, mkdirSync, readdirSync, rmSync, copyFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { kopf, fuss, SITE } from './seite.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const lies = p => readFileSync(join(root, p), 'utf8');
const json = p => JSON.parse(lies(p));
const BEREICHE = ['avb', 'versicherer', 'folgen', 'meldungen', 'reports', 'presse', 'schadenfall', 'personalien', 'kalender', 'alttarif-check', 'lebenslagen', 'merkliste', 'impressum', 'datenschutz', 'nutzungsbedingungen'];
const ARTEN = { v: 'Versicherer', k: 'Leistungsfragen', t: 'Tarife', n: 'Nachrichten', p: 'Podcast', s: 'Vergleiche & Ranglisten', w: 'Weitere Seiten' };

// ---------- HTML → Zeilen aus Textbausteinen ----------
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', shy: '' };
const klar = s => s.replace(/&(#x?[0-9a-f]+|[a-z]+);/gi, (m, e) => e[0] === '#' ? String.fromCodePoint(/^#x/i.test(e) ? parseInt(e.slice(2), 16) : +e.slice(1)) : ENT[e.toLowerCase()] ?? m).replace(/\s+/g, ' ').trim();
const ohne = s => klar(s.replace(/<br\s*\/?>/gi, ' – ').replace(/<[^>]+>/g, ' ')).replace(/ ([.,;:)])/g, '$1');
const haupt = h => (h.match(/<main[\s\S]*<\/main>/) || [''])[0].replace(/<(script|style|svg|select|button|audio|template)\b[\s\S]*?<\/\1>/g, ' ').replace(/<p class="meta crumbs">[\s\S]*?<\/p>/g, ' ').replace(/<h1[\s\S]*?<\/h1>/, ' ');
const zeilen = h => h
  .replace(/<li[^>]*>\s*<a\b[^>]*>(?:(?!<\/a>)[\s\S])*<\/a>\s*<\/li>/g, ' ') // reine Linklisten: das Ziel hat einen eigenen Eintrag
  .replace(/<\/(td|th)>\s*<(td|th)\b/gi, '</$1>\u0001<$2')
  .replace(/<\/?(p|li|ul|ol|tr|table|thead|tbody|h[1-6]|div|section|article|details|summary|dl|dt|dd|pre|blockquote|figure|figcaption|label|header|footer|main)\b[^>]*>/gi, '\u0002')
  .split('\u0002').map(z => z.split('\u0001').map(ohne).filter(x => /[\p{L}\d]/u.test(x))).filter(z => z.length);
const eins = (h, re) => { const m = h.match(re); return m ? ohne(m[1]) : ''; };

const lauf = (rel) => readdirSync(join(root, rel), { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1)
  .flatMap(e => e.isDirectory() ? lauf(`${rel}${e.name}/`) : e.name === 'index.html' ? [rel] : []);

// ---------- Dokumente ----------
const gesD = json('daten/gesellschaften.json'), grpD = json('daten/versicherer.json'), avb = json('daten/avb.json');
const { rubriken, meldungen } = json('daten/meldungen.json');
const GES = Object.fromEntries(gesD.gesellschaften.map(g => [g.id, g])), GRP = Object.fromEntries(grpD.versicherer.map(g => [g.id, g]));
const TARIF = Object.fromEntries(avb.sparten.flatMap(s => s.tarife.map(t => [t.id, { t, s }])));
const docs = [], texte = { tarife: [], gesellschaften: [], rest: [] };
const dazu = (doc, z, teil = 'rest') => { docs.push(doc); if (z.length) texte[teil].push([docs.length - 1, z]); };

const startseite = lies('index.html');
{
  // Startseite ohne die Listen, die eigene Einträge haben (Meldungen, Folgen)
  const h = haupt(startseite).replace(/<article[\s\S]*?<\/article>/g, ' ').replace(/<div class="cards news"[\s\S]*?(?=<div class="sec-head")/, ' ');
  dazu({ u: '', a: 'w', t: 'Startseite', l: 'Versicherungs News Kompakt', d: eins(startseite, /<meta name="description" content="([^"]*)"/) }, zeilen(h));
}
const archiv = lies('meldungen/index.html');
const nachrichten = [...meldungen].sort((a, b) => b.datum.localeCompare(a.datum));
for (const [i, n] of nachrichten.entries()) {
  
  const slug = n.titel.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40);
  const id = `m-${n.datum}-${slug}`;
  if (!archiv.includes(`id="${id}"`)) console.warn('Meldung nicht im Archiv, erst build-start.mjs laufen lassen:', n.titel);
  dazu({ u: `meldungen/#${id}`, a: 'n', t: n.titel, l: `${rubriken[n.rubrik]} · ${n.datum.split('-').reverse().join('.')}`, g: +n.datum.replace(/-/g, ''), p: +(6 * Math.max(0, 1 - i / 100)).toFixed(1), x: [n.quelle, n.url] }, [[n.text], [`Quelle: ${n.quelle}`]]);
}
for (const u of BEREICHE.flatMap(b => lauf(b + '/'))) {
  const h = lies(u + 'index.html'), p = u.split('/').filter(Boolean);
  const doc = { u, a: 'w', t: eins(h, /<h1[^>]*>([\s\S]*?)<\/h1>/) || eins(h, /<title>([\s\S]*?)<\/title>/), l: eins(h, /<p class="kicker">([\s\S]*?)<\/p>/), d: eins(h, /<meta name="description" content="([^"]*)"/) };
  let teil = 'rest', main = haupt(h);
  if (p[0] === 'avb' && p[1] === 'tarif') {
    const { t, s } = TARIF[p[2]] || {};
    teil = 'tarife'; doc.a = 't';
    if (t) { const w = t.bewertung; doc.l = [s.name, w.score != null ? `Score ${Math.round(w.score)} von 100${w.klasse ? ` (${w.klasse})` : ', vorläufig'}` : ''].filter(Boolean).join(' · '); doc.q = [s.name, GES[t.gesellschaft]?.name].filter(Boolean).join(' '); doc.g = w.klasse ? Math.round(w.score) : 0; }
  } else if (p[0] === 'avb' && p[1] === 'klauseln') { doc.a = p.length > 2 ? 'k' : 's'; doc.p = 3; }
  else if (p[0] === 'avb') { doc.a = p[1] === 'berater' ? 'w' : 's'; doc.p = avb.sparten.some(s => s.id === p[1]) && p.length === 2 ? 6 : 1; }
  else if (p[0] === 'reports') doc.a = 's';
  else if (p[0] === 'versicherer') {
    if (p[1] === 'gesellschaft') {
      const g = GES[p[2]]; teil = 'gesellschaften'; doc.a = 'v';
      if (g) { const b = g.jahre?.['2025']?.verd_bbe || 0; doc.q = [g.bafin_name, g.ort, GRP[g.gruppe]?.kurz].filter(Boolean).join(' '); doc.l = [gesD.typen[g.typ], g.ort, g.geschaeftstaetig ? '' : 'nicht mehr aktiv'].filter(Boolean).join(' · '); doc.g = Math.round(b); doc.p = g.geschaeftstaetig ? +Math.min(4, Math.log10(1 + b)).toFixed(1) : -3; }
    } else if (GRP[p[1]]) { const g = GRP[p[1]]; doc.a = 'v'; doc.p = 7; doc.l = 'Versicherungsgruppe'; doc.q = [g.kurz, ...(g.marken || [])].join(' '); }
    else { doc.a = 's'; doc.p = 1; }
  } else if (p[0] === 'folgen' && p.length > 1) { doc.a = 'p'; doc.g = +p[1].split('-')[0]; main = main.replace(/<article[\s\S]*?<\/article>/g, ' '); }
  else if (p[0] === 'meldungen' || p[0] === 'folgen') main = main.replace(/<article[\s\S]*?<\/article>/g, ' ');
  dazu(doc, zeilen(main), teil);
}

// ---------- Schreiben ----------
const ziel = join(root, 'daten/suche'); rmSync(ziel, { recursive: true, force: true }); mkdirSync(ziel, { recursive: true }); mkdirSync(join(root, 'suche'), { recursive: true });
const teile = {};
for (const [name, ds] of Object.entries(texte)) {
  const s = [], nr = new Map();
  const d = ds.map(([i, z]) => [i, z.map(b => b.map(x => { if (!nr.has(x)) { nr.set(x, s.length); s.push(x); } return nr.get(x); }))]);
  const inhalt = JSON.stringify({ s, d });
  teile[name] = createHash('sha1').update(inhalt).digest('hex').slice(0, 10);
  writeFileSync(join(ziel, `text-${name}.json`), inhalt);
}
writeFileSync(join(ziel, 'kern.json'), JSON.stringify({ arten: ARTEN, teile, docs }));
copyFileSync(join(root, 'tools/suche-client.js'), join(root, 'suche/suche.js'));
const v = createHash('sha1').update(lies('tools/suche-client.js')).digest('hex').slice(0, 8);

writeFileSync(join(root, 'suche/index.html'), kopf('Suche – Versicherungs News Kompakt', 'Volltextsuche über alle Nachrichten, Podcastfolgen, Versicherer, Tarife und Versicherungsbedingungen.', 1, `<link rel="canonical" href="${SITE}/suche/">\n`, 'suche').replace('content="index,follow,max-image-preview:large,max-snippet:-1"', 'content="noindex,follow"') + `
<main class="wrap suche">
<h1>Suche</h1>
<form class="sbox" role="search" action="./" method="get"><input id="sq" name="q" type="search" placeholder="Versicherer, Tarif, Nachricht oder Klausel" aria-label="Ganze Website durchsuchen" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" autofocus></form>
<div class="flt" id="sf" role="group" aria-label="Treffer eingrenzen" hidden></div>
<p class="meta" id="ss" role="status" aria-live="polite"></p>
<div id="sr"></div>
<noscript><p class="note">Die Suche braucht JavaScript. Alle Bereiche finden Sie auch über das Menü oben.</p></noscript>
</main>
${fuss(1)}<script type="module">
import { Suche, stellen } from './suche.js?v=${v}';
const $=i=>document.getElementById(i),q=$('sq'),R=$('sr'),F=$('sf'),S=$('ss'),el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const BSP=['HUK-COBURG','Fahrraddiebstahl','grobe Fahrlässigkeit','Altersvorsorgedepot','Combined Ratio','Berufsunfähigkeit'];
let M=null,art='',mehr=30,laedt=true,fehler=false;const p=new URLSearchParams(location.search);q.value=q.value||p.get('q')||'';art=p.get('art')||'';
const mark=(ziel,text,bs)=>{let i=0;for(const [a,b] of stellen(text,bs)){ziel.append(text.slice(i,a));ziel.append(el('mark','',text.slice(a,b)));i=b}ziel.append(text.slice(i));return ziel};
const kurz=(t,bs,n=230)=>{if(t.length<=n)return t;const s=stellen(t,bs)[0];let a=s?Math.max(0,s[0]-70):0;if(a){const l=t.indexOf(' ',a);if(l>0&&l<(s?s[0]:a+20)+1)a=l+1}let b=Math.min(t.length,a+n);if(b<t.length){const l=t.lastIndexOf(' ',b);if(l>a+80)b=l}return(a?'… ':'')+t.slice(a,b)+(b<t.length?' …':'')};
// Sprungmarke direkt zur Fundstelle (Browser scrollt hin und markiert sie)
const marke=(z,bs)=>{for(const t of z){const s=stellen(t,bs)[0];if(!s)continue;let a=t.lastIndexOf(' ',s[0])+1,b=t.indexOf(' ',s[1]);if(b<0)b=t.length;for(let i=0;i<4&&b<t.length;i++){const l=t.indexOf(' ',b+1);b=l<0?t.length:l}const x=t.slice(a,b).split(' – ')[0].replace(/[\\s.,;:]+$/,'');if(x)return'#:~:text='+encodeURIComponent(x).replace(/-/g,'%2D')}return''};
function karte(x,bs){const a=el('article','treffer'),h=el('h3'),l=el('a');const z=M.zeilenText(x.zeile);l.href='../'+x.d.u+(z&&!x.d.u.includes('#')?marke(z,bs):'');mark(l,x.d.t,bs);h.append(l);a.append(el('p','k',x.d.l||''),h);
let t='';if(x.imTitel&&(x.d.d||x.d.a==='n'))t=x.d.d||M.ersteZeile(x.d);else if(z)t=z.length>1?z[0]+': '+z.slice(1).join(' · '):z[0];if(!t||!x.imTitel&&!stellen(t,bs).length)t=x.d.d&&stellen(x.d.d,bs).length?x.d.d:x.d.d||t;if(t)a.append(mark(el('p','t'),kurz(t,bs),bs));
if(x.d.x){const s=el('a','q','Quelle: '+x.d.x[0]+' →');s.href=x.d.x[1];s.rel='noopener';a.append(s)}return a}
const nf=n=>n.toLocaleString('de-DE');
function leer(){F.hidden=true;S.textContent='';const d=el('div','sbsp');d.append(el('p','meta','Durchsucht alle Nachrichten, Podcastfolgen mit Transkript, Versicherer, Tarife und Bedingungen. Zum Beispiel:'));const f=el('div','flt');for(const b of BSP){const k=el('button','',b);k.type='button';k.onclick=()=>{q.value=b;neu();q.focus()};f.append(k)}d.append(f);R.replaceChildren(d)}
function zeig(){if(fehler){S.textContent='Die Suche konnte nicht geladen werden. Bitte die Seite neu laden.';return}if(!M){S.textContent=q.value.trim()?'Suche wird geladen …':'';return}
const wort=q.value.trim();if(wort.length<2){leer();return}
let e=M.suche(wort),hinweis='';if(!laedt&&(!e.treffer.length||!e.alle)){const k=M.korrektur(wort);if(k){const e2=M.suche(k);if(e2.treffer.length&&(e2.alle||!e.treffer.length)){e=e2;hinweis='Nichts zu „'+wort+'“ gefunden. Gezeigt wird „'+k+'“. '}}}
if(!laedt&&e.treffer.length&&!e.alle)hinweis+='Kein Eintrag enthält alle Wörter, hier die besten Teiltreffer. ';
const g={};for(const x of e.treffer)(g[x.d.a]??=[]).push(x);if(art&&!g[art]&&!laedt)art='';
S.textContent=e.treffer.length?hinweis+nf(art&&g[art]?g[art].length:e.treffer.length)+' Treffer'+(art&&g[art]?' in „'+M.arten[art]+'“':'')+(laedt?', Volltext wird noch geladen …':''):laedt?'Volltext wird geladen …':'Nichts gefunden zu „'+wort+'“. Versuchen Sie ein kürzeres oder anderes Wort.';
F.hidden=!e.treffer.length;const ord=Object.keys(g).sort((a,b)=>g[b][0].p-g[a][0].p);
F.replaceChildren(...[['','Alle',e.treffer.length],...Object.keys(M.arten).filter(k=>g[k]).map(k=>[k,M.arten[k],g[k].length])].map(([k,n,c])=>{const b=el('button','',n+' ');b.append(el('small','',nf(c)));b.type='button';b.setAttribute('aria-pressed',k===art);b.onclick=()=>{art=k;mehr=30;url();zeig()};return b}));
const aus=document.createDocumentFragment(),bs=e.begriffe;
if(art&&g[art]){const n=el('div','nl');g[art].slice(0,mehr).forEach(x=>n.append(karte(x,bs)));aus.append(n);if(g[art].length>mehr){const b=el('button','btn','Weitere Treffer anzeigen');b.type='button';b.onclick=()=>{mehr+=30;zeig()};aus.append(b)}}
else if(!art)for(const k of ord){const s=el('section'),h=el('h2','',M.arten[k]),n=el('div','nl');g[k].slice(0,4).forEach(x=>n.append(karte(x,bs)));s.append(h,n);if(g[k].length>4){const b=el('button','btn','Alle '+nf(g[k].length)+' in „'+M.arten[k]+'“');b.type='button';b.onclick=()=>{art=k;mehr=30;url();zeig();scrollTo(0,0)};s.append(b)}aus.append(s)}
R.replaceChildren(aus)}
function url(){const u=new URLSearchParams();if(q.value.trim())u.set('q',q.value.trim());if(art)u.set('art',art);try{history.replaceState(null,'',location.pathname+(u.size?'?'+u:''))}catch(e){}}
let uhr;const neu=()=>{art='';mehr=30;url();zeig()};q.addEventListener('input',()=>{clearTimeout(uhr);uhr=setTimeout(neu,120)});q.form.addEventListener('submit',e=>{e.preventDefault();clearTimeout(uhr);neu();q.blur()});
const hol=async u=>{const r=await fetch(u);if(!r.ok)throw Error(u);return r.json()};
zeig();try{const k=await hol('../daten/suche/kern.json');M=new Suche(k);zeig();await Promise.all(Object.entries(k.teile).map(async([n,v])=>M.text(await hol('../daten/suche/text-'+n+'.json?v='+v))));laedt=false;zeig()}catch(e){console.error(e);if(M){laedt=false;zeig();S.textContent+=' (Volltext nicht erreichbar, nur Titel durchsucht)'}else{fehler=true;zeig()}}
</script>
</body></html>
`);
console.log(`Suche: ${docs.length} Einträge, Index ${['kern', ...Object.keys(texte).map(n => 'text-' + n)].map(n => `${n} ${Math.round(lies(`daten/suche/${n}.json`).length / 1024)} KB`).join(', ')}.`);
