# Website build interface / Schnittstelle zur Website-Erstellung

## Version 0.7.0

- Install dependencies: `python3 -m pip install -r requirements.txt` (prefer a virtual environment).
- Generate: `python3 build.py`. Output is `dist/` relative to the repository. Exit 0 means generation and built-in checks succeeded; nonzero means failure.
- Version: `python3 build.py --version`.
- The generator has one mode only. It never uploads or decides whether a website should be uploaded.
- `dist/build-info.json` schema 2 identifies the generator as Karthan and records its version and validation statistics. It contains no publication flags.
- Generated output is staged and validated before replacing recognised output. Unknown output directories and symlinks are rejected.
- The bilingual Markdown trees, static templates, images, CSS, chronicle and interactive scripts are the sources. Internal provenance is filtered from generated articles, not from Markdown.
- The sitemap contains canonical and alternate-language URLs. The generated robots.txt allows crawling and references the sitemap. Domain-root robots.txt is outside this project.

## Tests

`python3 -m unittest discover -s tests`

For browser checks install requirements-test.txt and Chromium, generate the site, then run `python tests/browser_checks.py`. Browser tests and generation never upload files.

## Ubuntu-Automatisierung

Die bisherige Schnittstelle mit --require-production und Manifest-Schema 1 entfällt. Die lokale Automatisierung muss vor ihrer nächsten erfolgreichen Übertragung auf die neue Schnittstelle umgestellt werden: frischer Checkout, erfolgreicher normaler Generatorlauf, Prüfung des neuen Manifests und des Zielpfads. Die Übertragung ist eine getrennte Aufgabe. Siehe automation/README.md.

## Volltextsuche / Full-text search (0.11.0)

Der Generator erzeugt je Sprache einen lokalen Suchindex aus den aufbereiteten HTML-Hauptinhalten. Die technische Dokumentation bleibt ausgeschlossen. Die Suche läuft ohne Serverdienst, externe Bibliothek oder Übermittlung der Suchbegriffe im Browser. Dynamisch dargestellte Chronikereignisse sind weiterhin über die eigene Chronik-Suche zugänglich.

Version 0.11.1: responsive search form and result cards, accent-insensitive highlighting with original text offsets, excerpts at whitespace boundaries, and links to the nearest preceding heading. Existing heading IDs are retained; missing IDs are generated. Search index targets are checked by the build tests and search interaction by browser tests.

## Git-Kennung / Git revision (0.11.2)

Jede erzeugte HTML-Seite zeigt in der Fußzeile die ersten zehn Zeichen des tatsächlich ausgecheckten Git-Commits, mit Link zum vollständigen Commit auf GitHub. Das Manifest enthält zusätzlich `git_commit` (vollständige ID) und `git_dirty` (lokale Änderungen in den Eingabebereichen). Nicht versionierte Eingaben werden bei der Prüfung berücksichtigt; ignorierte Dateien bleiben ausgenommen. Bei fehlender Git-Information wird die Kennung ausdrücklich als unbekannt angezeigt (`null` im Manifest). Ein Build ohne Git bleibt möglich. Die Kennung bezeichnet den Quellstand, nicht den Veröffentlichungszeitpunkt. Die Upload-Schnittstelle bleibt unverändert.

## HTTP-Cache (0.11.3)

`assets/server/.htaccess` wird unverändert nach `dist/.htaccess` kopiert und mit den übrigen Dateien übertragen. Die Regel `Header always set Cache-Control "no-cache"` (mit Prüfung auf mod_headers) verlangt eine erneute Validierung vor Wiederverwendung des Browsercaches. ETag und Last-Modified bleiben erhalten. Keine Git-Parameter in Ressourcen-URLs. Nur der Website-Unterordner ist betroffen. Ob der vorgeschaltete nginx den Header auch bei statischen Ressourcen ausliefert, ist nach der Übertragung mit `curl -I https://astade.de/romane/style.css` und einer bedingten Anfrage mit dem aktuellen ETag zu prüfen. Bei fehlendem Header ist die Hosting-Konfiguration zu klären; bei HTTP 500 die Regel zurücknehmen.

