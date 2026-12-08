# Konzeptionalisierung (AP 2)

Projektarbeit Teil 1, Gruppe 4. Autor: Timon (Paket A). Stand: 25.10.2026 (Abschnitt 8 ergänzt am 7.12.2026)

## 1. Problemstellung und Ausgangslage

Der öffentliche Verkehr ist nur dann ein verlässliches Angebot, wenn Fahrgäste sich auf die Fahrpläne verlassen können. Verspätungen führen zu verpassten Anschlüssen, Mehrkosten im Betrieb und sinkender Zufriedenheit. Im Winter kommen Niederschlag, Schnee und Frost als Einflussfaktoren dazu, die Betreiber und Planer kaum steuern, aber berücksichtigen können.

Die Ostschweiz (Thurgau, St. Gallen, Appenzell Ausserrhoden und Innerrhoden) verbindet Flachland, Voralpen und Hügelland mit Bahn- und Busnetz. Diese Mischung macht sie für eine Wetteranalyse interessant. Das Wetter wirkt je nach Verkehrsmittel und Tageszeit vermutlich unterschiedlich.

Nutzen des Ergebnisses:

- **Pendlerinnen und Pendler:** Sie erkennen, bei welchem Wetter und zu welcher Zeit mit Verspätungen zu rechnen ist.
- **ÖV-Betreiber:** Sie sehen, ob Bus oder Bahn stärker betroffen ist und wo Reserven im Fahrplan sinnvoll sind.
- **Planerinnen und Planer:** Sie erhalten eine Datengrundlage für Fahrplan- und Ressourcenentscheide.

## 2. Forschungsfrage

Stand Teil 2 (E-11 im `docs/entscheidungsprotokoll.md`):

> Wie zuverlässig lässt sich das Verspätungsrisiko im Regionalverkehr der Ostschweiz für Pendlerinnen und Pendler für die nächsten drei Tage vorhersagen, und welchen Beitrag leistet die Wetterprognose dazu?

Unterfragen:

1. Wie stark beeinflusst das Wetter die Pünktlichkeit, und unterscheidet sich der Effekt nach Verkehrsmittel (Bahn/Bus) und Tageszeit? (Teil 1, H1 bis H3)
2. Verbessern Wettermerkmale die Prognose gegenüber einer Baseline ohne Wetter?
3. Ab welchem Anteil gemessener Ankünfte ist ein Linienvergleich sinnvoll? (H4)
4. Welcher Speicher beantwortet die Dashboard-Abfragen am besten? (Speichervergleich)

Frühere Formulierung aus Teil 1, jetzt Unterfrage 1: «Wie stark beeinflusst das Wetter die Pünktlichkeit des öffentlichen Verkehrs in der Ostschweiz, und unterscheidet sich der Effekt nach Verkehrsmittel (Bahn/Bus) und Tageszeit?»

## 3. Hypothesen

Stand Teil 2 (E-13 im `docs/entscheidungsprotokoll.md`). Der Wortlaut von H1 bis H3 ist unverändert aus Teil 1. Der Test wird auf Juli 2025 bis November 2026 wiederholt.

| Nr. | Hypothese |
| --- | --- |
| H1 | Bei starkem Niederschlag ist die mittlere Verspätung höher als sonst. |
| H2 | Der Effekt von H1 ist beim Bus stärker als bei der Bahn. |
| H3 | Der Effekt von H1 ist in der Hauptverkehrszeit stärker als ausserhalb. |
| H4 | Eine Linie ist vergleichbar, wenn mindestens 80 % ihrer Ankünfte gemessen sind (Status REAL). |
| H5 | Wettermerkmale verbessern die Vorhersage, ob ein Slot (Linie × Stunde × Wochentag) mindestens 3 Minuten verspätet ist, gegenüber einer Baseline ohne Wetter (Brier-Score und PR-AUC im Testzeitraum Oktober und November 2026). |
| H6 | Die Aussage zu H1 (und zur Modellgüte) bleibt gleich, wenn auf Slot-Ebene statt auf Halt-Ebene ausgewertet wird. |

## 4. Operationalisierung

