# Übergabe Teil 2 an Aladin und Enis

Stand: 8.12.2026, Branch `abgabe-teil2`. Dieses Blatt fasst zusammen, was sich seit dem Zwischenstand von gestern geändert hat und was ihr prüfen sollt, bevor Timon den Branch-Link in Moodle abgibt. Alle Begründungen stehen in `docs/entscheidungsprotokoll.md` (E-01 bis E-16).

## Branch holen

```bash
git fetch origin
git switch abgabe-teil2
git pull
```

Danach nicht auf diesem Branch weiterarbeiten. Nach der Abgabe bleibt er unverändert. Für alles Weitere einen eigenen Branch anlegen.

## Was sich seit gestern geändert hat

1. **Daten:** Ist-Daten vom 13.7.2025 bis 30.11.2026 geladen (505 Tage, 95 Mio. Halte). Im Archiv fehlen der 1. bis 12.7.2025 und der 12.10.2026 (E-15).
2. **Bereinigung (E-15):** 12 Betriebstage fallen ganz weg, weil grosse Betreiber stark untervertreten sind: 2.11., 12.11., 13.11., 19.12.2025, 12.1., 13.1., 5.2., 3.5., 14.5., 16.6., 2.8. und 26.11.2026. Bei kleinen Betreibern fallen 24 Betreiber-Tage weg. Dazu das Plausibilitätsfenster −10 bis +60 Minuten wie in Teil 1. Der Code ist `src/transform.py` mit dem Schalter `--bereinigung-teil2`. Danach bleiben 72 655 859 Halte in `analyse_halt`.
3. **Hypothesen (E-13, `docs/konzept.md` Abschnitt 3):** H1 bis H4 bleiben im Wortlaut. H5 ist neu der Modellvergleich (Wetter gegenüber Baseline), H6 der Vergleich Aggregat gegen Einzelhalte. **Aladins bisheriges H5 (Robustheit der Stationszuordnung) entfällt.**
4. **H1 bis H3 auf 17 Monaten neu gerechnet (E-16):** siehe Tabelle unten.
5. **Zielvariable (E-14):** gewichtete Klassifikation auf Slot-Ebene (Linie × Station × Datum × Stunde).
6. **Speicher (E-12):** DuckDB bleibt für die Verarbeitung, auf dem Mac in einer Datei (rund 16 GB), nicht im Repo.

## Ergebnisse H1 bis H3 (E-16)

| Hypothese | Teil 1 (3 Monate) | Teil 2 (17 Monate) | Aussage |
| --- | --- | --- | --- |
| H1 | +0,22 Min., r = 0,070 | +0,22 Min., r = 0,061 | gestützt, kleiner Effekt |
| H2 (Bus stärker als Bahn) | Interaktion −0,002 Min. | −0,27 Min. (Bus +0,19, Bahn +0,46) | nicht gestützt, Bahn stärker |
| H3 (HVZ stärker als NVZ) | Interaktion −0,06 Min. | +0,27 Min. (HVZ +0,37, NVZ +0,11) | gestützt, in Teil 1 umgekehrt |

Alle Effekte sind klein (R² der Interaktionsmodelle 1 bis 2 %). Warum sich H3 gegenüber Teil 1 gedreht hat, ist nicht geprüft (Zeitraum, Schwelle 2,6 statt 1,7 mm, Bereinigung). Dateien: `docs/ergebnisse/h1_wiederholung.csv`, `h2h3_gruppentests.csv`, `h2h3_regression.csv`.

## Was ihr prüfen sollt

- **Aladin:** Stimmt es für dich, dass dein H5 entfällt und dein H6 inhaltlich bleibt? Passt das Dashboard (Option A) als Auslieferung für die Prognose (E-02)? Stimmt der Abschnitt zum Speicher in `docs/entscheidungsprotokoll.md` (E-12) mit `docs/storage_evaluation.md` zusammen?
- **Enis:** Passen die Bereinigungsregeln (E-15) zu deiner Sicht auf die Wetterdaten (Stationen QUI, SCM, STK haben keine Niederschlagswerte und scheiden aus, es bleiben 10 Stationen)? Sind H1 bis H3 so wiederholt, wie du sie kennst (Tests und Schwellen unverändert, nur der Zeitraum und die Bereinigung sind neu)?
- **Alle:** Hypothesen-Nummern in `docs/konzept.md` Abschnitt 3, Option B als Serving (E-02, E-08), Zeitraum für Training, Validierung und Test (E-10).

## Was bis zur finalen Abgabe am 13.1.2027 offen ist

- Slot-Tabelle (E-14) und Baseline, dazu die Rückfallregel für Linien, die im Training nicht vorkommen
- Modelle: logistische Regression und Gradient Boosting, Auswertung H5 und H6
- Wetterprognose als Eingabe (Quelle laut `docs/quellenprofil_wetterprognose.md`), Prognosearchiv ab sofort täglich sichern
- **Timon:** Daten von Teil 2 (17 Monate, mindestens als Parquet) auf OneDrive laden, die Prüfenden einladen und den Link im README eintragen (die Datenbank liegt bisher nur lokal bei Timon)
- Zwischenfolien auf den Stand E-12 bis E-16 bringen, Folien für das Kolloquium
- `docs/konzept.md` Abschnitt 6 («nur drei Monate eines Winters») und `docs/aufgaben_kolloquium2.md` (H5) nachführen
- Ursachen der Betreiber-Lücken und der leeren Ankunftsstatus (5,9 %) klären
- Aufgabenverteilung für den Rest: noch offen, wir klären sie gemeinsam

## Nachvollziehen

Befehle und Reihenfolge stehen im README, Abschnitt «Erweiterter Zeitraum und Prognose (Teil 2, Zwischenstand)». Pakete und Versionen: `docs/pakete.md`.
