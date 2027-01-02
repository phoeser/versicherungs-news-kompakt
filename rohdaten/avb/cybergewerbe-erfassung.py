# Erfassung der Cyber-Tarife für Unternehmen für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Summen und SB in €.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-cybergewerbe.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-cybergewerbe.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----

HX_SRC = dict(url="https://brochureware.hiscox.de/sites/default/files/documents/bedingungen-hiscox-cyberclear-062022-1.pdf",
              dokument="Hiscox CyberClear, Versicherungsbedingungen 06/2022; Plus-Variante laut Highlights Kleinunternehmen 02/2026", stand="2022-06", abgerufen="2027-01-01")
def hx(plus):
    P = "Hiscox CyberClear Bedingungen 06/2022"
    return basis(
     betriebsunterbrechung=(False, P + " II.4.1", "nur wenn im Schein vereinbart"), datenwiederherstellung=(True, P + " II.2.5", None),
     forensik=(True, P + " II.2.2", None), krisenhotline=(True, P + " II.1.1", "Krisendienstleister ohne SB; 24/7 nicht genannt?"),
     erpressung=(True, P + " I.4, II.2.9", "inkl. Lösegelderstattung"), haftpflicht=(True, P + " II.3", "auch immaterielle Schäden"),
     vertrauensschaden=(False, P + " II.2.8", "nur wenn vereinbart"), zahlungsbetrug=(False, P + " II.2.7", "nur wenn vereinbart"),
     benachrichtigung_pr=(True, P + " II.2.4, II.2.6", None), bussgelder=(True, P + " II.2.11, II.3.5", "Bußgelder nur im Ausland; PCI-Vertragsstrafen ohne Grenze"),
     hardware=(True, P + " II.2.5", "Grenze laut Schein"), bedienfehler=(True, P + " I.2", "auch grob fahrlässig"),
     cloudausfall=(False, P + " II.4.2", "nur wenn vereinbart"),
     selbstbeteiligung=(0, "Hiscox Highlights 02/2026", "Plus: 0 €") if plus else NA,
     keine_it_mindeststandards=(False, P + " IV.15", "wöchentliche Offline-Sicherung, Patches in 30 Tagen"),
     praevention=(True, P + " II.1.2, IV.7", "Training, Krisenplan; SB -25 %"), rueckwaerts=(True, P + " IV.3.1", None), nachmeldefrist=(True, P + " IV.3.2", "5 Jahre"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(True, "Hiscox Highlights 02/2026", None),
    )
AZ_SRC = dict(url="https://goa-cdeportale.allianz.de/MMS/--7/MMS--7200Z0.pdf.open.pdf",
              dokument="Allianz CyberSchutz, Produktinformation MMS--7200Z0 (05V, Druck 5.24)", stand="2024-05", abgerufen="2026-12-25")
def az():
    P = "Allianz MMS--7200Z0"
    return basis(
     betriebsunterbrechung=(True, P, "nach Wartefrist"), zeitlicher_selbstbehalt=(0, P, "kein zeitlicher Selbstbehalt, Wartefrist offen?"),
     datenwiederherstellung=(True, P, None), forensik=(True, P, "bei begründetem Verdacht"), krisenhotline=(True, P, "24/7"),
     erpressung=(True, P, None), haftpflicht=(True, P, "auch ohne Cyberangriff"), vertrauensschaden=(False, P, "nur sofern vereinbart"),
     benachrichtigung_pr=(True, P, None), bussgelder=(True, P, "soweit rechtlich zulässig"), hardware=(True, P, None),
     bedienfehler=(False, P, "individuelle Erweiterung"), versicherungssumme=(500000, P, "online bis 500.000 €"),
     rueckwaerts=(True, P, "beitragsfrei"), transparenz_uebersicht=(False, P, "Broschüre"),
    )
MK_SRC = dict(url="https://content.markel.com/api/public/content/MARKEL-Cyber-Sektorbroschure-GER",
              dokument="Markel Pro Cyber, Sektorbroschüre", stand="2025", abgerufen="2026-12-25")
def mk():
    P = "Markel Pro Cyber Broschüre"
    return basis(
     betriebsunterbrechung=(False, P, "optionales Modul"), datenwiederherstellung=(True, P, "A.1.2.2"),
     krisenhotline=(True, P, "24 Stunden"), erpressung=(False, P, "optionales Modul"), haftpflicht=(False, P, "optionales Modul"),
     vertrauensschaden=(False, P, "optionales Modul"), zahlungsbetrug=(False, P, "optionales Modul"),
     bussgelder=(True, P, "Vertragsstrafen Datenschutz ohne Sublimit"), nachmeldefrist=(True, P, "10 Jahre"),
     transparenz_uebersicht=(False, P, "Broschüre"),
    )
TARIFE = [
 T(id="hiscox-cyberclear", gesellschaft=None, anbieter="Hiscox", produkt="CyberClear", tarif="Kleinunternehmen", stufe="komfort", quelle=HX_SRC, k=hx(False)),
 T(id="hiscox-cyberclear-plus", gesellschaft=None, anbieter="Hiscox", produkt="CyberClear Plus", tarif="Kleinunternehmen", stufe="premium", quelle=HX_SRC, k=hx(True)),
 T(id="allianz-cyberschutz", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="CyberSchutz", tarif="MMS--7200Z0", stufe="komfort", quelle=AZ_SRC, k=az()),
 T(id="markel-pro-cyber", gesellschaft="markel-insurance", anbieter="Markel", produkt="Pro Cyber", tarif="Grunddeckung", stufe="basis", quelle=MK_SRC, k=mk()),
]


VHVC_SRC = dict(url="https://www.vhv.de/ds/400.0031.74.pdf", dokument="VHV CYBERPROTECT, Produktinformation 400.0031.74 (01.2026)", stand="2026-01", abgerufen="2026-12-25")
def vhvc():
    P = "VHV 400.0031.74"
    return basis(
     betriebsunterbrechung=(True, P, None), datenwiederherstellung=(True, P, None), forensik=(True, P, None), krisenhotline=(True, P, "365 Tage, rund um die Uhr"),
     erpressung=(True, P, "inkl. Ransomware"), haftpflicht=(True, P, None), zahlungsbetrug=(False, P, "Baustein Cyberbetrug"),
     praevention=(True, P, "Cyber-Fuchs-Schulung"), transparenz_uebersicht=(False, P, "Produktinformation"),
    )
WUC_SRC = dict(url="https://www.wuerttembergische.de/geschaeftskunden/cyber-versicherung", dokument="Württembergische Cyber-Versicherung für Unternehmen, Produktseite", stand="2026-12", abgerufen="2026-12-25")
def wuc():
    P = "Württembergische Produktseite Cyber"
    return basis(
     betriebsunterbrechung=(True, P, "Baustein Eigenschaden"), datenwiederherstellung=(True, P, None), forensik=(True, P, "ohne Selbstbehalt"),
     haftpflicht=(True, P, "inkl. PCI-Vertragsstrafen"), benachrichtigung_pr=(True, P, None), bussgelder=(False, P, "ausgeschlossen"),
     hardware=(True, P, "Austausch von IT-Hardware"), praevention=(True, P, "Cyber Portal"), transparenz_uebersicht=(False, P, "nur Produktseite"),
    )
TARIFE += [
 T(id="vhv-cyberprotect", gesellschaft="vhv-allgemeine-versicherung", anbieter="VHV", produkt="CYBERPROTECT", tarif="01/2026", stufe="komfort", quelle=VHVC_SRC, k=vhvc()),
 T(id="wuerttembergische-cyber-unternehmen", gesellschaft="wurttembergische-versicherung", anbieter="Württembergische", produkt="Cyber-Versicherung für Unternehmen", tarif="Standard", stufe="komfort", quelle=WUC_SRC, k=wuc()),
]


ALC_SRC = dict(url="https://www.vermittlerportal.de/cyber-bedingungen-c01.pdf", dokument="Alte Leipziger Cyberversicherung, Allgemeine Cyber-Bedingungen ACB 2022 (C01, 06.2022)", stand="2022-06", abgerufen="2027-01-01")
def alc():
    P = "Alte Leipziger ACB 2022"
    return basis(
     betriebsunterbrechung=(True, P + " A 2.11", "Haftzeit und zeitlicher SB laut Schein"), datenwiederherstellung=(True, P + " A 2.2", None),
     forensik=(True, P + " A 2.1", "Kosten auch ohne versicherten Schaden bis zur Feststellung"), krisenhotline=(True, P + " A 1.20", "ohne SB und ohne Anrechnung"),
     erpressung=(True, P + " A 2.5", "Krisenmanagement, Lösegeld ausgeschlossen"), haftpflicht=(True, P + " A 3.4", None),
     vertrauensschaden=(False, P + " A 2.12", "nur wenn besonders vereinbart"), zahlungsbetrug=(True, P + " A 2.7", None),
     benachrichtigung_pr=(True, P + " A 2.4, A 2.6, A 3.5", None), bussgelder=(True, P + " A 3.4.3, A 3.6", "soweit versicherbar, PCI-Vertragsstrafen"),
     hardware=(True, P + " A 2.10", None), bedienfehler=(True, P + " A 1.2.4", "auch grob fahrlässig"), cloudausfall=(True, P + " A 2.11.3", "wenn Anbieter im Schein genannt"),
     keine_it_mindeststandards=(False, P + " A 1.17, B 3.4", "Sicherheitsobliegenheiten laut Schein"), praevention=(True, P + " A 1.21", "Schulung, Phishing-Simulation, SB halbiert"),
     rueckwaerts=(True, P + " A 1.6", None), nachmeldefrist=(True, P + " A 1.5", None),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "Summen im Schein"),
    )
