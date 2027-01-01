# Erfassung der Tierkranken-Tarife (Vollschutz) für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Beträge in €, Wartezeit in Tagen, unbegrenzt = 999999999, Eintrittsalter ohne Grenze = 999.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-tierkranken.json.
import json, sys, os
O = None
U = 999999999
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    kat = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "daten/avb/kriterien-tierkranken.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

# ---- Tarife ----
HMV_SRC = {
 "hund": dict(url="https://hansemerkur.de/hundekrankenversicherung", dokument="HanseMerkur Hundekrankenversicherung, Tarifvergleich Komfort/Premium/Premium plus (Produktseite, Leistungsübersicht Tier-KV)", stand="2026-12", abgerufen="2026-12-25"),
 "katze": dict(url="https://hansemerkur.de/katzenkrankenversicherung", dokument="HanseMerkur Katzenkrankenversicherung, Tarifvergleich Komfort/Premium/Premium plus (Produktseite, Leistungsübersicht Tier-KV)", stand="2026-12", abgerufen="2026-12-25"),
}
def hmv(st):
    P = "HanseMerkur Tarifvergleich Tier-KV"; k = st == "komfort"
    return basis(
     heilbehandlung_ambulant=(True, P, "allgemeine Behandlungen"),
     op_enthalten=(True, P, "OP inkl. Vor- und Nachbehandlung"),
     medikamente=(True, P, "unter allgemeinen Behandlungen?"),
     vorsorge=(False, P, "nicht enthalten") if k else (True, P, "75 €/Jahr" if st == "premium" else "100 €/Jahr"),
     zahn_op=(False, P, "nicht enthalten" if k else "nur optionaler Baustein"),
     physiotherapie=(False, P, NG),
     alternativ=(True, P, "Homöopathie, Chiropraktik"),
     diagnostik_bildgebung=(True, P, None),
     unterbringung_klinik=(True, P, "ohne zeitliche Begrenzung"),
     notdienst=(False, P, "nicht genannt") if k else (True, P, "Notdienst im 4-fachen GOT-Satz"),
     ausland=(False, P, NG), kastration_medizinisch=(False, P, NG),
     jahreshoechstleistung=({"komfort": 2500, "premium": 5000, "premiumplus": U}[st], P, "gemeinsam für OP und allgemeine Behandlungen"),
     got_satz=(3 if k else 4, P, None),
     selbstbeteiligung=(O, P, "Beispiel mit 500 €, Optionen nicht genannt"),
     wartezeit=(30, P, "1 Monat, Unfall keine"),
     eintrittsalter=(8, P + " FAQ", "Neuabschluss bis 8 Jahre"),
     erbkrankheiten=(False, P, NG), keine_sonderwartezeit=NA, keine_rasseausschluesse=(True, P, "alle Rassen?"),
     keine_altersminderung=(True, P, "keine altersbedingten Anpassungen?"), chronisch=(False, P, NG),
     freie_tierarztwahl=(True, P, None), direktabrechnung=(False, P, NG),
     kein_kuendigungsrecht_schaden=(True, P, "Verzicht auf Kündigung im Schadenfall"), lebenslang=(False, P, NG),
     transparenz_uebersicht=(True, P, "Leistungsübersicht Tier-KV"),
    )

ALV_SRC = dict(url="https://goa-cdeportale.allianz.de/MMS/--2/MMS--2338Z0.pdf.open.pdf",
               dokument="Allianz Tierkrankenversicherung Hund, Leistungsübersicht OP-Schutz und Vollschutz Basis/Smart/Komfort/Premium, MMS--2338Z0 (00) PDF.1.26", stand="2026-01", abgerufen="2026-12-25")
ALV_AMB = {"basis": 1000, "smart": 2000, "komfort": 4000, "premium": 8000}
def alv(st):
    P = "Allianz Leistungsübersicht MMS--2338Z0"; b = st == "basis"
    return basis(
     heilbehandlung_ambulant=(True, P, "Behandlungen ohne Operation"),
     op_enthalten=(True, P, "OP-Schutz enthalten"),
     medikamente=(True, P, "Medikamente in der Behandlung?"),
     vorsorge=(True, P, "Basisvorsorge bis " + ("50 €" if b else "100 €") + "?"),
     zahn_op=(not b, P, "nicht versichert" if b else "begrenzt"),
     physiotherapie=(not b, P, "nicht versichert" if b else "begrenzt"),
     alternativ=(True, P, "z. B. Homöopathie"),
     diagnostik_bildgebung=(True, P, "Röntgen, MRT, CT"),
     unterbringung_klinik=NA, notdienst=(True, P, "Notdienstgebühr"),
     ausland=(True, P, "weltweit 12 Monate"),
     kastration_medizinisch=(not b, P, "begrenzt" if not b else "nicht versichert"),
     jahreshoechstleistung=(ALV_AMB[st], P, "für Behandlungen ohne OP"),
     got_satz=(4, P, "2- bis 4-fach, 4-fach im Notdienst?"),
     selbstbeteiligung=(0, P, "0 %, 10 % oder 20 % wählbar"),
     wartezeit=(90, P, "3 Monate bei Krankheit, Unfall keine"),
     eintrittsalter=(999, P, "auch ältere Hunde versicherbar"),
     erbkrankheiten=(not b, P, "nicht versichert" if b else "begrenzt je Diagnose?"),
     keine_sonderwartezeit=NA, keine_rasseausschluesse=(True, P, None),
     keine_altersminderung=NA, chronisch=(False, P, NG),
     freie_tierarztwahl=(True, P, None), direktabrechnung=(True, P, None),
     kein_kuendigungsrecht_schaden=(True, P, "Kündigungsverzicht erst ab 4. Jahr, bis 20.000 €?"),
     lebenslang=(True, P, "lebenslanger Schutz"),
     transparenz_uebersicht=(True, P, "Leistungsübersicht je Tarif"),
    )

