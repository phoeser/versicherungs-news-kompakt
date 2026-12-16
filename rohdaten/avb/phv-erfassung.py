# Erfassung der Privathaftpflicht-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen (noch nicht belegt).
# "?" am Ende der Fundstelle = Zweitprüfung offen. Erzeugt daten/avb/tarife-phv.json.
import json, sys, os
O = None  # offen

def T(**k): return k

HUK_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_privathaftpflicht.pdf",
               dokument="Allgemeine Versicherungsbedingungen für die Privat-, Amts- und Vermögensschaden-Haftpflichtversicherung (HS21325)",
               stand="2026-06", abgerufen="2026-12-16")
huk_basis = {
 "deckungssumme": (10, "A 1.2 a", None),
 "forderungsausfall": (True, "A 1.5.31", "jetzt auch im Tarif Basis; rechtskräftiger Titel nötig, Schadenort EU/EWR/Schweiz"),
 "forderungsausfall_mindestschaden": (0, "A 1.5.31", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (True, "A 1.5.31 b", "vorsätzlich herbeigeführte Schäden versichert"),
 "mietsachen_beweglich": (False, "A 1.6.2 (nur Classic)", None),
 "mietsachen_beweglich_summe": ("entfaellt", None, None),
 "mietsachen_immobilie": ("wohnraum", "A 1.5.23", "Inventar in Ferienunterkünften nur Classic (A 1.6.2)"),
 "gefaelligkeit": (True, "A 1.5.30", None),
 "deliktunfaehige_kinder": (False, "A 1.6.3 (nur Classic)", None),
 "deliktunfaehige_erwachsene": (False, "A 1.6.4 (nur Classic)", None),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A 1.3.3", "Wartezeit/Auszeit bis 2 Jahre nach der Schule, längstens bis 30"),
 "schluessel_privat": (False, "A 1.6.5 (nur Classic)", None),
 "schluessel_beruflich": (False, "A 1.6.5 (nur Classic)", None),
 "schluessel_summe": ("entfaellt", None, None),
 "internet": (True, "A 1.5.29", None),
 "ehrenamt": (True, "A 1.5.6", None),
 "fremde_hunde_pferde": (True, "A 1.5.9", None),
 "immobilie_selbstgenutzt": (True, "A 1.5.11", None),
 "vermietung": (False, "A 1.8.2 (nur Baustein PLUS)", None),
 "photovoltaik": (True, "A 1.5.13", "Anlagen zur Energieerzeugung auf versichertem Grundstück"),
 "vermoegensschaeden": (10000000, "A 1.1.3 a, A 1.2 a", "kein Sublimit, bis zur Deckungssumme; Ausschlüsse A 3.2.8"),
 "selbstbehalt": (0, "A 1.1.4", "Selbstbeteiligung wählbar"),
 "allmaehlichkeit": (True, "A 1.5.1", None),
 "gewaesser": ("kleingebinde+tank", "A 1.5.8", "Kleingebinde bis 100 l, insgesamt 1.000 l; Öltank versichert"),
 "kfz_klein": (True, "A 1.5.18, A 1.5.22", "z. B. Pedelecs bis 25 km/h"),
 "fremde_kfz": (False, "A 1.8.8 (nur Baustein PLUS)", "keine Mallorca-Deckung"),
 "drohnen": (True, "A 1.5.21", "rein elektrisch bis 250 g, ohne Motor bis 5 kg"),
 "wassersport": (True, "A 1.5.28", None),
 "ausland": (99, "A 1.5.3 a", "weltweit ohne Höchstdauer, solange Hauptwohnsitz in Deutschland"),
 "regress_angehoerige": (True, "A 3.1.5?", "Regress aus gesetzlichem Forderungsübergang versichert"),
 "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt"),
 "innovationsklausel": (True, "A 1.5.32", None),
 "mindeststandard_garantie": (True, "A 1.5.33", "GDV-Musterbedingungen"),
 "vorsorge": ("bis-deckungssumme", "A 1.7.2", "kein Sublimit, bis zur Deckungssumme"),
 "fortsetzung_tod": (False, "C 1.3 c", "Mitversicherte nur bis Ende des Versicherungsjahres, dann Übernahme gegen Beitrag"),
 "kuendigungsverzicht": (False, "C 1.5", "beide Seiten können nach Versicherungsfall kündigen"),
 "transparenz_ein_werk": (True, None, "Basis, Classic und PLUS in einem Bedingungswerk"),
 "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
 "transparenz_verstaendlich": ("mittel", None, None),
}
huk_classic = dict(huk_basis)
huk_classic.update({
 "deckungssumme": (100, "A 1.2 a", "Personenschäden max. 15 Mio. € je Person"),
 "mietsachen_beweglich": (True, "A 1.6.2", "250 € Selbstbeteiligung, Wertsachen ausgeschlossen"),
 "mietsachen_beweglich_summe": (100000000, "A 1.6.2", "kein Sublimit, bis zur Deckungssumme"),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A 1.5.23, A 1.6.2 b", None),
 "deliktunfaehige_kinder": (True, "A 1.6.3", None),
 "deliktunfaehige_erwachsene": (True, "A 1.6.4", "aus sonstigen Gründen bis 50.000 €"),
 "schluessel_privat": (True, "A 1.6.5", None),
 "schluessel_beruflich": (True, "A 1.6.5", "auch ehrenamtlich; keine Fahrzeugschlüssel"),
 "schluessel_summe": (100000000, "A 1.6.5", "kein Sublimit, bis zur Deckungssumme"),
 "internet": (True, "A 1.6.1", "bis 50 Mio. €"),
 "vermoegensschaeden": (100000000, "A 1.1.3 a, A 1.2 a", "kein Sublimit, bis zur Deckungssumme; Ausschlüsse A 3.2.8"),
})
huk_plus = dict(huk_classic)
huk_plus.update({
 "vermietung": (True, "A 1.8.2", "Vermietung von Immobilien"),
 "drohnen": (True, "A 1.8.4", "rein elektrisch bis 5 kg"),
 "fremde_kfz": (True, "A 1.8.8", "Mallorca-Police: gemietete Kfz im europäischen Ausland, subsidiär"),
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

ALLIANZ_SMART_SRC = dict(url="https://goa-cdeportale.allianz.de/PHA/--2/PHA--2601Z0.pdf.download.pdf",
                   dokument="Versicherungsbedingungen für Ihre Privat-Haftpflichtversicherung Smart (PHA--2601Z0)", stand="2019-10", abgerufen="2026-12-16")
allianz_smart = dict(allianz)
allianz_smart.update({
 "forderungsausfall_vorsatz": (True, "Ziff. 2.2.16", "nur bei Gewalttaten"),
 "mietsachen_beweglich_summe": (50000, "Ziff. 2.2.2", None),
 "deliktunfaehige_kinder": (True, "Ziff. 2.2.15", "bis 50.000 €"),
 "deliktunfaehige_erwachsene": (False, "Ziff. 2.2.15", "nur Kinder genannt"),
 "schluessel_summe": (50000, "Ziff. 2.2.17", "privat und beruflich"),
 "vermoegensschaeden": (O, "Ziff. 2.2.11", "subsidiär, Höchstbetrag nicht genannt"),
 "fremde_kfz": (True, "Ziff. 2.2.3", "Mietwagen im Ausland, subsidiär"),
 "drohnen": (True, "Ziff. 2.2.3?", "Modellflugzeuge, Gewichtsgrenze nicht genannt"),
 "wassersport": (True, "Ziff. 2.2.3", "Segelboote bis 30 m² Segelfläche"),
 "kuendigungsverzicht": (False, "Ziff. 8.5.1", "Kündigung nach Schaden für beide Seiten"),
})

VPV_SRC = dict(url="https://www.vpv.de/media/content/produkte/dokumente/recht-und-haftpflicht/privathaftpflicht/vpv-privathaftpflichtversicherung-bedingungen.pdf",
               dokument="Bedingungen und Verbraucherinformationen für die Privathaftpflichtversicherung (AHB Privathaftpflicht 2024), 3.PES.0287", stand="2026-06", abgerufen="2026-12-15")
vpv_k = {
 "deckungssumme": (10, "Produktprospekt 6606 (10.2024)?", "laut Prospekt; Bedingungen verweisen auf den Versicherungsschein"),
 "forderungsausfall": (True, "A3?", "Prospekt nennt 2.500 € Mindestschaden für Kompakt"),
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
 "deckungssumme": (50, "Produktprospekt 6606 (10.2024)?", "laut Prospekt; Bedingungen verweisen auf den Versicherungsschein"),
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

WUE_SRC = dict(url="https://www.wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/haftpflicht/privat_haftpflichtversicherung/3048_AVB_PHV_Premium.pdf",
               dokument="Allgemeine Bedingungen Privat-Haftpflichtversicherung PremiumSchutz (AVB PHV Premium 2026), Formular 3048", stand="2026-06-01", abgerufen="2026-12-15")
wue = {
 "deckungssumme": (50, "A1-5.1, BB PHV", "Personenschäden max. 15 Mio. € je Person; mit PremiumPlus 100 Mio. €"),
 "forderungsausfall": (True, "A3", None),
 "forderungsausfall_mindestschaden": (0, "A3-3", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (False, "A3-1.2", "nur Gewaltopfer bis 1 Mio. € (A3-1.3)"),
 "mietsachen_beweglich": (True, "A1-6.6.3", None),
 "mietsachen_beweglich_summe": (50000000, "A1-6.6.3", "kein Sublimit, bis zur Deckungssumme; Wertsachen/Schmuck bis 10.000 €"),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1, A1-6.6.2", None),
 "gefaelligkeit": (True, "A1-6.22", None),
 "deliktunfaehige_kinder": (True, "A1-2.1.11", None),
 "deliktunfaehige_erwachsene": (True, "A1-2.1.11?", "Kinder und Erwachsene, Demenz nicht ausdrücklich genannt"),
 "kinder_ausbildung": ("erstausbildung", "A1-2.1.2", "Wehrdienst, BFD, FSJ unschädlich; Wartezeit nicht geregelt"),
 "schluessel_privat": (True, "A1-6.21.1", None),
 "schluessel_beruflich": (True, "A1-6.21.1", None),
 "schluessel_summe": (10000, "A1-6.21.3", None),
 "internet": (True, "A1-6.17", None),
 "ehrenamt": (True, "A1-6.2", "Vorstands- und öffentliche Ehrenämter ausgeschlossen"),
 "fremde_hunde_pferde": (True, "A1-6.9.1.2", None),
 "immobilie_selbstgenutzt": (True, "A1-6.3.1", "bis sechs Wohneinheiten"),
 "vermietung": (True, "A1-6.3.1 (4), A1-6.3.2 (3)", None),
 "photovoltaik": (True, "A1-6.3.2 (4)", None),
 "vermoegensschaeden": (50000000, "A1-6.15; Produktseite wuerttembergische.de", "pauschal in der Deckungssumme"),
 "selbstbehalt": (0, "A1-5.4", "nur wenn vereinbart"),
 "allmaehlichkeit": (True, "A1-6.18", None),
 "gewaesser": ("kleingebinde+tank", "A2-1.1, A2-2", "Kleingebinde bis 100 l, gesamt 1.000 l"),
 "kfz_klein": (True, "A1-6.10", None),
 "fremde_kfz": (True, "A1-6.23", "gemietete Fahrzeuge in Europa, subsidiär"),
 "drohnen": (True, "A1-6.13.2", "bis 5 kg, privat"),
 "wassersport": (True, "A1-6.12.1", None),
 "ausland": (5, "A1-6.14", "Europa unbegrenzt"),
 "regress_angehoerige": (True, "A1-2.1.10", None),
 "besserstellung_vorversicherer": (True, "A1-6.33", "für Versicherungsfälle bis fünf Jahre nach Vertragsbeginn"),
 "innovationsklausel": (True, "A1-6.32", None),
 "mindeststandard_garantie": (True, "A1-6.35", "GDV-Musterbedingungen"),
 "vorsorge": ("bis-deckungssumme", "A1-9", None),
 "fortsetzung_tod": (True, "A1-10", "bis zu ein Jahr"),
 "kuendigungsverzicht": (False, "C 2.2 (Gemeinsame Bestimmungen)", "beide Seiten können nach Versicherungsfall kündigen"),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, None),
 "transparenz_verstaendlich": ("mittel", None, None),
}

GEV_SRC = dict(url="https://www.gev-versicherung.de/downloads/pdf/AB-PH-AVB-PHV-Premium-2025.pdf",
               dokument="Allgemeine Versicherungsbedingungen für die Privathaftpflichtversicherung (AVB PHV 2025 Premium), AVB-PHV2025-Premium-0325", stand="2025-03", abgerufen="2026-12-15")
gev = {
 "deckungssumme": (O, "A1-5.1", "steht im Versicherungsschein"),
 "forderungsausfall": (True, "A3", None),
 "forderungsausfall_mindestschaden": (0, "A3", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (True, "A3-1.2", None),
 "mietsachen_beweglich": (True, "A1-6.6.3", None),
 "mietsachen_beweglich_summe": (O, "A1-6.6.3", "Höchstbetrag nicht gefunden"),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1, A1-6.6.3", None),
 "gefaelligkeit": (True, "A1-6.22.3", None),
 "deliktunfaehige_kinder": (True, "A1-6.22.2", None),
 "deliktunfaehige_erwachsene": (False, None, "nicht geregelt"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "Wartezeit/Arbeitslosigkeit bis zwei Jahre"),
 "schluessel_privat": (True, "A1-6.20", None),
 "schluessel_beruflich": (True, "A1-6.20.1?", "berufliche Folgeschäden ausgeschlossen (A1-6.20.5)"),
 "schluessel_summe": (O, "A1-6.20", "Folgeschäden privat bis 10.000 €"),
 "internet": (True, "A1-6.16", None),
 "ehrenamt": (True, "A1-6.2.1.1", None),
 "fremde_hunde_pferde": (True, "A1-6.9.2", None),
 "immobilie_selbstgenutzt": (True, "A1-6.3.1.2", "1- bis 4-Familienhaus"),
 "vermietung": (True, "A1-6.3.4.2", "bis 2 Einheiten, 40.000 € Jahresmiete"),
 "photovoltaik": (True, "A1-6.3.4.6", "inklusive Netzeinspeisung"),
 "vermoegensschaeden": (O, "A1-6.15", "bis zur Versicherungssumme"),
 "selbstbehalt": (0, "A1-5.4", "nur wenn vereinbart"),
 "allmaehlichkeit": (True, "A1-6.5", None),
 "gewaesser": ("kleingebinde+tank", "A2-1.1, A2-2.1", "Kleingebinde bis 150 l, gesamt 5.000 l; Heizöltank ohne Grenze"),
 "kfz_klein": (True, "A1-6.10", None),
 "fremde_kfz": (True, "A1-6.14.3", "Europa"),
 "drohnen": (True, "A1-6.11.1", "bis 5 kg"),
 "wassersport": (True, "A1-6.12.1", None),
 "ausland": (5, "A1-6.14.1", "Europa unbegrenzt"),
 "regress_angehoerige": (True, "A1-2.5.4", None),
 "besserstellung_vorversicherer": (True, "A1-6.23.6", None),
 "innovationsklausel": (True, "A1-6.23.3", None),
 "mindeststandard_garantie": (True, "A1-6.23.1, A1-6.23.2", "GDV-Muster 05/2024 und AK-Mindeststandards 06/2024"),
 "vorsorge": ("bis-deckungssumme", "A1-9.2", None),
 "fortsetzung_tod": (False, "A1-10", "bis zur nächsten Hauptfälligkeit, mindestens 6 Monate"),
 "kuendigungsverzicht": (O, None, None),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, None),
 "transparenz_verstaendlich": ("mittel", None, None),
}

VERTI_SRC = dict(url="https://www.verti.de/media/indoc/ahb_phv.pdf",
                 dokument="Allgemeine Versicherungsbedingungen für die Privathaftpflichtversicherung (AVB PHV) der Verti Versicherung AG", stand="2026-02", abgerufen="2026-12-15")
verti = {
 "deckungssumme": (50, "Produktseite verti.de", "Personenschäden max. 15 Mio. € je Person"),
 "forderungsausfall": (True, "A3", None),
 "forderungsausfall_mindestschaden": (0, "A3", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (True, "A3-1.2", None),
 "mietsachen_beweglich": (True, "A1-6.6.3", "Schmuck, Wertsachen, Fahrzeuge ausgeschlossen"),
 "mietsachen_beweglich_summe": (50000000, "A1-6.6.3", "kein Sublimit, bis zur Deckungssumme; E-Bikes/Fahrräder bis 5.000 €"),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1, A1-6.6.3", None),
 "gefaelligkeit": (True, "A1-6.21", None),
 "deliktunfaehige_kinder": (True, "A1-6.20", None),
 "deliktunfaehige_erwachsene": (False, None, "nicht geregelt"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "bis 27, Wartezeit bis ein Jahr"),
 "schluessel_privat": (False, None, "nur in der Premium-Produktlinie (P3)"),
 "schluessel_beruflich": (False, None, "nur in der Premium-Produktlinie (P3)"),
 "schluessel_summe": ("entfaellt", None, None),
 "internet": (True, "A1-6.24", None),
 "ehrenamt": (True, "A1-6.2", "subsidiär"),
 "fremde_hunde_pferde": (True, "A1-6.9.4", None),
 "immobilie_selbstgenutzt": (True, "A1-6.3.1", None),
 "vermietung": (True, "A1-6.3.3 b", "bis 2 Wohneinheiten, 35.000 € Jahresmiete"),
 "photovoltaik": (True, "A1-6.3.3 h?", None),
 "vermoegensschaeden": (50000000, "A1-6.23", "kein Sublimit, bis zur Deckungssumme"),
 "selbstbehalt": (0, "A1-5.3", "nur wenn vereinbart"),
 "allmaehlichkeit": (False, None, "im Bedingungswerk nicht ausdrücklich geregelt"),
 "gewaesser": ("kleingebinde+tank", "A2-1.1, A2-2", "Kleingebinde bis 100 l, gesamt 1.000 l"),
 "kfz_klein": (True, "A1-6.10", None),
 "fremde_kfz": (True, "A1-6.11.1", "europäisches Ausland, subsidiär"),
 "drohnen": (True, "A1-6.12.1", "bis 5 kg"),
 "wassersport": (True, "A1-6.13", None),
 "ausland": (99, "A1-6.22.2?", "vorübergehend, ohne Höchstdauer, Hauptwohnsitz in Deutschland"),
 "regress_angehoerige": (True, "A1-2.1.6.1", None),
 "besserstellung_vorversicherer": (True, "A1-6.27", "bei lückenloser Vorversicherung"),
 "innovationsklausel": (True, "Garantie 2", None),
 "mindeststandard_garantie": (True, "Garantie 1", "GDV-Empfehlungen"),
 "vorsorge": ("bis-deckungssumme", "A1-9", None),
 "fortsetzung_tod": (False, "A1-10", "bis zur nächsten Beitragsfälligkeit"),
 "kuendigungsverzicht": (False, "B2-2", "beide Seiten können nach Versicherungsfall kündigen"),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, None),
 "transparenz_verstaendlich": ("mittel", None, None),
}

verti_premium = dict(verti)
verti_premium.update({
 "deckungssumme": (100, "Produktseite verti.de", "Personenschäden max. 15 Mio. € je Person"),
 "mietsachen_beweglich_summe": (100000000, "A1-6.6.3", "kein Sublimit, bis zur Deckungssumme; E-Bikes/Fahrräder bis 5.000 €"),
 "vermoegensschaeden": (100000000, "A1-6.23", "kein Sublimit, bis zur Deckungssumme"),
 "schluessel_privat": (True, "P3-1", "auch Kfz-, Tresor- und Möbelschlüssel"),
 "schluessel_beruflich": (True, "P3-2", None),
 "schluessel_summe": (100000000, "P3", "kein Sublimit, bis zur Deckungssumme; Folgeschäden bis 5.000 €"),
 "besserstellung_vorversicherer": (True, "A1-6.27, P4", "zusätzlich Best-Leistungs-Garantie: Marktbedingungen anderer Versicherer"),
})

HK_SRC = dict(url="https://landingpage.vema-eg.de/MWY5Nnw%3D/hk-phv/prod/hk-phv/media/verbraucherinformationen.pdf",
              dokument="Die Haftpflichtkasse: Vertragsunterlagen und Verbraucherinformationen zur Privathaftpflicht-Versicherung (Einfach Gut, Einfach Besser, Einfach Komplett)", stand="2025-01", abgerufen="2026-12-16")
hk_gut = {
 "deckungssumme": (O, "A1-5.1", "steht im Versicherungsschein"),
 "forderungsausfall": (O, "A3", "Abschnitt noch nicht ausgewertet"),
 "forderungsausfall_mindestschaden": (O, None, None),
 "forderungsausfall_vorsatz": (O, None, None),
 "mietsachen_beweglich": (O, None, "noch nicht gefunden"),
 "mietsachen_beweglich_summe": (O, None, None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1, A1-6.6.2", "Inventar Ferienunterkunft bis 10.000 €"),
 "gefaelligkeit": (True, "A1-6.20", None),
 "deliktunfaehige_kinder": (True, "A1-6.19", "Sach- und Vermögensschäden bis 10.000 €"),
 "deliktunfaehige_erwachsene": (False, None, "nicht geregelt"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "bis 27, Wartezeit bis ein Jahr"),
 "schluessel_privat": (True, "A1-6.21", None),
 "schluessel_beruflich": (True, "A1-6.21", "beruflich nur bis 5.000 €"),
 "schluessel_summe": (100000, "A1-6.21", "privat; beruflich 5.000 €"),
 "internet": (True, "A1-6.24", None),
 "ehrenamt": (True, "A1-6.2", None),
 "fremde_hunde_pferde": (True, "A1-6.9.2, A1-6.9.3", None),
 "immobilie_selbstgenutzt": (True, "A1-6.3.1", None),
 "vermietung": (True, "A1-6.3.2", "bis 2 Wohneinheiten bzw. 35.000 € Jahresmiete"),
 "photovoltaik": (True, "A1-6.3.2 (10)", None),
 "vermoegensschaeden": (O, "A1-6.23", "Höchstbetrag nicht gefunden"),
 "selbstbehalt": (0, "A1-5.3", "nur wenn vereinbart"),
 "allmaehlichkeit": (False, None, "nicht ausdrücklich geregelt?"),
 "gewaesser": (O, "A2", "Abschnitt noch nicht ausgewertet"),
 "kfz_klein": (True, "A1-6.10", None),
 "fremde_kfz": (False, None, "nicht geregelt?"),
 "drohnen": (True, "A1-6.11.1 (2)", "bis 5 kg"),
 "wassersport": (True, "A1-6.12.1", None),
 "ausland": (5, "A1-6.22", "Europa unbegrenzt"),
 "regress_angehoerige": (True, "A1-2.1.5.1", None),
 "besserstellung_vorversicherer": (False, None, "Best-Leistungs-Garantie nur in Einfach Besser und Komplett"),
 "innovationsklausel": (True, "Präambel", None),
 "mindeststandard_garantie": (True, "Präambel", "GDV-Musterbedingungen"),
 "vorsorge": ("begrenzt", "A1-9.2", "bis 10 Mio. € bis zur Einigung"),
 "fortsetzung_tod": (True, "A1-10", None),
 "kuendigungsverzicht": (False, None, "laut Produktinformationsblatt Kündigung nach Schadenfall möglich"),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, None),
 "transparenz_verstaendlich": ("mittel", None, None),
}

# ---- die Bayerische (Leistungsübersicht, vier Stufen) ----
BAY_SRC = dict(url="https://www.diebayerische.de/dam/jcr:58eb969d-2ec3-4b0a-b943-d7cceb67639d/B%20299342%20Leistungs%C3%BCbersicht_Privathaftpflicht_2025_bf.PDF",
               dokument="die Bayerische: Private Haftpflichtversicherung 2026 mit optionaler Diensthaftpflicht, Leistungsübersicht (B 299342)", stand="2026-09", abgerufen="2026-12-15")
LU = "Leistungsübersicht"
def bay(stufe):
    i = ["smart", "komfort", "prestige", "prestige-plus"].index(stufe)
    ds = [10, 25, 50, 100][i]
    top = i >= 2
    return {
     "deckungssumme": (ds, LU, "Personenschäden je Person 7,5 Mio. €" if i == 0 else "Personenschäden je Person 15 Mio. €"),
     "forderungsausfall": (True, LU, None),
     "forderungsausfall_mindestschaden": (2000 if i == 0 else 0, LU + "?", "Zuordnung zur Tarifspalte prüfen"),
     "forderungsausfall_vorsatz": (top, LU, None),
     "mietsachen_beweglich": (True, "AVB BBR PHV 2025 (B 299300, 06.25) A 6.6 c", "250 € Selbstbehalt" if i == 0 else None),
     "mietsachen_beweglich_summe": ([20000, 20000, 30000, ds * 1000000][i], "AVB BBR PHV 2025 (B 299300, 06.25) A 6.6 c" + ("" if i < 3 else "?"), None if i < 3 else "kein eigener Höchstbetrag genannt, bis zur Deckungssumme"),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", LU, "Ferienunterkunft-Inventar bis 10.000 €" if i == 0 else None),
     "gefaelligkeit": (True, LU, ["bis 20.000 €, 250 € SB", "bis 100.000 €, 150 € SB", None, None][i]),
     "deliktunfaehige_kinder": (i > 0, LU, None),
     "deliktunfaehige_erwachsene": (i > 0, "AVB BBR PHV 2025 (B 299300, 06.25) A 2.1 h", "deliktunfähige mitversicherte Personen" if i > 0 else "nicht im Tarif Smart"),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", LU, "Wartezeit bis 12 Monate, FSJ/BFD"),
     "schluessel_privat": (True, LU, None),
     "schluessel_beruflich": (True, LU, None),
     "schluessel_summe": (50000, LU, None),
     "internet": (True, LU, None),
     "ehrenamt": (True, LU, None),
     "fremde_hunde_pferde": (True, LU, None),
     "immobilie_selbstgenutzt": (True, LU, "nur Inland" if i == 0 else "Europa"),
     "vermietung": (i > 0, LU, [None, "2 Wohneinheiten im Inland", "bis 6 Wohneinheiten", "bis 6 Wohneinheiten"][i]),
     "photovoltaik": (True, LU, None),
     "vermoegensschaeden": (ds * 1000000, LU + "?", "über die Pauschalsumme"),
     "selbstbehalt": (0, LU, "wählbar 0, 150 oder 500 €"),
     "allmaehlichkeit": (True, LU, None),
     "gewaesser": ("kleingebinde+tank", LU, ["Öltank 6.000 l", "Öltank 15.000 l", "mehrere Anlagen", "mehrere Anlagen"][i]),
     "kfz_klein": (True, LU, None),
     "fremde_kfz": (i > 0, LU, None),
     "drohnen": (i > 0, LU, [None, "mit Motor nur bis 0,5 kg", "mit Motor bis 5 kg", "mit Motor bis 5 kg"][i]),
     "wassersport": (True, LU, None),
     "ausland": ([2, 5, 99, 99][i], LU, "Europa unbegrenzt"),
     "regress_angehoerige": (True, LU, None),
     "besserstellung_vorversicherer": (top, LU, "Besitzstands- und Best-Leistungs-Garantie" if top else None),
     "innovationsklausel": (True, LU, None),
     "mindeststandard_garantie": (True, LU, "GDV und Arbeitskreis Beratungsprozesse"),
     "vorsorge": ("bis-deckungssumme", LU, None),
     "fortsetzung_tod": (top, LU, ["bis zur nächsten Beitragsfälligkeit", "mindestens 6 Monate", "mindestens 12 Monate", "mindestens 12 Monate"][i]),
     "kuendigungsverzicht": (False, "AVB SHU 2025 (B 299306, 10.25) A Ziff. 2 b", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, None),
     "transparenz_uebersicht": (True, LU, None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

# ---- Zurich PrivatSchutz (Deckungskonzept, Basis/Top) ----
ZUR_SRC = dict(url="https://edge.sitecorecloud.io/zurichinsur2cd7-zwpde6f08-prodd5db-4bb2/media/project/zurich-headless/germany/docs/downloads/zas/zurich-leistungsuebersicht-privathaftpflicht.pdf",
               dokument="Zurich: Deckungskonzept Haftpflichtversicherung PrivatSchutz (AVB PHV Stand Mai 2024); ergänzend Versicherungsbedingungen PrivatSchutz Haftpflicht 212230912 und BBR-PHV 212230922 (Fassung 04.2025)", stand="2025-04", abgerufen="2026-12-15")
DK = "Deckungskonzept"
def zur(top):
    ds = 50 if top else 5
    return {
     "deckungssumme": (ds, DK, None),
     "forderungsausfall": (True, DK, "subsidiär"),
     "forderungsausfall_mindestschaden": (0, "BBR-PHV Ziff. 5", "kein Mindestschaden genannt"),
     "forderungsausfall_vorsatz": (False, "BBR-PHV Ziff. 5.6.3.5", "vorsätzlich verursachte Schäden ausgeschlossen"),
     "mietsachen_beweglich": (top, DK, "150 € SB" if top else None),
     "mietsachen_beweglich_summe": (50000 if top else "entfaellt", DK if top else None, None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar" if top else "wohnraum", DK, None),
     "gefaelligkeit": (True, DK, None),
     "deliktunfaehige_kinder": (top, DK, "Sachschäden bis 100.000 €" if top else None),
     "deliktunfaehige_erwachsene": (False, None, "im Bedingungswerk nicht geregelt"),
     "kinder_ausbildung": ("erstausbildung", DK + "?", "Arbeitslosigkeit nach Ausbildung bis 1 Jahr"),
     "schluessel_privat": (True, DK, None if top else "150 € SB"),
     "schluessel_beruflich": (top, DK, None),
     "schluessel_summe": (250000 if top else 5000, DK, None),
     "internet": (True, "BBR-PHV Ziff. 4", None),
     "ehrenamt": (True, DK, "subsidiär"),
     "fremde_hunde_pferde": (True, DK, "subsidiär"),
     "immobilie_selbstgenutzt": (True, DK, None),
     "vermietung": (True, DK, None),
     "photovoltaik": (True, DK, None),
     "vermoegensschaeden": (ds * 1000000, DK, "in der Pauschalsumme"),
     "selbstbehalt": (0, DK, "wählbar 0, 150 oder 250 €"),
     "allmaehlichkeit": (True, DK, None),
     "gewaesser": ("kleingebinde+tank" if top else "kleingebinde", DK, "Öltank 12.000 l" if top else "Kleingebinde bis 500 l"),
     "kfz_klein": (True, DK, None),
     "fremde_kfz": (top, DK, None),
     "drohnen": (top, DK, "bis 5 kg" if top else None),
     "wassersport": (True, DK, None),
     "ausland": (5 if top else 3, DK, "EWR, Schweiz, UK unbegrenzt"),
     "regress_angehoerige": (True, DK, None),
     "besserstellung_vorversicherer": (True, "AVB Ziff. 39", "Besitzstandsgarantie, auf Wunsch in Textform"),
     "innovationsklausel": (True, DK, None),
     "mindeststandard_garantie": (True, DK, "GDV-Garantie"),
     "vorsorge": ("bis-deckungssumme", DK, None),
     "fortsetzung_tod": (False, "AVB Ziff. 13", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
     "kuendigungsverzicht": (False, "AVB Ziff. 15", "Kündigungsrecht nach Versicherungsfall bleibt"),
     "transparenz_ein_werk": (True, None, None),
     "transparenz_uebersicht": (True, DK, None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

AMM_SRC = dict(url="https://downloads.ammerlaender-versicherung.de/downloads/Downloads/Haftpflicht/Privat/Kundeninformation%20zur%20Privathaftpflicht%20Excellent.pdf",
               dokument="Ammerländer Versicherung: Versicherungsbedingungen und Informationen Privathaftpflichtversicherung Excellent-Schutz", stand="2026-02", abgerufen="2026-12-15")
amm = {
 "deckungssumme": (50, "Informationsblatt S. 9, A1-5.1", "wählbar 50 oder 100 Mio. €"),
 "forderungsausfall": (True, "A3", None),
 "forderungsausfall_mindestschaden": (0, "A3-3", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (True, "A3-1", "auch bei vorsätzlichem Handeln des Schädigers"),
 "mietsachen_beweglich": (True, "A1-6.6.3", "Überlassung bis 3 Monate, Schmuck/Wertsachen ausgeschlossen"),
 "mietsachen_beweglich_summe": (50000000, "A1-6.6.3?", "kein Sublimit, bis zur Versicherungssumme"),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1, A1-6.6.2", None),
 "gefaelligkeit": (True, "A1-6.20.2", "subsidiär"),
 "deliktunfaehige_kinder": (True, "A1-6.20.1", None),
 "deliktunfaehige_erwachsene": (True, "A1-6.20.1", "§§ 827–829 BGB genannt"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "Wartezeit/Arbeitslosigkeit bis 1 Jahr"),
 "schluessel_privat": (True, "A1-6.19", None),
 "schluessel_beruflich": (True, "A1-6.19", None),
 "schluessel_summe": (50000000, "A1-6.19", "kein Sublimit, bis zur Deckungssumme"),
 "internet": (True, "A1-6.16", None),
 "ehrenamt": (True, "A1-6.2", None),
 "fremde_hunde_pferde": (True, "A1-6.9.2", None),
 "immobilie_selbstgenutzt": (True, "A1-6.3.1", "bis 4 Wohneinheiten, Europa"),
 "vermietung": (True, "A1-6.3.3", None),
 "photovoltaik": (True, "A1-6.3", "bis 30 kWp inklusive Einspeisung"),
 "vermoegensschaeden": (50000000, "A1-6.15; Leistungsüberblick", "pauschal in der Versicherungssumme"),
 "selbstbehalt": (0, "A1-5.4", "nur wenn vereinbart"),
 "allmaehlichkeit": (True, "A1-6.5", None),
 "gewaesser": ("kleingebinde+tank", "A2-1.1; Informationsblatt", "Kleingebinde bis 100 l, gesamt 1.000 l; Öltank bis 10.000 l"),
 "kfz_klein": (True, "A1-6.10", None),
 "fremde_kfz": (True, "A1-6.32?", "laut Leistungsüberblick"),
 "drohnen": (True, "A1-6.11.2", "bis 5 kg"),
 "wassersport": (True, "A1-6.12.1", None),
 "ausland": (10, "A1-6.14.1", "Europa unbegrenzt, sonst bis 10 Jahre"),
 "regress_angehoerige": (True, "A1-2.6", None),
 "besserstellung_vorversicherer": (True, "A1-6.30", "Besitzstandsgarantie"),
 "innovationsklausel": (True, "Leistungsüberblick S. 11?", None),
 "mindeststandard_garantie": (True, "Präambel", "GDV-Musterbedingungen; AK-Mindeststandards laut Leistungsüberblick"),
 "vorsorge": ("bis-deckungssumme", "A1-9.1", "im Umfang des bestehenden Vertrags"),
 "fortsetzung_tod": (False, "A1-10", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
 "kuendigungsverzicht": (False, "Informationsbogen S. 4", "Kündigung nach Schadenfall möglich"),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (True, "Leistungsüberblick", None),
 "transparenz_verstaendlich": ("mittel", None, None),
}

# ---- InterRisk Privathaftpflicht XL (B672, Stand 06.26) ----
IR_SRC = dict(url="https://www.interrisk.de/wMedia/docs/haftpflicht-downloads/privathaftpflicht/versicherungsbedingungen/B672_pdf-06.26.2.pdf",
              dokument="Besondere Bedingungen und Risikobeschreibungen für die Privathaftpflichtversicherung XL (B672), mit AHB B62; Leistungsüberblick PH 09.26",
              stand="2026-06-01", abgerufen="2026-12-15")
IR_LU = "Leistungsüberblick PH 09.26"
interrisk_xl = {
 "deckungssumme": (50, IR_LU + " S. 1?", "wählbar 3 bis 50 Mio. €, Personenschäden je Person max. 15 Mio. €"),
 "forderungsausfall": (True, "§ 16 Nr. 1", "rechtskräftiges Urteil oder Vergleich nötig"),
 "forderungsausfall_mindestschaden": (0, "§ 16?", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (True, "§ 16 Nr. 2.2 a", None),
 "mietsachen_beweglich": (True, "§ 11 Nr. 2", "vorübergehend gemietete oder geliehene Sachen; Fahrzeuge, Sportgeräte, Geld ausgenommen"),
 "mietsachen_beweglich_summe": (10000, "§ 11 Nr. 3", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "§ 11 Nr. 1", "Inventar in Ferienunterkünften bis 10.000 €"),
 "gefaelligkeit": (True, "§ 14 Nr. 1.1 b", "bis 10.000 €"),
 "deliktunfaehige_kinder": (True, "§ 14 Nr. 1.1 a", "auf Wunsch bis 10.000 €"),
 "deliktunfaehige_erwachsene": (True, "§ 14 Nr. 1.1 a", "Geistesstörung, z. B. Demenz, bis 10.000 €"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "§ 2 Nr. 1 d", "Wartezeit bis 1 Jahr, Freiwilligendienste, Arbeitslosigkeit nach Ausbildung bis 18 Monate"),
 "schluessel_privat": (True, "§ 12 Nr. 1", None),
 "schluessel_beruflich": (True, "§ 12 Nr. 1", None),
 "schluessel_summe": (30000, "§ 12 Nr. 3", None),
 "internet": (True, "§ 10", "Auslandsschäden nur in Europa"),
 "ehrenamt": (True, "§ 4 Nr. 1 f", "auch verantwortliche Tätigkeiten, nicht hoheitlich"),
 "fremde_hunde_pferde": (True, "§ 6, Erläuterung", "nicht gewerbsmäßiges Hüten"),
 "immobilie_selbstgenutzt": (True, "§ 7 Nr. 1.1", "inkl. Ferienhaus und Grundstück bis 2.000 m²"),
 "vermietung": (True, "§ 7 Nr. 1.2", "bis 3 Wohnungen und 3 Garagen"),
 "photovoltaik": (True, "§ 7 Nr. 2 b", "auch mit Netzeinspeisung"),
 "vermoegensschaeden": (O, "§ 13 Nr. 1", "versichert, Höchstbetrag nicht eindeutig"),
 "selbstbehalt": (O, None, None),
 "allmaehlichkeit": (False, "§ 13 Nr. 2 e?", "Schäden durch ständige Emissionen ausgeschlossen"),
 "gewaesser": ("kleingebinde+tank", "§ 8 Nr. 1.1", "Kleingebinde bis 100 l, Heizöltank bis 5.000 l"),
 "kfz_klein": (True, "§ 5 Nr. 1 a", "Arbeitsmaschinen bis 20 km/h, Pedelecs bis 25 km/h"),
 "fremde_kfz": (False, IR_LU + " S. 2", "keine Mallorca-Deckung"),
 "drohnen": (True, "§ 5 Nr. 1 e", "mit Motor nur bis 250 g"),
 "wassersport": (True, "§ 5 Nr. 1 c", "Segelboote bis 15 m², Motor bis 11 kW"),
 "ausland": (3, "§ 9 b", None),
 "regress_angehoerige": (True, "§ 2 Nr. 6 a", None),
 "besserstellung_vorversicherer": (False, None, "nicht geregelt"),
 "innovationsklausel": (True, IR_LU + " S. 6", None),
 "mindeststandard_garantie": (True, IR_LU + " S. 6", "Arbeitskreis Beratungsprozesse"),
 "vorsorge": ("bis-deckungssumme", IR_LU + " S. 6", None),
 "fortsetzung_tod": (True, "§ 2 Nr. 3", None),
 "kuendigungsverzicht": (O, None, None),
 "transparenz_ein_werk": (False, None, "AHB und Besondere Bedingungen getrennt"),
 "transparenz_uebersicht": (True, IR_LU, None),
 "transparenz_verstaendlich": ("mittel", None, None),
}

# ---- BGV Privathaftpflicht Basis/Klassik/Exklusiv (Verbraucherinformation F9635, Stand 12/2021) ----
BGV_SRC = dict(url="https://media.bgv.de/cmsmedia/cmsmedia-www21/verbraucherinfos/privat/f9635-verbraucherinformation-privathaftpflicht.pdf",
               dokument="Verbraucherinformation und Bedingungen Privathaftpflichtversicherung (F9635)",
               stand="2021-12-01", abgerufen="2026-12-15")
def bgv(stufe):
    d = _bgv(stufe)
    return {k: ((v[0], v[1], "in diesem Tarif nicht enthalten") if v[0] is False and not v[1] and not v[2] else v) for k, v in d.items()}
def _bgv(stufe):
    i = ["basis", "klassik", "exklusiv"].index(stufe)
    ex = i == 2
    return {
     "deckungssumme": ([7.5, 10, 50][i], "A1-5, Tarifübersicht", "Personenschäden je Person max. 15 Mio. €" if ex else None),
     "forderungsausfall": (i > 0, "A1-6.21", None if i else "nicht enthalten"),
     "forderungsausfall_mindestschaden": ("entfaellt" if i == 0 else [None, 2500, 500][i], "A1-6.21" if i else None, None),
     "forderungsausfall_vorsatz": (False, "A1-6.21" if i else None, ["entfällt ohne Forderungsausfall", None, "Vorsatz des Schädigers ausgeschlossen"][i]),
     "mietsachen_beweglich": (ex, "A1-6.6.3", None),
     "mietsachen_beweglich_summe": (50000 if ex else "entfaellt", "A1-6.6.3" if ex else None, None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar" if ex else "wohnraum", "A1-6.6.1, A1-6.6.2", ["bis 1 Mio. €", None, "Inventar Ferienunterkunft: Übersicht 100.000 €, Text 1 Mio. €"][i]),
     "gefaelligkeit": (i > 0, "A1-6.20", [None, "bis 5.000 €", "bis zur Deckungssumme"][i]),
     "deliktunfaehige_kinder": (i > 0, "A1-6.18", [None, "bis 5.000 €", "Sachschäden bis 100.000 €"][i]),
     "deliktunfaehige_erwachsene": (ex, "A1-6.18 (3)", "Demenzklausel" if ex else None),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.3", "Anschluss bis 12 Monate, Wehr- und Freiwilligendienst"),
     "schluessel_privat": (i > 0, "A1-6.19", None),
     "schluessel_beruflich": (i > 0, "A1-6.19.1", None if i else "kein Schlüsselverlust im Basis-Tarif"),
     "schluessel_summe": ([ "entfaellt", 25000, 50000][i], "A1-6.19" if i else None, None),
     "internet": (True, "A1-6.16", ["bis 500.000 €", "bis 1 Mio. €", None][i]),
     "ehrenamt": (True, "A1-6.2", "nur unverantwortliche Freiwilligenarbeit" if i == 0 else None),
     "fremde_hunde_pferde": (True, "A1-6.9.2", None),
     "immobilie_selbstgenutzt": (True, "A1-6.3", None),
     "vermietung": (i > 0, "A1-6.3.3, A1-6.3.4", ["nur Einliegerwohnung und Räume in der eigenen Wohnung", "Ferien- und Eigentumswohnungen im Inland", "Ferienobjekte in Europa"][i]),
     "photovoltaik": (True, "A1-6.3.2 (6)", None),
     "vermoegensschaeden": ([100000, 100000, 50000000][i], "A1-6.15; Versicherungssummen S. 7", ["eigene Summe für Vermögensschäden", "eigene Summe für Vermögensschäden", "pauschal in der Deckungssumme"][i]),
     "selbstbehalt": (0, "A1-5.4", "ohne oder 150 € wählbar"),
     "allmaehlichkeit": (True, None, "kein Allmählichkeitsausschluss gefunden"),
     "gewaesser": ("kleingebinde+tank" if ex else "kleingebinde", "A2-1", None),
     "kfz_klein": (True, "A1-6.10", None),
     "fremde_kfz": (ex, "A1-11" if ex else None, "EU-Ausland, höchstens 1 Monat" if ex else None),
     "drohnen": (ex, "A1-6.11", "mit Motor nur in Exklusiv" if ex else "nur ohne Motor"),
     "wassersport": (True, "A1-6.12", None),
     "ausland": ([1, 3, 99][i], "A1-6.14", "Europa unbegrenzt" if ex else None),
     "regress_angehoerige": (True, "A1-2.1.6", None),
     "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt"),
     "innovationsklausel": (ex, "A1-13" if ex else None, None),
     "mindeststandard_garantie": (False, None, "im Bedingungswerk nicht geregelt"),
     "vorsorge": ("begrenzt", "A1-9.2", "bis 10 Mio. €"),
     "fortsetzung_tod": (False, "A1-10", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
     "kuendigungsverzicht": (False, None, "im Bedingungswerk nicht geregelt"),
     "transparenz_ein_werk": (True, None, "alle Produktlinien in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, "Tarifübersicht S. 7", None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }


# ---- Württembergische Privat-Haftpflicht Kompakt (Formular 3046, Stand 06/2026) ----
WUEK_SRC = dict(url="https://www.wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/haftpflicht/privat_haftpflichtversicherung/3046_AVB_PHV_Kompakt.pdf",
                dokument="Allgemeine Bedingungen Privat-Haftpflichtversicherung Kompakt (AVB PHV Kompakt 2026), Formular 3046", stand="2026-06-01", abgerufen="2026-12-15")
wue_kompakt = {
 "deckungssumme": (10, "Produktseite wuerttembergische.de", "Personenschäden max. 15 Mio. € je Person"),
 "forderungsausfall": (True, "A3", None),
 "forderungsausfall_mindestschaden": (2500, "A3-3.4", None),
 "forderungsausfall_vorsatz": (False, "A3-1.2", None),
 "mietsachen_beweglich": (False, "A1-6.6.2", "nur Inventar in Ferienunterkünften"),
 "mietsachen_beweglich_summe": ("entfaellt", None, None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1, A1-6.6.2", None),
 "gefaelligkeit": (True, "A1-6.22", None),
 "deliktunfaehige_kinder": (True, "A1-2.1.3", "bis 50.000 €"),
 "deliktunfaehige_erwachsene": (True, "A1-2.1.8 (2)", "bis 50.000 €"),
 "kinder_ausbildung": ("erstausbildung", "A1-2.1.2", "Wehr- und Freiwilligendienste eingeschlossen, Wartezeit nicht geregelt"),
 "schluessel_privat": (True, "A1-6.21", None),
 "schluessel_beruflich": (True, "A1-6.21", None),
 "schluessel_summe": (50000, "A1-6.21", None),
 "internet": (True, "A1-6.16, A1-6.17", None),
 "ehrenamt": (True, "A1-6.2", "nicht Vorstandstätigkeit und öffentliche Ehrenämter"),
 "fremde_hunde_pferde": (True, "A1-6.9.2", None),
 "immobilie_selbstgenutzt": (True, "A1-6.3.1", None),
 "vermietung": (False, "A1-6.3.2 (3)", "nur Räume und Garagen, keine Wohnungen"),
 "photovoltaik": (True, "A1-6.3.2 (4)", None),
 "vermoegensschaeden": (10000000, "A1-6.15; Produktseite wuerttembergische.de", "pauschal in der Deckungssumme"),
 "selbstbehalt": (0, "A1-5.4", "nur bei besonderer Vereinbarung"),
 "allmaehlichkeit": (True, "A1-6.18", None),
 "gewaesser": ("kleingebinde", "A2-1", "Kleingebinde bis 100 l, insgesamt 1.000 l; Heizöltank nicht geregelt"),
 "kfz_klein": (True, "A1-6.10", None),
 "fremde_kfz": (False, None, "im Bedingungswerk nicht geregelt"),
 "drohnen": (False, "A1-6.11?", "nur nicht versicherungspflichtige Luftfahrzeuge"),
 "wassersport": (True, "A1-6.12", "nur Boote ohne Motor"),
 "ausland": (3, "A1-6.14", None),
 "regress_angehoerige": (True, "A1-2.1.7", None),
 "besserstellung_vorversicherer": (False, "BB Sofort-Schutz", "nur Differenzdeckung bis 3 Jahre"),
 "innovationsklausel": (False, None, "im Bedingungswerk nicht geregelt"),
 "mindeststandard_garantie": (False, None, "im Bedingungswerk nicht geregelt"),
 "vorsorge": ("bis-deckungssumme", "A1-9", None),
 "fortsetzung_tod": (True, "A1-10", "bis zu einem Jahr"),
 "kuendigungsverzicht": (False, "C 2.2 (Gemeinsame Bestimmungen)", "beide Seiten können nach Versicherungsfall kündigen"),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
 "transparenz_verstaendlich": ("mittel", None, None),
}


# ---- Uelzener Privat-Haftpflicht (BHAFPr 2024, gültig ab 12.06.2025) ----
UEL_SRC = dict(url="https://www.uelzener.de/formulare/download/4d6eee6c-352d-44e1-940d-e8e7252c8c00",
               dokument="Bedingungen der Uelzener für die Privat-Haftpflicht-Versicherung (BHAFPr 2024), DOC-461_0625", stand="2025-06-12", abgerufen="2026-12-15")
uelzener = {
 "deckungssumme": (O, "A1-5.1", "steht im Versicherungsschein"),
 "forderungsausfall": (True, "A3", None),
 "forderungsausfall_mindestschaden": (2500, "A3-3.3", None),
 "forderungsausfall_vorsatz": (False, "A3-1.2", None),
 "mietsachen_beweglich": (True, "A1-6.6.2", "300 € Selbstbeteiligung"),
 "mietsachen_beweglich_summe": (100000, "A1-6.6.2", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1", "Inventar in Ferienunterkünften bis 100.000 €"),
 "gefaelligkeit": (True, "A1-6.18", None),
 "deliktunfaehige_kinder": (True, "A1-6.19", "Sach- und Vermögensschäden bis 10.000 €"),
 "deliktunfaehige_erwachsene": (True, "A1-6.19", "bis 10.000 €"),
 "kinder_ausbildung": ("erstausbildung", "A1-2.1.2", "Wehr- und Freiwilligendienste eingeschlossen, Wartezeit nicht geregelt"),
 "schluessel_privat": (True, "A1-6.22", None),
 "schluessel_beruflich": (True, "A1-6.22?", "vom Arbeitgeber überlassene Schlüssel, eingeschränkt"),
 "schluessel_summe": (100000, "A1-6.22", None),
 "internet": (True, "A1-6.16.2", None),
 "ehrenamt": (True, "A1-6.2", "nur nicht verantwortliche Tätigkeiten"),
 "fremde_hunde_pferde": (True, "A1-6.9.2", None),
 "immobilie_selbstgenutzt": (True, "A1-6.3.1", "nur Inland"),
 "vermietung": (False, "A1-6.3.2 b", "nur bis 3 einzelne Wohnräume"),
 "photovoltaik": (True, "A1-6.3.2 f", None),
 "vermoegensschaeden": (O, "A1-6.15", "versichert, eigener Höchstbetrag nicht genannt"),
 "selbstbehalt": (0, "A1-5.4", "nur bei Vereinbarung; 300 € bei Mietsachen"),
 "allmaehlichkeit": (True, None, "kein Allmählichkeitsausschluss gefunden"),
 "gewaesser": ("kleingebinde", "A2-1.1", "Kleingebinde bis 100 l, insgesamt 1.000 l"),
 "kfz_klein": (True, "A1-6.10", None),
 "fremde_kfz": (True, "A1-6.24.1", "nur wenn vereinbart"),
 "drohnen": (False, "A1-6.11.1?", "nur nicht versicherungspflichtige Luftfahrzeuge"),
 "wassersport": (True, "A1-6.12.1", None),
 "ausland": (5, "A1-6.14", None),
 "regress_angehoerige": (True, "A1-2.1.7", None),
 "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt"),
 "innovationsklausel": (True, "Präambel", None),
 "mindeststandard_garantie": (True, "Präambel", "GDV-Musterbedingungen"),
 "vorsorge": ("begrenzt", "A1-9.2", "Betrag laut Versicherungsschein"),
 "fortsetzung_tod": (False, "A1-10", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
 "kuendigungsverzicht": (O, None, None),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
 "transparenz_verstaendlich": ("mittel", None, None),
}


# ---- Interlloyd Classic / Eurosecure Plus / Infinitus (Bedingungsheft 10.2025, Leistungsübersicht) ----
ILL_SRC = dict(url="https://www.interlloyd.de/medien/pdf/service/bedingungen/haftpflicht-versicherungsbedingungen.pdf",
               dokument="Interlloyd Haftpflicht-Versicherungsbedingungen mit Leistungsübersicht Privathaftpflicht (Classic, Eurosecure Plus, Infinitus)", stand="2025-10-01", abgerufen="2026-12-15")
ILU = "Leistungsübersicht"
def ill(stufe):
    i = ["classic", "eurosecure-plus", "infinitus"].index(stufe)
    return {
     "deckungssumme": ([20, 40, 50][i], ILU, None if i == 0 else "Personenschäden je Person max. 20 Mio. €"),
     "forderungsausfall": (True, ILU, "inkl. Forderungsausfall-Rechtsschutz"),
     "forderungsausfall_mindestschaden": ([500, 500, 0][i], ILU, None),
     "forderungsausfall_vorsatz": (True, ILU + "?", "Vorsatz des Schädigers eingeschlossen"),
     "mietsachen_beweglich": (True, ILU, "150 € Selbstbeteiligung"),
     "mietsachen_beweglich_summe": (100000, ILU, None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", ILU + "?", None),
     "gefaelligkeit": (True, ILU, "bis 50.000 €, 150 € SB"),
     "deliktunfaehige_kinder": (True, ILU, "bis 100.000 €"),
     "deliktunfaehige_erwachsene": (True, ILU + "?", "bis 100.000 €"),
     "kinder_ausbildung": ("erstausbildung", ILU + "?", "Wartezeit und Freiwilligendienst in der Übersicht nicht genannt"),
     "schluessel_privat": (True, ILU, "150 € SB"),
     "schluessel_beruflich": (True, ILU, "150 € SB"),
     "schluessel_summe": (100000, ILU, None),
     "internet": (True, ILU, ["bis 1 Mio. €", "bis 5 Mio. €", "bis 5 Mio. €"][i]),
     "ehrenamt": (True, ILU, None),
     "fremde_hunde_pferde": (True, ILU, "wenn keine Tierhalterhaftpflicht besteht"),
     "immobilie_selbstgenutzt": (True, ILU, None),
     "vermietung": (True, ILU + "?", "bis 2 Wohneinheiten oder 30.000 € Jahresmietwert"),
     "photovoltaik": (True, ILU + "?", "bis 15 kWp" if i == 0 else None),
     "vermoegensschaeden": ([20, 40, 50][i] * 1000000, ILU, "innerhalb der Pauschalsumme"),
     "selbstbehalt": (0, ILU + "?", "150 € nur bei einzelnen Leistungen"),
     "allmaehlichkeit": (True, ILU, None),
     "gewaesser": ("kleingebinde+tank", ILU, None),
     "kfz_klein": (True, ILU, None),
     "fremde_kfz": (True, ILU, None),
     "drohnen": (True, ILU, ["bis 0,25 kg", "bis 5 kg", "bis 5 kg"][i]),
     "wassersport": (True, ILU, None),
     "ausland": (5, ILU, "Europa unbegrenzt"),
     "regress_angehoerige": (True, ILU, None),
     "besserstellung_vorversicherer": (True, ILU, "Besitzstandsgarantie"),
     "innovationsklausel": (True, ILU, "Leistungsupdate-Garantie"),
     "mindeststandard_garantie": (True, ILU, "GDV und Arbeitskreis Beratungsprozesse"),
     "vorsorge": ("bis-deckungssumme", ILU, None),
     "fortsetzung_tod": (False, "B1-10", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
     "kuendigungsverzicht": (False, "A2-2.1.2", "beide Seiten können nach Versicherungsfall kündigen (nicht bei Schäden unter dem Selbstbehalt)"),
     "transparenz_ein_werk": (True, None, "drei Tarife in einem Bedingungsheft"),
     "transparenz_uebersicht": (True, ILU, None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }


# ---- GEV Privathaftpflicht Basis (AVB PHV 2025 Basis, 03/25) ----
GEVB_SRC = dict(url="https://www.gev-versicherung.de/downloads/pdf/AB-PH-AVB-PHV-Basis-2025.pdf",
                dokument="Allgemeine Versicherungsbedingungen für die Privathaftpflichtversicherung (AVB PHV 2025 Basis), AVB-PHV2025-Basis-0325", stand="2025-03", abgerufen="2026-12-15")
gev_basis = {
 "deckungssumme": (O, "A1-5.1", "steht im Versicherungsschein; Personenschäden je Person max. 15 Mio. €"),
 "forderungsausfall": (True, "A3", None),
 "forderungsausfall_mindestschaden": (2500, "A3", None),
 "forderungsausfall_vorsatz": (False, "A3-1.2", None),
 "mietsachen_beweglich": (False, "A1-7.5", "geliehene und geleaste Sachen ausgeschlossen"),
 "mietsachen_beweglich_summe": ("entfaellt", None, None),
 "mietsachen_immobilie": ("wohnraum", "A1-6.6", "Inventar in Ferienunterkünften nicht geregelt"),
 "gefaelligkeit": (True, "A1-6.22.2", "Sachschäden bis 10.000 €"),
 "deliktunfaehige_kinder": (True, "A1-6.22.1", "bis 10.000 €"),
 "deliktunfaehige_erwachsene": (True, "A1-6.22.1", "bis 10.000 €"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2, A1-2.1.3", "Wartezeit bis 1 Jahr, Wehr- und Freiwilligendienst"),
 "schluessel_privat": (True, "A1-6.20", None),
 "schluessel_beruflich": (True, "A1-6.20", "vom Arbeitgeber überlassene Schlüssel"),
 "schluessel_summe": (20000, "A1-6.20", None),
 "internet": (True, "A1-6.16", None),
 "ehrenamt": (True, "A1-6.2.1.1", "nicht hoheitliche Ehrenämter"),
 "fremde_hunde_pferde": (True, "A1-6.9.2", None),
 "immobilie_selbstgenutzt": (True, "A1-6.3.1", "Europa"),
 "vermietung": (False, "A1-6.3.4.2", "nur einzelne Wohnräume, bis 8 Betten"),
 "photovoltaik": (True, "A1-6.3.4.5", None),
 "vermoegensschaeden": (O, "A1-6.15", "versichert, eigener Höchstbetrag nicht genannt"),
 "selbstbehalt": (0, "A1-5.4", "nur bei Vereinbarung"),
 "allmaehlichkeit": (True, "A1-6.5", None),
 "gewaesser": ("kleingebinde+tank", "A2-1.1, A2-2.1", "Heizöltank auf eigenem Grundstück ohne Mengengrenze"),
 "kfz_klein": (True, "A1-6.10", None),
 "fremde_kfz": (False, None, "im Bedingungswerk nicht geregelt"),
 "drohnen": (True, "A1-6.11.1", "mit Motor nur bis 250 g"),
 "wassersport": (True, "A1-6.12", "nur ohne Motor und Segel"),
 "ausland": (2, "A1-6.14.1", "Europa unbegrenzt"),
 "regress_angehoerige": (True, "A1-2.5.2", None),
 "besserstellung_vorversicherer": (True, "A1-6.23.4", "Differenzdeckung bis 6 Monate"),
 "innovationsklausel": (True, "A1-6.23.3", None),
 "mindeststandard_garantie": (True, "A1-6.23.1, A1-6.23.2", "GDV-Muster und Arbeitskreis Beratungsprozesse"),
 "vorsorge": ("bis-deckungssumme", "A1-9.2", None),
 "fortsetzung_tod": (False, "A1-10", "bis zur nächsten Hauptfälligkeit, mindestens 6 Monate (kein volles Jahr)"),
 "kuendigungsverzicht": (O, None, None),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
 "transparenz_verstaendlich": ("mittel", None, None),
}

# ---- uniVersa PHV FLEXXprotect easy (SHB 994, Stand 06.26) ----
UNI_SRC = dict(url="https://www.universa.de/site/assets/files/113015/shb-994_09_26.pdf",
               dokument="Allgemeine Versicherungsbedingungen für die Privat-Haftpflichtversicherung, Tarif PHV FLEXXprotect easy (SHB 994)", stand="2026-06", abgerufen="2026-12-15")
universa_easy = {
 "deckungssumme": (10, "Leistungsvergleich 076-108 (08.2026)", "Personenschäden max. 15 Mio. € je Person"),
 "forderungsausfall": (True, "A3-1", None),
 "forderungsausfall_mindestschaden": (0, "A3?", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (False, "A3-1.2", None),
 "mietsachen_beweglich": (False, "A1-7.5", "nur Inventar in Ferienunterkünften"),
 "mietsachen_beweglich_summe": ("entfaellt", None, None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.9", "Inventar in Ferienunterkünften bis 50.000 €"),
 "gefaelligkeit": (True, "A1-6.23", None),
 "deliktunfaehige_kinder": (True, "A1-6.24", None),
 "deliktunfaehige_erwachsene": (True, "A1-6.25", None),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "Wartezeit bis 1 Jahr, Wehr- und Freiwilligendienst"),
 "schluessel_privat": (True, "A1-6.22", "150 € Selbstbeteiligung"),
 "schluessel_beruflich": (True, "A1-6.22", None),
 "schluessel_summe": (30000, "A1-6.22", None),
 "internet": (True, "A1-6.20", None),
 "ehrenamt": (True, "A1-6.3", "nicht hoheitliche Ehrenämter"),
 "fremde_hunde_pferde": (True, "A1-6.12.2", None),
 "immobilie_selbstgenutzt": (True, "A1-6.5.1", None),
 "vermietung": (True, "A1-6.5.2", "Einliegerwohnung und 1 bis 2 Einheiten im Zwei- oder Dreifamilienhaus"),
 "photovoltaik": (True, "A1-6.5.4", None),
 "vermoegensschaeden": (10000000, "A1-6.19; Leistungsvergleich 076-108 (08.2026)", "pauschal in der Versicherungssumme"),
 "selbstbehalt": (0, "A1-5.4", "nur bei Vereinbarung; 150 € bei Schlüsseln"),
 "allmaehlichkeit": (True, "A1-6.8", None),
 "gewaesser": ("kleingebinde+tank", "A2-1.1", "Heizöltank bis 5.000 l"),
 "kfz_klein": (True, "A1-6.13", None),
 "fremde_kfz": (True, "A1-6.18.4", "europäisches Ausland, subsidiär"),
 "drohnen": (True, "A1-6.15", "mit Motor nur unter 250 g"),
 "wassersport": (True, "A1-6.16", "eigene Segelboote bis 15 m²"),
 "ausland": (5, "A1-6.18.1", "EU und EWR unbegrenzt"),
 "regress_angehoerige": (True, "A1-2.1.5?", "nur gegen mitversicherte Lebenspartner ausdrücklich geregelt"),
 "besserstellung_vorversicherer": (False, "A4-6?", "nur Regel bei unklarem Schadenzeitpunkt"),
 "innovationsklausel": (True, "A4-3", None),
 "mindeststandard_garantie": (True, "A4-1, A4-2", "GDV-Muster und Arbeitskreis (Stand 2015)"),
 "vorsorge": ("bis-deckungssumme", "A1-9", None),
 "fortsetzung_tod": (False, "A1-10", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
 "kuendigungsverzicht": (False, "B2-2", "beide Seiten können nach Versicherungsfall kündigen"),
 "transparenz_ein_werk": (True, None, None),
 "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
 "transparenz_verstaendlich": ("mittel", None, None),
}


# ---- Württembergische Privat-Haftpflicht Komfort (Formular 3047, Stand 06/2026) ----
WUEKO_SRC = dict(url="https://www.wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/haftpflicht/privat_haftpflichtversicherung/3047_AVB_PHV_Komfort.pdf",
                 dokument="Allgemeine Bedingungen Privat-Haftpflichtversicherung Komfort (AVB PHV Komfort 2026), Formular 3047", stand="2026-06-01", abgerufen="2026-12-15")
wue_komfort = dict(wue_kompakt)
wue_komfort.update({
 "forderungsausfall_mindestschaden": (2000, "A3-3.4", None),
 "mietsachen_beweglich": (True, "A1-6.6.3", None),
 "mietsachen_beweglich_summe": (500000, "A1-6.6.3", None),
 "deliktunfaehige_kinder": (True, "A1-2.1.3", "bis 500.000 €"),
 "deliktunfaehige_erwachsene": (True, "A1-2.1.10 (2)", "bis 500.000 €"),
 "schluessel_summe": (500000, "A1-6.21", None),
 "vermietung": (True, "A1-6.3.2 (3)", "bis 3 Eigentums- oder Ferienwohnungen im Inland"),
 "fremde_kfz": (True, "A1-6.23", "gemietete Fahrzeuge in Europa, subsidiär"),
 "wassersport": (True, "A1-6.12.1", "Segelboote bis 15 m², fremde Motorboote gelegentlich"),
 "ausland": (5, "A1-6.14", "Europa unbegrenzt"),
 "innovationsklausel": (True, "A1-6.27", "für fünf Jahre"),
 "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt (nur Sofort-Schutz als Differenzdeckung)"),
 "mindeststandard_garantie": (False, None, "im Bedingungswerk nicht geregelt"),
 "kuendigungsverzicht": (False, "C 2.2 (Gemeinsame Bestimmungen)", "beide Seiten können nach Versicherungsfall kündigen"),
 "deckungssumme": (20, "Produktseite wuerttembergische.de", "Personenschäden max. 15 Mio. € je Person"),
 "vermoegensschaeden": (20000000, "A1-6.15; Produktseite wuerttembergische.de", "pauschal in der Deckungssumme"),
 "fremde_hunde_pferde": (True, "A1-6.9.2", None),
})

# ---- Alte Leipziger Privathaftpflicht compact / classic / comfort (Deklarationsvergleich pp 703, 04.2025) ----
AL_SRC = dict(url="https://www.vermittlerportal.de/deklarationsvergleich-privathaftpflicht-pp703.pdf",
              dokument="Alte Leipziger Deklarationsvergleich Privathaftpflicht (pp 703, 04.2025)", stand="2025-04", abgerufen="2026-12-15")
ALU = "Deklarationsvergleich pp 703"
def al(stufe):
    i = ["compact", "classic", "comfort"].index(stufe)
    return {
     "deckungssumme": ([10, 30, 50][i], ALU, [None, "Personenschäden je Person max. 15 Mio. €", "50 oder 100 Mio. € wählbar, je Person max. 15 Mio. €"][i]),
     "forderungsausfall": (True, ALU, None),
     "forderungsausfall_mindestschaden": ([2500, 500, 0][i], ALU, None),
     "forderungsausfall_vorsatz": [(False, ALU + "?", "Gewaltopferschutz nicht ausgewiesen"), (True, ALU + "?", "Gewaltopferschutz bis 50.000 €"), (True, ALU + "?", "Gewaltopferschutz bis 350.000 €")][i],
     "mietsachen_beweglich": (True, ALU, "gemietete und geliehene Sachen"),
     "mietsachen_beweglich_summe": ([5000, 50000, 100000][i], ALU, None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", ALU, None),
     "gefaelligkeit": (True, ALU + "?", "Summe je Tarif noch prüfen"),
     "deliktunfaehige_kinder": (True, ALU + "?", "Summe je Tarif noch prüfen"),
     "deliktunfaehige_erwachsene": (True, ALU + "?", None),
     "kinder_ausbildung": ("erstausbildung", ALU, "Wartezeit und Work & Travel mitversichert, Freiwilligendienst nicht ausgewiesen"),
     "schluessel_privat": (True, ALU, None),
     "schluessel_beruflich": (True, ALU, None),
     "schluessel_summe": ([5000, 200000, 200000][i], ALU + ("?" if i == 2 else ""), "comfort ohne Summenangabe" if i == 2 else None),
     "internet": (True, ALU, None),
     "ehrenamt": (True, ALU, None),
     "fremde_hunde_pferde": (True, ALU, None),
     "immobilie_selbstgenutzt": (True, ALU, ["nur Inland", "Europa", "Europa"][i]),
     "vermietung": (True, ALU, ["Inland, max. 2 Wohnungen", "EU/EFTA/UK, 4 Wohnungen", "EU/EFTA/UK, 2 Wohngebäude, 4 Wohnungen"][i]),
     "photovoltaik": (True, ALU + "?", ["bis 10 kWp", "bis 25 kWp", None][i]),
     "vermoegensschaeden": ([10, 30, 50][i] * 1000000, ALU, "innerhalb der Deckungssumme"),
     "selbstbehalt": (O, None, None),
     "allmaehlichkeit": (True, ALU, None),
     "gewaesser": ("kleingebinde", ALU, "Heizöltank je Tarif noch prüfen"),
     "kfz_klein": (True, ALU, None),
     "fremde_kfz": (True, ALU, None),
     "drohnen": (True, ALU, "bis 5 kg"),
     "wassersport": (True, ALU, None),
     "ausland": ([2, 5, 7][i], ALU, "außerhalb Europas"),
     "regress_angehoerige": (True, ALU, None),
     "besserstellung_vorversicherer": (i > 0, ALU, "Vorversicherungs-Garantie" if i else "nicht enthalten"),
     "innovationsklausel": (True, ALU, None),
     "mindeststandard_garantie": (True, ALU, "GDV und Arbeitskreis"),
     "vorsorge": ("bis-deckungssumme" if i != 1 else "begrenzt", ALU, [None, "20 Mio. €", None][i]),
     "fortsetzung_tod": (True, ALU, "Nachversicherung ausscheidender Personen bis zur nächsten Hauptfälligkeit, mindestens 12 Monate"),
     "kuendigungsverzicht": (O, None, None),
     "transparenz_ein_werk": (O, None, None),
     "transparenz_uebersicht": (True, ALU, "Deklarationsvergleich der Tarife"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }


# ---- LVM Privat-Haftpflicht Komfort / Premium (AVB LVM-PHV, Stand 01/2026) ----
LVMP_SRC = dict(url="https://www.lvm.de/dam/jcr:96eba700-8e33-42c9-9a52-42aff8dab146/021-privathaftpflicht-h700a.2025-12-11-15-49-41.pdf",
                dokument="LVM Privat-Haftpflichtversicherung Premium, Vertragsgrundlagen (AVB LVM-PHV Premium, H700a)", stand="2026-01", abgerufen="2026-12-15")
LVMK_SRC = dict(url="https://www.lvm.de/cms/359eadcd-f978-4424-9dfc-e3aa06a987e0/021-privathaftpflicht-h700.pdf",
                dokument="LVM Privat-Haftpflichtversicherung Komfort, Vertragsgrundlagen (AVB LVM-PHV Komfort, H700)", stand="2026-01", abgerufen="2026-12-15")
def lvm(premium):
    return {
     "deckungssumme": (O, "A1-5.1", "steht im Versicherungsschein"),
     "forderungsausfall": (True, "A3-1; Produktseite lvm.de", "laut Produktseite im Premium enthalten (Bedingungen: durch besondere Vereinbarung)") if premium else (False, "A3", "nur für Mietsachschäden"),
     "forderungsausfall_mindestschaden": (0, "A3-1.3.4", "keine Mindestschadenhöhe") if premium else ("entfaellt", None, None),
     "forderungsausfall_vorsatz": (True, "A3-1.1.3", "Personenschäden durch vorsätzliche Körperverletzung bis 1 Mio. €") if premium else (False, None, "keine allgemeine Forderungsausfalldeckung"),
     "mietsachen_beweglich": (True, "A1-6.6.3", "Wertsachen und Einrichtung nur bis 1.000 €"),
     "mietsachen_beweglich_summe": (100000, "A1-6.6.3", None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1", None if premium else "Wohnräume und Inventar je bis 500.000 €"),
     "gefaelligkeit": (True, "A1-6.18", "bis 3.000 €" if premium else None),
     "deliktunfaehige_kinder": (True, "A1-6.19", "bis 3.000 €" if premium else None),
     "deliktunfaehige_erwachsene": (True, "A1-6.20", "Demenz; bis 3.000 €" if premium else "Demenz"),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "Überbrückung bis 12 Monate, Freiwilligendienste, längstens bis 30"),
     "schluessel_privat": (True, "A1-6.23", None),
     "schluessel_beruflich": (premium, "A1-6.23", None if premium else "nur ehrenamtliche Schlüssel"),
     "schluessel_summe": (500000 if premium else 100000, "A1-6.23", None),
     "internet": (True, "A1-6.16", None),
     "ehrenamt": (True, "A1-6.2", "ohne Vorstandstätigkeit"),
     "fremde_hunde_pferde": (True, "A1-6.9.2", None),
     "immobilie_selbstgenutzt": (True, "A1-6.3.1", None),
     "vermietung": (True, "A1-6.3.3, A1-6.3.4", "eine Wohnung im eigenen Haus und bis 3 Eigentumswohnungen"),
     "photovoltaik": (True, "A1-6.24.1", "inkl. Netzeinspeisung"),
     "vermoegensschaeden": (O, "A1-6.15", "kein Sublimit, bis zur Deckungssumme (steht im Versicherungsschein)"),
     "selbstbehalt": (0, "A1-5.4", "nur bei Vereinbarung"),
     "allmaehlichkeit": (True, "A1-6.31" if premium else "A1-6.30", None),
     "gewaesser": ("kleingebinde", "A2-1.1", "Kleingebinde bis 250 l, insgesamt 1.000 l; Öltank nicht geregelt"),
     "kfz_klein": (True, "A1-6.10.1", None),
     "fremde_kfz": (False, "A4-1.1.1" if not premium else None, "nur mit Zusatzbaustein" if not premium else "nicht ausdrücklich geregelt"),
     "drohnen": (True, "A1-6.11.1", "bis 5 kg" if premium else "bis 1 kg"),
     "wassersport": (True, "A1-6.12.1", None),
     "ausland": (2, "A1-6.14.1", "EWR, Schweiz und UK unbegrenzt"),
     "regress_angehoerige": (True, "A1-2.1.6", None),
     "besserstellung_vorversicherer": (True, "A1-6.38", "Wechselgarantie") if premium else (False, None, "im Bedingungswerk nicht geregelt"),
     "innovationsklausel": (False, None, "im Bedingungswerk nicht geregelt"),
     "mindeststandard_garantie": (True, "A1-6.32" if premium else "A1-6.31", "GDV-Musterbedingungen"),
     "vorsorge": ("bis-deckungssumme", "A1-9.2", None),
     "fortsetzung_tod": (False, "A1-10", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
     "kuendigungsverzicht": (False, "B2-2", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, None),
     "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

# ---- GEV Privathaftpflicht Top (AVB PHV 2025 Top, 03/25) ----
GEVT_SRC = dict(url="https://www.gev-versicherung.de/downloads/pdf/AB-PH-AVB-PHV-Top-2025.pdf",
                dokument="Allgemeine Versicherungsbedingungen für die Privathaftpflichtversicherung CarePlus Top (AVB PHV 2025 Top), AVB-PHV2025-Top-0325", stand="2025-03", abgerufen="2026-12-15")
gev_top = dict(gev_basis)
gev_top.update({
 "forderungsausfall_mindestschaden": (2000, "A3-3.1", None),
 "forderungsausfall_vorsatz": (True, "A3-1.2", None),
 "mietsachen_beweglich": (True, "A1-6.6.3", "ohne Schmuck und Bargeld"),
 "mietsachen_beweglich_summe": (50000, "A1-6.6.3", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6", None),
 "gefaelligkeit": (True, "A1-6.22.2", "bis 100.000 €"),
 "deliktunfaehige_kinder": (True, "A1-6.22.1", "bis 100.000 €"),
 "deliktunfaehige_erwachsene": (True, "A1-6.22.1", "bis 100.000 €"),
 "schluessel_summe": (100000, "A1-6.20.4", None),
 "vermietung": (True, "A1-6.3.4.3", "Eigentums- und Ferienwohnungen, nicht gewerblich"),
 "gewaesser": ("kleingebinde+tank", "A2-1.1, A2-2.1", "Heizöltank bis 10.000 l"),
 "wassersport": (True, "A1-6.12.1", "eigene Segelboote bis 20 m², Motor bis 11 kW"),
 "ausland": (3, "A1-6.14.1", "Europa unbegrenzt"),
 "besserstellung_vorversicherer": (False, "A1-6.23.3", "nur Vorleistung bei unklarer Zuständigkeit"),
 "mindeststandard_garantie": (True, "A1-6.23.1", "GDV-Musterbedingungen"),
})

# ---- Sparkassen DirektVersicherung HaftpflichtBasis (RBE-Privat PHV HB 20/SD, 10.2020) ----
SDV_SRC = dict(url="https://assets.ctfassets.net/4b9zk5bbf1ft/3lZ56guKMKsX3qhhjFsMt4/58e946379adb581ea3817aff06bf6eb7/Privathaftpflichtversicherung_Kundeninformation.pdf",
               dokument="Sparkassen DirektVersicherung: Kundeninformation Privathaftpflichtversicherung (AVB HaftpflichtBasis 2024, AVB HaftpflichtPlusProtect 2024)", stand="2024-06", abgerufen="2026-12-16")
def sdv(plus):
    ds = 50 if plus else 10
    return {
     "deckungssumme": (ds, "Produktseite sparkassen-direkt.de", None),
     "forderungsausfall": (True, "A3-1", None),
     "forderungsausfall_mindestschaden": (0, "A3", "keine Mindestschadenhöhe"),
     "forderungsausfall_vorsatz": (False, "A3-1.3", "bei Vorsatz nur vorsätzliche Körperverletzung versichert"),
     "mietsachen_beweglich": (True, "A1-6.29.2", None),
     "mietsachen_beweglich_summe": (50000 if plus else 10000, "A1-6.29.2", "100.000 € je Jahr" if plus else "20.000 € je Jahr"),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6", "inkl. Inventar der Reiseunterkunft"),
     "gefaelligkeit": (True, "A1-6.22", None),
     "deliktunfaehige_kinder": (True, "A1-6.23.1", "bis 50.000 € (100.000 € je Jahr)"),
     "deliktunfaehige_erwachsene": (True, "A1-6.23.2", "alle versicherten Personen"),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2", "Anschlussausbildung binnen 18 Monaten, Freiwilligendienste"),
     "schluessel_privat": (True, "A1-6.21", None),
     "schluessel_beruflich": (plus, "A1-6.21", "dienstliche Schlüssel" if plus else "nur private und ehrenamtliche Schlüssel"),
     "schluessel_summe": (ds * 1000000, "A1-6.21", "kein Sublimit, bis zur Deckungssumme"),
     "internet": (True, "A1-6.16", None),
     "ehrenamt": (True, "A1-6.2", None),
     "fremde_hunde_pferde": (True, "A1-6.9", None),
     "immobilie_selbstgenutzt": (True, "A1-6.3.1", None),
     "vermietung": (True, "A1-6.3.1 b", None),
     "photovoltaik": (True, "A1-6.20", "Nutzung erneuerbarer Energien"),
     "vermoegensschaeden": (ds * 1000000, "A1-6.15", "kein Sublimit, bis zur Deckungssumme"),
     "selbstbehalt": (0 if plus else 150, "Produktseite", None),
     "allmaehlichkeit": (True, "A1-6.18", None),
     "gewaesser": ("kleingebinde", "A2-1.1", "Kleingebinde, gesamt bis 2.500 l; kein Heizöltank"),
     "kfz_klein": (True, "A1-6.10", None),
     "fremde_kfz": (False, None, "im Bedingungswerk nicht geregelt"),
     "drohnen": (False, "A1-6.11.1", "nur Flugmodelle ohne Motor bis 5 kg"),
     "wassersport": (True, "A1-6.12", None),
     "ausland": (5, "A1-6.14.1", "Europa unbegrenzt"),
     "regress_angehoerige": (True, "A1-2", "Regress von Sozialversicherungsträgern, privaten Versicherern und Arbeitgebern"),
     "besserstellung_vorversicherer": (False, "A1-6.30" if plus else None, "nur Differenzdeckung" if plus else "im Bedingungswerk nicht geregelt"),
     "innovationsklausel": (False, None, "im Bedingungswerk nicht geregelt"),
     "mindeststandard_garantie": (True, "Leistungsversprechen", "Einhaltung der GDV-Musterbedingungen garantiert"),
     "vorsorge": ("bis-deckungssumme", "A1-9.1", "im Umfang des bestehenden Vertrags"),
     "fortsetzung_tod": (False, "A1-10", "bis zum nächsten Beitragsfälligkeitstermin"),
     "kuendigungsverzicht": (False, None, "Kündigung nach Versicherungsfall möglich"),
     "transparenz_ein_werk": (True, None, "eine Kundeninformation mit beiden Bedingungswerken"),
     "transparenz_uebersicht": (False, None, "nur kurze Tarifgegenüberstellung auf der Produktseite"),
     "transparenz_verstaendlich": ("gut", None, "persönliche Ansprache (Sie/wir)"),
    }


# ---- Neodigital PHV NEO S / NEO L (2025, V01) ----
NEOS_SRC = dict(url="https://neodigital.de/app/uploads/2025/06/PHV_NEO_S_2025_D01.pdf",
                dokument="Versicherungsbedingungen und Informationen zur Privathaftpflichtversicherung NEO S 2025 (V01)", stand="2025-06", abgerufen="2026-12-15")
NEOL_SRC = dict(url="https://neodigital.de/app/uploads/2025/06/PHV_NEO_L_2025_D01.pdf",
                dokument="Versicherungsbedingungen und Informationen zur Privathaftpflichtversicherung NEO L 2025 (V01)", stand="2025-06", abgerufen="2026-12-15")
def neo(l):
    nicht = (False, None, "im Bedingungswerk nicht geregelt")
    return {
     "deckungssumme": (O, "A1-5.1", "steht im Versicherungsschein"),
     "forderungsausfall": (False, "A3", "nur falls besonders vereinbart (Zusatzvereinbarung)"),
     "forderungsausfall_mindestschaden": ("entfaellt", None, None),
     "forderungsausfall_vorsatz": (False, "A3-1.2", "entfällt ohne Forderungsausfalldeckung"),
     "mietsachen_beweglich": (True, "A1-6.6-01NEO", "150 € Selbstbeteiligung") if l else (False, "A1-7.5", "geliehene und gemietete Sachen ausgeschlossen"),
     "mietsachen_beweglich_summe": (10000, "A1-6.6-01NEO", None) if l else ("entfaellt", None, None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6, A1-6.6-01NEO", None) if l else ("wohnraum", "A1-6.6", None),
     "gefaelligkeit": (True, "A1-20NEO-03", None) if l else (False, "A1-2.1.5", "nur Betreuung von Wohnung, Haus und Garten"),
     "deliktunfaehige_kinder": (True, "A1-2.1-06NEO", "bis 50.000 €") if l else nicht,
     "deliktunfaehige_erwachsene": (True, "A1-2.1-07NEO", "bis 50.000 €") if l else nicht,
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2, A1-2.1.2-01NEO", "Wartezeit bis 1 Jahr"),
     "schluessel_privat": (True, "A1-20NEO-06", None) if l else nicht,
     "schluessel_beruflich": (True, "A1-20NEO-06 Nr. 1 (3)", "vom Arbeitgeber/Dienstherrn überlassene Türschlüssel") if l else nicht,
     "schluessel_summe": (300000, "A1-20NEO-06 Nr. 5", None) if l else ("entfaellt", None, None),
     "internet": (True, "A1-6.16", None),
     "ehrenamt": (True, "A1-6.2", "nur nicht verantwortliche Tätigkeit"),
     "fremde_hunde_pferde": (True, "A1-6.9.2", None),
     "immobilie_selbstgenutzt": (True, "A1-6.3.1", None),
     "vermietung": (True, "A1-6.3.2-08NEO", "Wohnungen bis 30.000 € Jahresmietwert") if l else (False, "A1-6.3.2 (2)", "nur einzelne Wohnräume"),
     "photovoltaik": (True, "A1-6.3.2-05NEO", None) if l else nicht,
     "vermoegensschaeden": (O, "A1-6.15", "Summe steht im Versicherungsschein"),
     "selbstbehalt": (0, "A1-5.4", "nur bei Vereinbarung"),
     "allmaehlichkeit": (True, "A1-20NEO-07", None),
     "gewaesser": ("kleingebinde+tank", "A2-1.1-01NEO", "Heizöltank ohne Mengengrenze") if l else ("kleingebinde", "A2-1.1", "bis 100 l, insgesamt 500 l"),
     "kfz_klein": (True, "A1-6.10", None),
     "fremde_kfz": (True, "A1-7.14-01NEO", "Mallorca-Deckung im europäischen Ausland, subsidiär") if l else nicht,
     "drohnen": (True, "A1-6.11-01NEO", "mit Motor bis 250 g, auf Modellflugplätzen bis 5 kg") if l else (False, "A1-6.11", "nur nicht versicherungspflichtige Luftfahrzeuge"),
     "wassersport": (True, "A1-6.12.1", None),
     "ausland": (5, "A1-6.14", "EU unbegrenzt"),
     "regress_angehoerige": (True, "A1-7.3-01NEO", "nicht im Single-Tarif"),
     "besserstellung_vorversicherer": (False, "A1-20NEO-08", "nur Regel bei unklarem Schadenzeitpunkt"),
     "innovationsklausel": (True, "B4-10NEO", None),
     "mindeststandard_garantie": (True, "B4-8NEO, B4-9NEO?", "Wortlaut noch prüfen"),
     "vorsorge": ("begrenzt", "A1-9.2", "Betrag laut Versicherungsschein"),
     "fortsetzung_tod": (True, "A1-10", None),
     "kuendigungsverzicht": (False, "B2-2", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, None),
     "transparenz_uebersicht": (False, None, None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }


NEOM_SRC = dict(url="https://makler.neodigital.de/app/uploads/sites/2/2025/07/Bedingungen_PHV_NEO_M.pdf",
                dokument="Versicherungsbedingungen und Informationen zur Privathaftpflichtversicherung NEO M 2025 (V01)", stand="2025-07", abgerufen="2026-12-15")
neo_m = neo(True)
neo_m.update({
 "gefaelligkeit": (True, "A1-20NEO-02", "bis 10.000 €, 150 € SB"),
 "deliktunfaehige_erwachsene": (False, None, "nur minderjährige Kinder"),
 "schluessel_privat": (True, "A1-20NEO-09", None),
 "schluessel_beruflich": (False, "A1-20NEO-09 (4)", "berufliche Schlüssel ausgeschlossen"),
 "schluessel_summe": (300000, "A1-20NEO-09", None),
 "fremde_kfz": (False, "A1-7.14", "keine Mallorca-Deckung, im Bedingungswerk nicht geregelt"),
 "drohnen": (True, "A1-6.11-01NEO", "mit Motor bis 250 g, auf Modellflugplätzen bis 5 kg"),
})


# ---- DEVK Privathaftpflicht Basis / Komfort / Premium (Kundeninfo 41064, 05/2025) ----
DEVK_SRC = dict(url="https://medien.devk.de/assets/content/download/produkte/haftpflicht/devk-haftpflicht-kundeninfo-41064-2025-05.pdf?versionId=Ij7laGBNrekT7cvJyGk8bEe3M4rYBKWe",
                dokument="DEVK Kundeninformation zur Haftpflichtversicherung (41064, 05/2025) mit Produktübersicht Privathaftpflicht", stand="2025-05", abgerufen="2026-12-15")
DPU = "Produktübersicht"
def devk(stufe):
    i = ["basis", "komfort", "premium"].index(stufe)
    nv = (False, DPU, "nicht versichert")
    return {
     "deckungssumme": ([20, 50, 100][i], DPU, ["Personenschäden je Fall max. 10 Mio. €", "Personenschäden je Fall max. 10 Mio. €", "Personenschäden je Fall max. 15 Mio. €"][i]),
     "forderungsausfall": nv if i == 0 else (True, DPU, ["", "bis 5 Mio. €", "bis 10 Mio. €"][i]),
     "forderungsausfall_mindestschaden": ("entfaellt", None, None) if i == 0 else (1000, DPU, "1.000 € Selbstbehalt"),
     "forderungsausfall_vorsatz": (False, None, "keine Forderungsausfalldeckung") if i == 0 else (False, DPU + "?", "nur vorsätzliche Körperverletzung gedeckt, nicht vorsätzliche Sachbeschädigung"),
     "mietsachen_beweglich": nv if i == 0 else (True, DPU, None),
     "mietsachen_beweglich_summe": ("entfaellt", None, None) if i == 0 else ([0, 25000, 50000][i], DPU, None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", DPU, None),
     "gefaelligkeit": (True, DPU, ["bis 5.000 €", "bis 10.000 €", "bis 50.000 €"][i]),
     "deliktunfaehige_kinder": (True, "A1 Ziff. 11.11.1/11.11.4", ["bis 50.000 €", "bis 100.000 €", "bis 250.000 €"][i] + ", subsidiär"),
     "deliktunfaehige_erwachsene": (True, "A1 Ziff. 11.11.2/11.11.4", ["bis 50.000 €", "bis 100.000 €", "bis 250.000 €"][i] + ", geistig behinderte mitversicherte Personen, subsidiär"),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", DPU + "?", "Arbeitslosigkeit nach Ausbildung bis 1 Jahr, längstens bis 30"),
     "schluessel_privat": nv if i == 0 else (True, DPU, "150 € SB" if i == 1 else None),
     "schluessel_beruflich": nv if i == 0 else (True, DPU, None),
     "schluessel_summe": ("entfaellt", None, None) if i == 0 else ([0, 20000, 50000][i], DPU, None),
     "internet": (True, DPU, [None, "bis 1 Mio. €", "bis 2 Mio. €"][i]),
     "ehrenamt": (True, DPU, None),
     "fremde_hunde_pferde": (True, DPU, "subsidiär"),
     "immobilie_selbstgenutzt": (True, DPU, "Haus bis 4 Parteien"),
     "vermietung": (i > 0, DPU, ["nur gewerbliche Räume und Garagen", "1 Eigentumswohnung", "3 Eigentumswohnungen"][i]),
     "photovoltaik": nv if i == 0 else (True, DPU, "bis 50 kWp"),
     "vermoegensschaeden": ([1, 1, 2][i] * 1000000, DPU, None),
     "selbstbehalt": (0, DPU, "Selbstbehalt optional"),
     "allmaehlichkeit": (True, DPU, None),
     "gewaesser": ("kleingebinde+tank" if i == 2 else "kleingebinde", DPU, "Kleingebinde bis 50 l, insgesamt 500 l" + ("; Öltank bis 10.000 l" if i == 2 else "")),
     "kfz_klein": (True, DPU, None),
     "fremde_kfz": (False, "A1 Ziff. 12.8", "Mallorca-Police nur im Baustein Mobil Plus (sofern gesondert vereinbart)"),
     "drohnen": nv if i == 0 else (True, DPU, "bis 5 kg, EU"),
     "wassersport": (True, DPU, "Motorboote bis 15 PS"),
     "ausland": ([1, 2, 5][i], DPU, "EU, Schweiz und UK unbegrenzt"),
     "regress_angehoerige": (False, None, "nicht geregelt?"),
     "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt"),
     "innovationsklausel": (False, None, "im Bedingungswerk nicht geregelt"),
     "mindeststandard_garantie": (False, None, "im Bedingungswerk nicht geregelt"),
     "vorsorge": ("begrenzt", DPU, "5 Mio. € Personen- und Sachschäden, 1 Mio. € Vermögensschäden"),
     "fortsetzung_tod": (False, DPU, "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
     "kuendigungsverzicht": (False, None, "im Bedingungswerk nicht geregelt"),
     "transparenz_ein_werk": (True, None, "alle Tarife in einer Kundeninformation"),
     "transparenz_uebersicht": (True, DPU, None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

# ---- Gothaer Privat Kompakt Privathaftpflicht Premium (Dok. 216990, Teil B Stand 07/2023) ----
GOT_SRC = dict(url="https://www.gothaer.de/StreamingServlet/app/dvz/DocumentDownload/216990?scope=gothaer_scope",
               dokument="Gothaer Kundeninformationen und Versicherungsbedingungen Privat Kompakt Privathaftpflicht Premium (216990; Teil B produktbezogene Bedingungen 07/2023)", stand="2026-06", abgerufen="2026-12-15")
gothaer = {
 "deckungssumme": (100, "Produkttabelle barmeniagothaer.de/privathaftpflicht-versicherung", "max. 20 Mio. € je geschädigter Person"),
 "forderungsausfall": (True, "B1-6.22", "mit Spezial-Schadenersatz-Rechtsschutz bis 300.000 €"),
 "forderungsausfall_mindestschaden": (0, "B1-6.22?", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (True, "B1-6.22", None),
 "mietsachen_beweglich": (True, "B1-6.6.3", None),
 "mietsachen_beweglich_summe": (100000000, "B1-6.6.3", "kein Sublimit, bis zur Deckungssumme"),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "B1-6.6.1", None),
 "gefaelligkeit": (True, "B1-6.1.4", None),
 "deliktunfaehige_kinder": (True, "B1-6.1.2", None),
 "deliktunfaehige_erwachsene": (True, "B1-6.1.2?", None),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "B1-2.1.2", "Wartezeit bis 1 Jahr, Freiwilligendienst"),
 "schluessel_privat": (True, "B1-6.1.1", None),
 "schluessel_beruflich": (True, "B1-6.1.1", None),
 "schluessel_summe": (100000, "B1-6.1.1", None),
 "internet": (True, "B1-6.16", None),
 "ehrenamt": (True, "B1-6.2.1", "auch verantwortliche Vereinstätigkeit bis 100.000 €"),
 "fremde_hunde_pferde": (True, "B1-6.9.1 e, f", None),
 "immobilie_selbstgenutzt": (True, "B1-6.3.1", None),
 "vermietung": (True, "B1-6.3.2 b", "Wohnungen, Häuser, Garagen in Europa"),
 "photovoltaik": (True, "B1-6.3.2 g", "inkl. Einspeisung"),
 "vermoegensschaeden": (100000000, "B1-6.15", "kein Sublimit, bis zur Deckungssumme"),
 "selbstbehalt": (0, "B1-5.4", "nur bei Vereinbarung"),
 "allmaehlichkeit": (O, None, None),
 "gewaesser": ("kleingebinde+tank", "B2-1", "Heizöltank ohne Mengengrenze"),
 "kfz_klein": (True, "B1-6.10.1", None),
 "fremde_kfz": (True, "B1-6.10.2", None),
 "drohnen": (True, "B1-6.11.2", "bis 5 kg"),
 "wassersport": (True, "B1-6.12.1", None),
 "ausland": (99, "B1-6.14.1", "weltweit ohne zeitliche Begrenzung"),
 "regress_angehoerige": (True, "B1-2.1.3 a", None),
 "besserstellung_vorversicherer": (True, "Teil B Ziff. 16 Wechselgarantie", "Regulierung nach Bedingungen des direkten Vorvertrags"),
 "innovationsklausel": (True, "Garantie-Paket", "Innovationsklausel"),
 "mindeststandard_garantie": (True, "Garantie-Paket", "GDV-Musterbedingungen und Mindeststandards des Arbeitskreises Beratungsprozesse"),
 "vorsorge": ("bis-deckungssumme", "B3-9.1", "im Umfang des bestehenden Vertrags"),
 "fortsetzung_tod": (True, "B1-10", None),
 "kuendigungsverzicht": (False, "Teil A-8.3", "Kündigungsrecht nach Versicherungsfall bleibt"),
 "transparenz_ein_werk": (False, None, "Teil A und Teil B getrennt"),
 "transparenz_uebersicht": (True, "Teil B, Leistungsübersicht", None),
 "transparenz_verstaendlich": ("mittel", None, None),
}


# ---- Gothaer Privat Kompakt Klassik (216988) und Spar (216986), Teil B Stand 07/2023 ----
GOTK_SRC = dict(url="https://www.gothaer.de/StreamingServlet/app/dvz/DocumentDownload/216988?scope=gothaer_scope",
                dokument="Gothaer Kundeninformationen und Versicherungsbedingungen Privat Kompakt Privathaftpflicht Klassik (216988; Teil B 216978, 07/2023)", stand="2026-09", abgerufen="2026-12-16")
GOTS_SRC = dict(url="https://www.gothaer.de/StreamingServlet/app/dvz/DocumentDownload/216986?scope=gothaer_scope",
                dokument="Gothaer Kundeninformationen und Versicherungsbedingungen Privat Kompakt Privathaftpflicht Spar (216986; Teil B 216975, 07/2023)", stand="2026-09", abgerufen="2026-12-16")
gothaer_klassik = dict(gothaer)
gothaer_klassik.update({
 "besserstellung_vorversicherer": (False, None, "Wechselgarantie nur im Tarif Premium"),
 "mindeststandard_garantie": (True, "Garantie-Paket", "GDV-Musterbedingungen und Mindeststandards des Arbeitskreises Beratungsprozesse"),
 "forderungsausfall_mindestschaden": (1000, "B1-6.22", None),
 "mietsachen_beweglich_summe": (200000, "B1-6.6.3", None),
 "deliktunfaehige_kinder": (True, "B1-6.1.2", "Sach- und Vermögensschäden bis 1 Mio. €"),
 "deliktunfaehige_erwachsene": (True, "B1-6.1.2", "bis 1 Mio. €"),
 "ehrenamt": (True, "B1-6.2", "verantwortliche Vereinstätigkeit bis 10.000 €"),
 "drohnen": (True, "B1-6.11.2", "bis 5 kg"),
})
gothaer_spar = dict(gothaer)
gothaer_spar.update({
 "forderungsausfall": (False, None, "im Tarif Spar nicht enthalten (fehlt in der Leistungsübersicht)"),
 "forderungsausfall_mindestschaden": ("entfaellt", None, None),
 "forderungsausfall_vorsatz": ("entfaellt", None, None),
 "besserstellung_vorversicherer": (False, None, "Wechselgarantie nur im Tarif Premium"),
 "mindeststandard_garantie": (True, "Garantie-Paket", "GDV-Musterbedingungen"),
 "mietsachen_beweglich": (False, "B1-6.6", "nur Inventar in Ferienunterkünften"),
 "mietsachen_beweglich_summe": ("entfaellt", None, None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "B1-6.6", "bis 1 Mio. €, 250 € SB"),
 "gefaelligkeit": (True, "B1-6.1.4", "250 € SB"),
 "deliktunfaehige_kinder": (True, "B1-6.1.2", "bis 10.000 €, 250 € SB"),
 "deliktunfaehige_erwachsene": (True, "B1-6.1.2", "bis 10.000 €"),
 "schluessel_beruflich": (False, "B1-6.1.1", "nur private Schlüssel"),
 "schluessel_summe": (50000, "B1-6.1.1", "250 € SB"),
 "vermietung": (False, "B1-6.3.2", "nur einzelne Wohnräume in Deutschland"),
 "selbstbehalt": (250, None, "250 € bei Schlüsseln, Gefälligkeit, Mietsachen u. a."),
 "gewaesser": ("kleingebinde", "B2-1", "Öltank nicht geregelt"),
 "fremde_kfz": (False, None, "im Bedingungswerk nicht geregelt"),
 "drohnen": (True, "B1-6.11.2", "bis 250 g"),
 "ausland": (1, "B1-6.14", None),
 "ehrenamt": (True, "B1-6.2", None),
})



# ---- WGV Privathaftpflicht BASIS/OPTIMAL/PLUS, AHB Privat 2024 (4000-1002.0626) ----
WGV_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/php_dienst.pdf",
               dokument="WGV Vertragsunterlagen Privat- und Diensthaftpflicht, AHB Privat 2024 (4000-1002.0626); Summen aus Infobroschüre Haftpflicht (wgv.de/docs/infobrochuere/haftpflicht.pdf)", stand="2026-06", abgerufen="2026-12-16")
def wgv(stufe):
    b = stufe == "basis"; p = stufe == "plus"
    ds = {"basis": 50, "optimal": 75, "plus": 100}[stufe]
    dse = ds * 1000000
    nb = "nur Tarife OPTIMAL und PLUS"
    return {
 "deckungssumme": (ds, "Infobroschüre S. 6", "max. 15 Mio. € je verletzter Person"),
 "forderungsausfall": (True, "A.3.1", "alle Tarife" + ("" if b else "; auch reine Vermögensschäden")),
 "forderungsausfall_mindestschaden": (0, "A.3.3.1", "kein Mindestschaden"),
 "forderungsausfall_vorsatz": (True, "A.3.1.2", None),
 "mietsachen_beweglich": (False, "A.1.6.13.3", nb) if b else (True, "A.1.6.13.3", None),
 "mietsachen_beweglich_summe": ("entfaellt", None, None) if b else (dse, "A.1.6.13.3", "kein Sublimit, bis zur Deckungssumme"),
 "mietsachen_immobilie": ("wohnraum", "A.1.6.13.1", "Inventar in Ferienunterkünften " + nb) if b else ("wohnraum+urlaub-inventar", "A.1.6.13.1-2", None),
 "gefaelligkeit": (True, "A.1.6.4", None),
 "deliktunfaehige_kinder": (True, "A.1.6.5", "bis 20.000 €" if b else None),
 "deliktunfaehige_erwachsene": (True, "A.1.6.5", "bis 20.000 €" if b else None),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A.1.2.1.2", "inkl. Zweitausbildung, Wehrdienst/FSJ, Work & Travel"),
 "schluessel_privat": (False, "A.1.6.24", nb) if b else (True, "A.1.6.24", None),
 "schluessel_beruflich": (False, "A.1.6.24", nb) if b else (True, "A.1.6.24", None),
 "schluessel_summe": ("entfaellt", None, None) if b else ((dse, "A.1.6.24", "kein Sublimit; Folgeschäden bis 100.000 €") if p else (dse, "A.1.6.24", "kein Sublimit; Folgeschäden nicht versichert")),
 "internet": (True, "A.1.6.20", None),
 "ehrenamt": (True, "A.1.6.2", None),
 "fremde_hunde_pferde": (True, "A.1.6.16.2", None),
 "immobilie_selbstgenutzt": (True, "A.1.6.10.1", None),
 "vermietung": (False, "A.1.6.10.2", nb + "; Ferienwohnungen in allen Tarifen") if b else (True, "A.1.6.10.2", "Einliegerwohnung, einzelne Räume, Ferienwohnungen"),
 "photovoltaik": (True, "A.1.6.10.1", "bis 10 kWp" if b else None),
 "vermoegensschaeden": (dse, "A.1.6.19", "kein Sublimit, bis zur Deckungssumme"),
 "selbstbehalt": (0, "A.1.5.4", "nur falls vereinbart"),
 "allmaehlichkeit": (True, "A.1.6.12", None),
 "gewaesser": ("kleingebinde+tank", "A.2.1.1.1", "Heizöltank bis 5.000 l" if b else "Heizöltank ohne Mengengrenze"),
 "kfz_klein": (True, "A.1.6.17.1.1", None),
 "fremde_kfz": (False, "A.1.6.17.1.4", nb) if b else (True, "A.1.6.17.1.4", "Mallorca-Deckung"),
 "drohnen": (True, "A.1.6.17.2.1", "nur bis 250 g" if b else "bis 5 kg"),
 "wassersport": (True, "A.1.6.17.3.1", None if b else "auch eigene Segelboote bis 25 m²"),
 "ausland": ({"basis": 3, "optimal": 5, "plus": 99}[stufe], "A.1.6.18", "Europa unbegrenzt" + ("" if not p else ", weltweit unbegrenzt")),
 "regress_angehoerige": (False, "A.1.7.3", "im Bedingungswerk nicht geregelt"),
 "besserstellung_vorversicherer": (True, "A.1.6.29", "Best-Leistungs-Garantie") if p else (False, "A.1.6.29", "nur Tarif PLUS"),
 "innovationsklausel": (True, "A.1.6.28", "Leistungs-Update, 5 Jahre ab Vertragsbeginn") if p else (False, "A.1.6.28", "nur Tarif PLUS"),
 "mindeststandard_garantie": (False, None, "im Bedingungswerk nicht geregelt"),
 "vorsorge": ("bis-deckungssumme", "A.1.9.1", "im Umfang des bestehenden Vertrags"),
 "fortsetzung_tod": (False, "A.1.10", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
 "kuendigungsverzicht": (False, "B.2.2.1", "Kündigungsrecht nach Versicherungsfall bleibt"),
 "transparenz_ein_werk": (True, None, "AHB Privat in einem Werk, Tarifunterschiede je Ziffer"),
 "transparenz_uebersicht": (True, "Infobroschüre S. 6–7", "Leistungsübersicht in der Infobroschüre"),
 "transparenz_verstaendlich": ("mittel", None, None),
    }


# ---- Mecklenburgische Privat-Haftpflicht (BB PHV 09/24, Mecklenburgische AHB 2024), Grunddeckung ohne Zusatzbausteine ----
MECK_SRC = dict(url="https://www.mecklenburgische.de/pdfs/produkte/vertragsinformationen/haftpflichtversicherung_vertragsinformationen.pdf",
                dokument="Mecklenburgische Vertragsinformationen Haftpflichtversicherung: Besondere Bedingungen und Risikobeschreibungen Privat-Haftpflichtversicherung 09/24, Mecklenburgische AHB 2024", stand="2024-09", abgerufen="2026-12-16")
ZB = "nur mit Zusatzbaustein"
meck = {
 "deckungssumme": (O, None, "steht im Versicherungsschein"),
 "forderungsausfall": (False, "Zusatzbaustein Eigenschäden 1", ZB + " Eigenschäden"),
 "forderungsausfall_mindestschaden": ("entfaellt", None, None),
 "forderungsausfall_vorsatz": ("entfaellt", None, None),
 "mietsachen_beweglich": (True, "Ziff. 9.1", "Abhandenkommen bis 500 €"),
 "mietsachen_beweglich_summe": (50000, "Ziff. 9", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "Ziff. 5.3.1", "Inventar in Ferienunterkünften bis 6 Monate"),
 "gefaelligkeit": (True, "Ziff. 7.1", None),
 "deliktunfaehige_kinder": (True, "Ziff. 2.2.2", "bis 100.000 €"),
 "deliktunfaehige_erwachsene": (True, "Ziff. 2.9", "bis 100.000 €"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "Ziff. 2.3", "Wartezeit bis 18 Monate, Freiwilligendienste, 6 Monate Nachversicherung"),
 "schluessel_privat": (True, "Ziff. 5.5", "unverschuldeter Verlust bis 2.500 €"),
 "schluessel_beruflich": (True, "Ziff. 4.7", None),
 "schluessel_summe": (100000, "Ziff. 4.7, 5.5", None),
 "internet": (True, "Ziff. 15", None),
 "ehrenamt": (True, "Ziff. 4.4", None),
 "fremde_hunde_pferde": (True, "Ziff. 12.2", None),
 "immobilie_selbstgenutzt": (True, "Ziff. 5.1.1", "Inland"),
 "vermietung": (True, "Ziff. 5.1.2", "einzelne Räume, Einliegerwohnung, Garagen"),
 "photovoltaik": (True, "Ziff. 5.1.2", "bis 30 kWp, inkl. Einspeisung"),
 "vermoegensschaeden": (O, "BB Vermögensschäden Ziff. 1", "im Rahmen der Versicherungssumme, Höhe steht im Versicherungsschein"),
 "selbstbehalt": (0, None, "keine Selbstbeteiligung in den Bedingungen"),
 "allmaehlichkeit": (True, "Ziff. 5.4", None),
 "gewaesser": ("kleingebinde", "Ziff. 18.1", "Kleingebinde bis 50 l/kg; Heizöltank nur mit Zusatzbedingung Anlagenrisiko"),
 "kfz_klein": (True, "Ziff. 13.2.1", None),
 "fremde_kfz": (False, "Zusatzbaustein Kraftfahrzeuge 3", ZB + " Kraftfahrzeuge"),
 "drohnen": (False, "Ziff. 13.2.2", "Drohnen mit Motor bis 2 kg nur falls besonders vereinbart"),
 "wassersport": (True, "Ziff. 13.2.3", "eigene Segelboote bis 15 m²"),
 "ausland": (5, "Ziff. 14.1", None),
 "regress_angehoerige": (True, "Ziff. 2 (Ausschluss Ansprüche untereinander)", "Regress von Sozialversicherungsträgern und Arbeitgebern mitversichert"),
 "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt"),
 "innovationsklausel": (False, None, "im Bedingungswerk nicht geregelt"),
 "mindeststandard_garantie": (False, None, "im Bedingungswerk nicht geregelt"),
 "vorsorge": ("bis-deckungssumme", "Ziff. 20", None),
 "fortsetzung_tod": (True, "Ziff. 21", None),
 "kuendigungsverzicht": (False, None, "im Bedingungswerk nicht geregelt"),
 "transparenz_ein_werk": (False, None, "Grunddeckung und Zusatzbausteine in getrennten Teilen"),
 "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
 "transparenz_verstaendlich": ("mittel", None, None),
}

gothaer_klassik.update({"deckungssumme": (O, None, "steht im Versicherungsschein"), "vermoegensschaeden": (O, "B1-6.15", "kein Sublimit, bis zur Deckungssumme")})
gothaer_spar.update({"deckungssumme": (10, "Produkttabelle barmeniagothaer.de/privathaftpflicht-versicherung", None), "vermoegensschaeden": (10000000, "B1-6.15", "kein Sublimit, bis zur Deckungssumme")})
GOTB_SRC = dict(url="https://www.gothaer.de/StreamingServlet/app/dvz/DocumentDownload/216987?scope=gothaer_scope",
                dokument="Gothaer Kundeninformationen und Versicherungsbedingungen Privat Kompakt Privathaftpflicht Basis (216987; Teil B Stand 07/2023); Deckungssumme laut Produkttabelle barmeniagothaer.de", stand="2026-09", abgerufen="2026-12-16")
gothaer_basis = dict(gothaer_klassik)
gothaer_basis.update({
 "deckungssumme": (20, "Produkttabelle barmeniagothaer.de/privathaftpflicht-versicherung", None),
 "vermoegensschaeden": (20000000, "B1-6.15", "kein Sublimit, bis zur Deckungssumme"),
 "forderungsausfall_mindestschaden": (2000, "B1-6.22", None),
 "mietsachen_beweglich": (False, "B1-6.6", "nur Inventar in Ferienunterkünften"),
 "mietsachen_beweglich_summe": ("entfaellt", None, None),
 "deliktunfaehige_kinder": (True, "B1-6.1.2", "bis 100.000 €"),
 "deliktunfaehige_erwachsene": (True, "B1-6.1.2", "bis 100.000 €"),
 "schluessel_summe": (50000, "B1-6.1.1", "berufliche Schlüssel bis 10.000 €"),
 "ehrenamt": (True, "B1-6.2.1", None),
 "gewaesser": ("kleingebinde", "B2-1.1", "Heizöltank nicht in der Leistungsübersicht"),
 "fremde_kfz": (False, None, "Mallorca-Deckung nicht in der Leistungsübersicht"),
 "drohnen": (True, "B1-6.11.2", "bis 5 kg"),
 "ausland": (99, "B1-6.14.1", "weltweit ohne zeitliche Begrenzung"),
 "vermietung": (True, "B1-6.3.2 b", "Einliegerwohnung, einzelne Räume, Ferienwohnungen in Deutschland"),
})


# ---- Haftpflichtkasse: gemeinsame Abschnitte A2 (Gewässer) und A3 (Forderungsausfall), Tarife Einfach Besser (A4) und Komplett (A5) ----
hk_gut.update({
 "forderungsausfall": (True, "A3-1", "gilt für alle Tarife"),
 "forderungsausfall_mindestschaden": (0, "A3-3.1", "kein Mindestschaden"),
 "forderungsausfall_vorsatz": (True, "A3-1.2", None),
 "mietsachen_beweglich": (False, "A1-6.6.2", "nur Einrichtung in Ferienunterkünften"),
 "mietsachen_beweglich_summe": ("entfaellt", None, None),
 "vermoegensschaeden": (O, "A1-6.23", "kein Sublimit, bis zur Versicherungssumme (steht im Versicherungsschein)"),
 "gewaesser": ("kleingebinde+tank", "A2-1.1", "Heizöltank bis 3 Mio. €"),
})
def hk(stufe):
    k = dict(hk_gut)
    P = "A4" if stufe == "besser" else "A5"
    kp = stufe == "komplett"
    vs = "bis zur Versicherungssumme (steht im Versicherungsschein)"
    k.update({
 "mietsachen_beweglich": (True, P + "-6.6.3", None),
 "mietsachen_beweglich_summe": (O, P + "-6.6.3", vs) if kp else (500000, P + "-6.6.3", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", P + "-6.6.1, " + P + "-6.6.2", None if kp else "Inventar Ferienunterkunft bis 500.000 €"),
 "gefaelligkeit": (True, P + "-6.22", None),
 "deliktunfaehige_kinder": (True, P + "-6.21", None if kp else "Sach- und Vermögensschäden bis 500.000 €"),
 "deliktunfaehige_erwachsene": (True, P + "-6.21", "alle mitversicherten Personen" + ("" if kp else ", bis 500.000 €")),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", P + "-2.1.2", "Wartezeit bis ein Jahr"),
 "schluessel_privat": (True, P + "-6.23.1", None),
 "schluessel_beruflich": (True, P + "-6.23.2", None),
 "schluessel_summe": (O, P + "-6.23", vs + "; Folgeschäden privat bis 5.000 €") if kp else (500000, P + "-6.23", "privat und beruflich"),
 "internet": (True, P + "-6.26", None),
 "fremde_hunde_pferde": (True, P + "-6.9", None),
 "immobilie_selbstgenutzt": (True, P + "-6.3.1", None),
 "vermietung": (True, P + "-6.3.2", None),
 "photovoltaik": (True, P + "-6.3.2", None),
 "vermoegensschaeden": (O, P + "-6.25", "kein Sublimit, " + vs),
 "selbstbehalt": (0, P + "-5.3", "nur wenn vereinbart"),
 "gewaesser": ("kleingebinde+tank", "A2-1.1", "Heizöltank bis zur Versicherungssumme" if kp else "Heizöltank bis 3 Mio. €"),
 "kfz_klein": (True, P + "-6.10", None),
 "fremde_kfz": (True, P + "-6.11.1", "Mallorca-Deckung"),
 "drohnen": (True, P + "-6.12", "bis 5 kg"),
 "wassersport": (True, P + "-6.13", None),
 "ausland": (99 if kp else 5, P + "-6.24", "außerhalb Europas ohne zeitliche Begrenzung" if kp else "Europa unbegrenzt"),
 "regress_angehoerige": (True, P + "-2.1.5", None),
 "besserstellung_vorversicherer": (True, P + "-6.31", "Besitzstandsgarantie; zusätzlich Best-Leistungs-Garantie " + P + "-6.30"),
 "vorsorge": ("bis-deckungssumme", P + "-9.2", None) if kp else ("begrenzt", P + "-9.2", "bis 10 Mio. € bis zur Einigung"),
 "fortsetzung_tod": (True, P + "-10", None),
    })
    return k


# ---- InterRisk Privathaftpflicht XXL (B682, Datei 06.26) ----
IRX_SRC = dict(url="https://www.interrisk.de/wMedia/docs/haftpflicht-downloads/privathaftpflicht/versicherungsbedingungen/B682_pdf-06.26.2.pdf",
               dokument="Bedingungen zur Privathaftpflichtversicherung XXL (B682), mit AHB B62; Leistungsüberblick PH 09.26", stand="2026-06-01", abgerufen="2026-12-16")
interrisk_xxl = dict(interrisk_xl)
interrisk_xxl.update({
 "forderungsausfall": (True, "§ 14 Nr. 1", None),
 "forderungsausfall_mindestschaden": (0, "§ 14", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (True, "§ 14 Nr. 2.2 a", None),
 "mietsachen_beweglich": (True, "§ 9 Nr. 1", "gemietete, geleaste, gepachtete oder geliehene Sachen"),
 "mietsachen_beweglich_summe": (50000000, "§ 9", "kein Sublimit, bis zur Deckungssumme"),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "§ 9 Nr. 1", None),
 "gefaelligkeit": (True, "§ 12 Nr. 1.1 b", None),
 "deliktunfaehige_kinder": (True, "§ 12 Nr. 1.1 a", "auf Wunsch, ohne Sublimit"),
 "deliktunfaehige_erwachsene": (True, "§ 12 Nr. 1.1 a", "z. B. Demenz, ohne Sublimit"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "§ 2 Nr. 1.1 d", "bis Abschluss der Berufsausbildung, Freiwilligendienst"),
 "schluessel_privat": (True, "§ 10 Nr. 1", None),
 "schluessel_beruflich": (True, "§ 10 Nr. 1", "auch dienstlich, amtlich, ehrenamtlich"),
 "schluessel_summe": (50000000, "§ 10", "kein Sublimit, bis zur Deckungssumme"),
 "vermoegensschaeden": (50000000, "§ 11 Nr. 1", "kein Sublimit, bis zur Deckungssumme"),
 "gewaesser": ("kleingebinde+tank", "§ 8 Nr. 1.1", "Behältnisse bis 100 l, Heizöl-/Flüssiggastank ohne Mengengrenze"),
 "fremde_kfz": (True, "§ 5 Nr. 2", "Mallorca-Deckung"),
 "drohnen": (True, "§ 5 Nr. 1 e", "mit Motor bis 5 kg"),
 "wassersport": (True, "§ 5 Nr. 1 c", "eigene Segelboote bis 25 m²"),
 "ausland": (99, "Erläuterungen zu § 1", "ohne zeitliche Begrenzung"),
})

GEVS_SRC = dict(url="https://www.gev-versicherung.de/downloads/pdf/AB-PH-AVB-PHV-Smart-2025.pdf",
                dokument="Allgemeine Versicherungsbedingungen für die Privathaftpflichtversicherung CarePlus Smart (AVB PHV 2025 Smart)", stand="2025-03", abgerufen="2026-12-16")
GEVM_SRC = dict(url="https://www.gev-versicherung.de/downloads/pdf/AB-PH-AVB-PHV-Max-2025.pdf",
                dokument="Allgemeine Versicherungsbedingungen für die Privathaftpflichtversicherung CarePlus Max (AVB PHV 2025 Max)", stand="2025-03", abgerufen="2026-12-16")
GEV_KD = (False, "B2-2", "beide Seiten können nach Versicherungsfall kündigen")
gev_smart = dict(gev_basis)
gev_smart.update({
 "forderungsausfall_mindestschaden": (5000, "A3-3.1", None),
 "forderungsausfall_vorsatz": (False, "A3-1.2", None),
 "mietsachen_immobilie": ("wohnraum", "A1-6.6.1", "Inventar in Ferienunterkünften nicht geregelt"),
 "gefaelligkeit": (True, "A1-6.21.1", "bis 10.000 €"),
 "deliktunfaehige_kinder": (False, None, "im Bedingungswerk nicht geregelt"),
 "deliktunfaehige_erwachsene": (False, None, "im Bedingungswerk nicht geregelt"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "Wartezeit/Arbeitslosigkeit bis 1 Jahr, Wehr- und Freiwilligendienst"),
 "schluessel_beruflich": (True, "A1-6.20.1", None),
 "schluessel_summe": (20000, "A1-6.20.4", None),
 "vermietung": (True, "A1-6.3.4.2", "bis 3 einzelne Wohnräume, keine ganzen Wohnungen"),
 "photovoltaik": (True, "A1-6.3.4.6", "inklusive Netzeinspeisung"),
 "vermoegensschaeden": (O, "A1-6.15", "kein Sublimit, bis zur Deckungssumme (steht im Versicherungsschein)"),
 "gewaesser": ("kleingebinde+tank", "A2-1.1, A2-2.1", "Kleingebinde bis 50 l, gesamt 500 l; Heizöltank bis 5.000 l"),
 "drohnen": (True, "A1-6.11.1", "mit Motor nur bis 250 g"),
 "wassersport": (True, "A1-6.12.1", "ohne Motor und Segel, Surf- und Kitebretter"),
 "ausland": (1, "A1-6.14", "Europa bis 3 Jahre, sonst bis 1 Jahr"),
 "besserstellung_vorversicherer": (False, "A1-6.22.3", "nur Vorleistung bei unklarer Zuständigkeit"),
 "innovationsklausel": (True, "A1-6.22.2", None),
 "mindeststandard_garantie": (True, "A1-6.22.1", "GDV-Muster 05/2024"),
 "fortsetzung_tod": (False, "A1-10.1", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
 "kuendigungsverzicht": GEV_KD,
})
gev_top["kuendigungsverzicht"] = GEV_KD
gev_top["vermoegensschaeden"] = (O, "A1-6.15", "kein Sublimit, bis zur Deckungssumme (steht im Versicherungsschein)")
gev_max = dict(gev)
gev_max.update({
 "forderungsausfall": (True, "A3", None),
 "forderungsausfall_mindestschaden": (0, "A3-3", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (True, "A3-1.2", "auch bei vorsätzlichem Handeln des Schädigers"),
 "mietsachen_beweglich": (True, "A1-6.6.3", None),
 "mietsachen_beweglich_summe": (200000, "A1-6.6.3", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1, A1-6.6.3", None),
 "gefaelligkeit": (True, "A1-6.22.3", None),
 "deliktunfaehige_kinder": (True, "A1-6.22.2", "§ 828 BGB, subsidiär"),
 "deliktunfaehige_erwachsene": (True, "A1-6.22.2", "§ 827 BGB, subsidiär"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "Wartezeit/Arbeitslosigkeit bis 2 Jahre, Wehr- und Freiwilligendienst"),
 "schluessel_privat": (True, "A1-6.20.1", None),
 "schluessel_beruflich": (True, "A1-6.20.1", "auch Dienst-Kfz-Schlüssel"),
 "schluessel_summe": (O, "A1-6.20", "kein Sublimit, bis zur Deckungssumme (steht im Versicherungsschein)"),
 "vermietung": (True, "A1-6.3.4.2, A1-6.3.4.3", "bis 6 Wohnräume, Eigentums- und Ferienwohnungen"),
 "photovoltaik": (True, "A1-6.3.4.6", None),
 "vermoegensschaeden": (O, "A1-6.15", "kein Sublimit, bis zur Deckungssumme (steht im Versicherungsschein)"),
 "gewaesser": ("kleingebinde+tank", "A2-1.1, A2-2.1", "Kleingebinde bis 100 l, gesamt 1.000 l; Heizöltank ohne Grenze"),
 "fremde_kfz": (True, "A1-6.14.3", "Europa, subsidiär"),
 "drohnen": (True, "A1-6.11.1", "mit Motor bis 5 kg"),
 "wassersport": (True, "A1-6.12.1", "Segelboote bis 25 m², Motorboote bis 15 PS"),
 "ausland": (5, "A1-6.14.1", "Europa unbegrenzt"),
 "regress_angehoerige": (True, "A1-2.5.3", None),
 "besserstellung_vorversicherer": (False, "A1-6.23.3, A1-6.23.5", "nur Summen-/Bedingungsdifferenzdeckung bis 12 Monate und Vorleistung"),
 "innovationsklausel": (True, "A1-6.23.2", None),
 "mindeststandard_garantie": (True, "A1-6.23.1", "GDV-Muster 05/2024"),
 "vorsorge": ("bis-deckungssumme", "A1-9.2", None),
 "fortsetzung_tod": (False, "A1-10.1", "bis zur nächsten Hauptfälligkeit, mindestens 6 Monate (kein volles Jahr)"),
 "kuendigungsverzicht": GEV_KD,
})

UNIA_SRC = dict(url="https://www.universa.de/site/assets/files/113015/shb-994_09_26.pdf",
                dokument="Allgemeine Versicherungsbedingungen für die Privat-Haftpflichtversicherung, Tarif PHV FLEXXprotect allround (SHB-996, im Sammelwerk SHB 994 09.26)", stand="2024-06", abgerufen="2026-12-16")
UNIB_SRC = dict(url="https://www.universa.de/site/assets/files/113015/shb-994_09_26.pdf",
                dokument="Allgemeine Versicherungsbedingungen für die Privat-Haftpflichtversicherung, Tarif PHV FLEXXprotect best (SHB-997, im Sammelwerk SHB 994 09.26)", stand="2024-06", abgerufen="2026-12-16")
UNI_DS = (20, "Leistungsvergleich 076-108 (08.2026)", "20 oder 50 Mio. € wählbar; Personenschäden max. 15 Mio. € je Person")
universa_allround = dict(universa_easy)
universa_allround.update({
 "deckungssumme": UNI_DS,
 "mietsachen_beweglich": (True, "A1-6.29", "Schmuck, Wertsachen, Fahrzeuge ausgeschlossen"),
 "mietsachen_beweglich_summe": (10000, "A1-6.29.3", None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.9", "Inventar in Ferienunterkünften bis 100.000 €"),
 "schluessel_summe": (50000, "A1-6.22.5", None),
 "vermoegensschaeden": (20000000, "A1-6.19; Leistungsvergleich 076-108 (08.2026)", "pauschal in der Versicherungssumme"),
 "drohnen": (True, "A1-6.15.1", "mit Motor unter 2 kg, ohne Motor bis 5 kg"),
})
universa_best = dict(universa_allround)
universa_best.update({
 "forderungsausfall_vorsatz": (True, "A1-6.35", "Opferschutz bei vorsätzlichen Taten bis 50.000 €"),
 "mietsachen_beweglich_summe": (20000000, "A1-6.29", "kein Sublimit, bis zur Deckungssumme"),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.9", "Inventar in Ferienunterkünften ohne Sublimit"),
 "schluessel_summe": (20000000, "A1-6.22", "kein Sublimit, bis zur Deckungssumme; 150 € Selbstbeteiligung"),
 "drohnen": (True, "A1-6.15.1", "mit Motor unter 5 kg"),
 "besserstellung_vorversicherer": (True, "A4-7", "Besitzstandsgarantie; zusätzlich Best-Leistungs-Garantie A4-10"),
})

# ---- Deckungssummen aus Produktseiten/Leistungsübersichten (16.12.2026) ----
NEO_LU = "Leistungsübersicht PHV 2025 (PHV_NEO_2025_V02), neodigital.de"
_neo_ds = {"s": 10, "m": 30, "l": 50}
def _neo_fix(k, t):
    ds = _neo_ds[t]
    k["deckungssumme"] = (ds, NEO_LU, "pauschal Personen-, Sach- und Vermögensschäden" + ("" if t == "s" else "; je Person max. 15 Mio. €"))
    k["vermoegensschaeden"] = (ds * 1000000, NEO_LU, "eigene Summe für Vermögensschäden")
    return k
neo_s_k = _neo_fix(neo(False), "s")
neo_l_k = _neo_fix(neo(True), "l")
_neo_fix(neo_m, "m")

GEV_LU = "Broschüre Privathaftpflicht 03/2025 (PHV-2025-Direkt), gev-versicherung.de"
for _k in (gev_smart, gev_top, gev_max):
    _k["deckungssumme"] = (10, GEV_LU, "wählbar 10, 20, 50 oder 100 Mio. € (kleinste Stufe eingetragen)")
    _k["vermoegensschaeden"] = (10000000, "A1-6.15", "kein Sublimit, bis zur gewählten Deckungssumme (wählbar bis 100 Mio. €)")
gev_max["schluessel_summe"] = (10000000, "A1-6.20", "kein Sublimit, bis zur gewählten Deckungssumme (wählbar bis 100 Mio. €)")

HK_WEB = "Produktseite haftpflichtkasse.de/versicherungen/privatkunden/privathaftpflicht"
hk_gut["deckungssumme"] = (25, HK_WEB + "/Einfach-Gut/", "pauschal Personen-, Sach- und Vermögensschäden")
hk_gut["vermoegensschaeden"] = (25000000, "A1-6.23", "kein Sublimit, bis zur Versicherungssumme")
hk_besser = hk("besser")
hk_besser["deckungssumme"] = (50, HK_WEB + "/Einfach-Besser/", "pauschal Personen-, Sach- und Vermögensschäden")
hk_besser["vermoegensschaeden"] = (50000000, "A4-6.25", "kein Sublimit, bis zur Versicherungssumme")
hk_komplett = hk("komplett")
hk_komplett["deckungssumme"] = (70, HK_WEB + "/Einfach-Komplett/", "pauschal Personen-, Sach- und Vermögensschäden")
for _c, _f in (("vermoegensschaeden", "A5-6.25"), ("mietsachen_beweglich_summe", "A5-6.6.3"), ("schluessel_summe", "A5-6.23")):
    hk_komplett[_c] = (70000000, _f, "kein Sublimit, bis zur Versicherungssumme" + ("; Folgeschäden privat bis 5.000 €" if _c == "schluessel_summe" else ""))

UEL_WEB = "Produktseite uelzener.de/mensch/private-haftpflichtversicherung/"
uelzener["deckungssumme"] = (10, UEL_WEB, "wählbar ab 10 Mio. € (kleinste Stufe eingetragen)")
uelzener["vermoegensschaeden"] = (10000000, UEL_WEB, "pauschal in der gewählten Deckungssumme")
uelzener["kuendigungsverzicht"] = (False, "B2-2", "beide Seiten können nach Versicherungsfall kündigen")

# ---- Lücken geschlossen 16.12. nachmittags ----
for _k, _ds in ((vpv_k, 10), (vpv_e, 50)):
    _k["deliktunfaehige_erwachsene"] = (True, "A1 Ziff. 6.11", ("bis 30.000 €" if _ds == 50 else "bis 20.000 €") + ", auch Demenz (§ 827 BGB)")
    _k["vermoegensschaeden"] = (_ds * 1000000, "A1 Ziff. 6.22", "kein Sublimit, bis zur Deckungssumme")
    _k["besserstellung_vorversicherer"] = (False, None, "im Bedingungswerk nicht geregelt")
IR_AHB = "AHB B62 (B62/pdf/06.26.5)"
for _k in (interrisk_xl, interrisk_xxl):
    _k["selbstbehalt"] = (0, IR_AHB + " § 3 Nr. 2", "nur wenn vereinbart")
    _k["kuendigungsverzicht"] = (False, IR_AHB, "kein Verzicht geregelt, gesetzliches Kündigungsrecht nach § 111 VVG bleibt")
    if _k["vermoegensschaeden"][0] is None:
        _k["vermoegensschaeden"] = (50000000, "§ 13 Nr. 1", "kein Sublimit, bis zur Deckungssumme")

# ---- VRK Privat-Haftpflicht Basis / Classic / Classic mit PLUS (HSV21325, Bedingungen 01.05.2025, Dokument 11.2026) ----
# Gleicher Aufbau wie HUK-COBURG HS21325 (Konzern), Abweichungen am Dokument geprüft.
VRK_SRC = dict(url="https://static.c.vrk.de/content/dam/vrk/pdfs/produkte/allgemeine_versicherungsbedingungen_privat-haftpflicht.pdf",
               dokument="VRK Kundeninformation und Allgemeine Versicherungsbedingungen Privat-Haftpflichtversicherung (HSV21325, Bedingungen Stand 01.05.2025)", stand="2025-05-01", abgerufen="2026-12-16")
_vrk_diff = {
 "forderungsausfall": (True, "A 1.5.31", "Classic und Basis; höchstens 50 Mio. € je Versicherungsfall, Schadenort EU/Schweiz/Norwegen/Island/Liechtenstein"),
 "forderungsausfall_mindestschaden": (0, "A 1.5.31", "kein Mindestschaden genannt"),
 "forderungsausfall_vorsatz": (False, "A 1.5.31 b?", "spiegelbildliche Anwendung des Vertrags, keine ausdrückliche Vorsatzdeckung"),
 "fortsetzung_tod": (False, None, "im Bedingungswerk nicht geregelt; versichertes Interesse entfällt mit dem Tod"),
 "kuendigungsverzicht": (False, None, "kein Verzicht geregelt, gesetzliches Kündigungsrecht nach § 111 VVG bleibt"),
 "transparenz_ein_werk": (True, None, "Basis, Classic und PLUS in einem Bedingungswerk"),
}
vrk_basis = dict(huk_basis); vrk_basis.update(_vrk_diff)
vrk_classic = dict(huk_classic); vrk_classic.update(_vrk_diff)
vrk_classic["deliktunfaehige_erwachsene"] = (True, "A 1.6.4 c, d", "Demenz ohne Sublimit, sonstige Gründe bis 50.000 €")
vrk_plus = dict(huk_plus); vrk_plus.update(_vrk_diff)
vrk_plus["deliktunfaehige_erwachsene"] = vrk_classic["deliktunfaehige_erwachsene"]

# ---- Continentale ProtectionPlus XL / XXL / TOP (Besondere Bedingungen PHV 2024, Formulare 5178/5179/5180; AES-256-PDF) ----
CON_B = "https://www.continentale.de/documents/39054/1531286855/continentale-sv-protectionplus-"
CONXL_SRC = dict(url=CON_B + "xl-versicherungsbedingungen-5178.pdf", dokument="Continentale ProtectionPlus: Versicherungsbedingungen Privat-Haftpflichtversicherung XL 2024 (5178)", stand="2024", abgerufen="2026-12-16")
CONXXL_SRC = dict(url=CON_B + "xxl-versicherungsbedingungen-5179.pdf", dokument="Continentale ProtectionPlus: Versicherungsbedingungen Privat-Haftpflichtversicherung XXL 2024 (5179)", stand="2024", abgerufen="2026-12-16")
CONTOP_SRC = dict(url=CON_B + "top-schutz-versicherungsbedingungen-5180.pdf", dokument="Continentale ProtectionPlus: Versicherungsbedingungen Privat-Haftpflichtversicherung TOP 2024 (5180)", stand="2024", abgerufen="2026-12-16")
def con(stufe):
    i = ["xl", "xxl", "top"].index(stufe)
    ds = [5, 5, 50][i]
    LU = "Leistungsübersicht"
    return {
     "deckungssumme": (ds, LU, ["wählbar 5 oder 15 Mio. € (kleinste Stufe eingetragen)", "wählbar 5, 15, 30 oder 50 Mio. € (kleinste Stufe eingetragen)", "Personenschäden je Person max. 15 Mio. €"][i]),
     "forderungsausfall": (False, "A3", "nur falls besonders vereinbart (Zusatzbaustein)") if i == 0 else (True, "A3", None),
     "forderungsausfall_mindestschaden": ("entfaellt", None, None) if i == 0 else ([0, 1500, 0][i], "A3-3, " + LU, None if i == 1 else "keine Mindestschadenhöhe"),
     "forderungsausfall_vorsatz": (False, "A3-1.2", ("entfällt ohne Forderungsausfalldeckung" if i == 0 else "nur vorsätzliche Körperverletzung/Tötung, Personenschäden bis " + ["", "100.000 €", "500.000 €"][i])),
     "mietsachen_beweglich": (True, "A1-6.6.2", "vorübergehend, max. 12 Wochen"),
     "mietsachen_beweglich_summe": ([500, 30000, 50000][i], "A1-6.6.2", None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1, A1-6.6.2", "Wohnräume bis 2 Mio. €" if i == 0 else None),
     "gefaelligkeit": (True, "A1-6.20", ["bis 5.000 €", "bis 100.000 €", None][i]),
     "deliktunfaehige_kinder": (True, "zu A1-1 und A1-2.1", "Sachschäden bis " + ["20.000 €", "50.000 €", "100.000 €"][i]),
     "deliktunfaehige_erwachsene": (True, "zu A1-1 und A1-2.1", "alle mitversicherten Personen, Sachschäden bis " + ["20.000 €", "50.000 €", "100.000 €"][i]),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "auch Freiwilligendienste und Wartezeiten"),
     "schluessel_privat": (True, "A1-6.18", None),
     "schluessel_beruflich": (i > 0, "A1-6.18", None if i else "nur private Schlüssel"),
     "schluessel_summe": ([100000, 200000, 300000][i], "A1-6.18", None),
     "internet": (True, "A1-6.16", None),
     "ehrenamt": (True, "A1-6.2", "nicht verantwortliche Tätigkeit"),
     "fremde_hunde_pferde": (True, "A1-6.9.2", None),
     "immobilie_selbstgenutzt": (True, "A1-6.3.1", None),
     "vermietung": (True, "A1-6.3.2 (2)", "bis " + ["fünf", "acht", "acht"][i] + " einzeln vermietete Wohnräume"),
     "photovoltaik": (False, "A1-6.3.2 (7), AZ", "nur Balkonkraftwerke; PV-Anlagen bis 30 kWp im Zusatzbaustein"),
     "vermoegensschaeden": (ds * 1000000, "A1-6.15", "kein Sublimit, bis zur Deckungssumme"),
     "selbstbehalt": (0, LU, "150 € wählbar"),
     "allmaehlichkeit": (True, "A1-6.19", None),
     "gewaesser": ("kleingebinde+tank", "A2-1, AZ8-0", "Kleingebinde bis 100 l, insgesamt 1.000 l; Heizöltanks beitragsfrei") if i == 2 else ("kleingebinde", "A2-1", "Kleingebinde bis 50 l, insgesamt 250 l; Heizöltank nur gegen Zuschlag (AZ8)"),
     "kfz_klein": (True, "A1-6.10", None),
     "fremde_kfz": (False, "AZ10-1", "Mallorca-Deckung nur im Kfz-Baustein (Zuschlag)"),
     "drohnen": (True, "A1-6.11", "mit Motor bis 250 g, ohne Motor bis 5 kg"),
     "wassersport": (True, "A1-6.12", None),
     "ausland": ([3, 3, 5][i], "A1-6.14", "EU, Schweiz, Norwegen, Island, Liechtenstein und UK unbegrenzt"),
     "regress_angehoerige": (True, "A1-7.4", "Regress von Sozialversicherungsträgern und Versicherern versichert"),
     "besserstellung_vorversicherer": (False, None, "nur Differenzdeckung bei bestehender Vorversicherung"),
     "innovationsklausel": (False, None, "nicht vereinbart") if i == 0 else (True, "A4-2", None),
     "mindeststandard_garantie": (True, "A4-1", "GDV-Musterbedingungen"),
     "vorsorge": ("bis-deckungssumme", "A1-9", None),
     "fortsetzung_tod": (False, "A1-10", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
     "kuendigungsverzicht": (False, "B2-2", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Zusatzbausteine im selben Bedingungswerk"),
     "transparenz_uebersicht": (True, LU, None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

# ---- Nürnberger Private Line Kompakt / Komfort / Premium (PHV 23 Fassung 2023.07, Produktübersicht AH204 05/2025) ----
NUE_SRC = dict(url="https://www.nuernberger.de/medien/4allportal/ah204_p.pdf", dokument="Nürnberger Produktübersicht Privathaftpflichtversicherung Private Line (AH204_202505); Bedingungen PHV 23 Fassung 2023.07 (AH271), AVB Privat 23", stand="05/2025", abgerufen="2026-12-16")
NUE_PHV = "https://www.bllv-wd.de/images/web/pdf/Bedingungen_PHV_Pirvateline_2023_07.pdf"
def nue(stufe):
    i = ["kompakt", "komfort", "premium"].index(stufe)
    ds = [50, 75, 100][i]
    PU = "Produktübersicht AH204"
    return {
     "deckungssumme": (ds, PU, "Personenschäden je Person max. 15 Mio. €"),
     "forderungsausfall": (False, PU, "in Kompakt nicht enthalten") if i == 0 else (True, "PHV 23 Ziff. 3", None),
     "forderungsausfall_mindestschaden": ("entfaellt", None, None) if i == 0 else (0, "PHV 23 Ziff. 3", "keine Mindestschadenhöhe"),
     "forderungsausfall_vorsatz": (False, PU, "entfällt ohne Forderungsausfalldeckung") if i == 0 else ((True, "PHV 23 Ziff. 3.1.3 Nr. 3", None) if i == 2 else (False, PU, "vorsätzlich zugefügte Schäden nur in Premium")),
     "mietsachen_beweglich": (True, PU, None),
     "mietsachen_beweglich_summe": ([25000, 50000, 50000][i], PU, None if i == 2 else "Selbstbeteiligung 150 €"),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", PU, None),
     "gefaelligkeit": (True, "PHV 23 Ziff. 1.6.21", None),
     "deliktunfaehige_kinder": (True, "PHV 23 Ziff. 1.6.18", "bis 500.000 €" if i == 0 else None),
     "deliktunfaehige_erwachsene": (True, "PHV 23 Ziff. 1.6.18", "bis 100.000 €" if i == 0 else None),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", PU, "auch Wehr-/Freiwilligendienst und Wartezeiten"),
     "schluessel_privat": (True, PU, None),
     "schluessel_beruflich": (True, PU, None),
     "schluessel_summe": ([50000, 100000, ds * 1000000][i], PU, None if i < 2 else "bis zur Deckungssumme"),
     "internet": (True, PU, None),
     "ehrenamt": (True, PU, "nur ohne verantwortliche Funktion" if i == 0 else None),
     "fremde_hunde_pferde": (True, PU, None),
     "immobilie_selbstgenutzt": (True, PU, "nur im Inland" if i == 0 else "europaweit"),
     "vermietung": (True, PU, "bis " + ["3", "3", "5"][i] + " Räume bzw. Eigentumswohnungen"),
     "photovoltaik": (True, "PHV 23 Ziff. 1.6.4.3", "inklusive Einspeisung"),
     "vermoegensschaeden": (ds * 1000000, PU, "kein Sublimit, bis zur Deckungssumme"),
     "selbstbehalt": (0, "PHV 23 Ziff. 1.5.4", "nur falls vereinbart"),
     "allmaehlichkeit": (True, PU, None),
     "gewaesser": ("kleingebinde+tank", PU, ["Kleingebinde bis 50 l, Heizöltank bis 5.000 l", "Kleingebinde bis 100 l, Heizöltank bis 10.000 l", None][i]),
     "kfz_klein": (True, PU, None),
     "fremde_kfz": (False, PU, "Mallorca-Deckung erst ab Komfort") if i == 0 else (True, PU, "Mallorca-Deckung"),
     "drohnen": (False, PU, "Flugdrohnen erst ab Komfort") if i == 0 else (True, "PHV 23 Ziff. 1.6.11.2", "Kategorie Open A1/A2"),
     "wassersport": (True, PU, None),
     "ausland": ([5, 7, 99][i], PU, "Europa unbegrenzt" if i < 2 else "weltweit ohne Höchstdauer"),
     "regress_angehoerige": (True, PU, None),
     "besserstellung_vorversicherer": (False, PU, "nur Differenzdeckung ab Komfort") if i == 0 else (True, "PHV 23 Ziff. 1.6.28", "maximal 3 Jahre"),
     "innovationsklausel": (True, "PHV 23 Ziff. 1.6.29", None),
     "mindeststandard_garantie": (True, "PHV 23 Ziff. 1.6.30", "GDV-Musterbedingungen"),
     "vorsorge": ("begrenzt", PU, "bis 20 Mio. €") if i == 0 else ("bis-deckungssumme", PU, None),
     "fortsetzung_tod": (False, "PHV 23 Ziff. 1.10", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
     "kuendigungsverzicht": (False, "AVB Privat 23 Ziff. 2.2.2.2", "beide Seiten können nach Versicherungsfall kündigen (geprüft in Fassung 2023.04)"),
     "transparenz_ein_werk": (False, None, "Allgemeine AVB Privat 23 und PHV 23 getrennt"),
     "transparenz_uebersicht": (True, PU, None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

# ---- SIGNAL IDUNA Privathaftpflicht Pur / Basis / Premium (VPH 2018, Fassung 03.2025; AHB 6340007 07.2025; Summen laut Produktseite) ----
SI_B = "https://signal-iduna.de/content/dam/si-documents/6/63/"
SIP_SRC = dict(url=SI_B + "63023xx.pdf.coredownload.inline.pdf", dokument="SIGNAL IDUNA Versicherungsbedingungen für Privat-Haftpflicht (VPH 2018 Pur), 03.2025, mit AHB 6340007 (07.2025)", stand="03/2025", abgerufen="2026-12-16")
SIB_SRC = dict(url=SI_B + "versicherungsbedingungen_fuer_privathaftpflicht(basis).pdf.coredownload.inline.pdf", dokument="SIGNAL IDUNA Versicherungsbedingungen für Privat-Haftpflicht (VPH 2018 Basis, 6302405), 03.2025, mit AHB 6340007 (07.2025)", stand="03/2025", abgerufen="2026-12-16")
SIX_SRC = dict(url=SI_B + "63025xx.pdf.coredownload.inline.pdf", dokument="SIGNAL IDUNA Versicherungsbedingungen für Privat-Haftpflicht (VPH 2018 Premium, 6302505), 03.2025, mit AHB 6340007 (07.2025)", stand="03/2025", abgerufen="2026-12-16")
def si(stufe):
    i = ["pur", "basis", "premium"].index(stufe)
    ds = [10, 50, 75][i]
    PS = "Produktseite signal-iduna.de/produkte/privathaftpflicht"
    return {
     "deckungssumme": (ds, PS, None),
     "forderungsausfall": (True, "VPH § 7", None),
     "forderungsausfall_mindestschaden": ([5000, 2500, 0][i], "VPH § 7", "keine Mindestschadenhöhe" if i == 2 else None),
     "forderungsausfall_vorsatz": (False, "VPH § 7", "vorsätzlich herbeigeführte Schäden nicht gedeckt"),
     "mietsachen_beweglich": (True, "VPH § 4 Ziff. " + ["2.1.2", "3.1.2", "3.1.2"][i], "bewegliche Sachen in Ferienunterkünften"),
     "mietsachen_beweglich_summe": ([2500, 25000, ds * 1000000][i], PS, "kein Sublimit, bis zur Deckungssumme" if i == 2 else None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "VPH § 4", None),
     "gefaelligkeit": (True, "VPH § 3 Ziff. " + ["6", "6", "8"][i], "nur Sachschäden"),
     "deliktunfaehige_kinder": (True, "VPH § 8 Ziff. 3", ["bis 5.000 €, Selbstbehalt 500 €", "bis 500.000 €", "bis 1 Mio. €"][i]),
     "deliktunfaehige_erwachsene": (True, "VPH § 8 Ziff. 3", ["bis 5.000 €, Selbstbehalt 500 €", "bis 500.000 €", "bis 1 Mio. €"][i]),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "VPH § 8 Ziff. 1", "ein Jahr nach der Ausbildung, Freiwilligendienste"),
     "schluessel_privat": (True, "VPH § 3", None),
     "schluessel_beruflich": (True, "VPH § 3", None),
     "schluessel_summe": ([2500, 25000, ds * 1000000][i], PS, "kein Sublimit, bis zur Deckungssumme" if i == 2 else None),
     "internet": (True, "VPH § 3", "Sach- und Vermögensschäden bis 50.000 €" if i == 0 else None),
     "ehrenamt": (True, "VPH § 3 Ziff. " + ["3", "3", "4"][i], "nicht hoheitlich, subsidiär"),
     "fremde_hunde_pferde": (True, "VPH § 3 Ziff. 1.6", None),
     "immobilie_selbstgenutzt": (True, "VPH § 4 Ziff. 1", None),
     "vermietung": (True, "VPH § 4 Ziff. 1", "bis " + ["drei", "drei", "fünf"][i] + " einzelne Zimmer"),
     "photovoltaik": (False, PS, "nur ab Basis") if i == 0 else (True, "VPH § 4 Ziff. 2.1", "inklusive Einspeisung"),
     "vermoegensschaeden": (ds * 1000000, "VPH § 6", "kein Sublimit, bis zur Deckungssumme"),
     "selbstbehalt": (0, "VPH § " + ["10", "10", "11"][i] + " Ziff. 1", "nur falls vereinbart"),
     "allmaehlichkeit": (True, "VPH § 4", None),
     "gewaesser": ("kleingebinde+tank", "VPH § 5 Ziff. 1", "Kleingebinde bis 100 l, insgesamt 1.000 l; Heizöltank bis 15.000 l") if i == 2 else ("kleingebinde", "VPH § 5 Ziff. 1", "Kleingebinde bis 100 l, insgesamt 1.000 l; Heizöltank nur in Premium"),
     "kfz_klein": (True, "VPH § 3", None),
     "fremde_kfz": (False, PS, "nur mit Zusatzbaustein Auto"),
     "drohnen": (True, "VPH § 3 Ziff. 12", "bis 5 kg") if i == 2 else (False, PS, "nur in Premium"),
     "wassersport": (True, "VPH § 3", None),
     "ausland": (99, "VPH § 3 Ziff. 2", "weltweit ohne Höchstdauer"),
     "regress_angehoerige": (False, "VPH § 9", "nur gegen mitversicherten Lebenspartner") if i == 0 else (True, "VPH § 8 Ziff. 4.1", None),
     "besserstellung_vorversicherer": (True, "VPH § 1 Ziff. 4", None) if i == 2 else (False, None, "nur nahtloser Übergang vom Vorvertrag"),
     "innovationsklausel": (False, None, "im Bedingungswerk nicht geregelt") if i == 0 else (True, "VPH § 1 Ziff. 3", None),
     "mindeststandard_garantie": (True, "VPH § 1 Ziff. 2", "GDV-Empfehlungen Stand April 2016"),
     "vorsorge": ("bis-deckungssumme", "AHB Ziff. 4", "im Rahmen des bestehenden Vertrags"),
     "fortsetzung_tod": (False, "VPH § " + ["18", "18", "19"][i], "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
     "kuendigungsverzicht": (False, "VPH § " + ["17", "17", "18"][i], "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "AHB und VPH getrennt"),
     "transparenz_uebersicht": (False, None, "Summen nur im Versicherungsschein und auf der Produktseite"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

# ---- R+V PrivatPolice Privathaftpflicht classic / comfort / premium (HPB 07/26, Besondere Bedingungen 07/2026; Summen: Produktseite + Leistungsübersicht 01/2023) ----
RUV_D = "https://www.ruv.de/dam/"
RUVC_SRC = dict(url=RUV_D + "jcr:41df7b64-f3f4-48be-9230-0a74d7760284/ruv-kpr-privatkunden-privatpolice-verbraucherinfo.pdf", dokument="R+V-PrivatPolice Verbraucherinformation classic (APB 01/19, HPB 07/26, Besondere Bedingungen PHV classic 07/2026)", stand="07/2026", abgerufen="2026-12-16")
RUVK_SRC = dict(url=RUV_D + "jcr:536cbb74-a0e6-47d3-be55-f2d2860f5030/ruv-kpp-privatkunden-privatpolice-comfort-verbraucherinfo.2026-06-29-14-56-43.pdf", dokument="R+V-PrivatPolice Verbraucherinformation comfort (APB 01/19, HPB 07/26, Besondere Bedingungen PHV comfort 07/2026)", stand="07/2026", abgerufen="2026-12-16")
RUVP_SRC = dict(url=RUV_D + "jcr:454128d9-56f7-424c-a705-81bbdf4d8f31/privatkunden-verbraucherinformation-hausrat-haftpflicht-premium.pdf", dokument="R+V Verbraucherinformation Hausrat/Haftpflicht premium", stand="07/2026", abgerufen="2026-12-16")
RUV_LU = "Leistungsübersicht 01/2023"
def ruv(stufe):
    i = ["classic", "comfort", "premium"].index(stufe)
    ds = [10, 40, 100][i]
    PS = "Produktseite ruv.de/haftpflichtversicherung"
    return {
     "deckungssumme": (ds, PS, None),
     "forderungsausfall": (False, RUV_LU, "in classic nicht enthalten") if i == 0 else (True, "A3", None),
     "forderungsausfall_mindestschaden": ("entfaellt", None, None) if i == 0 else ([0, 1000, 0][i], RUV_LU, "keine Mindestschadenhöhe" if i == 2 else None),
     "forderungsausfall_vorsatz": (True, RUV_LU, "vorsätzliche Personenschäden") if i == 2 else (False, RUV_LU, "entfällt ohne Forderungsausfalldeckung" if i == 0 else "nur in premium"),
     "mietsachen_beweglich": (True, RUV_LU, None) if i == 2 else (False, RUV_LU, "nur Inventar in Ferienunterkünften bis 250.000 €" if i == 1 else "nur gemietete Räume"),
     "mietsachen_beweglich_summe": (ds * 1000000, RUV_LU, "kein Sublimit, bis zur Deckungssumme") if i == 2 else ("entfaellt", None, None),
     "mietsachen_immobilie": ("wohnraum", "A1-6.6.1", None) if i == 0 else ("wohnraum+urlaub-inventar", "A1-6.6.1, Z-MIET-02", "Ferien-Inventar bis 250.000 €" if i == 1 else None),
     "gefaelligkeit": (True, "Z-TAET-03" if i else RUV_LU, None),
     "deliktunfaehige_kinder": (False, RUV_LU, "nur ab comfort") if i == 0 else (True, "Z-MVP-09", "bis 25.000 € (Leistungsübersicht 01/2023)" if i == 1 else None),
     "deliktunfaehige_erwachsene": (False, RUV_LU, "nur ab comfort") if i == 0 else (True, "Z-MVP-10", "bis 25.000 € (Leistungsübersicht 01/2023)" if i == 1 else None),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "Wartezeiten, Wehr- und Freiwilligendienste"),
     "schluessel_privat": (False, RUV_LU, "nur ab comfort") if i == 0 else (True, PS, None),
     "schluessel_beruflich": (False, RUV_LU, "nur ab comfort") if i == 0 else (True, RUV_LU, None),
     "schluessel_summe": ("entfaellt", None, None) if i == 0 else ([0, 50000, ds * 1000000][i], PS, None if i == 1 else "bis zur Deckungssumme"),
     "internet": (True, "A1-6.16", None),
     "ehrenamt": (True, RUV_LU, None),
     "fremde_hunde_pferde": (True, RUV_LU, None),
     "immobilie_selbstgenutzt": (True, RUV_LU, None),
     "vermietung": (True, RUV_LU, "einzelne Wohnräume ohne Begrenzung"),
     "photovoltaik": (False, RUV_LU, "nur ab comfort") if i == 0 else (True, RUV_LU, "bis 15 kWp" if i == 1 else "ohne Leistungsbegrenzung"),
     "vermoegensschaeden": (ds * 1000000, "A1-6.15?", "kein eigenes Sublimit genannt"),
     "selbstbehalt": (0, "A1-5.4", "nur falls vereinbart"),
     "allmaehlichkeit": (True, RUV_LU, None),
     "gewaesser": ("kleingebinde+tank", RUV_LU, "Heizöltank im selbst bewohnten Haus") if i == 2 else ("kleingebinde", RUV_LU, "Kleingebinde bis 205 l, insgesamt 1.000 l; Heizöltank nur in premium"),
     "kfz_klein": (True, "A1-6.10", None),
     "fremde_kfz": (False, RUV_LU, "Mallorca-Deckung nur mit Zusatzbaustein Kfz-Spezial Plus"),
     "drohnen": (False, RUV_LU, "nur ab comfort") if i == 0 else (True, RUV_LU, "bis 250 g" if i == 1 else "bis 5 kg"),
     "wassersport": (True, RUV_LU, "eigene Segel- und Motorboote nur in premium" if i < 2 else None),
     "ausland": ([2, 5, 5][i], "A1-6.14, " + RUV_LU, "Europa unbegrenzt"),
     "regress_angehoerige": (True, RUV_LU, "Personenschäden bis 100.000 €") if i == 2 else (False, RUV_LU, "nur in premium"),
     "besserstellung_vorversicherer": (True, RUV_LU, "Besitzstandsgarantie") if i == 2 else (False, RUV_LU, "nur in premium"),
     "innovationsklausel": (False, RUV_LU, "nur ab comfort") if i == 0 else (True, "Z-GAR-03", None),
     "mindeststandard_garantie": (False, RUV_LU, "nur ab comfort") if i == 0 else (True, "Z-GAR-01, Z-GAR-02", "GDV-Muster und Arbeitskreis Beratungsprozesse"),
     "vorsorge": ("bis-deckungssumme", RUV_LU, None) if i == 0 else ("begrenzt", RUV_LU, ["", "10 Mio. € (Stand 01/2023)", "15 Mio. € (Stand 01/2023)"][i]),
     "fortsetzung_tod": (False, "A1-10?", "nur bis zur nächsten Beitragsfälligkeit (Marktstandard)"),
     "kuendigungsverzicht": (False, "HPB 2.1", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "APB, HPB, Besondere Bedingungen und Zusatzbedingungen getrennt"),
     "transparenz_uebersicht": (False, None, "Summen nur im Versicherungsschein"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

# ---- VHV Privat-Haftpflicht KLASSIK-GARANT (AVB PHV KLASSIK-GARANT 2024) und mit Baustein EXKLUSIV (ZB EXKLUSIV PHV); Verbraucherinformation 102.0005.71, 06/2026 ----
VHV_SRC = dict(url="https://vhv.de/ds/102.0005.71.pdf", dokument="VHV Verbraucherinformation Haftpflicht Privatpersonen (102.0005.71, HVP 0924): AVB PHV KLASSIK-GARANT 2024, ZB EXKLUSIV PHV, Produktübersicht, Tarifbestimmungen", stand="06/2026", abgerufen="2026-12-16")
def vhv(ex):
    ds = 50 if ex else 30
    return {
     "deckungssumme": (ds, "Produktübersicht", "Personenschäden je Person max. 15 Mio. €"),
     "forderungsausfall": (True, "A3", None),
     "forderungsausfall_mindestschaden": (0, "A3", "keine Mindestschadenhöhe"),
     "forderungsausfall_vorsatz": (True, "A3", "abweichend von A1-7.1 auch vorsätzlich verursachte Schäden"),
     "mietsachen_beweglich": (True, "A1-6.6.2", None),
     "mietsachen_beweglich_summe": (ds * 1000000, "A1-6.6.2", "kein Sublimit, bis zur Deckungssumme"),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6.1.1", "Glasschäden mitversichert (150 € SB)" if ex else None),
     "gefaelligkeit": (True, "A1-6.21.2", None),
     "deliktunfaehige_kinder": (True, "A1-6.21.1", "ohne Sublimit"),
     "deliktunfaehige_erwachsene": (True, "A1-6.21.1", "alle versicherten Personen, ohne Sublimit"),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.4", "Wartezeit/Arbeitslosigkeit bis ein Jahr"),
     "schluessel_privat": (True, "A1-6.20", None),
     "schluessel_beruflich": (True, "A1-6.20.1 d", None),
     "schluessel_summe": (ds * 1000000, "ZB EXKLUSIV Ziff. 3", "bis zur Deckungssumme") if ex else (30000, "A1-6.20, Produktübersicht", "private Schlüssel bis zur Deckungssumme, berufliche bis 30.000 €"),
     "internet": (True, "A1-6.16", None),
     "ehrenamt": (True, "A1-6.2", None),
     "fremde_hunde_pferde": (True, "A1-6.9.2", None),
     "immobilie_selbstgenutzt": (True, "A1-6.3.1", None),
     "vermietung": (True, "A1-6.3.2 b", "einzelne Wohnräume (max. 8 Betten), bis 2 Wohneinheiten"),
     "photovoltaik": (True, "A1-6.3", "inklusive Einspeisung, auch Balkonkraftwerke"),
     "vermoegensschaeden": (ds * 1000000, "A1-6.15", "kein Sublimit, bis zur Deckungssumme"),
     "selbstbehalt": (0, "Tarifbestimmungen Ziff. 7", "150 € für Sachschäden wählbar"),
     "allmaehlichkeit": (True, "A1-6.5", None),
     "gewaesser": ("kleingebinde+tank", "A2", "Kleingebinde bis 100 l, insgesamt 1.000 l; Heizöltanks ohne Begrenzung"),
     "kfz_klein": (True, "A1-6.10", None),
     "fremde_kfz": (True, "A1-6.14.3", "Mallorca-Deckung"),
     "drohnen": (True, "A1-6.11.1", "mit Motor bis 500 g" + ("; erweitert durch ZB EXKLUSIV Ziff. 13" if ex else "")),
     "wassersport": (True, "A1-6.12", None),
     "ausland": (5, "A1-6.14.1", "Europa unbegrenzt"),
     "regress_angehoerige": (True, "A1-2", "Personenschäden der Versicherten untereinander versichert"),
     "besserstellung_vorversicherer": (True, "ZB EXKLUSIV Ziff. 14", "Besitzstandsgarantie") if ex else (False, None, "nur Differenzdeckung (Sofortschutz); Best-Leistungs-Garantie als Zusatzbaustein"),
     "innovationsklausel": (True, "AVB Präambel", "Leistungs-Update-Garantie"),
     "mindeststandard_garantie": (True, "AVB Präambel", "GDV-Muster 2024 und Arbeitskreis Beratungsprozesse"),
     "vorsorge": ("bis-deckungssumme", "A1-9.1", "im Umfang des bestehenden Vertrags"),
     "fortsetzung_tod": (True, "A1-10.1", "bis zur nächsten Hauptfälligkeit, mindestens 12 Monate"),
     "kuendigungsverzicht": (False, "B2-2", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "AVB und Zusatzbedingungen in einer Verbraucherinformation"),
     "transparenz_uebersicht": (True, "Produktübersicht", None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ARAG_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-phv-thv.pdf", dokument="ARAG Haftpflicht-Schutz 2021: Leistungsübersicht und Allgemeine Versicherungsbedingungen Privathaftpflicht-Schutz (Dokument A071)", stand="07/2025", abgerufen="2026-12-16")
def arag(st):
    b, k, p = st == "basis", st == "komfort", st == "premium"
    ds = {"basis": 15, "komfort": 30, "premium": 60}[st]
    return {
     "deckungssumme": (ds, "Leistungsübersicht, arag.de", {"basis": None, "komfort": "Personenschäden je Person max. 15 Mio. €", "premium": "Personenschäden je Person max. 20 Mio. €"}[st]),
     "forderungsausfall": (True, "B3-1", "alle Tarife"),
     "forderungsausfall_mindestschaden": (0, "B3", "keine Mindestschadenhöhe"),
     "forderungsausfall_vorsatz": (True, "B3-1.2", "auch vorsätzliches Handeln des Schädigers"),
     "mietsachen_beweglich": (not b, "B1-6.6.3", "nur Komfort und Premium" if b else ("Abhandenkommen bis 20.000 €" if p else None)),
     "mietsachen_beweglich_summe": ("entfaellt", None, None) if b else (100000 if k else ds * 1000000, "B1-6.6.3", None if k else "kein Sublimit, bis zur Deckungssumme"),
     "mietsachen_immobilie": ("wohnraum" if b else "wohnraum+urlaub-inventar", "B1-6.6.1, B1-6.6.2", "Ferieninventar nur Komfort und Premium" if b else None),
     "gefaelligkeit": (not b, "B1-6.21", "nur Komfort und Premium" if b else None),
     "deliktunfaehige_kinder": (True, "B1-6.19", {"basis": "bis 50.000 €", "komfort": "bis 100.000 €", "premium": "bis zur Deckungssumme"}[st]),
     "deliktunfaehige_erwachsene": (True, "B1-6.19", "alle mitversicherten Personen"),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "B1-2.3.2", "inkl. Wartezeit und Freiwilligendienst"),
     "schluessel_privat": (True, "B1-6.18", None),
     "schluessel_beruflich": (True, "B1-6.18", None),
     "schluessel_summe": ({"basis": 50000, "komfort": 100000, "premium": ds * 1000000}[st], "B1-6.18", "bis zur Deckungssumme" if p else None),
     "internet": (True, "B1-6.16", None),
     "ehrenamt": (True, "B1-6.2.1", "subsidiär"),
     "fremde_hunde_pferde": (True, "B1-6.9.2", None),
     "immobilie_selbstgenutzt": (True, "B1-6.3.1, B1-6.3.2", None),
     "vermietung": (not b, "B1-6.3.8", "nur Komfort und Premium" if b else "bis 2 Wohneinheiten und 1 Ferienwohnung, Jahresmietwert bis 30.000 €"),
     "photovoltaik": (True, "B1-6.3.9", "inklusive Einspeisung"),
     "vermoegensschaeden": (ds * 1000000, "B1-6.15", "kein Sublimit, bis zur Deckungssumme"),
     "selbstbehalt": (0, "Leistungsübersicht", "nur falls vereinbart"),
     "allmaehlichkeit": (True, "B1-6.20", None),
     "gewaesser": ("kleingebinde+tank", "B2-1.1", "Kleingebinde bis 100 l (gesamt 5.000 l), oberirdische Tanks bis 10.000 l"),
     "kfz_klein": (True, "B1-6.10.1", None),
     "fremde_kfz": (p, "B1-6.10.3", "Mallorca-Deckung bis 10 Mio. €" if p else "nur Premium"),
     "drohnen": (True, "B1-6.11.3", "Flugmodelle bis 4 kg (Klasse C2)"),
     "wassersport": (True, "B1-6.12.1", "eigene Segelboote bis 25 m² nur Premium" if not p else "auch eigene Segelboote bis 25 m²"),
     "ausland": (99, "B1-6.14.1", "weltweit ohne zeitliche Begrenzung"),
     "regress_angehoerige": (not b, "B1-7.3, B1-7.4", "nur Komfort und Premium" if b else None),
     "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt"),
     "innovationsklausel": (True, "A4-9", None),
     "mindeststandard_garantie": (True, "A4-8.1, A4-8.2", "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse"),
     "vorsorge": ("bis-deckungssumme", "B1-9.1", None),
     "fortsetzung_tod": (False, "B1-10", "bis zum nächsten Beitragsfälligkeitstermin"),
     "kuendigungsverzicht": (False, "A2-2.1", "Kündigung nach Versicherungsfall möglich"),
     "transparenz_ein_werk": (True, None, "Leistungsübersicht und AVB in einem Dokument"),
     "transparenz_uebersicht": (True, "Leistungsübersicht", None),
     "transparenz_verstaendlich": ("gut", None, "persönliche Ansprache (Sie/wir)"),
    }

VGH_SRC = dict(url="https://www.vgh.de/vgh/export/sites/vgh/_resources/downloads/pdf/privat_versicherungen/haftpflichtundrechtsschutz/VGH_Haftpflicht_Versicherungsbedingungen_avb.pdf", dokument="VGH Allgemeine Versicherungsbedingungen Haftpflicht (FS 3.62, AVB Privat 05.2024), Tariftabelle vgh.de/de/haftung-recht/haftpflichtversicherung", stand="05/2024", abgerufen="2026-12-16")
def vgh(st):
    p = st == "premium"
    ds = 10 if st == "basis" else 15
    return {
     "deckungssumme": (ds, "Tariftabelle vgh.de", "Basis fest 10 Mio. €" if st == "basis" else "15, 25 oder 50 Mio. € wählbar; Personenschäden je Person max. 15 Mio. €"),
     "forderungsausfall": (p, "A1-6.27.1", None if p else "nur PHV Premium"),
     "forderungsausfall_mindestschaden": (0, "A1-6.27.1", "keine Mindestschadenhöhe") if p else ("entfaellt", None, None),
     "forderungsausfall_vorsatz": (True, "A1-6.27.1.1", "auch vorsätzliches Handeln") if p else ("entfaellt", None, None),
     "mietsachen_beweglich": (True, "A1-6.6, Tariftabelle", None),
     "mietsachen_beweglich_summe": (ds * 1000000 if p else 10000, "A1-6.27.5, Tariftabelle" if p else "Tariftabelle", "bis zur Deckungssumme" if p else None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "A1-6.6", None),
     "gefaelligkeit": (True, "A1-6.20", "Höchstersatz 50.000 € je Versicherungsfall"),
     "deliktunfaehige_kinder": (p, "A1-6.27.2", None if p else "nur PHV Premium"),
     "deliktunfaehige_erwachsene": (p, "A1-6.27.2", "auch Geistes- oder Bewusstseinsstörung" if p else "nur PHV Premium"),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "A1-2.1.2", "inkl. Wartezeit und Freiwilligendienst"),
     "schluessel_privat": (True, "A1-6.18", None),
     "schluessel_beruflich": (True, "A1-6.18", None),
     "schluessel_summe": (ds * 1000000 if p else 50000, "A1-6.27.6" if p else "A1-6.18", "bis zur Deckungssumme" if p else "100.000 € je Versicherungsjahr"),
     "internet": (True, "A1-6.16", None),
     "ehrenamt": (True, "A1-6.2", None),
     "fremde_hunde_pferde": (True, "A1-6.9.2", None),
     "immobilie_selbstgenutzt": (True, "A1-6.3.1", "Häuser bis vier Wohneinheiten"),
     "vermietung": (True, "A1-6.3.2 b", "Wohnung oder Räume im selbst bewohnten Haus"),
     "photovoltaik": (True, "A1-6.3.2 f", "inklusive Einspeisung"),
     "vermoegensschaeden": (ds * 1000000, "A1-6.15", "kein Sublimit, bis zur Deckungssumme"),
     "selbstbehalt": (0, "A1-5.4", "nur falls vereinbart"),
     "allmaehlichkeit": (True, "A1-6.24", None),
     "gewaesser": ("kleingebinde+tank" if p else "kleingebinde", "A(GB)-4.1, A1-6.27.18" if p else "A(GB)-4.1", "Kleingebinde bis 250 l (gesamt 1.000 l)" + ("; Heizöltanks ohne Begrenzung" if p else "; Heizöltank nur PHV Premium")),
     "kfz_klein": (True, "A1-6.10", None),
     "fremde_kfz": (True, "A1-6.26", "Mallorca-Deckung" + ("; Rabattschutz für geliehene Kfz" if p else "")),
     "drohnen": (p, "A1-6.27.11", "bis 250 g; schwerere Drohnen über Zusatz PHV Drohnen" if p else "nur PHV Premium oder Zusatz PHV Drohnen"),
     "wassersport": (True, "A1-6.12", None),
     "ausland": (5 if p else 3, "A1-6.27.9" if p else "A1-6.14.2", "Europa unbegrenzt"),
     "regress_angehoerige": (True, "A1-7.3", "Regress von Sozialversicherungsträgern und Arbeitgebern mitversichert"),
     "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt"),
     "innovationsklausel": (False, None, "im Bedingungswerk nicht geregelt"),
     "mindeststandard_garantie": (False, None, "im Bedingungswerk nicht geregelt"),
     "vorsorge": ("bis-deckungssumme", "A1-9.1", "im Umfang des bestehenden Vertrags"),
     "fortsetzung_tod": (True, "A1-10.1", "bis zur nächsten Beitragsfälligkeit, mindestens zwölf Monate"),
     "kuendigungsverzicht": (False, "B2-2.1", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "Bedingungswerk für alle Haftpflichtsparten (107 Seiten), Premium als Nachtrag"),
     "transparenz_uebersicht": (True, "Tariftabelle vgh.de", None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

def HM_SRC(v):
    return dict(url=f"https://www.tchibo.de/documents/kundeninformation-phv-2025-{v}.pdf", dokument=f"HanseMerkur Allgemeine Versicherung AG, Kundeninformation Privat-Haftpflichtversicherung {v.replace('-', ' ').title()} (AVB § 1 ff.); Leistungsübersicht MS 290 06.25", stand="04/2025", abgerufen="2026-12-16")
def hm(st):
    k, pr, pp = st == "komfort", st == "premium", st == "premium-plus"
    ds = {"komfort": 10, "premium": 20, "premium-plus": 50}[st]
    return {
     "deckungssumme": (ds, "Leistungsübersicht MS 290", None if k else "Personenschäden je Person max. 15 Mio. €"),
     "forderungsausfall": (True, "§ 1 Forderungsausfalldeckung", "Höchstleistung 50.000 €" if pr else ("Höchstleistung 500.000 €" if pp else None)),
     "forderungsausfall_mindestschaden": (2500 if k else 0, "§ 1 Forderungsausfalldeckung", None if k else "keine Mindestschadenhöhe"),
     "forderungsausfall_vorsatz": (pp, "§ 1 Forderungsausfalldeckung", "auch vorsätzliches Handeln des Schädigers" if pp else "kein Schutz bei Vorsatz des Schädigers"),
     "mietsachen_beweglich": (not k, "§ 1 Mietsachschäden", "nur Premium und Premium plus" if k else None),
     "mietsachen_beweglich_summe": ("entfaellt", None, None) if k else ((30000, "§ 1 Mietsachschäden, Leistungsübersicht", None) if pr else (ds * 1000000, "§ 1 Mietsachschäden", "kein Sublimit, bis zur Deckungssumme")),
     "mietsachen_immobilie": ("wohnraum" if k else "wohnraum+urlaub-inventar", "§ 1 Mietsachschäden", "Ferienunterkunfts-Inventar nur Premium und Premium plus" if k else None),
     "gefaelligkeit": (True, "§ 1 Gefälligkeitshandlungen", None),
     "deliktunfaehige_kinder": (True, "§ 1 deliktunfähige Personen", {"komfort": "bis 10.000 €", "premium": "bis 50.000 €", "premium-plus": "bis zur Deckungssumme"}[st]),
     "deliktunfaehige_erwachsene": (True, "§ 1 deliktunfähige Personen", "alle versicherten Personen, z. B. Demenz"),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "§ 1 mitversicherte Kinder", "Wartezeit bis ein Jahr, Freiwilligendienste; bis 27 Jahre"),
     "schluessel_privat": (True, "§ 1 Private Schlüssel", None),
     "schluessel_beruflich": (True, "§ 1 Berufliche Schlüssel", None),
     "schluessel_summe": ({"komfort": 10000, "premium": 100000, "premium-plus": ds * 1000000}[st], "§ 1 Schlüssel, Leistungsübersicht", "bis zur Deckungssumme" if pp else None),
     "internet": (True, "§ 1 Übertragung elektronischer Daten", None),
     "ehrenamt": (True, "§ 1 Ehrenamt und Freiwilligenarbeit", None),
     "fremde_hunde_pferde": (True, "§ 1 Hüten fremder Hunde oder Pferde", None),
     "immobilie_selbstgenutzt": (True, "§ 1 Haus- und Wohnungsbesitz", None),
     "vermietung": (not k, "§ 1 Vermietung", "nur Premium und Premium plus" if k else ("einzelne Wohnräume, Einliegerwohnungen, Eigentumswohnungen" if pr else "auch Ein-, Doppel- und Reihenhäuser")),
     "photovoltaik": (True, "§ 1 Photovoltaik- und Solaranlagen", "inkl. Steckersolargeräte"),
     "vermoegensschaeden": (ds * 1000000, "§ 1 Vermögensschäden", "kein Sublimit, bis zur Deckungssumme"),
     "selbstbehalt": (0, "§ 1 Selbstbeteiligung", "nur falls vereinbart (150 € wählbar)"),
     "allmaehlichkeit": (True, "§ 1 Allmählichkeitsschäden", None),
     "gewaesser": ("kleingebinde" if k else "kleingebinde+tank", "§ 1 Gewässerschäden", "Kleingebinde bis 200 l (gesamt 2.000 l)" + ("" if k else ("; Heizöltank bis 10.000 l" if pr else "; Heizöltank ohne Begrenzung"))),
     "kfz_klein": (True, "§ 1 nicht versicherungspflichtige Kfz", None),
     "fremde_kfz": (pp, "§ 1 Mallorca-Police" if pp else None, None if pp else "Mallorca-Deckung nur Premium plus"),
     "drohnen": (True, "§ 1 Luftfahrzeuge", {"komfort": "bis 250 g", "premium": "bis 500 g", "premium-plus": "bis 5 kg"}[st]),
     "wassersport": (True, "§ 1 Segel- und Wasserfahrzeuge", "eigene Segelboote ohne Motor nur Premium und Premium plus" if k else None),
     "ausland": ({"komfort": 1, "premium": 3, "premium-plus": 5}[st], "§ 1 Auslandsaufenthalt", "Europa unbegrenzt"),
     "regress_angehoerige": (True, "§ 1 Regressansprüche", "Regress von Sozialversicherungsträgern u. a. bei Personenschäden unter Mitversicherten"),
     "besserstellung_vorversicherer": (True, "§ 1 Besitzstandsgarantie", "Vorversicherergarantie") if pp else (False, None, "im Bedingungswerk nicht geregelt"),
     "innovationsklausel": (True, "§ 1 Innovationsgarantie", None),
     "mindeststandard_garantie": (True, "§ 1 Musterbedingungen", "Abweichungen von GDV-Musterbedingungen nur zum Vorteil"),
     "vorsorge": ("bis-deckungssumme", "§ 1 Vorsorgeversicherung", f"bis {ds} Mio. €"),
     "fortsetzung_tod": (False, "§ 1 Nachversicherung", "bis zur nächsten Beitragsfälligkeit"),
     "kuendigungsverzicht": (False, "§ 7 Kündigung nach Versicherungsfall", "beide Seiten können kündigen"),
     "transparenz_ein_werk": (True, None, "eine Kundeninformation je Tarif"),
     "transparenz_uebersicht": (True, "Leistungsübersicht MS 290", None),
     "transparenz_verstaendlich": ("gut", None, "persönliche Ansprache (Sie/wir)"),
    }

ITZ_SRC = dict(url="https://www.itzehoer.de/dokumente/produkte/haftpflicht-und-recht/fuer-privatpersonen/h-500-verbraucherinformationen-fuer-hafpflichtversicherungen_01-2024_mit_schutz.pdf", dokument="Itzehoer H 500 Verbraucherinformationen für private Haftpflichtversicherungen (AHB 2024, Besondere Bedingungen Teil C), Ausgabe 11.25; Folder A-05-000 11/2025", stand="11/2025", abgerufen="2026-12-16")
def itz(top):
    ds = 100 if top else 25
    return {
     "deckungssumme": (ds, "Folder A-05-000", "pauschal für Personen-, Sach- und Vermögensschäden"),
     "forderungsausfall": (True, "C 9.10", "Versicherungssumme 15 Mio. €"),
     "forderungsausfall_mindestschaden": (0, "C 9.10", "keine Mindestschadenhöhe"),
     "forderungsausfall_vorsatz": (False, "C 9.10.1", "bei Vorsatz nur Gewaltopferschutz für Personenschäden bis 50.000 €"),
     "mietsachen_beweglich": (True, "C 9.2, Folder", "150 € Selbstbeteiligung"),
     "mietsachen_beweglich_summe": (100000 if top else 50000, "Folder A-05-000", None),
     "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "C 9.1, C 9.2", None),
     "gefaelligkeit": (True, "C 9.7.1", None),
     "deliktunfaehige_kinder": (True, "C 9.7.2", "bis 100.000 €" if top else "bis 50.000 €"),
     "deliktunfaehige_erwachsene": (True, "C 9.7.2", "§§ 827, 828 BGB, alle mitversicherten Personen"),
     "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "C 2.1.4", "Wartezeit bis 15 Monate, Freiwilligendienste"),
     "schluessel_privat": (True, "C 9.6.1", None),
     "schluessel_beruflich": (True, "C 9.6", None),
     "schluessel_summe": (100000 if top else 50000, "C 9.6, Folder", None),
     "internet": (True, "C 3.8", None),
     "ehrenamt": (True, "C 3", None),
     "fremde_hunde_pferde": (True, "C 6.1.5", "Versicherungssumme 15 Mio. €"),
     "immobilie_selbstgenutzt": (True, "C 4.1.2", None),
     "vermietung": (True, "C 4.1", "Einliegerwohnung im selbstbewohnten Einfamilienhaus und eine weitere Wohnung"),
     "photovoltaik": (True, "C 4.1", "bis 30 kWp, Versicherungssumme 15 Mio. €"),
     "vermoegensschaeden": (ds * 1000000, "Folder A-05-000", "Deckungssumme pauschal auch für Vermögensschäden"),
     "selbstbehalt": (0, None, "keine allgemeine Selbstbeteiligung; 150 € bei geliehenen beweglichen Sachen"),
     "allmaehlichkeit": (True, "AHB 2024", "kein Ausschluss allmählicher Einwirkungen in AHB 2024"),
     "gewaesser": ("kleingebinde+tank", "C 5.3", "Kleingebinde bis 250 l (gesamt 2.000 l); Heizöltank bis " + ("10.000 l" if top else "3.000 l")),
     "kfz_klein": (True, "C 7", None),
     "fremde_kfz": (top, "C 9.12.4", "Mallorca-Deckung" if top else "nur TOP-Deckung"),
     "drohnen": (True, "C 7", "bis 5 kg" if top else "bis 500 g"),
     "wassersport": (True, "C 7.2.9", "eigene Paddel-, Ruder-, Surfboote; keine eigenen Segelboote"),
     "ausland": (1, "C 8.1", "Europa unbegrenzt"),
     "regress_angehoerige": (True, "C 2.3", "Regress von Sozialversicherungs-, Sozialhilfeträgern und Arbeitgebern" + ("; Personenschäden untereinander bis 100.000 €" if top else "")),
     "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt"),
     "innovationsklausel": (False, None, "im Bedingungswerk nicht geregelt"),
     "mindeststandard_garantie": (False, None, "im Bedingungswerk nicht geregelt"),
     "vorsorge": ("begrenzt", "AHB § 4 Ziff. 2", "200.000 € Personen-/Sachschäden, 5.000 € Vermögensschäden"),
     "fortsetzung_tod": (True, "C 2.4.1", "12 Monate"),
     "kuendigungsverzicht": (False, "C 23, AHB § 19", "Kündigung nach Versicherungsfall möglich"),
     "transparenz_ein_werk": (True, None, "AHB und Besondere Bedingungen in einer Verbraucherinformation"),
     "transparenz_uebersicht": (True, "Folder A-05-000", None),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ADACB_SRC = dict(url="https://www.adac.de/-/media/pdf/versicherungen/phv/adac_privathaftpflicht-versicherung-basis_informationsblatt_und_versicherungsdokumente_08_26.pdf", dokument="ADAC Privathaftpflicht-Versicherung Basis: Informationsblatt und Versicherungsdokumente", stand="08/2026", abgerufen="2026-12-16")
adac_basis = {
 "deckungssumme": (10, "Ziff. 6.1", "Jahreshöchstleistung 2-fach"),
 "forderungsausfall": (False, None, "im Bedingungswerk nicht geregelt"),
 "forderungsausfall_mindestschaden": ("entfaellt", None, None),
 "forderungsausfall_vorsatz": ("entfaellt", None, None),
 "mietsachen_beweglich": (False, None, "im Bedingungswerk nicht geregelt"),
 "mietsachen_beweglich_summe": ("entfaellt", None, None),
 "mietsachen_immobilie": ("wohnraum+urlaub-inventar", "3.2 E 6, E 7", "Mobiliar bis 30.000 € (100 € Selbstbeteiligung)"),
 "gefaelligkeit": (True, "3.2 E 3", "bis 30.000 €, 200 € Selbstbeteiligung"),
 "deliktunfaehige_kinder": (False, None, "im Bedingungswerk nicht geregelt"),
 "deliktunfaehige_erwachsene": (False, None, "im Bedingungswerk nicht geregelt"),
 "kinder_ausbildung": ("inkl-wartezeit-und-dienst", "3.3.2.1 (3)", "Nachwirkung bis ein Jahr, FSJ/FÖJ"),
 "schluessel_privat": (True, "3.2 E 8", "100 € Selbstbeteiligung"),
 "schluessel_beruflich": (False, "3.2 E 8.6", "berufliche Schlüssel ausgeschlossen"),
 "schluessel_summe": (30000, "3.2 E 8", "60.000 € je Jahr"),
 "internet": (True, "3.2 A 7", "bis 5 Mio. €"),
 "ehrenamt": (False, "3.1", "ehrenamtliche Tätigkeit nicht versichert"),
 "fremde_hunde_pferde": (True, "3.2 C 2", None),
 "immobilie_selbstgenutzt": (True, "B 1.1", None),
 "vermietung": (True, "B 2", "Vermietung einer Wohnung"),
 "photovoltaik": (False, None, "im Bedingungswerk nicht geregelt"),
 "vermoegensschaeden": (10000000, "Ziff. 13", "kein Sublimit, bis zur Deckungssumme"),
 "selbstbehalt": (0, None, "keine allgemeine Selbstbeteiligung; 100–200 € bei einzelnen Bausteinen"),
 "allmaehlichkeit": (True, "3.2 E 5.1", None),
 "gewaesser": ("kleingebinde", "3.2 E 12.1", "bis 100 l je Behälter, gesamt 1.000 l; Heizöltank ausgeschlossen"),
 "kfz_klein": (True, "3.2 D 2.1", None),
 "fremde_kfz": (False, None, "im Bedingungswerk nicht geregelt"),
 "drohnen": (False, "3.2 D 2.5", "nur Flugmodelle ohne Motor bis 5 kg"),
 "wassersport": (True, "3.2 D 2.3", "ohne Motor, keine Segelboote"),
 "ausland": (5, "3.2 E 1", "Europa unbegrenzt"),
 "regress_angehoerige": (True, "3.3.1.2", "Regress von Sozialversicherungsträgern wegen Personenschäden"),
 "besserstellung_vorversicherer": (False, None, "im Bedingungswerk nicht geregelt"),
 "innovationsklausel": (False, None, "im Bedingungswerk nicht geregelt"),
 "mindeststandard_garantie": (False, None, "im Bedingungswerk nicht geregelt"),
 "vorsorge": ("bis-deckungssumme", "Ziff. 4.3", None),
 "fortsetzung_tod": (False, None, "im Bedingungswerk nicht geregelt"),
 "kuendigungsverzicht": (False, "Ziff. 19", "Kündigung nach Versicherungsfall möglich"),
 "transparenz_ein_werk": (True, None, "Informationsblatt und alle Bedingungen in einem Dokument"),
 "transparenz_uebersicht": (True, "Besondere Informationen", None),
 "transparenz_verstaendlich": ("mittel", None, None),
}

TARIFE = [
 T(id="huk-coburg-phv-basis", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Privat-Haftpflicht", tarif="Basis", stufe="basis", quelle=HUK_SRC, k=huk_basis),
 T(id="huk-coburg-phv-classic", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Privat-Haftpflicht", tarif="Classic", stufe="komfort", quelle=HUK_SRC, k=huk_classic),
 T(id="huk-coburg-phv-classic-plus", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Privat-Haftpflicht", tarif="Classic mit PLUS", stufe="premium", quelle=HUK_SRC, k=huk_plus),
 T(id="vrk-phv-basis", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Privat-Haftpflichtversicherung", tarif="Basis", stufe="basis", quelle=VRK_SRC, k=vrk_basis, hinweis="Versicherer im Raum der Kirchen (HUK-COBURG-Gruppe); Abschluss für Mitarbeitende in Kirche, Diakonie und Caritas."),
 T(id="vrk-phv-classic", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Privat-Haftpflichtversicherung", tarif="Classic", stufe="komfort", quelle=VRK_SRC, k=vrk_classic, hinweis="Versicherer im Raum der Kirchen (HUK-COBURG-Gruppe); Abschluss für Mitarbeitende in Kirche, Diakonie und Caritas."),
 T(id="vrk-phv-classic-plus", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Privat-Haftpflichtversicherung", tarif="Classic mit PH PLUS", stufe="premium", quelle=VRK_SRC, k=vrk_plus, hinweis="Versicherer im Raum der Kirchen (HUK-COBURG-Gruppe); Abschluss für Mitarbeitende in Kirche, Diakonie und Caritas."),
 T(id="continentale-phv-xl", gesellschaft="continentale-sachversicherung", anbieter="Continentale", produkt="ProtectionPlus Privathaftpflicht", tarif="XL", stufe="basis", quelle=CONXL_SRC, k=con("xl"), hinweis="Bewertet mit der kleinsten wählbaren Deckungssumme 5 Mio. €; ab 15 Mio. € entfällt die Deckelung durch den Mindeststandard."),
 T(id="continentale-phv-xxl", gesellschaft="continentale-sachversicherung", anbieter="Continentale", produkt="ProtectionPlus Privathaftpflicht", tarif="XXL", stufe="komfort", quelle=CONXXL_SRC, k=con("xxl"), hinweis="Bewertet mit der kleinsten wählbaren Deckungssumme 5 Mio. €; ab 15 Mio. € entfällt die Deckelung durch den Mindeststandard."),
 T(id="continentale-phv-top", gesellschaft="continentale-sachversicherung", anbieter="Continentale", produkt="ProtectionPlus Privathaftpflicht", tarif="TOP", stufe="premium", quelle=CONTOP_SRC, k=con("top")),
 T(id="adac-phv-exklusiv", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Privathaftpflicht-Versicherung", tarif="Exklusiv", stufe="premium", quelle=ADAC_SRC, k=adac),
 T(id="allianz-phv-komfort", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Privat-Haftpflichtversicherung", tarif="Komfort", stufe="komfort", quelle=ALLIANZ_SRC, k=allianz, hinweis="Bedingungsfassung 10/2019; aktuelle Tarife Premium noch nicht erfasst."),
 T(id="allianz-phv-smart", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Privat-Haftpflichtversicherung", tarif="Smart", stufe="basis", quelle=ALLIANZ_SMART_SRC, k=allianz_smart, hinweis="Bedingungsfassung 10/2019; Deckungssumme steht im Versicherungsschein."),
 T(id="wuerttembergische-phv-premiumschutz", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Privat-Haftpflichtversicherung", tarif="PremiumSchutz", stufe="premium", quelle=WUE_SRC, k=wue),
 T(id="wuerttembergische-phv-kompakt", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Privat-Haftpflichtversicherung", tarif="Kompakt", stufe="basis", quelle=WUEK_SRC, k=wue_kompakt),
 T(id="gev-phv-careplus-max", gesellschaft="grundeigentumer-versicherung", anbieter="GEV", produkt="Privathaftpflicht CarePlus", tarif="Max", stufe="premium", quelle=GEVM_SRC, k=gev_max, hinweis="Löst den früheren Tarif Protect+ Premium ab; Deckungssumme bis 100 Mio. € wählbar."),
 T(id="verti-phv-klassik", gesellschaft="verti-versicherung", anbieter="Verti", produkt="Privathaftpflicht", tarif="Klassik", stufe="komfort", quelle=VERTI_SRC, k=verti),
 T(id="verti-phv-premium", gesellschaft="verti-versicherung", anbieter="Verti", produkt="Privathaftpflicht", tarif="Premium", stufe="premium", quelle=VERTI_SRC, k=verti_premium, hinweis="Klassik-Bedingungen plus Leistungserweiterungen P1–P4 der Premium-Produktlinie."),
 T(id="haftpflichtkasse-phv-einfach-gut", gesellschaft="haftpflichtkasse", anbieter="Die Haftpflichtkasse", produkt="Privathaftpflicht", tarif="Einfach Gut", stufe="basis", quelle=HK_SRC, k=hk_gut),
 T(id="haftpflichtkasse-phv-einfach-besser", gesellschaft="haftpflichtkasse", anbieter="Die Haftpflichtkasse", produkt="Privathaftpflicht", tarif="Einfach Besser", stufe="komfort", quelle=HK_SRC, k=hk_besser),
 T(id="haftpflichtkasse-phv-einfach-komplett", gesellschaft="haftpflichtkasse", anbieter="Die Haftpflichtkasse", produkt="Privathaftpflicht", tarif="Einfach Komplett", stufe="premium", quelle=HK_SRC, k=hk_komplett),
 T(id="bayerische-phv-smart", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Private Haftpflichtversicherung", tarif="Smart", stufe="basis", quelle=BAY_SRC, k=bay("smart")),
 T(id="bayerische-phv-komfort", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Private Haftpflichtversicherung", tarif="Komfort", stufe="komfort", quelle=BAY_SRC, k=bay("komfort")),
 T(id="bayerische-phv-prestige", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Private Haftpflichtversicherung", tarif="Prestige", stufe="premium", quelle=BAY_SRC, k=bay("prestige")),
 T(id="bayerische-phv-prestige-plus", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Private Haftpflichtversicherung", tarif="Prestige Plus", stufe="premium", quelle=BAY_SRC, k=bay("prestige-plus")),
 T(id="zurich-phv-privatschutz-basis", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="PrivatSchutz", tarif="Basis", stufe="basis", quelle=ZUR_SRC, k=zur(False)),
 T(id="zurich-phv-privatschutz-top", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="PrivatSchutz", tarif="Top", stufe="premium", quelle=ZUR_SRC, k=zur(True)),
 T(id="ammerlaender-phv-excellent", gesellschaft="ammerlander-versicherung", anbieter="Ammerländer", produkt="Privathaftpflichtversicherung", tarif="Excellent", stufe="premium", quelle=AMM_SRC, k=amm),
 T(id="vpv-phv-kompakt", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Privathaftpflichtversicherung", tarif="Kompakt", stufe="basis", quelle=VPV_SRC, k=vpv_k),
 T(id="vpv-phv-exklusiv", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Privathaftpflichtversicherung", tarif="Exklusiv", stufe="premium", quelle=VPV_SRC, k=vpv_e),
 T(id="interrisk-phv-xl", gesellschaft="interrisk-versicherung", anbieter="InterRisk", produkt="Privathaftpflichtversicherung", tarif="XL", stufe="komfort", quelle=IR_SRC, k=interrisk_xl),
 T(id="interrisk-phv-xxl", gesellschaft="interrisk-versicherung", anbieter="InterRisk", produkt="Privathaftpflichtversicherung", tarif="XXL", stufe="premium", quelle=IRX_SRC, k=interrisk_xxl),
 T(id="bgv-phv-basis", gesellschaft="bgv-versicherung-ag", anbieter="BGV", produkt="Privathaftpflichtversicherung", tarif="Basis", stufe="basis", quelle=BGV_SRC, k=bgv("basis")),
 T(id="bgv-phv-klassik", gesellschaft="bgv-versicherung-ag", anbieter="BGV", produkt="Privathaftpflichtversicherung", tarif="Klassik", stufe="komfort", quelle=BGV_SRC, k=bgv("klassik")),
 T(id="bgv-phv-exklusiv", gesellschaft="bgv-versicherung-ag", anbieter="BGV", produkt="Privathaftpflichtversicherung", tarif="Exklusiv", stufe="premium", quelle=BGV_SRC, k=bgv("exklusiv")),
 T(id="uelzener-phv", gesellschaft="uelzener-allgemeine-versicherung", anbieter="Uelzener", produkt="Privat-Haftpflicht-Versicherung", tarif="BHAFPr 2024", stufe="komfort", quelle=UEL_SRC, k=uelzener),
 T(id="interlloyd-phv-classic", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Privathaftpflicht", tarif="Classic", stufe="komfort", quelle=ILL_SRC, k=ill("classic"), hinweis="Werte aus der Leistungsübersicht; Zuordnung einzelner Spalten noch prüfen."),
 T(id="interlloyd-phv-eurosecure-plus", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Privathaftpflicht", tarif="Eurosecure Plus", stufe="premium", quelle=ILL_SRC, k=ill("eurosecure-plus"), hinweis="Werte aus der Leistungsübersicht; Zuordnung einzelner Spalten noch prüfen."),
 T(id="interlloyd-phv-infinitus", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Privathaftpflicht", tarif="Infinitus", stufe="premium", quelle=ILL_SRC, k=ill("infinitus"), hinweis="Werte aus der Leistungsübersicht; Zuordnung einzelner Spalten noch prüfen."),
 T(id="gev-phv-careplus-smart", gesellschaft="grundeigentumer-versicherung", anbieter="GEV", produkt="Privathaftpflicht CarePlus", tarif="Smart", stufe="basis", quelle=GEVS_SRC, k=gev_smart, hinweis="Löst den früheren Tarif Protect Basis ab; Deckungssumme wählbar."),
 T(id="universa-phv-flexxprotect-easy", gesellschaft="universa-allgemeine-versicherung", anbieter="uniVersa", produkt="PHV FLEXXprotect", tarif="easy", stufe="basis", quelle=UNI_SRC, k=universa_easy),
 T(id="universa-phv-flexxprotect-allround", gesellschaft="universa-allgemeine-versicherung", anbieter="uniVersa", produkt="PHV FLEXXprotect", tarif="allround", stufe="komfort", quelle=UNIA_SRC, k=universa_allround),
 T(id="universa-phv-flexxprotect-best", gesellschaft="universa-allgemeine-versicherung", anbieter="uniVersa", produkt="PHV FLEXXprotect", tarif="best", stufe="premium", quelle=UNIB_SRC, k=universa_best),
 T(id="wuerttembergische-phv-komfort", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Privat-Haftpflichtversicherung", tarif="Komfort", stufe="komfort", quelle=WUEKO_SRC, k=wue_komfort),
 T(id="alte-leipziger-phv-compact", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Privathaftpflicht", tarif="compact", stufe="basis", quelle=AL_SRC, k=al("compact"), hinweis="Werte aus dem Deklarationsvergleich; Bedingungstext noch nicht ausgewertet."),
 T(id="alte-leipziger-phv-classic", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Privathaftpflicht", tarif="classic", stufe="komfort", quelle=AL_SRC, k=al("classic"), hinweis="Werte aus dem Deklarationsvergleich; Bedingungstext noch nicht ausgewertet."),
 T(id="alte-leipziger-phv-comfort", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Privathaftpflicht", tarif="comfort", stufe="premium", quelle=AL_SRC, k=al("comfort"), hinweis="Werte aus dem Deklarationsvergleich; Bedingungstext noch nicht ausgewertet."),
 T(id="lvm-phv-komfort", gesellschaft="lvm-sach", anbieter="LVM", produkt="Privat-Haftpflichtversicherung", tarif="Komfort", stufe="komfort", quelle=LVMK_SRC, k=lvm(False)),
 T(id="lvm-phv-premium", gesellschaft="lvm-sach", anbieter="LVM", produkt="Privat-Haftpflichtversicherung", tarif="Premium", stufe="premium", quelle=LVMP_SRC, k=lvm(True)),
 T(id="gev-phv-top", gesellschaft="grundeigentumer-versicherung", anbieter="GEV", produkt="Privathaftpflicht CarePlus", tarif="Top", stufe="komfort", quelle=GEVT_SRC, k=gev_top),
 T(id="sparkassen-direkt-phv-basis", gesellschaft="s-direktversicherung", anbieter="Sparkassen DirektVersicherung", produkt="Privathaftpflichtversicherung", tarif="HaftpflichtBasis", stufe="basis", quelle=SDV_SRC, k=sdv(False)),
 T(id="sparkassen-direkt-phv-plusprotect", gesellschaft="s-direktversicherung", anbieter="Sparkassen DirektVersicherung", produkt="Privathaftpflichtversicherung", tarif="HaftpflichtPlusProtect", stufe="premium", quelle=SDV_SRC, k=sdv(True)),
 T(id="neodigital-phv-neo-s", gesellschaft="neodigital-versicherung", anbieter="Neodigital", produkt="Privathaftpflicht", tarif="NEO S", stufe="basis", quelle=NEOS_SRC, k=neo_s_k),
 T(id="neodigital-phv-neo-m", gesellschaft="neodigital-versicherung", anbieter="Neodigital", produkt="Privathaftpflicht", tarif="NEO M", stufe="komfort", quelle=NEOM_SRC, k=neo_m),
 T(id="neodigital-phv-neo-l", gesellschaft="neodigital-versicherung", anbieter="Neodigital", produkt="Privathaftpflicht", tarif="NEO L", stufe="premium", quelle=NEOL_SRC, k=neo_l_k),
 T(id="devk-phv-basis", gesellschaft="devk-allgemeine-versicherung", anbieter="DEVK", produkt="Privathaftpflichtversicherung", tarif="Basis", stufe="basis", quelle=DEVK_SRC, k=devk("basis"), hinweis="Werte aus der Produktübersicht der Kundeninformation."),
 T(id="devk-phv-komfort", gesellschaft="devk-allgemeine-versicherung", anbieter="DEVK", produkt="Privathaftpflichtversicherung", tarif="Komfort", stufe="komfort", quelle=DEVK_SRC, k=devk("komfort"), hinweis="Werte aus der Produktübersicht der Kundeninformation."),
 T(id="devk-phv-premium", gesellschaft="devk-allgemeine-versicherung", anbieter="DEVK", produkt="Privathaftpflichtversicherung", tarif="Premium", stufe="premium", quelle=DEVK_SRC, k=devk("premium"), hinweis="Werte aus der Produktübersicht der Kundeninformation."),
 T(id="gothaer-phv-privat-kompakt-spar", gesellschaft="gothaer-allgemeine-ag", anbieter="Gothaer", produkt="Privat Kompakt Privathaftpflicht", tarif="Spar", stufe="basis", quelle=GOTS_SRC, k=gothaer_spar),
 T(id="gothaer-phv-privat-kompakt-basis", gesellschaft="gothaer-allgemeine-ag", anbieter="Gothaer", produkt="Privat Kompakt Privathaftpflicht", tarif="Basis", stufe="komfort", quelle=GOTB_SRC, k=gothaer_basis),
 T(id="gothaer-phv-privat-kompakt-premium", gesellschaft="gothaer-allgemeine-ag", anbieter="Gothaer", produkt="Privat Kompakt Privathaftpflicht", tarif="Premium", stufe="premium", quelle=GOT_SRC, k=gothaer),
 T(id="wgv-phv-basis", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Privathaftpflicht", tarif="BASIS", stufe="basis", quelle=WGV_SRC, k=wgv("basis")),
 T(id="wgv-phv-optimal", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Privathaftpflicht", tarif="OPTIMAL", stufe="komfort", quelle=WGV_SRC, k=wgv("optimal")),
 T(id="wgv-phv-plus", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Privathaftpflicht", tarif="PLUS", stufe="premium", quelle=WGV_SRC, k=wgv("plus")),
 T(id="nuernberger-phv-kompakt", gesellschaft="nurnberger-allgemeine", anbieter="Nürnberger", produkt="Privathaftpflichtversicherung Private Line", tarif="Kompakt", stufe="basis", quelle=NUE_SRC, k=nue("kompakt"), hinweis="Werte aus der Produktübersicht AH204 (05/2025) und den Bedingungen PHV 23 (Fassung 2023.07)."),
 T(id="nuernberger-phv-komfort", gesellschaft="nurnberger-allgemeine", anbieter="Nürnberger", produkt="Privathaftpflichtversicherung Private Line", tarif="Komfort", stufe="komfort", quelle=NUE_SRC, k=nue("komfort"), hinweis="Werte aus der Produktübersicht AH204 (05/2025) und den Bedingungen PHV 23 (Fassung 2023.07)."),
 T(id="nuernberger-phv-premium", gesellschaft="nurnberger-allgemeine", anbieter="Nürnberger", produkt="Privathaftpflichtversicherung Private Line", tarif="Premium", stufe="premium", quelle=NUE_SRC, k=nue("premium"), hinweis="Werte aus der Produktübersicht AH204 (05/2025) und den Bedingungen PHV 23 (Fassung 2023.07)."),
 T(id="signal-iduna-phv-pur", gesellschaft="signal-iduna-allgemeine", anbieter="SIGNAL IDUNA", produkt="Privathaftpflichtversicherung", tarif="Pur", stufe="basis", quelle=SIP_SRC, k=si("pur"), hinweis="Sublimits und Deckungssummen laut Tarifvergleich der Produktseite; Bedingungstext VPH 2018 (03.2025)."),
 T(id="signal-iduna-phv-basis", gesellschaft="signal-iduna-allgemeine", anbieter="SIGNAL IDUNA", produkt="Privathaftpflichtversicherung", tarif="Basis", stufe="komfort", quelle=SIB_SRC, k=si("basis"), hinweis="Sublimits und Deckungssummen laut Tarifvergleich der Produktseite; Bedingungstext VPH 2018 (03.2025)."),
 T(id="signal-iduna-phv-premium", gesellschaft="signal-iduna-allgemeine", anbieter="SIGNAL IDUNA", produkt="Privathaftpflichtversicherung", tarif="Premium", stufe="premium", quelle=SIX_SRC, k=si("premium"), hinweis="Sublimits und Deckungssummen laut Tarifvergleich der Produktseite; Bedingungstext VPH 2018 (03.2025)."),
 T(id="ruv-phv-classic", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="PrivatPolice Privathaftpflicht", tarif="classic", stufe="basis", quelle=RUVC_SRC, k=ruv("classic"), hinweis="Deckungssummen laut Produktseite; Sublimits und Bausteinumfang laut Leistungsübersicht 01/2023 (dvrb.de), da die Bedingungen 07/2026 keine Summen nennen."),
 T(id="ruv-phv-comfort", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="PrivatPolice Privathaftpflicht", tarif="comfort", stufe="komfort", quelle=RUVK_SRC, k=ruv("comfort"), hinweis="Deckungssummen laut Produktseite; Sublimits und Bausteinumfang laut Leistungsübersicht 01/2023 (dvrb.de), da die Bedingungen 07/2026 keine Summen nennen."),
 T(id="ruv-phv-premium", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="PrivatPolice Privathaftpflicht", tarif="premium", stufe="premium", quelle=RUVP_SRC, k=ruv("premium"), hinweis="Deckungssummen laut Produktseite; Sublimits und Bausteinumfang laut Leistungsübersicht 01/2023 (dvrb.de), da die Bedingungen 07/2026 keine Summen nennen."),
 T(id="vhv-phv-klassik-garant", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Privat-Haftpflichtversicherung", tarif="KLASSIK-GARANT", stufe="komfort", quelle=VHV_SRC, k=vhv(False)),
 T(id="vhv-phv-klassik-garant-exklusiv", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Privat-Haftpflichtversicherung", tarif="KLASSIK-GARANT mit EXKLUSIV", stufe="premium", quelle=VHV_SRC, k=vhv(True), hinweis="KLASSIK-GARANT mit Zusatzbaustein EXKLUSIV."),
 T(id="arag-phv-basis", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Privathaftpflicht-Schutz", tarif="Basis", stufe="basis", quelle=ARAG_SRC, k=arag("basis")),
 T(id="arag-phv-komfort", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Privathaftpflicht-Schutz", tarif="Komfort", stufe="komfort", quelle=ARAG_SRC, k=arag("komfort")),
 T(id="arag-phv-premium", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Privathaftpflicht-Schutz", tarif="Premium", stufe="premium", quelle=ARAG_SRC, k=arag("premium")),
 T(id="vgh-phv-basis", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Privat-Haftpflichtversicherung", tarif="PHV Basis", stufe="basis", quelle=VGH_SRC, k=vgh("basis")),
 T(id="vgh-phv-komfort", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Privat-Haftpflichtversicherung", tarif="PHV Komfort", stufe="komfort", quelle=VGH_SRC, k=vgh("komfort")),
 T(id="vgh-phv-premium", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Privat-Haftpflichtversicherung", tarif="PHV Premium", stufe="premium", quelle=VGH_SRC, k=vgh("premium")),
 T(id="hansemerkur-phv-komfort", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Privat-Haftpflichtversicherung", tarif="Komfort", stufe="basis", quelle=HM_SRC("komfort"), k=hm("komfort")),
 T(id="hansemerkur-phv-premium", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Privat-Haftpflichtversicherung", tarif="Premium", stufe="komfort", quelle=HM_SRC("premium"), k=hm("premium")),
 T(id="hansemerkur-phv-premium-plus", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Privat-Haftpflichtversicherung", tarif="Premium plus", stufe="premium", quelle=HM_SRC("premium-plus"), k=hm("premium-plus")),
 T(id="itzehoer-phv-komfort", gesellschaft="itzehoer-versicherung", anbieter="Itzehoer", produkt="Privat-Haftpflichtversicherung", tarif="KOMFORT", stufe="komfort", quelle=ITZ_SRC, k=itz(False)),
 T(id="itzehoer-phv-top", gesellschaft="itzehoer-versicherung", anbieter="Itzehoer", produkt="Privat-Haftpflichtversicherung", tarif="TOP", stufe="premium", quelle=ITZ_SRC, k=itz(True)),
 T(id="adac-phv-basis", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Privathaftpflicht-Versicherung", tarif="Basis", stufe="basis", quelle=ADACB_SRC, k=adac_basis),
 T(id="mecklenburgische-phv", gesellschaft="mecklenburgische-versicherung", anbieter="Mecklenburgische", produkt="Privat-Haftpflichtversicherung", tarif="Grunddeckung", stufe="komfort", quelle=MECK_SRC, k=meck, hinweis="Ohne Zusatzbausteine Eigenschäden (Forderungsausfall) und Kraftfahrzeuge."),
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
