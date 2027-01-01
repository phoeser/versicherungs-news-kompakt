# Erfassung der Katzen-OP-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Beträge in €, Wartezeit in Tagen, unbegrenzt = 999999999, Eintrittsalter ohne Grenze = 999.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-katzenop.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-katzenop.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

# ---- Tarife ----
AGK_SRC = dict(url="https://www.agila.de/images/pdf/Vertragswerke/2026-07-15_DE_AGILA_Vertragswerk_barrierefrei.pdf",
               dokument="AGILA Vertragswerk Deutschland, Katzen-OP-Kostenschutz (OPS) 11/2025, Stand 15.07.2026", stand="2026-07", abgerufen="2026-12-25")
def agk():
    P = "AGILA Katzen-OP-Kostenschutz OPS 11/2025"
    return basis(
     vor_nachbehandlung=(True, P, "Nachbehandlung inkl. physikalischer Therapie"),
     diagnostik_bildgebung=(True, P, "Diagnostik vor der OP"),
     unterbringung_klinik=(True, P, "stationäre Unterbringung"),
     physiotherapie=(True, P, "physikalische Therapie in der Nachbehandlung"),
     kastration_medizinisch=(True, P, "nur bei medizinischer Indikation"),
     zahn_op=(False, P, "nur als Zusatzbaustein"),
     notdienst=(False, P, "Notdienstgebühr nur im Krankenschutz"),
     ausland=(True, P, "vorübergehender Auslandsaufenthalt"),
     jahreshoechstleistung=(O, P, "Versicherungssumme laut Versicherungsschein"),
     got_satz=(4, P, "bis 4-facher GOT-Satz"),
     wartezeit=(30, P, "1 Monat, Unfall keine"),
     eintrittsalter=(10, P, "Katzen bis 10 Jahre"),
     erbkrankheiten=(False, P, "angeborene Krankheiten ausgeschlossen"),
     keine_rasseausschluesse=(True, P, "keine Rasseliste"),
     freie_tierarztwahl=(True, P, "freie Tierarzt- und Klinikwahl"),
     kein_kuendigungsrecht_schaden=(True, P + " AHKV § 3 Abs. 4", "Kündigungsverzicht wie im Hundetarif?"),
     transparenz_ein_werk=(True, P, "ein Vertragswerk"),
    )

HMK_SRC = dict(url="https://hansemerkur.de/katzen-op-versicherung",
               dokument="HanseMerkur Katzen-OP-Versicherung, Tarifvergleich Komfort/Premium/Premium plus (Produktseite, Leistungsübersicht MS 125)", stand="2026-12", abgerufen="2026-12-25")
def hmk(st):
    P = "HanseMerkur Tarifvergleich Katzen-OP"
    k = st == "komfort"
    tage = {"komfort": 15, "premium": 30, "premiumplus": 60}[st]
    return basis(
     vor_nachbehandlung=(True, P, f"Nachbehandlung {tage} Tage"),
     diagnostik_bildgebung=(True, P, "letzter Vorbereitungstag und OP-Tag"),
     unterbringung_klinik=(True, P, f"{tage} Tage"),
     physiotherapie=(True, P, f"Physio/Osteopathie {tage} Tage"),
     kastration_medizinisch=(False, P, NG),
     zahn_op=(False, P, "nicht versichert" if k else "nur optionaler Baustein"),
     notdienst=(False, P, "nicht genannt") if k else (True, P, "Notdienstgebühren inkl."),
     jahreshoechstleistung=({"komfort": 2500, "premium": 5000, "premiumplus": U}[st], P, None),
     got_satz=(3 if k else 4, P, None),
     selbstbeteiligung=(0, P, "ohne, 250 oder 500 € wählbar"),
     wartezeit=(30, P, "1 Monat, Unfall keine"),
     eintrittsalter=(8, P + " FAQ", "Höchstalter 8 Jahre"),
     erbkrankheiten=(True, P, "alle rassespezifischen Erkrankungen versichert?"),
     keine_sonderwartezeit=(True, P, "keine besondere Wartezeit genannt?") if k else (False, P, "besondere Diagnosen " + ("12" if st == "premium" else "6") + " Monate"),
     keine_rasseausschluesse=(True, P, "alle Rassen versicherbar"),
     keine_altersminderung=(True, P, "keine altersbedingten Anpassungen"),
     freie_tierarztwahl=(True, P, None),
     kein_kuendigungsrecht_schaden=(True, P, "Kündigungsschutz im Schadenfall ab Beginn"),
     transparenz_uebersicht=(True, P, "Leistungsübersicht MS 125"),
    )

UEK_SRC = dict(url="https://uelzener.de/app/uploads/2025/07/Leistungsuebersicht_Katze_OP_KV_0725.pdf",
               dokument="Uelzener OP- und Krankenversicherung für Katzen, Leistungsübersicht DOC-397_0625_V02 (OP-Versicherung)", stand="2025-06", abgerufen="2026-12-25")
