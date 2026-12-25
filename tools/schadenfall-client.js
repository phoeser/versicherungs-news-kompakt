// Schadenfall-Check im Browser: eigenen Tarif prüfen. Die Auswahl liegt nur im localStorage.
(() => {
  const KEY = 'vnk-meine-tarife';
  const lies = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } };
  const merk = m => { try { localStorage.setItem(KEY, JSON.stringify(m)); } catch { /* ohne Speicher gilt die Auswahl nur für diese Seite */ } };
  const el = (tag, attr = {}, ...kinder) => { const e = Object.assign(document.createElement(tag), attr); e.append(...kinder); return e; };
  const ZEICHEN = { ja: '✓', zusatz: '+', nein: '✗', wert: '•', offen: '?' };
  let mein = lies();

  // Ein Auswahlfeld je Sparte
  const felder = (ziel, sparten, los) => {
    for (const [id, s] of Object.entries(sparten)) {
      const sel = el('select');
      sel.append(el('option', { value: '', textContent: 'Tarif wählen' }), ...s.tarife.map(t => el('option', { value: t[0], textContent: t[1] })));
      sel.value = mein[id] || '';
      if (sel.selectedIndex < 0) sel.value = '';
      sel.addEventListener('change', () => { if (sel.value) mein[id] = sel.value; else delete mein[id]; merk(mein); los(); });
      ziel.append(el('label', {}, `Meine ${s.name}`, sel));
    }
    los();
  };

  // ---------- Seite eines Falls ----------
  const block = document.getElementById('sf-daten');
  if (block) {
    const S = JSON.parse(block.textContent), box = document.getElementById('mein'), aus = box.querySelector('.sf-antwort');
    const zeig = () => {
      aus.textContent = '';
      for (const [id, s] of Object.entries(S)) {
        const t = s.tarife.find(t => t[0] === mein[id]);
        if (!t) continue;
        const ul = el('ul', { className: 'sf-liste' });
        t[3].forEach(([st, txt, wo, hin], i) => ul.append(el('li', { className: 'sf-' + st },
          el('span', { className: 'sf-z', textContent: ZEICHEN[st], ariaHidden: 'true' }),
          el('div', {}, s.fragen[i] + ': ', el('b', { textContent: txt }), ...(hin ? [el('span', { className: 'vmute', textContent: ' ' + hin })] : []), ...(wo ? [el('small', { textContent: 'Fundstelle: ' + wo })] : [])))));
        aus.append(el('h3', {}, el('a', { href: `../../avb/tarif/${t[0]}/`, textContent: t[1] }), ` (Bedingungen Stand ${t[2]})`), ul);
      }
    };
    box.hidden = false;
    felder(box.querySelector('.sf-wahl'), S, zeig);
    return;
  }

  // ---------- Übersicht ----------
  const q = document.getElementById('sf-q');
  if (!q) return;
  const karten = [...document.querySelectorAll('a[data-f]')];
  q.addEventListener('input', () => {
    const w = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    for (const a of karten) a.style.display = w.every(x => a.textContent.toLowerCase().includes(x)) ? '' : 'none';
    let n = 0;
    for (const g of document.querySelectorAll('.kf-g')) { const da = [...g.querySelectorAll('a[data-f]')].some(a => a.style.display !== 'none'); g.hidden = !da; n += da; }
    document.getElementById('sf-leer').hidden = n > 0;
  });
  const det = document.getElementById('sf-alle'), wahl = det.querySelector('.sf-wahl');
  let D;
  const marken = () => {
    for (const a of karten) {
      a.querySelector('.sf-marke')?.remove();
      const p = el('p', { className: 'sf-marke' });
      for (const [sid, kid] of D.faelle[a.dataset.f] || []) {
        const s = D.sparten[sid], t = s.tarife.find(t => t[0] === mein[sid]);
        if (!t) continue;
        const [st, txt] = t[2][s.kriterien.indexOf(kid)];
        p.append(el('span', { className: 'sf-chip sf-' + st, textContent: `${ZEICHEN[st]} Mein Tarif (${s.name}): ${txt}` }));
      }
      if (p.childNodes.length) a.append(p);
    }
  };
  const laden = async () => {
    if (D) return;
    try { D = await (await fetch('../daten/schadenfall.json')).json(); } catch { wahl.textContent = 'Die Tarife konnten nicht geladen werden. Bitte die Seite neu laden.'; return; }
    felder(wahl, D.sparten, marken);
  };
  det.hidden = false;
  det.addEventListener('toggle', () => { if (det.open) laden(); });
  if (Object.keys(mein).length) laden();
  document.getElementById('sf-weg').addEventListener('click', () => { mein = {}; merk(mein); wahl.querySelectorAll('select').forEach(s => { s.value = ''; }); if (D) marken(); });
})();
