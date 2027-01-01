# Erfassung der Photovoltaik-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# SB in €, Ertragsausfall in Monaten.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-photovoltaik.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-photovoltaik.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----
INTPV_SRC = dict(url="https://www.inter.de/fileadmin/user_upload/inter/sach-und-haftpflicht/privat/photovoltaik/INTER_Leistungsuebersicht_Photovoltaik.pdf",
                 dokument="INTER Photovoltaikversicherung, Leistungsübersicht Exklusiv/Premium", stand="2026", abgerufen="2026-12-25")
def intpv(p):
    P = "INTER Leistungsübersicht Photovoltaik"; L = lambda a, b: b if p else a
    return basis(
     allgefahren=(True, P + " S. 1", "unvorhergesehene Sachschäden; innere Betriebsschäden " + L("500 €", "1.000 €")),
     diebstahl=(False, P, "nicht genannt"), tierbiss=(True, P + " S. 1", None),
     elementar=(True, P + " S. 1–2", "Sturm/Hagel, Erdbeben " + L("100.000 €", "150.000 €") + "; Überschwemmung nicht genannt?"),
     feuer_blitz=(True, P + " S. 1–2", "Feuer; Blitz nicht ausdrücklich genannt?"),
     konstruktionsfehler=(False, P + " S. 3", "nur De-/Remontage bei Montagemängeln"),
     speicher=(False, P, "nicht genannt"), wallbox=(False, P, "nicht genannt"),
     ertragsausfall=(True, P + " S. 2", L("max. 2,00 €/kWp", "max. 2,50 €/kWp")),
     minderertrag=(True, P + " S. 2", "optionale Minderertragsversicherung"),
     betreiberhaftpflicht=(False, P + " S. 4", "separat abzuschließen"),
     neuwert=(False, P, "nicht genannt"), ertragsausfall_monate=(L(6, 12), P + " S. 2", "Haftzeit"),
     selbstbeteiligung=(0, P, "keine allgemeine SB genannt?"),
     unterversicherungsverzicht=(True, P + " S. 2", "Vorsorge gegen Unterversicherung " + L("20 %", "30 %") + "?"),
     grobe_fahrlaessigkeit=(True, P + " S. 2", L("bis 25.000 €", "bis 50.000 €")),
     keine_wartungspflicht=(O, P, "nicht genannt"), garantie_vorleistung=(True, P + " S. 2", "Garantieschäden " + L("5.000 €", "10.000 €")),
     kuendigungsverzicht=(False, P, NG), innovationsklausel=(True, P + " S. 1–2", "Leistungs-Upgrade, Technologiefortschritt"),
     vorsorge=(True, P + " S. 2", L("25 % der VS", "50 % der VS")),
     transparenz_ein_werk=(False, P, "Leistungsübersicht, AVB separat"), transparenz_uebersicht=(True, P, None),
    )

BYPV_SRC = dict(url="https://www.diebayerische.de/dam/jcr:0fb5f36b-d748-4a86-9908-e794becf4241/B%20299502%20AVB%20Erneuerbare%20Energien%20PLUS%202025_bf.pdf",
                dokument="die Bayerische Sonderbedingungen Erneuerbare Energien Plus (VGB EE 2026, Baustein zur Wohngebäudeversicherung, B 299502)", stand="2026", abgerufen="2026-12-25")
