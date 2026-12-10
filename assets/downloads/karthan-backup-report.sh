#!/usr/bin/env bash
# ChatGPT-Sicherungssystem v06 – 2026-12-10
set -euo pipefail
umask 077
export PATH=/usr/local/bin:/usr/bin:/bin
state="$HOME/.cache/ChatGPT-Drive-spiegel"
report="$HOME/ChatGPT-Sicherungsnachweis.txt"
config="$HOME/.config/karthan.conf"
[[ -f "$config" && ! -L "$config" && -O "$config" && "$(stat -c '%a' -- "$config")" == 600 ]] || { echo "Private Konfiguration fehlt oder ist unsicher: $config (chmod 600)" >&2; exit 1; }
source "$config"
folder_id="${REPORT_FOLDER_ID:?}"
mkdir -p -- "$state"
exec 9>"$state/lock"
if ! flock -w 120 9; then
    echo "$(date -Is) Sicherungsnachweis übersprungen: Spiegelung aktiv." >&2
    exit 1
fi
cd "$HOME/ChatGPT-Sicherungen"
tmp=$(mktemp -- "$HOME/.ChatGPT-Sicherungsnachweis.XXXXXX")
list=$(mktemp -- "$state/nachweis-liste.XXXXXX")
trap 'rm -f -- "$tmp" "$list"' EXIT
find . -type f -name '*.zip' -print0 | sort -z > "$list"
count=0
errors=0
bytes=0
{
    printf 'PRUEFBEGINN: %s\n\n' "$(date -Is)"
    while IFS= read -r -d '' f; do
        printf 'DATEI: %s\n' "${f#./}"
        size=$(stat -c '%s' -- "$f")
        printf 'GROESSE: %s\n' "$size"
        stat -c 'ZEITPUNKT: %y' -- "$f"
        count=$((count + 1))
        bytes=$((bytes + size))
        ok=1
        if ! sha256sum -- "$f"; then ok=0; fi
        if ! unzip -tq "$f" >/dev/null 2>&1; then ok=0; fi
        if (( ok )); then
            echo 'ZIP-STATUS: OK'
        else
            echo 'ZIP-STATUS: FEHLER'
            errors=$((errors + 1))
        fi
        echo
    done < "$list"
    printf 'ANZAHL: %s\nGESAMTGROESSE: %s\nFEHLER: %s\n' "$count" "$bytes" "$errors"
    if (( count > 0 && errors == 0 )); then
        echo 'GESAMTSTATUS: OK'
    else
        echo 'GESAMTSTATUS: FEHLER'
    fi
    printf 'PRUEFENDE: %s\n' "$(date -Is)"
} > "$tmp"
mv -f -- "$tmp" "$report"
# Fester, separater, privat angelegter Drive-Ordner; kein Upload in den Spiegel.
rclone copyto "$report" "${BACKUP_REMOTE:?}ChatGPT-Sicherungsnachweis.txt" \
    --drive-root-folder-id "$folder_id" --checksum --log-level ERROR
printf '%s Nachweis hochgeladen: %s Archive, %s Fehler\n' "$(date -Is)" "$count" "$errors"
(( count > 0 && errors == 0 ))
