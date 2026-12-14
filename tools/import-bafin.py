"""Erzeugt daten/gesellschaften.json aus den BaFin-Rohdaten (rohdaten/bafin).

Aufruf: python3 tools/import-bafin.py
Danach: node tools/build-versicherer.mjs

Regel der Datenbank: keine Zahl ohne Quelle und Jahr. Jede Kennzahl hier stammt aus der
genannten BaFin-Tabelle; Combined Ratio und Beschwerdequote sind daraus berechnet und so gekennzeichnet.
SFCR-Werte (Solvenzquote) kommen aus daten/sfcr.json und werden nur übernommen, wenn dort eine Quelle steht.
"""
import json, re, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
import bafin_lesen as B

JAHRE = [2025, 2024]
ZR_JAHRE = [2021, 2022, 2023, 2024, 2025]  # Zeitreihe
ZR_KZ = {
    'alle': ['kapitalanlagen', 'nettoverzinsung'],
    'schaden_unfall': ['combined_ratio_brutto', 'schadenquote_brutto', 'kostenquote_brutto'],
    'leben': ['stornoquote', 'abschlusskostenquote', 'verwaltungskostenquote', 'neugeschaeft_vs', 'bestand_vs'],
    'kranken': ['versicherte_personen', 'abschlusskostenquote', 'verwaltungskostenquote', 'leistungsquote'],
    'pensionskasse': ['bilanzsumme', 'anwaerter', 'rentner'], 'pensionsfonds': ['bilanzsumme', 'anwaerter', 'rentner'],
}
ZR_ZWEIGE = ['kfz_haftpflicht', 'kfz_sonstige', 'haftpflicht', 'unfall', 'wohngebaeude', 'hausrat', 'rechtsschutz']
QUELLEN = {
    'st2025': {'titel': 'BaFin: Statistik der BaFin – Erstversicherungsunternehmen 2025 (Tabellenteil)', 'url': 'https://www.bafin.de/DE/die-bafin/publikationen-daten/statistiken/erstversicherung/erstversicherung_node.html', 'datum': '2026-11-26', 'hinweis': 'Vorläufige Werte; die BaFin korrigiert einzelne XBRL-Meldungen noch.'},
    'st2024': {'titel': 'BaFin: Statistik der BaFin – Erstversicherungsunternehmen 2024 (Tabellenteil)', 'url': 'https://www.bafin.de/DE/die-bafin/publikationen-daten/statistiken/erstversicherung/erstversicherung_node.html', 'datum': '2025-11-17'},
    **{f'st{j}': {'titel': f'BaFin: Statistik der BaFin – Erstversicherungsunternehmen {j} (Tabellenteil)', 'url': 'https://www.bafin.de/DE/die-bafin/publikationen-daten/statistiken/erstversicherung/erstversicherung_node.html', 'datum': None} for j in (2021, 2022, 2023)},
    'bs2025': {'titel': 'BaFin: Beschwerdestatistik 2025 (Beschwerden 2025, Bestand 31.12.2024)', 'url': 'https://www.bafin.de/DE/die-bafin/publikationen-daten/statistiken/beschwerdestatistik/2025/2025_node.html', 'datum': '2026-05-12'},
    'bs2024': {'titel': 'BaFin: Beschwerdestatistik 2024 (Beschwerden 2024, Bestand 31.12.2023)', 'url': 'https://www.bafin.de/DE/die-bafin/publikationen-daten/statistiken/beschwerdestatistik/beschwerdestatistik_node.html', 'datum': '2025'},
}

TYPEN = {
    'leben': 'Lebensversicherer', 'kranken': 'Krankenversicherer', 'schaden_unfall': 'Schaden- und Unfallversicherer',
    'rueck': 'Rückversicherer', 'pensionskasse': 'Pensionskasse', 'pensionsfonds': 'Pensionsfonds', 'sterbekasse': 'Sterbekasse',
}
ZWEIGE = {
    'kfz_haftpflicht': 'Kfz-Haftpflicht', 'kfz_sonstige': 'Kfz-Kasko (sonstige Kraftfahrt)', 'haftpflicht': 'Allgemeine Haftpflicht',
    'unfall': 'Unfall', 'wohngebaeude': 'Verbundene Wohngebäude', 'hausrat': 'Verbundene Hausrat', 'feuer': 'Feuer',
    'sonstige_sach': 'Sonstige Sach', 'feuer_sach': 'Feuer- und Sach gesamt', 'rechtsschutz': 'Rechtsschutz',
    'transport_luftfahrt': 'Transport und Luftfahrt', 'kredit_kaution': 'Kredit und Kaution', 'beistand': 'Beistandsleistung (Schutzbrief)',
    'kranken_su': 'Krankenversicherung (bei Schaden-/Unfallversicherern)', 'unfall_kranken': 'Unfall und Kranken gesamt', 'sonstige': 'Sonstige Versicherungen',
}
ZWEIG_TABELLE = {v: k for k, v in B.SU_ZWEIGE.items()}
BESCHWERDE_SPARTEN = {'leben': 'Leben', 'kranken': 'Kranken', 'haftpflicht': 'Allgemeine Haftpflicht', 'kfz': 'Kfz',
                      'gebäude': 'Wohngebäude', 'hausrat': 'Hausrat', 'unfall': 'Unfall', 'rechtschutz': 'Rechtsschutz'}

