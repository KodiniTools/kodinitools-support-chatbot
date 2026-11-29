# Chat-Server auf dem VPS einrichten

Für das Web-Terminal des Hostinger-VPS (Ubuntu). Jeder Block lässt sich so, wie er ist, kopieren und einfügen.
Annahmen (in Schritt 0 geprüft):

- Repository-Verzeichnis: `/var/www/kodini-chat`
- Webroot der Website: `/var/www/kodinitools.com`
- Der Chat-Server läuft auf Port 8795 und ist nur lokal erreichbar. NGINX leitet `/chat-api/` dorthin weiter.

## 0. Prüfen

```bash
node -v; npm -v; pm2 -v; nginx -v
ss -ltnp | grep -E ':8795\b' || echo "Port 8795 frei"
grep -rlE "server_name[^;]*kodinitools\.com" /etc/nginx/sites-enabled/ /etc/nginx/conf.d/ 2>/dev/null
grep -rhE "^\s*root " /etc/nginx/sites-enabled/ 2>/dev/null | sort -u
```

Voraussetzung: Node **22.13 oder neuer**. Bei einer älteren Version erst klären, wie die anderen Tools Node nutzen, und nicht einfach aktualisieren.

## 1. Code holen und Wissensbasis exportieren

```bash
cd /var/www
git clone -b main https://github.com/KodiniTools/kodinitools-support-chatbot.git kodini-chat
cd kodini-chat
npm ci
npm run kb:export
```

`kb:export` übernimmt nur freigegebene Abschnitte und meldet die Anzahl. Steht dort 0 Abschnitte, ist die Wissensbasis noch nicht freigegeben.

## 2. Einstellungen (.env)

Admin-Passwort festlegen. Die Eingabe bleibt unsichtbar. Ausgegeben wird der Hash für `ADMIN_PASSWORD_HASH`:

```bash
read -s -p "Admin-Passwort: " P; echo; printf '%s' "$P" | npm run --silent chat:admin-hash; unset P
```

```bash
cp .env.example .env
chmod 600 .env
nano .env
```

In `nano` diese Werte setzen, dann mit Strg+O speichern und mit Strg+X schließen:

- `ANTHROPIC_API_KEY=` der Schlüssel aus der Anthropic Console
- `ADMIN_PASSWORD_HASH=` die Ausgabe von oben (beginnt mit `scrypt$`)
- `TRUST_PROXY=true`

Die übrigen Werte bleiben wie sie sind.

## 3. Starten mit PM2

```bash
pm2 start deploy/ecosystem.config.cjs
pm2 save
curl -s http://127.0.0.1:8795/chat-api/health; echo
```

Erwartet wird `{"ok":true,"kb":"…"}`. Bei einem Fehler zeigt `pm2 logs kodini-chat --lines 30` die Ursache.

## 4. Widget-Datei ausliefern

```bash
mkdir -p /var/www/kodinitools.com/chat-widget
cp widget/kodini-chat.js widget/test.html widget/test-dock.html /var/www/kodinitools.com/chat-widget/
```

`test.html` ist eine nicht verlinkte Testseite (`noindex`): `https://kodinitools.com/chat-widget/test.html`. `test-dock.html` prüft die Kollisionsvermeidung mit einer festen Leiste unten.

## 5. NGINX

Die Datei aus Schritt 0 öffnen, also den `server`-Block von kodinitools.com mit `listen 443`:

```bash
nano /etc/nginx/sites-enabled/<datei-aus-schritt-0>
```

Innerhalb dieses `server { … }`-Blocks, zum Beispiel direkt unter `server_name`, diese Zeile einfügen:

```nginx
include /var/www/kodini-chat/deploy/nginx-chat-api.conf;
```

Danach prüfen und neu laden. Bei einem Fehler in `nginx -t` nicht neu laden:

```bash
nginx -t && systemctl reload nginx
curl -s https://kodinitools.com/chat-api/health; echo
curl -sI https://kodinitools.com/chat-widget/kodini-chat.js | head -1
```

Die Admin-Seite liegt dann unter `https://kodinitools.com/chat-api/admin` mit dem Nutzer `kodini`.

Sichtbar wird der Chat erst mit Schritt 6.

## 6. Widget im globalen Footer einbinden

Die Tools binden `/partials/footer.html` per SSI ein. Das Skript hängt dort eine Zeile an (mit Sicherungskopie neben der Datei, wiederholbar):

```bash
cd /var/www/kodini-chat
bash deploy/footer-widget.sh add
```

Mit `data-tool="auto"` erkennt das Widget das Tool aus der Adresse, und die Sprache folgt dem Umschalter der Seite. Seiten ohne dieses Footer-Partial bekommen das Widget nicht.

Wieder entfernen: `bash deploy/footer-widget.sh remove`. Stand prüfen: `bash deploy/footer-widget.sh status`.

## Aktualisieren

```bash
cd /var/www/kodini-chat
git pull
npm ci
npm run kb:export -- --out out/kb.new.sqlite && mv out/kb.new.sqlite out/kb.sqlite
pm2 reload kodini-chat
cp widget/kodini-chat.js widget/test.html widget/test-dock.html /var/www/kodinitools.com/chat-widget/
bash deploy/footer-widget.sh add
```

Die letzte Zeile gibt dem Skript-Eintrag im Footer eine neue Versionskennung (`?v=…`). Ohne sie nehmen Browser die alte Widget-Datei weiter aus dem Cache, und eine Änderung am Widget bleibt unsichtbar.

Bricht `git pull` wegen lokaler Änderungen an `deploy/nginx-chat-api.conf` ab (die Datei wurde bei der Ersteinrichtung auf dem Server von Hand angepasst), setzt dieser Befehl sie auf den Repository-Stand zurück. Danach `git pull` wiederholen:

```bash
git checkout -- deploy/nginx-chat-api.conf
```

Nach einer Änderung am NGINX-Ausschnitt zusätzlich `nginx -t && systemctl reload nginx` ausführen.

## Zurücknehmen

```bash
pm2 delete kodini-chat && pm2 save
```

Danach die `include`-Zeile in NGINX entfernen und `nginx -t && systemctl reload nginx` ausführen.
