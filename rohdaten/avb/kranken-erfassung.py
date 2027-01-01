# Erfassung der Krankenvollversicherungs-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Quote in %, Beträge in €, Wartezeit in Monaten.
# Erwachsenentarif ohne Zusatzbausteine.
# Erzeugt daten/avb/tarife-kranken.json.
import json, sys, os
O = None
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    kat = json.load(open(os.path.join(root, "daten/avb/kriterien-kranken.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

U = 999999999

AZ_SRC = dict(url="https://goa-eportale.allianz.de/B5U/220/B5U220000Z0.pdf.download.pdf",
              dokument="Allianz Private Krankenversicherungs-AG, Versicherungsbedingungen MeinGesundheitsschutz Plus 70, B5U220000Z0 (03) 10.25", stand="2025-10", abgerufen="2026-12-16")
def az():
    P = "B5U220 Ziff."
    ZA = "keine Zahnleistungen im Tarif, eigener Zahntarif nötig?"
    return basis(
     ohne_primaerarzt=(True, P + " 2.1", "freie Arztwahl"),
     ueber_hoechstsatz=(True, P + " 2.1", "auch über GOÄ-Höchstsatz, nicht bei unangemessener Vergütung"),
     heilpraktiker=(True, P + " 2.2", "bis 1.000 € je Jahr inkl. Osteopathie"),
     psychotherapie_unbegrenzt=(True, P + " 2.2", "100 %, keine Sitzungsgrenze"),
     hilfsmittel_offen=(True, P + " 2.6", "offene Aufzählung"),
     zimmer=("einbett", P + " 2.3", "Ein- und Zweibettzimmer"),
     chefarzt=(True, P + " 2.3", "100 %"),
     reha_ahb=(True, P + " 2.2/2.3", "einmal in 36 Monaten"),
     sehhilfen=(True, P + " 2.5", "500 € in 36 Monaten, Augenlaser 1.500 € je Auge"),
     ausland_weltweit=(True, P + " 2.10", "Europa, außereuropäisch 6 Monate"),
     palliativ_hospiz=(True, P + " 2.3", "SAPV und Hospiz 100 %"),
     zahnersatz_quote=(O, None, ZA),
     zahnbehandlung_quote=(O, None, ZA),
     zahnstaffel=(O, None, ZA),
     selbstbehalt=(1500, P + " 2.12", "30 % Selbstbeteiligung, max. 1.500 € je Jahr"),
     ambulant_quote=(100, P + " 2.1", "vor Selbstbeteiligung"),
     wartezeit=(0, P + " 2.16.1", "keine Wartezeiten"),
     keine_sonderausschluesse=(True, P + " 2.13", "Wehrdienstbeschädigung, Übermaß"),
     kur_versichert=(True, P + " 2.2", "bis 1.500 € einmal in 36 Monaten"),
     keine_kuerzung_heilmittel=(False, P + " 2.4", "bis 110 % der Beihilfesätze"),
     beitragsrueckerstattung=(True, P + " 5.4", "10 % des Jahresbeitrags bei Leistungsfreiheit"),
     beitragsentlastung=(True, "Tarif MeineBeitragsentlastung B5U260", "wählbar"),
     optionsrecht=(False, P + " 7", "nur § 204 VVG"),
     direktabrechnung=(False, P + " 2.10", "nur Kostengarantie im Ausland"),
     online_einreichung=(True, P + " 2", "Rechnungs-App"),
     transparenz_ein_werk=(True, None, "Versicherungsbedingungen in einem Werk"), transparenz_uebersicht=(False, None, "keine Übersicht"))


UNI_SRC = dict(url="https://www.universa.de/site/assets/files/114790/bedingungen-private_krankenversicherung-classic.pdf",
               dokument="uniVersa Krankenversicherung a.G., AVB KVB-085 05.25 mit Tarifen uni-A (KVB-045), uni-ST (KVB-047), uni-ZA (KVB-046), je 05.23", stand="2025-05", abgerufen="2026-12-16")
def uni():
    return basis(
     ohne_primaerarzt=(True, "AVB § 4 (2)", "freie Arztwahl"),
     ueber_hoechstsatz=(True, "AVB § 4 (1.2)", "bei begründeten Erschwernissen?"),
     heilpraktiker=(True, "uni-A 1.1", None),
     psychotherapie_unbegrenzt=(True, "uni-A 1.1", "keine Sitzungsgrenze genannt; 8 Monate Wartezeit"),
     hilfsmittel_offen=(True, "uni-A 1.1", "weitere Hilfsmittel mit „z. B.“"),
     zimmer=("einbett", "uni-ST 1.1.1", "Stufe uni-ST 1"),
     chefarzt=(True, "uni-ST 1.1", "Arzthonorare und Wahlleistungen"),
     reha_ahb=(True, "AVB § 5 (1.4)", "AHB, wenn kein gesetzlicher Träger zuständig"),
     sehhilfen=(True, "uni-A 1.1", "inkl. Kontaktlinsen und Augen-OP"),
     ausland_weltweit=(True, "AVB § 1 (4.1)", "Europa; außereuropäisch bis 3 bzw. 36 Monate"),
     palliativ_hospiz=(True, "uni-A 1.1 / AVB § 4 (4.3)", None),
     zahnersatz_quote=(80, "uni-ZA Tabelle 3", "Stufe uni-ZA 100"),
     zahnbehandlung_quote=(100, "uni-ZA Tabelle 3", None),
     zahnstaffel=(3100, "uni-ZA 2.3", "1.550 € Jahr 1, 3.100 € bis Jahr 3, 7.700 € bis Jahr 5; Unfall ohne Grenze"),
     selbstbehalt=(155, "uni-A", "Stufen 155/310/620/1.360 €"),
     ambulant_quote=(100, "uni-A 2.1", None),
     wartezeit=(3, "AVB § 3 (2)", "8 Monate für Zahn, Psychotherapie; Erlass möglich"),
     keine_sonderausschluesse=(True, "AVB § 5 (1)", "übliche Ausschlüsse"),
     kur_versichert=(False, "AVB § 5 (1) d", "nur ambulant im Kurort, Vorsorgekur 500 € in 2 Jahren"),
     keine_kuerzung_heilmittel=(True, "uni-A 1.1", "keine Preisverzeichnis-Höchstsätze genannt?"),
     beitragsrueckerstattung=(True, "AVB § 4 (9)", "erfolgsabhängig"),
     beitragsentlastung=(False, None, NG),
     optionsrecht=(False, "AVB § 2 (4)", "nur bei Beihilfeänderung"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, "AVB § 6 (1.1)", "Originalbelege"),
     transparenz_ein_werk=(True, None, "AVB und Tarife in einem Heft"), transparenz_uebersicht=(False, None, "keine Übersicht"))


MV_SRC = dict(url="https://www.muenchener-verein.de/fileadmin/mediadb/Homepage/07-Uebergreifend/10-AVB/BestensGesund/KK2026_Bedingungen_MuenchenerVerein_Krankheitskostenvoll-und-Krankenhaustagegeldversicherung.pdf",
              dokument="Münchener Verein Krankenversicherung a.G., BestensGesund Premium (Tarife 895/896/897), Formular 1004032/00, Stand 05/2026", stand="2026-05", abgerufen="2026-12-16")
def mv():
    P = "BestensGesund Premium"
    return basis(
     ohne_primaerarzt=(True, P, "keine Primärarzt-Regel"),
     ueber_hoechstsatz=(True, P + " A.1 a", "bei Honorarvereinbarung"),
     heilpraktiker=(True, P + " A.3 g", "max. 2.000 € je Jahr"),
     psychotherapie_unbegrenzt=(True, P + " A.3 b", "100 %, keine Sitzungsgrenze"),
     hilfsmittel_offen=(True, P + " A.3 f", "„insbesondere“; über 1.000 € 100 % nur über Hilfsmittelservice"),
     zimmer=("einbett", P + " A.5 b", "Ein-/Zweibettzimmer 100 %"),
     chefarzt=(True, P + " A.5 c", None),
     reha_ahb=(True, P + " A.6", "mit Zusage"),
     sehhilfen=(True, P + " A.3 f", "600 € in 2 Jahren; LASIK 5.000 € in 60 Monaten"),
     ausland_weltweit=(True, P + " A.2 a", "erste 6 Monate"),
     palliativ_hospiz=(True, P + " A.3 k", None),
     zahnersatz_quote=(90, P + " A.8 b", "100 % bis 21"),
     zahnbehandlung_quote=(100, P + " A.8 g", None),
     zahnstaffel=(6000, P + " A.8 j", "1.500/3.000/4.500/6.000 € kumuliert"),
     selbstbehalt=(0, P + " A.10", "Stufen 0/500/1.000 €"),
     ambulant_quote=(100, P + " A.3 a", None),
     wartezeit=(O, None, "nicht im Tarifteil?"),
     keine_sonderausschluesse=(True, P + " A.3", "Grenzen bei Kinderwunsch, Verhütung"),
     kur_versichert=(True, P + " A.4", "Kurtagegeld 30 € bis 28 Tage"),
     keine_kuerzung_heilmittel=(False, P + " A.1 e", "Beihilfe-Höchstbeträge plus 20 %"),
     beitragsrueckerstattung=(True, P + " A.11", "Pauschalerstattung 1.000 € bei Leistungsfreiheit (SB 0)"),
     beitragsentlastung=(False, P + " C.1", "nur separate Option erwähnt?"),
     optionsrecht=(False, P + " A.10", "nur Wechsel der SB-Stufe"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(True, None, "Bedingungen in einem Heft"), transparenz_uebersicht=(False, None, "keine Übersicht"))


UTP_SRC = dict(url="https://www.universa.de/site/assets/files/121599/bedingungen-private_krankenversicherung-top_privat-1.pdf",
               dokument="uniVersa Krankenversicherung a.G., Tarif uni-Top|Privat (uni-TP) KVB-123 10.25 mit MB/KK 2009 und AVB KVB-085", stand="2025-10", abgerufen="2026-12-16")
def utp():
    P = "uni-TP"
    return basis(
     ohne_primaerarzt=(True, "AVB § 4 (2)", "freie Arztwahl"),
     ueber_hoechstsatz=(True, P + " III.1.1", "bei begründeten Erschwernissen"),
     heilpraktiker=(True, P + " I.1.2.1 b", "100 %, max. 2.000 € je Jahr"),
     psychotherapie_unbegrenzt=(True, P + " I.1.2.1 c", "ab 21. Sitzung 90 %"),
     hilfsmittel_offen=(True, P + " I.1.2.1 f", "„z. B.“"),
     zimmer=("einbett", P + " I.1.4.1 c", "Wahlleistung Unterkunft, Ersatztagegeld 50 €?"),
     chefarzt=(True, P + " I.1.4.1 d", None),
     reha_ahb=(True, P + " I.1.2.1 r / I.1.4.4", "Reha erstmals nach 2 Jahren"),
     sehhilfen=(True, P + " I.1.2.1 g", "600 € je 24 Monate"),
     ausland_weltweit=(True, "AVB § 1 (4.1)", "bis 3 bzw. 36 Monate"),
     palliativ_hospiz=(True, P + " I.1.2.1 m / AVB § 4 (4.3)", None),
     zahnersatz_quote=(90, P + " I.1.3.1 c", None),
     zahnbehandlung_quote=(100, P + " I.1.3.1 b", None),
     zahnstaffel=(6000, P + " I.1.3.2 a", "1.500/3.000/4.500/6.000 € kumuliert"),
     selbstbehalt=(300, P + " I.1.1", "Stufen 300/1.000 €"),
     ambulant_quote=(100, P + " I.1.2.1 a", "keine Prozentangabe, volle Erstattung?"),
     wartezeit=(3, "AVB § 3 (2)", "8 Monate für Zahnersatz, Psychotherapie"),
     keine_sonderausschluesse=(True, "AVB § 5 (1)", "übliche Ausschlüsse"),
     kur_versichert=(True, P + " I.1.4.5", "55 € je Tag, max. 28 Tage"),
     keine_kuerzung_heilmittel=(True, P + " I.1.2.1 e", "keine Preisverzeichnis-Höchstsätze"),
     beitragsrueckerstattung=(True, P + " II", "garantiert 600 € bei Leistungsfreiheit (Stufe 300)"),
     beitragsentlastung=(False, P + " IV", "nur Beitragsfreiheit bei Elterngeld"),
     optionsrecht=(True, P + " V", "zu Beginn des 6. Jahres in höherwertige Tarife"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, "AVB § 6 (1.1)", "Originalbelege"),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK und AVB"), transparenz_uebersicht=(False, None, "keine Übersicht"))


ARAG_SRC = dict(url="https://www.arag.de/medien/pdf/bedingungen/gesundheit/arag-pkv-bedingungen.pdf",
                dokument="ARAG Krankenversicherungs-AG, Bedingungsheft Unisex (Stand 5.2023), Tarif MedBest mit MB/KK 2009 und TB/KK 2019", stand="2023-05", abgerufen="2026-12-16")
def arag():
    P = "MedBest Ziff."
    return basis(
     ohne_primaerarzt=(True, "AVB § 4", "freie Arztwahl"),
     ueber_hoechstsatz=(True, P + " 2 a", "bei Honorarvereinbarung"),
     heilpraktiker=(True, P + " 2 b", "100 %, max. 2.000 € je Jahr"),
     psychotherapie_unbegrenzt=(True, "TB/KK 2019 § 4 Teil II (2) 8", "keine Sitzungsgrenze"),
     hilfsmittel_offen=(True, "TB/KK 2019 § 4 Teil II (2) 5", "„zum Beispiel“"),
     zimmer=("einbett", P + " 3 a", "Ein- oder Zweibettzimmer"),
     chefarzt=(True, P + " 3 b", "auch über GOÄ-Höchstsatz"),
     reha_ahb=(True, P + " 3 e", "50 € je Tag bis 28 Tage"),
     sehhilfen=(True, P + " 2 c", "600 € in 24 Monaten; LASIK 4.000 € in 60 Monaten"),
     ausland_weltweit=(False, "MB/KK § 1 (4)", "Europa, außereuropäisch erster Monat?"),
     palliativ_hospiz=(O, None, "nicht gelesen?"),
     zahnersatz_quote=(90, P + " 4 b", "inkl. Kieferorthopädie"),
     zahnbehandlung_quote=(100, P + " 4 b", "inkl. Prophylaxe und Inlays"),
     zahnstaffel=(U, P + " 4 c", "1.000/2.000/3.000 € in Jahr 1–3, ab Jahr 4 unbegrenzt"),
     selbstbehalt=(0, P + " 1 a", "Stufen MB0 bis MB1500"),
     ambulant_quote=(100, P + " 2", None),
     wartezeit=(3, "MB/KK § 3", "allgemeine Wartezeit?"),
     keine_sonderausschluesse=(True, "MB/KK § 5", "übliche Ausschlüsse"),
     kur_versichert=(True, P + " 3 e", "50 € je Tag bis 28 Tage"),
     keine_kuerzung_heilmittel=(O, None, "nicht gelesen?"),
     beitragsrueckerstattung=(True, P + " 1 b", "Pauschalerstattung 900 € bei Leistungsfreiheit (MB0)"),
     beitragsentlastung=(True, P + " 1 c", "Beitragsentlastung vereinbar"),
     optionsrecht=(True, P + " 5", "zu Beginn des 6. Jahres in höherwertige Tarife"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Sammelheft mit vielen Tarifen"), transparenz_uebersicht=(False, None, "keine Übersicht"))


HAL_SRC = dict(url="https://www.hallesche.de/tarif-nk-select-l-pm254u.pdf",
               dokument="Hallesche Krankenversicherung a.G., Tarif NK.select L (Krankheitskosten-Vollversicherung), PM 254u 09.26, Fassung 01.2027", stand="2026-09", abgerufen="2026-12-16")
def hal():
    P = "NK.select L"
    return basis(
     ohne_primaerarzt=(True, P, "keine Primärarzt-Regel"),
     ueber_hoechstsatz=(False, P + " Anhang 1", "bis 3,5-fach"),
     heilpraktiker=(True, P + " II.1.21", "80 %, max. 1.200 € je Jahr"),
     psychotherapie_unbegrenzt=(True, P + " II.1.11", "80 %, keine Sitzungsgrenze genannt"),
     hilfsmittel_offen=(True, P + " II.1.8", "Kriterien statt Liste"),
     zimmer=("zweibett", P + " II.4.2", "Zwei- oder Mehrbettzimmer"),
     chefarzt=(True, P + " II.4.2", None),
     reha_ahb=(False, P + " II.4.4.3", "keine eigene Leistung"),
     sehhilfen=(True, P + " II.1.7", "300 € je 2 Jahre"),
     ausland_weltweit=(False, None, "keine Dauer genannt?"),
     palliativ_hospiz=(True, P + " II.1.22 / II.4.9", "bis GKV-Höhe"),
     zahnersatz_quote=(80, P + " II.3.3", None),
     zahnbehandlung_quote=(100, P + " II.3.2", None),
     zahnstaffel=(3000, P + " II.3.7", "750/1.500/2.250/3.000 € kumuliert"),
     selbstbehalt=(600, P + " III.1", "Stufen 600/1.200/3.000 € oder Bonus"),
     ambulant_quote=(100, P + " II.1.2", None),
     wartezeit=(O, None, "Verweis auf MB/KK 2009?"),
     keine_sonderausschluesse=(True, P, "übliche Ausschlüsse"),
     kur_versichert=(False, P + " II.2", "nur ambulante Leistungen, Kurtaxe"),
     keine_kuerzung_heilmittel=(False, P + " Anhang 2", "Höchstbeträge je Heilmittel"),
     beitragsrueckerstattung=(True, P + " II.1.9", "erfolgsabhängig?"),
     beitragsentlastung=(False, None, NG),
     optionsrecht=(False, None, NG),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK"), transparenz_uebersicht=(False, None, "Anhang mit Heilmittelbeträgen"))

BAR_SRC = dict(url="https://cdn.barmeniagothaer.de/barmeniagothaer/media/gesundheit_pflege/gesundheit/private_krankenvollversicherung/avb-expert-2.pdf",
               dokument="Barmenia Krankenversicherung AG, Tarif einsA expert+ (EXP+), K 4610 0225 DT, Stand 01.01.2025 (mit MB/KK 09, TB/KK 13)", stand="2025-01", abgerufen="2026-12-16")
def bar():
    P = "einsA expert+ Ziff."
    return basis(
     ohne_primaerarzt=(True, P + " 1.1 a", "keine Primärarzt-Regel"),
     ueber_hoechstsatz=(False, None, NG + "?"),
     heilpraktiker=(True, P + " 1.1 b", "100 % im Rahmen des Anhangs"),
     psychotherapie_unbegrenzt=(True, P + " 1.1 f", "100 %, keine Sitzungsgrenze"),
     hilfsmittel_offen=(True, P + " 1.1 h", "beispielhafte Aufzählung"),
     zimmer=("einbett", P + " 1.2 c", None),
     chefarzt=(True, P + " 1.2 d", "gesondert berechnete ärztliche Leistungen"),
     reha_ahb=(False, P + " 1.13 b", "AHB nicht als Leistung genannt"),
     sehhilfen=(True, P + " 1.1 h", "600 € je Sehhilfe, LASIK 2.000 € je Auge"),
     ausland_weltweit=(True, P + " 4.11", "außereuropäisch unbegrenzt unter Voraussetzungen"),
     palliativ_hospiz=(True, P + " 1.8/1.9", None),
     zahnersatz_quote=(90, P + " 1.4 c", None),
     zahnbehandlung_quote=(100, P + " 1.4 a", None),
     zahnstaffel=(U, P + " 1.4", "10.000 € in Jahr 1–3, ab Jahr 4 unbegrenzt"),
     selbstbehalt=(330, P + " 1.12", "Stufen 330/660/1.320 €"),
     ambulant_quote=(100, P + " 1.1", None),
     wartezeit=(O, None, "nicht im Tarif genannt?"),
     keine_sonderausschluesse=(True, P + " 1.1 h / 4.14", "übliche Ausschlüsse"),
     kur_versichert=(True, P + " 1.6", "Genesungskur, sonstige Kur alle 2 Jahre"),
     keine_kuerzung_heilmittel=(True, P + " 1.1 g", "100 %, keine Höchstsätze genannt"),
     beitragsrueckerstattung=(True, P + " 3", "nach TB/KK 13"),
     beitragsentlastung=(False, P + " 1.13", "nur Beitragsfreiheit bei Pflegegrad 4/5, Elterngeld"),
     optionsrecht=(True, P + " 2.31", "nach 3, 5, 7 Jahren und bei Ereignissen"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK und TB/KK"), transparenz_uebersicht=(True, None, "Kurzübersicht"))


HXL_SRC = dict(url="https://www.hallesche.de/tarif-nk-select-xl-pm253u.pdf",
               dokument="Hallesche Krankenversicherung a.G., Tarif NK.select XL (Krankheitskosten-Vollversicherung), PM 253u 09.26, Fassung 01.2027", stand="2026-09", abgerufen="2026-12-16")
def hxl():
    k = hal()
    P = "NK.select XL"
    k.update(
     heilpraktiker=(True, P + " II.1.20", "80 %, max. 2.400 € je Jahr"),
     psychotherapie_unbegrenzt=(True, P + " II.1.10", "90 %, keine Sitzungsgrenze"),
     zimmer=("einbett", P + " II.4.2", "Ein-, Zwei- oder Mehrbettzimmer"),
     sehhilfen=(True, P + " II.1.6", "450 € je 2 Jahre, LASIK 2.500 € je Auge"),
     zahnersatz_quote=(90, P + " II.3.2", None),
     zahnbehandlung_quote=(100, P + " II.3.1", None),
     zahnstaffel=(4000, P + " II.3.6", "1.000/2.000/3.000/4.000 € kumuliert"),
     kur_versichert=(True, P + " II.2", "ambulant, Kurtagegeld 20 € bis 28 Tage"),
     ueber_hoechstsatz=(False, None, NG),
     keine_kuerzung_heilmittel=(False, P + " Anhang 1", "Höchstbeträge je Heilmittel"))
    return k

HNK_SRC = dict(url="https://www.alte-leipziger.de/tarif-nk-pm19.pdf",
               dokument="Hallesche Krankenversicherung a.G., Tarif NK (Krankheitskosten-Vollversicherung), PM 19u 09.26, Fassung 01.2027 (mit MB/KK 2009, TB/KK 2013)", stand="2026-09", abgerufen="2026-12-16")
def hnk():
    k = hal()
    P = "NK"
    k.update(
     ueber_hoechstsatz=(False, None, NG),
     heilpraktiker=(True, P + " II.2", "80 %, bis 2.600 € Rechnungsbetrag je Jahr"),
     psychotherapie_unbegrenzt=(True, P + " II.1.9", "80 %, keine Sitzungsgrenze genannt"),
     hilfsmittel_offen=(True, P + " II.1.7", "Kategorien mit z. B.-Beispielen"),
     zimmer=("einbett", P + " II.6.1/6.2", "Ein-, Zwei- oder Mehrbettzimmer"),
     chefarzt=(True, P + " II.6.2", "gesondert vereinbarte privatärztliche Behandlung"),
     reha_ahb=(False, None, NG),
     sehhilfen=(True, P + " II.1.6", "325 € je 2 Jahre, LASIK 1.500 € je Auge"),
     palliativ_hospiz=(True, P + " II.1.14 / II.6.5", "bis GKV-Höhe"),
     zahnersatz_quote=(75, P + " II.5.1", "100 % bis 550 € je Jahr, darüber 75 %"),
     zahnbehandlung_quote=(75, P + " II.5.1", "100 % bis 550 € je Jahr, darüber 75 %"),
     zahnstaffel=(4400, P + " II.5.3", "1.800 € Jahr 1–2, 2.600 € Jahr 3–4, unbegrenzt ab Jahr 11"),
     selbstbehalt=(300, P + " III.2", "Stufen NK.3 300/NK.2 600/NK.1 1.200/NK.4 3.000 €"),
     ambulant_quote=(100, P + " II.1.1", "Heilmittel, Psychotherapie, Heilpraktiker 80 %"),
     keine_sonderausschluesse=(True, P, "übliche Ausschlüsse"),
     kur_versichert=(True, P + " II.3/II.4", "Kur nach Ambulant-Sätzen, Kurtagegeld 11 € bis 28 Tage"),
     keine_kuerzung_heilmittel=(False, P + " Anhang 1", "80 %, Höchstbeträge je Heilmittel"),
     beitragsrueckerstattung=(O, None, "nicht im Tarif, ggf. TB/KK?"),
     beitragsentlastung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK und TB/KK"), transparenz_uebersicht=(False, None, "Anhang mit Heilmittelbeträgen"))
    return k

SDK_SRC = dict(url="https://www.sdk.de/downloads/Bedingungen/AVB-Krankheitskosten-Vollversicherung-AM1x-Reihe-1.567b.pdf",
               dokument="Süddeutsche Krankenversicherung a.G., GesundheitsFAIR: AVB Teil IIa Tarife AM10–AM13 (1.567b 01.24); Teil IIs Tarif S1 (1.567e 02.17) und Teil IIz Tarif Z9 (02.17), Fassungen von kvoptimal.de", stand="2024-01", abgerufen="2026-12-16")
def sdk():
    A, S, Z = "AM10", "S1", "Z9"
    return basis(
     ohne_primaerarzt=(True, A + " A.1 (1)", "freie Arztwahl"),
     ueber_hoechstsatz=(True, A + " A.1 (4) / " + S + " A.1 (4)", "auch Honorarvereinbarungen abweichend von der GOÄ"),
     heilpraktiker=(True, A + " A.1 (6)", "nach GebüH/Hufeland, max. 1.000 € je Jahr"),
     psychotherapie_unbegrenzt=(True, A + " A.10", "keine Sitzungsgrenze"),
     hilfsmittel_offen=(True, A + " A.4", "Kriterien statt Katalog"),
     zimmer=("einbett", S + " A.1 (4)", None),
     chefarzt=(True, S + " A.1 (4)", "Ersatztagegeld 60 € bei Verzicht"),
     reha_ahb=(True, S + " A.4", "AHB innerhalb 28 Tagen, Reha versichert"),
     sehhilfen=(True, A + " A.5 (2)", "1.000 € je 3 Jahre, LASIK 3.000 € je Auge"),
     ausland_weltweit=(O, A + " B", "keine Höchstdauer genannt?"),
     palliativ_hospiz=(True, A + " A.13 / " + S + " A.11", "SAPV und Hospiz"),
     zahnersatz_quote=(90, Z + " A.3 (1)", "inkl. Implantate"),
     zahnbehandlung_quote=(100, Z + " A.2 (1)", None),
     zahnstaffel=(7500, Z + " Leistungsübersicht", "3.000/5.000/7.500 € kumuliert bis Jahr 4, danach unbegrenzt"),
     selbstbehalt=(0, A + " Selbstbeteiligung", "AM10 0 %, AM11–AM13 10–30 %"),
     ambulant_quote=(100, A + " Versicherungsleistungen", None),
     wartezeit=(O, None, "Teil I nicht gelesen?"),
     keine_sonderausschluesse=(True, A + " A.11 / A.16", "übliche Ausschlüsse (z. B. Nikotinentwöhnung, prädiktive Gentests)"),
     kur_versichert=(True, A + " A.8 (3)", "ambulant und stationär bis 2.000 € in 3 Jahren"),
     keine_kuerzung_heilmittel=(True, A + " A.3 (2)", "tatsächliche Kosten, keine Höchstsätze"),
     beitragsrueckerstattung=(True, A + " A.7", "Verweis auf Teil I B.4?"),
     beitragsentlastung=(O, None, "Ergänzungstarif BE nicht gelesen?"),
     optionsrecht=(True, A + " C.1", "mit 30/35/40/45/50 und bei Ereignissen"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, A, "Textform (Brief, E-Mail, Fax)"),
     transparenz_ein_werk=(False, None, "Teil I plus drei Tarifteile"), transparenz_uebersicht=(True, None, "Leistungsübersicht je Tarif"))

VRK_SRC = dict(url="https://static.c.vrk.de/content/dam/vrk/pdfs/produkte/APV204U_0125.pdf",
               dokument="VRK Krankenversicherung AG, Krankheitskostenvollversicherung Teil III Tarife ECO1/ECO1S/ECO3, APV204U 01.2025 (mit MB/KK 2009)", stand="2025-01", abgerufen="2026-12-16")
def vrk():
    P = "ECO Nr."
    return basis(
     ohne_primaerarzt=(False, P + " 2a", "80 %, 100 % nur bei Erstbehandlung durch bestimmte Fachärzte/Kooperationsärzte"),
     ueber_hoechstsatz=(False, P + " 1a", "nur bis GOÄ-Höchstsätze"),
     heilpraktiker=(False, P + " 2b", "nicht erstattungsfähig"),
     psychotherapie_unbegrenzt=(False, P + " 2j", "70 %, max. 50 Sitzungen je Jahr, Zusage nötig"),
     hilfsmittel_offen=(False, P + " 2f", "Höchstbeträge z. B. Hörgeräte 1.500 €"),
     zimmer=("keins", P + " 3c/3d", "Wahlleistungen nicht erstattet"),
     chefarzt=(False, P + " 3c", None),
     reha_ahb=(True, P + " 2i/3j", "AHB ambulant 80 % bis 35 Tage, stationär über Kooperationsklinik"),
     sehhilfen=(True, P + " 2g", "100 € je 2 Jahre"),
     ausland_weltweit=(False, P + " 5a", "nur vorübergehender Aufenthalt, keine Rückholung"),
     palliativ_hospiz=(True, P + " 2p/3l", None),
     zahnersatz_quote=(60, P + " 4b", "70 % bei Kooperationspartner"),
     zahnbehandlung_quote=(100, P + " 4a", None),
     zahnstaffel=(U, P + " 4f", "1.000/2.000/3.000 € in Jahr 1–3, ab Jahr 4 unbegrenzt"),
     selbstbehalt=(300, P + " 1b", "ECO1 300 €, ECO3 1.500 €"),
     ambulant_quote=(80, P + " 2a", None),
     wartezeit=(O, None, "Verweis auf MB/KK 2009?"),
     keine_sonderausschluesse=(False, P + " 2b/2m/2r", "u. a. Heilpraktiker, Kinderwunsch, Prävention ausgeschlossen"),
     kur_versichert=(False, P + " 2h/3i", None),
     keine_kuerzung_heilmittel=(False, P + " 2e", "80 %, 100 % erst ab 2.500 € Jahresrechnung"),
     beitragsrueckerstattung=(True, P + " 8", "bei Leistungsfreiheit"),
     beitragsentlastung=(False, None, NG),
     optionsrecht=(True, P + " 7a", "Wechsel in SelectU nach 5 Jahren ohne Prüfung"),
     direktabrechnung=(False, P + " 6d", "nur bei Kooperationspartnern"),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK"), transparenz_uebersicht=(False, None, None))

VRKP_SRC = dict(url="https://static.c.vrk.de/content/dam/vrk/pdfs/produkte/PKV-Tarif-Premium-avb-APV1000U_01-25_avb.pdf",
                dokument="VRK Krankenversicherung AG, AVB Krankheitskosten- und Krankenhaustagegeldversicherung Teil III Tarife Premium, APV1000U 01.2025 (mit MB/KK 2009)", stand="2025-01", abgerufen="2026-12-16")
def vrkp():
    P = "Premium Nr."
    return basis(
     ohne_primaerarzt=(True, P + " 2", "keine Primärarzt-Regel genannt"),
     ueber_hoechstsatz=(True, P + " 1a/6c", "unter Voraussetzungen?"),
     heilpraktiker=(True, P + " 2b", "wie ärztliche Gebühren"),
     psychotherapie_unbegrenzt=(True, P + " 2j", "ambulant ohne Zusage; stationär 30 Tage, in Partnerkliniken ohne Grenze"),
     hilfsmittel_offen=(True, P + " 2f", "100 % bis 1.200 € je Hilfsmittel, darüber 90 %"),
     zimmer=("einbett", P + " 3c", "Wahlleistung Ein-/Zweibettzimmer?"),
     chefarzt=(True, P + " 3c", "Ersatztagegeld 30 € bei Verzicht"),
     reha_ahb=(True, P + " 2i/3j", "AHB ambulant und stationär"),
     sehhilfen=(True, P + " 2g", "600 € je 2 Jahre, 750 € bei Partner"),
     ausland_weltweit=(False, P + " 5a", "vorübergehende Aufenthalte, Rücktransport bis 2 Monate"),
     palliativ_hospiz=(True, P + " 2p/3l", None),
     zahnersatz_quote=(80, P + " 4b", "90 % bei Partner"),
     zahnbehandlung_quote=(100, P + " 4a", None),
     zahnstaffel=(U, P + " 4f", "1.000/2.000/3.000 € in Jahr 1–3, ab Jahr 4 unbegrenzt"),
     selbstbehalt=(0, P + " 1b", "Stufen 0/300/600/1.500 €"),
     ambulant_quote=(100, P + " 2", None),
     wartezeit=(O, None, "Verweis auf MB/KK 2009?"),
     keine_sonderausschluesse=(True, P + " 2d/2k", "übliche Ausschlüsse (Vitamine, Kosmetik, Reiseimpfungen)"),
     kur_versichert=(True, P + " 2h", "bis 35 Tage, alle 36 Monate"),
     keine_kuerzung_heilmittel=(False, P + " 2e", "Höchstsätze nach Preisverzeichnis"),
     beitragsrueckerstattung=(True, P + " 8", "bei Leistungsfreiheit"),
     beitragsentlastung=(False, None, NG),
     optionsrecht=(True, P + " 7a", "Höherstufung nach 5 Jahren ohne Prüfung"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK"), transparenz_uebersicht=(False, None, None))

GOT_SRC = dict(url="https://www.krankenkassen.de/download/tarif-vollversicherung-versicherungsbedingungen/18/216867_medicompactplus.pdf",
               dokument="Gothaer Krankenversicherung AG, Tarifbedingungen MediCompact Premium (216868 07.2022) und MediCompact Plus (216867 04.2023), Fassung von krankenkassen.de", stand="2022-07", abgerufen="2026-12-16")
def got():
    P = "MediCompact Premium"
    return basis(
     ohne_primaerarzt=(True, P + " A.1", "100 % auch ohne Überweisung"),
     ueber_hoechstsatz=(True, P + " A.1", "mit Honorarvereinbarung"),
     heilpraktiker=(True, P + " A.12", "90 %, bis 1.000 €"),
     psychotherapie_unbegrenzt=(True, P + " A.10", "100/90/80 % gestaffelt, keine Sitzungsgrenze genannt?"),
     hilfsmittel_offen=(True, P + " A.5", "100 % über Versicherer, sonst 90 % über 1.000 €?"),
     zimmer=("einbett", P + " B.1", "auch Familienzimmer"),
     chefarzt=(True, P + " B.1", "Privatkliniken bis 2-fach"),
     reha_ahb=(True, P + " A.19 / B.5 / F.3", "AHB innerhalb 28 Tagen"),
     sehhilfen=(True, P + " A.7", "500 € je 3 Jahre"),
     ausland_weltweit=(False, P + " F.4", "außereuropäisch bis Ende 6. Monat"),
     palliativ_hospiz=(True, P + " A.21 / B.6", None),
     zahnersatz_quote=(90, P + " C.3", "75–90 % je nach Vorsorge?"),
     zahnbehandlung_quote=(100, P + " C.2", None),
     zahnstaffel=(6000, P + " C.5", "1.500/3.000/4.500/6.000 € kumuliert"),
     selbstbehalt=(240, P + " G", "Stufen 240/480/960/1.440 €"),
     ambulant_quote=(100, P + " A.1", None),
     wartezeit=(O, None, "nicht im Tarif genannt?"),
     keine_sonderausschluesse=(True, P + " A.12 / A.19", "übliche Ausschlüsse (Nikotinentwöhnung)"),
     kur_versichert=(True, P + " A.18 / B.4", "ohne Unterkunft und Verpflegung"),
     keine_kuerzung_heilmittel=(False, P + " A.4", "90 %, Leistungsverzeichnis BBhV"),
     beitragsrueckerstattung=(True, P + " K", "erfolgsabhängig"),
     beitragsentlastung=(True, P + " E.1/E.2", None),
     optionsrecht=(True, P + " J", "niedrigerer Selbstbehalt bei Angestelltentätigkeit ohne Prüfung"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK"), transparenz_uebersicht=(False, None, None))

DEVK_SRC = dict(url="https://medien.devk.de/assets/content/download/produkte/kranken/devk-krankenvoll-kundeninfo-90038-2024-07.pdf",
                dokument="DEVK Krankenversicherungs-AG, Kundeninformation zur Krankheitskostenvollversicherung (Unisex) mit AVB, Tarife AM-V, ZE-V, ST-V, 90038 07.2024", stand="2024-07", abgerufen="2026-12-16")
def devk():
    A, S = "AM-V Nr.", "ST-V2 Nr."
    return basis(
     ohne_primaerarzt=(True, "§ 4 I Abs. 2", "freie Arztwahl"),
     ueber_hoechstsatz=(False, "§ 5 Teil II Abs. 1", "nur bis GOÄ-Höchstsätze"),
     heilpraktiker=(True, A + " 2.1 f", "nach GebüH, ohne Psychotherapie"),
     psychotherapie_unbegrenzt=(False, A + " 2.1 g", "bis 52 Sitzungen je Jahr"),
     hilfsmittel_offen=(False, A + " 2.1 e", "nur in einfacher Ausführung"),
     zimmer=("zweibett", S + " 3.3", "Einbettzimmer mit 35 € Selbstbehalt je Tag"),
     chefarzt=(True, S, "privatärztliche Leistungen 100 %"),
     reha_ahb=(False, "§ 5 I Abs. 1 d", "Reha ausgeschlossen, sofern Tarif nichts anderes vorsieht"),
     sehhilfen=(False, None, NG),
     ausland_weltweit=(False, "§ 1 I Abs. 4", "außerhalb Europas 1–2 Monate"),
     palliativ_hospiz=(O, None, "nicht im Tarif genannt?"),
     zahnersatz_quote=(50, A + " 2.2 b", "mit Heil- und Kostenplan, sonst 30 %"),
     zahnbehandlung_quote=(100, A + " 2.2 a", None),
     zahnstaffel=(O, None, "keine Staffel genannt?"),
     selbstbehalt=(0, A + " 2.1 h", "Stufen 0/360/650/1.250 €"),
     ambulant_quote=(O, None, "nicht genannt?"),
     wartezeit=(3, "§ 3 I Abs. 2–3", "8 Monate für Zahn, Entbindung, Psychotherapie"),
     keine_sonderausschluesse=(True, "§ 5 I Abs. 1", "übliche Ausschlüsse"),
     kur_versichert=(False, "§ 5 I Abs. 1 d/e", None),
     keine_kuerzung_heilmittel=(True, A + " 2.1 d", "keine Höchstsätze genannt"),
     beitragsrueckerstattung=(True, "§ 4 Teil II Abs. 1 a", "erfolgsabhängig"),
     beitragsentlastung=(False, None, "nur gesetzlicher Zuschlag nach § 150 VAG"),
     optionsrecht=(False, None, NG),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, "§ 6 Teil II Abs. 1", "Originalrechnungen"),
     transparenz_ein_werk=(True, None, "AVB und Tarife in einem Heft"), transparenz_uebersicht=(False, None, None))

INT_SRC = dict(url="https://kvoptimal.de/wp-content/uploads/2017/10/AVB_Inter_Qualimed.pdf",
               dokument="INTER Krankenversicherung AG, AVB Teil II Tarif INTER QualiMed Basis (QMB), Stand 01.09.2016, Fassung von kvoptimal.de", stand="2016-09", abgerufen="2026-12-16")
def inter():
    P = "QualiMed Basis Nr."
    return basis(
     ohne_primaerarzt=(True, P + " 1.1", "keine Primärarzt-Regel genannt?"),
     ueber_hoechstsatz=(False, P + " 1.4", "nur bis GOÄ/GOZ-Höchstsätze"),
     heilpraktiker=(False, P + " 1.1 k", "nicht erstattungsfähig"),
     psychotherapie_unbegrenzt=(False, P + " 1.1 j", "100 %, max. 50 Sitzungen je Jahr"),
     hilfsmittel_offen=(False, P + " 1.1 i", "100 % bis 300 €, sonst 80 %; Hörgeräte 1.500 € je Ohr"),
     zimmer=("keins", P + " 1.2 b", "nur nach Unfall in 24 Monaten"),
     chefarzt=(False, P + " 1.2 b", "nur nach Unfall"),
     reha_ahb=(True, P + " 1.2 e", "Anschlussrehabilitation 100 %"),
     sehhilfen=(True, P + " 1.1 i", "150 € je 2 Jahre"),
     ausland_weltweit=(O, P + " 1.5", "Dauer in Teil I?"),
     palliativ_hospiz=(False, P + " 1.1 l", "SAPV nur mit Zusage, Hospiz nicht genannt"),
     zahnersatz_quote=(70, P + " 1.3 d", "Implantate ausgeschlossen"),
     zahnbehandlung_quote=(100, P + " 1.3 a", None),
     zahnstaffel=(4000, P + " 1.3", "1.000/2.000/3.000/4.000 € kumuliert"),
     selbstbehalt=(300, P + " 2", "Stufen 300/600/1.200 €"),
     ambulant_quote=(100, P + " 1.1", "Heilmittel 90 %?"),
     wartezeit=(O, None, "Teil I nicht gelesen?"),
     keine_sonderausschluesse=(False, P + " 1.1 k / 1.3 d", "Heilpraktiker und Implantate ausgeschlossen"),
     kur_versichert=(True, P + " 1.1 m", "ärztliche Leistungen bis 28 Tage alle 3 Jahre"),
     keine_kuerzung_heilmittel=(False, P + " 1.1 h", "90 %"),
     beitragsrueckerstattung=(True, "Teil I § 4 Abs. 14 c", "Details in Teil I?"),
     beitragsentlastung=(False, P + " 1.7", "nur Beitragsbefreiung bei Elterngeld"),
     optionsrecht=(True, P + " 3", "Upgrade in Exklusiv/Premium nach 3/5/10 Jahren ohne Prüfung"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Teil I plus Teil II"), transparenz_uebersicht=(False, None, None))

BPR_SRC = dict(url="https://www.krankenkassen.de/download/tarif-vollversicherung-versicherungsbedingungen/14/einsprima.pdf",
               dokument="Barmenia Krankenversicherung AG, Tarif einsA prima, K 4604 0123, Stand 01.01.2023 (mit MB/KK 09, TB/KK 13), Fassung von krankenkassen.de", stand="2023-01", abgerufen="2026-12-16")
def bpr():
    P = "einsA prima Ziff."
    return basis(
     ohne_primaerarzt=(False, P + " 1.1 a", "Facharzt ohne Überweisung 75 %"),
     ueber_hoechstsatz=(False, P + " 1.1 a", "nur im GOÄ-Gebührenrahmen"),
     heilpraktiker=(True, P + " 1.1 b", "75 %, max. 1.000 € je Jahr"),
     psychotherapie_unbegrenzt=(True, P + " 1.1 f", "75 %, keine Sitzungsgrenze genannt?"),
     hilfsmittel_offen=(True, P + " 1.1 h", "75 %, lebenserhaltende 100 %"),
     zimmer=("keins", None, "Wahlleistungen nicht versichert"),
     chefarzt=(False, None, "nicht versichert"),
     reha_ahb=(False, P + " 1.12 b", "AHB nicht als Leistung genannt"),
     sehhilfen=(True, P + " 1.1 h", "150 € je Sehhilfe, alle 2 Jahre"),
     ausland_weltweit=(True, P + " 4.11", "außereuropäisch unbegrenzt unter Voraussetzungen"),
     palliativ_hospiz=(True, P + " 1.7/1.8", "bis GKV-Höhe"),
     zahnersatz_quote=(75, P + " 1.3 c", None),
     zahnbehandlung_quote=(100, P + " 1.3 a", None),
     zahnstaffel=(15000, P + " 1.3 c", "7.500 € in Jahr 1–3, ab Jahr 4 7.500 € je Jahr"),
     selbstbehalt=(300, P + " 1.11", "Stufen 300/600/1.200 €"),
     ambulant_quote=(100, P + " 1.1 a", "beim Primärarzt; Facharzt direkt 75 %"),
     wartezeit=(O, None, "nicht im Tarif genannt?"),
     keine_sonderausschluesse=(True, P + " 1.1 h", "übliche Ausschlüsse"),
     kur_versichert=(True, P + " 1.5", "Genesungskur, sonstige Kur alle 2 Jahre"),
     keine_kuerzung_heilmittel=(False, P + " 1.1 g", "75 % bis 2.000 € je Jahr"),
     beitragsrueckerstattung=(True, P + " 3", "nach TB/KK 13"),
     beitragsentlastung=(False, P + " 1.12", "nur Beitragsfreiheit bei Pflegegrad 4/5, Elterngeld"),
     optionsrecht=(True, P + " 2.31", "nach 3, 5, 7 Jahren und bei Ereignissen"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus MB/KK und TB/KK"), transparenz_uebersicht=(True, None, "Kurzübersicht"))

SIG_SRC = dict(url="https://www.online-pkv.de/wp-content/uploads/2025/09/AVB_Signal_Iduna_1395301_Okt25_EXKLUSIV-SI.pdf",
               dokument="SIGNAL IDUNA Krankenversicherung a. G., Tarife EXKLUSIV-SI 0/1/2 (Produktlinie privat-SI), 1395301 Okt25, Fassung 10.2025, Kopie von online-pkv.de", stand="2025-10", abgerufen="2026-12-16")
def sig():
    P = "EXKLUSIV-SI"
    return basis(
     ohne_primaerarzt=(True, P + " B 1.1", "keine Primärarzt-Regel genannt"),
     ueber_hoechstsatz=(True, P + " B 1.1", "auch GOÄ-basierte Individualvereinbarungen 100 %"),
     heilpraktiker=(True, P + " B 1.12", "nach GebüH, Naturheilverfahren bis 2.250 € je Jahr"),
     psychotherapie_unbegrenzt=(True, P + " B 1.11", "ab 31. Sitzung Zusage nötig"),
     hilfsmittel_offen=(True, P + " B 1.6", "keine Liste; über 1.000 € Zusage"),
     zimmer=("einbett", P + " B 3.2", None),
     chefarzt=(True, P + " B 3.2", None),
     reha_ahb=(False, P + " B 3.7/3.10", "nur Begleitperson und Übergangspflege"),
     sehhilfen=(True, P + " B 1.7", "600 € je 2 Jahre"),
     ausland_weltweit=(True, P + " B 6", "keine Dauerbegrenzung genannt?"),
     palliativ_hospiz=(O, None, "nicht im Tarif genannt?"),
     zahnersatz_quote=(90, P + " B 2.4", None),
     zahnbehandlung_quote=(100, P + " B 2.2", None),
     zahnstaffel=(6000, P + " B 2.6", "1.500/2.500/4.000/6.000 € kumuliert, ab Jahr 5 unbegrenzt"),
     selbstbehalt=(0, P + " B 5", "Stufen 0/500/1.000 €"),
     ambulant_quote=(100, P + " B 1.1", None),
     wartezeit=(0, P + " A 2", "entfällt, außer Kuren 24 Monate"),
     keine_sonderausschluesse=(True, P + " B 1.5 / B 6.3", "übliche Ausschlüsse"),
     kur_versichert=(True, P + " B 1.21 / B 3.9", "je 2.500 € in 3 Jahren"),
     keine_kuerzung_heilmittel=(False, P + " B 1.9", "100 % bis 150 % der BBhV-Höchstbeträge"),
     beitragsrueckerstattung=(True, "Teil II § 8 Abs. 7", "Details nicht im Tarif?"),
     beitragsentlastung=(True, P + " E 1/E 2", "Beitragsfreiheit bei Pflegegrad 5, 50 % bei Pflegegrad 4"),
     optionsrecht=(True, P + " D 1.1", "nach 36/60/84 Monaten ohne Prüfung"),
     direktabrechnung=(False, None, NG),
     online_einreichung=(True, P + " C 3", "Einreichung über die SIGNAL-IDUNA-App"),
     transparenz_ein_werk=(False, None, "Teil I bis III"), transparenz_uebersicht=(True, None, "Kurzübersicht"))

OTT_SRC = dict(url="https://assets.ottonova.de/root/TB_ottonova_FirstClassPro-v2.pdf",
               dokument="ottonova Krankenversicherung AG, Tarif ottonova First Class Pro+ (Krankheitskostenvollversicherung), Ausgabe 02/2024, mit AVB/KKV on-avbkkv-0006 10/2019", stand="2024-02", abgerufen="2026-12-16")
def ott():
    P = "First Class Pro+"
    return basis(
     ohne_primaerarzt=(True, P + " II C", "Concierge hilft, keine Primärarzt-Kürzung"),
     ueber_hoechstsatz=(True, P + " II B", "mit Honorarvereinbarung bis 5,0-fach ambulant"),
     heilpraktiker=(True, P + " F1/F3", "GebüH, mit Osteopathie bis 2.000 € je Jahr"),
     psychotherapie_unbegrenzt=(True, P + " II C 3", "50 Stunden 100 %, danach 80 %"),
     hilfsmittel_offen=(True, P + " II D 3 d", "bis 500 € 100 %, darüber über Concierge 100 %, sonst 75 %"),
     zimmer=("einbett", P + " II H 1 b", None),
     chefarzt=(True, P + " II H 1 c", "Ersatztagegeld 60 €"),
     reha_ahb=(True, P + " II I 1", "AHB innerhalb 4 Wochen ohne Zusage"),
     sehhilfen=(True, P + " II D 3 a", "500 € je 2 Jahre"),
     ausland_weltweit=(True, "AVB/KKV § 3 Abs. 1b", "Reisen bis 6 Monate, Rücktransport II L 1?"),
     palliativ_hospiz=(True, P + " II G 2 / II J", None),
     zahnersatz_quote=(90, P + " II M 4", "100 % im Zahnärztenetzwerk"),
     zahnbehandlung_quote=(100, P + " II M 2", None),
     zahnstaffel=(4000, P + " II M 8", "1.000/2.000/4.000 € bis Jahr 3, Jahr 4 nicht genannt"),
     selbstbehalt=(0, P, "keine Selbstbehaltsstufen genannt"),
     ambulant_quote=(100, P + " II A", "keine pauschale Quote, Sätze je Leistung?"),
     wartezeit=(0, "AVB/KKV § 2 Abs. 1", "keine Wartezeiten"),
     keine_sonderausschluesse=(True, P, "übliche Ausschlüsse"),
     kur_versichert=(True, P + " II I 3 b", "bis 5.000 € in 5 Jahren"),
     keine_kuerzung_heilmittel=(False, P + " II D 2 a", "BBhV-Höchstbeträge plus 20 %"),
     beitragsrueckerstattung=(True, P + " I E", "garantiert 1/12 der Jahresbeiträge"),
     beitragsentlastung=(False, P + " I D", "nur Beitragsfreiheit beim Elterngeld"),
     optionsrecht=(False, None, NG),
     direktabrechnung=(False, None, NG),
     online_einreichung=(True, "AVB/KKV § 7 Abs. 2", "elektronische Nachweise (App)"),
     transparenz_ein_werk=(False, None, "AVB/KKV plus Tarif"), transparenz_uebersicht=(False, None, None))

OTB_SRC = dict(url="https://assets.ottonova.de/root/TB_ottonova_BusinessClassPro-v2.pdf",
               dokument="ottonova Krankenversicherung AG, Tarif ottonova Business Class Pro (Krankheitskostenvollversicherung), Ausgabe 02/2024, mit AVB/KKV on-avbkkv-0006 10/2019", stand="2024-02", abgerufen="2026-12-16")
def otb():
    k = ott()
    P = "Business Class Pro"
    k.update(
     ueber_hoechstsatz=(False, P, "ambulant nur bis Höchstsatz, stationär bis 5,0-fach"),
     heilpraktiker=(True, P, "mit Osteopathie bis 1.000 € je Jahr"),
     psychotherapie_unbegrenzt=(True, P, "25 Stunden 90 %, danach 75 %, Zusage nötig"),
     zimmer=("zweibett", P, "bis Zweibettzuschlag"),
     sehhilfen=(True, P, "300 € je 2 Jahre"),
     kur_versichert=(True, P, "Reha und Kur bis 5.000 € in 10 Jahren"),
     zahnersatz_quote=(80, P, "90 % im Zahnärztenetzwerk"),
     zahnstaffel=(4000, P, "500/1.000/2.000/4.000 € kumuliert"),
     ambulant_quote=(100, P, "nicht pauschal genannt?"))
    return k


TARIFE = [
 T(id="allianz-kranken-plus-70", gesellschaft="allianz-private-krankenversicherung", anbieter="Allianz", produkt="MeinGesundheitsschutz", tarif="Plus 70", stufe="komfort", quelle=AZ_SRC, k=az()),
 T(id="universa-kranken-classic", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="Classic", tarif="uni-A 155 + uni-ST 1 + uni-ZA 100", stufe="komfort", quelle=UNI_SRC, k=uni()),
 T(id="muenchener-verein-bestensgesund-premium", gesellschaft="munchener-verein-krankenversicherung", anbieter="Münchener Verein", produkt="BestensGesund", tarif="Premium SB 0", stufe="premium", quelle=MV_SRC, k=mv()),
 T(id="universa-kranken-top-privat", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-Top|Privat", tarif="uni-Top|Privat 300", stufe="premium", quelle=UTP_SRC, k=utp()),
 T(id="arag-kranken-medbest", gesellschaft="arag-kranken", anbieter="ARAG", produkt="MedBest", tarif="MedBest MB0", stufe="premium", quelle=ARAG_SRC, k=arag()),
 T(id="hallesche-kranken-nk-select-l", gesellschaft="hallesche-kranken", anbieter="Hallesche", produkt="NK.select", tarif="NK.select L 600", stufe="komfort", quelle=HAL_SRC, k=hal()),
 T(id="barmenia-kranken-einsa-expert-plus", gesellschaft="barmenia-kv-ag", anbieter="Barmenia", produkt="einsA", tarif="einsA expert+ Stufe 1", stufe="premium", quelle=BAR_SRC, k=bar()),
 T(id="hallesche-kranken-nk-select-xl", gesellschaft="hallesche-kranken", anbieter="Hallesche", produkt="NK.select", tarif="NK.select XL 600", stufe="premium", quelle=HXL_SRC, k=hxl()),
 T(id="hallesche-kranken-nk", gesellschaft="hallesche-kranken", anbieter="Hallesche", produkt="NK", tarif="NK.3 (300 € SB)", stufe="komfort", quelle=HNK_SRC, k=hnk()),
 T(id="sdk-kranken-gesundheitsfair", gesellschaft="suddeutsche-kranken", anbieter="SDK", produkt="GesundheitsFAIR", tarif="AM10 + S1 + Z9", stufe="premium", quelle=SDK_SRC, k=sdk()),
 T(id="vrk-kranken-eco1", gesellschaft="vrk-krankenversicherung-ag", anbieter="VRK", produkt="ECO", tarif="ECO1 (300 € SB)", stufe="basis", quelle=VRK_SRC, k=vrk()),
 T(id="vrk-kranken-premium0", gesellschaft="vrk-krankenversicherung-ag", anbieter="VRK", produkt="Premium", tarif="Premium0 (0 € SB)", stufe="premium", quelle=VRKP_SRC, k=vrkp()),
 T(id="gothaer-kranken-medicompact-premium", gesellschaft="gothaer-kv-ag", anbieter="Gothaer", produkt="MediCompact", tarif="MediCompact Premium 240", stufe="premium", quelle=GOT_SRC, k=got()),
 T(id="devk-kranken-am-v0", gesellschaft="devk-krankenversicherung-ag", anbieter="DEVK", produkt="Krankenvoll", tarif="AM-V0 + ZE-V + ST-V2", stufe="basis", quelle=DEVK_SRC, k=devk()),
 T(id="inter-kranken-qualimed-basis", gesellschaft="inter-kv-ag", anbieter="INTER", produkt="QualiMed", tarif="QualiMed Basis 300", stufe="basis", quelle=INT_SRC, k=inter()),
 T(id="barmenia-kranken-einsa-prima", gesellschaft="barmenia-kv-ag", anbieter="Barmenia", produkt="einsA", tarif="einsA prima 300", stufe="basis", quelle=BPR_SRC, k=bpr()),
 T(id="signal-iduna-kranken-exklusiv-si", gesellschaft="signal-iduna-kranken", anbieter="SIGNAL IDUNA", produkt="privat-SI", tarif="EXKLUSIV-SI 0", stufe="premium", quelle=SIG_SRC, k=sig()),
 T(id="ottonova-kranken-first-class-pro", gesellschaft="ottonova-kranken", anbieter="ottonova", produkt="First Class", tarif="First Class Pro+", stufe="premium", quelle=OTT_SRC, k=ott()),
 T(id="ottonova-kranken-business-class-pro", gesellschaft="ottonova-kranken", anbieter="ottonova", produkt="Business Class", tarif="Business Class Pro", stufe="komfort", quelle=OTB_SRC, k=otb()),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-kranken.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "kranken"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "kranken", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-kranken.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
