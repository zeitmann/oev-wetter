# Plan Option B: Verspätungsprognose für Pendler (Vorplanung)

Stand: 8.12.2026, Branch `teil2-paket-a`. Zweck: Prüfen, ob und wie gut Option B (mindestens zwei Prognosemodelle) für uns machbar ist. Entscheide stehen in `docs/entscheidungsprotokoll.md`, die Quellen in `docs/quellenprofil_wetterprognose.md`. Alles hier ist Planung, nichts davon ist umgesetzt.

## 1. Ziel

Pendlerinnen und Pendler erfahren für die nächsten höchstens 3 Tage, wie hoch das Verspätungsrisiko auf ihrer Linie zu einer bestimmten Stunde ist, auf Grundlage der vorhergesagten Wetterlage und der Verspätungen der Vergangenheit.

## 2. Gewählter Weg für die Wetterdaten (Weg 2)

Training mit gemessenem Wetter (SwissMetNet), Betrieb mit der Lokalprognose von MeteoSchweiz.

**Begründung:**
- Messwerte gibt es lückenlos und einheitlich über den ganzen Zeitraum. Unsere Pipeline aus Teil 1 lädt sie bereits (`src/ingest_wetter.py`: Dateien «historical» und «recent»).
- Ein Archiv vergangener Prognosen gibt es nur bei Open-Meteo und erst ab 29.7.2025. Das wäre eine zweite, fremde Quelle mit offener Lizenz.
- Die Lokalprognose von MeteoSchweiz hat dieselben Parameterkennungen wie die Messwerte (`rre150h0` Niederschlag, `tre200h0` Temperatur, `fu3010h0` Wind). Training und Betrieb lassen sich damit sauber verbinden.

**Nachteil (Train-Serve-Lücke):** Das Modell lernt mit exakten Messwerten, im Betrieb bekommt es Prognosen mit Fehlern. Das kann die Prognosegüte senken. Gegenmassnahme: Ab sofort die Lokalprognose täglich archivieren (Weg 3 als Ergänzung). Damit lässt sich die Lücke später messen.

**Regel für die Merkmale (Parität):** Das Modell darf nur Merkmale verwenden, die es auch in der Lokalprognose gibt. Die Lokalprognose hat keinen Schnee-Parameter. Die Schneehöhe aus Teil 1 (`htoauths`) fällt deshalb als Modellmerkmal weg. Schnee/Frost wird aus Niederschlag und Temperatur abgeleitet.

## 3. Datenlage (geprüft am 7./8.12.2026)

| Daten | Befund | Folge |
| --- | --- | --- |
| Ist-Daten v2 | Monatsarchive auf archive.opentransportdata.swiss von Juli 2025 bis November 2026 (17 Monate). Der Juli 2025 ist mit 728 MB deutlich kleiner als die anderen Monate. Alle weiteren Monate haben rund 1,2 bis 1,45 GB. Für Dezember 2025 bis Juni 2026 gibt es zusätzlich eine ältere Version «ist-daten» (v1). | Mehr Daten sind verfügbar. Es wird nur v2 verwendet, weil sich das Format zwischen v1 und v2 geändert hat. Ob der Juli 2025 unvollständig ist, ist ungeprüft. |
| SwissMetNet-Messwerte | Pro Station gibt es Stundendateien «historical» (Jahrzehnte), «recent» und «now». Welcher Zeitraum «recent» abdeckt, steht in den Metadaten nicht. | Die bestehende Ingestion wählt die Dateien nach Zeitraum. Nach dem Laden der neuen Monate in `ingest_log` auf Lücken prüfen. |
| Lokalprognose, Stationen | Alle 13 unserer Stationen sind als Punkte (Typ «Station») mit `point_id` vorhanden. | Direkter Anschluss an unsere Haltestellenzuordnung, kein neuer räumlicher Join nötig. |
| Lokalprognose, Parameter | Stündlich: Niederschlag, Temperatur, Wind, Böen, Strahlung, Bewölkung. Dazu Quantile (10 % und 90 %) für Niederschlag, Temperatur und Wind sowie die Nullgradgrenze. Kein Schnee. | Als Merkmale genügen Niederschlag, Temperatur und Wind. Die Quantile könnten die Unsicherheit der Prognose abbilden (optional). |
| Lokalprognose, Aufbewahrung | Die STAC-Seite zeigt Einträge mit einem Ablaufdatum etwa drei Tage nach dem Eintrag. Dass ältere Läufe verschwinden, ist daraus nur geschlossen, nicht belegt. | Mit hoher Wahrscheinlichkeit lässt sich die Prognose nicht rückwirkend beziehen. Darum jetzt mit dem Archivieren beginnen. |
| Lokalprognose, Format | CSV, eine Datei pro Parameter mit allen Punkten, Latin1, Zeiten in UTC (Ende des Intervalls). Stundendateien bis etwa 33 MB. | Beim Laden auf die 13 Stationen filtern. So bleibt das Archiv klein. |

