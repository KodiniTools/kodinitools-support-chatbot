#!/usr/bin/env bash
# Trägt das Chat-Widget in das globale Footer-Partial ein oder entfernt es wieder.
#
#   bash deploy/footer-widget.sh add     [pfad/zu/footer.html]
#   bash deploy/footer-widget.sh remove  [pfad/zu/footer.html]
#   bash deploy/footer-widget.sh status  [pfad/zu/footer.html]
#
# Standardpfad: /var/www/kodinitools.com/partials/footer.html
# „add“ legt vorher eine Sicherungskopie neben der Datei an und ist wiederholbar (kein doppelter Eintrag).
# Nach jeder Aktualisierung der Widget-Datei erneut „add“ ausführen: Der Eintrag bekommt dann eine neue
# Versionskennung (?v=…), damit Browser die neue Datei laden.
set -euo pipefail

ACTION="${1:-status}"
FILE="${2:-/var/www/kodinitools.com/partials/footer.html}"
MARK='<!-- KodiniTools Hilfe-Chat (Kodini) -->'
# Versionskennung aus dem Inhalt der ausgelieferten Widget-Datei: Ändert sich die Datei, ändert sich
# die Adresse, und Browser laden sie neu statt die alte Fassung aus dem Cache zu nehmen.
WIDGET="${WIDGET_FILE:-$(dirname "$(dirname "$FILE")")/chat-widget/kodini-chat.js}"
[ -f "$WIDGET" ] || WIDGET="$(dirname "$0")/../widget/kodini-chat.js"
VER="$(md5sum "$WIDGET" | cut -c1-10)"
LINE="<script src=\"/chat-widget/kodini-chat.js?v=$VER\" data-api=\"/chat-api\" data-tool=\"auto\" defer></script>"

[ -f "$FILE" ] || { echo "Datei nicht gefunden: $FILE" >&2; exit 1; }

has() { grep -qF '/chat-widget/kodini-chat.js' "$FILE"; }

case "$ACTION" in
  add)
    if grep -qF "$LINE" "$FILE"; then echo "Aktuell (v=$VER): $FILE"; exit 0; fi
    BACKUP="$FILE.bak-$(date +%Y%m%d-%H%M%S)"
    cp -p "$FILE" "$BACKUP"
    if has; then
      # Vorhandenen Eintrag (ältere Version) ersetzen
      TMP="$(mktemp)"
      grep -vF -e "$MARK" -e '/chat-widget/kodini-chat.js' "$FILE" > "$TMP" || true
      cat "$TMP" > "$FILE"
      rm -f "$TMP"
    fi
    printf '\n%s\n%s\n' "$MARK" "$LINE" >> "$FILE"
    echo "Eingetragen in $FILE mit v=$VER (Sicherung: $BACKUP)"
    ;;
  remove)
    if ! has; then echo "Nicht eingetragen: $FILE"; exit 0; fi
    BACKUP="$FILE.bak-$(date +%Y%m%d-%H%M%S)"
    cp -p "$FILE" "$BACKUP"
    TMP="$(mktemp)"
    grep -vF -e "$MARK" -e '/chat-widget/kodini-chat.js' "$FILE" > "$TMP" || true
    cat "$TMP" > "$FILE"
    rm -f "$TMP"
    echo "Entfernt aus $FILE (Sicherung: $BACKUP)"
    ;;
  status)
    if grep -qF "$LINE" "$FILE"; then echo "Eingetragen und aktuell (v=$VER): $FILE"
    elif has; then echo "Eingetragen, aber veraltete Version (erwartet v=$VER). Bitte 'add' ausführen: $FILE"; else echo "Nicht eingetragen: $FILE"; fi
    ;;
  *)
    echo "Aufruf: $0 add|remove|status [footer.html]" >&2
    exit 1
    ;;
esac
