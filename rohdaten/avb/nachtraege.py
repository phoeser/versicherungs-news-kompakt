# Wendet die Korrekturen aus nachtraege.json auf die erfassten Tarife an (Aufruf in jedem *-erfassung.py vor dem Schreiben).
import json, os

def anwenden(tarife):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nachtraege.json"), encoding="utf-8") as f:
        N = json.load(f)["tarife"]
    for t in tarife:
        n = N.get(t["id"])
        if not n: continue
        # Kopien, weil mehrere Tarife dieselbe Quelle teilen können
        if "quelle" in n: t["quelle"] = {**t["quelle"], **n["quelle"]}
        if "hinweis" in n: t["hinweis"] = n["hinweis"]
        for k, e in n.get("kriterien", {}).items():
            if k not in t["kriterien"]: raise SystemExit(f"nachtraege.json: {t['id']} hat kein Kriterium {k}")
            t["kriterien"][k] = e
        print("Nachtrag angewendet:", t["id"])
    return tarife
