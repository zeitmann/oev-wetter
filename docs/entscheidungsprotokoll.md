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

## E-12: Speicherplatz für 17 Monate Ist-Daten, Variante B auf dem Mac (8.12.2026)

**Frage:** Auf dem Mac sind rund 45 GB frei (91 % belegt). Wo und wie laden wir Juli 2025 bis November 2026 (518 Tage)?

**Befund: Die Schätzung in `docs/plan_option_b.md`, Abschnitt 6 (rund 41 GB), ist zu tief.** Sie lässt die gefilterten Tages-CSV aus. `src/ingest_istdaten.py` legt sie unverändert in `data/raw/istdaten/` ab (Rohdatenschicht) und behält zusätzlich die Monats-Zips (gelöscht wird nur die entpackte Tagesdatei). Mit den Skripten, wie sie heute sind, ergibt sich:

| Posten | Bedarf | Grundlage |
| --- | --- | --- |
| Monats-Zips (17) | ca. 22,5 GB | Archivseite, Plan Abschnitt 3; werden nicht gelöscht |
| Gefilterte Tages-CSV | ca. 23 GB | Gemessen an `data/sample/2026-01-15_IstDaten_ostschweiz.csv.gz`: 206 752 Zeilen, 48,2 MB roh (233 Byte pro Zeile). Teil 1: 17,07 Mio. Zeilen in 90 Tagen, also ca. 44 MB pro Tag, hochgerechnet auf 518 Tage |
| DuckDB-Datei | ca. 18 GB | Teil 1: 3,2 GB für 90 Tage, hochgerechnet |
| Parquet `analyse_halt`, `analyse_stunde` | ca. 2 GB | grobe Schätzung |
| **Summe, Skripte unverändert** | **ca. 66 GB** | passt nicht auf 45 GB |

Hochrechnungen sind linear und ungemessen. Der Testlauf Oktober und November 2026 liefert die gemessenen Werte pro Monat.

**Optionen (Zahlen in GB ohne Sicherheitsreserve; macOS braucht freien Platz zum Arbeiten):**

A bis C bauen aufeinander auf (B enthält A, C enthält B).

| | A: Mac, Zips nach jedem Monat löschen | B: A und gefilterte CSV komprimieren | C: B und `halt` nur als Parquet | D: Geschäftslaptop | E: externe SSD |
| --- | --- | --- | --- | --- | --- |
| Bedarf | ca. 43, kurzzeitig ca. 45 | ca. 24 | ca. 6 bis 8 | unbekannt, hängt vom freien Platz ab | wie Skripte unverändert (ca. 66), dort unkritisch |
| Code ändern | nein, nur Zip von Hand löschen | klein: gefilterte CSV mit gzip schreiben (DuckDB liest sie ohne Änderung) | gross: `transform.py` und Ingestion auf Parquet umstellen, Slot-Tabelle in DuckDB | nein | nein |
| Vorteile | keine Codeänderung, Ablauf wie in Teil 1 | Rohdatenschicht bleibt erhalten, Datenbank und Ablauf wie in Teil 1 | kleinster Bedarf, passt zu E-09 (Halt-Ebene bleibt offen, Parquet) und zum Hinweis der Dozentin auf Parquet | Mac bleibt frei, evtl. mehr Platz | keine Änderung am Ablauf, Mac bleibt nutzbar |
| Nachteile | Mac praktisch voll (45 GB frei), Abbruch bei vollem Datenträger möglich, Zip bei Fehlern neu laden | Mac mit ca. 24 GB belegt, Platz für weitere Arbeit knapper | Abweichung vom Ablauf «ein Befehl» aus Teil 1, mehr Testaufwand, Risiko vor der Abgabe | Firmengerät für Studienarbeit: Regeln des Arbeitgebers klären, mögliche Proxy- oder Firewall-Sperren (`ingest_wetter.py` erzwingt TLS 1.2 wegen Schul-/Windows-Netzen), Sync auf Firmen-Cloud möglich, zwei Rechner heisst Ergebnisse übertragen | Kosten, Anschaffung, USB-Geschwindigkeit |

Kombinationen sind möglich, zum Beispiel D zum Laden und Verarbeiten und nur die Slot-Tabelle (rund 5,3 Mio. Zeilen, laut Plan) auf den Mac. Zusätzlich möglich, aber mit Folge für E-10: weniger Monate laden (spart nur rund 6 % pro Monat und verkürzt den Trainingszeitraum).

**Zu beachten für jede Option:**
- Der Testlauf (61 Tage) braucht gemessen am Plan ca. 9 GB (Zips 2,8 / CSV 2,7 / DB 2,2 / Parquet bis 0,5 / Tagesdatei 0,6) und passt auf den Mac. Er ist von der Entscheidung unabhängig und liefert die gemessenen Zahlen dafür.
- `ingest_wetter.py` und `transform.py` überschreiben versionierte Dateien (`docs/ergebnisse/*.csv`, `parameter.json`, `data/stammdaten/*.csv`, `data/sample/wetter_stunden.csv`). Läufe für neue Zeiträume gehören deshalb auf einen eigenen Branch, nicht auf `abgabe-teil2`.

**Entscheid (Timon, 8.12.2026, 10:56 Uhr):** Variante B auf dem Mac, also die Monats-Zips nach jedem Monat löschen (A) und die gefilterten Tages-CSV mit gzip schreiben. Die Daten bleiben auf der internen Platte. Läufe für neue Zeiträume gehen in ein Worktree (`/Users/Wallroth/github/oev-wetter-test`, Branch `teil2-testlauf`), nicht auf `abgabe-teil2`. Dieser Entscheid ersetzt den Entscheid für E (Stick, 10:40 Uhr) und davor D (Laptop, 10:12 Uhr).

**Grund für den Wechsel weg vom Stick (gemessen am 8.12.2026):** Schreibtest mit `dd` (2000 MB geplant). Nach 18,5 Sekunden waren 538 MB geschrieben (29 MB/s), nach 126 Sekunden erst 539 MB (im Schnitt 4,3 MB/s). Dazwischen schrieb der Stick praktisch nichts mehr. Für die Schreiblast der Vollladung (grob 70 bis 100 GB) ist er damit nicht brauchbar.

