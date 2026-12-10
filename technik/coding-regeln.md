# Coding-Regeln

Diese Regeln sind für die technische Weiterentwicklung des Projekts Karthan verbindlich. Änderungen an den Regeln erfolgen nur nach Absprache.

## Einfachheit und Verantwortlichkeiten

- Die einfachste wartbare Lösung hat Vorrang. Keine unnötigen Abhängigkeiten, Sonderfälle oder Freigabemechanismen.
- `build.py` generiert die Website einschließlich der technischen Dokumentation. Er veröffentlicht nichts.
- `karthan-site.sh` aktualisiert das Repository und erzeugt die Website.
- `karthan-publish.sh` veröffentlicht die erzeugte Website.
- `karthan-update.sh` erkennt Änderungen und ruft die beiden Programme nacheinander auf. Bei einem Fehler darf der veröffentlichte Commit nicht fortgeschrieben werden.
- Sicherung, Sicherungsnachweis und Website-Sicherung bleiben eigenständige Programme.
- Keine unbeauftragten Änderungen am Programmverhalten, an Aufrufparametern oder an der Architektur.

## Namen und Konfiguration

- Hilfsprogramme erhalten englische, kleingeschriebene Namen mit dem Präfix `karthan-` und der Endung `.sh`.
- Die Programme werden unter `~/bin/` installiert.
- Logdateien liegen unter `~/.local/state/karthan/log/` und tragen den Programmnamen mit der Endung `.log`. Keine neuen Projektlogs direkt im Home-Verzeichnis.
- Aufgrund des geringen Datenaufkommens werden Projektlogs bei Bedarf manuell bereinigt. Eine automatische Logrotation ist nicht vorgesehen.
- Persönliche Konfigurationsdaten werden in genau einer Datei `~/.config/karthan.conf` mit Dateirechten 600 verwaltet.
- Nur eine neutrale Beispielkonfiguration wird öffentlich versioniert. Keine Passwörter, Zugriffstokens, privaten Schlüssel oder persönlichen Server- und Ordnerdaten im Repository oder auf der Website.

## Fehlerbehandlung und Automatisierung

- Fehler werden verständlich gemeldet und durch einen Rückgabewert ungleich null signalisiert.
- Ein fehlgeschlagener Schritt darf nicht als Erfolg verbucht werden.
- Für Cron vorgesehene Programme arbeiten unbeaufsichtigt. Zeitabhängige Abläufe und konkurrierende Zugriffe werden berücksichtigt.
- Die Aktualisierungssteuerung verhindert parallele Läufe und wiederholt fehlgeschlagene Veröffentlichungen beim nächsten Aufruf.

## Versionsverwaltung und Dokumentation

- GitHub ist die maßgebliche Quelle für Programme, Website-Quellen und technische Dokumentation.
- Programmänderungen und zugehörige Dokumentationsänderungen werden gemeinsam versioniert.
- Die technische Website entsteht mit demselben Generator und wird gemeinsam mit der Autorenwebsite veröffentlicht, bleibt aber außerhalb ihrer Hauptnavigation.
- Technische HTML-Seiten werden aus der Sitemap ausgeschlossen und erhalten `noindex, follow`. Der Abruf bleibt erlaubt; dies ist kein Zugriffsschutz.
- Die Hilfsprogramme und eine neutrale Beispielkonfiguration sollen herunterladbar sein.
- Projektbezogene Cron-Aufträge werden dokumentiert. Sollzustand und tatsächlich installierte Konfiguration dürfen nicht verwechselt werden.
- Keine redundanten Sicherungsarchive für vollständig durch Git abgedeckte Inhalte.
- Die Google-Drive-Bereinigung erfolgt ausschließlich manuell nach den verbindlichen [Bereinigungsregeln](backup-bereinigung.md). Die automatisierte Spiegelung trifft keine eigenen Aufbewahrungsentscheidungen.

## Qualitätssicherung

- Shellskripte werden mindestens mit `bash -n` geprüft; für relevante Änderungen sind Funktionstests vorzusehen.
- Änderungen am Generator werden mit den vorhandenen automatisierten Tests und geeigneten neuen Tests geprüft.
- Testergebnisse, nicht ausgeführte Prüfungen und bekannte Einschränkungen werden transparent angegeben.
