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
     "kostenminderung": (True, "E.2.1.3", "nur Abstimmung Kosten verursachender Maßnahmen, soweit zumutbar"),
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
     "aufhebungsvertrag": (S(False, True, True), "§ 26 (1) b, § 26 p", S("nicht in § 26 b Kompakt", "bis 1.500 €", "bis 5.000 €")),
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
     "kostenminderung": (True, "§ 17 (1) c", "nur Abstimmung Kosten verursachender Maßnahmen, soweit zumutbar; (1) d entfällt"),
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
     "kostenminderung": (True, "17.1.3", "nur Abstimmung Kosten verursachender Maßnahmen nach Möglichkeit"),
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

VERTI_SRC = dict(url="https://www.verti.de/info/legal/arb_prs.pdf",
                 dokument="Verti Allgemeine Bedingungen für die Rechtsschutzversicherung (ARB, Stand 05/2021) mit Tarifbestimmungen", stand="2021-05", abgerufen="2026-12-16")
def verti():
    return {
     "arbeitsrecht": (True, "§ 2 b", "Wartezeit 6 Monate"),
     "aufhebungsvertrag": (False, None, NG),
     "sozialrecht_widerspruch": (False, "§ 2 f", "erst ab Sozialgericht"),
     "steuerrecht_vorgericht": (False, "§ 2 e", "erst ab Gericht"),
     "verwaltungsrecht": (True, "§ 2 g bb, cc", None),
     "vorsatz_straf": (False, "§ 2 i", "reine Vorsatzdelikte nicht gedeckt"),
     "opferschutz": (True, "§ 2 l", None),
     "familie_erbe": (True, "§ 2 k", "Beratung"),
     "internet": (False, None, NG),
     "urheberrecht": (True, "§ 2 n", "Beratung bei Abmahnung bis 200 €/Jahr"),
     "mediation": (True, "§ 5 a", "bis 1.000 €"),
     "weltweit": (True, "§ 6", "außerhalb Europas bis 3 Monate Aufenthalt"),
     "deckungssumme": (1000000, "Tarifbestimmungen", None),
     "strafkaution": (100000, "Tarifbestimmungen", None),
     "ausland_summe": (50000, "§ 6 (2)", None),
     "selbstbeteiligung": (150, "Tarifbestimmungen", "150, 300 oder 600 € wählbar"),
     "wartezeit": (6, "§ 4", "Arbeitsrecht 6 Monate, sonst 3 Monate"),
     "baurisiko": (False, "§ 3 (1) d", None),
     "kapitalanlage": (False, "§ 3 (2) f", "ausgeschlossen außer Lebens-, Renten- und Sparverträgen"),
     "vorvertraglich": (True, "§ 4 a", "Versichererwechsel bei lückenlosem Schutz"),
     "kostenminderung": (False, "§ 17 (1) c bb", "Kosten möglichst gering halten"),
     "scheidung": (False, "§ 3 (2) g", "Familienrecht außer Beratung ausgeschlossen"),
     "telefonberatung": (True, "§ 2 m", "JurLine"),
     "innovationsklausel": (False, None, NG),
     "wartezeit_verzicht": (True, "Tarifbestimmungen", "bei nahtloser Vorversicherung mit Nachweis"),
     "stichentscheid": (True, "§ 3 a", None),
     "sb_rueckstufung": (True, "§ 5 (3) c", "keine SB bei Familien-, JurLine- und Internetberatung"),
     "kuendigungsverzicht": (True, "§ 13", "Kündigung erst ab zwei Fällen in 12 Monaten"),
     "transparenz_ein_werk": (True, None, "ARB mit Tarifbestimmungen in einem Dokument"),
     "transparenz_uebersicht": (False, None, "keine Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ADAC_SRC = dict(url="https://www.adac.de/-/media/pdf/versicherungen/brs/verbraucherinfo_rechtschutzversicherung.pdf",
                dokument="ADAC Rechtsschutz Verbraucherinformation, ADAC RB 2018 (Stand 01.03.2022), Grundschutz und Premium + Tarifseite adac.de", stand="2022-03", abgerufen="2026-12-16")
def adac(p):
    L = lambda a, b: b if p else a
    return {
     "arbeitsrecht": (True, "Teil B Nr. 2", None),
     "aufhebungsvertrag": (p, "Teil B Nr. 2a", L("nicht versichert", "bis 1.000 € ohne Rechtsschutzfall")),
     "sozialrecht_widerspruch": (p, "Teil B Nr. 6", L("erst ab Gericht", "ab außergerichtlichem Verfahren")),
     "steuerrecht_vorgericht": (p, "Teil B Nr. 5", L("erst ab Gericht", "ab außergerichtlichem Verfahren")),
     "verwaltungsrecht": (True, "Teil B Nr. 7", L("erst ab Gericht", "ab außergerichtlichem Verfahren")),
     "vorsatz_straf": (p, "Teil B Nr. 8", L("nur vorsätzlich begehbare Vergehen nicht versichert", "bis zur rechtskräftigen Vorsatzverurteilung")),
     "opferschutz": (True, "Teil B Nr. 12", None),
     "familie_erbe": (True, "Teil B Nr. 11a", L("Erstberatung bis 250 €", "bis 1.000 €")),
     "internet": (p, "Tarifseite", L("nicht versichert", "Premiumleistung?")),
     "urheberrecht": (True, "Teil B Nr. 11d", L("Erstberatung bis 250 €", "bis 1.000 €")),
     "mediation": (p, "Tarifseite; Teil B Nr. 11a", L("nur Premium?", "bis 1.000 € je Fall")),
     "weltweit": (True, "Tarifseite", "außerhalb Europas bis 300.000 €"),
     "deckungssumme": (999999999, "Tarifseite", "unbegrenzt in Europa"),
     "strafkaution": (300000, "Teil C 4.1 (13) b", "zinsloses Darlehen"),
     "ausland_summe": (300000, "Tarifseite", None),
     "selbstbeteiligung": (0, "Tarifseite", "ohne, 150 € oder 250 € wählbar"),
     "wartezeit": (3, "Teil A", "Verkehr ohne Wartezeit"),
     "baurisiko": (False, "Teil B Nr. 2 (2)", None),
     "kapitalanlage": (p, "Teil B Nr. 3 (1) bb", L("ausgeschlossen", "bis 10.000 € je Fall")),
     "vorvertraglich": (True, "Teil C Nr. 3 (8)", "Schutz für Fälle aus der Vorvertragszeit bei lückenlosem Wechsel"),
     "kostenminderung": (O, None, "nicht gelesen"),
     "scheidung": (False, None, "nur Beratung Familienrecht?"),
     "telefonberatung": (True, "Teil B Nr. 1 (2)", "telefonische oder Online-Erstberatung"),
     "innovationsklausel": (True, "Teil C 4.2", None),
     "wartezeit_verzicht": (True, "Teil C Nr. 3 (1)", "Wartezeit entfällt bei lückenlosem Wechsel"),
     "stichentscheid": (O, None, "nicht gelesen"),
     "sb_rueckstufung": (True, "Teil A", "SB sinkt bis zum Wegfall bei schadenfreiem Verlauf"),
     "kuendigungsverzicht": (True, "Teil A", "Kündigung erst ab zwei Fällen in 12 Monaten"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk"),
     "transparenz_uebersicht": (False, None, "Tarifseite ohne vollständige Übersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

WGV_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/rechtsschutz_pbv.pdf",
               dokument="WGV Vertragsunterlagen Privat-, Berufs- und Verkehrs-Rechtsschutz, ARB 2026 (BASIS, OPTIMAL) mit Informationsblatt und Leistungsübersicht", stand="2026", abgerufen="2026-12-16")
def wgvr(o):
    L = lambda a, b: b if o else a
    return {
     "arbeitsrecht": (True, "2.2.2", None),
     "aufhebungsvertrag": (o, "2.2.2 a", L("nicht versichert", "bis 2.500 €")),
     "sozialrecht_widerspruch": (o, "2.2.6", L("nur verkehrsrechtlich", None)),
     "steuerrecht_vorgericht": (o, "2.2.5", L("nur verkehrsrechtlich", None)),
     "verwaltungsrecht": (True, "2.2.7.2", L("ohne Widerspruchsverfahren", "mit Widerspruchsverfahren")),
     "vorsatz_straf": (o, "2.2.9.2", L(None, "für fünf benannte Delikte")),
     "opferschutz": (True, "2.2.12", None),
     "familie_erbe": (True, "2.2.11", L("Beratung bis 250 €", "bis 500 €, erweitert bis 1.000 €")),
     "internet": (o, "2.2.14.1.1", None),
     "urheberrecht": (o, "2.2.14.1.2", L(None, "bis 5.000 €/Jahr")),
     "mediation": (True, "2.3.1.1", None),
     "weltweit": (True, "Informationsblatt", None),
     "deckungssumme": (L(5000000, 999999999), "Informationsblatt", None),
     "strafkaution": (L(300000, 999999999), "2.3.3.5; Informationsblatt", L(None, "unbegrenzt in Europa")),
     "ausland_summe": (L(300000, 500000), "Informationsblatt", None),
     "selbstbeteiligung": (L(O, 150), "3.3.4", L("feste SB laut Versicherungsschein, sinkt nicht", "Start 150 oder 300 €, sinkt je schadenfreiem Jahr bis 0 €")),
     "wartezeit": (3, "3.1.5", L(None, "ohne Wartezeit für Steuer und Sozial")),
     "baurisiko": (o, "3.2.2", L("ausgeschlossen", "nur Erstberatung bis 500 €/Jahr")),
     "kapitalanlage": (o, "Leistungsübersicht", L("ausgeschlossen", "bis 10.000 €")),
     "vorvertraglich": (True, "3.1.8", "nach drei Jahren ununterbrochener Versicherung"),
     "kostenminderung": (O, None, "nicht gelesen"),
     "scheidung": (False, "2.2.11", "nur Beratung"),
     "telefonberatung": (True, "2.2.13", "ohne Selbstbeteiligung"),
     "innovationsklausel": (O, None, "nicht gelesen"),
     "wartezeit_verzicht": (True, "3.1.5", None),
     "stichentscheid": (True, "3.4", "?"),
     "sb_rueckstufung": (o, "Leistungsübersicht", L(None, "fallende SB bei Schadenfreiheit")),
     "kuendigungsverzicht": (O, None, "nicht gelesen"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk mit Tarifvarianten"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

BGV_SRC = dict(url="https://www.bgv.de/media/verbraucherinfos/privat/verbraucherinfo-rechtsschutz-2024.pdf",
               dokument="BGV Verbraucherinformation Rechtsschutz 2024 (ARB, Tarif Exklusiv)", stand="2024", abgerufen="2026-12-16")
def bgvr():
    return {
     "arbeitsrecht": (True, "§ 2 b", None),
     "aufhebungsvertrag": (True, "§ 2 b", "bis 1.500 €/Jahr"),
     "sozialrecht_widerspruch": (True, "§ 2 f", None),
     "steuerrecht_vorgericht": (True, "§ 2 e", None),
     "verwaltungsrecht": (True, "§ 2 g", None),
     "vorsatz_straf": (False, "§ 2 i", "bei Vorsatzvorwurf zunächst kein Schutz"),
     "opferschutz": (True, "§ 2 l", None),
     "familie_erbe": (True, "§ 2 k", "Beratung 250 €, außergerichtlich bis 1.000 €"),
     "internet": (O, "§ 2 d", "nur Internetverträge genannt"),
     "urheberrecht": (True, "§ 2 r cc", "bis 1.000 €/Jahr"),
     "mediation": (True, "§ 5 A", None),
     "weltweit": (True, "§ 6", "bis 24 Monate Aufenthalt"),
     "deckungssumme": (999999999, "Leistungsübersicht", None),
     "strafkaution": (500000, "Leistungsübersicht", None),
     "ausland_summe": (500000, "Leistungsübersicht", None),
     "selbstbeteiligung": (150, "§ 5 (3) c", "variabel 150 € oder fest 250 €"),
     "wartezeit": (3, "§ 4", None),
     "baurisiko": (True, "§ 2 p", "bis 1.000 €/Jahr"),
     "kapitalanlage": (True, "§ 2 u", "einmal jährlich, Anlagen bis 10.000 €"),
     "vorvertraglich": (True, "§ 4 A; § 2 v", "Umfang des Vorvertrags bis 3 Jahre"),
     "kostenminderung": (False, "Informationsblatt", "Kosten möglichst gering halten"),
     "scheidung": (O, None, "nicht gelesen"),
     "telefonberatung": (True, "Vorteile", None),
     "innovationsklausel": (True, "§ 26 (3)", None),
     "wartezeit_verzicht": (O, None, "nicht gelesen"),
     "stichentscheid": (True, "§ 3 A", None),
     "sb_rueckstufung": (True, "§ 5 (3) c", "variable SB sinkt um 50 € je schadenfreiem Jahr bis 0 €"),
     "kuendigungsverzicht": (True, "Informationsblatt", "Kündigung erst ab zwei Fällen in 12 Monaten"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

VGH_SRC = dict(url="https://vgh.de/rechtsschutzleistungen",
               dokument="VGH Rechtsschutz Leistungsübersicht (Stand 01.10.2024, ARB 2024), Risikoträger ÖRAG", stand="2024-10", abgerufen="2026-12-16")
def vghr(p):
    L = lambda a, b: b if p else a
    return {
     "arbeitsrecht": (True, "Leistungsübersicht", None),
     "aufhebungsvertrag": (True, "Leistungsübersicht", L("bis 1.000 €", "bis 5.000 €")),
     "sozialrecht_widerspruch": (O, None, "Tarifzuordnung unklar"),
     "steuerrecht_vorgericht": (O, None, "Tarifzuordnung unklar"),
     "verwaltungsrecht": (O, None, "Tarifzuordnung unklar"),
     "vorsatz_straf": (False, "Leistungsübersicht", "nur mit StrafrechtPlus"),
     "opferschutz": (O, None, "Tarifzuordnung unklar"),
     "familie_erbe": (True, "Leistungsübersicht", L("bis 1.000 €", "bis 2.500 €")),
     "internet": (O, None, "nicht angegeben"),
     "urheberrecht": (True, "Leistungsübersicht", "bis 1.000 €"),
     "mediation": (True, "Leistungsübersicht", "3.000 €, 6.000 € jährlich"),
     "weltweit": (True, "Leistungsübersicht", L("1 Jahr", "3 Jahre")),
     "deckungssumme": (L(1000000, 999999999), "Leistungsübersicht", None),
     "strafkaution": (500000, "Leistungsübersicht", None),
     "ausland_summe": (O, None, "nicht gesondert angegeben"),
     "selbstbeteiligung": (O, None, "Meldebonus 150 €"),
     "wartezeit": (3, "Leistungsübersicht", None),
     "baurisiko": (True, "Leistungsübersicht", "Bauherren bis 1.000 €"),
     "kapitalanlage": (O, None, "nicht angegeben"),
     "vorvertraglich": (O, None, "nicht angegeben"),
     "kostenminderung": (O, None, "nicht angegeben"),
     "scheidung": (O, None, "nicht angegeben"),
     "telefonberatung": (True, "Leistungsübersicht", "24/7"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "wartezeit_verzicht": (O, None, "nicht angegeben"),
     "stichentscheid": (O, None, "nicht angegeben"),
     "sb_rueckstufung": (True, "Leistungsübersicht", "SB sinkt um 150 € bei Erstmeldung beim Versicherer"),
     "kuendigungsverzicht": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AVB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht auf vgh.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ADV_SRC = dict(url="https://www.advocard.de/files/userdata/content/pdf/arb/advocard_allgemeine-rechtsschutzbedingungen.pdf",
               dokument="ADVOCARD Allgemeine Rechtsschutzbedingungen (ARB 2026) + Produktseite advocard.de/360-grad/", stand="2026", abgerufen="2026-12-16")
def advocard():
    return {
     "arbeitsrecht": (True, "§ 2 b", None),
     "aufhebungsvertrag": (True, "§ 2 b", "bis 1.000 €"),
     "sozialrecht_widerspruch": (True, "§ 2 f", None),
     "steuerrecht_vorgericht": (True, "§ 2 e", None),
     "verwaltungsrecht": (True, "§ 2 g bb", None),
     "vorsatz_straf": (False, "Produktseite", "Spezial-Straf-RS nur im Gewerbeprodukt"),
     "opferschutz": (True, "§ 2 l", None),
     "familie_erbe": (True, "§ 2 k", "Beratung bis 1.000 €"),
     "internet": (True, "Produktseite", "Identitätsmissbrauch, Rufschädigung im Netz"),
     "urheberrecht": (False, "§ 3 (2) d", "ausgeschlossen"),
     "mediation": (True, "§ 5 a", None),
     "weltweit": (True, "Produktseite", "weltweit ohne zeitliche Begrenzung"),
     "deckungssumme": (999999999, "Produktseite", "unbegrenzt in Europa, sonst 1 Mio. €"),
     "strafkaution": (999999999, "Produktseite", "unbegrenzt in Europa"),
     "ausland_summe": (1000000, "Produktseite", None),
     "selbstbeteiligung": (O, None, "im Antrag wählbar, Höhe nicht veröffentlicht"),
     "wartezeit": (3, "Produktseite", "Verkehr ohne Wartezeit"),
     "baurisiko": (False, "§ 3", "ausgeschlossen"),
     "kapitalanlage": (False, "§ 3", "nur Standard-Ausnahmen"),
     "vorvertraglich": (True, "§ 4 a", "bei lückenlosem Wechsel"),
     "kostenminderung": (True, "§ 5 (3) b aa", "nur übliche Quote bei Vergleich?"),
     "scheidung": (True, "Produktseite", "Scheidungsverfahren bis 2.000 €, 1 Jahr Wartezeit"),
     "telefonberatung": (True, "§ 2 n", "telefonisch und online"),
     "innovationsklausel": (O, None, "nicht gefunden"),
     "wartezeit_verzicht": (O, None, "nicht gefunden"),
     "stichentscheid": (True, "§ 3 a (2)", None),
     "sb_rueckstufung": (True, "§ 9 G", "150 € sinkt bis 0 € nach 7 Jahren"),
     "kuendigungsverzicht": (True, "§ 13", "erst nach 2 Fällen in 12 Monaten"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk für alle Bausteine"),
     "transparenz_uebersicht": (False, None, "keine Leistungsübersicht als PDF"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

DEVK_SRC = dict(url="https://www.devk.de/media/content/download/produkte/rechtsschutz/DEVK-RS-Produktinfo-08505-500-2024-01.pdf",
               dokument="DEVK Rechtsschutz Produktinfo 08505-500 01/2024 (Leistungsübersicht) + Kundeninformation 50080 05/2024 (ARB)", stand="2024-05", abgerufen="2026-12-16")
def devk(p):
    L = lambda a, b: b if p else a
    return {
     "arbeitsrecht": (True, "Leistungsübersicht", None),
     "aufhebungsvertrag": (True, "Leistungsübersicht", "bis 1.500 €"),
     "sozialrecht_widerspruch": (True, "Leistungsübersicht", None),
     "steuerrecht_vorgericht": (True, "Leistungsübersicht", None),
     "verwaltungsrecht": (True, "Leistungsübersicht", "ab Widerspruchsverfahren"),
     "vorsatz_straf": (O, None, "nicht genannt"),
     "opferschutz": (True, "Leistungsübersicht", None),
     "familie_erbe": (True, "Leistungsübersicht", "Beratung bis 250 €/Jahr"),
     "internet": (True, "Leistungsübersicht", L("weltweiter Internet-Vertrags-RS, Daten-RS", "zusätzlich Identitätsschutz und Entfernung rufschädigender Inhalte")),
     "urheberrecht": (L(False, True), "Leistungsübersicht", L(None, "Beratung bei Urheberrechtsverstößen im Internet bis 300 €")),
     "mediation": (True, "Leistungsübersicht", None),
     "weltweit": (True, "Leistungsübersicht", "bis 1 Jahr"),
     "deckungssumme": (999999999, "Leistungsübersicht", None),
     "strafkaution": (2000000, "Leistungsübersicht", None),
     "ausland_summe": (300000, "Leistungsübersicht", None),
     "selbstbeteiligung": (150, "Leistungsübersicht", "clever-Variante 150 €, ohne Vorabmeldung 300 €?"),
     "wartezeit": (1, "Leistungsübersicht", "Arbeits-RS 3 Monate, Verkehr ohne Wartezeit"),
     "baurisiko": (False, "Leistungsübersicht", "Bauherr nur Mediation bis 250 €"),
     "kapitalanlage": (False, "ARB Ausschlüsse", None),
     "vorvertraglich": (True, "ARB", "bei lückenlosem Wechsel"),
     "kostenminderung": (O, None, "nicht geprüft"),
     "scheidung": (False, "Leistungsübersicht", "nur Beratung"),
     "telefonberatung": (True, "Leistungsübersicht", "auch in nicht versicherten Angelegenheiten"),
     "innovationsklausel": (True, "Leistungsübersicht", "Aktualisierungs-Service"),
     "wartezeit_verzicht": (O, None, "nicht gefunden"),
     "stichentscheid": (False, "ARB 3.4", "Schiedsgutachter"),
     "sb_rueckstufung": (True, "Leistungsübersicht", "SB entfällt, wenn Fall nach Beratung erledigt"),
     "kuendigungsverzicht": (True, "Kundeninformation", "erst nach 2 Fällen in 12 Monaten"),
     "transparenz_ein_werk": (True, None, "Kundeninformation mit ARB"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht Komfort/Premium"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ZU_SRC = dict(url="https://edge.sitecorecloud.io/zurichinsur2cd7-zwpde6f08-prodd5db-4bb2/media/project/zurich-headless/germany/br/documents/prospekte-broschueren/deckungskonzept_rechtsschutz_2024_10.pdf",
               dokument="Zurich Deckungskonzept Rechtsschutz PrivatSchutz Basis/Top 10/2024", stand="2024-10", abgerufen="2026-12-16")
def zur(top):
    L = lambda a, b: b if top else a
    return {
     "arbeitsrecht": (True, "Deckungskonzept", "abwählbar"),
     "aufhebungsvertrag": (L(False, True), "Deckungskonzept", L(None, "Beratung bis 1.000 €")),
     "sozialrecht_widerspruch": (True, "Deckungskonzept", "ab Widerspruch?"),
     "steuerrecht_vorgericht": (True, "Deckungskonzept", "ab Einspruch?"),
     "verwaltungsrecht": (L(False, True), "Deckungskonzept", L("nur Verkehr", None)),
     "vorsatz_straf": (False, "Deckungskonzept", "nur mit Erweitertem Straf-RS"),
     "opferschutz": (L(False, True), "Deckungskonzept", None),
     "familie_erbe": (True, "Deckungskonzept", L("Beratungs-RS", "erweitert bis 1.000 €/Jahr")),
     "internet": (L(False, True), "Deckungskonzept", None),
     "urheberrecht": (L(False, True), "Deckungskonzept", L(None, "Beratung bis 1.000 €/Jahr")),
     "mediation": (True, "Deckungskonzept", None),
     "weltweit": (True, "Deckungskonzept", L("6 Wochen, privat", "2 Jahre")),
     "deckungssumme": (1000000, "Deckungskonzept", "Europa"),
     "strafkaution": (L(60000, 500000), "Deckungskonzept", "als Darlehen"),
     "ausland_summe": (L(100000, 1000000), "Deckungskonzept", None),
     "selbstbeteiligung": (150, "Deckungskonzept", "150/250/500 € wählbar, mit vermitteltem Anwalt 0/150/250 €"),
     "wartezeit": (O, None, "nicht angegeben"),
     "baurisiko": (O, None, "nicht genannt"),
     "kapitalanlage": (L(False, True), "Deckungskonzept", L(None, "bis 20.000 €")),
     "vorvertraglich": (O, None, "nicht genannt"),
     "kostenminderung": (O, None, "nicht genannt"),
     "scheidung": (False, "Deckungskonzept", "nur Beratung"),
     "telefonberatung": (True, "Deckungskonzept", "Anwaltshotline ohne SB"),
     "innovationsklausel": (True, "Deckungskonzept", "Innovationsversprechen"),
     "wartezeit_verzicht": (O, None, "nur bei Neuwagen genannt"),
     "stichentscheid": (O, None, "nicht genannt"),
     "sb_rueckstufung": (L(False, True), "Deckungskonzept", L(None, "SB-Verzicht nach Mediation; SB 0 € mit vermitteltem Anwalt")),
     "kuendigungsverzicht": (O, None, "nicht genannt"),
     "transparenz_ein_werk": (O, None, "AVB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Deckungskonzept Basis/Top"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

RUV_SRC = dict(url="https://www.ruv.de/rechtsschutzversicherung/privatrechtsschutz",
               dokument="R+V Privat-Rechtsschutz: Tariftabelle classic/comfort auf ruv.de + R+V Rechtsschutz Kundeninformation 01/2023 (Leistungsübersicht 01/2021)", stand="2023-01", abgerufen="2026-12-16")
def ruvr(c):
    L = lambda a, b: b if c else a
    return {
     "arbeitsrecht": (True, "Leistungsübersicht", "abwählbar"),
     "aufhebungsvertrag": (True, "Leistungsübersicht", "bis 500 €"),
     "sozialrecht_widerspruch": (True, "Leistungsübersicht", "auch außergerichtlich"),
     "steuerrecht_vorgericht": (True, "Leistungsübersicht", "auch außergerichtlich"),
     "verwaltungsrecht": (True, "Leistungsübersicht", "auch außergerichtlich, Privatbereich"),
     "vorsatz_straf": (False, "Leistungsübersicht", "nur mit Baustein Spezial-Straf-RS"),
     "opferschutz": (True, "Leistungsübersicht", None),
     "familie_erbe": (True, "Leistungsübersicht", "bis 500 €, mit Baustein (nur comfort) 1.000 €"),
     "internet": (True, "ruv.de Tariftabelle", L("weltweiter Internetvertrags-RS bis 30.000 €", "bis 300.000 €")),
     "urheberrecht": (False, "Leistungsübersicht", "nur mit Baustein (comfort)"),
     "mediation": (True, "Leistungsübersicht", "ohne SB"),
     "weltweit": (True, "Leistungsübersicht", L("6 Monate", "3 Jahre")),
     "deckungssumme": (L(1000000, 4000000), "ruv.de Tariftabelle", None),
     "strafkaution": (L(100000, 300000), "ruv.de Tariftabelle", "zinsloses Darlehen"),
     "ausland_summe": (L(30000, 300000), "Leistungsübersicht", None),
     "selbstbeteiligung": (O, None, "nicht angegeben"),
     "wartezeit": (O, None, "nicht angegeben"),
     "baurisiko": (O, None, "nicht angegeben"),
     "kapitalanlage": (False, "Leistungsübersicht", "nur per Baustein (comfort)"),
     "vorvertraglich": (O, None, "nicht angegeben"),
     "kostenminderung": (O, None, "nicht angegeben"),
     "scheidung": (False, "Leistungsübersicht", "nur Familienrecht bis 500 €?"),
     "telefonberatung": (True, "Leistungsübersicht", "R+V-Anwaltstelefon"),
     "innovationsklausel": (True, "Leistungsübersicht", "Innovationsgarantie"),
     "wartezeit_verzicht": (O, None, "nicht angegeben"),
     "stichentscheid": (O, None, "nicht angegeben"),
     "sb_rueckstufung": (O, None, "nicht angegeben"),
     "kuendigungsverzicht": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AVB nicht öffentlich verlinkt"),
     "transparenz_uebersicht": (True, None, "Tariftabelle auf ruv.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

AUX_SRC = dict(url="https://www.ks-auxilia.de/fileadmin/Dokumente/Produktblaetter/I-100_GK_JURPRIVAT.pdf",
               dokument="AUXILIA Produktblatt I-100 JURPRIVAT (ARB 01.10.2023)", stand="2023-10", abgerufen="2026-12-16")
def auxr():
    return {
     "arbeitsrecht": (True, "Produktblatt", None),
     "aufhebungsvertrag": (True, "Produktblatt", "bis 1.000 €"),
     "sozialrecht_widerspruch": (True, "Produktblatt", "auch Widerspruchsverfahren"),
     "steuerrecht_vorgericht": (True, "Produktblatt", "auch Einspruchsverfahren"),
     "verwaltungsrecht": (True, "Produktblatt", "auch Widerspruchsverfahren, privat"),
     "vorsatz_straf": (True, "Produktblatt", "Spezial-Straf-RS enthalten"),
     "opferschutz": (True, "Produktblatt", None),
     "familie_erbe": (True, "Produktblatt", "erweiterter Beratungs-RS bis 1.500 €"),
     "internet": (True, "Produktblatt", "Identitäts- und Zahlungsmittelmissbrauch"),
     "urheberrecht": (True, "Produktblatt", "Abmahnungen mitversichert"),
     "mediation": (True, "Produktblatt", "MediationXL"),
     "weltweit": (True, "Produktblatt", "Reisen, Auslandsstudium bis 1 Jahr"),
     "deckungssumme": (999999999, "Produktblatt", "unbegrenzt weltweit"),
     "strafkaution": (O, None, "nicht genannt"),
     "ausland_summe": (999999999, "Produktblatt", "unbegrenzt weltweit"),
     "selbstbeteiligung": (O, None, "nicht angegeben"),
     "wartezeit": (O, None, "nicht angegeben"),
     "baurisiko": (O, None, "nicht genannt"),
     "kapitalanlage": (O, None, "nur Altersvorsorge-/Sparer-RS genannt"),
     "vorvertraglich": (O, None, "nur: nach 5 Jahren kein Einwand der Vorvertraglichkeit"),
     "kostenminderung": (O, None, "nicht genannt"),
     "scheidung": (O, None, "nicht gesondert genannt"),
     "telefonberatung": (True, "Produktblatt", "unabhängige Anwälte"),
     "innovationsklausel": (O, None, "nicht genannt"),
     "wartezeit_verzicht": (O, None, "nicht genannt"),
     "stichentscheid": (O, None, "nicht genannt"),
     "sb_rueckstufung": (O, None, "nur: keine Hochstufung bei Serviceleistungen"),
     "kuendigungsverzicht": (O, None, "nicht genannt"),
     "transparenz_ein_werk": (O, None, "ARB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Produktblatt"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ROL_SRC = dict(url="https://www.roland-rechtsschutz.de/privat/rechtsschutzversicherung/",
               dokument="ROLAND Rechtsschutz Tarifkarten Starter/Komfort/Premium auf roland-rechtsschutz.de + Leistungsübersicht Top-Rechtsschutz W 1331 10.2023 (ARB 2024, Vertrieb Die Bayerische)", stand="2026", abgerufen="2026-12-16")
def rolr(p):
    L = lambda a, b: b if p else a
    return {
     "arbeitsrecht": (True, "Tarifkarte", None),
     "aufhebungsvertrag": (True, "Tarifkarte", L("Beratung bis 1.250 €/Jahr", "Beratung bis 5.000 €/Jahr")),
     "sozialrecht_widerspruch": (O, None, "nicht angegeben"),
     "steuerrecht_vorgericht": (O, None, "nicht angegeben"),
     "verwaltungsrecht": (O, None, "nicht angegeben"),
     "vorsatz_straf": (False, "Tarifkarte", "nur mit Baustein StrafrechtPlus"),
     "opferschutz": (O, None, "nicht angegeben"),
     "familie_erbe": (True, "Tarifkarte", L("bis 1.250 €/Fall", "bis 5.000 €/Fall")),
     "internet": (L(O, True), "Tarifkarte", L("nicht angegeben", "Online-Schutz-Radar")),
     "urheberrecht": (O, None, "nicht angegeben"),
     "mediation": (True, "W 1331", None),
     "weltweit": (True, "W 1331", None),
     "deckungssumme": (999999999, "Tarifkarte", None),
     "strafkaution": (O, None, "nicht angegeben"),
     "ausland_summe": (L(400000, 500000), "W 1331", None),
     "selbstbeteiligung": (O, None, "Flex-SB 200/400 € im Beispiel, Optionen nicht veröffentlicht"),
     "wartezeit": (3, "W 1331", "Arbeits-RS 3 Monate, Vertragsrecht ohne Wartezeit"),
     "baurisiko": (L(False, True), "Tarifkarte", L(None, "Bauherrenrecht bis 5.000 €/Fall")),
     "kapitalanlage": (True, "Tarifkarte", L("risikoarme Kapitalanlagen", "auch risikoreiche bis 100.000 € Anlagesumme")),
     "vorvertraglich": (O, None, "nicht angegeben"),
     "kostenminderung": (O, None, "nicht angegeben"),
     "scheidung": (O, None, "nicht angegeben"),
     "telefonberatung": (O, None, "nur Online-Rechtsberatung genannt"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "wartezeit_verzicht": (O, None, "nicht angegeben"),
     "stichentscheid": (O, None, "nicht angegeben"),
     "sb_rueckstufung": (O, None, "nicht angegeben"),
     "kuendigungsverzicht": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "ARB nicht gelesen"),
     "transparenz_uebersicht": (False, None, "Tarifvergleich-PDF nur mit Grafik-Haken"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

LVMR_SRC = dict(url="https://www.lvm.de/dam/jcr:e3824163-4e5c-4ded-8ae6-27cc293db49a/071-vertragsgrundlagen-rechtsschutz-r011.2025-12-30-10-03-54.pdf",
               dokument="LVM Vertragsgrundlagen Rechtsschutz R 011 (ARB 2025) + Broschüre W 7111 10/2026", stand="2026-10", abgerufen="2026-12-16")
def lvmr(p):
    L = lambda a, b: b if p else a
    return {
     "arbeitsrecht": (True, "§ 2 b", None),
     "aufhebungsvertrag": (True, "§ 2 b", "bis 1.500 €"),
     "sozialrecht_widerspruch": (True, "§ 2 f", None),
     "steuerrecht_vorgericht": (True, "§ 2 e", None),
     "verwaltungsrecht": (True, "§ 2 g bb", "Widerspruchs- und Klageverfahren"),
     "vorsatz_straf": (p, L("§ 2 i bb", "Produktübersicht"), L("bei Vorsatzvorwurf zunächst kein Schutz, rückwirkend nur ohne Vorsatzverurteilung", "erweiterter Straf-Rechtsschutz?")),
     "opferschutz": (True, "Broschüre", None),
     "familie_erbe": (True, "§ 2 k", L("Rat/Auskunft 330 €", "außergerichtlich bis 2.500 €")),
     "internet": (L(O, True), "Broschüre", L("nicht genannt", "Cyber-RS, Reputationsservice")),
     "urheberrecht": (L(O, True), "Broschüre", L("nicht genannt", "außergerichtlich bis 1.500 €/Jahr")),
     "mediation": (True, "§ 5 (1) c", "3.000 €, 6.000 €/Jahr"),
     "weltweit": (True, "ARB", None),
     "deckungssumme": (L(O, 999999999), "Broschüre", L("nicht angegeben", "unbegrenzt in Deutschland, Europa 2 Mio. €")),
     "strafkaution": (L(O, 300000), "Broschüre", None),
     "ausland_summe": (L(200000, 300000), "ARB/Broschüre", None),
     "selbstbeteiligung": (O, None, "nicht angegeben"),
     "wartezeit": (3, "§ 4 (3) a", "Verkehr ohne Wartezeit"),
     "baurisiko": (False, "§ 3 (2)", "ausgeschlossen"),
     "kapitalanlage": (L(False, True), L("§ 3 (5) c", "Broschüre"), L("nur Standard-Ausnahmen", "bis 10.000 € Kosten")),
     "vorvertraglich": (True, "§ 4 (5)", "Wechselgarantie bis 25.000 €"),
     "kostenminderung": (True, "§ 17 (1) c", "nur Abstimmung Kosten verursachender Maßnahmen, soweit zumutbar"),
     "scheidung": (False, "§ 2 k", "Scheidungsfolgen ausgenommen"),
     "telefonberatung": (True, "Broschüre", L("Anwalts-Hotline", "auch für nicht versicherte Fälle")),
     "innovationsklausel": (False, None, NG),
     "wartezeit_verzicht": (True, "§ 4 (4), (7)", "Anrechnung lückenloser Vorversicherung"),
     "stichentscheid": (True, "§ 3 (19) b", None),
     "sb_rueckstufung": (False, None, NG),
     "kuendigungsverzicht": (True, "§ 13 (2)", "erst nach 2 Fällen in 12 Monaten"),
     "transparenz_ein_werk": (True, None, "Vertragsgrundlagen R 011"),
     "transparenz_uebersicht": (L(False, True), None, "Broschüre W 7111"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ERGOR_SRC = dict(url="https://www.hvs-online.de/inc/products/downloads/1751613751-download.pdf",
                 dokument="ERGO Rechtsschutz für Privatkunden, Versicherungsbedingungen Smart/Best (Stand 10.2022) + Leistungsübersicht Familien/Paare/Singles (bbbank.de, 10.2021)", stand="2022-10", abgerufen="2026-12-23")
def ergor(best):
    L = lambda a, b: b if best else a
    P = "ERGO RS-Bedingungen"
    return {
     "arbeitsrecht": (True, P + " A.2.2", "Lebensbereich Beruf"),
     "aufhebungsvertrag": (True, P + " A.2.14", "über erweiterte Telefonberatung?"),
     "sozialrecht_widerspruch": (L(False, True), P + L(" A.2.6", " E.1 1.3.3"), L("nur vor Gericht", None)),
     "steuerrecht_vorgericht": (L(False, True), P + L(" A.2.5", " E.1 1.3.2"), L("nur vor Gericht", "auch Einspruchsverfahren")),
     "verwaltungsrecht": (True, P + " A.2.7", L(None, "auch außergerichtlich")),
     "vorsatz_straf": (True, P + " A.2.9.2", "Rückzahlung bei Verurteilung"),
     "opferschutz": (True, P + " A.2.12", None),
     "familie_erbe": (True, P + " A.2.11", "erstes Beratungsgespräch"),
     "internet": (True, P + " A.2.1", "Online-Reputation, Identitätsmissbrauch"),
     "urheberrecht": (True, P + " A.2.15", "Beratung einmal je Jahr"),
     "mediation": (True, P + " A.2.16", "bis 2.000 € je Verfahren"),
     "weltweit": (True, P + L(" A.6.2", " E.1 1.3.1"), L("bis 1 Jahr Aufenthalt", "bis 2 Jahre Aufenthalt")),
     "deckungssumme": (L(2000000, 999999999), "Leistungsübersicht", None),
     "strafkaution": (L(200000, 999999999), "Leistungsübersicht", "Darlehen"),
     "ausland_summe": (L(100000, 300000), P + L(" A.6.2", " E.1 1.3.1"), None),
     "selbstbeteiligung": (O, P + " A.5.3.3", "Höhe laut Versicherungsschein"),
     "wartezeit": (3, P + " A.4.2", None),
     "baurisiko": (False, P + " A.3.2", "ausgeschlossen"),
     "kapitalanlage": (False, P + " A.3.3.6", "ausgeschlossen"),
     "vorvertraglich": (True, P + " A.4.5", "ein Jahr Rückwirkung bleibt unberücksichtigt?"),
     "kostenminderung": (True, P + " C.1.1.1.4", "nur gesetzliche Schadenminderung"),
     "scheidung": (False, P + " A.3.3.7", "nur Beratung"),
     "telefonberatung": (True, P + " A.1, A.2.14", "auch erweiterte Telefonberatung"),
     "innovationsklausel": (False, P, NG),
     "wartezeit_verzicht": (True, P + " A.4.7", "bei nahtloser Vorversicherung"),
     "stichentscheid": (True, P + " C.2.4", None),
     "sb_rueckstufung": (True, P + " A.5.3.3", "halbiert nach 3, entfällt nach 5 schadenfreien Jahren"),
     "kuendigungsverzicht": (False, P + " B.7.2", "Kündigung nach 2 Fällen in 12 Monaten"),
     "transparenz_ein_werk": (True, P, "Smart und Best in einem Werk"),
     "transparenz_uebersicht": (False, P, "Summen im Versicherungsschein"),
     "transparenz_verstaendlich": ("gut", P, "Beispiele zu den Leistungsarten"),
    }

TARIFE = [
 T(id="ergo-rechtsschutz-smart", gesellschaft="ergo-versicherung", anbieter="ERGO", produkt="Rechtsschutz für Privatkunden", tarif="Smart", stufe="komfort", quelle=ERGOR_SRC, k=ergor(False)),
 T(id="ergo-rechtsschutz-best", gesellschaft="ergo-versicherung", anbieter="ERGO", produkt="Rechtsschutz für Privatkunden", tarif="Best", stufe="premium", quelle=ERGOR_SRC, k=ergor(True)),
 T(id="huk-rechtsschutz-basis", gesellschaft="huk-coburg-rechtsschutzversicherung", anbieter="HUK-COBURG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Grundschutz", stufe="komfort", quelle=HUK_SRC, k=huk(False)),
 T(id="huk-rechtsschutz-plus", gesellschaft="huk-coburg-rechtsschutzversicherung", anbieter="HUK-COBURG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="mit Rechtsschutz PLUS", stufe="premium", quelle=HUK_SRC, k=huk(True)),
 T(id="arag-rechtsschutz-kompakt", gesellschaft="arag-se", anbieter="ARAG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Kompakt", stufe="basis", quelle=ARAG_SRC, k=arag("kompakt")),
 T(id="arag-rechtsschutz-komfort", gesellschaft="arag-se", anbieter="ARAG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Komfort", stufe="komfort", quelle=ARAG_SRC, k=arag("komfort")),
 T(id="arag-rechtsschutz-premium", gesellschaft="arag-se", anbieter="ARAG", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Premium", stufe="premium", quelle=ARAG_SRC, k=arag("premium")),
 T(id="wuerttembergische-rechtsschutz-komfort", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Rechtsschutzversicherung", tarif="Komfort", stufe="komfort", quelle=WU_SRC, k=wur(False)),
 T(id="wuerttembergische-rechtsschutz-premium", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Rechtsschutzversicherung", tarif="Premium", stufe="premium", quelle=WU_SRC, k=wur(True)),
 T(id="verti-rechtsschutz", gesellschaft="verti-versicherung", anbieter="Verti", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Rechtsschutz", stufe="basis", quelle=VERTI_SRC, k=verti()),
 T(id="adac-rechtsschutz-grundschutz", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Rechtsschutz Privat, Beruf, Verkehr", tarif="Grundschutz", stufe="komfort", quelle=ADAC_SRC, k=adac(False)),
 T(id="adac-rechtsschutz-premium", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Rechtsschutz Privat, Beruf, Verkehr", tarif="Premium", stufe="premium", quelle=ADAC_SRC, k=adac(True)),
 T(id="wgv-rechtsschutz-basis", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="BASIS", stufe="basis", quelle=WGV_SRC, k=wgvr(False)),
 T(id="wgv-rechtsschutz-optimal", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="OPTIMAL", stufe="komfort", quelle=WGV_SRC, k=wgvr(True)),
 T(id="bgv-rechtsschutz-exklusiv", gesellschaft="bgv-versicherung-ag", anbieter="BGV", produkt="Rechtsschutzversicherung", tarif="Exklusiv", stufe="premium", quelle=BGV_SRC, k=bgvr()),
 T(id="vgh-rechtsschutz-pbv", gesellschaft="orag-rechtsschutz", anbieter="VGH", produkt="Rechtsschutz Privat, Beruf und Verkehr", tarif="Privat, Beruf und Verkehr", stufe="komfort", quelle=VGH_SRC, k=vghr(False)),
 T(id="vgh-rechtsschutz-plus", gesellschaft="orag-rechtsschutz", anbieter="VGH", produkt="Rechtsschutz Privat, Beruf und Verkehr", tarif="mit RechtsschutzPlus", stufe="premium", quelle=VGH_SRC, k=vghr(True)),
 T(id="advocard-rechtsschutz-360-privat", gesellschaft="advocard-rs", anbieter="ADVOCARD", produkt="ADVOCARD-360°-PRIVAT", tarif="Privat, Beruf, Verkehr", stufe="premium", quelle=ADV_SRC, k=advocard()),
 T(id="devk-rechtsschutz-komfort", gesellschaft="devk-rechtsschutz", anbieter="DEVK", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Komfort-Schutz", stufe="komfort", quelle=DEVK_SRC, k=devk(False)),
 T(id="devk-rechtsschutz-premium", gesellschaft="devk-rechtsschutz", anbieter="DEVK", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Premium-Schutz", stufe="premium", quelle=DEVK_SRC, k=devk(True)),
 T(id="zurich-rechtsschutz-basis", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="PrivatSchutz Rechtsschutz", tarif="Basis", stufe="basis", quelle=ZU_SRC, k=zur(False)),
 T(id="zurich-rechtsschutz-top", gesellschaft="zurich-insurance-europe-ag", anbieter="Zurich", produkt="PrivatSchutz Rechtsschutz", tarif="Top", stufe="premium", quelle=ZU_SRC, k=zur(True)),
 T(id="ruv-rechtsschutz-classic", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="Privat-Rechtsschutz", tarif="classic", stufe="komfort", quelle=RUV_SRC, k=ruvr(False)),
 T(id="ruv-rechtsschutz-comfort", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="Privat-Rechtsschutz", tarif="comfort", stufe="premium", quelle=RUV_SRC, k=ruvr(True)),
 T(id="auxilia-rechtsschutz-jurprivat", gesellschaft="auxilia-rs", anbieter="AUXILIA", produkt="JURPRIVAT", tarif="JURPRIVAT", stufe="premium", quelle=AUX_SRC, k=auxr()),
 T(id="roland-rechtsschutz-komfort", gesellschaft="roland-rechtsschutz", anbieter="ROLAND", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Komfort", stufe="komfort", quelle=ROL_SRC, k=rolr(False)),
 T(id="roland-rechtsschutz-premium", gesellschaft="roland-rechtsschutz", anbieter="ROLAND", produkt="Privat-, Berufs- und Verkehrs-Rechtsschutz", tarif="Premium", stufe="premium", quelle=ROL_SRC, k=rolr(True)),
 T(id="lvm-rechtsschutz-klassik", gesellschaft="lvm-sach", anbieter="LVM", produkt="Rechtsschutzversicherung", tarif="MeineKlassik", stufe="komfort", quelle=LVMR_SRC, k=lvmr(False)),
 T(id="lvm-rechtsschutz-premium", gesellschaft="lvm-sach", anbieter="LVM", produkt="Rechtsschutzversicherung", tarif="MeinPremium", stufe="premium", quelle=LVMR_SRC, k=lvmr(True)),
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
ZAHL_RS = {"deckungssumme", "strafkaution", "ausland_summe", "selbstbeteiligung", "wartezeit"}
REGEL_VOLL = {"advocard-rechtsschutz-360-privat", "wgv-rechtsschutz-basis", "lvm-rechtsschutz-klassik", "zurich-rechtsschutz-basis", "zurich-rechtsschutz-top"}
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    if t["id"] in REGEL_VOLL:  # Bedingungswerk vollständig gelesen: Katalogregel "nicht geregelt = nicht versichert"
        for kid, (w, f, h) in list(t["k"].items()):
            if w is not None or kid in ZAHL_RS: continue
            if kid == "transparenz_ein_werk": t["k"][kid] = (False, None, "Leistungen auf mehrere Dokumente verteilt")
            elif kid == "transparenz_uebersicht": t["k"][kid] = (False, None, "keine tabellarische Übersicht")
            else: t["k"][kid] = (False, None, NG)
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "rechtsschutz"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "rechtsschutz", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-rechtsschutz.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
