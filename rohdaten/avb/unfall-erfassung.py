# Erfassung der Unfall-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen, ("entfaellt", None, None) = entfällt.
# "?" am Ende von Fundstelle/Hinweis = Zweitprüfung offen. Erzeugt daten/avb/tarife-unfall.json.
# Alkohol: 9 = keine Promillegrenze (außer als Kfz-Führer). Beträge in €; nicht versichert = 0.
import json, sys, os
O = None
def T(**k): return k
NG = "im Bedingungswerk nicht geregelt"
EF = ("entfaellt", None, None)

HUK_SRC = dict(url="https://www.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_unfall_kinderunfall.pdf",
               dokument="Versicherungsbedingungen für die HUK-Unfallversicherung, AUB 2024 (HS41124, Stand 06.2026)", stand="2026-06", abgerufen="2026-12-16")
def huk(c):
    L = lambda a, b: b if c else a
    return {
     "zecken": (c, "A 2.4.2", L("nur Classic", "Borreliose, FSME u. a.")),
     "infektion_haut": (c, L("A 2.5.7", "A 2.4.3"), L("nur durch nicht geringfügige Verletzungen", "auch Wundinfektionen und Blutvergiftung")),
     "kraftanstrengung": (True, "A 2.2.1", "ohne Bandscheibe, Meniskus, Rotatorenmanschette"),
     "bandscheibe": (True, "A 2.5.5", "wenn der Unfall zu mehr als 50 % Ursache ist"),
     "herzinfarkt": (True, "A 2.3.8", "Unfallfolgen versichert, nicht die Erkrankung selbst"),
     "bewusstsein": (True, "A 2.3.8", "Schlaganfall, Herzinfarkt, Kreislaufstörungen, Zuckerschock, Medikamente, epileptische Anfälle"),
     "vergiftung": (c, L("A 2.5.8", "A 2.4.6; A 2.4.7"), L("nicht versichert", "Gase/Dämpfe und Einnahme fester oder flüssiger Stoffe")),
     "ertrinken": (True, "A 2.2.4; A 2.2.5", None),
     "psyche": (False, "A 2.5.9", "nur organisch bedingte Störungen" + L("", "; psychologische Soforthilfe bis 500 €")),
     "organe": (True, "A 3.2.2", "Niere, Milz in der Gliedertaxe; weitere Organe mit verbesserter Gliedertaxe (optional)"),
     "sofortleistung": (True, "A 3.4", "20 % der Summe, mind. 10.000 €, max. 20.000 €"),
     "luftsport": (True, "A 2.3.6", None),
     "kriegsausland": (True, "A 2.5.10 b", "21 Tage nach Kriegsbeginn"),
     "gliedertaxe_hand": (55, "A 3.2.2", "70 % mit verbesserter Gliedertaxe (optional)"),
     "gliedertaxe_auge": (50, "A 3.2.2", "60 % mit verbesserter Gliedertaxe (optional)"),
     "invaliditaet_eintritt": (21, "A 3.2.1 b", None),
     "invaliditaet_feststellung": (24, "A 3.2.1 b", "ärztliche Feststellung und Geltendmachung je 24 Monate"),
     "bergungskosten": (50000, "A 4.1.3", "Serviceleistungen insgesamt; 100.000 € mit Unfall PLUS"),
     "kosmetik": (L(0, 50000), "A 4.1.2", L("nicht versichert", "100.000 € mit Unfall PLUS")),
     "reha": (L(0, 2500), "A 4.2.2", L("nicht versichert", "Reha-Beihilfe; Kur-Beihilfe 1.000 €")),
     "mitwirkung": (50, "A 5 b", "unter 50 % keine Minderung"),
     "alkohol": (L(0, 9), L("A 2.5.1", "A 2.4.1"), L("nicht versichert", "ohne Grenze; Kfz-Führer 1,1 ‰, Radfahrer 1,6 ‰")),
     "innovationsklausel": (True, "A 4.2.9", None),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, None, NG),
     "kuendigungsverzicht": (False, "C 1.4", "beide Seiten können nach Leistung kündigen"),
     "vorsorge": (True, "A 4.2.1", "1 Jahr für Kinder, Ehe- und Lebenspartner"),
     "beitragsfreiheit_kinder": (c, "A 4.2.5", L("nur Classic", None)),
     "transparenz_ein_werk": (True, None, "Basis, Classic und Bausteine in einem Bedingungswerk"),
     "transparenz_uebersicht": (False, None, "keine Summentabelle"),
     "transparenz_verstaendlich": ("gut", None, "Frage-Antwort-Aufbau mit Beispielen"),
    }

VRK_SRC = dict(url="https://static.c.vrk.de/content/dam/vrk/pdfs/produkte/HSV41124_10-24.pdf",
               dokument="Versicherungsbedingungen für die Unfallversicherung, AUB 2024 (HSV4 11 24), Versicherer im Raum der Kirchen", stand="2024-10", abgerufen="2026-12-16")

TARIFE = [
 T(id="huk-unfall-basis", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Unfallversicherung", tarif="Basis", stufe="basis", quelle=HUK_SRC, k=huk(False)),
 T(id="huk-unfall-classic", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Unfallversicherung", tarif="Classic", stufe="komfort", quelle=HUK_SRC, k=huk(True)),
 T(id="vrk-unfall-basis", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Unfallversicherung", tarif="Basis", stufe="basis", quelle=VRK_SRC, k=huk(False), hinweis="Gleicher Bedingungsaufbau wie HUK-COBURG (AUB 2024)."),
 T(id="vrk-unfall-classic", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Unfallversicherung", tarif="Classic", stufe="komfort", quelle=VRK_SRC, k=huk(True), hinweis="Gleicher Bedingungsaufbau wie HUK-COBURG (AUB 2024)."),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-unfall.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "unfall"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "unfall", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-unfall.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
