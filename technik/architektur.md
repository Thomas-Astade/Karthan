# Architektur

Das UML-Komponentendiagramm zeigt die technische Infrastruktur der Autorenwebsite einschließlich der automatisierten Sicherungen. Gestrichelte Pfeile kennzeichnen Aufrufe und Abhängigkeiten, durchgezogene Pfeile Datenflüsse.

<a href="downloads/komponentendiagramm.svg"><img src="downloads/komponentendiagramm.svg" alt="UML-Komponentendiagramm der Karthan-Infrastruktur" style="display:block;width:100%;height:auto;background:#f8fafc"></a>

<a download href="downloads/komponentendiagramm.svg">Diagramm als SVG herunterladen</a> · <a download href="downloads/komponentendiagramm.puml">PlantUML-Quelltext herunterladen</a>

## Verantwortlichkeiten

- GitHub verwaltet die öffentlichen Quellen und technischen Programme.
- Der Ubuntu-Rechner prüft über Cron das Repository. Das Steuerprogramm ruft Generierung, Website-Nachweis und Veröffentlichung auf. Es vermerkt erfolgreiche Nachweise und Veröffentlichungen unabhängig.
- Der Generator erzeugt die gesamte Website im Verzeichnis dist/. Der Upload ist Aufgabe des separaten Veröffentlichungsprogramms.
- Google Drive wird ausschließlich in Richtung Ubuntu gespiegelt. Der Sicherungsnachweis wird in einen separaten Drive-Ordner hochgeladen. Die Auswahl entbehrlicher Archive erfolgt ausschließlich manuell nach den [Regeln zur Backup-Bereinigung](backup-bereinigung.md).
- Die Website-Sicherung kopiert den Webserverbestand stündlich auf den Ubuntu-Rechner. Back In Time übernimmt die historische lokale Sicherung gemäß seiner lokalen Konfiguration.
- Die fünf Programme mit privaten Einstellungen verwenden dieselbe lokale Konfigurationsdatei. Die Cron-Protokolle werden zentral abgelegt.

## Website-Nachweis

Das aktuelle ZIP der generierten Website wird im privaten Nachweisordner abgelegt, nicht im Backup-Ordner. Es wird unter festem Namen ersetzt und nicht lokal gespiegelt. Konto, Eigentümer, Freigaben und Prüfsumme werden geprüft. Der Nachweis ist keine Bestätigung der tatsächlichen Veröffentlichung.

## Diagrammerzeugung

Der PlantUML-Quelltext liegt in assets/downloads/komponentendiagramm.puml. Der gemeinsame Website-Generator erzeugt daraus lokal das SVG und stellt beide Dateien bereit. Kein externer Diagrammdienst wird benötigt.

Einmalige Voraussetzung auf Ubuntu:

```bash
sudo apt install plantuml
```

Die bestehende Crontab bleibt unverändert. Änderungen am Diagramm werden zusammen mit den Architekturänderungen in Git versioniert.

## HTTP-Cache

Die versionierte Serverkonfiguration `assets/server/.htaccess` wird unverändert in das Ausgabeverzeichnis übernommen. Sie verlangt per `Cache-Control: no-cache` die HTTP-Validierung zwischengespeicherter Ressourcen vor Wiederverwendung, sofern der Webserver die Regel unterstützt. Die Übertragung bleibt Aufgabe von `karthan-publish.sh`. Die Wirksamkeit der Regel ist am öffentlichen HTTP-Header zu prüfen. Es werden keine Versionsparameter an CSS- und JavaScript-URLs angehängt.
