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

DFVP_SRC = dict(url="https://www.deutsche-familienversicherung.de/fileadmin/media/pdf/produkte/pflege/versicherungsbedingungen.pdf",
                dokument="DFV-DeutschlandPflege (Pflegemonatsgeld), Versicherungsbedingungen Fassung 01.10.2025 (PV_DFV_VB_1054_2510)", stand="2025-10", abgerufen="2026-12-18")
def dfvp():
    P = "VB DFV-DeutschlandPflege 10/2025"
    return basis(
     anerkennung_spv=(True, P + " B.3.2", "Feststellung der Pflegekasse ist Grundlage"),
     ambulant_gleich_stationaer=(True, P + " B.4", "Monatsgeld unabhängig von der Pflegeform?"),
     leistung_pg1=(O, None, "Leistungen je Pflegegrad nur im Versicherungsschein"),
     einmalleistung=(False, P + " B.4.3", "nur monatliche Zahlung"),
     leistung_ausland=(True, P + " B.9", "weltweit"),
     dynamik=(True, P + " B.6", "alle 3 Jahre 5 %"),
     nachversicherung=(True, P + " B.5", "einmalig bis 30 %"),
     leistung_ohne_kostennachweis=(False, P + " B.11.2", "Nachweis der Sicherstellung der Pflege auf Verlangen"),
     leistung_pg2_prozent=(O, None, "nur im Versicherungsschein"),
     leistung_pg3_prozent=(O, None, "nur im Versicherungsschein"),
     wartezeit=(0, P + " B.10", "keine Wartezeit"),
     beitragsbefreiung_ab=(5, P + " B.7", "ab Pflegegrad 5"),
     eintrittsalter=(999, P + " B.2", "keine Höchstgrenze geregelt"),
     krieg=(False, P + " B.10", "Krieg im Ausland ausgeschlossen, Ausnahmen ohne Reisewarnung"),
     sucht=(False, P + " B.3.1, B.10", "Sucht ausgeschlossen"),
     vorsatz_nur=(False, P + " B.10", "Vorsatz und Sucht ausgeschlossen"),
     keine_ruhen_ausland=(True, P + " B.9", None),
     keine_pflichtbegutachtung=(False, P + " B.3.3", "eigene Überprüfung jederzeit möglich"),
     beitragspause=(False, P, NG),
     anwartschaft=(False, P, NG),
     rueckwirkend=(True, P + " B.4.3", "bei Meldung binnen 6 Monaten"),
     ohne_gesundheitsfragen=(False, P + " A.8.1", "Gesundheitsfragen"),
     verzicht_kuendigung=(True, P + " A.7.1", None),
     transparenz_ein_werk=(True, None, "ein Werk"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))

HALP_SRC = dict(url="https://www.vermittlerportal.de/-/media/druckstuecke/tarif/pm/94/tarifolgaflexpm94updf/tarif-olgaflex-pm94u.pdf",
                dokument="Hallesche Krankenversicherung, Tarif OLGAflex (AVB Teil III, Fassung Januar 2017, PM 94u-09.16), gilt mit MB/EPV 2017 und TB/EPV 2013", stand="2017-01", abgerufen="2026-12-18")
