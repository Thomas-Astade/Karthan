#!/usr/bin/env bash
# Karthan Website-Nachweis v002
set -euo pipefail
umask 077
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
config="$HOME/.config/karthan.conf"
[[ -f "$config" && ! -L "$config" && -O "$config" && "$(stat -c '%a' -- "$config")" == 600 ]] || exit 1
source "$config"
remote="${BACKUP_REMOTE:?}"
folder="${REPORT_FOLDER_ID:?}"
owner="${REPORT_OWNER_EMAIL:?}"
[[ "$folder" != "${BACKUP_FOLDER_ID:?}" && "$remote" =~ ^[a-zA-Z0-9_-]+:$ ]]
state="$HOME/.cache/karthan-website-nachweis"
mkdir -p "$state"
exec 9>"$state/lock"
flock -n 9
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
name=Karthan_Website_aktuell.zip
cd "$HOME/Karthan/dist"
for f in index.html de/index.html en/index.html sitemap.xml build-info.json; do [[ -f "$f" ]]; done
[[ -z "$(find . -type l -print -quit)" ]]
zip -qr "$tmp/$name" .
unzip -tq "$tmp/$name"
opts=(--drive-root-folder-id "$folder")
# Refresh the locally configured OAuth token before reading it through a pipe.
rclone lsf "$remote" "${opts[@]}" >/dev/null
check_remote_privacy() {
rclone config dump | python3 -c '
import json, sys, urllib.request, urllib.parse
remote, folder, owner, name = sys.argv[1:]
def check(ok):
    if not ok: raise ValueError()
try:
    cfg = json.load(sys.stdin)[remote[:-1]]
    check(cfg["type"] == "drive")
    token = json.loads(cfg["token"])["access_token"]
    def get(path, **params):
        url = "https://www.googleapis.com/drive/v3/" + path + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token})
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)
    check(get("about", fields="user(emailAddress)")["user"]["emailAddress"].lower() == owner.lower())
    def private(fid, mime):
        f = get("files/" + fid, fields="id,name,mimeType,trashed,owners(emailAddress),permissions(type,role,emailAddress,deleted),shared")
        check(not f.get("trashed") and f["mimeType"] == mime and f.get("shared") is False)
        check([x["emailAddress"].lower() for x in f["owners"]] == [owner.lower()])
        perms = f["permissions"]
        check(len(perms) == 1 and perms[0]["type"] == "user" and perms[0]["role"] == "owner" and perms[0]["emailAddress"].lower() == owner.lower())
        return f
    check(private(folder, "application/vnd.google-apps.folder")["name"] == "ChatGPT-Sicherungsnachweise")
    check(folder.isalnum() or all(c.isalnum() or c in "_-" for c in folder))
    files = get("files", q="\x27"+folder+"\x27 in parents and trashed = false and name = \x27"+name+"\x27", fields="nextPageToken,files(id)", pageSize=100)
    check(not files.get("nextPageToken") and len(files["files"]) <= 1)
    for f in files["files"]: private(f["id"], "application/zip")
except Exception:
    sys.exit("Drive identity/privacy check failed; upload blocked.")
' "$remote" "$folder" "$owner" "$name"
}
check_remote_privacy
rclone copyto "$tmp/$name" "$remote$name" "${opts[@]}" --checksum --log-level ERROR
local_hash=$(sha256sum "$tmp/$name" | cut -d ' ' -f1)
remote_hash=$(rclone cat "$remote$name" "${opts[@]}" | sha256sum | cut -d ' ' -f1)
[[ "$local_hash" == "$remote_hash" ]]
# A newly created Drive file must be private too.
check_remote_privacy
echo "$(date -Is) Website-Nachweis hochgeladen; SHA256: $local_hash"