**Begründung für B (aus den Optionen, von Timon bestätigt am 8.12.2026, 11:39 Uhr, nach dem Testlauf in E-15):**
- Der Platz genügt: Der Bedarf liegt bei ca. 24 GB (DuckDB 18, gzip-CSV 1,7, Parquet 2, kurzzeitig 1 Zip und 1 Tagesdatei 2), auf dem Mac sind 48 GB frei (gemessen am 8.12.2026). Es bleiben ca. 24 GB Reserve.
- Die Codeänderung ist klein: In `src/ingest_istdaten.py` wird die gefilterte CSV mit gzip geschrieben (Dateiendung `.csv.gz`, DuckDB liest sie über die Endung). Sie ist im Worktree (`teil2-testlauf`) gemacht und nicht committet. Der Testlauf hat gezeigt, dass DuckDB die `.csv.gz`-Dateien liest (E-15).
- Die Rohdatenschicht (gefilterte Tages-Rohdaten, unverändert) bleibt erhalten, der Ablauf bleibt wie in Teil 1.
- Es braucht weder den Laptop (Windows 11, Einrichtung) noch den Stick.

**Offen bei B:** Die Zips müssen nach jedem Monat von Hand gelöscht werden. Reserve von ca. 24 GB ist knapp bemessen, der Testlauf liefert die gemessenen Zahlen. Rückfall: D (Laptop) oder C (`halt` nur als Parquet).

**Ersetzter Entscheid E (Timon, 8.12.2026, 10:40 Uhr):** Variante E in der Form «USB-Stick am Mac». Der Stick hat 128 GB (114 GB nutzbar) und war NTFS formatiert. Der Mac kann NTFS nur lesen (Schreibtest: «Read-only file system»), der Stick wird deshalb auf exFAT umformatiert. Läufe für neue Zeiträume gehen in ein Worktree auf dem Stick (`/Volumes/Untitled/oev-wetter-test`, Branch `teil2-testlauf`), nicht auf `abgabe-teil2`. Dieser Entscheid ersetzt den früheren Entscheid für D (Geschäftslaptop, 10:12 Uhr).

**Frühere Begründung für E (ersetzt):**
- Der Platz genügt: 114 GB nutzbar gegenüber ca. 66 GB Bedarf mit den Skripten wie heute. Auf dem Mac sind 48 GB frei (gemessen 8.12.2026), davon bleibt alles unberührt.
- Die Skripte und Befehle bleiben unverändert und laufen auf dem Mac, auf dem sie schon eingerichtet sind. Beim Laptop (Windows 11) wären die Befehle umzuschreiben und Python, Repo und Netz einzurichten.
- Es sind keine Klärungen mit dem Arbeitgeber nötig (Regeln, Firmennetz, Hochladen in eine Schul-Cloud).
- Kosten: keine, der Stick ist vorhanden.

**Frühere Prüfpunkte für E (ersetzt, der Schreibtest ist durchgefallen):**
- Format exFAT (bei FAT32 scheitert die DuckDB-Datei von ca. 18 GB am Dateilimit von 4 GB).
- USB-Anschluss mit USB 3 oder schneller, Schreibgeschwindigkeit.
- DuckDB auf exFAT ist von uns nicht geprüft, der Testlauf Oktober und November zeigt es.
- Der Stick ist die einzige Kopie der geladenen Daten. Die Rohdaten sind öffentlich und lassen sich neu laden. Den Stick nie während eines Laufs abziehen.
- Rückfall bei Problemen: Variante D (Geschäftslaptop).

**Ersetzter Entscheid D (Timon, 8.12.2026, 10:12 Uhr):** Geschäftslaptop zum Laden und Verarbeiten der 17 Monate. Ersetzt, weil der Stick den Aufwand einer Einrichtung auf Windows 11 vermeidet. Frühere Begründung:
- Mit den Skripten wie heute braucht der Datenbestand ca. 66 GB, auf dem Mac sind 45 GB frei. A (ca. 43 GB, kurzzeitig 45 GB) liesse den Mac praktisch voll.
- B und C vermeiden das nur mit Codeänderungen in Ingestion und Transformation. Bei C ist das Risiko vor der Abgabe am grössten, und es weicht vom Ablauf «ein Befehl» aus Teil 1 ab.
- Auf dem Laptop bleiben die Skripte unverändert, der Ablauf bleibt wie in Teil 1.

**Frühere Klärungspunkte für D (gelten nur, falls D als Rückfall nötig wird; Laptop mit Windows 11, Studienarbeit auf dem Firmengerät ist laut Timon erlaubt):**
- Freier Platz auf dem Laptop. Bei unveränderten Skripten ca. 66 GB, sonst A oder B zusätzlich anwenden.
- Regeln des Arbeitgebers für die Studienarbeit auf dem Firmengerät.
- Erreichbarkeit von `archive.opentransportdata.swiss` und `data.geo.admin.ch` aus dem Firmennetz.
- Python 3.12 und `pip install -r requirements.txt` auf dem Laptop.
- Weg der Ergebnisse auf den Mac, zum Beispiel nur die Slot-Tabelle. Dabei die Regeln des Arbeitgebers für das Hochladen von Firmengeräten in eine Schul-Cloud beachten.

**Verworfene Alternativen (Gründe laut Optionsübersicht und Messung):** A allein (Mac praktisch voll, ca. 43 GB bei 48 GB frei), C (grosse Codeänderung, Risiko vor der Abgabe), D (Einrichtung auf Windows 11, bleibt Rückfall), E mit dem vorhandenen Stick (Schreibtest: Dauertempo viel zu tief). Eine schnellere externe SSD wäre ein möglicher Ersatz, wurde aber wegen der Kosten nicht weiterverfolgt.

Abstimmung mit Aladin und Enis steht aus.

## E-13: Hypothesen für Teil 2: H1 bis H4, Modell = H5, Aggregat gegen Einzelhalte = H6 (8.12.2026)

**Entscheid (Timon, 8.12.2026):** Die Hypothesen für Teil 2 sind H1 bis H4 (unverändert), H5 (Modellvergleich) und H6 (Aggregat gegen Einzelhalte). Aladins Stichwort H5 «Robustheit der Stationszuordnung» entfällt, sein H6 bleibt inhaltlich bestehen. H1 bis H3 werden nicht umformuliert. Das schliesst den offenen Punkt zur Nummerierung aus E-11.

