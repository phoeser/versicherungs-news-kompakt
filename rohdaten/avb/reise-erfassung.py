# Erfassung der Auslandsreisekranken-Tarife (Jahresvertrag Einzelperson) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Reisedauer in Tagen, Beträge in €, unbegrenzt = 999999999, Eintrittsalter ohne Grenze = 999.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-reise.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-reise.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

# ---- Tarife ----
ADACR_B = "https://www.adac.de/-/media/pdf/versicherungen/aks/adac_auslandskrankenschutz-{}_informationsblatt_und_versicherungsdokumente_07_26.pdf"
def adacr_src(t): return dict(url=ADACR_B.format(t), dokument=f"ADAC Auslandskrankenschutz {t.capitalize()}, Informationsblatt und Versicherungsdokumente 07/26, Versicherungsbedingungen Stand 01.11.2025 (ADAC Versicherung AG)", stand="2025-11", abgerufen="2026-12-18")
def adacr(t):
    P = "AVB ADAC AKS 11.2025"
    return basis(
     ruecktransport_sinnvoll=(True, P + " Teil 2 Nr. 9.3.1", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " Teil A Nr. 3.3.2, 3.3.3", "bis zur Transportfähigkeit"),
     usa_kanada=(True, P + " Teil A Nr. 5", "weltweit außer Deutschland und Wohnsitzland"),
     zahnersatz_reparatur=(True, P + " Teil 2 Nr. 4.1", None),
     schwangerschaft=(True, P + " Teil A Nr. 1.2", "Komplikationen und Frühgeburt bis 36. Woche"),
     hilfsmittel=(True, P + " Teil 2 Nr. 8", "ohne Seh- und Hörhilfen"),
     begleitperson=(True, P + " Teil 2 Nr. 11", "Krankenbesuch bis 1.000 € ab 2 Wochen Klinik"),
     kinderbetreuung=(True, P + " Teil 2 Nr. 12", None if t != "exklusiv" else "auch Rückholung von Hund oder Katze"),
     such_rettung=(True, P + " Teil 2 Nr. 10", None),
     ueberfuehrung_tod=(True, P + " Teil 2 Nr. 15", None),
     reisedauer=(63, P + " Teil A Nr. 3.2", "erste 63 Tage je Auslandsaufenthalt"),
     selbstbeteiligung=(0, "Besondere Informationen Nr. 2.10", "keine"),
     such_rettung_summe=(15000, P + " Teil 2 Nr. 10", None),
     ueberfuehrung_summe=(10000, P + " Teil 2 Nr. 15", "Überführung ohne Grenze, Bestattung vor Ort bis 10.000 €"),
     eintrittsalter=(999, "Besondere Informationen Nr. 3.1", "keine Altersgrenze, Beitrag ab 66/76 höher"),
     vorerkrankung_akut=(True, P + " Teil 3 Nr. 3", "ausgeschlossen nur, wenn die Behandlung bei Reiseantritt feststand; Mehrkosten bei Verschlechterung chronischer Leiden erstattet"),
     psychisch=(True, P + " Teil 3 Nr. 6", "nur Psychotherapie und Hypnose ausgeschlossen"),
     pandemie=(True, P, "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " Teil 3 Nr. 4", "ausgeschlossen nur vorhersehbarer Krieg (Reisewarnung)"),
     sport=(True, P + " Teil 3 Nr. 5", "nur Berufssportler bei Wettkampf und Training ausgeschlossen"),
     notruf_kostenuebernahme=(True, P + " Teil 2 Nr. 3.1.2, Teil A Nr. 16.1.3", "Kostenübernahmeerklärung, Sicherheit kann verlangt werden"),
     ohne_gesundheitsfragen=(O, None, "Antragsfragen nicht im Dokument"),
     keine_gkv_vorleistung=(True, P + " Teil 5 Nr. 2.1", "ADAC tritt in Vorleistung"),
     rechnungen_ohne_uebersetzung=(False, P + " Teil 2 Nr. 16.3", "nur Dolmetscher bis 200 €"),
     beitragsrueckgewaehr_ohne_einfluss=(False, P + " Teil 6 Nr. 2.2", "Kündigung nach Leistungsfall möglich"),
     transparenz_ein_werk=(True, None, "Dokumentpaket mit Bedingungen" + ("; Premium: drei selbständige Verträge (Kranken, Patienten-Rechtsschutz, Unfall)" if t == "premium" else "")),
     transparenz_uebersicht=(True if t == "premium" else False, None, "Leistungsübersicht mit Höchstbeträgen" if t == "premium" else "keine Übersichtstabelle?"))

HUKR_SRC = dict(url="https://www.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_auslandsreisekranken_365tage.pdf",
                dokument="HUK-COBURG-Krankenversicherung Auslandsreise-Krankenversicherung 365 Tage, Tarife RVL20 (ohne USA/Kanada) und RVU20 (weltweit), APTBR20L Stand 06.2026", stand="2026-06", abgerufen="2026-12-18")
def hukr(welt):
    P = "AVB RVL20/RVU20"
    return basis(
     ruecktransport_sinnvoll=(True, P + " Ziff. 3.11", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " Ziff. 1.4", "solange Rückreise medizinisch nicht möglich"),
     usa_kanada=(welt, P + " Ziff. 1.2", None if welt else "USA/Kanada ausgeschlossen (Tarif RVL20)"),
     zahnersatz_reparatur=(True, P + " Ziff. 3.8", None),
     schwangerschaft=(True, P + " Ziff. 3.9", "Komplikationen und Entbindung bis Ende der 36. Woche"),
     hilfsmittel=(True, P + " Ziff. 3.6", "einfache Ausführung, auch Miete; ohne Seh- und Hörhilfen"),
     begleitperson=(False, P + " Ziff. 3.7", "nur bei minderjährigen Versicherten"),
     kinderbetreuung=(True, P + " Ziff. 3.14", "bis 4 Wochen"),
     such_rettung=(True, P + " Ziff. 3.12", None),
     ueberfuehrung_tod=(True, P + " Ziff. 3.13", None),
     reisedauer=(365, P + " Ziff. 2.2", "1 Jahr"),
     selbstbeteiligung=(0, P + " Ziff. 3.17", "keine"),
     such_rettung_summe=(10000, P + " Ziff. 3.12", None),
     ueberfuehrung_summe=(U, P + " Ziff. 3.13", "ohne Höchstbetrag"),
     eintrittsalter=(999, P + " Ziff. 6.1", "keine Altersgrenze, Beitrag ab 60/70 höher"),
     vorerkrankung_akut=(True, P + " Ziff. 1.1, 4.1", "ausgeschlossen nur, wenn die Behandlung bei Reiseantritt feststand"),
     psychisch=(True, P + " Ziff. 3.3, 4.1", "nur Psychotherapie ausgeschlossen, akute Betreuung versichert"),
     pandemie=(True, P + " Ziff. 4.1", "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " Ziff. 4.1", "ausgeschlossen nur vorhersehbarer Krieg (Reisewarnung vor Antritt)"),
     sport=(True, P + " Ziff. 4.1", "keine Sportausschlüsse"),
     notruf_kostenuebernahme=(True, P + " Ziff. 3.16", None),
     ohne_gesundheitsfragen=(True, P + " Ziff. 1.5", "keine Gesundheitsfragen im Bedingungswerk?"),
     keine_gkv_vorleistung=(True, P + " Ziff. 5.6", "freie Wahl des Leistungsträgers"),
     rechnungen_ohne_uebersetzung=(False, P, NG),
     beitragsrueckgewaehr_ohne_einfluss=(True, P + " Ziff. 8", "kein Kündigungsrecht nach Leistungsfall geregelt"),
     transparenz_ein_werk=(True, None, "ein Werk mit Kundeninformation und AVB"),
     transparenz_uebersicht=(False, None, "keine Leistungsübersicht"))

WGVR_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/auslandskranken_urlaubsreisen.pdf",
                dokument="WGV Auslandsreise-Krankenversicherung Urlaubsreisen, Risikoträger Würzburger Versicherungs-AG, AVB-AR 09/2022", stand="2022-09", abgerufen="2026-12-18")
def wgvr():
    P = "AVB-AR 09/2022"
    return basis(
     ruecktransport_sinnvoll=(True, P + " Teil B 2.7", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " Teil B 2.12", None),
     usa_kanada=(True, P + " Teil A 1.3.1", "weltweit"),
     zahnersatz_reparatur=(True, P + " Teil B 2.3", None),
     schwangerschaft=(True, P + " Teil B 2.5, 2.6", "auch Frühgeburt vor Ende der 36. Woche"),
     hilfsmittel=(True, P + " Teil B 2.4.3", "Miete oder Kauf einfacher Hilfsmittel"),
     begleitperson=(True, P + " Teil B 2.2.5", "Besuch einer nahestehenden Person ab 5 Tagen Klinikaufenthalt"),
     kinderbetreuung=(True, P + " Teil B 2.10", None),
     such_rettung=(True, P + " Teil B 2.8", "nur nach Unfall"),
     ueberfuehrung_tod=(True, P + " Teil B 2.9", None),
     reisedauer=(56, P + " Teil A 1.3.2", "8 Wochen"),
     selbstbeteiligung=(0, P + " Teil B 1.5", "100 € nur, wenn vereinbart"),
     such_rettung_summe=(5000, P + " Teil B 2.8", None),
     ueberfuehrung_summe=(U, P + " Teil B 2.9", "ohne Höchstbetrag"),
     eintrittsalter=(999, P + " Teil A 3.3.1", "keine Altersgrenze geregelt"),
     vorerkrankung_akut=(True, P + " Teil B 3.2.2", "ausgeschlossen nur, wenn die Behandlung bei Reiseantritt feststand"),
     psychisch=(True, P + " Teil B 3.2.8", "nur Psychotherapie ausgeschlossen"),
     pandemie=(True, P, "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " Teil B 3.2.3", "ausgeschlossen nur vorhersehbarer Krieg"),
     sport=(True, P, "keine Sportausschlüsse"),
     notruf_kostenuebernahme=(True, P + " Teil B 2.2, 2.11.6", None),
     ohne_gesundheitsfragen=(True, P, "keine Gesundheitsfragen im Bedingungswerk?"),
     keine_gkv_vorleistung=(True, P + " Teil A 5.1.3", "Versicherer erstattet vorab"),
     rechnungen_ohne_uebersetzung=(False, P + " Teil B 4.3.1", "Übersetzung kann verlangt werden"),
     beitragsrueckgewaehr_ohne_einfluss=(False, P + " Teil A 2.1.3", "Kündigung nach Leistungsfall möglich"),
     transparenz_ein_werk=(True, None, "ein Werk Teil A–C"),
     transparenz_uebersicht=(False, None, "keine Leistungsübersicht"))


DKVR_SRC = dict(url="https://www.dkv.com/productdb_img/pdf/B546.pdf",
                dokument="DKV ReiseMed Tarif RD, Allgemeine Versicherungsbedingungen, Formular B 546 (4.22)", stand="2022-04", abgerufen="2026-12-18")
def dkvr():
    P = "AVB Tarif RD B 546"
    return basis(
     ruecktransport_sinnvoll=(True, P + " Ziff. 1.6", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " Ziff. 1.5, 6.4", "bis zur Transportfähigkeit"),
     usa_kanada=(True, P + " Ziff. 1.2", "Ausland ohne Einschränkung"),
     zahnersatz_reparatur=(True, P + " Ziff. 1.6", None),
     schwangerschaft=(True, P + " Ziff. 1.1", "Frühgeburt bis Ende 36. Woche"),
     hilfsmittel=(True, P + " Ziff. 1.6", "erstmals auf der Reise nötig, ohne Seh- und Hörhilfen"),
     begleitperson=(False, P + " Ziff. 1.6", "nur bei minderjährigen Versicherten"),
     kinderbetreuung=(True, P + " Ziff. 1.6", None),
     such_rettung=(True, P + " Ziff. 1.6", None),
     ueberfuehrung_tod=(True, P + " Ziff. 1.6", None),
     reisedauer=(56, P + " Ziff. 1.5", "erste 8 Wochen"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung geregelt"),
     such_rettung_summe=(10000, P + " Ziff. 1.6", None),
     ueberfuehrung_summe=(U, P + " Ziff. 1.6", "unmittelbare Kosten ohne Höchstbetrag"),
     eintrittsalter=(999, P + " Ziff. 5.3", "keine Altersgrenze, Beitrag ab 65/70 höher"),
     vorerkrankung_akut=(True, P + " Ziff. 1.7", "ausgeschlossen nur, wenn die Behandlung feststand oder Reisegrund war"),
     psychisch=(True, P + " Ziff. 1.7", "nur Psychotherapie ausgeschlossen"),
     pandemie=(True, P, "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " Ziff. 1.7", "kein Kriegsausschluss"),
     sport=(True, P + " Ziff. 1.7", "keine Sportausschlüsse"),
     notruf_kostenuebernahme=(True, P + " Anlage", "24-h-Notruf, Kostenübernahme gegebenenfalls?"),
     ohne_gesundheitsfragen=(True, P + " Ziff. 4.2", "nur Antrag vor Reiseantritt?"),
     keine_gkv_vorleistung=(True, P + " Ziff. 2.3", "DKV tritt in Vorleistung"),
     rechnungen_ohne_uebersetzung=(False, P, NG),
     beitragsrueckgewaehr_ohne_einfluss=(True, P + " Ziff. 6.1", "kein Kündigungsrecht nach Leistungsfall"),
     transparenz_ein_werk=(True, None, "ein Werk mit Anlage"),
     transparenz_uebersicht=(False, None, "Tabellen nur zu Assistance und Beiträgen"))

DFVR_SRC = dict(url="https://www.deutsche-familienversicherung.de/fileadmin/media/pdf/produkte/stationaer/versicherungsbedingungen-auslandskranken.pdf",
                dokument="DFV Auslandsreisekrankenversicherung, Versicherungsbedingungen Fassung 01.04.2014 (KV_DFV_VB_0006_2207)", stand="2022-07", abgerufen="2026-12-18")
def dfvr():
    P = "VB DFV Auslandskranken"
    return basis(
     ruecktransport_sinnvoll=(False, P + " Nr. 2.7", "medizinisch notwendig und vertretbar"),
     verlaengerung_transportunfaehig=(False, P + " Nr. 6.2", "Schutz endet nach 2 Monaten; Verlängerung nur bei Vertragsende (12.8)"),
     usa_kanada=(True, P + " Nr. 6.1", "weltweit"),
     zahnersatz_reparatur=(True, P + " Nr. 2.7", None),
     schwangerschaft=(True, P + " Nr. 2.1", "akut und unvorhersehbar"),
     hilfsmittel=(True, P + " Nr. 2.7", "erstmals auf der Reise nötig"),
     begleitperson=(False, P + " Nr. 2.7", "nur bei minderjährigen Versicherten"),
     kinderbetreuung=(True, P + " Nr. 2.7", None),
     such_rettung=(False, P, NG),
     ueberfuehrung_tod=(True, P + " Nr. 2.7", None),
     reisedauer=(61, P + " Nr. 2.1, 2.2", "2 Monate"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung geregelt"),
     such_rettung_summe=(0, P, NG),
     ueberfuehrung_summe=(12000, P + " Nr. 2.7", None),
     eintrittsalter=(999, P + " Nr. 8.4", "keine Altersgrenze, Beitrag ab 65/75 höher"),
     vorerkrankung_akut=(True, P + " Nr. 2.3, 4", "akute unvorhersehbare Verschlechterung versichert"),
     psychisch=(True, P + " Nr. 4", "nur Psychotherapie ausgeschlossen"),
     pandemie=(True, P, "kein Pandemieausschluss"),
     krieg_passiv=(False, P + " Nr. 4", "Kriegsereignisse ausgeschlossen"),
     sport=(True, P, "keine Sportausschlüsse"),
     notruf_kostenuebernahme=(False, P, NG),
     ohne_gesundheitsfragen=(True, P + " Nr. 1.1", "nur GKV/PKV und Wohnsitz in Deutschland?"),
     keine_gkv_vorleistung=(False, P + " Nr. 2.5", "Leistungen Dritter gehen vor"),
     rechnungen_ohne_uebersetzung=(False, P + " Nr. 5.4", "Übersetzungskosten werden abgezogen"),
     beitragsrueckgewaehr_ohne_einfluss=(True, P + " Nr. 12.2", "kein Kündigungsrecht nach Leistungsfall"),
     transparenz_ein_werk=(True, None, "ein Werk"),
     transparenz_uebersicht=(False, None, "keine Leistungsübersicht"))


MVR_SRC = dict(url="https://direkt.muenchener-verein.de/ARKV_T501T502_20240401_Bedingungen_MuenchenerVerein_PKV_Zusatz_Auslandsreise_KV.pdf",
               dokument="Münchener Verein Auslandsreise-Krankenversicherung Tarif 501/502, AVB 01/2022 (100 32 70/02), Vertragsinformationen 04/2024", stand="2024-04", abgerufen="2026-12-18")
def mvr():
    P = "AVB ARKV 501/502 01/2022"
    return basis(
     ruecktransport_sinnvoll=(True, P + " § 5 Abs. 2a", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " § 8", None),
     usa_kanada=(True, P + " § 1 Abs. 1", "weltweit außer Wohnsitzland"),
     zahnersatz_reparatur=(True, P + " § 5 Abs. 1h, 1i", None),
     schwangerschaft=(True, P + " § 1 Abs. 2", "Frühgeburt bis Ende 36. Woche"),
     hilfsmittel=(True, P + " § 5 Abs. 1d", "erstmals auf der Reise nötig"),
     begleitperson=(False, P + " § 5 Abs. 1f", "nur bei minderjährigen Versicherten"),
     kinderbetreuung=(True, P + " § 5 Abs. 2b, 2c", None),
     such_rettung=(True, P + " § 5 Abs. 2d", None),
     ueberfuehrung_tod=(True, P + " § 5 Abs. 2e, 2f", None),
     reisedauer=(70, P + " § 1 Abs. 3", "erste 70 Tage"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung geregelt"),
     such_rettung_summe=(5000, P + " § 5 Abs. 2d", None),
     ueberfuehrung_summe=(U, P + " § 5 Abs. 2e", "ohne Höchstbetrag"),
     eintrittsalter=(999, P + " § 9", "keine Altersgrenze, Beitrag ab 65/75 höher"),
     vorerkrankung_akut=(True, P + " § 6 Abs. 1a, 1b", "ausgeschlossen nur, wenn die Behandlung feststand oder Reisegrund war"),
     psychisch=(False, P + " § 6 Abs. 1i", "auch psychiatrische Behandlung ausgeschlossen"),
     pandemie=(True, P, "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " § 6 Abs. 1c", "versichert, wenn vom Krieg überrascht"),
     sport=(True, P, "keine Sportausschlüsse"),
     notruf_kostenuebernahme=(False, P + " § 5 Abs. 1j", "Kostenübernahmegarantie nicht geregelt"),
     ohne_gesundheitsfragen=(False, None, "Gesundheitsdaten im Antrag, Zuschläge möglich"),
     keine_gkv_vorleistung=(True, P + " § 6 Abs. 3", "zuerst eingereicht = Münchener Verein zahlt zuerst"),
     rechnungen_ohne_uebersetzung=(False, P + " § 7 Abs. 6", "Übersetzungskosten werden abgezogen"),
     beitragsrueckgewaehr_ohne_einfluss=(True, P + " § 11", "kein Kündigungsrecht nach Leistungsfall"),
     transparenz_ein_werk=(False, None, "AVB, Informationsblatt und Vertragsinformationen getrennt"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))

SDKR_SRC = dict(url="https://www.sdk.de/downloads/Bedingungen/AVB-Auslandsversicherung.pdf",
                dokument="SDK Auslandsreiseschutz Tarif AR (mit Unfallbaustein ARU), AVB/AUB 1.538/10.26, Stand 08.10.2026", stand="2026-10", abgerufen="2026-12-18")
def sdkr():
    P = "AVB SDK AR 1.538/10.26"
    return basis(
     ruecktransport_sinnvoll=(True, P + " A.4(4)", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " A.7(2)", None),
     usa_kanada=(True, P + " A.1(5)", "jeder Staat außer Wohnsitzstaat"),
     zahnersatz_reparatur=(True, P + " A.4(4)", None),
     schwangerschaft=(True, P + " A.1(2)", "Frühgeburt bis Ende 36. Woche"),
     hilfsmittel=(True, P + " A.4(2), (4)", "erstmals auf der Reise nötig"),
     begleitperson=(False, P + " A.4(4)", "nur bei minderjährigen Versicherten"),
     kinderbetreuung=(True, P + " A.4(4)", "Notfallbetreuung von Kindern"),
     such_rettung=(True, P + " ARU 2.2", "über den Unfallbaustein ARU"),
     ueberfuehrung_tod=(True, P + " A.4(4)", None),
     reisedauer=(56, P + " A.1(6)", "Verlängerung gegen Zuschlag"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung geregelt"),
     such_rettung_summe=(5000, P + " ARU 2.2", None),
     ueberfuehrung_summe=(12000, P + " A.4(4)", None),
     eintrittsalter=(999, P + " A.8(4)", "keine Altersgrenze, ab 60 höherer Beitrag"),
     vorerkrankung_akut=(True, P + " A.1(2), A.5(1)a, b", "akute Verschlechterung ausdrücklich Versicherungsfall"),
     psychisch=(True, P + " A.5(1)e", "nur Psychotherapie und Hypnose ausgeschlossen"),
     pandemie=(True, P, "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " A.5(1)c", "ausgeschlossen nur vorhersehbarer Krieg (Reisewarnung)"),
     sport=(True, P, "keine Sportausschlüsse im Krankenteil"),
     notruf_kostenuebernahme=(False, P + " A.4(4)", "Notrufservice genannt, Kostengarantie nicht geregelt"),
     ohne_gesundheitsfragen=(False, None, "Vorerkrankungsprüfung im Online-Antrag"),
     keine_gkv_vorleistung=(False, P + " A.11(1)", "andere Versicherungen gehen vor?"),
     rechnungen_ohne_uebersetzung=(False, P, NG),
     beitragsrueckgewaehr_ohne_einfluss=(True, P + " A.3", "Krankenteil ohne Kündigungsrecht nach Leistungsfall"),
     transparenz_ein_werk=(False, None, "Informationsblatt, AVB/AUB und weitere Dokumente"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))


BARR_SRC = dict(url="https://cdn.barmeniagothaer.de/barmeniagothaer/media/tiere_freizeit/reise/reise_kranken/avb-auslandsreise-krankenversicherung-travelk9000.pdf",
                dokument="Barmenia Auslandsreise-Krankenversicherung Travel+ (TRKS+/TRKF+), AVB K 9000 0625 DT, Stand 01.10.2025", stand="2025-10", abgerufen="2026-12-18")
def barr():
    P = "AVB Travel+ K 9000"
    return basis(
     ruecktransport_sinnvoll=(True, P + " § 4 h", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " § 10 Abs. 2", "längstens bis Vertragsende"),
     usa_kanada=(True, P + " § 1 Abs. 1", "Ausland ohne Einschränkung"),
     zahnersatz_reparatur=(True, P + " § 4 a", "Füllungen und Reparatur; schmerzstillend nicht ausdrücklich?"),
     schwangerschaft=(True, P + " § 1 Abs. 4", None),
     hilfsmittel=(True, P + " § 4 a", "erstmals auf der Reise nötig"),
     begleitperson=(False, P + " § 4 h", "Rooming-in nur für minderjährige Kinder"),
     kinderbetreuung=(False, P + " § 4 e", "Notfallbetreuung nur im Familientarif"),
     such_rettung=(True, P + " § 4 g", None),
     ueberfuehrung_tod=(True, P + " § 4 i", None),
     reisedauer=(56, P + " § 1 Abs. 3", "8 Wochen"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung geregelt"),
     such_rettung_summe=(5000, P + " § 4 g", None),
     ueberfuehrung_summe=(10000, P + " § 4 i", None),
     eintrittsalter=(999, P + " § 11", "keine Altersgrenze, ab 66 höherer Beitrag"),
     vorerkrankung_akut=(True, P + " § 6 Abs. 1 a", "Verschlechterung während der Reise versichert"),
     psychisch=(True, P + " § 6 e", "nur Psychotherapie ausgeschlossen"),
     pandemie=(True, P + " § 4 a", "Pandemie ausdrücklich eingeschlossen"),
     krieg_passiv=(True, P + " § 6 b", "nur aktive Teilnahme ausgeschlossen"),
     sport=(True, P + " § 6 c", "keine Sportausschlüsse"),
     notruf_kostenuebernahme=(False, P + " § 7", "Kostenzusage nur auf Antrag"),
     ohne_gesundheitsfragen=(True, P, "keine Gesundheitsfragen im Bedingungswerk?"),
     keine_gkv_vorleistung=(False, P + " § 9 Abs. 2", "gesetzliche Leistungen gehen vor"),
     rechnungen_ohne_uebersetzung=(False, P + " § 8", NG),
     beitragsrueckgewaehr_ohne_einfluss=(True, P + " § 17 Abs. 1", "kein Kündigungsrecht nach Leistungsfall"),
     transparenz_ein_werk=(True, None, "ein Werk"),
     transparenz_uebersicht=(True, None, "Leistungstabelle auf S. 1–2"))

ARAGR_SRC = dict(url="https://www.arag.de/assets/document/bedingungen-arag-auslandsreise-5.2024.pdf",
                 dokument="ARAG Auslandsreise-Krankenversicherung Tarife RK-J/RK-JF/RK-J70, Bedingungsheft A 826 (AVB Stand 4.2023, Heft 5.2024)", stand="2024-05", abgerufen="2026-12-18")
def aragr():
    P = "AVB ARAG RK-J A 826"
    return basis(
     ruecktransport_sinnvoll=(True, P + " § 4 Abs. 6 g", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " § 2 Abs. 6", None),
     usa_kanada=(True, P + " § 1 Abs. 4", "Ausland ohne Einschränkung"),
     zahnersatz_reparatur=(True, P + " § 4 Abs. 6 c", None),
     schwangerschaft=(True, P + " § 1 Abs. 2", "Frühgeburt vor Ende 36. Woche"),
     hilfsmittel=(False, P + " § 5 Abs. 1 h", "ausgeschlossen bis auf Gehstützen, Bandagen u. Ä."),
     begleitperson=(False, P + " § 4 Abs. 6 e", "nur bei Kindern bis 12"),
     kinderbetreuung=(False, P, NG),
     such_rettung=(False, P, NG),
     ueberfuehrung_tod=(True, P + " § 4 Abs. 6 h", None),
     reisedauer=(42, P + " § 1 Abs. 5", "6 Wochen"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung geregelt"),
     such_rettung_summe=(0, P, NG),
     ueberfuehrung_summe=(10250, P + " § 4 Abs. 6 h", None),
     eintrittsalter=(999, P + " § 1 Abs. 6", "ab 70 eigener Tarif RK-J70"),
     vorerkrankung_akut=(True, P + " § 1 Abs. 2, § 5 Abs. 1 a, b", "ausgeschlossen nur, wenn die Behandlung feststand oder Reisegrund war"),
     psychisch=(True, P + " § 5 Abs. 1 e", "nur ambulante Psychotherapie ausgeschlossen"),
     pandemie=(True, P, "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " § 5 Abs. 1 c", "ausgeschlossen nur bei Reisewarnung vor Antritt"),
     sport=(True, P + " § 5 Abs. 1 d", "keine Sportausschlüsse"),
     notruf_kostenuebernahme=(False, P, NG),
     ohne_gesundheitsfragen=(False, None, "Risikofragen im Antrag laut Datenschutzhinweis?"),
     keine_gkv_vorleistung=(False, P + " § 5 Abs. 4", "Ansprüche gegen Dritte gehen vor"),
     rechnungen_ohne_uebersetzung=(False, P, NG),
     beitragsrueckgewaehr_ohne_einfluss=(True, P + " § 3 Abs. 1", "kein Kündigungsrecht nach Leistungsfall"),
     transparenz_ein_werk=(True, None, "Bedingungsheft A 826"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))


DEVKR_SRC = dict(url="https://arnd-pahl.devk.de/media/content/download/produkte/kranken/DEVK-ARK-Kundeninfo-90006-008-2024-05.pdf",
                 dokument="DEVK Auslandsreise-Krankenversicherung Tarif R2, Kundeninformation mit AVB/R2 2015, Formular 90 00 6-008/05/2024", stand="2024-05", abgerufen="2026-12-18")
def devkr():
    P = "AVB/R2 2015"
    return basis(
     ruecktransport_sinnvoll=(False, P + " § 4 Abs. 3", "nur medizinisch notwendig und ärztlich angeordnet"),
     verlaengerung_transportunfaehig=(True, P + " § 2 Abs. 4", None),
     usa_kanada=(True, P + " § 1 Abs. 6", "Ausland ohne Einschränkung"),
     zahnersatz_reparatur=(True, P + " § 4 Abs. 1 Nr. 5", None),
     schwangerschaft=(True, P + " § 4 Abs. 1 Nr. 7", "Frühgeburt nur vor Ende der 32. Woche"),
     hilfsmittel=(True, P + " § 4 Abs. 1 Nr. 8", "Gehstützen, Leihgebühren"),
     begleitperson=(False, P, NG),
     kinderbetreuung=(False, P, NG),
     such_rettung=(True, P + " § 4 Abs. 2", None),
     ueberfuehrung_tod=(True, P + " § 4 Abs. 4", None),
     reisedauer=(42, P + " § 1 Abs. 2", "6 Wochen"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung geregelt"),
     such_rettung_summe=(2500, P + " § 4 Abs. 2", None),
     ueberfuehrung_summe=(10000, P + " § 4 Abs. 4", "Europa 10.000 €, außerhalb 15.000 €"),
     eintrittsalter=(999, P + " § 7 Abs. 1", "keine Altersgrenze, Beitrag nach Altersstufen"),
     vorerkrankung_akut=(True, P + " § 5 Abs. 1 Nr. 1, 2", "ausgeschlossen nur, wenn die Behandlung feststand oder Reisezweck war"),
     psychisch=(False, P + " § 5 Abs. 1 Nr. 5", "geistige und seelische Störungen ausgeschlossen"),
     pandemie=(True, P, "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " § 5 Abs. 1 Nr. 3", "ausgeschlossen nur vorhersehbarer Krieg (Reisewarnung)"),
     sport=(True, P, "keine Sportausschlüsse"),
     notruf_kostenuebernahme=(False, P, NG),
     ohne_gesundheitsfragen=(True, P, "keine Gesundheitsfragen im Bedingungswerk?"),
     keine_gkv_vorleistung=(True, P + " § 6 Abs. 1", "keine Pflicht, zuerst andere Träger in Anspruch zu nehmen"),
     rechnungen_ohne_uebersetzung=(False, P, NG),
     beitragsrueckgewaehr_ohne_einfluss=(True, P + " § 3 Abs. 1", "kein Kündigungsrecht nach Leistungsfall"),
     transparenz_ein_werk=(True, None, "ein Dokument"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))


SIR_SRC = dict(url="https://reisekranken.signal-iduna.de/assets/pdf/SI-JRK.pdf",
               dokument="SIGNAL IDUNA Jahres-Reise-Krankenversicherung ohne Selbstbehalt, AB-JRK 2023 (1361207 Mrz25), Stand April 2025", stand="2025-04", abgerufen="2026-12-18")
def sir():
    P = "AB-JRK 2023"
    return basis(
     ruecktransport_sinnvoll=(True, P + " A.2.2.2.1 a", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " A.1.6", "bis zur Transportfähigkeit"),
     usa_kanada=(True, P + " B.2.1", "weltweit"),
     zahnersatz_reparatur=(True, P + " A.2.2.1 h", None),
     schwangerschaft=(True, P + " A.2.2.1 b", "bis zur 36. Woche"),
     hilfsmittel=(True, P + " A.2.2.1 g", "erstmals auf der Reise nötig"),
     begleitperson=(True, P + " A.2.2.1 m", "Krankenbesuch bis 2.500 € ab 10 Tagen Klinik"),
     kinderbetreuung=(True, P + " A.2.2.3", "bis 14 Tage"),
     such_rettung=(True, P + " A.2.2.1 p", None),
     ueberfuehrung_tod=(True, P + " A.2.2.4", None),
     reisedauer=(65, P + " B.3.1", "65 Tage je Privatreise"),
     selbstbeteiligung=(0, None, "Tarif ohne Selbstbehalt"),
     such_rettung_summe=(15000, P + " A.2.2.1 p", None),
     ueberfuehrung_summe=(U, P + " A.2.2.4", "kein Höchstbetrag genannt?"),
     eintrittsalter=(999, P + " B.6.7", "keine Altersgrenze, Beitragsgruppe ab 67"),
     vorerkrankung_akut=(True, P + " A.3.1 c", "unerwartete akute Verschlechterung ausdrücklich versichert"),
     psychisch=(True, P + " A.3.1 l", "nur Psychotherapie und Hypnose ausgeschlossen"),
     pandemie=(True, P + " A.3.1 i", "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " A.3.1 i", "versichert, wenn vom Krieg überrascht (14 Tage)"),
     sport=(True, P + " A.3.1 o", "nur Berufssportler ausgeschlossen"),
     notruf_kostenuebernahme=(True, P + " A.2.2.6", "Klinikgarantie bis 15.000 €"),
     ohne_gesundheitsfragen=(O, None, "Antragsfragen nicht im Dokument"),
     keine_gkv_vorleistung=(True, P + " B.11.1.2", "SIGNAL IDUNA leistet vor, wenn zuerst gemeldet"),
     rechnungen_ohne_uebersetzung=(False, P + " A.4.3", "Übersetzungskosten werden abgezogen"),
     beitragsrueckgewaehr_ohne_einfluss=(False, P + " B.5.2.6", "Kündigung nach Versicherungsfall möglich"),
     transparenz_ein_werk=(False, None, "Informationsblatt, Kundeninformation und AB getrennt"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))


ERGOR_SRC = dict(url="https://reiseversicherung.com/fileadmin/user_upload/Versicherungsbedingungen_ERGO_Direkt_Jahresreisekrankenversicherung.pdf",
                 dokument="ERGO Krankenversicherung AG (Vertrieb ERGO Direkt), Jahres-Reisekrankenversicherung Tarif RD, Stand 12/2023 (Abruf über Vermittlerseite)", stand="2023-12", abgerufen="2026-12-18")
def ergor():
    P = "AVB ERGO Tarif RD 12/2023"
    return basis(
     ruecktransport_sinnvoll=(True, P + " Ziff. 1.5, 1.6", "sinnvoll und vertretbar genügt"),
     verlaengerung_transportunfaehig=(True, P + " Ziff. 1.5, 6.4", None),
     usa_kanada=(True, P + " Ziff. 1.2", "Ausland ohne Einschränkung"),
     zahnersatz_reparatur=(True, P + " Ziff. 1.5", None),
     schwangerschaft=(True, P + " Ziff. 1.1", "Frühgeburt bis Ende 36. Woche"),
     hilfsmittel=(True, P + " Ziff. 1.5", "erstmals auf der Reise nötig"),
     begleitperson=(True, P + " Ziff. 1.5", "Krankenbesuch bis 1.000 € ab 8 Tagen Klinik"),
     kinderbetreuung=(True, P + " Ziff. 1.5", None),
     such_rettung=(True, P + " Ziff. 1.5", "auch in Deutschland"),
     ueberfuehrung_tod=(True, P + " Ziff. 1.5", None),
     reisedauer=(70, P + " Ziff. 1.5", "10 Wochen"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung geregelt"),
     such_rettung_summe=(20000, P + " Ziff. 1.5", None),
     ueberfuehrung_summe=(U, P + " Ziff. 1.5", "ohne Höchstbetrag"),
     eintrittsalter=(999, P + " Ziff. 5.3", "keine Altersgrenze, Beitrag ab 65/70 höher"),
     vorerkrankung_akut=(True, P + " Ziff. 1.7", "ausgeschlossen nur, wenn die Behandlung feststand"),
     psychisch=(True, P + " Ziff. 1.7", "nur Psychotherapie ausgeschlossen"),
     pandemie=(True, P, "kein Pandemieausschluss"),
     krieg_passiv=(True, P + " Ziff. 1.7", "kein Kriegsausschluss"),
     sport=(True, P + " Ziff. 1.7", "keine Sportausschlüsse"),
     notruf_kostenuebernahme=(True, P + " Anhang", "24-h-Notruf, Kostenübernahme gegebenenfalls?"),
     ohne_gesundheitsfragen=(True, P, "keine Gesundheitsprüfung im Bedingungswerk?"),
     keine_gkv_vorleistung=(True, P + " Ziff. 2.3", "ERGO tritt in Vorleistung"),
     rechnungen_ohne_uebersetzung=(False, P, NG),
     beitragsrueckgewaehr_ohne_einfluss=(True, P + " Ziff. 6.1", "kein Kündigungsrecht nach Leistungsfall"),
     transparenz_ein_werk=(True, None, "ein Werk mit Anhang"),
     transparenz_uebersicht=(False, None, "Tabellen nur zu Beiträgen und Assistance"))


TARIFE = [
 T(id="adac-reise-basis", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Auslandskrankenschutz", tarif="Basis", stufe="basis", quelle=adacr_src("basis"), k=adacr("basis")),
 T(id="adac-reise-exklusiv", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Auslandskrankenschutz", tarif="Exklusiv", stufe="komfort", quelle=adacr_src("exklusiv"), k=adacr("exklusiv")),
 T(id="adac-reise-premium", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Auslandskrankenschutz", tarif="Premium", stufe="premium", quelle=adacr_src("premium"), k=adacr("premium")),
 T(id="huk-reise-rvl20", gesellschaft="huk-coburg-kranken", anbieter="HUK-COBURG", produkt="Auslandsreise-Krankenversicherung", tarif="RVL20 (ohne USA/Kanada)", stufe="basis", quelle=HUKR_SRC, k=hukr(False)),
 T(id="huk-reise-rvu20", gesellschaft="huk-coburg-kranken", anbieter="HUK-COBURG", produkt="Auslandsreise-Krankenversicherung", tarif="RVU20 (weltweit)", stufe="premium", quelle=HUKR_SRC, k=hukr(True)),
 T(id="dkv-reise-rd", gesellschaft="dkv-deutsche-krankenversicherung", anbieter="DKV", produkt="ReiseMed", tarif="RD", stufe="komfort", quelle=DKVR_SRC, k=dkvr()),
 T(id="dfv-reise", gesellschaft="dfv-deutsche-familienversicherung", anbieter="DFV", produkt="Auslandsreisekrankenversicherung", tarif="Jahresvertrag", stufe="komfort", quelle=DFVR_SRC, k=dfvr()),
 T(id="muenchener-verein-reise-501", gesellschaft="munchener-verein-krankenversicherung", anbieter="Münchener Verein", produkt="Auslandsreise-Krankenversicherung", tarif="501 Einzelschutz", stufe="komfort", quelle=MVR_SRC, k=mvr()),
 T(id="sdk-reise-ar", gesellschaft="suddeutsche-kranken", anbieter="SDK", produkt="Auslandsreiseschutz", tarif="AR", stufe="komfort", quelle=SDKR_SRC, k=sdkr()),
 T(id="barmenia-reise-travel-plus", gesellschaft="barmenia-kv-ag", anbieter="Barmenia", produkt="Auslandsreise-Krankenversicherung", tarif="Travel+ Single", stufe="komfort", quelle=BARR_SRC, k=barr()),
 T(id="arag-reise-rkj", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Auslandsreise-Krankenversicherung", tarif="RK-J", stufe="basis", quelle=ARAGR_SRC, k=aragr()),
 T(id="devk-reise-r2", gesellschaft="devk-krankenversicherung-ag", anbieter="DEVK", produkt="Auslandsreise-Krankenversicherung", tarif="R2", stufe="basis", quelle=DEVKR_SRC, k=devkr()),
 T(id="signal-iduna-reise-jrk", gesellschaft="signal-iduna-allgemeine", anbieter="SIGNAL IDUNA", produkt="Jahres-Reise-Krankenversicherung", tarif="ohne Selbstbehalt", stufe="komfort", quelle=SIR_SRC, k=sir()),
 T(id="ergo-reise-rd", gesellschaft="ergo-kranken", anbieter="ERGO", produkt="Jahres-Reisekrankenversicherung", tarif="RD", stufe="komfort", quelle=ERGOR_SRC, k=ergor()),
 T(id="wgv-reise", gesellschaft="wurzburger-versicherung", anbieter="WGV", produkt="Auslandsreise-Krankenversicherung Urlaubsreisen", tarif="Urlaubsreisen bis 56 Tage", stufe="komfort", quelle=WGVR_SRC, k=wgvr()),
]

def wandle(k):
    out = {}
    for kid, (w, f, h) in k.items():
        e = {}
        if w == "entfaellt": e["entfaellt"] = True; w = None
        e["wert"] = w
        if f:
            if f.endswith("?"): e["pruefen"] = True; f = f[:-1]
            e["fundstelle"] = f
        if h:
            if h.endswith("?"): e["pruefen"] = True; h = h[:-1]
            e["hinweis"] = h
        out[kid] = e
    return out

root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-reise.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "reise"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "reise", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-reise.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
