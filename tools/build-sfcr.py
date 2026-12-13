#!/usr/bin/env python3
"""Baut daten/sfcr.json aus rohdaten/sfcr/sfcr_2025.tsv.

Spalten (Tab-getrennt): id, quote (%), eigenmittel (TEUR), scr (TEUR), url, titel (mit '=' davor wörtlich übernommen, z. B. für Kennzahlenseiten), datum (optional), quote_ohne_va (optional), quote_ohne_massnahmen (optional: ohne VA und ohne Übergangsmaßnahmen).
Jede Zeile stammt aus dem SFCR-Bericht (Stichtag 31.12.2025) des Unternehmens selbst.
Leere Felder bleiben leer: keine Zahl ohne Quelle.
"""
import json, sys
werte, fehler = {}, []
ids = {g['id'] for g in json.load(open('daten/gesellschaften.json'))['gesellschaften']}
for n, z in enumerate(open('rohdaten/sfcr/sfcr_2025.tsv', encoding='utf-8'), 1):
    z = z.rstrip('\n')
    if not z.strip() or z.startswith('#'):
        continue
    f = (z.split('\t') + [''] * 9)[:9]
    gid, q, em, scr, url, titel, datum, ohne_va, ohne_alle = [x.strip() for x in f]
    if gid not in ids:
        fehler.append(f'Zeile {n}: unbekannte id {gid}')
        continue
    e = {'quote': float(q), 'jahr': 2025, 'stichtag': '2025-12-31'}
    if em and scr:
        e['eigenmittel'] = round(int(em) / 1000, 1)
        e['scr'] = round(int(scr) / 1000, 1)
        rech = int(em) / int(scr) * 100
        if abs(rech - float(q)) > 1.5:
            fehler.append(f'Zeile {n}: {gid} Quote {q} passt nicht zu Eigenmittel/SCR = {rech:.1f}')
    if ohne_va:
        e['quote_ohne_va'] = float(ohne_va)
    if ohne_alle:
        e['quote_ohne_massnahmen'] = float(ohne_alle)
    e['quelle'] = {'titel': titel[1:] if titel.startswith('=') else f'{titel}: Bericht über Solvabilität und Finanzlage (SFCR) 2025', 'url': url, 'datum': datum or '2026-04'}
    werte[gid] = e
json.dump({'stand': '2026-12-13', 'hinweis': 'Solvenzquote = anrechnungsfähige Eigenmittel / Solvenzkapitalanforderung (SCR) laut SFCR des Unternehmens, Stichtag 31.12.2025. Eigenmittel und SCR in Mio. Euro.', 'werte': werte},
          open('daten/sfcr.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(werte), 'SFCR-Werte geschrieben')
for x in fehler:
    print('WARNUNG', x)
sys.exit(1 if any('unbekannte' in x for x in fehler) else 0)
