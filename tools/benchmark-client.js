// Benchmark je Versicherer: liest avb/tarife-kompakt.json (von tools/build-benchmark.mjs).
(() => {
  const box = document.getElementById('bm'), A = document.getElementById('bm-a'), S = document.getElementById('bm-s'), druck = document.getElementById('bm-p'), base = box.dataset.base;
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const KL = { Top: 'k5', Stark: 'k4', Gut: 'k3', Solide: 'k2', Basis: 'k1' };
  let D;
  const punkte = (sp, L) => `<ul>${L.map(([i, w]) => `<li>${esc(sp.k[i][0])}: heute <b>${esc(w)}</b> <span class="vmute">(stark geregelt bei ${sp.k[i][1]}\u00a0% der Tarife)</span></li>`).join('')}</ul>`;
  const diff = d => d === 0 ? 'genau in der Mitte des Marktes' : `${Math.abs(d)} ${Math.abs(d) === 1 ? 'Punkt' : 'Punkte'} ${d > 0 ? 'über' : 'unter'} der Mitte des Marktes`;
  const karte = t => {
    const sp = D.sparten[t.s], kopf = `<h3><a href="${base}avb/tarif/${t.i}/">${esc(t.n)}</a></h3>`;
    if (!t.g) return `<section class="scard bm-k">${kopf}<p class="meta">Vorläufig bewertet (${t.p ?? 'noch kein Score'}). Es fehlen noch Regelungen, deshalb gibt es keinen Benchmark.</p></section>`;
    return `<section class="scard bm-k">${kopf}
<p><span class="avb-kl ${KL[t.k]}">${esc(t.k)}</span> <b>${t.p} von 100</b> · Rang ${t.r} von ${sp.t} · ${diff(t.p - sp.m)} (${sp.m}), bester Tarif ${sp.b}</p>
<div class="bm-g">${sp.g.map(([n, m], i) => t.g[i] == null ? '' : `<div><span>${esc(n)}</span><span class="bm-b" role="img" aria-label="${esc(n)}: ${t.g[i]} von 100, Markt ${m}"><i style="width:${t.g[i]}%"></i><u style="left:${m}%"></u></span><span class="num"><b>${t.g[i]}</b> <span class="vmute">Markt ${m}</span></span></div>`).join('')}</div>
${t.z ? `<h4>Bis zur Klasse ${esc(t.z[0])} (ab ${t.z[1]} Punkten)</h4>${t.mv.length ? `<p>Nicht erfüllter Mindeststandard: ${t.mv.map(esc).join(', ')}. Damit ist höchstens „Solide“ möglich.</p>` : ''}<p>${t.w.length === 1 ? 'Diese Regelung reicht rechnerisch, wenn sie' : `Diese ${t.w.length} Regelungen reichen rechnerisch, wenn sie`} auf den besten Wert ${t.w.length === 1 ? 'steigt' : 'steigen'}:</p>${punkte(sp, t.w)}` : '<h4>Höchste Klasse erreicht</h4>'}
${t.l.length ? `<h4>Lücken: Das regeln die meisten anderen besser</h4>${punkte(sp, t.l)}` : ''}
${t.h.length ? `<h4>Stärken: Das haben nur wenige</h4>${punkte(sp, t.h)}` : ''}</section>`;
  };
  const zeig = () => {
    const alle = D.tarife.filter(t => t.a === A.value), ids = [...new Set(alle.map(t => t.s))], alt = S.value;
    S.replaceChildren(new Option('Alle Sparten', ''), ...ids.map(i => new Option(D.sparten[i].n, i))); S.value = ids.includes(alt) ? alt : '';
    const T = alle.filter(t => !S.value || t.s === S.value), name = A.value ? A.selectedOptions[0].textContent.replace(/ \(\d+\)$/, '') : '';
    druck.hidden = !T.length;
    document.getElementById('bm-t').textContent = name ? `${name}: Tarife im Marktvergleich` : 'Wo stehen die Tarife eines Versicherers?';
    const V = T.filter(t => t.g), ueber = V.filter(t => t.p > D.sparten[t.s].m).length;
    box.innerHTML = T.length ? `<p class="lead">${V.length} von ${T.length} ${T.length === 1 ? 'Tarif' : 'Tarifen'} sind vollständig bewertet. ${ueber} ${ueber === 1 ? 'liegt' : 'liegen'} über der Mitte des Marktes.</p>` + [...new Set(T.map(t => t.s))].map(s => `<h2><a href="${base}avb/${s}/">${esc(D.sparten[s].n)}</a></h2>${T.filter(t => t.s === s).sort((a, b) => !!b.g - !!a.g || b.p - a.p).map(karte).join('')}`).join('') : '';
    const q = new URLSearchParams(); if (A.value) q.set('v', A.value); if (S.value) q.set('s', S.value);
    history.replaceState(null, '', location.pathname + (q.size ? '?' + q : ''));
  };
  fetch(base + 'avb/tarife-kompakt.json').then(r => r.json()).then(d => {
    D = d; const q = new URLSearchParams(location.search), v = q.get('v'), s = q.get('s');
    if (v && [...A.options].some(o => o.value === v)) { A.value = v; if (s && D.sparten[s]) { S.appendChild(new Option('', s)); S.value = s; } }
    zeig(); A.addEventListener('change', () => { S.value = ''; zeig(); }); S.addEventListener('change', zeig); druck.addEventListener('click', () => print());
  }).catch(() => { box.innerHTML = '<p>Die Daten konnten nicht geladen werden. Bitte die Seite neu laden.</p>'; });
})();