def bypv():
    P = "Bayerische VGB EE Plus"
    return basis(
     allgefahren=(True, P + " B 2.1", "Bedienungsfehler, Kurzschluss, Überspannung"),
     diebstahl=(True, P + " B 2.1", "Diebstahl, Einbruch, Vandalismus, Raub"),
     tierbiss=(True, P + " B 2.1 h", None),
     elementar=(False, P + " B 2.3", "über Wohngebäude bzw. separaten Baustein"),
     feuer_blitz=(True, P + " B 1.1", "über Wohngebäude; Blitzschutz mitversichert?"),
     konstruktionsfehler=(True, P + " B 2.1 b", None),
     speicher=(True, P + " B 1.1 a", "wenn mit der PV verbunden"),
     wallbox=(False, P, NG),
     ertragsausfall=(True, P + " B 8 f", "2 € je kWp und Tag, 1 Tag Selbstbehalt"),
     minderertrag=(True, P + " B 4", "unter 90 % der Prognose, max. 10.000 €"),
     betreiberhaftpflicht=(False, P, NG),
     neuwert=(True, P + " B 7 a, 8 d", "Neuwert, ohne Wiederherstellung Zeitwert"),
     ertragsausfall_monate=(12, P + " B 8 f", None),
     selbstbeteiligung=(150, P + " B 8 l", None),
     unterversicherungsverzicht=(False, P + " B 8 j", "anteilige Kürzung"),
     grobe_fahrlaessigkeit=(False, P + " B 8 k", "nur bis 5.000 €"),
     keine_wartungspflicht=(False, P + " B 10 a 1", "Wartung im Herstellerintervall durch Fachbetrieb"),
     garantie_vorleistung=(True, P + " B 2.3 a 7", "Vorleistung, wenn Dritter bestreitet"),
     kuendigungsverzicht=(False, P + " C 3", NG), innovationsklausel=(True, P + " B 6 b, 8 a", None),
     vorsorge=(True, P + " B 7 c", "20 %, max. 5.000 €"),
     transparenz_ein_werk=(False, P, "Baustein zur Wohngebäudeversicherung"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

VPVPV_SRC = dict(url="https://www.vpv.de/media/content/produkte/dokumente/wohnen-und-kfz/photovoltaik/photovoltaik-bedingungen.pdf",
                 dokument="VPV Photovoltaikversicherung SolarSafe, Versicherungsbedingungen (Teil A–C); Ertragsausfall-Werte aus dem Prospekt", stand="2026", abgerufen="2027-01-01")
def vpvpv():
    P = "VPV AVB Photovoltaik"; Q = "VPV Prospekt Photovoltaik"
    return basis(
     allgefahren=(True, P + " A1.2.1", "unvorhergesehene Beschädigung, inkl. Bedienfehler, Überspannung"),
     diebstahl=(True, P + " A1.2.1", None), tierbiss=(True, P + " C2.2", "z. B. Marder"),
     elementar=(True, P + " A1.2.1", "Sturm, Frost, Eisgang, Überschwemmung; Schneedruck nicht ausdrücklich?"),
     feuer_blitz=(True, P + " A1.2.1", None),
     konstruktionsfehler=(True, P + " A1.2.1", "Konstruktions-, Material- und Ausführungsfehler"),
     speicher=(True, P + " C2.1.1", "Abzug 1 % (Lithium) bzw. 2 % (Blei) je Monat, max. 80 %"),
     wallbox=(True, P + " C2.1", "bis 2.500 € je Schaden"),
     ertragsausfall=(True, Q, "bis 2,50 € je kWp und Tag; C7 nicht gelesen?"), minderertrag=(True, Q, "ab 10 % Unterschreitung; C9 nicht gelesen?"),
     betreiberhaftpflicht=(False, Q, "optional"),
     neuwert=(False, P + " A3.1.4", "Zeitwert, wenn nicht repariert oder ersetzt wird; Speicher mit Abzug"),
     ertragsausfall_monate=(9, Q, "9 Monate?"),
     selbstbeteiligung=(150, Q, "150 € je Schaden; im Vertrag festgelegt?"),
     unterversicherungsverzicht=(True, P + " C2.4", "bis dokumentierte Summe + 50 %, max. 450.000 €"),
     grobe_fahrlaessigkeit=NA, keine_wartungspflicht=NA, garantie_vorleistung=NA,
     kuendigungsverzicht=(False, P + " B2.2.1", "Kündigung nach Schaden durch beide Seiten möglich"),
     innovationsklausel=(True, Q, "C2.15 nicht gelesen?"),
     vorsorge=(True, P + " C2.5", "bis dokumentierte Summe + 50 %"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk Teil A–C"), transparenz_uebersicht=(False, P, "keine Leistungstabelle in den AVB"),
    )

TARIFE = [
 T(id="inter-photovoltaik-exklusiv", gesellschaft="inter-allgemeine-versicherung", anbieter="INTER", produkt="Photovoltaikversicherung", tarif="Exklusiv", stufe="komfort", quelle=INTPV_SRC, k=intpv(False)),
 T(id="inter-photovoltaik-premium", gesellschaft="inter-allgemeine-versicherung", anbieter="INTER", produkt="Photovoltaikversicherung", tarif="Premium", stufe="premium", quelle=INTPV_SRC, k=intpv(True)),
 T(id="bayerische-erneuerbare-energien-plus", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Erneuerbare Energien Plus", tarif="VGB EE 2026", stufe="komfort", quelle=BYPV_SRC, k=bypv()),
 T(id="vpv-photovoltaik-solarsafe", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Photovoltaikversicherung", tarif="SolarSafe", stufe="komfort", quelle=VPVPV_SRC, k=vpvpv()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-photovoltaik.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "photovoltaik"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "photovoltaik", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-photovoltaik.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
