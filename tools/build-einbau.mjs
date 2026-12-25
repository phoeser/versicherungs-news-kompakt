// Vergleich zum Einbauen: Ranglisten je Sparte als Rahmen (iframe) für fremde Websites, zum Beispiel von Maklern.
// Eingabe:  daten/avb.json
// Ausgabe:  einbau/<sparte>/index.html (nur der Rahmen, nicht für Suchmaschinen), avb/einbauen/index.html (Baukasten mit Vorschau)
// Aufruf:   node tools/build-einbau.mjs (läuft auch am Ende von build-avb.mjs)
// Die Adressen einbau/<sparte>/ und ihre Parameter n, a und hell stehen auf fremden Seiten: nicht umbenennen.
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { kopf, fuss, esc, datum, SITE } from './seite.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const daten = JSON.parse(readFileSync(ROOT + 'daten/avb.json', 'utf8'));
const schreib = (p, s) => { mkdirSync(ROOT + p.replace(/[^/]+$/, ''), { recursive: true }); writeFileSync(ROOT + p, s); };
const slug = s => s.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss').replace(/\+/g, 'und').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const MIN = 5; // Sparten mit weniger bewerteten Tarifen taugen nicht für eine Rangliste
const ZEILE = 56, RAHMEN = 152; // Höhe in Pixeln: je Zeile und für Kopf, Fuß und Rand
const KL = { Top: '#1f9d63', Stark: '#2f8f83', Gut: '#5b6ee1', Solide: '#b07a00', Basis: '#8a8a99' };

const SP = daten.sparten.map(s => ({ s, T: s.tarife.filter(t => !t.bewertung.vorlaeufig && t.bewertung.score != null) })).filter(x => x.T.length >= MIN);
rmSync(ROOT + 'einbau', { recursive: true, force: true });
for (const { s, T } of SP) schreib(`einbau/${s.id}/index.html`, `<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${esc(s.name)}: Bedingungen im Vergleich</title><link rel="canonical" href="${SITE}/avb/${s.id}/">
<style>:root{--bg:#fff;--ink:#1a1726;--mute:#5d5870;--line:#e4e1ee;--link:#5a35d6}.dunkel{--bg:#14111f;--ink:#f3f1fa;--mute:#b3adc8;--line:#322c48;--link:#b79bff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.35 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{height:74px;padding:12px 14px 0}h1{font-size:17px;margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}header p{margin:3px 0 0;font-size:13px;color:var(--mute);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
ol{list-style:none;margin:0;padding:0}li{height:${ZEILE}px;border-top:1px solid var(--line)}li[hidden]{display:none}
li a{display:flex;align-items:center;gap:12px;height:100%;padding:0 14px;color:inherit;text-decoration:none}li a:hover b,li a:focus-visible b{text-decoration:underline}
.r{flex:none;width:28px;color:var(--mute);font-size:13px}.n{flex:1;min-width:0}.n b,.n span{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.n span{font-size:13px;color:var(--mute)}
.p{flex:none;text-align:right}.p b{font-size:19px}.k{display:inline-block;min-width:52px;text-align:center;font-size:12px;font-weight:700;color:#fff;border-radius:999px;padding:2px 8px;margin-left:8px}
footer{border-top:1px solid var(--line);height:76px;padding:9px 14px;font-size:12px;color:var(--mute)}footer a{color:var(--link)}</style></head><body>
<header><h1>${esc(s.name)}: Bedingungen im Vergleich</h1><p id="u">Die stärksten von ${T.length} bewerteten Tarifen</p></header>
<ol>${T.map((t, i) => `<li data-a="${slug(t.anbieter)}"${i >= 5 ? ' hidden' : ''}><a href="${SITE}/avb/tarif/${t.id}/" target="_blank" rel="noopener"><span class="r">${t.rang}.</span><span class="n"><b>${esc(t.anbieter)}</b><span>${esc(t.tarif)}</span></span><span class="p"><b>${t.bewertung.score}</b><span class="k" style="background:${KL[t.bewertung.klasse]}">${esc(t.bewertung.klasse)}</span></span></a></li>`).join('\n')}</ol>
<footer>Punkte von 0 bis 100, nur für die Bedingungen, nicht für Preis oder Service. Stand ${datum(daten.kennzahlen.stand)}. <a href="${SITE}/avb/${s.id}/" target="_blank" rel="noopener">Alle Tarife mit Fundstellen</a></footer>
<script>(()=>{const P=new URLSearchParams(location.search),n=Math.min(20,Math.max(1,parseInt(P.get('n'))||5)),A=(P.get('a')||'').split(',').filter(Boolean),L=[...document.querySelectorAll('li')];
if(P.get('hell')==='0')document.documentElement.className='dunkel';
const T=A.length?L.filter(l=>A.includes(l.dataset.a)):L;(T.length?T:L).forEach(l=>l.v=1);let i=0;for(const l of L)l.hidden=!(l.v&&i++<n);
if(A.length&&T.length)document.getElementById('u').textContent='Auswahl aus ${T.length} Tarifen, Rang im Gesamtfeld';})()</script></body></html>
`);

