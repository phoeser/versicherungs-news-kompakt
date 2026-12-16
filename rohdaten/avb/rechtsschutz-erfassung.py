# Erfassung der Rechtsschutz-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen, ("entfaellt", None, None) = entfällt.
# "?" am Ende von Fundstelle/Hinweis = Zweitprüfung offen. Erzeugt daten/avb/tarife-rechtsschutz.json.
# Paket Privat + Beruf + Verkehr. Beträge in €; unbegrenzt = 999999999; nicht versichert = 0.
import json, sys, os
O = None
def T(**k): return k
NG = "im Bedingungswerk nicht geregelt"
EF = ("entfaellt", None, None)

HUK_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_rechtsschutz.pdf",
               dokument="HUK-COBURG Rechtsschutz ARB 2026 (RARB26PBV, Stand 01.10.2026), Privat-, Berufs- und Verkehrs-Rechtsschutz, optional Rechtsschutz PLUS", stand="2026-10", abgerufen="2026-12-16")
def huk(p):
    L = lambda a, b: b if p else a
    return {
     "arbeitsrecht": (True, "B.3.9", None),
     "aufhebungsvertrag": (True, "B.5.1.7", "Angebot eines Aufhebungsvertrags löst den Rechtsschutzfall aus"),
     "sozialrecht_widerspruch": (True, "B.3.10", None),
     "steuerrecht_vorgericht": (True, "B.3.3", None),
     "verwaltungsrecht": (True, "B.3.4.2", "erweiterter Verwaltungs-Rechtsschutz"),
     "vorsatz_straf": (p, L("B.3.5", "B.3.18.6"), L("nur Fahrlässigkeit", "auch nur vorsätzlich begehbare Vergehen")),
     "opferschutz": (True, "B.3.7", "Nebenklage bei Gewaltstraftaten"),
     "familie_erbe": (True, L("B.3.12", "B.3.12; B.3.18.4"), L("nur Beratung", "Beratung plus Vertretung bis 1.500 €")),
     "internet": (True, "B.3.1a; B.3.8.6", L(None, "plus Strafanzeigen bis 1.000 €/Jahr")),
     "urheberrecht": (True, "B.3.16", "Internet-Urheberrecht bis 5.000 €/Jahr außergerichtlich"),
     "mediation": (True, "B.4.1.2", None),
     "weltweit": (True, "D.1; D.2", "außerhalb Europas bis 1 Mio. €"),
     "deckungssumme": (L(5000000, 999999999), "B.4", L(None, "unbegrenzt mit PLUS")),
     "strafkaution": (2000000, "B.4.3.6", "zinsloses Darlehen"),
     "ausland_summe": (1000000, "D.2", None),
     "selbstbeteiligung": (150, "G.6.1", "Einstieg 150 € oder 300 €, sinkt bei Schadenfreiheit bis 0 €"),
     "wartezeit": (3, "C.1.1.1", "keine Wartezeit für Verkehr, Straf, Schadenersatz, Steuer"),
     "baurisiko": (False, "C.2.2.4", L(None, "PLUS nur Mediation in Bausachen")),
     "kapitalanlage": (p, L("C.2.2.9", "B.3.18.1"), L("ausgeschlossen", "bis 20.000 € je Fall")),
     "vorvertraglich": (True, "B.5.4; C.1.2", "frühere Verstöße über 1 Jahr vor Beginn bleiben unberücksichtigt?"),
     "kostenminderung": (O, None, "nicht gelesen"),
     "scheidung": (p, L("C.2.2.10", "B.3.18.5"), L("ausgeschlossen, nur Beratung", "eine Mediation je Fall")),
     "telefonberatung": (True, "B.4.1.1", "ohne Selbstbeteiligung"),
     "innovationsklausel": (False, None, NG + "?"),
     "wartezeit_verzicht": (True, "C.1.1.1", "Anrechnung bei unmittelbarer Vorversicherung"),
     "stichentscheid": (True, "C.4", None),
     "sb_rueckstufung": (True, "G.3; G.6", "Schadenfreiheitssystem bis 0 €"),
     "kuendigungsverzicht": (True, "F.3.2", "Versicherer kündigt erst ab drei Fällen in 12 Monaten"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk inkl. PLUS"),
     "transparenz_uebersicht": (False, None, "keine Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

TARIFE = [
 T(id="huk-rechtsschutz-basis", gesellschaft="huk-coburg-rechtsschutzversicherung", anbieter="HUK-COBURG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Grundschutz", stufe="komfort", quelle=HUK_SRC, k=huk(False)),
 T(id="huk-rechtsschutz-plus", gesellschaft="huk-coburg-rechtsschutzversicherung", anbieter="HUK-COBURG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="mit Rechtsschutz PLUS", stufe="premium", quelle=HUK_SRC, k=huk(True)),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-rechtsschutz.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "rechtsschutz"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "rechtsschutz", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-rechtsschutz.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
