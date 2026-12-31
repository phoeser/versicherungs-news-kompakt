// Merkliste: gespeichert nur im Browser (localStorage „vnk-merkliste“, angelegt von avb/tarif.js).
(() => {
  const box = document.getElementById('ml'), q = document.getElementById('ml-q'), melde = document.getElementById('ml-m'), base = box.dataset.base, KEY = 'vnk-merkliste';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const lies = () => { try { const o = JSON.parse(localStorage.getItem(KEY) || '{}'); return o && typeof o === 'object' ? o : {}; } catch { return {}; } };
  const sichern = o => { try { localStorage.setItem(KEY, JSON.stringify(o)); return true; } catch { melde.textContent = 'Dieser Browser erlaubt das Speichern nicht.'; return false; } };
  const tag = d => new Date(d + 'T12:00:00Z').toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' });
  const heute = () => new Date().toISOString().slice(0, 10);
  let T, D, W;
  const voll = t => `${t.n} (${D.sparten[t.s].n})`;
  const neu = t => ({ d: heute(), s: t.p, st: t.st });
  const zeile = ([id, m]) => {
    const t = T.get(id);
    if (!t) return `<section class="scard"><h3>${esc(id)}</h3><p>Diesen Tarif führen wir nicht mehr.</p><p><button type="button" class="btn-ghost" data-weg="${esc(id)}">Entfernen</button></p></section>`;
    const a = W.aenderungen.filter(x => x.tarif === id && (m.g ? x.entdeckt > m.g : x.entdeckt >= m.d)), wartet = (W.wartend || []).includes(id), P = [];
    if (a.length) P.push(['neu', `Neue Fassung ausgewertet: ${a.reduce((s, x) => s + x.punkte.length, 0)} Regelungen haben sich geändert. <a href="${base}avb/aenderungen/#${id}-${encodeURIComponent(a[0].neue_fassung.stand)}">Alt und neu vergleichen</a>`]);
    else if (m.st && m.st !== t.st) P.push(['neu', `Wir werten jetzt eine andere Fassung aus: vorher ${esc(m.st)}, jetzt ${esc(t.st)}.`]);
    if (wartet) P.push(['neu', 'Der Versicherer hat das Dokument geändert. Unsere Auswertung folgt am Monatsanfang.']);
    if (m.s != null && t.p != null && m.s !== t.p) P.push(['neu', `Unser Score ist von ${m.s} auf ${t.p} ${t.p > m.s ? 'gestiegen' : 'gesunken'}.`]);
    if (!P.length) P.push(['', 'Keine Änderung, seit Sie den Tarif gemerkt haben.']);
    return `<section class="scard ml-k${P[0][0] ? ' ml-neu' : ''}"><h3><a href="${base}avb/tarif/${id}/">${esc(t.n)}</a></h3><p class="meta">${esc(D.sparten[t.s].n)} · Score ${t.p ?? '–'}${t.k ? ` (${esc(t.k)})` : ''} · Rang ${t.r ?? '–'} von ${D.sparten[t.s].t} · Fassung ${esc(t.st)} · gemerkt am ${tag(m.d)}</p>
${P.map(p => `<p${p[0] ? ' class="ml-p"' : ''}>${p[1]}</p>`).join('')}
<p class="ml-a">${P[0][0] && !(P.length === 1 && wartet) ? `<button type="button" class="btn-ghost" data-ok="${id}">Gesehen</button> ` : ''}<a href="${base}avb/tarif/${id}/feed.xml">RSS-Feed</a> · <button type="button" class="btn-ghost" data-weg="${id}">Entfernen</button></p></section>`;
  };
  const zeig = () => {
    const E = Object.entries(lies()).filter(([, m]) => m && /^\d{4}-\d{2}-\d{2}$/.test(m.d)), jeSp = new Map();
    for (const [id] of E) { const t = T.get(id); if (t) jeSp.set(t.s, [...(jeSp.get(t.s) || []), id]); }
    const vgl = [...jeSp].filter(([, L]) => L.length > 1).map(([s, L]) => `<a href="${base}avb/${s}/vergleich/?t=${L.slice(0, 4).join(',')}">${esc(D.sparten[s].n)} vergleichen</a>`);
    box.innerHTML = E.length ? `<p>${E.length === 1 ? 'Ein Tarif' : `${E.length} Tarife`} gemerkt.${W.geprueft ? ` Letzte Kontrolle der Dokumente: ${tag(W.geprueft)}.` : ''}${vgl.length ? ` Direkt weiter: ${vgl.join(' · ')}` : ''}</p>
<p class="ml-a"><button type="button" class="btn" data-opml>Datei für den Feedreader laden</button> <button type="button" class="btn" data-link>Link zum Übertragen kopieren</button></p>${E.map(zeile).join('')}`
      : `<p>Noch kein Tarif gemerkt. Suchen Sie oben nach einem Tarif, oder klicken Sie auf einer Tarifseite auf „Tarif merken“.</p>`;
  };
  const opml = () => {
    const L = Object.keys(lies()).filter(id => T.has(id)), S = 'https://versicherungs-news-kompakt.de/avb/tarif/';
    const x = `<?xml version="1.0" encoding="UTF-8"?>\n<opml version="2.0"><head><title>Meine Tarife bei Versicherungs News Kompakt</title></head><body>\n${L.map(id => `<outline type="rss" text="${esc(voll(T.get(id)))}" title="${esc(voll(T.get(id)))}" xmlUrl="${S}${id}/feed.xml" htmlUrl="${S}${id}/"/>`).join('\n')}\n</body></opml>\n`;
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([x], { type: 'text/x-opml' })); a.download = 'meine-tarife.opml'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  box.addEventListener('click', async e => {
    const b = e.target.closest('button'); if (!b) return; const M = lies(), d = b.dataset;
    if (d.weg) { delete M[d.weg]; sichern(M); zeig(); } else if (d.ok) { const t = T.get(d.ok); M[d.ok] = { ...neu(t), d: M[d.ok].d, g: heute() }; sichern(M); zeig(); }
    else if ('opml' in d) opml();
    else if ('link' in d) { const u = `${location.origin}${location.pathname}#t=${Object.keys(M).filter(id => T.has(id)).join(',')}`; try { await navigator.clipboard.writeText(u); b.textContent = 'Link kopiert'; } catch { prompt('Link kopieren:', u); } }
  });
  const dazu = ids => { const M = lies(); let n = 0; for (const id of ids) if (T.has(id) && !M[id]) { M[id] = neu(T.get(id)); n++; } if (sichern(M)) melde.textContent = n === 1 && ids.length === 1 ? `${voll(T.get(ids[0]))} ist gemerkt.` : n ? `${n} Tarife hinzugefügt.` : 'Schon auf der Liste.'; zeig(); };
  Promise.all([fetch(base + 'avb/tarife-kompakt.json').then(r => r.json()), fetch(base + 'daten/avb-aenderungen.json').then(r => r.json())]).then(([d, w]) => {
    D = d; W = w; T = new Map(d.tarife.map(t => [t.i, t]));
    const N = new Map(d.tarife.map(t => [voll(t), t.i]));
    document.getElementById('ml-d').append(...[...N.keys()].sort((a, b) => a.localeCompare(b, 'de')).map(n => { const o = document.createElement('option'); o.value = n; return o; }));
    q.addEventListener('input', () => { if (N.has(q.value)) { dazu([N.get(q.value)]); q.value = ''; } });
    zeig();
    const h = location.hash.match(/^#t=([\w,-]+)$/);
    if (h) { // Übertragene Liste erst nach einem Klick übernehmen
      const ids = h[1].split(',').filter(id => T.has(id)), M = lies(), offen = ids.filter(id => !M[id]); history.replaceState(null, '', location.pathname);
      if (offen.length) { const b = document.createElement('button'); b.type = 'button'; b.className = 'btn primary'; b.textContent = offen.length === 1 ? 'Einen Tarif aus dem Link übernehmen' : `${offen.length} Tarife aus dem Link übernehmen`; b.addEventListener('click', () => { dazu(offen); b.remove(); }); box.before(b); }
    }
  }).catch(() => { box.innerHTML = '<p>Die Daten konnten nicht geladen werden. Bitte die Seite neu laden.</p>'; });
})();