# Konzernzugehörigkeit (Gruppen-IDs aus daten/versicherer.json). Nur eindeutige Fälle.
GRUPPEN = [
    ('r-und-v', r'^R\+V |^KRAVAG|^CONDOR'),
    ('debeka', r'^DEBEKA'),
    ('axa-deutschland', r'^AXA|^DBV'),
    ('huk-coburg', r'^HUK|^VRK'),
    ('versicherungskammer', r'^VERSICHERUNGSK\.BAYERN|^VERSK\. BAYERN|^BAYERN-VERS\.|^BAYERISCHE BEAMTEN K|^UNION KRANKEN|^UNION REISE|^BAYER\.L-BRAND|^BAYER\.VERS\.VERB|^FEUERSOZIET|^SAARLAND'),
    ('vgh', r'^VGH|^PROV\. LEBEN HANNOVER|^PROVINZIAL KRANKEN'),
    ('provinzial', r'^PROVINZIAL VERSICHERUNG|^PROVINZIAL LEBEN|^PROV\.NORD|^PROV\. HOLD|^LIPPISCHE LANDESBRAND|^HAMB\. FEUERKASSE|^S DIREKTVERSICHERUNG'),
    ('signal-iduna', r'^SIGNAL IDUNA|^ADLER VERS|^DEURAG|^PVAG'),
    ('zurich-deutschland', r'^ZURICH|^DA DEUTSCHE ALLG|^ZIE AG'),
    ('devk', r'^DEVK'),
    ('lvm', r'^LVM'),
    ('continentale', r'^CONTINENTALE|^EUROPA (LEBEN|VERSICHERUNG)|^MANNHEIMER'),
    ('sv-sparkassenversicherung', r'^SV SPARK|^SV SPARKASSENVERS'),
    ('barmeniagothaer', r'^BARMENIA|^GOTHAER'),
    ('allianz-deutschland', r'^ALLIANZ'),
    ('generali-deutschland', r'^GENERALI|^COSMOS|^DIALOG|^ADVOCARD|^ENVIVAS'),
    ('ergo-deutschland', r'^ERGO|^DKV|^D\.A\.S\.|^VICTORIA'),
    ('ww', r'^WÜRTT\. (LEBEN|VERS\.|KRANKEN)|^WÜSTENROT & WÜRTTEMB'),
    ('hansemerkur', r'^HANSEMERKUR'),
    ('vhv', r'^VHV|^HANNOVERSCHE LV'),
    ('alh', r'^ALTE LEIPZIGER|^HALLESCHE'),
    ('arag', r'^ARAG'),
    ('nuernberger', r'^NÜRNBG\.'),
    ('hdi-deutschland', r'^HDI |^TARGO|^NEUE LEBEN|^TALANX|^LIFESTYLE'),
]

ABK = [
    (r'LEBENSVERS\.', 'Lebensversicherung'), (r'KRANKENVERS\.', 'Krankenversicherung'), (r'RÜCKVERSICHER\.|R[üÜ]CKVERS\.', 'Rückversicherung'),
    (r'REISEVERSICHER\.', 'Reiseversicherung'), (r'POLIZEIVERS\.', 'Polizeiversicherung'), (r'FAHRLEHRERVERS\.', 'Fahrlehrerversicherung'),
    (r'GEBÄUDEVERS\.', 'Gebäudeversicherung'), (r'FEUERVERS\.', 'Feuerversicherung'), (r'BRANDVERS\.', 'Brandversicherung'), (r'KOMMUNALVERS\.', 'Kommunalversicherung'),
    (r'PENSIONSVERS\.', 'Pensionsversicherung'), (r'STEUERBERATERVERS\.', 'Steuerberaterversicherung'), (r'LANDESBRANDK\.', 'Landesbrandkasse'), (r'BRANDK\.', 'Brandkasse'),
    (r'PENSIONSK\.', 'Pensionskasse'), (r'VERSORGUNGSK\.', 'Versorgungskasse'), (r'RÜCKDECKUNGSK\.', 'Rückdeckungskasse'), (r'PENSIONSF\.', 'Pensionsfonds'),
    (r'STERBEGELDV\.', 'Sterbegeldverein'), (r'VERS\.V\.', 'Versicherungsverein'), (r'SACH\.AG', 'Sach AG'), (r'\bRÜCK\.', 'Rück'),
    (r'\bVERSICHER\.|\bVERSICH\.', 'Versicherung'), (r'\bVERS\.', 'Versicherung'), (r'\bALLG\.', 'Allgemeine'), (r'\bDT\.', 'Deutsche'), (r'\bDTSCH\.', 'Deutscher'),
    (r'\bNÜRNBG\.', 'Nürnberger'), (r'\bWÜRTT\.', 'Württembergische'), (r'\bÖFF\.', 'Öffentliche'), (r'\bMÜNCHEN\.', 'Münchener'),
    (r'\bHAMB\.', 'Hamburger'), (r'\bBAYER\.', 'Bayerische'), (r'\bBAD\.', 'Badische'), (r'\bPROV\.', 'Provinzial'),
    (r'\bMECKLENBURG\.', 'Mecklenburgische'), (r'\bSPARK\.', 'Sparkassen'), (r'\bGEMEINN\.', 'Gemeinnützige'), (r'\bHANNOV\.', 'Hannoversche'),
    (r'\bFRANKF\.', 'Frankfurter'), (r'\bNORDDT\.', 'Norddeutsche'), (r'\bZENTR\.', 'Zentrale'), (r'\bDACHDECKERHANDW\.', 'Dachdeckerhandwerk'),
    (r'\bOLDENBG\.', 'Oldenburgische'), (r'\bVER\.', 'Vereinigte'), (r'\bINTERNAT\.', 'International'), (r'\bINS\.', 'Insurance'),
    (r'\bKRA\.', 'Kranken'), (r'\bASSEKUR\.', 'Assekuranz'), (r'\bLOHNFORTZ\.KAS(SE|\.)', 'Lohnfortzahlungskasse'), (r'\bGENOSSENSCHAFTS\.', 'Genossenschaften'),
    (r'\bVK\b', 'Versorgungskasse'), (r'\bZVK\b', 'Zusatzversorgungskasse'), (r'\bSTK\b', 'Sterbekasse'),
]
GROSS = {'R+V', 'HUK-COBURG', 'HUK-COBURG-LEBEN', 'HUK-COBURG-HOLDING', 'HUK-COBURG-ALLG.', 'HUK24', 'DEVK', 'LVM', 'VHV', 'AXA', 'ERGO', 'DKV',
         'ARAG', 'HDI', 'ADAC', 'WGV', 'WGV-LEBEN', 'WGV-VERSICHERUNG', 'VGH', 'VRK', 'BGV', 'BGV-VERSICHERUNG', 'KRAVAG', 'KRAVAG-ALLGEMEINE',
         'KRAVAG-LOGISTIC', 'KRAVAG-SACH', 'BVV', 'ZVK', 'BASF', 'VBL', 'BD24', 'ÖRAG', 'GVV', 'GVV-KOMMUNALVERS.', 'DFV', 'DMB', 'VPV', 'WWK',
         'MVK', 'OKV', 'PVAG', 'LBN', 'HDNA', 'E+S', 'VÖV', 'ACM', 'LPV', 'SHB', 'NV-VERSICHERUNGEN', 'KS', 'CG', 'ZIE', 'IDEAL', 'INTER', 'BAGO',
         'DARAG', 'EUROPA', 'DEURAG', 'AGILA', 'ALLCURA', 'GVO', 'DOCURA', 'AMBRA', 'TRIAS', 'CONDOR', 'ENTIS', 'TARGO', 'DELVAG', 'GARANTA',
         'NEXIBLE', 'RHION', 'VERTI', 'WERTGARANTIE', 'DA', 'BA', 'BL', 'BY', 'SV', 'NEODIGITAL', 'ADVOCARD', 'FREEYOU', 'REVIUM', 'INCURA', 'METRO', 'RE'}
