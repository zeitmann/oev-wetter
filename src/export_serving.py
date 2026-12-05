"""Serving-Export: aggregierte Kennzahlen fuer das Web-Dashboard (Teil 2).

Das Dashboard liest keine Rohdaten, sondern nur dieses kleine Aggregat. Es ist
bewusst dokumentenorientiert aufgebaut: ein JSON-Dokument pro Linie mit allen
Kennzahlen, die das Dashboard fuer diese Linie braucht. So genuegt ein einziger
Lesezugriff pro Linie, und dieselben Dokumente koennten ohne Umbau in eine
MongoDB-Collection geladen werden (Vergleich fuer die finale Abgabe, Frage 3).

Inhalt von dashboard/data/dashboard.json:
- meta:       Zeitraum, Erstellungszeit (ISO 8601 mit Zeitzone), Definitionen
- linien:     ein Dokument pro Linie (Kennzahlen nach Wetterklasse und Tageszeit,
              Anteil gemessener Ankuenfte, Haltestellen fuer die Suche)
- hypothesen: H1 bis H3 mit und ohne Linienfilter (aus analyse_vollstaendigkeit.py)
- qualitaet:  Verteilung des REAL-Anteils pro Linie und Werte pro Betreiber (H4)
- lifecycle:  Zahlen pro Phase (Generation bis Serving) aus Datenbank und ingest_log

Zusaetzlich wird dieselbe Struktur als dashboard/data/dashboard.js geschrieben
(window.DASHBOARD_DATA = ...). Damit laesst sich das Dashboard auch ohne
Webserver per Doppelklick auf index.html oeffnen (fetch() ist bei file:// gesperrt).

Voraussetzung: load_paket_b.py, ingest_wetter.py, transform.py und
analyse_vollstaendigkeit.py sind gelaufen (Tabelle qualitaet_linie existiert).

Quellen (APA 7):
DuckDB Foundation. (2026). DuckDB documentation: Aggregate functions, GROUPING SETS.
    https://duckdb.org/docs/sql/query_syntax/grouping_sets
Reis, J., & Housley, M. (2022). Fundamentals of data engineering. O'Reilly Media.
    (Kapitel 9, Serving Data for Analytics)
"""
import argparse
import json
import math
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
ERG = ROOT / 'docs/ergebnisse'

# Unter dieser Anzahl Halte pro Zelle (Linie x Wetter x Tageszeit) zeigt das
# Dashboard keinen Wert, sondern «zu wenig Daten». Starker Niederschlag betrifft
# nur rund 1 % der Halte, kleine Linien haben dort sonst Zufallswerte.
MIN_HALTE_ZELLE = 100

# Linienschluessel wie in analyse_vollstaendigkeit.py (Bahn: Linienbezeichnung,
# Bus: Betreiber + Linienbezeichnung). t = Tabellenpraefix.
def linie_sql(t=''):
    return (f"CASE WHEN {t}verkehrsmittel_gruppe = 'Bahn' "
            f"THEN 'Bahn|' || coalesce({t}linien_text, '?') "
            f"ELSE 'Bus|' || coalesce({t}betreiber_abk, '?') || '|' || coalesce({t}linien_text, '?') END")


def zahl(x, stellen=4):
    """NaN/None in JSON als null schreiben und Zahlen runden (kleinere Datei)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return round(float(x), stellen)


def kennzahlen(con):
    """Kennzahlen pro Linie, Wetterklasse und Tageszeit mit GROUPING SETS."""
    # Wetterklassen fuer Pendler: normal = weder starker Niederschlag noch Schnee/Frost.
    # Starker Niederschlag und Schnee/Frost koennen gleichzeitig zutreffen; ein Halt
    # zaehlt dann in beiden Klassen. Deshalb wird jede Klasse einzeln aggregiert.
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE dash_basis AS
        SELECT {linie_sql('h.')} AS linie, a.an_verspaetung_min AS v, a.hvz,
               a.starker_niederschlag AS stark, coalesce(a.schnee_frost, false) AS schnee
        FROM analyse_halt a
        JOIN halt h USING (betriebstag, fahrt_bezeichner, bpuic, halt_nr)
    """)
    teile = []
    for klasse, bedingung in [('normal', 'NOT stark AND NOT schnee'), ('stark', 'stark'), ('schnee', 'schnee')]:
        teile.append(con.execute(f"""
            SELECT linie, '{klasse}' AS wetter,
                   CASE WHEN hvz IS NULL THEN 'alle' WHEN hvz THEN 'hvz' ELSE 'nvz' END AS zeit,
                   count(*) AS n,
                   avg((v >= 3)::INT) AS verspaetet_anteil,
                   avg(v) AS mittel_min,
                   quantile_cont(v, 0.9) AS p90_min
            FROM dash_basis WHERE {bedingung}
            -- (linie) = alle Tageszeiten zusammen, (linie, hvz) = getrennt nach HVZ/NVZ
            GROUP BY GROUPING SETS ((linie), (linie, hvz))
        """).df())
    return pd.concat(teile, ignore_index=True)


