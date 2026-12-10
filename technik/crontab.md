# Crontab

## Vereinbarter Sollzustand

Die automatische Aktualisierung der Autorenwebsite einschließlich der technischen Dokumentation erfolgt alle fünf Minuten über ein einziges Steuerprogramm:

```cron
*/5 * * * * ~/bin/karthan-update.sh >> ~/karthan-update.log 2>&1
```

Das Steuerprogramm prüft das Repository und startet nur bei einem noch nicht erfolgreich veröffentlichten Commit die Generierung und anschließend den Upload. Ein fehlgeschlagener Upload wird beim nächsten Aufruf erneut versucht.

## Weitere Aufträge

Die Sicherungsspiegelung, der Sicherungsnachweis und die Website-Sicherung werden weiterhin als eigenständige Aufgaben geführt. Ihre tatsächlich installierten Zeitpläne müssen vor der Umstellung anhand von `crontab -l` abgeglichen werden. Unabhängige Aufgaben, insbesondere Back In Time, bleiben unangetastet.

## Status

Dies ist die vereinbarte Zielarchitektur, keine Bestätigung der installierten Crontab. Das neue Steuerprogramm und die Umstellung der bisherigen Cron-Aufträge stehen noch aus.