KLEIN = {'VVAG': 'VVaG', 'AG': 'AG', 'SE': 'SE', 'KV': 'KV', 'LV': 'LV', 'PK': 'PK', 'PF': 'PF', 'aG': 'a.G.', 'i.L.': 'i. L.', 'RS': 'RS',
         '(CH)': '(CH)', 'K': 'K', 'UND': 'und', 'VON': 'von', 'D.': 'd.', '&': '&'}
NAMEN = {  # gut lesbare Namen für Fälle, die die Automatik nicht trifft
    'HUK-COBURG-ALLG. VERS': 'HUK-COBURG Allgemeine Versicherung', 'HUK-COBURG UNTER.': 'HUK-COBURG-Unterstützungskasse',
    'HUK-COBURG RS': 'HUK-COBURG Rechtsschutzversicherung', 'BAYERN-VERS.': 'Bayern-Versicherung Lebensversicherung',
    'ZIE AG': 'Zurich Insurance Europe AG', 'DKV AG': 'DKV Deutsche Krankenversicherung', 'MÜNCHEN. RÜCK': 'Münchener Rück (Munich Re)',
    'ALLIANZ PRIV.KV': 'Allianz Private Krankenversicherung', 'SPARK.-VERS.SACHS.LEB': 'Sparkassen-Versicherung Sachsen Lebensversicherung',
    'SPARK.-VERS.SACHS.ALL': 'Sparkassen-Versicherung Sachsen Allgemeine', 'VERSICHERUNGSK.BAYERN': 'Versicherungskammer Bayern',
    'VERSK. BAYERN K.-RÜCK': 'Versicherungskammer Bayern Konzern-Rückversicherung', 'BAYER.L-BRAND.VERS.AG': 'Bayerische Landesbrandversicherung AG',
    'BAYER.VERS.VERB.AG': 'Bayerischer Versicherungsverband AG', 'VGH LAND.BRAND.HAN.': 'VGH Landschaftliche Brandkasse Hannover',
    'ÖFF. LEBEN SA': 'Öffentliche Lebensversicherung Sachsen-Anhalt', 'ÖFF. FEUER SA': 'Öffentliche Feuerversicherung Sachsen-Anhalt',
    'ÖFF. LEBEN BRAUNSCHW.': 'Öffentliche Lebensversicherung Braunschweig', 'ÖFF. SACH. BRAUNSCHW.': 'Öffentliche Sachversicherung Braunschweig',
    'VER.POSTVERS.': 'Vereinigte Postversicherung', 'SV SPARK.VERSICHER.': 'SV SparkassenVersicherung Gebäudeversicherung',
    'SV SPARKASSENVERS.': 'SV SparkassenVersicherung Lebensversicherung', 'SV SPARKASSENVERSICH.': 'SV SparkassenVersicherung Holding',
    'PROV. HOLD.': 'Provinzial Holding', 'R+V VERS.': 'R+V Versicherung AG', 'GENERALI DEUTSCHL.': 'Generali Deutschland AG',
    'WÜSTENROT & WÜRTTEMB.': 'Wüstenrot & Württembergische AG', 'DT. RÜCKVERSICHERUNG': 'Deutsche Rückversicherung',
    'VERS.DT.EISENBAHNEN': 'Versicherer im Raum der Bahn (VDEB)', 'DEVK DT. EISENBAHN LV': 'DEVK Deutsche Eisenbahn Versicherung Lebensversicherungsverein',
    'DEVK DT. EISENB. SACH': 'DEVK Deutsche Eisenbahn Versicherung Sach- und HUK', 'NÜRNBG. BEAMTEN ALLG.': 'Nürnberger Beamten Allgemeine Versicherung',
    'GOTHAER VERS.BANK': 'Gothaer Versicherungsbank VVaG', 'CONTINENTALE SACHVERS.': 'Continentale Sachversicherung',
    'ZURICH DTSCH. HEROLD': 'Zurich Deutscher Herold Lebensversicherung', 'DT. ÄRZTEVERSICHERUNG': 'Deutsche Ärzteversicherung',
    'LAEISZ, F. VERS.': 'F. Laeisz Versicherung', 'SCHUTZV. DT. RHEDER': 'Schutzverein Deutscher Rheder', 'HAMB. BEAMTEN-FEUERK.': 'Hamburger Beamten-Feuerkasse',
    'HAMB. LEHRER-FEUERK.': 'Hamburger Lehrer-Feuerkasse', 'LEHRER-FEUER SCHL.-H.': 'Lehrer-Feuerkasse Schleswig-Holstein',
    'MÜNCHEN.VEREIN KV': 'Münchener Verein Krankenversicherung', 'BAYERISCHE BEAMTEN K': 'Bayerische Beamtenkrankenkasse',
    'AUGENOPTIKER AUSGLCH.': 'Augenoptiker Ausgleichskasse', 'LOHNFORTZ.KASSE LEER': 'Lohnfortzahlungskasse Leer',
    'MECKLENBURGISCHE KRA.': 'Mecklenburgische Krankenversicherung', 'DOLLERUP.FREIE BRANDG': 'Dolleruper Freie Brandgilde',
    'BAD. BEAMTENBANK': 'Badische Beamtenbank', 'BAD. GEMEINDE-VERS.': 'Badische Gemeinde-Versicherungs-Verband',
    'WÜRTT. GEMEINDE-VERS.': 'Württembergische Gemeinde-Versicherung (WGV)', 'DA DEUTSCHE ALLG.VER.': 'DA Deutsche Allgemeine Versicherung',
    'DFV DEUTSCHE FAM.VERS': 'DFV Deutsche Familienversicherung', 'OKV - OSTDT. KOMMUNAL': 'OKV Ostdeutsche Kommunalversicherung',
    'GGG KFZ REPARATURVERS': 'GGG Kfz-Reparaturversicherung', 'VER. TIERVERS.': 'Vereinigte Tierversicherung', 'VER. SCHIFF HANNOVER': 'Vereinigte Schiffs-Versicherung Hannover',
    'PENSIONS-SICHERUNGS-V': 'Pensions-Sicherungs-Verein (PSVaG)', 'NEUE LEBEN LEBENSVERS': 'neue leben Lebensversicherung',
    'HDI HAFTPFLICHTV.': 'HDI Haftpflichtverband der Deutschen Industrie', 'R+V LEBEN': 'R+V Lebensversicherung a.G.', 'R+V LEBENSVERS. AG': 'R+V Lebensversicherung AG',
    'SIGNAL IDUNA LV': 'SIGNAL IDUNA Lebensversicherung a.G.', 'SIGNAL IDUNA LEBEN AG': 'SIGNAL IDUNA Lebensversicherung AG',
    'HANSEMERKUR KV AG': 'HanseMerkur Krankenversicherung AG', 'HANSEMERKUR KV aG': 'HanseMerkur Krankenversicherung a.G.',
    'ALTE OLDENBURGER AG': 'Alte Oldenburger Krankenversicherung AG', 'ALTE OLDENBURGER VVAG': 'Alte Oldenburger Krankenversicherung VVaG',
    'BY BAYERISCHE LEBEN': 'BY die Bayerische Lebensversicherung VVaG', 'BL DIE BAYERISCHE LEBEN': 'die Bayerische Lebensversicherung AG',
    'BA DIE BAYERISCHE ALLGEMEINE': 'die Bayerische Allgemeine Versicherung', 'VRK SACH.AG': 'VRK Sachversicherung AG', 'VRK LV': 'VRK Lebensversicherung',
    'VRK': 'VRK Versicherungsverein auf Gegenseitigkeit im Raum der Kirchen', 'VRK KV AG': 'VRK Krankenversicherung AG', 'GVV-KOMMUNALVERS.': 'GVV Kommunalversicherung VVaG',
    'GOTHAER VERS.BANK VK': 'Gothaer Versicherungsbank Versorgungskasse', 'GVV DIREKT': 'GVV Direktversicherung', 'AHV VVAG': 'AHV VVaG',
    'ALLIANZ VK': 'Allianz Versorgungskasse', 'ERGO PK': 'ERGO Pensionskasse', 'PK VHV': 'Pensionskasse der VHV', 'GE.BE.IN VERSICH.': 'GE·BE·IN Versicherungen',
    'ZUSATZV.F.A.I.D.L.U.F': 'Zusatzversorgungskasse für Arbeitnehmer in der Land- und Forstwirtschaft', 'HINTERB.D.HEILBERUFE': 'Hinterbliebenenkasse der Heilberufe',
    'STK.EVANG.FREIK.VVAG': 'Sterbekasse Evangelischer Freikirchen VVaG', 'RENTENZ.N-ERGIE': 'Rentenzuschusskasse N-ERGIE', 'VORSORGEK.COMMERZBANK': 'Vorsorgekasse der Commerzbank',
    'PK D.VEREIN.HAGELVER.': 'Pensionskasse der Vereinigten Hagelversicherung', 'RECHTSANW./NOTARE PK': 'Pensionskasse der Rechtsanwälte und Notare',
    'DEUTSCHE BROT-U.BACKW. ZVK': 'Zusatzversorgungskasse des Deutschen Brot- und Backwarengewerbes', 'STK SOZIALV.LVA RHEIN': 'Sterbekasse der Sozialversicherung LVA Rheinprovinz',
    'HELVETIA SCHW.VERS PK': 'Pensionskasse der Helvetia Schweizerische Versicherung', 'PK GENOSSENSCHAFTS.': 'Pensionskasse der Genossenschaften', 'HVB TRUST PENSIONSF.': 'HVB Trust Pensionsfonds',
    'SOLIDAR STERBEGELDV.': 'Solidar Sterbegeldverein', 'VERSORGUNGSAUSGL.PK': 'Versorgungsausgleichskasse', 'PRO BAV PENS. AG': 'Pro bAV Pensionskasse AG',
    'VHV': 'VHV Vereinigte Hannoversche Versicherung a.G.', 'VBL': 'VBL Versorgungsanstalt des Bundes und der Länder', 'BAGO': 'BAGO (Bausparkassen-Rückversicherung)',
}


