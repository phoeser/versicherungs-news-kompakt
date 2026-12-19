"""Zahl der Woche aus der Versicherer-Datenbank.

Aufruf:  python3 tools/zahl-der-woche.py [--kw 2026-W51] [--thema <schluessel>] [--liste]

Wählt pro Kalenderwoche eine Kennzahl aus daten/gesellschaften.json, daten/sfcr.json (über
gesellschaften.json) und daten/gdv.json und schreibt sie nach daten/zahl-der-woche.json
(Archiv aller Wochen). Ein Thema kommt erst wieder dran, wenn alle anderen einmal dran waren.

Jeder Eintrag enthält: Zahl, Überschrift, kurze Erklärung, zwei Sätze für Paul und Paula im
Podcast, einen LinkedIn-Post als Entwurf und die Quelle mit Jahr. Regel der Datenbank:
keine Zahl ohne Quelle und Jahr. Kleine Gesellschaften (unter den Mindestbeiträgen) bleiben
bei Ranglisten außen vor, damit keine Ausreißer die Zahl der Woche stellen.
"""
import json, os, sys, datetime, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://versicherungs-news-kompakt.de"
D = json.load(open(os.path.join(ROOT, "daten/gesellschaften.json"), encoding="utf-8"))
GDV = json.load(open(os.path.join(ROOT, "daten/gdv.json"), encoding="utf-8"))
G = [g for g in D["gesellschaften"] if g.get("geschaeftstaetig", True)]
Q = D["quellen"]
J = "2025"
VJ = "2024"


def de(x, n=1):
    s = f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s


def mio(x):
    return f"{de(x / 1000, 1)} Mrd. Euro" if x >= 1000 else f"{de(x, 0)} Mio. Euro"


def seite(g):
    return f"{SITE}/versicherer/gesellschaft/{g['id']}/"


def quelle_st():
    q = Q["st2025"]
    return {"titel": q["titel"], "url": q["url"], "jahr": 2025}


def zweig_wert(g, z, k, j=J):
    return ((g.get("zweige", {}).get(z) or {}).get(j) or {}).get(k)


def top_nach_beitrag(z, n):
    cand = [g for g in G if zweig_wert(g, z, "verd_bbe")]
    return sorted(cand, key=lambda g: -zweig_wert(g, z, "verd_bbe"))[:n]


# ---------------------------------------------------------------- Themen
def cr_sparte(z, name, beste=True, n=20):
    def f():
        top = [g for g in top_nach_beitrag(z, n) if zweig_wert(g, z, "combined_ratio_brutto") is not None]
        if len(top) < 5:
            return None
        g = sorted(top, key=lambda g: zweig_wert(g, z, "combined_ratio_brutto"), reverse=not beste)[0]
        cr = zweig_wert(g, z, "combined_ratio_brutto")
        vj = zweig_wert(g, z, "combined_ratio_brutto", VJ)
        wort = "niedrigste" if beste else "höchste"
        vjt = f" (Vorjahr {de(vj)} Prozent)" if vj else ""
        lage = "Von 100 Euro Beitrag blieben also rund {} Euro übrig, bevor Kapitalerträge dazukommen.".format(de(100 - cr, 0)) if cr < 100 else "Für 100 Euro Beitrag gingen also rund {} Euro für Schäden und Kosten drauf.".format(de(cr, 0))
        return dict(
            zahl=f"{de(cr)} %",
            titel=f"{name}: {g['name']} mit der {wort}n Combined Ratio",
            text=f"Unter den {n} beitragsstärksten {name}-Versicherern hatte {g['name']} 2025 mit {de(cr)} Prozent die {wort} Brutto-Combined-Ratio{vjt}. {lage}",
            podcast=[("Paula", f"Unsere Zahl der Woche: {de(cr)} Prozent. Das ist die {wort} Combined Ratio in der Sparte {name} unter den {n} größten Anbietern."),
                     ("Paul", f"Sie gehört {g['name']}. {lage} Alle Werte stehen auf unserer Webseite in der Versicherer-Datenbank.")],
            link=seite(g), quelle=quelle_st(),
            hinweis="Combined Ratio = Schadenquote + Kostenquote (brutto), berechnet aus BaFin-Tabellen.")
    return f


