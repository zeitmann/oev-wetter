# Rückmeldung der Dozentin zu Teil 1

- Quelle: Kolloquium Teil 1, Data Engineering HS26 (ZHAW), Dozentin: Maria Rothstein
- Stand: 4.11.2026
- Gruppe 4: Timon, Aladin, Enis
- Thema: ÖV-Pünktlichkeit und Wetter (Ostschweiz)

Die Rückmeldung fliesst in Teil 2 ein (Abgabe 8.12.2026, 23:59 Uhr).

## 1. Zielgruppe festlegen

- Die Gruppe soll sich auf eine Zielgruppe festlegen, z. B. Pendler.
- Nutzen entsteht nur mit Livedaten, damit Predictions möglich sind.
- Dazu gehört das ganze Konzept: Was braucht es, um live zu gehen und Predictions zu machen?

## 2. Technologie-Entscheide (DuckDB, Stream, CSV)

- Die Dozentin hat kritisiert, warum DuckDB, Stream und CSV genutzt werden.
- Offen: Was genau damit gemeint ist, ist uns noch nicht klar und muss geklärt werden.
- Für einen Live-Betrieb müsste man die Technologie ohnehin anpassen, da DuckDB dann nicht mehr ausreicht.
- Parquet wurde ebenfalls genannt.

## Offene Punkte für Teil 2

- [ ] Zielgruppe festlegen und im Konzept (`docs/konzept.md`) verankern
- [ ] Konzept für den Live-Betrieb und Predictions ausarbeiten (Datenquellen live, Ingestion, Storage, Serving)
- [ ] Kritik zu DuckDB, Stream und CSV klären (ggf. bei der Dozentin nachfragen)
- [ ] Storage-Entscheid (`docs/storage_evaluation.md`) überprüfen, Rolle von Parquet prüfen
