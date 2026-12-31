// Baut die Startseite, das Nachrichtenarchiv, die Folgenseiten und die Kurzinfos für KI-Assistenten (llms.txt)
// aus daten/meldungen.json und daten/folgen.json. Alles steht als fertiges HTML in der Seite,
// damit Suchmaschinen und KI-Crawler (die oft kein JavaScript ausführen) jede Meldung lesen können.
// Aufruf: node tools/build-start.mjs (läuft auch automatisch am Ende von build-versicherer.mjs)
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { esc, de, SITE, ICON, kopf, fuss, ZAEHLER_JS } from './seite.mjs';
import { ladeKlauseln } from './klauseln.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const lies = p => JSON.parse(readFileSync(join(root, p), 'utf8'));
const schreib = (p, s) => { mkdirSync(dirname(join(root, p)), { recursive: true }); writeFileSync(join(root, p), s); };

const { rubriken: C, meldungen } = lies('daten/meldungen.json');
const { show, folgen } = lies('daten/folgen.json');
const avb = existsSync(join(root, 'daten/avb.json')) ? lies('daten/avb.json') : null;
const ges = existsSync(join(root, 'daten/gesellschaften.json')) ? lies('daten/gesellschaften.json') : null;
const grp = existsSync(join(root, 'daten/versicherer.json')) ? lies('daten/versicherer.json') : null;
const rl = existsSync(join(root, 'daten/ranglisten.json')) ? lies('daten/ranglisten.json') : null;

