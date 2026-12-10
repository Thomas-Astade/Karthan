#!/bin/bash
# Website backup v002

set -euo pipefail

config="$HOME/.config/karthan.conf"
[[ -f "$config" && ! -L "$config" && -O "$config" && "$(stat -c '%a' -- "$config")" == 600 ]] || { echo "Private Konfiguration fehlt oder ist unsicher: $config (chmod 600)" >&2; exit 1; }
source "$config"
SERVER="${WEBSITE_SERVER:?}"
QUELLE="${WEBSITE_REMOTE_PATH:?}"
ZIEL="$HOME/Website-Backup/astade/"

echo "Sicherung gestartet: $(date)"

mkdir -p "$ZIEL"

if rsync -avz \
    --no-owner \
    --no-group \
    --delay-updates \
    --delete-delay \
    --timeout=120 \
    --stats \
    -e "ssh -o BatchMode=yes -o ConnectTimeout=15" \
    "$SERVER:$QUELLE" \
    "$ZIEL"
then
    echo "Sicherung erfolgreich: $(date)"
else
    echo "FEHLER: Sicherung fehlgeschlagen: $(date)" >&2
    exit 1
fi
