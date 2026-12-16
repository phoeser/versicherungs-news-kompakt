# Erfassung der Risikoleben-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Summen in €, Alter/Laufzeit in Jahren, Karenz in Monaten. Konstante Summe, ohne Zusatzbausteine.
# Zubuchbare Bausteine (gegen Mehrbeitrag) = False. Erzeugt daten/avb/tarife-risikoleben.json.
import json, sys, os
O = None
def T(**k): return k
NA = (O, None, "nicht angegeben")

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    ids = ['vorgezogene_leistung', 'nachversicherung_ereignis', 'nachversicherung_ohne_anlass', 'verlaengerung_ohne_gp', 'umtausch', 'sofortschutz', 'weltweit', 'summe_fallend_waehlbar', 'verbundene_leben', 'hoechstsumme', 'eintrittsalter', 'endalter', 'nachversicherung_summe', 'laufzeit_max', 'suizid_karenz', 'krieg_passiv', 'terror', 'ruecktritt_frist', 'keine_gefahrerhoehung', 'beitragsstundung', 'verzicht_163', 'raucher_umstellung', 'auszahlung_schnell', 'beitragsdynamik', 'kinder_option']
    k = {i: NA for i in ids}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k


COS_SRC = dict(url="https://www.cosmosdirekt.de/risikolebensversicherung/risikolebensversicherung-vergleich/",
               dokument="CosmosDirekt Risikolebensversicherung Basis/Comfort/Premium: Tarifvergleich cosmosdirekt.de (Bedingungen LA 804 A 04.26)", stand="2026-11", abgerufen="2026-12-16")
def cos(st):
    b = st == "basis"; pr = st == "premium"; P = "Tarifvergleich"
    return basis(
     vorgezogene_leistung=(True, P, "Premium +10 % der Summe" if pr else None),
     nachversicherung_ereignis=(True, P, "max. 20 % je Ereignis (5.000–50.000 €)" if b else "bis 100 %, gesamt max. 500.000 €"),
     nachversicherung_summe=(50000 if b else 500000, P, None if b else "Gesamtgrenze 500.000 €?"),
     nachversicherung_ohne_anlass=(not b, P, None if b else "einmalig in den ersten 5 Jahren"),
     verlaengerung_ohne_gp=(not b, P, None if b else "bis 15 Jahre, Endalter max. 75"),
     sofortschutz=(True, P, "vorläufiger Schutz bis 200.000 €"),
     weltweit=(True, P, None),
     hoechstsumme=(8000000, P, "Anbieterangabe, nicht stufenspezifisch?"),
     endalter=(75, P, None), laufzeit_max=(45, P, None),
     suizid_karenz=(36, P, "Schutz ab dem 4. Versicherungsjahr"),
     beitragsstundung=(True, P, "zinslos bis 12 Monate, anlassbezogen"),
     kinder_option=(not b, P, None if b else "Kinder-Bonus +20 %, max. 50.000 €"),
     transparenz_uebersicht=(True, None, "Tarifvergleich Basis/Comfort/Premium"))

AZ_SRC = dict(url="https://www.allianz.de/vorsorge/risikolebensversicherung/vergleich/",
              dokument="Allianz RisikoLebensversicherung Basis (L0) / Plus (LC0): Tarifvergleich allianz.de", stand="2026-07", abgerufen="2026-12-16")
def az(p):
    P = "Tarifvergleich"
    return basis(
     vorgezogene_leistung=(True, P, None),
     nachversicherung_ereignis=(False, P, "nur gegen Aufpreis"),
     nachversicherung_ohne_anlass=(False, P, "nur gegen Aufpreis"),
     verlaengerung_ohne_gp=(p, P, "bis 15 Jahre, bis 3 Jahre vor Ende" if p else None),
     umtausch=(p, P, "Umwandlung in Altersvorsorge ohne GP in den ersten 10 Jahren, bis 60" if p else None),
     summe_fallend_waehlbar=(True, P, "über Beratung vor Ort"),
     verbundene_leben=(True, P, "über Beratung vor Ort"),
     beitragsstundung=(True, P, "zinslos bis 12 Monate, mehrfach"),
     beitragsdynamik=(False, P, "nur gegen Aufpreis"),
     auszahlung_schnell=(True, P, "Sofortauszahlung 10 %, max. 15.000 € als Vorschuss"),
     kinder_option=(p, P, "Kinder-Bonus" if p else None),
     transparenz_uebersicht=(True, None, "Tarifvergleich Basis/Plus"))
