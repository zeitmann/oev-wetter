# Lifecycle (AP 6, Stand Teil 2: 8.12.2026)

Projektarbeit Teil 1, Gruppe 4. Autor: Timon (Paket A), ergänzt um Paket C am 26.10.2026. Ingestion und Storage sind von Paket B belegt (`docs/storage_evaluation.md`, `docs/quellenprofil_istdaten.md`). Wetter und Transformation sind umgesetzt (`docs/quellenprofil_wetter.md`, `docs/transformation.md`). Für Teil 2 ist der Lifecycle auf Option B (Prognose mit mindestens zwei Modellen) ausgerichtet. Begründungen: `docs/entscheidungsprotokoll.md` (E-01 bis E-11), Plan: `docs/plan_option_b.md`. Was unten als «Teil 2» steht, ist geplant und noch nicht umgesetzt.

Bezeichnungen der Phasen und Unterströmungen nach den Kursfolien (Reis & Housley, 2022).

## 1. Diagramm

```mermaid
flowchart TB
    subgraph P["Phasen des Data Engineering Lifecycle"]
        direction LR
        G["<b>Generation</b><br/>Ist-Daten v2<br/>Fahrplan GTFS<br/>swissBOUNDARIES3D<br/>SwissMetNet Messwerte<br/>MeteoSchweiz Lokalprognose"]
        I["<b>Ingestion</b><br/>Python-Skripte<br/>ÖV: Monats-Zip, Wetter: STAC-CSV<br/>filtern, idempotent<br/>Prognose täglich archivieren"]
        S["<b>Storage</b><br/>DuckDB und Parquet<br/>Historie als Parquet<br/>Prognosearchiv"]
        T["<b>Transformation</b><br/>Bereinigung<br/>räumlicher und zeitlicher Join<br/>Hypothesentests<br/>Slot-Tabelle, Merkmale"]
        V["<b>Serving</b><br/>Prognose mit Baseline<br/>und 2 Modellen<br/>Anzeige im Dashboard"]
        G --> I --> S --> T --> V
        V -. "Prognose gegen Ist-Daten prüfen" .-> T
    end

    subgraph U["Unterströmungen"]
        direction LR
        U1["Security"]
        U2["Data Management"]
        U3["DataOps"]
        U4["Data Architecture"]
        U5["Orchestration"]
        U6["Software Engineering"]
    end

    P ~~~ U
```

## 2. Pro Phase: Quelle, Werkzeug, Entscheidung

| Phase | Quelle / Eingang | Werkzeug | Entscheidung und Begründung | Stand |
| --- | --- | --- | --- | --- |
| Generation | Ist-Daten v2, Fahrplan GTFS, swissBOUNDARIES3D, MeteoSchweiz SwissMetNet und swisstopo-Geländehöhen | fremde Quellsysteme | Teil 1: 1.1.–31.3.2026. Teil 2: Ist-Daten Juli 2025 bis November 2026 (E-04), Prognose für höchstens 3 Tage (E-03). Wetter als fertige Stundenwerte. 13 Stationen in den vier Kantonen, 10 mit ausreichenden Kernparametern. | Teil 1 belegt, Teil 2 geplant |
| Ingestion | ÖV-Monatsarchiv, Wetter-Stations-CSV über STAC, GeoAdmin-Höhendienst | Python (`ingest_istdaten.py`, `build_haltestellen.py`, `ingest_wetter.py`, `build_haltestellen_hoehen.py`), DuckDB | Batch für den Untersuchungszeitraum. Teil 2 zusätzlich täglich: MeteoSchweiz-Lokalprognose abrufen und als eigenes Archiv speichern, weil die Quelle ältere Prognosen nicht lange vorhält (E-07, `docs/quellenprofil_wetterprognose.md`). ÖV streamend filtern; Wetter auf Stations-/Stundenebene laden. Rohdateien und Höhenantworten cachen, Schlüssel verhindern Duplikate, Log pro Tag und Logfile. | belegt, B/C |
| Storage | gefilterte Halte, Haltestellen, Wetterstationen und -messungen | DuckDB (eine Datei), Parquet-Ordner auf OneDrive | DuckDB gegenüber SQLite, PostgreSQL und MongoDB: analytische Abfragen, CSV streamend einlesen, kein Server, sofort nachbaubar. 90 Tage Ostschweiz: 17,07 Mio. Halte, 2,6 GB, ca. 16 Min. PostgreSQL ist die nächste Stufe für Teil 2. Für 17 Monate wird der Platz knapp (hochgerechnet ca. 18 GB), die Halt-Daten werden bei Bedarf als Parquet aufgehoben (E-09). | Teil 1 belegt, Teil 2 geplant |
| Transformation | `halt`, `haltestelle`, `wettermessung` | DuckDB-SQL, Python (pandas, SciPy, statsmodels), Notebooks | Nur gemessene Ankünfte, −10 bis +60 Min., Ausfälle/Durchfahrten ausschliessen. Nächste geeignete Station innerhalb 30 km/500 m Höhendifferenz. Zeitlicher Join nach Soll-Ankunft auf das Wetterintervall in UTC. 11,63 Mio. Analysehalte, H1–H3 mit Effektstärke. Ergebnis: `analyse_halt`, `analyse_stunde`, lokale Parquet-Dateien. Teil 2: Slot-Tabelle (Linie × Stunde × Wochentag, E-09), Merkmale, zeitliche Aufteilung (E-10). | Teil 1 umgesetzt, Teil 2 geplant |
| Serving | Slot-Tabelle mit Merkmalen, Wetterprognose | Python (scikit-learn: Baseline, logistische Regression, Gradient Boosting), Dashboard | Option B: Zielgrösse «Halt oder Slot ≥ 3 Min. verspätet», mindestens zwei Modelle plus Baseline ohne Wetter, Metriken ROC-AUC, PR-AUC, Brier-Score und Kalibrierung (E-02, E-08). Training mit Messwerten, Betrieb mit Prognose (E-07). Anzeige im Dashboard. Das Dashboard aus Teil 1 bleibt als Analytik-Ansicht. | Teil 2 geplant |

