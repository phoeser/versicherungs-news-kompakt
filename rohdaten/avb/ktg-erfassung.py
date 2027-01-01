# Erfassung der Krankentagegeld-Tarife (Einzelperson) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Karenzzeit = Tag des Leistungsbeginns, Wartezeit in Monaten, Eintrittsalter ohne Grenze = 999.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-ktg.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-ktg.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


# ---- Tarife ----

def mbkt(P, **kw):
    """Regelungen der Musterbedingungen MB/KT 2009, die bei fast allen gleich sind; Abweichungen per kw."""
    d = dict(
     psychische_erkrankungen=(True, P, "keine Sonderbegrenzung, nur 8 Monate Wartezeit Psychotherapie"),
     mutterschutz=(True, P + " § 1a", "Leistung in den Schutzfristen"),
     leistung_ausland=(False, P + " § 1 Abs. 7", "im Ausland nur bei stationärer Behandlung"),
     aufenthalt_frei=(False, P + " § 5 Abs. 1 f", "außerhalb des gewöhnlichen Aufenthalts nur stationär"),
     sucht_entzug=(False, P + " § 5 Abs. 1 b", "Entziehungsmaßnahmen ausgeschlossen"),
     wartezeit=(3, P + " § 3 Abs. 2", "3 Monate, Unfall keine"),
     keine_herabsetzung=(False, P + " § 4 Abs. 4", "Herabsetzung bei sinkendem Nettoeinkommen möglich"),
     bu_nachleistung=(True, P + " § 15 Abs. 1 b", "laufende AU bis 3 Monate nach Eintritt der BU"),
     berufswechsel_frei=(False, P + " § 9 Abs. 5", "Berufswechsel anzeigepflichtig"),
     keine_bu_vermutung_kurz=(True, P, "keine BU-Vermutung geregelt"),
     anwartschaft=(True, P + " § 15 Abs. 2", "Anwartschaft bzw. Ruhen möglich"),
     au_rueckwirkend=(False, P + " § 9 Abs. 1", "Kürzung bei verspäteter Anzeige möglich"),
     rentenbeginn_flexibel=(True, P + " § 15 Abs. 1 c", "Ende mit Bezug der Altersrente"),
     leistungsdauer_unbegrenzt=(True, P + " § 1 Abs. 1", "für die Dauer der Arbeitsunfähigkeit, keine Höchstdauer?"),
     nachversicherung=(False, P, NG),
     beitragsbefreiung=(False, P, NG),
     transparenz_uebersicht=(False, P, "keine tabellarische Übersicht"),
    )
    d.update(kw)
    return basis(**d)

HUKK_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_krankentagegeld.pdf",
                dokument="HUK-COBURG Krankentagegeld, AVB (MB/KT 2009 mit Tarifbedingungen), Stand 06.2024", stand="2024-06", abgerufen="2026-12-18")
