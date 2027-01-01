# Erfassung der Pferdehalter-Haftpflicht-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Deckungssumme in Mio. €, sonstige Beträge in €, bis Deckungssumme = 999999999, Ausland in Monaten (999 = unbegrenzt).
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-pferdehalter.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-pferdehalter.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----

ALP_SRC = dict(url="https://www.alte-leipziger.de/-/media/druckstuecke/deklarationsvergleich/pp/701/deklarationsvergleichpferdehalterhaftpflichtpp701pdf/deklarationsvergleich-pferdehalterhaftpflicht-pp701.pdf",
               dokument="Alte Leipziger Deklarationsvergleich Pferdehalterhaftpflicht pp 701.05 (04.2025), Tarife classic/comfort", stand="2025-04", abgerufen="2026-12-25")
def alp(c):
    P = "AL Deklarationsvergleich pp 701"; L = lambda a, b: b if c else a
    return basis(
     mietsach_immobilie=(True, P, "bis zur Versicherungssumme, SB 250 €"),
     mietsach_beweglich=(True, P, L("Anhänger und sonstige Sachen je 5.000 €", "Anhänger und sonstige Sachen je 10.000 €")),
     fremdreiter=(True, P, None), reitbeteiligung=(True, P, "Mehrbeitrag nicht genannt?"),
     schaeden_reiter=(True, P, "Ansprüche von Fremdreitern und Reitbeteiligten"),
     hueter=(True, P, "nicht gewerbsmäßig"), fohlen=(True, P, "bis 18 Monate nach Geburt"),
     deckschaden_ungewollt=(True, P, None), deckschaden_gewollt=(True, P, None), flurschaden=(True, P, None),
     turniere=(True, P, "Rennen nur nach Vereinbarung"), kutsche=(True, P, "eigene und fremde Kutschen"),
     forderungsausfall=(True, P, None), gefaelligkeit=(False, P, NG),
     deckungssumme=(L(10, 20), P, L(None, "max. 15 Mio. € je Person")), mietsach_summe=(U, P, "bis Versicherungssumme"),
     ausland=(999, P, L("Europa unbegrenzt, sonst 3 Jahre", "Europa unbegrenzt, sonst 5 Jahre")),
     selbstbeteiligung=(0, P, "SB nur für Mietsachschäden (250 €) bzw. Mietsachen (100 €)?"),
     vorsatz_dritter=(False, P, NG), haftung_angehoerige=(False, P, NG),
     gewerblich=(True, P, "gelegentlicher Reitunterricht mitversichert"), krankheitsuebertragung=(False, P, NG),
     innovationsklausel=(True, P, None), besserstellung=(True, P, L("Leistungsgarantie GDV", "Leistungsgarantie GDV und Best-Leistungs-Garantie")),
     kuendigungsverzicht=(False, P, NG), vorsorge=(True, P, "bis zur Versicherungssumme"), mehrere_pferde=(False, P, NG),
     transparenz_ein_werk=(False, P, "Deklarationsvergleich, AVB separat"), transparenz_uebersicht=(True, P, "tabellarischer Vergleich"),
    )

BYP_SRC = dict(url="https://www.diebayerische.de/dam/jcr:a7a03965-924b-4655-9ad7-ba77943289a2/B%20299352_THV2025_Pferde_Tarifvergleich_bf.pdf",
               dokument="die Bayerische Tierhalterhaftpflicht Pferde THV2025, Tarifvergleich B 299352 (06.2025), Tarife Komfort/Prestige", stand="2025-06", abgerufen="2026-12-25")