## 3. Unterströmungen im Projekt

| Unterströmung | Umsetzung im Projekt |
| --- | --- |
| Security | Nur offene Daten, keine Personendaten. Quellenangabe nach Lizenz Pflicht. Die Daten von B und C liegen auf OneDrive mit ZHAW-Zugriff. Keine Zugangsdaten im Repo (`.env` ist ausgeschlossen). |
| Data Management | Quellenprofile, gemeinsame Schema-Absprache, Bereinigungs- und Join-Bilanzen. Gemessener Ankunftsstatus vor Bereinigung: Bahn 89,72 %, Bus 65,94 %; die früher genannten 97 %/69 % betreffen Abfahrten. Wetterlücken und räumliche Abdeckung sind dokumentiert. |
| DataOps | Idempotente Ingestion, `ingest_log` mit Zeilen vor und nach dem Filter, Fehlern und Dauer. Wiederholbarer Aufbau der Datenbank mit einem Befehl. Versionierung in Git, Arbeit auf Branches. |
| Data Architecture | Batch-Architektur mit DuckDB und Parquet. Skalierbar auf mehr Kantone oder die ganze Schweiz (ca. 210 Mio. Zeilen, 34 GB hochgerechnet). Für Teil 2 ist der Wechsel auf PostgreSQL möglich. |
| Orchestration | Entscheid: manuell, mit festgelegter Reihenfolge der Skripte (Haltestellenliste, Ist-Daten, Wetter, Transformation, in der README beschrieben). Ein Scheduler lohnt sich für Teil 1 nicht, weil es sich um ein einmaliges Archiv von 90 Tagen handelt und jeder Schritt wiederholbar ist (idempotent, Log pro Tag). Teil 2 ändert das: Die Prognose braucht täglich neue Wetterdaten, darum ist ein Scheduler für den täglichen Ablauf (Prognose holen, Merkmale bilden, Modell anwenden) geplant. Das Werkzeug ist noch offen (cron oder ein Orchestrierungswerkzeug). |
| Software Engineering | Python und SQL, `requirements.txt`, kommentierter Code mit Quellen nach APA 7, Notebooks in `notebooks/`, Skripte in `src/`, Abgabe über einen eingefrorenen Branch. |

## 4. Serving: Prognose und Dashboard (Teil 2, geplant)

- **Prognose:** Verspätungsrisiko pro Linie, Stunde und Wochentag für die nächsten höchstens 3 Tage. Gedacht für Pendlerinnen und Pendler (E-01, E-02, E-03).
- **Modelle:** Baseline ohne Wetter, logistische Regression, Gradient Boosting. Vergleich mit zeitlicher Aufteilung: Training Juli 2025 bis Februar 2026, Validierung März 2026, Test Oktober und November 2026 (E-10).
- **Wetter:** Training mit SwissMetNet-Messwerten, Betrieb mit der MeteoSchweiz-Lokalprognose. Dieselben Merkmale in beiden Fällen. Schnee und Frost werden aus Niederschlag und Temperatur abgeleitet, weil die Prognose keine Schneehöhe liefert (E-07).
- **Dashboard:** Prognose pro Linie, dazu die Ansichten aus Teil 1: Karte, Zeitreihen, Filter (Verkehrsmittel, Tageszeit, Niederschlagsklasse, Kanton, Linie) und Kennzahlen zu H1 bis H3.
- **Datenfluss:** Transformation schreibt aggregierte Tabellen und die Modellausgabe, das Dashboard liest diese. Technologie und Speicher fürs Dashboard sind noch offen (Vergleich in `docs/storage_evaluation.md`).
- **Rückkopplung:** Die Prognose wird später mit den eingetroffenen Ist-Daten verglichen. Das ist der Pfeil von Serving zurück zur Transformation im Diagramm.

## 5. Umsetzung Paket C und Datenablage

- Wetter-Ingestion: `src/ingest_wetter.py`; Haltestellenhöhen: `src/build_haltestellen_hoehen.py`.
- Transformation und Statistik: `src/transform.py`, `src/analyse.py`, ausgeführte Notebooks.
- Wetterspalten wie in Bs Schema, Ergebnisse lokal in DuckDB und `data/processed/`.
- Übergabe, Resultate und Folienvorlage: `docs/uebergabe_paket_c.md`.
- Ablage: Wetter-/Höhenrohdaten und bereinigte Vollbestände liegen als `paket_c_daten.zip` im selben OneDrive-Ordner wie Bs Daten (Link im README).

## Quellen

Reis, J., & Housley, M. (2022). *Fundamentals of data engineering*. O'Reilly Media.

DuckDB Foundation. (2026). *DuckDB documentation*. https://duckdb.org/docs/
