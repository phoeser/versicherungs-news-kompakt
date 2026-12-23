// Suche über alle Seiten (daten/suche.json) und Vergleich zweier Gesellschaften (versicherer/vergleich/, daten/vergleich.json)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { esc, SITE, kopf, fuss } from './seite.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const db = JSON.parse(readFileSync(join(root, 'daten/gesellschaften.json'), 'utf8'));
const vdb = JSON.parse(readFileSync(join(root, 'daten/versicherer.json'), 'utf8'));
const GR = Object.fromEntries(vdb.versicherer.map(g => [g.id, g]));
const J = '2025', VJ = '2024';

// Kennzahlen für den Vergleich: [Schlüssel, Bezeichnung, Format, besser]
const KZ = {
  alle: [['verd_bbe', 'Beiträge (verdient, brutto)', 'mio'], ['wachstum_verd_bbe', 'Wachstum zum Vorjahr', 'plus', 'hoch'], ['solvenzquote', 'Solvenzquote (SFCR)', 'proz', 'hoch'], ['kapitalanlagen', 'Kapitalanlagen', 'mio'], ['nettoverzinsung', 'Nettoverzinsung', 'proz', 'hoch']],
  schaden_unfall: [['combined_ratio_brutto', 'Combined Ratio brutto', 'proz', 'tief'], ['schadenquote_brutto', 'Schadenquote brutto', 'proz', 'tief'], ['kostenquote_brutto', 'Kostenquote brutto', 'proz', 'tief'], ['vt_ergebnis_nach_schwr', 'Vt. Ergebnis nach Schwankungsrückstellung', 'proz', 'hoch']],
  leben: [['stornoquote', 'Stornoquote', 'proz', 'tief'], ['abschlusskostenquote', 'Abschlusskostenquote', 'proz', 'tief'], ['verwaltungskostenquote', 'Verwaltungskostenquote', 'proz', 'tief'], ['rfb_zufuehrungsquote', 'Zuführung zur RfB', 'proz', 'hoch']],
  kranken: [['versicherte_personen', 'Versicherte Personen', 'stk'], ['leistungsquote', 'Leistungsquote', 'proz'], ['abschlusskostenquote', 'Abschlusskostenquote', 'proz', 'tief'], ['verwaltungskostenquote', 'Verwaltungskostenquote', 'proz', 'tief']],
};
const ZW = ['kfz_haftpflicht', 'kfz_sonstige', 'haftpflicht', 'unfall', 'wohngebaeude', 'hausrat', 'rechtsschutz'];

export function vergleichDaten() {
  return db.gesellschaften.filter(g => ['leben', 'kranken', 'schaden_unfall'].includes(g.typ)).map(g => {
    const w = j => { const a = g.jahre?.[j] || {}; const o = {}; for (const [k] of [...KZ.alle, ...(KZ[g.typ] || [])]) { const v = k === 'solvenzquote' ? (j === J ? g.solvenz?.quote : null) : a[k]; if (v != null) o[k] = v; } return o; };
    const z = {}; for (const k of ZW) { const x = g.zweige?.[k]?.[J]; if (x) z[k] = { b: x.verd_bbe, cr: x.combined_ratio_brutto, n: x.vertraege_tsd, d: x.durchschnittsbeitrag_eur }; }
    const bs = {}; for (const [sp, v] of Object.entries(g.beschwerden || {})) if (v[J]?.je_100000 != null) bs[sp] = v[J].je_100000;
    return { id: g.id, n: g.name, t: g.typ, g: GR[g.gruppe]?.kurz || null, a: g.geschaeftstaetig ? 1 : 0, [J]: w(J), [VJ]: w(VJ), z, bs, k: g.kunden_angabe ? { n: g.kunden_angabe.wert, j: g.kunden_angabe.jahr } : null };
  });
}

export function sucheDaten(ranglisten) {
  return [
    ...vdb.versicherer.map(v => ({ n: v.name, k: 'Gruppe', u: `versicherer/${v.id}/`, q: [v.kurz, ...(v.marken || [])].join(' ') })),
    ...db.gesellschaften.map(g => ({ n: g.name, k: db.typen[g.typ], u: `versicherer/gesellschaft/${g.id}/`, q: [g.bafin_name, g.ort, GR[g.gruppe]?.kurz || ''].join(' '), w: Math.round((g.geschaeftstaetig ? 1 : 0.001) * (g.jahre?.[J]?.verd_bbe || 0)) })),
    ...ranglisten.map(r => ({ n: r.titel, k: 'Rangliste', u: `versicherer/ranglisten/${r.slug}/`, q: r.thema })),
  ];
}

