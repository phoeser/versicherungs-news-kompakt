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
     "flurschaden": (False, None, NG),
     "leinenzwang": (True, "A1-6.5.6", None),
     "hundesport": (True, "A1-6.5.4", None),
     "forderungsausfall": (True, "A3", L("Schäden bis 2.500 € ausgeschlossen", "ohne Mindestschaden")),
     "allmaehlichkeit": (False, None, NG),
     "gefaelligkeit": (False, None, NG),
     "tierarzt_fremd": (False, None, L("nicht geregelt", "nur eigener Hund bei Biss durch unbekannten Hund bis 3.000 €")),
     "deckungssumme": (L(O, 15), "Produktseite", L("nicht angegeben", "bis zu 15 Mio. €?")),
     "mietsach_summe": (U, "A1-6.5", "keine eigene Summe?"),
     "ausland": (L(36, 60), "A1", None),
     "selbstbeteiligung": (0, None, "Selbstbeteiligung nur, wenn vereinbart"),
     "listenhunde": (False, None, NG),
     "vorsatz_dritter": (O, None, None),
     "haftung_angehoerige": (False, "A1-7.3; 7.4", "Ansprüche Angehöriger ausgeschlossen"),
     "nutztier": (False, None, NG),
     "innovationsklausel": (L(False, True), "Ziff. 12", L("nur Exklusiv", None)),
     "besserstellung": (True, "Ziff. 11", "GDV-Musterbedingungen und Arbeitskreis Beratungsprozesse"),
     "kuendigungsverzicht": (False, "Ziff. 3.5", "Kündigung nach Versicherungsfall möglich"),
     "vorsorge": (True, "Ziff. 9", "neue Hunde nicht ausdrücklich?"),
     "mehrere_hunde": (False, None, NG),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk für Kompakt und Exklusiv"),
     "transparenz_uebersicht": (False, None, "keine Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

BYT_SRC = dict(url="https://www.diebayerische.de/dam/jcr:a3206ec2-eed5-435d-877c-2f8df1fb08f0/B%20299353_THV2025_Hunde_Leistungs%C3%BCbersicht_bf.pdf",
               dokument="Die Bayerische Hundehalterhaftpflicht THV 2025: Leistungsübersicht B 299353 (07.25) + Highlightblatt B 299347", stand="2025-07", abgerufen="2026-12-16")
def byt(p):
    L = lambda a, b: b if p else a
    return {
     "mietsach_immobilie": (True, "Leistungsübersicht", "SB 250 €"),
     "mietsach_beweglich": (True, "Leistungsübersicht", "Inventar Ferienunterkünfte, geliehene Sachen bis 50.000 €?"),
     "fremdhueter": (True, "Leistungsübersicht", "nicht gewerbsmäßige Hüter"),
     "welpen": (True, "Highlightblatt", L("12 Monate", "18 Monate")),
     "deckschaden_ungewollt": (True, "Leistungsübersicht", None),
     "deckschaden_gewollt": (True, "Leistungsübersicht", None),
     "flurschaden": (True, "Leistungsübersicht", None),
     "leinenzwang": (True, "Leistungsübersicht", "auch ohne Leine und Maulkorb"),
     "hundesport": (True, "Leistungsübersicht", L("Veranstaltungen, Hundeschule", "plus unentgeltliches Hundetraining")),
     "forderungsausfall": (True, "Leistungsübersicht", "ab 2.000 €"),
     "allmaehlichkeit": (True, "Leistungsübersicht", None),
     "gefaelligkeit": (O, None, "nicht angegeben"),
     "tierarzt_fremd": (O, None, "nicht angegeben"),
     "deckungssumme": (L(25, 50), "Highlightblatt", "max. 15 Mio. € je Person"),
     "mietsach_summe": (50000, "Highlightblatt", "Gebäude und Wohnungen des Tierhüters"),
     "ausland": (L(0, 60), "Highlightblatt", L("nur Europa?", "weltweit 5 Jahre?")),
     "selbstbeteiligung": (O, None, "allgemeine SB nicht zuordenbar (0/150/500 €)"),
     "listenhunde": (O, None, "nicht angegeben"),
     "vorsatz_dritter": (O, None, "nicht angegeben"),
     "haftung_angehoerige": (True, "Leistungsübersicht", "Ansprüche untereinander mitversichert"),
     "nutztier": (True, "Leistungsübersicht", "Therapie- und Schulhunde"),
     "innovationsklausel": (True, "Leistungsübersicht", None),
     "besserstellung": (True, "Leistungsübersicht", L("Leistungsgarantie", "plus Best-Leistungs- und Besitzstandsgarantie")),
     "kuendigungsverzicht": (O, None, "nicht angegeben"),
     "vorsorge": (True, "Leistungsübersicht", "bis zur vollen Deckungssumme"),
     "mehrere_hunde": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AVB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht und Highlightblatt"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

VGHT_SRC = dict(url="https://www.vgh.de/export/sites/vgh/_resources/downloads/pdf/privat_versicherungen/haftpflichtundrechtsschutz/VGH_Hundehalterhaftpflicht_Leistungsuebersicht.pdf",
               dokument="VGH Hundehalterhaftpflicht Leistungsübersicht 1.571 (03.24), gültig ab 11.05.2024", stand="2024-05", abgerufen="2026-12-16")
def vght():
    return {
     "mietsach_immobilie": (True, "Leistungsübersicht", None),
     "mietsach_beweglich": (True, "Leistungsübersicht", "inkl. Tiertransporter/-anhänger"),
     "fremdhueter": (True, "Leistungsübersicht", "Familienmitglieder, Nachbarn"),
     "welpen": (True, "Leistungsübersicht", "bis Ende 6. Lebensmonat"),
     "deckschaden_ungewollt": (True, "Leistungsübersicht", None),
     "deckschaden_gewollt": (True, "Leistungsübersicht", None),
     "flurschaden": (O, None, "nicht angegeben"),
     "leinenzwang": (False, "Leistungsübersicht", "ohne Leine nur bei Einhaltung der Landesvorschriften"),
     "hundesport": (True, "Leistungsübersicht", None),
     "forderungsausfall": (True, "Leistungsübersicht", None),
     "allmaehlichkeit": (O, None, "nicht angegeben"),
     "gefaelligkeit": (O, None, "nicht angegeben"),
     "tierarzt_fremd": (O, None, "nicht angegeben"),
     "deckungssumme": (50, "Leistungsübersicht", "wählbar 5, 10 oder 50 Mio. €"),
     "mietsach_summe": (O, None, "keine Summe angegeben"),
     "ausland": (60, "Leistungsübersicht", "5 Jahre?"),
     "selbstbeteiligung": (0, "Leistungsübersicht", "wahlweise 0 oder 250 €"),
     "listenhunde": (True, "Leistungsübersicht", "versicherbar, dann SB 250 €"),
     "vorsatz_dritter": (O, None, "nicht angegeben"),
     "haftung_angehoerige": (O, None, "nicht angegeben"),
     "nutztier": (True, "Leistungsübersicht", "Therapie-, Assistenz-, Rettungs-, Suchhund"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "kuendigungsverzicht": (O, None, "nicht angegeben"),
     "vorsorge": (O, None, "nicht angegeben"),
     "mehrere_hunde": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AVB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht"),
     "transparenz_verstaendlich": ("gut", None, "mit Beispielen"),
    }

HUKT_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_tierhalterhaftpflicht.pdf",
               dokument="HUK-COBURG Tierhalterhaftpflicht AVB THV 2020 (HS21120T, Stand 12.2026)", stand="2026-12", abgerufen="2026-12-16")
def hukt():
    return {
     "mietsach_immobilie": (True, "A 2.2.11", None),
     "mietsach_beweglich": (True, "A 2.2.12", "SB 250 €"),
     "fremdhueter": (True, "A 2.1.3", "nicht gewerbsmäßig"),
     "welpen": (True, "A 2.1.2", "bis 1 Jahr"),
     "deckschaden_ungewollt": (True, "A 2.2.3", None),
     "deckschaden_gewollt": (True, "A 2.2.3", None),
     "flurschaden": (True, "A 2.2.4", None),
     "leinenzwang": (True, "A 2.1.1 b", None),
     "hundesport": (True, "A 2.2.7; A 2.2.10", None),
     "forderungsausfall": (True, "A 2.2.5", "durch fremde Hunde, Pferde"),
     "allmaehlichkeit": (False, None, NG),
     "gefaelligkeit": (False, None, NG),
     "tierarzt_fremd": (False, None, NG),
     "deckungssumme": (15, "A 1.2", None),
     "mietsach_summe": (U, "A 2.2.11", "keine eigene Summe?"),
     "ausland": (60, "A 2.2.2", "Europa unbegrenzt, sonst 5 Jahre"),
     "selbstbeteiligung": (0, "A 2.2.12 c", "allgemein keine SB genannt?"),
     "listenhunde": (False, "A 3.1 b", "bestimmte Hunde ausgeschlossen?"),
     "vorsatz_dritter": (O, None, "nicht geprüft"),
     "haftung_angehoerige": (False, "A 2.3.2", "ausgeschlossen"),
     "nutztier": (False, None, NG),
     "innovationsklausel": (True, "A 2.2.15", None),
     "besserstellung": (True, "A 2.2.16", "GDV-Musterbedingungen"),
     "kuendigungsverzicht": (False, None, NG),
     "vorsorge": (True, "A 3.2", "bis 1 Mio. €"),
     "mehrere_hunde": (False, None, NG),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk"),
     "transparenz_uebersicht": (False, None, "keine Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

SVT_SRC = dict(url="https://www.sparkassenversicherung.de/export/sites/svag/_resources/download_galerien/haftpflicht/tierhalterhaftpflicht-leistungsuebersicht.pdf",
               dokument="SV SparkassenVersicherung Tierhalterhaftpflicht Leistungsübersicht 3453-02101 (01/2022?), Hunde Basis/Komfort/Top", stand="2022-01", abgerufen="2026-12-16")
def svt(st):
    b, k = st == "basis", st == "komfort"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "mietsach_immobilie": (not b, "Leistungsübersicht", None),
     "mietsach_beweglich": (not b, "Leistungsübersicht", "Ferienunterkunft, Hundeschlitten/Anhänger"),
     "fremdhueter": (O, None, "nicht angegeben"),
     "welpen": (True, "Leistungsübersicht", "mind. 12 Monate"),
     "deckschaden_ungewollt": (True, "Leistungsübersicht", None),
     "deckschaden_gewollt": (O, None, "nicht zuordenbar"),
     "flurschaden": (True, "Leistungsübersicht", None),
     "leinenzwang": (O, None, "nicht angegeben"),
     "hundesport": (True, "Leistungsübersicht", "inkl. Figuranten"),
     "forderungsausfall": (not b, "Leistungsübersicht", None),
     "allmaehlichkeit": (O, None, "nicht angegeben"),
     "gefaelligkeit": (O, None, "nicht angegeben"),
     "tierarzt_fremd": (O, None, S(None, None, "nur eigener Hund bis 1.500 €")),
     "deckungssumme": (S(3, 5, 10), "Leistungsübersicht", None),
     "mietsach_summe": (S(0, O, O), "Leistungsübersicht", S("nicht versichert", "keine Summe angegeben", "keine Summe angegeben")),
     "ausland": (S(12, 60, 60), "Leistungsübersicht", "Europa unbegrenzt"),
     "selbstbeteiligung": (O, None, "nicht angegeben"),
     "listenhunde": (O, None, "nicht angegeben"),
     "vorsatz_dritter": (O, None, "nicht angegeben"),
     "haftung_angehoerige": (O, None, "nicht angegeben"),
     "nutztier": (True, "Leistungsübersicht", "gelegentlich Therapie-, Besuchs-, Rettungshund"),
     "innovationsklausel": (S(False, False, True), "Leistungsübersicht", S(None, None, "Updategarantie 5 Jahre")),
     "besserstellung": (O, None, "nicht angegeben"),
     "kuendigungsverzicht": (O, None, "nicht angegeben"),
     "vorsorge": (True, "Leistungsübersicht", None),
     "mehrere_hunde": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AVB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht Basis/Komfort/Top"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

UEL_SRC = dict(url="https://mas.uelzener.de/frontend/uelzener/assets/dokumente/Hundehalter-Haftpflicht_Leistungs%C3%BCbersicht.pdf",
               dokument="Uelzener Hundehalter-Haftpflicht Leistungsübersicht DOC-20_0224_V04 + Bedingungen BHAFHu 2024 (gültig ab 01.02.2026)", stand="2026-02", abgerufen="2026-12-16")
def uelt():
    return {
     "mietsach_immobilie": (True, "A1-6.3.1", None),
     "mietsach_beweglich": (True, "Leistungsübersicht", "Inventar Ferienwohnung bis 100.000 €"),
     "fremdhueter": (True, "A1-2.1", "auch Schäden am Hüter (Sachschäden bis 7.500 €, SB 250 €)"),
     "welpen": (True, "A1-6.7", "bis 24. Lebensmonat"),
     "deckschaden_ungewollt": (True, "A1-1", None),
     "deckschaden_gewollt": (True, "A1-1", None),
     "flurschaden": (True, "A1-1", None),
     "leinenzwang": (True, "A1-1", "Führen ohne Leine/Maulkorb versichert"),
     "hundesport": (True, "A1-1", None),
     "forderungsausfall": (True, "A3", "ab 2.500 €"),
     "allmaehlichkeit": (O, None, "nicht eindeutig"),
     "gefaelligkeit": (False, None, NG),
     "tierarzt_fremd": (False, None, NG),
     "deckungssumme": (50, "Leistungsübersicht", "wählbar 3, 10 oder 50 Mio. €"),
     "mietsach_summe": (U, "A1-6.3.1 a", "Räume ohne eigene Summe?"),
     "ausland": (999, "A1-6.5", "zeitlich unbegrenzt, außer USA/Kanada"),
     "selbstbeteiligung": (0, "Leistungsübersicht", "ohne, 150 € oder 300 € wählbar"),
     "listenhunde": (True, "Leistungsübersicht", "alle Rassen versicherbar"),
     "vorsatz_dritter": (O, None, "nicht geprüft"),
     "haftung_angehoerige": (True, "A1-2.5", "Personenschäden zwischen Angehörigen im Haushalt"),
     "nutztier": (True, "A1-6.9", "ehrenamtlicher Einsatz"),
     "innovationsklausel": (True, "Präambel", "Innovationsgarantie"),
     "besserstellung": (True, "Präambel", "mindestens GDV-Musterbedingungen; Best-Leistung nur als Baustein"),
     "kuendigungsverzicht": (False, None, NG),
     "vorsorge": (True, "A1-9", None),
     "mehrere_hunde": (True, "Leistungsübersicht", "Nachlass je Hund"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ARAGT_SRC = dict(url="https://www.arag.de/tierversicherung/hundehaftpflicht/",
               dokument="ARAG Hundehaftpflicht: Tariftabelle Basis/Komfort/Premium auf arag.de + Bedingungen arag-bedingungen-phv-thv.pdf", stand="2026", abgerufen="2026-12-16")
def aragt(st):
    b, k = st == "basis", st == "komfort"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "mietsach_immobilie": (True, "Tariftabelle", "gemietete private Räumlichkeiten"),
     "mietsach_beweglich": (not b, "Tariftabelle", S("nicht enthalten", "bis 100.000 €", "unbegrenzt")),
     "fremdhueter": (O, None, "nicht in der Tabelle"),
     "welpen": (True, "Produktseite", "bis 1,5 Jahre ohne Anmeldung"),
     "deckschaden_ungewollt": (True, "Tariftabelle", None),
     "deckschaden_gewollt": (True, "Tariftabelle", None),
     "flurschaden": (O, None, "nicht in der Tabelle"),
     "leinenzwang": (True, "Tariftabelle", "Führen ohne Leine oder Maulkorb"),
     "hundesport": (True, "Tariftabelle", "Lehrgänge, Prüfungen, Schauen, Turniere"),
     "forderungsausfall": (O, None, "nicht in der Tabelle"),
     "allmaehlichkeit": (O, None, "nicht in der Tabelle"),
     "gefaelligkeit": (O, None, "nicht in der Tabelle"),
     "tierarzt_fremd": (O, None, S(None, None, "Eigenschäden bei Fremdschäden bis 10.000 €")),
     "deckungssumme": (S(10, 15, 20), "Tariftabelle", S("10 Mio. € pauschal", "Personen 15, Sach/Vermögen 20 Mio. €", "Personen 20, Sach/Vermögen 30 Mio. €")),
     "mietsach_summe": (O, None, "keine Summe angegeben"),
     "ausland": (O, None, "vorübergehender Aufenthalt, Dauer nicht angegeben"),
     "selbstbeteiligung": (0, "Produktseite", "0, 150 oder 250 € wählbar"),
     "listenhunde": (O, None, "nicht angegeben"),
     "vorsatz_dritter": (O, None, "nicht angegeben"),
     "haftung_angehoerige": (O, None, "nicht angegeben"),
     "nutztier": (True, "Tariftabelle", "gelegentliche nicht berufliche Nutzung"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "kuendigungsverzicht": (O, None, "nicht angegeben"),
     "vorsorge": (O, None, "nicht angegeben"),
     "mehrere_hunde": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk PHV/THV"),
     "transparenz_uebersicht": (True, None, "Tariftabelle auf arag.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

RUVT_SRC = dict(url="https://www.ruv.de/tierversicherung/hundeversicherung/hundehaftpflicht",
               dokument="R+V Hundehaftpflicht: Leistungstabelle classic/comfort/premium auf ruv.de und Verbraucherinformation PrivatPolice Ausgabe Juli 2026 (Abschnitt B1 Privates Hundehalterrisiko)", stand="2026-07", abgerufen="2026-12-18")
def ruvt(st):
    c, k = st == "classic", st == "comfort"
    S = lambda x, y, z: x if c else (y if k else z)
    return {
     "mietsach_immobilie": (True, "Leistungstabelle", None),
     "mietsach_beweglich": (not c, "Leistungstabelle", S("nicht versichert", "Einrichtung Ferienunterkünfte", "auch sonstige bewegliche Sachen")),
     "fremdhueter": (True, "Leistungstabelle", "nicht gewerbsmäßig"),
     "welpen": (not c, "Leistungstabelle", S("bis Ende des Versicherungsjahres", "12 Monate", "18 Monate")),
     "deckschaden_ungewollt": (True, "Leistungstabelle", None),
     "deckschaden_gewollt": (True, "Leistungstabelle", None),
     "flurschaden": (True, "Leistungstabelle", None),
     "leinenzwang": (True, "Leistungstabelle", None),
     "hundesport": (True, "Leistungstabelle", "Veranstaltungen, Wettbewerbe, Ausbildung"),
     "forderungsausfall": (not c, "Leistungstabelle", S(None, "bis 40 Mio. €", "bis 100 Mio. €")),
     "allmaehlichkeit": (True, "Leistungstabelle", None),
     "gefaelligkeit": (False, "Verbraucherinformation Abschnitt B1", "im Hundehalter-Teil nicht geregelt"),
     "tierarzt_fremd": (S(False, False, True), "Leistungstabelle", S(None, None, "Tierarztkosten-Ausfalldeckung bis 10.000 €")),
     "deckungssumme": (S(10, 40, 100), "Leistungstabelle", None),
     "mietsach_summe": (S(10000000, 40000000, 100000000), "Leistungstabelle", None),
     "ausland": (999, "Leistungstabelle", "zeitlich unbegrenzt"),
     "selbstbeteiligung": (0, "Verbraucherinformation B1-5.3", "nur laut Versicherungsschein?"),
     "listenhunde": (False, None, NG),
     "vorsatz_dritter": (O, None, None),
     "haftung_angehoerige": (S(False, False, True), "Leistungstabelle", S(None, None, "Angehörige bis 10.000 €")),
     "nutztier": (True, "Leistungstabelle", "Assistenz-, Rettungs-, Therapiehund, Ehrenamt"),
     "innovationsklausel": (True, "Leistungstabelle", None),
     "besserstellung": (not c, "Leistungstabelle", S(None, "GDV und Arbeitskreis Beratungsprozesse", "plus Besitzstandsgarantie")),
     "kuendigungsverzicht": (False, "Verbraucherinformation Allg. Teil Ziff. 2", "Kündigung nach Versicherungsfall möglich"),
     "vorsorge": (True, "Leistungstabelle", "bis Versicherungssumme"),
     "mehrere_hunde": (False, None, NG),
     "transparenz_ein_werk": (False, None, "Sammelwerk PrivatPolice mit Hausrat, PHV und Zusatzklauseln"),
     "transparenz_uebersicht": (True, None, "ausführliche Leistungstabelle auf ruv.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

VHVT_SRC = dict(url="https://vhv.de/ds/102.0031.88.pdf",
               dokument="VHV Produktübersicht Tierhalterhaftpflicht Hund/Pferd KLASSIK-GARANT (09/2024)", stand="2024-09", abgerufen="2026-12-16")
def vhvt():
    return {
     "mietsach_immobilie": (True, "Produktübersicht", "ohne SB"),
     "mietsach_beweglich": (True, "Produktübersicht", "bis Versicherungssumme, ohne SB"),
     "fremdhueter": (True, "Produktübersicht", "auch Ansprüche des Hüters gegen den VN"),
     "welpen": (True, "Produktübersicht", "erstes Lebensjahr"),
     "deckschaden_ungewollt": (True, "Produktübersicht", None),
     "deckschaden_gewollt": (True, "Produktübersicht", None),
     "flurschaden": (O, None, "unter Umwelt genannt, Status unklar"),
     "leinenzwang": (True, "Produktübersicht", None),
     "hundesport": (True, "Produktübersicht", "inkl. Schäden an Figuranten"),
     "forderungsausfall": (True, "Produktübersicht", "inkl. Vorsatzschäden"),
     "allmaehlichkeit": (True, "Produktübersicht", None),
     "gefaelligkeit": (O, None, "nicht genannt"),
     "tierarzt_fremd": (O, None, "nicht genannt"),
     "deckungssumme": (50, "Produktübersicht", "30 oder 50 Mio. €, max. 15 Mio. € je Person"),
     "mietsach_summe": (U, "Produktübersicht", "bis Versicherungssumme"),
     "ausland": (60, "Produktübersicht", "Europa unbegrenzt, sonst 5 Jahre"),
     "selbstbeteiligung": (150, "Produktübersicht", "bei Sachschäden"),
     "listenhunde": (O, None, "nicht genannt"),
     "vorsatz_dritter": (O, None, "nicht genannt"),
     "haftung_angehoerige": (O, None, "nur Mitversicherung genannt"),
     "nutztier": (True, "Produktübersicht", "Therapie-, Schul-, Besuchs-, Rettungshund"),
     "innovationsklausel": (O, None, "nicht genannt"),
     "besserstellung": (True, "Produktübersicht", "Best-Leistungs-Garantie"),
     "kuendigungsverzicht": (O, None, "nicht genannt"),
     "vorsorge": (True, "Produktübersicht", "bis Versicherungssumme"),
     "mehrere_hunde": (True, "Produktübersicht", "Nachlass ab dem zweiten Tier"),
     "transparenz_ein_werk": (O, None, "AVB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Produktübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

AZT_SRC = dict(url="https://goa-cdeportale.allianz.de/MMS/--9/MMS--9156Z0.pdf.open.pdf",
               dokument="Allianz Kurzinformation Tier-/Hundehalter-Haftpflicht MMS-9156Z0 (12.23): Tierhalter Smart/Komfort/Premium 10/2020 inkl. Update 09/2023", stand="2023-12", abgerufen="2026-12-16")
def azt(st):
    s_, k = st == "smart", st == "komfort"
    S = lambda x, y, z: x if s_ else (y if k else z)
    return {
     "mietsach_immobilie": (True, "Kurzinformation", None),
     "mietsach_beweglich": (True, "Kurzinformation", S("bis 50.000 €", "bis 75.000 €", "ohne eigene Grenze")),
     "fremdhueter": (True, "Kurzinformation", S(None, None, "Verzicht auf Mithaftung des Hüters")),
     "welpen": (True, "Kurzinformation", "beitragsfrei bis Ende des Folgejahres"),
     "deckschaden_ungewollt": (True, "Kurzinformation", None),
     "deckschaden_gewollt": (True, "Kurzinformation", None),
     "flurschaden": (True, "Kurzinformation", None),
     "leinenzwang": (O, None, "nicht angegeben"),
     "hundesport": (True, "Kurzinformation", None),
     "forderungsausfall": (True, "Kurzinformation", "ab 0 €"),
     "allmaehlichkeit": (O, None, "nicht angegeben"),
     "gefaelligkeit": (O, None, "nicht angegeben"),
     "tierarzt_fremd": (O, None, "nicht angegeben"),
     "deckungssumme": (S(50, 75, 100), "Kurzinformation", None),
     "mietsach_summe": (U, "Kurzinformation", "keine eigene Grenze genannt?"),
     "ausland": (999, "Kurzinformation", "zeitlich unbegrenzt"),
     "selbstbeteiligung": (O, None, "nicht zuordenbar"),
     "listenhunde": (O, None, "nicht angegeben"),
     "vorsatz_dritter": (O, None, "nicht angegeben"),
     "haftung_angehoerige": (True, "Kurzinformation", "Regressansprüche"),
     "nutztier": (True, "Kurzinformation", "Therapiehund"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "kuendigungsverzicht": (O, None, "nicht angegeben"),
     "vorsorge": (O, None, "nicht angegeben"),
     "mehrere_hunde": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AVB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Tarifvergleich in der Kurzinformation"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ARS_SRC = dict(url="https://www.adam-riese.de/downloads/AVB_HHV_Besser.pdf",
               dokument="Adam Riese AVB HHV 2025 (Stand 01.10.2025, Version 2.0), Tarife Besser und Riesig (AVB_HHV_Riesig.pdf)", stand="2025-10", abgerufen="2026-12-18")
def ars(r):
    L = lambda a, b: b if r else a
    return {
     "mietsach_immobilie": (True, "A1-6.3.1", "Wohnräume, Ferienunterkünfte, Hotels"),
     "mietsach_beweglich": (True, "A1-6.3.3", L("bis 200.000 €", "bis zur Versicherungssumme")),
     "fremdhueter": (True, "A1-2.1", "nicht gewerbsmäßige Hüter; Schäden am Hüter nicht geregelt"),
     "welpen": (True, "A1-6.10", L("bis 12 Monate", "bis 18 Monate")),
     "deckschaden_ungewollt": (True, "A1-6.8", None),
     "deckschaden_gewollt": (True, "A1-6.8", None),
     "flurschaden": (True, "A1-6.1", None),
     "leinenzwang": (True, "A1-6.12", "auch ohne Leine und Maulkorb"),
     "hundesport": (True, "A1-6.7", "Veranstaltungen, Hundeschule, Rennen"),
     "forderungsausfall": (True, "A3", L("bis 500.000 €, ohne Mindestschaden", "bis 1 Mio. €, ohne Mindestschaden")),
     "allmaehlichkeit": (True, "A1-6.16" if not r else "AVB HHV 2025", None if not r else "wie Tarif Besser?"),
     "gefaelligkeit": (False, None, NG),
     "tierarzt_fremd": (False, None, "nur eigener Hund nach Biss: " + L("bis 1.500 €", "bis 10.000 €")),
     "deckungssumme": (O, None, "Versicherungssumme laut Versicherungsschein"),
     "mietsach_summe": (U, "A1-6.3.1", "keine eigene Grenze, bis zur Versicherungssumme"),
     "ausland": (L(60, 999), "A1-6.5", L("EU/EFTA unbegrenzt, weltweit 5 Jahre", "weltweit unbegrenzt")),
     "selbstbeteiligung": (0, "A1-5.4", "nur wenn besonders vereinbart"),
     "listenhunde": (False, None, NG),
     "vorsatz_dritter": (O, None, None),
     "haftung_angehoerige": (False, "A1-7.3, 7.4", "Ansprüche Angehöriger im Haushalt ausgeschlossen"),
     "nutztier": (True, "A1-6.9", "Therapie-, Assistenz-, Rettungs- und Suchhunde im Ehrenamt"),
     "innovationsklausel": (True, L("A1-6.18", "A1-6.23"), None),
     "besserstellung": (True, L("A1-6.17, 6.19", "A1-6.20–6.22"), L("Arbeitskreis Beratungsprozesse, Abweichung von GDV nur zum Vorteil", "Best-Leistungs- und Besitzstandsgarantie")),
     "kuendigungsverzicht": (True, "C-2.2.1", "Kündigungsrecht nach Schadenfall nur für den Kunden"),
     "vorsorge": (True, "A1-9", None),
     "mehrere_hunde": (False, "B-4", "Anzahl Hunde nur Tarifmerkmal, kein Rabatt geregelt"),
     "transparenz_ein_werk": (True, None, "ein Bedingungswerk AVB HHV 2025"),
     "transparenz_uebersicht": (False, None, "keine Summentabelle"),
     "transparenz_verstaendlich": ("gut", None, "Du-Ansprache, klare Gliederung"),
    }

TARIFE = [
 T(id="adam-riese-tierhalter-besser", gesellschaft="wurttembergische-versicherung", anbieter="Adam Riese", produkt="Hundehalterhaftpflicht", tarif="Besser", stufe="komfort", quelle=ARS_SRC, k=ars(False)),
 T(id="adam-riese-tierhalter-riesig", gesellschaft="wurttembergische-versicherung", anbieter="Adam Riese", produkt="Hundehalterhaftpflicht", tarif="Riesig", stufe="premium", quelle=dict(ARS_SRC, url="https://www.adam-riese.de/downloads/AVB_HHV_Riesig.pdf"), k=ars(True)),
 T(id="alte-leipziger-tierhalter-classic", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Hundehalterhaftpflicht", tarif="classic", stufe="komfort", quelle=AL_SRC, k=al(False)),
 T(id="alte-leipziger-tierhalter-comfort", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Hundehalterhaftpflicht", tarif="comfort", stufe="premium", quelle=AL_SRC, k=al(True)),
 T(id="hansemerkur-tierhalter-komfort", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Hundehalter-Haftpflicht", tarif="Komfort", stufe="komfort", quelle=HM_SRC, k=hm(False)),
 T(id="hansemerkur-tierhalter-premium-plus", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Hundehalter-Haftpflicht", tarif="Premium plus", stufe="premium", quelle=HM_SRC, k=hm(True)),
 T(id="vpv-tierhalter-kompakt", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Tierhalterhaftpflicht (Hund)", tarif="Kompakt", stufe="basis", quelle=VPV_SRC, k=vpvt(False)),
 T(id="vpv-tierhalter-exklusiv", gesellschaft="vpv-allgemeine-versicherung", anbieter="VPV", produkt="Tierhalterhaftpflicht (Hund)", tarif="Exklusiv", stufe="premium", quelle=VPV_SRC, k=vpvt(True)),
 T(id="bayerische-tierhalter-komfort", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="Die Bayerische", produkt="Hundehalterhaftpflicht THV 2025", tarif="Komfort", stufe="komfort", quelle=BYT_SRC, k=byt(False)),
 T(id="bayerische-tierhalter-prestige", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="Die Bayerische", produkt="Hundehalterhaftpflicht THV 2025", tarif="Prestige", stufe="premium", quelle=BYT_SRC, k=byt(True)),
 T(id="vgh-tierhalter-hund", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Hundehalterhaftpflicht", tarif="Hundehalterhaftpflicht", stufe="komfort", quelle=VGHT_SRC, k=vght()),
 T(id="huk-tierhalter-hund", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Tierhalterhaftpflicht (Hund)", tarif="THV 2020", stufe="komfort", quelle=HUKT_SRC, k=hukt()),
 T(id="sv-tierhalter-basis", gesellschaft="sv-sparkassenversicherung-gebaudeversicherung", anbieter="SV SparkassenVersicherung", produkt="Tierhalterhaftpflicht (Hund)", tarif="Basis", stufe="basis", quelle=SVT_SRC, k=svt("basis")),
 T(id="sv-tierhalter-komfort", gesellschaft="sv-sparkassenversicherung-gebaudeversicherung", anbieter="SV SparkassenVersicherung", produkt="Tierhalterhaftpflicht (Hund)", tarif="Komfort", stufe="komfort", quelle=SVT_SRC, k=svt("komfort")),
 T(id="sv-tierhalter-top", gesellschaft="sv-sparkassenversicherung-gebaudeversicherung", anbieter="SV SparkassenVersicherung", produkt="Tierhalterhaftpflicht (Hund)", tarif="Top", stufe="premium", quelle=SVT_SRC, k=svt("top")),
 T(id="uelzener-tierhalter-hund", gesellschaft="uelzener-allgemeine-versicherung", anbieter="Uelzener", produkt="Hundehalter-Haftpflicht", tarif="Hundehalter-Haftpflicht", stufe="premium", quelle=UEL_SRC, k=uelt()),
 T(id="arag-tierhalter-basis", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Hundehaftpflicht", tarif="Basis", stufe="basis", quelle=ARAGT_SRC, k=aragt("basis")),
 T(id="arag-tierhalter-komfort", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Hundehaftpflicht", tarif="Komfort", stufe="komfort", quelle=ARAGT_SRC, k=aragt("komfort")),
 T(id="arag-tierhalter-premium", gesellschaft="arag-allgemeine-versicherung", anbieter="ARAG", produkt="Hundehaftpflicht", tarif="Premium", stufe="premium", quelle=ARAGT_SRC, k=aragt("premium")),
 T(id="ruv-tierhalter-classic", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="Hundehaftpflicht", tarif="classic", stufe="basis", quelle=RUVT_SRC, k=ruvt("classic")),
 T(id="ruv-tierhalter-comfort", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="Hundehaftpflicht", tarif="comfort", stufe="komfort", quelle=RUVT_SRC, k=ruvt("comfort")),
 T(id="ruv-tierhalter-premium", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="Hundehaftpflicht", tarif="premium", stufe="premium", quelle=RUVT_SRC, k=ruvt("premium")),
 T(id="vhv-tierhalter-klassik-garant", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="Tierhalterhaftpflicht Hund", tarif="KLASSIK-GARANT", stufe="premium", quelle=VHVT_SRC, k=vhvt()),
 T(id="allianz-tierhalter-smart", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Tierhalter-Haftpflicht", tarif="Smart", stufe="basis", quelle=AZT_SRC, k=azt("smart")),
 T(id="allianz-tierhalter-komfort", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Tierhalter-Haftpflicht", tarif="Komfort", stufe="komfort", quelle=AZT_SRC, k=azt("komfort")),
 T(id="allianz-tierhalter-premium", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Tierhalter-Haftpflicht", tarif="Premium", stufe="premium", quelle=AZT_SRC, k=azt("premium")),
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
ZAHL_TH = {"deckungssumme", "mietsach_summe", "ausland", "selbstbeteiligung"}
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    if t["k"]["vorsatz_dritter"][0] is None:  # Haftpflicht: nur Vorsatz ist ausgeschlossen (§ 103 VVG, AHB Ziff. 7.1)
        t["k"]["vorsatz_dritter"] = (True, "§ 103 VVG, AHB Ziff. 7.1", "nur Vorsatz ausgeschlossen, grobe Fahrlässigkeit gedeckt")
    for kid, (w, f, h) in list(t["k"].items()):  # Katalogregel: nicht geregelt = nicht versichert
        if w is not None or kid in ZAHL_TH: continue
        if kid == "transparenz_ein_werk": t["k"][kid] = (False, None, "Leistungen auf mehrere Dokumente verteilt")
        elif kid == "transparenz_uebersicht": t["k"][kid] = (False, None, "keine tabellarische Übersicht in der Quelle")
        else: t["k"][kid] = (False, None, "in der Quelle nicht genannt")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "tierhalter"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "tierhalter", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-tierhalter.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