TARIFE += [
 T(id="alte-leipziger-cyber", gesellschaft="alte-leipziger-versicherung", anbieter="Alte Leipziger", produkt="Cyberversicherung", tarif="ACB 2022", stufe="komfort", quelle=ALC_SRC, k=alc()),
]


SVS_SRC = dict(url="https://www.sv-sachsen.de/export/sites/svsa/_micro/makler/_downloads/betriebshaftpflicht-und-cyberversicherung/AVB-Cyber.pdf", dokument="Sparkassen-Versicherung Sachsen, AVB Cyber (882Nv-0523, Mai 2023)", stand="2023-05", abgerufen="2027-01-01")
def svs():
    P = "SV Sachsen AVB Cyber"
    return basis(
     betriebsunterbrechung=(False, P + " A4-3", "nur wenn vereinbart"), datenwiederherstellung=(True, P + " A4-1", None),
     forensik=(True, P + " A2-2", "ohne Bestätigung max. 24 Std./10.000 €"), krisenhotline=(True, P + " A1-18, A2-1", "rund um die Uhr, ohne SB"),
     erpressung=(True, P + " A2-3.3", "IT-Dienstleister, Lösegeld ausgeschlossen"), haftpflicht=(True, P + " A3", None),
     vertrauensschaden=(False, P + " A4-4", "CEO-Fraud nur wenn vereinbart"), zahlungsbetrug=(False, P + " A4-4", "nur wenn vereinbart"),
     benachrichtigung_pr=(True, P + " A2-3.1, A2-3.2", None), bussgelder=(False, P + " A1-17.11", "Bußgelder ausgeschlossen; PCI-Vertragsstrafen 50.000 €"),
     hardware=(False, P, "nicht geregelt"), bedienfehler=(True, P + " A1-2.4", "Handlung oder Unterlassung mit Datenschutzverstoß"),
     cloudausfall=(False, P + " A1-2.2", "Dienstleisterausfall ausgeschlossen"), zeitlicher_selbstbehalt=(24, P + " A4-3", "ein Arbeitstag"),
     keine_it_mindeststandards=(False, P + " A1-16", "Passwörter, Patches, wöchentliche Sicherung"), praevention=(True, P + " A2-4", "Abwendungskosten 10.000 €"),
     rueckwaerts=(True, P + " A1-6", "1 Jahr"), nachmeldefrist=(True, P + " A1-5", "5 Jahre"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "Summen im Schein"),
    )
