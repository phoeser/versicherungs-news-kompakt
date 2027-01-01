# Erfassung der Cyber-Tarife (privat) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Summen und SB in €.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-cyber.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-cyber.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----
INTC_SRC = dict(url="https://makler.inter.de/fileadmin/user_upload/komposit/privat/cyber/INTER_Cyber_Leistung.pdf",
                dokument="INTER CyberGuard, Leistungsübersicht (cyberguard 2407)", stand="2024-07", abgerufen="2026-12-25")
def intc():
    P = "INTER CyberGuard Leistungsübersicht"
    return basis(
     online_shopping=(True, P, "Kauf und Verkauf, ab 50 € Warenwert, 2 Fälle/Jahr"),
     online_banking=(True, P, "Phishing, Pharming, Skimming"),
     identitaet=(True, P, "inkl. Ersatz von Karten und Ausweisen"),
     cybermobbing=(True, P, "psychologische Beratung 500 €, Löschung"),
     datenrettung=(True, P, "bis 2.000 €"),
     erpressung=(False, P, "nicht genannt"),
     rechtsberatung=(True, P, "anwaltliche Erstberatung nach RVG"),
     internet_haftpflicht=(True, P, "Weitergabe von Schadsoftware bis 2.500 €"),
     smarthome=(True, P, "Reparatur bis 15.000 €"),
     assistance=(False, P, "Hotline, nicht ausdrücklich 24 Std."),
     versicherungssumme=(15000, P, "insgesamt je Fall 15.000 €"), shopping_summe=(15000, P, None), banking_summe=(15000, P, None),
     selbstbeteiligung=(0, P, "keine SB genannt?"),
     grobe_fahrlaessigkeit=NA, keine_virenschutzpflicht=NA,
     weltweit=(True, P, "EU-weit"),
     familie=(True, P, "Familie im Haushalt"),
     kuendigungsverzicht=(False, P, NG), innovationsklausel=(True, P, "Leistungs-Upgrade"),
     praevention=(False, P, "nicht genannt"),
     transparenz_ein_werk=(False, P, "Leistungsübersicht, AVB separat"), transparenz_uebersicht=(True, P, None),
    )

VGHC_SRC = dict(url="https://www.vgh.de/export/sites/vgh/_resources/downloads/pdf/privat_versicherungen/haftpflichtundrechtsschutz/CyberSchutz_Prospekt_Privatkunden.pdf",
                dokument="VGH CyberSchutz Privatkunden, Prospekt", stand="2026", abgerufen="2026-12-25")
def vghc():
    P = "VGH CyberSchutz Prospekt"
    return basis(
     online_shopping=(True, P, "nicht oder falsch gelieferte Ware"),
     online_banking=(True, P, "Phishing, Beispiel 2.500 €"),
     identitaet=(True, P, None),
     cybermobbing=(True, P, "psychologische Beratung, Löschung"),
     datenrettung=(True, P, "bis 3.000 €"),
     erpressung=(False, P, "nicht genannt"),
     rechtsberatung=(False, P, "nur mit optionalem Cyber-Rechtsschutz"),
     internet_haftpflicht=(True, P, "Schadprogramme, Datenschutz, Urheberrecht, Mobbing durch Kinder"),
     smarthome=(True, P, "Mehrkosten bei Smarthome-Geräten"),
     assistance=(True, P, "24/7 telefonischer Notdienst"),
     versicherungssumme=(20000, P, "je 20.000 € für Eigen- und Drittschäden"), shopping_summe=NA, banking_summe=NA,
     selbstbeteiligung=(150, P, None),
     grobe_fahrlaessigkeit=NA, keine_virenschutzpflicht=NA, weltweit=NA,
     familie=(False, P, "nur Haftpflicht für minderjährige Kinder genannt?"),
     kuendigungsverzicht=(False, P, NG), innovationsklausel=(False, P, NG),
     praevention=(True, P, "Cyber-Fuchs Privat: Scans und Datenpannen-Prüfung"),
     transparenz_ein_werk=(False, P, "Prospekt, AVB separat"), transparenz_uebersicht=(False, P, "keine Tabelle"),
    )

SVC_SRC = dict(url="https://www.sparkassenversicherung.de/export/sites/svag/_resources/download_galerien/internetschutz/leistungsuebersicht-internetschutz.pdf",
               dokument="SV SparkassenVersicherung InternetSchutz, Leistungsübersicht (3453-04001/0921, Stand 09/2021)", stand="2021-09", abgerufen="2026-12-25")
