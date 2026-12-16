# Erfassung der ambulanten Krankenzusatz-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Quote in %, Beträge in €, Wartezeit in Monaten.
# Erwachsenentarif ohne Zusatzbausteine.
# Erzeugt daten/avb/tarife-ambulant.json.
import json, sys, os
O = None
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    kat = json.load(open(os.path.join(root, "daten/avb/kriterien-ambulant.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

U = 999999999

UNI_SRC = dict(url="https://www.universa.de/site/assets/files/133630/bedingungen-private_zusatzversicherung-ambulant-uni_med_a.pdf",
               dokument="uniVersa Krankenversicherung a.G., Tarif uni-med|A KVB-066 (07.15) mit MB/KK 2009 und TB/KK (KVB-085 05.25)", stand="2025-05", abgerufen="2026-12-16")
def uni(st):
    P = "uni-med|A Ziff."
    i = ["Komfort", "Premium", "Exklusiv"].index(st)
    return basis(
     heilpraktiker=(True, P + " II.1.2", None),
     osteopathie=(True, P + " II.1.1.1", "mit Privatrezept und Qualitätsnachweis"),
     sehhilfen=(True, P + " II.3.2", None),
     lasik=(True, P + " II.4.2", "ab 3. Versicherungsjahr, einmal je Auge"),
     vorsorge=(True, P + " II.2.1 a", None),
     impfungen=(True, P + " II.2.1 b", "gemeinsamer Höchstbetrag mit Vorsorge"),
     hoergeraete=(False, None, NG),
     zuzahlungen=(False, None, NG),
     auslandsreise=(False, None, "keine eigene Reisekrankenversicherung"),
     heilpraktiker_betrag=([300, 600, 900][i], P + " II.1.2", "%s € in zwei Kalenderjahren" % ["600", "1.200", "1.800"][i]),
     heilpraktiker_quote=([50, 70, 90][i], P + " II.1.2", None),
     sehhilfe_betrag=([200, 250, 300][i], P + " II.3.2", "100 %"),
     lasik_betrag=([500, 1000, 1500][i], P + " II.4.2", "nach dem 4. Versicherungsjahr; vorher die Hälfte"),
     vorsorge_betrag=([62, 125, 187][i], P + " II.2.2", "%s € in zwei Jahren inkl. Impfungen" % ["125", "250", "375"][i]),
     wartezeit=(3, "TB/KK § 3 Abs. 2", "allgemeine Wartezeit, entfällt bei Unfall"),
     ohne_gkv_vorleistung=(True, P + " II.2.1", "Vorsorge nach GKV-Vorleistung, sonst keine Vorleistung nötig"),
     keine_sonderausschluesse=(False, P + " II.1.1.3", "Psychotherapie und zahlreiche Mittel ausgeschlossen"),
     kuendigungsverzicht=(True, "TB/KK § 14 Abs. 2.1", "frühestens zum Ende der Vertragsdauer?"),
     altersrueckstellungen=(True, "TB/KK § 8 Abs. 2", None),
     beitragsrueckerstattung=(True, "TB/KK § 4 Abs. 9", "erfolgsabhängig"),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK und TB/KK"), transparenz_uebersicht=(False, None, "keine Übersicht"))

WGV_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/krankenzusatz.pdf",
               dokument="WGV-Versicherung AG, Vertragsunterlagen Krankenzusatzversicherung 4000-4502.0626 (AVB/Kranken 2019), ambulante Tarifbeschreibung", stand="2026-06", abgerufen="2026-12-16")
def wgv():
    P = "Tarif ambulant Ziff."
    return basis(
     heilpraktiker=(True, P + " 2.4", "Heilpraktiker und Ärzte mit Zusatzbezeichnung"),
     osteopathie=(False, None, NG),
     sehhilfen=(True, P + " 2.3.1", None),
     lasik=(True, P + " 2.3.2", "einmalig nach 24 Monaten"),
     vorsorge=(True, P + " 2.5", None),
     impfungen=(True, P + " 2.5", "inkl. Malariaprophylaxe"),
     hoergeraete=(True, P + " 2.2", "90 %, max. 1.000 € je Jahr, nach GKV-Vorleistung"),
     zuzahlungen=(True, P + " 2.1", "100 % der Zuzahlungen nach § 61 SGB V"),
     auslandsreise=(False, "AVB 1.4", "nur Europa/Mittelmeer und Aufenthalte bis 2 Monate"),
     heilpraktiker_betrag=(1000, P + " 2.4", "je Versicherungsjahr"),
     heilpraktiker_quote=(90, P + " 2.4", "der Restkosten nach GKV"),
     sehhilfe_betrag=(400, P + " 2.3.1", "100 %"),
     lasik_betrag=(1500, P + " 2.3.2", "beide Augen"),
     vorsorge_betrag=(500, P + " 2.5", "gemeinsam mit Impfungen"),
     wartezeit=(3, "AVB 3.2", "Laser 24 Monate"),
     ohne_gkv_vorleistung=(False, P + " 2", "überwiegend nach GKV-Vorleistung"),
     keine_sonderausschluesse=(True, "AVB 5.1", "übliche Ausschlüsse"),
     kuendigungsverzicht=(True, "AVB 14.1", None),
     altersrueckstellungen=(False, "AVB 8.2.1", "Schadenversicherung"),
     beitragsrueckerstattung=(False, None, NG),
     online_einreichung=(False, P + " 3", "Originalrechnungen"),
     transparenz_ein_werk=(True, None, "Vertragsunterlagen in einem Heft"), transparenz_uebersicht=(False, None, "keine Übersicht"))


ARAG_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-kv-zusatz.pdf",
                dokument="ARAG Krankenversicherungs-AG, Bedingungsheft Kranken-Zusatzversicherung Unisex A842 04.2026, Tarif 483 (Ergänzungstarif für GKV-Versicherte, MB/KK 2009, TB/KK 2013)", stand="2026-04", abgerufen="2026-12-16")
def arag():
    P = "Tarif 483 Ziff."
    return basis(
     heilpraktiker=(True, P + " 3", "Heilpraktiker und Ärzte für Naturheilverfahren"),
     osteopathie=(False, None, NG),
     sehhilfen=(True, P + " 2", None),
     lasik=(True, P + " 2", "einmalig nach 36 Monaten"),
     vorsorge=(False, None, NG),
     impfungen=(False, None, NG),
     hoergeraete=(False, None, NG),
     zuzahlungen=(True, P + " 1", "100 % der GKV-Zuzahlungen"),
     auslandsreise=(True, P + " 5", "Reisen bis 56 Tage, Rücktransport"),
     heilpraktiker_betrag=(1250, P + " 3", "2.500 € Rechnungsbetrag in zwei Kalenderjahren"),
     heilpraktiker_quote=(90, P + " 3", None),
     sehhilfe_betrag=(330, P + " 2", "330 € je 36 Monate"),
     lasik_betrag=(1000, P + " 2", None),
     vorsorge_betrag=(0, None, "keine Vorsorgeleistung"),
     wartezeit=(3, "AVB § 3 Teil I", "allgemeine Wartezeit; entfällt bei Auslandsreisen und Unfall"),
     ohne_gkv_vorleistung=(False, P + " A Allgemeines", "GKV zuerst in Anspruch nehmen"),
     keine_sonderausschluesse=(True, "AVB § 5", "übliche Ausschlüsse"),
     kuendigungsverzicht=(False, "AVB § 13 Teil II", "Kündigung nach 24 Monaten möglich"),
     altersrueckstellungen=(True, "AVB § 8a", "kein Hinweis auf Schadenversicherung im Tarif?"),
     beitragsrueckerstattung=(True, P + " 6", "Pauschalerstattung 50 € bei Leistungsfreiheit"),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Sammelheft mit über 20 Tarifen"), transparenz_uebersicht=(False, None, "keine Übersicht"))


TARIFE = [
 T(id="universa-ambulant-uni-med-a-komfort", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-med|A", tarif="uni-med|A Komfort", stufe="basis", quelle=UNI_SRC, k=uni("Komfort")),
 T(id="universa-ambulant-uni-med-a-premium", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-med|A", tarif="uni-med|A Premium", stufe="komfort", quelle=UNI_SRC, k=uni("Premium")),
 T(id="universa-ambulant-uni-med-a-exklusiv", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-med|A", tarif="uni-med|A Exklusiv", stufe="premium", quelle=UNI_SRC, k=uni("Exklusiv")),
 T(id="wgv-ambulant", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Krankenzusatzversicherung", tarif="Ambulant", stufe="premium", quelle=WGV_SRC, k=wgv()),
 T(id="arag-ambulant-483", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Ergänzungstarif für GKV-Versicherte", tarif="Tarif 483", stufe="premium", quelle=ARAG_SRC, k=arag()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-ambulant.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "ambulant"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "ambulant", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-ambulant.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
