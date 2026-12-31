// Lage im Markt und Hebel bis zur nächsten Klasse, gerechnet mit denselben Punkten wie der VNK-Bedingungsscore.
export const median = L => { const s = [...L].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

// Unterschiedlicher Punktestand → Score ohne Rundung. Muss zu bewerte() in build-avb.mjs passen (wird in build-benchmark.mjs geprüft).
export function rohscore(sp, punkte) {
  let total = 0, anteil = 0;
  for (const g of sp.gruppen) {
    let gs = 0, ge = 0;
    for (const k of sp.kriterien) if (k.gruppe === g.id && punkte[k.id] != null) { gs += k.gewicht * punkte[k.id]; ge += k.gewicht; }
    if (ge) { total += g.anteil * gs / ge; anteil += g.anteil; }
  }
  return anteil ? total / anteil : null;
}

// Regelungen mit dem größten Gewinn, wenn sie auf die beste Regelung im Markt verbessert würden.
export function hebel(sp, t) {
  const P = t.bewertung.punkte, start = rohscore(sp, P);
  return sp.kriterien.filter(k => P[k.id] != null && P[k.id] < 100)
    .map(k => ({ k, plus: rohscore(sp, { ...P, [k.id]: 100 }) - start })).sort((a, b) => b.plus - a.plus);
}
// Kürzester Weg zur nächsten Klasse: erst die Mindeststandards, dann die größten Hebel.
export function weg(sp, t) {
  const b = t.bewertung; if (b.vorlaeufig || b.klasse === sp.klassen[0].name) return null;
  const i = sp.klassen.findIndex(c => c.name === b.klasse), ziel = sp.klassen[i - 1], fehlt = new Set(b.mindest_verfehlt), H = hebel(sp, t), P = { ...b.punkte }, schritte = [];
  const nimm = k => { schritte.push(k.id); P[k.id] = 100; };
  // „Solide“ ist die Obergrenze, solange ein Mindeststandard fehlt.
  if (ziel.ab >= 65) for (const { k } of H) if (k.mindest && fehlt.has(k.mindest.text)) nimm(k);
  for (const { k } of H) { if (Math.round(rohscore(sp, P)) >= ziel.ab) break; if (!schritte.includes(k.id)) nimm(k); }
  return { ziel: ziel.name, ab: ziel.ab, schritte, reicht: Math.round(rohscore(sp, P)) >= ziel.ab };
}
