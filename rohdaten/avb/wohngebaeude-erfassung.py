# Erfassung der Wohngebäude-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen, ("entfaellt", None, None) = entfällt.
# "?" am Ende von Fundstelle/Hinweis = Zweitprüfung offen. Erzeugt daten/avb/tarife-wohngebaeude.json.
# Euro-Grenzen in %-Kriterien: Referenz-Neubauwert 400.000 € (Einfamilienhaus).
import json, sys, os
O = None
REF_WERT = 400000
def T(**k): return k
def pz(euro): return round(euro / REF_WERT * 100, 2)  # Euro-Grenze in % des Referenzwerts
NG = "im Bedingungswerk nicht geregelt"
EF = ("entfaellt", None, None)

MVG_SRC = dict(url="https://www.mecklenburgische.de/pdfs/produkte/vertragsinformationen/wohngebaeudeversicherung_vertragsinformationen.pdf",
               dokument="Mecklenburgische Wohngebäudeversicherung, Vertragsinformationen 84-VG1-0725 (VGB 2023, Leistungsübersicht S. 10–11)", stand="2025-07", abgerufen="2026-12-16")
def mvg(k):
    E = lambda a, b: a if k else b
    return {
     "ueberspannung": (True, "Nr. 8; A 3.3", E(None, "bis 5.000 €")),
     "ableitungsrohre": (k, E("Nr. 50; PK 7262", "Nr. 50"), E("bis 5.000 €", "nur Komfortdeckung")),
     "rohre_ausserhalb": (k, E("Nr. 52; PK 7623", "Nr. 52"), E("bis 5.000 €", "nur Komfortdeckung")),
     "photovoltaik": (False, "Nr. 47; A 7.6.1.3", "nur wenn beantragt; Baustein Photovoltaikanlagen plus"),
     "waermepumpe": (k, "Nr. 2" + E("; PK 7267", ""), E("Wärmepumpe bis 25.000 €, Wallbox in Sammelposition 50.000 €", "Wärmepumpe nicht versichert, Wallbox in Sammelposition 10.000 €")),
     "nebengebaeude": (False, "Nr. 45–46; A 7.6.1", "Garagen, Carports und Nebengebäude über 20 m² nur wenn beantragt; kleine Nebengebäude in Sammelposition " + E("50.000 €", "10.000 €")),
     "verstopfung": (k, E("Nr. 51; PK 7167", "Nr. 37; A 12.6"), E("Ableitungsrohre auf dem Grundstück bis 500 €", "nur bei ersatzpflichtigem Leitungswasserschaden")),
     "regenfallrohre": (True, "Nr. 12; A 4.2", "innenliegende Regenrohre"),
     "tierbiss": (k, E("Nr. 34; PK 7768", "Nr. 34"), E("Marder und Waschbären bis 5.000 €", "nur Komfortdeckung")),
     "graffiti": (k, E("Nr. 32; PK 7366", "Nr. 32"), E("bis 2.500 €", "nur Komfortdeckung")),
     "sengschaeden": (True, "Nr. 10; A 3.10.2", E("bis 2.500 €", "bis 250 €")),
     "rauch_russ": (True, "Nr. 7; A 3.11", None),
     "anprall": (True, "Nr. 7; A 3.7", "nicht durch Fahrzeuge des Versicherungsnehmers oder Bewohners"),
     "baeume": (k, E("Nr. 39; PK 7363", "Nr. 39"), E("bis 5.000 €, Wiederbepflanzung bis 5.000 €", "nur Komfortdeckung")),
     "elementar": (False, "Nr. 44; A 5.4", "nur wenn beantragt"),
     "mietausfall": (E(24, 12), "Nr. 43; A 13.1", None),
     "aufraeumkosten": (E(100, 10), "Nr. 22; A 12.1", None),
     "mehrkosten_behoerde": (100, "Nr. 5; A 14.1.1.2", "ohne Betragsgrenze"),
     "ableitungsrohre_summe": (E(5000, "entfaellt"), E("Nr. 50; PK 7262", None), None),
     "ueberspannung_summe": (E(100, pz(5000)), "Nr. 8; A 3.3", E("keine eigene Grenze", "5.000 €")),
     "hotelkosten": (E(200, 100), "Nr. 24; A 12.3", E("200 € je Tag", "100 € je Tag")),
     "grobe_fahrlaessigkeit": (E(100, 0), E("Nr. 41; PK 7850", "Nr. 41"), E("Obliegenheitsverletzungen nur bis 2.500 € Schaden (PK 7851)", "kein Verzicht")),
     "unterversicherungsverzicht": (True, "A 15.2.1", "bei Wert 1914 bzw. Gleitendem Neuwert Plus"),
     "selbstbehalt": (O, "A 19.10", "Höhe laut Antrag/Versicherungsschein"),
     "innovationsklausel": (False, None, NG + " (nur Mehrkosten durch Technologiefortschritt, A 14.1.1.1)"),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, "A 19.12", "nur Regelung bei unklarer Zuständigkeit"),
     "vorsorge": (True, "Nr. 6; A 14.1.1.4", None),
     "kuendigungsverzicht": (False, "B 2.2", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "Leistungen teils in Klauseln (PK)"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht Grund-/Komfortdeckung"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

IL_SRC = dict(url="https://www.interlloyd.de/medien/pdf/service/leistungsvergleiche/interlloyd_wohngebäude_leistungsübersicht_konzeptvergleich_02.2025.pdf",
              dokument="Interlloyd Wohngebäude Leistungsübersicht Konzeptvergleich 02.2025 (Bedingungen IL118 01.2025)", stand="2025-02", abgerufen="2026-12-16")
def il(st):
    i = ["classic", "protect", "eurosecure", "infinitus"].index(st)
    V = lambda *w: w[i]
    up = i >= 1; wf = i >= 2
    return {
     "ueberspannung": (True, "Konzeptvergleich", None),
     "ableitungsrohre": (up, "Konzeptvergleich", V(None, "nach Dichtheitsprüfung", "Gebäude bis 30 Jahre oder nach Dichtheitsprüfung", "Gebäude bis 30 Jahre oder nach Dichtheitsprüfung")),
     "rohre_ausserhalb": (up, "Konzeptvergleich", None if up else "nicht versichert"),
     "photovoltaik": (wf, "Konzeptvergleich", V("nur soweit beantragt und in der Versicherungssumme enthalten", "nur soweit beantragt und in der Versicherungssumme enthalten", "bis 50.000 €", None)),
     "waermepumpe": (True, "Konzeptvergleich", "Wärmepumpen, Wallboxen, Balkonkraftwerke"),
     "nebengebaeude": (wf, "Konzeptvergleich", "bis 25.000 €" if wf else "nur soweit beantragt"),
     "verstopfung": (up, "Konzeptvergleich", V(None, "bis 1.000 €", None, None)),
     "regenfallrohre": (up, "Konzeptvergleich", None),
     "tierbiss": (up, "Konzeptvergleich", V(None, "Marderbiss", "Marderbiss, Wildsäuger bis 5.000 €", "Marderbiss, Wildsäuger bis 10.000 €")),
     "graffiti": (up, "Konzeptvergleich", V(None, "Selbstbehalt 250 €", None, None)),
     "sengschaeden": (True, "Konzeptvergleich", None),
     "rauch_russ": (True, "Konzeptvergleich", None),
     "anprall": (True, "Konzeptvergleich", None),
     "baeume": (up, "Konzeptvergleich", V(None, "nur nach Blitz und Sturm, bis 5.000 €", None, None)),
     "elementar": (False, "Konzeptvergleich", "nur als Baustein" + V("", "", "", "; unbenannte Gefahren mitversichert")),
     "mietausfall": (V(12, 24, 36, 36), "Konzeptvergleich", None),
     "aufraeumkosten": (O, "Konzeptvergleich", "versichert, Grenze in der Übersicht nicht genannt"),
     "mehrkosten_behoerde": (O, "Konzeptvergleich", "versichert, Grenze in der Übersicht nicht genannt"),
     "ableitungsrohre_summe": (REF_WERT if up else "entfaellt", "Konzeptvergleich" if up else None, "keine Grenze in der Übersicht genannt?" if up else None),
     "ueberspannung_summe": (100, "Konzeptvergleich", "keine eigene Grenze genannt"),
     "hotelkosten": (V(200, 200, 200, 365), "Konzeptvergleich", V("100 € je Tag", "100 € je Tag", None, "mit Verpflegung 20 € je Tag und Person")),
     "grobe_fahrlaessigkeit": (100, "Konzeptvergleich", "keine Kürzung bei Herbeiführung" + V("", "", "; Obliegenheiten bis 10.000 €", "; Obliegenheiten bis 50.000 €")),
     "unterversicherungsverzicht": (True, "Konzeptvergleich", "Summenmodell" if i < 2 else "Wohnflächenmodell"),
     "selbstbehalt": (0, "Konzeptvergleich", "ohne Selbstbehalt wählbar, sonst 500/1.000 € oder flexibel"),
     "innovationsklausel": (True, "Konzeptvergleich", None),
     "mindeststandard_garantie": (True, "Konzeptvergleich", "GDV-Musterbedingungen 05/2022, Arbeitskreis 10/2022"),
     "besserstellung_vorversicherer": (i == 3, "Konzeptvergleich", "Besitzstands- und Best-Leistungs-Garantie" if i == 3 else None),
     "vorsorge": (True, "Konzeptvergleich", V("bis 3 % Wert 1914", "bis 3 % Wert 1914", "bis 100.000 €", "bis 150.000 €")),
     "kuendigungsverzicht": (False, "IL118 A2-2", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Bedingungswerk IL118 für alle Konzepte"),
     "transparenz_uebersicht": (True, None, "Konzeptvergleich mit allen Konzepten"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

AL_SRC = dict(url="https://www.hallesche.de/deklarationsvergleich-wohngebaeude-pp142.pdf",
              dokument="Alte Leipziger Kurzübersicht/Deklarationsvergleich Wohngebäude pp142 (07.2025)", stand="2025-07", abgerufen="2026-12-16")
def al(st):
    i = ["compact", "classic", "comfort"].index(st)
    V = lambda *w: w[i]
    up = i >= 1
    return {
     "ueberspannung": (True, "pp142", None),
     "ableitungsrohre": (up, "pp142", V(None, "bis 5.000 €", "bis 20.000 € (Einfamilienhaus)")),
     "rohre_ausserhalb": (False, "pp142", "in der Übersicht nicht gesondert ausgewiesen?"),
     "photovoltaik": (True, "pp142", None),
     "waermepumpe": (True, "pp142", "Wärmepumpe außerhalb des Gebäudes und Wallbox"),
     "nebengebaeude": (False, "pp142", "in der Übersicht nicht ausgewiesen?"),
     "verstopfung": (up, "pp142", None),
     "regenfallrohre": (True, "pp142", None),
     "tierbiss": (i == 2, "pp142", "Wildtiere an Elektrik und Dämmung bis 10.000 €" if i == 2 else None),
     "graffiti": (up, "pp142", None),
     "sengschaeden": (True, "pp142", "bis 500 €" if i == 0 else None),
     "rauch_russ": (True, "pp142", "bis 500 €" if i == 0 else None),
     "anprall": (True, "pp142", None),
     "baeume": (up, "pp142", V(None, "bis 10.000 €", "bis 30.000 €")),
     "elementar": (False, "pp142", "nur als Paket"),
     "mietausfall": (V(6, 24, 36), "pp142", None),
     "aufraeumkosten": (V(pz(100000), 100, 100), "pp142", V("bis 100.000 €", "bis zur Versicherungssumme", "bis zur Versicherungssumme")),
     "mehrkosten_behoerde": (100, "pp142", "keine Grenze genannt"),
     "ableitungsrohre_summe": (V("entfaellt", 5000, 20000), None if i == 0 else "pp142", None),
     "ueberspannung_summe": (100, "pp142", "bis zur Versicherungssumme"),
     "hotelkosten": (V(120, 365, 365), "pp142", None),
     "grobe_fahrlaessigkeit": (100, "pp142", "keine Kürzung bei Herbeiführung" + ("; Obliegenheiten bis 5.000 €" if i == 2 else "")),
     "unterversicherungsverzicht": (False, "pp142", V("nur bei Schäden bis 1.000 €", "nur bei Schäden bis 3.000 €", "nur bei Schäden bis 5.000 €") + "?"),
     "selbstbehalt": (O, None, "in der Übersicht nicht genannt"),
     "innovationsklausel": (True, "pp142", None),
     "mindeststandard_garantie": (True, "pp142", "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse"),
     "besserstellung_vorversicherer": (i == 2, "pp142", "Vorversicherungsgarantie" if i == 2 else None),
     "vorsorge": (True, "pp142", None),
     "kuendigungsverzicht": (O, None, "in der Übersicht nicht genannt"),
     "transparenz_ein_werk": (False, None, "Klauseln je Tarif in eigenen Werken (pp750/pp751)"),
     "transparenz_uebersicht": (True, None, "Deklarationsvergleich aller Tarife"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

TARIFE = [
 T(id="mecklenburgische-wohngebaeude-grunddeckung", gesellschaft="mecklenburgische-versicherung", anbieter="Mecklenburgische", produkt="Wohngebäudeversicherung", tarif="Grunddeckung", stufe="basis", quelle=MVG_SRC, k=mvg(False)),
 T(id="mecklenburgische-wohngebaeude-komfortdeckung", gesellschaft="mecklenburgische-versicherung", anbieter="Mecklenburgische", produkt="Wohngebäudeversicherung", tarif="Komfortdeckung", stufe="komfort", quelle=MVG_SRC, k=mvg(True)),
 T(id="interlloyd-wohngebaeude-classic", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Wohngebäudeversicherung", tarif="Classic", stufe="basis", quelle=IL_SRC, k=il("classic")),
 T(id="interlloyd-wohngebaeude-protect", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Wohngebäudeversicherung", tarif="Protect Plus", stufe="komfort", quelle=IL_SRC, k=il("protect")),
 T(id="interlloyd-wohngebaeude-eurosecure", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Wohngebäudeversicherung", tarif="Eurosecure Plus", stufe="premium", quelle=IL_SRC, k=il("eurosecure")),
 T(id="interlloyd-wohngebaeude-infinitus", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Wohngebäudeversicherung", tarif="Infinitus", stufe="premium", quelle=IL_SRC, k=il("infinitus")),
 T(id="alte-leipziger-wohngebaeude-compact", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Wohngebäudeversicherung", tarif="compact", stufe="basis", quelle=AL_SRC, k=al("compact")),
 T(id="alte-leipziger-wohngebaeude-classic", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Wohngebäudeversicherung", tarif="classic", stufe="komfort", quelle=AL_SRC, k=al("classic")),
 T(id="alte-leipziger-wohngebaeude-comfort", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Wohngebäudeversicherung", tarif="comfort", stufe="premium", quelle=AL_SRC, k=al("comfort")),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-wohngebaeude.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "wohngebaeude"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "wohngebaeude", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-wohngebaeude.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