## 4. Prognoseeinheit (entschieden: Slot-Ebene, Halt-Ebene bleibt offen, E-09)

Die Prognose gilt für die Zukunft. Welche Fahrten es dann gibt, steht erst im Fahrplan (GTFS). Zwei Möglichkeiten:

| | Halt-Ebene | Slot-Ebene (Linie × Stunde × Wochentag) |
| --- | --- | --- |
| Zielgrösse | Halt ≥ 3 Min. verspätet (ja/nein) | Anteil verspäteter Halte oder Verspätungsrisiko im Slot |
| Zeilen im Training | Tabelle `analyse_halt`: 11,63 Mio. Zeilen für 90 Tage, bei 17 Monaten rund 66 Mio. (Hochrechnung) | Tabelle `analyse_stunde`: 0,93 Mio. Zeilen für 90 Tage, bei 17 Monaten rund 5,3 Mio. (Hochrechnung) |
| Fahrplan für die Zukunft nötig | Ja (GTFS), zusätzliche Quelle | Nein, Slots ergeben sich aus der Vergangenheit |
| Rechenaufwand auf dem MacBook Air | Hoch | Gut machbar |
| Nutzen für Pendler | Einzelne Fahrt | Linie und Stunde, genügt für «früher losgehen» |

Einschätzung: Die Slot-Ebene ist deutlich besser machbar und genügt für den Anwendungsfall. Die Halt-Ebene wäre genauer, bräuchte aber GTFS und viel Rechenzeit. Die Tabelle `analyse_stunde` aus Teil 1 ist schon fast die Trainingstabelle, es fehlen Wochentag und Feiertag. Entscheid: Slot-Ebene, Begründung in E-09 (`docs/entscheidungsprotokoll.md`). Die Halt-Ebene bleibt als spätere Erweiterung offen.

## 5. Modelle und Auswertung (Vorschlag)

- **Baseline:** übliche Verspätungsrate pro Linie, Stunde und Wochentag (ohne Wetter).
- **Modell 1:** logistische Regression. Einfach, gut erklärbar.
- **Modell 2:** Gradient Boosting (zum Beispiel `HistGradientBoostingClassifier` aus scikit-learn). Erfasst Wechselwirkungen.
- **Merkmale:** Niederschlag, Temperatur, Wind (aus der Prognose), Schnee/Frost abgeleitet, Uhrzeit, Wochentag, Feiertag, Linie, Verkehrsmittel.
- **Aufteilung (E-05):** zeitlich. Vorschlag: Training Juli 2025 bis Februar 2026, Validierung März 2026, Test Oktober und November 2026. Der Test auf den jüngsten Monaten ist das nächste an «die Zukunft».
- **Metriken (Vorschlag):** ROC-AUC und PR-AUC zum Vergleichen, Brier-Score und Kalibrierung, weil die Anzeige ein Risiko in Prozent nennt.
- **Forschungsfrage (E-06, nicht bestätigt):** Verbessern Wettermerkmale die Prognose gegenüber der Baseline ohne Wetter?

## 6. Machbarkeit und Risiken

