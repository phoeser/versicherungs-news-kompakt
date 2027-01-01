# Erfassung der Grundfähigkeitsversicherungen für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Anzahl = Grundfähigkeiten im Grundtarif/Paket, Prognose in Monaten, Rücktrittsfrist in Jahren.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-gf.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-gf.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----

FAEH = ["sehen", "hoeren", "sprechen", "haende", "arme", "gehen", "treppen", "knien_buecken", "sitzen", "autofahren", "geistig", "pflege", "psyche"]
def gfk(P, fs, drin, opt=(), **kw):
    """drin = versicherte Fähigkeiten im Grundtarif; opt = nur als Option zubuchbar."""
    k = {}
    for f in FAEH:
        if f in drin: k[f] = (True, P + " " + fs, None)
        elif f in opt: k[f] = (False, P + " " + fs, "nur als Option")
        else: k[f] = (False, P + " " + fs, "nicht versichert")
    k.update(kw)
    k.setdefault("transparenz_uebersicht", (False, P, "keine tabellarische Übersicht"))
    return basis(**k)

WUE_SRC = dict(url="https://www.wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/altersvorsorge_und_bu/Grundfaehigkeitsversicherung.pdf",
               dokument="Württembergische Lebensversicherung AG, Versicherungsbedingungen Grundfähigkeitsversicherung FL190 – 21965, gültig ab 01.01.2025", stand="2025-01", abgerufen="2026-12-22")
