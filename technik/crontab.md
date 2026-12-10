# Crontab

Die Automatisierung wird über die Benutzer-Crontab unter Ubuntu gesteuert. Die installierte Crontab wurde vom Betreiber am 10. Dezember 2026 mitgeteilt; die Zeitpläne sind übernommen. Drei Sicherungsaufträge verwenden derzeit noch die alten Programmnamen.

## Aufgaben und Protokolle

| Zeitplan | Aufgabe | Protokolldatei unter ~/.local/state/karthan/log/ |
| --- | --- | --- |
| Alle fünf Minuten | Google Drive lokal spiegeln | karthan-backup-sync.log |
| Alle fünf Minuten | Repository prüfen, bei Änderungen Website generieren und veröffentlichen | karthan-update.log |
| Stündlich zur Minute 17 | ZIP-Archive prüfen und Sicherungsnachweis hochladen | karthan-backup-report.log |
| Stündlich zur Minute 50 | Website lokal sichern | karthan-website-backup.log |
| Stündlich zur Minute 0 | Back In Time: lokale historische Sicherung | Durch Back In Time verwaltet; Standardausgabe des Cron-Aufrufs verworfen |

## Empfohlene projektbezogene Crontab

Die neuen Programmnamen entsprechen den [Coding-Regeln](coding-regeln.md). Die bisherigen Ausführungszeiten bleiben unverändert. Logdateien erhalten den Namen des jeweiligen Programms mit der Endung .log und liegen zentral unter ~/.local/state/karthan/log/.

```cron
# Sicherungsnachweis
17 * * * * ~/bin/karthan-backup-report.sh >> ~/.local/state/karthan/log/karthan-backup-report.log 2>&1
# Website-Sicherung
50 * * * * ~/bin/karthan-website-backup.sh >> ~/.local/state/karthan/log/karthan-website-backup.log 2>&1
# Google-Drive-Spiegelung
*/5 * * * * ~/bin/karthan-backup-sync.sh >> ~/.local/state/karthan/log/karthan-backup-sync.log 2>&1
# Website-Aktualisierung
*/5 * * * * ~/bin/karthan-update.sh >> ~/.local/state/karthan/log/karthan-update.log 2>&1

# Logrotation (täglich)
32 3 * * * /usr/sbin/logrotate -s ~/.local/state/karthan/logrotate.status ~/Karthan/assets/downloads/karthan.logrotate
```

<a download href="downloads/karthan.crontab">Projektbezogene Crontab herunterladen</a>

Die Datei enthält ausschließlich die fünf projektbezogenen Cron-Aufträge einschließlich Logrotation. Sie ist zur Übernahme in die vorhandene Crontab gedacht, nicht zum vollständigen Ersetzen der Benutzer-Crontab. Bearbeitung mit `crontab -e`, Kontrolle mit `crontab -l`. Alte Aufträge ersetzen statt zusätzlich eintragen.

## Logverzeichnis und Logrotation

Vor der Umstellung einmalig anlegen:

```bash
mkdir -p ~/.local/state/karthan/log
chmod 700 ~/.local/state/karthan/log
```

Der zusätzliche Cron-Auftrag prüft täglich um 03:32 Uhr die Logs mit dem Linux-Standardprogramm logrotate. Es werden bis zu 14 tägliche Rotationen aufbewahrt, ältere Protokolle komprimiert und leere oder fehlende Logs übersprungen. Die Regeldatei ist eine öffentliche, unveränderliche Betriebsvorgabe im Repository, keine zweite persönliche Konfigurationsdatei. Die Statusdatei liegt unter ~/.local/state/karthan/. Durch copytruncate bleiben geöffnete Dateideskriptoren funktionsfähig; während des Kopierens und Kürzens können allerdings einzelne Logzeilen verloren gehen.

<a download href="downloads/karthan.logrotate">Logrotationsregeln herunterladen</a>

Voraussetzung ist das installierte Programm /usr/sbin/logrotate. Nach Aktualisierung des lokalen Repositorys kann die Konfiguration ohne Änderungen an den Logs geprüft werden:

```bash
/usr/sbin/logrotate -d -s ~/.local/state/karthan/logrotate.status ~/Karthan/assets/downloads/karthan.logrotate
```

Die bisherigen Logdateien im Home-Verzeichnis bleiben als historische Protokolle erhalten. Die neue lokale Crontab und die Logrotation sind noch nicht praktisch bestätigt.

## Tatsächlich eingerichtete Aufträge

Zum Zeitpunkt des Abgleichs werden für die ersten drei Aufgaben noch folgende Namen verwendet:

| Bisher | Vorgesehen |
| --- | --- |
| ChatGPT-Sicherungsnachweis.sh | karthan-backup-report.sh |
| website-backup.sh | karthan-website-backup.sh |
| ChatGPT-Drive-spiegel.sh | karthan-backup-sync.sh |

Der Aktualisierungsauftrag verwendet bereits den neuen Namen. Laut Betreiber funktioniert die Crontab. Die Umstellung der übrigen drei Aufrufe ist noch nicht bestätigt.

## Back In Time

Der von der grafischen Oberfläche von Back In Time verwaltete Eintrag bleibt unverändert:

```cron
#Back In Time system entry, this will be edited by the gui:
0 * * * * /usr/lib/cargo/bin/coreutils/nice -n19 /usr/bin/ionice -c2 -n7 /usr/bin/backintime backup --background >/dev/null
```

## Zusammenspiel

Die Aktualisierung prüft den aktuellen Commit auf main. Nur wenn er vom zuletzt erfolgreich veröffentlichten Commit abweicht, werden `karthan-site.sh` und anschließend `karthan-publish.sh --publish` ausgeführt. Bei Fehlern wird der Commit nicht als veröffentlicht vermerkt. Parallele Steuerläufe werden durch flock verhindert.

Die Sicherungsspiegelung und der Sicherungsnachweis verwenden eine gemeinsame Sperre. Back In Time übernimmt die historische lokale Sicherung. Die Website-Sicherung ist ein unabhängiger Auftrag; sie ist zeitlich nicht an einen erfolgreichen Upload gekoppelt.

Die Programme und ihre [Konfiguration](konfiguration.md) werden getrennt dokumentiert. Persönliche Konfigurationsdaten werden nicht veröffentlicht.
