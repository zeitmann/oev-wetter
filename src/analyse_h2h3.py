"""H2 und H3 auf dem erweiterten Zeitraum wiederholen (E-13), exakt aus Zaehlungen.

Wie in Teil 1 (analyse.py): Gruppentests (Mann-Whitney-U je Gruppe) und formale Interaktion
(OLS y = b0 + b1*Wetter + b2*Gruppe + b3*Wetter*Gruppe, b3 = Unterschied der Wettereffekte).
Bei rund 72 Mio. Halten werden beide aus Zaehlungen pro Wert gerechnet:
- Mann-Whitney-U ueber vergleich() aus analyse_h1.py (mittlere Raenge, Bindungskorrektur).
- Das saturierte OLS-Modell mit zwei Binaervariablen liefert b3 aus den vier Zellmitteln;
  der klassische Standardfehler folgt aus Zellgroessen und Residuenquadratsumme.
Eine Stichprobe wird zur Kontrolle mit der Designmatrix gerechnet.

Quellen (APA 7):
Wallroth, T. (2026). Konzeptionalisierung (AP 2). docs/konzept.md (Projektintern).
The SciPy community. (2026). scipy.stats.mannwhitneyu.
https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html
Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical
modeling with Python. https://www.statsmodels.org/stable/regression.html
"""
import argparse
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.stats import t as t_verteilung

from analyse_h1 import vergleich

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'docs/ergebnisse'
ZEITRAUM = '13.7.2025 bis 30.11.2026'


# Interaktion Wetter x Gruppe aus Zellstatistik: n, Summe y, Summe y^2 pro (wet, g).
def interaktion_aus_zellen(zellen, label, gruppe):
    z = zellen.set_index(['wet', 'g'])
    n = z['n'].astype(float)
    mittel = z['s1'] / n
    sse = (z['s2'] - n * mittel ** 2).sum()
    gesamt_n = n.sum()
    df = gesamt_n - 4
    s2 = sse / df
    b3 = (mittel[(True, True)] - mittel[(False, True)]) - (mittel[(True, False)] - mittel[(False, False)])
    se = np.sqrt(s2 * (1 / n).sum())
    tk = t_verteilung.ppf(0.975, df)
    sst = z['s2'].sum() - z['s1'].sum() ** 2 / gesamt_n
    return {'hypothese': label, 'gruppe': gruppe, 'n': int(gesamt_n), 'interaktion_min': b3,
            'ci95_unten': b3 - tk * se, 'ci95_oben': b3 + tk * se,
            'p_wert': 2 * t_verteilung.sf(abs(b3 / se), df), 'r_quadrat': 1 - sse / sst}


# Dieselbe Interaktion aus Rohdaten mit der Designmatrix (nur fuer die Kontrolle an der Stichprobe).
def interaktion_roh(y, wet, g):
    x = np.column_stack((np.ones(len(y)), wet, g, wet * g)).astype(float)
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    res = y - x @ beta
    df = len(y) - 4
    se = np.sqrt((res @ res) / df * np.linalg.inv(x.T @ x)[3, 3])
    return beta[3], se


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db', type=Path, default=ROOT / 'data/oev_wetter.duckdb')
    p.add_argument('--stichprobe', type=int, default=2_000_000)
    a = p.parse_args()
    where = 'starker_niederschlag IS NOT NULL AND hvz IS NOT NULL AND verkehrsmittel_gruppe IS NOT NULL'
    with duckdb.connect(str(a.db), read_only=True) as con:
        voll = con.execute(f'''SELECT an_verspaetung_min AS v, starker_niederschlag AS wet,
            verkehrsmittel_gruppe='Bus' AS bus, hvz, count(*) AS n
            FROM analyse_halt WHERE {where} GROUP BY ALL ORDER BY 1''').df()
        gruppen = con.execute(f'''SELECT verkehrsmittel_gruppe AS g, count(*) AS n
            FROM analyse_halt WHERE {where} GROUP BY 1 ORDER BY 2 DESC''').fetchall()
        kontrolle = con.execute(f'''SELECT an_verspaetung_min AS v, starker_niederschlag AS wet,
            verkehrsmittel_gruppe='Bus' AS bus, hvz FROM analyse_halt WHERE {where}
            USING SAMPLE reservoir({a.stichprobe} ROWS) REPEATABLE (42)''').df()
    print('Verkehrsmittel-Gruppen (Bus gegen alle uebrigen = Bahn):', gruppen)
    # Gruppentests: je Gruppe Halte mit starkem Niederschlag gegen alle uebrigen Halte der Gruppe.
    tests = []
    for spalte, namen in (('bus', {True: 'Bus', False: 'Bahn'}), ('hvz', {True: 'HVZ', False: 'NVZ'})):
        for wert, name in namen.items():
            teil = voll[voll[spalte] == wert]
            tab = teil.pivot_table(index='v', columns='wet', values='n', aggfunc='sum', fill_value=0).sort_index()
            tests.append(vergleich(tab.index.to_numpy(), tab[True].to_numpy(), tab[False].to_numpy(),
                                   f'{name}: starker Niederschlag, {ZEITRAUM}'))
    tests = pd.DataFrame(tests)
    # Interaktion aus Zellstatistik.
    regression = []
    for spalte, label in (('bus', 'H2'), ('hvz', 'H3')):
        zellen = voll.assign(s1=voll.v * voll.n, s2=voll.v ** 2 * voll.n).groupby(['wet', spalte]).agg(
            n=('n', 'sum'), s1=('s1', 'sum'), s2=('s2', 'sum')).reset_index().rename(columns={spalte: 'g'})
        regression.append(interaktion_aus_zellen(zellen, label, spalte))
    regression = pd.DataFrame(regression)
    # Kontrolle an der Stichprobe: Zellstatistik gegen Designmatrix.
    print('--- Kontrolle an Stichprobe von', len(kontrolle), 'Zeilen ---')
    for spalte, label in (('bus', 'H2'), ('hvz', 'H3')):
        k = kontrolle.assign(s1=kontrolle.v, s2=kontrolle.v ** 2, n=1).groupby(['wet', spalte]).agg(
            n=('n', 'sum'), s1=('s1', 'sum'), s2=('s2', 'sum')).reset_index().rename(columns={spalte: 'g'})
        z = interaktion_aus_zellen(k, label, spalte)
        b3, se = interaktion_roh(kontrolle.v.to_numpy(float), kontrolle.wet.to_numpy(float), kontrolle[spalte].to_numpy(float))
        print(f"{label}: b3 Zellen {z['interaktion_min']:.6f} Designmatrix {b3:.6f} | "
              f"SE Zellen {(z['ci95_oben'] - z['interaktion_min']) / t_verteilung.ppf(0.975, len(kontrolle) - 4):.6f} Designmatrix {se:.6f}")
    pd.set_option('display.width', 250)
    print('--- Gruppentests (Zeitraum', ZEITRAUM, ') ---')
    print(tests[['vergleich', 'n_wetter', 'n_sonst', 'differenz_min', 'verspaetet_wetter_anteil',
                 'verspaetet_sonst_anteil', 'p_wert', 'rang_biserial']].to_string(index=False))
    print('--- Interaktion (H2 und H3) ---')
    print(regression.to_string(index=False))
    OUT.mkdir(parents=True, exist_ok=True)
    tests.to_csv(OUT / 'h2h3_gruppentests.csv', index=False)
    regression.to_csv(OUT / 'h2h3_regression.csv', index=False)


if __name__ == '__main__':
    main()
