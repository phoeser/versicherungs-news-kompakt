// Gemeinsame Bausteine der Datenbank-Seiten (Kopf, Fuß, Formatierung).
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const de = (n, d = 1) => n.toLocaleString('de-DE', { minimumFractionDigits: 0, maximumFractionDigits: d });
const geld = m => m == null ? null : m >= 1000 ? `${(m / 1000).toLocaleString("de-DE", { minimumFractionDigits: 1, maximumFractionDigits: 2 })} Mrd. €` : `${de(m, 1)} Mio. €`;
const anzahl = n => n == null ? null : n >= 1e6 ? `${de(n / 1e6, 2)} Mio.` : de(n, 0);
const pct = p => p == null ? null : `${p > 0 ? '+' : ''}${de(p, 1)} %`;
const datum = iso => /^\d{4}-\d{2}-\d{2}$/.test(iso) ? new Date(iso + 'T12:00:00Z').toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' })
  : /^\d{4}-\d{2}$/.test(iso) ? new Date(iso + '-15T12:00:00Z').toLocaleDateString('de-DE', { month: 'long', year: 'numeric' }) : esc(iso);
const SITE = 'https://versicherungs-news-kompakt.de';
const ICON = 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Crect width=%2232%22 height=%2232%22 rx=%227%22 fill=%22%230c0a16%22/%3E%3Cpath d=%22M8 9.5a2.5 2.5 0 0 1 2.5-2.5h11a2.5 2.5 0 0 1 2.5 2.5v9a2.5 2.5 0 0 1-2.5 2.5H15l-4.6 3.8V21a2.4 2.4 0 0 1-2.4-2.5z%22 fill=%22none%22 stroke=%22%238f6bff%22 stroke-width=%222.3%22 stroke-linejoin=%22round%22/%3E%3Cpath d=%22M12 12.4h8M12 16.2h5%22 stroke=%22%23c38bff%22 stroke-width=%222.1%22 stroke-linecap=%22round%22/%3E%3Ccircle cx=%2224.4%22 cy=%2224.2%22 r=%222.7%22 fill=%22%238f6bff%22 stroke=%22%230c0a16%22 stroke-width=%221.4%22/%3E%3C/svg%3E';
// Lesbare Namen der Pfadabschnitte für die Brotkrumen (BreadcrumbList).
const KRUMEN = { versicherer: 'Versicherer', avb: 'AVB-Check', gesellschaft: 'Gesellschaften', gesellschaften: 'Gesellschaften', sparten: 'Spartenvergleiche',
  ranglisten: 'Ranglisten', tarif: 'Tarife', anbieter: 'Anbieter-Score', datenbank: 'AVB-Datenbank', report: 'AVB-Report', reports: 'Reports', berater: 'Vertriebshilfen', check: 'Kunden-Check', vergleich: 'Vergleich', daten: 'Rohdaten',
  folgen: 'Podcastfolgen', meldungen: 'Nachrichten', phv: 'Privathaftpflicht', hausrat: 'Hausrat', wohngebaeude: 'Wohngebäude', unfall: 'Unfall', rechtsschutz: 'Rechtsschutz',
  tierhalter: 'Hundehalter-Haftpflicht', kfz: 'Kfz', sterbegeld: 'Sterbegeld', risikoleben: 'Risikoleben', bu: 'Berufsunfähigkeit', zahn: 'Zahnzusatz',
  stationaer: 'Krankenhauszusatz', ambulant: 'Ambulante Zusatzversicherung', kranken: 'Krankenvollversicherung', reise: 'Auslandsreisekranken', pflege: 'Pflegezusatz', tierop: 'Hunde-OP', ktg: 'Krankentagegeld', fahrrad: 'E-Bike & Fahrrad', gf: 'Grundfähigkeit', reiseruecktritt: 'Reiserücktritt', pferdehalter: 'Pferdehalter', katzenop: 'Katzen-OP', tierkranken: 'Tierkranken', hug: 'Haus- und Grundbesitzer', bauherren: 'Bauherren-Haftpflicht', photovoltaik: 'Photovoltaik', cyber: 'Cyber privat', dd: 'Schwere Krankheiten', rente: 'Private Rente', bhv: 'Betriebshaftpflicht', gewinhalt: 'Betriebs-Inhalt', cybergewerbe: 'Cyber Gewerbe', klauseln: 'Klausel-Finder', siegel: 'Score-Siegel', aenderungen: 'Änderungsmelder', schadenfall: 'Schadenfall-Check', personalien: 'Personal-Radar', kalender: 'Branchenkalender', einbauen: 'Vergleich zum Einbauen', 'alttarif-check': 'Alttarif-Check', lebenslagen: 'Lebenslagen', begriffe: 'Einfach erklärt', marktstandard: 'Marktstandard', merkliste: 'Merkliste', benchmark: 'Benchmark', korrektur: 'Korrektur', 'beste-bedingungen-2027': 'Beste Bedingungen 2027', presse: 'Presse' };