## Geografische Arbeitskarte / Geographic working map

Die beiden SVG-Dateien in `assets/images/karthan-working-map-*.svg` sind maßstäbliche Darstellungen der freigegebenen Koordinatentabellen in `de/places.md` und `en/places.md` (50-km-Raster; 1,6 SVG-Einheiten pro km). Der Generator kopiert sie wie andere Bilddateien unverändert. Bei Änderungen der Koordinaten müssen beide SVG-Dateien und beide Tabellen gemeinsam aktualisiert werden. Der Kartenrahmen ist kein Landesumriss. Die Seite `map.md` verlinkt auf die vergrößerbare SVG-Darstellung und die zugrunde liegenden Tabellen.

Der unverbindliche Landesumriss (Entwurf 01) ist als Eckpunktfolge in `data/karthan-outline-draft.json` versioniert. Die beiden SVG-Polygone verwenden dieselben Eckpunkte, mit der bestehenden Abbildung `x = 560 + 1.6 * Ost`, `y = 500 - 1.6 * Nord`. Die Fläche von 179.800 km² ergibt sich aus der Polygonflächenformel. Vor jeder geometrischen Änderung sind Flächengröße, Selbstüberschneidungsfreiheit und die Lage sämtlicher freigegebener Siedlungen innerhalb des Umrisses zu prüfen. Die Darstellung bleibt bis zur Autorenfreigabe als Entwurf gekennzeichnet.

Der Vorschlag zur gemeinsamen Grenze mit Avenor ist in `data/karthan-avenor-border-draft.json` als Folge von nullbasierten Eckpunktindizes des Landesumrisses hinterlegt. Beide Sprach-SVGs zeichnen dieselbe Folge als braun gestrichelte Linie; ihre Länge ist die Summe der Segmentlängen. Eine Änderung des Landesumrisses erfordert auch die Prüfung dieser Zuordnung. Grenzübergänge sind mangels bestätigter Koordinaten nicht eingezeichnet.

Die vorgeschlagene nördliche Gebirgszone und die Positionen der rein illustrativen Bergsymbole sind in `data/karthan-northern-mountains-draft.json` hinterlegt. Beide Sprach-SVGs verwenden dieselben Koordinaten und die bestehende Kartenprojektion. N01 muss am südlichen Zonenrand, N02–N04 innerhalb der Zone liegen. Die Zone darf nicht als Höhenmodell oder endgültiger Gebirgsumriss verstanden werden. Bei geometrischen Änderungen sind die Siedlungsbedingungen sowie die Lage innerhalb des Landesumrisses erneut zu prüfen.

Das vorgeschlagene Flusssystem liegt in `data/karthan-river-system-draft.json`. Die SVGs verwenden dieselben Eckpunkte und die vorhandene Kartenprojektion. Vor Änderungen sind die Streckenlängen Kareth–Anleger (ca. 130 km) und Anleger–S01 (ca. 20 km), die Anschlussstellen der Nebenflüsse und der Lagebezug zu den freigegebenen Siedlungen zu prüfen. Die derzeitigen Polylinien ergeben 129,5 km und 19,9 km. Der südliche Endpunkt ist ein Austritt aus dem entworfenen Landesumriss, keine Mündung. Das Höhenmodell und der Bewässerungskanal bleiben offen.

Die vorgeschlagenen Wald-, Hügel- und Agrarregionen liegen in `data/karthan-landscape-draft.json`. Die beiden SVGs zeigen dieselben fünf Zonen mit Baumzeichen und Feldschraffur. Die Zonen sind nicht flächendeckend und nicht mit tatsächlichen Nutzungsflächen gleichzusetzen. Bei Änderungen sind insbesondere die Lage der Siedlungen S01–S06 (S06 am Rand), W01, O01 und O02 sowie Überschneidungen mit anderen Zonen und dem Gebirge zu prüfen. Das separat dokumentierte Rechenbeispiel verwendet die Dorfakte Lindar v005; es ist keine landesweite Produktions- oder Nutzungsfestlegung.