CON_SRC = dict(url="https://continentale.de/documents/39054/16670358/Vertragsinformationen+KuBuS%C2%AE+Cyber-Versicherung.pdf/Vertragsinformationen%20KuBuS%C2%AE%20Cyber-Versicherung.pdf", dokument="Continentale KuBuS Cyber-Versicherung, Vertragsinformationen mit AVB (01.02.2024)", stand="2024-02", abgerufen="2027-01-01")
def con():
    P = "Continentale KuBuS Cyber"
    return basis(
     betriebsunterbrechung=(True, P + " A4-1", "Haftzeit 12 Monate"), zeitlicher_selbstbehalt=(8, P + " A4-1.3.2", None),
     datenwiederherstellung=(True, P + " A4-2", None), forensik=(True, P + " A2-1.2", "ohne Bestätigung max. 48 Std./20.000 €"),
     krisenhotline=(True, P + " A2-1.1", "Krisendienstleister, 240 Min. ohne Anrechnung; 24/7 nicht genannt?"),
     erpressung=(False, P + " A1-17.6", "Lösegeld ausgeschlossen, eigener Baustein nicht erkennbar?"), haftpflicht=(True, P + " A3-4.2", None),
     vertrauensschaden=(False, P + " A1-17.8", "Vermögensabflüsse ausgeschlossen"), zahlungsbetrug=(False, P + " A1-17.7", None),
     benachrichtigung_pr=(True, P + " A2-2", None), bussgelder=(True, P + " A4-3.5", "DSGVO-Bußgelder bei einfacher Fahrlässigkeit bis 250.000 €"),
     bedienfehler=(False, P, NG), hardware=(False, P, "nicht geregelt"), cloudausfall=(False, P + " A1-2.2", None), selbstbeteiligung=(500, P + " A1-15", None),
     keine_it_mindeststandards=(False, P + " B3-3.1.1", "Patches 14/30 Tage, wöchentliche Sicherung"), praevention=(True, P + " A2-3.1", "15 % der VS, max. 50.000 €"),
     rueckwaerts=(True, P + " A1-6", "60 Monate"), nachmeldefrist=(True, P + " A1-5", "5 Jahre"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "Summen im Schein"),
    )