def hukk():
    P = "HUK AVB Krankentagegeld 06.2024"
    return mbkt(P,
     wiedereingliederung=(True, P + " § 4 Abs. 2.2", "Hamburger Modell, Arbeitnehmer bis 182 Tage"),
     kur_reha=(False, P + " § 5 Abs. 1 g", "Kur und Reha ausgeschlossen"),
     nachversicherung=(True, P + " § 4 Abs. 5.1", "bis 10 % je Jahr ohne Risikoprüfung"),
     karenzzeit_min=(8, "huk.de Produktseite Krankentagegeld", "KT1 ab Tag 8 (Selbstständige), KT6 ab Tag 43"),
     leistungsdauer_unbegrenzt=(True, "huk.de Produktseite Krankentagegeld", "ohne zeitliche Begrenzung"),
     bu_nachleistung=(True, P + " § 15 Abs. 1 b", "bis 3 Monate"),
     kuendigungsverzicht=(True, P + " § 14 Abs. 1.2", "Verzicht bei angerechneter Vorversicherung?"),
     beitragsbefreiung=(False, P, "keine Beitragsbefreiung während der AU"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

SDKK_SRC = dict(url="https://www.sdk.de/downloads/sdk/AVB_Krankentagegeld_TA_1.513_01.22.pdf",
                dokument="SDK Krankentagegeld Tarif TA (TA2–TA52), AVB MB/KT 2009 mit Tarifbedingungen, Formular 1.513, Stand 01.2022", stand="2022-01", abgerufen="2026-12-18")
def sdkk():
    P = "SDK AVB TA 1.513"
    return mbkt(P,
     wiedereingliederung=(False, P + " Tarif TA", "nur bei völliger Arbeitsunfähigkeit"),
     kur_reha=(True, P + " zu § 5 Abs. 1 g", "nach mind. 4 Wochen AU mit Attest?"),
     nachversicherung=(True, P + " zu § 2", "Erhöhung bei Einkommenssteigerung ohne Risikoprüfung"),
     karenzzeit_min=(15, P + " Tarif TA2", "frühestens ab Tag 15"),
     leistungsdauer_unbegrenzt=(True, P + " Tarif TA", "grundsätzlich ohne zeitliche Begrenzung"),
     eintrittsalter=(60, P + " Tarif TA", "Eintrittsalter 16 bis 60"),
     bu_nachleistung=(True, P + " Tarif TA", "bis 6 Monate nach Eintritt der BU"),
     kuendigungsverzicht=(False, P + " zu § 14 Abs. 1", "Verzicht nur bei Krankheitskosten-Vollversicherung bei der SDK"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

BARK_SRC = dict(url="https://media.barmenia.de/media/global_media/dokumente/dokumentencenter/bk/bedingungen_2/K3868.pdf",
                dokument="Barmenia Krankentagegeld, AVB Teil I MB/KT 09 und Teil II TB/KT 94, Formular K 3868 0125, Stand 01.01.2025", stand="2025-01", abgerufen="2026-12-18")
def bark():
    P = "Barmenia AVB K 3868"
    return mbkt(P,
     kur_reha=(False, P + " § 5 Abs. 1 g", "Kur und Reha ausgeschlossen"),
     kuendigungsverzicht=(True, P + " § 14 Abs. 1.1", "Verzicht für Wechsler aus GKV mit Vorversicherung?"),
     nachversicherung=NA,
     transparenz_ein_werk=(False, P, "Besondere Tarifbedingungen separat"),
    )

HALK_SRC = dict(url="https://www.hallesche.de/-/media/druckstuecke/bedingungen/pm/25/bedingungenmbktpm25pdf/bedingungen-mbkt-pm25.pdf",
                dokument="Hallesche Krankentagegeld, AVB Teil I MB/KT 2009 und Teil II TB/KT 2013, PM 25u 06.25 (Fassung 01.2026); Teil III Tarif nicht enthalten", stand="2026-01", abgerufen="2026-12-18")
def halk():
    P = "Hallesche AVB PM 25u"
    return mbkt(P,
     wiedereingliederung=(True, P + " TB § 1 Abs. 3", "bis 8 Wochen, nur mit Vollversicherung bei der Hallesche?"),
     kur_reha=(True, P + " TB § 5", "Sanatorium nach 4 Wochen AU und gesetzliche Reha"),
     nachversicherung=(True, P + " TB § 4", "binnen 2 Monaten nach Einkommenssteigerung"),
     kuendigungsverzicht=(True, P + " TB § 14", "Verzicht auf ordentliches Kündigungsrecht"),
     transparenz_ein_werk=(False, P, "Tarifteil III separat"),
    )

UNIK_SRC = dict(url="https://universa.de/site/assets/files/133757/bedingungen-private_zusatzversicherung-krankentagegeld-uni_kt.pdf",
                dokument="uniVersa Krankentagegeld uni-KT, MB/KT 2009 mit TB/KT KVB-086 05.25 und Tarif", stand="2025-05", abgerufen="2026-12-18")
def unik():
    P = "uniVersa uni-KT KVB-086"
    return mbkt(P,
     wiedereingliederung=(True, P + " § 1 Abs. 3", "anteilig bis 84 Tage, nur mit Vollversicherung bei uniVersa?"),
     kur_reha=(True, P + " § 5 Abs. 1.4", "mit vorheriger schriftlicher Zusage?"),
     nachversicherung=(True, P + " § 4 Abs. 11", "Anpassung alle 2 Jahre und bei Einkommenserhöhung"),
     karenzzeit_min=(15, P + " Tarif", "Tarifstufen ab Tag 15"),
     leistungsdauer_unbegrenzt=(True, P + " § 4 Abs. 1.1", "unbegrenzt"),
     eintrittsalter=(66, P + " § 1 Abs. 1.2", "Aufnahme 18 bis 66"),
     kuendigungsverzicht=(False, P + " § 14 Abs. 1.1", "Verzicht nur mit Vollversicherung"),
     rentenbeginn_flexibel=(False, P + " § 15 Abs. 1 ca", "Ende spätestens mit 67"),
     transparenz_ein_werk=(True, P, "ein Bedingungswerk"),
    )

ARAGK_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-kv-zusatz.pdf",
                 dokument="ARAG Krankenzusatzversicherung, Bedingungen A842 04.2026: MB/KT 2009, TB/KT 2013 und Tarif 37 (Krankentagegeld)", stand="2026-04", abgerufen="2026-12-18")
def aragk():
    P = "ARAG A842 TB/KT 2013 Tarif 37"
    return mbkt(P,
     wiedereingliederung=(True, P + " TB § 1", "anteilig, mit vorheriger schriftlicher Zustimmung?"),
     kur_reha=(False, P + " § 5 Abs. 1 g", "Kur und Reha ausgeschlossen?"),
     karenzzeit_min=(43, P + " Tarif 37", "erster Leistungstag = 43. Tag der AU"),
     kuendigungsverzicht=(False, P + " TB § 14", "Verzicht nur mit Krankheitskosten-Vollversicherung bei der ARAG"),
     transparenz_ein_werk=(True, P, "Sammelwerk aller Zusatztarife"),
    )

TARIFE = [
 T(id="arag-ktg-37", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Krankentagegeld", tarif="37", stufe="basis", quelle=ARAGK_SRC, k=aragk()),
 T(id="hallesche-ktg", gesellschaft="hallesche-kranken", anbieter="Hallesche", produkt="Krankentagegeld", tarif="KT (PM 25u)", stufe="komfort", quelle=HALK_SRC, k=halk()),
 T(id="universa-ktg-uni-kt", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="Krankentagegeld", tarif="uni-KT", stufe="komfort", quelle=UNIK_SRC, k=unik()),
 T(id="huk-ktg", gesellschaft="huk-coburg-kranken", anbieter="HUK-COBURG", produkt="Krankentagegeld", tarif="Krankentagegeld", stufe="komfort", quelle=HUKK_SRC, k=hukk()),
 T(id="sdk-ktg-ta", gesellschaft="suddeutsche-kranken", anbieter="SDK", produkt="Krankentagegeld", tarif="TA", stufe="komfort", quelle=SDKK_SRC, k=sdkk()),
 T(id="barmenia-ktg", gesellschaft="barmenia-kv-ag", anbieter="Barmenia", produkt="Krankentagegeld", tarif="KT (K 3868)", stufe="komfort", quelle=BARK_SRC, k=bark()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-ktg.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "ktg"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "ktg", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-ktg.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
