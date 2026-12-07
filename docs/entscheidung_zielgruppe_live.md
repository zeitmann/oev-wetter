# Entscheidung Teil 2: Zielgruppe und Live-Betrieb

Stand: 4.11.2026 (Entwurf). Entschieden am 7.12.2026, siehe `docs/entscheidungsprotokoll.md` (E-01 bis E-05). Dieses Dokument bleibt als Herleitung der Optionen stehen.
Auslöser: Rückmeldung der Dozentin zu Teil 1, siehe `docs/rueckmeldung.md`
Frist: Abgabe Teil 2 am 8.12.2026, 23:59 Uhr; Kolloquium 9.12. oder 16.12.2026

## Ausgangslage

Die Dozentin verlangt, dass wir uns auf eine Zielgruppe festlegen (Beispiel: Pendler). Nutzen entstehe nur mit Livedaten, damit Predictions möglich sind. Dazu gehöre das ganze Konzept, was es für Live-Betrieb und Predictions braucht. Sie hat ausserdem gefragt, warum wir DuckDB, Stream und CSV nutzen, und Parquet genannt.

Unsere Ergebnisse aus Teil 1: H1 gestützt (+13 Sek., r = 0,07), H2 und H3 nicht gestützt (H3 mit umgekehrter Richtung).

## Kernfrage

Zwingt uns die Zielgruppenwahl, alles live zu konzipieren?

Nein, nicht zwingend. Entscheidend ist, was die Zielgruppe mit dem Ergebnis macht. Live ist nur nötig, wenn wir eine Prognose für den laufenden Betrieb anbieten.

| Variante | Nutzung des Ergebnisses | Live nötig? | Serving-Option (Organisatorisches) |
|---|---|---|---|
| A: Pendler | Entscheid im Moment (früher losgehen, umsteigen) | Ja, mit Prognose | Voraussichtlich B (ML) oder A mit Prognose |
| B: SBB Planung | Fahrplan, Pufferzeiten, Winterkonzept anpassen | Nein, historische Daten genügen | A (Analytik, Dashboard) |
| C: SBB Betrieb / Disposition | Verspätungen für die nächsten Stunden vorhersagen | Ja | B (ML) |

## Zu treffende Entscheidungen

Reihenfolge: Jede Entscheidung baut auf der vorherigen auf.

### E1: Zielgruppe

- Optionen: A Pendler, B SBB Planung, C SBB Betrieb
- Offen: Wer entscheidet in der Gruppe, und was erwartet die Dozentin?
- Vorgehen: Bei der Dozentin nachfragen, ob ein Planungs-Use-Case ohne Live für sie in Ordnung ist (betrifft Variante B).

### E2: Live-Betrieb ja oder nein

- Folgt aus E1: A und C brauchen Live, B nicht.
- Bei B muss das Konzept begründen, warum Live nicht gebraucht wird.

### E3: Prognoseziel und Horizont (nur bei Live)

- Was wird vorhergesagt? Zum Beispiel Verspätung ab 3 Min. (Definition aus Teil 1) oder Verspätung in Minuten
- Für welchen Horizont (nächste Stunde, nächste Stunden, nächster Tag)?
- Auf welcher Ebene (Linie, Haltestelle, Strecke)?

### E4: Datenquellen im Live-Betrieb (nur bei Live)

- Ist-Daten in Echtzeit statt Monatsarchiv: passende Schnittstelle von opentransportdata.swiss prüfen
- Wetter: aktuelle Messwerte und Wetterprognose (MeteoSchweiz oder Alternative) prüfen
- Prüfen: Verfügbarkeit, Aktualisierungsrhythmus, Nutzungsbedingungen, Limiten

### E5: Ingestion

- Teil 1 war Batch: Monats-Zip laden, Tagesdatei lesen, filtern, in DuckDB ersetzen (idempotent)
- Live: regelmässige Abfrage oder Stream, Fehlerbehandlung, Nachladen verpasster Zeitfenster
- Bei Variante B bleibt Batch möglich

### E6: Storage

- Die Dozentin hat DuckDB, Stream und CSV kritisiert und Parquet genannt. Was konkret gemeint ist, wissen wir nicht.
- Für Live-Betrieb reicht DuckDB nicht (Einschätzung Timon). In Paket B war PostgreSQL als nächste Stufe für Teil 2 vorgesehen.
- Zu klären: Rolle von Parquet (Speicherformat statt CSV für Rohdaten und Historie), Datenbank für Live-Betrieb, Verhältnis zu `docs/storage_evaluation.md`
- Bei Variante B: Prüfen, ob DuckDB mit Parquet als Begründung genügt

### E7: Modell und Serving

- Predictions bedeuten Machine Learning. Die Serving-Option B verlangt mindestens 2 Regressions- oder Klassifikationsmodelle, die entwickelt, evaluiert und verglichen werden.
- Bisher geplant: Serving-Option A (Web-Dashboard). Zu entscheiden: bleibt A, oder wechseln wir zu B, oder kombinieren wir mit einem Dashboard?
- Hängt davon ab, ob der Aufwand bis 8.12. machbar ist.

### E8: Verhältnis zu den Hypothesen

- Der Effekt in H1 ist klein (r = 0,07), H2 und H3 sind nicht gestützt.
- Zu klären: Reicht das als Grundlage für eine Prognose oder für Planungsentscheide? Welche zusätzlichen Merkmale (Wetterprognose, Uhrzeit, Linie, Vortagesverspätung) braucht ein Modell?
- Die Hypothesen aus Teil 1 sollten in Teil 2 trotzdem abgeschlossen und ehrlich berichtet werden (Feedback aus Teil 1 einbeziehen).

### E9: Skalierung

- Teil 1: Ostschweiz, 3 Monate. Gemessen: ganze Schweiz hochgerechnet ca. 210 Mio. Zeilen, 34 GB, ca. 1 h (Paket B).
- Zu entscheiden: Bleibt der Scope bei der Ostschweiz, oder wird für Live-Betrieb angepasst?

## Abhängigkeiten

E1 → E2 → E3 → E4 → E5 → E6 → E7. E8 und E9 laufen parallel und beeinflussen E3 und E7.

## Nächste Schritte

- [ ] Gruppe: Zielgruppe wählen (E1)
- [ ] Bei der Dozentin nachfragen: Reicht ein Planungs-Use-Case ohne Live? Was war bei DuckDB, Stream und CSV gemeint?
- [ ] Je nach E1 Konzept (`docs/konzept.md`) und Lifecycle (`docs/lifecycle.md`) überarbeiten
- [ ] Aufgabenverteilung für Teil 2 festlegen (`Aufgabenaufteilung.md`)

## Hinweis

Alle Aussagen zu Optionen und zur Serving-Zuordnung sind Entwürfe. Entschieden ist bisher nichts.