| Nr. | Hypothese | Unterfrage | Stand |
| --- | --- | --- | --- |
| H1 bis H3 | Wortlaut wie in Teil 1, Test wird auf Juli 2025 bis November 2026 wiederholt (Entscheid Timon, 8.12.2026) | 1 | Ergebnisse aus Teil 1 (nur Januar bis März 2026): H1 gestützt, H2 und H3 nicht gestützt. Wiederholung auf 17 Monaten siehe E-16 |
| H4 | Eine Linie ist vergleichbar, wenn mindestens 80 % ihrer Ankünfte gemessen sind (Status REAL) | 3 | Code und Dashboard vorhanden |
| H5 | Wettermerkmale verbessern die Vorhersage, ob ein Slot mindestens 3 Minuten verspätet ist, gegenüber einer Baseline ohne Wetter (Brier-Score und PR-AUC im Testzeitraum Oktober und November 2026) | 2 | Formulierung bestätigt (Timon, 8.12.2026, 11:39 Uhr). Entscheidungsregel für «verbessert» (`docs/konzept.md`, Abschnitt 5) bestätigt (Timon, 12:05 Uhr) |
| H6 | Die Aussage zu H1 (und zur Modellgüte) bleibt gleich, wenn auf Slot-Ebene (Linie × Stunde) statt auf Halt-Ebene ausgewertet wird | 1 und 2 | Formulierung bestätigt (Timon, 8.12.2026, 11:39 Uhr). Test (`docs/konzept.md`, Abschnitt 5) bestätigt (Timon, 12:05 Uhr) |

**Begründung:**
- H6 belegt E-09 mit einer Messung: Die Slot-Ebene wurde gewählt, weil sie für den Anwendungsfall genügt. H6 prüft, ob dabei Information verloren geht. Es ist dieselbe Kontrolle, die `docs/konzept.md`, Abschnitt 5, schon als «falls Zeit bleibt» nennt (Abhängigkeit der Halte einer Fahrt).
- Das Modell braucht eine Hypothese, weil es der Kern von Option B ist (E-02, E-06, E-08).
- H1 bis H3 bleiben im Wortlaut, weil sie in Teil 1 so präsentiert und ausgewertet wurden. Nachträgliches Anpassen nach den Ergebnissen würde die Objektivität schwächen. E-11 hält fest, dass nichts verschwindet.
- Die Fragen der Dozierenden zum Kolloquium 1 verlangen, dass Hypothesen Lifecycle-Entscheide prüfen. H4 prüft die Filterung nach Datenqualität, H6 die Wahl der Slot-Ebene, H5 den Nutzen der Wetterprognose im Betrieb.

**Wiederholung von H1 bis H3 auf dem erweiterten Zeitraum (Entscheid Timon, 8.12.2026):**
- Teil 1 deckt nur Januar bis März 2026 ab, also Winter. Die Wiederholung prüft, ob der Befund (H1 gestützt, H2 und H3 nicht) auch im Sommer und Herbst gilt. Die Limitation steht in `docs/konzept.md`, Abschnitt 6.
- Teil 2 verlangt eine abschliessende Datenanalyse samt Hypothesentest (`docs/rahmenbedingungen_teil2.md`).
- Der Wortlaut bleibt gleich, nur die Datengrundlage wird grösser. Ein anderes Ergebnis ist ein Befund und wird so berichtet.
- Zu beachten: Die Schwelle «starker Niederschlag» (90. Perzentil) wird für den neuen Zeitraum neu berechnet und weicht von Teil 1 ab. Die Wiederholung umfasst die Testmonate Oktober und November 2026. Die Modellmerkmale für H5 stehen im Plan (Abschnitt 5) fest und werden nicht aus diesem Test abgeleitet.
- Verworfen: nur Teil-1-Ergebnisse berichten (Teil 2 hätte keinen eigenen Hypothesentest), Wortlaut ändern (passt nicht mehr zu Teil 1).

**Verworfene Alternativen:**
- **H5 «Robustheit der Stationszuordnung» behalten (Option 1):** prüft einen Teil-1-Entscheid (30 km und 500 m Höhendifferenz), der für Option B nebensächlich ist. Zwei zusätzliche Tests bis 13.1.2027.
- **H5 und H6 beide streichen (Option 2):** E-09 bliebe begründet, aber nicht gemessen.
- **Modellfrage ohne Hypothesennummer (Option 4):** Der Modellvergleich wäre in den Folien nicht als Hypothese sichtbar, obwohl er der Kern von Option B ist.

**Nachtrag (Timon, 8.12.2026, 11:39 Uhr):** Formulierung von H5 und H6 bestätigt. `docs/konzept.md`, Abschnitte 3 und 5 sind nachgeführt (nicht committet). Die Entscheidungsregel für H5 und der Test für H6 hat Timon um 12:05 Uhr bestätigt.

**Offen:**
- Aladin informieren, dass sein H5 entfällt (`docs/aufgaben_kolloquium2.md` nennt es noch). Abstimmung mit Aladin und Enis steht aus.
- `docs/konzept.md`, Abschnitt 8.1 war zu diesem Zeitpunkt noch nicht angepasst (inzwischen nachgeführt, eigener Commit).

## E-14: Zielvariable auf Slot-Ebene: gewichtete Klassifikation (8.12.2026)

**Entscheid (Timon, 8.12.2026, 11:39 Uhr):** Option (i), gewichtete Klassifikation. Die Optionen (ii) und (iii) sind verworfen, Gründe in der Tabelle unten.

**Frage:** ROC-AUC und PR-AUC (E-08) brauchen 0/1-Labels. Die Trainingszeile ist aber ein Slot (E-09) und fasst viele Halte zusammen. Eine Slot-Zeile ist hier: Linie × Station × Datum × Stunde, wie `analyse_stunde` aus Teil 1, ergänzt um Wochentag und Feiertag. Die Station gehört dazu, weil das Wetter an der Station gemessen wird und eine Linie mehrere Stationen berührt.

