# Quellenprofil Wetterprognose (Teil 2)

Stand: 7.12.2026. Recherche zu E-02 und E-03 (`docs/entscheidungsprotokoll.md`). Die Angaben stammen aus den unten genannten Dokumentationsseiten, abgerufen am 7.12.2026. Nicht Geprüftes ist als «offen» markiert.

## Anforderungen an die Quelle (aus dem Anwendungsfall)

- Prognose für höchstens 3 Tage (E-03), stündliche Auflösung.
- Niederschlag und Temperatur, daraus Schnee/Frost ableitbar wie in Teil 1.
- Räumlich passend zu den 13 SwissMetNet-Stationen in TG, SG und AR/AI, denen die Haltestellen zugeordnet sind.
- Regelmässig abrufbar (Orchestration), Lizenz klar.
- Für das Training: Prognosen aus der Vergangenheit, damit das Modell mit echten Prognosefehlern lernt statt mit Messwerten.

## Kandidaten

| Quelle | Inhalt | Horizont | Rhythmus | Format | Lizenz | Passt zu uns |
| --- | --- | --- | --- | --- | --- | --- |
| **MeteoSchweiz: Lokalprognose, Punktdaten** (STAC `ch.meteoschweiz.ogd-local-forecasting`) | Punktprognosen für Postleitzahlen, Bergpunkte und Wetterstationen. Wind, Strahlung, Wettertyp, Bewölkung, Niederschlag (Wahrscheinlichkeit und Menge, mit Quantilen), Sonnenscheindauer, Temperatur (mit Quantilen), Nullgradgrenze. Kein Schnee-Parameter in der Beschreibung. | neun Tage | stündlich aktualisiert | CSV, eine Datei pro Parameter, alle Punkte darin, Latin1, Zeiten in UTC | Open Data, Quelle «MeteoSchweiz» angeben | Wetterstationen als Punkte enthalten, also direkt mit unseren Stationen verknüpfbar. Offizielle Quelle, wie die Messwerte aus Teil 1. |
| **MeteoSchweiz: ICON-CH2-EPS und ICON-CH1-EPS** (Modelldaten) | Numerische Modellgitter (GRIB2): Temperatur, Feuchte, Niederschlag, Wind und mehr, mit Ensemble (CH2: 21 Mitglieder, CH1: 11) | CH2 120 Stunden, CH1 33 Stunden | CH2 alle 6 Stunden, CH1 alle 3 Stunden | GRIB2 über STAC-API | Open Data (CC-BY), Quelle angeben | Sehr genau, aber Gitterdaten brauchen Umrechnung auf Haltestellen oder Stationen. Daten, die älter als 24 Stunden sind, liefert die API laut Dokumentation nicht mehr (leere Antwort oder 403). |
| **Open-Meteo: Forecast API und Historical Forecast API** | Aufbereitete Modelldaten (darunter MeteoSchweiz ICON-CH1 und ICON-CH2), stündlich, mit Niederschlag, Schneefall und Schneehöhe | CH1 33 Stunden, CH2 120 Stunden | CH1 alle 3 Stunden, CH2 alle 6 Stunden | JSON per Punktabfrage (Koordinaten) | offen: Nutzungsbedingungen für nichtkommerzielle Nutzung und Namensnennung noch nicht geprüft | Archiv vergangener Prognosen für ICON-CH1 und ICON-CH2 ab 29.7.2025, damit liegt Januar bis März 2026 im Archiv. Einfache Abfrage pro Station. |

## Einschätzung

Die Quelle muss zwei Aufgaben erfüllen, und kein Kandidat erfüllt beide ohne Nachteil.

