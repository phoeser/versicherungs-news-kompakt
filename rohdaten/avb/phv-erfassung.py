# Erfassung der Privathaftpflicht-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen (noch nicht belegt).
# "?" am Ende der Fundstelle = Zweitprüfung offen. Erzeugt daten/avb/tarife-phv.json.
import json, sys, os
O = None  # offen

def T(**k): return k

HUK_SRC = dict(url="https://www.huk.de/content/dam/hukde/dokumente/tarifrechner/HS/bedingungen_ph.pdf",
               dokument="Allgemeine Versicherungsbedingungen für die Privat-, Amts- und Vermögensschaden-Haftpflichtversicherung (PHV 2020)",
               stand="2020-09-01", abgerufen="2026-12-15")
huk_basis = {
 "deckungssumme": (10, "A 1.2 a", None),
 "forderungsausfall": (False, "A 1.6 (nur Classic)", "Im Tarif Basis nicht enthalten"),
 "forderungsausfall_mindestschaden": ("entfaellt", None, None),
 "forderungsausfall_vorsatz": (False, None, "entfällt ohne Forderungsausfall"),
 "mietsachen_beweglich": (False, "A 3.1.9", "nur Classic (A 1.6.2)"),
 "mietsachen_beweglich_summe": ("entfaellt", None, None),
 "mietsachen_immobilie": ("wohnraum", "A 1.5.21", "Inventar in Ferienunterkünften nur Classic"),
 "gefaelligkeit": (True, "A 1.5.28", None),
 "deliktunfaehige_kinder": (False, "A 1.6.3 (nur Classic)", None),
 "deliktunfaehige_erwachsene": (False, "A 1.6.4 (nur Classic)", None),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A 1.3.3", "Wartezeit/Auszeit bis 2 Jahre nach der Schule, FSJ und Au-pair bis 2 Jahre, längstens bis 30"),
 "schluessel_privat": (False, "A 1.1.3 b", None),
 "schluessel_beruflich": (False, "A 1.1.3 b", None),
 "schluessel_summe": ("entfaellt", None, None),
 "internet": (True, "A 1.5.27 e", "bis 100.000 € je Versicherungsfall"),
 "ehrenamt": (True, "A 1.5.6", "nicht bei hoheitlichen oder leitenden Ehrenämtern"),
 "fremde_hunde_pferde": (True, "A 1.5.9 b", None),
 "immobilie_selbstgenutzt": (True, "A 1.5.11", None),
 "vermietung": (False, "A 1.8.5 (nur Baustein PLUS)", None),
 "photovoltaik": (False, "A 1.8.2 (nur Baustein PLUS)", None),
 "vermoegensschaeden": (O, None, "Höchstbetrag für die Privathaftpflicht nicht gefunden"),
 "selbstbehalt": (0, "A 1.1.4", "250 € Selbstbeteiligung wählbar"),
 "allmaehlichkeit": (True, "A 1.5.1, A 1.5.10", None),
 "gewaesser": ("kleingebinde+tank", "A 1.5.8", "Kleingebinde bis 100 l, insgesamt 1.000 l; Öltank bis 10.000 l"),
 "kfz_klein": (True, "A 1.5.17, A 1.5.20", "z. B. Aufsitzrasenmäher bis 20 km/h, Pedelecs bis 25 km/h"),
 "fremde_kfz": (False, None, "keine Mallorca-Deckung"),
 "drohnen": (True, "A 1.5.19", "nur bis 250 g Startmasse"),
 "wassersport": (True, "A 1.5.26", None),
 "ausland": (5, "A 1.5.3", "EU, Schweiz, Norwegen, Island, Liechtenstein unbegrenzt"),
 "regress_angehoerige": (True, "A 3.1.5", "Regress aus gesetzlichem Forderungsübergang versichert"),
 "besserstellung_vorversicherer": (False, None, "nicht geregelt"),
 "innovationsklausel": (True, "A 1.5.29", None),
 "mindeststandard_garantie": (True, "A 1.5.30", "GDV-Musterbedingungen"),
 "vorsorge": (O, "A 1.7", "Höchstbetrag nicht gefunden"),
 "fortsetzung_tod": (O, None, None),
 "kuendigungsverzicht": (O, None, None),
 "transparenz_ein_werk": (True, None, "Basis, Classic und PLUS in einem Bedingungswerk"),
 "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
 "transparenz_verstaendlich": ("mittel", None, None),
}
huk_classic = dict(huk_basis)
huk_classic.update({
 "deckungssumme": (50, "A 1.2 a", "Personenschäden max. 15 Mio. € je Person"),
 "forderungsausfall": (True, "A 1.6.5", "bis 15 Mio. €, rechtskräftiger Titel vor deutschem Gericht nötig"),
 "forderungsausfall_mindestschaden": (0, "A 1.6.5", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (False, "A 1.6.5", "nicht ausdrücklich eingeschlossen"),
 "mietsachen_beweglich": (True, "A 1.6.2", "250 € Selbstbeteiligung, Wertsachen ausgeschlossen"),
 "mietsachen_beweglich_summe": (O, "A 1.6.2", "Höchstbetrag nicht gefunden"),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A 1.5.21, A 1.6.2", None),
 "deliktunfaehige_kinder": (True, "A 1.6.3", None),
 "deliktunfaehige_erwachsene": (True, "A 1.6.4", "Demenz, nicht in fremder Obhut"),
 "schluessel_privat": (True, "A 1.6.6", None),
 "schluessel_beruflich": (True, "A 1.6.6", "Einschränkungen z. B. Zustelldienst, Hausmeister"),
 "schluessel_summe": (O, "A 1.6.6", "Höchstbetrag nicht gefunden"),
 "internet": (True, "A 1.6.1", "bis 15 Mio. €"),
})
huk_plus = dict(huk_classic)
huk_plus.update({
 "vermietung": (True, "A 1.8.5–A 1.8.8", "Einliegerwohnung, Räume, Garagen, Ferienunterkünfte"),
 "photovoltaik": (True, "A 1.8.2", "bis 200 m²"),
 "drohnen": (True, "A 1.8.3", "bis 5 kg"),
 "fremde_kfz": (False, "A 1.8.4", "nur Falschbetankung bis 3.000 €"),
 "selbstbehalt": (0, "A 1.1.4", "PLUS ohne Selbstbeteiligung"),
})

ADAC_SRC = dict(url="https://www.adac.de/-/media/pdf/versicherungen/phv/adac_privathaftpflicht-versicherung-exklusiv_informationsblatt_und_versicherungsdokumente_08_26.pdf",
                dokument="ADAC Privathaftpflicht-Versicherung Exklusiv, Informationsblatt und Versicherungsdokumente", stand="2026-08-01", abgerufen="2026-12-15")
adac = {
 "deckungssumme": (50, "Ziff. 6.1", "Personenschäden max. 15 Mio. € je Person"),
 "forderungsausfall": (True, "F) 11", None),
 "forderungsausfall_mindestschaden": (0, "F) 11?", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (True, "Ziff. 11.1 (2)", None),
 "mietsachen_beweglich": (True, "F) 8, F) 9", "Mobiltelefone, Tablets, Kameras, Notebooks ausgeschlossen"),
 "mietsachen_beweglich_summe": (20000, "Ziff. 8.3, 9.3", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "F) 6.1, F) 7.1", None),
 "gefaelligkeit": (True, "F) 3", None),
 "deliktunfaehige_kinder": (True, "Ziff. 3.3.2.5", None),
 "deliktunfaehige_erwachsene": (False, None, "nicht geregelt"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "Ziff. 3.3.2.1 (3)", "Wartezeit/Arbeitslosigkeit bis 1 Jahr, FSJ/FÖJ"),
 "schluessel_privat": (True, "F) 10.1", None),
 "schluessel_beruflich": (True, "F) 10.2", None),
 "schluessel_summe": (O, "F) 10.3", "kein fester Höchstbetrag genannt"),
 "internet": (True, "Ziff. 3.2 A) 7", None),
 "ehrenamt": (True, "Ziff. 3.2 A) 6.1", "öffentliche Ehrenämter ausgeschlossen"),
 "fremde_hunde_pferde": (True, "Ziff. 3.2 C) 3", None),
 "immobilie_selbstgenutzt": (True, "B 1.1", None),
 "vermietung": (True, "B 2, B 1.1 (3)", None),
 "photovoltaik": (True, "B 1.2", "inklusive Einspeisung"),
 "vermoegensschaeden": (50000000, "Ziff. 16.1?", "im Rahmen der Deckungssumme"),
 "selbstbehalt": (0, None, "keine generelle Selbstbeteiligung; Be- und Entladeschäden 150 €"),
 "allmaehlichkeit": (True, "F) 5.1, F) 5.2", None),
 "gewaesser": ("kleingebinde", "Ziff. 15.1", "Heizöltanks ausgeschlossen"),
 "kfz_klein": (True, "D 2.1", None),
 "fremde_kfz": (True, "F) 1 b", "Pkw, Krafträder, Wohnmobile bis 4 t in Europa"),
 "drohnen": (True, "D 2.3", "privat, bis 5 kg, bis 10 Mio. €"),
 "wassersport": (True, "D 2.4", "Segelboote ausgeschlossen"),
 "ausland": (5, "F) 1 a", "Europa unbegrenzt"),
 "regress_angehoerige": (True, "Ziff. 3.3.1.2", "für Personenschäden"),
 "besserstellung_vorversicherer": (True, "Ziff. 33?", "Besitzstandsgarantie laut Inhaltsverzeichnis"),
 "innovationsklausel": (True, "Ziff. 36?", "Innovationsgarantie laut Inhaltsverzeichnis"),
 "mindeststandard_garantie": (O, None, None),
 "vorsorge": ("bis-deckungssumme", "Ziff. 4.3", None),
 "fortsetzung_tod": (False, "Ziff. 3.3.2.2", "nur bis zur nächsten Hauptfälligkeit"),
 "kuendigungsverzicht": (False, "Ziff. 19", "Kündigung nach Versicherungsfall möglich"),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, None),
 "transparenz_verstaendlich": ("mittel", None, None),
}

ALLIANZ_SRC = dict(url="https://goa-cdeportale.allianz.de/PHA/--2/PHA--2602Z0.pdf.download.pdf",
                   dokument="Versicherungsbedingungen für Ihre Privat-Haftpflichtversicherung Komfort (PHA--2602Z0)", stand="2019-10", abgerufen="2026-12-15")
allianz = {
 "deckungssumme": (O, "Ziff. 4.2", "steht im Versicherungsschein"),
 "forderungsausfall": (True, "Ziff. 2.2.16", None),
 "forderungsausfall_mindestschaden": (O, None, None),
 "forderungsausfall_vorsatz": (True, "Ziff. 2.2.16", "Gewaltopferschutz bei Personenschäden"),
 "mietsachen_beweglich": (True, "Ziff. 2.2.2", None),
 "mietsachen_beweglich_summe": (75000, "Ziff. 2.2.2", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "Ziff. 2.2.2", None),
 "gefaelligkeit": (True, "Ziff. 2.2.14", None),
 "deliktunfaehige_kinder": (True, "Ziff. 2.2.15", "subsidiär"),
 "deliktunfaehige_erwachsene": (O, "Ziff. 2.2.15?", None),
 "kinder_ausbildung": ("erstausbildung", "Ziff. 1.2", "Wartezeit und FSJ nicht geregelt"),
 "schluessel_privat": (True, "Ziff. 2.2.17", None),
 "schluessel_beruflich": (True, "Ziff. 2.2.17", "Autoschlüssel ausgenommen"),
 "schluessel_summe": (O, None, None),
 "internet": (True, "Ziff. 2.2.10", None),
 "ehrenamt": (True, "Ziff. 2.2.7", "subsidiär, keine öffentlichen oder verantwortlichen Ämter"),
 "fremde_hunde_pferde": (True, "Ziff. 2.2.4", None),
 "immobilie_selbstgenutzt": (True, "Ziff. 2.2.1", None),
 "vermietung": (True, "Ziff. 2.2.1", None),
 "photovoltaik": (True, "Ziff. 2.2.1", "auch Geothermie und Wallbox"),
 "vermoegensschaeden": (O, "Ziff. 2.2.11", "Höchstbetrag nicht gefunden"),
 "selbstbehalt": (0, "Ziff. 4.2", "nur wenn vereinbart"),
 "allmaehlichkeit": (False, None, "nicht geregelt?"),
 "gewaesser": ("kleingebinde", "Ziff. 2.2.12", "Öltank nur über Zusatzbaustein"),
 "kfz_klein": (True, "Ziff. 2.2.3", None),
 "fremde_kfz": (True, "Ziff. 2.2.3", "gemietete Pkw, Krafträder, Wohnmobile bis 4 t, subsidiär"),
 "drohnen": (True, "Ziff. 2.2.3", "bis 5 kg, bis 7,5 Mio. €"),
 "wassersport": (True, "Ziff. 2.2.3", "Segelboote bis 5 m bzw. 30 m² Segelfläche"),
 "ausland": (99, "Ziff. 3", "weltweit ohne Höchstdauer, solange Wohnsitz in Deutschland"),
 "regress_angehoerige": (True, "Ziff. 1.4", "nicht bei Familienangehörigen im selben Haushalt"),
 "besserstellung_vorversicherer": (False, None, "nicht geregelt"),
 "innovationsklausel": (False, "Ziff. 8.4", "nur Umstellung auf neue Bedingungen"),
 "mindeststandard_garantie": (False, None, "nicht geregelt"),
 "vorsorge": (O, "Ziff. 6.1", "Höhe nicht genannt"),
 "fortsetzung_tod": (False, "Ziff. 6.2", "bis zur nächsten Beitragsfälligkeit"),
 "kuendigungsverzicht": (False, "Ziff. 8.5", None),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, None),
 "transparenz_verstaendlich": ("mittel", None, None),
}