| Begriff | Festlegung |
| --- | --- |
| Verspätung | Ankunftsverspätung pro Halt = Ist-Ankunft minus Soll-Ankunft in Minuten. Es zählen nur Halte mit Ankunft und gemessenem Ist-Wert (`an_status = 'REAL'`, nicht geschätzt oder prognostiziert). Ausgefallene Fahrten (`faellt_aus`) und Durchfahrten werden ausgeschlossen. Plausibilitätsfenster: −10 bis +60 Minuten. Werte ausserhalb (z. B. um einen Tag verschobene Ist-Zeiten) werden entfernt, ihre Anzahl wird in der EDA dokumentiert. Der Anteil gemessener Werte wird in der EDA geprüft und dokumentiert. |
| Verspätet (binär) | Verspätung ≥ 3 Minuten. Schwelle nach SBB AG (o. J.): Ein Zug gilt als pünktlich, wenn er mit weniger als 3 Minuten Verspätung eintrifft. Die SBB zählt ausgefallene Züge als unpünktlich; hier werden sie ausgeschlossen. Die Definition gilt bei der SBB für Züge und wird auf Busse übertragen. |
| Starker Niederschlag | Stundensumme über dem 90. Perzentil aller Stunden mit Niederschlag > 0 mm. Das Quantil wird einmal über den gesamten Zeitraum und alle Stationen berechnet und im Notebook ausgewiesen. |
| Schnee / Frost | Zusätzliche Variable: Niederschlag > 0 mm und Temperatur < 0 °C. Liefert eine Station einen Schneeparameter, hat dieser Vorrang. Umgesetzt ist dies mit der Schneehöhe (Schneedecke > 0 cm), nicht mit aktuellem Schneefall, weil SwissMetNet keinen einheitlichen Schneefallparameter liefert (siehe `docs/transformation.md`). |
| Hauptverkehrszeit (HVZ) | Montag bis Freitag, 6–9 Uhr und 16–19 Uhr Lokalzeit, Feiertage ausgenommen. Alles andere gilt als Nebenverkehrszeit. |
| Verkehrsmittel | Bahn und Bus, wie in den Ist-Daten klassifiziert. |
| Zeitzone | Lokalzeit mit Zeitzone (ISO 8601). Die Sommerzeitumstellung am 29.3.2026 liegt im Zeitraum und wird in der Bereinigung berücksichtigt. |
| Unvollständige Tage und Betreiber (Teil 2) | Fehlt der Tag im Archiv (12.10.2026), wird er nicht ausgewertet. Für jeden Betreiber und Tag wird die Zahl der Halte durch den Median desselben Betreibers am gleichen Wochentag geteilt und durch den Median dieser Verhältnisse über alle Betreiber mit mindestens 2 000 Halten pro Tag (Kennzahl `rel`, E-15, Befund 7). Grosse Betreiber (Median ab 20 000 Halte pro Tag): Liegt `rel` unter 0.7, fällt der ganze Tag weg. Das sind 12 Tage: 2.11., 12.11., 13.11., 19.12.2025, 12.1., 13.1., 5.2., 3.5., 14.5., 16.6., 2.8. und 26.11.2026. Der 24.12.2025 und der 25.5.2026 bleiben wegen möglicher Feiertagsfahrpläne. Kleine Betreiber: Liegt `rel` unter 0.2, werden nur ihre Zeilen an diesem Tag entfernt. Anzahl und Gründe werden in der Transformation dokumentiert. |

## 5. Methodik pro Hypothese

Verspätungen sind rechtsschief und enthalten viele Nullen. Deshalb kommen rangbasierte Verfahren statt t-Test zum Einsatz. Signifikanzniveau: α = 0,05. Bei grossen Datenmengen wird fast alles signifikant, darum wird die Effektstärke immer mit angegeben und zur Interpretation herangezogen.