const D = SP.map(({ s, T }) => ({ id: s.id, name: s.name, anbieter: [...new Map(T.map(t => [slug(t.anbieter), { id: slug(t.anbieter), name: t.anbieter, n: 0 }])).values()].map(a => ({ ...a, n: T.filter(t => slug(t.anbieter) === a.id).length })).sort((a, b) => a.name.localeCompare(b.name, 'de')), n: T.length }));
const rahmen = (sp, n) => `<iframe src="${SITE}/einbau/${sp.id}/?n=${n}" title="${esc(sp.name)}: Bedingungen im Vergleich" style="width:100%;height:${RAHMEN + n * ZEILE}px;border:1px solid #ddd;border-radius:12px" loading="lazy"></iframe>\n<p>Quelle: <a href="${SITE}/avb/${sp.id}/">Versicherungs News Kompakt</a></p>`;
schreib('avb/einbauen/index.html', kopf('Versicherungsvergleich für die eigene Website – Versicherungs News Kompakt', 'Kostenloser Vergleich der Versicherungsbedingungen zum Einbauen: Sparte wählen, Code kopieren, fertig. Für Makler, Vermittler, Blogs und Redaktionen, immer aktuell.', 2, `<link rel="canonical" href="${SITE}/avb/einbauen/">\n`, 'avb') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">AVB-Check</a> › Vergleich zum Einbauen</p><p class="kicker">Für Makler, Vermittler und Redaktionen · kostenlos</p><h1>Unser Vergleich auf Ihrer Website</h1>
<p class="lead">Wählen Sie eine Sparte, kopieren Sie den Code und fügen Sie ihn auf Ihrer Seite ein. Die Rangliste bleibt danach von selbst aktuell.</p></section>
<div class="eb-g"><div class="scard sf-mein"><h2>1. Zusammenstellen</h2>
<div class="sf-wahl"><label>Sparte<select id="eb-s">${D.map(s => `<option value="${s.id}">${esc(s.name)} (${s.n} Tarife)</option>`).join('')}</select></label>
<label>Anzahl der Tarife<select id="eb-n"><option>3</option><option selected>5</option><option>10</option><option>20</option></select></label>
<label>Farbe<select id="eb-f"><option value="1">Hell</option><option value="0">Dunkel</option></select></label></div>
<details id="eb-d"><summary><b>Nur bestimmte Anbieter zeigen</b></summary><p class="meta">Ohne Auswahl erscheinen die besten Tarife aller Anbieter. Mit Auswahl steht im Rahmen, dass es eine Auswahl ist, und der Rang bezieht sich weiter auf alle Tarife.</p><div id="eb-a" class="eb-a"></div></details>
<h2>2. Code kopieren</h2>
<textarea id="eb-c" class="eb-c" readonly rows="7" aria-label="Code zum Einbauen">${esc(rahmen(D[0], 5))}</textarea>
<p class="bt-aktion"><button type="button" class="btn primary" id="eb-k">Code kopieren</button> <span class="meta" id="eb-ok" role="status"></span></p></div>
<div><h2 class="eb-v">Vorschau</h2><div id="eb-v">${rahmen(D[0], 5).split('\n')[0].replace(`${SITE}/`, '../../')}</div></div></div>
<h2>So kommt der Code auf die Seite</h2>
<ul><li><b>WordPress:</b> im Beitrag den Block „Individuelles HTML“ einfügen und den Code hineinkopieren.</li><li><b>Wix, Jimdo und andere Baukästen:</b> das Element „HTML einbetten“ oder „Code“ wählen.</li><li><b>Eigene Website:</b> den Code an der gewünschten Stelle in die Seite setzen.</li></ul>
<h2>Das sollten Sie wissen</h2>
<ul><li>Der Einbau ist kostenlos. Bitte lassen Sie den Quellenhinweis stehen, das verlangt die Lizenz <a href="https://creativecommons.org/licenses/by/4.0/deed.de" rel="noopener">CC BY 4.0</a>.</li>
<li>Bewertet werden nur die Versicherungsbedingungen, nicht Preis, Service oder Finanzstärke. Der Vergleich ersetzt keine Beratung und keine Dokumentation.</li>
<li>Der Rahmen setzt keine Cookies und zählt keine Besucher. Wie bei jedem eingebetteten Inhalt wird beim Laden die IP-Adresse an unseren Hoster übertragen. Bitte nennen Sie das in Ihrer Datenschutzerklärung.</li>
<li>Einen einzelnen Tarif hervorheben? Dafür gibt es das <a href="../siegel/">Score-Siegel</a>.</li></ul>
</main>
${fuss(2)}<script>
(()=>{const D=${JSON.stringify(D)},$=i=>document.getElementById(i),e=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const sp=()=>D.find(s=>s.id===$('eb-s').value);
function liste(){$('eb-a').innerHTML=sp().anbieter.map(a=>'<label><input type="checkbox" value="'+a.id+'"> '+e(a.name)+' ('+a.n+')</label>').join('')}
function neu(){const s=sp(),A=[...$('eb-a').querySelectorAll('input:checked')].map(i=>i.value),max=A.length?s.anbieter.filter(a=>A.includes(a.id)).reduce((x,a)=>x+a.n,0):s.n,n=Math.min(+$('eb-n').value,max);
const q='?n='+n+(A.length?'&a='+A.join(','):'')+($('eb-f').value==='0'?'&hell=0':'');
const r=b=>'<iframe src="'+b+'einbau/'+s.id+'/'+q.replace(/&/g,'&amp;')+'" title="'+e(s.name)+': Bedingungen im Vergleich" style="width:100%;height:'+(${RAHMEN}+n*${ZEILE})+'px;border:1px solid #ddd;border-radius:12px" loading="lazy"></iframe>';
$('eb-c').value=r('${SITE}/')+'\\n<p>Quelle: <a href="${SITE}/avb/'+s.id+'/">Versicherungs News Kompakt</a></p>';$('eb-v').innerHTML=r('../../');$('eb-ok').textContent='';}
$('eb-s').onchange=()=>{liste();neu()};$('eb-n').onchange=$('eb-f').onchange=neu;$('eb-a').onchange=neu;
$('eb-k').onclick=async()=>{const c=$('eb-c');try{await navigator.clipboard.writeText(c.value)}catch{c.select();document.execCommand('copy')}$('eb-ok').textContent='Kopiert'};
const w=new URLSearchParams(location.search).get('sp');if(w&&D.some(s=>s.id===w))$('eb-s').value=w;liste();neu();})();
</script>
</body></html>
`);
console.log(`Vergleich zum Einbauen: ${SP.length} Sparten.`);
