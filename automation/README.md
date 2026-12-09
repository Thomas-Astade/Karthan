# Ubuntu-Automatisierung

Der Generator erzeugt ausschließlich die Website. Schnittstelle ab Version 0.7.0:

1. Frischen Checkout bereitstellen und Abhängigkeiten installieren.
2. `python3 build.py` ausführen; bei Exitcode ungleich null abbrechen.
3. Das frisch erzeugte `dist/build-info.json` prüfen: schema_version == 2, generator == "Karthan", generator_version vorhanden, pages > 0. Keine Veröffentlichungsflags erwarten.
4. Bei Bedarf zusätzliche Tests ausführen.
5. Die getrennte Übertragungsroutine prüft ihren Zielpfad und überträgt ausschließlich nach /kunden/143135_64853/astade/romane/. Andere Websites und die robots.txt im Domainstamm bleiben unverändert.

Der bisherige Parameter --require-production entfällt. Alte lokale Skripte müssen angepasst werden. Zugangsdaten bleiben ausschließlich lokal. Der Generator enthält weder SSH- noch Upload-Logik.
