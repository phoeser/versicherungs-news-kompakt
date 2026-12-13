# Kundenzahlen je Gesellschaft

`kunden.tsv`: eine Zeile je Gesellschaft (id wie in daten/gesellschaften.json), nur wenn die Gesellschaft selbst eine Kundenzahl veröffentlicht (Geschäftsbericht, Pressemitteilung).
Spalten: id, kunden (ganze Zahl), jahr (Stichtag/Geschäftsjahr), art (Kunden, Mitglieder, Versicherte), url, titel, datum (JJJJ-MM-TT).
Keine Schätzung, keine Konzernzahl auf eine Einzelgesellschaft umgelegt. Vertragszahlen gehören nicht hierher.
Danach: `python3 tools/import-bafin.py && node tools/build-versicherer.mjs`.
