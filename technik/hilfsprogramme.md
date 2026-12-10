# Hilfsprogramme

Die sechs Programme werden unter `~/bin/` installiert. Der Quellcode wird in Git versioniert; die Downloads werden vom gemeinsamen Generator bereitgestellt.

| Programm | Funktion | Download |
| --- | --- | --- |
| `karthan-backup-sync.sh` | Spiegelt Google Drive nach ~/ChatGPT-Sicherungen; lokale Dateien, die in der Cloud fehlen, werden gelöscht. Optional --dry-run. | <a download href="downloads/karthan-backup-sync.sh">Download</a> |
| `karthan-backup-report.sh` | Prüft ZIP-Archive und lädt den Sicherungsnachweis in einen separaten Drive-Ordner hoch. | <a download href="downloads/karthan-backup-report.sh">Download</a> |
| `karthan-website-backup.sh` | Spiegelt die Website in das lokale Sicherungsverzeichnis. | <a download href="downloads/karthan-website-backup.sh">Download</a> |
| `karthan-site.sh` | Aktualisiert Git und erzeugt die Website. Keine Veröffentlichung. | <a download href="downloads/karthan-site.sh">Download</a> |
| `karthan-publish.sh` | Prüft und überträgt dist; ohne Parameter bzw. mit --dry-run nur Testlauf, mit --publish tatsächlicher Upload. | <a download href="downloads/karthan-publish.sh">Download</a> |
| `karthan-update.sh` | Prüft main, führt Generierung und Upload nacheinander aus und vermerkt erfolgreiche Veröffentlichungen. | <a download href="downloads/karthan-update.sh">Download</a> |

## Installation

Die Dateien herunterladen und mit `install -m 700 DATEI ~/bin/` installieren. Die [gemeinsame Konfiguration](konfiguration.md) muss vor der Verwendung der Sicherungs- und Upload-Programme eingerichtet sein. Die [Crontab](crontab.md) wird erst nach dem lokalen Abgleich angepasst.

## Voraussetzungen

Bash, Git, Python 3 mit venv, flock, rsync, SSH, curl, rclone, unzip und die GNU-Basiswerkzeuge. SSH und rclone müssen lokal bereits eingerichtet sein. Die Skripte wurden syntaktisch geprüft; der Funktionstest auf dem Zielrechner steht aus.
