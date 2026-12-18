# Erfassung der Pflegetagegeld-Tarife (ungefördert, Einzelperson) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Leistungshöhen in % der PG5-Leistung, Beträge in €, unbegrenzt = 999999999, Eintrittsalter ohne Grenze = 999.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-pflege.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-pflege.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

# ---- Tarife ----
SDKP_SRC = dict(url="https://www.sdk.de/downloads/Bedingungen/AVB-Pflegeergaenzung-Tarif-PG-1.519.pdf",
                dokument="SDK Pflegeergänzung, AVB Teil I–III mit Tarif PG (PG1–PG5) und PEV, Formular 1.519, Stand 08.10.2026", stand="2026-10", abgerufen="2026-12-18")
def sdkp():
    P = "AVB SDK Tarif PG 1.519"
    return basis(
     anerkennung_spv=(True, P + " Tarif PG, Feststellung", "Einstufung der Pflegepflichtversicherung gilt"),
     ambulant_gleich_stationaer=(True, P + " Tarif PG, Höhe der Leistungen", "ambulant bis zur Höhe stationär wählbar"),
     leistung_pg1=(True, P + " Tarif PG", "Tarifeinheit PG1"),
     einmalleistung=(False, P + " Tarif PGU", "nur Zusatzbaustein bei Unfall"),
     leistung_ausland=(True, P + " Tarif PG", "weltweit, auch nach Wegzug"),
     dynamik=(True, P + " Tarif PG, Dynamik", "alle 2 Jahre 5 % bis 70"),
     nachversicherung=(False, P, NG),
     leistung_ohne_kostennachweis=(True, P + " Tarif PG", "Pflegegeld nach Einstufung?"),
     leistung_pg2_prozent=(100, P + " Tarif PG", "je Pflegegrad frei wählbar (beste Staffel)?"),
     leistung_pg3_prozent=(100, P + " Tarif PG", "je Pflegegrad frei wählbar (beste Staffel)?"),
     wartezeit=(0, P + " Teil II zu § 3", "Wartezeit entfällt?"),
     beitragsbefreiung_ab=(2, P + " Tarif PG", "ab Pflegegrad 2"),
     eintrittsalter=(999, P, "keine Altersgrenze geregelt"),
     krieg=(False, P + " § 5 a", "Kriegsereignisse ausgeschlossen"),
     sucht=(True, P + " Teil II zu § 5 b", "Leistung auch bei Sucht"),
     vorsatz_nur=(True, P + " § 5 b", None),
     keine_ruhen_ausland=(True, P + " Tarif PG", None),
     keine_pflichtbegutachtung=(True, P + " Tarif PG, Feststellung", "eigene Untersuchung nur ohne gesetzliche Einstufung?"),
     beitragspause=(False, P + " § 8 Abs. 1", "nur Ruhen bei Hilfebedürftigkeit"),
     anwartschaft=(True, P + " Tarif AWV", None),
     rueckwirkend=(True, P + " Tarif PG", "ab Leistungsbeginn der Pflegepflichtversicherung"),
     ohne_gesundheitsfragen=(False, None, "Risikoprüfung"),
     verzicht_kuendigung=(True, P + " § 14 Abs. 1", None),
     transparenz_ein_werk=(True, None, "Teil I–III in einem Werk"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))

ARAGP_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-pflegezusatz.pdf",
                 dokument="ARAG Krankenversicherung Pflegezusatz, Bedingungsheft Unisex Stand 1.2024 (27414 1.2025), Tarif PIN", stand="2024-01", abgerufen="2026-12-18")
def aragp():
    P = "AVB ARAG Tarif PIN"
    return basis(
     anerkennung_spv=(True, P, "Nachweis per Einstufungsbescheid"),
     ambulant_gleich_stationaer=(True, P, "Leistung für jeden Tag der notwendigen Pflege"),
     leistung_pg1=(True, P, "Stufe PIN1"),
     einmalleistung=(True, P + " Nr. 1c", "60-faches Tagegeld einmalig?"),
     leistung_ausland=(True, P + " Nr. 2a", "EU/EWR"),
     dynamik=(True, P + " Nr. 1b", "alle 3 Jahre nach Verbraucherpreisindex"),
     nachversicherung=(True, P + " Nr. 1d", None),
     leistung_ohne_kostennachweis=(True, P, None),
     leistung_pg2_prozent=(100, P, "Tagessatz je Stufe frei wählbar (beste Staffel)?"),
     leistung_pg3_prozent=(100, P, "Tagessatz je Stufe frei wählbar (beste Staffel)?"),
     wartezeit=(0, P + " TB § 3", "Wartezeit entfällt"),
     beitragsbefreiung_ab=(4, P + " Nr. 2b", "ab Pflegegrad 4"),
     eintrittsalter=(999, P, "keine Altersgrenze geregelt"),
     krieg=(False, P + " § 5 Abs. 1 a", "ausgeschlossen, außer bei Überraschung im Ausland"),
     sucht=(True, P + " TB § 5 Abs. 2", "Ausschluss aufgehoben"),
     vorsatz_nur=(True, P + " TB § 5 Abs. 2", "auch Vorsatzausschluss aufgehoben"),
     keine_ruhen_ausland=(True, P + " Nr. 2a", "EU/EWR, außerhalb 3 Monate"),
     keine_pflichtbegutachtung=(False, P + " § 9 Abs. 4", "Untersuchungspflicht durch Arzt des Versicherers"),
     beitragspause=(False, P, NG),
     anwartschaft=(False, P, NG),
     rueckwirkend=(True, P + " Nr. 2d", "Beginn mit den gesetzlichen Leistungen"),
     ohne_gesundheitsfragen=(False, None, "Risikoprüfung"),
     verzicht_kuendigung=(True, P + " TB § 14", None),
     transparenz_ein_werk=(True, None, "ein Bedingungsheft"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))