const TAG = ['So', 'Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa'];
const dt = iso => new Date(iso + 'T12:00:00Z');
const kurzDatum = iso => { const d = dt(iso); return `${TAG[d.getUTCDay()]}, ${d.getUTCDate()}.${d.getUTCMonth() + 1}.`; };
const langDatum = iso => dt(iso).toLocaleDateString('de-DE', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
const vollDatum = iso => dt(iso).toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
const folgePfad = f => `folgen/${f.nr}-${f.slug}/`;
const ld = o => `<script type="application/ld+json">${JSON.stringify(o).replace(/</g, '\\u003c')}</script>`;

const order = [...meldungen].sort((a, b) => b.datum.localeCompare(a.datum));
const neueste = order[0]?.datum || new Date().toISOString().slice(0, 10);
const eps = [...folgen].sort((a, b) => b.nr - a.nr);
const stand = [neueste, eps[0]?.datum].filter(Boolean).sort().pop();
// Startseite: offen stehen nur Meldungen, die höchstens eine Woche alt sind (ab Bau-Datum). Ältere liegen
// zugeklappt direkt darunter (bis ARCHIV_TAGE), alles zusammen steht auf /meldungen/.
// Zusätzlich verschiebt FILTER_JS im Browser, was beim Besuch inzwischen älter als eine Woche ist.
const TAGE = 7, ARCHIV_TAGE = 35;
const heute = new Date().toISOString().slice(0, 10);
const vorTagen = t => new Date(dt(heute).getTime() - t * 864e5).toISOString().slice(0, 10);
const aktuell = order.filter(n => n.datum >= vorTagen(TAGE));
const aelter = order.filter(n => n.datum < vorTagen(TAGE) && n.datum >= vorTagen(ARCHIV_TAGE));
const woche = new Date(dt(neueste).getTime() - 6 * 864e5).toISOString().slice(0, 10);
let brief = order.filter(n => n.top && n.datum >= woche);
if (!brief.length) brief = order.filter(n => n.top).slice(0, 6);

const PUBLISHER = { '@type': 'Organization', '@id': `${SITE}/#org`, name: 'Versicherungs News Kompakt', url: `${SITE}/`,
  logo: { '@type': 'ImageObject', url: `${SITE}/img/cover.png`, width: 1400, height: 1400 },
  founder: { '@type': 'Person', name: show.autor }, sameAs: [show.spotify, show.apple, show.amazon, 'https://github.com/phoeser/versicherungs-news-kompakt'] };
const SERIE = { '@type': 'PodcastSeries', '@id': `${SITE}/#podcast`, name: show.name, url: `${SITE}/`, inLanguage: 'de-DE',
  description: 'Montags bis freitags die wichtigsten Nachrichten der Versicherungswirtschaft in acht bis zehn Minuten, gesprochen von Paul und Paula.',
  author: { '@type': 'Person', name: show.autor }, publisher: { '@id': `${SITE}/#org` }, image: `${SITE}/img/cover.png`, sameAs: [show.spotify, show.apple, show.amazon] };

// ---------- Bausteine ----------
const meldungHtml = (n, h = 'h3') => `<article id="m-${n.datum}-${slug(n.titel).slice(0, 40)}" data-c="${esc(n.rubrik)}"><p class="k"><b>${esc(C[n.rubrik])}</b><time datetime="${n.datum}">${esc(kurzDatum(n.datum))}</time></p><${h}>${esc(n.titel)}</${h}><p>${esc(n.text)}</p><a class="q" href="${esc(n.url)}" rel="noopener">Quelle: ${esc(n.quelle)} →</a></article>`;
const briefHtml = n => `<div class="card"><p class="kicker">${esc(C[n.rubrik])}</p><h3><a href="${esc(n.url)}" rel="noopener">${esc(n.titel)}</a></h3><p>${esc(n.text)}</p><p class="s"><time datetime="${n.datum}">${esc(kurzDatum(n.datum))}</time> · Quelle: <a href="${esc(n.url)}" rel="noopener">${esc(n.quelle)}</a></p></div>`;
const folgeKarte = (f, up) => `<article class="ep"><span class="tile"><span>FOLGE</span><b>${f.nr}</b></span><div><p class="meta"><time datetime="${f.datum}">${esc(langDatum(f.datum))}</time> · ${f.dauer_min} Min.</p><h3><a href="${up}${folgePfad(f)}">${esc(f.titel)}</a><small>${esc(f.untertitel)}</small></h3><p class="t">${esc(f.text)}</p><audio controls preload="none" src="${up}${esc(f.audio)}"></audio><p class="meta"><a href="${up}${folgePfad(f)}">Shownotes${f.skript ? ' und Transkript' : ''}</a> · <a href="${esc(f.spotify)}">Auf Spotify hören</a></p></div></article>`;
// Die neuesten Folgen als Kasten, alle älteren darunter als Einzeiler (Nummer und Titel).
const GROSSE_FOLGEN = 5;
const folgeZeile = (f, up) => `<li><a href="${up}${folgePfad(f)}"><b>Folge ${f.nr}</b><span>${esc(f.titel)}</span></a></li>`;
const folgenListe = up => {
  const alt = eps.slice(GROSSE_FOLGEN);
  return `<div class="eps">${eps.slice(0, GROSSE_FOLGEN).map(f => folgeKarte(f, up)).join('')}</div>${alt.length ? `\n<h3 class="ep-alt-h">Ältere Folgen</h3>\n<ul class="ep-alt">${alt.map(f => folgeZeile(f, up)).join('')}</ul>` : ''}`;
};
function slug(s) { return s.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }

// Filter und Suche: arbeitet auf den fertigen Artikeln, blendet nur aus.
const FILTER_JS = `<script>
(()=>{const C=${JSON.stringify(C)};const f=document.getElementById('flt'),L=document.getElementById('list');if(!f||!L)return;
const A=document.getElementById('aelter'),AL=A&&A.querySelector('.nl'),AZ=A&&A.querySelector('summary span'),frei=document.getElementById('frei');
if(A){const g=new Date(Date.now()-L.dataset.tage*864e5).toISOString().slice(0,10);
AL.prepend(...[...L.querySelectorAll('article')].filter(a=>a.querySelector('time').getAttribute('datetime')<g));A.hidden=!AL.children.length;}
const neu=[...L.querySelectorAll('article')],alt=A?[...AL.querySelectorAll('article')]:[],leer=document.createElement('p');leer.className='note';leer.textContent='Keine Meldung passt zu dieser Auswahl.';leer.hidden=true;L.appendChild(leer);
if(frei)frei.hidden=neu.length>0;
let cat='',q='',auto=false;f.insertAdjacentHTML('afterbegin',[['','Alle'],...Object.entries(C)].map(([k,v])=>'<button type="button" data-c="'+k+'" aria-pressed="'+(k==='')+'">'+v.replace(/&/g,'&amp;')+'</button>').join(''));
function draw(){const t=q.trim().toLowerCase(),akt=!!(cat||t);const zeig=x=>{let n=0;for(const a of x){const ok=(!cat||a.dataset.c===cat)&&(!t||a.textContent.toLowerCase().includes(t));a.hidden=!ok;if(ok)n++;}return n;};
const n=zeig(neu),m=zeig(alt);leer.hidden=!akt||n>0;leer.textContent=m?'In den letzten sieben Tagen keine passende Meldung, ältere Treffer stehen darunter.':'Keine Meldung passt zu dieser Auswahl.';if(frei)frei.hidden=akt||n>0;
if(A){A.hidden=!m;AZ.textContent='('+m+')';const auf=akt&&m>0&&(!!t||!n);if(auf&&!A.open){A.open=true;auto=true;}else if(!auf&&auto){A.open=false;auto=false;}}}
f.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;cat=b.dataset.c;for(const x of f.querySelectorAll('button'))x.setAttribute('aria-pressed',x===b);draw()});
document.getElementById('q').addEventListener('input',e=>{q=e.target.value;draw()});if(A)draw();})();
</script>`;
const THEME_JS = `<script>function vnkTheme(){var r=document.documentElement,n=(r.getAttribute('data-theme')||'dark')==='light'?'dark':'light';r.setAttribute('data-theme',n);try{localStorage.setItem('vnk-theme',n)}catch(e){}}</script>`;

// ---------- Klausel der Woche: wechselt jeden Montag, Reihenfolge fest und quer durch die Sparten ----------
const klauseln = avb ? ladeKlauseln(avb) : [];
const wocheNr = Math.floor((dt(heute).getTime() / 864e5 + 3) / 7); // Wochen seit Montag, 29.12.1969
const teilbar = (a, b) => b ? teilbar(b, a % b) : a;
let schritt = 37; while (klauseln.length && teilbar(schritt, klauseln.length) > 1) schritt++;
const kw = klauseln[(wocheNr * schritt) % (klauseln.length || 1)];
const klauselHtml = kw ? `<div class="sec-head" id="klausel"><div><p class="kicker">Klausel der Woche · ${esc(kw.sp.name)}</p><h2>${esc(kw.frage)}</h2></div></div>
<div class="scard"><p><b>${esc(kw.zahl)}.</b> ${esc(kw.erklaerung)}</p><p><a href="${kw.pfad}">Alle Tarife mit Fundstelle ansehen →</a></p><p class="meta"><a href="avb/klauseln/">Alle ${klauseln.length} Fragen im Klausel-Finder</a></p></div>` : '';

// ---------- Häufige Fragen (sichtbar + FAQPage) ----------
const k = avb?.kennzahlen;
const FAQ = [
  ['Was ist Versicherungs News Kompakt?', `Ein Nachrichtenportal und Podcast über die deutsche Versicherungswirtschaft von ${show.autor}. ${show.rhythmus} erscheint eine Folge mit Paul und Paula, dazu stehen hier alle Meldungen mit Link zur Originalquelle, eine Datenbank aller Versicherer in Deutschland und der AVB-Check.`],
  ['Wann erscheint eine neue Folge?', `${show.rhythmus}. Freitags gibt es den Wochenrückblick mit der Zahl der Woche. Zu hören auf Spotify, Apple Podcasts, Amazon Music und direkt auf dieser Website.`],
  ...(k ? [['Was ist der AVB-Check?', `Der AVB-Check vergleicht die Versicherungsbedingungen (AVB) von ${de(k.tarife, 0)} Tarifen aus ${k.sparten} Sparten und ${k.anbieter} Anbietern mit dem VNK-Bedingungsscore von 0 bis 100. Jede Regelung ist mit Fundstelle im Originaldokument belegt (${de(k.regelungen_mit_fundstelle, 0)} Fundstellen). Bewertet werden nur die Bedingungen, nicht Preis oder Service. Nach unserer Recherche ist das die erste offene AVB-Datenbank Deutschlands: kostenlos, unter CC BY 4.0 und per API und MCP-Server abrufbar.`]] : []),
  ...(ges ? [['Welche Daten enthält die Versicherer-Datenbank?', `Steckbriefe für ${ges.gesellschaften.length} Versicherungsunternehmen in Deutschland mit Kennzahlen aus der BaFin-Erstversicherungsstatistik und der BaFin-Beschwerdestatistik, Solvenzquoten aus den SFCR-Berichten, ${grp ? grp.versicherer.length + ' Konzernsteckbriefe' : 'Konzernsteckbriefe'}${rl ? ` und ${rl.ranglisten.length} Ranglisten` : ''}. Jede Zahl hat Quelle und Jahr.`]] : []),
  ['Kann ich die Daten weiterverwenden?', `Ja. Alle Daten gibt es offen als JSON (zum Beispiel ${SITE}/daten/avb.json und ${SITE}/daten/gesellschaften.json) und über den MCP-Server ${SITE.replace('https://', 'https://mcp.')}/mcp für KI-Assistenten. Die AVB-Daten stehen unter ${avb?.lizenz?.name || 'CC BY 4.0'}, bitte mit Quellenangabe „Versicherungs News Kompakt“.`],
];
const faqHtml = `<section id="fragen"><div class="sec-head"><div><p class="kicker">Gut zu wissen</p><h2>Häufige Fragen</h2></div></div>
<div class="faq">${FAQ.map(([q, a]) => `<details class="scard"><summary><b>${esc(q)}</b></summary><p>${esc(a)}</p></details>`).join('\n')}</div></section>`;
const faqLd = { '@type': 'FAQPage', mainEntity: FAQ.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) };