| Option | Zielgrösse | Vorteile | Nachteile |
| --- | --- | --- | --- |
| (i) Gewichtete Klassifikation | Zwei Zeilen pro Slot-Zeile: `y = 1` mit Gewicht = Anzahl verspäteter Halte, `y = 0` mit Gewicht = Anzahl pünktlicher Halte | Zielgrösse bleibt «Halt mindestens 3 Min. verspätet» (E-02). Ausgabe ist eine Wahrscheinlichkeit, wie sie das Dashboard in Prozent zeigt. Keine neue Schwelle. E-08-Metriken anwendbar (mit Gewichten). Gleiche Likelihood wie auf Halt-Ebene mit denselben Merkmalen, also vergleichbar für H6 und für die spätere Halt-Ebene (E-09) | Doppelte Zeilenzahl (rund 10 Mio. statt 5 Mio. laut Plan). Slot-Zeilen mit vielen Halten zählen mehr. Halte derselben Fahrt sind nicht unabhängig (Limitation wie in Teil 1) |
| (ii) Label «Anteil verspäteter Halte ≥ x %» | 0/1 pro Slot-Zeile | Einfach, rund 5 Mio. Zeilen | x ist willkürlich und lässt sich aus dem Anwendungsfall nicht ableiten. Information geht verloren. Weicht von E-02 ab. Eine Prozentanzeige wäre schwer zu erklären |
| (iii) Regression auf den Anteil verspäteter Halte | stetig pro Slot-Zeile | Natürlich auf Slot-Ebene, rund 5 Mio. Zeilen. Option B erlaubt Regression | ROC-AUC und PR-AUC entfallen, E-08 müsste geändert werden. Der Anteil ist bei Slot-Zeilen mit wenigen Halten sehr verrauscht (0, 0,33, 1), Gewichtung nötig |

**Empfehlung von Claude (vom Nutzer erbeten), von Timon übernommen:** Option (i).
- Sie ändert keinen bisherigen Entscheid (E-02, E-08, E-09), die beiden anderen Optionen verlangen eine Änderung oder eine willkürliche Schwelle.
- Das Modell gibt direkt die Grösse aus, die die Pendlerin sieht: die Wahrscheinlichkeit, dass ein Halt dieser Linie in dieser Stunde mindestens 3 Minuten verspätet ist. Brier-Score und Kalibrierung prüfen genau diese Prozentzahl.
- Die Baseline (Verspätungsrate pro Linie, Stunde und Wochentag) ist dieselbe Grösse. Baseline und Modelle sind dadurch direkt vergleichbar.
- Wenige Halte pro Slot-Zeile brauchen keinen Mindestwert, das Gewicht regelt es.

**Offene Details bei (i):** Baseline für Linien oder Slots, die im Training nicht vorkommen (Rückfall zum Beispiel auf Verkehrsmittel × Stunde × Wochentag, dann auf die Gesamtrate). Berechnung der Kalibrierung mit Gewichten. Wie das Wetter einer Linie angezeigt wird, die mehrere Stationen berührt.

## E-15: Testlauf Oktober und November 2026, Datenqualität und Umgang mit Auffälligkeiten (8.12.2026)

**Frage:** Läuft die Ingestion auf dem Mac mit Variante B (E-12), und welche Datenqualitätsprobleme zeigen die ersten zwei Monate? Wie gehen wir damit um?

**Ablauf:** Worktree `/Users/Wallroth/github/oev-wetter-test`, Branch `teil2-testlauf`, conda-Umgebung `oev` (Python 3.12.15, DuckDB 2.0.1, pandas 3.1.2). Zuerst 1.10. als Einzeltest, dann 2. bis 31.10., dann 1. bis 30.11. Die Logs liegen unversioniert im Worktree (`data/testlauf_tag1.log`, `testlauf_okt.log`, `testlauf_nov.log`). Die Monats-Zips wurden nach dem Laden von Hand gelöscht (E-12). CKAN antwortete mit HTTP 403, das Skript wich wie vorgesehen auf das Monatsarchiv aus.

**Gemessene Werte:**

| Messwert | Wert | Hochrechnung auf 518 Tage |
| --- | --- | --- |
| Tage geladen | 60 (1.10. bis 30.11. ohne 12.10.) | |
| Zeilen in `halt` | 11 453 140, 45 091 Fahrten | |
| Dauer | 1.10. inkl. Download Oktober-Zip (1,3 GB): 68,6 s. 2. bis 31.10. (29 Tage): 83,5 s. November inkl. Download: 150 s. Rund 3 s pro Tag ohne Download | ca. 25 Minuten plus 17 Downloads |
| Arbeitsspeicher | maximal 1,4 GB (Peak Footprint 0,6 GB) | gleich |
| DuckDB-Datei | 1,9 GB (ca. 32 MB pro Tag) | ca. 16,4 GB |
| Gefilterte Rohdaten `.csv.gz` | 209 MB (ca. 3,5 MB pro Tag; ohne gzip ca. 48 MB pro Tag) | ca. 1,8 GB |
| Bedarf Variante B | | ca. 20 GB bei 47 GB frei |

Die Hochrechnung ist linear aus zwei Monaten und für Juli 2025 bis September 2026 nicht gemessen (Juli 2025 ist laut Archiv kleiner).

