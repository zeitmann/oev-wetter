"""Vollstaendigkeit der Ankunftszeiten pro Linie und Sensitivitaet von H1 bis H3 (H4, Teil 2).

Frage aus dem Kolloquium 1: Wie vollstaendig muessen die Ankunftszeiten erfasst
sein, damit Bus- und Bahnlinien im Dashboard sinnvoll verglichen werden koennen?

Vorgehen:
1. Pro Linie wird der Anteil gemessener Ankuenfte berechnet (Status REAL statt
   PROGNOSE, GESCHAETZT, UNBEKANNT oder leer). Grundlage sind alle Halte aus
   `halt`, bei denen eine Ankunft geplant war (Soll-Ankunft vorhanden, kein
   Ausfall, keine Durchfahrt).
2. H4: Eine Linie gilt als vergleichbar, wenn mindestens 80 % ihrer Ankuenfte
   gemessen sind (Schwelle per --schwelle aenderbar). Ausgegeben wird auch, wie
   viele Linien bei 50, 80 und 90 % uebrig bleiben.
3. Sensitivitaetsanalyse: Die Tests von Paket C (H1 Mann-Whitney-U mit
   rang-biserialer Korrelation, H2/H3 Regression mit Wechselwirkung) laufen
   einmal mit allen Linien und einmal nur mit vergleichbaren Linien. Aendert sich
   das Ergebnis, hat die Datenqualitaet das Ergebnis mitbestimmt.

Definition Linie: Bahn = Linienbezeichnung (z. B. S1, IR13), weil eine Bahnlinie
in den Ist-Daten viele Zugnummern und teils mehrere Betreiber hat. Bus =
Betreiber + Linienbezeichnung, weil Busliniennummern nur pro Betreiber eindeutig
sind (Linie 2 gibt es z. B. in St. Gallen und in Frauenfeld).

Ausgabe (docs/ergebnisse/): qualitaet_linie.csv, qualitaet_betreiber.csv,
vollstaendigkeit_schwellen.csv, vollstaendigkeit_sensitivitaet.csv,
vollstaendigkeit_regression.csv. Zusaetzlich die Tabelle `qualitaet_linie` in
DuckDB, die src/export_serving.py fuer das Dashboard verwendet.

Quellen (APA 7):
Farizi, E. (2026). Hypothesentests H1 bis H3 (src/analyse.py) [Quellcode, projektintern].
    Die Funktionen compare() und interaction() werden unveraendert wiederverwendet.
SBB AG. (2026). Ist-Daten v2: Dokumentation der Felder (AN_PROGNOSE_STATUS).
    https://opentransportdata.swiss/de/cookbook/ist-daten/
DuckDB Foundation. (2026). DuckDB documentation. https://duckdb.org/docs/
"""
import argparse
import gc
import sys
from pathlib import Path

import duckdb
import pandas as pd

# Projektordner bestimmen und src/ importierbar machen, damit die Tests von C
# (analyse.py) wiederverwendet werden koennen statt sie zu kopieren.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
from analyse import compare, interaction  # noqa: E402

OUT = ROOT / 'docs/ergebnisse'

# SQL-Ausdruck fuer den Linienschluessel (siehe Docstring). Wird in mehreren
# Abfragen gebraucht und deshalb nur einmal definiert.
def linie_sql(t=''):
    """Linienschluessel als SQL; t = Tabellenpraefix (z. B. 'h.') bei Joins."""
    return (f"CASE WHEN {t}verkehrsmittel_gruppe = 'Bahn' "
            f"THEN 'Bahn|' || coalesce({t}linien_text, '?') "
            f"ELSE 'Bus|' || coalesce({t}betreiber_abk, '?') || '|' || coalesce({t}linien_text, '?') END")


LINIE_SQL = linie_sql()


def qualitaet_linie(con, schwelle, min_halte):
    """Tabelle qualitaet_linie in DuckDB anlegen: REAL-Anteil pro Linie."""
    con.execute(f"""
        CREATE OR REPLACE TABLE qualitaet_linie AS
        WITH basis AS (
            -- Nur Halte, an denen eine Ankunft geplant war. Ausfaelle und
            -- Durchfahrten haben keine Ankunft und zaehlen deshalb nicht.
            SELECT {LINIE_SQL} AS linie, verkehrsmittel_gruppe, linien_text,
                   betreiber_abk, an_status
            FROM halt
            WHERE an_soll IS NOT NULL
              AND NOT coalesce(faellt_aus, false)
              AND NOT coalesce(durchfahrt, false)
        )
        SELECT linie,
               any_value(verkehrsmittel_gruppe) AS verkehrsmittel_gruppe,
               any_value(linien_text) AS linien_text,
               -- Bei Bahnlinien mit mehreren Betreibern den haeufigsten nehmen.
               mode(betreiber_abk) AS betreiber_abk,
               string_agg(DISTINCT betreiber_abk, ', ' ORDER BY betreiber_abk) AS betreiber_alle,
               count(*) AS halte_geplant,
               count(*) FILTER (WHERE an_status = 'REAL') AS halte_real,
               avg(CASE WHEN an_status = 'REAL' THEN 1.0 ELSE 0.0 END) AS real_anteil,
               avg(CASE WHEN an_status = 'REAL' THEN 1.0 ELSE 0.0 END) >= {schwelle} AS vergleichbar
        FROM basis
        GROUP BY linie
        -- Sehr kleine Linien (z. B. einzelne Extrafahrten) sind nicht aussagekraeftig.
        HAVING count(*) >= {min_halte}
    """)
    return con.execute('SELECT * FROM qualitaet_linie ORDER BY halte_geplant DESC').df()


