# Erfassung der Hausrat-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen, ("entfaellt", None, None) = entfällt.
# "?" am Ende von Fundstelle/Hinweis = Zweitprüfung offen. Erzeugt daten/avb/tarife-hausrat.json.
# Euro-Grenzen in %-Kriterien: Referenz-Versicherungssumme 65.000 € (100 m² × 650 €).
import json, sys, os
O = None
REF_VS = 65000
def T(**k): return k
def pz(euro): return round(euro / REF_VS * 100, 1)  # Euro-Grenze in % der Referenz-VS
NG = "im Bedingungswerk nicht geregelt"

HUK_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_hausratversicherung.pdf",
               dokument="Versicherungsbedingungen für die HUK-Hausratversicherung, VHB 2024 (HS11124)", stand="2026-06", abgerufen="2026-12-16")
def huk(st):
    classic = st in ("classic", "plus"); plus = st == "plus"
    k = {
     "ueberspannung": (True, "A 2.2.2", None),
     "fahrrad": (False, None, "Fahrraddiebstahl außerhalb der Wohnung nur über den separaten Fahrrad-Schutz"),
     "diebstahl_kfz": (classic, "A 3.3.1" if classic else "A 3.3.1 (nur Classic)", "nur aufgebrochenes Kfz, EU/EWR/Schweiz; ohne Wertsachen und Elektronik" if classic else None),
     "einfacher_diebstahl": (True, "A 3.2.1–3.2.3", "Gartenmöbel und Wäsche auf dem Grundstück, Kinderwagen/Rollstühle bis 5.000 €"),
     "trickdiebstahl": (plus, "A 3.4.1 f" + ("" if plus else " (nur HR PLUS)"), None),
     "phishing": (True, "A 3.2.22", "bis 1.000 € (mit Online-Schutz 5.000 €)"),
     "kartenmissbrauch": (True, "A 3.2.21", None),
     "sengschaeden": (True, "A 2.2.8", None),
     "rauch_russ": (True, "A 2.2.9", None),
     "anprall": (True, "A 2.2.7", "Straßen- und Wasserfahrzeuge auf dem Grundstück"),
     "aquarium_wasserbett": (True, "A 2.4.1 e", None),
     "gefriergut": (True, "A 3.2.11", "nach Stromausfall oder technischem Defekt"),
     "rueckreise": (True, "A 3.2.14", "voraussichtlicher Schaden über 5.000 €"),
     "elementar": (False, "A 2.6", "nur gegen Zusatzbeitrag, 500 € Selbstbeteiligung"),
     "wertsachen": (50 if classic else 20, "A 1.1.1 b", "Bargeld, Urkunden, Schmuck mit eigenen Grenzen"),
     "bargeld": (3000 if classic else 1000, "A 1.1.1 b", None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, "A 2.2.2", "keine eigene Grenze, bis zur Versicherungssumme"),
     "aussenversicherung": (100 if classic else 20, "A 1.2.2 c", "bis zur Versicherungssumme" if classic else None),
     "aussen_dauer": (12 if classic else 6, "A 1.2.2", None),
     "hotelkosten": (365, "A 3.1.8", "bis 1 Jahr, 3 ‰ der Versicherungssumme je Tag"),
     "diebstahl_kfz_summe": (REF_VS if classic else "entfaellt", "A 3.3.1" if classic else None, ("keine eigene Grenze, Außenversicherung bis zur Versicherungssumme" + ("; HR PLUS erweitert weltweit und auf Elektronik bis 2.500 €?" if plus else "")) if classic else None),
     "grobe_fahrlaessigkeit": (100, "A 1.3.3", "voller Verzicht auf Kürzung"),
     "unterversicherungsverzicht": (True, "B 1.1.4", "wenn vereinbart (Wohnflächenpauschale)"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, "B 1.1.3 d", "Selbstbeteiligung wählbar"),
     "innovationsklausel": (True, "A 3.2.24", "ohne Elementar, HR PLUS und Online-Schutz"),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, None, NG),
     "umzug": (3, "B 4.1.2", "alte Wohnung bis 3 Monate nach Umzugsbeginn"),
     "kuendigungsverzicht": (False, "C 1.5", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Basis, Classic und Bausteine in einem Bedingungswerk"),
     "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
     "transparenz_verstaendlich": ("gut", None, "Frage-Antwort-Aufbau in Sie-Form"),
    }
    return k

VRK_SRC = dict(url="https://static.c.vrk.de/content/dam/vrk/pdfs/produkte/allgemeine_versicherungsbedingungen_hausratversicherung.pdf",
               dokument="Versicherungsbedingungen für Ihre Hausratversicherung, VHB 2024 (VRK)", stand="2024-05", abgerufen="2026-12-16")

VHV_SRC = dict(url="https://www.vhv.de/ds/650.0005.73.pdf",
               dokument="VHV Verbraucherinformation Hausrat (650.0005.73): VHB 2025, BB KLASSIK-GARANT, ZB EXKLUSIV", stand="2026-09", abgerufen="2026-12-16")
