# Erfassung der Jahres-Reiserücktritts-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Selbstbehalt in %, Summen in €, Fristen in Tagen, Vorerkrankungs-Ausschluss in Monaten.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-reiseruecktritt.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-reiseruecktritt.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----

ADAC_SRC = dict(url="https://www.adac.de/-/media/pdf/versicherungen/rrv/adac_reiseruecktritts-versicherung-exklusiv_informationsblatt_und_versicherungsdokumente_07_26.pdf",
                dokument="ADAC Reiserücktritts-Versicherung, Informationsblatt und Versicherungsbedingungen (Basis/Exklusiv, Bedingungen Stand 01.07.2023, Unterlagen 07/26), ADAC Versicherung AG", stand="2026-07", abgerufen="2026-12-25")
def adac(abbruch):
    P = "ADAC RRV Bedingungen"
    return basis(
     krankheit_unfall_tod=(True, P + " Teil B 1.1", "auch nicht mitreisende Risikopersonen"),
     verschlechterung_vorerkrankung=(True, P + " Anhang", "chronische Erkrankung gilt als unerwartet, wenn stabil?"),
     psychische_erkrankung=(True, P + " Anhang, B 3.3", "bei Behandlung durch Psychiater/Neurologen; nicht als Reaktion auf Unglücke"),
     impf_schwanger=(True, P + " B 1.1", None),
     quarantaene_pandemie=(True, P + " B 1.2.1.3", "persönliche Quarantäne (COVID als Beispiel); nicht bei Gebiets- oder Schiffsquarantäne"),
     arbeitsplatz=(True, P + " B 1.2", "betriebsbedingte Kündigung, Aufnahme Arbeit oder Ausbildung"),
     kurzarbeit_jobwechsel=(True, P + " B 1.2", "Kurzarbeit ab 35 % Entgeltkürzung, Arbeitsplatzwechsel"),
     pruefung=(True, P + " B 1.2", None),
     eigentum=(True, P + " B 1.2", "Feuer, Explosion, Wasser, Elementar, Straftat"),
     scheidung=(True, P + " B 1.2", "eingereichte Scheidung"),
     haustier=(False, P, NG),
     reiseabbruch=(True, P + " Teil C", "Reiseabbruch-Vertrag im Paket") if abbruch else (False, P, "Basis ohne Reiseabbruch"),
     verspaetete_anreise=(True, P + " B 2.5–2.7", "ÖPNV-Verspätung ab 2 Std. bis 2.000 €, Kfz-Panne bis 500 €"),
     risikopersonen_weit=(True, P + " Teil A 4", "Angehörige bis Neffen/Nichten, Betreuer, Mitreisende"),
     selbstbehalt=(0, P + " Teil A 7", "ohne SB wählbar; sonst 20 %, mind. 25 €"),
     versicherungssumme_max=(20000, P + " Teil A 5", "Stufen bis 20.000 € je Reise"),
     umbuchung_ohne_grund=(False, P + " B 2.3", "Umbuchung nur bei versichertem Grund"),
     abschlussfrist=(14, P + " Teil A", "mind. 14 Tage vor Abreise bzw. 3 Tage nach Buchung"),
     reisedauer_max=NA,
     vorerkrankung_frist=(6, P + " B 3.2", "in 6 Monaten vor Abschluss bzw. Buchung behandelt"),
     grobe_fahrlaessigkeit=(False, P, NG),
     terror_naturkatastrophe=((True, P + " C 1.2.4", "nur Reiseabbruch: Terror/Naturkatastrophe im Umkreis 50 km") if abbruch else (False, P, "nur im Reiseabbruch-Teil")),
     keine_unterversicherung=(False, P + " Teil A 6", "Kürzung bei Unterversicherung"),
     stornoberatung=(True, P + " B 2.9", "Telefonkosten werden erstattet"),
     kuendigungsverzicht=(False, P + " Teil A", "Kündigung nach Schadenfall für beide Seiten"),
     weltweit=(True, P, "weltweit"),
     transparenz_ein_werk=(True, P, "Informationsblatt und Bedingungen in einem Dokument"),
     transparenz_uebersicht=(True, P, "Leistungsübersicht im Informationsblatt?"),
    )

