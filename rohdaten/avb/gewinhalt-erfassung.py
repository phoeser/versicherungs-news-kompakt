# Erfassung der Inhaltsversicherungs-Tarife (Gewerbe) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Summen und SB in €.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-gewinhalt.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-gewinhalt.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----

IN_SRC = dict(url="https://makler.inter.de/fileadmin/user_upload/komposit/gewerbe/inhalt/INTER_BIV_Leistung.pdf",
              dokument="INTER GewerbeSchutz Betriebsinhaltsversicherung, Leistungsübersicht (ohne Datum)", stand="2025", abgerufen="2026-12-25")
def inter(pr):
    P = "INTER BIV Leistungsübersicht"
    return basis(
     allgefahren=(pr, P, "bis 20 % der VS, max. 500.000 €" if pr else "nur Premium"),
     betriebsunterbrechung=(False, P, "Klein-BU nur gegen Mehrbeitrag"), glasbruch=(pr, P, "10.000 €" if pr else "nur Premium"),
     ueberspannung=(True, P, "bis VS" if pr else "25.000 €"), raub=(True, P, "60.000 €" if pr else "50.000 €"),
     aussenversicherung=(True, P, "50.000 €"), diebstahl_kfz=(True, P, "Zuordnung der Varianten unklar?"),
     elektronik=(True, P, "Zuordnung der Varianten unklar?"), datenrettung=(True, P, "50 % der VS"), mehrkosten=(True, P, None),
     grobe_fahrlaessigkeit=(1000000 if pr else 100000, P, None if not pr else "Formulierung nicht eindeutig?"),
     unterversicherungsverzicht=(2500000 if pr else 250000, P, None), vorsorge_prozent=(20 if pr else 10, P, None),
     selbstbeteiligung=(250, P, "häufig 250 €"), leistungsgarantie_gdv=(True, P, None), besserstellung=(pr, P, "Bestklausel nur Premium"),
     innovationsklausel=(True, P, "Leistungs-Upgrade"), transparenz_uebersicht=(True, P, "Leistungsübersicht"),
    )
BY_SRC = dict(url="https://www.dieBayerische.de/dam/jcr:039f7865-3172-438b-af29-b3a45a58c4f7/220221_avb_inhaltsversicherung.pdf",
              dokument="die Bayerische, Allgemeine Bedingungen Verbundene Sach-Gewerbeversicherung (VSG 2022, Stand 01/2023) und Highlightblatt B 220267 (02.2025)", stand="2023-01", abgerufen="2027-01-01")
BYP_SRC = dict(url="https://www.dieBayerische.de/dam/jcr:35b3ebdc-2ee8-44b0-8e4e-2d0ff90d24a9/220222_allgemeine_bedingungen_inhalt_plus-inhaltsversicherung.pdf",
              dokument="die Bayerische, Allgemeine Bedingungen Allgefahren Gewerbeversicherung (AG 2022, Stand 01/2023) zur Inhaltsversicherung Plus", stand="2023-01", abgerufen="2027-01-01")
