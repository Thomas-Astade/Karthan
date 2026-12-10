# Technische Dokumentation

Dieser Bereich dokumentiert die technischen Grundlagen des Projekts Karthan und seiner Autorenwebsite.

## Website-Generator

Die Autorenwebsite und die technische Dokumentation werden gemeinsam mit dem Python-Generator `build.py` aus dem GitHub-Repository erzeugt. Die Inhalte dieses Bereichs werden in Markdown gepflegt und als HTML im Verzeichnis `dist/technik/` ausgegeben.

## Aufbau

- Gemeinsamer Generator für alle Website-Bereiche.
- Gemeinsame Gestaltung und Veröffentlichung.
- Eigenständige Navigation der technischen Dokumentation.
- Keine Verlinkung aus der Hauptnavigation der Autorenwebsite.

## Quellcode

[GitHub-Repository Karthan](https://github.com/Thomas-Astade/Karthan)

[Quellcode des Generators](https://github.com/Thomas-Astade/Karthan/blob/main/build.py)

## Stand der Dokumentation

Die [Architektur](architektur.md), [Backup-Bereinigung](backup-bereinigung.md), [Coding-Regeln](coding-regeln.md), [Hilfsprogramme](hilfsprogramme.md), [Konfiguration](konfiguration.md) und [Crontab](crontab.md) dokumentieren das technische System.

## Suchmaschinen

Die technischen HTML-Seiten bleiben öffentlich über direkte URLs erreichbar, sind jedoch nicht Bestandteil der Sitemap und erhalten die Robots-Metadaten `noindex, follow`. Suchmaschinen dürfen sie abrufen, damit sie den Ausschluss erkennen können. Diese Einstellung ist kein Zugriffsschutz. Downloads und das öffentliche GitHub-Repository bleiben unabhängig davon erreichbar.
