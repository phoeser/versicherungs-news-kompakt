# Erfassung der Tierhalter-Haftpflicht-Tarife (Hundehalter) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen, ("entfaellt", None, None) = entfällt.
# "?" am Ende von Fundstelle/Hinweis = Zweitprüfung offen. Erzeugt daten/avb/tarife-tierhalter.json.
# Ein Hund, privat. Deckungssumme in Mio. €; sonstige Beträge in €; bis Deckungssumme = 999999999; Ausland in Monaten (999 = unbegrenzt).
import json, sys, os
O = None
def T(**k): return k
NG = "im Bedingungswerk nicht geregelt"
EF = ("entfaellt", None, None)
U = 999999999

AL_SRC = dict(url="https://www.alte-leipziger.de/deklarationsvergleich-hundehalterhaftpflicht-pp702.pdf",
              dokument="Alte Leipziger Deklarationsvergleich Hundehalterhaftpflicht pp 702 (09.2026), Tarife classic/comfort", stand="2026-09", abgerufen="2026-12-16")
def al(c):
    L = lambda a, b: b if c else a
    return {
     "mietsach_immobilie": (True, "Deklarationsvergleich", "inkl. Hotel/Ferienwohnung"),
     "mietsach_beweglich": (True, "Deklarationsvergleich", L("bis 5.000 €", "bis 10.000 €")),
     "fremdhueter": (True, "Deklarationsvergleich", "nicht gewerbsmäßige Hüter; Schäden am Hüter nicht angegeben"),
     "welpen": (True, "Deklarationsvergleich", "12 Monate"),
     "deckschaden_ungewollt": (True, "Deklarationsvergleich", None),
     "deckschaden_gewollt": (True, "Deklarationsvergleich", "nur gemeinsam mit ungewolltem genannt?"),
     "flurschaden": (True, "Deklarationsvergleich", None),
     "leinenzwang": (True, "Deklarationsvergleich", "ohne Leinen- und Maulkorbzwang?"),
     "hundesport": (True, "Deklarationsvergleich", None),
     "forderungsausfall": (True, "Deklarationsvergleich", None),
     "allmaehlichkeit": (True, "Deklarationsvergleich", None),
     "gefaelligkeit": (O, None, "nicht angegeben"),
     "tierarzt_fremd": (O, None, "nicht angegeben"),
     "deckungssumme": (L(10, 20), "Deklarationsvergleich", L(None, "max. 15 Mio. € je Person")),
     "mietsach_summe": (U, "Deklarationsvergleich", "keine eigene Summe genannt?"),
     "ausland": (L(36, 60), "Deklarationsvergleich", "Europa unbegrenzt, außerhalb Europas 3 bzw. 5 Jahre?"),
     "selbstbeteiligung": (O, None, "nicht angegeben"),
     "listenhunde": (O, None, "nicht angegeben"),
     "vorsatz_dritter": (O, None, "nicht angegeben"),
     "haftung_angehoerige": (O, None, "nicht angegeben"),
     "nutztier": (True, "Deklarationsvergleich", "Assistenz-, Schul- und Blindenführhunde"),
     "innovationsklausel": (True, "Deklarationsvergleich", None),
     "besserstellung": (True, "Deklarationsvergleich", L("GDV-Musterbedingungen", "plus Best-Leistungs-Garantie")),
     "kuendigungsverzicht": (O, None, "nicht angegeben"),
     "vorsorge": (True, "Deklarationsvergleich", "bis zur Versicherungssumme"),
     "mehrere_hunde": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AVB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Deklarationsvergleich classic/comfort"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

TARIFE = [
 T(id="alte-leipziger-tierhalter-classic", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Hundehalterhaftpflicht", tarif="classic", stufe="komfort", quelle=AL_SRC, k=al(False)),
 T(id="alte-leipziger-tierhalter-comfort", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Hundehalterhaftpflicht", tarif="comfort", stufe="premium", quelle=AL_SRC, k=al(True)),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-tierhalter.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "tierhalter"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "tierhalter", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-tierhalter.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
