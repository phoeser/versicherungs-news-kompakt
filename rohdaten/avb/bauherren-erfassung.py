# Erfassung der Bauherren-Haftpflicht-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Deckungssumme in Mio. €, sonstige Beträge in €, bis Deckungssumme = 999999999, Bauzeit in Monaten, Tank in Litern.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-bauherren.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-bauherren.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----
GEVB_SRC = dict(url="https://www.gev-versicherung.de/downloads/pdf/AB-BH-AVB-2026.pdf",
                dokument="GEV Grundeigentümer-Versicherung AVB Bauherrenhaftpflicht 2026 (AVB-BH2026-0326) und Broschüre MA-BH-BL-Direkt-2026", stand="2026-03", abgerufen="2026-12-25")
def gevb():
    P = "GEV AVB BH 2026"
    return basis(
     eigenleistung=(True, P + " A1-2", "bis 50 % der Bausumme, max. 200.000 €, mit fachlicher Kontrolle"),
     eigene_planung=(False, P + " A1-1", "Planung und Bauleitung an Dritte vergeben"),
     gewaesserschaden=(True, P + " A2-1", "bis 150 l je Anlage, gesamt 5.000 l"),
     allmaehlichkeit=(False, P, NG),
     nachbar_senkung=(True, P + " A1-7.1", "Senkungen, Erdrutsche, Unterfangungen"),
     abbruch_grabe=(False, P, "nicht gesondert geregelt"),
     leitungsschaeden=(True, P + " A1-7.1", "Erdleitungen eingeschlossen"),
     mietsach=(False, P + " A1-8.5", "gemietete Sachen ausgeschlossen"),
     vermoegensschaeden=(True, P + " A1-7.8", None),
     umwelt=(True, P + " A2-2", "nur plötzlich und unfallartig"),
     forderungsausfall=(False, P, NG),
     deckungssumme=(15, "Broschüre MA-BH-BL-Direkt-2026", "wählbar 5, 10 oder 15 Mio. €"),
     bauzeit_monate=(24, P + " A1-1", "spätestens 2 Jahre nach Beginn"),
     selbstbeteiligung=(0, P + " A1-6", "nur falls vereinbart"),
     tank_liter=(5000, P + " A2-1", None),
     verlaengerung=(False, P, NG), sprengung=(False, P, NG), mithelfende=(False, P, NG),
     leistungsgarantie_gdv=(True, P + " A1-11", "Abweichung vom GDV-Muster nur zum Vorteil"),
     innovationsklausel=(True, P + " A1-11", None),
     vorsorge=(True, P + " A1-10", None), kuendigungsverzicht=(False, P, NG),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

HUKB_SRC = dict(url="https://www.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_bauherrenhaftpflicht.pdf",
                dokument="HUK-COBURG Allgemeine Versicherungsbedingungen Bauherrenhaftpflicht (Stand 01.09.2020, Kundeninformation HS21120B Stand 06.2026)", stand="2026-06", abgerufen="2026-12-25")
def hukb():
    P = "HUK AVB Bauherrenhaftpflicht"
    return basis(
     eigenleistung=(False, P + " A 2.1.2", "nur wenn gesondert vereinbart"),
     eigene_planung=(False, P + " A 2.1.1", "Planung und Bauleitung an Dritte vergeben"),
     gewaesserschaden=(True, P + " A 2.2.6", "Öltank, Erdwärme, Kleingebinde bis 100 l, gesamt 1.000 l"),
     allmaehlichkeit=(True, P + " A 2.2.3", None),
     nachbar_senkung=(True, P + " A 2.2.12", None),
     abbruch_grabe=(True, P + " A 2.2.1, 2.2.15", "inkl. Unterfangung"),
     leitungsschaeden=NA,
     mietsach=(False, P + " A 2.3.8", "gemietete Sachen ausgeschlossen"),
     vermoegensschaeden=(True, P + " A 1.1.2", None),
     umwelt=(True, P + " A 2.2.14", "nur plötzliche Betriebsstörung"),
     forderungsausfall=(False, P, NG),
     deckungssumme=(15, P + " A 1.2", "Jahreshöchstleistung das Doppelte"),
     bauzeit_monate=(36, P + " C 1.2", "spätestens 3 Jahre nach Beginn"),
     selbstbeteiligung=(0, P, "keine Selbstbeteiligung genannt?"),
     tank_liter=(1000, P + " A 2.2.6", None),
     verlaengerung=(False, P + " C 1.2", "Vertrag verlängert sich nicht"),
     sprengung=(True, P + " A 2.2.5", "Erschütterungen versichert?"), mithelfende=(False, P + " A 2.1.2", "keine Deckung für Arbeitsunfälle"),
     leistungsgarantie_gdv=(True, P + " A 2.2.18", None),
     innovationsklausel=(True, P + " A 2.2.17", "Innovationsgarantie"),
     vorsorge=NA, kuendigungsverzicht=(False, P, NG),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

WUB_SRC = dict(url="https://www.wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/haftpflicht/bauherren_haftpflichtversicherung/3033_AVB_Bauherren-HV_privat.pdf",
               dokument="Württembergische AVB Bauherren-HV privat (Formular 3033, Stand 01.06.2026)", stand="2026-06", abgerufen="2026-12-25")
def wub():
    P = "Württ. AVB Bauherren-HV 3033"
    return basis(
     eigenleistung=(False, P + " A1-1.2.1", "nur bei besonderer Vereinbarung"),
     eigene_planung=(False, P + " A1-1.2.2", "nur bei besonderer Vereinbarung"),
     gewaesserschaden=(True, P + " A2-1", "100 l je Anlage, gesamt 1.000 l"),
     allmaehlichkeit=(True, P + " A1-6.9", None),
     nachbar_senkung=(True, P + " A1-6.1", None),
     abbruch_grabe=(True, P + " A1-6.2", "Abbruch- und Einreißarbeiten"),
     leitungsschaeden=(True, P + " A1-6.10", None),
     mietsach=(False, P + " A1-7.5", "gemietete Sachen ausgeschlossen"),
     vermoegensschaeden=(True, P + " A1-6.8", None),
     umwelt=(True, P + " A2-2", None),
     forderungsausfall=(False, P, NG),
     deckungssumme=NA,
     bauzeit_monate=(24, P + " A1-1.1", "spätestens 2 Jahre nach Beginn"),
     selbstbeteiligung=(0, P + " A1-5.4", "nur bei besonderer Vereinbarung"),
     tank_liter=(1000, P + " A2-1", None),
     verlaengerung=(False, P + " A1-1.1", "Verlängerungsklausel gilt nicht"),
     sprengung=(False, P + " A1-6.2", "Sprengschäden unter 150 m ausgeschlossen"), mithelfende=(False, P, NG),
     leistungsgarantie_gdv=(False, P, NG), innovationsklausel=(False, P, NG),
     vorsorge=NA, kuendigungsverzicht=(False, P, NG),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

WGVB_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/bauleistung_bauherren.pdf",
                dokument="WGV AVB Bauleistung und Bauherrenhaftpflicht (AVB Bau 2024, Teil A 1) und Produktseite", stand="2024", abgerufen="2026-12-25")
def wgvb():
    P = "WGV AVB Bau 2024"
    return basis(
     eigenleistung=(False, P + " A.1.1.1.2", "nur wenn eingeschlossen"),
     eigene_planung=(False, P + " A.1.1.1.1", "Planung an Dritte vergeben"),
     gewaesserschaden=(True, P + " A.1.2.1", "100 l je Behälter, gesamt 1.000 l"),
     allmaehlichkeit=(True, P + " A.1.1.6.3", None),
     nachbar_senkung=(True, P + " A.1.1.6.1", None),
     abbruch_grabe=(True, P + " A.1.1.6.5", None),
     leitungsschaeden=NA,
     mietsach=(False, P + " A.1.1.7.5", "gemietete Sachen ausgeschlossen"),
     vermoegensschaeden=(True, P + " A.1.1.6.14", None),
     umwelt=(True, P + " A.1.2.2", "bis 5 Mio. €"),
     forderungsausfall=NA,
     deckungssumme=(15, "Produktseite wgv.de", None),
     bauzeit_monate=(36, P + " A.1.1.1.1", "spätestens 3 Jahre, Verlängerung auf Antrag"),
     selbstbeteiligung=(0, P + " A.1.1.5.4", "nur falls vereinbart"),
     tank_liter=(1000, P + " A.1.2.1", None),
     verlaengerung=NA, sprengung=NA, mithelfende=(False, "Produktseite wgv.de", "Ansprüche mithelfender Personen nicht versichert"),
     leistungsgarantie_gdv=NA, innovationsklausel=NA,
     vorsorge=NA, kuendigungsverzicht=NA,
     transparenz_ein_werk=(False, P, "gemeinsames Werk mit Bauleistung"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

TARIFE = [
 T(id="gev-bauherren", gesellschaft="grundeigentumer-versicherung", anbieter="GEV", produkt="Bauherrenhaftpflicht", tarif="AVB BH 2026", stufe="komfort", quelle=GEVB_SRC, k=gevb()),
 T(id="huk-bauherren", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Bauherrenhaftpflicht", tarif="Standard", stufe="komfort", quelle=HUKB_SRC, k=hukb()),
 T(id="wuerttembergische-bauherren", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Bauherren-Haftpflicht", tarif="AVB 2026", stufe="komfort", quelle=WUB_SRC, k=wub()),
 T(id="wgv-bauherren", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Bauherrenhaftpflicht", tarif="AVB Bau 2024", stufe="komfort", quelle=WGVB_SRC, k=wgvb()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-bauherren.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "bauherren"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "bauherren", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-bauherren.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
