# Korrekturen und Prüfvermerk im AVB-Check

Meldungen kommen über https://versicherungs-news-kompakt.de/avb/korrektur/ als E-Mail an kontakt@. Das Formular speichert nichts.

Ablauf je Meldung:

1. Behauptung am Bedingungswerk prüfen (Fundstelle). Ohne Beleg keine Änderung, egal wer schreibt.
2. Lesefehler von uns: Wert in `daten/avb/tarife-<sparte>.json` ändern und in `daten/avb/korrekturen.json` unter `korrekturen` eintragen:
   `{ "datum": "2027-01-15", "tarif": "<tarif-id>", "kriterium": "<kriterium-id>", "vorher": "nein", "nachher": "ja", "von": "Versicherer" }`
   (`von`: "Versicherer", "Leser" oder "eigene Prüfung"; nie Namen oder E-Mail-Adressen eintragen)
3. Neue Fassung: zuerst `node tools/fassungen.mjs sichern <tarif-id>`, dann neu erfassen (siehe Änderungsmelder).
4. Hat ein Versicherer alle Angaben eines Tarifs schriftlich gegengelesen, unter `bestaetigt` eintragen: `"<tarif-id>": "2027-01-15"`. Das ändert nichts am Score.
5. Betrifft es eine Platzierung in `daten/avb/auswertung-<jahr>.json`, dort Wert und `korrekturen` ergänzen: `{ "datum": "…", "text": "…" }`.
6. `node tools/build-avb.mjs && node tools/build-versicherer.mjs`

Die Jahresauswertung ist eingefroren. Neue Ausgabe im Dezember: `node tools/auswertung-einfrieren.mjs 2028 2027-12-31`.
