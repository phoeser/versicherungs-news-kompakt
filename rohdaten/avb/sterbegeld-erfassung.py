# Erfassung der Sterbegeld-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Summen in €, Alter in Jahren, Wartezeit/Karenz in Monaten; lebenslange Beitragszahlung = 999.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-sterbegeld.json.
import json, sys, os
O = None
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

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

AZ_SRC = dict(url="https://goa-eportale.allianz.de/E--/--0/E----0159Z0.pdf.download.pdf",
              dokument="Allianz BestattungsSchutzbrief E159, Versicherungsbedingungen Teil A (12/2026), Teil B/C (12/2025); Eckdaten Produktseite allianz.de/vorsorge/sterbegeldversicherung/", stand="2026-12", abgerufen="2026-12-16")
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
     weltweit=(True, "E159 Ziff. 1.3", "Rückholung aus dem Ausland, Krieg im Ausland gedeckt?"),
     pflege_vorziehen=(False, "E159", NG),
     beitragsende_alter=(O, "E159", "Beitragsdauer laut Schein"),
     suizid_karenz=(36, "E159 Ziff. 4.2", None),
     krieg_passiv=(True, "E159 Ziff. 1.3 Abs. 2 d", "Ausland ohne aktive Beteiligung, mandatierte Einsätze"),
     terror=(True, "E159 Ziff. 4.1 Abs. 2 b", "uneingeschränkt bis 1.000 Tote; nur ABC-Einsatz mit Massenwirkung eingeschränkt"),
     abtretung_bestatter=(True, "E159 Ziff. 1.6/3.1", "Bestattungsbevollmächtigter; Abtretung des Kapitalanspruchs"),
     beitragspause=(True, "E159 Ziff. 7.1/7.2", "Beitragsfreistellung bis 3 Jahre mit Wiederherstellung, keine Stundung"),
     schnelle_auszahlung=(False, "E159 Ziff. 1.2", "keine Frist"),
     transparenz_ein_werk=(False, None, "Bedingungen in Teilen A/B/C"),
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

HM_SRC = dict(url="https://k.hansemerkur.de/resource/blob/333360/cd80854983845697ea0b448e6567335a/allgemeine-versicherungsbedingungen-avb--data.pdf",
              dokument="HanseMerkur Senior Care: AVB Private Sterbegeldversicherung (06.2026) und Produktseite hansemerkur.de/sterbegeldversicherung", stand="2026-06", abgerufen="2026-12-16")