def linien_info(con):
    """Stammangaben pro Linie: typische Strecke, Kantone, Haltestellen fuer die Suche."""
    # Einige Betreiber (z. B. VBSG, REGO) liefern in den Ist-Daten keinen
    # Haltestellennamen. Der Name kommt deshalb aus den Stammdaten (haltestelle),
    # ueber die 7-stellige Haltestellennummer; der Name aus den Ist-Daten ist Ersatz.
    con.execute("""
        CREATE OR REPLACE TEMP VIEW halt_name AS
        SELECT h.*, coalesce(s.name, h.haltestellen_name) AS name
        FROM halt h LEFT JOIN haltestelle s ON s.bpuic = h.bpuic_haltestelle
    """)
    # Typische Strecke = haeufigste Kombination aus erstem und letztem Halt einer
    # Fahrt innerhalb der Ostschweiz (Fahrten koennen ausserhalb weiterfahren).
    strecke = con.execute(f"""
        WITH fahrt AS (
            SELECT {linie_sql()} AS linie, betriebstag, fahrt_bezeichner,
                   arg_min(name, coalesce(an_soll, ab_soll)) AS von,
                   arg_max(name, coalesce(an_soll, ab_soll)) AS bis
            FROM halt_name GROUP BY ALL
        )
        SELECT linie, mode(von || ' – ' || bis) AS strecke FROM fahrt GROUP BY linie
    """).df()
    halte = con.execute(f"""
        SELECT {linie_sql('h.')} AS linie,
               list(DISTINCT a.kanton ORDER BY a.kanton) AS kantone,
               list(DISTINCT h.name ORDER BY h.name) FILTER (WHERE h.name IS NOT NULL) AS haltestellen,
               count(*) AS analyse_halte
        FROM analyse_halt a JOIN halt_name h USING (betriebstag, fahrt_bezeichner, bpuic, halt_nr)
        GROUP BY 1
    """).df()
    return strecke.merge(halte, on='linie', how='inner')


def linien_dokumente(con):
    """Ein Dokument pro Linie zusammenbauen (Grundlage fuer Linienauswahl im Dashboard)."""
    qual = con.execute('SELECT * FROM qualitaet_linie').df()
    info = linien_info(con)
    werte = kennzahlen(con)
    df = qual.merge(info, on='linie', how='inner')
    docs = []
    for _, r in df.sort_values(['verkehrsmittel_gruppe', 'linien_text']).iterrows():
        w = werte.loc[werte.linie == r.linie]
        kennz = {}
        for zeit in ('alle', 'hvz', 'nvz'):
            kennz[zeit] = {}
            for klasse in ('normal', 'stark', 'schnee'):
                z = w.loc[(w.zeit == zeit) & (w.wetter == klasse)]
                n = int(z.n.iloc[0]) if len(z) else 0
                genug = n >= MIN_HALTE_ZELLE
                kennz[zeit][klasse] = {
                    'n': n,
                    'verspaetet_anteil': zahl(z.verspaetet_anteil.iloc[0]) if genug else None,
                    'mittel_min': zahl(z.mittel_min.iloc[0], 3) if genug else None,
                    'p90_min': zahl(z.p90_min.iloc[0], 2) if genug else None,
                }
        docs.append({
            '_id': r.linie,
            'verkehrsmittel': r.verkehrsmittel_gruppe,
            'linie': r.linien_text,
            'betreiber': r.betreiber_abk,
            'betreiber_alle': r.betreiber_alle,
            'strecke': r.strecke if isinstance(r.strecke, str) else None,
            'kantone': list(r.kantone),
            'haltestellen': list(r.haltestellen),
            'qualitaet': {'halte_geplant': int(r.halte_geplant), 'halte_real': int(r.halte_real),
                          'real_anteil': zahl(r.real_anteil), 'vergleichbar': bool(r.vergleichbar)},
            'analyse_halte': int(r.analyse_halte),
            'kennzahlen': kennz,
        })
    return docs


def hypothesen():
    """Ergebnisse H1 bis H3 mit und ohne Linienfilter aus den CSV von analyse_vollstaendigkeit.py."""
    t = pd.read_csv(ERG / 'vollstaendigkeit_sensitivitaet.csv')
    r = pd.read_csv(ERG / 'vollstaendigkeit_regression.csv')
    tests = [{'variante': x.variante, 'vergleich': x.vergleich, 'n_wetter': int(x.n_wetter),
              'n_sonst': int(x.n_sonst), 'differenz_min': zahl(x.differenz_min),
              'verspaetet_wetter_anteil': zahl(x.verspaetet_wetter_anteil),
              'verspaetet_sonst_anteil': zahl(x.verspaetet_sonst_anteil),
              'p_wert': float(x.p_wert), 'rang_biserial': zahl(x.rang_biserial)} for x in t.itertuples()]
    regression = [{'variante': x.variante, 'hypothese': x.hypothese, 'interaktion_min': zahl(x.interaktion_min),
                   'ci95_unten': zahl(x.ci95_unten), 'ci95_oben': zahl(x.ci95_oben),
                   'p_wert': float(x.p_wert)} for x in r.itertuples()]
    return {'tests': tests, 'regression': regression}


