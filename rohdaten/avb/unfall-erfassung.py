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
     "leistung_ab_grad": (1, "A 3.2", "Invaliditätsleistung ab dem ersten Prozent"),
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

ALZ_SRC = lambda nr, name: dict(url=f"https://goa-eportale.allianz.de/PU-/--7/PU---{nr}Z0.pdf.download.pdf",
               dokument=f"Allianz Versicherungsbedingungen Unfallversicherung {name} ({nr}Z0, 01/2023) und Produktvergleich allianz.de", stand="2023-01", abgerufen="2026-12-16")
def alz(k):
    L = lambda a, b: b if k else a
    return {
     "zecken": (True, "2.1.3", "Fristen ab ärztlicher Erstdiagnose"),
     "infektion_haut": (False, "2.2.2", "nur bei nicht nur geringfügigen Verletzungen"),
     "kraftanstrengung": (True, "2.1.3", "ohne Meniskus und Bandscheiben"),
     "bandscheibe": (True, "2.2.2", "wenn ein Unfall zu mehr als 50 % Ursache ist"),
     "herzinfarkt": (True, "2.2.1", "Ausschluss nur für Bewusstseinsstörungen durch Alkohol am Steuer und Drogen"),
     "bewusstsein": (True, "2.2.1", "Ausschluss nur für Bewusstseinsstörungen durch Alkohol am Steuer und Drogen"),
     "vergiftung": (False, "2.1.3; 2.2.2", "Gase und Dämpfe versichert, Nahrungsmittelvergiftungen ausgeschlossen"),
     "ertrinken": (True, "2.1.3", "inkl. Caissonkrankheit"),
     "psyche": (False, "2.2.2", "nur bei hirnorganischer Verletzung"),
     "organe": (False, "4.1.1.2", "Gliedertaxe nur Gliedmaßen und Sinnesorgane"),
     "sofortleistung": (k, "4.1.2" if k else None, L("erst ab Tarif Smart", "10 % der Summe, max. 25.000 €")),
     "luftsport": (O, None, "nicht gefunden"),
     "kriegsausland": (True, "2.2.1", "bis 7 Tage nach Kriegsbeginn"),
     "leistung_ab_grad": (L(50, 1), "Produktvergleich", L("Invaliditätsleistung erst ab 50 % Invalidität", "ab dem ersten Prozent")),
     "gliedertaxe_hand": (55, "4.1.1.2 a", None),
     "gliedertaxe_auge": (50, "4.1.1.2 a", None),
     "invaliditaet_eintritt": (24, "4.1.1.1", "bei Infektionen 39 Monate"),
     "invaliditaet_feststellung": (24, "4.1.1.1", None),
     "bergungskosten": (100000, "4.1.3; Produktvergleich", None),
     "kosmetik": (100000, "4.1.4; Produktvergleich", None),
     "reha": (10000, "4.2.2.2; Produktvergleich", "Wieder-Fit-Leistung, zusätzliche Behandlungen bis 10.000 €"),
     "mitwirkung": (50, "4.4.2", "unter 50 % keine Minderung"),
     "alkohol": (9, "2.2.1", "Grenze nur beim Führen von Kraftfahrzeugen (1,1 ‰)"),
     "innovationsklausel": (False, "8.4", "nur vereinfachte Umstellung mit Widerspruchsrecht"),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, None, NG),
     "kuendigungsverzicht": (False, "8.5", "beide Seiten können nach Leistung kündigen"),
     "vorsorge": (True, "4.3.1", "Familien-Vorsorge für neue Ehepartner und Kinder"),
     "beitragsfreiheit_kinder": (True, "4.3.2", "bis zur Volljährigkeit"),
     "transparenz_ein_werk": (True, None, "eigenes Bedingungswerk je Tarif"),
     "transparenz_uebersicht": (True, None, "Produktvergleich auf allianz.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

VHV_SRC = dict(url="https://www.vhv.de/ds/300.0005.41.pdf",
               dokument="VHV Verbraucherinformation Unfall UVN 0726 (AUB 2026, BB KLASSIK-GARANT und EXKLUSIV, Produktübersicht)", stand="2026-07", abgerufen="2026-12-16")
def vhv(ex):
    L = lambda a, b: b if ex else a
    return {
     "zecken": (True, "BB KLASSIK-GARANT; AUB 5.2.4", "verbesserte Infektionsklausel"),
     "infektion_haut": (True, "AUB 5.2.4", "Tollwut und Wundstarrkrampf auch bei geringfügigen Verletzungen"),
     "kraftanstrengung": (True, "AUB 1.4.1; BB 1.5", "auch Brüche durch Eigenbewegung; ohne Bandscheiben"),
     "bandscheibe": (True, "AUB 5.2.1", "wenn ein Unfall zu mehr als 50 % Ursache ist"),
     "herzinfarkt": (True, "BB KLASSIK-GARANT", "Herzinfarkt, Schlaganfall, Herz-Kreislauf-Störungen"),
     "bewusstsein": (True, "BB KLASSIK-GARANT", "Alkohol, Medikamente, Krampfanfälle, Zuckerschock"),
     "vergiftung": (True, "BB KLASSIK-GARANT", "Gase und Dämpfe; Vergiftungen bei Kindern bis 18"),
     "ertrinken": (True, "AUB 1.4.3; BB KLASSIK-GARANT", "auch Erfrieren und Höhenkrankheit"),
     "psyche": (False, "AUB 5.2.6", None),
     "organe": (False, "AUB 2.1.2.2.1", "Organe nur in den wählbaren verbesserten Gliedertaxen"),
     "sofortleistung": (True, "Produktübersicht", L("bis 10.000 €", "bis 20.000 €")),
     "luftsport": (False, "AUB 5.1.4", "Luftfahrtrisiko nur als Baustein"),
     "kriegsausland": (True, "AUB 5.1.3", "bis 7 Tage nach Kriegsbeginn"),
     "leistung_ab_grad": (1, "AUB 2.1", None),
     "gliedertaxe_hand": (55, "AUB 2.1.2.2.1", "verbesserte Gliedertaxen KLASSIK/EXKLUSIV wählbar"),
     "gliedertaxe_auge": (50, "AUB 2.1.2.2.1", None),
     "invaliditaet_eintritt": (L(18, 24), L("BB KLASSIK-GARANT 2.1.1", "BB EXKLUSIV 2"), None),
     "invaliditaet_feststellung": (L(24, 36), L("BB KLASSIK-GARANT 2.1.1", "BB EXKLUSIV 2"), None),
     "bergungskosten": (L(75000, 999999), "Produktübersicht", L("bis 75.000 €", "in voller Höhe")),
     "kosmetik": (L(75000, 999999), "Produktübersicht", L("bis 75.000 € ohne Implantate", "in voller Höhe")),
     "reha": (17500, "Produktübersicht", "Reha-Tagegeld 50 € je Tag bis 17.500 €; Physiotherapie bis 30.000 €"),
     "mitwirkung": (L(75, 100), "Produktübersicht; BB Mitwirkung", L("Kürzung erst ab 75 %", "keine Anrechnung")),
     "alkohol": (9, "BB KLASSIK-GARANT", "Kfz-Führer bis 1,5 ‰"),
     "innovationsklausel": (True, "BB 11.1", "Leistungs-Update-Garantie"),
     "mindeststandard_garantie": (True, "BB 11.2", None),
     "besserstellung_vorversicherer": (False, "Produktübersicht", "nur Summen- und Konditionendifferenzdeckung"),
     "kuendigungsverzicht": (False, "AUB 10.3", None),
     "vorsorge": (True, "BB 10.1; 10.2", "Kinder und Eheschließung"),
     "beitragsfreiheit_kinder": (True, "AUB 11.6", "bis zum 21. Lebensjahr"),
     "transparenz_ein_werk": (True, None, "AUB, Besondere Bedingungen und Übersicht in einem Dokument"),
     "transparenz_uebersicht": (True, None, "Produktübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

WGV_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/unfall.pdf",
               dokument="WGV Vertragsunterlagen Unfallversicherung 4000-2302.0626 (AUB 2023)", stand="2026-06", abgerufen="2026-12-16")
def wgv(st):
    b, o, p = st == "basis", st == "optimal", st == "plus"
    S = lambda x, y, z: x if b else (y if o else z)
    return {
     "zecken": (True, "5.2.3", "FSME und Borreliose, Frist 3 Jahre"),
     "infektion_haut": (not b, "5.2.3", S("Standard (Tollwut, Wundstarrkrampf)", "erweitert, z. B. Tierbisse, Insektenstiche", "erweitert, z. B. Tierbisse, Insektenstiche")),
     "kraftanstrengung": (True, "1.4.1; 1.4.2", S(None, "auch Bauch- und Unterleibsbrüche", "auch Bauch- und Unterleibsbrüche")),
     "bandscheibe": (True, "5.2.1", "wenn ein Unfallereignis überwiegende Ursache ist"),
     "herzinfarkt": (True, "5.1.1", "Unfälle infolge Herzinfarkt/Schlaganfall versichert, nicht die Erkrankung selbst"),
     "bewusstsein": (True, "5.1.1", "Medikamente, Übermüdung, Zuckerschock, Herzinfarkt" + S("", "; auch Krampfanfälle", "; auch Krampfanfälle")),
     "vergiftung": (not b, "5.2.5; 5.2.6", S("Nahrungsmittelvergiftungen und Kinder, Gase nur eingeschränkt", "Ausschluss Vergiftungen gilt nicht", "Ausschluss Vergiftungen gilt nicht")),
     "ertrinken": (True, "1.4.3", None),
     "psyche": (p, "5.2.7" + ("; 3.10" if p else ""), S("nicht versichert", "nicht versichert", "psychologische Beratung bis 10 Sitzungen")),
     "organe": (True, "2.1.2.2.1", "Milz, Magen, Darm, Lunge in der Gliedertaxe"),
     "sofortleistung": (not b, "3.7", S("nicht versichert", "10.000 €", "20.000 €")),
     "luftsport": (False, "5.1.4", "als erlaubnispflichtiger Führer ausgeschlossen"),
     "kriegsausland": (True, "5.1.3", "passives Kriegsrisiko"),
     "leistung_ab_grad": (1, "2.1", None),
     "gliedertaxe_hand": (S(55, 55, 75), "2.1.2.2.1", None),
     "gliedertaxe_auge": (S(50, 50, 70), "2.1.2.2.1", None),
     "invaliditaet_eintritt": (S(18, 24, 24), "2.1.1.2", None),
     "invaliditaet_feststellung": (S(24, 30, 36), "2.1.1.2; 2.1.1.3", None),
     "bergungskosten": (S(10000, 75000, 100000), "3.3.2.1", None),
     "kosmetik": (S(10000, 50000, 100000), "3.2", None),
     "reha": (S(0, 1500, 5000), "3.5.2", S("nicht versichert", None, None)),
     "mitwirkung": (S(25, 50, 75), "4.2.2", None),
     "alkohol": (9, "5.1.1", "Grenze nur für Kfz-Führer (1,3 ‰)"),
     "innovationsklausel": (p, "3.11", S("nur PLUS", "nur PLUS", "Leistungs-Update-Garantie für 5 Jahre")),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, None, NG),
     "kuendigungsverzicht": (False, "10.3", None),
     "vorsorge": (True, "3.1", "1 Jahr für Ehepartner und Neugeborene"),
     "beitragsfreiheit_kinder": (False, None, NG),
     "transparenz_ein_werk": (True, None, "drei Tarife in einem Bedingungswerk"),
     "transparenz_uebersicht": (False, None, "keine tabellarische Übersicht"),
     "transparenz_verstaendlich": ("gut", None, "mit Beispielen"),
    }

AL_SRC = dict(url="https://www.hallesche.de/deklarationsvergleich-unfall-pp141.pdf",
              dokument="Alte Leipziger Unfallversicherung, Deklarationsvergleich pp141 (10.2024); ergänzend Bedingungen S 80 (AL-AUB 2014)", stand="2024-10", abgerufen="2026-12-16")
def al(st):
    c0, c1, c2 = st == "compact", st == "classic", st == "comfort"
    S = lambda x, y, z: x if c0 else (y if c1 else z)
    return {
     "zecken": (True, "pp141", None),
     "infektion_haut": (not c0, "pp141", None),
     "kraftanstrengung": (not c0, "pp141; S 80 Leistungsübersicht Nr. 5", S("nur Grunddeckung", "Brüche und Schäden an Gliedmaßen/Wirbelsäule", "Brüche und Schäden an Gliedmaßen/Wirbelsäule")),
     "bandscheibe": (True, "AL-AUB 4.2.1", "wenn ein Unfall zu mehr als 50 % Ursache ist"),
     "herzinfarkt": (not c0, "pp141", None),
     "bewusstsein": (not c0, "pp141", S(None, "Schlaganfall, Herzinfarkt, Krampfanfälle", "auch Diabetes")),
     "vergiftung": (True, "pp141", "Einnahme fester/flüssiger Stoffe und Nahrungsmittel"),
     "ertrinken": (True, "pp141", "tauchtypische Schäden"),
     "psyche": (c2, "pp141", S("nur nach organischer Nervenerkrankung", "nur nach organischer Nervenerkrankung", "psychologische Betreuung 10 Sitzungen")),
     "organe": (not c0, "S 80 Besondere Gliedertaxe Nr. 2", None),
     "sofortleistung": (not c0, "pp141", S("nicht versichert", "10.000 €", "25.000 €")),
     "luftsport": (False, "AL-AUB 4.1.4", "erlaubnispflichtige Luftsportgeräte ausgeschlossen"),
     "kriegsausland": (True, "pp141", S("7 Tage", "14 Tage", "21 Tage")),
     "leistung_ab_grad": (1, "AL-AUB 2.1", None),
     "gliedertaxe_hand": (S(55, O, O), "AL-AUB 2.1.2.2.1", S(None, "verbesserte Gliedertaxe, Wert offen", "verbesserte Gliedertaxe, Wert offen")),
     "gliedertaxe_auge": (S(50, O, O), "AL-AUB 2.1.2.2.1", S(None, "verbesserte Gliedertaxe, Wert offen", "verbesserte Gliedertaxe, Wert offen")),
     "invaliditaet_eintritt": (S(15, 18, 24), "pp141", None),
     "invaliditaet_feststellung": (S(18, 24, 36), "pp141", None),
     "bergungskosten": (S(10000, 75000, 1000000), "pp141", None),
     "kosmetik": (S(10000, 75000, 1000000), "pp141", None),
     "reha": (S(0, 15000, 30000), "pp141", S("nicht versichert", None, None)),
     "mitwirkung": (S(25, 75, 100), "pp141", S(None, "Anrechnung erst ab 75 %", "keine Anrechnung")),
     "alkohol": (9, "pp141", S("Kfz-Führer bis 1,3 ‰", "Kfz-Führer bis 1,5 ‰", "Kfz-Führer bis 1,7 ‰")),
     "innovationsklausel": (True, "pp141", None),
     "mindeststandard_garantie": (c2, "pp141", S("nur comfort", "nur comfort", "Best-Leistungs-Garantie")),
     "besserstellung_vorversicherer": (c2, "pp141", S("nur comfort", "nur comfort", "Vorversicherungsgarantie")),
     "kuendigungsverzicht": (False, "AL-AUB 9.3", None),
     "vorsorge": (not c0, "S 80 Leistungsübersicht Nr. 5", "Familienvorsorge Neugeborene und Ehepartner" if not c0 else "nicht enthalten"),
     "beitragsfreiheit_kinder": (True, "pp141", "bis 18 Jahre"),
     "transparenz_ein_werk": (True, None, "drei Tarife in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Deklarationsvergleich"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

IL_SRC = dict(url="https://www.interlloyd.de/medien/pdf/service/produkthandbuch/handbuch_unfall.pdf",
              dokument="Interlloyd Produkthandbuch Unfallversicherung (Leistungsübersicht Protect Plus, Eurosecure Plus, Infinitus)", stand="2025", abgerufen="2026-12-16")
def il(st):
    pp, ep = st == "protect-plus", st == "eurosecure-plus"
    S = lambda x, y, z: x if pp else (y if ep else z)
    return {
     "zecken": (True, "Übersicht Infektionen", "Infektionen durch Tierbisse und -stiche"),
     "infektion_haut": (not pp, "Übersicht Infektionen", S("nur Tetanus/Tollwut und Tierbisse", "auch sonstige geringfügige Verletzungen", "auch sonstige geringfügige Verletzungen")),
     "kraftanstrengung": (True, "Übersicht Erweiterter Unfallbegriff", "Gesundheitsschäden durch Eigenbewegung"),
     "bandscheibe": (False, "Übersicht Erweiterter Unfallbegriff", "Schäden an Bandscheiben ausgeschlossen"),
     "herzinfarkt": (True, "Übersicht Bewusstseinsstörungen", "Herzinfarkt und Schlaganfall"),
     "bewusstsein": (not pp, "Übersicht Bewusstseinsstörungen", S("Alkohol, Medikamente, Herzinfarkt; Epilepsie, Zuckerschock, Ohnmacht nicht", "inkl. Epilepsie, Zuckerschock, Ohnmacht", "inkl. Epilepsie, Zuckerschock, Ohnmacht")),
     "vergiftung": (True, "Übersicht Erweiterter Unfallbegriff", S("Gase/Stäube; Nahrungsmittel bis 14 Jahre", "Gase/Stäube; Nahrungsmittel bis 18 Jahre", "Gase/Stäube; Nahrungsmittel bis 18 Jahre")),
     "ertrinken": (True, "Übersicht", "inkl. tauchtypischer Schäden"),
     "psyche": (False, "Übersicht", "nur hirnorganisch bedingt"),
     "organe": (not pp, "Übersicht Gliedertaxe", S("Organe nur individuell bemessen", None, None)),
     "sofortleistung": (False, "Übersicht", "Kapitalsofortleistung nur soweit vereinbart"),
     "luftsport": (False, "Übersicht", "nur als Passagier/Flugschüler, Piloten ausgeschlossen"),
     "kriegsausland": (True, "Übersicht", "14 Tage"),
     "leistung_ab_grad": (1, "Übersicht Progression", None),
     "gliedertaxe_hand": (S(70, 70, 75), "Übersicht Gliedertaxe", None),
     "gliedertaxe_auge": (S(65, 70, 75), "Übersicht Gliedertaxe", None),
     "invaliditaet_eintritt": (24, "Übersicht Fristen", None),
     "invaliditaet_feststellung": (36, "Übersicht Fristen", None),
     "bergungskosten": (S(25000, 500000, 1000000), "Übersicht Bergungskosten", S("im Rahmen der Höchstentschädigung 25.000 €?", None, None)),
     "kosmetik": (S(25000, 50000, 75000), "Übersicht Kosten infolge eines Unfalls", "Höchstentschädigung beitragsfrei mitversicherter Kosten"),
     "reha": (S(0, 5000, 5000), "Übersicht Kur- und Reha-Beihilfe", S("nicht versichert", None, None)),
     "mitwirkung": (S(75, 100, 100), "Übersicht Mitwirkung", S("Anrechnung erst ab 75 %", "Verzicht auf Anrechnung", "Verzicht auf Anrechnung")),
     "alkohol": (9, "Übersicht Bewusstseinsstörungen", S("Grenze nur am Steuer (1,3 ‰)", "Grenze nur am Steuer (1,3 ‰)", "Grenze nur am Steuer (1,6 ‰)")),
     "innovationsklausel": (True, "Übersicht Garantien", "Update-Garantie"),
     "mindeststandard_garantie": (True, "Übersicht Garantien", "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse"),
     "besserstellung_vorversicherer": (not (pp or ep), "Übersicht Garantien", "Besitzstandsgarantie bis 5 Jahre nur Infinitus"),
     "kuendigungsverzicht": (False, "Übersicht Kündigung", "Versicherer kann nach Leistung mit 1 Monat kündigen"),
     "vorsorge": (True, "Übersicht", "50.000 € Invalidität / 10.000 € Tod für neue Kinder und Partner"),
     "beitragsfreiheit_kinder": (not pp, "Übersicht Sonstiges", S("nicht versichert", "bis 18. Lebensjahr", "bis 21. Lebensjahr")),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk für alle Tarife"),
     "transparenz_uebersicht": (True, None, "Produkthandbuch mit Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

BY_SRC = dict(url="https://www.diebayerische.de/dam/jcr:7e15b426-3bc6-4cd6-905a-41cc2a1b6a29/333620_leistungsuebersicht_unfall_2025_bf.pdf",
              dokument="die Bayerische Leistungsübersicht Unfall B 333620 (08.2026); ergänzend AVB Unfall 2024 Komfort B 333602", stand="2026-08", abgerufen="2026-12-16")
def by(st):
    s, k = st == "smart", st == "komfort"
    S = lambda x, y, z: x if s else (y if k else z)
    return {
     "zecken": (True, "AVB A 2.12", "Borreliose/FSME nach Insektenstich" + ("?" if s else "")),
     "infektion_haut": (not s, "Leistungsübersicht", None),
     "kraftanstrengung": (True, "Leistungsübersicht", S("Eigenbewegung erst ab Komfort", None, None)),
     "bandscheibe": (True, "AVB G 1.2 a", "wenn ein Unfall zu mehr als 50 % Ursache ist"),
     "herzinfarkt": (True, "AVB A 2.11; Leistungsübersicht", "Bewusstseinsstörung durch Herzinfarkt/Schlaganfall"),
     "bewusstsein": (not (s or k), "Leistungsübersicht", S("Epilepsie/Krampfanfälle nicht versichert", "Epilepsie/Krampfanfälle nicht versichert", "inkl. Epilepsie und Krampfanfälle")),
     "vergiftung": (not s, "Leistungsübersicht", S("nur Nahrungsmittel, keine Gase", "Gase und Nahrungsmittel", "Gase und Nahrungsmittel")),
     "ertrinken": (True, "AVB A 2.4", "inkl. tauchtypischer Schäden"),
     "psyche": (False, "AVB A 2.14", "nur organisch bedingt; 10 Therapiesitzungen nach Überfall"),
     "organe": (True, "Leistungsübersicht; AVB Q 1", None),
     "sofortleistung": (True, "Leistungsübersicht", S("3 %, max. 5.000 €", "5 %, max. 10.000 €", "20 %, max. 20.000 €")),
     "luftsport": (False, "AVB C 9", "nur als Passagier/Flugschüler, Piloten ausgeschlossen"),
     "kriegsausland": (True, "AVB C 8", "bis 28 Tage"),
     "leistung_ab_grad": (1, "AVB B", None),
     "gliedertaxe_hand": (S(55, 75, 90), "Leistungsübersicht; AVB Q 1", None),
     "gliedertaxe_auge": (S(50, 70, 80), "Leistungsübersicht; AVB Q 1", None),
     "invaliditaet_eintritt": (S(15, 24, 36), "Leistungsübersicht", None),
     "invaliditaet_feststellung": (S(18, 30, 36), "Leistungsübersicht", None),
     "bergungskosten": (S(100000, 500000, 999999), "Leistungsübersicht", S(None, None, "ohne Betragsgrenze?")),
     "kosmetik": (S(100000, 500000, 999999), "Leistungsübersicht", S(None, None, "ohne Betragsgrenze?")),
     "reha": (S(300, 900, 3000), "Leistungsübersicht", S("Pauschale 10 €/Tag, max. 30 Tage", "Pauschale 30 €/Tag, max. 30 Tage", "Pauschale 30 €/Tag, max. 100 Tage")),
     "mitwirkung": (S(25, 60, 100), "Leistungsübersicht; AVB F 2", S(None, "Kürzung erst ab 60 %", "keine Anrechnung")),
     "alkohol": (9, "Leistungsübersicht", S("Grenze nur am Steuer (1,1 ‰)", "Grenze nur am Steuer (1,6 ‰)", "Grenze nur am Steuer (1,6 ‰)")),
     "innovationsklausel": (True, "AVB J 1", None),
     "mindeststandard_garantie": (True, "AVB J 2", "GDV-Muster und Arbeitskreis Beratungsprozesse"),
     "besserstellung_vorversicherer": (not (s or k), "Leistungsübersicht", None),
     "kuendigungsverzicht": (False, None, NG),
     "vorsorge": (not s, "Leistungsübersicht", S("nicht versichert", "50.000 € Invalidität", "100.000 € Invalidität")),
     "beitragsfreiheit_kinder": (False, "AVB O 1.1", "nur Beitragsfreiheit beim Tod des versicherten Kindes?"),
     "transparenz_ein_werk": (True, None, "AVB mit Gliedertaxen aller Tarife"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht mit allen Tarifen"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ARAG_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-unfall-schutz.pdf",
                dokument="ARAG Unfall-Schutz, Versicherungsbedingungen A069 07.2025 (AUB 02.2024); ergänzend Prospekt A068 01.2024", stand="2025-07", abgerufen="2026-12-16")
def arag(st):
    b, k = st == "basis", st == "komfort"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "zecken": (True, "B1-4.18.1", "durch Insekten übertragene Krankheiten"),
     "infektion_haut": (False, "B1-4.18.1", "nur bei nicht geringfügigen Verletzungen"),
     "kraftanstrengung": (True, "B1-4.1", S("ohne Meniskus und Bauchbrüche", None, None)),
     "bandscheibe": (True, "B1-4.15", "wenn ein Unfall zu mehr als 50 % Ursache ist"),
     "herzinfarkt": (True, "B1-4.9", None),
     "bewusstsein": (not b, "B1-4.9", S("Epilepsie/diabetisches Koma nicht versichert", "inkl. Epilepsie und diabetischem Koma", "auch Ohnmacht und Hitzereaktionen")),
     "vergiftung": (True, "B1-4.2", "Gase und Nahrungsmittel"),
     "ertrinken": (True, "B1-4.3", "inkl. Tauchen"),
     "psyche": (not (b or k), "B1-4.19", S("nur organisch bedingt", "nur organisch bedingt", "PTBS mit 5 % der Invaliditätssumme")),
     "organe": (True, "B2-1.2 Gliedertaxe", "Niere, Magen, Darm, Milz, Lunge"),
     "sofortleistung": (False, "Prospekt", "Kapitalsoforthilfe nur als Zusatzbaustein"),
     "luftsport": (False, "B1-4.12", "nur als Passagier/Flugschüler, Piloten ausgeschlossen"),
     "kriegsausland": (True, "B1-4.11", "14 Tage"),
     "leistung_ab_grad": (1, "B2-1; Prospekt", "ab 1 %, nur mit Integralfranchise ab 20 %"),
     "gliedertaxe_hand": (S(55, 65, 70), "B2-1.2", None),
     "gliedertaxe_auge": (S(50, 60, 65), "B2-1.2", None),
     "invaliditaet_eintritt": (S(15, 18, 24), "B2-1.1", None),
     "invaliditaet_feststellung": (S(24, 24, 36), "B2-1.1", None),
     "bergungskosten": (S(30000, 500000, 1000000), "B2-9.4; Prospekt", None),
     "kosmetik": (O, "B2-9.2; Prospekt", "versichert, Betrag nicht angegeben"),
     "reha": (S(0, 1500, 5000), "B2-9.6", S("nicht versichert", "Zuordnung 1.500/5.000 € unsicher?", "Zuordnung 1.500/5.000 € unsicher?")),
     "mitwirkung": (S(25, 50, 75), "B3-2", "nach dem 67. Lebensjahr 25/50/50 %"),
     "alkohol": (9, "B1-4.9", "Grenze nur am Steuer (1,1 ‰)"),
     "innovationsklausel": (False, None, NG),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, None, NG),
     "kuendigungsverzicht": (False, "A1-3", "Versicherer kann nach Leistung mit 1 Monat kündigen"),
     "vorsorge": (True, "B2-13", "50.000 € Invalidität / 10.000 € Tod"),
     "beitragsfreiheit_kinder": (True, "B2-11.4", S("bis 18. Lebensjahr", "bis 18. Lebensjahr", "bis 25. Lebensjahr")),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk für alle Tarife"),
     "transparenz_uebersicht": (True, None, "Prospekt mit Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

GO_SRC = dict(url="https://www.barmeniagothaer.de/private-unfallversicherung/",
              dokument="Gothaer Privat Kompakt Unfallversicherung: AVB Klassik/Plus/Premium 216887 und Spar/Basis 216888 (Stand 07/2023) + Tarifvergleich barmeniagothaer.de + Synopse 2023", stand="2023-07", abgerufen="2026-12-16")
def go(st):
    b, k = st == "basis", st == "klassik"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "zecken": (True, "Teil B § 1 Infektionen", "Borreliose und FSME"),
     "infektion_haut": (True, "Tarifvergleich", "infektionsbedingte Invalidität in allen Linien"),
     "kraftanstrengung": (not b, "Tarifvergleich", S("Eigenbewegung nicht versichert", None, None)),
     "bandscheibe": (True, "Teil B § 4 4.2.5", "wenn ein Unfall überwiegende Ursache ist"),
     "herzinfarkt": (not b, "Synopse", S("nur Epilepsie aus früherem Unfall", None, None)),
     "bewusstsein": (not b, "Synopse; Tarifvergleich", S("nur Alkohol und Epilepsie aus früherem Unfall", None, None)),
     "vergiftung": (not (b or k), "Teil B 1.4.2; Tarifvergleich", S("nur Lebensmittelvergiftungen", "nur Lebensmittelvergiftungen, Gase erst ab Plus", "Gase und Lebensmittel")),
     "ertrinken": (True, "Synopse", "inkl. Dekompression"),
     "psyche": (False, None, NG + "?"),
     "organe": (not (b or k), "Teil C Gliedertaxen", S("Gliedertaxe S ohne Organe", "Gliedertaxe M ohne Organe", "Gliedertaxe XL mit Organen")),
     "sofortleistung": (True, "Tarifvergleich", S("20 %", "30 %, mind. 10.000 €", "40 %, mind. 15.000 €")),
     "luftsport": (False, None, NG + "?"),
     "kriegsausland": (True, "Teil B § 4", None),
     "leistung_ab_grad": (1, "Teil B § 2", None),
     "gliedertaxe_hand": (S(55, 70, 75), "Teil C Gliedertaxen", S("Gliedertaxe S, M/XL wählbar", "Gliedertaxe M, L/XL wählbar", "Gliedertaxe XL, XXL wählbar")),
     "gliedertaxe_auge": (S(50, 55, 65), "Teil C Gliedertaxen", None),
     "invaliditaet_eintritt": (S(15, 18, 24), "Synopse", None),
     "invaliditaet_feststellung": (S(21, 24, 30), "Synopse", None),
     "bergungskosten": (S(15000, 50000, 1000000), "Tarifvergleich", None),
     "kosmetik": (S(15000, 50000, 1000000), "Tarifvergleich", None),
     "reha": (S(0, 2500, 25000), "Synopse", S("nicht versichert", None, None)),
     "mitwirkung": (S(40, 50, 100), "Synopse", S(None, None, "keine Kürzung außer bei festgelegten Krankheiten")),
     "alkohol": (9, "Synopse", S("Grenze nur am Steuer (1,1 ‰)", "Grenze nur am Steuer (1,3 ‰)", "Grenze nur am Steuer (1,5 ‰)")),
     "innovationsklausel": (True, "§ 17 Garantie-Paket", "Gothaer Innovationsklausel" + ("?" if b else "")),
     "mindeststandard_garantie": (not b, "Garantie-Paket", S("nicht gefunden", "GDV AUB 2020 und Arbeitskreis Beratungsprozesse", "GDV AUB 2020 und Arbeitskreis Beratungsprozesse")),
     "besserstellung_vorversicherer": (False, None, NG),
     "kuendigungsverzicht": (False, None, NG),
     "vorsorge": (O, None, "nicht gefunden"),
     "beitragsfreiheit_kinder": (O, None, "nicht gefunden"),
     "transparenz_ein_werk": (False, None, "zwei Bedingungswerke (Spar/Basis und Klassik/Plus/Premium)"),
     "transparenz_uebersicht": (True, None, "Tarifvergleich auf barmeniagothaer.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

WU_SRC = dict(url="https://www.wuerttembergische.de/gesundheit/unfallversicherung/",
              dokument="Württembergische AUB Kompakt 4042, Komfort 4043, Premium 4044 (Stand 01.06.2026) + Tarifvergleich wuerttembergische.de", stand="2026-06", abgerufen="2026-12-16")
def wu(st):
    a, k = st == "kompakt", st == "komfort"
    S = lambda x, y, z: x if a else (y if k else z)
    return {
     "zecken": (True, "5.2.4", "Borreliose und FSME ausdrücklich"),
     "infektion_haut": (False, "5.2.4", "nur bei nicht nur geringfügigen Verletzungen"),
     "kraftanstrengung": (True, "1.4.2", S("ohne Menisken und Bandscheiben", "ohne Menisken und Bandscheiben", "inkl. Menisken, ohne Bandscheiben")),
     "bandscheibe": (True, "5.2.1", "wenn ein Unfall zu mehr als 50 % Ursache ist"),
     "herzinfarkt": (not a, "5.1.1", S("Unfälle durch Schlaganfall ausgeschlossen (Produktseite abweichend)", None, None)),
     "bewusstsein": (not a, "5.1.1", S("Bewusstseinsstörungen und Krampfanfälle ausgeschlossen", "inkl. Epilepsie", "inkl. Epilepsie")),
     "vergiftung": (not a, "1.4.6; 5.2.5", S("nur Kinder unter 14", "Gase und Nahrungsmittel", "Gase und Nahrungsmittel")),
     "ertrinken": (True, "1.4.1; 1.4.4", "inkl. tauchtypischer Schäden"),
     "psyche": (False, "5.2.6", "nur organisch bedingt"),
     "organe": (not a, "2.2.1.2.2.1", S("innere Organe nicht in der Gliedertaxe", "Niere, Milz", "Niere, Milz, Lunge, Magen, Darm")),
     "sofortleistung": (True, "2.2.5", "bei Schwerstverletzungen"),
     "luftsport": (not (a or k), S("5.1.4", "5.1.4", "1.4.9"), S("Piloten ausgeschlossen", "Piloten ausgeschlossen", "auch als Führer von Luftfahrzeugen")),
     "kriegsausland": (True, "5.1.3", S("14 Tage", "21 Tage", "28 Tage")),
     "leistung_ab_grad": (1, "2.2.1", None),
     "gliedertaxe_hand": (S(55, 70, 80), "2.2.1.2.2.1", None),
     "gliedertaxe_auge": (S(50, 55, 70), "2.2.1.2.2.1", None),
     "invaliditaet_eintritt": (S(18, 21, 30), "2.2.1.1.2", None),
     "invaliditaet_feststellung": (S(18, 21, 30), "2.2.1.1.3", None),
     "bergungskosten": (S(75000, 100000, 250000), "Tarifvergleich", None),
     "kosmetik": (S(75000, 100000, 250000), "Tarifvergleich", "inkl. Tattoos"),
     "reha": (S(0, 5000, 20000), "Tarifvergleich", S("nicht versichert", None, None)),
     "mitwirkung": (S(25, 50, 75), "3.2", None),
     "alkohol": (S(0, 2, 9), "5.1.1", S("Bewusstseinsstörung durch Alkohol nicht versichert", "2,0 ‰, am Steuer 1,1 ‰", "Grenze nur am Steuer (1,5 ‰)")),
     "innovationsklausel": (not a, S(None, "2.3.1", "2.3.1"), S(NG, "Update-Garantie", "Update-Garantie")),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (not (a or k), S(None, None, "2.3.2"), S(NG, NG, "bis 5 Jahre nach Vertragsbeginn")),
     "kuendigungsverzicht": (False, "10.2", "Kündigungsrechte nach Leistungsfall"),
     "vorsorge": (True, "2.4.1", "neue Kinder und Ehepartner für 1 Jahr"),
     "beitragsfreiheit_kinder": (True, "11.6.1", "bis 18. Lebensjahr"),
     "transparenz_ein_werk": (True, None, "eigenes vollständiges Bedingungswerk je Tarif"),
     "transparenz_uebersicht": (True, None, "Tarifvergleich auf wuerttembergische.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

DEVK_SRC = dict(url="https://www.devk.de/media/content/download/produkte/unfall/DEVK-Unfall-Kundeninfo-41070-2024-03.pdf",
                dokument="DEVK Unfallversicherung Kundeninformation 41070 (Druck 03/2024, AUB Stand 08/2021) + Produktinfo 08506-904 03/2024", stand="2024-03", abgerufen="2026-12-16")
def devk(st):
    b, k = st == "basis", st == "komfort"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "zecken": (True, "5.2.4", "Borreliose und FSME"),
     "infektion_haut": (False, "5.2.4", "nur Infektion durch Unfallverletzung"),
     "kraftanstrengung": (True, "1.4.1", S("Eigenbewegung erst im Premium", "Eigenbewegung erst im Premium", "inkl. Eigenbewegung")),
     "bandscheibe": (False, "5.2.1", "ausgeschlossen"),
     "herzinfarkt": (not b, "Leistungstabelle", None),
     "bewusstsein": (not b, "Leistungstabelle", S("nur Alkohol bis 1,1 ‰", "inkl. Anfälle", "inkl. Anfälle und Medikamente")),
     "vergiftung": (True, "Leistungstabelle", "Gase, Säuren, Nahrungsmittel"),
     "ertrinken": (True, "Leistungstabelle", "inkl. tauchtypischer Schäden"),
     "psyche": (False, None, S("nicht versichert", "nur psychologische Betreuung bis 1.000 €", "nur psychologische Betreuung bis 2.000 €")),
     "organe": (O, None, "nicht gefunden"),
     "sofortleistung": (True, "Produktinfo", "bis 10.000 € bei Schwerverletzungen?"),
     "luftsport": (False, "5.1.4", "Piloten ausgeschlossen?"),
     "kriegsausland": (True, "Leistungstabelle", S("10 Tage", "21 Tage", "30 Tage")),
     "leistung_ab_grad": (1, "Leistungstabelle", None),
     "gliedertaxe_hand": (S(55, 65, 75), "Leistungstabelle", None),
     "gliedertaxe_auge": (S(50, 50, 70), "Leistungstabelle", None),
     "invaliditaet_eintritt": (S(15, 24, 24), "Leistungstabelle", None),
     "invaliditaet_feststellung": (S(15, 24, 36), "Leistungstabelle", None),
     "bergungskosten": (S(25000, 50000, 100000), "Leistungstabelle", None),
     "kosmetik": (S(15000, 50000, 100000), "Leistungstabelle", None),
     "reha": (O, "9.11; Produktinfo", "Kurkostenbeihilfe bis 10.000 € und Reha-Paket bis 7.500 €, Tarifzuordnung offen"),
     "mitwirkung": (S(25, 50, 60), "Leistungstabelle", None),
     "alkohol": (S(1.1, 1.2, 1.3), "Leistungstabelle", "Promillegrenze für Bewusstseinsstörungen"),
     "innovationsklausel": (False, None, NG),
     "mindeststandard_garantie": (False, None, NG),
     "besserstellung_vorversicherer": (False, None, NG),
     "kuendigungsverzicht": (False, None, NG),
     "vorsorge": (False, None, NG),
     "beitragsfreiheit_kinder": (True, "Leistungstabelle", None),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk mit Leistungstabelle"),
     "transparenz_uebersicht": (True, None, "Leistungstabelle mit allen Tarifen"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

UNI_SRC = dict(url="https://www.universa.de/site/assets/files/62536/versicherungsbedingungen_unfallversicherung_uvb-100_04_23.pdf",
               dokument="uniVersa Versicherungsbedingungen Unfallversicherung UVB-100 (04.23), Tarife Komfort und Exklusiv", stand="2023-04", abgerufen="2026-12-16")
def uni(ex):
    L = lambda a, b: b if ex else a
    return {
     "zecken": (True, "1.4.4", "durch Zecken übertragene Infektionen"),
     "infektion_haut": (ex, L("5.2.3", "Tarif B"), L("nur nicht geringfügige Verletzungen", "Wundinfektion bei Hautverletzung")),
     "kraftanstrengung": (True, L("1.4.1", "Tarif B"), L("nur erhöhte Kraftanstrengung", "auch normale Eigenbewegung")),
     "bandscheibe": (True, "5.2.1", "wenn ein Unfall überwiegende Ursache ist"),
     "herzinfarkt": (False, "1.5", "nur Unfallfolgen?"),
     "bewusstsein": (L(False, O), "5.1.1", L("ausgeschlossen", "nicht gelesen")),
     "vergiftung": (ex, L("1.5", "Tarif B"), L("nur Schluckvergiftung", "auch Gase und Dämpfe")),
     "ertrinken": (True, "2.10.1.3", "inkl. Dekompressionskammer"),
     "psyche": (False, "5.2.4", None),
     "organe": (ex, L("2.1.2.2.1", "Tarif B Gliedertaxe"), L(None, "Niere, Milz, Magen, Darm, Lunge")),
     "sofortleistung": (True, "Übergangsleistung", "bei schweren Verletzungen?"),
     "luftsport": (False, "5.1.4", "Piloten und Besatzung ausgeschlossen"),
     "kriegsausland": (True, "5.1.3", "14 Tage, bei Festsitzen + 7 Tage"),
     "leistung_ab_grad": (1, "2.1", None),
     "gliedertaxe_hand": (L(55, 70), "Gliedertaxe", None),
     "gliedertaxe_auge": (L(50, 60), "Gliedertaxe", None),
     "invaliditaet_eintritt": (L(18, 24), "2.1.1", None),
     "invaliditaet_feststellung": (L(24, 36), "2.1.1", None),
     "bergungskosten": (O, "2.10", "bis zur vereinbarten Versicherungssumme"),
     "kosmetik": (O, "2.10", "bis zur vereinbarten Versicherungssumme"),
     "reha": (O, "Kurbeihilfe", "in Höhe der vereinbarten Versicherungssumme"),
     "mitwirkung": (L(30, 100), "3", L("Kürzung erst ab 30 %", "keine Kürzung")),
     "alkohol": (9, "5.1.1", "Grenze nur am Steuer (1,3 ‰)" + L("", "?")),
     "innovationsklausel": (False, None, NG),
     "mindeststandard_garantie": (True, "19", "Abweichungen von AUB 2020 nur zugunsten des Kunden"),
     "besserstellung_vorversicherer": (False, None, NG),
     "kuendigungsverzicht": (False, None, NG),
     "vorsorge": (True, "Vorsorge", L("25.000 € Invalidität", "50.000 € Invalidität")),
     "beitragsfreiheit_kinder": (True, "11.7", "bis 18. Lebensjahr"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk für alle Tarife"),
     "transparenz_uebersicht": (False, None, "keine Leistungsübersicht gefunden"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

SV_SRC = dict(url="https://www.sparkassenversicherung.de/export/sites/svag/_resources/download_galerien/bedingungen/23-701.pdf",
              dokument="SV PrivatSchutz Unfall Basis 23-701, Komfort 23-702, Top 23-703 (Fassung 09/2021)", stand="2021-09", abgerufen="2026-12-16")
def sv(st):
    b, k = st == "basis", st == "komfort"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "zecken": (True, "4.2.3.2", S("nur FSME", "nur FSME", "FSME und Borreliose")),
     "infektion_haut": (False, "4.2.3.1", "ausgeschlossen, außer Tetanus/Tollwut"),
     "kraftanstrengung": (True, "1.4", "inkl. Meniskus, ohne Bandscheiben"),
     "bandscheibe": (True, "1.4", "wenn ein Unfall überwiegende Ursache ist"),
     "herzinfarkt": (not b, "4.1.1.2", S("nicht geregelt", None, None)),
     "bewusstsein": (False, "4.1.1", S("ausgeschlossen", "ausgeschlossen", "nur Alkohol unter 1,3 ‰ und Medikamente; Anfälle ausgeschlossen")),
     "vergiftung": (not (b or k), "1.4.1; 4.2.4", S("Gase ja, Nahrungsmittel ab 10 Jahren ausgeschlossen", "Gase ja, Nahrungsmittel ab 10 Jahren ausgeschlossen", "Gase und Nahrungsmittel")),
     "ertrinken": (True, "1.4.3; 1.4.4", "inkl. tauchtypischer Schäden"),
     "psyche": (False, "4.2.5", None),
     "organe": (False, "2.1.2.2.1", "innere Organe nicht in der Gliedertaxe"),
     "sofortleistung": (not b, S(None, "2.11", "2.11"), S("nicht versichert", "5.000 € bei schweren Verletzungen", "10.000 € bei schweren Verletzungen")),
     "luftsport": (False, "4.1.4", "Piloten ausgeschlossen"),
     "kriegsausland": (True, "4.1.3", "7 Tage"),
     "leistung_ab_grad": (O, "2.1.2.2", "Schwelle vertraglich vereinbart"),
     "gliedertaxe_hand": (S(55, 55, 60), "2.1.2.2.1", None),
     "gliedertaxe_auge": (50, "2.1.2.2.1", None),
     "invaliditaet_eintritt": (24, "2.1.1.1", None),
     "invaliditaet_feststellung": (24, "2.1.1.1", None),
     "bergungskosten": (S(10000, 25000, 50000), "2.7.3", None),
     "kosmetik": (S(5000, 10000, 15000), "2.8", None),
     "reha": (S(1000, 2500, 5000), "2.5", "Kurkostenbeihilfe"),
     "mitwirkung": (S(25, 30, 40), "3", None),
     "alkohol": (S(0, 0, 1.3), "4.1.1.1", S("Bewusstseinsstörung durch Alkohol ausgeschlossen", "Bewusstseinsstörung durch Alkohol ausgeschlossen", "versichert unter 1,3 ‰")),
     "innovationsklausel": (not (b or k), S(None, None, "15"), S(NG + "?", NG + "?", "Update-Garantie für 5 Jahre")),
     "mindeststandard_garantie": (False, None, "nicht im Spartenteil, Allgemeiner Teil nicht gelesen?"),
     "besserstellung_vorversicherer": (False, None, NG + "?"),
     "kuendigungsverzicht": (False, None, NG + "?"),
     "vorsorge": (True, "2.9", "50.000 € Invalidität, 3 bis 6 Monate"),
     "beitragsfreiheit_kinder": (True, "9", "bis 18. Lebensjahr"),
     "transparenz_ein_werk": (False, None, "Spartenteil je Tarif plus Allgemeiner Teil SVPS-AT"),
     "transparenz_uebersicht": (False, None, "keine Leistungsübersicht gefunden"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

LVMU_SRC = dict(url="https://www.lvm.de/dam/jcr:c96cbc31-77ef-4415-969d-78f6eb71a3cc/031-unfall-vertragsunterlagen-u-528.2024-05-06-13-32-30.pdf",
                dokument="LVM Unfallversicherung Vertragsgrundlagen U 528 (LVM AUB 2024 + Besondere Bedingungen) + Broschüre W 3112 (03.2026)", stand="2024-05", abgerufen="2026-12-16")
def lvmu():
    return {
     "zecken": (True, "BB erweiterter Unfallschutz 20", "FSME und Borreliose"),
     "infektion_haut": (False, "AUB 5.2.4", "nur nicht geringfügige Verletzungen"),
     "kraftanstrengung": (True, "BB erweiterter Unfallschutz 8", "Eigenbewegung inkl. Knochenbrüche, ohne Menisken/Bandscheiben"),
     "bandscheibe": (True, "AUB 5.2.1", "wenn ein Unfall zu mehr als 50 % Ursache ist"),
     "herzinfarkt": (True, "BB 13", None),
     "bewusstsein": (True, "BB 13", "Epilepsie, Schwindel, Ohnmacht, Diabetes, Medikamente"),
     "vergiftung": (False, "BB 6; AUB 5.2.5", "Gase ja, Nahrungsmittel nur unter 18 Jahren"),
     "ertrinken": (True, "BB 4; BB 9", "inkl. Tauchunfälle"),
     "psyche": (False, "AUB 5.2.6", None),
     "organe": (True, "Gliedertaxe Standard", "Niere 25 %, Milz 10 %"),
     "sofortleistung": (True, "BB Sofortleistung 3", "in Höhe der vereinbarten Summe"),
     "luftsport": (True, "BB 15", "auch als Pilot von Flugzeugen und Segelflugzeugen, ohne Kunstflug"),
     "kriegsausland": (True, "AUB 5.1.3", "7 Tage"),
     "leistung_ab_grad": (1, "AUB 2.1", None),
     "gliedertaxe_hand": (55, "AUB 2.1.2.2.1", "verbesserte Gliedertaxe 70 % wählbar"),
     "gliedertaxe_auge": (50, "AUB 2.1.2.2.1", "verbesserte Gliedertaxe 60 % wählbar"),
     "invaliditaet_eintritt": (24, "BB 19", "bei Infektionen 39 Monate"),
     "invaliditaet_feststellung": (24, "BB 19", None),
     "bergungskosten": (100000, "Broschüre", "bis 100.000 €"),
     "kosmetik": (100000, "Broschüre", "bis 100.000 €"),
     "reha": (100000, "Broschüre", "Reha bis 100.000 €?"),
     "mitwirkung": (40, "AUB 3", None),
     "alkohol": (1.6, "BB 14", "nicht beim Führen von Kraftfahrzeugen"),
     "innovationsklausel": (False, None, NG + "?"),
     "mindeststandard_garantie": (False, None, NG + "?"),
     "besserstellung_vorversicherer": (False, None, NG + "?"),
     "kuendigungsverzicht": (False, None, NG + "?"),
     "vorsorge": (True, "BB Vorsorge", "Familien-Vorsorge-Versicherung?"),
     "beitragsfreiheit_kinder": (True, "AUB 11.6", "bis 18. Lebensjahr"),
     "transparenz_ein_werk": (True, None, "AUB und Besondere Bedingungen in einem Dokument"),
     "transparenz_uebersicht": (False, None, "nur Broschüre"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ZU_SRC = dict(url="https://edge.sitecorecloud.io/zurichinsur2cd7-zwpde6f08-prodd5db-4bb2/media/project/zurich-headless/germany/docs/downloads/zas/zurich-leistungsuebersicht-unfallversicherung.pdf",
              dokument="Zurich Leistungsübersicht Unfallversicherung (Basis, Top); ergänzend Klauseln Top-Tarif 2026-07", stand="2026-07", abgerufen="2026-12-16")
def zu(top):
    L = lambda a, b: b if top else a
    return {
     "zecken": (True, "Leistungsübersicht", "Insektenstiche und Tierbisse?"),
     "infektion_haut": (True, "Leistungsübersicht", "Wundinfektionen?"),
     "kraftanstrengung": (True, "Leistungsübersicht", L("nur erhöhte Kraftanstrengung", "inkl. Eigenbewegung")),
     "bandscheibe": (top, "Leistungsübersicht", None),
     "herzinfarkt": (top, "Leistungsübersicht", None),
     "bewusstsein": (False, "Leistungsübersicht", "Krampfanfälle erst im Premium-Tarif"),
     "vergiftung": (top, "Leistungsübersicht", L("nur Gase", "Gase und Nahrungsmittel")),
     "ertrinken": (True, "Leistungsübersicht", "inkl. Tauchen"),
     "psyche": (top, "Leistungsübersicht", L(None, "psychologische Therapie bis 1.000 €?")),
     "organe": (O, None, "Tarifzuordnung unklar"),
     "sofortleistung": (L(O, True), "Leistungsübersicht", L("Zuordnung unklar", "Knochenbruch 1.000 €; Schwerverletzung?")),
     "luftsport": (O, None, "nicht angegeben"),
     "kriegsausland": (True, "Leistungsübersicht", L("7 Tage", "30 Tage")),
     "leistung_ab_grad": (1, "Leistungsübersicht", "Rente ab 50 %"),
     "gliedertaxe_hand": (L(55, 70), "Leistungsübersicht", None),
     "gliedertaxe_auge": (L(50, 60), "Leistungsübersicht", None),
     "invaliditaet_eintritt": (L(18, 30), "Leistungsübersicht", None),
     "invaliditaet_feststellung": (L(18, 30), "Leistungsübersicht", None),
     "bergungskosten": (L(20000, 75000), "Leistungsübersicht", None),
     "kosmetik": (L(20000, 75000), "Leistungsübersicht", "Spaltenzuordnung?"),
     "reha": (L(0, 10000), "Leistungsübersicht", L("nicht versichert", "Rehamaßnahmen; Kurgeld 5.000 €")),
     "mitwirkung": (L(25, 50), "Leistungsübersicht", None),
     "alkohol": (2, "Leistungsübersicht", L("2,0 ‰; Kfz 0,5 ‰, Fahrrad 1,6 ‰", "2,0 ‰; Kfz 1,1 ‰, Fahrrad 1,6 ‰")),
     "innovationsklausel": (True, "Leistungsübersicht", "Innovationsversprechen"),
     "mindeststandard_garantie": (True, "Leistungsübersicht", "GDV-Musterbedingungen Stand 12/2020"),
     "besserstellung_vorversicherer": (False, None, NG + "?"),
     "kuendigungsverzicht": (False, None, NG + "?"),
     "vorsorge": (True, "Leistungsübersicht", L("Familienvorsorge 50.000 €", "Familienvorsorge 100.000 €")),
     "beitragsfreiheit_kinder": (True, "Leistungsübersicht", None),
     "transparenz_ein_werk": (False, None, "Bedingungen mit Klauseln je Tarif"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht Basis/Top/Premium"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

NU_SRC = dict(url="https://www.nuernberger.de/pdf/AU692_p.pdf",
              dokument="Nürnberger Unfallversicherung Private Line, Produktübersicht AU692 (Fassung 2026.07)", stand="2026-07", abgerufen="2026-12-16")
def nu(st):
    a, k = st == "kompakt", st == "komfort"
    S = lambda x, y, z: x if a else (y if k else z)
    return {
     "zecken": (True, "Produktübersicht", "FSME durch Zeckenbiss"),
     "infektion_haut": (False, "Produktübersicht", "Infektionen durch Insektenstiche/Tierbisse ausgeschlossen"),
     "kraftanstrengung": (True, "Produktübersicht", "Verrenkungen/Zerrungen durch Kraftanstrengung; Eigenbewegung ausgeschlossen"),
     "bandscheibe": (O, None, "nicht angegeben"),
     "herzinfarkt": (True, "Produktübersicht", None),
     "bewusstsein": (not (a or k), "Produktübersicht", S("Krampfanfälle ausgeschlossen", "Krampfanfälle ausgeschlossen", "inkl. Krampfanfälle")),
     "vergiftung": (True, "Produktübersicht", "Einatmen und Einnehmen"),
     "ertrinken": (True, "Produktübersicht", "inkl. Tauchunfälle"),
     "psyche": (not a, "Produktübersicht", S("nicht versichert", "Pauschale 1.000 € bei psychischer Störung nach schwerem Unfall", "Pauschale 2.000 €")),
     "organe": (O, None, "Gliedertaxe nicht in der Übersicht"),
     "sofortleistung": (True, "Produktübersicht", S("2.500 €", "10.000 €", "20.000 €")),
     "luftsport": (False, "Produktübersicht", "nur als Fluggast?"),
     "kriegsausland": (True, "Produktübersicht", "21 Tage"),
     "leistung_ab_grad": (1, "Produktübersicht", "Rente ab 50 %"),
     "gliedertaxe_hand": (O, None, "nicht in der Übersicht"),
     "gliedertaxe_auge": (O, None, "nicht in der Übersicht"),
     "invaliditaet_eintritt": (S(15, 18, 24), "Produktübersicht", None),
     "invaliditaet_feststellung": (S(21, 24, 30), "Produktübersicht", None),
     "bergungskosten": (S(30000, 75000, 100000), "Produktübersicht", None),
     "kosmetik": (S(25000, 50000, 100000), "Produktübersicht", None),
     "reha": (2500, "Produktübersicht", "Kurbehandlung 2.500 €, Physiotherapie 1.500 €, Reha-Manager bis 20.000 €"),
     "mitwirkung": (S(40, 50, 60), "Produktübersicht", None),
     "alkohol": (9, "Produktübersicht", "Alkoholeinfluss bei Volljährigen ohne Grenzwert genannt?"),
     "innovationsklausel": (True, "Produktübersicht", "Innovationsgarantie"),
     "mindeststandard_garantie": (False, None, "nicht angegeben"),
     "besserstellung_vorversicherer": (False, None, "nicht angegeben"),
     "kuendigungsverzicht": (False, None, "nicht angegeben"),
     "vorsorge": (True, "Produktübersicht", S("bis 56.250 € für 12 Monate", "bis 87.500 €", "bis 105.000 €")),
     "beitragsfreiheit_kinder": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AVB nicht öffentlich"),
     "transparenz_uebersicht": (True, None, "Produktübersicht mit allen Tarifen"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

TARIFE = [
 T(id="huk-unfall-basis", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Unfallversicherung", tarif="Basis", stufe="basis", quelle=HUK_SRC, k=huk(False)),
 T(id="huk-unfall-classic", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Unfallversicherung", tarif="Classic", stufe="komfort", quelle=HUK_SRC, k=huk(True)),
 T(id="vrk-unfall-basis", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Unfallversicherung", tarif="Basis", stufe="basis", quelle=VRK_SRC, k=huk(False), hinweis="Gleicher Bedingungsaufbau wie HUK-COBURG (AUB 2024)."),
 T(id="vrk-unfall-classic", gesellschaft="vrk-sachversicherung-ag", anbieter="VRK", produkt="Unfallversicherung", tarif="Classic", stufe="komfort", quelle=VRK_SRC, k=huk(True), hinweis="Gleicher Bedingungsaufbau wie HUK-COBURG (AUB 2024)."),
 T(id="allianz-unfall-basis", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Unfallversicherung", tarif="Basis", stufe="basis", quelle=ALZ_SRC("7050", "Basis"), k=alz(False)),
 T(id="allianz-unfall-komfort", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Unfallversicherung", tarif="Komfort", stufe="komfort", quelle=ALZ_SRC("7052", "Komfort"), k=alz(True)),
 T(id="vhv-unfall-klassik-garant", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Unfallversicherung", tarif="KLASSIK-GARANT", stufe="komfort", quelle=VHV_SRC, k=vhv(False)),
 T(id="vhv-unfall-exklusiv", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Unfallversicherung", tarif="EXKLUSIV", stufe="premium", quelle=VHV_SRC, k=vhv(True)),
 T(id="wgv-unfall-basis", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Unfallversicherung", tarif="BASIS", stufe="basis", quelle=WGV_SRC, k=wgv("basis")),
 T(id="wgv-unfall-optimal", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Unfallversicherung", tarif="OPTIMAL", stufe="komfort", quelle=WGV_SRC, k=wgv("optimal")),
 T(id="wgv-unfall-plus", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Unfallversicherung", tarif="PLUS", stufe="premium", quelle=WGV_SRC, k=wgv("plus")),
 T(id="alte-leipziger-unfall-compact", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Unfallversicherung", tarif="compact", stufe="basis", quelle=AL_SRC, k=al("compact")),
 T(id="alte-leipziger-unfall-classic", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Unfallversicherung", tarif="classic", stufe="komfort", quelle=AL_SRC, k=al("classic")),
 T(id="alte-leipziger-unfall-comfort", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Unfallversicherung", tarif="comfort", stufe="premium", quelle=AL_SRC, k=al("comfort")),
 T(id="interlloyd-unfall-protect-plus", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Unfallversicherung", tarif="Protect Plus", stufe="basis", quelle=IL_SRC, k=il("protect-plus")),
 T(id="interlloyd-unfall-eurosecure-plus", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Unfallversicherung", tarif="Eurosecure Plus", stufe="komfort", quelle=IL_SRC, k=il("eurosecure-plus")),
 T(id="interlloyd-unfall-infinitus", gesellschaft="interlloyd-versicherung-ag", anbieter="Interlloyd", produkt="Unfallversicherung", tarif="Infinitus", stufe="premium", quelle=IL_SRC, k=il("infinitus")),
 T(id="bayerische-unfall-smart", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Unfallversicherung", tarif="Smart", stufe="basis", quelle=BY_SRC, k=by("smart")),
 T(id="bayerische-unfall-komfort", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Unfallversicherung", tarif="Komfort", stufe="komfort", quelle=BY_SRC, k=by("komfort")),
 T(id="bayerische-unfall-prestige", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Unfallversicherung", tarif="Prestige", stufe="premium", quelle=BY_SRC, k=by("prestige")),
 T(id="arag-unfall-basis", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Unfall-Schutz", tarif="Basis", stufe="basis", quelle=ARAG_SRC, k=arag("basis")),
 T(id="arag-unfall-komfort", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Unfall-Schutz", tarif="Komfort", stufe="komfort", quelle=ARAG_SRC, k=arag("komfort")),
 T(id="arag-unfall-premium", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Unfall-Schutz", tarif="Premium", stufe="premium", quelle=ARAG_SRC, k=arag("premium")),
 T(id="gothaer-unfall-basis", gesellschaft="gothaer-allgemeine-ag", anbieter="BarmeniaGothaer", produkt="Privat Kompakt Unfallversicherung", tarif="Basis", stufe="basis", quelle=GO_SRC, k=go("basis")),
 T(id="gothaer-unfall-klassik", gesellschaft="gothaer-allgemeine-ag", anbieter="BarmeniaGothaer", produkt="Privat Kompakt Unfallversicherung", tarif="Klassik", stufe="komfort", quelle=GO_SRC, k=go("klassik")),
 T(id="gothaer-unfall-premium", gesellschaft="gothaer-allgemeine-ag", anbieter="BarmeniaGothaer", produkt="Privat Kompakt Unfallversicherung", tarif="Premium", stufe="premium", quelle=GO_SRC, k=go("premium")),
 T(id="wuerttembergische-unfall-kompakt", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Unfallversicherung", tarif="Kompakt", stufe="basis", quelle=WU_SRC, k=wu("kompakt")),
 T(id="wuerttembergische-unfall-komfort", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Unfallversicherung", tarif="Komfort", stufe="komfort", quelle=WU_SRC, k=wu("komfort")),
 T(id="wuerttembergische-unfall-premium", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Unfallversicherung", tarif="Premium", stufe="premium", quelle=WU_SRC, k=wu("premium")),
 T(id="devk-unfall-basis", gesellschaft="devk-allgemeine-versicherung", anbieter="DEVK", produkt="Unfallversicherung", tarif="Basis", stufe="basis", quelle=DEVK_SRC, k=devk("basis")),
 T(id="devk-unfall-komfort", gesellschaft="devk-allgemeine-versicherung", anbieter="DEVK", produkt="Unfallversicherung", tarif="Komfort", stufe="komfort", quelle=DEVK_SRC, k=devk("komfort")),
 T(id="devk-unfall-premium", gesellschaft="devk-allgemeine-versicherung", anbieter="DEVK", produkt="Unfallversicherung", tarif="Premium", stufe="premium", quelle=DEVK_SRC, k=devk("premium")),
 T(id="universa-unfall-komfort", gesellschaft="universa-allgemeine-versicherung", anbieter="uniVersa", produkt="Unfallversicherung", tarif="Komfort", stufe="komfort", quelle=UNI_SRC, k=uni(False)),
 T(id="universa-unfall-exklusiv", gesellschaft="universa-allgemeine-versicherung", anbieter="uniVersa", produkt="Unfallversicherung", tarif="Exklusiv", stufe="premium", quelle=UNI_SRC, k=uni(True)),
 T(id="sv-unfall-basis", gesellschaft="sv-sparkassenversicherung-gebaudeversicherung", anbieter="SV SparkassenVersicherung", produkt="SV PrivatSchutz Unfall", tarif="Basis", stufe="basis", quelle=SV_SRC, k=sv("basis")),
 T(id="sv-unfall-komfort", gesellschaft="sv-sparkassenversicherung-gebaudeversicherung", anbieter="SV SparkassenVersicherung", produkt="SV PrivatSchutz Unfall", tarif="Komfort", stufe="komfort", quelle=SV_SRC, k=sv("komfort")),
 T(id="sv-unfall-top", gesellschaft="sv-sparkassenversicherung-gebaudeversicherung", anbieter="SV SparkassenVersicherung", produkt="SV PrivatSchutz Unfall", tarif="Top", stufe="premium", quelle=SV_SRC, k=sv("top")),
 T(id="lvm-unfall-basis", gesellschaft="lvm-sach", anbieter="LVM", produkt="Unfallversicherung", tarif="Basis", stufe="komfort", quelle=LVMU_SRC, k=lvmu()),
 T(id="zurich-unfall-basis", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="Unfallversicherung", tarif="Basis", stufe="basis", quelle=ZU_SRC, k=zu(False)),
 T(id="zurich-unfall-top", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="Unfallversicherung", tarif="Top", stufe="komfort", quelle=ZU_SRC, k=zu(True)),
 T(id="nuernberger-unfall-kompakt", gesellschaft="nurnberger-allgemeine", anbieter="Nürnberger", produkt="Unfallversicherung Private Line", tarif="Kompakt", stufe="basis", quelle=NU_SRC, k=nu("kompakt")),
 T(id="nuernberger-unfall-komfort", gesellschaft="nurnberger-allgemeine", anbieter="Nürnberger", produkt="Unfallversicherung Private Line", tarif="Komfort", stufe="komfort", quelle=NU_SRC, k=nu("komfort")),
 T(id="nuernberger-unfall-premium", gesellschaft="nurnberger-allgemeine", anbieter="Nürnberger", produkt="Unfallversicherung Private Line", tarif="Premium", stufe="premium", quelle=NU_SRC, k=nu("premium")),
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
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "unfall", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-unfall.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
