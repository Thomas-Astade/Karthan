# Aurelia – öffentlicher KI-Zugang

Stand: 2026-12-11. Architekturentwurf, noch nicht implementiert.

## Betriebsstatus

Die bisherige E-Mail-Funktion „Frag Aurelia“ wurde am 11.12.2026 auf Wunsch des Autors vorläufig eingestellt. Die vier aktiven ChatGPT-Aufgaben (Leserpost, Autorenregister, Postfachpflege und Betriebsüberwachung) sind deaktiviert. Die deutsch- und englischsprachigen Angebotsseiten, Navigationseinträge und Einladungen wurden aus den Website-Quellen entfernt; die Sitemap und der Suchindex werden entsprechend neu erzeugt. Die historische Korrespondenz bleibt unverändert erhalten. Eine erneute Aktivierung erfolgt erst nach einer geeigneten technischen Umsetzung und ausdrücklicher Entscheidung des Autors.

## Anforderungen

- Öffentlicher Chat auf der Autorenwebsite, ohne Benutzerkonto; Deutsch/Englisch als Oberfläche, Antworten in der Sprache der Frage.
- OpenAI Responses API, zunächst gpt-5.4-mini, Standardtarif; Modell serverseitig konfigurierbar.
- Monatliches API-Budget 10 USD, 20 Fragen je Besucher und Tag als anfängliches Ziel. Zusätzlich globale Begrenzung, atomare Reservierung konservativ berechneter Anfragekosten vor jedem API-Aufruf, keine automatischen Wiederholungen bei unklarem Abrechnungsstatus. OpenAI-Projektlimit mit harter Durchsetzung zusätzlich aktivieren, sofern verfügbar.
- Keine Websuche, keine Gmail-/Drive-Zugriffe, keine schreibenden Werkzeuge. Keine Speicherung von Gesprächsinhalten auf dem eigenen Server. Anbieter-Aufbewahrung separat prüfen; store=false verwenden.
- Ausschließlich ausdrücklich öffentliche generierte Inhalte als Wissensbasis; keine internen Akten, unveröffentlichten Manuskripte oder Zugangsdaten. Quellenlinks aus einem kontrollierten Index; Romanfakten von Interpretationen unterscheiden. Keine Spoilerwarnungen.
- Generator erzeugt statische Oberfläche und öffentlichen Wissensindex; kein Upload und keine API-Aufrufe während des Builds. Deployment bleibt getrennt.
- PHP-Endpunkt nur bei bestätigter Hosting-Unterstützung; PHP mit cURL, JSON, HTTPS, sicherer privater Konfiguration und transaktionsfähigem Speicher (z.B. SQLite). Schlüssel und Laufzeitdaten außerhalb des Webroots und des Repositorys.
- Serverseitige Größen-, Token-, Frequenz- und Budgetgrenzen; keine HTML-Ausgabe aus Modellantworten, keine ungeprüften Links; keine offenen CORS-Freigaben. Besucherlimit durch datensparsame Kennung, nicht als alleiniger Missbrauchsschutz.
- Standardmäßig deaktiviert bis Konfiguration, Datenschutzprüfung, Tests und bewusste Aktivierung des Dienstes abgeschlossen sind. Die bisherige automatisierte Leserpost bleibt ausgesetzt.

## Einrichtung und Prüfung

1. Separates OpenAI-API-Projekt Aurelia anlegen, Abrechnung und hartes Limit konfigurieren, eingeschränkten Schlüssel erstellen und nur serverseitig hinterlegen.
2. Hosting auf PHP, cURL, SQLite, ausgehendes HTTPS sowie Verzeichnis außerhalb des Webroots prüfen.
3. Generator, Wissensindex, Oberfläche und API-Endpunkt implementieren. Automatisierte Tests insbesondere für Budget, Parallelität, fehlende Konfiguration, Fehlerfälle, Prompt-Injection und öffentliche Quellen.
4. Datenschutzerklärung DE/EN ergänzen, Anbieter-Datenverarbeitung und Aufbewahrung prüfen. Keine echten Leserdaten in Tests.
5. Erst nach erfolgreichem Server-Test öffentlich aktivieren.

API-Dokumentation: https://developers.openai.com/api/docs/guides/spend-limits und https://developers.openai.com/api/docs/pricing