def qualitaet(con):
    """Verteilung des REAL-Anteils (Bins zu 10 %) pro Verkehrsmittel und Werte pro Betreiber."""
    bins = con.execute("""
        SELECT verkehrsmittel_gruppe AS gruppe,
               least(floor(real_anteil * 10), 9)::INT AS bin,
               count(*) AS linien, sum(halte_geplant) AS halte
        FROM qualitaet_linie GROUP BY ALL ORDER BY 1, 2
    """).df()
    betr = pd.read_csv(ERG / 'qualitaet_betreiber.csv').head(15)
    schw = pd.read_csv(ERG / 'vollstaendigkeit_schwellen.csv')
    return {
        'bins': [{'gruppe': b.gruppe, 'bin': int(b.bin), 'linien': int(b.linien), 'halte': int(b.halte)}
                 for b in bins.itertuples()],
        'betreiber': [{'gruppe': b.verkehrsmittel_gruppe, 'betreiber': b.betreiber_abk,
                       'halte_geplant': int(b.halte_geplant), 'real_anteil': zahl(b.real_anteil),
                       'geschaetzt_anteil': zahl(b.geschaetzt_anteil)} for b in betr.itertuples()],
        'schwellen': [{'schwelle': float(s.schwelle), 'gruppe': s.verkehrsmittel_gruppe,
                       'linien': int(s.linien), 'linien_vergleichbar': int(s.linien_vergleichbar),
                       'halte_anteil_vergleichbar': zahl(s.halte_anteil_vergleichbar)} for s in schw.itertuples()],
    }


def lifecycle(con, db_path, anzahl_linien):
    """Kennzahlen pro Lifecycle-Phase, direkt aus der Datenbank gemessen."""
    one = lambda sql: con.execute(sql).fetchone()
    tage, roh, gefiltert, dauer = one("""SELECT count(*), sum(zeilen_roh), sum(zeilen_gefiltert), sum(dauer_s)
                                         FROM ingest_log WHERE quelle = 'istdaten'""")
    bereinigung = pd.read_csv(ERG / 'bereinigung.csv')
    return {
        'ist_tage': int(tage), 'ist_zeilen_roh': int(roh), 'ist_zeilen_gefiltert': int(gefiltert),
        'ist_dauer_min': zahl(dauer / 60, 1) if dauer else None,
        'haltestellen': int(one('SELECT count(*) FROM haltestelle')[0]),
        'halte': int(one('SELECT count(*) FROM halt')[0]),
        'wetterstationen': int(one('SELECT count(DISTINCT station_abk) FROM wettermessung')[0]),
        'wettermessungen': int(one('SELECT count(*) FROM wettermessung')[0]),
        'zuordnung_haltestellen': int(one('SELECT count(*) FROM haltestelle_station')[0]),
        'analyse_halte': int(one('SELECT count(*) FROM analyse_halt')[0]),
        'analyse_stunde': int(one('SELECT count(*) FROM analyse_stunde')[0]),
        'bereinigung': {r.bereinigung: int(r.halte) for r in bereinigung.itertuples()},
        'duckdb_gb': zahl(db_path.stat().st_size / 1e9, 2),
        'linien_dashboard': anzahl_linien,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--db', type=Path, default=ROOT / 'data/oev_wetter.duckdb')
    p.add_argument('--out', type=Path, default=ROOT / 'dashboard/data')
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    params = json.loads((ERG / 'parameter.json').read_text(encoding='utf-8'))
    # Nur lesen: der Export veraendert die Datenbank nicht.
    with duckdb.connect(str(args.db), read_only=True) as con:
        con.execute('SET enable_progress_bar = false')
        linien = linien_dokumente(con)
        daten = {
            'meta': {
                'erstellt': datetime.now(ZoneInfo('Europe/Zurich')).isoformat(timespec='seconds'),
                'zeitraum_von': params['start'], 'zeitraum_bis': params['end'],
                'niederschlag_q90_mm': params['niederschlag_q90_mm'],
                'min_halte_zelle': MIN_HALTE_ZELLE, 'schwelle_vergleichbar': 0.8,
            },
            'linien': linien,
            'hypothesen': hypothesen(),
            'qualitaet': qualitaet(con),
            'lifecycle': lifecycle(con, args.db, len(linien)),
        }
    # allow_nan=False: ein fehlender Wert (NaN) waere ungueltiges JSON und soll sofort auffallen.
    text = json.dumps(daten, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    (args.out / 'dashboard.json').write_text(text, encoding='utf-8')
    (args.out / 'dashboard.js').write_text(
        '// Automatisch erzeugt von src/export_serving.py, nicht von Hand aendern.\n'
        f'window.DASHBOARD_DATA = {text};\n', encoding='utf-8')
    print(f"{len(linien)} Linien, {len(text) / 1024:.0f} KB nach {args.out}")


if __name__ == '__main__':
    main()