**Befunde zur Datenqualität:**
1. **12.10.2026 fehlt im Monatsarchiv.** Das Zip enthält 30 Dateien für 31 Tage. Alle anderen Tage haben plausible Grössen. `ingest_log` führt den Tag als `fehler`.
2. **26.11.2026 (Donnerstag) ist unvollständig:** 168 987 Halte statt rund 211 000. Gegenüber Do 19.11. fehlen bei PostAuto (PAG) 56 % (63 508 auf 27 750), das ist rund 85 % der Differenz. Bahn, VBSG und REGO sind unverändert. Die Ausfallquote ist normal (0,25 %). Ursache ungeklärt (Datenlieferung oder Betreiberereignis).
3. **Zeitfehler in den Rohdaten:** Bei Fahrten nach Mitternacht trägt der Ist-Zeitpunkt das Datum des Betriebstags statt des Folgetags (Beispiel S15, Wiesengrund, Betriebstag 25.10.2026: `ANKUNFTSZEIT` 26.10.2026 00:39, `AN_PROGNOSE` 25.10.2026 00:39:06). Die Rohdatei enthält den Fehler, er entsteht nicht beim Einlesen. 1 088 REAL-Ankünfte (0,01 %) haben eine Verspätung unter −30 Minuten, meist 14 bis 21 pro Tag, mit Ausschlägen am 8.10. (173), 29.10. (44), 19.10. (34) und 13.11. (24). Am 25.10. beträgt der Versatz wegen der Zeitumstellung −1500 statt −1440 Minuten. 29 Ankünfte haben mehr als 120 Minuten Verspätung (1 bis 4 pro Tag); sie sind vorerst unbehandelt, weil sie echt sein können.
4. **Status der Ankunft:** REAL 87,4 %, leer 5,9 % (Ursache nicht geklärt), PROGNOSE 3,7 %, GESCHAETZT 2,5 %, UNBEKANNT 0,5 %. Ausfälle 0,27 %, Zusatzfahrten 0,14 %.
5. **Erste Kennzahl (Testmonate, kein Hypothesentest):** Anteil REAL-Ankünfte mit mindestens 3 Minuten Verspätung: Bus 14,5 %, Bahn 6,6 %. 3 695 verschiedene `linien_id`, 2 457 Haltestellen.
6. **Juli 2025 ist unvollständig und hat ein älteres Format (Lauf nach dem Testlauf, 8.12.2026):** Das Zip `ist-daten-v2-2025-07.zip` enthält nur Dateien vom 13. bis 31.7.2025, der 1. bis 12.7. fehlt im Archiv (wahrscheinlich beginnt die v2-Lieferung am 13.7., nicht geprüft). In diesen Dateien fehlt die Spalte `SLOID`, alle übrigen Spalten sind gleich. Das Skript brach wegen der Pflichtspalte für alle 31 Tage ab, ohne etwas zu laden. `SLOID` steht nur in `halt` (nullbar) und wird in der Analyse nicht verwendet. Der Trainingszeitraum (Juli 2025 bis Februar 2026, E-10) beginnt damit faktisch am 13.7.2025 und umfasst 231 statt 243 Kalendertage. Im Gesamtzeitraum Juli 2025 bis November 2026 sind 505 von 518 Tage geladen (zusätzlich fehlt der 12.10.2026). Eine frühere Fassung dieses Eintrags nannte 506 Tage, das war eine Fehlrechnung und ist durch die Zählung in `ingest_log` korrigiert (Befund 7).

7. **Vollladen und Betreiber-Lücken (8.12.2026, nach dem Laden von September 2025 bis September 2026):** Alle 13 Monate liefen ohne Abbruch. Geladen sind 505 Tage, 13 stehen als `fehler` im Log (1. bis 12.7.2025 und 12.10.2026). `halt` enthält 95 034 640 Zeilen an 505 Tagen, `ingest_log` meldet dieselbe Summe, kein Tag weicht ab, und es gibt keinen Tag in `halt` ohne `ok` im Log.
   - **Tagesmengen:** 29 Tage weichen mehr als 7 % vom Median des gleichen Wochentags ab. Ein Teil passt zu Feiertagen (1.8., 25./26.12., 1./2.1., Karfreitag, Ostermontag, 1.5., Auffahrt, Pfingstmontag; nur nach Kalender zugeordnet, nicht geprüft). Der Rest geht auf einzelne Betreiber zurück, vor allem PAG und BOS.
   - **Muster bei grossen Betreibern:** Es fehlen zusammenhängende Stundenblöcke (PAG 12.1.2026: 6 bis 17 Uhr, PAG 3.5.2026: 2 bis 16 Uhr, BOS 12.11.2025: 0 bis 3 und 11 bis 23 Uhr, BOS 13.1.2026: 4 bis 10 Uhr). Am 2.11.2025 und am 2.8.2026 (beide Sonntag) bleiben bei PAG je genau 88 Zeilen übrig. Die Ursache ist ungeklärt (Datenlieferung oder Betrieb).
   - **Kennzahl:** Für jeden Betreiber: Halte des Tages geteilt durch seinen Median am gleichen Wochentag (`ratio`), geteilt durch den Median dieser Verhältnisse über alle Betreiber mit mindestens 2 000 Halten pro Tag am selben Tag (`rel`). Feiertage bleiben dadurch neutral, ein einzelner Ausfall verzerrt den Vergleichswert kaum. Eine erste Fassung teilte durch das Verhältnis des ganzen Netzes. Dort floss der Ausfall des Betreibers selbst ein, und der 26.11.2026 wäre nicht erkannt worden (verworfen).
   - **Ergebnis für grosse Betreiber (Median ab 20 000 Halte pro Tag):** Zwischen 0.67 und 0.74 liegt kein Wert. Unter 0.7 sind es 14 Tage: 2.11.2025 (PAG 0.00), 12.11.2025 (BOS 0.44), 13.11.2025 (BOS 0.42), 19.12.2025 (BOS 0.58), 24.12.2025 (BOS 0.67), 12.1.2026 (PAG 0.37), 13.1.2026 (BOS 0.61), 5.2.2026 (BOS 0.65), 3.5.2026 (PAG 0.33), 14.5.2026 (BOS 0.00, 62 Zeilen), 25.5.2026 (BOS 0.66), 16.6.2026 (PAG 0.53), 2.8.2026 (PAG 0.00) und 26.11.2026 (PAG 0.44). Zwischen 0.74 und 0.85 liegen milde Einbrüche (z. B. PAG 11.9.2025 0.74, 1.6.2026 0.77, 3.8.2026 0.78, BOS im Mai 2026 um 0.82 bis 0.85), ohne klare Trennlinie.
   - **Kleine Betreiber:** VSK-bkk (ca. 4 800 Halte pro Tag, rund 2 % der Daten) hat Blöcke ohne oder fast ohne Daten: 9. bis 13.12.2025, 28. bis 31.7.2026, 11.8.2026 sowie 26.9. bis 8.10.2026. Am 26.9. bis 7.10. sind es 0 Zeilen, am 8.10. 1 210. Davon liegen 1. bis 8.10.2026 im Testzeitraum. Auch SBF und BRER haben einzelne Tage unter der Hälfte ihres Niveaus.

**Entscheide (Timon, 8.12.2026, 11:39 Uhr; Nr. 7 und 8: 14:36 Uhr, Nr. 9: 14:40 Uhr):**