def by(plus):
    if not plus:
        P = "VSG 01/2023"; H = "Highlightblatt B 220267"
        return basis(
         allgefahren=(False, P + " Teil B Ziff. 9.1", "unbenannte Gefahren nur bei besonderer Vereinbarung"),
         elementar=(False, P + " Teil B Ziff. 4 Nr. 1 e", "nur wenn beantragt und vereinbart"),
         betriebsunterbrechung=(False, P + " Teil B Ziff. 2", "Ertragsausfall nur bei Vereinbarung"),
         glasbruch=(False, P + " Teil B Ziff. 4 Nr. 4", "nur bei Vereinbarung"),
         ueberspannung=(False, P + " Teil B Ziff. 5 Nr. 2", "nur bei Blitzschaden anderer Art auf dem Grundstück"),
         raub=(True, P + " Teil B Ziff. 6", "vereinbarte Entschädigungsgrenze"),
         elektronik=(False, P + " Teil B Ziff. 13", "ergänzende Gefahren nur bei Vereinbarung"),
         datenrettung=(True, P + " Teil B Ziff. 1 Nr. 2", "nur für die Grundfunktion notwendige Daten"),
         diebstahl_kfz=(False, H, "optional (Transport/Autoinhalt)"),
         grobe_fahrlaessigkeit=(100000, H, "50 % der VS, max. 100.000 €"), unterversicherungsverzicht=(250000, H, None),
         besserstellung=(True, H, None), neuwert=(True, P + " Teil A Ziff. 15", "Neuwertanteil nach Wiederbeschaffung"),
         transparenz_uebersicht=(True, H, "Highlightblatt"), transparenz_ein_werk=(False, P, "Bedingungen und Highlightblatt getrennt"),
        )
    P = "AG 01/2023"
    return basis(
     allgefahren=(True, P + " Teil B Ziff. 1 Nr. 1", "unvorhergesehene Beschädigung oder Zerstörung"),
     elementar=(False, P + " Teil B Ziff. 2 Nr. 7", "Überschwemmung/Rückstau nur bei Vereinbarung, SB 1.000 €"),
     betriebsunterbrechung=(False, P + " Teil B Ziff. 5", "Ertragsausfall nur laut Versicherungsschein"),
     glasbruch=(True, P + " Teil B Ziff. 3", "Verglasung und Werbeanlagen"),
     ueberspannung=(True, P + " Teil B Ziff. 1", "über Allgefahren-Deckung, kein eigener Ausschluss?"),
     raub=(True, P + " Teil B Ziff. 3 Nr. 2 c", "50.000 € im Gebäude, 25.000 € auf Transportwegen"),
     aussenversicherung=(True, P + " Teil B Ziff. 5 Nr. 5", "Reparatur/Wartung voll, sonst nur Feuer-Gefahren; Baustellen 2.500 €"),
     diebstahl_kfz=(True, P + " Teil B Ziff. 2 Nr. u", "Transporte mit eigenen Kfz bis 50.000 € im Jahr?"),
     elektronik=(True, P + " Teil B Ziff. 1 Nr. 2–3", "innerer Betriebsschaden ausgeschlossen"),
     datenrettung=(True, P + " Teil B Ziff. 4", "bei versichertem Schaden am Datenträger"),
     mehrkosten=(True, P + " Teil B Ziff. 6 Nr. 3", "u. a. Preissteigerung, behördliche Auflagen"),
     grobe_fahrlaessigkeit=(100000, P + " Teil B Ziff. 9 Nr. 6", "50 % der VS, max. 100.000 €"),
     unterversicherungsverzicht=(250000, P + " Teil B Ziff. 9 Nr. 7 a", None),
     vorsorge_prozent=(10, P, "Vorsorge für Investitionen 10 %"),
     selbstbeteiligung=(O, P + " Teil B Ziff. 9 Nr. 9", "laut Versicherungsschein"),
     leistungsgarantie_gdv=(True, P + " Teil A Ziff. 28", "Regulierung nach GDV-Empfehlungen auf Wunsch"),
     besserstellung=(True, P + " Teil A Ziff. 30", "max. 10 Jahre, 500.000 €"),
     innovationsklausel=(True, P + " Teil A Ziff. 26", "Bedingungsanpassungsvereinbarung"),
     neuwert=(True, P + " Teil A Ziff. 15", "Neuwertanteil nach Wiederbeschaffung"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(True, "Highlightblatt B 220267", None),
    )
TARIFE = [
 T(id="inter-betriebsinhalt-exklusiv", gesellschaft="inter-allgemeine-versicherung", anbieter="INTER", produkt="GewerbeSchutz Inhalt", tarif="Exklusiv", stufe="komfort", quelle=IN_SRC, k=inter(False)),
 T(id="inter-betriebsinhalt-premium", gesellschaft="inter-allgemeine-versicherung", anbieter="INTER", produkt="GewerbeSchutz Inhalt", tarif="Premium", stufe="premium", quelle=IN_SRC, k=inter(True)),
 T(id="bayerische-bayprotect-inhalt", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="BayProtect Inhalt", tarif="VSG 2022", stufe="komfort", quelle=BY_SRC, k=by(False)),
 T(id="bayerische-bayprotect-inhalt-plus", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="BayProtect Inhalt Plus", tarif="AG 2022", stufe="premium", quelle=BYP_SRC, k=by(True)),
]


AZI_SRC = dict(url="https://goa-cdeportale.allianz.de/MMS/--4/MMS--4104Z0.pdf.open.pdf", dokument="Allianz Inhaltsversicherung für Betriebe, Produktinformation MMS--4104Z0 (Druck 7.22)", stand="2022-07", abgerufen="2026-12-25")
def azi():
    P = "Allianz MMS--4104Z0"
    return basis(
     allgefahren=(False, P, "Baustein, nur kombinierbar"), elementar=(False, P, "Baustein"), betriebsunterbrechung=(False, P, "Baustein E, bis 12 Monate"),
     glasbruch=(False, P, "Baustein"), ueberspannung=(True, P, "bei Blitz"), aussenversicherung=(True, P, "europaweit"), diebstahl_kfz=(False, P, "Kfz ausgenommen"),
     elektronik=(False, P, "Baustein Betriebstechnik"), mehrkosten=(True, P, "Preissteigerung bis 750.000 €"), neuwert=(True, P, None),
     transparenz_uebersicht=(False, P, "Broschüre"),
    )
NBG_SRC = dict(url="https://www.nuernberger.de/pdf/F094_pf.pdf", dokument="NÜRNBERGER Geschäftsinhaltsversicherung Business Line, Produktblatt F094 (202612)", stand="2026-12", abgerufen="2026-12-25")
def nbg():
    P = "Nürnberger F094"
    return basis(
     allgefahren=(False, P, "nicht genannt"), elementar=(True, P, "wählbar?"), betriebsunterbrechung=(True, P, "Ertragsausfall wählbar?"),
     glasbruch=(True, P, "inkl. Werbeanlagen"), ueberspannung=(True, P, "nach Blitz inklusive"), datenrettung=(True, P, "Reproduktion von Unterlagen"),
     grobe_fahrlaessigkeit=(100000, P, "voll bis 100.000 €, darüber max. 20 % Kürzung"), unterversicherungsverzicht=(500000, P, None),
     besserstellung=(True, P, "5 Jahre"), innovationsklausel=(True, P, "Innovationsgarantie"), neuwert=(True, P, "Goldene Regel"),
     transparenz_uebersicht=(True, P, "Produktblatt"),
    )
TARIFE += [
 T(id="allianz-inhaltsversicherung-betriebe", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Inhaltsversicherung für Betriebe", tarif="MMS--4104Z0", stufe="komfort", quelle=AZI_SRC, k=azi()),
 T(id="nuernberger-business-line-inhalt", gesellschaft="nurnberger-allgemeine", anbieter="NÜRNBERGER", produkt="Geschäftsinhaltsversicherung Business Line", tarif="F094", stufe="komfort", quelle=NBG_SRC, k=nbg()),
]


ALI_SRC = dict(url="https://www.vermittlerportal.de/-/media/druckstuecke/deklarationsvergleich/fhs/028/deklarationsvergleichinhaltsversicherungdigitalfhs028pdf/deklarationsvergleich-inhaltsversicherung-digital-fhs028.pdf", dokument="Alte Leipziger Geschäftsinhalt #digitAL classic/comfort, Deklarationsvergleich FHS 028 (12.2025)", stand="2025-12", abgerufen="2027-01-01")
def ali(cf):
    P = "Alte Leipziger FHS 028"
    return basis(
     allgefahren=(True, P, "unbenannte Gefahren markiert; Variantenzuordnung unklar?"), elementar=(True, P, "markiert; Variantenzuordnung unklar?"),
     betriebsunterbrechung=(True, P, "Klein-BU bis 20 %, max. 300.000 €" if cf else "Klein-BU bis 10 %, max. 150.000 €"),
     glasbruch=(True, P, "bis 10.000 €"), ueberspannung=(True, P, "50.000 €" if cf else "25.000 €"), raub=(True, P, None),
     aussenversicherung=(True, P, None), datenrettung=(True, P, "Geschäftsunterlagen 50.000 €"), mehrkosten=(True, P, "nachhaltige Maßnahmen"),
     grobe_fahrlaessigkeit=(1500000 if cf else 25000, P, "Variantenzuordnung unklar?"), unterversicherungsverzicht=(250000 if cf else 100000, P, None),
     selbstbeteiligung=(0, P, "keine allgemeine SB"), besserstellung=(cf, P, "Besitzstand 500.000 €" if cf else "nur comfort"),
     innovationsklausel=(True, P, "Update-Garantie"), transparenz_uebersicht=(True, P, "Deklarationsvergleich"),
    )
TARIFE += [
 T(id="alte-leipziger-geschaeftsinhalt-classic", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Geschäftsinhalt #digitAL", tarif="classic", stufe="komfort", quelle=ALI_SRC, k=ali(False)),
 T(id="alte-leipziger-geschaeftsinhalt-comfort", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Geschäftsinhalt #digitAL", tarif="comfort", stufe="premium", quelle=ALI_SRC, k=ali(True)),
]

BGV_SRC = dict(url="https://media.bgv.de/cmsmedia/cmsmedia-www21/verbraucherinfos/privat/f10172-verbraucherinformation-inhalts-betriebsunterbrechungsversicherung.pdf", dokument="BGV Inhalts- und Betriebsunterbrechungsversicherung, Verbraucherinformation mit AVB-Inhalt 2022 (Ausgabe 02/2023)", stand="2023-02", abgerufen="2027-01-02")
def bgv():
    P = "BGV AVB-Inhalt 2022"
    vb = "nur wenn vereinbart (Teil B Ziff. 3.1)"
    return basis(
     allgefahren=(False, P + " Teil B Ziff. 10", vb), elementar=(False, P + " Teil B Ziff. 8", vb),
     betriebsunterbrechung=(False, P + " Teil C", "eigener Vertrag"), glasbruch=(False, P + " Teil B Ziff. 9", vb),
     ueberspannung=(True, P + " Teil B Ziff. 4.3", "subsidiär"), raub=(True, P + " Teil B Ziff. 3.1", None),
     aussenversicherung=(True, P + " Teil B Ziff. 14.3", "vereinbarte Entschädigungsgrenze"), diebstahl_kfz=(False, P + " Teil B Ziff. 12", "Autoinhalt " + vb),
     elektronik=(False, P + " Teil B Ziff. 11", vb), datenrettung=(True, P + " Teil B Ziff. 1.5", "Daten und Programme"),
     mehrkosten=(True, P + " Teil B Ziff. 2.3", "bis zur vereinbarten Summe"),
     grobe_fahrlaessigkeit=(250000, P + " Teil B Ziff. 20", "voll bis 250.000 €, darüber gestaffelt"),
     unterversicherungsverzicht=(250000, P + " Teil B Ziff. 18.2 d", "500.000 € bei Neuwert mit Summenanpassung"),
     vorsorge_prozent=(30, P + " Teil B Ziff. 17.5", "max. 500.000 €, nur mit Summenanpassung"),
     selbstbeteiligung=(O, P + " Teil A Ziff. 24", "laut Versicherungsschein"),
     leistungsgarantie_gdv=(False, P, NG), besserstellung=(True, P + " Teil B Ziff. 22", "Vorvertrag"),
     innovationsklausel=(True, P + " Teil B Ziff. 21", "Leistungs-Update-Garantie"), neuwert=(True, P + " Teil B Ziff. 16.1", None),
     transparenz_ein_werk=(True, P, "ein Dokument"), transparenz_uebersicht=(True, P, "Produktinformationsblatt"),
    )
MBI_SRC = dict(url="https://www.mecklenburgische.de/pdfs/produkte/kundeninformationen/gewerbe/inhaltsversicherung_kundeninfo.pdf", dokument="Mecklenburgische Inhalts-Versicherung, Kundeninformation VF1120.0293b (01.26)", stand="2026-01", abgerufen="2027-01-02")
def mbi(kf):
    P = "Mecklenburgische VF1120.0293b"
    return basis(
     allgefahren=(False, P, "benannte Gefahren plus Extended Coverage"), betriebsunterbrechung=(False, P, "optional"),
     glasbruch=(False, P, "eigene Glasversicherung"), ueberspannung=(True, P, "25.000 €"), raub=(True, P, "Bargeld/Wertsachen 25.000 €"),
     diebstahl_kfz=(kf, P, "1.000 €" if kf else "nur Komfort"), elektronik=(False, P, "eigene Elektronikversicherung"),
     datenrettung=(False, P, "nur im optionalen Cyber-Schutzbrief"),
     grobe_fahrlaessigkeit=(2500000 if kf else O, P, None if kf else "Grunddeckung nicht angegeben"),
     neuwert=(True, P, None), transparenz_uebersicht=(True, P, "Kundeninformation"),
    )
TARIFE += [
 T(id="bgv-inhaltsversicherung", gesellschaft="bgv-versicherung-ag", anbieter="BGV", produkt="Inhaltsversicherung", tarif="AVB-Inhalt 2022", stufe="komfort", quelle=BGV_SRC, k=bgv()),
 T(id="mecklenburgische-inhalt-grund", gesellschaft="mecklenburgische-versicherung", anbieter="Mecklenburgische", produkt="Inhalts-Versicherung", tarif="Grunddeckung", stufe="basis", quelle=MBI_SRC, k=mbi(False)),
 T(id="mecklenburgische-inhalt-komfort", gesellschaft="mecklenburgische-versicherung", anbieter="Mecklenburgische", produkt="Inhalts-Versicherung", tarif="Komfortdeckung", stufe="komfort", quelle=MBI_SRC, k=mbi(True)),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-gewinhalt.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "gewinhalt"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "gewinhalt", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-gewinhalt.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