def wachstum_su():
    cand = [g for g in G if g["typ"] == "schaden_unfall" and (g["jahre"].get(J) or {}).get("verd_bbe", 0) >= 500
            and (g["jahre"].get(J) or {}).get("wachstum_verd_bbe") is not None
            and g["jahre"][J]["wachstum_verd_bbe"] <= 50]  # größere Sprünge sind meist Bestandsübertragungen
    if not cand:
        return None
    g = max(cand, key=lambda g: g["jahre"][J]["wachstum_verd_bbe"])
    w = g["jahre"][J]["wachstum_verd_bbe"]; b = g["jahre"][J]["verd_bbe"]
    m = D["markt"]["schaden_unfall"]
    mw = (m[J]["verd_bbe"] / m[VJ]["verd_bbe"] - 1) * 100
    return dict(
        zahl=f"+{de(w)} %",
        titel=f"{g['name']} wächst am schnellsten",
        text=f"Ohne Sondereffekte wie Bestandsübertragungen ist kein Schaden- und Unfallversicherer mit mehr als 500 Mio. Euro Beitrag 2025 stärker gewachsen als {g['name']}: plus {de(w)} Prozent auf {mio(b)} verdiente Beiträge. Der Markt insgesamt legte um {de(mw)} Prozent zu.",
        podcast=[("Paul", f"Zahl der Woche: plus {de(w)} Prozent. So stark sind die Beiträge bei {g['name']} 2025 gewachsen."),
                 ("Paula", f"Das ist Platz eins unter den Schaden- und Unfallversicherern mit mehr als 500 Millionen Euro Beitrag. Der Markt insgesamt kam auf {de(mw)} Prozent.")],
        link=seite(g), quelle=quelle_st(), hinweis="Wachstum der verdienten Brutto-Beiträge gegenüber 2024; Sprünge über 50 Prozent (meist Bestandsübertragungen oder Umstrukturierungen) ausgenommen.")


def solvenz(hoch=True):
    def f():
        cand = [g for g in G if g.get("solvenz") and g["solvenz"].get("quote") and (g["jahre"].get(J) or {}).get("verd_bbe", 0) >= 300]
        if len(cand) < 10:
            return None
        g = sorted(cand, key=lambda g: g["solvenz"]["quote"], reverse=hoch)[0]
        s = g["solvenz"]; q = s["quote"]
        wort = "höchste" if hoch else "niedrigste"
        return dict(
            zahl=f"{de(q, 0)} %",
            titel=f"{g['name']}: {wort} Solvenzquote",
            text=f"{g['name']} meldet zum {s['stichtag'][8:10]}.{s['stichtag'][5:7]}.{s['stichtag'][:4]} eine Solvenzquote von {de(q, 0)} Prozent, die {wort} unter {len(cand)} erfassten Gesellschaften mit mehr als 300 Mio. Euro Beitrag. Gefordert sind mindestens 100 Prozent." + (f" Ohne Volatilitätsanpassung und Übergangsmaßnahmen sind es {de(s['quote_ohne_va'], 0)} Prozent." if s.get("quote_ohne_va") else ""),
            podcast=[("Paula", f"Unsere Zahl der Woche: {de(q, 0)} Prozent Solvenzquote bei {g['name']}."),
                     ("Paul", f"Das ist der {wort} Wert unter den {len(cand)} größeren Gesellschaften in unserer Datenbank. Die Aufsicht verlangt mindestens 100 Prozent.")],
            link=seite(g), quelle={"titel": s["quelle"]["titel"], "url": s["quelle"]["url"], "jahr": s["jahr"]},
            hinweis="Solvenzquote laut SFCR-Bericht der Gesellschaft.")
    return f


