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


VHV_SRC = dict(url="https://www.vhv.de/ds/101.0031.289.pdf", dokument="VHV FIRMENPROTECT Haftpflicht für Handel, Handwerk, Dienstleistung, Produktinformation 101.0031.289 (Druck 08.2019)", stand="2019-08", abgerufen="2026-12-25")
def vhv():
    P = "VHV 101.0031.289"
    return basis(
     mietsach_gebaeude=(True, P, None), mietsach_beweglich=(True, P, "300.000 €, Mietdauer bis 3 Monate"),
     taetigkeitsschaeden=(True, P, "inkl. Bearbeitungsschäden"), taetigkeit_summe=(5, P, "bis zur Versicherungssumme?") if False else (5000000, P, "bis zur Versicherungssumme"),
     schluesselverlust=(True, P, "Folgeschäden 300.000 €"), abwasser=(True, P, None), umweltschaden=(True, P, "USchadG inkl. Grundwasser"),
     produkt_erweitert=(True, P, "inkl. vereinbarte Eigenschaften"), datenhaftpflicht=(True, P, "Internetschäden 1 Mio. €"), be_entladen=(True, P, None),
     deckungssumme=(5, P, "pauschal"), selbstbeteiligung=(0, P, "keine generelle SB"), ausland_usa=(False, P, "Betriebsstätten ohne USA/Kanada"),
     subunternehmer=(True, P, None), innovationsklausel=(True, P, "Leistungs-Update-Garantie"), transparenz_uebersicht=(True, P, "Produktinformation"),
    )
HK_SRC = dict(url="https://www.haftpflichtkasse.de/export/sites/default/.downloads/Downloadcenter/Broschueren/Broschuere_Firmenkunden.pdf", dokument="Haftpflichtkasse Firmenkunden-Broschüre, Betriebshaftpflicht (Stand 01.07.2023)", stand="2023-07", abgerufen="2026-12-25")
def hk():
    P = "Haftpflichtkasse Broschüre Firmenkunden"
    return basis(
     mietsach_gebaeude=(True, P, "Brand, Leitungswasser, Abwasser; sonst SB 10 %"), mietsach_beweglich=(False, P, "für BHV nicht genannt"),
     taetigkeitsschaeden=(True, P, "SB 10 %, mind. 100 €"), taetigkeit_summe=(100000, P, None), schluesselverlust=(True, P, "100.000 €"),
     abwasser=(True, P, None), umweltschaden=(True, P, "3 Mio. €"), nachbesserung=(True, P, "100.000 €"), produkt_erweitert=(True, P, None),
     datenhaftpflicht=(True, P, "100.000 €"), be_entladen=(True, P, None), forderungsausfall=(False, P, "nicht in der BHV"),
     deckungssumme=(10, P, "3 Mio. €, wählbar 5 oder 10 Mio. €"), selbstbeteiligung=(100, P, "meist 10 %, mind. 100 €"),
     ausland_usa=(False, P, "direkte Exporte nur Europa"), vorsorge=(True, P, None), transparenz_uebersicht=(False, P, "Broschüre"),
    )
RV_SRC = dict(url="https://www.ruv.de/dam/jcr:19b3eb8b-6002-434d-984c-4a7145b9a1b7/HAI_Hersteller_H%C3%A4ndler_ITK_Leistungs%C3%BCbersicht_flach.2024-11-20-11-23-39.pdf", dokument="R+V Haftpflicht All Inclusive Hersteller und Händler, Leistungsübersicht HAI Individual (11/2024)", stand="2024-11", abgerufen="2026-12-25")
def rv():
    P = "R+V HAI Leistungsübersicht"
    return basis(
     mietsach_gebaeude=(True, P, "Ziffer 2.5"), mietsach_beweglich=(True, P, "Ziffer 2.5.1, SB 250 €"),
     taetigkeitsschaeden=(True, P, "Ziffer 2.7.1"), taetigkeit_summe=(5000000, P, "SB 250 €"), schluesselverlust=(True, P, "Ziffer 2.6"),
     allmaehlichkeit=NA, abwasser=(True, P, "Ziffer 2.15"), umweltschaden=(True, P, "Ziffer 4.3, 3 Mio. €"),
     nachbesserung=(True, P, "Ziffer 3.4.3–3.4.4, bis 5 Mio. €"), produkt_erweitert=(True, P, "Ziffer 3.6, 10 Mio. €"),
     datenhaftpflicht=(True, P, "Ziffer 2.28, 5 Mio. €"), be_entladen=(True, P, "Ziffer 2.7.7"), forderungsausfall=(False, P, "nicht enthalten"),
     deckungssumme=(3, P, "3-fach maximiert"), selbstbeteiligung=(250, P, None), ausland_usa=(True, P, "Ziffer 2.25.1, 10 Mio. €, SB 10.000 €"),
     subunternehmer=(True, P, "Ziffer 2.3, 2.8"), innovationsklausel=(True, P, "Aktualisierungs-Versprechen Ziffer 1.13"), vorsorge=(True, P, "Ziffer 1.16"),
     transparenz_uebersicht=(True, P, "Leistungsübersicht mit Ziffern"),
    )