| Hypothese | Test | Effektstärke |
| --- | --- | --- |
| H1 | Mann-Whitney-U-Test: Verspätung bei starkem Niederschlag vs. sonst. Ergänzend Vergleich des Anteils verspäteter Halte (≥ 3 Min.). | Rang-biseriale Korrelation oder Cliff's Delta; Differenz der Mittelwerte in Minuten |
| H2 | H1 getrennt für Bus und Bahn rechnen und die Effektstärken vergleichen. Ergänzend lineare Regression mit Wechselwirkung Niederschlag × Verkehrsmittel. | Koeffizient der Wechselwirkung mit Konfidenzintervall |
| H3 | Wie H2, mit Wechselwirkung Niederschlag × Hauptverkehrszeit. | Koeffizient der Wechselwirkung mit Konfidenzintervall |
| H4 | Anteil der Ankünfte mit `an_status = 'REAL'` pro Linie (`src/analyse_vollstaendigkeit.py`). Eine Linie gilt ab 80 % als vergleichbar. H1 bis H3 werden mit und ohne diesen Filter gerechnet (Sensitivitätsanalyse). | Anteil vergleichbarer Linien je Verkehrsmittel und Betreiber; Veränderung der Effektstärken aus H1 bis H3 mit und ohne Filter |
| H5 | Zeitliche Aufteilung (E-10): Training Juli 2025 bis Februar 2026, Validierung März 2026, Test Oktober und November 2026 ohne die Tage 12.10. und 26.11. (E-15). Modell mit Wettermerkmalen gegen Baseline ohne Wetter auf demselben Test. Zielvariable: gewichtete Klassifikation (E-14). H5 gilt als gestützt, wenn der Brier-Score tiefer und die PR-AUC höher als bei der Baseline sind und das 95-%-Bootstrap-Intervall der Differenz (Ziehen ganzer Tage) die Null nicht einschliesst. | Differenz von Brier-Score und PR-AUC mit Konfidenzintervall; Kalibrierung ergänzend |
| H6 | Der Test aus H1 wird zusätzlich auf Slot-Ebene gerechnet (Linie × Station × Datum × Stunde, Anteil verspäteter Halte). Verglichen werden Richtung und Stärke des Effekts mit der Halt-Ebene. Wird auch ein Modell auf Halt-Ebene trainiert, wird dessen Güte mit der Slot-Ebene verglichen. | Differenz der Effektstärken (Halt-Ebene gegen Slot-Ebene) |

Weitere Festlegungen:

- Schnee/Frost wird im selben Vorgehen wie H1 als zusätzliche Variable ausgewertet, nicht als eigene Hypothese. Der Hypothesentest zu H1 selbst vergleicht starken Niederschlag mit allen übrigen Stunden.
- Die Auswertung von H1 bis H3 erfolgt auf Halt-Ebene. Die Abhängigkeit von Halten derselben Fahrt oder Linie wird als Limitation genannt. Die Kontrolle auf Slot-Ebene (Aggregation pro Stunde und Linie) ist ab Teil 2 die Hypothese H6.
- Unvollständige Tage und Betreiber werden nach der Regel in Abschnitt 4 ausgeschlossen (E-15, Entscheide 2, 3, 7 bis 9). Im Testzeitraum (Oktober und November 2026) fallen die Tage 12.10. (fehlt im Archiv) und 26.11. (PostAuto unvollständig) ganz weg, dazu bei kleinen Betreibern die Zeilen ihrer Totalausfälle. Werte ausserhalb des Plausibilitätsfensters (Abschnitt 4), darunter die Zeitfehler in den Ist-Zeiten, werden entfernt (E-15).

## 6. Limitationen

