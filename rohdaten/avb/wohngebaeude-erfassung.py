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

HUK_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_wohngebaudeversicherung.pdf",
               dokument="Versicherungsbedingungen für die HUK-Wohngebäudeversicherung, VGB 2026 (HS61126)", stand="2026-06", abgerufen="2026-12-16")
def huk(st):
    c = st in ("classic", "plus"); p = st == "plus"
    return {
     "ueberspannung": (True, "A 2.2.2", None),
     "ableitungsrohre": (False, "A 3.4.2", "nur mit Baustein Rohre (nur Classic), bis 30.000 € je Jahr, 500 € Selbstbeteiligung"),
     "rohre_ausserhalb": (False, "A 3.4.2", "nur mit Baustein Rohre (nur Classic)"),
     "photovoltaik": (True, "A 1.1 d", "auf dem Dach oder im Baukörper; Ertragsausfall nur mit Abschnitt E"),
     "waermepumpe": (True, "A 1.1 c, d", "Wallbox fest verbunden, nicht gewerblich"),
     "nebengebaeude": (True, "A 1.1 b, c", "Nebengebäude bis 30 m², Garagen im Umkreis von 3 km" + ("; Gewächshäuser bis 3.000 € (WG PLUS)" if p else "")),
     "verstopfung": (False, "A 3.1.7", "nur nach Rohrbruch- oder Frostschaden"),
     "regenfallrohre": (True, "A 3.2.9", None),
     "tierbiss": (c, "A 3.3.2" + (", A 3.4.1 c" if p else "") if c else "A 3.3.2 (nur Classic)", ("an elektrischen Leitungen" + ("; Wildtiere an Dämmung (WG PLUS)" if p else "")) if c else None),
     "graffiti": (p, "A 3.4.1 g" + ("" if p else " (nur WG PLUS)"), None),
     "sengschaeden": (True, "A 2.2.8", None),
     "rauch_russ": (True, "A 2.2.9", None),
     "anprall": (True, "A 2.2.7", "nicht durch eigene Fahrzeuge"),
     "baeume": (p, "A 3.4.1 j" + ("" if p else " (nur WG PLUS)"), "Wiederanpflanzung bis 25.000 €" if p else None),
     "elementar": (False, "A 2.5.1", "Elementarschutz Classic nur gegen Zusatzbeitrag; ohne ihn Elementarschutz Basis mit 100.000 € Selbstbeteiligung"),
     "mietausfall": (30 if c else 0, "A 3.3.4" if c else "A 3.3.4 (nur Classic)", "Mietwert und Mietausfall bis 30 Monate" if c else "nicht versichert"),
     "aufraeumkosten": (100, "A 3.1.1; B 1.1.2 g", "keine eigene Grenze"),
     "mehrkosten_behoerde": (100, "A 3.2.5", "keine eigene Grenze"),
     "ableitungsrohre_summe": EF,
     "ueberspannung_summe": (100, "A 2.2.2", "keine eigene Grenze"),
     "hotelkosten": (365 if c else 0, "A 3.3.4 b", "bis 1 Jahr, höchstens 200 € je Tag" if c else "nur Classic"),
     "grobe_fahrlaessigkeit": (100, "A 1.2.3", "voller Verzicht bei Herbeiführung, nicht bei Obliegenheiten"),
     "unterversicherungsverzicht": (True, "B 1.1.1", "keine Versicherungssumme für das Gebäude, daher keine Unterversicherung"),
     "selbstbehalt": (O, "A 1.2.5 b", "Höhe laut Versicherungsschein"),
     "innovationsklausel": (True, "A 3.2.15", "ohne Elementar, WG PLUS und Bausteine D–F"),
     "mindeststandard_garantie": (False, None, NG + "?"),
     "besserstellung_vorversicherer": (False, "A 3.2.2", "nur risikoloser Versichererwechsel bei unklarem Schadenzeitpunkt"),
     "vorsorge": (True, "A 3.2.14", None),
     "kuendigungsverzicht": (False, "C 1.5?", "wie Hausrat: beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Basis, Classic und Bausteine in einem Bedingungswerk"),
     "transparenz_uebersicht": (False, None, "keine Summentabelle im Bedingungswerk"),
     "transparenz_verstaendlich": ("gut", None, "Frage-Antwort-Aufbau in Sie-Form"),
    }

VGH_SRC = dict(url="https://www.vgh.de/export/sites/vgh/_resources/downloads/pdf/privat_versicherungen/bauenundwohnen/vgh_leistungsuebersicht_wohngebaeudeversicherung.pdf",
               dokument="VGH Leistungsübersicht Wohngebäudeversicherung M1 1.125 (10.24) und VGB 2024 (FS 3.85 05.24)", stand="2025-01", abgerufen="2026-12-16")