TARIFE += [
 T(id="vhv-firmenprotect-hhd", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="FIRMENPROTECT Handel, Handwerk, Dienstleistung", tarif="09/2019", stufe="komfort", quelle=VHV_SRC, k=vhv()),
 T(id="haftpflichtkasse-betriebshaftpflicht", gesellschaft="haftpflichtkasse", anbieter="Haftpflichtkasse", produkt="Betriebshaftpflicht", tarif="2023", stufe="komfort", quelle=HK_SRC, k=hk()),
 T(id="ruv-hai-hersteller-haendler", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="Haftpflicht All Inclusive Hersteller/Händler", tarif="HAI Individual", stufe="premium", quelle=RV_SRC, k=rv()),
]


AL_SRC = dict(url="https://www.vermittlerportal.de/sach/sach-gewerbe/sach-produkte/sach-gewerbliche-haftpflicht/deklarationsvergleich-haftpflicht-industrie-handel-gewerbe-fhs065.pdf", dokument="Alte Leipziger Gewerbliche Haftpflicht Tarif 1 Industrie, Handel und Gewerbe, Leistungsvergleich classic & comfort (FHS 065, 10.2021)", stand="2021-10", abgerufen="2027-01-01")
def al(cf):
    P = "Alte Leipziger FHS 065"
    return basis(
     mietsach_gebaeude=(True, P, "3 Mio. €" if cf else "1 Mio. €, SB 10 %"), mietsach_beweglich=(True, P, "3 Mio. €" if cf else "300.000 €"),
     taetigkeitsschaeden=(True, P, "Bearbeitungsschäden"), taetigkeit_summe=(3000000 if cf else 1000000, P, None),
     schluesselverlust=(True, P, "3 Mio. €" if cf else "100.000 €"), abwasser=(True, P, "nur Abscheider"), umweltschaden=(True, P, "USV bis 4 Mio. €"),
     nachbesserung=(True, P, "3 Mio. €"), produkt_erweitert=(True, P, None), datenhaftpflicht=(True, P, "3 Mio. €" if cf else "100.000 €"),
     be_entladen=(True, P, None), forderungsausfall=(False, P, "nicht im Leistungsvergleich"),
     deckungssumme=(3, P, "Summe laut Leistungsvergleich"), selbstbeteiligung=(500 if cf else 250, P, "500 €" if cf else "10 %, mind. 250 €"),
     ausland_usa=(False, P, "Direktexport USA/Kanada nur per Sondervereinbarung"), subunternehmer=(True, P, "Beauftragung versichert"),
     besserstellung=(cf, P, "Besitzstandsgarantie 500.000 €" if cf else "nicht in classic"), innovationsklausel=(True, P, "Update-Garantie"),
     vorsorge=(True, P, None), transparenz_uebersicht=(True, P, "Leistungsvergleich mit GDV-Abweichungen"),
    )
TARIFE += [
 T(id="alte-leipziger-betriebshaftpflicht-classic", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Gewerbliche Haftpflicht Tarif 1", tarif="classic", stufe="komfort", quelle=AL_SRC, k=al(False)),
 T(id="alte-leipziger-betriebshaftpflicht-comfort", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Gewerbliche Haftpflicht Tarif 1", tarif="comfort", stufe="premium", quelle=AL_SRC, k=al(True)),
]

MB_SRC = dict(url="https://www.mecklenburgische.de/pdfs/produkte/vertragsinformationen/betriebshaftpflicht_vertragsinformationen.pdf", dokument="Mecklenburgische, Vertragsinformationen zur gewerblichen Haftpflicht-Versicherung 83-AHG-0126 (AHB 2024, BBR 10 D, Stand 01/2026)", stand="2026-01", abgerufen="2027-01-02")
def mb(kf):
    P = "Mecklenburgische BBR 10 D"
    opt = "nur mit Vereinbarung (Grunddeckung)"
    return basis(
     mietsach_gebaeude=(True, P, "3 Mio. €" if kf else "300.000 €"), mietsach_beweglich=(kf, P, "50.000 €, SB 500 €" if kf else opt),
     taetigkeitsschaeden=(True, P + " Ziff. IV Nr. 40", "auf fremden Grundstücken"), taetigkeit_summe=(3000000 if kf else 30000, P + " Ziff. IV Nr. 40", None),
     schluesselverlust=(True, P, "3 Mio. €" if kf else "20.000 €"), abwasser=(True, P, "3 Mio. €" if kf else "300.000 €"),
     umweltschaden=(kf, P, "Umweltschaden-Regress 3 Mio. €" if kf else opt), nachbesserung=(kf, P, "50.000 €" if kf else opt),
     datenhaftpflicht=(True, P + " Ziff. IV Nr. 32/50", "Internet und Datenschutz je 100.000 €"), be_entladen=(True, P, "bis Versicherungssumme"),
     subunternehmer=(True, P, "bis Versicherungssumme"), vorsorge=(True, P, "bis Versicherungssumme"),
     transparenz_uebersicht=(True, P, "Leistungstabellen je Branche"), transparenz_ein_werk=(True, P, "ein Dokument mit AHB und BBR"),
    )
TARIFE += [
 T(id="mecklenburgische-betriebshaftpflicht-grund", gesellschaft="mecklenburgische-versicherung", anbieter="Mecklenburgische", produkt="Gewerbliche Haftpflicht", tarif="Grunddeckung", stufe="basis", quelle=MB_SRC, k=mb(False)),
 T(id="mecklenburgische-betriebshaftpflicht-komfort", gesellschaft="mecklenburgische-versicherung", anbieter="Mecklenburgische", produkt="Gewerbliche Haftpflicht (Business-Kompakt-Police)", tarif="Komfortdeckung", stufe="komfort", quelle=MB_SRC, k=mb(True)),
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
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "bhv", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-bhv.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