def hm():
    P = "AVB 06.2026"; W = "Produktseite"
    return basis(
     unfall_sofort=(True, P + " § 1", "volle Summe auch in den ersten 36 Monaten"),
     staffel_wartezeit=(True, P + " § 1", "gezahlte Beiträge"),
     unfall_doppelt=(False, P, NG), weltweit=(True, P + " § 15", "weltweit, Sanktionen ausgenommen"),
     ueberfuehrung=(False, P, NG), bestattungsservice=(False, P, NG), pflege_vorziehen=(False, P, NG),
     ohne_gesundheitsfragen=(True, W, None),
     versicherungssumme=(20000, W, None), mindestsumme=(3000, W, None),
     eintrittsalter=(80, W, "40 bis 80 Jahre"),
     wartezeit=(36, P + " § 1", None),
     beitragsende_alter=(85, W, None),
     suizid_karenz=(O, None, "im Bedingungswerk nicht geregelt?"),
     krieg_passiv=(False, P + " § 2", "nur bei Überraschung im Ausland bis 28 Tage nach Kriegsbeginn"),
     terror=(True, P + " § 2", "Einschränkung nur bei Massenschäden mit Treuhänderbestätigung"),
     abtretung_bestatter=(True, P + " § 5", "Bezugsrecht und Abtretung möglich, Bestatter nicht ausdrücklich?"),
     beitragspause=(True, P + " § 9", "zinslose Stundung bis 6 Monate"),
     erhoehung_ohne_gp=(False, P, NG),
     ueberschuss=(True, P + " § 4", "Beitragsverrechnung, Schlussüberschuss ab 85"),
     schnelle_auszahlung=(False, P + " § 6", "keine Frist"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"),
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

COS_SRC = dict(url="https://anwendung.cosmosdirekt.de/resource/blob/11064/00449018b95697dddc831467d650cbc1/allgemeine-bedingungen-sterbegeldversicherung-la-1233-a--data.pdf",
               dokument="Cosmos Lebensversicherungs-AG Allgemeine Bedingungen für die Sterbegeldversicherung LA 1233 A (11.22), Tarif CRS; Eckdaten Produktseite cosmosdirekt.de/sterbegeldversicherung/", stand="2022-11", abgerufen="2026-12-16")
def cos():
    P = "AVB LA 1233 A"; NGc = "im Bedingungswerk nicht geregelt"
    return basis(
     unfall_sofort=(True, P + " § 1 Abs. 1", "volle Summe auch in der Wartezeit"),
     staffel_wartezeit=(True, P + " § 1 Abs. 1", "gezahlte Beiträge"),
     unfall_doppelt=(False, P, NGc), weltweit=(True, P + " § 1 Abs. 6", None),
     ueberfuehrung=(False, P, NGc), bestattungsservice=(False, P, NGc),
     ohne_gesundheitsfragen=(True, P, "vollständiger Verzicht auf Gesundheitsfragen"),
     pflege_vorziehen=(False, P + " § 11 Abs. 10", "Vorauszahlungen ausgeschlossen"),
     versicherungssumme=(15000, "Produktseite", None),
     wartezeit=(24, P + " § 1", None),
     suizid_karenz=(36, P + " § 2 Abs. 2", None),
     krieg_passiv=(True, P + " § 2 Abs. 6", "Ausland ohne aktive Beteiligung"),
     terror=(True, P + " § 2 Abs. 7", "Ausschluss nur ABC-Einsatz mit Massenwirkung?"),
     keine_vorerkrankung_ausschluss=(True, P + " § 1", "kein Ausschluss; Wartezeit statt Gesundheitsfragen"),
     abtretung_bestatter=(True, P + " § 10 Abs. 3", "allgemeine Abtretung möglich?"),
     beitragspause=(True, P + " § 7 Abs. 2", "zinslose Stundung bis 24 Monate"),
     erhoehung_ohne_gp=(False, P, NGc),
     ueberschuss=(True, P + " § 3", "Sofortrabatt/Todesfall-Bonus"),
     schnelle_auszahlung=(False, P + " § 8 Abs. 5", "keine Frist"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"),
     transparenz_uebersicht=(True, None, "Eckdaten auf der Produktseite"))
NG = "im Bedingungswerk nicht geregelt"
HUKS_SRC = dict(url="https://www.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_sterbegeld.pdf",
                dokument="HUK-COBURG Allgemeine Versicherungsbedingungen Sterbegeld S 2021.01 V3 (AL7155)", stand="2023-12", abgerufen="2026-12-16")
def huks():
    P = "AVB S 2021.01"
    return basis(
     unfall_sofort=(True, P + " § 1", None), staffel_wartezeit=(True, P + " § 1", "Summe der gezahlten Beiträge"),
     unfall_doppelt=(False, P, NG), weltweit=(True, P + " § 1", None), ueberfuehrung=(False, P, NG), bestattungsservice=(False, P, NG),
     ohne_gesundheitsfragen=(True, P, "keine vorvertragliche Anzeigepflicht zu Gesundheitsfragen im Bedingungswerk, Wartezeit 3 Jahre?"),
     keine_vorerkrankung_ausschluss=(True, P + " § 1", "kein Ausschluss nach der Wartezeit"),
     pflege_vorziehen=(False, P, NG), wartezeit=(36, P + " § 1", None), suizid_karenz=(36, P + " § 1", None),
     krieg_passiv=(True, P + " § 4", "passiv außerhalb Deutschlands"), terror=(False, P, NG),
     abtretung_bestatter=(True, P + " § 13", "Bezugsrecht und Abtretung möglich, Bestatter nicht ausdrücklich?"),
     beitragspause=(True, P + " § 6", "Stundung bis 24 Monate zinsfrei"), erhoehung_ohne_gp=(False, P, NG),
     ueberschuss=(True, P + " § 2", None), schnelle_auszahlung=(False, P + " § 10", "keine Frist"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

BYS_SRC = dict(url="https://www.diebayerische.de/dam/jcr:9d7559c3-1cae-492a-afdd-4639ea60a13b/660800_avb_sterbegeldversicherung.pdf",
               dokument="die Bayerische Allgemeine Bedingungen lebenslange Todesfallversicherung ohne Gesundheitsfragen (Sterbegeld), B 660800, Tarif 25L00", stand="2025-06", abgerufen="2026-12-16")
def bys():
    P = "AVB B 660800"
    return basis(
     unfall_sofort=(True, P + " § 1", "doppelte Summe ab Beginn, Einschränkungen nach § 5"), staffel_wartezeit=(True, P + " § 1", "eingezahlte Beiträge"),
     unfall_doppelt=(True, P + " § 1", None), weltweit=(True, P, "keine räumliche Begrenzung in den AVB?"), ueberfuehrung=(False, P, NG), bestattungsservice=(False, P, NG),
     ohne_gesundheitsfragen=(True, P, "ohne Gesundheitsfragen"), pflege_vorziehen=(False, P, NG),
     wartezeit=(12, P + " § 1", "36 Monate bis Eintrittsalter 49, 24 bei 50–59, 12 ab 60; Einmalbeitrag 6"),
     suizid_karenz=(36, P + " § 4", None), krieg_passiv=(True, P + " § 6", "passiver Aufenthalt im Ausland"), terror=(False, P, NG),
     keine_vorerkrankung_ausschluss=(True, P, "kein Ausschluss geregelt (ohne Gesundheitsfragen)"),
     abtretung_bestatter=(True, P + " § 9", "Bezugsrecht und Abtretung möglich?"),
     beitragspause=(True, P + " § 10", "zinslose Stundung bis 12 Monate"), erhoehung_ohne_gp=(False, P, NG),
     ueberschuss=(True, P + " § 2", None), schnelle_auszahlung=(False, P + " § 7", "keine Frist"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

WGVS_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/leben_sterbegeld.pdf",
                dokument="WGV-Leben Allgemeine Bedingungen Sterbegeldversicherung ABS 01/2026 (7000-2075.0126)", stand="2026-01", abgerufen="2026-12-16")
def wgvs():
    P = "ABS 01/2026"
    return basis(
     unfall_sofort=(True, P + " § 1", "mit Ausnahmen bei bestimmten Unfallursachen"), staffel_wartezeit=(True, P + " § 1", "eingezahlte Beiträge, unverzinst"),
     unfall_doppelt=(False, P, NG), weltweit=(True, P + " § 4", "Krieg im Ausland nur Rückkaufswert"), ueberfuehrung=(False, P, NG), bestattungsservice=(False, P, NG),
     ohne_gesundheitsfragen=(False, P + " § 6", "vorvertragliche Anzeigepflicht zu Gesundheitsfragen"),
     keine_vorerkrankung_ausschluss=(True, P + " § 1", "kein Ausschluss nach 2 Jahren"),
     pflege_vorziehen=(False, P, NG), wartezeit=(24, P + " § 1", None), suizid_karenz=(36, P + " § 5", None),
     krieg_passiv=(False, P + " § 4", "Krieg im Ausland nur Rückkaufswert (Ausnahme überraschend, bis 10. Tag)"), terror=(False, P, NG),
     abtretung_bestatter=(True, P + " § 9", "Bezugsrecht und Abtretung möglich?"),
     beitragspause=(True, P + " § 10", "Stundung nur nach Vereinbarung?"), erhoehung_ohne_gp=(False, P, NG),
     ueberschuss=(True, P + " § 2", None), schnelle_auszahlung=(False, P + " § 7", "keine Frist"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

HANS_SRC = dict(url="https://hannoversche.de/dam/stg/bedingungen/bedingungen-sterbegeldversicherung-2024-03.pdf",
                dokument="Hannoversche Allgemeine Bedingungen Sterbegeldversicherung SG24 (700.0005.27, 03.2024), Tarife L 6-Basis/Plus/Exklusiv", stand="2024-03", abgerufen="2026-12-16")
def hans(st):
    b, pl, ex = st == "basis", st == "plus", st == "exklusiv"; P = "SG24"
    return basis(
     unfall_sofort=(True, P + " § 1", None), staffel_wartezeit=(True, P + " § 1", "gezahlte Beiträge"),
     unfall_doppelt=(False, P + " § 1", "nur optional"), weltweit=(True, P + " § 1", "lebenslang und weltweit"),
     ueberfuehrung=(not b, P + " § 2", None if b else "Aufenthalt max. 45 Tage, bis 20.000 €"), bestattungsservice=(False, P, NG),
     pflege_vorziehen=(ex, P + " § 3", "Beitragsbefreiung ab Pflegegrad 3, vorgezogene Leistung bei Lebenserwartung unter 12 Monaten" if ex else None),
     ohne_gesundheitsfragen=(True, "Produktübersicht 03.2024", "keine Gesundheitsfragen"), wartezeit=(12, "Produktübersicht 03.2024, SG24 § 1 Abs. 2", "wählbar 12–36 Monate"),
     suizid_karenz=(36, P + " § 17", None), keine_vorerkrankung_ausschluss=(True, P, "kein allgemeiner Ausschluss; Pflegeleistung ausgeschlossen bei Antrag auf Pflegegrad vor Abschluss (§ 3 Abs. 2)"), krieg_passiv=(True, P + " § 16", "im Ausland ohne aktive Beteiligung"), terror=(False, P + " § 16", "ABC-Ereignisse nur Rückkaufswert"),
     abtretung_bestatter=(True, P + " § 12", "Bezugsrecht z. B. für den Bestatter"),
     beitragspause=(True, P + " § 9", "zinslos bis 24 Monate"), erhoehung_ohne_gp=(True, P + " § 4", "Dynamik ohne neue Wartezeit?"),
     ueberschuss=(True, P + " § 18", None), schnelle_auszahlung=(False, P + " § 10", "keine Frist"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk für alle Tarife"), transparenz_uebersicht=(False, None, "keine Übersicht"))
IRS_SRC = dict(url="https://interrisk.de/wMedia/docs/sterbegeld-downloads/versicherungsbedingungen/B98_pdf-12.25.18.pdf",
               dokument="InterRisk Bedingungen Sterbegeld (kapitalbildende Lebensversicherung ohne Gesundheitsprüfung mit Unfalltod-Zusatz), B98 12.2025", stand="2025-12", abgerufen="2026-12-16")
def irs():
    P = "B98"
    return basis(
     unfall_sofort=(True, P + " § 1", "Tod binnen eines Jahres nach dem Unfall"), staffel_wartezeit=(True, P + " § 1", "eingezahlte Beiträge"),
     unfall_doppelt=(False, P, NG), weltweit=(False, P + " § 2", "Auslandsreisen bis 45 Tage, 90 Tage je Jahr"),
     ueberfuehrung=(True, P + " § 2", "bis 5.000 € Europa, 10.000 € außereuropäisch"), bestattungsservice=(False, P, "nur Kostenerstattung Überführung"),
     ohne_gesundheitsfragen=(True, P, "ohne Gesundheitsprüfung"), pflege_vorziehen=(False, P, NG),
     wartezeit=(12, P + " § 1", "Einmalbeitrag 6 Monate"), suizid_karenz=(O, None, "keine Karenz im Bedingungswerk genannt?"),
     krieg_passiv=(True, P + " § 5", "passiver Aufenthalt außerhalb Deutschlands"), terror=(False, P + " § 5", "ABC-Einsatz nur Rückkaufswert"),
     keine_vorerkrankung_ausschluss=(True, P, "kein Ausschluss"),
     abtretung_bestatter=(True, P + " § 12", "Bezugsrecht und Abtretung möglich?"),
     beitragspause=(False, P, "nur Beitragsfreistellung"), erhoehung_ohne_gp=(False, P, NG),
     ueberschuss=(True, P + " § 3", "verzinsliche Ansammlung"), schnelle_auszahlung=(False, P, "keine Frist"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk mit Zusatzversicherung"), transparenz_uebersicht=(False, None, "keine Übersicht"))
GOS_SRC = dict(url="https://media.barmenia.de/media/global_media/dokumente/dokumentencenter/bl/bedingungen_3/216805.pdf",
               dokument="Gothaer Sterbegeldversicherung AVB 216805 (Stand 07.24, Version 16.12.2024)", stand="2024-07", abgerufen="2026-12-16")
def gos():
    P = "AVB 216805"
    return basis(
     unfall_sofort=(True, P + " § 3", None), staffel_wartezeit=(True, P + " § 3", "gezahlte Beiträge"),
     unfall_doppelt=(False, P, NG), weltweit=(True, P, "keine räumliche Begrenzung in den AVB?"), ueberfuehrung=(False, P, NG), bestattungsservice=(False, P, NG),
     ohne_gesundheitsfragen=(True, P + " § 1", "ohne Gesundheitsprüfung"), pflege_vorziehen=(False, P, NG),
     keine_vorerkrankung_ausschluss=(True, P, "kein Ausschluss geregelt"),
     wartezeit=(24, P + " § 3", "zwei Versicherungsjahre"), mindestsumme=(1500, P + " § 8", "Mindestsumme bei Herabsetzung?"),
     suizid_karenz=(24, P + " § 4", None),
     krieg_passiv=(True, P + " § 4", "Ausland ohne aktive Beteiligung"), terror=(True, P + " § 4", "Begrenzung nur bei ABC-Einsatz gegen Vielzahl mit Treuhänder?"),
     abtretung_bestatter=(True, P + " Teil B § 5/6", "Bezugsrecht und Abtretung möglich?"),
     beitragspause=(True, P + " § 9", "Stundung bis 12 Monate gegen Zinsen"), erhoehung_ohne_gp=(False, P, NG),
     ueberschuss=(True, P + " § 5", None), schnelle_auszahlung=(False, P, "keine Frist"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk (Teil A/B)"), transparenz_uebersicht=(False, None, "keine Übersicht"))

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
 T(id="huk-sterbegeld", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Sterbegeldversicherung", tarif="Sterbegeld", stufe="premium", quelle=HUKS_SRC, k=huks()),
 T(id="bayerische-sterbegeld", gesellschaft="die-bayerische-lebensversicherung-ag", anbieter="Die Bayerische", produkt="Sterbegeldversicherung", tarif="ohne Gesundheitsfragen (25L00)", stufe="premium", quelle=BYS_SRC, k=bys()),
 T(id="wgv-sterbegeld", gesellschaft="wgv-leben", anbieter="WGV", produkt="Sterbegeldversicherung", tarif="Sterbegeld", stufe="premium", quelle=WGVS_SRC, k=wgvs()),
 T(id="hannoversche-sterbegeld-basis", gesellschaft="hannoversche-lv-ag", anbieter="Hannoversche", produkt="Sterbegeldversicherung", tarif="L 6-Basis", stufe="basis", quelle=HANS_SRC, k=hans("basis")),
 T(id="hannoversche-sterbegeld-plus", gesellschaft="hannoversche-lv-ag", anbieter="Hannoversche", produkt="Sterbegeldversicherung", tarif="L 6-Plus", stufe="komfort", quelle=HANS_SRC, k=hans("plus")),
 T(id="hannoversche-sterbegeld-exklusiv", gesellschaft="hannoversche-lv-ag", anbieter="Hannoversche", produkt="Sterbegeldversicherung", tarif="L 6-Exklusiv", stufe="premium", quelle=HANS_SRC, k=hans("exklusiv")),
 T(id="interrisk-sterbegeld", gesellschaft="interrisk-lebensversicherung", anbieter="InterRisk", produkt="Sterbegeldversicherung", tarif="ohne Gesundheitsprüfung (B98)", stufe="premium", quelle=IRS_SRC, k=irs()),
 T(id="gothaer-sterbegeld", gesellschaft="gothaer-leben-ag", anbieter="BarmeniaGothaer", produkt="Gothaer Sterbegeldversicherung", tarif="Sterbegeld", stufe="premium", quelle=GOS_SRC, k=gos()),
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
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "sterbegeld", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-sterbegeld.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
