# Erfassung der Kfz-Tarife (Pkw, Haftpflicht + Vollkasko) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen, ("entfaellt", None, None) = entfällt.
# "?" am Ende von Fundstelle/Hinweis = Zweitprüfung offen. Erzeugt daten/avb/tarife-kfz.json.
# Deckungssumme in Mio. €; Neupreis/Kaufpreis in Monaten; Beträge in €; unbegrenzt = 999999999. Bausteine "auf Wunsch" = False.
import json, sys, os
O = None
def T(**k): return k
NG = "in den AKB nicht geregelt"
EF = ("entfaellt", None, None)
U = 999999999

ARCD_SRC = dict(url="https://www.arcd.de/fileadmin/Dokumente/Versicherungen/Kfz-Versicherung/Tarifvergleich-Basis-Premium.pdf",
                dokument="ARCD Kfz-Versicherung (Risikoträger SIGNAL IDUNA) Tarifvergleich Basis/Premium 4701412 Sep22; AKB mit Kundeninformation Stand 01.01.2027 (huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_kfz.pdf)", stand="2022-10", abgerufen="2026-12-16")
def arcd(p):
    L = lambda a, b: b if p else a
    return {
     "grobe_fahrlaessigkeit": (True, "Tarifvergleich", "Ausnahmen nicht angegeben?"),
     "tierkollision": (True, "Tarifvergleich", "Tiere aller Art"),
     "elementar_erweitert": (p, "Tarifvergleich", L("ohne Lawinen/Erdrutsch", "Lawinen, Erdrutsch, Muren; Erdbeben nicht genannt")),
     "kurzschluss_folge": (O, None, "nicht angegeben"),
     "akku_allgefahren": (p, "Tarifvergleich", L(None, "All-Risk für Antriebsakku")),
     "ladekabel_wallbox": (O, None, "nicht angegeben"),
     "schluesselverlust": (O, None, "nicht angegeben"),
     "gap": (False, "Tarifvergleich", "nicht enthalten"),
     "mallorca": (True, "Tarifvergleich", None),
     "auslandsschadenschutz": (False, "Tarifvergleich", "nicht enthalten"),
     "eigenschaden": (p, "Tarifvergleich", L(None, "bis 50.000 €/Jahr, SB 500 €")),
     "fahrerschutz": (False, "Tarifvergleich", "nicht enthalten"),
     "deckungssumme": (100, "Tarifvergleich", None),
     "neuwert": (L(12, 24), "Tarifvergleich", None),
     "kaufpreis": (L(12, 24), "Tarifvergleich", None),
     "marder": (5000, "Tarifvergleich", None),
     "zubehoer": (U, "Tarifvergleich", "Sonderzubehör unbegrenzt"),
     "werkstattfrei": (True, "Tarifvergleich", None),
     "abschlepp_verzicht": (O, None, "nicht angegeben"),
     "fahrsicherheitstraining": (O, None, "nicht angegeben"),
     "fremdfahrer": (O, None, "nicht angegeben"),
     "rabattschutz": (False, "Tarifvergleich", "nicht enthalten"),
     "schutzbrief": (True, "Tarifvergleich", None),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "ersatzfahrzeug": (p, "Tarifvergleich", L(None, "Mietwagen im Totalschadenschutz")),
     "transparenz_ein_werk": (O, None, "AKB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Tarifvergleich Basis/Premium"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

VGHK_SRC = dict(url="https://www.vgh.de/vgh/resources/pdf/produkt/kfz/Leistungsuebersicht_Kfz__VGH.pdf",
                dokument="VGH Leistungsübersicht Kfz M1 0.479 (04.26), gültig ab 01.09.2026, und AKB KB 3.10 (09.24, vgh.de/export/sites/vgh/_resources/downloads/pdf/privat_versicherungen/autoundmobilitaet/vgh_versicherungsbedingungen_kfz.pdf)", stand="2026-09", abgerufen="2026-12-16")
def vghk(st):
    b, k = st == "basis", st == "komfort"
    A = "AKB KB 3.10 "
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "grobe_fahrlaessigkeit": (True, A+"A.2.8.2", "Verzicht außer bei grob fahrlässig ermöglichtem Diebstahl und Alkohol/Drogen"),
     "tierkollision": (not b, A+"A.2.2.1.5; Anhang 5", "Basis nur Haarwild" if b else "Tiere aller Art"),
     "elementar_erweitert": (not b, "Anhang 5", "Basis nur Lawinen, Erdrutsch, Erdfall, kein Erdbeben" if b else "inkl. Erdbeben und Vulkanausbruch"),
     "kurzschluss_folge": (True, "Leistungsübersicht", S("bis 1.500 €", "bis 10.000 €", "bis 20.000 €")),
     "akku_allgefahren": (False, "Leistungsübersicht", "nur E-Premium?"),
     "ladekabel_wallbox": (False, "Leistungsübersicht", "nur E-Premium?"),
     "schluesselverlust": (False, "Anhang 5", "Schlossaustausch nur nach Einbruchdiebstahl/Raub der Schlüssel" + ("; nicht im Basis-Tarif" if b else "")),
     "gap": (not b, "Anhang 5", "nicht im Basis-Tarif" if b else None),
     "mallorca": (not b, "Anhang 5", "Leistungsübersicht: nur eine Spalte markiert, vermutlich Komfort?" if not b else "laut Leistungsübersicht nicht im Basis-Tarif?"),
     "auslandsschadenschutz": (False, "AKB KB 3.10", NG),
     "eigenschaden": (S(False, False, True), "Leistungsübersicht", S(None, None, "bis 100.000 €")),
     "fahrerschutz": (False, "Leistungsübersicht", "nur auf Wunsch"),
     "deckungssumme": (100, A+"A.5", "100 Mio. € pauschal, max. 15 Mio. € je Person?"),
     "neuwert": (S(3, 18, 36), "Leistungsübersicht", None),
     "kaufpreis": (S(0, 12, 18), "Leistungsübersicht", None),
     "marder": (S(0, 10000, 20000), "Leistungsübersicht", None),
     "zubehoer": (S(5000, 5000, 10000), "Leistungsübersicht", None),
     "werkstattfrei": (True, "Leistungsübersicht", "Werkstattservice nur auf Wunsch?"),
     "abschlepp_verzicht": (False, A+"A.2.5.1.11", "nur bei Totalschaden oder Zerstörung"),
     "fahrsicherheitstraining": (True, A+"A.2.8.3", "ausgeschlossen nur Veranstaltungen, bei denen es auf Höchstgeschwindigkeit ankommt"),
     "fremdfahrer": (True, A+"L.4.3/L.4.4", "Beitragsnachberechnung, keine Leistungskürzung; Vertragsstrafe 250 €"),
     "rabattschutz": (False, "Leistungsübersicht", "nur auf Wunsch"),
     "schutzbrief": (False, "Leistungsübersicht", "nur auf Wunsch"),
     "innovationsklausel": (False, "AKB KB 3.10", NG),
     "besserstellung": (False, "AKB KB 3.10", NG),
     "ersatzfahrzeug": (O, None, "nur Fahrzeugunterstellung 300 € ab Komfort"),
     "transparenz_ein_werk": (True, None, "AKB mit Leistungsübersicht je Tarif im Anhang"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht Basis bis E-Premium"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

RUVK_SRC = dict(url="https://www.ruv.de/kfz-versicherung/versicherungsvergleich",
                dokument="R+V KfzPolice classic/comfort/premium: Leistungstabelle auf ruv.de und Verbraucherinformation für Pkw KRP0726 (Stand 07.2026, ruv.de/dam/jcr:94b61b07-18e6-464c-aa24-1e3f7c160e9e/Verbraucherinformation_RVA_Pkw_01.07.2026.pdf)", stand="2026-07", abgerufen="2026-12-16")
def ruvk(st):
    c, k = st == "classic", st == "comfort"
    S = lambda x, y, z: x if c else (y if k else z)
    return {
     "grobe_fahrlaessigkeit": (not c, "Leistungstabelle", None),
     "tierkollision": (not c, "Leistungstabelle", S("nur Haarwild", None, None)),
     "elementar_erweitert": (S(False, False, True), "Leistungstabelle", S(None, None, "Vulkan, Erdbeben, Erdsenkung, Muren")),
     "kurzschluss_folge": (not c, "Leistungstabelle", S(None, "bis 500 €", "bis 3.000 €")),
     "akku_allgefahren": (False, "Verbraucherinformation Pkw KRP0726 Anhang 5", "nur mit Zusatzdeckung Kasko Spezial (premium)"),
     "ladekabel_wallbox": (not c, "Verbraucherinformation Pkw KRP0726 A.2.1.3", "classic: nur Ladekabel, keine Wallbox" if c else "Ladekabel; Wallbox bis 1.000 €"),
     "schluesselverlust": (S(False, False, True), "Leistungstabelle", None),
     "gap": (False, "Verbraucherinformation Pkw KRP0726 A.7", "Differenzdeckung als eigene Versicherungsart, nur wenn vereinbart"),
     "mallorca": (True, "Leistungstabelle", None),
     "auslandsschadenschutz": (False, "Verbraucherinformation Pkw KRP0726 A.5", "Auslandsschaden-Versicherung als eigene Versicherungsart, nur wenn vereinbart"),
     "eigenschaden": (not (c or k), "Verbraucherinformation Pkw KRP0726 A.1.1.9", "premium: Sachschäden an eigenen Fahrzeugen bis 30.000 €/Jahr, 1.000 € SB" if not (c or k) else "nur als Zusatzdeckung (Anhang 4)"),
     "fahrerschutz": (False, "Verbraucherinformation Pkw KRP0726 A.6", "eigene Versicherungsart, nur wenn vereinbart"),
     "deckungssumme": (100, "Leistungstabelle", S("Personenschäden max. 12 Mio. €", "Personenschäden max. 15 Mio. €", "Personenschäden max. 16 Mio. €")),
     "neuwert": (S(0, 12, 30), "Leistungstabelle", None),
     "kaufpreis": (S(0, 12, 24), "Leistungstabelle", None),
     "marder": (S(0, 3000, 5000), "Leistungstabelle", S(None, None, "unmittelbare Schäden unbegrenzt, Folgeschäden bis 5.000 €")),
     "zubehoer": (U, "Verbraucherinformation Pkw KRP0726 A.2.1.3", "Teile und Zubehör zuschlagsfrei, Einzelgrenzen nur für einzelne Gegenstände"),
     "werkstattfrei": (True, "Verbraucherinformation Pkw KRP0726 A.2.6.2 a", "Werkstattservice optional; nur dann 80 % außerhalb"),
     "abschlepp_verzicht": (False, "Verbraucherinformation Pkw KRP0726 A.2.6.1 d/A.2.6.2 b", "nur bei Kaskoschaden"),
     "fahrsicherheitstraining": (True, "Verbraucherinformation Pkw KRP0726 A.2.10.2", "DVR-Fahrsicherheitstrainings versichert, Rennstrecken sonst ausgeschlossen"),
     "fremdfahrer": (True, "Verbraucherinformation Pkw KRP0726 K.4.3/K.4.4", "Beitragsnachberechnung; Vertragsstrafe nur bei Vorsatz"),
     "rabattschutz": (False, "Verbraucherinformation Pkw KRP0726 G.4", "Rabattschutz nur wenn vereinbart"),
     "schutzbrief": (False, "Verbraucherinformation Pkw KRP0726 A.3", "eigene Versicherungsart, nur wenn vereinbart"),
     "innovationsklausel": (True, "Verbraucherinformation Pkw KRP0726 M", "Leistungsverbesserungsgarantie"),
     "besserstellung": (False, "Verbraucherinformation Pkw KRP0726", NG),
     "ersatzfahrzeug": (S(False, False, True), "Leistungstabelle", S(None, None, "Mobilitätspauschale")),
     "transparenz_ein_werk": (True, None, "alle KfzPolicen in einer Verbraucherinformation (111 Seiten)"),
     "transparenz_uebersicht": (True, None, "Leistungstabelle auf ruv.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ADACK_SRC = dict(url="https://www.adac.de/produkte/versicherungen/autoversicherung/tarife-und-leistungen/",
                dokument="ADAC Autoversicherung Basis/Komfort/Premium: Leistungstabellen auf adac.de und Versicherungsbedingungen AAV--0001/06 09.2026 je Tarif (adac.de/-/media/pdf/versicherungen/autoversicherung/adac-autoversicherungproduktmodell<tarif>.pdf)", stand="2026-09", abgerufen="2026-12-16")
def adack(st):
    b, k = st == "basis", st == "komfort"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "grobe_fahrlaessigkeit": (True, "Leistungstabelle", None),
     "tierkollision": (True, "Leistungstabelle", "Tiere aller Art"),
     "elementar_erweitert": (True, "Leistungstabelle", "Elementarschäden und Naturkatastrophen?"),
     "kurzschluss_folge": (True, "Leistungstabelle", "zzgl. Folgeschaden"),
     "akku_allgefahren": (not b, "Leistungstabelle", "Elektro-Hybrid-Leistungen?"),
     "ladekabel_wallbox": (False, "AKB AAV--0001/06 (09.2026) A.2.1.1.1 (1) e", "Ladekabel und mobile Ladestation mitversichert, fest installierte Wallbox nicht genannt"),
     "schluesselverlust": (True, "Leistungstabelle", "Diebstahl inkl. Schlossaustausch"),
     "gap": (not b, "Leistungstabelle", "Leasing-Differenzdeckung"),
     "mallorca": (True, "Leistungstabelle", None),
     "auslandsschadenschutz": (False, "Leistungstabelle", S("nicht buchbar", "Baustein", "Baustein")),
     "eigenschaden": (not b, "Leistungstabelle", S(None, "bis 100.000 €", "bis 200.000 €")),
     "fahrerschutz": (False, "Leistungstabelle", S("nicht buchbar", "Baustein", "Baustein")),
     "deckungssumme": (100, "Leistungstabelle", "Personenschäden max. 15 Mio. €"),
     "neuwert": (S(12, 24, 36), "Leistungstabelle", "Neu-/Kaufpreisentschädigung"),
     "kaufpreis": (S(12, 24, 36), "Leistungstabelle", None),
     "marder": (U, "AKB AAV--0001/06 (09.2026) A.2.1.2.5", "Tierbiss inkl. Folgeschäden ohne Summengrenze"),
     "zubehoer": (20000, "AKB AAV--0001/06 (09.2026) A.2.1.1.1 (2)", "Tuning/Sonderlackierung bis 20.000 € Gesamtneuwert ohne Zuschlag"),
     "werkstattfrei": (True, "Leistungstabelle", "Werkstattbonus optional"),
     "abschlepp_verzicht": (False, "AKB AAV--0001/06 (09.2026) A.2.1.6.3", "nur bei Beschädigung oder Totalschaden"),
     "fahrsicherheitstraining": (True, "AKB AAV--0001/06 (09.2026) A.2.2", "Fahrsicherheitstrainings nach DVR-Richtlinien versichert"),
     "fremdfahrer": (True, "AKB AAV--0001/06 (09.2026) B.8/C.13.3", "Beitragsnachberechnung; Vertragsstrafe nur bei Vorsatz"),
     "rabattschutz": (False, "Leistungstabelle", S("nicht buchbar", "Baustein", "Baustein")),
     "schutzbrief": (False, "AKB AAV--0001/06 (09.2026)", "kein Schutzbrief im Bedingungswerk; ADAC-Mitgliedschaft separat"),
     "innovationsklausel": (True, "AKB AAV--0001/06 (09.2026) C.3", "Update-Garantie: Verbesserungen neuer Bedingungen gelten im Schadenfall automatisch"),
     "besserstellung": (False, "AKB AAV--0001/06 (09.2026)", NG),
     "ersatzfahrzeug": (False, "AKB AAV--0001/06 (09.2026) A.2.1.6.1 (4)", "nur Zulassungs-/Verwaltungskosten bis 200 €, kein Mietwagen"),
     "transparenz_ein_werk": (True, None, "je Tarif ein vollständiges Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Leistungstabellen auf adac.de"),
     "transparenz_verstaendlich": ("gut", None, "mit Erläuterungen je Leistung"),
    }

HUKK_SRC = dict(url="https://www.vpv.de/media/content/produkte/dokumente/wohnen-und-kfz/kfz/huk-kfz-broschuere-ma1vpv-0825.pdf",
                dokument="HUK-COBURG Autoversicherung Broschüre MA1VPV 08.25 (Classic, Kasko PLUS, Kasko SELECT) und AKB mit Kundeninformation Stand 01.01.2027 (huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_kfz.pdf)", stand="2027-01", abgerufen="2026-12-16")
def hukk(p):
    L = lambda a, b: b if p else a
    return {
     "grobe_fahrlaessigkeit": (True, "Broschüre", "Verzicht \"in den meisten Fällen\", Ausnahmen offen?"),
     "tierkollision": (True, "Broschüre", "Tierart nicht angegeben?"),
     "elementar_erweitert": (True, "Broschüre", "u. a. Lawinen?"),
     "kurzschluss_folge": (True, "Broschüre", None),
     "akku_allgefahren": (True, "Broschüre", "Vollkasko bis 20.000 €, ohne Altersabzug"),
     "ladekabel_wallbox": (True, "Broschüre", "Wallbox bis 5.000 €, Ladekabel Diebstahl"),
     "schluesselverlust": (False, "AKB 01.01.2027 A.2.5", "Schlossaustausch nur nach Raub oder Einbruchdiebstahl der Schlüssel"),
     "gap": (True, "AKB 01.01.2027 A.2.6", "GAP-Deckung bei Leasing oder Finanzierung in der Vollkasko"),
     "mallorca": (True, "Broschüre", None),
     "auslandsschadenschutz": (False, "Broschüre", "Baustein"),
     "eigenschaden": (p, "Broschüre", L(None, "Kasko PLUS bis 100.000 €/Jahr")),
     "fahrerschutz": (False, "Broschüre", "Baustein"),
     "deckungssumme": (100, "Broschüre", "Personenschäden max. 15 Mio. €"),
     "neuwert": (L(24, 36), "Broschüre", None),
     "kaufpreis": (L(0, 36), "Broschüre", L("nur mit Kasko PLUS", None)),
     "marder": (U, "AKB 01.01.2027 A.2.2.5", "Tierbiss inkl. Folgeschäden ohne Grenze; im Basis-Tarif ausgeschlossen"),
     "zubehoer": (U, "AKB 01.01.2027 A.2.1.1/A.2.1.2", "Fahrzeugteile und benanntes Zubehör ohne Wertgrenze"),
     "werkstattfrei": (True, "Broschüre", "Werkstattbindung nur bei Kasko SELECT"),
     "abschlepp_verzicht": (False, "AKB 01.01.2027 A.2.6", "nur bei Beschädigung des Fahrzeugs oder Akkus"),
     "fahrsicherheitstraining": (True, "AKB 01.01.2027 A.2.9", "ausgeschlossen nur Rennen und Veranstaltungen mit Wettbewerbscharakter?"),
     "fremdfahrer": (True, "AKB 01.01.2027 K", "nur Beitragsnachberechnung, keine Leistungskürzung, keine Vertragsstrafe"),
     "rabattschutz": (False, "Broschüre", "Baustein ab SF 4"),
     "schutzbrief": (False, "Broschüre", "Baustein"),
     "innovationsklausel": (False, "AKB 01.01.2027", NG),
     "besserstellung": (False, "AKB 01.01.2027", NG),
     "ersatzfahrzeug": (False, "AKB 01.01.2027 A.2.9", "Kosten für Ersatzfahrzeug ausdrücklich nicht ersetzt"),
     "transparenz_ein_werk": (True, None, "AKB mit Kasko PLUS Baustein (A.8) in einem Werk"),
     "transparenz_uebersicht": (False, None, "keine Tarifmatrix"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

HMK_SRC = dict(url="https://www.hansemerkur.de/kfz-versicherung",
                dokument="HanseMerkur Kfz-Versicherung Drive Smart/Easy/Best: Leistungstabelle auf hansemerkur.de und Kundeninformation Drive Pkw August 2026 je Tarif (AK 010/011/012, hansemerkur.de/resource/blob/35658…/ak-010-kundeninformation-drive-smart-data.pdf)", stand="2026-08", abgerufen="2026-12-16")
def hmk(st):
    s_, e = st == "smart", st == "easy"
    S = lambda x, y, z: x if s_ else (y if e else z)
    return {
     "grobe_fahrlaessigkeit": (True, "Leistungstabelle", None),
     "tierkollision": (True, "Leistungstabelle", "Tiere aller Art"),
     "elementar_erweitert": (True, "Kundeninformation Drive 08.2026 § 2", "Lawinen, Erdbeben, Erdsenkung, Erdrutsch, Vulkanausbruch"),
     "kurzschluss_folge": (True, "Leistungstabelle", S("bis 5.000 €", "bis 20.000 €", "unbegrenzt")),
     "akku_allgefahren": (not s_, "Leistungstabelle", S(None, "bis 10.000 €", None)),
     "ladekabel_wallbox": (True, "Leistungstabelle", S("nur Ladekabel", "inkl. Wallbox", "inkl. Wallbox und mobilem Ladegerät")),
     "schluesselverlust": (not s_, "Leistungstabelle", S(None, "Austausch/Umcodierung", "Austausch/Umcodierung")),
     "gap": (not s_, "Leistungstabelle", None),
     "mallorca": (True, "Leistungstabelle", None),
     "auslandsschadenschutz": (False, "Kundeninformation Drive 08.2026 § 1", "Ausland-Schadenschutz als Baustein, nur wenn vereinbart"),
     "eigenschaden": (True, "Leistungstabelle", S("bis 50.000 €", "bis 100.000 €", "bis 100.000 €")),
     "fahrerschutz": (False, "Kundeninformation Drive 08.2026 § 1", "Fahrerschutz als Baustein, nur wenn vereinbart"),
     "deckungssumme": (100, "Leistungstabelle", None),
     "neuwert": (S(12, 24, 36), "Leistungstabelle", None),
     "kaufpreis": (S(6, 24, 36), "Leistungstabelle", None),
     "marder": (S(5000, 20000, U), "Leistungstabelle", "inkl. Folgeschäden"),
     "zubehoer": (S(5000, U, U), "Leistungstabelle", S(None, "bis Neuwert", "bis Neuwert")),
     "werkstattfrei": (not s_, "Kundeninformation Drive 08.2026 § 1", "Werkstattbindung bei Kasko verpflichtend" if s_ else "freie Werkstattwahl, Werkstattbonus wählbar"),
     "abschlepp_verzicht": (False, "Kundeninformation Drive 08.2026", "nur bei Beschädigung des Fahrzeugs"),
     "fahrsicherheitstraining": (True, "Kundeninformation Drive 08.2026", "Fahrsicherheitstrainings ausdrücklich versichert, Rennstrecken sonst ausgeschlossen"),
     "fremdfahrer": (True, "Kundeninformation Drive 08.2026 Beitragsmerkmale (8)/(9)", "Beitragsnachberechnung; Vertragsstrafe nur bei Vorsatz"),
     "rabattschutz": (False, "Kundeninformation Drive 08.2026 § 1", "Rabattschutz als Baustein, nur wenn vereinbart"),
     "schutzbrief": (False, "Kundeninformation Drive 08.2026 § 1", "Schutzbrief als Baustein, nur wenn vereinbart"),
     "innovationsklausel": (False, "Kundeninformation Drive 08.2026", NG),
     "besserstellung": (False, "Kundeninformation Drive 08.2026", NG),
     "ersatzfahrzeug": (False, "Kundeninformation Drive 08.2026", "Mietfahrzeugkosten nicht ersetzt; nur Überführung/Zulassung"),
     "transparenz_ein_werk": (True, None, "je Tarif eine vollständige Kundeninformation"),
     "transparenz_uebersicht": (True, None, "ausführliche Leistungstabelle auf hansemerkur.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

COS_SRC = dict(url="https://www.cosmosdirekt.de/autoversicherung/",
               dokument="CosmosDirekt Autoversicherung Basis/Comfort: Leistungstabelle auf cosmosdirekt.de; AKB VWK 844 (09.26, cosmosdirekt.de/resource/blob/753182/…/VWK_844_KFZ_Bedingungen_AKB_0926.pdf)", stand="2026", abgerufen="2026-12-16")
def cos(c):
    L = lambda a, b: b if c else a
    return {
     "grobe_fahrlaessigkeit": (True, "Leistungstabelle", "nicht bei Alkohol/Drogen"),
     "tierkollision": (True, "Leistungstabelle", "Tiere aller Art"),
     "elementar_erweitert": (c, "Leistungstabelle", L(None, "Dachlawinen, Erdbeben, Vulkanausbruch")),
     "kurzschluss_folge": (True, "Leistungstabelle", "Kabelschäden inkl. Folgeschäden"),
     "akku_allgefahren": (True, "Leistungstabelle", "Rundum-Schutz für den Antriebs-Akku"),
     "ladekabel_wallbox": (True, "AKB VWK 844 (09.26) A.2.1.2", "Ladekabel, fest installierte Ladestation/Wallbox und Induktionsladeplatte mitversichert"),
     "schluesselverlust": (True, "Leistungstabelle", "Entwendung der Fahrzeugschlüssel"),
     "gap": (c, "Leistungstabelle", None),
     "mallorca": (True, "Leistungstabelle", None),
     "auslandsschadenschutz": (True, "AKB VWK 844 (09.26) A.6", "Auslandsschadenschutz-Versicherung im Bedingungswerk, ohne Vereinbarungsvorbehalt"),
     "eigenschaden": (c, "Leistungstabelle", None),
     "fahrerschutz": (False, "Leistungstabelle", "Baustein"),
     "deckungssumme": (100, "Leistungstabelle", "Personenschäden max. 15 Mio. €"),
     "neuwert": (L(12, 24), "Leistungstabelle", None),
     "kaufpreis": (L(12, 24), "Leistungstabelle", None),
     "marder": (L(5000, U), "Leistungstabelle", L("Folgeschäden bis 5.000 €", "Folgeschäden unbegrenzt")),
     "zubehoer": (U, "Leistungstabelle", "Sonderausstattung bis Wiederbeschaffungswert"),
     "werkstattfrei": (True, "AKB VWK 844 (09.26) A.2.7", "Werkstattbindung nur wenn vereinbart (A.2.8)"),
     "abschlepp_verzicht": (False, "AKB VWK 844 (09.26) A.2.7.2", "nur bei Beschädigung, innerhalb der Obergrenze"),
     "fahrsicherheitstraining": (True, "AKB VWK 844 (09.26) A.2.9", "ausgeschlossen nur Veranstaltungen, bei denen es auf Höchstgeschwindigkeit ankommt"),
     "fremdfahrer": (True, "AKB VWK 844 (09.26) K.4.3/K.4.4", "Beitragsnachberechnung, keine Leistungskürzung; Vertragsstrafe nur bei Vorsatz"),
     "rabattschutz": (False, "Leistungstabelle", "Baustein"),
     "schutzbrief": (False, "Leistungstabelle", "Baustein"),
     "innovationsklausel": (False, "AKB VWK 844 (09.26) ", NG),
     "besserstellung": (False, "AKB VWK 844 (09.26) ", NG),
     "ersatzfahrzeug": (False, "AKB VWK 844 (09.26) ", "kein Mietwagen nach Kaskoschaden geregelt"),
     "transparenz_ein_werk": (True, None, "AKB mit Basis- und Comfort-Schutz in einem Werk"),
     "transparenz_uebersicht": (True, None, "Leistungstabelle auf cosmosdirekt.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }
WGVK_SRC = dict(url="https://www.wgv.de/auto-mobilitaet/fahrzeuge/autoversicherung/",
                dokument="WGV Kfz-Versicherung BASIS/OPTIMAL: Leistungsvergleich auf wgv.de (Prospekt 4000-9101.0526) und AKB 05.2026 (wgv.de/docs/vertragsunterlagen/kfz.pdf)", stand="2026-05", abgerufen="2026-12-16")
def wgvk(o):
    L = lambda a, b: b if o else a
    return {
     "grobe_fahrlaessigkeit": (True, "Leistungsvergleich", "weitgehender Verzicht auf die Einrede der groben Fahrlässigkeit"),
     "tierkollision": (o, "Leistungsvergleich", L("nur Haarwild nach Bundesjagdgesetz", "Wildschaden alle Tiere")),
     "elementar_erweitert": (o, "Leistungsvergleich", L(None, "Lawinen, Muren, Erdsenkung, Erdbeben, Vulkanausbruch")),
     "kurzschluss_folge": (True, "Leistungsvergleich", L("Verkabelung inkl. Folgeschäden bis 3.000 €", "Verkabelung inkl. Folgeschäden")),
     "akku_allgefahren": (o, "Leistungsvergleich", "Allgefahrenversicherung für den Akku" if o else None),
     "ladekabel_wallbox": (True, "Leistungsvergleich", "Wandladestation, Ladegerät, -kabel, Induktionsladeplatte, Ladekarte"),
     "schluesselverlust": (o, "Leistungsvergleich", L(None, "Schlösseraustausch nach Entwendung der Schlüssel")),
     "gap": (o, "Leistungsvergleich", None),
     "mallorca": (o, "Leistungsvergleich", None),
     "auslandsschadenschutz": (False, "AKB 05.2026", NG),
     "eigenschaden": (o, "Leistungsvergleich", None),
     "fahrerschutz": (False, "Leistungsvergleich", "nur als Zusatzbaustein"),
     "deckungssumme": (100, "Produktseite wgv.de", "15 Mio. € je geschädigter Person"),
     "neuwert": (L(6, 24), "Leistungsvergleich", None),
     "kaufpreis": (L(0, 24), "Leistungsvergleich", None),
     "marder": (L(0, U), "Leistungsvergleich", L("Tierbiss nicht versichert", "Tierbiss inkl. Folgeschäden, keine Grenze genannt?")),
     "zubehoer": (U, "AKB 05.2026 A.2.1.2.2", "bei Pkw ohne Beitragszuschlag bis zum Neuwert"),
     "werkstattfrei": (True, "Leistungsvergleich", "Werkstattbindung nur bei Kasko SELECT (wählbar)"),
     "abschlepp_verzicht": (False, "AKB 05.2026 A.2.5.2.2", "Abschleppen nur bei Fahrzeugschaden, begrenzt"),
     "fahrsicherheitstraining": (True, "AKB 05.2026 A.3.8.2", "ausgeschlossen nur Veranstaltungen, bei denen es auf Höchstgeschwindigkeit ankommt"),
     "fremdfahrer": (True, "AKB 05.2026 K.4.3/K.4.4", "nur Beitragsnachberechnung, keine Leistungskürzung; Vertragsstrafe nur bei Vorsatz"),
     "rabattschutz": (False, "Leistungsvergleich", "Baustein"),
     "schutzbrief": (False, "Leistungsvergleich", "Schutzbrief möglich (Baustein)"),
     "innovationsklausel": (False, "AKB 05.2026", NG),
     "besserstellung": (False, "AKB 05.2026", NG),
     "ersatzfahrzeug": (False, "AKB 05.2026 A.2.5.1.6 a", L("nicht versichert", "kein Mietwagen; nur Überführungs-/Zulassungskosten bis 500 €")),
     "transparenz_ein_werk": (True, None, "AKB mit allen Tarifvarianten in einem Werk"),
     "transparenz_uebersicht": (True, None, "Leistungsvergleich BASIS/OPTIMAL auf wgv.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }
WUEK_SRC = dict(url="https://www.wuerttembergische.de/mobilitaet/kfz-versicherung/",
                dokument="Württembergische Kfz-Versicherung KompaktSchutz/PremiumSchutz: Leistungstabelle auf wuerttembergische.de und AKB Pkw gültig ab 01.06.2025 (wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/kraftfahrt/Allgemeine-Bedingungen-Kfz-Versicherung-Pkw.pdf)", stand="2025-06", abgerufen="2026-12-16")
def wuek(p):
    L = lambda a, b: b if p else a
    return {
     "grobe_fahrlaessigkeit": (True, "Leistungstabelle", "Verzicht auf den Einwand grober Fahrlässigkeit (Ausnahmen u. a. Alkohol/Drogen)"),
     "tierkollision": (True, "Leistungstabelle", "Zusammenstoß mit Tieren aller Art"),
     "elementar_erweitert": (True, "AKB Pkw 06.2025 A.2 1.3 (3)", "Lawine, Erdrutsch, Erdbeben, Vulkanausbruch"),
     "kurzschluss_folge": (True, "Leistungstabelle", L("Folgeschäden an Aggregaten bis 5.000 €", "inkl. Folgeschäden")),
     "akku_allgefahren": (p, "Leistungstabelle", None),
     "ladekabel_wallbox": (True, "AKB Pkw 06.2025 A.2 1.3 (9)", "Ladekabel; Wallbox bis 3.000 €"),
     "schluesselverlust": (False, "AKB Pkw 06.2025 A.2 1.3 (6)", "Schlossaustausch nur nach Einbruchdiebstahl oder Raub der Schlüssel"),
     "gap": (p, "Leistungstabelle", None),
     "mallorca": (True, "Leistungstabelle", None),
     "auslandsschadenschutz": (p, "Leistungstabelle", None),
     "eigenschaden": (p, "Leistungstabelle", L(None, "bis 100.000 € inkl. Gebäudeschäden")),
     "fahrerschutz": (False, "AKB Pkw 06.2025 A.4", "Fahrer-Schutz als Baustein"),
     "deckungssumme": (100, "Leistungstabelle", "100 Mio. € pauschal, 15 Mio. € je geschädigte Person"),
     "neuwert": (L(12, 24), "Leistungstabelle", "Verlängerung auf 48 Monate nur per Zusatzbaustein"),
     "kaufpreis": (L(12, 24), "Leistungstabelle", "Neu- und Kaufpreisentschädigung nach Totalschaden"),
     "marder": (L(5000, U), "Leistungstabelle", L("Tierbiss-Folgeschäden bis 5.000 €", "Tierbiss inkl. Folgeschäden ohne Grenze?")),
     "zubehoer": (O, None, "nur mobile Navigationsgeräte bis 300 € genannt"),
     "werkstattfrei": (True, "AKB Pkw 06.2025 A.2 1.6", "keine Werkstattbindung"),
     "abschlepp_verzicht": (False, "AKB Pkw 06.2025 A.2 1.6.1 (5)/1.6.2 (3)", "nur nach Totalschaden oder Beschädigung, innerhalb der Grenzen"),
     "fahrsicherheitstraining": (True, "AKB Pkw 06.2025 A.2 3.2 (3)", "anerkannte Fahrsicherheitstrainings vom Rennstrecken-Ausschluss ausgenommen"),
     "fremdfahrer": (O, None, "nicht angegeben"),
     "rabattschutz": (False, "AKB Pkw 06.2025", "Rabatt-Schutz optional"),
     "schutzbrief": (False, "AKB Pkw 06.2025 A.3", "Schutzbrief als Baustein"),
     "innovationsklausel": (True, "AKB Pkw 06.2025", "Update-Garantie: verbesserte Leistungen gelten automatisch"),
     "besserstellung": (False, "AKB Pkw 06.2025", NG + "?"),
     "ersatzfahrzeug": (False, "AKB Pkw 06.2025 A.2 3.1", "Mietwagenkosten in der Kasko ausgeschlossen; nur über Schutzbrief"),
     "transparenz_ein_werk": (True, None, "Kompakt- und PremiumSchutz samt Bausteinen in einem Werk"),
     "transparenz_uebersicht": (True, None, "Leistungstabelle KompaktSchutz/PremiumSchutz auf wuerttembergische.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }
LVMK_SRC = dict(url="https://www.lvm.de/dam/jcr:7ab82ff3-4f1f-45f8-a27b-38e37011a494/041-kfz-w4141.75e2b068f13384de49ef5e98c1942463.pdf",
                dokument="LVM Kraftfahrtversicherung, Broschüre W 4141 (11/2026) und AKB K 050 (04/2025, lvm.de/dam/jcr:1608ac2b-…/041-kfz-vertrgsgrundenlagen-k050.pdf)", stand="2026-11", abgerufen="2026-12-16")
def lvmk(p):
    L = lambda a, b: b if p else a
    return {
     "grobe_fahrlaessigkeit": (True, "W 4141 Kasko", "außer bei Diebstahl oder Alkohol"),
     "tierkollision": (True, "W 4141 Teilkasko", "Tiere aller Art"),
     "elementar_erweitert": (True, "W 4141 Teilkasko", "Lawinen, Dachlawinen, Muren"),
     "kurzschluss_folge": (True, "W 4141 Teilkasko", "Verkabelung unbegrenzt, Folgeschäden bis 10.000 € (E-Auto 20.000 €)"),
     "akku_allgefahren": (True, "W 4141 E-Auto", "Vollkasko für E-Autos, außer Alterung/Materialfehler"),
     "ladekabel_wallbox": (True, "W 4141 E-Auto", "Ladekabel mitversichert, Wallbox bis 3.000 €"),
     "schluesselverlust": (False, "AKB K 050 A.2.5.1.5", "Schlossaustausch nur nach Einbruchdiebstahl oder Raub der Schlüssel, nicht bei Verlust"),
     "gap": (True, "W 4141 Vollkasko", "Ergänzungskasko für Leasing/Finanzierung"),
     "mallorca": (p, "W 4141 AutoPlus", None if p else "nur mit AutoPlus"),
     "auslandsschadenschutz": (False, "W 4141", "Baustein AuslandPlus"),
     "eigenschaden": (p, "W 4141 AutoPlus", L("nur mit AutoPlus", "bis 100.000 €, 500 € SB")),
     "fahrerschutz": (False, "W 4141", "Baustein FahrerKasko"),
     "deckungssumme": (100, "W 4141", "100 Mio. €, Personenschäden 15 Mio. € je Person"),
     "neuwert": (36, "W 4141 Kasko", "Neupreiserstattung bei Totalschaden/Diebstahl, Ersterwerber"),
     "kaufpreis": (24, "W 4141 Vollkasko", "Kaufwertentschädigung"),
     "marder": (10000, "W 4141 Teilkasko", "Tierbiss unbegrenzt, Folgeschäden bis 10.000 € (E-Auto 20.000 €)"),
     "zubehoer": (999999999, "AKB K 050 A.2.1.2.1", "Zubehör meist ohne Betragsgrenze; Teile bis 15.000 € Gesamtneuwert"),
     "werkstattfrei": (True, "W 4141", "keine Werkstattbindung genannt?"),
     "abschlepp_verzicht": (False, "AKB K 050 A.2.5.3.2", "in der Kasko nur bei Fahrzeugschaden; Panne nur über Schutzbrief"),
     "fahrsicherheitstraining": (True, "AKB K 050 A.2.8.2", "Fahrsicherheitstrainings nach DVR-Richtlinien versichert, Rennstrecke nicht"),
     "fremdfahrer": (True, "AKB K 050 K.4.3/K.4.4", "nur Beitragsnachberechnung, keine Leistungskürzung; Vertragsstrafe nur bei Vorsatz"),
     "rabattschutz": (False, "W 4141", "Baustein RabattSchutz"),
     "schutzbrief": (p, "W 4141 AutoPlus", None if p else "nur mit AutoPlus"),
     "innovationsklausel": (True, "W 4141", "LVM-Update-Garantie"),
     "besserstellung": (False, "AKB K 050", NG),
     "ersatzfahrzeug": (p, "W 4141", L("nur über SchadenService-Werkstatt?", "Mietwagen im Schutzbrief")),
     "transparenz_ein_werk": (True, None, "AKB K 050 mit Tarifanhängen in einem Werk"),
     "transparenz_uebersicht": (True, None, "Broschüre W 4141 mit Leistungsübersicht"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }
VERK_SRC = dict(url="https://www.verti.de/autoversicherung/",
                dokument="Verti Autoversicherung Basis/Klassik/Premium: Leistungstabelle auf verti.de und AKB-PKW Stand 09.2024 (verti.de/info/legal/akb_auto.pdf)", stand="2024-09", abgerufen="2026-12-16")
def verk(st):
    b, k = st == "basis", st == "klassik"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "grobe_fahrlaessigkeit": (not b, "Leistungstabelle", None),
     "tierkollision": (not b, "Leistungstabelle", S("nur Haarwild", "Tiere aller Art", "Tiere aller Art")),
     "elementar_erweitert": (True, "Leistungstabelle", "Lawinen"),
     "kurzschluss_folge": (not b, "Leistungstabelle", None),
     "akku_allgefahren": (not b, "AKB-PKW 09.2024 C.5", "nur mit Vollkasko, nicht im Basis-Tarif"),
     "ladekabel_wallbox": (not b, "AKB-PKW 09.2024 C.1.1 e/C.2.2 a", "Basis nur Ladekabel-Diebstahl, keine Wallbox" if b else "Wallbox und Ladekabel"),
     "schluesselverlust": (S(False, False, True), "Leistungstabelle", "Schlossänderungskosten bei Entwendung" if not (b or k) else None),
     "gap": (True, "AKB-PKW 09.2024 C.3.2", "in Verbindung mit Vollkasko"),
     "mallorca": (not b, "Leistungstabelle", None),
     "auslandsschadenschutz": (not (b or k), "AKB-PKW 09.2024 B.6", "nur Premium"),
     "eigenschaden": (S(False, False, True), "Leistungstabelle", None),
     "fahrerschutz": (False, "AKB-PKW 09.2024 E.2", "eigene Kfz-Unfallversicherung, nur wenn vereinbart"),
     "deckungssumme": (100, "Leistungstabelle", "100 Mio. € pauschal, Personenschäden 15 Mio. €"),
     "neuwert": (S(12, 18, 36), "Leistungstabelle", None),
     "kaufpreis": (S(0, 18, 36), "Leistungstabelle", None),
     "marder": (S(0, 10000, 25000), "Leistungstabelle", "Folgeschäden nach Tierbiss"),
     "zubehoer": (S(1000, U, U), "Leistungstabelle", "fest verbaute Fahrzeugteile"),
     "werkstattfrei": (True, "AKB-PKW 09.2024 C.1.8", "Werkstattbindung nur bei Kasko Clever"),
     "abschlepp_verzicht": (False, "AKB-PKW 09.2024 C.1.9 b", "nur bei Beschädigung, auf Kasko-Obergrenze angerechnet"),
     "fahrsicherheitstraining": (False, "AKB-PKW 09.2024 A.2.6", "Fahrten auf Rennstrecken ausgeschlossen, Fahrsicherheitstraining nicht genannt"),
     "fremdfahrer": (False, "AKB-PKW 09.2024 A.3.1/A.3.2", "Kasko-Selbstbeteiligung 2.500 € bei unbenanntem Fahrer unter 24, Kürzung möglich"),
     "rabattschutz": (False, "AKB-PKW 09.2024", "nicht enthalten?"),
     "schutzbrief": (False, "AKB-PKW 09.2024 D", "Schutzbrief nur wenn vereinbart"),
     "innovationsklausel": (True, "AKB-PKW 09.2024 I.1", "Update-Garantie"),
     "besserstellung": (False, "AKB-PKW 09.2024", NG + "?"),
     "ersatzfahrzeug": (S(False, False, True), "Leistungstabelle", "Leihwagen nach Unfall" if not (b or k) else None),
     "transparenz_ein_werk": (True, None, "alle Produktlinien in einem Werk"),
     "transparenz_uebersicht": (True, None, "Leistungstabelle Basis/Klassik/Premium auf verti.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }
DAK_SRC = dict(url="https://www.da-direkt.de/autoversicherung/",
               dokument="DA Direkt Autoversicherung Basis/Komfort/Komfort Plus: Tariftabelle auf da-direkt.de und Kraftfahrt-Versicherungsbedingungen Stand 01.09.2026 (da-direkt.de, da-direkt-kraftfahrt-versicherungsbedingungen.pdf)", stand="2026-09", abgerufen="2026-12-16")
def dak(st):
    b, kp = st == "basis", st == "komfortplus"
    k = not b
    return {
     "grobe_fahrlaessigkeit": (True, "Tariftabelle", None),
     "tierkollision": (True, "Tariftabelle", "Zusammenstoß mit Tieren (Umfang nicht genannt)?"),
     "elementar_erweitert": (k, "Tariftabelle", "Schnee-/Dachlawinen, Erdrutsch, Erdbeben, Erdsenkung, Vulkanausbruch" if k else None),
     "kurzschluss_folge": (True, "AKB 01.09.2026 A.2.2.6", "Verkabelung inkl. Folgeschäden an Aggregaten bis 20.000 €"),
     "akku_allgefahren": (False, "AKB 01.09.2026 A.2.2", "nur Zustandsdiagnostik, Ausbau und Entsorgung des Akkus, keine Allgefahrendeckung"),
     "ladekabel_wallbox": (True, "AKB 01.09.2026 A.2.1", "Wallbox bis 3.000 €, mobiles Ladegerät mitversichert"),
     "schluesselverlust": (False, "AKB 01.09.2026 A.2.18", "nur nach Einbruchdiebstahl oder Raub der Schlüssel; Basis gar nicht"),
     "gap": (k, "Tariftabelle", None),
     "mallorca": (True, "Tariftabelle", None),
     "auslandsschadenschutz": (False, "AKB 01.09.2026", NG),
     "eigenschaden": (k, "AKB 01.09.2026 A.1", "im Tarif Basis kein Schutz bei Eigenschäden" if b else "Eigenschäden mitversichert"),
     "fahrerschutz": (kp, "Tariftabelle", None),
     "deckungssumme": (100, "Tariftabelle", "100 Mio. € pauschal"),
     "neuwert": (24 if k else 0, "Tariftabelle", "Neupreis innerhalb 24 Monaten nach Erstzulassung" if k else None),
     "kaufpreis": (24 if k else 0, "Tariftabelle", "Kaufpreis innerhalb 24 Monaten nach Zulassung" if k else None),
     "marder": (20000 if k else 0, "Tariftabelle", "Tierbiss inkl. Folgeschäden bis 20.000 €" if k else "Tierbiss nicht versichert"),
     "zubehoer": (O, None, "nicht angegeben"),
     "werkstattfrei": (kp, "Tariftabelle", "freie Werkstattwahl in Komfort Plus?" if kp else "Werkstattbindung Standard, abwählbar gegen Mehrbeitrag"),
     "abschlepp_verzicht": (False, "AKB 01.09.2026 A.2.6.3", "nur bei Beschädigung des Fahrzeugs"),
     "fahrsicherheitstraining": (False, "AKB 01.09.2026 A.2.16", "Fahrten auf abgesperrten Strecken und Rennstreckentrainings ausgeschlossen"),
     "fremdfahrer": (True, "AKB 01.09.2026 K.4.3", "nur Beitragsnachberechnung, keine Vertragsstrafe"),
     "rabattschutz": (False, "AKB 01.09.2026 I.5.4", "Rabattschutz nur wenn vereinbart?"),
     "schutzbrief": (False, "AKB 01.09.2026 A.5", "Schutzbriefversicherung nur wenn vereinbart?"),
     "innovationsklausel": (False, "AKB 01.09.2026", NG),
     "besserstellung": (False, "AKB 01.09.2026", NG),
     "ersatzfahrzeug": (False, "AKB 01.09.2026 A.2.19", "Mietwagen nur mit Leistungs-Extra Ersatzwagen"),
     "transparenz_ein_werk": (True, None, "alle Tarife in einem Bedingungswerk"),
     "transparenz_uebersicht": (True, None, "Tariftabelle auf da-direkt.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

TARIFE = [
 T(id="arcd-kfz-basis", gesellschaft="signal-iduna-allgemeine", anbieter="ARCD (SIGNAL IDUNA)", produkt="Kfz-Versicherung", tarif="Basis", stufe="basis", quelle=ARCD_SRC, k=arcd(False)),
 T(id="arcd-kfz-premium", gesellschaft="signal-iduna-allgemeine", anbieter="ARCD (SIGNAL IDUNA)", produkt="Kfz-Versicherung", tarif="Premium", stufe="premium", quelle=ARCD_SRC, k=arcd(True)),
 T(id="vgh-kfz-basis", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Kfz-Versicherung", tarif="Basis", stufe="basis", quelle=VGHK_SRC, k=vghk("basis")),
 T(id="vgh-kfz-komfort", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Kfz-Versicherung", tarif="Komfort", stufe="komfort", quelle=VGHK_SRC, k=vghk("komfort")),
 T(id="vgh-kfz-premium", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="Kfz-Versicherung", tarif="Premium", stufe="premium", quelle=VGHK_SRC, k=vghk("premium")),
 T(id="ruv-kfz-classic", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="KfzPolice", tarif="classic", stufe="basis", quelle=RUVK_SRC, k=ruvk("classic")),
 T(id="ruv-kfz-comfort", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="KfzPolice", tarif="comfort", stufe="komfort", quelle=RUVK_SRC, k=ruvk("comfort")),
 T(id="ruv-kfz-premium", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="KfzPolice", tarif="premium", stufe="premium", quelle=RUVK_SRC, k=ruvk("premium")),
 T(id="adac-kfz-basis", gesellschaft="adac-autoversicherung", anbieter="ADAC", produkt="Autoversicherung", tarif="Basis", stufe="basis", quelle=ADACK_SRC, k=adack("basis")),
 T(id="adac-kfz-komfort", gesellschaft="adac-autoversicherung", anbieter="ADAC", produkt="Autoversicherung", tarif="Komfort", stufe="komfort", quelle=ADACK_SRC, k=adack("komfort")),
 T(id="adac-kfz-premium", gesellschaft="adac-autoversicherung", anbieter="ADAC", produkt="Autoversicherung", tarif="Premium", stufe="premium", quelle=ADACK_SRC, k=adack("premium")),
 T(id="huk-kfz-classic", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Autoversicherung", tarif="Classic", stufe="komfort", quelle=HUKK_SRC, k=hukk(False)),
 T(id="huk-kfz-kasko-plus", gesellschaft="huk-coburg-allgemeine-versicherung", anbieter="HUK-COBURG", produkt="Autoversicherung", tarif="Classic mit Kasko PLUS", stufe="premium", quelle=HUKK_SRC, k=hukk(True)),
 T(id="hansemerkur-kfz-smart", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Kfz-Versicherung", tarif="Drive Smart", stufe="basis", quelle=HMK_SRC, k=hmk("smart")),
 T(id="hansemerkur-kfz-easy", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Kfz-Versicherung", tarif="Drive Easy", stufe="komfort", quelle=HMK_SRC, k=hmk("easy")),
 T(id="hansemerkur-kfz-best", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Kfz-Versicherung", tarif="Drive Best", stufe="premium", quelle=HMK_SRC, k=hmk("best")),
 T(id="cosmosdirekt-kfz-basis", gesellschaft="cosmos-versicherung", anbieter="CosmosDirekt", produkt="Autoversicherung", tarif="Basis", stufe="basis", quelle=COS_SRC, k=cos(False)),
 T(id="cosmosdirekt-kfz-comfort", gesellschaft="cosmos-versicherung", anbieter="CosmosDirekt", produkt="Autoversicherung", tarif="Comfort", stufe="premium", quelle=COS_SRC, k=cos(True)),
 T(id="wgv-kfz-basis", gesellschaft="wurttembergische-gemeinde-versicherung-wgv", anbieter="WGV", produkt="Kfz-Versicherung", tarif="BASIS", stufe="basis", quelle=WGVK_SRC, k=wgvk(False)),
 T(id="wgv-kfz-optimal", gesellschaft="wurttembergische-gemeinde-versicherung-wgv", anbieter="WGV", produkt="Kfz-Versicherung", tarif="OPTIMAL", stufe="premium", quelle=WGVK_SRC, k=wgvk(True)),
 T(id="wuerttembergische-kfz-kompakt", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Kfz-Versicherung", tarif="KompaktSchutz", stufe="basis", quelle=WUEK_SRC, k=wuek(False)),
 T(id="wuerttembergische-kfz-premium", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Kfz-Versicherung", tarif="PremiumSchutz", stufe="premium", quelle=WUEK_SRC, k=wuek(True)),
 T(id="lvm-kfz", gesellschaft="lvm-sach", anbieter="LVM", produkt="Kfz-Versicherung", tarif="Kasko", stufe="basis", quelle=LVMK_SRC, k=lvmk(False)),
 T(id="lvm-kfz-autoplus", gesellschaft="lvm-sach", anbieter="LVM", produkt="Kfz-Versicherung", tarif="Kasko mit AutoPlus", stufe="premium", quelle=LVMK_SRC, k=lvmk(True)),
 T(id="verti-kfz-basis", gesellschaft="verti-versicherung", anbieter="Verti", produkt="Autoversicherung", tarif="Basis", stufe="basis", quelle=VERK_SRC, k=verk("basis")),
 T(id="verti-kfz-klassik", gesellschaft="verti-versicherung", anbieter="Verti", produkt="Autoversicherung", tarif="Klassik", stufe="komfort", quelle=VERK_SRC, k=verk("klassik")),
 T(id="verti-kfz-premium", gesellschaft="verti-versicherung", anbieter="Verti", produkt="Autoversicherung", tarif="Premium", stufe="premium", quelle=VERK_SRC, k=verk("premium")),
 T(id="da-direkt-kfz-basis", gesellschaft="da-deutsche-allgemeine-versicherung", anbieter="DA Direkt", produkt="Autoversicherung", tarif="Basis", stufe="basis", quelle=DAK_SRC, k=dak("basis")),
 T(id="da-direkt-kfz-komfort", gesellschaft="da-deutsche-allgemeine-versicherung", anbieter="DA Direkt", produkt="Autoversicherung", tarif="Komfort", stufe="komfort", quelle=DAK_SRC, k=dak("komfort")),
 T(id="da-direkt-kfz-komfortplus", gesellschaft="da-deutsche-allgemeine-versicherung", anbieter="DA Direkt", produkt="Autoversicherung", tarif="Komfort Plus", stufe="premium", quelle=DAK_SRC, k=dak("komfortplus")),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-kfz.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "kfz"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "kfz", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-kfz.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