Die politische Arbeitskarte (`assets/images/karthan-provinces-draft-*.svg`) ergänzt die Landschaftskarte ohne Generatoränderung. Die zwölf Polygone und der vorgeschlagene Grenzflussabschnitt sind in `data/karthan-provinces-draft.json` versioniert. Die Flächen ergeben zusammen 179.800 km². Bei Änderungen sind die lückenlose Aufteilung des Landesumrisses, die acht vorhandenen Provinzkennungen und alle 15 Siedlungszuordnungen zu erhalten bzw. nach ausdrücklicher Freigabe anzupassen. Vier neue Arbeitskennungen sind unverbindlich; Bezirke, Einwohnerzahlen, Provinzhauptorte und Kanaltrasse bleiben offen.

Die Verkehrskarte (`assets/images/karthan-transport-draft-*.svg`) verwendet die Vorschlagsdaten aus `data/karthan-transport-draft.json`. Die zwölf Hauptortlagen (davon elf neu vorgeschlagen), zwei Grenzübergänge und 18 Trassen sind über das gemeinsame relative Koordinatensystem mit Provinz-, Grenz- und Flussentwurf verknüpft. Bei Änderungen sind Provinzzugehörigkeit, Netzverbindungen, Grenzübergangsreihenfolge und die belegte Strecke Anleger–S01 zu prüfen. Straßen sind geometrische Entwürfe; Übergänge über Gewässer und Höhenprofile sind nicht geprüft. Die 15 bestätigten Siedlungen bleiben unverändert.

Die am 11.12.2026 freigegebenen Namen Eldrun, Draukar und der zwölf Provinzen sind in `data/karthan-names-draft.json` als `approved` markiert. Geometrieentwürfe behalten ihren eigenen Entwurfsstatus; Ortskennungen bleiben unverändert. Die elf neuen Hauptortnamen sind separat in `data/karthan-seat-names-draft.json` als Vorschläge hinterlegt.

Die Vorbereitung der Kartenerweiterung nach Avenor verwendet `data/avenor-place-register.json` und den zweisprachigen Abschnitt `places.md#avenor-register`. Grundlage ist der direkte Manuskriptabgleich mit Band I, Archiv v040. Die 15 Arbeitskennungen bezeichnen Schauplätze und einen Fluss, keine neu festgelegten Eigennamen oder Koordinaten. Überfall (Kapitel 13) und Entführung (Kapitel 20) sind getrennt. Bestehende Grenzübergangsvorschläge G1/G2 bleiben unverändert.

Die Reisechronologie für die Avenor-Erweiterung ist in `data/avenor-travel-chronology.json` und `places.md#avenor-travel` (DE/EN) abgelegt. Romanbelege, erschlossene Datierungen und nicht verbindliche Richtwerte aus v036 sind getrennt. Der Textwiderspruch zu Leomars Abreise in Band I, Kapitel 23, wird dokumentiert, nicht im Manuskript korrigiert. Koordinaten und Tagesleistungen sind noch nicht festgelegt.

Nachtrag 11.12.2026: Die freigegebene Zeitkorrektur in Kapitel 23 ist im Romanarchiv v041 umgesetzt. `data/avenor-travel-chronology.json` (Revision 2) und Ortsregister DE/EN führen den Textbefund als behoben; übrige geografische Unsicherheiten bleiben erhalten.

