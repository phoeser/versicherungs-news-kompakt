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

HM_SRC = dict(url="https://futterhaus.de/assets/download/71/MS-201_1024_Leistungsu%CC%88bersicht_Hundehalter-Haftpflicht-4571.pdf",
              dokument="HanseMerkur Leistungsübersicht Hundehalter-Haftpflicht MS 201 10.24 (Komfort/Premium plus), Kundeninformation 09/2024", stand="2024-10", abgerufen="2026-12-16")
def hm(p):
    L = lambda a, b: b if p else a
    return {
     "mietsach_immobilie": (True, "Leistungsübersicht", None),
     "mietsach_beweglich": (True, "Leistungsübersicht", "Ferienunterkünfte; sonstige gemietete Sachen bis 30.000 €?"),
     "fremdhueter": (True, "Leistungsübersicht", "nicht gewerbliche Hüter, auch Ansprüche gegen den VN"),
     "welpen": (L(True, True), "Leistungsübersicht", L("6 Monate?", "12 Monate?")),
     "deckschaden_ungewollt": (True, "Leistungsübersicht", None),
     "deckschaden_gewollt": (True, "Leistungsübersicht", None),
     "flurschaden": (True, "Leistungsübersicht", None),
     "leinenzwang": (True, "Leistungsübersicht", "Führen ohne Leine/Maulkorb versichert"),
     "hundesport": (True, "Leistungsübersicht", None),
     "forderungsausfall": (True, "Leistungsübersicht", "ab 2.500 €"),
     "allmaehlichkeit": (O, None, "nicht angegeben"),
     "gefaelligkeit": (O, None, "nicht angegeben"),
     "tierarzt_fremd": (O, None, "nur eigener Hund bei unbekanntem Schädiger 2.500 €"),
     "deckungssumme": (L(15, 50), "Leistungsübersicht", "max. 15 Mio. € je Person; Spaltenzuordnung?"),
     "mietsach_summe": (L(1000000, 50000000), "Leistungsübersicht", "Spaltenzuordnung?"),
     "ausland": (L(12, 60), "Leistungsübersicht", "Europa unbegrenzt; Spaltenzuordnung?"),
     "selbstbeteiligung": (0, "Leistungsübersicht", "ohne SB oder 150 €"),
     "listenhunde": (O, None, "nicht angegeben"),
     "vorsatz_dritter": (O, None, "nicht angegeben"),
     "haftung_angehoerige": (O, None, "nicht angegeben"),
     "nutztier": (True, "Leistungsübersicht", "Therapie-, Assistenz-, Such-, Rettungshund privat"),
     "innovationsklausel": (True, "Leistungsübersicht", "Bedingungs-Update-Garantie"),
     "besserstellung": (True, "Leistungsübersicht", "GDV-Musterbedingungen"),
     "kuendigungsverzicht": (O, None, "nicht genannt"),
     "vorsorge": (True, "Leistungsübersicht", None),
     "mehrere_hunde": (True, "Leistungsübersicht", "5 % Nachlass"),
     "transparenz_ein_werk": (O, None, "AVB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht MS 201"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

VPV_SRC = dict(url="https://www.vpv.de/media/content/produkte/dokumente/recht-und-haftpflicht/tierhalterhaftpflicht/vpv-tierhalterhaftpflichtversicherung-bedingungen.pdf",
               dokument="VPV Tierhalterhaftpflicht Bedingungen 3.PES.0288 06.2026 (Kompakt/Exklusiv) + Produktseite vpv.de/tierhalterhaftpflicht", stand="2026-06", abgerufen="2026-12-16")
def vpvt(e):
    L = lambda a, b: b if e else a
    return {
     "mietsach_immobilie": (True, "A1-6.5", None),
     "mietsach_beweglich": (True, "A1-6.5", L("Inventar Ferienunterkünfte bis 15.000 €", "bis 30.000 €")),
     "fremdhueter": (True, "A1-2.1", "nicht gewerbsmäßiger Hüter; Schäden am Hüter nicht geregelt"),
     "welpen": (L(False, True), "A1-6.5", L("nur bis zur nächsten Hauptfälligkeit", "bis 12 Monate")),
     "deckschaden_ungewollt": (True, "A1-6.5.5", None),
     "deckschaden_gewollt": (True, "A1-6.5.5", None),
     "flurschaden": (O, None, "nicht ausdrücklich für Hunde"),
     "leinenzwang": (True, "A1-6.5.6", None),
     "hundesport": (True, "A1-6.5.4", None),
     "forderungsausfall": (True, "A3", L("Schäden bis 2.500 € ausgeschlossen", "ohne Mindestschaden")),
     "allmaehlichkeit": (O, None, "nicht erwähnt"),
     "gefaelligkeit": (O, None, "nicht erwähnt"),
     "tierarzt_fremd": (O, None, L("nicht geregelt", "nur eigener Hund bei Biss durch unbekannten Hund bis 3.000 €")),
     "deckungssumme": (L(O, 15), "Produktseite", L("nicht angegeben", "bis zu 15 Mio. €?")),
     "mietsach_summe": (U, "A1-6.5", "keine eigene Summe?"),
     "ausland": (L(36, 60), "A1", None),
     "selbstbeteiligung": (O, None, "nur wenn vereinbart, Höhe nicht angegeben"),
     "listenhunde": (O, None, "nicht erwähnt"),
     "vorsatz_dritter": (O, None, "nicht erwähnt"),
     "haftung_angehoerige": (False, "A1-7.3; 7.4", "Ansprüche Angehöriger ausgeschlossen"),
     "nutztier": (O, None, "nicht erwähnt"),
     "innovationsklausel": (L(False, True), "Ziff. 12", L("nur Exklusiv", None)),
     "besserstellung": (True, "Ziff. 11", "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse"),
     "kuendigungsverzicht": (False, "Ziff. 3.5", "Kündigung nach Versicherungsfall möglich"),
     "vorsorge": (True, "Ziff. 9", "neue Hunde nicht ausdrücklich?"),
     "mehrere_hunde": (O, None, "nicht geregelt"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk für Kompakt und Exklusiv"),
     "transparenz_uebersicht": (False, None, "keine Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

TARIFE = [
 T(id="alte-leipziger-tierhalter-classic", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Hundehalterhaftpflicht", tarif="classic", stufe="komfort", quelle=AL_SRC, k=al(False)),
 T(id="alte-leipziger-tierhalter-comfort", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Hundehalterhaftpflicht", tarif="comfort", stufe="premium", quelle=AL_SRC, k=al(True)),
 T(id="hansemerkur-tierhalter-komfort", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Hundehalter-Haftpflicht", tarif="Komfort", stufe="komfort", quelle=HM_SRC, k=hm(False)),
 T(id="hansemerkur-tierhalter-premium-plus", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Hundehalter-Haftpflicht", tarif="Premium plus", stufe="premium", quelle=HM_SRC, k=hm(True)),
 T(id="vpv-tierhalter-kompakt", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Tierhalterhaftpflicht (Hund)", tarif="Kompakt", stufe="basis", quelle=VPV_SRC, k=vpvt(False)),
 T(id="vpv-tierhalter-exklusiv", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Tierhalterhaftpflicht (Hund)", tarif="Exklusiv", stufe="premium", quelle=VPV_SRC, k=vpvt(True)),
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