// Suchfeld, das daten/suche.json lädt; up = Pfad zur Wurzel
export const SUCHFELD = (up, id = 'gs') => `<div class="vsuche" role="search"><input id="${id}" type="search" placeholder="Versicherer, Marke oder Rangliste suchen, z. B. HUK, Debeka, Kfz" aria-label="Datenbank durchsuchen" autocomplete="off"><ul id="${id}l" class="vsuche-l" hidden></ul></div>
<script>(()=>{const i=document.getElementById('${id}'),l=document.getElementById('${id}l');let D=null;const n=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/ß/g,'ss');
async function lade(){if(!D){D=(await (await fetch('${up}daten/suche.json')).json()).map(x=>({...x,s:n(x.n+' '+x.q)}));}}
i.addEventListener('focus',lade);i.addEventListener('input',async()=>{await lade();const q=n(i.value.trim());if(q.length<2){l.hidden=true;return;}const t=q.split(/\\s+/);const r=D.filter(x=>t.every(w=>x.s.includes(w))).sort((a,b)=>(a.k==='Gruppe'?0:1)-(b.k==='Gruppe'?0:1)||(b.w||0)-(a.w||0)||a.n.length-b.n.length).slice(0,12);
l.innerHTML=r.length?r.map(x=>'<li><a href="${up}'+x.u+'">'+x.n.replace(/[<&]/g,c=>c==='<'?'&lt;':'&amp;')+' <small>'+x.k+'</small></a></li>').join(''):'<li class="vmute">Hier nichts gefunden</li>';l.insertAdjacentHTML('beforeend','<li><a href="${up}suche/?q='+encodeURIComponent(i.value.trim())+'">Ganze Website durchsuchen <small>alle Treffer</small></a></li>');l.hidden=false;});
i.addEventListener('keydown',e=>{if(e.key==='Enter'){const a=l.querySelector('a');if(a)location.href=a.href;}});})();</script>`;

