# Erfassung der Sterbegeld-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Summen in €, Alter in Jahren, Wartezeit/Karenz in Monaten; lebenslange Beitragszahlung = 999.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-sterbegeld.json.
import json, sys, os
O = None
def T(**k): return k
NA = (O, None, "nicht angegeben")

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    ids = ["unfall_sofort", "staffel_wartezeit", "unfall_doppelt", "weltweit", "ueberfuehrung", "bestattungsservice",
           "ohne_gesundheitsfragen", "pflege_vorziehen", "versicherungssumme", "eintrittsalter", "wartezeit",
           "beitragsende_alter", "mindestsumme", "suizid_karenz", "krieg_passiv", "terror", "keine_vorerkrankung_ausschluss",
           "abtretung_bestatter", "beitragspause", "erhoehung_ohne_gp", "ueberschuss", "schnelle_auszahlung", "rueckkauf_garantie"]
    k = {i: NA for i in ids}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

AZ_SRC = dict(url="https://www.allianz.de/vorsorge/sterbegeldversicherung/",
              dokument="Allianz BestattungsSchutzbrief: Produktseite allianz.de", stand="2026", abgerufen="2026-12-16")
def az():
    P = "Produktseite"
    return basis(
     unfall_sofort=(True, P, "Sofortleistung bei Unfalltod"),
     staffel_wartezeit=(True, P, "eingezahlte Beiträge werden ausgezahlt"),
     unfall_doppelt=(True, P, "doppeltes Gesamtkapital bei Unfalltod"),
     ueberfuehrung=(True, P, "Rückholung bei Tod im Ausland bis 20.000 € (innerhalb 45 Tagen Aufenthalt)"),
     bestattungsservice=(True, P, "Bestattungsberatung rund um die Uhr, Behördengänge, Trauerbegleitung"),
     ohne_gesundheitsfragen=(True, P, None),
     keine_vorerkrankung_ausschluss=(True, P, "keine Gesundheitsprüfung"),
     versicherungssumme=(20000, P, None), mindestsumme=(3000, P, None),
     eintrittsalter=(80, P, "abgekürzte Beitragszahlung 35–80, lebenslang 35–75"),
     wartezeit=(12, P, "bei Einmalbeitrag 6 Monate"),
     erhoehung_ohne_gp=(True, P, "Dynamik 3 % jährlich, ohne Gesundheitsprüfung?"),
     ueberschuss=(True, P, None),
     transparenz_uebersicht=(True, None, "Eckdaten auf der Produktseite"))

LV_SRC = dict(url="https://www.lv1871.de/sterbegeldversicherung/",
              dokument="LV 1871 Bestattungsvorsorge Basis/Comfort Plus/Premium: Tarifvergleich lv1871.de (Produktübersichten shop.lv1871.de)", stand="2026", abgerufen="2026-12-16")
def lv(st):
    b = st == "basis"; P = "Tarifvergleich"
    return basis(
     unfall_sofort=(True, P, "volle Summe auch in der Wartezeit"),
     staffel_wartezeit=(True, P, "gestaffelte Leistung bis zur vollen Leistung"),
     unfall_doppelt=(False, P, "nicht im Tarif genannt"),
     ohne_gesundheitsfragen=(True, P, None),
     keine_vorerkrankung_ausschluss=(True, P, "kein Ausschluss von Krankheiten"),
     versicherungssumme=(12500, P, None), mindestsumme=(1500, P, None),
     eintrittsalter=(95, P, "40 bis 95 Jahre"),
     wartezeit=(24 if b else 12, P, "volle Leistung je nach Eintrittsalter nach " + ("24–36" if b else "12–36") + " Monaten"),
     beitragsende_alter=(95 if st == "premium" else 90, P, "oder lebenslang"),
     abtretung_bestatter=(True, P, "Bestatter als Bezugsberechtigter (Direktleistung)"),
     erhoehung_ohne_gp=(False if b else True, P, None if b else "Beitragsdynamik 3 % optional?"),
     schnelle_auszahlung=(True, P, "Auszahlung sofort an den Bezugsberechtigten?"),
     transparenz_uebersicht=(True, None, "Tarifvergleich und Produktübersichten"))

RUV_SRC = dict(url="https://www.ruv.de/sterbegeldversicherung",
               dokument="R+V Sterbegeldversicherung: Produktseite ruv.de", stand="2026", abgerufen="2026-12-16")