def vhv(ex):
    E = lambda a, b: a if ex else b
    return {
     "ueberspannung": (True, "VHB A 3.3", "Stromschwankungen/Kurzschluss zusätzlich mit EXKLUSIV (E 5)" if ex else None),
     "fahrrad": (False, None, "nur mit Baustein Fahrraddiebstahl"),
     "diebstahl_kfz": (True, E("ZB E 6", "VHB A 4.2.1"), E("weltweit, auch Elektronik im Kofferraum", "innerhalb Europas, nachts nur 600 €")),
     "einfacher_diebstahl": (True, "BB K 7, K 9", "Gartenmöbel/Spielgeräte bis 5 % der Versicherungssumme, Waschmaschinen aus Gemeinschaftsräumen"),
     "trickdiebstahl": (True, "VHB A 4.2.3", "in der Wohnung, Wertsachen bis 1.000 €" + ("; außerhalb Taschendiebstahl bis 1.000 € (E 8)" if ex else "")),
     "phishing": (E(True, False), E("ZB E 3", None), E(None, "nur mit EXKLUSIV oder Online- und Digitalschutz")),
     "kartenmissbrauch": (True, E("ZB E 2", "BB K 3"), None),
     "sengschaeden": (True, "VHB A 3.8", None),
     "rauch_russ": (True, "VHB A 3.9", None),
     "anprall": (True, "VHB A 3.7", None),
     "aquarium_wasserbett": (True, "VHB A 5.2.5", None),
     "gefriergut": (True, "VHB A 13.2.12", "nach Ausfall der öffentlichen Stromversorgung"),
     "rueckreise": (True, "VHB A 13.2.11", "bis 5.000 €, voraussichtlicher Schaden über 5.000 €"),
     "elementar": (False, "VHB A 6", "nur mit Baustein ELEMENTAR"),
     "wertsachen": (E(100, 30), E("ZB E 20", "BB K 41"), E("bis zur Versicherungssumme", None)),
     "bargeld": (E(3500, 3000), E("ZB E 20 Nr. 2 a", "VHB A 18.3.2.1"), None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, "VHB A 3.3", "keine eigene Grenze, bis zur Versicherungssumme"),
     "aussenversicherung": (E(100, 25), E("ZB E 21", "BB K 26"), E("bis zur Versicherungssumme", None)),
     "aussen_dauer": (12, E("ZB E 21", "BB K 26"), None),
     "hotelkosten": (200, "BB K 29", E("4 ‰ der Versicherungssumme je Tag (E 25)", "2 ‰ der Versicherungssumme je Tag")),
     "diebstahl_kfz_summe": (E(3000, 2000), E("ZB E 6", "VHB A 4.2.1"), E(None, "nachts (22–6 Uhr) nur 600 €")),
     "grobe_fahrlaessigkeit": (100, E("BB K 44, ZB E 34", "BB K 44"), E("voller Verzicht, auch bei Verletzung von Sicherheitsvorschriften", "voller Verzicht, nicht bei Verletzung von Sicherheitsvorschriften")),
     "unterversicherungsverzicht": (False, "BB K 43", "kein Unterversicherungsverzicht, nur keine Kürzung bis 5.000 € Gesamtentschädigung"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, "VHB A 11", "Selbstbeteiligung wählbar"),
     "innovationsklausel": (True, "BB Präambel", "Leistungs-Update-Garantie"),
     "mindeststandard_garantie": (True, "BB Präambel", "GDV-Empfehlung VHB 2022 und Arbeitskreis Beratungsprozesse"),
     "besserstellung_vorversicherer": (E(True, False), E("ZB E 39", None), E("Besitzstandsgarantie zum Vorvertrag", "nur mit EXKLUSIV")),
     "umzug": (2, "VHB A 16", "alte Wohnung bis 2 Monate nach Umzugsbeginn"),
     "kuendigungsverzicht": (False, "VHB B 2.2.1", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "VHB, Besondere Bedingungen und Zusatzbedingungen getrennt"),
     "transparenz_uebersicht": (True, None, "Produktübersicht mit Summen je Tarif"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

VGH_SRC = dict(url="https://www.vgh.de/export/sites/vgh/_resources/downloads/pdf/privat_versicherungen/bauenundwohnen/vgh-versicherungsbedingungen-hausratversicherung.pdf",
               dokument="VGH Verbraucherinformationen und Bedingungen Hausratversicherung (FS 3.65, VHB 2024) mit Leistungsübersicht M1 1.060", stand="2024-05", abgerufen="2026-12-16")
def vgh(st):
    i = ["basis", "komfort", "premium"].index(st)
    LU = "Leistungsübersicht"
    def ab(n, txt=None):  # ab Stufe n (0 Basis, 1 Komfort, 2 Premium) enthalten
        return (i >= n, LU, txt if i >= n else ["nur Basis+", "ab Komfort", "nur Premium"][n])
    return {
     "ueberspannung": ab(1),
     "fahrrad": (False, LU, "nur mit Zusatzbaustein Fahrraddiebstahl"),
     "diebstahl_kfz": ab(2, "Europa, bis 5.000 €"),
     "einfacher_diebstahl": ab(2, "Garteninventar und Wäsche bis 10.000 €, Kinderwagen, Waschmaschinen aus Gemeinschaftsräumen"),
     "trickdiebstahl": ab(1, "in der Wohnung bis 5.000 €"),
     "phishing": (False, None, NG),
     "kartenmissbrauch": (False, None, "nur Telefonmissbrauch nach Einbruch"),
     "sengschaeden": ab(2),
     "rauch_russ": ab(1),
     "anprall": ab(1),
     "aquarium_wasserbett": (True, LU, None),
     "gefriergut": ab(1),
     "rueckreise": ab(2, "Schaden voraussichtlich mindestens 5.000 €"),
     "elementar": (True, LU, "Überschwemmung durch Starkregen/Rückstau in allen Paketen; weitere Naturgefahren standardmäßig eingeschlossen, abwählbar"),
     "wertsachen": ([20, 30, 40][i], LU, None),
     "bargeld": ([2500, 5000, 5000][i], LU, None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100 if i else "entfaellt", "B-1.1" if i else None, "keine eigene Grenze" if i else None),
     "aussenversicherung": ([20, 30, 30][i], LU, ["max. 20.000 €", "max. 30.000 €", "max. 30.000 €"][i]),
     "aussen_dauer": ([3, 6, 6][i], LU, None),
     "hotelkosten": (999, "A-9.1.10", "ohne zeitliche Begrenzung bis zur Wiederbewohnbarkeit, " + ["Tagessatz laut Bedingungen", "bis 200 € je Tag", "bis 200 € je Tag"][i]),
     "diebstahl_kfz_summe": (5000 if i == 2 else "entfaellt", LU if i == 2 else None, None),
     "grobe_fahrlaessigkeit": ([0, pz(10000), 100][i], LU, ["kein Verzicht", "bis 10.000 €", "voller Verzicht"][i]),
     "unterversicherungsverzicht": (True, "A-14.6", "wenn im Versicherungsschein bestätigt (richtige Wohnfläche)"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, "A-15", "Selbstbeteiligung wählbar"),
     "innovationsklausel": (False, None, NG),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, None, NG),
     "umzug": (2, "A-24.1", "Übergangszeit zwei Monate"),
     "kuendigungsverzicht": (False, "C?", "Kündigungsrecht nach Versicherungsfall nicht abbedungen"),
     "transparenz_ein_werk": (True, None, "Basis (A), Komfort (B-1) und Premium (B-2) in einem Werk"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht mit Summen je Paket"),
     "transparenz_verstaendlich": ("mittel", None, "Erläuterungen im Bedingungswerk"),
    }

ARAG_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-haushalt-schutz.pdf",
               dokument="ARAG Haushalt-Schutz 2021, Informationen und Bedingungen mit Leistungsübersicht (HSB Hausrat 2021, A 001a)", stand="2025-07", abgerufen="2026-12-16")
def arag(st):
    i = ["basis", "komfort", "premium"].index(st); KP = i >= 1
    L = lambda a, b, c: [a, b, c][i]
    return {
     "ueberspannung": (True, "B 2.3", None),
     "fahrrad": (False, None, "nur mit ARAG Fahrraddiebstahl-Schutz"),
     "diebstahl_kfz": (KP, "B 3.2.4", "Einbruch in Kfz/Wassersportfahrzeug in Deutschland" if KP else "nur Komfort und Premium"),
     "einfacher_diebstahl": (KP, "B 3.4.2, 3.4.4", L(None, "Garteninventar, Wäsche, Kinderwagen bis 5.000 €", "Garteninventar, Wäsche, Kinderwagen bis 10.000 €")),
     "trickdiebstahl": (KP, "B 3.4.8", L(None, "bis 5.000 €", "bis 10.000 €")),
     "phishing": (KP, "B 3.5.6", L(None, "bis 5.000 €", "bis 10.000 €")),
     "kartenmissbrauch": (KP, "B 3.5.5", L(None, "bis 5.000 €", "bis 10.000 €")),
     "sengschaeden": (KP, "B 2.10", None),
     "rauch_russ": (True, "B 2.6", None),
     "anprall": (True, "B 2.7", None),
     "aquarium_wasserbett": (True, "B 4.2.1", None),
     "gefriergut": (KP, "B 8.1", None),
     "rueckreise": (True, "B 12.1.10", "Schaden über 5.000 €"),
     "elementar": (False, "B 5.3", "nur soweit vereinbart"),
     "wertsachen": (L(pz(30000), pz(50000), 100), "B 18.2 a", L("30.000 €", "50.000 €", "100.000 €")),
     "bargeld": (L(2000, 5000, 10000), "B 18.2 b aa", None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, "B 2.3", "keine eigene Grenze"),
     "aussenversicherung": (L(pz(20000), pz(30000), 100), "B 11.5", L("20.000 €", "30.000 €", "bis zur Versicherungssumme")),
     "aussen_dauer": (L(3, 6, 24), "B 11.1", None),
     "hotelkosten": (L(100, 150, 999), "B 12.1.3", L("250 € je Tag, insgesamt bis 25.000 €", "250 € je Tag, insgesamt bis 37.500 €", "solange erforderlich")),
     "diebstahl_kfz_summe": (L("entfaellt", 5000, 10000), "B 3.2.4" if KP else None, None),
     "grobe_fahrlaessigkeit": (L(pz(30000), 100, 100), "B 22", L("bis 30.000 € Schadenhöhe", "unbegrenzt", "unbegrenzt")),
     "unterversicherungsverzicht": (True, "B 14.3", "im Quadratmetermodell"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, None, "keine Selbstbeteiligung im Standard"),
     "innovationsklausel": (True, "A 25", None),
     "mindeststandard_garantie": (True, "A 24.1, 24.2", "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse"),
     "besserstellung_vorversicherer": (False, None, NG),
     "umzug": (12, "B 16.2, 17.5.1", "Vorsorgeschutz beim Wohnungswechsel 12 Monate"),
     "kuendigungsverzicht": (False, "A (Kündigung nach Versicherungsfall)", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Basis, Komfort und Premium in einem Werk"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht mit Summen je Tarif"),
     "transparenz_verstaendlich": ("gut", None, None),
    }

BAY_SRC = dict(url="https://www.diebayerische.de/dam/jcr:27c56ece-4294-4a5b-981d-c1b1d4017fb2/B%20299442_Hausrat%202025_Leistungs%C3%BCbersicht_bf.pdf",
               dokument="die Bayerische Leistungsübersicht Hausratversicherung 2026 (B 299442) zu den Besonderen Bedingungen Hausrat 2025 Smart bis Prestige Plus (B 299400)", stand="2026-12", abgerufen="2026-12-16")
def bay(st):
    i = ["smart", "komfort", "prestige", "prestige-plus"].index(st)
    L = lambda *a: a[i]; LU = "Leistungsübersicht"
    return {
     "ueberspannung": (True, LU, None),
     "fahrrad": (False, LU, "nur mit Baustein Fahrrad Plus"),
     "diebstahl_kfz": (i >= 1, LU, L("nicht versichert", "Deutschland, bis 3.000 €", "weltweit", "weltweit")),
     "einfacher_diebstahl": (True, LU, L("nur Wäsche und Waschmaschinen bis 2.000 €", "Gartenmöbel, Wäsche, Kinderwagen", "Gartenmöbel, Wäsche, Kinderwagen", "Gartenmöbel, Wäsche, Kinderwagen")),
     "trickdiebstahl": (True, LU, L("bis 500 €, ohne Bargeld/Wertsachen", "bis 2.500 €", "Wertsachen bis 5.000 €", "Wertsachen bis 10.000 €")),
     "phishing": (i >= 1, LU, L(None, "bis 2.500 €", "bis 3.500 €", "bis 5.000 €")),
     "kartenmissbrauch": (i >= 1, LU, L(None, "nach Einbruch bis 2.500 €", "bis 5.000 €", "bis 10.000 €")),
     "sengschaeden": (True, LU, L("bis 2.000 €, 150 € SB", None, None, None)),
     "rauch_russ": (True, LU, L("bis 5.000 €, nur in Verbindung mit Feuer", None, None, None)),
     "anprall": (True, LU, None),
     "aquarium_wasserbett": (True, LU, None),
     "gefriergut": (True, LU, L("bis 200 €", None, None, None)),
     "rueckreise": (True, LU, L("bis 1.000 €, Mindestschaden 10.000 €", "bis 3.000 €", "bis 5.000 €", "bis 5.000 €?")),
     "elementar": (False, LU, "nur mit Zusatzbaustein weitere Naturgefahren"),
     "wertsachen": (L(25, 50, 75, 100), LU, None),
     "bargeld": (L(1000, 3000, 4000, 5000), LU, None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, LU, "keine eigene Grenze"),
     "aussenversicherung": (L(20, 50, 100, 100), LU, None),
     "aussen_dauer": (L(6, 12, 12, 24), LU, None),
     "hotelkosten": (L(100, 365, 999, 999), LU, L("max. 1 ‰ der VS je Tag", "bis 12 Monate, max. 2 ‰ der VS je Tag", "bis 150 € je Tag ohne Zeitgrenze", "bis 150 € je Tag ohne Zeitgrenze")),
     "diebstahl_kfz_summe": (L("entfaellt", 3000, REF_VS, REF_VS), LU if i else None, L(None, None, "keine eigene Grenze", "keine eigene Grenze")),
     "grobe_fahrlaessigkeit": (L(pz(10000), 100, 100, 100), LU, L("bis 10.000 €", "voller Verzicht", "voller Verzicht", "voller Verzicht")),
     "unterversicherungsverzicht": (True, LU, "ab 650 € je m²"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, None, "keine Selbstbeteiligung im Standard"),
     "innovationsklausel": (True, LU, None),
     "mindeststandard_garantie": (True, LU, "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse"),
     "besserstellung_vorversicherer": (i >= 2, LU, "Besitzstandsgarantie" if i >= 2 else "erst ab Prestige"),
     "umzug": (L(2, 3, 12, 12), LU, L("60 Tage", "90 Tage", "12 Monate", "12 Monate")),
     "kuendigungsverzicht": (O, None, None),
     "transparenz_ein_werk": (True, None, "Smart bis Prestige Plus in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "ausführliche Leistungsübersicht je Tarif"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

HK_SRC = dict(url="https://www.haftpflichtkasse.de/export/sites/default/.downloads/Verbraucherinformationen/Verbraucherinformationen-Hausrat-Stand.pdf",
               dokument="Die Haftpflichtkasse Verbraucherinformationen Hausratversicherung (VHB 2016, Stand 01/2026) und Deckungsvergleich Einfach Besser/Einfach Komplett (25.02.2025)", stand="2026-01", abgerufen="2026-12-16")
def hk(komplett):
    E = lambda a, b: a if komplett else b; DV = "Deckungsvergleich"
    return {
     "ueberspannung": (True, DV, None),
     "fahrrad": (True, DV, "auch E-Bikes, ohne Nachtzeitklausel"),
     "diebstahl_kfz": (True, DV, "weltweit, inkl. Elektronik"),
     "einfacher_diebstahl": (True, DV, "Wäsche, Gartenmöbel, Spielgeräte bis 5 % der Versicherungssumme"),
     "trickdiebstahl": (True, DV, "auf dem Versicherungsgrundstück bis 3 % der Versicherungssumme"),
     "phishing": (E(True, False), DV, E("Phishing und Pharming bis 3.500 €", "nicht versichert")),
     "kartenmissbrauch": (True, DV, "nach Einbruch oder Raub bis 5 % der Versicherungssumme"),
     "sengschaeden": (True, DV, None),
     "rauch_russ": (True, DV, "Verrußung"),
     "anprall": (True, "VHB § 2", None),
     "aquarium_wasserbett": (True, DV, None),
     "gefriergut": (False, None, NG),
     "rueckreise": (True, "Klausel 14.4", None),
     "elementar": (False, DV, "Einschluss gegen Beitrag möglich"),
     "wertsachen": (E(100, 50), DV, E("bis zur Versicherungssumme", None)),
     "bargeld": (E(3500, 3000), DV, None),
     "fahrrad_summe": (pz(10000), DV, "bis 10.000 €"),
     "ueberspannung_summe": (100, DV, "keine eigene Grenze"),
     "aussenversicherung": (100, DV, None),
     "aussen_dauer": (12, DV, None),
     "hotelkosten": (100, "VHB § 8 Nr. 1 c?", "1 ‰ der Versicherungssumme je Tag"),
     "diebstahl_kfz_summe": (1300, DV, "2 % der Versicherungssumme"),
     "grobe_fahrlaessigkeit": (100, DV, "bis 100 % der Versicherungssumme" + E(", auch bei Sicherheitsvorschriften", "")),
     "unterversicherungsverzicht": (True, "Klausel 17", None),
     "fahrrad_nachtzeit": (True, DV, "ohne Nachtzeitklausel"),
     "selbstbehalt": (0, None, "keine Selbstbeteiligung im Standard"),
     "innovationsklausel": (True, DV, None),
     "mindeststandard_garantie": (True, DV, "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse"),
     "besserstellung_vorversicherer": (E(True, False), DV, E("Besitzstandsgarantie", "nur Einfach Komplett")),
     "umzug": (2, "VHB § 11", None),
     "kuendigungsverzicht": (False, "VHB", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "VHB 2016 mit Klauseln"),
     "transparenz_uebersicht": (True, None, "Deckungsvergleich je Tarif"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

WUE_SRC = dict(url="https://www.wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/hausratversicherung/0001_AllgemeineBedingungen-Hausratversicherung.pdf",
               dokument="Württembergische Allgemeine Bedingungen Hausratversicherung (VHB 2025, Formular 0001) mit Besonderen Bedingungen Kompakt (0014), Komfort (0015) und Premium (0017), Stand 01.03.2025; Leistungsvergleich wuerttembergische.de/wohnen/hausratversicherung", stand="2025-03", abgerufen="2026-12-16")
def wue(st):
    i = ["kompakt", "komfort", "premium"].index(st)
    L = lambda *a: a[i]; BB = L("BB 0014", "BB 0015", "BB 0017")
    return {
     "ueberspannung": (True, "VHB § 2 Nr. 1 b", None),
     "fahrrad": (i >= 1, L(None, BB, BB), L("einfacher Diebstahl nicht versichert", "mit eigenständigem Schloss, bis 2.500 €", "mit eigenständigem Schloss, bis zur Versicherungssumme")),
     "diebstahl_kfz": (i >= 1, L(None, BB, BB), L(NG, "bis 2.500 €, Elektronik 1.000 €", "bis zur Versicherungssumme, Wertsachen 1.000 €, Elektronik 5.000 €")),
     "einfacher_diebstahl": (True, BB, L("Gartenmöbel und Wäsche bis 1.500 €", "Gartenmöbel, Wäsche, Krankenzimmer bis 2.500 €", "Gartenmöbel, Wäsche, Krankenzimmer bis zur Versicherungssumme")),
     "trickdiebstahl": (i >= 1, L(None, BB, BB), L(NG, "bis 2.500 €, Wertsachen 1.000 €", "Wertsachen bis 2.500 €")),
     "phishing": (i >= 1, L(None, BB, BB), L(NG, "bis 1.000 €", "bis 2.500 €")),
     "kartenmissbrauch": (i >= 1, L(None, BB, BB), L(NG, "nach Einbruch oder Raub bis 2.500 €", "nach Einbruch bis zur Versicherungssumme")),
     "sengschaeden": (i >= 1, L("VHB § 2 Nr. 9 b", BB, BB), L("nur als Folge eines Brandes", None, None)),
     "rauch_russ": (i >= 1, L(None, BB, BB), L(NG, None, "ohne allmähliche Einwirkung (Fogging)")),
     "anprall": (True, "VHB § 2 Nr. 7; " + BB, "Luftfahrzeuge und Fahrzeuganprall"),
     "aquarium_wasserbett": (True, "VHB § 4 Nr. 2 f", "Inhalt des Aquariums ausgeschlossen"),
     "gefriergut": (i >= 1, L(None, BB, BB), L(NG, "bis 2.500 €", None)),
     "rueckreise": (i >= 1, L(None, BB, BB), L(NG, "bis 2.500 €, ab 5.000 € Schaden", "bis 25.000 €, ab 5.000 € Schaden")),
     "elementar": (False, "VHB § 5", "nur wenn zusätzlich vereinbart"),
     "wertsachen": (L(20, 30, 100), L("VHB § 13 Nr. 2 a", BB, BB), None),
     "bargeld": (L(1500, 2500, 5000), L("VHB § 13 Nr. 2 b", BB, BB), None),
     "fahrrad_summe": (L("entfaellt", pz(2500), 100), L(None, BB, BB), L(None, "bis 2.500 €", "bis zur Versicherungssumme")),
     "ueberspannung_summe": (100, "VHB § 2", "keine eigene Grenze"),
     "aussenversicherung": (L(pz(20000), pz(25000), 100), L("VHB § 7 Nr. 6 a", BB, BB), L("bis 20.000 €", "bis 25.000 €", "bis zur Versicherungssumme")),
     "aussen_dauer": (L(6, 12, 12), L("VHB § 7 Nr. 1 b", BB, BB), None),
     "hotelkosten": (L(180, 365, 730), L("VHB § 8 Nr. 3", BB, BB), L("bis 6 Monate, 150 € je Tag", "bis 12 Monate, 250 € je Tag", "bis 2 Jahre, 250 € je Tag")),
     "diebstahl_kfz_summe": (L("entfaellt", 2500, REF_VS), L(None, BB, BB), L(None, None, "keine eigene Grenze")),
     "grobe_fahrlaessigkeit": (L(0, 100, 100), L("VHB § 34 Nr. 1 b", BB, BB), L("kein Verzicht, quotale Kürzung", "voller Verzicht", "voller Verzicht")),
     "unterversicherungsverzicht": (True, BB + " Teil III", "ohne Grenze, wenn vereinbart; sonst keine Kürzung bei Schäden bis 5.000 €"),
     "fahrrad_nachtzeit": (L("entfaellt", True, True), L(None, BB, BB), L(None, "keine Nachtzeitklausel", "keine Nachtzeitklausel")),
     "selbstbehalt": (0, "VHB § 31", "Selbstbeteiligung nur, wenn vereinbart"),
     "innovationsklausel": (i >= 1, L(None, BB, BB), L(NG, "Update-Garantie 5 Jahre", "Update-Garantie 5 Jahre")),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (i >= 2, L(None, BB, BB), L(NG, "nur Sofort-Schutz (Differenzdeckung bis 3 Jahre)", "Besserstellungs-Garantie gegenüber Vorvertrag, 5 Jahre")),
     "umzug": (12, "VHB § 11 Nr. 1", "bisherige Wohnung bis 12 Monate nach Umzugsbeginn"),
     "kuendigungsverzicht": (False, "VHB § 33", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "VHB 2025 plus Besondere Bedingungen je Tarif"),
     "transparenz_uebersicht": (True, None, "Leistungsvergleich der drei Tarife auf der Produktseite"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

WGV_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/hausrat.pdf",
               dokument="WGV Vertragsunterlagen Hausratversicherung (Teil A/B) und Infobroschüre Hausrat mit Leistungsübersicht BASIS/OPTIMAL/PLUS (Druck 4000-2501)", stand="2025-01", abgerufen="2026-12-16")
def wgv(st):
    i = ["basis", "optimal", "plus"].index(st)
    L = lambda *a: a[i]; LU = "Leistungsübersicht"
    return {
     "ueberspannung": (True, LU, L("durch Blitz", "durch Blitz", "auch Spannungsschwankungen")),
     "fahrrad": (False, LU, "nur mit Zusatzbaustein Fahrraddiebstahl"),
     "diebstahl_kfz": (i >= 1, LU if i else None, L(NG, "weltweit, Elektronik bis 2.500 €", "weltweit, Elektronik bis 5.000 €, Wertsachen 100 €")),
     "einfacher_diebstahl": (i >= 1, LU if i else None, L("nicht versichert", "Wäsche, Gartenmöbel, Kinderwagen, Krankenzimmer; weitere Sachen bis 1.000 €", "Wäsche, Gartenmöbel, Kinderwagen, Krankenzimmer, Arbeitsplatz; weitere Sachen bis 3.000 €")),
     "trickdiebstahl": (i >= 2, LU if i == 2 else None, L(NG, NG, "am Versicherungsort bis 5.000 €; Taschendiebstahl bis 2.000 €")),
     "phishing": (i >= 2, LU if i == 2 else None, L(NG, NG, "Pharming, Phishing, Skimming bis 10.000 €")),
     "kartenmissbrauch": (i >= 2, LU if i == 2 else None, L(NG, NG, "nach Einbruch oder Raub")),
     "sengschaeden": (i >= 1, LU if i else None, L(NG, None, None)),
     "rauch_russ": (i >= 1, LU if i else None, L(NG, None, None)),
     "anprall": (True, "AVB A.2", "Anprall oder Absturz von Luftfahrzeugen"),
     "aquarium_wasserbett": (True, "AVB A.5.1", "Leitungswasser aus Wasserbetten und Aquarien"),
     "gefriergut": (i >= 1, LU if i else None, L(NG, None, None)),
     "rueckreise": (i >= 1, LU if i else None, L(NG, None, None)),
     "elementar": (False, LU, "nur mit Baustein Weitere Elementargefahren"),
     "wertsachen": (L(20, 40, 50), LU, None),
     "bargeld": (L(1500, 3000, 5000), LU, None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, LU, "keine eigene Grenze"),
     "aussenversicherung": (L(10, 40, 100), LU, None),
     "aussen_dauer": (L(3, 12, 12), LU, None),
     "hotelkosten": (L(100, 999, 999), LU, L("bis 100 Tage, max. 100 € je Tag", "bis zur Wiederherstellung, max. 200 € je Tag", "bis zur Wiederherstellung, max. 200 € je Tag")),
     "diebstahl_kfz_summe": (L("entfaellt", REF_VS, REF_VS), LU if i else None, L(None, "keine eigene Grenze, Elektronik 2.500 €", "keine eigene Grenze, Elektronik 5.000 €")),
     "grobe_fahrlaessigkeit": (100, "AVB B.4.13.1", "voller Verzicht"),
     "unterversicherungsverzicht": (True, "AVB A.13.6", "bei korrekter Wohnfläche und mind. 650 € je m²"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, "AVB A.6.4", "Selbstbeteiligung nur bei Weiteren Elementargefahren"),
     "innovationsklausel": (i >= 2, "AVB A.21" if i == 2 else None, L(NG, NG, "Leistungs-Update-Garantie 5 Jahre")),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, "AVB B.4.2", "nur Vorleistung bei Streit mit dem Vorversicherer, keine Besserstellung"),
     "umzug": (2, "AVB A.12.1", None),
     "kuendigungsverzicht": (False, "AVB B.2.2.1", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "BASIS bis PLUS in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht je Tarif in der Infobroschüre"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

GEV_SRC = dict(url="https://www.gev-versicherung.de/downloads/pdf/TI-TIB-HR-Direkt-2024.pdf",
               dokument="GEV Tarifinformation Hausrat Direkt (VHB 2024 Home, Stand 03/24) mit AB-HR-VHB Top/Max 2024", stand="2024-03", abgerufen="2026-12-16")
def gev(st):
    i = ["smart", "top", "max"].index(st)
    L = lambda *a: a[i]; TI = "Tarifinformation"
    return {
     "ueberspannung": (True, TI, None),
     "fahrrad": (False, TI, "nur mit Modul Fahrraddiebstahl (bis 20.000 €)"),
     "diebstahl_kfz": (True, TI, L("bis 300 €", "aus verschlossenen Fahrzeugen, Wertsachen 500 €", "aus verschlossenen Fahrzeugen, Wertsachen 500 €")),
     "einfacher_diebstahl": (i >= 1, TI if i else None, L("nicht versichert", "Sachen auf dem Versicherungsgrundstück bis 5.000 €", "Grundstück, Kinderwagen, Rollstühle, Gehhilfen")),
     "trickdiebstahl": (i >= 1, TI if i else None, L(NG, "bis 3.000 €", "bis 5.000 €")),
     "phishing": (i >= 2, TI if i == 2 else None, L(NG, NG, "bis 3.000 €")),
     "kartenmissbrauch": (i >= 1, TI if i else None, L(NG, "bis 2.000 €", "bis 5.000 €")),
     "sengschaeden": (True, TI, L("bis 2.000 €", None, None)),
     "rauch_russ": (True, TI, L("bis 2.000 €", None, None)),
     "anprall": (True, TI, "Anprall von Luftfahrzeugen"),
     "aquarium_wasserbett": (True, TI, None),
     "gefriergut": (True, TI, "Stromausfall und Geräteversagen"),
     "rueckreise": (i >= 1, TI if i else None, L(NG, "bis 5.000 €", "bis 10.000 €")),
     "elementar": (False, TI, "nur mit Modul Elementar (10 % SB, mind. 500 €)"),
     "wertsachen": (L(20, 30, 40), TI, None),
     "bargeld": (L(500, 1000, 3000), TI, None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, TI, "keine eigene Grenze"),
     "aussenversicherung": (L(10, 50, 100), TI, None),
     "aussen_dauer": (L(3, 6, 12), TI, None),
     "hotelkosten": (L(100, 200, 999), TI, L("75 € je Tag, max. 100 Tage", "100 € je Tag, max. 200 Tage", "ohne Tages- und Zeitgrenze")),
     "diebstahl_kfz_summe": (L(300, O, O), TI if i == 0 else None, L(None, "Spaltenzuordnung in der Übersicht unklar", "Spaltenzuordnung in der Übersicht unklar")),
     "grobe_fahrlaessigkeit": (pz(1000), TI, L("Herbeiführung bis 1.000 €", "Herbeiführung bis 1.000 €; Obliegenheiten bis 3.000 €", "Herbeiführung bis 1.000 €; Obliegenheiten bis 5.000 €")),
     "unterversicherungsverzicht": (True, TI, "bei 650 € je m² Wohnfläche"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, TI, "Selbstbeteiligung wählbar gegen Rabatt"),
     "innovationsklausel": (True, TI, None),
     "mindeststandard_garantie": (i >= 1, TI if i else None, L(NG, "GDV-Mindeststandard", "GDV-Mindeststandard")),
     "besserstellung_vorversicherer": (i >= 2, TI if i == 2 else None, L(NG, NG, "Besitzstandsgarantie")),
     "umzug": (L(2, 3, 3), TI, None),
     "kuendigungsverzicht": (False, TI, "Versicherer kann nach Schadenfall kündigen"),
     "transparenz_ein_werk": (False, None, "VHB 2024 Home mit eigenen Bedingungen je Linie"),
     "transparenz_uebersicht": (True, None, "Tarifinformation mit Vergleich Smart/Top/Max"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ZUR_SRC = dict(url="https://www.zurich.de/-/media-assets/project/zurich-headless/germany/br/documents/prospekte-broschueren/hausratversicherung_leistungsuebersicht_2026_04.pdf",
               dokument="Zurich Leistungsübersicht Hausratversicherung PrivatSchutz Basis/Top (04/2026)", stand="2026-04", abgerufen="2026-12-16")
def zur(top):
    E = lambda a, b: a if top else b; LU = "Leistungsübersicht"
    return {
     "ueberspannung": (True, LU, "ohne Grenze"),
     "fahrrad": (False, LU, "nur mit Baustein Fahrraddiebstahl"),
     "diebstahl_kfz": (top, LU if top else None, E("bis 5.000 €", NG)),
     "einfacher_diebstahl": (top, LU if top else None, E("Wäsche und Kleidung auf dem Grundstück", "nicht versichert")),
     "trickdiebstahl": (top, LU if top else None, E("bis 2.000 €", NG)),
     "phishing": (top, LU if top else None, E("bis 1.000 €", NG)),
     "kartenmissbrauch": (top, LU if top else None, E("bis 1.000 €", NG)),
     "sengschaeden": (True, LU, None),
     "rauch_russ": (True, LU, None),
     "anprall": (True, LU, "auch Drohnen"),
     "aquarium_wasserbett": (True, LU, E(None, "bis 500 €")),
     "gefriergut": (True, LU, None),
     "rueckreise": (top, LU if top else None, E(None, NG)),
     "elementar": (False, LU, "einschließbar"),
     "wertsachen": (E(pz(50000), pz(15000)), LU, E("50.000 € summarisch, erhöhbar", "15.000 € summarisch, erhöhbar")),
     "bargeld": (E(2000, 1000), LU, None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, LU, "keine eigene Grenze"),
     "aussenversicherung": (E(pz(40000), pz(7500)), LU, E("bis 40.000 €", "bis 7.500 €")),
     "aussen_dauer": (E(6, 3), LU, E("180 Tage", "90 Tage")),
     "hotelkosten": (E(730, 100), LU, E("bis 2 Jahre, 250 € je Tag", "bis 100 Tage, 100 € je Tag")),
     "diebstahl_kfz_summe": (E(5000, "entfaellt"), LU if top else None, None),
     "grobe_fahrlaessigkeit": (E(100, 0), LU, E("voller Verzicht", "kein Verzicht")),
     "unterversicherungsverzicht": (O, None, None),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, LU, "Selbstbeteiligung wählbar"),
     "innovationsklausel": (True, LU, None),
     "mindeststandard_garantie": (top, LU if top else None, E("GDV-Mindeststandard", NG)),
     "besserstellung_vorversicherer": (top, LU if top else None, E("Besitzstand", NG)),
     "umzug": (3, LU, None),
     "kuendigungsverzicht": (O, None, None),
     "transparenz_ein_werk": (True, None, "Basis und Top in einem Deckungskonzept"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht Basis/Top"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

BGV_SRC = dict(url="https://media.bgv.de/cmsmedia/cmsmedia-www21/verbraucherinfos/privat/f9632-verbraucherinformation-hausrat.pdf",
               dokument="BGV Verbraucherinformation Hausrat (VHB 2024, F 9632, Stand 09/2024) mit Tarifübersicht Klassik/Exklusiv", stand="2024-09", abgerufen="2026-12-16")
def bgv(ex):
    E = lambda a, b: a if ex else b; V = "VHB"
    return {
     "ueberspannung": (True, V + " 3.4", E("bis zur Versicherungssumme", "bis 10.000 €")),
     "fahrrad": (False, V + " 7", "nur mit Zusatz Fahrraddiebstahl"),
     "diebstahl_kfz": (ex, V + " 4.2.1" if ex else None, E("nach Aufbruch, Elektronik 5.000 €, Wertsachen 200 €", NG)),
     "einfacher_diebstahl": (True, V + " 4.3", E("Wäsche bis zur Versicherungssumme, Krankenhaus 5.000 €", "Wäsche bis 1.000 €, Krankenhaus 1.000 €")),
     "trickdiebstahl": (ex, V + " 4.2.7" if ex else None, E("bis 5.000 €", NG)),
     "phishing": (False, V + " 11", "nur mit Zusatz Onlineschutz (bis 10.000 €)"),
     "kartenmissbrauch": (True, V + " 4.2.5", E("bis 5.000 €", "bis 1.000 €")),
     "sengschaeden": (True, V + " 3.10", E(None, "bis 2.500 €")),
     "rauch_russ": (True, V + " 3.11", E(None, "bis 2.500 €")),
     "anprall": (True, V + " 3.7/3.8", "Luftfahrzeuge und Fahrzeuganprall"),
     "aquarium_wasserbett": (True, V + " 5.1.1", None),
     "gefriergut": (True, V + " 12.28", E("bis 5.000 €, auch Medikamente", "bis 1.000 €")),
     "rueckreise": (True, V + " 12.15", E(None, "bis 2.000 €")),
     "elementar": (False, V + " 6", "nur wenn vereinbart"),
     "wertsachen": (E(50, 20), V + " 24.3", None),
     "bargeld": (E(5000, 1500), V + " 24.3", None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (E(100, pz(10000)), V + " 3.4", E("bis zur Versicherungssumme", "bis 10.000 €")),
     "aussenversicherung": (E(pz(30000), pz(20000)), V + " 18.1", E("bis 30.000 €", "bis 20.000 €")),
     "aussen_dauer": (E(12, 6), V + " 18.1", None),
     "hotelkosten": (E(365, 180), V + " 12.3", E("300 € je Tag, bis 365 Tage", "200 € je Tag, bis 180 Tage")),
     "diebstahl_kfz_summe": (E(5000, "entfaellt"), V + " 4.2.1" if ex else None, E("Elektronik bis 5.000 €", None)),
     "grobe_fahrlaessigkeit": (pz(5000), V + " 31.2", "Verzicht bei Schäden bis 5.000 €"),
     "unterversicherungsverzicht": (True, V + " 23.5", None),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, V + " 22", "Selbstbeteiligung nur, wenn vereinbart"),
     "innovationsklausel": (ex, V + " 35" if ex else None, E("Leistungs-Update-Garantie", "nur Exklusiv")),
     "mindeststandard_garantie": (True, V + " 34", "GDV-Leistungsgarantie"),
     "besserstellung_vorversicherer": (ex, V + " 36" if ex else None, E("Vorversicherungsgarantie, 5 Jahre", "nur Exklusiv")),
     "umzug": (3, V + " 21.1", None),
     "kuendigungsverzicht": (False, V + " 32.4", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Klassik und Exklusiv in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Tarifübersicht Klassik/Exklusiv"),
     "transparenz_verstaendlich": ("gut", None, "Fragen-Antwort-Gliederung in Sie-Form"),
    }

ALZ_SRC = dict(url="https://goa-eportale.allianz.de/PSV/--2/PSV--2510Z0.pdf.download.pdf",
               dokument="Allianz Hausratversicherung, Versicherungsbedingungen Smart (PSV--2509Z0), Komfort (PSV--2510Z0) und Premium (PSV--2511Z0), jeweils 10/2026; Leistungsvergleich allianz.de", stand="2026-10", abgerufen="2026-12-16")
def alz(st):
    i = ["smart", "komfort", "premium"].index(st)
    L = lambda *a: a[i]; B = L("PSV--2509Z0", "PSV--2510Z0", "PSV--2511Z0")
    return {
     "ueberspannung": (True, B + " 2.2.1", "Kurzschluss und Überspannung bei Gewitter"),
     "fahrrad": (False, B, "nur mit Zusatzbaustein Fahrradschutz"),
     "diebstahl_kfz": (True, B + L(" 2.2.8", " 2.2.8", " 2.2.6"), L("Wertsachen 500 €, Elektronik 1.000 €", "Wertsachen 1.000 €, Elektronik 2.500 €", "Wertsachen 1.000 €, Elektronik 30.000 €")),
     "einfacher_diebstahl": (True, B + " 2.2.7", L("bis 1.000 €", "bis 5.000 €", "bis 30.000 €")),
     "trickdiebstahl": (True, B + " 2.2.7", L("als einfacher Diebstahl bis 1.000 €", "als einfacher Diebstahl bis 5.000 €", "als einfacher Diebstahl bis 30.000 €")),
     "phishing": (False, B, "nur mit Zusatzbaustein Internetschutz (bis 10.000 €)"),
     "kartenmissbrauch": (i >= 1, B + " 2.3.1" if i else None, L("nur mit Zusatzbaustein Internetschutz", "nach Einbruch oder Raub bis 5.000 €", "nach Einbruch oder Raub bis 30.000 €")),
     "sengschaeden": (True, B + " 2.2.1", None),
     "rauch_russ": (True, B + " 2.2.1", None),
     "anprall": (True, B + L(" 2.2.10", " 2.2.10", " 2.2.8"), L("Straßen-, Schienen-, Wasser- und Luftfahrzeuge", "Straßen-, Schienen-, Wasser- und Luftfahrzeuge", "über Allgefahrendeckung")),
     "aquarium_wasserbett": (True, B + " 2.2.2", None),
     "gefriergut": (True, B + L(" 2.2.6", " 2.2.6", " 2.2.8"), L("bis 1.000 €", "Stromausfall und Gerätedefekt", "über Allgefahrendeckung")),
     "rueckreise": (True, B + " 2.3.1", "angemessene Fahrtmehrkosten ab 1.000 € Schaden"),
     "elementar": (i >= 2, B + L("", "", " 2.2.7"), L("nur mit Zusatzbaustein Extremwetterschutz", "nur mit Zusatzbaustein Extremwetterschutz", "enthalten, 7 Tage Wartezeit für Überschwemmung")),
     "wertsachen": (L(30, 40, 50), B + " 2.4.2.2", L("max. 60.000 €", None, "max. 200.000 €")),
     "bargeld": (L(2000, 2000, 5000), B + " 2.4.2.2", None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, B + " 2.2.1", "keine eigene Grenze"),
     "aussenversicherung": (L(30, 40, 50), B + " 3.2", L(None, None, "max. 150.000 €")),
     "aussen_dauer": (12, B + " 3.2", "weltweit"),
     "hotelkosten": (730, B + " 2.3.1", "bis 24 Monate"),
     "diebstahl_kfz_summe": (L(1000, 2500, 30000), B + L(" 2.2.8", " 2.2.8", " 2.2.6"), "Grenze für Elektronik"),
     "grobe_fahrlaessigkeit": (100, B + L(" 2.4.3", " 2.4.3", " 2.4.5"), "volle Leistung bei grob fahrlässiger Herbeiführung"),
     "unterversicherungsverzicht": (True, B + " 4.4", L("ab 650 € je m²", "ab 650 € je m²", "ab 900 € je m²")),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, B + " 4.7", L("nur wenn vereinbart", "nur bei Beschädigungen aller Art 150 €", "nur bei Elektronik 150 €")),
     "innovationsklausel": (False, B + " 8.4", "nur Umstellung auf neue Bedingungen, keine automatische Update-Garantie"),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, B + " 4.11.3", "nur Leistung bei unklarem Schadenzeitpunkt"),
     "umzug": (3, B + " 6.1.1", None),
     "kuendigungsverzicht": (False, B + " 8.5", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "eigenes Bedingungswerk je Tarif"),
     "transparenz_uebersicht": (True, None, "Leistungsvergleich auf allianz.de"),
     "transparenz_verstaendlich": ("gut", None, "Du-/Sie-Form mit Beispielen und Hinweisen"),
    }

DEVK_SRC = dict(url="https://www.devk.de/media/content/download/produkte/hauswohnen/DEVK-Hausrat-Kundeninfo-41018-2024-08.pdf",
                dokument="DEVK Kundeninformation Hausratversicherung (SV 400 41018/08/2024, Bedingungen Stand 01.06.2024) mit Produktbeschreibung Basis/Komfort/Premium", stand="2024-06", abgerufen="2026-12-16")
def devk(st):
    i = ["basis", "komfort", "premium"].index(st)
    L = lambda *a: a[i]; PB = "Produktbeschreibung"
    return {
     "ueberspannung": (True, "Ziffer 1.1", None),
     "fahrrad": (False, "Ziffer 14.1", "nur mit Zusatzdeckung Fahrrad"),
     "diebstahl_kfz": (True, "Ziffer 1.2.2.1", L("bis 1.000 €", "bis 2.000 €", "bis zur Versicherungssumme")),
     "einfacher_diebstahl": (True, PB, L("Waschmaschinen in Gemeinschaftsräumen, Garteninventar bis 500 €", "Garteninventar bis zur Versicherungssumme, Kinderwagen 500 €", "Garteninventar bis zur Versicherungssumme, Kinderwagen 5.000 €")),
     "trickdiebstahl": (i >= 1, "Ziffer 1.2.2.9" if i else None, L(NG, "Bargeld und Wertsachen bis 500 €", "Bargeld und Wertsachen bis 1.500 €")),
     "phishing": (i >= 1, "Ziffer 1.6.5" if i else None, L(NG, "bis 5.000 €", "bis zur Versicherungssumme")),
     "kartenmissbrauch": (True, PB, L("bis 250 €", "bis 1.000 €", "bis 3.000 €")),
     "sengschaeden": (True, PB, L("bis 1.000 €", "bis 2.000 €", None)),
     "rauch_russ": (True, "Ziffer 1.1", None),
     "anprall": (True, "Ziffer 1.1", "Anprall von (Luft-)Fahrzeugen"),
     "aquarium_wasserbett": (True, "Ziffer 1.3", None),
     "gefriergut": (True, PB, None),
     "rueckreise": (i >= 1, PB if i else None, L(NG, "bis 5.000 €, ab 5.000 € Schaden", "bis 10.000 €, ab 5.000 € Schaden")),
     "elementar": (False, PB, "nur wenn vereinbart"),
     "wertsachen": (L(20, 30, 40), PB, None),
     "bargeld": (L(1000, 2000, 3000), PB, None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, PB, "keine eigene Grenze"),
     "aussenversicherung": (L(20, 30, 40), PB, None),
     "aussen_dauer": (L(6, 9, 12), PB, None),
     "hotelkosten": (L(50, 150, 200), PB, L("50 € je Tag, 50 Tage", "150 € je Tag, 150 Tage", "200 € je Tag, 200 Tage")),
     "diebstahl_kfz_summe": (L(1000, 2000, REF_VS), "Ziffer 1.2.2.1", L(None, None, "bis zur Versicherungssumme")),
     "grobe_fahrlaessigkeit": (L(pz(10000), 100, 100), L("Ziffer 6.1.2", "Ziffer 6.1.3", "Ziffer 6.1.3"), L("bis 10.000 € Schadenhöhe", "voller Verzicht", "voller Verzicht")),
     "unterversicherungsverzicht": (False, "Ziffer 7.7", "nur kein Abzug bei Schäden bis 2.000 €"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, None, "Selbstbeteiligung nur bei Elementar, wenn vereinbart"),
     "innovationsklausel": (True, "Ziffer 22", "Leistungsupdate-Garantie"),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, "Ziffer 1.6.8", "nur Differenzdeckung"),
     "umzug": (2, "Ziffer 11", None),
     "kuendigungsverzicht": (O, None, None),
     "transparenz_ein_werk": (True, None, "Basis bis Premium in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Produktbeschreibung mit Tarifvergleich"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

AMM_SRC = dict(url="https://ammerlaender-versicherung.de/magnoliaPublic/dam/jcr:a9dd3900-5cce-4ed7-81aa-27d7baace5d1/Kundeninformation%20zum%20Comfort-Schutz.pdf",
               dokument="Ammerländer Kundeninformation zum Comfort-Schutz (Hausrat, VHB 2022, Stand 03/2026)", stand="2026-03", abgerufen="2026-12-16")
def amm():
    KI = "Kundeninformation Leistungsübersicht"
    return {
     "ueberspannung": (True, KI, "Blitz einschl. Überspannung"),
     "fahrrad": (False, KI, "nur mit Einschluss Fahrrad"),
     "diebstahl_kfz": (True, KI, "weltweit bis 3.000 €"),
     "einfacher_diebstahl": (True, KI, "u. a. Reisegepäck bis 1 % der Versicherungssumme"),
     "trickdiebstahl": (True, KI, "am Versicherungsort bis 2.500 €"),
     "phishing": (True, KI, "Cyber-Schutz bis 2.500 €"),
     "kartenmissbrauch": (True, KI, "nach Einbruch bis 2.500 €"),
     "sengschaeden": (True, KI, None),
     "rauch_russ": (True, KI, None),
     "anprall": (True, KI, "Luft-, Schienen-, Wasser- und Straßenfahrzeuge"),
     "aquarium_wasserbett": (True, KI, "Inhalt des Aquariums ausgeschlossen"),
     "gefriergut": (True, KI, "nur bei Netzausfall, nicht bei Geräteversagen"),
     "rueckreise": (True, KI, "bis 3.000 €"),
     "elementar": (False, KI, "nur mit Baustein Elementar"),
     "wertsachen": (100, KI, "bis zur Versicherungssumme, Schmuck 40.000 €"),
     "bargeld": (3000, KI, None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, KI, "keine eigene Grenze"),
     "aussenversicherung": (50, KI, None),
     "aussen_dauer": (12, KI, None),
     "hotelkosten": (365, KI, "bis 12 Monate, 100 € je Tag"),
     "diebstahl_kfz_summe": (3000, KI, None),
     "grobe_fahrlaessigkeit": (100, KI, "Verzicht auf die Einrede der groben Fahrlässigkeit"),
     "unterversicherungsverzicht": (True, "VHB § 9 Nr. 3", "erweitert: Kleinschäden bis 1 % der Versicherungssumme"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, KI, "nur einzelne Selbstbeteiligungen, z. B. 250 € bei Niederschlag"),
     "innovationsklausel": (True, KI, None),
     "mindeststandard_garantie": (True, KI, "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse"),
     "besserstellung_vorversicherer": (False, KI, "Besitzstandsgarantie nicht enthalten"),
     "umzug": (3, KI, "90 Tage"),
     "kuendigungsverzicht": (False, KI, "Kündigung nach Schadenfall möglich"),
     "transparenz_ein_werk": (False, None, "VHB 2022 plus Besondere Bedingungen"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht in der Kundeninformation"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

RUV_SRC = dict(url="https://www.ruv.de/dam/jcr:ad41bf3b-b039-43b4-ad19-ff70ae96e839/privatpolice-hausrat-leistungsuebersicht-oas.2026-06-09-09-48-25.pdf",
               dokument="R+V PrivatPolice Hausrat, Leistungsübersicht (IdNr. 324181, 07/2026) und Leistungsvergleich classic/comfort/premium auf ruv.de/hausratversicherung", stand="2026-07", abgerufen="2026-12-16")
def ruv(st):
    i = ["classic", "comfort", "premium"].index(st)
    L = lambda *a: a[i]; LV = "Leistungsvergleich ruv.de"; LU = "Leistungsübersicht"
    return {
     "ueberspannung": (True, LU, "Blitz und Überspannung"),
     "fahrrad": (False, LV, "nur mit Zusatzbaustein Fahrraddiebstahl"),
     "diebstahl_kfz": (i >= 1, LV if i else None, L(NG, "unbegrenzt, Elektronik und Wertsachen bis 500 €", "unbegrenzt, Elektronik und Wertsachen bis 1.000 €")),
     "einfacher_diebstahl": (True, LV, L("Gartengeräte, Kinderwagen, Waschmaschinen bis 500 €", "bis 2.000 €", "unbegrenzt, auch Schule/Universität")),
     "trickdiebstahl": (i >= 1, LV if i else None, L(NG, "bis 2.000 €", "bis 10.000 €")),
     "phishing": (False, LV, "nur mit Zusatzbaustein SicherOnline"),
     "kartenmissbrauch": (i >= 1, LV if i else None, L(NG, "bis 2.000 €", "bis 5.000 €")),
     "sengschaeden": (True, LV, L("bis 500 €", "bis 3.000 €", "unbegrenzt")),
     "rauch_russ": (True, LV, None),
     "anprall": (True, LU, "Anprall von Luftfahrzeugen"),
     "aquarium_wasserbett": (True, LV, None),
     "gefriergut": (True, LU, L("bis 1.000 €", "bis 2.000 €", "bis 5.000 €")),
     "rueckreise": (True, LU, L("bis 5.000 €", "bis 5.000 €", "bis 10.000 €")),
     "elementar": (False, LV, "nur mit Zusatzbaustein Naturgefahren Plus"),
     "wertsachen": (L(pz(20000), pz(25000), pz(25000)), LV, L("200 € je m² (Referenz 100 m²)", "200 € je m², mind. 25.000 €", "200 € je m², mind. 25.000 €")),
     "bargeld": (L(1500, 2000, 5000), LV, None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, LU, "keine eigene Grenze"),
     "aussenversicherung": (L(pz(20000), pz(30000), 100), LV, L("bis 20.000 €", "bis 30.000 €", "bis 100.000 €")),
     "aussen_dauer": (L(6, 12, 12), LV, None),
     "hotelkosten": (L(200, 300, 999), LV, L("200 € je Tag, max. 200 Tage", "300 € je Tag, max. 300 Tage", "300 € je Tag bis zur Wiederbewohnbarkeit")),
     "diebstahl_kfz_summe": (L("entfaellt", REF_VS, REF_VS), LV if i else None, L(None, "unbegrenzt, Elektronik 500 €", "unbegrenzt, Elektronik 1.000 €")),
     "grobe_fahrlaessigkeit": (100, LV, "Verzicht auf die Einrede, nicht bei Sicherheitsvorschriften"),
     "unterversicherungsverzicht": (True, LU, "bei korrekter Wohnfläche"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, LV, "keine oder 150 € wählbar"),
     "innovationsklausel": (True, LV, "Innovations-Garantie"),
     "mindeststandard_garantie": (True, LV, "Leistungsgarantie gegenüber GDV-Musterbedingungen"),
     "besserstellung_vorversicherer": (i >= 2, LV if i == 2 else None, L(NG, NG, "Besitzstands-Garantie (Mehrleistungen des Vorvertrags)")),
     "umzug": (2, LU, None),
     "kuendigungsverzicht": (O, None, None),
     "transparenz_ein_werk": (False, None, "eigene Verbraucherinformation je Tarif"),
     "transparenz_uebersicht": (True, None, "Leistungsvergleich und Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

SI_SRC = dict(url="https://signal-iduna.de/content/dam/si-documents/5/53/hausrat-avb/versicherungsbedingungen_hausrat_premium.pdf.coredownload.inline.pdf",
              dokument="SIGNAL IDUNA Versicherungsbedingungen Hausrat VHR 2018 Pur (5312005), Basis (5312105), Premium (5312205), Stand 03/2025; Tariftabelle signal-iduna.de/produkte/hausratversicherung", stand="2025-03", abgerufen="2026-12-16")
def si(st):
    i = ["pur", "basis", "premium"].index(st)
    L = lambda *a: a[i]; TT = "Tariftabelle"; V = "VHR 2018 " + L("Pur", "Basis", "Premium")
    return {
     "ueberspannung": (True, TT, L("bis 1.000 €", None, None)),
     "fahrrad": (False, V, "einfacher Fahrraddiebstahl nicht geregelt, nur Einbruchdiebstahl"),
     "diebstahl_kfz": (i >= 2, V + " § 5a Nr. 3" if i == 2 else None, L(NG, NG, "nach Aufbruch, bis 1.000 €")),
     "einfacher_diebstahl": (i >= 2, TT if i == 2 else None, L("nicht versichert", "nicht versichert", "auf dem Grundstück bis 5.000 €, Arbeitsplatz 1.000 €")),
     "trickdiebstahl": (i >= 2, TT if i == 2 else None, L(NG, NG, "Taschen- und Trickdiebstahl bis 1.000 €")),
     "phishing": (i >= 1, V + " § 5a" if i else None, L(NG, "bis 500 €", "bis 1.000 €")),
     "kartenmissbrauch": (i >= 1, V + " § 5a" if i else None, L("nur geladene Beträge als Wertsachen", "Skimming bis 500 €", "nach Diebstahl bis 1.000 €")),
     "sengschaeden": (i >= 1, TT if i else None, L(NG, "bis 2.000 €", None)),
     "rauch_russ": (i >= 1, TT if i else None, L(NG, "bis 2.000 €", None)),
     "anprall": (True, V + " § 4", "Fahrzeuge und Luftfahrzeuge"),
     "aquarium_wasserbett": (True, TT, None),
     "gefriergut": (i >= 2, TT if i == 2 else None, L(NG, NG, None)),
     "rueckreise": (i >= 2, V + " § 2 Nr. 1.10" if i == 2 else None, L(NG, NG, "ab 5.000 € Schaden")),
     "elementar": (False, TT, "nur mit Zusatzbaustein"),
     "wertsachen": (L(pz(7500), pz(15000), pz(50000)), TT, L("75 € je m² (Referenz 100 m²)", "150 € je m²", "500 € je m²")),
     "bargeld": (L(500, 2000, 4000), TT, None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (L(pz(1000), 100, 100), TT, L("bis 1.000 €", "keine eigene Grenze", "keine eigene Grenze")),
     "aussenversicherung": (L(pz(7500), pz(15000), pz(50000)), TT, L("75 € je m²", "150 € je m²", "500 € je m²")),
     "aussen_dauer": (L(3, 6, 999), TT, L(None, None, "zeitlich unbegrenzt")),
     "hotelkosten": (L(100, 100, 365), TT, L("75 € je Tag, 100 Tage", "150 € je Tag, 100 Tage", "500 € je Tag, 365 Tage")),
     "diebstahl_kfz_summe": (L("entfaellt", "entfaellt", 1000), V + " § 5a" if i == 2 else None, None),
     "grobe_fahrlaessigkeit": (L(pz(2500), pz(10000), 100), TT, L("bis 2.500 €", "bis 10.000 €", "unbegrenzt")),
     "unterversicherungsverzicht": (True, TT, "bei korrekter Wohnfläche"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, None, "keine Selbstbeteiligung im Standard"),
     "innovationsklausel": (i >= 1, V + " § 18 Nr. 8" if i else None, L(NG, "Innovationsgarantie", "Innovationsgarantie")),
     "mindeststandard_garantie": (True, V + " § 18 Nr. 7", "GDV-Garantie (VHB 2016)"),
     "besserstellung_vorversicherer": (i >= 2, V + " § 18 Nr. 9" if i == 2 else None, L(NG, NG, "Mehrleistungen des direkten Vorvertrags")),
     "umzug": (2, V + " § 11 Nr. 1", None),
     "kuendigungsverzicht": (False, V + " § 25", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "eigenes Bedingungswerk je Tarif"),
     "transparenz_uebersicht": (True, None, "Tariftabelle auf der Produktseite"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

TARIFE = [
 T(id="huk-hausrat-basis", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Hausratversicherung", tarif="Basis", stufe="basis", quelle=HUK_SRC, k=huk("basis")),
 T(id="huk-hausrat-classic", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Hausratversicherung", tarif="Classic", stufe="komfort", quelle=HUK_SRC, k=huk("classic")),
 T(id="huk-hausrat-classic-plus", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Hausratversicherung", tarif="Classic mit HR PLUS", stufe="premium", quelle=HUK_SRC, k=huk("plus"), hinweis="Classic mit Zusatzbaustein Hausrat PLUS."),
 T(id="vrk-hausrat-basis", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Hausratversicherung", tarif="Basis", stufe="basis", quelle=VRK_SRC, k=huk("basis"), hinweis="Gleicher Bedingungsaufbau wie HUK-COBURG (VHB 2024)."),
 T(id="vrk-hausrat-classic", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Hausratversicherung", tarif="Classic", stufe="komfort", quelle=VRK_SRC, k=huk("classic"), hinweis="Gleicher Bedingungsaufbau wie HUK-COBURG (VHB 2024)."),
 T(id="vrk-hausrat-classic-plus", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Hausratversicherung", tarif="Classic mit HR PLUS", stufe="premium", quelle=VRK_SRC, k=huk("plus"), hinweis="Classic mit Zusatzbaustein Hausrat PLUS; gleicher Bedingungsaufbau wie HUK-COBURG (VHB 2024)."),
 T(id="vhv-hausrat-klassik-garant", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Hausratversicherung", tarif="KLASSIK-GARANT", stufe="komfort", quelle=VHV_SRC, k=vhv(False)),
 T(id="vhv-hausrat-klassik-garant-exklusiv", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Hausratversicherung", tarif="KLASSIK-GARANT mit EXKLUSIV", stufe="premium", quelle=VHV_SRC, k=vhv(True), hinweis="KLASSIK-GARANT mit Zusatzbaustein EXKLUSIV."),
 T(id="vgh-hausrat-basis", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Hausratversicherung", tarif="Basispaket", stufe="basis", quelle=VGH_SRC, k=vgh("basis"), hinweis="Werte aus der Leistungsübersicht M1 1.060 (gültig ab 11.05.2024) und den Bedingungen FS 3.65."),
 T(id="vgh-hausrat-komfort", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Hausratversicherung", tarif="Komfortpaket", stufe="komfort", quelle=VGH_SRC, k=vgh("komfort"), hinweis="Werte aus der Leistungsübersicht M1 1.060 (gültig ab 11.05.2024) und den Bedingungen FS 3.65."),
 T(id="vgh-hausrat-premium", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Hausratversicherung", tarif="Premiumpaket", stufe="premium", quelle=VGH_SRC, k=vgh("premium"), hinweis="Werte aus der Leistungsübersicht M1 1.060 (gültig ab 11.05.2024) und den Bedingungen FS 3.65."),
 T(id="arag-hausrat-basis", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Hausrat-Schutz", tarif="Basis", stufe="basis", quelle=ARAG_SRC, k=arag("basis")),
 T(id="arag-hausrat-komfort", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Hausrat-Schutz", tarif="Komfort", stufe="komfort", quelle=ARAG_SRC, k=arag("komfort")),
 T(id="arag-hausrat-premium", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Hausrat-Schutz", tarif="Premium", stufe="premium", quelle=ARAG_SRC, k=arag("premium")),
 T(id="bayerische-hausrat-smart", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Hausratversicherung 2025", tarif="Smart", stufe="basis", quelle=BAY_SRC, k=bay("smart")),
 T(id="bayerische-hausrat-komfort", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Hausratversicherung 2025", tarif="Komfort", stufe="komfort", quelle=BAY_SRC, k=bay("komfort")),
 T(id="bayerische-hausrat-prestige", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Hausratversicherung 2025", tarif="Prestige", stufe="komfort", quelle=BAY_SRC, k=bay("prestige")),
 T(id="bayerische-hausrat-prestige-plus", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Hausratversicherung 2025", tarif="Prestige Plus", stufe="premium", quelle=BAY_SRC, k=bay("prestige-plus")),
 T(id="haftpflichtkasse-hausrat-einfach-besser", gesellschaft="haftpflichtkasse", anbieter="Haftpflichtkasse", produkt="Hausratversicherung", tarif="Einfach Besser", stufe="komfort", quelle=HK_SRC, k=hk(False)),
 T(id="haftpflichtkasse-hausrat-einfach-komplett", gesellschaft="haftpflichtkasse", anbieter="Haftpflichtkasse", produkt="Hausratversicherung", tarif="Einfach Komplett", stufe="premium", quelle=HK_SRC, k=hk(True)),
 T(id="wuerttembergische-hausrat-kompakt", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Hausratversicherung", tarif="KompaktSchutz", stufe="basis", quelle=WUE_SRC, k=wue("kompakt")),
 T(id="wuerttembergische-hausrat-komfort", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Hausratversicherung", tarif="KomfortSchutz", stufe="komfort", quelle=WUE_SRC, k=wue("komfort")),
 T(id="wuerttembergische-hausrat-premium", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Hausratversicherung", tarif="PremiumSchutz", stufe="premium", quelle=WUE_SRC, k=wue("premium")),
 T(id="wgv-hausrat-basis", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Hausratversicherung", tarif="BASIS", stufe="basis", quelle=WGV_SRC, k=wgv("basis")),
 T(id="wgv-hausrat-optimal", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Hausratversicherung", tarif="OPTIMAL", stufe="komfort", quelle=WGV_SRC, k=wgv("optimal")),
 T(id="wgv-hausrat-plus", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Hausratversicherung", tarif="PLUS", stufe="premium", quelle=WGV_SRC, k=wgv("plus")),
 T(id="gev-hausrat-smart", gesellschaft="grundeigentumer-versicherung", anbieter="GEV", produkt="Hausratversicherung Home", tarif="Smart", stufe="basis", quelle=GEV_SRC, k=gev("smart")),
 T(id="gev-hausrat-top", gesellschaft="grundeigentumer-versicherung", anbieter="GEV", produkt="Hausratversicherung Home", tarif="Top", stufe="komfort", quelle=GEV_SRC, k=gev("top")),
 T(id="gev-hausrat-max", gesellschaft="grundeigentumer-versicherung", anbieter="GEV", produkt="Hausratversicherung Home", tarif="Max", stufe="premium", quelle=GEV_SRC, k=gev("max")),
 T(id="zurich-hausrat-privatschutz-basis", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="Hausratversicherung PrivatSchutz", tarif="Basis", stufe="basis", quelle=ZUR_SRC, k=zur(False)),
 T(id="zurich-hausrat-privatschutz-top", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="Hausratversicherung PrivatSchutz", tarif="Top", stufe="premium", quelle=ZUR_SRC, k=zur(True)),
 T(id="bgv-hausrat-klassik", gesellschaft="bgv-versicherung-ag", anbieter="BGV", produkt="Hausratversicherung", tarif="Klassik", stufe="komfort", quelle=BGV_SRC, k=bgv(False)),
 T(id="bgv-hausrat-exklusiv", gesellschaft="bgv-versicherung-ag", anbieter="BGV", produkt="Hausratversicherung", tarif="Exklusiv", stufe="premium", quelle=BGV_SRC, k=bgv(True)),
 T(id="allianz-hausrat-smart", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Hausratversicherung", tarif="Smart", stufe="basis", quelle=ALZ_SRC, k=alz("smart")),
 T(id="allianz-hausrat-komfort", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Hausratversicherung", tarif="Komfort", stufe="komfort", quelle=ALZ_SRC, k=alz("komfort")),
 T(id="allianz-hausrat-premium", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Hausratversicherung", tarif="Premium", stufe="premium", quelle=ALZ_SRC, k=alz("premium"), hinweis="Enthält eine Allgefahrendeckung (Beschädigungen aller Art bis zur Versicherungssumme); diese Leistung ist im Kriterienkatalog nicht eigens bewertet."),
 T(id="devk-hausrat-basis", gesellschaft="devk-allgemeine-versicherung", anbieter="DEVK", produkt="Hausratversicherung", tarif="Basis", stufe="basis", quelle=DEVK_SRC, k=devk("basis")),
 T(id="devk-hausrat-komfort", gesellschaft="devk-allgemeine-versicherung", anbieter="DEVK", produkt="Hausratversicherung", tarif="Komfort", stufe="komfort", quelle=DEVK_SRC, k=devk("komfort")),
 T(id="devk-hausrat-premium", gesellschaft="devk-allgemeine-versicherung", anbieter="DEVK", produkt="Hausratversicherung", tarif="Premium", stufe="premium", quelle=DEVK_SRC, k=devk("premium")),
 T(id="ammerlaender-hausrat-comfort", gesellschaft="ammerlander-versicherung", anbieter="Ammerländer", produkt="Hausratversicherung", tarif="Comfort-Schutz", stufe="komfort", quelle=AMM_SRC, k=amm()),
 T(id="ruv-hausrat-classic", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="PrivatPolice Hausrat", tarif="classic", stufe="basis", quelle=RUV_SRC, k=ruv("classic")),
 T(id="ruv-hausrat-comfort", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="PrivatPolice Hausrat", tarif="comfort", stufe="komfort", quelle=RUV_SRC, k=ruv("comfort")),
 T(id="ruv-hausrat-premium", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="PrivatPolice Hausrat", tarif="premium", stufe="premium", quelle=RUV_SRC, k=ruv("premium")),
 T(id="signal-iduna-hausrat-pur", gesellschaft="signal-iduna-allgemeine", anbieter="SIGNAL IDUNA", produkt="Hausratversicherung", tarif="Pur", stufe="basis", quelle=SI_SRC, k=si("pur")),
 T(id="signal-iduna-hausrat-basis", gesellschaft="signal-iduna-allgemeine", anbieter="SIGNAL IDUNA", produkt="Hausratversicherung", tarif="Basis", stufe="komfort", quelle=SI_SRC, k=si("basis")),
 T(id="signal-iduna-hausrat-premium", gesellschaft="signal-iduna-allgemeine", anbieter="SIGNAL IDUNA", produkt="Hausratversicherung", tarif="Premium", stufe="premium", quelle=SI_SRC, k=si("premium")),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-hausrat.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "hausrat"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "hausrat", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-hausrat.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