def uek():
    P = "Uelzener Leistungsübersicht Katze OP"
    return basis(
     vor_nachbehandlung=(True, P, "2 Untersuchungstage vor, 14 Tage nach der OP"),
     diagnostik_bildgebung=(True, P, "Bildgebung unter Narkose im Rahmen der OP"),
     unterbringung_klinik=(True, P, "bis 14 Tage"),
     physiotherapie=(True, P, "12 Wochen nach OP"),
     kastration_medizinisch=(False, P, "nur Kastrationszuschuss 100/150 €"),
     zahn_op=(False, P, NG),
     notdienst=(True, P, "Notdienstgebühren bei OP"),
     ausland=(True, P, "weltweit bis 12 Monate"),
     jahreshoechstleistung=(U, P, "unbegrenzt, 1.000 € oder 500 € wählbar"),
     got_satz=(4, P, "bis 100 % unabhängig vom GOT-Satz?"),
     selbstbeteiligung=(0, P, "ohne, 20 % oder 40 % wählbar"),
     wartezeit=(30, P, "30 Tage, Unfall 7 Tage"),
     eintrittsalter=(999, P, "keine Altersgrenze"),
     erbkrankheiten=(True, P, "besondere OPs (Herz, Brachycephalie, Kryptorchismus) nach 1 Jahr?"),
     keine_sonderwartezeit=(False, P, "1 Jahr für besondere Operationen"),
     keine_rasseausschluesse=(True, P, "alle Rassen versicherbar"),
     keine_altersminderung=(True, P, "keine Leistungskürzung, Beitrag +5 % p. a. ab 6 Jahren"),
     freie_tierarztwahl=(True, P, None),
     transparenz_uebersicht=(True, P, None),
    )

ALK_SRC = dict(url="https://goa-cdeportale.allianz.de/MMS/--2/MMS--2335Z0.pdf.open.pdf",
               dokument="Allianz Tierkrankenversicherung Hunde und Katzen, Leistungsübersicht Basis/Smart/Komfort/Premium, MMS--2335Z0 (Druckvermerk 8.24)", stand="2024-08", abgerufen="2026-12-25")
ALK_JHL = {"basis": 3000, "smart": 7500, "komfort": U, "premium": U}
def alk(st):
    P = "Allianz Leistungsübersicht MMS--2335Z0"
    b = st == "basis"
    return basis(
     vor_nachbehandlung=(True, P, "bis 15 Tage" if st in ("basis", "smart") else "bis 20 Tage"),
     diagnostik_bildgebung=(True, P, "Röntgen, MRT, CT"),
     physiotherapie=(True, P, "bis 500 €"),
     zahn_op=(True, P, "Zahnbehandlung unter Narkose"),
     notdienst=(True, P, "Notfallgebühr je nach Tarif?"),
     ausland=(True, P, "weltweit bis 12 Monate"),
     jahreshoechstleistung=(ALK_JHL[st], P, "unbegrenzt" if ALK_JHL[st] == U else None),
     got_satz=(2 if b else 4, P, None),
     wartezeit=(90, P, "3 Monate bei Krankheit, Unfall sofort"),
     eintrittsalter=(999, P, "ältere Tiere lebenslang versicherbar?"),
     erbkrankheiten=(not b, P, "nicht versichert" if b else "besondere Erkrankungen einmalig begrenzt"),
     keine_rasseausschluesse=(True, P, None),
     lebenslang=(True, P, "lebenslanger Schutz"),
     transparenz_uebersicht=(True, P, "Leistungsübersicht je Tarif"),
    )

TARIFE = [
 T(id="agila-katzenop-ops", gesellschaft="agila-haustier-ag", anbieter="AGILA", produkt="Katzen-OP-Kostenschutz", tarif="OPS", stufe="komfort", quelle=AGK_SRC, k=agk()),
 T(id="hansemerkur-katzenop-komfort", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Katzen-OP-Versicherung", tarif="Komfort", stufe="basis", quelle=HMK_SRC, k=hmk("komfort")),
 T(id="hansemerkur-katzenop-premium", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Katzen-OP-Versicherung", tarif="Premium", stufe="komfort", quelle=HMK_SRC, k=hmk("premium")),
 T(id="hansemerkur-katzenop-premiumplus", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt="Katzen-OP-Versicherung", tarif="Premium plus", stufe="premium", quelle=HMK_SRC, k=hmk("premiumplus")),
 T(id="uelzener-katzenop", gesellschaft="uelzener-allgemeine-versicherung", anbieter="Uelzener", produkt="OP-Versicherung für Katzen", tarif="OP", stufe="komfort", quelle=UEK_SRC, k=uek()),
 T(id="allianz-katzenop-basis", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Katzen-OP-Versicherung", tarif="Basis", stufe="basis", quelle=ALK_SRC, k=alk("basis")),
 T(id="allianz-katzenop-smart", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Katzen-OP-Versicherung", tarif="Smart", stufe="komfort", quelle=ALK_SRC, k=alk("smart")),
 T(id="allianz-katzenop-komfort", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Katzen-OP-Versicherung", tarif="Komfort", stufe="komfort", quelle=ALK_SRC, k=alk("komfort")),
 T(id="allianz-katzenop-premium", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Katzen-OP-Versicherung", tarif="Premium", stufe="premium", quelle=ALK_SRC, k=alk("premium")),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-katzenop.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "katzenop"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "katzenop", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-katzenop.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
