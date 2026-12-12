#!/usr/bin/env bash
# Karthan update v002
set -euo pipefail
umask 077
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
repo="$HOME/Karthan"
remote='https://github.com/Thomas-Astade/Karthan.git'
state="$HOME/.cache/karthan-update"
mkdir -p -- "$state"
exec 9>"$state/lock"
flock -n 9 || { echo 'Karthan: update already running.'; exit 0; }
trap 'echo "$(date -Is) Karthan: update failed (line $LINENO)." >&2' ERR
remote_ref=$(git ls-remote --exit-code "$remote" refs/heads/main)
read -r wanted ref <<< "$remote_ref"
[[ "$wanted" =~ ^[0-9a-f]{40}$ && "$ref" == refs/heads/main ]]
last=''
if [[ -f "$state/published-commit" ]]; then read -r last < "$state/published-commit"; fi
report=''
if [[ -f "$state/reported-commit" ]]; then read -r report < "$state/reported-commit"; fi
if [[ "$last" == "$wanted" && "$report" == "$wanted" ]]; then exit 0; fi
"$HOME/bin/karthan-site.sh"
actual=$(git -C "$repo" rev-parse HEAD)
[[ "$actual" == "$wanted" ]] || { echo 'Repository changed during update; retry next run.' >&2; exit 1; }
[[ -z "$(git -C "$repo" status --porcelain --untracked-files=no)" ]] || { echo 'Tracked local changes; not publishing.' >&2; exit 1; }
report_failed=0
if [[ "$report" != "$actual" ]]; then
    if "$HOME/bin/karthan-website-nachweis.sh"; then
        printf '%s\n' "$actual" > "$state/reported-commit.tmp"
        mv -f -- "$state/reported-commit.tmp" "$state/reported-commit"
    else
        echo "$(date -Is) Website-Nachweis fehlgeschlagen; erneuter Versuch beim nächsten Lauf." >&2
        report_failed=1
    fi
fi
if [[ "$last" != "$actual" ]]; then
    "$HOME/bin/karthan-publish.sh" --publish
    printf '%s\n' "$actual" > "$state/published-commit.tmp"
    mv -f -- "$state/published-commit.tmp" "$state/published-commit"
    echo "$(date -Is) Published $actual"
fi
exit "$report_failed"
