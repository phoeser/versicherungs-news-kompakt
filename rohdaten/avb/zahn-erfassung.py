# Erfassung der Zahnzusatz-Tarife für den AVB-Check.
# Je Kriterium: (wert, fundstelle, hinweis) – wert None = offen. "?" am Ende = Zweitprüfung offen.
# Quoten in % inkl. GKV, Beträge in €, Anfangsbegrenzung kumuliert bis Ende Jahr 4 (U = keine).
# Erwachsenentarif ohne Zusatzbausteine.
# Erzeugt daten/avb/tarife-zahn.json.
import json, sys, os
O = None
def T(**k): return k
NA = (O, None, "nicht angegeben")
NG = "im Bedingungswerk nicht geregelt"

def basis(**kw):
    """Alle Kriterien offen, dann die angegebenen Werte setzen; Transparenz-Standard."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    kat = json.load(open(os.path.join(root, "daten/avb/kriterien-zahn.json")))
    k = {c["id"]: NA for c in kat["kriterien"]}
    k["transparenz_ein_werk"] = (O, None, "AVB nicht gelesen")
    k["transparenz_uebersicht"] = (O, None, "nicht geprüft")
    k["transparenz_verstaendlich"] = ("mittel", None, None)
    for i, v in kw.items():
        if i not in k: sys.exit(f"unbekanntes Kriterium {i}")
        k[i] = v
    return k

U = 999999999

UNI_SRC = dict(url="https://www.universa.de/site/assets/files/164167/bedingungen-private_zusatzversicherung-zahn-uni_dent_top.pdf",
               dokument="uniVersa Tarifbedingungen uni-dent|Top 100/90/75 (KVB-124 01.26) mit AVB KVB-085 05.25", stand="2026-01", abgerufen="2026-12-16")
def uni(q):
    P = "KVB-124"; pz = {100: 250, 90: 200, 75: 150}[q]; ab = {100: 6000, 90: 5500, 75: 4000}[q]
    return basis(
     implantate=(True, P + " II.1.2.1", "keine Anzahlbegrenzung"),
     inlays=(True, P + " II.1.1.1/II.1.2.1", "inkl. Keramik, Veneers"),
     zahnbehandlung=(True, P + " II.1.1", "Füllungen, Wurzel- und PA-Behandlung"),
     prophylaxe=(True, P + " II.1.6.2", None),
     kfo_kinder=(True, P + " II.1.3", "bis 21, max. %d € Laufzeit" % {100: 3000, 90: 2500, 75: 2000}[q]),
     kfo_erwachsene=(True, P + " II.1.3.1", "nur nach Unfall"),
     funktionsanalyse=(True, P + " II.1.4", None),
     knochenaufbau=(True, P + " II.1.2.1/II.1.5", "inkl. Narkose, Lachgas"),
     goz_hoechstsatz=(False, P + " II.1", "bis GOZ-Höchstsatz"),
     ohne_gkv_vorleistung=(True, P + " II.1.1.2 b", "20 % GKV-Pauschale angerechnet"),
     ersatz_quote=(q, P + " II.1.2.2", "inkl. GKV-Vorleistung; Regelversorgung 100 %"),
     behandlung_quote=(100, P + " II.1.1.2", None),
     prophylaxe_betrag=(pz, P + " II.1.6.2", None),
     anfangsbegrenzung=(ab, P + " II.2.1", "kumuliert, ab Jahr 5 unbegrenzt"),
     wartezeit=(0, P + " IV.1", "keine Wartezeit"),
     unfall_ohne_grenze=(True, P + " II.2.1", None),
     fehlende_zaehne=(False, P + " II.1", "nicht versichert"),
     laufende_behandlung_info=(True, P + " II.1", "nur angeratene/begonnene Behandlungen"),
     kuendigungsverzicht=(True, "AVB KVB-085 § 14 Abs. 2.1", None),
     kein_hkp_zwang=(True, P, "keine Kürzungsregel?"),
     ausland=(True, P + " II.4", "weltweit nach ortsüblichen Kosten"),
     altersrueckstellungen=(True, P + " III", "Eintrittsalter, Alterungsrückstellung"),
     beitragsfrei_bei_kind=(False, "AVB § 8a", "eigener Kinderbeitrag"),
     transparenz_ein_werk=(False, None, "Tarifbedingungen plus AVB"), transparenz_uebersicht=(True, None, "Highlightblatt"))

ARAG_SRC = dict(url="https://www.arag.de/assets/document/arag-bedingungen-zahnzusatz.pdf",
                dokument="ARAG Zahn-Zusatzversicherung Bedingungsheft Unisex A899 (Tarife Dent70/Dent90/Dent90+/Dent100)", stand="2026-04", abgerufen="2026-12-16")
def arag(t):
    P = "A899 Tarif " + t
    q = {"Dent70": 70, "Dent90": 80, "Dent90+": 90, "Dent100": 90}[t]
    pz = {"Dent70": 70, "Dent90": 160, "Dent90+": 160, "Dent100": 200}[t]
    ab = {"Dent70": 2000, "Dent90": 4000, "Dent90+": 4000, "Dent100": 6000}[t]
    return basis(
     implantate=(True, "A899 § 4 Teil II Abs. 4 Nr. 2 c", "Begrenzung nicht gelesen?"),
     inlays=(True, P, "%d %%" % q),
     zahnbehandlung=(True, P, "Wurzelbehandlung privat 50 %" if t != "Dent70" else "75 %"),
     prophylaxe=(True, P, None),
     kfo_kinder=(True, P, "Mehrleistungen begrenzt"),
     kfo_erwachsene=(t != "Dent70", P, "nur Unfall" if t in ("Dent90", "Dent90+") else (None if t == "Dent100" else "nicht versichert")),
     funktionsanalyse=(True, "A899 § 4 Teil II Abs. 4 Nr. 1 g/2 d", "Erstattung im Zahnersatz-Satz?"),
     knochenaufbau=(t in ("Dent90+", "Dent100"), P, "Narkose bis 250/350 € je Jahr" if t in ("Dent90+", "Dent100") else "Narkose nicht versichert"),
     goz_hoechstsatz=(False, P, "nicht geregelt?"),
     ohne_gkv_vorleistung=(True, P, "ohne GKV-Anspruch volle Leistung"),
     ersatz_quote=(q, P, {"Dent90": "90 % mit Vorsorgenachweis", "Dent100": "100 % mit Vorsorgenachweis"}.get(t, "inkl. GKV")),
     behandlung_quote=(75 if t == "Dent70" else 100, P, None),
     prophylaxe_betrag=(pz, P, None),
     anfangsbegrenzung=(ab, P, "kumuliert bis Jahr 4, ab Jahr 6 unbegrenzt"),
     wartezeit=(0, P, "entfällt beim Erstabschluss"),
     unfall_ohne_grenze=(True, P, None),
     fehlende_zaehne=(O, None, "nicht gelesen"),
     laufende_behandlung_info=(True, "A899 § 5", "allgemeine Ausschlüsse"),
     kuendigungsverzicht=(True, "A899 Teil II § 14", None),
     kein_hkp_zwang=(True, "A899 § 4", "keine Kürzungsregel?"),
     ausland=(True, "A899 § 4 Teil II Abs. 4", "ortsübliches Honorar"),
     altersrueckstellungen=(True, "A899 § 8a", "Altersstufen Kind/Jugend/Erwachsener?"),
     beitragsfrei_bei_kind=(False, "A899 § 8a Teil II", "Kinderbeitrag"),
     transparenz_ein_werk=(True, None, "ein Bedingungsheft"), transparenz_uebersicht=(True, None, "Leistungstabelle im Tarif"))

VRK_SRC = dict(url="https://www.vrk.de/content/dam/vrk/pdfs/produkte/zahnzusatzversicherung-professional_avb.pdf",
               dokument="VRK Krankenversicherung AG Zahn-Zusatzversicherung, Tarifbedingungen Teil III Tarif ZZ Professional", stand="2022-01", abgerufen="2026-12-16")
def vrk():
    P = "ZZ Professional Ziff."
    return basis(
     implantate=(True, P + " 4.5", "keine Anzahlbegrenzung"),
     inlays=(True, P + " 4.3", "90 %"),
     zahnbehandlung=(True, P + " 4.1", "max. 200 € je Jahr"),
     prophylaxe=(True, P + " 4.2", None),
     kfo_kinder=(False, P + " 4.6", "nur nach Unfall"),
     kfo_erwachsene=(True, P + " 4.6", "nur nach Unfall, max. 1.500 €"),
     funktionsanalyse=(True, P + " 4.5", "als Zahnersatz"),
     knochenaufbau=(True, P + " 4.4/4.5", "Narkose max. 200 € je Jahr"),
     goz_hoechstsatz=(False, P + " 3.1", "bis GOZ-Höchstsatz"),
     ohne_gkv_vorleistung=(True, P + " 3.3/4.5", "ZE: 40 % fiktive GKV-Leistung abgezogen"),
     ersatz_quote=(90, P + " 4.5", "90 % abzüglich GKV; Regelversorgung 100 %"),
     behandlung_quote=(100, P + " 4.1", "max. 200 € je Jahr"),
     prophylaxe_betrag=(200, P + " 4.2", None),
     anfangsbegrenzung=(4000, P + " 5.5", "kumuliert, ab Jahr 6 unbegrenzt"),
     wartezeit=(0, P + " 2", None),
     unfall_ohne_grenze=(True, P + " 5.5", None),
     fehlende_zaehne=(False, P + " 5.1", None),
     laufende_behandlung_info=(True, P + " 5.2", None),
     kein_hkp_zwang=(True, P + " 5.4", None),
     altersrueckstellungen=(False, P + " 7", "Schadenversicherung, Altersgruppen"),
     beitragsfrei_bei_kind=(False, P + " 7", "6,50 € bis 20 Jahre"),
     transparenz_ein_werk=(False, None, "AVB Teil I/II plus Tarif Teil III"), transparenz_uebersicht=(False, None, "keine Übersicht"))

AZ_SRC = dict(url="https://goa-eportale.allianz.de/B5U/232/B5U232000Z0.pdf.download.pdf",
              dokument="Allianz Private Krankenversicherungs-AG MeinGesundheitsschutz Zahn 75, Versicherungsbedingungen B5U232000Z0 (03) 10.25", stand="2025-10", abgerufen="2026-12-16")
def az():
    P = "B5U232 Ziff."
    return basis(
     implantate=(True, P + " 2.5", "keine Anzahlbegrenzung"),
     inlays=(True, P + " 2.4", "75 %, auch Keramik"),
     zahnbehandlung=(True, P + " 2.3", "100 % inkl. Parodontal"),
     prophylaxe=(True, P + " 10", "Vorsorgeprogramm"),
     kfo_kinder=(True, P + " 2.6", "75 %, bis 21"),
     kfo_erwachsene=(True, P + " 2.6", "bei Unfall oder schwerer Erkrankung"),
     funktionsanalyse=(True, P + " 2.4", "75 %"),
     knochenaufbau=(True, P + " 2.3/2.9", "inkl. Narkose"),
     goz_hoechstsatz=(True, P + " 2.1", "auch über GOZ-Höchstsatz"),
     ohne_gkv_vorleistung=(True, P + " 3.5", "keine GKV-Vorleistung verlangt?"),
     ersatz_quote=(75, P + " 2.5", "75 % der Kosten, Anrechnung GKV unklar?"),
     behandlung_quote=(100, P + " 2.3", None),
     prophylaxe_betrag=(130, P + " 10", "plus 2 × 60 € Kontrolle"),
     anfangsbegrenzung=(2000, P + " 2.2", "bis Ende Jahr 3 kumuliert 2.000 €, danach unbegrenzt"),
     wartezeit=(0, P + " 2.14.1", None),
     unfall_ohne_grenze=(True, P + " 2.2", "auch Zahnschaden beim Essen"),
     fehlende_zaehne=(O, None, "nicht eigens geregelt"),
     laufende_behandlung_info=(True, P + " 2.11", None),
     kuendigungsverzicht=(True, P + " 8.1", "kein ordentliches Kündigungsrecht des Versicherers"),
     kein_hkp_zwang=(True, P + " 2.1", "Heil- und Kostenplan nur empfohlen"),
     ausland=(True, P + " 2.10", "Europa unbegrenzt, sonst 12 Monate"),
     altersrueckstellungen=(True, P + " 8.2", "Übertragungswert vorhanden?"),
     beitragsfrei_bei_kind=(False, P + " 6.2.1", "Kinderbeitrag"),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

GO_SRC = dict(url="https://www.waizmanntabelle.de/download/358_1622034742.pdf",
              dokument="Gothaer Krankenversicherung AG, Tarif MediZ Duo 100, AVB Teil II Formular 117752 04.2021; Teil I AB/KK 2009 Formular 212660 01.2022 (medigroup.gothaer.de/media/dtd/medigroup_a__s__z__zb/AB_KK_2009.pdf)", stand="2021-04", abgerufen="2026-12-16")
def go():
    P = "MediZ Duo 100"
    return basis(
     implantate=(True, P + " C.1", "keine Anzahlbegrenzung"),
     inlays=(True, P + " C.1", "als Zahnersatz 100 %; Keramik bis Zahn 8"),
     zahnbehandlung=(True, P + " B.2", "100 % inkl. Wurzel- und Parodontalbehandlung"),
     prophylaxe=(True, P + " B.4", "auch Bleaching"),
     kfo_kinder=(True, P + " B.5.1", "80 % KIG 1–5, max. 2.000 €, bis 21"),
     kfo_erwachsene=(True, P + " B.5.2", "nur nach Unfall, max. 5.000 €"),
     funktionsanalyse=(True, P + " C.1", "als Zahnersatz"),
     knochenaufbau=(True, P + " C.1/B.6", "Narkose max. 250 € je Jahr"),
     goz_hoechstsatz=(False, P + " C.4", "bis Gebührenrahmen GOZ"),
     ohne_gkv_vorleistung=(True, P + " B.1", "pauschal 20 % Abzug"),
     ersatz_quote=(100, P + " B.1", "100 % inkl. GKV-Vorleistung"),
     behandlung_quote=(100, P + " B.2", None),
     prophylaxe_betrag=(200, P + " B.4", None),
     anfangsbegrenzung=(5000, P + " B.3", "kumuliert 1.000/2.000/3.000/5.000 €"),
     wartezeit=(0, P + " C.15", "Verzicht auf Wartezeiten"),
     unfall_ohne_grenze=(True, P + " B.3.1", "Unfall nach Versicherungsbeginn"),
     fehlende_zaehne=(O, P + " C.1", "nicht ausdrücklich geregelt?"),
     laufende_behandlung_info=(True, "AB/KK 2009 § 2 Abs. 1", "nur Versicherungsfälle vor Beginn"),
     kuendigungsverzicht=(True, "AB/KK 2009 § 14 Abs. 1", None),
     kein_hkp_zwang=(True, P + " C.2", "HKP nur empfohlen"),
     ausland=(True, "AB/KK 2009 § 1 Abs. 5", "Europa; außerhalb erste Monate"),
     altersrueckstellungen=(False, P + " E", "keine Alterungsrückstellungen, Altersgruppen"),
     beitragsfrei_bei_kind=(False, P + " E", "altersabhängige Beiträge"),
     transparenz_ein_werk=(False, None, "Teil I AB/KK 2009 plus Teil II"), transparenz_uebersicht=(False, None, "keine Übersicht"))

HAL_SRC = dict(url="https://www.hallesche.de/tarif-bedingungen-dent-plusZ.pdf",
               dokument="Hallesche Krankenversicherung a.G., AVB/ZV 2016 (PM 95u, Fassung 01.2027) mit Tarifen dentZE.100/dentZE.90 (PM 98u/99u), dentZB.100 (PM 97u), dentPRO.80 (PM 96u), Stand 04.25", stand="2025-04", abgerufen="2026-12-16")
def hal(ze):
    P = "dentZE II."
    return basis(
     implantate=(True, P + "3.1", "keine Anzahlbegrenzung"),
     inlays=(True, P + "3", "Metall, Keramik, Kunststoff"),
     zahnbehandlung=(True, "dentZB.100 II.3–5", "Kunststofffüllungen, Wurzel-, Parodontalbehandlung"),
     prophylaxe=(True, "dentPRO.80 II.2", "2x je Jahr"),
     kfo_kinder=(True, "dentZB.100 II.7", "KIG 1–5 100 %, max. 1.000 € gesamt"),
     kfo_erwachsene=(True, "dentZB.100 II.8", "nur nach Unfall"),
     funktionsanalyse=(True, P + "3.1", "im Zusammenhang mit Zahnersatz"),
     knochenaufbau=(True, P + "3.1", "Sedierung max. 250 € je Jahr"),
     goz_hoechstsatz=(False, P + "2", "bis 3,5-fach GOZ"),
     ohne_gkv_vorleistung=(True, P + "2", "50 % fiktive GKV-Vorleistung"),
     ersatz_quote=(90 if ze == 100 else 80, P + "2", ("90 %, mit Bonusheft 100 %" if ze == 100 else "80 %, mit Bonusheft 90 %") + "; Regelversorgung 100 %"),
     behandlung_quote=(100, "dentZB.100 II.3", None),
     prophylaxe_betrag=(160, "dentPRO.80 II.2", "100 %, max. 80 € je Reinigung, 2x je Jahr"),
     anfangsbegrenzung=(4000, P + "5", "ZE 1.000–5.000 € in Jahr 1–5, ZB getrennt bis 2.500 €"),
     wartezeit=(0, "dentZE", "keine Wartezeit"),
     unfall_ohne_grenze=(True, P + "5", "Unfall nach Vertragsabschluss"),
     fehlende_zaehne=(True, P + "5", "versicherbar, Höchstbeträge dann um 75 % gekürzt"),
     laufende_behandlung_info=(True, "AVB/ZV § 4", "nur übliche Ausschlüsse"),
     kuendigungsverzicht=(True, "AVB/ZV § 13", None),
     kein_hkp_zwang=(True, P + "6", "HKP verlangt, keine ausdrückliche Kürzung?"),
     ausland=(True, "AVB/ZV § 1 Abs. 4", "weltweit, bis Inlandskosten"),
     altersrueckstellungen=(False, "AVB/ZV § 7", "Schadenversicherung, Altersgruppen"),
     beitragsfrei_bei_kind=(False, "AVB/ZV", "Kinder nach Altersgruppe"),
     transparenz_ein_werk=(True, None, "AVB und Tarife in einem Heft"), transparenz_uebersicht=(False, None, "keine Übersicht"))

WUE_SRC = dict(url="https://www.wuerttembergische.de/media/media/ref/pk/bedingungen_avb_1/krankenversicherung/40254-Bedingungen_Zahnzusatz_3-2022.pdf",
               dokument="Württembergische Krankenversicherung AG, Grundlagen Ihres Krankenversicherungsvertrages Zahn-Zusatzversicherung (40254, Stand 03.2022, AVB/S 01.2022) mit Tarifen ZZ75/ZZ90/ZZ100 und ZZB", stand="2022-03", abgerufen="2026-12-16")
def wue(q):
    P = "Tarif ZZ%d" % q
    lim = {75: 3200, 90: 6000, 100: 6000}[q]
    ohne = {75: 45, 90: 60, 100: 75}[q]
    return basis(
     implantate=(True, P, "keine Anzahlbegrenzung"),
     inlays=(True, P, "Keramikverblendungen bis zum letzten Zahn"),
     zahnbehandlung=(True, "Tarif ZZB", "ergänzende Zahnbehandlung; Einzelregeln nicht gelesen?"),
     prophylaxe=(True, "Tarif ZZB", None),
     kfo_kinder=(True, "Tarif ZZB", "KIG 1–5, max. 1.000 € gesamt"),
     kfo_erwachsene=(True, "Tarif ZZB", "nur nach Unfall, max. 2.000 €"),
     funktionsanalyse=(True, P, "bei Zahnersatz"),
     knochenaufbau=(True, P, "bei Implantaten; Narkose nicht genannt"),
     goz_hoechstsatz=(True, P, "über Höchstsatz bei Honorarvereinbarung"),
     ohne_gkv_vorleistung=(True, P, "Quote sinkt auf %d %%" % ohne),
     ersatz_quote=(q, P, "inkl. GKV-Vorleistung" + ("; 80 % mit Partnerlabor" if q == 75 else "; 95 % mit Partnerlabor" if q == 90 else "")),
     prophylaxe_betrag=(80, "Tarif ZZB", "100 %, max. 80 € je Jahr"),
     anfangsbegrenzung=(lim, P, "kumuliert bis Jahr 4, danach unbegrenzt"),
     wartezeit=(0, P, "Wartezeiten bestehen nicht"),
     unfall_ohne_grenze=(True, P, "Unfall nach Vertragsbeginn"),
     fehlende_zaehne=(O, P, "nur Lückenschluss bei Nichtanlage ausgeschlossen?"),
     laufende_behandlung_info=(True, "AVB/S § 5", "übliche Ausschlüsse"),
     kuendigungsverzicht=(True, P, "Verzicht auf § 14 Abs. 1 AVB/S"),
     kein_hkp_zwang=(True, "AVB/S § 4 Abs. 8", "Auskunft über 2.000 € auf Verlangen"),
     ausland=(True, "AVB/S § 1 Abs. 4", "Europa, außerhalb 3 Monate; Infoblatt weltweit?"),
     altersrueckstellungen=(False, "AVB/S § 8a", "Schadenversicherung, Altersgruppen"),
     beitragsfrei_bei_kind=(False, None, NG),
     transparenz_ein_werk=(True, None, "Broschüre mit AVB und Tarifen"), transparenz_uebersicht=(True, None, "Informationsblätter je Tarif"))

BAY_SRC = dict(url="https://www.dieBayerische.de/dam/jcr:bd6878a7-e7ef-41e0-8d88-6301ff62fc98/333502_besondere-bedingungen_zahn-komfort.pdf",
               dokument="BA die Bayerische Allgemeine Versicherung AG, Besondere Bedingungen Zusatzversicherung Zahn Komfort 2023, B 333502 (08.23)", stand="2023-08", abgerufen="2026-12-16")
def bay():
    P = "BB Zahn Komfort"
    return basis(
     implantate=(True, P + " B 1.3 e", "keine Anzahlbegrenzung"),
     inlays=(True, P + " B 1.3 c", "Verblendungen bis Zahn 8"),
     zahnbehandlung=(True, P + " B 1.1", "100 % inkl. Wurzel- und Parodontalbehandlung"),
     prophylaxe=(True, P + " B 1.2", None),
     kfo_kinder=(True, P + " B 1.6", "bei medizinischer Notwendigkeit, ohne KIG-Staffel"),
     kfo_erwachsene=(True, P + " B 1.6 a", "bei medizinischer Notwendigkeit"),
     funktionsanalyse=(True, P + " B 1.4 a", None),
     knochenaufbau=(True, P + " B 1.3 c/B 1.5", "Narkose max. 200 € je Jahr"),
     goz_hoechstsatz=(False, P + " B 3", "bis 3,5-fach"),
     ohne_gkv_vorleistung=(True, P + " B 1.8 d", "pauschal 40 % Abzug"),
     ersatz_quote=(80, P + " B 1.3", "80 %, mit Vorsorge 90 %; Regelversorgung 100 %, inkl. GKV"),
     behandlung_quote=(100, P + " B 1.1", None),
     prophylaxe_betrag=(150, P + " B 1.2", "max. 100 € je Reinigung"),
     anfangsbegrenzung=(5000, P + " B 1.7 b", "1.250/2.500/3.750/5.000 € kumuliert"),
     wartezeit=(6, P + " C 1 a", "Verzicht vereinbar"),
     unfall_ohne_grenze=(True, P + " B 1.7 c", None),
     fehlende_zaehne=(True, P + " A 3 a", "bis 3 fehlende Zähne gegen Zuschlag"),
     laufende_behandlung_info=(True, P + " B 2", "angeratene/begonnene Behandlung, Wunschleistungen"),
     kuendigungsverzicht=(O, P + " C 6 a", "Verweis auf § 8b AVB, nicht gelesen?"),
     kein_hkp_zwang=(True, P + " B 5", "HKP nur empfohlen"),
     ausland=(True, P + " C 4 a", "weltweit, bis Inlandsniveau"),
     altersrueckstellungen=(False, P + " C 4", "Beitrag nach Alter, Schadenversicherung?"),
     beitragsfrei_bei_kind=(False, P + " C 4", "Beitrag nach Alter"),
     transparenz_ein_werk=(True, None, "Besondere Bedingungen, 6 Seiten"), transparenz_uebersicht=(True, None, "Highlightblatt"))

CON_SRC = dict(url="https://www.concordia.de/fileadmin/user_upload/Website/Produkte/Gesundheit-Pflege/Kranken-und-Pflege/Zahn-Zusatz/Zahnaktion/KVu-501-2022-07.pdf",
               dokument="Concordia Krankenversicherungs-AG, Tarif ZAHN PLUS (Ergänzung zu ZT/ZB), Teil III, KV u-501 2022-07", stand="2022-07", abgerufen="2026-12-16")
def con():
    P = "ZAHN PLUS Ziff."
    return basis(
     implantate=(True, P + " 2.3", "keine Anzahlbegrenzung"),
     inlays=(True, P + " 2.3", "Keramik bis Zahn 8"),
     zahnbehandlung=(True, P + " 2.2", "Füllungen, Wurzel-, Parodontalbehandlung"),
     prophylaxe=(True, P + " 2.1", None),
     kfo_kinder=(True, P + " 2.4", "KIG 1–2 bis 4.000 €"),
     kfo_erwachsene=(True, P + " 2.4", "bis 4.000 €, ohne Unfall-/Krankheitsvoraussetzung"),
     funktionsanalyse=(True, P + " 2.2/2.3", "inkl. Knirscherschiene"),
     knochenaufbau=(True, P + " 2.3/2.5", "Augmentation, Sinuslift, Vollnarkose"),
     goz_hoechstsatz=(False, P + " 2", "bis GOZ-Höchstsatz"),
     ohne_gkv_vorleistung=(True, P + " 2.3", "ZE ohne GKV-Nutzung 30 % Kürzung"),
     ersatz_quote=(100, P + " 2.3", "100 % der Restkosten nach GKV (und ZT)"),
     behandlung_quote=(100, P + " 2.2", "ohne Höchstbeträge"),
     prophylaxe_betrag=(200, P + " 2.1", None),
     anfangsbegrenzung=(U, P + " 4", "750/1.500/2.000 € in Jahr 1–3, ab Jahr 4 entfallen"),
     wartezeit=(0, P + " 3", "keine; Grundtarif ZT/ZB hat 8 Monate"),
     unfall_ohne_grenze=(True, P + " 4", None),
     fehlende_zaehne=(True, P + " 1/8", "bis 4 fehlende Zähne, Erstversorgung wählbar"),
     laufende_behandlung_info=(True, P + " 8", "nur angeratene/geplante Behandlung"),
     kuendigungsverzicht=(False, P + " 7", "kein Verzicht des Versicherers geregelt"),
     kein_hkp_zwang=(True, P + " 6", "fehlender HKP ohne Auswirkung"),
     ausland=(False, P + " 2.3", "kein Geltungsbereich; Auslandsbehandlung mit 30 % Kürzung"),
     transparenz_ein_werk=(False, None, "Ergänzungstarif zu ZT/ZB"), transparenz_uebersicht=(False, None, "IPID"))

SDK_SRC = dict(url="https://www.sdk.de/downloads/sdk/Tarifbeschreibung_ZP_1.671a_12.20.pdf",
               dokument="Süddeutsche Krankenversicherung a.G., AVB Kranken-Zusatzversicherung Teil I (1.751/01.22) und Teil II Tarife ZP5/ZP7/ZP9/ZP1 (1.752a/12.20)", stand="2022-01", abgerufen="2026-12-16")
def sdk(q):
    P = "ZP Teil II"
    pzr = {50: 50, 70: 100, 90: 150, 100: 200}[q]
    kfo = {50: 1500, 70: 2100, 90: 2700, 100: 3000}[q]
    return basis(
     implantate=(True, P + " I.1", "keine Anzahlbegrenzung"),
     inlays=(True, P + " I.2", "auch Cerec, Onlays"),
     zahnbehandlung=(True, P + " I.2", "Füllungen, Wurzel-, Parodontalbehandlung"),
     prophylaxe=(True, P + " I.3", None),
     kfo_kinder=(True, P + " I.4", "%d %%, max. %s €, inkl. Mehrleistungen" % (q, f"{kfo:,}".replace(",", "."))),
     kfo_erwachsene=(True, P + " I.4 Abs. 2", "nur nach Unfall"),
     funktionsanalyse=(True, P + " I.1/I.2", "inkl. Aufbissschiene"),
     knochenaufbau=(True, P + " I.1/I.6", "Narkose max. 200 € je Jahr"),
     goz_hoechstsatz=(False, P + " I.8", "bis GOZ-Höchstsatz"),
     ohne_gkv_vorleistung=(True, P + " I.7", "voll, wenn GKV nicht leistungspflichtig; ohne Kassenzulassung 35 % fiktiv"),
     ersatz_quote=(q, P + " I.1", "inkl. GKV-Vorleistung"),
     behandlung_quote=(q, P + " I.2", "inkl. GKV-Vorleistung"),
     prophylaxe_betrag=(pzr, P + " I.3", None),
     anfangsbegrenzung=(q * 40, P + " Leistungsübersicht", "kumuliert bis Jahr 4, danach unbegrenzt"),
     wartezeit=(0, P + " II", "keine Wartezeiten"),
     unfall_ohne_grenze=(True, P + " Leistungsübersicht", None),
     fehlende_zaehne=(O, None, "nicht ausdrücklich geregelt?"),
     laufende_behandlung_info=(True, "AVB Teil I I.8", "übliche Ausschlüsse"),
     kuendigungsverzicht=(True, "AVB Teil I D.2", None),
     kein_hkp_zwang=(True, P + " I.9", "fehlender HKP ohne Auswirkung"),
     ausland=(True, P + " I.10", "Europa, bis deutsche Sätze"),
     altersrueckstellungen=(False, P + " III.1", "Schadenversicherung, Altersgruppen"),
     beitragsfrei_bei_kind=(False, P + " III.1 Abs. 3", "Kinderbeitrag"),
     transparenz_ein_werk=(True, None, "AVB Teil I und II in einem Heft"), transparenz_uebersicht=(True, None, "Leistungsübersicht"))
ENV_SRC = dict(url="https://envivas.de/resource/blob/10484/03d636091bf9a8c5d0b9dfd45170e4e7/digitale-broschuere-zahnflex-data.pdf",
               dokument="Envivas Krankenversicherung AG, Broschüre ZahnFlex mit Tarif ZahnFlex (EV 297 03.23), Informationsblatt (EV 298 03.23) und AVB (RB/KK 09, TB/KK 09)", stand="2023-03", abgerufen="2026-12-16")
def env(stufe):
    P = "ZahnFlex Nr."
    jahr = {"MAX": U, "XL": 4000, "L": 2000}[stufe]
    pzr = {"MAX": 175, "XL": 150, "L": 125}[stufe]
    return basis(
     implantate=(True, P + " 2.1", "keine Anzahlbegrenzung"),
     inlays=(True, P + " 2.1", "Inlays, Onlays, Verblendungen"),
     zahnbehandlung=(True, P + " 2.2", "100 % inkl. Wurzel- und Parodontalbehandlung"),
     prophylaxe=(True, P + " 2.3", None),
     kfo_kinder=(False, P + " 2.4", "nur im Kindertarif ZahnFlex.Kind"),
     kfo_erwachsene=(False, None, NG),
     funktionsanalyse=(True, P + " 2.1/2.2", "Gnathologie, Aufbissschienen"),
     knochenaufbau=(True, P + " 2.1", "Narkose nur bei Angststörung"),
     goz_hoechstsatz=(False, "Informationsblatt", "bis GOZ-Höchstsätze"),
     ohne_gkv_vorleistung=(True, P + " 2.1/2.2", "50 %"),
     ersatz_quote=(100, P + " 2.1", "inkl. GKV"),
     behandlung_quote=(100, P + " 2.2", None),
     prophylaxe_betrag=(pzr, P + " 2.3", None),
     anfangsbegrenzung=(U if jahr == U else jahr * 4, "Informationsblatt",
                        "keine Jahresgrenze" if jahr == U else f"{jahr:,} € je Jahr dauerhaft".replace(",", ".")),
     wartezeit=(8, "AVB Teil II § 3 Abs. 3", None),
     unfall_ohne_grenze=(False, "AVB Teil II § 4 Abs. 1", "nur ohne Wartezeit, Jahresgrenze gilt?"),
     fehlende_zaehne=(True, "Broschüre S. 12", "bis 3 fehlende Zähne gegen Zuschlag"),
     laufende_behandlung_info=(True, "AVB § 5", "begonnene/angeratene Behandlungen"),
     kuendigungsverzicht=(True, "AVB Teil II § 12", None),
     kein_hkp_zwang=(True, "AVB § 4 Abs. 7", "nur Auskunft ab 2.000 €"),
     ausland=(False, "AVB Teil II § 2", "Europa, außereuropäisch 3 Monate"),
     altersrueckstellungen=(True, P + " 3 / AVB Teil II § 10", None),
     beitragsfrei_bei_kind=(False, None, NG),
     transparenz_ein_werk=(False, None, "Tarif plus AVB"), transparenz_uebersicht=(True, None, "Informationsblatt"))


VRKS_SRC = dict(url="https://www.vrk.de/content/dam/vrk/pdfs/produkte/zahnzusatzversicherung-start_avb.pdf",
               dokument="VRK Krankenversicherung AG Zahn-Zusatzversicherung, Tarifbedingungen Teil III Tarif ZZ Start", stand="2022-01", abgerufen="2026-12-16")
def vrks():
    P = "ZZ Start Ziff."
    return basis(
     implantate=(False, P + " 4.5", "nur Verdopplung des GKV-Festzuschusses, keine eigene Implantatleistung"),
     inlays=(True, P + " 4.3", "90 %"),
     zahnbehandlung=(True, P + " 4.1", "max. 200 € je Kalenderjahr"),
     prophylaxe=(True, P + " 4.2", None),
     kfo_kinder=(True, P + " 4.6", "90 %, Beginn vor 18, gesamt max. 1.500 €"),
     kfo_erwachsene=(True, P + " 4.6", "nur nach Unfall"),
     funktionsanalyse=(True, P + " 4.6", "nur im Rahmen KFO"),
     knochenaufbau=(True, P + " 4.4", "nur Narkose max. 200 € je Jahr; Knochenaufbau nicht genannt"),
     goz_hoechstsatz=(False, P + " 3.1", "bis GOZ-Höchstsatz"),
     ohne_gkv_vorleistung=(False, P + " 3.3", "Zahnersatz und KFO nur mit GKV-Vorleistung"),
     ersatz_quote=(50, P + " 4.5", "Leistung in Höhe des GKV-Festzuschusses (doppelter Festzuschuss), Quote geschätzt?"),
     behandlung_quote=(100, P + " 4.1", "max. 200 € je Jahr"),
     prophylaxe_betrag=(100, P + " 4.2", None),
     anfangsbegrenzung=(999999999, P + " 3.2", "keine Anfangsstaffel, nur Jahresgrenzen für Behandlung"),
     wartezeit=(0, P + " 2", None),
     unfall_ohne_grenze=(True, P + " 2/4.6", None),
     fehlende_zaehne=(False, P + " 5.1", None),
     laufende_behandlung_info=(True, P + " 5.2", None),
     kein_hkp_zwang=(True, P + " 5.4", None),
     altersrueckstellungen=(False, P + " 7", "Schadenversicherung, Altersgruppen"),
     beitragsfrei_bei_kind=(False, P + " 7", "9,60 € bis 12 Jahre"),
     transparenz_ein_werk=(False, None, "AVB Teil I/II plus Tarif Teil III"), transparenz_uebersicht=(False, None, "keine Übersicht"))

HUKZ_SRC = dict(url="https://www.huk.de/gs/hamm/content/dam/hukde/dokumente/produkte/zahnzusatz_ZZ_Pro90.pdf",
               dokument="HUK-COBURG-Krankenversicherung AG, Teil III Zahn-Zusatzversicherung Tarif ZZ Pro90, Formular AP00352U", stand="2026-07", abgerufen="2026-12-16")
def hukz():
    P = "ZZ Pro90 Ziff."
    return basis(
     implantate=(True, P + " 4.5", "keine Anzahlbegrenzung"),
     inlays=(True, P + " 4.3", "90 %"),
     zahnbehandlung=(True, P + " 4.1", "max. 200 € je Kalenderjahr"),
     prophylaxe=(True, P + " 4.2", None),
     kfo_kinder=(False, P + " 4.6", "nur nach Unfall"),
     kfo_erwachsene=(True, P + " 4.6", "nur nach Unfall, max. 1.500 €"),
     funktionsanalyse=(True, P + " 4.5", "als Zahnersatz"),
     knochenaufbau=(True, P + " 4.4/4.5", "Narkose max. 200 € je Jahr"),
     goz_hoechstsatz=(False, P + " 3.1", "bis GOZ-Höchstsatz"),
     ohne_gkv_vorleistung=(True, P + " 3.3/4.5", "ZE: 40 % fiktive GKV-Leistung abgezogen"),
     ersatz_quote=(90, P + " 4.5", "90 % abzüglich GKV; Regelversorgung 100 %"),
     behandlung_quote=(100, P + " 4.1", "max. 200 € je Jahr"),
     prophylaxe_betrag=(200, P + " 4.2", None),
     anfangsbegrenzung=(4000, P + " 5.5", "kumuliert, Jahr 5: 5.000 €, danach unbegrenzt"),
     wartezeit=(0, P + " 2", None),
     unfall_ohne_grenze=(True, P + " 5.5", None),
     fehlende_zaehne=(False, P + " 5.1", None),
     laufende_behandlung_info=(True, P + " 5.2", None),
     kein_hkp_zwang=(True, P + " 5.4", None),
     altersrueckstellungen=(False, P + " 7", "Schadenversicherung, Altersgruppen"),
     beitragsfrei_bei_kind=(False, P + " 7", "6,50 € bis 20 Jahre"),
     transparenz_ein_werk=(False, None, "AVB Teil I/II plus Tarif Teil III"), transparenz_uebersicht=(False, None, "keine Übersicht"))

CONT_SRC = dict(url="https://www.continentale.de/documents/39054/16670191/continentale-kv-avb-zusatzversicherte-versicherungsbedingungen-2106.pdf/33481af8-ae36-c93f-1793-e8a73ddad364",
               dokument="Continentale Krankenversicherung a.G., Musterbedingungen und Tarife für Zusatzversicherte, Tarif CEZP-U (Teil II)", stand="2026-11", abgerufen="2026-12-16")
def cont():
    P = "CEZP-U"
    return basis(
     implantate=(True, P + " B I 3 b", "max. sechs Implantate je Kiefer"),
     inlays=(True, P + " B III 3", "als Zahnersatz 80/90 %"),
     zahnbehandlung=(True, P + " B I 1", "Wurzel/Parodontose 100 %, Kompositfüllungen nur mit GKV-Leistung"),
     prophylaxe=(True, P + " B I 2", None),
     kfo_kinder=(False, P + " B I", "keine KFO-Leistung"),
     kfo_erwachsene=(False, P + " B I", "keine KFO-Leistung"),
     funktionsanalyse=(True, P + " B I 4", "nur im Zusammenhang mit Zahnersatz/Implantaten"),
     knochenaufbau=(True, P + " B I 3 b / B III 3", "Augmentation nur bei Implantaten; Narkosen ausgeschlossen"),
     goz_hoechstsatz=(False, P + " B I", "bis GOZ-Höchstsatz"),
     ohne_gkv_vorleistung=(True, P + " B I 3 b", "ZE: 40 % fiktive GKV-Leistung angerechnet; Füllungen nur mit GKV-Leistung"),
     ersatz_quote=(80, P + " B I 3 b", "80 %, mit 5 Jahren Vorsorgenachweis 90 % inkl. GKV; Regelversorgung 100 %"),
     behandlung_quote=(100, P + " B I 1", None),
     prophylaxe_betrag=(80, P + " B I 2", "inkl. Fissurenversiegelung"),
     anfangsbegrenzung=(4000, P + " B II", "kumuliert 1.000/1.000/2.000/4.000 € (Kalenderjahre 1–4)"),
     wartezeit=(8, P + " A 5", "Zahnbehandlung 3 Monate; Erlass mit Zahnbefund"),
     unfall_ohne_grenze=(True, P + " A 5 / B II", None),
     fehlende_zaehne=(O, None, "im Tarif nicht eigens geregelt"),
     laufende_behandlung_info=(O, None, "nur über MB/KK § 2 (vor Beginn eingetretene Versicherungsfälle)"),
     kuendigungsverzicht=(True, P + " A 1 f", "Verzicht auf ordentliches Kündigungsrecht"),
     kein_hkp_zwang=(True, P + " Hinweis HKP", "Heil- und Kostenplan nur empfohlen"),
     ausland=(True, P + " A 1 a/b", "Europa, außereuropäisch 3 Monate"),
     altersrueckstellungen=(True, P + " C 1", "Beitrag nach Eintrittsalter (§ 8a MB/KK)?"),
     beitragsfrei_bei_kind=(False, P + " C 1", "Kinder- und Jugendbeitrag"),
     transparenz_ein_werk=(True, None, "MB/KK und Tarif in einem Heft"), transparenz_uebersicht=(False, None, "keine Übersicht"))

DKV_SRC = dict(url="https://www.waizmanntabelle.de/download/419_1730132661.pdf",
               dokument="DKV Deutsche Krankenversicherung AG, KombiMed Zahn Tarif Z90, AVB für GKV-Versicherte, Formular 50080720 B 583 (10.24)", stand="2024-10", abgerufen="2026-12-16")
def dkv():
    P = "KombiMed Z90 Nr."
    return basis(
     implantate=(True, P + " 2.1", "90 %, keine Anzahlbegrenzung"),
     inlays=(True, P + " 2.1", "Inlays 100 % (Füllungstherapie), Keramik 90 %"),
     zahnbehandlung=(True, P + " 2.1/2.3", "Kunststofffüllungen 100 %; Wurzel/Paro 100 %, soweit keine GKV-Pflicht"),
     prophylaxe=(True, P + " 2.8", "eine Behandlung je Kalenderjahr, nach GKV-Vorleistung"),
     kfo_kinder=(True, P + " 2.6", "KIG 1–5 100 %, max. 2.000 € je Versicherungsfall"),
     kfo_erwachsene=(True, P + " 2.7", "nur nach Unfall"),
     funktionsanalyse=(True, P + " 2.1/2.2", "90 %, Aufbissschienen 90 %"),
     knochenaufbau=(True, P + " 2.1", "Knochenaufbau als Implantatleistung; Narkose nicht genannt"),
     goz_hoechstsatz=(True, P + " 2.10", "bis 5,0-fach mit Honorarvereinbarung"),
     ohne_gkv_vorleistung=(True, P + " 2.1", "bei nachgewiesener GKV-Ablehnung nur 50 %"),
     ersatz_quote=(90, P + " 2.1", "90 % abzüglich GKV; Regelversorgung und Unfall 100 %"),
     behandlung_quote=(100, P + " 2.1/2.3", None),
     prophylaxe_betrag=(O, P + " 2.8", "kein Eurobetrag, eine PZR je Jahr"),
     anfangsbegrenzung=(3000, P + " 2.5", "kumuliert 1.000/2.000/3.000 € (Jahre 1–3), Jahr 4 nicht begrenzt"),
     wartezeit=(0, None, "keine Wartezeit genannt"),
     unfall_ohne_grenze=(True, P + " 2.5", None),
     fehlende_zaehne=(O, P + " 5.1", "nur bei laufender/angeratener Versorgung ausgeschlossen"),
     laufende_behandlung_info=(True, P + " 5.1", None),
     kuendigungsverzicht=(True, P + " 9.6", "Verzicht auf ordentliches Kündigungsrecht"),
     kein_hkp_zwang=(True, P + " 2.1", "Heil- und Kostenplan nur empfohlen"),
     ausland=(True, P + " 7.1", "EU, EWR, Schweiz"),
     altersrueckstellungen=(False, P + " 4.1", "Schadenversicherung, Altersgruppen"),
     beitragsfrei_bei_kind=(False, None, NG),
     transparenz_ein_werk=(True, None, "ein Bedingungswerk"), transparenz_uebersicht=(False, None, "keine Übersicht"))

ERGO_SRC = dict(url="https://www.waizmanntabelle.de/download/407_1707485959.pdf",
               dokument="ERGO Krankenversicherung AG, Zahnzusatz ohne Gesundheitsfragen: Versicherungsbedingungen Dental-Schutz DS75/DS90/DS100 und Dental-Vorsorge DVB/DVE (07/2022), Kundeninformation 12/2023", stand="2022-07", abgerufen="2026-12-17")
def ergo(q):
    P = "AVB DS Ziff."; V = "AVB DVB/DVE Ziff."
    kum = {75: 2000, 90: 3000, 100: 4000}[q]
    return basis(
     implantate=(True, P + " 1.1", "Implantate und implantatgetragener Zahnersatz, keine Anzahlbegrenzung genannt"),
     inlays=(True, P + " 1.1", "Inlays/Onlays als Zahnersatz, Verblendungen bis Zahn 8"),
     zahnbehandlung=(True, V + " 1.1", "über Dental-Vorsorge DVB: Kunststofffüllungen, Wurzel- und Parodontosebehandlung 100 %"),
     prophylaxe=(True, V + " 1.1", "DVB: eine Individualprophylaxe je Versicherungsjahr" + ("; DVE: weitere Prophylaxe" if q == 100 else "")),
     kfo_kinder=(True, V + " 1.1", "DVB: 100 % bis 1.000 € je Vertragslaufzeit (Beginn vor 18), Jahre 1–3 begrenzt" + ("; DVE weitere 1.000 €" if q == 100 else "")),
     kfo_erwachsene=(True, V + " 1.1", "nur nach Unfall"),
     funktionsanalyse=(True, V + " 1.1", "DVB: Funktionsanalyse und Knirscherschienen"),
     knochenaufbau=(True, P + " 1.1", "Knochenaufbau im Zusammenhang mit Zahnersatz; Narkose bei notwendiger Behandlung"),
     goz_hoechstsatz=(q == 100, P + " 1.1", "DS100/DVE bis 5,0-fach" if q == 100 else "bis zu den Gebührenhöchstsätzen"),
     ohne_gkv_vorleistung=(True, P + " 1.1", "ohne GKV-Leistung werden pauschal 35 % als Vorleistung angerechnet"),
     ersatz_quote=(q, P + " 1.1", f"{q} % inkl. GKV-Vorleistung" + ("; Regelversorgung und Unfall 100 %" if q == 75 else "")),
     behandlung_quote=(100, V + " 1.1", "über DVB"),
     prophylaxe_betrag=(O, V + " 1.1", "kein Eurobetrag, eine Maßnahme je Versicherungsjahr"),
     anfangsbegrenzung=(kum, P + " 1.1", "kumuliert bis Jahr 4: DS75 2.000 €, Zusatztarife DS90/DS100 je 1.000 € (250 € je Jahr); Summe der Bausteine, Unfälle ausgenommen"),
     wartezeit=(0, P + " 1.1", "keine Wartezeit; nur nach Vertragsschluss erstmals angeratene Maßnahmen"),
     unfall_ohne_grenze=(True, P + " 1.1", "100 %, Begrenzungen entfallen"),
     fehlende_zaehne=(False, "AVB DS, Leistungsausschlüsse", "bei Vertragsschluss fehlende, nicht ersetzte Zähne nicht versichert"),
     laufende_behandlung_info=(True, "AVB DS, Leistungsausschlüsse", "angeratene oder begonnene Behandlungen ausgeschlossen"),
     kuendigungsverzicht=(True, P + " 7.6", "Verzicht auf ordentliches Kündigungsrecht"),
     kein_hkp_zwang=(True, P + " 2.6", "keine Kürzung wegen fehlendem Heil- und Kostenplan geregelt"),
     ausland=(True, P + " 1.4", "vorübergehend EU, EWR, Schweiz"),
     altersrueckstellungen=(False, "AVB DS, Anhang Beiträge", "keine Alterungsrückstellungen, Altersgruppen"),
     beitragsfrei_bei_kind=(False, "AVB DS, Anhang Beiträge", "Kinder zahlen Beitrag ihrer Altersgruppe"),
     transparenz_ein_werk=(False, None, "zwei Bedingungswerke (Dental-Schutz und Dental-Vorsorge)"), transparenz_uebersicht=(True, None, "Informationsblätter je Tarif"))

DFV_SRC = dict(url="https://www.deutsche-familienversicherung.de/fileadmin/media/pdf/produkte/zahnzusatz/versicherungsbedingungen.pdf",
               dokument="DFV Deutsche Familienversicherung AG, Versicherungsbedingungen DFV-ZahnSchutz KV_DFV_VB_0838_2507 (01.08.2025); Tarifwerte aus Anhang ZZV_DFV_VB_1039_2411 (01.11.2024, waizmanntabelle.de/download/218_1733152965.pdf)", stand="2025-08", abgerufen="2026-12-17")
def dfv(q):
    P = "VB DFV-ZahnSchutz Ziff."; A = "Anhang Leistungshöhen"
    return basis(
     implantate=(True, P + " 2.3.1", "keine Anzahlbegrenzung"),
     inlays=(True, P + " 2.3.1", "Inlays, Onlays, Overlays und Keramikverblendungen"),
     zahnbehandlung=(True, P + " 2.3.1", "Kunststofffüllungen, Wurzel- und Parodontosebehandlung"),
     prophylaxe=(True, P + " 2.3.3", None),
     kfo_kinder=(True, P + " 2.3.2", f"KIG 1–5; ohne GKV-Vorleistung {q} % bis {q*20} € je Versicherungsfall"),
     kfo_erwachsene=(True, P + " 2.3.2", "nach Unfall ohne Höchstbetrag; Krankheit nicht gesondert geregelt"),
     funktionsanalyse=(True, P + " 2.3.1/2.3.2", "Funktionsanalyse, Aufbissbehelfe und Schienen"),
     knochenaufbau=(True, P + " 2.3.1", "Knochenaufbau bei Implantaten, Anästhesie mitversichert"),
     goz_hoechstsatz=(False, P + " 2.3", "bis 3,5-fach GOZ/GOÄ"),
     ohne_gkv_vorleistung=(True, P + " 2.3.1", "ohne GKV-Vorleistung pauschal 30 % Abzug (nicht bei Implantaten)"),
     ersatz_quote=(q, A, f"{q} % der Restkosten nach GKV-Vorleistung"),
     behandlung_quote=(q, A, f"{q} % der Restkosten"),
     prophylaxe_betrag=(q * 2, A, "je Kalenderjahr"),
     anfangsbegrenzung=(q * 70, P + " 5 / " + A, f"kumuliert {q*70//4:,}/{q*70//2:,}/{q*70*3//4:,}/{q*70:,} € (Jahre 1–4)".replace(",", ".")),
     wartezeit=(0, P + " 3", "keine Wartezeiten"),
     unfall_ohne_grenze=(True, P + " 5", "Unfälle 100 % ohne Begrenzung"),
     fehlende_zaehne=(False, P + " 6", "bei Abschluss fehlende Zähne ausgeschlossen"),
     laufende_behandlung_info=(True, P + " 6", None),
     kuendigungsverzicht=(True, P + " 13.2", "Verzicht auf ordentliches Kündigungsrecht"),
     kein_hkp_zwang=(True, None, "kein Heil- und Kostenplan als Leistungsvoraussetzung geregelt"),
     ausland=(True, P + " 4", "weltweit"),
     altersrueckstellungen=(False, P + " 8", "Beitrag nach Altersstufen, keine Alterungsrückstellungen genannt"),
     beitragsfrei_bei_kind=(False, P + " 8", NG),
     transparenz_ein_werk=(True, None, "Bedingungen mit Anhang"), transparenz_uebersicht=(True, None, "Leistungsübersicht im Anhang"))

DAD_SRC = dict(url="https://www.da-direkt.de/-/media/Project/DADirekt/Website/dateien-pdf/Versicherungen-PDS/Zahnzusatz/DA-Direkt-Zahnschutz_AZB_Tarifblatt-V3-NL.pdf",
               dokument="DA Deutsche Allgemeine Versicherung AG, DA Direkt Zahnschutz: Allgemeine Zahnschutz-Bedingungen AZB (01.10.2019) mit Tarifblatt (01.03.2025)", stand="2025-03", abgerufen="2026-12-17")
def dad(t):
    P = "AZB Ziff."; TB = "Tarifblatt"
    q, pzr, kum = {"Komfort": (75, 150, 3000), "Premium": (90, 180, 4400), "Premium Plus": (100, 200, 6000)}[t]
    netz = {"Komfort": "90", "Premium": "100", "Premium Plus": "100"}[t]
    return basis(
     implantate=(True, P + " 3.5", "keine Anzahlbegrenzung genannt"),
     inlays=(True, P + " 3.5", "Inlays; Verblendungen bis Zahn 8, Veneers bei medizinischer Notwendigkeit"),
     zahnbehandlung=(True, TB, f"zahnerhaltende Maßnahmen mit {q} %"),
     prophylaxe=(True, TB, "bis 2 PZR je Jahr, im Zahnarztnetzwerk ohne Betragsgrenze"),
     kfo_kinder=(t != "Komfort", TB, "keine KFO-Leistung" if t == "Komfort" else f"{q} % (ohne GKV-Pflicht bis {1800 if q == 90 else 2000} €)"),
     kfo_erwachsene=(True, P + " 3.6 / " + TB, "nach Unfall 100 %"),
     funktionsanalyse=(True, P + " 3.5", "Funktionsanalyse und Aufbissschienen"),
     knochenaufbau=(True, P + " 3.5/3.7", "Knochenaufbau implantologisch; Narkose im Umfang der Maßnahme"),
     goz_hoechstsatz=(False, P + " 3.2", "bis zu den Höchstsätzen GOZ/GOÄ"),
     ohne_gkv_vorleistung=(True, P + " 3.1", "ohne GKV-Vorleistung pauschal 35 % angerechnet"),
     ersatz_quote=(q, TB, f"{q} % inkl. GKV außerhalb des Zahnarztnetzwerks, im Netzwerk {netz} %"),
     behandlung_quote=(q, TB, f"außerhalb Netzwerk; im Netzwerk {netz} %"),
     prophylaxe_betrag=(pzr, TB, f"außerhalb Netzwerk {pzr} € je Jahr (2 × {pzr//2} €)"),
     anfangsbegrenzung=(kum, TB, f"kumuliert {kum//4:,}/{kum//2:,}/{kum*3//4:,}/{kum:,} € (Jahre 1–4)".replace(",", ".")),
     wartezeit=(0, TB, "keine Wartezeit"),
     unfall_ohne_grenze=(True, TB, "Unfall 100 %, Zahnstaffel entfällt"),
     fehlende_zaehne=(False, TB, "vor Vertragsbeginn fehlende, nicht ersetzte Zähne ausgeschlossen"),
     laufende_behandlung_info=(True, P + " 6.1", None),
     kuendigungsverzicht=(True, P + " 5.6", "Verzicht auf ordentliches Kündigungsrecht"),
     kein_hkp_zwang=(True, P + " 3.3", "Heil- und Kostenplan nur empfohlen, keine Kürzung"),
     ausland=(True, P + " 1.3", "weltweit, Leistung im Umfang wie in Deutschland"),
     altersrueckstellungen=(False, P + " 8.1", "Schadenversicherung, Beitrag nach Altersstufen"),
     beitragsfrei_bei_kind=(False, P + " 5.4", "beitragsfreie Kindermitversicherung nur für Unfallbehandlung"),
     transparenz_ein_werk=(True, None, "AZB und Tarifblatt in einem Dokument"), transparenz_uebersicht=(True, None, "Tarifblatt mit Leistungstabelle"))

TARIFE = [
 T(id="universa-zahn-unident-top-75", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-dent|Top", tarif="uni-dent|Top 75", stufe="basis", quelle=UNI_SRC, k=uni(75)),
 T(id="universa-zahn-unident-top-90", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-dent|Top", tarif="uni-dent|Top 90", stufe="komfort", quelle=UNI_SRC, k=uni(90)),
 T(id="universa-zahn-unident-top-100", gesellschaft="universa-kranken", anbieter="uniVersa", produkt="uni-dent|Top", tarif="uni-dent|Top 100", stufe="premium", quelle=UNI_SRC, k=uni(100)),
 T(id="arag-zahn-dent70", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Zahn-Zusatzversicherung", tarif="Dent70", stufe="basis", quelle=ARAG_SRC, k=arag("Dent70")),
 T(id="arag-zahn-dent90", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Zahn-Zusatzversicherung", tarif="Dent90", stufe="komfort", quelle=ARAG_SRC, k=arag("Dent90")),
 T(id="arag-zahn-dent90plus", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Zahn-Zusatzversicherung", tarif="Dent90+", stufe="komfort", quelle=ARAG_SRC, k=arag("Dent90+")),
 T(id="arag-zahn-dent100", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Zahn-Zusatzversicherung", tarif="Dent100", stufe="premium", quelle=ARAG_SRC, k=arag("Dent100")),
 T(id="vrk-zahn-professional", gesellschaft="vrk-krankenversicherung-ag", anbieter="VRK", produkt="Zahn-Zusatzversicherung", tarif="ZZ Professional", stufe="premium", quelle=VRK_SRC, k=vrk()),
 T(id="allianz-zahn-75", gesellschaft="allianz-private-krankenversicherung", anbieter="Allianz", produkt="MeinGesundheitsschutz Zahn", tarif="Zahn 75", stufe="komfort", quelle=AZ_SRC, k=az()),
 T(id="gothaer-zahn-mediz-duo-100", gesellschaft="gothaer-kv-ag", anbieter="Gothaer", produkt="MediZ Duo", tarif="MediZ Duo 100", stufe="premium", quelle=GO_SRC, k=go()),
 T(id="hallesche-zahn-dentze100", gesellschaft="hallesche-kranken", anbieter="Hallesche", produkt="dent-Bausteine", tarif="dentZE.100 + dentZB.100 + dentPRO.80", stufe="premium", quelle=HAL_SRC, k=hal(100)),
 T(id="hallesche-zahn-dentze90", gesellschaft="hallesche-kranken", anbieter="Hallesche", produkt="dent-Bausteine", tarif="dentZE.90 + dentZB.100 + dentPRO.80", stufe="komfort", quelle=HAL_SRC, k=hal(90)),
 T(id="wuerttembergische-zahn-zz75", gesellschaft="wurttembergische-kranken", anbieter="Württembergische", produkt="Zahn-Zusatzversicherung", tarif="Zahnersatz75 + Zahnbehandlung", stufe="basis", quelle=WUE_SRC, k=wue(75)),
 T(id="wuerttembergische-zahn-zz90", gesellschaft="wurttembergische-kranken", anbieter="Württembergische", produkt="Zahn-Zusatzversicherung", tarif="Zahnersatz90 + Zahnbehandlung", stufe="komfort", quelle=WUE_SRC, k=wue(90)),
 T(id="wuerttembergische-zahn-zz100", gesellschaft="wurttembergische-kranken", anbieter="Württembergische", produkt="Zahn-Zusatzversicherung", tarif="Zahnersatz100 + Zahnbehandlung", stufe="premium", quelle=WUE_SRC, k=wue(100)),
 T(id="bayerische-zahn-komfort", gesellschaft="die-bayerische-allgemeine-versicherung", anbieter="die Bayerische", produkt="Zusatzversicherung Zahn", tarif="Zahn Komfort 2023", stufe="komfort", quelle=BAY_SRC, k=bay()),
 T(id="concordia-zahn-plus", gesellschaft="concordia-kranken", anbieter="Concordia", produkt="ZT/ZB + ZAHN PLUS", tarif="ZAHN PLUS", stufe="premium", quelle=CON_SRC, k=con()),
 T(id="sdk-zahn-zp5", gesellschaft="suddeutsche-kranken", anbieter="SDK", produkt="Zahn-Zusatzversicherung ZP", tarif="ZP5", stufe="basis", quelle=SDK_SRC, k=sdk(50)),
 T(id="sdk-zahn-zp7", gesellschaft="suddeutsche-kranken", anbieter="SDK", produkt="Zahn-Zusatzversicherung ZP", tarif="ZP7", stufe="basis", quelle=SDK_SRC, k=sdk(70)),
 T(id="sdk-zahn-zp9", gesellschaft="suddeutsche-kranken", anbieter="SDK", produkt="Zahn-Zusatzversicherung ZP", tarif="ZP9", stufe="komfort", quelle=SDK_SRC, k=sdk(90)),
 T(id="sdk-zahn-zp1", gesellschaft="suddeutsche-kranken", anbieter="SDK", produkt="Zahn-Zusatzversicherung ZP", tarif="ZP1", stufe="premium", quelle=SDK_SRC, k=sdk(100)),
 T(id="envivas-zahn-zahnflex-max", gesellschaft="envivas-kranken", anbieter="Envivas", produkt="ZahnFlex", tarif="ZahnFlex.MAX", stufe="premium", quelle=ENV_SRC, k=env("MAX")),
 T(id="envivas-zahn-zahnflex-l", gesellschaft="envivas-kranken", anbieter="Envivas", produkt="ZahnFlex", tarif="ZahnFlex.L", stufe="komfort", quelle=ENV_SRC, k=env("L")),
 T(id="vrk-zahn-start", gesellschaft="vrk-krankenversicherung-ag", anbieter="VRK", produkt="Zahn-Zusatzversicherung", tarif="ZZ Start", stufe="basis", quelle=VRKS_SRC, k=vrks()),
 T(id="huk-zahn-zz-pro90", gesellschaft="huk-coburg-kranken", anbieter="HUK-COBURG", produkt="Zahn-Zusatzversicherung", tarif="ZZ Pro90", stufe="premium", quelle=HUKZ_SRC, k=hukz()),
 T(id="continentale-zahn-cezp", gesellschaft="continentale-kranken", anbieter="Continentale", produkt="Zahnzusatz CEZP", tarif="CEZP-U", stufe="premium", quelle=CONT_SRC, k=cont()),
 T(id="dkv-zahn-kombimed-z90", gesellschaft="dkv-deutsche-krankenversicherung", anbieter="DKV", produkt="KombiMed Zahn", tarif="Z90", stufe="premium", quelle=DKV_SRC, k=dkv()),
 T(id="ergo-zahn-ds75-dvb", gesellschaft="ergo-kranken", anbieter="ERGO", produkt="Dental-Schutz + Dental-Vorsorge", tarif="DS75 + DVB", stufe="basis", quelle=ERGO_SRC, k=ergo(75)),
 T(id="ergo-zahn-ds90-dvb", gesellschaft="ergo-kranken", anbieter="ERGO", produkt="Dental-Schutz + Dental-Vorsorge", tarif="DS75 + DS90 + DVB", stufe="komfort", quelle=ERGO_SRC, k=ergo(90)),
 T(id="ergo-zahn-ds100-dvb-dve", gesellschaft="ergo-kranken", anbieter="ERGO", produkt="Dental-Schutz + Dental-Vorsorge", tarif="DS75 + DS90 + DS100 + DVB + DVE", stufe="premium", quelle=ERGO_SRC, k=ergo(100)),
 T(id="dfv-zahn-komfort", gesellschaft="dfv-deutsche-familienversicherung", anbieter="DFV", produkt="DFV-ZahnSchutz", tarif="ZahnSchutz Komfort (70 %)", stufe="basis", quelle=DFV_SRC, k=dfv(70)),
 T(id="dfv-zahn-premium", gesellschaft="dfv-deutsche-familienversicherung", anbieter="DFV", produkt="DFV-ZahnSchutz", tarif="ZahnSchutz Premium (90 %)", stufe="komfort", quelle=DFV_SRC, k=dfv(90)),
 T(id="dfv-zahn-exklusiv", gesellschaft="dfv-deutsche-familienversicherung", anbieter="DFV", produkt="DFV-ZahnSchutz", tarif="ZahnSchutz Exklusiv (100 %)", stufe="premium", quelle=DFV_SRC, k=dfv(100)),
 T(id="da-direkt-zahn-komfort", gesellschaft="da-deutsche-allgemeine-versicherung", anbieter="DA Direkt", produkt="Zahnschutz", tarif="Zahnschutz Komfort", stufe="basis", quelle=DAD_SRC, k=dad("Komfort")),
 T(id="da-direkt-zahn-premium", gesellschaft="da-deutsche-allgemeine-versicherung", anbieter="DA Direkt", produkt="Zahnschutz", tarif="Zahnschutz Premium", stufe="komfort", quelle=DAD_SRC, k=dad("Premium")),
 T(id="da-direkt-zahn-premium-plus", gesellschaft="da-deutsche-allgemeine-versicherung", anbieter="DA Direkt", produkt="Zahnschutz", tarif="Zahnschutz Premium Plus", stufe="premium", quelle=DAD_SRC, k=dad("Premium Plus")),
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
kat = json.load(open(os.path.join(root, "daten/avb/kriterien-zahn.json")))
ids = {k["id"] for k in kat["kriterien"]}
res = []
for t in TARIFE:
    miss = ids - set(t["k"]); extra = set(t["k"]) - ids
    if miss or extra: sys.exit(f"{t['id']}: fehlt {miss} zuviel {extra}")
    d = {k: v for k, v in t.items() if k != "k"}
    d["sparte"] = "zahn"; d["kriterien"] = wandle(t["k"])
    res.append(d)
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "zahn", "stand": "2026-12-16", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-zahn.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
