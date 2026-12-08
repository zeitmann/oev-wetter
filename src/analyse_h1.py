"""H1 auf dem erweiterten Zeitraum wiederholen (E-13), exakt aus Zaehlungen pro Wert.

Die Verspaetungen haben Sekundenaufloesung, es gibt nur einige tausend verschiedene Werte.
Der Mann-Whitney-U-Test wird deshalb aus den Zaehlungen pro Wert berechnet (mittlere Raenge,
Bindungskorrektur, Kontinuitaetskorrektur wie scipy.stats.mannwhitneyu mit method='asymptotic').
Das spart Arbeitsspeicher bei rund 72 Mio. Halten. Eine Stichprobe wird zur Kontrolle mit
scipy gerechnet.

Quellen (APA 7):
Wallroth, T. (2026). Konzeptionalisierung (AP 2). docs/konzept.md (Projektintern).
The SciPy community. (2026). scipy.stats.mannwhitneyu.
https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html
DuckDB Foundation. (2026). DuckDB documentation. https://duckdb.org/docs/
"""
import argparse
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, norm

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'docs/ergebnisse'


# Wert an einer Position (0-basiert) aus sortierten Werten mit Haeufigkeiten.
def wert_an_position(werte, haeufigkeit, position):
    return werte[np.searchsorted(np.cumsum(haeufigkeit), position, side='right')]


def median_aus_zaehlungen(werte, haeufigkeit):
    n = int(haeufigkeit.sum())
    return (wert_an_position(werte, haeufigkeit, (n - 1) // 2) + wert_an_position(werte, haeufigkeit, n // 2)) / 2


# Test und Kennzahlen aus Zaehlungen: werte sortiert, n_wet / n_sonst = Anzahl Halte pro Wert.
def vergleich(werte, n_wet, n_sonst, label):
    werte = np.asarray(werte, dtype=float)
    n_wet = np.asarray(n_wet, dtype=float)
    n_sonst = np.asarray(n_sonst, dtype=float)
    t = n_wet + n_sonst
    rang = np.cumsum(t) - (t - 1) / 2               # mittlerer Rang jeder Bindungsgruppe
    n1, n2 = n_wet.sum(), n_sonst.sum()
    n = n1 + n2
    u1 = (n_wet * rang).sum() - n1 * (n1 + 1) / 2
    u = max(u1, n1 * n2 - u1)
    s = np.sqrt(n1 * n2 / 12 * ((n + 1) - (t ** 3 - t).sum() / (n * (n - 1))))
    z = (u - n1 * n2 / 2 - 0.5) / s
    p = min(2 * norm.sf(z), 1.0)
    return {'vergleich': label, 'n_wetter': int(n1), 'n_sonst': int(n2),
            'mittel_wetter_min': (werte * n_wet).sum() / n1, 'mittel_sonst_min': (werte * n_sonst).sum() / n2,
            'differenz_min': (werte * n_wet).sum() / n1 - (werte * n_sonst).sum() / n2,
            'median_wetter_min': median_aus_zaehlungen(werte, n_wet),
            'median_sonst_min': median_aus_zaehlungen(werte, n_sonst),
            'verspaetet_wetter_anteil': n_wet[werte >= 3].sum() / n1,
            'verspaetet_sonst_anteil': n_sonst[werte >= 3].sum() / n2,
            'u': u1, 'p_wert': p, 'rang_biserial': 2 * u1 / (n1 * n2) - 1}


# Zaehlungen pro Wert aus einem DataFrame mit den Spalten v (Verspaetung) und wet (Wetterereignis).
def zaehlungen(frame):
    tab = frame.groupby(['v', 'wet']).size().unstack(fill_value=0).sort_index()
    for spalte in (True, False):
        if spalte not in tab.columns:
            tab[spalte] = 0
    return tab.index.to_numpy(), tab[True].to_numpy(), tab[False].to_numpy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db', type=Path, default=ROOT / 'data/oev_wetter.duckdb')
    p.add_argument('--stichprobe', type=int, default=2_000_000)
    a = p.parse_args()
    with duckdb.connect(str(a.db), read_only=True) as con:
        # Alle Halte der Analysetabelle, zusammengefasst pro Wert und Wetterklasse.
        voll = con.execute('''SELECT an_verspaetung_min AS v, starker_niederschlag AS wet, count(*) AS n
            FROM analyse_halt WHERE starker_niederschlag IS NOT NULL GROUP BY 1,2 ORDER BY 1''').df()
        kontrolle = con.execute(f'''SELECT an_verspaetung_min AS v, starker_niederschlag AS wet
            FROM analyse_halt WHERE starker_niederschlag IS NOT NULL
            USING SAMPLE reservoir({a.stichprobe} ROWS) REPEATABLE (42)''').df()
    tab = voll.pivot_table(index='v', columns='wet', values='n', aggfunc='sum', fill_value=0).sort_index()
    ergebnis = vergleich(tab.index.to_numpy(), tab[True].to_numpy(), tab[False].to_numpy(),
                         'H1: starker Niederschlag, 13.7.2025 bis 30.11.2026')
    print(f'verschiedene Werte: {len(tab)}')
    # Kontrolle: dieselbe Stichprobe mit scipy und mit der Zaehlmethode.
    mit_zaehlung = vergleich(*zaehlungen(kontrolle), 'Stichprobe, Zaehlmethode')
    wet = kontrolle.loc[kontrolle.wet, 'v'].to_numpy()
    sonst = kontrolle.loc[~kontrolle.wet, 'v'].to_numpy()
    scipy_ergebnis = mannwhitneyu(wet, sonst, alternative='two-sided', method='asymptotic')
    print('--- Kontrolle an Stichprobe von', len(kontrolle), 'Zeilen ---')
    print(f"U  scipy {scipy_ergebnis.statistic:.1f}  Zaehlung {mit_zaehlung['u']:.1f}")
    print(f"p  scipy {scipy_ergebnis.pvalue:.6g}  Zaehlung {mit_zaehlung['p_wert']:.6g}")
    print(f"r  scipy {2*scipy_ergebnis.statistic/(len(wet)*len(sonst))-1:.6f}  Zaehlung {mit_zaehlung['rang_biserial']:.6f}")
    print('--- H1 auf allen Halten ---')
    for schluessel, wert in ergebnis.items():
        print(f'{schluessel}: {wert}')
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([ergebnis]).to_csv(OUT / 'h1_wiederholung.csv', index=False)


if __name__ == '__main__':
    main()