- **Räumliche Zuordnung:** Die Wetterstation liegt nicht am Halt. Das Wetter am Halt kann vom Wetter an der Station abweichen, besonders bei Höhenunterschieden.
- **Mehrere Ursachen:** Verspätungen haben viele Ursachen (Baustellen, Störungen, Fahrgastaufkommen). Der Wettereffekt kann nicht isoliert werden. Die Ergebnisse zeigen Zusammenhänge, keine Kausalität.
- **Echtzeitdaten:** Nicht alle Halte haben gemessene Ist-Werte. Fahrten ohne Echtzeitdaten und ausgefallene Fahrten fehlen oder werden gesondert behandelt.
- **Datenlücken einzelner Betreiber (Teil 2):** Die Ist-Daten haben Lücken, deren Ursache ungeklärt ist (Datenlieferung oder Betrieb). Ausgeschlossen sind nur klare Fälle. Teilausfälle kleiner Betreiber zwischen 0.2 und 0.7 der üblichen Menge bleiben im Datensatz, ebenso mildere Einbrüche grosser Betreiber (0.7 bis 0.85). Die Ausschlussregel ist eine Festlegung, andere Schwellen können die Ergebnisse verändern.
- **Unterschiedliche Datenqualität:** Der Anteil gemessener Werte (`REAL`) ist bei der Bahn deutlich höher als beim Bus (Ankunftsstatus `REAL` im gesamten Zeitraum vor der Bereinigung: Bahn 89,7 %, Bus 65,9 %, siehe `docs/transformation.md`; die für die Abfahrt genannten 97 %/69 % in `docs/quellenprofil_istdaten.md` sind damit nicht vergleichbar). Der Vergleich in H2 beruht deshalb auf unterschiedlich vollständigen Teilmengen.
- **Übertragung der SBB-Definition:** Die 3-Minuten-Schwelle stammt aus der Zugpünktlichkeit und wird für Busse übernommen.
- **Abhängigkeit der Beobachtungen:** Halte derselben Fahrt oder Linie sind nicht unabhängig, was Signifikanzwerte beeinflusst.
- **Zeitraum:** Der Zeitraum umfasst nur drei Monate eines einzigen Winters (1.1.–31.3.2026). Aussagen über andere Jahreszeiten oder Jahre sind nicht möglich.
- **Schwellenwerte:** Die Schwellen (3 Min., 90. Perzentil, HVZ-Fenster) sind Festlegungen. Andere Wahlen können die Ergebnisse verändern.

## 7. Folienvorlage (3–4 Folien)

**Folie 1: Problemstellung**

- ÖV-Pünktlichkeit ist entscheidend für Fahrgäste, Betreiber und Planung
- Ostschweiz (TG, SG, AR, AI): Flachland, Voralpen, Bahn und Bus
- Wetter als Einflussfaktor im Winter

**Folie 2: Forschungsfrage und Hypothesen**

- Forschungsfrage (Zitat aus Abschnitt 2)
- H1, H2, H3 (Tabelle aus Abschnitt 3)

**Folie 3: Operationalisierung und Methodik**

- Tabelle Begriffe (Abschnitt 4), gekürzt auf Verspätung, starker Niederschlag, HVZ
- Tabelle Tests und Effektstärke (Abschnitt 5)
- Hinweis: α = 0,05, Effektstärke wegen grosser Datenmenge

**Folie 4: Limitationen**

- Station nicht am Halt, mehrere Ursachen, fehlende Echtzeitwerte, ein Winter
- Ausblick: Skalierung auf weitere Kantone, Deutschschweiz, ganze Schweiz

## 8. Teil 2: Anwendungsfall und Aktualität

Stand: 7.12.2026. Antwort auf Frage 1 des Kolloquiums 1 (Zielgruppe, Entscheidung, Aktualität) und auf die Rückmeldung der Dozentin, wir sollten uns auf eine Zielgruppe festlegen (`docs/rueckmeldung.md`).

### 8.1 Zielgruppe und Entscheidung

Die Zielgruppe sind **Pendlerinnen und Pendler im Regionalverkehr der Ostschweiz** (Thurgau, St. Gallen, Appenzell). Die Betreiber und Planer aus Abschnitt 1 bleiben interessierte Dritte, stehen aber nicht mehr im Vordergrund.

Die Entscheidung, die das Dashboard unterstützen soll:

> «Nehme ich bei der heutigen Wetterlage auf meiner Linie einen früheren Kurs, oder plane ich mehr Umsteigezeit ein?»

Das Dashboard zeigt dafür pro Linie den Anteil der Halte, die bei normalem Wetter, starkem Niederschlag und Schnee/Frost mindestens 3 Minuten verspätet sind (gleiche Schwelle wie in Abschnitt 4).

**Ehrliche Einordnung:** Der mittlere Effekt von starkem Niederschlag ist klein (H1: rund +13 Sekunden, r = 0,06 auf Juli 2025 bis November 2026, siehe E-16). Für eine einzelne Fahrt ist das kaum spürbar. Darum zeigt das Dashboard nicht den Mittelwert, sondern den Anteil verspäteter Halte pro Linie und Wetterklasse. Dieser ist für die Entscheidung der Pendlerin greifbarer. Die Aussage bleibt ein Zusammenhang im Zeitraum Juli 2025 bis November 2026, keine Kausalität (Limitationen in Abschnitt 6).

