# Konfiguration

Die einzige persönliche Konfigurationsdatei lautet `~/.config/karthan.conf`. Sie muss dem Benutzer gehören, darf kein symbolischer Link sein und benötigt Dateirechte 600. Sie ist eine vertrauenswürdige Bash-Konfigurationsdatei (wird mit `source` eingelesen).

<a download href="downloads/karthan.conf.example">Neutrale Beispielkonfiguration herunterladen</a>

| Variable | Funktion |
| --- | --- |
| `BACKUP_REMOTE` | Lokal eingerichtetes rclone-Remote einschließlich Doppelpunkt |
| `BACKUP_FOLDER_ID` | Drive-Ordner für Sicherungen |
| `REPORT_FOLDER_ID` | Separater Drive-Ordner für Sicherungsnachweis |
| `WEBSITE_SERVER` | SSH-Ziel im Format Benutzer@Host |
| `KARTHAN_REMOTE_PATH` | Absoluter Zielpfad für die Autorenwebsite |
| `WEBSITE_REMOTE_PATH` | Quellpfad für die Website-Sicherung |

Die persönliche Datei wird niemals im öffentlichen Repository abgelegt. SSH-Schlüssel und rclone-Anmeldedaten bleiben in ihren bisherigen lokalen Konfigurationen.

## Verzeichnisse

Programme: `~/bin/`. Persönliche Konfiguration: `~/.config/karthan.conf`. Protokolle: `~/.local/state/karthan/log/`. Die öffentliche Logrotationsregel liegt im Repository und ist keine persönliche Konfigurationsdatei. Einzelheiten stehen unter [Crontab](crontab.md).
