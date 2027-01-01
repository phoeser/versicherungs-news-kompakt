# Erfassung der Berufsunfähigkeits-Tarife (selbstständige BU) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Renten in € monatlich, Alter in Jahren, Befristung in Monaten (0 = keine). Ohne Zusatzbausteine;
# wählbare Optionen ohne Gesundheitsprüfung (Dynamik) zählen als vorhanden, Bausteine gegen Mehrbeitrag nicht.
# Erzeugt daten/avb/tarife-bu.json.
import json, sys, os
O = None
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    kat = json.load(open(os.path.join(root, "daten/avb/kriterien-bu.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


HUK_SRC = dict(url="https://www.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_berufsunfaehigkeit.pdf",
               dokument="HUK-COBURG Allgemeine Bedingungen für die Berufsunfähigkeitsversicherung SBU 2022.01 V3 (AL7132), Produktlinien Classic/Premium Schutz/Premium Plus Schutz", stand="2023-12", abgerufen="2026-12-16")
def huk(st):
    c, pp = st == "classic", st == "premiumplus"; pr = not c; P = "SBU 2022.01"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 2 Abs. 12", None),
     prognose_6_monate=(pr, P + " § 2 Abs. 1/2", "Prognose 6 Monate" if pr else "Prognose 3 Jahre; 6 Monate Fortdauer gelten als BU"),
     rueckwirkend=(pr, P + " § 1 Abs. 3", "Leistung ab Eintritt auch bei später Meldung" if pr else "Leistung erst ab Monat nach Meldung"),
     au_klausel=(True, P + " § 2 Abs. 8, § 1 Abs. 7", "6 Monate Krankschreibung, max. 24 Monate"),
     pflege_bu=(pr, P + " § 2 Abs. 4", "3 Verrichtungen, 6 Monate" if pr else None),
     ausscheiden_beruf=(True, P + " § 2 Abs. 14", "letzter Beruf und Lebensstellung, ohne Frist"),
     nachversicherung_ereignis=(True, P + " § 12", "bis Alter 49; Premium mehr Anlässe"),
     nachversicherung_rente=(500, P + " § 12 Abs. 5", "insgesamt bis zur Anfangsrente"),
     nachversicherung_ohne_anlass=(pr, P + " § 12 Abs. 4", "einmal in den ersten 5 Jahren, unter 35" if pr else None),
     verlaengerung_ohne_gp=(pr, P + " § 12 Abs. 11", "bei Anhebung der Regelaltersgrenze, bis 70" if pr else None),
     weltweit=(True, P + " § 1 Abs. 1", None),
     wiedereingliederung=(pp, P + " § 1 Abs. 18/19", "6 Monatsrenten Wiedereingliederungshilfe, Reha-Kosten" if pp else "nur Premium Plus"),
     infektionsklausel=(pr, P + " § 2 Abs. 5", "Tätigkeitsverbot nach § 31 IfSG" if pr else None),
     bu_grad=(50, P + " § 1 Abs. 2", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(5 if pr else 0, P + " § 2 Abs. 13", "Verzicht bei weniger als 5 Mitarbeitern bzw. Akademikern" if pr else "kein Verzicht"),
     rente_max=(2500, P + " § 12 Abs. 7", "30.000 € Jahresrente, max. 80 % des Nettoeinkommens"),
     keine_arztanordnung=(True, P + " § 8 Abs. 3", "nur Hilfsmittel des täglichen Lebens"),
     krieg_passiv=(True, P + " § 6 f", "Ausland ohne aktive Beteiligung"),
     terror=(True, P + " § 6 g", "Ausschluss nur ABC mit Massenwirkung, bis 1.000 Betroffene gedeckt"),
     ruecktritt_frist=(5, P + " § 7 Abs. 16", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P + " § 2 Abs. 15", "keine Anzeigepflicht bei Berufswechsel"),
     nachpruefung_fair=(False, P + " § 10 Abs. 1", "neu erworbene Fähigkeiten zählen"),
     stundung_pruefung=(True, P + " § 1 Abs. 11", None),
     beitragsstundung=(pr, P + " § 15 Abs. 7", "zinslos bis 24 Monate" if pr else "nur Premium"),
     befristung_anerkenntnis=(0, P + " § 9 Abs. 2", "Verzicht auf befristete Anerkenntnisse"),
     entscheidung_frist=(False, P + " § 9 Abs. 3", "Eingangsbestätigung 5 Arbeitstage, Status alle 4 Wochen, keine Entscheidungsfrist?"),
     leistungsdynamik=(True, P + " § 1 Abs. 14", "wenn vereinbart"),
     beitragsdynamik=(True, P + " § 12 Abs. 6", "Dynamik vereinbar?"),
     gutachten_kosten=(True, P + " § 8 Abs. 2", None),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk für alle Linien"), transparenz_uebersicht=(False, None, "keine Übersicht"))

COS_SRC = dict(url="https://www.cosmosdirekt.de/resource/blob/88938/6e8caa7125a3fa6868a476f25be46150/allg-bedingungen-berufsunfaehigkeitsversicherung-la-1235-a--data.pdf",
               dokument="Cosmos Lebensversicherungs-AG Allgemeine Bedingungen für die Berufsunfähigkeits-Versicherung LA 1235 A (05.26); Optionen in Besonderen Bedingungen LA 1235 B ff.", stand="2026-05", abgerufen="2026-12-16")
def cos():
    P = "LA 1235 A"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 2 Abs. 3", None),
     prognose_6_monate=(False, P + " § 2 Abs. 1/2", "Prognose 36 Monate; 6 Monate Fortdauer gelten als BU"),
     rueckwirkend=(True, P + " § 1 Abs. 3", "rückwirkend für die nachgewiesene Zeit"),
     au_klausel=(False, P, NG),
     pflege_bu=(True, P + " § 2 Abs. 8", "2 von 10 Verrichtungen"),
     ausscheiden_beruf=(True, P + " § 2 Abs. 7", "Beruf beim Ausscheiden"),
     nachversicherung_ereignis=(True, P + " § 18", "4 Anlässe, bis Alter 50"),
     nachversicherung_rente=(500, P + " § 18", "1.500 € bei Berufsstart, insgesamt 2.000 €"),
     nachversicherung_ohne_anlass=(False, P + " § 19", "Erhöhung nur mit Gesundheitsprüfung"),
     verlaengerung_ohne_gp=(True, P + " § 21", "bei Anhebung der Regelaltersgrenze, bis Alter 50"),
     weltweit=(True, P + " § 1 Abs. 6", None),
     wiedereingliederung=(False, P, NG),
     infektionsklausel=(True, P + " § 2 Abs. 5", "vollständiges Tätigkeitsverbot ab 6 Monaten"),
     bu_grad=(50, P + " § 2 Abs. 1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(5, P + " § 2 Abs. 5", "Verzicht bei weniger als 5 Mitarbeitern"),
     keine_arztanordnung=(True, P + " § 10 Abs. 4", "Operationen unzumutbar"),
     krieg_passiv=(True, P + " § 3 f", "Ausland ohne aktive Beteiligung, NATO/UN-Einsätze"),
     terror=(True, P + " § 3 d", "kein Terror-Ausschluss"),
     ruecktritt_frist=(5, P + " § 24 Abs. 7", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P + " § 20", "keine Anzeigepflicht"),
     nachpruefung_fair=(False, P + " § 12 Abs. 1", "neu erworbene Fähigkeiten zählen"),
     stundung_pruefung=(True, P + " § 8 Abs. 7", None),
     beitragsstundung=(True, P + " § 8 Abs. 2", "zinslos bis 12 Monate"),
     befristung_anerkenntnis=(0, P + " § 11 Abs. 4", "Verzicht"),
     entscheidung_frist=(True, P + " § 11 Abs. 2", "10 Arbeitstage nach vollständigen Unterlagen"),
     leistungsdynamik=(False, P, "nicht in den Allgemeinen Bedingungen?"),
     beitragsdynamik=(False, P, NG),
     gutachten_kosten=(True, P + " § 10 Abs. 2", None),
     transparenz_ein_werk=(False, None, "Optionen in mehreren Besonderen Bedingungen"), transparenz_uebersicht=(False, None, "keine Übersicht"))

WGV_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/bu.pdf",
               dokument="WGV-Lebensversicherung AG Allgemeine Bedingungen für die Berufsunfähigkeitsversicherung ABU 01/2026 (7000-2025.0126)", stand="2026-01", abgerufen="2026-12-16")
def wgv():
    P = "ABU 01/2026"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 2 Abs. 1", None),
     prognose_6_monate=(True, P + " § 2 Abs. 1", None),
     rueckwirkend=(True, P + " § 1 Abs. 3", "max. 3 Jahre, unverschuldet unbegrenzt"),
     au_klausel=(False, P, "nicht in den ABU?"),
     pflege_bu=(True, P + " § 1 Abs. 2, § 2 Abs. 6–8", "3 Verrichtungen"),
     ausscheiden_beruf=(True, P + " § 2 Abs. 5", "bei vorübergehendem Ausscheiden?"),
     nachversicherung_ereignis=(True, P + " § 11 Abs. 7", "bis Alter 44, viele Anlässe"),
     nachversicherung_rente=(500, P + " § 11 Abs. 10", "max. 50 % je Ereignis, insgesamt 2.500 €"),
     nachversicherung_ohne_anlass=(True, P + " § 11 Abs. 8", "einmal in den ersten 5 Jahren, bis 40"),
     verlaengerung_ohne_gp=(True, P + " § 11 Abs. 1–4", "bei Anhebung der Regelaltersgrenze, bis 70"),
     weltweit=(True, P + " § 1 Abs. 7", None),
     wiedereingliederung=(True, P + " § 1 Abs. 1 d", "6 Monatsrenten"),
     infektionsklausel=(True, P + " § 2 Abs. 11", None),
     bu_grad=(50, P + " § 2 Abs. 1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(0, P + " § 2 Abs. 2", "zumutbare Umorganisation, keine Mitarbeitergrenze"),
     keine_arztanordnung=(True, P + " § 7 Abs. 3", "keine invasive Behandlung nötig"),
     krieg_passiv=(False, P + " § 5 f", "im Ausland nur bei überraschendem Kriegsausbruch bis zum 10. Tag"),
     terror=(True, P + " § 5 g", "Ausschluss nur ABC mit Massenwirkung?"),
     ruecktritt_frist=(5, P + " § 6 Abs. 17", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P + " § 2 Abs. 4", "keine Gefahrerhöhungsregel"),
     nachpruefung_fair=(False, P + " § 9 Abs. 1", "neu erworbene Fähigkeiten zählen"),
     stundung_pruefung=(True, P + " § 1 Abs. 6", None),
     beitragsstundung=(True, P + " § 14 Abs. 5", "bis 12 Monate, mit Rückkaufswert"),
     befristung_anerkenntnis=(0, P + " § 8 Abs. 2", "ausgeschlossen"),
     entscheidung_frist=(False, P + " § 8 Abs. 1", "keine Frist"),
     leistungsdynamik=(True, P + " § 1 Abs. 1 c", "wählbar"),
     beitragsdynamik=(True, "Besondere Bedingungen § 1", "3–10 % jährlich"),
     gutachten_kosten=(True, P + " § 7 Abs. 2, § 9 Abs. 2", None),
     transparenz_ein_werk=(False, None, "Dynamik in Besonderen Bedingungen"), transparenz_uebersicht=(False, None, "keine Übersicht"))

UNI_SRC = dict(url="https://universa.de/site/assets/files/112016/lvb-001_avb_exklusivsbu.pdf",
               dokument="uniVersa Allgemeine Versicherungsbedingungen Exklusiv SBU 25 (LVB-001 01.25)", stand="2025-01", abgerufen="2026-12-16")
def uni():
    P = "LVB-001 01.25"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 2 Abs. 3", "Einkommensminderung über 20 % unzumutbar"),
     prognose_6_monate=(True, P + " § 2 Abs. 1", None),
     rueckwirkend=(True, P + " § 2 Abs. 22", "keine Meldefrist"),
     au_klausel=(False, P + " § 3", "§ 3 (AU) unbesetzt"),
     pflege_bu=(True, P + " § 1 Abs. 2", "auch unter 50 % BU"),
     ausscheiden_beruf=(True, P + " § 2 Abs. 4", None),
     nachversicherung_ereignis=(True, P + " § 20 Abs. 1", "viele Anlässe, bis Alter 47"),
     nachversicherung_rente=(500, P + " § 20 Abs. 4", "max. 50 % bzw. 6.000 € Jahresrente je Anlass"),
     nachversicherung_ohne_anlass=(True, P + " § 20 Abs. 2", "nach 5 und 10 Jahren"),
     verlaengerung_ohne_gp=(True, P + " § 22", "bei Anhebung der Regelaltersgrenze, bis 70"),
     weltweit=(True, P + " § 1 Abs. 10", "auch bei Wohnsitz im Ausland"),
     wiedereingliederung=(False, P, NG),
     infektionsklausel=(True, P + " § 2 Abs. 5", None),
     bu_grad=(50, P + " § 1 Abs. 1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(11, P + " § 2 Abs. 1", "Verzicht bei weniger als 11 Mitarbeitern inkl. Inhaber"),
     rente_max=(2500, P + " § 20 Abs. 4", "30.000 € Jahresrente gesamt?"),
     keine_arztanordnung=(True, P + " § 12 Abs. 4", "keine Operationen, keine Diäten"),
     krieg_passiv=(True, P + " § 6 Abs. 2 a", None),
     terror=(True, P + " § 6 Abs. 2 e", "Ausschluss nur ABC mit Massenwirkung"),
     ruecktritt_frist=(5, P + " § 7 Abs. 14", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P + " § 2 Abs. 21", "Berufswechsel nicht anzeigepflichtig"),
     nachpruefung_fair=(True, P + " § 15 Abs. 1", "Verweisung nur bei gleicher Lebensstellung"),
     stundung_pruefung=(True, P + " § 1 Abs. 8", None),
     beitragsstundung=(True, P + " § 10 Abs. 6", "einmal bis 24 Monate zinslos"),
     befristung_anerkenntnis=(0, P + " § 14 Abs. 1", "Verzicht"),
     entscheidung_frist=(True, P + " § 14 Abs. 1", "3 Wochen nach vollständigen Unterlagen"),
     leistungsdynamik=(True, P + " § 1 Abs. 1 c", "wählbar"),
     beitragsdynamik=(True, P + " Abschnitt 3", "Besondere Bedingungen BU mit Dynamik?"),
     gutachten_kosten=(True, P + " § 12 Abs. 3", None),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

BY_SRC = dict(url="https://diebayerische.de/dam/jcr:c558b98c-36b0-4ce5-9f14-f4778af12ff3/660110_avb_bu-protect.pdf",
              dokument="Die Bayerische BU PROTECT, Allgemeine Bedingungen für die Berufsunfähigkeits-Versicherung mit erweiterten Leistungen (B 660110, 25L07) und Leistungsübersicht B 660302 (06.24)", stand="2025-01", abgerufen="2026-12-16")
def bay():
    P = "B 660110"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 2 Abs. 1", None),
     prognose_6_monate=(True, P + " § 2 Abs. 1", None),
     rueckwirkend=(True, P + " § 1 Abs. 1, § 22", "Kürzung nur bei grober Fahrlässigkeit nach Hinweis?"),
     au_klausel=(False, P + " §§ 6–8", "nur als Option AU-Schutz"),
     pflege_bu=(True, P + " § 1 Abs. 2", "auch unter 50 % BU"),
     ausscheiden_beruf=(True, P + " § 2 Abs. 4", None),
     nachversicherung_ereignis=(True, "Leistungsübersicht B 660302 (06.24)", "20 Ereignisse bis Alter 50, insgesamt bis 48.000 € Jahresrente"),
     nachversicherung_ohne_anlass=(True, "Leistungsübersicht B 660302 (06.24)", "einmal in den ersten 5 Jahren, bis Alter 45"),
     verlaengerung_ohne_gp=(True, "Leistungsübersicht B 660302 (06.24)", "bei Anhebung der Regelaltersgrenze"),
     beitragsdynamik=(True, "Leistungsübersicht B 660302 (06.24)", "wählbar 2–5 %"),
     weltweit=(True, P + " § 1 Abs. 8", None),
     wiedereingliederung=(False, P + " § 9", "nur mit Prestige-Schutz"),
     infektionsklausel=(True, P + " § 2 Abs. 11", None),
     bu_grad=(50, P + " § 2 Abs. 1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(5, P + " § 2 Abs. 2", "bis 5 Mitarbeiter inkl. Inhaber"),
     keine_arztanordnung=(False, P, "im gelesenen Teil nicht geregelt?"),
     krieg_passiv=(True, P + " § 14 a", None),
     terror=(True, P + " § 14 g", "ABC nur bei Massenereignis ausgeschlossen"),
     ruecktritt_frist=(5, P + " § 15 Abs. 16", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P + " § 16", "Verzicht auf Anzeige gefahrerhöhender Umstände"),
     nachpruefung_fair=(False, P + " § 21 Abs. 1", "neu erworbene Fähigkeiten zählen"),
     stundung_pruefung=(True, P + " § 1 Abs. 7", None),
     beitragsstundung=(False, P + " § 25 Abs. 5", "nur nach Vereinbarung"),
     befristung_anerkenntnis=(12, P + " § 20 Abs. 2", "einmalig bis 12 Monate"),
     entscheidung_frist=(False, P + " § 20 Abs. 1", "keine Frist"),
     leistungsdynamik=(True, P + " § 1 Abs. 1 c", "wählbar"),
     gutachten_kosten=(True, P + " § 17 Abs. 2", None),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk, Optionen enthalten"), transparenz_uebersicht=(False, None, "keine Übersicht"))

HAN_SRC = dict(url="https://www.hannoversche.de/dam/bu-eu/bedingungen/bedingungen-einkommensabsicherung-aktuell.pdf",
               dokument="Hannoversche Allgemeine Bedingungen für die Berufsunfähigkeitsversicherung SBU26 (Einkommensabsicherung BEDE26, 700.0005.36), Tarife Premium/Premium-Plus/Premium-Exklusiv", stand="2026-08", abgerufen="2026-12-16")
def han(st):
    p = st == "premium"; ex = st == "exklusiv"; P = "SBU26"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 5", None),
     prognose_6_monate=(True, P + " § 5 Abs. 1", None),
     rueckwirkend=(True, P + " § 14 Abs. 4, § 15", "rückwirkend ab Eintritt; Kürzung nur bei grober Fahrlässigkeit nach Hinweis?"),
     au_klausel=(not p, P + (" § 3" if ex else " § 2"), None if p else ("bis 36 Monatsrenten" if ex else "bis 24 Monatsrenten")),
     pflege_bu=(True, P + " § 5 Abs. 4–7", "täglicher Hilfebedarf ab 90 Minuten"),
     ausscheiden_beruf=(True, P + " § 5 Abs. 3", None),
     nachversicherung_ereignis=(True, P + " § 7 Abs. 1 a", "bis Alter 50"),
     nachversicherung_rente=(O, P + " § 7 Abs. 2", "max. 50 % der Ausgangsrente je Erhöhung, kein fester Eurobetrag"),
     nachversicherung_ohne_anlass=(True, P + " § 7 Abs. 1 b", "zum 5. Stichtag, max. 6.000 € Jahresrente"),
     verlaengerung_ohne_gp=(True, P + " § 7 Abs. 8–9", "bei Anhebung der Regelaltersgrenze, bis 70"),
     weltweit=(True, P + " § 1 Abs. 1", None),
     wiedereingliederung=(True, P + " § 1 Abs. 4", "12 Monatsrenten nach 3 Jahren Leistung, max. 15.000 €"),
     infektionsklausel=(True, P + " § 5", None),
     bu_grad=(50, P + " § 1 Abs. 1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(10, P + " § 5", "Verzicht bei weniger als 10 Vollzeitmitarbeitern"),
     rente_max=(4000, P + " § 7 Abs. 1 Nr. 5", "48.000 € Jahresrente nach Nachversicherung?"),
     keine_arztanordnung=(False, P, "im gelesenen Text nicht geregelt?"),
     krieg_passiv=(True, P + " § 9 b", None),
     terror=(True, P + " § 9 g", "ABC nur über 1.000 Gefährdete ausgeschlossen"),
     ruecktritt_frist=(5, P + " § 11 Abs. 13", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P, "keine Gefahrerhöhungsregel?"),
     nachpruefung_fair=(False, P + " § 14 Abs. 1", "neu erworbene Fähigkeiten zählen"),
     stundung_pruefung=(True, P + " § 23 Abs. 3", None),
     beitragsstundung=(True, P + " § 23 Abs. 1", "zinslos bis 24 Monate, insgesamt 36"),
     befristung_anerkenntnis=(0, P + " § 13 Abs. 2", "Verzicht"),
     entscheidung_frist=(True, P + " § 13", "5 Arbeitstage nach Unterlagen: Entscheidung oder nächste Schritte"),
     leistungsdynamik=(True, P + " § 6 Abs. 14", "Tarif-Option L"),
     beitragsdynamik=(True, P + " § 6 Abs. 3–5", "Tarif-Option D"),
     gutachten_kosten=(True, P + " § 12 Abs. 2, § 14 Abs. 2", None),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk für alle Tarife"), transparenz_uebersicht=(False, None, "keine Übersicht"))

SL_SRC = dict(url="https://www.swisslife.de/content/dam/de/documents/49/8855.pdf",
              dokument="Swiss Life Allgemeine Bedingungen selbstständige Berufsunfähigkeitsversicherung AVB_EV_SBU_2025_01 (SBU, SBU plus, SBU 4U)", stand="2025-01", abgerufen="2026-12-16")
def sl():
    P = "AVB_EV_SBU_2025_01"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " Ziff. 9.1", None),
     prognose_6_monate=(True, P + " Ziff. 9.1", None),
     rueckwirkend=(True, P + " Ziff. 16.1/16.3", "keine Meldefrist; Kürzung nur bei grober Fahrlässigkeit"),
     keine_arztanordnung=(True, P + " Ziff. 16.1.4", "nur harmlose Hilfsmittel/Behandlungen, Operationen nicht"),
     au_klausel=(False, P + " Ziff. 9.5", "nur gegen Mehrbeitrag"),
     pflege_bu=(True, P + " Ziff. 9.4", "ab Pflegegrad 2 bzw. 3 von 6 Verrichtungen"),
     ausscheiden_beruf=(True, P + " Ziff. 11", "letzte Tätigkeit und Lebensstellung"),
     nachversicherung_ereignis=(True, P + " Ziff. 32", "je Ereignis bis 50 % der Rente, insgesamt bis 3.000 € (Karriere 4.000 €) Monatsrente"),
     nachversicherung_ohne_anlass=(True, P + " Ziff. 32", "ereignisunabhängig in den ersten 5 Versicherungsjahren"),
     verlaengerung_ohne_gp=(True, P + " Kapitel J", "bei Anhebung der Regelaltersgrenze ohne Risikoprüfung"),
     weltweit=(True, P + " Ziff. 12.8", None),
     wiedereingliederung=(True, P + " Ziff. 12.2.2–12.2.4", "Umschulungshilfe 1.500 €, Umorganisationshilfe, Reha bis 2.000 €"),
     infektionsklausel=(True, P + " Ziff. 9.2", None),
     bu_grad=(50, P + " Ziff. 9.1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(5, P + " Ziff. 10.1", "Verzicht bei weniger als 5 Mitarbeitern bzw. Akademikern"),
     krieg_passiv=(True, P + " Ziff. 15", None),
     terror=(True, P + " Ziff. 15", "Ausschluss nur ABC mit Massenwirkung"),
     ruecktritt_frist=(5, P + " Ziff. 16.2.5", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P + " Ziff. 11", "Berufswechsel nicht anzeigepflichtig"),
     nachpruefung_fair=(True, P + " Ziff. 14", "Lebensstellung wird berücksichtigt"),
     stundung_pruefung=(True, P + " Ziff. 12.6", "auch während Gerichtsverfahren"),
     beitragsstundung=(True, P + " Ziff. 8.4", "zinslos bis 24 Monate, Rechtsanspruch"),
     befristung_anerkenntnis=(12, P + " Ziff. 13", "nur ausnahmsweise bis 12 Monate"),
     entscheidung_frist=(True, P + " Ziff. 13", "10 Arbeitstage nach vollständigen Unterlagen"),
     leistungsdynamik=(True, P + " Ziff. 12.2.5", "wählbar"),
     beitragsdynamik=(True, P + " Ziff. 6", "wählbar"),
     gutachten_kosten=(True, P + " Ziff. 16.1.1", None),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk für alle Varianten"), transparenz_uebersicht=(False, None, "keine Übersicht"))

AZ_SRC = dict(url="https://goa-eportale.allianz.de/E-F/ID0/E-FID0356Z0.pdf.open.pdf",
              dokument="Allianz Selbstständige BerufsunfähigkeitsPolice, Versicherungsbedingungen E356 (EFIDA0356Z0, Version 37 vom 30.11.2026)", stand="2026-12", abgerufen="2026-12-18")
def az():
    P = "E356"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " Ziff. 1.4 Abs. 1 c", None),
     prognose_6_monate=(True, P + " Ziff. 1.4 Abs. 1 a", None),
     rueckwirkend=(True, P + " Ziff. 6.1", "rückwirkend für die nachgewiesene Zeit"),
     au_klausel=(False, P, "im gelesenen Teil nicht enthalten?"),
     pflege_bu=(True, P + " Ziff. 1.4 Abs. 4", "ab Pflegegrad 2"),
     ausscheiden_beruf=(True, P + " Ziff. 1.4 Abs. 3", None),
     nachversicherung_ereignis=(True, P + " Ziff. 12.1 Abs. 2", "Anlässe wie Geburt, Heirat, Berufsstart; innerhalb 12 Monaten"),
     nachversicherung_rente=(500, P + " Ziff. 12.1 Abs. 5", "600–6.000 € Jahresrente je Erhöhung, insgesamt 18.000 €"),
     nachversicherung_ohne_anlass=(True, P + " Ziff. 12.1 Abs. 1", "in den ersten 5 Jahren"),
     verlaengerung_ohne_gp=(True, P + " Ziff. 12.2", "bei Anhebung der Regelaltersgrenze, bis Alter 55 bei Verlängerung"),
     ruecktritt_frist=(5, P + " Teil C Anzeigepflicht", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P, "keine Anzeigepflicht bei Berufswechsel geregelt"),
     beitragsstundung=(True, P + " Ziff. 10", "zinslos bis 2 Jahre, anlassunabhängig"),
     beitragsdynamik=(True, P + " Abänderung BSBV6", "dynamischer Zuwachs wählbar"),
     weltweit=(True, P + " Ziff. 1.6", None),
     wiedereingliederung=(True, P + " Ziff. 1.3", "bis eine halbe Jahresrente"),
     infektionsklausel=(True, P + " Ziff. 1.4 Abs. 2", None),
     bu_grad=(50, P + " Ziff. 1.1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(10, P + " Ziff. 1.4 Abs. 1 f", "Verzicht bei weniger als 10 Mitarbeitern bzw. Akademikern"),
     keine_arztanordnung=(True, P + " Ziff. 6.2", "Operationen unzumutbar"),
     krieg_passiv=(True, P + " Ziff. 5 b", None),
     terror=(True, P + " Ziff. 5 f/g", "uneingeschränkt bis 1.000 Betroffene"),
     nachpruefung_fair=(False, P + " Ziff. 6.3", "neu erworbene Fähigkeiten zählen"),
     stundung_pruefung=(True, P + " Ziff. 1.1 Abs. 2 b", "Nachzahlung bis 48 Monate"),
     befristung_anerkenntnis=(0, P + " Ziff. 7", "ausdrücklicher Verzicht"),
     entscheidung_frist=(True, P + " Ziff. 7", "2 Wochen nach vollständigen Unterlagen"),
     leistungsdynamik=(False, P + " Ziff. 2.2.3", "nur Erhöhungsrecht bei sinkender Überschussrente"),
     gutachten_kosten=(True, P + " Ziff. 6.1", None),
     transparenz_ein_werk=(False, None, "Teile A/B/C"), transparenz_uebersicht=(False, None, "keine Übersicht"))

AL_SRC = dict(url="https://www.alte-leipziger.de/bedingungen-allgemeine-bedingungen-berufsunfaehigkeitsversicherung-pm2300.pdf",
              dokument="Alte Leipziger Allgemeine Bedingungen für die Berufsunfähigkeitsversicherung Tarife BV10/BV11 (pm 2300)", stand="2026-01", abgerufen="2026-12-16")
def al():
    P = "pm 2300"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 8 Abs. 1", None),
     prognose_6_monate=(True, P + " § 8 Abs. 1", None),
     rueckwirkend=(True, P + " § 14 Abs. 1", "rückwirkend ab Eintritt"),
     au_klausel=(True, P + " § 10", "4 Monate + Prognose bzw. 6 Monate, max. 24 Monate"),
     pflege_bu=(True, P + " § 11", "ab Pflegegrad 2"),
     ausscheiden_beruf=(True, P + " § 8 Abs. 7", None),
     nachversicherung_ereignis=(True, P + " § 25 Abs. 2", "bis Alter 50"),
     nachversicherung_rente=(500, P + " § 25 Abs. 2", "6.000 € Jahresrente je Ereignis"),
     nachversicherung_ohne_anlass=(True, P + " § 25 Abs. 1", "Ausbaugarantie in 5 Jahren, bis Alter 40"),
     verlaengerung_ohne_gp=(True, P + " § 26 Abs. 1", "bis 5 Jahre bei Anhebung der Regelaltersgrenze"),
     weltweit=(True, P + " § 7 Abs. 8", None),
     wiedereingliederung=(True, P + " § 7 Abs. 6, § 16 Abs. 4", "Reha bis 6.000 €, Starthilfe 6 Monatsrenten"),
     infektionsklausel=(True, P + " § 8 Abs. 6", None),
     bu_grad=(50, P + " § 8 Abs. 1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(5, P + " § 8 Abs. 3", "Verzicht bei weniger als 5 Mitarbeitern"),
     rente_max=(3000, P + " § 25 Abs. 1", "36.000 € Jahresrente für Ausbau/Nachversicherung?"),
     keine_arztanordnung=(True, P + " § 14 Abs. 4", "keine Operationen"),
     krieg_passiv=(True, P + " § 12", "auch mandatierte Bundeswehreinsätze"),
     terror=(True, P + " § 12", "begrenzte Ereignisse gedeckt"),
     ruecktritt_frist=(5, P + " § 3 Abs. 6", "10 Jahre bei Vorsatz"),
     keine_gefahrerhoehung=(True, P + " § 7 Abs. 8", "keine Meldepflicht"),
     nachpruefung_fair=(False, P + " § 16 Abs. 1", "neu erworbene Kenntnisse zählen, Lebensstellung geschützt"),
     stundung_pruefung=(True, P + " § 7 Abs. 7", "Nachzahlung bis 48 Raten"),
     beitragsstundung=(True, P + " § 23", "Pause oder zinslose Stundung bis 24 Monate"),
     befristung_anerkenntnis=(12, P + " § 15 Abs. 2", "einmalig, mit sachlichem Grund"),
     entscheidung_frist=(True, P + " § 15 Abs. 1", "8 Arbeitstage"),
     leistungsdynamik=(True, P + " § 7 Abs. 1", "wählbar"),
     beitragsdynamik=(True, P + " § 9", "im Anhang geregelt?"),
     gutachten_kosten=(True, P + " § 14 Abs. 2", None),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(True, None, "Highlights mit Fundstellen (pv401)"))

SI_SRC = dict(url="https://partner-dok.signal-iduna.de/content/dam/si-documents/2/23/23196xx.pdf.coredownload.inline.pdf",
              dokument="SIGNAL IDUNA SI WorkLife EXKLUSIV-PLUS, Allgemeine Bedingungen Berufsunfähigkeit, mit Besonderen Bedingungen Ausbaugarantie und Beitragsdynamik (01.2026)", stand="2026-01", abgerufen="2026-12-16")
def si():
    P = "SI WorkLife 01.2026"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 2 Abs. 1", None),
     prognose_6_monate=(True, P + " § 2 Abs. 1", None),
     rueckwirkend=(False, P + " § 16", "nicht ausdrücklich geregelt?"),
     au_klausel=(False, P, "im gelesenen Teil nicht enthalten?"),
     pflege_bu=(True, P + " § 2 Abs. 13–16", "2 Verrichtungen"),
     nachversicherung_ereignis=(True, "BB Ausbaugarantie 2320000 (01.2026)", "Ereignisse wie Heirat, Geburt, Immobilienkauf, Einkommensplus"),
     nachversicherung_rente=(500, "BB Ausbaugarantie 2320000 (01.2026)" + " Ziff. 3", "max. 6.000 € Jahresrente je Ausbau"),
     nachversicherung_ohne_anlass=(True, "BB Ausbaugarantie 2320000 (01.2026)", "in den ersten 5 Jahren, bis Alter 40"),
     verlaengerung_ohne_gp=(True, "BB Ausbaugarantie 2320000 (01.2026)" + " Ziff. 5", None),
     keine_arztanordnung=(True, P + " Mitwirkungspflichten", "nur zumutbare Hilfsmittel und gefahrlose Behandlungen"),
     keine_gefahrerhoehung=(True, P, "Berufswechsel nicht anzeigepflichtig, Beitragsprüfung auf Wunsch"),
     beitragsdynamik=(True, "BB Beitragsdynamik 2320100 (01.2026)", "wählbar"),
     ausscheiden_beruf=(True, P + " § 2 Abs. 11", None),
     weltweit=(True, P + " § 1 Abs. 8", None),
     wiedereingliederung=(True, P + " § 13", "bis 12 Monatsrenten, max. 12.000 €"),
     infektionsklausel=(True, P + " § 2 Abs. 12", None),
     bu_grad=(50, P + " § 2 Abs. 1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(10, P + " § 2 Abs. 2", "Verzicht bei weniger als 10 Mitarbeitern"),
     krieg_passiv=(True, P + " § 8 Abs. 2 a", None),
     terror=(True, P + " § 8 Abs. 2 f", "Ausschluss nur ABC mit Massenwirkung"),
     ruecktritt_frist=(5, P + " § 9 Abs. 16", "10 Jahre bei Vorsatz/Arglist"),
     nachpruefung_fair=(False, P + " § 15 Abs. 2", "neu erworbene Fähigkeiten zählen"),
     stundung_pruefung=(True, P + " § 1 Abs. 7", None),
     beitragsstundung=(True, P + " § 21 Abs. 1", "zinslos bis 24 Monate"),
     befristung_anerkenntnis=(12, P + " § 12 Abs. 3", "einmalig im Einzelfall"),
     entscheidung_frist=(True, P + " § 12 Abs. 2", "5 Arbeitstage"),
     leistungsdynamik=(True, P + " § 1 Abs. 1", "wählbar"),
     gutachten_kosten=(True, P + " § 10 Abs. 2", None),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

VB_SRC = dict(url="https://bav.volkswohl-bund.de/wp-content/uploads/2025/08/BED.SBU_.0625.pdf",
              dokument="VOLKSWOHL BUND Allgemeine Bedingungen für die Selbstständige Berufsunfähigkeits-Versicherung BED.SBU.0625 (Tarife SBU, SBUJ, SBU+, SBUJ+)", stand="2025-06", abgerufen="2026-12-16")
def vb(plus):
    P = "BED.SBU.0625"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 1 Abs. 8", None),
     prognose_6_monate=(True, P + " § 1 Abs. 1", None),
     rueckwirkend=(True, P + " § 8 Abs. 1", "keine Meldefrist"),
     au_klausel=(True, P + " § 3", "max. 36 Monate?"),
     pflege_bu=(True, P + " § 1 Abs. 10", "2 Verrichtungen" + ("; zusätzlich Pflegerente" if plus else "?")),
     ausscheiden_beruf=(True, P + " § 1 Abs. 1", None),
     nachversicherung_ereignis=(True, P + " § 17", "bis Alter 50"),
     nachversicherung_rente=(500, P + " § 17", "Einkommenssprung +500 €, besondere Ereignisse +50 %, gesamt 3.000 €"),
     nachversicherung_ohne_anlass=(True, P + " § 17 Abs. 6–8", "in den ersten 5 Jahren bis zur doppelten Rente"),
     verlaengerung_ohne_gp=(True, P + " § 19", None),
     weltweit=(True, P + " § 2 Abs. 14", None),
     wiedereingliederung=(True, P + " § 15 Abs. 1", "6 Monatsrenten, max. 6.000 €"),
     infektionsklausel=(True, P + " § 1 Abs. 13", None),
     bu_grad=(50, P + " § 1 Abs. 1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(5, P + " § 1 Abs. 2", "Prüfung erst ab 5 Mitarbeitern"),
     rente_max=(3000, P + " § 17", "Gesamtgrenze für Nachversicherung?"),
     keine_arztanordnung=(True, P + " § 8 Abs. 7", "keine Operation nötig"),
     krieg_passiv=(True, P + " § 6 Abs. 2 c", None),
     terror=(True, P + " § 6 Abs. 2 d/f", "bis 1.000 Betroffene gedeckt"),
     ruecktritt_frist=(5, P + " § 7 Abs. 16", "10 Jahre bei Vorsatz"),
     keine_gefahrerhoehung=(True, P + " § 1 Abs. 7", "Berufswechsel nicht anzeigepflichtig"),
     nachpruefung_fair=(True, P + " § 14", "nur Tätigkeiten, die der Lebensstellung entsprechen"),
     stundung_pruefung=(True, P + " § 8 Abs. 3", "Nachzahlung bis 24 Raten"),
     beitragsstundung=(True, P + " § 21 Abs. 6", "bis 24 Monate, zinslos bei Elternzeit/Arbeitslosigkeit"),
     befristung_anerkenntnis=(12, P + " § 11 Abs. 2", "einmalig ausnahmsweise"),
     entscheidung_frist=(True, P + " § 11 Abs. 1", "5 Arbeitstage"),
     leistungsdynamik=(True, P + " § 2 Abs. 2", "wählbar"),
     beitragsdynamik=(True, P + " § 2 Abs. 11", None),
     gutachten_kosten=(True, P + " § 8 Abs. 5", "auch Reise- und Unterbringungskosten"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

UNIP_SRC = dict(url="https://universa.de/site/assets/files/112017/lvb-002_avb_premium_sbu.pdf",
                dokument="uniVersa Allgemeine Versicherungsbedingungen Premium SBU 25 (LVB-002)", stand="2025-01", abgerufen="2026-12-16")
def unip():
    P = "LVB-002"; k = uni()
    k.update(
     au_klausel=(True, P + " § 1 Abs. 4, § 3", "max. 36 Monate"),
     wiedereingliederung=(True, P + " § 1 Abs. 15", "6 Monatsrenten, max. 9.000 €, nach 2 Jahren Rente"),
     nachversicherung_ereignis=(True, P + " § 21 Abs. 1", "21 Anlässe, bis Alter 48"),
     nachversicherung_rente=(500, P + " § 21 Abs. 4", "max. 50 % bzw. 6.000 € Jahresrente je Anlass"),
     nachversicherung_ohne_anlass=(True, P + " § 21 Abs. 2", "alle 5 Versicherungsjahre"),
     verlaengerung_ohne_gp=(True, P + " § 23", "bei Anhebung der Regelaltersgrenze, bis 70"),
     rente_max=(2500, P + " § 21 Abs. 4", "30.000 € Jahresrente gesamt, Karrieregarantie 60.000 €"),
     keine_arztanordnung=(True, P + " § 13 Abs. 5", "keine Operationen, keine Diäten"),
     beitragsstundung=(True, P + " § 11 Abs. 6", "einmal bis 24 Monate"),
     stundung_pruefung=(True, P + " § 1 Abs. 12", None),
     befristung_anerkenntnis=(0, P + " § 15 Abs. 1", "Verzicht"),
     entscheidung_frist=(True, P + " § 15 Abs. 1", "3 Wochen"),
     nachpruefung_fair=(True, P + " § 16 Abs. 1", "Verweisung nur bei gleicher Lebensstellung"),
     krieg_passiv=(True, P + " § 7 Abs. 2 a", None),
     ruecktritt_frist=(5, P + " § 8 Abs. 14", "10 Jahre bei Vorsatz/Arglist"),
     weltweit=(True, P + " § 1 Abs. 14", None))
    return k

IRB_SRC = dict(url="https://interrisk.de/wMedia/docs/berufsunfaehigkeit-downloads/versicherungsbedingungen/B922_pdf-12.25.19.pdf",
               dokument="InterRisk Lebensversicherungs-AG, Bedingungen zur Berufsunfähigkeitsversicherung XXL, Formular B922 (12.2026)", stand="2026-12", abgerufen="2026-12-17")
def irb():
    P = "B922"
    return basis(
     verzicht_abstrakte_verweisung=(True, P + " § 3 Nr. 1", None),
     prognose_6_monate=(True, P + " § 3 Nr. 1/12", "Prognose 6 Monate, Leistung ab Beginn"),
     rueckwirkend=(True, P + " § 1 Nr. 12", "keine Meldefrist"),
     au_klausel=(True, P + " § 4", "optional: ab 4 Monaten AU mit Prognose 6 Monate, max. 36 Monatsrenten"),
     pflege_bu=(True, P + " § 3 Nr. 13", "Pflegebedürftigkeit gilt als BU"),
     ausscheiden_beruf=(True, P + " § 3 Nr. 5", "zuletzt ausgeübte Tätigkeit, ohne Frist"),
     nachversicherung_ereignis=(True, P + " Abschnitt III Nr. 2/7", "viele Anlässe bis Alter 50, plus Karrieregarantie"),
     nachversicherung_rente=(1500, P + " Abschnitt III Nr. 2/4", "je Ereignis bis 50 % der Anfangsrente, insgesamt bis 100 %; Ausbildungsbeginn bis 1.500 €"),
     nachversicherung_ohne_anlass=(True, P + " Abschnitt III Nr. 3", "in den ersten 5 Jahren, bis Alter 40"),
     verlaengerung_ohne_gp=(True, P + " § 8", "einmal bis 12 Jahre (bis 67), bei Anhebung der Regelaltersgrenze"),
     weltweit=(True, P + " § 1 Nr. 24", None),
     wiedereingliederung=(True, P + " § 2 Nr. 1d", "6 Monatsrenten, zweimal, max. 30.000 €; Umschulungskosten"),
     infektionsklausel=(True, P + " § 3 Nr. 3", None),
     bu_grad=(50, P + " § 1 Nr. 1", None),
     endalter=(O, None, "Annahmegrenze, nicht in den AVB"),
     umorganisation_ma=(5, P + " § 3 Nr. 10", "Verzicht bei weniger als 5 Mitarbeitern"),
     rente_max=(3000, P + " Abschnitt III Nr. 4", "36.000 € Jahresrente inkl. Nachversicherung; Karrieregarantie bis 6.000 € monatlich"),
     keine_arztanordnung=(True, P + " § 17 Nr. 3", "Operationen nicht zumutbar"),
     krieg_passiv=(True, P + " § 9 a", "Ausland ohne aktive Beteiligung"),
     terror=(True, P + " § 9 f", "Ausschluss nur ABC mit Massenwirkung"),
     ruecktritt_frist=(3, P + " § 10 Nr. 13", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P + " § 3 Nr. 8", "Berufswechsel vor BU nicht anzeigepflichtig"),
     nachpruefung_fair=(False, P + " § 19 Nr. 1", "kein Verzicht auf neu erworbene Fähigkeiten genannt"),
     stundung_pruefung=(True, P + " § 1 Nr. 14", "bis Entscheidung bzw. rechtskräftigem Urteil"),
     beitragsstundung=(True, P + " § 11 Nr. 7", "zinsfrei bis 36 Monate"),
     befristung_anerkenntnis=(12, P + " § 18 Nr. 2", "einmalig, nur in Ausnahmefällen"),
     entscheidung_frist=(True, P + " § 18 Nr. 1", "10 Arbeitstage nach vollständigen Unterlagen"),
     leistungsdynamik=(True, P + " § 5", "optional"),
     beitragsdynamik=(O, None, "Abschnitt IV (planmäßige Erhöhung) noch nicht gelesen"),
     gutachten_kosten=(True, P + " § 17 Nr. 2", None),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

TARIFE = [
 T(id="huk-bu-classic", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Berufsunfähigkeitsversicherung", tarif="Classic", stufe="basis", quelle=HUK_SRC, k=huk("classic")),
 T(id="huk-bu-premium", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Berufsunfähigkeitsversicherung", tarif="Premium Schutz", stufe="komfort", quelle=HUK_SRC, k=huk("premium")),
 T(id="huk-bu-premiumplus", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Berufsunfähigkeitsversicherung", tarif="Premium Plus Schutz", stufe="premium", quelle=HUK_SRC, k=huk("premiumplus")),
 T(id="cosmosdirekt-bu", gesellschaft="cosmos-leben", anbieter="CosmosDirekt", produkt="Berufsunfähigkeits-Versicherung", tarif="SBU", stufe="komfort", quelle=COS_SRC, k=cos()),
 T(id="wgv-bu", gesellschaft="wgv-leben", anbieter="WGV", produkt="Berufsunfähigkeitsversicherung", tarif="BU", stufe="komfort", quelle=WGV_SRC, k=wgv()),
 T(id="universa-bu-exklusiv", gesellschaft="universa-leben", anbieter="uniVersa", produkt="Exklusiv SBU", tarif="Exklusiv SBU 25", stufe="premium", quelle=UNI_SRC, k=uni()),
 T(id="bayerische-bu-protect", gesellschaft="by-die-bayerische-lebensversicherung-vvag", anbieter="Die Bayerische", produkt="BU PROTECT", tarif="BU PROTECT", stufe="komfort", quelle=BY_SRC, k=bay()),
 T(id="hannoversche-bu-premium", gesellschaft="hannoversche-lv-ag", anbieter="Hannoversche", produkt="Berufsunfähigkeitsversicherung", tarif="Premium", stufe="basis", quelle=HAN_SRC, k=han("premium")),
 T(id="hannoversche-bu-plus", gesellschaft="hannoversche-lv-ag", anbieter="Hannoversche", produkt="Berufsunfähigkeitsversicherung", tarif="Premium-Plus", stufe="komfort", quelle=HAN_SRC, k=han("plus")),
 T(id="hannoversche-bu-exklusiv", gesellschaft="hannoversche-lv-ag", anbieter="Hannoversche", produkt="Berufsunfähigkeitsversicherung", tarif="Premium-Exklusiv", stufe="premium", quelle=HAN_SRC, k=han("exklusiv")),
 T(id="swisslife-bu", gesellschaft="swiss-life-se", anbieter="Swiss Life", produkt="Selbstständige Berufsunfähigkeitsversicherung", tarif="SBU", stufe="komfort", quelle=SL_SRC, k=sl()),
 T(id="allianz-bu", gesellschaft="allianz-leben", anbieter="Allianz", produkt="Selbstständige BerufsunfähigkeitsPolice", tarif="SBU (E356)", stufe="komfort", quelle=AZ_SRC, k=az()),
 T(id="alteleipziger-bu-bv10", gesellschaft="alte-leipziger-leben", anbieter="Alte Leipziger", produkt="Berufsunfähigkeitsversicherung", tarif="BV10", stufe="premium", quelle=AL_SRC, k=al()),
 T(id="signal-bu-worklife-exklusiv-plus", gesellschaft="signal-iduna-lebensversicherung-a-g", anbieter="SIGNAL IDUNA", produkt="SI WorkLife", tarif="EXKLUSIV-PLUS", stufe="premium", quelle=SI_SRC, k=si()),
 T(id="volkswohl-bu-sbu", gesellschaft="volkswohl-bund-leben", anbieter="VOLKSWOHL BUND", produkt="Selbstständige Berufsunfähigkeits-Versicherung", tarif="SBU", stufe="komfort", quelle=VB_SRC, k=vb(False)),
 T(id="volkswohl-bu-sbu-plus", gesellschaft="volkswohl-bund-leben", anbieter="VOLKSWOHL BUND", produkt="Selbstständige Berufsunfähigkeits-Versicherung", tarif="SBU+ (BU PLUS)", stufe="premium", quelle=VB_SRC, k=vb(True)),
 T(id="universa-bu-premium", gesellschaft="universa-leben", anbieter="uniVersa", produkt="Premium SBU", tarif="Premium SBU 25", stufe="komfort", quelle=UNIP_SRC, k=unip()),
 T(id="interrisk-bu-xxl", gesellschaft="interrisk-lebensversicherung", anbieter="InterRisk", produkt="Berufsunfähigkeitsversicherung", tarif="XXL", stufe="premium", quelle=IRB_SRC, k=irb()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-bu.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "bu"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "bu", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-bu.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
