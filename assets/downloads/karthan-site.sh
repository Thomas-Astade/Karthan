#!/usr/bin/env bash
# Karthan website local build v006 – generator 0.7.0 / manifest schema 2
set -euo pipefail
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
repo="$HOME/Karthan"
remote='https://github.com/Thomas-Astade/Karthan.git'
state="$HOME/.cache/karthan-site"
mkdir -p -- "$state"
exec 9>"$state/lock"
flock -n 9 || { echo 'Karthan: another build is running.' >&2; exit 1; }
trap 'echo "Karthan: build failed (line $LINENO)." >&2' ERR
if [[ ! -d "$repo/.git" ]]; then
    if [[ -e "$repo" || -L "$repo" ]]; then
        [[ -d "$repo" && ! -L "$repo" ]] || { echo "Unsafe path: $repo" >&2; exit 1; }
        old=$(mktemp -d "$HOME/Karthan-alt.XXXXXXXX")
        rmdir -- "$old"
        mv -- "$repo" "$old"
        echo "Bisheriges Verzeichnis erhalten: $old"
        if ! git clone -- "$remote" "$repo"; then
            if [[ ! -e "$repo" ]]; then mv -- "$old" "$repo"; fi
            echo 'Git clone failed; previous files retained.' >&2
            exit 1
        fi
    else
        git clone -- "$remote" "$repo"
    fi
fi
cd "$repo"
[[ "$(git rev-parse --show-toplevel)" == "$(pwd -P)" ]]
[[ "$(git remote get-url origin)" == "$remote" || "$(git remote get-url origin)" == "https://github.com/Thomas-Astade/Karthan" || "$(git remote get-url origin)" == "git@github.com:Thomas-Astade/Karthan.git" ]]
git pull --ff-only
[[ -x .venv/bin/python ]] || python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python - <<'PY'
import json
from pathlib import Path
out = Path('dist')
info = json.loads((out / 'build-info.json').read_text(encoding='utf-8'))
if info.get('schema_version') != 2 or info.get('generator') != 'Karthan' or not info.get('generator_version'):
    raise SystemExit('Invalid build manifest')
count = sum(1 for _ in out.rglob('*.html'))
if count <= 0 or info.get('pages') != count:
    raise SystemExit('Invalid page count')
for path in ('index.html', 'de/index.html', 'en/index.html', 'sitemap.xml'):
    if not (out / path).is_file():
        raise SystemExit(f'Missing output: {path}')
print(f"Karthan: {count} HTML pages, generator {info['generator_version']}")
PY
printf 'Website lokal erzeugt: %s/dist\n' "$repo"
