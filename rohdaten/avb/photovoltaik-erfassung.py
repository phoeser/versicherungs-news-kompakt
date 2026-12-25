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

VPVPV_SRC = dict(url="https://vpv.de/content/produkte/dokumente/prospekte-und-bedingungen/photovoltaik-prospekt.pdf",
                 dokument="VPV Photovoltaikversicherung SolarSafe/SolarExtra, Prospekt (Bedingungen ABE 2024)", stand="2024", abgerufen="2026-12-25")
def vpvpv():
    P = "VPV Prospekt Photovoltaik"
    return basis(
     allgefahren=(True, P, "Bedienungsfehler, Überspannung, Kurzschluss"),
     diebstahl=(True, P, None), tierbiss=(True, P, "Marder"),
     elementar=(True, P, "Hagel, Sturm, Frost, Schneedruck, Überschwemmung"),
     feuer_blitz=(True, P, "Feuer, Blitz, Explosion"),
     konstruktionsfehler=(False, P, "vorhandene Mängel und Garantieschäden ausgeschlossen"),
     speicher=(True, P, None), wallbox=(True, P, "Allgefahrenschutz"),
     ertragsausfall=(True, P, "bis 2,50 € je kWp und Tag"), minderertrag=(True, P, "ab 10 % Unterschreitung, max. 50 %"),
     betreiberhaftpflicht=(False, P, "optional"),
     neuwert=(False, P, "Totalschaden zum Zeitwert, mind. Restschuld"),
     ertragsausfall_monate=(9, P, "9 Monate, Erhöhung auf 12 möglich?"),
     selbstbeteiligung=(150, P, "150 € je Schaden"),
     unterversicherungsverzicht=NA, grobe_fahrlaessigkeit=NA, keine_wartungspflicht=NA, garantie_vorleistung=(False, P, "Garantieschäden ausgeschlossen"),
     kuendigungsverzicht=NA, innovationsklausel=(True, P, "Technologiefortschritt"),
     vorsorge=(True, P, None),
     transparenz_ein_werk=(False, P, "Prospekt, AVB separat"), transparenz_uebersicht=(True, P, "Leistungstabelle"),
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
json.dump({"sparte": "photovoltaik", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-photovoltaik.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