const MARKE = ' – Versicherungs News Kompakt';
// Kurzer Seitenname (ohne Markenzusatz) für Brotkrumen und Suchergebnisse.
const kurzTitel = t => t.replace(/ – (AVB-Check|Rangliste|Versicherer-Datenbank)?( – )?Versicherungs News Kompakt$/, '').replace(/ – (AVB-Check|Rangliste)$/, '');
// Suchmaschinen kürzen ab etwa 60 Zeichen: den Markenzusatz nur anhängen, wenn er noch passt.
const suchTitel = t => t.length > 65 && t.endsWith(MARKE) ? t.slice(0, -MARKE.length) : t;
const krumenLd = (url, titel) => {
  const pfad = url.replace(SITE + '/', '').split('/').filter(Boolean);
  if (!pfad.length) return '';
  const items = [{ name: 'Start', item: SITE + '/' }];
  pfad.forEach((teil, i) => {
    const ziel = `${SITE}/${pfad.slice(0, i + 1).join('/')}/`;
    const letzter = i === pfad.length - 1;
    // Zwischenebenen wie /avb/tarif/ oder /versicherer/gesellschaft/ haben keine eigene Seite.
    if (!letzter && (['tarif', 'gesellschaft'].includes(teil) || pfad[i - 1] === 'klauseln')) return;
    items.push({ name: letzter ? kurzTitel(titel) : (KRUMEN[teil] || teil), item: ziel });
  });
  return `<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@type': 'BreadcrumbList',
    itemListElement: items.map((x, i) => ({ '@type': 'ListItem', position: i + 1, name: x.name, item: x.item })) })}</script>\n`;
};
const kopf = (titel, beschreibung, tiefe, extra = '', aktiv = 'versicherer') => {
  const up = '../'.repeat(tiefe);
  const url = (extra.match(/rel="canonical" href="([^"]+)"/) || [])[1];
  const t = suchTitel(titel);
  return `<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(t)}</title><meta name="description" content="${esc(beschreibung)}"><meta name="theme-color" content="#0c0a16"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta property="og:type" content="website"><meta property="og:site_name" content="Versicherungs News Kompakt"><meta property="og:locale" content="de_DE"><meta property="og:title" content="${esc(t)}"><meta property="og:description" content="${esc(beschreibung)}">${url ? `<meta property="og:url" content="${esc(url)}">` : ''}<meta property="og:image" content="${SITE}/img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Versicherungs News Kompakt">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="${esc(t)}"><meta name="twitter:description" content="${esc(beschreibung)}"><meta name="twitter:image" content="${SITE}/img/og.jpg">
<link rel="alternate" type="application/rss+xml" title="Versicherungs News Kompakt: Nachrichten" href="${SITE}/feed.xml"><link rel="alternate" type="text/plain" title="Kurzinfo für KI-Assistenten" href="${SITE}/llms.txt">
${url ? krumenLd(url, titel) : ''}<link rel="icon" href="${ICON}">
<link rel="stylesheet" href="${up}style.css"><link rel="stylesheet" href="${up}versicherer.css"><script>try{var t=localStorage.getItem('vnk-theme');if(t)document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>
${extra}</head><body>
<header class="top"><div class="wrap"><a class="brand" href="${up}"><img src="${ICON}" alt=""><span>Versicherungs News <b>Kompakt</b></span></a>
<nav class="links"><a href="${up}#meldungen">Nachrichten</a><a href="${up}#folgen">Folgen</a><a href="${up}versicherer/"${aktiv === 'versicherer' ? ' aria-current="page"' : ''}>Versicherer</a><a href="${up}avb/"${aktiv === 'avb' ? ' aria-current="page"' : ''}>AVB-Check</a><a href="${up}#weitere-podcasts" class=hide-s>Weitere Podcasts</a></nav>
<a class="theme such" href="${up}suche/" aria-label="Suche" title="Suche"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10.8 10.8 14.5 14.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></a>
<button class="theme" onclick="vnkTheme()" aria-label="Hell/Dunkel umschalten" title="Hell/Dunkel"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button></div></header>
`;
};
const fuss = tiefe => {
  const up = '../'.repeat(tiefe);
  return `<footer><div class="wrap"><div class="cols">
<div><a class="brand" href="${up}" style="margin-bottom:10px"><span>Versicherungs News <b>Kompakt</b></span></a><p style="margin:8px 0 0;max-width:38ch">Die Nachrichten der Versicherungswirtschaft, montags bis freitags als Podcast, dazu das Portal. Jede Meldung mit Quelle.</p></div>
<div><h4>Entdecken</h4><ul><li><a href="${up}#meldungen">Nachrichten</a></li><li><a href="${up}#folgen">Folgen</a></li><li><a href="${up}versicherer/">Versicherer-Datenbank</a></li><li><a href="${up}avb/">AVB-Check</a></li><li><a href="${up}avb/vergleich/">Direktvergleich</a></li><li><a href="${up}avb/beste-bedingungen-2027/">Beste Bedingungen 2027</a></li><li><a href="${up}lebenslagen/">Lebenslagen</a></li><li><a href="${up}avb/begriffe/">Klauseln einfach erklärt</a></li><li><a href="${up}merkliste/">Merkliste</a></li><li><a href="${up}avb/klauseln/">Klausel-Finder</a></li><li><a href="${up}schadenfall/">Schadenfall-Check</a></li><li><a href="${up}avb/aenderungen/">Änderungsmelder</a></li><li><a href="${up}alttarif-check/">Alttarif-Check</a></li><li><a href="${up}personalien/">Personal-Radar</a></li><li><a href="${up}kalender/">Branchenkalender</a></li><li><a href="${up}avb/einbauen/">Vergleich zum Einbauen</a></li><li><a href="${up}daten/versicherer.json">Rohdaten als JSON</a></li><li><a href="${up}feed.xml">RSS-Feed</a></li><li><a href="${up}presse/">Presse</a></li></ul></div>
<div><h4>Rechtliches</h4><ul><li><a href="${up}ueber/">Über das Projekt</a></li><li><a href="${up}avb/korrektur/">Fehler melden</a></li><li><a href="${up}impressum/">Impressum</a></li><li><a href="${up}datenschutz/">Datenschutz</a></li><li><a href="${up}nutzungsbedingungen/">Nutzungsbedingungen</a></li></ul></div>
</div><div class="copy">© 2026 Paul Höser · Versicherungs News Kompakt</div></div></footer>
<script>function vnkTheme(){var r=document.documentElement,n=(r.getAttribute('data-theme')||'dark')==='light'?'dark':'light';r.setAttribute('data-theme',n);try{localStorage.setItem('vnk-theme',n)}catch(e){}}</script>
${ZAEHLER_JS}
`;
};

