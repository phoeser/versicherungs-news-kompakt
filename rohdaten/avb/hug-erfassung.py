# Erfassung der Haus- und Grundbesitzer-Haftpflicht-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Deckungssumme in Mio. €, sonstige Beträge in €, bis Deckungssumme = 999999999, Bausumme in €, Tank in Litern, PV in kWp (999 = ohne Grenze).
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-hug.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-hug.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----
BYH_SRC = dict(url="https://www.diebayerische.de/dam/jcr:62fde983-865f-4732-abb3-df62daa41b0e/299304_avb_bbr_haus-und-grundbesitzerhaftpflicht_2025_bf.pdf",
               dokument="die Bayerische AVB BBR Haus- und Grundbesitzerhaftpflicht 2025 (299304, Stand 06/2025)", stand="2025-06", abgerufen="2026-12-25")
def byh():
    P = "Bayerische AVB BBR HuG 2025"
    return basis(
     bauherren=(True, P + " A 6.3", "Bausumme bis 200.000 €, Eigenleistung bis 100.000 €"),
     gewaesserschaden=(True, P + " B 1.1", "Tanks bis 10.000 l/kg"),
     allmaehlichkeit=(False, P, NG),
     mietsach=(False, P + " A 8.5", "gemietete, geleaste, geliehene Sachen ausgeschlossen"),
     photovoltaik=(True, P + " A 6.2", "PV, Solar, Wind inkl. Einspeisung"),
     personal=(True, P + " A 2.1", None), winterdienst=(True, P + " A 6.1", "Streuen und Schneeräumen"),
     vermoegensschaeden=(True, P + " A 7", "bis 25 Mio. €"),
     forderungsausfall=(True, P + " A 6.10", "nur bei bestehender Gebäudeversicherung Feuer/Leitungswasser?"),
     weg=(True, P + " A 2.2", "WEG-Verwalter und Wohnungseigentümer"),
     deckungssumme=(25, P + " A 5.1", "max. 15 Mio. € je Person"), bausumme=(200000, P + " A 6.3", None),
     tank_liter=(10000, P + " B 1.1", None), pv_kwp=(999, P + " A 6.2", "keine kWp-Grenze genannt"),
     selbstbeteiligung=(0, P + " A 5.3", "nur falls vereinbart"),
     ausland=(False, P + " A 6.8", "nur Schäden, die vom Grundstück im Inland ausgehen"),
     umwelt=(True, P + " B 2.2", "EU-Umwelthaftung?"), baeume=(False, P, NG),
     innovationsklausel=(True, P + " D 2", "Innovationsgarantie"), besserstellung=(True, P + " D 3", "Best-Leistungs-Garantie"),
     leistungsgarantie_gdv=(True, P + " D 1", None), kuendigungsverzicht=(False, P, NG),
     vorsorge=(True, P + " A 9", None),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

VPH_SRC = dict(url="https://www.vpv.de/media/content/produkte/dokumente/recht-und-haftpflicht/haus-und-grundbesitzerhaftpflicht/haus-und-grund-bauherren-photovoltaik-gewaesserschadenhaftpflicht-bedingungen-7447-1024.pdf",
               dokument="VPV Bedingungen Haus- und Grund-, Bauherren-, Photovoltaik- und Gewässerschadenhaftpflicht (7447, Stand 06.2026)", stand="2026-06", abgerufen="2026-12-25")
def vph(ex):
    P = "VPV Bedingungen HuG 7447"; L = lambda a, b: b if ex else a
    return basis(
     bauherren=(True, P + " A1 Ziff. 6.2", L("bis 100.000 €", "bis 250.000 €")),
     gewaesserschaden=(True, P + " A3 Ziff. 1.1", L("Kleingebinde 50 l, gesamt 500 l", "Kleingebinde 100 l, gesamt 1.000 l")),
     allmaehlichkeit=(True, P + " A1 Ziff. 6.5.2", None),
     mietsach=(False, P + " A1 Ziff. 7.5", "gemietete Sachen ausgeschlossen"),
     photovoltaik=(True, P + " A1 Ziff. 6.9", "bis 20 kWp bzw. 150 m²"),
     personal=(True, P + " A1 Ziff. 2.1.1", None), winterdienst=(True, P + " A1 Ziff. 6.1", None),
     vermoegensschaeden=(True, P + " A1 Ziff. 6.8", "inkl. Datenschutzverstöße"),
     forderungsausfall=NA, weg=NA,
     deckungssumme=NA, bausumme=(L(100000, 250000), P + " A1 Ziff. 6.2", None),
     tank_liter=(L(500, 1000), P + " A3 Ziff. 1.1", None), pv_kwp=(20, P + " A1 Ziff. 6.9", None),
     selbstbeteiligung=(0, P + " A1 Ziff. 5.4", "nur wenn vereinbart"),
     ausland=(False, P + " A1 Ziff. 6.7", "nur vom Inland ausgehende Schäden"),
     umwelt=NA, baeume=(False, P, NG),
     innovationsklausel=(ex, P + " A1 Ziff. 11", L("nur Exklusiv", None)), besserstellung=(False, P, NG),
     leistungsgarantie_gdv=(True, P + " A1 Ziff. 10", None), kuendigungsverzicht=(False, P, NG),
     vorsorge=(True, P + " A1 Ziff. 9.1", None),
     transparenz_ein_werk=(True, P, "HuG, Bauherren, PV und Gewässer in einem Werk"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

VHH_SRC = dict(url="https://www.vhv.de/ds/102.0005.73.pdf",
               dokument="VHV Verbraucherinformation Haus- und Grundbesitzer-Haftpflicht KLASSIK-GARANT (AVB HuG KLASSIK-GARANT 2024, HVG 0924 PC, Stand 06/2026)", stand="2026-06", abgerufen="2026-12-25")
def vhh():
    P = "VHV AVB HuG KLASSIK-GARANT 2024"
    return basis(
     bauherren=(True, P + " A1-6.2", "Bausumme bis 100.000 €"),
     gewaesserschaden=(True, P + " A1-6.1 f, A2-2", "Heizöltanks bis 10.000 l"),
     allmaehlichkeit=(True, P + " A1-6.5 c", None),
     mietsach=(True, P + " A1-6.9", "bis zur Versicherungssumme ohne SB"),
     photovoltaik=(True, P + " A1-6.1 d", "inkl. Balkonkraftwerke"),
     personal=(True, P + " A1-2.1.1.1", None), winterdienst=(True, P + " A1-6.1 a", None),
     vermoegensschaeden=(True, P + " A1-6.8", None),
     forderungsausfall=(True, P + " A3", "auch bei Vorsatz des Schädigers"),
     weg=NA,
     deckungssumme=(50, P + " A1-5.1", "30 oder 50 Mio. €, max. 15 Mio. € je Person"), bausumme=(100000, P + " A1-6.2", None),
     tank_liter=(10000, P + " A2-2", None), pv_kwp=(999, P + " A1-6.1 d", "keine kWp-Grenze genannt"),
     selbstbeteiligung=(0, P + " A1-5.4", "nur falls vereinbart"),
     ausland=(False, P + " A1-6.7", "nur vom Inland ausgehende Schäden"),
     umwelt=NA, baeume=(False, P, NG),
     innovationsklausel=(True, P + " Präambel", "Leistungs-Update-Garantie"), besserstellung=(False, P, NG),
     leistungsgarantie_gdv=(True, P + " Präambel", "GDV-Musterbedingungen 2020"), kuendigungsverzicht=(False, P + " B2-2", "Kündigung nach Schaden möglich"),
     vorsorge=(True, P + " A1-9", None),
     transparenz_ein_werk=(True, P, "Verbraucherinformation mit AVB"), transparenz_uebersicht=(True, P, "Produktübersicht"),
    )

TARIFE = [
 T(id="bayerische-hug", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Haus- und Grundbesitzerhaftpflicht", tarif="BBR HuG 2025", stufe="komfort", quelle=BYH_SRC, k=byh()),
 T(id="vpv-hug", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Haus- und Grundbesitzerhaftpflicht", tarif="Standard", stufe="basis", quelle=VPH_SRC, k=vph(False)),
 T(id="vpv-hug-exklusiv", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Haus- und Grundbesitzerhaftpflicht", tarif="Exklusiv", stufe="premium", quelle=VPH_SRC, k=vph(True)),
 T(id="vhv-hug-klassik-garant", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Haus- und Grundbesitzer-Haftpflicht", tarif="KLASSIK-GARANT", stufe="komfort", quelle=VHH_SRC, k=vhh()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-hug.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "hug"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "hug", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-hug.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