### 8.2 Aktualität pro Datenquelle

| Quelle | Aktualisierung in der Quelle | Aktualität im Projekt (Teil 2) | Begründung |
| --- | --- | --- | --- |
| Ist-Daten ÖV (opentransportdata.swiss) | täglich, für den Vortag | Batch, täglich | Das Modell lernt aus der Vergangenheit. Ein Tag Verzögerung ändert die Kennzahlen nicht. |
| Wetter Messwerte (MeteoSchweiz, SwissMetNet) | stündliche Werte | Batch, zusammen mit den Ist-Daten | Wird für Training und Baseline gebraucht. |
| Wetterprognose (Quelle noch offen, Vergleich in `docs/quellenprofil_wetterprognose.md`) | stündlich (MeteoSchweiz Lokalprognose) | Abruf mindestens täglich, Horizont höchstens 3 Tage | Eingabe der Prognose. Horizont begründet in E-03 (`docs/entscheidungsprotokoll.md`). |

Massstab ist die Frage «Wann verliert die Information ihren Wert für die Entscheidung?». Die Verspätungsmuster pro Linie ändern sich über Wochen kaum, ein täglicher Batch genügt. Die Wetterprognose muss dagegen regelmässig stimmen, weil die Pendlerin vor der Fahrt entscheidet.

### 8.3 Serving: Prognose mit mindestens zwei Modellen (Option B)

Entscheide E-02, E-09, E-10 im `docs/entscheidungsprotokoll.md` (Stand 8.12.2026, Abstimmung mit der Gruppe offen).

- **Ziel:** Verspätungsrisiko pro Linie, Tag und Zeitfenster für die nächsten höchstens 3 Tage. Zielgrösse ist «Halt ≥ 3 Minuten verspätet» (Klassifikation, Schwelle aus Abschnitt 4).
- **Modelle:** Mindestens zwei, die entwickelt, evaluiert und verglichen werden. Dazu eine Baseline ohne Wetter (übliche Verspätungsrate pro Linie und Stunde).
- **Merkmale:** prognostiziertes Wetter, Uhrzeit, Wochentag, Feiertag, Linie, Verkehrsmittel.
- **Evaluation:** zeitliche Aufteilung in Training und Test (E-05), Klassifikationsmetriken. Welche Metriken genau, ist noch festzulegen.
- **Forschungsfrage zum Modell (E-06, E-11):** Verbessern Wettermerkmale die Prognose gegenüber der Baseline ohne Wetter? Sie ist Unterfrage 2 in Abschnitt 2.
- **Prognoseeinheit (E-09):** Slot-Ebene (Linie × Stunde × Wochentag). Die Halt-Ebene bleibt als spätere Option offen.
- **Zeitraum und Aufteilung (E-10):** Training Juli 2025 bis Februar 2026, Validierung März 2026, Test Oktober und November 2026.
- **Auslieferung:** Das Dashboard zeigt die Prognose pro Linie.

Was der Lifecycle dafür braucht:

- **Ingestion:** Wetterprognose-Quelle regelmässig abrufen, neue Ist-Daten inkrementell laden (E-04).
- **Storage:** Parquet für Historie und Training. Für die Modellausgabe und die Anzeige ein Speicher für viele gleichzeitige Leser, der Vergleich mit MongoDB bleibt Aufgabe von Aladin (`docs/storage_evaluation.md`).
- **Transformation:** Merkmalsbildung und Training mit zeitlicher Aufteilung.
- **Orchestration:** Statt manuell ein Scheduler für den täglichen Ablauf, siehe `docs/lifecycle.md`.

## 9. Quellen

SBB AG. (o. J.). *So misst die SBB die Pünktlichkeit* [Webseite]. https://company.sbb.ch/de/unternehmen/verantwortung/kunden/puenktlichkeit.html

Bundesamt für Meteorologie und Klimatologie MeteoSchweiz. (2026). *Local forecast data*. MeteoSwiss Open Data. https://opendatadocs.meteoswiss.ch/e-forecast-data/e4-local-forecast-data