def ruv():
    P = "Produktseite"
    return basis(
     unfall_sofort=(True, P, "Tod innerhalb eines Jahres nach dem Unfall"),
     staffel_wartezeit=(True, P, "Beitragsrückerstattung"),
     ohne_gesundheitsfragen=(True, P, None),
     keine_vorerkrankung_ausschluss=(True, P, "Abschluss auch mit vorhandener Krankheit"),
     versicherungssumme=(15000, P, None), mindestsumme=(1000, P, None),
     eintrittsalter=(75, P, "40 bis 75 Jahre"),
     wartezeit=(18, P, None),
     beitragsende_alter=(85, P, "Dauer 5 bis 25 Jahre, längstens bis 85"),
     abtretung_bestatter=(True, P, "Bestattungsinstitut als Bezugsberechtigter möglich"),
     ueberschuss=(True, P, "erhöht das garantierte Sterbegeld"),
     transparenz_uebersicht=(True, None, "Eckdaten auf der Produktseite"))

HM_SRC = dict(url="https://hansemerkur.de/sterbegeldversicherung",
              dokument="HanseMerkur Senior Care: Produktseite hansemerkur.de", stand="2026", abgerufen="2026-12-16")
def hm():
    P = "Produktseite"
    return basis(
     unfall_sofort=(True, P, "keine Wartezeit bei Unfalltod"),
     ohne_gesundheitsfragen=(True, P, None),
     versicherungssumme=(20000, P, None), mindestsumme=(3000, P, None),
     eintrittsalter=(80, P, "40 bis 80 Jahre"),
     beitragsende_alter=(85, P, None),
     beitragspause=(True, P, "Beitragsbefreiung ganz/teilweise oder Herabsetzung?"),
     ueberschuss=(True, P, "Verrechnung mit dem Beitrag"),
     schnelle_auszahlung=(True, P, "direkt nach Einreichen der Sterbeurkunde?"),
     transparenz_uebersicht=(True, None, "Eckdaten auf der Produktseite"))

WUE_SRC = dict(url="https://www.wuerttembergische.de/zukunft/sterbegeldversicherung-bestattungsvorsorge/",
               dokument="Württembergische Sterbegeldversicherung: Produktseite wuerttembergische.de", stand="2026", abgerufen="2026-12-16")
def wue():
    P = "Produktseite"
    return basis(
     staffel_wartezeit=(True, P, "Beitragserstattung"),
     weltweit=(True, P, "lebenslang und weltweit"),
     ueberfuehrung=(True, P, "Überführung nach Deutschland bis zur garantierten Todesfallleistung"),
     ohne_gesundheitsfragen=(True, P, None),
     keine_vorerkrankung_ausschluss=(True, P, "keine Gesundheitsfragen"),
     versicherungssumme=(20000, P, None), mindestsumme=(3500, P, None),
     wartezeit=(36, P, None),
     transparenz_uebersicht=(True, None, "Eckdaten auf der Produktseite"))

IDEAL_SRC = dict(url="https://www.ideal-versicherung.de/idam2.0/Dokumente/Produkte/ISG/Flyer_IDEAL_SterbeGeld.pdf",
                 dokument="IDEAL SterbeGeld (pur, pur+, original): Produktflyer mit Vergleichstabelle", stand="2026", abgerufen="2026-12-16")
def ideal(st):
    pur, plus, orig = st == "pur", st == "pur+", st == "original"; P = "Flyer Vergleichstabelle"
    return basis(
     unfall_sofort=(True, P, "sofortiger Schutz bei Unfalltod"),
     staffel_wartezeit=(True, P, "Staffel 25/50/75 % ab Monat 10" if orig else "Erstattung gezahlter Beiträge"),
     unfall_doppelt=(False, P, "nicht enthalten" if pur else "nur optional gegen Mehrbeitrag"),
     weltweit=(not pur, P, "nur Unfalltod weltweit" if pur else "Auslandsschutz?"),
     ueberfuehrung=(not pur, P, None if pur else "Rückholung bis 5.200 € Europa, 10.300 € außerhalb"),
     ohne_gesundheitsfragen=(True, P, None),
     pflege_vorziehen=(False, P, "nicht enthalten" if pur else "Beitragsbefreiung ab Pflegegrad 4 nur optional"),
     versicherungssumme=(15000, P, "Einmalbeitrag bis 20.000 €" if orig else None), mindestsumme=(2000, P, None),
     eintrittsalter=(85, P, "40 bis 85 Jahre"),
     wartezeit=(18 if orig else 36, P, "volle Leistung ab Monat 19 (Staffel)" if orig else None),
     beitragsende_alter=(90 if orig else 999, P, "abgekürzt mind. 10 Jahre, max. bis 90" if orig else "abgekürzt mind. 10 Jahre oder lebenslang"),
     erhoehung_ohne_gp=(True, P, "Erhöhung alle 3 Jahre ohne neue Wartezeit" if pur else "500 € alle 3 Jahre"),
     ueberschuss=(True, P, "Bonussumme" if orig else "Sofortrabatt"),
     transparenz_uebersicht=(True, None, "Vergleichstabelle im Flyer"))

