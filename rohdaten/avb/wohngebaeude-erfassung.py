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