def wue():
    P = "Württembergische FL190"
    return gfk(P, "§ 2 Abs. 3", {"sehen", "hoeren", "sprechen", "haende", "gehen", "treppen"},
     anzahl_faehigkeiten=(7, P + " § 2 Abs. 3", "Sehen, Hören, Sprechen, Hände, Stehen, Gehen, Treppensteigen"),
     psyche=(False, P + " § 27 Abs. 2 a", "psychische Ursachen ausgeschlossen"),
     prognose_monate=(6, P + " § 2 Abs. 1", None),
     rueckwirkend=(True, P + " § 4 Abs. 1", None),
     arbeitsunfaehigkeit=(False, P, NG),
     nachversicherung=(True, P + " § 19", "mit und ohne Anlass"),
     leistungsdynamik=(False, P + " § 5 Abs. 5", "nur Überschussrente"),
     krieg_passiv=(True, P + " § 27 Abs. 2 b", None),
     abc_terror=(True, P + " § 27 Abs. 2 f", "über 1.000 Betroffene, Gutachter"),
     verzicht_19_4=(False, P + " § 25 Abs. 8", "nur bei unverschuldeter Verletzung"),
     keine_gefahrerhoehung=(True, P + " § 1 Abs. 2", None),
     ruecktritt_frist=(5, P + " § 25 Abs. 10", None),
     stundung=(True, P + " § 4 Abs. 2", None),
     weltweit=(True, P + " § 1 Abs. 2", None),
     umtausch_bu=(True, P + " § 21", "nur bei Abschluss als Schüler, bis 30?"),
     keine_arztanordnung=(True, P + " § 6 Abs. 4", "keine Operation, nur zumutbare Maßnahmen"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

BAY_SRC = dict(url="https://www.diebayerische.de/dam/jcr:6dafe8d5-2833-4df2-81c6-5d903767371e/B%20660702_AVB-GF_07-2026.pdf",
               dokument="die Bayerische, Allgemeine Bedingungen für die Grundfähigkeiten-Versicherung 26L06 (B 660702), Stand 07/2026", stand="2026-07", abgerufen="2026-12-22")
def bay():
    P = "die Bayerische 26L06"
    return gfk(P, "§ 2 Abs. 2", {"sehen", "hoeren", "sprechen", "haende", "arme", "gehen", "treppen", "knien_buecken", "sitzen"},
     opt={"autofahren", "geistig", "pflege", "psyche"},
     anzahl_faehigkeiten=(15, P + " § 2 Abs. 2", "Paket Body"),
     prognose_monate=(6, P + " § 2 Abs. 1", None),
     rueckwirkend=(True, P + " § 1 Abs. 1 b", None),
     arbeitsunfaehigkeit=(False, P + " § 3", "nur als Option"),
     nachversicherung=(True, P + " § 26", "ereignisabhängig"),
     leistungsdynamik=(False, P + " § 1 Abs. 5", "nur wenn vereinbart"),
     krieg_passiv=(True, P + " § 7 Abs. 1 a", None),
     abc_terror=(True, P + " § 7 Abs. 1 f", "Treuhänder"),
     verzicht_19_4=(False, P + " § 8", "Vertragsanpassung bleibt"),
     keine_gefahrerhoehung=(True, P + " § 9", "Verzicht auf §§ 23–26 VVG"),
     ruecktritt_frist=(5, P + " § 8 Abs. 16", None),
     stundung=(True, P + " § 1 Abs. 7", None),
     weltweit=(True, P + " § 1 Abs. 8", None),
     umtausch_bu=(True, P + " § 29", "Wechseloption ohne Gesundheitsprüfung"),
     keine_arztanordnung=(True, P + " § 10 Abs. 4", "keine operativen Maßnahmen"),
     transparenz_ein_werk=(False, P, "Grundtarif und Optionen in einem Werk, viele Optionen"),
    )

NUE_SRC = dict(url="https://www.nuernberger.de/medien/4allportal/gn331010_p.pdf",
               dokument="NÜRNBERGER Lebensversicherung AG, Allgemeine Bedingungen Grundfähigkeitsversicherung GN331010_202612", stand="2026-12", abgerufen="2026-12-22")
def nue():
    P = "NÜRNBERGER GN331010"
    return gfk(P, "§ 1", {"sehen", "hoeren", "sprechen", "haende", "arme", "gehen", "treppen", "sitzen", "geistig", "pflege"},
     opt={"autofahren", "knien_buecken", "psyche"},
     anzahl_faehigkeiten=(18, P + " § 1", "Kompakt-Schutz inkl. Tätigkeitsverbot IfSG"),
     prognose_monate=(6, P + " § 2", None),
     rueckwirkend=(True, P + " § 2", None),
     arbeitsunfaehigkeit=(False, P, "nur als Option"),
     nachversicherung=(True, P + " § 15", "auch ohne Anlass in den ersten 5 Jahren"),
     leistungsdynamik=(False, P + " § 1", "Satz aus den Vertragsdaten?"),
     krieg_passiv=(True, P + " § 5 f", None),
     abc_terror=(True, P + " § 5 g", "Treuhänder"),
     verzicht_19_4=(False, P + " § 6 Abs. 11", "nur bei schuldloser Verletzung"),
     keine_gefahrerhoehung=(True, P, "keine Anzeigepflicht geregelt?"),
     ruecktritt_frist=(5, P + " § 6 Abs. 16", None),
     stundung=(True, P + " § 1 Abs. 27", None),
     weltweit=(True, P + " § 1 Abs. 22", None),
     umtausch_bu=(False, P, NG),
     keine_arztanordnung=(True, P + " § 2", "keine Operation"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk mit Begriffsbestimmungen"),
    )

BAR_SRC = dict(url="https://media.barmenia.de/media/global_media/dokumente/dokumentencenter/bl/bedingungen_3/216821.pdf",
               dokument="BarmeniaGothaer Lebensversicherung AG, AVB Fähigkeitenschutz 216821 - 10.26", stand="2026-10", abgerufen="2026-12-22")
def bar(st):
    P = "BarmeniaGothaer 216821"
    d = {"sehen", "hoeren", "sprechen", "gehen", "treppen", "knien_buecken", "geistig", "pflege"}
    if st != "basis": d |= {"haende", "arme", "sitzen"}
    if st == "premium": d |= {"autofahren"}
    n = {"basis": 11, "plus": 15, "premium": 22}[st]
    return gfk(P, "§ 1 Abs. 6–8, § 2", d, opt={"psyche"} | ({"autofahren"} if st != "premium" else set()),
     anzahl_faehigkeiten=(n, P + " § 1 Abs. 6–8", None),
     pflege=(True, P + " § 2 III Abs. 1", "unabhängig vom Paket mitversichert?"),
     prognose_monate=(12 if st == "basis" else 6, P + " § 2 I Abs. 1", None),
     rueckwirkend=(True, P + " § 1 Abs. 10", None),
     arbeitsunfaehigkeit=(False, P, NG),
     nachversicherung=(True, P + " § 19", None),
     leistungsdynamik=(False, P + " § 18", "nur Dynamik bzw. Gewinnrente"),
     krieg_passiv=(True, P + " § 5 Abs. 2", None),
     abc_terror=(True, P + " § 5 Abs. 2", "Treuhänder"),
     verzicht_19_4=(False, P + " § 7 IV", "Vertragsanpassung bei Fahrlässigkeit"),
     keine_gefahrerhoehung=(True, P, "keine Anzeigepflicht geregelt?"),
     ruecktritt_frist=(5, P + " § 7 V Abs. 1", None),
     stundung=(True, P + " § 1 Abs. 9", "Raten bis 24 Monate"),
     weltweit=(True, P + " § 1 Abs. 13", None),
     umtausch_bu=(True, P + " § 22", "zu bestimmten Anlässen ohne Risikoprüfung"),
     keine_arztanordnung=(True, P + " § 8 IV Abs. 4", None),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk mit Glossar"),
    )

HAN_SRC = dict(url="https://partner.hannoversche.de/dam/gfv/bedingungen/bedingungen-grundfaehigkeitsversicherung-aktuell.pdf",
               dokument="Hannoversche, Bedingungen und Informationen Grundfähigkeitsversicherung BEDGF24 (GF24), Stand 09.2024", stand="2024-09", abgerufen="2026-12-22")
def han(st):
    P = "Hannoversche GF24"
    d = {"sehen", "hoeren", "sprechen", "haende", "arme", "gehen", "treppen", "sitzen", "autofahren", "geistig", "pflege"}
    if st == "premium": d |= {"knien_buecken"}
    return gfk(P, "§ 2/§ 3", d, opt={"psyche"} | (set() if st == "premium" else {"knien_buecken"}),
     anzahl_faehigkeiten=(18 if st == "basis" else 24, P + (" § 2" if st == "basis" else " § 3"), None),
     psyche=(False, P + " § 10", "nur als Baustein"),
     prognose_monate=(6, P + " § 5 Abs. 2", None),
     rueckwirkend=(True, P + " § 5 Abs. 3", None),
     arbeitsunfaehigkeit=(False, P + " § 8", "nur als Baustein"),
     nachversicherung=(True, P + " § 13", "mit Anlass und alle 5 Jahre ohne Anlass"),
     leistungsdynamik=(False, P + " § 12 Abs. 12", "nur Tarif-Option L"),
     krieg_passiv=(True, P + " § 16 b", None),
     abc_terror=(True, P + " § 16 g", "über 1.000 Personen, Treuhänder"),
     verzicht_19_4=(False, P + " § 18 Abs. 8", "nur bei schuldloser Verletzung"),
     keine_gefahrerhoehung=(True, P + " § 17", "Verschlechterungen müssen nicht angezeigt werden"),
     ruecktritt_frist=(5, P + " § 18 Abs. 13", None),
     stundung=(True, P + " § 31", "allgemeine zinslose Stundung?"),
     weltweit=(True, P + " § 1 Abs. 1", None),
     umtausch_bu=(True, P + " § 14", "nur wenn im Versicherungsschein vermerkt?"),
     keine_arztanordnung=(True, P + " § 23", "keine Operationen"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

SL_SRC = dict(url="https://www.swisslife.de/content/dam/de/documents/5a/18324.pdf",
              dokument="Swiss Life Lebensversicherung SE, Allgemeine Bedingungen Vitalschutz Flex AVB_BC_GFV_2027_01, Stand 01.2027", stand="2027-01", abgerufen="2026-12-22")
def sl(st):
    P = "Swiss Life AVB_BC_GFV_2027_01"
    d = {"sehen", "hoeren", "sprechen", "haende", "arme", "gehen", "treppen", "knien_buecken", "sitzen", "autofahren", "pflege"}
    if st == "premium": d |= {"geistig"}
    return gfk(P, "Ziff. 10.3/10.4", d, opt={"psyche"} | (set() if st == "premium" else {"geistig"}),
     anzahl_faehigkeiten=(24 if st == "komfort" else 35, P + (" Ziff. 10.3" if st == "komfort" else " Ziff. 10.4"), None),
     autofahren=(True, P + " Ziff. 10.3", "Fahrerlaubnisverlust Klasse A/B/T/L"),
     psyche=(False, P + " Ziff. 10.5.2", "nur als Option"),
     prognose_monate=(6, P + " Ziff. 10", None),
     rueckwirkend=(True, P + " Ziff. 11.1", None),
     arbeitsunfaehigkeit=(False, P + " Ziff. 10.5.1", "nur als Option"),
     nachversicherung=(True, P + " Kapitel I", "ereignisabhängig"),
     leistungsdynamik=(False, P, "nur wenn vereinbart"),
     krieg_passiv=(True, P, "Ausland, nicht aktiv beteiligt"),
     abc_terror=(True, P, "Treuhänder"),
     verzicht_19_4=(False, P + " Ziff. 15.2.4", "rückwirkende Vertragsanpassung"),
     keine_gefahrerhoehung=(True, P, "keine Anzeigepflicht geregelt?"),
     ruecktritt_frist=(5, P + " Ziff. 15.2", None),
     stundung=(False, P + " Ziff. 9.4", "nur allgemeine Stundung bei Zahlungsschwierigkeiten"),
     weltweit=(True, P, None),
     umtausch_bu=(False, P + " Ziff. 10.5.4", "BU-Wechsel nur als Option"),
     keine_arztanordnung=(True, P + " Ziff. 10.2", "keine Operation"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

SI_SRC = dict(url="https://signal-iduna.de/content/dam/si-documents/2/23/23197xx.pdf.coredownload.inline.pdf",
              dokument="SIGNAL IDUNA Lebensversicherung AG, Allgemeine Bedingungen SI WorkLife KOMFORT (Grundfähigkeitsversicherung), Fassung 01.2025 (2319704)", stand="2025-01", abgerufen="2026-12-22")
def si():
    P = "SIGNAL IDUNA 2319704"
    return gfk(P, "§ 2 Abs. 4", {"sehen", "hoeren", "sprechen", "haende", "arme", "gehen", "treppen", "sitzen", "geistig", "pflege"},
     anzahl_faehigkeiten=(16, P + " § 2 Abs. 4", None),
     pflege=(True, P + " § 2 Abs. 5–8", "eigener Leistungsauslöser"),
     psyche=(False, P + " § 7 Abs. 2", "psychische Ursachen ausgeschlossen"),
     prognose_monate=(6, P + " § 2 Abs. 1", None),
     rueckwirkend=(True, P + " § 2 Abs. 1", None),
     arbeitsunfaehigkeit=(False, P, NG),
     nachversicherung=NA,
     leistungsdynamik=(False, P + " § 1 Abs. 2", "nur wenn vereinbart"),
     krieg_passiv=(True, P + " § 7 Abs. 3 a", None),
     abc_terror=(True, P + " § 7 Abs. 3 f", "Treuhänder"),
     verzicht_19_4=NA, keine_gefahrerhoehung=NA,
     ruecktritt_frist=(5, P + " § 8 Abs. 16", None),
     stundung=(True, P + " § 1 Abs. 9", "Rückzahlung bis 48 Raten"),
     weltweit=(True, P + " § 1 Abs. 10", None),
     umtausch_bu=(False, P + " § 18 Abs. 10", "nur mit EXKLUSIV-Option"),
     keine_arztanordnung=(True, P + " § 9 Abs. 4", "keine Operation"),
     transparenz_ein_werk=(False, P, "Dynamik und Zusatzbausteine in Besonderen Bedingungen"),
    )

TARIFE = [
 T(id="swisslife-gf-komfort", gesellschaft="swiss-life-se", anbieter="Swiss Life", produkt="Vitalschutz Flex", tarif="Komfort", stufe="komfort", quelle=SL_SRC, k=sl("komfort")),
 T(id="swisslife-gf-premium", gesellschaft="swiss-life-se", anbieter="Swiss Life", produkt="Vitalschutz Flex", tarif="Premium", stufe="premium", quelle=SL_SRC, k=sl("premium")),
 T(id="signal-gf-worklife-komfort", gesellschaft="signal-iduna-lebensversicherung-a-g", anbieter="SIGNAL IDUNA", produkt="SI WorkLife", tarif="KOMFORT", stufe="komfort", quelle=SI_SRC, k=si()),
 T(id="wuerttembergische-gf", gesellschaft="wurttembergische-leben", anbieter="Württembergische", produkt="Grundfähigkeitsversicherung", tarif="FL190", stufe="basis", quelle=WUE_SRC, k=wue()),
 T(id="bayerische-gf-body", gesellschaft="die-bayerische-lebensversicherung-ag", anbieter="die Bayerische", produkt="Grundfähigkeiten-Versicherung", tarif="Body (26L06)", stufe="komfort", quelle=BAY_SRC, k=bay()),
 T(id="nuernberger-gf-kompakt", gesellschaft="nurnberger-leben", anbieter="Nürnberger", produkt="Grundfähigkeitsversicherung", tarif="Kompakt-Schutz", stufe="komfort", quelle=NUE_SRC, k=nue()),
 T(id="barmenia-gf-basis", gesellschaft="barmenia-versicherung", anbieter="BarmeniaGothaer", produkt="Fähigkeitenschutz", tarif="Basis", stufe="basis", quelle=BAR_SRC, k=bar("basis")),
 T(id="barmenia-gf-plus", gesellschaft="barmenia-versicherung", anbieter="BarmeniaGothaer", produkt="Fähigkeitenschutz", tarif="Plus", stufe="komfort", quelle=BAR_SRC, k=bar("plus")),
 T(id="barmenia-gf-premium", gesellschaft="barmenia-versicherung", anbieter="BarmeniaGothaer", produkt="Fähigkeitenschutz", tarif="Premium", stufe="premium", quelle=BAR_SRC, k=bar("premium")),
 T(id="hannoversche-gf-basis", gesellschaft="hannoversche-lv-ag", anbieter="Hannoversche", produkt="Grundfähigkeitsversicherung", tarif="Basis", stufe="basis", quelle=HAN_SRC, k=han("basis")),
 T(id="hannoversche-gf-premium", gesellschaft="hannoversche-lv-ag", anbieter="Hannoversche", produkt="Grundfähigkeitsversicherung", tarif="Premium", stufe="premium", quelle=HAN_SRC, k=han("premium")),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-gf.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "gf"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "gf", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-gf.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