def qualitaet_betreiber(con):
    """REAL-Anteil pro Betreiber und Verkehrsmittel: zeigt die Ursache der Luecken."""
    return con.execute("""
        SELECT verkehrsmittel_gruppe, betreiber_abk,
               count(*) AS halte_geplant,
               avg(CASE WHEN an_status = 'REAL' THEN 1.0 ELSE 0.0 END) AS real_anteil,
               avg(CASE WHEN an_status = 'GESCHAETZT' THEN 1.0 ELSE 0.0 END) AS geschaetzt_anteil
        FROM halt
        WHERE an_soll IS NOT NULL AND NOT coalesce(faellt_aus, false)
          AND NOT coalesce(durchfahrt, false)
        GROUP BY ALL
        HAVING count(*) >= 10000
        ORDER BY halte_geplant DESC
    """).df()


def schwellen(linien):
    """Wie viele Linien und Halte bleiben bei verschiedenen Schwellen vergleichbar?"""
    rows = []
    for s in (0.5, 0.8, 0.9):
        for gruppe, df in linien.groupby('verkehrsmittel_gruppe'):
            ok = df.real_anteil >= s
            rows.append({'schwelle': s, 'verkehrsmittel_gruppe': gruppe,
                         'linien': len(df), 'linien_vergleichbar': int(ok.sum()),
                         'halte_anteil_vergleichbar': df.loc[ok, 'halte_geplant'].sum() / df.halte_geplant.sum()})
    return pd.DataFrame(rows)


def sensitivitaet(con):
    """H1 bis H3 mit allen Linien und nur mit vergleichbaren Linien rechnen."""
    # analyse_halt hat keine Linienbezeichnung und keinen Betreiber; beides kommt
    # ueber den Schluessel eines Halts (Betriebstag, Fahrt, Kante, Nummer) aus halt.
    frame = con.execute(f"""
        SELECT a.an_verspaetung_min, a.starker_niederschlag, a.schnee_frost,
               a.verkehrsmittel_gruppe = 'Bus' AS bus, a.hvz,
               coalesce(q.vergleichbar, false) AS vergleichbar
        FROM analyse_halt a
        JOIN halt h USING (betriebstag, fahrt_bezeichner, bpuic, halt_nr)
        LEFT JOIN qualitaet_linie q ON q.linie = ({linie_sql('h.')})
    """).df()
    tests, regression = [], []
    for variante, auswahl in [('alle Linien', None), ('nur vergleichbare Linien', 'vergleichbar')]:
        df = frame if auswahl is None else frame.loc[frame[auswahl]].reset_index(drop=True)
        # Gleiche Tests wie in analyse.py: H1 gesamt, dann getrennt nach Bahn/Bus und HVZ/NVZ.
        rows = [compare(df, 'starker_niederschlag', 'H1: starker Niederschlag')]
        for column, labels in [('bus', {True: 'Bus', False: 'Bahn'}), ('hvz', {True: 'HVZ', False: 'NVZ'})]:
            for value, label in labels.items():
                rows.append(compare(df, 'starker_niederschlag', label, df[column] == value))
        for r in rows:
            r['variante'] = variante
        tests += rows
        # H2 und H3 formal als Wechselwirkung in der Regression.
        for group, label in [('bus', 'H2'), ('hvz', 'H3')]:
            r = interaction(df, group, label)
            r['variante'] = variante
            regression.append(r)
        del df
        gc.collect()
    return pd.DataFrame(tests), pd.DataFrame(regression)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--db', type=Path, default=ROOT / 'data/oev_wetter.duckdb')
    p.add_argument('--schwelle', type=float, default=0.8, help='Mindestanteil gemessener Ankuenfte (Standard 0.8)')
    p.add_argument('--min-halte', type=int, default=1000, help='Mindestzahl geplanter Halte pro Linie')
    args = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    # Datenbank schreibend oeffnen, weil die Tabelle qualitaet_linie angelegt wird.
    with duckdb.connect(str(args.db)) as con:
        con.execute('SET enable_progress_bar = false')
        linien = qualitaet_linie(con, args.schwelle, args.min_halte)
        linien.to_csv(OUT / 'qualitaet_linie.csv', index=False)
        qualitaet_betreiber(con).to_csv(OUT / 'qualitaet_betreiber.csv', index=False)
        schwellen(linien).to_csv(OUT / 'vollstaendigkeit_schwellen.csv', index=False)
        tests, regression = sensitivitaet(con)
    tests.to_csv(OUT / 'vollstaendigkeit_sensitivitaet.csv', index=False)
    regression.to_csv(OUT / 'vollstaendigkeit_regression.csv', index=False)
    print(schwellen(linien).to_string(index=False))
    print(tests[['variante', 'vergleich', 'n_wetter', 'differenz_min', 'rang_biserial', 'p_wert']].to_string(index=False))
    print(regression[['variante', 'hypothese', 'interaktion_min', 'ci95_unten', 'ci95_oben', 'p_wert']].to_string(index=False))


if __name__ == '__main__':
    main()
