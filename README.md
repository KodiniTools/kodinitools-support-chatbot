# KodiniTools Support-Chatbot

Support-Chatbot für [kodinitools.com](https://kodinitools.com). Er beantwortet Fragen zur Bedienung und Technik der veröffentlichten Tools auf Deutsch und Englisch, ausschließlich aus einer geprüften Wissensbasis. Er informiert nur und führt keine Aktionen in den Tools aus.

**Stand: Etappe 3** – Wissensbasis, Importwerkzeug, Suche und Chat-Server mit Admin-Seite. Das Widget (Etappe 4) folgt.

## Aufbau

```
kb/sources.json          Quellmanifest: Tools, Aliase, öffentliche URLs, erlaubte Quelldateien, Fakten mit Prüfregeln
kb/sections/<tool>.json  Abschnitte je Tool (DE/EN): Besuchertext + interne Nachweise (Repo, Commit, Pfad)
kb/sections/<tool>.extra.json   Ergänzungen aus Oberflächentexten und Code (Tools ohne eigene FAQ)
kb/sections/<tool>.import.json  Automatisch übernommene FAQ- und Blog-Texte (nicht von Hand ändern)
kb/text-sources.json     Quellen für den Textimport: Blog-Verzeichnisse, FAQ-Dateien je Tool, skip-Liste
src/kb/                  Schema, Laden, Regelprüfung (keine internen Details im Besuchertext)
src/import/              Lesender Repo-Zugriff, Änderungserkennung, Faktenprüfung (Repo + Live), Prüfbericht
src/export/              Export der freigegebenen Abschnitte nach SQLite mit FTS5-Index
src/search/              Suche in kb.sqlite (Tool-Erkennung, Volltext, Rückfrage)
src/chat/                Chat-Server: Prompt, Modelladapter, Antwortprüfung, Budget, Grenzen, Admin-Seite
src/cli/                 Kommandozeilen (kb.ts, server.ts, admin-hash.ts, chat-eval.ts)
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
npm run kb:import-texts -- --repos /pfad             # FAQ- und Blog-Texte neu übernehmen -> out/textimport-<datum>.md
npm run kb:approve -- <abschnitt-id|tool_id> --by kodini
npm run kb:export                                    # nur freigegebene Abschnitte -> out/kb.sqlite
npm run kb:search -- "Wie groß darf ein Video sein?" --lang de [--page videokonverter] [--db out/kb.sqlite]
npm run kb:search-eval                               # Testfragen aus kb/search-questions.json (inkl. Entwürfe)
npm test && npm run typecheck && npm run lint
```

`REPOS_DIR` enthält lokale Klone der Tool-Repos unter ihrem Namen (z. B. `Audiokonverter/`). Das Importwerkzeug liest nur, baut nichts und schreibt nie in diese Repos.

## Ablauf einer Aktualisierung

1. `kb:import-texts` übernimmt geänderte FAQ- und Blog-Texte. Unveränderte Abschnitte behalten ihre Freigabe; geänderte werden wieder Entwurf. Einträge mit Regelverstoß (z. B. Admin-Funktionen, ausgeschlossene Tools, Zugangsdaten-Begriffe) werden verworfen. Mögliche Widersprüche zum Code (Text sagt „nur im Browser“, Tool arbeitet aber auf dem Server; Größenangaben ohne geprüften Fakt) stehen als Prüfhinweis im Bericht und im Abschnitt. Abschnitte mit Prüfhinweis werden bei `kb:approve <tool_id>` übersprungen und nur einzeln per ID freigegeben. Prüfhinweise werden am Code geklärt und in `checked` von `kb/text-sources.json` festgehalten: `ok` (Text stimmt) oder `korrigiert` mit dem Text nach Code-Stand, den der Bot verwendet, bis die Website angepasst ist. Ändert sich der Quelltext später (`source_hash`), meldet der Import die Prüfung erneut. Falsche Einträge ohne Korrektur kommen in die `skip`-Liste.
2. `kb:check` (wöchentlich und nach Tool-Updates) erzeugt `out/pruefbericht-<datum>.md`: geänderte Quelldateien, Faktenabweichungen (Repo und Live), betroffene Abschnitte, Regelverstöße.
3. Betroffene Abschnitte werden angepasst. Jede Textänderung macht eine frühere Freigabe ungültig (Hash).
4. Kodini gibt frei (`kb:approve`).
5. `kb:export` erzeugt die SQLite-Datei für den Chat-Server. Sie enthält keine Nachweise, Prüfnotizen oder Repo-Namen.

## Suche (src/search)

Der Chat-Server sucht in `kb.sqlite` (nur Lesezugriff):

1. **Tool-Erkennung** über Namen und Aliase; bei überlappenden Aliasen gewinnt der längere („Moderner Musikplayer“ vor „Musikplayer“). Allgemeine Begriffe wie „Tools“ oder „KodiniTools“ führen zuerst zur Startseite.
2. **Volltextsuche** (FTS5, BM25). Index und Anfrage werden gleich gefaltet (Größe = Groesse = Grösse = Grosse), Stoppwörter entfallen, Wörter werden leicht gestemmt und als Präfix gesucht. Name und Aliase des Tools sind je Abschnitt mitindexiert. Treffer werden mit der Abdeckung der Suchbegriffe gewichtet (seltene Begriffe zählen mehr).
3. **Ergebnis:** `answer` (Abschnitte eines oder mehrerer genannter Tools), `clarify` (ohne genanntes Tool liegen mehrere Tools gleichauf, der Bot fragt nach dem Tool) oder `none` (nichts passt; der Bot verweist auf Übersicht und Kontaktformular). Auf einer Tool-Seite (`pageTool`) gilt eine Frage ohne Tool-Namen diesem Tool.

`kb/search-questions.json` enthält DE/EN-Testfragen mit erwartetem Ergebnis. `npm test` prüft sie gegen die aktuelle Wissensbasis.

## Chat-Server (src/chat)

Ein Node-Dienst ohne Framework, nur auf `127.0.0.1`, gedacht für den Betrieb hinter NGINX unter `/chat-api/`.

```bash
npm run kb:export                                         # out/kb.sqlite (nur freigegebene Abschnitte)
printf '%s' '<passwort>' | npm run --silent chat:admin-hash # Wert für ADMIN_PASSWORD_HASH
ANTHROPIC_API_KEY=… ADMIN_PASSWORD_HASH=… npm run chat:server
npm run chat:eval                                         # zeigt nur die Kostenschätzung
ANTHROPIC_API_KEY=… npm run chat:eval -- --yes --limit 10 # echte Antworten -> out/chat-eval-<datum>.md
```

Ohne `ANTHROPIC_API_KEY` läuft der Server im Vorschaumodus: Er gibt die gefundenen Abschnitte ohne Modell wieder (keine Kosten). Umgebungsvariablen: siehe `src/chat/config.ts` und `.env.example`.

**Schnittstelle**

- `POST /chat-api/chat` mit `{ "question": "…", "lang": "de", "page_tool": "videokonverter", "history": [{ "q": "…", "a": "…" }] }`. Antwort als Server-Sent Events: `meta` (Ergebnisart, Tool mit Verarbeitungsort, Quellen), `delta` (Textteil), `replace` (Antwort ersetzen, z. B. nach Prüfungstreffer oder Fehler), `done`. Der Verlauf liegt nur im Browser (sessionStorage) und wird als Daten mitgeschickt.
- `GET /chat-api/health`
- `GET /chat-api/admin` (Basic Auth, Nutzer `kodini`): Modellwahl Opus/Sonnet/Haiku, Monatsbudget, Zähler des Monats, Umfang der geladenen Wissensbasis (Abschnitte gesamt und je Sprache, Tools, Version, Exportzeit; beim Start aus `kb.sqlite` gezählt), Fragen ohne Treffer mit Knopf „Protokoll leeren“ (`POST /chat-api/admin/misses/clear`).

**Ablauf je Frage**

1. Prüfung: höchstens 500 Zeichen, 10 Fragen je Minute und 60 je Tag pro Adresse (nur als Tageshash im Speicher), erlaubter Origin.
2. Suche. Rückfrage oder kein Treffer: feste Antwort ohne Modellaufruf. Nennt eine Folgefrage kein Tool, gilt das zuletzt genannte.
3. Budget: Die geschätzten Kosten werden vor dem Aufruf reserviert. Reicht das Monatsbudget (Standard 25 $) nicht, kommt eine Hinweisantwort mit Startseite und Kontaktformular.
4. Modell (Standard Claude Sonnet 5.5, auf der Admin-Seite umstellbar, `effort: low`, Zeitlimit 20 s): fester, zwischengespeicherter Systemtext; Tool-Angaben, Abschnitte, Verlauf und Frage stehen als gekennzeichnete Daten in der Nachricht.
5. Antwortprüfung beim Streamen: Text geht nur bis zur letzten Wortgrenze raus. Links zu anderen Domains als kodinitools.com werden entfernt. Gesperrte Begriffe aus dem Manifest und interne Details (Ports, Pfade, Infrastruktur, Zugangsdaten, E-Mail) brechen die Antwort ab und ersetzen sie.
6. Zähler: Fragen, Ergebnisart, Tool, Fehlerart, Tokens, Kosten je Monat in `STATE_FILE`. Antworten werden nicht gespeichert.
7. Fragen ohne Treffer: Fragetext, Sprache, Tool-Seite und Zeit in `MISS_LOG_FILE`, ohne IP-Adresse und Verlauf. E-Mail-Adressen und Ziffernfolgen ab 6 Stellen werden vorher unkenntlich gemacht. Löschung nach `MISS_LOG_DAYS` Tagen (Standard 30, stündliche Prüfung), höchstens 2.000 Einträge. Gehört in die Datenschutzerklärung.

## Regeln für Besuchertexte

- Nur Fakten mit Nachweis im Code; nichts erfinden (Formate, Limits, Funktionen, Datenverarbeitung).
- Echte Button-Beschriftungen, nummerierte Schritte, Anrede „Sie“, ß.
- Je Tool transparent: was im Browser, was auf dem Server passiert.
- Nie: Video-Cutter, private PDF-Editor-Variante, Admin-Funktionen, Ports, Pfade, Konfiguration, Zugangsdaten, Repo-Links, externe Links.
- Importierte FAQ- und Blog-Texte bleiben im Wortlaut der Quelle (teils „du“). Sie dienen dem Bot als Wissen; seine Antworten formuliert er selbst in der Sie-Form.

## Betrieb auf dem Server

Einrichtung, Aktualisierung und Rücknahme auf dem VPS: [deploy/DEPLOY.md](deploy/DEPLOY.md) (PM2-Konfiguration `deploy/ecosystem.config.cjs`, NGINX-Ausschnitt `deploy/nginx-chat-api.conf`).

## Widget (widget/)

`widget/kodini-chat.js` ist ein einzelnes Skript ohne Build und ohne Abhängigkeiten (Web Component mit Shadow DOM). Einbindung später über das globale Partial, nur mit Freigabe:

```html
<script
  src="/chat-widget/kodini-chat.js"
  data-api="/chat-api"
  data-tool="videokonverter"
  defer
></script>
```

Vorschau ohne Server: `npx tsx scripts/build-widget-preview.ts <chat-eval-bericht.md …>` erzeugt `widget/preview/vorschau.html` aus `widget/preview/template.html`. Die aufgezeichneten Antworten laufen dabei durch den echten Chat-Dienst (Tool-Angaben, Quellen, Antwortprüfung).