def beschwerden_leben():
    cand = []
    for g in G:
        b = ((g.get("beschwerden") or {}).get("Leben") or {}).get(J)
        if b and b.get("bestand", 0) >= 1_000_000 and b.get("je_100000") is not None:
            cand.append((b["je_100000"], g, b))
    if len(cand) < 5:
        return None
    v, g, b = min(cand, key=lambda t: t[0])
    q = Q.get("bs2025", {})
    return dict(
        zahl=de(v, 2),
        titel=f"{g['name']}: die wenigsten Beschwerden in Leben",
        text=f"Auf 100.000 Verträge kamen bei {g['name']} 2025 nur {de(v, 2)} Beschwerden bei der BaFin ({de(b['beschwerden'], 0)} Beschwerden bei {de(b['bestand'] / 1e6, 1)} Mio. Verträgen). Das ist der beste Wert unter {len(cand)} Lebensversicherern mit mehr als einer Million Verträgen.",
        podcast=[("Paul", f"Zahl der Woche: {de(v, 2)}. So viele Beschwerden je 100.000 Verträge gab es 2025 bei {g['name']} in der Lebensversicherung."),
                 ("Paula", f"Das ist der niedrigste Wert unter den {len(cand)} großen Lebensversicherern in der BaFin-Beschwerdestatistik.")],
        link=seite(g), quelle={"titel": q.get("titel", "BaFin-Beschwerdestatistik 2025"), "url": q.get("url", ""), "jahr": 2025},
        hinweis="Beschwerden je 100.000 Verträge, berechnet aus der BaFin-Beschwerdestatistik.")


def direktvertrieb_kfz():
    v = GDV["vertriebswege"]; s = v["sparten"]["kfz"]; i = v["wege"].index("direktvertrieb")
    a, b = s[str(v["jahr"])][i], s[str(v["vorjahr"])][i]
    q = GDV["quelle"]
    return dict(
        zahl=f"{de(a)} %",
        titel="Jeder fünfte neue Kfz-Vertrag kommt direkt",
        text=f"{de(a)} Prozent des Neugeschäfts in der Kfz-Versicherung liefen {v['jahr']} über den Direktvertrieb ({v['vorjahr']}: {de(b)} Prozent). In der Lebensversicherung sind es nur {de(v['sparten']['leben'][str(v['jahr'])][i])} Prozent.",
        podcast=[("Paula", f"Zahl der Woche: {de(a)} Prozent. So viel vom Neugeschäft in der Kfz-Versicherung lief {v['jahr']} direkt, ohne Vermittler."),
                 ("Paul", f"In der Lebensversicherung sind es gerade einmal {de(v['sparten']['leben'][str(v['jahr'])][i])} Prozent. Beim Auto vergleichen und schließen die Kunden eben selbst ab.")],
        link=f"{SITE}/versicherer/sparten/", quelle={"titel": q["titel"], "url": q["url"], "jahr": v["jahr"]},
        hinweis="Anteil am Neugeschäft laut GDV, nur Gesamtmarkt.")


def storno_leben():
    m = D["markt"]["leben"]; a, b = m[J]["stornoquote"], m[VJ]["stornoquote"]
    return dict(
        zahl=f"{de(a)} %",
        titel="Stornoquote der Lebensversicherer steigt",
        text=f"Die Stornoquote der Lebensversicherer lag 2025 bei {de(a)} Prozent nach {de(b)} Prozent im Vorjahr. Gleichzeitig stiegen die verdienten Beiträge auf {mio(m[J]['verd_bbe'])}.",
        podcast=[("Paul", f"Zahl der Woche: {de(a)} Prozent. So hoch war 2025 die Stornoquote in der Lebensversicherung, nach {de(b)} Prozent ein Jahr davor."),
                 ("Paula", "Mehr Kunden steigen also vorzeitig aus. Mit dem Start der neuen privaten Altersvorsorge lohnt es sich, diese Zahl im Blick zu behalten.")],
        link=f"{SITE}/versicherer/sparten/leben/", quelle=quelle_st(), hinweis="Marktwert BaFin-Statistik, alle Lebensversicherer.")


RL = {l["slug"]: l for l in json.load(open(os.path.join(ROOT, "daten/ranglisten.json"), encoding="utf-8"))["ranglisten"]}


