# Entscheidungsprotokoll Teil 2

Hier steht jede Entscheidung mit Datum, Begründung und verworfenen Alternativen. Zweck: In der Präsentation und im Kolloquium können wir jede Wahl aus dem Anwendungsfall begründen (Hinweis der Dozentin vom 7.12.2026). Neue Einträge unten anhängen, alte nicht löschen, sondern als «ersetzt durch E-xx» markieren.

Status der Gruppenabstimmung: Die Einträge E-01 bis E-05 hat Timon am 7.12.2026 getroffen. Die Abstimmung mit Aladin und Enis steht noch aus. Aladins Stand vom 5.12.2026 (`docs/aufgaben_kolloquium2.md`) geht von Serving-Option A mit Live nur als Ausblick aus. E-02 weicht davon ab.

## Ausgangslage (Grundlagen der Entscheidungen)

- **Rückmeldung der Dozentin, 4.11.2026** (`docs/rueckmeldung.md`): Zielgruppe festlegen, zum Beispiel Pendler. Nutzen entstehe nur mit Livedaten, damit Predictions möglich sind. Dazu gehört das Konzept für den Live-Betrieb.
- **Fragen zum Kolloquium 1** (Zwischenfeedback): Anwendungsfall und Aktualität, Forschungsfragen und Hypothesen, Speicherwahl.
- **Mail der Dozentin, 7.12.2026:** Ziel ist, für einen konkreten Anwendungsfall einen passenden Lifecycle zu entwickeln. Ausgehend vom Anwendungsfall: Wer braucht welche Daten wofür? Daraus die Schritte von der Quelle bis zur Bereitstellung ableiten und die Entscheidungen mit den Anforderungen begründen. Forschungsfragen und Hypothesen sollen zur Gestaltung des Lifecycles beitragen. Zwischenstand und Folien bis 8.12.2026, 23:59 Uhr. Finale Abgabe verlängert auf den 13.1.2027.
- **Bewertungsraster LN2:** drei Bereiche (finaler Lifecycle, Transformation Teil 2, Serving), je neun Kriterien (Kohärenz, Vollständigkeit, Skalierbarkeit, Fachlichkeit, Funktionalität, Objektivität, Originalität, Signifikanz, Eigenständigkeit). Das Raster-Dokument selbst liegt nicht im Repo, es sind nur die Kriterien aus `DAENG_Organisatorisches.pdf` (Folie 11) bekannt.
- **Ergebnisse Teil 1:** Starker Niederschlag erhöht die mittlere Verspätung um rund 13 Sekunden (H1, r = 0,07). H2 und H3 sind nicht gestützt, H3 mit umgekehrter Richtung.

## E-01: Zielgruppe sind Pendlerinnen und Pendler (7.12.2026)

**Entscheid:** Pendlerinnen und Pendler im Regionalverkehr der Ostschweiz. Die Entscheidung, die das Dashboard unterstützt: «Nehme ich bei der erwarteten Wetterlage auf meiner Linie einen früheren Kurs, oder plane ich mehr Umsteigezeit ein?»

**Begründung:**
- Die Dozentin hat Pendler als Beispiel genannt und verlangt, dass wir uns festlegen.
- Der Nutzen einer Pendlerin liegt in der Entscheidung vor der Fahrt. Eine Prognose für die nächsten Tage nützt ihr mehr als ein Rückblick auf den Winter 2026. Das ist der Wunsch von Timon als Pendler und passt zur Anforderung der Dozentin.
- Aladins Dashboard ist bereits auf Pendler ausgerichtet (Ansicht «Meine Linie»), es muss nicht umgebaut werden.

**Verworfene Alternativen:**
- **ÖV-Planung** (Fahrplan, Pufferzeiten): Historische Daten würden genügen, der Lifecycle wäre kohärent. Verworfen, weil die Dozentin Livedaten und Predictions als Nutzen nennt und der Bruch zu Aladins Arbeit gross wäre.
- **ÖV-Betrieb** (Disposition): Würde Echtzeit-Ist-Daten brauchen, die wir nicht haben.

## E-02: Serving-Option B, Prognosemodelle mit Auslieferung im Dashboard (7.12.2026)

