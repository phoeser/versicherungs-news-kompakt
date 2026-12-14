"""Liest die BaFin-Rohdaten (rohdaten/bafin/*.xlsx) in einfache Python-Strukturen.

Wird von tools/import-bafin.py genutzt. Alle Beträge werden in Mio. EUR umgerechnet.
"""
import re
import openpyxl

ROH = 'rohdaten/bafin/'
DATEIEN = {
    2025: {
        'allg': 'dl_st_25_erstvu_allg_stat_daten_va.xlsx',
        'lv': 'dl_st_25_erstvu_lebensversicherung_va.xlsx',
        'kv': 'dl_st_25_erstvu_kv_va.xlsx',
        'su': 'dl_st_25_erstvu_schaden_unfallvers_va.xlsx',
        'pk': 'dl_st_25_erstvu_pk_va.xlsx',
        'pf': 'dl_st_25_erstvu_pf_va.xlsx',
        'beschwerden': 'dl_st_2025_beschwerde.xlsx',
    },
    2024: {
        'allg': 'dl_st_24_erstvu_gesamt_va.xlsx',
        'lv': 'dl_st_24_erstvu_lv_va.xlsx',
        'kv': 'dl_st_24_erstvu_kv_va.xlsx',
        'su': 'dl_st_24_erstvu_suv_va.xlsx',
        'pk': 'dl_st_24_erstvu_pk_va.xlsx',
        'pf': 'dl_st_24_erstvu_pf_va.xlsx',
        'beschwerden': 'dl_st_2024_beschwerde.xlsx',
    },
}

for _j, _g in ((2023, 'gesamt'), (2022, 'gesamttabelle'), (2021, 'gesamttabelle')):
    _y = str(_j)[2:]
    DATEIEN[_j] = {'allg': f'dl_st_{_y}_erstvu_{_g}_va.xlsx', 'lv': f'dl_st_{_y}_erstvu_lv_va.xlsx', 'kv': f'dl_st_{_y}_erstvu_kv_va.xlsx',
                   'su': f'dl_st_{_y}_erstvu_suv_va.xlsx', 'pk': f'dl_st_{_y}_erstvu_pk_va.xlsx', 'pf': f'dl_st_{_y}_erstvu_pf_va.xlsx'}

TYPEN = {
    'a': 'leben', 'b': 'pensionskasse', 'c': 'pensionsfonds', 'd': 'sterbekasse',
    'e': 'kranken', 'f': 'schaden_unfall', 'g': 'rueck',
}