def rangliste(slug, ende=False, kurz=None):
    """Platz 1 (oder letzter Platz) einer Rangliste aus daten/ranglisten.json als Zahl der Woche."""
    def f():
        l = RL.get(slug)
        if not l or len(l["rangliste"]) < 10:
            return None
        e = l["rangliste"][-1] if ende else l["rangliste"][0]
        n = len(l["rangliste"]); w = e["wert"]; bez = l["bezeichnung"]; thema = kurz or l["thema"]
        if "wachstum" in slug:
            bez = "Beitragswachstum"
        art_ein, art_die = ("ein", "das") if "wachstum" in slug else ("eine", "die")
        beschw = slug.startswith("beschwerden-")
        if beschw:
            zahl = de(w, 2); einheit = f"{de(w, 2)} Beschwerden je 100.000 Verträge"
            sprech = f"{de(w, 2)} Beschwerden je 100.000 Verträge"
            q = Q.get("bs2025", {}); quelle = {"titel": q.get("titel", "BaFin-Beschwerdestatistik 2025"), "url": q.get("url", ""), "jahr": l["jahr"]}
        else:
            zahl = (f"+{de(w)} %" if w > 0 else f"{de(w)} %") if "wachstum" in slug else f"{de(w, 0 if 'solvenz' in slug else 1)} %"
            einheit = f"{art_ein} {bez} von {zahl}"; sprech = f"{bez} von {zahl.replace('%', 'Prozent').lstrip('+')}"
            quelle = quelle_st()
        gut = not ende  # Platz 1 ist immer der beste Wert
        platz = "Platz eins" if not ende else "den letzten Platz"
        titel = f"{thema}: {e['name']} " + ("vorn" if not ende else "am Ende") + f" bei {bez}"
        markt = l.get("markt")
        mtext = f" Der Marktwert liegt bei {de(markt, 2 if beschw else 1)}{'' if beschw else ' Prozent'}." if markt is not None else ""
        vj = e.get("vorjahr")
        vtext = f" Im Vorjahr waren es {de(vj, 2 if beschw else 1)}{'' if beschw else ' Prozent'}." if vj is not None and not beschw and "wachstum" not in slug else ""
        extra = f" ({de(e['beschwerden'], 0)} {'Beschwerde' if e['beschwerden'] == 1 else 'Beschwerden'} bei {de(e['bestand'] / 1e6, 1)} Mio. Verträgen)" if beschw and e.get("bestand") else ""
        return dict(
            zahl=zahl, titel=titel,
            text=f"{e['name']} kommt {l['jahr']} auf {einheit}{extra} und belegt damit {platz} unter {n} Gesellschaften in unserer Rangliste „{l['titel']}“.{vtext}{mtext} Auswahl: {l['auswahl']}.",
            podcast=[("Paul", f"Zahl der Woche: {zahl.replace('%', 'Prozent')}. " + (f"So wenige Beschwerden je 100.000 Verträge hatte {e['name']} {l['jahr']}." if beschw else f"Das ist {art_die} {bez} von {e['name']} im Jahr {l['jahr']}.")),
                     ("Paula", f"Damit belegt {e['name']} {platz} unter {n} Gesellschaften in dieser Rangliste." + (f" Der Markt liegt bei {de(markt, 2 if beschw else 1)}{'' if beschw else ' Prozent'}." if markt is not None else "") + ("" if gut else " Ein Wert, den man im Blick behalten sollte."))],
            link=l["seite"], quelle=quelle, hinweis=l["erlaeuterung"])
    return f


