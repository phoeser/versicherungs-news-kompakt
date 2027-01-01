# Erfassung der Fahrrad- und E-Bike-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Neuwert in Jahren (999 = unbegrenzt), SB in €, Aufnahmealter des Rades in Monaten, Wartezeit in Tagen.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-fahrrad.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-fahrrad.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----

HELD_SRC = dict(url="https://helden.de/dokumente/E-Bike_&_Fahrradschutz_V2/Bedingungswerk_E-Bike-_&_Fahrradschutz_helden_de_V5.1.pdf",
                dokument="helden.de E-Bike- & Fahrradschutz, Versicherungsbedingungen V5.1, Stand 20.08.2025", stand="2025-08", abgerufen="2026-12-22")
def held():
    P = "helden.de Bedingungen V5.1"
    return basis(
     diebstahl=(True, P + " A6-1", "inkl. Teilediebstahl, Einbruch, Raub"),
     keine_nachtzeitklausel=(True, P + " A1-2", "24-Stunden-Schutz"),
     unfall_sturz=(True, P + " A6-2.1/2.2", "Sturz auch ohne äußere Einwirkung"),
     vandalismus=(True, P + " A6-2.3", None),
     bedienungsfehler=(True, P + " A6-2.6", None),
     elektronik_akku=(True, P + " A6-2.7/2.8", "Feuchtigkeit, Kurzschluss, Überspannung; Akku bei SoH unter 50 %"),
     verschleiss=(True, P + " A6-3", "nach 3 Monaten Wartezeit, Räder bis 5 Jahre"),
     zubehoer=(True, P + " A1-3", "bis 1.000 € je Schadenfall"),
     schutzbrief=(True, P + " Teil B", "Pannenhilfe, Abschleppen, Bergung (Europa)"),
     weltweit=(True, P + " A3", "weltweit ohne Zeitbegrenzung"),
     neuwert_jahre=(3, P + " A5-2", "Neuwert bis 36 Monate, danach Altersabzug"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung genannt?"),
     aufnahme_alter=(999, P, "keine allgemeine Altersgrenze; Verschleiß nur für Räder bis 12 Monate?"),
     wartezeit=(90, P + " A6-3.1", "3 Monate für Verschleiß, Diebstahl ohne Wartezeit"),
     keine_schlossauflage=(True, P + " A4-2", "Schloss nötig, kein Mindestpreis"),
     grobe_fahrlaessigkeit=(True, P + " A9", "Verzicht auf Einwand grober Fahrlässigkeit"),
     keine_entschaedigungsabzuege=(False, P + " A5-3", "Altersabzug auch bei Teileersatz"),
     rennen_training=(False, P + " A6-4", "Rennen und Training ausgeschlossen"),
     kuendigungsverzicht=(False, P + " C2-3.1", "Kündigung nach Schaden möglich"),
     freie_werkstatt=(False, P, NG),
     monatlich_kuendbar=(True, P + " C2-1.2.1", "jederzeit in Textform kündbar"),
     ersatzrad=(True, P + " A6-6, B4-6", "Mietrad bis 7 Tage"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

TCH_SRC = dict(url="https://www.tchibo.de/newmedia/document/949f714976db9513/e-bike-versicherung-classic-komfort-rundum.pdf",
               dokument="Tchibo E-Bike-Versicherung Classic Komfort/Rundum, Bedingungen VB-TCHIBO-EBIKE-CLAK/CLAR (BD 1621/1620), Risikoträger BD24 Berlin Direkt Versicherung AG", stand="2026", abgerufen="2026-12-22")
def tch(st):
    P = "Tchibo E-Bike Bedingungen"; r = st == "rundum"
    return basis(
     diebstahl=(True, P + " B I § 1", "auch aus Kfz/Fahrradträger"),
     keine_nachtzeitklausel=(True, P, "keine Nachtzeitklausel"),
     unfall_sturz=(True, P + " B II § 1", None),
     vandalismus=(True, P + " B II § 1 a", None),
     bedienungsfehler=(True, P + " B II § 3 Nr. 4", "einmal je Komponente?"),
     elektronik_akku=(True, P + " B II § 1 i", "Akku bei 50 % Kapazitätsverlust"),
     verschleiss=(True, P + " B II § 1 j", "nach 6 Monaten Wartezeit"),
     zubehoer=(True, P + " B I § 3 Nr. 4", "max. 300 € je Sache, 1.000 € je Fall"),
     schutzbrief=(r, P + " B III" if r else P, "Pannenhilfe ab 10 km vom Wohnort" if r else "nicht enthalten"),
     weltweit=(True, P + " § 7", "weltweit"),
     neuwert_jahre=(0, P + " B I § 4", "kein Neuwert: 75 % des Kaufpreises im 1. Jahr, fallend bis 35 %"),
     selbstbeteiligung=(0, P, "keine"),
     aufnahme_alter=(42, P + " § 3", "Kauf höchstens 42 Monate zurück"),
     wartezeit=(180, P + " B II § 6", "6 Monate für Verschleiß"),
     keine_schlossauflage=(False, P + " B I § 5", "Schloss mind. 29 € bzw. 49 € oder zertifiziert"),
     grobe_fahrlaessigkeit=(False, P + " B I § 5 Nr. 3", "Kürzung nach Schwere des Verschuldens"),
     keine_entschaedigungsabzuege=(False, P + " B I § 4", "Entschädigung in Prozent des Kaufpreises nach Alter"),
     rennen_training=(False, P + " § 9", "Rennen ausgeschlossen"),
     kuendigungsverzicht=(False, P, NG),
     freie_werkstatt=(False, P + " B II § 2", "nur Fahrradfachwerkstatt"),
     monatlich_kuendbar=(False, P + " § 5", "Jahresvertrag"),
     ersatzrad=(r, P + " B III § 3" if r else P, "50 €/Tag, max. 7 Tage" if r else "nicht enthalten"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

HUKF_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_fahrradschutz.pdf",
                dokument="HUK-COBURG Fahrradschutz (Diebstahl- und Reparatur-Schutz mit Schutzbrief), Allgemeine Versicherungsbedingungen", stand="2026", abgerufen="2026-12-22")
def hukf():
    P = "HUK AVB Fahrradschutz"
    return basis(
     diebstahl=(True, P + " A.3.1, A.1.1.2", "fest verbundene Teile mitversichert"),
     keine_nachtzeitklausel=(True, "huk.de Produktseite", "ohne Nachtzeitklausel"),
     unfall_sturz=(True, P + " A.3.2.1 a/b", "Sturz auch ohne äußere Einwirkung"),
     vandalismus=(True, P + " A.3.2.1 c", None),
     bedienungsfehler=(True, P + " A.3.2.1 j", None),
     elektronik_akku=(True, P + " A.3.2.1 l/m", "Kurzschluss, Induktion, Überspannung, Feuchtigkeit"),
     verschleiss=(False, P + " A.3.2.2", "nur als Baustein gegen Mehrbeitrag"),
     zubehoer=(True, P + " A.1.1.3", "Gepäck/Helm bis 1.000 €"),
     schutzbrief=(True, P + " A.3.3", "inklusive, ab 5 km vom Wohnort"),
     weltweit=(True, P + " A.2", "Diebstahl und Reparatur weltweit"),
     neuwert_jahre=(999, P + " A.6.1.1", "Wiederbeschaffungspreis neu, keine Altersstaffel?"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung genannt?"),
     aufnahme_alter=(999, P, "keine Altersgrenze genannt?"),
     wartezeit=(0, P, "keine Wartezeit, nur Verschleiß-Baustein 3 Monate"),
     keine_schlossauflage=(True, P + " D.1.1", "verkehrsübliches Schloss, kein Mindestpreis"),
     grobe_fahrlaessigkeit=(True, P + " A.4.1", "Verzicht, außer Alkohol/Drogen"),
     keine_entschaedigungsabzuege=(True, P + " A.6.1", "keine Altersabzüge, Unterversicherungsverzicht"),
     rennen_training=(True, P + " A.4.4 k", "nur auf abgesperrten Strecken ausgeschlossen?"),
     kuendigungsverzicht=(False, P + " B.6", "Kündigung nach Schaden möglich"),
     freie_werkstatt=(False, P, NG),
     monatlich_kuendbar=(False, P + " B.2", "Jahresvertrag"),
     ersatzrad=(True, P + " A.3.3.6 g", "bis 50 €/Tag, 7 Tage"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

ERGOF_SRC = dict(url="https://elke-pekrul.ergo.de/content/dam/ergo/pdf/sach/bedingungen-e-bike-versicherung.pdf.coredownload.pdf",
                 dokument="ERGO E-Bike Versicherung, Bedingungen KT2021EB, Stand 01.11.2023", stand="2023-11", abgerufen="2026-12-22")
def ergof():
    P = "ERGO Bedingungen KT2021EB"
    return basis(
     diebstahl=(True, P + " Ziff. 2.1", "Teilediebstahl nicht ausdrücklich genannt?"),
     keine_nachtzeitklausel=(True, P, "keine Nachtzeitklausel"),
     unfall_sturz=(True, P + " Ziff. 2.1", "unvorhergesehene Beschädigung"),
     vandalismus=(True, P + " Ziff. 2.1", "als unvorhergesehene Beschädigung?"),
     bedienungsfehler=(True, P + " Ziff. 2.1", "als unvorhergesehene Beschädigung?"),
     elektronik_akku=(True, P + " Ziff. 2.2/2.3", "Akku unter 50 % in 3 Jahren"),
     verschleiss=(False, P + " Ziff. 3.3", "Verschleiß ausgeschlossen"),
     zubehoer=(True, P + " Ziff. 1, 4.1", "wenn im Kaufpreis enthalten"),
     schutzbrief=(True, P + " Ziff. 2.5", "Mobilitätsschutz bis 500 € je Fall"),
     weltweit=(True, P + " Ziff. 1", None),
     neuwert_jahre=(999, P + " Ziff. 4.1", "Kaufpreis ohne Altersabzug?"),
     selbstbeteiligung=(0, P, "keine"),
     aufnahme_alter=(999, P, "keine Altersgrenze genannt?"),
     wartezeit=(0, P, "keine Wartezeit"),
     keine_schlossauflage=(True, P + " Ziff. 2.1", "Schloss nötig, kein Mindestpreis"),
     grobe_fahrlaessigkeit=(False, P + " Ziff. 10.2", "Kürzung bei grober Fahrlässigkeit"),
     keine_entschaedigungsabzuege=(True, P + " Ziff. 4.1", "Reparaturkosten plus Wertminderung"),
     rennen_training=(False, P + " Ziff. 3.9", "Rennen ausgeschlossen"),
     kuendigungsverzicht=(False, P + " Ziff. 12.2", "Kündigung nach Schaden möglich"),
     freie_werkstatt=(False, P, NG),
     monatlich_kuendbar=(False, P + " Ziff. 12.1", "Jahresvertrag"),
     ersatzrad=(True, P + " Ziff. 2.5.6", "Mietrad bis 7 Tage"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

BARF_SRC = dict(url="https://barmenia-direkt.de/wp-content/uploads/2023/05/A-3805-03_AVB-Fahrrad-E-Bike_Smart_2023-04.pdf",
                dokument="Barmenia AVB Fahrrad/E-Bike Smart A 3805 03, Stand 01.04.2023", stand="2023-04", abgerufen="2026-12-22")
def barf():
    P = "Barmenia AVB A 3805 03"
    return basis(
     diebstahl=(True, P + " A-4.1, A-4.3", "inkl. fest verbundener Teile und Akku"),
     keine_nachtzeitklausel=(True, P, "keine Nachtzeitklausel"),
     unfall_sturz=(True, P + " A-5.1 a/b", "auch Sturz ohne Fremdeinwirkung"),
     vandalismus=(True, P + " A-5.1 d", None),
     bedienungsfehler=(True, P + " A-5.1 j", None),
     elektronik_akku=(True, P + " A-5.1 l-n", "Akku unter 65 % (J. 1-3) bzw. 50 % (J. 4-5)"),
     verschleiss=(True, P + " A-5.1 o", "bis Radalter 5 Jahre"),
     zubehoer=(True, P + " A-5.5", "300 € je Teil, 1.000 € je Fall"),
     schutzbrief=(True, P + " A-6", "Europa"),
     weltweit=(True, P + " A-3", "Diebstahl und Kasko weltweit"),
     neuwert_jahre=(999, P + " A-8.1", "Neuwert ohne Altersabzug?"),
     selbstbeteiligung=(0, P, "keine genannt"),
     aufnahme_alter=(999, P, "keine Grenze genannt?"),
     wartezeit=(0, P + " A-5.6", "nur Verschleiß 6 Monate"),
     keine_schlossauflage=(True, P + " A-4.1.2", "Fahrradschloss, kein Mindestpreis"),
     grobe_fahrlaessigkeit=(True, P + " A-10.1 b", "Verzicht bei grob fahrlässiger Herbeiführung"),
     keine_entschaedigungsabzuege=(True, P + " A-8", None),
     rennen_training=(False, P + " A-5.3 c", "Rennen ausgeschlossen"),
     kuendigungsverzicht=(False, P + " B-6.2.4", "Kündigung nach Schaden möglich"),
     freie_werkstatt=(False, P, NG),
     monatlich_kuendbar=(True, P + " B-6.2.3", "nach 1. Verlängerung täglich kündbar"),
     ersatzrad=(True, P + " A-6.3.6", "7 Tage à 50 €"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

ARF_SRC = dict(url="https://www.adam-riese.de/downloads/AVB_EBIKE_Besser.pdf",
               dokument="Adam Riese AVB E-Bike Besser, Version 1.2, Stand 01.11.2025", stand="2025-11", abgerufen="2026-12-22")
def arf():
    P = "Adam Riese AVB E-Bike Besser"
    return basis(
     diebstahl=(True, P + " A 5, A 9.2", "inkl. Teile"),
     keine_nachtzeitklausel=(True, P, "keine Nachtzeitklausel"),
     unfall_sturz=(True, P + " A 6.2", "auch Sturz ohne Fremdeinwirkung"),
     vandalismus=(True, P + " A 6.11", None),
     bedienungsfehler=(True, P + " A 6.6", None),
     elektronik_akku=(True, P + " A 6.8/6.9/6.12", "Kurzschluss, Überspannung"),
     verschleiss=(True, P + " A 6.3", "bis Radalter 5 Jahre"),
     zubehoer=(True, P + " A 1.2.5", "bis 1.000 € je Fall"),
     schutzbrief=(True, P + " A 7", "Europa"),
     weltweit=(True, P + " A 3", None),
     neuwert_jahre=(999, P + " A 9.2", "Neuwert ohne Altersabzug?"),
     selbstbeteiligung=(0, P, "keine genannt"),
     aufnahme_alter=(999, P + " A 5.8", "Altersklassen nur für Beitrag?"),
     wartezeit=(0, P + " A 6.3.1", "nur Verschleiß 3 Monate"),
     keine_schlossauflage=(True, P + " A 8.1.1", "verkehrsübliches Schloss"),
     grobe_fahrlaessigkeit=(False, P + " A 8.3", "Kürzung bei grober Fahrlässigkeit"),
     keine_entschaedigungsabzuege=(True, P + " A 9", None),
     rennen_training=(False, P + " A 1.3", "Rennen ausgeschlossen"),
     kuendigungsverzicht=(False, P + " B 2.2.1", "Kündigung nach Schaden möglich"),
     freie_werkstatt=(False, P + " A 9.3.2", NG),
     monatlich_kuendbar=(True, P + " B 2.1.2.1", "jederzeit kündbar"),
     ersatzrad=(True, P + " A 7.5.6", "14 Tage à 50 €"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

WGVF_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/fahrrad.pdf",
                dokument="WGV Vertragsunterlagen Fahrradversicherung (AVB Fahrrad)", stand="2026", abgerufen="2026-12-22")
def wgvf(st):
    P = "WGV AVB Fahrrad"
    opt = st == "optimal"
    return basis(
     diebstahl=(True, P + " A.2.1", "inkl. Teilediebstahl"),
     keine_nachtzeitklausel=(True, P, "keine Nachtzeitklausel"),
     unfall_sturz=(True, P + " A.2.2", None),
     vandalismus=(True, P + " A.2.2", None),
     bedienungsfehler=(True, P + " A.2.2", None),
     elektronik_akku=(True, P + " A.2.2, A.2.3", "Akku unter 50 %"),
     verschleiss=(True, P + " A.2.3", "bis Radalter 3 Jahre"),
     zubehoer=(True, P + " A.1.2", "Neuwert" if opt else "300 € je Teil, 1.000 € je Fall"),
     schutzbrief=(opt, P + " A.2.4.2", "nur OPTIMAL"),
     weltweit=(opt, P + " A.2.5", "OPTIMAL ohne Zeitgrenze" if opt else "nur vorübergehend bis 12 Monate"),
     neuwert_jahre=(999 if opt else 4, P + " A.4.1", None if opt else "100 % bis 4 Jahre, dann 75/50 %"),
     selbstbeteiligung=(0 if opt else 50, P + " A.5.5", None),
     aufnahme_alter=(999, P, "keine Grenze genannt?"),
     wartezeit=(0, P + " A.2.3.2", "nur Verschleiß 4 Monate"),
     keine_schlossauflage=(True, P + " A.7.1.1", "verkehrsübliches Schloss"),
     grobe_fahrlaessigkeit=(opt, P + " B.3.3.3.1", "OPTIMAL: keine Kürzung bei Obliegenheiten vor dem Schaden" if opt else "Kürzung"),
     keine_entschaedigungsabzuege=(opt, P + " A.4.1.2", None if opt else "Altersstaffel"),
     rennen_training=(True, P + " A.2.6", "Rennen und Training mitversichert"),
     kuendigungsverzicht=(False, P + " B.2.2", "Kündigung nach Schaden möglich"),
     freie_werkstatt=(False, P, NG),
     monatlich_kuendbar=(False, P + " B.2.1", "Jahresvertrag"),
     ersatzrad=(opt, P + " A.2.4.2.5.2", "nur OPTIMAL, 7 Tage"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

WGF_SRC = dict(url="https://insurance.wertgarantie.com/downloads/5d2f9717-d793-44d1-b127-4f0c3e17c602",
               dokument="WERTGARANTIE Komplettschutz Bike, Bedingungen GU WG LX DE KS BIKE 0724", stand="2024-07", abgerufen="2026-12-22")
def wgf():
    P = "WERTGARANTIE Komplettschutz Bike"
    return basis(
     diebstahl=(True, P + " § 2 (2)", "nur mit zugelassenem Schloss an festem Gegenstand"),
     keine_nachtzeitklausel=(True, P, "keine Nachtzeitklausel"),
     unfall_sturz=(True, P + " § 2 (1) d/e", None),
     vandalismus=(True, P + " § 2 (1) f", None),
     bedienungsfehler=(True, P + " § 2 (1) c", "unsachgemäße Handhabung"),
     elektronik_akku=(True, P + " § 2 (1) h, (5)", "Akku bei höchstens 60 % Kapazität"),
     verschleiss=(True, P + " § 2 (1) a", None),
     zubehoer=(False, P + " § 1 (2)", "nur wenn besonders vereinbart"),
     schutzbrief=(True, P + " § 2 (3)", "nur Pick-up-Service in Europa?"),
     weltweit=(True, P + " § 5", "vorübergehend weltweit"),
     neuwert_jahre=(0, P + " § 3 (3)/(4)", "Totalschaden zum Zeitwert; Neurad-Diebstahl gleichartiger Ersatz?"),
     selbstbeteiligung=(O, P + " § 3 (9)", "Höhe nicht angegeben"),
     aufnahme_alter=(999, P + " § 1 (3)", "Gebrauchtrad mit Händlerwert?"),
     wartezeit=(0, P + " § 2 (1) a", "nur Verschleiß Gebrauchtrad ab 7. Monat"),
     keine_schlossauflage=(False, P + " § 2 (2)", "vom Versicherer zugelassenes Schloss"),
     grobe_fahrlaessigkeit=(False, P + " § 4", "Kürzung bei grober Fahrlässigkeit"),
     keine_entschaedigungsabzuege=(False, P + " § 3 (3)", "Zeitwert"),
     rennen_training=(False, P + " § 2 (6)", "Rennen und Training ausgeschlossen"),
     kuendigungsverzicht=(False, P, NG),
     freie_werkstatt=(False, P + " § 2 (6)", "nur autorisierte Werkstätten"),
     monatlich_kuendbar=(False, P + " § 8 (3)", "Jahresvertrag"),
     ersatzrad=(False, P, NG),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

ADACF_SRC = dict(url="https://www.adac.de/-/media/pdf/versicherungen/fvr/informationsblatt-und-vertragsdokumente_adac_fahrrad-versicherung_11_26.pdf",
                 dokument="ADAC Fahrrad-Versicherung, Informationsblatt und Vertragsdokumente (Bedingungen Formular 04_22)", stand="2022-04", abgerufen="2026-12-22")
def adacf():
    P = "ADAC Fahrrad-Versicherung AVB"
    return basis(
     diebstahl=(True, P + " Teil B 1, Teil A 1.2", "inkl. Teilediebstahl"),
     keine_nachtzeitklausel=(True, P, "keine Nachtzeitklausel"),
     unfall_sturz=(True, P + " Teil C 1", "Reparaturschutz"),
     vandalismus=(True, P + " Teil C 1", None),
     bedienungsfehler=(True, P + " Teil C 1", None),
     elektronik_akku=(True, P + " Teil C 1", "Akku unter 50 %"),
     verschleiss=(True, P + " Teil C 2.1", "bis Radalter 3 Jahre"),
     zubehoer=(True, P + " Teil A 1.2.2", "300 € je Teil, 1.000 € je Fall"),
     schutzbrief=(False, P, NG),
     weltweit=(True, P + " Teil A 3", None),
     neuwert_jahre=(999, P + " Teil B 2.1", "Neuwert ohne Abzug"),
     selbstbeteiligung=(0, P, "keine genannt"),
     aufnahme_alter=(36, P + " Teil A 1.1.3", "höchstens 3 Jahre ab Neukauf"),
     wartezeit=(0, P + " Teil C 2.1", "nur Verschleiß 4 Monate"),
     keine_schlossauflage=(False, P + " Teil E 1.1", "Schloss mindestens 49 €"),
     grobe_fahrlaessigkeit=(False, P + " Teil D 2, E 3", "Kürzung bei grober Fahrlässigkeit"),
     keine_entschaedigungsabzuege=(True, P + " Teil B 2", "Neuwert; Wertminderung nicht ersetzt?"),
     rennen_training=(False, P + " Teil D 1", "Rennen ausgeschlossen"),
     kuendigungsverzicht=(False, P + " Teil H 2.2.1", "Kündigung nach Schaden möglich"),
     freie_werkstatt=(False, P, NG),
     monatlich_kuendbar=(False, P + " Teil H 2.1", "Jahresvertrag"),
     ersatzrad=(False, P, NG),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

TARIFE = [
 T(id="adac-fahrrad-einzel", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Fahrrad-Versicherung", tarif="Einzel (Diebstahl- und Reparaturschutz)", stufe="komfort", quelle=ADACF_SRC, k=adacf()),
 T(id="wertgarantie-komplettschutz-bike", gesellschaft="wertgarantie-se", anbieter="WERTGARANTIE", produkt="Komplettschutz Bike", tarif="Komplettschutz", stufe="komfort", quelle=WGF_SRC, k=wgf()),
 T(id="barmenia-fahrrad-smart", gesellschaft="barmenia-allgemeine-versicherung", anbieter="Barmenia", produkt="Fahrrad/E-Bike", tarif="Smart", stufe="komfort", quelle=BARF_SRC, k=barf()),
 T(id="adam-riese-ebike-besser", gesellschaft="wurttembergische-versicherung", anbieter="Adam Riese", produkt="E-Bike-Versicherung", tarif="Besser", stufe="komfort", quelle=ARF_SRC, k=arf()),
 T(id="wgv-fahrrad-basis", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Fahrradversicherung", tarif="BASIS", stufe="basis", quelle=WGVF_SRC, k=wgvf("basis")),
 T(id="wgv-fahrrad-optimal", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Fahrradversicherung", tarif="OPTIMAL", stufe="premium", quelle=WGVF_SRC, k=wgvf("optimal")),
 T(id="huk-fahrrad-schutz", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Fahrradschutz", tarif="Diebstahl- und Reparatur-Schutz", stufe="komfort", quelle=HUKF_SRC, k=hukf()),
 T(id="ergo-fahrrad-ebike", gesellschaft="ergo-versicherung", anbieter="ERGO", produkt="E-Bike Versicherung", tarif="KT2021EB", stufe="komfort", quelle=ERGOF_SRC, k=ergof()),
 T(id="helden-fahrrad-ebike", gesellschaft=None, anbieter="helden.de", produkt="E-Bike- & Fahrradschutz", tarif="V5.1", stufe="premium", quelle=HELD_SRC, k=held()),
 T(id="tchibo-fahrrad-komfort", gesellschaft="bd24-ag", anbieter="Tchibo (BD24)", produkt="E-Bike-Versicherung", tarif="Classic Komfort", stufe="komfort", quelle=TCH_SRC, k=tch("komfort")),
 T(id="tchibo-fahrrad-rundum", gesellschaft="bd24-ag", anbieter="Tchibo (BD24)", produkt="E-Bike-Versicherung", tarif="Classic Rundum", stufe="premium", quelle=TCH_SRC, k=tch("rundum")),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-fahrrad.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "fahrrad"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "fahrrad", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-fahrrad.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
