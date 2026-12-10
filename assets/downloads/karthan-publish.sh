#!/usr/bin/env bash
# Karthan publish v006
set -Eeuo pipefail
umask 077
export PATH=/usr/local/bin:/usr/bin:/bin
base="$HOME/Karthan"
config="$HOME/.config/karthan.conf"
[[ -f "$config" && ! -L "$config" && -O "$config" && "$(stat -c '%a' -- "$config")" == 600 ]] || { echo "Private Konfiguration fehlt oder ist unsicher: $config (chmod 600)" >&2; exit 1; }
source "$config"
server="${WEBSITE_SERVER:?}"
remote="${KARTHAN_REMOTE_PATH:?}"
[[ "$server" =~ ^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+$ && "$remote" =~ ^/[a-zA-Z0-9_./-]+$ && "$remote" != / ]] || { echo "Ungültiges SSH-Ziel" >&2; exit 1; }
mode=${1:---dry-run}
[[ $# -le 1 && ( "$mode" == --dry-run || "$mode" == --publish ) ]] || { echo 'Usage: karthan-publish.sh [--dry-run|--publish]' >&2; exit 64; }
mkdir -p "$base"
exec 9>"$base/.build.lock"
flock -n 9 || { echo "$(date -Is) Build/Upload aktiv; übersprungen."; exit 1; }
trap 'echo "$(date -Is) FEHLER: Veröffentlichung abgebrochen." >&2' ERR
python3 - "$base/dist" <<'PY'
import json, sys
from pathlib import Path
p=Path(sys.argv[1])
if p.is_symlink() or not p.is_dir(): raise SystemExit('Kein gültiges dist; kein SSH-Zugriff.')
for f in p.rglob('*'):
    if f.is_symlink() or not (f.is_file() or f.is_dir()): raise SystemExit(f'Unzulässige Datei: {f}')
m=json.loads((p/'build-info.json').read_text(encoding='utf-8'))
if not (type(m.get('schema_version')) is int and m['schema_version']==2 and m.get('generator')=='Karthan' and isinstance(m.get('generator_version'),str) and m['generator_version'].strip()):
    raise SystemExit('Ungültiges Karthan-Manifest (Schema 2 erforderlich).')
for key in ('pages','local_links_checked','anchors_checked','legacy_paths_checked','events'):
    if type(m.get(key)) is not int or m[key]<0: raise SystemExit(f'Ungültige Statistik: {key}')
if m['pages']<1 or not (p/'index.html').is_file(): raise SystemExit('Keine gültige Website.')
PY
ssh_opts=(-o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=yes)
# Require existing real directory, exact canonical target and existing website.
ssh "${ssh_opts[@]}" "$server" "test -d '$remote' && test ! -L '$remote' && test \"\$(realpath '$remote')\" = '$remote' && test -f '$remote/index.html' && test -z \"\$(find '$remote' -type l -print -quit)\""
opts=(-rz --exclude='google*.html' --chmod=Du=rwx,Dgo=rx,Fu=rw,Fgo=r --checksum --no-owner --no-group --delay-updates --delete-delay --timeout=120 --itemize-changes -e 'ssh -o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=yes')
changes=$(rsync "${opts[@]}" --dry-run "$base/dist/" "$server:$remote/")
printf '%s\n' "$changes"
if [[ -z "$changes" ]]; then echo "$(date -Is) Keine Änderungen."; exit 0; fi
if [[ "$mode" == --dry-run ]]; then echo "$(date -Is) Testmodus: nichts übertragen."; exit 0; fi
rsync "${opts[@]}" "$base/dist/" "$server:$remote/"
remaining=$(rsync "${opts[@]}" --dry-run "$base/dist/" "$server:$remote/")
[[ -z "$remaining" ]] || { echo 'Nachprüfung: Unterschiede vorhanden' >&2; exit 1; }
curl --fail --silent --show-error --location --max-time 30 --output /dev/null https://astade.de/romane/
echo "$(date -Is) Veröffentlichung erfolgreich; Dateiabgleich und HTTP-Test OK."
