# Erfassung der Schwere-Krankheiten-Tarife (Dread Disease) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Überlebenszeit in Tagen, Wartezeit in Monaten, Rücktrittsfrist in Jahren.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-dd.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-dd.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----
NDD_SRC = dict(url="https://www.nuernberger.de/pdf/LV304_500_pf.pdf",
               dokument="NÜRNBERGER Dread Disease Komfort/Premium, Produktbroschüre LV304 (Stand 07.2026)", stand="2026-07", abgerufen="2026-12-25")
def ndd(p):
    P = "Nürnberger Broschüre LV304"
    return basis(
     anzahl_krankheiten=(50, P, "mehr als 50 schwere Erkrankungen"),
     teilleistungen=(True, P, "50 % bei Krebs, Herzinfarkt, Schlaganfall, MS im Frühstadium"),
     kinder=(True, P, "bis 18 Jahre beitragsfrei mit 50 %"),
     mehrfachleistung=(True, P, "Zweitschutz: 2. Kapital") if p else (False, P, "Zweitschutz nur im Premium"),
     demenz_parkinson=NA, ms=(True, P, None),
     soforthilfe=(True, P, "bis 5.000 € ab Diagnose") if p else (False, P, "nur Premium"),
     todesfall=(True, P, "vorgezogene Leistung bei Lebenserwartung unter 12 Monaten"),
     ueberlebenszeit_tage=(14, P, None), wartezeit_monate=NA,
     nachversicherung=(True, P, "mit und ohne Ereignis"), leistungsdynamik=(True, P, "Inflations-Schutz optional?"),
     krieg_passiv=NA, abc_terror=NA, verzicht_19_4=NA, ruecktritt_frist=NA, stundung=NA, weltweit=NA,
     transparenz_ein_werk=(False, P, "Broschüre, AVB separat"), transparenz_uebersicht=(True, P, None),
    )

SLDD_SRC = dict(url="https://www.swisslife.de/content/dam/de/documents/db/18329.pdf",
                dokument="Swiss Life Schwere-Krankheiten-Option, Zusatzversicherung zur BU (AVB_BC_SKZ_2025_01, Stand 01.2025)", stand="2025-01", abgerufen="2026-12-25")
def sldd():
    P = "Swiss Life AVB SKZ 2025"
    return basis(
     anzahl_krankheiten=(10, P, "Krebs, Herzinfarkt, Schlaganfall, MS, Querschnitt, Koma, Blindheit, Taubheit, Sprachverlust, Hirnverletzung"),
     teilleistungen=(False, P, "Frühstadien von Krebs ausgeschlossen"),
     kinder=(False, P, NG),
     mehrfachleistung=(True, P, "jede Krankheit einmal, 3 Monate Abstand"),
     demenz_parkinson=(False, P, "nicht versichert"), ms=(True, P + " Ziff. 1.8", None),
     soforthilfe=(False, P, NG), todesfall=(False, P, NG),
     ueberlebenszeit_tage=(28, P + " Ziff. 1.1", "Fälligkeit 28 Tage nach Diagnose"), wartezeit_monate=(0, P, "keine Wartezeit genannt?"),
     nachversicherung=(False, P + " Ziff. 8.3", "nur bei sinkendem Bonus"), leistungsdynamik=(False, P, NG),
     krieg_passiv=(True, P + " § 4", "passive Kriegsrisiken versichert"), abc_terror=(True, P + " § 4", "Ausschluss nur bei Massengefährdung mit Treuhänder"),
     verzicht_19_4=(True, P + " Ziff. 5.3.5", "Verzicht bei schuldloser Verletzung"), ruecktritt_frist=(5, P + " Ziff. 5.3.5", None),
     stundung=(True, P + " Ziff. 6.4", "wie Hauptversicherung"), weltweit=(True, P + " Ziff. 2.4", None),
     transparenz_ein_werk=(False, P, "Zusatzbedingungen zur BU"), transparenz_uebersicht=(False, P, "keine Tabelle"),
    )

TARIFE = [
 T(id="nuernberger-dread-disease-komfort", gesellschaft="nurnberger-leben", anbieter="NÜRNBERGER", produkt="Dread Disease", tarif="Komfort", stufe="komfort", quelle=NDD_SRC, k=ndd(False)),
 T(id="nuernberger-dread-disease-premium", gesellschaft="nurnberger-leben", anbieter="NÜRNBERGER", produkt="Dread Disease", tarif="Premium", stufe="premium", quelle=NDD_SRC, k=ndd(True)),
 T(id="swiss-life-schwere-krankheiten-option", gesellschaft="swiss-life-se", anbieter="Swiss Life", produkt="Schwere-Krankheiten-Option (zur BU)", tarif="SKZ 2025", stufe="komfort", quelle=SLDD_SRC, k=sldd()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-dd.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "dd"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "dd", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-dd.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
