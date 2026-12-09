# Ubuntu-Automatisierung

Der Website-Generator liegt in `build.py`. Die Schnittstelle steht in `BUILD.md`.

Die Ubuntu-Automatisierung muss in einem **frischen Checkout** `python3 build.py --require-production` ausführen und danach `dist/build-info.json` prüfen. Nur bei erfolgreichem Build, `schema_version == 1`, `mode == "production"` und `publishable is true` sind Packaging und Upload erlaubt. Der Dummy wird ausdrücklich nicht veröffentlicht.

Die produktive Website darf nicht überschrieben werden, solange kein gesondertes, abgesichertes Live-Deployment mit geprüftem Zielpfad und Rückfallmöglichkeit eingerichtet ist. Staging und Live-Schaltung sind getrennt.

Ein Ubuntu-Installationspaket v001 wurde im zugehörigen Chat zur Verfügung gestellt. Zugangsdaten gehören ausschließlich in lokale Konfigurationsdateien, niemals in GitHub oder ZIP-Archive.
