# Test-Instanz: Entwürfe vor der Veröffentlichung testen

Eine zweite Instanz des Chat-Servers mit eigener Wissensbasis, die auch Entwürfe enthält. Der Assistent auf der Website (`/chat-api/`, Verzeichnis `/var/www/kodini-chat`) bleibt unverändert.

- Verzeichnis `/var/www/kodini-chat-test`, PM2-Name `kodini-chat-test`, Port 8796, Pfad `/chat-api-test/`
- Testseite: `https://kodinitools.com/chat-widget/test-video-cutter.html` (nicht verlinkt, `noindex`)
- Eigenes Monatsbudget (5 $), eigener Zähler. Der API-Schlüssel ist derselbe wie im Betrieb.

## Einrichten (einmalig)

```bash
cd /var/www && git clone -b claude/project-thread-3pctpt https://github.com/KodiniTools/kodinitools-support-chatbot.git kodini-chat-test
cd /var/www/kodini-chat-test && npm ci
grep -vE '^(PORT|BASE_PATH|MONTHLY_BUDGET_USD)=' /var/www/kodini-chat/.env > .env
printf 'PORT=8796\nBASE_PATH=/chat-api-test\nMONTHLY_BUDGET_USD=5\n' >> .env && chmod 600 .env
npm run kb:export -- --include-drafts --out out/kb.sqlite
pm2 start deploy/ecosystem.test.config.cjs && pm2 save
```

Der Export meldet die Zahl der Abschnitte (mit den 138 Entwürfen zum Video-Cutter: 1978).

NGINX: Zeile für die Test-Instanz hinter die bestehende Zeile des Chat-Servers setzen (mit Sicherung) und die Testseite kopieren:

```bash
F=$(grep -rl "kodini-chat/deploy/nginx-chat-api.conf" /etc/nginx/sites-enabled/ /etc/nginx/conf.d/ 2>/dev/null | head -1); echo "NGINX-Datei: $F"
cp -L "$F" /root/nginx-kodinitools.bak-$(date +%Y%m%d-%H%M%S)
grep -q "nginx-chat-api-test.conf" "$F" || sed -i --follow-symlinks '\#kodini-chat/deploy/nginx-chat-api.conf#a\    include /var/www/kodini-chat-test/deploy/nginx-chat-api-test.conf;' "$F"
nginx -t && systemctl reload nginx
cp /var/www/kodini-chat-test/widget/test-video-cutter.html /var/www/kodinitools.com/chat-widget/
```

Bei einem Fehler in `nginx -t` wird nicht neu geladen; dann die Sicherung aus `/root/` zurückkopieren.

Prüfen:

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://kodinitools.com/chat-api-test/health
curl -s -o /dev/null -w "%{http_code}\n" https://kodinitools.com/chat-widget/test-video-cutter.html
```

Beide Zeilen sollen `200` zeigen.

## Entwürfe aktualisieren

```bash
cd /var/www/kodini-chat-test && git pull && npm ci && npm run kb:export -- --include-drafts --out out/kb.new.sqlite && mv out/kb.new.sqlite out/kb.sqlite && pm2 reload kodini-chat-test
```

## Wieder entfernen

```bash
pm2 delete kodini-chat-test && pm2 save
F=$(grep -rl "nginx-chat-api-test.conf" /etc/nginx/sites-enabled/ /etc/nginx/conf.d/ 2>/dev/null | head -1); sed -i --follow-symlinks '/nginx-chat-api-test.conf/d' "$F"; nginx -t && systemctl reload nginx
rm -f /var/www/kodinitools.com/chat-widget/test-video-cutter.html; rm -rf /var/www/kodini-chat-test
```