Avenor-Koordinatenentwurf 01: `data/avenor-coordinates-draft.json` und `places.md#avenor-coordinates` (DE/EN). 14 Punktlagen einschließlich unveränderter G1/G2 und ein lokaler Flussabschnitt. Geometrische Lage- und Richtungsprüfungen erfolgreich; Reisezeit-/Straßennetzprüfung und zeichnerische Erweiterung stehen aus. Keine Änderungen an Karthan-Geometrie, Generator oder verbindlichen Namen.

Avenor-Kartenerweiterung 01: vier SVG-Dateien `assets/images/karthan-avenor-{working,transport}-draft-{de,en}.svg`, mit unveränderten ursprünglichen SVG-Koordinaten und um 480 SVG-Einheiten nach Westen erweitertem ViewBox (1,6 Einheiten/km). Die 14 Punktlagen und AV07 stammen aus `data/avenor-coordinates-draft.json`; G1/G2 werden in der Verkehrskarte nicht dupliziert. Alle vorhandenen Polygon- und Polyline-Koordinaten sind unverändert übernommen. SVG-ID-Eindeutigkeit und Vollständigkeit geprüft; vollständiger Website-Build und visuelle Prüfung stehen aus. Die früheren Einzelkarten bleiben verfügbar. Keine neuen Routen oder verbindlichen Ortslagen.

11.12.2026: Die noch offenen Namensvorschläge wurden nach dem Okay zur Fortsetzung der Kartenarbeit übernommen. Alle vier Namensdateien sind als `approved` markiert, die zehn vorhandenen SVG-Karten beschriftet und das zweisprachige Ortsregister erweitert. Polygon- und Polyline-Koordinaten und SVG-IDs sind beim Beschriftungsabgleich unverändert; vollständiger Website-Build und visuelle Kontrolle stehen aus. Keine Etymologie, neuen Geometriefreigaben oder Manuskriptänderungen.

Historische Atlaskarte Entwurf 01: `assets/images/karthan-avenor-atlas-draft-{de,en}.svg`, verlinkt in `map.md#atlas`. 900 × 500 km, 1,8 SVG-Einheiten/km; reine Darstellung aus vorhandenen JSON- und freigegebenen Siedlungskoordinaten, 41 benannte Punkte plus Anleger. Geometriequellen unverändert. Beschriftung mit konservativer Kollisionsprüfung, keine neuen Straßen, Grenzen, Etymologien oder verbindlichen Landschaftsdetails. Provinzgrenzen/-namen verbleiben in der politischen Karte. Vollständiger Build und visuelle Kontrolle nicht ausgeführt.

Interaktive Atlaskarte: native SVG-Links (`href` und `xlink:href`, `target="_top"`) verbinden 42 Punktlagen und 10 Landschafts-/Ländernamen je Sprache mit den passenden Ankern in `places.html`. Einzelne Tabellenzeilen erhalten eigene IDs; die Karten sind über einen horizontal verschiebbaren iframe eingebettet, mit Vollbildlink und vollständiger Textlinkalternative. Keine JavaScript-Abhängigkeit, keine Generatoränderung. Linkziele, Anzahl der Links und unveränderte Kartenkoordinaten im Quelltext geprüft; kompletter Build, tatsächliche Browserbedienung und Veröffentlichung noch nicht verifiziert.

Abschlussprüfung der interaktiven Atlaskarte: GitHub-Prüflauf 57 erzeugte 269 HTML-Seiten und prüfte 9.234 lokale Links sowie 3.006 Fragmentlinks; `test_site` scheiterte danach an einem veralteten Frag-Aurelia-Verweis in `welt/wirklichkeit.md`. Beide Sprachfassungen bereinigt, ohne die Romanwelt-Aussagen zu ändern. Ergänzt: XML-Prüfung aller 52 SVG-Links je Sprache gegen die tatsächlich generierten Ortsregister und Browserprüfungen der eingebetteten und eigenständigen Karte bei Desktop- und Smartphone-Breite. Ergebnisse des erneuten Prüflaufs stehen aus.

