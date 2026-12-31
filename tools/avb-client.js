// AVB-Check: Vergleichskorb und „Was ist mir wichtig?“-Filter (läuft im Browser, ohne Abhängigkeiten).
(() => {
  const D = document;
  const root = D.querySelector('[data-avb]');
  if (!root) return;
  const sparte = root.dataset.avb, base = root.dataset.base || '../../';
  const MAX = 4, KEY = 'vnk-avb-korb-' + sparte;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const zahl = n => Number(n).toLocaleString('de-DE');
  const korbLaden = () => { try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch { return []; } };
  const korbSpeichern = k => { try { localStorage.setItem(KEY, JSON.stringify(k)); } catch {} };
  const datenP = fetch(base + 'daten/avb.json').then(r => r.json()).then(d => d.sparten.find(s => s.id === sparte));

  // Gleiche Darstellung wie tools/klauseln.mjs (wertText).
  function wertText(k, e) {
    if (!e || (e.wert == null && !e.entfaellt)) return 'noch offen';
    if (e.entfaellt || e.wert === 'entfaellt') return 'entfällt';
    const w = e.wert;
    if (k.typ === 'janein') return w ? 'ja' : 'nein';
    if (k.typ === 'stufen') return (k.stufen.find(s => s.wert === w) || {}).text || w;
    if (w >= 999999999 || (w === 999999 && k.einheit === '€') || (k.einheit === 'Jahre' && w >= 99)) return 'unbegrenzt';
    if (w === 999 && /^(Tage|Monate|Jahre)$/.test(k.einheit) && !k.frage.includes('999 =')) return 'ohne feste Grenze';
    const m = [...k.frage.matchAll(/(\d+) = ([^;,)]+)/g)].find(m => Number(m[1]) === w);
    if (m) return m[2].trim();
    if (k.einheit === '€' && w >= 1e6) return zahl(w / 1e6) + ' Mio. €';
    return zahl(w) + (k.einheit ? ' ' + k.einheit : '');
  }
  const klar = s => s.replace(/\s*\([^()]*=[^()]*\)/g, '');
  const tag = s => /^\d{4}-\d{2}-\d{2}$/.test(s) ? s.split('-').reverse().join('.') : /^\d{4}-\d{2}$/.test(s) ? s.split('-').reverse().join('/') : s;
  const ton = p => p == null ? 'p-off' : p >= 80 ? 'p-hi' : p >= 50 ? 'p-mid' : 'p-lo';

  // ---------- Rangliste: Korb + Filter ----------
  const tb = D.getElementById('tb');
  if (tb) {
    const bar = D.getElementById('avb-korb');
    const boxes = [...tb.querySelectorAll('input[data-korb]')];
    const zeigen = () => {
      const k = korbLaden();
      boxes.forEach(b => { b.checked = k.includes(b.value); b.disabled = !b.checked && k.length >= MAX; });
      bar.hidden = k.length === 0;
      bar.querySelector('b').textContent = k.length;
      const a = bar.querySelector('a');
      a.href = 'vergleich/?t=' + k.join(',');
      a.setAttribute('aria-disabled', k.length < 2 ? 'true' : 'false');
      a.textContent = k.length < 2 ? 'Mindestens 2 Tarife wählen' : 'Jetzt vergleichen';
    };
    boxes.forEach(b => b.addEventListener('change', () => {
      let k = korbLaden().filter(x => x !== b.value);
      if (b.checked) k.push(b.value);
      korbSpeichern(k.slice(0, MAX)); zeigen();
    }));
    bar.querySelector('button').addEventListener('click', () => { korbSpeichern([]); zeigen(); });
    bar.querySelector('a').addEventListener('click', ev => { if (korbLaden().length < 2) ev.preventDefault(); });
    zeigen();

    // Filter „Was ist mir wichtig?“
    const fil = D.getElementById('avb-filter');
    datenP.then(sp => {
      const box = fil.querySelector('.avb-fl');
      box.innerHTML = sp.gruppen.map(g => `<fieldset><legend>${esc(g.name)}</legend>${sp.kriterien.filter(k => k.gruppe === g.id).map(k => `<label><input type="checkbox" value="${k.id}"> ${esc(klar(k.frage))}</label>`).join('')}</fieldset>`).join('');
      const punkte = Object.fromEntries(sp.tarife.map(t => [t.id, t.bewertung.punkte]));
      const th = D.getElementById('th-wahl'), info = fil.querySelector('.avb-finfo');
      const rechnen = () => {
        const sel = [...box.querySelectorAll('input:checked')].map(i => i.value);
        const an = sel.length > 0;
        th.hidden = !an;
        tb.querySelectorAll('td.wahl').forEach(td => td.hidden = !an);
        if (!an) { info.textContent = 'Wählen Sie die Punkte, die Ihnen wichtig sind. Die Liste sortiert sich dann danach.'; tb.dispatchEvent(new CustomEvent('avbsort', { detail: 'r' })); return; }
        for (const tr of tb.rows) {
          const p = punkte[tr.dataset.id] || {};
          const werte = sel.map(id => p[id] ?? 0);
          const m = Math.round(werte.reduce((a, b) => a + b, 0) / werte.length);
          const voll = werte.filter(v => v >= 100).length;
          tr.dataset.w = m;
          const td = tr.querySelector('td.wahl');
          td.innerHTML = `<b>${m}</b><span>${voll} von ${sel.length} voll erfüllt</span>`;
        }
        info.textContent = `${sel.length} ${sel.length === 1 ? 'Punkt' : 'Punkte'} gewählt. Die Spalte „Ihre Auswahl“ zeigt, wie gut jeder Tarif diese Punkte erfüllt (0 bis 100). Offene Angaben zählen als 0.`;
        tb.dispatchEvent(new CustomEvent('avbsort', { detail: 'w' }));
      };
      box.addEventListener('change', rechnen);
      fil.querySelector('button').addEventListener('click', () => { box.querySelectorAll('input').forEach(i => i.checked = false); rechnen(); });
      rechnen();
    });
  }

  // ---------- Vergleichsseite ----------
  const ziel = D.getElementById('avb-vergleich');
  if (ziel) {
    datenP.then(sp => {
      const byId = Object.fromEntries(sp.tarife.map(t => [t.id, t]));
      const aus = D.getElementById('avb-wahl');
      let ids = (new URLSearchParams(location.search).get('t') || '').split(',').filter(id => byId[id]);
      if (!ids.length) ids = korbLaden().filter(id => byId[id]);
      ids = [...new Set(ids)].slice(0, MAX);
      const opts = sp.tarife.slice().sort((a, b) => (a.anbieter + a.tarif).localeCompare(b.anbieter + b.tarif, 'de'))
        .map(t => `<option value="${t.id}">${esc(t.anbieter)} ${esc(t.tarif)}</option>`).join('');
      const nurUnterschiede = D.getElementById('avb-diff');
      function render() {
        korbSpeichern(ids);
        history.replaceState(null, '', '?t=' + ids.join(','));
        aus.innerHTML = ids.map((id, i) => `<label>Tarif ${i + 1} <select data-i="${i}"><option value="">– entfernen –</option>${opts}</select></label>`).join('') +
          (ids.length < MAX ? `<label>Tarif hinzufügen <select data-i="${ids.length}"><option value="">– wählen –</option>${opts}</select></label>` : '');
        aus.querySelectorAll('select').forEach(s => { s.value = ids[+s.dataset.i] || ''; s.addEventListener('change', () => {
          const i = +s.dataset.i; if (s.value) ids[i] = s.value; else ids.splice(i, 1);
          ids = [...new Set(ids.filter(Boolean))]; render(); }); });
        if (ids.length < 2) { ziel.innerHTML = '<p class="meta">Wählen Sie mindestens zwei Tarife aus, um sie zu vergleichen.</p>'; return; }
        const T = ids.map(id => byId[id]);
        const kopf = `<tr><th scope="col">Kriterium</th>${T.map(t => `<th scope="col"><a href="${base}avb/tarif/${t.id}/">${esc(t.anbieter)} ${esc(t.tarif)}</a><span>${t.bewertung.score} Punkte · ${esc(t.bewertung.klasse || 'vorläufig')}</span></th>`).join('')}</tr>`;
        const gruppenZeilen = sp.gruppen.map(g => `<tr class="avb-gz"><th scope="row">${esc(g.name)}</th>${T.map(t => `<td class="${ton(t.bewertung.gruppen[g.id])}"><b>${t.bewertung.gruppen[g.id] ?? '–'}</b></td>`).join('')}</tr>`).join('');
        let zeilen = '';
        for (const g of sp.gruppen) {
          let block = '';
          for (const k of sp.kriterien.filter(k => k.gruppe === g.id)) {
            const pk = T.map(t => t.bewertung.punkte[k.id]);
            const txt = T.map(t => wertText(k, t.kriterien[k.id]));
            const gleich = new Set(pk.map(String)).size === 1 && new Set(txt).size === 1;
            if (nurUnterschiede.checked && gleich) continue;
            block += `<tr${gleich ? '' : ' class="avb-diffz"'}><th scope="row">${esc(klar(k.frage))}</th>${T.map((t, i) => { const e = t.kriterien[k.id] || {}; return `<td class="${ton(pk[i])}"><b>${esc(txt[i])}</b>${e.hinweis ? `<span>${esc(e.hinweis)}</span>` : ''}${e.fundstelle ? `<small>${esc(e.fundstelle)}</small>` : ''}</td>`; }).join('')}</tr>`;
          }
          if (block) zeilen += `<tr class="avb-gh"><th colspan="${T.length + 1}">${esc(g.name)}</th></tr>` + block;
        }
        const dokumente = T.map(t => `<li><b>${esc(t.anbieter)} ${esc(t.tarif)}</b>: ${esc(t.quelle.dokument)}, Fassung ${esc(tag(t.quelle.stand))}, gelesen am ${esc(tag(t.quelle.abgerufen))}. <a class="avb-url" href="${esc(t.quelle.url)}" rel="nofollow">${esc(t.quelle.url)}</a></li>`).join('');
        ziel.innerHTML = `<div class="avb-nurdruck"><p id="avb-kz"></p></div><div class="vtab-wrap"><table class="vtab avb-vgl bt-vgl"><thead>${kopf}</thead><tbody><tr class="avb-gh"><th colspan="${T.length + 1}">Score nach Gruppen</th></tr>${gruppenZeilen}${zeilen || `<tr><td colspan="${T.length + 1}">In allen Kriterien gleich.</td></tr>`}</tbody></table></div><h2>Verwendete Dokumente</h2><ul class="avb-dok">${dokumente}</ul><p class="meta">Fundstellen beziehen sich auf diese Dokumente. „Noch offen“ heißt: im Bedingungswerk nicht gefunden. Quelle: AVB-Check von Versicherungs News Kompakt, versicherungs-news-kompakt.de/avb/${sparte}/</p>`;
        document.body.classList.toggle('avb-quer', T.length > 2);
        kopfzeile();
      }
      const vorgang = D.getElementById('avb-vorgang');
      function kopfzeile() {
        const z = D.getElementById('avb-kz');
        if (z) z.innerHTML = `${vorgang.value.trim() ? `Vorgang: <b>${esc(vorgang.value.trim())}</b> · ` : ''}Ausgedruckt am ${new Date().toLocaleDateString('de-DE')}${nurUnterschiede.checked ? ' · nur Unterschiede' : ''}`;
      }
      vorgang.addEventListener('input', kopfzeile);
      D.getElementById('avb-druck').addEventListener('click', () => window.print());
      nurUnterschiede.addEventListener('change', render);
      render();
    });
  }
})();