**Entscheid:** Wir entwickeln mindestens zwei Klassifikationsmodelle, die vorhersagen, ob ein Halt mindestens 3 Minuten verspätet ist (Schwelle aus `docs/konzept.md`, Abschnitt 4). Wir evaluieren und vergleichen sie. Die Prognose wird im Dashboard angezeigt. Serving-Option B ist der Kern, das Dashboard liefert die Ergebnisse aus.

**Begründung:**
- Predictions sind laut Dozentin der Nutzen. Das entspricht Machine Learning und damit Option B (mindestens zwei Modelle entwickeln, evaluieren und vergleichen).
- Ein reines Rückblick-Dashboard (Option A, statische Seite mit JSON-Datei) ist als «Deployment-Umgebung» dünn: kein Server, keine Datenbank, kein Scheduler.
- Der Lifecycle wird breiter gezeigt: Wetterprognose-Quelle (Ingestion), Merkmale und Training (Transformation), Modellausgabe (Storage), Anzeige (Serving), regelmässige Aktualisierung (Orchestration).

**Offen und zu beachten:**
- Der Wettereffekt ist klein (r = 0,07). Ein Modell wird vor allem Linie, Uhrzeit und Wochentag lernen. Darum prüfen wir, ob Wettermerkmale die Prognose gegenüber einer Baseline ohne Wetter verbessern (siehe E-06, Vorschlag).
- Abstimmung mit Aladin und Enis steht aus.

**Verworfene Alternative:** Option A mit Live nur als Ausblick (Aladins Stand vom 5.12.2026). Verworfen, weil Predictions dann nur beschrieben, nicht umgesetzt wären.

## E-03: Prognosehorizont 3 Tage (7.12.2026)

**Entscheid:** Die Prognose reicht höchstens 3 Tage voraus.

**Begründung:**
- Die Genauigkeit der Wetterprognose nimmt mit dem Horizont ab. Dieser Fehler kommt zum Modellfehler hinzu. Ein kürzerer Horizont hält die Gesamtunsicherheit tiefer.
- Die Quellen würden mehr liefern: ICON-CH2-EPS bis 120 Stunden, die Lokalprognose von MeteoSchweiz bis neun Tage (siehe `docs/quellenprofil_wetterprognose.md`). Die Beschränkung ist also eine bewusste Wahl, keine technische Grenze.
- Für die Entscheidung einer Pendlerin (früher losgehen, mehr Umsteigezeit) genügen wenige Tage.

## E-04: Mehr Daten beschaffen (7.12.2026)

**Entscheid:** Wir holen so viele Monate Ist- und Wetterdaten wie nötig, über Januar bis März 2026 hinaus.

**Begründung:**
- Teil 1 deckt nur einen Winterabschnitt ab. Eine Prognose für Dezember 2026 läge ausserhalb des Trainingszeitraums (Limitation in `docs/konzept.md`, Abschnitt 6).
- Mehr Monate machen eine zeitliche Aufteilung in Training und Test belastbarer (siehe E-05).
- Die inkrementelle Übernahme neuer Tage ist ein Thema des Lifecycles, das wir mit einer Messung begründen können (Anregung der Dozentin vom 7.12.2026: inkrementell gegenüber vollständig, Laufzeit der Pipeline).

**Noch nicht geprüft:** Bis zu welchem Datum die Ist-Daten v2 auf opentransportdata.swiss verfügbar sind. Gesucht wurde nur, dass Tagesdateien bis mindestens Februar 2026 existieren.

## E-05: Zeitliche Aufteilung in Training und Test (7.12.2026)

**Entscheid:** Die Daten werden nach Zeit aufgeteilt, zum Beispiel Training bis Februar und Test im März. Keine zufällige Aufteilung.

**Begründung:**
- Halte derselben Fahrt, Linie und Stunde sind einander ähnlich. Bei zufälliger Aufteilung sieht das Modell im Training Nachbarn der Testdaten, das Ergebnis wäre zu gut (Datenleck).
- Die Prognose soll später für zukünftige Tage gelten. Die zeitliche Aufteilung bildet das nach.
- Das stützt die Kriterien Objektivität und Signifikanz.

## E-06: Vorschlag, noch nicht bestätigt: Verbessert das Wetter die Prognose?