def halp():
    P = "Tarif OLGAflex PM 94u"
    return basis(
     anerkennung_spv=(True, P + " II.2", "Pflegegrade nach SGB XI"),
     ambulant_gleich_stationaer=(False, P + " II.1", "ambulant PG2 30 %, PG3 70 %; stationär ab PG2 100 %"),
     leistung_pg1=(True, P + " II.1", "10 %"),
     einmalleistung=(True, P + " II.5", "3-facher Tagessatz für 30 Tage bei erstmals PG4/5"),
     leistung_ausland=(O, None, "Teil I/II nicht gelesen"),
     dynamik=(True, P + " III.1.1", "alle 2 Jahre 5 %"),
     nachversicherung=(False, P, NG),
     leistung_ohne_kostennachweis=(True, P + " II.1", "ohne Kostennachweis und zeitliche Begrenzung"),
     leistung_pg2_prozent=(30, P + " II.1", "ambulant"),
     leistung_pg3_prozent=(70, P + " II.1", "ambulant"),
     wartezeit=(O, None, "TB/EPV nicht gelesen"),
     beitragsbefreiung_ab=(4, P + " II.6.1", "Beitragsgutschrift ab Pflegegrad 4"),
     eintrittsalter=(999, P + " V.1.1", "Stufe AR ohne Grenze, Stufe Ri bis 60?"),
     krieg=(O, None, "MB/EPV nicht gelesen"),
     sucht=(True, P + " IV.1", "auch bei Sucht"),
     vorsatz_nur=(True, P + " IV.1", None),
     keine_ruhen_ausland=(O, None, "Teil I/II nicht gelesen"),
     keine_pflichtbegutachtung=(False, P + " II.3.2", "weiterer Gutachter möglich"),
     beitragspause=(O, None, "nicht gelesen"),
     anwartschaft=(O, None, "nicht gelesen"),
     rueckwirkend=(O, None, "nicht gelesen"),
     ohne_gesundheitsfragen=(False, None, "Risikoprüfung"),
     verzicht_kuendigung=(True, P + " IV.3", None),
     transparenz_ein_werk=(False, None, "Tarif getrennt von MB/EPV und TB/EPV"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))

VPVP_SRC = dict(url="https://vpv.de/content/produkte/dokumente/prospekte-und-bedingungen/volkspflege-bedingungen.pdf",
                dokument="VPV VolksPflege (Risikoträger DFV Deutsche Familienversicherung AG), Bedingungen und Anhang Fassung 01.10.2019", stand="2019-10", abgerufen="2026-12-18")
def vpvp(exkl):
    P = "VB VPV VolksPflege 10/2019"
    return basis(
     anerkennung_spv=(True, P + " Nr. 2.2", "Anerkennung durch die Pflegekasse"),
     ambulant_gleich_stationaer=(False, P + " Anhang", "stationär in allen Pflegegraden 100 %"),
     leistung_pg1=(True, P + " Anhang", "rund 14 %"),
     einmalleistung=((True, P + " Nr. 2.3, Anhang", "Unfall 40.000 €, je Pflegegradstufe 4.000 €") if exkl else (False, P + " Anhang", "nur Hospizpauschale 500 €")),
     leistung_ausland=(True, P + " Nr. 13", "weltweit"),
     dynamik=(True, P + " Nr. 2.6", "alle 3 Jahre 5 %"),
     nachversicherung=(True, P + " Nr. 2.5", "einmalig bis 30 %"),
     leistung_ohne_kostennachweis=(True, P + " Nr. 2.4", "Pflegemonatsgeld nach Einstufung?"),
     leistung_pg2_prozent=(35, P + " Anhang", "ambulant 316 € von 901 € (Basis)"),
     leistung_pg3_prozent=(60, P + " Anhang", "ambulant 545 € von 901 € (Basis)"),
     wartezeit=(0, P + " Nr. 7", "keine"),
     beitragsbefreiung_ab=(1, P + " Nr. 2.8", "ab Pflegegrad 1, auf Antrag"),
     eintrittsalter=(999, P, "keine Höchstgrenze geregelt"),
     krieg=(False, P + " Nr. 8", "Krieg ausgeschlossen, Ausnahme ohne Reisewarnung"),
     sucht=(True, P + " Nr. 8", "kein Suchtausschluss"),
     vorsatz_nur=(True, P + " Nr. 8", "nur Krieg und Vorvertraglichkeit ausgeschlossen"),
     keine_ruhen_ausland=(True, P + " Nr. 13", None),
     keine_pflichtbegutachtung=(True, P + " Nr. 2.2", "eigenes Gutachten nur ohne Feststellung der Pflegekasse"),
     beitragspause=(False, P, NG),
     anwartschaft=(False, P, NG),
     rueckwirkend=(True, P + " Nr. 2.4", "ab Beginn der festgestellten Pflegebedürftigkeit"),
     ohne_gesundheitsfragen=(False, None, "eine Gesundheitsfrage"),
     verzicht_kuendigung=(True, P + " Nr. 12.1", None),
     transparenz_ein_werk=(False, None, "Bedingungen, Anhang, Assistance-Beiblatt und Garantien getrennt"),
     transparenz_uebersicht=(True, None, "Leistungstabelle im Anhang"))