| Nr. | Thema | Entscheid | Grund (Timon) |
| --- | --- | --- | --- |
| 1 | E-12 Variante B | bestätigt | Testlauf lief sauber, Bedarf ca. 20 GB bei 47 GB frei |
| 2 | 12.10.2026 fehlt | Tag weglassen und dokumentieren | Es sollen keine falschen Daten oder Ergebnisse hineinkommen |
| 3 | 26.11.2026 unvollständig | aus der Bewertung herausnehmen | Das Ergebnis soll nicht falsch beeinflusst werden |
| 4 | Zeitfehler (Extremwerte) | Option A: entfernen, wie in `docs/konzept.md`, Abschnitt 4 (Plausibilitätsfenster −10 bis +60 Minuten). Geändert um 11:46 Uhr, zuerst war B (korrigieren) gewählt | Der Fehler soll das Ergebnis nicht verfälschen. Abschnitt 4 beschreibt das Entfernen schon, so bleibt Teil 2 mit Teil 1 vergleichbar |
| 5 | Zielvariable | gewichtete Klassifikation | siehe E-14 |
| 6 | Juli 2025: Spalte `SLOID` fehlt, 1. bis 12.7. fehlen | Option A: `SLOID` im Skript optional machen (NULL, wenn die Spalte fehlt) und 13. bis 31.7. laden (Timon, 12:09 Uhr) | 19 Tage Sommer mehr im Training, Skript auch für spätere Monate robust. Verworfen: Option B (Juli auslassen, Start im August) |
| 7 | Lücken bei grossen Betreibern (Befund 7) | Option C: Der ganze Tag wird ausgeschlossen, wenn ein grosser Betreiber (Median ab 20 000 Halte pro Tag) unter 0.7 liegt. Das betrifft 12 Tage (Liste in der Umsetzung). 24.12.2025 und 25.5.2026 bleiben im Datensatz, weil bei BOS ein Feiertagsfahrplan möglich ist (Timon, 14:36 Uhr: Rücksicht auf Feiertage) | Timon: «am einfachsten und wir haben es schon einmal gemacht» (Option C, 14:24 Uhr). Schwelle 0.7 liegt in der Lücke zwischen 0.67 und 0.74 |
| 8 | Kleine Betreiber (VSK-bkk u. a.) | Option 1: Sie lösen keinen Ganztages-Ausschluss aus. Fehlt ein kleiner Betreiber, fallen nur seine eigenen Zeilen an den betroffenen Tagen weg. Die Schwelle steht in Entscheid 9 | Aus der Optionsübersicht: Ein Betreiber mit rund 2 % der Daten soll nicht ganze Tage kosten (bei VSK-bkk 8 von 60 Testtagen) |
| 9 | Schwelle für kleine Betreiber (Median unter 20 000 Halte pro Tag) | Option a: Die eigenen Zeilen eines kleinen Betreibers an einem Tag werden entfernt, wenn seine Kennzahl `rel` unter 0.2 liegt (praktisch Totalausfall). Das sind 24 Betreiber-Tage (VSK-bkk 22, SBF 1, BRER 1) | Timon: Option a (14:40 Uhr). Zwischen 0.2 und 0.7 gibt es bei kleinen Betreibern keine klare Trennlinie, dort lassen sich Datenlücke und normale Schwankung nicht unterscheiden |

**Umsetzung der Entscheide (Vorschlag von Claude, von Timon um 12:05 Uhr bestätigt, noch nicht umgesetzt):**
- **Nr. 2 und 3:** Die Zeilen bleiben unverändert in `halt` (Rohdatenschicht). Der Ausschluss geschieht in der Transformation über eine Liste ausgeschlossener Tage (12.10. und 26.11.2026) mit Begründung. Umfang beim 26.11.: ganzer Tag, weil das die einfachste Regel ist (Alternative: nur PAG-Linien). Der 26.11. liegt im Testzeitraum, die Test-Kennzahlen (E-08) werden ohne ihn berechnet.
- **Nr. 4:** Zeilen ausserhalb des Plausibilitätsfensters (−10 bis +60 Minuten, `docs/konzept.md`, Abschnitt 4) werden in der Transformation entfernt, ihre Anzahl wird dokumentiert, wie in Teil 1. Das betrifft die Zeitfehler (ca. 0,01 % der REAL-Ankünfte) und die seltenen Verspätungen über 60 Minuten. Die Rohdaten bleiben unverändert. Abschnitt 4 muss dafür nicht angepasst werden. H1 bis H3 werden auf dem erweiterten Zeitraum mit derselben Regel gerechnet (E-13).