UEV_SRC = dict(url="https://uelzener.de/app/uploads/2025/07/Leistungsuebersicht_Katze_OP_KV_0725.pdf",
               dokument="Uelzener OP- und Krankenversicherung für Katzen, Leistungsübersicht DOC-397_0625_V02 (Krankenversicherung)", stand="2025-06", abgerufen="2026-12-25")
def uev():
    P = "Uelzener Leistungsübersicht Katze KV"
    return basis(
     heilbehandlung_ambulant=(True, P, None), op_enthalten=(True, P, "OP-Versicherung im Paket"),
     medikamente=(True, P, "?"), vorsorge=(False, P, "Gesundheit PLUS nur gegen Mehrbeitrag"),
     zahn_op=(False, P, "Zahnreinigung nur im Baustein?"), physiotherapie=(True, P, "12 Wochen nach OP"),
     alternativ=(False, P, NG), diagnostik_bildgebung=(True, P, None),
     unterbringung_klinik=(True, P, "bis 14 Tage"), notdienst=(True, P, "Notdienstgebühren"),
     ausland=(True, P, "weltweit bis 12 Monate"), kastration_medizinisch=(False, P, "nur Kastrationszuschuss"),
     jahreshoechstleistung=(U, P, "unbegrenzt, 1.000 € oder 500 € wählbar"),
     got_satz=(4, P, "unabhängig vom GOT-Satz?"), selbstbeteiligung=(0, P, "ohne, 20 % oder 40 % wählbar"),
     wartezeit=(30, P, "30 Tage, Unfall 7 Tage"), eintrittsalter=(999, P, "keine Altersgrenze"),
     erbkrankheiten=(True, P, "besondere OPs nach 1 Jahr?"), keine_sonderwartezeit=(False, P, "1 Jahr für besondere Operationen"),
     keine_rasseausschluesse=(True, P, None), keine_altersminderung=(True, P, "Beitrag +5 % p. a. ab 6 Jahren, keine Leistungskürzung"),
     chronisch=(False, P, NG), freie_tierarztwahl=(True, P, None), direktabrechnung=(False, P, NG),
     kein_kuendigungsrecht_schaden=(False, P, NG), lebenslang=(False, P, NG),
     transparenz_uebersicht=(True, P, None),
    )

TARIFE = []
for tier, name in (("hund", "Hundekrankenversicherung"), ("katze", "Katzenkrankenversicherung")):
    for st, tn, sf in (("komfort", "Komfort", "basis"), ("premium", "Premium", "komfort"), ("premiumplus", "Premium plus", "premium")):
        TARIFE.append(T(id=f"hansemerkur-{tier}kranken-{st}", gesellschaft="hansemerkur-allgemeine", anbieter="HanseMerkur", produkt=name, tarif=tn, stufe=sf, quelle=HMV_SRC[tier], k=hmv(st)))
for st, tn, sf in (("basis", "Basis", "basis"), ("smart", "Smart", "komfort"), ("komfort", "Komfort", "komfort"), ("premium", "Premium", "premium")):
    TARIFE.append(T(id=f"allianz-hundekranken-{st}", gesellschaft="allianz-versicherung", anbieter="Allianz", produkt="Hunde-Krankenversicherung Vollschutz", tarif=tn, stufe=sf, quelle=ALV_SRC, k=alv(st)))
TARIFE.append(T(id="uelzener-katzenkranken", gesellschaft="uelzener-allgemeine-versicherung", anbieter="Uelzener", produkt="OP- und Krankenversicherung für Katzen", tarif="OP + KV", stufe="komfort", quelle=UEV_SRC, k=uev()))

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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-tierkranken.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "tierkranken"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "tierkranken", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-tierkranken.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