VPV_SRC = dict(url="https://www.vpv.de/media/content/produkte/dokumente/recht-und-haftpflicht/privathaftpflicht/vpv-privathaftpflichtversicherung-bedingungen.pdf",
               dokument="Bedingungen und Verbraucherinformationen für die Privathaftpflichtversicherung (AHB Privathaftpflicht 2024), 3.PES.0287", stand="2026-06", abgerufen="2026-12-15")
vpv_k = {
 "deckungssumme": (O, "A1 Ziff. 5.1", "steht im Versicherungsschein"),
 "forderungsausfall": (O, "A3", "ob im Kompakt-Tarif enthalten, nicht eindeutig"),
 "forderungsausfall_mindestschaden": (2500, "A3", None),
 "forderungsausfall_vorsatz": (False, "A3", None),
 "mietsachen_beweglich": (True, "A1 Ziff. 6.8", None),
 "mietsachen_beweglich_summe": (1500, "A1 Ziff. 6.8", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1 Ziff. 6.7.1", "Inventar Ferienunterkunft bis 15.000 €"),
 "gefaelligkeit": (True, "A1 Ziff. 6.10", "bis 15.000 €"),
 "deliktunfaehige_kinder": (True, "A1 Ziff. 6.11", "bis 20.000 €"),
 "deliktunfaehige_erwachsene": (O, "A1 Ziff. 6.11?", None),
 "kinder_ausbildung": ("erstausbildung", "A1 Ziff. 2.1.2", "FSJ/BFD unterbrechen nicht, Wartezeit nicht geregelt"),
 "schluessel_privat": (True, "A1 Ziff. 6.9", None),
 "schluessel_beruflich": (True, "A1 Ziff. 6.9", None),
 "schluessel_summe": (20000, "A1 Ziff. 6.9", None),
 "internet": (True, "A1 Ziff. 6.23", None),
 "ehrenamt": (True, "A1 Ziff. 6.2", None),
 "fremde_hunde_pferde": (True, "A1 Ziff. 6.16.2", None),
 "immobilie_selbstgenutzt": (True, "A1 Ziff. 6.3", None),
 "vermietung": (True, "A1 Ziff. 6.3", "bis 2 Wohnungen, 3 Garagen, 3 Räume"),
 "photovoltaik": (True, "A1 Ziff. 6.3.2 (6) b", "bis 150 m² bzw. 20 kWp"),
 "vermoegensschaeden": (O, "A1 Ziff. 6.22", "Höchstbetrag nicht gefunden"),
 "selbstbehalt": (0, "A1 Ziff. 5.4", "nur wenn vereinbart"),
 "allmaehlichkeit": (True, "A1 Ziff. 6.6", None),
 "gewaesser": ("kleingebinde", "A2 Ziff. 1.1", "bis 50 l je Behälter, 500 l gesamt"),
 "kfz_klein": (True, "A1 Ziff. 6.17", None),
 "fremde_kfz": (False, "A1 Ziff. 6.26 (nur Exklusiv)", None),
 "drohnen": (False, "A1 Ziff. 6.18.1", "nur Flugmodelle ohne Motor"),
 "wassersport": (True, "A1 Ziff. 6.19.1", None),
 "ausland": (3, "A1 Ziff. 6.21 (3)", None),
 "regress_angehoerige": (True, "A1 Ziff. 2.2", None),
 "besserstellung_vorversicherer": (O, None, None),
 "innovationsklausel": (False, "A1 Ziff. 12 (nur Exklusiv)", None),
 "mindeststandard_garantie": (True, "A1 Ziff. 11", "GDV-Musterbedingungen und Arbeitskreis-Empfehlungen"),
 "vorsorge": ("bis-deckungssumme", "A1 Ziff. 9", None),
 "fortsetzung_tod": (False, "A1 Ziff. 10", "bis zum nächsten Beitragsfälligkeitstermin"),
 "kuendigungsverzicht": (False, None, "Kündigungsrecht nach Versicherungsfall"),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, None),
 "transparenz_verstaendlich": ("mittel", None, None),
}
vpv_e = dict(vpv_k)
vpv_e.update({
 "forderungsausfall": (True, "A3", None),
 "forderungsausfall_mindestschaden": (0, "A3", "Mindestgrenze entfällt im Exklusiv-Tarif"),
 "forderungsausfall_vorsatz": (True, "A3", None),
 "mietsachen_beweglich_summe": (25000, "A1 Ziff. 6.8", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1 Ziff. 6.7.1", "Inventar Ferienunterkunft bis 30.000 €, Einbauküchen"),
 "gefaelligkeit": (True, "A1 Ziff. 6.10", "bis 30.000 €"),
 "deliktunfaehige_kinder": (True, "A1 Ziff. 6.11", "bis 30.000 €"),
 "schluessel_summe": (50000, "A1 Ziff. 6.9", None),
 "gewaesser": ("kleingebinde+tank", "A2 Ziff. 1.1, 2", "Öltank bis 10.000 l"),
 "fremde_kfz": (True, "A1 Ziff. 6.26", "im europäischen Ausland"),
 "drohnen": (True, "A1 Ziff. 6.18.1 (4)", "mit Motor bis 4 kg"),
 "ausland": (5, "A1 Ziff. 6.21 (3)", None),
 "innovationsklausel": (True, "A1 Ziff. 12", None),
})

TARIFE = [
 T(id="huk-coburg-phv-basis", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Privat-Haftpflicht", tarif="Basis", stufe="basis", quelle=HUK_SRC, k=huk_basis),
 T(id="huk-coburg-phv-classic", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Privat-Haftpflicht", tarif="Classic", stufe="komfort", quelle=HUK_SRC, k=huk_classic),
 T(id="huk-coburg-phv-classic-plus", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Privat-Haftpflicht", tarif="Classic mit PLUS", stufe="premium", quelle=HUK_SRC, k=huk_plus),
 T(id="adac-phv-exklusiv", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Privathaftpflicht-Versicherung", tarif="Exklusiv", stufe="premium", quelle=ADAC_SRC, k=adac),
 T(id="allianz-phv-komfort", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Privat-Haftpflichtversicherung", tarif="Komfort", stufe="komfort", quelle=ALLIANZ_SRC, k=allianz, hinweis="Bedingungsfassung 10/2019; aktuelle Tarife Smart/Premium noch nicht erfasst."),
 T(id="vpv-phv-kompakt", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Privathaftpflichtversicherung", tarif="Kompakt", stufe="basis", quelle=VPV_SRC, k=vpv_k),
 T(id="vpv-phv-exklusiv", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Privathaftpflichtversicherung", tarif="Exklusiv", stufe="premium", quelle=VPV_SRC, k=vpv_e),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-phv.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "phv"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "phv", "stand": "2026-12-15", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-phv.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