- **Nr. 6:** In `src/ingest_istdaten.py` (Worktree `teil2-testlauf`, nicht committet) ist `SLOID` aus der Pflichtliste entfernt, und `sloid` wird mit `NULL` gefüllt, wenn die Spalte fehlt. Alle übrigen Pflichtspalten werden weiter geprüft. Danach wurden die 19 Tage des 13. bis 31.7.2025 ohne Fehler geladen. Die Tage 1. bis 12.7. bleiben in `ingest_log` als `fehler` (dokumentierte Lücke).
- **Nr. 7 und 8:** Die Zeilen bleiben in `halt` (Rohdatenschicht). Die Transformation schliesst die Tage der Ausschlussliste aus, mit Begründung und Anzahl der entfernten Zeilen. Ausschlussliste aus Betreiber-Lücken: 2.11.2025, 12.11.2025, 13.11.2025, 19.12.2025, 12.1.2026, 13.1.2026, 5.2.2026, 3.5.2026, 14.5.2026, 16.6.2026, 2.8.2026, 26.11.2026. Zusammen mit dem fehlenden 12.10.2026 (nicht in `halt`) sind das 13 Tage. Im Training (Juli 2025 bis Februar 2026) fallen 7 dieser Tage weg (2.11., 12.11., 13.11., 19.12.2025, 12.1., 13.1. und 5.2.2026), in der Validierung (März 2026) keiner, im Test (Oktober und November 2026) der 26.11. Die übrigen vier (3.5., 14.5., 16.6. und 2.8.2026) liegen zwischen April und August 2026.
- **Nr. 9:** Dieselbe Kennzahl `rel` (Befund 7), berechnet für Betreiber mit Median zwischen 2 000 und 20 000 Halten pro Tag am Wochentag. Liegt `rel` unter 0.2, werden die Zeilen dieses Betreibers an diesem Tag aus der Auswertung genommen, die anderen Betreiber des Tages bleiben. Betroffen sind VSK-bkk (9. bis 13.12.2025, 28. bis 31.7.2026, 11.8.2026, 26.9. bis 7.10.2026 und weitere Tage, insgesamt 22), SBF (1 Tag) und BRER (1 Tag). An diesen Tagen sind kaum Zeilen vorhanden (bei VSK-bkk 0 bis 150), der Eingriff ist klein. Die Transformation berechnet die Regel und protokolliert Tage und Zeilenzahlen. Betreiber mit Median unter 2 000 Halten pro Tag sind nicht Teil der Regel.
- **Umgesetzt und geprüft (8.12.2026, 14:47 Uhr):** Die Regeln stehen in `src/transform.py` (Worktree `teil2-testlauf`, nicht committet), Funktion `bestimme_ausschluesse`, aktiviert mit `--bereinigung-teil2` (ohne den Schalter läuft der Lauf wie in Teil 1). Die Regel liefert dieselben 12 Tage wie oben und 24 Betreiber-Tage bei kleinen Betreibern. Wirkung auf `halt`:

  | Zeitraum | Tage | Halte | ganzer Tag weg | Zeilen kleiner Betreiber weg |
  | --- | --- | --- | --- | --- |
  | Training (13.7.2025 bis 28.2.2026) | 231 | 43 252 408 | 1 193 544 (2,8 %) | 0 |
  | Validierung (März 2026) | 31 | 5 917 014 | 0 | 0 |
  | dazwischen (April bis September 2026) | 183 | 34 412 078 | 462 879 (1,3 %) | 579 |
  | Test (Oktober und November 2026) | 60 | 11 453 140 | 168 987 (1,5 %, nur 26.11.) | 0 |

  Bei den kleinen Betreibern fallen fast keine Zeilen weg, weil die Totalausfälle (VSK-bkk 9. bis 13.12.2025 und 26.9. bis 7.10.2026) schon in `halt` keine Zeilen haben. Im Testzeitraum bleibt VSK-bkk am 1. bis 8.10.2026 deshalb ohne Daten (Lücke, nicht entfernt). Das Plausibilitätsfenster (Nr. 4) war schon Teil von `transform.py` (Stufe `5_unplausibel`). Seine Zahlen für Juli 2025 bis November 2026 liegen erst nach dem vollständigen Lauf vor (`docs/ergebnisse/bereinigung.csv`).
- **Voller Lauf (8.12.2026, 15:00 Uhr, Worktree `teil2-testlauf`):** Wetter für 13.7.2025 bis 30.11.2026 geladen (13 Stationen, 158 412 Messzeitpunkte; QUI, SCM und STK haben keine Niederschlags- und Temperaturwerte und scheiden aus, es bleiben 10 geeignete Stationen: ARH, BIZ, EBK, GUT, HAI, OBR, RAG, SAE, STG, TAE). Danach `python src/transform.py --start 2025-07-13 --end 2026-11-30 --bereinigung-teil2`. Ausschlussbilanz (sequenziell, jeder Halt genau einmal, Summe 95 034 640 = Zeilen in `halt`):

  | Stufe | Halte |
  | --- | --- |
  | 0a Tag ausgeschlossen (Entscheid 7) | 1 825 410 |
  | 0b Betreiber-Totalausfall (Entscheid 9) | 579 |
  | 1 Ankunft fehlt | 5 711 947 |
  | 2 nicht gemessen (Status nicht `REAL`) | 14 489 339 |
  | 3 Ausfall | 5 885 |
  | 4 Durchfahrt | 2 972 |
  | 5 unplausibel (ausserhalb −10 bis +60 Minuten, Entscheid 4) | 14 668 |
  | 7 behalten | 72 983 840 |

  Wetter-Join: 72 655 859 Halte in `analyse_halt`, 165 831 ohne geeignete Station, 162 150 ohne Kernparameter. Die Schwelle für starken Niederschlag (90. Perzentil) beträgt für diesen Zeitraum 2,6 mm (Teil 1: 1,7 mm). 2 540 von 2 587 Haltestellen sind einer Station zugeordnet. Anteil verspäteter Halte nach der Bereinigung (vor dem Wetter-Join): Bus 13,9 %, Bahn 6,4 %. Die Parameter stehen in `docs/ergebnisse/parameter.json` (Worktree).
- **14.5.2026 (Einordnung von Claude, Timon informiert):** Der Tag ist Auffahrt, BOS hat aber nur 62 Zeilen, an anderen Feiertagen (25.12., 1.1., Karfreitag, Ostermontag) sind es rund 21 000 bis 22 000. Das ist kein Feiertagsfahrplan, deshalb steht der Tag auf der Ausschlussliste. Timon kann das umkehren.

**Verworfene Alternativen:**
- **Extremwerte, B (korrigieren):** am 8.12.2026 um 11:39 Uhr gewählt, um 11:46 Uhr verworfen. Es weicht von Abschnitt 4 und von der Auswertung in Teil 1 ab und setzt die Annahme «genau ein Tag Versatz» voraus.
- **Extremwerte, C (belassen):** Die Zeilen zählen als «pünktlich», obwohl ihre wahre Verspätung unbekannt ist.
- **12.10., im Browser nach einer Einzeldatei suchen oder den Tag imputieren:** nicht verfolgt. Einen ganzen Tag zu schätzen wäre fragwürdig.
- **Betreiber-Lücken, Option A (Betreiber-Tage mit Regel entfernen), B (nur die betroffenen Stunden) und D (alles behalten):** nicht gewählt (Timon wählte C). B ist verrauscht und könnte ruhige Stunden fälschlich entfernen, D widerspricht dem Grundsatz, keine falschen Ergebnisse zuzulassen.
- **Ganztages-Ausschluss durch alle Betreiber, auch kleine (Option 2):** hätte rund 30 weitere Tage gekostet, darunter 1. bis 8.10.2026 im Testzeitraum, wegen eines Betreibers mit rund 2 % der Daten.
- **Kleine Betreiber, Schwelle 0.5 (b) oder 0.7 (c):** nicht gewählt (Timon wählte a, 0.2). Es gibt dort keine klare Lücke wie bei den grossen Betreibern (c entfernt 76 Betreiber-Tage, vermutlich viele normale).
- **Schwelle 0.5 auf dem Netz-Verhältnis:** erkennt den 26.11.2026 nicht (Kennzahl 0.54), siehe Befund 7.

