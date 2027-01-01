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

HX_SRC = dict(url="https://brochureware.hiscox.de/system/files/documents/2026/highlights-cyberclear-kleinunternehmen.pdf",
              dokument="Hiscox CyberClear für Kleinunternehmen, Highlights (02/2026)", stand="2026-02", abgerufen="2026-12-25")
def hx(plus):
    P = "Hiscox CyberClear Highlights"
    return basis(
     betriebsunterbrechung=(False, P, "optional (Tagespauschale)"), datenwiederherstellung=(True, P, "inkl. Hardware"),
     forensik=(True, P, None), krisenhotline=(True, P, "Krisenmanagement"), haftpflicht=(True, P, None),
     zahlungsbetrug=(True, P, "Forderungsausfall bei manipulierten Zahlungsdaten"), benachrichtigung_pr=(True, P, None),
     hardware=(True, P, None), selbstbeteiligung=(0, P, "Plus: 0 €") if plus else NA, praevention=(True, P, "Schulung, Phishing-Test, Scan"),
     transparenz_uebersicht=(True, P, "Highlightblatt"),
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