- **Für den Live-Betrieb (Serving):** Die Lokalprognose von MeteoSchweiz passt am besten. Sie enthält die Wetterstationen als Punkte, hat die gleiche Herkunft wie unsere Messwerte, reicht mit neun Tagen weit über die gewählten 3 Tage hinaus, wird stündlich aktualisiert und hat eine klare Lizenz. Schnee/Frost müsste wie in Teil 1 aus Niederschlag und Temperatur abgeleitet werden.
- **Für das Training:** Das Archiv vergangener Prognosen gibt es nur bei Open-Meteo (ab 29.7.2025). MeteoSchweiz liefert Modelldaten nur für die letzten 24 Stunden. Bei der Lokalprognose sagt die Dokumentation nichts darüber, ob frühere Läufe aufbewahrt werden (offen).
- **Mögliche Wege:**
  1. *Open-Meteo für Training und Betrieb.* Einheitliche Quelle, einfach, kein Bruch zwischen Training und Anwendung. Offen sind die Lizenz und dass Open-Meteo aufbereitete Daten anbietet.
  2. *Training mit gemessenem Wetter (SwissMetNet), Betrieb mit der Lokalprognose von MeteoSchweiz.* Das ist der Weg aus Teil 1 und braucht kein Prognosearchiv. Der Prognosefehler fehlt dann im Training, das wäre eine Limitation.
  3. *Eigenes Prognosearchiv aufbauen:* Ab sofort täglich die Lokalprognose von MeteoSchweiz abrufen und speichern. Bis zur Abgabe am 13.1.2027 entsteht ein eigenes Archiv von etwa fünf Wochen. Das ist eine echte Ingestion mit Orchestration und kann später mit Open-Meteo verglichen werden.

Entscheid: Weg 2, ergänzt um das eigene Archiv aus Weg 3 (E-07 im `docs/entscheidungsprotokoll.md`).

## Offene Prüfpunkte

- Lizenz und Namensnennung von Open-Meteo (Seite «Licence»).
- Ob MeteoSchweiz frühere Läufe der Lokalprognose aufbewahrt.
- Ob die Lokalprognose eine Punktkennung für alle unsere 13 Stationen enthält (`ogd-local-forecasting_meta_point.csv` prüfen).
- Bis zu welchem Datum die Ist-Daten v2 für Training und Test verfügbar sind (E-04).

## Prüfergebnisse vom 7./8.12.2026

- Alle 13 Stationen (ARH, BIZ, EBK, GUT, HAI, OBR, QUI, RAG, SAE, SCM, STG, STK, TAE) stehen in `ogd-local-forecasting_meta_point.csv` als Punkte vom Typ «Station», mit `point_id` (zum Beispiel STG 56, ARH 359). Die Datei war beim Abruf gekürzt, alle 13 kamen im sichtbaren Teil vor.
- Die Parameterkennungen der Lokalprognose stimmen mit den Messwerten überein: `rre150h0` (Niederschlag, Stunde), `tre200h0` (Temperatur), `fu3010h0` (Windgeschwindigkeit). Dazu Böen `fu3010h1`, Strahlung, Bewölkung, Quantile und die Nullgradgrenze `zprfr0hs`. Kein Schnee-Parameter.
- Aufbewahrung der Lokalprognose: Die STAC-Seite zeigt Einträge mit Ablaufdatum etwa drei Tage nach dem Eintrag. Daraus ist eine Aufbewahrung von wenigen Tagen geschlossen, nicht bestätigt.
- SwissMetNet: Pro Station gibt es Stundendateien «historical», «recent» und «now». Die Abdeckung von «recent» ist in den Metadaten nicht angegeben.
- Ist-Daten v2: Monatsarchive von Juli 2025 bis November 2026 auf archive.opentransportdata.swiss (im Browser geprüft). Die Seite ist für automatische Abfragen per Webabruf gesperrt, deshalb nur über den Browser lesbar.
- Open-Meteo: Auf der Seite der Historical Forecast API stehen keine Angaben zu Nutzungsbedingungen, Namensnennung oder Limits (nur eine Auswahl «Non-Commercial, Commercial, Self-Hosted»). Für Weg 2 nicht nötig.

## Quellen (APA 7)

Bundesamt für Meteorologie und Klimatologie MeteoSchweiz. (2026). *Local forecast data*. MeteoSwiss Open Data. https://opendatadocs.meteoswiss.ch/e-forecast-data/e4-local-forecast-data

Bundesamt für Meteorologie und Klimatologie MeteoSchweiz. (2026). *Numerical weather forecasting model ICON-CH1/2-EPS*. MeteoSwiss Open Data. https://opendatadocs.meteoswiss.ch/e-forecast-data/e2-e3-numerical-weather-forecasting-model

Open-Meteo. (2026). *Historical forecast API*. https://open-meteo.com/en/docs/historical-forecast-api

Open-Meteo. (2026). *MeteoSwiss API*. https://open-meteo.com/en/docs/meteoswiss-api
