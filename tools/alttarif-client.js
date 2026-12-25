// Alttarif-Check: Auswertung im Browser. Daten stehen in #at-d (siehe tools/build-alttarif.mjs).
(() => {
  const D = JSON.parse(document.getElementById('at-d').textContent), F = document.getElementById('at-f'), R = document.getElementById('at-r');
  const e = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const von = (n, m) => `${n} von ${m} Tarifen`;
  function pruefen() {
    const w = D.fragen.map((_, i) => { const v = F.elements['q' + i].value; return v === '' ? null : +v; });
    const P = D.fragen.map((f, i) => ({ ...f, i, w: w[i] })).filter(p => p.w != null);
    R.hidden = false;
    if (P.length < 3) { R.innerHTML = '<h2>Noch zu wenig Angaben</h2><p>Beantworten Sie bitte mindestens drei Fragen.</p>'; return zeigen(); }
    P.forEach(p => { const da = D.tarife.map(t => t[5][p.i]).filter(x => x != null); p.n = da.length; p.besser = da.filter(x => x > p.w).length; });
    const alt = P.filter(p => p.w < p.mitte).sort((a, b) => b.wichtig - a.wichtig || b.besser / b.n - a.besser / a.n);
    const vorn = P.filter(p => p.w > p.mitte), gleich = P.filter(p => p.w === p.mitte), wichtig = alt.some(p => p.wichtig);
    // Heutige Tarife, die in keinem beantworteten Punkt schlechter und in mindestens einem besser sind (Reihenfolge: Score).
    const rundum = D.tarife.filter(t => P.every(p => t[5][p.i] != null && t[5][p.i] >= p.w) && P.some(p => t[5][p.i] > p.w));
    const [titel, satz] = alt.length * 2 >= P.length ? ['Ihr Vertrag wirkt veraltet', 'Er liegt bei der Hälfte der Punkte oder mehr hinter dem, was heute üblich ist. Ein Vergleich lohnt sich.']
      : wichtig ? ['Ein wichtiger Punkt fehlt', 'Vieles passt, aber bei einer zentralen Leistung liegt Ihr Vertrag hinter dem, was heute üblich ist. Das sollten Sie klären.']
      : alt.length ? ['Ihr Vertrag ist in einzelnen Punkten überholt', 'Prüfen Sie, ob Ihnen diese Punkte wichtig sind.']
      : ['Ihr Vertrag hält gut mit', 'In allen beantworteten Punkten bietet er mindestens das, was heute üblich ist.'];
    const zeile = p => `<li><b>${e(p.kurz)}</b> Bei Ihnen: ${e(p.opt[p.w])}.${p.w === p.mitte ? '' : ` Heute üblich: ${e(p.opt[p.mitte])}.`}${p.besser ? ` Besser: ${von(p.besser, p.n)}.` : ''}</li>`;
    const block = (t, L) => L.length ? `<h3>${t} (${L.length})</h3><ul>${L.map(zeile).join('')}</ul>` : '';
    R.innerHTML = `<h2>${titel}</h2><p class="lead">${P.length === 1 ? '' : `${alt.length} von ${P.length} beantworteten Punkten sind schwächer als heute üblich.`} ${satz}</p>
${block('Hier liegt Ihr Vertrag zurück', alt)}${block('Hier ist Ihr Vertrag besser als üblich', vorn)}${block('Hier ist Ihr Vertrag auf heutigem Stand', gleich)}
<h3>Heutige Tarife im Vergleich</h3>${rundum.length ? `<p>${rundum.length === 1 ? 'Ein Tarif ist' : `${von(rundum.length, D.tarife.length)} sind`} in keinem der beantworteten Punkte schlechter und in mindestens einem besser. ${rundum.length > 5 ? 'Die fünf mit dem höchsten Score:' : ''}</p><ul>${rundum.slice(0, 5).map(t => `<li><a href="../../avb/tarif/${e(t[0])}/">${e(t[1])} ${e(t[2])}</a>, Score ${t[3]} (${e(t[4])})</li>`).join('')}</ul><p class="meta">Das ist keine Empfehlung. Preis und Annahme prüfen wir nicht.</p>` : `<p>Wir kennen keinen heutigen Tarif, der in diesen Punkten rundum besser ist. Ein Wechsel bringt hier bei den Bedingungen also kaum etwas.</p>`}
${P.length < D.fragen.length ? `<p class="meta">${D.fragen.length - P.length === 1 ? 'Eine Frage ist' : `${D.fragen.length - P.length} Fragen sind`} noch offen und nicht eingerechnet.</p>` : ''}<p><b>Bitte nicht vorschnell kündigen:</b> Fragen Sie zuerst Ihren Versicherer nach einer Umstellung auf die aktuellen Bedingungen.</p>`;
    zeigen();
  }
  function zeigen() { R.scrollIntoView({ block: 'start' }); R.focus({ preventScroll: true }); }
  F.addEventListener('submit', ev => { ev.preventDefault(); pruefen(); });
  F.addEventListener('reset', () => { R.hidden = true; });
  document.querySelectorAll('[data-alt]').forEach(b => b.addEventListener('click', () => {
    D.alt[b.dataset.alt].w.forEach((v, i) => { F.elements['q' + i].value = v == null ? '' : v; });
    pruefen();
  }));
})();
