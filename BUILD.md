# Website build interface / Schnittstelle zur Website-Erstellung

## Stable automation contract

- `python3 -m pip install -r requirements.txt` installs the build dependencies (a virtual environment is recommended on Ubuntu).
- `python3 build.py` generates `dist/` relative to the repository, independently of the current working directory. Successful local preview: exit 0. Failure: nonzero.
- `python3 build.py --version` prints the generator version.
- `python3 build.py --require-production` returns exit 2 until the production release is explicitly enabled. **Do not deploy the preview.**
- `dist/build-info.json` keeps schema version 1. Production deployment requires a successful production build and a fresh manifest with `mode == "production"` and `publishable == true`. Missing, malformed or unexpected manifests must block deployment. Use a fresh checkout for unattended builds.

## Preview 0.3.0

The generator renders both language trees from Markdown; the current chronicle JSON is the source for `chronicle-data.js`. It restores the original v146 header/footer, CSS, the two interactive scripts, calendar controls and character cards. Public book covers and the Aurelia portrait are stored under `assets/images`. Original public static informational pages are retained as templates. New paired Markdown pages are discovered automatically. Original `.html` paths are retained and internal `.md` links are rewritten. `dist/` is generated output, not a source directory. Build output is staged and checked before replacing a recognised dummy or preview. A recognised production output is never overwritten by this version. All preview pages receive `noindex,nofollow`; the preview also contains a disallow-all robots.txt. This does not constitute access control.

The former sample URLs now contain bilingual book introductions; the generated navigation uses corresponding labels. A sitemap of intended public URLs is generated for inspection, but preview robots directives still block indexing. The supplied German and English legal notice and privacy texts are now maintained in the public repository with the author's approval. Visual parity (particularly the overview cards and long council pages), anchor checks, metadata/sitemap and browser interaction tests remain release criteria. The generator does not upload anything. No credentials belong in the repository.

## Deutsch

Der reguläre Aufruf erzeugt nun eine Website-Vorschau statt der Dummy-Seite. Die Schnittstelle der Ubuntu-Automatisierung bleibt unverändert. **Produktiver Upload weiterhin gesperrt:** `--require-production` liefert Exitcode 2; das Manifest kennzeichnet die Vorschau als `mode: preview`, `publishable: false`. Die Live-Website bleibt unberührt. Für die spätere Freigabe müssen die Gestaltung, Interaktionen, rechtlichen Seiten und die technische Produktionsfreigabe abschließend geklärt sein.

## Preview 0.4.0 – layout and validation

The overview cards are generated directly from the Markdown headings, summaries and links. Council and encyclopaedia tables of contents retain their visual treatment and anchors. All relative links and HTML fragment targets are checked during generation. The original source Markdown is not duplicated as HTML templates. Existing preview safeguards remain active. GitHub CI, if enabled, only builds and tests; it never uploads to DomainFactory. Browser navigation is still to be verified on a real HTTP preview.

## Preview 0.5.0 – browser checks

The calendar and character filters are tested in both languages with Chromium. The date calculator rejects an empty day offset instead of interpreting it as zero. The test runner checks month/year transitions, leap years, date arithmetic, chronicle search and filters, date selection by keyboard, character filters and empty-result states. In GitHub Actions the preview is served on a loopback HTTP server; language switching and the persisted language preference are also tested there. Browser test dependencies are separate from the website build dependencies. Run `python -m pip install -r requirements-test.txt`, `python -m playwright install chromium`, `python build.py`, then `python tests/browser_checks.py`. The `--inline` test mode checks generated HTML with its scripts/styles but does not verify HTTP navigation or language persistence. No browser test or CI run publishes the website. The production gate remains closed.

## Preview 0.6.0 – URL compatibility and search metadata

The build verifies every public path in the v146 website archive (HTML pages, scripts, stylesheets, images and sitemap), excluding the internal UPLOAD.txt. The sitemap uses the established canonical language-home URLs (`de/`, `en/`), excludes the language redirect and legal/privacy pages (which remain available), and contains reciprocal DE/EN/x-default links. Canonical and language links and preview robots metadata are checked by tests. The preview remains non-indexable and non-publishable. The GitHub Actions runner is pinned to Ubuntu 24.04 for compatibility with the pinned Playwright version. The domain-root robots.txt is outside this build and must not be overwritten.