**Vorschlag für die Forschungsfrage zum Modell:** Verbessern Wettermerkmale die Prognose, ob ein Halt mindestens 3 Minuten verspätet ist, gegenüber einer Baseline ohne Wetter (übliche Verspätungsrate pro Linie und Stunde)?

**Begründung des Vorschlags:**
- Der Wettereffekt in Teil 1 ist klein. Die Frage zeigt ehrlich, ob das Wetter für Pendler wirklich zählt.
- Die Antwort begründet eine Lifecycle-Entscheidung: Lohnt sich der Aufwand, die Wetterprognose live zu laden?

## E-07: Wetterdaten für die Prognose, Weg 2 (8.12.2026)

**Entscheid:** Training mit gemessenem Wetter (SwissMetNet), Betrieb mit der Lokalprognose von MeteoSchweiz. Zusätzlich ab sofort täglich die Lokalprognose archivieren, damit die Lücke zwischen Training und Betrieb später gemessen werden kann.

**Begründung:**
- Messwerte sind lückenlos und einheitlich, die Pipeline aus Teil 1 lädt sie bereits.
- Ein Prognosearchiv gibt es nur bei Open-Meteo und erst ab 29.7.2025, aus einer zweiten Quelle mit ungeprüfter Lizenz.
- Die Lokalprognose hat dieselben Parameterkennungen wie die Messwerte (`rre150h0`, `tre200h0`, `fu3010h0`) und enthält alle 13 unserer Stationen.

**Nachteil:** Das Modell lernt mit exakten Messwerten und bekommt im Betrieb Prognosen mit Fehlern. Regel dazu: Es werden nur Merkmale verwendet, die es auch in der Lokalprognose gibt. Die Schneehöhe aus Teil 1 fällt als Merkmal weg, weil die Lokalprognose keinen Schnee-Parameter hat.

**Verworfen:** Weg 1 (Open-Meteo für Training und Betrieb) wegen offener Lizenz und fremder Quelle. Weg 3 allein (nur eigenes Archiv) wegen zu kurzer Zeitreihe bis zur Abgabe. Als Ergänzung bleibt es bestehen.

Details: `docs/plan_option_b.md`, `docs/quellenprofil_wetterprognose.md`.

## E-08: Modelle und Metriken wie im Plan (8.12.2026)

**Entscheid:** Wir übernehmen den Vorschlag aus `docs/plan_option_b.md`, Abschnitt 5: Baseline ohne Wetter (Verspätungsrate pro Linie, Stunde und Wochentag), logistische Regression und Gradient Boosting als die zwei Modelle. Metriken: ROC-AUC, PR-AUC, Brier-Score und Kalibrierung.

**Begründung:**
- Option B verlangt mindestens zwei Modelle, die entwickelt, evaluiert und verglichen werden.
- Die logistische Regression ist einfach und gut erklärbar, Gradient Boosting erfasst Wechselwirkungen. Der Vergleich der beiden zeigt, ob mehr Modellkomplexität etwas bringt.
- Die Baseline zeigt, ob das Wetter überhaupt einen Mehrwert liefert. Das ist wichtig, weil der Wettereffekt in Teil 1 klein war (r = 0,07).
- Brier-Score und Kalibrierung, weil das Dashboard ein Risiko in Prozent anzeigt und dieses stimmen muss.

## E-09: Prognoseebene ist die Slot-Ebene, die Halt-Ebene bleibt offen (8.12.2026)

**Entscheid:** Die Prognose gilt pro Linie, Stunde und Wochentag (Slot-Ebene). Die Halt-Ebene (einzelne Fahrt an einer Haltestelle) schliessen wir nicht aus und entscheiden später, ob wir sie zusätzlich umsetzen.

**Begründung für die Slot-Ebene:**
- Der Anwendungsfall verlangt nicht mehr. Die Pendlerin entscheidet «früher losgehen oder mehr Umsteigezeit einplanen», dafür genügt das Risiko pro Linie und Stunde.
- Es braucht keinen Fahrplan für die Zukunft. Auf Halt-Ebene bräuchten wir für die nächsten 3 Tage die geplanten Fahrten (GTFS) als zusätzliche Datenquelle.
- Der Rechenaufwand ist tragbar: hochgerechnet rund 5 Mio. Zeilen für 17 Monate statt rund 66 Mio. auf Halt-Ebene.
- Die Tabelle `analyse_stunde` aus Teil 1 ist schon fast die Trainingstabelle. Es fehlen Wochentag und Feiertag.

