# Hilfsprogramme

Die sieben Programme werden unter `~/bin/` installiert. Der Quellcode wird in Git versioniert; die Downloads werden vom gemeinsamen Generator bereitgestellt.

<table class="program-table" role="table" aria-label="Hilfsprogramme">
<colgroup><col><col><col></colgroup>
<thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">Programm</th><th scope="col" role="columnheader">Funktion</th><th scope="col" role="columnheader">Download</th></tr></thead>
<tbody role="rowgroup">
<tr role="row"><td role="cell"><code>karthan-backup-sync.sh</code></td><td role="cell">Spiegelt Google Drive nach ~/ChatGPT-Sicherungen; lokale Dateien, die in der Cloud fehlen, werden gelöscht. Optional --dry-run.</td><td role="cell"><a class="btn" download href="downloads/karthan-backup-sync.sh">Download</a></td></tr>
<tr role="row"><td role="cell"><code>karthan-backup-report.sh</code></td><td role="cell">Prüft ZIP-Archive und lädt den Sicherungsnachweis in einen separaten Drive-Ordner hoch.</td><td role="cell"><a class="btn" download href="downloads/karthan-backup-report.sh">Download</a></td></tr>
<tr role="row"><td role="cell"><code>karthan-website-backup.sh</code></td><td role="cell">Spiegelt die Website in das lokale Sicherungsverzeichnis.</td><td role="cell"><a class="btn" download href="downloads/karthan-website-backup.sh">Download</a></td></tr>
<tr role="row"><td role="cell"><code>karthan-site.sh</code></td><td role="cell">Aktualisiert Git und erzeugt die Website. Keine Veröffentlichung.</td><td role="cell"><a class="btn" download href="downloads/karthan-site.sh">Download</a></td></tr>
<tr role="row"><td role="cell"><code>karthan-publish.sh</code></td><td role="cell">Prüft und überträgt dist; ohne Parameter bzw. mit --dry-run nur Testlauf, mit --publish tatsächlicher Upload.</td><td role="cell"><a class="btn" download href="downloads/karthan-publish.sh">Download</a></td></tr>
<tr role="row"><td role="cell"><code>karthan-update.sh</code></td><td role="cell">Prüft main, führt Generierung und Upload nacheinander aus und vermerkt erfolgreiche Veröffentlichungen.</td><td role="cell"><a class="btn" download href="downloads/karthan-update.sh">Download</a></td></tr>
<tr role="row"><td role="cell"><code>karthan-website-nachweis.sh</code></td><td role="cell">Erstellt einen aktuellen Website-Nachweis im privaten Drive-Nachweisordner; kein Backup.</td><td role="cell"><a class="btn" download href="downloads/karthan-website-nachweis.sh">Download</a></td></tr>
</tbody>
</table>

## Installation

Die Dateien herunterladen und mit `install -m 700 DATEI ~/bin/` installieren. Die [gemeinsame Konfiguration](konfiguration.md) muss vor der Verwendung der Sicherungs- und Upload-Programme eingerichtet sein. Die [Crontab](crontab.md) wird erst nach dem lokalen Abgleich angepasst.

## Voraussetzungen

Bash, Git, Python 3 mit venv, PlantUML, flock, rsync, SSH, curl, rclone, zip, unzip und die GNU-Basiswerkzeuge. SSH und rclone müssen lokal bereits eingerichtet sein. Die neue Nachweisfunktion muss noch auf dem Zielrechner geprüft werden.

## Backup-Bereinigung

Die Aufbewahrungsentscheidungen erfolgen ausschließlich manuell gemäß den [Regeln zur Backup-Bereinigung](backup-bereinigung.md). Die Programme spiegeln und prüfen den Bestand; sie entscheiden nicht über die Redundanz von Archiven.
