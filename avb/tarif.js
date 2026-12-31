// Tarifseite: Merkliste (nur im Browser gespeichert) und aktueller Stand der wöchentlichen Dokumenten-Kontrolle.
(() => {
  const box = document.querySelector('[data-tarif]');
  if (!box) return;
  const id = box.dataset.tarif, base = '../../../', KEY = 'vnk-merkliste';
  const lies = () => { try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch { return {}; } };
  const knopf = box.querySelector('[data-merken]');
  const zeig = () => { const an = !!lies()[id]; knopf.setAttribute('aria-pressed', an); knopf.textContent = an ? '★ Gemerkt' : '☆ Tarif merken'; };
  knopf.addEventListener('click', () => {
    const M = lies();
    if (M[id]) delete M[id]; else M[id] = { d: new Date().toISOString().slice(0, 10), s: box.dataset.score ? Number(box.dataset.score) : null, st: box.dataset.stand };
    try { localStorage.setItem(KEY, JSON.stringify(M)); } catch { knopf.textContent = 'Merken ist in diesem Browser gesperrt'; return; }
    zeig();
  });
  knopf.hidden = false; zeig();
  const w = box.querySelector('[data-wache]');
  if (w) fetch(base + 'daten/avb-aenderungen.json').then(r => r.json()).then(d => {
    if (!d.geprueft) return;
    const tag = new Date(d.geprueft + 'T12:00:00Z').toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' });
    w.textContent = (d.wartend || []).includes(id) ? `Der Versicherer hat das Dokument geändert (Kontrolle vom ${tag}). Die Auswertung folgt am Monatsanfang.` : `Wöchentliche Kontrolle: Dokument unverändert, zuletzt am ${tag}.`;
  }).catch(() => {});
})();
