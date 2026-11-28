#!/usr/bin/env bash
# Trägt das Chat-Widget in das globale Footer-Partial ein oder entfernt es wieder.
#
#   bash deploy/footer-widget.sh add     [pfad/zu/footer.html]
#   bash deploy/footer-widget.sh remove  [pfad/zu/footer.html]
#   bash deploy/footer-widget.sh status  [pfad/zu/footer.html]
#
# Standardpfad: /var/www/kodinitools.com/partials/footer.html
# „add“ legt vorher eine Sicherungskopie neben der Datei an und ist wiederholbar (kein doppelter Eintrag).
set -euo pipefail

ACTION="${1:-status}"
FILE="${2:-/var/www/kodinitools.com/partials/footer.html}"
MARK='<!-- KodiniTools Hilfe-Chat (Kodini) -->'
LINE='<script src="/chat-widget/kodini-chat.js" data-api="/chat-api" data-tool="auto" defer></script>'

[ -f "$FILE" ] || { echo "Datei nicht gefunden: $FILE" >&2; exit 1; }

has() { grep -qF '/chat-widget/kodini-chat.js' "$FILE"; }

case "$ACTION" in
  add)
    if has; then echo "Bereits eingetragen: $FILE"; exit 0; fi
    BACKUP="$FILE.bak-$(date +%Y%m%d-%H%M%S)"
    cp -p "$FILE" "$BACKUP"
    printf '\n%s\n%s\n' "$MARK" "$LINE" >> "$FILE"
    echo "Eingetragen in $FILE (Sicherung: $BACKUP)"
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
    if has; then echo "Eingetragen: $FILE"; else echo "Nicht eingetragen: $FILE"; fi
    ;;
  *)
    echo "Aufruf: $0 add|remove|status [footer.html]" >&2
    exit 1
    ;;
esac