def svc():
    P = "SV InternetSchutz Leistungsübersicht"
    return basis(
     online_shopping=(True, P, "Kauf und Verkauf je bis 3.000 €"),
     online_banking=(True, P, "bis 15.000 €"),
     identitaet=(True, P, "bis 15.000 €, Ausweisersatz bis 250 €"),
     cybermobbing=(True, P, "psychologische Erstberatung, Löschung"),
     datenrettung=(True, P, "bis 2.000 €"),
     erpressung=(False, P, "nicht genannt"),
     rechtsberatung=(True, P, "rechtliche Erstberatung nach Datenmissbrauch"),
     internet_haftpflicht=(False, P, "nicht genannt"), smarthome=(False, P, "nicht genannt"), assistance=(False, P, "nicht genannt"),
     versicherungssumme=(15000, P, "Online-Banking und Identität"), shopping_summe=(3000, P, None), banking_summe=(15000, P, None),
     selbstbeteiligung=(150, P, "150 € bei Zahlungsinstituten"),
     grobe_fahrlaessigkeit=NA, keine_virenschutzpflicht=NA, weltweit=NA, familie=NA,
     kuendigungsverzicht=NA, innovationsklausel=NA,
     praevention=(True, P, "Identitätsschutz Owl"),
     transparenz_ein_werk=(False, P, "Leistungsübersicht, AVB separat"), transparenz_uebersicht=(True, P, None),
    )

BAC_SRC = dict(url="https://media.barmenia.de/media/global_media/dokumente/dokumentencenter/ba/bedingungen/A3430.pdf",
               dokument="Barmenia-Internet-Schutzbrief, Bedingungen A 3430-04 (Stand 01.01.2023)", stand="2023-01", abgerufen="2026-12-25")
def bac():
    P = "Barmenia Internet-Schutzbrief A 3430"
    return basis(
     online_shopping=(False, P + " Ziff. 3.1.2", "nur telefonische Rechtsberatung"),
     online_banking=(False, P, NG),
     identitaet=(True, P + " Ziff. 3.1.1", "Online-Schutz-Radar als Service, keine Erstattung?"),
     cybermobbing=(True, P + " Ziff. 3.2.1", "Löschung bis 5.000 € je Jahr, psychologische Akuthilfe"),
     datenrettung=(True, P + " Ziff. 3.2.2", "bis 500 €, 3 Monate Wartezeit"),
     erpressung=(False, P, NG),
     rechtsberatung=(True, P + " Ziff. 3.1.2", "telefonische Erstberatung"),
     internet_haftpflicht=(False, P, NG), smarthome=(False, P + " Ziff. 2.3", "nur PC, Laptop, Tablet, Smartphone"),
     assistance=(False, P + " Ziff. 1.1", "nur Schadenmeldung rund um die Uhr"),
     versicherungssumme=(5000, P + " Ziff. 3.2.1", "höchste genannte Einzelsumme"), shopping_summe=(0, P, "keine Erstattung"), banking_summe=(0, P, "keine Erstattung"),
     selbstbeteiligung=(50, P, "50 € bei Löschung und Datenrettung"),
     grobe_fahrlaessigkeit=(False, P + " Ziff. 5.2, 6.3", "Kürzung nach Schwere des Verschuldens"),
     keine_virenschutzpflicht=(False, P + " Ziff. 6.1", "Virenscanner bzw. Firewall nach Stand der Technik"),
     weltweit=(False, P + " Ziff. 4", "nur Deutschland"),
     familie=(True, P + " Ziff. 2.2", "Personen in häuslicher Gemeinschaft"),
     kuendigungsverzicht=(False, P + " Ziff. 7.2", NG), innovationsklausel=(True, P + " Ziff. 14", None),
     praevention=(True, P + " Ziff. 3.1.1", "Online-Schutz-Radar"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"), transparenz_uebersicht=(False, P, "keine Tabelle"),
    )

TARIFE = [
 T(id="inter-cyberguard", gesellschaft="inter-allgemeine-versicherung", anbieter="INTER", produkt="CyberGuard", tarif="Standard", stufe="komfort", quelle=INTC_SRC, k=intc()),
 T(id="vgh-cyberschutz-privat", gesellschaft="vgh-landschaftliche-brandkasse-hannover", anbieter="VGH", produkt="CyberSchutz Privatkunden", tarif="Standard", stufe="komfort", quelle=VGHC_SRC, k=vghc()),
 T(id="sv-internetschutz", gesellschaft="sv-sparkassenversicherung-gebaudeversicherung", anbieter="SV SparkassenVersicherung", produkt="InternetSchutz", tarif="Standard", stufe="komfort", quelle=SVC_SRC, k=svc()),
 T(id="barmenia-internet-schutzbrief", gesellschaft="barmenia-allgemeine-versicherung", anbieter="Barmenia", produkt="Internet-Schutzbrief", tarif="A 3430", stufe="basis", quelle=BAC_SRC, k=bac()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-cyber.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "cyber"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "cyber", "stand": "2026-12-25", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-cyber.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