// ---------- Startseite ----------
{
  const titel = 'Versicherungs News Kompakt – Podcast und Nachrichten der Versicherungswelt';
  const besch = 'Montags bis freitags die wichtigsten Nachrichten der Versicherungswirtschaft: Personalien, Bilanzen, Tarife, Kampagnen, Regulierung und Deals. Als Portal und als Podcast mit Paul und Paula, dazu Versicherer-Datenbank und AVB-Check.';
  const graph = { '@context': 'https://schema.org', '@graph': [
    { '@type': 'WebSite', '@id': `${SITE}/#website`, url: `${SITE}/`, name: 'Versicherungs News Kompakt', inLanguage: 'de-DE', publisher: { '@id': `${SITE}/#org` }, description: besch },
    PUBLISHER,
    { ...SERIE, episode: eps.map(f => ({ '@type': 'PodcastEpisode', name: `Folge ${f.nr}: ${f.titel}`, url: `${SITE}/${folgePfad(f)}`, datePublished: f.datum })) },
    { '@type': 'ItemList', name: 'Aktuelle Meldungen', itemListElement: aktuell.slice(0, 30).map((n, i) => ({ '@type': 'ListItem', position: i + 1, name: n.titel, url: n.url })) },
    faqLd,
  ] };
  const html = `<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(titel)}</title><meta name="description" content="${esc(besch)}"><meta name="theme-color" content="#0c0a16"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta property="og:type" content="website"><meta property="og:site_name" content="Versicherungs News Kompakt"><meta property="og:locale" content="de_DE"><meta property="og:title" content="${esc(titel)}"><meta property="og:description" content="${esc(besch)}"><meta property="og:url" content="${SITE}/"><meta property="og:image" content="${SITE}/img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Versicherungs News Kompakt">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="${esc(titel)}"><meta name="twitter:description" content="${esc(besch)}"><meta name="twitter:image" content="${SITE}/img/og.jpg">
<link rel="canonical" href="${SITE}/"><link rel="alternate" type="application/rss+xml" title="Versicherungs News Kompakt: Nachrichten" href="${SITE}/feed.xml"><link rel="alternate" type="text/plain" title="Kurzinfo für KI-Assistenten" href="${SITE}/llms.txt">
${ld(graph)}
<link rel="icon" href="${ICON}">
<link rel="stylesheet" href="style.css"><style>.faq{display:grid;gap:10px}.faq details p{margin:10px 0 0}.faq summary{cursor:pointer}.wz{margin:18px 0}.wz a{color:inherit;text-decoration:none;display:block}.wz h3{margin:0 0 6px}.wz p{margin:0}</style><script>try{var t=localStorage.getItem('vnk-theme');if(t)document.documentElement.setAttribute('data-theme',t)}catch(e){}</script></head><body>
<header class="top"><div class="wrap"><a class="brand" href="./"><img src="${ICON}" alt=""><span>Versicherungs News <b>Kompakt</b></span></a>
<nav class="links"><a href="./#meldungen">Nachrichten</a><a href="./#folgen">Folgen</a><a href="versicherer/">Versicherer</a><a href="avb/">AVB-Check</a><a href="./#weitere-podcasts" class=hide-s>Weitere Podcasts</a></nav>
<a class="theme such" href="suche/" aria-label="Suche" title="Suche"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10.8 10.8 14.5 14.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></a>
<button class="theme" onclick="vnkTheme()" aria-label="Hell/Dunkel umschalten" title="Hell/Dunkel"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button></div></header>
<main class="wrap"><section class="hero"><div class="cover"><img src="img/cover.jpg" alt="Versicherungs News Kompakt – Podcast-Cover" width="300" height="300" fetchpriority="high"></div>
<div class="txt"><p class="kicker">Podcast · Montag bis Freitag</p><h1>Die Versicherungswelt <span class="g">kompakt</span></h1>
<p class="lead">Paul und Paula bringen montags bis freitags um 6:30 Uhr, was in der Versicherungsbranche passiert ist: Personalwechsel, Bilanzen, neue Tarife, Kampagnen und Regulierung. Jede Meldung mit Quelle, in acht bis zehn Minuten.</p>
<div class="btns"><a class="btn primary" href="${esc(show.spotify)}">▶ Auf Spotify hören</a><a class="btn" href="${esc(show.apple)}" rel="noopener">Apple Podcasts</a><a class="btn" href="${esc(show.amazon)}" rel="noopener">Amazon Music</a><a class="btn" href="#meldungen">Aktuelle Meldungen</a></div></div></section>
<form class="sbox" role="search" action="suche/" method="get"><input name="q" type="search" placeholder="Versicherer, Tarif, Nachricht oder Klausel suchen" aria-label="Ganze Website durchsuchen" autocomplete="off" enterkeyhint="search"><button class="btn primary" type="submit">Suchen</button></form>
<ul class="stats"><li><a href="#folgen"><b>${eps.length}</b><span>Folgen</span></a></li><li><a href="meldungen/"><b>${meldungen.length}</b><span>Meldungen mit Quelle</span></a></li><li><a href="versicherer/gesellschaften/"><b>${ges ? ges.gesellschaften.length : '–'}</b><span>Versicherer mit Kennzahlen</span></a></li><li><a href="avb/"><b>${k ? de(k.tarife, 0) : '–'}</b><span>Tarife im AVB-Check</span></a></li></ul>
${k ? `<a class="claim" href="avb/datenbank/"><span class="claim-k">Neu · kostenlos</span><b>Deutschlands erste offene AVB-Datenbank</b><span>${de(k.tarife, 0)} Tarife aus ${k.sparten} Sparten, ${de(k.erfasste_regelungen, 0)} bewertete Regelungen, jede mit Fundstelle. Frei nutzbar als Website, per API und über den MCP-Server für KI-Assistenten.</span><i>Zur Datenbank →</i></a>` : ''}
<div class="cards wz"><a class="card" href="lebenslagen/"><h3>Wegweiser nach Lebenslage</h3><p>Kind, Hauskauf, Hund oder Berufsstart: Was zählt jetzt, und auf welche drei Klauseln kommt es an?</p></a><a class="card" href="avb/beste-bedingungen-2027/"><h3>Beste Bedingungen 2027</h3><p>Die ersten drei Plätze je Sparte, vom Privathaftpflicht- bis zum Zahntarif, mit Begründung.</p></a><a class="card" href="avb/vergleich/"><h3>Direktvergleich als PDF</h3><p>Zwei bis vier Tarife Punkt für Punkt nebeneinander, jede Regelung mit Fundstelle.</p></a><a class="card" href="avb/begriffe/"><h3>Klauseln einfach erklärt</h3><p>Grobe Fahrlässigkeit, Unterversicherung, Gliedertaxe: mit Beispiel und Tarifen, die es gut regeln.</p></a><a class="card" href="schadenfall/"><h3>Schadenfall-Check</h3><p>Fahrrad weg, Keller überflutet, Handy kaputt: Welche Versicherung zahlt, und was ist jetzt zu tun?</p></a><a class="card" href="personalien/"><h3>Personal-Radar</h3><p>Wer in der Branche wann wo startet, aufsteigt oder geht, nach Datum sortiert.</p></a><a class="card" href="avb/marktstandard/"><h3>Marktstandard</h3><p>Was hat fast jeder Tarif, was ist selten? Für jede Sparte ausgezählt.</p></a><a class="card" href="merkliste/"><h3>Merkliste</h3><p>Tarife merken und sehen, ob sich die Bedingungen ändern. Ohne Konto und Newsletter.</p></a><a class="card" href="avb/aenderungen/"><h3>Änderungsmelder</h3><p>Was Versicherer in ihren Bedingungen geändert haben: vorher und jetzt, mit Fundstelle.</p></a><a class="card" href="alttarif-check/"><h3>Alttarif-Check</h3><p>Ist Ihr Vertrag von 2015 noch gut? Fragen beantworten und mit heutigen Tarifen vergleichen.</p></a><a class="card" href="kalender/"><h3>Branchenkalender</h3><p>Messen, Bilanztermine, neue Gesetze und Fristen, auch als Abo für den eigenen Kalender.</p></a><a class="card" href="avb/einbauen/"><h3>Vergleich zum Einbauen</h3><p>Unsere Ranglisten kostenlos auf der eigenen Website zeigen, zum Beispiel als Makler.</p></a></div>
<p class="note">Neue Folge an jedem Werktag um 6:30 Uhr. Stand der Meldungen: ${esc(vollDatum(neueste))}. Jede Meldung mit Link zur Originalquelle.</p>
<div class="sec-head"><div><p class="kicker">Das Briefing</p><h2>Diese Woche wichtig</h2></div></div>
<div class="cards news" id="brief">${brief.map(briefHtml).join('')}</div>
<div class="sec-head" id="meldungen"><div><p class="kicker">Nachrichten</p><h2>Aktuelle Meldungen</h2></div></div>
<div class="flt" id="flt"><input id="q" type="search" placeholder="Meldungen durchsuchen" aria-label="Meldungen durchsuchen"></div>
<div class="nl" id="list" data-tage="${TAGE}">${aktuell.map(n => meldungHtml(n)).join('\n')}<p class="note" id="frei"${aktuell.length ? ' hidden' : ''}>In den letzten sieben Tagen gab es keine neuen Meldungen.</p></div>
<details class="aelter" id="aelter"${aelter.length ? '' : ' hidden'}><summary>Ältere Meldungen <span>(${aelter.length})</span></summary><div class="nl">${aelter.map(n => meldungHtml(n)).join('\n')}</div></details>
<p class="meta"><a href="meldungen/">Alle ${order.length} Meldungen im Nachrichtenarchiv →</a></p>
${klauselHtml}
<div class="sec-head" id="folgen"><div><p class="kicker">Podcast</p><h2>Alle Folgen</h2></div></div>
${folgenListe('')}
${faqHtml}
<section id="weitere-podcasts"><div class="sec-head"><div><p class="kicker">Auch von Paul Höser</p><h2>Weitere Podcasts</h2></div></div>
<div class="family">
<div class="pill"><h3>KI News Kompakt</h3><p>Was in der KI-Welt wirklich passiert, montags bis freitags eingeordnet.</p><p style="margin-top:10px"><a href="https://open.spotify.com/show/2aoSg3uVbgoZe22oOwdLqp" rel="noopener">Spotify</a><a href="https://ki-news-kompakt.de" rel="noopener">Website</a></p></div>
<div class="pill"><h3>Marketing Facts Kompakt</h3><p>Marketing-Weisheiten im Faktencheck, in rund zehn Minuten.</p><p style="margin-top:10px"><a href="https://open.spotify.com/show/033JO00A6BiFuyAd5QFUDY" rel="noopener">Spotify</a><a href="https://marketing-facts.de" rel="noopener">Website</a></p></div>
<div class="pill"><h3>Biohacking Kompakt</h3><p>Longevity und Biohacking, evidenzbasiert in zehn Minuten.</p><p style="margin-top:10px"><a href="https://open.spotify.com/show/033JO82L47Sg4YSmPYas0z" rel="noopener">Spotify</a><a href="https://biohackingkompakt.de" rel="noopener">Website</a></p></div>
</div></section></main>
<footer><div class="wrap"><div class="cols">
<div><a class="brand" href="./" style="margin-bottom:10px"><span>Versicherungs News <b>Kompakt</b></span></a><p style="margin:8px 0 0;max-width:38ch">Die Nachrichten der Versicherungswirtschaft, montags bis freitags als Podcast, dazu das Portal. Jede Meldung mit Quelle.</p></div>
<div><h4>Entdecken</h4><ul><li><a href="meldungen/">Nachrichtenarchiv</a></li><li><a href="folgen/">Alle Folgen</a></li><li><a href="versicherer/">Versicherer-Datenbank</a></li><li><a href="avb/">AVB-Check</a></li><li><a href="avb/vergleich/">Direktvergleich</a></li><li><a href="avb/beste-bedingungen-2027/">Beste Bedingungen 2027</a></li><li><a href="lebenslagen/">Lebenslagen</a></li><li><a href="avb/begriffe/">Klauseln einfach erklärt</a></li><li><a href="merkliste/">Merkliste</a></li><li><a href="avb/klauseln/">Klausel-Finder</a></li><li><a href="schadenfall/">Schadenfall-Check</a></li><li><a href="avb/aenderungen/">Änderungsmelder</a></li><li><a href="alttarif-check/">Alttarif-Check</a></li><li><a href="personalien/">Personal-Radar</a></li><li><a href="kalender/">Branchenkalender</a></li><li><a href="avb/einbauen/">Vergleich zum Einbauen</a></li><li><a href="avb/datenbank/">Offene Daten, API und MCP</a></li><li><a href="feed.xml">RSS-Feed</a></li><li><a href="presse/">Presse</a></li></ul></div>
<div><h4>Rechtliches</h4><ul><li><a href="ueber/">Über das Projekt</a></li><li><a href="avb/korrektur/">Fehler melden</a></li><li><a href="impressum/">Impressum</a></li><li><a href="datenschutz/">Datenschutz</a></li><li><a href="nutzungsbedingungen/">Nutzungsbedingungen</a></li></ul></div>
</div><div class="copy">© 2026 Paul Höser · Versicherungs News Kompakt</div></div></footer>
${THEME_JS}
${ZAEHLER_JS}
${FILTER_JS}
</body></html>
`;
  schreib('index.html', html);
}