Die Startseiten DE/EN enthalten nun einen direkten Navigationslink zur interaktiven Atlaskarte (`map.html#atlas`), unmittelbar neben der Weltübersicht. Ein Test prüft den Link auf beiden generierten Startseiten. Quelltext und Zielanker geprüft; neuer vollständiger Prüflauf und Veröffentlichung noch nicht bestätigt.

Atlaskarte Entwurf 02: Leseransicht an erster Stelle, vollständige Karte ohne horizontalen Beschnitt (responsive 1800:1160, große SVG-Ansicht separat), vier aufklappbare Gruppen der unveränderten wissenschaftlichen Kartentexte. Kartenrahmen, Titelkartusche, Windrose, Pergament, gravurartige Geländezeichen und ein dekorativer Hinweis auf Avenors noch offene Geografie überarbeitet. Alle 42 Punktpositionen, Polygon-/Polyline-Koordinaten und 52 SVG-Links pro Sprache mit der bisherigen Fassung abgeglichen; unverändert. Browser- und Buildtests an die vollständige responsive Kartenansicht angepasst; Ausführung und Veröffentlichung noch nicht bestätigt.

Nachtrag zur Leseransicht: SVG-Wurzel passt sich dem tatsächlichen iframe-Viewport an (100 % Breite/Höhe bei unverändertem ViewBox). Option zum Vergrößern und Verschieben ohne JavaScript ergänzt. Browserprüfung kontrolliert Kartenbreite, Bildverhältnis und Zoom. Frühere CI-Ausführung 58 meldete unabhängig von den Karten einen Glossar-ID-Abgleichfehler; dieser ist nicht Teil der Layoutänderung. Neuer Prüflauf und Veröffentlichung noch nicht bestätigt.

Atlaskarte Entwurf 03: Der äußere `.wrap.page`-Container begrenzte trotz breiterer Karten-Sektion die Ansicht auf 1150 px; nun 94 % der Fensterbreite (max. 2200 px) nur auf der Kartenseite. Organische, weich verlaufende Geländetönung und unregelmäßig platzierte Federzeichen innerhalb der bestehenden Landschaftspolygone, vier unterschiedliche Bergzeichnungen, geglättete Flusskurven durch alle bisherigen Stützpunkte, größere kollisionsgeprüfte Beschriftungen und verkleinerter unterer Eckschmuck. Die Original-Polygon-/Polyline-Koordinaten, 42 Punktpositionen und 52 Links je Sprache sind unverändert; die weich gezeichneten Linien sind eine illustrative Darstellung, keine neuen Gelände- oder Flussfestlegungen. Avenors unbekannte Landschaft bleibt offen. Browserprüfung auf 1640, 1280 und 390 px erweitert; tatsächlicher Testlauf und visuelle Kontrolle noch ausstehend.

Leseransicht: doppelte Kartenüberschrift entfernt, `atlas`-Anker vor die Hauptüberschrift verschoben; technische Beschreibung unverändert in den ersten aufklappbaren Dokumentationsbereich übernommen. Kartendateien, Ortslagen und Links unverändert. Quelltextstruktur geprüft, erneuter Build und Veröffentlichung noch nicht bestätigt.

11.12.2026: Avenors freigegebene geografisch-demografische Eckdaten in `data/avenor-geography.json` und den zweisprachigen Geografie-, Ortsregister- und Kartentexten dokumentiert. Ca. 250.000 km², 6 Mio. Einwohner, 24 Einwohner/km² rechnerisch, neun unabhängige Fürstentümer, keine gemeinsame Hauptstadt. Keine neuen Grenzen, Ortskoordinaten oder Landschaftsgeometrien freigegeben. Quelltextabgleich erfolgt; vollständiger Build und Veröffentlichung noch nicht bestätigt.

