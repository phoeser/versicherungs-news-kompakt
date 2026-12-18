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


TARIFE = [
 T(id="adac-reise-basis", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Auslandskrankenschutz", tarif="Basis", stufe="basis", quelle=adacr_src("basis"), k=adacr("basis")),
 T(id="adac-reise-exklusiv", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Auslandskrankenschutz", tarif="Exklusiv", stufe="komfort", quelle=adacr_src("exklusiv"), k=adacr("exklusiv")),
 T(id="adac-reise-premium", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Auslandskrankenschutz", tarif="Premium", stufe="premium", quelle=adacr_src("premium"), k=adacr("premium")),
 T(id="huk-reise-rvl20", gesellschaft="huk-coburg-kranken", anbieter="HUK-COBURG", produkt="Auslandsreise-Krankenversicherung", tarif="RVL20 (ohne USA/Kanada)", stufe="basis", quelle=HUKR_SRC, k=hukr(False)),
 T(id="huk-reise-rvu20", gesellschaft="huk-coburg-kranken", anbieter="HUK-COBURG", produkt="Auslandsreise-Krankenversicherung", tarif="RVU20 (weltweit)", stufe="premium", quelle=HUKR_SRC, k=hukr(True)),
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
json.dump({"sparte": "reise", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-reise.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