HMR_SRC = dict(url="https://reiseversicherung.com/fileadmin/user_upload/VB-RS_2024__JRV-D_.pdf",
               dokument="HanseMerkur Versicherungsbedingungen VB-RS 2024 (JRV-D), Jahres-Reiseversicherung, Stand 8.23", stand="2023-08", abgerufen="2026-12-25")
def hmr():
    P = "HanseMerkur VB-RS 2024 (JRV-D)"
    return basis(
     krankheit_unfall_tod=(True, P + " II RRV Ziff. 2", None),
     verschlechterung_vorerkrankung=(True, P + " II RRV Ziff. 2", "ausdrücklich genannt"),
     psychische_erkrankung=(True, P + " II RRV Ziff. 3.2", "nur als Reaktion auf Terror, Unglücke, Krieg, Seuchen ausgeschlossen?"),
     impf_schwanger=(True, P + " II RRV Ziff. 2", None),
     quarantaene_pandemie=(False, P, "Pandemie und Quarantäne nicht ausdrücklich genannt"),
     arbeitsplatz=(True, P + " II RRV Ziff. 2", "betriebsbedingte Kündigung, neue Stelle ab 15 Wochenstunden"),
     kurzarbeit_jobwechsel=(True, P + " II RRV Ziff. 2", None),
     pruefung=(True, P + " II RRV Ziff. 2", None),
     eigentum=(True, P + " II RRV Ziff. 2", "ab 2.500 €"),
     scheidung=(False, P, NG),
     haustier=(True, P + " II RRV Ziff. 2.21", "zur Reise angemeldeter Hund bzw. Katze"),
     reiseabbruch=(True, P + " II RAB", "wenn im Versicherungsschein dokumentiert?"),
     verspaetete_anreise=(True, P + " II RRV", "Verkehrsmittel über 2 Std., Unfall, Kfz-Panne"),
     risikopersonen_weit=(True, P + " II RRV Ziff. 1.2.2", "Angehörige, Betreuer, Mitreisende"),
     selbstbehalt=(0, P + " II RRV Ziff. 1.5", "ohne SB, falls nicht anders vereinbart"),
     versicherungssumme_max=NA,
     umbuchung_ohne_grund=(True, P + " II RRV", "bis 30 € je Person bis 42 Tage vor Reiseantritt"),
     abschlussfrist=(30, P + " I", "spätestens 30 Tage vor Reiseantritt bzw. 3. Werktag nach Buchung"),
     reisedauer_max=(56, P + " I Ziff. 1.3.2", "Schutz endet nach den ersten 56 Reisetagen"),
     vorerkrankung_frist=(6, P + " II RRV", "in 6 Monaten vor Abschluss bzw. Buchung behandelt"),
     grobe_fahrlaessigkeit=(False, P, "Kürzung nach Schwere des Verschuldens"),
     terror_naturkatastrophe=(False, P, NG),
     keine_unterversicherung=(True, P + " II RRV Ziff. 1", "nur Begrenzung auf die Versicherungssumme, keine Quote"),
     stornoberatung=(False, P, NG),
     kuendigungsverzicht=(True, P + " I", "kein Kündigungsrecht nach Schadenfall geregelt?"),
     weltweit=(True, P, "weltweit, ab 50 km und einer Übernachtung"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
     transparenz_uebersicht=(True, P + " S. 1", "Leistungstabelle"),
    )

SIG_SRC = dict(url="https://www.signal-iduna.de/media/RRV_1344105_Apr24_gesamt.pdf",
               dokument="SIGNAL IDUNA Jahres-Reise-Rücktrittskosten- und Abbruchkosten-Versicherung ohne Selbstbehalt, AB-JRRV 2024 (1344105 Apr24)", stand="2024-04", abgerufen="2026-12-25")
def sig():
    P = "SIGNAL IDUNA AB-JRRV 2024"
    return basis(
     krankheit_unfall_tod=(True, P + " A.2.1", None),
     verschlechterung_vorerkrankung=(True, P + " A.4", "nur bei Behandlung in 6 Monaten vor Buchung ausgeschlossen?"),
     psychische_erkrankung=(True, P + " A.4.1", "bei Psychotherapie mit Attest oder stationär"),
     impf_schwanger=(True, P + " A.2.1", None),
     quarantaene_pandemie=(True, P + " A.2.1", "COVID-19-Verdacht/-Erkrankung, Quarantäne, verweigerte Beförderung"),
     arbeitsplatz=(True, P + " A.2.1", "Kündigung, neue Stelle ab 15 Wochenstunden"),
     kurzarbeit_jobwechsel=(True, P + " A.2.1.2", None),
     pruefung=(True, P + " A.2.1.2", None),
     eigentum=(True, P + " A.2.1", "ab 2.500 €"),
     scheidung=(True, P + " A.2.1.2", "eingereichte Scheidung"),
     haustier=(True, P + " A.2.1.2", "schwere Erkrankung oder Tod"),
     reiseabbruch=(True, P + " Teil B", "Abbruchkosten fest enthalten"),
     verspaetete_anreise=(True, P + " A.1", "Verspätung über 2 Std. bis 150 €, Kfz-Panne bis 1.500 €"),
     risikopersonen_weit=(True, P + " A.2.2", "Tanten/Onkel nur bei Tod"),
     selbstbehalt=(0, P, "ohne Selbstbehalt"),
     versicherungssumme_max=NA,
     umbuchung_ohne_grund=(True, P + " A.1.1.2 b", "bis 40 € je Person bis 42 Tage vor Reiseantritt"),
     abschlussfrist=NA,
     reisedauer_max=(65, P, "Urlaubsreisen bis 65 Tage, Geschäftsreisen bis 10 Tage"),
     vorerkrankung_frist=(6, P + " A.4", "in 6 Monaten vor Buchung behandelt"),
     grobe_fahrlaessigkeit=(False, P, NG),
     terror_naturkatastrophe=(False, P + " A.4", "Krieg/Unruhen ausgeschlossen; nur Eigentumsschaden und verlängerter Aufenthalt"),
     keine_unterversicherung=(False, P + " A.6.2", "Kürzung bei Unterversicherung"),
     stornoberatung=(False, P, NG),
     kuendigungsverzicht=(False, P, "Kündigung nach Versicherungsfall möglich"),
     weltweit=(True, P, "weltweit"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
     transparenz_uebersicht=(False, P, "Leistungen nur als Aufzählung"),
    )

TARIFE = [
 T(id="adac-reiseruecktritt-basis", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Reiserücktritts-Versicherung", tarif="Basis", stufe="basis", quelle=ADAC_SRC, k=adac(False)),
 T(id="adac-reiseruecktritt-exklusiv", gesellschaft="adac-versicherung", anbieter="ADAC", produkt="Reiserücktritts-Versicherung", tarif="Exklusiv (mit Reiseabbruch)", stufe="komfort", quelle=ADAC_SRC, k=adac(True)),
 T(id="hansemerkur-jahres-reiseruecktritt", gesellschaft="hansemerkur-reise", anbieter="HanseMerkur", produkt="Jahres-Reiseversicherung", tarif="Reise-Rücktritt mit Reiseabbruch (JRV-D)", stufe="komfort", quelle=HMR_SRC, k=hmr()),
 T(id="signal-iduna-jahres-reiseruecktritt", gesellschaft="signal-iduna-allgemeine", anbieter="SIGNAL IDUNA", produkt="Jahres-Reise-Rücktrittskosten- und Abbruchkosten-Versicherung", tarif="ohne Selbstbehalt", stufe="komfort", quelle=SIG_SRC, k=sig()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-reiseruecktritt.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "reiseruecktritt"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "reiseruecktritt", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-reiseruecktritt.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
