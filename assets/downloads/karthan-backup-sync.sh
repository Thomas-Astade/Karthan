#!/usr/bin/env bash
# ChatGPT-Sicherungssystem v06 – 2026-12-10
set -euo pipefail
umask 077
export PATH=/usr/local/bin:/usr/bin:/bin
config="$HOME/.config/karthan.conf"
[[ -f "$config" && ! -L "$config" && -O "$config" && "$(stat -c '%a' -- "$config")" == 600 ]] || { echo "Private Konfiguration fehlt oder ist unsicher: $config (chmod 600)" >&2; exit 1; }
source "$config"
source_drive="${BACKUP_REMOTE:?}"
folder_id="${BACKUP_FOLDER_ID:?}"
destination="$HOME/ChatGPT-Sicherungen"
state="$HOME/.cache/ChatGPT-Drive-spiegel"
args=()
case "${1:-}" in
  '') ;;
  --dry-run) args+=(--dry-run) ;;
  *) echo 'Aufruf: karthan-backup-sync.sh [--dry-run]' >&2; exit 2 ;;
esac
[[ $# -le 1 ]] || exit 2
mkdir -p -- "$state"
exec 9>"$state/lock"
if ! flock -n 9; then echo "$(date -Is) Spiegelung läuft bereits."; exit 0; fi
trap 'rc=$?; if (( rc != 0 )); then echo "$(date -Is) FEHLER (Exit $rc)" >&2; fi' EXIT
# Alte Programme dürfen nicht gleichzeitig in dasselbe Verzeichnis schreiben.
if pgrep -u "$(id -u)" -f '(^|[ /])ChatGPT-(Drive-backup|backup-retention|backup)\.py([[:space:]]|$)' >/dev/null; then
  echo 'Altes Sicherungsprogramm läuft noch; Spiegelung abgebrochen.' >&2
  exit 1
fi
[[ ! -L "$destination" ]] || { echo 'Ziel ist ein symbolischer Link.' >&2; exit 1; }
mkdir -p -- "$destination"
if [[ "$(realpath -- "$destination")" != "$(realpath -- "$HOME")/ChatGPT-Sicherungen" ]]; then
  echo 'Unerwarteter Zielpfad.' >&2; exit 1
fi
opts=(--drive-root-folder-id "$folder_id")
echo "$(date -Is) START ${args[*]:-Spiegelung}"
# Leere oder fehlerhafte Quellliste und doppelte Dateipfade blockieren den Lauf.
rclone lsjson "$source_drive" "${opts[@]}" --recursive --files-only | python3 -c '
import json, sys
items = json.load(sys.stdin)
paths = [x["Path"] for x in items]
if not paths or len(paths) != len(set(paths)):
    sys.exit("ABBRUCH: Cloud-Bestand leer oder doppelte Dateipfade.")
print("Cloud-Dateien:", len(paths))
'
# Richtung ausschließlich Cloud -> lokal. Löschung erst nach fehlerfreier Übertragung.
rclone sync "$source_drive" "$destination" "${opts[@]}" \
  --checksum --delete-after --log-level INFO --stats 0 "${args[@]}"
echo "$(date -Is) OK ${args[*]:-Spiegelung abgeschlossen}"
