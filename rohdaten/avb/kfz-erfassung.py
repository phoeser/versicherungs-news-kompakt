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
                dokument="ARCD Kfz-Versicherung (Risikoträger SIGNAL IDUNA) Tarifvergleich Basis/Premium 4701412 Sep22", stand="2022-10", abgerufen="2026-12-16")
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
                dokument="VGH Leistungsübersicht Kfz M1 0.479 (04.26), gültig ab 01.09.2026", stand="2026-09", abgerufen="2026-12-16")
def vghk(st):
    b, k = st == "basis", st == "komfort"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "grobe_fahrlaessigkeit": (O, None, "nicht angegeben"),
     "tierkollision": (O, None, "Spaltenzuordnung unklar"),
     "elementar_erweitert": (O, None, "Spaltenzuordnung unklar"),
     "kurzschluss_folge": (True, "Leistungsübersicht", S("bis 1.500 €", "bis 10.000 €", "bis 20.000 €")),
     "akku_allgefahren": (False, "Leistungsübersicht", "nur E-Premium?"),
     "ladekabel_wallbox": (False, "Leistungsübersicht", "nur E-Premium?"),
     "schluesselverlust": (O, None, "Spaltenzuordnung unklar"),
     "gap": (O, None, "Spaltenzuordnung unklar"),
     "mallorca": (O, None, "Spaltenzuordnung unklar"),
     "auslandsschadenschutz": (O, None, "nicht angegeben"),
     "eigenschaden": (S(False, False, True), "Leistungsübersicht", S(None, None, "bis 100.000 €")),
     "fahrerschutz": (False, "Leistungsübersicht", "nur auf Wunsch"),
     "deckungssumme": (O, None, "nicht angegeben"),
     "neuwert": (S(3, 18, 36), "Leistungsübersicht", None),
     "kaufpreis": (S(0, 12, 18), "Leistungsübersicht", None),
     "marder": (S(0, 10000, 20000), "Leistungsübersicht", None),
     "zubehoer": (S(5000, 5000, 10000), "Leistungsübersicht", None),
     "werkstattfrei": (True, "Leistungsübersicht", "Werkstattservice nur auf Wunsch?"),
     "abschlepp_verzicht": (O, None, "nicht angegeben"),
     "fahrsicherheitstraining": (O, None, "nicht angegeben"),
     "fremdfahrer": (O, None, "nicht angegeben"),
     "rabattschutz": (False, "Leistungsübersicht", "nur auf Wunsch"),
     "schutzbrief": (False, "Leistungsübersicht", "nur auf Wunsch"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "ersatzfahrzeug": (O, None, "nur Fahrzeugunterstellung 300 € ab Komfort"),
     "transparenz_ein_werk": (O, None, "AKB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Leistungsübersicht Basis bis E-Premium"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

RUVK_SRC = dict(url="https://www.ruv.de/kfz-versicherung/versicherungsvergleich",
                dokument="R+V KfzPolice classic/comfort/premium: Leistungstabelle auf ruv.de", stand="2026", abgerufen="2026-12-16")
def ruvk(st):
    c, k = st == "classic", st == "comfort"
    S = lambda x, y, z: x if c else (y if k else z)
    return {
     "grobe_fahrlaessigkeit": (not c, "Leistungstabelle", None),
     "tierkollision": (not c, "Leistungstabelle", S("nur Haarwild", None, None)),
     "elementar_erweitert": (S(False, False, True), "Leistungstabelle", S(None, None, "Vulkan, Erdbeben, Erdsenkung, Muren")),
     "kurzschluss_folge": (not c, "Leistungstabelle", S(None, "bis 500 €", "bis 3.000 €")),
     "akku_allgefahren": (O, None, "nicht angegeben"),
     "ladekabel_wallbox": (O, None, "nicht angegeben"),
     "schluesselverlust": (S(False, False, True), "Leistungstabelle", None),
     "gap": (O, None, "nicht angegeben"),
     "mallorca": (True, "Leistungstabelle", None),
     "auslandsschadenschutz": (O, None, "nicht angegeben"),
     "eigenschaden": (O, None, "nicht angegeben"),
     "fahrerschutz": (O, None, "nicht angegeben"),
     "deckungssumme": (100, "Leistungstabelle", S("Personenschäden max. 12 Mio. €", "Personenschäden max. 15 Mio. €", "Personenschäden max. 16 Mio. €")),
     "neuwert": (S(0, 12, 30), "Leistungstabelle", None),
     "kaufpreis": (S(0, 12, 24), "Leistungstabelle", None),
     "marder": (S(0, 3000, 5000), "Leistungstabelle", S(None, None, "unmittelbare Schäden unbegrenzt, Folgeschäden bis 5.000 €")),
     "zubehoer": (O, None, "nicht angegeben"),
     "werkstattfrei": (O, None, "nicht angegeben"),
     "abschlepp_verzicht": (O, None, "nicht angegeben"),
     "fahrsicherheitstraining": (O, None, "nicht angegeben"),
     "fremdfahrer": (O, None, "nicht angegeben"),
     "rabattschutz": (O, None, "nicht angegeben"),
     "schutzbrief": (O, None, "nicht angegeben"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "ersatzfahrzeug": (S(False, False, True), "Leistungstabelle", S(None, None, "Mobilitätspauschale")),
     "transparenz_ein_werk": (O, None, "AKB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Leistungstabelle auf ruv.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

ADACK_SRC = dict(url="https://www.adac.de/produkte/versicherungen/autoversicherung/tarife-und-leistungen/",
                dokument="ADAC Autoversicherung Basis/Komfort/Premium: Leistungstabellen auf adac.de", stand="2026", abgerufen="2026-12-16")
def adack(st):
    b, k = st == "basis", st == "komfort"
    S = lambda x, y, z: x if b else (y if k else z)
    return {
     "grobe_fahrlaessigkeit": (True, "Leistungstabelle", None),
     "tierkollision": (True, "Leistungstabelle", "Tiere aller Art"),
     "elementar_erweitert": (True, "Leistungstabelle", "Elementarschäden und Naturkatastrophen?"),
     "kurzschluss_folge": (True, "Leistungstabelle", "zzgl. Folgeschaden"),
     "akku_allgefahren": (not b, "Leistungstabelle", "Elektro-Hybrid-Leistungen?"),
     "ladekabel_wallbox": (O, None, "nicht einzeln angegeben"),
     "schluesselverlust": (True, "Leistungstabelle", "Diebstahl inkl. Schlossaustausch"),
     "gap": (not b, "Leistungstabelle", "Leasing-Differenzdeckung"),
     "mallorca": (True, "Leistungstabelle", None),
     "auslandsschadenschutz": (False, "Leistungstabelle", S("nicht buchbar", "Baustein", "Baustein")),
     "eigenschaden": (not b, "Leistungstabelle", S(None, "bis 100.000 €", "bis 200.000 €")),
     "fahrerschutz": (False, "Leistungstabelle", S("nicht buchbar", "Baustein", "Baustein")),
     "deckungssumme": (100, "Leistungstabelle", "Personenschäden max. 15 Mio. €"),
     "neuwert": (S(12, 24, 36), "Leistungstabelle", "Neu-/Kaufpreisentschädigung"),
     "kaufpreis": (S(12, 24, 36), "Leistungstabelle", None),
     "marder": (O, "Leistungstabelle", "Tierbiss zzgl. Folgeschäden, Summe nicht angegeben"),
     "zubehoer": (O, None, "nicht angegeben"),
     "werkstattfrei": (True, "Leistungstabelle", "Werkstattbonus optional"),
     "abschlepp_verzicht": (O, None, "nicht angegeben"),
     "fahrsicherheitstraining": (O, None, "nicht angegeben"),
     "fremdfahrer": (O, None, "nicht angegeben"),
     "rabattschutz": (False, "Leistungstabelle", S("nicht buchbar", "Baustein", "Baustein")),
     "schutzbrief": (O, None, "nicht angegeben"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "ersatzfahrzeug": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AKB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Leistungstabellen auf adac.de"),
     "transparenz_verstaendlich": ("gut", None, "mit Erläuterungen je Leistung"),
    }

HUKK_SRC = dict(url="https://www.vpv.de/media/content/produkte/dokumente/wohnen-und-kfz/kfz/huk-kfz-broschuere-ma1vpv-0825.pdf",
                dokument="HUK-COBURG Autoversicherung Broschüre MA1VPV 08.25 (Classic, Kasko PLUS, Kasko SELECT)", stand="2025-08", abgerufen="2026-12-16")
def hukk(p):
    L = lambda a, b: b if p else a
    return {
     "grobe_fahrlaessigkeit": (True, "Broschüre", "Verzicht \"in den meisten Fällen\", Ausnahmen offen?"),
     "tierkollision": (True, "Broschüre", "Tierart nicht angegeben?"),
     "elementar_erweitert": (True, "Broschüre", "u. a. Lawinen?"),
     "kurzschluss_folge": (True, "Broschüre", None),
     "akku_allgefahren": (True, "Broschüre", "Vollkasko bis 20.000 €, ohne Altersabzug"),
     "ladekabel_wallbox": (True, "Broschüre", "Wallbox bis 5.000 €, Ladekabel Diebstahl"),
     "schluesselverlust": (O, None, "nicht angegeben"),
     "gap": (O, "Broschüre", "Differenzkasko genannt, Zuordnung offen"),
     "mallorca": (True, "Broschüre", None),
     "auslandsschadenschutz": (False, "Broschüre", "Baustein"),
     "eigenschaden": (p, "Broschüre", L(None, "Kasko PLUS bis 100.000 €/Jahr")),
     "fahrerschutz": (False, "Broschüre", "Baustein"),
     "deckungssumme": (100, "Broschüre", "Personenschäden max. 15 Mio. €"),
     "neuwert": (L(24, 36), "Broschüre", None),
     "kaufpreis": (L(0, 36), "Broschüre", L("nur mit Kasko PLUS", None)),
     "marder": (O, "Broschüre", "Folgeschäden mitversichert, Summe nicht angegeben"),
     "zubehoer": (O, None, "nur Sportgeräte bis 5.000 € angegeben"),
     "werkstattfrei": (True, "Broschüre", "Werkstattbindung nur bei Kasko SELECT"),
     "abschlepp_verzicht": (O, None, "nicht angegeben"),
     "fahrsicherheitstraining": (O, None, "nicht angegeben"),
     "fremdfahrer": (O, None, "nicht angegeben"),
     "rabattschutz": (False, "Broschüre", "Baustein ab SF 4"),
     "schutzbrief": (False, "Broschüre", "Baustein"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "ersatzfahrzeug": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AKB nicht gelesen"),
     "transparenz_uebersicht": (False, None, "keine Tarifmatrix"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

HMK_SRC = dict(url="https://www.hansemerkur.de/kfz-versicherung",
                dokument="HanseMerkur Kfz-Versicherung Drive Smart/Easy/Best: Leistungstabelle auf hansemerkur.de", stand="2026", abgerufen="2026-12-16")
def hmk(st):
    s_, e = st == "smart", st == "easy"
    S = lambda x, y, z: x if s_ else (y if e else z)
    return {
     "grobe_fahrlaessigkeit": (True, "Leistungstabelle", None),
     "tierkollision": (True, "Leistungstabelle", "Tiere aller Art"),
     "elementar_erweitert": (O, None, "nur Sturm, Hagel, Blitz, Überschwemmung genannt?"),
     "kurzschluss_folge": (True, "Leistungstabelle", S("bis 5.000 €", "bis 20.000 €", "unbegrenzt")),
     "akku_allgefahren": (not s_, "Leistungstabelle", S(None, "bis 10.000 €", None)),
     "ladekabel_wallbox": (True, "Leistungstabelle", S("nur Ladekabel", "inkl. Wallbox", "inkl. Wallbox und mobilem Ladegerät")),
     "schluesselverlust": (not s_, "Leistungstabelle", S(None, "Austausch/Umcodierung", "Austausch/Umcodierung")),
     "gap": (not s_, "Leistungstabelle", None),
     "mallorca": (True, "Leistungstabelle", None),
     "auslandsschadenschutz": (O, None, "nicht angegeben"),
     "eigenschaden": (True, "Leistungstabelle", S("bis 50.000 €", "bis 100.000 €", "bis 100.000 €")),
     "fahrerschutz": (O, None, "nicht angegeben"),
     "deckungssumme": (100, "Leistungstabelle", None),
     "neuwert": (S(12, 24, 36), "Leistungstabelle", None),
     "kaufpreis": (S(6, 24, 36), "Leistungstabelle", None),
     "marder": (S(5000, 20000, U), "Leistungstabelle", "inkl. Folgeschäden"),
     "zubehoer": (S(5000, U, U), "Leistungstabelle", S(None, "bis Neuwert", "bis Neuwert")),
     "werkstattfrei": (O, None, "nicht angegeben"),
     "abschlepp_verzicht": (O, None, "nicht angegeben"),
     "fahrsicherheitstraining": (O, None, "nicht angegeben"),
     "fremdfahrer": (O, None, "nicht angegeben"),
     "rabattschutz": (O, None, "nur Schadenrückkauf bis 1.500 €"),
     "schutzbrief": (O, None, "nicht angegeben"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "ersatzfahrzeug": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AKB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "ausführliche Leistungstabelle auf hansemerkur.de"),
     "transparenz_verstaendlich": ("mittel", None, None),
    }

COS_SRC = dict(url="https://www.cosmosdirekt.de/autoversicherung/",
               dokument="CosmosDirekt Autoversicherung Basis/Comfort: Leistungstabelle auf cosmosdirekt.de", stand="2026", abgerufen="2026-12-16")
def cos(c):
    L = lambda a, b: b if c else a
    return {
     "grobe_fahrlaessigkeit": (True, "Leistungstabelle", "nicht bei Alkohol/Drogen"),
     "tierkollision": (True, "Leistungstabelle", "Tiere aller Art"),
     "elementar_erweitert": (c, "Leistungstabelle", L(None, "Dachlawinen, Erdbeben, Vulkanausbruch")),
     "kurzschluss_folge": (True, "Leistungstabelle", "Kabelschäden inkl. Folgeschäden"),
     "akku_allgefahren": (True, "Leistungstabelle", "Rundum-Schutz für den Antriebs-Akku"),
     "ladekabel_wallbox": (O, "Leistungstabelle", "Zusatzleistungen für E-Autos, nicht einzeln aufgeführt"),
     "schluesselverlust": (True, "Leistungstabelle", "Entwendung der Fahrzeugschlüssel"),
     "gap": (c, "Leistungstabelle", None),
     "mallorca": (True, "Leistungstabelle", None),
     "auslandsschadenschutz": (O, None, "nicht angegeben"),
     "eigenschaden": (c, "Leistungstabelle", None),
     "fahrerschutz": (False, "Leistungstabelle", "Baustein"),
     "deckungssumme": (100, "Leistungstabelle", "Personenschäden max. 15 Mio. €"),
     "neuwert": (L(12, 24), "Leistungstabelle", None),
     "kaufpreis": (L(12, 24), "Leistungstabelle", None),
     "marder": (L(5000, U), "Leistungstabelle", L("Folgeschäden bis 5.000 €", "Folgeschäden unbegrenzt")),
     "zubehoer": (U, "Leistungstabelle", "Sonderausstattung bis Wiederbeschaffungswert"),
     "werkstattfrei": (O, None, "nicht angegeben"),
     "abschlepp_verzicht": (O, None, "nicht angegeben"),
     "fahrsicherheitstraining": (O, None, "nicht angegeben"),
     "fremdfahrer": (O, None, "nicht angegeben"),
     "rabattschutz": (False, "Leistungstabelle", "Baustein"),
     "schutzbrief": (False, "Leistungstabelle", "Baustein"),
     "innovationsklausel": (O, None, "nicht angegeben"),
     "besserstellung": (O, None, "nicht angegeben"),
     "ersatzfahrzeug": (O, None, "nicht angegeben"),
     "transparenz_ein_werk": (O, None, "AKB nicht gelesen"),
     "transparenz_uebersicht": (True, None, "Leistungstabelle auf cosmosdirekt.de"),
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
json.dump({"sparte": "kfz", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-kfz.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
