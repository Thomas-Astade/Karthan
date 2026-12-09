# Website build interface / Schnittstelle zur Website-Erstellung

The root entry point `python3 build.py` creates the output directory `dist/` relative to the repository, independently of the current working directory. This temporary implementation requires only Python 3 (standard library). It creates a clearly labelled test page and a machine-readable build manifest; it does not render the author website or upload any files.

## Automation contract

- `python3 build.py`: exit 0 on successful local build, nonzero on failure.
- `python3 build.py --version`: print generator version.
- `python3 build.py --require-production`: fail (exit 2) while only the dummy exists. The final generator will accept the same flag and produce the real site on success.
- `dist/build-info.json`: schema version 1; `mode` is currently `dummy`, `publishable` is `false`. A production deployment must require both a successful production build and a fresh manifest with `mode == "production"` and `publishable == true`. Missing, malformed or unexpected manifests must block deployment. Use a fresh checkout/build directory for unattended builds.
- `dist/` is generated output and is not a source directory. The dummy refuses to overwrite an existing non-dummy website.

Do not deploy the dummy to the live DomainFactory server. Test packaging and transfer only against a separate staging destination. The final generator will retain the entry point, output path and manifest contract. Dependencies will be declared in `requirements.txt` if required. No credentials belong in this repository.

## Deutsch

Der Aufruf `python3 build.py` erzeugt derzeit ausschließlich eine Testseite unter `dist/`. Die produktive Automatisierung muss `python3 build.py --require-production` verwenden und danach `dist/build-info.json` prüfen. Nur `mode: production` und `publishable: true` bei erfolgreichem Build erlauben die Veröffentlichung. Fehlende oder ungültige Angaben verhindern den Upload. Der Dummy liefert bewusst Exitcode 2 für den Produktionsaufruf. Die bestehende Website darf nicht durch die Testseite ersetzt werden.
