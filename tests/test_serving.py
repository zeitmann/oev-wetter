"""Kontrollen fuer den Serving-Export (Teil 2) und den Linienschluessel der H4-Auswertung.

Teil 1 prueft den Linienschluessel und die Qualitaetsregel mit kleinen Beispieldaten
(laeuft ohne grosse Datenbank). Teil 2 prueft die erzeugte Datei
dashboard/data/dashboard.json, die im Repo liegt: gueltiges JSON, vollstaendige
Kennzahlen pro Linie, Werte im erlaubten Bereich und die Mindestfallzahl.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
import duckdb
from analyse_vollstaendigkeit import linie_sql, qualitaet_linie

DATEI = ROOT / 'dashboard/data/dashboard.json'


class LinienschluesselTest(unittest.TestCase):
    def setUp(self):
        # Mini-Tabelle halt mit den Spalten, die qualitaet_linie braucht.
        self.con = duckdb.connect()
        self.con.execute("""CREATE TABLE halt AS SELECT * FROM (VALUES
            ('Bahn', 'S1', 'THURBO', 'REAL'), ('Bahn', 'S1', 'SBB', 'REAL'),
            ('Bus', '2', 'VBSG', 'GESCHAETZT'), ('Bus', '2', 'VBSG', 'REAL'),
            ('Bus', '2', 'STADTBUS', 'REAL'), ('Bus', '2', 'STADTBUS', 'REAL'))
            t(verkehrsmittel_gruppe, linien_text, betreiber_abk, an_status)""")
        self.con.execute("""ALTER TABLE halt ADD COLUMN an_soll TIMESTAMPTZ DEFAULT now();
            ALTER TABLE halt ADD COLUMN faellt_aus BOOLEAN DEFAULT false;
            ALTER TABLE halt ADD COLUMN durchfahrt BOOLEAN DEFAULT false;""")

    def test_bahn_ueber_betreiber_hinweg_bus_pro_betreiber(self):
        keys = sorted(r[0] for r in self.con.execute(f'SELECT DISTINCT {linie_sql()} FROM halt').fetchall())
        # Bahnlinie S1 ist eine Linie trotz zwei Betreibern, Bus 2 gibt es zweimal.
        self.assertEqual(keys, ['Bahn|S1', 'Bus|STADTBUS|2', 'Bus|VBSG|2'])

    def test_schwelle_vergleichbar(self):
        df = qualitaet_linie(self.con, 0.8, 1).set_index('linie')
        self.assertTrue(df.loc['Bahn|S1', 'vergleichbar'])
        self.assertAlmostEqual(df.loc['Bus|VBSG|2', 'real_anteil'], 0.5)
        self.assertFalse(df.loc['Bus|VBSG|2', 'vergleichbar'])


@unittest.skipUnless(DATEI.exists(), 'dashboard.json fehlt: python src/export_serving.py ausfuehren')
class DashboardDatenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # parse_constant: NaN oder Infinity im JSON waeren ungueltig und sollen den Test scheitern lassen.
        def kein_nan(x):
            raise ValueError(f'ungueltiger Wert im JSON: {x}')
        cls.d = json.loads(DATEI.read_text(encoding='utf-8'), parse_constant=kein_nan)

    def test_jede_linie_hat_alle_zellen(self):
        for l in self.d['linien']:
            for zeit in ('alle', 'hvz', 'nvz'):
                for klasse in ('normal', 'stark', 'schnee'):
                    self.assertIn(klasse, l['kennzahlen'][zeit], l['_id'])

    def test_werte_im_bereich_und_mindestfallzahl(self):
        mindest = self.d['meta']['min_halte_zelle']
        for l in self.d['linien']:
            for zeit in l['kennzahlen'].values():
                for zelle in zeit.values():
                    if zelle['n'] < mindest:
                        self.assertIsNone(zelle['verspaetet_anteil'], l['_id'])
                    else:
                        self.assertGreaterEqual(zelle['verspaetet_anteil'], 0)
                        self.assertLessEqual(zelle['verspaetet_anteil'], 1)

    def test_qualitaet_passt_zur_schwelle(self):
        s = self.d['meta']['schwelle_vergleichbar']
        for l in self.d['linien']:
            q = l['qualitaet']
            # real_anteil ist auf 4 Stellen gerundet; exakt an der Schwelle nicht pruefen.
            if abs(q['real_anteil'] - s) > 1e-4:
                self.assertEqual(q['vergleichbar'], q['real_anteil'] >= s, l['_id'])

    def test_ids_eindeutig_und_namen_vorhanden(self):
        ids = [l['_id'] for l in self.d['linien']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(l['linie'] and l['betreiber'] and l['haltestellen'] for l in self.d['linien']))


if __name__ == '__main__':
    unittest.main()
