# Kurzvideos aus Podcastfolgen

Hochformat-Videos (1080 × 1920, 9:16) für LinkedIn, Instagram Reels, TikTok und YouTube Shorts.

1. Ausschnitt in `daten/kurzvideos.json` eintragen: `folge`, `von`/`bis` (Zeilennummern im Skript `daten/skripte/folge-NN.txt`), `hook` (große Überschrift) und `unterzeile`. 30–60 Sekunden sind ideal (etwa zwei bis vier Skriptzeilen).
2. Bauen: `python3 tools/kurzvideo.py daten/kurzvideos.json [clip-id]` (Vorschaubilder: `--vorschau`, anderer Ordner: `--out pfad`).
3. Ergebnis: `kurzvideos/<id>.mp4` und `<id>.srt` (nicht im Repo, Ordner ist in .gitignore).

Wie die Untertitel zeitlich passen: Das Tool erkennt Sprecherwechsel Paula/Paul an der Tonhöhe und gleicht sie mit den Skriptzeilen ab. Passt die Zahl nicht, bricht es ab. Innerhalb einer Zeile werden die Wörter an den Sprechpausen ausgerichtet. Voraussetzung ist also ein Skript, das genau dem gesprochenen Text entspricht (ab Folge 3 der Fall). Für Folge 0 bis 2 gibt es kein Skript im Repo.

Benötigt: ffmpeg und Python mit numpy, scipy, pillow. Schrift: Inter (Fallback DejaVu Sans).