MHC_SRC = dict(url="https://makler.mannheimer.de/cms-media/g/makler_portal/cyber/hf_054_0224.pdf", dokument="Mannheimer Firmen-Cyberversicherung, AVB Cyber '24 (HF_054, 01.02.2024)", stand="2024-02", abgerufen="2027-01-01")
def mhc():
    P = "Mannheimer AVB Cyber 24"
    return basis(
     betriebsunterbrechung=(True, P + " A4-1", "Haftzeit und zeitlicher SB laut Aufstellung"), datenwiederherstellung=(True, P + " A4-2", None),
     forensik=(True, P + " A2-1.2", "ohne Bestätigung max. 48 Std."), krisenhotline=(True, P + " A2-1.1", "240 Min. ohne Anrechnung; 24/7 nicht genannt?"),
     erpressung=(False, P, "nur optionale Klausel"), haftpflicht=(True, P + " A3-4.2", None), bedienfehler=(False, P, NG),
     vertrauensschaden=(False, P + " A1-17.8", None), zahlungsbetrug=(False, P + " A1-17.7", None),
     benachrichtigung_pr=(True, P + " A2-2", None), bussgelder=(True, P + " A4-3.5", "DSGVO-Bußgelder bei einfacher Fahrlässigkeit"),
     hardware=(False, P, "nur Klausel CK1003"), cloudausfall=(False, P + " A1-2.2", "nur Klausel CK1002"),
     keine_it_mindeststandards=(False, P + " A1-16", "Patches 14/30 Tage, wöchentliche Sicherung"), praevention=(True, P + " A2-3", None),
     rueckwaerts=(True, P + " A1-6", "60 Monate"), nachmeldefrist=(True, P + " A1-5", "5 Jahre"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk mit Klauseln"), transparenz_uebersicht=(False, P, "Summen in der Aufstellung"),
    )
TARIFE += [
 T(id="sv-sachsen-cyber", gesellschaft="sparkassen-versicherung-sachsen-allgemeine", anbieter="Sparkassen-Versicherung Sachsen", produkt="Cyberversicherung", tarif="AVB Cyber 05/2023", stufe="komfort", quelle=SVS_SRC, k=svs()),
 T(id="continentale-kubus-cyber", gesellschaft="continentale-sachversicherung", anbieter="Continentale", produkt="KuBuS Cyber-Versicherung", tarif="02/2024", stufe="komfort", quelle=CON_SRC, k=con()),
 T(id="mannheimer-firmen-cyber", gesellschaft="mannheimer-versicherung", anbieter="Mannheimer", produkt="Firmen-Cyberversicherung", tarif="AVB Cyber 24", stufe="komfort", quelle=MHC_SRC, k=mhc()),
]

RVC_SRC = dict(url="https://www.ruv.de/dam/jcr:3be8ec77-d0de-4526-884c-ced3a8702647/UNP_CyberRisk.147566e8c59d12fb162f0eea52b715e4.pdf", dokument="R+V UnternehmensPolice CyberRisk, Bedingungen KFM0127 (01.04.2026)", stand="2026-04", abgerufen="2027-01-01")
def rvc():
    P = "R+V CyberRisk KFM0127"
    return basis(
     betriebsunterbrechung=(True, P + " Ziff. 2.2", "Tagespauschale"), datenwiederherstellung=(True, P + " Ziff. 2.1", "auf Basis vorhandener Backups"),
     forensik=(True, P + " Ziff. 4.4", None), krisenhotline=(True, P + " Ziff. 5.2.1", "telefonischer Ansprechpartner und IT-Dienstleister"),
     erpressung=(False, P + " Ziff. 4.6/6.16", "Kosten ja, Lösegeld nur soweit vereinbart"), haftpflicht=(True, P + " Ziff. 3", "Datenschutz-, Schutzrechts- und Geheimnisverletzungen"),
     vertrauensschaden=(False, P + " Ziff. 6.13 Nr. 4", "Untreue und Unterschlagung ausgeschlossen"), zahlungsbetrug=(False, P + " Ziff. 6.13/6.14/6.17", None),
     benachrichtigung_pr=(True, P + " Ziff. 4.1–4.2", None), bussgelder=(False, P + " Ziff. 6.12", "ausgeschlossen"),
     bedienfehler=(False, P, NG), hardware=(False, P, "nur Klausel CY201700"), cloudausfall=(False, P, "nur Klauseln CY201400/CY201500"),
     keine_it_mindeststandards=(False, P + " Ziff. 7.10.1", "Passwörter, Virenschutz, zeitnahe Patches, wöchentliche Sicherung"),
     praevention=(True, P + " Ziff. 5.1", "Assistance ohne Versicherungsfall (Vermittlung von Auditoren)"),
     rueckwaerts=(True, P + " Ziff. 1.10.3", "10 Jahre, unbekannte Verstöße"), nachmeldefrist=(True, P + " Ziff. 1.10.2", "10 Jahre"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk mit Klauseln"), transparenz_uebersicht=(False, P, "Summen und SB im Versicherungsschein"),
    )
TARIFE += [
 T(id="ruv-cyberrisk", gesellschaft="r-und-v-allgemeine-versicherung", anbieter="R+V", produkt="UnternehmensPolice CyberRisk", tarif="KFM0127", stufe="komfort", quelle=RVC_SRC, k=rvc()),
]

BAC_SRC = dict(url="https://media.barmenia.de/media/global_media/dokumente/dokumentencenter/ba/bedingungen/A3603.pdf", dokument="Barmenia Gewerbe-Cyberrisiko-Versicherung, AVB Cyber A 3603-05 (01.03.2024)", stand="2024-03", abgerufen="2027-01-02")
def bac():
    P = "Barmenia AVB Cyber A 3603"
    return basis(
     betriebsunterbrechung=(False, P + " A5", "nur wenn besonders vereinbart"), datenwiederherstellung=(True, P + " A4", None),
     forensik=(True, P + " A2-2", "unbestätigt max. 10.000 €/24 Std."), krisenhotline=(True, P + " A2-1", "24/7-Servicetelefon"),
     erpressung=(False, P + " A2-4/A1-17.5", "Beratung ja, Lösegeld ausgeschlossen"), haftpflicht=(True, P + " A3", "inkl. Datenschutz und E-Payment bis 25.000 €"),
     vertrauensschaden=(False, P, NG), zahlungsbetrug=(False, P + " A1-17.7", "Vermögensabflüsse ausgeschlossen"),
     benachrichtigung_pr=(True, P + " A2-3", None), bussgelder=(False, P + " A1-17.9", "ausgeschlossen"),
     hardware=(False, P + " A1-3", "Sachschäden keine Vermögensschäden"), bedienfehler=(False, P, NG),
     cloudausfall=(True, P + " A1-2.2", "Ausfall externer Dienstleister"),
     keine_it_mindeststandards=(False, P + " A1-16", "Patches, Malwareschutz, wöchentliche Sicherung"), praevention=(False, P, "nur Rettungskosten bis 10.000 €"),
     rueckwaerts=(True, P + " A1-6", "unbekannte Verstöße ab Zeitpunkt laut Schein"), nachmeldefrist=(True, P + " A1-5", "12 Monate"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "Summen im Schein"),
    )
TARIFE += [
 T(id="barmenia-gewerbe-cyber", gesellschaft="barmenia-allgemeine-versicherung", anbieter="Barmenia", produkt="Gewerbe-Cyberrisiko-Versicherung", tarif="A 3603 (03/2024)", stufe="komfort", quelle=BAC_SRC, k=bac()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-cybergewerbe.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "cybergewerbe"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "cybergewerbe", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-cybergewerbe.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
