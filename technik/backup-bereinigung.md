# Backup-Bereinigung

## Zweck und Geltungsbereich

Die Bereinigung des Google-Drive-Ordners `ChatGPT-Backup` reduziert redundante Arbeits- und Sicherungsstände, ohne eigenständige Inhalte oder die Wiederherstellbarkeit zu gefährden. Die Regeln gelten projektübergreifend für diesen Sicherungsordner. Die Entscheidung über die Bereinigung erfolgt ausschließlich manuell. Es gibt keinen automatischen Bereinigungsauftrag und keine automatische Löschung aufgrund von Alter oder Versionsnummer.

Die automatische Spiegelung und der Sicherungsnachweis sind davon getrennt. Sie bleiben unverändert in Betrieb.

## Voraussetzungen vor jeder Bereinigung

- Ausschließlich den vorgesehenen Backup-Ordner bearbeiten. Andere Drive-Ordner, Arbeitsverzeichnisse und den separaten Nachweisordner nicht verändern.
- Identität des vorgesehenen Eigentümerkontos und private Freigaben des Ordners und der betroffenen Dateien prüfen. Bei unklarer Identität, Freigabe oder fehlender Prüfmöglichkeit abbrechen. Die konkreten privaten Kontodaten und Ordnerkennungen gehören nicht in die öffentliche Dokumentation.
- Den vollständigen aktuellen Drive-Bestand und den lokalen Sicherungsnachweis aus dem separaten privaten Nachweisordner abrufen. Unvollständige Auflistungen sind keine Entscheidungsgrundlage.
- Der Nachweis muss vollständig, fehlerfrei und aktuell sein (höchstens 90 Minuten seit Prüfende). Bei ausgeschaltetem Rechner oder veraltetem Nachweis wird die Bereinigung bis zu einem neuen erfolgreichen Nachweis zurückgestellt.
- Für jedes auszusortierende Archiv und seine maßgeblichen Nachfolger müssen Dateiname bzw. relativer Pfad, Byte-Größe und SHA-256-Prüfsumme zwischen Drive und lokalem Nachweis übereinstimmen. Der Nachweis muss für jedes dieser Archive `ZIP-STATUS: OK` ausweisen. Ein erfolgreicher Cloud-Upload allein ist kein Nachweis lokaler Speicherung.

## Aufbewahrungsregeln

| Archivart | Regel |
| --- | --- |
| Fortlaufende Archivreihe | Mindestens die beiden neuesten vollständigen, lokal bestätigten und integritätsgeprüften Versionen behalten. |
| Älterer Zwischenstand | Nur aussortieren, wenn die beiden aufbewahrten Nachfolgeversionen seinen vollständigen Inhalt nachweislich abdecken. |
| Neuere, noch nicht lokal bestätigte Version | Behalten; sie zählt nicht als bestätigter Ersatz. |
| Eigenständiges Einzel- oder Teilarchiv | Behalten, sofern kein vollständiger Ersatz nachgewiesen ist. |
| Veröffentlichungs-, Bild-, Hörbuch-, Betriebs- und historische Dokumentationsarchive | Behalten, soweit sie eigenständige oder weiterhin benötigte Inhalte enthalten. |
| Unklare Zugehörigkeit, unvollständiges Archiv oder widersprüchliche Prüfdaten | Nicht aussortieren. |

Eine höhere Versionsnummer, ein späteres Datum, eine größere ZIP-Datei oder ein ähnlicher Name allein beweisen nicht, dass ein Archiv entbehrlich ist.

## Inhaltlicher Vergleich

1. Archivfamilie und bestätigte Nachfolger eindeutig bestimmen.
2. ZIP-Inhaltsverzeichnisse und tatsächliche Dateiinhalte vergleichen; enthaltene relative Pfade, Dateigrößen und Prüfsummen berücksichtigen.
3. Umbenannte Dateien nur dann als enthalten werten, wenn die Zuordnung und inhaltliche Übereinstimmung eindeutig nachgewiesen sind.
4. Bei kumulativen Archiven auch Kapiteltexte, Änderungs- und Lektoratsprotokolle, Entscheidungsgrundlagen und weitere Begleitdateien berücksichtigen. Geänderte Fassungen sind nicht allein wegen eines gleichen Dateinamens ein Ersatz; der relevante frühere Informationsstand muss nachweislich erhalten sein.
5. Archive mit eigenständigen Informationen oder nicht nachweislich ersetzten Inhalten vollständig behalten. Bei Zweifeln keine Löschung durchführen.