THEMEN = {
    "cr-kfz-haftpflicht-beste": cr_sparte("kfz_haftpflicht", "Kfz-Haftpflicht", True),
    "wachstum-schaden-unfall": wachstum_su(),
    "solvenz-hoechste": solvenz(True),
    "cr-wohngebaeude-hoechste": cr_sparte("wohngebaeude", "Wohngebäude", False),
    "beschwerden-leben": beschwerden_leben(),
    "direktvertrieb-kfz": direktvertrieb_kfz(),
    "cr-kfz-kasko-beste": cr_sparte("kfz_sonstige", "Kfz-Kasko", True),
    "solvenz-niedrigste": solvenz(False),
    "storno-leben": storno_leben(),
    "cr-hausrat-beste": cr_sparte("hausrat", "Hausrat", True),
    # aus den Ranglisten (daten/ranglisten.json)
    "rl-leben-nettoverzinsung": rangliste("leben-nettoverzinsung", kurz="Lebensversicherer"),
    "rl-beschwerden-kfz": rangliste("beschwerden-kfz", kurz="Kfz"),
    "rl-kranken-abschlusskosten": rangliste("kranken-abschlusskostenquote", kurz="Private Krankenversicherer"),
    "rl-unfall-cr": rangliste("unfall-combined-ratio", kurz="Unfallversicherung"),
    "rl-leben-storno": rangliste("leben-stornoquote", kurz="Lebensversicherer"),
    "rl-kranken-nettoverzinsung": rangliste("kranken-nettoverzinsung", kurz="Private Krankenversicherer"),
    "rl-rechtsschutz-cr": rangliste("rechtsschutz-combined-ratio", kurz="Rechtsschutz"),
    "rl-leben-abschlusskosten": rangliste("leben-abschlusskostenquote", kurz="Lebensversicherer"),
    "rl-beschwerden-kranken": rangliste("beschwerden-kranken", kurz="Private Krankenversicherer"),
    "rl-haftpflicht-cr": rangliste("haftpflicht-combined-ratio", kurz="Allgemeine Haftpflicht"),
    "rl-kranken-wachstum": rangliste("kranken-wachstum", kurz="Private Krankenversicherer"),
    "rl-beschwerden-rechtsschutz": rangliste("beschwerden-rechtsschutz", kurz="Rechtsschutz"),
}


def berechne(key):
    t = THEMEN[key]
    return t() if callable(t) else t


def linkedin(e):
    return (f"Zahl der Woche: {e['zahl']}\n\n{e['titel']}.\n\n{e['text']}\n\n"
            f"Quelle: {e['quelle']['titel']} ({e['quelle']['jahr']}). Alle Kennzahlen je Gesellschaft: {e['link']}\n\n"
            "Mehr dazu montags bis freitags um 6:30 Uhr im Podcast Versicherungs News Kompakt.\n\n"
            "#Versicherung #Versicherungswirtschaft #ZahlDerWoche")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kw"); ap.add_argument("--thema"); ap.add_argument("--liste", action="store_true")
    a = ap.parse_args()
    if a.liste:
        for k in THEMEN:
            e = berechne(k); print(k, "->", e["zahl"] + " | " + e["titel"] if e else "(keine Daten)")
        return
    heute = datetime.date.today().isocalendar()
    kw = a.kw or f"{heute[0]}-W{heute[1]:02d}"
    pfad = os.path.join(ROOT, "daten/zahl-der-woche.json")
    arch = json.load(open(pfad, encoding="utf-8")) if os.path.exists(pfad) else {"beschreibung": "Zahl der Woche, je Kalenderwoche ein Eintrag (erzeugt mit tools/zahl-der-woche.py).", "wochen": []}
    arch["wochen"] = [w for w in arch["wochen"] if w["kw"] != kw]
    benutzt = [w["thema"] for w in arch["wochen"]]
    if a.thema:
        key = a.thema
    else:
        offen = [k for k in THEMEN if k not in benutzt] or [k for k in THEMEN if k != (benutzt[-1] if benutzt else None)]
        key = next(k for k in offen if berechne(k))
    e = berechne(key)
    if not e:
        sys.exit(f"Thema {key}: keine Daten")
    e = {"kw": kw, "thema": key, **e}
    e["podcast"] = [{"sprecher": s, "text": t} for s, t in e["podcast"]]
    e["linkedin"] = linkedin(e)
    e["erstellt"] = datetime.date.today().isoformat()
    arch["wochen"].append(e)
    arch["wochen"].sort(key=lambda w: w["kw"])
    json.dump(arch, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(e, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