**Offen:**
- Ursache der leeren Ankunftsstatus (5,9 %) und der Betreiber-Lücken (26.11. und die übrigen Tage in Befund 7; Datenlieferung oder Betreiberereignis). Auffällig ist die gleiche Zeilenzahl 88 bei PAG am 2.11.2025 und 2.8.2026.
- Teilausfälle kleiner Betreiber zwischen 0.2 und 0.7 (insgesamt 52 Betreiber-Tage) bleiben im Datensatz und sind als Einschränkung zu nennen. AB-ab liegt an 55 Tagen bei 0.7 bis 0.85 (möglicherweise tieferes Niveau, nicht geprüft).
- `docs/konzept.md` nennt in den Abschnitten 3 und 5 noch nur den 12.10. und den 26.11.2026 als nicht ausgewertet, das ist durch Entscheid 7 überholt (nicht angepasst).
- Die gzip-Änderung in `src/ingest_istdaten.py` liegt nur im Worktree und ist nicht committet.
- Der Testlauf lief mit DuckDB 2.0.1, `requirements.txt` verlangt nur `>=1.1`. Die verwendete Version sollte festgehalten werden. `scikit-learn` fehlt in `requirements.txt`.
- Ausgabedateien des vollen Laufs liegen im Worktree und überschreiben dort Teil-1-Dateien (`docs/ergebnisse`, `data/stammdaten`, `data/sample`, `data/processed`). Vor einem Commit entscheiden, welche übernommen werden.

## E-16: H1 bis H3 auf 17 Monate wiederholt (8.12.2026)

**Frage:** Gelten die Aussagen zu H1 bis H3 aus Teil 1 (3 Wintermonate), wenn dieselben Tests auf Juli 2025 bis November 2026 laufen (E-13)?

**Vorgehen:** Wortlaut von H1 bis H3 unverändert (E-13). Datenbasis ist `analyse_halt` nach der Bereinigung aus E-15: 72 655 859 Halte, davon 827 348 mit starkem Niederschlag (Schwelle 2,6 mm statt 1,7 mm in Teil 1). Tests wie in Teil 1: Mann-Whitney-U (zweiseitig) je Gruppe und OLS-Interaktion Wetter × Gruppe mit 95-%-Konfidenzintervall. Weil 72 Mio. Halte nicht in den Arbeitsspeicher passen, rechnen `src/analyse_h1.py` und `src/analyse_h2h3.py` exakt aus Zählungen pro Wert (4 100 verschiedene Verspätungswerte). Kontrolle an einer Stichprobe von 2 Mio. Halten: Mann-Whitney-U und p identisch zu `scipy.stats.mannwhitneyu`, Interaktionskoeffizient und Standardfehler identisch zur Designmatrix. Ergebnisse: `docs/ergebnisse/h1_wiederholung.csv`, `h2h3_gruppentests.csv`, `h2h3_regression.csv`.

**Ergebnisse:**

| Hypothese | Teil 1 (3 Monate, 11,6 Mio. Halte) | Teil 2 (17 Monate, 72,7 Mio. Halte) | Aussage |
| --- | --- | --- | --- |
| H1 | +0,22 Min., r = 0,070 | +0,22 Min., r = 0,061 (Anteil ≥ 3 Min.: 16,4 % gegenüber 12,9 %) | gestützt, kleiner Effekt, unverändert |
| H2 (Bus stärker als Bahn) | Interaktion −0,002 Min. (KI −0,030 bis +0,026) | −0,27 Min. (KI −0,28 bis −0,26). Bus +0,19, Bahn +0,46 Min. | nicht gestützt, Effekt bei der Bahn stärker |
| H3 (HVZ stärker als NVZ) | Interaktion −0,06 Min. (KI −0,08 bis −0,04) | +0,27 Min. (KI +0,26 bis +0,28). HVZ +0,37, NVZ +0,11 Min. | gestützt, in Teil 1 war die Richtung umgekehrt |

Anteil verspäteter Halte (≥ 3 Min.) mit und ohne starken Niederschlag: Bus 16,9 % gegenüber 13,8 %, Bahn 12,5 % gegenüber 6,3 %, HVZ 24,6 % gegenüber 18,8 %, NVZ 12,2 % gegenüber 10,5 %.

**Einordnung:**
- Alle Effekte sind klein (r zwischen 0,04 und 0,17, R² der Interaktionsmodelle 1 bis 2 %). Die p-Werte laufen auf 0 (Gleitkomma-Underflow), bei 72 Mio. Halten ist jeder Unterschied «signifikant». Aussagekräftig sind Effektgrösse und Konfidenzintervall.
- Die Halte sind nicht unabhängig (gleiche Fahrt, gleicher Tag, gleiche Station), die Standardfehler sind zu klein (Limitation wie in Teil 1).
- Die Bahn macht nur 12 % der Halte aus (8,5 Mio. gegenüber 64,2 Mio. beim Bus).
- Teil 1 und Teil 2 unterscheiden sich in Zeitraum (3 Wintermonate gegenüber 17 Monaten), Schwelle für starken Niederschlag (1,7 gegenüber 2,6 mm) und Bereinigung (E-15). Welcher dieser Unterschiede die gedrehte Richtung bei H3 und den neuen Befund bei H2 verursacht, ist nicht geprüft. Naheliegende Prüfungen wären eine Auswertung nur für Oktober 2025 bis Dezember 2025 (Teil-1-Zeitraum, Schwelle 2,6 mm) und eine Auswertung nach Jahreszeit.
- Zu diesem Zeitpunkt nicht wiederholt: die Ergänzung Schnee/Frost aus Teil 1 und die Sensitivität mit und ohne Linien unter 80 % gemessener Ankünfte (H4).

**Offen:** Ursache der gedrehten Richtung bei H3 (siehe Einordnung). Auf den Folien beide Teile nebeneinander zeigen und nicht als Widerspruch, sondern als Wirkung des längeren Zeitraums und der neuen Bereinigung benennen, solange die Ursache nicht geprüft ist.

## Weitere Einträge

Weitere Entscheide hier ergänzen (Quelle der Wetterprognose, Speicher fürs Dashboard, Modellauswahl). Zur Quelle der Wetterprognose liegt ein Vergleich in `docs/quellenprofil_wetterprognose.md`.