## Sonderfall: vollständig durch Git abgedeckte Website-Archive

GitHub ist die maßgebliche Versionsverwaltung für öffentliche Website-Quellen, Generator, Programme und technische Dokumentation. Für vollständig durch Git abgedeckte Inhalte werden keine zusätzlichen ZIP-Sicherungen benötigt.

Alte Website-, Build-, Redaktions- und Weltlexikonarchive dürfen auch dann aussortiert werden, wenn keine zwei ZIP-Nachfolger verbleiben, sofern ihre vollständige Abdeckung durch die Git-Historie und gegebenenfalls durch eine konsolidierte private Dokumentationssicherung konkret nachgewiesen ist. Auch hier gelten die Voraussetzungen zur lokalen Bestätigung, ZIP-Integrität und zum Inhalts- und Prüfsummenvergleich.

Nicht in Git enthaltene private Redaktionsunterlagen und sonstige eigenständige Inhalte müssen in einem geprüften, lokal bestätigten Archiv erhalten bleiben. Persönliche Konfigurationen, Zugangsdaten und private Dokumente dürfen nicht zur Herstellung der Git-Abdeckung veröffentlicht werden. Der bloße Wechsel zu GitHub rechtfertigt keine Löschung.

## Durchführung

- Vor dem Eingriff die aussortierbaren Archive eindeutig identifizieren und ihre Anzahl sowie Gesamtgröße erfassen.
- Nur die überprüften Dateien in den Google-Drive-Papierkorb verschieben. Nicht endgültig löschen und den Papierkorb nicht leeren.
- Anschließend den aktiven Drive-Bestand erneut vollständig abrufen und kontrollieren, dass ausschließlich die vorgesehenen Dateien fehlen und die zu erhaltenden Versionen weiterhin vorhanden sind.
- Ergebnis mit Anzahl vorher/nachher, aussortierten Archivnamen, Datenmenge und gegebenenfalls offenen Prüfungen dokumentieren. Unvollständige oder fehlgeschlagene Aktionen nicht als Erfolg ausgeben.

## Automatische lokale Aktualisierung und Kontrolle

`karthan-backup-sync.sh` spiegelt den aktiven Drive-Bestand alle fünf Minuten ausschließlich nach `~/ChatGPT-Sicherungen/`. Auch lokale Dateien, die im aktiven Drive-Bestand fehlen, werden bei einer erfolgreichen Spiegelung entfernt. Es gibt keine Rückspiegelung vom Rechner nach Drive. Back In Time übernimmt die historische lokale Sicherung gemäß seiner lokalen Konfiguration.

`karthan-backup-report.sh` erstellt stündlich zur Minute 17 einen neuen Sicherungsnachweis mit Dateinamen, Größen, SHA-256-Prüfsummen und ZIP-Integritätsstatus und lädt ihn in einen separaten privaten Drive-Ordner hoch.

Nach einer Bereinigung wird der neue Nachweis mit dem aktuellen Drive-Bestand abgeglichen:

- Prüfzeitpunkt liegt nach der Bereinigung und der anschließenden Spiegelung.
- Anzahl, Dateinamen, Byte-Größen und SHA-256-Prüfsummen stimmen überein; keine fehlenden, überzähligen oder veränderten Archive.
- Alle ZIP-Archive sind fehlerfrei; `FEHLER: 0` und `GESAMTSTATUS: OK`.

Erst dieser Abgleich bestätigt die lokale Aktualisierung. Eine erfolgreiche Papierkorb-Aktion allein bestätigt lediglich die Änderung auf Google Drive. Ein ausgeschalteter Rechner oder eine fehlgeschlagene Prüfung erfordert einen erneuten Nachweis, keine Lockerung der Bereinigungsregeln.

Siehe auch [Architektur](architektur.md), [Hilfsprogramme](hilfsprogramme.md), [Crontab](crontab.md) und [Coding-Regeln](coding-regeln.md).