MVP_SRC = dict(url="https://direkt.muenchener-verein.de/Pflege_tDPP_20240401_lokal_Bedingungen_MuenchenerVerein_PKV-Zusatz_DeutschePrivatPflege.pdf",
               dokument="Münchener Verein Deutsche PrivatPflege, Tarifbedingungen Pflegetagegeld 06/2019 (100 45 51/05), Vertragsinformationen 04/2024, Tarif 430", stand="2024-04", abgerufen="2026-12-18")
def mvp():
    P = "Bedingungen DPP Tarif 430"
    return basis(
     anerkennung_spv=(True, P + " Ziff. 5.4", "Feststellung des Medizinischen Dienstes maßgeblich"),
     ambulant_gleich_stationaer=(True, P + " Ziff. 2.1", None),
     leistung_pg1=(True, P + " Ziff. 2.1", "50 %"),
     einmalleistung=(False, P, "nur Zusatztarife 434/439"),
     leistung_ausland=(True, P + " Ziff. 1", "weltweit"),
     dynamik=(True, P + " Ziff. 7.1", "nach Verbraucherpreisindex bis 71"),
     nachversicherung=(False, P, "nur über Optionstarif 499"),
     leistung_ohne_kostennachweis=(True, P + " Ziff. 5.2", None),
     leistung_pg2_prozent=(100, P + " Ziff. 2.1", None),
     leistung_pg3_prozent=(100, P + " Ziff. 2.1", None),
     wartezeit=(0, P + " Ziff. 1", "keine"),
     beitragsbefreiung_ab=(9, P, "nur Zusatztarif 421 B"),
     eintrittsalter=(999, P, "keine Altersgrenze geregelt"),
     krieg=(False, P + " Ziff. 1", "nur bei Überraschung im Ausland versichert"),
     sucht=(O, None, "AB/PV 2017 nicht gelesen"),
     vorsatz_nur=(O, None, "AB/PV 2017 nicht gelesen"),
     keine_ruhen_ausland=(True, P + " Ziff. 1", None),
     keine_pflichtbegutachtung=(False, P + " Ziff. 6.1", "Untersuchung durch eigenen Arzt möglich"),
     beitragspause=(False, P, NG),
     anwartschaft=(True, None, "Anwartschaftsbedingungen 100 45 80/01"),
     rueckwirkend=(False, P + " Ziff. 5.5", "ab Antrag"),
     ohne_gesundheitsfragen=(False, None, "Gesundheitsdaten im Antrag"),
     verzicht_kuendigung=(False, None, "Kündigung zum Versicherungsjahresende laut Vertragsinformationen?"),
     transparenz_ein_werk=(False, None, "Tarifbedingungen, Option, Anwartschaft, Informationsblatt getrennt"),
     transparenz_uebersicht=(True, None, "Tarifübersicht im Informationsblatt"))

BARP_SRC = dict(url="https://media.barmenia.de/media/global_media/dokumente/dokumentencenter/bk/bedingungen_2/K4932.pdf",
                dokument="Barmenia Krankenversicherung AG, Tarif Pflege100 (Pflege-Monatsgeld), AVB Teil III Stand 01.06.2017 (K 4932)", stand="2017-06", abgerufen="2026-12-18")
