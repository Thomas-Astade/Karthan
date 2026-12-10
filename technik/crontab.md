# Crontab

Die Automatisierung wird über die Benutzer-Crontab unter Ubuntu gesteuert. Die installierte Crontab wurde vom Betreiber am 10. Dezember 2026 mitgeteilt; die Zeitpläne sind übernommen. Drei Sicherungsaufträge verwenden derzeit noch die alten Programmnamen.

## Aufgaben und Protokolle

| Zeitplan | Aufgabe | Protokolldatei im Home-Verzeichnis |
| --- | --- | --- |
| Alle fünf Minuten | Google Drive lokal spiegeln | ChatGPT-Drive-backup.log |
| Alle fünf Minuten | Repository prüfen, bei Änderungen Website generieren und veröffentlichen | karthan-update.log |
| Stündlich zur Minute 17 | ZIP-Archive prüfen und Sicherungsnachweis hochladen | ChatGPT-Sicherungsnachweis.log |
| Stündlich zur Minute 50 | Website lokal sichern | website-backup.log |
| Stündlich zur Minute 0 | Back In Time: lokale historische Sicherung | Durch Back In Time verwaltet; Standardausgabe des Cron-Aufrufs verworfen |

## Empfohlene projektbezogene Crontab

Die neuen Programmnamen entsprechen den [Coding-Regeln](coding-regeln.md). Die Zeitpläne und die Namen der Logdateien bleiben unverändert.

```cron
# Sicherungsnachweis
17 * * * * ~/bin/karthan-backup-report.sh >> ~/ChatGPT-Sicherungsnachweis.log 2>&1
# Website-Sicherung
50 * * * * ~/bin/karthan-website-backup.sh >> ~/website-backup.log 2>&1
# Google-Drive-Spiegelung
*/5 * * * * ~/bin/karthan-backup-sync.sh >> ~/ChatGPT-Drive-backup.log 2>&1
# Website-Aktualisierung
*/5 * * * * ~/bin/karthan-update.sh >> ~/karthan-update.log 2>&1
```

<a download href="downloads/karthan.crontab">Projektbezogene Crontab herunterladen</a>

Die Datei enthält ausschließlich die vier projektbezogenen Cron-Aufträge. Sie ist zur Übernahme in die vorhandene Crontab gedacht, nicht zum vollständigen Ersetzen der Benutzer-Crontab. Bearbeitung mit `crontab -e`, Kontrolle mit `crontab -l`. Alte Aufträge ersetzen statt zusätzlich eintragen.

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
