# Erfassung der Hunde-OP-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Beträge in €, Wartezeit in Tagen, unbegrenzt = 999999999, Eintrittsalter ohne Grenze = 999.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-tierop.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-tierop.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

# ---- Tarife ----
AGILA_SRC = dict(url="https://www.agila.de/images/pdf/Vertragswerke/2026-07-15_DE_AGILA_Vertragswerk_barrierefrei.pdf",
                 dokument="AGILA Vertragswerk Deutschland (AHKV, Tarif OP-Schutz OPS 11/2025), Stand 15.07.2026", stand="2026-07", abgerufen="2026-12-18")
def agila():
    P = "AGILA AHKV/OPS 11/2025"
    return basis(
     vor_nachbehandlung=(True, P + " Tarif OPS", "Nachbehandlung inkl. physikalischer Therapie"),
     diagnostik_bildgebung=(True, P + " Tarif OPS", "Diagnostik vor der OP"),
     unterbringung_klinik=(True, P + " Tarif OPS", "stationäre Unterbringung"),
     physiotherapie=(True, P + " Tarif OPS", "physikalische Therapie in der Nachbehandlung"),
     kastration_medizinisch=(True, P + " Tarif OPS", "medizinisch notwendige Kastration"),
     zahn_op=(False, P, "nur als Zusatzbaustein"),
     notdienst=(False, P, NG),
     ausland=(True, P + " AHKV", "vorübergehend bis 12 Monate"),
     jahreshoechstleistung=(U, P + " Versicherungsschein", "unbegrenzt wählbar (beste Stufe)?"),
     got_satz=(4, P + " Tarif OPS", "bis 4-facher GOT-Satz"),
     wartezeit=(30, P + " AHKV", "1 Monat"),
     eintrittsalter=(8, P + " AHKV", "Aufnahme bis 8 Jahre"),
     erbkrankheiten=(False, P + " AHKV", "angeborene Krankheiten ausgeschlossen"),
     keine_rasseausschluesse=(True, P, "keine Rasseliste"),
     freie_tierarztwahl=(True, P, "freie Tierarzt- und Klinikwahl"),
     kein_kuendigungsrecht_schaden=(True, P + " AHKV § 3 Abs. 4", "Verzicht auf Kündigung nach Schadenfall"),
     transparenz_ein_werk=(True, P, "ein Vertragswerk"),
    )

DFVT_SRC = dict(url="https://www.deutsche-familienversicherung.de/fileadmin/media/pdf/produkte/tierkranken/versicherungsbedingungen.pdf",
                dokument="DFV-TierkrankenSchutz, Versicherungsbedingungen (OP-Schutz), Stand 01.03.2025", stand="2025-03", abgerufen="2026-12-18")
