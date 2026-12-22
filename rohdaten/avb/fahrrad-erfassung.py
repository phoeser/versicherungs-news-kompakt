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

TARIFE = [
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
json.dump({"sparte": "fahrrad", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-fahrrad.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
