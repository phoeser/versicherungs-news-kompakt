# Erfassung der Betriebshaftpflicht-Tarife (kleine Betriebe) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Summen und SB in €.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-bhv.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-bhv.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----

AZ_SRC = dict(url="https://goa-cdeportale.allianz.de/FH-/--0/FH---0102Z0.pdf.open.pdf",
              dokument="Allianz Unternehmensschutz Haftpflicht, Leistungsübersicht FH---0102Z0 (07V, Druck 5.22)", stand="2022-05", abgerufen="2026-12-25")
def az(st):
    P = "Allianz FH---0102Z0"
    ds = {"basis": 3, "smart": 3, "komfort": 5, "premium": 10}[st]
    tae = {"basis": 0, "smart": 150000, "komfort": 300000, "premium": 600000}[st]
    return basis(
     mietsach_beweglich=(st in ("komfort", "premium"), P, "300.000 € bzw. 600.000 €" if st in ("komfort","premium") else "nicht in dieser Stufe"),
     taetigkeitsschaeden=(tae > 0, P, None), taetigkeit_summe=(tae, P, None),
     schluesselverlust=(True, P, "im Umfang genannt"),
     umweltschaden=(st != "basis", P, "Baustein I bzw. I+II, 1 Mio. €"),
     produkt_erweitert=(st != "basis", P, "150.000 €"),
     forderungsausfall=(st == "premium", P, "150.000 €" if st == "premium" else "nicht in dieser Stufe"),
     deckungssumme=(ds, P, None),
     ausland_usa=(False, P, "direkter Export ohne USA"),
     subunternehmer=(True, P, "Beauftragung mitversichert"),
     transparenz_uebersicht=(True, P, "Leistungsübersicht je Stufe"),
    )
MH_SRC = dict(url="https://makler.mannheimer.de/cms-media/g/makler_portal/betriebs_und_berufshaftpflicht/angebot_und_beratung/hf_022_0725.pdf",
              dokument="Mannheimer Betriebshaftpflicht, Leistungsübersicht HF_022 (07/2025)", stand="2025-07", abgerufen="2026-12-25")
def mh():
    P = "Mannheimer HF_022"
    return basis(
     mietsach_gebaeude=(True, P, "bis zur Sachschadensumme"), mietsach_beweglich=(True, P, "500.000 €"),
     taetigkeitsschaeden=(True, P, None), taetigkeit_summe=(1000000, P, None),
     schluesselverlust=(True, P, "bis 6 Mio. €"), umweltschaden=(True, P, "Umweltrisiko 3 Mio. €"),
     deckungssumme=(3, P, "auf Wunsch höher"), ausland_usa=(False, P, "Export ohne USA/Kanada"),
     besserstellung=(True, P, "Markt und Vorversicherung je 1 Mio. €"),
     transparenz_uebersicht=(True, P, "Leistungsübersicht"),
    )
BY_SRC = dict(url="https://www.dieBayerische.de/dam/jcr:dce2639f-bb53-4f88-a4e7-4221f0449331/220101_leistungsuebersicht_gewerbe.pdf",
              dokument="die Bayerische Betriebs- und Berufshaftpflicht, Leistungsübersicht B 220124 (06.22)", stand="2022-06", abgerufen="2026-12-25")
def by():
    P = "Bayerische B 220124"
    return basis(
     mietsach_gebaeude=(True, P, "Feuer, Wasser, Abwasser voll; sonst 100.000 €"), mietsach_beweglich=(True, P, "100.000 €"),
     taetigkeitsschaeden=(True, P, "Tätigkeits- und Obhutsschäden"), schluesselverlust=(True, P, "Folgeschäden 25.000 €"),
     allmaehlichkeit=(False, P, "nur optional"), abwasser=(True, P, None), umweltschaden=(True, P, "Grunddeckung 500.000 €"),
     nachbesserung=(True, P, "100.000 €, SB 500 €"), produkt_erweitert=(False, P, "nur für bestimmte Branchen"),
     datenhaftpflicht=(True, P, "100.000 €"), be_entladen=(True, P, None), forderungsausfall=(True, P, "50.000 €"),
     ausland_usa=(False, P, "ohne USA/Kanada"), subunternehmer=(False, P, "nur optional"),
     besserstellung=(True, P, "bis 500.000 €"), vorsorge=(True, P, None),
     transparenz_uebersicht=(True, P, "Leistungsübersicht"),
    )
TARIFE = [T(id=f"allianz-unternehmensschutz-haftpflicht-{s}", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Unternehmensschutz Haftpflicht", tarif=s.capitalize(), stufe=s if s in ("basis","komfort","premium") else "komfort", quelle=AZ_SRC, k=az(s)) for s in ("basis","smart","komfort","premium")] + [
 T(id="mannheimer-betriebshaftpflicht", gesellschaft="mannheimer-versicherung", anbieter="Mannheimer", produkt="Betriebshaftpflicht", tarif="HF_022", stufe="komfort", quelle=MH_SRC, k=mh()),
 T(id="bayerische-betriebshaftpflicht", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Betriebs- und Berufshaftpflicht", tarif="B 220124", stufe="komfort", quelle=BY_SRC, k=by()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-bhv.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "bhv"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "bhv", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-bhv.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
