# Erfassung der ambulanten Krankenzusatz-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Quote in %, Beträge in €, Wartezeit in Monaten.
# Erwachsenentarif ohne Zusatzbausteine.
# Erzeugt daten/avb/tarife-ambulant.json.
import json, sys, os
O = None
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    kat = json.load(open(os.path.join(root, "daten/avb/kriterien-ambulant.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

U = 999999999

UNI_SRC = dict(url="https://www.universa.de/site/assets/files/133630/bedingungen-private_zusatzversicherung-ambulant-uni_med_a.pdf",
               dokument="uniVersa Krankenversicherung a.G., Tarif uni-med|A KVB-066 (07.15) mit MB/KK 2009 und TB/KK (KVB-085 05.25)", stand="2025-05", abgerufen="2026-12-16")
def uni(st):
    P = "uni-med|A Ziff."
    i = ["Komfort", "Premium", "Exklusiv"].index(st)
    return basis(
     heilpraktiker=(True, P + " II.1.2", None),
     osteopathie=(True, P + " II.1.1.1", "mit Privatrezept und Qualitätsnachweis"),
     sehhilfen=(True, P + " II.3.2", None),
     lasik=(True, P + " II.4.2", "ab 3. Versicherungsjahr, einmal je Auge"),
     vorsorge=(True, P + " II.2.1 a", None),
     impfungen=(True, P + " II.2.1 b", "gemeinsamer Höchstbetrag mit Vorsorge"),
     hoergeraete=(False, None, NG),
     zuzahlungen=(False, None, NG),
     auslandsreise=(False, None, "keine eigene Reisekrankenversicherung"),
     heilpraktiker_betrag=([300, 600, 900][i], P + " II.1.2", "%s € in zwei Kalenderjahren" % ["600", "1.200", "1.800"][i]),
     heilpraktiker_quote=([50, 70, 90][i], P + " II.1.2", None),
     sehhilfe_betrag=([200, 250, 300][i], P + " II.3.2", "100 %"),
     lasik_betrag=([500, 1000, 1500][i], P + " II.4.2", "nach dem 4. Versicherungsjahr; vorher die Hälfte"),
     vorsorge_betrag=([62, 125, 187][i], P + " II.2.2", "%s € in zwei Jahren inkl. Impfungen" % ["125", "250", "375"][i]),
     wartezeit=(3, "TB/KK § 3 Abs. 2", "allgemeine Wartezeit, entfällt bei Unfall"),
     ohne_gkv_vorleistung=(True, P + " II.2.1", "Vorsorge nach GKV-Vorleistung, sonst keine Vorleistung nötig"),
     keine_sonderausschluesse=(False, P + " II.1.1.3", "Psychotherapie und zahlreiche Mittel ausgeschlossen"),
     kuendigungsverzicht=(True, "TB/KK § 14 Abs. 2.1", "frühestens zum Ende der Vertragsdauer?"),
     altersrueckstellungen=(True, "TB/KK § 8 Abs. 2", None),
     beitragsrueckerstattung=(True, "TB/KK § 4 Abs. 9", "erfolgsabhängig"),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK und TB/KK"), transparenz_uebersicht=(False, None, "keine Übersicht"))

WGV_SRC = dict(url="https://www.wgv.de/docs/vertragsunterlagen/krankenzusatz.pdf",
               dokument="WGV-Versicherung AG, Vertragsunterlagen Krankenzusatzversicherung 4000-4502.0626 (AVB/Kranken 2019), ambulante Tarifbeschreibung", stand="2026-06", abgerufen="2026-12-16")
def wgv():
    P = "Tarif ambulant Ziff."
    return basis(
     heilpraktiker=(True, P + " 2.4", "Heilpraktiker und Ärzte mit Zusatzbezeichnung"),
     osteopathie=(False, None, NG),
     sehhilfen=(True, P + " 2.3.1", None),
     lasik=(True, P + " 2.3.2", "einmalig nach 24 Monaten"),
     vorsorge=(True, P + " 2.5", None),
     impfungen=(True, P + " 2.5", "inkl. Malariaprophylaxe"),
     hoergeraete=(True, P + " 2.2", "90 %, max. 1.000 € je Jahr, nach GKV-Vorleistung"),
     zuzahlungen=(True, P + " 2.1", "100 % der Zuzahlungen nach § 61 SGB V"),
     auslandsreise=(False, "AVB 1.4", "nur Europa/Mittelmeer und Aufenthalte bis 2 Monate"),
     heilpraktiker_betrag=(1000, P + " 2.4", "je Versicherungsjahr"),
     heilpraktiker_quote=(90, P + " 2.4", "der Restkosten nach GKV"),
     sehhilfe_betrag=(400, P + " 2.3.1", "100 %"),
     lasik_betrag=(1500, P + " 2.3.2", "beide Augen"),
     vorsorge_betrag=(500, P + " 2.5", "gemeinsam mit Impfungen"),
     wartezeit=(3, "AVB 3.2", "Laser 24 Monate"),
     ohne_gkv_vorleistung=(False, P + " 2", "überwiegend nach GKV-Vorleistung"),
     keine_sonderausschluesse=(True, "AVB 5.1", "übliche Ausschlüsse"),
     kuendigungsverzicht=(True, "AVB 14.1", None),
     altersrueckstellungen=(False, "AVB 8.2.1", "Schadenversicherung"),
     beitragsrueckerstattung=(False, None, NG),
     online_einreichung=(False, P + " 3", "Originalrechnungen"),
     transparenz_ein_werk=(True, None, "Vertragsunterlagen in einem Heft"), transparenz_uebersicht=(False, None, "keine Übersicht"))


ARAG_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-kv-zusatz.pdf",
                dokument="ARAG Krankenversicherungs-AG, Bedingungsheft Kranken-Zusatzversicherung Unisex A842 04.2026, Tarif 483 (Ergänzungstarif für GKV-Versicherte, MB/KK 2009, TB/KK 2013)", stand="2026-04", abgerufen="2026-12-16")
def arag():
    P = "Tarif 483 Ziff."
    return basis(
     heilpraktiker=(True, P + " 3", "Heilpraktiker und Ärzte für Naturheilverfahren"),
     osteopathie=(False, None, NG),
     sehhilfen=(True, P + " 2", None),
     lasik=(True, P + " 2", "einmalig nach 36 Monaten"),
     vorsorge=(False, None, NG),
     impfungen=(False, None, NG),
     hoergeraete=(False, None, NG),
     zuzahlungen=(True, P + " 1", "100 % der GKV-Zuzahlungen"),
     auslandsreise=(True, P + " 5", "Reisen bis 56 Tage, Rücktransport"),
     heilpraktiker_betrag=(1250, P + " 3", "2.500 € Rechnungsbetrag in zwei Kalenderjahren"),
     heilpraktiker_quote=(90, P + " 3", None),
     sehhilfe_betrag=(330, P + " 2", "330 € je 36 Monate"),
     lasik_betrag=(1000, P + " 2", None),
     vorsorge_betrag=(0, None, "keine Vorsorgeleistung"),
     wartezeit=(3, "AVB § 3 Teil I", "allgemeine Wartezeit; entfällt bei Auslandsreisen und Unfall"),
     ohne_gkv_vorleistung=(False, P + " A Allgemeines", "GKV zuerst in Anspruch nehmen"),
     keine_sonderausschluesse=(True, "AVB § 5", "übliche Ausschlüsse"),
     kuendigungsverzicht=(False, "AVB § 13 Teil II", "Kündigung nach 24 Monaten möglich"),
     altersrueckstellungen=(True, "AVB § 8a", "kein Hinweis auf Schadenversicherung im Tarif?"),
     beitragsrueckerstattung=(True, P + " 6", "Pauschalerstattung 50 € bei Leistungsfreiheit"),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Sammelheft mit über 20 Tarifen"), transparenz_uebersicht=(False, None, "keine Übersicht"))

HUK_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_ambulanterzusatz_tarifazplus.pdf",
               dokument="HUK-COBURG-Krankenversicherung AG, Krankheitskostenteilversicherung Teil III: Ambulanter Zusatzschutz Tarif AZplus, AP00342U 07.2026", stand="2026-07", abgerufen="2026-12-16")
def huk():
    P = "AZplus Ziff."
    return basis(
     heilpraktiker=(True, P + " 2.4", "inkl. Naturheilverfahren nach Hufeland"),
     osteopathie=(True, P + " 2.4", "im Heilpraktiker-Budget"),
     sehhilfen=(True, P + " 2.3", "100 € je Jahr, wachsend bis 1.000 €"),
     lasik=(True, P + " 2.3 b", "aus dem Sehhilfen-Topf, doppelter Betrag"),
     vorsorge=(False, None, NG),
     impfungen=(True, P + " 2.7", "inkl. Reiseimpfungen, max. 100 € je Jahr"),
     hoergeraete=(False, P + " 2.6", "nur Zuzahlungen"),
     zuzahlungen=(True, P + " 2.6", "100 %, max. 500 € je Jahr"),
     auslandsreise=(True, P + " 2.8", "weltweit bis 42 Tage je Reise"),
     heilpraktiker_betrag=(800, P + " 2.4", "je Jahr"),
     heilpraktiker_quote=(80, P + " 2.4", None),
     sehhilfe_betrag=(200, P + " 2.3", "100 € je Jahr, nach leistungsfreien Jahren bis 1.000 €"),
     lasik_betrag=(2000, P + " 2.3", "Endstufe nach 9 leistungsfreien Jahren, Start 200 €"),
     vorsorge_betrag=(0, None, NG),
     wartezeit=(3, P + " 3", "entfällt bei Unfall und Auslandsreise"),
     ohne_gkv_vorleistung=(True, P + " 2.1", "GKV-Leistung wird angerechnet, Zuzahlungen nur mit GKV?"),
     keine_sonderausschluesse=(False, P + " 2.4", "Psychotherapie beim Heilpraktiker ausgeschlossen"),
     kuendigungsverzicht=(O, None, "nicht im Tarifteil?"),
     altersrueckstellungen=(False, P + " 5", "Schadenversicherung"),
     beitragsrueckerstattung=(False, None, NG),
     online_einreichung=(True, P + " 4.1", "Leistungsscheck, Einreichung über huk.de"),
     transparenz_ein_werk=(False, None, "Teil III plus Teil I/II"), transparenz_uebersicht=(True, None, "Tabelle Sehhilfen/LASIK"))

MV_SRC = dict(url="https://direkt.muenchener-verein.de/Ambulant_T172_20260717_Bedingungen_MuenchenerVerein_PKV-Zusatz_DeutscheAmbulantV.pdf",
              dokument="Münchener Verein Krankenversicherung a.G., Deutsche AmbulantVersicherung: Tarifbedingungen 172 (06/2015), Informationsblatt Tarife 172/173/177/178, AVB/KK 2013 (06/2024)", stand="2026-06", abgerufen="2026-12-16")
def mv():
    I = "Informationsblatt"
    return basis(
     heilpraktiker=(True, I + " Tarif 178", "Naturheilkunde durch Ärzte und Heilpraktiker"),
     osteopathie=(False, None, NG + "?"),
     sehhilfen=(True, I + " Tarif 173", "anfangs 240 € im 1. Jahr"),
     lasik=(True, I + " Tarif 173", "erneut nach 5 Jahren"),
     vorsorge=(True, "Tarif 172 B.2", None),
     impfungen=(True, "Tarif 172 B.1", "inkl. Malariaprophylaxe"),
     hoergeraete=(True, I + " Tarif 173", "Hilfsmittel nach GKV-Vorleistung bis 800 € je 2 Jahre"),
     zuzahlungen=(False, "Tarif 172 B.3", "nicht erstattungsfähig"),
     auslandsreise=(True, "AVB § 1 Teil II Abs. 1", "weltweit in den ersten 6 Monaten"),
     heilpraktiker_betrag=(1000, I + " Tarif 178", "je Jahr"),
     heilpraktiker_quote=(85, I + " Tarif 178", None),
     sehhilfe_betrag=(400, I + " Tarif 173", "100 % je 2 Jahre"),
     lasik_betrag=(1600, I + " Tarif 173", "800 € je Auge"),
     vorsorge_betrag=(500, "Tarif 172 B.2", "1.000 € je 2 Jahre, inkl. Impfungen"),
     wartezeit=(3, "AVB § 3 Teil I", "Tarif 172 ohne Wartezeit"),
     ohne_gkv_vorleistung=(False, I, "Hilfsmittel und Prävention nach GKV-Vorleistung"),
     keine_sonderausschluesse=(True, "AVB § 5", "übliche Ausschlüsse"),
     kuendigungsverzicht=(True, "AVB § 14 Teil II", None),
     altersrueckstellungen=(True, "AVB § 8a", None),
     beitragsrueckerstattung=(True, "AVB § 8 Teil II Nr. 3", "erfolgsabhängige Barausschüttung"),
     online_einreichung=(False, "AVB § 6 Teil II Nr. 1", "Belege in Urschrift"),
     transparenz_ein_werk=(True, None, "alle Unterlagen in einem Heft"), transparenz_uebersicht=(True, None, "Informationsblatt"))

BAR_SRC = dict(url="https://media.barmenia.de/media/global_media/dokumente/dokumentencenter/bk/bedingungen_2/K5286.pdf",
               dokument="Barmenia Krankenversicherung AG, Tarif Mehr Gesundheit 500 D (G500D), K 5286 0525 DT, Stand 01.08.2023", stand="2023-08", abgerufen="2026-12-16")
def bar():
    P = "Mehr Gesundheit 500"
    return basis(
     heilpraktiker=(True, P + " B1", "Naturheilverfahren und Heilpraktiker"),
     osteopathie=(True, P + " Anhang 1", "als Naturheilverfahren"),
     sehhilfen=(False, P + " B2", "Hilfsmittel außer Sehhilfen"),
     lasik=(False, None, NG),
     vorsorge=(True, P + " B4", "Check-ups, Krebs- und Demenzvorsorge"),
     impfungen=(True, P + " B6", "inkl. Reiseimpfungen"),
     hoergeraete=(True, P + " B2", "100 % als Hilfsmittel"),
     zuzahlungen=(True, P + " B5", "100 %"),
     auslandsreise=(False, None, NG),
     heilpraktiker_betrag=(500, P + " B", "gemeinsamer Jahreshöchstbetrag aller Leistungen"),
     heilpraktiker_quote=(80, P + " B1", None),
     sehhilfe_betrag=(0, P + " B2", "nicht versichert"),
     lasik_betrag=(0, None, NG),
     vorsorge_betrag=(500, P + " B4", "im gemeinsamen Jahreshöchstbetrag"),
     wartezeit=(3, P + " D1", "nur Naturheilverfahren und Arzneimittel, sonst keine"),
     ohne_gkv_vorleistung=(True, P + " B", "Leistung auch, wenn die GKV nicht zahlt"),
     keine_sonderausschluesse=(True, P + " B3", "übliche Ausschlüsse"),
     kuendigungsverzicht=(False, P + " D2", "kein Verzicht genannt"),
     altersrueckstellungen=(False, None, "nicht genannt, Beitrag nach Eintrittsalter?"),
     beitragsrueckerstattung=(False, None, NG),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(True, None, "Tarif auf 5 Seiten"), transparenz_uebersicht=(True, None, "Kurzübersicht S. 1"))

BAR2_SRC = dict(url="https://media.barmenia.de/media/global_media/dokumente/dokumentencenter/bk/bedingungen_2/K5288.pdf",
                dokument="Barmenia Krankenversicherung AG, Tarif Mehr Gesundheit 2.000 D (G2000D), K 5288 0525 DT, Stand 01.08.2023", stand="2023-08", abgerufen="2026-12-16")
def bar2():
    k = bar()
    P = "Mehr Gesundheit 2.000"
    k.update(
     heilpraktiker_betrag=(2000, P + " S. 3", "gemeinsamer Jahreshöchstbetrag aller Leistungen"),
     vorsorge_betrag=(2000, P + " Ziff. 4", "im gemeinsamen Jahreshöchstbetrag"))
    return k


CONTA_SRC = dict(url="https://www.continentale.de/documents/39054/16670191/continentale-kv-avb-zusatzversicherte-versicherungsbedingungen-2106.pdf/33481af8-ae36-c93f-1793-e8a73ddad364",
               dokument="Continentale Krankenversicherung a.G., Musterbedingungen und Tarife für Zusatzversicherte, Tarif CEK-PLUS-U (Teil II)", stand="2026-11", abgerufen="2026-12-16")
def conta():
    P = "CEK-PLUS-U"
    return basis(
     heilpraktiker=(True, P + " B I 1", "Naturheilverfahren nach GebüH-Mindestsätzen und Leistungsverzeichnis"),
     osteopathie=(O, None, "nur soweit im Leistungsverzeichnis Naturheilverfahren?"),
     sehhilfen=(True, P + " B I 5", "150 € nach GKV-Leistung, sonst 80 % bis 200 € je Kalenderjahr"),
     lasik=(False, None, NG),
     vorsorge=(True, P + " B I 8", "80 % laut Verzeichnis"),
     impfungen=(False, None, NG),
     hoergeraete=(False, P + " B I 4", "nur gesetzliche Zuzahlung zu Hilfsmitteln"),
     zuzahlungen=(True, P + " B I 2-7 / B II", "Arznei, Heil-, Hilfsmittel, Fahrkosten, Krankenhaus 100 %"),
     auslandsreise=(True, P + " B III", "42 Tage je Reise, Rücktransport"),
     heilpraktiker_betrag=(999999999, P + " B I 1", "keine Jahresgrenze; nur Mindestsätze GebüH bzw. Höchsterstattungsbeträge, Arzneimittel 150 €"),
     heilpraktiker_quote=(80, P + " B I 1", "100 % abzüglich GKV, ohne GKV-Leistung 80 %"),
     sehhilfe_betrag=(400, P + " B I 5", "bis 200 € je Kalenderjahr, umgerechnet auf 2 Jahre"),
     lasik_betrag=(0, None, NG),
     vorsorge_betrag=(150, P + " B I 8", None),
     wartezeit=(3, "MB/KK § 3 / " + P + " A 5", "allgemeine Wartezeit; entfällt bei Unfall und Auslandsschutz"),
     ohne_gkv_vorleistung=(True, P + " B I 1/5", "80 % ohne GKV-Leistung"),
     keine_sonderausschluesse=(True, P, "übliche Ausschlüsse; Ausland ohne Psychotherapie"),
     kuendigungsverzicht=(True, P + " A 1 i", "Verzicht auf ordentliches Kündigungsrecht"),
     altersrueckstellungen=(True, P + " C 1", "Beitrag nach Eintrittsalter (§ 8a MB/KK)?"),
     beitragsrueckerstattung=(True, P + " B", "Pauschalleistung 3/12 bis 6/12 Beitrag bei Leistungsfreiheit"),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(True, None, "MB/KK und Tarif in einem Heft"), transparenz_uebersicht=(False, None, "keine Übersicht"))

TARIFE = [
 T(id="universa-ambulant-uni-med-a-komfort", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-med|A", tarif="uni-med|A Komfort", stufe="basis", quelle=UNI_SRC, k=uni("Komfort")),
 T(id="universa-ambulant-uni-med-a-premium", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-med|A", tarif="uni-med|A Premium", stufe="komfort", quelle=UNI_SRC, k=uni("Premium")),
 T(id="universa-ambulant-uni-med-a-exklusiv", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-med|A", tarif="uni-med|A Exklusiv", stufe="premium", quelle=UNI_SRC, k=uni("Exklusiv")),
 T(id="wgv-ambulant", gesellschaft="wgv-versicherung", anbieter="WGV", produkt="Krankenzusatzversicherung", tarif="Ambulant", stufe="premium", quelle=WGV_SRC, k=wgv()),
 T(id="arag-ambulant-483", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Ergänzungstarif für GKV-Versicherte", tarif="Tarif 483", stufe="premium", quelle=ARAG_SRC, k=arag()),
 T(id="huk-ambulant-azplus", gesellschaft="huk-coburg-kranken", anbieter="HUK-COBURG", produkt="Ambulanter Zusatzschutz", tarif="AZplus", stufe="komfort", quelle=HUK_SRC, k=huk()),
 T(id="muenchener-verein-ambulant-172-173-178", gesellschaft="munchener-verein-krankenversicherung", anbieter="Münchener Verein", produkt="Deutsche AmbulantVersicherung", tarif="172 + 173 + 178", stufe="premium", quelle=MV_SRC, k=mv()),
 T(id="barmenia-ambulant-mehr-gesundheit-500", gesellschaft="barmenia-kv-ag", anbieter="Barmenia", produkt="Mehr Gesundheit", tarif="Mehr Gesundheit 500", stufe="basis", quelle=BAR_SRC, k=bar()),
 T(id="barmenia-ambulant-mehr-gesundheit-2000", gesellschaft="barmenia-kv-ag", anbieter="Barmenia", produkt="Mehr Gesundheit", tarif="Mehr Gesundheit 2.000", stufe="komfort", quelle=BAR2_SRC, k=bar2()),
 T(id="continentale-ambulant-cek-plus", gesellschaft="continentale-kranken", anbieter="Continentale", produkt="Ergänzungstarif CEK-PLUS", tarif="CEK-PLUS-U", stufe="komfort", quelle=CONTA_SRC, k=conta()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-ambulant.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "ambulant"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "ambulant", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-ambulant.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