COS_SRC = dict(url="https://www.cosmosdirekt.de/sterbegeldversicherung/",
               dokument="CosmosDirekt Sterbegeldversicherung (Tarif CRS.85): Produkt- und Vergleichsseite cosmosdirekt.de", stand="2026", abgerufen="2026-12-16")
def cos():
    P = "Produktseite"
    return basis(
     unfall_sofort=(True, P, "volle Summe auch in der Wartezeit"),
     staffel_wartezeit=(True, P, "gezahlte Beiträge"),
     ohne_gesundheitsfragen=(True, P, None),
     versicherungssumme=(15000, P, None),
     wartezeit=(24, P, None),
     ueberschuss=(True, P, "Sofortrabatt"),
     transparenz_uebersicht=(True, None, "Eckdaten auf der Produktseite"))

TARIFE = [
 T(id="allianz-sterbegeld-bestattungsschutzbrief", gesellschaft="allianz-leben", anbieter="Allianz", produkt="BestattungsSchutzbrief", tarif="BestattungsSchutzbrief", stufe="premium", quelle=AZ_SRC, k=az()),
 T(id="lv1871-sterbegeld-basis", gesellschaft="lebensversicherung-von-1871", anbieter="LV 1871", produkt="Bestattungsvorsorge", tarif="Basis", stufe="basis", quelle=LV_SRC, k=lv("basis")),
 T(id="lv1871-sterbegeld-comfort-plus", gesellschaft="lebensversicherung-von-1871", anbieter="LV 1871", produkt="Bestattungsvorsorge", tarif="Comfort Plus", stufe="komfort", quelle=LV_SRC, k=lv("comfort")),
 T(id="lv1871-sterbegeld-premium", gesellschaft="lebensversicherung-von-1871", anbieter="LV 1871", produkt="Bestattungsvorsorge", tarif="Premium", stufe="premium", quelle=LV_SRC, k=lv("premium")),
 T(id="ruv-sterbegeld", gesellschaft="r-und-v-lebensversicherung-ag", anbieter="R+V", produkt="Sterbegeldversicherung", tarif="Sterbegeld", stufe="premium", quelle=RUV_SRC, k=ruv()),
 T(id="hansemerkur-sterbegeld-senior-care", gesellschaft="hansemerkur-leben", anbieter="HanseMerkur", produkt="Sterbegeldversicherung", tarif="Senior Care", stufe="premium", quelle=HM_SRC, k=hm()),
 T(id="wuerttembergische-sterbegeld", gesellschaft="wurttembergische-leben", anbieter="Württembergische", produkt="Sterbegeldversicherung", tarif="Sterbegeld", stufe="premium", quelle=WUE_SRC, k=wue()),
 T(id="ideal-sterbegeld-pur", gesellschaft="ideal-leben", anbieter="IDEAL", produkt="IDEAL SterbeGeld", tarif="pur", stufe="basis", quelle=IDEAL_SRC, k=ideal("pur")),
 T(id="ideal-sterbegeld-pur-plus", gesellschaft="ideal-leben", anbieter="IDEAL", produkt="IDEAL SterbeGeld", tarif="pur+", stufe="komfort", quelle=IDEAL_SRC, k=ideal("pur+")),
 T(id="ideal-sterbegeld-original", gesellschaft="ideal-leben", anbieter="IDEAL", produkt="IDEAL SterbeGeld", tarif="original", stufe="premium", quelle=IDEAL_SRC, k=ideal("original")),
 T(id="cosmosdirekt-sterbegeld", gesellschaft="cosmos-leben", anbieter="CosmosDirekt", produkt="Sterbegeldversicherung", tarif="CRS.85", stufe="premium", quelle=COS_SRC, k=cos()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-sterbegeld.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "sterbegeld"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "sterbegeld", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-sterbegeld.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
