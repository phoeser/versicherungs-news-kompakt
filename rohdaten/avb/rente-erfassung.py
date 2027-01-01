# Erfassung der privaten Rentenversicherungen (Schicht 3) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Beitragsgarantie in %, Beitragspause in Monaten, Fondswechsel je Jahr.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-rente.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-rente.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----
BYR_SRC = dict(url="https://www.diebayerische.de/dam/jcr:35a382fe-12fd-4e9e-a5a1-8be43a474700/B%20191041%20AVB%20Hallo%20Zukunft%2004_26.pdf",
               dokument="die Bayerische Hallo Zukunft, fondsgebundene Rentenversicherung, AVB B 191041 (Stand 08/2026)", stand="2026-08", abgerufen="2026-12-25")
def byr():
    P = "Bayerische AVB Hallo Zukunft B 191041"
    return basis(
     rentenfaktor_garantiert=(True, P + " § 2 Abs. 3a", "Untergrenze 85 % bzw. 75 % eines Faktors auf DAV 2004 R, 1,0 %"),
     guenstigerpruefung=(True, P + " § 2 Abs. 2b", None),
     kapitalwahlrecht=(True, P + " § 2 Abs. 5, § 32", "ganz oder teilweise"),
     teilentnahmen=(True, P + " § 18", "Restguthaben mind. 1.500 €"),
     zuzahlungen=(True, P + " § 17", "ab 250 €, bis 500.000 €"),
     flexibler_rentenbeginn=(True, P + " § 24", "Verschiebung möglich"),
     pflegeoption=(False, P, "nicht im gelesenen Teil?"),
     todesfall_guthaben=(True, P + " § 2 Abs. 8", "Vertragswert, mind. eingezahlte Beiträge"),
     ablaufmanagement=(True, P + " § 31", None), dynamik=(True, P + " § 14", None),
     beitragsgarantie=(100, P + " § 2 Abs. 8", "nur im Todesfall; zum Rentenbeginn nicht genannt?"),
     beitragspause_monate=NA, fondswechsel_frei=(12, P + " § 19 Abs. 3", None),
     kein_stornoabzug=NA, keine_entnahmegebuehr=(False, P + " § 18", "Gebühr fällt an"),
     stundung=NA, elternzeit=NA, wertmitteilung=(True, P + " § 3 Abs. 11", None),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

UVR_SRC = dict(url="https://universa.de/site/assets/files/111321/lvb-004_01_2025.pdf",
               dokument="uniVersa topinvest RENTEgarant, fondsgebundene Rentenversicherung mit Garantie, LVB-004 (01.25)", stand="2025-01", abgerufen="2026-12-25")
def uvr():
    P = "uniVersa LVB-004"
    return basis(
     rentenfaktor_garantiert=(True, P + " § 1 Abs. 9", "für die ganze Laufzeit, keine Herabsetzungsklausel"),
     guenstigerpruefung=(True, P + " § 1 Abs. 9", None),
     kapitalwahlrecht=(True, P + " § 1 Abs. 11–12", "ab 6. Jahr, auch Teilkapital"),
     teilentnahmen=(True, P + " § 3 Abs. 1", "Rest mind. 5.000 €"),
     zuzahlungen=(True, P + " § 12", "500 € bis 50.000 € je Jahr"),
     flexibler_rentenbeginn=(True, P + " § 3 Abs. 6–7", "vorziehen; Zuwachsphase bis 85"),
     pflegeoption=(True, P + " § 3 Abs. 11", "doppelte Rente im Pflegefall"),
     todesfall_guthaben=(True, P + " § 1 Abs. 15", "Deckungskapital"),
     ablaufmanagement=(True, P + " § 1 Abs. 17", "5 Jahre vor Rentenbeginn"), dynamik=(O, P, "in Besonderen Bedingungen"),
     beitragsgarantie=(80, P + " § 2 Abs. 2", "wählbar 50 bis 80 %"),
     beitragspause_monate=(0, P + " § 7 Abs. 6", "keine Pause, nur Stundung bis 24 Monate gegen Zins"),
     fondswechsel_frei=(999, P + " § 6 Abs. 5", "jederzeit kostenlos"),
     kein_stornoabzug=(False, P + " § 9 Abs. 4", "50 € plus 0,3 % der ausstehenden Beiträge"),
     keine_entnahmegebuehr=(False, P + " § 3 Abs. 3", "Gebühr"),
     stundung=(True, P + " § 7 Abs. 6", "bis 24 Monate"), elternzeit=(False, P, NG), wertmitteilung=(True, P + " § 16 Abs. 6", None),
     transparenz_ein_werk=(False, P, "Besondere Bedingungen separat"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

SLR_SRC = dict(url="https://www.swisslife.de/content/dam/de/documents/b0/22449.pdf",
               dokument="Swiss Life Investo, fondsgebundene Rentenversicherung, AVB_FF_REN_2026_04 (Stand 04.2026)", stand="2026-04", abgerufen="2026-12-25")
def slr():
    P = "Swiss Life AVB_FF_REN_2026_04"
    return basis(
     rentenfaktor_garantiert=(True, P + " § 12.1", "garantiert, DAV 2004 R, 1,0 %"),
     guenstigerpruefung=(True, P + " § 12.1", None),
     kapitalwahlrecht=(True, P + " § 12.2", "ab 62 Jahren, auch teilweise"),
     teilentnahmen=(True, P + " § 12.3", "ab Flexibilitätsphase, mind. 500 €"),
     zuzahlungen=(True, P + " § 9", "ab 200 €, bis 1 Mio. €"),
     flexibler_rentenbeginn=(True, P + " § 12.1", "Verrentung zwischen 50 und 88 Jahren"),
     pflegeoption=(False, P, "nicht erkennbar"),
     todesfall_guthaben=(True, P + " § 13.1", "Vertragsguthaben"),
     ablaufmanagement=(False, P, "nur Einstiegsmanagement"), dynamik=(True, P + " § 8", "optional"),
     beitragsgarantie=(0, P, "keine Beitragsgarantie, Rente garantiert"),
     beitragspause_monate=(18, P + " § 11.3", "bei Elternzeit bis 36 Monate"),
     fondswechsel_frei=(12, P + " § 28", "ab dem 13. Wechsel 25 €"),
     kein_stornoabzug=(False, P + " § 10.4–10.5", "80 € Bearbeitungsgebühr bei Kündigung bis 62"),
     keine_entnahmegebuehr=(False, P + " § 10.4", "ab 2. Entnahme je Jahr 40 €"),
     stundung=NA, elternzeit=(True, P + " § 11.3", "bis 36 Monate"), wertmitteilung=(True, P + " § 32.2", None),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "keine Leistungstabelle"),
    )

TARIFE = [
 T(id="bayerische-hallo-zukunft", gesellschaft="die-bayerische-lebensversicherung-ag", anbieter="die Bayerische", produkt="Hallo Zukunft (fondsgebundene Rente)", tarif="B 191041", stufe="komfort", quelle=BYR_SRC, k=byr()),
 T(id="universa-topinvest-rentegarant", gesellschaft="universa-leben", anbieter="uniVersa", produkt="topinvest RENTEgarant", tarif="LVB-004", stufe="komfort", quelle=UVR_SRC, k=uvr()),
 T(id="swiss-life-investo", gesellschaft="swiss-life-se", anbieter="Swiss Life", produkt="Investo (fondsgebundene Rente)", tarif="2026/04", stufe="komfort", quelle=SLR_SRC, k=slr()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-rente.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "rente"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "rente", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-rente.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
