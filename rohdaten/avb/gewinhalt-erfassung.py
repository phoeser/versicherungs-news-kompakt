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
BY_SRC = dict(url="https://www.diebayerische.de/dam/jcr:c51ee4d8-9571-452a-b8b5-d342a481dd4e/220267_highlightblatt_inhaltsversicherung%20_bf.pdf",
              dokument="die Bayerische BayProtect Inhalt, Highlightblatt B 220267 (02.2025)", stand="2025-02", abgerufen="2026-12-25")
def by(plus):
    P = "Bayerische B 220267"
    return basis(
     allgefahren=(plus, P, "AllRisk" if plus else "nur optional"), elementar=(False, P, "optional"),
     betriebsunterbrechung=(False, P, "optional"), glasbruch=(False, P, "optional"), elektronik=(False, P, "optional"),
     diebstahl_kfz=(False, P, "optional (Transport/Autoinhalt)"),
     grobe_fahrlaessigkeit=(100000, P, "50 % der VS, max. 100.000 €"), unterversicherungsverzicht=(250000, P, None),
     besserstellung=(True, P, None), neuwert=(True, P, "Goldene Regel"), transparenz_uebersicht=(True, P, "Highlightblatt"),
    )
TARIFE = [
 T(id="inter-betriebsinhalt-exklusiv", gesellschaft="inter-allgemeine-versicherung", anbieter="INTER", produkt="GewerbeSchutz Inhalt", tarif="Exklusiv", stufe="komfort", quelle=IN_SRC, k=inter(False)),
 T(id="inter-betriebsinhalt-premium", gesellschaft="inter-allgemeine-versicherung", anbieter="INTER", produkt="GewerbeSchutz Inhalt", tarif="Premium", stufe="premium", quelle=IN_SRC, k=inter(True)),
 T(id="bayerische-bayprotect-inhalt", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="BayProtect Inhalt", tarif="B 220267", stufe="komfort", quelle=BY_SRC, k=by(False)),
 T(id="bayerische-bayprotect-inhalt-plus", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="BayProtect Inhalt Plus", tarif="B 220267", stufe="premium", quelle=BY_SRC, k=by(True)),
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