def dfvt():
    P = "DFV TierkrankenSchutz 03/2025"
    return basis(
     vor_nachbehandlung=(True, P, "10 Tage vor, 30 Tage nach der OP"),
     diagnostik_bildgebung=(True, P, "bildgebende Verfahren"),
     unterbringung_klinik=(True, P, "Unterbringung und Verpflegung"),
     physiotherapie=(True, P, "Physiotherapie in der Nachbehandlung"),
     zahn_op=(True, P, "Zahnextraktion"),
     notdienst=(False, P, NG),
     ausland=(True, P, "Europa unbegrenzt, sonst 12 Monate"),
     got_satz=(O, P, "bis zu den Höchstsätzen, Faktor nicht genannt"),
     jahreshoechstleistung=(5000, P + " Anhang SV_DFV_VB_1041_2501", "1.000 € im 1., 2.000 € im 2., 5.000 € ab 3. Jahr"),
     selbstbeteiligung=(100, P + " Anhang", "10 % (umgerechnet)"),
     wartezeit=(30, P, "1 Monat"),
     erbkrankheiten=(False, P, "HD/ED ausgeschlossen"),
     keine_altersminderung=(True, P, "keine Leistungsminderung im Alter"),
     kein_kuendigungsrecht_schaden=(False, P + " Ziff. 7.1", "Kündigung nach Versicherungsfall möglich"),
     lebenslang=(False, P, "nicht lebenslang garantiert"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

ALLT_SRC = dict(url="https://goa-cdeportale.allianz.de/MMS/--2/MMS--2338Z0.pdf.open.pdf",
                dokument="Allianz Tierkrankenversicherung Hund, Leistungsübersicht OP-Schutz Basis/Smart/Komfort/Premium, MMS--2338Z0 (00) PDF.1.26", stand="2026-01", abgerufen="2026-12-18")
ALLT_JHL = {"basis": 2500, "smart": 5000, "komfort": 10000, "premium": U}
def allt(st):
    P = "Allianz Leistungsübersicht MMS--2338Z0"
    b = st == "basis"
    return basis(
     vor_nachbehandlung=(True, P, "bis 20 Tage" if st in ("basis", "smart") else "bis 30 Tage"),
     diagnostik_bildgebung=(True, P, "Röntgen, MRT, CT"),
     physiotherapie=(not b, P, "nicht versichert" if b else "begrenzt, innerhalb 60 Tagen nach OP"),
     kastration_medizinisch=(not b, P, "nicht versichert" if b else "begrenzt"),
     zahn_op=(not b, P, "nicht versichert" if b else "begrenzt"),
     notdienst=(True, P, "Notdienstgebühr versichert"),
     ausland=(True, P, "12 Monate weltweit"),
     jahreshoechstleistung=(ALLT_JHL[st], P, "unbegrenzt" if st == "premium" else None),
     got_satz=(4, P, "2- bis 4-fach, 4-fach im Notdienst?"),
     selbstbeteiligung=(0, P, "ohne SB wählbar"),
     wartezeit=(90, P, "3 Monate bei Krankheit, Unfall keine"),
     erbkrankheiten=(not b, P, "nicht versichert" if b else "HD/ED/Patellaluxation begrenzt je Diagnose?"),
     keine_rasseausschluesse=(True, P, "alle Rassen versicherbar"),
     freie_tierarztwahl=(True, P, None),
     direktabrechnung=(True, P, None),
     kein_kuendigungsrecht_schaden=(True, P, "Kündigungsverzicht erst ab 4. Jahr, bis 20.000 €?"),
     lebenslang=(True, P, "lebenslanger Schutz"),
     transparenz_uebersicht=(True, P, "Leistungsübersicht je Tarif"),
    )

UELT_SRC = dict(url="https://www.uelzener.de/formulare/download/a4ebc09b-2c29-4bd9-ac16-da6306a8c86d",
                dokument="Uelzener Hunde-OP-Versicherung PREMIUM, Versicherungsbedingungen DOC-360_0625_V02_UA, gültig ab 29.03.2025", stand="2025-03", abgerufen="2026-12-18")
def uelt():
    P = "Uelzener AVB Hunde-OP PREMIUM"
    return basis(
     vor_nachbehandlung=(True, P + " Ziff. 2.2, 5.8", "2 Untersuchungstage vor, 14 Tage nach der OP"),
     diagnostik_bildgebung=(True, P + " Ziff. 5.1", "Röntgen, MRT, CT, Ultraschall, Labor"),
     unterbringung_klinik=(True, P + " Ziff. 5.8", "Unterbringung und Verpflegung"),
     physiotherapie=(False, P + " Ziff. 2.2, 3", "nur mit Reha-Baustein"),
     kastration_medizinisch=(True, P + " Ziff. 2.2", "nach 6 Monaten Wartezeit"),
     zahn_op=(False, P + " Ziff. 2.2", "nur mit Zahnzusatz-Baustein"),
     notdienst=(True, P + " Ziff. 2.2", "tierärztlicher Notdienst"),
     ausland=(True, P + " Ziff. 4", "bis 12 Monate, max. nach deutscher GOT"),
     jahreshoechstleistung=(3000, P + " Ziff. 1.2", "3.000 € je Versicherungsjahr"),
     got_satz=(4, P + " Ziff. 2.1", "Leistung unabhängig vom GOT-Satz?"),
     selbstbeteiligung=(0, P + " Ziff. 1.3", "150 € nur bei Abschluss ab 6 Jahren"),
     wartezeit=(30, P + " Ziff. 1.5", "30 Tage"),
     eintrittsalter=(999, P + " Ziff. 1.1", "keine Höchstgrenze genannt?"),
     erbkrankheiten=(False, P + " Ziff. 3", "nur mit Sonder-OP-Baustein"),
     keine_sonderwartezeit=(False, P + " Ziff. 1.5", "1 Jahr für Sonder-OP und angeborene Fehlentwicklungen"),
     keine_rasseausschluesse=(True, P + " Ziff. 5.9", "keine Rasseliste"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

RUVT_SRC = dict(url="https://www.ruv.de/tierversicherung/hundeversicherung/hunde-op-versicherung",
                dokument="R+V Hunde-OP-Versicherung, Tarifvergleich Basis/Premium/Exzellent (Produktseite) und AVB OP-Kostenversicherung Hund (opk-hund-avb-erweitert, Datei 06/2026)", stand="2026-06", abgerufen="2026-12-18")
def ruvt(st):
    P = "R+V Tarifvergleich Hunde-OP"
    A = "R+V AVB OPK Hund"
    b, ex = st == "basis", st == "exzellent"
    return basis(
     vor_nachbehandlung=(True, P, "14 Tage" if b else "1 Monat"),
     unterbringung_klinik=(True, P, "in der Nachsorge"),
     physiotherapie=(True, P, "in der Nachsorge"),
     kastration_medizinisch=(not b, P, "nicht versichert" if b else "6 Monate Wartezeit"),
     zahn_op=(True, P + " FAQ", "Zahnextraktion und Wurzelbehandlung?"),
     ausland=(True, P, "Europa" if b else "weltweit"),
     jahreshoechstleistung=(1000 if b else U, P, "max. 1.000 € je OP" if b else "unbegrenzt"),
     got_satz=(4, P, "Kosten unabhängig vom GOT-Satz?"),
     selbstbeteiligung=(100 if st == "premium" else 0, P, "10 % (umgerechnet)" if st == "premium" else "keine"),
     wartezeit=(28, P, "28 Tage, Unfall " + ("keine" if ex else "1 Woche")),
     eintrittsalter=(8, P, "Neuabschluss bis 8 Jahre"),
     erbkrankheiten=(ex, P, "angeborene Fehlentwicklungen nach 1 Jahr" if ex else "angeborene Fehlentwicklungen nicht versichert"),
     keine_sonderwartezeit=(False, P, "1 Jahr für angeborene Fehlentwicklungen") if ex else NA,
     keine_rasseausschluesse=(True, P, "alle gesunden Hunde versicherbar"),
     keine_altersminderung=(False, P, "Erstattung ab Eintrittsalter 6 nur 75 %, ab 8 nur 60 %"),
     freie_tierarztwahl=(True, P, None),
     direktabrechnung=(True, P, "mit Abtretung"),
     kein_kuendigungsrecht_schaden=(False, A + " § A 15", "Kündigung nach Versicherungsfall für beide Seiten"),
     transparenz_uebersicht=(True, P, "Tarifvergleich online"),
    )

HMT_SRC = dict(url="https://www.hansemerkur.de/tierversicherung/hunde-op-versicherung",
               dokument="HanseMerkur Hunde-OP-Versicherung, Tarifvergleich Komfort/Premium/Premium plus (Produktseite, Leistungsübersicht MS 125)", stand="2026-12", abgerufen="2026-12-18")
def hmt(st):
    P = "HanseMerkur Tarifvergleich Hunde-OP"
    k = st == "komfort"
    tage = {"komfort": 15, "premium": 30, "premiumplus": 60}[st]
    return basis(
     vor_nachbehandlung=(True, P, f"Nachbehandlung {tage} Tage"),
     diagnostik_bildgebung=(True, P, "letzter Vorbereitungstag und OP-Tag"),
     unterbringung_klinik=(True, P, f"{tage} Tage"),
     physiotherapie=(True, P, f"Physio/Osteopathie {tage} Tage"),
     zahn_op=(False, P, "nicht versichert" if k else "nur optionaler Baustein"),
     notdienst=(O, P, "nicht genannt") if k else (True, P, "Notdienstgebühren inkl."),
     jahreshoechstleistung=({"komfort": 2500, "premium": 5000, "premiumplus": U}[st], P, None),
     got_satz=(3 if k else 4, P, None),
     selbstbeteiligung=(0, P, "0/250/500 € wählbar"),
     wartezeit=(30, P, "1 Monat, Unfall keine"),
     eintrittsalter=(8, P, "Höchstalter 8 Jahre"),
     erbkrankheiten=NA if k else (True, P, "HD/ED begrenzt?" if st == "premium" else "HD/ED unbegrenzt"),
     keine_sonderwartezeit=NA if k else (False, P, "besondere Erkrankungen " + ("12" if st == "premium" else "6") + " Monate"),
     keine_rasseausschluesse=(True, P, "alle Rassen versicherbar"),
     freie_tierarztwahl=(True, P, None),
     kein_kuendigungsrecht_schaden=(True, P, "Kündigungsschutz im Schadenfall ab Beginn"),
     transparenz_uebersicht=(True, P, "Leistungsübersicht MS 125"),
    )

TARIFE = [
 T(id="agila-hundeop-ops", gesellschaft="agila-haustier-ag", anbieter="AGILA", produkt="Hunde-OP-Schutz", tarif="OPS", stufe="komfort", quelle=AGILA_SRC, k=agila()),
 T(id="dfv-hundeop", gesellschaft="dfv-deutsche-familienversicherung", anbieter="DFV", produkt="DFV-TierkrankenSchutz OP", tarif="OP-Schutz", stufe="komfort", quelle=DFVT_SRC, k=dfvt()),
 T(id="allianz-hundeop-basis", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Hunde-OP-Versicherung", tarif="Basis", stufe="basis", quelle=ALLT_SRC, k=allt("basis")),
 T(id="allianz-hundeop-smart", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Hunde-OP-Versicherung", tarif="Smart", stufe="komfort", quelle=ALLT_SRC, k=allt("smart")),
 T(id="allianz-hundeop-komfort", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Hunde-OP-Versicherung", tarif="Komfort", stufe="komfort", quelle=ALLT_SRC, k=allt("komfort")),
 T(id="allianz-hundeop-premium", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Hunde-OP-Versicherung", tarif="Premium", stufe="premium", quelle=ALLT_SRC, k=allt("premium")),
 T(id="uelzener-hundeop-premium", gesellschaft="uelzener-allgemeine-versicherung", anbieter="Uelzener", produkt="Hunde-OP-Versicherung", tarif="PREMIUM", stufe="komfort", quelle=UELT_SRC, k=uelt()),
 T(id="ruv-hundeop-basis", gesellschaft="vereinigte-tierversicherung", anbieter="R+V", produkt="Hunde-OP-Versicherung", tarif="Basis", stufe="basis", quelle=RUVT_SRC, k=ruvt("basis")),
 T(id="ruv-hundeop-premium", gesellschaft="vereinigte-tierversicherung", anbieter="R+V", produkt="Hunde-OP-Versicherung", tarif="Premium", stufe="komfort", quelle=RUVT_SRC, k=ruvt("premium")),
 T(id="ruv-hundeop-exzellent", gesellschaft="vereinigte-tierversicherung", anbieter="R+V", produkt="Hunde-OP-Versicherung", tarif="Exzellent", stufe="premium", quelle=RUVT_SRC, k=ruvt("exzellent")),
 T(id="hansemerkur-hundeop-komfort", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Hunde-OP-Versicherung", tarif="Komfort", stufe="komfort", quelle=HMT_SRC, k=hmt("komfort")),
 T(id="hansemerkur-hundeop-premium", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Hunde-OP-Versicherung", tarif="Premium", stufe="premium", quelle=HMT_SRC, k=hmt("premium")),
 T(id="hansemerkur-hundeop-premiumplus", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Hunde-OP-Versicherung", tarif="Premium plus", stufe="premium", quelle=HMT_SRC, k=hmt("premiumplus")),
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

# Ungeregelte Ja/Nein-Kriterien: nach Katalogregel "nicht eindeutig geregelt = nicht versichert".
# Negativ formulierte Kriterien (keine_...) sind ohne Regelung erfüllt, mit Zweitprüfung.
POSITIV_OHNE_REGEL = {"keine_sonderwartezeit", "keine_altersminderung", "keine_rasseausschluesse"}
ZAHL = {"jahreshoechstleistung", "got_satz", "selbstbeteiligung", "wartezeit", "eintrittsalter"}
def fuelle(k):
    for kid, (w, f, h) in list(k.items()):
        if w is not None or kid in ZAHL or kid == "transparenz_ein_werk": continue
        if kid in POSITIV_OHNE_REGEL: k[kid] = (True, None, "keine Einschränkung in der Quelle genannt?")
        elif kid == "transparenz_uebersicht": k[kid] = (False, None, "keine tabellarische Übersicht in der Quelle")
        else: k[kid] = (False, None, "in der Quelle nicht geregelt")
    if k["transparenz_ein_werk"][0] is None: k["transparenz_ein_werk"] = (False, None, "Leistungen auf mehrere Dokumente verteilt")
    return k
for t in TARIFE: fuelle(t["k"])

root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-tierop.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "tierop"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "tierop", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-tierop.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