def zahl(v):
    """BaFin-Zelle -> float oder None ('-', '***', '(V) 74.929' usw.)."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if s in ('', '-', '–', '***', 'k.A.', 'k. A.', '.'):
        return None
    s = s.replace('(V)', '').strip()
    # deutsche Tausenderpunkte (z. B. 74.929) nur, wenn es eindeutig Tausender sind
    if re.fullmatch(r'-?\d{1,3}(\.\d{3})+', s):
        s = s.replace('.', '')
    s = s.replace(',', '.')
    try:
        return float(s)
    except ValueError:
        return None


def blatt(datei, name):
    wb = openpyxl.load_workbook(ROH + datei, read_only=True, data_only=True)
    return [list(r) for r in wb[name].iter_rows(values_only=True)]


def verzeichnis(jahr):
    """Tabellen 010 (Bundesaufsicht mit Geschäft), 011 (ohne Geschäft), 012 (Landesaufsicht)."""
    out = []
    for tab, aufsicht, aktiv in (('010', 'bund', True), ('011', 'bund', False), ('012', 'land', True)):
        typ = None
        for r in blatt(DATEIEN[jahr]['allg'], tab):
            r = (r + [None] * 8)[:8]
            t = str(r[1] or '').strip()
            m = re.match(r'^([a-g])\)', t)
            if m:
                typ = TYPEN[m.group(1)]
                continue
            if typ and isinstance(r[0], (int, float)) and t:
                out.append({
                    'bafin_name': re.sub(r'\s+', ' ', t),
                    'typ': typ, 'aufsicht': aufsicht, 'geschaeftstaetig': aktiv,
                    'rechtsform': str(r[2] or '').strip(), 'ort': str(r[3] or '').strip(),
                    'land': str(r[4] or '').strip(),
                    'verd_bbe': (zahl(r[5]) / 1000) if zahl(r[5]) is not None else None,
                    'geb_bbe': (zahl(r[6]) / 1000) if zahl(r[6]) is not None else None,
                    'vermerk': 'vorläufig' if '(V)' in str(r[5] or '') else None,
                })
    return out


def kennzahlen(datei, name, spalten, faktor):
    """Rangtabellen 'Ausgewählte Kennzahlen'. spalten: Liste (schluessel, ist_betrag)."""
    rows = blatt(datei, name)
    out = {}
    for r in rows:
        if r and len(r) > 1 and str(r[1] or '').strip() == 'Branche':
            r = [0] + list(r[1:])
            nm = '__branche__'
            werte = {}
            for i, (key, betrag) in enumerate(spalten):
                v = zahl(r[2 + i] if 2 + i < len(r) else None)
                if v is not None and betrag:
                    v = round(v * faktor, 3)
                werte[key] = v
            out[nm] = werte
            continue
        if not r or not isinstance(r[0], (int, float)) or not r[1] or str(r[1]).strip().isdigit():
            continue
        nm = re.sub(r'\s+\d$', '', re.sub(r'\s+', ' ', str(r[1]).strip()))
        werte = {}
        for i, (key, betrag) in enumerate(spalten):
            v = zahl(r[2 + i] if 2 + i < len(r) else None)
            if v is not None and betrag:
                v = round(v * faktor, 3)
            werte[key] = v
        werte['rang'] = int(r[0])
        out[nm] = werte
    return out


LV = [('verd_bbe', 1), ('bestand_vs', 1), ('neugeschaeft_vs', 1), ('stornoquote', 0),
      ('kapitalanlagen', 1), ('lfd_verzinsung', 0), ('nettoverzinsung', 0),
      ('abschlusskostenquote', 0), ('verwaltungskostenquote', 0), ('rfb_zufuehrungsquote', 0),
      ('jahresergebnis_quote', 0)]
KV = [('verd_bbe', 1), ('versicherte_personen', 0), ('kapitalanlagen', 1), ('lfd_verzinsung', 0),
      ('nettoverzinsung', 0), ('rfb_entnahmequote', 0), ('leistungsquote', 0),
      ('bre_erfolgsunabhaengig', 0), ('bre_erfolgsabhaengig', 0), ('abschlusskostenquote', 0),
      ('verwaltungskostenquote', 0), ('jahresergebnis_quote', 0)]
SU = [('verd_bbe', 1), ('verd_nbe', 1), ('schadenquote_brutto', 0), ('schadenquote_netto', 0),
      ('schadenrueckstellungsquote_brutto', 0), ('schadenrueckstellungsquote_netto', 0),
      ('kostenquote_brutto', 0), ('kostenquote_netto', 0), ('vt_ergebnis_vor_schwr', 0),
      ('vt_ergebnis_nach_schwr', 0), ('kapitalanlagen', 1), ('lfd_verzinsung', 0),
      ('nettoverzinsung', 0), ('jahresergebnis_quote', 0)]
SU_ZWEIG = [('verd_bbe', 1), ('verd_nbe', 1), ('schadenquote_brutto', 0), ('kostenquote_brutto', 0),
            ('bruttoergebnis', 0), ('rv_saldo', 0), ('nettoergebnis', 0), ('vt_ergebnis_vor_schwr', 0),
            ('vt_ergebnis_nach_schwr', 0), ('schadenrueckstellungsquote_brutto', 0),
            ('schwankungsrueckstellungsquote', 0), ('vertraege_tsd', 0)]
PK = [('bilanzsumme', 1), ('verd_bbe', 1), ('rfb_beitraege', 1), ('anwaerter', 0), ('rentner', 0),
      ('kapitalanlagen', 1), ('lfd_verzinsung', 0), ('nettoverzinsung', 0),
      ('abschlusskostenquote', 0), ('verwaltungskostenquote', 0), ('ueberschuss_quote', 0)]
PF = [('bilanzsumme', 1), ('verd_bbe', 1), ('rfb_beitraege', 1), ('anwaerter', 0), ('rentner', 0),
      ('kapitalanlagen', 1), ('lfd_verzinsung', 0), ('nettoverzinsung', 0),
      ('kapitalanlagen_arbeitnehmer', 1), ('lfd_verzinsung_arbeitnehmer', 0),
      ('nettoverzinsung_arbeitnehmer', 0), ('abschlusskostenquote', 0),
      ('verwaltungskostenquote', 0), ('bre_quote', 0), ('jahresergebnis_quote', 0)]

SU_ZWEIGE = {
    '5610': 'unfall_kranken', '5611': 'unfall', '5612': 'kranken_su', '5620': 'haftpflicht',
    '5631': 'kfz_haftpflicht', '5632': 'kfz_sonstige', '5640': 'feuer_sach', '5641': 'feuer',
    '5642': 'hausrat', '5643': 'wohngebaeude', '5644': 'sonstige_sach', '5650': 'transport_luftfahrt',
    '5660': 'kredit_kaution', '5670': 'rechtsschutz', '5680': 'beistand', '5690': 'sonstige',
}


def alle_kennzahlen(jahr):
    d = DATEIEN[jahr]
    out = {
        'leben': kennzahlen(d['lv'], '160', LV, 1),
        'kranken': kennzahlen(d['kv'], '460', KV, 0.001),
        'schaden_unfall': kennzahlen(d['su'], '560', SU, 1),
        'pensionskasse': kennzahlen(d['pk'], '260', PK, 0.001),
        'pensionsfonds': kennzahlen(d['pf'], '760', PF, 0.001),
        'zweige': {k: kennzahlen(d['su'], tab, SU_ZWEIG, 1) for tab, k in SU_ZWEIGE.items()},
    }
    return out


def beschwerden(jahr):
    wb = openpyxl.load_workbook(ROH + DATEIEN[jahr]['beschwerden'], read_only=True, data_only=True)
    out = {}
    for ws in wb.worksheets:
        sparte = ws.title.replace('Beschw_', '').strip().lower()
        for r in ws.iter_rows(values_only=True):
            r = list(r) + [None] * 4
            nr = r[0]
            if nr is None or not str(nr).strip().isdigit() or not r[1]:
                continue
            if sparte == 'eu ewr':
                out.setdefault(sparte, []).append({'nr': int(nr), 'name': str(r[1]).strip(), 'beschwerden': zahl(r[2])})
            else:
                out.setdefault(sparte, []).append({'nr': int(nr), 'name': re.sub(r'\s+', ' ', str(r[1]).strip()),
                                                   'bestand': zahl(r[2]), 'beschwerden': zahl(r[3])})
    return out
