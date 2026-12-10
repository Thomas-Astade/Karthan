# Crontab

## Vereinbarter Sollzustand

```cron
*/5 * * * * ~/bin/karthan-update.sh >> ~/karthan-update.log 2>&1
```

Das Steuerprogramm prüft den aktuellen Commit auf main. Nur wenn er vom zuletzt erfolgreich veröffentlichten Commit abweicht, werden `karthan-site.sh` und anschließend `karthan-publish.sh --publish` ausgeführt. Bei Fehlern wird der Commit nicht als veröffentlicht vermerkt. Parallele Steuerläufe werden durch flock verhindert.

## Weitere Aufträge

Die Sicherungsspiegelung, der Sicherungsnachweis und die Website-Sicherung bleiben eigenständige Aufgaben. Die Zeitpläne werden anhand der tatsächlich installierten Crontab (`crontab -l`) abgeglichen. Unabhängige Aufträge wie Back In Time bleiben unverändert. Alte Cron-Aufrufe zur separaten Generierung und Veröffentlichung sind beim Wechsel zu entfernen, um konkurrierende Läufe zu vermeiden.

## Status

Die Programme sind im Repository vorhanden. Die lokale Installation und der Abgleich der tatsächlichen Crontab stehen noch aus.