HUK_SRC = dict(url="https://static.c.huk.de/content/dam/hukde/dokumente/produkte/allgemeine_versicherungsbedingungen_risikolebensversicherung.pdf",
               dokument="HUK-COBURG Allgemeine Versicherungsbedingungen Risikolebensversicherung RLV 2024.01 (AL7119), Produktlinien Classic/Premium/Premium Plus", stand="2024-01", abgerufen="2026-12-16")
def huk(st):
    c = st == "classic"; pp = st == "premiumplus"; P = "AVB RLV 2024.01"
    return basis(
     vorgezogene_leistung=(not c, P + " § 8", None if c else "Lebenserwartung unter 12 Monaten"),
     nachversicherung_ereignis=(True, P + " § 14", "nur Geburt, Adoption, Immobilie" if c else "13 Ereignisse u. a. Heirat, Selbstständigkeit, Gehaltssprung; bis Alter 49"),
     nachversicherung_summe=(100000, P + " § 14", "nicht über ursprüngliche Summe, max. 100.000 €?"),
     nachversicherung_ohne_anlass=(not c, P + " § 14", None if c else "einmalig, Vertrag max. 5 Jahre alt, unter 35, max. 25.000 €"),
     verlaengerung_ohne_gp=(not c, P + " § 13", None if c else "einmalig bis 15 Jahre, Ende spätestens mit 85"),
     umtausch=(False, P, "im Bedingungswerk nicht geregelt"),
     sofortschutz=(False, P + " § 3", "kein vorläufiger Schutz geregelt"),
     weltweit=(True, P + " § 1", None),
     summe_fallend_waehlbar=(True, P + " § 15", "Tarif RLVF mit Tilgungsplan"),
     verbundene_leben=(True, P + " § 1", "Tarif RLVV"),
     endalter=(85, P + " § 13", "Ende spätestens im Jahr des 85. Geburtstags"),
     laufzeit_max=(50, P + " § 13", None),
     suizid_karenz=(36, P + " § 5", None),
     krieg_passiv=(True, P + " § 4", "passive Betroffenheit im Ausland versichert"),
     terror=(False, P, "im Bedingungswerk nicht geregelt"),
     ruecktritt_frist=(5, P + " § 6", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(True, P + " § 23", "Verzicht auf Rechte bei Gefahrerhöhung"),
     beitragsstundung=(not c, P + " § 18", None if c else "bis 24 Monate, zinslos, mehrfach"),
     verzicht_163=(False, P + " § 29", "Beitragsanpassung nach § 163 VVG möglich"),
     raucher_umstellung=(not c, P + " § 24", None if c else "nach 12 Monaten rauchfrei"),
     auszahlung_schnell=(False, P + " § 7", "keine Frist zugesagt"),
     kinder_option=(True, P + " § 11/14", "Kinder-Bonus 20 % nur Premium Plus" if pp else "Nachversicherung bei Geburt/Adoption"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk für alle Produktlinien"),
     transparenz_uebersicht=(False, None, "keine tabellarische Übersicht im Bedingungswerk"))

RUV_SRC = dict(url="https://www.ruv.de/risikolebensversicherung",
               dokument="R+V Risikolebensversicherung classic/comfort/premium: Produktseite ruv.de (Bedingungen PLG0426)", stand="2026-04", abgerufen="2026-12-16")
def ruv(st):
    c = st == "classic"; pr = st == "premium"; P = "Produktseite"
    return basis(
     nachversicherung_ereignis=(True, P, "Heirat, Geburt, Berufsstart, ohne neue Risikoprüfung?"),
     verlaengerung_ohne_gp=(not c, P, None if c else "einmal bis 15 Jahre, bis 3 Jahre vor Ende"),
     summe_fallend_waehlbar=(True, P, None),
     kinder_option=(not c, P, None if c else "Kinder-Bonus 25.000 € bei Tod binnen 6 Monaten nach Geburt"),
     auszahlung_schnell=(O, None, "nur „schnelle Auszahlung“ ohne Frist"),
     transparenz_uebersicht=(True, None, "Tarifvergleich classic/comfort/premium"))
UNI_SRC = dict(url="https://www.universa.de/site/assets/files/112013/lvb-010.pdf",
               dokument="uniVersa Tarifbedingungen Risikoversicherung Nichtraucher Tarif 7280 – uniRISK (LVB-010 01.22) mit ALB und Besonderen Bedingungen", stand="2022-01", abgerufen="2026-12-16")
def uni():
    P = "LVB-010"
    return basis(
     vorgezogene_leistung=(False, P, "im Bedingungswerk nicht geregelt"),
     nachversicherung_ereignis=(True, P + " NVG §§ 2, 4", "Heirat, Geburt, Selbstständigkeit, Immobilie u. a.; bis Alter 48"),
     nachversicherung_summe=(25000, P + " NVG § 4", "max. 100 % der Ursprungssumme, in 5 Jahren max. 35.000 €"),
     nachversicherung_ohne_anlass=(True, P + " NVG", "alle fünf Jahre zum Jahrestag?"),
     verlaengerung_ohne_gp=(True, P + " Tarif § 10", "einmal in den ersten 10 Jahren, Endalter 70, Gesamtdauer 35 Jahre"),
     umtausch=(False, P, "nur Umtausch in Risikoversicherung"),
     sofortschutz=(True, P + " vorl. Schutz", "bis 100.000 €"),
     weltweit=(True, P + " ALB § 7", "keine räumliche Begrenzung"),
     summe_fallend_waehlbar=(False, P, "im Bedingungswerk nicht geregelt"),
     verbundene_leben=(False, P, "im Bedingungswerk nicht geregelt"),
     endalter=(70, P + " Tarif § 10", "Endalter bei Verlängerung?"),
     laufzeit_max=(35, P + " Tarif § 10", None),
     suizid_karenz=(36, P + " ALB § 8", None),
     krieg_passiv=(True, P + " ALB § 7", "passiv außerhalb Deutschlands versichert"),
     terror=(False, P + " ALB § 7", "ABC-Einsatz nur Rückkaufswert; Terror nicht gesondert geregelt"),
     ruecktritt_frist=(5, P + " ALB § 6", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(False, P + " Tarif §§ 3, 4", "Rauchbeginn anzeigepflichtig, sonst nur ein Drittel der Summe"),
     beitragsstundung=(True, P + " ALB § 3", "einmal bis 24 Monate gegen Stundungszins"),
     verzicht_163=(False, P, "nicht geregelt"),
     raucher_umstellung=(False, P, "nur Umstellung auf Raucherbeitrag geregelt"),
     beitragsdynamik=(True, P + " BB Dynamik", "jährlich ohne Gesundheitsprüfung (Vereinbarung)"),
     kinder_option=(False, P, "nur Geburt als Nachversicherungsanlass"),
     transparenz_ein_werk=(False, None, "ALB, Tarifbedingungen und Besondere Bedingungen getrennt"),
     transparenz_uebersicht=(False, None, "keine tabellarische Übersicht"))
NG = "im Bedingungswerk nicht geregelt"
GOR_SRC = dict(url="https://media.barmenia.de/media/global_media/dokumente/dokumentencenter/bl/bedingungen_3/216810.pdf",
               dokument="Gothaer Risikolebensversicherung AVB 216810 (Stand 16.12.2024), Tarife Basis/Plus/Premium", stand="2024-12", abgerufen="2026-12-16")
def gor(st):
    b, pr = st == "basis", st == "premium"; P = "AVB 216810"
    return basis(
     vorgezogene_leistung=(not b, P + " Teil A § 3 II", None if b else "Lebenserwartung unter 12 Monaten"),
     nachversicherung_ereignis=(not b, P + " § 3 III", None if b else "Heirat, Kind, Immobilie, Einkommenssprung u. a."),
     nachversicherung_summe=(0 if b else (60000 if pr else 30000), P + " § 3 III", None),
     nachversicherung_ohne_anlass=(not b, P + " § 3 III", None if b else "einmalig nach 5 Jahren, max. 30.000 €"),
     verlaengerung_ohne_gp=(pr, P + " § 3 V", "bis 15 Jahre, Endalter 70, Gesamtlaufzeit 50" if pr else None),
     umtausch=(True, P + " § 3 VI", "in Altersvorsorge bis Ende 10. Jahr, unter 67"),
     sofortschutz=(False, P, NG), weltweit=(True, P + " § 4", "keine räumliche Begrenzung?"),
     summe_fallend_waehlbar=(True, P + " § 2", "eigener Tarif"), verbundene_leben=(True, P + " § 3 I", "Zwei-Personen-Tarif"),
     laufzeit_max=(50, P + " § 3 V", "Gesamtlaufzeit mit Verlängerung?"),
     suizid_karenz=(36 if b else 24, P + " § 4 I", None),
     krieg_passiv=(True, P + " § 4 I", "Ausland ohne aktive Beteiligung"),
     terror=(True, P + " § 4 I", "Ausschluss nur bei ABC-Einsatz mit Massenwirkung (Treuhänder)?"),
     ruecktritt_frist=(5, P + " § 5 V", "10 Jahre bei Vorsatz/Arglist"),
     keine_gefahrerhoehung=(not b, P + " § 6 II/§ 7", "Basis: Raucherwechsel anzeigepflichtig" if b else "Verzicht auf Meldepflicht nach § 23 VVG"),
     beitragsstundung=(True, P + " Teil A § 7 VII", "bis 12 Monate gegen Zinsen"),
     verzicht_163=(False, P, NG),
     raucher_umstellung=(False, P + " § 6 I", "nur Nachfragerecht des Versicherers geregelt"),
     auszahlung_schnell=(False, P, "keine Frist"),
     beitragsdynamik=(True, P + " Teil B § 4", "bis 67, max. 250 % der Anfangssumme"),
     kinder_option=(False, P, "nur Familienbonus bei Antrag; Geburt als Nachversicherungsanlass"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk Teil A/B für alle Tarife"), transparenz_uebersicht=(False, None, "keine Übersicht"))

WUER_SRC = dict(url="https://www.wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/altersvorsorge_und_bu/Risiko_Kompakt_Premium.pdf", dokument="Württembergische Risikoversicherung Kompakt/Premium – Allgemeine Bedingungen (LN019 – 21959)", stand="2025-01", abgerufen="2026-12-16")

def wuer(p):
    P = "Bed. LN019"
    return basis(
     vorgezogene_leistung=(p, P + " § 1 Abs. 3", "nur Premium" if p else None),
     nachversicherung_ereignis=(True, P + " § 15", "bis Alter 50"),
     nachversicherung_summe=(50000, P + " § 15", "je Ereignis max. 50.000 € bzw. 100 %, insgesamt 250.000 €"),
     nachversicherung_ohne_anlass=(False, P, NG),
     verlaengerung_ohne_gp=(p, P + " § 16", "bis 15 Jahre, Gesamtlaufzeit 45, Endalter 70" if p else None),
     umtausch=(p, P + " § 17", "Umtausch in Rentenversicherung" if p else None),
     sofortschutz=(False, P, NG), weltweit=(False, P, NG),
     summe_fallend_waehlbar=(False, P, NG), verbundene_leben=(True, P + " § 1 Abs. 2", "Partnerbaustein"),
     laufzeit_max=(45, P + " § 16", None), endalter=(70, P + " § 16", None),
     suizid_karenz=(36, P + " § 24", None),
     krieg_passiv=(True, P + " § 23", None),
     terror=(False, P + " § 23", "kein eigener Terror-Einschluss, ABC-Ausschluss?"),
     ruecktritt_frist=(5, P + " § 21", "10 Jahre bei Vorsatz/Arglist?"),
     keine_gefahrerhoehung=(False, P + " § 22", "Rauchbeginn anzeigepflichtig, sonst nur 1/4 der Leistung"),
     beitragsstundung=(False, P, NG), verzicht_163=(False, P, NG),
     raucher_umstellung=(True, P + " § 22 Abs. 8", None),
     auszahlung_schnell=(True, P + " § 5", "Entscheidung binnen 10 Arbeitstagen"),
     beitragsdynamik=(False, P, NG),
     kinder_option=(p, P + " § 1 Abs. 4", "+25.000 € bei Geburt" if p else None),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk für Kompakt und Premium"), transparenz_uebersicht=(False, None, "keine Übersicht"))

TARIFE = [
 T(id="cosmosdirekt-risikoleben-basis", gesellschaft="cosmos-leben", anbieter="CosmosDirekt", produkt="Risikolebensversicherung", tarif="Basis", stufe="basis", quelle=COS_SRC, k=cos("basis")),
 T(id="cosmosdirekt-risikoleben-comfort", gesellschaft="cosmos-leben", anbieter="CosmosDirekt", produkt="Risikolebensversicherung", tarif="Comfort", stufe="komfort", quelle=COS_SRC, k=cos("comfort")),
 T(id="cosmosdirekt-risikoleben-premium", gesellschaft="cosmos-leben", anbieter="CosmosDirekt", produkt="Risikolebensversicherung", tarif="Premium", stufe="premium", quelle=COS_SRC, k=cos("premium")),
 T(id="allianz-risikoleben-basis", gesellschaft="allianz-leben", anbieter="Allianz", produkt="RisikoLebensversicherung", tarif="Basis", stufe="basis", quelle=AZ_SRC, k=az(False)),
 T(id="allianz-risikoleben-plus", gesellschaft="allianz-leben", anbieter="Allianz", produkt="RisikoLebensversicherung", tarif="Plus", stufe="premium", quelle=AZ_SRC, k=az(True)),
 T(id="huk-risikoleben-classic", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Risikolebensversicherung", tarif="Classic", stufe="basis", quelle=HUK_SRC, k=huk("classic")),
 T(id="huk-risikoleben-premium", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Risikolebensversicherung", tarif="Premium", stufe="komfort", quelle=HUK_SRC, k=huk("premium")),
 T(id="huk-risikoleben-premiumplus", gesellschaft="huk-coburg-leben", anbieter="HUK-COBURG", produkt="Risikolebensversicherung", tarif="Premium Plus", stufe="premium", quelle=HUK_SRC, k=huk("premiumplus")),
 T(id="universa-risikoleben-unirisk", gesellschaft="universa-leben", anbieter="uniVersa", produkt="Risikoversicherung", tarif="uniRISK (Tarif 7280)", stufe="premium", quelle=UNI_SRC, k=uni()),
 T(id="gothaer-risikoleben-basis", gesellschaft="gothaer-leben-ag", anbieter="BarmeniaGothaer", produkt="Gothaer Risikolebensversicherung", tarif="Basis", stufe="basis", quelle=GOR_SRC, k=gor("basis")),
 T(id="gothaer-risikoleben-komfort", gesellschaft="gothaer-leben-ag", anbieter="BarmeniaGothaer", produkt="Gothaer Risikolebensversicherung", tarif="Plus", stufe="komfort", quelle=GOR_SRC, k=gor("komfort")),
 T(id="gothaer-risikoleben-premium", gesellschaft="gothaer-leben-ag", anbieter="BarmeniaGothaer", produkt="Gothaer Risikolebensversicherung", tarif="Premium", stufe="premium", quelle=GOR_SRC, k=gor("premium")),
 T(id="wuerttembergische-risikoleben-kompakt", gesellschaft="wurttembergische-leben", anbieter="Württembergische", produkt="Risikoversicherung", tarif="Kompakt", stufe="basis", quelle=WUER_SRC, k=wuer(False)),
 T(id="wuerttembergische-risikoleben-premium", gesellschaft="wurttembergische-leben", anbieter="Württembergische", produkt="Risikoversicherung", tarif="Premium", stufe="premium", quelle=WUER_SRC, k=wuer(True)),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-risikoleben.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "risikoleben"; d["kriterien"] = wandle(t["k"])
    res.append(d)
json.dump({"sparte": "risikoleben", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-risikoleben.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
