# Rahmenbedingungen Projektarbeit Teil 2

Stand: 5.11.2026
Quellen: DAENG_Organisatorisches.pdf (Woche 1, Folien 7–11), Moodle Data Engineering HS26 (Kursseite, Ankündigungen), Semesterprogramm, Bewertungsraster LN2, Rückmeldung zu Teil 1 (siehe `docs/rueckmeldung.md`)

## Termine

| Was | Wann |
|---|---|
| Abgabe Zwischenstand Teil 2 inkl. Folien | Dienstag, 8.12.2026, 23:59 Uhr (laut Mail vom 7.12.2026) |
| Finale Abgabe Teil 2 inkl. Folien | 13.1.2027 (verlängert, Mail vom 7.12.2026) |
| Kolloquium Teil 2 (1/2) | laut ursprünglichem Semesterplan Mittwoch 9.12.2026; laut Timon eine Woche verschoben, genauen Termin im aktualisierten Semesterplan auf Moodle prüfen |
| Kolloquium Teil 2 (2/2) | Woche 14, Mittwoch 16.12.2026, 18:00–19:35 Uhr, Raum SW 111 |
| Prüfungsvorbereitung | 21.12.2026 – 17.1.2027 |
| Prüfungswochen | 18.1. – 10.2.2027 |

- Die Präsentationsreihenfolge für Teil 2 ist auf Moodle noch nicht veröffentlicht. Bei Teil 1 stand sie auf der Kursseite.
- Die Teilnahme an beiden Kolloquien ist obligatorisch, auch am Termin ohne eigene Präsentation. Bei Krankheit oder Militärdienst braucht es eine Bescheinigung (Ankündigung vom 27.10.2026).
- Fällt eine Person am eigenen Termin aus, präsentiert die Gruppe weiter. Der Teil der fehlenden Person wird nach Möglichkeit vorab aufgezeichnet und abgespielt, sonst gibt es einen Alternativtermin.

## Lehrveranstaltungen bis zur Abgabe (Semesterprogramm)

| Woche | Datum | Thema | Übung |
|---|---|---|---|
| 9 | 9.–15.11. | Transformation (1/3) | Übung 7 |
| 10 | 16.–22.11. | Transformation (2/3) | Übung 8 |
| 11 | 23.–29.11. | Transformation (3/3) | Übung 9 |
| 12 | 30.11.–6.12. | Serving | Übung 10 |
| 13 | 7.–13.12. | Unterströmungen, Kolloquium Teil 2 (1/2) | |
| 14 | 14.–20.12. | Zukunft von Data Engineering, Wrap-Up, Kolloquium Teil 2 (2/2) | |

Die Wochen 9–14 sind in Moodle noch ohne Inhalt (Stand 5.11.2026).

## Inhalt von Teil 2 (DAENG_Organisatorisches, Folie 9)

Generell gilt: Die Rückmeldungen zum 1. Leistungsnachweis (Teil 1) werden berücksichtigt.

- **Finaler Data-Engineering-Lifecycle:** Phasen Generation, Ingestion, Storage, Transformation, Serving und Unterströmungen.
- **Transformation Teil 2:** abschliessende Datenanalyse und -bereinigung samt Hypothesentest, dazu die abschliessende Transformation der Daten für die Phase Serving.
- **Serving:** eine der drei Optionen unten.
- **Beantwortung der Forschungsfragen.**

### Serving-Optionen (eine wählen)

- A) Anwendungsfall Analytik: Entwicklung einer Deployment-Umgebung.
- B) Anwendungsfall Machine Learning: Entwicklung, Evaluation und Vergleich von mindestens 2 Regressions- oder Klassifikationsmodellen.
- C) Anwendungsfall Künstliche Intelligenz: Entwicklung und Evaluation einer Applikation unter Einbezug von KI (z. B. LLM mit Agentic AI).

Ein festes Format ist nicht vorgeschrieben. Bisher geplant ist A (Web-Dashboard). Ob das bleibt, hängt von der Entscheidung zu Zielgruppe und Live-Betrieb ab (`docs/entscheidung_zielgruppe_live.md`).

### Art der Aufgaben und was abzugeben ist

- Konzeptionelle und theoretische Aufgaben (Fokus: Analyse, Entwurf, Begründung, Diskussion): Abgabe als Präsentation.
- Praktische Aufgaben (Fokus: Implementierung, technische Umsetzung): Abgabe als Präsentation und Artefakte (Code, Datenbanken).
- Für Teil 2 heisst das: Lifecycle und Begründungen kommen in die Präsentation, Transformation und Serving zusätzlich als Code und Daten ins Repo.