const seite = () => kopf('Versicherer vergleichen: zwei Gesellschaften nebeneinander – Versicherungs News Kompakt',
  'Zwei Versicherungsgesellschaften direkt vergleichen: Beiträge, Wachstum, Combined Ratio, Kosten, Solvenzquote und Beschwerden, mit Quellen.', 2,
  `<link rel="canonical" href="${SITE}/versicherer/vergleich/">\n`) + `
<main class="wrap">
<section class="vhero">
<p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Versicherer</a> › Vergleich</p>
<p class="kicker">Vergleich</p>
<h1>Zwei Versicherer <span class="g">nebeneinander</span></h1>
<p class="lead">Wählen Sie zwei Gesellschaften. Am aussagekräftigsten ist der Vergleich innerhalb derselben Art, also zwei Kfz-Versicherer oder zwei Lebensversicherer.</p>
<div class="sfilter vvgl"><input id="a" list="dl" placeholder="Erste Gesellschaft, z. B. HUK-COBURG" aria-label="Erste Gesellschaft"><input id="b" list="dl" placeholder="Zweite Gesellschaft, z. B. Allianz Versicherung" aria-label="Zweite Gesellschaft"><datalist id="dl"></datalist></div>
</section>
<div id="erg"><p class="vmute">Noch keine zwei Gesellschaften gewählt.</p></div>
<p class="meta vfoot">Werte 2025 und 2024 laut BaFin-Erstversicherungsstatistik und -Beschwerdestatistik, Solvenzquote aus dem SFCR der Gesellschaft. Jede Zahl mit Quelle auf der Seite der Gesellschaft. <b>Besser</b> markiert den günstigeren Wert, wo sich das eindeutig sagen lässt. Daten als <a href="../../daten/vergleich.json">JSON</a>.</p>
</main>
${fuss(2)}<script>
(async()=>{const K=${JSON.stringify(KZ)},ZW=${JSON.stringify(ZW)},ZN=${JSON.stringify(Object.fromEntries(ZW.map(z => [z, db.zweige[z]])))},T=${JSON.stringify(db.typen)};
const D=await (await fetch('../../daten/vergleich.json')).json(),by=Object.fromEntries(D.map(x=>[x.id,x])),bn={};
const lab=x=>x.n+' ('+T[x.t]+(x.a?'':', nicht mehr aktiv')+')';D.forEach(x=>bn[lab(x)]=x);
document.getElementById('dl').innerHTML=D.slice().sort((x,y)=>x.n.localeCompare(y.n,'de')).map(x=>'<option value="'+lab(x).replace(/"/g,'&quot;')+'">').join('');
const nf=(v,d)=>v.toLocaleString('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d});
const F={mio:v=>v>=1000?nf(v/1000,2)+' Mrd. €':nf(v,1)+' Mio. €',proz:v=>nf(v,1)+' %',plus:v=>(v>0?'+':'')+nf(v,1)+' %',stk:v=>v>=1e6?nf(v/1e6,2)+' Mio.':nf(v,0),eur:v=>nf(v,0)+' €',tsd:v=>v>=1000?nf(v/1000,2)+' Mio.':nf(v,0)+' Tsd.'};
let LA='A',LB='B';const esc=s=>String(s).replace(/[<&"]/g,c=>({'<':'&lt;','&':'&amp;','"':'&quot;'})[c]);
const zeile=(l,va,vb,f,besser)=>{const fa=va==null?'–':F[f](va),fb=vb==null?'–':F[f](vb);let ca='',cb='';if(besser&&va!=null&&vb!=null&&va!==vb){const aB=besser==='hoch'?va>vb:va<vb;ca=aB?' vgut':'';cb=aB?'':' vgut';}return '<tr><th scope="row">'+l+'</th><td class="num'+ca+'" data-l="'+LA+'">'+fa+'</td><td class="num'+cb+'" data-l="'+LB+'">'+fb+'</td></tr>';};
function zeig(){const A=bn[document.getElementById('a').value],B=bn[document.getElementById('b').value];if(!A||!B)return;
history.replaceState(null,'','?a='+A.id+'&b='+B.id);const kz=x=>esc(x.n.length>28?x.n.slice(0,26)+'…':x.n);LA=kz(A);LB=kz(B);
const ks=[...K.alle,...(A.t===B.t?K[A.t]:[])];let h='<div class="vtab-wrap"><table class="vtab gtab vvt"><thead><tr><th scope="col">2025</th><th scope="col" class="num"><a href="../gesellschaft/'+A.id+'/">'+esc(A.n)+'</a></th><th scope="col" class="num"><a href="../gesellschaft/'+B.id+'/">'+esc(B.n)+'</a></th></tr></thead><tbody>';
h+='<tr><th scope="row">Art</th><td class="num" data-l="'+LA+'">'+T[A.t]+'</td><td class="num" data-l="'+LB+'">'+T[B.t]+'</td></tr><tr><th scope="row">Gruppe</th><td class="num" data-l="'+LA+'">'+esc(A.g||'–')+'</td><td class="num" data-l="'+LB+'">'+esc(B.g||'–')+'</td></tr>';
ks.forEach(([k,l,f,b])=>{h+=zeile(l,A['2025'][k],B['2025'][k],f,b);});
if(A.k||B.k)h+=zeile('Kunden laut Unternehmen',A.k?.n,B.k?.n,'stk');
const zw=ZW.filter(z=>A.z[z]||B.z[z]);if(zw.length){h+='<tr class="vmarkt"><th scope="row" colspan="3">Sparten: Combined Ratio und Verträge</th></tr>';zw.forEach(z=>{h+=zeile(ZN[z]+': Combined Ratio',A.z[z]?.cr,B.z[z]?.cr,'proz','tief');h+=zeile(ZN[z]+': Verträge',A.z[z]?.n,B.z[z]?.n,'tsd');h+=zeile(ZN[z]+': Ø-Beitrag',A.z[z]?.d,B.z[z]?.d,'eur');});}
const bs=[...new Set([...Object.keys(A.bs),...Object.keys(B.bs)])];if(bs.length){h+='<tr class="vmarkt"><th scope="row" colspan="3">Beschwerden je 100.000 Verträge</th></tr>';bs.forEach(s=>{h+=zeile(s,A.bs[s],B.bs[s],'proz'.replace('proz','proz'),'tief').replace(/ %/g,'');});}
h+='</tbody></table></div>';if(A.t!==B.t)h='<p class="note">Die beiden Gesellschaften sind unterschiedlicher Art ('+T[A.t]+' und '+T[B.t]+'). Verglichen werden nur die gemeinsamen Kennzahlen.</p>'+h;
document.getElementById('erg').innerHTML=h;}
['a','b'].forEach(i=>document.getElementById(i).addEventListener('change',zeig));
const p=new URLSearchParams(location.search);if(by[p.get('a')])document.getElementById('a').value=lab(by[p.get('a')]);if(by[p.get('b')])document.getElementById('b').value=lab(by[p.get('b')]);zeig();})();
</script>
</body></html>
`;

export function schreiben(out, ranglisten) {
  writeFileSync(join(root, 'daten', 'vergleich.json'), JSON.stringify(vergleichDaten()));
  writeFileSync(join(root, 'daten', 'suche.json'), JSON.stringify(sucheDaten(ranglisten)));
  mkdirSync(join(out, 'vergleich'), { recursive: true });
  writeFileSync(join(out, 'vergleich', 'index.html'), seite());
}
