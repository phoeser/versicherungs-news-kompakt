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

ARAG_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-rs-arb.pdf",
                dokument="ARAG ARB 2026 (Stand 03.2026), § 26 Privat-, Berufs- und Verkehrs-Rechtsschutz Kompakt/Komfort/Premium + Tarifvergleich arag.de", stand="2026-03", abgerufen="2026-12-16")
def arag(st):
    a, k = st == "kompakt", st == "komfort"
    S = lambda x, y, z: x if a else (y if k else z)
    U = 999999999
    return {
     "arbeitsrecht": (True, "§ 2 b", None),
     "aufhebungsvertrag": (S(O, True, True), "§ 26", S("Tarifzuordnung offen", "bis 1.500 €?", "bis 5.000 €?")),
     "sozialrecht_widerspruch": (True, "§ 2 f", None),
     "steuerrecht_vorgericht": (True, "§ 2 e", None),
     "verwaltungsrecht": (True, "§ 2 g bb", "Tarifzuordnung nicht eindeutig?"),
     "vorsatz_straf": (True, "Sonderbedingung 1", "erweiterter Straf-Rechtsschutz bis 300.000 €?"),
     "opferschutz": (True, "§ 2 n", "?"),
     "familie_erbe": (True, "§ 2 k", S("erweiterte Beratung bis 250 €", "bis 500 €", "bis 1.000 €")),
     "internet": (False, None, "web@ktiv nur als Zusatzbaustein"),
     "urheberrecht": (True, "Urheberrecht im Internet", S("Beratung bis 250 €", "bis 500 €", "bis 1.000 €")),
     "mediation": (True, "§ 5 a", "bis 3.000 € je Mediation"),
     "weltweit": (True, "§ 26", "bis 12 Monate Auslandsaufenthalt"),
     "deckungssumme": (U, "§ 26", "Europa unbegrenzt"),
     "strafkaution": (S(300000, U, U), "§ 26", S(None, "Europa unbegrenzt, weltweit 500.000 €", "Europa unbegrenzt, weltweit 1 Mio. €")),
     "ausland_summe": (S(350000, U, U), "§ 26", None),
     "selbstbeteiligung": (0, "Tarifvergleich", "0, 150 oder 250 € wählbar"),
     "wartezeit": (3, "§ 4", "3 Monate für Arbeits- und Vertragsrecht?"),
     "baurisiko": (S(False, False, True), "§ 26 p", S(None, None, "Bauherren-Rechtsschutz bis 10.000 €")),
     "kapitalanlage": (True, "§ 26", S("risikoarme Anlagen unbegrenzt, Aktien nicht", "Aktien/Rentenwerte bis 10.000 €", "Aktien/Rentenwerte bis 20.000 €")),
     "vorvertraglich": (True, "§ 4 (6)", "Verzicht auf Einrede nach drei Jahren Vertragsdauer"),
     "kostenminderung": (O, None, "nicht gelesen"),
     "scheidung": (True, "§ 2 l; § 2 m", "Ehe- und Unterhalts-Rechtsschutz bis 30.000 €"),
     "telefonberatung": (True, "Sonderbedingung 10", "ARAG JuraTel"),
     "innovationsklausel": (True, "Klausel 8", "Leistungsupdate-Garantie"),
     "wartezeit_verzicht": (not (a or k), "§ 26 p (4) s", S(None, None, "Vorversicherungsgarantie")),
     "stichentscheid": (True, "§ 3a", None),
     "sb_rueckstufung": (True, "§ 5 (3) c", "keine SB, wenn mit Erstberatung erledigt"),
     "kuendigungsverzicht": (True, "§ 13", "Kündigung erst ab zwei Fällen in 12 Monaten"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk für alle Tarife"),
     "transparenz_uebersicht": (True, None, "Tarifvergleich auf arag.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

WU_SRC = dict(url="https://www.wuerttembergische.de/existenz/rechtsschutzversicherung/",
              dokument="Württembergische ARB Komfort 2025 (9701) und ARB Premium 2025 (9706), Stand 01.09.2025 + Tarifvergleich", stand="2025-09", abgerufen="2026-12-16")
def wur(p):
    L = lambda a, b: b if p else a
    return {
     "arbeitsrecht": (True, "2.2", None),
     "aufhebungsvertrag": (True, "2.2.4", "bis 1.000 €"),
     "sozialrecht_widerspruch": (p, L("2.6", "2.6.2"), L("erst ab Gericht", None)),
     "steuerrecht_vorgericht": (p, L("2.5", "2.5.2"), L("erst ab Gericht", None)),
     "verwaltungsrecht": (True, "2.7.2", L("erst ab Gericht", "inkl. Widerspruchsverfahren")),
     "vorsatz_straf": (False, "2.9.2", "erweiterter Straf-Rechtsschutz nur als Zusatzbaustein"),
     "opferschutz": (True, "2.12", None),
     "familie_erbe": (True, "2.11", L("bis 500 €", "bis 1.000 €")),
     "internet": (True, "2.1.2; 2.1.3", "Reputations-Rechtsschutz und Identitätsmissbrauch"),
     "urheberrecht": (p, "Tarifvergleich", L("nicht versichert", "Beratung bis 500 €")),
     "mediation": (True, "5.1.1", "bis 3.000 €"),
     "weltweit": (True, "Tarifvergleich", L("bis 2 Jahre Auslandsaufenthalt", "bis 5 Jahre Auslandsaufenthalt")),
     "deckungssumme": (L(5000000, 999999999), "Tarifvergleich", None),
     "strafkaution": (O, "5.3.5", "Höhe im Versicherungsschein"),
     "ausland_summe": (L(200000, 1000000), "Tarifvergleich", None),
     "selbstbeteiligung": (O, "5.4.5", "Höhe im Versicherungsschein"),
     "wartezeit": (3, "4.4.1", "Verkehr ohne Wartezeit"),
     "baurisiko": (False, "Tarifvergleich", "Bau-Rechtsschutz nur mit PremiumPlus"),
     "kapitalanlage": (False, "3.9", "ausgeschlossen außer Sparbuch, Bausparen, Lebensversicherung"),
     "vorvertraglich": (True, "4.5", "Fälle in der Laufzeit des Vorversicherers gedeckt" + L("", "; Besserstellungs-Garantie 5.6")),
     "kostenminderung": (O, None, "nicht gelesen"),
     "scheidung": (False, "3.10", "nur Beratung Familien- und Erbrecht"),
     "telefonberatung": (True, "2.14", None),
     "innovationsklausel": (True, "5.5", "Update-Garantie für 5 Jahre"),
     "wartezeit_verzicht": (True, "4.4.1", None),
     "stichentscheid": (True, "18", None),
     "sb_rueckstufung": (True, "5.4.5", L("keine SB bei Erstberatung und Mediation", "dazu Verzicht bis 150 € nach 3 schadenfreien Jahren")),
     "kuendigungsverzicht": (True, "13.2", "Kündigung erst ab zwei Fällen in einem Jahr"),
     "transparenz_ein_werk": (True, None, "eigenes vollständiges Bedingungswerk je Tarif"),
     "transparenz_uebersicht": (True, None, "Tarifvergleich auf wuerttembergische.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

TARIFE = [
 T(id="huk-rechtsschutz-basis", gesellschaft="huk-coburg-rechtsschutzversicherung", anbieter="HUK-COBURG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Grundschutz", stufe="komfort", quelle=HUK_SRC, k=huk(False)),
 T(id="huk-rechtsschutz-plus", gesellschaft="huk-coburg-rechtsschutzversicherung", anbieter="HUK-COBURG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="mit Rechtsschutz PLUS", stufe="premium", quelle=HUK_SRC, k=huk(True)),
 T(id="arag-rechtsschutz-kompakt", gesellschaft="arag-se", anbieter="ARAG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Kompakt", stufe="basis", quelle=ARAG_SRC, k=arag("kompakt")),
 T(id="arag-rechtsschutz-komfort", gesellschaft="arag-se", anbieter="ARAG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Komfort", stufe="komfort", quelle=ARAG_SRC, k=arag("komfort")),
 T(id="arag-rechtsschutz-premium", gesellschaft="arag-se", anbieter="ARAG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Premium", stufe="premium", quelle=ARAG_SRC, k=arag("premium")),
 T(id="wuerttembergische-rechtsschutz-komfort", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Rechtsschutzversicherung", tarif="Komfort", stufe="komfort", quelle=WU_SRC, k=wur(False)),
 T(id="wuerttembergische-rechtsschutz-premium", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Rechtsschutzversicherung", tarif="Premium", stufe="premium", quelle=WU_SRC, k=wur(True)),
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