def vgh(st):
    i = ["basis", "komfort", "premium"].index(st)
    V = lambda *w: w[i]
    ko = i >= 1; pr = i == 2
    return {
     "ueberspannung": (ko, "Leistungsübersicht S. 1; " + V("A-2.4.3", "B-1.12", "B-2.22"), None if ko else "im Basis-Tarif ausgeschlossen"),
     "ableitungsrohre": (ko, "Leistungsübersicht S. 2", V("nur Baustein Ableitungsrohre, bis 10.000 €", "Grund- und Regenwasserrohre im Erdreich bis 10.000 €", "Grund- und Regenwasserrohre im Erdreich")),
     "rohre_ausserhalb": (False, "Leistungsübersicht S. 4", "nur Baustein Ableitungsrohre außerhalb des Gebäudes, bis 10.000 €"),
     "photovoltaik": (True, "Leistungsübersicht S. 1", "außen angebrachte Anlagen der erneuerbaren Energien; Allgefahrendeckung per Baustein"),
     "waermepumpe": (True, "Leistungsübersicht S. 1", "Wärmepumpenanlagen und Wallboxen"),
     "nebengebaeude": (True, "Leistungsübersicht S. 1", "Garagen und Carports; Nebengebäude bis 100 m² und 100.000 €"),
     "verstopfung": (pr, "Leistungsübersicht S. 2; B-2.37" if pr else "B-2.37 (nur Premium)", None),
     "regenfallrohre": (True, "Leistungsübersicht S. 1", "Wasseraustritt aus Grund- und Regenwasserrohren"),
     "tierbiss": (pr, "Leistungsübersicht S. 3", "Wildtiere bis 10.000 € je Versicherungsperiode" if pr else "nur Premium"),
     "graffiti": (pr, "Leistungsübersicht S. 3", "250 € Selbstbeteiligung" if pr else "nur Premium"),
     "sengschaeden": (pr, "Leistungsübersicht S. 1; " + ("B-2.30" if pr else "A-2.4.2"), None if pr else "ausgeschlossen, nur Premium"),
     "rauch_russ": (ko, "Leistungsübersicht S. 1", None if ko else "nur Komfort und Premium"),
     "anprall": (ko, "Leistungsübersicht S. 1", V("nur Komfort und Premium", "bis 10.000 €", None)),
     "baeume": (pr, "Leistungsübersicht S. 2", "bis 10.000 €" if pr else "nur Premium"),
     "elementar": (True, "Leistungsübersicht S. 2, 4", "Starkregen und Rückstau in allen Tarifen; weitere Naturgefahren immer mitversichert, abwählbar"),
     "mietausfall": (V(12, 24, 36), "Leistungsübersicht S. 4", None),
     "aufraeumkosten": (V(pz(50000), pz(100000), 100), "Leistungsübersicht S. 1", V("bis 50.000 €", "bis 100.000 €", "ohne eigene Grenze")),
     "mehrkosten_behoerde": (V(pz(50000), pz(100000), 100), "Leistungsübersicht S. 1", V("bis 50.000 € gemeinsam mit Aufräumkosten", "bis 100.000 € gemeinsam mit Aufräumkosten", "ohne eigene Grenze")),
     "ableitungsrohre_summe": (V("entfaellt", 10000, REF_WERT), None if i == 0 else "Leistungsübersicht S. 2", V(None, None, "ohne Betragsgrenze in der Übersicht?")),
     "ueberspannung_summe": (100 if ko else "entfaellt", "Leistungsübersicht S. 1" if ko else None, "keine eigene Grenze" if ko else None),
     "hotelkosten": (365 if pr else 0, "Leistungsübersicht S. 2", "bis 1 Jahr, 200 € je Tag" if pr else "nur Premium"),
     "grobe_fahrlaessigkeit": (V(0, pz(10000), 100), "Leistungsübersicht S. 4", V("kein Verzicht", "bis 10.000 €", None)),
     "unterversicherungsverzicht": (True, "A-13?", "Verzicht auf Einwand der Unterversicherung bei Wert 1914?"),
     "selbstbehalt": (O, "A-14", "Höhe laut Versicherungsschein"),
     "innovationsklausel": (False, None, NG),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, "Leistungsübersicht S. 4", "nur unklarer Schadenzeitpunkt nach Versichererwechsel"),
     "vorsorge": (ko, "Leistungsübersicht S. 4", "bis Ende der Versicherungsperiode" if ko else "nur Komfort und Premium"),
     "kuendigungsverzicht": (False, "C-2.2?", "Kündigung nach Versicherungsfall geregelt"),
     "transparenz_ein_werk": (True, None, "Basis, Komfort und Premium in den VGB 2024"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht mit allen Tarifen"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

WUE_SRC = dict(url="https://www.wuerttembergische.de/wohnen/wohngebaeudeversicherung/",
               dokument="Württembergische Wohngebäude: VGB 2025 (1060) mit BB Kompakt (1181), KomfortSchutz (1182), PremiumSchutz (1183), Stand 01.03.2025", stand="2025-03", abgerufen="2026-12-16")
def wue(st):
    i = ["kompakt", "komfort", "premium"].index(st)
    V = lambda *w: w[i]
    ko = i >= 1; pr = i == 2
    bb = V("BB 1181", "BB 1182", "BB 1183")
    return {
     "ueberspannung": (True, "VGB § 2 Nr. 3b", None),
     "ableitungsrohre": (False, bb + " Abschnitt III", "nur wenn vereinbart, bis zum vereinbarten Betrag"),
     "rohre_ausserhalb": (False, bb + " Abschnitt III", "nur wenn vereinbart"),
     "photovoltaik": (False, bb, "nur wenn im Versicherungsschein benannt; Baustein Photovoltaik (1024)"),
     "waermepumpe": (True, bb, V("als Grundstücksbestandteil, zusammen bis 5.000 €", "als Grundstücksbestandteil; Diebstahl bis 10.000 €", "als Grundstücksbestandteil; Diebstahl bis 50.000 €")),
     "nebengebaeude": (False, bb, "nur freistehende Nebengebäude bis 40 m², bis 50.000 €; Garagen und Carports nur wenn benannt"),
     "verstopfung": (pr, bb, V(None, "nur wenn ursächlich für Leitungswasserschaden, bis 1.000 €", "bis 2.500 €")),
     "regenfallrohre": (True, "VGB § 3 Nr. 3g", "innen verlegte Regenableitungsrohre"),
     "tierbiss": (ko, bb, V(None, "Marder und Kleinnager an Elektrik bis 2.500 €", "Marder und Kleinnager an Elektrik bis 10.000 €")),
     "graffiti": (ko, bb, V(None, "mut- und böswillige Beschädigung bis 10.000 €", "bis 25.000 €")),
     "sengschaeden": (ko, bb if ko else "VGB § 2 Nr. 9b", None if ko else "ausgeschlossen"),
     "rauch_russ": (ko, bb, None if ko else NG),
     "anprall": (True, bb, None),
     "baeume": (ko, bb, V(None, "Aufräumung und Wiederaufforstung je 10.000 €", "ohne eigene Grenze")),
     "elementar": (False, "VGB § 4", "nur wenn vereinbart"),
     "mietausfall": (V(12, 24, 36), bb, None),
     "aufraeumkosten": (V(pz(25000), 100, 100), bb, V("Sammelgrenze 25.000 € mit Mehrkosten", "Sammelgrenze 100 % der Versicherungssumme", "Sammelgrenze 100 % der Versicherungssumme")),
     "mehrkosten_behoerde": (V(pz(25000), 100, 100), bb, V("Sammelgrenze 25.000 € mit Aufräumkosten", "Sammelgrenze 100 % der Versicherungssumme", "Sammelgrenze 100 % der Versicherungssumme")),
     "ableitungsrohre_summe": EF,
     "ueberspannung_summe": (100, "VGB § 2 Nr. 3", "keine eigene Grenze"),
     "hotelkosten": (V(180, 365, 730), bb, V("bis 6 Monate, 150 € je Tag", "bis 12 Monate, 250 € je Tag", "bis 2 Jahre, 250 € je Tag")),
     "grobe_fahrlaessigkeit": (V(0, 100, 100), bb if ko else "VGB § 27 Nr. 3a", V("Kürzung nach Schwere des Verschuldens", "voller Verzicht bei Herbeiführung", "voller Verzicht bei Herbeiführung")),
     "unterversicherungsverzicht": (True, "VGB § 11 Nr. 2a", "bei Versicherungssumme Wert 1914"),
     "selbstbehalt": (0, bb, "nur wenn vereinbart"),
     "innovationsklausel": (ko, bb if ko else None, "Update-Garantie für 5 Jahre ab Vertragsbeginn" if ko else NG),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (pr, bb, V(None, "nur Sofort-Schutz (Differenzdeckung)", "Leistung nach den Bedingungen des Vorvertrags, Schaden bis 5 Jahre nach Beginn")),
     "vorsorge": (False, "VGB § 11 Nr. 2c", "wertsteigernde Maßnahmen sind anzuzeigen"),
     "kuendigungsverzicht": (False, "VGB § 34", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "VGB plus Besondere Bedingungen je Tarif"),
     "transparenz_uebersicht": (False, None, "Produktseite mit Teilübersicht, keine vollständige Summentabelle"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

VHV_SRC = dict(url="https://www.vhv.de/ds/660.0005.130.pdf",
               dokument="VHV Wohngebäudeversicherung Wohnfläche (WGW 0926 PC): VGB, BB KLASSIK-GARANT (K-Klauseln), ZB EXKLUSIV (E-Klauseln)", stand="2026-09", abgerufen="2026-12-16")
def vhv(ex):
    E = lambda a, b: a if ex else b
    return {
     "ueberspannung": (True, "VGB A 3.3", "Stromschwankungen und Kurzschluss zusätzlich mit EXKLUSIV (E 1)" if ex else None),
     "ableitungsrohre": (ex, E("ZB E 3", "ZB E 3 (nur EXKLUSIV)"), E("bis 10.000 €, inkl. Wurzeleinwuchs und Muffenversatz", None)),
     "rohre_ausserhalb": (ex, E("ZB E 4", "ZB E 4 (nur EXKLUSIV)"), None),
     "photovoltaik": (True, "BB K 7", "auf Dächern oder Fassaden versicherter Gebäude"),
     "waermepumpe": (True, "BB K 9; VGB A 7.5.5", "Wärmepumpen und Ladestationen" + E("; Diebstahl Wärmepumpe bis 35.000 € (E 11)", "")),
     "nebengebaeude": (False, "VGB A 7.5.1", "Nebengebäude bis 25 m²; größere Nebengebäude, Garagen und Carports nur wenn beantragt"),
     "verstopfung": (ex, E("ZB E 27", "ZB E 27 (nur EXKLUSIV)"), E("bis 600 €", None)),
     "regenfallrohre": (True, "Produktübersicht", "innenliegende Regenfallrohre"),
     "tierbiss": (ex, E("ZB E 40", "ZB E 40 (nur EXKLUSIV)"), E("bis 5.000 €, inkl. Spechtschläge", None)),
     "graffiti": (True, "BB K 31", "Ein- und Zweifamilienhäuser bis 10.000 €"),
     "sengschaeden": (True, "VGB A 3.8", None),
     "rauch_russ": (True, "VGB A 3.9", "nicht allmähliche Einwirkung"),
     "anprall": (True, "VGB A 3.7", "nicht durch eigene Fahrzeuge"),
     "baeume": (ex, E("ZB E 25", "ZB E 25 (nur EXKLUSIV)"), None),
     "elementar": (False, "VGB A 5", "nur mit Baustein ELEMENTAR"),
     "mietausfall": (E(36, 24), E("ZB E 33", "BB K 35"), None),
     "aufraeumkosten": (100, "BB K 12", "bis zum vereinbarten Versicherungswert"),
     "mehrkosten_behoerde": (100, "VGB A 11; BB K 20", "keine eigene Grenze genannt?"),
     "ableitungsrohre_summe": (E(10000, "entfaellt"), E("ZB E 3", None), None),
     "ueberspannung_summe": (100, "VGB A 3.3", "keine eigene Grenze"),
     "hotelkosten": (E(730, 365), E("ZB E 15", "BB K 22"), E("bis 24 Monate, 150 € je Tag", "bis 12 Monate, 100 € je Tag")),
     "grobe_fahrlaessigkeit": (100, "BB K 40", "voller Verzicht" + E("; Obliegenheiten bis 5.000 €", "")),
     "unterversicherungsverzicht": (True, "VGB A 17.3; BB K 38", "Wohnflächenmodell: Unterversicherung nur bei falscher Wohnfläche; sonst Verzicht bis 5.000 €"),
     "selbstbehalt": (O, "VGB A 9", "Höhe laut Versicherungsschein"),
     "innovationsklausel": (True, "BB KLASSIK-GARANT Vorbemerkung", "Leistungs-Update-Garantie"),
     "mindeststandard_garantie": (True, "BB KLASSIK-GARANT Vorbemerkung", "Arbeitskreis Beratungsprozesse, Stand 10.10.2022"),
     "besserstellung_vorversicherer": (ex, E("ZB E 44", None), E("Besitzstandsgarantie zum Vorvertrag", "nur mit EXKLUSIV")),
     "vorsorge": (False, None, NG),
     "kuendigungsverzicht": (False, "VGB B 2.2", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "VGB plus BB KLASSIK-GARANT und ZB EXKLUSIV"),
     "transparenz_uebersicht": (True, None, "Produktübersicht beider Tarife"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

WWK_SRC = dict(url="https://www.wwk.de/medien/dokumente/vertrieb-verkaufsunterlagen/sach/produktuebersicht-wwk-wohngebaeudeversicherung.pdf",
               dokument="Produktübersicht WWK Wohngebäudeversicherung / plus, Stand 01.01.2023 (VGB 2015, Wohngebäude AVB 2023-01-01)", stand="2023-01", abgerufen="2026-12-16")
def wwk(p):
    E = lambda a, b: a if p else b
    return {
     "ueberspannung": (True, "Produktübersicht S. 1", None),
     "ableitungsrohre": (p, "Produktübersicht S. 2", E("Rohrleitungspaket Ableitungen bis 5.000 €", "nicht versichert")),
     "rohre_ausserhalb": (p, "Produktübersicht S. 2", E("im Rohrleitungspaket Ableitungen", "nicht versichert")),
     "photovoltaik": (True, "Produktübersicht S. 3", "als Gebäudebestandteil" + E("; als Grundstücksbestandteil bis 10.000 €", "")),
     "waermepumpe": (True, "Produktübersicht S. 3", "Geothermie- und Solaranlagen als Gebäudebestandteil?"),
     "nebengebaeude": (False, "Produktübersicht S. 4", "Gewächs- und Gartenhäuser als Grundstücksbestandteile bis " + E("10.000 €", "5.000 €") + "; Garagen nicht genannt"),
     "verstopfung": (p, "Produktübersicht S. 2", E("bis 1.000 €, auch auf dem Grundstück", "nicht versichert")),
     "regenfallrohre": (True, "Produktübersicht S. 1", None),
     "tierbiss": (p, "Produktübersicht S. 4", E("Leitungen, Dämmung, Unterspannbahnen bis 5.000 €", "nicht versichert")),
     "graffiti": (p, "Produktübersicht S. 4", E("bis 1.000 €", "nicht versichert")),
     "sengschaeden": (True, "Produktübersicht S. 1", "bis 5.000 € (Erstes Risiko)"),
     "rauch_russ": (True, "Produktübersicht S. 1", "bis 5.000 € (Erstes Risiko)"),
     "anprall": (True, "Produktübersicht S. 1", None),
     "baeume": (p, "Produktübersicht S. 4", E("bis 10.000 €", "nicht versichert")),
     "elementar": (False, "Produktübersicht S. 3", "nur wenn die Gefahr Elementar vereinbart ist"),
     "mietausfall": (24, "Produktübersicht S. 4", None),
     "aufraeumkosten": (100, "Produktübersicht S. 4", "bis zur Versicherungssumme"),
     "mehrkosten_behoerde": (100, "Produktübersicht S. 4", "bis zur Versicherungssumme"),
     "ableitungsrohre_summe": (E(5000, "entfaellt"), E("Produktübersicht S. 2", None), None),
     "ueberspannung_summe": (100, "Produktübersicht S. 1", "bis zur Versicherungssumme"),
     "hotelkosten": (E(100, 0), "Produktübersicht S. 4", E("100 € je Tag, bis 100 Tage", "nicht versichert")),
     "grobe_fahrlaessigkeit": (E(100, pz(10000)), "Produktübersicht S. 5", E(None, "bis 10.000 €")),
     "unterversicherungsverzicht": (True, "Produktübersicht S. 5", "genereller Unterversicherungsverzicht"),
     "selbstbehalt": (O, None, "in der Übersicht nicht genannt"),
     "innovationsklausel": (False, None, NG),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, "Produktübersicht S. 5", "nur Differenzdeckung"),
     "vorsorge": (True, "Produktübersicht S. 5", "bis Ende des Versicherungsjahres"),
     "kuendigungsverzicht": (False, "AVB A § 16", "jede Vertragspartei kann nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (False, None, "VGB plus Klauseln und Besondere Bedingungen"),
     "transparenz_uebersicht": (True, None, "Produktübersicht beider Varianten"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

WGV_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/gebaeude.pdf",
               dokument="WGV Vertragsunterlagen Wohngebäudeversicherung, VGB 2026 (4000-1502.0626), Tarife BASIS/OPTIMAL/PLUS", stand="2026-06", abgerufen="2026-12-16")
def wgv(st):
    i = ["basis", "optimal", "plus"].index(st)
    V = lambda *w: w[i]
    op = i >= 1; pl = i == 2
    return {
     "ueberspannung": (True, "A.3.4", None),
     "ableitungsrohre": (pl, "A.4.6.3", "bis 20.000 €" if pl else "nur PLUS"),
     "rohre_ausserhalb": (False, "A.4.6.3", "nur Ableitungsrohre auf dem Grundstück geregelt"),
     "photovoltaik": (False, "A.7.5.1", "nur wenn im Antrag aufgeführt; Baustein Erweiterter Schutz A.27"),
     "waermepumpe": (True, "A.7.2.3; A.7.4.1.17", "Wärmepumpe als Gebäudebestandteil; Wallbox " + V("bis 5.000 €", "bis 30.000 €", "ohne eigene Grenze")),
     "nebengebaeude": (False, "A.7.5.6", "nur wenn im Antrag angegeben"),
     "verstopfung": (False, None, NG + " (nur im Schutzbrief)"),
     "regenfallrohre": (op, "A.4.5.3", None if op else "nur OPTIMAL und PLUS"),
     "tierbiss": (pl, "A.3.10.2", "Marder und Kleinnager an elektrischen Anlagen" if pl else "nur PLUS"),
     "graffiti": (op, "A.3.9.4", None if op else "nur OPTIMAL und PLUS"),
     "sengschaeden": (op, "A.3.9.3" if op else "A.3.11.2", None if op else "ausgeschlossen"),
     "rauch_russ": (op, "A.3.9.2" if op else "A.3.11.2", None if op else "ausgeschlossen"),
     "anprall": (op, "A.3.9.1", None if op else "Fahrzeuganprall nur OPTIMAL und PLUS"),
     "baeume": (op, "A.12.7.2", None if op else "nur OPTIMAL und PLUS"),
     "elementar": (False, "Erläuterungen Ziff. 2", "nur wenn vereinbart, 1.000 € Selbstbeteiligung"),
     "mietausfall": (V(12, 24, 36), "A.13.2.1", None),
     "aufraeumkosten": (V(pz(100000), 100, 100), "A.12.4.3", V("bis 100.000 €", "ohne eigene Grenze", "ohne eigene Grenze")),
     "mehrkosten_behoerde": (100, "A.14?", "im gleitenden Neuwert enthalten, keine eigene Grenze gefunden?"),
     "ableitungsrohre_summe": (20000 if pl else "entfaellt", "A.4.6.3" if pl else None, None),
     "ueberspannung_summe": (100, "A.3.4", "keine eigene Grenze"),
     "hotelkosten": (V(50, 70, 365), "A.13.1.4", V("100 € je Tag", "150 € je Tag", "200 € je Tag")),
     "grobe_fahrlaessigkeit": (V(0, 100, 100), "B.4.13.1.2", None if op else "Kürzung nach Schwere des Verschuldens"),
     "unterversicherungsverzicht": (True, "A.15.2; Erläuterungen Ziff. 5", "bei Wert 1914 aus zutreffenden Antragsangaben"),
     "selbstbehalt": (250, "Erläuterungen Ziff. 7", "wählbar 250, 500 oder 1.000 €"),
     "innovationsklausel": (pl, "A.25.1", "Leistungs-Update-Garantie für 5 Jahre" if pl else "nur PLUS"),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (True, "A.25.2", "Regulierung nach den Bedingungen des Vorvertrags?"),
     "vorsorge": (True, "A.15.2.2.1", "kein Unterversicherungsabzug für Baumaßnahmen der laufenden Versicherungsperiode"),
     "kuendigungsverzicht": (False, "B.2.2", "jede Vertragspartei kann nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "alle Tarife in den VGB 2026"),
     "transparenz_uebersicht": (False, None, "keine Summentabelle"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

BAY_SRC = dict(url="https://www.diebayerische.de/dam/jcr:092a53f0-46a4-43ae-96be-caf259f7ed31/B333243_Wohngebaeude_EFH_Tarifuebersicht_bf.pdf",
               dokument="Die Bayerische Einfamilienhauskonzept 2025, Tarifübersicht B 333243 (09.2026), Bedingungen ASS EFH LUE 2024/11", stand="2026-09", abgerufen="2026-12-16")
def bay(st):
    i = ["smart", "komfort", "prestige"].index(st)
    V = lambda *w: w[i]
    ko = i >= 1; pr = i == 2
    return {
     "ueberspannung": (True, "Tarifübersicht", "keine eigene Grenze genannt"),
     "ableitungsrohre": (ko, "Tarifübersicht", V(None, "bis 5.000 € (Gebäude bis 30 Jahre oder Dichtheitsprüfung, sonst 1.000 €)", "unbegrenzt (Gebäude bis 30 Jahre oder Dichtheitsprüfung, sonst 20.000 €)")),
     "rohre_ausserhalb": (False, "Tarifübersicht", "nur Rohre außerhalb des Grundstücks allgemein genannt, Ableitungsrohre nicht ausgewiesen?"),
     "photovoltaik": (True, "Tarifübersicht", None),
     "waermepumpe": (True, "Tarifübersicht", None),
     "nebengebaeude": (False, "Tarifübersicht", "Nebengebäude bis 50 m²; Garagen und Carports nicht genannt"),
     "verstopfung": (pr, "Tarifübersicht", None if pr else "nur Prestige"),
     "regenfallrohre": (ko, "Tarifübersicht", None if ko else "nur Komfort und Prestige"),
     "tierbiss": (pr, "Tarifübersicht", "Verbiss-, Wühl- und Verdrängungsschäden bis 5.000 €" if pr else "nur Prestige"),
     "graffiti": (ko, "Tarifübersicht", V(None, "Vandalismus bis 10.000 €", "Vandalismus")),
     "sengschaeden": (ko, "Tarifübersicht", None),
     "rauch_russ": (ko, "Tarifübersicht", None),
     "anprall": (True, "Tarifübersicht", None),
     "baeume": (pr, "Tarifübersicht", None if pr else "nur Prestige"),
     "elementar": (False, "Tarifübersicht", "optional"),
     "mietausfall": (V(24, 24, 36), "Tarifübersicht", None),
     "aufraeumkosten": (V(pz(50000), 100, 100), "Tarifübersicht", V("bis 50.000 €", "bis 1 Mio. €", "ohne Grenze")),
     "mehrkosten_behoerde": (V(pz(50000), 100, 100), "Tarifübersicht", V("Mehrkosten bis 50.000 €?", "bis 1 Mio. €", "ohne Grenze")),
     "ableitungsrohre_summe": (V("entfaellt", 5000, REF_WERT), None if i == 0 else "Tarifübersicht", V(None, None, "unbegrenzt")),
     "ueberspannung_summe": (100, "Tarifübersicht", "keine eigene Grenze"),
     "hotelkosten": (V(30, 200, 360), "Tarifübersicht", V("50 € je Tag", "100 € je Tag", "200 € je Tag")),
     "grobe_fahrlaessigkeit": (V(0, 100, 100), "Tarifübersicht", V("kein Verzicht", "Herbeiführung", "Herbeiführung; Obliegenheiten bis 50.000 €")),
     "unterversicherungsverzicht": (False, "Tarifübersicht", V("nicht versichert", "nur bei Schäden bis 2.500 €", "nur bei Schäden bis 5.000 €") + "?"),
     "selbstbehalt": (O, None, "allgemeiner Selbstbehalt in der Übersicht nicht genannt"),
     "innovationsklausel": (True, "Tarifübersicht", None),
     "mindeststandard_garantie": (True, "Tarifübersicht", "GDV-Musterbedingungen"),
     "besserstellung_vorversicherer": (pr, "Tarifübersicht", "Besitzstands-/Leistungsgarantie bis 250.000 €" if pr else None),
     "vorsorge": (O, None, "in der Übersicht nicht genannt"),
     "kuendigungsverzicht": (O, None, "in der Übersicht nicht genannt"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk für alle Linien"),
     "transparenz_uebersicht": (True, None, "Tarifübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

def ALZ_SRC(nr, name):
    return dict(url=f"https://goa-cdeportale.allianz.de/PSV/--2/PSV--{nr}Z0.pdf.download.pdf",
                dokument=f"Versicherungsbedingungen für Ihre Wohngebäudeversicherung {name} (PSV--{nr}Z0)", stand="2026-04", abgerufen="2026-12-16")
def alz(st):
    i = ["smart", "komfort", "premium"].index(st)
    V = lambda *w: w[i]
    ko = i >= 1
    return {
     "ueberspannung": (True, "2.2.1", "Kurzschluss und Überspannung infolge Gewitter"),
     "ableitungsrohre": (True, "2.2.3", V(None, "bis 50.000 €", None)),
     "rohre_ausserhalb": (True, "2.2.3", "nicht für Rohre, für die ein anderer verantwortlich ist (z. B. Gemeinde)"),
     "photovoltaik": (True, "2.1", "Solaranlagen als Gebäudebestandteil" + V("", "", "; erweiterter Schutz bis 100.000 € (2.2.6)")),
     "waermepumpe": (True, "2.1", "Wärmepumpen und Wallboxen als Gebäudebestandteile"),
     "nebengebaeude": (False, "2.1", "Garagen und Carports mitversichert; Nebengebäude nur wenn im Versicherungsschein genannt"),
     "verstopfung": (False, "2.3.1", "nur nach versichertem Rohrbruch- oder Frostschaden; Notfall-Rohrreinigung bis 500 €"),
     "regenfallrohre": (True, "2.2.2", "Regenfallrohre gelten als wasserführend"),
     "tierbiss": (False, None, "nur mit Baustein Haus- und Technikschutz"),
     "graffiti": (False, None, "nur mit Baustein Haus- und Technikschutz"),
     "sengschaeden": (True, "2.2.1", None),
     "rauch_russ": (True, "2.2.1", None),
     "anprall": (O if i == 0 else True, "2.2.1" if ko else None, None if ko else "im gelesenen Teil nicht gefunden"),
     "baeume": (ko, "2.3.1" if ko else "2.2.4", "Entfernung und Wiederbepflanzung" if ko else "nicht geregelt"),
     "elementar": (False, "2.2.5", "nur mit Extremwetterschutz"),
     "mietausfall": (24, "2.3.1", None),
     "aufraeumkosten": (100, "2.3.1", "keine eigene Grenze"),
     "mehrkosten_behoerde": (100, "4.4.1", "keine eigene Grenze"),
     "ableitungsrohre_summe": (V(O, 50000, REF_WERT), "2.2.3", V("Grenze nicht gefunden", None, "keine eigene Grenze")),
     "ueberspannung_summe": (100, "2.2.1", "keine eigene Grenze"),
     "hotelkosten": (730, "2.3.1", "bis 24 Monate, nur Übernachtung"),
     "grobe_fahrlaessigkeit": (100, "2.4.3", "voller Verzicht bei Herbeiführung, nicht bei Obliegenheiten"),
     "unterversicherungsverzicht": (True, "4.8", "Wohnflächenmodell, Abweichung bis 10 % ohne Kürzung"),
     "selbstbehalt": (O, None, "Höhe laut Versicherungsschein"),
     "innovationsklausel": (False, "8.4", "nur Umstellung auf neue Bedingungen, wenn insgesamt besser"),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, "4.13.3", "nur unklarer Schadenzeitpunkt nach Versichererwechsel"),
     "vorsorge": (True, "4.7, 4.8", "Wohnflächen-Toleranz 10 %, neue Garagen und Carports mitversichert?"),
     "kuendigungsverzicht": (False, "8.5", "jede Partei kann nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "eigenes Bedingungswerk je Tarif mit Bausteinen"),
     "transparenz_uebersicht": (False, None, "keine Summentabelle"),
     "transparenz_verstaendlich": ("gut", None, "Sie-Form mit Beispielen"),
    }

ARAG_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-wohngebaeude.pdf",
                dokument="ARAG Wohngebäudeversicherung Basis/Komfort: Bedingungen (Stand 8.2020) und Leistungstabelle auf arag.de", stand="2020-08", abgerufen="2026-12-16")
def arag(k):
    E = lambda a, b: a if k else b
    return {
     "ueberspannung": (True, "Leistungstabelle", "ohne eigene Grenze"),
     "ableitungsrohre": (False, E("Teil D Ziff. 41", "Teil C Ziff. 21"), E("optional bis 15.000 €", "optional bis 5.000 €")),
     "rohre_ausserhalb": (False, E("Teil D Ziff. 42", "Teil C Ziff. 22"), "optional"),
     "photovoltaik": (k, E("Teil D Ziff. 2", "Leistungstabelle"), None if k else "nur Komfort"),
     "waermepumpe": (O, None, "nicht ausdrücklich geregelt"),
     "nebengebaeude": (True, "Leistungstabelle", E("Nebengebäude und Grundstücksbestandteile bis 35.000 €", "bis 15.000 €")),
     "verstopfung": (k, E("Teil D Ziff. 26", None), None if k else "nur Komfort"),
     "regenfallrohre": (True, E("Teil D Ziff. 16", "Teil C Ziff. 9"), None),
     "tierbiss": (k, E("Teil D Ziff. 19", None), "Tierschäden an elektrischen Leitungen" if k else "nur Komfort"),
     "graffiti": (k, "Leistungstabelle", "bis 15.000 €" if k else "nur Komfort"),
     "sengschaeden": (k, "Leistungstabelle", None if k else "nur Komfort"),
     "rauch_russ": (k, "Leistungstabelle", None if k else "nur Komfort"),
     "anprall": (True, "Leistungstabelle", None),
     "baeume": (True, "Leistungstabelle", E("bis 10.000 €", "bis 5.000 €")),
     "elementar": (False, "Leistungstabelle", "optional"),
     "mietausfall": (E(24, 12), "Leistungstabelle", None),
     "aufraeumkosten": (100, "Leistungstabelle", "summarisch bis 600.000 € auf Erstes Risiko"),
     "mehrkosten_behoerde": (100, "Leistungstabelle", "summarisch bis 600.000 € auf Erstes Risiko"),
     "ableitungsrohre_summe": EF,
     "ueberspannung_summe": (100, "Leistungstabelle", "keine eigene Grenze"),
     "hotelkosten": (E(150, 0), "Leistungstabelle", E("250 € je Tag, bis 150 Tage", "nur Komfort")),
     "grobe_fahrlaessigkeit": (E(100, 0), "Leistungstabelle", None if k else "nicht enthalten"),
     "unterversicherungsverzicht": (True, "VGB Teil A Ziff. 11.2", "bei Wert 1914"),
     "selbstbehalt": (O, None, "Höhe laut Versicherungsschein"),
     "innovationsklausel": (False, None, NG + "?"),
     "mindeststandard_garantie": (False, None, NG + "?"),
     "besserstellung_vorversicherer": (False, None, NG + "?"),
     "vorsorge": (True, "Leistungstabelle", E("bis 75.000 €", "bis 35.000 €")),
     "kuendigungsverzicht": (False, "Versicherteninformation Ziff. 10", "Kündigung nach Versicherungsfall möglich"),
     "transparenz_ein_werk": (True, None, "Basis und Komfort in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Leistungstabelle beider Tarife"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

GTH_SRC = dict(url="https://www.barmeniagothaer.de/app/dvzui/ui-api/download?artNr=216485",
               dokument="Gothaer Wohngebäudeversicherung zum Gleitenden Neuwert (VGB 2019), Kundeninformationen und Versicherungsbedingungen 216485 06-26 mit Leistungsübersicht", stand="2026-06", abgerufen="2026-12-16")
def gth(st):
    i = ["basis", "plus", "premium"].index(st)
    V = lambda *w: w[i]
    pl = i >= 1; pr = i == 2
    return {
     "ueberspannung": (True, "A § 2 Nr. 2", V("bis 10 % der Versicherungssumme, mind. 10.000 €", None, None)),
     "ableitungsrohre": (False, "C Klauseln 7049, 7051, 7071", "nur über Klausel versicherbar"),
     "rohre_ausserhalb": (False, "C Klauseln 7049, 7051, 7071", "nur über Klausel versicherbar"),
     "photovoltaik": (True, "A § 6 Nr. 1 d", "Photovoltaik, Solaranlagen und Wärmepumpen"),
     "waermepumpe": (True, "A § 6 Nr. 1 d", None),
     "nebengebaeude": (False, "Antrag/Versicherungsschein", V("nur wenn beantragt", "bis 25 m² und 10.000 €; Garagen nur wenn beantragt", "bis 25 m² und 10.000 €; Garagen nur wenn beantragt")),
     "verstopfung": (pl, "Leistungsübersicht", "bis 1 % der Versicherungssumme" if pl else "nur Plus und Premium"),
     "regenfallrohre": (pl, "A § 3 Nr. 6", None if pl else "nur Plus und Premium"),
     "tierbiss": (pr, "Leistungsübersicht", None if pr else "nur Premium"),
     "graffiti": (pl, "Leistungsübersicht", V(None, "bis 1 % der Versicherungssumme, 10 % Selbstbeteiligung", "bis 1 % der Versicherungssumme")),
     "sengschaeden": (pl, "A § 2 Nr. 1", None if pl else "nur Plus und Premium"),
     "rauch_russ": (pl, "A § 2 Nr. 7", None if pl else "nur Plus und Premium"),
     "anprall": (pl, "A § 2 Nr. 10", None if pl else "Fahrzeuganprall nur Plus und Premium"),
     "baeume": (pl, "Leistungsübersicht", None if pl else "nur Plus und Premium"),
     "elementar": (False, "§ 4 Nr. 3", "nur über weitere Elementargefahren"),
     "mietausfall": (V(12, 24, 36), "A § 10 Nr. 2", None),
     "aufraeumkosten": (V(10, 30, 100), "Leistungsübersicht", V("bis 10 % der Versicherungssumme", "bis 30 % der Versicherungssumme", None)),
     "mehrkosten_behoerde": (V(10, 30, 100), "A § 9 Nr. 2", V("bis 10 % der Versicherungssumme", "bis 30 % der Versicherungssumme", None)),
     "ableitungsrohre_summe": EF,
     "ueberspannung_summe": (V(10, 100, 100), "A § 2 Nr. 2", V("mind. 10.000 €", "keine eigene Grenze", "keine eigene Grenze")),
     "hotelkosten": (V(100, 150, 200), "Leistungsübersicht", V("100 € je Tag", "200 € je Tag", "200 € je Tag")),
     "grobe_fahrlaessigkeit": (V(pz(10000), 100, 100), "A § 14 Nr. 12", V("bis 10.000 €", None, "Obliegenheiten bis 5.000 €")),
     "unterversicherungsverzicht": (True, "A § 12 Nr. 2", None),
     "selbstbehalt": (O, None, "Höhe laut Versicherungsschein"),
     "innovationsklausel": (True, "Garantie-Paket", None),
     "mindeststandard_garantie": (pl, "Garantie-Paket", "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse" if pl else "nur Plus und Premium"),
     "besserstellung_vorversicherer": (False, None, NG),
     "vorsorge": (True, "A § 11 Nr. 1", "bis Ende der laufenden Versicherungsperiode"),
     "kuendigungsverzicht": (False, None, "Kündigung nach Versicherungsfall für beide Seiten"),
     "transparenz_ein_werk": (True, None, "alle Linien in einem Bedingungswerk, Klauseln im selben Dokument"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht mit Fundstellen"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

CON_SRC = dict(url="https://continentale.de/documents/39054/16670358/Vertragsinformation+ImmoGuard+%E2%80%93+die+Wohngeba%CC%88udeversicherung.pdf/Vertragsinformation%20ImmoGuard%20%E2%80%93%20die%20Wohngeba%CC%88udeversicherung.pdf",
               dokument="Continentale Vertragsinformation ImmoGuard – die Wohngebäudeversicherung, Stand 01.10.2021 (Gegenüberstellung S. 4–5)", stand="2021-10", abgerufen="2026-12-16")
def con(st):
    i = ["xl", "xxl", "top"].index(st)
    V = lambda *w: w[i]
    x2 = i >= 1
    return {
     "ueberspannung": (True, "S. 4; A 3.3", None),
     "ableitungsrohre": (x2, "S. 5; A 4.5.11", "bis 2.000 €, Erhöhung gegen Zuschlag" if x2 else "nur XXL und höher"),
     "rohre_ausserhalb": (False, None, "Ableitungsrohre außerhalb des Grundstücks nicht ausgewiesen?"),
     "photovoltaik": (True, "S. 4; A 7.5.1", None),
     "waermepumpe": (x2, "S. 4", "inkl. Einhausung" if x2 else "nur XXL und höher"),
     "nebengebaeude": (False, None, "in der Gegenüberstellung nicht genannt?"),
     "verstopfung": (False, None, "in der Gegenüberstellung nicht genannt?"),
     "regenfallrohre": (x2, "S. 5", None if x2 else "nur XXL und höher"),
     "tierbiss": (x2, "S. 4", V(None, "an elektrischen Leitungen bis 5.000 €", "an elektrischen Leitungen bis 10.000 €")),
     "graffiti": (x2, "S. 4", V(None, "bis 6.000 €", "bis 10.000 €")),
     "sengschaeden": (x2, "S. 4; A 3.7.2", None if x2 else "nur XXL und höher"),
     "rauch_russ": (x2, "S. 4", None if x2 else "nur XXL und höher"),
     "anprall": (True, "S. 4", None),
     "baeume": (True, "S. 4–5", V("bis 10.000 €", "bis 15.000 €", "bis 25.000 €")),
     "elementar": (False, "A 5", "nur wenn vereinbart"),
     "mietausfall": (V(12, 36, 60), "S. 4", None),
     "aufraeumkosten": (V(pz(100000), 100, 100), "S. 4", V("bis 100.000 €", "ohne Betragsgrenze", "ohne Betragsgrenze")),
     "mehrkosten_behoerde": (V(pz(60000), 100, 100), "S. 4", V("bis 60.000 €", "ohne Betragsgrenze", "ohne Betragsgrenze")),
     "ableitungsrohre_summe": (2000 if x2 else "entfaellt", "S. 5" if x2 else None, None),
     "ueberspannung_summe": (100, "S. 4", "keine eigene Grenze"),
     "hotelkosten": (V(O, O, 365), "S. 4", V("100 € je Tag, Dauer nicht genannt", "150 € je Tag, Dauer nicht genannt", "200 € je Tag, bis 1 Jahr")),
     "grobe_fahrlaessigkeit": (100, "S. 5", "Verzicht auf den Einwand"),
     "unterversicherungsverzicht": (True, "A 16.2", "bei Wert 1914; zusätzlich genereller Verzicht bis 2.000 €"),
     "selbstbehalt": (O, "A 9", "Höhe laut Versicherungsschein"),
     "innovationsklausel": (x2, "S. 4", None if x2 else "nur XXL und höher"),
     "mindeststandard_garantie": (True, "S. 4", "mindestens GDV-Musterbedingungen VGB 2010"),
     "besserstellung_vorversicherer": (False, None, NG),
     "vorsorge": (True, "S. 5", None),
     "kuendigungsverzicht": (False, "B 2.2", "jede Partei kann nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Vertragsinformation mit allen Tarifen und Bedingungen"),
     "transparenz_uebersicht": (True, None, "Gegenüberstellung der Tarife"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

OEB_SRC = dict(url="https://www.oeffentliche.de/dam/jcr:805bd8b9-b792-4f3e-8732-b9f1d61847b6/Leistungs%C3%BCbersicht%20Geb%C3%A4udeSchutz%202025.pdf",
               dokument="Öffentliche Braunschweig Leistungsübersicht GebäudeSchutz 2025 (HUS LWG 2025-04)", stand="2025-04", abgerufen="2026-12-16")
def oeb():
    return {
     "ueberspannung": (True, "Leistungsübersicht", None),
     "ableitungsrohre": (True, "Leistungsübersicht", "bis 10.000 € bzw. 5 % der Versicherungssumme"),
     "rohre_ausserhalb": (True, "Leistungsübersicht", "bis 10.000 € bzw. 5 % der Versicherungssumme"),
     "photovoltaik": (False, "Leistungsübersicht", "nur wenn vereinbart; Paket Photovoltaik+"),
     "waermepumpe": (False, "Leistungsübersicht", "nur Diebstahl von Wärmepumpen und Ladestationen bis 10.000 € genannt?"),
     "nebengebaeude": (False, "Leistungsübersicht", "Nebengebäude bis 30 m²; Garagen und Carports nicht genannt"),
     "verstopfung": (False, "Leistungsübersicht", "nur wenn daraus ein Schaden entstanden ist"),
     "regenfallrohre": (True, "Leistungsübersicht", None),
     "tierbiss": (True, "Leistungsübersicht", "wildlebende Tiere bis 10.000 € bzw. 1 % der Versicherungssumme"),
     "graffiti": (True, "Leistungsübersicht", "bis 10.000 € bzw. 1 % der Versicherungssumme"),
     "sengschaeden": (True, "Leistungsübersicht", None),
     "rauch_russ": (True, "Leistungsübersicht", None),
     "anprall": (True, "Leistungsübersicht", None),
     "baeume": (True, "Leistungsübersicht", "bis 10.000 € bzw. 5 % der Versicherungssumme"),
     "elementar": (False, "Leistungsübersicht", "nur eindringende Niederschläge und Dachlawinen bis 10.000 €"),
     "mietausfall": (36, "Leistungsübersicht", None),
     "aufraeumkosten": (100, "Leistungsübersicht", "keine Grenze genannt?"),
     "mehrkosten_behoerde": (O, None, "in der Übersicht nicht genannt"),
     "ableitungsrohre_summe": (10000, "Leistungsübersicht", "bzw. 5 % der Versicherungssumme"),
     "ueberspannung_summe": (100, "Leistungsübersicht", "keine Grenze genannt"),
     "hotelkosten": (200, "Leistungsübersicht", "200 € je Tag"),
     "grobe_fahrlaessigkeit": (100, "Leistungsübersicht", "ohne Obergrenze"),
     "unterversicherungsverzicht": (O, None, "in der Übersicht nicht genannt"),
     "selbstbehalt": (O, None, "in der Übersicht nicht genannt"),
     "innovationsklausel": (True, "Leistungsübersicht", "Leistungsverbesserungs-Garantie"),
     "mindeststandard_garantie": (O, None, "in der Übersicht nicht genannt"),
     "besserstellung_vorversicherer": (False, "Leistungsübersicht", "BesserVersichert-Versprechen = Differenzdeckung"),
     "vorsorge": (O, None, "in der Übersicht nicht genannt"),
     "kuendigungsverzicht": (O, None, "in der Übersicht nicht genannt"),
     "transparenz_ein_werk": (O, None, None),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

VRK_SRC = dict(url="https://static.c.vrk.de/content/dam/vrk/pdfs/produkte/HSV61126_0626.pdf",
               dokument="Allgemeine Versicherungsbedingungen für die Wohngebäudeversicherung, VGB 2026 (HSV6 11 26), Versicherer im Raum der Kirchen", stand="2026-05", abgerufen="2026-12-16")

VPV_SRC = dict(url="https://www.vpv.de/media/content/produkte/dokumente/wohnen-und-kfz/wohngebaeude/vpv-wohngebaeudeversicherung-bedingungen.pdf",
               dokument="VPV Wohngebäudeversicherung, Bedingungen VGB 2025 mit Haus- und Wohnungsschutzbrief (3.PES.0294 06.2026)", stand="2026-06", abgerufen="2026-12-16")
def vpv(ex):
    L = lambda a, b: b if ex else a
    return {
     "ueberspannung": (True, "A1 3.3", None),
     "ableitungsrohre": (ex, "A1 4.4.3", L("nur im Exklusiv-Tarif", "auf und außerhalb des Grundstücks bis 10.000 €; 1.000 € SB bei Gebäuden über 20 Jahre ohne Dichtheitsprüfung")),
     "rohre_ausserhalb": (ex, "A1 4.4.3", L("nur Zuleitungsrohre, außerhalb des Grundstücks bis 1 % der Versicherungssumme", "Ableitungsrohre auch außerhalb des Grundstücks")),
     "photovoltaik": (False, "A1 7.7.1", "Photovoltaikanlagen nicht versichert (außer Balkonkraftwerke)"),
     "waermepumpe": (True, "A1 7; A1 3.12", L("als Gebäudebestandteil", "als Gebäudebestandteil; zusätzlich Diebstahl/Vandalismus bis 15.000 €")),
     "nebengebaeude": (True, "A1 7.1; A1 7.5", L("Nebengebäude bis 15 m²", "Nebengebäude bis 30 m²") + "; Garagen und Carports bei Angabe im Antrag"),
     "verstopfung": (False, "A1 11.2.15", L("nicht versichert", "bis 2.500 €, nur im Rahmen eines Leitungswasser-, Rohrbruch- oder Frostschadens")),
     "regenfallrohre": (True, "A1 4.2.5", "innerhalb des Gebäudes"),
     "tierbiss": (ex, "A1 11.2.13", L("nur im Exklusiv-Tarif", "Marder, Waschbären, Nager an Leitungen und Dämmung bis 5.000 €")),
     "graffiti": (ex, "A1 11.2.9", L("nur im Exklusiv-Tarif", "bis 5.000 €, 500 € SB, Ein- und Zweifamilienhäuser")),
     "sengschaeden": (True, "A1 3.8", L("bis 1.000 €", "bis 5.000 €")),
     "rauch_russ": (True, "A1 3.9", L("bis 1.000 €", "ohne Begrenzung")),
     "anprall": (True, "A1 3.7", "nicht durch Fahrzeuge eigener Halter oder Lenker"),
     "baeume": (True, "A1 5.3.7; A1 11.2.6", L("Beseitigung nach Sturm bis 2.500 €", "Beseitigung nach Sturm oder Blitz bis 10.000 €")),
     "elementar": (False, "A1 1.3.2", "Elementargefahren nur gegen Mehrbeitrag wählbar"),
     "mietausfall": (L(12, 36), "A1 12.2.1", L("bis 12 Monate", "bis 36 Monate")),
     "aufraeumkosten": (O, "A1 11.1", "begrenzt auf den vereinbarten Betrag laut Versicherungsschein"),
     "mehrkosten_behoerde": (100, "A1 13.1.1.2", "im Gleitenden Neuwert Plus enthalten, keine eigene Grenze"),
     "ableitungsrohre_summe": (10000, "A1 4.4.3", None) if ex else EF,
     "ueberspannung_summe": (100, "A1 3.3", "keine eigene Grenze"),
     "hotelkosten": (L(200, 365), "A1 11.2.4", L("bis 200 Tage, 100 € je Tag", "bis 1 Jahr, 150 € je Tag")),
     "grobe_fahrlaessigkeit": (L(pz(5000), 100), "B5 5.1.2", L("bis 5.000 €, darüber Quotelung", "ohne Begrenzung")),
     "unterversicherungsverzicht": (True, "A1 14.2", "Gleitender Neuwert Plus bei richtigen Antragsangaben"),
     "selbstbehalt": (O, "A1 9", "Höhe laut Versicherungsschein"),
     "innovationsklausel": (True, "A1 25", None),
     "mindeststandard_garantie": (True, "A1 24", None),
     "besserstellung_vorversicherer": (False, None, NG),
     "vorsorge": (True, "A1 13.1.1.4", "Wertsteigerung durch Baumaßnahmen bis Ende der Versicherungsperiode"),
     "kuendigungsverzicht": (False, "B2 2.1", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk, Exklusiv-Abweichungen im Text markiert"),
     "transparenz_uebersicht": (False, None, "keine tabellarische Übersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

UNI_SRC = dict(url="https://www.universa.de/site/assets/files/140105/shb-400-bedingungen-flexxhouse_08_2026_wf.pdf",
               dokument="uniVersa FLEXXhouse Wohngebäudeversicherung, Bedingungen shb-400 08/2026 (Wohnflächenmodell) und Leistungsvergleich 076-324", stand="2026-08", abgerufen="2026-12-16")
def uni(st):
    e, a, b = st == "easy", st == "allround", st == "best"
    S = lambda x, y, z: x if e else (y if a else z)
    return {
     "ueberspannung": (True, "A 3.3", None),
     "ableitungsrohre": (not e, "A 4.3.3", S("nicht versichert", "bis 5.000 €", "bis 20.000 €")),
     "rohre_ausserhalb": (not e, "A 4.3.3", S("nur Zuleitungsrohre außerhalb des Grundstücks", "Ableitungsrohre bis 5.000 €", "Ableitungsrohre bis 20.000 €")),
     "photovoltaik": (True, "A 7.6.1.1; A 7.6.4", "bis 50 kWp und 150.000 € Anlagenwert"),
     "waermepumpe": (True, "A 7.6; A 3.15.4", S("als Gebäudebestandteil", "als Gebäudebestandteil", "als Gebäudebestandteil; Diebstahl bis 35.000 €")),
     "nebengebaeude": (True, "A 7.5", S("Nebengebäude bis 50 m²", "Nebengebäude bis 50 m²", "Nebengebäude bis 100 m²") + "; Garagen/Carports bis 4 Stellplätze"),
     "verstopfung": (not e, "A 11.25", S("nicht versichert", "bis 500 €", "bis zur Höchstentschädigung")),
     "regenfallrohre": (True, "A 4.1.3", "innenliegende Regenrohre"),
     "tierbiss": (not e, "A 3.13.3", S("nicht versichert", "bis 5.000 €", "bis 25.000 €")),
     "graffiti": (not e, "A 11.24.3", S("nicht versichert", "bis 5.000 €", "bis 25.000 €")),
     "sengschaeden": (True, "A 3.8", S("bis 1.000 €", "bis 10.000 €", "bis zur Höchstentschädigung")),
     "rauch_russ": (True, "A 3.9", S("bis 5.000 €", "bis zur Höchstentschädigung", "bis zur Höchstentschädigung")),
     "anprall": (True, "A 3.7", "nicht durch Fahrzeuge eigener Halter oder Lenker"),
     "baeume": (not e, "A 11.9", S("nicht versichert", "bis 5.000 €", "bis zur Höchstentschädigung")),
     "elementar": (False, "A 1.2; Teil D", "Elementar nur als Zusatzbaustein"),
     "mietausfall": (S(18, 24, 36), "A 12.2.1", None),
     "aufraeumkosten": (100, "A 11.1", "keine eigene Grenze, Höchstentschädigung laut Versicherungsschein?"),
     "mehrkosten_behoerde": (100, "A 13.1.3", "im Gleitenden Neubauwert Plus enthalten"),
     "ableitungsrohre_summe": EF if e else (S(0, 5000, 20000), "A 4.3.3", None),
     "ueberspannung_summe": (100, "A 3.3", "keine eigene Grenze"),
     "hotelkosten": (730, "A 11.34", "bis 24 Monate, 200 € je Tag"),
     "grobe_fahrlaessigkeit": (S(pz(10000), 100, 100), "A 26.1", S("bis 10.000 €, darüber Quotelung", "bis zur Höchstentschädigung", "bis zur Höchstentschädigung")),
     "unterversicherungsverzicht": (True, "A 13.5", "Wohnflächenmodell: kein Abzug bei richtigen Angaben zu Fläche und Ausstattung"),
     "selbstbehalt": (O, "A 9", "individuell vereinbar; Sturm/Hagel 250 € in allround und best"),
     "innovationsklausel": (True, "B 2", None),
     "mindeststandard_garantie": (True, "B 1", "Abweichung von GDV-VGB 2022 nur zugunsten des Kunden"),
     "besserstellung_vorversicherer": (b, "B 5.6", "nur best" if not b else "Besitzstandsgarantie Vorversicherer"),
     "vorsorge": (True, "Leistungsvergleich 076-324", "bis 6 Monate nach Ende von An- und Umbau"),
     "kuendigungsverzicht": (O, None, "nicht gefunden"),
     "transparenz_ein_werk": (True, None, "drei Tarife in einem Bedingungswerk"),
     "transparenz_uebersicht": (False, None, "keine tabellarische Übersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

BGV_SRC = dict(url="https://media.bgv.de/cmsmedia/cmsmedia-www21/verbraucherinfos/privat/f9601-verbraucherinformation-wohngebaeude.pdf",
               dokument="BGV Verbraucherinformation Wohngebäude F9601 mit Tarifvergleich und VGB Ausgabe 2025", stand="2025", abgerufen="2026-12-16")
def bgv(ex):
    L = lambda a, b: b if ex else a
    return {
     "ueberspannung": (True, "3.4", None),
     "ableitungsrohre": (False, "4.5", "nur wenn im Versicherungsschein gesondert vereinbart (10.000 oder 25.000 €)"),
     "rohre_ausserhalb": (False, "4.5", "Ableitungsrohre nur optional; Zuleitungen außerhalb " + L("bis 5.000 €", "bis zur Versicherungssumme")),
     "photovoltaik": (False, "Ziffer 9", "Photovoltaikversicherung nur optional"),
     "waermepumpe": (True, "13.x", "Wärmepumpen- und Solarthermieanlagen auf dem Grundstück mitversichert"),
     "nebengebaeude": (True, "13.1.1; 13.1.2", "Nebengebäude bis 20 m²; Garagen/Carports " + L("im Umkreis von 1 km", "in gleicher oder angrenzender Gemeinde")),
     "verstopfung": (False, None, NG),
     "regenfallrohre": (True, "4.1", "innerhalb des Gebäudes verlaufende Regenrohre"),
     "tierbiss": (ex, "11.24", L("nur Exklusiv", "an Leitungen, Dämmungen und Unterspannbahnen")),
     "graffiti": (True, "11.17.3; 11.17.4", L("bis 5.000 €", "bis zur Versicherungssumme") + ", Ein- und Zweifamilienhäuser"),
     "sengschaeden": (True, "3.9", L("bis 2.500 €", "bis zur Versicherungssumme")),
     "rauch_russ": (True, "3.10", L("bis 2.500 €", "bis zur Versicherungssumme")),
     "anprall": (True, "3", None),
     "baeume": (True, "11.15", L("bis 1.000 €", "bis 25.000 €")),
     "elementar": (False, "5.4", "Elementargefahren nur optional"),
     "mietausfall": (L(12, 36), "11.6", None),
     "aufraeumkosten": (L(pz(300000), pz(500000)), "11.1", L("bis 300.000 €", "bis 500.000 €")),
     "mehrkosten_behoerde": (100, "16.1", "im Gleitenden Neuwert Plus enthalten"),
     "ableitungsrohre_summe": EF,
     "ueberspannung_summe": (L(pz(10000), 100), "3.4", L("bis 10.000 €", "bis zur Versicherungssumme")),
     "hotelkosten": (L(180, 365), "11.5", L("bis 180 Tage, 100 € je Tag, max. 25.000 €", "bis 365 Tage, 200 € je Tag, max. 75.000 €")),
     "grobe_fahrlaessigkeit": (L(pz(100000), 100), "26.2", L("bis 100.000 €, darüber Quotelung des gesamten Schadens", "ohne Begrenzung")),
     "unterversicherungsverzicht": (True, "17.2", "Unterversicherungsverzicht bei Ermittlung Wert 1914 nach Vorgaben"),
     "selbstbehalt": (O, "20.10", "in vereinbarter Höhe"),
     "innovationsklausel": (ex, "32", L("nur Exklusiv", None)),
     "mindeststandard_garantie": (True, "31", "Abweichung von GDV-Bedingungen 2023 nur zugunsten"),
     "besserstellung_vorversicherer": (ex, "33", L("nur Exklusiv", "Vorversicherungsgarantie, max. 5 Jahre")),
     "vorsorge": (True, "17.2", L("werterhöhende Maßnahmen bis 10 % der Versicherungssumme", "Schutz bis Ende des Versicherungsjahres")),
     "kuendigungsverzicht": (False, "29.3", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Klassik und Exklusiv in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Tarifvergleich in der Verbraucherinformation"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ZUR_SRC = dict(url="https://www.deutsche-bank.de/dam/deutschebank/de/shared/pdf/versichern-vorsorge/Zurich_Leistungsuebersicht_Wohngebaeude.pdf",
               dokument="Zurich Deckungskonzept Wohngebäude PrivatSchutz 04/2024 (Leistungsübersicht) und Versicherungsbedingungen 2024_04 (21223142)", stand="2024-04", abgerufen="2026-12-16")
def zur(top):
    L = lambda a, b: b if top else a
    return {
     "ueberspannung": (True, "Leistungsübersicht", "unbegrenzt"),
     "ableitungsrohre": (False, "VB 2.6.5", "nur aufgrund besonderer Vereinbarung"),
     "rohre_ausserhalb": (False, "VB 2.6.5.2", "nur aufgrund besonderer Vereinbarung"),
     "photovoltaik": (False, "Leistungsübersicht", "nur einschließbar"),
     "waermepumpe": (True, "Leistungsübersicht", "Klima-, Wärmepumpen- und Solarheizungsanlagen"),
     "nebengebaeude": (True, "VB 1.2.1", "Nebengebäude bis 25 m²; Garagen und Carports"),
     "verstopfung": (True, "Leistungsübersicht", "Rohrverstopfungen unbegrenzt"),
     "regenfallrohre": (top, "Leistungsübersicht", L("nicht versichert", "innenliegend unbegrenzt, unterirdisch bis 5.000 €")),
     "tierbiss": (top, "Leistungsübersicht", L("nicht versichert", "an elektrischen Anlagen")),
     "graffiti": (False, "Leistungsübersicht", "nur einschließbar (150 € SB)"),
     "sengschaeden": (top, "Leistungsübersicht", L("nicht versichert", "unbegrenzt")),
     "rauch_russ": (top, "Leistungsübersicht", L("nicht versichert", "unbegrenzt")),
     "anprall": (top, "Leistungsübersicht", L("Fahrzeuganprall nicht versichert", "unbegrenzt")),
     "baeume": (top, "Leistungsübersicht", L("nicht versichert", "bis 10.000 €")),
     "elementar": (False, "Leistungsübersicht", "Elementar nur einschließbar"),
     "mietausfall": (L(12, 24), "Leistungsübersicht", None),
     "aufraeumkosten": (L(pz(25000), 100), "Leistungsübersicht", L("bis 25.000 €", "unbegrenzt")),
     "mehrkosten_behoerde": (100, "Leistungsübersicht", "unbegrenzt"),
     "ableitungsrohre_summe": EF,
     "ueberspannung_summe": (100, "Leistungsübersicht", "unbegrenzt"),
     "hotelkosten": (L(0, 730), "Leistungsübersicht", L("nur Top", "200 € je Tag, max. 24 Monate")),
     "grobe_fahrlaessigkeit": (L(0, 100), "Leistungsübersicht; VB 9.3.2", L("kein Verzicht, Quotelung", "unbegrenzt")),
     "unterversicherungsverzicht": (True, "VB 4.1; 11.9", "Wohnflächenmodell ohne Versicherungssumme, Kürzung nur bei falschen Angaben"),
     "selbstbehalt": (0, "Leistungsübersicht", "ohne, 250, 500 oder 1.000 € wählbar"),
     "innovationsklausel": (True, "Leistungsübersicht", None),
     "mindeststandard_garantie": (True, "Leistungsübersicht", None),
     "besserstellung_vorversicherer": (top, "Leistungsübersicht", L("Besitzstandsklausel nur Top", "Besitzstandsklausel")),
     "vorsorge": (True, "VB 4.1", "Umbauvorsorge bis Ende des Versicherungsjahres"),
     "kuendigungsverzicht": (False, "VB 18.1", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "Basis und Top in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht Basis/Top"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

LVM_SRC = dict(url="https://www.lvm.de/dam/jcr:5d0b7dc5-717f-49c7-9eaf-2ef6ab6a5a3b/051-vertragsgrundlagen-wohngebaeude-s230.6e5aeacce37183e58f30ebab13a9a1c3.pdf",
               dokument="LVM Vertragsgrundlagen Wohngebäude S230 (VGB 2022 mit Klauseln, u. a. 6600 Wohngebäude Plus)", stand="2025", abgerufen="2026-12-16")
def lvm(plus):
    L = lambda a, b: b if plus else a
    return {
     "ueberspannung": (True, "Teil A § 2 Nr. 3", None),
     "ableitungsrohre": (plus, "Klausel 7550", L("nur mit Wohngebäude Plus", "außerhalb versicherter Gebäude bis 10.000 €")),
     "rohre_ausserhalb": (False, "Klausel 7550", "außerhalb des Grundstücks nicht ausdrücklich genannt"),
     "photovoltaik": (False, "Teil A § 5 Nr. 3a; Klausel 6690", "nur wenn gesondert vereinbart"),
     "waermepumpe": (True, "Teil A § 3 Nr. 4b; § 9 Nr. 22", "Diebstahl/Vandalismus an Außengeräten bis 5.000 €"),
     "nebengebaeude": (O, None, "laut Versicherungsschein"),
     "verstopfung": (False, "Teil A § 9 Nr. 25", "nur bei ersatzpflichtigem Leitungswasserschaden"),
     "regenfallrohre": (True, "Teil A § 3 Nr. 3a dd", "innenliegende Regenentwässerungsrohre"),
     "tierbiss": (True, "Teil A § 9 Nr. 18", "Marder/Waschbären an Kabeln, Dämmung, Unterspannbahnen bis 10.000 €"),
     "graffiti": (plus, "Klausel 7366", L("nur mit Wohngebäude Plus", "bis 10.000 €")),
     "sengschaeden": (True, "Teil A § 2 Nr. 9", "ohne versicherte Gefahr bis 5.000 €"),
     "rauch_russ": (True, "Teil A § 9 Nr. 24", None),
     "anprall": (True, "Teil A § 2 Nr. 8", "nicht durch eigene Fahrzeuge"),
     "baeume": (True, "Teil A § 9 Nr. 13", "Wiederaufforstung bis 10.000 €"),
     "elementar": (False, "Teil A § 4", "Elementar nur als Einschluss"),
     "mietausfall": (24, "Teil A § 10 Nr. 3a", None),
     "aufraeumkosten": (100, "Teil A § 9 Nr. 1b", "bis zur Versicherungssumme"),
     "mehrkosten_behoerde": (100, "Teil A § 11 Nr. 1a", "im Gleitenden Neuwert enthalten"),
     "ableitungsrohre_summe": (10000, "Klausel 7550", None) if plus else EF,
     "ueberspannung_summe": (100, "Teil A § 2 Nr. 3", "keine eigene Grenze"),
     "hotelkosten": (200, "Teil A § 9 Nr. 9e", "150 € je Tag, max. 200 Tage"),
     "grobe_fahrlaessigkeit": (100, "Teil B, Herbeiführung des Versicherungsfalls Nr. 1b", "voller Verzicht bei Herbeiführung; Obliegenheiten bis 3.000 €"),
     "unterversicherungsverzicht": (True, "Teil A § 12 Nr. 2a", "Wert 1914 nach zutreffenden Angaben"),
     "selbstbehalt": (O, "Teil A § 7", "laut Versicherungsschein"),
     "innovationsklausel": (False, None, NG),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, None, NG),
     "vorsorge": (True, "Teil A § 11 Nr. 1a", "wertsteigernde Maßnahmen bis Jahresende"),
     "kuendigungsverzicht": (False, "Teil B", "beide Seiten können nach Versicherungsfall kündigen"),
     "transparenz_ein_werk": (True, None, "VGB und Klauseln in einem Dokument"),
     "transparenz_uebersicht": (False, None, "keine tabellarische Übersicht"),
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
 T(id="huk-wohngebaeude-basis", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Wohngebäudeversicherung", tarif="Basis", stufe="basis", quelle=HUK_SRC, k=huk("basis")),
 T(id="huk-wohngebaeude-classic", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Wohngebäudeversicherung", tarif="Classic", stufe="komfort", quelle=HUK_SRC, k=huk("classic")),
 T(id="huk-wohngebaeude-plus", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Wohngebäudeversicherung", tarif="Classic + WG PLUS", stufe="premium", quelle=HUK_SRC, k=huk("plus")),
 T(id="vgh-wohngebaeude-basis", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Wohngebäudeversicherung", tarif="Basis", stufe="basis", quelle=VGH_SRC, k=vgh("basis")),
 T(id="vgh-wohngebaeude-komfort", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Wohngebäudeversicherung", tarif="Komfort", stufe="komfort", quelle=VGH_SRC, k=vgh("komfort")),
 T(id="vgh-wohngebaeude-premium", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Wohngebäudeversicherung", tarif="Premium", stufe="premium", quelle=VGH_SRC, k=vgh("premium")),
 T(id="wuerttembergische-wohngebaeude-kompakt", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Wohngebäudeversicherung", tarif="Kompakt", stufe="basis", quelle=WUE_SRC, k=wue("kompakt")),
 T(id="wuerttembergische-wohngebaeude-komfort", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Wohngebäudeversicherung", tarif="KomfortSchutz", stufe="komfort", quelle=WUE_SRC, k=wue("komfort")),
 T(id="wuerttembergische-wohngebaeude-premium", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Wohngebäudeversicherung", tarif="PremiumSchutz", stufe="premium", quelle=WUE_SRC, k=wue("premium")),
 T(id="vhv-wohngebaeude-klassik-garant", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Wohngebäudeversicherung", tarif="KLASSIK-GARANT", stufe="komfort", quelle=VHV_SRC, k=vhv(False)),
 T(id="vhv-wohngebaeude-klassik-garant-exklusiv", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Wohngebäudeversicherung", tarif="KLASSIK-GARANT mit EXKLUSIV", stufe="premium", quelle=VHV_SRC, k=vhv(True)),
 T(id="wwk-wohngebaeude-standard", gesellschaft="wwk-allgemeine-versicherung", anbieter="WWK", produkt="Wohngebäudeversicherung", tarif="Wohngebäudeversicherung", stufe="basis", quelle=WWK_SRC, k=wwk(False)),
 T(id="wwk-wohngebaeude-plus", gesellschaft="wwk-allgemeine-versicherung", anbieter="WWK", produkt="Wohngebäudeversicherung", tarif="Wohngebäudeversicherung plus", stufe="premium", quelle=WWK_SRC, k=wwk(True)),
 T(id="wgv-wohngebaeude-basis", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Wohngebäudeversicherung", tarif="BASIS", stufe="basis", quelle=WGV_SRC, k=wgv("basis")),
 T(id="wgv-wohngebaeude-optimal", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Wohngebäudeversicherung", tarif="OPTIMAL", stufe="komfort", quelle=WGV_SRC, k=wgv("optimal")),
 T(id="wgv-wohngebaeude-plus", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Wohngebäudeversicherung", tarif="PLUS", stufe="premium", quelle=WGV_SRC, k=wgv("plus")),
 T(id="bayerische-wohngebaeude-smart", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="Die Bayerische", produkt="Wohngebäudeversicherung (Einfamilienhaus)", tarif="Smart", stufe="basis", quelle=BAY_SRC, k=bay("smart")),
 T(id="bayerische-wohngebaeude-komfort", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="Die Bayerische", produkt="Wohngebäudeversicherung (Einfamilienhaus)", tarif="Komfort", stufe="komfort", quelle=BAY_SRC, k=bay("komfort")),
 T(id="bayerische-wohngebaeude-prestige", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="Die Bayerische", produkt="Wohngebäudeversicherung (Einfamilienhaus)", tarif="Prestige", stufe="premium", quelle=BAY_SRC, k=bay("prestige")),
 T(id="allianz-wohngebaeude-smart", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Wohngebäudeversicherung", tarif="Smart", stufe="basis", quelle=ALZ_SRC("2505", "Smart"), k=alz("smart")),
 T(id="allianz-wohngebaeude-komfort", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Wohngebäudeversicherung", tarif="Komfort", stufe="komfort", quelle=ALZ_SRC("2506", "Komfort"), k=alz("komfort")),
 T(id="allianz-wohngebaeude-premium", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Wohngebäudeversicherung", tarif="Premium", stufe="premium", quelle=ALZ_SRC("2507", "Premium"), k=alz("premium")),
 T(id="arag-wohngebaeude-basis", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Wohngebäudeversicherung", tarif="Basis", stufe="basis", quelle=ARAG_SRC, k=arag(False)),
 T(id="arag-wohngebaeude-komfort", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Wohngebäudeversicherung", tarif="Komfort", stufe="komfort", quelle=ARAG_SRC, k=arag(True)),
 T(id="gothaer-wohngebaeude-basis", gesellschaft="gothaer-allgemeine-ag", anbieter="BarmeniaGothaer", produkt="Gothaer Wohngebäudeversicherung", tarif="Basis", stufe="basis", quelle=GTH_SRC, k=gth("basis")),
 T(id="gothaer-wohngebaeude-plus", gesellschaft="gothaer-allgemeine-ag", anbieter="BarmeniaGothaer", produkt="Gothaer Wohngebäudeversicherung", tarif="Plus", stufe="komfort", quelle=GTH_SRC, k=gth("plus")),
 T(id="gothaer-wohngebaeude-premium", gesellschaft="gothaer-allgemeine-ag", anbieter="BarmeniaGothaer", produkt="Gothaer Wohngebäudeversicherung", tarif="Premium", stufe="premium", quelle=GTH_SRC, k=gth("premium")),
 T(id="continentale-wohngebaeude-xl", gesellschaft="continentale-sachversicherung", anbieter="Continentale", produkt="ImmoGuard Wohngebäudeversicherung", tarif="XL", stufe="basis", quelle=CON_SRC, k=con("xl")),
 T(id="continentale-wohngebaeude-xxl", gesellschaft="continentale-sachversicherung", anbieter="Continentale", produkt="ImmoGuard Wohngebäudeversicherung", tarif="XXL", stufe="komfort", quelle=CON_SRC, k=con("xxl")),
 T(id="continentale-wohngebaeude-top", gesellschaft="continentale-sachversicherung", anbieter="Continentale", produkt="ImmoGuard Wohngebäudeversicherung", tarif="TOP", stufe="premium", quelle=CON_SRC, k=con("top")),
 T(id="oeffentliche-braunschweig-wohngebaeude-gebaeudeschutz", gesellschaft="offentliche-sachversicherung-braunschweig", anbieter="Öffentliche Braunschweig", produkt="GebäudeSchutz 2025", tarif="GebäudeSchutz", stufe="komfort", quelle=OEB_SRC, k=oeb()),
 T(id="vrk-wohngebaeude-basis", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Wohngebäudeversicherung", tarif="Basis", stufe="basis", quelle=VRK_SRC, k=huk("basis"), hinweis="Gleicher Bedingungsaufbau wie HUK-COBURG (VGB 2026)."),
 T(id="vrk-wohngebaeude-classic", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Wohngebäudeversicherung", tarif="Classic", stufe="komfort", quelle=VRK_SRC, k=huk("classic"), hinweis="Gleicher Bedingungsaufbau wie HUK-COBURG (VGB 2026)."),
 T(id="vrk-wohngebaeude-plus", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Wohngebäudeversicherung", tarif="Classic mit WG PLUS", stufe="premium", quelle=VRK_SRC, k=huk("plus"), hinweis="Classic mit Zusatzbaustein Wohngebäude PLUS; gleicher Bedingungsaufbau wie HUK-COBURG (VGB 2026)."),
 T(id="vpv-wohngebaeude-kompakt", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Wohngebäudeversicherung", tarif="Kompakt", stufe="komfort", quelle=VPV_SRC, k=vpv(False)),
 T(id="vpv-wohngebaeude-exklusiv", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Wohngebäudeversicherung", tarif="Exklusiv", stufe="premium", quelle=VPV_SRC, k=vpv(True)),
 T(id="universa-wohngebaeude-easy", gesellschaft="universa-allgemeine-versicherung", anbieter="uniVersa", produkt="FLEXXhouse", tarif="easy", stufe="basis", quelle=UNI_SRC, k=uni("easy")),
 T(id="universa-wohngebaeude-allround", gesellschaft="universa-allgemeine-versicherung", anbieter="uniVersa", produkt="FLEXXhouse", tarif="allround", stufe="komfort", quelle=UNI_SRC, k=uni("allround")),
 T(id="universa-wohngebaeude-best", gesellschaft="universa-allgemeine-versicherung", anbieter="uniVersa", produkt="FLEXXhouse", tarif="best", stufe="premium", quelle=UNI_SRC, k=uni("best")),
 T(id="bgv-wohngebaeude-klassik", gesellschaft="bgv-versicherung-ag", anbieter="BGV", produkt="Wohngebäudeversicherung", tarif="Klassik", stufe="komfort", quelle=BGV_SRC, k=bgv(False)),
 T(id="bgv-wohngebaeude-exklusiv", gesellschaft="bgv-versicherung-ag", anbieter="BGV", produkt="Wohngebäudeversicherung", tarif="Exklusiv", stufe="premium", quelle=BGV_SRC, k=bgv(True)),
 T(id="zurich-wohngebaeude-basis", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="PrivatSchutz Wohngebäude", tarif="Basis", stufe="basis", quelle=ZUR_SRC, k=zur(False)),
 T(id="zurich-wohngebaeude-top", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="PrivatSchutz Wohngebäude", tarif="Top", stufe="premium", quelle=ZUR_SRC, k=zur(True)),
 T(id="lvm-wohngebaeude-basis", gesellschaft="lvm-sach", anbieter="LVM", produkt="Wohngebäudeversicherung", tarif="Basisschutz", stufe="basis", quelle=LVM_SRC, k=lvm(False)),
 T(id="lvm-wohngebaeude-plus", gesellschaft="lvm-sach", anbieter="LVM", produkt="Wohngebäudeversicherung", tarif="Wohngebäude Plus", stufe="premium", quelle=LVM_SRC, k=lvm(True)),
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
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "wohngebaeude", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-wohngebaeude.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
