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

TARIFE = [
 T(id="huk-bu-classic", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Berufsunfähigkeitsversicherung", tarif="Classic", stufe="basis", quelle=HUK_SRC, k=huk("classic")),
 T(id="huk-bu-premium", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Berufsunfähigkeitsversicherung", tarif="Premium Schutz", stufe="komfort", quelle=HUK_SRC, k=huk("premium")),
 T(id="huk-bu-premiumplus", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Berufsunfähigkeitsversicherung", tarif="Premium Plus Schutz", stufe="premium", quelle=HUK_SRC, k=huk("premiumplus")),
 T(id="cosmosdirekt-bu", gesellschaft="cosmos-leben", anbieter="CosmosDirekt", produkt="Berufsunfähigkeits-Versicherung", tarif="SBU", stufe="komfort", quelle=COS_SRC, k=cos()),
 T(id="wgv-bu", gesellschaft="wgv-leben", anbieter="WGV", produkt="Berufsunfähigkeitsversicherung", tarif="BU", stufe="komfort", quelle=WGV_SRC, k=wgv()),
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
json.dump({"sparte": "bu", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-bu.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