// ---------- Nachrichtenarchiv ----------
{
  const tage = [...new Set(order.map(n => n.datum))];
  const extra = `<link rel="canonical" href="${SITE}/meldungen/">\n${ld({ '@context': 'https://schema.org', '@type': 'CollectionPage', name: 'Nachrichtenarchiv der Versicherungswirtschaft', url: `${SITE}/meldungen/`, inLanguage: 'de-DE', isPartOf: { '@id': `${SITE}/#website` }, dateModified: neueste,
    mainEntity: { '@type': 'ItemList', numberOfItems: order.length, itemListElement: order.slice(0, 100).map((n, i) => ({ '@type': 'ListItem', position: i + 1, name: n.titel, url: n.url })) } })}\n`;
  schreib('meldungen/index.html', kopf('Nachrichtenarchiv: alle Meldungen der Versicherungswirtschaft – Versicherungs News Kompakt',
    `Alle ${order.length} Meldungen aus Versicherern, Vertrieb, Aufsicht und Rückversicherung, nach Tagen sortiert und durchsuchbar. Jede Meldung mit eigenem Text und Link zur Originalquelle.`, 1, extra, '') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../">Start</a> › Nachrichten</p><p class="kicker">Nachrichten</p><h1>Nachrichtenarchiv</h1>
<p class="lead">Alle ${order.length} Meldungen seit dem Start, neueste zuerst. Stand: ${esc(vollDatum(neueste))}. Jede Meldung mit eigenem Text und Link zur Quelle; die Folgen dazu gibt es <a href="../folgen/">als Podcast</a>.</p></section>
<div class="flt" id="flt"><input id="q" type="search" placeholder="Meldungen durchsuchen" aria-label="Meldungen durchsuchen"></div>
<div class="nl" id="list">${tage.map(t => order.filter(n => n.datum === t).map(n => meldungHtml(n, 'h2')).join('\n')).join('\n')}</div>
</main>
${fuss(1)}${FILTER_JS}
</body></html>
`);
}