**Warum die Halt-Ebene offen bleibt:** Sie wäre genauer auf die einzelne Fahrt. Ob sie sich lohnt, hängt davon ab, wie gut die Slot-Modelle sind und wie viel Zeit bis zum 13.1.2027 bleibt. Entscheid nach der Auswertung der Slot-Modelle.

**Folge, damit die Halt-Ebene nicht verbaut wird:** Die Halt-Daten (`analyse_halt`) werden nicht gelöscht, sondern, wenn der Speicherplatz knapp ist, als komprimierte Parquet-Dateien aufgehoben. Der Plan zum Speicherplatz (nur Slot-Tabelle behalten) gilt deshalb nur, falls die Halt-Ebene verworfen wird.

## E-10: Trainingszeitraum und Aufteilung wie im Plan (8.12.2026)

**Entscheid:** Wir übernehmen den Vorschlag aus `docs/plan_option_b.md`, Abschnitt 5: Training Juli 2025 bis Februar 2026, Validierung März 2026, Test Oktober und November 2026.

**Begründung:**
- Die Aufteilung ist zeitlich (E-05) und bildet nach, dass die Prognose für zukünftige Tage gelten soll.
- Der Test auf den jüngsten Monaten kommt der echten Anwendung am nächsten. Gleichzeitig prüft er, ob das Modell auf einen anderen Zeitabschnitt übertragbar ist.
- Mit Juli 2025 bis November 2026 liegen 17 Monate Ist-Daten v2 vor (Archiv auf archive.opentransportdata.swiss).

**Zu beachten:** Der Juli 2025 ist in v2 deutlich kleiner als die anderen Monate. Vor dem Training prüfen, ob er vollständig ist. Der Trainingszeitraum enthält Sommer und Winter, der Test den Herbst. Das ist eine Limitation für die Aussage zu den Wintermonaten und gehört in die Präsentation.

## E-11: Forschungsfrage weiterentwickelt (8.12.2026)

**Entscheid:** Die Forschungsfrage aus Teil 1 wird auf den Anwendungsfall Prognose (E-01, E-02) ausgerichtet. Die Teil-1-Frage bleibt als Unterfrage 1 erhalten.

**Hauptfrage:** Wie zuverlässig lässt sich das Verspätungsrisiko im Regionalverkehr der Ostschweiz für Pendlerinnen und Pendler für die nächsten drei Tage vorhersagen, und welchen Beitrag leistet die Wetterprognose dazu?

**Unterfragen:**
1. Wie stark beeinflusst das Wetter die Pünktlichkeit, und unterscheidet sich der Effekt nach Verkehrsmittel und Tageszeit? (Teil 1, H1 bis H3)
2. Verbessern Wettermerkmale die Prognose gegenüber einer Baseline ohne Wetter? (E-06)
3. Ab welchem Anteil gemessener Ankünfte ist ein Linienvergleich sinnvoll? (H4)
4. Welcher Speicher beantwortet die Dashboard-Abfragen am besten? (Speichervergleich DuckDB und MongoDB, Aladin)

**Begründung:**
- Die Mail der Dozentin vom 7.12. verlangt, Forschungsfragen und Hypothesen am Anwendungsfall und am Lifecycle auszurichten.
- Teil-1-Ergebnisse (H1 gestützt, H2 und H3 nicht gestützt) bleiben berichtet und beantwortet, nichts verschwindet.
- In den Kursmaterialien steht keine Regel, die eine Anpassung verbietet. Ob die Dozentin das so sieht, am Kolloquium ansprechen.

**Offen:** Nummerierung der Hypothesen mit Aladin und Enis abstimmen (Aladins Liste führt H5 und H6).

## Weitere Einträge

Weitere Entscheide hier ergänzen (Quelle der Wetterprognose, Speicher fürs Dashboard, Modellauswahl). Zur Quelle der Wetterprognose liegt ein Vergleich in `docs/quellenprofil_wetterprognose.md`.