// Macht jede sortierbare Tabelle (Spaltenköpfe mit Buttons) auch per Auswahlfeld sortierbar,
// sichtbar auf dem Handy, wo die Spaltenköpfe ausgeblendet sind.
const SORT_JS = `<script>
document.querySelectorAll('table.vtab').forEach((tab,ti)=>{const bs=[...tab.querySelectorAll('thead button[data-s]')];if(bs.length<2)return;
const wrap=tab.closest('.vtab-wrap')||tab,box=document.createElement('div');box.className='vsort';
const id='vsort'+ti;box.innerHTML='<label for="'+id+'">Sortieren nach</label><select id="'+id+'"></select><span class="meta">oder auf einen Spaltenkopf klicken (erneut klicken kehrt die Reihenfolge um)</span>';
const sel=box.querySelector('select');
bs.forEach((b,i)=>{const l=(b.getAttribute('aria-label')||b.textContent).trim();[['d','absteigend'],['a','aufsteigend']].forEach(([d,t])=>{const o=document.createElement('option');o.value=i+d;o.textContent=l+' ('+t+')';sel.appendChild(o);});});
const sync=()=>{bs.forEach((b,i)=>{const s=b.closest('th').getAttribute('aria-sort');if(s==='descending')sel.value=i+'d';if(s==='ascending')sel.value=i+'a';});};
sel.addEventListener('change',()=>{const i=parseInt(sel.value),want=sel.value.endsWith('d')?'descending':'ascending',b=bs[i];for(let k=0;k<2&&b.closest('th').getAttribute('aria-sort')!==want;k++)b.click();});
bs.forEach(b=>b.addEventListener('click',()=>setTimeout(sync)));wrap.parentNode.insertBefore(box,wrap);sync();});
</script>`;

export { SORT_JS, esc, de, geld, anzahl, pct, datum, SITE, ICON, kopf, fuss };

// Zählskript für den Wochenbericht (ohne Cookies, siehe docs/wochenbericht.md); steht in jeder Seite.
export const ZAEHLER_JS = `<script>(function(){try{if(location.hostname!=='versicherungs-news-kompakt.de'||navigator.doNotTrack==='1'||/bot|crawl|spider|preview/i.test(navigator.userAgent))return;var u='https://mcp.versicherungs-news-kompakt.de/z',d=JSON.stringify({p:location.pathname,r:document.referrer});if(navigator.sendBeacon)navigator.sendBeacon(u,d);else fetch(u,{method:'POST',body:d,keepalive:true})}catch(e){}})()</script>`;