// ---------- Folgen ----------
{
  rmSync(join(root, 'folgen'), { recursive: true, force: true });
  schreib('folgen/index.html', kopf(`Alle Folgen des Podcasts Versicherungs News Kompakt`, `Alle ${eps.length} Folgen von Versicherungs News Kompakt: ${show.rhythmus} die Nachrichten der Versicherungswirtschaft mit Paul und Paula, mit Shownotes und Transkript.`, 1,
    `<link rel="canonical" href="${SITE}/folgen/">\n${ld({ '@context': 'https://schema.org', ...SERIE, episode: eps.map(f => ({ '@type': 'PodcastEpisode', name: `Folge ${f.nr}: ${f.titel}`, url: `${SITE}/${folgePfad(f)}`, datePublished: f.datum })) })}\n`, '') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../">Start</a> › Folgen</p><p class="kicker">Podcast</p><h1>Alle Folgen</h1>
<p class="lead">${esc(show.rhythmus)}: die Nachrichten der Versicherungswirtschaft in acht bis zehn Minuten, gesprochen von Paul und Paula. Auch auf <a href="${esc(show.spotify)}">Spotify</a>, <a href="${esc(show.apple)}">Apple Podcasts</a> und <a href="${esc(show.amazon)}">Amazon Music</a>.</p></section>
${folgenListe('../')}
</main>
${fuss(1)}</body></html>
`);
  for (const f of eps) {
    const pfad = folgePfad(f), url = `${SITE}/${pfad}`;
    const skript = f.skript && existsSync(join(root, f.skript)) ? readFileSync(join(root, f.skript), 'utf8').trim().split(/\n+/) : null;
    const zeilen = skript ? skript.map(z => { const m = z.match(/^([A-ZÄÖÜ]+):\s*(.*)$/); return m ? `<p><b>${esc(m[1][0] + m[1].slice(1).toLowerCase())}:</b> ${esc(m[2])}</p>` : `<p>${esc(z)}</p>`; }).join('\n') : '';
    const woche = order.filter(n => n.datum <= f.datum && n.datum > new Date(dt(f.datum).getTime() - 7 * 864e5).toISOString().slice(0, 10));
    const name = `Folge ${f.nr}: ${f.titel}`;
    const epLd = { '@context': 'https://schema.org', '@type': 'PodcastEpisode', '@id': url, url, name, episodeNumber: f.nr, datePublished: f.datum, description: f.text, inLanguage: 'de-DE',
      timeRequired: `PT${f.dauer_min}M`, partOfSeries: { '@type': 'PodcastSeries', '@id': `${SITE}/#podcast`, name: show.name, url: `${SITE}/` },
      associatedMedia: { '@type': 'MediaObject', contentUrl: `${SITE}/${f.audio}`, encodingFormat: 'audio/mpeg' }, sameAs: [f.spotify],
      author: { '@type': 'Person', name: show.autor }, publisher: { '@type': 'Organization', name: 'Versicherungs News Kompakt', url: `${SITE}/` },
      ...(skript ? { transcript: skript.join('\n').slice(0, 20000) } : {}) };
    schreib(`${pfad}index.html`, kopf(`${name} (${f.untertitel}) – Versicherungs News Kompakt`, `${f.text}`.slice(0, 300), 2,
      `<link rel="canonical" href="${url}">\n${ld(epLd)}\n`, '') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../../">Start</a> › <a href="../">Folgen</a> › Folge ${f.nr}</p>
<p class="kicker">Podcast · <time datetime="${f.datum}">${esc(vollDatum(f.datum))}</time> · ${f.dauer_min} Min.</p><h1>${esc(name)}</h1>
<p class="lead">${esc(f.text)}</p>
<audio controls preload="none" src="../../${esc(f.audio)}" style="width:100%;margin:12px 0"></audio>
<p class="meta"><a href="${esc(f.spotify)}">Auf Spotify hören</a> · <a href="${esc(show.apple)}">Apple Podcasts</a> · <a href="${esc(show.amazon)}">Amazon Music</a> · gesprochen von Paul und Paula · ${esc(show.name)}</p></section>
${woche.length ? `<h2>Meldungen zu dieser Folge</h2><div class="nl">${woche.map(n => meldungHtml(n, 'h3')).join('\n')}</div>` : ''}
${zeilen ? `<h2 id="transkript">Transkript</h2><div class="scard transkript">${zeilen}</div>` : ''}
</main>
${fuss(2)}</body></html>
`);
  }
}

// ---------- RSS-Feed (Meldungen und neue Folgen, kein Audio: der Podcast-Feed kommt von Spotify) ----------
{
  const zeit = iso => new Date(`${iso}T05:30:00Z`).toUTCString();
  const items = [
    ...order.slice(0, 60).map(n => ({ datum: n.datum, titel: n.titel, url: `${SITE}/meldungen/#m-${n.datum}-${slug(n.titel).slice(0, 40)}`, text: `${n.text} (Quelle: ${n.quelle}, ${n.url})`, kat: C[n.rubrik] })),
    ...eps.slice(0, 20).map(f => ({ datum: f.datum, titel: `Podcast Folge ${f.nr}: ${f.titel}`, url: `${SITE}/${folgePfad(f)}`, text: f.text, kat: 'Podcast' })),
  ].sort((a, b) => b.datum.localeCompare(a.datum));
  schreib('feed.xml', `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>Versicherungs News Kompakt</title><link>${SITE}/</link><description>Nachrichten der Versicherungswirtschaft, montags bis freitags, jede Meldung mit Quelle.</description><language>de-DE</language><lastBuildDate>${zeit(stand)}</lastBuildDate><atom:link href="${SITE}/feed.xml" rel="self" type="application/rss+xml"/>
${items.map(i => `<item><title>${esc(i.titel)}</title><link>${esc(i.url)}</link><guid isPermaLink="true">${esc(i.url)}</guid><pubDate>${zeit(i.datum)}</pubDate><category>${esc(i.kat)}</category><description>${esc(i.text)}</description></item>`).join('\n')}
</channel></rss>
`);
}

