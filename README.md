# Pričamo – Kroatisch lernen

Vokabeltrainer Kroatisch ↔ Deutsch für das iPhone (läuft auch in jedem anderen Browser).

- Karten von A1 bis B2 mit Beispielsätzen, nach Stufe und Thema filterbar
- Konjugation: Formen eintippen oder Grundform erkennen
- Die sieben Fälle: Lückensätze, Formen eintippen, Fall erkennen
- Quiz, Regeln, Statistik, eigene Karten
- Läuft offline und aktualisiert sich von selbst, sobald eine neue Version online ist

## Auf dem iPhone installieren

Link in **Safari** öffnen, auf **Teilen** tippen, dann auf **Zum Home-Bildschirm**.

Lernstand, eigene Karten und KI-Schlüssel bleiben auf dem Gerät. Unter Einstellungen › Sicherung lässt sich eine Datei speichern und wieder einspielen.

## Neue Karten per KI ausfüllen

Einstellungen › KI: eigenen kostenlosen Schlüssel von Groq oder Gemini eintragen. **Schlüssel gehören nie in dieses Repository.**

## Aufbau

- `daten/` – Karten (`a1.txt` …), Verben (`a1v.txt` …), Fälle und Regeln als einfache Textdateien, Felder mit `|` getrennt
- `src/app.html` – die App, `src/sw.js` – Offline-Betrieb, `src/statisch/` – Schriften und Symbole
- `build.py` – prüft die Daten, erzeugt die Konjugationen und baut alles nach `docs/` (`python3 build.py`)
- `docs/` – die fertige App, wird von GitHub Pages ausgeliefert (Branch `main`, Ordner `/docs`)

Im Code heißt das Feld für das kroatische Wort `es`, weil die App aus einer Spanisch-Vorlage entstanden ist.

Schriften: Archivo und Atkinson Hyperlegible, SIL Open Font License (siehe `docs/OFL-*.txt`).