def schoen(n):
    if n in NAMEN:
        return NAMEN[n]
    s = n
    for a, b in ABK:
        s = re.sub(a, b + ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    out = []
    for w in s.split(' '):
        if w in GROSS or w.rstrip('.') in GROSS:
            out.append(w)
        elif w in KLEIN:
            out.append(KLEIN[w])
        elif w.isupper() and len(w) <= 3:
            out.append(w)
        elif w.isupper() and len(w) > 1:
            out.append('-'.join(p[:1] + p[1:].lower() for p in w.split('-')))
        else:
            out.append(w)
    return ' '.join(out).replace('Hansemerkur', 'HanseMerkur').replace('Signal Iduna', 'SIGNAL IDUNA').replace('Nv-Versicherungen', 'NV-Versicherungen')


def slug(s):
    s = s.replace('+', ' und ').replace('&', ' und ').replace('ß', 'ss')
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def schluessel(n):
    """Name ohne Zusätze, um Gesellschaften über die Jahre und Tabellen hinweg zuzuordnen."""
    s = n.upper().replace('Ü', 'U').replace('Ö', 'O').replace('Ä', 'A')
    s = re.sub(r'\bI\.L\.', '', s)
    s = re.sub(r'\b(AG|SE|VVAG|AKTIENGESELLSCHAFT)\b', '', s)
    return re.sub(r'[^A-Z0-9+]', '', s)


def zusatz(w):
    """Berechnete Kennzahlen je Sparte: Combined Ratio und Durchschnittsbeitrag je Vertrag."""
    if w.get('schadenquote_brutto') is not None and w.get('kostenquote_brutto') is not None:
        w['combined_ratio_brutto'] = round(w['schadenquote_brutto'] + w['kostenquote_brutto'], 1)
    if w.get('verd_bbe') and w.get('vertraege_tsd'):
        w['durchschnittsbeitrag_eur'] = round(w['verd_bbe'] * 1e6 / (w['vertraege_tsd'] * 1000))
    return w


def main():
    v25 = B.verzeichnis(2025)
    v24 = {schluessel(x['bafin_name']): x for x in B.verzeichnis(2024)}
    kz = {j: B.alle_kennzahlen(j) for j in JAHRE}
    kz_idx = {j: {t: {schluessel(n): w for n, w in tab.items()} for t, tab in kz[j].items() if t != 'zweige'} for j in JAHRE}
    zw_idx = {j: {z: {schluessel(n): w for n, w in tab.items()} for z, tab in kz[j]['zweige'].items()} for j in JAHRE}
    # Zeitreihe 2021–2025 (Tabellen 010 und Kennzahlentabellen jedes Jahrgangs)
    zr_vz = {j: {schluessel(x['bafin_name']): x for x in B.verzeichnis(j)} for j in ZR_JAHRE}
    zr_kz = {j: (kz[j] if j in kz else B.alle_kennzahlen(j)) for j in ZR_JAHRE}
    zr_idx = {j: {t: {schluessel(n): w for n, w in tab.items()} for t, tab in zr_kz[j].items() if t != 'zweige'} for j in ZR_JAHRE}
    zr_zw = {j: {z: {schluessel(n): w for n, w in zr_kz[j]['zweige'][z].items()} for z in ZR_ZWEIGE} for j in ZR_JAHRE}
    sfcr = json.load(open('daten/sfcr.json')) if os.path.exists('daten/sfcr.json') else {'werte': {}}
    # Kundenzahlen laut Unternehmen (Geschäftsbericht/Pressemitteilung), nur mit Quelle und Jahr, nie geschätzt
    KUNDEN = {}
    if os.path.exists('rohdaten/kunden/kunden.tsv'):
        for z in open('rohdaten/kunden/kunden.tsv', encoding='utf-8').read().splitlines()[1:]:
            f = z.split('\t')
            if len(f) < 7 or not f[0] or not f[1] or not f[4] or not f[2]:
                continue
            KUNDEN[f[0]] = {'wert': int(f[1]), 'jahr': int(f[2]), 'art': f[3] or 'Kunden', 'quelle': {'url': f[4], 'titel': f[5], 'datum': f[6]}}

    # Beschwerden: Register-Nr. -> Kurzname über die Tabellen hinweg
    bes = {j: B.beschwerden(j) for j in JAHRE}
    namen25 = {schluessel(x['bafin_name']) for x in v25}
    nr_name = {}
    for j in JAHRE:
        for sp, lst in bes[j].items():
            for e in lst:
                k = schluessel(e['name'])
                if k in namen25:
                    nr_name.setdefault(e['nr'], k)

    ges, ids = [], set()
    for x in v25:
        k = schluessel(x['bafin_name'])
        name = schoen(x['bafin_name'])
        gid = slug(name)
        if gid in ids:
            gid = f"{gid}-{x['typ'].replace('_', '-')}"
        ids.add(gid)
        gruppe = next((g for g, rx in GRUPPEN if re.search(rx, x['bafin_name'])), None)
        e = {
            'id': gid, 'name': name, 'bafin_name': x['bafin_name'], 'typ': x['typ'],
            'aufsicht': 'Bundesaufsicht (BaFin)' if x['aufsicht'] == 'bund' else 'Landesaufsicht',
            'geschaeftstaetig': x['geschaeftstaetig'], 'rechtsform': x['rechtsform'], 'ort': x['ort'], 'bundesland': x['land'],
            'gruppe': gruppe, 'bafin_nr': None, 'jahre': {}, 'zweige': {}, 'beschwerden': {}, 'solvenz': None,
            'quellen': [], 'offen': [],
        }
        for j in JAHRE:
            vz = x if j == 2025 else v24.get(k)
            if not vz:
                continue
            d = {'verd_bbe': vz['verd_bbe'], 'geb_bbe': vz['geb_bbe']}
            if vz.get('vermerk'):
                d['hinweis'] = vz['vermerk']
            t = x['typ']
            if t in kz_idx[j] and k in kz_idx[j][t]:
                w = dict(kz_idx[j][t][k])
                w.pop('verd_bbe', None)
                d['rang_in_sparte'] = w.pop('rang')
                d.update({a: b for a, b in w.items() if b is not None})
                if t == 'schaden_unfall' and d.get('schadenquote_brutto') is not None and d.get('kostenquote_brutto') is not None:
                    d['combined_ratio_brutto'] = round(d['schadenquote_brutto'] + d['kostenquote_brutto'], 1)
                if t == 'schaden_unfall' and d.get('schadenquote_netto') is not None and d.get('kostenquote_netto') is not None:
                    d['combined_ratio_netto'] = round(d['schadenquote_netto'] + d['kostenquote_netto'], 1)
            e['jahre'][str(j)] = d
            if t == 'schaden_unfall':
                for z, tab in zw_idx[j].items():
                    if k in tab:
                        w = {a: b for a, b in tab[k].items() if b is not None}
                        zusatz(w)
                        e['zweige'].setdefault(z, {})[str(j)] = w
            e['quellen'].append(f'st{j}')
        zr, zrz = {}, {}
        for j in ZR_JAHRE:
            vz = zr_vz[j].get(k)
            if not vz or vz['typ'] != x['typ']:
                continue
            d = {'verd_bbe': vz['verd_bbe']}
            w = zr_idx[j].get(x['typ'], {}).get(k) or {}
            for a in ZR_KZ['alle'] + ZR_KZ.get(x['typ'], []):
                if a == 'combined_ratio_brutto':
                    if w.get('schadenquote_brutto') is not None and w.get('kostenquote_brutto') is not None:
                        d[a] = round(w['schadenquote_brutto'] + w['kostenquote_brutto'], 1)
                elif w.get(a) is not None:
                    d[a] = w[a]
            zr[str(j)] = d
            if x['typ'] == 'schaden_unfall':
                for z in ZR_ZWEIGE:
                    t = zr_zw[j][z].get(k)
                    if t and t.get('verd_bbe') is not None:
                        q = {'b': t['verd_bbe'], 'n': t.get('vertraege_tsd')}
                        if t.get('schadenquote_brutto') is not None and t.get('kostenquote_brutto') is not None:
                            q['cr'] = round(t['schadenquote_brutto'] + t['kostenquote_brutto'], 1)
                        zrz.setdefault(z, {})[str(j)] = {a: b for a, b in q.items() if b is not None}
        if len(zr) >= 2:
            e['zeitreihe'] = zr
            if zrz:
                e['zeitreihe_zweige'] = zrz
            e['quellen'] += [f'st{j}' for j in (2023, 2022, 2021) if str(j) in zr]
        y25, y24 = e['jahre'].get('2025', {}), e['jahre'].get('2024', {})
        if y25.get('verd_bbe') and y24.get('verd_bbe'):
            w = round((y25['verd_bbe'] / y24['verd_bbe'] - 1) * 100, 1)
            e['jahre']['2025']['wachstum_verd_bbe'] = w
            if abs(w) >= 50:
                e['offen'].append('Beitragsveränderung über 50 Prozent: vermutlich Bestandsübertragung, Fusion oder Neustart – vor Vergleichen prüfen')
        # Beschwerden
        for j in JAHRE:
            for sp, lst in bes[j].items():
                if sp == 'eu ewr':
                    continue
                for b in lst:
                    if nr_name.get(b['nr']) == k or schluessel(b['name']) == k:
                        e['bafin_nr'] = e['bafin_nr'] or b['nr']
                        w = {'beschwerden': b['beschwerden'], 'bestand': b['bestand']}
                        if b['bestand'] and b['beschwerden'] is not None:
                            w['je_100000'] = round(b['beschwerden'] / b['bestand'] * 100000, 2)
                        e['beschwerden'].setdefault(BESCHWERDE_SPARTEN.get(sp, sp), {})[str(j)] = w
            if any(str(j) in v for v in e['beschwerden'].values()):
                e['quellen'].append(f'bs{j}')
        ku = KUNDEN.get(gid)
        if ku:
            e['kunden_angabe'] = ku
        sv = sfcr['werte'].get(gid)
        if sv:
            e['solvenz'] = sv
        else:
            e['offen'].append('Solvenzquote (SFCR) noch nicht erfasst')
        if not x['geschaeftstaetig']:
            e['offen'].append('Laut BaFin ohne Geschäftstätigkeit am 31.12.2025')
        ges.append(e)

    ges.sort(key=lambda e: -(e['jahre'].get('2025', {}).get('verd_bbe') or 0))
    markt = {}
    for j in JAHRE:
        for t, tab in kz[j].items():
            if t == 'zweige':
                for z, zt in tab.items():
                    if '__branche__' in zt:
                        markt.setdefault('zweige', {}).setdefault(z, {})[str(j)] = zusatz({a: b for a, b in zt['__branche__'].items() if b is not None})
            elif '__branche__' in tab:
                w = {a: b for a, b in tab['__branche__'].items() if b is not None}
                if t == 'schaden_unfall':
                    w['combined_ratio_brutto'] = round(w['schadenquote_brutto'] + w['kostenquote_brutto'], 1)
                    w['combined_ratio_netto'] = round(w['schadenquote_netto'] + w['kostenquote_netto'], 1)
                markt.setdefault(t, {})[str(j)] = w
    for j in ZR_JAHRE:
        for t, tab in zr_kz[j].items():
            if t != 'zweige' and '__branche__' in tab:
                w = tab['__branche__']
                d = {a: w[a] for a in ['verd_bbe'] + ZR_KZ['alle'] + ZR_KZ.get(t, []) if w.get(a) is not None}
                if t == 'schaden_unfall' and w.get('schadenquote_brutto') is not None and w.get('kostenquote_brutto') is not None:
                    d['combined_ratio_brutto'] = round(w['schadenquote_brutto'] + w['kostenquote_brutto'], 1)
                markt.setdefault('zeitreihe', {}).setdefault(t, {})[str(j)] = d
        for z in ZR_ZWEIGE:
            w = zr_kz[j]['zweige'][z].get('__branche__')
            if w and w.get('verd_bbe') is not None:
                q = {'b': w['verd_bbe'], 'n': w.get('vertraege_tsd')}
                if w.get('schadenquote_brutto') is not None and w.get('kostenquote_brutto') is not None:
                    q['cr'] = round(w['schadenquote_brutto'] + w['kostenquote_brutto'], 1)
                markt.setdefault('zeitreihe_zweige', {}).setdefault(z, {})[str(j)] = {a: b for a, b in q.items() if b is not None}
    for t in TYPEN:
        for j in JAHRE:
            lst = [e for e in ges if e['typ'] == t and str(j) in e['jahre'] and e['geschaeftstaetig']]
            markt.setdefault('anzahl', {}).setdefault(t, {})[str(j)] = len(lst)
    out = {
        'titel': 'Versicherungsunternehmen in Deutschland – Kennzahlen je Gesellschaft',
        'stand': '2026-12-13', 'einheit': 'Mio. EUR; Quoten in Prozent',
        'beschreibung': 'Alle Versicherungsunternehmen und Pensionsfonds unter Bundesaufsicht (und die in der BaFin-Statistik geführten unter Landesaufsicht) mit den Kennzahlen aus der BaFin-Erstversicherungsstatistik, der BaFin-Beschwerdestatistik und, soweit erfasst, der Solvenzquote aus dem SFCR.',
        'quellen': QUELLEN, 'typen': TYPEN, 'zweige': ZWEIGE,
        'definitionen': DEFINITIONEN, 'markt': markt, 'gesellschaften': ges,
    }
    json.dump(out, open('daten/gesellschaften.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(ges), 'Gesellschaften;', sum(1 for e in ges if e['gruppe']), 'mit Gruppe;', sum(1 for e in ges if e['beschwerden']), 'mit Beschwerden;',
          sum(1 for e in ges if e['zweige']), 'mit Sparten-Kennzahlen')


DEFINITIONEN = {
    'verd_bbe': 'Verdiente Brutto-Beiträge des Gesamtgeschäfts (Mio. EUR), BaFin Tabelle 010.',
    'geb_bbe': 'Gebuchte Brutto-Beiträge des Gesamtgeschäfts (Mio. EUR), BaFin Tabelle 010.',
    'wachstum_verd_bbe': 'Veränderung der verdienten Brutto-Beiträge gegenüber dem Vorjahr in Prozent (berechnet aus BaFin Tabelle 010 beider Jahre).',
    'verd_nbe': 'Verdiente Netto-Beiträge (nach Abgabe an Rückversicherer), Mio. EUR.',
    'schadenquote_brutto': 'Brutto-Aufwendungen für Versicherungsfälle in Prozent der verdienten Brutto-Beiträge (inkl. Abwicklungsergebnis).',
    'schadenquote_netto': 'Schadenquote für eigene Rechnung in Prozent der verdienten Netto-Beiträge.',
    'kostenquote_brutto': 'Aufwendungen für den Versicherungsbetrieb (Abschluss und Verwaltung) in Prozent der verdienten Brutto-Beiträge.',
    'kostenquote_netto': 'Kostenquote für eigene Rechnung in Prozent der verdienten Netto-Beiträge.',
    'combined_ratio_brutto': 'Schadenquote brutto plus Kostenquote brutto (berechnet). Unter 100 Prozent = versicherungstechnischer Gewinn vor Rückversicherung.',
    'combined_ratio_netto': 'Schadenquote netto plus Kostenquote netto (berechnet).',
    'schadenrueckstellungsquote_brutto': 'Rückstellung für noch nicht abgewickelte Versicherungsfälle in Prozent der verdienten Brutto-Beiträge.',
    'vt_ergebnis_vor_schwr': 'Versicherungstechnisches Nettoergebnis vor Veränderung der Schwankungsrückstellung in Prozent der verdienten Netto-Beiträge.',
    'vt_ergebnis_nach_schwr': 'Versicherungstechnisches Nettoergebnis nach Veränderung der Schwankungsrückstellung in Prozent der verdienten Netto-Beiträge.',
    'bruttoergebnis': 'Saldo aus verdienten Brutto-Beiträgen und Brutto-Aufwendungen für Versicherungsfälle und Versicherungsbetrieb, in Prozent der verdienten Brutto-Beiträge.',
    'rv_saldo': 'Saldo aus Sicht des Rückversicherers in Prozent seiner verdienten Beiträge.',
    'nettoergebnis': 'Brutto-Saldo abzüglich Rückversicherungs-Saldo in Prozent der verdienten Netto-Beiträge.',
    'schwankungsrueckstellungsquote': 'Schwankungsrückstellung und ähnliche Rückstellungen in Prozent der verdienten Netto-Beiträge.',
    'vertraege_tsd': 'Anzahl der mindestens einjährigen Verträge in Tausend (bei Gruppenversicherungen Risiken).',
    'kapitalanlagen': 'Kapitalanlagen am Ende des Geschäftsjahres (Mio. EUR), einschließlich Depotforderungen.',
    'lfd_verzinsung': 'Laufende Durchschnittsverzinsung der Kapitalanlagen in Prozent.',
    'nettoverzinsung': 'Nettoverzinsung der Kapitalanlagen (nach Aufwendungen und Abschreibungen) in Prozent.',
    'jahresergebnis_quote': 'Jahresüberschuss bzw. -fehlbetrag in Prozent der verdienten Brutto-Beiträge (Schaden/Unfall: der verdienten Netto-Beiträge).',
    'bestand_vs': 'Lebensversicherungsbestand am Jahresende als Versicherungssumme (Mio. EUR; Renten = zwölffache Jahresrente). Summe der versicherten Leistungen, kein Beitrag.',
    'neugeschaeft_vs': 'Eingelöstes Neugeschäft als Versicherungssumme (Mio. EUR): Summe der versicherten Leistungen aller im Jahr neu abgeschlossenen und eingelösten Verträge (BaFin Tabelle 150). Kein Beitrag, daher viel größer als die Jahresbeiträge.',
    'stornoquote': 'Vorzeitiger Abgang inkl. Rückkäufe und Beitragsfreistellungen in Prozent des mittleren Bestands.',
    'abschlusskostenquote': 'Abschlussaufwendungen in Prozent der verdienten Brutto-Beiträge.',
    'verwaltungskostenquote': 'Verwaltungsaufwendungen in Prozent der verdienten Brutto-Beiträge.',
    'rfb_zufuehrungsquote': 'Aufwendungen für Beitragsrückerstattung (Zuführung zur RfB) in Prozent der verdienten Brutto-Beiträge.',
    'versicherte_personen': 'Anzahl versicherter natürlicher Personen (ohne Einmalbeitragsversicherungen).',
    'leistungsquote': 'Aufwendungen für Versicherungsfälle im Geschäftsjahr in Prozent der verdienten Brutto-Beiträge.',
    'rfb_entnahmequote': 'Beiträge aus der Rückstellung für Beitragsrückerstattung in Prozent der verdienten Brutto-Beiträge.',
    'bre_erfolgsunabhaengig': 'Aufwendungen für erfolgsunabhängige Beitragsrückerstattung in Prozent der verdienten Brutto-Beiträge.',
    'bre_erfolgsabhaengig': 'Aufwendungen für erfolgsabhängige Beitragsrückerstattung in Prozent der verdienten Brutto-Beiträge.',
    'bilanzsumme': 'Bilanzsumme (Mio. EUR).', 'anwaerter': 'Anzahl Anwärterinnen und Anwärter.', 'rentner': 'Anzahl Rentnerinnen und Rentner.',
    'rfb_beitraege': 'Beiträge aus der Rückstellung für Beitragsrückerstattung (Mio. EUR).',
    'ueberschuss_quote': 'Überschuss in Prozent der verdienten Brutto-Beiträge.',
    'rang_in_sparte': 'Rang in der BaFin-Kennzahlentabelle der Sparte nach verdienten Brutto-Beiträgen bzw. Bilanzsumme.',
    'beschwerden': 'Von der BaFin im Jahr abschließend bearbeitete Beschwerden (keine Aussage, ob begründet).',
    'je_100000': 'Beschwerden je 100.000 Verträge bzw. versicherte Personen (berechnet aus der BaFin-Beschwerdestatistik; Bestand vom Vorjahresende).',
    'durchschnittsbeitrag_eur': 'Verdiente Brutto-Beiträge der Sparte je Vertrag in Euro (berechnet; Verträge zum Jahresende).',
    'solvenzquote': 'Bedeckungsquote der Solvenzkapitalanforderung (SCR) laut SFCR, Formular S.23.01, in Prozent.',
}

if __name__ == '__main__':
    main()