Avenor-Landesumriss Entwurf 01: `data/avenor-outline-draft.json`, zweisprachige neue SVG-Arbeitskarten und Dokumentation unter map.md#avenor-outline. Fläche 249725 km², Abweichung -0.110 %, Ausdehnung 605 × 545 km. Geometrisch geprüft: einfaches Polygon, keine Innenüberschneidung mit Karthan, identische gemeinsame Grenze, 9 Avenor-Punkte innerhalb, 2 Übergänge auf der Grenze, 3 karthanische Punkte außerhalb, Vaelis-Stützpunkte innerhalb. Keine Änderung bisheriger Daten oder Atlaskarten. Grenzverlauf bleibt Entwurf; keine Festlegung von Küsten, Nachbarländern, Fürstentumsgrenzen oder neuen Landschaften. Vollständiger Build, visuelle Prüfung und Veröffentlichung nicht bestätigt.

11.12.2026: Avenors Landesumriss 01 und gemeinsame Grenze freigegeben; JSON-Status, zweisprachiges Lexikon und Umrisskarten aktualisiert. Keine Freigabe übriger karthanischer Grenzen, Ortskoordinaten, innerer Grenzen oder Landschaften. Vollständiger Build und Veröffentlichung noch nicht bestätigt.

Historische Atlaskarte Entwurf 04: vollständiger freigegebener Avenor-Umriss im erweiterten Rahmen 2320 × 1380 bei unverändert 1,8 SVG-Einheiten/km. Alle alten Polygon-/Polyline-Stützpunkte, 42 Punktpositionen und 52 Links je Sprache unverändert, CSS und Browser-Seitenverhältnis angepasst. Keine neuen Landschaften. Vollständiger Build, visuelle Prüfung und Veröffentlichung noch nicht bestätigt.

Fürstentümer Avenors Entwurf 01: neun geometrische Voronoi-Zellen im freigegebenen Umriss, `data/avenor-principalities-draft.json`, zweisprachige Arbeitskarten `avenor-principalities-draft-{de,en}.svg` und Dokumentation unter map.md#avenor-principalities. Neun Zellen, Summenfläche 249.725 km², Referenzpunkte innen, keine properen Selbstkreuzungen und Zuordnung aller 11 Punktlagen einschließlich Grenzübergänge geprüft. Bezugspunkte sind keine Hauptorte; keine Namen, Einwohnerverteilung oder inneren Grenzen freigegeben. Keine vollständige visuelle Prüfung oder Buildbestätigung.

Avenor Landschaftsentwurf 01: fünf lokale, nicht flächendeckende Landschaftsmosaike in `data/avenor-landscape-draft.json`, zweisprachige SVG-Arbeitskarten und Beschreibung unter map.md#avenor-landscape. Chronologie und Ortsregister als Grundlage, neue Zonenausdehnungen ausdrücklich Vorschläge. Lage innerhalb freigegebenen Umrisses, zugeordnete Schauplätze innerhalb der Zonen und keine properen Zonenrandkreuzungen geprüft. Keine Ortskoordinaten, Flussgeometrien oder Fürstentumsgrenzen geändert. Historischer Atlas bleibt bis Freigabe unverändert. Build, visuelle Prüfung und Veröffentlichung noch nicht bestätigt.

Avenor großräumige Geografie Entwurf 02: `data/avenor-regional-geography-draft.json`, zweisprachige Arbeitskarten und map.md#avenor-regional-geography. Drei großräumige Landschaftszonen und vier zusammenhängende Flüsse mit hypothetischen Höhenstützpunkten. Prüfung: alle Geometrien innerhalb des freigegebenen Umrisses, keine properen Zonenrandkreuzungen, keine ungewollten Flusskreuzungen, streng abfallende Stützhöhen und identische Zusammenflusshöhen, bestehender Vaelis-Abschnitt unverändert, südlicher Grenzaustritt des Hauptflusses. Lokale Zonen, Ortslagen, innere Grenzen und historischer Atlas unverändert; kein vollständiges Höhenmodell, keine Freigabe. Build, visuelle Prüfung und Veröffentlichung noch nicht bestätigt.
