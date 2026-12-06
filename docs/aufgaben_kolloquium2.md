# Aufgaben bis Kolloquium 2

Stand: 5.12.2026. Abgabe Zwischenstand: **Dienstag, 8.12.2026, 23:59** (finale Abgabe im Januar 2027).
Grundlage: schriftliches Feedback zum Kolloquium 1 mit drei Fragen (siehe unten) und `docs/rueckmeldung.md` auf dem Branch `teil2-rueckmeldung`.

Bitte jede Änderung auf einem eigenen Branch mit Pull Request, nicht direkt auf `main`. Erledigtes hier abhaken (`[x]`).

## Die drei Fragen der Dozierenden

1. **Anwendungsfall und Aktualität:** Welche Zielgruppe steht für das Dashboard im Vordergrund, welche Entscheidung soll es unterstützen, und wie aktuell müssen ÖV- und Wetterdaten dafür sein?
2. **Forschungsfragen und Hypothesen:** Welche Entscheidungen zum Data-Engineering-Lifecycle prüfen wir mit unseren Hypothesen? Ansatzpunkt: Wie vollständig müssen die Ankunftszeiten erfasst sein, damit Bus- und Bahnlinien im Dashboard sinnvoll vergleichbar sind?
3. **Speicherwahl:** Welche Anforderungen sprechen dafür, mit MongoDB auch ein dokumentenorientiertes Modell in den Vergleich einzubeziehen? Welche Kriterien geben bei der Speicherwahl für das Dashboard den Ausschlag?

## Vorgeschlagene Antworten (Kurzfassung)

- **Frage 1:** Zielgruppe sind Pendlerinnen und Pendler im Regionalverkehr der Ostschweiz. Entscheidung: «Nehme ich bei der heutigen Wetterlage auf meiner Linie einen früheren Kurs oder plane ich mehr Umsteigezeit ein?» Aktualität: Wetterprognose stündlich, Ist-Daten täglich (Vortag) als Batch; Echtzeit nur als Ausblick. Ehrlich einordnen: +13 Sekunden im Mittel sind für eine Person bedeutungslos, deshalb zeigt das Dashboard pro Linie den Anteil der Halte mit mindestens 3 Minuten Verspätung.
- **Frage 2:** Neue Hypothese H4: Eine Linie ist vergleichbar, wenn mindestens 80 % ihrer Ankünfte gemessen sind (Status REAL). Die Vollständigkeit hängt am Betreiber (PostAuto 97,6 %, Stadtbus St. Gallen 12,6 %). H1 bis H3 werden mit und ohne diesen Filter gerechnet (Sensitivitätsanalyse).
- **Frage 3:** Für die Analyse passt ein spaltenorientiertes System (DuckDB auf Parquet). Für das Dashboard sprechen Abfragen pro Linie, verschachtelte Live-Daten und viele gleichzeitige Leser für ein Dokumentmodell. Kriterien: Abfragemuster, Antwortzeit, gleichzeitige Zugriffe, Aktualisierungsrhythmus, Skalierung, Betrieb/Kosten, Teamkenntnisse. MongoDB kommt bis Januar als gemessener Vergleich dazu.

## Timon Wallroth (Paket A: Konzept, Lifecycle, Präsentation)

- [ ] `docs/konzept.md`: Abschnitt zu Frage 1 (Zielgruppe, Entscheidung, Aktualität pro Datenquelle)
- [ ] `docs/lifecycle.md`: Diagramm nachführen (Parquet als Speicher, Dashboard als Serving, tägliche/stündliche Aktualisierung als nächster Schritt)
- [ ] Präsentation Kolloquium 2 zusammenstellen (15 Min.): Timon Frage 1 und Lifecycle, Enis Frage 2, Aladin Frage 3 und Dashboard (je ca. 5 Min.)
- [ ] Moodle prüfen (Präsentationsreihenfolge, Abgabelink)
- [ ] Abgabe-Branch bis Di 8.12., 23:59 erstellen und Link in Moodle eintragen

## Enis Farizi (Paket C: Wetter, Join, Hypothesen)

- [ ] Frage 2: Skript `src/analyse_vollstaendigkeit.py` von Aladin prüfen (kommt bis So 6.12. im Dashboard-PR) und die Ergebnisse von H1 bis H3 mit und ohne Linien mit wenig Messdaten einordnen (p-Wert und Effektstärke)
- [ ] Bis Mo 7.12.: Kennzahlen pro Linie im Dashboard stichprobenartig mit den eigenen Zahlen vergleichen
- [ ] Eigene Folien zu Frage 2

## Aladin Kermo (Paket B: Ingestion, Storage, Dashboard)

- [ ] Dashboard mit Data-Lifecycle-Ansicht, Linienauswahl, Qualitätshinweis und Übersicht H1 bis H3
- [ ] Export-Skript für das Dashboard (`src/export_serving.py`) und Auswertung zur Vollständigkeit (H4)
- [ ] Frage 3 (Speicherwahl, Kriterien, MongoDB) in `docs/storage_evaluation.md` und Folien

## Hinweis für die Präsentation

Für die Folien, vor allem zu Frage 3 (Speicherwahl) und zum Lifecycle, können Screenshots aus dem Dashboard verwendet werden: `dashboard/index.html` im Browser öffnen (Doppelklick genügt). Passende Ansichten sind «Data Lifecycle» (Phasen, Datenmenge pro Schritt, Speicherwahl), «Datenqualität» (Frage 2) und «Meine Linie» (Frage 1).

## Zeitplan

| Tag | Was |
| --- | --- |
| Sa 5.12. | Aufgaben verteilt, Dashboard-Arbeit startet |
| So 6.12. | Vollständigkeits-Auswertung und Export im Dashboard-PR; Enis prüft |
| Mo 7.12. | Dashboard fertig, Konzept und Lifecycle nachgeführt, Folien entworfen |
| Di 8.12. | Probedurchlauf, Abgabe-Branch und Moodle bis 23:59 |

## Bis Januar (finale Abgabe)

- MongoDB-Vergleich mit Messung (DuckDB gegen MongoDB, gleiche Dashboard-Abfragen)
- Wetterprognose live im Dashboard, tägliche Aktualisierung der Ist-Daten
- H5 (Robustheit der Stationszuordnung) und H6 (Aggregat gegen Einzelhalte)
- README: vollständigen Weg und Parquet-Weg trennen, Export-Skript für die Parquet-Daten, Prüfungen im `ingest_log`
- Feedback aus Kolloquium 2 einarbeiten, finaler Lifecycle und finale Präsentation