def byp(p):
    P = "Bayerische Tarifvergleich B 299352"; L = lambda a, b: b if p else a
    return basis(
     mietsach_immobilie=(True, P, L("Stallungen, Boxen, Reithallen, Weiden", "ohne gesonderte Grenze?")),
     mietsach_beweglich=(True, P, "Sattel, Putzzeug, Anhänger; geliehene Anhänger bis 10.000 €"),
     fremdreiter=(True, P, "nicht gewerbsmäßige Fremd- und Gastreiter"),
     reitbeteiligung=(False, P, "nur gegen Zuschlag"),
     schaeden_reiter=(False, P, NG),
     hueter=(True, P, "nicht gewerbsmäßig"), fohlen=(True, P, L("12 Monate", "18 Monate")),
     deckschaden_ungewollt=(True, P, None), deckschaden_gewollt=(True, P, None), flurschaden=(True, P, None),
     turniere=(p, P, L("Turniere ja, unentgeltlicher Reitunterricht nein", "Turniere und unentgeltlicher Reitunterricht")),
     kutsche=(p, P, L("nur geliehene Kutschen bis 50.000 €", "eigene und geliehene Kutschen")),
     forderungsausfall=(p, P, L("nicht enthalten", "ab 500 € Schaden")), gefaelligkeit=(False, P, NG),
     deckungssumme=(L(25, 50), P, "max. 15 Mio. € je Person"), mietsach_summe=(L(50000, U), P, L("50.000 €, SB 250 €?", "ohne Begrenzung?")),
     ausland=(L(999, 999), P, L("Europa unbegrenzt, nicht weltweit?", "Europa und weltweit")),
     selbstbeteiligung=(0, P, "0, 150 oder 500 € wählbar"),
     vorsatz_dritter=(False, P, NG), haftung_angehoerige=(True, P, "Familien- und Haushaltsangehörige"),
     gewerblich=(False, P, NG), krankheitsuebertragung=(False, P, NG),
     innovationsklausel=(True, P, None), besserstellung=(p, P, L("nur Warentest-Garantie", "Best-Leistungs- und Besitzstandsgarantie")),
     kuendigungsverzicht=(False, P, NG), vorsorge=(True, P, "Vorsorgeversicherung bis zur vollen Summe"), mehrere_pferde=(False, P, NG),
     transparenz_ein_werk=(False, P, "Tarifvergleich, AVB separat"), transparenz_uebersicht=(True, P, "tabellarischer Tarifvergleich"),
    )

UEP_SRC = dict(url="https://mas.uelzener.de/frontend/uelzener/assets/pdf/pferd/haftpflicht/Haftpflicht_Leistung.pdf",
               dokument="Uelzener Pferdehalter-Haftpflicht, Leistungsübersicht DOC-43_0325_V01", stand="2025-03", abgerufen="2026-12-25")
def uep():
    P = "Uelzener Leistungsübersicht Pferdehalter"
    return basis(
     mietsach_immobilie=(True, P, "Stallungen, Reithallen, Weiden bis 100.000 €; Räume bis Deckungssumme"),
     mietsach_beweglich=(True, P, "Pferdeanhänger bis 100.000 €"),
     fremdreiter=(True, P, "Fremd- und Gastreiterrisiko"), reitbeteiligung=(True, P, "inkl. Regressverzicht?"),
     schaeden_reiter=(False, P, NG),
     hueter=(True, P, "nicht gewerbsmäßig"), fohlen=(True, P, "bis 24. Lebensmonat beitragsfrei"),
     deckschaden_ungewollt=(True, P, None), deckschaden_gewollt=(True, P, None), flurschaden=(True, P, None),
     turniere=(True, P, "Turniere, Wander- und Distanzritte, Rennen"), kutsche=(False, P, NG),
     forderungsausfall=(True, P, "ab 2.500 € Forderung"), gefaelligkeit=(False, P, NG),
     deckungssumme=(50, P, "wählbar 5, 10 oder 50 Mio. €"), mietsach_summe=(100000, P, "Stallungen, Reithallen, Weiden"),
     ausland=(O, P, "vorübergehend, ohne USA/Kanada; Dauer nicht angegeben"),
     selbstbeteiligung=(0, P, "ohne, 150 € oder 300 € wählbar"),
     vorsatz_dritter=(False, P, NG), haftung_angehoerige=(False, P, NG),
     gewerblich=(True, P, "bis 22.000 € Jahresumsatz"), krankheitsuebertragung=(False, P, NG),
     innovationsklausel=(True, P, "Innovationsgarantie"), besserstellung=(False, P, "Best-Leistung nur als Baustein gegen Mehrbeitrag"),
     kuendigungsverzicht=(False, P, NG), vorsorge=(False, P, NG), mehrere_pferde=(True, P, "Beitrag je Pferd sinkt mit der Anzahl"),
     transparenz_ein_werk=(False, P, "Leistungsübersicht, AVB separat"), transparenz_uebersicht=(True, P, None),
    )

