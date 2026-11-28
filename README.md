# KodiniTools Support-Chatbot

Support-Chatbot für [kodinitools.com](https://kodinitools.com). Er beantwortet Fragen zur Bedienung und Technik der veröffentlichten Tools auf Deutsch und Englisch, ausschließlich aus einer geprüften Wissensbasis. Er informiert nur und führt keine Aktionen in den Tools aus.

**Stand: Etappe 1** – Wissensbasis und Importwerkzeug. Suche (Etappe 2), Chat-Server mit Admin-Seite (Etappe 3) und Widget (Etappe 4) folgen.

## Aufbau

```
kb/sources.json          Quellmanifest: Tools, Aliase, öffentliche URLs, erlaubte Quelldateien, Fakten mit Prüfregeln
kb/sections/<tool>.json  Abschnitte je Tool (DE/EN): Besuchertext + interne Nachweise (Repo, Commit, Pfad)
src/kb/                  Schema, Laden, Regelprüfung (keine internen Details im Besuchertext)
src/import/              Lesender Repo-Zugriff, Änderungserkennung, Faktenprüfung (Repo + Live), Prüfbericht
src/export/              Export der freigegebenen Abschnitte nach SQLite mit FTS5-Index
src/cli/kb.ts            Kommandozeile
scripts/                 Einmalige Hilfsskripte für die Erstfassung (nicht für den Betrieb)
```

## Befehle

Voraussetzung: Node.js ≥ 22.13 (nutzt das eingebaute `node:sqlite`).

```bash
npm ci
npm run kb:validate                                  # Schema- und Regelprüfung
REPOS_DIR=/pfad/zu/den/klonen npm run kb:check        # Änderungen + Fakten gegen die Repos prüfen
npm run kb:check -- --repos /pfad --live             # zusätzlich öffentliche Seiten lesend abgleichen
npm run kb:check -- --repos /pfad --mark --save-state  # Abweichende Abschnitte sperren, Stand speichern
npm run kb:approve -- <abschnitt-id|tool_id> --by kodini
npm run kb:export                                    # nur freigegebene Abschnitte -> out/kb.sqlite
npm test && npm run typecheck && npm run lint
```

`REPOS_DIR` enthält lokale Klone der Tool-Repos unter ihrem Namen (z. B. `Audiokonverter/`). Das Importwerkzeug liest nur, baut nichts und schreibt nie in diese Repos.

## Ablauf einer Aktualisierung

1. `kb:check` (wöchentlich und nach Tool-Updates) erzeugt `out/pruefbericht-<datum>.md`: geänderte Quelldateien, Faktenabweichungen (Repo und Live), betroffene Abschnitte, Regelverstöße.
2. Betroffene Abschnitte werden angepasst. Jede Textänderung macht eine frühere Freigabe ungültig (Hash).
3. Kodini gibt frei (`kb:approve`).
4. `kb:export` erzeugt die SQLite-Datei für den Chat-Server. Sie enthält keine Nachweise, Prüfnotizen oder Repo-Namen.

## Regeln für Besuchertexte

- Nur Fakten mit Nachweis im Code; nichts erfinden (Formate, Limits, Funktionen, Datenverarbeitung).
- Echte Button-Beschriftungen, nummerierte Schritte, Anrede „Sie“, ß.
- Je Tool transparent: was im Browser, was auf dem Server passiert.
- Nie: Video-Cutter, private PDF-Editor-Variante, Admin-Funktionen, Ports, Pfade, Konfiguration, Zugangsdaten, Repo-Links, externe Links.