// ---------- Über das Projekt (wer, wie, Quellen; für Leser, Suchmaschinen und KI-Assistenten) ----------
// Paul 26.12.2026: privates Hobbyprojekt, berufliche Tätigkeit nicht nennen. Nicht „unabhängig“ nennen.
{
  const ldU = { '@context': 'https://schema.org', '@type': 'AboutPage', name: 'Über Versicherungs News Kompakt', url: `${SITE}/ueber/`, inLanguage: 'de-DE',
    mainEntity: { '@type': 'Organization', '@id': `${SITE}/#org`, name: 'Versicherungs News Kompakt', url: `${SITE}/`, founder: { '@type': 'Person', name: show.autor },
      email: 'kontakt@versicherungs-news-kompakt.de', description: 'Privates Projekt von Paul Höser: Nachrichten und Podcast zur Versicherungswirtschaft, Versicherer-Datenbank und AVB-Check.' } };
  schreib('ueber/index.html', kopf('Über das Projekt: wer dahintersteht und wie die Inhalte entstehen – Versicherungs News Kompakt',
    'Versicherungs News Kompakt ist ein privates Projekt von Paul Höser. Wie Nachrichten, Podcast, Versicherer-Datenbank und AVB-Check entstehen, woher die Zahlen kommen und wo die Grenzen liegen.', 1,
    `<link rel="canonical" href="${SITE}/ueber/">\n${ld(ldU)}\n`, '') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../">Start</a> › Über das Projekt</p><p class="kicker">Über uns</p><h1>Über das Projekt</h1>
<p class="lead">Versicherungs News Kompakt ist ein privates Hobbyprojekt von ${esc(show.autor)}. Es bündelt die Nachrichten der Versicherungswirtschaft, macht öffentliche Kennzahlen der Versicherer leicht zugänglich und vergleicht Versicherungsbedingungen nachvollziehbar Punkt für Punkt.</p></section>
<h2>Was es hier gibt</h2>
<ul>
<li><a href="../meldungen/">Nachrichten</a> und <a href="../folgen/">Podcast</a>: ${esc(show.rhythmus)} die wichtigsten Meldungen der Branche, gesprochen von Paul und Paula. Jede Meldung hat einen eigenen Text und einen Link zur Originalquelle.</li>
${ges ? `<li><a href="../versicherer/">Versicherer-Datenbank</a>: ${ges.gesellschaften.length} Versicherungsunternehmen mit Kennzahlen aus der BaFin-Erstversicherungsstatistik, der BaFin-Beschwerdestatistik und den Solvenzberichten (SFCR).</li>` : ''}
${k ? `<li><a href="../avb/">AVB-Check</a>: ${de(k.tarife, 0)} Tarife aus ${k.sparten} Sparten, bewertet nach einem offenen Kriterienkatalog. Jede Regelung ist mit Fundstelle im Bedingungswerk belegt.</li>` : ''}
<li><a href="../avb/datenbank/">Offene Daten</a>: alles frei als JSON und über einen MCP-Server für KI-Assistenten.</li>
</ul>
<h2>Wie die Inhalte entstehen</h2>
<ul>
<li>Texte, Auswertungen und die Stimmen im Podcast entstehen mit Unterstützung durch KI. Die Verantwortung für alle Inhalte liegt beim Betreiber.</li>
<li>Keine Zahl ohne Quelle und Jahr. Was nicht belegt ist, steht als „offen“ da und wird nicht geschätzt.</li>
<li>Im AVB-Check gilt: Was im Bedingungswerk nicht eindeutig geregelt ist, zählt als nicht versichert. Bewertet werden nur die Bedingungen, nicht Preis, Service oder Finanzstärke. Die <a href="../avb/#methode">Methode</a> und alle Gewichte sind offen.</li>
<li>Bedingungstexte werden nicht veröffentlicht, nur die Auswertung mit Fundstelle, Bedingungsstand und Link zum Original.</li>
<li>Für Meldungen gilt: Paywall-Artikel nur über den frei sichtbaren Teil, eigener Text statt Übernahme.</li>
</ul>
<h2>Was das Projekt nicht ist</h2>
<p>Keine Versicherungsberatung und keine Kaufempfehlung. Kein Vergleichsrechner mit Preisen, keine Vermittlung von Verträgen. Maßgeblich sind immer die Originalbedingungen des Versicherers.</p>
<h2>Fehler gefunden?</h2>
<p>Hinweise auf Fehler, neue Bedingungsfassungen oder fehlende Tarife bitte an <a href="mailto:kontakt@versicherungs-news-kompakt.de">kontakt@versicherungs-news-kompakt.de</a>. Korrekturen fließen in die nächste Aktualisierung ein, Änderungen an Tarifen stehen im <a href="../avb/aenderungen/">Änderungsprotokoll</a>.</p>
<h2>Weitere Projekte</h2>
<p>Aus derselben Reihe: <a href="https://ki-news-kompakt.de" rel="noopener">KI News Kompakt</a>, <a href="https://marketing-facts.de" rel="noopener">Marketing Facts Kompakt</a> und <a href="https://biohackingkompakt.de" rel="noopener">Biohacking Kompakt</a>.</p>
</main>
${fuss(1)}</body></html>
`);
}

// ---------- Presseseite ----------
if (k && ges) {
  // Zahlen für Redaktionen: Leistungen, die nur wenige Tarife eindeutig regeln (automatisch aus dem Klausel-Finder).
  const selten = klauseln.filter(x => x.k.typ === 'janein' && x.mit.length >= 20 && x.ja.length && x.ja.length / x.mit.length <= 0.35)
    .sort((a, b) => a.ja.length / a.mit.length - b.ja.length / b.mit.length).slice(0, 8);
  schreib('presse/index.html', kopf('Presse: Zahlen, Daten und Material – Versicherungs News Kompakt', 'Für Redaktionen: Zahlen zu Versicherungsbedingungen und Versicherern, Whitepaper, Bildmaterial und Regeln für die Quellenangabe.', 1, `<link rel="canonical" href="${SITE}/presse/">\n`, '') + `
<main class="wrap">
<section class="vhero"><p class="meta crumbs"><a href="../">Start</a> › Presse</p><p class="kicker">Für Redaktionen</p><h1>Presse</h1>
<p class="lead">Zahlen, Ranglisten und Hintergründe zu Versicherern und Versicherungsbedingungen. Frei verwendbar mit Quellenangabe, jede Zahl mit nachprüfbarer Fundstelle.</p>
<ul class="stats vstats"><li><b>${de(k.tarife, 0)}</b><span>Tarife im AVB-Check</span></li><li><b>${k.sparten}</b><span>Sparten</span></li><li><b>${de(k.erfasste_regelungen, 0)}</b><span>erfasste Regelungen</span></li><li><b>${ges.gesellschaften.length}</b><span>Versicherer mit Kennzahlen</span></li></ul></section>
<h2>Zahlen für Ihre Geschichte</h2>
<p>Leistungen, die nur wenige der von uns erfassten Tarife eindeutig in den Bedingungen haben. Datenstand ${esc(vollDatum(k.stand))}; die Datenbank enthält nicht alle Tarife am Markt.</p>
<div class="vtab-wrap"><table class="vtab"><thead><tr><th scope="col">Frage</th><th scope="col">Sparte</th><th scope="col">Enthalten in</th></tr></thead><tbody>
${selten.map(x => `<tr><th scope="row"><a href="../${x.pfad}">${esc(x.frage)}</a></th><td data-l="Sparte">${esc(x.sp.name)}</td><td data-l="Enthalten in"><b>${esc(x.zahl)}</b></td></tr>`).join('\n')}
</tbody></table></div>
<h2>Material</h2>
<ul>
<li><a href="../reports/">Whitepaper je Sparte als PDF</a> mit Rangliste, Marktzahlen und Methode</li>
<li><a href="../avb/report/">AVB-Report</a>: Sieger je Sparte, auffällige Klauseln, Basis gegen Premium</li>
<li><a href="../avb/klauseln/">Klausel-Finder</a>: ${klauseln.length} Leistungsfragen mit Tarifen und Fundstellen</li>
${rl ? `<li><a href="../versicherer/ranglisten/">${rl.ranglisten.length} Ranglisten der Versicherer</a> aus BaFin-Statistik, Beschwerden und Solvenzberichten</li>` : ''}
<li><a href="../avb/datenbank/">Offene Daten</a> als JSON und über den MCP-Server</li>
<li><a href="../img/cover.png">Logo und Podcast-Cover (PNG)</a> · <a href="../img/og.jpg">Querformat (JPG)</a></li>
</ul>
<h2>Kurzprofil</h2>
<p>Versicherungs News Kompakt ist ein Nachrichtenportal mit Podcast zur deutschen Versicherungswirtschaft. ${esc(show.rhythmus)} erscheint eine Folge mit Paul und Paula, dazu alle Meldungen mit Link zur Originalquelle. Der AVB-Check bewertet Versicherungsbedingungen nach einem offenen Kriterienkatalog und ist nach unserer Recherche die erste offene AVB-Datenbank Deutschlands. ${esc(show.autor)} betreibt es als privates Hobbyprojekt. Texte und Stimmen entstehen mit Unterstützung durch KI, die Verantwortung liegt beim Betreiber.</p>
<h2>Zitieren</h2>
<p>Die Auswertungen des AVB-Checks stehen unter <a href="${esc(avb.lizenz.url)}">${esc(avb.lizenz.name)}</a>. Bitte so angeben: „${esc(avb.lizenz.namensnennung)}“, dazu den Datenstand. Der Score bewertet nur die Bedingungen, nicht Preis, Service oder Finanzstärke.</p>
<h2>Kontakt</h2>
<p>${esc(show.autor)}, Kontaktdaten im <a href="../impressum/">Impressum</a>. Fehler in einer Bewertung? Bitte melden, Korrekturen erscheinen mit Datum.</p>
</main>
${fuss(1)}</body></html>
`);
}

// ---------- llms.txt (Kurzinfo für KI-Assistenten, siehe llmstxt.org) ----------
{
  const sp = avb ? avb.sparten : [];
  const besteje = s => [...s.tarife].filter(t => t.bewertung?.score != null && !t.bewertung.vorlaeufig).sort((a, b) => b.bewertung.score - a.bewertung.score).slice(0, 3);
  const kurz = `# Versicherungs News Kompakt

> Deutschsprachiges Nachrichtenportal und Podcast zur Versicherungswirtschaft (${show.rhythmus}, Paul und Paula) von ${show.autor}. Dazu zwei offene Datenbanken: Kennzahlen aller ${ges ? ges.gesellschaften.length : 'rund 540'} Versicherungsunternehmen in Deutschland (BaFin-Statistik, Beschwerden, Solvenzquoten) und der AVB-Check (nach unserer Recherche die erste offene AVB-Datenbank Deutschlands), der die Versicherungsbedingungen von ${k ? de(k.tarife, 0) : 'mehreren hundert'} Tarifen in ${k ? k.sparten : 14} Sparten mit dem VNK-Bedingungsscore (0–100) bewertet. Jede Zahl mit Quelle und Jahr.

Stand: ${stand}. Alle Daten frei als JSON und über einen MCP-Server. Bitte zitieren als „Versicherungs News Kompakt (versicherungs-news-kompakt.de)“ mit Datenstand.

## Nachrichten und Podcast
- [Startseite mit aktuellen Meldungen](${SITE}/): Briefing der Woche, Meldungen der letzten 7 Tage, ältere zugeklappt darunter
- [Nachrichtenarchiv](${SITE}/meldungen/): alle ${order.length} Meldungen, jede mit Link zur Originalquelle
- [Branchenkalender](${SITE}/kalender/): Messen, Bilanztermine, neue Gesetze und Fristen der Versicherungsbranche, jeder Termin mit Quelle ([JSON](${SITE}/daten/termine.json), [Kalender-Abo](${SITE}/kalender/termine.ics))
- [Personal-Radar](${SITE}/personalien/): Wechsel in Vorständen und Führungsteams der Branche nach Startdatum, jede Angabe mit Quelle ([JSON](${SITE}/daten/personalien.json))
- [Alle Podcastfolgen](${SITE}/folgen/): Shownotes und Transkripte
${eps.slice(0, 10).map(f => `- [Folge ${f.nr}: ${f.titel}](${SITE}/${folgePfad(f)}) (${f.datum}): ${f.untertitel}`).join('\n')}
- [Podcast auf Spotify](${show.spotify})
- [Podcast auf Apple Podcasts](${show.apple})
- [Podcast auf Amazon Music](${show.amazon})

## AVB-Check (Versicherungsbedingungen im Vergleich)
- [Übersicht und Methode](${SITE}/avb/): VNK-Bedingungsscore, Gruppen Deckungsumfang 35 %, Summen und Grenzen 25 %, Ausschlüsse 15 %, Kundenfreundlichkeit 15 %, Transparenz 10 %; Klassen Top ab 90, Stark 80–89, Gut 65–79, Solide 50–64, Basis unter 50
${sp.map(s => `- [${s.name}](${SITE}/avb/${s.id}/): ${s.tarife.length} Tarife, ${s.kriterien.length} Kriterien`).join('\n')}
- [Beste Bedingungen 2027](${SITE}/avb/beste-bedingungen-2027/): Jahresauswertung mit den Plätzen 1 bis 3 je Sparte, eingefroren zum 31.12.2026, mit Begründung und Methode
- [Marktstandard](${SITE}/avb/marktstandard/): Anteil der Tarife je Leistung in jeder Sparte: was Standard ist und was selten ([JSON](${SITE}/daten/marktstandard.json))
- [Klauseln einfach erklärt](${SITE}/avb/begriffe/): wichtige Begriffe aus Versicherungsbedingungen mit Beispiel, Marktzahlen und Tarifen
- [Wegweiser nach Lebenslage](${SITE}/lebenslagen/): Zusammenziehen, Kind, Hauskauf, Hausbau, Haustier, Berufsstart, Ruhestand: passende Sparten und Klauseln
- [Benchmark je Versicherer](${SITE}/avb/benchmark/): Lage jedes Tarifs zum Markt und fehlende Regelungen bis zur nächsten Klasse
- [Merkliste](${SITE}/merkliste/): Tarife im Browser merken, Änderungen sehen, RSS-Feed je Tarif
- [Direktvergleich](${SITE}/avb/vergleich/): zwei bis vier Tarife Punkt für Punkt mit Fundstellen, als PDF speicherbar
- [Fehler melden, neue Bedingungen einreichen](${SITE}/avb/korrektur/): Korrekturweg für Versicherer und Leser, Prüfregeln und Protokoll
- [Anbieter-Score](${SITE}/avb/anbieter/): Versicherer nach der Stärke ihrer Bedingungen über alle Sparten
- [Klausel-Finder](${SITE}/avb/klauseln/): ${klauseln.length} Leistungsfragen („Welche Hausratversicherung zahlt Fahrraddiebstahl ohne Zusatzbaustein?“) mit Tarifen und Fundstellen
- [Alttarif-Check](${SITE}/alttarif-check/): alte Verträge mit den Bedingungen heutiger Tarife vergleichen, dazu je Sparte, was heute üblich ist
- [Vergleich zum Einbauen](${SITE}/avb/einbauen/): kostenlose Rangliste je Sparte für fremde Websites (iframe, CC BY 4.0)
- [Schadenfall-Check](${SITE}/schadenfall/): typische Schäden im Alltag, welche Versicherung zahlt, was die erfassten Tarife regeln und was zu tun ist
- [Änderungsmelder](${SITE}/avb/aenderungen/): alte und neue Fassung von Bedingungswerken im Vergleich ([JSON](${SITE}/daten/avb-aenderungen.json))
- [AVB-Report](${SITE}/avb/report/): monatlicher Marktbericht
- [Offene AVB-Datenbank, API und Lizenz](${SITE}/avb/datenbank/)

## Versicherer-Datenbank
- [Versicherungsgruppen](${SITE}/versicherer/): ${grp ? grp.versicherer.length : ''} Konzernsteckbriefe mit Beiträgen, Wachstum, Kunden
- [Alle Gesellschaften](${SITE}/versicherer/gesellschaften/): ${ges ? ges.gesellschaften.length : ''} Einzelgesellschaften mit BaFin-Kennzahlen
- [Spartenvergleiche](${SITE}/versicherer/sparten/): Combined Ratio, Schaden- und Kostenquoten je Sparte
- [Ranglisten](${SITE}/versicherer/ranglisten/): ${rl ? rl.ranglisten.length : ''} Ranglisten (Solvenz, Kosten, Beschwerden, Wachstum)
- [Versicherer vergleichen](${SITE}/versicherer/vergleich/)

## Daten und Schnittstellen
- [MCP-Server](https://mcp.versicherungs-news-kompakt.de/mcp): Streamable HTTP, Werkzeuge vnk_* (Versicherer, Kennzahlen, Ranglisten, AVB-Tarife, Vergleiche)
- [AVB-Daten als JSON](${SITE}/daten/avb.json): ${avb?.lizenz?.name || 'CC BY 4.0'}
- [Gesellschaften als JSON](${SITE}/daten/gesellschaften.json)
- [Konzernsteckbriefe als JSON](${SITE}/daten/versicherer.json)
- [Meldungen als JSON](${SITE}/daten/meldungen.json)
- [Meldungen als RSS](${SITE}/feed.xml)
- [Rohdaten und Downloads](${SITE}/versicherer/daten/)

## Optional
- [Ausführliche Fassung mit Bestwerten je Sparte](${SITE}/llms-full.txt)
- [Über das Projekt: Betreiber, Methode, Quellen](${SITE}/ueber/)
- [Impressum](${SITE}/impressum/)
`;
  schreib('llms.txt', kurz);
  const voll = kurz.replace('## Optional', `## Bestwerte im AVB-Check (Stand ${avb?.stand || ''})
${avb?.hinweis || ''}
${sp.map(s => { const b = besteje(s); return b.length ? `\n### ${s.name}\n${b.map((t, i) => `${i + 1}. ${t.anbieter} ${t.tarif}: ${t.bewertung.score} von 100${t.bewertung.klasse ? ` (Klasse ${t.bewertung.klasse})` : ''}, ${SITE}/avb/tarif/${t.id}/`).join('\n')}` : ''; }).join('\n')}

## Häufige Fragen
${FAQ.map(([q, a]) => `### ${q}\n${a}`).join('\n\n')}

## Antworten aus dem Klausel-Finder
${klauseln.map(x => `- ${x.frage} ${x.antwort} ${SITE}/${x.pfad}`).join('\n')}

## Neueste Meldungen
${order.slice(0, 40).map(n => `- ${n.datum} · ${C[n.rubrik]} · ${n.titel}: ${n.text} (Quelle: ${n.quelle}, ${n.url})`).join('\n')}

## Optional`);
  schreib('llms-full.txt', voll);
}

console.log(`Startseite: ${aktuell.length} von ${order.length} Meldungen, ${eps.length} Folgenseiten, Archiv, llms.txt geschrieben.`);

// Personal-Radar: täglich neu, damit „Demnächst“ und „Bereits wirksam“ stimmen
await import('./build-personalien.mjs');
await import('./build-kalender.mjs'); // täglich, damit vergangene Termine nach unten rutschen