WUP_SRC = dict(url="https://www.wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/haftpflicht/tierhalter_haftpflichtversicherung/3083_AVB_Pferdehalter-HV_privat.pdf",
               dokument="Württembergische AVB Pferdehalter-HV privat 2026 (Formular 3083, Stand 01.06.2026) und Produktseite", stand="2026-06", abgerufen="2026-12-25")
def wup():
    P = "Württ. AVB Pferdehalter-HV 2026"
    return basis(
     mietsach_immobilie=(True, P + " A1-6.3.1", "Räume, Stall- und Pferdeboxen, Koppelzäune"),
     mietsach_beweglich=(True, P + " A1-6.3.2/6.3.3", "Mietsachen; Pferdeanhänger bis 10.000 €"),
     fremdreiter=(True, P + " A1-6.12.2", "nicht gewerbsmäßige Überlassung"),
     reitbeteiligung=(True, P + " A1-6.12.1", "laut Produktseite ohne Mehrbeitrag"),
     schaeden_reiter=(True, "Produktseite", "Ansprüche des Reiters gegen den Halter"),
     hueter=(True, P + " A1-2.1", "nicht gewerbsmäßig"), fohlen=(True, P + " A1-6.10", "bis 36 Monate beitragsfrei"),
     deckschaden_ungewollt=(True, P + " A1-6.8", None), deckschaden_gewollt=(True, P + " A1-6.8", None), flurschaden=(True, P + " A1-6.13", None),
     turniere=(True, P + " A1-6.7.1", None), kutsche=(True, P + " A1-6.11", "Kutsch- und Planwagenfahrten"),
     forderungsausfall=(True, P + " A3", None), gefaelligkeit=(False, P, NG),
     deckungssumme=(50, "Produktseite", "wählbar 10, 20 oder 50 Mio. €"), mietsach_summe=(O, P, "Summe laut Versicherungsschein"),
     ausland=(999, P + " A1-6.5", "Europa unbegrenzt, weltweit 5 Jahre"),
     selbstbeteiligung=(0, P + " A1-5.4", "nur wenn vereinbart"),
     vorsatz_dritter=(False, P, NG), haftung_angehoerige=(False, P + " A1-7.4", "Angehörige im Haushalt ausgeschlossen"),
     gewerblich=(True, P + " A1-6.20", "bis 25.000 € Jahreseinnahmen"), krankheitsuebertragung=(True, P + " A1-7.11", "wenn weder Vorsatz noch grobe Fahrlässigkeit"),
     innovationsklausel=(True, P + " A1-6.22", "Update-Garantie"), besserstellung=(True, P + " A1-6.23–6.25", "Besserstellungs-, Markt- und Leistungsgarantie"),
     kuendigungsverzicht=(O, P + " C 2.2", "nicht gelesen"), vorsorge=(True, P + " A1-9", None), mehrere_pferde=(False, P, NG),
     transparenz_ein_werk=(False, P, "Gemeinsame Bestimmungen separat"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

TARIFE = [
 T(id="alte-leipziger-pferd-classic", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Pferdehalterhaftpflicht", tarif="classic", stufe="basis", quelle=ALP_SRC, k=alp(False)),
 T(id="alte-leipziger-pferd-comfort", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Pferdehalterhaftpflicht", tarif="comfort", stufe="premium", quelle=ALP_SRC, k=alp(True)),
 T(id="bayerische-pferd-komfort", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Tierhalterhaftpflicht Pferd", tarif="Komfort", stufe="komfort", quelle=BYP_SRC, k=byp(False)),
 T(id="bayerische-pferd-prestige", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Tierhalterhaftpflicht Pferd", tarif="Prestige", stufe="premium", quelle=BYP_SRC, k=byp(True)),
 T(id="uelzener-pferdehalter", gesellschaft="uelzener-allgemeine-versicherung", anbieter="Uelzener", produkt="Pferdehalter-Haftpflicht", tarif="Standard", stufe="komfort", quelle=UEP_SRC, k=uep()),
 T(id="wuerttembergische-pferdehalter", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Pferdehalter-Haftpflicht", tarif="AVB 2026", stufe="komfort", quelle=WUP_SRC, k=wup()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-pferdehalter.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "pferdehalter"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "pferdehalter", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-pferdehalter.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