def barp():
    P = "Tarif Pflege100 K 4932"
    return basis(
     anerkennung_spv=(True, P, "Gutachten der Pflegepflichtversicherung genügt"),
     ambulant_gleich_stationaer=(True, P, "Pflegeform unerheblich"),
     leistung_pg1=(True, P, "volles Monatsgeld ab Pflegegrad 1"),
     einmalleistung=(True, P, "5-faches Monatsgeld bei erstmals PG4/5"),
     leistung_ausland=(True, P, "weltweit"),
     dynamik=(True, P, "alle 3 Jahre 10 %"),
     nachversicherung=(True, P, "jährlich bis 25 % ohne Anlass bis 60"),
     leistung_ohne_kostennachweis=(True, P, None),
     leistung_pg2_prozent=(100, P, "gleiche Leistung in jedem Pflegegrad"),
     leistung_pg3_prozent=(100, P, "gleiche Leistung in jedem Pflegegrad"),
     wartezeit=(0, P, "Verzicht auf Wartezeit"),
     beitragsbefreiung_ab=(4, P, "ab Pflegegrad 4"),
     eintrittsalter=(999, P, "PM100 ohne Höchstalter"),
     krieg=(True, P + " zu § 5 Abs. 1a", "Leistung auch bei Kriegsereignissen"),
     sucht=(True, P + " zu § 5 Abs. 1b", None),
     vorsatz_nur=(True, P + " zu § 5 Abs. 1b", "auch Vorsatz eingeschlossen"),
     keine_ruhen_ausland=(True, P, None),
     keine_pflichtbegutachtung=(True, P, "keine eigene Untersuchung nötig"),
     beitragspause=(O, None, "Teil I/II nicht gelesen"),
     anwartschaft=(O, None, "Teil I/II nicht gelesen"),
     rueckwirkend=(True, P + " zu § 6 Abs. 1", "ab Feststellung der Pflegebedürftigkeit"),
     ohne_gesundheitsfragen=(False, None, "Gesundheitsangaben beim Abschluss"),
     verzicht_kuendigung=(O, None, "Teil I/II nicht gelesen"),
     transparenz_ein_werk=(False, None, "Teil III getrennt von Teil I/II"),
     transparenz_uebersicht=(False, None, "keine Leistungstabelle"))

TARIFE = [
 T(id="sdk-pflege-pg", gesellschaft="suddeutsche-kranken", anbieter="SDK", produkt="Pflegeergänzung", tarif="PG", stufe="premium", quelle=SDKP_SRC, k=sdkp()),
 T(id="arag-pflege-pin", gesellschaft="arag-kranken", anbieter="ARAG", produkt="Pflegezusatz", tarif="PIN", stufe="komfort", quelle=ARAGP_SRC, k=aragp()),
 T(id="wuerttembergische-pflege-pz", gesellschaft="wurttembergische-kranken", anbieter="Württembergische", produkt="Pflegezusatzversicherung", tarif="PZ Pflegemonatsgeld", stufe="komfort", quelle=WUEP_SRC, k=wuep()),
 T(id="dfv-pflege-deutschlandpflege", gesellschaft="dfv-deutsche-familienversicherung", anbieter="DFV", produkt="DFV-DeutschlandPflege", tarif="Pflegemonatsgeld", stufe="komfort", quelle=DFVP_SRC, k=dfvp()),
 T(id="hallesche-pflege-olgaflex", gesellschaft="hallesche-kranken", anbieter="Hallesche", produkt="Pflegetagegeld", tarif="OLGAflex", stufe="premium", quelle=HALP_SRC, k=halp()),
 T(id="vpv-pflege-basis", gesellschaft="dfv-deutsche-familienversicherung", anbieter="VPV", produkt="VolksPflege", tarif="Basis", stufe="basis", quelle=VPVP_SRC, k=vpvp(False)),
 T(id="vpv-pflege-exklusiv", gesellschaft="dfv-deutsche-familienversicherung", anbieter="VPV", produkt="VolksPflege", tarif="Exklusiv", stufe="premium", quelle=VPVP_SRC, k=vpvp(True)),
 T(id="muenchener-verein-pflege-dpp430", gesellschaft="munchener-verein-krankenversicherung", anbieter="Münchener Verein", produkt="Deutsche PrivatPflege", tarif="430", stufe="premium", quelle=MVP_SRC, k=mvp()),
 T(id="barmenia-pflege-100", gesellschaft="barmenia-kv-ag", anbieter="Barmenia", produkt="Pflege-Monatsgeld", tarif="Pflege100", stufe="premium", quelle=BARP_SRC, k=barp()),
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
from nachtraege import anwenden
anwenden(res)
json.dump({"sparte": "pflege", "stand": "2026-12-18", "tarife": res}, open(os.path.join(root, "daten/avb/tarife-pflege.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "Tarife")
