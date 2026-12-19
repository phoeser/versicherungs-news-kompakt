// Vertriebshilfen: Kunden-Check (Bestandstarif gegen bis zu zwei Angebote). Läuft im Browser, ohne Abhängigkeiten.
// Kunden- und Beraternamen bleiben nur im Formular: kein Speichern, keine Übertragung, nicht in der Adresse.
(() => {
  const D = document;
  const root = D.querySelector('[data-berater]');
  if (!root) return;
  const base = root.dataset.base || '../../../';
  const wahl = D.getElementById('bt-wahl'), out = D.getElementById('bt-ergebnis');
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const zahl = n => Number(n).toLocaleString('de-DE', { maximumFractionDigits: 1 });
  const KL = { Top: 'k5', Stark: 'k4', Gut: 'k3', Solide: 'k2', Basis: 'k1' };
  const ton = p => p == null ? 'p-off' : p >= 80 ? 'p-hi' : p >= 50 ? 'p-mid' : 'p-lo';
  const heute = new Date().toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' });

  function wertText(k, e) {
    if (!e) return 'noch offen';
    if (e.entfaellt || e.wert === 'entfaellt') return 'entfällt';
    const w = e.wert;
    if (w == null) return 'noch offen';
    if (k.typ === 'janein') return w ? 'ja' : 'nein';
    if (k.typ === 'stufen') return (k.stufen.find(s => s.wert === w) || {}).text || w;
    if (w >= 999 && /unbegrenzt|999/.test(k.frage)) return 'unbegrenzt';
    if (k.einheit === 'Jahre' && w >= 99) return 'unbegrenzt';
    if (k.einheit === '€' && w >= 1e6) return zahl(w / 1e6) + ' Mio. €';
    return zahl(w) + (k.einheit ? ' ' + k.einheit : '');
  }
  const name = t => `${t.anbieter} ${t.tarif}`;
  const klasse = t => t.bewertung.klasse ? `<span class="avb-kl ${KL[t.bewertung.klasse]}">${esc(t.bewertung.klasse)}</span>` : '<span class="avb-kl k0">vorläufig</span>';

  fetch(base + 'daten/avb.json').then(r => r.json()).then(db => {
    const P = new URLSearchParams(location.search);
    const sparten = db.sparten.filter(s => s.tarife.length);
    let sp = sparten.find(s => s.id === P.get('sp')) || sparten[0];
    let bestand = P.get('b') || '', angebote = (P.get('a') || '').split(',').filter(Boolean);

    const optionen = (s, sel, leer) => {
      const L = [...s.tarife].sort((x, y) => x.anbieter.localeCompare(y.anbieter, 'de') || (y.bewertung.score ?? 0) - (x.bewertung.score ?? 0));
      return `<option value="">${esc(leer)}</option>` + L.map(t => `<option value="${t.id}"${t.id === sel ? ' selected' : ''}>${esc(name(t))} · ${t.bewertung.score ?? '–'}${t.bewertung.klasse ? ' ' + t.bewertung.klasse : ' vorläufig'}</option>`).join('');
    };
    function formular() {
      if (!angebote.filter(Boolean).length) angebote = [(sp.tarife.find(t => !t.bewertung.vorlaeufig && t.id !== bestand) || sp.tarife.find(t => t.id !== bestand) || sp.tarife[0]).id];
      wahl.innerHTML = `<div class="bt-felder">
<label>Sparte<select id="bt-sp">${sparten.map(s => `<option value="${s.id}"${s.id === sp.id ? ' selected' : ''}>${esc(s.name)}</option>`).join('')}</select></label>
<label>Bestand des Kunden<select id="bt-b">${optionen(sp, bestand, 'kein Bestand / Neuabschluss')}</select></label>
<label>Angebot 1<select id="bt-a0">${optionen(sp, angebote[0], '– bitte wählen –')}</select></label>
<label>Angebot 2 (optional)<select id="bt-a1">${optionen(sp, angebote[1], '– keins –')}</select></label>
<label>Kunde (nur für den Ausdruck)<input id="bt-kunde" autocomplete="off" placeholder="z. B. Familie Muster"></label>
<label>Berater (nur für den Ausdruck)<input id="bt-berater" autocomplete="off" placeholder="Name, Telefon"></label>
</div>
<p class="bt-aktion"><button type="button" class="btn primary" id="bt-druck">Kundenblatt drucken oder als PDF speichern</button> <a class="btn" href="../${sp.id}/">Gesprächshilfe ${esc(sp.name)}</a></p>`;
      D.getElementById('bt-sp').onchange = e => { sp = sparten.find(s => s.id === e.target.value); bestand = ''; angebote = []; formular(); };
      D.getElementById('bt-b').onchange = e => { bestand = e.target.value; zeigen(); };
      D.getElementById('bt-a0').onchange = e => { angebote[0] = e.target.value; zeigen(); };
      D.getElementById('bt-a1').onchange = e => { angebote[1] = e.target.value; zeigen(); };
      D.getElementById('bt-kunde').oninput = D.getElementById('bt-berater').oninput = kopfzeile;
      D.getElementById('bt-druck').onclick = () => window.print();
      zeigen();
    }
    function kopfzeile() {
      const k = D.getElementById('bt-kunde')?.value.trim(), b = D.getElementById('bt-berater')?.value.trim();
      const el = D.getElementById('bt-kopf');
      if (el) el.innerHTML = `<span>Für: <b>${esc(k || '______________________')}</b></span><span>Berater: <b>${esc(b || '______________________')}</b></span><span>Datum: <b>${esc(heute)}</b></span>`;
    }
    function zeigen() {
      const T = Object.fromEntries(sp.tarife.map(t => [t.id, t]));
      const B = T[bestand] || null;
      const A = angebote.filter((id, i, a) => T[id] && a.indexOf(id) === i && id !== bestand).map(id => T[id]);
      const q = new URLSearchParams({ sp: sp.id }); if (B) q.set('b', B.id); if (A.length) q.set('a', A.map(t => t.id).join(','));
      history.replaceState(null, '', '?' + q);
      if (!A.length) { out.innerHTML = '<p class="meta">Bitte mindestens ein Angebot wählen.</p>'; return; }
      const spalten = [...(B ? [B] : []), ...A];
      const kopfT = (t, i) => `<th scope="col">${B && i === 0 ? 'Bestand' : `Angebot ${B ? i : i + 1}`}<span><a href="${base}avb/tarif/${t.id}/">${esc(name(t))}</a></span></th>`;
      const zelle = (k, t) => { const e = t.kriterien[k.id], p = t.bewertung.punkte[k.id];
        return `<td class="${ton(p)}">${esc(wertText(k, e))}${e?.hinweis ? `<small>${esc(e.hinweis)}</small>` : ''}${e?.fundstelle ? `<small>Fundstelle: ${esc(e.fundstelle)}</small>` : ''}</td>`; };
      const tabelle = (L, leer) => L.length ? `<div class="vtab-wrap"><table class="vtab avb-vgl bt-vgl"><thead><tr><th scope="col">Kriterium</th>${spalten.map(kopfT).join('')}</tr></thead><tbody>
${L.map(k => `<tr><th scope="row">${esc(k.frage)}${k.mindest ? '<span>Mindeststandard</span>' : ''}</th>${spalten.map(t => zelle(k, t)).join('')}</tr>`).join('\n')}</tbody></table></div>` : `<p class="meta">${esc(leer)}</p>`;
      const pk = (t, k) => t.bewertung.punkte[k.id];
      const bekannt = k => spalten.every(t => pk(t, k) != null);
      let plus = [], minus = [], gleich = 0, unterschiede = [];
      for (const k of sp.kriterien) {
        if (!bekannt(k)) continue;
        if (B) {
          const b = pk(B, k), best = Math.max(...A.map(t => pk(t, k))), worst = Math.min(...A.map(t => pk(t, k)));
          if (best > b) plus.push([k, (best - b) * k.gewicht]);
          if (worst < b) minus.push([k, (b - worst) * k.gewicht]);
          if (best === b && worst === b) gleich++;
        } else {
          const w = A.map(t => pk(t, k));
          if (Math.max(...w) !== Math.min(...w)) unterschiede.push([k, (Math.max(...w) - Math.min(...w)) * k.gewicht]); else gleich++;
        }
      }
      const ord = L => L.sort((x, y) => y[1] - x[1]).map(x => x[0]);
      const offen = sp.kriterien.filter(k => !bekannt(k)).length;
      const karten = spalten.map((t, i) => `<div class="scard bt-karte"><p class="kicker">${B && i === 0 ? 'Bestand' : `Angebot ${B ? i : i + 1}`}</p><h3>${esc(name(t))}</h3><p class="vmute">${esc(t.produkt)}</p><p><b class="bt-score">${t.bewertung.score ?? '–'}</b> von 100 ${klasse(t)}</p><p class="meta">Rang ${t.rang ?? '–'} von ${t.rang_von} · Bedingungen Stand ${esc(t.quelle.stand)}</p>${t.bewertung.mindest_verfehlt.length ? `<p class="meta bt-warn">Mindeststandard verfehlt: ${esc(t.bewertung.mindest_verfehlt.join(', '))}</p>` : ''}</div>`).join('');
      const gruppen = `<div class="vtab-wrap"><table class="vtab avb-vgl bt-vgl"><thead><tr><th scope="col">Bereich</th>${spalten.map(kopfT).join('')}</tr></thead><tbody>
${sp.gruppen.map(g => `<tr><th scope="row">${esc(g.name)}<span>Anteil ${g.anteil} %</span></th>${spalten.map(t => { const p = t.bewertung.gruppen[g.id]; return `<td class="${ton(p)}"><b>${p ?? 'offen'}</b> Punkte</td>`; }).join('')}</tr>`).join('\n')}</tbody></table></div>`;
      out.innerHTML = `<article class="bt-blatt">
<header class="bt-blattkopf"><p class="kicker">Kundenblatt · AVB-Check ${esc(sp.name)}</p><h2>${B ? `Ihr Tarif im Vergleich` : `Ihre Angebote im Vergleich`}</h2><p class="bt-kopf" id="bt-kopf"></p></header>
<div class="bt-karten">${karten}</div>
<h3>Die Bereiche der Bedingungen</h3>${gruppen}
${B ? `<h3>Das gewinnen Sie mit dem Angebot dazu <span class="vmute">(${plus.length} Kriterien)</span></h3>
${tabelle(ord(plus), 'Kein Kriterium ist in den Angeboten besser geregelt als im Bestand.')}
<h3>Hier ist Ihr bisheriger Tarif besser <span class="vmute">(${minus.length} Kriterien)</span></h3>
${tabelle(ord(minus), 'In keinem Kriterium ist der Bestand besser als die Angebote.')}`
  : `<h3>Hier unterscheiden sich die Angebote <span class="vmute">(${unterschiede.length} Kriterien)</span></h3>${tabelle(ord(unterschiede), 'Die Angebote regeln alle erfassten Kriterien gleich gut.')}`}
<p class="meta">${gleich} weitere Kriterien sind in allen gewählten Tarifen gleich gut geregelt${offen ? `, ${offen} sind noch nicht in allen Tarifen erfasst` : ''}. Grün: Regelung nahe der besten im Markt, gelb: mittel, rot: deutlich schwächer oder nicht versichert. Alle Werte mit Fundstelle in den Bedingungen; die Tarifseiten verlinken das Originaldokument.</p>
<p class="meta">Quelle: AVB-Check von Versicherungs News Kompakt, versicherungs-news-kompakt.de/avb/${esc(sp.id)}/ · Datenstand ${esc(db.kennzahlen.stand)}</p>
</article>`;
      kopfzeile();
    }
    formular();
  }).catch(() => { wahl.innerHTML = '<p>Die Daten konnten nicht geladen werden. Bitte die Seite neu laden.</p>'; });
})();
