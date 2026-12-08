# Python-Pakete und ihr Zweck im Repo

Stand: 8.12.2026. Quelle: Importe in `src/`, `tests/` und `notebooks/` sowie `requirements.txt`. Die Spalte «Teil 1» nennt die Versionen aus `docs/ergebnisse/umgebung.txt`. Die Spalte «Umgebung `oev`» nennt die Versionen, die für Teil 2 auf dem Mac installiert wurden (conda-Umgebung `oev`, Python 3.12.15). Leer heisst: Version nicht festgehalten, sie steht mit `pip list` in der Umgebung.

| Paket | In `requirements.txt` | Teil 1 | Umgebung `oev` | Zweck | Dateien |
| --- | --- | --- | --- | --- | --- |
| duckdb | ja (`>=1.1`) | 2.0.0 | 2.0.1 | Datenbank (eine Datei), Einlesen der CSV-Dateien, alle SQL-Abfragen | `ingest_istdaten.py`, `ingest_wetter.py`, `load_paket_b.py`, `transform.py`, `analyse.py`, `analyse_h1.py`, `analyse_h2h3.py`, `analyse_vollstaendigkeit.py`, `export_serving.py` |
| pandas | ja (`>=2.2`) | 3.1.0 | 3.1.2 | Tabellen im Speicher, CSV schreiben | `ingest_wetter.py`, `transform.py`, `analyse.py`, `analyse_h1.py`, `analyse_h2h3.py`, `build_*.py`, `export_serving.py` |
| numpy | über pandas | | | Haversine-Distanz Haltestelle–Station (`transform.py`), Rechnungen für Tests | `transform.py`, `analyse.py`, `analyse_h1.py`, `analyse_h2h3.py` |
| pytz | ja | | installiert | Zeitzonen von DuckDB (`TIMESTAMPTZ`) nach Python | wird von DuckDB verlangt, kein eigener Import |
| holidays | ja (`>=0.60`) | 0.107 | 0.110 | Kantonale Feiertage (TG, SG, AR, AI) für die Hauptverkehrszeit | `transform.py` |
| scipy | ja (`>=1.13`) | 1.18.1 | | Mann-Whitney-U-Test, Normalverteilung für den p-Wert | `analyse.py`, `analyse_h1.py`, `analyse_h2h3.py` |
| statsmodels | ja (`>=0.14`) | 0.15.0 | | Lineare Regression mit Interaktion (H2, H3) | `analyse.py` |
| matplotlib | ja (`>=3.9`) | 3.11.2 | | Grafiken für Notebook und Folien | `analyse.py` |
| geopandas, pyogrio, shapely | ja | | | Räumliche Daten: Haltestellenliste und Kantonsgrenzen (`swissBOUNDARIES3D`), nur für den einmaligen Bau der Haltestellenliste | `build_haltestellen.py` |
| pyproj | nein (kommt mit geopandas) | 3.8.0 | | Koordinaten umrechnen für die Höhenabfrage der Haltestellen | `build_haltestellen_hoehen.py` |
| nbformat, nbclient, ipykernel | ja | 5.11.1, 0.11.0, 7.4.0 | | Notebooks ausführen und als Kernel anbieten | `notebooks/` |
| python-pptx (`pptx`) | ja (`>=1.0`, 8.12.2026 ergänzt) | | | Folien erzeugen | `build_folien*.py`, `build_praesentation.py` |
| Pillow (`PIL`) | ja (`>=10`, 8.12.2026 ergänzt) | | | Grafiken für das Design der Folien | `build_design.py` |
| scikit-learn | ja (`>=1.5`, 8.12.2026 ergänzt) | | | Geplant für Teil 2: logistische Regression und Gradient Boosting (H5, E-08) | noch nicht vorhanden |

**Standardbibliothek** (keine Installation nötig): `argparse`, `json`, `logging`, `pathlib`, `datetime`, `urllib`, `zipfile`, `hashlib`, `zoneinfo`, `unittest`.

**Offen:**
- `scikit-learn` ist in `requirements.txt` eingetragen, aber noch nicht im Code verwendet und in der Umgebung `oev` nicht installiert (Modelle folgen bis Januar). `python-pptx` und `Pillow` werden nur für die Folien gebraucht.
- Versionen von scipy, statsmodels und matplotlib in der Umgebung `oev` sind nicht festgehalten.
- In der Umgebung `oev` waren zuerst nur duckdb, pandas und pytz installiert. `holidays` und `scipy` mussten bei den ersten Läufen von `transform.py` und `analyse_h1.py` nachinstalliert werden (8.12.2026).