WUEP_SRC = dict(url="https://wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/krankenversicherung/40257_AVB-Pflegezusatzversicherung.pdf",
                dokument="Württembergische Krankenversicherung AG, Pflegezusatzversicherung Formular 40257, Tarif PZ (Pflegemonatsgeld), Stand November 2023", stand="2023-11", abgerufen="2026-12-18")
def wuep():
    P = "AVB Württ. Tarif PZ 40257"
    return basis(
     anerkennung_spv=(True, P + " § 6 (2)", "Gutachten der Pflegepflichtversicherung maßgeblich"),
     ambulant_gleich_stationaer=(True, P + " Tarif PZ", "100 % ambulant und stationär"),
     leistung_pg1=(True, P + " Tarif PZ", None),
     einmalleistung=(False, P + " Tarif PZEL", "nur eigener Zusatztarif"),
     leistung_ausland=(True, P + " zu § 1 (5)", "weltweit"),
     dynamik=(True, P + " Tarif PZ Ziff. 3.1", "jährlich 4 % bis 70"),
     nachversicherung=(True, P + " Tarif PZ Ziff. 4.1", "bis 25 % bei Ereignissen"),
     leistung_ohne_kostennachweis=(True, P + " § 6 (2)", None),
     leistung_pg2_prozent=(100, P + " Tarif PZ", "gleicher Betrag in jedem Pflegegrad"),
     leistung_pg3_prozent=(100, P + " Tarif PZ", "gleicher Betrag in jedem Pflegegrad"),
     wartezeit=(0, P + " zu § 3", "Wartezeiten entfallen"),
     beitragsbefreiung_ab=(4, P + " Tarif PZ Ziff. 2", "ab Pflegegrad 4"),
     eintrittsalter=(999, P, "keine Altersgrenze geregelt"),
     krieg=(False, P + " zu § 5 (1) a", "nur bei Überraschung im Ausland versichert"),
     sucht=(True, P + " zu § 5 (1) b", "Ausschluss entfällt"),
     vorsatz_nur=(True, P + " zu § 5 (1) b", "auch Vorsatzausschluss entfällt"),
     keine_ruhen_ausland=(True, P + " zu § 5 (1) c", "Auslandsruhen entfällt"),
     keine_pflichtbegutachtung=(False, P + " § 9 (4), § 6 (2)", "Untersuchung und Aktenprüfung möglich"),
     beitragspause=(True, P + " zu § 13", "Ruhen bei Arbeitslosigkeit bis 6 Monate"),
     anwartschaft=(True, P + " zu § 13", "bei längerem Auslandsaufenthalt"),
     rueckwirkend=(True, P + " zu § 6 (1)", "ab Beginn der Pflegebedürftigkeit"),
     ohne_gesundheitsfragen=(False, None, "Risikoprüfung"),
     verzicht_kuendigung=(True, P + " § 14 (1)", "Verzicht bei Kalkulation nach Art der Lebensversicherung?"),
     transparenz_ein_werk=(False, None, "Übersichtsblatt, Infoblätter, AVB, Tarife und Besondere Bedingungen"),
     transparenz_uebersicht=(True, None, "Übersichtsblatt"))

TARIFE = [
 T(id="sdk-pflege-pg", gesellschaft="suddeutsche-kranken", anbieter="SDK", produkt="Pflegeergänzung", tarif="PG", stufe="premium", quelle=SDKP_SRC, k=sdkp()),
 T(id="arag-pflege-pin", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Pflegezusatz", tarif="PIN", stufe="komfort", quelle=ARAGP_SRC, k=aragp()),
 T(id="wuerttembergische-pflege-pz", gesellschaft="wurttembergische-kranken", anbieter="Württembergische", produkt="Pflegezusatzversicherung", tarif="PZ Pflegemonatsgeld", stufe="komfort", quelle=WUEP_SRC, k=wuep()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-pflege.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "pflege"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "pflege", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-pflege.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
