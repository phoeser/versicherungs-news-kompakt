# Erfassung der Hausrat-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen, ("entfaellt", None, None) = entfällt.
# "?" am Ende von Fundstelle/Hinweis = Zweitprüfung offen. Erzeugt daten/avb/tarife-hausrat.json.
# Euro-Grenzen in %-Kriterien: Referenz-Versicherungssumme 65.000 € (100 m² × 650 €).
import json, sys, os
O = None
REF_VS = 65000
def T(**k): return k
def pz(euro): return round(euro / REF_VS * 100, 1)  # Euro-Grenze in % der Referenz-VS
NG = "im Bedingungswerk nicht geregelt"

HUK_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_hausratversicherung.pdf",
               dokument="Versicherungsbedingungen für die HUK-Hausratversicherung, VHB 2024 (HS11124)", stand="2026-06", abgerufen="2026-12-16")
def huk(st):
    classic = st in ("classic", "plus"); plus = st == "plus"
    k = {
     "ueberspannung": (True, "A 2.2.2", None),
     "fahrrad": (False, None, "Fahrraddiebstahl außerhalb der Wohnung nur über den separaten Fahrrad-Schutz"),
     "diebstahl_kfz": (classic, "A 3.3.1" if classic else "A 3.3.1 (nur Classic)", "nur aufgebrochenes Kfz, EU/EWR/Schweiz; ohne Wertsachen und Elektronik" if classic else None),
     "einfacher_diebstahl": (True, "A 3.2.1–3.2.3", "Gartenmöbel und Wäsche auf dem Grundstück, Kinderwagen/Rollstühle bis 5.000 €"),
     "trickdiebstahl": (plus, "A 3.4.1 f" + ("" if plus else " (nur HR PLUS)"), None),
     "phishing": (True, "A 3.2.22", "bis 1.000 € (mit Online-Schutz 5.000 €)"),
     "kartenmissbrauch": (True, "A 3.2.21", None),
     "sengschaeden": (True, "A 2.2.8", None),
     "rauch_russ": (True, "A 2.2.9", None),
     "anprall": (True, "A 2.2.7", "Straßen- und Wasserfahrzeuge auf dem Grundstück"),
     "aquarium_wasserbett": (True, "A 2.4.1 e", None),
     "gefriergut": (True, "A 3.2.11", "nach Stromausfall oder technischem Defekt"),
     "rueckreise": (True, "A 3.2.14", "voraussichtlicher Schaden über 5.000 €"),
     "elementar": (False, "A 2.6", "nur gegen Zusatzbeitrag, 500 € Selbstbeteiligung"),
     "wertsachen": (50 if classic else 20, "A 1.1.1 b, B 1.2", "Bargeld, Urkunden, Schmuck mit eigenen Grenzen"),
     "bargeld": (3000 if classic else 1000, "B 1.2", None),
     "fahrrad_summe": ("entfaellt", None, None),
     "ueberspannung_summe": (100, "A 2.2.2", "keine eigene Grenze, bis zur Versicherungssumme"),
     "aussenversicherung": (100 if classic else 20, "A 1.2.2 c", "bis zur Versicherungssumme" if classic else None),
     "aussen_dauer": (12 if classic else 6, "A 1.2.2", None),
     "hotelkosten": (365, "A 3.1.8", "bis 1 Jahr, 3 ‰ der Versicherungssumme je Tag"),
     "diebstahl_kfz_summe": (REF_VS if classic else "entfaellt", "A 3.3.1" if classic else None, ("keine eigene Grenze, Außenversicherung bis zur Versicherungssumme" + ("; HR PLUS erweitert weltweit und auf Elektronik bis 2.500 €?" if plus else "")) if classic else None),
     "grobe_fahrlaessigkeit": (100, "A 1.3.3", "voller Verzicht auf Kürzung"),
     "unterversicherungsverzicht": (True, "B 1.1.4", "wenn vereinbart (Wohnflächenpauschale)"),
     "fahrrad_nachtzeit": ("entfaellt", None, None),
     "selbstbehalt": (0, "B 1.1.3 d", "Selbstbeteiligung wählbar"),
     "innovationsklausel": (True, "A 3.2.24", "ohne Elementar, HR PLUS und Online-Schutz"),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, None, NG),
     "umzug": (3, "B 4.1.2", "alte Wohnung bis 3 Monate nach Umzugsbeginn"),
     "kuendigungsverzicht": (False, "C 1.5", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Basis, Classic und Bausteine in einem Bedingungswerk"),
     "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
     "transparenz_verstaendlich": ("gut", None, "Frage-Antwort-Aufbau in Sie-Form"),
    }
    return k

TARIFE = [
 T(id="huk-hausrat-basis", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Hausratversicherung", tarif="Basis", stufe="basis", quelle=HUK_SRC, k=huk("basis")),
 T(id="huk-hausrat-classic", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Hausratversicherung", tarif="Classic", stufe="komfort", quelle=HUK_SRC, k=huk("classic")),
 T(id="huk-hausrat-classic-plus", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Hausratversicherung", tarif="Classic mit HR PLUS", stufe="premium", quelle=HUK_SRC, k=huk("plus"), hinweis="Classic mit Zusatzbaustein Hausrat PLUS."),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-hausrat.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "hausrat"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "hausrat", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-hausrat.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
