# Erfassung der stationären Krankenzusatz-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Quote in %, Beträge in €, Wartezeit in Monaten.
# Erwachsenentarif ohne Zusatzbausteine.
# Erzeugt daten/avb/tarife-stationaer.json.
import json, sys, os
O = None
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    kat = json.load(open(os.path.join(root, "daten/avb/kriterien-stationaer.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

U = 999999999

ARAG_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-kv-zusatz.pdf",
                dokument="ARAG Krankenversicherungs-AG, Bedingungsheft Kranken-Zusatzversicherung Unisex A842 04.2026, Tarif MedKlinik 1-Bett S / 2-Bett S (MB/KK 2009, TB/KK 2019)", stand="2026-04", abgerufen="2026-12-16")
def arag(bett):
    P = "MedKlinik Ziff."
    return basis(
     zimmer=("einbett" if bett == 1 else "zweibett", P + " 2 b", "inkl. Komfortelemente, Familienzimmer bei Entbindung"),
     chefarzt=(True, P + " 2 a", "Wahlarzt, Belegarzt"),
     ueber_hoechstsatz=(True, P + " 2 a", "bei wirksamer Honorarvereinbarung"),
     freie_krankenhauswahl=(True, P + " 2 g", "nur Krankenhäuser nach KHEntgG/BPflV"),
     privatklinik=(False, P + " 2 g", "keine Allgemeinen KH-Leistungen in Privatkliniken"),
     ambulante_op=(True, P + " 2 d/e", "AOP-Kategorie 2, vor- und nachstationär"),
     rooming_in=(True, P + " 2 c", "Kinder unter 12"),
     anschlussheilbehandlung=(True, P + " 2", "nur wenn GKV Kostenträger und AVB-Voraussetzungen"),
     psychiatrie=(True, None, "keine gesonderte Begrenzung gefunden?"),
     weltweit=(True, "AVB § 1 Abs. 4", "Europa, außereuropäisch erster Monat"),
     transport=(False, P + " 2 i", "nur gesetzliche Zuzahlung; Wunschverlegung einmalig"),
     erstattung_quote=(100, P + " 2", None),
     ersatztagegeld=(50, P + " 2 j", ("je 50 € für Zimmer und Arzt" if bett == 1 else "30 € Zimmer, 50 € Arzt")),
     selbstbehalt=(0, P + " 2", None),
     ohne_jahreshoechstbetrag=(True, P + " 2", "keine Höchstbeträge genannt"),
     wartezeit=(3, "AVB § 3 Teil I Abs. 2", "allgemeine Wartezeit, entfällt bei Unfall"),
     unfall_ohne_wartezeit=(True, "AVB § 3 Teil I Abs. 2 a", None),
     kein_gkv_vorleistungszwang=(False, P + " 2", "GKV vorrangig"),
     keine_sonderausschluesse=(True, P + " 2", "Reha anderer Kostenträger und Kuren ausgeschlossen"),
     kuendigungsverzicht=(False, "AVB § 13 Teil II", "Kündigung nach 24 Monaten möglich"),
     altersrueckstellungen=(False, P + " 3", "S-Tarif ohne; ab 45 Umstellung in L-Tarif mit Alterungsrückstellungen"),
     optionsrecht=(True, P + " 5" if bett == 2 else P + " 4", "Wechsel 2-Bett → 1-Bett im 3. und 6. Jahr ohne Prüfung" if bett == 2 else "bereits höchste Zimmerstufe; Umstellung S → L ohne Prüfung"),
     transparenz_ein_werk=(False, None, "Sammelheft mit über 20 Tarifen"), transparenz_uebersicht=(False, None, "nur Tabelle Ersatztagegeld"))

HAL_SRC = dict(url="https://www.hallesche.de/-/media/druckstuecke/tarif/pm/244/tarifgigaclinicpm244updf/tarifgigaclinicpm244u.pdf",
               dokument="Hallesche Krankenversicherung a.G., Tarif GIGA.Clinic (Krankenhaus-Zusatzversicherung für GKV-Mitglieder), PM 244u, Stand 04.25, Fassung 02.2019", stand="2025-04", abgerufen="2026-12-16")
def hal():
    P = "GIGA.Clinic"
    return basis(
     zimmer=("einbett", P + " IV.2.1", "100 % des Zuschlags"),
     chefarzt=(True, P + " IV.2.2/IV.3", "privat- und belegärztlich"),
     ueber_hoechstsatz=(False, None, NG),
     freie_krankenhauswahl=(False, None, NG),
     privatklinik=(False, P + " III", "GKV-Leistung muss vorab in Anspruch genommen werden"),
     ambulante_op=(True, P + " V.3", "AOP-Katalog, Vor-/Nachuntersuchung 4/2 Wochen"),
     rooming_in=(True, P + " IV.8", "Kinder unter 16"),
     anschlussheilbehandlung=(False, P + " IV.4.3", "Reha-Erstattung nicht genannt"),
     psychiatrie=(True, None, "keine gesonderte Begrenzung"),
     weltweit=(False, P + " II", NG + "?"),
     transport=(True, P + " IV.7/V.4", "zum nächsten geeigneten Krankenhaus"),
     erstattung_quote=(100, P + " IV.2.2", None),
     ersatztagegeld=(60, P + " IV.4", "20 € Zweibett, 50 € Mehrbett, 60 € ohne Wahlarzt; dazu Haushaltsgeld 50 €"),
     selbstbehalt=(0, P + " IV.6", None),
     ohne_jahreshoechstbetrag=(True, P, "keine Höchstbeträge genannt"),
     wartezeit=(0, P + " IX", "keine Wartezeit"),
     unfall_ohne_wartezeit=(True, P + " IX", "keine Wartezeit"),
     kein_gkv_vorleistungszwang=(False, P + " III/IV.6", "GKV vorrangig, Nachweis nötig"),
     keine_sonderausschluesse=(True, P + " VI", "bekannte Schwangerschaft, Zahnbehandlung"),
     kuendigungsverzicht=(False, P + " XIII", "kein Verzicht genannt?"),
     altersrueckstellungen=(False, P + " I/XII", "Stufe Ri (ab 21) ohne, Stufe AR (bis 21) mit Alterungsrückstellungen"),
     optionsrecht=(False, P + " XI.2", "nur Wechsel AR/Ri ohne Prüfung"),
     direktabrechnung=(False, None, NG),
     beitragsrueckerstattung=(True, P + " VII/VIII", "Gesundheitsbonus (AR), Beitragsgutschrift nach 8 Wochen KH"),
     transparenz_ein_werk=(True, None, "eigenständiges Tarifwerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

WGV_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/krankenzusatz.pdf",
               dokument="WGV-Versicherung AG, Vertragsunterlagen Krankenzusatzversicherung 4000-4502.0626 (AVB/Kranken 2019), stationäre Tarifbeschreibung", stand="2026-06", abgerufen="2026-12-16")
def wgv():
    P = "Tarif stationär Ziff."
    return basis(
     zimmer=("einbett", P + " 2.1.1", "100 % der Restkosten nach GKV"),
     chefarzt=(True, P + " 2.1.2", "wahl- und belegärztlich"),
     ueber_hoechstsatz=(True, P + " 4.1", "bei wirksamer Honorarvereinbarung"),
     freie_krankenhauswahl=(True, P + " 2.6", "§ 39 Abs. 2 SGB V"),
     privatklinik=(False, P + " 4.3", "nur bis fiktive BPflV/KHEntgG-Höhe"),
     ambulante_op=(True, P + " 2.3/2.5", "AOP-Katalog, vor- und nachstationär"),
     rooming_in=(True, P + " 2.2", "Kinder unter 14"),
     anschlussheilbehandlung=(False, "AVB 5.1.4", "Reha ausgeschlossen"),
     psychiatrie=(True, None, "keine gesonderte Begrenzung"),
     weltweit=(True, "AVB 1.4", "Europa und Mittelmeer-Anrainer"),
     transport=(True, P + " 2.7/2.8", "Rettungstransport bis 100 km, Zuzahlungen"),
     erstattung_quote=(100, P + " 4", None),
     ersatztagegeld=(50, P + " 2.1", "30 € Zweibett, 50 € Mehrbett, 50 € ohne Wahlarzt"),
     selbstbehalt=(0, P + " 4.2", None),
     ohne_jahreshoechstbetrag=(True, P + " 5", "keine Höchstbeträge für Wahlleistungen"),
     wartezeit=(3, "AVB 3.2", "Tarifstufe PLUS ohne Wartezeit?"),
     unfall_ohne_wartezeit=(True, "AVB 3.2.1", None),
     kein_gkv_vorleistungszwang=(False, P + " 2.1", "keine Leistung, wenn GKV nicht leistet"),
     keine_sonderausschluesse=(True, "AVB 5.1", "übliche Ausschlüsse"),
     kuendigungsverzicht=(True, "AVB 14.1", None),
     altersrueckstellungen=(False, "AVB 8.2.1", "Schadenversicherung"),
     optionsrecht=(False, "AVB 1.6", "nur § 204 VVG, Höherversicherung mit Prüfung"),
     direktabrechnung=(False, P + " 4", "Originalrechnungen einreichen"),
     beitragsrueckerstattung=(False, None, NG),
     transparenz_ein_werk=(True, None, "Vertragsunterlagen in einem Heft"), transparenz_uebersicht=(False, None, "keine Übersicht"))

UNI_SRC = dict(url="https://universa.de/site/assets/files/133733/bedingungen-private_zusatzversicherung-stationaer-uni_sz_e-uni_opti.pdf",
               dokument="uniVersa Krankenversicherung a.G., Tarif uni-SZ-E (Teil III) mit AVB KVB-085 05.25 (MB/KK 2009, TB/KK)", stand="2025-05", abgerufen="2026-12-16")
def uni():
    P = "uni-SZ-E Ziff."
    return basis(
     zimmer=("einbett", P + " 3.1.1 a", "Ein- oder Zweibettzimmer"),
     chefarzt=(True, P + " 3.1.1 b", "Arzthonorare"),
     ueber_hoechstsatz=(True, "AVB § 4 (1.2)", "bei Erschwernissen?"),
     freie_krankenhauswahl=(True, P + " 3.1.4", "100 % der Mehrkosten bei GKV-Abzug"),
     privatklinik=(True, P + " 3.1.2", "Mehrkosten bessere Unterbringung"),
     ambulante_op=(True, P + " 3.1.1", "vor- und nachstationär; ambulante OP nicht versichert"),
     rooming_in=(False, None, NG),
     anschlussheilbehandlung=(False, "AVB § 5 (1) d", "Reha ausgeschlossen"),
     psychiatrie=(True, P + " 3.1.1", "stationäre Psychotherapie, 8 Monate Wartezeit"),
     weltweit=(True, "AVB § 1 (4)", "Europa"),
     transport=(True, P + " 3.1.1 c", "zum nächsten geeigneten Krankenhaus"),
     erstattung_quote=(100, P + " 3.1.1", "Restkosten nach GKV?"),
     ersatztagegeld=(60, P + " 3.2", "40 € ohne Zimmer, 60 € ohne Wahlarzt; 100 € statt Kostenersatz"),
     selbstbehalt=(0, "AVB § 4 (1.1)", None),
     ohne_jahreshoechstbetrag=(True, P + " 3", "keine Höchstbeträge genannt"),
     wartezeit=(3, "AVB § 3 (2)", "allgemeine Wartezeit"),
     unfall_ohne_wartezeit=(True, "AVB § 3 (2)", None),
     kein_gkv_vorleistungszwang=(False, P + " 3.1", "nur Kosten über GKV-Umfang"),
     keine_sonderausschluesse=(True, "AVB § 5 (1)", "übliche Ausschlüsse"),
     kuendigungsverzicht=(O, "AVB § 14 (1)", "Verzicht nur für KHT neben Vollversicherung genannt?"),
     altersrueckstellungen=(True, "AVB § 8 a (2)", "Tarif bis 40, danach uni-SZ"),
     optionsrecht=(False, P + " 5.1", "nur Wechsel in uni-SZ"),
     direktabrechnung=(False, None, NG),
     beitragsrueckerstattung=(True, "AVB § 4 (9)", "erfolgsabhängig"),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK und TB/KK"), transparenz_uebersicht=(False, None, "keine Übersicht"))
OTT_SRC = dict(url="https://assets.ottonova.de/root/TVB_Zusatzversicherung_Stationaer_1Bett-v3.pdf",
               dokument="ottonova Krankenversicherung AG, Tarif- und Versicherungsbedingungen ottonova Klinik Einbett, Ausgabe 12/2021", stand="2021-12", abgerufen="2026-12-16")
def ott():
    P = "Klinik Einbett Ziff."
    return basis(
     zimmer=("einbett", P + " 3.1.1", "Ersatz 35 € je Tag ohne Einbettzimmer"),
     chefarzt=(True, P + " 3.1.1/5.1.1", None),
     ueber_hoechstsatz=(True, P + " 2.3.2", "mit Honorarvereinbarung bis 5,0-fach"),
     freie_krankenhauswahl=(True, P + " 3.1.1", "§ 39 Abs. 2 SGB V"),
     privatklinik=(False, P + " 3.1.2", "ohne GKV-Übernahme nur nach Zusage"),
     ambulante_op=(True, P + " 3.3/3.4", "§ 115b und § 115a SGB V"),
     rooming_in=(True, P + " 3.1.1", "Kinder unter 12"),
     anschlussheilbehandlung=(True, P + " 3.2", "stationäre Reha erstattungsfähig"),
     psychiatrie=(True, P + " 6.1.2", "keine Begrenzung, 8 Monate Wartezeit"),
     weltweit=(False, P + " 2.3.3", "nur Deutschland"),
     transport=(False, None, NG),
     erstattung_quote=(100, P + " 3.1", "keine Quote genannt?"),
     ersatztagegeld=(35, P + " 3.1.1", "ohne Einbettzimmer; 100 € ohne GKV-Leistung"),
     selbstbehalt=(0, P + " 3.6", None),
     ohne_jahreshoechstbetrag=(True, None, "kein Jahreshöchstbetrag genannt"),
     wartezeit=(3, P + " 6.1.1", "8 Monate Entbindung/Psychotherapie"),
     unfall_ohne_wartezeit=(True, P + " 6.1.1", None),
     kein_gkv_vorleistungszwang=(True, P + " 3.1.2", "100 € Tagegeld bis 1.000 € je Fall ohne GKV-Leistung"),
     keine_sonderausschluesse=(True, P + " 4.1", "übliche Ausschlüsse"),
     kuendigungsverzicht=(True, P + " 15.1", None),
     altersrueckstellungen=(O, P + " 9.1.4", "„soweit gebildet“?"),
     optionsrecht=(False, P + " 12", "Tarifwechsel, Risikozuschlag möglich"),
     direktabrechnung=(False, None, NG),
     beitragsrueckerstattung=(False, None, NG),
     transparenz_ein_werk=(True, None, "Tarif- und Versicherungsbedingungen in einem Dokument"), transparenz_uebersicht=(False, None, None))

ENV_SRC = dict(url="https://tk.de/resource/blob/2172184/21421b792abc4c3abf4f783717cb4ea6/envivas-vertragsunterlagen-klinikflex-data-data.pdf",
               dokument="Envivas Krankenversicherung AG, Tarif KlinikFlex (EV 308) mit AVB/KK 2024 (EV 100), Stand 04.24", stand="2024-04", abgerufen="2026-12-16")
def env(stufe):
    P = "KlinikFlex"
    mx = stufe == "MAX"
    return basis(
     zimmer=("einbett" if mx else "zweibett", P + " B 1/B 2", None if mx else "Einbettzimmer nur 50 %"),
     chefarzt=(True, P + " B 4/B 5", None),
     ueber_hoechstsatz=(mx, P + " A 7", "mit Honorarvereinbarung" if mx else "bis GOÄ-Höchstsatz"),
     freie_krankenhauswahl=(True, P + " B 9.1", "zugelassene Krankenhäuser mit GKV-Beteiligung"),
     privatklinik=(mx, P + " B 9.2", "nur mit GKV- oder Kostenträgerbeteiligung" if mx else "nur in MAX"),
     ambulante_op=(True, P + " B 7/B 15", "vor-/nachstationär 100 %, ambulante OP-Pauschale 300 €"),
     rooming_in=(True, P + " B 14", None),
     anschlussheilbehandlung=(True, P + " B", "AHB ohne Zusage" + (", Reha-Zuzahlung 10 € je Tag" if mx else "")),
     psychiatrie=(True, "AVB § 4", "keine Begrenzung, 8 Monate Wartezeit"),
     weltweit=(False, "AVB § 6", "EU/EWR/Schweiz, außerhalb Europas vorübergehend 12 Monate"),
     transport=(mx, P + " B 11/B 13", "Zuzahlung und Wunschverlegung" if mx else "nur in MAX"),
     erstattung_quote=(100, P + " B", None),
     ersatztagegeld=(50, P + " B 8", "je 50 € bei Verzicht auf Wahlarzt oder Einzelzimmer"),
     selbstbehalt=(0, P, None),
     ohne_jahreshoechstbetrag=(True, P, "nur Grenzen je Fall für Pauschalen"),
     wartezeit=(3, "AVB § 4", "8 Monate Entbindung/Psychotherapie"),
     unfall_ohne_wartezeit=(True, "AVB § 4", None),
     kein_gkv_vorleistungszwang=(False, P + " A 9 / B 9", "GKV-Beteiligung vorausgesetzt"),
     keine_sonderausschluesse=(True, P + " A 2/A 13", "übliche Ausschlüsse"),
     kuendigungsverzicht=(True, "AVB § 26 Abs. 1", None),
     altersrueckstellungen=(True, "AVB §§ 12, 18", None),
     optionsrecht=(True, P + " C", "bereits höchste Stufe; Ausbau bei GKV-Kürzungen" if mx else "Upgrade alle 3 Jahre und mit 49 ohne Prüfung"),
     direktabrechnung=(True, "Kundeninformation Nr. 6", "Envivas Card"),
     beitragsrueckerstattung=(True, "AVB § 10", "erfolgsabhängig"),
     transparenz_ein_werk=(True, None, "Tarif, AVB und Kundeninformation in einem Heft"), transparenz_uebersicht=(True, None, "Informationsblatt"))

DEVK_SRC = dict(url="https://aks.devk.de/media/content/download/produkte/kranken/DEVK-Krankenzusatz-Kundeninfo-90039-2024-07.pdf",
                dokument="DEVK Krankenversicherungs-AG, Kundeninformation zur Krankenzusatzversicherung (Unisex) mit AVB/KK und Tarif ST-G1, 90039 07.2024", stand="2024-07", abgerufen="2026-12-16")
def devk():
    P = "ST-G1 Ziff."
    return basis(
     zimmer=("einbett", P + " 2.1 a", "Ein- oder Zweibettzimmer"),
     chefarzt=(True, P + " 2.1 b", None),
     ueber_hoechstsatz=(False, None, NG),
     freie_krankenhauswahl=(True, P + " 2.5", None),
     privatklinik=(False, None, NG),
     ambulante_op=(False, P + " 2.4", "nur vor- und nachstationär (3/7 Tage)"),
     rooming_in=(False, None, NG),
     anschlussheilbehandlung=(False, "AVB/KK § 5", "Reha ausgeschlossen, sofern Tarif nichts anderes vorsieht?"),
     psychiatrie=(False, P + " 3.1", "max. 4 Wochen je Jahr ohne Zusage"),
     weltweit=(False, "AVB/KK § 1", "Europa, außereuropäisch 1 Monat?"),
     transport=(True, P + " 2.3", "bis 100 km"),
     erstattung_quote=(100, P + " 2", "nach GKV-Vorleistung"),
     ersatztagegeld=(21, P + " 3.2", None),
     selbstbehalt=(0, None, "kein Selbstbehalt genannt"),
     ohne_jahreshoechstbetrag=(True, None, "keine Höchstbeträge genannt"),
     wartezeit=(3, "AVB/KK Teil I § 3 Abs. 2a", None),
     unfall_ohne_wartezeit=(True, "AVB/KK Teil I § 3 Abs. 2a", None),
     kein_gkv_vorleistungszwang=(False, P + " 2", "ohne Nachweis nur Mehrkosten über allgemeiner Pflegeklasse"),
     keine_sonderausschluesse=(True, "AVB/KK § 5", "übliche Ausschlüsse"),
     kuendigungsverzicht=(O, "AVB/KK Teil I § 14", "nur bei Tagegeld neben Vollversicherung genannt?"),
     altersrueckstellungen=(True, "AVB/KK Teil I § 8a", None),
     optionsrecht=(False, None, NG),
     direktabrechnung=(False, None, NG),
     beitragsrueckerstattung=(True, "AVB/KK Teil II", "erfolgsabhängig?"),
     transparenz_ein_werk=(True, None, "alle Tarife in einem Heft"), transparenz_uebersicht=(False, None, None))

BAR_SRC = dict(url="https://www.krankenkassen.de/download/tarif-zusatzversicherung-versicherungsbedingungen/48/MehrKomfort.pdf",
               dokument="Barmenia Krankenversicherung AG, Tarif Mehr Komfort 1-Bett (K 5136 0123 DT) und 2-Bett (K 5138 0123 DT), Stand 01.01.2023, Fassung von krankenkassen.de", stand="2023-01", abgerufen="2026-12-16")
def bar(bett):
    P = "Mehr Komfort " + ("1-Bett" if bett == 1 else "2-Bett")
    e = bett == 1
    return basis(
     zimmer=("einbett" if e else "zweibett", P + " B.1", None),
     chefarzt=(True, P + " B.2", None),
     ueber_hoechstsatz=(True, P + " B Vorbemerkung", "über den GOÄ-Gebührenrahmen hinaus"),
     freie_krankenhauswahl=(True, P + " B.3", None),
     privatklinik=(O, None, "nicht angegeben?"),
     ambulante_op=(True, P + " B.4/B.6", "vor- und nachstationär, ambulante OP"),
     rooming_in=(True, P + " B.9", "Kinder unter 16"),
     anschlussheilbehandlung=(e, P + " B.11", "100 € je Tag bis 21 Tage" if e else "nicht enthalten"),
     psychiatrie=(True, None, "keine Begrenzung genannt"),
     weltweit=(e, P + " B.13", "Rücktransport und Rettungsflug" if e else "nicht enthalten"),
     transport=(True, P + " B.5" + ("/B.12" if e else ""), "bis 250 € je Aufenthalt" + (" plus Zuzahlungen" if e else "")),
     erstattung_quote=(100, P + " B", None),
     ersatztagegeld=(25 if e else 15, P + " A", None),
     selbstbehalt=(0, P, "kein Selbstbehalt genannt"),
     ohne_jahreshoechstbetrag=(True, P, "nur Fallgrenzen"),
     wartezeit=(0, P + " D.1", "keine Wartezeit"),
     unfall_ohne_wartezeit=(True, P + " D.1", "keine Wartezeit"),
     kein_gkv_vorleistungszwang=(True, P + " B Vorbemerkung", "außer allgemeine Krankenhausleistungen"),
     keine_sonderausschluesse=(True, P, "übliche Ausschlüsse"),
     kuendigungsverzicht=(False, P + " D.5", "kein Verzicht genannt"),
     altersrueckstellungen=(False, P + " A/D.4", "Base ohne, ab 60 automatisch K-Tarif mit Rückstellungen"),
     optionsrecht=(True, P + " D.3", "Umstellung auf K-Tarif ohne Prüfung" + ("; bereits höchste Zimmerstufe" if e else "")),
     direktabrechnung=(False, None, NG),
     beitragsrueckerstattung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Teil III plus MB/KK"), transparenz_uebersicht=(True, None, "Leistungsübersicht"))


CONTS_SRC = dict(url="https://www.continentale.de/documents/39054/16670191/continentale-kv-avb-zusatzversicherte-versicherungsbedingungen-2106.pdf/33481af8-ae36-c93f-1793-e8a73ddad364",
               dokument="Continentale Krankenversicherung a.G., Musterbedingungen und Tarife für Zusatzversicherte, Tarif SG (SG1/SG2, Teil II)", stand="2026-11", abgerufen="2026-12-16")
def conts(n):
    P = "Tarif SG%d" % n
    e = n == 1
    return basis(
     zimmer=("einbett" if e else "zweibett", P + " B I/III 1", None),
     chefarzt=(True, P + " B III 2", None),
     ueber_hoechstsatz=(True, P + " B III 2", "auch Honorarvereinbarungen über den Höchstsätzen"),
     freie_krankenhauswahl=(True, P + " B III 5", "Mehrkosten nur, soweit GKV leistet"),
     privatklinik=(False, "MB/KK § 4 Abs. 5", "gemischte Anstalten nur mit Zusage (Ausnahmen Notfall, einziges Krankenhaus)"),
     ambulante_op=(True, P + " B III 2/3", "ambulante OP im Krankenhaus, vor- und nachstationär"),
     rooming_in=(False, None, NG),
     anschlussheilbehandlung=(True, P + " B III 4", "Anschlussrehabilitation unter Bedingungen"),
     psychiatrie=(True, None, "keine Begrenzung genannt"),
     weltweit=(True, P + " A 1 a", "Europa, außereuropäisch 3 Monate"),
     transport=(True, P + " B III 6", "zum nächstgelegenen geeigneten Krankenhaus inkl. Zuzahlungen"),
     erstattung_quote=(100, P + " B I", None),
     ersatztagegeld=(90 if e else 70, P + " B II", "Zimmer " + ("40" if e else "20") + " € + privatärztlich 50 €"),
     selbstbehalt=(0, P, "kein Selbstbehalt genannt"),
     ohne_jahreshoechstbetrag=(True, P, "keine Höchstbeträge genannt"),
     wartezeit=(3, "MB/KK § 3 / " + P + " A 5", "allgemeine Wartezeit, Erlass mit ärztlichem Zeugnis"),
     unfall_ohne_wartezeit=(True, P + " A 5", None),
     kein_gkv_vorleistungszwang=(True, P + " B", "außer Mehrkosten anderes Krankenhaus"),
     keine_sonderausschluesse=(True, P, "übliche Ausschlüsse nach MB/KK"),
     kuendigungsverzicht=(True, P + " A 1 e", "Verzicht auf ordentliches Kündigungsrecht"),
     altersrueckstellungen=(True, P + " C 1", "Beitrag nach Eintrittsalter (§ 8a MB/KK)?"),
     optionsrecht=(False, None, "nur über separaten Optionstarif OPTION-P/G"),
     direktabrechnung=(False, None, NG),
     beitragsrueckerstattung=(False, P + " D", "Überschussverwendung laut Satzung"),
     transparenz_ein_werk=(True, None, "MB/KK und Tarif in einem Heft"), transparenz_uebersicht=(False, None, "keine Übersicht"))

TARIFE = [
 T(id="arag-stationaer-medklinik-1bett", gesellschaft="arag-kranken", anbieter="ARAG", produkt="MedKlinik", tarif="MedKlinik 1-Bett S", stufe="premium", quelle=ARAG_SRC, k=arag(1)),
 T(id="arag-stationaer-medklinik-2bett", gesellschaft="arag-kranken", anbieter="ARAG", produkt="MedKlinik", tarif="MedKlinik 2-Bett S", stufe="komfort", quelle=ARAG_SRC, k=arag(2)),
 T(id="hallesche-stationaer-giga-clinic", gesellschaft="hallesche-kranken", anbieter="Hallesche", produkt="GIGA.Clinic", tarif="GIGA.ClinicRi", stufe="premium", quelle=HAL_SRC, k=hal()),
 T(id="wgv-stationaer", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Krankenzusatzversicherung", tarif="Stationär", stufe="premium", quelle=WGV_SRC, k=wgv()),
 T(id="universa-stationaer-uni-sz-e", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-SZ", tarif="uni-SZ-E", stufe="premium", quelle=UNI_SRC, k=uni()),
 T(id="ottonova-stationaer-klinik-einbett", gesellschaft="ottonova-kranken", anbieter="ottonova", produkt="Klinik", tarif="Klinik Einbett", stufe="premium", quelle=OTT_SRC, k=ott()),
 T(id="envivas-stationaer-klinikflex-max", gesellschaft="envivas-kranken", anbieter="Envivas", produkt="KlinikFlex", tarif="KlinikFlex.MAX", stufe="premium", quelle=ENV_SRC, k=env("MAX")),
 T(id="envivas-stationaer-klinikflex-m", gesellschaft="envivas-kranken", anbieter="Envivas", produkt="KlinikFlex", tarif="KlinikFlex.M", stufe="komfort", quelle=ENV_SRC, k=env("M")),
 T(id="devk-stationaer-st-g1", gesellschaft="devk-krankenversicherung-ag", anbieter="DEVK", produkt="Krankenzusatz", tarif="ST-G1", stufe="komfort", quelle=DEVK_SRC, k=devk()),
 T(id="barmenia-stationaer-mehr-komfort-1bett", gesellschaft="barmenia-kv-ag", anbieter="Barmenia", produkt="Mehr Komfort", tarif="Mehr Komfort 1-Bett", stufe="premium", quelle=BAR_SRC, k=bar(1)),
 T(id="barmenia-stationaer-mehr-komfort-2bett", gesellschaft="barmenia-kv-ag", anbieter="Barmenia", produkt="Mehr Komfort", tarif="Mehr Komfort 2-Bett", stufe="komfort", quelle=BAR_SRC, k=bar(2)),
 T(id="continentale-stationaer-sg1", gesellschaft="continentale-kranken", anbieter="Continentale", produkt="Wahlleistungen stationär", tarif="SG1", stufe="premium", quelle=CONTS_SRC, k=conts(1)),
 T(id="continentale-stationaer-sg2", gesellschaft="continentale-kranken", anbieter="Continentale", produkt="Wahlleistungen stationär", tarif="SG2", stufe="komfort", quelle=CONTS_SRC, k=conts(2)),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-stationaer.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "stationaer"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "stationaer", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-stationaer.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