| Bereich | Einschätzung | Begründung |
| --- | --- | --- |
| Datenverfügbarkeit | Gut | Ist-Daten bis November 2026, Messwerte und Prognosepunkte für alle 13 Stationen vorhanden |
| Speicherplatz | Knapp | Auf dem Mac sind 45 GB frei (91 % belegt). 17 Monatsarchive sind zusammen rund 22,5 GB gross. Die DuckDB-Datei wäre hochgerechnet rund 18 GB (Teil 1: 3,2 GB für 90 Tage). Zusammen rund 41 GB. Die Skripte behalten die Zip-Dateien. Entweder nach jedem Monat löschen oder die Halt-Daten als komprimierte Parquet-Dateien aufheben (siehe E-09, damit die Halt-Ebene offen bleibt). |
| Laufzeit der Ingestion | Machbar | Teil 1: 17,07 Mio. gefilterte Halte in 7,8 Minuten (`parameter`-Kennzahlen im Dashboard) bzw. rund 16 Minuten laut `docs/storage_evaluation.md`. Für 17 Monate hochgerechnet etwa 45 bis 90 Minuten, geschätzt. |
| Trainingsaufwand | Machbar auf Slot-Ebene | Rund 5 Mio. Zeilen sind für Logistische Regression und Gradient Boosting auf einem Laptop in Minuten trainierbar. Auf Halt-Ebene wäre es deutlich schwerer. |
| Modellgüte | Unsicher | Der Wettereffekt ist klein (r = 0,07). Das Modell kann vor allem Linie, Uhrzeit und Wochentag lernen. Gut möglich, dass Wetter wenig bringt. Das wäre ein ehrliches, auswertbares Ergebnis, aber kein starker Nutzen. |
| Train-Serve-Lücke | Mittel | Training mit Messwerten, Betrieb mit Prognose. Kleiner Effekt wahrscheinlich, aber ungemessen. Mit dem eigenen Prognosearchiv messbar. |
| Live-Betrieb | Machbar mit Einschränkung | Ein täglicher Job, der die Prognose lädt, das Modell anwendet und die Dashboard-Daten neu schreibt. Das Dashboard bleibt dann eine statische Seite. Als «Deployment-Umgebung» ist das dünn. Ein kleiner Server mit Datenbank wäre stärker und hängt vom Speichervergleich von Aladin ab. |
| Software | Lücke | `scikit-learn` fehlt in `requirements.txt`. |

## 7. Arbeitspakete (Vorschlag, noch nicht verteilt)

1. Prognosearchiv starten: Skript, das stündlich oder täglich die Lokalprognose lädt, auf 13 Stationen filtert und als Parquet ablegt (Ingestion, Orchestration).
2. Ist-Daten Juli 2025 bis November 2026 laden, Speicherplatz vorher klären.
3. Messwerte für denselben Zeitraum laden und auf Lücken prüfen.
4. Slot-Tabelle bauen: Wochentag, Feiertag, Wetter pro Station und Stunde, Zielgrösse.
5. Baseline und zwei Modelle trainieren, zeitlich evaluieren, vergleichen.
6. Dashboard erweitern: Prognose pro Linie und Stunde, mit Hinweis auf die Unsicherheit.
7. Lifecycle-Diagramm, Folien und Begründungen nachführen.

## 8. Offen und nicht geprüft

- Aufbewahrung der Lokalprognose (nur aus dem Ablaufdatum geschlossen).
- Inhalt der Prognosedateien selbst (geprüft ist nur die Punktliste, die Datei war gekürzt, alle 13 Stationen kamen im sichtbaren Teil vor).
- Abdeckung der Messwert-Datei «recent».
- Ob der Juli 2025 in v2 ein vollständiger Monat ist.
- Lizenz von Open-Meteo (nur relevant, falls wir die Prognosegüte mit einer zweiten Quelle vergleichen wollen).
- Ob die Dozentin eine Prognose auf Slot-Ebene als Option B akzeptiert (im Kolloquium nachfragen).