## Abgabe

Für Teil 2 steht noch keine eigene Abgabeaufgabe in Moodle. Wahrscheinlich gilt das Verfahren von Teil 1 (Annahme, bei Veröffentlichung der Aufgabe prüfen):

- Kommentierter Code (`.ipynb` oder `.py`), Daten und alle Präsentationsdateien auf einem separaten Abgabe-Branch auf GitHub, z. B. `abgabe-teil2`. Die Abgabe erfolgt jeweils am Vortag des ersten Kolloquium-Tages (laut Organisatorisches 27.10. und 8.12., 23:59 Uhr).
- Der Abgabe-Branch bleibt nach der Abgabe unverändert.
- In Moodle wird nur der direkte Link zum Abgabe-Branch eingetragen, pro Gruppe über den Abgabelink (Gruppe 4).
- Bei grossen Daten reicht ein Sample im Repo. Die vollständigen Daten liegen per Link im README des Abgabe-Branches, und die Prüfenden müssen während der gesamten Bewertung Zugriff haben.
- Das Repo `zeitmann/oev-wetter` ist öffentlich. Bei einem privaten Repo müssten die Prüfenden MariaPelli (Maria Rothstein) und vp-82 (Dr. Václav Pechtor) als Collaborators hinzugefügt werden.

## Referat

- 15 Minuten Präsentation pro Gruppe: Inhalte des Leistungsnachweises (Methoden und Resultate) und Limitationen.
- Die Präsentationszeit wird in gleichen Teilen unter den Gruppenmitgliedern aufgeteilt. Jede Person präsentiert einen eigenständigen Teil der Gruppenarbeit.
- Danach 7 Minuten Diskussion im Plenum mit Fragen von Kursteilnehmenden und von Prüfenden.
- Das Kolloquium ist Pass/Fail und obligatorisch. Es findet während der Kleinklassen statt.

## Bewertung

- Die Projektarbeit zählt 20 % der Modulnote (Teil 1 und Teil 2 zusammen), die schriftliche Prüfung 80 % (90 Minuten, Open Book).
- Die Prüfenden bewerten individuell pro Gruppenmitglied, basierend auf den eingereichten Projektdateien, der Präsentation und der Diskussion.
- Das Raster LN2 bewertet drei Bereiche: finaler Data-Engineering-Lifecycle, Transformation Teil 2 und Serving.
- Jeder Bereich wird nach 9 Kriterien mit 1–4 Punkten beurteilt: Kohärenz, Vollständigkeit, Skalierbarkeit, Fachlichkeit, Funktionalität, Objektivität, Originalität, Signifikanz, Eigenständigkeit.
- Eigenständigkeit bezieht sich auf externe Quellen (Literatur und Code-Vorlagen). Diese werden per Kommentar im Notebook oder in der `.py`-Datei zitiert, gemäss Zitierleitfaden der ZHAW (SML, APA 7).
- Punkte: 4 ausgezeichnet, 3 gut, 2 genügend, 1 ungenügend, keine Antwort.
- Die Note ergibt sich aus dem Durchschnitt aller Kriterien. Ein Durchschnitt über 2 Punkten ergibt mindestens eine 4,25.

## Hinweise aus der Vorlesung und der Rückmeldung

- Skalierbarkeit ("Architect for scalability") von Anfang an berücksichtigen.
- 1–2 übergeordnete Forschungsfragen und einige untergeordnete in Teil 1 und Teil 2 beantworten.
- Zielgruppe festlegen (z. B. Pendler). Nutzen entsteht laut Dozentin nur mit Livedaten und Predictions, dazu gehört das Konzept für den Live-Betrieb.
- Kritik an DuckDB, Stream und CSV klären. Parquet wurde genannt.
- Aus der Rückmeldung zu Teil 1: Code durchgehend kommentieren und Zahlen in Folien einheitlich schreiben (Komma statt Punkt).

## Offen

- [ ] Moodle auf die Teil-2-Aufgabe prüfen (Abgabelink, Reihenfolge der Präsentationen), sobald sie veröffentlicht ist.
- [ ] Kolloquiumstermin wählen: 9.12. oder 16.12.2026.
- [ ] Zielgruppe, Live-Betrieb und Serving-Option entscheiden (`docs/entscheidung_zielgruppe_live.md`).
- [ ] Aufgabenverteilung Teil 2 in `Aufgabenaufteilung.md`.
